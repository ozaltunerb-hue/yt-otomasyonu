"""Ateş ailesi: iki yeni kod hikâyeli mod (2 Ara 2026 (7), Bahadır).

🔥 Mahalle tahliyesi (orman yangını olayı, es.WILDFIRE) ve 🚁 Helikopter tahliyesi (helikopter olayı, es.HELICOPTER).
Mevcut orman/helikopter modları (normal yol, Yaklaşma, Hit kopyası) AYNEN durur; bunlar Yangın olay menüsünde ek
satırdır. Hikâye tamamen koddan birebir (GPT hikâye yazmaz, sistem promptuna kural eklenmez).

Prompt düzeni: "0-4s: {AÇILIŞ} 4-9s: {M} 9-15s: {F} {KAMERA} {IŞIK} {STİL} {COĞRAFYA}" (stil eki = KAMERA ... COĞRAFYA).
İskelet anahtarı (K, M, F) son 5 üretimde tekrar etmez; coğrafya son 3, ışık son 1 (geçmiş Notion "Eksenler", iptaller
dahil; okunamazsa süreç hafızası). TEK SEFERLİK SABİTLEME: modun hiç TAMAMLANAN üretimi yoksa M/F sabit (iptal ya da
hata sabitlemeyi tüketmez, sonraki üretime kalır). Onay'da önceki/bu üretim iskelet satırları (hp.div_compare_lines).
"""
from __future__ import annotations

import core.event_structure as es

MAX_WORDS = 230
MAX_CHARS = 1400
SKELETON_BLOCK = 5
GEO_BLOCK = 3
LIGHT_BLOCK = 1
SURUM = "v1"                 # mahalle (tek sürüm) ve helikopter v1 (pasif)
# 3 Ara 2026 (4), Bahadır: 🚁 Helikopter tahliyesi v2 aktif (açılış + F3 + stil ekinde su cümlesi). v1 config
# "heli_tahliye_surum": "v1" ile bayt bayt aynı. Mahalle tek sürüm (v1), değişmedi.
SURUM_KEY = "heli_tahliye_surum"
SURUMLER = {"mahalle": ("v1",), "heli": ("v1", "v2")}
AKTIF_SURUM = {"mahalle": "v1", "heli": "v2"}
DOMAIN = "fire_disasters"
CONFIG_KEY = "ates_tahliye"          # config["ates_tahliye"] = "mahalle" | "heli"
COMPLETED_PREFIX = "✅ Tamamlandı"

CAMERA = ("Handheld footage filmed from {k}, high vantage looking down the street toward the burning forest; slight "
          "hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no "
          "zoom, no cuts, no person or face close to the camera.")
CAMERAS = {
    "K1": "a high balcony across the street",
    "K2": "a rooftop terrace on the corner of the street",
    "K3": "an upstairs window of a house further down the street",
}
CAMERA_LABELS = {"K1": "karşıdaki yüksek balkon", "K2": "sokağın köşesindeki çatı terası",
                 "K3": "sokağın aşağısındaki bir evin üst kat penceresi"}
LIGHTS = {
    "L1": "Orange daylight under a smoke-filled sky.",
    "L2": "Late afternoon sun through thick smoke.",
    "L3": "Dusk, the sky glowing red.",
}
STYLE = ("Fire burns only on trees, yards, fences, roofs and cars, never flowing on the asphalt. Thick gray-brown smoke, "
         "real wildfire footage, never CGI, no Hollywood explosions. Everything moves in real time, never in slow "
         "motion, people run at full speed. No readable signs, text or flags.")
