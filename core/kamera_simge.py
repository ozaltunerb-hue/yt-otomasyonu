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
    """17 Ara gece: onaylı göz hizası cümleleri (EYE_CAMERAS, "inside a shop" dahil) kuralın istisnası; takip/çevirme
    yasağı onlarda da geçerli (ortak cümle "never pans, turns or follows")."""
    text = text or ""
    for s in eye_texts():
        text = text.replace(s, " ")
    return [f"kamera kuralı: {x.group(0)}" for x in CAMERA_BAD_RX.finditer(text)]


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


# ── 17 Ara 2026 gece (Bahadır, madde 1): GÖZ HİZASI KAMERALAR ─────────────────────────────────────────────────────
# Yüksek kameraların hepsi kalır; her moda konusuna uyan 2-3 göz hizası kamera eklenir (havuz G1-G5, metinler
# BİREBİR). Göz hizası kamerada modun yüksek kamera cümlesinin TAMAMI ("Handheld ... footage" ile başlayıp ilk noktada
# biten cümle: konum + high vantage + korkuluk/pencere + sabitlik kısıtları) şu iki cümleyle değişir: havuz cümlesi +
# ortak cümle. Modun kamera cümlesinde olup kamerayla ilgisi olmayan kısıtlar (olay/simge kadrajda, yakın insan yok)
# "keep" ile ayrı cümle olarak kalır. Hikâyede yüksek kameraya bağlı konum ifadeleri ("right below the balcony")
# "fixes" ile göz hizasına uyar. Kamera tehlikenin tam içinde kalmaz: suyun/çamurun/bulutun sokağı doldurduğu
# modlarda yalnız camın arkasındaki konumlar (G1/G2); dev dalga, meteor ve baraj modlarında hiçbiri (rapor).
EYE_CAMERAS = {
    "G1": ("Filmed from inside a gas station convenience store, through its front glass, at chest height, looking out "
           "past the pumps to the road."),
    "G2": ("Filmed from inside a shop, through its front window, at chest height, looking across the sidewalk to the "
           "street."),
    "G3": "Filmed from inside a glass bus shelter on the sidewalk, at chest height, looking along the street.",
    "G4": "Filmed from the driver's seat of a parked car, through its windshield, at chest height.",
    "G5": "Filmed from a building's front doorway under its awning, at chest height, looking out at the street.",
    # 17 Ara sabah (Bahadır, madde 3): su modları (meteor, dev dalga, 24 Eylül, baraj). Su gelince sokak seviyesindeki
    # her konum suyun içinde kalıyordu; bu iki kamera suyun ulaşmadığı yüksek zeminde, göz hizasında. Metinler BİREBİR
    # (talimattaki ortak cümle EYE_COMMON ile aynı). Baraj: deniz yerine vadi/kasaba ifadesi (EYE_TEXT_MODE).
    "G6": ("Filmed from the driver's seat of a car parked on a hillside road above the shore, through its windshield, "
           "at chest height, looking down at the seafront."),
    "G7": ("Filmed from inside a café on the hill above the shore, through its front window, at chest height, looking "
           "down at the seafront."),
}
# 17 Ara sabah: yalnız su modlarında (G6/G7 yüksek zeminde; diğer modlara eklenmez)
EYE_WATER_CAMS = ("G6", "G7")
# Moda özel metin (kamera aynı konum, sahne ifadesi moda uyar). Baraj: kıyı/deniz yerine vadi kasabası.
EYE_TEXT_MODE: dict[str, dict[str, str]] = {
    "baraj": {
        "G6": ("Filmed from the driver's seat of a car parked on a hillside road above the valley town, through its "
               "windshield, at chest height, looking down at the town."),
        "G7": ("Filmed from inside a café on the hill above the valley town, through its front window, at chest "
               "height, looking down at the town."),
    },
}
# 1 Oca 2027 (11): coğrafya eklenmiş göz hizası cümleleri (yalnız orman Hit kopyası; core/hat1.py doldurur)
EYE_TEXT_GEO: list[str] = []
EYE_COMMON = "Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts."
EYE_BUTTONS = {"G1": "Benzinlik marketi", "G2": "Dükkân vitrini", "G3": "Otobüs durağı", "G4": "Araba içi",
               "G5": "Bina girişi", "G6": "Yamaç yolundaki araba", "G7": "Tepe kafesi"}
