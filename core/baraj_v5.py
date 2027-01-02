"""💧 Baraj v5 (9 Ara 2026, Aşama 5d, Bahadır).

v4 iskeleti (kamera noktası K1-K3, iskelet K|M|F son 5, coğrafya son 2, ışık son 1) aynen; değişen yalnız metin:
- Su her yerde "muddy brown floodwater" (açılış, orta, final, stil eki). "white water", beyaz köpük ("white foam",
  "foaming") pasif: v4 metinleri hit_prompts'ta aynen durur (config "baraj_surum": "v4").
- Otobüs finali (F2): "The current carries the bus away on its side." (v4 F2 "tipping it onto its side" yasak fiil).
- Açılışta park etmiş araçlar (v3'ten beri) + insanlar rakamla ("six people").
- Coğrafya: Asya pasif (B3 Japonya seçilmez, kayıt için durur).
- Aşama 4: paylaşılmış iskelet + coğrafya bir daha seçilmez.

10 Ara 2026 (Bahadır), iki kalıcı kural (core/kamera_simge.py): v5'in kendi coğrafya tablosu (GEOS; hp.BARAJ_GEOS v3/v4
için kilitli) her yerde simge yapı (place metninde + MOD_EK kısa satırı), simgesizler pasif. Kamera: v4'ün üç noktası
(K1 çatı terası, K2 yamaç yolu = daha yüksek/geride, simge yapı kadrajda, K3 nehir kenarı binanın en üst katı) + K4 karşı
köşedeki evin üst katı (aynı yükseklik, çapraz). Kamera önceki üretimle aynı olamaz; (kamera, coğrafya) paylaşılmış
birleşimi kalıcı elenir; 230 kelimeyi aşan birleşim seçilmez.

2 Oca 2027 (4) (Bahadır), ilk saniye: su ilk karede zaten yarılmış barajdan caddeye, kameranın altına akıyor ve altı kişi
kameraya koşuyor; M1/M2/F1 buna uydu; simge yalnız simge satırında; göz hizası G6/G7 pasif (kamera K1, K3, K4); Telegram
menüsü düğme → coğrafya → kamera → onay, seçilen kamera re-roll ve rotasyonda değişmez (rotasyon yalnız 🎲).
"""
from __future__ import annotations

import re

import core.event_structure as es
import core.hit_prompts as hp

SURUM = "v5"
MODE_LABEL = "Baraj · kod hikâye (v5)"
VERSION_LINE = "Sürüm: baraj v5 · 2 Oca 2027: su ilk karede caddede, kameraya koşu, tek simge, kamera K1 / K3 / K4"
GEOS_PASIF = ("B3",)   # Asya pasif (Japonya)
# 10 Ara: simge yapı zorunlu. Eski B1-B6 metinleri hp.BARAJ_GEOS'ta aynen (v3/v4); v5 yalnız bu tabloyu kullanır.
GEOS = {
    "B1": {"name": "İsviçre", "place": "a small mountain town in the Swiss Alps below the Matterhorn",
           "landmark": "Matterhorn", "region": "Avrupa"},
    "B7": {"name": "Bavyera", "place": "a small Bavarian town below Neuschwanstein Castle",
           "landmark": "Neuschwanstein Castle", "region": "Avrupa"},
    "B8": {"name": "Los Angeles", "place": "a Los Angeles hillside neighborhood below the Hollywood Sign",
           "landmark": "Hollywood Sign", "region": "ABD"},
    "B9": {"name": "Colorado Springs", "place": "a Colorado Springs neighborhood below snowy Pikes Peak",
           "landmark": "summit of Pikes Peak", "region": "ABD"},
    "B10": {"name": "Washington", "place": "a small Washington town below snowy Mount Rainier",
            "landmark": "peak of Mount Rainier", "region": "ABD"},
}
GEOS_PASIF_10ARA = {"B2": "aday listesinde Norveç simge yapısı yok", "B3": "Asya (Japonya)",
                    "B4": "aday listesinde Kolombiya And simge yapısı yok", "B5": "aday listesinde Avusturya simge "
                    "yapısı yok (Bavyera B7 eklendi)", "B6": "aday listesinde Şili simge yapısı yok"}
GEO_BUTTONS = {"B1": "🇨🇭 İsviçre", "B7": "🇩🇪 Bavyera", "B8": "🇺🇸 Los Angeles", "B9": "🇺🇸 Colorado Springs",
               "B10": "🇺🇸 Washington"}
