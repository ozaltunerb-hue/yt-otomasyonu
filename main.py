#!/usr/bin/env python3
from __future__ import annotations

"""
YouTube Otomasyonu V3 — "DeepMyster" Yeni Referans Standardı Pipeline
===================================================================
Telegram botundan tetiklenir: tek kesintisiz çekim fiziksel olay senaryosu üretir (süre config.DEFAULT_DURATION ile kontrol edilir) →
Seedance 2 Mini ile video üretir → YouTube Shorts olarak yükler.

Tetikleme: Telegram botu (bot.py, /uret → kategori → olay → onay). Railway'de start komutu `python bot.py`;
cron yok. Elle çalıştırma aşağıdaki CLI ile hâlâ mümkün.

Çalıştırma:
  python main.py                → Tam pipeline (rastgele domain)
  python main.py --dry-run      → Gerçek üretim yapmadan mock test
  python main.py --no-upload    → Gerçek video üret ama YouTube'a yükleme (Lokal test)
  python main.py --check        → Sistem sağlık kontrolü

"""
import os
import sys
import time
import asyncio
import logging
import argparse
import shutil
from datetime import datetime, timezone

# Proje kök dizinini Python path'ine ekle
sys.path.insert(0, os.path.dirname(__file__))

from config import settings
from logger import get_logger
from core.dolu_sahne import DoluSahneError   # 17 Ara toplu (madde 1)
from core.prompt_generator import (generate_prompts, NoValidScenarioError, make_story_validator, EventMismatchError,
                                   event_fidelity_issues, scenario_text)
from core.trace_format import format_generation, format_final_prompt, format_rewrite_attempts, preflight_warning
from infrastructure.kie_client import (KieClient, ContentFilterError, KieTimeoutError, SubmissionCancelled,
                                      ApprovalMissingError)
from core.prompt_sanitizer import PreflightError
from core.event_structure import StructureError
from infrastructure.motion_profile import motion_profile, format_motion
from infrastructure.video_downloader import download_video, cleanup_video
from infrastructure.youtube_uploader import upload_to_youtube
from infrastructure.notion_logger import (NotionTracker, STATUS_AWAITING_APPROVAL, STATUS_CANCELLED, STATUS_RECOVERED,
                                          STATUS_TEST_DONE, STATUS_VIDEO_GENERATING, _rt)
from infrastructure.archive import current_commit, new_archive_dir, save_video, write_meta
from infrastructure.run_status import status

log = get_logger("DeepMyster")


# ────────────────────────────────────────
# 📋 TEKRAR ÖNLEME (Notion-backed)
# ────────────────────────────────────────

def load_used_combos() -> list[str]:
    """
    Notion'dan son 60 günün kullanılan combo_key'lerini yükler.
    Fail-fast: Notion erişilemezse hata verir.
    """
    tracker = NotionTracker()
    combos = tracker.get_used_combos(days=60)
    log.info(f"📋 Son 60 günde {len(combos)} benzersiz senaryo kullanılmış")
    return combos


# ────────────────────────────────────────
# ⚙️ ANA PİPELINE
# ────────────────────────────────────────

# Üretim modu (TUR 29). TEST: hat birebir aynı, sadece YouTube adımı atlanır. YAYIN: settings.PUBLISH_LOCKED
# açılmadan hiçbir yoldan YouTube'a yüklenmez.
MODE_TEST = "TEST"
MODE_PUBLISH = "YAYIN"


# 16 Ara 2026 (4), Bahadır (sessiz hata yok): hata sonucunda hangi aşamada durulduğu ve Kie kredisinin harcanıp
# harcanmadığı. Bot bunları "❌ Üretim durdu: <aşama> — <kısa hata>" mesajına çevirir.
STAGE_SCENARIO = "senaryo"
STAGE_PROMPT = "prompt kurma"
STAGE_APPROVAL = "Onay"
STAGE_KIE = "Kie"
STAGE_DELIVERY = "indirme / teslim"


def _fail_meta(meta: dict) -> dict:
    return {"stage": meta.get("stage") or "", "credit_spent": bool(meta.get("credit_spent"))}


class PipelineReporter:
    """Pipeline → arayüz köprüsü (TUR 29, Telegram "🔍 Ayrıntı" / "✋ Onay"). Varsayılan sessizdir ve onay
    istemez (CLI). Raporlama hatası üretimi durdurmaz; approve False dönerse Kie çağrılmaz."""
    needs_approval = False

    async def generation(self, trace: dict, prompt_data: dict | None = None) -> None:
        return None

    async def final_prompt(self, info: dict) -> None:
        return None

    async def approve(self, info: dict) -> bool:
        return True


async def _report(coro) -> None:
    try:
        await coro
    except Exception as e:
        log.warning(f"⚠️ Raporlama hatası (üretim sürüyor): {e}")


async def _credit(kie) -> float | None:
    """Kie kredisi; okunamazsa None (meta.json'da doğrulanamadı). Üretimi asla durdurmaz."""
    try:
        return await kie.get_credit()
    except Exception as e:
        log.warning(f"⚠️ Kie kredisi okunamadı: {e}")
        return None


def _autosave(meta: dict, reason: str) -> str:
    """16 Ara (Aşama 6c): Kie reddi / hata / zaman aşımında Kie'ye gidecek prompt kaydedilir (/kayitli). Prompt
    henüz kurulmadıysa (Kie aşamasına gelinmediyse) kayıt yok. Kayıt hatası üretim sonucunu değiştirmez.
    16 Ara ek talimat: kayıt Notion'a yazılamayıp yerel yedeğe düştüyse Telegram mesajına eklenecek uyarıyı döner."""
    k = meta.get("_kayit") if isinstance(meta, dict) else None
    if not k:
        return ""
    try:
        import core.kayitli as kayit
        rid = kayit.save(k["info"], k.get("structure"), reason, event=k.get("event", ""), domain=k.get("domain", ""),
                         page_id=k.get("page_id", ""))
        if kayit.is_local(rid):
            return f"\n{kayit.YEREL_UYARI} ({rid})"
    except Exception as e:   # noqa: BLE001
        log.warning(f"⚠️ Otomatik prompt kaydı yapılamadı: {e}")
    return ""