GEOS = {
    "G1": {"name": "Kaliforniya", "text": ("Setting: a California hillside suburb of stucco houses with tile roofs, pines "
                                           "and SUVs, wide street.")},
    "G2": {"name": "Portekiz", "text": ("Setting: a Portuguese village of granite houses with orange roofs among "
                                        "eucalyptus trees, small cars, wide street.")},
    "G3": {"name": "Avustralya", "text": ("Setting: an Australian bush suburb of brick houses with tin roofs among gum "
                                          "trees, utes, wide street.")},
    "G4": {"name": "Yunanistan", "text": ("Setting: a Greek seaside suburb of white houses among pine trees, scooters "
                                          "and small cars, wide street.")},
    "G5": {"name": "Kanada", "text": ("Setting: a Canadian mountain town of wooden houses among spruce trees, pickup "
                                      "trucks, wide street.")},
}
STYLE_V2_ANCHOR = "no Hollywood explosions."
STYLE_V2_ADD = "Where water lands, flames die into white smoke and never flare up."
REQUIRED = ("the camera stays fixed, never descending, never pans, turns or follows", "high vantage",
            "no Hollywood explosions", "never flowing on the asphalt", "never in slow motion", "never CGI")
# "explosion" yalnız "no Hollywood explosions" içinde, "propane" yalnız mahalle F4'te (core.pool_word_gate MODE_*)

