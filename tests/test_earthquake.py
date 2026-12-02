#!/usr/bin/env python3
"""
🏚️ Deprem kategorisi (14 Eki 2026, Bahadır; TASLAK): 2 olay yapılandırılmış hatta, çığ yapısı (sabit yüksek kamera,
kod havuzu, araçsız, 175 kelime kapısı, olaya özel yasak kelimeler, ortam havuzu, yakınlık kapısı). Çöken bina her
zaman konut. KİLİT: havuz/kilit cümle/kamera Bahadır'ın onayıyla değişir. Ağ yok, Kie/GPT çağrısı yok.
"""
import asyncio
import os
import random
import sys
import unittest
from itertools import combinations

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import core.event_structure as es
import core.skeleton_pipeline as sk

APT, OLD = es.EARTHQUAKE_APARTMENT, es.EARTHQUAKE_OLD_STREET
EQ = (APT, OLD)
ROOF, BAL = "Rooftop terrace of a building across the street", "High-floor balcony across the street"
CAMS = {ROOF: "a rooftop terrace", BAL: "a high-floor balcony"}
CAMERA = ("Handheld footage from {cam}, high vantage looking across the street at the buildings collapsing opposite; "
          "the collapsing buildings and the dust fill the upper two thirds of the frame, the street and a corner of "
          "the railing fill the lower part; strong hand shake from the ground tremor, the camera stays fixed and never "
          "descends; one continuous shot, no zoom, no cuts.")