async def run_pipeline(dry_run: bool = False, skip_upload: bool = False, output_path: str = "",
                       domain: str | None = None, trigger: str = "auto", event: str | None = None,
                       mode: str | None = None, reporter: PipelineReporter | None = None, view: str | None = None,
                       hit_env: str | None = None, approach_env: str | None = None, dalga24: bool = False,
                       kul_yaklasma: bool = False, orman_yaklasma: bool = False, heli_yaklasma: bool = False,
                       hortum_yaklasma: bool = False, cadde_yaklasma: bool = False, donma_firtina: bool = False,
                       kasirga: bool = False, hit_kopya_ates: bool = False, yer_yarilmasi: bool = False,
                       hit_kopya_orman: bool = False, hit_kopya_sel: bool = False, kasirga_geo: str | None = None,
                       hit_kopya_kul: bool = False, hit_kopya_kul_geo: str | None = None,
                       yer_yarilmasi_geo: str | None = None, hit_kopya_ates_geo: str | None = None,
                       baraj: bool = False, baraj_geo: str | None = None,
                       hit_kopya_hortum: bool = False, hit_kopya_hortum_geo: str | None = None,
                       kovalamaca: bool = False, kovalamaca_geo: str | None = None,
                       ates_tahliye: str | None = None, yeni_kategori: str | None = None,
                       yeni_kategori_geo: str | None = None, hat1: str | None = None, hat1_geo: str | None = None,
                       hat1_cam: str | None = None, hat2: str | None = None, kayitli: str | None = None,
                       mod_cam: str | None = None, hat2_geo: str | None = None, dalga24_geo: str | None = None,
                       ates_tahliye_geo: str | None = None, marina_geo: str | None = None):
    """
    Tam otonom video üretim pipeline'ı.

    Akış:
      1. Tekrar önleme → kullanılan senaryoları yükle
      2. Creative Engine + GPT → tek çekim senaryo + prompt üret (DEFAULT_DURATION saniye)
      3. Seedance 2 Mini → video üret (tek kesintisiz çekim, DEFAULT_DURATION saniye)
      4. YouTube → Shorts olarak yükle (yayın modu, kilit açıksa)
      5. Notion + arşiv (video.mp4, meta.json) → log kaydet

    domain: verilirse senaryolar sadece bu domain'den üretilir (Telegram /uret). trigger: Notion 'Tetikleyici'.
    event: verilirse senaryolar bu olayla üretilir (Telegram olay menüsü); ortam/gemi/kamera otomatik.
    mode: TEST (YouTube yok) / YAYIN. Verilmezse yükleme durumuna göre. reporter: Telegram ayrıntı/onay köprüsü.
    view: şehir olaylarında Telegram bölge menüsünden seçilen görünüm (None = LRU).
    hit_env: 12 Kas, ⭐ Hit kalıbı modunda Telegram'da seçilen ortam (None = normal üretim).
    approach_env: 12 Kas (3), ⭐ Hit kalıbı · Yaklaşma modunda Telegram'da seçilen ortam (None = normal üretim).
    dalga24: 12 Kas (5), ⭐ Hit kalıbı · 24 Eylül (dev dalga) modu (False = normal üretim).
    dalga24_geo: 1 Oca 2027, 24 Eylül modunun coğrafya menüsünden seçilen D (None = 🎲 Rastgele); kamera mod_cam ile.
    kul_yaklasma: 12 Kas (6), ⭐ Hit kalıbı · Yaklaşma (kül bulutu) modu (False = normal üretim).
    orman_yaklasma: 13 Kas, ⭐ Hit kalıbı · Yaklaşma (orman yangını) modu (False = normal üretim).
    heli_yaklasma: 13 Kas, ⭐ Hit kalıbı · Yaklaşma (helikopter) modu (False = normal üretim).
    hortum_yaklasma: 14 Kas, ⭐ Hit kalıbı · Yaklaşma (hortum karaya vurur) modu (False = normal üretim).
    cadde_yaklasma: 15 Kas, ⭐ Hit kalıbı · Yaklaşma (cadde, hortum sahil caddesi) modu (False = normal üretim).
    donma_firtina: 15 Kas, ❄️ Donduran fırtına kategorisi (tek olay, hikâye koddan, GPT yok).
    kasirga: 15 Kas (4), 🌀 Kasırga kategorisi (tek olay, hikâye koddan, GPT yok).
    kasirga_geo: 21 Kas, 🌀 Kasırga coğrafya menüsünden seçilen G1-G6 (None = 🎲 Rastgele, LRU).
    hit_kopya_kul: 24 Kas, ⭐ Hit kopyası (kül bulutu) v8: v7 kamerası/kasabası birebir + yönlü aksiyon (GPT yok).
    hit_kopya_kul_geo: menüden seçilen V2/V4/V5/V6 (None = 🎲 Rastgele, son 2 elenir).
    hit_kopya_ates: 16 Kas, ⭐ Hit kopyası (ateş hortumu): 4 Kas 21:13 hit prompt'u birebir, coğrafya + araç (GPT yok).
    hit_kopya_ates_geo: 26 Kas v3, menüden seçilen H1-H5 (None = 🎲 Rastgele, son 2 elenir).
    yer_yarilmasi: 17 Kas, 🌍 Yer yarılması kategorisi (tek olay, hikâye koddan, GPT yok); 25 Kas: v5.
    yer_yarilmasi_geo: 25 Kas, coğrafya menüsünden seçilen G1-G6 (None = 🎲 Rastgele, son 3 elenir).
    baraj: 27 Kas, 💧 Baraj kategorisi (tek olay "Baraj yıkılır", hikâye koddan, GPT yok).
    baraj_geo: 27 Kas, 💧 Baraj coğrafya menüsünden seçilen B1-B6 (None = 🎲 Rastgele, son 2 elenir).
    kovalamaca: 1 Ara (3), 🚓 Kovalamaca + Hortum (deneme), hikâye koddan, GPT yok.
    kovalamaca_geo: 1 Ara (3), coğrafya menüsünden seçilen G1-G3 (None = 🎲 Rastgele, son 1 elenir).
    ates_tahliye: 2 Ara (7), "mahalle" (🔥 Mahalle tahliyesi) / "heli" (🚁 Helikopter tahliyesi), kod hikâye, GPT yok.
    ates_tahliye_geo: 2 Oca 2027, mahallede coğrafya menüsünden seçilen G (None = 🎲 Rastgele); kamera mod_cam ile.
    marina_geo: 2 Oca 2027, 🌪️ marina coğrafya menüsünden seçilen G (None = 🎲 Rastgele); kamera mod_cam ile.
    yeni_kategori: 8 Ara, 🆕 Yeni menüsü modu (core.yeni_kategoriler.MODES anahtarı), kod hikâye, GPT yok.
    yeni_kategori_geo: 8 Ara, coğrafya menüsünden seçilen G (None = 🎲 Rastgele, son 2 elenir).
    hat1: 9 Ara, HAT 1 modu (core.hat1.MODES anahtarı): Hit kopyası dondurma, hit prompt'u birebir, GPT yok.
    hat1_geo: 9 Ara, Hat 1 coğrafya menüsünden seçilen coğrafya (None = 🎲 Rastgele, son 2 elenir).
    hat1_cam: 16 Ara, Hat 1 kamera menüsünden seçilen kamera (None = 🎲 Rastgele, son 2 + re-roll elenir).
    hat2: 16 Ara, HAT 2 test modu (core.hat2.MODES anahtarı), hikâye koddan birebir, GPT yok.
    hat2_geo: 16 Ara (5), Hat 2 coğrafya menüsünden seçilen G (None = 🎲 Rastgele, son 2 elenir).
    mod_cam: 16 Ara (2), 🆕 Yeni / 🆕 Hat 2 / Kasırga / Yer yarılması kamera menüsünden seçilen kamera (None = 🎲).
    kayitli: 16 Ara, /kayitli ile seçilen kayıt kimliği: prompt AYNEN, ✋ Onay zorunlu (bot açar).
    hit_kopya_orman: 20 Kas, ⭐ Hit kopyası (orman yangını) v2: 9 Eki hit iskeleti, coğrafya + araç + engel (GPT yok).
    hit_kopya_sel: 21 Kas, ⭐ Hit kopyası (ani sel) v1: 5 Kas hit iskeleti, görünüm + araç + M + F + kişi + ışık (GPT yok).
    """
    if dry_run:
        settings.IS_DRY_RUN = True
        settings.ENV = "development"

    upload_active = settings.YOUTUBE_ENABLED and not skip_upload and mode != MODE_TEST
    if upload_active and settings.PUBLISH_LOCKED:
        log.warning("🔒 Yayın kilidi açık değil: YouTube'a yükleme yapılmayacak (settings.PUBLISH_LOCKED)")
        upload_active = False
    mode = mode or (MODE_PUBLISH if upload_active else MODE_TEST)

    run_label = "DRY-RUN" if settings.IS_DRY_RUN else "PRODUCTION"
    log.info(f"🚀 DeepMyster V3 (Yeni Referans Standardı) başlatılıyor... (Mod: {run_label}, {mode})")
    log.info(f"   Model: {settings.DEFAULT_MODEL} | Hedef Süre: {settings.DEFAULT_DURATION}s")
    log.info(f"   YouTube Upload: {'Aktif' if upload_active else 'Devre Dışı (TEST / kilit / skip)'}")
    log.info(f"   Notion Log: {'Aktif' if settings.NOTION_ENABLED else 'Devre Dışı'}")

    # ── Tekrar önleme & Semantik Negatif Hafıza ──
    used_combos = load_used_combos()
    tracker = NotionTracker()
    # creative hattı son 15 hikâyeyi "bunlardan farklı yaz" diye verir; konu+başlık çiftleri için 40 (TUR 31)
    recent_topics = tracker.get_recent_history(days=30, limit=40)
    recent_verbs = tracker.get_recent_beat1_verbs(limit=10)   # Beat 1 fiil rotasyonu (TUR 17)
    if recent_topics:
        log.info(f"🧠 Son 30 günden {len(recent_topics)} semantik konu negatif hafızaya eklendi")

    # ── Senaryoya bağlı ret retry'ı — 3 farklı senaryo dene ──
    # Kie içerik filtresi reddi ve içerik kaynaklı preflight hatası aynı bütçeyi paylaşır (TUR 13).
    # API kaynaklı preflight hatası sistem sorunudur: yeni senaryo denenmez, gün görünür düşer.
    max_retries = 3
    last_error, reason = None, ""

    for attempt in range(max_retries):
        status.start(run_label if upload_active else f"{run_label} (upload yok)", attempt + 1, max_retries)
        try:
            result = await _execute_pipeline(
                used_combos,
                recent_topics=recent_topics,
                recent_verbs=recent_verbs,
                upload_active=upload_active,
                output_path=output_path,
                domain=domain,
                event=event,
                trigger=trigger,
                mode=mode,
                reporter=reporter,
                view=view,
                **({"hit_env": hit_env} if hit_env else {}),
                **({"approach_env": approach_env} if approach_env else {}),
                **({"dalga24": True} if dalga24 else {}),
                **({"dalga24_geo": dalga24_geo} if dalga24 and dalga24_geo else {}),
                **({"kul_yaklasma": True} if kul_yaklasma else {}),
                **({"orman_yaklasma": True} if orman_yaklasma else {}),
                **({"heli_yaklasma": True} if heli_yaklasma else {}),
                **({"hortum_yaklasma": True} if hortum_yaklasma else {}),
                **({"cadde_yaklasma": True} if cadde_yaklasma else {}),
                **({"donma_firtina": True} if donma_firtina else {}),
                **({"kasirga": True} if kasirga else {}),
                **({"kasirga_geo": kasirga_geo} if kasirga and kasirga_geo else {}),
                **({"hit_kopya_ates": True} if hit_kopya_ates else {}),
                **({"hit_kopya_ates_geo": hit_kopya_ates_geo} if hit_kopya_ates and hit_kopya_ates_geo else {}),
                **({"yer_yarilmasi": True} if yer_yarilmasi else {}),
                **({"yer_yarilmasi_geo": yer_yarilmasi_geo} if yer_yarilmasi and yer_yarilmasi_geo else {}),
                **({"hit_kopya_orman": True} if hit_kopya_orman else {}),
                **({"hit_kopya_sel": True} if hit_kopya_sel else {}),
                **({"hit_kopya_kul": True} if hit_kopya_kul else {}),
                **({"hit_kopya_kul_geo": hit_kopya_kul_geo} if hit_kopya_kul and hit_kopya_kul_geo else {}),
                **({"baraj": True} if baraj else {}),
                **({"baraj_geo": baraj_geo} if baraj and baraj_geo else {}),
                **({"hit_kopya_hortum": True} if hit_kopya_hortum else {}),
                **({"hit_kopya_hortum_geo": hit_kopya_hortum_geo} if hit_kopya_hortum and hit_kopya_hortum_geo
                   else {}),
                **({"kovalamaca": True} if kovalamaca else {}),
                **({"kovalamaca_geo": kovalamaca_geo} if kovalamaca and kovalamaca_geo else {}),
                **({"ates_tahliye": ates_tahliye} if ates_tahliye else {}),
                **({"ates_tahliye_geo": ates_tahliye_geo} if ates_tahliye and ates_tahliye_geo else {}),
                **({"marina_geo": marina_geo} if marina_geo else {}),
                **({"yeni_kategori": yeni_kategori} if yeni_kategori else {}),
                **({"yeni_kategori_geo": yeni_kategori_geo} if yeni_kategori and yeni_kategori_geo else {}),
                **({"hat1": hat1} if hat1 else {}),
                **({"hat1_geo": hat1_geo} if hat1 and hat1_geo else {}),
                **({"hat1_cam": hat1_cam} if hat1 and hat1_cam else {}),
                **({"hat2": hat2} if hat2 else {}),
                **({"hat2_geo": hat2_geo} if hat2 and hat2_geo else {}),
                **({"kayitli": kayitli} if kayitli else {}),
                **({"mod_cam": mod_cam} if mod_cam else {}),
            )
            return result
        except (ContentFilterError, PreflightError) as err:
            last_error = err
            if isinstance(err, PreflightError):
                reason = f"preflight_{err.kind}"
                if err.kind == "api":
                    log.error(f"❌ Preflight API hatası, yeni senaryo denenmiyor: {err}")
                    return {"success": False, "reason": reason, "error": str(err),
                            "stage": getattr(err, "stage", "") or STAGE_PROMPT,
                            "credit_spent": bool(getattr(err, "credit_spent", False))}
            else:
                reason = "content_filter"
            rejected_combo = getattr(err, "combo_key", "")
            if rejected_combo and rejected_combo not in used_combos:
                used_combos.append(rejected_combo)
                log.info(f"🚫 Reddedilen combo dedup listesine eklendi: {rejected_combo}")
            if attempt < max_retries - 1:
                log.warning(
                    f"🛡️ Senaryo reddedildi ({reason}, deneme {attempt + 1}/{max_retries}). "
                    f"Farklı senaryo ile tekrar denenecek..."
                )

    log.error(f"❌ {max_retries} farklı senaryo denendi, hepsi reddedildi.")
    return {"success": False, "reason": reason, "error": str(last_error),
            "stage": getattr(last_error, "stage", "") or (STAGE_KIE if reason == "content_filter" else STAGE_PROMPT),
            "credit_spent": bool(getattr(last_error, "credit_spent", False))}