EYE_ROLES = {"G1": "(göz hizası: benzinlik marketi camı)", "G2": "(göz hizası: dükkân vitrini)",
             "G3": "(göz hizası: cam otobüs durağı)", "G4": "(göz hizası: park etmiş araba, ön cam)",
             "G5": "(göz hizası: bina girişi, saçak altı)",
             "G6": "(göz hizası: yamaç yolunda park etmiş araba, ön cam, suyun ulaşmadığı yükseklik)",
             "G7": "(göz hizası: tepedeki kafe, ön pencere, suyun ulaşmadığı yükseklik)"}
EYE_START = "Filmed from"
GROUP_HIGH, GROUP_EYE = "⬆️ Yüksek", "👁 Göz hizası"
# Yüksek kamera cümlesi: "Handheld (phone) footage ..." ilk noktaya kadar ("St." kısaltması nokta sayılmaz)
CAM_SENTENCE_RX = re.compile(r"Handheld (?:phone )?footage.*?(?<!\bSt)\.(?=\s|$)", re.S)
_NO_CLOSE = "No person or face close to the camera."
# views() anahtarı -> {"cams": eklenen göz hizası kameralar, "keep": korunan kısıt cümlesi, "fixes": hikâye uyumu}.
# Listede olmayan aktif mod: göz hizası yok (gerekçe EYE_SKIP). 🆕 Hat 2 dolu zaten göz hizası (K1-K3, 16 Ara 5).
EYE_MODES: dict[str, dict] = {
    # ateş hortumu: insanlar talimat gereği "toward and past the camera" kaçıyor; Hat 2 göz hizasındaki gibi yakın insan
    # yasağı göz hizasında yok (sığma da gerektiriyor); huninin tepesi kesilmez
    "hat1:ates": {"cams": ["G1", "G2", "G4"], "keep": "The tornado's top is never cut off."},
    "hat1:orman": {"cams": ["G3", "G4", "G5"],
                   "fixes": [("the house right below the balcony", "the house right across the street")]},
    "hat1:kul": {"cams": ["G1", "G2"], "keep": "The erupting volcano stays visible in the upper third of the frame."},
    "hat1:sel": {"cams": ["G1", "G2"], "keep": _NO_CLOSE},
    "hat1:hortum": {"cams": ["G2", "G5"], "keep": _NO_CLOSE},
    "hat1:cadde": {"cams": ["G2", "G5"]},
    "hat1:heyelan": {"cams": ["G1", "G2"],   # 1 Oca 2027 (9): açılıştaki konum göz hizasına uyar
                     "fixes": [("right below the camera", "right in front of the camera")]},
    "hat1:bomba": {"cams": ["G2", "G5"], "keep": "The erupting volcano stays visible above the rooftops.",
                   "fixes": [("right below the terrace", "right in front of the camera")]},
    "yeni:nehir_kopru": {"cams": ["G1", "G2"], "keep": _NO_CLOSE,
                         "fixes": [("right below the camera away from the river", "along the street away from the river")]},
    "yeni:falez": {"cams": ["G4"], "keep": _NO_CLOSE},
    "yer_yarilmasi": {"cams": ["G1", "G2", "G4"]},
    "ates_tahliye:mahalle": {"cams": ["G4", "G5"]},
    "ates_tahliye:heli": {"cams": ["G4", "G5"], "fixes": [("Six residents run below.", "Six residents run along the street.")]},
    # 17 Ara sabah (madde 3): su modları, yalnız yüksek zemindeki G6/G7. Hikâyede kameranın binasına bağlı konum
    # ("Right below the balcony/camera", "the building") kıyıya uyar.
    "hat1:meteor": {"cams": ["G6", "G7"],
                    "keep": "The impact point is visible offshore from the first second. " + _NO_CLOSE},
    "hat1:dalga": {"cams": ["G6", "G7"], "keep": _NO_CLOSE,
                   # 31 Ara (Bahadır): yamaçtan bakan kamerada sahil "directly across" değil, yalnız "big in frame"
                   "fixes": [(" directly across from the camera, big in frame,", ", big in frame,"),
                             ("Right below the balcony, the flood slams the cars against the building",
                              "Down on the seafront, the flood slams the cars against a building"),
                             ("Right below the camera, the flood slams the cars against the building",
                              "Down on the seafront, the flood slams the cars against a building"),
                             ("Right below the balcony,", "Down on the seafront,"),
                             ("Right below the camera,", "Down on the seafront,")]},
    "dalga24": {"cams": ["G6", "G7"], "keep": "No face close to the camera.",
                "fixes": [(" directly across from the camera, big in frame,", ", big in frame,")]},   # 31 Ara
    "baraj": {"cams": ["G6", "G7"], "keep": "The dam stays in the upper half of the frame."},
}
# Eklenmeyen kameralar ve gerekçesi (rapor + test: her aktif modda en az 2 göz hizası ya da burada gerekçe)
EYE_SKIP: dict[str, str] = {
    "hat1:dalga": ("dev dalga karşı çatıları aşıp sokağı dolduruyor ve kameranın binasının zemin kat vitrinlerini "
                   "söküyor; göz hizasındaki her konum (vitrin, giriş, durak, araba) suyun tam içinde kalır"),
    "dalga24": "dev dalga (24 Eylül modu): aynı gerekçe, final kameranın altındaki cepheyi yıkıyor",
    "hat1:meteor": "dev dalga sahil yolunu ve arabaları süpürüyor, promenadı köpüklü sel basıyor; sokak seviyesi suyun içinde",
    "baraj": "baraj taşkını evleri ve arabaları süpürüyor; kasabada göz hizasındaki her konum selin yolunda",
    "yeni:falez": ("yalnız G4: falez çöküşü suyun üstünde; benzinlik, dükkân, durak ve bina girişi 'sokağa' bakıyor, "
                   "falez ve tekneler kadraja girmez. Kıyı yolunda park etmiş araba körfezi görür"),
}
# 17 Ara sabah: su modları G6/G7 aldı; eski gerekçe (sokak seviyesi suyun içinde) kayıt için durur, G1-G5 yine yok
EYE_SKIP_17ARA_GECE = {k: EYE_SKIP.pop(k) for k in ("hat1:dalga", "dalga24", "hat1:meteor", "baraj")}
EYE_PASIF_NEDEN = {   # modda eklenmeyen tek tek kameralar (rapor tablosu)
    "hat1:ates": {"G3": "talimatta yok", "G5": "talimatta yok"},
    "hat1:orman": {"G1": "yangının yanına benzinlik: patlama riski (Seedance patlama çizer)",
                   "G2": "tepe mahallesinde dükkân vitrini zorlama"},
    "hat1:kul": {"G3": "açık durak bulutun tam içinde", "G4": "araba sokakta, bulutun tam içinde",
                 "G5": "açık kapı bulutun tam içinde"},
    "hat1:sel": {"G3": "durak suyun içinde", "G4": "arabaları sel kaldırıyor (kamera arabası da gider)",
                 "G5": "açık kapıdan su giriyor (ikinci dalga birinci kat boyu)"},
    "hat1:hortum": {"G1": "rıhtımda benzinlik zorlama", "G3": "cam durak hortumun yolunda",
                    "G4": "araba rıhtım yolunda, hortumun yolunda"},
    "hat1:cadde": {"G1": "palmiyeli sahil caddesinde benzinlik zorlama", "G3": "durak hortumun geçtiği kaldırımda",
                   "G4": "hortum minibüsü havaya kaldırıyor; park etmiş araba aynı yolda"},
    "hat1:heyelan": {"G3": "durak çamurun içinde", "G4": "çamur park etmiş kamyoneti süpürüyor",
                     "G5": "açık kapı çamur akan ana caddede"},
    "hat1:bomba": {"G1": "yanan taşlar arasında benzinlik: patlama riski", "G3": "cam durak taş yağmurunun altında",
                   "G4": "taşlar arabaları tutuşturuyor (kamera arabası da yanar)"},
    "yeni:nehir_kopru": {"G3": "durak suyun taştığı caddede", "G4": "su caddeye taşıyor, araba suyun içinde",
                         "G5": "açık kapı suyun yolunda"},
    "yeni:falez": {"G1": "sokağa bakıyor, falez kadraja girmez", "G2": "sokağa bakıyor, falez kadraja girmez",
                   "G3": "sokağa bakıyor, falez kadraja girmez", "G5": "sokağa bakıyor, falez kadraja girmez"},
    "yer_yarilmasi": {"G3": "cam durak kaldırımda, yarığın kenarında (tehlikenin içinde)",
                      "G5": "giriş kameraya koşan insanların yolunu kapatır; 3 kamera yeterli"},
    "ates_tahliye:mahalle": {"G1": "banliyö sokağında benzinlik yok; yangın yanında patlama riski",
                             "G2": "banliyö sokağında dükkân yok", "G3": "banliyö sokağında durak zorlama"},
    "ates_tahliye:heli": {"G1": "banliyöde benzinlik yok; ayrıca 230 kelimeye 110 birleşimin 95'i sığıyor",
                          "G2": "banliyö sokağında dükkân yok", "G3": "banliyö sokağında durak zorlama"},
    **{k: {g: "sokak seviyesi suyun içinde (17 Ara gece gerekçesi)" for g in ("G1", "G2", "G3", "G4", "G5")}
       for k in ("hat1:meteor", "hat1:dalga", "dalga24", "baraj")},
}
# G6/G7 yüksek zemin kameraları yalnız su modlarında (diğer modlarda tehlike sokakta, tepe kadrajı konuyu kaçırır)