# 10 Ara: v4 kamera noktaları + K4; K2 (yamaç yolu, en yüksek ve geride) simge yapıyı kadrajda tutar
CAMERAS = {
    **{k: dict(v) for k, v in hp.BARAJ_V4_CAMERAS.items()},
    "K4": {"desc": "karşı köşedeki evin üst katı, aynı yükseklik, baraja çapraz", "kadraj": "pencere",
           "axes_spot": "top floor of a house on the opposite corner",
           "spot": "the top floor of a house on the opposite corner of the street, at the same height, looking "
                   "diagonally toward the dam",
           "fixed": "at the window frame", "frame": "window frame",
           "line": ("Kamera: karşı köşedeki evin üst katı, aynı yükseklikte, baraja çapraz bakar, sabit, hiç inmez, "
                    "baraj hep kadrajın üst yarısında, pencere çerçevesinin köşesi ön planda")},
}
CAMERAS["K2"]["spot"] = ("a hillside road above the town, looking across the rooftops toward the dam and the "
                         "{landmark}")
# 16 Ara (4b): uzak yamaç yolu kamerası K2 pasif (metni duruyor)
CAMERAS_PASIF = {"K2": "16 Ara (4b): uzak yamaç yolu, bütün kasaba (insanlar ve simge küçük)"}
MOD_KEY = "baraj"
_SLOTS = ("the rooftop terrace of a house in the town, high vantage looking toward the dam",
          "the camera stays fixed on the terrace", "a corner of the terrace railing")
# 2 Oca 2027 (4) (Bahadır, birebir): su ve baraj "zaten" durumunda, kameranın altında ve büyük; simge açılışta yok
OPENING = ("0-4s: A wall of muddy brown floodwater is already pouring from a torn-open, towering concrete dam in the upper "
           "half of the frame and down {place} right below the camera, big in frame. Six people already sprint toward the "
           "camera past cars parked along the roadside. ")
ACILIS_ONAY = "su barajdan zaten caddeye, kameranın altına akıyor; altı kişi kameraya koşuyor"
MIDS = {
    "M1": ("4-9s: Another huge section of the dam wall breaks away and a higher wall of muddy brown floodwater rushes "
           "down toward the houses. "),
    "M2": ("4-9s: Giant concrete blocks tumble from the dam as its center gives way and a higher wall of muddy brown "
           "floodwater bursts out toward the houses. "),
}
FINALS = {
    "F1": "9-15s: The muddy brown floodwater slams into the houses and sweeps the parked cars down the street.",
    "F2": "9-15s: The muddy brown floodwater surges around a city bus in the street. The current carries the bus away on "
          "its side.",
    "F3": "9-15s: The muddy brown floodwater tears a house from its foundation and carries it down the street.",
}
NAMES = {"M1": "baraj duvarının büyük bir parçası daha kopar, daha yüksek çamurlu su duvarı evlere iner",
         "M2": "beton bloklar düşer, baraj ortadan çöker, daha yüksek çamurlu su duvarı evlere fırlar",
         "F1": "çamurlu su evlere çarpar, park halindeki arabaları sürükler",
         "F2": "çamurlu su otobüsün etrafını sarar, akıntı otobüsü yan yatmış hâlde götürür",
         "F3": "çamurlu su bir evi temelinden koparıp caddeden aşağı taşır"}
_STYLE_OLD = "churning dark floodwater with white foam and spray, flowing like real water"
_STYLE_NEW = "churning muddy brown floodwater, flowing like real water"
WATER = "muddy brown floodwater"
# 2 Oca 2027 (4): eski açılışın iki ifadesi zorunlu değil (v3/v4 listesi hit_prompts'ta aynen), yerine yeni açılışınkiler
REQUIRED_CIKAN_2OCA = ("people run down the street below", "from the very first frame a section of its wall bursts open")
REQUIRED_EXTRA = ("muddy brown floodwater", "cars parked along the roadside",
                  "a wall of muddy brown floodwater is already pouring from a torn-open, towering concrete dam",
                  "right below the camera, big in frame", "six people already sprint toward the camera")
