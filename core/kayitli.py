"""Kayıtlı prompt'lar (16 Ara 2026, Bahadır, birleşik talimat Aşama 6).

- 💾 Kaydet: ✋ Onay mesajındaki düğme; tam prompt + mod + coğrafya + kamera + tarih saklanır.
- Otomatik kayıt: Kie reddi (içerik filtresi / preflight), hata veya zaman aşımında Kie'ye gidecek prompt saklanır.
- /kayitli: son kayıtlar listelenir; seçilen prompt yeni bir ✋ Onay'da AYNEN döner, Onay'sız Kie'ye asla gitmez.

Depo: tek JSON dosyası (KAYITLI_PROMPT_PATH ortam değişkeni; yoksa data/kayitli_promptlar.json). Railway'de kalıcı
olması için bu yol bir volume'a gösterilmeli; yoksa yeniden deploy'da liste sıfırlanır (rapordaki açık karar).
Yazma/okuma hatası üretimi asla durdurmaz.
"""
from __future__ import annotations

import json
import os
import secrets
import sys
import threading
from datetime import datetime, timezone

from logger import get_logger

log = get_logger("kayitli")

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data",
                            "kayitli_promptlar.json")
MAX_KAYIT = 200          # dosyada tutulan en fazla kayıt (en eskiler düşer)
LISTE_SAYISI = 10        # /kayitli'de gösterilen son kayıt sayısı
NEDEN_ELLE = "💾 elle"
NEDEN_RET = "🚫 Kie reddi"
NEDEN_HATA = "❌ hata"
NEDEN_ZAMAN = "⏳ zaman aşımı"
_LOCK = threading.Lock()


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


def save(info: dict, structure: dict | None, reason: str, event: str = "", domain: str = "",
         page_id: str = "") -> str | None:
    """Kaydı ekler, kimliğini döner (yazılamazsa None). info: Kie'ye gidecek prompt / story / style_suffix."""
    p = path()
    prompt = (info or {}).get("prompt") or ""
    if not p or not prompt:
        return None
    rec = {"id": secrets.token_hex(4), "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "reason": reason, "event": event or "", "domain": domain or "", "page_id": page_id or "",
           "prompt": prompt, "story": info.get("story") or "", "style_suffix": info.get("style_suffix") or "",
           **axes_of(structure)}
    with _LOCK:
        try:
            rows = _read(p)
            if any(r.get("prompt") == prompt and r.get("reason") == reason for r in rows[-20:]):
                return next(r["id"] for r in reversed(rows) if r.get("prompt") == prompt)   # aynı kayıt iki kez yok
            rows = (rows + [rec])[-MAX_KAYIT:]
            os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(rows, f, ensure_ascii=False, indent=1)
            os.replace(tmp, p)
        except OSError as e:
            log.warning(f"⚠️ Prompt kaydedilemedi: {e}")
            return None
    log.info(f"💾 Prompt kaydedildi ({reason}): {rec['id']}")
    return rec["id"]


def recent(n: int = LISTE_SAYISI) -> list[dict]:
    p = path()
    if not p:
        return []
    with _LOCK:
        rows = _read(p)
    return list(reversed(rows))[:n]


def get(rid: str) -> dict | None:
    p = path()
    if not p or not rid:
        return None
    with _LOCK:
        rows = _read(p)
    return next((r for r in rows if r.get("id") == rid), None)


def label(rec: dict) -> str:
    """Liste düğmesi: tarih · neden · mod · coğrafya · kamera (kısa)."""
    ts = (rec.get("ts") or "")[:16].replace("T", " ")
    parts = [ts, rec.get("reason") or "", rec.get("mod") or rec.get("event") or "", rec.get("cografya") or "",
             rec.get("kamera") or ""]
    return " · ".join(x for x in parts if x)[:60]


# ── /kayitli ile seçilen prompt'un üretim sahnesi: hikâye + stil eki + prompt AYNEN (yeniden kurulum yok) ──────────
DOMAIN = "kayitli_prompt"


def build_scene(rid: str) -> dict:
    import core.event_structure as es
    from core.skeleton_pipeline import SKELETON_CAMERA
    rec = get(rid)
    if not rec:
        raise es.StructureError(f"kayıtlı prompt yok ({rid})")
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
    return []