async def _execute_pipeline(
    used_combos: list[str],
    recent_topics: list[str] | None = None,
    recent_verbs: list[str] | None = None,
    upload_active: bool = True,
    output_path: str = "",
    domain: str | None = None,
    event: str | None = None,
    trigger: str = "auto",
    mode: str = MODE_PUBLISH,
    reporter: PipelineReporter | None = None,
    view: str | None = None,
    hit_env: str | None = None,
    approach_env: str | None = None,
    dalga24: bool = False,
    kul_yaklasma: bool = False,
    orman_yaklasma: bool = False,
    heli_yaklasma: bool = False,
    hortum_yaklasma: bool = False,
    cadde_yaklasma: bool = False,
    donma_firtina: bool = False,
    kasirga: bool = False,
    hit_kopya_ates: bool = False,
    yer_yarilmasi: bool = False,
    hit_kopya_orman: bool = False,
    hit_kopya_sel: bool = False,
    kasirga_geo: str | None = None,
    hit_kopya_kul: bool = False,
    hit_kopya_kul_geo: str | None = None,
    yer_yarilmasi_geo: str | None = None,
    hit_kopya_ates_geo: str | None = None,
    baraj: bool = False,
    baraj_geo: str | None = None,
    hit_kopya_hortum: bool = False,
    hit_kopya_hortum_geo: str | None = None,
    kovalamaca: bool = False,
    kovalamaca_geo: str | None = None,
    ates_tahliye: str | None = None,
    yeni_kategori: str | None = None,
    yeni_kategori_geo: str | None = None,
    hat1: str | None = None,
    hat1_geo: str | None = None,
    hat1_cam: str | None = None,
    hat2: str | None = None,
    kayitli: str | None = None,
    mod_cam: str | None = None,
    hat2_geo: str | None = None,
    dalga24_geo: str | None = None,
    ates_tahliye_geo: str | None = None,
    marina_geo: str | None = None,
) -> dict:
    """
    Pipeline'ın asıl implementasyonu.
    """
    reporter = reporter or PipelineReporter()
    tracker = NotionTracker()
    kie = KieClient()
    video_paths = []
    start_time = time.time()
    combo_key = ""
    commit = current_commit()
    archive_dir = ""
    # meta.json (TUR 29): kategori/olay/kamera/gemi, son Kie prompt'u, stil eki sürümü (commit), model, çözünürlük,
    # task ID, mod, kredi öncesi/sonrası
    meta = {"mode": mode, "commit": commit, "model": settings.DEFAULT_MODEL, "resolution": settings.DEFAULT_RESOLUTION,
            "duration": settings.DEFAULT_DURATION, "trigger": trigger, "menu_domain": domain, "menu_event": event, "menu_view": view,
            "started_at": datetime.now(timezone.utc).isoformat()}

    pipeline_config = {
        "used_combos": used_combos,
        "recent_topics": recent_topics or [],
        "recent_verbs": recent_verbs or [],
        "domain": domain,
        "event": event,
        "view": view,
        **({"hit_env": hit_env} if hit_env else {}),   # 12 Kas: ⭐ Hit kalıbı
        **({"approach_env": approach_env} if approach_env else {}),   # 12 Kas (3): ⭐ Hit kalıbı · Yaklaşma
        **({"dalga24": True} if dalga24 else {}),   # 12 Kas (5): ⭐ Hit kalıbı · 24 Eylül
        **({"dalga24_geo": dalga24_geo} if dalga24 and dalga24_geo else {}),   # 1 Oca 2027: coğrafya menüsü
        **({"kul_yaklasma": True} if kul_yaklasma else {}),   # 12 Kas (6): ⭐ Hit kalıbı · Yaklaşma (kül bulutu)
        **({"orman_yaklasma": True} if orman_yaklasma else {}),   # 13 Kas: ⭐ Hit kalıbı · Yaklaşma (orman yangını)
        **({"heli_yaklasma": True} if heli_yaklasma else {}),   # 13 Kas: ⭐ Hit kalıbı · Yaklaşma (helikopter)
        **({"hortum_yaklasma": True} if hortum_yaklasma else {}),   # 14 Kas: ⭐ Hit kalıbı · Yaklaşma (hortum)
        **({"cadde_yaklasma": True} if cadde_yaklasma else {}),   # 15 Kas: ⭐ Hit kalıbı · Yaklaşma (cadde)
        **({"donma_firtina": True} if donma_firtina else {}),   # 15 Kas: ❄️ Donduran fırtına
        **({"kasirga": True} if kasirga else {}),   # 15 Kas (4): 🌀 Kasırga
        **({"kasirga_geo": kasirga_geo} if kasirga and kasirga_geo else {}),   # 21 Kas: coğrafya menüsü
        **({"hit_kopya_ates": True} if hit_kopya_ates else {}),   # 16 Kas: ⭐ Hit kopyası (ateş hortumu)
        **({"hit_kopya_ates_geo": hit_kopya_ates_geo} if hit_kopya_ates and hit_kopya_ates_geo else {}),   # 26 Kas: H
        **({"yer_yarilmasi": True} if yer_yarilmasi else {}),   # 17 Kas: 🌍 Yer yarılması
        **({"yer_yarilmasi_geo": yer_yarilmasi_geo} if yer_yarilmasi and yer_yarilmasi_geo else {}),   # 25 Kas: menü G
        **({"hit_kopya_orman": True} if hit_kopya_orman else {}),   # 20 Kas: ⭐ Hit kopyası (orman yangını)
        **({"hit_kopya_sel": True} if hit_kopya_sel else {}),   # 21 Kas: ⭐ Hit kopyası (ani sel)
        **({"hit_kopya_kul": True} if hit_kopya_kul else {}),   # 24 Kas: ⭐ Hit kopyası (kül bulutu)
        **({"hit_kopya_kul_geo": hit_kopya_kul_geo} if hit_kopya_kul and hit_kopya_kul_geo else {}),   # menü V
        **({"baraj": True} if baraj else {}),   # 27 Kas: 💧 Baraj
        **({"baraj_geo": baraj_geo} if baraj and baraj_geo else {}),   # 27 Kas: menü B
        **({"hit_kopya_hortum": True} if hit_kopya_hortum else {}),   # 1 Ara: ⭐ Hit kopyası (hortum)
        **({"hit_kopya_hortum_geo": hit_kopya_hortum_geo} if hit_kopya_hortum and hit_kopya_hortum_geo else {}),
        **({"kovalamaca": True} if kovalamaca else {}),   # 1 Ara (3): 🚓 Kovalamaca + Hortum (deneme)
        **({"kovalamaca_geo": kovalamaca_geo} if kovalamaca and kovalamaca_geo else {}),   # menü G
        **({"ates_tahliye": ates_tahliye} if ates_tahliye else {}),   # 2 Ara (7): 🔥 Mahalle / 🚁 Helikopter tahliyesi
        **({"ates_tahliye_geo": ates_tahliye_geo} if ates_tahliye and ates_tahliye_geo else {}),   # 2 Oca 2027: menü G
        **({"marina_geo": marina_geo} if marina_geo else {}),   # 2 Oca 2027: 🌪️ marina menüsü
        **({"yeni_kategori": yeni_kategori} if yeni_kategori else {}),   # 8 Ara: 🆕 Yeni menüsü
        **({"yeni_kategori_geo": yeni_kategori_geo} if yeni_kategori and yeni_kategori_geo else {}),   # menü G
        **({"hat1": hat1} if hat1 else {}),   # 9 Ara: HAT 1 (Hit kopyası dondurma, core/hat1.py)
        **({"hat1_geo": hat1_geo} if hat1 and hat1_geo else {}),   # menüden seçilen coğrafya
        **({"hat1_cam": hat1_cam} if hat1 and hat1_cam else {}),   # 16 Ara: menüden seçilen kamera
        **({"hat2": hat2} if hat2 else {}),   # 16 Ara: HAT 2 test modu (core/hat2.py)
        **({"hat2_geo": hat2_geo} if hat2 and hat2_geo else {}),   # 16 Ara (5): Hat 2 coğrafya menüsü
        **({"kayitli": kayitli} if kayitli else {}),   # 16 Ara: /kayitli ile seçilen prompt (core/kayitli.py)
        **({"mod_cam": mod_cam} if mod_cam else {}),   # 16 Ara (2): 🆕/Hat 2/kasırga/yer yarılması kamera menüsü
        # 21 Eki (Gece 1 / Aşama 3): seçimden önce kategorinin eksen geçmişi Notion'dan (iptaller dahil)
        "axes_loader": tracker.get_axes_records,
        # 21 Eki (Aşama 7): caption geçmişi (Paylaşımlar + son 20 üretilmiş caption)
        "caption_loader": tracker.get_caption_context,
    }

    try:
        # ── ADIM 1: Prompt üret (Creative Engine + GPT) ──
        status.step("senaryo")
        meta["stage"] = STAGE_SCENARIO   # 16 Ara (4): sessiz hata yok, Telegram'a aşama adı gider
        log.info(f"🧠 Yaratıcı motor çalışıyor (Tek {settings.DEFAULT_DURATION}s kesintisiz çekim standardı)...")
        try:
            prompt_data = await generate_prompts(pipeline_config)
        except NoValidScenarioError as nvse:
            await _report(reporter.generation(nvse.trace))
            raise

        meta["stage"] = STAGE_PROMPT
        scenes = prompt_data.get("scenes", [])
        combo_key = prompt_data.get("combo_key", "")
        clip_count = len(scenes)
        total_duration = prompt_data.get("total_duration", settings.DEFAULT_DURATION)
        selection = prompt_data.get("selection") or {}
        meta.update({"domain": selection.get("domain_id", ""), "event": selection.get("event", ""),
                     "environment": selection.get("environment", ""), "ship": selection.get("ship", ""),
                     "camera": selection.get("camera", ""), "combo_key": combo_key,
                     "title": prompt_data.get("youtube_title", ""),
                     "scenario_summary": prompt_data.get("scenario_summary", "")})

        log.info(f"🎬 Senaryo: {prompt_data.get('scenario_summary', '')}")
        log.info(f"   {clip_count} sahne, {total_duration}s | Başlık: {prompt_data.get('youtube_title', '')}")
        log.info(f"   Prompt: {scenes[0]['prompt'] if scenes else ''}")
        status.set_title(prompt_data.get("youtube_title", "") or prompt_data.get("scenario_summary", ""))
        await _report(reporter.generation(prompt_data.get("trace") or {}, prompt_data))

        # ── ADIM 2: Notion entry ──
        notion_config = {
            "topic": prompt_data.get("scenario_summary", "DeepMyster maritime physical incident"),
            "model": settings.DEFAULT_MODEL,
            "clip_count": clip_count,
            "orientation": settings.DEFAULT_ORIENTATION,
            "audio": settings.DEFAULT_AUDIO,
            "combo_key": combo_key,
            "mode": mode,
        }
        await asyncio.to_thread(tracker.create_entry, notion_config, trigger=trigger)
        # 21 Eki: seçilen eksenler Onay'dan önce (iptal edilse de kayıt kalır, sonraki seçim bunu görür)
        await asyncio.to_thread(tracker.record_axes, prompt_data.get("axes_json", ""))
        await asyncio.to_thread(tracker.record_caption, prompt_data.get("caption_block", ""))   # 21 Eki (Aşama 7)
        await asyncio.to_thread(tracker.update_with_prompts, prompt_data)
        if prompt_data.get("trace"):
            await asyncio.to_thread(tracker.append_body, format_generation(prompt_data["trace"]))

        # ── Zorunlu olay denetimi (TUR 29): menü olayı seçilen senaryoda ve hikayede yoksa Kie çağrılmaz ──
        if event:
            scenario = (prompt_data.get("gate_context") or {}).get("scenario") or {}
            story = (scenes[0].get("story") or scenes[0].get("prompt", "")) if scenes else ""
            # İskelet hattında senaryo = hikaye (scenario_text); eski hatta yazıcının 3 beat'i
            chosen = prompt_data.get("scenario_text") or scenario_text(scenario)
            issues = event_fidelity_issues(event, chosen) + event_fidelity_issues(event, story)
            if issues:
                raise EventMismatchError("; ".join(issues))

        # ── ADIM 3: Video üret (Seedance 2 Mini) ──
        log.info(f"🎬 Video üretimi başlıyor ({settings.DEFAULT_MODEL}, {settings.DEFAULT_DURATION}s)...")
        status.step("video")
        meta["credit_before"] = await _credit(kie)

        structure = prompt_data.get("structure")   # yapılandırılmış olaylarda spec + dilimler (4 Eki)

        async def structured_rewriter(reason: str) -> str:
            from core.creative_pipeline import rewrite_structured
            from core.prompt_generator import _call_gpt
            try:
                return await rewrite_structured(structure, reason, _call_gpt)
            finally:
                # 10 Eki, Bahadır: denemelerin tam metni (dilimler + kapı retleri) başarılı da olsa Notion'a
                log_entry = (structure.get("rewrite_log") or [None])[-1]
                if log_entry:
                    await asyncio.to_thread(tracker.append_body, [format_rewrite_attempts(log_entry)])

        async def before_submit(info: dict) -> None:
            """Ücretli createTask'tan hemen önce: son prompt Notion'a, olay denetimi, ayrıntı, onay."""
            # Sıfır sızıntı (4 Eki): yapılandırılmış olayda son prompt koddan yeniden kurulanla birebir aynı olmalı
            # (ilk denetim: en güçlüsü; olay adı denetimi de ardından çalışır)
            if structure:
                from core.creative_pipeline import submit_issues
                problems = submit_issues(structure, info)
                if problems:
                    raise StructureError("Kie'ye gidecek prompt son denetimden geçmedi: " + "; ".join(problems))
            if event:
                issues = event_fidelity_issues(event, info.get("story", ""))
                if issues:
                    raise EventMismatchError("Kie'ye gidecek hikaye: " + "; ".join(issues))
            # Kural kapısı (30 Eyl): preflight hikâyeyi yeniden yazdıysa creative kuralları tekrar denetlenir
            # (yapılandırılmış olaylarda yerini yukarıdaki son denetim aldı)
            if not structure and (prompt_data.get("trace") or {}).get("pipeline") == "creative":
                from core.creative_pipeline import story_rule_issues
                rule_issues = story_rule_issues(selection.get("event", ""), selection.get("ship"),
                                                info.get("story", ""), info.get("style_suffix"))
                if rule_issues:
                    raise EventMismatchError("Kie'ye gidecek hikâye kural kapısından geçmedi: eksik: "
                                             + "; ".join(i["missing"] for i in rule_issues))
            if structure and structure.get("environment"):   # 14 Eki (4): çığ ortamı onay mesajında ve Notion'da
                info["environment"] = structure["environment"]
            if structure and structure.get("story_source"):   # 16 Eki: hikâye kaynağı (GPT / kod yedeği)
                info["story_source"] = structure["story_source"]
            if structure and structure.get("axes_line"):   # 21 Eki: eksenler + elenenler (+ Notion uyarısı)
                info["axes_line"] = structure["axes_line"]
            if structure and structure.get("hit"):   # 12 Kas: ⭐ Hit kalıbı mod satırı + değişen parçalar
                info["hit_lines"] = structure["hit"]["lines"]
            if structure and structure.get("approach"):   # 12 Kas (3): ⭐ Hit kalıbı · Yaklaşma onay satırları
                info["hit_lines"] = structure["approach"]["lines"]
            if structure and structure.get("dalga24"):   # 12 Kas (5): ⭐ Hit kalıbı · 24 Eylül onay satırları
                info["hit_lines"] = structure["dalga24"]["lines"]
            if structure and structure.get("kul_yaklasma"):   # 12 Kas (6): kül bulutu Yaklaşma onay satırları
                info["hit_lines"] = structure["kul_yaklasma"]["lines"]
            if structure and structure.get("orman_yaklasma"):   # 13 Kas: orman yangını Yaklaşma onay satırları
                info["hit_lines"] = structure["orman_yaklasma"]["lines"]
            if structure and structure.get("heli_yaklasma"):   # 13 Kas: helikopter Yaklaşma onay satırları
                info["hit_lines"] = structure["heli_yaklasma"]["lines"]
            if structure and structure.get("hortum_yaklasma"):   # 14 Kas: hortum Yaklaşma onay satırları
                info["hit_lines"] = structure["hortum_yaklasma"]["lines"]
            if structure and structure.get("cadde_yaklasma"):   # 15 Kas: cadde Yaklaşma onay satırları
                info["hit_lines"] = structure["cadde_yaklasma"]["lines"]
            if structure and structure.get("donma_firtina"):   # 15 Kas: ❄️ Donduran fırtına onay satırları
                info["hit_lines"] = structure["donma_firtina"]["lines"]
            if structure and structure.get("kasirga"):   # 15 Kas (4): 🌀 Kasırga onay satırları
                info["hit_lines"] = structure["kasirga"]["lines"]
            if structure and structure.get("hit_kopya_ates"):   # 16 Kas: ⭐ Hit kopyası (ateş hortumu) onay satırları
                info["hit_lines"] = structure["hit_kopya_ates"]["lines"]
            if structure and structure.get("yer_yarilmasi"):   # 17 Kas: 🌍 Yer yarılması onay satırları
                info["hit_lines"] = structure["yer_yarilmasi"]["lines"]
            if structure and structure.get("hit_kopya_orman"):   # 20 Kas: ⭐ Hit kopyası (orman yangını) onay satırları
                info["hit_lines"] = structure["hit_kopya_orman"]["lines"]
            if structure and structure.get("hit_kopya_sel"):   # 21 Kas: ⭐ Hit kopyası (ani sel) onay satırları
                info["hit_lines"] = structure["hit_kopya_sel"]["lines"]
            if structure and structure.get("hit_kopya_kul"):   # 24 Kas: ⭐ Hit kopyası (kül bulutu) onay satırları
                info["hit_lines"] = structure["hit_kopya_kul"]["lines"]
            if structure and structure.get("baraj"):   # 27 Kas: 💧 Baraj onay satırları
                info["hit_lines"] = structure["baraj"]["lines"]
            if structure and structure.get("hit_kopya_hortum"):   # 1 Ara: ⭐ Hit kopyası (hortum) onay satırları
                info["hit_lines"] = structure["hit_kopya_hortum"]["lines"]
            if structure and structure.get("kovalamaca"):   # 1 Ara (3): 🚓 Kovalamaca + Hortum onay satırları
                info["hit_lines"] = structure["kovalamaca"]["lines"]
            if structure and structure.get("ates_tahliye"):   # 2 Ara (7): 🔥 Mahalle / 🚁 Helikopter tahliyesi onay satırları
                info["hit_lines"] = structure["ates_tahliye"]["lines"]
            if structure and structure.get("marina"):   # 2 Oca 2027: 🌪️ marina v3 onay satırları
                info["hit_lines"] = structure["marina"]["lines"]
            if structure and structure.get("yeni_kategori"):   # 8 Ara: 🆕 Yeni menüsü onay satırları
                info["hit_lines"] = structure["yeni_kategori"]["lines"]
            if structure and structure.get("hat1"):   # 9 Ara: HAT 1 onay satırları
                info["hit_lines"] = structure["hat1"]["lines"]
            if structure and structure.get("hat2"):   # 16 Ara: HAT 2 onay satırları
                info["hit_lines"] = structure["hat2"]["lines"]
            if structure and structure.get("kayitli"):   # 16 Ara: /kayitli onay satırları
                info["hit_lines"] = structure["kayitli"]["lines"]
            if structure and info.get("hit_lines"):   # 22 Ara (madde 4.2): açılışta "already" olmadan çarpma fiili
                from core.acilis_kapisi import onay_warning_line
                _warn = onay_warning_line(info.get("prompt", ""), structure)
                if _warn and _warn not in info["hit_lines"]:
                    info["hit_lines"] = f"{info['hit_lines']}\n{_warn}"
            meta.update({"final_prompt": info["prompt"], "story": info.get("story", ""),
                         "style_suffix": info.get("style_suffix", ""), "preflight": info.get("preflight") or {}})
            await asyncio.to_thread(tracker.record_final_prompt, info["prompt"], selection, commit)
            if info.get("story_source"):   # 17 Eki: Notion "Hikâye kaynağı" alanı (ayrı istek; jsonl kaydı da sürer)
                await asyncio.to_thread(tracker.record_story_source, info["story_source"])
            if structure and structure.get("env_option"):   # 18 Eki (3): Notion "Ortam" (bombalar / kül bulutu)
                await asyncio.to_thread(tracker.record_env_option, structure["env_option"])
            await asyncio.to_thread(tracker.append_body, [format_final_prompt(info)])
            await _report(reporter.final_prompt(info))
            # 16 Ara (Aşama 6): Onay'da Kie kredisi (üretim başında okunan; ek çağrı yok) + 💾 Kaydet / otomatik kayıt
            info["kie_credit"] = meta.get("credit_before")
            info["kayit"] = {"info": {k: info.get(k) for k in ("prompt", "story", "style_suffix")},
                             "structure": {"axes_json": (structure or {}).get("axes_json") or ""},
                             "event": selection.get("event") or "", "domain": selection.get("domain_id") or "",
                             "page_id": tracker.page_id or ""}
            meta["_kayit"] = info["kayit"]
            meta["stage"] = STAGE_APPROVAL
            if reporter.needs_approval:
                await asyncio.to_thread(tracker.update_status, STATUS_AWAITING_APPROVAL)
                if not await reporter.approve(info):
                    raise SubmissionCancelled("Kie gönderimi onaylanmadı (iptal veya onay süresi doldu)")
            meta["stage"] = STAGE_KIE

        async def on_task_created(task_id: str, info: dict) -> None:
            """Polling başlamadan task ID'yi kalıcı yaz: restart olursa kurtarma buradan devam eder."""
            nonlocal archive_dir
            meta["credit_spent"] = True   # 16 Ara (4): Kie task açıldı (ücretli)
            meta.update({"task_id": task_id, "task_created_at": datetime.now(timezone.utc).isoformat(),
                         "notion_page_id": tracker.page_id or "", "status": "video_uretiliyor"})
            try:
                archive_dir = archive_dir or new_archive_dir(meta.get("domain", ""), task_id)
                write_meta(archive_dir, meta)
            except OSError as e:
                log.warning(f"⚠️ meta.json yazılamadı: {e}")
            await asyncio.to_thread(tracker.record_task, task_id)
            if structure and structure.get("kayitli"):   # 16 Ara ek talimat: /kayitli prompt'u Kie'ye gitti
                import core.kayitli as kayit
                await asyncio.to_thread(kayit.mark_used, structure["kayitli"].get("id") or "")

        # Hikaye + stil eki ayrı gider: preflight/retry sadece hikayeyi yeniden yazar (TUR 12)
        has_split = "story" in scenes[0] and "style_suffix" in scenes[0]
        video_url = await kie.create_video(
            model=settings.DEFAULT_MODEL,
            prompt=scenes[0]["story"] if has_split else scenes[0]["prompt"],
            style_suffix=scenes[0]["style_suffix"] if has_split else "",
            # Rewrite sonrası aynı kalite kapıları (TUR 21)
            story_validator=make_story_validator(prompt_data.get("gate_context")) if has_split else None,
            orientation=settings.DEFAULT_ORIENTATION,
            duration=scenes[0].get("duration", settings.DEFAULT_DURATION),
            audio=settings.DEFAULT_AUDIO,
            resolution=settings.DEFAULT_RESOLUTION,
            before_submit=before_submit,
            on_task_created=on_task_created,
            story_rewriter=structured_rewriter if structure else None,
        )
        video_urls = [video_url]
        meta["stage"] = STAGE_DELIVERY

        await asyncio.to_thread(tracker.update_with_video, video_urls[0])
        log.info(f"✅ {settings.DEFAULT_DURATION}s video hazır")

        # ── Güvenlik Telemetrisi ──
        try:
            preflight_meta = getattr(kie, '_last_preflight_meta', {})
            if preflight_meta and preflight_meta.get('risk_score', 0) > 0:
                safety_data = {
                    "preflight_risk_score": preflight_meta.get('risk_score', 0),
                    "preflight_rewritten": preflight_meta.get('rewritten', False),
                    "preflight_advisory_risky": bool(preflight_meta.get('advisory') and preflight_meta.get('risky')),
                    "rejection_reasons": preflight_meta.get('risk_reasons', []),
                }
                await asyncio.to_thread(tracker.update_with_safety_info, safety_data)
        except Exception as e:
            log.debug(f"Güvenlik telemetrisi hatası (önemsiz): {e}")

        # ── ADIM 4: Video indir + kalıcı arşiv ──
        log.info("📥 Video indiriliyor...")
        status.step("indirme")
        final_video_url = video_urls[0]
        video_path = await asyncio.to_thread(download_video, final_video_url)
        video_paths.append(video_path)
        archived_path = ""
        if video_path and os.path.exists(video_path):
            try:
                archive_dir = archive_dir or new_archive_dir(meta.get("domain", ""), meta.get("task_id", ""))
                archived_path = save_video(archive_dir, video_path)
            except OSError as e:
                log.warning(f"⚠️ Video arşive kopyalanamadı: {e}")
        meta.update({"video_cdn_url": final_video_url, "credit_after": await _credit(kie)})

        # ── Hareket profili (TUR 9): açılış durgunluğu istatistiği, Kie harcamadan ──
        camera = combo_key.split("|")[-1] if combo_key else ""
        try:
            motion = await asyncio.to_thread(motion_profile, video_path)
            motion_text = format_motion(motion, camera)
        except Exception as me:
            motion_text = f"ölçülemedi: {me}"
            log.warning(f"⚠️ Hareket profili ölçülemedi: {me}")
        await asyncio.to_thread(tracker.update_with_motion, motion_text)
        meta["motion"] = motion_text

        saved_local_path = archived_path or video_path
        if output_path:
            shutil.copy(video_path, output_path)
            saved_local_path = output_path
            log.info(f"💾 Video yerel hedefe kopyalandı: {output_path}")

        status.skip("montaj", "Tek kesintisiz çekim, montaj yok")

        # ── ADIM 5: YouTube upload (Shorts) — sadece YAYIN modu ve kilit açıksa ──
        youtube_url = ""
        if not upload_active:
            status.skip("youtube", "TEST modu / yayın kilidi, yükleme atlandı")
        if upload_active:
            status.step("youtube")
            log.info("📺 YouTube Shorts olarak yükleniyor...")
            await asyncio.to_thread(tracker.update_status, "Yükleniyor")
            try:
                youtube_url = await upload_to_youtube(
                    video_path, prompt_data, is_shorts=True
                )
                if youtube_url:
                    await asyncio.to_thread(tracker.update_with_youtube, youtube_url)
                    log.info(f"✅ YouTube'a yüklendi: {youtube_url}")
            except Exception as ue:
                log.error(f"❌ YouTube upload adımı başarısız oldu: {ue}", exc_info=True)
                status.step_error("youtube", str(ue))
                # Video üretimi başarılı oldu, sadece YouTube yüklemesi başarısız.
                # Pipeline çökmez; Adım 6'ya devam ederek Notion'da '✅ Tamamlandı (Upload Başarısız)' kaydı açılır.

        if upload_active and not youtube_url:
            status.step_error("youtube", "YouTube URL dönmedi")
        status.manual("instagram", "Manuel: videoyu @deepmyster Instagram hesabında elle paylaş")

        # ── ADIM 6: Tamamlandı ──
        elapsed = time.time() - start_time

        if not youtube_url:
            if upload_active:
                await asyncio.to_thread(tracker.update_status, "✅ Tamamlandı (Upload Başarısız)")
            else:
                await asyncio.to_thread(tracker.update_status, STATUS_TEST_DONE)
        else:
            await asyncio.to_thread(tracker.update_status, "✅ Tamamlandı")

        meta.update({"status": "tamamlandi", "youtube_url": youtube_url, "elapsed_s": round(elapsed, 1),
                     "notion_page_id": tracker.page_id or "", "finished_at": datetime.now(timezone.utc).isoformat()})
        if archive_dir:
            try:
                write_meta(archive_dir, meta)
            except OSError as e:
                log.warning(f"⚠️ meta.json yazılamadı: {e}")

        status.finish(youtube_url)
        log.info(f"🎉 Pipeline tamamlandı! ({elapsed:.0f}s)")
        log.info(f"   📺 {youtube_url or 'Upload atlandı (TEST / kilit)'}")
        log.info(f"   🎬 Başlık: {prompt_data.get('youtube_title', 'N/A')}")
        log.info(f"   💾 Arşiv: {archive_dir or saved_local_path}")

        return {
            "success": True,
            "youtube_url": youtube_url,
            "title": prompt_data.get("youtube_title", ""),
            "scenario": prompt_data.get("scenario_summary", ""),
            "combo_key": combo_key,
            "clip_count": clip_count,
            "total_duration": total_duration,
            "elapsed": elapsed,
            "prompt": meta.get("final_prompt") or (scenes[0]["prompt"] if scenes else ""),
            "description": prompt_data.get("youtube_description", ""),
            "tags": prompt_data.get("tags", []),
            # 21 Eki (Aşama 7): Telegram caption bloğu + Yeni caption için adaylar (GPT çağrısı yok)
            "caption": prompt_data.get("caption"),
            "caption_block": prompt_data.get("caption_block", ""),
            "caption_state": prompt_data.get("caption_state"),
            "model": settings.DEFAULT_MODEL,
            "resolution": settings.DEFAULT_RESOLUTION,
            "video_path": saved_local_path,
            "video_cdn_url": final_video_url,
            "privacy": settings.YOUTUBE_PRIVACY,
            "mode": mode,
            "task_id": meta.get("task_id", ""),
            "notion_page_id": tracker.page_id or "",
            "archive_dir": archive_dir,
            # 10 Eki: yapılandırılmış hatta danışman preflight riskli dediyse Telegram sonuç mesajına (YAYIN dahil)
            "preflight_warning": preflight_warning(getattr(kie, "_last_preflight_meta", {}) or {}),
        }

    except SubmissionCancelled as sc:
        log.info(f"✋ Kie gönderimi iptal edildi, kredi harcanmadı: {sc}")
        await asyncio.to_thread(tracker.update_status, STATUS_CANCELLED, {"Hata": _rt(str(sc))})
        status.fail(f"İptal: {sc}")
        return {"success": False, "reason": "cancelled", "error": str(sc), "notion_page_id": tracker.page_id or "",
                **_fail_meta(meta)}

    except StructureError as se:
        # Yapılandırılmış hat: son denetim, şema, havuz ya da ikinci ret. Yeni senaryo denenmez (4 Eki).
        log.error(f"🧱 Yapılandırılmış hat durdu, Kie'ye gönderilmedi: {se}")
        if tracker.page_id:
            await asyncio.to_thread(tracker.update_with_error, str(se))
        status.fail(str(se))
        return {"success": False, "reason": "structure_check", "error": f"Kie'ye gönderilmedi: {se}",
                **_fail_meta(meta)}

    except EventMismatchError as em:
        log.error(f"🚫 Zorunlu olay denetimi: {em}")
        await asyncio.to_thread(tracker.update_with_error, str(em))
        status.fail(str(em))
        return {"success": False, "reason": "event_mismatch", "error": str(em), **_fail_meta(meta)}

    except KieTimeoutError as te:
        # Kayıt hata olarak kapatılmaz: "Video Üretiliyor" + Kie Task ID ile kalır, kurtarma devam eder
        log.warning(f"⏳ Kie zaman aşımı, task ID ile devam edilecek: {te.task_id}")
        status.fail(f"Kie zaman aşımı, task {te.task_id} takip ediliyor")
        note = _autosave(meta, "⏳ zaman aşımı")
        return {"success": False, "reason": "kie_timeout", "error": str(te) + note, "task_id": te.task_id,
                "notion_page_id": tracker.page_id or "", "mode": mode, "archive_dir": archive_dir}

    except (ContentFilterError, PreflightError) as err:
        # Senaryoya bağlı ret: bu denemenin Notion kaydı hata olarak kapanır (eskiden
        # "Video Üretiliyor"da takılı kalıyordu), run_pipeline yeni senaryo dener (TUR 13).
        if combo_key:
            err.combo_key = combo_key
        err.stage, err.credit_spent = meta.get("stage") or "", bool(meta.get("credit_spent"))   # 16 Ara (4)
        label = f"Preflight ({err.kind})" if isinstance(err, PreflightError) else "Kie içerik filtresi"
        await asyncio.to_thread(tracker.update_with_error, f"{label}: {err}")
        status.fail(f"{label}: {err}")
        _autosave(meta, "🚫 Kie reddi")
        raise

    except DoluSahneError as dse:
        # 17 Ara toplu (madde 1): 20 denemede dolu sahne şartını sağlayan kombinasyon yok; Kie'ye gönderilmedi
        log.error(f"🚫 {dse} · " + "; ".join(dse.problems))
        if tracker.page_id:
            await asyncio.to_thread(tracker.update_with_error, f"{dse} · " + "; ".join(dse.problems))
        status.fail(str(dse))
        return {"success": False, "reason": "dolu_sahne", "error": str(dse), **_fail_meta(meta)}

    except NoValidScenarioError as nvse:
        elapsed = time.time() - start_time
        log.error(f"🚫 Kalite kapısından geçen senaryo yok ({elapsed:.1f}s): {nvse}")
        # TUR 29: "Boş Cron" kaydı açılmaz (cron yok); ayrıntı Telegram'a ve loga gider
        if tracker.page_id:
            await asyncio.to_thread(tracker.update_with_error, str(nvse))
        status.fail(f"Kalite kapısından geçen senaryo yok: {nvse}")
        return {"success": False, "reason": "no_valid_scenario", "error": str(nvse),
                "error_summary": nvse.short_summary(), **_fail_meta(meta)}   # Telegram'a kısa özet (TUR 25)

    except Exception as e:
        elapsed = time.time() - start_time
        error_msg = str(e)
        log.error(f"❌ Pipeline HATASI ({elapsed:.1f}s): {error_msg}", exc_info=True)
        await asyncio.to_thread(tracker.update_with_error, error_msg)
        status.fail(error_msg)
        note = _autosave(meta, "❌ hata")
        if isinstance(e, ApprovalMissingError):   # 16 Ara (4): ✋ Onay kapısı Kie çağrısını reddetti
            meta["stage"] = STAGE_APPROVAL
        return {"success": False, "error": error_msg + note, **_fail_meta(meta)}

    finally:
        # Geçici indirme her modda silinir (TUR 29: TEST'te sızıyordu); kalıcı kopya arşivde
        for vp in video_paths:
            if vp != output_path:
                cleanup_video(vp)