FORBIDDEN = ("white water", "white foam", "foam", "whitewater")
CONFIRM_DESC = ("Açılış: " + ACILIS_ONAY + ". Baraj ilk karede zaten yarılmış, kadrajın üst yarısında. "
                "Ortada barajın büyük bir parçası daha kopar ya da beton bloklar düşüp baraj ortadan çöker, daha yüksek bir "
                "su duvarı evlere iner. Finalde çamurlu su evlere çarpıp arabaları sürükler, ya da akıntı otobüsü yan "
                "yatmış hâlde götürür, ya da bir evi temelinden koparır. Su her yerde çamurlu kahverengi, beyaz köpük "
                "yok. Kameralar (sabit, hiç inmez): K1 çatı terası, K3 nehir kenarı binanın en üst katı, K4 karşı köşedeki "
                "evin üst katı. İskelet son 5 üretimde tekrar etmez. Patlama yok, ateş yok.")
CHECK = ("⚠️ Kontrol: su ilk karede yarılmış barajdan kameranın altındaki caddeye akıyor ve büyük mü, altı kişi kameraya "
         "koşuyor mu, baraj kadrajın üst yarısında mı, kamera seçilen noktada sabit mi, su çamurlu kahverengi mi, gerçek su "
         "gibi akıyor mu (beyaz köpük yok), toz ya da duman gibi kabarmıyor mu, simge tek mi?")
_MEMORY: list = []


def geos() -> list[str]:
    return list(GEOS)


def camera_spot(camera: str, geo: str) -> str:
    return CAMERAS[camera]["spot"].format(landmark=GEOS[geo]["landmark"])


def style(camera: str, geo: str | None = None) -> str:
    """v3 stil eki, üç konum yuvası (v4 mantığı) + çamurlu su; geo verilirse kamera {landmark} dolar."""
    if camera not in CAMERAS:
        raise es.StructureError(f"{MODE_LABEL}: {camera} bu kategoride yok (kamera {'/'.join(menu_cameras())})")
    c = CAMERAS[camera]
    spot = camera_spot(camera, geo) if geo else c["spot"]
    s = hp.BARAJ_STYLE
    for old, new in zip(_SLOTS, (spot, "the camera stays fixed " + c["fixed"], "a corner of the " + c["frame"])):
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    assert s.count(_STYLE_OLD) == 1
    return s.replace(_STYLE_OLD, _STYLE_NEW)


def story(geo: str, mid: str, final: str) -> str:
    if geo not in geos():
        raise es.StructureError(f"{MODE_LABEL}: {geo} bu kategoride yok (coğrafya {'/'.join(geos())})")
    if mid not in MIDS or final not in FINALS:
        raise es.StructureError(f"{MODE_LABEL}: orta/final yok ({mid}, {final})")
    return OPENING.format(place=GEOS[geo]["place"]) + MIDS[mid] + FINALS[final]


# 16 Ara 2026 (2) (Bahadır, 🆕 modları düzeltmesi): simge yakın ve büyük (kamera_simge.LANDMARK_LINE_YAKIN; baraj
# LANDMARK_ESKI_MODLAR'dan çıktı; yer metninde simge "below the X", uzak ifade yok). Sığma için stil ekindeki TEKRARLAR
# birleşti (kısıt kalkmadı): (a) "the dam always visible in the upper half of the frame" açılıştaki "fills the upper
# half of the frame" ile tekrar -> "the dam always in the upper half"; (b) "one continuous shot" ile "no cuts" aynı ->
# "no zoom, no cuts" kaldı; (c) "churning muddy brown floodwater" hikâyede 3 kez geçen "muddy brown floodwater"
# tekrarı -> "churning floodwater". v3/v4 stil eki (hp.BARAJ_STYLE) aynen.
STYLE_MERGES_16ARA2 = (
    (", the dam always visible in the upper half of the frame, ", ", the dam always in the upper half, "),
    ("; one continuous shot, no zoom, no cuts.", "; no zoom, no cuts."),
    ("Real dam-break footage: churning muddy brown floodwater, flowing", "Real dam-break footage: churning floodwater, "
                                                                        "flowing"),
)


def style_yakin(camera: str, geo: str) -> str:
    s = style(camera, geo)
    for old, new in STYLE_MERGES_16ARA2:
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    return s


def tail(camera: str, light: str, geo: str) -> str:
    import core.kamera_simge as ks
    return (hp.BARAJ_V3_LIGHTS[light] + style_yakin(camera, geo) + " "
            + ks.landmark_line(GEOS[geo]["landmark"], short=True, mod_key=MOD_KEY))


