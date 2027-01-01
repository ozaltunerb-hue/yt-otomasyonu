"""🌍 Yer yarılması v9 (9 Ara 2026, Aşama 5e, Bahadır).

v8 (core/hit_prompts.py) kamera, düzen, şehir, ışık, final, iskelet K|S|ORTA|F son 5, orta son 3, final son 2, sığma
koruması AYNEN. Değişen yalnız metin:
- Açılışın insan cümlesi: "a crowd" (sayısız) -> "eight people" (rakamla).
- O_SU (su borusu) ≤12 kelime: "A water main bursts and muddy water shoots high along the fissure."
- Aşama 4: paylaşılmış iskelet + şehir bir daha seçilmez.
v8 config "yer_yarilmasi_surum": "v8" ile bayt bayt aynı (fixture kilidi).

10 Ara 2026 (Bahadır), iki kalıcı kural (core/kamera_simge.py): v9'un kendi şehir tablosu (CITIES; v7/v8'in _YY7
tablosu kilitli, dokunulmaz) her şehirde simge yapı ("lined with ..." karakterinde + MOD_EK kısa satırı); simgesi
olmayan şehir pasif (CITIES_PASIF). Kamera: K1 sağa bakan / K2 sola bakan (karşı köşe, aynı yükseklik) köşe çatı terası
+ K3 daha yüksek ve geride (bütün yarık ve simge yapı kadrajda). Kamera önceki üretimle aynı olamaz; (kamera, şehir)
paylaşılmış birleşimi kalıcı elenir.
"""
from __future__ import annotations

import core.event_structure as es
import core.hit_prompts as hp
import re

SURUM = "v9"
MODE_LABEL = "Yer yarılması · kod hikâye (v9: rakamlı insanlar, kısa su borusu)"
VERSION_LINE = ("Sürüm: yer_yar v9 (v8 + 'eight people' ilk kareden, O_SU 12 kelime) · 10 Ara: kamera K1-K3 + simge "
                "yapı")
PEOPLE_NEW = "From the first frame eight people sprint away from its edges toward the camera."
O_SU = "A water main bursts and muddy water shoots high along the fissure."
O_SU_MAX_WORDS = 12
CONFIRM_DESC = hp.YER_YARILMASI_V8_CONFIRM_DESC.replace("ilk kareden bir kalabalık", "ilk kareden sekiz kişi")
_MEMORY: list = []

# 10 Ara: v9 şehirleri (simge yapı "character" metninde ve "landmark" alanında)
CITIES = {
    "C1": {"name": "Lizbon", "city": "Lisbon", "character": "tiled facades and tram tracks, the 25 de Abril Bridge "
           "behind", "tram": True, "landmark": "25 de Abril Bridge", "region": "Avrupa"},
    "C2": {"name": "Mexico City", "city": "Mexico City", "character": "colonial stone facades, the Angel of Independence "
           "column behind", "tram": False, "landmark": "Angel of Independence column", "region": "LatAm"},
    "C5": {"name": "New York", "city": "New York", "character": "brick buildings and yellow taxis, the Empire State "
           "Building behind", "tram": False, "landmark": "Empire State Building", "region": "ABD"},
    "C7": {"name": "San Francisco", "city": "San Francisco", "character": "painted houses, the Golden Gate Bridge "
           "behind", "tram": False, "landmark": "Golden Gate Bridge", "region": "ABD"},
    "C8": {"name": "Seattle", "city": "Seattle", "character": "high-rise offices, the Space Needle behind", "tram": False,
           "landmark": "Space Needle", "region": "ABD"},
    "C9": {"name": "Los Angeles", "city": "Los Angeles", "character": "palm trees, the Hollywood Sign on the hills "
           "behind", "tram": False, "landmark": "Hollywood Sign", "region": "ABD"},
}
CITIES_PASIF = {"C3": "simge yapı yok (Napoli)", "C4": "Afrika, aday listesinde yok (Cape Town)",
                "C6": "Zürih'ten aday simge yapı görünmez"}
GEO_BUTTONS = {"C1": "🇵🇹 Lizbon (tramvay)", "C2": "🇲🇽 Mexico City", "C5": "🇺🇸 New York", "C7": "🇺🇸 San Francisco",
               "C8": "🇺🇸 Seattle", "C9": "🇺🇸 Los Angeles"}
# Kamera: K1/K2 v8'in köşe çatı terası (sağa/sola bakan), K3 yeni
CAMERAS = {**hp._YY7["cameras"],
           "K3": {"desc": "daha yüksek ve geride çatı terası, bütün yarık ve simge yapı", "side": "further back",
                  "taraf": "right"},
           # 16 Ara ek talimat: 3. yakın kamera (çatı terası: "terrace railing" cümlesi geçerli kalır)
           "K4": {"desc": "yarığın hemen yanındaki çatı terası, yakın, cadde boyunca",
                  "side": "right beside the fissure", "taraf": "left"}}
# 16 Ara (4b): uzak geniş kamera K3 pasif (metni duruyor)
CAMERAS_PASIF = {"K3": "16 Ara (4b): uzak geniş kamera (bütün yarık, insanlar ve simge küçük)"}
MOD_KEY = "yer_yarilmasi"
_K3_SLOT = "on the rooftop terrace of a corner building diagonally across the street, normal lens;"
_K3_TEXT = "on a higher rooftop terrace further back, the whole fissure and the {landmark} in view, normal lens;"
# simge ekli uzun hali 264 iskelet×şehrin 19'unda sığıyordu; bu hal 76 (K1/K2: 59), 6 şehrin hepsinde
_K4_TEXT = "on the rooftop terrace right beside the fissure, looking along the street, normal lens;"
_SLOT_TEXTS = {"K3": _K3_TEXT, "K4": _K4_TEXT}
# K3/K4'te köşe çatı terasının iki zorunlu ifadesi yok
_K1K2_ONLY_REQUIRED = ("rooftop terrace of a corner building", "diagonally across the street")


