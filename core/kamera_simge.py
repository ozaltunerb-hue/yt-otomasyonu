"""Kamera çeşitliliği + simge yapı zorunluluğu (10 Ara 2026, Bahadır). İki kalıcı kural, tüm aktif üretim modları:

1. KAMERA ÇEŞİTLİLİĞİ: hit kalıbı kalır, kamera her üretimde farklı açıdan çeker. Her modda hit/mevcut kamera (K1)
   + en az iki yeni konum, hepsi YÜKSEK ve SABİT:
     K2 rolü: aynı yükseklikte, sokağın/meydanın KARŞI köşesindeki binanın üst katı ya da çatı terası, çapraz bakış.
     K3 rolü: daha yüksek ve daha geride geniş bakış; olayın tamamı ve arka plandaki simge yapı kadrajda.
   Alçak / göz hizası / yerden açı yok (CAMERA_BAD_RX). Kamera, modun bir önceki üretimindeki kamerayla aynı olamaz;
   kamera + coğrafya birleşimi paylaşılmış bir videoyla aynı olamaz (Aşama 4 kalıcı kuralına ek).
2. SİMGE YAPI ZORUNLU: her aktif coğrafyanın setting metninde dünyaca tanınan gerçek bir simge yapı arka planda geçer
   ve "landmark" alanına yazılır. Simge yapı asla hedef/beat değildir; MOD_EK'te "The [landmark] stays standing and
   untouched in the background." (sınır için kısa hali). Simge yapısı olayla uyuşmayan coğrafya PASİF (silinmez).

Bu modül yalnız ortak sabitleri, seçim yardımcılarını ve testlerin tüm aktif modları tek yerden gezdiği görünümü
(views) tutar; her modun metni kendi modülündedir.
"""
from __future__ import annotations

import re

LANDMARK_LINE = "The {landmark} stays standing and untouched in the background."
LANDMARK_LINE_SHORT = "The {landmark} stays untouched in the background."
# Hat 1 stil eki: bütün insanlar orta ve uzak mesafede
CLOSE_LINE = "No person or face close to the camera; all people stay at middle or far distance."
CLOSE_LINE_SHORT = "No person or face close to the camera."
CLOSE_PHRASE = "no person or face close to the camera"
# Kamera cümlesinde olamaz: takip/çevirme (olumsuz kalıplar "never pans, turns or follows" hariç), alçak açı
CAMERA_BAD_RX = re.compile(
    r"\bpans to\b|\bpanning\b|\bcamera (?:pans|follows|turns)\b|\b(?:follows|following|to follow) the\b|"
    r"\beye[- ]level\b|\bground[- ]level\b|\bstreet[- ]level\b|\blow[- ]angle\b|\bdashcam\b|\bfrom under\b|"
    r"\binside a shop\b", re.IGNORECASE)
CAMERA_BLOCK = 1   # kamera son 1 üretimde tekrar etmez (art arda aynı kamera yok)


def landmark_line(landmark: str | None, short: bool = False) -> str:
    if not landmark:
        return ""
    return (LANDMARK_LINE_SHORT if short else LANDMARK_LINE).format(landmark=landmark)


def landmark_core(landmark: str) -> str:
    """Setting metninde aranacak ad: "summit of Pikes Peak" -> "Pikes Peak", "Volcán de Agua cone" -> "Volcán de Agua"
    (simge satırındaki ad ile setting'deki ad aynı yapıyı anlatır)."""
    out = landmark or ""
    for pre in ("summit of ", "peak of ", "cone of "):
        if out.startswith(pre):
            out = out[len(pre):]
    return out[:-len(" cone")] if out.endswith(" cone") else out


def camera_issues(text: str) -> list[str]:
    return [f"kamera kuralı: {x.group(0)}" for x in CAMERA_BAD_RX.finditer(text or "")]


def shared_cam_geo(hist: list[dict], cam_key: str = "kamera", geo_key: str = "cografya") -> set[tuple]:
    """Paylaşılmış kayıtların (kamera, coğrafya) çiftleri (kalıcı eleme; "kalici" eski paylaşımlar dahil)."""
    return {(h.get(cam_key), h.get(geo_key)) for h in hist if h.get("shared") and h.get(cam_key) and h.get(geo_key)}


def last_camera(hist: list[dict], cam_key: str = "kamera") -> str | None:
    cams = [h.get(cam_key) for h in hist if h.get(cam_key)]
    return cams[-1] if cams else None


def camera_pool(cams: list[str], hist_live: list[dict], geo: str | None, banned: set[tuple],
                cam_key: str = "kamera") -> list[str]:
    """Aday kameralar: önceki üretimin kamerası ve (kamera, coğrafya) paylaşılmış birleşimleri elenir. Aday kalmazsa
    önce paylaşım elemesi korunur (önceki kamera serbest), o da yoksa liste aynen."""
    last = last_camera(hist_live, cam_key)
    ok_shared = [c for c in cams if (c, geo) not in banned]
    both = [c for c in ok_shared if c != last]
    return both or ok_shared or list(cams)


def skeleton_camera_filter(skeletons: list[str], hist_live: list[dict], geo: str | None, banned: set[tuple],
                           cam_of=lambda s: s.split("|")[0]) -> list[str]:
    """İskeletinde kamera olan modlar: kamerası önceki üretimle aynı ya da (kamera, coğrafya) paylaşılmış iskeletler
    elenir (aday kalmazsa camera_pool kademesi)."""
    cams = sorted({cam_of(s) for s in skeletons})
    allowed = set(camera_pool(cams, hist_live, geo, banned))
    return [s for s in skeletons if cam_of(s) in allowed] or list(skeletons)


# ── Testlerin ve raporun gezdiği görünüm: tüm aktif üretim modları ─────────────────────────────────────────────────
def views() -> list[dict]:
    """Her aktif üretim modu için: {"key", "cameras": {kod: cümle}, "geos": {kod: {"landmark", "setting", "region"}},
    "beats": [metin], "mod_ek": f(geo) -> str, "prompts": f() -> [(anahtar, prompt)], "prompt_cam": f(prompt) -> kod}.
    Kamera cümleleri coğrafyaya göre biçimlenebilir ({landmark}); cümle kontrolü her aktif coğrafyayla yapılır."""
    import core.ates_tahliye as at
    import core.baraj_v5 as b5
    import core.hat1 as h1
    import core.hit_prompts as hp
    import core.yeni_kategoriler as yk
    import core.yy_v9 as y9
    out = []
    for mod in h1.active_modes():   # 10 Ara: yy Hat 1 pasif
        out.append(h1.ks_view(mod))
    for mod in yk.MODES:
        out.append(yk.ks_view(mod))
    out.append(hp.kasirga_ks_view())
    out.append(y9.ks_view())
    out.append(b5.ks_view())
    for kind in at.MODES:
        out.append(at.ks_view(kind))
    out.append(hp.dalga24_v2_ks_view())
    return out