def prompt(geo: str, camera: str, mid: str, final: str, light: str) -> str:
    return story(geo, mid, final) + " " + tail(camera, light, geo)


def fits(geo: str, camera: str, mid: str, final: str, light: str) -> bool:
    p = prompt(geo, camera, mid, final, light)
    return len(p.split()) <= hp.BARAJ_MAX_WORDS and len(p) <= hp.BARAJ_MAX_CHARS


def skeletons() -> list[str]:
    return [hp.div_skeleton_key(k, m, f) for k in CAMERAS if k not in CAMERAS_PASIF for m in hp.BARAJ_MIDS
            for f in hp.BARAJ_FINALS]


# 2 Oca 2027 (4): Telegram menüsü (bot.py bje → bjg → bjk → bjok, core/kamera_menu.py "baraj")
def menu_cameras() -> list[str]:
    return [k for k in CAMERAS if k not in CAMERAS_PASIF]


def last_camera(records: list | None = None) -> str | None:
    """"✓ son": Notion eksen geçmişi (iptaller sayılmaz); okunamazsa süreç hafızası."""
    live = None if records is None else [r for r in records if ((r or {}).get("status") or "") != "❌ İptal"]
    hist = history(live)
    cams = [h["iskelet"].split("|")[0] for h in (_MEMORY if hist is None else hist) if h.get("iskelet")]
    return cams[-1] if cams else None


def combos(fit_only: bool = True):
    for g in geos():
        for sk in skeletons():
            k, m, f = sk.split("|")
            for li in hp.BARAJ_V3_LIGHTS:
                if fit_only and not fits(g, k, m, f, li):
                    continue
                yield (g, k, m, f, li), prompt(g, k, m, f, li)


def ks_view() -> dict:
    """core/kamera_simge.views() görünümü."""
    import core.kamera_simge as ks
    return {
        "key": "baraj", "region_of": lambda g: GEOS[g]["region"],
        "cameras": {k: (lambda g, k=k: camera_spot(k, g)) for k in CAMERAS if k not in CAMERAS_PASIF},
        "geos": {g: {"landmark": v["landmark"], "setting": v["place"], "region": v["region"],
                     # 2 Oca 2027 (4): simge açılışta yok, yalnız simge satırında
                     "line": ks.landmark_line(v["landmark"], short=True, mod_key=MOD_KEY)} for g, v in GEOS.items()},
        "pasif_geos": dict(GEOS_PASIF_10ARA),
        "beats": [OPENING, *MIDS.values(), *FINALS.values()],
        "mod_ek": lambda g: ks.landmark_line(GEOS[g]["landmark"], short=True, mod_key=MOD_KEY),
        "prompts": lambda: list(combos()),
    }


def required(camera: str, geo: str | None = None) -> tuple:
    c = CAMERAS[camera]
    spot = camera_spot(camera, geo) if geo else c["spot"]
    base = (tuple(x for x in hp.BARAJ_V3_REQUIRED if x not in hp._BARAJ_V4_CAMERA_REQUIRED)
            + (spot, "the camera stays fixed " + c["fixed"], "corner of the " + c["frame"]))
    base = tuple(x for x in base if x != "churning dark floodwater with white foam and spray" and x not in REQUIRED_CIKAN_2OCA)
    return base + REQUIRED_EXTRA


def history(records: list | None) -> list[dict] | None:
    """v3 + v4 + v5 kayıtları: coğrafya / ışık; iskelet v4 + v5 (aynı K|M|F anahtarı). None = okunamadı."""
    import json
    if records is None:
        return None
    out = []
    for rec in records:
        try:
            data = json.loads((rec or {}).get("eksenler") or "")
        except (TypeError, ValueError, AttributeError):
            continue
        axes = data.get("axes") if isinstance(data, dict) else None
        if (isinstance(axes, dict) and data.get("event") == hp.BARAJ_EVENT and axes.get("mod") == hp.BARAJ_MOD
                and axes.get("surum") in ("v3", "v4", SURUM)):
            out.append({"iskelet": axes.get("iskelet") if axes.get("surum") in ("v4", SURUM) else None,
                        "cografya": axes.get("cografya"), "isik": axes.get("isik"),
                        "shared": bool(rec.get("shared")), "kalici": bool(rec.get("kalici"))})
    return out