# 16 Ara 2026 (2) (Bahadır, 🆕 modları düzeltmesi): simge yakın ve büyük (kamera_simge.LANDMARK_LINE_YAKIN; yer
# yarılması LANDMARK_ESKI_MODLAR'dan çıktı). Şehir karakterinde simge için "behind" kalktı (", the X behind" ->
# " beside the X"; LA "below the Hollywood Sign"). Sığma için stil ekindeki TEKRARLAR birleşti (kısıt kalkmadı):
# (a) "the camera stays fixed on the fissure" ile "the camera never moves forward or tilts down into the fissure" aynı
#     sabitlik -> tek cümle; "The terrace railing stays at the bottom of the frame the whole time" sabitlikle birleşti
#     ("the whole time" tekrarı çıktı);
# (b) "The ground keeps shaking and the fissure keeps widening the whole time" -> "the whole time" ikinci kez çıktı
#     ("never a calm moment" aynı şeyi söylüyor). v7/v8 stil eki (hit_prompts) kilitli, dokunulmadı.
CITIES_16ARA = {k: dict(v) for k, v in CITIES.items()}
for _c, _old, _new in (("C1", ", the 25 de Abril Bridge behind", " beside the 25 de Abril Bridge"),
                       ("C2", ", the Angel of Independence column behind", " beside the Angel of Independence column"),
                       ("C5", ", the Empire State Building behind", " beside the Empire State Building"),
                       ("C7", ", the Golden Gate Bridge behind", " beside the Golden Gate Bridge"),
                       ("C8", ", the Space Needle behind", " beside the Space Needle"),
                       ("C9", ", the Hollywood Sign on the hills behind", " below the Hollywood Sign")):
    assert CITIES[_c]["character"].endswith(_old)
    CITIES[_c]["character"] = CITIES[_c]["character"][:-len(_old)] + _new
TAIL_MERGES_16ARA2 = (
    ("the camera stays fixed on the fissure, shaking with the quake; no zoom, no cuts. The terrace railing stays at the "
     "bottom of the frame the whole time; the camera never moves forward or tilts down into the fissure.",
     "the camera stays fixed on the fissure, shaking with the quake, and never moves forward or tilts down into it; the "
     "terrace railing stays at the bottom of the frame; no zoom, no cuts."),
    ("The ground keeps shaking and the fissure keeps widening the whole time, never a calm moment.",
     "The ground keeps shaking and the fissure keeps widening, never a calm moment."),
)


def _merge_tail(t: str) -> str:
    for old, new in TAIL_MERGES_16ARA2:
        assert t.count(old) == 1, old
        t = t.replace(old, new)
    return t


def opening(city: str, layout: str) -> str:
    """v8 açılışı (insan cümlesi v9) + v9 şehri: "{düzen} in {şehir}, lined with {karakter + simge}"."""
    if city not in CITIES:
        raise es.StructureError(f"{MODE_LABEL}: {city} aktif şehir değil")
    ref = hp._YY7["cities"]["C5"]
    t = hp._YY7["layouts"][layout]["text"]
    lay = f"{t[0].upper()}{t[1:]}"
    base = hp.yer_yarilmasi_v8_opening("C5", layout)
    head_old = f"{lay} in {ref['city']}, lined with {ref['character']}"
    assert base.startswith(head_old) and base.count(hp._YY8_PEOPLE_NEW) == 1
    c = CITIES[city]
    out = f"{lay} in {c['city']}, lined with {c['character']}{TRAFFIC}" + base[len(head_old):]
    return out.replace(hp._YY8_PEOPLE_NEW, PEOPLE_NEW)


def mids(city: str) -> dict[str, str]:
    """Aktif ortalar. 17 Ara toplu: O_BUS ve O_TRAM pasif (MIDS_PASIF), O_COKUS kısa hâl (sığma)."""
    out = {**hp.YER_YARILMASI_V6_MIDS, **(hp.YER_YARILMASI_V6_TRAM_MIDS if CITIES[city]["tram"] else {}),
           **hp.YER_YARILMASI_V8_NEW_MIDS, "O_SU": O_SU, **MIDS_17ARA, **MIDS_2OCA}
    return {k: v for k, v in out.items() if k not in MIDS_PASIF}


def finals() -> dict[str, str]:
    """Bütün finaller (pasifler dahil): v7 tablosu (kilitli) + 2 Oca F5."""
    return {**hp._YY7["finals"], **FINALS_2OCA}


def final_text(camera: str, final: str) -> str:
    return (FINALS_17ARA.get(final) or finals()[final]).format(taraf=CAMERAS[camera]["taraf"])


def camera_text(camera: str, city: str) -> str:
    """Kamera cümlesi (stil ekindeki konum yuvası). 17 Ara gece: göz hizası kamerada tam cümle."""
    import core.kamera_simge as ks
    if ks.is_eye(camera):
        return ks.eye_sentence(MOD_KEY, camera)
    if camera in _SLOT_TEXTS:
        return _SLOT_TEXTS[camera].format(landmark=CITIES[city]["landmark"])
    return f"on the rooftop terrace of a corner building diagonally across the street, {CAMERAS[camera]['side']}"


def tail(camera: str, light: str, city: str) -> str:
    import core.kamera_simge as ks
    if ks.is_eye(camera):   # 17 Ara gece: K1 ile kurulur, kamera cümlesi göz hizasıyla değişir
        return ks.eye_apply(MOD_KEY, tail("K1", light, city), camera)
    if camera in _SLOT_TEXTS:
        base = hp.yer_yarilmasi_v7_tail("K1", light)
        old = _K3_SLOT.replace("street, normal", f"street, {CAMERAS['K1']['side']}, normal")
        assert base.count(old) == 1
        t = base.replace(old, camera_text(camera, city))
    else:
        t = hp.yer_yarilmasi_v7_tail(camera, light)
    return f"{_merge_tail(t)} {ks.landmark_line(CITIES[city]['landmark'], short=True, mod_key=MOD_KEY)}"