# 21 Eki (genel kalite): giyim satırı kısa + gerçek zaman cümlesi; kamera kaynak metni aynı, ortak
# kurallar sk.camera_rules ile son adımda
GUARD = "Civilians in everyday clothes, no hazmat suits. " + sk.REAL_TIME
HIGH = {"P2", "Q4", "R1"}   # (*) sadece çatı terasında
KEY = {
    APT: "The ground is already shaking violently and a six-storey apartment block across the street collapses floor "
         "by floor, a huge dust cloud bursting out of it.",
    OLD: "The ground is already shaking violently and a row of old stone houses along the street collapses one after "
         "another, dust and rubble bursting into the street.",
}
POOLS = {
    APT: ({"P1": "the upper floors pancake down onto the lower ones and a wall of dust surges across the street",
           "P2": "the whole front wall of the block peels off and crashes onto the street",
           "P3": "the neighboring apartment block leans and its side wall collapses",
           "P4": "a huge concrete slab from the collapsing block slams into the road and breaks it apart"},
          {"Q1": "the building next door crumbles floor by floor into the same dust cloud",
           # 30 Eki, Bahadır (Aşama B): Q2, T3, T4 yeni metin
           "Q2": "the corner of the block across the street breaks away and collapses onto the road",
           "Q3": "a row of low houses beside the block is flattened under falling concrete",
           "Q4": "a second apartment block across the street tilts and falls into the dust",
           # 18 Eki (2), Bahadır (Parti 2)
           "Q5": "the top floors of the apartment block across the street collapse straight down"}),
    OLD: ({"R1": "the facade of the nearest old stone house slides off in one piece and crashes down",
           "R2": "the stone walls of two houses fold inward and their roofs fall in",
           # 30 Eki (2), Bahadır: R3 yeni metin
           "R3": "a two-story stone house folds in on itself and its stones spill across the street",
           "R4": "a corner stone house crumbles and its rubble spreads across the junction"},
          {"T1": "the next house in the row caves in and the dust cloud grows",
           "T3": "a heavy stone chimney topples off a roof and smashes through the house next door",
           "T4": "the front wall of a stone house bursts outward into the street",
           # 18 Eki (2): T2 (zincirleme çöküş, fizik 2) çıktı; T5-T7 yeni (Parti 2)
           "T5": "the upper floor of a stone house slides off and crashes onto the street below",
           "T7": "a stone house across the street collapses sideways in a huge wall of dust and rubble"}),
}
# Aynı yapı/görüntü sınıfı: komşu blok (P3: Q1, Q4), toz dalgası (P1, Q2), çatı içe göçer (R2, T4), toz bulutu (R3, T1),
# sokağa yayılan moloz (R4, T3)
# 18 Eki (2): üst katlar çöker (P1: Q5), cephe/üst kat kayar (R1: T5), toz ve moloz (T7)
# 30 Eki (Aşama B): Q2 blok köşesi, T3 baca, T4 ön duvar dışa patlar; eski sınıfları (toz, moloz, çatı) yok. Eski
# dışlamalar (P1, Q2), (R4, T3), (R2, T4) Bahadır kararına kadar duruyor (LEGACY_PAIRS)
STRUCT = {
    APT: {"P1": {"dust", "upper"}, "P2": set(), "P3": {"neighbor"}, "P4": set(),
          "Q1": {"neighbor"}, "Q2": set(), "Q3": set(), "Q4": {"neighbor"}, "Q5": {"upper"}},
    # 30 Eki (2): R3 ev kendi içine çöker, taşları saçılır (moloz); R1 ve T4 cephe (dışlama onaylı)
    OLD: {"R1": {"slide", "front"}, "R2": {"roof"}, "R3": {"rubble"}, "R4": {"rubble"},
          "T1": {"dust"}, "T3": set(), "T4": {"front"}, "T5": {"slide"}, "T7": {"dust", "rubble"}},
}
LEGACY_PAIRS = {APT: {("P1", "Q2")}, OLD: {("R4", "T3"), ("R2", "T4"), ("R3", "T1")}}
VALID = {
    "P1": ["The upper floors pancake onto the ones below as a wall of dust surges across the street.",
           "Floor after floor collapses onto the lower storeys, dust surging over the street.",
           "The top floors crash down onto the lower floors and dust rolls across the road.",
           "The upper storeys drop onto the floors beneath them, throwing dust across the street.",
           "The upper floors pancake down onto the lower ones and a wall of dust surges across the street."],
    "P2": ["The entire front wall of the block tears away and crashes into the street.",
           "The block's facade peels off in one sheet and slams onto the street.",
           "The whole front of the apartment block comes away and falls onto the road.",
           "The front wall shears off the block and crashes down onto the street below.",
           "The whole front wall of the block peels off and crashes onto the street."],
    "P3": ["The neighbouring apartment block tilts and its side wall caves in.",
           "Next door, another apartment block leans over and its side wall collapses.",
           "The adjacent block sways and its side wall crumbles into the street.",
           "The apartment building next door leans hard and its side wall gives way.",
           "The neighboring apartment block leans and its side wall collapses."],
    "P4": ["A huge concrete slab from the block crashes onto the road and cracks it apart.",
           "A massive slab of concrete slams into the street, splitting the asphalt.",
           "A giant chunk of concrete falls from the block and smashes the road open.",
           "A concrete slab drops onto the roadway and breaks it into pieces.",
           "A huge concrete slab from the collapsing block slams into the road and breaks it apart."],
    "Q1": ["The building next door collapses floor by floor into the same dust cloud.",
           "The neighbouring building crumbles storey by storey into the dust.",
           "Next door, another apartment block caves in floor by floor.",
           "The adjacent building comes down one floor at a time into the dust cloud.",
           "The building next door crumbles floor by floor into the same dust cloud."],
    "Q2": ["The corner of the block across the street breaks off and collapses onto the road.",
           "The corner of the apartment block opposite shears away and crashes into the street.",
           "A whole corner of the block across the street tears loose and falls onto the road.",
           "The block opposite loses its corner, which breaks away and drops onto the street.",
           "The corner of the block across the street breaks away and collapses onto the road."],
    "Q3": ["A row of low houses beside the block is crushed under falling concrete.",
           "Falling concrete flattens the low houses next to the block.",
           "The low houses beside the block cave in under the falling concrete.",
           "Concrete crashes down and smashes a row of small houses beside the block.",
           "A row of low houses beside the block is flattened under falling concrete."],
    "Q4": ["A second apartment block across the street leans and falls into the dust.",
           "Another apartment block opposite tilts and collapses into the dust cloud.",
           "Across the street, a second block topples over into the dust.",
           "A second apartment building opposite sways and crashes down into the dust.",
           "A second apartment block across the street tilts and falls into the dust."],
    "R1": ["The front wall of the nearest old stone house slides off in one piece and crashes down.",
           "The nearest stone house's facade breaks away whole and falls into the street.",
           "The facade of the closest old stone house tears off and crashes to the ground.",
           "The whole front of the nearest stone house comes away and collapses.",
           "The facade of the nearest old stone house slides off in one piece and crashes down."],
    "R2": ["The stone walls of two houses buckle inward and their roofs fall in.",
           "Two houses fold in on themselves as their roofs cave in.",
           "The walls of two old houses crumble inward and the roofs collapse.",
           "Two stone houses give way, their walls folding inward and their roofs dropping.",
           "The stone walls of two houses fold inward and their roofs fall in."],
    "R3": ["A two-story stone house folds in on itself and its stones spill across the street.",
           "A tall stone house folds in on itself, its stones spilling into the street.",
           "The two-story house implodes and its stones pour across the street.",
           "A stone house folds inward on itself and its masonry spills over the street.",
           "An old stone house implodes and its stones scatter across the road."],
    "R4": ["A corner stone house collapses and its rubble spills across the junction.",
           "The stone house on the corner crumbles, rubble spreading over the intersection.",
           "A corner house caves in and its stones scatter across the junction.",
           "The old corner house falls apart and its rubble pours into the crossroads.",
           "A corner stone house crumbles and its rubble spreads across the junction."],
    "T1": ["The next house in the row collapses and the dust cloud grows.",
           "Another house in the row caves in as the dust thickens.",
           "The neighbouring house crumbles and the dust cloud swells.",
           "The next stone house in the row gives way and more dust rises.",
           "The next house in the row caves in and the dust cloud grows."],
    "T3": ["A massive stone chimney breaks off a roof and crashes through the neighbouring house.",
           "A tall chimney falls from the rooftop and punches through the house beside it.",
           "A stone chimney crashes down off the roof and smashes into the next house.",
           "A heavy chimney topples from one roof and smashes through the house next door.",
           "A heavy stone chimney topples off a roof and smashes through the house next door."],
    "T4": ["The front wall of a stone house bursts outward and spills into the street.",
           "A stone house's front wall blows out into the street.",
           "The front of an old stone house bursts open outward onto the road.",
           "The outer wall of a stone house explodes outward across the street.",
           "The front wall of a stone house bursts outward into the street."],
    # 18 Eki (2), Bahadır (Parti 2): yeni maddeler
    "Q5": ["The top floors of the apartment block across the street collapse straight down.",
           "The upper floors of the block across the street cave in straight down.",
           "The top floor of the apartment block opposite gives way and drops straight down.",
           "The upper floors of the block across the street crumble down onto the lower ones.",
           "The top storeys of the apartment block opposite collapse in on themselves."],
    "T5": ["The upper floor of a stone house slides off and crashes onto the street below.",
           "A stone house's upper floor slides away and falls into the street.",
           "The top floor of an old stone house slips off and crashes down onto the road.",
           "The upper storey of a house slides off and smashes onto the street below.",
           "A stone house loses its upper floor, which slides off and crashes into the street."],
    "T7": ["A stone house across the street collapses sideways in a huge wall of dust and rubble.",
           "A stone house across the street keels over sideways in a cloud of dust.",
           "The stone house opposite topples over sideways, dust and rubble bursting out.",
           "A house across the street collapses onto its side in a wall of dust.",
           "An old stone house falls sideways into the street in a burst of rubble."],
}
# 14 Eki (2): madde metninden FARKLI yazılmış serbest cümleler (gerçek GPT üslubu: eş anlamlı ve yeniden kurulmuş).
# Simülasyon cümleleri madde metnine yakın olunca kapı fazla sıkı kalmıştı.
FREE = {
    "P1": ["The top storeys drop onto the levels beneath them, sending a wall of dust across the road.",
           "Its higher floors slam down onto those below as thick dust rolls over the street.",
           "Storey upon storey, the top of the block crushes the floors underneath it in seconds.",
           "The upper levels give way and stack onto the lower floors in a burst of dust.",
           "The block's top floors plunge onto the ones beneath, grey dust billowing out over the road."],
    "P2": ["The entire facade detaches from the block and smashes down onto the road below.",
           "Its outer wall comes away in one huge sheet and slams into the street.",
           "The face of the building shears off and drops heavily onto the pavement below.",
           "The front of the block tears loose and crashes across the road in one piece.",
           "The whole exterior wall falls away from the apartments and hits the street hard."],
    "P3": ["The adjacent tower tilts sideways and its flank gives way under the strain.",
           "Next door, the apartment building sags to one side as its wall crumbles away.",
           "The neighbouring block lists heavily before one whole side of it caves in.",
           "The block alongside slumps over to one side and its side wall comes down.",
           "The nearby apartment building leans out over the street and its side wall falls away."],
    "P4": ["A massive chunk of concrete plunges onto the road and splits the asphalt open.",
           "A broken concrete panel crashes into the street, cracking the pavement into pieces.",
           "A giant slab drops from the block and smashes the roadway apart below it.",
           "A heavy section of concrete hits the road and tears a deep crater into it.",
           "A huge piece of the building's concrete lands on the street and shatters it."],
    "Q1": ["The adjacent building comes down storey by storey into the same grey cloud.",
           "Next door, the apartment block collapses one level at a time into the dust.",
           "The neighbouring tower crumbles floor after floor into the thick grey haze.",
           "The building alongside folds downward, storey after storey, into the thick dust.",
           "The structure next door gives way level by level into the dense dust."],
    "Q2": ["Across the street, an entire corner of the apartment block shears off and crashes down.",
           "The block opposite splits at its corner, which comes away and slams onto the road.",
           "A huge corner of the building across the road breaks loose and falls.",
           "With a roar the corner of the facing block tears away and smashes into the street.",
           "One corner of the apartment block opposite gives way and drops onto the roadway."],
    "Q3": ["Falling chunks of concrete crush the small homes standing next to the block.",
           "The low houses at the foot of the block are smashed flat by the falling debris.",
           "Concrete rains onto the row of cottages beside the block and levels them completely.",
           "A line of single-storey houses collapses under the weight of the falling concrete.",
           "The little homes beside the tower are flattened by tumbling slabs of concrete."],
    "Q4": ["Another apartment block opposite leans over and crashes down into the dust.",
           "Across the street a second tower tips over and goes down in one piece.",
           "The block on the far side of the road tilts and topples into the cloud.",
           "A second building opposite sways violently, then keels over into the dust.",
           "Another high-rise across the street slants dangerously and falls over into the haze."],
    "R1": ["The front of the closest stone house breaks away whole and drops to the ground.",
           "The nearest old house sheds its entire facade, which crashes down in one slab.",
           "The face of the nearest house slides away in a single piece and collapses below.",
           "The closest stone house loses its whole front wall, which falls in one block.",
           "The outer wall of the nearest stone house detaches intact and tumbles down into the street."],
    "R2": ["Two houses buckle inward and their heavy roofs drop down into them.",
           "The masonry of two homes caves in and the roofs come down inside them.",
           "Two stone houses implode, their roofs crashing down through the broken walls.",
           "The walls of two cottages fold in on themselves and their roofs give way.",
           "Two old houses crumple inward as their roofs collapse into the rooms below."],
    "R3": ["With a roar the two-story stone house folds in on itself, stones pouring out.",
           "The old two-story house implodes and its stones tumble across the narrow street.",
           "Folding in on itself, a tall stone house sends its stones across the road.",
           "One stone house simply folds in on itself and its masonry spills into the lane.",
           "Its walls folding inward, the stone house implodes and its stones scatter over the street."],
    "R4": ["The house on the corner caves in and its stones spill over the junction.",
           "A corner house collapses, scattering rubble across the whole intersection.",
           "The old stone house at the crossroads crumbles and debris fans out across it.",
           "The end house of the row comes down, its rubble spreading into the junction.",
           "The corner building falls apart and its stones tumble across the intersection."],
    "T1": ["The neighbouring house collapses and the dust in the street grows thicker.",
           "Another house in the row gives way, adding to the swelling dust cloud.",
           "The adjacent house crumbles and the cloud of dust grows even larger.",
           "The following house in the row falls in as the dust keeps swelling.",
           "The next home along caves in, throwing up even more dust into the air."],
    "T3": ["Off one roof a huge stone chimney tumbles and smashes through the neighbouring house.",
           "The chimney of a stone house snaps off and crashes down through the roof next door.",
           "From the rooftop a thick chimney falls away and punches into the house beside it.",
           "Breaking loose, the old stone chimney plunges down and smashes the adjacent house.",
           "With a crash the tall chimney drops off the roof onto the next house."],
    "T4": ["With a deep crack, a stone house's front wall bursts out across the street.",
           "An old stone house blows out its whole front wall into the narrow street.",
           "Stones fly as the facade of a house explodes outward over the road.",
           "Bulging under the shaking, the front of a stone house bursts into the street.",
           "A stone house's outer wall is pushed out and bursts across the lane."],
    # 18 Eki (2), Bahadır (Parti 2): yeni maddeler
    "Q5": ["Across the street the top floors of the apartment block drop straight down.",
           "The block opposite loses its upper floors as they cave in straight down.",
           "Straight down crash the top floors of the apartment block across the street.",
           "On the block across the street the top storeys give way and crash downward.",
           "In seconds the upper floors of the block opposite collapse straight down."],
    "T5": ["A stone house's upper floor slips away and smashes down onto the road.",
           "Off the stone house slides its upper floor, crashing into the street below.",
           "The house loses its top floor, which slides off and crashes onto the road.",
           "With a roar the upper storey of a stone house slides off into the street.",
           "Its upper floor sliding away, the stone house drops it onto the street below."],
    "T7": ["Across the street a stone house keels over sideways in a huge cloud of dust.",
           "The old stone house opposite tips over sideways, rubble and dust bursting out.",
           "Sideways it falls, a stone house across the street, in a wall of dust and rubble.",
           "With a roar the house across the street topples over sideways into the dust.",
           "A stone house opposite collapses onto its side, dust and rubble flying."],
}
# 14 Eki 11:19 testinde reddedilen gerçek GPT cümleleri (geçmeli). 30 Eki (2): R3 yeni metin; eski toz bulutu
# maddesinin kayıtları REJECTED_REAL_OLD'da (geçmiş, test edilmez)
REJECTED_REAL = {}
REJECTED_REAL_OLD = {
    "R3": ["A dense cloud of dust rushes along the narrow street as the houses continue collapsing.",
           "A thick dust cloud engulfs the narrow street as stones continue to crumble.",
           "A dense dust cloud cascades down the street, engulfing everything in its path."],
}
# Sadece atmosfer: hiçbir maddeden geçmemeli
ATMOSPHERE = ["The ground shakes under a hazy sky.",
              "Dust drifts across the quiet street.",
              "A grey sky hangs over the rooftops.",
              "The street trembles as people look up.",
              "A haze of dust hangs in the morning light."]