def lines(tb: dict) -> str:
    text = tb["prompt"]
    g = GEOS[tb["geo"]]
    c = CAMERAS[tb["camera"]]
    out = [
        f"Mod: {MODE_LABEL}",
        VERSION_LINE,
        f"Coğrafya: {tb['geo']} {g['name']} «{g['place']}» ({tb['geo_source']}) · simge yapı: {g['landmark']} (arka "
        "planda, dokunulmaz)",
        f"Kamera noktası: {tb['camera']} ({c['desc']}), sabit «{camera_spot(tb['camera'], tb['geo'])}» · "
        + ("menüden seçildi, re-roll'da korunur" if tb.get("camera_menu") else "önceki üretimin kamerası tekrar etmez"),
        f"Açılış (0-4s): {ACILIS_ONAY}",
        f"Işık: {tb['light']} ({hp.BARAJ_V3_LIGHTS[tb['light']]})",
        f"Orta (4-9s): {tb['mid']} «{hp._baraj_sentence(MIDS[tb['mid']])}»",
        f"Final (9-15s): {tb['final']} «{hp._baraj_sentence(FINALS[tb['final']])}»",
        f"İskelet: {tb['iskelet']} (kamera|orta|final, son {hp.DIV_SKELETON_BLOCK} üretimde tekrar etmez)",
        c["line"],
        f"Kelime: {len(text.split())} (en fazla {hp.BARAJ_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {hp.BARAJ_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        out.append(tb["axes_line"])
    out += tb.get("compare_lines") or []
    out.append(CHECK)
    return "\n".join(out)


def build_scene(domain: str | None, event: str | None, records: list | None = None, rng=None,
                history_source: str = "bellek", geo: str | None = None, camera: str | None = None) -> dict:
    """geo / camera: menüden seçilenler (None = 🎲). Seçilen kamera rotasyon, re-roll ve paylaşım elemesinde değişmez."""
    import random
    import core.axes_history as ah
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, hp.BARAJ_DOMAIN) or not hp.baraj_is_active(event):
        raise es.StructureError(f"{MODE_LABEL} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in geos():
        raise es.StructureError(f"{MODE_LABEL}: {geo} bu kategoride yok (coğrafya {'/'.join(geos())})")
    cam_menu = camera
    if cam_menu is not None and cam_menu not in menu_cameras():
        raise es.StructureError(f"{MODE_LABEL}: {cam_menu} bu kategoride yok (kamera {'/'.join(menu_cameras())})")
    r = rng or random
    full = history(records)
    if full is None:
        full = list(_MEMORY)
    hist = hp.div_live(full)
    seen = {k: [s[k] for s in hp.BARAJ_V4_SEED if s.get(k)] + [h.get(k) for h in hist if h.get(k)]
            for k in ("iskelet", "cografya", "isik")}
    import core.kamera_simge as ks
    geo_source = "menü" if geo is not None else "rastgele"
    g_id = geo if geo is not None else hp._div_pick(geos(), seen["cografya"], hp.DIV_GEO_BLOCK, r)
    light = hp._div_pick(list(hp.BARAJ_V3_LIGHTS), seen["isik"], hp.DIV_LIGHT_BLOCK, r)
    # 10 Ara: sığan iskeletler; kamera önceki üretimle aynı olamaz; (kamera, coğrafya) paylaşılmışı kalıcı elenir
    sks = [x for x in skeletons() if fits(g_id, *x.split("|"), light)] or skeletons()
    cam_hist = [{"kamera": h["iskelet"].split("|")[0], "cografya": h.get("cografya"), "shared": h.get("shared")}
                for h in full if h.get("iskelet")]
    live_cams = [{"kamera": x.split("|")[0]} for x in seen["iskelet"]]
    if cam_menu:   # 2 Oca 2027 (4): seçilen kamera değişmez; sığan birleşim yoksa üretim durur
        sks = [x for x in sks if x.split("|")[0] == cam_menu and fits(g_id, *x.split("|"), light)]
        if not sks:
            raise es.StructureError(f"{MODE_LABEL}: {g_id} + {cam_menu} ile hiçbir orta/final {hp.BARAJ_MAX_WORDS} kelime / "
                                    f"{hp.BARAJ_MAX_CHARS} karaktere sığmıyor")
    else:
        sks = ks.skeleton_camera_filter(sks, live_cams, g_id, ks.shared_cam_geo(cam_hist), mod_key=MOD_KEY)
    sk = hp._div_pick(sks, seen["iskelet"], hp.DIV_SKELETON_BLOCK, r)
    banned = hp.shared_pairs(full)
    if (sk, g_id) in banned:   # Aşama 4
        sk, g_id = hp.avoid_shared(sk, g_id, sks, geos(), banned, seen["iskelet"], seen["cografya"],
                                   hp.DIV_SKELETON_BLOCK, hp.DIV_GEO_BLOCK, r, geo_fixed=geo is not None)
    camera, mid, final = sk.split("|")
    ks.remember_onay(MOD_KEY, camera)   # 16 Ara (4a): re-roll bu kamerayı eler
    tag = es.beat_tag(mid, final)
    es.remember_beats(hp.BARAJ_EVENT, tag)
    hp.div_remember(_MEMORY, {"iskelet": sk, "cografya": g_id, "isik": light})
    c = CAMERAS[camera]
    st = story(g_id, mid, final)
    tl = tail(camera, light, g_id)
    text = prompt(g_id, camera, mid, final, light)
    g = GEOS[g_id]
    opening = hp._baraj_sentence(OPENING.format(place=g["place"]))
    mid_text, final_text = hp._baraj_sentence(MIDS[mid]), hp._baraj_sentence(FINALS[final])
    plain = " ".join([opening, mid_text, final_text])
    repeat = (f"iskelet (kamera|orta|final) son {hp.DIV_SKELETON_BLOCK} · coğrafya son {hp.DIV_GEO_BLOCK} (yalnız "
              f"rastgele) · ışık son {hp.DIV_LIGHT_BLOCK} · paylaşılan iskelet+coğrafya kalıcı elenir (geçmiş: "
              f"{history_source})" + (f" · kamera menüden (korunur): {cam_menu}" if cam_menu else ""))
    base_trace = {"pipeline": "creative", "structured": True, "domain": hp.BARAJ_DOMAIN, "event": hp.BARAJ_EVENT,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": g["place"],
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=MODE_LABEL,
        camera=(f"{camera} göz hizası, sabit (never pans, turns or follows); {camera_spot(camera, g_id)}"
                if c.get("eye") else
                f"{camera} sabit (the camera stays fixed {c['fixed']}, never descending); {camera_spot(camera, g_id)}"),
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot=f"{c['axes_spot']} ({c['desc']}, baraj kadrajın üst yarısında)", weather=hp.BARAJ_V3_LIGHTS[light],
        axes={"sürüm": SURUM, "coğrafya": f"{g_id} {g['name']} ({geo_source})", "kamera noktası": camera,
              "ışık": light, "orta": mid, "final": final,
              "kamera modu": "göz hizası, sabit" if c.get("eye") else "elde, sabit"},
        repeat=repeat)
    trace = {**trace, "mode": hp.BARAJ_MOD, "surum": SURUM, "cografya": g_id, "axes_source": history_source,
             "no_vehicle_axis": True, "no_people_axis": True}
    tb = {"event": hp.BARAJ_EVENT, "surum": SURUM, "geo": g_id, "geo_source": geo_source, "camera": camera,
          "mid": mid, "final": final, "light": light, "iskelet": sk, "story": st, "suffix": tl, "prompt": text,
          "axes_line": axes_line, "compare_lines": hp.baraj_v4_compare_lines(records, sk)}
    if cam_menu:
        tb["camera_menu"] = True
    tb["lines"] = lines(tb)
    axes = {"spot": c["axes_spot"], "view": None, "light": None, "vehicle": None, "people": None, "beats": tag,
            "mod": hp.BARAJ_MOD, "surum": SURUM, "kategori": hp.BARAJ_NOTION_CATEGORY, "olay": hp.BARAJ_NOTION_EVENT,
            "cografya": g_id, "cografya_kaynak": geo_source, "orta": mid, "final": final, "isik": light,
            "kamera": camera, "iskelet": sk, "simge": g["landmark"]}
    axes_json = ah.axes_json(hp.BARAJ_EVENT, axes, {"cografya": []})
    structure = {hp.BARAJ_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": None, "kadraj": c["kadraj"],
                                  "beat_2": hp.donma_caption_beat(mid_text),
                                  "beat_3": hp.donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = issues(tb, {"prompt": text, "story": st, "style_suffix": tl})
    if problems:
        raise es.StructureError(f"{MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{hp.BARAJ_DOMAIN}|none|{hp.BARAJ_EVENT.lower()}|{hp.BARAJ_SPOT}##{tag}|{SKELETON_CAMERA}"
    return {"domain": hp.BARAJ_DOMAIN, "event": hp.BARAJ_EVENT, "ship": None, "spot": hp.BARAJ_SPOT, "story": st,
            "plain_story": plain, "style_suffix": tl, "prompt": text, "combo_key": combo, "trace": trace,
            "structure": structure, "axes_json": axes_json, "notion_event": hp.BARAJ_NOTION_EVENT}


def issues(tb: dict, info: dict) -> list[str]:
    import core.hat1 as h1
    if tb.get("geo") not in geos():
        return [f"coğrafya aktif değil ({tb.get('geo')})"]
    if (tb.get("camera") not in CAMERAS or tb.get("camera") in CAMERAS_PASIF or tb.get("mid") not in MIDS or tb.get("final") not in FINALS
            or tb.get("light") not in hp.BARAJ_V3_LIGHTS):
        return ["kamera/orta/final/ışık aktif seçenek değil"]
    cam = tb["camera"]
    out = []
    if tb.get("iskelet") != hp.div_skeleton_key(cam, tb["mid"], tb["final"]):
        out.append("iskelet anahtarı eksenlerle aynı değil")
    want_story, want_tail = story(tb["geo"], tb["mid"], tb["final"]), tail(cam, tb["light"], tb["geo"])
    if info.get("style_suffix") != want_tail:
        out.append("stil eki Baraj v5 kalıbı değil")
    if info.get("story") != want_story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != f"{want_story} {want_tail}":
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    import core.kamera_simge as ks
    out += ks.camera_issues(camera_spot(cam, tb["geo"]))
    if ks.is_eye(cam):   # 17 Ara sabah: göz hizası tam cümle, yüksek kamera izi yok
        out += ks.eye_issues(text, cam, MOD_KEY)
    for need in required(cam, tb["geo"]):
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    if (n := text.count(GEOS[tb["geo"]]["landmark"])) != 1:   # 2 Oca 2027 (4): simge yalnız simge satırında
        out.append(f"simge tek yerde geçmiyor ({n})")
    for bad in FORBIDDEN:
        if re.search(rf"\b{re.escape(bad)}", low):
            out.append(f"beyaz su/köpük: {bad}")
    body = low.replace(style_yakin(cam, tb["geo"]).lower(), " ")   # 16 Ara (2): birleşik stil eki
    for bad in hp.BARAJ_FORBIDDEN:
        if bad in body:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    if cam != "K1":
        for bad in hp.BARAJ_V4_FORBIDDEN_MOVED:
            if bad in low:
                out.append(f"{cam}: eski kamera noktasına ait kelime var: {bad}")
    out += [f"yasak fiil: {x.group(0)}" for x in h1.YASAK_FIIL_RX.finditer(want_story)]
    out += h1.crowd_issues(want_story)
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > hp.BARAJ_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {hp.BARAJ_MAX_WORDS})")
    if len(text) > hp.BARAJ_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {hp.BARAJ_MAX_CHARS})")
    return out


# ── 17 Ara 2026 (Bahadır, simge kuralı; core/hat1.py 17 Ara bölümü) ─────────────────────────────────────────────────
# Matterhorn, Pikes Peak, Mount Rainier (doğal), Neuschwanstein (şehir merkezi değil), Hollywood tabelası (okunur yazı)
# pasif. Tek coğrafya: B12 Los Angeles · Griffith Observatory (baraj Griffith'in yanındaki Hollywood barajı; gerçekçi).
GEOS_PASIF_17ARA = {"B1": "17 Ara simge kuralı: doğal simge (Matterhorn)",
                    "B7": "17 Ara simge kuralı: şato şehir merkezinde değil (Neuschwanstein)",
                    "B8": "17 Ara simge kuralı: Hollywood tabelası okunur yazı; yerine B12 Griffith",
                    "B9": "17 Ara simge kuralı: doğal simge (Pikes Peak)",
                    "B10": "17 Ara simge kuralı: doğal simge (Mount Rainier)"}
GEOS_PASIF_METIN_17ARA = {g: GEOS.pop(g) for g in GEOS_PASIF_17ARA}
GEOS_PASIF_10ARA.update(GEOS_PASIF_17ARA)
GEOS["B12"] = {"name": "Los Angeles", "place": "a Los Angeles hillside street",
               "landmark": "Griffith Observatory", "region": "ABD"}   # 2 Oca 2027 (4): simge yer metninden çıktı
GEO_BUTTONS["B12"] = "🇺🇸 Los Angeles"


# ── 17 Ara 2026 sabah (Bahadır, madde 3): GÖZ HİZASI KAMERALAR (core.kamera_simge.EYE_MODES["baraj"]: G6 yamaç yolundaki
# araba, G7 tepe kafesi; suyun ulaşmadığı yüksek zeminde, metin vadi kasabası ifadesiyle EYE_TEXT_MODE). K1 ile kurulur,
# stil ekinin kamera cümlesi göz hizası cümlesiyle değişir (barajın kadrajın üst yarısında kalması "keep" cümlesinde).
# 2 Oca 2027 (4): G6/G7 pasif (EYE_MODES["baraj"]["cams"] boş); düzenek durur, hiçbir göz hizası kamera eklenmez.
def _eye_setup() -> None:
    import core.kamera_simge as ks
    for k in ks.eye_cams(MOD_KEY):
        CAMERAS[k] = {"desc": ks.EYE_ROLES[k].strip("()"), "kadraj": "ön cam" if k == "G6" else "pencere",
                      "axes_spot": ks.EYE_BUTTONS[k].lower(), "spot": ks.eye_text(MOD_KEY, k), "eye": True,
                      "fixed": "", "frame": "",
                      "line": f"Kamera: {ks.EYE_BUTTONS[k].lower()}, göz hizası, sabit (çevirmez, takip etmez), "
                              "suyun ulaşmadığı yükseklikte, baraj kadrajın üst yarısında"}


_eye_setup()
_style_k = style
_style_yakin_k = style_yakin
_required_k = required
_camera_spot_k = camera_spot
EYE_NOT_REQUIRED = ("never descending",)


def _is_eye(camera: str) -> bool:
    return bool(CAMERAS.get(camera, {}).get("eye"))


def camera_spot(camera: str, geo: str) -> str:   # noqa: F811 (17 Ara sabah: göz hizası tam cümle)
    import core.kamera_simge as ks
    return ks.eye_sentence(MOD_KEY, camera) if _is_eye(camera) else _camera_spot_k(camera, geo)


def style(camera: str, geo: str | None = None) -> str:   # noqa: F811
    import core.kamera_simge as ks
    return ks.eye_apply(MOD_KEY, _style_k("K1", geo), camera) if _is_eye(camera) else _style_k(camera, geo)


def style_yakin(camera: str, geo: str) -> str:   # noqa: F811
    import core.kamera_simge as ks
    if _is_eye(camera):   # birleşik stil eki K1 ile kurulur (birleşimlerin ikisi kamera cümlesinde değil)
        return ks.eye_apply(MOD_KEY, _style_yakin_k("K1", geo), camera)
    return _style_yakin_k(camera, geo)


def required(camera: str, geo: str | None = None) -> tuple:   # noqa: F811
    import core.kamera_simge as ks
    if not _is_eye(camera):
        return _required_k(camera, geo)
    k1 = _required_k("K1", geo)
    cam_only = set(hp._BARAJ_V4_CAMERA_REQUIRED) | {_camera_spot_k("K1", geo) if geo else CAMERAS["K1"]["spot"],
                                                    "the camera stays fixed " + CAMERAS["K1"]["fixed"],
                                                    "corner of the " + CAMERAS["K1"]["frame"], *EYE_NOT_REQUIRED}
    return tuple(x for x in k1 if x not in cam_only) + (ks.eye_text(MOD_KEY, camera), ks.EYE_COMMON)


# 22 Ara 2026 MADDE 13.4: stil ekinin sonunda aksiyon cümlesi (core.acilis_kapisi.AKSIYON_134)
_tail_134_eski = tail


def tail(camera: str, light: str, geo: str) -> str:
    import core.acilis_kapisi as ak
    return ak.aksiyon_ekle(MOD_KEY, _tail_134_eski(camera, light, geo))
