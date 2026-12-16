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

# 16 Ara 2026 (Aşama 3b, Bahadır): simge yakın ve büyük. Birebir kalıp; kısa hal yok (eski iki hal *_ESKI altında).
# Rio heyelandaki Christ the Redeemer mesafesi referans: bundan daha uzak simge kalmaz ("in the distance" yok).
LANDMARK_LINE = ("The {landmark} stands close and large right behind the action, filling a large part of the "
                 "background, clearly recognizable, standing and untouched.")
LANDMARK_LINE_SHORT = LANDMARK_LINE
LANDMARK_LINE_ESKI = "The {landmark} stays standing and untouched in the background."
LANDMARK_LINE_SHORT_ESKI = "The {landmark} stays untouched in the background."
# Simge için uzak mesafe ifadeleri (setting ve simge satırında olamaz; test: tests/test_birlesik_16ara.py)
FAR_RX = re.compile(r"in the distance|far in the|on the far hill|far away", re.IGNORECASE)
# Hat 1 stil eki: bütün insanlar orta ve uzak mesafede
CLOSE_LINE = "No person or face close to the camera; all people stay at middle or far distance."
CLOSE_LINE_SHORT = "No person or face close to the camera."
CLOSE_PHRASE = "no person or face close to the camera"
# Kamera cümlesinde olamaz: takip/çevirme (olumsuz kalıplar "never pans, turns or follows" hariç), alçak açı
CAMERA_BAD_RX = re.compile(
    r"\bpans to\b|\bpanning\b|\bcamera (?:pans|follows|turns)\b|\b(?:follows|following|to follow) the\b|"
    r"\beye[- ]level\b|\bground[- ]level\b|\bstreet[- ]level\b|\blow[- ]angle\b|\bdashcam\b|\bfrom under\b|"
    r"\binside a shop\b", re.IGNORECASE)
# 16 Ara 2026 (Aşama 4a): mod başına son 2 üretimin kamerası elenir (iptaller sayılmaz) + re-roll o anki kamerayı
# eler (iptal edilen ✋ Onay'ın kamerası). Eski kural (son 1) CAMERA_BLOCK_ESKI.
CAMERA_BLOCK = 2
CAMERA_BLOCK_ESKI = 1
# 4d: reddedilen (mod anahtarı, kamera, coğrafya) üçlüleri; listede olan çift seçilmez (şimdilik boş). Mod anahtarı
# views() anahtarıdır (ör. "hat1:sel", "yeni:dolu", "kasirga").
REJECTED_PAIRS: list[tuple[str, str, str]] = []
# Re-roll hafızası: bu süreçteki son ✋ Onay'ın kamerası (mod anahtarı -> kamera). Onay iptal edilirse geçmişe sayılmaz
# ama bir sonraki seçimde elenir; Onay tamamlandıysa zaten geçmişin son kaydıdır.
_LAST_ONAY_CAM: dict[str, str] = {}


# 16 Ara (3b): yeni simge kalıbı modun birebir hikâyesiyle 230 kelime / 1400 karaktere sığmayan ya da kamera
# dönüşümünü (en az 2 sığan kamera) bozan modlar: eski satır kalır (hikâyeye dokunulmaz; karar Bahadır'ın, raporda).
LANDMARK_ESKI_MODLAR: dict[str, str] = {
    "kasirga": "yeni kalıpla 4 coğrafyanın 3'ünde yalnız K1 sığıyor (kamera dönüşümü bozulur)",
    "yer_yarilmasi": "yeni kalıpla hiçbir birleşim 230 kelimeye sığmıyor (v9 hikâyesi zaten ~230)",
    "baraj": "yeni kalıpla her coğrafyada yalnız K1 sığıyor (kamera dönüşümü bozulur)",
    "ates_tahliye:heli": "yeni kalıpla hiçbir birleşim 230 kelimeye sığmıyor",
    "yeni:nehir_kopru": "yeni kalıpla 64 birleşimin 11'i sığıyor; L2 ışığında tek iskelet (ışık/iskelet dönüşümü bozulur)",
}


# 16 Ara 2026 (2) (Bahadır, 🆕 modları düzeltmesi): simge YAKIN ve BÜYÜK, birebir kalıp. 3b kalıbını kullanmayan modlar
# (🆕 Yeni, 🆕 Hat 2, kasırga, yer yarılması, baraj, heli tahliye) bu satıra geçti; Hat 1 ve diğer 3b modları aynen.
# Sığma için her modda stil ekindeki TEKRARLAR birleştirildi (kısıt kaldırılmadı; ayrıntı modüllerde).
LANDMARK_LINE_YAKIN = "The {landmark} stands close and large right behind the action, clearly recognizable, standing and untouched."
YAKIN_PHRASE = "close and large"
# Simge için uzak ifade (yakın kalıp modlarında setting ve simge satırında olamaz; "right behind the action" kalıbın kendisi)
FAR_RX_YAKIN = re.compile(r"\bbehind\b|in the background|in the distance|far in the|on the far hill|far away",
                          re.IGNORECASE)