MODES = {
    "mahalle": {
        "mod": "mahalle_tahliye",
        "event": es.WILDFIRE,
        "button": "🔥 Mahalle tahliyesi",
        "label": "🔥 Mahalle tahliyesi · kod hikâye",
        "spot": "high vantage over a residential street",
        "tag": "MT",
        "opening": ("From the first frame, a wall of flames races out of the burning forest into the backyards of a "
                    "residential street, the trees between the houses already burning; a dozen residents flee down "
                    "the street, parents carrying children, while cars back out of driveways and speed away."),
        "mids": {
            "M1": ("A fleeing man trips and falls; right in front of him a burning tree crashes across the sidewalk, "
                   "and he scrambles up and runs on."),
            "M2": "The flames leap onto the roofs of the first houses as a car speeds out through the thick smoke.",
        },
        "finals": {
            "F1": "The house across the street is fully engulfed and its roof collapses in a burst of sparks.",
            "F2": "The cars parked in the driveways catch fire one after another as the last residents run past.",
            "F3": "A burning power pole falls across the street right behind the last residents fleeing.",
            "F4": ("A propane tank beside a burning house bursts in a short flash of fire and black smoke, and the "
                   "residents nearby duck and run."),
        },
        "names": {"M1": "kaçan adam düşer, önüne yanan ağaç devrilir, kalkıp koşar",
                  "M2": "alevler ilk evlerin çatısına sıçrar, bir araba dumanın içinden çıkar",
                  "F1": "karşıdaki ev tamamen alev alır, çatısı kıvılcımlarla çöker",
                  "F2": "garaj yolundaki arabalar art arda alev alır",
                  "F3": "yanan elektrik direği son kaçanların hemen arkasına devrilir",
                  "F4": "yanan evin yanındaki propan tüpü kısa bir alevle patlar, yakındakiler eğilip kaçar"},
        "pin": ("M1", "F4"),
        "confirm_desc": ("Yüksek noktadan sokak boyunca yanan ormana bakış, kamera sabit. İlk karede alev duvarı "
                         "ormandan evlerin arka bahçelerine girer, evlerin arasındaki ağaçlar yanıyor; bir düzine kişi "
                         "sokaktan kaçar (çocuk taşıyan ebeveynler), arabalar garaj yollarından çıkıp uzaklaşır. Ortada "
                         "kaçan adam düşer ve önüne yanan ağaç devrilir ya da alevler ilk çatılara sıçrar. Finalde "
                         "karşıdaki evin çatısı çöker, ya da park halindeki arabalar art arda yanar, ya da yanan direk "
                         "devrilir, ya da propan tüpü kısa bir alevle patlar. İlk üretim bir kez M1 + F4 ile gelir. "
                         "Kamera noktası (K1-K3), coğrafya (G1-G5), ışık (L1-L3), iskelet ve kelime sayısı ✋ Onay "
                         "mesajında. Hikâye için GPT çağrılmaz."),
        "check": ("⚠️ Kontrol: ilk karede alev duvarı ormandan arka bahçelere giriyor mu, kaçan aileler ve geri geri "
                  "çıkan arabalar var mı, ateş asfaltta akıyor mu, kamera sabit ve yüksekte kalıyor mu?"),
    },
    "heli": {
        "mod": "heli_tahliye",
        "event": es.HELICOPTER,
        "button": "🚁 Helikopter tahliyesi",
        "label": "🚁 Helikopter tahliyesi · kod hikâye",
        "spot": "high vantage over a residential street",
        "tag": "HT",
        "opening": ("From the first frame a firefighting helicopter, its refill hose hanging below, flies low over a "
                    "hillside neighborhood where flames are reaching the first houses and releases a huge stream of "
                    "water from its belly tank onto the burning trees beside them; residents run down the street "
                    "below and cars speed away."),
        "mids": {
            "M1": "Firefighters drag a hose across the street toward a burning house while residents run past them.",
            "M2": ("The wind pushes the flames over a fence and a burning tree crashes into the street behind the "
                   "fleeing residents."),
        },
        "finals": {
            "F1": "The water hits the burning roof and a huge cloud of white steam and smoke rises over the house.",
            "F2": ("Despite the water, the flames engulf the house across the street and its roof collapses in a burst "
                   "of sparks."),
            "F3": ("The helicopter makes a second low pass and releases another stream of water onto the burning houses "
                   "across the street."),
        },
        "names": {"M1": "itfaiyeciler hortumu yanan eve doğru sürükler, insanlar yanlarından koşar",
                  "M2": "rüzgâr alevleri çitin üstünden iter, yanan ağaç kaçanların arkasına devrilir",
                  "F1": "su yanan çatıya çarpar, evin üstünde dev beyaz buhar ve duman bulutu",
                  "F2": "suya rağmen karşıdaki ev alev alır, çatısı kıvılcımlarla çöker",
                  "F3": "helikopter ikinci kez alçaktan geçer, karşıdaki evlere yine su bırakır"},
        # 3 Ara (3): F1 (buhar bulutu) pasif, antiklimaks; metin geçmiş/denetim için durur, seçilmez
        "finals_pasif": ("F1",),
        # 3 Ara (3): M1+F1 sabitlemesi kaldırıldı; M2+F2 tek sefer. Yalnız "sabitleme": "M2+F2" taşıyan TAMAMLANAN
        # kayıt tüketir (eski M1+F1 üretimleri tüketmez)
        "pin": ("M2", "F2"),
        "pin_by_sabitleme": True,
        "confirm_desc": ("Yüksek noktadan sokak boyunca yanan ormana bakış, kamera sabit. İlk karede hortumu altında "
                         "sarkan yangın helikopteri yamaç mahallesinin üstünden alçaktan geçer, alevler ilk evlere "
                         "ulaşmış; gövde tankından yanan ağaçlara dev bir su bırakır, aşağıda insanlar koşar, arabalar "
                         "uzaklaşır. Göl/su alma sahnesi yok. Ortada itfaiyeciler hortum sürükler ya da rüzgâr alevi "
                         "çitin üstünden iter. Finalde suya rağmen karşıdaki evin çatısı çöker, ya da helikopter ikinci "
                         "kez su bırakır. İlk üretim bir kez M2 + F2 ile gelir. Kamera noktası (K1-K3), coğrafya "
                         "(G1-G5), ışık (L1-L3), iskelet ve kelime sayısı ✋ Onay mesajında. Hikâye için GPT "
                         "çağrılmaz."),
        "check": ("⚠️ Kontrol: ilk karede helikopter mahallenin üstünde suyu bırakıyor mu, göl ya da su alma sahnesi "
                  "çıktı mı, ateş asfaltta akıyor mu, kamera sabit ve yüksekte kalıyor mu?"),
        # Helikopter modunda göl/su alma sahnesi yok: bu kelimeler hiçbir metinde geçmez (Kie öncesi)
        "forbidden": ("lake", "reservoir", "refills", "refilling", "scoops", "dips its", "skims"),
        # 3 Ara (4): v2 (aktif). Yalnız açılış, F3 ve stil ekindeki su cümlesi değişir; M1, M2, F2 aynen, F1 pasif
        "v2": {
            "opening": ("From the first frame a large red-and-white civilian firefighting helicopter, its refill hose "
                        "hanging below, flies low over a burning hillside neighborhood, releases one short drop of "
                        "water onto the burning trees beside the first houses and pulls away; a crowd of residents "
                        "runs down the street below and cars speed away."),
            "finals": {"F3": "The helicopter makes a second low pass and drops more water onto the burning houses "
                             "across the street."},
            "names": {"F3": "helikopter ikinci kez alçaktan geçer, karşıdaki evlere yine su bırakır"},
            "style_add": True,
            "required": (STYLE_V2_ADD,),
            "confirm_desc": ("Yüksek noktadan sokak boyunca yanan ormana bakış, kamera sabit. İlk karede hortumu "
                             "altında sarkan büyük kırmızı-beyaz sivil yangın helikopteri yanan yamaç mahallesinin "
                             "üstünden alçaktan geçer, ilk evlerin yanındaki yanan ağaçlara kısa bir su bırakıp "
                             "uzaklaşır; aşağıda kalabalık sokaktan koşar, arabalar uzaklaşır. Su düşen yerde alev "
                             "beyaz dumana döner, yeniden parlamaz. Göl/su alma sahnesi yok. Ortada itfaiyeciler "
                             "hortum sürükler ya da rüzgâr alevi çitin üstünden iter. Finalde suya rağmen karşıdaki "
                             "evin çatısı çöker, ya da helikopter ikinci kez alçaktan geçip karşıdaki evlere yine su "
                             "bırakır. İlk üretim bir kez M2 + F2 ile gelir. Kamera noktası (K1-K3), coğrafya (G1-G5), "
                             "ışık (L1-L3), iskelet ve kelime sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz."),
            "check": ("⚠️ Kontrol: ilk karede helikopter mahallenin üstünde kısa bir su bırakıp uzaklaşıyor mu, su düşen "
                      "yerde alev beyaz dumana dönüyor mu, göl ya da su alma sahnesi çıktı mı, ateş asfaltta akıyor "
                      "mu, kamera sabit ve yüksekte kalıyor mu?"),
        },
    },
}
for _m in MODES.values():
    _m["pin_line"] = f"sabitleme: {'+'.join(_m['pin'])} (tek sefer)"