# ────────────────────────────────────────
# ♻️ KURTARMA (TUR 29)
# ────────────────────────────────────────

async def recover_pending_tasks(on_video=None, kie: KieClient | None = None, poll_attempts: int | None = None,
                                only_page_id: str | None = None) -> list[dict]:
    """Restart veya Kie zaman aşımından kalan kayıtları tamamlar. Yeni ücretli çağrı YAPMAZ.

    - "✋ Onay Bekliyor": Kie hiç çağrılmadı; sessizce "❌ İptal" olur.
    - "Video Üretiliyor" + Kie Task ID: task beklenir, video indirilir ve arşivlenir, Notion kapanır,
      on_video(item) çağrılır (bot videoyu Telegram'a gönderir). YouTube'a YÜKLENMEZ.
    - Task ID'si olmayan eski kayıtlar atlanır (elle temizlenir).
    """
    kie = kie or KieClient()
    results = []
    try:
        records = await asyncio.to_thread(NotionTracker.find_by_status,
                                          [STATUS_VIDEO_GENERATING, STATUS_AWAITING_APPROVAL])
    except Exception as e:
        log.warning(f"⚠️ Kurtarma: Notion sorgusu başarısız: {e}")
        return results
    for rec in records:
        if only_page_id and rec["page_id"].replace("-", "") != only_page_id.replace("-", ""):
            continue
        tracker = NotionTracker(page_id=rec["page_id"])
        item = {"page_id": rec["page_id"], "task_id": rec["task_id"], "title": rec["title"], "mode": rec["mode"]}
        if rec["status"] == STATUS_AWAITING_APPROVAL:
            await asyncio.to_thread(tracker.update_status, STATUS_CANCELLED, {
                "Hata": _rt("Onay beklerken bot yeniden başladı; Kie çağrılmadı, kredi harcanmadı.")})
            results.append({**item, "action": "cancelled"})
            continue
        if not rec["task_id"]:
            log.info(f"♻️ Kurtarma: task ID'siz eski kayıt atlandı: {rec['title'][:60]}")
            results.append({**item, "action": "skipped_no_task"})
            continue
        try:
            url = await kie.wait_for_task(rec["task_id"], max_attempts=poll_attempts)
        except KieTimeoutError:
            results.append({**item, "action": "still_running"})
            continue
        except Exception as e:
            await asyncio.to_thread(tracker.update_with_error, f"Kurtarma: Kie task başarısız: {e}")
            results.append({**item, "action": "failed", "error": str(e)})
            continue
        path = ""
        try:
            path = await asyncio.to_thread(download_video, url)
            domain = (rec["combo_key"].split("|")[0] if rec["combo_key"] else "") or "kurtarma"
            archive_dir = new_archive_dir(domain, rec["task_id"])
            archived = save_video(archive_dir, path)
            prompt = ""
            try:
                prompt = (await kie.get_task(rec["task_id"])).get("prompt", "")
            except Exception as e:
                log.warning(f"⚠️ Kurtarma: task prompt'u okunamadı: {e}")
            write_meta(archive_dir, {"mode": rec["mode"] or "bilinmiyor", "task_id": rec["task_id"],
                                     "notion_page_id": rec["page_id"], "combo_key": rec["combo_key"],
                                     "title": rec["title"], "final_prompt": prompt, "video_cdn_url": url,
                                     "model": settings.DEFAULT_MODEL, "resolution": settings.DEFAULT_RESOLUTION,
                                     "commit": current_commit(), "recovered": True, "status": "kurtarildi",
                                     "finished_at": datetime.now(timezone.utc).isoformat()})
        except Exception as e:
            await asyncio.to_thread(tracker.update_with_error, f"Kurtarma: video indirilemedi: {e}")
            results.append({**item, "action": "failed", "error": str(e)})
            continue
        finally:
            if path:
                cleanup_video(path)
        await asyncio.to_thread(tracker.update_status, STATUS_RECOVERED, {"Video URL": {"url": url}})
        done = {**item, "action": "recovered", "video_path": archived, "archive_dir": archive_dir, "video_url": url}
        log.info(f"♻️ Kurtarıldı: {rec['title'][:60]} (task {rec['task_id']})")
        if on_video:
            try:
                await on_video(done)
            except Exception as e:
                log.warning(f"⚠️ Kurtarılan video gönderilemedi: {e}")
        results.append(done)
    return results