def is_eye(camera: str | None) -> bool:
    return camera in EYE_CAMERAS


def eye_cams(view_key: str) -> list[str]:
    return list((EYE_MODES.get(view_key) or {}).get("cams", ()))


def eye_text(view_key: str | None, camera: str) -> str:
    """Havuz cümlesi; 17 Ara sabah: moda özel metin (baraj vadi kasabası) varsa o."""
    return (EYE_TEXT_MODE.get(view_key or "") or {}).get(camera) or EYE_CAMERAS[camera]


def eye_texts() -> list[str]:
    """Bütün göz hizası cümleleri (havuz + moda özel)."""
    return list(EYE_CAMERAS.values()) + [t for d in EYE_TEXT_MODE.values() for t in d.values()] + EYE_TEXT_GEO


def eye_sentence(view_key: str, camera: str) -> str:
    """Göz hizası kamera metni: havuz cümlesi + ortak cümle (+ modun korunan kısıtı)."""
    keep = (EYE_MODES.get(view_key) or {}).get("keep") or ""
    return " ".join(x for x in (eye_text(view_key, camera), EYE_COMMON, keep) if x)


def eye_fix_story(view_key: str, text: str) -> str:
    for old, new in (EYE_MODES.get(view_key) or {}).get("fixes", ()):
        text = text.replace(old, new)
    return text