del _m

_MEMORY: dict[str, list] = {"mahalle": [], "heli": []}


def surum_of(kind: str, surum: str | None = None) -> str:
    """Modun sürümü: geçerli config değeri ya da aktif sürüm."""
    return surum if surum in SURUMLER[kind] else AKTIF_SURUM[kind]


def texts(kind: str, surum: str | None = None) -> dict:
    """Sürümün metinleri: opening, mids, finals, names, style, confirm_desc, check, required (v1 = MODES aynen)."""
    m = MODES[kind]
    sv = surum_of(kind, surum)
    v = m.get(sv, {}) if sv != "v1" else {}
    style = STYLE
    if v.get("style_add"):
        assert STYLE.count(STYLE_V2_ANCHOR) == 1
        style = STYLE.replace(STYLE_V2_ANCHOR, f"{STYLE_V2_ANCHOR} {STYLE_V2_ADD}")
    return {"surum": sv, "opening": v.get("opening", m["opening"]), "mids": {**m["mids"], **v.get("mids", {})},
            "finals": {**m["finals"], **v.get("finals", {})}, "names": {**m["names"], **v.get("names", {})},
            "style": style, "confirm_desc": v.get("confirm_desc", m["confirm_desc"]),
            "check": v.get("check", m["check"]), "required": REQUIRED + tuple(v.get("required", ()))}


