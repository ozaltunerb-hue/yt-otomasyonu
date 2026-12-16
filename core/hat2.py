"""HAT 2 (16 Ara 2026, Bahadır, birleşik talimat Aşama 9): test modları. Hikâye koddan birebir, GPT yok, eksen yok.

İlk mod: 🧊 DOLU · YEŞİL SUPERCELL. Hikâye ve kamera cümlesi talimattan AYNEN. Kamera kuralının (yüksek ve sabit)
tek istisnası bu modun kamerasıdır: göğüs hizası, park etmiş arabanın açık arka kapısı (talimatta açıkça izinli).
Stil ekinin geri kalanı Hat 1 ile aynı: gerçek zaman, gündelik kıyafetli siviller, ham doğal ışık, okunur yazı yok,
simge yapı dokunulmaz. Kie yine ✋ Onay'a bağlı.
"""
from __future__ import annotations

import core.event_structure as es

SURUM = "hat2-v1 (16 Ara)"
MENU_LABEL = "🆕 Hat 2"
DOMAIN = "hat2_disasters"
MAX_WORDS = 230
MAX_CHARS = 1400

DOLU_STORY = (
    "In the very first frame giant hailstones are already hammering a riverfront street in St. Louis under a deep "
    "green-tinted supercell sky, the Gateway Arch standing close and large right behind the street. Hailstones the size "
    "of golf balls bounce off the asphalt and pile up white in the bed of a dark red pickup truck parked at the curb "
    "right in front of the camera. Six people sprint across the street into a gas station. The pickup's rear window "
    "shatters, then the windshields of the parked cars along the street burst one after another and the gas station's "
    "front windows smash. In the final seconds a dark funnel drops from the base of the green cloud beyond the last "
    "buildings and touches down.")
DOLU_CAMERA = (
    "Filmed from the open rear door of a car parked right behind the pickup, at chest height, steady; the camera never "
    "pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face close to the camera.")
# Hat 1 stil ekinin geri kalanı (gerçek zaman, siviller, ham ışık, yazı yok, simge dokunulmaz)
HAT1_STIL = (
    "All people are ordinary civilians in everyday clothes, never hi-vis PPE on civilians; no white hazmat suits. "
    "Raw natural light matching the weather, never glossy or CGI. "
    "Real time, never slow motion, people run at full speed. "
    "No readable signs, text or flags. The Gateway Arch stays standing and untouched.")

# 16 Ara 2026 (2) (Bahadır, 🆕 modları düzeltmesi): (6) açılış İLK KAREDE büyük ve yakın bir şeye çarpar ("hammering a
# riverfront street" temas fiili değildi -> "smashing into the parked cars"); açılıştaki "the Gateway Arch standing close
# and large right behind the street" simge satırına taşındı (tekrar). (1) Simge satırı yakın kalıp
# (kamera_simge.LANDMARK_LINE_YAKIN). Hikâyenin geri kalanı ve kamera cümlesi birebir aynı. Eski hâller *_16ARA altında.
DOLU_STORY_16ARA = DOLU_STORY
HAT1_STIL_16ARA = HAT1_STIL
DOLU_STORY = DOLU_STORY_16ARA.replace(
    "In the very first frame giant hailstones are already hammering a riverfront street in St. Louis under a deep "
    "green-tinted supercell sky, the Gateway Arch standing close and large right behind the street.",
    "In the very first frame giant hailstones are already smashing into the parked cars of a riverfront street in St. "
    "Louis under a deep green-tinted supercell sky.")
assert DOLU_STORY != DOLU_STORY_16ARA


def _stil(landmark: str) -> str:
    import core.kamera_simge as ks
    return HAT1_STIL_16ARA.replace(f"The {landmark} stays standing and untouched.",
                                   ks.landmark_line(landmark, mod_key="hat2:dolu_supercell"))


HAT1_STIL = _stil("Gateway Arch")