def eye_apply(view_key: str, text: str, camera: str) -> str:
    """Yüksek kamerayla kurulmuş metinde kamera cümlesini göz hizası cümlesiyle değiştirir + hikâye uyumu."""
    m = CAM_SENTENCE_RX.search(text)
    if not m:
        raise ValueError(f"{view_key}: kamera cümlesi bulunamadı")
    out = text[:m.start()] + eye_sentence(view_key, camera) + text[m.end():]
    return eye_fix_story(view_key, out)


def camera_group(view_key: str, camera: str) -> str:
    """Telegram kamera menüsü grubu. 🆕 Hat 2 dolunun kameraları zaten göz hizası (16 Ara 5)."""
    if is_eye(camera) or view_key.startswith("hat2:"):
        return GROUP_EYE
    return GROUP_HIGH


def eye_issues(text: str, camera: str, view_key: str | None = None) -> list[str]:
    """Göz hizası prompt'unda yüksek kamera izi kalmasın; ortak cümle tam olsun."""
    out = []
    if eye_text(view_key, camera) not in text or EYE_COMMON not in text:
        out.append(f"göz hizası cümlesi eksik ({camera})")
    for w in ("high vantage", "Handheld"):
        if w in text:
            out.append(f"göz hizası kamerada yüksek kamera izi: {w}")
    return out