def kind_of(value) -> str | None:
    return value if value in MODES else None


def by_mod(mod: str | None) -> str | None:
    for kind, m in MODES.items():
        if m["mod"] == mod:
            return kind
    return None


def skeleton_key(camera: str, mid: str, final: str) -> str:
    return f"{camera}|{mid}|{final}"


def skeletons(kind: str) -> list[str]:
    m = MODES[kind]
    pasif = m.get("finals_pasif", ())
    return [skeleton_key(k, a, b) for k in CAMERAS for a in m["mids"] for b in m["finals"] if b not in pasif]


def story(kind: str, mid: str, final: str, surum: str | None = None) -> str:
    m, t = MODES[kind], texts(kind, surum)
    if mid not in t["mids"] or final not in t["finals"]:
        raise es.StructureError(f"{m['label']}: orta/final yok ({mid}, {final})")
    a, b, c = es.SLICE_LABELS
    return f"{a}: {t['opening']} {b}: {t['mids'][mid]} {c}: {t['finals'][final]}"


def tail(camera: str, light: str, geo: str, style: str = STYLE) -> str:
    """KAMERA + IŞIK + STİL + COĞRAFYA (Kie'ye stil eki olarak ayrı gider). style: sürümün stil eki (v1 = STYLE)."""
    if camera not in CAMERAS or light not in LIGHTS or geo not in GEOS:
        raise es.StructureError(f"kamera/ışık/coğrafya yok ({camera}, {light}, {geo})")
    return f"{CAMERA.format(k=CAMERAS[camera])} {LIGHTS[light]} {style} {GEOS[geo]['text']}"


def kind_tail(kind: str, camera: str, light: str, geo: str, surum: str | None = None) -> str:
    return tail(camera, light, geo, texts(kind, surum)["style"])


def prompt(kind: str, camera: str, mid: str, final: str, light: str, geo: str, surum: str | None = None) -> str:
    return f"{story(kind, mid, final, surum)} {kind_tail(kind, camera, light, geo, surum)}"


def combos(kind: str, surum: str | None = None):
    for sk in skeletons(kind):
        k, a, b = sk.split("|")
        for li in LIGHTS:
            for g in GEOS:
                yield (k, a, b, li, g), prompt(kind, k, a, b, li, g, surum)


def pin_pending(records: list | None, kind: str, memory: list | None = None) -> bool:
    """Tek seferlik sabitleme: modun hiç TAMAMLANAN üretimi yoksa True (iptal/hata sabitlemeyi tüketmez). records None
    (Notion okunamadı) = süreç hafızası: bu süreçte bu mod hiç seçilmediyse True."""
    import json
    mod = MODES[kind]["mod"]
    if records is None:
        return not (memory or [])
    for rec in records:
        if not ((rec or {}).get("status") or "").startswith(COMPLETED_PREFIX):
            continue
        try:
            data = json.loads((rec or {}).get("eksenler") or "")
        except (TypeError, ValueError, AttributeError):
            continue
        axes = data.get("axes") if isinstance(data, dict) else None
        if isinstance(axes, dict) and data.get("event") == MODES[kind]["event"] and axes.get("mod") == mod:
            if MODES[kind].get("pin_by_sabitleme") and axes.get("sabitleme") != "+".join(MODES[kind]["pin"]):
                continue
            return False
    return True