# 16 Ara 2026 (3) (Bahadır, test turu düzeltmeleri, madde 2): Seedance Gateway Arch'ı çizmiyor (köprü testinde yerine
# dikilitaş çizdi) -> St. Louis bütün modlarda pasif; dolu supercell coğrafyası Dallas. Hikâyede yalnız "riverfront
# street in St. Louis" -> "downtown street in Dallas"; yeşil gökyüzü, pikap, dolu, camlar, final huni ve kamera aynen.
# Coğrafya cümlesi talimattan birebir; Reunion Tower'ı tarif eder. Sınır (230) için yalnız tekrar birleşti: yakın simge
# satırı ("The {landmark} stands close and large right behind the action, clearly recognizable, standing and
# untouched.") coğrafya cümlesiyle aynı şeyi söylüyor; "clearly recognizable ... untouched" kısıtı coğrafya cümlesinin
# sonuna geldi (ikinci "standing" çıktı). Eski hâller *_16ARA2 altında.
DALLAS_GEO = ("a downtown Dallas street, Reunion Tower — a tall concrete tower topped by a lattice ball — standing close "
              "and large right behind the street")
DOLU_STORY_16ARA2 = DOLU_STORY
HAT1_STIL_16ARA2 = HAT1_STIL
DOLU_STORY = DOLU_STORY_16ARA2.replace("riverfront street in St. Louis", "downtown street in Dallas")
assert DOLU_STORY != DOLU_STORY_16ARA2
HAT1_STIL = HAT1_STIL_16ARA.replace("The Gateway Arch stays standing and untouched.",
                                    f"Setting: {DALLAS_GEO}, clearly recognizable and untouched.")
assert HAT1_STIL != HAT1_STIL_16ARA

MODES = {
    "dolu_supercell": {
        "code": "h2d", "button": "🧊 DOLU · YEŞİL SUPERCELL", "event": "Giant hail under a green supercell in Dallas",
        "event_eski_16ara3": "Giant hail under a green supercell in St. Louis",
        "notion_event": "Dolu · yeşil supercell (Hat 2)", "spot": "open rear door of a car behind the pickup",
        "tag": "H2D", "story": DOLU_STORY, "camera": DOLU_CAMERA, "style": HAT1_STIL,
        "geo": "Dallas", "landmark": "Reunion Tower", "setting": DALLAS_GEO,
        "geo_eski_16ara3": ("St. Louis", "Gateway Arch"),
        "check": ("⚠️ Test: ilk karede yeşil gökyüzü altında dev dolu var mı, kırmızı pikabın kasasında dolu birikiyor "
                  "mu, camlar sırayla kırılıyor mu, finalde hortum iniyor mu, Reunion Tower (top kafesli beton kule) "
                  "büyük ve sağlam mı?"),
    },
}
MODES_PASIF: dict[str, str] = {}


def by_code(code: str) -> str | None:
    for k, m in MODES.items():
        if m["code"] == code and k not in MODES_PASIF:
            return k
    return None


def mode_of(value: str | None) -> str | None:
    if value in MODES and value not in MODES_PASIF:
        return value
    return by_code(value or "")


def active_modes() -> list[str]:
    return [k for k in MODES if k not in MODES_PASIF]


def tail(mod: str) -> str:
    m = MODES[mod]
    return f"{m['camera']} {m['style']}"


def prompt(mod: str) -> str:
    return f"{MODES[mod]['story']} {tail(mod)}"


def lines(tb: dict) -> str:
    m = MODES[tb["mod"]]
    text = tb["prompt"]
    out = [
        f"Mod: {m['button']} · kod hikâye ({MENU_LABEL}, test)",
        f"Sürüm: {tb.get('surum') or SURUM}",
        f"Kamera: «{m['camera']}» (Hat 2 istisnası: göğüs hizası, sabit)",
        f"Coğrafya: {m['geo']} · simge yapı: {m['landmark']} (yakın ve büyük, dokunulmaz)",
        f"Kelime: {len(text.split())} (en fazla {MAX_WORDS}) · karakter: {len(text)} (en fazla {MAX_CHARS})",
        m["check"],
    ]
    return "\n".join(x for x in out if x)


def issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: metin koddan kurulanla birebir aynı mı + limitler + kamera hareket yasağı + açılış kapısı."""
    tb = structure.get("hat2") or {}
    mod = tb.get("mod")
    if mod not in MODES or mod in MODES_PASIF:
        return [f"Hat 2 modu geçersiz ({mod})"]
    m = MODES[mod]
    out = []
    want = prompt(mod)
    if info.get("prompt") != want:
        out.append("prompt kalıpla birebir aynı değil")
    if info.get("story") != m["story"]:
        out.append("hikâye kalıpla birebir aynı değil")
    if info.get("style_suffix") != tail(mod):
        out.append("stil eki kalıp değil")
    text = info.get("prompt") or ""
    if len(text.split()) > MAX_WORDS or len(text) > MAX_CHARS:
        out.append(f"limit aşıldı ({len(text.split())} kelime / {len(text)} karakter)")
    if "never pans, turns or follows" not in text:
        out.append("kamera sabitlik cümlesi eksik")
    import core.acilis_kapisi as ak
    out += [f"açılış kapısı: {x}" for x in ak.opening_issues(ak.opening_of(m["story"]))]
    out += [f"açılış kapısı: {x}" for x in ak.contact_issues(ak.opening_of(m["story"]))]   # 16 Ara (2): temas
    return out


def build_scene(mod: str, records: list | None = None, history_source: str = "yok") -> dict:
    import core.axes_history as ah
    import core.hit_prompts as hp
    from core.skeleton_pipeline import SKELETON_CAMERA
    mod = mode_of(mod)
    if mod is None:
        raise es.StructureError("Hat 2 modu yok veya pasif")
    m = MODES[mod]
    event = m["event"]
    text = prompt(mod)
    tl = tail(mod)
    label = f"{m['button']} · Hat 2"
    base_trace = {"pipeline": "creative", "structured": True, "domain": DOMAIN, "event": event, "ship": "None",
                  "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": m["geo"],
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=label, camera="arka kapı, göğüs hizası, sabit (Hat 2 istisnası)",
        opening=m["story"].split(". ")[0] + ".", mid=("-", "-"), final=("-", "-"), plain=m["story"],
        spot=m["spot"], weather="yeşil supercell",
        axes={"sürüm": SURUM, "coğrafya": m["geo"], "kamera modu": "sabit"},
        repeat=f"sabit hikâye (eksen yok, geçmiş: {history_source})")
    trace = {**trace, "mode": mod, "surum": SURUM, "no_vehicle_axis": True, "no_people_axis": True}
    tb = {"mod": mod, "event": event, "surum": SURUM, "story": m["story"], "suffix": tl, "prompt": text,
          "axes_line": axes_line}
    tb["lines"] = lines(tb)
    axes = {"spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": m["tag"],
            "mod": mod, "surum": SURUM, "kategori": m["notion_event"], "cografya": m["geo"], "simge": m["landmark"]}
    axes_json = ah.axes_json(event, axes, {"cografya": []})
    structure = {"hat2": tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {m['geo']} · kamera = arka kapı ({label})",
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": m["story"], "people": None, "kadraj": None},
                 "caption_candidates": None}
    problems = issues(structure, {"prompt": text, "story": m["story"], "style_suffix": tl})
    if problems:
        raise es.StructureError(f"{m['button']} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{DOMAIN}|none|{event.lower()}|{m['spot']}##{m['tag']}|{SKELETON_CAMERA}"
    return {"domain": DOMAIN, "event": event, "ship": None, "spot": m["spot"], "story": m["story"],
            "plain_story": m["story"], "style_suffix": tl, "prompt": text, "combo_key": combo, "trace": trace,
            "structure": structure, "axes_json": axes_json, "notion_event": m["notion_event"]}