# 18 Ara 2026 (Bahadır): 🌋 kül bulutu Hat 1 tabanı 4 Ara v11 Ekvador (sahne beyaz kiliseli kasaba MEYDANI). Benzinlik
# kamerası G1 meydanda olamaz (dolu sahne (d)); kül bulutunda yalnız G2 (eski liste EYE_MODES_ESKI_18ARA).
EYE_MODES_ESKI_18ARA = {"hat1:kul": dict(EYE_MODES["hat1:kul"])}
EYE_MODES["hat1:kul"] = {**EYE_MODES["hat1:kul"], "cams": ["G2"]}
EYE_SKIP["hat1:kul"] = ("18 Ara: v11 tabanında sahne kiliseli kasaba meydanı; benzinlik kamerası (G1) yalnız yol tipi "
                        "sahnede (dolu sahne d), G3-G5 bulutun tam içinde. Yalnız G2")
EYE_PASIF_NEDEN["hat1:kul"] = {**EYE_PASIF_NEDEN["hat1:kul"], "G1": "18 Ara: v11 meydan sahnesi, benzinlik yol tipi değil"}


# ── 22 Ara 2026 (Bahadır, büyük düzeltme) ─────────────────────────────────────────────────────────────────────────
# Madde 2: 🌪️ hortum (Hat 1 hortum + cadde) ve 🔥 ateş hortumu kategorilerinde göz hizası kamera YOK; yalnız yüksek
#   kameralar (Hit kamerası K1, Karşı köşe K2, Balkon K4, Köşe çatı K5). Menü de yalnız bunları gösterir.
# Madde 3: G1 (benzinlik marketi) ve G4 (park etmiş araba, ön cam) BÜTÜN modlardan pasif (ikisi de denendi, yapay
#   çıktı). Metinleri EYE_CAMERAS'ta durur (eski kayıtlar okunabilsin); hiçbir modun listesinde yok, seçilemez.
#   Kayıtlı (/kayitli) Onay'larda bu iki kamera varsa yeniden gönderilmez (core/kayitli.py).
# Eski listeler EYE_MODES_ESKI_22ARA altında.
import copy as _copy

EYE_MODES_ESKI_22ARA = _copy.deepcopy(EYE_MODES)
HORTUM_KATEGORI_KEYS = ("hat1:ates", "hat1:hortum", "hat1:cadde")
EYE_PASIF_22ARA = {"G1": "22 Ara (madde 3): benzinlik marketi kamerası bütün modlarda pasif (yapay çıktı)",
                   "G4": "22 Ara (madde 3): park etmiş araba ön cam kamerası bütün modlarda pasif (yapay çıktı)"}
