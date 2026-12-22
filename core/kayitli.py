"""Kayıtlı prompt'lar (16 Ara 2026, Bahadır, birleşik talimat Aşama 6; 16 Ara ek talimat: Notion kalıcılığı).

- 💾 Kaydet: ✋ Onay mesajındaki düğme; tam prompt + mod + coğrafya + kamera + tarih saklanır.
- Otomatik kayıt: Kie reddi (içerik filtresi / preflight), hata veya zaman aşımında Kie'ye gidecek prompt saklanır.
- /kayitli: son kayıtlar listelenir; seçilen prompt yeni bir ✋ Onay'da AYNEN döner, Onay'sız Kie'ye asla gitmez.
  Kie'ye gönderilince (task açılınca) kayıt "Kullanıldı" işaretlenir.

Depo (ek talimat): Notion "Kayıtlı Promptlar" veritabanı (Paylaşımlar ile aynı üst sayfa, "DeepMyster Youtube
Otomasyonu"). Alanlar: Başlık, Prompt, Mod, Coğrafya, Kamera, Kaynak, Tarih, Kullanıldı. Üretime geri getirmek için
gereken teknik bilgi (olay, domain, hikâye/stil eki sınırı, üretim kaydı) sayfa gövdesinde tek satır JSON'dur.
Notion'a yazılamazsa kayıt yerel JSON dosyasına yedeklenir (KAYITLI_PROMPT_PATH; yoksa data/kayitli_promptlar.json)
ve kullanıcıya "⚠️ Notion'a kaydedilemedi, yerel yedekte" denir. Yerel dosyada Notion'a taşınmamış kayıt varsa bot
açılışında Notion'a taşınır (migrate_local); dosyadan hiçbir şey silinmez, taşınan kayda notion_id yazılır.
Testler gerçek Notion'a çıkmaz: unittest altında _notion yamalanmadıkça Notion kapalıdır.
Yazma/okuma hatası üretimi asla durdurmaz.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import sys
import threading
from datetime import datetime, timedelta, timezone

from logger import get_logger

log = get_logger("kayitli")

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data",
                            "kayitli_promptlar.json")
# Notion "Kayıtlı Promptlar" veritabanı (16 Ara 2026'da bot anahtarıyla oluşturuldu). NOTION_DB_KAYITLI ile değişir.
NOTION_DB_ID = os.environ.get("NOTION_DB_KAYITLI", "437d048d-625e-8165-8b7a-e3c3044632b9")
MAX_KAYIT = 200          # yerel yedek dosyada tutulan en fazla kayıt (en eskiler düşer)
LISTE_SAYISI = 10        # /kayitli'de gösterilen son kayıt sayısı
NEDEN_ELLE = "💾 elle"
NEDEN_RET = "🚫 Kie reddi"
NEDEN_HATA = "❌ hata"
NEDEN_ZAMAN = "⏳ zaman aşımı"
# Notion "Kaynak" select seçenekleri (ek talimat: 💾 Kaydet / Kie hatası / Zaman aşımı)
KAYNAK_KAYDET = "💾 Kaydet"
KAYNAK_HATA = "Kie hatası"
KAYNAK_ZAMAN = "Zaman aşımı"
KAYNAK = {NEDEN_ELLE: KAYNAK_KAYDET, NEDEN_RET: KAYNAK_HATA, NEDEN_HATA: KAYNAK_HATA, NEDEN_ZAMAN: KAYNAK_ZAMAN}
YEREL_UYARI = "⚠️ Notion'a kaydedilemedi, yerel yedekte"
META_PREFIX = "kayit_meta: "   # sayfa gövdesindeki teknik satır
TR_TZ = timezone(timedelta(hours=3))
_LOCK = threading.Lock()
_CACHE: dict[str, dict] = {}   # bu süreçte okunan/yazılan kayıtlar (kimlik -> kayıt); Onay öncesi tekrar okumayı azaltır
_NOTION_ID_RE = re.compile(r"^[0-9a-f]{32}$")


# ── Notion erişimi (testlerde yamalanır; yamalanmamışsa unittest altında kapalı) ─────────────────────────────────────
def _real_notion(method: str, url: str, **kwargs) -> dict:
    from infrastructure.notion_logger import _notion_request
    return _notion_request(method, url, **kwargs)


_notion = _real_notion
NOTION_API_URL = "https://api.notion.com/v1"


def notion_on() -> bool:
    if not NOTION_DB_ID:
        return False
    if _notion is _real_notion:
        if "unittest" in sys.modules:   # testler gerçek Notion'a çıkmaz
            return False
        try:
            from config import settings
            return bool(settings.NOTION_TOKEN)
        except Exception:   # noqa: BLE001
            return False
    return True


def is_notion_id(rid: str | None) -> bool:
    return bool(rid) and bool(_NOTION_ID_RE.match(rid))


def is_local(rid: str | None) -> bool:
    """Kayıt yerel yedekte mi (Notion'a yazılamamış)."""
    return bool(rid) and not is_notion_id(rid)


def path() -> str | None:
    p = os.environ.get("KAYITLI_PROMPT_PATH")
    if p:
        return p
    if "unittest" in sys.modules:   # testler gerçek dosyaya yazmaz (yol testte ortam değişkeniyle verilir)
        return None
    return DEFAULT_PATH


def _read(p: str) -> list[dict]:
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as e:
        log.warning(f"⚠️ Kayıtlı prompt dosyası okunamadı: {e}")
        return []


def _write(p: str, rows: list[dict]) -> None:
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def axes_of(structure: dict | None) -> dict:
    """Mod / coğrafya / kamera (Notion "Eksenler" JSON'undan; bulunamazsa boş)."""
    out = {"mod": "", "cografya": "", "kamera": ""}
    raw = (structure or {}).get("axes_json") or ""
    try:
        data = json.loads(raw) if raw else {}
    except ValueError:
        data = {}
    axes = data.get("axes") if isinstance(data.get("axes"), dict) else data
    for k in out:
        v = axes.get(k) if isinstance(axes, dict) else None
        if v:
            out[k] = str(v)
    return out


# ── Notion sayfası <-> kayıt ─────────────────────────────────────────────────────────────────────────────────────────
def _chunks(text: str, limit: int = 1900) -> list[str]:
    from infrastructure.notion_logger import _body_chunks
    return _body_chunks(text, limit)


def _rt(text: str) -> list[dict]:
    return [{"type": "text", "text": {"content": c}} for c in _chunks(text or "") if c]


def _mod_name(rec: dict) -> str:
    return rec.get("mod") or rec.get("event") or rec.get("domain") or "kayıtlı"


def title_of(rec: dict) -> str:
    """Başlık: "Mod · Coğrafya · GG.AA SS:DD" (Türkiye saati)."""
    try:
        ts = datetime.fromisoformat(rec.get("ts") or "").astimezone(TR_TZ).strftime("%d.%m %H:%M")
    except ValueError:
        ts = ""
    return " · ".join(x for x in (_mod_name(rec), rec.get("cografya") or "-", ts) if x)


def _meta_line(rec: dict) -> str:
    meta = {"event": rec.get("event") or "", "domain": rec.get("domain") or "", "page_id": rec.get("page_id") or "",
            "reason": rec.get("reason") or "", "story_len": len(rec.get("story") or ""),
            "local_id": rec.get("local_id") or ""}
    return META_PREFIX + json.dumps(meta, ensure_ascii=False)


def _page_body(rec: dict) -> dict:
    sel_mod = _mod_name(rec).replace(",", " ")[:100]   # Notion select adında virgül olamaz
    props = {
        "Başlık": {"title": _rt(title_of(rec))},
        "Prompt": {"rich_text": _rt(rec["prompt"])},
        "Mod": {"select": {"name": sel_mod}},
        "Coğrafya": {"rich_text": _rt(rec.get("cografya") or "")},
        "Kamera": {"rich_text": _rt(rec.get("kamera") or "")},
        "Kaynak": {"select": {"name": KAYNAK.get(rec.get("reason") or "", KAYNAK_HATA)}},
        "Tarih": {"date": {"start": rec.get("ts")}},
        "Kullanıldı": {"checkbox": bool(rec.get("used"))},
    }
    children = [{"object": "block", "type": "paragraph", "paragraph": {"rich_text": _rt(_meta_line(rec))}}]
    return {"parent": {"database_id": NOTION_DB_ID}, "properties": props, "children": children}


def _text(props: dict, name: str, kind: str = "rich_text") -> str:
    return "".join(x.get("plain_text") or x.get("text", {}).get("content", "")
                   for x in (props.get(name) or {}).get(kind) or [])


def _record_from_page(page: dict, meta: dict | None = None) -> dict:
    props = page.get("properties", {})
    rid = (page.get("id") or "").replace("-", "")
    kaynak = ((props.get("Kaynak") or {}).get("select") or {}).get("name") or ""
    meta = meta or {}
    prompt = _text(props, "Prompt")
    story_len = meta.get("story_len") or 0
    story = prompt[:story_len] if story_len else ""
    suffix = prompt[story_len:].strip() if story_len else ""
    return {"id": rid, "ts": ((props.get("Tarih") or {}).get("date") or {}).get("start") or "",
            "reason": meta.get("reason") or {v: k for k, v in KAYNAK.items()}.get(kaynak, kaynak), "kaynak": kaynak,
            "event": meta.get("event") or "", "domain": meta.get("domain") or "", "page_id": meta.get("page_id") or "",
            "prompt": prompt, "story": story, "style_suffix": suffix,
            "mod": ((props.get("Mod") or {}).get("select") or {}).get("name") or "",
            "cografya": _text(props, "Coğrafya"), "kamera": _text(props, "Kamera"),
            "used": bool((props.get("Kullanıldı") or {}).get("checkbox")), "title": _text(props, "Başlık", "title")}


def _page_meta(page_id: str) -> dict:
    try:
        res = _notion("GET", f"{NOTION_API_URL}/blocks/{page_id}/children?page_size=10")
    except Exception as e:   # noqa: BLE001
        log.warning(f"⚠️ Kayıtlı prompt gövdesi okunamadı: {e}")
        return {}
    for b in res.get("results", []):
        txt = "".join(x.get("plain_text") or x.get("text", {}).get("content", "")
                      for x in (b.get(b.get("type") or "") or {}).get("rich_text") or [])
        if txt.startswith(META_PREFIX):
            try:
                return json.loads(txt[len(META_PREFIX):])
            except ValueError:
                return {}
    return {}


def _notion_save(rec: dict) -> str:
    page = _notion("POST", f"{NOTION_API_URL}/pages", json=_page_body(rec))
    return (page.get("id") or "").replace("-", "")


def _local_save(rec: dict) -> str | None:
    p = path()
    if not p:
        return None
    with _LOCK:
        try:
            rows = _read(p)
            if any(r.get("prompt") == rec["prompt"] and r.get("reason") == rec["reason"] and not r.get("notion_id")
                   for r in rows[-20:]):
                return next(r["id"] for r in reversed(rows) if r.get("prompt") == rec["prompt"])   # iki kez yok
            _write(p, (rows + [rec])[-MAX_KAYIT:])
        except OSError as e:
            log.warning(f"⚠️ Prompt yerel yedeğe de kaydedilemedi: {e}")
            return None
    return rec["id"]


def save(info: dict, structure: dict | None, reason: str, event: str = "", domain: str = "",
         page_id: str = "") -> str | None:
    """Kaydı Notion'a yazar, kimliğini döner. Notion'a yazılamazsa yerel yedeğe yazar (is_local(kimlik) True);
    ikisi de olmazsa None. info: Kie'ye gidecek prompt / story / style_suffix."""
    prompt = (info or {}).get("prompt") or ""
    if not prompt:
        return None
    rec = {"id": secrets.token_hex(4), "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "reason": reason, "event": event or "", "domain": domain or "", "page_id": page_id or "",
           "prompt": prompt, "story": info.get("story") or "", "style_suffix": info.get("style_suffix") or "",
           "used": False, **axes_of(structure)}
    if f"{rec['story']} {rec['style_suffix']}".strip() != prompt:   # hikâye + ek prompt'u vermiyorsa tamamı hikâye
        rec["story"], rec["style_suffix"] = prompt, ""
    same = next((k for k, r in _CACHE.items() if r.get("prompt") == prompt and r.get("reason") == reason), None)
    if same:   # aynı prompt aynı nedenle bu süreçte zaten kaydedildi (💾 iki kez basıldı): ikinci kayıt yok
        return same
    if notion_on():
        try:
            rid = _notion_save(rec)
            if rid:
                _CACHE[rid] = {**rec, "id": rid, "kaynak": KAYNAK.get(reason, KAYNAK_HATA)}
                log.info(f"💾 Prompt Notion'a kaydedildi ({reason}): {rid}")
                return rid
        except Exception as e:   # noqa: BLE001
            log.warning(f"⚠️ Prompt Notion'a kaydedilemedi, yerel yedeğe yazılıyor: {e}")
    rid = _local_save(rec)
    if rid:
        _CACHE[rid] = rec
        log.info(f"💾 Prompt yerel yedeğe kaydedildi ({reason}): {rid}")
    return rid


def _local_rows() -> list[dict]:
    p = path()
    if not p:
        return []
    with _LOCK:
        return _read(p)


def recent(n: int = LISTE_SAYISI) -> list[dict]:
    """Son kayıtlar, yeniden eskiye: Notion (Tarih azalan) + Notion'a taşınmamış yerel yedekler."""
    out: list[dict] = []
    if notion_on():
        try:
            res = _notion("POST", f"{NOTION_API_URL}/databases/{NOTION_DB_ID}/query",
                          json={"page_size": n, "sorts": [{"property": "Tarih", "direction": "descending"}]})
            for page in res.get("results", []):
                rec = _record_from_page(page)
                out.append(rec)
        except Exception as e:   # noqa: BLE001
            log.warning(f"⚠️ Kayıtlı promptlar Notion'dan okunamadı, yalnız yerel yedek: {e}")
    local = [r for r in _local_rows() if not r.get("notion_id")]
    out.extend(local)
    out.sort(key=lambda r: r.get("ts") or "", reverse=True)
    return out[:n]


def get(rid: str) -> dict | None:
    if not rid:
        return None
    if rid in _CACHE:
        return _CACHE[rid]
    if is_notion_id(rid):
        if not notion_on():
            return None
        try:
            page = _notion("GET", f"{NOTION_API_URL}/pages/{rid}")
        except Exception as e:   # noqa: BLE001
            log.warning(f"⚠️ Kayıtlı prompt Notion'dan okunamadı: {e}")
            return None
        rec = _record_from_page(page, _page_meta(rid))
        _CACHE[rid] = rec
        return rec
    return next((r for r in _local_rows() if r.get("id") == rid), None)


def mark_used(rid: str) -> bool:
    """Kie'ye gönderildi: Notion'da "Kullanıldı" işaretlenir (yerel kayıtta used=True). Hata üretimi durdurmaz."""
    if not rid:
        return False
    if rid in _CACHE:
        _CACHE[rid]["used"] = True
    if is_notion_id(rid):
        if not notion_on():
            return False
        try:
            _notion("PATCH", f"{NOTION_API_URL}/pages/{rid}", json={"properties": {"Kullanıldı": {"checkbox": True}}})
            return True
        except Exception as e:   # noqa: BLE001
            log.warning(f"⚠️ Kayıtlı prompt 'Kullanıldı' işaretlenemedi: {e}")
            return False
    p = path()
    if not p:
        return False
    with _LOCK:
        try:
            rows = _read(p)
            hit = False
            for r in rows:
                if r.get("id") == rid:
                    r["used"] = hit = True
            if hit:
                _write(p, rows)
            return hit
        except OSError as e:
            log.warning(f"⚠️ Yerel kayıt 'Kullanıldı' işaretlenemedi: {e}")
            return False


def migrate_local() -> int:
    """Yerel dosyada Notion'a taşınmamış kayıtları Notion'a yazar (bot açılışında). Dosyadan silmez; taşınan kayda
    notion_id yazılır, böylece ikinci kez taşınmaz. Taşınan kayıt sayısını döner."""
    p = path()
    if not p or not notion_on():
        return 0
    with _LOCK:
        rows = _read(p)
        moved = 0
        for r in rows:
            if r.get("notion_id") or not r.get("prompt"):
                continue
            try:
                nid = _notion_save({**r, "local_id": r.get("id") or ""})
            except Exception as e:   # noqa: BLE001
                log.warning(f"⚠️ Yerel kayıt Notion'a taşınamadı ({r.get('id')}): {e}")
                break
            if nid:
                r["notion_id"] = nid
                moved += 1
        if moved:
            try:
                _write(p, rows)
            except OSError as e:
                log.warning(f"⚠️ Taşıma işareti yerel dosyaya yazılamadı: {e}")
    if moved:
        log.info(f"💾 {moved} yerel kayıtlı prompt Notion'a taşındı")
    return moved


def label(rec: dict) -> str:
    """Liste düğmesi: Notion başlığı (Mod · Coğrafya · GG.AA SS:DD) + kaynak + kullanıldı; yerel yedekte 📁."""
    base = rec.get("title") or title_of(rec)
    kaynak = rec.get("kaynak") or KAYNAK.get(rec.get("reason") or "", "")
    parts = ["⛔" if pasif_kamera(rec) else "", base, kaynak, "✓ kullanıldı" if rec.get("used") else "",
             "📁 yerel" if is_local(rec.get("id")) else ""]   # 22 Ara (madde 3.2): pasif kamera ⛔
    return " · ".join(x for x in parts if x)[:60]


# ── /kayitli ile seçilen prompt'un üretim sahnesi: hikâye + stil eki + prompt AYNEN (yeniden kurulum yok) ──────────
DOMAIN = "kayitli_prompt"


def pasif_kamera(rec: dict | None) -> str | None:
    """22 Ara 2026 (madde 3.2): kayıtlı Onay'ın kamerası bütün modlarda pasif olan G1 (benzinlik marketi) ya da G4
    (park etmiş araba, ön cam) ise gerekçe; değilse None. Kamera alanı boş eski kayıtlarda prompt metnine bakılır."""
    import core.kamera_simge as ks
    rec = rec or {}
    cam = (rec.get("kamera") or "").strip()
    if ks.eye_pasif(cam):
        return f"{cam}: {ks.eye_pasif(cam)}"
    text = rec.get("prompt") or ""
    for k in ks.EYE_PASIF_22ARA:
        if ks.EYE_CAMERAS[k] in text:
            return f"{k}: {ks.eye_pasif(k)}"
    return None


def build_scene(rid: str) -> dict:
    import core.event_structure as es
    from core.skeleton_pipeline import SKELETON_CAMERA
    rec = get(rid)
    if not rec:
        raise es.StructureError(f"kayıtlı prompt yok ({rid})")
    why = pasif_kamera(rec)
    if why:   # 22 Ara (madde 3.2): pasif kamerayla kaydedilmiş Onay yeniden gönderilmez
        raise es.StructureError(f"kayıtlı prompt gönderilemez, kamera pasif ({why})")
    story, suffix, prompt = rec.get("story") or "", rec.get("style_suffix") or "", rec["prompt"]
    if not story or f"{story} {suffix}".strip() != prompt:   # eski/elle kayıt: tamamı hikâye, ek boş
        story, suffix = prompt, ""
    event = rec.get("event") or "Kayıtlı prompt"
    trace = {"pipeline": "creative", "structured": True, "domain": rec.get("domain") or DOMAIN, "event": event,
             "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None,
             "place": rec.get("cografya") or "-", "outcome": "-", "recent_count": 0, "mode": "kayitli",
             "kayit_id": rid}
    tb = {"id": rid, "prompt": prompt, "story": story, "suffix": suffix,
          "lines": "\n".join([f"Mod: 💾 Kayıtlı prompt ({rid}, {label(rec)})",
                              "Prompt kayıttaki haliyle AYNEN; hiçbir yuva yeniden seçilmedi.",
                              f"Kelime: {len(prompt.split())} · karakter: {len(prompt)}"])}
    structure = {"kayitli": tb, "axes_json": "", "axes_line": None,
                 "environment": f"Kayıtlı prompt {rid}", "story_source": f"Hikâye: kayıtlı prompt {rid} (birebir)",
                 "story_source_kind": "code", "caption_info": {"opening": story, "people": None, "kadraj": None},
                 "caption_candidates": None}
    return {"domain": rec.get("domain") or DOMAIN, "event": event, "ship": None, "spot": "kayıtlı prompt",
            "story": story, "plain_story": story, "style_suffix": suffix, "prompt": prompt,
            "combo_key": f"{rec.get('domain') or DOMAIN}|none|kayitli|{rid}", "trace": trace,
            "structure": structure, "axes_json": "", "notion_event": rec.get("event") or None}


def issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin kayıttakiyle birebir aynı mı."""
    tb = structure.get("kayitli") or {}
    rec = get(tb.get("id") or "")
    if not rec:
        return [f"kayıtlı prompt bulunamadı ({tb.get('id')})"]
    if info.get("prompt") != rec["prompt"] or info.get("prompt") != tb.get("prompt"):
        return ["prompt kayıttakiyle birebir aynı değil"]
    why = pasif_kamera(rec)
    if why:   # 22 Ara (madde 3.2)
        return [f"kamera pasif ({why})"]
    return []