# ────────────────────────────────────────
# 🏥 SİSTEM SAĞLIK KONTROLÜ
# ────────────────────────────────────────

def health_check():
    """Sistem sağlık kontrolü — tüm servisleri test eder."""
    checks = []

    # Config
    checks.append(("Config Boot", True, f"ENV={settings.ENV}"))

    # OpenAI
    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        checks.append(("OpenAI API Key", not settings.OPENAI_API_KEY.startswith("sk-test"), ""))
    except Exception as e:
        checks.append(("OpenAI", False, str(e)))

    # Kie AI
    checks.append(("Kie AI API Key", not settings.KIE_API_KEY.startswith("test-"), ""))

    # YouTube
    yt_ok = bool(settings.YOUTUBE_CLIENT_ID and settings.YOUTUBE_CLIENT_SECRET and settings.YOUTUBE_REFRESH_TOKEN)
    checks.append(("YouTube OAuth2", yt_ok, f"Upload: {'Aktif' if settings.YOUTUBE_ENABLED else 'Kapalı'}"))

    # Notion
    checks.append(("Notion", settings.NOTION_ENABLED, f"DB: {settings.NOTION_DB_ID[:8]}..." if settings.NOTION_DB_ID else "DB yok"))

    # Replicate
    checks.append(("Replicate", not settings.REPLICATE_API_TOKEN.startswith("test-"), ""))

    # FFmpeg
    checks.append(("FFmpeg", settings.FFMPEG_AVAILABLE, "Opsiyonel"))

    print("\n🏥 Sistem Sağlık Raporu — DeepMyster V3 (Yeni Referans Standardı)\n" + "=" * 60)
    all_ok = True
    for name, ok, detail in checks:
        icon = "✅" if ok else "❌"
        detail_str = f" — {detail}" if detail else ""
        print(f"  {icon} {name}{detail_str}")
        if not ok and name not in ("FFmpeg",):
            all_ok = False

    print("=" * 60)
    if all_ok:
        print("✅ Tüm kritik sistemler hazır!")
    else:
        print("❌ Bazı sistemler hazır değil — yukarıdaki hataları kontrol edin.")
    print()

    return all_ok