def lines(tb: dict) -> str:
    """✋ Onay satırları (boş satır yok)."""
    m, t = MODES[tb["kind"]], texts(tb["kind"], tb.get("surum"))
    text = tb["prompt"]
    out = [
        f"Mod: {m['label']}",
        f"Sürüm: {t['surum']}" if len(SURUMLER[tb["kind"]]) > 1 else None,
        f"Kamera noktası: {tb['camera']} ({CAMERA_LABELS[tb['camera']]}), sabit",
        f"Orta (4-9s): {tb['mid']} «{t['mids'][tb['mid']]}»",
        f"Final (9-15s): {tb['final']} «{t['finals'][tb['final']]}»",
        m["pin_line"] if tb.get("pinned") else None,
        f"Işık: {tb['light']} «{LIGHTS[tb['light']]}»",
        f"Coğrafya: {tb['geo']} {GEOS[tb['geo']]['name']} «{GEOS[tb['geo']]['text']}»",
        f"İskelet: {tb['iskelet']} (son {SKELETON_BLOCK} üretimde tekrar etmez; coğrafya son {GEO_BLOCK}, ışık son "
        f"{LIGHT_BLOCK})",
        f"Kelime: {len(text.split())} (en fazla {MAX_WORDS}) · karakter: {len(text)} (en fazla {MAX_CHARS})",
        tb.get("axes_line"),
    ]
    out += tb.get("compare_lines") or []
    out.append(t["check"])
    return "\n".join(x for x in out if x and x.strip())