SETTING = "Setting: a dense hillside neighbourhood of dark apartment blocks, quiet residential street, hazy dusty morning."
LEAK = ("turkey", "türkiye", "syria", "japan", "italy", "greece", "iran", "nepal", "mexico", "chile", "istanbul",
        "ankara", "antakya", "flag", "logo", "banner")


def cap(s):
    return s[0].upper() + s[1:]


def eq_gpt(messages=None):
    """Ağsız sahte GPT: seçilen maddeleri birebir dilim yapar (ücretli çağrı yok)."""
    async def gpt(system, user, **kw):
        if messages is not None:
            messages.append(user)
        line = dict(l.split(": ", 1) for l in user.splitlines()
                    if l.startswith(("4-9s EVENT", "9-15s EVENT", "PEOPLE RUNNING AWAY")))
        word = line["PEOPLE RUNNING AWAY"].split()[0]
        away = line["PEOPLE RUNNING AWAY"].split("run away from ")[1].split(",")[0]
        s2, s3 = cap(line["4-9s EVENT"]), cap(line["9-15s EVENT"])
        s2 += " as the ground shakes" if len(s2.split()) < 10 else ""
        s3 += " as the ground shakes" if len(s3.split()) < 10 else ""
        return {"slice_1_rest": f"{cap(word)} people run from {away} right below.",   # 22 Eki: korkuluk yok
                "slice_2": s2 + ".", "slice_3": s3 + "."}
    return gpt