HORTUM_GOZ_PASIF_22ARA = "22 Ara (madde 2): hortum ve ateş hortumu kategorilerinde yalnız yüksek kamera"
for _k in HORTUM_KATEGORI_KEYS:
    EYE_MODES[_k] = {**EYE_MODES[_k], "cams": []}
    EYE_SKIP[_k] = HORTUM_GOZ_PASIF_22ARA
for _k, _v in EYE_MODES.items():
    _left = [c for c in _v.get("cams", ()) if c not in EYE_PASIF_22ARA]
    if _left != list(_v.get("cams", ())):
        EYE_MODES[_k] = {**_v, "cams": _left}
        if len(_left) < 2:   # göz hizası ikiden aza düştü: gerekçe (test_every_active_mode_has_two_or_reason)
            EYE_SKIP.setdefault(_k, "22 Ara (madde 3): G1/G4 pasif, kalan göz hizası kamerası "
                                    + (", ".join(_left) if _left else "yok"))
# 22 Ara (madde 4): köprünün yeni durum açılışı "right below the camera" ile biter; göz hizası kamerada (G2, dükkân
# vitrini) kamera sokağın içinde, cümle sokağa uyarlanır (17 Ara gece fixes mekanizması, eski fix de duruyor)
EYE_MODES["yeni:nehir_kopru"] = {**EYE_MODES["yeni:nehir_kopru"],
                                 "fixes": list(EYE_MODES["yeni:nehir_kopru"].get("fixes", ())) + [
                                     ("six people sprinting at full speed right below the camera.",
                                      "six people sprinting at full speed along the riverside street.")]}
# 22 Ara (madde 10): ⭐ dolu hit kopyası, kamera hit'teki arka kapı kamerası (tek, talimat istisnası)
EYE_SKIP["hat1:dolu"] = "22 Ara (madde 10): dolu hit kopyası, yalnız hit'in arka kapı kamerası (göğüs hizası)"
# 22 Ara (3. tur): 🔥 Ateş hortumu · Yandan geçiş · HAT 2 (hat1 motoru): yalnız yüksek kameralar (talimat madde 5)
EYE_SKIP["hat1:ates_yandan"] = "22 Ara (3. tur, madde 5): ateş hortumu yandan geçiş, yalnız yüksek kamera"
for _k, _old in EYE_MODES_ESKI_22ARA.items():
    for _c in _old.get("cams", ()):
        if _c not in EYE_MODES[_k]["cams"]:
            EYE_PASIF_NEDEN.setdefault(_k, {})[_c] = (EYE_PASIF_22ARA.get(_c) or HORTUM_GOZ_PASIF_22ARA)


def eye_pasif(camera: str | None) -> str | None:
    """22 Ara: bütün modlarda pasif göz hizası kamera (G1/G4) gerekçesi; değilse None."""
    return EYE_PASIF_22ARA.get(camera or "")


# ── 2 Oca 2027 (4) (Bahadır): 💧 barajda göz hizası G6/G7 pasif (kamera K1, K3, K4). Metinleri EYE_TEXT_MODE'da durur;
# diğer su modları (meteor, dev dalga, 24 Eylül) G6/G7 ile aynen.
BARAJ_GOZ_PASIF_2OCA = ("2 Oca 2027: uzak yamaç noktası (K2 gibi insanlar ve simge küçük), baraj üst yarıdayken kasabaya aşağı "
                        "bakış çelişiyor; yeni açılış kameranın hemen altındaki caddeyi istiyor")
EYE_MODES["baraj"] = {**EYE_MODES["baraj"], "cams": []}
EYE_SKIP["baraj"] = BARAJ_GOZ_PASIF_2OCA
EYE_PASIF_NEDEN["baraj"] = {**EYE_PASIF_NEDEN["baraj"], "G6": BARAJ_GOZ_PASIF_2OCA, "G7": BARAJ_GOZ_PASIF_2OCA}