def skeletons() -> list[str]:
    """17 Ara toplu: pasif ortalar (O_BUS, O_TRAM) ve final (F1) yok; O_COKUS göz hizası kamerayla asla."""
    import core.kamera_simge as ks
    return [f"{k}|{s}|{m}|{f}" for k in CAMERAS if k not in CAMERAS_PASIF for s in hp._YY7["layouts"]
            for m in (*hp.yer_yarilmasi_v8_all_mids(), *MIDS_2OCA) if m not in MIDS_PASIF
            for f in finals() if f not in FINALS_PASIF
            if s in hp._YY7["final_layouts"].get(f, tuple(hp._YY7["layouts"]))
            and not (ks.is_eye(k) and m in EYE_MID_EXCLUDE)]


def menu_geos() -> list[str]:
    return list(CITIES)


def story(city: str, camera: str, layout: str, mid: str, final: str) -> str:
    a, b, c = es.SLICE_LABELS
    ms = mids(city)
    if mid not in ms:
        raise es.StructureError(f"{MODE_LABEL}: {mid} {city} için yok")
    return f"{a}: {opening(city, layout)} {b}: {ms[mid]} {c}: {final_text(camera, final)}"


def prompt(city: str, camera: str, layout: str, mid: str, final: str, light: str) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(story(city, camera, layout, mid, final), tail(camera, light, city))


def fits(*key) -> bool:
    p = prompt(*key)
    if len(p.split()) > hp.YER_YARILMASI_MAX_WORDS or len(p) > hp.YER_YARILMASI_MAX_CHARS:
        return False
    import core.dolu_sahne as ds   # 17 Ara toplu (madde 1): dolu sahne şartı (G1 benzinlik meydanda yok vb.)
    return ds.ok(p, MOD_KEY)


def fit_options(sk: str, city: str | None = None) -> list[tuple[str, str]]:
    k, s, m, f = sk.split("|")
    return [(c, li) for c in ([city] if city else CITIES) if m in mids(c)
            for li in hp._YY7["lights"] if fits(c, k, s, m, f, li)]


def all_combos():
    """İskelet × şehir × ışık (sığma ve dolu sahne süzgeci yok; skeletons() pasifleri ve O_COKUS+göz hizasını zaten eler)."""
    for sk in skeletons():
        k, s, m, f = sk.split("|")
        for c in CITIES:
            if m not in mids(c):
                continue
            for li in hp._YY7["lights"]:
                yield (c, k, s, m, f, li), prompt(c, k, s, m, f, li)


def combos():
    import core.dolu_sahne as ds
    for key, p in all_combos():
        if len(p.split()) <= hp.YER_YARILMASI_MAX_WORDS and len(p) <= hp.YER_YARILMASI_MAX_CHARS and ds.ok(p, MOD_KEY):
            yield key, p


# ── 17 Ara 2026 TOPLU DÜZELTME (Bahadır, madde 2) ────────────────────────────────────────────────────────────────
# Açılış sahne tarifine trafik (beat değil, sahne; şehir karakterinden hemen sonra). O_BUS (otobüs), O_TRAM (tramvay
# ortası) ve F1 (köşe binası finali) PASİF: hit'te ve Zürih'te kullanıldı (kod duruyor, hp tabloları aynen). O_COKUS
# (yakın taraf kaldırım çöker) göz hizası kameralarla (G1/G2/G4) asla eşleşmez: kamera o kaldırımda duruyor.
# Sığma (madde 6): trafik cümlesi +14 kelime; yalnız orta kısaldı (O_COKUS kısa hâl, zorunlu "drops a full storey"
# aynen). Açılış, simge ve insan cümleleri aynen.
TRAFFIC = ", with cars and taxis stopped at the lights and drivers jumping out to run"
MIDS_PASIF = {"O_COKUS": "2 Oca 2027: çukuru büyütüyor (yakın yol bir kat çöker), yerine O_CATLAK",
              "O_BUS": "17 Ara toplu: otobüs ortası hit'te kullanıldı, tekrar istenmiyor",
              "O_TRAM": "17 Ara toplu: tramvay ortası Zürih'te kullanıldı, tekrar istenmiyor"}
FINALS_PASIF = {"F1": "17 Ara toplu: köşe binası finali hit'te ve Zürih'te kullanıldı, tekrar istenmiyor"}
EYE_MID_EXCLUDE = ("O_COKUS",)
# Yüksek kameralar (K1/K2/K4) trafik cümlesiyle 236-253 kelime: orta ve finaller kısaldı, zorunlu ifadeler aynen
# ("water main bursts", "drops a full storey", "pedestrian overpass on the far edge", "clock tower on the far side",
# "facade of an apartment block"). Böylece her kamera her şehir/orta/finalle sığar (en uzun 229).
O_COKUS_17ARA = "The near-side road drops a full storey."
O_SU_17ARA = "A water main bursts along the fissure."
MIDS_17ARA = {"O_COKUS": O_COKUS_17ARA, "O_SU": O_SU_17ARA}
FINALS_17ARA = {"F2": "The pedestrian overpass on the far edge snaps.",
                "F3": "The clock tower on the far side collapses.",
                "F4": "The facade of an apartment block peels away."}