# ────────────────────────────────────────
# 🚀 ENTRY POINT
# ────────────────────────────────────────

def main():
    """CLI entry point (elle çalıştırma; Railway bot.py çalıştırır)."""
    parser = argparse.ArgumentParser(
        description="DeepMyster V3 — Yeni Referans Standardı Günlük Otonom Video Pipeline"
    )
    parser.add_argument("--dry-run", action="store_true", help="Gerçek üretim yapmadan test")
    parser.add_argument("--no-upload", action="store_true", help="Gerçek video üret ama YouTube'a yükleme")
    parser.add_argument("--output", type=str, default="", help="Üretilen videoyu kaydedecek dosya yolu")
    parser.add_argument("--check", action="store_true", help="Sistem sağlık kontrolü")
    args = parser.parse_args()

    if args.check:
        health_check()
        return

    # Canlı durum dosyası (dashboard.html okur). Sadece CLI'dan; testler run_pipeline'ı doğrudan çağırır.
    status.enable(os.environ.get("STATUS_FILE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "status.json"))
    try:
        result = asyncio.run(run_pipeline(dry_run=args.dry_run, skip_upload=args.no_upload, output_path=args.output))
    except BaseException as e:   # Ctrl+C dahil: çalışan adım "çalışıyor"da takılı kalmasın
        status.fail(f"Süreç durduruldu: {type(e).__name__}: {e}")
        raise
    if result and not result.get("success") and status.data.get("state") == "running":
        status.fail(result.get("error") or result.get("reason") or "Bilinmeyen hata")

    if result and result.get("success"):
        log.info("🎉 DeepMyster video pipeline başarıyla tamamlandı!")
        sys.exit(0)
    else:
        error = result.get("error", "Bilinmeyen hata") if result else "Pipeline sonuç döndürmedi"
        log.error(f"💥 Pipeline başarısız: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