def build(e, b2, b3, spot=ROOF, people=5, setting=SETTING):
    spec = es.build_spec(e, None, spot, None, b2, b3, None, people, setting)
    s2, s3 = cap(es.beat_text(e, "slice_2", b2)), cap(es.beat_text(e, "slice_3", b3))
    s2 += " as the ground shakes" if len(s2.split()) < 10 else ""
    s3 += " as the ground shakes" if len(s3.split()) < 10 else ""
    sl = {"slice_1_rest": es.clean_slice(f"{cap(es.NUMBER_WORDS[people])} people run from the collapsing buildings "
                                         f"right below."),
          "slice_2": es.clean_slice(s2), "slice_3": es.clean_slice(s3)}
    return spec, sl


def codes(spec, sl):
    return {i["rule"] for i in es.final_prompt_issues(spec, sl, es.assemble_prompt(spec, sl))}


def beats():
    for e in EQ:
        for slot in ("slice_2", "slice_3"):
            for bid, beat in es.EVENT_BEATS[e][slot].items():
                yield e, slot, bid, beat


def all_envs(e):
    out = []
    for c in es.EQ_EVENT_CITIES[e]:
        for st in es.EQ_EVENT_STREETS[e]:
            for li in es.EQ_ENV_AXES["light"]:
                env = {"city": c, "street": st, "light": li}
                if c == es.EQ_AVENUE_CITY and st not in es.EQ_AVENUE_STREETS:
                    continue
                if len(es.setting_line(env).split()) <= 15:
                    out.append(env)
    return out