def ks_view() -> dict:
    """core/kamera_simge.views() görünümü."""
    import core.kamera_simge as ks
    return {
        "key": "yer_yarilmasi", "region_of": lambda g: CITIES[g]["region"],
        "cameras": {k: (lambda g, k=k: camera_text(k, g)) for k in CAMERAS if k not in CAMERAS_PASIF},
        "geos": {g: {"landmark": c["landmark"], "setting": f"{c['city']}, lined with {c['character']}",
                     # 2 Oca 2027: simge Setting'de yok, yalnız simge satırında
                     "line": ks.landmark_line(c["landmark"], short=True, mod_key=MOD_KEY),
                     "region": c["region"]} for g, c in CITIES.items()},
        "pasif_geos": dict(CITIES_PASIF),
        "beats": [*{m: t for c in CITIES for m, t in mids(c).items()}.values(),   # 17 Ara toplu: yalnız aktifler
                  *[FINALS_17ARA.get(f, t) for f, t in finals().items() if f not in FINALS_PASIF]],
        "mod_ek": lambda g: ks.landmark_line(CITIES[g]["landmark"], short=True, mod_key=MOD_KEY),
        "prompts": lambda: list(combos()),
    }


def history(records: list | None) -> list[dict] | None:
    """v8 + v9 kayıtları (aynı iskelet anahtarı), eskiden yeniye; okunamadıysa None."""
    if records is None:
        return None
    return [h for rec in records for sv in (hp.YER_YARILMASI_V8_SURUM, SURUM)
            for h in hp.div_history([rec], hp.YER_YARILMASI_EVENT, hp.YER_YARILMASI_MOD, sv)]


def choose(full: list[dict], geo: str | None, rng, camera: str | None = None) -> tuple[str, str, str]:
    """v8 seçimi (final son 2, orta son 3, iskelet son 5, şehir son 2, ışık son 1) + Aşama 4 kalıcı eleme.
    camera: 16 Ara (2) Telegram kamera menüsü; verilirse korunur (re-roll diğer eksenleri değiştirir)."""
    hist = hp.div_live(full)
    seen = {k: [h.get(k) for h in hist if h.get(k)] for k in ("iskelet", "cografya", "isik", "orta")}
    banned = hp.shared_pairs(full)
    past_finals = [x.split("|")[3] for x in seen["iskelet"]]
    fitting = [s for s in skeletons() if fit_options(s, geo)]
    # 10 Ara: kamera önceki üretimle aynı olamaz; (kamera, şehir) paylaşılmış birleşimi kalıcı elenir
    import core.kamera_simge as ks
    cam_hist = [{"kamera": h["iskelet"].split("|")[0], "cografya": h.get("cografya"), "shared": h.get("shared")}
                for h in full if h.get("iskelet")]
    live_cams = [{"kamera": h["iskelet"].split("|")[0]} for h in hist if h.get("iskelet")]
    if camera:   # menü kamerası: yalnız o kameranın iskeletleri (kamera elemesi uygulanmaz)
        fitting = [s for s in fitting if s.split("|")[0] == camera]
    else:
        fitting = ks.skeleton_camera_filter(fitting, live_cams, geo, ks.shared_cam_geo(cam_hist), mod_key=MOD_KEY)
    if geo is not None:
        fitting = [s for s in fitting if (s, geo) not in banned] or fitting
    if not fitting:
        raise es.StructureError(f"{MODE_LABEL}: {geo} için 230 kelimeye sığan kombinasyon yok")
    sks = fitting
    for depth in (hp.YER_YARILMASI_V7_FINAL_BLOCK, 1):
        left = [s for s in sks if s.split("|")[3] not in past_finals[-depth:]]
        if left:
            sks = left
            break
    for depth in (hp.YER_YARILMASI_V8_MID_BLOCK, 2, 1):
        left = [s for s in sks if s.split("|")[2] not in seen["orta"][-depth:]]
        if left:
            sks = left
            break
    sk = hp._block_pick(sks, seen["iskelet"], hp.DIV_SKELETON_BLOCK, rng)
    opts = fit_options(sk, geo)
    cities = sorted({o[0] for o in opts})
    if geo is None and banned:
        cities = [c for c in cities if (sk, c) not in banned] or cities
    if geo is None and not camera:   # 10 Ara: (kamera, şehir) paylaşılmış birleşimi
        cam_banned = ks.shared_cam_geo(cam_hist)
        cities = [c for c in cities if (sk.split("|")[0], c) not in cam_banned] or cities
    city = geo if geo is not None else hp._block_pick(cities, seen["cografya"], hp.DIV_GEO_BLOCK, rng)
    light = hp._block_pick(sorted({o[1] for o in opts if o[0] == city}), seen["isik"], hp.DIV_LIGHT_BLOCK, rng)
    return sk, city, light


