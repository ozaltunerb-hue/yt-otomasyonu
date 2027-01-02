# ⭐ Hit kalıbı (12 Kas 2026, Bahadır). Hesap düşüşte; sadece hit seviyesinde (9/10) video isteniyor. Hit videoyu üreten
# gerçek Kie prompt'unun ÇERÇEVESİ (kamera/kadraj cümlesi, stil ve kural cümleleri, cümle sırası, bağlaçlar) birebir;
# olaylar her basışta değişir (video kopya görünmesin).
#
# Kaynak: Notion "DeepMyster Youtube Otomasyonu" kayıtları (dashboard_data/notion_runs.json ile birebir aynı). Tarihler
# Türkiye saati (Notion UTC: -3 saat).
#
# Normal üretim yolu DEĞİŞMEZ: mod sadece Telegram "⭐ Hit kalıbı" butonundan açılır (config["hit_env"]). Seçim normal
# hattın kendisi (ortam zorlanır, T4+U11 dışlanır: es.HIT_OVERRIDE), metin burada hit kalıbına yerleştirilir. GPT yok.
import re

import core.event_structure as es

FIRE_TORNADO = es.FIRE_TORNADO

# ── Hit prompt'ları (Kie'ye giden TAM metin, birebir) ────────────────────────────────────────────────────────────────
HIT_PROMPTS = {
    # 5 Kas 2026 00:13 üretimi (T4+U11, forest_edge, çatı terası); 9/10 kilit videosu. Notion 40ed048d625e81dba114c29e14ecd258
    FIRE_TORNADO: {
        "source": "5 Kas 2026 00:13",
        "notion": "40ed048d-625e-81db-a114-c29e14ecd258",
        "combo_key": "fire_disasters|none|fire tornado tears across a burning roadside|rooftop terrace above a wooded "
                     "residential area##T4+U11|bystander_handheld",
        "prompt": (
            "0-4s: A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, "
            "tears out of a burning forest into a residential area, its wide base engulfing the houses. Two people run "
            "away in the street below. 4-9s: The pickup truck is shoved sideways as the huge base of the fire tornado "
            "sweeps past right behind it. 9-15s: A wooden garage beside a house across the street bursts apart, "
            "burning boards spiraling up. Handheld footage filmed on a rooftop terrace above a wooded residential area, "
            "high vantage, the tornado filling half the frame, top never cut off, two or three people fleeing below; "
            "slight hand shake, the camera stays fixed, an empty foreground; one continuous shot, no zoom, no cuts, no "
            "person or face close to the camera. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating "
            "funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves in real time, "
            "never in slow motion, people run at full speed. No readable signs, text or flags."),
        # hit'in kendi parçaları (fark satırı ve testler için)
        "parts": {"env": "forest_edge", "people": "Two people run away in the street below.", "beat_2": "T4",
                  "beat_3": "U11", "vehicle": "pickup truck"},
    },
    # 13 Eki 2026 11:23 üretimi (13 Eki 2,13M hit). KAYIT: buton şimdilik görünmez
    es.PYROCLASTIC: {
        "source": "13 Eki 2026 11:23",
        "notion": "3f8d048d-625e-8183-aee5-ea111581308e",
        "combo_key": "volcano_disasters|none|pyroclastic cloud races down into a village street|hillside terrace facing "
                     "the erupting volcano##P2+Q1|bystander_handheld",
        "prompt": (
            "0-4s: A pyroclastic cloud races down the volcano’s flank and slams into a village street. Four villagers, "
            "caught in the chaos, immediately dart away, their figures barely visible against the ashen background. "
            "4-9s: The deadly cloud crashes through, snapping street trees like twigs and toppling power poles, "
            "striking the ground with force. 9-15s: The cloud's fury intensifies, slamming into a house, its walls "
            "crumbling under pressure, debris swirling amid the advancing ash. Handheld footage shot by a person "
            "standing on a hillside terrace above the village, high vantage looking down over the village street "
            "toward the erupting volcano; slight hand shake, the camera stays fixed on the terrace, tilting down no "
            "more than slightly and never descending, the erupting volcano always visible in the upper third of the "
            "frame, a corner of the terrace railing in the foreground; one continuous shot, no zoom, no cuts. "
            "Bystanders wear civilian clothes, no hi-vis PPE; responders wear service uniforms. Raw natural light "
            "matching the weather, never glossy or CGI; no hazmat suits. No readable signs, text or flags."),
    },
    # 9 Eki 2026 21:52 üretimi (19 Eki 3,02M hit). KAYIT: buton şimdilik görünmez
    es.WILDFIRE: {
        "source": "9 Eki 2026 21:52",
        "notion": "3f4d048d-625e-81f9-a10f-eaf888802f52",
        "combo_key": "fire_disasters|none|wall of flames sweeps into a hillside neighborhood|balcony of a hillside "
                     "house##K5+L4|bystander_handheld",
        "prompt": (
            "0-4s: A towering wall of flames sweeps down the forested slope and slams into the edge of the "
            "neighborhood, igniting roofs and trees. Five people run desperately, scattering in various directions to "
            "escape the rapidly encroaching inferno. 4-9s: The white van accelerates, executing a sharp U-turn and "
            "leaves the scene, just as the flames close in behind. 9-15s: The advancing fire consumes an entire line "
            "of trees, their tops exploding into fiery embers, rising into the swirling sky. Handheld footage shot by "
            "a person standing on a balcony of a hillside house overlooking the street and the burning slope, eye "
            "level, normal lens; slight hand shake, the camera pans to follow the wall of flames; no zoom, no cuts. "
            "Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service "
            "uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No "
            "readable signs, text or flags."),
    },
}

# Telegram'da butonu görünen olaylar (kül bulutu ve orman metinleri kayıtlı, butonları şimdilik yok)
HIT_ACTIVE_EVENTS = (FIRE_TORNADO,)
HIT_ENVS = {FIRE_TORNADO: ("forest_edge", "tree_street", "village_woods")}
# Hit videonun kendi kurgusu: bu modda hiç seçilmez
HIT_BANNED_PAIRS = {FIRE_TORNADO: {("T4", "U11")}}
MODE_LABEL = "⭐ Hit kalıbı"

_FT = HIT_PROMPTS[FIRE_TORNADO]
# Kalıbın sabit kuyruğu: 9-15s cümlesinden sonraki her şey (kamera/kadraj cümlesi + stil ve kural cümleleri), birebir
HIT_TAIL = {FIRE_TORNADO: _FT["prompt"][_FT["prompt"].index("Handheld footage filmed on a rooftop terrace"):]}
# Hit prompt'ta olmayan, sonradan eklenen iki cümle: bu modda YOK
ADDED_LINES = {FIRE_TORNADO: ("Full action from the very first frame to the last.",
                              es.CONTINUATION_LINES[FIRE_TORNADO])}


def is_active(event: str | None) -> bool:
    return event in HIT_ACTIVE_EVENTS


def envs(event: str) -> tuple[str, ...]:
    return HIT_ENVS.get(event, ())


def override(event: str, env: str) -> dict:
    """es.HIT_OVERRIDE değeri: seçimde ortam zorlanır, hit çifti dışlanır."""
    if not is_active(event) or env not in envs(event):
        raise ValueError(f"Hit kalıbı bu olay/ortamda yok: {event} / {env}")
    return {"event": event, "fire_env": env, "banned_pairs": {event: set(HIT_BANNED_PAIRS.get(event, set()))}}


async def no_gpt(*args, **kwargs):
    raise RuntimeError("Hit kalıbında GPT çağrılmaz")


def hit_slices(event: str, slices: dict) -> dict:
    """Normal hattın birebir dilimleri; 9-15s'teki devam cümlesi (hit'te yoktu) çıkarılır."""
    cont = es.CONTINUATION_LINES.get(event)
    s3 = slices["slice_3"]
    if cont:
        if not s3.endswith(" " + cont):
            raise es.StructureError("Hit kalıbı: 9-15s devam cümlesiyle bitmiyor (beklenmeyen dilim)")
        s3 = s3[:-len(cont) - 1]
    return {**slices, "slice_3": s3}


def build_story(spec: dict, slices: dict) -> str:
    return es.assemble_story(spec, slices)


def build_prompt(event: str, story: str) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(story, HIT_TAIL[event])


def _q(text: str) -> str:
    return f"«{text}»"


def diff_lines(event: str, spec: dict, slices: dict) -> str:
    """Onay mesajı: mod satırı + hit prompt'a göre değişen parçalar (her biri ayrı satır)."""
    hit = HIT_PROMPTS[event]
    p = hit["parts"]
    env = spec.get("fire_env")
    kv_hit = es.FIRE_TOR_ENVS[p["env"]]["key"]
    s2_hit = es.beat_text(event, "slice_2", p["beat_2"], p["vehicle"])
    s3_hit = es.beat_text(event, "slice_3", p["beat_3"], p["vehicle"])
    s2_hit = s2_hit[0].upper() + s2_hit[1:] + "."
    s3_hit = s3_hit[0].upper() + s3_hit[1:] + "."
    def line(name, before, after, tag=""):
        return f"• {name}{tag}: aynı" if before == after else f"• {name}{tag}: {_q(before)} → {_q(after)}"
    return "\n".join([
        f"Mod: {MODE_LABEL} (kaynak: {hit['source']})",
        "Hit prompt'a göre değişen parçalar (kamera, kadraj, stil ve kural cümleleri birebir hit):",
        line("Açılış", kv_hit, spec["key_visual"], f" ({p['env']} → {env})"),
        line("İnsan", p["people"], slices["slice_1_rest"]),
        line("4-9s", s2_hit, slices["slice_2"], f" ({p['beat_2']} → {spec['beat_2']})"),
        line("9-15s", s3_hit, slices["slice_3"], f" ({p['beat_3']} → {spec['beat_3']})"),
        line("Araç", p["vehicle"], spec["vehicle"]),
        "• Hit'te olmayan iki cümle yok: " + " / ".join(_q(x) for x in ADDED_LINES[event]),
    ])


def apply(scene: dict, env: str) -> dict:
    """Normal hattın kurduğu sahneyi hit kalıbına çevirir (aynı seçimler, hit çerçevesi). structure["hit"] Kie öncesi
    son denetimin (submit_issues) ve yeniden yazımın kaynağıdır."""
    event = scene["event"]
    st = scene.get("structure") or {}
    spec, slices = st.get("spec"), st.get("slices")
    if not is_active(event) or not spec or spec.get("fire_env") != env:
        raise es.StructureError(f"Hit kalıbı kurulamadı: {event} / {env}")
    hs = hit_slices(event, slices)
    story = build_story(spec, hs)
    prompt = build_prompt(event, story)
    hit = {"event": event, "env": env, "source": HIT_PROMPTS[event]["source"], "slices": hs, "story": story,
           "suffix": HIT_TAIL[event], "prompt": prompt, "lines": diff_lines(event, spec, hs)}
    problems = issues({**st, "hit": hit}, {"prompt": prompt, "story": story, "style_suffix": HIT_TAIL[event]})
    if problems:
        raise es.StructureError("Hit kalıbı son denetimden geçmedi: " + "; ".join(problems))
    label = es.FIRE_TOR_ENVS[env]["label"]
    structure = {**st, "hit": hit,
                 "environment": f"Ortam: {label} ({env}) · kamera = hit kalıbı (rooftop terrace above a wooded "
                                "residential area)",
                 "story_source": f"Hikâye: kod (birebir) · {MODE_LABEL}"}
    trace = {**(scene.get("trace") or {}), "mode": "hit", "hit_source": hit["source"]}
    # 12 Kas (5): Onay görüntüsü gerçek hit parçalarını gösterir (prompt aynı)
    shown, structure["axes_line"] = _hit_display(scene, structure, hit)
    trace = {**shown, "mode": "hit", "hit_source": hit["source"]}
    return {**scene, "story": story, "style_suffix": HIT_TAIL[event], "prompt": prompt, "structure": structure,
            "trace": trace}


def issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin hit kalıbıyla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    hit, spec = structure["hit"], structure["spec"]
    event = hit["event"]
    out = []
    if spec.get("key_visual") != es.expected_key_visual(event, spec["spot"], spec.get("opening")):
        out.append("kilit görsel spec'te değişmiş")
    if spec.get("fire_env") != hit["env"]:
        out.append("ortam seçilenle aynı değil")
    if (spec["beat_2"], spec["beat_3"]) in HIT_BANNED_PAIRS.get(event, set()):
        out.append(f"hit çifti seçildi ({spec['beat_2']}+{spec['beat_3']})")
    story = build_story(spec, hit["slices"])
    prompt = build_prompt(event, story)
    if info.get("style_suffix") != HIT_TAIL[event]:
        out.append("stil eki hit kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye hit kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt hit kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    for added in ADDED_LINES[event]:
        if added in text:
            out.append(f"hit'te olmayan cümle var: {added}")
    if len(text.split()) > es.max_prompt_words(event):
        out.append(f"prompt {len(text.split())} kelime (en fazla {es.max_prompt_words(event)})")
    if len(text) > es.max_prompt_chars(event):
        out.append(f"prompt {len(text)} karakter (en fazla {es.max_prompt_chars(event)})")
    return out


# ── ⭐ Hit kalıbı · Yaklaşma ─────────────────────────────────────────────────────────────────────────────────────────
# v1 (12 Kas 2026 (3), Bahadır; 2bb750f): ortama göre açılış, "run up the street ... away from the fire tornado", 4-9s
# ateş hortumu T* havuzu ("Halfway down the street, " öneki), Y1-Y4, "A rotating funnel of flame" stil eki. PASİF KAYIT:
# v2 (aşağıda) bütün metinleri yeniden tanımladı. Silinmedi; hiçbir yol bu sözlüğü kullanmaz.
YAKLASMA_ATES_HORTUMU_V1 = {
    "openings": {
        "forest_edge": "A colossal spinning fire tornado, a twisting funnel several times taller than the houses and "
                       "trees, tears out of a burning forest at the far end of the street and advances down the street "
                       "toward the camera, its wide base engulfing the houses on both sides.",
        "tree_street": "A colossal spinning fire tornado, a twisting funnel several times taller than the houses and "
                       "trees, tears out of a burning forest at the far end of a tree-lined street and advances down "
                       "the street toward the camera, its wide base engulfing the trees and houses on both sides.",
        "village_woods": "A colossal spinning fire tornado, a twisting funnel several times taller than the houses and "
                         "trees, tears out of the burning woods at the far end of the village road and advances down "
                         "the road toward the camera, its wide base engulfing the houses on both sides.",
    },
    # village_woods'ta sonraki cümlelerde "street" yerine "road"
    "street": {"forest_edge": "street", "tree_street": "street", "village_woods": "road"},
    "long_street": {"forest_edge": "a long street", "tree_street": "a long street",
                    "village_woods": "a long village road"},
    "people": {2: "Two people run up the {street} below, away from the fire tornado.",
               3: "Three people run up the {street} below, away from the fire tornado."},
    "mid_prefix": "Halfway down the {street}, ",
    "finals": {
        "Y1": "Right below the terrace, the fire tornado reaches the nearest house and tears its roof off, burning "
              "boards spiraling up into the funnel.",
        "Y2": "Right below the terrace, the fire tornado swallows the nearest house, its whole front wall ripped away "
              "and sucked into the funnel.",
        "Y3": "Right below the terrace, the porch and upper floor of the nearest house are torn apart by the base of "
              "the fire tornado, burning planks whirling past the camera.",
        "Y4": "Right below the terrace, the fire tornado rips the backyard shed and fence of the nearest house apart, "
              "burning boards spiraling up past the camera.",
    },
    "camera": {True: "the camera turns slowly to keep the tornado in frame as it approaches",
               False: "the camera stays fixed"},
    "tail": ("Handheld footage filmed on a rooftop terrace looking straight down {long_street} into the distance, high "
             "vantage, the tornado growing larger in the frame as it approaches, top never cut off, two or three "
             "people fleeing below; slight hand shake, {camera}, an empty foreground; one continuous shot, no zoom, no "
             "cuts, no person or face close to the camera. Civilians in everyday clothes, no hazmat suits, never CGI. "
             "A rotating funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves "
             "in real time, never in slow motion, people run at full speed. No readable signs, text or flags."),
    # Araç savrulması / dönmesi / takla içeren ortalar bu modda hiç seçilmez (üçü normal yolda da zaten pasif):
    # T1 araç havaya kalkar ve fırlatılır, T5 ters döner (takla), T6 araç döner. T4 ("shoved sideways") kullanılabilir.
    "excluded_mids": {"T1": "araç havaya kalkar, fırlatılır", "T5": "araç ters döner (takla)",
                      "T6": "araç döner"},
}
YAKLASMA_EVENTS = (FIRE_TORNADO,)

# ── v2 (12 Kas 2026 (4), Bahadır): coğrafya ekseni + sürekli aksiyon + yan görünüm huni + O1-O5 ortaları ───────────────
# Yaklaşma modunun TÜM metinleri yeniden tanımlandı (v1 yukarıda pasif kayıt). T* havuzu bu modda KULLANILMAZ (havuzda
# aynen duruyor, normal yol ve ⭐ Hit kalıbı değişmez). O5 (araç tek parça fırlatılır) araç savurma yasağının SADECE bu
# modda kaldırıldığı orta; başka hiçbir mod/olay/havuz bu metni görmez.
APPROACH_MODE_LABEL = "⭐ Hit kalıbı · Yaklaşma"
# Kamera: True = yaklaşan hortumu yavaşça takip eder, False = sabit (Bahadır, varsayılan True)
YAKLASMA_KAMERA_TAKIP = True
YAKLASMA_MAX_WORDS = 230
YAKLASMA_MAX_CHARS = 1400
# v1'in Y3 sığma koruması (12 Kas (3)): v2 metinleriyle bütün kombinasyonlar sınıra sığıyor, gereksiz. Pasif (False);
# açılırsa yine sınırı aşan finali aday dışı bırakır
YAKLASMA_SIGMA_KORUMASI = False
YAKLASMA_TARIF = "yan görünüm (v2)"
# Coğrafya: son YAKLASMA_GEO_BLOCK üretimin coğrafyası elenir. 5 Kas hit'i G1 sayılır: geçmişin en başına G1 işlenir
YAKLASMA_GEO_BLOCK = 3
YAKLASMA_GEO_SEED = ("G1",)
YAKLASMA_ATES_HORTUMU = {
    "geos": {
        "G1": {"name": "Kaliforniya", "forest": "a burning pine forest", "houses": "wooden suburban houses"},
        "G2": {"name": "Avustralya", "forest": "burning eucalyptus bushland",
               "houses": "tin-roofed weatherboard houses"},
        "G3": {"name": "Yunanistan", "forest": "a burning pine forest",
               "houses": "whitewashed terracotta-roofed houses"},
        "G4": {"name": "Kanada", "forest": "a burning spruce forest", "houses": "dark-roofed timber houses"},
        "G5": {"name": "Portekiz", "forest": "a burning eucalyptus forest", "houses": "tile-roofed stone houses"},
    },
    "openings": {
        "forest_edge": "A colossal fire tornado, a twisting funnel several times taller than the houses, tears out of "
                       "{forest} at the far end of the street and advances toward the camera, engulfing the {houses} "
                       "on both sides, flinging burning branches and roof shingles into the street.",
        "tree_street": "A colossal fire tornado, a twisting funnel several times taller than the houses, tears out of "
                       "{forest} at the far end of a tree-lined street and advances toward the camera, engulfing the "
                       "{houses} on both sides, flinging burning branches and roof shingles into the street.",
        "village_woods": "A colossal fire tornado, a twisting funnel several times taller than the houses, tears out "
                         "of {forest} at the far end of the village road and advances toward the camera, engulfing the "
                         "{houses} on both sides, flinging burning branches and roof shingles into the road.",
    },
    # village_woods'ta insan, orta ve stil cümlelerinde "street" yerine "road"
    "street": {"forest_edge": "street", "tree_street": "street", "village_woods": "road"},
    "long_street": {"forest_edge": "a long street", "tree_street": "a long street",
                    "village_woods": "a long village road"},
    "people": {2: "Two people run up the {street} below.", 3: "Three people run up the {street} below."},
    "action": "Burning debris rains down from the very first frame.",
    "mids": {
        "O1": "Halfway down the street, the fire tornado rips the roof off a house and a power pole crashes across "
              "the road just in front of the {vehicle}.",
        "O2": "Halfway down the street, the base of the fire tornado sweeps over the {vehicle}, shattering its windows "
              "and setting it ablaze.",
        "O3": "Halfway down the street, the fire tornado uproots a tall burning tree and slams it across the road onto "
              "the {vehicle}, crushing its hood.",
        # 12 Kas (4), Bahadır (3. seçenek): "on either side of the road" çıktı (village_woods + O4 + Y4 + takip 231 kelimeydi)
        "O4": "Halfway down the street, two houses burst into flames as the fire tornado passes between them, their "
              "roofs peeling off into the funnel.",
        "O5": "Halfway down the street, the fire tornado lifts the {vehicle} off the road and hurls it, in one piece, "
              "into the burning front yard of a house.",
    },
    "finals": {
        "Y1": "Right below the terrace, the fire tornado reaches the nearest house and tears its roof off, burning "
              "boards spiraling up into the funnel.",
        "Y2": "Right below the terrace, the fire tornado swallows the nearest house, its whole front wall ripped away "
              "and sucked into the funnel.",
        "Y3": "Right below the terrace, the porch and upper floor of the nearest house are torn apart, burning planks "
              "whirling past the camera.",
        "Y4": "Right below the terrace, the fire tornado rips the backyard shed and fence of the nearest house apart, "
              "burning boards spiraling up past the camera.",
    },
    # iki çatı/ev yıkımı art arda olmasın (Bahadır)
    "banned_pairs": {("O1", "Y1"), ("O4", "Y1")},
    "vehicle_throw_mid": "O5",
    "camera": {True: "the camera turns slowly to keep the tornado in frame", False: "the camera stays fixed"},
    "tail": ("Handheld footage filmed on a rooftop terrace looking down {long_street}, high vantage, the tornado "
             "growing larger in the frame as it approaches, top never cut off; slight hand shake, {camera}; one "
             "continuous shot, no zoom, no cuts, no face close to the camera. Civilians in everyday clothes, never "
             "CGI. Seen from the side, a tall funnel of flame narrowing toward the ground, spiral bands of fire "
             "climbing its sides, debris orbiting it; never a plume, explosion, ring or hollow eye. Real time, never "
             "slow motion, people run at full speed. No readable signs, text or flags."),
}
_YK = YAKLASMA_ATES_HORTUMU
O5_WARNING = "⚠️ Araç savurma ortası (O5): videoda aracın tek parça kalıp kalmadığını kontrol et."
_GEO_MEMORY: list[str] = []


def yaklasma_is_active(event: str | None) -> bool:
    return event in YAKLASMA_EVENTS


def yaklasma_envs(event: str) -> tuple[str, ...]:
    return tuple(_YK["openings"]) if yaklasma_is_active(event) else ()


def yaklasma_override(event: str, env: str) -> dict:
    """es.HIT_OVERRIDE değeri: ortam zorlanır (normal hattın 4-9s/9-15s seçimi bu modda atılır; ek dışlama yok)."""
    if not yaklasma_is_active(event) or env not in yaklasma_envs(event):
        raise ValueError(f"{APPROACH_MODE_LABEL} bu olay/ortamda yok: {event} / {env}")
    return {"event": event, "fire_env": env, "banned_pairs": {event: set()}}


def _st(env: str, text: str) -> str:
    return text.replace("street", "road") if _YK["street"][env] == "road" else text


def yaklasma_camera_text(follow: bool | None = None) -> str:
    return _YK["camera"][bool(YAKLASMA_KAMERA_TAKIP if follow is None else follow)]


def yaklasma_tail(env: str, follow: bool | None = None) -> str:
    return _YK["tail"].format(long_street=_YK["long_street"][env], camera=yaklasma_camera_text(follow))


def yaklasma_opening(env: str, geo: str) -> str:
    g = _YK["geos"][geo]
    return _YK["openings"][env].format(forest=g["forest"], houses=g["houses"])


def yaklasma_people(env: str, n: int) -> str:
    if n not in _YK["people"]:
        raise es.StructureError(f"{APPROACH_MODE_LABEL}: kişi sayısı 2 ya da 3 olmalı ({n})")
    return _YK["people"][n].format(street=_YK["street"][env])


def yaklasma_mid(env: str, mid: str, vehicle: str | None) -> str:
    if mid not in _YK["mids"]:
        raise es.StructureError(f"{APPROACH_MODE_LABEL}: {mid} bu modda yok (orta O1-O5)")
    return _st(env, _YK["mids"][mid]).format(vehicle=vehicle or "")


def _lru(ids: list[str], seen: list[str], rng=None) -> str:
    import random
    last = {f: max((i for i, x in enumerate(seen) if x == f), default=-1) for f in ids}
    lo = min(last.values())
    return (rng or random).choice([f for f in ids if last[f] == lo])


def yaklasma_tags(event: str, history: list[str]) -> list[str]:
    """Olay çifti geçmişi (eskiden yeniye), sadece bu modun O*+Y* kayıtları."""
    return [t for t in es.beat_history(event, history or []) if re.fullmatch(r"O\d+\+Y\d+", t)]


def yaklasma_choose_mid(event: str, history: list[str], rng=None) -> str:
    """O1-O5 arasında LRU: hiç kullanılmamış ya da en eski kullanılan orta; eşitlikte rastgele."""
    return _lru(list(_YK["mids"]), [t.split("+")[0] for t in yaklasma_tags(event, history)], rng)


def yaklasma_choose_final(event: str, history: list[str], rng=None, fits=None, mid: str | None = None) -> str:
    """Y1-Y4 arasında LRU; yasak çiftler (O1+Y1, O4+Y1) aday olmaz. fits: sığma koruması (YAKLASMA_SIGMA_KORUMASI)."""
    ids = [f for f in _YK["finals"] if (mid, f) not in _YK["banned_pairs"] and (fits is None or fits(f))]
    if not ids:
        raise es.StructureError(f"{APPROACH_MODE_LABEL}: final adayı kalmadı (orta {mid})")
    return _lru(ids, [t.split("+")[1] for t in yaklasma_tags(event, history)], rng)


def yaklasma_geo_history(records: list | None) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun coğrafyaları; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == FIRE_TORNADO and axes.get("mod") == "yaklasma"
                and axes.get("cografya") in _YK["geos"]):
            out.append(axes["cografya"])
    return out


def yaklasma_choose_geo(used: list[str] | None = None, rng=None) -> str:
    """Coğrafya: G1 (5 Kas hit'i) geçmişin başına işlenir, son YAKLASMA_GEO_BLOCK coğrafya elenir, kalanlardan rastgele.
    used: Notion geçmişi (eskiden yeniye); None ise süreç hafızası."""
    import random
    seen = list(YAKLASMA_GEO_SEED) + list(_GEO_MEMORY if used is None else used)
    blocked = set(seen[-YAKLASMA_GEO_BLOCK:])
    cands = [g for g in _YK["geos"] if g not in blocked] or list(_YK["geos"])
    return (rng or random).choice(cands)


def yaklasma_story(env: str, geo: str, people: int, mid: str, vehicle: str | None, final: str) -> str:
    a, b, c = es.SLICE_LABELS
    return (f"{a}: {yaklasma_opening(env, geo)} {yaklasma_people(env, people)} {_YK['action']} "
            f"{b}: {yaklasma_mid(env, mid, vehicle)} {c}: {_YK['finals'][final]}")


def yaklasma_prompt(env: str, geo: str, people: int, mid: str, vehicle: str | None, final: str,
                    follow: bool | None = None) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(yaklasma_story(env, geo, people, mid, vehicle, final), yaklasma_tail(env, follow))


def yaklasma_lines(ap: dict) -> str:
    """Onay mesajı satırları."""
    label = es.FIRE_TOR_ENVS[ap["env"]]["label"]
    text = ap["prompt"]
    lines = [
        f"Mod: {APPROACH_MODE_LABEL}",
        f"Coğrafya: {ap['geo']} {_YK['geos'][ap['geo']]['name']}",
        f"Ortam: {label} ({ap['env']})",
        f"Orta (4-9s): {ap['mid']} «{yaklasma_mid(ap['env'], ap['mid'], ap['vehicle'])}»",
        f"Final (9-15s): {ap['final']} «{_YK['finals'][ap['final']]}»",
        "Kamera: " + ("takip (yaklaşan hortumu yavaşça takip eder)" if ap["follow"] else "sabit"),
        f"Kelime: {len(text.split())} (en fazla {YAKLASMA_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {YAKLASMA_MAX_CHARS})",
        f"Hortum tarifi: {YAKLASMA_TARIF}",
    ]
    if ap["mid"] == _YK["vehicle_throw_mid"]:
        lines.append(O5_WARNING)
    return "\n".join(lines)


def _yaklasma_axes(js, tag: str, geo: str):
    import json
    try:
        data = json.loads(js)
    except (TypeError, ValueError):
        return js
    if isinstance(data.get("axes"), dict):
        data["axes"]["beats"] = tag
        data["axes"]["mod"] = "yaklasma"
        data["axes"]["cografya"] = geo
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def yaklasma_apply(scene: dict, env: str, history: list[str] | None = None, rng=None,
                   follow: bool | None = None, geo_used: list[str] | None = None) -> dict:
    """Normal hattın kurduğu sahneden (aynı ortam, araç, kişi sayısı) Yaklaşma prompt'u kurar. Coğrafya G1-G5 (son 3
    elenir), orta O1-O5 LRU, final Y1-Y4 LRU (yasak çiftler hariç). Normal hattın T*/U* seçimi atılır.
    structure["approach"] Kie öncesi son denetimin (submit_issues) ve yeniden yazımın kaynağıdır."""
    event = scene["event"]
    st = scene.get("structure") or {}
    spec = st.get("spec")
    if not yaklasma_is_active(event) or not spec or spec.get("fire_env") != env:
        raise es.StructureError(f"{APPROACH_MODE_LABEL} kurulamadı: {event} / {env}")
    follow = bool(YAKLASMA_KAMERA_TAKIP if follow is None else follow)
    vehicle, people = spec.get("vehicle"), spec.get("people")
    geo = yaklasma_choose_geo(geo_used, rng)
    mid = yaklasma_choose_mid(event, history or [], rng)

    def fits(f):
        p = yaklasma_prompt(env, geo, people, mid, vehicle, f, follow)
        return len(p.split()) <= YAKLASMA_MAX_WORDS and len(p) <= YAKLASMA_MAX_CHARS
    final = yaklasma_choose_final(event, history or [], rng, fits if YAKLASMA_SIGMA_KORUMASI else None, mid)
    old_tag, new_tag = es.beat_tag(spec["beat_2"], spec["beat_3"]), es.beat_tag(mid, final)
    with es._BEAT_LOCK:   # seçim anı hafızası: atılan T*+U* yerine bu üretimin gerçek çifti
        mem = es._BEAT_MEMORY.get(event, [])
        if mem and mem[-1] == old_tag:
            mem[-1] = new_tag
    _GEO_MEMORY.append(geo)
    del _GEO_MEMORY[:-12]
    story = yaklasma_story(env, geo, people, mid, vehicle, final)
    tail = yaklasma_tail(env, follow)
    prompt = yaklasma_prompt(env, geo, people, mid, vehicle, final, follow)
    ap = {"event": event, "env": env, "geo": geo, "mid": mid, "final": final, "vehicle": vehicle, "people": people,
          "follow": follow, "story": story, "suffix": tail, "prompt": prompt, "version": 2}
    ap["lines"] = yaklasma_lines(ap)
    problems = yaklasma_issues({**st, "approach": ap}, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{APPROACH_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = scene.get("combo_key", "")
    if f"#{old_tag}|" in combo:
        combo = combo.replace(f"#{old_tag}|", f"#{new_tag}|")
    label = es.FIRE_TOR_ENVS[env]["label"]
    cap_info = {**(st.get("caption_info") or {}), "opening": yaklasma_opening(env, geo),
                "beat_2": yaklasma_mid(env, mid, vehicle)[:-1], "beat_3": _YK["finals"][final][:-1]}
    structure = {**st, "approach": ap, "caption_info": cap_info,
                 "environment": f"Ortam: {label} ({env}) · coğrafya {geo} {_YK['geos'][geo]['name']} · kamera = "
                                f"{APPROACH_MODE_LABEL} (rooftop terrace, {'takip' if follow else 'sabit'})",
                 "story_source": f"Hikâye: kod (birebir) · {APPROACH_MODE_LABEL}"}
    if st.get("axes_json"):
        structure["axes_json"] = _yaklasma_axes(st["axes_json"], new_tag, geo)
    # 12 Kas (5): Onay görüntüsü gerçek Yaklaşma parçalarını ve gerçek kamerayı gösterir (prompt aynı)
    shown, structure["axes_line"] = _yaklasma_display(scene, structure, ap)
    trace = {**shown, "mode": "yaklasma", "beats": new_tag, "cografya": geo}
    out = {**scene, "story": story, "plain_story": story, "style_suffix": tail, "prompt": prompt,
           "combo_key": combo, "structure": structure, "trace": trace}
    if scene.get("axes_json"):
        out["axes_json"] = _yaklasma_axes(scene["axes_json"], new_tag, geo)
    return out


def yaklasma_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin Yaklaşma kalıbıyla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    ap = structure["approach"]
    env, out = ap["env"], []
    if ap.get("geo") not in _YK["geos"]:
        return [f"coğrafya G1-G5 değil ({ap.get('geo')})"]
    if ap["final"] not in _YK["finals"]:
        return [f"final Y1-Y4 değil ({ap['final']})"]
    if ap["mid"] not in _YK["mids"]:
        return [f"orta O1-O5 değil ({ap['mid']})"]
    if (ap["mid"], ap["final"]) in _YK["banned_pairs"]:
        return [f"yasak çift ({ap['mid']}+{ap['final']})"]
    try:
        story = yaklasma_story(env, ap["geo"], ap["people"], ap["mid"], ap["vehicle"], ap["final"])
        prompt = yaklasma_prompt(env, ap["geo"], ap["people"], ap["mid"], ap["vehicle"], ap["final"], ap["follow"])
    except es.StructureError as e:
        return [str(e)]
    if info.get("style_suffix") != yaklasma_tail(env, ap["follow"]):
        out.append("stil eki Yaklaşma kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye Yaklaşma kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt Yaklaşma kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    for added in ADDED_LINES[FIRE_TORNADO]:
        if added in text:
            out.append(f"bu modda olmayan cümle var: {added}")
    for slot in ("slice_2", "slice_3"):
        for bid in es.EVENT_BEATS[ap["event"]][slot]:
            if es.beat_text(ap["event"], slot, bid, ap["vehicle"]) in text:
                out.append(f"havuz maddesi ({bid}) var")
    if len(text.split()) > YAKLASMA_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {YAKLASMA_MAX_WORDS})")
    if len(text) > YAKLASMA_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {YAKLASMA_MAX_CHARS})")
    return out


# ── Onay görüntüsü (12 Kas 2026 (5), Bahadır): Hit kalıbı modlarında "1. Seçim", "3. Hikâye" ve "Eksenler" satırı Kie'ye
# giden GERÇEK prompt'un parçalarını ve gerçek kamerasını gösterir (normal yolun açılışı / kamera modu gösterilmez).
# Sadece görüntü: trace ve axes_line Kie prompt'una girmez (prompt metni aynı, snapshot diff 0).
def mode_display(scene: dict, structure: dict, *, mode: str, camera: str, opening: str, mid: tuple[str, str],
                 final: tuple[str, str], plain: str, axes: dict, repeat: str, vehicle: str | None = None,
                 labels: tuple[str, str, str] | None = None, spot: str | None = None,
                 weather: str = "-") -> tuple[dict, str]:
    """(trace, axes_line): mid/final = (kod, metin)."""
    trace = {**(scene.get("trace") or {}), "mode_label": mode, "mode_camera": camera, "key_visual": opening,
             "beats": f"{mid[0]}+{final[0]}", "beat_2_text": mid[1], "beat_3_text": final[1], "vehicle": vehicle,
             "story": plain, "story_words": len(plain.split()), "story_source_kind": "code",
             "story_source": f"Hikâye: kod (birebir) · {mode}", "weather": weather, "repeat_note": repeat,
             "attempts": []}
    if labels:
        trace["display_labels"] = labels
    if spot:
        trace["spot"] = spot
    line = (f"Eksenler ({mode}): " + " · ".join(f"{k}={v if v not in (None, '') else '-'}" for k, v in axes.items())
            + f"\nTekrar önleme: {repeat}")
    return trace, line


def _hit_display(scene: dict, structure: dict, hit: dict) -> tuple[dict, str]:
    spec, s = structure["spec"], hit["slices"]
    plain = " ".join([spec["key_visual"], s["slice_1_rest"], s["slice_2"], s["slice_3"]])
    camera = "sabit (hit kalıbı: the camera stays fixed; rooftop terrace above a wooded residential area)"
    axes = {"ortam": hit["env"], "araç": spec.get("vehicle"), "kişi": spec.get("people"), "orta": spec["beat_2"],
            "final": spec["beat_3"], "kamera modu": "sabit (hit kalıbı)"}
    return mode_display(scene, structure, mode=MODE_LABEL, camera=camera, opening=spec["key_visual"],
                        mid=(spec["beat_2"], s["slice_2"]), final=(spec["beat_3"], s["slice_3"]), plain=plain,
                        axes=axes, vehicle=spec.get("vehicle"),
                        spot="Rooftop terrace above a wooded residential area (hit kalıbı)",
                        repeat=f"olay çifti normal LRU (hit çifti {'+'.join(sorted(HIT_BANNED_PAIRS[FIRE_TORNADO])[0])} "
                               "hiç gelmez)")


def _yaklasma_display(scene: dict, structure: dict, ap: dict) -> tuple[dict, str]:
    env, geo = ap["env"], ap["geo"]
    mid_text = yaklasma_mid(env, ap["mid"], ap["vehicle"])
    opening = yaklasma_opening(env, geo)
    plain = " ".join([opening, yaklasma_people(env, ap["people"]), _YK["action"], mid_text, _YK["finals"][ap["final"]]])
    cam = "takip" if ap["follow"] else "sabit"
    axes = {"coğrafya": f"{geo} {_YK['geos'][geo]['name']}", "ortam": env, "araç": ap["vehicle"],
            "kişi": ap["people"], "orta": ap["mid"], "final": ap["final"], "kamera modu": cam}
    return mode_display(scene, structure, mode=APPROACH_MODE_LABEL,
                        camera=f"{cam} ({yaklasma_camera_text(ap['follow'])}); rooftop terrace, {_YK['long_street'][env]}",
                        opening=opening, mid=(ap["mid"], mid_text), final=(ap["final"], _YK["finals"][ap["final"]]),
                        plain=plain, axes=axes, vehicle=ap["vehicle"],
                        spot=f"Rooftop terrace looking down {_YK['long_street'][env]} (Yaklaşma kalıbı)",
                        repeat=f"coğrafya son {YAKLASMA_GEO_BLOCK} elendi (G1 tohum) · orta O1-O5 LRU · final Y1-Y4 "
                               "LRU (O1+Y1, O4+Y1 yasak)")


# ── ⭐ Hit kalıbı · 24 Eylül (12 Kas 2026 (5), Bahadır): dev dalga ───────────────────────────────────────────────────
# 24 Eyl hit'i (1,4M): sahil binasının yüksek balkonu, korkuluk görünür, gri kapalı gün; dalga karşıdaki dükkânların
# arkasından yükselip caddeye çöker, arabalar oyuncak gibi sürüklenir, sel kameraya doğru gelir. Hikâye tamamen koddan,
# GPT yok. Zaman etiketi (0-4s / 4-9s / 9-15s) YOK (hit prompt'ta da yoktu): bu mod kendi son denetimini kullanır,
# yapılandırılmış hattın etiket denetimi bu moda uygulanmaz. Araç sürükleme yasağı SADECE bu modda kalkar (çekirdek
# aksiyon ve F1/F2/F3); dev dalganın normal yolu ve diğer olaylar aynen. Seçim: normal hattın sahnesi (görünüm, combo
# kaydı) kurulur, metni burada değiştirilir; kayıt A*+F* olarak yazılır.
DALGA24_MODE_LABEL = "⭐ Hit kalıbı · 24 Eylül"
DALGA24_EVENTS = (es.TIDAL,)
# Kamera: True = yerinde durur, suyu izlemek için hafifçe döner; False = sabit (varsayılan True)
DALGA24_KAMERA_TAKIP = True
DALGA24_MAX_WORDS = 230
DALGA24_MAX_CHARS = 1400
DALGA24_GEO_BLOCK = 3
DALGA24_GEO_SEED = ("D1",)        # 24 Eyl hit'i D1 sayılır: ilk üretimde D1 gelmez
DALGA24_OPENING_BLOCK = 2
DALGA24_OPENING_SEED = ("A2",)    # ilk üretimde A1 gelsin
DALGA24_FINAL_BLOCK = 2
DALGA_24EYLUL = {
    "geos": {
        "D1": {"name": "İngiltere", "place": "a grey British seaside town",
               "shops": "the row of seafront shops and cafés with awnings"},
        "D2": {"name": "Portekiz", "place": "a Portuguese seaside town", "shops": "the row of tiled shopfronts and cafés"},
        "D3": {"name": "Japonya", "place": "a Japanese coastal town",
               "shops": "the row of small shops with low tiled roofs"},
        "D4": {"name": "Şili", "place": "a Chilean port town", "shops": "the row of colorful painted shopfronts"},
        "D5": {"name": "İtalya", "place": "an Italian seaside town", "shops": "the row of pastel shopfronts with balconies"},
        "D6": {"name": "Endonezya", "place": "an Indonesian coastal town",
               "shops": "the row of small shophouses with tin roofs"},
    },
    "openings": {
        "A1": {"desc": "binaların arkasından",
               "text": "A colossal tidal wave rises behind {shops} across the street in {place} and crashes over their "
                       "roofs into the street."},
        "A2": {"desc": "caddenin başından",
               "text": "A colossal tidal wave surges in from the sea at the far end of the street in {place} and rushes "
                       "down it toward the camera, between {shops} on both sides."},
    },
    "people": "People watch from the rooftops across the street while others run along the street below.",
    "core": "The wave sweeps parked cars into the storefronts; vehicles smash like toys against the windows as the "
            "surging muddy water pushes half-submerged debris down the whole street toward the camera.",
    "finals": {
        "F1": "Right below the balcony, the flood slams the cars against the building and tears away its ground-floor "
              "shopfronts.",
        "F2": "Right below the balcony, a city bus is swept off the road and carried along by the flood, crashing into "
              "the cars piled against the building.",
        "F3": "Right below the balcony, the surge rips a café terrace and its awning off the building and drags them "
              "down the street with the cars.",
        "F4": "As the whole street turns into a raging river below the balcony, a second, even bigger wave rises on the "
              "horizon.",
    },
    "camera": {True: "the camera stays in place and turns slightly to follow the water", False: "the camera stays fixed"},
    "tail": ("Handheld phone footage filmed from a high balcony of a seafront building looking along the street, the "
             "balcony railing visible in the foreground; slight hand shake, {camera}; one continuous shot, no zoom, no "
             "cuts, no face close to the camera. Civilians in everyday clothes, never CGI. Raw natural overcast light "
             "under a grey sky, never glossy or cinematic; muddy brown water with real foam and debris. Real time, "
             "never slow motion, people run at full speed. No readable signs, text or flags."),
}
_DZ = DALGA_24EYLUL
_DZ_GEO_MEMORY: list[str] = []


def dalga24_is_active(event: str | None) -> bool:
    return event in DALGA24_EVENTS


def dalga24_camera_text(follow: bool | None = None) -> str:
    return _DZ["camera"][bool(DALGA24_KAMERA_TAKIP if follow is None else follow)]


def dalga24_tail(follow: bool | None = None) -> str:
    return _DZ["tail"].format(camera=dalga24_camera_text(follow))


def dalga24_opening(geo: str, opening: str) -> str:
    g = _DZ["geos"][geo]
    return _DZ["openings"][opening]["text"].format(place=g["place"], shops=g["shops"])


def dalga24_story(geo: str, opening: str, final: str) -> str:
    """Etiketsiz hikâye (zaman etiketi yok): açılış + insan + çekirdek aksiyon + final."""
    return " ".join([dalga24_opening(geo, opening), _DZ["people"], _DZ["core"], _DZ["finals"][final]])


def dalga24_prompt(geo: str, opening: str, final: str, follow: bool | None = None) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(dalga24_story(geo, opening, final), dalga24_tail(follow))


def _block_pick(ids: list[str], seen: list[str], block: int, rng=None) -> str:
    """Son `block` üretimin değeri elenir (aday kalmazsa derinlik 1, sonra 0), kalanlardan rastgele."""
    import random
    for depth in (block, 1, 0):
        blocked = set(seen[-depth:]) if depth else set()
        left = [x for x in ids if x not in blocked]
        if left:
            return (rng or random).choice(left)
    return (rng or random).choice(ids)


def dalga24_tags(history: list[str]) -> list[str]:
    return [t for t in es.beat_history(es.TIDAL, history or []) if re.fullmatch(r"A\d+\+F\d+", t)]


def dalga24_choose_opening(history: list[str], rng=None) -> str:
    seen = list(DALGA24_OPENING_SEED) + [t.split("+")[0] for t in dalga24_tags(history)]
    return _block_pick(list(_DZ["openings"]), seen, DALGA24_OPENING_BLOCK, rng)


def dalga24_choose_final(history: list[str], rng=None) -> str:
    return _block_pick(list(_DZ["finals"]), [t.split("+")[1] for t in dalga24_tags(history)], DALGA24_FINAL_BLOCK, rng)


def dalga24_geo_history(records: list | None) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun coğrafyaları; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == es.TIDAL and axes.get("mod") == "dalga24"
                and axes.get("cografya") in _DZ["geos"]):
            out.append(axes["cografya"])
    return out


def dalga24_choose_geo(used: list[str] | None = None, rng=None) -> str:
    seen = list(DALGA24_GEO_SEED) + list(_DZ_GEO_MEMORY if used is None else used)
    return _block_pick(list(_DZ["geos"]), seen, DALGA24_GEO_BLOCK, rng)


def dalga24_lines(dz: dict) -> str:
    text = dz["prompt"]
    return "\n".join([
        f"Mod: {DALGA24_MODE_LABEL}",
        f"Coğrafya: {dz['geo']} {_DZ['geos'][dz['geo']]['name']}",
        f"Açılış: {dz['opening']} ({_DZ['openings'][dz['opening']]['desc']})",
        f"Final: {dz['final']} «{_DZ['finals'][dz['final']]}»",
        "Kamera: " + ("takip (yerinde durur, suyu izlemek için hafifçe döner)" if dz["follow"] else "sabit"),
        f"Kelime: {len(text.split())} (en fazla {DALGA24_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {DALGA24_MAX_CHARS})",
        "Zaman etiketi: yok (24 Eyl hit prompt'unda da yoktu)",
    ])


def _dalga24_axes(js, tag: str, geo: str):
    import json
    try:
        data = json.loads(js)
    except (TypeError, ValueError):
        return js
    if isinstance(data.get("axes"), dict):
        data["axes"]["beats"] = tag
        data["axes"]["mod"] = "dalga24"
        data["axes"]["cografya"] = geo
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def dalga24_apply(scene: dict, history: list[str] | None = None, rng=None, follow: bool | None = None,
                  geo_used: list[str] | None = None, surum: str | None = None, records: list | None = None) -> dict:
    """Normal hattın kurduğu dev dalga sahnesinden (görünüm ve kayıt aynı) 24 Eylül kalıbı prompt'unu kurar. Coğrafya
    D1-D6 (son 3 elenir, D1 tohum), açılış A1/A2 (son 2 elenir, A2 tohum: ilk üretim A1), final F1-F4 (son 2 elenir).
    structure["dalga24"] Kie öncesi son denetimin (submit_issues) ve yeniden yazımın kaynağıdır.
    1 Ara 2026: surum (None = DALGA24_SURUM) "v2" ise çeşitlilik sürümü (dalga24_v2_apply); "v1" bu fonksiyonun gövdesi."""
    if dalga24_surum(surum) == "v2":
        return dalga24_v2_apply(scene, history, rng, records)
    event = scene["event"]
    st = scene.get("structure") or {}
    spec = st.get("spec")
    if not dalga24_is_active(event) or not spec:
        raise es.StructureError(f"{DALGA24_MODE_LABEL} kurulamadı: {event}")
    follow = bool(DALGA24_KAMERA_TAKIP if follow is None else follow)
    geo = dalga24_choose_geo(geo_used, rng)
    opening = dalga24_choose_opening(history or [], rng)
    final = dalga24_choose_final(history or [], rng)
    old_tag, new_tag = es.beat_tag(spec["beat_2"], spec["beat_3"]), es.beat_tag(opening, final)
    with es._BEAT_LOCK:   # seçim anı hafızası: atılan T*+W* yerine bu üretimin gerçek çifti
        mem = es._BEAT_MEMORY.get(event, [])
        if mem and mem[-1] == old_tag:
            mem[-1] = new_tag
    _DZ_GEO_MEMORY.append(geo)
    del _DZ_GEO_MEMORY[:-12]
    story = dalga24_story(geo, opening, final)
    tail = dalga24_tail(follow)
    prompt = dalga24_prompt(geo, opening, final, follow)
    dz = {"event": event, "geo": geo, "opening": opening, "final": final, "follow": follow, "story": story,
          "suffix": tail, "prompt": prompt}
    dz["lines"] = dalga24_lines(dz)
    problems = dalga24_issues({**st, "dalga24": dz}, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{DALGA24_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = scene.get("combo_key", "")
    if f"#{old_tag}|" in combo:
        combo = combo.replace(f"#{old_tag}|", f"#{new_tag}|")
    name = _DZ["geos"][geo]["name"]
    cap_info = {**(st.get("caption_info") or {}), "opening": dalga24_opening(geo, opening),
                "beat_2": _DZ["core"][:-1], "beat_3": _DZ["finals"][final][:-1]}
    cam = "takip" if follow else "sabit"
    structure = {**st, "dalga24": dz, "caption_info": cap_info,
                 "environment": f"Coğrafya: {geo} {name} · kamera = {DALGA24_MODE_LABEL} (high balcony, {cam})",
                 "story_source": f"Hikâye: kod (birebir) · {DALGA24_MODE_LABEL}"}
    if st.get("axes_json"):
        structure["axes_json"] = _dalga24_axes(st["axes_json"], new_tag, geo)
    trace, axes_line = mode_display(
        scene, structure, mode=DALGA24_MODE_LABEL,
        camera=f"{cam} ({dalga24_camera_text(follow)}); high balcony, railing in foreground",
        opening=dalga24_opening(geo, opening), mid=("çekirdek", _DZ["core"]), final=(final, _DZ["finals"][final]),
        plain=story, labels=("Açılış", "Çekirdek aksiyon", "Final"),
        spot="High balcony of a seafront building (24 Eylül kalıbı)", weather="overcast, grey sky (stil eki)",
        axes={"coğrafya": f"{geo} {name}", "açılış": f"{opening} ({_DZ['openings'][opening]['desc']})",
              "final": final, "kamera modu": cam},
        repeat=f"coğrafya son {DALGA24_GEO_BLOCK} elendi (D1 tohum) · açılış son {DALGA24_OPENING_BLOCK} (A2 tohum) · "
               f"final son {DALGA24_FINAL_BLOCK}")
    # görünüm (normal hattın bölgesi) ve kişi aralığı prompt'ta yok: gösterilmez; kayıt etiketi beats_tag'de
    trace = {**trace, "mode": "dalga24", "beats_tag": new_tag, "cografya": geo, "view": None, "view_source": None,
             "count_range": ["-", "-"], "vehicle": "adı yok (parked cars, city bus)"}
    structure["axes_line"] = axes_line
    out = {**scene, "story": story, "plain_story": story, "style_suffix": tail, "prompt": prompt,
           "combo_key": combo, "structure": structure, "trace": trace}
    if scene.get("axes_json"):
        out["axes_json"] = _dalga24_axes(scene["axes_json"], new_tag, geo)
    return out


def dalga24_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin 24 Eylül kalıbıyla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    dz = structure["dalga24"]
    if dz.get("surum") == "v2":   # 1 Ara 2026: çeşitlilik sürümü
        out = dalga24_v2_issues(dz, info)
        text = info.get("prompt", "")
        for bad in ("0-4s", "4-9s", "9-15s", "Full action", "Until the last frame"):
            if bad in text:
                out.append(f"bu modda olmayan ifade var: {bad}")
        if len(text.split()) > DALGA24_MAX_WORDS:
            out.append(f"prompt {len(text.split())} kelime (en fazla {DALGA24_MAX_WORDS})")
        if len(text) > DALGA24_MAX_CHARS:
            out.append(f"prompt {len(text)} karakter (en fazla {DALGA24_MAX_CHARS})")
        return out
    if dz.get("geo") not in _DZ["geos"]:
        return [f"coğrafya D1-D6 değil ({dz.get('geo')})"]
    if dz.get("opening") not in _DZ["openings"]:
        return [f"açılış A1/A2 değil ({dz.get('opening')})"]
    if dz.get("final") not in _DZ["finals"]:
        return [f"final F1-F4 değil ({dz.get('final')})"]
    out = []
    story = dalga24_story(dz["geo"], dz["opening"], dz["final"])
    prompt = dalga24_prompt(dz["geo"], dz["opening"], dz["final"], dz["follow"])
    if info.get("style_suffix") != dalga24_tail(dz["follow"]):
        out.append("stil eki 24 Eylül kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye 24 Eylül kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt 24 Eylül kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    for bad in ("0-4s", "4-9s", "9-15s", "Full action", "Until the last frame"):
        if bad in text:
            out.append(f"bu modda olmayan ifade var: {bad}")
    if len(text.split()) > DALGA24_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {DALGA24_MAX_WORDS})")
    if len(text) > DALGA24_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {DALGA24_MAX_CHARS})")
    return out


# ── ⭐ Hit kalıbı · Yaklaşma (kül bulutu) (12 Kas 2026 (6), Bahadır) ───────────────────────────────────────────────────
# Kül bulutu hit'i (13 Eki 11:23, P2+Q1): yamaç terası, köy caddesi, volkan kadrajda, bulut yamaçtan caddeye inip
# kameraya doğru gelir. Ateş hortumu Yaklaşma ve dev dalga 24 Eylül yapısıyla birleşik. GPT yok, hikâye tamamen koddan.
# Zaman etiketleri VAR (hit'te de vardı). Kül bulutunun normal yolu ve yukarıdaki kayıtlı hit prompt'u değişmez.
# Araç savurma yasağı SADECE bu modda K2 için kalkar. Kül bulutunun normal hattında araç yok: araç bu modun kendi
# havuzundan (son 2 elenir); kişi sayısı da bu modda 3 ya da 4 (normal hattın 3-6 aralığı kullanılmaz). Kayıt K*+L*.
KUL_MODE_LABEL = "⭐ Hit kalıbı · Yaklaşma (kül bulutu)"
KUL_BUTTON_LABEL = "⭐ Hit kalıbı · Yaklaşma"
KUL_EVENTS = (es.PYROCLASTIC,)
# Kamera: True = terasta kalır, bulutu izlemek için yavaşça aşağı eğilir; False = terasta sabit (varsayılan True)
KUL_YAKLASMA_KAMERA_TAKIP = True
KUL_MAX_WORDS = 230
KUL_MAX_CHARS = 1400
KUL_GEO_BLOCK = 3
KUL_GEO_SEED = ("V1",)          # ilk üretimde V1 gelmez
KUL_VEHICLE_BLOCK = 2
KUL_MID_BLOCK = 1      # 13 Kas (2): 3 aktif seçenek, son 1 elenir
KUL_FINAL_BLOCK = 1
YAKLASMA_KUL_BULUTU = {
    "geos": {
        "V1": {"name": "İtalya", "volcano": "A broad grey volcano",
               "place": "a village of stone houses with terracotta roofs"},
        "V2": {"name": "Endonezya", "volcano": "A steep green volcano",
               "place": "a village of tin-roofed houses among palm trees"},
        "V3": {"name": "Japonya", "volcano": "A snow-capped cone volcano", "place": "a town of tiled-roof Japanese houses"},
        "V4": {"name": "Şili", "volcano": "A snow-capped Andean volcano", "place": "a town of colorful wooden houses"},
        "V5": {"name": "Guatemala", "volcano": "A tall cone volcano", "place": "a town of pastel colonial houses"},
        "V6": {"name": "Filipinler", "volcano": "A perfectly cone-shaped volcano",
               "place": "a town of concrete houses with tin roofs"},
    },
    # 13 Kas 2026: güçlü patlama açılışı (eski metin KUL_OPENING_V1, pasif)
    "opening": "{volcano} rises above the far end of the street in {place} and erupts violently, a massive explosion "
               "column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling "
               "toward the camera.",
    "people": {3: "Three people run up the street below, away from the cloud.",
               4: "Four people run up the street below, away from the cloud."},
    "action": "Ash rains down from the very first frame.",
    "vehicles": ("parked car", "pickup truck", "small bus"),
    "mids": {
        "K1": "Halfway down the street, the cloud snaps a row of street trees and power poles and they crash across the "
              "road.",
        "K2": "Halfway down the street, the cloud swallows a {vehicle} and hurls it, in one piece, against a house wall.",
        "K5": "Halfway down the street, the blast of the cloud slams a {vehicle} sideways into a shopfront, glass "
              "exploding around it.",
    },
    "finals": {
        "L1": "Right below the terrace, the cloud engulfs the nearest house and its front wall collapses, debris "
              "swirling in the ash.",
        "L2": "Right below the terrace, the cloud tears the roof off the nearest house and sweeps it away in pieces.",
        "L4": "Right below the terrace, the grey cloud surges over the nearest houses and swallows the street, darkness "
              "racing up toward the camera.",
    },
    "vehicle_mids": ("K2", "K5"),
    "vehicle_throw_mid": "K2",
    "camera": {True: "the camera stays on the terrace and tilts down slowly to follow the cloud, never descending",
               False: "the camera stays fixed on the terrace, never descending"},
    "tail": ("Handheld footage shot from a terrace above the town, high vantage looking down the street, the whole "
             "erupting volcano visible in the upper part of the frame, a corner of the terrace "
             "railing in the foreground; slight hand shake, {camera}; one continuous shot, no zoom, no cuts, no face "
             "close to the camera. Civilians in everyday clothes, never CGI. A dense, boiling grey pyroclastic cloud "
             "growing larger as it approaches, never a thin smoke plume. Raw natural light under an "
             "ash-grey sky lit orange by the eruption. Real time, never slow motion, people run at full speed. No "
             "readable signs, text or flags."),
}
_KB = YAKLASMA_KUL_BULUTU
# 13 Kas 2026 öncesi metinler (82a8942), pasif; kullanılmaz.
KUL_OPENING_V1 = ("{volcano} rises above the far end of the street in {place} and erupts, sending a towering pyroclastic "
                  "cloud racing down its flank into the street and rolling toward the camera.")
KUL_TAIL_V1 = ("Handheld footage shot from a terrace above the town, high vantage looking down the street toward the "
               "erupting volcano, the whole volcano visible in the upper part of the frame, a corner of the terrace "
               "railing in the foreground; slight hand shake, {camera}; one continuous shot, no zoom, no cuts, no face "
               "close to the camera. Civilians in everyday clothes, never CGI. A dense, boiling grey pyroclastic cloud "
               "growing larger in the frame as it approaches, never a thin smoke plume. Raw natural light under an "
               "ash-grey sky lit orange by the eruption. Real time, never slow motion, people run at full speed. No "
               "readable signs, text or flags.")
# 13 Kas 2026 (2): zayıf seçenekler pasif (bu modda seçilmez, kullanılmaz)
KUL_PASIF = {
    "mids": {
        "K3": "Halfway down the street, the blast of the cloud shatters every window and tears the shutters off the "
              "houses.",
        "K4": "Halfway down the street, the cloud rolls over a {vehicle} trying to reverse away and buries it in grey "
              "ash.",
    },
    "finals": {
        "L3": "Right below the terrace, the cloud rips apart the garden wall and fence, hurling debris up toward the "
              "camera.",
    },
}
KUL_V5_VOLCANO_V1 = "A towering cone volcano"
KUL_K3_V1 = ("Halfway down the street, the blast of the cloud shatters every window along the street and tears the "
             "shutters off the houses.")
K2_WARNING = "⚠️ Araç savurma ortası (K2): videoda aracın tek parça kalıp kalmadığını kontrol et."
_KUL_GEO_MEMORY: list[str] = []
_KUL_VEHICLE_MEMORY: list[str] = []


def kul_is_active(event: str | None) -> bool:
    return event in KUL_EVENTS


def kul_camera_text(follow: bool | None = None) -> str:
    return _KB["camera"][bool(KUL_YAKLASMA_KAMERA_TAKIP if follow is None else follow)]


def kul_tail(follow: bool | None = None) -> str:
    return _KB["tail"].format(camera=kul_camera_text(follow))


def kul_opening(geo: str) -> str:
    g = _KB["geos"][geo]
    return _KB["opening"].format(volcano=g["volcano"], place=g["place"])


def kul_people(n: int) -> str:
    if n not in _KB["people"]:
        raise es.StructureError(f"{KUL_MODE_LABEL}: kişi sayısı 3 ya da 4 olmalı ({n})")
    return _KB["people"][n]


def kul_mid(mid: str, vehicle: str | None) -> str:
    if mid not in _KB["mids"]:
        raise es.StructureError(f"{KUL_MODE_LABEL}: {mid} bu modda yok (orta K1, K2, K5)")
    if mid in _KB["vehicle_mids"] and vehicle not in _KB["vehicles"]:
        raise es.StructureError(f"{KUL_MODE_LABEL}: {mid} için araç yok ({vehicle})")
    return _KB["mids"][mid].format(vehicle=vehicle or "")


def kul_story(geo: str, people: int, mid: str, vehicle: str | None, final: str) -> str:
    a, b, c = es.SLICE_LABELS
    return (f"{a}: {kul_opening(geo)} {kul_people(people)} {_KB['action']} {b}: {kul_mid(mid, vehicle)} "
            f"{c}: {_KB['finals'][final]}")


def kul_prompt(geo: str, people: int, mid: str, vehicle: str | None, final: str, follow: bool | None = None) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(kul_story(geo, people, mid, vehicle, final), kul_tail(follow))


def kul_tags(history: list[str]) -> list[str]:
    return [t for t in es.beat_history(es.PYROCLASTIC, history or []) if re.fullmatch(r"K\d+\+L\d+", t)]


def kul_choose_mid(history: list[str], rng=None) -> str:
    return _block_pick(list(_KB["mids"]), [t.split("+")[0] for t in kul_tags(history)], KUL_MID_BLOCK, rng)


def kul_choose_final(history: list[str], rng=None) -> str:
    return _block_pick(list(_KB["finals"]), [t.split("+")[1] for t in kul_tags(history)], KUL_FINAL_BLOCK, rng)


def kul_axes_history(records: list | None, key: str) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == es.PYROCLASTIC and axes.get("mod") == "kul_yaklasma"
                and axes.get(key)):
            out.append(axes[key])
    return out


def kul_choose_geo(used: list[str] | None = None, rng=None) -> str:
    seen = list(KUL_GEO_SEED) + list(_KUL_GEO_MEMORY if used is None else used)
    return _block_pick(list(_KB["geos"]), seen, KUL_GEO_BLOCK, rng)


def kul_choose_vehicle(used: list[str] | None = None, rng=None) -> str:
    return _block_pick(list(_KB["vehicles"]), list(_KUL_VEHICLE_MEMORY if used is None else used),
                       KUL_VEHICLE_BLOCK, rng)


def kul_lines(kb: dict) -> str:
    text = kb["prompt"]
    lines = [
        f"Mod: {KUL_MODE_LABEL}",
        f"Coğrafya: {kb['geo']} {_KB['geos'][kb['geo']]['name']}",
        f"Araç: {kb['vehicle']}" + ("" if kb["mid"] in _KB["vehicle_mids"] else " (bu ortada araç yok)"),
        f"Orta (4-9s): {kb['mid']} «{kul_mid(kb['mid'], kb['vehicle'])}»",
        f"Final (9-15s): {kb['final']} «{_KB['finals'][kb['final']]}»",
        "Kamera: " + ("takip (terasta kalır, bulutu izlemek için yavaşça aşağı eğilir)" if kb["follow"]
                      else "sabit (terasta)"),
        f"Kelime: {len(text.split())} (en fazla {KUL_MAX_WORDS}) · karakter: {len(text)} (en fazla {KUL_MAX_CHARS})",
    ]
    if kb["mid"] == _KB["vehicle_throw_mid"]:
        lines.append(K2_WARNING)
    return "\n".join(lines)


def _kul_axes(js, tag: str, geo: str, vehicle: str, people: int):
    import json
    try:
        data = json.loads(js)
    except (TypeError, ValueError):
        return js
    if isinstance(data.get("axes"), dict):
        data["axes"].update({"beats": tag, "mod": "kul_yaklasma", "cografya": geo, "arac": vehicle,
                             "vehicle": vehicle, "people": people})
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def kul_apply(scene: dict, history: list[str] | None = None, rng=None, follow: bool | None = None,
              geo_used: list[str] | None = None, vehicle_used: list[str] | None = None) -> dict:
    """Normal hattın kurduğu kül bulutu sahnesinden (kayıt aynı) Yaklaşma (kül bulutu) prompt'unu kurar. Coğrafya V1-V6
    (son 3 elenir, V1 tohum), araç (son 2), orta K1/K2/K5 (son 1), final L1/L2/L4 (son 1), kişi 3/4.
    K3, K4, L3 pasif (KUL_PASIF).
    structure["kul_yaklasma"] Kie öncesi son denetimin (submit_issues) ve yeniden yazımın kaynağıdır."""
    import random
    event = scene["event"]
    st = scene.get("structure") or {}
    spec = st.get("spec")
    if not kul_is_active(event) or not spec:
        raise es.StructureError(f"{KUL_MODE_LABEL} kurulamadı: {event}")
    follow = bool(KUL_YAKLASMA_KAMERA_TAKIP if follow is None else follow)
    r = rng or random
    geo = kul_choose_geo(geo_used, r)
    vehicle = kul_choose_vehicle(vehicle_used, r)
    people = r.choice((3, 4))
    mid = kul_choose_mid(history or [], r)
    final = kul_choose_final(history or [], r)
    old_tag, new_tag = es.beat_tag(spec["beat_2"], spec["beat_3"]), es.beat_tag(mid, final)
    with es._BEAT_LOCK:   # seçim anı hafızası: atılan P*+Q* yerine bu üretimin gerçek çifti
        mem = es._BEAT_MEMORY.get(event, [])
        if mem and mem[-1] == old_tag:
            mem[-1] = new_tag
    for m, v in ((_KUL_GEO_MEMORY, geo), (_KUL_VEHICLE_MEMORY, vehicle)):
        m.append(v)
        del m[:-12]
    story = kul_story(geo, people, mid, vehicle, final)
    tail = kul_tail(follow)
    prompt = kul_prompt(geo, people, mid, vehicle, final, follow)
    kb = {"event": event, "geo": geo, "people": people, "vehicle": vehicle, "mid": mid, "final": final,
          "follow": follow, "story": story, "suffix": tail, "prompt": prompt}
    kb["lines"] = kul_lines(kb)
    problems = kul_issues({**st, "kul_yaklasma": kb}, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{KUL_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = scene.get("combo_key", "")
    if f"#{old_tag}|" in combo:
        combo = combo.replace(f"#{old_tag}|", f"#{new_tag}|")
    name = _KB["geos"][geo]["name"]
    mid_text = kul_mid(mid, vehicle)
    cap_info = {**(st.get("caption_info") or {}), "opening": kul_opening(geo), "people": people,
                "beat_2": mid_text[:-1], "beat_3": _KB["finals"][final][:-1]}
    cam = "takip" if follow else "sabit"
    structure = {**st, "kul_yaklasma": kb, "caption_info": cap_info,
                 "environment": f"Coğrafya: {geo} {name} · kamera = {KUL_MODE_LABEL} (terrace above the town, {cam})",
                 "story_source": f"Hikâye: kod (birebir) · {KUL_MODE_LABEL}"}
    if st.get("axes_json"):
        structure["axes_json"] = _kul_axes(st["axes_json"], new_tag, geo, vehicle, people)
    plain = " ".join([kul_opening(geo), kul_people(people), _KB["action"], mid_text, _KB["finals"][final]])
    trace, axes_line = mode_display(
        scene, structure, mode=KUL_MODE_LABEL, camera=f"{cam} ({kul_camera_text(follow)}); terrace above the town, "
        "volcano in the upper part of the frame, railing corner in foreground",
        opening=kul_opening(geo), mid=(mid, mid_text), final=(final, _KB["finals"][final]), plain=plain,
        vehicle=vehicle if mid in _KB["vehicle_mids"] else f"{vehicle} (bu ortada araç yok)",
        spot="Terrace above the town, looking down the street toward the volcano (Yaklaşma kalıbı)",
        weather="ash-grey sky lit orange (stil eki)",
        axes={"coğrafya": f"{geo} {name}", "araç": vehicle, "kişi": people, "orta": mid, "final": final,
              "kamera modu": cam},
        repeat=f"coğrafya son {KUL_GEO_BLOCK} elendi (V1 tohum) · araç son {KUL_VEHICLE_BLOCK} · orta son "
               f"{KUL_MID_BLOCK} · final son {KUL_FINAL_BLOCK}")
    # normal hattın ortam etiketi ve görünümü prompt'ta yok: gösterilmez
    trace = {**trace, "mode": "kul_yaklasma", "cografya": geo, "count_range": [3, 4], "view": None,
             "view_source": None, "fire_env_label_short": None}
    structure["axes_line"] = axes_line
    out = {**scene, "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt,
           "combo_key": combo, "structure": structure, "trace": trace}
    if scene.get("axes_json"):
        out["axes_json"] = _kul_axes(scene["axes_json"], new_tag, geo, vehicle, people)
    return out


def kul_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin bu kalıpla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    kb = structure["kul_yaklasma"]
    if kb.get("geo") not in _KB["geos"]:
        return [f"coğrafya V1-V6 değil ({kb.get('geo')})"]
    if kb.get("mid") not in _KB["mids"]:
        return [f"orta K1/K2/K5 değil ({kb.get('mid')})"]
    if kb.get("final") not in _KB["finals"]:
        return [f"final L1/L2/L4 değil ({kb.get('final')})"]
    try:
        story = kul_story(kb["geo"], kb["people"], kb["mid"], kb["vehicle"], kb["final"])
        prompt = kul_prompt(kb["geo"], kb["people"], kb["mid"], kb["vehicle"], kb["final"], kb["follow"])
    except es.StructureError as e:
        return [str(e)]
    out = []
    if info.get("style_suffix") != kul_tail(kb["follow"]):
        out.append("stil eki Yaklaşma (kül bulutu) kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    for bad in ("Full action", "Until the last frame"):
        if bad in text:
            out.append(f"bu modda olmayan ifade var: {bad}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > KUL_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {KUL_MAX_WORDS})")
    if len(text) > KUL_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {KUL_MAX_CHARS})")
    return out


# ── ⭐ Hit kalıbı · Yaklaşma (orman yangını) (13 Kas 2026, Bahadır) ────────────────────────────────────────────────────
# Orman yangını hit'i (9 Eki 21:52, K5+L4): yamaçtaki bir evin balkonundan caddeye ve yanan yamaca bakış, alev duvarı
# ormanlık yamaçtan inip mahalleye çarpar, kamera alevleri takip eder. Kül bulutu Yaklaşma yapısıyla birleşik. GPT yok,
# hikâye tamamen koddan, zaman etiketleri VAR. Orman yangınının normal yolu ve yukarıdaki kayıtlı orman hit prompt'u
# değişmez (eski orman hit butonu gizli kalır, HIT_ACTIVE_EVENTS değişmedi). Kayıt M*+N* (olay bazlı; normal orman
# havuzu K*/L*). Araç bu modun kendi havuzundan (son 2), kişi 3/4. Yasak çift M2+N3 (iki kez ağaç). 13 Kas (2): M4 ve
# N4 pasif (ORMAN_PASIF), orta/final LRU son 1, açılışta yangın ilk karede köyün içinde. "U-turn" bu modda yok (M1 hit
# sahnesi, U dönüşü olmadan). 13 Kas (3): yangın ilk karede caddenin ortasında, ortalar "Just ahead of the flames,",
# yasak çiftler M2+N2, M2+N3, M3+N2 (eski metinler ORMAN_OPENING_V2 / ORMAN_MIDS_V2, pasif).
# 20 Kas 2026 (v4, "ilk 3 saniye olay kuralı", Bahadır): ilk karede karşıdaki ev yerden çatıya alev alır + alev duvarı
# yamaçtan iner; "action" cümlesi hikâyeye girmez; ortalar M2/M3, finaller N1/N3 ("big in frame"); M1 ve N2 pasif
# (ORMAN_PASIF); yasak çift yalnız M2+N3; stil ekine "never a calm moment". Eski metinler ORMAN_*_V3 / ORMAN_*_V1, pasif.
# 20 Kas 2026 (v5, Bahadır): v4 videosunda karşıdaki ev yamaçtaki uzak köye kondu ve alevler asfaltta sıvı gibi aktı.
# Açılışta ev "right across from the balcony, close and big in frame", alev duvarı evin arkasındaki yamaçtan iner;
# stil ekine "never flowing along the road like liquid". Eski metinler ORMAN_OPENING_V4 / ORMAN_TAIL_V2, pasif.
# 20 Kas 2026 (v6, Bahadır): v5 videosunda alev yine asfaltta aktı, pikap alev topundan sonra dağıldı (ortalar ateşi
# caddenin ortasına koyuyordu). Ortalar "Beside the street", araç garaj yolunda; stil eki "never along the asphalt",
# "burning vehicles stay whole". Eski metinler ORMAN_MIDS_V5 / ORMAN_TAIL_V3 / ORMAN_REQUIRED_V5, pasif.
# 20 Kas 2026 (v7, Bahadır): v6 videosunda açılıştaki ev mantar biçimli ateş topuyla patladı, alevler yer yer saydamdı,
# N3 finali zayıf kaldı. Açılışta ev "is engulfed in flames" (patlama yok), stil eki "no explosions", "solid flames ...
# never see-through"; final yalnız N1 (N3 pasif, ORMAN_PASIF), final LRU'su atlanır, ortalar yalnız orta geçmişine göre.
# Eski metinler ORMAN_OPENING_V5 / ORMAN_TAIL_V4 / ORMAN_FINALS_V6 / ORMAN_REQUIRED_V6 / ORMAN_BANNED_V6 (v6 yasak ifade listesi), pasif.
ORMAN_MODE_LABEL = "⭐ Hit kalıbı · Yaklaşma (orman yangını)"
ORMAN_BUTTON_LABEL = "⭐ Hit kalıbı · Yaklaşma"
ORMAN_EVENTS = (es.WILDFIRE,)
# Kamera: True = alev duvarını takip eder (pan); False = sabit (varsayılan True)
ORMAN_YAKLASMA_KAMERA_TAKIP = True
ORMAN_MAX_WORDS = 230
ORMAN_MAX_CHARS = 1400
ORMAN_GEO_BLOCK = 3
ORMAN_GEO_SEED = ("R1",)          # ilk üretimde R1 gelmez
ORMAN_VEHICLE_BLOCK = 2
ORMAN_MID_BLOCK = 1      # 13 Kas (2): 3 aktif seçenek, son 1 elenir
ORMAN_FINAL_BLOCK = 1
ORMAN_BANNED_PAIRS = (("M2", "N3"),)   # 20 Kas v4: iki kez ağaç olmasın (N2 pasif)
ORMAN_BANNED_PAIRS_V3 = (("M2", "N3"), ("M2", "N2"), ("M3", "N2"))   # 13 Kas (3), pasif
ORMAN_VERSION_LABEL = "Sürüm: v7 (patlama yok, katı alev, final N1)"
ORMAN_VERSION_LABEL_V6 = "Sürüm: v6 (ateş yolda yok, araç garaj yolunda)"   # pasif
ORMAN_VERSION_LABEL_V5 = "Sürüm: v5 (yakın ev, akan ateş yok)"   # pasif
ORMAN_VERSION_LABEL_V4 = "Sürüm: v4 (ilk 3 saniye olay)"   # pasif
# Kie öncesi denetim: zorunlu ifadeler (yoksa gönderme) ve bu modda olmayan ifadeler (varsa gönderme)
ORMAN_REQUIRED = ("From the very first frame", "big in frame", "right across from the balcony", "engulfed in flames",
                  "Beside the street", "never along the asphalt", "no explosions", "never see-through",
                  "Never a calm moment")   # 20 Kas v7
ORMAN_REQUIRED_V6 = ("From the very first frame", "big in frame", "right across from the balcony", "Beside the street",
                     "never along the asphalt", "Never a calm moment")   # pasif
ORMAN_REQUIRED_V5 = ("From the very first frame", "big in frame", "never a calm moment",
                     "right across from the balcony", "never flowing along the road like liquid")   # pasif
ORMAN_REQUIRED_V4 = ("From the very first frame", "big in frame", "never a calm moment")   # pasif
ORMAN_FORBIDDEN = ("Full action", "Until the last frame", "U-turn", "speeds away", "wooden deck",
                   "halfway down the street", "Burning embers", "In the middle of the street",
                   "disappears into the fire", "windows blowing out", "bursts into flames",
                   "topples onto the nearest house")   # 20 Kas v7: +3
ORMAN_BANNED_V6 = ("Full action", "Until the last frame", "U-turn", "speeds away", "wooden deck",
                   "halfway down the street", "Burning embers", "In the middle of the street",
                   "disappears into the fire")   # pasif (v6 yasak ifade listesi)
YAKLASMA_ORMAN = {
    "geos": {
        "R1": {"name": "Kaliforniya", "forest": "pine-covered",
               "place": "a hillside neighborhood of wooden suburban houses"},
        "R2": {"name": "Avustralya", "forest": "eucalyptus-covered",
               "place": "a hillside neighborhood of tin-roofed weatherboard houses"},
        "R3": {"name": "Yunanistan", "forest": "pine-covered",
               "place": "a hillside village of whitewashed terracotta-roofed houses"},
        "R4": {"name": "Kanada", "forest": "spruce-covered", "place": "a hillside town of dark-roofed timber houses"},
        "R5": {"name": "Portekiz", "forest": "eucalyptus-covered",
               "place": "a hillside village of tile-roofed stone houses"},
        "R6": {"name": "Şili", "forest": "pine-covered", "place": "a hillside town of colorful wooden houses"},
    },
    # 20 Kas 2026 (v7): ev patlamaz, yerden çatıya alevler içinde (eski metinler ORMAN_OPENING_V1-V5, pasif)
    "opening": "From the very first frame {place} is burning: the house right across from the balcony, close and big in "
               "frame, is engulfed in flames from ground to roof as a towering wall of flames races down the {forest} "
               "slope behind it.",
    "people": {3: "Three people run up the street below, away from the flames.",
               4: "Four people run up the street below, away from the flames."},
    # 20 Kas v4: hikâyeye girmez (ORMAN_ACTION_V1 olarak da saklı)
    "action": "Burning embers and thick smoke blow across the street from the very first frame.",
    "vehicles": ("white van", "pickup truck", "SUV"),
    # 20 Kas 2026 (v6): ateş caddede değil, araç garaj yolunda (eski ortalar ORMAN_MIDS_V5, pasif)
    "mids": {
        "M2": "Beside the street, big in frame, a burning tree crashes down onto a {vehicle} parked in a driveway, "
              "crushing its roof in a burst of sparks.",
        "M3": "Beside the street, big in frame, flames from a burning house pour over the {vehicle} in its driveway, "
              "its windows bursting as it catches fire.",
    },
    # 20 Kas 2026 (v7): final yalnız N1 (v6 finalleri ORMAN_FINALS_V6, N3 pasif)
    "finals": {
        "N1": "Right below the balcony, big in frame, the flames reach the nearest house and its roof caves in, a "
              "fountain of sparks bursting up toward the camera.",
    },
    "vehicle_mids": ("M2", "M3"),
    "camera": {True: "the camera pans to follow the wall of flames as it approaches", False: "the camera stays fixed"},
    # 20 Kas 2026 (v7): patlama yok, katı alev (eski stil ekleri ORMAN_TAIL_V1-V4, pasif)
    "tail": ("Handheld footage shot from the balcony of a hillside house overlooking the street and the burning slope, "
             "high vantage, normal lens, a corner of the balcony railing in the foreground; slight hand shake, "
             "{camera}; no zoom, no cuts. Fire spreads only through trees, yards and houses, never along the asphalt; "
             "burning vehicles stay whole; no explosions. Never a calm moment. Civilians in everyday clothes, never "
             "CGI. Realistic wildfire: towering, roaring, solid flames and thick smoke, never see-through, never thin "
             "lines or strips of fire. Raw natural light under an orange smoky sky. Real time, never slow motion, "
             "people run at full speed."),
}
_OR = YAKLASMA_ORMAN
# 20 Kas 2026 (v7) öncesi açılış, stil eki ve finaller (1f044c9, v6), pasif; kullanılmaz.
ORMAN_OPENING_V5 = ("From the very first frame {place} is burning: the house right across from the balcony, close and "
                    "big in frame, bursts into flames from ground to roof, windows blowing out, as a towering wall of "
                    "flames races down the {forest} slope behind it.")
ORMAN_TAIL_V4 = ("Handheld footage shot from the balcony of a hillside house overlooking the street and the burning slope, "
                 "high vantage, normal lens, a corner of the balcony railing in the foreground; slight hand shake, "
                 "{camera}; one continuous shot, no zoom, no cuts. The fire spreads only through trees, yards and houses, "
                 "never along the asphalt; burning vehicles stay whole. Never a calm moment. Civilians in everyday "
                 "clothes, never CGI. Realistic wildfire: towering, roaring flames and thick smoke, never thin lines or "
                 "strips of fire. Raw natural light under an orange smoky sky. Real time, never slow motion, people run at "
                 "full speed.")
ORMAN_FINALS_V6 = {
    "N1": "Right below the balcony, big in frame, the flames reach the nearest house and its roof caves in, a "
          "fountain of sparks bursting up toward the camera.",
    "N3": "Right below the balcony, big in frame, a burning tree topples onto the nearest house, smashing through "
          "its roof as flames pour inside.",
}
# 20 Kas 2026 (v6) öncesi ortalar ve stil eki (bbce59c, v5), pasif; kullanılmaz.
ORMAN_MIDS_V5 = {
    "M2": "In the middle of the street, big in frame, a huge burning tree crashes down onto the {vehicle}, "
          "crushing its roof in a burst of sparks.",
    "M3": "In the middle of the street, big in frame, the wall of flames swallows a parked {vehicle}, its windows "
          "bursting as it disappears into the fire.",
}
ORMAN_TAIL_V3 = ("Handheld footage shot from the balcony of a hillside house overlooking the street and the burning slope, "
                 "high vantage, normal lens, a corner of the balcony railing in the foreground; slight hand shake, "
                 "{camera}; one continuous shot, no zoom, no cuts. The fire keeps spreading through trees and houses the "
                 "whole time, never flowing along the road like liquid, never a calm moment. Civilians in everyday "
                 "clothes, never CGI. Realistic wildfire: towering, roaring flames and thick smoke, never thin lines or "
                 "strips of fire. Raw natural light under an orange smoky sky. Real time, never slow motion, people run at "
                 "full speed.")
# 20 Kas 2026 (v5) öncesi açılış ve stil eki (903c6ab, v4), pasif; kullanılmaz.
ORMAN_OPENING_V4 = ("From the very first frame {place} is burning: the house across the street, big in frame, bursts into "
                    "flames from ground to roof, windows blowing out, as a towering wall of flames races down the {forest} "
                    "slope toward the camera.")
ORMAN_TAIL_V2 = ("Handheld footage shot from the balcony of a hillside house overlooking the street and the burning slope, "
                 "high vantage, normal lens, a corner of the balcony railing in the foreground; slight hand shake, "
                 "{camera}; one continuous shot, no zoom, no cuts, no face close to the camera. The fire keeps spreading "
                 "the whole time, never a calm moment. Civilians in everyday clothes, never CGI. Realistic wildfire: towering, roaring flames and thick smoke, never thin lines or "
                 "strips of fire. Raw natural light under an orange smoky sky. Real time, never slow motion, people run at "
                 "full speed. No readable signs, text or flags.")
# 20 Kas 2026 (v4) öncesi metinler (5556588), pasif; kullanılmaz.
ORMAN_OPENING_V3 = ("A towering wall of flames has already swept down the {forest} slope and is racing halfway down the "
                    "street through {place} toward the camera, igniting roofs and trees as it comes.")
ORMAN_ACTION_V1 = "Burning embers and thick smoke blow across the street from the very first frame."
ORMAN_MIDS_V3 = {
    "M1": "Just ahead of the flames, the {vehicle} speeds away as the wall of flames closes the road right behind it.",
    "M2": "Just ahead of the flames, a huge burning pine crashes down onto the {vehicle}, crushing its roof.",
    "M3": "Just ahead of the flames, the wall of flames swallows a parked {vehicle}, its windows bursting as it "
          "disappears into the fire.",
}
ORMAN_FINALS_V3 = {
    "N1": "Right below the balcony, the flames reach the nearest house and its roof caves in, a fountain of sparks "
          "bursting up toward the camera.",
    "N2": "Right below the balcony, the wall of flames engulfs the garden and wooden deck of the nearest house, "
          "burning planks collapsing in a shower of sparks.",
    "N3": "Right below the balcony, a burning tree topples onto the nearest house, smashing through its roof as "
          "flames pour inside.",
}
ORMAN_TAIL_V1 = ("Handheld footage shot from the balcony of a hillside house overlooking the street and the burning slope, "
                 "high vantage, normal lens, a corner of the balcony railing in the foreground; slight hand shake, "
                 "{camera}; one continuous shot, no zoom, no cuts, no face close to the camera. Civilians in everyday "
                 "clothes, never CGI. Realistic wildfire: towering, roaring flames and thick smoke, never thin lines or "
                 "strips of fire. Raw natural light under an orange smoky sky. Real time, never slow motion, people run "
                 "at full speed. No readable signs, text or flags.")
# 13 Kas 2026 (2) öncesi açılış (2b35000), pasif; kullanılmaz.
ORMAN_OPENING_V1 = ("A towering wall of flames sweeps down the {forest} slope at the far end of the street and slams "
                    "into the edge of {place}, igniting roofs and trees as it races toward the camera.")
# 13 Kas 2026 (3) öncesi açılış ve ortalar (8de752a), pasif; kullanılmaz.
ORMAN_OPENING_V2 = ("A towering wall of flames has already swept down the {forest} slope at the far end of the street "
                    "and is racing through the edge of {place} toward the camera, igniting roofs and trees as it comes.")
ORMAN_MIDS_V2 = {
    "M1": "Halfway down the street, the {vehicle} speeds away as the wall of flames closes the road right behind it.",
    "M2": "Halfway down the street, a huge burning pine crashes down onto the {vehicle}, crushing its roof.",
    "M3": "Halfway down the street, the wall of flames swallows a parked {vehicle}, its windows bursting as it "
          "disappears into the fire.",
}
# 13 Kas 2026 (2): M4 (araçsız orta) ve N4 pasif; 20 Kas v4: M1 ve N2 (v3 metni) pasif (bu modda seçilmez, kullanılmaz)
ORMAN_PASIF = {
    "mids": {
        "M4": "Halfway down the street, two houses on either side of the road catch fire at once, flames pouring out of "
              "their windows and roofs.",
        "M1": ORMAN_MIDS_V3["M1"],
    },
    "finals": {
        "N2": ORMAN_FINALS_V3["N2"],
        "N3": ORMAN_FINALS_V6["N3"],   # 20 Kas v7: pasif
        "N4": "Right below the balcony, the fire jumps the street and the wooden fence and carport below burst into "
              "flames, heat and sparks rushing up toward the camera.",
    },
}
_ORMAN_GEO_MEMORY: list[str] = []
_ORMAN_VEHICLE_MEMORY: list[str] = []


def orman_is_active(event: str | None) -> bool:
    return event in ORMAN_EVENTS


def orman_camera_text(follow: bool | None = None) -> str:
    return _OR["camera"][bool(ORMAN_YAKLASMA_KAMERA_TAKIP if follow is None else follow)]


def orman_tail(follow: bool | None = None) -> str:
    return _OR["tail"].format(camera=orman_camera_text(follow))


def orman_opening(geo: str) -> str:
    g = _OR["geos"][geo]
    return _OR["opening"].format(forest=g["forest"], place=g["place"])


def orman_people(n: int) -> str:
    if n not in _OR["people"]:
        raise es.StructureError(f"{ORMAN_MODE_LABEL}: kişi sayısı 3 ya da 4 olmalı ({n})")
    return _OR["people"][n]


def orman_mid(mid: str, vehicle: str | None) -> str:
    if mid not in _OR["mids"]:
        raise es.StructureError(f"{ORMAN_MODE_LABEL}: {mid} bu modda yok (orta M2, M3)")
    if mid in _OR["vehicle_mids"] and vehicle not in _OR["vehicles"]:
        raise es.StructureError(f"{ORMAN_MODE_LABEL}: {mid} için araç yok ({vehicle})")
    return _OR["mids"][mid].format(vehicle=vehicle or "")


def orman_story(geo: str, people: int, mid: str, vehicle: str | None, final: str) -> str:
    if (mid, final) in ORMAN_BANNED_PAIRS:
        raise es.StructureError(f"{ORMAN_MODE_LABEL}: {mid}+{final} yasak çift")
    a, b, c = es.SLICE_LABELS
    if final not in _OR["finals"]:
        raise es.StructureError(f"{ORMAN_MODE_LABEL}: {final} bu modda yok (final N1)")
    # 20 Kas v4: "action" cümlesi hikâyeye girmez
    return f"{a}: {orman_opening(geo)} {orman_people(people)} {b}: {orman_mid(mid, vehicle)} {c}: {_OR['finals'][final]}"


def orman_prompt(geo: str, people: int, mid: str, vehicle: str | None, final: str, follow: bool | None = None) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(orman_story(geo, people, mid, vehicle, final), orman_tail(follow))


def orman_tags(history: list[str]) -> list[str]:
    return [t for t in es.beat_history(es.WILDFIRE, history or []) if re.fullmatch(r"M\d+\+N\d+", t)]


def orman_choose_mid(history: list[str], rng=None) -> str:
    """Orta: son 1 elenir. 13 Kas (3): yasak çiftler yüzünden son finalden sonra final adayı kalmayan orta (ör. son
    final N1 iken yalnız N1'e gidebilen M2) aday değil; böyle orta yoksa tüm ortalar. 20 Kas v7: tek final (N1) varken
    bu eleme yapılmaz, ortalar yalnız orta geçmişine göre seçilir (M2/M3 dönüşümlü)."""
    tags = orman_tags(history)
    if len(_OR["finals"]) == 1:
        return _block_pick(list(_OR["mids"]), [t.split("+")[0] for t in tags], ORMAN_MID_BLOCK, rng)
    recent = set([t.split("+")[1] for t in tags][-ORMAN_FINAL_BLOCK:]) if ORMAN_FINAL_BLOCK else set()
    viable = [m for m in _OR["mids"]
              if any((m, f) not in ORMAN_BANNED_PAIRS and f not in recent for f in _OR["finals"])]
    return _block_pick(viable or list(_OR["mids"]), [t.split("+")[0] for t in tags], ORMAN_MID_BLOCK, rng)


def orman_choose_final(history: list[str], mid: str, rng=None) -> str:
    """Final: son 1 elenir; seçilen ortanın yasak eşi (v4: M2→N3) hiç aday değil. 20 Kas v7: tek aday (N1) varsa LRU
    atlanır (rastgelelik tüketilmez), yer yarılmasındaki tek seçenek düzeni."""
    banned = {f for m, f in ORMAN_BANNED_PAIRS if m == mid}
    left = [f for f in _OR["finals"] if f not in banned]
    if len(left) == 1:
        return left[0]
    return _block_pick([f for f in _OR["finals"] if f not in banned], [t.split("+")[1] for t in orman_tags(history)],
                       ORMAN_FINAL_BLOCK, rng)


def orman_axes_history(records: list | None, key: str) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == es.WILDFIRE and axes.get("mod") == "orman_yaklasma"
                and axes.get(key)):
            out.append(axes[key])
    return out


def orman_choose_geo(used: list[str] | None = None, rng=None) -> str:
    seen = list(ORMAN_GEO_SEED) + list(_ORMAN_GEO_MEMORY if used is None else used)
    return _block_pick(list(_OR["geos"]), seen, ORMAN_GEO_BLOCK, rng)


def orman_choose_vehicle(used: list[str] | None = None, rng=None) -> str:
    return _block_pick(list(_OR["vehicles"]), list(_ORMAN_VEHICLE_MEMORY if used is None else used),
                       ORMAN_VEHICLE_BLOCK, rng)


def orman_camera_label(follow: bool) -> str:
    return "takip (alev duvarını izlemek için döner)" if follow else "sabit"


def orman_lines(ob: dict) -> str:
    text = ob["prompt"]
    return "\n".join([
        f"Mod: {ORMAN_MODE_LABEL}",
        ORMAN_VERSION_LABEL,
        f"Coğrafya: {ob['geo']} {_OR['geos'][ob['geo']]['name']}",
        f"Araç: {ob['vehicle']}" + ("" if ob["mid"] in _OR["vehicle_mids"] else " (bu ortada araç yok)"),
        f"Orta (4-9s): {ob['mid']} «{orman_mid(ob['mid'], ob['vehicle'])}»",
        f"Final (9-15s): {ob['final']} «{_OR['finals'][ob['final']]}»",
        "Kamera: " + orman_camera_label(ob["follow"]),
        f"Kelime: {len(text.split())} (en fazla {ORMAN_MAX_WORDS}) · karakter: {len(text)} (en fazla {ORMAN_MAX_CHARS})",
    ])


def _orman_axes(js, tag: str, geo: str, vehicle: str, people: int):
    import json
    try:
        data = json.loads(js)
    except (TypeError, ValueError):
        return js
    if isinstance(data.get("axes"), dict):
        data["axes"].update({"beats": tag, "mod": "orman_yaklasma", "cografya": geo, "arac": vehicle,
                             "vehicle": vehicle, "people": people})
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def orman_apply(scene: dict, history: list[str] | None = None, rng=None, follow: bool | None = None,
                geo_used: list[str] | None = None, vehicle_used: list[str] | None = None) -> dict:
    """Normal hattın kurduğu orman yangını sahnesinden (kayıt aynı) Yaklaşma (orman yangını) prompt'unu kurar. Coğrafya
    R1-R6 (son 3 elenir, R1 tohum), araç (son 2), orta M2/M3 (son 1), final yalnız N1 (20 Kas v7; LRU atlanır),
    kişi 3/4. M1, M4, N2, N3, N4 pasif (ORMAN_PASIF).
    structure["orman_yaklasma"] Kie öncesi son denetimin (submit_issues) ve yeniden yazımın kaynağıdır."""
    import random
    event = scene["event"]
    st = scene.get("structure") or {}
    spec = st.get("spec")
    if not orman_is_active(event) or not spec:
        raise es.StructureError(f"{ORMAN_MODE_LABEL} kurulamadı: {event}")
    follow = bool(ORMAN_YAKLASMA_KAMERA_TAKIP if follow is None else follow)
    r = rng or random
    geo = orman_choose_geo(geo_used, r)
    vehicle = orman_choose_vehicle(vehicle_used, r)
    people = r.choice((3, 4))
    mid = orman_choose_mid(history or [], r)
    final = orman_choose_final(history or [], mid, r)
    old_tag, new_tag = es.beat_tag(spec["beat_2"], spec["beat_3"]), es.beat_tag(mid, final)
    with es._BEAT_LOCK:   # seçim anı hafızası: atılan K*+L* yerine bu üretimin gerçek çifti
        mem = es._BEAT_MEMORY.get(event, [])
        if mem and mem[-1] == old_tag:
            mem[-1] = new_tag
    for m, v in ((_ORMAN_GEO_MEMORY, geo), (_ORMAN_VEHICLE_MEMORY, vehicle)):
        m.append(v)
        del m[:-12]
    story = orman_story(geo, people, mid, vehicle, final)
    tail = orman_tail(follow)
    prompt = orman_prompt(geo, people, mid, vehicle, final, follow)
    ob = {"event": event, "geo": geo, "people": people, "vehicle": vehicle, "mid": mid, "final": final,
          "follow": follow, "story": story, "suffix": tail, "prompt": prompt}
    ob["lines"] = orman_lines(ob)
    problems = orman_issues({**st, "orman_yaklasma": ob}, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{ORMAN_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = scene.get("combo_key", "")
    if f"#{old_tag}|" in combo:
        combo = combo.replace(f"#{old_tag}|", f"#{new_tag}|")
    name = _OR["geos"][geo]["name"]
    mid_text = orman_mid(mid, vehicle)
    cap_info = {**(st.get("caption_info") or {}), "opening": orman_opening(geo), "people": people,
                "beat_2": mid_text[:-1], "beat_3": _OR["finals"][final][:-1]}
    cam = "takip" if follow else "sabit"
    structure = {**st, "orman_yaklasma": ob, "caption_info": cap_info,
                 "environment": f"Coğrafya: {geo} {name} · kamera = {ORMAN_MODE_LABEL} (balcony of a hillside house, "
                                f"{cam})",
                 "story_source": f"Hikâye: kod (birebir) · {ORMAN_MODE_LABEL}"}
    if st.get("axes_json"):
        structure["axes_json"] = _orman_axes(st["axes_json"], new_tag, geo, vehicle, people)
    plain = " ".join([orman_opening(geo), orman_people(people), mid_text, _OR["finals"][final]])
    trace, axes_line = mode_display(
        scene, structure, mode=ORMAN_MODE_LABEL, camera=f"{cam} ({orman_camera_text(follow)}); balcony of a hillside "
        "house overlooking the street and the burning slope, railing corner in foreground",
        opening=orman_opening(geo), mid=(mid, mid_text), final=(final, _OR["finals"][final]), plain=plain,
        vehicle=vehicle if mid in _OR["vehicle_mids"] else f"{vehicle} (bu ortada araç yok)",
        spot="Balcony of a hillside house overlooking the street and the burning slope (Yaklaşma kalıbı)",
        weather="orange smoky sky (stil eki)",
        axes={"coğrafya": f"{geo} {name}", "araç": vehicle, "kişi": people, "orta": mid, "final": final,
              "kamera modu": cam},
        repeat=f"coğrafya son {ORMAN_GEO_BLOCK} elendi (R1 tohum) · araç son {ORMAN_VEHICLE_BLOCK} · orta son "
               f"{ORMAN_MID_BLOCK} · final tek seçenek N1")
    # normal hattın ortam etiketi ve görünümü prompt'ta yok: gösterilmez
    trace = {**trace, "mode": "orman_yaklasma", "cografya": geo, "count_range": [3, 4], "view": None,
             "view_source": None, "fire_env_label_short": None}
    structure["axes_line"] = axes_line
    out = {**scene, "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt,
           "combo_key": combo, "structure": structure, "trace": trace}
    if scene.get("axes_json"):
        out["axes_json"] = _orman_axes(scene["axes_json"], new_tag, geo, vehicle, people)
    return out


def orman_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin bu kalıpla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    ob = structure["orman_yaklasma"]
    if ob.get("geo") not in _OR["geos"]:
        return [f"coğrafya R1-R6 değil ({ob.get('geo')})"]
    if ob.get("mid") not in _OR["mids"]:
        return [f"orta M2, M3 değil ({ob.get('mid')})"]
    if ob.get("final") not in _OR["finals"]:
        return [f"final N1 değil ({ob.get('final')})"]
    try:
        story = orman_story(ob["geo"], ob["people"], ob["mid"], ob["vehicle"], ob["final"])
        prompt = orman_prompt(ob["geo"], ob["people"], ob["mid"], ob["vehicle"], ob["final"], ob["follow"])
    except es.StructureError as e:
        return [str(e)]
    out = []
    if info.get("style_suffix") != orman_tail(ob["follow"]):
        out.append("stil eki Yaklaşma (orman yangını) kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    for bad in ORMAN_FORBIDDEN:
        if bad in text:
            out.append(f"bu modda olmayan ifade var: {bad}")
    for need in ORMAN_REQUIRED:
        if need not in text:
            out.append(f"zorunlu ifade eksik: {need}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > ORMAN_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {ORMAN_MAX_WORDS})")
    if len(text) > ORMAN_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {ORMAN_MAX_CHARS})")
    return out


# ── ⭐ Hit kalıbı · Yaklaşma (helikopter) (13 Kas 2026, Bahadır) ──────────────────────────────────────────────────────
# Göl kenarındaki bir kasabada yangın evlerin içinde; gövde tanklı ağır yangın helikopteri gölün üstünde alçakta durup
# sarkan hortumla tankına su emer ve suyu gövdesinin altındaki tanktan yangına boşaltır (14 Kas (2): kova kaldırıldı). Diğer Yaklaşma modlarının yapısı: GPT yok, hikâye tamamen koddan, zaman etiketleri VAR. Helikopterin normal
# yolu değişmez. Kayıt H*+J* (olay bazlı; normal helikopter havuzu F*/G*). Suyun kaynağı her zaman "belly tank"; "helicopter's",
# "bucket" ve "cable" bu modda hiç yok. Araç bu modun kendi
# havuzundan (son 2), kişi 3/4, coğrafya L1-L6 (son 3, Türkiye yok, tohum yok), orta/final LRU son 1, yasak çift yok.
HELI_MODE_LABEL = "⭐ Hit kalıbı · Yaklaşma (helikopter)"
HELI_BUTTON_LABEL = "⭐ Hit kalıbı · Yaklaşma"
HELI_EVENTS = (es.HELICOPTER,)
# Kamera: 14 Kas 2026'dan beri bu modda her zaman sabit (varsayılan False). True verilse bile takip cümlesi çıkmaz.
HELI_YAKLASMA_KAMERA_TAKIP = False
HELI_MAX_WORDS = 230
HELI_MAX_CHARS = 1400
HELI_GEO_BLOCK = 3
HELI_VEHICLE_BLOCK = 2
HELI_MID_BLOCK = 1
HELI_FINAL_BLOCK = 1
YAKLASMA_HELIKOPTER = {
    "geos": {
        "L1": {"name": "Kanada", "place": "a Canadian lakeside town of log houses below snowy peaks"},
        "L2": {"name": "Kaliforniya", "place": "a lakeside mountain town of wooden cabins among tall pines"},
        "L3": {"name": "İtalya", "place": "an Italian lakeside town of terracotta villas and cypress trees"},
        "L4": {"name": "İsviçre", "place": "a Swiss lakeside village of wooden chalets below the Alps"},
        "L5": {"name": "Yunanistan", "place": "a Greek lakeside village of whitewashed houses and olive trees"},
        "L6": {"name": "Avustralya", "place": "an Australian lakeside town of weatherboard houses among eucalyptus"},
    },
    # 14 Kas 2026 (5) v6 (Bahadır): göl sahnesi gölden kalkan, hortumundan su damlayan Skycrane (motor emmeyi
    # çizemiyor); ortalar aşağıdaki caddede ve sert; finalde çatı suyun altında çöküyor. H2'deki araç artikeli kodda
    # ({art}: heli_article, SUV için "an"). Kamera yüksekliği, kompozisyon ve stil eki v5'teki gibi.
    "opening": "Wildfire is burning through {place}, the houses right below engulfed in flames, embers raining onto "
               "the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping "
               "from the long hose hanging from its belly.",
    "people": {3: "Three people run below.",
               4: "Four people run below."},
    "vehicles": ("pickup truck", "SUV", "white van"),
    "mids": {
        "H1": "Down in the street, a wall of flames engulfs a fleeing {vehicle}, as the Skycrane flies in from the lake.",
        "H2": "Down in the street, a huge burning pine crashes onto {art} {vehicle} trying to escape, as the Skycrane "
              "flies in from the lake.",
        "H3": "Down in the street, the flames reach a parked {vehicle} and it explodes into a fireball, as the "
              "Skycrane flies in from the lake.",
    },
    "finals": {
        "J1": "The Skycrane stops right above the burning houses below, in front of the camera, and dumps its belly "
              "tank onto a burning roof, the roof caving in with a blast of steam and sparks.",
        "J2": "The Skycrane sweeps low over the burning roofs below, in front of the camera, releasing its belly tank "
              "onto the flames, a roof collapsing in a blast of steam and sparks.",
    },
    "vehicle_mids": ("H1", "H2", "H3"),
    # 14 Kas 2026: kamera bu modda her zaman sabit; takip cümlesi hiç çıkmaz (eski HELI_CAMERA_V1, pasif)
    "camera": "the camera stays fixed",
    "tail": ("Handheld footage from the top-floor balcony of a tall building, high vantage looking steeply down on "
             "the burning houses and the street, the lake far in the distance beyond them, the Skycrane large in "
             "frame, never flying over the camera, a corner of the balcony railing in the foreground; slight hand "
             "shake, the camera stays fixed; one continuous shot, no zoom, no cuts. Water comes only out of the belly "
             "tank and lands right on the burning roofs, never on the camera. Realistic wildfire: towering, roaring "
             "flames and thick smoke, never thin lines of fire. Real time, never slow motion. No readable signs, text "
             "or flags."),
}
# 14 Kas 2026 (5) (Bahadır), v6: v5 üretiminde kamera, kompozisyon ve su hedefi tuttu; hortum yine göle su püskürttü
# (6 üretimdir motor emmeyi çizemiyor), aksiyon zayıftı. 5a78f75 metinleri pasif (coğrafya, insan, stil eki aynen aktif):
HELI_OPENING_V5 = 'Wildfire is burning through {place}, the houses right below engulfed in towering flames, while far out on the distant lake an orange S-64 Skycrane hovers low, a long hose hanging from its belly, its end sunk deep in the water, filling its belly tank.'
HELI_MIDS_V5 = {'H1': 'Down in the street, the flames swallow a parked {vehicle} as the Skycrane flies in from the distant lake.', 'H2': 'Down in the street, a huge burning pine crashes onto a parked {vehicle}, crushing it, as the Skycrane flies in from the distant lake.', 'H3': 'Across the street, a burning roof collapses in a burst of sparks as a {vehicle} speeds away and the Skycrane flies in from the distant lake.'}
HELI_FINALS_V5 = {'J1': 'The Skycrane stops right above the burning houses below, in front of the camera, and dumps its belly tank onto their roofs, a massive curtain of water exploding into white steam.', 'J2': 'The Skycrane sweeps low over the burning roofs below, in front of the camera, releasing its belly tank onto the flames, the fire hissing into white steam.'}
HELI_FORBIDDEN_V5 = ("helicopter's", "bucket", "cable", "terrace", "streaming", "sucking", "spray", "pouring", "toward the camera")
HELI_REQUIRED_V5 = ("S-64 Skycrane", "belly tank", "high vantage", "its end sunk deep in the water")
# 14 Kas 2026 (4) (Bahadır), v5: v4 üretiminde stil ekinde "high vantage" olmadığı için kamera yer seviyesine indi, göl
# kameranın önüne geldi ve yanan evler karşı kıyıda kaldı, hortum göle su püskürttü, orta olaylar uzakta kaldı. Kamera
# yangın tarafında yüksekte, göl uzakta, hortumun ucu suya batık, su kameranın önündeki yanan çatılara. b925c79 metinleri
# pasif (coğrafya L1-L6 aynen aktif):
HELI_OPENING_V4 = 'The burning forest has reached {place} on the shore of a wide lake, and the houses across the street from the terrace are on fire, as a huge orange S-64 Skycrane helicopter with a big belly tank hovers low over the lake, its snorkel hose dipped into the water, rotor wash rippling the surface.'
HELI_PEOPLE_V4 = {3: 'Three people run along the street below.', 4: 'Four people run along the street below.'}
HELI_MIDS_V4 = {'H1': 'Across the street, the flames swallow a parked {vehicle} as the Skycrane lifts off the lake and heads for the burning houses.', 'H2': 'Across the street, a huge burning pine crashes onto a parked {vehicle}, crushing it in a shower of sparks, as the Skycrane lifts off the lake.', 'H3': 'Across the street, a burning roof collapses in a burst of sparks as a {vehicle} speeds away and the Skycrane lifts off the lake.'}
HELI_FINALS_V4 = {'J1': 'The Skycrane hovers right above the burning houses across the street and dumps its whole belly tank, a massive curtain of water slamming onto the flames and exploding into a huge cloud of white steam.', 'J2': 'The Skycrane sweeps low over the burning houses across the street, releasing a long sheet of water from its belly tank straight onto the flames, the fire hissing into white steam.'}
HELI_TAIL_V4 = 'Handheld footage shot from a high terrace overlooking the lake and the burning houses across the street, the Skycrane large in frame, flying from the lake to the burning houses, never over the camera, a corner of the terrace railing in the foreground; slight hand shake, the camera stays fixed; one continuous shot, no zoom, no cuts. Water comes only out of the belly tank and lands right on the flames. Realistic wildfire: towering, roaring flames and thick smoke, never thin lines of fire. Real time, never slow motion. No readable signs, text or flags.'
# 14 Kas 2026 (3) (Bahadır), v4: 4 üretimde "heavy firefighting helicopter" standart helikopter çizildi, "sucking water /
# water streaming from its hose" göle su dökme gibi çizildi, final hedefi belirsizdi, orta olaylar uzaktaydı, göl ve
# ülke belirsizdi. S-64 Skycrane, hedef terasın karşısındaki yanan evler. 97d3b76 metinleri pasif:
HELI_GEOS_V3 = {'L1': 'a Canadian lakeside town of timber houses', 'L2': 'a lakeside mountain town of wooden cabins', 'L3': 'an Italian lakeside town of terracotta-roofed stone houses', 'L4': 'a Swiss lakeside village of wooden chalets', 'L5': 'a Greek lakeside village of whitewashed houses', 'L6': 'an Australian lakeside town of weatherboard houses'}
HELI_OPENING_V3 = 'The burning forest has already reached {place}, a towering wall of flames racing through the houses along the lakeshore, as a heavy firefighting helicopter hovers low over the lake below the terrace, sucking water into its belly tank through a thick hanging hose.'
HELI_PEOPLE_V3 = {3: 'Three people run along the lakeshore below.', 4: 'Four people run along the lakeshore below.'}
HELI_MIDS_V3 = {'H1': 'The helicopter lifts off the lake, water streaming from its hanging hose, and flies low over the rooftops toward the burning houses.', 'H2': 'Just ahead of the flames, a burning pine crashes onto a fleeing {vehicle}, crushing its hood, as the heavy helicopter passes low overhead.', 'H3': 'Just ahead of the flames, the wall of fire swallows a parked {vehicle} as the heavy helicopter passes low overhead.'}
HELI_FINALS_V3 = {'J1': 'The helicopter hovers over the burning houses and opens its belly tank, a massive curtain of water crashing onto the flames and bursting into white steam.', 'J2': 'The helicopter stops over a burning roof and releases its belly tank straight onto it, the roof hissing into steam as it caves in.', 'J3': 'The helicopter sweeps low along the wall of flames at the lakeshore, a long sheet of water pouring from its belly tank onto the fire and bursting into steam.'}
HELI_VEHICLE_MIDS_V3 = ('H2', 'H3')
HELI_TAIL_V3 = 'Handheld footage shot from a high terrace of a lakeside house overlooking the lake and the street, the heavy helicopter in the middle distance, crossing the frame sideways, never flying toward or over the camera, a corner of the terrace railing in the foreground; slight hand shake, the camera stays fixed; one continuous shot, no zoom, no cuts. The water lands only on the burning houses and flames. Never CGI. Realistic wildfire: towering, roaring flames and thick smoke, never thin lines of fire. Real time, never slow motion. No readable signs, text or flags.'
# 14 Kas 2026 (2) (Bahadır): üç üretimde de su kovadan değil gövdeden döküldü, son üretimde yanmayan evlere düştü.
# Kova kaldırıldı, gövde tanklı ağır yangın helikopteri geldi. 96b3d25 kovalı metinler pasif:
HELI_OPENING_V2 = 'The burning forest has already reached {place}, a towering wall of flames racing down the street toward the camera, as a firefighting helicopter skims the lake below the terrace, filling the big orange bucket hanging on a long steel cable far below it.'
HELI_MIDS_V2 = {
    'H1': 'The helicopter lifts off the lake, the full bucket swinging far below on its cable, and flies low over the rooftops toward the flames.',
    'H2': 'Just ahead of the flames, a burning pine crashes onto a fleeing {vehicle}, crushing its hood, as the helicopter passes overhead with the full bucket swinging far below it.',
    'H3': 'Just ahead of the flames, the wall of fire swallows a parked {vehicle} as the helicopter passes overhead with the full bucket swinging far below it.',
}
HELI_FINALS_V2 = {
    'J1': 'The helicopter hovers over the burning houses down the street and the hanging bucket opens, a massive curtain of water falling from it onto the flames and bursting into white steam.',
    'J2': 'The helicopter stops over the burning roof of a house down the street and the bucket far below it dumps its water straight onto the flames, the roof hissing into steam as it caves in.',
    'J3': 'The helicopter sweeps along the wall of flames at the lakeshore and the bucket empties onto it, a long sheet of water crashing onto the fire and bursting into steam.',
}
HELI_TAIL_V2 = 'Handheld footage shot from a high terrace of a lakeside house overlooking the lake and the street, the helicopter clearly visible in the middle distance, crossing the frame sideways, never flying toward or over the camera, a corner of the terrace railing in the foreground; slight hand shake, the camera stays fixed; one continuous shot, no zoom, no cuts. Water falls only out of the bottom of the hanging bucket, never from the body of the helicopter. Never CGI. Realistic wildfire: towering, roaring flames and thick smoke, never thin lines of fire. Real time, never slow motion. No readable signs, text or flags.'
# 14 Kas 2026 (Bahadır): ilk üretimde helikopter kameraya geldi, su terasın altına (yangının olmadığı yere) ve
# gövdeden döküldü ("Right below the terrace ... toward the camera" finalleri + takip kamerası). Eski metinler pasif:
HELI_OPENING_V1 = ("The burning forest has already reached {place}, a towering wall of flames racing down the street "
                   "toward the camera, as a firefighting helicopter skims the lake below the terrace, filling the big "
                   "bucket on its steel cable.")
HELI_MIDS_V1 = {
    "H1": 'The helicopter lifts off the lake with the full bucket swinging on its cable and flies low over the rooftops toward the flames, water dripping from the bucket.',
    "H2": 'Just ahead of the flames, a burning pine crashes onto a fleeing {vehicle}, crushing its hood, as the helicopter flies low overhead with the full bucket.',
    "H3": 'Just ahead of the flames, the wall of fire swallows a parked {vehicle} as the helicopter roars low overhead with the full bucket.',
}
HELI_FINALS_V1 = {
    "J1": 'Right below the terrace, the bucket opens over the burning house and a massive curtain of water hits the flames, bursting into white steam that rushes up toward the camera.',
    "J2": 'Right below the terrace, the bucket dumps its water onto the burning roof of the nearest house just as it caves in, steam and sparks bursting up toward the camera.',
    "J3": 'Right below the terrace, the bucket releases its water onto the wall of flames at the lakeshore, steam and spray blasting across the street toward the camera.',
}
HELI_CAMERA_V1 = {True: 'the camera turns slightly to follow the helicopter', False: 'the camera stays fixed'}
HELI_TAIL_V1 = 'Handheld footage shot from a high terrace of a lakeside house overlooking the lake and the street, the helicopter large and close in frame, a corner of the terrace railing in the foreground; slight hand shake, {camera}; one continuous shot, no zoom, no cuts, no face close to the camera. Water pours only from the bucket on the steel cable, never from the helicopter itself. Civilians in everyday clothes, never CGI. Realistic wildfire: towering, roaring flames and thick smoke, never thin lines or strips of fire. Orange smoky sky. Real time, never slow motion, people run at full speed. No readable signs, text or flags.'
_HL = YAKLASMA_HELIKOPTER
_HELI_GEO_MEMORY: list[str] = []
_HELI_VEHICLE_MEMORY: list[str] = []


def heli_is_active(event: str | None) -> bool:
    return event in HELI_EVENTS


def heli_camera_text(follow: bool | None = None) -> str:
    return _HL["camera"]   # 14 Kas: her zaman sabit


def heli_tail(follow: bool | None = None) -> str:
    return _HL["tail"]   # 14 Kas: kamera stil ekinde birebir sabit


def heli_opening(geo: str) -> str:
    return _HL["opening"].format(place=_HL["geos"][geo]["place"])


def heli_people(n: int) -> str:
    if n not in _HL["people"]:
        raise es.StructureError(f"{HELI_MODE_LABEL}: kişi sayısı 3 ya da 4 olmalı ({n})")
    return _HL["people"][n]


def heli_mid(mid: str, vehicle: str | None) -> str:
    if mid not in _HL["mids"]:
        raise es.StructureError(f"{HELI_MODE_LABEL}: {mid} bu modda yok (orta H1, H2, H3)")
    if mid in _HL["vehicle_mids"] and vehicle not in _HL["vehicles"]:
        raise es.StructureError(f"{HELI_MODE_LABEL}: {mid} için araç yok ({vehicle})")
    return _HL["mids"][mid].format(vehicle=vehicle or "", art=heli_article(vehicle or ""))


def heli_article(word: str) -> str:
    """Araç adının önündeki belirsiz artikel: sesli harf sesiyle başlayan ("SUV" = "es-yu-vi") için "an"."""
    return "an" if word[:1].upper() in "AEIOU" or word.startswith("SUV") else "a"


def heli_final(final: str) -> str:
    if final not in _HL["finals"]:
        raise es.StructureError(f"{HELI_MODE_LABEL}: {final} bu modda yok (final J1, J2)")
    return _HL["finals"][final]


def heli_story(geo: str, people: int, mid: str, vehicle: str | None, final: str) -> str:
    """Sıra: açılış + insan + orta + final (aksiyon / "Until the last frame" cümlesi yok)."""
    a, b, c = es.SLICE_LABELS
    return f"{a}: {heli_opening(geo)} {heli_people(people)} {b}: {heli_mid(mid, vehicle)} {c}: {heli_final(final)}"


def heli_prompt(geo: str, people: int, mid: str, vehicle: str | None, final: str, follow: bool | None = None) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(heli_story(geo, people, mid, vehicle, final), heli_tail(follow))


def heli_tags(history: list[str]) -> list[str]:
    return [t for t in es.beat_history(es.HELICOPTER, history or []) if re.fullmatch(r"H\d+\+J\d+", t)]


def heli_choose_mid(history: list[str], rng=None) -> str:
    return _block_pick(list(_HL["mids"]), [t.split("+")[0] for t in heli_tags(history)], HELI_MID_BLOCK, rng)


def heli_choose_final(history: list[str], rng=None) -> str:
    return _block_pick(list(_HL["finals"]), [t.split("+")[1] for t in heli_tags(history)], HELI_FINAL_BLOCK, rng)


def heli_axes_history(records: list | None, key: str) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == es.HELICOPTER and axes.get("mod") == "heli_yaklasma"
                and axes.get(key)):
            out.append(axes[key])
    return out


def heli_choose_geo(used: list[str] | None = None, rng=None) -> str:
    return _block_pick(list(_HL["geos"]), list(_HELI_GEO_MEMORY if used is None else used), HELI_GEO_BLOCK, rng)


def heli_choose_vehicle(used: list[str] | None = None, rng=None) -> str:
    return _block_pick(list(_HL["vehicles"]), list(_HELI_VEHICLE_MEMORY if used is None else used),
                       HELI_VEHICLE_BLOCK, rng)


def heli_camera_label(follow: bool) -> str:
    return "sabit"   # 14 Kas: bu modda takip yok


def heli_lines(hb: dict) -> str:
    text = hb["prompt"]
    return "\n".join([
        f"Mod: {HELI_MODE_LABEL}",
        f"Coğrafya: {hb['geo']} {_HL['geos'][hb['geo']]['name']}",
        f"Araç: {hb['vehicle']}" + ("" if hb["mid"] in _HL["vehicle_mids"] else " (bu ortada araç yok)"),
        f"Orta (4-9s): {hb['mid']} «{heli_mid(hb['mid'], hb['vehicle'])}»",
        f"Final (9-15s): {hb['final']} «{heli_final(hb['final'])}»",
        "Kamera: " + heli_camera_label(hb["follow"]),
        f"Kelime: {len(text.split())} (en fazla {HELI_MAX_WORDS}) · karakter: {len(text)} (en fazla {HELI_MAX_CHARS})",
    ])


def _heli_axes(js, tag: str, geo: str, vehicle: str, people: int):
    import json
    try:
        data = json.loads(js)
    except (TypeError, ValueError):
        return js
    if isinstance(data.get("axes"), dict):
        data["axes"].update({"beats": tag, "mod": "heli_yaklasma", "cografya": geo, "arac": vehicle,
                             "vehicle": vehicle, "people": people})
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def heli_apply(scene: dict, history: list[str] | None = None, rng=None, follow: bool | None = None,
               geo_used: list[str] | None = None, vehicle_used: list[str] | None = None) -> dict:
    """Normal hattın kurduğu helikopter sahnesinden (kayıt aynı) Yaklaşma (helikopter) prompt'unu kurar. Coğrafya L1-L6
    (son 3 elenir), araç (son 2), orta H1-H3 (son 1), final J1-J2 (son 1), kişi 3/4.
    structure["heli_yaklasma"] Kie öncesi son denetimin (submit_issues) ve yeniden yazımın kaynağıdır."""
    import random
    event = scene["event"]
    st = scene.get("structure") or {}
    spec = st.get("spec")
    if not heli_is_active(event) or not spec:
        raise es.StructureError(f"{HELI_MODE_LABEL} kurulamadı: {event}")
    follow = False   # 14 Kas: bu modda kamera her zaman sabit (bayrak ya da parametre takibi açmaz)
    r = rng or random
    geo = heli_choose_geo(geo_used, r)
    vehicle = heli_choose_vehicle(vehicle_used, r)
    people = r.choice((3, 4))
    mid = heli_choose_mid(history or [], r)
    final = heli_choose_final(history or [], r)
    old_tag, new_tag = es.beat_tag(spec["beat_2"], spec["beat_3"]), es.beat_tag(mid, final)
    with es._BEAT_LOCK:   # seçim anı hafızası: atılan F*+G* yerine bu üretimin gerçek çifti
        mem = es._BEAT_MEMORY.get(event, [])
        if mem and mem[-1] == old_tag:
            mem[-1] = new_tag
    for m, v in ((_HELI_GEO_MEMORY, geo), (_HELI_VEHICLE_MEMORY, vehicle)):
        m.append(v)
        del m[:-12]
    story = heli_story(geo, people, mid, vehicle, final)
    tail = heli_tail(follow)
    prompt = heli_prompt(geo, people, mid, vehicle, final, follow)
    hb = {"event": event, "geo": geo, "people": people, "vehicle": vehicle, "mid": mid, "final": final,
          "follow": follow, "story": story, "suffix": tail, "prompt": prompt}
    hb["lines"] = heli_lines(hb)
    problems = heli_issues({**st, "heli_yaklasma": hb}, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{HELI_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = scene.get("combo_key", "")
    if f"#{old_tag}|" in combo:
        combo = combo.replace(f"#{old_tag}|", f"#{new_tag}|")
    name = _HL["geos"][geo]["name"]
    mid_text, final_text = heli_mid(mid, vehicle), heli_final(final)
    cap_info = {**(st.get("caption_info") or {}), "opening": heli_opening(geo), "people": people,
                "beat_2": mid_text[:-1], "beat_3": final_text[:-1]}
    cam = "takip" if follow else "sabit"
    structure = {**st, "heli_yaklasma": hb, "caption_info": cap_info,
                 "environment": f"Coğrafya: {geo} {name} · kamera = {HELI_MODE_LABEL} (top-floor balcony of a tall "
                                f"building, high vantage, {cam})",
                 "story_source": f"Hikâye: kod (birebir) · {HELI_MODE_LABEL}"}
    if st.get("axes_json"):
        structure["axes_json"] = _heli_axes(st["axes_json"], new_tag, geo, vehicle, people)
    plain = " ".join([heli_opening(geo), heli_people(people), mid_text, final_text])
    trace, axes_line = mode_display(
        scene, structure, mode=HELI_MODE_LABEL, camera=f"{cam} ({heli_camera_text(follow)}); top-floor balcony of a "
        "tall building, high vantage over the burning houses, lake far beyond, balcony railing corner in foreground",
        opening=heli_opening(geo), mid=(mid, mid_text), final=(final, final_text), plain=plain,
        vehicle=vehicle if mid in _HL["vehicle_mids"] else f"{vehicle} (bu ortada araç yok)",
        spot="Top-floor balcony of a tall building above the burning houses, lake far beyond (Yaklaşma kalıbı)",
        weather="yok (stil ekinde gökyüzü yok)",
        axes={"coğrafya": f"{geo} {name}", "araç": vehicle if mid in _HL["vehicle_mids"] else "yok",
              "kişi": people, "orta": mid, "final": final, "kamera modu": cam},
        repeat=f"coğrafya son {HELI_GEO_BLOCK} elendi · araç son {HELI_VEHICLE_BLOCK} · orta son {HELI_MID_BLOCK} · "
               f"final son {HELI_FINAL_BLOCK} (yasak çift yok)")
    # normal hattın ortam etiketi ve görünümü prompt'ta yok: gösterilmez
    trace = {**trace, "mode": "heli_yaklasma", "cografya": geo, "count_range": [3, 4], "view": None,
             "view_source": None, "fire_env_label_short": None}
    structure["axes_line"] = axes_line
    out = {**scene, "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt,
           "combo_key": combo, "structure": structure, "trace": trace}
    if scene.get("axes_json"):
        out["axes_json"] = _heli_axes(scene["axes_json"], new_tag, geo, vehicle, people)
    return out


HELI_NO_FLY_PHRASE = "never flying over the camera"
HELI_NO_WATER_ON_CAMERA = "never on the camera"
HELI_FORBIDDEN = ("helicopter's", "bucket", "cable", "terrace", "streaming", "sucking", "spray", "pouring", "sunk",
                  "toward the camera", "a SUV")
HELI_REQUIRED = ("S-64 Skycrane", "belly tank", "high vantage", "water dripping from the long hose")


def heli_camera_issues(text: str, geo: str) -> list[str]:
    """14 Kas (4) v5, (5) v6 ("sunk" ve "a SUV" yasak, "water dripping from the long hose" zorunlu): yasak ifadeler hiçbir yerde yok; "over the camera" sadece "never flying over the camera",
    "on the camera" sadece "never on the camera" içinde; zorunlu ifadeler her prompt'ta var. İhlal = gönderilmez."""
    out = []
    low = text.lower()
    for bad in HELI_FORBIDDEN:
        if bad.lower() in low:
            out.append(f'"{bad}" bu modda yok')
    if "over the camera" in text.replace(HELI_NO_FLY_PHRASE, "", 1):
        out.append(f'"over the camera" "{HELI_NO_FLY_PHRASE}" dışında geçiyor')
    if "on the camera" in text.replace(HELI_NO_WATER_ON_CAMERA, "", 1):
        out.append(f'"on the camera" "{HELI_NO_WATER_ON_CAMERA}" dışında geçiyor')
    for need in HELI_REQUIRED:
        if need not in text:
            out.append(f'"{need}" eksik')
    return out


def heli_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin bu kalıpla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    hb = structure["heli_yaklasma"]
    if hb.get("geo") not in _HL["geos"]:
        return [f"coğrafya L1-L6 değil ({hb.get('geo')})"]
    if hb.get("mid") not in _HL["mids"]:
        return [f"orta H1, H2, H3 değil ({hb.get('mid')})"]
    if hb.get("final") not in _HL["finals"]:
        return [f"final J1, J2 değil ({hb.get('final')})"]
    try:
        story = heli_story(hb["geo"], hb["people"], hb["mid"], hb["vehicle"], hb["final"])
        prompt = heli_prompt(hb["geo"], hb["people"], hb["mid"], hb["vehicle"], hb["final"], hb["follow"])
    except es.StructureError as e:
        return [str(e)]
    out = []
    if info.get("style_suffix") != heli_tail(hb["follow"]):
        out.append("stil eki Yaklaşma (helikopter) kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    for bad in ("Full action", "Until the last frame", "helicopter's", "turns slightly to follow"):
        if bad in text:
            out.append(f"bu modda olmayan ifade var: {bad}")
    out += heli_camera_issues(text, hb["geo"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HELI_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HELI_MAX_WORDS})")
    if len(text) > HELI_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HELI_MAX_CHARS})")
    return out


# ── ⭐ Hit kalıbı · Yaklaşma (hortum) (14 Kas 2026, Bahadır) ──────────────────────────────────────────────────────────
# Kaynak: kanal rekoru "It came off the sea and straight into the harbor town" (1 Kas paylaşımı, 10M+). Üretim 31 Eki
# 09:52, coastal_tornado_landfall, C1+E1, pencere kadrajı, pickup truck. Hit prompt'unun kamera/kadraj/stil cümleleri
# neredeyse birebir; açılış, O1 ve F1 hit'in kendi sahneleri. Diğer Yaklaşma modlarının yapısı: GPT yok, hikâye tamamen
# koddan, zaman etiketleri VAR. "Hortum karaya vurur" normal yolu (KİLİTLİ) değişmez. Kayıt O*+F* (olay bazlı; normal
# karaya vurur havuzu C*/E*). Coğrafya G1-G6 (son 3, Türkiye yok, G3 tohum: ilk üretimde G3 gelmez), araç bu modun
# kendi havuzundan (son 2), kişi 3/5, orta/final LRU son 1, yasak çift yok. Araç savurma (O1/O2) bu modda serbest.
HORTUM_MODE_LABEL = "⭐ Hit kalıbı · Yaklaşma (hortum)"
HORTUM_BUTTON_LABEL = "⭐ Hit kalıbı · Yaklaşma"
HORTUM_EVENTS = (es.LANDFALL,)
HORTUM_MAX_WORDS = 230
HORTUM_MAX_CHARS = 1400
HORTUM_GEO_BLOCK = 3
HORTUM_GEO_SEED = ("G3",)          # ilk üretimde G3 gelmez (rekor videoya en çok benzeyen)
HORTUM_VEHICLE_BLOCK = 2
HORTUM_MID_BLOCK = 1
HORTUM_FINAL_BLOCK = 1
YAKLASMA_HORTUM = {
    # 15 Kas 2026, Bahadır: her coğrafyanın kendi yer metni (place) ve SAHNE cümlesi (scene; stil ekinde kamera
    # cümlesinin hemen arkasında). Eski yer metinleri HORTUM_PASIF G1_V1-G6_V1.
    "geos": {
        "G1": {"name": "Norveç",
               "place": "a Norwegian fishing harbor of red wooden boathouses and white wooden houses",
               "scene": "Setting: red wooden boathouses on stilts along a fjord quay, white wooden houses and steep "
                        "green mountains behind."},
        "G2": {"name": "İtalya", "place": "an Italian harbor town of pastel houses climbing the hillside",
               "scene": "Setting: tall pastel houses with green shutters stacked up a steep hillside above a small "
                        "stone harbor."},
        "G3": {"name": "İrlanda", "place": "an Irish harbor town of painted terraced houses",
               "scene": "Setting: painted two-storey terraced houses with slate roofs along a stone harbor wall, a "
                        "grey Atlantic sea."},
        "G4": {"name": "Danimarka", "place": "a Danish harbor town of brick canal houses",
               "scene": "Setting: narrow brick houses with steep tiled roofs along a canal quay with old wooden "
                        "boats."},
        "G5": {"name": "Brezilya", "place": "a Brazilian harbor town of colonial houses",
               "scene": "Setting: low whitewashed colonial houses with blue and yellow trim, a cobblestone seafront "
                        "street, palm trees and fishing boats."},
        "G6": {"name": "Hindistan", "place": "an Indian harbor town of Portuguese-style houses",
               "scene": "Setting: weathered Portuguese-style houses with balconies and flat roofs, a seafront road, "
                        "wooden fishing boats pulled up on the shore."},
    },
    "opening": "The tornado makes landfall from the sea at {place}, crosses the seafront road and flips a parked car "
               "onto its side, then heads up the street toward the camera.",
    "people": {3: "Three people run away from the tornado.",
               5: "Five people run away from the tornado."},
    "vehicles": ("pickup truck", "delivery van", "SUV"),
    # 15 Kas: aktif ortalar O1 (yeni: araç havaya) + O2; ikisinde de araç var. Eski O1 ve O3 HORTUM_PASIF (O1_V1, O3_V1)
    # 3 Ara 2026, Bahadır (araç kuralı, madde 1): O1 ("spins it through the air") PASİF, HORTUM_PASIF O1_V2. Aktif yalnız O2
    "mids": {
        "O2": "The tornado lifts the {vehicle} off the quay and hurls it, in one piece, into the harbor water.",
    },
    # 15 Kas: F1/F2'den "colorful" çıktı (eskiler HORTUM_PASIF F1_V1, F2_V1)
    "finals": {
        "F1": "Right across from the window, the tornado tears the roof off a house, the pieces flying past the camera.",
        "F2": "Right across from the window, the tornado rips the whole front wall off a house, furniture swirling up "
              "into the funnel.",
        "F3": "Right below the window, the tornado hits the row of houses, roofs and balconies peeling off one after "
              "another.",
    },
    "vehicle_mids": ("O2",),   # 3 Ara: O1 pasif
    "camera": "the camera stays fixed, tilting only slightly",
    # 15 Kas: sabit "Setting: ..." cümlesi çıktı (HORTUM_PASIF STIL_V1); {scene} = seçilen coğrafyanın sahne cümlesi
    "tail": ("Handheld footage filmed through an open upper-floor window across from the harbor street, high vantage; "
             "slight hand shake, the camera stays fixed, tilting only slightly, never descending, the tornado always "
             "in frame, the open window frame at one side; one continuous shot, no zoom, no cuts, no person or face "
             "close to the camera. {scene} All people are ordinary civilians in everyday clothes, no hazmat suits, "
             "natural light, never CGI. Everything moves in real time, never in slow motion, people run at full "
             "speed."),
}
# Pasif kayıt (15 Kas 2026, Bahadır): 15 Kas üretimlerinde sabit sahne cümlesi her ülkede aynı renkli liman evlerini
# çizdirdi, O3 kadrajı tekne havuzuna kilitledi (İtalya 4/10), O1 (kaldırıma itme) iki üretimde de çizilmedi.
# Bu metinler hiçbir üretimde seçilmez.
HORTUM_PASIF = {
    "G1_V1": "a Norwegian harbor town of colorful wooden fishing houses",
    "G2_V1": "an Italian harbor town of pastel houses climbing the hillside",
    "G3_V1": "an Irish harbor town of colorful terraced houses",
    "G4_V1": "a Danish harbor town of colorful canal houses",
    "G5_V1": "a Brazilian harbor town of colorful colonial houses",
    "G6_V1": "an Indian harbor town of colorful Portuguese-style houses",
    "STIL_V1": "Setting: colorful houses along a stone quay with small sailboats.",
    "O1_V1": "The tornado shoves the {vehicle} sideways across the street and slams it into the far curb.",
    "O3_V1": "The tornado rips the moored sailboats out of the water and flings them onto the quay.",
    # 3 Ara 2026 (araç kuralı): 15 Kas O1 ("spins it through the air")
    "O1_V2": "The tornado lifts the {vehicle} off the street, spins it through the air and smashes it down onto the "
             "quay.",
    "F1_V1": "Right across from the window, the tornado tears the roof off a colorful house, the pieces flying past "
             "the camera.",
    "F2_V1": "Right across from the window, the tornado rips the whole front wall off a colorful house, furniture "
             "swirling up into the funnel.",
}
HORTUM_O2_WARNING = "⚠️ Araç savurma ortası (O2): videoda aracın tek parça kalıp kalmadığını kontrol et."  # pasif (15 Kas (2) öncesi)
# 15 Kas (2): yeni O1 de aracı havaya kaldırıyor; uyarı O1 ve O2'de (prompt metni değişmedi)
HORTUM_VEHICLE_WARNING = "⚠️ Araç ortası: videoda aracın tek parça kalıp kalmadığını kontrol et."
HORTUM_WARNING_MIDS = ("O2",)   # 3 Ara: O1 pasif
HORTUM_REQUIRED = ("high vantage", "open upper-floor window")
HORTUM_FORBIDDEN = ("colorful houses along a stone quay", "Full action", "Until the last frame")
_HT = YAKLASMA_HORTUM
_HORTUM_GEO_MEMORY: list[str] = []
_HORTUM_VEHICLE_MEMORY: list[str] = []


def hortum_is_active(event: str | None) -> bool:
    return event in HORTUM_EVENTS


def hortum_camera_text(follow: bool | None = None) -> str:
    return _HT["camera"]


def hortum_scene(geo: str) -> str:
    return _HT["geos"][geo]["scene"]


def hortum_tail(geo: str, follow: bool | None = None) -> str:
    """15 Kas: stil eki coğrafyaya bağlı (kamera cümlesinin hemen arkasında seçilen coğrafyanın sahne cümlesi)."""
    return _HT["tail"].format(scene=hortum_scene(geo))


def hortum_opening(geo: str) -> str:
    return _HT["opening"].format(place=_HT["geos"][geo]["place"])


def hortum_people(n: int) -> str:
    if n not in _HT["people"]:
        raise es.StructureError(f"{HORTUM_MODE_LABEL}: kişi sayısı 3 ya da 5 olmalı ({n})")
    return _HT["people"][n]


def hortum_mid(mid: str, vehicle: str | None) -> str:
    if mid not in _HT["mids"]:
        raise es.StructureError(f"{HORTUM_MODE_LABEL}: {mid} bu modda yok (orta O2; 3 Ara: O1 pasif)")
    if mid in _HT["vehicle_mids"] and vehicle not in _HT["vehicles"]:
        raise es.StructureError(f"{HORTUM_MODE_LABEL}: {mid} için araç yok ({vehicle})")
    return _HT["mids"][mid].format(vehicle=vehicle or "")


def hortum_final(final: str) -> str:
    if final not in _HT["finals"]:
        raise es.StructureError(f"{HORTUM_MODE_LABEL}: {final} bu modda yok (final F1, F2, F3)")
    return _HT["finals"][final]


def hortum_story(geo: str, people: int, mid: str, vehicle: str | None, final: str) -> str:
    """Sıra: açılış + insan + orta + final (aksiyon / "Until the last frame" cümlesi yok)."""
    a, b, c = es.SLICE_LABELS
    return (f"{a}: {hortum_opening(geo)} {hortum_people(people)} {b}: {hortum_mid(mid, vehicle)} "
            f"{c}: {hortum_final(final)}")


def hortum_prompt(geo: str, people: int, mid: str, vehicle: str | None, final: str, follow: bool | None = None) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(hortum_story(geo, people, mid, vehicle, final), hortum_tail(geo, follow))


def hortum_tags(history: list[str]) -> list[str]:
    return [t for t in es.beat_history(es.LANDFALL, history or []) if re.fullmatch(r"O\d+\+F\d+", t)]


def hortum_choose_mid(history: list[str], rng=None) -> str:
    return _block_pick(list(_HT["mids"]), [t.split("+")[0] for t in hortum_tags(history)], HORTUM_MID_BLOCK, rng)


def hortum_choose_final(history: list[str], rng=None) -> str:
    return _block_pick(list(_HT["finals"]), [t.split("+")[1] for t in hortum_tags(history)], HORTUM_FINAL_BLOCK, rng)


def hortum_axes_history(records: list | None, key: str) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == es.LANDFALL and axes.get("mod") == "hortum_yaklasma"
                and axes.get(key)):
            out.append(axes[key])
    return out


# 16 Ara 2026 (Aşama 3c, Bahadır): Hindistan coğrafyalarının hepsi pasif (metni duruyor, seçilmez)
HINDISTAN_PASIF = "16 Ara (3c): Hindistan coğrafyalarının hepsi pasif"
HORTUM_GEOS_PASIF = {"G6": HINDISTAN_PASIF}
CADDE_GEOS_PASIF = {"G6": HINDISTAN_PASIF}
DONMA_GEOS_PASIF = {"G6": HINDISTAN_PASIF}


def hortum_choose_geo(used: list[str] | None = None, rng=None) -> str:
    seen = list(HORTUM_GEO_SEED) + list(_HORTUM_GEO_MEMORY if used is None else used)
    return _block_pick([g for g in _HT["geos"] if g not in HORTUM_GEOS_PASIF], seen, HORTUM_GEO_BLOCK, rng)


def hortum_choose_vehicle(used: list[str] | None = None, rng=None) -> str:
    return _block_pick(list(_HT["vehicles"]), list(_HORTUM_VEHICLE_MEMORY if used is None else used),
                       HORTUM_VEHICLE_BLOCK, rng)


def hortum_lines(tb: dict) -> str:
    text = tb["prompt"]
    lines = [
        f"Mod: {HORTUM_MODE_LABEL}",
        f"Coğrafya: {tb['geo']} {_HT['geos'][tb['geo']]['name']}",
        f"Sahne: «{hortum_scene(tb['geo'])}»",   # 15 Kas: seçilen coğrafyanın sahne cümlesi
        f"Araç: {tb['vehicle']}" + ("" if tb["mid"] in _HT["vehicle_mids"] else " (bu ortada araç yok)"),
        f"Orta (4-9s): {tb['mid']} «{hortum_mid(tb['mid'], tb['vehicle'])}»",
        f"Final (9-15s): {tb['final']} «{hortum_final(tb['final'])}»",
        "Kamera: sabit (hafifçe eğilir, açık üst kat penceresi)",
        f"Kelime: {len(text.split())} (en fazla {HORTUM_MAX_WORDS}) · karakter: {len(text)} (en fazla {HORTUM_MAX_CHARS})",
    ]
    if tb["mid"] in HORTUM_WARNING_MIDS:
        lines.append(HORTUM_VEHICLE_WARNING)
    return "\n".join(lines)


def _hortum_axes(js, tag: str, geo: str, vehicle: str | None, people: int):
    import json
    try:
        data = json.loads(js)
    except (TypeError, ValueError):
        return js
    if isinstance(data.get("axes"), dict):
        data["axes"].update({"beats": tag, "mod": "hortum_yaklasma", "cografya": geo, "arac": vehicle,
                             "vehicle": vehicle, "people": people})
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def hortum_apply(scene: dict, history: list[str] | None = None, rng=None, follow: bool | None = None,
                 geo_used: list[str] | None = None, vehicle_used: list[str] | None = None) -> dict:
    """Normal hattın kurduğu "hortum karaya vurur" sahnesinden (kayıt aynı) Yaklaşma (hortum) prompt'unu kurar.
    Coğrafya G1-G6 (son 3 elenir, G3 tohum), araç (son 2), orta O2 (3 Ara: O1 pasif), final F1-F3 (son 1), kişi 3/5.
    15 Kas: iki ortada da araç var, araç geçmişi her üretimde ilerler.
    structure["hortum_yaklasma"] Kie öncesi son denetimin (submit_issues) ve yeniden yazımın kaynağıdır."""
    import random
    event = scene["event"]
    st = scene.get("structure") or {}
    spec = st.get("spec")
    if not hortum_is_active(event) or not spec:
        raise es.StructureError(f"{HORTUM_MODE_LABEL} kurulamadı: {event}")
    follow = False   # kamera sabit, sadece hafifçe eğilir (stil eki birebir)
    r = rng or random
    geo = hortum_choose_geo(geo_used, r)
    vehicle = hortum_choose_vehicle(vehicle_used, r)
    people = r.choice((3, 5))
    mid = hortum_choose_mid(history or [], r)
    final = hortum_choose_final(history or [], r)
    old_tag, new_tag = es.beat_tag(spec["beat_2"], spec["beat_3"]), es.beat_tag(mid, final)
    with es._BEAT_LOCK:   # seçim anı hafızası: atılan C*+E* yerine bu üretimin gerçek çifti
        mem = es._BEAT_MEMORY.get(event, [])
        if mem and mem[-1] == old_tag:
            mem[-1] = new_tag
    has_vehicle = mid in _HT["vehicle_mids"]
    # araç hafızası sadece aracın gerçekten prompt'a girdiği ortada (O1/O2) ilerler (Notion "arac" ile aynı)
    for m, v in ((_HORTUM_GEO_MEMORY, geo), (_HORTUM_VEHICLE_MEMORY, vehicle if has_vehicle else None)):
        if v is not None:
            m.append(v)
            del m[:-12]
    story = hortum_story(geo, people, mid, vehicle, final)
    tail = hortum_tail(geo, follow)
    prompt = hortum_prompt(geo, people, mid, vehicle, final, follow)
    tb = {"event": event, "geo": geo, "people": people, "vehicle": vehicle, "mid": mid, "final": final,
          "follow": follow, "story": story, "suffix": tail, "prompt": prompt}
    tb["lines"] = hortum_lines(tb)
    problems = hortum_issues({**st, "hortum_yaklasma": tb}, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{HORTUM_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = scene.get("combo_key", "")
    if f"#{old_tag}|" in combo:
        combo = combo.replace(f"#{old_tag}|", f"#{new_tag}|")
    name = _HT["geos"][geo]["name"]
    mid_text, final_text = hortum_mid(mid, vehicle), hortum_final(final)
    cap_info = {**(st.get("caption_info") or {}), "opening": hortum_opening(geo), "people": people,
                "beat_2": mid_text[:-1], "beat_3": final_text[:-1]}
    structure = {**st, "hortum_yaklasma": tb, "caption_info": cap_info,
                 "environment": f"Coğrafya: {geo} {name} · kamera = {HORTUM_MODE_LABEL} (open upper-floor window "
                                "across from the harbor street, high vantage, sabit)",
                 "story_source": f"Hikâye: kod (birebir) · {HORTUM_MODE_LABEL}"}
    if st.get("axes_json"):
        structure["axes_json"] = _hortum_axes(st["axes_json"], new_tag, geo, vehicle if has_vehicle else None, people)
    plain = " ".join([hortum_opening(geo), hortum_people(people), mid_text, final_text])
    trace, axes_line = mode_display(
        scene, structure, mode=HORTUM_MODE_LABEL, camera=f"sabit ({hortum_camera_text(follow)}); open upper-floor "
        "window across from the harbor street, high vantage, open window frame at one side",
        opening=hortum_opening(geo), mid=(mid, mid_text), final=(final, final_text), plain=plain,
        vehicle=vehicle if has_vehicle else f"{vehicle} (bu ortada araç yok)",
        spot="Open upper-floor window across from the harbor street (Yaklaşma kalıbı)",
        weather="yok (stil ekinde natural light)",
        axes={"coğrafya": f"{geo} {name}", "araç": vehicle if has_vehicle else "yok",
              "kişi": people, "orta": mid, "final": final, "kamera modu": "sabit"},
        repeat=f"coğrafya son {HORTUM_GEO_BLOCK} elendi (G3 tohum) · araç son {HORTUM_VEHICLE_BLOCK} · orta son "
               f"{HORTUM_MID_BLOCK} · final son {HORTUM_FINAL_BLOCK} (yasak çift yok)")
    # normal hattın ortam etiketi ve görünümü prompt'ta yok: gösterilmez
    trace = {**trace, "mode": "hortum_yaklasma", "cografya": geo, "count_range": [3, 5], "view": None,
             "view_source": None, "fire_env_label_short": None}
    structure["axes_line"] = axes_line
    out = {**scene, "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt,
           "combo_key": combo, "structure": structure, "trace": trace}
    if scene.get("axes_json"):
        out["axes_json"] = _hortum_axes(scene["axes_json"], new_tag, geo, vehicle if has_vehicle else None, people)
    return out


def hortum_camera_issues(text: str, geo: str | None = None) -> list[str]:
    """Kie öncesi son kontrol: "high vantage", "open upper-floor window", G1-G6'dan birinin place metni ve aynı
    coğrafyanın sahne cümlesi var; eski sabit sahne ("colorful houses along a stone quay"), "Full action" ve
    "Until the last frame" yok. İhlal = gönderilmez."""
    out = []
    for need in HORTUM_REQUIRED:
        if need not in text:
            out.append(f'"{need}" eksik')
    places = [g for g, v in _HT["geos"].items() if v["place"] in text]
    if not places:
        out.append("G1-G6 yer metni yok")
    elif geo is not None and places != [geo]:
        out.append(f"yer metni seçilen coğrafya değil ({geo}: {places})")
    scenes = [g for g, v in _HT["geos"].items() if v["scene"] in text]   # 15 Kas: coğrafyanın sahne cümlesi
    if not scenes:
        out.append("G1-G6 sahne cümlesi yok")
    elif geo is not None and scenes != [geo]:
        out.append(f"sahne cümlesi seçilen coğrafya değil ({geo}: {scenes})")
    for bad in HORTUM_FORBIDDEN:
        if bad in text:
            out.append(f"bu modda olmayan ifade var: {bad}")
    return out


def hortum_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin bu kalıpla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure["hortum_yaklasma"]
    if tb.get("geo") not in _HT["geos"]:
        return [f"coğrafya G1-G6 değil ({tb.get('geo')})"]
    if tb.get("mid") not in _HT["mids"]:
        return [f"orta O1, O2 değil ({tb.get('mid')})"]
    if tb.get("final") not in _HT["finals"]:
        return [f"final F1, F2, F3 değil ({tb.get('final')})"]
    try:
        story = hortum_story(tb["geo"], tb["people"], tb["mid"], tb["vehicle"], tb["final"])
        prompt = hortum_prompt(tb["geo"], tb["people"], tb["mid"], tb["vehicle"], tb["final"], tb["follow"])
    except es.StructureError as e:
        return [str(e)]
    out = []
    if info.get("style_suffix") != hortum_tail(tb["geo"], tb["follow"]):
        out.append("stil eki Yaklaşma (hortum) kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += hortum_camera_issues(text, tb["geo"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HORTUM_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HORTUM_MAX_WORDS})")
    if len(text) > HORTUM_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HORTUM_MAX_CHARS})")
    return out


# ── ⭐ Hit kalıbı · Yaklaşma (cadde) (15 Kas 2026, Bahadır) ───────────────────────────────────────────────────────────
# Kaynak: 17 Eki hit'i (1,2M; "Hortum sahil caddesini süpürür", Onay P6+Q3, beyaz minibüs, yüksek cam korkuluklu
# balkon). YAKLASMA_HORTUM ile aynı düzen: GPT yok, hikâye tamamen koddan, zaman etiketleri VAR. "Hortum sahil caddesini
# süpürür" normal yolu değişmez. Kayıt O*+F* (olay bazlı; normal cadde havuzu P*/Q*). Coğrafya G1-G6 (son 3, G1 tohum:
# ilk 3 üretimde G1 gelmez), araç bu modun kendi havuzundan (son 2), kişi 3/5, orta/final LRU son 1, yasak çift yok.
# İki ortada da araç var (araç savurma bu modda serbest).
# 15 Kas (3), Bahadır: mod hit'ten çok uzaklaştı (200 kelime, geniş açı, uzun kamera kuralları, "the sea at its end");
# 15 Kas Meksika üretiminde hortum ilk 6 sn caddenin ucunda kaldı, video 2/10. Hit'in kendi Kie prompt'una dönüldü,
# metin birebir, 4 değişiklik: coğrafya kelimesi, park halindeki araç + hurda, kameraya yakın final, "pans to follow"
# yerine hafif takip. "eye level, normal lens" hit'in ifadesi (normal lens hortumu büyük ve yakın gösterir), bu modda
# serbest. Kişi 5/6 (hit'in cümlesi). Önceki metinlerin hepsi CADDE_PASIF (_V2).
CADDE_MODE_LABEL = "⭐ Hit kalıbı · Yaklaşma (cadde)"
CADDE_BUTTON_LABEL = "⭐ Hit kalıbı · Yaklaşma"
CADDE_EVENTS = (es.AVENUE,)
CADDE_MAX_WORDS = 230
CADDE_MAX_CHARS = 1400
CADDE_GEO_BLOCK = 3
CADDE_GEO_SEED = ("G1",)           # G1 başlangıçta "kullanıldı": ilk 3 üretimde G1 gelmez
CADDE_VEHICLE_BLOCK = 2
CADDE_MID_BLOCK = 1
CADDE_FINAL_BLOCK = 1
YAKLASMA_CADDE = {
    "geos": {
        "G1": {"name": "ABD", "place": "a Californian beach town"},
        "G2": {"name": "Brezilya", "place": "a Brazilian beach city with wavy mosaic sidewalks"},
        # 15 Kas (2): alçak ölçek (eski G3/G5/G6 yer metinleri CADDE_PASIF G3_V1, G5_V1, G6_V1)
        "G3": {"name": "Avustralya", "place": "an Australian beach town of low-rise surf shops and cafes"},
        "G4": {"name": "Meksika", "place": "a Mexican beach town of colorful low buildings"},
        "G5": {"name": "İspanya", "place": "a Spanish seaside town of low whitewashed houses"},
        "G6": {"name": "Hindistan", "place": "an Indian seaside town of low pastel buildings"},
    },
    # 15 Kas (3): hit'in metni (eski açılış, insan, orta, final, stil eki CADDE_PASIF *_V2)
    "opening": "A violent tornado sweeps down a palm-lined coastal avenue of {place}, hurling signs, branches and "
               "debris along the road.",
    "people": {5: "Five people scramble in a panic, sprinting down the sidewalk to escape its furious path.",
               6: "Six people scramble in a panic, sprinting down the sidewalk to escape its furious path."},
    "vehicles": ("white van", "pickup truck", "SUV"),
    "mids": {
        "O1": "The tornado lifts a parked {vehicle} skyward, spinning it wildly before it crashes, wrecked, onto the "
              "avenue.",
        "O2": "The tornado flips a parked {vehicle} and sends it rolling over and over down the avenue until it stops, "
              "crushed, on its roof.",
    },
    "finals": {
        "F1": "Right across the street, the tornado tears the roof off a building, the pieces flying past the camera.",
        "F2": "Right across the street, the tornado rips the balconies and front wall off a building, debris flying "
              "past the camera.",
        "F3": "Right below the balcony, the tornado rips the palm trees out by the roots and hurls them past the "
              "camera.",
    },
    "vehicle_mids": ("O1", "O2"),
    "camera": "the camera follows the tornado only slightly, keeping the avenue in frame",
    # 15 Kas (3): hit'in eki birebir, sadece "pans to follow" yerine hafif takip
    "tail": ("Handheld footage shot by a person standing on a high balcony across the street, overlooking the avenue, "
             "eye level, normal lens; slight hand shake, the camera follows the tornado only slightly, keeping the "
             "avenue in frame; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; "
             "emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or "
             "CGI; no white hazmat suits."),
}
# 15 Kas (2), Bahadır: ilk cadde üretimi (İspanya, O1+F2) 6/10. "white apartment blocks", "high-rise hotels", "high
# balcony", "wide avenue" kamerayı 10. kata çıkardı; savrulan minibüs yere inip yoluna devam etti. Eski metinler pasif.
CADDE_PASIF = {
    "G3_V1": "an Australian beach city lined with high-rise hotels",
    "G5_V1": "a Spanish seaside town of white apartment blocks",
    "G6_V1": "an Indian seaside city of pastel apartment blocks",
    "O1_V1": "The tornado sweeps the {vehicle} up into the air, spins it, and crashes it down across the avenue.",
    "O2_V1": "The tornado flips the {vehicle} and sends it rolling over and over down the avenue toward the camera.",
    "F1_V1": "Right across from the balcony, the tornado tears the roof off an apartment building, the pieces flying "
             "past the camera.",
    "F2_V1": "Right across from the balcony, the tornado rips the balconies and front wall off an apartment building, "
             "debris flying past the camera.",
    "STIL_V1": ("Handheld footage shot from a high balcony with a glass railing across the avenue, high vantage; "
                "slight hand shake, the camera stays fixed, tilting only slightly, never descending, the tornado "
                "always in frame, the glass railing in the foreground; one continuous shot, no zoom, no cuts, no "
                "person or face close to the camera. Setting: a wide palm-lined avenue with parked cars and the sea "
                "at its end. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light "
                "under grey storm clouds, never CGI. Everything moves in real time, never in slow motion, people run "
                "at full speed."),
    "KAMERA_SATIRI_V1": "Kamera: sabit (hafifçe eğilir, cam korkuluklu yüksek balkon)",
    # 15 Kas (3): hit prompt'una dönüş; 15 Kas (2) metinlerinin hepsi (açılış, insan 3/5 ve F3 ilk sürümden beri aynıydı)
    "ACILIS_V2": "A violent tornado sweeps down a palm-lined coastal avenue of {place}, hurling signs, branches and "
                 "debris along the road, and heads straight toward the camera.",
    "INSAN_3_V2": "Three people sprint along the sidewalk toward the camera, fleeing the tornado.",
    "INSAN_5_V2": "Five people sprint along the sidewalk toward the camera, fleeing the tornado.",
    "O1_V2": "The tornado sweeps a parked {vehicle} up into the air, spins it, and slams it down on its roof across "
             "the avenue, where it stays wrecked.",
    "O2_V2": "The tornado flips a parked {vehicle} and sends it rolling over and over down the avenue toward the "
             "camera until it stops, crushed, on its side.",
    "F1_V2": "Right across from the balcony, the tornado tears the roof off the building across the street, the "
             "pieces flying past the camera.",
    "F2_V2": "Right across from the balcony, the tornado rips the balconies and front wall off the building across "
             "the street, debris flying past the camera.",
    "F3_V2": "Right below the balcony, the tornado rips the palm trees out by the roots and hurls them past the "
             "camera.",
    "KAMERA_V2": "the camera stays fixed, tilting only slightly",
    "STIL_V2": ("Handheld footage shot from a third-floor balcony with a glass railing across the avenue, high "
                "vantage; slight hand shake, the camera stays fixed, tilting only slightly, never descending, the "
                "tornado always in frame, the glass railing in the foreground; one continuous shot, no zoom, no cuts, "
                "no person or face close to the camera. Setting: a two-lane palm-lined avenue with cars parked on both "
                "sides, low-rise buildings, the sea at its end. All people are ordinary civilians in everyday clothes, "
                "no hazmat suits, natural light under grey storm clouds, never CGI. Everything moves in real time, "
                "never in slow motion, people run at full speed."),
    "KAMERA_SATIRI_V2": "Kamera: sabit (hafifçe eğilir, cam korkuluklu 3. kat balkon)",
    "ZORUNLU_V2": ("high vantage", "glass railing", "third-floor balcony", "a parked"),
    "YASAK_V2": ("pans to follow", "eye level", "Full action", "Until the last frame", "high-rise", "apartment block",
                 "wide palm-lined avenue"),
}
CADDE_CAMERA_LINE = "Kamera: hit kamerası (yüksek balkon, normal lens, hafif takip)"
CADDE_VEHICLE_WARNING = "⚠️ Araç ortası: videoda aracın tek parça kalıp kalmadığını kontrol et."
# 15 Kas (3): "eye level" bu modda serbest (hit'in ifadesi); diğer modların yasakları aynı
CADDE_REQUIRED = ("high balcony across the street", "normal lens", "a parked")
CADDE_FORBIDDEN = ("pans to follow", "third-floor", "glass railing", "the sea at its end", "Full action",
                   "Until the last frame")
_CD = YAKLASMA_CADDE
_CADDE_GEO_MEMORY: list[str] = []
_CADDE_VEHICLE_MEMORY: list[str] = []


def cadde_is_active(event: str | None) -> bool:
    return event in CADDE_EVENTS


def cadde_camera_text(follow: bool | None = None) -> str:
    return _CD["camera"]


def cadde_tail(follow: bool | None = None) -> str:
    return _CD["tail"]


def cadde_opening(geo: str) -> str:
    return _CD["opening"].format(place=_CD["geos"][geo]["place"])


def cadde_people(n: int) -> str:
    if n not in _CD["people"]:
        raise es.StructureError(f"{CADDE_MODE_LABEL}: kişi sayısı 5 ya da 6 olmalı ({n})")
    return _CD["people"][n]


def cadde_mid(mid: str, vehicle: str | None) -> str:
    if mid not in _CD["mids"]:
        raise es.StructureError(f"{CADDE_MODE_LABEL}: {mid} bu modda yok (orta O1, O2)")
    if mid in _CD["vehicle_mids"] and vehicle not in _CD["vehicles"]:
        raise es.StructureError(f"{CADDE_MODE_LABEL}: {mid} için araç yok ({vehicle})")
    return _CD["mids"][mid].format(vehicle=vehicle or "")


def cadde_final(final: str) -> str:
    if final not in _CD["finals"]:
        raise es.StructureError(f"{CADDE_MODE_LABEL}: {final} bu modda yok (final F1, F2, F3)")
    return _CD["finals"][final]


def cadde_story(geo: str, people: int, mid: str, vehicle: str | None, final: str) -> str:
    """Sıra: açılış + insan + orta + final (aksiyon / "Until the last frame" cümlesi yok)."""
    a, b, c = es.SLICE_LABELS
    return (f"{a}: {cadde_opening(geo)} {cadde_people(people)} {b}: {cadde_mid(mid, vehicle)} "
            f"{c}: {cadde_final(final)}")


def cadde_prompt(geo: str, people: int, mid: str, vehicle: str | None, final: str, follow: bool | None = None) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(cadde_story(geo, people, mid, vehicle, final), cadde_tail(follow))


def cadde_tags(history: list[str]) -> list[str]:
    return [t for t in es.beat_history(es.AVENUE, history or []) if re.fullmatch(r"O\d+\+F\d+", t)]


def cadde_choose_mid(history: list[str], rng=None) -> str:
    return _block_pick(list(_CD["mids"]), [t.split("+")[0] for t in cadde_tags(history)], CADDE_MID_BLOCK, rng)


def cadde_choose_final(history: list[str], rng=None) -> str:
    return _block_pick(list(_CD["finals"]), [t.split("+")[1] for t in cadde_tags(history)], CADDE_FINAL_BLOCK, rng)


def cadde_axes_history(records: list | None, key: str) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == es.AVENUE and axes.get("mod") == "cadde_yaklasma"
                and axes.get(key)):
            out.append(axes[key])
    return out


def cadde_choose_geo(used: list[str] | None = None, rng=None) -> str:
    seen = list(CADDE_GEO_SEED) + list(_CADDE_GEO_MEMORY if used is None else used)
    return _block_pick([g for g in _CD["geos"] if g not in CADDE_GEOS_PASIF], seen, CADDE_GEO_BLOCK, rng)


def cadde_choose_vehicle(used: list[str] | None = None, rng=None) -> str:
    return _block_pick(list(_CD["vehicles"]), list(_CADDE_VEHICLE_MEMORY if used is None else used),
                       CADDE_VEHICLE_BLOCK, rng)


def cadde_lines(tb: dict) -> str:
    text = tb["prompt"]
    lines = [
        f"Mod: {CADDE_MODE_LABEL}",
        f"Coğrafya: {tb['geo']} {_CD['geos'][tb['geo']]['name']}",
        f"Araç: {tb['vehicle']}" + ("" if tb["mid"] in _CD["vehicle_mids"] else " (bu ortada araç yok)"),
        f"Orta (4-9s): {tb['mid']} «{cadde_mid(tb['mid'], tb['vehicle'])}»",
        f"Final (9-15s): {tb['final']} «{cadde_final(tb['final'])}»",
        f"Kişi: {tb['people']}",
        CADDE_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {CADDE_MAX_WORDS}) · karakter: {len(text)} (en fazla {CADDE_MAX_CHARS})",
    ]
    if tb["mid"] in _CD["vehicle_mids"]:
        lines.append(CADDE_VEHICLE_WARNING)
    return "\n".join(lines)


def _cadde_axes(js, tag: str, geo: str, vehicle: str | None, people: int):
    import json
    try:
        data = json.loads(js)
    except (TypeError, ValueError):
        return js
    if isinstance(data.get("axes"), dict):
        data["axes"].update({"beats": tag, "mod": "cadde_yaklasma", "cografya": geo, "arac": vehicle,
                             "vehicle": vehicle, "people": people})
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def cadde_apply(scene: dict, history: list[str] | None = None, rng=None, follow: bool | None = None,
                geo_used: list[str] | None = None, vehicle_used: list[str] | None = None) -> dict:
    """Normal hattın kurduğu "hortum sahil caddesini süpürür" sahnesinden (kayıt aynı) Yaklaşma (cadde) prompt'unu
    kurar. Coğrafya G1-G6 (son 3 elenir, G1 tohum), araç (son 2), orta O1-O2 (son 1), final F1-F3 (son 1), kişi 5/6.
    structure["cadde_yaklasma"] Kie öncesi son denetimin (submit_issues) ve yeniden yazımın kaynağıdır."""
    import random
    event = scene["event"]
    st = scene.get("structure") or {}
    spec = st.get("spec")
    if not cadde_is_active(event) or not spec:
        raise es.StructureError(f"{CADDE_MODE_LABEL} kurulamadı: {event}")
    follow = False   # 15 Kas (3): hafif takip stil ekinin içinde (birebir); ayrı takip seçeneği yok
    r = rng or random
    geo = cadde_choose_geo(geo_used, r)
    vehicle = cadde_choose_vehicle(vehicle_used, r)
    people = r.choice((5, 6))
    mid = cadde_choose_mid(history or [], r)
    final = cadde_choose_final(history or [], r)
    old_tag, new_tag = es.beat_tag(spec["beat_2"], spec["beat_3"]), es.beat_tag(mid, final)
    with es._BEAT_LOCK:   # seçim anı hafızası: atılan P*+Q* yerine bu üretimin gerçek çifti
        mem = es._BEAT_MEMORY.get(event, [])
        if mem and mem[-1] == old_tag:
            mem[-1] = new_tag
    has_vehicle = mid in _CD["vehicle_mids"]
    for m, v in ((_CADDE_GEO_MEMORY, geo), (_CADDE_VEHICLE_MEMORY, vehicle if has_vehicle else None)):
        if v is not None:
            m.append(v)
            del m[:-12]
    story = cadde_story(geo, people, mid, vehicle, final)
    tail = cadde_tail(follow)
    prompt = cadde_prompt(geo, people, mid, vehicle, final, follow)
    tb = {"event": event, "geo": geo, "people": people, "vehicle": vehicle, "mid": mid, "final": final,
          "follow": follow, "story": story, "suffix": tail, "prompt": prompt}
    tb["lines"] = cadde_lines(tb)
    problems = cadde_issues({**st, "cadde_yaklasma": tb}, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{CADDE_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = scene.get("combo_key", "")
    if f"#{old_tag}|" in combo:
        combo = combo.replace(f"#{old_tag}|", f"#{new_tag}|")
    name = _CD["geos"][geo]["name"]
    mid_text, final_text = cadde_mid(mid, vehicle), cadde_final(final)
    cap_info = {**(st.get("caption_info") or {}), "opening": cadde_opening(geo), "people": people,
                "beat_2": mid_text[:-1], "beat_3": final_text[:-1]}
    structure = {**st, "cadde_yaklasma": tb, "caption_info": cap_info,
                 "environment": f"Coğrafya: {geo} {name} · kamera = {CADDE_MODE_LABEL} (high balcony across the "
                                "street, eye level, normal lens, hafif takip)",
                 "story_source": f"Hikâye: kod (birebir) · {CADDE_MODE_LABEL}"}
    if st.get("axes_json"):
        structure["axes_json"] = _cadde_axes(st["axes_json"], new_tag, geo, vehicle if has_vehicle else None, people)
    plain = " ".join([cadde_opening(geo), cadde_people(people), mid_text, final_text])
    trace, axes_line = mode_display(
        scene, structure, mode=CADDE_MODE_LABEL, camera=f"hit kamerası ({cadde_camera_text(follow)}); high balcony "
        "across the street, overlooking the avenue, eye level, normal lens",
        opening=cadde_opening(geo), mid=(mid, mid_text), final=(final, final_text), plain=plain,
        vehicle=vehicle if has_vehicle else f"{vehicle} (bu ortada araç yok)",
        spot="High balcony across the street, overlooking the avenue (Yaklaşma kalıbı, hit kamerası)",
        weather="yok (stil ekinde raw natural light matching the weather)",
        axes={"coğrafya": f"{geo} {name}", "araç": vehicle if has_vehicle else "yok",
              "kişi": people, "orta": mid, "final": final, "kamera modu": "hafif takip"},
        repeat=f"coğrafya son {CADDE_GEO_BLOCK} elendi (G1 tohum) · araç son {CADDE_VEHICLE_BLOCK} · orta son "
               f"{CADDE_MID_BLOCK} · final son {CADDE_FINAL_BLOCK} (yasak çift yok)")
    # normal hattın ortam etiketi ve görünümü prompt'ta yok: gösterilmez
    trace = {**trace, "mode": "cadde_yaklasma", "cografya": geo, "count_range": [5, 6], "view": None,
             "view_source": None, "fire_env_label_short": None}
    structure["axes_line"] = axes_line
    out = {**scene, "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt,
           "combo_key": combo, "structure": structure, "trace": trace}
    if scene.get("axes_json"):
        out["axes_json"] = _cadde_axes(scene["axes_json"], new_tag, geo, vehicle if has_vehicle else None, people)
    return out


def cadde_camera_issues(text: str, geo: str | None = None) -> list[str]:
    """Kie öncesi son kontrol (15 Kas (3)): CADDE_REQUIRED ("high balcony across the street", "normal lens",
    "a parked") ve seçilen G'nin place metni var; CADDE_FORBIDDEN'dan hiçbiri yok. İhlal = gönderilmez."""
    out = []
    for need in CADDE_REQUIRED:
        if need not in text:
            out.append(f'"{need}" eksik')
    places = [g for g, v in _CD["geos"].items() if v["place"] in text]
    if not places:
        out.append("G1-G6 yer metni yok")
    elif geo is not None and places != [geo]:
        out.append(f"yer metni seçilen coğrafya değil ({geo}: {places})")
    for bad in CADDE_FORBIDDEN:
        if bad in text:
            out.append(f"bu modda olmayan ifade var: {bad}")
    return out


def cadde_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin bu kalıpla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure["cadde_yaklasma"]
    if tb.get("geo") not in _CD["geos"]:
        return [f"coğrafya G1-G6 değil ({tb.get('geo')})"]
    if tb.get("mid") not in _CD["mids"]:
        return [f"orta O1, O2 değil ({tb.get('mid')})"]
    if tb.get("final") not in _CD["finals"]:
        return [f"final F1, F2, F3 değil ({tb.get('final')})"]
    try:
        story = cadde_story(tb["geo"], tb["people"], tb["mid"], tb["vehicle"], tb["final"])
        prompt = cadde_prompt(tb["geo"], tb["people"], tb["mid"], tb["vehicle"], tb["final"], tb["follow"])
    except es.StructureError as e:
        return [str(e)]
    out = []
    if info.get("style_suffix") != cadde_tail(tb["follow"]):
        out.append("stil eki Yaklaşma (cadde) kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += cadde_camera_issues(text, tb["geo"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > CADDE_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {CADDE_MAX_WORDS})")
    if len(text) > CADDE_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {CADDE_MAX_CHARS})")
    return out


# ── ❄️ Donduran fırtına (15 Kas 2026, Bahadır) ─────────────────────────────────────────────────────────────────────────
# Yeni kategori, tek olay: "❄️ Fırtınanın gözü şehri dondurur". İlham: The Day After Tomorrow (şehir merkezi, fırtınanın
# gözü gökyüzünde görünür, geçtiği her şeyi anında dondurur). Karar (15 Kas, Bahadır): insanlar kaçarken donar, sokakta
# köpek de donar, kan yok; Kie reddederse öğrenmiş oluruz. YAKLASMA_CADDE ile aynı düzen (GPT yok, hikâye koddan
# birebir, zaman etiketleri var), ama normal hattın sahnesi YOK: olay yapılandırılmış havuzda değil, sahne tamamen
# burada kurulur (donma_build_scene). Diğer olaylar, kategoriler ve modlar değişmez. Kayıt O*+F* (combo + Eksenler).
# Coğrafya G1-G6 (son 3), araç son 2, orta/final son 1, kişi 5/6, yasak çift yok.
DONMA_MODE_LABEL = "❄️ Donduran fırtına"
DONMA_DOMAIN = "frozen_storm_disasters"          # Combo Key'in ilk parçası (Notion eksen sorgusu bununla)
DONMA_EVENT = "Storm's eye freezes the city"     # Notion "Olay"; normal havuzda (DOMAIN_ATTRIBUTES) yok
DONMA_CATEGORY_LABEL = "❄️ Donduran fırtına"     # Telegram kategori düğmesi
# 3 Ara 2026, Bahadır (son küçük düzeltme, madde 1): kategori düğmesi menüden kalktı (PASİF). Kod, testler ve
# callback'ler yerinde; eski düğme "Geçersiz seçim" döner. Açmak: True
DONMA_MENU_AKTIF = False
# 15 Kas (3): görünen ad değişti (sadece etiket; iç anahtar DONMA_EVENT, LRU ve Notion aynı). Eski: DONMA_PASIF.
DONMA_EVENT_LABEL = "❄️ Buz fırtınası şehri dondurur"   # Telegram olay düğmesi
DONMA_NOTION_CATEGORY = "Donduran fırtına"       # Notion: Eksenler "kategori" (metin) + Paylaşımlar "Kategori"
DONMA_MAX_WORDS = 230
DONMA_MAX_CHARS = 1400
DONMA_GEO_BLOCK = 3
DONMA_VEHICLE_BLOCK = 2
DONMA_MID_BLOCK = 1
DONMA_FINAL_BLOCK = 1
DONMA_SPOT = "high balcony across the street"
DONMA_FIRTINA = {
    "geos": {
        "G1": {"name": "ABD", "place": "a New York avenue of brownstone buildings"},
        "G2": {"name": "Fransa", "place": "a Paris boulevard of cream stone buildings"},
        "G3": {"name": "İngiltere", "place": "a London street of red-brick terraces"},
        "G4": {"name": "Almanya", "place": "a Berlin boulevard lined with linden trees"},
        # 15 Kas (2): G5 kısaldı (eski metin DONMA_PASIF G5_V1)
        "G5": {"name": "Brezilya", "place": "a Rio avenue of palm trees and pastel buildings"},
        "G6": {"name": "Hindistan", "place": "a Mumbai street of old colonial buildings"},
    },
    # 15 Kas (3): 2. sürüm (New York) çok yapay çıktı: "circular hole" bilim kurgu bir göz ve ışık sütunu çizdirdi,
    # buz dalga gibi aktı, insanlar ve köpek donmadan heykel gibi kayarak geldi. Gözden vazgeçildi: tehdit caddeden
    # gelen kar ve buz fırtınası cephesi. Metinler 1. sürüme (Londra) döndü; açılış fırtına cephesi (fıskiye yok),
    # F3 "blizzard". 2. sürüm metinleri DONMA_PASIF *_V2, 1. sürüm *_V1 (pasif). Altın kural: video asla yapay görünmez.
    "opening": "A freezing blizzard front of dense, swirling snow and ice rolls down {place} toward the camera, and "
               "everything it swallows turns white with frost in an instant, trees and parked cars freezing solid.",
    "people": {5: "Five people and a dog sprint toward the camera ahead of it.",
               6: "Six people and a dog sprint toward the camera ahead of it."},
    "vehicles": ("city bus", "taxi", "delivery van"),
    "mids": {
        "O1": "The frost catches the people and the dog mid-stride, freezing them solid into white ice statues, and a "
              "moving {vehicle} freezes white and slides sideways into a lamppost.",
        "O2": "The frost catches the people and the dog mid-stride, freezing them solid into white ice statues, and a "
              "{vehicle} freezes mid-turn and tips over onto its side.",
    },
    "finals": {
        "F1": "Right across the street, the frost climbs the building, its windows bursting white with ice, then ice "
              "races over the balcony railing in front of the camera.",
        "F2": "Right below the balcony, a tree and a row of parked cars freeze solid, the tree splitting with a crack, "
              "and white frost creeps up the railing in front of the camera.",
        "F3": "The blizzard hits the camera's building, ice racing up the facade and over the balcony railing as frost "
              "spreads across the edges of the frame.",
    },
    "vehicle_mids": ("O1", "O2"),
    "camera": "the camera stays fixed, tilting only slightly, the blizzard always in frame",
    "tail": ("Handheld footage shot by a person standing on a high balcony across the street, high vantage, normal "
             "lens; slight hand shake, the camera stays fixed, tilting only slightly, the blizzard always in frame; one "
             "continuous shot, no zoom, no cuts. Everything the frost touches freezes instantly and stays frozen white; "
             "frozen people stand still like statues, no blood, no injuries, no faces close to the camera. Raw natural "
             "light under a dark storm sky, never glossy or CGI. No readable signs or text. Everything moves in real "
             "time, never in slow motion, people run at full speed."),
}
# 15 Kas (2): değişen eski metinler (pasif, hiçbir aktif prompt'ta çıkmaz)
DONMA_PASIF = {
    "G5_V1": "a Rio de Janeiro avenue of palm trees and pastel buildings",
    "OPENING_V1": ("The storm's eye opens in the black sky above {place}, and a wall of white frost races down the "
                   "street toward the camera, freezing a fountain's spray in mid-air."),
    "PEOPLE_V1": {5: "Five people and a dog sprint toward the camera ahead of it.",
                  6: "Six people and a dog sprint toward the camera ahead of it."},
    "O1_V1": ("The frost catches the people and the dog mid-stride, freezing them solid into white ice statues, and a "
              "moving {vehicle} freezes white and slides sideways into a lamppost."),
    "O2_V1": ("The frost catches the people and the dog mid-stride, freezing them solid into white ice statues, and a "
              "{vehicle} freezes mid-turn and tips over onto its side."),
    "F2_V1": ("Right below the balcony, a tree and a row of parked cars freeze solid, the tree splitting with a crack, "
              "and white frost creeps up the railing in front of the camera."),
    "TAIL_V1": ("Handheld footage shot by a person standing on a high balcony across the street, normal lens; slight "
                "hand shake, the camera stays fixed, tilting only slightly, the storm's eye always visible in the sky; "
                "one continuous shot, no zoom, no cuts. Everything the frost touches freezes instantly and stays frozen "
                "white; frozen people stand still like statues, no blood, no injuries, no faces close to the camera. "
                "Raw natural light under a dark storm sky, never glossy or CGI. No readable signs or text. Everything "
                "moves in real time, never in slow motion, people run at full speed."),
    "TAIL_SHORTEN_V1": "No readable signs or text.",
    "WARNING_V1": "⚠️ Donma: insanlar ve köpek kanlı/yaralı değil, buz heykel gibi donmuş mu kontrol et.",
    "REQUIRED_V1": ("storm's eye", "freez", "normal lens", "no blood"),
    "FORBIDDEN_V1": ("pans to follow", "Full action", "Until the last frame", "blood-", "corpse", "dead"),
    # 15 Kas (3): 2. sürüm (New York, göz halka) metinleri, pasif; hiçbir aktif prompt'ta çıkmaz
    "OPENING_V2": ("Above {place}, the storm's eye opens, a vast circular hole in the black clouds with a calm pale sky "
                   "inside the ring, and a wall of white frost races down the street toward the camera, freezing "
                   "everything it passes."),
    "PEOPLE_V2": {5: "Five people and a dog sprint down the middle of the street ahead of it.",
                  6: "Six people and a dog sprint down the middle of the street ahead of it."},
    "O1_V2": ("The frost catches the people and the dog mid-stride, far below the camera, freezing them solid into ice "
              "statues, and a moving {vehicle} freezes white and slides sideways into a lamppost."),
    "O2_V2": ("The frost catches the people and the dog mid-stride, far below the camera, freezing them solid into ice "
              "statues, and a {vehicle} freezes mid-turn and tips over onto its side."),
    "F2_V2": ("Right below the balcony, a tree and parked cars freeze solid, the tree splitting with a crack, and frost "
              "creeps up the railing in front of the camera."),
    "F3_V2": ("The frost wall hits the camera's building, ice racing up the facade and over the balcony railing as "
              "frost spreads across the edges of the frame."),
    "CAMERA_V2": "the camera stays fixed, tilting only slightly, the storm's eye always visible in the sky",
    "TAIL_V2": ("Handheld footage shot by a person standing on a high balcony across the street, high vantage looking "
                "down over the street, normal lens; slight hand shake, the camera stays fixed, tilting only slightly, "
                "the storm's eye always visible in the sky; one continuous shot, no zoom, no cuts. No funnel, no "
                "tornado. Everything the frost touches freezes instantly and stays frozen white; frozen people stand "
                "still like statues, no blood, no injuries, no faces close to the camera. Natural light under a dark "
                "sky, never CGI. Everything moves in real time, never in slow motion, people run at full speed."),
    "EVENT_LABEL_V2": "❄️ Fırtınanın gözü şehri dondurur",
    "WARNING_V2": ("⚠️ Donma: insanlar ve köpek kanlı/yaralı değil, buz heykel gibi donmuş mu kontrol et. "
                   "Kamera yüksekte mi, gökte huni değil halka şeklinde göz mü?"),
    "REQUIRED_V2": ("storm's eye", "circular hole", "freez", "high vantage", "normal lens", "No funnel", "no blood",
                    "far below the camera"),
    "FORBIDDEN_V2": ("fountain", "pans to follow", "Full action", "Until the last frame", "blood-", "corpse", "dead"),
    "WEATHER_V2": "yok (stil ekinde natural light under a dark sky)",
    "CONFIRM_DESC_V2": ("Fırtınanın gözü şehrin üstünde açılır, beyaz don caddeden kameraya doğru gelir; kaçan insanlar "
                        "ve köpek buz heykel gibi donar (kan yok), araç donup kayar ya da devrilir; final kameranın "
                        "balkonunda."),
}
# Önceden onaylı yedek kısaltma (bir kombinasyon 230 kelimeyi aşarsa stil ekinde bu cümle kısalır). 15 Kas (2): gerekmedi.
DONMA_TAIL_SHORTEN = "Everything moves in real time, never in slow motion, people run at full speed."
DONMA_TAIL_SHORTEN_TO = "People run at full speed."
DONMA_SHORTENED = False
DONMA_CAMERA_LINE = "Kamera: hit kamerası (yüksek balkon, normal lens, sabit)"
DONMA_WARNING = ("⚠️ Gerçekçilik: insanlar ve köpek donmadan önce gerçekten koşuyor mu (kaymıyor mu), kan/yara yok mu, "
                 "kamera yüksekte mi, video yapay görünüyor mu?")
DONMA_WEATHER = "kar ve buz fırtınası cephesi (stil ekinde raw natural light under a dark storm sky)"
DONMA_CONFIRM_DESC = ("Kar ve buz fırtınası cephesi caddeden kameraya doğru gelir; dokunduğu her şey anında beyaz donar. "
                      "Kaçan insanlar ve köpek buz heykel gibi donar (kan yok), araç donup kayar ya da devrilir; final "
                      "kameranın balkonunda.")
# 15 Kas (3): Kie öncesi son kontrol (büyük/küçük harf fark etmez). Eskiler DONMA_PASIF *_V1 / *_V2.
DONMA_REQUIRED = ("blizzard", "freez", "high vantage", "normal lens", "no blood", "never glossy or CGI")
DONMA_FORBIDDEN = ("storm's eye", "circular hole", "fountain", "far below the camera", "pans to follow", "Full action",
                   "Until the last frame", "blood-", "corpse", "dead")
_DF = DONMA_FIRTINA
_DONMA_GEO_MEMORY: list[str] = []
_DONMA_VEHICLE_MEMORY: list[str] = []


def donma_is_active(event: str | None) -> bool:
    return event == DONMA_EVENT


def donma_camera_text() -> str:
    return _DF["camera"]


def donma_tail() -> str:
    tail = _DF["tail"]
    if DONMA_SHORTENED:
        tail = tail.replace(DONMA_TAIL_SHORTEN, DONMA_TAIL_SHORTEN_TO)
    return tail


def donma_opening(geo: str) -> str:
    if geo not in _DF["geos"]:
        raise es.StructureError(f"{DONMA_MODE_LABEL}: {geo} bu kategoride yok (coğrafya G1-G6)")
    return _DF["opening"].format(place=_DF["geos"][geo]["place"])


def donma_people(n: int) -> str:
    if n not in _DF["people"]:
        raise es.StructureError(f"{DONMA_MODE_LABEL}: kişi sayısı 5 ya da 6 olmalı ({n})")
    return _DF["people"][n]


def donma_mid(mid: str, vehicle: str | None) -> str:
    if mid not in _DF["mids"]:
        raise es.StructureError(f"{DONMA_MODE_LABEL}: {mid} bu kategoride yok (orta O1, O2)")
    if mid in _DF["vehicle_mids"] and vehicle not in _DF["vehicles"]:
        raise es.StructureError(f"{DONMA_MODE_LABEL}: {mid} için araç yok ({vehicle})")
    return _DF["mids"][mid].format(vehicle=vehicle or "")


def donma_final(final: str) -> str:
    if final not in _DF["finals"]:
        raise es.StructureError(f"{DONMA_MODE_LABEL}: {final} bu kategoride yok (final F1, F2, F3)")
    return _DF["finals"][final]


def donma_story(geo: str, people: int, mid: str, vehicle: str | None, final: str) -> str:
    """Sıra: açılış + insan + orta + final (zaman etiketleriyle)."""
    a, b, c = es.SLICE_LABELS
    return (f"{a}: {donma_opening(geo)} {donma_people(people)} {b}: {donma_mid(mid, vehicle)} "
            f"{c}: {donma_final(final)}")


def donma_prompt(geo: str, people: int, mid: str, vehicle: str | None, final: str) -> str:
    """Prompt = açılış + insan + orta + final + stil eki."""
    from core.creative_engine import join_story_and_style
    return join_story_and_style(donma_story(geo, people, mid, vehicle, final), donma_tail())


def donma_tags(history: list[str]) -> list[str]:
    """Combo Key'lerden + süreç hafızasından O*+F* çiftleri (eskiden yeniye)."""
    return [t for t in es.beat_history(DONMA_EVENT, history or []) if re.fullmatch(r"O\d+\+F\d+", t)]


def donma_choose_mid(tags: list[str], rng=None) -> str:
    return _block_pick(list(_DF["mids"]), [t.split("+")[0] for t in tags], DONMA_MID_BLOCK, rng)


def donma_choose_final(tags: list[str], rng=None) -> str:
    return _block_pick(list(_DF["finals"]), [t.split("+")[1] for t in tags], DONMA_FINAL_BLOCK, rng)


def donma_axes_history(records: list | None, key: str) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu kategorinin `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == DONMA_EVENT and axes.get("mod") == "donma_firtina"
                and axes.get(key)):
            out.append(axes[key])
    return out


def donma_choose_geo(used: list[str] | None = None, rng=None) -> str:
    seen = list(_DONMA_GEO_MEMORY if used is None else used)
    return _block_pick([g for g in _DF["geos"] if g not in DONMA_GEOS_PASIF], seen, DONMA_GEO_BLOCK, rng)


def donma_choose_vehicle(used: list[str] | None = None, rng=None) -> str:
    return _block_pick(list(_DF["vehicles"]), list(_DONMA_VEHICLE_MEMORY if used is None else used),
                       DONMA_VEHICLE_BLOCK, rng)


def donma_lines(tb: dict) -> str:
    """✋ Onay satırları: mod, coğrafya, araç, orta, final, kişi, kamera, kelime/karakter, eksenler, tekrar önleme,
    donma uyarısı."""
    text = tb["prompt"]
    lines = [
        f"Mod: {DONMA_MODE_LABEL}",
        f"Coğrafya: {tb['geo']} {_DF['geos'][tb['geo']]['name']}",
        f"Araç: {tb['vehicle']}",
        f"Orta (4-9s): {tb['mid']} «{donma_mid(tb['mid'], tb['vehicle'])}»",
        f"Final (9-15s): {tb['final']} «{donma_final(tb['final'])}»",
        f"Kişi: {tb['people']}",
        DONMA_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {DONMA_MAX_WORDS}) · karakter: {len(text)} (en fazla {DONMA_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(DONMA_WARNING)
    return "\n".join(lines)


def donma_caption_beat(text: str) -> str:
    """Caption açıklama şablonu için beat cümlesi: ilk harf küçük, son nokta yok (normal hattın beat_text biçimi)."""
    t = text.rstrip(".")
    return t[:1].lower() + t[1:]


def donma_axes_json(tag: str, geo: str, vehicle: str, people: int, excluded: dict | None = None) -> str:
    import core.axes_history as ah
    axes = {"spot": DONMA_SPOT, "view": None, "light": None, "vehicle": vehicle, "people": people, "beats": tag,
            "mod": "donma_firtina", "kategori": DONMA_NOTION_CATEGORY, "cografya": geo, "arac": vehicle}
    return ah.axes_json(DONMA_EVENT, axes, excluded)


def donma_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                      records: list | None = None, rng=None, history_source: str = "bellek") -> dict:
    """❄️ Donduran fırtına sahnesi: GPT yok, normal hat yok. records = Notion "Eksenler" ham kayıtları (None =
    okunamadı / yükleyici yok: süreç hafızası). Coğrafya son 3, araç son 2, orta/final son 1, kişi 5/6.
    structure["donma_firtina"] Kie öncesi son denetimin (submit_issues) kaynağıdır."""
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, DONMA_DOMAIN) or not donma_is_active(event):
        raise es.StructureError(f"{DONMA_MODE_LABEL} kurulamadı: {domain} / {event}")
    r = rng or random
    geo_used = donma_axes_history(records, "cografya")
    vehicle_used = donma_axes_history(records, "arac")
    tags = donma_axes_history(records, "beats") if records is not None else donma_tags(history or [])
    geo = donma_choose_geo(geo_used, r)
    vehicle = donma_choose_vehicle(vehicle_used, r)
    people = r.choice((5, 6))
    mid = donma_choose_mid(tags, r)
    final = donma_choose_final(tags, r)
    tag = es.beat_tag(mid, final)
    es.remember_beats(DONMA_EVENT, tag)   # seçim anı hafızası (TEST/iptal da sayılır)
    for m, v in ((_DONMA_GEO_MEMORY, geo), (_DONMA_VEHICLE_MEMORY, vehicle)):
        m.append(v)
        del m[:-12]
    story = donma_story(geo, people, mid, vehicle, final)
    tail = donma_tail()
    prompt = donma_prompt(geo, people, mid, vehicle, final)
    name = _DF["geos"][geo]["name"]
    mid_text, final_text = donma_mid(mid, vehicle), donma_final(final)
    opening = donma_opening(geo)
    plain = " ".join([opening, donma_people(people), mid_text, final_text])
    repeat = (f"coğrafya son {DONMA_GEO_BLOCK} elendi · araç son {DONMA_VEHICLE_BLOCK} · orta son {DONMA_MID_BLOCK} · "
              f"final son {DONMA_FINAL_BLOCK} (yasak çift yok)")
    base_trace = {"pipeline": "creative", "structured": True, "domain": DONMA_DOMAIN, "event": DONMA_EVENT,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None,
                  "place": _DF["geos"][geo]["place"], "count_range": [5, 6], "people_running": people,
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=DONMA_MODE_LABEL,
        camera=f"hit kamerası ({donma_camera_text()}); high balcony across the street, normal lens",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=vehicle,
        spot="High balcony across the street (hit kamerası, yüksek balkon, normal lens, sabit)",
        weather=DONMA_WEATHER,
        axes={"coğrafya": f"{geo} {name}", "araç": vehicle, "kişi": people, "orta": mid, "final": final,
              "kamera modu": "sabit"},
        repeat=repeat)
    trace = {**trace, "mode": "donma_firtina", "cografya": geo, "axes_source": history_source}
    tb = {"event": DONMA_EVENT, "geo": geo, "people": people, "vehicle": vehicle, "mid": mid, "final": final,
          "story": story, "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = donma_lines(tb)
    excluded = {"cografya": [g for g in _DF["geos"] if g in (geo_used if geo_used is not None
                                                             else _DONMA_GEO_MEMORY[:-1])[-DONMA_GEO_BLOCK:]]}
    axes_json = donma_axes_json(tag, geo, vehicle, people, excluded)
    structure = {"donma_firtina": tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {DONMA_MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": people, "kadraj": "balkon",
                                  # caption şablonları normal beat'ler gibi küçük harfle başlayan cümle bekler
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = donma_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{DONMA_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{DONMA_DOMAIN}|none|{DONMA_EVENT.lower()}|{DONMA_SPOT}##{tag}|{SKELETON_CAMERA}"
    return {"domain": DONMA_DOMAIN, "event": DONMA_EVENT, "ship": None, "spot": DONMA_SPOT, "story": story,
            "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo, "trace": trace,
            "structure": structure, "axes_json": axes_json}


def donma_camera_issues(text: str, geo: str | None = None) -> list[str]:
    """Kie öncesi son kontrol: DONMA_REQUIRED ("blizzard", "freez", "high vantage", "normal lens", "no blood",
    "never glossy or CGI") ve seçilen G'nin place metni var; DONMA_FORBIDDEN'dan ("storm's eye", "circular hole",
    "fountain", "far below the camera" dahil) hiçbiri yok (büyük/küçük harf fark etmez). İhlal = gönderilmez. Eski
    listeler DONMA_PASIF."""
    out = []
    low = (text or "").lower()
    for need in DONMA_REQUIRED:
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [g for g, v in _DF["geos"].items() if v["place"] in (text or "")]
    if not places:
        out.append("G1-G6 yer metni yok")
    elif geo is not None and places != [geo]:
        out.append(f"yer metni seçilen coğrafya değil ({geo}: {places})")
    for bad in DONMA_FORBIDDEN:
        if bad.lower() in low:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    return out


def donma_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin bu kalıpla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure["donma_firtina"]
    if tb.get("geo") not in _DF["geos"]:
        return [f"coğrafya G1-G6 değil ({tb.get('geo')})"]
    if tb.get("mid") not in _DF["mids"]:
        return [f"orta O1, O2 değil ({tb.get('mid')})"]
    if tb.get("final") not in _DF["finals"]:
        return [f"final F1, F2, F3 değil ({tb.get('final')})"]
    try:
        story = donma_story(tb["geo"], tb["people"], tb["mid"], tb["vehicle"], tb["final"])
        prompt = donma_prompt(tb["geo"], tb["people"], tb["mid"], tb["vehicle"], tb["final"])
    except es.StructureError as e:
        return [str(e)]
    out = []
    if info.get("style_suffix") != donma_tail():
        out.append("stil eki Donduran fırtına kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += donma_camera_issues(text, tb["geo"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > DONMA_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {DONMA_MAX_WORDS})")
    if len(text) > DONMA_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {DONMA_MAX_CHARS})")
    return out


# ── 🌀 Kasırga (15 Kas 2026 (4), Bahadır) ─────────────────────────────────────────────────────────────────────────────
# Yeni kategori, tek olay: "🌀 Kasırga kıyı kasabasını döver". Odak rüzgâr: hortum (huni) yok, dev dalga/sel dalgası
# yok. Altın kural: video asla yapay görünmez; kısa, sade, gerçek görüntülere benzer prompt. DONMA_FIRTINA ile aynı
# düzen (GPT yok, hikâye koddan birebir, zaman etiketleri var, normal hattın sahnesi YOK: olay yapılandırılmış havuzda
# değil, rastgele domain rotasyonu ve snapshot'lar değişmesin diye sahne burada kurulur: kasirga_build_scene).
# Coğrafya G1-G6 (son 3), araç son 2, orta/final son 1, kişi 4/5. Kayıt O*+F* (combo + Eksenler).
# 15 Kas (5): kategori 5 şiddet + sağanak + kaos; O3 (kökünden sökülen ağaç), yeni F2 (dükkân cephesi), kamera sabit
# (rüzgârla sarsılır, "heavy hand shake" yasak). Eski metinler KASIRGA_PASIF (_V1).
KASIRGA_MODE_LABEL = "🌀 Kasırga"
KASIRGA_DOMAIN = "hurricane_disasters"                 # Combo Key'in ilk parçası (Notion eksen sorgusu bununla)
KASIRGA_EVENT = "Hurricane winds batter a coastal town"   # Notion "Olay"; normal havuzda (DOMAIN_ATTRIBUTES) yok
KASIRGA_CATEGORY_LABEL = "🌀 Kasırga"                   # Telegram kategori düğmesi
KASIRGA_EVENT_LABEL = "🌀 Kasırga kıyı kasabasını döver"   # Telegram olay düğmesi
KASIRGA_NOTION_CATEGORY = "Kasırga"                     # Notion: Eksenler "kategori" (metin) + Paylaşımlar "Kategori"
KASIRGA_MAX_WORDS = 230
KASIRGA_MAX_CHARS = 1400
KASIRGA_GEO_BLOCK = 3
KASIRGA_VEHICLE_BLOCK = 2
KASIRGA_MID_BLOCK = 1
KASIRGA_FINAL_BLOCK = 1
KASIRGA_SPOT = "high balcony across the street"
KASIRGA = {
    "geos": {
        "G1": {"name": "ABD", "place": "a Florida beach town of low pastel houses"},
        "G2": {"name": "Filipinler", "place": "a Philippine coastal town of tin-roofed houses"},
        "G3": {"name": "Meksika", "place": "a Mexican Caribbean town of colorful concrete houses"},
        "G4": {"name": "Hindistan", "place": "an Indian coastal town of old concrete buildings"},
        "G5": {"name": "Küba", "place": "a Cuban seaside town of faded colonial houses"},
        "G6": {"name": "Japonya", "place": "a Japanese coastal town of low tiled houses"},
        # 10 Ara 2026 (Bahadır): simge yapı zorunlu; G1-G6 pasif (KASIRGA_GEOS_PASIF), yerine simgeli kıyı şehirleri
        "G7": {"name": "New Orleans", "landmark": "St. Louis Cathedral",
               "place": "a New Orleans street of balconied houses, St. Louis Cathedral behind"},
        "G8": {"name": "Honolulu", "landmark": "Diamond Head crater",
               "place": "a Honolulu street of pastel buildings, Diamond Head crater behind"},
        "G9": {"name": "San Juan", "landmark": "El Morro fortress",
               "place": "an Old San Juan street of colonial houses, El Morro fortress behind"},
        "G10": {"name": "Cartagena", "landmark": "Clock Tower gate",
                "place": "a Cartagena street of colonial houses, the Clock Tower gate behind"},
    },
    "opening": ("Category 5 hurricane winds and torrential sideways rain hammer a street in {place}, palm trees bent "
                "almost flat, one palm torn out by its roots and hurled across the road, branches, roof sheets and "
                "debris flying everywhere in total chaos."),   # 21 Kas (2) v2; eski OPENING_V2 pasif
    "people": {4: "Four people struggle along the sidewalk toward the camera, bent double against the wind, clinging "
                  "to railings, one knocked off his feet by a gust.",
               5: "Five people struggle along the sidewalk toward the camera, bent double against the wind, clinging "
                  "to railings, one knocked off his feet by a gust."},
    "vehicles": ("pickup truck", "SUV", "small car"),
    # 3 Ara 2026, Bahadır (araç kuralı, madde 1): O1 ("flips ... skidding", görünür güç yok: rüzgâr) PASİF, KASIRGA_PASIF O1_V3
    "mids": {
        "O2": "A shop awning rips loose and slams down onto a parked {vehicle}, smashing its windshield.",   # 21 Kas (3) v3; eski O2_V3 pasif
        "O3": "A big tree is ripped out by its roots and crashes across the road onto a parked {vehicle}, crushing its "
              "roof.",
    },
    "finals": {
        "F1": "Right across the street, the wind peels the whole roof off a house, metal sheets and tiles flying past "
              "the camera.",
        "F2": ("Right across the street, a wooden power pole snaps at its base and crashes down across the road, live "
               "wires whipping and sparking."),   # 21 Kas (2) v2; eski F2_V2 pasif
        "F3": "Across the street, a large blank billboard rips loose and cartwheels down the road toward the camera.",
    },
    "vehicle_mids": ("O2", "O3"),   # 3 Ara: O1 pasif
    "camera": ("the camera stays fixed on the street and never pans, shaking in the wind, rain streaking across the "
               "lens; a balcony railing stays fixed at the bottom of the frame the whole time; no zoom, no cuts"),
    "tail": ("Handheld footage shot by a person standing on a high balcony across the street, eye level, normal lens; "
             "the camera stays fixed on the street and never pans, shaking in the wind, rain streaking across the lens; "
             "a balcony railing stays fixed at the bottom of the frame the whole time; no zoom, no cuts. No tornado "
             "funnel, no flood waves. Bystanders wear everyday clothes. Raw natural light under a dark grey sky in "
             "pouring rain, never glossy or CGI. No readable signs or text. Everything moves in real time, never in "
             "slow motion."),   # 21 Kas (3) v3; eski TAIL_V3 pasif
}
KASIRGA_CAMERA_LINE = ("Kamera: hit kamerası (yüksek balkon, normal lens, sabit, dönmez, korkuluk altta sabit, "
                       "rüzgârla sarsılır, lenste yağmur)")   # 21 Kas (3) v3; eski CAMERA_LINE_V3 pasif
KASIRGA_WARNING = ("⚠️ Gerçekçilik: gökte huni yok mu, sel dalgası yok mu, insanlar rüzgârla gerçekten boğuşuyor mu, "
                   "video yapay görünüyor mu? Sağanak yağmur, karanlık gökyüzü ve kaos var mı?")
KASIRGA_WEATHER = "kategori 5 kasırga rüzgârı ve sağanak yatay yağmur (stil ekinde dark grey sky in pouring rain)"
KASIRGA_CONFIRM_DESC = ("Kategori 5 kasırga rüzgârı ve sağanak yatay yağmur kıyı kasabasının caddesini döver: "
                        "palmiyeler yatar, dallar, çatı sacları ve enkaz her yere uçar. İnsanlar rüzgâra karşı "
                        "boğuşarak kameraya doğru ilerler, biri rüzgârla yere düşer; park halindeki aracın üstüne "
                        "tente düşer ya da kökünden sökülen ağaç üstüne çöker; final caddenin karşısında. Huni yok, "
                        "sel dalgası yok.")   # 3 Ara 2026 (araç kuralı): O1 (araç devrilir) pasif
# Kie öncesi son kontrol (büyük/küçük harf fark etmez). Yasak ifadeler, stil ekindeki "No tornado funnel, no flood
# waves." cümlesi metinden çıkarıldıktan sonra aranır.
KASIRGA_REQUIRED = ("Category 5", "torrential sideways rain", "normal lens", "stays fixed on the street", "pouring rain",
                    "No tornado funnel")
KASIRGA_FORBIDDEN = ("tornado", "funnel", "twister", "waterspout", "surge", "tsunami", "tidal", "flood wave",
                     "pans to follow", "Full action", "Until the last frame", "heavy hand shake")
KASIRGA_NEGATION = "No tornado funnel, no flood waves."
# 15 Kas (5): değişen eski metinler (pasif, hiçbir aktif prompt'ta çıkmaz)
KASIRGA_PASIF = {
    "G5_V1": "a Cuban seaside street of faded colonial houses",
    "OPENING_V1": ("Hurricane winds and sideways rain hammer a street in {place}, palm trees bending almost flat as "
                   "metal roof sheets tear loose and fly across the road."),
    "PEOPLE_V1": {4: "Four people struggle along the sidewalk toward the camera, bent double against the wind, "
                     "clinging to railings.",
                  5: "Five people struggle along the sidewalk toward the camera, bent double against the wind, "
                     "clinging to railings."},
    "F2_V1": ("Right below the balcony, a tall palm tree snaps in half and crashes onto the parked cars, debris "
              "slamming into the balcony railing."),
    "VEHICLE_MIDS_V1": ("O1", "O2"),
    "CAMERA_V1": "heavy hand shake from the wind, rain streaking across the lens; no zoom, no cuts",
    "TAIL_V1": ("Handheld footage shot by a person standing on a high balcony across the street, eye level, normal "
                "lens; heavy hand shake from the wind, rain streaking across the lens; no zoom, no cuts. No tornado "
                "funnel, no flood waves. Bystanders wear everyday clothes. Raw natural light under a dark storm sky, "
                "never glossy or CGI. No readable signs or text. Everything moves in real time, never in slow motion."),
    "CAMERA_LINE_V1": "Kamera: hit kamerası (yüksek balkon, normal lens, rüzgârla sarsılan el, lenste yağmur)",
    "WARNING_V1": ("⚠️ Gerçekçilik: gökte huni yok mu, sel dalgası yok mu, insanlar rüzgârla gerçekten boğuşuyor mu, "
                   "video yapay görünüyor mu?"),
    "WEATHER_V1": "kasırga rüzgârı ve yatay yağmur (stil ekinde raw natural light under a dark storm sky)",
    "CONFIRM_DESC_V1": ("Kasırga rüzgârı ve yatay yağmur kıyı kasabasının caddesini döver: palmiyeler yatar, çatı "
                        "sacları uçar. İnsanlar rüzgâra karşı boğuşarak kameraya doğru ilerler; park halindeki araç "
                        "devrilir ya da üstüne tente ve sac düşer; final caddenin karşısında ya da balkonun altında. "
                        "Huni yok, sel dalgası yok."),
    "REQUIRED_V1": ("Hurricane", "sideways rain", "normal lens", "No tornado funnel"),
    "SPOT_DISPLAY_V1": "High balcony across the street (hit kamerası, yüksek balkon, normal lens, rüzgârla sarsılan el)",
    "CAMERA_MODE_V1": "elde, rüzgârla sarsılan",
    # 21 Kas (2), kasırga v2: açılışa kökünden sökülen palmiye, F2 dükkân cephesi yerine elektrik direği
    "OPENING_V2": ("Category 5 hurricane winds and torrential sideways rain hammer a street in {place}, palm trees "
                   "bent almost flat, branches, roof sheets and debris flying everywhere in total chaos."),
    "F2_V2": ("Right across the street, the wind rips the entire front wall off a shop, glass and debris blasting past "
              "the camera."),
    # 21 Kas (3), kasırga v3: stil ekine "never pans" + sabit korkuluk, O2'den metal sac çıktı (yalnız tente)
    "TAIL_V3": ("Handheld footage shot by a person standing on a high balcony across the street, eye level, normal "
                "lens; the camera stays fixed on the street, shaking in the wind, rain streaking across the lens; no "
                "zoom, no cuts. No tornado funnel, no flood waves. Bystanders wear everyday clothes. Raw natural light "
                "under a dark grey sky in pouring rain, never glossy or CGI. No readable signs or text. Everything "
                "moves in real time, never in slow motion."),
    "CAMERA_V3": ("the camera stays fixed on the street, shaking in the wind, rain streaking across the lens; no zoom, "
                  "no cuts"),
    "CAMERA_LINE_V3": "Kamera: hit kamerası (yüksek balkon, normal lens, sabit, rüzgârla sarsılır, lenste yağmur)",
    "O2_V3": ("A shop awning and a sheet of metal roofing rip loose and slam down onto a parked {vehicle}, smashing its "
              "windows."),
    "VERSION_LINE_V3": "Sürüm: kasırga v2 (palmiye kökünden, F2 direk)",
    # 3 Ara 2026 (araç kuralı): O1 araç takla + kayma; onay açıklamasındaki "araç devrilir"
    "O1_V3": "A violent gust flips a parked {vehicle} onto its roof and sends it skidding across the wet road.",
    "CONFIRM_DESC_V3": ("Kategori 5 kasırga rüzgârı ve sağanak yatay yağmur kıyı kasabasının caddesini döver: palmiyeler "
                        "yatar, dallar, çatı sacları ve enkaz her yere uçar. İnsanlar rüzgâra karşı boğuşarak kameraya "
                        "doğru ilerler, biri rüzgârla yere düşer; park halindeki araç devrilir, üstüne tente ve sac "
                        "düşer ya da kökünden sökülen ağaç üstüne çöker; final caddenin karşısında. Huni yok, sel "
                        "dalgası yok."),
}
KASIRGA_VERSION_LINE = ("Sürüm: kasırga v3 (sabit korkuluk, O2 tente) · 10 Ara: kamera K1-K3 (yüksek, sabit; eye level "
                        "kalktı) + simge yapı")   # 21 Kas (3): ✋ Onay + bot onay metni
# 10 Ara 2026 (Bahadır): simge yapısı olmayan coğrafyalar pasif (silinmez; Asya zaten yasak)
KASIRGA_GEOS_PASIF = {"G1": "aday listesinde Florida simge yapısı yok", "G2": "Asya (Filipinler)",
                      "G3": "simge yapı yok (Meksika Karayipleri)", "G4": "Asya (Hindistan)",
                      "G5": "aday listesinde Küba simge yapısı yok", "G6": "Asya (Japonya)"}
# 10 Ara: kamera ekseni. K1 hit kamerası ("eye level" -> "high vantage": alçak açı yasak), K2 karşı köşe aynı yükseklik,
# K3 daha yüksek ve geride (simge yapı kadrajda). Hepsi balkon: "a balcony railing stays fixed" cümlesi geçerli kalır.
KASIRGA_TAIL_V3_EYE = KASIRGA["tail"]   # 10 Ara öncesi stil eki (eye level), pasif
_KASIRGA_TAIL_SLOT = "on a high balcony across the street, eye level, normal lens;"
KASIRGA_CAMERAS = {
    "K1": "on a high balcony across the street, high vantage, normal lens;",
    "K2": "on a high balcony on the opposite corner, same height, looking diagonally, normal lens;",
    "K3": "on a higher balcony further back over the street and the {landmark}, normal lens;",
    # 16 Ara ek talimat: 3. yakın kamera (balkon: "a balcony railing stays fixed" cümlesi geçerli kalır). Simge ekli
    # hali 144 birleşimin 88'inde sığıyordu; kasırga eski simge satırında (kamera_simge.LANDMARK_ESKI_MODLAR)
    "K4": "on a high balcony right beside the action, looking along the street, normal lens;",
}
KASIRGA_CAMERA_LABELS = {"K1": "karşıdaki yüksek balkon (hit)", "K2": "karşı köşedeki balkon, aynı yükseklik, çapraz",
                         "K3": "daha yüksek ve geride balkon, bütün cadde ve simge yapı",
                         "K4": "olayın hemen yanındaki yüksek balkon, yakın, cadde boyunca"}
KASIRGA_CAMERA_BLOCK = 1
# 16 Ara (4b): uzak geniş kamera K3 pasif (metni duruyor)
KASIRGA_CAMERAS_PASIF = {"K3": "16 Ara (4b): daha yüksek ve geride balkon, bütün cadde (insanlar ve simge küçük)"}
# 21 Kas: Telegram coğrafya menüsü düğmeleri (okunur ad). Havuz metinleri değişmez; Onay satırı geos[..]["name"].
KASIRGA_GEO_BUTTONS = {"G1": "🇺🇸 ABD Florida", "G2": "🇵🇭 Filipinler", "G3": "🌴 Meksika Karayipleri",
                       "G4": "🇮🇳 Hindistan", "G5": "🇨🇺 Küba", "G6": "🇯🇵 Japonya",
                       "G7": "🇺🇸 New Orleans", "G8": "🇺🇸 Honolulu", "G9": "🇵🇷 San Juan", "G10": "🇨🇴 Cartagena"}
_KS = KASIRGA
# 16 Ara 2026 (2) (Bahadır, 🆕 modları düzeltmesi): simge yakın ve büyük (kamera_simge.LANDMARK_LINE_YAKIN; kasırga
# LANDMARK_ESKI_MODLAR'dan çıktı). Yer metninde simge için "behind" kalktı (", X behind" -> " beside X"). Sığma için
# stil ekindeki TEKRARLAR birleşti (kısıt kalkmadı): (a) "the camera stays fixed on the street and never pans" ile "a
# balcony railing stays fixed at the bottom of the frame the whole time" aynı sabitlik -> tek cümle ("..., a balcony
# railing fixed at the bottom of the frame"); (b) ışık cümlesindeki "in pouring rain" açılıştaki "torrential sideways
# rain" ve "rain streaking across the lens" ile tekrar -> çıktı. Eski metinler *_16ARA altında (kamerasız v3 kilidi aynen).
KASIRGA_PLACES_16ARA = {g: _KS["geos"][g]["place"] for g in ("G7", "G8", "G9", "G10")}
for _g, _lm in (("G7", "St. Louis Cathedral"), ("G8", "Diamond Head crater"), ("G9", "El Morro fortress"),
                ("G10", "the Clock Tower gate")):
    assert _KS["geos"][_g]["place"].endswith(f", {_lm} behind")
    _KS["geos"][_g]["place"] = _KS["geos"][_g]["place"][:-len(f", {_lm} behind")] + f" beside {_lm}"
# San Juan: O3+F2 birleşimi K2/K4 ile 231 kelimeydi (kamera dönüşümü bozuluyordu) -> "street of colonial houses" kısaldı
_KS["geos"]["G9"]["place"] = "an Old San Juan colonial street beside El Morro fortress"
KASIRGA_TAIL_YAKIN = (_KS["tail"]
                      .replace("rain streaking across the lens; a balcony railing stays fixed at the bottom of the frame "
                               "the whole time; no zoom", "rain streaking across the lens, a balcony railing fixed at "
                               "the bottom of the frame; no zoom")
                      .replace("under a dark grey sky in pouring rain, never", "under a dark grey sky, never"))
assert KASIRGA_TAIL_YAKIN.count("railing fixed") == 1 and "pouring rain" not in KASIRGA_TAIL_YAKIN
KASIRGA_REQUIRED_16ARA = KASIRGA_REQUIRED
KASIRGA_REQUIRED = tuple(x for x in KASIRGA_REQUIRED_16ARA if x != "pouring rain")
# 17 Ara 2026 (Bahadır, simge kuralı): dört simgeli coğrafyanın hepsi kurala takılıyor (G7 St. Louis Cathedral ve G9
# El Morro ile G10 Clock Tower gate onaylı liste dışı, G8 Diamond Head doğal); onaylı listede Cat 5 kasırga + palmiye
# gerçekçi bir şehir yok -> 🌀 Kasırga PASİF: menüden kalktı, bot girişi kapalı, views()/kamera menüsünde yok. Kod,
# metinler ve coğrafya tablosu aynen duruyor (yeniden açılırsa önce coğrafyalar simge kuralına göre değişmeli).
KASIRGA_MENU_AKTIF = False
KASIRGA_GEOS_KURAL_DISI_17ARA = {"G7": "onaylı liste dışı (St. Louis Cathedral)", "G8": "doğal simge (Diamond Head)",
                                 "G9": "onaylı liste dışı (El Morro)", "G10": "onaylı liste dışı (Clock Tower gate)"}
KASIRGA_PASIF_NEDEN = ("17 Ara: simge kuralıyla dört coğrafya da kural dışı; onaylı listede kasırgaya uygun şehir yok, "
                       "menüden kalktı")


_KASIRGA_GEO_MEMORY: list[str] = []
_KASIRGA_VEHICLE_MEMORY: list[str] = []
_KASIRGA_CAMERA_MEMORY: list[str] = []


def kasirga_is_active(event: str | None) -> bool:
    return event == KASIRGA_EVENT


def kasirga_camera_text() -> str:
    return _KS["camera"]


def kasirga_geos() -> list[str]:
    """Aktif coğrafyalar (10 Ara: simge yapısı olanlar)."""
    return [g for g in _KS["geos"] if g not in KASIRGA_GEOS_PASIF]


def kasirga_camera(camera: str, geo: str) -> str:
    if camera not in KASIRGA_CAMERAS:
        raise es.StructureError(f"{KASIRGA_MODE_LABEL}: kamera yok ({camera})")
    return KASIRGA_CAMERAS[camera].format(landmark=_KS["geos"][geo].get("landmark") or "")


def kasirga_tail(camera: str | None = None, geo: str | None = None) -> str:
    """Stil eki: hit stil eki, kamera konumu yuvası K1-K3 + simge yapı satırı (10 Ara). camera None = v3 stil eki
    (10 Ara öncesi, pasif; testlerin v3 kilidi). Üretim her zaman kamera + coğrafya ile kurar."""
    if camera is None:
        return _KS["tail"]
    if geo is None:
        raise es.StructureError(f"{KASIRGA_MODE_LABEL}: kamera için coğrafya gerekir")
    import core.kamera_simge as ks
    base = KASIRGA_TAIL_YAKIN   # 16 Ara (2): tekrarlar birleşik stil eki
    assert base.count(_KASIRGA_TAIL_SLOT) == 1
    t = base.replace(_KASIRGA_TAIL_SLOT, kasirga_camera(camera, geo))
    lm = ks.landmark_line(_KS["geos"][geo].get("landmark"), short=True, mod_key="kasirga")   # sınır için kısa hal
    return f"{t} {lm}" if lm else t


def kasirga_opening(geo: str) -> str:
    if geo not in _KS["geos"]:
        raise es.StructureError(f"{KASIRGA_MODE_LABEL}: {geo} bu kategoride yok (coğrafya G1-G6)")
    return _KS["opening"].format(place=_KS["geos"][geo]["place"])


def kasirga_people(n: int) -> str:
    if n not in _KS["people"]:
        raise es.StructureError(f"{KASIRGA_MODE_LABEL}: kişi sayısı 4 ya da 5 olmalı ({n})")
    return _KS["people"][n]


def kasirga_mid(mid: str, vehicle: str | None) -> str:
    if mid not in _KS["mids"]:
        raise es.StructureError(f"{KASIRGA_MODE_LABEL}: {mid} bu kategoride yok (orta O2-O3; 3 Ara: O1 pasif)")
    if mid in _KS["vehicle_mids"] and vehicle not in _KS["vehicles"]:
        raise es.StructureError(f"{KASIRGA_MODE_LABEL}: {mid} için araç yok ({vehicle})")
    return _KS["mids"][mid].format(vehicle=vehicle or "")


def kasirga_final(final: str) -> str:
    if final not in _KS["finals"]:
        raise es.StructureError(f"{KASIRGA_MODE_LABEL}: {final} bu kategoride yok (final F1, F2, F3)")
    return _KS["finals"][final]


def kasirga_story(geo: str, people: int, mid: str, vehicle: str | None, final: str) -> str:
    """Sıra: açılış + insan + orta + final (zaman etiketleriyle)."""
    a, b, c = es.SLICE_LABELS
    return (f"{a}: {kasirga_opening(geo)} {kasirga_people(people)} {b}: {kasirga_mid(mid, vehicle)} "
            f"{c}: {kasirga_final(final)}")


def kasirga_prompt(geo: str, people: int, mid: str, vehicle: str | None, final: str, camera: str | None = None) -> str:
    """Prompt = açılış + insan + orta + final + stil eki (10 Ara: kamera K1-K3 + simge yapı satırı; camera None = v3
    stil eki, pasif)."""
    from core.creative_engine import join_story_and_style
    return join_story_and_style(kasirga_story(geo, people, mid, vehicle, final), kasirga_tail(camera, geo))


def _kasirga_fits(*key) -> bool:
    p = kasirga_prompt(*key)
    return len(p.split()) <= KASIRGA_MAX_WORDS and len(p) <= KASIRGA_MAX_CHARS


def kasirga_combos():
    for g in kasirga_geos():
        for n in _KS["people"]:
            for mid in _KS["mids"]:
                for v in (_KS["vehicles"] if mid in _KS["vehicle_mids"] else (None,)):
                    for f in _KS["finals"]:
                        for k in KASIRGA_CAMERAS:
                            if k in KASIRGA_CAMERAS_PASIF:   # 16 Ara (4b)
                                continue
                            if _kasirga_fits(g, n, mid, v, f, k):   # sığma koruması (10 Ara)
                                yield (g, n, mid, v, f, k), kasirga_prompt(g, n, mid, v, f, k)


def kasirga_ks_view() -> dict:
    """core/kamera_simge.views() görünümü."""
    import core.kamera_simge as ks

    def region(g):
        return "LatAm" if g in ("G9", "G10") else "ABD"
    return {
        "key": "kasirga", "region_of": region,
        "cameras": {k: (lambda g, k=k: kasirga_camera(k, g)) for k in KASIRGA_CAMERAS if k not in KASIRGA_CAMERAS_PASIF},
        "geos": {g: {"landmark": _KS["geos"][g].get("landmark"), "setting": _KS["geos"][g]["place"],
                     "region": region(g)} for g in kasirga_geos()},
        "pasif_geos": dict(KASIRGA_GEOS_PASIF),
        "beats": [_KS["opening"], *_KS["people"].values(), *_KS["mids"].values(), *_KS["finals"].values()],
        "mod_ek": lambda g: ks.landmark_line(_KS["geos"][g].get("landmark"), short=True, mod_key="kasirga"),
        "prompts": lambda: list(kasirga_combos()),
    }


def kasirga_camera_history(records: list | None) -> list[dict] | None:
    """Notion kayıtlarından (eskiden yeniye) kamera + coğrafya + paylaşım (10 Ara öncesi kayıtlar K1)."""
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
        if isinstance(axes, dict) and data.get("event") == KASIRGA_EVENT and axes.get("mod") == "kasirga":
            out.append({"kamera": axes.get("kamera") or "K1", "cografya": axes.get("cografya"),
                        "shared": bool(rec.get("shared"))})
    return out


def kasirga_tags(history: list[str]) -> list[str]:
    """Combo Key'lerden + süreç hafızasından O*+F* çiftleri (eskiden yeniye)."""
    return [t for t in es.beat_history(KASIRGA_EVENT, history or []) if re.fullmatch(r"O\d+\+F\d+", t)]


def kasirga_choose_mid(tags: list[str], rng=None) -> str:
    return _block_pick(list(_KS["mids"]), [t.split("+")[0] for t in tags], KASIRGA_MID_BLOCK, rng)


def kasirga_choose_final(tags: list[str], rng=None) -> str:
    return _block_pick(list(_KS["finals"]), [t.split("+")[1] for t in tags], KASIRGA_FINAL_BLOCK, rng)


def kasirga_axes_history(records: list | None, key: str) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu kategorinin `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == KASIRGA_EVENT and axes.get("mod") == "kasirga"
                and axes.get(key)):
            out.append(axes[key])
    return out


def kasirga_choose_geo(used: list[str] | None = None, rng=None) -> str:
    seen = list(_KASIRGA_GEO_MEMORY if used is None else used)
    return _block_pick(kasirga_geos(), seen, KASIRGA_GEO_BLOCK, rng)


def kasirga_choose_vehicle(used: list[str] | None = None, rng=None) -> str:
    return _block_pick(list(_KS["vehicles"]), list(_KASIRGA_VEHICLE_MEMORY if used is None else used),
                       KASIRGA_VEHICLE_BLOCK, rng)


def kasirga_lines(tb: dict) -> str:
    """✋ Onay satırları: mod, coğrafya, araç, orta, final, kişi, kamera, kelime/karakter, eksenler, tekrar önleme,
    gerçekçilik uyarısı."""
    text = tb["prompt"]
    lines = [
        f"Mod: {KASIRGA_MODE_LABEL}",
        KASIRGA_VERSION_LINE,
        f"Coğrafya: {tb['geo']} {_KS['geos'][tb['geo']]['name']} "
        f"({'menü' if tb.get('geo_source') == 'menu' else 'rastgele'})",
        f"Araç: {tb['vehicle']}",
        f"Orta (4-9s): {tb['mid']} «{kasirga_mid(tb['mid'], tb['vehicle'])}»",
        f"Final (9-15s): {tb['final']} «{kasirga_final(tb['final'])}»",
        f"Kişi: {tb['people']}",
        KASIRGA_CAMERA_LINE.replace("hit kamerası (yüksek balkon", f"{tb.get('camera', 'K1')} "
                                    f"{KASIRGA_CAMERA_LABELS[tb.get('camera', 'K1')]} (yüksek balkon")
        + " · önceki üretimin kamerası tekrar etmez",
        f"Simge yapı: {_KS['geos'][tb['geo']].get('landmark')} (arka planda, dokunulmaz)",
        f"Kelime: {len(text.split())} (en fazla {KASIRGA_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {KASIRGA_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(KASIRGA_WARNING)
    return "\n".join(lines)


def kasirga_axes_json(tag: str, geo: str, vehicle: str, people: int, excluded: dict | None = None,
                      geo_menu: bool = False, camera: str = "K1") -> str:
    import core.axes_history as ah
    axes = {"spot": KASIRGA_SPOT, "view": None, "light": None, "vehicle": vehicle, "people": people, "beats": tag,
            "mod": "kasirga", "kategori": KASIRGA_NOTION_CATEGORY, "cografya": geo, "arac": vehicle,
            "kamera": camera, "simge": _KS["geos"][geo].get("landmark")}
    if geo_menu:   # 21 Kas: coğrafya Telegram menüsünden (🎲 Rastgele yolunda anahtar yok: kayıt eskisiyle aynı)
        axes["cografya_secim"] = "menu"
    return ah.axes_json(KASIRGA_EVENT, axes, excluded)


def kasirga_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                        records: list | None = None, rng=None, history_source: str = "bellek",
                        geo: str | None = None, camera: str | None = None) -> dict:
    """🌀 Kasırga sahnesi: GPT yok, normal hat yok. records = Notion "Eksenler" ham kayıtları (None = okunamadı /
    yükleyici yok: süreç hafızası). Coğrafya son 3, araç son 2, orta/final son 1, kişi 4/5. structure["kasirga"] Kie
    öncesi son denetimin (submit_issues) kaynağıdır.
    geo: 21 Kas, Telegram coğrafya menüsünden seçilen G (o üretim için sabit, LRU seçimi atlanır; diğer eksenler
    LRU). None = 🎲 Rastgele (bugünkü seçim, birebir)."""
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, KASIRGA_DOMAIN) or not kasirga_is_active(event):
        raise es.StructureError(f"{KASIRGA_MODE_LABEL} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in kasirga_geos():
        raise es.StructureError(f"{KASIRGA_MODE_LABEL}: {geo} bu kategoride yok ya da pasif")
    if camera is not None and (camera not in KASIRGA_CAMERAS or camera in KASIRGA_CAMERAS_PASIF):
        raise es.StructureError(f"{KASIRGA_MODE_LABEL}: kamera yok ya da pasif ({camera})")
    geo_menu = geo is not None
    r = rng or random
    geo_used = kasirga_axes_history(records, "cografya")
    vehicle_used = kasirga_axes_history(records, "arac")
    tags = kasirga_axes_history(records, "beats") if records is not None else kasirga_tags(history or [])
    if not geo_menu:
        geo = kasirga_choose_geo(geo_used, r)
    vehicle = kasirga_choose_vehicle(vehicle_used, r)
    people = r.choice((4, 5))
    mid = kasirga_choose_mid(tags, r)
    final = kasirga_choose_final(tags, r)
    # 10 Ara: kamera önceki üretimle aynı olamaz, (kamera, coğrafya) paylaşılmış birleşimi kalıcı elenir
    import core.kamera_simge as ks
    cam_hist = kasirga_camera_history(records)
    if cam_hist is None:
        cam_hist = [{"kamera": k} for k in _KASIRGA_CAMERA_MEMORY]
    act = [k for k in KASIRGA_CAMERAS if k not in KASIRGA_CAMERAS_PASIF]   # 16 Ara (4b)
    fit = [k for k in act if _kasirga_fits(geo, people, mid, vehicle, final, k)] or act
    if camera:   # 16 Ara (2): Telegram kamera menüsü; korunur, sığmazsa kişi sayısı / araç değişir
        if not _kasirga_fits(geo, people, mid, vehicle, final, camera):
            alt = [(n, vehicle) for n in (4, 5) if _kasirga_fits(geo, n, mid, vehicle, final, camera)]
            alt += [(n, v) for n in (4, 5) for v in (_KS["vehicles"] if mid in _KS["vehicle_mids"] else ())
                    if _kasirga_fits(geo, n, mid, v, final, camera)]
            if alt:
                people, vehicle = alt[0]
    else:
        if len(fit) < len(act):   # 16 Ara (2): bazı kameralar sığmıyorsa kişi sayısıyla hepsini sığdır (dönüşüm;
            # araç LRU'su bozulmasın diye araç değişmez)
            alt = [(n, vehicle) for n in (9 - people,) if all(_kasirga_fits(geo, n, mid, vehicle, final, k) for k in act)]
            if alt:
                people, vehicle = alt[0]
                fit = act
        camera = r.choice(ks.camera_pool(fit, cam_hist, geo, ks.shared_cam_geo(cam_hist), mod_key="kasirga"))
    ks.remember_onay("kasirga", camera)   # 16 Ara (4a): re-roll bu kamerayı eler
    tag = es.beat_tag(mid, final)
    es.remember_beats(KASIRGA_EVENT, tag)   # seçim anı hafızası (TEST/iptal da sayılır)
    for m, v in ((_KASIRGA_GEO_MEMORY, geo), (_KASIRGA_VEHICLE_MEMORY, vehicle), (_KASIRGA_CAMERA_MEMORY, camera)):
        m.append(v)
        del m[:-12]
    story = kasirga_story(geo, people, mid, vehicle, final)
    tail = kasirga_tail(camera, geo)
    prompt = kasirga_prompt(geo, people, mid, vehicle, final, camera)
    name = _KS["geos"][geo]["name"]
    mid_text, final_text = kasirga_mid(mid, vehicle), kasirga_final(final)
    opening = kasirga_opening(geo)
    plain = " ".join([opening, kasirga_people(people), mid_text, final_text])
    repeat = (f"coğrafya son {KASIRGA_GEO_BLOCK} elendi · araç son {KASIRGA_VEHICLE_BLOCK} · orta son "
              f"{KASIRGA_MID_BLOCK} · final son {KASIRGA_FINAL_BLOCK} (yasak çift yok)")
    if geo_menu:
        repeat = repeat.replace(f"coğrafya son {KASIRGA_GEO_BLOCK} elendi", f"coğrafya menüden ({geo})")
    base_trace = {"pipeline": "creative", "structured": True, "domain": KASIRGA_DOMAIN, "event": KASIRGA_EVENT,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None,
                  "place": _KS["geos"][geo]["place"], "count_range": [4, 5], "people_running": people,
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=KASIRGA_MODE_LABEL,
        camera=f"{camera} {KASIRGA_CAMERA_LABELS[camera]} ({kasirga_camera_text()}); {kasirga_camera(camera, geo)}",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=vehicle,
        spot="High balcony across the street (hit kamerası, yüksek balkon, normal lens, sabit, rüzgârla sarsılır)",
        weather=KASIRGA_WEATHER,
        axes={"coğrafya": f"{geo} {name}", "araç": vehicle, "kişi": people, "orta": mid, "final": final,
              "kamera": camera, "kamera modu": "elde, sabit, rüzgârla sarsılır"},
        repeat=repeat)
    trace = {**trace, "mode": "kasirga", "cografya": geo, "axes_source": history_source,
             **({"cografya_secim": "menu"} if geo_menu else {})}
    tb = {"event": KASIRGA_EVENT, "geo": geo, "people": people, "vehicle": vehicle, "mid": mid, "final": final,
          "camera": camera, "story": story, "suffix": tail, "prompt": prompt, "axes_line": axes_line,
          "geo_source": "menu" if geo_menu else "rastgele"}
    tb["lines"] = kasirga_lines(tb)
    excluded = {"cografya": [] if geo_menu else
                [g for g in kasirga_geos() if g in (geo_used if geo_used is not None
                                                    else _KASIRGA_GEO_MEMORY[:-1])[-KASIRGA_GEO_BLOCK:]]}
    axes_json = kasirga_axes_json(tag, geo, vehicle, people, excluded, geo_menu, camera)
    structure = {"kasirga": tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {KASIRGA_MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": people, "kadraj": "balkon",
                                  # caption şablonları normal beat'ler gibi küçük harfle başlayan cümle bekler
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = kasirga_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{KASIRGA_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{KASIRGA_DOMAIN}|none|{KASIRGA_EVENT.lower()}|{KASIRGA_SPOT}##{tag}|{SKELETON_CAMERA}"
    return {"domain": KASIRGA_DOMAIN, "event": KASIRGA_EVENT, "ship": None, "spot": KASIRGA_SPOT, "story": story,
            "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo, "trace": trace,
            "structure": structure, "axes_json": axes_json}


def kasirga_camera_issues(text: str, geo: str | None = None) -> list[str]:
    """Kie öncesi son kontrol: KASIRGA_REQUIRED ("Category 5", "torrential sideways rain", "normal lens", "stays fixed
    on the street", "pouring rain", "No tornado funnel") ve seçilen G'nin place metni var; stil ekindeki "No tornado
    funnel, no flood waves." cümlesi çıkarıldıktan sonra KASIRGA_FORBIDDEN'dan (tornado, funnel, twister, waterspout,
    surge, tsunami, tidal, flood wave, pans to follow, Full action, Until the last frame, heavy hand shake) hiçbiri yok
    (büyük/küçük harf fark etmez). İhlal = gönderilmez."""
    out = []
    text = text or ""
    low = text.lower()
    for need in KASIRGA_REQUIRED:
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [g for g, v in _KS["geos"].items() if v["place"] in text]
    if not places:
        out.append("G1-G6 yer metni yok")   # 10 Ara: aktif G7-G10 dahil (mesaj metni testlerle aynı kaldı)
    elif geo is not None and places != [geo]:
        out.append(f"yer metni seçilen coğrafya değil ({geo}: {places})")
    rest = text.replace(KASIRGA_NEGATION, " ").lower()
    for bad in KASIRGA_FORBIDDEN:
        if bad.lower() in rest:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    return out


def kasirga_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin bu kalıpla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure["kasirga"]
    if tb.get("geo") not in kasirga_geos():
        return [f"coğrafya aktif değil ({tb.get('geo')})"]
    if tb.get("camera") not in KASIRGA_CAMERAS:   # 10 Ara: üretim her zaman kamera ekseniyle
        return [f"kamera K1-K3 değil ({tb.get('camera')})"]
    if tb.get("mid") not in _KS["mids"]:
        return [f"orta O2-O3 değil ({tb.get('mid')})"]
    if tb.get("final") not in _KS["finals"]:
        return [f"final F1, F2, F3 değil ({tb.get('final')})"]
    try:
        story = kasirga_story(tb["geo"], tb["people"], tb["mid"], tb["vehicle"], tb["final"])
        prompt = kasirga_prompt(tb["geo"], tb["people"], tb["mid"], tb["vehicle"], tb["final"], tb["camera"])
    except es.StructureError as e:
        return [str(e)]
    import core.kamera_simge as ks
    out = ks.camera_issues(kasirga_camera(tb["camera"], tb["geo"]))
    if not _KS["geos"][tb["geo"]].get("landmark"):
        out.append(f"simge yapı yok ({tb['geo']})")
    if info.get("style_suffix") != kasirga_tail(tb["camera"], tb["geo"]):
        out.append("stil eki Kasırga kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += kasirga_camera_issues(text, tb["geo"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > KASIRGA_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {KASIRGA_MAX_WORDS})")
    if len(text) > KASIRGA_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {KASIRGA_MAX_CHARS})")
    return out


# ── ⭐ Hit kopyası (ateş hortumu) (16 Kas 2026, Bahadır) ─────────────────────────────────────────────────────────────
# Sebep: ateş hortumu Yaklaşma modundan çıkan video (Portekiz, 16 Kas paylaşımı) zayıf kaldı, hortum uzaktan başladığı
# için ilk saniyeler boştu. En iyi ateş hortumu (6 Kas paylaşımı, 5 Kas 00:13 üretimi, "Filmed as the truck is swept
# away", T4+U11, forest_edge, çatı terası; HIT_PROMPTS[FIRE_TORNADO]) tamamen farklıydı: hortum ilk saniyeden
# kadrajın yarısını dolduran bir dev. Karar: "Hit kopyası" yöntemi. Hit'in Kie prompt'u kelimesi kelimesine kullanılır,
# sadece coğrafya ({place}) ve araç ({vehicle}) değişir. GPT çağrılmaz. Yaklaşma modu pasif (menüde yok, kodu duruyor).
# Gelecekteki hit kopyaları Notion üretim veritabanının "Prompt" alanından alınır.
# KASIRGA / DONMA_FIRTINA ile aynı kod-hikâye yolu: normal hattın sahnesi kurulmaz (hit_kopya_build_scene). Olay
# normal havuzdaki ateş hortumu (FIRE_TORNADO); kayıt combo "##HK:G*" (olay çifti değil: normal hattın T*/U* LRU'su
# etkilenmez) + Eksenler mod=hit_kopya_ates, cografya, arac.
HIT_KOPYA_MODE_LABEL = "⭐ Hit kopyası (ateş hortumu)"
HIT_KOPYA_BUTTON = "⭐ Hit kopyası"                 # Telegram: ateş hortumu onay ekranı, ⭐ Hit kalıbı'nın yanında
HIT_KOPYA_EVENTS = (FIRE_TORNADO,)
HIT_KOPYA_DOMAIN = "fire_disasters"
HIT_KOPYA_MOD = "hit_kopya_ates"                    # config bayrağı, structure anahtarı, Notion axes.mod
HIT_KOPYA_SOURCE = "Kaynak: 5 Kas 00:13 üretimi (6 Kas paylaşımı), birebir"
HIT_KOPYA_MAX_WORDS = 230
HIT_KOPYA_MAX_CHARS = 1400
HIT_KOPYA_SPOT = "rooftop terrace above a wooded residential area"
# 26 Kas 2026 (v3, Bahadır): 6 Kas hiti (370 bin, T4+U11, pickup truck, Kie prompt'u 175 kelime; Notion kaydı ve
# HIT_PROMPTS[FIRE_TORNADO] ile birebir) yeniden temel. YALNIZ üç değişiklik: (a) "into a residential area," →
# "into a residential area of {place},", (b) "Two people run away in the street below." → "Neighbors flee down the
# street below as cars speed away past them.", (c) "two or three people fleeing below" → "people and cars fleeing
# below". Hortum cümlesi, 4-9s kamyonet, 9-15s garaj, kamera cümlesi ve stil eki hit ile bayt bayt aynı. Coğrafya
# menüsü H1-H5 + 🎲 Rastgele; araç her coğrafyada "pickup truck". 17 Kas v2 (G1-G6, 3 araç, "racing fast" + "never
# standing still") HIT_KOPYA_PASIF["HIT_KOPYA_ATES_V2"], 16 Kas v1 HIT_KOPYA_PASIF["HIT_KOPYA_ATES_V1"] (pasif).
HIT_KOPYA_SURUM = "v3"
HIT_KOPYA_VERSION_LINE = ("Sürüm: ateş hortumu hit kopyası (6 Kas hit birebir + kalabalık/kaçan arabalar + coğrafya "
                          "menüsü)")
HIT_KOPYA_GEO_KEY = "hit_kopya_ates_geo"            # config anahtarı: menüden seçilen H (yoksa 🎲 Rastgele)
HIT_KOPYA_GEO_BLOCK = 2                             # 🎲 Rastgele: son 2 coğrafya elenir (menü seçiminde LRU yok)
HIT_KOPYA_VEHICLE_BLOCK = 0                         # tek araç (pickup truck, hitteki gibi)
HIT_KOPYA_ATES = {
    "geos": {
        "H1": {"name": "Britanya Kolumbiyası", "place": "British Columbia"},
        "H2": {"name": "Avustralya çalılığı", "place": "the Australian bush"},
        "H3": {"name": "Orta Portekiz", "place": "central Portugal"},
        "H4": {"name": "Yunanistan", "place": "Greece"},
        "H5": {"name": "Güney Şili", "place": "southern Chile"},
    },
    "vehicles": ("pickup truck",),
    "template": (
        "0-4s: A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, "
        "tears out of a burning forest into a residential area of {place}, its wide base engulfing the houses. "
        "Neighbors flee down the street below as cars speed away past them. 4-9s: The {vehicle} is shoved sideways "
        "as the huge base of the fire tornado sweeps past right behind it. 9-15s: A wooden garage beside a house "
        "across the street bursts apart, burning boards spiraling up. Handheld footage filmed on a rooftop terrace "
        "above a wooded residential area, high vantage, the tornado filling half the frame, top never cut off, "
        "people and cars fleeing below; slight hand shake, the camera stays fixed, an empty foreground; one "
        "continuous shot, no zoom, no cuts, no person or face close to the camera. Civilians in everyday clothes, no "
        "hazmat suits, never CGI. A rotating funnel of flame with orbiting debris, never a straight plume or "
        "explosion. Everything moves in real time, never in slow motion, people run at full speed. No readable "
        "signs, text or flags."),
    "tail_start": "Handheld footage filmed on a rooftop terrace",
}
HIT_KOPYA_GEO_BUTTONS = {g: f"{g} {v['name']}" for g, v in HIT_KOPYA_ATES["geos"].items()}
# 26 Kas: pasif kayıt (kullanılmaz, silinmez). 17 Kas 766f400 şablonu (v2): G1-G6, araç pickup/SUV/delivery van,
# hareket eklemeleri. Seçim ayarları ve zorunlu liste de aynen burada.
HIT_KOPYA_ATES_V2 = {
    "geos": {
        "G1": {"name": "Kanada", "place": "a Canadian lakeside town"},
        "G2": {"name": "Avustralya", "place": "an Australian bush town"},
        "G3": {"name": "Portekiz", "place": "a Portuguese hillside village"},
        "G4": {"name": "ABD", "place": "a Californian suburb"},
        "G5": {"name": "Yunanistan", "place": "a Greek coastal town"},
        "G6": {"name": "Şili", "place": "a Chilean hillside town"},
    },
    "vehicles": ("pickup truck", "SUV", "delivery van"),
    "template": (
        "0-4s: A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, "
        "tears out of a burning forest into a residential area of {place}, racing fast across the neighborhood, its "
        "wide base engulfing the houses. Two "
        "people run away in the street below. 4-9s: The {vehicle} is shoved sideways as the huge base of the fire "
        "tornado sweeps past right behind it. 9-15s: A wooden garage beside a house across the street bursts apart, "
        "burning boards spiraling up. Handheld footage filmed on a rooftop terrace above a wooded residential area, "
        "high vantage, the tornado filling half the frame, top never cut off, two or three people fleeing below; "
        "slight hand shake, the camera stays fixed, an empty foreground; one continuous shot, no zoom, no cuts, no "
        "person or face close to the camera. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating "
        "funnel of flame with orbiting debris, never a straight plume or explosion. The fire tornado keeps moving "
        "fast the whole time, never standing still. Everything moves in real time, "
        "never in slow motion, people run at full speed. No readable signs, text or flags."),
    "tail_start": "Handheld footage filmed on a rooftop terrace",
    "geo_block": 3,
    "geo_seed": ("G3",),
    "vehicle_block": 2,
    "required": ("several times taller than the houses", "the tornado filling half the frame", "rooftop terrace",
                 "never CGI", "racing fast across the neighborhood", "never standing still"),
}
# 17 Kas: pasif kayıt (kullanılmaz, silinmez). 16 Kas bbc301b şablonu, hareket eklemeleri öncesi.
HIT_KOPYA_ATES_V1 = {
    "template": (
        "0-4s: A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, "
        "tears out of a burning forest into a residential area of {place}, its wide base engulfing the houses. Two "
        "people run away in the street below. 4-9s: The {vehicle} is shoved sideways as the huge base of the fire "
        "tornado sweeps past right behind it. 9-15s: A wooden garage beside a house across the street bursts apart, "
        "burning boards spiraling up. Handheld footage filmed on a rooftop terrace above a wooded residential area, "
        "high vantage, the tornado filling half the frame, top never cut off, two or three people fleeing below; "
        "slight hand shake, the camera stays fixed, an empty foreground; one continuous shot, no zoom, no cuts, no "
        "person or face close to the camera. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating "
        "funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves in real time, "
        "never in slow motion, people run at full speed. No readable signs, text or flags."),
    "tail_start": "Handheld footage filmed on a rooftop terrace",
}
HIT_KOPYA_PASIF = {"HIT_KOPYA_ATES_V1": HIT_KOPYA_ATES_V1, "HIT_KOPYA_ATES_V2": HIT_KOPYA_ATES_V2}
# v3: hit'in kendi ifadeleri + üç değişikliğin metni zorunlu; hit'in eski kişi sayıları yasak
HIT_KOPYA_REQUIRED = ("several times taller than the houses", "the tornado filling half the frame", "rooftop terrace",
                      "never CGI", "Neighbors flee down the street below as cars speed away past them.",
                      "people and cars fleeing below")
HIT_KOPYA_FORBIDDEN = ("pans to follow", "Full action", "Until the last frame", "approaches from", "in the distance",
                       "Two people", "two or three people")
HIT_KOPYA_WARNING = ("⚠️ Hit karşılaştırması: hortum ilk kareden kadrajın yarısını dolduruyor mu, tepesi kesilmiyor mu, "
                     "kamera terasta sabit mi, sokakta kalabalık ve kaçan arabalar var mı?")
HIT_KOPYA_CONFIRM_DESC = ("6 Kas hitinin (5 Kas 00:13 üretimi) Kie prompt'u birebir; yalnız coğrafya (H1-H5), "
                          "sokakta kaçan komşular ve arabalar eklendi. Dev ateş hortumu ilk kareden kadrajın yarısını "
                          "doldurur, ormandan yerleşime çıkar, pickup truck yana savrulur, karşıdaki ahşap garaj "
                          "parçalanır. Çatı terası, sabit kamera. Kelime sayısı ✋ Onay mesajında. Hikâye için GPT "
                          "çağrılmaz.")
_HKA = HIT_KOPYA_ATES
_HIT_KOPYA_GEO_MEMORY: list[str] = []
_HIT_KOPYA_VEHICLE_MEMORY: list[str] = []


def hit_kopya_is_active(event: str | None) -> bool:
    return event in HIT_KOPYA_EVENTS


def hit_kopya_geos() -> list[str]:
    return list(_HKA["geos"])


def hit_kopya_geo_text(geo: str) -> str:
    return f"{geo} {_HKA['geos'][geo]['name']} «{_HKA['geos'][geo]['place']}»"


def _hit_kopya_split() -> tuple[str, str]:
    t = _HKA["template"]
    i = t.index(" " + _HKA["tail_start"])
    return t[:i], t[i + 1:]


def hit_kopya_tail() -> str:
    return _hit_kopya_split()[1]


def _hit_kopya_check(geo: str, vehicle: str) -> None:
    if geo not in _HKA["geos"]:
        raise es.StructureError(f"{HIT_KOPYA_MODE_LABEL}: {geo} bu modda yok (coğrafya H1-H5)")
    if vehicle not in _HKA["vehicles"]:
        raise es.StructureError(f"{HIT_KOPYA_MODE_LABEL}: araç bu modda yok ({vehicle})")


def hit_kopya_story(geo: str, vehicle: str = "pickup truck") -> str:
    """Zaman etiketli hikâye (hit prompt'unun stil ekinden önceki kısmı), {place} ve {vehicle} dolar."""
    _hit_kopya_check(geo, vehicle)
    return _hit_kopya_split()[0].format(place=_HKA["geos"][geo]["place"], vehicle=vehicle)


def hit_kopya_prompt(geo: str, vehicle: str = "pickup truck") -> str:
    """Prompt = şablon (kelimesi kelimesine), {place} ve {vehicle} dolar. join_story_and_style ile aynı metin."""
    from core.creative_engine import join_story_and_style
    return join_story_and_style(hit_kopya_story(geo, vehicle), hit_kopya_tail())


def hit_kopya_axes_history(records: list | None, key: str) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") in HIT_KOPYA_EVENTS and axes.get("mod") == HIT_KOPYA_MOD
                and axes.get(key)):
            out.append(axes[key])
    return out


def hit_kopya_choose_geo(used: list[str] | None = None, rng=None) -> str:
    """🎲 Rastgele: son 2 coğrafya elenir; geçmişteki pasif G1-G6 kayıtları sayılmaz."""
    ids = hit_kopya_geos()
    seen = [x for x in (_HIT_KOPYA_GEO_MEMORY if used is None else used) if x in ids]
    return _block_pick(ids, seen, HIT_KOPYA_GEO_BLOCK, rng)


def hit_kopya_choose_vehicle(used: list[str] | None = None, rng=None) -> str:
    """v3: tek araç (pickup truck)."""
    return _HKA["vehicles"][0]


def hit_kopya_lines(tb: dict) -> str:
    """✋ Onay satırları: mod, sürüm, coğrafya, araç, kaynak, kelime/karakter, eksenler + tekrar önleme, hit
    karşılaştırması."""
    text = tb["prompt"]
    lines = [
        f"Mod: {HIT_KOPYA_MODE_LABEL}",
        HIT_KOPYA_VERSION_LINE,
        f"Coğrafya: {hit_kopya_geo_text(tb['geo'])} ({tb.get('geo_source', 'rastgele')})",
        f"Araç: {tb['vehicle']}",
        HIT_KOPYA_SOURCE,
        f"Kelime: {len(text.split())} (en fazla {HIT_KOPYA_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {HIT_KOPYA_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(HIT_KOPYA_WARNING)
    return "\n".join(lines)


def hit_kopya_axes_json(geo: str, vehicle: str, excluded: dict | None = None) -> str:
    import core.axes_history as ah
    axes = {"spot": HIT_KOPYA_SPOT, "view": None, "light": None, "vehicle": vehicle, "people": None,
            "beats": f"HK:{geo}", "mod": HIT_KOPYA_MOD, "surum": HIT_KOPYA_SURUM, "cografya": geo, "arac": vehicle}
    return ah.axes_json(FIRE_TORNADO, axes, excluded)


def hit_kopya_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                          records: list | None = None, rng=None, history_source: str = "bellek",
                          geo: str | None = None, surum: str | None = None) -> dict:
    """⭐ Hit kopyası (ateş hortumu) v3 sahnesi: GPT yok, normal hat yok. geo = menüden seçilen H (None = 🎲 Rastgele,
    son 2 elenir). records = Notion "Eksenler" ham kayıtları (None = okunamadı / yükleyici yok: süreç hafızası).
    structure["hit_kopya_ates"] Kie öncesi son denetimin (submit_issues) kaynağıdır."""
    if hit_kopya_ates_surum(surum) == "v4":   # 1 Ara 2026: çeşitlilik sürümü (aktif)
        return hit_kopya_v4_build_scene(domain, event, history, records, rng, history_source, geo)
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, HIT_KOPYA_DOMAIN) or not hit_kopya_is_active(event):
        raise es.StructureError(f"{HIT_KOPYA_MODE_LABEL} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in _HKA["geos"]:
        raise es.StructureError(f"{HIT_KOPYA_MODE_LABEL}: coğrafya bu modda yok ({geo})")
    r = rng or random
    ids = hit_kopya_geos()
    geo_used = hit_kopya_axes_history(records, "cografya")
    seen = [x for x in (_HIT_KOPYA_GEO_MEMORY if geo_used is None else geo_used) if x in ids]
    if geo is not None:
        g, geo_source, excluded = geo, "menü", {"cografya": []}
    else:
        g, geo_source = _block_pick(ids, seen, HIT_KOPYA_GEO_BLOCK, r), "rastgele"
        excluded = {"cografya": [x for x in ids if x in seen[-HIT_KOPYA_GEO_BLOCK:]]}
    vehicle = hit_kopya_choose_vehicle()
    for m, v in ((_HIT_KOPYA_GEO_MEMORY, g), (_HIT_KOPYA_VEHICLE_MEMORY, vehicle)):
        m.append(v)
        del m[:-12]
    story = hit_kopya_story(g, vehicle)
    tail = hit_kopya_tail()
    prompt = hit_kopya_prompt(g, vehicle)
    place = _HKA["geos"][g]["place"]
    a, b, c = es.SLICE_LABELS
    opening = story.split(f"{b}: ")[0][len(f"{a}: "):].strip()
    mid_text = story.split(f"{b}: ")[1].split(f" {c}: ")[0]
    final_text = story.split(f"{c}: ")[1]
    plain = " ".join([opening, mid_text, final_text])
    repeat = (f"coğrafya son {HIT_KOPYA_GEO_BLOCK} (yalnız rastgele) · araç sabit (pickup truck) · olaylar sabit "
              "(hit'in kendisi)")
    base_trace = {"pipeline": "creative", "structured": True, "domain": HIT_KOPYA_DOMAIN, "event": FIRE_TORNADO,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None,
                  "place": place, "count_range": None, "people_running": None, "outcome": "-",
                  "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=HIT_KOPYA_MODE_LABEL,
        camera="hit kamerası (the camera stays fixed); rooftop terrace above a wooded residential area, high vantage",
        opening=opening, mid=("T4", mid_text), final=("U11", final_text), plain=plain, vehicle=vehicle,
        spot="Rooftop terrace above a wooded residential area (hit kopyası, birebir)",
        axes={"sürüm": HIT_KOPYA_SURUM, "coğrafya": f"{hit_kopya_geo_text(g)} ({geo_source})", "araç": vehicle,
              "olaylar": "T4+U11 (hit, sabit)", "kamera modu": "elde, sabit (hit)"},
        repeat=repeat)
    trace = {**trace, "mode": HIT_KOPYA_MOD, "surum": HIT_KOPYA_SURUM, "cografya": g, "axes_source": history_source}
    tb = {"event": FIRE_TORNADO, "geo": g, "geo_source": geo_source, "vehicle": vehicle, "story": story,
          "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = hit_kopya_lines(tb)
    axes_json = hit_kopya_axes_json(g, vehicle, excluded)
    structure = {HIT_KOPYA_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {HIT_KOPYA_MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": None, "kadraj": "çatı",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = hit_kopya_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{HIT_KOPYA_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{HIT_KOPYA_DOMAIN}|none|{FIRE_TORNADO.lower()}|{HIT_KOPYA_SPOT}##HK:{g}|{SKELETON_CAMERA}"
    return {"domain": HIT_KOPYA_DOMAIN, "event": FIRE_TORNADO, "ship": None, "spot": HIT_KOPYA_SPOT, "story": story,
            "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo, "trace": trace,
            "structure": structure, "axes_json": axes_json}


def hit_kopya_camera_issues(text: str, geo: str | None = None) -> list[str]:
    """Kie öncesi son kontrol: HIT_KOPYA_REQUIRED (hit ifadeleri + v3'ün kalabalık/kaçan araba cümleleri) ve seçilen
    H'nin yer metni var ("residential area of <yer>,"); HIT_KOPYA_FORBIDDEN'dan ("pans to follow", "Full action",
    "Until the last frame", "approaches from", "in the distance", "Two people", "two or three people") hiçbiri yok
    (büyük/küçük harf fark etmez). İhlal = gönderilmez."""
    out = []
    text = text or ""
    low = text.lower()
    for need in HIT_KOPYA_REQUIRED:
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [g for g, v in _HKA["geos"].items() if f"residential area of {v['place']}," in text]
    if not places:
        out.append("H1-H5 yer metni yok")
    elif geo is not None and places != [geo]:
        out.append(f"yer metni seçilen coğrafya değil ({geo}: {places})")
    for bad in HIT_KOPYA_FORBIDDEN:
        if bad.lower() in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    return out


def hit_kopya_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin şablondan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure[HIT_KOPYA_MOD]
    if tb.get("surum") == "v4":   # 1 Ara 2026: çeşitlilik sürümü
        return hit_kopya_v4_issues(tb, info)
    if tb.get("geo") not in _HKA["geos"]:
        return [f"coğrafya H1-H5 değil ({tb.get('geo')})"]
    if tb.get("vehicle") not in _HKA["vehicles"]:
        return [f"araç bu modda yok ({tb.get('vehicle')})"]
    story = hit_kopya_story(tb["geo"], tb["vehicle"])
    prompt = hit_kopya_prompt(tb["geo"], tb["vehicle"])
    out = []
    if info.get("style_suffix") != hit_kopya_tail():
        out.append("stil eki hit kopyası değil")
    if info.get("story") != story:
        out.append("hikâye şablonla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt şablonla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += hit_kopya_camera_issues(text, tb["geo"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HIT_KOPYA_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HIT_KOPYA_MAX_WORDS})")
    if len(text) > HIT_KOPYA_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HIT_KOPYA_MAX_CHARS})")
    return out


# ── ⭐ Hit kopyası (orman yangını) (20 Kas 2026, Bahadır) ───────────────────────────────────────────────────────────
# Sebep: orman Yaklaşma v4-v7 testlerinin hiçbiri paylaşılabilir çıkmadı. Kaynak: 9 Eki 2026 21:52 üretimi (19 Eki
# paylaşımı), Kie prompt'u HIT_PROMPTS[es.WILDFIRE]["prompt"] (Notion 3f4d048d-625e-81f9-a10f-eaf888802f52, kayıt
# değişmez). Ateş hortumu Hit kopyasıyla (HIT_KOPYA_ATES) aynı düzen, ayrı sabitler ve fonksiyonlar. GPT çağrılmaz.
# Orman Yaklaşma v7 kodda ve menüde aynen kalır. Kayıt combo "##HKO:G*" (olay çifti değil: normal orman K*/L* ve
# Yaklaşma M*/N* LRU'su etkilenmez) + Eksenler mod=hit_kopya_orman, cografya, arac (v2: + engel, kisi, surum).
# 20 Kas (v2): v1 testi (G6 Şili, SUV) hit'le alakasız ve zayıf çıktı (3 kişi koşuyor, araç durgun, boş arazide
# patlama). Hit'in iskeleti ve dili kalır (alev duvarı yamaçtan inip mahalleye çarpar, balkon, eye level, pans to
# follow); zayıf betler (U dönüşü, ağaç tepeleri) çıktı; 6-8 kişi; ortada düşen adam + önüne devrilen yanan ağaç /
# direk (O1/O2 dönüşümlü, 13 Eki kül bulutu hit'indeki devrilen direklerden esinli); final balkonun dibindeki evin
# çatısı çöker. Yer artık stil ekinde ("a hillside house in {place}"). v1 şablon/listeler/metinler _V1 pasif kopya.
# 21 Kas (v3, Bahadır): v2 testinde (G5 Portekiz, O2 direk, 7 kişi) direk sahnesi ve gerçekçilik iyiydi ama kamera
# sürekli döndüğü için olaylar takip edilemedi ve balkon korkuluğu ilk 3 sn yoktu, sonra şekil değiştirdi. Tek
# değişiklik stil ekinde: "the camera pans to follow the wall of flames" → kamera sokağa sabit + koyu metal korkuluk
# baştan sona kadrajın altında sabit. Hikâye, coğrafya, araç, engel, kişi, LRU aynen. v2 _V2 pasif kopya; engel
# LRU'su v2 + v3 kayıtlarını sayar (engel ekseni aynı, dönüşüm v2'nin son engelinden devam eder).
HIT_KOPYA_ORMAN_MODE_LABEL = "⭐ Hit kopyası (orman yangını)"
HIT_KOPYA_ORMAN_EVENTS = (es.WILDFIRE,)
HIT_KOPYA_ORMAN_DOMAIN = "fire_disasters"
HIT_KOPYA_ORMAN_MOD = "hit_kopya_orman"             # config bayrağı, structure anahtarı, Notion axes.mod
HIT_KOPYA_ORMAN_SURUM = "v3"                         # Notion axes.surum
HIT_KOPYA_ORMAN_SURUM_V2 = "v2"                      # pasif (v2)
HIT_KOPYA_ORMAN_OBSTACLE_SURUMS = ("v2", "v3")       # engel LRU'su bu sürümlerin kayıtlarından (v1'de engel yok)
HIT_KOPYA_ORMAN_VERSION_LINE = "Sürüm: v3 (sabit kamera, sabit korkuluk)"
HIT_KOPYA_ORMAN_VERSION_LINE_V2 = "Sürüm: v2 (6-8 kişi, düşen adam + ağaç/direk, çatı çöker)"   # pasif (v2)
HIT_KOPYA_ORMAN_CAMERA = "sabit kamera (sokağa sabit), korkuluk kadrajın altında"   # ✋ Onay "Kamera:" satırı
HIT_KOPYA_ORMAN_CAMERA_V2 = ("hit kamerası (the camera pans to follow the wall of flames); balcony of a hillside "
                             "house, eye level, normal lens")   # pasif (v2)
HIT_KOPYA_ORMAN_CAMERA_AXIS = "sabit (sokağa sabit), korkuluk altta"   # Eksenler "kamera modu"
HIT_KOPYA_ORMAN_CAMERA_AXIS_V2 = "elde, alevleri takip (hit)"         # pasif (v2)
HIT_KOPYA_ORMAN_SPOT_LABEL = "Balcony of a hillside house (hit kopyası v3)"
HIT_KOPYA_ORMAN_SPOT_LABEL_V2 = "Balcony of a hillside house (hit kopyası v2)"   # pasif (v2)
HIT_KOPYA_ORMAN_SOURCE = "Kaynak: 9 Eki 21:52 üretimi (19 Eki paylaşımı, 5,4M), iskelet ve dil"
HIT_KOPYA_ORMAN_SOURCE_V1 = "Kaynak: 9 Eki 21:52 üretimi (19 Eki paylaşımı, 3M), birebir"   # pasif (v1)
HIT_KOPYA_ORMAN_MAX_WORDS = 230
HIT_KOPYA_ORMAN_MAX_CHARS = 1400
HIT_KOPYA_ORMAN_GEO_BLOCK = 3
HIT_KOPYA_ORMAN_GEO_SEED = ("G4",)   # 20 Kas Kanada paylaşımıyla benzemesin: geçmişin en başına G4 "kullanıldı"
HIT_KOPYA_ORMAN_VEHICLE_BLOCK = 2
HIT_KOPYA_ORMAN_OBSTACLE_BLOCK = 1   # iki engel: son 1 elenir = dönüşümlü
HIT_KOPYA_ORMAN_SPOT = "balcony of a hillside house"   # hit kaydının (K5+L4) yeri
HIT_KOPYA_ORMAN_PEOPLE_COUNT = {"Six": 6, "Seven": 7, "Eight": 8}
HIT_KOPYA_ORMAN_OBSTACLE_NAMES = {"O1": "yanan ağaç", "O2": "yanan direk"}
HIT_KOPYA_ORMAN = {
    "geos": {
        "G1": {"name": "Kaliforniya", "place": "a Californian suburb"},
        "G2": {"name": "Avustralya", "place": "an Australian bush town"},
        "G3": {"name": "Yunanistan", "place": "a Greek village"},
        "G4": {"name": "Kanada", "place": "a Canadian mountain town"},
        "G5": {"name": "Portekiz", "place": "a Portuguese village"},
        "G6": {"name": "Şili", "place": "a Chilean town"},
    },
    "vehicles": ("a white van", "a pickup truck", "an SUV"),   # artikeliyle; Onay ve Eksenler'de artikelsiz ad
    "obstacles": {"O1": "burning tree", "O2": "burning power pole"},
    "people": ("Six", "Seven", "Eight"),   # rastgele (LRU yok); Eksenler'de 6/7/8
    # Bahadır'ın v2 metni, birebir; v3 (21 Kas): yalnız kamera parçası değişti (sabit kamera + sabit korkuluk)
    "template": (
        "0-4s: A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, "
        "igniting roofs and trees. {people} people run desperately up the street toward the camera, scattering to "
        "escape the rapidly encroaching inferno, as {vehicle} speeds past them. 4-9s: One man trips and falls on the "
        "road; right in front of him a {obstacle} crashes down in a burst of sparks, and he scrambles up and keeps "
        "running. 9-15s: The flames reach the house right below the balcony and its roof caves in, a fountain of "
        "sparks bursting up toward the camera. Handheld footage shot by a person standing on a balcony of a hillside "
        "house in {place} overlooking the street and the burning slope, eye level, normal lens; slight hand shake, "
        "the camera stays fixed on the street; a dark metal balcony railing stays fixed at the bottom of the frame "
        "the whole time; no zoom, no cuts. Bystanders wear civilian clothes, never "
        "hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the "
        "weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags."),
    "tail_start": "Handheld footage shot by a person standing on a balcony",
}
HIT_KOPYA_ORMAN_CAMERA_OLD_V2 = "slight hand shake, the camera pans to follow the wall of flames; no zoom, no cuts."
HIT_KOPYA_ORMAN_CAMERA_NEW = ("slight hand shake, the camera stays fixed on the street; a dark metal balcony railing "
                              "stays fixed at the bottom of the frame the whole time; no zoom, no cuts.")
HIT_KOPYA_ORMAN_REQUIRED = ("sweeps down the forested slope and slams into the edge of the neighborhood",
                            "run desperately up the street toward the camera", "trips and falls",
                            "right in front of him", "scrambles up and keeps running", "its roof caves in",
                            "the camera stays fixed on the street", "railing stays fixed at the bottom of the frame",
                            "never glossy or CGI")
HIT_KOPYA_ORMAN_FORBIDDEN = ("U-turn", "their tops exploding", "Full action", "Until the last frame", "big in frame",
                             "From the very first frame", "the edge of a", "the edge of an", "onto him",
                             "on top of him", "pans to follow")
HIT_KOPYA_ORMAN_WARNING = ("⚠️ Hit karşılaştırması: alev duvarı ilk saniyelerde mahalleye çarpıyor mu, düşen adam ve "
                           "önüne devrilen ağaç/direk yakın ve net mi, çatı çöküyor mu, korkuluk baştan sona aynı yerde "
                           "ve aynı şekilde mi?")
# ── pasif (v2, 21 Kas 892fdf9): Bahadır'ın v2 metni, kamera alev duvarını takip eder ──
HIT_KOPYA_ORMAN_V2 = {
    "geos": {
        "G1": {"name": "Kaliforniya", "place": "a Californian suburb"},
        "G2": {"name": "Avustralya", "place": "an Australian bush town"},
        "G3": {"name": "Yunanistan", "place": "a Greek village"},
        "G4": {"name": "Kanada", "place": "a Canadian mountain town"},
        "G5": {"name": "Portekiz", "place": "a Portuguese village"},
        "G6": {"name": "Şili", "place": "a Chilean town"},
    },
    "vehicles": ("a white van", "a pickup truck", "an SUV"),
    "obstacles": {"O1": "burning tree", "O2": "burning power pole"},
    "people": ("Six", "Seven", "Eight"),
    "template": (
        "0-4s: A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, "
        "igniting roofs and trees. {people} people run desperately up the street toward the camera, scattering to "
        "escape the rapidly encroaching inferno, as {vehicle} speeds past them. 4-9s: One man trips and falls on the "
        "road; right in front of him a {obstacle} crashes down in a burst of sparks, and he scrambles up and keeps "
        "running. 9-15s: The flames reach the house right below the balcony and its roof caves in, a fountain of "
        "sparks bursting up toward the camera. Handheld footage shot by a person standing on a balcony of a hillside "
        "house in {place} overlooking the street and the burning slope, eye level, normal lens; slight hand shake, "
        "the camera pans to follow the wall of flames; no zoom, no cuts. Bystanders wear civilian clothes, never "
        "hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the "
        "weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags."),
    "tail_start": "Handheld footage shot by a person standing on a balcony",
}
HIT_KOPYA_ORMAN_REQUIRED_V2 = ("sweeps down the forested slope and slams into the edge of the neighborhood",
                               "run desperately up the street toward the camera", "trips and falls",
                               "right in front of him", "scrambles up and keeps running", "its roof caves in",
                               "the camera pans to follow the wall of flames", "never glossy or CGI")
HIT_KOPYA_ORMAN_FORBIDDEN_V2 = ("U-turn", "their tops exploding", "Full action", "Until the last frame",
                                "big in frame", "From the very first frame", "the edge of a", "the edge of an",
                                "onto him", "on top of him")
HIT_KOPYA_ORMAN_WARNING_V2 = ("⚠️ Hit karşılaştırması: alev duvarı ilk saniyelerde mahalleye çarpıyor mu, düşen adam "
                              "ve önüne devrilen ağaç/direk yakın ve net mi, çatı çöküyor mu?")
HIT_KOPYA_ORMAN_CONFIRM_DESC = ("9 Eki orman hit'inin (19 Eki paylaşımı, 5,4M) iskeleti ve dili; zayıf betler "
                                "çıkarıldı. Alev duvarı yamaçtan inip mahalleye çarpar, 6-8 kişi kameraya doğru kaçar, "
                                "yanlarından bir araç hızla geçer; kaçan bir adam düşer, hemen önüne yanan ağaç ya da "
                                "yanan elektrik direği (dönüşümlü) devrilir, adam kalkıp kaçmaya devam eder; final: "
                                "balkonun dibindeki evin çatısı çöker. Coğrafya (G1-G6) ve araç değişir. Hikâye için "
                                "GPT çağrılmaz.")
# ── pasif (v1, 20 Kas 7df29b5): hit prompt'u kelimesi kelimesine, yalnız "the edge of {place}" + "The {vehicle}" ──
HIT_KOPYA_ORMAN_V1 = {
    "geos": {
        "G1": {"name": "Kaliforniya", "place": "a Californian hillside suburb"},
        "G2": {"name": "Avustralya", "place": "an Australian bush town"},
        "G3": {"name": "Yunanistan", "place": "a Greek hillside village"},
        "G4": {"name": "Kanada", "place": "a Canadian mountain town"},
        "G5": {"name": "Portekiz", "place": "a Portuguese hillside village"},
        "G6": {"name": "Şili", "place": "a Chilean hillside town"},
    },
    "vehicles": ("white van", "pickup truck", "SUV"),
    "template": (
        "0-4s: A towering wall of flames sweeps down the forested slope and slams into the edge of {place}, "
        "igniting roofs and trees. Five people run desperately, scattering in various directions to "
        "escape the rapidly encroaching inferno. 4-9s: The {vehicle} accelerates, executing a sharp U-turn and "
        "leaves the scene, just as the flames close in behind. 9-15s: The advancing fire consumes an entire line "
        "of trees, their tops exploding into fiery embers, rising into the swirling sky. Handheld footage shot by "
        "a person standing on a balcony of a hillside house overlooking the street and the burning slope, eye "
        "level, normal lens; slight hand shake, the camera pans to follow the wall of flames; no zoom, no cuts. "
        "Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service "
        "uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No "
        "readable signs, text or flags."),
    "tail_start": "Handheld footage shot by a person standing on a balcony",
}
HIT_KOPYA_ORMAN_REQUIRED_V1 = ("sweeps down the forested slope and slams into the edge of",
                               "rapidly encroaching inferno", "sharp U-turn",
                               "the camera pans to follow the wall of flames", "never glossy or CGI")
HIT_KOPYA_ORMAN_FORBIDDEN_V1 = ("Full action", "Until the last frame", "big in frame", "From the very first frame",
                                "never along the asphalt")
HIT_KOPYA_ORMAN_WARNING_V1 = ("⚠️ Hit karşılaştırması: alev duvarı ilk saniyelerde yamaçtan inip mahalleye çarpıyor "
                              "mu, video 19 Eki hit'iyle boy ölçüşür mü?")
HIT_KOPYA_ORMAN_CONFIRM_DESC_V1 = ("9 Eki 21:52 üretiminin (19 Eki paylaşımı, 3M) Kie prompt'u kelimesi kelimesine; "
                                   "sadece coğrafya (G1-G6) ve araç değişir. Alev duvarı ormanlık yamaçtan inip "
                                   "mahalleye çarpar, insanlar kaçar, araç U dönüşü yapıp kaçar, ağaç sırası tepeden "
                                   "kıvılcım saçarak yanar. Yamaç evinin balkonu, kamera alevleri takip eder. Hikâye "
                                   "için GPT çağrılmaz.")
_HKO = HIT_KOPYA_ORMAN
_HIT_KOPYA_ORMAN_GEO_MEMORY: list[str] = []
_HIT_KOPYA_ORMAN_VEHICLE_MEMORY: list[str] = []
_HIT_KOPYA_ORMAN_OBSTACLE_MEMORY: list[str] = []


def hit_kopya_orman_is_active(event: str | None) -> bool:
    return event in HIT_KOPYA_ORMAN_EVENTS


def hit_kopya_orman_vehicle_names() -> list[str]:
    """Artikelsiz araç adları (Onay, Eksenler, LRU): white van, pickup truck, SUV."""
    return [v.split(" ", 1)[1] for v in _HKO["vehicles"]]


def _hit_kopya_orman_vehicle_phrase(name: str) -> str:
    return _HKO["vehicles"][hit_kopya_orman_vehicle_names().index(name)]


def _hit_kopya_orman_people_word(n: int) -> str:
    return next(w for w, k in HIT_KOPYA_ORMAN_PEOPLE_COUNT.items() if k == n)


def _hit_kopya_orman_split() -> tuple[str, str]:
    t = _HKO["template"]
    i = t.index(" " + _HKO["tail_start"])
    return t[:i], t[i + 1:]


def _hit_kopya_orman_check(geo: str, vehicle: str, obstacle: str = "O1", people: int = 6) -> None:
    if geo not in _HKO["geos"]:
        raise es.StructureError(f"{HIT_KOPYA_ORMAN_MODE_LABEL}: {geo} bu modda yok (coğrafya G1-G6)")
    if vehicle not in hit_kopya_orman_vehicle_names():
        raise es.StructureError(f"{HIT_KOPYA_ORMAN_MODE_LABEL}: araç bu modda yok ({vehicle})")
    if obstacle not in _HKO["obstacles"]:
        raise es.StructureError(f"{HIT_KOPYA_ORMAN_MODE_LABEL}: engel bu modda yok ({obstacle})")
    if people not in HIT_KOPYA_ORMAN_PEOPLE_COUNT.values():
        raise es.StructureError(f"{HIT_KOPYA_ORMAN_MODE_LABEL}: kişi sayısı 6-8 değil ({people})")


def hit_kopya_orman_tail(geo: str) -> str:
    """Stil eki (balkon kamerası); v2'de yer ({place}) burada."""
    _hit_kopya_orman_check(geo, hit_kopya_orman_vehicle_names()[0])
    return _hit_kopya_orman_split()[1].format(place=_HKO["geos"][geo]["place"])


def hit_kopya_orman_story(geo: str, vehicle: str, obstacle: str, people: int) -> str:
    """Zaman etiketli hikâye (stil ekinden önceki kısım): {people}, {vehicle} (artikelli), {obstacle} dolar."""
    _hit_kopya_orman_check(geo, vehicle, obstacle, people)
    return _hit_kopya_orman_split()[0].format(people=_hit_kopya_orman_people_word(people),
                                              vehicle=_hit_kopya_orman_vehicle_phrase(vehicle),
                                              obstacle=_HKO["obstacles"][obstacle])


def hit_kopya_orman_prompt(geo: str, vehicle: str, obstacle: str, people: int) -> str:
    """Prompt = şablon (birebir), yalnız yer tutucular dolar. join_story_and_style ile aynı metin."""
    from core.creative_engine import join_story_and_style
    return join_story_and_style(hit_kopya_orman_story(geo, vehicle, obstacle, people), hit_kopya_orman_tail(geo))


def hit_kopya_orman_axes_history(records: list | None, key: str,
                                 surum: str | tuple[str, ...] | None = None) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun `key` değerleri; okunamadıysa None. surum
    verilirse yalnız o sürüm(ler)in kayıtları (engel: v2 + v3, HIT_KOPYA_ORMAN_OBSTACLE_SURUMS)."""
    surums = (surum,) if isinstance(surum, str) else surum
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
        if (isinstance(axes, dict) and data.get("event") in HIT_KOPYA_ORMAN_EVENTS
                and axes.get("mod") == HIT_KOPYA_ORMAN_MOD and axes.get(key)
                and (surums is None or axes.get("surum") in surums)):
            out.append(axes[key])
    return out


def hit_kopya_orman_choose_geo(used: list[str] | None = None, rng=None) -> str:
    """Son 3 coğrafya elenir; geçmişin en başında G4 tohumu (20 Kas Kanada paylaşımı)."""
    seen = list(HIT_KOPYA_ORMAN_GEO_SEED) + list(_HIT_KOPYA_ORMAN_GEO_MEMORY if used is None else used)
    return _block_pick(list(_HKO["geos"]), seen, HIT_KOPYA_ORMAN_GEO_BLOCK, rng)


def hit_kopya_orman_choose_vehicle(used: list[str] | None = None, rng=None) -> str:
    return _block_pick(hit_kopya_orman_vehicle_names(),
                       list(_HIT_KOPYA_ORMAN_VEHICLE_MEMORY if used is None else used),
                       HIT_KOPYA_ORMAN_VEHICLE_BLOCK, rng)


def hit_kopya_orman_choose_obstacle(used: list[str] | None = None, rng=None) -> str:
    """Son 1 engel elenir: O1 / O2 dönüşümlü."""
    return _block_pick(list(_HKO["obstacles"]), list(_HIT_KOPYA_ORMAN_OBSTACLE_MEMORY if used is None else used),
                       HIT_KOPYA_ORMAN_OBSTACLE_BLOCK, rng)


def hit_kopya_orman_lines(tb: dict) -> str:
    """✋ Onay satırları: mod, sürüm, kaynak, coğrafya, araç, kişi, engel, kamera, kelime/karakter, eksenler + tekrar
    önleme, hit karşılaştırması."""
    text = tb["prompt"]
    g = _HKO["geos"][tb["geo"]]
    lines = [
        f"Mod: {HIT_KOPYA_ORMAN_MODE_LABEL}",
        HIT_KOPYA_ORMAN_VERSION_LINE,
        HIT_KOPYA_ORMAN_SOURCE,
        f"Coğrafya: {tb['geo']} {g['name']} «{g['place']}»",
        f"Araç: {tb['vehicle']}",
        f"Kişi: {tb['people']}",
        f"Engel: {tb['obstacle']} {HIT_KOPYA_ORMAN_OBSTACLE_NAMES[tb['obstacle']]}",
        f"Kamera: {HIT_KOPYA_ORMAN_CAMERA}",   # v3 (21 Kas): sabit kamera + sabit korkuluk
        f"Kelime: {len(text.split())} (en fazla {HIT_KOPYA_ORMAN_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {HIT_KOPYA_ORMAN_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(HIT_KOPYA_ORMAN_WARNING)
    return "\n".join(lines)


def hit_kopya_orman_axes_json(geo: str, vehicle: str, obstacle: str, people: int, excluded: dict | None = None) -> str:
    import core.axes_history as ah
    axes = {"spot": HIT_KOPYA_ORMAN_SPOT, "view": None, "light": None, "vehicle": vehicle, "people": people,
            "beats": f"HKO:{geo}", "mod": HIT_KOPYA_ORMAN_MOD, "cografya": geo, "arac": vehicle, "engel": obstacle,
            "kisi": people, "surum": HIT_KOPYA_ORMAN_SURUM}
    return ah.axes_json(es.WILDFIRE, axes, excluded)


def hit_kopya_orman_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                                records: list | None = None, rng=None, history_source: str = "bellek") -> dict:
    """⭐ Hit kopyası (orman yangını) v3 sahnesi: GPT yok, normal hat yok. records = Notion "Eksenler" ham kayıtları
    (None = okunamadı / yükleyici yok: süreç hafızası). Coğrafya son 3 (G4 tohum), araç son 2 (v1 kayıtları da
    sayılır), engel son 1 (v2 + v3 kayıtları), kişi rastgele 6-8. structure["hit_kopya_orman"] Kie öncesi son
    denetimin (submit_issues) kaynağıdır."""
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, HIT_KOPYA_ORMAN_DOMAIN) or not hit_kopya_orman_is_active(event):
        raise es.StructureError(f"{HIT_KOPYA_ORMAN_MODE_LABEL} kurulamadı: {domain} / {event}")
    r = rng or random
    geo_used = hit_kopya_orman_axes_history(records, "cografya")
    vehicle_used = hit_kopya_orman_axes_history(records, "arac")
    obstacle_used = hit_kopya_orman_axes_history(records, "engel", HIT_KOPYA_ORMAN_OBSTACLE_SURUMS)
    geo = hit_kopya_orman_choose_geo(geo_used, r)
    vehicle = hit_kopya_orman_choose_vehicle(vehicle_used, r)
    obstacle = hit_kopya_orman_choose_obstacle(obstacle_used, r)
    people = HIT_KOPYA_ORMAN_PEOPLE_COUNT[r.choice(_HKO["people"])]
    for m, v in ((_HIT_KOPYA_ORMAN_GEO_MEMORY, geo), (_HIT_KOPYA_ORMAN_VEHICLE_MEMORY, vehicle),
                 (_HIT_KOPYA_ORMAN_OBSTACLE_MEMORY, obstacle)):
        m.append(v)
        del m[:-12]
    story = hit_kopya_orman_story(geo, vehicle, obstacle, people)
    tail = hit_kopya_orman_tail(geo)
    prompt = hit_kopya_orman_prompt(geo, vehicle, obstacle, people)
    g = _HKO["geos"][geo]
    a, b, c = es.SLICE_LABELS
    opening = story.split(f"{b}: ")[0][len(f"{a}: "):].strip()
    mid_text = story.split(f"{b}: ")[1].split(f" {c}: ")[0]
    final_text = story.split(f"{c}: ")[1]
    plain = " ".join([opening, mid_text, final_text])
    seen_geo = list(HIT_KOPYA_ORMAN_GEO_SEED) + list(geo_used if geo_used is not None
                                                     else _HIT_KOPYA_ORMAN_GEO_MEMORY[:-1])
    seen_veh = list(vehicle_used if vehicle_used is not None else _HIT_KOPYA_ORMAN_VEHICLE_MEMORY[:-1])
    seen_obs = list(obstacle_used if obstacle_used is not None else _HIT_KOPYA_ORMAN_OBSTACLE_MEMORY[:-1])
    repeat = (f"coğrafya son {HIT_KOPYA_ORMAN_GEO_BLOCK}, G4 tohum · araç son {HIT_KOPYA_ORMAN_VEHICLE_BLOCK} · "
              f"engel son {HIT_KOPYA_ORMAN_OBSTACLE_BLOCK} · kişi rastgele 6-8")
    base_trace = {"pipeline": "creative", "structured": True, "domain": HIT_KOPYA_ORMAN_DOMAIN, "event": es.WILDFIRE,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None,
                  "place": g["place"], "count_range": [6, 8], "people_running": people, "outcome": "-",
                  "recent_count": 0}
    obs_label = f"{obstacle} {HIT_KOPYA_ORMAN_OBSTACLE_NAMES[obstacle]}"
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=HIT_KOPYA_ORMAN_MODE_LABEL,
        camera=HIT_KOPYA_ORMAN_CAMERA,
        opening=opening, mid=(obstacle, mid_text), final=("F", final_text), plain=plain, vehicle=vehicle,
        spot=HIT_KOPYA_ORMAN_SPOT_LABEL,
        axes={"sürüm": HIT_KOPYA_ORMAN_SURUM, "coğrafya": f"{geo} {g['name']}", "araç": vehicle, "kişi": people,
              "engel": obs_label, "final": "çatı çöker", "kamera modu": HIT_KOPYA_ORMAN_CAMERA_AXIS},
        repeat=repeat)
    trace = {**trace, "mode": HIT_KOPYA_ORMAN_MOD, "cografya": geo, "engel": obstacle,
             "surum": HIT_KOPYA_ORMAN_SURUM, "axes_source": history_source}
    tb = {"event": es.WILDFIRE, "geo": geo, "vehicle": vehicle, "obstacle": obstacle, "people": people,
          "story": story, "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = hit_kopya_orman_lines(tb)
    excluded = {"cografya": [x for x in _HKO["geos"] if x in seen_geo[-HIT_KOPYA_ORMAN_GEO_BLOCK:]],
                "arac": [x for x in hit_kopya_orman_vehicle_names() if x in seen_veh[-HIT_KOPYA_ORMAN_VEHICLE_BLOCK:]],
                "engel": [x for x in _HKO["obstacles"] if x in seen_obs[-HIT_KOPYA_ORMAN_OBSTACLE_BLOCK:]]}
    axes_json = hit_kopya_orman_axes_json(geo, vehicle, obstacle, people, excluded)
    structure = {HIT_KOPYA_ORMAN_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {HIT_KOPYA_ORMAN_MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": people, "kadraj": "balkon",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = hit_kopya_orman_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{HIT_KOPYA_ORMAN_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{HIT_KOPYA_ORMAN_DOMAIN}|none|{es.WILDFIRE.lower()}|{HIT_KOPYA_ORMAN_SPOT}##HKO:{geo}|"
             f"{SKELETON_CAMERA}")
    return {"domain": HIT_KOPYA_ORMAN_DOMAIN, "event": es.WILDFIRE, "ship": None, "spot": HIT_KOPYA_ORMAN_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def hit_kopya_orman_camera_issues(text: str, geo: str | None = None) -> list[str]:
    """Kie öncesi son kontrol: HIT_KOPYA_ORMAN_REQUIRED ifadelerinin hepsi ve seçilen G'nin place metni var;
    HIT_KOPYA_ORMAN_FORBIDDEN'dan ("U-turn", "their tops exploding", "Full action", "Until the last frame", "big in
    frame", "From the very first frame", "the edge of a", "the edge of an", "onto him", "on top of him", "pans to
    follow") hiçbiri yok
    (büyük/küçük harf fark etmez). İhlal = gönderilmez."""
    out = []
    text = text or ""
    low = text.lower()
    for need in HIT_KOPYA_ORMAN_REQUIRED:
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [g for g, v in _HKO["geos"].items() if v["place"] in text]
    if not places:
        out.append("G1-G6 yer metni yok")
    elif geo is not None and places != [geo]:
        out.append(f"yer metni seçilen coğrafya değil ({geo}: {places})")
    for bad in HIT_KOPYA_ORMAN_FORBIDDEN:
        if bad.lower() in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    return out


def hit_kopya_orman_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin şablondan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure[HIT_KOPYA_ORMAN_MOD]
    if tb.get("geo") not in _HKO["geos"]:
        return [f"coğrafya G1-G6 değil ({tb.get('geo')})"]
    if tb.get("vehicle") not in hit_kopya_orman_vehicle_names():
        return [f"araç bu modda yok ({tb.get('vehicle')})"]
    if tb.get("obstacle") not in _HKO["obstacles"]:
        return [f"engel O1/O2 değil ({tb.get('obstacle')})"]
    if tb.get("people") not in HIT_KOPYA_ORMAN_PEOPLE_COUNT.values():
        return [f"kişi sayısı 6-8 değil ({tb.get('people')})"]
    args = (tb["geo"], tb["vehicle"], tb["obstacle"], tb["people"])
    story = hit_kopya_orman_story(*args)
    prompt = hit_kopya_orman_prompt(*args)
    out = []
    if info.get("style_suffix") != hit_kopya_orman_tail(tb["geo"]):
        out.append("stil eki hit kopyası değil")
    if info.get("story") != story:
        out.append("hikâye şablonla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt şablonla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += hit_kopya_orman_camera_issues(text, tb["geo"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HIT_KOPYA_ORMAN_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HIT_KOPYA_ORMAN_MAX_WORDS})")
    if len(text) > HIT_KOPYA_ORMAN_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HIT_KOPYA_ORMAN_MAX_CHARS})")
    return out


# ── ⭐ Hit kopyası (ani sel) (21 Kas 2026, Bahadır) ──────────────────────────────────────────────────────────────────
# Kaynak: 4 Kas 2026 01:57 üretimi (5 Kas paylaşımı, 355K izlenme), V12+D17, north_european_seaside. Orman Hit
# kopyasıyla (HIT_KOPYA_ORMAN) aynı düzen, ayrı sabitler ve fonksiyonlar. GPT çağrılmaz, metni tamamen kod üretir.
# Şablon Bahadır'ın metni, süslü parantez dışı birebir: {People} (Five/Six/Seven), {M} (4-9s, {vehicle} ile M1-M3),
# {F} (9-15s, F1-F3; otobüs ve bina/cephe yıkımı yok), {SETTING} (sel olayının 6 görünüm metni, view_district ile
# aynen), {LIGHT} (sel olayının ışık havuzu, aynen). Menü: Şehir Afeti → ⭐ Hit kopyası (ani sel) → 6 görünüm + 🎲
# Rastgele. LRU: görünüm (rastgele) son 2, M son 1, F son 2, araç son 1, ışık son 1, kişi son 1. Kadraj ve ön plan
# sabit (çatı, boş ön plan); LRU onlara dokunmaz. Kayıt combo "##HKS:<görünüm>" (olay çifti / görünüm değil: normal
# sel LRU'su etkilenmez) + Eksenler mod=hit_kopya_sel; normal eksen anahtarları (spot/view/light/vehicle/people/
# beats) boş yazılır ki normal sel hattının LRU'su bu kayıtları saymasın.
HIT_KOPYA_SEL_MODE_LABEL = "⭐ Hit kopyası (ani sel)"
HIT_KOPYA_SEL_EVENTS = (es.FLOOD,)
HIT_KOPYA_SEL_DOMAIN = "urban_city_disasters"
HIT_KOPYA_SEL_MOD = "hit_kopya_sel"                  # config bayrağı, structure anahtarı, Notion axes.mod
HIT_KOPYA_SEL_SURUM = "v1"                           # Notion axes.surum
HIT_KOPYA_SEL_VERSION_LINE = "Sürüm: hit_sel v1"
HIT_KOPYA_SEL_CAMERA = "sabit çatı, boş ön plan (hit ile aynı)"   # ✋ Onay "Kamera:" satırı
HIT_KOPYA_SEL_CAMERA_AXIS = "sabit çatı, boş ön plan"             # Eksenler "kamera modu"
HIT_KOPYA_SEL_SPOT = "flat rooftop above a dense downtown street"   # hit kaydının kamera yeri (combo)
HIT_KOPYA_SEL_SPOT_LABEL = "Flat rooftop above a dense downtown street (hit kopyası)"
HIT_KOPYA_SEL_SOURCE = ("Kaynak: 4 Kas 01:57 üretimi (5 Kas paylaşımı, 355K), V12+D17, north_european_seaside, "
                        "iskelet ve dil")
HIT_KOPYA_SEL_MAX_WORDS = 230
HIT_KOPYA_SEL_MAX_CHARS = 1400
HIT_KOPYA_SEL_VIEW_BLOCK = 2      # yalnız 🎲 Rastgele'de; menüden seçilen görünüm aynen
HIT_KOPYA_SEL_MID_BLOCK = 1
HIT_KOPYA_SEL_FINAL_BLOCK = 2
HIT_KOPYA_SEL_VEHICLE_BLOCK = 1
HIT_KOPYA_SEL_LIGHT_BLOCK = 1
HIT_KOPYA_SEL_PEOPLE_BLOCK = 1
HIT_KOPYA_SEL_PEOPLE_COUNT = {"Five": 5, "Six": 6, "Seven": 7}
HIT_KOPYA_SEL = {
    "people": ("Five", "Six", "Seven"),
    "vehicles": ("orange delivery truck", "green delivery van", "white SUV"),
    "mids": {
        "M1": "The {vehicle} floats free and is carried fast down the middle of the street.",
        "M2": "The {vehicle} is caught by the current, turns sideways and is dragged down the street.",
        "M3": "The {vehicle} is lifted, spins around and slams into the parked cars along the street.",
    },
    "finals": {
        "F1": "The surge lifts the parked cars and carries them down the street, crashing into each other.",
        "F2": "The surge flips a parked car onto its roof and carries it down the street.",
        "F3": "The surge tips a large box truck onto its side and pushes it along the street.",
    },
    # Bahadır'ın metni, süslü parantez dışı birebir
    "template": (
        "0-4s: A waist-high wall of brown muddy floodwater surges into the street. {People} people immediately flee "
        "from the overpowering surge. 4-9s: Water rises past the car windows. {M} 9-15s: A second surge, first-floor "
        "high, slams in. {F} Handheld footage filmed on a flat rooftop above a dense downtown street, high vantage; "
        "slight hand shake, the camera stays fixed, tilting only slightly, never descending, the floodwater always in "
        "frame, an empty foreground; one continuous shot, no zoom, no cuts, no person or face close to the camera. All "
        "people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves "
        "in real time, never in slow motion, people run at full speed. Setting: {SETTING}, in {LIGHT}, no readable "
        "signs, text or flags."),
    "tail_start": "Handheld footage filmed on a flat rooftop",
}
HIT_KOPYA_SEL_WATER = ("A waist-high wall of brown muddy floodwater surges into the street.",
                       "Water rises past the car windows.", "A second surge, first-floor high, slams in.")
HIT_KOPYA_SEL_REQUIRED = HIT_KOPYA_SEL_WATER + ("the camera stays fixed", "an empty foreground", "never CGI")
HIT_KOPYA_SEL_FORBIDDEN = ("bus", "GPT")                         # tüm çıktıda, alt dize
HIT_KOPYA_SEL_BEAT_FORBIDDEN = ("building", "facade", "collapse")  # yalnız M ve F cümlelerinde (görünüm metni aynen)
HIT_KOPYA_SEL_NAMES = {"M1": "araç akıntıda sürüklenir", "M2": "araç yan döner, sürüklenir",
                       "M3": "araç döner, park hâlindeki arabalara çarpar",
                       "F1": "park hâlindeki arabalar birbirine çarparak sürüklenir", "F2": "araba ters döner",
                       "F3": "kamyon yan yatar"}
HIT_KOPYA_SEL_WARNING = ("⚠️ Hit karşılaştırması: su duvarı ilk saniyelerde caddeye giriyor mu, insanlar kaçıyor mu, araç "
                         "akıntıyla gidiyor mu, ikinci dalga birinci kat yüksekliğinde mi, kamera çatıda sabit mi?")
HIT_KOPYA_SEL_CONFIRM_DESC = ("5 Kas ani sel hit'inin (355K) iskeleti ve dili. Bel hizasında kahverengi çamurlu su "
                              "duvarı caddeye girer, 5-7 kişi kaçar; su araba camlarını geçer, araç akıntıya kapılır "
                              "(M1-M3); ikinci dalga birinci kat yüksekliğinde çarpar (F1-F3, otobüs ve bina yıkımı "
                              "yok). Çatıdan sabit kamera, boş ön plan. Araç, orta, final, kişi, ışık ✋ Onay "
                              "mesajında. Hikâye için GPT çağrılmaz.")
_HKS = HIT_KOPYA_SEL
_HIT_KOPYA_SEL_MEMORY_KEYS = ("gorunum", "m", "f", "arac", "isik", "kisi")
_HIT_KOPYA_SEL_VIEW_MEMORY: list[str] = []
_HIT_KOPYA_SEL_MID_MEMORY: list[str] = []
_HIT_KOPYA_SEL_FINAL_MEMORY: list[str] = []
_HIT_KOPYA_SEL_VEHICLE_MEMORY: list[str] = []
_HIT_KOPYA_SEL_LIGHT_MEMORY: list[str] = []
_HIT_KOPYA_SEL_PEOPLE_MEMORY: list[str] = []


def hit_kopya_sel_is_active(event: str | None) -> bool:
    return event in HIT_KOPYA_SEL_EVENTS


def hit_kopya_sel_views() -> list[str]:
    """Sel olayının 6 görünümü (skeleton_pipeline.REGION_VIEWS sırası)."""
    from core.skeleton_pipeline import REGION_VIEWS
    return list(REGION_VIEWS)


def hit_kopya_sel_setting(view: str) -> str:
    """{SETTING}: normal sel hattının görünüm cümlesi, aynen (view_district)."""
    from core.skeleton_pipeline import view_district
    return view_district(es.FLOOD, view)


def hit_kopya_sel_lights() -> list[str]:
    """{LIGHT}: sel olayının ışık havuzu, aynen (EVENT_SKELETONS[FLOOD]["weather"])."""
    from core.skeleton_pipeline import EVENT_SKELETONS
    return list(EVENT_SKELETONS[es.FLOOD]["weather"])


def _hit_kopya_sel_check(view: str, vehicle: str, mid: str, final: str, people: int, light: str) -> None:
    if view not in hit_kopya_sel_views():
        raise es.StructureError(f"{HIT_KOPYA_SEL_MODE_LABEL}: görünüm bu modda yok ({view})")
    if vehicle not in _HKS["vehicles"]:
        raise es.StructureError(f"{HIT_KOPYA_SEL_MODE_LABEL}: araç bu modda yok ({vehicle})")
    if mid not in _HKS["mids"]:
        raise es.StructureError(f"{HIT_KOPYA_SEL_MODE_LABEL}: orta M1-M3 değil ({mid})")
    if final not in _HKS["finals"]:
        raise es.StructureError(f"{HIT_KOPYA_SEL_MODE_LABEL}: final F1-F3 değil ({final})")
    if people not in HIT_KOPYA_SEL_PEOPLE_COUNT.values():
        raise es.StructureError(f"{HIT_KOPYA_SEL_MODE_LABEL}: kişi sayısı 5-7 değil ({people})")
    if light not in hit_kopya_sel_lights():
        raise es.StructureError(f"{HIT_KOPYA_SEL_MODE_LABEL}: ışık bu modda yok ({light})")


def hit_kopya_sel_mid(mid: str, vehicle: str) -> str:
    return _HKS["mids"][mid].format(vehicle=vehicle)


def hit_kopya_sel_prompt(view: str, vehicle: str, mid: str, final: str, people: int, light: str) -> str:
    """Prompt = şablon (birebir), yalnız yer tutucular dolar."""
    _hit_kopya_sel_check(view, vehicle, mid, final, people, light)
    word = next(w for w, k in HIT_KOPYA_SEL_PEOPLE_COUNT.items() if k == people)
    return _HKS["template"].format(People=word, M=hit_kopya_sel_mid(mid, vehicle), F=_HKS["finals"][final],
                                   SETTING=hit_kopya_sel_setting(view), LIGHT=light)


def hit_kopya_sel_story(*args) -> str:
    """Zaman etiketli hikâye (stil ekinden önceki kısım)."""
    p = hit_kopya_sel_prompt(*args)
    return p[:p.index(" " + _HKS["tail_start"])]


def hit_kopya_sel_tail(*args) -> str:
    """Stil eki (çatı kamerası + Setting satırı)."""
    p = hit_kopya_sel_prompt(*args)
    return p[p.index(" " + _HKS["tail_start"]) + 1:]


def hit_kopya_sel_axes_history(records: list | None, key: str) -> list | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") in HIT_KOPYA_SEL_EVENTS
                and axes.get("mod") == HIT_KOPYA_SEL_MOD and axes.get(key) not in (None, "")):
            out.append(axes[key])
    return out


def hit_kopya_sel_lines(tb: dict) -> str:
    """✋ Onay satırları: mod, sürüm, kaynak, görünüm, araç, M, F, kişi, ışık, kamera, kelime/karakter, eksenler +
    tekrar önleme, hit karşılaştırması."""
    text = tb["prompt"]
    lines = [
        f"Mod: {HIT_KOPYA_SEL_MODE_LABEL}",
        HIT_KOPYA_SEL_VERSION_LINE,
        HIT_KOPYA_SEL_SOURCE,
        f"Görünüm: {tb['view']} «{hit_kopya_sel_setting(tb['view'])}» ({tb['view_source']})",
        f"Araç: {tb['vehicle']}",
        f"M (4-9s): {tb['mid']} {HIT_KOPYA_SEL_NAMES[tb['mid']]}",
        f"F (9-15s): {tb['final']} {HIT_KOPYA_SEL_NAMES[tb['final']]}",
        f"Kişi: {tb['people']}",
        f"Işık: {tb['light']}",
        f"Kamera: {HIT_KOPYA_SEL_CAMERA}",
        f"Kelime: {len(text.split())} (en fazla {HIT_KOPYA_SEL_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {HIT_KOPYA_SEL_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(HIT_KOPYA_SEL_WARNING)
    return "\n".join(lines)


def hit_kopya_sel_axes_json(tb: dict, excluded: dict | None = None) -> str:
    import core.axes_history as ah
    axes = {"spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": None,
            "mod": HIT_KOPYA_SEL_MOD, "gorunum": tb["view"], "gorunum_kaynak": tb["view_source"],
            "arac": tb["vehicle"], "m": tb["mid"], "f": tb["final"], "isik": tb["light"], "kisi": tb["people"],
            "surum": HIT_KOPYA_SEL_SURUM}
    return ah.axes_json(es.FLOOD, axes, excluded)


def hit_kopya_sel_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                              records: list | None = None, rng=None, history_source: str = "bellek",
                              view: str | None = None) -> dict:
    """⭐ Hit kopyası (ani sel) sahnesi: GPT yok, normal hat yok. view = menüden seçilen görünüm (None = 🎲 Rastgele,
    son 2 elenir). records = Notion "Eksenler" ham kayıtları (None = süreç hafızası). structure["hit_kopya_sel"] Kie
    öncesi son denetimin (submit_issues) kaynağıdır."""
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, HIT_KOPYA_SEL_DOMAIN) or not hit_kopya_sel_is_active(event):
        raise es.StructureError(f"{HIT_KOPYA_SEL_MODE_LABEL} kurulamadı: {domain} / {event}")
    if view is not None and view not in hit_kopya_sel_views():
        raise es.StructureError(f"{HIT_KOPYA_SEL_MODE_LABEL}: görünüm bu modda yok ({view})")
    r = rng or random
    memories = {"gorunum": _HIT_KOPYA_SEL_VIEW_MEMORY, "m": _HIT_KOPYA_SEL_MID_MEMORY,
                "f": _HIT_KOPYA_SEL_FINAL_MEMORY, "arac": _HIT_KOPYA_SEL_VEHICLE_MEMORY,
                "isik": _HIT_KOPYA_SEL_LIGHT_MEMORY, "kisi": _HIT_KOPYA_SEL_PEOPLE_MEMORY}
    seen = {}
    for key, mem in memories.items():
        h = hit_kopya_sel_axes_history(records, key)
        seen[key] = list(mem if h is None else h)
    seen["kisi"] = [next((w for w, k in HIT_KOPYA_SEL_PEOPLE_COUNT.items() if k == n), n) for n in seen["kisi"]]
    axes_spec = (("gorunum", hit_kopya_sel_views(), HIT_KOPYA_SEL_VIEW_BLOCK),
                 ("arac", list(_HKS["vehicles"]), HIT_KOPYA_SEL_VEHICLE_BLOCK),
                 ("m", list(_HKS["mids"]), HIT_KOPYA_SEL_MID_BLOCK),
                 ("f", list(_HKS["finals"]), HIT_KOPYA_SEL_FINAL_BLOCK),
                 ("isik", hit_kopya_sel_lights(), HIT_KOPYA_SEL_LIGHT_BLOCK),
                 ("kisi", list(_HKS["people"]), HIT_KOPYA_SEL_PEOPLE_BLOCK))
    picked, excluded = {}, {}
    for key, ids, block in axes_spec:
        if key == "gorunum" and view is not None:
            picked[key], excluded[key] = view, []
            continue
        picked[key] = _block_pick(ids, seen[key], block, r)
        excluded[key] = [x for x in ids if x in seen[key][-block:]]
    people = HIT_KOPYA_SEL_PEOPLE_COUNT[picked["kisi"]]
    excluded["kisi"] = [HIT_KOPYA_SEL_PEOPLE_COUNT[w] for w in excluded["kisi"]]
    for key, mem in memories.items():
        mem.append(people if key == "kisi" else picked[key])
        del mem[:-12]
    args = (picked["gorunum"], picked["arac"], picked["m"], picked["f"], people, picked["isik"])
    prompt = hit_kopya_sel_prompt(*args)
    story = hit_kopya_sel_story(*args)
    tail = hit_kopya_sel_tail(*args)
    a, b, c = es.SLICE_LABELS
    opening = story.split(f" {b}: ")[0][len(f"{a}: "):].strip()
    mid_text = story.split(f"{b}: ")[1].split(f" {c}: ")[0]
    final_text = story.split(f"{c}: ")[1]
    plain = " ".join([opening, mid_text, final_text])
    view_source = "menü" if view is not None else "rastgele"
    repeat = (f"görünüm son {HIT_KOPYA_SEL_VIEW_BLOCK} (yalnız rastgele) · araç son {HIT_KOPYA_SEL_VEHICLE_BLOCK} · "
              f"M son {HIT_KOPYA_SEL_MID_BLOCK} · F son {HIT_KOPYA_SEL_FINAL_BLOCK} · ışık son "
              f"{HIT_KOPYA_SEL_LIGHT_BLOCK} · kişi son {HIT_KOPYA_SEL_PEOPLE_BLOCK} · kadraj ve ön plan sabit")
    base_trace = {"pipeline": "creative", "structured": True, "domain": HIT_KOPYA_SEL_DOMAIN, "event": es.FLOOD,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": picked["gorunum"], "view_source": view_source,
                  "place": hit_kopya_sel_setting(picked["gorunum"]), "count_range": [5, 7], "people_running": people,
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=HIT_KOPYA_SEL_MODE_LABEL, camera=HIT_KOPYA_SEL_CAMERA,
        opening=opening, mid=(picked["m"], mid_text), final=(picked["f"], final_text), plain=plain,
        vehicle=picked["arac"], spot=HIT_KOPYA_SEL_SPOT_LABEL, weather=picked["isik"],
        axes={"sürüm": HIT_KOPYA_SEL_SURUM, "görünüm": f"{picked['gorunum']} ({view_source})", "araç": picked["arac"],
              "M": picked["m"], "F": picked["f"], "kişi": people, "ışık": picked["isik"],
              "kamera modu": HIT_KOPYA_SEL_CAMERA_AXIS},
        repeat=repeat)
    trace = {**trace, "mode": HIT_KOPYA_SEL_MOD, "surum": HIT_KOPYA_SEL_SURUM, "axes_source": history_source}
    tb = {"event": es.FLOOD, "view": picked["gorunum"], "view_source": view_source, "vehicle": picked["arac"],
          "mid": picked["m"], "final": picked["f"], "people": people, "light": picked["isik"], "story": story,
          "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = hit_kopya_sel_lines(tb)
    axes_json = hit_kopya_sel_axes_json(tb, excluded)
    structure = {HIT_KOPYA_SEL_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {HIT_KOPYA_SEL_MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": people, "kadraj": "çatı",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = hit_kopya_sel_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{HIT_KOPYA_SEL_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{HIT_KOPYA_SEL_DOMAIN}|none|{es.FLOOD.lower()}|{HIT_KOPYA_SEL_SPOT}##HKS:{picked['gorunum']}|"
             f"{SKELETON_CAMERA}")
    return {"domain": HIT_KOPYA_SEL_DOMAIN, "event": es.FLOOD, "ship": None, "spot": HIT_KOPYA_SEL_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def hit_kopya_sel_text_issues(text: str, mid_text: str | None = None, final_text: str | None = None) -> list[str]:
    """Kie öncesi son kontrol: üç su cümlesi ve kamera ifadeleri birebir var; "bus" ve "GPT" tüm metinde yok; M ve F
    cümlelerinde "building", "facade", "collapse" yok (büyük/küçük harf fark etmez). İhlal = gönderilmez."""
    out = []
    text = text or ""
    for need in HIT_KOPYA_SEL_REQUIRED:
        if need not in text:
            out.append(f'"{need}" eksik')
    for bad in HIT_KOPYA_SEL_FORBIDDEN:
        if bad.lower() in text.lower():
            out.append(f"bu modda olmayan ifade var: {bad}")
    for label, beat in (("M", mid_text), ("F", final_text)):
        for bad in HIT_KOPYA_SEL_BEAT_FORBIDDEN:
            if beat is not None and bad in beat.lower():
                out.append(f"{label} cümlesinde yasak kelime: {bad}")
    return out


def hit_kopya_sel_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin şablondan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure[HIT_KOPYA_SEL_MOD]
    args = (tb.get("view"), tb.get("vehicle"), tb.get("mid"), tb.get("final"), tb.get("people"), tb.get("light"))
    try:
        _hit_kopya_sel_check(*args)
    except es.StructureError as e:
        return [str(e)]
    prompt, story, tail = hit_kopya_sel_prompt(*args), hit_kopya_sel_story(*args), hit_kopya_sel_tail(*args)
    out = []
    if info.get("style_suffix") != tail:
        out.append("stil eki hit kopyası değil")
    if info.get("story") != story:
        out.append("hikâye şablonla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt şablonla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += hit_kopya_sel_text_issues(text, hit_kopya_sel_mid(tb["mid"], tb["vehicle"]), _HKS["finals"][tb["final"]])
    if f"Setting: {hit_kopya_sel_setting(tb['view'])}, in {tb['light']}," not in text:
        out.append("Setting satırı seçilen görünüm + ışık değil")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HIT_KOPYA_SEL_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HIT_KOPYA_SEL_MAX_WORDS})")
    if len(text) > HIT_KOPYA_SEL_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HIT_KOPYA_SEL_MAX_CHARS})")
    return out


# ── ⭐ Hit kopyası (kül bulutu) (24 Kas 2026, Bahadır) ───────────────────────────────────────────────────────────────
# Kaynak: 13 Eki 2026 11:23 üretimi "Pyroclastic Cloud Engulfs Village Street" (13 Eki paylaşımı, 2,1M izlenme).
# Sel ve orman Hit kopyasıyla (HIT_KOPYA_SEL, HIT_KOPYA_ORMAN) aynı düzen, ayrı sabitler ve fonksiyonlar. GPT
# çağrılmaz, metni tamamen kod üretir. Şablon Bahadır'ın metni, süslü parantez dışı birebir (24 Kas kararı: "above
# {place}"; F2'de "blasts" yerine "hurls", çünkü "blast" yasak). {place} = kül bulutu Yaklaşma modunun V1-V6 yer
# metni, aynen (YAKLASMA_KUL_BULUTU["geos"][V]["place"]); {People} Six/Seven/Eight; {M} M1-M2; {F} F1-F2.
# Menü: Volkan → ⭐ Hit kopyası (kül bulutu) → V1-V6 + 🎲 Rastgele + 🔙 Geri. LRU: coğrafya (yalnız rastgele) son 2,
# M son 1, F son 1, kişi son 1; kamera ve ışık sabit. Kayıt combo "##HKK:<V>" (olay çifti yok: normal kül bulutu
# hatlarının LRU'su etkilenmez) + Eksenler mod=hit_kopya_kul; normal eksen anahtarları (spot/view/light/vehicle/
# people) boş yazılır. Mevcut kül bulutu modları (Yaklaşma, yapılandırılmış hat) değişmez.
# 24 Kas (v2, Bahadır; ilk test 3/10: kamera alçak, bulut geç ve birden, patlama bomba gibi, final simsiyah, insanlar
# yakın): yeni şablon (bulut ilk karede, lav arka planda, kamera yamaçta köyün çok üstünde), bu moda özel V1-V6 yer
# metinleri (HIT_KOPYA_KUL_PLACES; Yaklaşma metinleri değişmez), yeni M1-M2 ve F1-F2 (karanlık yok, kalın kahverengi
# kül). v1 şablonu, M, F, yer metinleri ve ilgili satırlar _V1 olarak pasif. Kişi, LRU, menü, callback'ler aynen.
# 24 Kas (v3, Bahadır; Japonya testi: volkan çok yakın ve devasa, "upper third" + "tilting down no more than slightly"
# kamerayı yukarı baktırıp çatı hizasına indirdi, bulut dar sütun gibi aktı, ağaç devrilmesi görünmedi; direk
# Endonezya'da çalıştı): yeni şablon (volkan uzakta ufukta, kamera köye dik aşağı bakar, geniş bulut duvarı), M1-M2
# ikisi de direk (ağaç yok). F1-F2, yer metinleri, kişi, LRU, menü, callback'ler aynen. v2 şablonu, M1-M2 ve ilgili
# satırlar _V2 olarak pasif.
# 24 Kas (v4, Bahadır; v1-v3'te hit prompt'u fazla değiştirildi, sonuçlar kötüleşti): 13 Eki 11:23 hit prompt'u
# KELİMESİ KELİMESİNE (HIT_KOPYA_KUL_HIT_PROMPT); tek fark ilk cümlede "slams into a village street" yerine "slams into
# the street of {place}". {place} = v2 yer metinleri (HIT_KOPYA_KUL_PLACES) aynen. M, F ve kişi ekseni yok (hitteki
# gibi sabit: dört köylü, ağaçlar + direkler, eve çarpma). Menü, coğrafya LRU (yalnız rastgele, son 2), callback'ler
# ve ayrı geçmiş alanları aynen. v3 şablonu, M, F, kişi ekseni, zorunlu/yasak listeleri ve satırlar _V3 olarak pasif.
# 24 Kas (v5, Bahadır; v4 İtalya testinde de kamera alçak kaldı, direk koşanların arkasına devrildi, insanlar durup
# geriye baktı, kamera döndü): hitin işe yarayan cümleleri korunur; kamera yüksekliği (yamaçtaki uzun evin üst kat
# balkonu, geniş açı, dik aşağı), direğin konumu (koşanların önünde, kamera ile aralarında), koşuş yönü (durmadan
# kameraya) ve final (bulut evlere çarpıp kameraya ilerler) açıkça yazılır. {houses} = YALNIZ ev tipi (bu moda özel,
# "hillside" yok; HIT_KOPYA_KUL_HOUSES). M, F, kişi ekseni yok. Menü, coğrafya LRU (yalnız rastgele, son 2),
# callback'ler, ayrı geçmiş alanları aynen. v4 şablonu, v4 yer metinleri (HIT_KOPYA_KUL_PLACES_V4) ve v4 hit
# karşılaştırması _V4 olarak pasif. Kie öncesi denetim: v5 şablonundan bayt bayt + zorunlu/yasak ifadeler.
# 24 Kas (v6, Bahadır; v5'te volkan kenarda kaldı, bulut iki katman oldu, direk uzakta devrildi, kimse düşmedi, ışık
# güneşli çıktı): hit videosunun asıl geometrisi. Kamera köyün hemen üstündeki yamaçta bir evin terasında; köy caddesi
# kameradan dümdüz aşağı, volkana doğru uzanır; volkan karenin tam ortasında, caddenin bittiği yerin hemen arkasında.
# Tek geniş bulut duvarı; bir adam düşer, direk tam önüne kıvılcımla devrilir; bulut caddeden kameraya tırmanıp terası
# kahverengi küle gömer; kül grisi gökyüzü. {houses} = v5 ev metinleri aynen. M, F, kişi ekseni yok. Menü, coğrafya
# LRU, callback'ler, ayrı geçmiş alanları aynen. v5 şablonu, zorunlu/yasak listeleri, denetim ve satırlar _V5 olarak
# pasif. Kie öncesi denetim: v6 şablonundan bayt bayt + v6 zorunlu/yasak ifadeler.
# 24 Kas (v7, Bahadır; hit videosu ile v6 videosu yan yana: hitin görünümünü yaratan, hit prompt'unda coğrafya
# olmadığı için modelin çizdiği seyrek evli, geniş ana yollu kasaba; Avrupa/Japonya ev tarifleri sık, dar sokaklı köy
# çizdirip kamerayı çatıların dibine indiriyor): 13 Eki hit prompt'u (v4) BİREBİR; tek fark "slams into a village
# street" yerine köy yapısını tarif eden ifade (HIT_KOPYA_KUL_TOWN_PHRASE_V7). Coğrafya yalnız V2, V4, V5, V6 (seyrek
# kasabaya uyan dört ülke, {houses} = v5 ev metinleri aynen); V1 İtalya ve V3 Japonya bu modda pasif (menüde yok,
# rastgele yolunda seçilmez, kodda duruyor). Rastgele LRU dört coğrafya içinde son 2. M, F, kişi ekseni yok. Menü
# düzeni, callback'ler, ayrı geçmiş alanları aynen. v6 şablonu, zorunlu/yasak listeleri, denetim ve satırlar _V6
# olarak pasif. Kie öncesi denetim: hit prompt'unun tek ifade değişmiş hâliyle bayt bayt (kelime yasağı yok).
# 25 Kas (v8, Bahadır; v7 Guatemala testinde kamera tuttu ama insanlar volkana koştu, koni kül sütunu arkasında
# kayboldu, direkler insanlar geçtikten sonra devrildi, sahne boştu): kamera/stil cümlesi ve kasaba tarifi v7'deki gibi
# BİREBİR; yalnız aksiyon cümleleri değişti (lav koniden akar, çatılarda izleyenler, dört köylü kameraya koşar, düşen
# adamın tam önüne direk, bulut araçları sürükler ve eve çarpar) ve kasaba cümlesine "{vehicles} parked along the
# roadside, " eklendi (HIT_KOPYA_KUL_VEHICLES, coğrafyaya göre). Coğrafya, menü, LRU, callback, geçmiş alanları aynen.
# v7 şablonu, hit karşılaştırması ve satırlar _V7 olarak pasif. Kie öncesi denetim: v8 şablonundan bayt bayt +
# zorunlu/yasak ifadeler + stil eki = hit stil eki.
HIT_KOPYA_KUL_MODE_LABEL = "⭐ Hit kopyası (kül bulutu)"
HIT_KOPYA_KUL_EVENTS = (es.PYROCLASTIC,)
HIT_KOPYA_KUL_DOMAIN = "volcano_disasters"
HIT_KOPYA_KUL_MOD = "hit_kopya_kul"                  # config bayrağı, structure anahtarı, Notion axes.mod
HIT_KOPYA_KUL_GEO_KEY = "hit_kopya_kul_geo"          # config anahtarı: menüden seçilen V (yoksa 🎲 Rastgele)
HIT_KOPYA_KUL_SURUM = "v8"                           # Notion axes.surum (25 Kas v8)
HIT_KOPYA_KUL_VERSION_LINE = ("Sürüm: hit_kul v8 (v7 kamerası/kasabası birebir + yönlü aksiyon + park halinde araçlar + "
                              "çatılarda izleyenler)")
HIT_KOPYA_KUL_CAMERA = "hit kamerası (tepe terası, volkan üst üçte birde), birebir"   # ✋ Onay
HIT_KOPYA_KUL_CAMERA_AXIS = HIT_KOPYA_KUL_CAMERA   # Eksenler
HIT_KOPYA_KUL_EVENTS_LINE = ("Olaylar: bulut ana yolun ucuna çarpar, lav volkanın konisinden akar · çatılarda insanlar "
                             "izler, dört köylü kameraya koşar · biri düşer, tam önüne direk kıvılcımla devrilir · "
                             "bulut park halindeki araçları sürükler, eve çarpar")   # ✋ Onay
HIT_KOPYA_KUL_PEOPLE = 4                             # "four villagers" (sabit)
HIT_KOPYA_KUL_SURUM_V7 = "v7"                                                                  # pasif (v7)
HIT_KOPYA_KUL_VERSION_LINE_V7 = "Sürüm: hit_kul v7 (hit prompt'u birebir + seyrek kasaba, geniş ana yol)"   # pasif (v7)
HIT_KOPYA_KUL_CAMERA_V7 = "hit kamerası (tepe terası, volkan üst üçte birde), birebir"         # pasif (v7; v8 ile aynı)
HIT_KOPYA_KUL_CAMERA_AXIS_V7 = HIT_KOPYA_KUL_CAMERA_V7                                         # pasif (v7)
HIT_KOPYA_KUL_EVENTS_LINE_V7 = "Olaylar: hit ile birebir (ağaçlar ve direkler devrilir, bulut eve çarpar)"   # pasif (v7)
HIT_KOPYA_KUL_SURUM_V6 = "v6"                                                                  # pasif (v6)
HIT_KOPYA_KUL_VERSION_LINE_V6 = ("Sürüm: hit_kul v6 (hit geometrisi: yamaçtaki ev terası, cadde dümdüz volkana "
                                 "uzanır, volkan ortada)")                                     # pasif (v6)
HIT_KOPYA_KUL_CAMERA_V6 = ("yamaçtaki evin terası, cadde kameradan volkana dümdüz uzanır, volkan karenin ortasında, "
                           "dönmez")                                                           # pasif (v6)
HIT_KOPYA_KUL_CAMERA_AXIS_V6 = HIT_KOPYA_KUL_CAMERA_V6                                         # pasif (v6)
HIT_KOPYA_KUL_EVENTS_LINE_V6 = ("Olaylar: tek geniş bulut duvarı caddenin ucuna çarpar · adam düşer, önüne direk "
                                "kıvılcımla devrilir · bulut caddeden kameraya tırmanıp terası kahverengi küle "
                                "gömer")                                                       # pasif (v6)
HIT_KOPYA_KUL_SURUM_V5 = "v5"                                                                  # pasif (v5)
HIT_KOPYA_KUL_VERSION_LINE_V5 = ("Sürüm: hit_kul v5 (yüksek balkon + geniş açı, direk koşanların önünde, köy vadide "
                                 "düzde)")                                                     # pasif (v5)
HIT_KOPYA_KUL_CAMERA_V5 = "yamaçtaki uzun evin üst kat balkonu, geniş açı, köye dik aşağı bakar, dönmez"   # pasif (v5)
HIT_KOPYA_KUL_CAMERA_AXIS_V5 = HIT_KOPYA_KUL_CAMERA_V5                                         # pasif (v5)
HIT_KOPYA_KUL_EVENTS_LINE_V5 = ("Olaylar: bulut köye çarpar · direk koşanların önüne kıvılcımla devrilir, üstünden "
                                "atlarlar · bulut evlere çarpıp kameraya ilerler")             # pasif (v5)
HIT_KOPYA_KUL_SURUM_V4 = "v4"                                                                  # pasif (v4)
HIT_KOPYA_KUL_VERSION_LINE_V4 = "Sürüm: hit_kul v4 (hit prompt'u birebir, yalnız coğrafya değişir)"   # pasif (v4)
HIT_KOPYA_KUL_CAMERA_V4 = "hit kamerası (tepe terası, volkan üst üçte birde), birebir"         # pasif (v4)
HIT_KOPYA_KUL_CAMERA_AXIS_V4 = "hit kamerası (tepe terası, volkan üst üçte birde), birebir"    # pasif (v4)
HIT_KOPYA_KUL_EVENTS_LINE_V4 = ("Olaylar: hit ile birebir (ağaçlar ve direkler devrilir, bulut eve "
                                "çarpar)")                                                     # pasif (v4)
HIT_KOPYA_KUL_SURUM_V3 = "v3"                                                                  # pasif (v3)
HIT_KOPYA_KUL_VERSION_LINE_V3 = ("Sürüm: hit_kul v3 (volkan ufukta, kamera dik aşağı bakar, geniş bulut duvarı, hep "
                                 "direk)")                                                     # pasif (v3)
HIT_KOPYA_KUL_CAMERA_V3 = "sabit yüksek yamaç terası, köye dik aşağı bakar, volkan uzakta ufukta"   # pasif (v3)
HIT_KOPYA_KUL_CAMERA_AXIS_V3 = "sabit yüksek yamaç terası, köye dik aşağı bakar, volkan uzakta ufukta"   # pasif (v3)
HIT_KOPYA_KUL_SURUM_V2 = "v2"                                                                  # pasif (v2)
HIT_KOPYA_KUL_VERSION_LINE_V2 = "Sürüm: hit_kul v2 (yüksek yamaç kamerası, bulut ilk karede, lav arka planda)"   # pasif
HIT_KOPYA_KUL_CAMERA_V2 = "sabit yüksek yamaç terası, köy aşağıda serili, volkan üst üçte birde"   # pasif (v2)
HIT_KOPYA_KUL_CAMERA_AXIS_V2 = "sabit yüksek yamaç terası, köy aşağıda serili, volkan üst üçte birde"   # pasif (v2)
HIT_KOPYA_KUL_SURUM_V1 = "v1"                                                                  # pasif (v1)
HIT_KOPYA_KUL_VERSION_LINE_V1 = "Sürüm: hit_kul v1"                                            # pasif (v1)
HIT_KOPYA_KUL_CAMERA_V1 = "sabit tepe terası, volkan üst üçte birde (hit ile aynı)"            # pasif (v1)
HIT_KOPYA_KUL_CAMERA_AXIS_V1 = "sabit tepe terası, volkan üst üçte birde"                      # pasif (v1)
HIT_KOPYA_KUL_SPOT = "hillside terrace above the village"                          # combo kamera yeri
HIT_KOPYA_KUL_SPOT_LABEL = "Hillside terrace above the village street (hit kopyası v8, hit kamerası)"
HIT_KOPYA_KUL_SPOT_LABEL_V7 = "Hillside terrace above the village street (hit kopyası v7, hit kamerası)"   # pasif
HIT_KOPYA_KUL_SPOT_LABEL_V6 = "Terrace of a hillside house just above the village street (hit kopyası v6)"   # pasif
HIT_KOPYA_KUL_SPOT_LABEL_V5 = "Top-floor balcony of a tall hillside house above the village (hit kopyası v5)"   # pasif
HIT_KOPYA_KUL_SPOT_LABEL_V4 = "Hillside terrace above the village street (hit kopyası)"   # pasif (v4)
HIT_KOPYA_KUL_SOURCE = "Kaynak: 13 Eki hit kamerası/stili birebir + v7 kasaba tarifi + v8 aksiyon"
HIT_KOPYA_KUL_SOURCE_V7 = "Kaynak: 13 Eki hit prompt'u birebir; yalnız köy yapısı ifadesi eklendi (v7)"   # pasif (v7)
HIT_KOPYA_KUL_SOURCE_V6 = "Kaynak: 13 Eki hit'inin geometrisi + cümleleri (v6)"   # pasif (v6)
HIT_KOPYA_KUL_SOURCE_V5 = "Kaynak: 13 Eki hit'inin cümleleri + v5 kamera/konum düzeltmeleri"   # pasif (v5)
HIT_KOPYA_KUL_SOURCE_V4 = ('Kaynak: 13 Eki 11:23 üretimi "Pyroclastic Cloud Engulfs Village Street" (13 Eki paylaşımı, '
                           '2,1M), iskelet ve dil')   # pasif (v4)
HIT_KOPYA_KUL_MAX_WORDS = 230
HIT_KOPYA_KUL_MAX_CHARS = 1400
HIT_KOPYA_KUL_GEO_BLOCK = 2      # yalnız 🎲 Rastgele'de; menüden seçilen coğrafya aynen
HIT_KOPYA_KUL_MID_BLOCK_V3 = 1      # pasif (v3; v4'te M ekseni yok)
HIT_KOPYA_KUL_FINAL_BLOCK_V3 = 1    # pasif (v3; v4'te F ekseni yok)
HIT_KOPYA_KUL_PEOPLE_BLOCK_V3 = 1   # pasif (v3; v4'te kişi ekseni yok)
HIT_KOPYA_KUL_PEOPLE_COUNT_V3 = {"Six": 6, "Seven": 7, "Eight": 8}   # pasif (v3 kişi ekseni)
HIT_KOPYA_KUL_GEO_BUTTONS = {"V1": "🇮🇹 İtalya", "V2": "🇮🇩 Endonezya", "V3": "🇯🇵 Japonya", "V4": "🇨🇱 Şili",
                             "V5": "🇬🇹 Guatemala", "V6": "🇵🇭 Filipinler"}
# v7 (24 Kas): bu modda aktif coğrafyalar (seyrek kasaba yapısına uyan dört ülke); V1 İtalya ve V3 Japonya pasif
# (menüde yok, rastgele yolunda seçilmez; metinleri HIT_KOPYA_KUL_HOUSES'ta duruyor, pasif sürümler kullanır)
HIT_KOPYA_KUL_ACTIVE_GEOS = ("V2", "V4", "V5", "V6")
HIT_KOPYA_KUL_PASSIVE_GEOS = ("V1", "V3")
# v5 (24 Kas): {houses}, YALNIZ ev tipi (bu moda özel, "hillside" yok; Bahadır'ın talimatından birebir)
HIT_KOPYA_KUL_HOUSES = {
    "V1": "low stone houses with terracotta roofs",
    "V2": "low tin-roofed houses among palm trees",
    "V3": "low tiled-roof wooden houses",
    "V4": "low colorful wooden houses",
    "V5": "low pastel houses with tin roofs",
    "V6": "low concrete houses with tin roofs",
}
# v8 (25 Kas): {vehicles}, yol kenarındaki park halindeki araçlar (yalnız aktif dört; Bahadır'ın talimatından birebir)
HIT_KOPYA_KUL_VEHICLES = {
    "V2": "motorbikes and small pickups",
    "V4": "old pickups and small hatchbacks",
    "V5": "old pickups and a painted school bus",
    "V6": "jeepneys and motorcycle tricycles",
}
# v2-v4 (24 Kas): bu moda özel yer metinleri, pasif (v5'te {houses}); Yaklaşma V1-V6 metinleri değişmez
HIT_KOPYA_KUL_PLACES_V4 = {
    "V1": "a hillside village of low stone houses with terracotta roofs",
    "V2": "a hillside village of low tin-roofed houses among palm trees",
    "V3": "a hillside village of low tiled-roof wooden houses",
    "V4": "a hillside village of low colorful wooden houses",
    "V5": "a hillside village of low pastel houses with tin roofs",
    "V6": "a hillside village of low concrete houses with tin roofs",
}
# v1 yer metinleri (kül bulutu Yaklaşma V1-V6 "place" metninin 24 Kas kopyası), pasif
HIT_KOPYA_KUL_PLACES_V1 = {
    "V1": "a village of stone houses with terracotta roofs",
    "V2": "a village of tin-roofed houses among palm trees",
    "V3": "a town of tiled-roof Japanese houses",
    "V4": "a town of colorful wooden houses",
    "V5": "a town of pastel colonial houses",
    "V6": "a town of concrete houses with tin roofs",
}
# 13 Eki 11:23 hit prompt'u, kelimesi kelimesine (Bahadır'ın talimatından; "volcano’s" içindeki kesme işareti ’)
HIT_KOPYA_KUL_HIT_PROMPT = (
    "0-4s: A pyroclastic cloud races down the volcano’s flank and slams into a village street. Four villagers, caught "
    "in the chaos, immediately dart away, their figures barely visible against the ashen background. 4-9s: The deadly "
    "cloud crashes through, snapping street trees like twigs and toppling power poles, striking the ground with "
    "force. 9-15s: The cloud's fury intensifies, slamming into a house, its walls crumbling under pressure, debris "
    "swirling amid the advancing ash. Handheld footage shot by a person standing on a hillside terrace above the "
    "village, high vantage looking down over the village street toward the erupting volcano; slight hand shake, the "
    "camera stays fixed on the terrace, tilting down no more than slightly and never descending, the erupting volcano "
    "always visible in the upper third of the frame, a corner of the terrace railing in the foreground; one "
    "continuous shot, no zoom, no cuts. Bystanders wear civilian clothes, no hi-vis PPE; responders wear service "
    "uniforms. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. No readable signs, text "
    "or flags.")
HIT_KOPYA_KUL_HIT_PHRASE = "slams into a village street"          # hit'te değişen tek ifade
HIT_KOPYA_KUL_PLACE_PHRASE = "slams into the street of {place}"   # v4'teki karşılığı (pasif)
# v7'deki karşılığı (Bahadır'ın v7 metninden birebir; köy yapısı ifadesi), pasif (v8 şablonunda aynen + araçlar)
HIT_KOPYA_KUL_TOWN_PHRASE_V7 = ("slams into the far end of the wide main road of a small town of {houses}, spread out "
                                "with yards and trees between them, with an open stretch of road between the camera "
                                "and the first houses")
# v8 (25 Kas): Bahadır'ın v8 metni, süslü parantez dışı birebir ("volcano’s flank" içinde ’, "volcano's visible cone"
# içinde düz kesme işareti). Stil eki = hit stil eki (v7 ile bayt bayt aynı)
HIT_KOPYA_KUL = {
    "template": (
        "0-4s: A pyroclastic cloud races down the volcano’s flank and slams into the far end of the wide main road of "
        "a small town of {houses}, spread out with yards and trees between them, {vehicles} parked along the "
        "roadside, with an open stretch of road between the camera and the first houses. Glowing lava streaks down "
        "the volcano's visible cone. People watch from the rooftops while four villagers sprint up the road toward "
        "the camera. 4-9s: One falls; right in front of him a power pole crashes across the road in sparks, and he "
        "scrambles up and runs on. 9-15s: The cloud sweeps the parked vehicles along and slams into a house. Handheld "
        "footage shot by a person standing on a hillside terrace above the village, high vantage looking down over "
        "the village street toward the erupting volcano; slight hand shake, the camera stays fixed on the terrace, "
        "tilting down no more than slightly and never descending, the erupting volcano always visible in the upper "
        "third of the frame, a corner of the terrace railing in the foreground; one continuous shot, no zoom, no "
        "cuts. Bystanders wear civilian clothes, no hi-vis PPE; responders wear service uniforms. Raw natural light "
        "matching the weather, never glossy or CGI; no hazmat suits. No readable signs, text or flags."),
    "tail_start": "Handheld footage shot by a person standing on a hillside terrace",
}
# v8 Kie öncesi denetim: her çıktıda birebir geçmesi gerekenler / hiçbir çıktıda geçmemesi gerekenler (küçük harf)
HIT_KOPYA_KUL_REQUIRED = ("People watch from the rooftops", "toward the camera", "right in front of him a power pole",
                          "parked along the roadside", "visible cone", "sweeps the parked vehicles")
HIT_KOPYA_KUL_FORBIDDEN = ("dart away", "toppling power poles", "debris swirling in the ash")
# v7 (24 Kas): 13 Eki hit prompt'u, tek değişiklik HIT_KOPYA_KUL_HIT_PHRASE → HIT_KOPYA_KUL_TOWN_PHRASE_V7; pasif (v8)
HIT_KOPYA_KUL_V7 = {
    "template": HIT_KOPYA_KUL_HIT_PROMPT.replace(HIT_KOPYA_KUL_HIT_PHRASE, HIT_KOPYA_KUL_TOWN_PHRASE_V7),
    "tail_start": "Handheld footage shot by a person standing on a hillside terrace",
}
# v6 (24 Kas): Bahadır'ın v6 metni, süslü parantez dışı birebir ({houses} = v5 ev metinleri aynen); pasif (v7)
HIT_KOPYA_KUL_V6 = {
    "template": (
        "0-4s: A single huge wall of pyroclastic cloud, as wide as the whole valley, races down the flank of the "
        "volcano and slams into the far end of the village street, a village of {houses}. Four villagers sprint up "
        "the street toward the camera at full speed. 4-9s: One man trips and falls on the road; right in front of him "
        "a power pole snaps and crashes across the street in a burst of sparks, and he scrambles up and keeps "
        "running. 9-15s: The cloud rolls up the street toward the camera, swallowing the houses one by one, debris "
        "swirling amid the advancing ash, until it engulfs the terrace in thick brown ash. Handheld footage filmed "
        "from the terrace of a house on the hillside just above the village; the village street runs straight "
        "downhill away from the camera toward the erupting volcano, which stands in the center of the frame directly "
        "behind the far end of the street; high vantage looking down over the rooftops; slight hand shake, the "
        "camera stays fixed and never pans, turns or descends; a corner of the terrace railing in the foreground; "
        "one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes, no hi-vis PPE. Raw natural light "
        "under an ash-grey sky, never glossy or CGI; no hazmat suits. No readable signs, text or flags."),
    "tail_start": "Handheld footage filmed from the terrace",
}
# v6 Kie öncesi denetim: her çıktıda birebir geçmesi gerekenler / hiçbir çıktıda geçmemesi gerekenler (küçük harf);
# pasif (v7: hit prompt'u birebir, kelime listesi yok)
HIT_KOPYA_KUL_REQUIRED_V6 = ("runs straight downhill away from the camera toward the erupting volcano",
                          "stands in the center of the frame directly behind the far end of the street",
                          "single huge wall of pyroclastic cloud", "One man trips and falls",
                          "right in front of him a power pole", "never pans, turns or descends", "ash-grey sky")
HIT_KOPYA_KUL_FORBIDDEN_V6 = ("matching the weather", "top-floor balcony", "jump over it", "flat ground in the valley",
                           "hillside village", "dart away")
# v5 (24 Kas): Bahadır'ın v5 metni, süslü parantez dışı birebir; pasif (v6)
HIT_KOPYA_KUL_V5 = {
    "template": (
        "0-4s: A huge pyroclastic cloud races down the flank of the volcano behind the village and slams into the far "
        "end of the village street, a village of {houses} spread out on flat ground in the valley far below the "
        "camera. Four villagers sprint up the street toward the camera at full speed, never stopping or looking back. "
        "4-9s: The deadly cloud crashes through, snapping street trees like twigs; a power pole right in front of the "
        "running villagers, between them and the camera, snaps and falls across the road in a burst of sparks, and "
        "they jump over it and keep running. 9-15s: The cloud's fury intensifies, slamming into the houses below and "
        "rolling on toward the camera, debris swirling amid the advancing ash. Handheld footage shot from the "
        "top-floor balcony of a tall house high up on a steep hillside, far above the village; wide-angle view "
        "looking steeply down over the whole village and its street toward the erupting volcano; the rooftops look "
        "small far below; slight hand shake, the camera stays fixed, never pans, turns or descends; a corner of the "
        "balcony railing in the foreground; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes, "
        "no hi-vis PPE. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. No readable "
        "signs, text or flags."),
    "tail_start": "Handheld footage shot from the top-floor balcony",
}
# v4 (24 Kas): hit prompt'u, tek değişiklik HIT_KOPYA_KUL_HIT_PHRASE → HIT_KOPYA_KUL_PLACE_PHRASE; pasif (v5)
HIT_KOPYA_KUL_V4 = {
    "template": HIT_KOPYA_KUL_HIT_PROMPT.replace(HIT_KOPYA_KUL_HIT_PHRASE, HIT_KOPYA_KUL_PLACE_PHRASE),
    "tail_start": "Handheld footage shot by a person standing on a hillside terrace",
}
# v5 Kie öncesi denetim listeleri, pasif (v6)
HIT_KOPYA_KUL_REQUIRED_V5 = ("top-floor balcony of a tall house high up on a steep hillside",
                             "wide-angle view looking steeply down", "the rooftops look small far below",
                             "between them and the camera", "never stopping or looking back",
                             "never pans, turns or descends", "spread out on flat ground in the valley")
HIT_KOPYA_KUL_FORBIDDEN_V5 = ("hillside village", "dart away", "upper third", "tilting down no more than slightly",
                              "village street toward the erupting volcano; slight")   # sonuncusu v4 kamera cümlesi
# v3 (24 Kas) şablon, M1-M2, F1-F2, kişi: pasif (v4 ile hit prompt'una dönüldü)
HIT_KOPYA_KUL_V3 = {
    "people": ("Six", "Seven", "Eight"),
    "mids": {
        "M1": "One man trips and falls; right in front of him the cloud snaps a power pole and it crashes across the "
              "road in a burst of sparks, and he scrambles up and runs on.",
        "M2": "Far down the street a whole row of power poles snaps one after another in bursts of sparks and crashes "
              "across the road just in front of the running people; one man falls, scrambles up and runs on.",
    },
    "finals": {
        "F1": "The cloud rolls up the village toward the terrace, swallows the houses just below and engulfs the "
              "terrace in thick brown ash.",
        "F2": "The cloud tears the roof tiles off the houses just below the terrace and hurls them toward the camera, "
              "then engulfs the terrace in thick brown ash.",
    },
    # Bahadır'ın v3 metni, süslü parantez dışı birebir (24 Kas)
    "template": (
        "0-4s: From the very first frame a wide wall of pyroclastic cloud, as wide as the whole mountainside, rolls "
        "down a distant volcano on the horizon, glowing lava streaking down its slopes behind it, and slams into the "
        "far end of {place} far below. {People} people, small in the distance, run up the village street toward the "
        "camera. 4-9s: {M} 9-15s: {F} Handheld footage shot from a terrace high on a steep hillside, far above the "
        "rooftops, looking steeply down at the whole village spread out small far below, with the distant erupting "
        "volcano on the horizon; slight hand shake, the camera stays fixed on the terrace and never descends, a "
        "corner of the terrace railing in the foreground; one continuous shot, no zoom, no cuts. Bystanders wear "
        "civilian clothes, no hazmat suits. Raw natural light under an ash-grey sky, never glossy or CGI. No readable "
        "signs, text or flags."),
    "tail_start": "Handheld footage shot from a terrace high on a steep hillside",
}
# v8 stil eki (= v7 = 13 Eki hit stil eki, birebir); Kie öncesi denetim
HIT_KOPYA_KUL_TAIL = HIT_KOPYA_KUL["template"][HIT_KOPYA_KUL["template"].index(HIT_KOPYA_KUL["tail_start"]):]
# v7 stil eki, pasif (v8 ile aynı)
HIT_KOPYA_KUL_TAIL_V7 = HIT_KOPYA_KUL_V7["template"][HIT_KOPYA_KUL_V7["template"].index(
    HIT_KOPYA_KUL_V7["tail_start"]):]
# v6 stil eki, pasif
HIT_KOPYA_KUL_TAIL_V6 = HIT_KOPYA_KUL_V6["template"][HIT_KOPYA_KUL_V6["template"].index(
    HIT_KOPYA_KUL_V6["tail_start"]):]
# v5 stil eki, pasif
HIT_KOPYA_KUL_TAIL_V5 = HIT_KOPYA_KUL_V5["template"][HIT_KOPYA_KUL_V5["template"].index(
    HIT_KOPYA_KUL_V5["tail_start"]):]
# v4 stil eki (= 13 Eki hit stil eki, birebir), pasif
HIT_KOPYA_KUL_TAIL_V4 = HIT_KOPYA_KUL_V4["template"][HIT_KOPYA_KUL_V4["template"].index(
    HIT_KOPYA_KUL_V4["tail_start"]):]
HIT_KOPYA_KUL_TAIL_V3 = HIT_KOPYA_KUL_V3["template"][HIT_KOPYA_KUL_V3["template"].index(
    HIT_KOPYA_KUL_V3["tail_start"]):]   # pasif (v3)
# v2 (24 Kas) şablon ve M1-M2: pasif (v3 ile değişti; F1-F2 v3'te aynen)
HIT_KOPYA_KUL_V2 = {
    "people": ("Six", "Seven", "Eight"),
    "mids": {
        "M1": "One man trips and falls; right in front of him the cloud snaps a power pole and it crashes across the "
              "road in a burst of sparks, and he scrambles up and runs on.",
        "M2": "One man trips and falls; right in front of him the cloud snaps a large tree and it crashes across the "
              "road, and he scrambles up and runs on.",
    },
    "finals": {
        "F1": "The cloud rolls up the village toward the terrace, swallows the houses just below and engulfs the "
              "terrace in thick brown ash.",
        "F2": "The cloud tears the roof tiles off the houses just below the terrace and hurls them toward the camera, "
              "then engulfs the terrace in thick brown ash.",
    },
    # Bahadır'ın v2 metni (pasif), süslü parantez dışı birebir (24 Kas)
    "template": (
        "0-4s: From the very first frame a single huge pyroclastic cloud races down the flank of the volcano, glowing "
        "lava pouring down the slope behind it, and slams into the far end of {place} far below. {People} people, "
        "small in the distance, run up the village street toward the camera. 4-9s: {M} 9-15s: {F} Handheld footage "
        "shot from a terrace high on a steep hillside, far above the rooftops, the whole village spread out below, "
        "looking down over the village street toward the erupting volcano; slight hand shake, the camera stays fixed "
        "on the terrace, tilting down no more than slightly and never descending, the erupting volcano always visible "
        "in the upper third of the frame, a corner of the terrace railing in the foreground; one continuous shot, no "
        "zoom, no cuts. Bystanders wear civilian clothes, no hazmat suits. Raw natural light under an ash-grey sky, "
        "never glossy or CGI. No readable signs, text or flags."),
    "tail_start": "Handheld footage shot from a terrace high on a steep hillside",
}
HIT_KOPYA_KUL_TAIL_V2 = HIT_KOPYA_KUL_V2["template"][HIT_KOPYA_KUL_V2["template"].index(
    HIT_KOPYA_KUL_V2["tail_start"]):]   # pasif (v2)
# v1 (24 Kas) şablon, M, F: pasif (v2 ile değişti)
HIT_KOPYA_KUL_V1 = {
    "people": ("Six", "Seven", "Eight"),
    "mids": {
        "M1": "One man trips and falls on the road; right in front of him the cloud snaps a power pole and it crashes "
              "across the street in a burst of sparks, and he scrambles up and keeps running.",
        "M2": "One man trips and falls on the road; right in front of him the cloud snaps a large tree and it crashes "
              "across the street, and he scrambles up and keeps running.",
    },
    "finals": {
        "F1": "The cloud rolls up the street, swallows the houses below the terrace and engulfs the camera in darkness.",
        "F2": "Right below the terrace the cloud tears the roof tiles off the nearest house and hurls them toward the "
              "camera, then engulfs the camera in darkness.",
    },
    # Bahadır'ın metni, süslü parantez dışı birebir (24 Kas: "the volcano above {place} erupts")
    "template": (
        "0-4s: From the very first frame the volcano above {place} erupts, fountains of glowing lava spurting from its "
        "crater, and a single huge pyroclastic cloud races down its flank and slams into the far end of the village "
        "street. {People} people run desperately up the street toward the camera. 4-9s: {M} 9-15s: {F} Handheld "
        "footage shot by a person standing on a hillside terrace above the village, high vantage looking down over the "
        "village street toward the erupting volcano; slight hand shake, the camera stays fixed on the terrace, tilting "
        "down no more than slightly and never descending, the erupting volcano always visible in the upper third of "
        "the frame, a corner of the terrace railing in the foreground; one continuous shot, no zoom, no cuts. "
        "Bystanders wear civilian clothes, no hi-vis PPE; responders wear service uniforms. Raw natural light under an "
        "ash-grey sky, never glossy or CGI; no hazmat suits. No readable signs, text or flags."),
    "tail_start": "Handheld footage shot by a person standing on a hillside terrace",
}
# 13 Eki hit'inin stil eki, birebir (karşılaştırma için; tek fark ışık cümlesi)
HIT_KOPYA_KUL_HIT_TAIL = (
    "Handheld footage shot by a person standing on a hillside terrace above the village, high vantage looking down "
    "over the village street toward the erupting volcano; slight hand shake, the camera stays fixed on the terrace, "
    "tilting down no more than slightly and never descending, the erupting volcano always visible in the upper third "
    "of the frame, a corner of the terrace railing in the foreground; one continuous shot, no zoom, no cuts. "
    "Bystanders wear civilian clothes, no hi-vis PPE; responders wear service uniforms. Raw natural light matching "
    "the weather, never glossy or CGI; no hazmat suits. No readable signs, text or flags.")
HIT_KOPYA_KUL_HIT_LIGHT = "Raw natural light matching the weather,"
HIT_KOPYA_KUL_LIGHT = "Raw natural light under an ash-grey sky,"
HIT_KOPYA_KUL_REQUIRED_V3 = ("wide wall of pyroclastic cloud", "distant volcano on the horizon", "looking steeply down",
                             "power pole", "high on a steep hillside, far above the rooftops",
                             "the camera stays fixed on the terrace")   # pasif (v3)
HIT_KOPYA_KUL_FORBIDDEN_V3 = ("bus", "explosion", "blast", "collapse", "sunset", "GPT", "colonial", "darkness",
                              "erupts", "upper third", "tilting down no more than slightly", "tree",
                              "single huge")   # pasif (v3; v4'te kelime yasağı yok, hit karşılaştırması var)
# v3 yasak denetiminden önce çıkarılan sabit ifadeler (24 Kas v3 kararı: V2 "among palm trees"), pasif
HIT_KOPYA_KUL_FORBIDDEN_EXCEPTIONS_V3 = ("palm trees",)
HIT_KOPYA_KUL_REQUIRED_V2 = ("single huge pyroclastic cloud", "glowing lava pouring down the slope",
                             "high on a steep hillside, far above the rooftops",
                             "the camera stays fixed on the terrace",
                             "the erupting volcano always visible in the upper third of the frame")   # pasif (v2)
HIT_KOPYA_KUL_FORBIDDEN_V2 = ("bus", "explosion", "blast", "collapse", "sunset", "GPT", "colonial", "darkness",
                              "erupts")   # pasif (v2)
HIT_KOPYA_KUL_REQUIRED_V1 = ("fountains of glowing lava", "single huge pyroclastic cloud",
                             "the camera stays fixed on the terrace",
                             "the erupting volcano always visible in the upper third of the frame")   # pasif (v1)
HIT_KOPYA_KUL_FORBIDDEN_V1 = ("bus", "explosion", "blast", "collapse", "sunset", "GPT")   # pasif (v1)
HIT_KOPYA_KUL_NAMES_V3 = {"M1": "adam düşer, önüne elektrik direği kıvılcımlarla yola devrilir",
                          "M2": "caddede bir sıra direk peş peşe kıvılcımlarla yola devrilir, bir adam düşer",
                          "F1": "bulut köyü terasa doğru tırmanır, terası kalın kahverengi küle gömer",
                          "F2": "terasın altındaki evlerin kiremitleri kameraya savrulur, teras kalın kahverengi "
                                "külde"}   # pasif (v3)
HIT_KOPYA_KUL_NAMES_V2 = {"M1": "adam düşer, elektrik direği kıvılcımlarla yola devrilir",
                          "M2": "adam düşer, büyük ağaç yola devrilir",
                          "F1": "bulut köyü terasa doğru tırmanır, terası kalın kahverengi küle gömer",
                          "F2": "terasın altındaki evlerin kiremitleri kameraya savrulur, teras kalın kahverengi külde"}
HIT_KOPYA_KUL_NAMES_V1 = {"M1": "adam düşer, elektrik direği kıvılcımlarla devrilir",
                       "M2": "adam düşer, büyük ağaç devrilir",
                       "F1": "bulut caddeyi ve evleri yutar, kamera karanlıkta",
                       "F2": "en yakın evin kiremitleri kameraya savrulur, kamera karanlıkta"}
HIT_KOPYA_KUL_WARNING = ("⚠️ Hit karşılaştırması (v8): volkanın konisi ve lavı görünüyor mu, çatılarda izleyen insanlar "
                         "var mı, köylüler kameraya mı koşuyor (volkana değil), düşen adamın tam önüne direk devriliyor "
                         "mu, yol kenarında araçlar var mı ve bulut onları sürüklüyor mu, kamera açısı v7'deki gibi mi?")
HIT_KOPYA_KUL_WARNING_V7 = ("⚠️ Hit karşılaştırması (v7): volkan büyük ve üst üçte birde mi, yol geniş ve evler seyrek "
                            "mi, kamera ile evler arasında açık alan var mı, bulut tek duvar mı, kamera dönmüyor "
                            "mu?")   # pasif (v7)
HIT_KOPYA_KUL_WARNING_V6 = ("⚠️ Hit karşılaştırması (v6): volkan karenin ortasında mı, cadde kameradan volkana dümdüz "
                         "uzanıyor mu, bulut tek geniş duvar mı (iki katman değil), adam düşüyor ve direk tam önüne mi "
                         "devriliyor, kamera dönmüyor mu, gökyüzü kül grisi mi (güneşli değil)?")   # pasif (v6)
HIT_KOPYA_KUL_WARNING_V5 = ("⚠️ Hit karşılaştırması (v5): kamera yüksekte ve geniş açı mı, çatılar aşağıda küçük mü, "
                         "direk koşanların önünde mi (kamera ile aralarında), insanlar durmadan ve geriye bakmadan "
                         "kameraya mı koşuyor, kamera dönmüyor ve aşağı inmiyor mu?")   # pasif (v5)
HIT_KOPYA_KUL_WARNING_V4 = ("⚠️ Hit karşılaştırması: prompt 13 Eki hit'iyle birebir (yalnız coğrafya farklı). Video "
                            "hit'e benziyor mu: bulut yamaçtan inip köy caddesine çarpıyor mu, dört köylü kaçıyor mu, "
                            "ağaçlar ve direkler devriliyor mu, bulut bir eve çarpıyor mu, kamera tepe terasında sabit "
                            "ve volkan üst üçte birde mi?")   # pasif (v4)
HIT_KOPYA_KUL_WARNING_V3 = ("⚠️ Hit karşılaştırması: volkan uzakta ufukta mı (yakın ve devasa değil), kamera köye dik "
                            "aşağı bakıyor ve yamaç terasında sabit mi (çatı hizasına inmiyor), bulut tüm yamaç "
                            "genişliğinde duvar gibi mi (dar sütun değil), direk kıvılcımlarla yola devriliyor mu, "
                            "insanlar uzakta küçük mü, final kahverengi kül mü (simsiyah değil)?")   # pasif (v3)
HIT_KOPYA_KUL_WARNING_V2 = ("⚠️ Hit karşılaştırması: bulut ilk karede yamaçtan iniyor mu, lav arkasında akıyor mu, kamera "
                            "köyün çok üstünde yüksek yamaç terasında sabit mi, insanlar uzakta küçük mü, volkan üst "
                            "üçte birde mi, final kahverengi kül mü (simsiyah değil)?")   # pasif (v2)
HIT_KOPYA_KUL_WARNING_V1 = ("⚠️ Hit karşılaştırması: ilk karede volkan patlıyor ve lav fışkırıyor mu, tek büyük bulut "
                         "köy caddesinin ucuna çarpıyor mu, insanlar kameraya doğru koşuyor mu, kamera terasta sabit "
                         "ve volkan üst üçte birde mi?")
HIT_KOPYA_KUL_CONFIRM_DESC = ("13 Eki kül bulutu hit'inin (2,1M) kamerası ve stili birebir, v8: kasaba v7'deki gibi "
                              "(seyrek evli küçük kasaba, geniş ana yol, kamera ile ilk evler arasında açık yol), yol "
                              "kenarında coğrafyaya uygun park halinde araçlar. Kül bulutu volkanın yamacından iner ve "
                              "yolun uzak ucuna çarpar, volkanın konisinden parlayan lav akar; çatılarda insanlar "
                              "izler, dört köylü yoldan kameraya koşar. Biri düşer, tam önüne bir elektrik direği "
                              "kıvılcımla devrilir, kalkıp koşmaya devam eder. Bulut park halindeki araçları sürükler "
                              "ve bir eve çarpar. Kamera: tepe terası, volkan üst üçte birde, korkuluk köşesi ön "
                              "planda. Coğrafya (Endonezya, Şili, Guatemala, Filipinler) ve araçlar ✋ Onay "
                              "mesajında. Hikâye için GPT çağrılmaz.")
HIT_KOPYA_KUL_CONFIRM_DESC_V7 = ("13 Eki kül bulutu hit'inin (2,1M) prompt'u, v7: kelimesi kelimesine aynı, tek fark "
                                 "ilk cümlede köy caddesi yerine seyrek evli küçük bir kasabanın geniş ana yolu (evler "
                                 "arasında bahçe ve ağaçlar, kamera ile ilk evler arasında açık yol). Kül bulutu "
                                 "volkanın yamacından iner ve yolun uzak ucuna çarpar, dört köylü kaçar; ağaçlar ve "
                                 "elektrik direkleri devrilir; bulut bir eve çarpar, duvarları çöker. Hit kamerası "
                                 "birebir: tepe terası, volkan üst üçte birde, korkuluk köşesi ön planda. Coğrafya "
                                 "(Endonezya, Şili, Guatemala, Filipinler) ✋ Onay mesajında. Hikâye için GPT çağrılmaz.")   # pasif (v7)
HIT_KOPYA_KUL_CONFIRM_DESC_V6 = ("13 Eki kül bulutu hit'inin (2,1M) geometrisi ve cümleleri, v6. Vadi genişliğinde tek "
                              "büyük kül bulutu duvarı volkanın yamacından iner ve köy caddesinin uzak ucuna çarpar; "
                              "dört köylü caddeden kameraya koşar. Bir adam düşer, tam önüne bir elektrik direği "
                              "kıvılcımla devrilir, kalkıp koşmaya devam eder. Bulut caddeden kameraya tırmanır, evleri "
                              "tek tek yutar ve terası kalın kahverengi küle gömer. Kamera: köyün hemen üstündeki "
                              "yamaçta bir evin terası, cadde kameradan volkana dümdüz uzanır, volkan karenin "
                              "ortasında caddenin bittiği yerin arkasında, dönmez ve inmez, teras korkuluğu köşesi ön "
                              "planda. Kül grisi gökyüzü. Coğrafya ✋ Onay mesajında. Hikâye için GPT "
                              "çağrılmaz.")   # pasif (v6)
HIT_KOPYA_KUL_CONFIRM_DESC_V5 = ("13 Eki kül bulutu hit'inin (2,1M) cümleleri, v5: kamera ve konumlar açıkça yazıldı. "
                              "Büyük kül bulutu köyün arkasındaki volkanın yamacından iner ve vadide düzlükteki köyün "
                              "caddesinin uzak ucuna çarpar; dört köylü durmadan, geriye bakmadan kameraya koşar. Bulut "
                              "ağaçları kırar; koşanların önünde (kamera ile aralarında) bir elektrik direği "
                              "kıvılcımla yola devrilir, üstünden atlayıp koşmaya devam ederler. Bulut evlere çarpar "
                              "ve kameraya ilerler. Kamera: yamaçtaki uzun evin üst kat balkonu, geniş açı, köye dik "
                              "aşağı bakar, çatılar küçük, dönmez ve inmez, balkon korkuluğu köşesi ön planda. "
                              "Coğrafya ✋ Onay mesajında. Hikâye için GPT çağrılmaz.")   # pasif (v5)
HIT_KOPYA_KUL_CONFIRM_DESC_V4 = ("13 Eki kül bulutu hit'inin (2,1M) prompt'u, v4: kelimesi kelimesine aynı, tek fark "
                                 "ilk cümlede köy caddesi yerine seçilen coğrafyanın caddesi. Kül bulutu volkanın "
                                 "yamacından iner ve caddeye çarpar, dört köylü kaçar; ağaçlar ve elektrik direkleri "
                                 "devrilir; bulut bir eve çarpar, duvarları çöker. Hit kamerası birebir: tepe terası, "
                                 "volkan üst üçte birde, korkuluk köşesi ön planda. Coğrafya ✋ Onay mesajında. Hikâye "
                                 "için GPT çağrılmaz.")   # pasif (v4)
HIT_KOPYA_KUL_CONFIRM_DESC_V3 = ("13 Eki kül bulutu hit'inin (2,1M) iskeleti, v3. İlk karede uzakta ufuktaki volkandan tüm "
                              "yamaç genişliğinde bir kül bulutu duvarı iner, arkasında lav akar, aşağıdaki köyün "
                              "ucuna çarpar; 6-8 kişi uzakta, küçük, köy caddesinde kameraya doğru koşar; önlerine "
                              "elektrik direği ya da bir sıra direk kıvılcımlarla devrilir, bir adam düşüp kalkar "
                              "(M1-M2); bulut terasa tırmanır ve terası kalın kahverengi küle gömer (F1-F2). Köyün çok "
                              "üstündeki yüksek yamaç terasından sabit kamera, köye dik aşağı bakar, korkuluk köşesi ön "
                              "planda. Coğrafya, M, F, kişi ✋ Onay mesajında. Hikâye için GPT çağrılmaz.")
HIT_KOPYA_KUL_CONFIRM_DESC_V2 = ("13 Eki kül bulutu hit'inin (2,1M) iskeleti, v2. İlk karede tek büyük kül bulutu volkanın "
                              "yamacından iner, arkasında lav akar, aşağıdaki köyün ucuna çarpar; 6-8 kişi uzakta, "
                              "küçük, köy caddesinde kameraya doğru koşar; bir adam düşer, önüne direk ya da ağaç "
                              "devrilir (M1-M2); bulut terasa tırmanır ve terası kalın kahverengi küle gömer (F1-F2). "
                              "Köyün çok üstündeki yüksek yamaç terasından sabit kamera, köy aşağıda serili, volkan "
                              "üst üçte birde, korkuluk köşesi ön planda. Coğrafya, M, F, kişi ✋ Onay mesajında. "
                              "Hikâye için GPT çağrılmaz.")   # pasif (v2)
HIT_KOPYA_KUL_CONFIRM_DESC_V1 = ("13 Eki kül bulutu hit'inin (2,1M) iskeleti ve dili. İlk karede volkan patlar, kraterden "
                              "lav fışkırır, tek büyük kül bulutu yamaçtan inip köy caddesinin ucuna çarpar, 6-8 kişi "
                              "kameraya doğru koşar; bir adam düşer, önüne direk ya da ağaç devrilir (M1-M2); bulut "
                              "terasın altına gelir ve kamerayı karanlığa gömer (F1-F2). Tepe terasından sabit "
                              "kamera, volkan üst üçte birde, korkuluk köşesi ön planda. Coğrafya, M, F, kişi ✋ Onay "
                              "mesajında. Hikâye için GPT çağrılmaz.")
_HKK = HIT_KOPYA_KUL
_HKK_V7 = HIT_KOPYA_KUL_V7
_HKK_V6 = HIT_KOPYA_KUL_V6
_HKK_V5 = HIT_KOPYA_KUL_V5
_HKK_V4 = HIT_KOPYA_KUL_V4
_HKK_V3 = HIT_KOPYA_KUL_V3
_HIT_KOPYA_KUL_GEO_MEMORY: list[str] = []
# v3 eksen hafızaları (M, F, kişi): pasif, v4'te kullanılmaz
_HIT_KOPYA_KUL_MID_MEMORY: list[str] = []
_HIT_KOPYA_KUL_FINAL_MEMORY: list[str] = []
_HIT_KOPYA_KUL_PEOPLE_MEMORY: list[str] = []


def hit_kopya_kul_is_active(event: str | None) -> bool:
    return event in HIT_KOPYA_KUL_EVENTS


def hit_kopya_kul_geos() -> list[str]:
    """v7-v8 aktif coğrafyalar (V2, V4, V5, V6): menü, 🎲 Rastgele ve Kie öncesi denetim yalnız bunları kullanır."""
    return list(HIT_KOPYA_KUL_ACTIVE_GEOS)


def hit_kopya_kul_all_geos() -> list[str]:
    """V1-V6 (kül bulutu Yaklaşma moduyla aynı sıra ve kimlikler); pasif sürümler (v1-v6) ve fixture kilitleri için."""
    return list(HIT_KOPYA_KUL_HOUSES)


def hit_kopya_kul_place(geo: str) -> str:
    """v5-v8 {houses}: bu moda özel ev tipi metni (HIT_KOPYA_KUL_HOUSES), aynen."""
    return HIT_KOPYA_KUL_HOUSES[geo]


def hit_kopya_kul_vehicles(geo: str) -> str:
    """v8 {vehicles}: yol kenarındaki park halindeki araçlar (HIT_KOPYA_KUL_VEHICLES), aynen."""
    return HIT_KOPYA_KUL_VEHICLES[geo]


def hit_kopya_kul_place_v4(geo: str) -> str:
    """Pasif (v2-v4): {place} yer metni (HIT_KOPYA_KUL_PLACES_V4), aynen."""
    return HIT_KOPYA_KUL_PLACES_V4[geo]


def hit_kopya_kul_geo_text(geo: str) -> str:
    return f"{geo} {HIT_KOPYA_KUL_GEO_BUTTONS[geo]}"


def _hit_kopya_kul_check(geo: str) -> None:
    """v7-v8: yalnız aktif coğrafyalar (V1 İtalya ve V3 Japonya bu modda pasif)."""
    if geo not in hit_kopya_kul_geos():
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: coğrafya bu modda yok ({geo})")


def _hit_kopya_kul_check_all(geo: str) -> None:
    """Pasif sürümler (v1-v6): V1-V6."""
    if geo not in hit_kopya_kul_all_geos():
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: coğrafya bu modda yok ({geo})")


def hit_kopya_kul_prompt(geo: str, surum: str = "v8") -> str:
    """v8 prompt = v8 şablonu birebir, yalnız {houses} ve {vehicles} dolar. surum "v9" (1 Ara): tek cümle değişir
    (HIT_KOPYA_KUL_V9_OLD → HIT_KOPYA_KUL_V9_NEW), başka hiçbir şey değişmez."""
    _hit_kopya_kul_check(geo)
    p = _HKK["template"].format(houses=hit_kopya_kul_place(geo), vehicles=hit_kopya_kul_vehicles(geo))
    if surum == "v9":
        assert p.count(HIT_KOPYA_KUL_V9_OLD) == 1
        p = p.replace(HIT_KOPYA_KUL_V9_OLD, HIT_KOPYA_KUL_V9_NEW)
    return p


def hit_kopya_kul_prompt_v7(geo: str) -> str:
    """Pasif (v7): 13 Eki hit prompt'u birebir, yalnız köy yapısı ifadesi ({houses} dolar; yalnız aktif dört coğrafya)."""
    _hit_kopya_kul_check(geo)
    return _HKK_V7["template"].format(houses=hit_kopya_kul_place(geo))


def hit_kopya_kul_hit_expected_v7(geo: str) -> str:
    """Pasif (v7): hit prompt'unun kendisinden bağımsız kurulum: tek değişiklik "slams into a village street" → köy
    yapısı ifadesi (HIT_KOPYA_KUL_TOWN_PHRASE_V7, {houses} dolu)."""
    _hit_kopya_kul_check(geo)
    return HIT_KOPYA_KUL_HIT_PROMPT.replace(HIT_KOPYA_KUL_HIT_PHRASE,
                                            HIT_KOPYA_KUL_TOWN_PHRASE_V7.format(houses=hit_kopya_kul_place(geo)))


def hit_kopya_kul_prompt_v6(geo: str) -> str:
    """Pasif (v6): v6 şablonu birebir, yalnız {houses} dolar."""
    _hit_kopya_kul_check_all(geo)
    return _HKK_V6["template"].format(houses=hit_kopya_kul_place(geo))


def hit_kopya_kul_prompt_v5(geo: str) -> str:
    """Pasif (v5): v5 şablonu birebir, yalnız {houses} dolar."""
    _hit_kopya_kul_check_all(geo)
    return _HKK_V5["template"].format(houses=hit_kopya_kul_place(geo))


def hit_kopya_kul_prompt_v4(geo: str) -> str:
    """Pasif (v4): 13 Eki hit prompt'u birebir, yalnız {place} (v4 yer metni) dolar."""
    _hit_kopya_kul_check_all(geo)
    return _HKK_V4["template"].format(place=hit_kopya_kul_place_v4(geo))


def hit_kopya_kul_hit_expected_v4(geo: str) -> str:
    """Pasif (v4): hit prompt'unun kendisinden bağımsız kurulum: tek değişiklik "slams into a village street" →
    "slams into the street of <yer>"."""
    _hit_kopya_kul_check_all(geo)
    return HIT_KOPYA_KUL_HIT_PROMPT.replace(HIT_KOPYA_KUL_HIT_PHRASE,
                                            HIT_KOPYA_KUL_PLACE_PHRASE.format(place=hit_kopya_kul_place_v4(geo)))


def hit_kopya_kul_story(geo: str, surum: str = "v8") -> str:
    """Zaman etiketli hikâye (stil ekinden önceki kısım)."""
    p = hit_kopya_kul_prompt(geo, surum)
    return p[:p.index(" " + _HKK["tail_start"])]


def hit_kopya_kul_tail(geo: str, surum: str = "v8") -> str:
    """Stil eki (v7-v9: 13 Eki hit stil eki birebir; coğrafyadan bağımsız)."""
    p = hit_kopya_kul_prompt(geo, surum)
    return p[p.index(" " + _HKK["tail_start"]) + 1:]


def _hit_kopya_kul_check_v3(geo: str, mid: str, final: str, people: int) -> None:
    """Pasif (v3): coğrafya + M + F + kişi denetimi."""
    if geo not in hit_kopya_kul_all_geos():
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: coğrafya bu modda yok ({geo})")
    if mid not in _HKK_V3["mids"]:
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: orta M1-M2 değil ({mid})")
    if final not in _HKK_V3["finals"]:
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: final F1-F2 değil ({final})")
    if people not in HIT_KOPYA_KUL_PEOPLE_COUNT_V3.values():
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: kişi sayısı 6-8 değil ({people})")


def hit_kopya_kul_prompt_v3(geo: str, mid: str, final: str, people: int) -> str:
    """Pasif (v3): v3 şablonu, yer tutucular dolar."""
    _hit_kopya_kul_check_v3(geo, mid, final, people)
    word = next(w for w, k in HIT_KOPYA_KUL_PEOPLE_COUNT_V3.items() if k == people)
    return _HKK_V3["template"].format(place=hit_kopya_kul_place_v4(geo), People=word, M=_HKK_V3["mids"][mid],
                                      F=_HKK_V3["finals"][final])


def hit_kopya_kul_axes_history(records: list | None, key: str) -> list | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye, iptaller dahil) bu modun `key` değerleri; okunamadıysa
    None."""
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
        if (isinstance(axes, dict) and data.get("event") in HIT_KOPYA_KUL_EVENTS
                and axes.get("mod") == HIT_KOPYA_KUL_MOD and axes.get(key) not in (None, "")):
            out.append(axes[key])
    return out


def hit_kopya_kul_lines(tb: dict) -> str:
    """✋ Onay satırları: mod, sürüm, kaynak, coğrafya, olaylar, araçlar, kamera, kelime/karakter, eksenler + tekrar
    önleme, hit karşılaştırması."""
    text = tb["prompt"]
    lines = [
        f"Mod: {HIT_KOPYA_KUL_MODE_LABEL}",
        HIT_KOPYA_KUL_VERSION_LINE_V9 if tb.get("surum") == "v9" else HIT_KOPYA_KUL_VERSION_LINE,
        HIT_KOPYA_KUL_SOURCE,
        f"Coğrafya: {hit_kopya_kul_geo_text(tb['geo'])} «{hit_kopya_kul_place(tb['geo'])}» ({tb['geo_source']})",
        HIT_KOPYA_KUL_EVENTS_LINE_V9 if tb.get("surum") == "v9" else HIT_KOPYA_KUL_EVENTS_LINE,
        f"Araçlar: {hit_kopya_kul_vehicles(tb['geo'])}",
        f"Kamera: {HIT_KOPYA_KUL_CAMERA}",
        f"Kelime: {len(text.split())} (en fazla {HIT_KOPYA_KUL_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {HIT_KOPYA_KUL_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(HIT_KOPYA_KUL_WARNING)
    return "\n".join(lines)


def hit_kopya_kul_axes_json(tb: dict, excluded: dict | None = None) -> str:
    """v4-v8: M, F, kişi ekseni yok (None yazılır; v3 kayıtlarındaki değerler geçmişte kalır)."""
    import core.axes_history as ah
    axes = {"spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": None,
            "mod": HIT_KOPYA_KUL_MOD, "cografya": tb["geo"], "cografya_kaynak": tb["geo_source"], "m": None,
            "f": None, "kisi": None, "surum": tb.get("surum", HIT_KOPYA_KUL_SURUM)}
    return ah.axes_json(es.PYROCLASTIC, axes, excluded)


def hit_kopya_kul_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                              records: list | None = None, rng=None, history_source: str = "bellek",
                              geo: str | None = None, surum: str | None = None) -> dict:
    """⭐ Hit kopyası (kül bulutu) v8 sahnesi: GPT yok, normal hat yok. geo = menüden seçilen V (yalnız V2, V4, V5,
    V6; None = 🎲 Rastgele, dört coğrafya içinde son 2 elenir). records = Notion "Eksenler" ham kayıtları (None = süreç hafızası). structure["hit_kopya_kul"] Kie
    öncesi son denetimin (submit_issues) kaynağıdır."""
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, HIT_KOPYA_KUL_DOMAIN) or not hit_kopya_kul_is_active(event):
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL} kurulamadı: {domain} / {event}")
    sv = surum if surum in ("v8", "v9", "v10", "v11") else HIT_KOPYA_KUL_AKTIF_SURUM   # 3 Ara (4): v11 aktif
    if sv == "v11":   # 3 Ara (4)
        return hit_kopya_kul_v11_build_scene(records, rng, history_source, geo)
    if sv == "v10":   # 2 Ara (madde 3)
        return hit_kopya_kul_v10_build_scene(records, rng, history_source, geo)
    if geo is not None and geo not in hit_kopya_kul_geos():
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: coğrafya bu modda yok ({geo})")
    r = rng or random
    h = hit_kopya_kul_axes_history(records, "cografya")
    ids = hit_kopya_kul_geos()
    # v7-v8: geçmişteki pasif coğrafyalar (V1, V3) sayılmaz; son 2 dört aktif coğrafya içinde
    seen = [x for x in (_HIT_KOPYA_KUL_GEO_MEMORY if h is None else h) if x in ids]
    if geo is not None:
        g, excluded = geo, {"cografya": []}
    else:
        g = _block_pick(ids, seen, HIT_KOPYA_KUL_GEO_BLOCK, r)
        excluded = {"cografya": [x for x in ids if x in seen[-HIT_KOPYA_KUL_GEO_BLOCK:]]}
    _HIT_KOPYA_KUL_GEO_MEMORY.append(g)
    del _HIT_KOPYA_KUL_GEO_MEMORY[:-12]
    people = HIT_KOPYA_KUL_PEOPLE
    prompt = hit_kopya_kul_prompt(g, sv)
    story = hit_kopya_kul_story(g, sv)
    tail = hit_kopya_kul_tail(g, sv)
    a, b, c = es.SLICE_LABELS
    opening = story.split(f" {b}: ")[0][len(f"{a}: "):].strip()
    mid_text = story.split(f"{b}: ")[1].split(f" {c}: ")[0]
    final_text = story.split(f"{c}: ")[1]
    plain = " ".join([opening, mid_text, final_text])
    geo_source = "menü" if geo is not None else "rastgele"
    repeat = (f"coğrafya son {HIT_KOPYA_KUL_GEO_BLOCK} (yalnız rastgele) · olaylar, kişi, kamera ve ışık sabit "
              "(v8: hit kamerası/stili birebir)")
    base_trace = {"pipeline": "creative", "structured": True, "domain": HIT_KOPYA_KUL_DOMAIN,
                  "event": es.PYROCLASTIC, "ship": "None", "camera": SKELETON_CAMERA, "view": None,
                  "view_source": None, "place": hit_kopya_kul_place(g), "count_range": [people, people],
                  "people_running": people, "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=HIT_KOPYA_KUL_MODE_LABEL, camera=HIT_KOPYA_KUL_CAMERA,
        opening=opening, mid=("hit", mid_text), final=("hit", final_text), plain=plain,
        spot=HIT_KOPYA_KUL_SPOT_LABEL, weather="matching the weather (hit stil eki, sabit)",
        axes={"sürüm": sv, "coğrafya": f"{hit_kopya_kul_geo_text(g)} ({geo_source})",
              "olaylar": f"{sv} aksiyon", "kamera modu": HIT_KOPYA_KUL_CAMERA_AXIS},
        repeat=repeat)
    trace = {**trace, "mode": HIT_KOPYA_KUL_MOD, "surum": sv, "cografya": g,
             "axes_source": history_source}
    tb = {"event": es.PYROCLASTIC, "geo": g, "geo_source": geo_source, "people": people, "story": story,
          "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    if sv == "v9":
        tb["surum"] = "v9"
    tb["lines"] = hit_kopya_kul_lines(tb)
    axes_json = hit_kopya_kul_axes_json(tb, excluded)
    structure = {HIT_KOPYA_KUL_MOD: tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {hit_kopya_kul_geo_text(g)} · kamera = {HIT_KOPYA_KUL_MODE_LABEL} "
                                "(hit kamerası: hillside terrace above the village, sabit)",
                 "story_source": f"Hikâye: kod (birebir) · {HIT_KOPYA_KUL_MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": people, "kadraj": "teras",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = hit_kopya_kul_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{HIT_KOPYA_KUL_DOMAIN}|none|{es.PYROCLASTIC.lower()}|{HIT_KOPYA_KUL_SPOT}##HKK:{g}|"
             f"{SKELETON_CAMERA}")
    return {"domain": HIT_KOPYA_KUL_DOMAIN, "event": es.PYROCLASTIC, "ship": None, "spot": HIT_KOPYA_KUL_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def hit_kopya_kul_text_issues(text: str) -> list[str]:
    """Kie öncesi son kontrol (v8): metin aktif coğrafyalardan (V2, V4, V5, V6) birinin v8 şablonuyla bayt bayt aynı,
    zorunlu ifadeler var, yasaklı ifadeler yok. İhlal = gönderilmez."""
    text = text or ""
    out = []
    if not any(text == hit_kopya_kul_prompt(g) for g in hit_kopya_kul_geos()):
        out.append("prompt v8 şablonuyla birebir değil (yalnız ev tipi ve araçlar farklı olabilir)")
    for need in HIT_KOPYA_KUL_REQUIRED:
        if need not in text:
            out.append(f'"{need}" eksik')
    low = text.lower()
    for bad in HIT_KOPYA_KUL_FORBIDDEN:
        if bad.lower() in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    return out


def hit_kopya_kul_text_issues_v7(text: str) -> list[str]:
    """Pasif (v7): Kie öncesi son kontrol (v7): metin, 13 Eki hit prompt'unun aktif coğrafyalardan (V2, V4, V5, V6) birinin ev
    metniyle kurulan hâliyle bayt bayt aynı olmalı ("slams into a village street" → köy yapısı ifadesi dışında fark
    yok). Kelime yasağı yok. İhlal = gönderilmez."""
    text = text or ""
    if any(text == hit_kopya_kul_hit_expected_v7(g) for g in hit_kopya_kul_geos()):
        return []
    return ["prompt 13 Eki hit prompt'uyla birebir değil (yalnız köy yapısı ifadesi farklı olabilir)"]


def hit_kopya_kul_text_issues_v6(text: str) -> list[str]:
    """Pasif (v6): metin v6 şablonuyla bayt bayt aynı, v6 zorunlu ifadeler var, v6 yasaklı ifadeler yok."""
    text = text or ""
    out = []
    if not any(text == hit_kopya_kul_prompt_v6(g) for g in hit_kopya_kul_all_geos()):
        out.append("prompt v6 şablonuyla birebir değil (yalnız ev tipi farklı olabilir)")
    for need in HIT_KOPYA_KUL_REQUIRED_V6:
        if need not in text:
            out.append(f'"{need}" eksik')
    low = text.lower()
    for bad in HIT_KOPYA_KUL_FORBIDDEN_V6:
        if bad.lower() in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    return out


def hit_kopya_kul_text_issues_v5(text: str) -> list[str]:
    """Pasif (v5): metin v5 şablonuyla bayt bayt aynı, v5 zorunlu ifadeler var, v5 yasaklı ifadeler yok."""
    text = text or ""
    out = []
    if not any(text == hit_kopya_kul_prompt_v5(g) for g in hit_kopya_kul_all_geos()):
        out.append("prompt v5 şablonuyla birebir değil (yalnız ev tipi farklı olabilir)")
    for need in HIT_KOPYA_KUL_REQUIRED_V5:
        if need not in text:
            out.append(f'"{need}" eksik')
    low = text.lower()
    for bad in HIT_KOPYA_KUL_FORBIDDEN_V5:
        if bad.lower() in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    return out


def hit_kopya_kul_text_issues_v4(text: str) -> list[str]:
    """Pasif (v4): Kie öncesi son kontrol (v4): metin, 13 Eki hit prompt'unun V1-V6'dan birinin yer metniyle kurulan hâliyle
    bayt bayt aynı olmalı ("slams into a village street" → "slams into the street of <yer>" dışında fark yok). Kelime
    yasağı yok. İhlal = gönderilmez."""
    text = text or ""
    if any(text == hit_kopya_kul_hit_expected_v4(g) for g in hit_kopya_kul_all_geos()):
        return []
    return ["prompt 13 Eki hit prompt'uyla birebir değil (yalnız coğrafya ifadesi farklı olabilir)"]


def hit_kopya_kul_text_issues_v3(text: str) -> list[str]:
    """Pasif (v3): zorunlu ifadeler birebir var; yasaklı ifadeler (HIT_KOPYA_KUL_FORBIDDEN_V3) tüm metinde yok
    (büyük/küçük harf fark etmez, kelime başından; HIT_KOPYA_KUL_FORBIDDEN_EXCEPTIONS_V3 önce çıkarılır)."""
    out = []
    text = text or ""
    for need in HIT_KOPYA_KUL_REQUIRED_V3:
        if need not in text:
            out.append(f'"{need}" eksik')
    low = text.lower()
    for ok in HIT_KOPYA_KUL_FORBIDDEN_EXCEPTIONS_V3:
        low = low.replace(ok.lower(), " ")
    import re
    for bad in HIT_KOPYA_KUL_FORBIDDEN_V3:
        # v3: kelime başından eşleşir ("tree"/"trees" yakalanır, şablondaki "street" yakalanmaz)
        if re.search(r"\b" + re.escape(bad.lower()), low):
            out.append(f"bu modda olmayan ifade var: {bad}")
    return out


def hit_kopya_kul_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce (v8): gönderilecek metin, seçilen coğrafyanın v8 şablonundan yeniden kurulanla bayt bayt aynı
    mı, zorunlu/yasak ifadeler tamam mı, stil eki hit stil eki mi, sınırlar içinde mi. Boş = gönder."""
    tb = structure[HIT_KOPYA_KUL_MOD]
    if tb.get("surum") == "v11":   # 3 Ara (4)
        return hit_kopya_kul_v11_issues(tb, info)
    if tb.get("surum") == "v10":   # 2 Ara (madde 3)
        return hit_kopya_kul_v10_issues(tb, info)
    geo = tb.get("geo")
    try:
        _hit_kopya_kul_check(geo)
    except es.StructureError as e:
        return [str(e)]
    sv = "v9" if tb.get("surum") == "v9" else "v8"
    prompt, story, tail = hit_kopya_kul_prompt(geo, sv), hit_kopya_kul_story(geo, sv), hit_kopya_kul_tail(geo, sv)
    out = []
    if tb.get("people") != HIT_KOPYA_KUL_PEOPLE:
        out.append(f"kişi sayısı hitteki gibi {HIT_KOPYA_KUL_PEOPLE} değil ({tb.get('people')})")
    if info.get("style_suffix") != tail:
        out.append("stil eki hit kamera eki değil")
    if info.get("story") != story:
        out.append("hikâye şablonla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt şablonla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out.extend(hit_kopya_kul_text_issues_v9(text) if sv == "v9" else hit_kopya_kul_text_issues(text))
    if tail != HIT_KOPYA_KUL_TAIL or tail != HIT_KOPYA_KUL_HIT_TAIL:
        out.append("stil eki 13 Eki hit stil ekinden farklı")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HIT_KOPYA_KUL_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HIT_KOPYA_KUL_MAX_WORDS})")
    if len(text) > HIT_KOPYA_KUL_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HIT_KOPYA_KUL_MAX_CHARS})")
    return out


# ── 🌍 Yer yarılması (17 Kas 2026, Bahadır) ──────────────────────────────────────────────────────────────────────────
# Yeni kategori (2012 filmi esinli), tek olay: "🌍 Cadde yarılır". Deprem yarığı caddenin ortasından açılır, asfalt
# yarılıp derin bir uçuruma çöker, yarık kameraya doğru koşar. KASIRGA ile aynı kod-hikâye yolu (GPT yok, hikâye
# koddan birebir, zaman etiketleri metnin içinde; normal hattın sahnesi YOK: olay yapılandırılmış havuzda değil,
# rastgele domain rotasyonu ve snapshot'lar değişmesin diye sahne burada kurulur: yer_yarilmasi_build_scene).
# Prompt = AÇILIŞ + " " + ORTA + " " + FİNAL + " " + STİL (metinler Bahadır'ın talimatından birebir). Coğrafya G1-G6
# (son 3). 18 Kas (v3): orta tek seçenek O2 (otobüs), final tek seçenek F1 (bina); O1 ve F2 pasif (_PASIF), tek
# seçenekte orta/final LRU atlanır. Araç ve kişi sayısı ekseni yok (metinde sabit). Kayıt O*+F* (combo + Eksenler).
# 18 Kas (v4): yarık caddeyi yatay (soldan sağa) kameranın önünden keser, kamera çaprazdaki köşe binanın çatı
# terasında, ilk kareden aksiyon, tek orta O3 (otobüs, boşluk yok), tek final F3 (köşe binası kadrajda büyük).
# v3 açılış/orta/final/stil/listeler/etiket _V3 pasif kopya. Coğrafya G1-G6 ve LRU (son 3) aynen.
YER_YARILMASI_MODE_LABEL = "Yer yarılması · kod hikâye (v4: yatay yarık + köşe terası)"   # ✋ Onay (18 Kas v4)
YER_YARILMASI_MODE_LABEL_V3 = "Yer yarılması · kod hikâye (v3: ilk saniyede yarılma + otobüs + bina)"   # pasif (v3)
YER_YARILMASI_MODE_LABEL_V2 = "Yer yarılması · kod hikâye (v2: açık yarık + balkon kilidi)"   # pasif (18 Kas v2)
YER_YARILMASI_MODE_LABEL_V1 = "Yer yarılması · kod hikâye"   # pasif (17 Kas)
YER_YARILMASI_DOMAIN = "fissure_disasters"                    # Combo Key'in ilk parçası (Notion eksen sorgusu bununla)
YER_YARILMASI_EVENT = "Earthquake fissure splits a city avenue"   # Notion "Olay"; normal havuzda (DOMAIN_ATTRIBUTES) yok
YER_YARILMASI_CATEGORY_LABEL = "🌍 Yer yarılması"             # Telegram kategori düğmesi
YER_YARILMASI_EVENT_LABEL = "🌍 Cadde yarılır"                 # Telegram olay düğmesi
YER_YARILMASI_NOTION_CATEGORY = "Yer yarılması"               # Notion: Eksenler "kategori" (metin) + Paylaşımlar
YER_YARILMASI_MOD = "yer_yarilmasi"                           # config bayrağı, structure anahtarı, Notion axes.mod
YER_YARILMASI_MAX_WORDS = 230
YER_YARILMASI_MAX_CHARS = 1400
YER_YARILMASI_GEO_BLOCK = 3
YER_YARILMASI_MID_BLOCK = 1
YER_YARILMASI_FINAL_BLOCK = 1
YER_YARILMASI_SPOT = "rooftop terrace of a corner building"   # 18 Kas v4 (combo + Eksenler spot)
YER_YARILMASI_SPOT_V3 = "high balcony across the avenue"       # pasif (v1-v3)
YER_YARILMASI = {
    "geos": {
        "G1": {"name": "ABD (Kaliforniya)", "place": "a wide palm-lined boulevard in a Southern Californian city"},
        "G2": {"name": "ABD", "place": "a busy downtown avenue of brick buildings and glass towers in an American "
                                       "city"},
        "G3": {"name": "Meksika", "place": "a busy avenue of colonial-style buildings and jacaranda trees in Mexico "
                                           "City"},
        "G4": {"name": "Brezilya", "place": "a crowded avenue of tall apartment blocks in São Paulo"},
        "G5": {"name": "Şili", "place": "a busy avenue of Santiago with the Andes rising behind it"},
        "G6": {"name": "Japonya", "place": "a busy shopping street lined with narrow buildings in a Japanese city"},
    },
    # 18 Kas v4: açılış (ilk kareden yatay yarık, soldan sağa, kameranın önünden); v3 metni YER_YARILMASI_OPENING_V3
    "opening": ("From the very first frame {place} is breaking apart: a wide, jagged earthquake fissure cuts across "
                "the street from left to right in front of the camera, asphalt slabs dropping into it as it keeps "
                "widening. People sprint away from its edges."),
    # 18 Kas v4: tek orta O3 (otobüs fren yapar, boşluk yok); v3 ortası YER_YARILMASI_MIDS_V3, O1 pasif (_PASIF)
    "mids": {
        "O3": "A city bus brakes at the edge, tilts sideways and topples into the fissure in a burst of dust as more "
              "road breaks off.",
    },
    # 18 Kas v4: tek final F3 (köşe binası kadrajda büyük); v3 finali YER_YARILMASI_FINALS_V3, F2 pasif (_PASIF)
    "finals": {
        "F3": "The corner building on the far edge, big in frame, tilts and collapses into the fissure in a roar of "
              "dust.",
    },
    # 18 Kas v4: stil (köşe binası çatı terası, çapraz açı, teras korkuluğu kilidi); v3 metni YER_YARILMASI_TAIL_V3
    "tail": ("Handheld footage shot by a person standing on the rooftop terrace of a corner building diagonally "
             "across the street, normal lens; slight hand shake, the camera stays fixed on the fissure, shaking with "
             "the quake; no zoom, no cuts. The terrace railing stays at the bottom of the frame the whole time; the "
             "camera never moves forward or tilts down into the fissure. The ground keeps shaking and the fissure "
             "keeps widening the whole time, never a calm moment. Real earthquake footage: irregular broken asphalt, "
             "soil and rock, never thin drawn cracks, never glossy or CGI; no lava, no fire, no glowing light, no "
             "explosions. No readable signs or text. Everything moves in real time, never in slow motion, people run "
             "at full speed."),
}
# 18 Kas v4: v3 metinleri PASİF kopya (silinmedi, hiçbir yol kullanmaz; geri dönüş için)
YER_YARILMASI_OPENING_V3 = ("In the very first second {place} violently splits open down the middle, slabs of asphalt "
                            "heaving up as a long, jagged earthquake fissure tears toward the camera. Five or six "
                            "people sprint away along the sidewalks.")
YER_YARILMASI_MIDS_V3 = {
    "O2": "A city bus on the edge tilts sideways and topples into the fissure in a burst of dust.",
}
YER_YARILMASI_FINALS_V3 = {
    "F1": "The front of a building on the far side leans out and collapses into the fissure in a roar of dust and "
          "debris.",
}
YER_YARILMASI_TAIL_V3 = ("Handheld footage shot by a person standing on a high balcony across the avenue, normal lens; "
                         "slight hand shake, the camera stays fixed on the avenue, shaking with the quake; no zoom, no "
                         "cuts. The balcony railing stays at the bottom of the frame the whole time; the camera never "
                         "moves forward or tilts down into the fissure. The ground keeps shaking and the fissure keeps "
                         "tearing wider the whole time, never a calm moment. Real earthquake footage: irregular broken "
                         "asphalt, soil and rock, never a clean straight trench, never glossy or CGI; no lava, no "
                         "fire, no glowing light, no explosions, no flood water. No readable signs or text. Everything "
                         "moves in real time, never in slow motion, people run at full speed.")
# 18 Kas v3: v2 metinleri PASİF kopya (silinmedi, hiçbir yol kullanmaz; geri dönüş için)
YER_YARILMASI_OPENING_V2 = ("A massive earthquake fissure has already torn open down the middle of {place}, a long, "
                            "straight chasm running down the length of the avenue, its edges still collapsing as it "
                            "keeps ripping wider toward the camera. Five or six people sprint away along the sidewalks "
                            "as the ground drops behind them.")
YER_YARILMASI_MIDS_V2 = {
    "O1": "Parked cars along the edge tip over and slide nose-first into the chasm, one after another.",
    "O2": "A city bus at the edge tilts sideways and topples into the chasm in a burst of dust.",
}
YER_YARILMASI_FINALS_V2 = {
    "F1": "The front of a building on the far side of the chasm leans out and collapses into it in a roar of dust "
          "and debris.",
    "F2": "A whole section of the avenue, cars still on it, drops straight down into the chasm.",
}
YER_YARILMASI_TAIL_V2 = ("Handheld footage shot by a person standing on a high balcony across the avenue, eye level, "
                         "normal lens; slight hand shake, the camera stays fixed on the avenue, shaking with the quake; "
                         "no zoom, no cuts. The balcony railing stays at the bottom of the frame the whole time; the "
                         "camera never moves forward or tilts down into the chasm. Bystanders wear everyday clothes. "
                         "Raw natural daylight, dust in the air, never glossy or CGI. A real earthquake fissure of torn "
                         "asphalt, soil and rock, no lava, no fire, no glowing light, no explosions, no flood water. No "
                         "readable signs or text. Everything moves in real time, never in slow motion, people run at "
                         "full speed.")
# 18 Kas v3: pasif beat'ler (seçilmez): O1 park halindeki arabalar, F2 yol parçası (v2 metinleri)
YER_YARILMASI_MIDS_PASIF = {"O1": YER_YARILMASI_MIDS_V2["O1"]}
YER_YARILMASI_FINALS_PASIF = {"F2": YER_YARILMASI_FINALS_V2["F2"]}
# 18 Kas: v1 metinleri PASİF kopya (silinmedi, hiçbir yol kullanmaz; geri dönüş için)
YER_YARILMASI_OPENING_V1 = ("A massive earthquake fissure rips open down the middle of {place}, the asphalt splitting "
                            "apart and collapsing into a deep, wide chasm that races along the avenue toward the camera. "
                            "Five or six people sprint away along the sidewalks as the ground drops behind them.")
YER_YARILMASI_TAIL_V1 = ("Handheld footage shot by a person standing on a high balcony across the avenue, eye level, "
                         "normal lens; slight hand shake, the camera stays fixed on the avenue, shaking with the quake; "
                         "no zoom, no cuts. Bystanders wear everyday clothes, never hi-vis PPE on civilians. Raw natural "
                         "daylight, dust in the air, never glossy or CGI. A real earthquake fissure of torn asphalt, "
                         "soil and rock, no lava, no fire, no glowing light, no explosions, no flood water. No readable "
                         "signs or text. Everything moves in real time, never in slow motion, people run at full speed.")
YER_YARILMASI_CAMERA_LINE = ("Kamera: köşe binanın çatı terası, çapraz açı, normal lens, sabit, korkuluk kadrajın "
                             "altında")   # 18 Kas v4
YER_YARILMASI_CAMERA_LINE_V3 = ("Kamera: hit kamerası (caddenin karşısında yüksek balkon, normal lens, sabit, depremle "
                                "sarsılır, korkuluk kadrajın altında)")   # pasif (v3)
YER_YARILMASI_CAMERA_LINE_V2 = ("Kamera: hit kamerası (caddenin karşısında yüksek balkon, göz hizası, normal lens, "
                                "sabit, depremle sarsılır)")   # pasif
YER_YARILMASI_WARNING = ("⚠️ Gerçekçilik: yarık gerçek asfalt, toprak ve kaya mı (lav, ateş, parlama yok mu), insanlar "
                         "tam hızla koşuyor mu, video yapay görünüyor mu?")
YER_YARILMASI_WEATHER = "gündüz, doğal ışık (stil ekinde ışık satırı yok)"   # 18 Kas v3
YER_YARILMASI_WEATHER_V2 = "gündüz, doğal ışık, havada toz (stil ekinde raw natural daylight, dust in the air)"   # pasif
YER_YARILMASI_CONFIRM_DESC = ("İlk kareden cadde parçalanıyor: geniş, düzensiz bir deprem yarığı kameranın önünden "
                              "caddeyi soldan sağa keser, asfalt parçaları içine düşer, yarık genişlemeye devam eder. "
                              "İnsanlar kenarlardan kaçar. Ortada bir şehir otobüsü kenarda fren yapar, yan yatar ve "
                              "yarığa devrilir, yol kopmaya devam eder. Finalde karşı kenardaki köşe binası, kadrajda "
                              "büyük, yan yatıp yarığa çöker. Zemin hiç durmadan sarsılır. Lav yok, ateş yok, patlama "
                              "yok.")   # 18 Kas v4
YER_YARILMASI_CONFIRM_DESC_V3 = ("İlk saniyede cadde ortadan yarılır: asfalt kalkar, düzensiz uzun bir deprem yarığı "
                                 "kameraya doğru yırtılır. Beş altı kişi kaldırımlardan kaçar. Ortada bir şehir "
                                 "otobüsü yarığa devrilir; finalde karşıdaki binanın cephesi yarığa çöker. Zemin hiç "
                                 "durmadan sarsılır. Lav yok, ateş yok, sel suyu yok.")   # pasif (v3)
YER_YARILMASI_CONFIRM_DESC_V2 = ("Büyük bir deprem yarığı caddenin ortasından açılır: asfalt yarılır, derin ve geniş bir "
                              "uçuruma çöker, yarık caddeden kameraya doğru ilerler. Beş altı kişi kaldırımlardan "
                              "kaçar. Ortada park halindeki arabalar ya da bir şehir otobüsü uçuruma devrilir; finalde "
                              "karşıdaki binanın cephesi ya da caddenin bir bölümü uçuruma çöker. Lav yok, ateş yok, "
                              "sel suyu yok.")
# Kie öncesi son kontrol (büyük/küçük harf fark etmez)
# 18 Kas v4: ilk kareden yatay yarık (soldan sağa), köşe binası çatı terası (çapraz), teras korkuluğu kilidi, hiç
# sakin an yok, final kadrajda büyük, ince çizilmiş çatlak yok; v3'ün "very first second", "splits open" ve balkon
# ifadeleri, hendek ve v1/v2 ifadeleri artık yasak. v3 listeleri _V3, v2 listeleri _V2 (pasif)
YER_YARILMASI_REQUIRED = ("very first frame", "jagged earthquake fissure", "from left to right",
                          "rooftop terrace of a corner building", "diagonally across the street", "normal lens",
                          "terrace railing stays", "never moves forward", "never a calm moment", "big in frame",
                          "never thin drawn cracks")
YER_YARILMASI_FORBIDDEN = ("tornado", "funnel", "tsunami", "drone", "aerial", "slow-motion", "sinkhole", "crater",
                           "trench", "has already torn open", "straight chasm", "very first second", "splits open",
                           "balcony", "parked cars", "section of the avenue")
YER_YARILMASI_REQUIRED_V3 = ("very first second", "jagged earthquake fissure", "high balcony", "normal lens",
                             "balcony railing stays", "never moves forward", "never a calm moment")
YER_YARILMASI_FORBIDDEN_V3 = ("tornado", "funnel", "tsunami", "drone", "aerial", "slow-motion", "sinkhole", "crater",
                              "has already torn open", "straight chasm", "parked cars", "section of the avenue")
YER_YARILMASI_REQUIRED_V2 = ("earthquake fissure", "chasm", "high balcony", "normal lens", "has already torn open",
                             "long, straight chasm", "balcony railing stays", "never moves forward")
YER_YARILMASI_FORBIDDEN_V2 = ("tornado", "funnel", "tsunami", "drone", "aerial", "slow-motion", "sinkhole", "crater",
                              "rips open")
_YY = YER_YARILMASI
_YER_YARILMASI_GEO_MEMORY: list[str] = []


def yer_yarilmasi_is_active(event: str | None) -> bool:
    return event == YER_YARILMASI_EVENT


def yer_yarilmasi_tail() -> str:
    return _YY["tail"]


def yer_yarilmasi_opening(geo: str) -> str:
    if geo not in _YY["geos"]:
        raise es.StructureError(f"{YER_YARILMASI_MODE_LABEL}: {geo} bu kategoride yok (coğrafya G1-G6)")
    return _YY["opening"].format(place=_YY["geos"][geo]["place"])


def yer_yarilmasi_mid(mid: str) -> str:
    if mid not in _YY["mids"]:
        raise es.StructureError(f"{YER_YARILMASI_MODE_LABEL}: {mid} bu kategoride yok (orta {'/'.join(_YY['mids'])})")
    return _YY["mids"][mid]


def yer_yarilmasi_final(final: str) -> str:
    if final not in _YY["finals"]:
        raise es.StructureError(f"{YER_YARILMASI_MODE_LABEL}: {final} bu kategoride yok (final "
                                f"{'/'.join(_YY['finals'])})")
    return _YY["finals"][final]


def yer_yarilmasi_story(geo: str, mid: str, final: str) -> str:
    """Sıra: açılış + orta + final (zaman etiketleriyle)."""
    a, b, c = es.SLICE_LABELS
    return f"{a}: {yer_yarilmasi_opening(geo)} {b}: {yer_yarilmasi_mid(mid)} {c}: {yer_yarilmasi_final(final)}"


def yer_yarilmasi_prompt(geo: str, mid: str, final: str) -> str:
    """Prompt = AÇILIŞ + " " + ORTA + " " + FİNAL + " " + STİL."""
    from core.creative_engine import join_story_and_style
    return join_story_and_style(yer_yarilmasi_story(geo, mid, final), yer_yarilmasi_tail())


def yer_yarilmasi_tags(history: list[str]) -> list[str]:
    """Combo Key'lerden + süreç hafızasından O*+F* çiftleri (eskiden yeniye)."""
    return [t for t in es.beat_history(YER_YARILMASI_EVENT, history or []) if re.fullmatch(r"O\d+\+F\d+", t)]


def _yy_pick(ids: list[str], seen: list[str], block: int, rng=None) -> str:
    """Tek seçenek varsa LRU atlanır (rastgelelik tüketilmez); birden çoksa son `block` elenir."""
    if len(ids) == 1:
        return ids[0]
    return _block_pick(ids, seen, block, rng)


def yer_yarilmasi_choose_mid(tags: list[str], rng=None) -> str:
    return _yy_pick(list(_YY["mids"]), [t.split("+")[0] for t in tags], YER_YARILMASI_MID_BLOCK, rng)


def yer_yarilmasi_choose_final(tags: list[str], rng=None) -> str:
    return _yy_pick(list(_YY["finals"]), [t.split("+")[1] for t in tags], YER_YARILMASI_FINAL_BLOCK, rng)


def yer_yarilmasi_axes_history(records: list | None, key: str) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu kategorinin `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == YER_YARILMASI_EVENT
                and axes.get("mod") == YER_YARILMASI_MOD and axes.get(key)):
            out.append(axes[key])
    return out


def yer_yarilmasi_choose_geo(used: list[str] | None = None, rng=None) -> str:
    seen = list(_YER_YARILMASI_GEO_MEMORY if used is None else used)
    return _block_pick(list(_YY["geos"]), seen, YER_YARILMASI_GEO_BLOCK, rng)


def yer_yarilmasi_lines(tb: dict) -> str:
    """✋ Onay satırları: mod, coğrafya, orta, final, kamera, kelime/karakter, eksenler + tekrar önleme, uyarı."""
    text = tb["prompt"]
    g = _YY["geos"][tb["geo"]]
    lines = [
        f"Mod: {YER_YARILMASI_MODE_LABEL}",
        f"Coğrafya: {tb['geo']} {g['name']} «{g['place']}»",
        f"Orta (4-9s): {tb['mid']} «{yer_yarilmasi_mid(tb['mid'])}»",
        f"Final (9-15s): {tb['final']} «{yer_yarilmasi_final(tb['final'])}»",
        YER_YARILMASI_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {YER_YARILMASI_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {YER_YARILMASI_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(YER_YARILMASI_WARNING)
    return "\n".join(lines)


def yer_yarilmasi_axes_json(tag: str, geo: str, excluded: dict | None = None) -> str:
    import core.axes_history as ah
    axes = {"spot": YER_YARILMASI_SPOT, "view": None, "light": None, "vehicle": None, "people": 5, "beats": tag,
            "mod": YER_YARILMASI_MOD, "kategori": YER_YARILMASI_NOTION_CATEGORY, "cografya": geo}
    return ah.axes_json(YER_YARILMASI_EVENT, axes, excluded)


def yer_yarilmasi_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                              records: list | None = None, rng=None, history_source: str = "bellek") -> dict:
    """🌍 Yer yarılması sahnesi: GPT yok, normal hat yok. records = Notion "Eksenler" ham kayıtları (None = okunamadı /
    yükleyici yok: süreç hafızası). Coğrafya son 3, orta/final son 1. structure["yer_yarilmasi"] Kie öncesi son
    denetimin (submit_issues) kaynağıdır."""
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, YER_YARILMASI_DOMAIN) or not yer_yarilmasi_is_active(event):
        raise es.StructureError(f"{YER_YARILMASI_MODE_LABEL} kurulamadı: {domain} / {event}")
    r = rng or random
    geo_used = yer_yarilmasi_axes_history(records, "cografya")
    tags = yer_yarilmasi_axes_history(records, "beats") if records is not None else yer_yarilmasi_tags(history or [])
    geo = yer_yarilmasi_choose_geo(geo_used, r)
    mid = yer_yarilmasi_choose_mid(tags, r)
    final = yer_yarilmasi_choose_final(tags, r)
    tag = es.beat_tag(mid, final)
    es.remember_beats(YER_YARILMASI_EVENT, tag)   # seçim anı hafızası (TEST/iptal da sayılır)
    _YER_YARILMASI_GEO_MEMORY.append(geo)
    del _YER_YARILMASI_GEO_MEMORY[:-12]
    story = yer_yarilmasi_story(geo, mid, final)
    tail = yer_yarilmasi_tail()
    prompt = yer_yarilmasi_prompt(geo, mid, final)
    g = _YY["geos"][geo]
    opening, mid_text, final_text = yer_yarilmasi_opening(geo), yer_yarilmasi_mid(mid), yer_yarilmasi_final(final)
    plain = " ".join([opening, mid_text, final_text])
    repeat = (f"coğrafya son {YER_YARILMASI_GEO_BLOCK} elendi · orta son {YER_YARILMASI_MID_BLOCK} · final son "
              f"{YER_YARILMASI_FINAL_BLOCK}")
    base_trace = {"pipeline": "creative", "structured": True, "domain": YER_YARILMASI_DOMAIN,
                  "event": YER_YARILMASI_EVENT, "ship": "None", "camera": SKELETON_CAMERA, "view": None,
                  "view_source": None, "place": g["place"], "count_range": [5, 6], "people_running": 5,
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=YER_YARILMASI_MODE_LABEL,
        camera="hit kamerası (the camera stays fixed on the fissure, shaking with the quake); rooftop terrace of a "
               "corner building diagonally across the street, normal lens",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot="Rooftop terrace of a corner building (köşe binanın çatı terası, çapraz açı, normal lens, sabit, "
             "korkuluk kadrajın altında)",
        weather=YER_YARILMASI_WEATHER,
        axes={"coğrafya": f"{geo} {g['name']}", "orta": mid, "final": final,
              "kamera modu": "elde, sabit, depremle sarsılır"},
        repeat=repeat)
    trace = {**trace, "mode": YER_YARILMASI_MOD, "cografya": geo, "axes_source": history_source}
    tb = {"event": YER_YARILMASI_EVENT, "geo": geo, "mid": mid, "final": final, "story": story, "suffix": tail,
          "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = yer_yarilmasi_lines(tb)
    seen_geo = list(geo_used if geo_used is not None else _YER_YARILMASI_GEO_MEMORY[:-1])
    excluded = {"cografya": [x for x in _YY["geos"] if x in seen_geo[-YER_YARILMASI_GEO_BLOCK:]]}
    axes_json = yer_yarilmasi_axes_json(tag, geo, excluded)
    structure = {YER_YARILMASI_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {YER_YARILMASI_MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": 5, "kadraj": "teras",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = yer_yarilmasi_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{YER_YARILMASI_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{YER_YARILMASI_DOMAIN}|none|{YER_YARILMASI_EVENT.lower()}|{YER_YARILMASI_SPOT}##{tag}|"
             f"{SKELETON_CAMERA}")
    return {"domain": YER_YARILMASI_DOMAIN, "event": YER_YARILMASI_EVENT, "ship": None, "spot": YER_YARILMASI_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def yer_yarilmasi_camera_issues(text: str, geo: str | None = None) -> list[str]:
    """Kie öncesi son kontrol: YER_YARILMASI_REQUIRED (v4: very first frame, jagged earthquake fissure, from left to
    right, rooftop terrace of a corner building, diagonally across the street, normal lens, terrace railing stays,
    never moves forward, never a calm moment, big in frame, never thin drawn cracks) ve seçilen G'nin place metni var;
    YER_YARILMASI_FORBIDDEN'dan (tornado, funnel, tsunami, drone, aerial, slow-motion, sinkhole, crater, trench, has
    already torn open, straight chasm, very first second, splits open, balcony, parked cars, section of the avenue)
    hiçbiri yok (büyük/küçük harf fark etmez). İhlal = gönderilmez."""
    out = []
    text = text or ""
    low = text.lower()
    for need in YER_YARILMASI_REQUIRED:
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [k for k, v in _YY["geos"].items() if v["place"] in text]
    if not places:
        out.append("G1-G6 yer metni yok")
    elif geo is not None and places != [geo]:
        out.append(f"yer metni seçilen coğrafya değil ({geo}: {places})")
    for bad in YER_YARILMASI_FORBIDDEN:
        if bad.lower() in low:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    return out


def yer_yarilmasi_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin bu kalıpla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure[YER_YARILMASI_MOD]
    if tb.get("surum") == "v9":   # 9 Ara 2026 (Aşama 5e)
        import core.yy_v9 as y9
        return y9.issues(structure, info)
    if tb.get("surum") == "v8":   # 3 Ara 2026: v8 kaydı kendi kalıbıyla denetlenir
        return yer_yarilmasi_v8_issues(structure, info)
    if tb.get("surum") == "v7":   # 1 Ara 2026: v7 (çeşitlilik) kaydı kendi kalıbıyla denetlenir
        return yer_yarilmasi_v7_issues(structure, info)
    if tb.get("surum") == YER_YARILMASI_V6_SURUM:   # 26 Kas: v6 (hit kopyası) kaydı kendi kalıbıyla denetlenir
        return yer_yarilmasi_v6_issues(structure, info)
    if tb.get("surum") == YER_YARILMASI_V5_SURUM:   # 25 Kas: v5 kaydı kendi kalıbıyla denetlenir (pasif)
        return yer_yarilmasi_v5_issues(structure, info)
    if tb.get("geo") not in _YY["geos"]:
        return [f"coğrafya G1-G6 değil ({tb.get('geo')})"]
    if tb.get("mid") not in _YY["mids"]:
        return [f"orta aktif seçenek değil ({tb.get('mid')})"]
    if tb.get("final") not in _YY["finals"]:
        return [f"final aktif seçenek değil ({tb.get('final')})"]
    story = yer_yarilmasi_story(tb["geo"], tb["mid"], tb["final"])
    prompt = yer_yarilmasi_prompt(tb["geo"], tb["mid"], tb["final"])
    out = []
    if info.get("style_suffix") != yer_yarilmasi_tail():
        out.append("stil eki Yer yarılması kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += yer_yarilmasi_camera_issues(text, tb["geo"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > YER_YARILMASI_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {YER_YARILMASI_MAX_WORDS})")
    if len(text) > YER_YARILMASI_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {YER_YARILMASI_MAX_CHARS})")
    return out


# ── 🌍 Yer yarılması v5 (25 Kas 2026, Bahadır): 26 Kas'tan beri PASİF (config "yer_yarilmasi_surum": "v5") ──────────────────────────────────────────────────────────
# Kamera, açılış, stil eki ve G1-G6 metinleri v4 ile bayt bayt aynı (aynı nesneler okunur, kopya yok). Yeni: orta
# havuzu M1 (park halindeki arabalar) / M2 (teslimat kamyonu) / M3 (tramvay, yalnız coğrafya metninde tramvay geçen
# G'lerde; şu an hiçbirinde geçmiyor, M3 pasif), final havuzu F1 (v4 F3 cümlesi aynen) / F2 (yaya üst geçidi),
# coğrafya menüsü (menüden seçilen G tekrar önlemeye takılmaz). Kayıt M*+F*; v1-v4'ün O*+F* kayıtları orta/final LRU'ya
# girmez (F1/F2 adları eski sürümlerde başka cümleydi). v4 silinmedi ve çalışır: config "yer_yarilmasi_surum": "v4"
# (yukarıdaki fonksiyonlar aynen). v4 orta O3 ve v4 final F3 kimliği v5'te seçilemez.
YER_YARILMASI_V5_SURUM = "v5"
YER_YARILMASI_SURUM_KEY = "yer_yarilmasi_surum"               # config: "v4" / "v5" = pasif kalıplar, yoksa v6 (26 Kas)
YER_YARILMASI_GEO_KEY = "yer_yarilmasi_geo"                   # config: menüden seçilen G1-G6 (None = 🎲 Rastgele)
YER_YARILMASI_V5_MODE_LABEL = "Yer yarılması · kod hikâye (v5: yeni orta havuzu + coğrafya menüsü)"   # ✋ Onay
YER_YARILMASI_V5_VERSION_LINE = ("Sürüm: yer_yar v5 (v4 kamera/açılış birebir + yeni orta havuzu + bina/üst geçit "
                                 "finali + coğrafya menüsü)")
YER_YARILMASI_GEO_BUTTONS = {"G1": "🇺🇸 ABD Kaliforniya", "G2": "🇺🇸 ABD şehir merkezi", "G3": "🇲🇽 Meksika",
                             "G4": "🇧🇷 Brezilya", "G5": "🇨🇱 Şili", "G6": "🇯🇵 Japonya"}
YER_YARILMASI_V5_MIDS = {
    "M1": "Cars parked along the curb slide sideways into the widening fissure one after another.",
    "M2": "A delivery truck brakes too late and plunges nose-first into the fissure, its rear wheels lifting into the "
          "air.",
}
YER_YARILMASI_V5_TRAM_MIDS = {   # yalnız yer metninde tramvay geçen coğrafyalarda (yer_yarilmasi_v5_tram_geos)
    "M3": "A tram derails at the edge of the fissure, tips over and slides in.",
}
YER_YARILMASI_V5_FINALS = {
    "F1": YER_YARILMASI["finals"]["F3"],   # v4 köşe binası finali, aynen
    "F2": "A pedestrian overpass spanning the street cracks at both ends and collapses into the fissure.",
}
YER_YARILMASI_V5_CONFIRM_DESC = ("İlk kareden cadde parçalanıyor: geniş, düzensiz bir deprem yarığı kameranın önünden "
                                 "caddeyi soldan sağa keser, asfalt parçaları içine düşer, yarık genişlemeye devam "
                                 "eder. İnsanlar kenarlardan kaçar. Ortada park halindeki arabalar art arda yarığa "
                                 "kayar ya da geç fren yapan bir teslimat kamyonu burun üstü yarığa düşer. Finalde "
                                 "kadrajda büyük köşe binası yan yatıp yarığa çöker ya da yaya üst geçidi iki ucundan "
                                 "çatlayıp yarığa çöker. Zemin hiç durmadan sarsılır. Lav yok, ateş yok, patlama yok.")
# Kie öncesi: v4 listeleri; "big in frame" yalnız F1 cümlesinde olduğu için finale bağlı. Otobüs v5'te yasak.
YER_YARILMASI_V5_REQUIRED = tuple(x for x in YER_YARILMASI_REQUIRED if x != "big in frame")
YER_YARILMASI_V5_FINAL_REQUIRED = {"F1": "big in frame", "F2": "pedestrian overpass"}
YER_YARILMASI_V5_FORBIDDEN = YER_YARILMASI_FORBIDDEN + ("city bus",)


def yer_yarilmasi_v5_tram_geos() -> list[str]:
    """Yer metninde tramvay geçen coğrafyalar (metinden okunur, elle liste yok)."""
    return [g for g, v in _YY["geos"].items() if re.search(r"\b(?:tram(?:s|way|ways|lines?)?|streetcars?)\b", v["place"], re.I)]


def yer_yarilmasi_v5_mids(geo: str) -> dict[str, str]:
    """Bu coğrafyada seçilebilen ortalar (M3 yalnız tramvaylı coğrafyada)."""
    return {**YER_YARILMASI_V5_MIDS, **(YER_YARILMASI_V5_TRAM_MIDS if geo in yer_yarilmasi_v5_tram_geos() else {})}


def yer_yarilmasi_v5_mid(geo: str, mid: str) -> str:
    mids = yer_yarilmasi_v5_mids(geo)
    if mid not in mids:
        raise es.StructureError(f"{YER_YARILMASI_V5_MODE_LABEL}: {mid} {geo} için yok (orta {'/'.join(mids)})")
    return mids[mid]


def yer_yarilmasi_v5_final(final: str) -> str:
    if final not in YER_YARILMASI_V5_FINALS:
        raise es.StructureError(f"{YER_YARILMASI_V5_MODE_LABEL}: {final} yok (final "
                                f"{'/'.join(YER_YARILMASI_V5_FINALS)})")
    return YER_YARILMASI_V5_FINALS[final]


def yer_yarilmasi_v5_story(geo: str, mid: str, final: str) -> str:
    """Sıra: açılış (v4) + orta + final (zaman etiketleriyle)."""
    a, b, c = es.SLICE_LABELS
    return (f"{a}: {yer_yarilmasi_opening(geo)} {b}: {yer_yarilmasi_v5_mid(geo, mid)} "
            f"{c}: {yer_yarilmasi_v5_final(final)}")


def yer_yarilmasi_v5_prompt(geo: str, mid: str, final: str) -> str:
    """Prompt = AÇILIŞ (v4) + " " + ORTA + " " + FİNAL + " " + STİL (v4)."""
    from core.creative_engine import join_story_and_style
    return join_story_and_style(yer_yarilmasi_v5_story(geo, mid, final), yer_yarilmasi_tail())


def yer_yarilmasi_v5_tags(tags: list[str]) -> list[str]:
    """Yalnız v5 çiftleri (M*+F*)."""
    return [t for t in tags or [] if re.fullmatch(r"M\d+\+F\d+", t)]


def yer_yarilmasi_v5_lines(tb: dict) -> str:
    """✋ Onay satırları: mod, sürüm, coğrafya (menü / rastgele), orta, final, kamera, kelime/karakter, eksenler +
    tekrar önleme, uyarı. Boş alan satırı yok (araç ekseni yok)."""
    text = tb["prompt"]
    g = _YY["geos"][tb["geo"]]
    lines = [
        f"Mod: {YER_YARILMASI_V5_MODE_LABEL}",
        YER_YARILMASI_V5_VERSION_LINE,
        f"Coğrafya: {tb['geo']} {g['name']} «{g['place']}» ({tb['geo_source']})",
        f"Orta (4-9s): {tb['mid']} «{yer_yarilmasi_v5_mid(tb['geo'], tb['mid'])}»",
        f"Final (9-15s): {tb['final']} «{yer_yarilmasi_v5_final(tb['final'])}»",
        YER_YARILMASI_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {YER_YARILMASI_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {YER_YARILMASI_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(YER_YARILMASI_WARNING)
    return "\n".join(lines)


def yer_yarilmasi_v5_axes_json(tb: dict, tag: str, excluded: dict | None = None) -> str:
    import core.axes_history as ah
    axes = {"spot": YER_YARILMASI_SPOT, "view": None, "light": None, "vehicle": None, "people": 5, "beats": tag,
            "mod": YER_YARILMASI_MOD, "kategori": YER_YARILMASI_NOTION_CATEGORY, "cografya": tb["geo"],
            "cografya_kaynak": tb["geo_source"], "surum": YER_YARILMASI_V5_SURUM}
    return ah.axes_json(YER_YARILMASI_EVENT, axes, excluded)


def yer_yarilmasi_v5_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                                 records: list | None = None, rng=None, history_source: str = "bellek",
                                 geo: str | None = None) -> dict:
    """🌍 Yer yarılması v5 sahnesi: GPT yok, normal hat yok. geo = menüden seçilen G (tekrar önlemeye takılmaz; None =
    🎲 Rastgele, son 3 elenir). Orta/final son 1. records = Notion "Eksenler" ham kayıtları (None = süreç hafızası).
    structure["yer_yarilmasi"] Kie öncesi son denetimin (submit_issues) kaynağıdır."""
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    label = YER_YARILMASI_V5_MODE_LABEL
    if domain not in (None, YER_YARILMASI_DOMAIN) or not yer_yarilmasi_is_active(event):
        raise es.StructureError(f"{label} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in _YY["geos"]:
        raise es.StructureError(f"{label}: {geo} bu kategoride yok (coğrafya G1-G6)")
    r = rng or random
    geo_used = yer_yarilmasi_axes_history(records, "cografya")
    tags = yer_yarilmasi_v5_tags(yer_yarilmasi_axes_history(records, "beats") if records is not None
                                 else es.beat_history(YER_YARILMASI_EVENT, history or []))
    seen_geo = list(_YER_YARILMASI_GEO_MEMORY if geo_used is None else geo_used)
    geo_source = "menü" if geo is not None else "rastgele"
    if geo is None:
        geo = yer_yarilmasi_choose_geo(seen_geo, r)
        excluded = {"cografya": [x for x in _YY["geos"] if x in seen_geo[-YER_YARILMASI_GEO_BLOCK:]]}
    else:
        excluded = {"cografya": []}
    mid = _yy_pick(list(yer_yarilmasi_v5_mids(geo)), [t.split("+")[0] for t in tags], YER_YARILMASI_MID_BLOCK, r)
    final = _yy_pick(list(YER_YARILMASI_V5_FINALS), [t.split("+")[1] for t in tags], YER_YARILMASI_FINAL_BLOCK, r)
    tag = es.beat_tag(mid, final)
    es.remember_beats(YER_YARILMASI_EVENT, tag)   # seçim anı hafızası (TEST/iptal da sayılır)
    _YER_YARILMASI_GEO_MEMORY.append(geo)         # menü seçimi de sonraki 🎲 Rastgele için sayılır
    del _YER_YARILMASI_GEO_MEMORY[:-12]
    story = yer_yarilmasi_v5_story(geo, mid, final)
    tail = yer_yarilmasi_tail()
    prompt = yer_yarilmasi_v5_prompt(geo, mid, final)
    g = _YY["geos"][geo]
    opening = yer_yarilmasi_opening(geo)
    mid_text, final_text = yer_yarilmasi_v5_mid(geo, mid), yer_yarilmasi_v5_final(final)
    plain = " ".join([opening, mid_text, final_text])
    geo_repeat = (f"coğrafya menüden ({geo})" if geo_source == "menü"
                  else f"coğrafya son {YER_YARILMASI_GEO_BLOCK} elendi")
    repeat = f"{geo_repeat} · orta son {YER_YARILMASI_MID_BLOCK} · final son {YER_YARILMASI_FINAL_BLOCK}"
    base_trace = {"pipeline": "creative", "structured": True, "domain": YER_YARILMASI_DOMAIN,
                  "event": YER_YARILMASI_EVENT, "ship": "None", "camera": SKELETON_CAMERA, "view": None,
                  "view_source": None, "place": g["place"], "count_range": [5, 6], "people_running": 5,
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera="hit kamerası (the camera stays fixed on the fissure, shaking with the quake); rooftop terrace of a "
               "corner building diagonally across the street, normal lens",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot="Rooftop terrace of a corner building (köşe binanın çatı terası, çapraz açı, normal lens, sabit, "
             "korkuluk kadrajın altında)",
        weather=YER_YARILMASI_WEATHER,
        axes={"sürüm": YER_YARILMASI_V5_SURUM, "coğrafya": f"{geo} {g['name']} ({geo_source})", "orta": mid,
              "final": final, "kamera modu": "elde, sabit, depremle sarsılır"},
        repeat=repeat)
    trace = {**trace, "mode": YER_YARILMASI_MOD, "surum": YER_YARILMASI_V5_SURUM, "cografya": geo,
             "axes_source": history_source, "no_vehicle_axis": True}   # 🔍 Ayrıntı'da "Araç: None" basılmaz
    tb = {"event": YER_YARILMASI_EVENT, "surum": YER_YARILMASI_V5_SURUM, "geo": geo, "geo_source": geo_source,
          "mid": mid, "final": final, "story": story, "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = yer_yarilmasi_v5_lines(tb)
    axes_json = yer_yarilmasi_v5_axes_json(tb, tag, excluded)
    structure = {YER_YARILMASI_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": 5, "kadraj": "teras",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = yer_yarilmasi_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{label} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{YER_YARILMASI_DOMAIN}|none|{YER_YARILMASI_EVENT.lower()}|{YER_YARILMASI_SPOT}##{tag}|"
             f"{SKELETON_CAMERA}")
    return {"domain": YER_YARILMASI_DOMAIN, "event": YER_YARILMASI_EVENT, "ship": None, "spot": YER_YARILMASI_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def yer_yarilmasi_v5_text_issues(text: str, geo: str, final: str) -> list[str]:
    """Kie öncesi son kontrol (v5): zorunlu ifadeler + finale bağlı zorunlu ifade + yalnız seçilen G'nin yer metni var,
    yasakların hiçbiri yok (büyük/küçük harf fark etmez). İhlal = gönderilmez."""
    out = []
    text = text or ""
    low = text.lower()
    for need in YER_YARILMASI_V5_REQUIRED + (YER_YARILMASI_V5_FINAL_REQUIRED[final],):
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [k for k, v in _YY["geos"].items() if v["place"] in text]
    if places != [geo]:
        out.append(f"yer metni seçilen coğrafya değil ({geo}: {places})")
    for bad in YER_YARILMASI_V5_FORBIDDEN:
        if bad.lower() in low:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    return out


def yer_yarilmasi_v5_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin v5 kalıbıyla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure[YER_YARILMASI_MOD]
    if tb.get("geo") not in _YY["geos"]:
        return [f"coğrafya G1-G6 değil ({tb.get('geo')})"]
    if tb.get("mid") not in yer_yarilmasi_v5_mids(tb["geo"]):
        return [f"orta aktif seçenek değil ({tb.get('mid')})"]
    if tb.get("final") not in YER_YARILMASI_V5_FINALS:
        return [f"final aktif seçenek değil ({tb.get('final')})"]
    key = (tb["geo"], tb["mid"], tb["final"])
    out = []
    if info.get("style_suffix") != yer_yarilmasi_tail():
        out.append("stil eki Yer yarılması kalıbı değil")
    if info.get("story") != yer_yarilmasi_v5_story(*key):
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != yer_yarilmasi_v5_prompt(*key):
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += yer_yarilmasi_v5_text_issues(text, tb["geo"], tb["final"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > YER_YARILMASI_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {YER_YARILMASI_MAX_WORDS})")
    if len(text) > YER_YARILMASI_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {YER_YARILMASI_MAX_CHARS})")
    return out


# ── 🌍 Yer yarılması v6 (26 Kas 2026, Bahadır): HİT KOPYASI, AKTİF sürüm ────────────────────────────────────────────
# Temel: 18 Kas hiti (production DB, 17 Kas 23:20, commit e0ca7fd = v4, G5 Santiago + O3 otobüs + F3 köşe binası).
# Açılış, kamera, stil eki, O_BUS (= v4 O3) ve F_BINA (= v4 F3) hit prompt'uyla bayt bayt aynı (aynı nesneler okunur,
# kopya yok). Yeni: O_TRAM (yalnız tramvaylı Y2/Y4), F_GECIT (yaya üst geçidi), Y1-Y6 coğrafya menüsü. v4 G1-G6 ve hitin
# kendi coğrafyası (G5 Santiago) v6'da seçilemez. v5 (M1/M2, F1/F2) ve v4 silinmedi, PASİF: config
# "yer_yarilmasi_surum": "v5" / "v4" ile aynen çalışır (menüde yok). Kayıt O_*+F_*; v1-v5 kayıtları LRU'ya girmez.
YER_YARILMASI_V6_SURUM = "v6"
YER_YARILMASI_V6_MODE_LABEL = "Yer yarılması · kod hikâye (v6: hit kopyası)"   # ✋ Onay
YER_YARILMASI_V6_VERSION_LINE = ("Sürüm: yer_yar v6 (hit kopyası: 18 Kas hit promptu birebir + yeni coğrafya + "
                                 "tramvay/üst geçit)")
YER_YARILMASI_V6_GEOS = {
    "Y1": {"name": "Meksika (Mexico City)",
           "place": "a busy avenue of Mexico City with the Popocatépetl volcano rising behind it"},
    "Y2": {"name": "Portekiz (Lizbon)",
           "place": "a busy avenue of Lisbon with tram tracks and red-roofed hills rising behind it"},
    "Y3": {"name": "İtalya (Napoli)", "place": "a busy avenue of Naples with Mount Vesuvius rising behind it"},
    "Y4": {"name": "İsviçre (Zürih)", "place": "a busy avenue of Zurich with tram tracks and the Alps rising behind it"},
    "Y5": {"name": "Kanada (Vancouver)",
           "place": "a busy avenue of Vancouver with snow-capped mountains rising behind it"},
    "Y6": {"name": "Güney Afrika (Cape Town)", "place": "a busy avenue of Cape Town with Table Mountain rising behind it"},
}
YER_YARILMASI_V6_GEO_BUTTONS = {"Y1": "🇲🇽 Meksika", "Y2": "🇵🇹 Lizbon (tramvay)", "Y3": "🇮🇹 Napoli",
                                "Y4": "🇨🇭 Zürih (tramvay)", "Y5": "🇨🇦 Vancouver", "Y6": "🇿🇦 Cape Town"}
YER_YARILMASI_V6_TRAM_GEOS = ("Y2", "Y4")   # O_TRAM yalnız bunlarda
YER_YARILMASI_V6_MIDS = {
    "O_BUS": YER_YARILMASI["mids"]["O3"],   # hit O3, aynen
}
YER_YARILMASI_V6_TRAM_MIDS = {
    "O_TRAM": "A tram brakes at the edge, tilts sideways and topples into the fissure in a burst of dust as more road "
              "breaks off.",
}
YER_YARILMASI_V6_FINALS = {
    "F_BINA": YER_YARILMASI["finals"]["F3"],   # hit F3, aynen
    "F_GECIT": "The pedestrian overpass on the far edge, big in frame, snaps and collapses into the fissure in a roar "
               "of dust.",
}
YER_YARILMASI_V6_CONFIRM_DESC = ("Hit kopyası: 18 Kasım hitinin açılışı, kamerası ve stili birebir. İlk kareden cadde "
                                 "parçalanıyor: geniş, düzensiz bir deprem yarığı kameranın önünden caddeyi soldan "
                                 "sağa keser, asfalt parçaları içine düşer, yarık genişlemeye devam eder. İnsanlar "
                                 "kenarlardan kaçar. Ortada bir şehir otobüsü (Lizbon ve Zürih'te tramvay da olabilir) "
                                 "kenarda fren yapar, yan yatıp yarığa devrilir. Finalde karşı kenardaki köşe binası "
                                 "ya da yaya üst geçidi, kadrajda büyük, yarığa çöker. Zemin hiç durmadan sarsılır. Lav "
                                 "yok, ateş yok, patlama yok.")
# Kie öncesi: v4 zorunluları ("big in frame" iki finalde de var) + ortaya/finale bağlı ifade; v4 yasakları + v5 ifadeleri
YER_YARILMASI_V6_REQUIRED = YER_YARILMASI_REQUIRED
YER_YARILMASI_V6_MID_REQUIRED = {"O_BUS": "city bus", "O_TRAM": "a tram brakes"}
YER_YARILMASI_V6_FINAL_REQUIRED = {"F_BINA": "corner building on the far edge",
                                   "F_GECIT": "pedestrian overpass on the far edge"}
YER_YARILMASI_V6_BEAT_FORBIDDEN = ("parked along the curb", "slide sideways", "delivery truck", "glass towers")
YER_YARILMASI_V6_FORBIDDEN = YER_YARILMASI_FORBIDDEN + YER_YARILMASI_V6_BEAT_FORBIDDEN
_YER_YARILMASI_V6_TAG = re.compile(r"O_[A-Z]+\+F_[A-Z]+")


def yer_yarilmasi_v6_opening(geo: str) -> str:
    """Hit açılışı (v4 kalıbı, aynı nesne), yalnız {place} Y1-Y6."""
    if geo not in YER_YARILMASI_V6_GEOS:
        raise es.StructureError(f"{YER_YARILMASI_V6_MODE_LABEL}: {geo} bu kategoride yok (coğrafya Y1-Y6)")
    return _YY["opening"].format(place=YER_YARILMASI_V6_GEOS[geo]["place"])


def yer_yarilmasi_v6_mids(geo: str) -> dict[str, str]:
    """Bu coğrafyada seçilebilen ortalar (O_TRAM yalnız Y2/Y4)."""
    return {**YER_YARILMASI_V6_MIDS, **(YER_YARILMASI_V6_TRAM_MIDS if geo in YER_YARILMASI_V6_TRAM_GEOS else {})}


def yer_yarilmasi_v6_mid(geo: str, mid: str) -> str:
    mids = yer_yarilmasi_v6_mids(geo)
    if mid not in mids:
        raise es.StructureError(f"{YER_YARILMASI_V6_MODE_LABEL}: {mid} {geo} için yok (orta {'/'.join(mids)})")
    return mids[mid]


def yer_yarilmasi_v6_final(final: str) -> str:
    if final not in YER_YARILMASI_V6_FINALS:
        raise es.StructureError(f"{YER_YARILMASI_V6_MODE_LABEL}: {final} yok (final "
                                f"{'/'.join(YER_YARILMASI_V6_FINALS)})")
    return YER_YARILMASI_V6_FINALS[final]


def yer_yarilmasi_v6_story(geo: str, mid: str, final: str) -> str:
    a, b, c = es.SLICE_LABELS
    return (f"{a}: {yer_yarilmasi_v6_opening(geo)} {b}: {yer_yarilmasi_v6_mid(geo, mid)} "
            f"{c}: {yer_yarilmasi_v6_final(final)}")


def yer_yarilmasi_v6_prompt(geo: str, mid: str, final: str) -> str:
    """Prompt = AÇILIŞ (hit) + " " + ORTA + " " + FİNAL + " " + STİL (hit)."""
    from core.creative_engine import join_story_and_style
    return join_story_and_style(yer_yarilmasi_v6_story(geo, mid, final), yer_yarilmasi_tail())


def yer_yarilmasi_v6_tags(tags: list[str]) -> list[str]:
    """Yalnız v6 çiftleri (O_*+F_*)."""
    return [t for t in tags or [] if _YER_YARILMASI_V6_TAG.fullmatch(t)]


def yer_yarilmasi_v6_lines(tb: dict) -> str:
    text = tb["prompt"]
    g = YER_YARILMASI_V6_GEOS[tb["geo"]]
    lines = [
        f"Mod: {YER_YARILMASI_V6_MODE_LABEL}",
        YER_YARILMASI_V6_VERSION_LINE,
        f"Coğrafya: {tb['geo']} {g['name']} «{g['place']}» ({tb['geo_source']})",
        f"Orta (4-9s): {tb['mid']} «{yer_yarilmasi_v6_mid(tb['geo'], tb['mid'])}»",
        f"Final (9-15s): {tb['final']} «{yer_yarilmasi_v6_final(tb['final'])}»",
        YER_YARILMASI_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {YER_YARILMASI_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {YER_YARILMASI_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(YER_YARILMASI_WARNING)
    return "\n".join(lines)


def yer_yarilmasi_v6_axes_json(tb: dict, tag: str, excluded: dict | None = None) -> str:
    import core.axes_history as ah
    axes = {"spot": YER_YARILMASI_SPOT, "view": None, "light": None, "vehicle": None, "people": 5, "beats": tag,
            "mod": YER_YARILMASI_MOD, "kategori": YER_YARILMASI_NOTION_CATEGORY, "cografya": tb["geo"],
            "cografya_kaynak": tb["geo_source"], "surum": YER_YARILMASI_V6_SURUM}
    return ah.axes_json(YER_YARILMASI_EVENT, axes, excluded)


def yer_yarilmasi_v6_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                                 records: list | None = None, rng=None, history_source: str = "bellek",
                                 geo: str | None = None) -> dict:
    """🌍 Yer yarılması v6 (hit kopyası) sahnesi: GPT yok, normal hat yok. geo = menüden seçilen Y (tekrar önlemeye
    takılmaz; None = 🎲 Rastgele, son 3 Y elenir). Orta (tramvaylı Y'de) ve final son 1."""
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    label = YER_YARILMASI_V6_MODE_LABEL
    if domain not in (None, YER_YARILMASI_DOMAIN) or not yer_yarilmasi_is_active(event):
        raise es.StructureError(f"{label} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in YER_YARILMASI_V6_GEOS:
        raise es.StructureError(f"{label}: {geo} bu kategoride yok (coğrafya Y1-Y6)")
    r = rng or random
    geo_used = yer_yarilmasi_axes_history(records, "cografya")
    tags = yer_yarilmasi_v6_tags(yer_yarilmasi_axes_history(records, "beats") if records is not None
                                 else es.beat_history(YER_YARILMASI_EVENT, history or []))
    seen_geo = [x for x in (_YER_YARILMASI_GEO_MEMORY if geo_used is None else geo_used) if x in YER_YARILMASI_V6_GEOS]
    geo_source = "menü" if geo is not None else "rastgele"
    if geo is None:
        geo = _block_pick(list(YER_YARILMASI_V6_GEOS), seen_geo, YER_YARILMASI_GEO_BLOCK, r)
        excluded = {"cografya": [x for x in YER_YARILMASI_V6_GEOS if x in seen_geo[-YER_YARILMASI_GEO_BLOCK:]]}
    else:
        excluded = {"cografya": []}
    mid = _yy_pick(list(yer_yarilmasi_v6_mids(geo)), [t.split("+")[0] for t in tags], YER_YARILMASI_MID_BLOCK, r)
    final = _yy_pick(list(YER_YARILMASI_V6_FINALS), [t.split("+")[1] for t in tags], YER_YARILMASI_FINAL_BLOCK, r)
    tag = es.beat_tag(mid, final)
    es.remember_beats(YER_YARILMASI_EVENT, tag)   # seçim anı hafızası (TEST/iptal da sayılır)
    _YER_YARILMASI_GEO_MEMORY.append(geo)         # menü seçimi de sonraki 🎲 Rastgele için sayılır
    del _YER_YARILMASI_GEO_MEMORY[:-12]
    story = yer_yarilmasi_v6_story(geo, mid, final)
    tail = yer_yarilmasi_tail()
    prompt = yer_yarilmasi_v6_prompt(geo, mid, final)
    g = YER_YARILMASI_V6_GEOS[geo]
    opening = yer_yarilmasi_v6_opening(geo)
    mid_text, final_text = yer_yarilmasi_v6_mid(geo, mid), yer_yarilmasi_v6_final(final)
    plain = " ".join([opening, mid_text, final_text])
    geo_repeat = (f"coğrafya menüden ({geo})" if geo_source == "menü"
                  else f"coğrafya son {YER_YARILMASI_GEO_BLOCK} elendi")
    mid_repeat = (f"orta son {YER_YARILMASI_MID_BLOCK}" if geo in YER_YARILMASI_V6_TRAM_GEOS
                  else "orta tek (O_BUS)")
    repeat = f"{geo_repeat} · {mid_repeat} · final son {YER_YARILMASI_FINAL_BLOCK}"
    base_trace = {"pipeline": "creative", "structured": True, "domain": YER_YARILMASI_DOMAIN,
                  "event": YER_YARILMASI_EVENT, "ship": "None", "camera": SKELETON_CAMERA, "view": None,
                  "view_source": None, "place": g["place"], "count_range": [5, 6], "people_running": 5,
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera="hit kamerası (the camera stays fixed on the fissure, shaking with the quake); rooftop terrace of a "
               "corner building diagonally across the street, normal lens",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot="Rooftop terrace of a corner building (köşe binanın çatı terası, çapraz açı, normal lens, sabit, "
             "korkuluk kadrajın altında)",
        weather=YER_YARILMASI_WEATHER,
        axes={"sürüm": YER_YARILMASI_V6_SURUM, "coğrafya": f"{geo} {g['name']} ({geo_source})", "orta": mid,
              "final": final, "kamera modu": "elde, sabit, depremle sarsılır"},
        repeat=repeat)
    trace = {**trace, "mode": YER_YARILMASI_MOD, "surum": YER_YARILMASI_V6_SURUM, "cografya": geo,
             "axes_source": history_source, "no_vehicle_axis": True}   # 🔍 Ayrıntı'da "Araç: None" basılmaz
    tb = {"event": YER_YARILMASI_EVENT, "surum": YER_YARILMASI_V6_SURUM, "geo": geo, "geo_source": geo_source,
          "mid": mid, "final": final, "story": story, "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = yer_yarilmasi_v6_lines(tb)
    axes_json = yer_yarilmasi_v6_axes_json(tb, tag, excluded)
    structure = {YER_YARILMASI_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": 5, "kadraj": "teras",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = yer_yarilmasi_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{label} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{YER_YARILMASI_DOMAIN}|none|{YER_YARILMASI_EVENT.lower()}|{YER_YARILMASI_SPOT}##{tag}|"
             f"{SKELETON_CAMERA}")
    return {"domain": YER_YARILMASI_DOMAIN, "event": YER_YARILMASI_EVENT, "ship": None, "spot": YER_YARILMASI_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def yer_yarilmasi_v6_text_issues(text: str, geo: str, mid: str, final: str) -> list[str]:
    """Kie öncesi son kontrol (v6): zorunlular + ortaya/finale bağlı ifade + yalnız seçilen Y'nin yer metni, yasak yok."""
    out = []
    text = text or ""
    low = text.lower()
    for need in YER_YARILMASI_V6_REQUIRED + (YER_YARILMASI_V6_MID_REQUIRED[mid], YER_YARILMASI_V6_FINAL_REQUIRED[final]):
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [k for k, v in YER_YARILMASI_V6_GEOS.items() if v["place"] in text]
    places += [k for k, v in _YY["geos"].items() if v["place"] in text]
    if places != [geo]:
        out.append(f"yer metni seçilen coğrafya değil ({geo}: {places})")
    for bad in YER_YARILMASI_V6_FORBIDDEN:
        if bad.lower() in low:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    return out


def yer_yarilmasi_v6_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin v6 kalıbıyla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure[YER_YARILMASI_MOD]
    if tb.get("geo") not in YER_YARILMASI_V6_GEOS:
        return [f"coğrafya Y1-Y6 değil ({tb.get('geo')})"]
    if tb.get("mid") not in yer_yarilmasi_v6_mids(tb["geo"]):
        return [f"orta aktif seçenek değil ({tb.get('mid')})"]
    if tb.get("final") not in YER_YARILMASI_V6_FINALS:
        return [f"final aktif seçenek değil ({tb.get('final')})"]
    key = (tb["geo"], tb["mid"], tb["final"])
    out = []
    if info.get("style_suffix") != yer_yarilmasi_tail():
        out.append("stil eki Yer yarılması kalıbı değil")
    if info.get("story") != yer_yarilmasi_v6_story(*key):
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != yer_yarilmasi_v6_prompt(*key):
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += yer_yarilmasi_v6_text_issues(text, *key)
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > YER_YARILMASI_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {YER_YARILMASI_MAX_WORDS})")
    if len(text) > YER_YARILMASI_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {YER_YARILMASI_MAX_CHARS})")
    return out


# ── 💧 Baraj (27 Kas 2026, Bahadır): yeni kategori, tek olay "Baraj yıkılır", kod hikâye v1 ─────────────────────────
# Hikâyeyi GPT değil kod yazar (birebir). Olay normal havuzda (DOMAIN_ATTRIBUTES) yok, sahne burada kurulur (KASIRGA /
# Yer yarılması düzeni): rastgele domain rotasyonu ve diğer olayların snapshot'ları değişmez. Prompt = AÇILIŞ + ORTA +
# FİNAL + STİL EKİ, metinler Bahadır'ın talimatından birebir (zaman etiketleri ve aradaki boşluklar metnin içinde).
# Coğrafya B1-B6 (menü; 🎲 Rastgele'de son 2 elenir, menüden seçilen tekrar önlemeye takılmaz), orta M1/M2 (son 1),
# final F1-F3 (son 1). Araç ve kişi sayısı ekseni yok. Kayıt M*+F* (combo + Eksenler). Yeni GPT kuralı yok.
# 27 Kas 2026 (2), v2: stil ekinde TEK değişiklik, su gerçek su gibi (köpüklü koyu taşkın suyu, toz/duman değil).
# v1 stil eki, zorunlu liste, sürüm ve kontrol satırı BARAJ_PASIF içinde (silinmez). Geri kalan her şey v1 ile aynı.
BARAJ_SURUM = "v2"
BARAJ_MODE_LABEL = "Baraj · kod hikâye (v2)"                     # ✋ Onay
BARAJ_VERSION_LINE = "Sürüm: baraj v2 (v1 + gerçek su: köpüklü koyu taşkın suyu, toz/duman değil)"
BARAJ_DOMAIN = "dam_disasters"                                   # Combo Key'in ilk parçası (Notion eksen sorgusu bununla)
BARAJ_EVENT = "Dam wall bursts above a town"                     # iç anahtar (olay denetimi kökleri: wall, burs, town)
BARAJ_CATEGORY_LABEL = "💧 Baraj"                                 # Telegram kategori düğmesi
BARAJ_EVENT_LABEL = "💧 Baraj yıkılır"                            # Telegram olay düğmesi
BARAJ_NOTION_CATEGORY = "Baraj"                                  # Notion: Eksenler "kategori" + Paylaşımlar
BARAJ_NOTION_EVENT = "Baraj yıkılır"                             # Notion üretim kaydı "Olay"
BARAJ_MOD = "baraj"                                              # config bayrağı, structure anahtarı, Notion axes.mod
BARAJ_GEO_KEY = "baraj_geo"                                      # config: menüden seçilen B (yoksa 🎲 Rastgele)
BARAJ_MAX_WORDS = 230
BARAJ_MAX_CHARS = 1400
BARAJ_GEO_BLOCK = 2
BARAJ_MID_BLOCK = 1
BARAJ_FINAL_BLOCK = 1
BARAJ_SPOT = "rooftop terrace of a house in the town"            # combo + Eksenler spot
BARAJ_GEOS = {
    "B1": {"name": "İsviçre", "place": "a small mountain town in the Swiss Alps"},
    "B2": {"name": "Norveç", "place": "a small town in a Norwegian valley"},
    "B3": {"name": "Japonya", "place": "a small mountain town in Japan"},
    "B4": {"name": "Kolombiya", "place": "a small Andean town in Colombia"},
    "B5": {"name": "Avusturya", "place": "a small mountain town in Austria"},
    "B6": {"name": "Şili", "place": "a small valley town in Chile"},
}
BARAJ_GEO_BUTTONS = {"B1": "🇨🇭 İsviçre", "B2": "🇳🇴 Norveç", "B3": "🇯🇵 Japonya", "B4": "🇨🇴 Kolombiya",
                     "B5": "🇦🇹 Avusturya", "B6": "🇨🇱 Şili"}
BARAJ_OPENING = ("0-4s: Behind {place}, a towering concrete dam fills the upper half of the frame; jets of water burst "
                 "from long cracks across its wall while people run down the street below. ")
BARAJ_MIDS = {
    "M1": "4-9s: A huge section of the dam wall breaks away and a wall of water bursts out and rushes down toward the "
          "houses. ",
    "M2": "4-9s: Giant concrete blocks tumble from the dam as its center gives way and a wall of water bursts out "
          "toward the houses. ",
}
BARAJ_FINALS = {
    "F1": "9-15s: The water slams into the first houses and sweeps the parked cars down the street.",
    "F2": "9-15s: The water hits the street and sweeps a bus along, tipping it onto its side.",
    "F3": "9-15s: The water tears a house from its foundation and carries it down the street.",
}
BARAJ_STYLE = (" Handheld footage shot by a person standing on the rooftop terrace of a house in the town, high vantage "
               "looking toward the dam; slight hand shake, the camera stays fixed on the terrace, never descending, the "
               "dam always visible in the upper half of the frame, a corner of the terrace railing in the foreground; "
               "one continuous shot, no zoom, no cuts. Real dam-break footage: churning dark floodwater with white foam "
               "and spray, flowing like real water, never dust or smoke, broken concrete, never glossy or CGI; no "
               "explosions, no fire. Bystanders wear civilian clothes. No readable signs, text or flags. Everything "
               "moves in real time, people run at full speed.")
BARAJ_NAMES = {"M1": "baraj duvarının büyük bir parçası kopar, su duvarı evlere iner",
               "M2": "beton bloklar düşer, baraj ortadan çöker, su duvarı evlere fırlar",
               "F1": "su ilk evlere çarpar, park halindeki arabaları sürükler",
               "F2": "su caddeye vurur, otobüsü sürükleyip yan yatırır",
               "F3": "su bir evi temelinden koparıp caddeden aşağı taşır"}
BARAJ_CAMERA_LINE = ("Kamera: kasabadaki bir evin çatı terası, yüksekten baraja bakar, sabit, hiç inmez, baraj hep "
                     "kadrajın üst yarısında, teras korkuluğunun köşesi ön planda")
BARAJ_CHECK = ("⚠️ Kontrol: baraj ilk kareden kadrajın üst yarısında mı, sokakta koşan insanlar var mı, kamera terasta "
               "sabit mi, su gerçek su gibi akıyor mu (köpük, sıçrama), toz ya da duman gibi kabarmıyor mu?")
BARAJ_WEATHER = "gündüz, doğal ışık (stil ekinde ışık satırı yok)"
BARAJ_CONFIRM_DESC = ("Kasabanın arkasında dev bir beton baraj ilk kareden kadrajın üst yarısını kaplar, duvarındaki "
                      "uzun çatlaklardan su fışkırır, aşağıdaki sokakta insanlar koşar. Ortada barajın büyük bir parçası "
                      "kopar ya da beton bloklar düşüp baraj ortadan çöker, su duvarı evlere doğru iner. Finalde su ilk "
                      "evlere çarpıp arabaları sürükler, ya da bir otobüsü yan yatırır, ya da bir evi temelinden koparıp "
                      "götürür. Kamera kasabadaki bir evin çatı terasında sabit. Patlama yok, ateş yok.")
# Kie öncesi son kontrol (büyük/küçük harf fark etmez). Yasak kelimeler stil eki HARİÇ her yerde aranır (stil ekinde
# "no explosions, no fire" olumsuzlama olarak geçer).
BARAJ_REQUIRED = ("towering concrete dam", "upper half of the frame", "people run down the street below",
                  "rooftop terrace of a house in the town", "the camera stays fixed on the terrace", "never descending",
                  "corner of the terrace railing", "churning dark floodwater with white foam and spray",
                  "flowing like real water", "never dust or smoke", "no zoom, no cuts")
BARAJ_FORBIDDEN = ("explosion", "explode", "fire", "flames", "slowly", "calm")
# Pasif sürümler (27 Kas v1, 7a64403): üretimde kullanılmaz, kayıt ve test için.
BARAJ_PASIF = {
    "SURUM_V1": "v1",
    "MODE_LABEL_V1": "Baraj · kod hikâye (v1)",
    "VERSION_LINE_V1": "Sürüm: baraj v1 (kod hikâye: çatı terası, baraj üst yarıda + coğrafya menüsü)",
    "STYLE_V1": (" Handheld footage shot by a person standing on the rooftop terrace of a house in the town, high "
                 "vantage looking toward the dam; slight hand shake, the camera stays fixed on the terrace, never "
                 "descending, the dam always visible in the upper half of the frame, a corner of the terrace railing "
                 "in the foreground; one continuous shot, no zoom, no cuts. Real dam-break footage: muddy brown "
                 "water, broken concrete, never glossy or CGI; no explosions, no fire. Bystanders wear civilian "
                 "clothes. No readable signs, text or flags. Everything moves in real time, people run at full "
                 "speed."),
    "REQUIRED_V1": ("towering concrete dam", "upper half of the frame", "people run down the street below",
                    "rooftop terrace of a house in the town", "the camera stays fixed on the terrace",
                    "never descending", "corner of the terrace railing", "muddy brown water", "no zoom, no cuts"),
    "CHECK_V1": ("⚠️ Kontrol: baraj ilk kareden kadrajın üst yarısında mı, sokakta koşan insanlar var mı, kamera "
                 "terasta sabit mi, su çamurlu kahverengi ve gerçekçi mi?"),
}
_BARAJ_TAG = re.compile(r"M\d+\+F\d+")
_BARAJ_GEO_MEMORY: list[str] = []


def baraj_is_active(event: str | None) -> bool:
    return event == BARAJ_EVENT


def baraj_tail() -> str:
    """Stil eki (Kie'ye ayrı gider; baştaki boşluk join_story_and_style'dan gelir)."""
    return BARAJ_STYLE[1:]


def baraj_opening(geo: str) -> str:
    if geo not in BARAJ_GEOS:
        raise es.StructureError(f"{BARAJ_MODE_LABEL}: {geo} bu kategoride yok (coğrafya B1-B6)")
    return BARAJ_OPENING.format(place=BARAJ_GEOS[geo]["place"])


def baraj_mid(mid: str) -> str:
    if mid not in BARAJ_MIDS:
        raise es.StructureError(f"{BARAJ_MODE_LABEL}: {mid} bu kategoride yok (orta {'/'.join(BARAJ_MIDS)})")
    return BARAJ_MIDS[mid]


def baraj_final(final: str) -> str:
    if final not in BARAJ_FINALS:
        raise es.StructureError(f"{BARAJ_MODE_LABEL}: {final} bu kategoride yok (final {'/'.join(BARAJ_FINALS)})")
    return BARAJ_FINALS[final]


def _baraj_sentence(piece: str) -> str:
    """Zaman etiketsiz cümle ("4-9s: ... " → "...")."""
    return piece.split(": ", 1)[1].strip()


def baraj_story(geo: str, mid: str, final: str) -> str:
    """AÇILIŞ + ORTA + FİNAL, talimat metinleri birebir (etiketler ve boşluklar metinde)."""
    return baraj_opening(geo) + baraj_mid(mid) + baraj_final(final)


def baraj_prompt(geo: str, mid: str, final: str) -> str:
    """Prompt = AÇILIŞ + ORTA + FİNAL + STİL EKİ (düz birleştirme; join_story_and_style ile aynı sonuç)."""
    return baraj_story(geo, mid, final) + BARAJ_STYLE


def baraj_tags(tags: list[str]) -> list[str]:
    """Yalnız baraj çiftleri (M*+F*)."""
    return [t for t in tags or [] if _BARAJ_TAG.fullmatch(t)]


def baraj_axes_history(records: list | None, key: str) -> list[str] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu kategorinin `key` değerleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == BARAJ_EVENT and axes.get("mod") == BARAJ_MOD
                and axes.get(key)):
            out.append(axes[key])
    return out


def baraj_lines(tb: dict) -> str:
    """✋ Onay satırları: mod, sürüm, coğrafya, orta, final, kamera, kelime/karakter, eksenler, kontrol sorusu.
    Araç / kişi ekseni yok: boş satır basılmaz."""
    text = tb["prompt"]
    g = BARAJ_GEOS[tb["geo"]]
    lines = [
        f"Mod: {BARAJ_MODE_LABEL}",
        BARAJ_VERSION_LINE,
        f"Coğrafya: {tb['geo']} {g['name']} «{g['place']}» ({tb['geo_source']})",
        f"Orta (4-9s): {tb['mid']} «{_baraj_sentence(baraj_mid(tb['mid']))}»",
        f"Final (9-15s): {tb['final']} «{_baraj_sentence(baraj_final(tb['final']))}»",
        BARAJ_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {BARAJ_MAX_WORDS}) · karakter: {len(text)} (en fazla {BARAJ_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(BARAJ_CHECK)
    return "\n".join(lines)


def baraj_axes_json(tb: dict, tag: str, excluded: dict | None = None) -> str:
    import core.axes_history as ah
    axes = {"spot": BARAJ_SPOT, "view": None, "light": None, "vehicle": None, "people": None, "beats": tag,
            "mod": BARAJ_MOD, "surum": BARAJ_SURUM, "kategori": BARAJ_NOTION_CATEGORY, "olay": BARAJ_NOTION_EVENT,
            "cografya": tb["geo"], "cografya_kaynak": tb["geo_source"], "orta": tb["mid"], "final": tb["final"]}
    return ah.axes_json(BARAJ_EVENT, axes, excluded)


def baraj_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                      records: list | None = None, rng=None, history_source: str = "bellek",
                      geo: str | None = None, surum: str | None = None, camera: str | None = None) -> dict:
    """💧 Baraj sahnesi: GPT yok, normal hat yok. records = Notion "Eksenler" ham kayıtları (None = okunamadı /
    yükleyici yok: süreç hafızası). geo = menüden seçilen B (tekrar önlemeye takılmaz; None = 🎲 Rastgele, son 2 B
    elenir). Orta ve final son 1. structure["baraj"] Kie öncesi son denetimin (submit_issues) kaynağıdır."""
    if baraj_surum(surum) == "v5":   # 9 Ara 2026 (Aşama 5d): v5 aktif
        import core.baraj_v5 as b5
        return b5.build_scene(domain, event, records, rng, history_source, geo, camera)   # 2 Oca 2027 (4): kamera menüsü
    if baraj_surum(surum) == "v4":   # 2 Ara 2026: v4 (config)
        return baraj_v4_build_scene(domain, event, history, records, rng, history_source, geo)
    if baraj_surum(surum) == "v3":   # 1 Ara 2026: v3 (config)
        return baraj_v3_build_scene(domain, event, history, records, rng, history_source, geo)
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    label = BARAJ_MODE_LABEL
    if domain not in (None, BARAJ_DOMAIN) or not baraj_is_active(event):
        raise es.StructureError(f"{label} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in BARAJ_GEOS:
        raise es.StructureError(f"{label}: {geo} bu kategoride yok (coğrafya B1-B6)")
    r = rng or random
    geo_used = baraj_axes_history(records, "cografya")
    tags = baraj_tags(baraj_axes_history(records, "beats") if records is not None
                      else es.beat_history(BARAJ_EVENT, history or []))
    seen_geo = [x for x in (_BARAJ_GEO_MEMORY if geo_used is None else geo_used) if x in BARAJ_GEOS]
    geo_source = "menü" if geo is not None else "rastgele"
    if geo is None:
        geo = _block_pick(list(BARAJ_GEOS), seen_geo, BARAJ_GEO_BLOCK, r)
        excluded = {"cografya": [x for x in BARAJ_GEOS if x in seen_geo[-BARAJ_GEO_BLOCK:]]}
    else:
        excluded = {"cografya": []}
    mid = _block_pick(list(BARAJ_MIDS), [t.split("+")[0] for t in tags], BARAJ_MID_BLOCK, r)
    final = _block_pick(list(BARAJ_FINALS), [t.split("+")[1] for t in tags], BARAJ_FINAL_BLOCK, r)
    tag = es.beat_tag(mid, final)
    es.remember_beats(BARAJ_EVENT, tag)   # seçim anı hafızası (TEST/iptal da sayılır)
    _BARAJ_GEO_MEMORY.append(geo)         # menü seçimi de sonraki 🎲 Rastgele için sayılır
    del _BARAJ_GEO_MEMORY[:-12]
    story = baraj_story(geo, mid, final)
    tail = baraj_tail()
    prompt = baraj_prompt(geo, mid, final)
    g = BARAJ_GEOS[geo]
    opening = _baraj_sentence(baraj_opening(geo))
    mid_text, final_text = _baraj_sentence(baraj_mid(mid)), _baraj_sentence(baraj_final(final))
    plain = " ".join([opening, mid_text, final_text])
    geo_repeat = f"coğrafya menüden ({geo})" if geo_source == "menü" else f"coğrafya son {BARAJ_GEO_BLOCK} elendi"
    repeat = f"{geo_repeat} · orta son {BARAJ_MID_BLOCK} · final son {BARAJ_FINAL_BLOCK}"
    base_trace = {"pipeline": "creative", "structured": True, "domain": BARAJ_DOMAIN, "event": BARAJ_EVENT,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": g["place"],
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera="sabit (the camera stays fixed on the terrace, never descending); rooftop terrace of a house in the "
               "town, high vantage looking toward the dam",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot="Rooftop terrace of a house in the town (kasabadaki bir evin çatı terası, baraj kadrajın üst yarısında)",
        weather=BARAJ_WEATHER,
        axes={"sürüm": BARAJ_SURUM, "coğrafya": f"{geo} {g['name']} ({geo_source})", "orta": mid, "final": final,
              "kamera modu": "elde, terasta sabit"},
        repeat=repeat)
    trace = {**trace, "mode": BARAJ_MOD, "surum": BARAJ_SURUM, "cografya": geo, "axes_source": history_source,
             "no_vehicle_axis": True, "no_people_axis": True}   # 🔍 Ayrıntı'da boş "Araç" / "kişi aralığı" basılmaz
    tb = {"event": BARAJ_EVENT, "surum": BARAJ_SURUM, "geo": geo, "geo_source": geo_source, "mid": mid,
          "final": final, "story": story, "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = baraj_lines(tb)
    axes_json = baraj_axes_json(tb, tag, excluded)
    structure = {BARAJ_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": None, "kadraj": "teras",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = baraj_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{label} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{BARAJ_DOMAIN}|none|{BARAJ_EVENT.lower()}|{BARAJ_SPOT}##{tag}|{SKELETON_CAMERA}"
    return {"domain": BARAJ_DOMAIN, "event": BARAJ_EVENT, "ship": None, "spot": BARAJ_SPOT, "story": story,
            "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo, "trace": trace,
            "structure": structure, "axes_json": axes_json, "notion_event": BARAJ_NOTION_EVENT}


def baraj_text_issues(text: str, geo: str) -> list[str]:
    """Kie öncesi son kontrol: BARAJ_REQUIRED var, yalnız seçilen B'nin yer metni var; BARAJ_FORBIDDEN (explosion,
    explode, fire, flames, slowly, calm) stil eki HARİÇ metinde yok (büyük/küçük harf fark etmez). İhlal = gönderilmez."""
    out = []
    text = text or ""
    low = text.lower()
    for need in BARAJ_REQUIRED:
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [k for k, v in BARAJ_GEOS.items() if v["place"] in text]
    if places != [geo]:
        out.append(f"yer metni seçilen coğrafya değil ({geo}: {places})")
    body = low.replace(BARAJ_STYLE.lower(), " ")
    for bad in BARAJ_FORBIDDEN:
        if bad in body:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    return out


def baraj_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin kalıpla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure[BARAJ_MOD]
    if tb.get("surum") == "v5":   # 9 Ara 2026 (Aşama 5d)
        import core.baraj_v5 as b5
        return b5.issues(tb, info)
    if tb.get("surum") == "v4":   # 2 Ara 2026
        return baraj_v4_issues(tb, info)
    if tb.get("surum") == "v3":   # 1 Ara 2026
        return baraj_v3_issues(tb, info)
    if tb.get("geo") not in BARAJ_GEOS:
        return [f"coğrafya B1-B6 değil ({tb.get('geo')})"]
    if tb.get("mid") not in BARAJ_MIDS:
        return [f"orta aktif seçenek değil ({tb.get('mid')})"]
    if tb.get("final") not in BARAJ_FINALS:
        return [f"final aktif seçenek değil ({tb.get('final')})"]
    key = (tb["geo"], tb["mid"], tb["final"])
    out = []
    if info.get("style_suffix") != baraj_tail():
        out.append("stil eki Baraj kalıbı değil")
    if info.get("story") != baraj_story(*key):
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != baraj_prompt(*key):
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    out += baraj_text_issues(text, tb["geo"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > BARAJ_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {BARAJ_MAX_WORDS})")
    if len(text) > BARAJ_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {BARAJ_MAX_CHARS})")
    return out


# ══ ORTAK ÇEŞİTLİLİK ALTYAPISI (1 Ara 2026, Bahadır: "büyük çeşitlilik talimatı") ══════════════════════════════════════
# Hit kopyası ana kuralı: hit'in prompt metni (tehdit cümlesi, kamera kilidi cümlesi, stil eki) olduğu gibi kalır;
# değişen yalnızca eksenler: coğrafya, kamera noktası, sahne düzeni, ışık, final. Kamera bakış türü hit ile aynı
# (yüksek, sabit), nokta/açı değişir.
# İSKELET ANAHTARI = (kamera noktası, sahne düzeni, final türü): aynı anahtar o modun son DIV_SKELETON_BLOCK üretiminde
# tekrar etmez; coğrafya son DIV_GEO_BLOCK, ışık son DIV_LIGHT_BLOCK içinde tekrar etmez. Geçmiş Notion "Eksenler"
# kayıtlarından (iptaller dahil, mevcut tekrar önleme kaydı) okunur; okunamazsa süreç hafızası.
# Coğrafya satırı her zaman 3 parçalı (yerel ev tipi + kimlik işareti + yerel araçlar), kısa ve "wide ... road" içerir;
# koridor kelimeleri (dar sokak, kanal, tünel) yasak.
DIV_SKELETON_BLOCK = 5
DIV_GEO_BLOCK = 3
DIV_LIGHT_BLOCK = 1
DIV_CORRIDOR_WORDS = ("narrow street", "narrow lane", "narrow alley", "alley", "alleyway", "canal", "tunnel")
DIV_WIDE_ROAD_RX = re.compile(r"\bwide (?:[a-z-]+ )?road\b")
# Değişen modların havuz metninde taranan riskli ifadeler (rapor için; hit'in birebir metnine dokunulmaz)
DIV_RISKY_PHRASES = ("follows", "always in frame", "eye level", "slides")
DIV_FLYING_FURNITURE_RX = re.compile(r"\b(?:flying|hurls?|flings?|scatters?|lifts?|tosses?|throws?)\b[^.;]{0,60}?"
                                     r"\b(?:furniture|tables?|chairs?|sofas?|umbrellas?|bins?|crates?|boxes)\b",
                                     re.IGNORECASE)


def div_skeleton_key(camera: str, layout: str, final: str) -> str:
    return f"{camera}|{layout}|{final}"


def div_geo_issues(text: str) -> list[str]:
    """Coğrafya satırı kuralı: "wide ... road" var, koridor kelimesi yok."""
    out = []
    low = text.lower()
    if not DIV_WIDE_ROAD_RX.search(low):
        out.append(f"coğrafyada 'wide ... road' yok: {text}")
    for w in DIV_CORRIDOR_WORDS:
        if re.search(rf"\b{re.escape(w)}\b", low):
            out.append(f"coğrafyada koridor kelimesi: {w}")
    return out


def div_risky_scan(texts: dict) -> list[str]:
    """{etiket: metin} içinde riskli ifadeler (rapor)."""
    out = []
    for label, text in texts.items():
        low = text.lower()
        for p in DIV_RISKY_PHRASES:
            if p in low:
                out.append(f"{label}: '{p}'")
        for m in DIV_FLYING_FURNITURE_RX.finditer(text):
            out.append(f"{label}: uçan eşya '{m.group(0)}'")
    return out


def div_history(records: list | None, event: str, mod: str, surum: str) -> list[dict] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu modun bu sürümünün eksenleri; okunamadıysa None."""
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
        if (isinstance(axes, dict) and data.get("event") == event and axes.get("mod") == mod
                and axes.get("surum") == surum and axes.get("iskelet")):
            out.append({"iskelet": axes.get("iskelet"), "cografya": axes.get("cografya"), "isik": axes.get("isik"),
                        "orta": axes.get("orta"), "shared": bool(rec.get("shared")),
                        "kalici": bool(rec.get("kalici"))})
    return out


# ── Aşama 4 (9 Ara 2026): paylaşılmış üretimin iskelet + coğrafya birleşimi o modda bir daha seçilmez ──────────────
def div_live(hist: list[dict]) -> list[dict]:
    """Tekrar önleme (son N) için geçmiş: yalnız son sayfadaki kayıtlar ("kalici" eski paylaşımlar hariç)."""
    return [h for h in hist if not h.get("kalici")]


def shared_pairs(hist: list[dict]) -> set[tuple]:
    """Paylaşılmış kayıtların (iskelet, coğrafya) çiftleri."""
    return {(h.get("iskelet"), h.get("cografya")) for h in hist if h.get("shared") and h.get("iskelet")}


def avoid_shared(sk: str, g: str, skeletons: list[str], geos: list[str], banned: set[tuple], seen_sk: list[str],
                 seen_geo: list[str], sk_block: int, geo_block: int, rng=None, geo_fixed: bool = False) -> tuple:
    """(sk, g) paylaşılmışsa: önce aynı coğrafyada başka iskelet, yoksa (menü seçimi değilse) başka coğrafya. Hiç
    aday yoksa seçim aynen kalır (log). Paylaşım yoksa rastgele akış tüketilmez."""
    if (sk, g) not in banned:
        return sk, g
    pool = [s for s in skeletons if (s, g) not in banned]
    if pool:
        return _block_pick(pool, seen_sk, sk_block, rng), g
    if not geo_fixed:
        geos2 = [x for x in geos if any((s, x) not in banned for s in skeletons)]
        if geos2:
            g2 = _block_pick(geos2, seen_geo, geo_block, rng)
            pool = [s for s in skeletons if (s, g2) not in banned]
            return _block_pick(pool, seen_sk, sk_block, rng), g2
    import logging
    logging.getLogger("HitPrompts").warning(f"⚠️ Paylaşılmış iskelet+coğrafya elenemedi (aday yok): {sk} / {g}")
    return sk, g


def div_choose(skeletons: list[str], geos: list[str], lights: list[str], hist: list[dict], rng=None,
               geo: str | None = None, extra_seen: dict | None = None) -> tuple[str, str, str]:
    """(iskelet, coğrafya, ışık): iskelet son DIV_SKELETON_BLOCK, coğrafya son DIV_GEO_BLOCK, ışık son DIV_LIGHT_BLOCK
    elenir (aday kalmazsa derinlik 1, sonra 0). geo verilirse (menü) o kullanılır. extra_seen: geçmişin başına eklenen
    tohum kayıtları ({"iskelet": [...], ...}; örn. eski sürümün son üretimi)."""
    seen = {k: list((extra_seen or {}).get(k, [])) + [h.get(k) for h in div_live(hist) if h.get(k)]
            for k in ("iskelet", "cografya", "isik")}
    sk = _block_pick(skeletons, seen["iskelet"], DIV_SKELETON_BLOCK, rng)
    g = geo if geo is not None else _block_pick(geos, seen["cografya"], DIV_GEO_BLOCK, rng)
    li = _block_pick(lights, seen["isik"], DIV_LIGHT_BLOCK, rng)
    sk, g = avoid_shared(sk, g, skeletons, geos, shared_pairs(hist), seen["iskelet"], seen["cografya"],
                         DIV_SKELETON_BLOCK, DIV_GEO_BLOCK, rng, geo_fixed=geo is not None)   # Aşama 4
    return sk, g, li


def div_remember(memory: list, entry: dict) -> None:
    memory.append(entry)
    del memory[:-20]


def _div_axes(js, tag: str, fields: dict):
    import json
    try:
        data = json.loads(js)
    except (TypeError, ValueError):
        return js
    if isinstance(data.get("axes"), dict):
        data["axes"]["beats"] = tag
        data["axes"].update(fields)
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


# ── 🌊 Dev dalga ⭐ Hit kalıbı · 24 Eylül v2 (1 Ara 2026, Bahadır): çeşitlilik ─────────────────────────────────────────
# Hit metni (A1/A2 tehdit cümlesi, insan cümlesi, çekirdek aksiyon, stil eki) aynen; eksenler: coğrafya D1-D6 (3 parçalı,
# "wide seafront road"), kamera noktası K1-K3 (stil ekindeki "filmed from ..." yuvası; K1 hit'in noktası), düzen S1-S3
# (S1/S3 hit'in A1 açılışı, S2 hit'in A2 açılışı; {shops} yuvası düzene göre), ışık L1-L4 (stil ekindeki "overcast light
# under a grey sky" yuvası; L1 hit'in ışığı), final F1-F3 ("Right below the {kamera}" hit kalıbı). Kamera her zaman
# sabit (hit'in False seçeneği "the camera stays fixed"). v1 (D1-D6 eski coğrafya, A/F LRU, takip kamera) DALGA_24EYLUL
# olarak aynen duruyor: config "dalga24_surum": "v1" ile seçilir (testler ve kilit zinciri), üretimde DALGA24_SURUM.
DALGA24_SURUM = "v2"
DALGA24_SURUM_KEY = "dalga24_surum"
DALGA24_V2 = {
    "geos": {
        "D1": {"name": "Portekiz",
               "place": "a Portuguese seaside town of whitewashed houses with terracotta roofs, small fishing boats and "
                        "hatchback cars, wide seafront road"},
        "D2": {"name": "Karayipler",
               "place": "a Caribbean seafront town of colorful wooden houses with tin roofs, palm trees and pickup "
                        "trucks, wide seafront road"},
        "D3": {"name": "Avustralya",
               "place": "an Australian beach suburb of brick houses with red tile roofs, Norfolk pines and SUVs, wide "
                        "seafront road"},
        "D4": {"name": "Meksika",
               "place": "a Mexican Pacific town of pink and yellow concrete houses, palm trees, old Beetles and pickups, "
                        "wide seafront road"},
        "D5": {"name": "Yunanistan",
               "place": "a Greek island seafront of white cube houses with blue shutters, scooters and small cars, wide "
                        "seafront road"},
        "D6": {"name": "ABD Körfez",
               "place": "a US Gulf Coast town of raised wooden houses on stilts, power lines and pickup trucks, wide "
                        "seafront road"},
        # 10 Ara 2026 (Bahadır): simge yapı zorunlu; D1-D6 pasif (DALGA24_V2_GEOS_PASIF)
        "D7": {"name": "Lizbon", "landmark": "25 de Abril Bridge", "region": "Avrupa",
               "place": "the Lisbon riverfront of tiled houses and trams, the 25 de Abril Bridge behind, wide seafront "
                        "road"},
        "D8": {"name": "San Juan", "landmark": "El Morro fortress", "region": "LatAm",
               "place": "Old San Juan of colorful colonial houses, El Morro fortress behind, wide seafront road"},
        "D9": {"name": "Honolulu", "landmark": "Diamond Head crater", "region": "ABD",
               "place": "Waikiki in Honolulu of hotels and palm trees, Diamond Head crater behind, wide seafront road"},
        "D10": {"name": "New York", "landmark": "Statue of Liberty", "region": "ABD",
                "place": "the Lower Manhattan waterfront of brick buildings, the Statue of Liberty behind, wide "
                         "seafront road"},
        "D11": {"name": "San Francisco", "landmark": "Golden Gate Bridge", "region": "ABD",
                "place": "the San Francisco bayfront of painted houses, the Golden Gate Bridge behind, wide seafront "
                         "road"},
        "D12": {"name": "Rio de Janeiro", "landmark": "Christ the Redeemer statue", "region": "LatAm",
                "place": "Copacabana in Rio of white high-rises, the Christ the Redeemer statue behind, wide seafront "
                         "road"},
    },
    # Kamera noktası: stil ekindeki "filmed from {spot}, the {noun} railing visible in the foreground" yuvası
    "cameras": {
        "K1": {"desc": "hit noktası (sahil binasının yüksek balkonu)", "noun": "balcony",
               "spot": "a high balcony of a seafront building looking along the street, the balcony railing visible in "
                       "the foreground"},
        "K2": {"desc": "karşı köşedeki çatı terası, aynı yükseklik, sahil yoluna çapraz", "noun": "terrace",
               "spot": "a rooftop terrace on the opposite corner, same height, looking diagonally along the seafront "
                       "road, the terrace railing visible in the foreground"},
        "K3": {"desc": "denize inen caddede yüksek çatı, dümdüz suya", "noun": "rooftop",
               "spot": "a high rooftop on a street running down to the sea, looking straight down the street toward "
                       "the water, the rooftop railing visible in the foreground"},
        # 10 Ara: daha yüksek ve geride, bütün sahil ve simge yapı kadrajda
        "K4": {"desc": "daha yüksek ve geride çatı, bütün sahil ve simge yapı", "noun": "rooftop",
               "spot": "a higher rooftop further back over the whole seafront and the {landmark}, the rooftop railing "
                       "visible in the foreground"},
    },
    # Düzen: hit'in iki açılışı (A1 binaların arkasından, A2 caddenin başından); {shops} yuvası düzene göre
    "layouts": {
        "S1": {"desc": "sahil yolu", "opening": "A1", "shops": "the seafront shops and houses"},
        "S2": {"desc": "denize inen uzun cadde", "opening": "A2", "shops": "rows of shops and houses"},
        "S3": {"desc": "liman meydanı", "opening": "A1", "shops": "the harbor-front buildings lining the harbor square"},
    },
    # Kamera × düzen uyumu: K2 sahil yoluna/meydana çapraz bakar, K3 yalnız denize inen caddede
    "camera_layouts": {"K1": ("S1", "S2", "S3"), "K2": ("S1", "S3"), "K3": ("S2",), "K4": ("S1", "S3")},
    "lights": {
        "L1": {"text": "Overcast light.", "tail": "overcast light under a grey sky"},   # hit'in ışığı
        "L2": {"text": "Midday sun.", "tail": "midday sun"},
        "L3": {"text": "Late afternoon golden light.", "tail": "late afternoon golden light"},
        "L4": {"text": "Rain squall.", "tail": "light in a passing rain squall"},
    },
    "finals": {
        "F1": "Right below the {noun}, the wave smashes the front wall of a seafront house and pours inside.",
        "F2": "Right below the {noun}, the ground floors of a row of shops are swallowed and a roof caves in.",
        "F3": "Right below the {noun}, a fishing boat is carried into the street and slams into the parked cars.",
    },
}
# v1'in finalleri (F1-F4, araç/dükkân/kafe terası/ikinci dalga) ve coğrafyası (Japonya, Endonezya dahil) bu sürümde
# pasif: DALGA_24EYLUL'da aynen duruyor, v2 hiçbirini kullanmaz.
DALGA24_V2_PASIF = {"FINALS_V1": dict(DALGA_24EYLUL["finals"]), "GEOS_V1": dict(DALGA_24EYLUL["geos"])}
DALGA24_V2_GEOS_PASIF = {"D1": "aday listesinde Portekiz sahil kasabası simgesi yok (Lizbon D7 eklendi)",
                         "D2": "simge yapı yok (genel Karayip kasabası; San Juan D8 eklendi)",
                         "D3": "aday listesinde Avustralya yok", "D4": "simge yapı yok (Meksika Pasifik kasabası)",
                         "D5": "simge yapı yok (Yunan adası)", "D6": "simge yapı yok (Körfez kasabası)"}
_DZ2 = DALGA24_V2
_DZ2_MEMORY: list = []
_DZ2_HIT_TAIL_SPOT = ("a high balcony of a seafront building looking along the street, the balcony railing visible in "
                      "the foreground")
_DZ2_HIT_TAIL_LIGHT = "overcast light under a grey sky"


def dalga24_surum(value: str | None = None) -> str:
    return value if value in ("v1", "v2") else DALGA24_SURUM


# 16 Ara (4b): uzak geniş kamera K4 pasif (metni duruyor)
DALGA24_V2_CAMERAS_PASIF = {"K4": "16 Ara (4b): daha yüksek ve geride çatı, bütün sahil (insanlar ve simge küçük)"}


def dalga24_v2_skeletons() -> list[str]:
    return [div_skeleton_key(k, s, f) for k, ss in _DZ2["camera_layouts"].items() if k not in DALGA24_V2_CAMERAS_PASIF
            for s in ss for f in _DZ2["finals"]]


def dalga24_v2_geos() -> list[str]:
    """Aktif coğrafyalar (10 Ara: simge yapısı olanlar)."""
    return [g for g in _DZ2["geos"] if g not in DALGA24_V2_GEOS_PASIF]


def dalga24_v2_camera(camera: str, geo: str | None = None) -> str:
    return _DZ2["cameras"][camera]["spot"].format(landmark=(_DZ2["geos"][geo].get("landmark") if geo else "") or "")


def dalga24_v2_tail(camera: str, light: str, geo: str | None = None) -> str:
    """Hit stil eki (v1, sabit kamera) birebir; yalnız kamera noktası ve ışık yuvası değişir. 10 Ara: geo verilirse
    sona simge yapı satırı (kısa hal)."""
    import core.kamera_simge as ks
    base = dalga24_tail(False)
    assert base.count(_DZ2_HIT_TAIL_SPOT) == 1 and base.count(_DZ2_HIT_TAIL_LIGHT) == 1
    t = (base.replace(_DZ2_HIT_TAIL_SPOT, dalga24_v2_camera(camera, geo))
             .replace(_DZ2_HIT_TAIL_LIGHT, _DZ2["lights"][light]["tail"]))
    lm = _DZ2["geos"][geo].get("landmark") if geo else None
    return f"{t} {dalga24_v2_landmark_line(geo)}" if lm else t


def dalga24_v2_landmark_line(geo: str) -> str:
    """Simge satırı; 17 Ara: coğrafyaya özel birebir satır ("landmark_line", Rio istisnası)."""
    import core.kamera_simge as ks
    g = _DZ2["geos"][geo]
    return g.get("landmark_line") or ks.landmark_line(g["landmark"], short=True, mod_key="dalga24")


# 16 Ara 2026 (Aşama 2a, açılış fiili kapısı "hata"): v2'de A1 "rises behind" ilk saniyeden aksiyon kalıbına döndü
# (dev dalga Hat 1'in onaylı 2b kalıbı, yer tutucular aynen). v1 (config) eski A1'i aynen kullanır.
# 31 Ara (Bahadır): dalga ilk karede yakın ve büyük (A1), yarım blok ötede (A2); insanlar zaten koşuyor. Kısalsın diye
# S1'de "the row of" yazılmaz. Göz hizası G6/G7'de "directly across from the camera" yok (EYE_MODES["dalga24"] "fixes").
DALGA24_V2_OPENINGS = {
    "A1": ("In the very first frame a colossal tidal wave is already crashing over the roofs of {shops} directly across "
           "from the camera, big in frame, in {place}, and pouring into the street."),
    "A2": ("In the very first frame a colossal tidal wave is already rushing down the street toward the camera, half a "
           "block away, in {place}, between {shops} on both sides."),
}


def dalga24_v2_opening(geo: str, layout: str, camera: str) -> str:
    import core.kamera_simge as ks
    lay = _DZ2["layouts"][layout]
    text = DALGA24_V2_OPENINGS[lay["opening"]].format(place=_DZ2["geos"][geo]["place"], shops=lay["shops"])
    return ks.eye_fix_story("dalga24", text) if _dz2_eye(camera) else text


def dalga24_v2_final(camera: str, final: str) -> str:
    return _DZ2["finals"][final].format(noun=_DZ2["cameras"][camera]["noun"])


# 17 Ara 2026 toplu düzeltme (madde 1a, dolu sahne): insan cümlesi rakamla, en az 6 kişi (dev dalga Hat 1'in Aşama 3
# cümlesiyle aynı). v1 (config) eski cümleyi aynen kullanır.
DALGA24_V2_PEOPLE = "Five people watch from rooftops while six others already sprint along the street below."   # 31 Ara
# Sığma (madde 6): rakamlı insan cümlesi +3 kelime; 10 birleşim 231-234 oldu. Yalnız finaller kısaldı (açılış, insan,
# simge aynen); eski metinler DALGA24_V2_FINALS_ESKI_17ARA.
DALGA24_V2_FINALS_ESKI_17ARA = dict(_DZ2["finals"])
_DZ2["finals"] = {
    "F1": "Right below the {noun}, the wave smashes a seafront house's front wall and pours inside.",
    "F2": "Right below the {noun}, a row of shops is swallowed and a roof caves in.",
    "F3": "Right below the {noun}, a fishing boat slams into the parked cars.",
}
assert set(_DZ2["finals"]) == set(DALGA24_V2_FINALS_ESKI_17ARA)


def dalga24_v2_story(geo: str, camera: str, layout: str, final: str) -> str:
    return " ".join([dalga24_v2_opening(geo, layout, camera), DALGA24_V2_PEOPLE, _DZ["core"], dalga24_v2_final(camera, final)])


def dalga24_v2_prompt(geo: str, camera: str, layout: str, final: str, light: str) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(dalga24_v2_story(geo, camera, layout, final), dalga24_v2_tail(camera, light, geo))


def dalga24_v2_fits(geo: str, camera: str, layout: str, final: str, light: str) -> bool:
    p = dalga24_v2_prompt(geo, camera, layout, final, light)
    return len(p.split()) <= DALGA24_MAX_WORDS and len(p) <= DALGA24_MAX_CHARS


def dalga24_v2_combos(fit_only: bool = True):
    for sk in dalga24_v2_skeletons():
        k, s, f = sk.split("|")
        for g in dalga24_v2_geos():
            for li in _DZ2["lights"]:
                if fit_only and not dalga24_v2_fits(g, k, s, f, li):
                    continue
                yield (g, k, s, f, li), dalga24_v2_prompt(g, k, s, f, li)


def dalga24_v2_ks_view() -> dict:
    """core/kamera_simge.views() görünümü."""
    import core.kamera_simge as ks
    return {
        "key": "dalga24", "region_of": lambda g: _DZ2["geos"][g]["region"],
        "cameras": {k: (lambda g, k=k: dalga24_v2_camera(k, g)) for k in _DZ2["cameras"]
                    if k not in DALGA24_V2_CAMERAS_PASIF},
        "geos": {g: {"landmark": _DZ2["geos"][g]["landmark"], "setting": _DZ2["geos"][g]["place"],
                     "region": _DZ2["geos"][g]["region"],
                     **({"line": _DZ2["geos"][g]["landmark_line"]} if _DZ2["geos"][g].get("landmark_line") else {})}
                 for g in dalga24_v2_geos()},
        "pasif_geos": dict(DALGA24_V2_GEOS_PASIF),
        "beats": [DALGA24_V2_PEOPLE, _DZ["core"], *_DZ2["finals"].values()],   # 17 Ara toplu
        "mod_ek": lambda g: dalga24_v2_landmark_line(g),
        "prompts": lambda: list(dalga24_v2_combos()),
    }


# ── 17 Ara 2026 sabah (Bahadır, madde 3): GÖZ HİZASI KAMERALAR (core.kamera_simge.EYE_MODES["dalga24"]: G6 yamaç
# yolundaki araba, G7 tepe kafesi; suyun ulaşmadığı yüksek zeminde). K1 ile kurulur, stil ekinin kamera cümlesi göz
# hizası cümlesiyle değişir; finaldeki "Right below the {noun}," kameranın binasına bağlı olduğu için "Down on the
# seafront," olur. Düzen: üç düzen de (tepe sahil yoluna, liman meydanına ve denize inen caddeye bakar). Kamera menüsü
# bu modda yok: göz hizası kameralar 🎲 ile gelir (iskelet G6|S1|F1 gibi).
DALGA24_EYE_FINAL = "Down on the seafront,"


def _dalga24_eye_setup() -> None:
    import core.kamera_simge as ks
    for k in ks.eye_cams("dalga24"):
        _DZ2["cameras"][k] = {"desc": ks.EYE_ROLES[k].strip("()"), "noun": None, "eye": True,
                              "spot": ks.eye_text("dalga24", k)}
        _DZ2["camera_layouts"][k] = ("S1", "S2", "S3")


_dalga24_eye_setup()
_dalga24_v2_camera_k = dalga24_v2_camera
_dalga24_v2_tail_k = dalga24_v2_tail
_dalga24_v2_final_k = dalga24_v2_final


def _dz2_eye(camera: str) -> bool:
    return bool(_DZ2["cameras"].get(camera, {}).get("eye"))


def dalga24_v2_camera(camera: str, geo: str | None = None) -> str:   # noqa: F811 (göz hizası tam cümle)
    import core.kamera_simge as ks
    return ks.eye_sentence("dalga24", camera) if _dz2_eye(camera) else _dalga24_v2_camera_k(camera, geo)


def dalga24_v2_tail(camera: str, light: str, geo: str | None = None) -> str:   # noqa: F811
    import core.kamera_simge as ks
    if _dz2_eye(camera):
        return ks.eye_apply("dalga24", _dalga24_v2_tail_k("K1", light, geo), camera)
    return _dalga24_v2_tail_k(camera, light, geo)


def dalga24_v2_final(camera: str, final: str) -> str:   # noqa: F811
    if _dz2_eye(camera):
        text = _DZ2["finals"][final]
        assert text.startswith("Right below the {noun},"), final
        return DALGA24_EYE_FINAL + text[len("Right below the {noun},"):]
    return _dalga24_v2_final_k(camera, final)


def dalga24_v2_lines(dz: dict) -> str:
    text = dz["prompt"]
    cam, lay = _DZ2["cameras"][dz["camera"]], _DZ2["layouts"][dz["layout"]]
    return "\n".join([
        f"Mod: {DALGA24_MODE_LABEL} (v2, çeşitlilik)",
        f"Coğrafya: {dz['geo']} {_DZ2['geos'][dz['geo']]['name']} · simge yapı: "
        f"{_DZ2['geos'][dz['geo']].get('landmark')} (arka planda, dokunulmaz)",
        f"Kamera noktası: {dz['camera']} ({cam['desc']}), sabit «{dalga24_v2_camera(dz['camera'], dz['geo'])}» · önceki "
        "üretimin kamerası tekrar etmez",
        f"Düzen: {dz['layout']} ({lay['desc']}, hit açılışı {lay['opening']})",
        f"Işık: {dz['light']} ({_DZ2['lights'][dz['light']]['text']})",
        f"Final: {dz['final']} «{dalga24_v2_final(dz['camera'], dz['final'])}»",
        f"İskelet: {dz['iskelet']} (son {DIV_SKELETON_BLOCK} üretimde tekrar etmez)",
        f"Kelime: {len(text.split())} (en fazla {DALGA24_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {DALGA24_MAX_CHARS})",
        "Zaman etiketi: yok (24 Eyl hit prompt'unda da yoktu)",
    ])


def dalga24_v2_apply(scene: dict, history: list[str] | None = None, rng=None, records: list | None = None) -> dict:
    """Normal hattın kurduğu dev dalga sahnesinden v2 prompt'unu kurar (eksen seçimi div_choose)."""
    event = scene["event"]
    st = scene.get("structure") or {}
    spec = st.get("spec")
    if not dalga24_is_active(event) or not spec:
        raise es.StructureError(f"{DALGA24_MODE_LABEL} kurulamadı: {event}")
    hist = div_history(records, event, "dalga24", "v2")
    source = "notion" if hist is not None else "bellek"
    if hist is None:
        hist = list(_DZ2_MEMORY)
    # 10 Ara: kamera önceki üretimle aynı olamaz; (kamera, coğrafya) paylaşılmışı kalıcı elenir; sığmayan seçilmez
    import core.kamera_simge as ks
    cam_hist = [{"kamera": h["iskelet"].split("|")[0], "cografya": h.get("cografya"), "shared": h.get("shared")}
                for h in hist if h.get("iskelet")]
    live_cams = [{"kamera": h["iskelet"].split("|")[0]} for h in div_live(hist) if h.get("iskelet")]
    cam_banned = ks.shared_cam_geo(cam_hist)
    sks = ks.skeleton_camera_filter(dalga24_v2_skeletons(), live_cams, None, set(), mod_key="dalga24")
    sk, geo, light = div_choose(sks, dalga24_v2_geos(), list(_DZ2["lights"]), hist, rng)
    if (sk.split("|")[0], geo) in cam_banned or not dalga24_v2_fits(geo, *sk.split("|"), light):
        ok = [(x, g) for x in sks for g in dalga24_v2_geos()
              if (x.split("|")[0], g) not in cam_banned and dalga24_v2_fits(g, *x.split("|"), light)]
        if ok:
            import random as _rnd
            r = rng or _rnd
            # 17 Ara: coğrafya azaldı (4), bu yol sıklaştı; tekrar önleme kademeli korunur (iskelet son 5, coğrafya
            # son 3; aday kalmazsa sığ derinlik). Eski davranış: bloksuz rastgele.
            sk_seen = [h["iskelet"] for h in hist if h.get("iskelet")]
            geo_seen = [h.get("cografya") for h in hist if h.get("iskelet")]
            for d_sk, d_geo in ((DIV_SKELETON_BLOCK, DIV_GEO_BLOCK), (DIV_SKELETON_BLOCK, 1), (DIV_SKELETON_BLOCK, 0),
                                (1, 0), (0, 0)):
                bs = set(sk_seen[-d_sk:]) if d_sk else set()
                bg = set(geo_seen[-d_geo:]) if d_geo else set()
                left = [(x, g) for x, g in ok if x not in bs and g not in bg]
                if left:
                    sk, geo = r.choice(sorted(left))
                    break
    camera, layout, final = sk.split("|")
    ks.remember_onay("dalga24", camera)   # 16 Ara (4a): re-roll bu kamerayı eler
    old_tag, new_tag = es.beat_tag(spec["beat_2"], spec["beat_3"]), es.beat_tag(layout, final)
    with es._BEAT_LOCK:
        mem = es._BEAT_MEMORY.get(event, [])
        if mem and mem[-1] == old_tag:
            mem[-1] = new_tag
    div_remember(_DZ2_MEMORY, {"iskelet": sk, "cografya": geo, "isik": light})
    story = dalga24_v2_story(geo, camera, layout, final)
    tail = dalga24_v2_tail(camera, light, geo)
    prompt = dalga24_v2_prompt(geo, camera, layout, final, light)
    dz = {"event": event, "surum": "v2", "geo": geo, "camera": camera, "layout": layout, "final": final,
          "light": light, "iskelet": sk, "follow": False, "story": story, "suffix": tail, "prompt": prompt,
          "history_source": source}
    dz["lines"] = dalga24_v2_lines(dz)
    dz["lines"] = div_append_compare(dz["lines"], records, event, "dalga24", sk)   # 2 Ara (madde 5)
    problems = dalga24_issues({**st, "dalga24": dz}, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{DALGA24_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = scene.get("combo_key", "")
    if f"#{old_tag}|" in combo:
        combo = combo.replace(f"#{old_tag}|", f"#{new_tag}|")
    name = _DZ2["geos"][geo]["name"]
    opening = dalga24_v2_opening(geo, layout, camera)
    final_text = dalga24_v2_final(camera, final)
    cap_info = {**(st.get("caption_info") or {}), "opening": opening, "beat_2": _DZ["core"][:-1],
                "beat_3": final_text[:-1]}
    fields = {"mod": "dalga24", "surum": "v2", "cografya": geo, "kamera": camera, "duzen": layout, "final": final,
              "isik": light, "iskelet": sk, "simge": _DZ2["geos"][geo].get("landmark")}
    structure = {**st, "dalga24": dz, "caption_info": cap_info,
                 "environment": f"Coğrafya: {geo} {name} · kamera = {camera} {_DZ2['cameras'][camera]['desc']} (sabit)",
                 "story_source": f"Hikâye: kod (birebir) · {DALGA24_MODE_LABEL} v2"}
    if st.get("axes_json"):
        structure["axes_json"] = _div_axes(st["axes_json"], new_tag, fields)
    trace, axes_line = mode_display(
        scene, structure, mode=DALGA24_MODE_LABEL + " (v2)",
        camera=(f"göz hizası, sabit (never pans, turns or follows); {_DZ2['cameras'][camera]['desc']}"
                if _dz2_eye(camera) else f"sabit (the camera stays fixed); {_DZ2['cameras'][camera]['desc']}"),
        opening=opening, mid=("çekirdek", _DZ["core"]), final=(final, final_text), plain=story,
        labels=("Açılış", "Çekirdek aksiyon", "Final"), spot=dalga24_v2_camera(camera, geo),
        weather=_DZ2["lights"][light]["text"],
        axes={"coğrafya": f"{geo} {name}", "kamera noktası": camera, "düzen": layout, "ışık": light, "final": final,
              "kamera modu": "göz hizası, sabit" if _dz2_eye(camera) else "sabit"},
        repeat=f"iskelet son {DIV_SKELETON_BLOCK} · coğrafya son {DIV_GEO_BLOCK} · ışık son {DIV_LIGHT_BLOCK} "
               f"(geçmiş: {source})")
    trace = {**trace, "mode": "dalga24", "beats_tag": new_tag, "cografya": geo, "view": None, "view_source": None,
             "count_range": ["-", "-"], "vehicle": None}
    structure["axes_line"] = axes_line
    out = {**scene, "story": story, "plain_story": story, "style_suffix": tail, "prompt": prompt,
           "combo_key": combo, "structure": structure, "trace": trace}
    if scene.get("axes_json"):
        out["axes_json"] = _div_axes(scene["axes_json"], new_tag, fields)
    return out


def dalga24_v2_issues(dz: dict, info: dict) -> list[str]:
    for part, key in (("geos", "geo"), ("cameras", "camera"), ("layouts", "layout"), ("finals", "final"),
                      ("lights", "light")):
        if dz.get(key) not in _DZ2[part]:
            return [f"{key} geçersiz ({dz.get(key)})"]
    if dz["layout"] not in _DZ2["camera_layouts"][dz["camera"]]:
        return [f"kamera {dz['camera']} düzen {dz['layout']} ile uyumsuz"]
    if dz["geo"] not in dalga24_v2_geos():
        return [f"coğrafya pasif ({dz['geo']})"]
    key = (dz["geo"], dz["camera"], dz["layout"], dz["final"])
    import core.kamera_simge as ks
    out = ks.camera_issues(dalga24_v2_camera(dz["camera"], dz["geo"]))
    if info.get("style_suffix") != dalga24_v2_tail(dz["camera"], dz["light"], dz["geo"]):
        out.append("stil eki v2 kalıbı değil")
    if info.get("story") != dalga24_v2_story(*key):
        out.append("hikâye v2 kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != dalga24_v2_prompt(*key, dz["light"]):
        out.append("prompt v2 kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "")
    if _dz2_eye(dz["camera"]):   # 17 Ara sabah: göz hizası (sabitlik ortak cümlede)
        out += ks.eye_issues(text, dz["camera"], "dalga24")
    elif "the camera stays fixed" not in text:
        out.append("kamera sabit değil")
    out += div_geo_issues(_DZ2["geos"][dz["geo"]]["place"])
    return out


# ── 🔥 ⭐ Hit kopyası (ateş hortumu) v4 (1 Ara 2026, Bahadır): çeşitlilik ─────────────────────────────────────────────
# v3 şablonu (6 Kas hit + kalabalık/kaçan arabalar) aynen: hortum cümlesi ve kamera kilidi cümlesi değişmez. Eksenler:
# coğrafya H2-H5 (3 parçalı, "wide road"; H1 British Columbia pasif: huni çıkmadı), kamera noktası K1 (hit'in çatı
# terası) / K2 (aynı yükseklikte yolun karşı tarafı, ayna), ışık L1-L4 (stil ekinin önüne tek cümle), final (9-15s):
# F_GARAJ (hit'in garaj finali) + F_EV + F_ARAC + F_AGAC. Düzen ekseni bu modda yok (hit'in tek düzeni: "S0").
# v3 config "hit_kopya_ates_surum": "v3" ile aynen çalışır (testler).
# 1 Ara (2), Bahadır: orta (4-9s) ekseni. Havuzda yalnız hit'in kendi orta cümlesi vardı (M_HIT, "shoved sideways";
# hit öğesi olduğu için pasife alınmadı). Güçlü orta 2'nin altında kaldığı için M_AGAC ve M_EV birebir eklendi.
# Orta son 1 tekrar etmez (iskelet anahtarı değişmedi: K|S0|F).
HIT_KOPYA_ATES_SURUM_AKTIF = "v4"
HIT_KOPYA_ATES_SURUM_KEY = "hit_kopya_ates_surum"
HIT_KOPYA_ATES_V4 = {
    "geos": {
        # H1 pasif (1 Ara: huni çıkmadı); ad kısaltıldı (menüde "Britanya Kolumbiyas" diye kesiliyordu)
        "H1": {"name": "Kanada BC", "place": "British Columbia, log houses among tall firs, pickup trucks, wide road",
               "active": False},
        "H2": {"name": "Avustralya", "active": True,
               "place": "the Australian bush, tin-roof houses on stilts among gum trees, utes, wide road"},
        "H3": {"name": "Portekiz", "active": True,
               "place": "central Portugal, granite houses with orange roofs among eucalyptus, small cars, wide road"},
        "H4": {"name": "Yunanistan", "active": True,
               "place": "Greece, white stone houses among olive groves, small cars and scooters, wide road"},
        "H5": {"name": "Şili", "active": True,
               "place": "southern Chile, wooden shingle houses among pines, pickup trucks, wide road"},
    },
    # Kamera noktası: stil ekindeki "filmed on a rooftop terrace above a wooded residential area" yuvası
    "cameras": {
        "K1": {"desc": "hit noktası (çatı terası)", "spot": "a rooftop terrace above a wooded residential area"},
        "K2": {"desc": "aynı yükseklikte yolun karşı tarafı (ayna)",
               "spot": "a rooftop terrace on the opposite side of the road at the same height, above a wooded "
                       "residential area"},
    },
    "lights": {"L1": "Overcast light.", "L2": "Midday sun.", "L3": "Late afternoon golden light.",
               "L4": "Hazy smoke-filled light."},
    # 9-15s finali: F_GARAJ hit'in kendi finali (birebir)
    "finals": {
        "F_GARAJ": "A wooden garage beside a house across the street bursts apart, burning boards spiraling up.",
        "F_EV": "The fire whirl hits a two-storey house, its roof bursts into flames and caves in.",
        "F_ARAC": "The fire whirl crosses the road, lifts a burning car and throws it against a house.",
        "F_AGAC": "A row of roadside trees ignite one after another as the fire whirl passes.",
    },
    # 4-9s orta: M_HIT hit'in kendi cümlesi (birebir, {vehicle} = pickup truck); "active": False = pasif
    "mids": {
        # 3 Ara 2026, Bahadır (son küçük düzeltme, madde 2): M_HIT bu modda PASİF (aktif orta M_AGAC + M_EV)
        "M_HIT": {"active": False, "hit": True,
                  "text": "The {vehicle} is shoved sideways as the huge base of the fire tornado sweeps past right "
                          "behind it."},
        "M_AGAC": {"active": True, "hit": False,
                   "text": "A huge burning tree crashes across the road right behind the fleeing pickup truck."},
        "M_EV": {"active": True, "hit": False,
                 "text": "The fire whirl brushes the house across the street and its whole roof bursts into flames."},
    },
    "layout": "S0",
}
HIT_KOPYA_ATES_V4_MID_BLOCK = 1
# 3 Ara 2026, Bahadır (son küçük düzeltme, madde 2): v4 açılışında ilk karede kalabalık. Eski cümle (v3 şablonunda
# aynen duruyor, v4'te pasif): HIT_KOPYA_ATES_V4_OPENING_PASIF
HIT_KOPYA_ATES_V4_OPENING_PASIF = "Neighbors flee down the street below as cars speed away past them."
HIT_KOPYA_ATES_V4_OPENING = "A crowd of neighbors flees down the street below as cars speed away past them."
HIT_KOPYA_ATES_V4_REQUIRED = tuple(HIT_KOPYA_ATES_V4_OPENING if x == HIT_KOPYA_ATES_V4_OPENING_PASIF else x
                                   for x in HIT_KOPYA_REQUIRED)
_HKA4 = HIT_KOPYA_ATES_V4
_HKA4_MEMORY: list = []
_HKA4_HIT_SPOT = "a rooftop terrace above a wooded residential area"
_HKA4_HIT_FINAL = "A wooden garage beside a house across the street bursts apart, burning boards spiraling up."


def hit_kopya_ates_surum(value: str | None = None) -> str:
    return value if value in ("v3", "v4") else HIT_KOPYA_ATES_SURUM_AKTIF


def hit_kopya_v4_geos(active_only: bool = True) -> list[str]:
    return [g for g, v in _HKA4["geos"].items() if v["active"] or not active_only]


def hit_kopya_v4_skeletons() -> list[str]:
    return [div_skeleton_key(k, _HKA4["layout"], f) for k in _HKA4["cameras"] for f in _HKA4["finals"]]


def hit_kopya_v4_mids(active_only: bool = True) -> list[str]:
    return [m for m, v in _HKA4["mids"].items() if v["active"] or not active_only]


def _hit_kopya_v4_parts(geo: str, camera: str, final: str, mid: str = "M_HIT") -> tuple[str, str]:
    story, tail = _hit_kopya_split()
    hit_mid = _HKA4["mids"]["M_HIT"]["text"]
    assert story.count(_HKA4_HIT_FINAL) == 1 and tail.count("filmed on " + _HKA4_HIT_SPOT + ",") == 1
    assert story.count(hit_mid) == 1 and story.count(HIT_KOPYA_ATES_V4_OPENING_PASIF) == 1
    story = (story.replace(_HKA4_HIT_FINAL, _HKA4["finals"][final]).replace(hit_mid, _HKA4["mids"][mid]["text"])
             .replace(HIT_KOPYA_ATES_V4_OPENING_PASIF, HIT_KOPYA_ATES_V4_OPENING)   # 3 Ara: kalabalık
             .format(place=_HKA4["geos"][geo]["place"], vehicle="pickup truck"))
    tail = tail.replace("filmed on " + _HKA4_HIT_SPOT + ",", "filmed on " + _HKA4["cameras"][camera]["spot"] + ",")
    return story, tail


def hit_kopya_v4_story(geo: str, camera: str, final: str, mid: str = "M_HIT") -> str:
    return _hit_kopya_v4_parts(geo, camera, final, mid)[0]


def hit_kopya_v4_tail(camera: str, light: str) -> str:
    """Hit stil eki birebir (kamera noktası yuvası hariç); önünde ışık cümlesi."""
    return _HKA4["lights"][light] + " " + _hit_kopya_v4_parts("H2", camera, "F_GARAJ")[1]


def hit_kopya_v4_prompt(geo: str, camera: str, final: str, light: str, mid: str = "M_HIT") -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(hit_kopya_v4_story(geo, camera, final, mid), hit_kopya_v4_tail(camera, light))


def hit_kopya_v4_combos(with_mid: bool = False):
    """with_mid=False: eski anahtar (g, k, f, li), orta M_HIT. with_mid=True: (g, k, f, li, m), bütün aktif ortalar."""
    for sk in hit_kopya_v4_skeletons():
        k, _, f = sk.split("|")
        for g in hit_kopya_v4_geos():
            for li in _HKA4["lights"]:
                if not with_mid:
                    yield (g, k, f, li), hit_kopya_v4_prompt(g, k, f, li)
                    continue
                for m in hit_kopya_v4_mids():
                    yield (g, k, f, li, m), hit_kopya_v4_prompt(g, k, f, li, m)


def hit_kopya_v4_lines(tb: dict) -> str:
    text = tb["prompt"]
    g = tb["geo"]
    lines = [
        f"Mod: {HIT_KOPYA_MODE_LABEL}",
        HIT_KOPYA_V4_VERSION_LINE,
        f"Coğrafya: {g} {_HKA4['geos'][g]['name']} «{_HKA4['geos'][g]['place']}» ({tb.get('geo_source', 'rastgele')})",
        f"Kamera noktası: {tb['camera']} ({_HKA4['cameras'][tb['camera']]['desc']}), sabit",
        f"Işık: {tb['light']} ({_HKA4['lights'][tb['light']]})",
        f"Orta (4-9s): {tb['mid']} «{_HKA4['mids'][tb['mid']]['text'].format(vehicle=tb['vehicle'])}»"
        + (" (hit)" if _HKA4["mids"][tb["mid"]]["hit"] else ""),
        f"Final: {tb['final']} «{_HKA4['finals'][tb['final']]}»",
        f"İskelet: {tb['iskelet']} (son {DIV_SKELETON_BLOCK} üretimde tekrar etmez; orta son "
        f"{HIT_KOPYA_ATES_V4_MID_BLOCK})",
        f"Araç: {tb['vehicle']}",
        HIT_KOPYA_SOURCE,
        f"Kelime: {len(text.split())} (en fazla {HIT_KOPYA_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {HIT_KOPYA_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(HIT_KOPYA_WARNING)
    return "\n".join(lines)


def hit_kopya_v4_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                             records: list | None = None, rng=None, history_source: str = "bellek",
                             geo: str | None = None) -> dict:
    import core.axes_history as ah
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, HIT_KOPYA_DOMAIN) or not hit_kopya_is_active(event):
        raise es.StructureError(f"{HIT_KOPYA_MODE_LABEL} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in hit_kopya_v4_geos():
        raise es.StructureError(f"{HIT_KOPYA_MODE_LABEL}: coğrafya bu modda yok ({geo})")
    r = rng or random
    hist = div_history(records, FIRE_TORNADO, HIT_KOPYA_MOD, "v4")
    if hist is None:
        hist = list(_HKA4_MEMORY)
    sk, g, light = div_choose(hit_kopya_v4_skeletons(), hit_kopya_v4_geos(), list(_HKA4["lights"]), hist, r, geo=geo)
    camera, layout, final = sk.split("|")
    mid = _block_pick(hit_kopya_v4_mids(), [h.get("orta") for h in hist if h.get("orta")],
                      HIT_KOPYA_ATES_V4_MID_BLOCK, r)   # 1 Ara (2): orta son 1
    geo_source = "menü" if geo is not None else "rastgele"
    vehicle = "pickup truck"
    div_remember(_HKA4_MEMORY, {"iskelet": sk, "cografya": g, "isik": light, "orta": mid})
    story = hit_kopya_v4_story(g, camera, final, mid)
    tail = hit_kopya_v4_tail(camera, light)
    prompt = hit_kopya_v4_prompt(g, camera, final, light, mid)
    a, b, c = es.SLICE_LABELS
    opening = story.split(f"{b}: ")[0][len(f"{a}: "):].strip()
    mid_text = story.split(f"{b}: ")[1].split(f" {c}: ")[0]
    final_text = story.split(f"{c}: ")[1]
    plain = " ".join([opening, mid_text, final_text])
    repeat = (f"iskelet son {DIV_SKELETON_BLOCK} · coğrafya son {DIV_GEO_BLOCK} (yalnız rastgele) · ışık son "
              f"{DIV_LIGHT_BLOCK} · orta son {HIT_KOPYA_ATES_V4_MID_BLOCK} (geçmiş: {history_source})")
    base_trace = {"pipeline": "creative", "structured": True, "domain": HIT_KOPYA_DOMAIN, "event": FIRE_TORNADO,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None,
                  "place": _HKA4["geos"][g]["place"], "count_range": None, "people_running": None, "outcome": "-",
                  "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=HIT_KOPYA_MODE_LABEL,
        camera=f"hit kamerası (the camera stays fixed); {_HKA4['cameras'][camera]['desc']}, high vantage",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=vehicle,
        spot=_HKA4["cameras"][camera]["spot"], weather=_HKA4["lights"][light],
        axes={"sürüm": "v4", "coğrafya": f"{g} {_HKA4['geos'][g]['name']} ({geo_source})", "kamera noktası": camera,
              "ışık": light, "orta": mid, "final": final, "araç": vehicle, "kamera modu": "elde, sabit (hit)"},
        repeat=repeat)
    trace = {**trace, "mode": HIT_KOPYA_MOD, "surum": "v4", "cografya": g, "axes_source": history_source}
    tb = {"event": FIRE_TORNADO, "surum": "v4", "geo": g, "geo_source": geo_source, "vehicle": vehicle,
          "camera": camera, "light": light, "mid": mid, "final": final, "iskelet": sk, "story": story, "suffix": tail,
          "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = hit_kopya_v4_lines(tb)
    tb["lines"] = div_append_compare(tb["lines"], records, FIRE_TORNADO, HIT_KOPYA_MOD, sk)   # 2 Ara (madde 5)
    axes = {"spot": _HKA4["cameras"][camera]["spot"], "view": None, "light": None, "vehicle": vehicle,
            "people": None, "beats": f"HK:{g}", "mod": HIT_KOPYA_MOD, "surum": "v4", "cografya": g,
            "cografya_kaynak": geo_source, "arac": vehicle, "kamera": camera, "duzen": layout, "final": final,
            "orta": mid, "isik": light, "iskelet": sk}
    axes_json = ah.axes_json(FIRE_TORNADO, axes, {"cografya": []})
    structure = {HIT_KOPYA_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {HIT_KOPYA_MODE_LABEL} v4", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": None, "kadraj": "çatı",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = hit_kopya_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{HIT_KOPYA_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{HIT_KOPYA_DOMAIN}|none|{FIRE_TORNADO.lower()}|{HIT_KOPYA_SPOT}##HK:{g}|{SKELETON_CAMERA}"
    return {"domain": HIT_KOPYA_DOMAIN, "event": FIRE_TORNADO, "ship": None, "spot": HIT_KOPYA_SPOT, "story": story,
            "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo, "trace": trace,
            "structure": structure, "axes_json": axes_json}


def hit_kopya_v4_issues(tb: dict, info: dict) -> list[str]:
    if tb.get("geo") not in hit_kopya_v4_geos():
        return [f"coğrafya H2-H5 değil ({tb.get('geo')})"]
    for part, key in (("cameras", "camera"), ("lights", "light"), ("finals", "final")):
        if tb.get(key) not in _HKA4[part]:
            return [f"{key} geçersiz ({tb.get(key)})"]
    mid = tb.get("mid", "M_HIT")   # 1 Ara (2) öncesi kayıtlarda orta yok = hit'in ortası
    if mid not in hit_kopya_v4_mids():
        return [f"orta aktif seçenek değil ({mid})"]
    out = []
    if info.get("style_suffix") != hit_kopya_v4_tail(tb["camera"], tb["light"]):
        out.append("stil eki v4 kalıbı değil")
    if info.get("story") != hit_kopya_v4_story(tb["geo"], tb["camera"], tb["final"], mid):
        out.append("hikâye v4 kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != hit_kopya_v4_prompt(tb["geo"], tb["camera"], tb["final"], tb["light"], mid):
        out.append("prompt v4 kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    for need in HIT_KOPYA_ATES_V4_REQUIRED:   # 3 Ara: açılış cümlesi kalabalık hâliyle
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    if f"residential area of {_HKA4['geos'][tb['geo']]['place']}," not in text:
        out.append("seçilen coğrafyanın yer metni yok")
    for bad in HIT_KOPYA_FORBIDDEN:
        if bad.lower() in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    if "the camera stays fixed" not in text:
        out.append("kamera sabit değil")
    out += div_geo_issues(_HKA4["geos"][tb["geo"]]["place"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HIT_KOPYA_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HIT_KOPYA_MAX_WORDS})")
    if len(text) > HIT_KOPYA_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HIT_KOPYA_MAX_CHARS})")
    return out


def hit_kopya_menu_geos() -> list[str]:
    """Telegram coğrafya menüsü: aktif sürümün aktif coğrafyaları (v4: H2-H5)."""
    return hit_kopya_v4_geos() if hit_kopya_ates_surum() == "v4" else hit_kopya_geos()


def hit_kopya_menu_label(geo: str) -> str:
    if hit_kopya_ates_surum() == "v4":
        return f"{geo} {_HKA4['geos'][geo]['name']}"
    return HIT_KOPYA_GEO_BUTTONS[geo]


def hit_kopya_menu_text(geo: str) -> str:
    if hit_kopya_ates_surum() == "v4":
        return f"{geo} {_HKA4['geos'][geo]['name']} «{_HKA4['geos'][geo]['place']}»"
    return hit_kopya_geo_text(geo)


HIT_KOPYA_V4_VERSION_LINE = ("Sürüm: ateş hortumu hit kopyası v4 (çeşitlilik: coğrafya, kamera noktası, ışık, orta, "
                             "final)")
HIT_KOPYA_V4_CONFIRM_DESC = ("6 Kas hitinin Kie prompt'u (v3: kalabalık ve kaçan arabalar) aynen; hortum cümlesi ve "
                             "kamera kilidi değişmez. Eksenler: coğrafya H2-H5 (H1 pasif), kamera noktası K1/K2 (yolun "
                             "karşı tarafı, aynı yükseklik), ışık L1-L4, orta (yola devrilen yanan ağaç / karşıdaki "
                             "evin çatısı; hit'in kamyoneti pasif), ilk karede sokakta kalabalık, final (garaj / iki katlı ev / yanan araba / "
                             "ağaç sırası). İskelet son 5 üretimde tekrar etmez. Sabit kamera. Kelime sayısı ✋ Onay "
                             "mesajında. Hikâye için GPT çağrılmaz.")


# ── 🌍 Yer yarılması v7 (1 Ara 2026, Bahadır): çeşitlilik, AKTİF sürüm (v6 pasif: config "yer_yarilmasi_surum": "v6") ─
# Açılış: "From the very first frame {düzen} in {şehir}, lined with {karakter}, is breaking apart, a long fissure
# tearing open from {yön}" + v6 açılışının devamı aynen (": a wide, jagged earthquake fissure cuts across the street from
# left to right ..."). Stil eki v6 (hit) aynen; yalnız kamera tarafı yuvası ("diagonally across the street, facing
# right|left, normal lens") ve önünde ışık cümlesi. Eksenler: kamera tarafı K1/K2 (aynı çapraz köşe çatı terası),
# düzen S1 kavşak / S2 uzun bulvar / S3 şehir meydanı ({yön} düzene bağlı), şehir C1-C6 (tramvay ortası yalnız C1/C6),
# ışık L1-L4, final F1 köşe binası {taraf} / F2 yaya üst geçidi (S3'te yok) / F3 saat kulesi / F4 apartman cephesi.
# Final son 2 tekrar etmez (iskelet son 5'e ek). Orta (O_BUS / O_TRAM) v6 metni aynen, LRU son 1.
# 1 Ara (2), Bahadır: açılış ön eki kısaldı: "{Düzen} in {şehir}, lined with {karakter}" + v6 devamı aynen (": a wide,
# jagged earthquake fissure ..."). {yön} ve "is breaking apart, a long fissure tearing open from" PASİF (veri duruyor,
# _YY7_OPENING_PASIF). Böylece 704 kombinasyonun hepsi sığar; F1 köşe binası ve F2 üst geçit yeniden seçilebilir.
YER_YARILMASI_V7_SURUM = "v7"
YER_YARILMASI_AKTIF_SURUM = "v9"   # 9 Ara 2026 (Aşama 5e): v9 (core/yy_v9.py); v8 config ile. 3 Ara 2026 (madde 4): v8; v7 config "yer_yarilmasi_surum": "v7" ile bayt bayt
YER_YARILMASI_V7_MODE_LABEL = "Yer yarılması · kod hikâye (v7: çeşitlilik)"
YER_YARILMASI_V7_VERSION_LINE = ("Sürüm: yer_yar v7 (hit kopyası v6 + çeşitlilik: kamera tarafı, düzen, şehir, ışık, "
                                 "final)")
YER_YARILMASI_V7 = {
    "cameras": {"K1": {"desc": "sağa bakan", "side": "facing right", "taraf": "right"},
                "K2": {"desc": "sola bakan", "side": "facing left", "taraf": "left"}},
    # {yön} 1 Ara (2)'den beri PASİF: açılışta kullanılmıyor (eski kalıp _YY7_OPENING_PASIF)
    "layouts": {"S1": {"desc": "kavşak", "text": "an intersection", "yon": "the far corner"},
                "S2": {"desc": "uzun bulvar", "text": "a long boulevard", "yon": "the far end"},
                "S3": {"desc": "şehir meydanı", "text": "a city square", "yon": "the far side"}},
    "cities": {"C1": {"name": "Lizbon", "city": "Lisbon", "character": "tiled facades and tram tracks", "tram": True},
               "C2": {"name": "Mexico City", "city": "Mexico City", "character": "colonial stone facades",
                      "tram": False},
               "C3": {"name": "Napoli", "city": "Naples", "character": "laundry-hung old apartment blocks",
                      "tram": False},
               "C4": {"name": "Cape Town", "city": "Cape Town", "character": "painted houses and palm trees",
                      "tram": False},
               "C5": {"name": "New York", "city": "New York", "character": "brick buildings and yellow taxis",
                      "tram": False},
               "C6": {"name": "Zürih", "city": "Zurich", "character": "stone buildings and tram tracks", "tram": True}},
    "lights": {"L1": "Midday sun.", "L2": "Sunset light.", "L3": "Rain-wet asphalt.", "L4": "Overcast light."},
    "finals": {"F1": "The corner building on the far {taraf} edge, big in frame, tilts and collapses into the fissure in "
                     "a roar of dust.",
               "F2": YER_YARILMASI_V6_FINALS["F_GECIT"],
               "F3": "The clock tower on the far side cracks and collapses into the fissure.",
               "F4": "The whole facade of an apartment block peels away into the fissure."},
    "final_layouts": {"F2": ("S1", "S2")},   # yaya üst geçidi meydanda yok
}
YER_YARILMASI_V7_GEO_BUTTONS = {"C1": "🇵🇹 Lizbon (tramvay)", "C2": "🇲🇽 Mexico City", "C3": "🇮🇹 Napoli",
                                "C4": "🇿🇦 Cape Town", "C5": "🇺🇸 New York", "C6": "🇨🇭 Zürih (tramvay)"}
YER_YARILMASI_V7_FINAL_BLOCK = 2
YER_YARILMASI_V7_CONFIRM_DESC = ("Hit kopyası v6'nın açılış devamı, kamerası ve stili aynen; ilk karede kavşak, "
                                 "bulvar ya da meydan parçalanır, uzun bir yarık açılır. Eksenler: kamera tarafı "
                                 "(sağa/sola bakan köşe çatı terası), düzen, şehir (C1-C6), ışık, final (köşe binası, "
                                 "yaya üst geçidi, saat kulesi, apartman cephesi). Ortada şehir otobüsü (Lizbon ve "
                                 "Zürih'te tramvay da olabilir) yarığa devrilir. Lav yok, ateş yok, patlama yok.")
# 1 Ara (2): kısa açılışta "very first frame" yok (açılış ön eki Bahadır'ın verdiği kalıp)
YER_YARILMASI_V7_REQUIRED = tuple(x for x in YER_YARILMASI_REQUIRED if x not in ("big in frame", "very first frame"))
YER_YARILMASI_V7_FINAL_REQUIRED = {"F1": "corner building on the far", "F2": "pedestrian overpass on the far edge",
                                   "F3": "clock tower on the far side", "F4": "facade of an apartment block"}
_YY7 = YER_YARILMASI_V7
_YY7_MEMORY: list = []
_YY7_V6_HEAD = "From the very first frame {place} is breaking apart"
_YY7_OPENING_PASIF = ("From the very first frame {duzen} in {sehir}, lined with {karakter}, is breaking apart, "
                      "a long fissure tearing open from {yon}")   # 1 Ara'daki ilk v7 açılışı (pasif)
_YY7_TAIL_SLOT = "diagonally across the street, normal lens;"


def yer_yarilmasi_surum(value: str | None = None) -> str:
    return value if value in ("v4", "v5", "v6", "v7", "v8", "v9") else YER_YARILMASI_AKTIF_SURUM


def yer_yarilmasi_v7_skeletons() -> list[str]:
    return [div_skeleton_key(k, s, f) for k in _YY7["cameras"] for s in _YY7["layouts"] for f in _YY7["finals"]
            if s in _YY7["final_layouts"].get(f, tuple(_YY7["layouts"]))]


def yer_yarilmasi_v7_mids(city: str) -> dict[str, str]:
    return {**YER_YARILMASI_V6_MIDS, **(YER_YARILMASI_V6_TRAM_MIDS if _YY7["cities"][city]["tram"] else {})}


def yer_yarilmasi_v7_opening(city: str, layout: str) -> str:
    base = _YY["opening"]
    assert base.startswith(_YY7_V6_HEAD)
    c, t = _YY7["cities"][city], _YY7["layouts"][layout]["text"]
    return f"{t[0].upper()}{t[1:]} in {c['city']}, lined with {c['character']}" + base[len(_YY7_V6_HEAD):]


def yer_yarilmasi_v7_final(camera: str, final: str) -> str:
    return _YY7["finals"][final].format(taraf=_YY7["cameras"][camera]["taraf"])


def yer_yarilmasi_v7_tail(camera: str, light: str) -> str:
    base = yer_yarilmasi_tail()
    assert base.count(_YY7_TAIL_SLOT) == 1
    return _YY7["lights"][light] + " " + base.replace(
        _YY7_TAIL_SLOT, f"diagonally across the street, {_YY7['cameras'][camera]['side']}, normal lens;")


def yer_yarilmasi_v7_story(city: str, camera: str, layout: str, mid: str, final: str) -> str:
    a, b, c = es.SLICE_LABELS
    mids = yer_yarilmasi_v7_mids(city)
    if mid not in mids:
        raise es.StructureError(f"{YER_YARILMASI_V7_MODE_LABEL}: {mid} {city} için yok")
    return (f"{a}: {yer_yarilmasi_v7_opening(city, layout)} {b}: {mids[mid]} "
            f"{c}: {yer_yarilmasi_v7_final(camera, final)}")


def yer_yarilmasi_v7_prompt(city: str, camera: str, layout: str, mid: str, final: str, light: str) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(yer_yarilmasi_v7_story(city, camera, layout, mid, final),
                                yer_yarilmasi_v7_tail(camera, light))


def yer_yarilmasi_v7_fits(city: str, camera: str, layout: str, mid: str, final: str, light: str) -> bool:
    """Sığma koruması: v7 açılışı + ışık + kamera tarafı hit metnine eklenince bazı kombinasyonlar 230 kelimeyi aşar
    (en uzun 240). Aşan kombinasyon seçilmez (hit metni ve açılış kalıbı kısaltılmaz)."""
    p = yer_yarilmasi_v7_prompt(city, camera, layout, mid, final, light)
    # 1 Ara (2): kısa açılışla 704 kombinasyonun hepsi sığar (en uzun 223); koruma güvenlik için duruyor
    return len(p.split()) <= YER_YARILMASI_MAX_WORDS and len(p) <= YER_YARILMASI_MAX_CHARS


def yer_yarilmasi_v7_fit_options(sk: str, city: str | None = None) -> list[tuple[str, str, str]]:
    """İskelet için sığan (şehir, ışık, orta) üçlüleri."""
    k, s, f = sk.split("|")
    return [(c, li, m) for c in ([city] if city else _YY7["cities"]) for m in yer_yarilmasi_v7_mids(c)
            for li in _YY7["lights"] if yer_yarilmasi_v7_fits(c, k, s, m, f, li)]


def yer_yarilmasi_v7_all_combos():
    """Sığma korumasından ÖNCE bütün kombinasyonlar (rapor)."""
    for sk in yer_yarilmasi_v7_skeletons():
        k, s, f = sk.split("|")
        for c in _YY7["cities"]:
            for m in yer_yarilmasi_v7_mids(c):
                for li in _YY7["lights"]:
                    yield (c, k, s, m, f, li), yer_yarilmasi_v7_prompt(c, k, s, m, f, li)


def yer_yarilmasi_v7_combos():
    """Seçilebilen kombinasyonlar (sığma korumasından sonra)."""
    for key, p in yer_yarilmasi_v7_all_combos():
        if len(p.split()) <= YER_YARILMASI_MAX_WORDS and len(p) <= YER_YARILMASI_MAX_CHARS:
            yield key, p


def yer_yarilmasi_v7_lines(tb: dict) -> str:
    text = tb["prompt"]
    c = _YY7["cities"][tb["geo"]]
    lines = [
        f"Mod: {YER_YARILMASI_V7_MODE_LABEL}",
        YER_YARILMASI_V7_VERSION_LINE,
        f"Şehir: {tb['geo']} {c['name']} «{c['city']}, lined with {c['character']}» ({tb['geo_source']})",
        f"Kamera tarafı: {tb['camera']} ({_YY7['cameras'][tb['camera']]['side']}), sabit",
        f"Düzen: {tb['layout']} ({_YY7['layouts'][tb['layout']]['desc']})",
        f"Işık: {tb['light']} ({_YY7['lights'][tb['light']]})",
        f"Orta (4-9s): {tb['mid']} «{yer_yarilmasi_v7_mids(tb['geo'])[tb['mid']]}»",
        f"Final (9-15s): {tb['final']} «{yer_yarilmasi_v7_final(tb['camera'], tb['final'])}»",
        f"İskelet: {tb['iskelet']} (son {DIV_SKELETON_BLOCK} üretimde tekrar etmez; final son "
        f"{YER_YARILMASI_V7_FINAL_BLOCK})",
        YER_YARILMASI_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {YER_YARILMASI_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {YER_YARILMASI_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(YER_YARILMASI_WARNING)
    return "\n".join(lines)


def yer_yarilmasi_v7_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                                 records: list | None = None, rng=None, history_source: str = "bellek",
                                 geo: str | None = None) -> dict:
    """🌍 Yer yarılması v7 sahnesi: GPT yok, normal hat yok. geo = menüden seçilen C (None = 🎲 Rastgele)."""
    import core.axes_history as ah
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    label = YER_YARILMASI_V7_MODE_LABEL
    if domain not in (None, YER_YARILMASI_DOMAIN) or not yer_yarilmasi_is_active(event):
        raise es.StructureError(f"{label} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in _YY7["cities"]:
        raise es.StructureError(f"{label}: {geo} bu kategoride yok (şehir C1-C6)")
    r = rng or random
    hist = div_history(records, YER_YARILMASI_EVENT, YER_YARILMASI_MOD, YER_YARILMASI_V7_SURUM)
    if hist is None:
        hist = list(_YY7_MEMORY)
    # final son 2: iskeletlerden son 2 finali taşıyanlar elenir (aday kalmazsa kural gevşer)
    past_finals = [h["iskelet"].split("|")[2] for h in hist if h.get("iskelet")]
    fitting = [s for s in yer_yarilmasi_v7_skeletons() if yer_yarilmasi_v7_fit_options(s, geo)]   # sığma koruması
    if not fitting:
        raise es.StructureError(f"{label}: {geo} için 230 kelimeye sığan kombinasyon yok")
    sks = fitting
    for depth in (YER_YARILMASI_V7_FINAL_BLOCK, 1):   # final son 2; sığan final azsa son 1
        left = [s for s in fitting if s.split("|")[2] not in past_finals[-depth:]]
        if left:
            sks = left
            break
    seen = {k: [h.get(k) for h in hist if h.get(k)] for k in ("iskelet", "cografya", "isik", "orta")}
    sk = _block_pick(sks, seen["iskelet"], DIV_SKELETON_BLOCK, r)
    camera, layout, final = sk.split("|")
    opts = yer_yarilmasi_v7_fit_options(sk, geo)
    city = geo if geo is not None else _block_pick(sorted({o[0] for o in opts}), seen["cografya"], DIV_GEO_BLOCK, r)
    light = _block_pick(sorted({o[1] for o in opts if o[0] == city}), seen["isik"], DIV_LIGHT_BLOCK, r)
    geo_source = "menü" if geo is not None else "rastgele"
    mids = sorted({o[2] for o in opts if o[0] == city and o[1] == light})
    mid = _yy_pick(mids, seen["orta"], YER_YARILMASI_MID_BLOCK, r)
    tag = es.beat_tag(mid, final)
    es.remember_beats(YER_YARILMASI_EVENT, tag)
    div_remember(_YY7_MEMORY, {"iskelet": sk, "cografya": city, "isik": light, "orta": mid})
    story = yer_yarilmasi_v7_story(city, camera, layout, mid, final)
    tail = yer_yarilmasi_v7_tail(camera, light)
    prompt = yer_yarilmasi_v7_prompt(city, camera, layout, mid, final, light)
    c = _YY7["cities"][city]
    opening = yer_yarilmasi_v7_opening(city, layout)
    mid_text, final_text = yer_yarilmasi_v7_mids(city)[mid], yer_yarilmasi_v7_final(camera, final)
    plain = " ".join([opening, mid_text, final_text])
    repeat = (f"iskelet son {DIV_SKELETON_BLOCK} · final son {YER_YARILMASI_V7_FINAL_BLOCK} · şehir son "
              f"{DIV_GEO_BLOCK} (yalnız rastgele) · ışık son {DIV_LIGHT_BLOCK} · orta son {YER_YARILMASI_MID_BLOCK} "
              f"(geçmiş: {history_source})")
    base_trace = {"pipeline": "creative", "structured": True, "domain": YER_YARILMASI_DOMAIN,
                  "event": YER_YARILMASI_EVENT, "ship": "None", "camera": SKELETON_CAMERA, "view": None,
                  "view_source": None, "place": f"{c['city']}, {c['character']}", "count_range": [5, 6],
                  "people_running": 5, "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera=f"hit kamerası (the camera stays fixed on the fissure); köşe çatı terası, {_YY7['cameras'][camera]['side']}",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot=f"Rooftop terrace of a corner building, {_YY7['cameras'][camera]['side']}",
        weather=_YY7["lights"][light],
        axes={"sürüm": YER_YARILMASI_V7_SURUM, "şehir": f"{city} {c['name']} ({geo_source})", "kamera tarafı": camera,
              "düzen": layout, "ışık": light, "orta": mid, "final": final, "kamera modu": "elde, sabit"},
        repeat=repeat)
    trace = {**trace, "mode": YER_YARILMASI_MOD, "surum": YER_YARILMASI_V7_SURUM, "cografya": city,
             "axes_source": history_source, "no_vehicle_axis": True}
    tb = {"event": YER_YARILMASI_EVENT, "surum": YER_YARILMASI_V7_SURUM, "geo": city, "geo_source": geo_source,
          "camera": camera, "layout": layout, "light": light, "mid": mid, "final": final, "iskelet": sk,
          "story": story, "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = yer_yarilmasi_v7_lines(tb)
    tb["lines"] = div_append_compare(tb["lines"], records, YER_YARILMASI_EVENT, YER_YARILMASI_MOD, sk)   # 2 Ara (5)
    axes = {"spot": YER_YARILMASI_SPOT, "view": None, "light": None, "vehicle": None, "people": 5, "beats": tag,
            "mod": YER_YARILMASI_MOD, "kategori": YER_YARILMASI_NOTION_CATEGORY, "cografya": city,
            "cografya_kaynak": geo_source, "surum": YER_YARILMASI_V7_SURUM, "kamera": camera, "duzen": layout,
            "final": final, "orta": mid, "isik": light, "iskelet": sk}
    axes_json = ah.axes_json(YER_YARILMASI_EVENT, axes, {"cografya": []})
    structure = {YER_YARILMASI_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": 5, "kadraj": "teras",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = yer_yarilmasi_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{label} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{YER_YARILMASI_DOMAIN}|none|{YER_YARILMASI_EVENT.lower()}|{YER_YARILMASI_SPOT}##{tag}|"
             f"{SKELETON_CAMERA}")
    return {"domain": YER_YARILMASI_DOMAIN, "event": YER_YARILMASI_EVENT, "ship": None, "spot": YER_YARILMASI_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def yer_yarilmasi_v7_issues(structure: dict, info: dict) -> list[str]:
    tb = structure[YER_YARILMASI_MOD]
    for part, key in (("cities", "geo"), ("cameras", "camera"), ("layouts", "layout"), ("lights", "light"),
                      ("finals", "final")):
        if tb.get(key) not in _YY7[part]:
            return [f"{key} geçersiz ({tb.get(key)})"]
    if tb.get("mid") not in yer_yarilmasi_v7_mids(tb["geo"]):
        return [f"orta aktif seçenek değil ({tb.get('mid')})"]
    if tb["layout"] not in _YY7["final_layouts"].get(tb["final"], tuple(_YY7["layouts"])):
        return [f"final {tb['final']} düzen {tb['layout']} ile uyumsuz"]
    key = (tb["geo"], tb["camera"], tb["layout"], tb["mid"], tb["final"])
    out = []
    if info.get("style_suffix") != yer_yarilmasi_v7_tail(tb["camera"], tb["light"]):
        out.append("stil eki v7 kalıbı değil")
    if info.get("story") != yer_yarilmasi_v7_story(*key):
        out.append("hikâye v7 kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != yer_yarilmasi_v7_prompt(*key, tb["light"]):
        out.append("prompt v7 kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    for need in YER_YARILMASI_V7_REQUIRED + (YER_YARILMASI_V6_MID_REQUIRED[tb["mid"]],
                                             YER_YARILMASI_V7_FINAL_REQUIRED[tb["final"]]):
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    for bad in YER_YARILMASI_V6_FORBIDDEN:
        if bad.lower() in low:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    if "the camera stays fixed" not in text:
        out.append("kamera sabit değil")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > YER_YARILMASI_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {YER_YARILMASI_MAX_WORDS})")
    if len(text) > YER_YARILMASI_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {YER_YARILMASI_MAX_CHARS})")
    return out


# Telegram menüsü: aktif sürüme göre (v7 ve v8: C1-C6, v6: Y1-Y6)
def yer_yarilmasi_menu_geos() -> list[str]:
    if yer_yarilmasi_surum() == "v9":   # 10 Ara: v9'un simgeli şehirleri
        import core.yy_v9 as y9
        return y9.menu_geos()
    return list(_YY7["cities"]) if yer_yarilmasi_surum() in ("v7", "v8") else list(YER_YARILMASI_V6_GEOS)


def yer_yarilmasi_menu_buttons() -> dict:
    if yer_yarilmasi_surum() == "v9":
        import core.yy_v9 as y9
        return y9.GEO_BUTTONS
    return (YER_YARILMASI_V7_GEO_BUTTONS if yer_yarilmasi_surum() in ("v7", "v8")
            else YER_YARILMASI_V6_GEO_BUTTONS)


def yer_yarilmasi_menu_texts() -> tuple[str, str, str]:
    """(mod etiketi, sürüm satırı, açıklama)."""
    if yer_yarilmasi_surum() == "v9":   # 9 Ara 2026 (Aşama 5e)
        import core.yy_v9 as y9
        return y9.MODE_LABEL, y9.VERSION_LINE, y9.CONFIRM_DESC
    if yer_yarilmasi_surum() == "v8":   # 3 Ara 2026
        return YER_YARILMASI_V8_MODE_LABEL, YER_YARILMASI_V8_VERSION_LINE, YER_YARILMASI_V8_CONFIRM_DESC
    if yer_yarilmasi_surum() == "v7":
        return YER_YARILMASI_V7_MODE_LABEL, YER_YARILMASI_V7_VERSION_LINE, YER_YARILMASI_V7_CONFIRM_DESC
    return YER_YARILMASI_V6_MODE_LABEL, YER_YARILMASI_V6_VERSION_LINE, YER_YARILMASI_V6_CONFIRM_DESC



# ── 🌍 Yer yarılması v8 (3 Ara 2026, Bahadır; madde 4) ───────────────────────────────────────────────────────────────
# v7 PASİF: config "yer_yarilmasi_surum": "v7" ile bayt bayt aynı (fixture kilidi). v8 = v7 + (metinler talimattan birebir):
#   a) açılışın son cümlesi "People sprint away from its edges." -> "From the first frame a crowd sprints away from its
#      edges toward the camera."
#   b) orta havuzuna O_SU (su borusu patlar, çamurlu su fışkırır) ve O_COKUS (yakın taraftaki yol kaldırımla bir kat
#      çöker); O_BUS her şehirde, O_TRAM yalnız tramvaylı şehirde (C1, C6) aynen
#   c) orta son 3 üretimde tekrar etmez; geçmişe tohum 18 Kas (O_BUS), 26 Kas (O_TRAM), 2 Ara 17:34 UTC (O_BUS, New
#      York, K2, S2, F2)
#   d) iskelet anahtarı (kamera tarafı, düzen, ORTA, final) son 5 üretimde tekrar etmez
# Final son 2, şehir son 3 (yalnız rastgele), ışık son 1, sığma koruması (230 kelime / 1400 karakter) v7 ile aynı.
YER_YARILMASI_V8_SURUM = "v8"
YER_YARILMASI_V8_MODE_LABEL = "Yer yarılması · kod hikâye (v8: kalabalık ilk karede, yeni ortalar)"
YER_YARILMASI_V8_VERSION_LINE = ("Sürüm: yer_yar v8 (v7 + kalabalık ilk kareden kameraya doğru, orta O_SU / O_COKUS, "
                                 "orta son 3, iskelet K|S|ORTA|F son 5)")
_YY8_PEOPLE_OLD = "People sprint away from its edges."
_YY8_PEOPLE_NEW = "From the first frame a crowd sprints away from its edges toward the camera."
YER_YARILMASI_V8_NEW_MIDS = {
    "O_SU": "A water main bursts from the torn asphalt and a fountain of muddy water shoots high along the fissure.",
    "O_COKUS": ("A whole section of the road on the near side drops a full storey into the fissure, taking the sidewalk "
                "and street trees with it."),
}
YER_YARILMASI_V8_MID_REQUIRED = {**YER_YARILMASI_V6_MID_REQUIRED, "O_SU": "water main bursts",
                                 "O_COKUS": "drops a full storey"}
YER_YARILMASI_V8_MID_BLOCK = 3
YER_YARILMASI_V8_MID_NAMES = {"O_BUS": "şehir otobüsü yarığa devrilir", "O_TRAM": "tramvay yarığa devrilir",
                              "O_SU": "su borusu patlar, çamurlu su fışkırır",
                              "O_COKUS": "yakın taraftaki yol kaldırımla bir kat çöker"}
# Geçmiş tohumu (eskiden yeniye): 18 Kas hit (v4, O3 = O_BUS), 26 Kas (v6, O_TRAM), 2 Ara 17:34 UTC (v7, New York)
YER_YARILMASI_V8_SEED = [{"orta": "O_BUS", "date": "2026-11-18"},
                         {"orta": "O_TRAM", "date": "2026-11-26"},
                         {"iskelet": "K2|S2|O_BUS|F2", "orta": "O_BUS", "cografya": "C5",
                          "date": "2026-12-02T17:34:00.000+00:00"}]
YER_YARILMASI_V8_CONFIRM_DESC = ("v7 kalıbı: ilk karede kavşak, bulvar ya da meydan parçalanır, uzun bir yarık açılır; "
                                 "ilk kareden bir kalabalık yarığın kenarlarından kameraya doğru koşar. Eksenler: kamera "
                                 "tarafı (sağa/sola bakan köşe çatı terası), düzen, şehir (C1-C6), ışık, orta (şehir "
                                 "otobüsü yarığa devrilir / Lizbon ve Zürih'te tramvay / su borusu patlar / yakın "
                                 "taraftaki yol bir kat çöker), final (köşe binası, yaya üst geçidi, saat kulesi, "
                                 "apartman cephesi). Orta son 3, iskelet son 5 üretimde tekrar etmez. Lav yok, ateş "
                                 "yok, patlama yok.")
_YY8_MEMORY: list = []


def yer_yarilmasi_v8_mids(city: str) -> dict[str, str]:
    return {**YER_YARILMASI_V6_MIDS, **(YER_YARILMASI_V6_TRAM_MIDS if _YY7["cities"][city]["tram"] else {}),
            **YER_YARILMASI_V8_NEW_MIDS}


def yer_yarilmasi_v8_all_mids() -> list[str]:
    return list({m: None for c in _YY7["cities"] for m in yer_yarilmasi_v8_mids(c)})


def yer_yarilmasi_v8_skeletons() -> list[str]:
    return [f"{k}|{s}|{m}|{f}" for k in _YY7["cameras"] for s in _YY7["layouts"] for m in yer_yarilmasi_v8_all_mids()
            for f in _YY7["finals"] if s in _YY7["final_layouts"].get(f, tuple(_YY7["layouts"]))]


def yer_yarilmasi_v8_opening(city: str, layout: str) -> str:
    base = yer_yarilmasi_v7_opening(city, layout)
    assert base.count(_YY8_PEOPLE_OLD) == 1
    return base.replace(_YY8_PEOPLE_OLD, _YY8_PEOPLE_NEW)


def yer_yarilmasi_v8_story(city: str, camera: str, layout: str, mid: str, final: str) -> str:
    a, b, c = es.SLICE_LABELS
    mids = yer_yarilmasi_v8_mids(city)
    if mid not in mids:
        raise es.StructureError(f"{YER_YARILMASI_V8_MODE_LABEL}: {mid} {city} için yok")
    return (f"{a}: {yer_yarilmasi_v8_opening(city, layout)} {b}: {mids[mid]} "
            f"{c}: {yer_yarilmasi_v7_final(camera, final)}")


def yer_yarilmasi_v8_prompt(city: str, camera: str, layout: str, mid: str, final: str, light: str) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(yer_yarilmasi_v8_story(city, camera, layout, mid, final),
                                yer_yarilmasi_v7_tail(camera, light))


def yer_yarilmasi_v8_fits(city: str, camera: str, layout: str, mid: str, final: str, light: str) -> bool:
    p = yer_yarilmasi_v8_prompt(city, camera, layout, mid, final, light)
    return len(p.split()) <= YER_YARILMASI_MAX_WORDS and len(p) <= YER_YARILMASI_MAX_CHARS


def yer_yarilmasi_v8_fit_options(sk: str, city: str | None = None) -> list[tuple[str, str]]:
    """İskelet (K|S|M|F) için sığan (şehir, ışık) ikilileri (şehirde orta yoksa o şehir yok)."""
    k, s, m, f = sk.split("|")
    return [(c, li) for c in ([city] if city else _YY7["cities"]) if m in yer_yarilmasi_v8_mids(c)
            for li in _YY7["lights"] if yer_yarilmasi_v8_fits(c, k, s, m, f, li)]


def yer_yarilmasi_v8_all_combos():
    """Sığma korumasından ÖNCE bütün kombinasyonlar (rapor)."""
    for sk in yer_yarilmasi_v8_skeletons():
        k, s, m, f = sk.split("|")
        for c in _YY7["cities"]:
            if m not in yer_yarilmasi_v8_mids(c):
                continue
            for li in _YY7["lights"]:
                yield (c, k, s, m, f, li), yer_yarilmasi_v8_prompt(c, k, s, m, f, li)


def yer_yarilmasi_v8_combos():
    """Seçilebilen kombinasyonlar (sığma korumasından sonra)."""
    for key, p in yer_yarilmasi_v8_all_combos():
        if len(p.split()) <= YER_YARILMASI_MAX_WORDS and len(p) <= YER_YARILMASI_MAX_CHARS:
            yield key, p


def yer_yarilmasi_v8_history(records: list | None) -> list[dict] | None:
    """Notion "Eksenler" v8 kayıtları (eskiden yeniye); okunamadıysa None. Tohum ayrıca başa eklenir."""
    return div_history(records, YER_YARILMASI_EVENT, YER_YARILMASI_MOD, YER_YARILMASI_V8_SURUM)


def yer_yarilmasi_v8_choose(hist: list[dict], geo: str | None, rng) -> tuple[str, str, str]:
    """(iskelet, şehir, ışık). hist: tohum + v8 geçmişi (eskiden yeniye)."""
    seen = {k: [h.get(k) for h in hist if h.get(k)] for k in ("iskelet", "cografya", "isik", "orta")}
    past_finals = [x.split("|")[3] for x in seen["iskelet"]]
    fitting = [s for s in yer_yarilmasi_v8_skeletons() if yer_yarilmasi_v8_fit_options(s, geo)]
    if not fitting:
        raise es.StructureError(f"{YER_YARILMASI_V8_MODE_LABEL}: {geo} için 230 kelimeye sığan kombinasyon yok")
    sks = fitting
    for depth in (YER_YARILMASI_V7_FINAL_BLOCK, 1):   # final son 2 (v7 kuralı); sığan final azsa son 1
        left = [s for s in sks if s.split("|")[3] not in past_finals[-depth:]]
        if left:
            sks = left
            break
    for depth in (YER_YARILMASI_V8_MID_BLOCK, 2, 1):   # orta son 3; aday kalmazsa kademeli
        left = [s for s in sks if s.split("|")[2] not in seen["orta"][-depth:]]
        if left:
            sks = left
            break
    sk = _block_pick(sks, seen["iskelet"], DIV_SKELETON_BLOCK, rng)
    opts = yer_yarilmasi_v8_fit_options(sk, geo)
    city = geo if geo is not None else _block_pick(sorted({o[0] for o in opts}), seen["cografya"], DIV_GEO_BLOCK, rng)
    light = _block_pick(sorted({o[1] for o in opts if o[0] == city}), seen["isik"], DIV_LIGHT_BLOCK, rng)
    return sk, city, light


def yer_yarilmasi_v8_lines(tb: dict) -> str:
    text = tb["prompt"]
    c = _YY7["cities"][tb["geo"]]
    lines = [
        f"Mod: {YER_YARILMASI_V8_MODE_LABEL}",
        YER_YARILMASI_V8_VERSION_LINE,
        f"Şehir: {tb['geo']} {c['name']} «{c['city']}, lined with {c['character']}» ({tb['geo_source']})",
        f"Kamera tarafı: {tb['camera']} ({_YY7['cameras'][tb['camera']]['side']}), sabit",
        f"Düzen: {tb['layout']} ({_YY7['layouts'][tb['layout']]['desc']})",
        f"Işık: {tb['light']} ({_YY7['lights'][tb['light']]})",
        f"Orta (4-9s): {tb['mid']} ({YER_YARILMASI_V8_MID_NAMES[tb['mid']]}) «{yer_yarilmasi_v8_mids(tb['geo'])[tb['mid']]}»",
        f"Final (9-15s): {tb['final']} «{yer_yarilmasi_v7_final(tb['camera'], tb['final'])}»",
        f"İskelet: {tb['iskelet']} (son {DIV_SKELETON_BLOCK} üretimde tekrar etmez; orta son "
        f"{YER_YARILMASI_V8_MID_BLOCK}; final son {YER_YARILMASI_V7_FINAL_BLOCK})",
        YER_YARILMASI_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {YER_YARILMASI_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {YER_YARILMASI_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(YER_YARILMASI_WARNING)
    return "\n".join(lines)


def yer_yarilmasi_v8_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                                 records: list | None = None, rng=None, history_source: str = "bellek",
                                 geo: str | None = None) -> dict:
    """🌍 Yer yarılması v8 sahnesi (3 Ara 2026): GPT yok, normal hat yok. geo = menüden seçilen C (None = 🎲)."""
    import core.axes_history as ah
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    label = YER_YARILMASI_V8_MODE_LABEL
    surum = YER_YARILMASI_V8_SURUM
    if domain not in (None, YER_YARILMASI_DOMAIN) or not yer_yarilmasi_is_active(event):
        raise es.StructureError(f"{label} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in _YY7["cities"]:
        raise es.StructureError(f"{label}: {geo} bu kategoride yok (şehir C1-C6)")
    r = rng or random
    hist = yer_yarilmasi_v8_history(records)
    if hist is None:
        hist = list(_YY8_MEMORY)
    hist = [dict(x) for x in YER_YARILMASI_V8_SEED] + hist
    sk, city, light = yer_yarilmasi_v8_choose(hist, geo, r)
    camera, layout, mid, final = sk.split("|")
    geo_source = "menü" if geo is not None else "rastgele"
    tag = es.beat_tag(mid, final)
    es.remember_beats(YER_YARILMASI_EVENT, tag)
    div_remember(_YY8_MEMORY, {"iskelet": sk, "cografya": city, "isik": light, "orta": mid})
    story = yer_yarilmasi_v8_story(city, camera, layout, mid, final)
    tail = yer_yarilmasi_v7_tail(camera, light)
    prompt = yer_yarilmasi_v8_prompt(city, camera, layout, mid, final, light)
    c = _YY7["cities"][city]
    opening = yer_yarilmasi_v8_opening(city, layout)
    mid_text, final_text = yer_yarilmasi_v8_mids(city)[mid], yer_yarilmasi_v7_final(camera, final)
    plain = " ".join([opening, mid_text, final_text])
    repeat = (f"iskelet (K|S|ORTA|F) son {DIV_SKELETON_BLOCK} · orta son {YER_YARILMASI_V8_MID_BLOCK} · final son "
              f"{YER_YARILMASI_V7_FINAL_BLOCK} · şehir son {DIV_GEO_BLOCK} (yalnız rastgele) · ışık son "
              f"{DIV_LIGHT_BLOCK} (geçmiş: {history_source} + 18 Kas / 26 Kas / 2 Ara tohumu)")
    base_trace = {"pipeline": "creative", "structured": True, "domain": YER_YARILMASI_DOMAIN,
                  "event": YER_YARILMASI_EVENT, "ship": "None", "camera": SKELETON_CAMERA, "view": None,
                  "view_source": None, "place": f"{c['city']}, {c['character']}", "count_range": [5, 6],
                  "people_running": 5, "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera=f"hit kamerası (the camera stays fixed on the fissure); köşe çatı terası, {_YY7['cameras'][camera]['side']}",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot=f"Rooftop terrace of a corner building, {_YY7['cameras'][camera]['side']}",
        weather=_YY7["lights"][light],
        axes={"sürüm": surum, "şehir": f"{city} {c['name']} ({geo_source})", "kamera tarafı": camera,
              "düzen": layout, "ışık": light, "orta": mid, "final": final, "kamera modu": "elde, sabit"},
        repeat=repeat)
    trace = {**trace, "mode": YER_YARILMASI_MOD, "surum": surum, "cografya": city,
             "axes_source": history_source, "no_vehicle_axis": True}
    tb = {"event": YER_YARILMASI_EVENT, "surum": surum, "geo": city, "geo_source": geo_source,
          "camera": camera, "layout": layout, "light": light, "mid": mid, "final": final, "iskelet": sk,
          "story": story, "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = yer_yarilmasi_v8_lines(tb)
    tb["lines"] = div_append_compare(tb["lines"], records, YER_YARILMASI_EVENT, YER_YARILMASI_MOD, sk)
    axes = {"spot": YER_YARILMASI_SPOT, "view": None, "light": None, "vehicle": None, "people": 5, "beats": tag,
            "mod": YER_YARILMASI_MOD, "kategori": YER_YARILMASI_NOTION_CATEGORY, "cografya": city,
            "cografya_kaynak": geo_source, "surum": surum, "kamera": camera, "duzen": layout,
            "final": final, "orta": mid, "isik": light, "iskelet": sk}
    axes_json = ah.axes_json(YER_YARILMASI_EVENT, axes, {"cografya": []})
    structure = {YER_YARILMASI_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": 5, "kadraj": "teras",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = yer_yarilmasi_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{label} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{YER_YARILMASI_DOMAIN}|none|{YER_YARILMASI_EVENT.lower()}|{YER_YARILMASI_SPOT}##{tag}|"
             f"{SKELETON_CAMERA}")
    return {"domain": YER_YARILMASI_DOMAIN, "event": YER_YARILMASI_EVENT, "ship": None, "spot": YER_YARILMASI_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def yer_yarilmasi_v8_issues(structure: dict, info: dict) -> list[str]:
    tb = structure[YER_YARILMASI_MOD]
    for part, key in (("cities", "geo"), ("cameras", "camera"), ("layouts", "layout"), ("lights", "light"),
                      ("finals", "final")):
        if tb.get(key) not in _YY7[part]:
            return [f"{key} geçersiz ({tb.get(key)})"]
    if tb.get("mid") not in yer_yarilmasi_v8_mids(tb["geo"]):
        return [f"orta aktif seçenek değil ({tb.get('mid')})"]
    if tb["layout"] not in _YY7["final_layouts"].get(tb["final"], tuple(_YY7["layouts"])):
        return [f"final {tb['final']} düzen {tb['layout']} ile uyumsuz"]
    key = (tb["geo"], tb["camera"], tb["layout"], tb["mid"], tb["final"])
    out = []
    if info.get("style_suffix") != yer_yarilmasi_v7_tail(tb["camera"], tb["light"]):
        out.append("stil eki v8 kalıbı değil")
    if info.get("story") != yer_yarilmasi_v8_story(*key):
        out.append("hikâye v8 kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != yer_yarilmasi_v8_prompt(*key, tb["light"]):
        out.append("prompt v8 kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    for need in YER_YARILMASI_V7_REQUIRED + (YER_YARILMASI_V8_MID_REQUIRED[tb["mid"]],
                                             YER_YARILMASI_V7_FINAL_REQUIRED[tb["final"]], _YY8_PEOPLE_NEW):
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    for bad in YER_YARILMASI_V6_FORBIDDEN + (_YY8_PEOPLE_OLD,):
        if bad.lower() in low:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    if "the camera stays fixed" not in text:
        out.append("kamera sabit değil")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > YER_YARILMASI_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {YER_YARILMASI_MAX_WORDS})")
    if len(text) > YER_YARILMASI_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {YER_YARILMASI_MAX_CHARS})")
    return out

# ── 🌋 ⭐ Hit kopyası (kül bulutu) v9 (1 Ara 2026, Bahadır): TEK değişiklik ───────────────────────────────────────────
# v8 şablonunda yalnız insan cümlesi değişir; başka hiçbir şeye dokunulmaz. v8 config "hit_kopya_kul_surum": "v8" ile
# aynen çalışır (testler, kilit).
HIT_KOPYA_KUL_AKTIF_SURUM = "v11"   # 3 Ara (4): v11; v10, v9 ve v8 config "hit_kopya_kul_surum" ile
HIT_KOPYA_KUL_SURUM_KEY = "hit_kopya_kul_surum"
HIT_KOPYA_KUL_V9_OLD = "People watch from the rooftops while four villagers sprint up the road toward the camera."
HIT_KOPYA_KUL_V9_NEW = ("People watch from rooftops; from the first frame four villagers sprint up the road just below "
                        "the terrace.")
HIT_KOPYA_KUL_VERSION_LINE_V9 = "Sürüm: hit_kul v9 (v8 birebir, tek değişiklik: köylüler ilk kareden terasın hemen altında)"
HIT_KOPYA_KUL_EVENTS_LINE_V9 = ("Olaylar: bulut ana yolun ucuna çarpar, lav volkanın konisinden akar · çatılarda insanlar "
                                "izler, dört köylü ilk kareden terasın hemen altında yolda koşar · biri düşer, tam önüne "
                                "direk kıvılcımla devrilir · bulut park halindeki araçları sürükler, eve çarpar")
HIT_KOPYA_KUL_REQUIRED_V9 = tuple("People watch from rooftops" if x == "People watch from the rooftops" else x
                                  for x in HIT_KOPYA_KUL_REQUIRED if x != "toward the camera") + (
    "from the first frame four villagers", "just below the terrace")


def hit_kopya_kul_text_issues_v9(text: str) -> list[str]:
    """Kie öncesi son kontrol (v9): metin aktif coğrafyalardan birinin v9 hâliyle bayt bayt aynı, zorunlu/yasak tamam."""
    text = text or ""
    out = []
    if not any(text == hit_kopya_kul_prompt(g, "v9") for g in hit_kopya_kul_geos()):
        out.append("prompt v9 şablonuyla birebir değil (yalnız ev tipi ve araçlar farklı olabilir)")
    for need in HIT_KOPYA_KUL_REQUIRED_V9:
        if need not in text:
            out.append(f'"{need}" eksik')
    low = text.lower()
    for bad in HIT_KOPYA_KUL_FORBIDDEN:
        if bad.lower() in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    return out
HIT_KOPYA_KUL_CONFIRM_DESC_V9 = HIT_KOPYA_KUL_CONFIRM_DESC.replace(
    "dört köylü yoldan kameraya koşar", "dört köylü ilk kareden terasın hemen altında yolda koşar")


# ── 🌋 ⭐ Hit kopyası (kül bulutu) v10 (2 Ara 2026, Bahadır, toplu düzeltme madde 3) ─────────────────────────────────
# v9 metni üzerine yalnız şu yuvalar değişir (geri kalan bayt bayt aynı): kamera noktası (hit kamera cümlesinin ilk
# bölümü; K1 hit metni, K2/K3'te "the terrace railing" → "the rooftop railing" / "the roadside railing"), düzen (açılıştaki
# "the far end of the wide main road"; S1 hit), final (9-15s; F1 hit finali her düzende, F2 yalnız S2, F3 yalnız S3),
# insan cümlesi (köylüler kameraya doğru, hemen altında, kadrajda büyük), stil ekinde giyim cümlesi kısa. Coğrafya V2, V4,
# V5, V6 aynen + V7 (Endonezya, Cava) + V8 (Ekvador), aynı {houses}/{vehicles} yuvaları. İskelet (K, S, F) son 5,
# coğrafya son 3 (kül bulutu modunun tüm sürümleri). 25 Kas ve 1 Ara 17:48 UTC üretimleri (K1, S1, F1) geçmişe tohum.
# v9 config "hit_kopya_kul_surum": "v9" ile bayt bayt aynı (v8 de aynen).
HIT_KOPYA_KUL_SURUM_V10 = "v10"
HIT_KOPYA_KUL_V10_CAMERA_HIT = ("Handheld footage shot by a person standing on a hillside terrace above the village, high "
                                "vantage looking down over the village street toward the erupting volcano")
HIT_KOPYA_KUL_V10_RAILING_HIT = "the terrace railing"
# 2 Ara (6): devam cümlesi; K1 hit metni aynen, K2/K3'te "on the terrace" yok (kamera terasta değil)
HIT_KOPYA_KUL_V10_FIXED_HIT = "the camera stays fixed on the terrace"
HIT_KOPYA_KUL_V10_CAMERAS = {
    "K1": {"text": HIT_KOPYA_KUL_V10_CAMERA_HIT, "railing": HIT_KOPYA_KUL_V10_RAILING_HIT,
           "fixed": HIT_KOPYA_KUL_V10_FIXED_HIT, "desc": "hit noktası: köyün üstündeki yamaç terası"},
    "K2": {"text": ("Handheld footage shot by a person standing on a rooftop at the entrance of the town, high vantage "
                    "looking up the main road toward the erupting volcano"),
           "railing": "the rooftop railing", "fixed": "the camera stays fixed", "desc": "kasaba girişinde çatı, ana yol boyunca volkana"},
    "K3": {"text": ("Handheld footage shot by a person standing at a hillside road bend above the town, high vantage "
                    "looking across the rooftops toward the erupting volcano"),
           "railing": "the roadside railing", "fixed": "the camera stays fixed", "desc": "kasabanın üstünde yamaç yolu virajı, çatıların üstünden volkana"},
}
HIT_KOPYA_KUL_V10_LAYOUT_HIT = "the far end of the wide main road"
HIT_KOPYA_KUL_V10_LAYOUTS = {
    "S1": {"text": HIT_KOPYA_KUL_V10_LAYOUT_HIT, "desc": "geniş ana yolun ucu (hit)"},
    "S2": {"text": "the far side of the wide town square with a white church", "desc": "beyaz kiliseli geniş meydan"},
    "S3": {"text": "the far end of the wide riverside road with a stone bridge", "desc": "taş köprülü nehir kenarı yolu"},
}
HIT_KOPYA_KUL_V10_FINAL_HIT = "The cloud sweeps the parked vehicles along and slams into a house."
HIT_KOPYA_KUL_V10_FINALS = {
    "F1": {"text": HIT_KOPYA_KUL_V10_FINAL_HIT, "layouts": ("S1", "S2", "S3"), "desc": "hit finali"},
    "F2": {"text": "The cloud swallows the church tower and slams into the houses around the square.",
           "layouts": ("S2",), "desc": "kilise kulesi, meydan evleri"},
    "F3": {"text": "The cloud pours over the stone bridge and buries the cars on it.", "layouts": ("S3",),
           "desc": "taş köprü, üstündeki arabalar"},
}
HIT_KOPYA_KUL_V10_PEOPLE_OLD = "from the first frame four villagers sprint up the road just below the terrace."
# 3 Ara 2026, Bahadır (son küçük düzeltme, madde 3): ilk karede kalabalık. Önceki v10 cümlesi PASİF
# (HIT_KOPYA_KUL_V10_PEOPLE_NEW_PASIF); kelime sınırı için "the volcano's visible cone" -> "the volcano's cone"
HIT_KOPYA_KUL_V10_PEOPLE_NEW_PASIF = ("from the first frame four villagers sprint toward the camera right below it, big "
                                      "in frame.")
HIT_KOPYA_KUL_V10_PEOPLE_NEW = ("from the first frame a crowd of villagers sprints toward the camera right below it, "
                                "big in frame.")
HIT_KOPYA_KUL_V10_CONE_OLD = "the volcano's visible cone"
HIT_KOPYA_KUL_V10_CONE_NEW = "the volcano's cone"
HIT_KOPYA_KUL_V10_STYLE_OLD = "Bystanders wear civilian clothes, no hi-vis PPE; responders wear service uniforms."
HIT_KOPYA_KUL_V10_STYLE_NEW = "Bystanders wear civilian clothes."
HIT_KOPYA_KUL_V10_GEOS = ("V2", "V4", "V5", "V6", "V7", "V8")
HIT_KOPYA_KUL_V10_HOUSES = {**{g: HIT_KOPYA_KUL_HOUSES[g] for g in ("V2", "V4", "V5", "V6")},
                            "V7": "red clay-tiled Javanese houses", "V8": "white adobe houses"}   # 2 Ara (6): "with a stone church" çıktı
HIT_KOPYA_KUL_V10_VEHICLES = {**{g: HIT_KOPYA_KUL_VEHICLES[g] for g in ("V2", "V4", "V5", "V6")},
                              "V7": "motorbikes and small vans", "V8": "old pickups and small trucks"}
HIT_KOPYA_KUL_GEO_BUTTONS_V10 = {**HIT_KOPYA_KUL_GEO_BUTTONS, "V7": "🇮🇩 Endonezya (Cava)", "V8": "🇪🇨 Ekvador"}
HIT_KOPYA_KUL_V10_GEO_BLOCK = 3
HIT_KOPYA_KUL_V10_SEED = [{"iskelet": "K1|S1|F1", "date": "2026-11-25"},             # 25 Kas üretimi
                          {"iskelet": "K1|S1|F1", "date": "2026-12-01T17:48:00.000+00:00"}]   # 1 Ara 17:48 UTC
HIT_KOPYA_KUL_V10_HIT_SURUMLER = ("v7", "v8", "v9")   # iskeleti olmayan eski kayıtlar: hit geometrisi (K1, S1, F1)
HIT_KOPYA_KUL_VERSION_LINE_V10 = ("Sürüm: hit_kul v10 (v9 + kamera noktası K1-K3, düzen S1-S3, final F1-F3, köylüler "
                                  "kameraya doğru, V7/V8; iskelet son 5)")
HIT_KOPYA_KUL_CAMERA_V10 = "K1-K3 (iskelet ekseni; K1 hit kamerası), sabit"
HIT_KOPYA_KUL_CONFIRM_DESC_V10 = (
    "13 Eki kül bulutu hit'inin v9 metni, v10 eksenleriyle: kamera noktası (K1 hit yamaç terası, K2 kasaba girişinde "
    "çatı, K3 yamaç yolu virajı), düzen (S1 ana yol, S2 beyaz kiliseli meydan, S3 taş köprülü nehir yolu), final (F1 "
    "hit finali, F2 kilise kulesi yalnız meydanda, F3 taş köprü yalnız nehir yolunda). Kalabalık ilk kareden kameraya "
    "doğru, hemen altında, kadrajda büyük. Coğrafya (Endonezya, Şili, Guatemala, Filipinler, Cava, Ekvador) ✋ Onay "
    "mesajında. İskelet son 5 üretimde tekrar etmez. Hikâye için GPT çağrılmaz.")
HIT_KOPYA_KUL_WARNING_V10 = ("⚠️ Hit karşılaştırması (v10): volkanın konisi ve lavı görünüyor mu, köylüler kameraya doğru "
                             "ve kadrajda büyük mü, direk düşen adamın tam önüne mi devriliyor, kamera sabit ve yüksek "
                             "mi, düzen (yol / meydan / köprü) ve final seçilenle aynı mı?")
HIT_KOPYA_KUL_REQUIRED_V10 = ("People watch from rooftops", "right in front of him a power pole", "parked along the roadside",
                              "the volcano's cone", "from the first frame a crowd of villagers sprints toward the "
                              "camera",   # 3 Ara: önceki "visible cone", "...four villagers sprint toward the camera"
                              "big in frame", "Bystanders wear civilian clothes.")
HIT_KOPYA_KUL_FORBIDDEN_V10 = HIT_KOPYA_KUL_FORBIDDEN + ("hi-vis", "service uniforms", "just below the terrace",
                                                        "four villagers", "visible cone")   # 3 Ara
_HKK_V10_MEMORY: list = []


def hit_kopya_kul_menu_geos() -> list[str]:
    """Menü ve 🎲 Rastgele coğrafyaları: aktif sürüm v10'da V2, V4, V5, V6, V7, V8; v8/v9'da V2, V4, V5, V6."""
    return list(HIT_KOPYA_KUL_V10_GEOS) if HIT_KOPYA_KUL_AKTIF_SURUM in ("v10", "v11") else hit_kopya_kul_geos()


def hit_kopya_kul_v10_skeletons() -> list[str]:
    return [div_skeleton_key(k, s, f) for k in HIT_KOPYA_KUL_V10_CAMERAS for s in HIT_KOPYA_KUL_V10_LAYOUTS
            for f, fv in HIT_KOPYA_KUL_V10_FINALS.items() if s in fv["layouts"]]


def hit_kopya_kul_v10_prompt(geo: str, camera: str, layout: str, final: str) -> str:
    """v9 metninin (aynı ev/araç yuvalarıyla) v10 hâli: yalnız kamera noktası, korkuluk, düzen, insan cümlesi, final ve
    giyim cümlesi değişir."""
    if geo not in HIT_KOPYA_KUL_V10_GEOS or camera not in HIT_KOPYA_KUL_V10_CAMERAS:
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: v10 coğrafya/kamera yok ({geo}, {camera})")
    if layout not in HIT_KOPYA_KUL_V10_FINALS.get(final, {}).get("layouts", ()):
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: v10 final bu düzende yok ({layout}, {final})")
    p = _HKK["template"].format(houses=HIT_KOPYA_KUL_V10_HOUSES[geo], vehicles=HIT_KOPYA_KUL_V10_VEHICLES[geo])
    cam = HIT_KOPYA_KUL_V10_CAMERAS[camera]
    for old, new in ((HIT_KOPYA_KUL_V9_OLD, HIT_KOPYA_KUL_V9_NEW),
                     (HIT_KOPYA_KUL_V10_PEOPLE_OLD, HIT_KOPYA_KUL_V10_PEOPLE_NEW),
                     (HIT_KOPYA_KUL_V10_LAYOUT_HIT, HIT_KOPYA_KUL_V10_LAYOUTS[layout]["text"]),
                     (HIT_KOPYA_KUL_V10_FINAL_HIT, HIT_KOPYA_KUL_V10_FINALS[final]["text"]),
                     (HIT_KOPYA_KUL_V10_CAMERA_HIT, cam["text"]),
                     (HIT_KOPYA_KUL_V10_RAILING_HIT, cam["railing"]),
                     (HIT_KOPYA_KUL_V10_FIXED_HIT, cam["fixed"]),
                     (HIT_KOPYA_KUL_V10_STYLE_OLD, HIT_KOPYA_KUL_V10_STYLE_NEW),
                     (HIT_KOPYA_KUL_V10_CONE_OLD, HIT_KOPYA_KUL_V10_CONE_NEW)):   # 3 Ara
        assert p.count(old) == 1, old
        p = p.replace(old, new)
    return p


def hit_kopya_kul_v10_fits(geo: str, sk: str) -> bool:
    """230 kelime / 1400 karakter. 2 Ara (6) sonrası 90 kombinasyonun hepsi sığar (eski aşan V5 + K2|S2|F2 artık 228);
    koruma aşan olursa seçilmesin diye duruyor."""
    p = hit_kopya_kul_v10_prompt(geo, *sk.split("|"))
    return len(p.split()) <= HIT_KOPYA_KUL_MAX_WORDS and len(p) <= HIT_KOPYA_KUL_MAX_CHARS


def hit_kopya_kul_v10_split(prompt: str) -> tuple[str, str]:
    i = prompt.index(" Handheld footage shot by a person standing ")
    return prompt[:i], prompt[i + 1:]


def hit_kopya_kul_v10_combos():
    for sk in hit_kopya_kul_v10_skeletons():
        k, s, f = sk.split("|")
        for g in HIT_KOPYA_KUL_V10_GEOS:
            yield (g, k, s, f), hit_kopya_kul_v10_prompt(g, k, s, f)


def div_prev_done(records: list | None, event: str, mod: str, surum_keys: dict | None = None):
    """2 Ara (madde 5): aynı modun son TAMAMLANAN üretiminin (iskelet, tarih). records None = bilinmiyor (None);
    tamamlanan yoksa ("", ""). İskeleti olmayan eski kayıtta surum_keys[surum] (yoksa "<sürüm>: iskelet yok")."""
    import json
    if records is None:
        return None
    for rec in reversed(records):
        if not ((rec or {}).get("status") or "").startswith("✅ Tamamlandı"):
            continue
        try:
            data = json.loads((rec or {}).get("eksenler") or "")
        except (TypeError, ValueError, AttributeError):
            continue
        axes = data.get("axes") if isinstance(data, dict) else None
        if not isinstance(axes, dict) or data.get("event") != event or axes.get("mod") != mod:
            continue
        key = axes.get("iskelet") or (surum_keys or {}).get(axes.get("surum")) or \
            f"{axes.get('surum') or '?'}: iskelet yok"
        return key, rec.get("date") or ""
    return "", ""


def div_compare_lines(records: list | None, event: str, mod: str, key: str, seed=None,
                      surum_keys: dict | None = None) -> list[str]:
    """Onay: "Önceki üretim iskeleti" + "Bu üretim iskeleti" (aynıysa ya da 2'den fazla ortaksa ⚠️ BENZER İSKELET).
    Yalnız gösterim (prompt değişmez)."""
    from core.marina_axes import skeleton_compare_lines
    prev = div_prev_done(records, event, mod, surum_keys)
    if prev is None and seed is None:   # Notion okunamadı, tohum yok
        return ["Önceki üretim iskeleti: bilinmiyor (Notion geçmişi okunamadı)", f"Bu üretim iskeleti: {key}"]
    if prev is None or prev == ("", ""):   # tamamlanan yok: varsa tohum (bilinen son tamamlanan)
        prev = seed
    return skeleton_compare_lines(prev, key)


def div_append_compare(lines: str, records: list | None, event: str, mod: str, key: str) -> str:
    """2 Ara (madde 5): mevcut Onay satırlarının sonuna iskelet karşılaştırması (yalnız gösterim)."""
    return lines + "\n" + "\n".join(div_compare_lines(records, event, mod, key))


def hit_kopya_kul_v10_lines(tb: dict) -> str:
    text = tb["prompt"]
    k, s, f = tb["camera"], tb["layout"], tb["final"]
    lines = [
        f"Mod: {HIT_KOPYA_KUL_MODE_LABEL}",
        HIT_KOPYA_KUL_VERSION_LINE_V10,
        HIT_KOPYA_KUL_SOURCE,
        f"Coğrafya: {tb['geo']} {HIT_KOPYA_KUL_GEO_BUTTONS_V10[tb['geo']]} «{HIT_KOPYA_KUL_V10_HOUSES[tb['geo']]}» "
        f"({tb['geo_source']})",
        f"Araçlar: {HIT_KOPYA_KUL_V10_VEHICLES[tb['geo']]}",
        f"Kamera noktası: {k} ({HIT_KOPYA_KUL_V10_CAMERAS[k]['desc']}), sabit",
        f"Düzen: {s} ({HIT_KOPYA_KUL_V10_LAYOUTS[s]['desc']})",
        f"Final (9-15s): {f} «{HIT_KOPYA_KUL_V10_FINALS[f]['text']}»",
        f"İskelet: {tb['iskelet']} (son {DIV_SKELETON_BLOCK} üretimde tekrar etmez)",
        f"Kelime: {len(text.split())} (en fazla {HIT_KOPYA_KUL_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {HIT_KOPYA_KUL_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines += tb.get("compare_lines") or []
    lines.append(HIT_KOPYA_KUL_WARNING_V10)
    return "\n".join(lines)


def hit_kopya_kul_v10_build_scene(records: list | None = None, rng=None, history_source: str = "bellek",
                                  geo: str | None = None) -> dict:
    """⭐ Hit kopyası (kül bulutu) v10 sahnesi (GPT yok, normal hat yok)."""
    import random
    import core.axes_history as ah
    from core.skeleton_pipeline import SKELETON_CAMERA
    if geo is not None and geo not in HIT_KOPYA_KUL_V10_GEOS:
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: coğrafya bu modda yok ({geo})")
    r = rng or random
    hist = div_history(records, es.PYROCLASTIC, HIT_KOPYA_KUL_MOD, HIT_KOPYA_KUL_SURUM_V10)
    if hist is None:
        hist = list(_HKK_V10_MEMORY)
        geo_seen = [h.get("cografya") for h in hist]
    else:   # coğrafya: modun tüm sürümleri (iptaller dahil, kül bulutu Hit kopyası eski kuralı gibi)
        geo_seen = hit_kopya_kul_axes_history(records, "cografya") or []
    seen_sk = [s["iskelet"] for s in HIT_KOPYA_KUL_V10_SEED] + [h.get("iskelet") for h in hist if h.get("iskelet")]
    # menüden coğrafya seçildiyse iskelet o coğrafyaya sığanlardan; rastgelede coğrafya iskelete sığanlardan (230/1400)
    sks = [x for x in hit_kopya_kul_v10_skeletons() if geo is None or hit_kopya_kul_v10_fits(geo, x)]
    sk = _div_pick(sks, seen_sk, DIV_SKELETON_BLOCK, r)
    camera, layout, final = sk.split("|")
    geo_source = "menü" if geo is not None else "rastgele"
    g = geo if geo is not None else _div_pick([x for x in HIT_KOPYA_KUL_V10_GEOS if hit_kopya_kul_v10_fits(x, sk)],
                                              [x for x in geo_seen if x in HIT_KOPYA_KUL_V10_GEOS],
                                              HIT_KOPYA_KUL_V10_GEO_BLOCK, r)
    div_remember(_HKK_V10_MEMORY, {"iskelet": sk, "cografya": g})
    prompt = hit_kopya_kul_v10_prompt(g, camera, layout, final)
    story, tail = hit_kopya_kul_v10_split(prompt)
    a, b, c = es.SLICE_LABELS
    opening = story.split(f" {b}: ")[0][len(f"{a}: "):].strip()
    mid_text = story.split(f"{b}: ")[1].split(f" {c}: ")[0]
    final_text = story.split(f"{c}: ")[1]
    plain = " ".join([opening, mid_text, final_text])
    people = HIT_KOPYA_KUL_PEOPLE
    repeat = (f"iskelet son {DIV_SKELETON_BLOCK} (25 Kas + 1 Ara tohumu K1|S1|F1) · coğrafya son "
              f"{HIT_KOPYA_KUL_V10_GEO_BLOCK} (yalnız rastgele; geçmiş: {history_source})")
    base_trace = {"pipeline": "creative", "structured": True, "domain": HIT_KOPYA_KUL_DOMAIN,
                  "event": es.PYROCLASTIC, "ship": "None", "camera": SKELETON_CAMERA, "view": None,
                  "view_source": None, "place": HIT_KOPYA_KUL_V10_HOUSES[g], "count_range": [people, people],
                  "people_running": people, "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=HIT_KOPYA_KUL_MODE_LABEL,
        camera=f"{camera} {HIT_KOPYA_KUL_V10_CAMERAS[camera]['desc']}, sabit", opening=opening,
        mid=("hit", mid_text), final=(final, final_text), plain=plain,
        spot=HIT_KOPYA_KUL_V10_CAMERAS[camera]["desc"], weather="matching the weather (hit stil eki, sabit)",
        axes={"sürüm": HIT_KOPYA_KUL_SURUM_V10,
              "coğrafya": f"{g} {HIT_KOPYA_KUL_GEO_BUTTONS_V10[g]} ({geo_source})",
              "kamera noktası": camera, "düzen": layout, "final": final, "kamera modu": "elde, sabit (hit)"},
        repeat=repeat)
    trace = {**trace, "mode": HIT_KOPYA_KUL_MOD, "surum": HIT_KOPYA_KUL_SURUM_V10, "cografya": g,
             "axes_source": history_source}
    compare = div_compare_lines(records, es.PYROCLASTIC, HIT_KOPYA_KUL_MOD, sk,
                                seed=(HIT_KOPYA_KUL_V10_SEED[-1]["iskelet"], HIT_KOPYA_KUL_V10_SEED[-1]["date"]),
                                surum_keys={s: "K1|S1|F1" for s in HIT_KOPYA_KUL_V10_HIT_SURUMLER})
    tb = {"event": es.PYROCLASTIC, "surum": HIT_KOPYA_KUL_SURUM_V10, "geo": g, "geo_source": geo_source,
          "people": people, "camera": camera, "layout": layout, "final": final, "iskelet": sk, "story": story,
          "suffix": tail, "prompt": prompt, "axes_line": axes_line, "compare_lines": compare}
    tb["lines"] = hit_kopya_kul_v10_lines(tb)
    axes = {"spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": f"HKK:{final}",
            "mod": HIT_KOPYA_KUL_MOD, "cografya": g, "cografya_kaynak": geo_source, "m": None, "f": None,
            "kisi": None, "surum": HIT_KOPYA_KUL_SURUM_V10, "kamera": camera, "duzen": layout, "final": final,
            "iskelet": sk}
    axes_json = ah.axes_json(es.PYROCLASTIC, axes, {"cografya": []})
    structure = {HIT_KOPYA_KUL_MOD: tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {g} {HIT_KOPYA_KUL_GEO_BUTTONS_V10[g]} · kamera = {camera} · düzen = "
                                f"{layout} ({HIT_KOPYA_KUL_MODE_LABEL} v10)",
                 "story_source": f"Hikâye: kod (birebir) · {HIT_KOPYA_KUL_MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": people, "kadraj": "teras",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = hit_kopya_kul_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{HIT_KOPYA_KUL_DOMAIN}|none|{es.PYROCLASTIC.lower()}|{HIT_KOPYA_KUL_SPOT}##HKK:{g}:{sk}|"
             f"{SKELETON_CAMERA}")
    return {"domain": HIT_KOPYA_KUL_DOMAIN, "event": es.PYROCLASTIC, "ship": None, "spot": HIT_KOPYA_KUL_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def hit_kopya_kul_v10_issues(tb: dict, info: dict) -> list[str]:
    """Kie öncesi (v10): metin seçilen eksenlerle koddan yeniden kurulanla bayt bayt aynı, zorunlu/yasak tamam."""
    try:
        prompt = hit_kopya_kul_v10_prompt(tb.get("geo"), tb.get("camera"), tb.get("layout"), tb.get("final"))
    except (es.StructureError, KeyError, TypeError) as e:
        return [str(e)]
    story, tail = hit_kopya_kul_v10_split(prompt)
    out = []
    if tb.get("people") != HIT_KOPYA_KUL_PEOPLE:
        out.append(f"kişi sayısı hitteki gibi {HIT_KOPYA_KUL_PEOPLE} değil ({tb.get('people')})")
    if tb.get("iskelet") != div_skeleton_key(tb["camera"], tb["layout"], tb["final"]):
        out.append("iskelet anahtarı eksenlerle aynı değil")
    if info.get("style_suffix") != tail:
        out.append("stil eki v10 kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye v10 kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt v10 kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    for need in HIT_KOPYA_KUL_REQUIRED_V10:
        if need not in text:
            out.append(f'"{need}" eksik')
    low = text.lower()
    for bad in HIT_KOPYA_KUL_FORBIDDEN_V10:
        if bad.lower() in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HIT_KOPYA_KUL_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HIT_KOPYA_KUL_MAX_WORDS})")
    if len(text) > HIT_KOPYA_KUL_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HIT_KOPYA_KUL_MAX_CHARS})")
    return out



# ── 🌋 ⭐ Hit kopyası (kül bulutu) v11 (3 Ara 2026 (4), Bahadır) ─────────────────────────────────────────────────────
# v10 metni üzerine yalnız: (a) final düzene bağlı (S1 → F1, S2 → F2, S3 → F3); (b) K2 kamera cümlesindeki "looking up
# the main road toward the erupting volcano" düzene göre (S1 aynen, S2 meydan, S3 nehir yolu); (c) iskelet anahtarı
# (K, S) son 5 (v10 + v11 kayıtları, 25 Kas + 1 Ara tohumu K1|S1 aynen); (d) Onay'da kişi aralığı "kalabalık" (yalnız
# gösterim). v10 config "hit_kopya_kul_surum": "v10" ile bayt bayt aynı.
HIT_KOPYA_KUL_SURUM_V11 = "v11"
HIT_KOPYA_KUL_V11_FINAL_BY_LAYOUT = {"S1": "F1", "S2": "F2", "S3": "F3"}
HIT_KOPYA_KUL_V11_K2_LOOK_HIT = "looking up the main road toward the erupting volcano"
HIT_KOPYA_KUL_V11_K2_LOOK = {
    "S1": HIT_KOPYA_KUL_V11_K2_LOOK_HIT,
    "S2": "looking across the town square toward the erupting volcano",
    "S3": "looking along the riverside road toward the erupting volcano",
}
HIT_KOPYA_KUL_V11_HISTORY_SURUMLER = ("v10", "v11")   # iskelet (K, S) geçmişi: v10 + v11 kayıtları
HIT_KOPYA_KUL_V11_PEOPLE_LABEL = "kalabalık"
HIT_KOPYA_KUL_VERSION_LINE_V11 = ("Sürüm: hit_kul v11 (v10 + final düzene bağlı S1→F1, S2→F2, S3→F3; K2 bakışı düzene "
                                  "göre; iskelet (K, S) son 5)")
HIT_KOPYA_KUL_CONFIRM_DESC_V11 = (
    "13 Eki kül bulutu hit'inin v9 metni, v11 eksenleriyle: kamera noktası (K1 hit yamaç terası, K2 kasaba girişinde "
    "çatı, bakışı düzene göre ana yol / meydan / nehir yolu, K3 yamaç yolu virajı), düzen ve final birlikte (S1 ana yol "
    "+ F1 hit finali, S2 beyaz kiliseli meydan + F2 kilise kulesi, S3 taş köprülü nehir yolu + F3 taş köprü). Kalabalık "
    "ilk kareden kameraya doğru, hemen altında, kadrajda büyük. Coğrafya (Endonezya, Şili, Guatemala, Filipinler, Cava, "
    "Ekvador) ✋ Onay mesajında. Kamera + düzen son 5 üretimde tekrar etmez (K1 + S1 25 Kas tohumu). Hikâye için GPT "
    "çağrılmaz.")
HIT_KOPYA_KUL_WARNING_V11 = HIT_KOPYA_KUL_WARNING_V10.replace("(v10)", "(v11)")
_HKK_V11_MEMORY: list = []


def hit_kopya_kul_v11_skeletons() -> list[str]:
    return [div_skeleton_key(k, s, HIT_KOPYA_KUL_V11_FINAL_BY_LAYOUT[s]) for k in HIT_KOPYA_KUL_V10_CAMERAS
            for s in HIT_KOPYA_KUL_V10_LAYOUTS]


def hit_kopya_kul_v11_ks(sk: str | None) -> str | None:
    """İskelet anahtarının (K, S) kısmı: "K2|S3|F1" → "K2|S3" (v10 kayıtları da)."""
    return "|".join(sk.split("|")[:2]) if sk else None


def hit_kopya_kul_v11_prompt(geo: str, camera: str, layout: str, final: str | None = None) -> str:
    """v10 metni: final düzenin finali; K2'de bakış düzene göre."""
    want = HIT_KOPYA_KUL_V11_FINAL_BY_LAYOUT.get(layout)
    if want is None or (final is not None and final != want):
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: v11 final bu düzende yok ({layout}, {final})")
    p = hit_kopya_kul_v10_prompt(geo, camera, layout, want)
    if camera == "K2":
        assert p.count(HIT_KOPYA_KUL_V11_K2_LOOK_HIT) == 1
        p = p.replace(HIT_KOPYA_KUL_V11_K2_LOOK_HIT, HIT_KOPYA_KUL_V11_K2_LOOK[layout])
    return p


def hit_kopya_kul_v11_fits(geo: str, sk: str) -> bool:
    p = hit_kopya_kul_v11_prompt(geo, *sk.split("|"))
    return len(p.split()) <= HIT_KOPYA_KUL_MAX_WORDS and len(p) <= HIT_KOPYA_KUL_MAX_CHARS


def hit_kopya_kul_v11_combos():
    for sk in hit_kopya_kul_v11_skeletons():
        k, s, f = sk.split("|")
        for g in HIT_KOPYA_KUL_V10_GEOS:
            yield (g, k, s, f), hit_kopya_kul_v11_prompt(g, k, s, f)


def hit_kopya_kul_v11_history(records: list | None) -> list[dict] | None:
    """v10 + v11 kayıtlarının eksenleri (kayıt sırasıyla, iptaller dahil); okunamadıysa None."""
    if records is None:
        return None
    return [h for rec in records for sv in HIT_KOPYA_KUL_V11_HISTORY_SURUMLER
            for h in div_history([rec], es.PYROCLASTIC, HIT_KOPYA_KUL_MOD, sv)]


def hit_kopya_kul_v11_lines(tb: dict) -> str:
    text = tb["prompt"]
    k, s, f = tb["camera"], tb["layout"], tb["final"]
    lines = [
        f"Mod: {HIT_KOPYA_KUL_MODE_LABEL}",
        HIT_KOPYA_KUL_VERSION_LINE_V11,
        HIT_KOPYA_KUL_SOURCE,
        f"Coğrafya: {tb['geo']} {HIT_KOPYA_KUL_GEO_BUTTONS_V10[tb['geo']]} «{HIT_KOPYA_KUL_V10_HOUSES[tb['geo']]}» "
        f"({tb['geo_source']})",
        f"Araçlar: {HIT_KOPYA_KUL_V10_VEHICLES[tb['geo']]}",
        f"Kamera noktası: {k} ({HIT_KOPYA_KUL_V10_CAMERAS[k]['desc']}), sabit",
        f"Düzen: {s} ({HIT_KOPYA_KUL_V10_LAYOUTS[s]['desc']})",
        f"Final (9-15s): {f} «{HIT_KOPYA_KUL_V10_FINALS[f]['text']}» (düzene bağlı)",
        f"İskelet: {tb['iskelet']} (kamera + düzen son {DIV_SKELETON_BLOCK} üretimde tekrar etmez)",
        f"Kelime: {len(text.split())} (en fazla {HIT_KOPYA_KUL_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {HIT_KOPYA_KUL_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines += tb.get("compare_lines") or []
    lines.append(HIT_KOPYA_KUL_WARNING_V11)
    return "\n".join(lines)


def hit_kopya_kul_v11_build_scene(records: list | None = None, rng=None, history_source: str = "bellek",
                                  geo: str | None = None) -> dict:
    """⭐ Hit kopyası (kül bulutu) v11 sahnesi (GPT yok, normal hat yok)."""
    import random
    import core.axes_history as ah
    from core.skeleton_pipeline import SKELETON_CAMERA
    if geo is not None and geo not in HIT_KOPYA_KUL_V10_GEOS:
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL}: coğrafya bu modda yok ({geo})")
    r = rng or random
    hist = hit_kopya_kul_v11_history(records)
    if hist is None:
        hist = list(_HKK_V11_MEMORY)
        geo_seen = [h.get("cografya") for h in hist]
    else:   # coğrafya: modun tüm sürümleri (iptaller dahil, v10 kuralı aynen)
        geo_seen = hit_kopya_kul_axes_history(records, "cografya") or []
    seen_ks = [hit_kopya_kul_v11_ks(x["iskelet"]) for x in HIT_KOPYA_KUL_V10_SEED] + \
        [hit_kopya_kul_v11_ks(h.get("iskelet")) for h in hist if h.get("iskelet")]
    by_ks = {hit_kopya_kul_v11_ks(x): x for x in hit_kopya_kul_v11_skeletons()
             if geo is None or hit_kopya_kul_v11_fits(geo, x)}
    sk = by_ks[_div_pick(list(by_ks), seen_ks, DIV_SKELETON_BLOCK, r)]
    camera, layout, final = sk.split("|")
    geo_source = "menü" if geo is not None else "rastgele"
    g = geo if geo is not None else _div_pick([x for x in HIT_KOPYA_KUL_V10_GEOS if hit_kopya_kul_v11_fits(x, sk)],
                                              [x for x in geo_seen if x in HIT_KOPYA_KUL_V10_GEOS],
                                              HIT_KOPYA_KUL_V10_GEO_BLOCK, r)
    div_remember(_HKK_V11_MEMORY, {"iskelet": sk, "cografya": g})
    prompt = hit_kopya_kul_v11_prompt(g, camera, layout, final)
    story, tail = hit_kopya_kul_v10_split(prompt)
    a, b, c = es.SLICE_LABELS
    opening = story.split(f" {b}: ")[0][len(f"{a}: "):].strip()
    mid_text = story.split(f"{b}: ")[1].split(f" {c}: ")[0]
    final_text = story.split(f"{c}: ")[1]
    plain = " ".join([opening, mid_text, final_text])
    people = HIT_KOPYA_KUL_PEOPLE
    repeat = (f"kamera + düzen son {DIV_SKELETON_BLOCK} (25 Kas + 1 Ara tohumu K1|S1) · coğrafya son "
              f"{HIT_KOPYA_KUL_V10_GEO_BLOCK} (yalnız rastgele; geçmiş: {history_source})")
    base_trace = {"pipeline": "creative", "structured": True, "domain": HIT_KOPYA_KUL_DOMAIN,
                  "event": es.PYROCLASTIC, "ship": "None", "camera": SKELETON_CAMERA, "view": None,
                  "view_source": None, "place": HIT_KOPYA_KUL_V10_HOUSES[g], "count_range": [people, people],
                  "people_label": HIT_KOPYA_KUL_V11_PEOPLE_LABEL, "people_running": people, "outcome": "-",
                  "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=HIT_KOPYA_KUL_MODE_LABEL,
        camera=f"{camera} {HIT_KOPYA_KUL_V10_CAMERAS[camera]['desc']}, sabit", opening=opening,
        mid=("hit", mid_text), final=(final, final_text), plain=plain,
        spot=HIT_KOPYA_KUL_V10_CAMERAS[camera]["desc"], weather="matching the weather (hit stil eki, sabit)",
        axes={"sürüm": HIT_KOPYA_KUL_SURUM_V11,
              "coğrafya": f"{g} {HIT_KOPYA_KUL_GEO_BUTTONS_V10[g]} ({geo_source})",
              "kamera noktası": camera, "düzen": layout, "final": final, "kamera modu": "elde, sabit (hit)"},
        repeat=repeat)
    trace = {**trace, "mode": HIT_KOPYA_KUL_MOD, "surum": HIT_KOPYA_KUL_SURUM_V11, "cografya": g,
             "axes_source": history_source, "people_label": HIT_KOPYA_KUL_V11_PEOPLE_LABEL}
    compare = div_compare_lines(records, es.PYROCLASTIC, HIT_KOPYA_KUL_MOD, sk,
                                seed=(HIT_KOPYA_KUL_V10_SEED[-1]["iskelet"], HIT_KOPYA_KUL_V10_SEED[-1]["date"]),
                                surum_keys={s: "K1|S1|F1" for s in HIT_KOPYA_KUL_V10_HIT_SURUMLER})
    tb = {"event": es.PYROCLASTIC, "surum": HIT_KOPYA_KUL_SURUM_V11, "geo": g, "geo_source": geo_source,
          "people": people, "camera": camera, "layout": layout, "final": final, "iskelet": sk, "story": story,
          "suffix": tail, "prompt": prompt, "axes_line": axes_line, "compare_lines": compare}
    tb["lines"] = hit_kopya_kul_v11_lines(tb)
    axes = {"spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": f"HKK:{final}",
            "mod": HIT_KOPYA_KUL_MOD, "cografya": g, "cografya_kaynak": geo_source, "m": None, "f": None,
            "kisi": None, "surum": HIT_KOPYA_KUL_SURUM_V11, "kamera": camera, "duzen": layout, "final": final,
            "iskelet": sk}
    axes_json = ah.axes_json(es.PYROCLASTIC, axes, {"cografya": []})
    structure = {HIT_KOPYA_KUL_MOD: tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {g} {HIT_KOPYA_KUL_GEO_BUTTONS_V10[g]} · kamera = {camera} · düzen = "
                                f"{layout} ({HIT_KOPYA_KUL_MODE_LABEL} v11)",
                 "story_source": f"Hikâye: kod (birebir) · {HIT_KOPYA_KUL_MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": people, "kadraj": "teras",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = hit_kopya_kul_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{HIT_KOPYA_KUL_MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{HIT_KOPYA_KUL_DOMAIN}|none|{es.PYROCLASTIC.lower()}|{HIT_KOPYA_KUL_SPOT}##HKK:{g}:{sk}|"
             f"{SKELETON_CAMERA}")
    return {"domain": HIT_KOPYA_KUL_DOMAIN, "event": es.PYROCLASTIC, "ship": None, "spot": HIT_KOPYA_KUL_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def hit_kopya_kul_v11_issues(tb: dict, info: dict) -> list[str]:
    """Kie öncesi (v11): metin seçilen eksenlerle koddan yeniden kurulanla bayt bayt aynı, final düzene bağlı,
    zorunlu/yasak (v10 listeleri) tamam."""
    try:
        prompt = hit_kopya_kul_v11_prompt(tb.get("geo"), tb.get("camera"), tb.get("layout"), tb.get("final"))
    except (es.StructureError, KeyError, TypeError, AttributeError) as e:
        return [str(e)]
    story, tail = hit_kopya_kul_v10_split(prompt)
    out = []
    if tb.get("people") != HIT_KOPYA_KUL_PEOPLE:
        out.append(f"kişi sayısı hitteki gibi {HIT_KOPYA_KUL_PEOPLE} değil ({tb.get('people')})")
    if tb.get("iskelet") != div_skeleton_key(tb["camera"], tb["layout"], tb["final"]):
        out.append("iskelet anahtarı eksenlerle aynı değil")
    if info.get("style_suffix") != tail:
        out.append("stil eki v11 kalıbı değil")
    if info.get("story") != story:
        out.append("hikâye v11 kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt:
        out.append("prompt v11 kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    for need in HIT_KOPYA_KUL_REQUIRED_V10:
        if need not in text:
            out.append(f'"{need}" eksik')
    low = text.lower()
    for bad in HIT_KOPYA_KUL_FORBIDDEN_V10:
        if bad.lower() in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HIT_KOPYA_KUL_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HIT_KOPYA_KUL_MAX_WORDS})")
    if len(text) > HIT_KOPYA_KUL_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HIT_KOPYA_KUL_MAX_CHARS})")
    return out

def _div_pick(ids: list[str], seen: list[str], block: int, rng=None) -> str:
    """Kademeli tekrar önleme: son `block`, aday kalmazsa block-1, ... 1, 0 (yalnız çeşitlilik altyapısı)."""
    import random
    for depth in range(block, -1, -1):
        blocked = set(seen[-depth:]) if depth else set()
        left = [x for x in ids if x not in blocked]
        if left:
            return (rng or random).choice(left)
    return (rng or random).choice(ids)


# ── 💧 Baraj v3 (1 Ara 2026, Bahadır) ─────────────────────────────────────────────────────────────────────────────
# Yeni açılış (baraj ilk karede yarılır, köpüklü su duvarı çıkar, insanlar park halindeki arabaların yanından koşar) +
# ışık ekseni L1-L4 (stil ekinin önüne tek cümle). Stil eki, M1/M2, F1-F3, B1-B6 aynen. İskelet (kamera sabit, düzen
# sabit, final) son 5 (3 final: kademeli, pratikte son 2), coğrafya son 3, ışık son 1, orta son 1. v2 config
# "baraj_surum": "v2" ile aynen çalışır.
BARAJ_AKTIF_SURUM = "v5"   # 9 Ara 2026 (Aşama 5d): v5 (core/baraj_v5.py, çamurlu su); v3/v4 config ile
BARAJ_SURUM_KEY = "baraj_surum"
BARAJ_V3_MODE_LABEL = "Baraj · kod hikâye (v3)"
BARAJ_V3_VERSION_LINE = "Sürüm: baraj v3 (yeni açılış: baraj ilk karede yarılır + ışık ekseni L1-L4)"
BARAJ_V3_OPENING = ("0-4s: Behind {place}, a towering concrete dam fills the upper half of the frame; from the very "
                    "first frame a section of its wall bursts open and a wall of foaming floodwater pours out, while "
                    "people run down the street below past cars parked along the roadside. ")
BARAJ_V3_LIGHTS = {"L1": "Overcast light.", "L2": "Midday sun.", "L3": "Late afternoon golden light.",
                   "L4": "Rain squall."}
BARAJ_V3_LAYOUT = "S0"
BARAJ_V3_CAMERA = "K0"
BARAJ_V3_CONFIRM_DESC = ("Kasabanın arkasında dev beton baraj ilk kareden kadrajın üst yarısını kaplar ve ilk karede "
                         "duvarının bir bölümü yarılır, köpüklü taşkın suyu duvar gibi çıkar; aşağıdaki sokakta insanlar "
                         "park halindeki arabaların yanından koşar. Orta ve final v2 ile aynı. Işık her üretimde değişir "
                         "(L1-L4). Kamera kasabadaki bir evin çatı terasında sabit. Patlama yok, ateş yok.")
BARAJ_V3_REQUIRED = BARAJ_REQUIRED + ("from the very first frame a section of its wall bursts open",
                                      "cars parked along the roadside")
_BARAJ_V3_MEMORY: list = []


def baraj_surum(value: str | None = None) -> str:
    return value if value in ("v2", "v3", "v4", "v5") else BARAJ_AKTIF_SURUM


def baraj_geo_buttons() -> dict:
    """Menü düğme adları: aktif sürümün (10 Ara: v5'in simgeli coğrafyaları core/baraj_v5.py GEO_BUTTONS)."""
    if BARAJ_AKTIF_SURUM == "v5":
        import core.baraj_v5 as b5
        return b5.GEO_BUTTONS
    return BARAJ_GEO_BUTTONS


def baraj_active_geos() -> list[str]:
    """Menüdeki coğrafyalar: aktif sürümün (v5: Asya pasif)."""
    if BARAJ_AKTIF_SURUM == "v5":
        import core.baraj_v5 as b5
        return b5.geos()
    return list(BARAJ_GEOS)


def baraj_v3_skeletons() -> list[str]:
    return [div_skeleton_key(BARAJ_V3_CAMERA, BARAJ_V3_LAYOUT, f) for f in BARAJ_FINALS]


def baraj_v3_story(geo: str, mid: str, final: str) -> str:
    if geo not in BARAJ_GEOS:
        raise es.StructureError(f"{BARAJ_V3_MODE_LABEL}: {geo} bu kategoride yok (coğrafya B1-B6)")
    return BARAJ_V3_OPENING.format(place=BARAJ_GEOS[geo]["place"]) + baraj_mid(mid) + baraj_final(final)


def baraj_v3_tail(light: str) -> str:
    return BARAJ_V3_LIGHTS[light] + BARAJ_STYLE


def baraj_v3_prompt(geo: str, mid: str, final: str, light: str) -> str:
    return baraj_v3_story(geo, mid, final) + " " + baraj_v3_tail(light)


def baraj_v3_combos():
    for g in BARAJ_GEOS:
        for m in BARAJ_MIDS:
            for f in BARAJ_FINALS:
                for li in BARAJ_V3_LIGHTS:
                    yield (g, m, f, li), baraj_v3_prompt(g, m, f, li)


def baraj_v3_lines(tb: dict) -> str:
    text = tb["prompt"]
    g = BARAJ_GEOS[tb["geo"]]
    lines = [
        f"Mod: {BARAJ_V3_MODE_LABEL}",
        BARAJ_V3_VERSION_LINE,
        f"Coğrafya: {tb['geo']} {g['name']} «{g['place']}» ({tb['geo_source']})",
        f"Işık: {tb['light']} ({BARAJ_V3_LIGHTS[tb['light']]})",
        f"Orta (4-9s): {tb['mid']} «{_baraj_sentence(baraj_mid(tb['mid']))}»",
        f"Final (9-15s): {tb['final']} «{_baraj_sentence(baraj_final(tb['final']))}»",
        f"İskelet: {tb['iskelet']} (kamera ve düzen sabit; final tekrar önleme)",
        BARAJ_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {BARAJ_MAX_WORDS}) · karakter: {len(text)} (en fazla {BARAJ_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(BARAJ_CHECK)
    return "\n".join(lines)


def baraj_v3_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                         records: list | None = None, rng=None, history_source: str = "bellek",
                         geo: str | None = None) -> dict:
    import core.axes_history as ah
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    label = BARAJ_V3_MODE_LABEL
    if domain not in (None, BARAJ_DOMAIN) or not baraj_is_active(event):
        raise es.StructureError(f"{label} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in BARAJ_GEOS:
        raise es.StructureError(f"{label}: {geo} bu kategoride yok (coğrafya B1-B6)")
    r = rng or random
    hist = div_history(records, BARAJ_EVENT, BARAJ_MOD, "v3")
    if hist is None:
        hist = list(_BARAJ_V3_MEMORY)
    seen = {k: [h.get(k) for h in hist if h.get(k)] for k in ("iskelet", "cografya", "isik", "orta")}
    sk = _div_pick(baraj_v3_skeletons(), seen["iskelet"], DIV_SKELETON_BLOCK, r)
    final = sk.split("|")[2]
    geo_source = "menü" if geo is not None else "rastgele"
    g_id = geo if geo is not None else _div_pick(list(BARAJ_GEOS), seen["cografya"], DIV_GEO_BLOCK, r)
    light = _div_pick(list(BARAJ_V3_LIGHTS), seen["isik"], DIV_LIGHT_BLOCK, r)
    mid = _div_pick(list(BARAJ_MIDS), seen["orta"], BARAJ_MID_BLOCK, r)
    tag = es.beat_tag(mid, final)
    es.remember_beats(BARAJ_EVENT, tag)
    div_remember(_BARAJ_V3_MEMORY, {"iskelet": sk, "cografya": g_id, "isik": light, "orta": mid})
    story = baraj_v3_story(g_id, mid, final)
    tail = baraj_v3_tail(light)
    prompt = baraj_v3_prompt(g_id, mid, final, light)
    g = BARAJ_GEOS[g_id]
    opening = _baraj_sentence(BARAJ_V3_OPENING.format(place=g["place"]))
    mid_text, final_text = _baraj_sentence(baraj_mid(mid)), _baraj_sentence(baraj_final(final))
    plain = " ".join([opening, mid_text, final_text])
    repeat = (f"iskelet (final) kademeli son {DIV_SKELETON_BLOCK} · coğrafya son {DIV_GEO_BLOCK} (yalnız rastgele) · "
              f"ışık son {DIV_LIGHT_BLOCK} · orta son {BARAJ_MID_BLOCK} (geçmiş: {history_source})")
    base_trace = {"pipeline": "creative", "structured": True, "domain": BARAJ_DOMAIN, "event": BARAJ_EVENT,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": g["place"],
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera="sabit (the camera stays fixed on the terrace, never descending); rooftop terrace of a house in the "
               "town, high vantage looking toward the dam",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot="Rooftop terrace of a house in the town (kasabadaki bir evin çatı terası, baraj kadrajın üst yarısında)",
        weather=BARAJ_V3_LIGHTS[light],
        axes={"sürüm": "v3", "coğrafya": f"{g_id} {g['name']} ({geo_source})", "ışık": light, "orta": mid,
              "final": final, "kamera modu": "elde, terasta sabit"},
        repeat=repeat)
    trace = {**trace, "mode": BARAJ_MOD, "surum": "v3", "cografya": g_id, "axes_source": history_source,
             "no_vehicle_axis": True, "no_people_axis": True}
    tb = {"event": BARAJ_EVENT, "surum": "v3", "geo": g_id, "geo_source": geo_source, "mid": mid, "final": final,
          "light": light, "iskelet": sk, "story": story, "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = baraj_v3_lines(tb)
    tb["lines"] = div_append_compare(tb["lines"], records, BARAJ_EVENT, BARAJ_MOD, sk)   # 2 Ara (madde 5)
    axes = {"spot": BARAJ_SPOT, "view": None, "light": None, "vehicle": None, "people": None, "beats": tag,
            "mod": BARAJ_MOD, "surum": "v3", "kategori": BARAJ_NOTION_CATEGORY, "olay": BARAJ_NOTION_EVENT,
            "cografya": g_id, "cografya_kaynak": geo_source, "orta": mid, "final": final, "isik": light,
            "kamera": BARAJ_V3_CAMERA, "duzen": BARAJ_V3_LAYOUT, "iskelet": sk}
    axes_json = ah.axes_json(BARAJ_EVENT, axes, {"cografya": []})
    structure = {BARAJ_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": None, "kadraj": "teras",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = baraj_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{label} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{BARAJ_DOMAIN}|none|{BARAJ_EVENT.lower()}|{BARAJ_SPOT}##{tag}|{SKELETON_CAMERA}"
    return {"domain": BARAJ_DOMAIN, "event": BARAJ_EVENT, "ship": None, "spot": BARAJ_SPOT, "story": story,
            "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo, "trace": trace,
            "structure": structure, "axes_json": axes_json, "notion_event": BARAJ_NOTION_EVENT}


def baraj_v3_issues(tb: dict, info: dict) -> list[str]:
    if tb.get("geo") not in BARAJ_GEOS:
        return [f"coğrafya B1-B6 değil ({tb.get('geo')})"]
    if tb.get("mid") not in BARAJ_MIDS or tb.get("final") not in BARAJ_FINALS or tb.get("light") not in BARAJ_V3_LIGHTS:
        return ["orta/final/ışık aktif seçenek değil"]
    key = (tb["geo"], tb["mid"], tb["final"])
    out = []
    if info.get("style_suffix") != baraj_v3_tail(tb["light"]):
        out.append("stil eki Baraj v3 kalıbı değil")
    if info.get("story") != baraj_v3_story(*key):
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != baraj_v3_prompt(*key, tb["light"]):
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    for need in BARAJ_V3_REQUIRED:
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [k for k, v in BARAJ_GEOS.items() if v["place"] in text]
    if places != [tb["geo"]]:
        out.append(f"yer metni seçilen coğrafya değil ({tb['geo']}: {places})")
    body = low.replace(BARAJ_STYLE.lower(), " ")
    for bad in BARAJ_FORBIDDEN:
        if bad in body:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > BARAJ_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {BARAJ_MAX_WORDS})")
    if len(text) > BARAJ_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {BARAJ_MAX_CHARS})")
    return out


# ── 💧 Baraj v4 (2 Ara 2026, Bahadır): kamera noktası + iskelet anahtarı ─────────────────────────────────────────────
# v3 metni aynen; stil ekinin kamera cümlesinde YALNIZ konum ifadesi değişir: K1 v3 noktası (bayt bayt aynı), K2
# kasabanın üstündeki yamaç yolu, K3 kasabanın ucunda nehir kenarındaki binanın en üst katı. Kilit ifadeleri (the camera
# stays fixed, never descending, one continuous shot, no zoom, no cuts) aynen; K2/K3'te teras kelimeleri noktaya
# uyarlanır ("terrace railing" → "roadside railing" / "window frame"). Açılıştaki "fills the upper half of the frame"
# üç noktada aynen. İskelet = (K, M, F) son 5 + 27 Kas paylaşılan üretim tohumu (İsviçre, K1, M2, F3); coğrafya son 3,
# ışık son 1 (v3 + v4 kayıtları). v3 config "baraj_surum": "v3" ile bayt bayt aynı.
BARAJ_V4_MODE_LABEL = "Baraj · kod hikâye (v4)"
BARAJ_V4_VERSION_LINE = "Sürüm: baraj v4 (v3 + kamera noktası K1-K3, iskelet K|M|F son 5)"
BARAJ_V4_CAMERAS = {
    "K1": {"desc": "kasabadaki bir evin çatı terası (v3 noktası)", "kadraj": "teras",
           "axes_spot": BARAJ_SPOT,
           "spot": "the rooftop terrace of a house in the town, high vantage looking toward the dam",
           "fixed": "on the terrace", "frame": "terrace railing", "line": BARAJ_CAMERA_LINE},
    "K2": {"desc": "kasabanın üstündeki yamaç yolu, çatıların üzerinden baraja", "kadraj": "tepe",
           "axes_spot": "hillside road above the town",
           "spot": "a hillside road above the town, looking across the rooftops toward the dam",
           "fixed": "at the roadside railing", "frame": "roadside railing",
           "line": ("Kamera: kasabanın üstündeki yamaç yolu, çatıların üzerinden baraja bakar, sabit, hiç inmez, baraj "
                    "hep kadrajın üst yarısında, yol korkuluğunun köşesi ön planda")},
    "K3": {"desc": "kasabanın ucunda nehir kenarındaki binanın en üst katı, vadiden yukarı baraja", "kadraj": "pencere",
           "axes_spot": "top floor of a building beside the river",
           "spot": "the top floor of a building beside the river at the edge of town, looking up the valley toward "
                   "the dam",
           "fixed": "at the window frame", "frame": "window frame",
           "line": ("Kamera: kasabanın ucunda nehir kenarındaki binanın en üst katı, vadiden yukarı baraja bakar, sabit, "
                    "hiç inmez, baraj hep kadrajın üst yarısında, pencere çerçevesinin köşesi ön planda")},
}
# v3 stil ekindeki üç konum yuvası (her biri tam bir kez geçer)
_BARAJ_V4_SLOT_SPOT = "the rooftop terrace of a house in the town, high vantage looking toward the dam"
_BARAJ_V4_SLOT_FIXED = "the camera stays fixed on the terrace"
_BARAJ_V4_SLOT_FRAME = "a corner of the terrace railing"
_BARAJ_V4_CAMERA_REQUIRED = ("rooftop terrace of a house in the town", "the camera stays fixed on the terrace",
                             "corner of the terrace railing")
BARAJ_V4_FORBIDDEN_MOVED = ("terrace", "balcony")   # K2/K3: eski konuma ait kelime kalmaz
BARAJ_V4_SEED = [{"iskelet": "K1|M2|F3", "cografya": "B1", "date": "2026-11-27"}]   # 27 Kas paylaşılan üretim
BARAJ_V4_CONFIRM_DESC = ("Kasabanın arkasında dev beton baraj ilk kareden kadrajın üst yarısını kaplar ve ilk karede "
                         "duvarının bir bölümü yarılır, köpüklü taşkın suyu duvar gibi çıkar; aşağıdaki sokakta insanlar "
                         "park halindeki arabaların yanından koşar. Orta ve final v3 ile aynı. Kamera üç noktadan birinde "
                         "sabit: K1 kasabadaki bir evin çatı terası, K2 kasabanın üstündeki yamaç yolu, K3 nehir "
                         "kenarındaki binanın en üst katı. İskelet (kamera, orta, final) son 5 üretimde tekrar etmez. "
                         "Patlama yok, ateş yok.")
BARAJ_V4_CAMERA_MENU_LINE = "Kamera: K1 çatı terası / K2 yamaç yolu / K3 nehir kenarı binanın en üst katı (sabit, hiç inmez)"
assert BARAJ_CHECK.count("kamera terasta sabit mi") == 1
BARAJ_V4_CHECK = BARAJ_CHECK.replace("kamera terasta sabit mi", "kamera seçilen noktada sabit mi")
_BARAJ_V4_MEMORY: list = []


def baraj_v4_style(camera: str) -> str:
    """v3 stil eki (BARAJ_STYLE, baştaki boşluk dahil); yalnız üç konum yuvası değişir. K1 = v3 bayt bayt."""
    if camera not in BARAJ_V4_CAMERAS:
        raise es.StructureError(f"{BARAJ_V4_MODE_LABEL}: {camera} bu kategoride yok (kamera K1-K3)")
    c = BARAJ_V4_CAMERAS[camera]
    s = BARAJ_STYLE
    for old, new in ((_BARAJ_V4_SLOT_SPOT, c["spot"]), (_BARAJ_V4_SLOT_FIXED, "the camera stays fixed " + c["fixed"]),
                     (_BARAJ_V4_SLOT_FRAME, "a corner of the " + c["frame"])):
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    return s


def baraj_v4_required(camera: str) -> tuple:
    c = BARAJ_V4_CAMERAS[camera]
    return (tuple(x for x in BARAJ_V3_REQUIRED if x not in _BARAJ_V4_CAMERA_REQUIRED)
            + (c["spot"], "the camera stays fixed " + c["fixed"], "corner of the " + c["frame"]))


def baraj_v4_skeletons() -> list[str]:
    return [div_skeleton_key(k, m, f) for k in BARAJ_V4_CAMERAS for m in BARAJ_MIDS for f in BARAJ_FINALS]


def baraj_v4_tail(camera: str, light: str) -> str:
    return BARAJ_V3_LIGHTS[light] + baraj_v4_style(camera)


def baraj_v4_prompt(geo: str, camera: str, mid: str, final: str, light: str) -> str:
    return baraj_v3_story(geo, mid, final) + " " + baraj_v4_tail(camera, light)


def baraj_v4_combos():
    for g in BARAJ_GEOS:
        for sk in baraj_v4_skeletons():
            k, m, f = sk.split("|")
            for li in BARAJ_V3_LIGHTS:
                yield (g, k, m, f, li), baraj_v4_prompt(g, k, m, f, li)


def baraj_v4_history(records: list | None) -> list[dict] | None:
    """Notion "Eksenler" (eskiden yeniye, iptaller dahil): v3 + v4 kayıtlarının coğrafya / ışığı, yalnız v4'ün iskeleti.
    None = okunamadı."""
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
        if (isinstance(axes, dict) and data.get("event") == BARAJ_EVENT and axes.get("mod") == BARAJ_MOD
                and axes.get("surum") in ("v3", "v4")):
            out.append({"iskelet": axes.get("iskelet") if axes.get("surum") == "v4" else None,
                        "cografya": axes.get("cografya"), "isik": axes.get("isik")})
    return out


def baraj_v4_prev_done(records: list | None):
    """Onay: Baraj'ın son TAMAMLANAN üretimi (iskelet, tarih). v1-v3 kaydı K1 noktasıdır: K1|orta|final.
    None = Notion okunamadı; ("", "") = tamamlanan yok."""
    import json
    if records is None:
        return None
    for rec in reversed(records):
        if not ((rec or {}).get("status") or "").startswith("✅ Tamamlandı"):
            continue
        try:
            data = json.loads((rec or {}).get("eksenler") or "")
        except (TypeError, ValueError, AttributeError):
            continue
        axes = data.get("axes") if isinstance(data, dict) else None
        if not isinstance(axes, dict) or data.get("event") != BARAJ_EVENT or axes.get("mod") != BARAJ_MOD:
            continue
        if axes.get("surum") == "v4" and axes.get("iskelet"):
            key = axes["iskelet"]
        elif axes.get("orta") and axes.get("final"):
            key = div_skeleton_key("K1", axes["orta"], axes["final"])
        else:
            key = f"{axes.get('surum') or '?'}: iskelet yok"
        return key, rec.get("date") or ""
    return "", ""


def baraj_v4_compare_lines(records: list | None, key: str) -> list[str]:
    from core.marina_axes import skeleton_compare_lines
    prev = baraj_v4_prev_done(records)
    if prev is None or prev == ("", ""):   # okunamadı / tamamlanan yok: 27 Kas tohumu (bilinen son tamamlanan)
        prev = (BARAJ_V4_SEED[-1]["iskelet"], BARAJ_V4_SEED[-1]["date"])
    return skeleton_compare_lines(prev, key)


def baraj_v4_lines(tb: dict) -> str:
    text = tb["prompt"]
    g = BARAJ_GEOS[tb["geo"]]
    c = BARAJ_V4_CAMERAS[tb["camera"]]
    lines = [
        f"Mod: {BARAJ_V4_MODE_LABEL}",
        BARAJ_V4_VERSION_LINE,
        f"Coğrafya: {tb['geo']} {g['name']} «{g['place']}» ({tb['geo_source']})",
        f"Kamera noktası: {tb['camera']} ({c['desc']}), sabit",
        f"Işık: {tb['light']} ({BARAJ_V3_LIGHTS[tb['light']]})",
        f"Orta (4-9s): {tb['mid']} «{_baraj_sentence(baraj_mid(tb['mid']))}»",
        f"Final (9-15s): {tb['final']} «{_baraj_sentence(baraj_final(tb['final']))}»",
        f"İskelet: {tb['iskelet']} (kamera|orta|final, son {DIV_SKELETON_BLOCK} üretimde tekrar etmez)",
        c["line"],
        f"Kelime: {len(text.split())} (en fazla {BARAJ_MAX_WORDS}) · karakter: {len(text)} (en fazla {BARAJ_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines += tb.get("compare_lines") or []
    lines.append(BARAJ_V4_CHECK)
    return "\n".join(lines)


def baraj_v4_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                         records: list | None = None, rng=None, history_source: str = "bellek",
                         geo: str | None = None) -> dict:
    import core.axes_history as ah
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    label = BARAJ_V4_MODE_LABEL
    if domain not in (None, BARAJ_DOMAIN) or not baraj_is_active(event):
        raise es.StructureError(f"{label} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in BARAJ_GEOS:
        raise es.StructureError(f"{label}: {geo} bu kategoride yok (coğrafya B1-B6)")
    r = rng or random
    hist = baraj_v4_history(records)
    if hist is None:
        hist = list(_BARAJ_V4_MEMORY)
    seen = {k: [s[k] for s in BARAJ_V4_SEED if s.get(k)] + [h.get(k) for h in hist if h.get(k)]
            for k in ("iskelet", "cografya", "isik")}
    sk = _div_pick(baraj_v4_skeletons(), seen["iskelet"], DIV_SKELETON_BLOCK, r)
    camera, mid, final = sk.split("|")
    geo_source = "menü" if geo is not None else "rastgele"
    g_id = geo if geo is not None else _div_pick(list(BARAJ_GEOS), seen["cografya"], DIV_GEO_BLOCK, r)
    light = _div_pick(list(BARAJ_V3_LIGHTS), seen["isik"], DIV_LIGHT_BLOCK, r)
    tag = es.beat_tag(mid, final)
    es.remember_beats(BARAJ_EVENT, tag)
    div_remember(_BARAJ_V4_MEMORY, {"iskelet": sk, "cografya": g_id, "isik": light})
    c = BARAJ_V4_CAMERAS[camera]
    story = baraj_v3_story(g_id, mid, final)
    tail = baraj_v4_tail(camera, light)
    prompt = baraj_v4_prompt(g_id, camera, mid, final, light)
    g = BARAJ_GEOS[g_id]
    opening = _baraj_sentence(BARAJ_V3_OPENING.format(place=g["place"]))
    mid_text, final_text = _baraj_sentence(baraj_mid(mid)), _baraj_sentence(baraj_final(final))
    plain = " ".join([opening, mid_text, final_text])
    repeat = (f"iskelet (kamera|orta|final) son {DIV_SKELETON_BLOCK} (27 Kas tohumu K1|M2|F3) · coğrafya son "
              f"{DIV_GEO_BLOCK} (yalnız rastgele) · ışık son {DIV_LIGHT_BLOCK} (geçmiş: {history_source})")
    base_trace = {"pipeline": "creative", "structured": True, "domain": BARAJ_DOMAIN, "event": BARAJ_EVENT,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": g["place"],
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera=f"{camera} sabit (the camera stays fixed {c['fixed']}, never descending); {c['spot']}",
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot=f"{c['axes_spot']} ({c['desc']}, baraj kadrajın üst yarısında)",
        weather=BARAJ_V3_LIGHTS[light],
        axes={"sürüm": "v4", "coğrafya": f"{g_id} {g['name']} ({geo_source})", "kamera noktası": camera,
              "ışık": light, "orta": mid, "final": final, "kamera modu": "elde, sabit"},
        repeat=repeat)
    trace = {**trace, "mode": BARAJ_MOD, "surum": "v4", "cografya": g_id, "axes_source": history_source,
             "no_vehicle_axis": True, "no_people_axis": True}
    tb = {"event": BARAJ_EVENT, "surum": "v4", "geo": g_id, "geo_source": geo_source, "camera": camera, "mid": mid,
          "final": final, "light": light, "iskelet": sk, "story": story, "suffix": tail, "prompt": prompt,
          "axes_line": axes_line, "compare_lines": baraj_v4_compare_lines(records, sk)}
    tb["lines"] = baraj_v4_lines(tb)
    axes = {"spot": c["axes_spot"], "view": None, "light": None, "vehicle": None, "people": None, "beats": tag,
            "mod": BARAJ_MOD, "surum": "v4", "kategori": BARAJ_NOTION_CATEGORY, "olay": BARAJ_NOTION_EVENT,
            "cografya": g_id, "cografya_kaynak": geo_source, "orta": mid, "final": final, "isik": light,
            "kamera": camera, "iskelet": sk}
    axes_json = ah.axes_json(BARAJ_EVENT, axes, {"cografya": []})
    structure = {BARAJ_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": None, "kadraj": c["kadraj"],
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = baraj_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{label} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{BARAJ_DOMAIN}|none|{BARAJ_EVENT.lower()}|{BARAJ_SPOT}##{tag}|{SKELETON_CAMERA}"
    return {"domain": BARAJ_DOMAIN, "event": BARAJ_EVENT, "ship": None, "spot": BARAJ_SPOT, "story": story,
            "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo, "trace": trace,
            "structure": structure, "axes_json": axes_json, "notion_event": BARAJ_NOTION_EVENT}


def baraj_v4_issues(tb: dict, info: dict) -> list[str]:
    if tb.get("geo") not in BARAJ_GEOS:
        return [f"coğrafya B1-B6 değil ({tb.get('geo')})"]
    if (tb.get("camera") not in BARAJ_V4_CAMERAS or tb.get("mid") not in BARAJ_MIDS
            or tb.get("final") not in BARAJ_FINALS or tb.get("light") not in BARAJ_V3_LIGHTS):
        return ["kamera/orta/final/ışık aktif seçenek değil"]
    cam = tb["camera"]
    out = []
    if tb.get("iskelet") != div_skeleton_key(cam, tb["mid"], tb["final"]):
        out.append("iskelet anahtarı eksenlerle aynı değil")
    if info.get("style_suffix") != baraj_v4_tail(cam, tb["light"]):
        out.append("stil eki Baraj v4 kalıbı değil")
    if info.get("story") != baraj_v3_story(tb["geo"], tb["mid"], tb["final"]):
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != baraj_v4_prompt(tb["geo"], cam, tb["mid"], tb["final"], tb["light"]):
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    for need in baraj_v4_required(cam):
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [k for k, v in BARAJ_GEOS.items() if v["place"] in text]
    if places != [tb["geo"]]:
        out.append(f"yer metni seçilen coğrafya değil ({tb['geo']}: {places})")
    body = low.replace(baraj_v4_style(cam).lower(), " ")
    for bad in BARAJ_FORBIDDEN:
        if bad in body:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    if cam != "K1":
        for bad in BARAJ_V4_FORBIDDEN_MOVED:
            if bad in low:
                out.append(f"{cam}: eski kamera noktasına ait kelime var: {bad}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > BARAJ_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {BARAJ_MAX_WORDS})")
    if len(text) > BARAJ_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {BARAJ_MAX_CHARS})")
    return out

# ── 🌪️ ⭐ Hit kopyası (hortum) (1 Ara 2026, Bahadır): YENİ MOD ──────────────────────────────────────────────────────
# Kaynak: 1 Kas 2026 paylaşılan liman kasabası hortum hiti (kanal rekoru). Üretim 31 Eki 2026 09:52 UTC (Notion
# 40ad048d-625e-8132-8cc5-fbae325422af, "Tornado making landfall", C1+E1, pickup truck); Kie'ye giden prompt
# dashboard_data/notion_runs.json "prompt" alanından BİREBİR (HIT_KOPYA_HORTUM_HIT_PROMPT). Hit metni aynen kalır,
# yalnız eksenler: coğrafya G1-G6 ("Setting: ..." cümlesinin içeriği; hit'in kendi coğrafyası bu modda yok), kamera
# noktası K1 (hit: açık üst kat penceresi) / K2 (limanın karşı köşesinden yüksek çatı), ışık L1-L4 (stil ekinin önünde
# tek cümle), final F1 (hit'in kendi finali, birebir) / F2 / F3. Düzen ekseni yok (S0). GPT yok, normal hat yok.
# "Hortum karaya vurur" normal yolu ve ⭐ Hit kalıbı · Yaklaşma (hortum) değişmez.
HIT_KOPYA_HORTUM_MOD = "hit_kopya_hortum"
HIT_KOPYA_HORTUM_MODE_LABEL = "⭐ Hit kopyası (hortum)"
HIT_KOPYA_HORTUM_BUTTON = "⭐ Hit kopyası (hortum)"
HIT_KOPYA_HORTUM_EVENTS = (es.LANDFALL,)
HIT_KOPYA_HORTUM_DOMAIN = "coastal_tornado_landfall"
HIT_KOPYA_HORTUM_SURUM = "v1"
HIT_KOPYA_HORTUM_SOURCE = "Kaynak: 31 Eki 2026 09:52 UTC üretimi (1 Kas paylaşımı, liman kasabası hortum hiti), birebir"
HIT_KOPYA_HORTUM_SPOT = "open upper-floor window across from a residential coastal street"
HIT_KOPYA_HORTUM_MAX_WORDS = 230
HIT_KOPYA_HORTUM_MAX_CHARS = 1400
HIT_KOPYA_HORTUM_HIT_PROMPT = (
    "0-4s: The tornado makes landfall, crosses the seafront road and flips a parked car onto its side. Five people run "
    "away from the tornado. 4-9s: The tornado shoves the pickup truck sideways, crashing it into the stone quay's far "
    "curb. 9-15s: It tears the roof from a nearby waterfront building, scattering debris across the quay. Handheld "
    "footage filmed through an open upper-floor window across from a residential coastal street, high vantage; slight "
    "hand shake, the camera stays fixed, tilting only slightly, never descending, the tornado always in frame, the open "
    "window frame at one side; one continuous shot, no zoom, no cuts, no person or face close to the camera. Setting: a "
    "harbor town of colorful terraced houses along a stone quay with small sailboats. All people are ordinary civilians "
    "in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow "
    "motion, people run at full speed.")
_HKH_TAIL_START = "Handheld footage filmed through"
_HKH_HIT_FINAL = "It tears the roof from a nearby waterfront building, scattering debris across the quay."
_HKH_HIT_CAMERA = ("filmed through an open upper-floor window across from a residential coastal street, high vantage; "
                   "slight hand shake, the camera stays fixed, tilting only slightly, never descending, the tornado "
                   "always in frame, the open window frame at one side;")
_HKH_HIT_SETTING = "a harbor town of colorful terraced houses along a stone quay with small sailboats"
HIT_KOPYA_HORTUM = {
    "geos": {
        "G1": {"name": "Norveç", "place": "a Norwegian fishing harbor of red wooden boathouses and white houses, small "
                                          "cars, wide quay road"},
        "G2": {"name": "Maine (ABD)", "place": "a Maine lobster harbor of gray shingle houses, lobster boats and "
                                                "pickups, wide quay road"},
        "G3": {"name": "Hırvatistan", "place": "a Croatian stone harbor of stone houses with red roofs and small "
                                                "motorboats, wide quay road"},
        "G4": {"name": "Portekiz", "place": "a Portuguese fishing harbor of white houses with blue trim and colorful "
                                             "fishing boats, wide quay road"},
        "G5": {"name": "Avustralya", "place": "an Australian harbor town of weatherboard houses with tin roofs and "
                                               "utes, wide quay road"},
        "G6": {"name": "Şili", "place": "a Chilean harbor of colorful wooden houses and fishing boats, pickup trucks, "
                                         "wide quay road"},
    },
    "cameras": {
        "K1": {"desc": "hit noktası (açık üst kat penceresi)", "text": _HKH_HIT_CAMERA},
        "K2": {"desc": "limanın karşı köşesinden yüksek çatı",
               "text": ("filmed from a high rooftop on the opposite corner of the harbor, high vantage; slight hand "
                        "shake, the camera stays fixed, tilting only slightly, never descending, the tornado always in "
                        "frame, the rooftop railing at one side;")},
    },
    "lights": {"L1": "Overcast light.", "L2": "Midday sun.", "L3": "Late afternoon golden light.", "L4": "Rain squall."},
    "finals": {
        "F1": _HKH_HIT_FINAL,   # hit'in kendi finali, birebir
        "F2": "The tornado tears the roofs off a row of harbor-front houses and their walls collapse.",
        "F3": "The tornado crosses the quay and smashes the moored boats against each other.",
    },
    "layout": "S0",
}
HIT_KOPYA_HORTUM_GEO_KEY = "hit_kopya_hortum_geo"   # config: menüden seçilen G (yoksa 🎲 Rastgele)
HIT_KOPYA_HORTUM_WARNING = ("⚠️ Hit karşılaştırması: hortum ilk karede karaya çıkıp park halindeki arabayı deviriyor mu, "
                            "kamera sabit ve yüksek mi, liman/rıhtım geniş görünüyor mu?")
HIT_KOPYA_HORTUM_CONFIRM_DESC = ("1 Kasım liman kasabası hortum hitinin Kie prompt'u birebir: hortum karaya çıkar, sahil "
                                 "yolunu geçip park halindeki arabayı devirir, pickup yana itilip rıhtım kenarına "
                                 "çarpar. Eksenler: coğrafya (G1-G6), kamera noktası (pencere / karşı köşe çatısı), "
                                 "ışık (L1-L4), final (çatı sökülür / sıra evler çöker / bağlı tekneler çarpışır). "
                                 "İskelet son 5 üretimde tekrar etmez. Hikâye için GPT çağrılmaz.")
_HKH = HIT_KOPYA_HORTUM
_HKH_MEMORY: list = []


def hit_kopya_hortum_is_active(event: str | None) -> bool:
    return event in HIT_KOPYA_HORTUM_EVENTS


def hit_kopya_hortum_skeletons() -> list[str]:
    return [div_skeleton_key(k, _HKH["layout"], f) for k in _HKH["cameras"] for f in _HKH["finals"]]


def _hkh_split() -> tuple[str, str]:
    p = HIT_KOPYA_HORTUM_HIT_PROMPT
    i = p.index(" " + _HKH_TAIL_START)
    return p[:i], p[i + 1:]


def hit_kopya_hortum_story(final: str) -> str:
    story, _ = _hkh_split()
    assert story.count(_HKH_HIT_FINAL) == 1
    return story.replace(_HKH_HIT_FINAL, _HKH["finals"][final])


def hit_kopya_hortum_tail(geo: str, camera: str, light: str) -> str:
    _, tail = _hkh_split()
    assert tail.count(_HKH_HIT_CAMERA) == 1 and tail.count(_HKH_HIT_SETTING) == 1
    tail = tail.replace(_HKH_HIT_CAMERA, _HKH["cameras"][camera]["text"]).replace(
        _HKH_HIT_SETTING, _HKH["geos"][geo]["place"])
    return _HKH["lights"][light] + " " + tail


def hit_kopya_hortum_prompt(geo: str, camera: str, final: str, light: str) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(hit_kopya_hortum_story(final), hit_kopya_hortum_tail(geo, camera, light))


def hit_kopya_hortum_combos():
    for sk in hit_kopya_hortum_skeletons():
        k, _, f = sk.split("|")
        for g in _HKH["geos"]:
            for li in _HKH["lights"]:
                yield (g, k, f, li), hit_kopya_hortum_prompt(g, k, f, li)


def hit_kopya_hortum_lines(tb: dict) -> str:
    text = tb["prompt"]
    g = _HKH["geos"][tb["geo"]]
    lines = [
        f"Mod: {HIT_KOPYA_HORTUM_MODE_LABEL}",
        f"Sürüm: hit_hortum {HIT_KOPYA_HORTUM_SURUM} (1 Kas hit prompt'u birebir + çeşitlilik eksenleri)",
        f"Coğrafya: {tb['geo']} {g['name']} «{g['place']}» ({tb['geo_source']})",
        f"Kamera noktası: {tb['camera']} ({_HKH['cameras'][tb['camera']]['desc']}), sabit",
        f"Işık: {tb['light']} ({_HKH['lights'][tb['light']]})",
        f"Final (9-15s): {tb['final']} «{_HKH['finals'][tb['final']]}»",
        f"İskelet: {tb['iskelet']} (son {DIV_SKELETON_BLOCK} üretimde tekrar etmez)",
        HIT_KOPYA_HORTUM_SOURCE,
        f"Kelime: {len(text.split())} (en fazla {HIT_KOPYA_HORTUM_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {HIT_KOPYA_HORTUM_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(HIT_KOPYA_HORTUM_WARNING)
    return "\n".join(lines)


def hit_kopya_hortum_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                                 records: list | None = None, rng=None, history_source: str = "bellek",
                                 geo: str | None = None, surum: str | None = None) -> dict:
    """⭐ Hit kopyası (hortum) sahnesi: GPT yok, normal hat yok. geo = menüden seçilen G (None = 🎲 Rastgele).
    3 Ara 2026: surum None = aktif (v2); "v1" = 1 Ara kalıbı bayt bayt (config "hit_kopya_hortum_surum": "v1")."""
    if hit_kopya_hortum_surum(surum) == "v2":
        return hit_kopya_hortum_v2_build_scene(domain, event, history, records, rng, history_source, geo)
    import core.axes_history as ah
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    label = HIT_KOPYA_HORTUM_MODE_LABEL
    if domain not in (None, HIT_KOPYA_HORTUM_DOMAIN) or not hit_kopya_hortum_is_active(event):
        raise es.StructureError(f"{label} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in _HKH["geos"]:
        raise es.StructureError(f"{label}: coğrafya bu modda yok ({geo})")
    r = rng or random
    hist = div_history(records, es.LANDFALL, HIT_KOPYA_HORTUM_MOD, HIT_KOPYA_HORTUM_SURUM)
    if hist is None:
        hist = list(_HKH_MEMORY)
    seen = {k: [h.get(k) for h in hist if h.get(k)] for k in ("iskelet", "cografya", "isik")}
    sk = _div_pick(hit_kopya_hortum_skeletons(), seen["iskelet"], DIV_SKELETON_BLOCK, r)
    camera, layout, final = sk.split("|")
    geo_source = "menü" if geo is not None else "rastgele"
    g = geo if geo is not None else _div_pick(list(_HKH["geos"]), seen["cografya"], DIV_GEO_BLOCK, r)
    light = _div_pick(list(_HKH["lights"]), seen["isik"], DIV_LIGHT_BLOCK, r)
    div_remember(_HKH_MEMORY, {"iskelet": sk, "cografya": g, "isik": light})
    story = hit_kopya_hortum_story(final)
    tail = hit_kopya_hortum_tail(g, camera, light)
    prompt = hit_kopya_hortum_prompt(g, camera, final, light)
    a, b, c = es.SLICE_LABELS
    opening = story.split(f" {b}: ")[0][len(f"{a}: "):].strip()
    mid_text = story.split(f"{b}: ")[1].split(f" {c}: ")[0]
    final_text = story.split(f"{c}: ")[1]
    plain = " ".join([opening, mid_text, final_text])
    repeat = (f"iskelet kademeli son {DIV_SKELETON_BLOCK} · coğrafya son {DIV_GEO_BLOCK} (yalnız rastgele) · ışık son "
              f"{DIV_LIGHT_BLOCK} (geçmiş: {history_source})")
    base_trace = {"pipeline": "creative", "structured": True, "domain": HIT_KOPYA_HORTUM_DOMAIN, "event": es.LANDFALL,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None,
                  "place": _HKH["geos"][g]["place"], "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera=f"hit kamerası (the camera stays fixed); {_HKH['cameras'][camera]['desc']}, high vantage",
        opening=opening, mid=("C1", mid_text), final=(final, final_text), plain=plain, vehicle="pickup truck",
        spot=_HKH["cameras"][camera]["desc"], weather=_HKH["lights"][light],
        axes={"sürüm": HIT_KOPYA_HORTUM_SURUM, "coğrafya": f"{g} {_HKH['geos'][g]['name']} ({geo_source})",
              "kamera noktası": camera, "ışık": light, "final": final, "kamera modu": "elde, sabit (hit)"},
        repeat=repeat)
    trace = {**trace, "mode": HIT_KOPYA_HORTUM_MOD, "surum": HIT_KOPYA_HORTUM_SURUM, "cografya": g,
             "axes_source": history_source, "no_people_axis": True}
    tb = {"event": es.LANDFALL, "surum": HIT_KOPYA_HORTUM_SURUM, "geo": g, "geo_source": geo_source,
          "camera": camera, "light": light, "final": final, "iskelet": sk, "story": story, "suffix": tail,
          "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = hit_kopya_hortum_lines(tb)
    tb["lines"] = div_append_compare(tb["lines"], records, es.LANDFALL, HIT_KOPYA_HORTUM_MOD, sk)   # 2 Ara (madde 5)
    axes = {"spot": HIT_KOPYA_HORTUM_SPOT, "view": None, "light": None, "vehicle": "pickup truck", "people": 5,
            "beats": f"HKH:{final}", "mod": HIT_KOPYA_HORTUM_MOD, "surum": HIT_KOPYA_HORTUM_SURUM, "cografya": g,
            "cografya_kaynak": geo_source, "kamera": camera, "duzen": layout, "final": final, "isik": light,
            "iskelet": sk}
    axes_json = ah.axes_json(es.LANDFALL, axes, {"cografya": []})
    structure = {HIT_KOPYA_HORTUM_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": 5, "kadraj": "pencere",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = hit_kopya_hortum_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{label} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{HIT_KOPYA_HORTUM_DOMAIN}|none|{es.LANDFALL.lower()}|{HIT_KOPYA_HORTUM_SPOT}##HKH:{final}|"
             f"{SKELETON_CAMERA}")
    return {"domain": HIT_KOPYA_HORTUM_DOMAIN, "event": es.LANDFALL, "ship": None, "spot": HIT_KOPYA_HORTUM_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


def hit_kopya_hortum_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin hit kalıbıyla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure[HIT_KOPYA_HORTUM_MOD]
    if tb.get("surum") == "v2":   # 3 Ara 2026
        return hit_kopya_hortum_v2_issues(structure, info)
    for part, key in (("geos", "geo"), ("cameras", "camera"), ("lights", "light"), ("finals", "final")):
        if tb.get(key) not in _HKH[part]:
            return [f"{key} geçersiz ({tb.get(key)})"]
    out = []
    if info.get("style_suffix") != hit_kopya_hortum_tail(tb["geo"], tb["camera"], tb["light"]):
        out.append("stil eki hit kalıbı değil")
    if info.get("story") != hit_kopya_hortum_story(tb["final"]):
        out.append("hikâye hit kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != hit_kopya_hortum_prompt(tb["geo"], tb["camera"], tb["final"], tb["light"]):
        out.append("prompt hit kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    for need in ("The tornado makes landfall, crosses the seafront road and flips a parked car onto its side.",
                 "The tornado shoves the pickup truck sideways", "the camera stays fixed", "high vantage",
                 "Setting: " + _HKH["geos"][tb["geo"]]["place"] + "."):
        if need not in text:
            out.append(f'"{need}" eksik')
    if _HKH_HIT_SETTING in text:
        out.append("hit'in kendi coğrafyası bu modda yok")
    out += div_geo_issues(_HKH["geos"][tb["geo"]]["place"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HIT_KOPYA_HORTUM_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HIT_KOPYA_HORTUM_MAX_WORDS})")
    if len(text) > HIT_KOPYA_HORTUM_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HIT_KOPYA_HORTUM_MAX_CHARS})")
    return out


# ── 🌪️ ⭐ Hit kopyası (hortum) v2 (3 Ara 2026, Bahadır; madde 3) ───────────────────────────────────────────────────
# v1 (1 Ara, hit prompt'u birebir) PASİF: config "hit_kopya_hortum_surum": "v1" ile bayt bayt aynı (fixture kilidi).
# v2 = v1 + şu değişiklikler (metinler talimattan birebir):
#   a) açılış: "...crosses the seafront road and flips a parked car onto its side." -> "...and crosses the seafront road
#      in a wall of spray and debris." (araç kuralı: sebepsiz devrilen araç yok)
#   b) orta C1 (hit'in "shoves the pickup truck sideways") PASİF, yerine C2 (ilk liman evinin ön duvarı patlar)
#   c) kamera cümlesinde (K1, K2) "the tornado always in frame" -> "the camera never pans, turns or follows"
#   d) ışık L2 (Midday sun.), L3 (Late afternoon golden light.) bu modda PASİF; L5 "Dark storm clouds." yeni. Aktif L1 L4 L5
#   e) araç ekseni yok: prompt'a araç girmez (Notion axes.vehicle None)
# Coğrafya, kamera noktası, final, iskelet (K|S0|F son 5), coğrafya son 3, ışık son 1 v1 ile aynı. Geçmiş yalnız v2.
HIT_KOPYA_HORTUM_AKTIF_SURUM = "v2"
HIT_KOPYA_HORTUM_SURUM_KEY = "hit_kopya_hortum_surum"   # config: "v1" = pasif kalıp
HIT_KOPYA_HORTUM_SURUM_V2 = "v2"
_HKH2_OPENING_HIT = "The tornado makes landfall, crosses the seafront road and flips a parked car onto its side."
_HKH2_OPENING = "The tornado makes landfall and crosses the seafront road in a wall of spray and debris."
_HKH2_MID_HIT = "The tornado shoves the pickup truck sideways, crashing it into the stone quay's far curb."
_HKH2_CAMERA_OLD = "the tornado always in frame"
_HKH2_CAMERA_NEW = "the camera never pans, turns or follows"
HIT_KOPYA_HORTUM_V2 = {
    "geos": _HKH["geos"],
    "cameras": {k: {"desc": v["desc"], "text": v["text"].replace(_HKH2_CAMERA_OLD, _HKH2_CAMERA_NEW)}
                for k, v in _HKH["cameras"].items()},
    "lights": {"L1": _HKH["lights"]["L1"], "L4": _HKH["lights"]["L4"], "L5": "Dark storm clouds."},
    "mids": {"C2": "The tornado slams into the first harbor-front house and its whole front wall bursts apart."},
    "finals": _HKH["finals"],
    "layout": "S0",
}
# v2'de seçilmeyen v1 öğeleri (silinmedi; v1 kalıbında aynen kullanılır)
HIT_KOPYA_HORTUM_V2_PASIF = {"OPENING_V1": _HKH2_OPENING_HIT, "C1": _HKH2_MID_HIT, "L2": _HKH["lights"]["L2"],
                             "L3": _HKH["lights"]["L3"], "CAMERA_V1": _HKH2_CAMERA_OLD}
HIT_KOPYA_HORTUM_VERSION_LINE_V2 = ("Sürüm: hit_hortum v2 (1 Kas hit kalıbı; açılışta araç devrilmez, orta C2 liman evi, "
                                    "kamera dönmez/takip etmez, ışık L1/L4/L5, araç yok)")
HIT_KOPYA_HORTUM_SOURCE_V2 = ("Kaynak: 31 Eki 2026 09:52 UTC üretimi (1 Kas paylaşımı, liman kasabası hortum hiti) kalıbı "
                              "+ 3 Ara değişiklikleri")
HIT_KOPYA_HORTUM_WARNING_V2 = ("⚠️ Hit karşılaştırması: hortum ilk karede karaya çıkıp sahil yolunu su ve enkaz duvarıyla "
                               "geçiyor mu, 4-9s'te ilk liman evinin ön duvarı patlıyor mu, kamera yüksek ve sabit mi "
                               "(dönmüyor, takip etmiyor), liman/rıhtım geniş görünüyor mu?")
HIT_KOPYA_HORTUM_CONFIRM_DESC_V2 = ("1 Kasım liman kasabası hortum hitinin kalıbı (v2): hortum karaya çıkar, sahil yolunu "
                                    "su ve enkaz duvarıyla geçer, ilk liman evinin ön duvarı patlar. Araç yok. Kamera "
                                    "yüksek ve sabit, dönmez, takip etmez. Eksenler: coğrafya (G1-G6), kamera noktası "
                                    "(pencere / karşı köşe çatısı), ışık (L1 bulutlu / L4 sağanak / L5 koyu fırtına "
                                    "bulutları), final (çatı sökülür / sıra evler çöker / bağlı tekneler çarpışır). "
                                    "İskelet son 5 üretimde tekrar etmez. Hikâye için GPT çağrılmaz.")
_HKH2 = HIT_KOPYA_HORTUM_V2
_HKH2_MEMORY: list = []


def hit_kopya_hortum_surum(value: str | None = None) -> str:
    return value if value in ("v1", "v2") else HIT_KOPYA_HORTUM_AKTIF_SURUM


def hit_kopya_hortum_v2_skeletons() -> list[str]:
    return [div_skeleton_key(k, _HKH2["layout"], f) for k in _HKH2["cameras"] for f in _HKH2["finals"]]


def hit_kopya_hortum_v2_story(final: str, mid: str = "C2") -> str:
    story, _ = _hkh_split()
    for old, new in ((_HKH2_OPENING_HIT, _HKH2_OPENING), (_HKH2_MID_HIT, _HKH2["mids"][mid]),
                     (_HKH_HIT_FINAL, _HKH2["finals"][final])):
        assert story.count(old) == 1, old
        story = story.replace(old, new)
    return story


def hit_kopya_hortum_v2_tail(geo: str, camera: str, light: str) -> str:
    _, tail = _hkh_split()
    assert tail.count(_HKH_HIT_CAMERA) == 1 and tail.count(_HKH_HIT_SETTING) == 1
    tail = tail.replace(_HKH_HIT_CAMERA, _HKH2["cameras"][camera]["text"]).replace(
        _HKH_HIT_SETTING, _HKH2["geos"][geo]["place"])
    return _HKH2["lights"][light] + " " + tail


def hit_kopya_hortum_v2_prompt(geo: str, camera: str, final: str, light: str, mid: str = "C2") -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(hit_kopya_hortum_v2_story(final, mid), hit_kopya_hortum_v2_tail(geo, camera, light))


def hit_kopya_hortum_v2_combos():
    for sk in hit_kopya_hortum_v2_skeletons():
        k, _, f = sk.split("|")
        for g in _HKH2["geos"]:
            for li in _HKH2["lights"]:
                for m in _HKH2["mids"]:
                    yield (g, k, f, li, m), hit_kopya_hortum_v2_prompt(g, k, f, li, m)


def hit_kopya_hortum_v2_lines(tb: dict) -> str:
    text = tb["prompt"]
    g = _HKH2["geos"][tb["geo"]]
    lines = [
        f"Mod: {HIT_KOPYA_HORTUM_MODE_LABEL}",
        HIT_KOPYA_HORTUM_VERSION_LINE_V2,
        f"Coğrafya: {tb['geo']} {g['name']} «{g['place']}» ({tb['geo_source']})",
        f"Kamera noktası: {tb['camera']} ({_HKH2['cameras'][tb['camera']]['desc']}), sabit, dönmez, takip etmez",
        f"Işık: {tb['light']} ({_HKH2['lights'][tb['light']]})",
        f"Orta (4-9s): {tb['mid']} «{_HKH2['mids'][tb['mid']]}»",
        f"Final (9-15s): {tb['final']} «{_HKH2['finals'][tb['final']]}»",
        "Araç: yok (bu modda araç ekseni prompt'a girmez)",
        f"İskelet: {tb['iskelet']} (son {DIV_SKELETON_BLOCK} üretimde tekrar etmez)",
        HIT_KOPYA_HORTUM_SOURCE_V2,
        f"Kelime: {len(text.split())} (en fazla {HIT_KOPYA_HORTUM_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {HIT_KOPYA_HORTUM_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(HIT_KOPYA_HORTUM_WARNING_V2)
    return "\n".join(lines)


def hit_kopya_hortum_v2_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                                    records: list | None = None, rng=None, history_source: str = "bellek",
                                    geo: str | None = None) -> dict:
    """⭐ Hit kopyası (hortum) v2 sahnesi (3 Ara 2026): GPT yok, normal hat yok, araç yok."""
    import core.axes_history as ah
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    label = HIT_KOPYA_HORTUM_MODE_LABEL
    surum = HIT_KOPYA_HORTUM_SURUM_V2
    if domain not in (None, HIT_KOPYA_HORTUM_DOMAIN) or not hit_kopya_hortum_is_active(event):
        raise es.StructureError(f"{label} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in _HKH2["geos"]:
        raise es.StructureError(f"{label}: coğrafya bu modda yok ({geo})")
    r = rng or random
    hist = div_history(records, es.LANDFALL, HIT_KOPYA_HORTUM_MOD, surum)
    if hist is None:
        hist = list(_HKH2_MEMORY)
    seen = {k: [h.get(k) for h in hist if h.get(k)] for k in ("iskelet", "cografya", "isik")}
    sk = _div_pick(hit_kopya_hortum_v2_skeletons(), seen["iskelet"], DIV_SKELETON_BLOCK, r)
    camera, layout, final = sk.split("|")
    geo_source = "menü" if geo is not None else "rastgele"
    g = geo if geo is not None else _div_pick(list(_HKH2["geos"]), seen["cografya"], DIV_GEO_BLOCK, r)
    light = _div_pick(list(_HKH2["lights"]), seen["isik"], DIV_LIGHT_BLOCK, r)
    mid = next(iter(_HKH2["mids"]))   # tek orta (C2)
    div_remember(_HKH2_MEMORY, {"iskelet": sk, "cografya": g, "isik": light})
    story = hit_kopya_hortum_v2_story(final, mid)
    tail = hit_kopya_hortum_v2_tail(g, camera, light)
    prompt = hit_kopya_hortum_v2_prompt(g, camera, final, light, mid)
    a, b, c = es.SLICE_LABELS
    opening = story.split(f" {b}: ")[0][len(f"{a}: "):].strip()
    mid_text = story.split(f"{b}: ")[1].split(f" {c}: ")[0]
    final_text = story.split(f"{c}: ")[1]
    plain = " ".join([opening, mid_text, final_text])
    repeat = (f"iskelet kademeli son {DIV_SKELETON_BLOCK} · coğrafya son {DIV_GEO_BLOCK} (yalnız rastgele) · ışık son "
              f"{DIV_LIGHT_BLOCK} (geçmiş: {history_source})")
    base_trace = {"pipeline": "creative", "structured": True, "domain": HIT_KOPYA_HORTUM_DOMAIN, "event": es.LANDFALL,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None,
                  "place": _HKH2["geos"][g]["place"], "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera=(f"hit kamerası (the camera stays fixed, never pans, turns or follows); "
                f"{_HKH2['cameras'][camera]['desc']}, high vantage"),
        opening=opening, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot=_HKH2["cameras"][camera]["desc"], weather=_HKH2["lights"][light],
        axes={"sürüm": surum, "coğrafya": f"{g} {_HKH2['geos'][g]['name']} ({geo_source})",
              "kamera noktası": camera, "ışık": light, "orta": mid, "final": final, "araç": None,
              "kamera modu": "elde, sabit (hit)"},
        repeat=repeat)
    trace = {**trace, "mode": HIT_KOPYA_HORTUM_MOD, "surum": surum, "cografya": g,
             "axes_source": history_source, "no_people_axis": True}
    tb = {"event": es.LANDFALL, "surum": surum, "geo": g, "geo_source": geo_source, "camera": camera,
          "light": light, "mid": mid, "final": final, "iskelet": sk, "story": story, "suffix": tail,
          "prompt": prompt, "axes_line": axes_line}
    tb["lines"] = hit_kopya_hortum_v2_lines(tb)
    tb["lines"] = div_append_compare(tb["lines"], records, es.LANDFALL, HIT_KOPYA_HORTUM_MOD, sk)
    axes = {"spot": HIT_KOPYA_HORTUM_SPOT, "view": None, "light": None, "vehicle": None, "people": 5,
            "beats": f"HKH:{mid}+{final}", "mod": HIT_KOPYA_HORTUM_MOD, "surum": surum, "cografya": g,
            "cografya_kaynak": geo_source, "kamera": camera, "duzen": layout, "orta": mid, "final": final,
            "isik": light, "iskelet": sk}
    axes_json = ah.axes_json(es.LANDFALL, axes, {"cografya": []})
    structure = {HIT_KOPYA_HORTUM_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": 5, "kadraj": "pencere",
                                  "beat_2": donma_caption_beat(mid_text), "beat_3": donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = hit_kopya_hortum_v2_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{label} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{HIT_KOPYA_HORTUM_DOMAIN}|none|{es.LANDFALL.lower()}|{HIT_KOPYA_HORTUM_SPOT}##HKH:{mid}+{final}|"
             f"{SKELETON_CAMERA}")
    return {"domain": HIT_KOPYA_HORTUM_DOMAIN, "event": es.LANDFALL, "ship": None, "spot": HIT_KOPYA_HORTUM_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json}


HIT_KOPYA_HORTUM_V2_FORBIDDEN = (_HKH2_OPENING_HIT, _HKH2_MID_HIT, _HKH2_CAMERA_OLD, "flips a parked car",
                                 "Midday sun.", "Late afternoon golden light.")


def hit_kopya_hortum_v2_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce (v2): metin v2 kalıbıyla koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure[HIT_KOPYA_HORTUM_MOD]
    for part, key in (("geos", "geo"), ("cameras", "camera"), ("lights", "light"), ("mids", "mid"),
                      ("finals", "final")):
        if tb.get(key) not in _HKH2[part]:
            return [f"{key} geçersiz ({tb.get(key)})"]
    out = []
    if info.get("style_suffix") != hit_kopya_hortum_v2_tail(tb["geo"], tb["camera"], tb["light"]):
        out.append("stil eki v2 kalıbı değil")
    if info.get("story") != hit_kopya_hortum_v2_story(tb["final"], tb["mid"]):
        out.append("hikâye v2 kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != hit_kopya_hortum_v2_prompt(tb["geo"], tb["camera"], tb["final"], tb["light"], tb["mid"]):
        out.append("prompt v2 kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    for need in (_HKH2_OPENING, _HKH2["mids"][tb["mid"]], "the camera stays fixed", _HKH2_CAMERA_NEW, "high vantage",
                 "Setting: " + _HKH2["geos"][tb["geo"]]["place"] + "."):
        if need not in text:
            out.append(f'"{need}" eksik')
    for bad in HIT_KOPYA_HORTUM_V2_FORBIDDEN + (_HKH_HIT_SETTING,):
        if bad in text:
            out.append(f"bu sürümde olmayan ifade var: {bad}")
    out += div_geo_issues(_HKH2["geos"][tb["geo"]]["place"])
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > HIT_KOPYA_HORTUM_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {HIT_KOPYA_HORTUM_MAX_WORDS})")
    if len(text) > HIT_KOPYA_HORTUM_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {HIT_KOPYA_HORTUM_MAX_CHARS})")
    return out


# ── 🚓 Kovalamaca + Hortum (deneme) (1 Ara 2026 (3), Bahadır): YENİ DENEME OLAYI ─────────────────────────────────────
# 🌪️ Kıyı Hortumu olay menüsünde ayrı satır. Hikâye tamamen koddan, birebir (GPT yok, insan cümlesi yok, normal hat
# yok). Prompt düzeni: "0-4s: {AÇILIŞ} 4-9s: {M} 9-15s: {F} {KAMERA} {STİL} {COĞRAFYA}", metinler Bahadır'ın
# talimatından birebir. Coğrafya G1-G3 (menü; 🎲 Rastgele'de son 1 elenir), orta M1/M2 (son 1), final F1-F3 (son 2).
# Olay normal havuzda (DOMAIN_ATTRIBUTES / EVENT_BEATS) yok: diğer olayların seçimleri ve snapshot'ları değişmez.
# "thrown" (F1) ve "tips it onto its side" (M1) bilinçli onaylı (core/pool_word_gate.py EVENT_ALLOWED_PHRASES).
KOVALAMACA_MOD = "kovalamaca"                                        # config bayrağı, structure anahtarı, Notion axes.mod
KOVALAMACA_SURUM = "v1"
KOVALAMACA_MODE_LABEL = "Kovalamaca + Hortum · kod hikâye (deneme v1)"
KOVALAMACA_VERSION_LINE = "Sürüm: kovalamaca v1 (deneme: haber helikopteri, otoyolda kovalamaca + hortum)"
KOVALAMACA_BUTTON = "🚓 Kovalamaca + Hortum (deneme)"                  # Telegram: 🌪️ Kıyı Hortumu olay menüsü
# 2 Ara 2026, Bahadır (toplu düzeltme, madde 1): düğme menüden kalktı (PASİF). Kod, sürümler ve testler yerinde; açmak: True
KOVALAMACA_MENU_AKTIF = False
KOVALAMACA_MENU_DOMAIN = "coastal_tornado_landfall"                  # düğmenin göründüğü kategori (🌪️ Kıyı Hortumu)
KOVALAMACA_DOMAIN = "tornado_chase_highway"                          # Combo Key'in ilk parçası (Notion eksen sorgusu)
KOVALAMACA_EVENT = "Police chase races a tornado down a highway"     # iç anahtar
KOVALAMACA_NOTION_CATEGORY = "Hortum"                                # Notion: Eksenler "kategori"
KOVALAMACA_NOTION_EVENT = "Kovalamaca + Hortum"                      # Notion üretim kaydı "Olay"
KOVALAMACA_GEO_KEY = "kovalamaca_geo"                                # config: menüden seçilen G (yoksa 🎲 Rastgele)
KOVALAMACA_MAX_WORDS = 230
KOVALAMACA_MAX_CHARS = 1400
KOVALAMACA_GEO_BLOCK = 1
KOVALAMACA_MID_BLOCK = 1
KOVALAMACA_FINAL_BLOCK = 2
KOVALAMACA_SPOT = "news helicopter high above a highway"            # combo + Eksenler spot
KOVALAMACA_OPENING = ("News helicopter footage from high above a wide multi-lane highway: a dark sedan races between "
                      "the cars with three police cruisers, lights flashing, right behind it, while a huge dark tornado "
                      "tears across the plain just ahead, filling the right half of the frame.")
KOVALAMACA_MIDS = {
    "M1": ("Ahead, the tornado hits a semi-truck on the highway and tips it onto its side across the lanes; the sedan "
           "swerves around it with the police cruisers right behind."),
    "M2": ("The tornado rips the whole roof off a farmhouse beside the highway in one piece as the chase races past "
           "it."),
}
KOVALAMACA_FINALS = {
    "F1": ("The tornado crosses the highway right in front of the sedan; the sedan disappears into the debris cloud and "
           "is thrown off the road into the field, while the police cruisers brake hard and stop."),
    "F2": ("The tornado hits a gas station beside the highway and its steel canopy collapses onto the sedan as it races "
           "underneath, while the police cruisers brake hard and stop."),
    "F3": ("The tornado tears a roadside warehouse apart, its metal walls collapse across the lanes and the sedan "
           "crashes into the wreckage, while the police cruisers brake hard and stop."),
}
KOVALAMACA_CAMERA = ("Filmed from a news helicopter high above, wide angle; the camera stays high, slowly tracking the "
                     "chase along the highway, never descending, no zoom, one continuous shot, no news text or logos "
                     "on screen.")
KOVALAMACA_STYLE = ("Everything moves in real time, never in slow motion, natural daylight under a dark storm sky, real "
                    "footage, never CGI, no readable signs, text or flags.")
KOVALAMACA_GEOS = {
    "G1": {"name": "Oklahoma", "text": ("Setting: an Oklahoma-style highway across flat plains with grain silos, farm "
                                        "buildings and pickup trucks.")},
    "G2": {"name": "Teksas", "text": ("Setting: a Texas suburban highway lined with single-storey brick houses, blank "
                                      "billboard posts and SUVs.")},
    "G3": {"name": "Kansas", "text": ("Setting: a Kansas small-town highway with wooden farmhouses, power lines and "
                                      "pickup trucks.")},
}
KOVALAMACA_GEO_BUTTONS = {"G1": "Oklahoma", "G2": "Teksas", "G3": "Kansas"}
KOVALAMACA_NAMES = {"M1": "hortum tırı devirir, sedan etrafından kaçar",
                    "M2": "hortum otoyol kenarındaki çiftlik evinin çatısını tek parça söker",
                    "F1": "hortum sedanın önünden geçer, sedan tarlaya fırlar",
                    "F2": "benzin istasyonunun çelik sundurması sedanın üstüne çöker",
                    "F3": "depo parçalanır, sedan enkaza çarpar"}
KOVALAMACA_CAMERA_LINE = ("Kamera: haber helikopteri, yüksekten geniş açı, kovalamacayı otoyol boyunca yavaşça izler, "
                          "hiç alçalmaz, zoom yok, tek plan")
KOVALAMACA_CHECK = ("⚠️ Kontrol: ilk karede sedan ve arkasında üç polis aracı var mı, hortum kadrajın sağ yarısında mı, "
                    "kamera yüksekte kalıyor mu, ekranda haber yazısı ya da logo var mı?")
KOVALAMACA_WEATHER = "gündüz, koyu fırtına gökyüzü (stil ekinde)"
KOVALAMACA_CONFIRM_DESC = ("Haber helikopterinden geniş otoyol: koyu bir sedan arabaların arasından kaçar, hemen arkasında "
                           "ışıkları yanan üç polis aracı; hemen önde dev koyu bir hortum ovayı geçer, kadrajın sağ "
                           "yarısını kaplar. Ortada hortum bir tırı devirir ya da çiftlik evinin çatısını söker. Finalde "
                           "sedan hortuma girip tarlaya fırlar, ya da benzin istasyonunun sundurması üstüne çöker, ya da "
                           "yıkılan deponun enkazına çarpar; polis araçları sert fren yapıp durur. Coğrafya (G1-G3), "
                           "orta (M1-M2), final (F1-F3), kelime sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz.")
# Kie öncesi son kontrol (büyük/küçük harf fark etmez)
KOVALAMACA_REQUIRED = ("News helicopter footage from high above", "three police cruisers", "filling the right half of "
                       "the frame", "the camera stays high", "never descending", "no zoom, one continuous shot",
                       "no news text or logos on screen", "never in slow motion", "never CGI")
# Gerçek kurum ve haber kanalı adları hiçbir metinde geçmez (kelime sınırıyla, büyük/küçük harf fark etmez)
KOVALAMACA_FORBIDDEN_NAMES = ("police department", "sheriff", "FBI", "highway patrol", "state patrol", "trooper",
                              "troopers", "marshal", "marshals", "DEA", "ATF", "SWAT", "DPS", "NYPD", "LAPD", "OHP",
                              "PD", "CNN", "Fox", "NBC", "ABC", "CBS", "MSNBC", "KFOR", "KOCO", "KWTV", "WFAA", "KWCH",
                              "News 9", "News 4", "Channel")
_KOVALAMACA_FORBIDDEN_RE = re.compile(r"\b(?:" + "|".join(re.escape(n) for n in KOVALAMACA_FORBIDDEN_NAMES) + r")\b",
                                      re.IGNORECASE)
_KOVALAMACA_MEMORY: list = []


def kovalamaca_is_active(event: str | None) -> bool:
    return event == KOVALAMACA_EVENT


def kovalamaca_story(mid: str, final: str, surum: str = "v1") -> str:
    """0-4s AÇILIŞ + 4-9s M + 9-15s F (birebir). surum: v1 / v2 (1 Ara (5))."""
    k = kovalamaca_parts(surum)
    if mid not in k["mids"]:
        raise es.StructureError(f"{k['label']}: {mid} yok (orta {'/'.join(k['mids'])})")
    if final not in k["finals"]:
        raise es.StructureError(f"{k['label']}: {final} yok (final {'/'.join(k['finals'])})")
    a, b, c = es.SLICE_LABELS
    return f"{a}: {k['opening']} {b}: {k['mids'][mid]} {c}: {k['finals'][final]}"


def kovalamaca_tail(geo: str, surum: str = "v1") -> str:
    """KAMERA + STİL + COĞRAFYA (Kie'ye stil eki olarak ayrı gider)."""
    k = kovalamaca_parts(surum)
    if geo not in k["geos"]:
        raise es.StructureError(f"{k['label']}: {geo} yok (coğrafya G1-G3)")
    return f"{k['camera']} {KOVALAMACA_STYLE} {k['geos'][geo]['text']}"


def kovalamaca_prompt(geo: str, mid: str, final: str, surum: str = "v1") -> str:
    """"0-4s: {AÇILIŞ} 4-9s: {M} 9-15s: {F} {KAMERA} {STİL} {COĞRAFYA}" (join_story_and_style ile aynı sonuç)."""
    return f"{kovalamaca_story(mid, final, surum)} {kovalamaca_tail(geo, surum)}"


def kovalamaca_combos(surum: str = "v1"):
    k = kovalamaca_parts(surum)
    for g in k["geos"]:
        for m in k["mids"]:
            for f in k["finals"]:
                yield (g, m, f), kovalamaca_prompt(g, m, f, surum)


def kovalamaca_axes_history(records: list | None) -> list[dict] | None:
    """Notion "Eksenler" ham kayıtlarından (eskiden yeniye) bu olayın eksenleri; okunamadıysa None."""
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
        if isinstance(axes, dict) and data.get("event") == KOVALAMACA_EVENT and axes.get("mod") == KOVALAMACA_MOD:
            out.append(axes)
    return out


def kovalamaca_lines(tb: dict) -> str:
    """✋ Onay satırları (boş satır yok)."""
    text = tb["prompt"]
    k = kovalamaca_parts(tb.get("surum"))
    g = k["geos"][tb["geo"]]
    lines = [
        f"Mod: {k['label']}",
        k["version_line"],
        f"Coğrafya: {tb['geo']} {g['name']} «{g['text']}» ({tb['geo_source']})",
        f"Orta (4-9s): {tb['mid']} «{k['mids'][tb['mid']]}»",
        f"Final (9-15s): {tb['final']} «{k['finals'][tb['final']]}»",
        k["pin_line"] if tb.get("pinned") else None,   # 1 Ara (6): v3 M1+F1 (v2 sabitlemesi kaldırıldı)
        k["camera_line"],
        f"Kelime: {len(text.split())} (en fazla {KOVALAMACA_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {KOVALAMACA_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        lines.append(tb["axes_line"])
    lines.append(k["check"])
    return "\n".join(x for x in lines if x and x.strip())


def kovalamaca_build_scene(domain: str | None, event: str | None, history: list[str] | None = None,
                           records: list | None = None, rng=None, history_source: str = "bellek",
                           geo: str | None = None, surum: str | None = None) -> dict:
    """🚓 Kovalamaca + Hortum (deneme): GPT yok, normal hat yok. records = Notion "Eksenler" ham kayıtları (None =
    okunamadı: süreç hafızası). geo = menüden seçilen G (None = 🎲 Rastgele, son 1 elenir). Orta son 1, final son 2.
    surum = v1 / v2 (None = aktif). v2: geçmişte hiç v2 kaydı yoksa M3 + F4 sabit (tek sefer)."""
    import core.axes_history as ah
    import random
    from core.skeleton_pipeline import SKELETON_CAMERA
    surum = kovalamaca_surum(surum)
    k = kovalamaca_parts(surum)
    label = k["label"]
    if domain not in (None, KOVALAMACA_DOMAIN) or not kovalamaca_is_active(event):
        raise es.StructureError(f"{label} kurulamadı: {domain} / {event}")
    geos = k["geos"]
    if geo is not None and geo not in geos:
        raise es.StructureError(f"{label}: {geo} yok (coğrafya G1-G3)")
    r = rng or random
    hist = kovalamaca_axes_history(records)
    if hist is None:
        hist = list(_KOVALAMACA_MEMORY)
    seen = {k: [h.get(k) for h in hist if h.get(k)] for k in ("cografya", "orta", "final")}
    geo_source = "menü" if geo is not None else "rastgele"
    if geo is None:
        geo = _block_pick(list(geos), seen["cografya"], KOVALAMACA_GEO_BLOCK, r)
        excluded = {"cografya": [x for x in geos if x in seen["cografya"][-KOVALAMACA_GEO_BLOCK:]]}
    else:
        excluded = {"cografya": []}
    pinned = bool(k["pin"]) and kovalamaca_pin_pending(hist, surum)
    if pinned:   # 1 Ara (6): ilk v3 üretimi M1 + F1 (tek sefer); v2'nin M3+F4'ü kaldırıldı
        mid, final = k["pin"]
    else:
        mid = _block_pick(list(k["mids"]), seen["orta"], KOVALAMACA_MID_BLOCK, r)
        final = _block_pick(list(k["finals"]), seen["final"], KOVALAMACA_FINAL_BLOCK, r)
    mem = {"cografya": geo, "orta": mid, "final": final}
    if surum != "v1":
        mem["surum"] = surum
    _KOVALAMACA_MEMORY.append(mem)   # seçim anı (iptal da sayılır)
    del _KOVALAMACA_MEMORY[:-12]
    tag = es.beat_tag(mid, final)
    story = kovalamaca_story(mid, final, surum)
    tail = kovalamaca_tail(geo, surum)
    prompt = kovalamaca_prompt(geo, mid, final, surum)
    g = geos[geo]
    plain = " ".join([k["opening"], k["mids"][mid], k["finals"][final]])
    geo_repeat = (f"coğrafya menüden ({geo})" if geo_source == "menü"
                  else f"coğrafya son {KOVALAMACA_GEO_BLOCK} elendi")
    repeat = (f"{geo_repeat} · orta son {KOVALAMACA_MID_BLOCK} · final son {KOVALAMACA_FINAL_BLOCK} "
              f"(geçmiş: {history_source})")
    if pinned:
        repeat = f"{k['pin_line']} · {geo_repeat} (geçmiş: {history_source})"
    base_trace = {"pipeline": "creative", "structured": True, "domain": KOVALAMACA_DOMAIN, "event": KOVALAMACA_EVENT,
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": g["text"],
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera=k["camera_short"],
        opening=k["opening"], mid=(mid, k["mids"][mid]), final=(final, k["finals"][final]),
        plain=plain, vehicle=None, spot="Haber helikopteri, otoyolun çok üstünde", weather=KOVALAMACA_WEATHER,
        axes={"sürüm": surum, "coğrafya": f"{geo} {g['name']} ({geo_source})", "orta": mid,
              "final": final, "kamera modu": k["camera_mode"]},
        repeat=repeat)
    trace = {**trace, "mode": KOVALAMACA_MOD, "surum": surum, "cografya": geo,
             "axes_source": history_source, "no_vehicle_axis": True, "no_people_axis": True}
    tb = {"event": KOVALAMACA_EVENT, "surum": surum, "geo": geo, "geo_source": geo_source, "mid": mid,
          "final": final, "story": story, "suffix": tail, "prompt": prompt, "axes_line": axes_line}
    if pinned:
        tb["pinned"] = True
    tb["lines"] = kovalamaca_lines(tb)
    axes = {"spot": KOVALAMACA_SPOT, "view": None, "light": None, "vehicle": None, "people": None, "beats": tag,
            "mod": KOVALAMACA_MOD, "surum": surum, "kategori": KOVALAMACA_NOTION_CATEGORY,
            "olay": KOVALAMACA_NOTION_EVENT, "cografya": geo, "cografya_kaynak": geo_source, "orta": mid,
            "final": final}
    if pinned:
        axes["sabitleme"] = "+".join(k["pin"])
    axes_json = ah.axes_json(KOVALAMACA_EVENT, axes, excluded)
    structure = {KOVALAMACA_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": k["opening"], "people": None, "kadraj": None,
                                  "beat_2": donma_caption_beat(k["mids"][mid]),
                                  "beat_3": donma_caption_beat(k["finals"][final])},
                 "caption_candidates": None}
    problems = kovalamaca_issues(structure, {"prompt": prompt, "story": story, "style_suffix": tail})
    if problems:
        raise es.StructureError(f"{label} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{KOVALAMACA_DOMAIN}|none|{KOVALAMACA_EVENT.lower()}|{KOVALAMACA_SPOT}##{tag}|{SKELETON_CAMERA}"
    return {"domain": KOVALAMACA_DOMAIN, "event": KOVALAMACA_EVENT, "ship": None, "spot": KOVALAMACA_SPOT,
            "story": story, "plain_story": plain, "style_suffix": tail, "prompt": prompt, "combo_key": combo,
            "trace": trace, "structure": structure, "axes_json": axes_json, "notion_event": KOVALAMACA_NOTION_EVENT}


def kovalamaca_name_hits(text: str) -> list[str]:
    """Metinde geçen gerçek kurum / haber kanalı adları (boş = temiz)."""
    return sorted({m.group(0) for m in _KOVALAMACA_FORBIDDEN_RE.finditer(text or "")})


def kovalamaca_issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin koddan yeniden kurulanla birebir aynı mı. Boş = gönder."""
    tb = structure[KOVALAMACA_MOD]
    surum = tb.get("surum") if tb.get("surum") in _KOVALAMACA_SURUMLER else "v1"
    k = kovalamaca_parts(surum)
    for part, key in ((k["geos"], "geo"), (k["mids"], "mid"), (k["finals"], "final")):
        if tb.get(key) not in part:
            return [f"{key} geçersiz ({tb.get(key)})"]
    out = []
    if info.get("style_suffix") != kovalamaca_tail(tb["geo"], surum):
        out.append("stil eki Kovalamaca kalıbı değil")
    if info.get("story") != kovalamaca_story(tb["mid"], tb["final"], surum):
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != kovalamaca_prompt(tb["geo"], tb["mid"], tb["final"], surum):
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    for need in k["required"]:
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    places = [g for g, v in k["geos"].items() if v["text"] in text]
    if places != [tb["geo"]]:
        out.append(f"yer metni seçilen coğrafya değil ({tb['geo']}: {places})")
    for name in kovalamaca_name_hits(text):
        out.append(f"gerçek kurum / kanal adı var: {name}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > KOVALAMACA_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {KOVALAMACA_MAX_WORDS})")
    if len(text) > KOVALAMACA_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {KOVALAMACA_MAX_CHARS})")
    return out


# ── 🚓 Kovalamaca + Hortum v2 (1 Ara 2026 (5), Bahadır) ────────────────────────────────────────────────────────────
# Yeni açılış (sedan açıkça önde, polisler yakın arkada, hortum otoyolun hemen yanında) + yeni kamera (çok daha yüksek,
# otoyol ve hortum tamamı kadrajda). M1/M2 aynen + yeni M3 (hortum sedan ile polislerin arasından geçer). F1/F2 aynen,
# F3 (depo) PASİF (silinmedi; v1'de aynen), yeni F4 (sedan enkazın kenarında durur, sürücü kaçar). Stil eki ve
# coğrafya satırları aynen. 3 x 3 x 3 = 27 kombinasyon. v1 config "kovalamaca_surum": "v1" ile bayt bayt aynı.
# TEK SEFERLİK SABİTLEME: geçmişte hiç v2 kaydı yoksa (Notion Eksenler; okunamazsa süreç hafızası) ilk v2 üretimi
# M3 + F4 ile gelir (coğrafya menüden / rastgele); sonra normal tekrar önleme (G son 1, M son 1, F son 2).
KOVALAMACA_AKTIF_SURUM = "v2"
KOVALAMACA_SURUM_KEY = "kovalamaca_surum"
KOVALAMACA_V2_MODE_LABEL = "Kovalamaca + Hortum · kod hikâye (deneme v2)"
KOVALAMACA_V2_VERSION_LINE = ("Sürüm: kovalamaca v2 (yeni açılış: sedan açıkça önde + çok daha yüksek helikopter, otoyol "
                              "ve hortum tamamı kadrajda; yeni M3 + F4, F3 pasif)")
KOVALAMACA_V2_OPENING = ("News helicopter footage from very high above a wide multi-lane highway: a dark sedan clearly "
                         "leads the chase, racing down the open lanes with three police cruisers, lights flashing, close "
                         "behind it, while a huge dark tornado tears across the plain right beside the highway ahead, "
                         "filling the right half of the frame.")
KOVALAMACA_V2_CAMERA = ("Filmed from a news helicopter much higher above, wide angle, the whole stretch of highway and "
                        "the tornado in frame; the camera stays high, slowly tracking the chase along the highway, never "
                        "descending, no zoom, one continuous shot, no news text or logos on screen.")
KOVALAMACA_M3 = ("The tornado crosses the highway between the sedan and the police cruisers; dust and debris sweep across "
                 "the lanes and the cruisers swerve and slow down.")
KOVALAMACA_F4 = ("The sedan skids to a stop at the edge of the debris, the driver jumps out and runs across the field as "
                 "the tornado swallows the empty sedan behind him, while the police cruisers brake hard and stop.")
KOVALAMACA_V2_MIDS = {"M1": KOVALAMACA_MIDS["M1"], "M2": KOVALAMACA_MIDS["M2"], "M3": KOVALAMACA_M3}
KOVALAMACA_V2_FINALS = {"F1": KOVALAMACA_FINALS["F1"], "F2": KOVALAMACA_FINALS["F2"], "F4": KOVALAMACA_F4}
KOVALAMACA_V2_PASIF = ("F3",)                                         # v2'de seçilmez (metin KOVALAMACA_FINALS'ta duruyor)
KOVALAMACA_V2_PIN = ("M3", "F4")                                      # ilk v2 üretimi (tek sefer)
KOVALAMACA_V2_PIN_LINE = "sabitleme: M3+F4 (tek sefer)"
KOVALAMACA_V2_NAMES = {**KOVALAMACA_NAMES,
                       "M3": "hortum sedan ile polislerin arasından geçer, polisler savrulup yavaşlar",
                       "F4": "sedan enkazın kenarında durur, sürücü tarlaya kaçar, hortum boş sedanı yutar"}
KOVALAMACA_V2_CAMERA_LINE = ("Kamera: haber helikopteri, çok daha yüksekten geniş açı, otoyol ve hortum tamamı kadrajda, "
                             "kovalamacayı otoyol boyunca yavaşça izler, hiç alçalmaz, zoom yok, tek plan")
KOVALAMACA_V2_CONFIRM_DESC = ("Haber helikopterinden çok yüksekten geniş otoyol: koyu sedan kovalamacada açıkça önde, açık "
                              "şeritlerde hızla gider, hemen arkasında ışıkları yanan üç polis aracı; dev koyu hortum "
                              "otoyolun hemen yanında ovayı geçer, kadrajın sağ yarısını kaplar. Ortada hortum bir tırı "
                              "devirir, ya da çiftlik evinin çatısını söker, ya da sedan ile polislerin arasından geçer. "
                              "Finalde sedan hortuma girip tarlaya fırlar, ya da benzin istasyonunun sundurması üstüne "
                              "çöker, ya da sedan enkazın kenarında durur ve sürücü tarlaya kaçar; polis araçları sert "
                              "fren yapıp durur. İlk v2 üretimi bir kez M3 + F4 ile gelir. Coğrafya (G1-G3), orta (M1-M3), "
                              "final (F1, F2, F4), kelime sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz.")
KOVALAMACA_V2_REQUIRED = ("News helicopter footage from very high above", "three police cruisers",
                          "filling the right half of the frame", "the whole stretch of highway and the tornado in frame",
                          "the camera stays high", "never descending", "no zoom, one continuous shot",
                          "no news text or logos on screen", "never in slow motion", "never CGI")
_KOVALAMACA_SURUMLER = {
    "v1": {"label": KOVALAMACA_MODE_LABEL, "version_line": KOVALAMACA_VERSION_LINE, "opening": KOVALAMACA_OPENING,
           "camera": KOVALAMACA_CAMERA, "mids": KOVALAMACA_MIDS, "finals": KOVALAMACA_FINALS,
           "camera_line": KOVALAMACA_CAMERA_LINE, "required": KOVALAMACA_REQUIRED,
           "confirm_desc": KOVALAMACA_CONFIRM_DESC, "names": KOVALAMACA_NAMES},
    "v2": {"label": KOVALAMACA_V2_MODE_LABEL, "version_line": KOVALAMACA_V2_VERSION_LINE,
           "opening": KOVALAMACA_V2_OPENING, "camera": KOVALAMACA_V2_CAMERA, "mids": KOVALAMACA_V2_MIDS,
           "finals": KOVALAMACA_V2_FINALS, "camera_line": KOVALAMACA_V2_CAMERA_LINE,
           "required": KOVALAMACA_V2_REQUIRED, "confirm_desc": KOVALAMACA_V2_CONFIRM_DESC,
           "names": KOVALAMACA_V2_NAMES},
}


def kovalamaca_surum(value: str | None = None) -> str:
    return value if value in _KOVALAMACA_SURUMLER else KOVALAMACA_AKTIF_SURUM


def kovalamaca_parts(surum: str | None = None) -> dict:
    return _KOVALAMACA_SURUMLER[kovalamaca_surum(surum)]


def kovalamaca_pin_pending(hist: list[dict], surum: str = "v2") -> bool:
    """Tek seferlik sabitleme: geçmişte hiç bu sürümün kaydı yoksa True (1 Ara (6): yalnız v3 M1+F1 kullanır)."""
    return not any((h or {}).get("surum") == surum for h in hist or [])


# ── 🚓 Kovalamaca + Hortum v3 (1 Ara 2026 (6), Bahadır): şehir otoyolu, kuş bakışı ─────────────────────────────────
# Açılış, kamera, orta, final ve coğrafya TAMAMEN yeni (v2'nin M1-M3, F1-F4, G1-G3'ü bu sürümde kullanılmaz; v1/v2
# metinleri pasif, config "kovalamaca_surum": "v1"/"v2" ile bayt bayt aynı). Stil eki aynen. 3 x 2 x 3 = 18 kombinasyon.
# TEK SEFERLİK SABİTLEME: geçmişte hiç v3 kaydı yoksa ilk v3 üretimi M1 + F1 (coğrafya menüden / rastgele). v2'nin
# M3+F4 sabitlemesi kaldırıldı (sabitleri duruyor, kullanılmıyor). Tekrar önleme: G son 1, M son 1, F son 2.
KOVALAMACA_AKTIF_SURUM = "v3"
KOVALAMACA_V3_MODE_LABEL = "Kovalamaca + Hortum · kod hikâye (deneme v3)"
KOVALAMACA_V3_VERSION_LINE = ("Sürüm: kovalamaca v3 (şehir otoyolu kavşağı, haber helikopterinden kuş bakışı ~60°, beş "
                              "polis aracı; yeni M1-M2, F1-F3, G1-G3)")
KOVALAMACA_V3_OPENING = ("Bird's-eye news helicopter footage looking steeply down on a busy city freeway interchange "
                         "with concrete overpasses and ramps: a dark sedan weaves at high speed between the heavy "
                         "traffic, cutting across lanes, with five police cruisers, lights flashing, chasing close "
                         "behind, while a huge dark tornado tears through the edge of the city right beside the "
                         "interchange.")
KOVALAMACA_V3_CAMERA = ("Filmed from a news helicopter high above, a steep bird's-eye view looking down at about 60 "
                        "degrees, the tornado's dark base and lower funnel in frame; slowly tracking the chase, never "
                        "descending, never tilting up to the horizon, no zoom, one continuous shot, no news text or "
                        "logos on screen.")
KOVALAMACA_V3_MIDS = {
    "M1": ("The sedan cuts across three lanes, squeezes between two trucks and swerves down an exit ramp, the police "
           "cruisers pushing through the traffic behind it as the tornado crosses the freeway behind them."),
    "M2": ("The tornado crosses the freeway just ahead, cars brake hard as dust and debris sweep across the lanes, and "
           "the sedan weaves between the stopped cars with the police cruisers right behind."),
}
KOVALAMACA_V3_FINALS = {
    "F1": ("The tornado hits the overpass above the chase and a whole section collapses onto the road just behind the "
           "sedan, while the police cruisers brake hard and stop."),
    "F2": ("The sedan races onto a side street between houses, the tornado tears the roofs off the row of houses beside "
           "it and the sedan disappears into the debris cloud, while the police cruisers brake hard and stop."),
    "F3": ("The tornado tears apart a warehouse beside the frontage road, its metal walls collapse across the road "
           "right in front of the sedan and it crashes into the wreckage, while the police cruisers brake hard and "
           "stop."),
}
KOVALAMACA_V3_GEOS = {
    "G1": {"name": "Oklahoma City", "text": ("Setting: the edge of Oklahoma City, a freeway interchange with concrete "
                                             "overpasses, office buildings, car dealerships and suburban houses.")},
    "G2": {"name": "Dallas", "text": ("Setting: a Dallas-style freeway interchange with stacked concrete overpasses, "
                                      "glass office towers, strip malls and heavy traffic.")},
    "G3": {"name": "Kansas City", "text": ("Setting: a Kansas City-style freeway with overpasses, warehouses, gas "
                                           "stations and suburban neighborhoods.")},
}
KOVALAMACA_V3_GEO_BUTTONS = {g: v["name"] for g, v in KOVALAMACA_V3_GEOS.items()}
KOVALAMACA_V3_PIN = ("M1", "F1")                                      # ilk v3 üretimi (tek sefer)
KOVALAMACA_V3_PIN_LINE = "sabitleme: M1+F1 (tek sefer)"
KOVALAMACA_V3_NAMES = {"M1": "sedan üç şerit keser, iki tır arasından sıyrılıp çıkış rampasına sapar",
                       "M2": "hortum hemen önde otoyolu geçer, arabalar sert fren yapar, sedan duran arabalar arasından süzülür",
                       "F1": "hortum üst geçidi vurur, bir bölüm sedanın hemen arkasına çöker",
                       "F2": "sedan evler arasındaki ara sokağa girer, hortum çatıları söker, sedan enkaz bulutunda kaybolur",
                       "F3": "hortum depoyu parçalar, metal duvarlar sedanın önüne çöker, sedan enkaza çarpar"}
KOVALAMACA_V3_CAMERA_LINE = ("Kamera: haber helikopteri, yüksekten kuş bakışı ~60° dik aşağı, hortumun koyu tabanı ve "
                             "alt hortumu kadrajda, kovalamacayı yavaşça izler, hiç alçalmaz, ufka kalkmaz, zoom yok, "
                             "tek plan")
KOVALAMACA_V3_CAMERA_SHORT = ("haber helikopteri, kuş bakışı ~60° dik aşağı, kovalamacayı yavaşça izler (never "
                              "descending, never tilting up to the horizon, no zoom)")
KOVALAMACA_V3_CAMERA_MODE = "helikopter, kuş bakışı ~60°, yavaş takip"
KOVALAMACA_V3_CHECK = ("⚠️ Kontrol: ilk karede otoyol kavşağı, sedan ve arkasında beş polis aracı var mı, hortumun "
                       "tabanı kadrajda mı, kamera kuş bakışı kalıyor mu (ufka kalkmıyor mu), ekranda haber yazısı ya da "
                       "logo var mı?")
KOVALAMACA_V3_CONFIRM_DESC = ("Haber helikopterinden kuş bakışı şehir otoyolu kavşağı: koyu bir sedan yoğun trafikte "
                              "şerit keserek kaçar, hemen arkasında ışıkları yanan beş polis aracı; dev koyu hortum "
                              "kavşağın hemen yanında şehrin kenarını yırtar. Ortada sedan iki tır arasından sıyrılıp "
                              "çıkış rampasına sapar, ya da hortum hemen önde otoyolu geçer ve sedan duran arabalar "
                              "arasından süzülür. Finalde üst geçidin bir bölümü sedanın hemen arkasına çöker, ya da "
                              "sedan ara sokakta enkaz bulutunda kaybolur, ya da depo duvarları önüne çöker ve sedan "
                              "enkaza çarpar; polis araçları sert fren yapıp durur. İlk v3 üretimi bir kez M1 + F1 ile "
                              "gelir. Coğrafya (G1-G3), orta (M1-M2), final (F1-F3), kelime sayısı ✋ Onay mesajında. "
                              "Hikâye için GPT çağrılmaz.")
KOVALAMACA_V3_REQUIRED = ("Bird's-eye news helicopter footage looking steeply down", "five police cruisers",
                          "a steep bird's-eye view looking down at about 60 degrees", "never descending",
                          "never tilting up to the horizon", "no zoom, one continuous shot",
                          "no news text or logos on screen", "never in slow motion", "never CGI")
_KOVALAMACA_CAMERA_SHORT_V12 = ("haber helikopteri, yüksekten geniş açı, kovalamacayı yavaşça izler (the camera stays "
                                "high, never descending, no zoom)")
for _k in ("v1", "v2"):   # v1/v2: aynı coğrafya, aynı Onay yardımcı metinleri; sabitleme yok (v2 M3+F4 kaldırıldı)
    _KOVALAMACA_SURUMLER[_k].update({"geos": KOVALAMACA_GEOS, "geo_buttons": KOVALAMACA_GEO_BUTTONS, "pin": None,
                                     "pin_line": None, "check": KOVALAMACA_CHECK,
                                     "camera_short": _KOVALAMACA_CAMERA_SHORT_V12,
                                     "camera_mode": "helikopter, yüksek, yavaş takip"})
_KOVALAMACA_SURUMLER["v3"] = {
    "label": KOVALAMACA_V3_MODE_LABEL, "version_line": KOVALAMACA_V3_VERSION_LINE, "opening": KOVALAMACA_V3_OPENING,
    "camera": KOVALAMACA_V3_CAMERA, "mids": KOVALAMACA_V3_MIDS, "finals": KOVALAMACA_V3_FINALS,
    "camera_line": KOVALAMACA_V3_CAMERA_LINE, "required": KOVALAMACA_V3_REQUIRED,
    "confirm_desc": KOVALAMACA_V3_CONFIRM_DESC, "names": KOVALAMACA_V3_NAMES, "geos": KOVALAMACA_V3_GEOS,
    "geo_buttons": KOVALAMACA_V3_GEO_BUTTONS, "pin": KOVALAMACA_V3_PIN, "pin_line": KOVALAMACA_V3_PIN_LINE,
    "check": KOVALAMACA_V3_CHECK, "camera_short": KOVALAMACA_V3_CAMERA_SHORT, "camera_mode": KOVALAMACA_V3_CAMERA_MODE,
}
del _k


# ── 17 Ara 2026 (Bahadır, simge kuralı; core/hat1.py 17 Ara bölümü): dev dalga 24 Eylül v2 ─────────────────────────
# D8 San Juan (El Morro, onaylı liste dışı) ve D9 Honolulu (Diamond Head, doğal) pasif; D12 Rio istisna cümlesiyle
# (setting'de simge için "behind" yok, satır "standing on the mountain peak high above the city ..."). Eski metin
# "place_eski_17ara" altında.
DALGA24_V2_GEOS_PASIF.update({"D8": "17 Ara simge kuralı: onaylı liste dışı (El Morro)",
                              "D9": "17 Ara simge kuralı: doğal simge (Diamond Head)"})
_DZ2["geos"]["D12"]["place_eski_17ara"] = _DZ2["geos"]["D12"]["place"]
_DZ2["geos"]["D12"]["place"] = ("Copacabana in Rio of white high-rises below the Christ the Redeemer statue, wide "
                                "seafront road")
_DZ2["geos"]["D12"]["landmark_line"] = ("The Christ the Redeemer statue stays standing on the mountain peak high above "
                                        "the city, large and clearly recognizable, untouched.")


# ── 22 Ara 2026 MADDE 13.4 (Bahadır): 🌊 dev dalga 24 Eylül modu (v2, HAT 1 değil) stil ekinin sonunda aksiyon cümlesi
# (core.acilis_kapisi.AKSIYON_134). Dev dalga HAT 1 Madde 12 gereği muaf (core/hat1.py).
_dalga24_v2_tail_134_eski = dalga24_v2_tail


def dalga24_v2_tail(camera: str, light: str, geo: str | None = None) -> str:   # noqa: F811
    import core.acilis_kapisi as ak
    return ak.aksiyon_ekle("dalga24", _dalga24_v2_tail_134_eski(camera, light, geo))