def build_scene(kind: str, records: list | None = None, rng=None, history_source: str = "bellek",
                surum: str | None = None) -> dict:
    """Sahne (GPT yok, normal hat yok). records = Notion "Eksenler" ham kayıtları (None = okunamadı: süreç hafızası)."""
    import random
    import core.axes_history as ah
    import core.hit_prompts as hp
    from core.skeleton_pipeline import SKELETON_CAMERA
    if kind not in MODES:
        raise es.StructureError(f"ateş tahliye modu yok: {kind}")
    m = MODES[kind]
    t = texts(kind, surum)
    sv = t["surum"]
    event, mod = m["event"], m["mod"]
    r = rng or random
    if sv == "v1":
        hist = hp.div_history(records, event, mod, SURUM)
    else:   # heli v2: iskelet anahtarı (K, M, F) v1 ile aynı; geçmiş v1 + v2 kayıtları (kayıt sırasıyla)
        hist = None if records is None else [
            h for rec in records for s in SURUMLER[kind] for h in hp.div_history([rec], event, mod, s)]
    if hist is None:
        hist = list(_MEMORY[kind])
    seen = {x: [h.get(x) for h in hist if h.get(x)] for x in ("iskelet", "cografya", "isik")}
    pinned = pin_pending(records, kind, _MEMORY[kind])
    pool = skeletons(kind)
    if pinned:   # tek sefer: M/F sabit, kamera noktası iskelet LRU'su ile
        pool = [s for s in pool if s.split("|")[1:] == list(m["pin"])]
    sk = hp._div_pick(pool, seen["iskelet"], SKELETON_BLOCK, r)
    camera, mid, final = sk.split("|")
    geo = hp._div_pick(list(GEOS), seen["cografya"], GEO_BLOCK, r)
    light = hp._div_pick(list(LIGHTS), seen["isik"], LIGHT_BLOCK, r)
    hp.div_remember(_MEMORY[kind], {"iskelet": sk, "cografya": geo, "isik": light})
    st_text = story(kind, mid, final, sv)
    tl = kind_tail(kind, camera, light, geo, sv)
    text = prompt(kind, camera, mid, final, light, geo, sv)
    plain = " ".join([t["opening"], t["mids"][mid], t["finals"][final]])
    repeat = (f"iskelet son {SKELETON_BLOCK} · coğrafya son {GEO_BLOCK} · ışık son {LIGHT_BLOCK} "
              f"(geçmiş: {history_source})")
    if pinned:
        repeat = f"{m['pin_line']} · {repeat}"
    base_trace = {"pipeline": "creative", "structured": True, "domain": DOMAIN, "event": event, "ship": "None",
                  "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": GEOS[geo]["text"],
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=m["label"],
        camera=f"{camera} {CAMERA_LABELS[camera]}, sabit (never pans, turns or follows)",
        opening=t["opening"], mid=(mid, t["mids"][mid]), final=(final, t["finals"][final]), plain=plain,
        spot=CAMERA_LABELS[camera], weather=LIGHTS[light],
        axes={"sürüm": sv, "kamera noktası": camera, "orta": mid, "final": final, "ışık": light,
              "coğrafya": f"{geo} {GEOS[geo]['name']}", "kamera modu": "elde, sabit"},
        repeat=repeat)
    trace = {**trace, "mode": mod, "surum": sv, "cografya": geo, "axes_source": history_source,
             "no_vehicle_axis": True, "no_people_axis": True}
    tb = {"kind": kind, "event": event, "surum": sv, "camera": camera, "mid": mid, "final": final,
          "light": light, "geo": geo, "iskelet": sk, "story": st_text, "suffix": tl, "prompt": text,
          "axes_line": axes_line, "compare_lines": hp.div_compare_lines(records, event, mod, sk)}
    if pinned:
        tb["pinned"] = True
    tb["lines"] = lines(tb)
    axes = {"spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": f"{m['tag']}:{sk}",
            "mod": mod, "surum": sv, "kamera": camera, "orta": mid, "final": final, "isik": light,
            "cografya": geo, "iskelet": sk}
    if pinned:
        axes["sabitleme"] = "+".join(m["pin"])
    axes_json = ah.axes_json(event, axes, {"cografya": []})
    structure = {"ates_tahliye": tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {geo} {GEOS[geo]['name']} · kamera = {camera} ({m['label']})",
                 "story_source": f"Hikâye: kod (birebir) · {m['label']}", "story_source_kind": "code",
                 "caption_info": {"opening": t["opening"], "people": None, "kadraj": None,
                                  "beat_2": hp.donma_caption_beat(t["mids"][mid]),
                                  "beat_3": hp.donma_caption_beat(t["finals"][final])},
                 "caption_candidates": None}
    problems = issues(structure, {"prompt": text, "story": st_text, "style_suffix": tl})
    if problems:
        raise es.StructureError(f"{m['label']} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{DOMAIN}|none|{event.lower()}|{m['spot']}##{m['tag']}:{geo}:{sk}|{SKELETON_CAMERA}"
    return {"domain": DOMAIN, "event": event, "ship": None, "spot": m["spot"], "story": st_text, "plain_story": plain,
            "style_suffix": tl, "prompt": text, "combo_key": combo, "trace": trace, "structure": structure,
            "axes_json": axes_json}


def issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin koddan yeniden kurulanla birebir aynı mı + zorunlu/yasak. Boş = gönder."""
    import core.pool_word_gate as pwg
    tb = structure.get("ates_tahliye") or {}
    kind = tb.get("kind")
    if kind not in MODES:
        return [f"ateş tahliye modu geçersiz ({kind})"]
    m = MODES[kind]
    sv = tb.get("surum") or SURUM
    if sv not in SURUMLER[kind]:
        return [f"{m['label']}: sürüm yok ({sv})"]
    try:
        want = prompt(kind, tb.get("camera"), tb.get("mid"), tb.get("final"), tb.get("light"), tb.get("geo"), sv)
        want_story = story(kind, tb["mid"], tb["final"], sv)
        want_tail = kind_tail(kind, tb["camera"], tb["light"], tb["geo"], sv)
    except (es.StructureError, KeyError, TypeError) as e:
        return [str(e)]
    out = []
    if tb.get("iskelet") != skeleton_key(tb["camera"], tb["mid"], tb["final"]):
        out.append("iskelet anahtarı eksenlerle aynı değil")
    if info.get("style_suffix") != want_tail:
        out.append("stil eki kalıp değil")
    if info.get("story") != want_story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != want:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    for need in texts(kind, sv)["required"]:
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    for bad in m.get("forbidden", ()):
        if bad in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    for term in pwg.mode_term_hits(text, m["mod"], tb.get("final")):
        out.append(f"yasak kök: {term}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {MAX_WORDS})")
    if len(text) > MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {MAX_CHARS})")
    return out
