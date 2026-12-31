"""🗼 Paris · Bir-Hakeim (Hat 2) (27 Ara 2026, Bahadır): 🌉 köprü menüsünde tek hikâyeli test modu.

Prompt talimattan BİREBİR (229 kelime / 1361 karakter): GPT yok, köprü stil eki yok, coğrafya / kamera / beat havuzu yok.
Hat 2 motorundan geçer (config "hat2" = MOD, structure["hat2"]); core.hat2.active_modes()'ta DEĞİL, 🆕 Hat 2 menüsünde
görünmez. Metin sınırı aşarsa kısaltılmaz, Bahadır'a sorulur. Kie yine ✋ Onay'a bağlı.
"""
from __future__ import annotations

MOD = "paris_birhakeim"
VIEW_KEY = f"hat2:{MOD}"
SURUM = "paris-v1 (27 Ara)"
DOMAIN = "hat2_disasters"
MAX_WORDS, MAX_CHARS = 230, 1400
BUTTON = "🗼 Paris · Bir-Hakeim (Hat 2)"
EVENT = "Flooded Seine breaks the Bir-Hakeim metro bridge in Paris"
NOTION_EVENT = "Nehir taşkını ve köprü · Paris Bir-Hakeim (Hat 2)"
SPOT = "upper-floor balcony at the end of the Bir-Hakeim bridge"

# 31 Ara (Bahadır): yalnız açılış hızlandı (su ayaklara çarpıyor, tekne zaten sürükleniyor, tren geçiyor, insanlar zaten
# koşuyor); prompt 228 kelime / 1360 karakter (önce 229 / 1361)
OPENING = (
    "The Seine is already over its banks, brown floodwater crashing against the Bir-Hakeim bridge piers and pouring "
    "across the road below the camera.")
ACTION = (
    "A loose tour boat is already being swept toward the bridge, a metro train is crossing the upper viaduct, and eight "
    "people already run along the flooded quay toward the camera, away from the river, nobody standing still, nobody on "
    "the bridge.")
MID = ("The tour boat slams sideways into a pier and the whole bridge shudders, water bursting up over the lower deck.")
FINAL = ("One span of the bridge breaks and drops into the river, the metro rails above it bending, the empty train left "
         "hanging at the broken edge.")
STORY = f"0-4s: {OPENING} {ACTION} 4-9s: {MID} 9-15s: {FINAL}"
CAMERA = (
    "Handheld footage filmed from an upper-floor balcony of a Passy apartment building at the end of the bridge, looking "
    "diagonally across the bridge; slight hand shake, the camera never pans, turns or follows; one continuous shot, no "
    "zoom, no cuts, no person or face close to the camera.")
TAIL = (
    f"{CAMERA} Setting: Paris, cars stranded in the floodwater. The floodwater is heavy brown river water, never ocean "
    "waves. Ordinary civilians in everyday clothes, natural light, never CGI, no readable signs or text. Everything moves "
    "in real time, people run at full speed. The Eiffel Tower stands close and large right behind the bridge, clearly "
    "recognizable, standing and untouched. Nonstop action from the first frame to the last.")
PROMPT = f"{STORY} {TAIL}"

CHECK = ("⚠️ Test: köprü iki katlı metro köprüsü mü, Eyfel hemen arkasında büyük ve sağlam mı, su ilk karede yola taşıyor mu, "
         "sekiz kişi kameraya koşuyor mu (köprüde kimse yok), 4-9 sn tekne ayağa çarpıyor mu, finalde bir açıklık kopup "
         "boş metro kırık uçta kalıyor mu, kamera sabit mi?")


def lines(tb: dict) -> str:
    p = tb["prompt"]
    return "\n".join((
        f"Mod: {BUTTON} · kod hikâye (tek hikâye, talimattan birebir, test)",
        f"Sürüm: {tb['surum']}",
        "Coğrafya: Paris · simge yapı: Eiffel Tower (yakın ve büyük, dokunulmaz)",
        "Kamera: Passy apartmanı üst kat balkonu, sabit (tek kamera, seçim yok)",
        f"Kelime: {len(p.split())} (en fazla {MAX_WORDS}) · karakter: {len(p)} (en fazla {MAX_CHARS})",
        CHECK))


def issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: metin bayt bayt talimat metni mi + sınır + açılış, dolu sahne, kelime ve kamera kapıları."""
    import re
    import core.acilis_kapisi as ak
    import core.dolu_sahne as ds
    import core.kamera_simge as ks
    import core.pool_word_gate as pwg
    tb = structure.get("hat2") or {}
    text = info.get("prompt") or ""
    out = []
    if tb.get("surum") != SURUM:
        out.append(f"sürüm yok ({tb.get('surum')})")
    if text != PROMPT:
        out.append("prompt talimat metniyle birebir aynı değil")
    if info.get("story") != STORY:
        out.append("hikâye talimat metniyle birebir aynı değil")
    if info.get("style_suffix") != TAIL:
        out.append("metnin ikinci kısmı talimat metniyle birebir aynı değil")
    if len(text.split()) > MAX_WORDS or len(text) > MAX_CHARS:
        out.append(f"limit aşıldı ({len(text.split())} kelime / {len(text)} karakter)")
    out += [f"açılış kapısı: {x}" for x in ak.contact_issues(ak.opening_of(text), VIEW_KEY)]
    out += ds.issues(text, VIEW_KEY)   # açılış fiili (build-up) kapısı bunun içinde
    out += ks.camera_issues(text)
    out += [f"yasak kök: {x}" for x in pwg.term_hits(text)]
    out += [f"yasak araç: {x}" for x in re.findall(r"\b(?:bus|buses|taxis?)\b", text, re.I)]
    return out


def build_scene() -> dict:
    """Sahne (GPT yok, seçim yok): her çağrıda aynı metin."""
    import core.axes_history as ah
    import core.event_structure as es
    import core.hit_prompts as hp
    from core.skeleton_pipeline import SKELETON_CAMERA
    trace, axes_line = hp.mode_display(
        {"trace": {"pipeline": "creative", "structured": True, "domain": DOMAIN, "event": EVENT, "ship": "None",
                   "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": "Bir-Hakeim bridge, Paris",
                   "outcome": "-", "recent_count": 0}},
        {}, mode=BUTTON, camera="Passy apartmanı üst kat balkonu, sabit", opening=OPENING, mid=("M", MID),
        final=("F", FINAL), plain=STORY, spot=SPOT,
        axes={"sürüm": SURUM, "coğrafya": "Paris", "kamera modu": "sabit"}, repeat="yok (tek hikâye)")
    trace = {**trace, "mode": MOD, "surum": SURUM, "cografya": "Paris", "no_vehicle_axis": True, "no_people_axis": True}
    tb = {"mod": MOD, "event": EVENT, "surum": SURUM, "story": STORY, "suffix": TAIL, "prompt": PROMPT,
          "axes_line": axes_line}
    tb["lines"] = lines(tb)
    axes_json = ah.axes_json(EVENT, {
        "spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": "PBH", "mod": MOD,
        "surum": SURUM, "kategori": NOTION_EVENT, "kamera": "Passy balkonu", "cografya": "Paris",
        "simge": "Eiffel Tower"}, {"cografya": []})
    structure = {"hat2": tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Paris · Passy apartmanı üst kat balkonu ({BUTTON})",
                 "story_source": f"Hikâye: kod (birebir) · {BUTTON}", "story_source_kind": "code",
                 "caption_info": {"opening": OPENING, "people": None, "kadraj": None}, "caption_candidates": None}
    problems = issues(structure, {"prompt": PROMPT, "story": STORY, "style_suffix": TAIL})
    if problems:
        raise es.StructureError(f"{BUTTON} son denetimden geçmedi: " + "; ".join(problems))
    return {"domain": DOMAIN, "event": EVENT, "ship": None, "spot": SPOT, "story": STORY, "plain_story": STORY,
            "style_suffix": TAIL, "prompt": PROMPT, "combo_key": f"{DOMAIN}|none|{EVENT.lower()}|{SPOT}##PBH|{SKELETON_CAMERA}",
            "trace": trace, "structure": structure, "axes_json": axes_json, "notion_event": NOTION_EVENT}