class TestEarthquake(unittest.TestCase):
    def setUp(self):
        es._BEAT_MEMORY.clear()
        es._EQ_ENV_MEMORY.clear()

    def test_category_menu_and_registrations(self):
        import bot
        import core.creative_pipeline as cp
        from core.creative_engine import (DOMAIN_ATTRIBUTES, ENV_CENTRIC_DOMAINS, MARITIME_INSPIRATION_DOMAINS,
                                          is_current_universe_combo)
        self.assertEqual(bot.DOMAIN_LABELS["earthquake_disasters"], "🏚️ Deprem")
        self.assertIn('earthquake_disasters: "🏚️ Deprem",', open(os.path.join(ROOT, "dashboard.html"),
                                                                encoding="utf-8").read())
        self.assertEqual({e: bot.EVENT_LABELS[e] for e in EQ},
                         {APT: "🏢 Apartman bloğu çöküyor", OLD: "🧱 Eski sokak çöküyor"})
        # 3 Kas (Aşama 7): "Eski sokak" pasif (sk.DISABLED_EVENTS): menüde yok, etiketi ve havuzu duruyor
        self.assertEqual(sk.skeleton_events("earthquake_disasters"), [APT])
        self.assertIn(OLD, sk.DISABLED_EVENTS)
        self.assertEqual(DOMAIN_ATTRIBUTES["earthquake_disasters"]["environments"], [ROOF, BAL])
        self.assertEqual(DOMAIN_ATTRIBUTES["earthquake_disasters"]["ships"], [])
        self.assertIn("earthquake_disasters", MARITIME_INSPIRATION_DOMAINS)
        self.assertIn("earthquake_disasters", ENV_CENTRIC_DOMAINS)
        self.assertIn("earthquake_disasters", sk.NO_SIGNS_DOMAINS)
        self.assertEqual(sk.PHENOMENA["Deprem"], list(EQ))
        # Notion kombinasyon geçmişi deprem kayıtlarını sayar (Combo Key metin alanı; select seçeneği gerekmez)
        self.assertTrue(is_current_universe_combo(
            f"earthquake_disasters|none|{APT.lower()}|{ROOF.lower()}##P1+Q1|bystander_handheld"))
        for e in EQ:
            with self.subTest(event=e):
                self.assertTrue(es.is_structured(e))
                self.assertEqual(cp.EVENT_REQUIRED[e], [])
                self.assertIn(e, cp.EVENT_OUTCOMES)
                self.assertEqual(sk.count_range(e, None), (3, 6))
                self.assertEqual(es.TOTAL_WORDS_BY_EVENT[e], (40, 70))
                self.assertFalse(es.uses_vehicle(e))
                self.assertNotIn(e, es.EVENT_VEHICLES)
                self.assertEqual(es.structure_views(e), [None])
                self.assertIn(e, es.WORD_CAP_EVENTS)
                self.assertIn(e, es.ENV_EVENTS)
                self.assertIn(e, es.BUDGET_EVENTS)
                self.assertNotIn(e, es.NO_RAIN_EVENTS)
        # Telegram: deprem düğmesi, 2 olay + 🎲 Rastgele / 🔙 Geri, callback 64 bayt altında
        texts = [b.text for row in bot.domain_keyboard().inline_keyboard for b in row]
        self.assertIn("🏚️ Deprem", texts)
        markup = bot.event_keyboard(bot.DOMAIN_KEYS.index("earthquake_disasters"))
        labels = [b.text for row in markup.inline_keyboard for b in row]
        for label in ("🏢 Apartman bloğu çöküyor", "🎲 Rastgele"):
            self.assertIn(label, labels)
        self.assertNotIn("🧱 Eski sokak çöküyor", labels)   # 3 Kas (Aşama 7): pasif
        self.assertTrue(any("Geri" in t for t in labels))
        for row in markup.inline_keyboard:
            for b in row:
                self.assertLessEqual(len(b.callback_data.encode()), 64)

    def test_key_sentences_and_pools_locked(self):
        import core.creative_pipeline as cp
        for e in EQ:
            with self.subTest(event=e):
                self.assertEqual(es.EVENT_KEY_VISUAL[e], KEY[e])
                self.assertIn("is already shaking violently", KEY[e])
                self.assertIn("apartment block" if e == APT else "old stone houses", KEY[e])
                found = {i["rule"] for i in cp.story_rule_issues(e, None, KEY[e])}
                self.assertFalse(found & {"a_trigger_first", "b_no_camera_words", "e_event_and_ship_named", "required"})
                b = es.EVENT_BEATS[e]
                self.assertEqual({k: v["text"] for k, v in b["slice_2"].items()}, POOLS[e][0])
                self.assertEqual({k: v["text"] for k, v in b["slice_3"].items()}, POOLS[e][1])
                self.assertEqual(b["excluded_views"], {})
                for code, terms, *_ in es.EVENT_BANNED_WORDS[e]:
                    self.assertEqual(es.find_terms(terms, KEY[e]), [])
        # hiçbir maddede kamera kelimesi, balkon düşmesi, cam/pencere, dükkan/ofis, gömülme yok
        for e, slot, bid, beat in beats():
            with self.subTest(beat=bid):
                for w in ("camera", "video", "footage", "phone", "balcony", "glass", "window", "shop", "office",
                          "arch", "gate", "door", "bury", "buried", "burial"):
                    # "next door" bir kapı maddesi değil (Q1: yan bina)
                    self.assertEqual(es.find_terms((w,), beat["text"].replace("next door", "")), [], w)

    def test_camera_and_style_suffix(self):
        from core.trace_format import count_constraints
        for e in EQ:
            self.assertEqual(list(sk.EVENT_SKELETONS[e]["spots"]), [ROOF, BAL])
            for spot in (ROOF, BAL):
                suffix = sk.style_suffix(e, None, spot, None, SETTING)
                with self.subTest(event=e, spot=spot):
                    self.assertEqual(sk.CAMERA_SPOTS[spot], CAMS[spot])
                    self.assertEqual(suffix, f"{sk.camera_rules(CAMERA.format(cam=CAMS[spot]))} {SETTING} {GUARD} No readable signs, "
                                             f"text or flags.")
                    self.assertNotIn("follow", suffix)
                    self.assertLessEqual(count_constraints(suffix)[0], 8)
                    # 21 Eki (genel kalite): gerçek zaman + ön plan yüzü cümleleriyle ek uzadı; GPT bütçesi stil ekine
                    # göre (CAP_BUDGET_EVENTS), toplam 175 (100 üretim testi denetler)
                    self.assertLessEqual(len(suffix.split()), 102)
                    self.assertIn(e, es.CAP_BUDGET_EVENTS)
        # çığ ve volkan kamerası değişmedi
        self.assertTrue(sk.style_suffix(es.AVALANCHE_SKI, None, "Terrace of the lift station")
                        .startswith("Handheld footage from the lift station terrace, high vantage up a snowy slope"))
        self.assertTrue(sk.style_suffix(es.ERUPTION, None, "Hillside terrace facing the erupting volcano")
                        .startswith("Handheld footage filmed on a hillside terrace above the houses"))   # 31 Eki

    def test_term_lists_earthquake_only(self):
        import ast
        import inspect
        tree = ast.parse(inspect.getsource(es))
        node = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                    and any(getattr(t, "id", None) == "EVENT_BEATS" for t in n.targets))
        seen = 0
        for k, v in zip(node.keys, node.values):
            if getattr(k, "id", None) in ("EARTHQUAKE_APARTMENT", "EARTHQUAKE_OLD_STREET"):
                seen += 1
                names = {n.id for n in ast.walk(v) if isinstance(n, ast.Name)}
                self.assertTrue(names and all(n.startswith("_EQ_") for n in names), names)
        self.assertEqual(seen, 2)

    def test_every_beat_alone_and_five_natural_sentences(self):
        self.assertEqual(set(VALID), {bid for _, _, bid, _ in beats()})
        for e, slot, bid, beat in beats():
            text = es.clean_slice(cap(es.beat_text(e, slot, bid)))
            with self.subTest(beat=bid):
                self.assertEqual(es.missing_term_groups(beat["terms"], text), [])
                self.assertGreaterEqual(len(VALID[bid]), 5)
                for s in VALID[bid]:
                    self.assertEqual(es.missing_term_groups(beat["terms"], s), [], s)
                    for code, terms, *_ in es.EVENT_BANNED_WORDS[e]:
                        self.assertEqual(es.find_terms(terms, s), [], s)
                    self.assertEqual(es.find_terms(("camera", "video", "footage", "phone"), s), [], s)
                for a in ATMOSPHERE:
                    self.assertTrue(es.missing_term_groups(beat["terms"], a), a)
                others = [o for o, ob in es.EVENT_BEATS[e][slot].items()
                          if o != bid and es.missing_term_groups(ob["terms"], text)]
                self.assertTrue(others, bid)

    def test_banned_and_slow_words_gate(self):
        spec, sl = build(APT, "P1", "Q1")
        self.assertFalse(codes(spec, sl) & {"earthquake_banned", "earthquake_no_slow"})
        for w in ("dead", "bodies", "body", "victims", "injured", "blood", "trapped", "buried", "rescue", "casualties",
                  "car", "truck", "cargo", "tugboat", "Turkey", "Istanbul", "Japan"):
            with self.subTest(word=w):
                bad = es.clean_slice(f"The building next door crumbles floor by floor near the {w}")
                self.assertIn("earthquake_banned", codes(spec, {**sl, "slice_3": bad}))
        for w in ("slowly", "gently", "gradually"):
            with self.subTest(word=w):
                bad = es.clean_slice(f"The building next door {w} crumbles floor by floor into the dust")
                self.assertIn("earthquake_no_slow", codes(spec, {**sl, "slice_3": bad}))
        # kamera kelimesi yine yasak (b kuralı)
        bad = es.clean_slice("The collapse runs down the street, house after house, toward the camera")
        spec2, sl2 = build(OLD, "R2", "T3")   # 18 Eki (2): T2 çıktı
        self.assertIn("b_no_camera_words", {i["rule"] for i in es.final_prompt_issues(
            spec2, {**sl2, "slice_3": bad}, es.assemble_prompt(spec2, {**sl2, "slice_3": bad}),
            es.assemble_story(spec2, {**sl2, "slice_3": bad}))})
        # çığ yasakları değişmedi, depremde ayrı liste
        self.assertEqual(es.EVENT_BANNED_WORDS[es.AVALANCHE_SKI][0][0], "avalanche_banned")

    def test_people_close_to_camera(self):
        spec, sl = build(APT, "P1", "Q1")
        self.assertIn("in the street right below, in the lower half of the frame", es.people_line(spec))   # 22 Eki
        self.assertIn("run away from the collapsing buildings", es.people_line(spec))
        for t in ("Five residents run from the collapsing buildings just below.",
                  "Five people run from the collapsing buildings in the street right below."):
            self.assertFalse(codes(spec, {**sl, "slice_1_rest": t}) & {"slice_near_camera", "slice_flee"})
        far = "Five people run from the collapsing buildings down the avenue."
        self.assertIn("slice_near_camera", {i["rule"] for i in es.slice_issues(spec, {**sl, "slice_1_rest": far})})
        self.assertEqual(sk.count_range(APT, None), (3, 6))

    def test_forbidden_pairs_and_spot_exclusions(self):
        for e, tags in STRUCT.items():
            b = es.EVENT_BEATS[e]
            with self.subTest(event=e):
                self.assertEqual(b["excluded_pairs"], {(v, d) for v in b["slice_2"] for d in b["slice_3"]
                                                      if tags[v] & tags[d]} | LEGACY_PAIRS[e])
                for bid in list(b["slice_2"]) + list(b["slice_3"]):
                    spots = {ROOF, BAL} - b["excluded_spots"].get(bid, set())
                    self.assertEqual(spots, {ROOF} if bid in HIGH else {ROOF, BAL}, bid)
        counts = {e: [len(es.allowed_pairs(e, None, s)) for s in (ROOF, BAL)] for e in EQ}
        self.assertEqual(counts, {APT: [16, 9], OLD: [13, 10]})   # 18 Eki (2): Parti 2; 30 Eki (2): (R1, T4)

    def test_block_depth_two_with_fallback_never_runs_out(self):
        self.assertEqual({e: es.RECENT_BEAT_BLOCK_BY_EVENT[e] for e in EQ}, {APT: 2, OLD: 2})
        # 17 Eki (temizlik turu): ateş hortumu, hortum karaya vuruş, orman yangını, çığ köy de aday kalmazsa 1'e düşer
        # 18 Eki: ateş hortumu listeden çıktı (kısa metinlerle yeterli çift)
        self.assertEqual(es.BEAT_BLOCK_FALLBACK_EVENTS, EQ + (es.LANDFALL, es.WILDFIRE, es.AVALANCHE_VILLAGE,
                                                              es.FACADE_FIRE, es.LIBERTY, es.PYROCLASTIC, es.TIDAL, es.MUDSLIDE,
                                                              es.VILLAGE, es.HELICOPTER,
                                                              es.FIRE_TORNADO,
                                                              es.MARINA_TORNADO,
                                                              es.SLOPE))   # 3 Ara 2026 (araç kuralı): yamaç R1 R5 pasif   # 1 Ara 2026: marina 3 + 3   # 11 Kas (3): bütçe dışlaması   # 18 Eki (2): cephe yangını; 4 Kas (4): Özgürlük Anıtı; 11 Kas (2): köy, helikopter

        def worst(e, spot, k):
            b, ps = es.EVENT_BEATS[e], es.allowed_pairs(e, None, spot)
            return min(sum(1 for v, d in ps if v not in x2 and d not in x3)
                       for x2 in map(set, combinations(b["slice_2"], k))
                       for x3 in map(set, combinations(b["slice_3"], k)))
        for e in EQ:
            for spot in (ROOF, BAL):
                with self.subTest(event=e, spot=spot):
                    self.assertGreater(worst(e, spot, 1), 0)   # yedek derinlik her zaman aday bırakır
        self.assertEqual(worst(APT, BAL, 2), 0)   # yedeğin sebebi: balkonda 3 × 3, kalan tek çift yasak olabilir
        for spot in (ROOF,):
            self.assertGreater(worst(APT, spot, 2), 0)
        for spot in (ROOF, BAL):
            self.assertGreater(worst(OLD, spot, 2), 0)
        # gerçek akış: 300 seçim boyunca hiç aday tükenmez, son 2 (yedekte son 1) tekrar etmez
        rng = random.Random(3)
        for e in EQ:
            es._BEAT_MEMORY.clear()
            tags = []
            for _ in range(300):
                spot = rng.choice([ROOF, BAL])
                b2, b3 = es.choose_beats(e, None, spot, [], rng)
                if tags:
                    self.assertNotEqual(b2, tags[-1][0])
                    self.assertNotEqual(b3, tags[-1][1])
                es.remember_beats(e, es.beat_tag(b2, b3))
                tags.append((b2, b3))
        # diğer olaylarda yedek yok (davranış aynı)
        self.assertNotIn(es.AVALANCHE_FOREST, es.BEAT_BLOCK_FALLBACK_EVENTS)

    def test_all_combinations_pass_final_check(self):
        n = 0
        for e in EQ:
            for spot in (ROOF, BAL):
                for b2, b3 in es.allowed_pairs(e, None, spot):
                    for env in all_envs(e):
                        spec, sl = build(e, b2, b3, spot, people=3 + n % 4, setting=es.setting_line(env))
                        prompt = es.assemble_prompt(spec, sl)
                        issues = es.final_prompt_issues(spec, sl, prompt, es.assemble_story(spec, sl))
                        if issues:
                            self.fail(f"{e}/{spot}/{b2}+{b3}/{env}: {issues}")
                        self.assertLessEqual(len(prompt.split()), 175)
                        n += 1
        self.assertEqual(n, (16 + 9) * len(all_envs(APT)) + (13 + 10) * len(all_envs(OLD)))   # 18 Eki (2); 30 Eki (2)

    def test_environment_compatibility(self):
        self.assertEqual(es.EQ_ENV_AXES["light"], ("hazy dusty morning", "heavy grey overcast sky",
                                                   "late-afternoon low sun", "blue dawn light"))
        # 3 Kas (Aşama 7): modern sokak ve şehirler DENEME (es.EQ_TRIAL_VALUES), eski taş şehirler pasif
        self.assertEqual(set(es.EQ_ENV_AXES["street"]), {"wide avenue", "narrow residential street",
                                                        "tree-lined square edge", "quiet residential street",
                                                        "busy modern boulevard"})
        self.assertEqual(es.EQ_TRIAL_VALUES, {"glass-fronted office blocks beside modern apartments",
                                              "modern concrete apartment blocks and offices", "busy modern boulevard"})
        self.assertEqual(set(es.EQ_PASSIVE_CITIES), {"old brick-and-stone residential buildings",
                                                     "a dense hillside neighbourhood of old stone houses"})
        self.assertNotIn("narrow residential street", es.EQ_EVENT_STREETS[APT])
        self.assertNotIn("wide avenue", es.EQ_EVENT_STREETS[OLD])
        self.assertTrue(all("apartment" in c for c in es.EQ_EVENT_CITIES[APT]))
        self.assertTrue(all("stone" in c for c in es.EQ_EVENT_CITIES[OLD]))
        for e in EQ:
            envs = all_envs(e)
            self.assertTrue(envs)
            for env in envs:
                line = es.setting_line(env)
                with self.subTest(event=e, line=line):
                    self.assertLessEqual(len(line.split()), 15)
                    self.assertEqual(es.find_terms(LEAK, line), [])
                    for code, terms, *_ in es.EVENT_BANNED_WORDS[e]:
                        self.assertEqual(es.find_terms(terms, line), [])
                    if env["light"] == "hazy dusty morning":   # beyaz üstüne beyaz: koyu tonlu şehir
                        self.assertIn("dark", line)
                    else:
                        self.assertNotIn("dark", line)
                    if env["city"] == es.EQ_AVENUE_CITY:
                        self.assertEqual(env["street"], "tree-lined square edge")   # tekrar/çelişki yok
        self.assertEqual(es.environment_label({"city": "old brick-and-stone residential buildings",
                                               "street": "narrow residential street", "light": "blue dawn light",
                                               "spot": BAL}),
                         f"Ortam: şehir = old brick-and-stone residential buildings · sokak = narrow residential "
                         f"street · ışık = blue dawn light · kamera = {BAL}")

    def test_environment_lru_and_separate_from_avalanche(self):
        rng = random.Random(5)
        for e in EQ:
            es._EQ_ENV_MEMORY.clear()
            prev = []
            for _ in range(200):
                spot = es.choose_env_spot(e, [ROOF, BAL], rng)
                env = es.choose_environment(e, spot, "P1" if e == APT else "R2", "Q1" if e == APT else "T3", rng)
                if prev:
                    for axis in ("city", "street", "light", "spot"):
                        self.assertNotEqual(env[axis], prev[-1][axis], axis)
                es.remember_environment(env)
                prev.append(env)
            self.assertEqual({x["light"] for x in prev}, set(es.EQ_ENV_AXES["light"]))
        # çığ hafızası deprem seçimini etkilemez (ve tersi)
        es._ENV_MEMORY[:] = [{"mountain": "x", "village": "y", "light": "z", "spot": ROOF}]
        es._EQ_ENV_MEMORY.clear()
        self.assertIn(es.choose_env_spot(APT, [ROOF, BAL], random.Random(1)), (ROOF, BAL))
        es.remember_environment({"city": es.EQ_EVENT_CITIES[APT][0], "street": "wide avenue",
                                 "light": "blue dawn light", "spot": ROOF})
        self.assertEqual(len(es._ENV_MEMORY), 1)
        self.assertEqual(len(es._EQ_ENV_MEMORY), 1)
        es._ENV_MEMORY.clear()
        es._EQ_ENV_MEMORY.clear()

    def test_100_productions_each_event(self):
        import core.creative_pipeline as cp
        for e in EQ:
            es._BEAT_MEMORY.clear()
            es._EQ_ENV_MEMORY.clear()
            b = es.EVENT_BEATS[e]
            msgs, tags, envs, most, first_pass = [], [], [], 0, 0
            with self.subTest(event=e):
                for _ in range(100):
                    scene = asyncio.run(cp.build_creative_scene("earthquake_disasters", e, [], [], eq_gpt(msgs)))
                    t, spec, sl = scene["trace"], scene["structure"]["spec"], scene["structure"]["slices"]
                    pair = (spec["beat_2"], spec["beat_3"])
                    self.assertEqual(es.final_prompt_issues(spec, sl, scene["prompt"], scene["story"]), [])
                    self.assertNotIn(pair, b["excluded_pairs"])
                    for x in pair:
                        if x in HIGH:
                            self.assertEqual(t["spot"], ROOF)
                    if tags:
                        self.assertNotEqual(pair[0], tags[-1][0])
                        self.assertNotEqual(pair[1], tags[-1][1])
                    env = t["environment"]
                    if envs:
                        for axis in ("city", "street", "light", "spot"):
                            self.assertNotEqual(env[axis], envs[-1][axis], axis)
                    self.assertIn(es.setting_line(env), scene["prompt"])
                    self.assertIn(f"WEATHER: {es.env_weather(env)}", msgs[-1])
                    self.assertEqual(scene["structure"]["environment"], es.environment_label(env))
                    no_neg = scene["prompt"].lower().replace("no readable signs, text or flags", "")
                    self.assertEqual(es.find_terms(LEAK, no_neg), [])
                    n = len(scene["prompt"].split())
                    most = max(most, n)
                    self.assertLessEqual(n, 175)
                    self.assertIsNone(t["vehicle"])
                    self.assertNotIn("VEHICLE:", msgs[-1])
                    self.assertIn("WORD BUDGET:", msgs[-1])
                    self.assertIn("in the street right below, in the lower half of the frame", msgs[-1])   # 22 Eki
                    first_pass += len(t["attempts"]) == 1
                    tags.append(pair)
                    envs.append(env)
                self.assertEqual({x["spot"] for x in envs}, {ROOF, BAL})
                self.assertGreaterEqual(len(set(tags)), 12)
                self.assertEqual(first_pass, 100)

    def _beat(self, bid):
        e = APT if bid[0] in "PQ" else OLD
        return es.EVENT_BEATS[e]["slice_2" if bid[0] in "PR" else "slice_3"][bid]

    def _terms(self, bid):
        e = APT if bid[0] in "PQ" else OLD
        return es.EVENT_BEATS[e]["slice_2" if bid[0] in "PR" else "slice_3"][bid]["terms"]

    def test_rejected_real_gpt_sentences_pass(self):
        # 14 Eki 11:19, eski sokak: 3 denemede de "seçilen olay görünmüyor" diye reddedilen gerçek GPT cümleleri
        for bid, sents in REJECTED_REAL.items():
            for t in sents:
                with self.subTest(beat=bid, text=t):
                    self.assertEqual(es.missing_term_groups(self._terms(bid), t), [])
                    for code, terms, *_ in es.EVENT_BANNED_WORDS[OLD]:
                        self.assertEqual(es.find_terms(terms, t), [])

    def test_free_paraphrases_pass(self):
        self.assertEqual(set(FREE), set(VALID))
        for bid, sents in FREE.items():
            e = APT if bid[0] in "PQ" else OLD
            beat = es.beat_text(e, "slice_2" if bid[0] in "PR" else "slice_3", bid).lower()
            self.assertGreaterEqual(len(sents), 5)
            for t in sents:
                with self.subTest(beat=bid, text=t):
                    self.assertEqual(es.missing_term_groups(self._terms(bid), t), [])
                    self.assertNotEqual(t.lower().rstrip("."), beat)
                    self.assertNotEqual(t.lower().split()[:4], beat.split()[:4])   # farklı kurulmuş
                    self.assertTrue(10 <= len(t.split()) <= 17)
                    for code, terms, *_ in es.EVENT_BANNED_WORDS[e]:
                        self.assertEqual(es.find_terms(terms, t), [])
                    self.assertEqual(es.find_terms(("camera", "video", "footage", "phone"), t), [])

    def test_no_false_positive_between_beats(self):
        # Bir maddenin cümlesi başka maddenin kapısından geçmez (örn. R3 cümlesi T2 sayılmaz, P1 cümlesi P4 sayılmaz).
        # İstisna: yasak çiftler (aynı görüntü bilerek iki dilimde yok: toz P1/Q2, R3/T1; komşu blok P3/Q1, P3/Q4;
        # çatı R2/T4; moloz R4/T3); bunlar aynı videoda hiç birlikte seçilmez.
        for e in EQ:
            ex = es.EVENT_BEATS[e]["excluded_pairs"]
            ex = ex | {(d, v) for v, d in ex}
            ids = [b for sl in ("slice_2", "slice_3") for b in es.EVENT_BEATS[e][sl]]
            for b in ids:
                for o in ids:
                    if o == b or (b, o) in ex:
                        continue
                    for t in FREE[o] + VALID[o] + REJECTED_REAL.get(o, []):
                        with self.subTest(beat=b, other=o, text=t):
                            # 18 Eki (2): "unless" de kapının parçası (Q5: tozlu üst kat çökmesi Q2'dir)
                            self.assertTrue(es.beat_missing(self._beat(b), t))
        self.assertTrue(es.missing_term_groups(self._terms("T7"), FREE["R3"][0]))   # 18 Eki (2): T2 çıktı
        self.assertTrue(es.missing_term_groups(self._terms("P4"), FREE["P1"][0]))

    def test_people_gate_unchanged(self):
        spec, sl = build(OLD, "R3", "T3")   # 18 Eki (2): T2 çıktı
        far = "Three people sprint away from the crumbling buildings, seeking safety."
        self.assertIn("slice_near_camera", {i["rule"] for i in es.slice_issues(spec, {**sl, "slice_1_rest": far})})
        for t in ("Three people run from the collapsing buildings in the street right below.",
                  "Three people run from the collapsing buildings just below in the street."):
            with self.subTest(text=t):
                self.assertNotIn("slice_near_camera",
                                 {i["rule"] for i in es.slice_issues(spec, {**sl, "slice_1_rest": t})})

    def test_100_productions_free_paraphrase(self):
        # 14 Eki (2): sahte GPT madde metnini değil 5 farklı serbest cümleden birini yazar; ilk denemede en az %90
        import core.creative_pipeline as cp
        rng = random.Random(11)
        # 22 Eki: GPT'ye "in the street right below, in the lower half of the frame" denir; korkuluk yok
        people = ["{w} people run from the collapsing buildings right below.",
                  "{w} residents flee in the street right below.",
                  "{w} people sprint away just below in the street.",
                  "{w} neighbours run in the street below as it shakes.",
                  "{w} people flee from the collapse just below."]
        inv = {es.beat_text(e, sl, b): b for e in EQ for sl in ("slice_2", "slice_3") for b in es.EVENT_BEATS[e][sl]}

        def gpt_factory():
            async def gpt(system, user, **kw):
                line = dict(l.split(": ", 1) for l in user.splitlines()
                            if l.startswith(("4-9s EVENT", "9-15s EVENT", "PEOPLE RUNNING AWAY")))
                w = line["PEOPLE RUNNING AWAY"].split()[0].capitalize()
                return {"slice_1_rest": rng.choice(people).format(w=w),
                        "slice_2": rng.choice(FREE[inv[line["4-9s EVENT"]]]),
                        "slice_3": rng.choice(FREE[inv[line["9-15s EVENT"]]])}
            return gpt
        for e in EQ:
            es._BEAT_MEMORY.clear()
            es._EQ_ENV_MEMORY.clear()
            first = 0
            with self.subTest(event=e):
                for _ in range(100):
                    scene = asyncio.run(cp.build_creative_scene("earthquake_disasters", e, [], [], gpt_factory()))
                    spec, sl = scene["structure"]["spec"], scene["structure"]["slices"]
                    self.assertEqual(es.final_prompt_issues(spec, sl, scene["prompt"], scene["story"]), [])
                    self.assertLessEqual(len(scene["prompt"].split()), 175)
                    first += len(scene["trace"]["attempts"]) == 1
                self.assertGreaterEqual(first, 90)

    def test_skeleton_texts(self):
        import core.prompt_generator as pg
        for e in EQ:
            s = sk.EVENT_SKELETONS[e]
            for spot in s["spots"]:
                story = sk.fill_skeleton(e, None, {"spot": spot, "weather": s["weather"][0], "count": 4,
                                                   "people": s["people"][0]})
                with self.subTest(event=e, spot=spot):
                    self.assertTrue(35 <= len(story.split()) <= 70, len(story.split()))
                    self.assertEqual(pg.event_fidelity_issues(e, story), [])
                    for code, terms, *_ in es.EVENT_BANNED_WORDS[e]:
                        self.assertEqual(es.find_terms(terms, story), [], story)


if __name__ == "__main__":
    unittest.main()