def lines(tb: dict) -> str:
    text = tb["prompt"]
    c = CITIES[tb["geo"]]
    names = {**hp.YER_YARILMASI_V8_MID_NAMES, "O_SU": "su borusu patlar, çamurlu su fışkırır (12 kelime)",
             "O_CATLAK": "ikinci çatlak arabaların arasından kameraya koşar"}
    out = [
        f"Mod: {MODE_LABEL}",
        VERSION_LINE,
        f"Şehir: {tb['geo']} {c['name']} «{c['city']}, lined with {c['character']}» ({tb['geo_source']}) · simge "
        f"yapı: {c['landmark']} (yakın ve büyük, dokunulmaz)",
        f"Kamera: {tb['camera']} {CAMERAS[tb['camera']]['desc']} «{camera_text(tb['camera'], tb['geo'])}», sabit · "
        "önceki üretimin kamerası tekrar etmez",
        f"Düzen: {tb['layout']} ({hp._YY7['layouts'][tb['layout']]['desc']})",
        f"Işık: {tb['light']} ({hp._YY7['lights'][tb['light']]})",
        f"Orta (4-9s): {tb['mid']} ({names[tb['mid']]}) «{mids(tb['geo'])[tb['mid']]}»",
        f"Final (9-15s): {tb['final']} «{final_text(tb['camera'], tb['final'])}»",
        f"İskelet: {tb['iskelet']} (son {hp.DIV_SKELETON_BLOCK} üretimde tekrar etmez; orta son "
        f"{hp.YER_YARILMASI_V8_MID_BLOCK}; final son {hp.YER_YARILMASI_V7_FINAL_BLOCK}; paylaşılan iskelet+şehir "
        "kalıcı elenir)",
        hp.YER_YARILMASI_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {hp.YER_YARILMASI_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {hp.YER_YARILMASI_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        out.append(tb["axes_line"])
    out.append(hp.YER_YARILMASI_WARNING)
    return "\n".join(out)


def build_scene(domain: str | None, event: str | None, records: list | None = None, rng=None,
                history_source: str = "bellek", geo: str | None = None, camera: str | None = None) -> dict:
    import random
    import core.axes_history as ah
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, hp.YER_YARILMASI_DOMAIN) or not hp.yer_yarilmasi_is_active(event):
        raise es.StructureError(f"{MODE_LABEL} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in CITIES:
        raise es.StructureError(f"{MODE_LABEL}: {geo} bu kategoride yok ya da pasif")
    r = rng or random
    full = history(records)
    if full is None:
        full = list(_MEMORY)
    full = [dict(x) for x in hp.YER_YARILMASI_V8_SEED] + full
    if camera is not None and (camera not in CAMERAS or camera in CAMERAS_PASIF):
        raise es.StructureError(f"{MODE_LABEL}: kamera yok ya da pasif ({camera})")
    sk, city, light = choose(full, geo, r, camera)
    camera, layout, mid, final = sk.split("|")
    import core.kamera_simge as ks
    ks.remember_onay(MOD_KEY, camera)   # 16 Ara (4a): re-roll bu kamerayı eler
    geo_source = "menü" if geo is not None else "rastgele"
    tag = es.beat_tag(mid, final)
    es.remember_beats(hp.YER_YARILMASI_EVENT, tag)
    hp.div_remember(_MEMORY, {"iskelet": sk, "cografya": city, "isik": light, "orta": mid})
    st = story(city, camera, layout, mid, final)
    tl = tail(camera, light, city)
    text = prompt(city, camera, layout, mid, final, light)
    c = CITIES[city]
    op = opening(city, layout)
    mid_text, fin_text = mids(city)[mid], final_text(camera, final)
    plain = " ".join([op, mid_text, fin_text])
    repeat = (f"iskelet (K|S|ORTA|F) son {hp.DIV_SKELETON_BLOCK} · orta son {hp.YER_YARILMASI_V8_MID_BLOCK} · final "
              f"son {hp.YER_YARILMASI_V7_FINAL_BLOCK} · şehir son {hp.DIV_GEO_BLOCK} (yalnız rastgele) · ışık son "
              f"{hp.DIV_LIGHT_BLOCK} · paylaşılan iskelet+şehir kalıcı (geçmiş: {history_source} + v8 tohumu)")
    base_trace = {"pipeline": "creative", "structured": True, "domain": hp.YER_YARILMASI_DOMAIN,
                  "event": hp.YER_YARILMASI_EVENT, "ship": "None", "camera": SKELETON_CAMERA, "view": None,
                  "view_source": None, "place": f"{c['city']}, {c['character']}", "count_range": [PEOPLE_N, PEOPLE_N],
                  "people_running": PEOPLE_N, "outcome": "-", "recent_count": 0}
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=MODE_LABEL,
        camera=f"{camera} {CAMERAS[camera]['desc']} (the camera stays fixed on the fissure); {camera_text(camera, city)}",
        opening=op, mid=(mid, mid_text), final=(final, fin_text), plain=plain, vehicle=None,
        spot=(f"Eye level, {CAMERAS[camera]['side']}" if camera.startswith("G") else
              f"Rooftop terrace, {CAMERAS[camera]['side']}"),
        weather=hp._YY7["lights"][light],
        axes={"sürüm": SURUM, "şehir": f"{city} {c['name']} ({geo_source})", "kamera tarafı": camera,
              "düzen": layout, "ışık": light, "orta": mid, "final": final,
              "kamera modu": "göz hizası, sabit" if camera.startswith("G") else "elde, sabit"},
        repeat=repeat)
    trace = {**trace, "mode": hp.YER_YARILMASI_MOD, "surum": SURUM, "cografya": city,
             "axes_source": history_source, "no_vehicle_axis": True}
    tb = {"event": hp.YER_YARILMASI_EVENT, "surum": SURUM, "geo": city, "geo_source": geo_source,
          "camera": camera, "layout": layout, "light": light, "mid": mid, "final": final, "iskelet": sk,
          "story": st, "suffix": tl, "prompt": text, "axes_line": axes_line}
    tb["lines"] = lines(tb)
    tb["lines"] = hp.div_append_compare(tb["lines"], records, hp.YER_YARILMASI_EVENT, hp.YER_YARILMASI_MOD, sk)
    axes = {"spot": hp.YER_YARILMASI_SPOT, "view": None, "light": None, "vehicle": None, "people": PEOPLE_N, "beats": tag,
            "mod": hp.YER_YARILMASI_MOD, "kategori": hp.YER_YARILMASI_NOTION_CATEGORY, "cografya": city,
            "cografya_kaynak": geo_source, "surum": SURUM, "kamera": camera, "duzen": layout,
            "final": final, "orta": mid, "isik": light, "iskelet": sk, "simge": c["landmark"]}
    axes_json = ah.axes_json(hp.YER_YARILMASI_EVENT, axes, {"cografya": []})
    structure = {hp.YER_YARILMASI_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": op, "people": PEOPLE_N, "kadraj": "göz hizası" if camera.startswith("G") else "teras",
                                  "beat_2": hp.donma_caption_beat(mid_text),
                                  "beat_3": hp.donma_caption_beat(fin_text)},
                 "caption_candidates": None}
    problems = issues(structure, {"prompt": text, "story": st, "style_suffix": tl})
    if problems:
        raise es.StructureError(f"{MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{hp.YER_YARILMASI_DOMAIN}|none|{hp.YER_YARILMASI_EVENT.lower()}|{hp.YER_YARILMASI_SPOT}##{tag}|"
             f"{SKELETON_CAMERA}")
    return {"domain": hp.YER_YARILMASI_DOMAIN, "event": hp.YER_YARILMASI_EVENT, "ship": None,
            "spot": hp.YER_YARILMASI_SPOT, "story": st, "plain_story": plain, "style_suffix": tl, "prompt": text,
            "combo_key": combo, "trace": trace, "structure": structure, "axes_json": axes_json}


def issues(structure: dict, info: dict) -> list[str]:
    import core.hat1 as h1
    tb = structure[hp.YER_YARILMASI_MOD]
    if tb.get("geo") not in CITIES:
        return [f"geo aktif değil ({tb.get('geo')})"]
    if tb.get("camera") not in CAMERAS or tb.get("camera") in CAMERAS_PASIF:
        return [f"camera geçersiz ({tb.get('camera')})"]
    for part, key in ((hp._YY7["layouts"], "layout"), (hp._YY7["lights"], "light"), (finals(), "final")):
        if tb.get(key) not in part:
            return [f"{key} geçersiz ({tb.get(key)})"]
    if tb.get("mid") not in mids(tb["geo"]):
        return [f"orta aktif seçenek değil ({tb.get('mid')})"]
    if tb["layout"] not in hp._YY7["final_layouts"].get(tb["final"], tuple(hp._YY7["layouts"])):
        return [f"final {tb['final']} düzen {tb['layout']} ile uyumsuz"]
    key = (tb["geo"], tb["camera"], tb["layout"], tb["mid"], tb["final"])
    out = []
    want_story = story(*key)
    if info.get("style_suffix") != tail(tb["camera"], tb["light"], tb["geo"]):
        out.append("stil eki v9 kalıbı değil")
    if info.get("story") != want_story:
        out.append("hikâye v9 kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt(*key, tb["light"]):
        out.append("prompt v9 kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    req = {**hp.YER_YARILMASI_V8_MID_REQUIRED, **MIDS_2OCA}[tb["mid"]]
    import core.kamera_simge as ks
    base_req = tuple(x for x in hp.YER_YARILMASI_V7_REQUIRED
                     if not (tb["camera"] in _SLOT_TEXTS and x in _K1K2_ONLY_REQUIRED)
                     and not (ks.is_eye(tb["camera"]) and x in EYE_NOT_REQUIRED))
    out += ks.camera_issues(camera_text(tb["camera"], tb["geo"]))
    for need in base_req + (req, {**hp.YER_YARILMASI_V7_FINAL_REQUIRED, **FINALS_2OCA}[tb["final"]], PEOPLE_NEW):
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    for bad in hp.YER_YARILMASI_V6_FORBIDDEN + (hp._YY8_PEOPLE_OLD, hp._YY8_PEOPLE_NEW):
        if bad.lower() in low:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    if tb["mid"] == "O_SU" and len(O_SU.split()) > O_SU_MAX_WORDS:
        out.append(f"su borusu cümlesi {len(O_SU.split())} kelime (en fazla {O_SU_MAX_WORDS})")
    out += h1.crowd_issues(want_story)
    if tb["mid"] in MIDS_PASIF or tb["final"] in FINALS_PASIF:   # 17 Ara toplu
        out.append(f"pasif orta/final ({tb['mid']}, {tb['final']})")
    if ks.is_eye(tb["camera"]) and tb["mid"] in EYE_MID_EXCLUDE:
        out.append(f"göz hizası kamera zemini çöken orta ile ({tb['camera']}, {tb['mid']})")
    if TRAFFIC.strip(", ") not in text:
        out.append("açılışta trafik cümlesi yok")
    import core.dolu_sahne as ds   # 17 Ara toplu (madde 1): Onay'dan önce dolu sahne kapısı
    out += ds.issues(text, MOD_KEY)
    out += [f"yasak fiil: {x.group(0)}" for x in h1.YASAK_FIIL_RX.finditer(want_story)]
    if ks.is_eye(tb["camera"]):   # 17 Ara gece: sabitlik göz hizası ortak cümlesinde
        out += ks.eye_issues(text, tb["camera"])
    elif "the camera stays fixed" not in text:
        out.append("kamera sabit değil")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > hp.YER_YARILMASI_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {hp.YER_YARILMASI_MAX_WORDS})")
    if len(text) > hp.YER_YARILMASI_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {hp.YER_YARILMASI_MAX_CHARS})")
    return out


# ── 17 Ara 2026 (Bahadır, simge kuralı; core/hat1.py 17 Ara bölümü) ─────────────────────────────────────────────────
# C2 Mexico City (Angel of Independence, onaylı liste dışı; LatAm'da onaylı Rio deprem yarığı için gerçekçi değil) ve
# C9 Los Angeles (Hollywood tabelası, okunur yazı) pasif; yerine C10 Los Angeles · Griffith Observatory.
CITIES_PASIF_17ARA = {"C2": "17 Ara simge kuralı: onaylı liste dışı (Angel of Independence)",
                      "C9": "17 Ara simge kuralı: Hollywood tabelası okunur yazı; yerine C10 Griffith"}
CITIES_PASIF_METIN_17ARA = {c: CITIES.pop(c) for c in CITIES_PASIF_17ARA}
CITIES_PASIF.update(CITIES_PASIF_17ARA)
CITIES["C10"] = {"name": "Los Angeles", "city": "Los Angeles", "character": "palm trees below the Griffith Observatory",
                 "tram": False, "landmark": "Griffith Observatory", "region": "ABD"}
GEO_BUTTONS["C10"] = "🇺🇸 Los Angeles · Griffith"


# ── 17 Ara 2026 gece (Bahadır, madde 1): GÖZ HİZASI KAMERALAR (core.kamera_simge.EYE_MODES: G1 benzinlik, G2 dükkân,
# G4 araba içi). Yüksek kameralar aynen. Göz hizasında yüksek kamera cümlesinin zorunlu ifadeleri (köşe çatı terası,
# korkuluk, normal lens, "never moves forward") beklenmez; sabitlik ortak cümlede. Final F1'in "{taraf}" yuvası: right.
EYE_NOT_REQUIRED = ("rooftop terrace of a corner building", "diagonally across the street", "normal lens",
                    "terrace railing stays", "never moves forward")


def _add_eye() -> None:
    import core.kamera_simge as ks
    for k in ks.eye_cams(MOD_KEY):
        CAMERAS[k] = {"desc": ks.EYE_ROLES[k].strip("()"), "side": ks.EYE_BUTTONS[k].lower(), "taraf": "right"}


_add_eye()


# ── 22 Ara 2026 BÜYÜK DÜZELTME (Bahadır) ────────────────────────────────────────────────────────────────────────────
# MADDE 4d: açılışın ilk cümlesi talimattan BİREBİR ("zaten var olan durum"). Eski açılış (18 Ara Seattle Onay'ı,
#   K1|S1|O_COKUS|F2) ~30 kelimelik sakin kuruluş sahnesiyle ("An intersection in Seattle, lined with ... stopped at the
#   lights and drivers jumping out to run:") başlıyor, yarığı süreç fiilleriyle ("cuts across ... as it keeps widening")
#   anlatıyordu: video 0. saniyede sakin başladı. Yeni açılış tek cümle; eski trafik cümlesi (TRAFFIC) ve "eight
#   people" cümlesi (PEOPLE_NEW) yeni cümlede zaten var ("stopped traffic and drivers fleeing", "six people"), çıktılar.
#   Şehir + karakter + simge açılıştan stil ekinin sonuna "Setting:" cümlesi olarak geçti (ilk cümle birebir kalsın).
#   Düzen ekseni (S1 kavşak / S2 bulvar / S3 meydan) metinde artık yok (talimat "the avenue"); anahtar geçmiş için durur.
#   Yön: talimat "running down the middle of the street" diyor; v7'nin zorunlu "from left to right" ve "jagged
#   earthquake fissure" ifadeleri bu modda aranmaz (açılış artık onlardan değil talimattan).
#   "a car already tipping nose-first into the crack": yasak fiil kapısının (tipping) talimattaki BİREBİR istisnası.
# MADDE 7.1: sahneye "the fissure stays a few car-widths wide, never a giant crater" (yasak kelime kapısının "crater"
#   kökü yalnız bu birebir ifade için istisna).
# MADDE 7.2: O_COKUS göz hizası kameralarla zaten seçilmiyor (17 Ara toplu EYE_MID_EXCLUDE, skeletons); test eklendi.
YY_ACILIS_22ARA = ("In the very first frame the avenue is already split by a long fissure running down the middle of "
                   "the street, asphalt slabs tilting, a car already tipping nose-first into the crack, stopped traffic "
                   "and drivers fleeing, six people sprinting toward the camera.")
YY_TIPPING_22ARA = "a car already tipping nose-first into the crack"
YY_KRATER_22ARA = "the fissure stays a few car-widths wide, never a giant crater"
YY_KRATER_ESKI_22ARA = "The ground keeps shaking and the fissure keeps widening, never a calm moment."
YY_KRATER_YENI_22ARA = ("The ground keeps shaking and the fissure keeps widening, never a calm moment; "
                        f"{YY_KRATER_22ARA}.")
YY_SETTING_22ARA = "Setting: an avenue in {city}, lined with {character}."
YY_ARANMAZ_22ARA = ("jagged earthquake fissure", "from left to right")
PEOPLE_NEW_ESKI_22ARA, TRAFFIC_ESKI_22ARA = PEOPLE_NEW, TRAFFIC
PEOPLE_NEW = "six people sprinting toward the camera"   # issues(): zorunlu insan ifadesi (yeni açılışta)
TRAFFIC = "stopped traffic and drivers fleeing"          # issues(): zorunlu trafik ifadesi (yeni açılışta)
CONFIRM_DESC_ESKI_22ARA = CONFIRM_DESC
CONFIRM_DESC = ("22 Ara: ilk karede cadde zaten ortasından uzun bir yarıkla bölünmüş, asfalt levhalar eğik, bir araba "
                "burnunun üstüne yarığa devriliyor, trafik durmuş, sürücüler kaçıyor, altı kişi kameraya koşuyor; "
                "yarık birkaç araba genişliğinde kalır, dev çukur yok. Orta: su borusu patlar / yakın taraftaki yol bir "
                "kat çöker. Final: yaya üst geçidi / saat kulesi / apartman cephesi. Lav yok, ateş yok, patlama yok.")
MODE_LABEL = "Yer yarılması · kod hikâye (v9 · 22 Ara: ilk karede zaten bölünmüş cadde)"
_opening_eski_22ara, _tail_eski_22ara, _issues_eski_22ara = opening, tail, issues


def opening(city: str, layout: str) -> str:
    if city not in CITIES:
        raise es.StructureError(f"{MODE_LABEL}: {city} aktif şehir değil")
    if layout not in hp._YY7["layouts"]:
        raise es.StructureError(f"{MODE_LABEL}: düzen yok ({layout})")
    return YY_ACILIS_2OCA


def tail(camera: str, light: str, city: str) -> str:
    import core.kamera_simge as ks
    t = _tail_eski_22ara(camera, light, city)
    if ks.is_eye(camera):   # eski tail göz hizasında tail("K1") ile kurar: bu fonksiyon üzerinden, ek zaten içinde
        return t
    assert t.count(YY_KRATER_ESKI_22ARA) == 1, "yer yarılması stil eki: yarık cümlesi tek değil"
    c = CITIES[city]
    return (t.replace(YY_KRATER_ESKI_22ARA, YY_KRATER_YENI_2OCA) + " "
            + YY_SETTING_22ARA.format(city=c["city"], character=c["character"]))


def issues(structure: dict, info: dict) -> list[str]:
    """22 Ara: eski denetim + talimattaki birebir istisnalar (yalnız kendi ifadeleri; başka yerde geçerse hata aynen)."""
    text = info.get("prompt", "") or ""
    low = text.lower()
    out = []
    for x in _issues_eski_22ara(structure, info):
        if any(x == f'"{need}" eksik' for need in YY_ARANMAZ_22ARA):
            continue
        if (x == "bu kategoride olmayan ifade var: crater"
                and low.count("crater") == low.count(YY_KRATER_22ARA.lower())):
            continue
        if (x.startswith("yasak fiil: ") and x[12:].lower() == "tipping"
                and len(re.findall(r"\btipping\b", text, re.I)) == text.count(YY_TIPPING_22ARA)):
            continue
        out.append(x)
    if not text.startswith(f"{es.SLICE_LABELS[0]}: {YY_ACILIS_2OCA} {es.SLICE_LABELS[1]}: "):
        out.append("2 Oca açılışı birebir değil")
    if structure[hp.YER_YARILMASI_MOD].get("geo") in CITIES and landmark_count(structure, text) != 1:
        out.append("simge tek yerde geçmiyor")
    if YY_KRATER_22ARA not in text:
        out.append("22 Ara (7.1) yarık genişliği cümlesi eksik")
    return out


# MADDE 13.4: stil ekinin sonunda aksiyon cümlesi (core.acilis_kapisi.AKSIYON_134)
_tail_134_eski = tail


def tail(camera: str, light: str, city: str) -> str:
    import core.acilis_kapisi as ak
    return ak.aksiyon_ekle(MOD_KEY, _tail_134_eski(camera, light, city))


# ── 2 Oca 2027 (Bahadır onayı): yarık kameranın hemen önünde ve büyük, tek simge, O_COKUS pasif, O_CATLAK + F5 ─────
# Ders: 22 Ara açılışı yarığın kameraya yakınlığını söylemiyordu; O_COKUS çukuru büyütüyordu.
# Simge yalnız simge satırında ("... stands close and large right behind the action ..."); Setting'den çıktı (Seattle
# kül bulutunda çift Space Needle dersi). Lizbon'da "tram tracks" yok. Kamera metinleri ve seçim koruması aynen.
YY_ACILIS_2OCA = ("The avenue is already torn open by a jagged fissure right in front of the camera, big in frame, asphalt "
                  "slabs tilting. Cars and taxis stand stopped along both edges, a car already tipping nose-first into the "
                  "crack, drivers fleeing. Six people already sprint toward the camera.")
YY_KRATER_YENI_2OCA = ("The ground keeps shaking and the asphalt keeps breaking, never a calm moment; "
                       f"{YY_KRATER_22ARA}.")
MIDS_2OCA = {"O_CATLAK": "A second crack races toward the camera between the cars."}
FINALS_2OCA = {"F5": "The storefronts across the street collapse into the crack."}
PEOPLE_N = 6   # Onay, başlık ve Notion kaydı açılıştaki sayıyla aynı (22 Ara'dan beri 8 yazıyordu)
PEOPLE_NEW = "Six people already sprint toward the camera"      # issues(): zorunlu insan ifadesi
TRAFFIC = "Cars and taxis stand stopped along both edges"       # issues(): zorunlu trafik ifadesi
KARAKTER_2OCA = {"C1": "tiled facades", "C5": "brick buildings and yellow taxis", "C7": "painted houses",
                 "C8": "high-rise offices", "C10": "palm trees"}
KARAKTER_ESKI_2OCA = {g: c["character"] for g, c in CITIES.items()}
assert set(KARAKTER_2OCA) == set(CITIES)
for _c, _k in KARAKTER_2OCA.items():
    CITIES[_c]["character"] = _k
GEO_BUTTONS["C1"] = "🇵🇹 Lizbon"
VERSION_LINE = ("Sürüm: yer_yar v9 · 2 Oca 2027: yarık kameranın önünde ve büyük, tek simge, orta O_SU / O_CATLAK, final "
                "F2-F5")
MODE_LABEL = "Yer yarılması · kod hikâye (v9 · 2 Oca: yarık kameranın önünde)"
CONFIRM_DESC = ("Açılış: yarık kameranın önünde, araba yarığa devriliyor, altı kişi kameraya koşuyor. Arabalar ve taksiler "
                "yarığın iki kenarında durmuş, sürücüler kaçıyor; yarık birkaç araba genişliğinde kalır, dev çukur yok. "
                "Orta: su borusu patlar / ikinci çatlak arabaların arasından kameraya koşar. Final: yaya üst geçidi / saat "
                "kulesi / apartman cephesi / karşı kaldırımdaki dükkânlar. Lav yok, ateş yok, patlama yok.")


def landmark_count(structure: dict, text: str) -> int:
    """Seçilen şehrin simgesi metinde kaç kez geçiyor (2 Oca: tam 1)."""
    return text.count(CITIES[structure[hp.YER_YARILMASI_MOD]["geo"]]["landmark"])