YAKIN_MODLAR = ("yeni:nehir_kopru", "yeni:dolu", "yeni:falez", "yeni:yagmur_bombasi",
                "hat2:dolu_supercell", "kasirga", "yer_yarilmasi", "baraj", "ates_tahliye:heli")
# Eski satırda kalma gerekçeleri (16 Ara 3b) kayıt için durur; bu modlar artık YAKIN_MODLAR'da
LANDMARK_ESKI_MODLAR_16ARA = dict(LANDMARK_ESKI_MODLAR)
LANDMARK_ESKI_MODLAR = {k: v for k, v in LANDMARK_ESKI_MODLAR.items() if k not in YAKIN_MODLAR}


def landmark_line(landmark: str | None, short: bool = False, mod_key: str | None = None) -> str:
    if not landmark:
        return ""
    if mod_key in YAKIN_MODLAR:
        return LANDMARK_LINE_YAKIN.format(landmark=landmark)
    if mod_key in LANDMARK_ESKI_MODLAR:
        return (LANDMARK_LINE_SHORT_ESKI if short else LANDMARK_LINE_ESKI).format(landmark=landmark)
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


def rejected(mod_key: str | None, geo: str | None) -> set[str]:
    """4d: bu mod + coğrafya için reddedilmiş kameralar."""
    return {k for m, k, g in REJECTED_PAIRS if m == mod_key and g == geo}


def remember_onay(mod_key: str, camera: str | None) -> None:
    if mod_key and camera:
        _LAST_ONAY_CAM[mod_key] = camera


def reroll_camera(mod_key: str | None) -> str | None:
    return _LAST_ONAY_CAM.get(mod_key or "")


def camera_pool(cams: list[str], hist_live: list[dict], geo: str | None, banned: set[tuple],
                cam_key: str = "kamera", mod_key: str | None = None, block: int | None = None) -> list[str]:
    """Aday kameralar (16 Ara): reddedilen (kamera, coğrafya) çiftleri ve paylaşılmış birleşimler elenir; re-roll'un o
    anki kamerası (son ✋ Onay) + son `block` (varsayılan 2) üretimin kamerası elenir. Aday kalmazsa kademeli: son 1 +
    re-roll, yalnız son 1, paylaşım elemesi, liste."""
    block = CAMERA_BLOCK if block is None else block
    seen = [h.get(cam_key) for h in hist_live if h.get(cam_key)]
    rr = reroll_camera(mod_key)
    base = [c for c in cams if c not in rejected(mod_key, geo)] or list(cams)
    ok_shared = [c for c in base if (c, geo) not in banned]
    for depth in range(block, 0, -1):
        avoid = set(seen[-depth:]) | ({rr} if rr else set())
        left = [c for c in ok_shared if c not in avoid]
        if left:
            return left
    # 16 Ara: 2 kameralı modlarda re-roll kamerası ile son üretimin kamerası çatışırsa son üretim önce gelir (yayın
    # sırasında art arda aynı kamera / iskelet olmasın); Hat 1'de 4 kamera, iki kural birlikte tutar
    last = seen[-1] if seen else None
    return [c for c in ok_shared if c != last] or ok_shared or base


def skeleton_camera_filter(skeletons: list[str], hist_live: list[dict], geo: str | None, banned: set[tuple],
                           cam_of=lambda s: s.split("|")[0], mod_key: str | None = None) -> list[str]:
    """İskeletinde kamera olan modlar: kamerası son 2 üretimde ya da re-roll'da geçen, reddedilen ya da (kamera,
    coğrafya) paylaşılmış iskeletler elenir (aday kalmazsa camera_pool kademesi)."""
    cams = sorted({cam_of(s) for s in skeletons})
    allowed = set(camera_pool(cams, hist_live, geo, banned, mod_key=mod_key))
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
    for mod in yk.active_modes():   # 16 Ara: lav patlaması pasif
        out.append(yk.ks_view(mod))
    if hp.KASIRGA_MENU_AKTIF:   # 17 Ara: kasırga pasif (simge kuralı)
        out.append(hp.kasirga_ks_view())
    out.append(y9.ks_view())
    out.append(b5.ks_view())
    for kind in at.MODES:
        out.append(at.ks_view(kind))
    out.append(hp.dalga24_v2_ks_view())
    return out
