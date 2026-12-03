#!/usr/bin/env python3
"""
Yapılandırılmış olay hattı (3 Eki 2026, Bahadır): kilit görsel, olay havuzları, esnek terimler, seçim, şema ve
Kie öncesi son denetim. KİLİT: havuz/terim/kilit görsel içerikleri Bahadır'ın onayıyla değişir. Ağ çağrısı yok.
"""
import os
import random
import re
import sys
import unittest
from unittest.mock import patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

import core.event_structure as es
import core.skeleton_pipeline as sk


# 3 Kas 2026 (toplu düzeltme): bu modül GPT'nin yazdığı dilim metnini (beat metni + dolgu, eş anlamlı varyantlar) kapılara
# sokar. Kilitsiz olaylarda üretimde 4-9s / 9-15s artık birebir havuz metni (es.VERBATIM_SLICES; tests/test_toplu_3kas.py
# sınar); burada diğer kapıların GPT metnine davranışı ölçüldüğü için birebir dilim kapısı modül boyunca KAPALI (HEAD
# davranışı).
_VERBATIM_OFF = patch.dict(es.VERBATIM_SLICES, {e: False for e in es.VERBATIM_SLICES})


def setUpModule():
    _VERBATIM_OFF.start()


def tearDownModule():
    _VERBATIM_OFF.stop()


def assert_frame_camera(tc, scene):
    """21 Eki (Aşama 4): prompt'taki kamera cümlesi spec'teki kadrajdan kurulanla aynı; kamera noktası kendi/ödünç
    spotsa onun yeri cümlede geçer."""
    import core.frame_axis as fx
    spec = scene["structure"]["spec"]
    f = spec["frame"]
    fire_env = es.fire_env_of_spot(spec["spot"]) if spec["event"] == es.FIRE_TORNADO else None
    suffix = sk.style_suffix(spec["event"], spec["ship"], spec["spot"], spec["view"], spec.get("setting"),
                             spec.get("volc_env"), f, fire_env, spec.get("scene_env"))
    tc.assertEqual(scene["style_suffix"], suffix)
    tc.assertIn(suffix, scene["prompt"])
    pos = f.get("pos_spot")
    if pos and fx.SPOT_FRAME[spec["event"]][pos][2]:
        # 30 Eki: mod A ve yerli nokta eski kamera cümlesini kullanır (frame_camera -> legacy). Ateş hortumunun iki
        # noktasında o cümle 21 Eki'de bütçe için kısaldı ("above a wooded area"), kadraj tablosunun metnini içermez;
        # test bu durumda yanlış kırmızı veriyordu (200 tohumda 15)
        legacy = f.get("mode") == "A" or fx.native(spec["event"], pos)[1] == fx.NATIVE
        tc.assertIn(sk.CAMERA_SPOTS[pos] if legacy and pos in sk.CAMERA_SPOTS else fx.SPOT_FRAME[spec["event"]][pos][2],
                    scene["prompt"])

FLOOD = es.FLOOD
TIDAL = es.TIDAL
B = es.EVENT_BEATS[FLOOD]
BT = es.EVENT_BEATS[TIDAL]


def cap(s):
    return s[0].upper() + s[1:]


def combo(view="riviera", tag=None, spot="downtown city center", event=FLOOD):
    place = f"{spot}#{view}" + (f"#{tag}" if tag else "")
    return f"urban_city_disasters|none|{event.lower()}|{place}|bystander_handheld"


S1 = "It swallows the curbs and pours between the parked cars."
S1_TIDAL = "It smashes over the railings as {word} pedestrians run from the wave."
PAD = " in the churning brown water"


def s1_tidal(people):
    return S1_TIDAL.format(word=es.NUMBER_WORDS[people])


# 3 Kas (Aşama 3): selde de kaçan kişi sayısı (insan ekseni); kişi sayılı sel insan cümlesi
S1_FLOOD = "It swallows the curbs as {word} pedestrians run from the water."


def s1_flood(people):
    return S1_FLOOD.format(word=es.NUMBER_WORDS[people])


def fake_slices(b2, b3, vehicle, event=FLOOD, s1=S1):
    s2 = cap(es.beat_text(event, "slice_2", b2, vehicle))
    s3 = cap(es.beat_text(event, "slice_3", b3, vehicle))   # 3 Kas: selde 9-15s'de de araçlı beat (D13, D18)
    if len(s2.split()) < 12:
        s2 += PAD
    if len(s3.split()) < 12:
        s3 += PAD
    return {"slice_1_rest": es.clean_slice(s1), "slice_2": es.clean_slice(s2), "slice_3": es.clean_slice(s3)}


def build(b2="V1", b3="D2", view="us_coastal_town", spot="Downtown city center", vehicle="pickup truck", event=FLOOD,
          people=5):
    people = people if es.has_people_rule(event) else None
    spec = es.build_spec(event, None, spot, view, b2, b3, vehicle, people)
    slices = fake_slices(b2, b3, vehicle, event, s1_tidal(people) if event == TIDAL
                         else s1_flood(people) if event == FLOOD else S1)
    return spec, slices, es.assemble_prompt(spec, slices)


def slices_from_message(user):
    """Sahte GPT (yapılandırılmış hat): kullanıcı mesajındaki 4-9s / 9-15s olaylarını ve kaçan kişi sayısını (N)
    dilim olarak döndürür."""
    line = dict(l.split(": ", 1) for l in user.splitlines()
                if l.startswith(("4-9s EVENT", "9-15s EVENT", "PEOPLE RUNNING AWAY")))
    s2, s3 = cap(line["4-9s EVENT"]), cap(line["9-15s EVENT"])
    if len(s2.split()) < 12:
        s2 += PAD
    if len(s3.split()) < 12:
        s3 += PAD
    word = line["PEOPLE RUNNING AWAY"].split()[0]
    return {"slice_1_rest": S1_TIDAL.format(word=word), "slice_2": s2 + ".", "slice_3": s3 + "."}


class TestPeopleNotNearCamera(unittest.TestCase):
    """22 Eki 2026, Bahadır (genel kalite devam): çığ, deprem ve ateş hortumunda kaçanlar aşağıdaki sokakta, karenin alt
    yarısında; GPT ipucunda ve kod yedeğinin insan cümlelerinde korkuluk / teras / balkon geçmez."""
    EVENTS = es.AVALANCHE_EVENTS + es.EARTHQUAKE_EVENTS + (es.FIRE_TORNADO,)
    NEAR_CAMERA = ("railing", "terrace", "balcony")

    def test_six_events(self):
        self.assertEqual(len(self.EVENTS), 6)

    def test_fallback_people_sentences(self):
        pools = [es.FALLBACK_PEOPLE[e] for e in self.EVENTS if e != es.FIRE_TORNADO]
        pools += list(es.FALLBACK_PEOPLE_FIRE_ENV.values())
        for pool in pools:
            for t in pool:
                for w in self.NEAR_CAMERA:
                    self.assertNotIn(w, t.lower(), t)
                self.assertTrue(es.find_terms(es._FIRE_TOR_NEAR, t), t)   # yakınlık kontrolü kabul eder

    def test_gpt_hint(self):
        import core.skeleton_pipeline as sk
        for e in self.EVENTS:
            spot = sk.view_spots(e, None)[0]
            pair = sorted(es.allowed_pairs(e, None, spot))[0]
            veh = es.event_vehicles(e, None)[0][0] if es.uses_vehicle(e) else None
            spec = es.build_spec(e, None, spot, None, *pair, veh, sk.count_range(e, None)[0])
            line = es.people_line(spec)
            self.assertIn("in the street right below, in the lower half of the frame", line, e)
            for w in self.NEAR_CAMERA:
                self.assertNotIn(w, line.lower(), e)
            self.assertNotIn("close by", line)

    def test_near_terms_accept_street_below_and_lower_half(self):
        for w in self.NEAR_CAMERA:
            self.assertFalse([t for t in es._AVA_NEAR if w in t], w)
        for t in ("Four people flee in the street right below.", "Four people run in the lower half of the frame.",
                  "Four people sprint off just below."):
            self.assertTrue(es.find_terms(es._AVA_NEAR, t), t)
        for t in ("Four people flee near the railing.", "Four people run down the avenue.",
                  "Four people run far away across the valley."):
            self.assertFalse(es.find_terms(es._AVA_NEAR, t), t)


class TestLockedData(unittest.TestCase):
    def test_key_visual_and_labels(self):
        # 4 Kas: Özgürlük Anıtı kilit cümlesi tests/test_sel_ozgurluk_4kas.py'de
        self.assertEqual({k: v for k, v in es.EVENT_KEY_VISUAL.items() if k != es.LIBERTY}, {
            FLOOD: "A waist-high wall of brown muddy floodwater surges into the street.",
            # 4 Eki, Bahadır onayı
            TIDAL: "A towering brown tidal wave thick with debris crashes over the waterfront onto the coastal street.",
            # 4 Eki, TASLAK (Bahadır hazırlığı, onay bekliyor): heyelan
            # 21 Eki (genel kalite): çamur dokusu ("mud" geçen ilk ifade)
            es.MUDSLIDE: "A massive torrent of thick brown mud full of rocks, branches and debris is already bursting down the "
                         "drenched steep street in pouring rain.",   # 3 Kas (Aşama 5)
            es.SLOPE: "The saturated slope collapses and a fast torrent of thick brown mud full of rocks, branches and "
                      "debris surges across the road.",
            es.VILLAGE: "A massive torrent of thick brown mud full of rocks, branches and debris bursts through the "
                        "drenched hillside village.",
            # 4 Eki, TASLAK (Bahadır hazırlığı, onay bekliyor): hortum
            es.LANDFALL: "A violent tornado makes landfall on the waterfront, tearing roofs and signs into the air.",
            # 4 Eki, Bahadır: marina yeniden tasarımı
            # 1 Ara 2026 (3), Bahadır: "and umbrellas" çıktı
            es.MARINA_TORNADO: "A violent tornado tears in from the sea onto the marina quay, ripping palms off the "
                               "ground.",
            es.AVENUE: "A violent tornado sweeps down a palm-lined coastal avenue, hurling signs, branches and debris "
                       "along the road.",
            # 8 Eki, TASLAK: yangın kilit cümleleri (Bahadır'ın metni birebir; TestFireStructure ayrıca kilitler)
            es.WILDFIRE: "A towering wall of flames sweeps down the forested slope and slams into the edge of the "
                         "neighborhood, igniting roofs and trees.",
            es.FACADE_FIRE: "Flames race up the glass facade of a tower, blowing out windows and raining burning "
                            "debris onto the street.",
            # 15 Eki (2), Bahadır: dev hortum, ölçek kıyası. 16 Eki: ortam ekseni, bu ilk ortamın cümlesi
            # (tests/test_fire_tornado_gate.py üç ortamı ayrıca kilitler)
            es.FIRE_TORNADO: es.FIRE_TOR_ENVS["forest_edge"]["key"],   # 18 Eki (2): dönen huni
            # 10 Eki, Bahadır onayı: helikopter (TestHelicopter ayrıca kilitler)
            es.HELICOPTER: es.EVENT_KEY_VISUAL[es.HELICOPTER],   # 31 Eki (3): su tarifi (TestHelicopter kilitler)
            # 10 Eki, Bahadır: volkan (TestVolcano ayrıca kilitler)
            es.ERUPTION: "The volcano erupts above a village, a shockwave blowing out windows along the street as an ash "
                         "column towers into the sky.",
            es.PYROCLASTIC: "A pyroclastic cloud races down the volcano’s flank and slams into the street.",   # 31 Eki (2)
            es.VOLCANIC_BOMBS: "Glowing volcanic bombs streak down from the erupting volcano and slam into the "
                               "street, punching through roofs and igniting cars.",
            # 13 Eki, Bahadır: çığ (tests/test_avalanche.py ayrıca kilitler)
            es.AVALANCHE_VILLAGE: es.EVENT_KEY_VISUAL[es.AVALANCHE_VILLAGE],
            es.AVALANCHE_SKI: es.EVENT_KEY_VISUAL[es.AVALANCHE_SKI],
            es.AVALANCHE_FOREST: es.EVENT_KEY_VISUAL[es.AVALANCHE_FOREST],
            # 14 Eki, Bahadır: deprem (tests/test_earthquake.py ayrıca kilitler)
            es.EARTHQUAKE_APARTMENT: es.EVENT_KEY_VISUAL[es.EARTHQUAKE_APARTMENT],
            es.EARTHQUAKE_OLD_STREET: es.EVENT_KEY_VISUAL[es.EARTHQUAKE_OLD_STREET],
            # 29 Eki, Bahadır: meteor (tests/test_meteor.py ayrıca kilitler)
            es.METEOR: es.EVENT_KEY_VISUAL[es.METEOR],
        })
        self.assertEqual(es.SLICE_LABELS, ("0-4s", "4-9s", "9-15s"))
        self.assertEqual(es.SLICE_FIELDS, ("slice_1_rest", "slice_2", "slice_3"))
        # 4 Eki, Bahadır onayı: 6-14/10-20/40-60'tan genişletildi
        self.assertEqual(es.SLICE_WORDS, {"slice_1_rest": (6, 18), "slice_2": (10, 24), "slice_3": (10, 24)})
        self.assertEqual(es.TOTAL_WORDS, (40, 70))
        self.assertEqual(es.RECENT_BEAT_BLOCK, 3)

    def test_pools_locked(self):
        self.assertEqual({k: v["text"] for k, v in B["slice_2"].items()}, {
            "V1": "the {vehicle} is caught by the current, turns sideways and is dragged down the street",
            "V2": "the {vehicle} is swept into another parked car and both are shoved along",
            "V3": "the {vehicle} is lifted off its wheels and spun around",
            "V4": "the {vehicle} is pushed onto the sidewalk and slams into a lamppost",
            "V5": "the {vehicle} tips over onto its side in the current",
            # 30 Eki, Bahadır (Aşama B): V6, V7, V8 yeni metin
            "V6": "the {vehicle} is shoved into the side of a parked city bus and crumples against it",   # 30 Eki (2)
            "V7": "the {vehicle} is rammed against a building wall, crumpling its whole front end",
            "V8": "the {vehicle} is swept into the front of a corner shop and the brick wall caves in",
            # 3 Kas (sel su kontrolü): yeni öğeler (DENEME)
            "V9": "the {vehicle} is shoved hard against the side of a parked city bus and pinned there",
            "V10": "the {vehicle} is rammed against a building front and pinned there by the current",
            "V11": "the {vehicle} is swept into a corner shop and its doors burst open as water pours inside",
            "V12": "the {vehicle} floats free and is carried fast down the middle of the street",
        })
        self.assertEqual({k: v["text"] for k, v in B["slice_3"].items()}, {
            # 17 Eki (temizlik turu): D1, D6, D7 çıktı (es.RETIRED_BEATS)
            "D2": "a lamppost topples into the current",
            "D3": "a street tree is uprooted and carried along",
            "D4": "a dumpster tumbles down the street and smashes into a parked car",
            "D5": "a city bus is shoved sideways by the current",
            "D8": "a car is lifted off the road and spins away downstream",
            # 18 Eki (2): Parti 2
            "D9": "the flood bursts through the ground floor of a building across the street",
            # 3 Kas (Aşama 2): D2, D4, V4 pasif (es.DISABLED_BEATS); D10 deneme
            # 3 Kas (sel su kontrolü): D10 kısaldı; yeni öğeler (DENEME)
            "D10": "the current shoves parked cars into a shopfront and its wall caves in",
            "D12": "the current piles a row of parked cars against the front of a shop",
            "D13": "the street becomes a fast brown river and the {vehicle} is carried away toward the intersection",
            "D14": "the current pushes a parked city bus against a shopfront and floodwater pours in through its doors",
            "D15": "the flood bursts open a row of shop shutters and pours into the stores",
            "D16": "the surge tears the ground-floor fronts off the shops across the street",
            "D17": "the surge tips a city bus onto its side and pushes it along the street",
            "D18": "the surge slams the {vehicle} into a building front and the shopfront caves in around it",
        })
        self.assertEqual(B["excluded_pairs"], {("V3", "D8"), ("V4", "D2"), ("V7", "D9"),   # 18 Eki (2): D9
                                               ("V6", "D5"),   # 30 Eki (3): şehir otobüsü iki kez
                                               ("V8", "D10"), ("V2", "D10"),   # 3 Kas
                                               # 3 Kas (sel su kontrolü): aynı hedef iki kez + bütçe (V11, D13)
                                               ("V9", "D5"), ("V9", "D14"), ("V9", "D17"), ("V11", "D10"),
                                               ("V11", "D12"), ("V11", "D14"), ("V11", "D15"), ("V11", "D16"),
                                               ("V11", "D18"), ("V10", "D18"), ("V12", "D13"), ("V2", "D12"),
                                               ("V11", "D13")})
        self.assertEqual(B["excluded_views"], {})
        self.assertEqual(B["excluded_spots"], {})

    def test_vehicles_match_views(self):
        self.assertEqual(set(es.REGION_VEHICLES), set(sk.REGION_VIEWS))
        self.assertEqual({v: [n for n, _ in l] for v, l in es.REGION_VEHICLES.items()}, {
            # 3 Kas (sel su kontrolü): tek kahraman araç, ayrışan renk
            "gulf_metropolis": ["red SUV", "yellow pickup truck", "blue sedan"],
            "north_african_coast": ["red SUV", "yellow pickup truck", "green delivery van"],
            "us_coastal_town": ["yellow pickup truck", "red SUV", "blue sedan"],
            "north_european_seaside": ["red SUV", "orange delivery truck", "green delivery van"],
            "riviera": ["red SUV", "yellow pickup truck", "green delivery van"],
            "east_asian_coast": ["red SUV", "orange box truck", "green delivery van"],
        })

    def test_prompt_limit_below_seedance(self):
        # Kie seedance-2-fast: prompt en fazla 20000 karakter (doküman, 4 Eki). Bizim sınırımız çok altında.
        self.assertEqual(es.SEEDANCE_PROMPT_LIMIT, 20000)
        self.assertEqual(es.MAX_PROMPT_CHARS, 1400)
        self.assertLess(es.MAX_PROMPT_CHARS, es.SEEDANCE_PROMPT_LIMIT)

    def test_structured_events(self):
        # 4 Eki: kıyı dev dalga da yapılandırılmış hatta; diğer olaylar eski yolda
        self.assertEqual(es.structured_events(), (FLOOD, TIDAL, es.MUDSLIDE, es.SLOPE, es.VILLAGE,
                                                  es.LANDFALL, es.MARINA_TORNADO, es.AVENUE,
                                                  es.WILDFIRE, es.FACADE_FIRE, es.FIRE_TORNADO,   # 8 Eki
                                                  es.HELICOPTER,   # 10 Eki
                                                  es.ERUPTION, es.PYROCLASTIC, es.VOLCANIC_BOMBS,   # 13 Eki: lav çıktı
                                                  *es.AVALANCHE_EVENTS,   # 13 Eki: çığ
                                                  *es.EARTHQUAKE_EVENTS,   # 14 Eki: deprem
                                                  es.METEOR,   # 29 Eki: meteor
                                                  es.LIBERTY))   # 4 Kas: Özgürlük Anıtı
        self.assertEqual(TIDAL, "Tidal wave surges over a coastal city street")
        self.assertFalse(es.is_structured("Rogue wave breaks over the rail onto the pool deck"))


class TestFlexibleTerms(unittest.TestCase):
    """Her olay: kendi cümlesi + doğal varyantlar geçer (farklı kelime seçimi boşa ret olmasın)."""

    OK = {
        "V1": ["The white SUV is caught by the current, turns sideways and is dragged down the street.",
               "The current catches the sedan, swings it broadside and drags it along the street.",
               "The pickup truck spins side-on in the torrent and is swept down the road.",
               "Caught by the flow, the SUV twists sideways and slides down the street."],
        "V2": ["The small car is swept into another parked car and both are shoved along.",
               "The current slams the hatchback against a second parked car, pushing both down the street.",
               "The delivery van crashes into the next parked car and the two are carried along."],
        "V3": ["The sedan is lifted off its wheels and spun around.",
               "The water heaves the pickup truck off the ground and it whirls around.",
               "The SUV is picked up by the torrent and rotates in the brown water."],
        "V4": ["The compact car is pushed onto the sidewalk and slams into a lamppost.",
               "The current shoves the small van over the curb into a streetlight.",
               "The hatchback is forced onto the pavement and hits a light pole."],
        "V5": ["The small car tips over onto its side in the current.",
               "The delivery van topples onto its side as the water hits it.",
               "The current flips the sedan and it rolls over in the flow.",
               "The SUV overturns in the brown water."],
        # 30 Eki (Aşama B): V6, V7, V8 yeni metne göre
        "V6": ["The pickup truck is shoved into the side of a parked city bus and crumples against it.",
               "The current slams the sedan into a parked bus and its front crumples.",
               "The water rams the SUV against the side of a city bus, crushing its hood."],
        "V7": ["The delivery van is rammed against a building wall, crumpling its whole front end.",
               "The current slams the sedan into the front of a house and its hood crumples.",
               "The water smashes the SUV against a shopfront facade, crushing its front."],
        "V8": ["The small car is swept into the front of a corner shop and the brick wall caves in.",
               "The current hurls the sedan into a shopfront and the wall collapses.",
               "The flood rams the hatchback into a corner store and its front wall gives way."],
        "D2": ["A lamppost topples into the current.",
               "A streetlight snaps and falls into the brown water.",
               "The light pole bends and goes down into the flood."],
        "D3": ["A street tree is uprooted and carried along.",
               "The water rips a tall tree out of the sidewalk and sweeps it away.",
               "A tree topples and is carried down the street."],
        "D4": ["A dumpster tumbles down the street and smashes into a parked car.",
               "A green trash bin rolls through the water and slams into a car.",
               "A metal waste container barrels down the road."],
        "D5": ["A city bus is shoved sideways by the current.",
               "The water pushes a bus across the street.",
               "A bus skids sideways in the torrent."],
        # 18 Eki (2): Parti 2
        "D9": ["The flood bursts through the ground floor of a building across the street.",
               "The brown water smashes into a shopfront and pours into the building.",
               "The torrent breaks through the doorway of a house and floods it."],
        # 3 Kas (Aşama 2): D10 deneme
        "D10": ["The current shoves a row of parked cars into the front of a shop and its wall caves in.",
                "The flood pushes the parked cars into a storefront and the wall collapses.",
                "The water rams a line of vehicles into a shop and its brick wall gives way."],
        "D8": ["A car is lifted off the road and spins away downstream.",
               "The water heaves a parked sedan off the ground and it spins away.",
               "A van is picked up by the flood and whirls down the street."],
        # 3 Kas (sel su kontrolü): yeni öğeler
        "V9": ["The SUV is shoved hard against the side of a parked city bus and pinned there.",
               "The current slams the sedan into a parked bus and holds it trapped there."],
        "V10": ["The van is rammed against a building front and pinned there by the current.",
                "The water crashes the sedan into a shopfront and keeps it wedged there."],
        "V11": ["The SUV is swept into a corner shop and its doors burst open as water pours inside.",
                "The current drives the van into a store and the doors break as the flood rushes in."],
        "V12": ["The truck floats free and is carried fast down the middle of the street.",
                "The sedan drifts loose and is swept along the street."],
        "D12": ["The current piles a row of parked cars against the front of a shop.",
                "The water jams a line of vehicles against a storefront."],
        "D13": ["The street becomes a fast brown river and the SUV is carried away toward the intersection.",
                "The flood turns the road into a river and sweeps the van away."],
        "D14": ["The current pushes a parked city bus against a shopfront and floodwater pours in through its doors.",
                "The water shoves a bus into a storefront and the flood rushes inside."],
        "D15": ["The flood bursts open a row of shop shutters and pours into the stores.",
                "The water breaks the shutters of a shop and rushes inside."],
        "D16": ["The surge tears the ground-floor fronts off the shops across the street.",
                "The water rips the front off a shop across the road."],
        "D17": ["The surge tips a city bus onto its side and pushes it along the street.",
                "The water topples a bus on its side and drags it down the road."],
        "D18": ["The surge slams the SUV into a building front and the shopfront caves in around it.",
                "The water smashes the van into a storefront and the wall collapses around it."],
    }
    # Olayı göstermeyen dilimler kalmalı
    BAD = {
        "V1": "The sedan sits in the water as rain falls.",
        "V4": "The compact car is pushed onto the sidewalk.",
        "V5": "The small car shakes in the current.",
        "V6": "The hatchback rocks in place as water rushes past.",
        "D2": "A tree falls into the brown water.",
        "D4": "A parked car rolls down the street.",
        "D5": "A truck is shoved sideways by the current.",
    }

    def slot(self, bid):
        return "slice_2" if bid.startswith("V") else "slice_3"

    def test_every_beat_has_variants(self):
        self.assertEqual(set(self.OK), set(B["slice_2"]) | set(B["slice_3"]))

    def test_canonical_and_variants_pass(self):
        for bid, sentences in self.OK.items():
            groups = B[self.slot(bid)][bid]["terms"]
            canonical = cap(es.beat_text(FLOOD, self.slot(bid), bid, "white SUV"))
            for s in [canonical] + sentences:
                with self.subTest(beat=bid, text=s):
                    self.assertEqual(es.missing_term_groups(groups, s), [])

    def test_wrong_event_fails(self):
        for bid, s in self.BAD.items():
            with self.subTest(beat=bid):
                self.assertTrue(es.missing_term_groups(B[self.slot(bid)][bid]["terms"], s))

    def test_vehicle_terms(self):
        cases = {("gulf_metropolis", "white SUV"): "The white SUV spins.",
                 ("us_coastal_town", "pickup truck"): "The truck spins.",
                 ("riviera", "delivery van"): "The van spins.",
                 ("east_asian_coast", "box truck"): "The box truck spins.",
                 ("north_african_coast", "large SUV"): "The big SUV spins."}
        for (view, v), text in cases.items():
            with self.subTest(vehicle=v):
                self.assertTrue(es.find_terms(es.vehicle_terms(view, v), text))
        self.assertFalse(es.find_terms(es.vehicle_terms("riviera", "delivery van"), "The car spins."))


class TestExhaustive(unittest.TestCase):
    """Tüm izinli olay çiftleri × tüm görünümler × görünüme uyan tüm çekim noktaları × görünümün tüm araçları:
    kurulan her prompt son denetimden geçer, kilit görsel ve etiket sırası doğru."""

    def test_all_combinations_pass_final_check(self):
        n = 0
        head = f"0-4s: {es.EVENT_KEY_VISUAL[FLOOD]} "
        longest = 0
        for view in sk.REGION_VIEWS:
            for spot in sk.view_spots(FLOOD, view):
                pairs = es.allowed_pairs(FLOOD, view, spot)
                self.assertTrue(pairs)
                for b2, b3 in pairs:
                    for vehicle, _ in es.REGION_VEHICLES[view]:
                        spec, slices, prompt = build(b2, b3, view, spot, vehicle)
                        issues = es.final_prompt_issues(spec, slices, prompt, es.assemble_story(spec, slices))
                        # 3 Kas (sel su kontrolü): bu test VERBATIM kapalı ve GPT tarzı (havuz + dolgu) dilimle kurar;
                        # D18 (araç dükkân önüne, dükkân çöker) bu biçimde D10'a benzer. Üretimde selde VERBATIM açık,
                        # D18 havuz metniyle geçer (test_sel_su_3kas.TestFallbackEveryPair)
                        issues = [i for i in issues if not (b3 == "D18" and i["rule"] == "beat_other_object"
                                                            and "(D10)" in i["missing"])]
                        if issues:
                            self.fail(f"{view}/{spot}/{b2}+{b3}/{vehicle}: {issues}\n{prompt}")
                        self.assertTrue(prompt.startswith(head))
                        i = [prompt.index(f"{l}: ") for l in es.SLICE_LABELS]
                        self.assertEqual(i, sorted(i))
                        longest = max(longest, len(prompt))
                        n += 1
        # 18 Eki (2): D9 eklendi; 30 Eki (3): (V6, D5) çıktı, 44 çift. 3 Kas (Aşama 2): V4, D2, D4 pasif, D10 + 2
        # hariç çift: 30 çift × 3 araç. 3 Kas (sel su kontrolü): 6 × 9 aktif öğe, 14 hariç çift: 40 çift.
        # 3 Kas (sel doğrulama): SEL_DOGRULAMA açıkken D5 pasif (5 çift az): 35 çift
        self.assertEqual(n, 18 * (35 if es.sel_dogrulama_on(FLOOD) else 40) * 3)
        self.assertLess(longest, es.MAX_PROMPT_CHARS)

    def test_longest_realistic_story_fits(self):
        # 70 kelime, kelime başına 7 harf (ölçülen ortalama 5,58) + en uzun stil eki: sınırın altında
        spec = es.build_spec(FLOOD, None, "Downtown city center", "east_asian_coast", "V1", "D3", "large SUV", 5)
        w = "abcdefg"
        slices = {"slice_1_rest": es.clean_slice(" ".join([w] * 18)),
                  "slice_2": es.clean_slice("the large SUV sideways dragged " + " ".join([w] * 15)),
                  "slice_3": es.clean_slice("row cars ripped " + " ".join([w] * 18))}
        self.assertEqual(len(es.plain_story(spec, slices).split()), 70)
        self.assertLess(len(es.assemble_prompt(spec, slices)), es.MAX_PROMPT_CHARS)

    def test_total_words_replace_general_length_rule(self):
        import core.creative_pipeline as cp
        spec = es.build_spec(FLOOD, None, "Downtown city center", "us_coastal_town", "V1", "D2", "pickup truck", 5)
        pad = " ".join(["brown"] * 8)
        sl = {"slice_1_rest": es.clean_slice("It swallows the curbs as five pedestrians run from the " + pad),
              "slice_2": es.clean_slice("The pickup truck is caught by the current, turns sideways and is dragged "
                                        "down the street " + pad[:17]),
              "slice_3": es.clean_slice("A lamppost topples into the current and crashes into the churning water " + pad)}
        n = len(es.plain_story(spec, sl).split())
        self.assertTrue(60 < n <= 70, n)
        # 21 Eki (Aşama 5): sel 175 tavanlı; bu uzun stil ekiyle 70 kelime tavanı aşar (tavan kuralı, uzunluk değil)
        rules = [i["rule"] for i in es.final_prompt_issues(spec, sl, es.assemble_prompt(spec, sl))]
        self.assertEqual([r for r in rules if r != "volcano_prompt_words"], [])
        self.assertEqual(rules == ["volcano_prompt_words"],
                         len(es.assemble_prompt(spec, sl).split()) > es.max_prompt_words(FLOOD))   # 3 Kas: selde 185
        self.assertNotIn("length", [i["rule"] for i in cp.structured_issues(spec, sl, [])])
        # diğer olaylarda genel 40-60 aynen
        self.assertIn("length", [i["rule"] for i in cp.story_rule_issues(
            "Rogue wave breaks over the rail onto the pool deck", None, " ".join(["wave"] * 65))])
        # 70 üstü yapılandırılmış olayda kalır (3 Kas: selde 80 üstü)
        sl2 = {**sl, "slice_3": es.clean_slice(sl["slice_3"] + " " + " ".join(["water"] * 16))}
        self.assertIn("total_words", [i["rule"] for i in es.final_prompt_issues(spec, sl2, es.assemble_prompt(spec, sl2))])

    def test_prompt_chars_feedback_in_quality_gate(self):
        spec = es.build_spec(FLOOD, None, "Downtown city center", "east_asian_coast", "V1", "D2", "large SUV", 5)
        long = "extraordinarilyextraordinarily"
        sl = {"slice_1_rest": es.clean_slice(" ".join([long] * 8)),
              "slice_2": es.clean_slice("The large SUV turns sideways and is dragged " + " ".join([long] * 8)),
              "slice_3": es.clean_slice("A lamppost topples into the current " + " ".join([long] * 8))}
        issue = [i for i in es.slice_issues(spec, sl) if i["rule"] == "prompt_chars"]
        self.assertEqual(len(issue), 1)
        self.assertIn("shorten the three fields", issue[0]["feedback"])
        final = [i for i in es.final_prompt_issues(spec, sl, es.assemble_prompt(spec, sl)) if i["rule"] == "prompt_chars"]
        self.assertEqual(len(final), 1)   # son denetimde de var (kapalı başarısızlık), çift değil


class TestSelection(unittest.TestCase):
    def test_combo_parse(self):
        self.assertEqual(es.beats_of_combo(combo(tag="V3+D5")), "V3+D5")
        self.assertIsNone(es.beats_of_combo(combo()))
        self.assertIsNone(es.beats_of_combo("bozuk"))
        self.assertEqual(sk.view_of_combo(combo(view="riviera")), "riviera")

    def test_excluded_never_chosen(self):
        rng = random.Random(1)
        for _ in range(400):
            p = es.choose_beats(FLOOD, "riviera", "Downtown city center", [], rng)
            self.assertNotIn(p, B["excluded_pairs"])
        # 17 Eki: D7 (çit) havuzdan çıktı, görünüm/nokta kısıtı onunla gitti
        self.assertNotIn("D7", B["slice_3"])
        self.assertIn("D7", es.RETIRED_BEATS[FLOOD])

    def setUp(self):
        # 3 Kas (sel su kontrolü): selde kanıtlı öğe 3 (V1, V2, D5); deneme payı (%50) ve kanıtlı çiftlerin derinlik-1
        # yedeği test_sel_su_3kas'ta. Buradaki testler LRU / son-3 engelinin mekaniğini rotasyon kapalıyken sınar.
        import core.proven_axes as pa
        es._BEAT_MEMORY.clear()
        self._rot = pa.ROTATION_ON
        pa.ROTATION_ON = False

    def tearDown(self):
        import core.proven_axes as pa
        pa.ROTATION_ON = self._rot
        es._BEAT_MEMORY.clear()

    def test_recent_beats_blocked(self):
        hist = [combo(tag="V1+D1"), combo(tag="V2+D2"), combo(tag="V3+D3")]
        rng = random.Random(2)
        for _ in range(200):
            b2, b3 = es.choose_beats(FLOOD, "riviera", "Downtown city center", hist, rng)
            self.assertNotIn(b2, {"V1", "V2", "V3"})
            self.assertNotIn(b3, {"D1", "D2", "D3"})
        # 4. eski üretim engellenmez (3 Kas: V4 pasif, V5 ile; sel su kontrolü: V5 pasif, V9 ile)
        hist = [combo(tag="V9+D5")] + hist
        seen = {es.choose_beats(FLOOD, "riviera", "Downtown city center", hist, rng)[0] for _ in range(300)}
        self.assertIn("V9", seen)
        self.assertNotIn("V4", seen)
        self.assertNotIn("V5", seen)

    def test_lru_cycles_all_pairs(self):
        # 18 Eki (2): 45 izinli çift (D9 eklendi). Son-3 engeli döngü sonunda birkaç çifti erteleyebilir; ölçüm (300
        # tohum): ilk tekrar en erken 34. üretimde, 45 üretimde en az 42 farklı çift. (17 Eki: 38 çift, 28 / 34.)
        pairs = es.allowed_pairs(FLOOD, "riviera", "Downtown city center")
        # 30 Eki (3): (V6, D5) çıktı (44). 3 Kas (Aşama 2): V4, D2, D4 pasif, D10 deneme (en fazla %20): 30 çift (25
        # kanıtlı). Kanıtlı final 4 (son-3 engeli 3'ünü eler): ölçüm (300 tohum) ilk tekrar en erken 12., 30 üretimde
        # en az 24 farklı çift
        # 3 Kas (sel su kontrolü): 6 × 9 aktif öğe, 14 hariç çift: 40 çift (rotasyon kapalı: saf LRU)
        # 3 Kas (sel doğrulama): SEL_DOGRULAMA açıkken D5 pasif: 35 çift
        self.assertEqual(len(pairs), 35 if es.sel_dogrulama_on(FLOOD) else 40)
        for seed in range(40):
            es._BEAT_MEMORY.clear()
            rng, hist, chosen = random.Random(seed), [], []
            for _ in range(len(pairs)):
                p = es.choose_beats(FLOOD, "riviera", "Downtown city center", hist, rng)
                chosen.append(p)
                hist.append(combo(tag=es.beat_tag(*p)))
            with self.subTest(seed=seed):
                self.assertEqual(len(set(chosen[:11])), 11)
                self.assertGreaterEqual(len(set(chosen)), 30)
                # 30 Eki (3): 44 çift; ölçüm (300 tohum): ilk tekrar en erken 33., 44 üretimde en az 41 farklı çift
                self.assertGreaterEqual(len(set(chosen)), 24)

    def test_memory_counts_unfinished(self):
        es.remember_beats(FLOOD, "V9+D5")   # 3 Kas (sel su kontrolü): V5 pasif, V9 ile
        self.assertEqual(es.beat_history(FLOOD, [combo(tag="V1+D1")]), ["V1+D1", "V9+D5"])
        for _ in range(50):
            b2, b3 = es.choose_beats(FLOOD, "riviera", "Downtown city center", [], random.Random())
            self.assertNotEqual(b2, "V9")
            self.assertNotEqual(b3, "D5")

    def test_other_event_history_ignored(self):
        hist = [combo(tag="V1+D1", event="Tidal wave surges over a coastal city street")]
        self.assertEqual(es.beat_history(FLOOD, hist), [])

    def test_no_candidates_raises(self):
        b = es.EVENT_BEATS[FLOOD]
        saved = b["excluded_pairs"]
        try:
            b["excluded_pairs"] = {(v, d) for v in b["slice_2"] for d in b["slice_3"]}
            with self.assertRaises(es.StructureError):
                es.choose_beats(FLOOD, "riviera", "Downtown city center", [])
        finally:
            b["excluded_pairs"] = saved

    def test_vehicle_from_view(self):
        for view, vehicles in es.REGION_VEHICLES.items():
            for _ in range(20):
                self.assertIn(es.choose_vehicle(view), [v for v, _ in vehicles])
        with self.assertRaises(es.StructureError):
            es.choose_vehicle("mars")


class TestSchemaParse(unittest.TestCase):
    GOOD = {"slice_1_rest": "It swallows the curbs and pours between the parked cars",
            "slice_2": "The pickup truck spins sideways and is dragged down the street!",
            "slice_3": "  A lamppost   snaps and falls into the brown water.  "}

    def test_schema_strict(self):
        s = es.SLICE_SCHEMA
        self.assertTrue(s["strict"])
        self.assertFalse(s["schema"]["additionalProperties"])
        # 21 Eki (Aşama 7): caption alanları aynı strict şemada (ek GPT çağrısı yok)
        from core.caption import CAPTION_FIELDS
        self.assertEqual(s["schema"]["required"], list(es.SLICE_FIELDS) + list(CAPTION_FIELDS))

    def test_good_cleaned(self):
        out = es.parse_slices(self.GOOD)
        self.assertEqual(out["slice_1_rest"], "It swallows the curbs and pours between the parked cars.")
        self.assertEqual(out["slice_2"], "The pickup truck spins sideways and is dragged down the street.")
        self.assertEqual(out["slice_3"], "A lamppost snaps and falls into the brown water.")

    def test_bad_raise(self):
        cases = {"liste": ["x"], "eksik": {k: v for k, v in self.GOOD.items() if k != "slice_3"},
                 "fazla": {**self.GOOD, "story": "x"}, "boş": {**self.GOOD, "slice_2": "   "},
                 "sayı": {**self.GOOD, "slice_2": 5}, "None": None}
        for name, raw in cases.items():
            with self.subTest(case=name):
                with self.assertRaises(es.StructureError):
                    es.parse_slices(raw)


class TestFinalCheckNegatives(unittest.TestCase):
    def codes(self, spec, slices, prompt, story=None):
        return {i["rule"] for i in es.final_prompt_issues(spec, slices, prompt, story)}

    def test_good(self):
        spec, slices, prompt = build()
        self.assertEqual(es.final_prompt_issues(spec, slices, prompt, es.assemble_story(spec, slices)), [])

    def test_key_visual_removed_or_changed(self):
        spec, slices, prompt = build()
        bad = prompt.replace("waist-high wall of brown muddy floodwater", "low wave of foam")
        self.assertTrue({"rebuild", "key_visual"} <= self.codes(spec, slices, bad))
        self.assertIn("key_visual", self.codes({**spec, "key_visual": "A wave."}, slices, prompt))

    def test_labels_tampered(self):
        spec, slices, prompt = build()
        self.assertIn("labels", self.codes(spec, slices, prompt.replace("4-9s: ", "")))
        self.assertIn("rebuild", self.codes(spec, slices, prompt.replace("4-9s:", "4–9s:")))
        sl = {**slices, "slice_3": "At 9-15s a lamppost snaps and falls into the brown water."}
        self.assertIn("slice_label", self.codes(spec, sl, es.assemble_prompt(spec, sl)))

    def test_suffix_tampered(self):
        spec, slices, prompt = build()
        self.assertIn("rebuild", self.codes(spec, slices, prompt.replace("no zoom, no cuts", "zoom in")))
        self.assertIn("suffix", self.codes({**spec, "suffix": spec["suffix"] + " Extra."}, slices, prompt))

    def test_story_mismatch(self):
        spec, slices, prompt = build()
        self.assertIn("rebuild_story", self.codes(spec, slices, prompt, "0-4s: something else"))

    def test_word_limits(self):
        spec, slices, _ = build()
        sl = {**slices, "slice_2": "The pickup truck spins sideways."}
        c = self.codes(spec, sl, es.assemble_prompt(spec, sl))
        self.assertIn("slice_words", c)
        # 3 Kas (sel su kontrolü): selde 4-9s en fazla 26 kelime
        sl = {**slices, "slice_2": es.clean_slice("The pickup truck turns sideways and is dragged " + "far " * 19)}
        self.assertIn("slice_words", self.codes(spec, sl, es.assemble_prompt(spec, sl)))   # 27 kelime
        sl = {**slices, "slice_2": es.clean_slice("The pickup truck turns sideways and is dragged " + "far " * 18)}
        self.assertNotIn("slice_words", self.codes(spec, sl, es.assemble_prompt(spec, sl)))   # 26 kelime sınırda

    def test_beat_and_vehicle_missing(self):
        spec, slices, _ = build("V4", "D3", vehicle="SUV")
        sl = {**slices, "slice_2": "The sedan is pushed onto the sidewalk and slams into a lamppost in the water."}
        self.assertIn("beat_vehicle", self.codes(spec, sl, es.assemble_prompt(spec, sl)))
        sl = {**slices, "slice_3": "A low wall collapses into the water as the street fills with debris."}
        # 16 Eki (hibrit hikâye): yumuşak kapı; D3'ün nesnesi (ağaç) yok
        self.assertIn("beat_object", self.codes(spec, sl, es.assemble_prompt(spec, sl)))

    def test_forbidden_words(self):
        spec, slices, _ = build()
        for word, rule in (("camera", "b_no_camera_words"), ("footage", "b_no_camera_words"),
                           ("about to", "c_no_meta_or_waiting"), ("harmlessly", "d_no_scale_reducers"),
                           ("floats", "d_no_scale_reducers")):
            sl = {**slices, "slice_1_rest": es.clean_slice(f"It swallows the curbs, {word} the parked cars")}
            with self.subTest(word=word):
                self.assertIn(rule, self.codes(spec, sl, es.assemble_prompt(spec, sl)))

    def test_newline_and_length(self):
        spec, slices, _ = build()
        sl = {**slices, "slice_1_rest": "It swallows the curbs\nand pours between the parked cars."}
        self.assertIn("slice_newline", self.codes(spec, sl, es.assemble_prompt(spec, sl)))
        long_spec = {**spec}
        prompt = es.assemble_prompt(long_spec, slices) + " x" * 800
        self.assertIn("prompt_chars", self.codes(spec, slices, prompt))

    def test_not_structured_event(self):
        with self.assertRaises(es.StructureError):
            es.build_spec("Rogue wave breaks over the rail onto the pool deck", None, "x", None, "V1", "D1", "car")


class TestTidal(unittest.TestCase):
    """4 Eki, Bahadır onayı: kıyı dev dalga selin yapısında. KİLİT: havuz ve yasaklar onaysız değişmez."""

    TIDAL_SPOTS = ["Coastal road below a seafront promenade", "Coastal street of low shopfronts",
                   "Coastal avenue behind a seawall"]

    def setUp(self):
        es._BEAT_MEMORY.clear()

    def test_pools_locked(self):
        self.assertEqual({k: v["text"] for k, v in BT["slice_2"].items()}, {
            "T1": "the {vehicle} is lifted and flung against a storefront",
            "T2": "the {vehicle} is carried down the street by the surge",   # 4 Eki: havalanma yok
            "T3": "the {vehicle} is slammed into the car parked ahead and both are shoved along",
            "T4": "the {vehicle} is hurled onto the roof of a parked car, crushing it flat",   # 30 Eki (Aşama B)
            "T5": "the {vehicle} tips over onto its side in the churning water",
            "T6": "the {vehicle} is pushed onto the sidewalk and slams into a lamppost",
            # 11 Kas (5), Bahadır: T7, T8 yeni metin (önceki T7 "...carried backwards down the street, bumping parked
            # cars", T8 "...driven into the front of a house and the porch collapses onto it")
            "T7": "the {vehicle} is swept into a row of parked cars and piles up against them",
            "T8": "the {vehicle} is swept against a parked city bus and pinned there by the current",   # 11 Kas (6)
        })
        self.assertEqual({k: v["text"] for k, v in BT["slice_3"].items()}, {
            "W1": "a row of parked vehicles is ripped loose one by one and washed away",
            "W2": "a lamppost topples into the surge",
            "W3": "a street tree is uprooted and carried along",
            "W4": "a roadside kiosk is torn off its base and swept away",
            "W5": "a city bus is shoved sideways by the surge",
            "W6": "a low wall collapses into the water",
            # 17 Eki (temizlik turu): W7 çıktı (es.RETIRED_BEATS)
            "W8": "a dumpster tumbles down the street and smashes into a parked car",
            # 3 Kas (Aşama 2): W2, W6, W8, T6 pasif; W9 deneme
            "W9": "the surge rams a floating car through the front of a seafront café and its wall caves in",
            # 11 Kas (B3): yapısal finaller (W3, W4 pasif)
            "W10": "the wave smashes through the front wall of a seafront house and pours inside",
            "W11": "the surge swallows the ground floors of a row of shopfronts and a roof caves in",
            "W12": "the surge tears a wooden beach café off its foundations and smashes it against the apartment blocks",
            "W13": "the surge caves in the front of a seafront restaurant and drags its terrace into the street",   # 11 Kas (5)
        })
        self.assertEqual(BT["excluded_pairs"], {("T6", "W2"), ("T2", "W1"), ("T8", "W1"), ("T3", "W8"),
                                                ("T1", "W9"), ("T8", "W9"), ("T3", "W9"),
                                                })   # 11 Kas (6): aktif öğeler arasında dışlama yok
        self.assertEqual(BT["excluded_views"], {})
        # Kamera seawall'un üstünde: "alçak duvar çöker" kameranın durduğu duvar gibi çizilir
        self.assertEqual(BT["excluded_spots"], {"W6": {"Coastal avenue behind a seawall"}})

    def test_spots_and_views(self):
        self.assertIn(TIDAL, sk.REGION_VIEW_EVENTS)   # araç bölge görünümünden gelir
        self.assertEqual(list(sk.EVENT_SKELETONS[TIDAL]["spots"]), self.TIDAL_SPOTS)
        self.assertEqual(sum(len(sk.view_spots(TIDAL, v)) for v in sk.REGION_VIEWS), 17)
        for view in sk.REGION_VIEWS:
            self.assertTrue(es.REGION_VEHICLES[view])

    def test_key_visual_passes_trigger_and_event_name(self):
        import core.creative_pipeline as cp
        self.assertEqual(cp.EVENT_REQUIRED[TIDAL], [])
        key = es.EVENT_KEY_VISUAL[TIDAL]
        found = {i["rule"] for i in cp.story_rule_issues(TIDAL, None, key)}
        self.assertNotIn("a_trigger_first", found)
        self.assertNotIn("e_event_and_ship_named", found)
        self.assertNotIn("required", found)
        # kilit cümle olmadan tetik kuralı kalır (kural gevşemedi)
        self.assertIn("a_trigger_first", {i["rule"] for i in cp.story_rule_issues(TIDAL, None, "Cars sit on the street.")})

    def test_canonical_terms_pass(self):
        for slot in ("slice_2", "slice_3"):
            for bid, beat in BT[slot].items():
                for view, vehicles in es.REGION_VEHICLES.items():
                    for vehicle, _ in vehicles:
                        text = cap(es.beat_text(TIDAL, slot, bid, vehicle))
                        with self.subTest(beat=bid, vehicle=vehicle):
                            self.assertEqual(es.missing_term_groups(beat["terms"], text), [])

    def test_variants_and_wrong_event(self):
        ok = {"T1": "The surge heaves the sedan up and hurls it into a shop window.",
              "T2": "The surge sweeps the pickup truck along the street.",
              # 30 Eki (Aşama B): T4, T8 yeni metne göre
              "T4": "The surge hurls the SUV onto the roof of a parked car and crushes it.",
              "T8": "The surge sweeps the sedan against a parked city bus and pins it there.",   # 11 Kas (6)
              "W1": "One after another, the parked cars are torn loose and washed away.",
              "W4": "A newsstand is ripped off its base and carried down the street.",
              "W8": "A green trash bin rolls through the water and slams into a car."}
        # 4 Eki, Bahadır: kuru provada reddedilen ifadeler artık geçer
        ok.update({"W1": "A sequence of parked vehicles is torn free, each swept away in a chaotic stream.",
                   # 11 Kas (5): T7 yeni anlam (park araç sırasına sürüklenip yığılır)
                   "T7": "The SUV is swept into a line of parked cars and piles up against them."})
        bad = {"T1": "The sedan is lifted by the water.",
               "T7": "The SUV drifts slowly down the empty street.",   # 11 Kas (5): park araç yok
               "T2": "The SUV is lifted on top of the surge.",
               "T6": "The SUV is pushed onto the sidewalk.",
               "W4": "A low wall collapses into the water."}
        for bid, s in ok.items():
            slot = "slice_2" if bid.startswith("T") else "slice_3"
            with self.subTest(ok=bid):
                self.assertEqual(es.missing_term_groups(BT[slot][bid]["terms"], s), [])
        for bid, s in bad.items():
            slot = "slice_2" if bid.startswith("T") else "slice_3"
            with self.subTest(bad=bid):
                self.assertTrue(es.missing_term_groups(BT[slot][bid]["terms"], s))

    def test_people_count_range(self):
        self.assertEqual(sk.count_range(TIDAL, None), (3, 6))
        self.assertEqual(sk.count_range(FLOOD, None), (3, 6))   # 3 Kas (Aşama 3): selde insan ekseni
        self.assertEqual(sk.EVENT_COUNT, {TIDAL: (3, 6), FLOOD: (3, 6), es.MUDSLIDE: (3, 6), es.SLOPE: (3, 6), es.VILLAGE: (3, 6),
                                          es.LANDFALL: (3, 6), es.MARINA_TORNADO: (6, 10),   # 3 Ara: marina 6-10
                                          es.AVENUE: (3, 6),
                                          # 8 Eki (TASLAK): yangın
                                          es.WILDFIRE: (3, 6), es.FACADE_FIRE: (3, 6),
                                          es.FIRE_TORNADO: (2, 3),   # 15 Eki (2): ön planda 2-3 kişi
                                          es.HELICOPTER: (3, 6),   # 10 Eki
                                          es.ERUPTION: (3, 6), es.PYROCLASTIC: (3, 6),
                                          es.VOLCANIC_BOMBS: (3, 6),
                                          **{e: (3, 6) for e in es.AVALANCHE_EVENTS},   # 13 Eki: çığ
                                          **{e: (3, 6) for e in es.EARTHQUAKE_EVENTS},   # 14 Eki: deprem
                                          es.METEOR: (3, 6),   # 29 Eki: meteor
                                          es.LIBERTY: (3, 6)})   # 4 Kas: Özgürlük Anıtı

    def test_slice_rules_locked(self):
        # selde dilim kapısı yok; heyelan (TASLAK) aynı mekanizma
        self.assertEqual(set(es.SLICE_RULES), {TIDAL, FLOOD, es.MUDSLIDE, es.SLOPE, es.VILLAGE,   # 3 Kas: sel
                                               es.LANDFALL, es.MARINA_TORNADO, es.AVENUE,
                                               es.WILDFIRE, es.FACADE_FIRE, es.FIRE_TORNADO,   # 8 Eki: yangın
                                               es.HELICOPTER,   # 10 Eki
                                               es.ERUPTION, es.PYROCLASTIC, es.VOLCANIC_BOMBS,
                                               *es.AVALANCHE_EVENTS,   # 13 Eki: çığ
                                               *es.EARTHQUAKE_EVENTS,   # 14 Eki: deprem
                                               es.METEOR, es.LIBERTY})   # 29 Eki: meteor; 4 Kas: anıt
        r = {x["rule"]: x for x in es.SLICE_RULES[TIDAL]}
        self.assertEqual(set(r), {"slice_flee", "slice_count"})
        self.assertEqual(r["slice_flee"]["terms"], ("run", "ran", "running", "flee", "fled", "fleeing", "sprint",
                                                    "scatter", "dash", "bolt", "race",
                                                    "scramble", "dart", "hurry"))
        self.assertTrue(r["slice_count"]["people"])
        self.assertNotIn("terms", r["slice_count"])   # terim koddan: spec'teki N'in kelimesi
        self.assertEqual(es.NUMBER_WORDS, {2: "two", 3: "three", 4: "four", 5: "five", 6: "six",   # 15 Eki (2)
                                           7: "seven", 8: "eight", 9: "nine", 10: "ten"})   # 3 Ara: marina 6-10
        self.assertEqual(r["slice_flee"]["feedback"], "'slice_1_rest' must show people running away from the wave.")
        self.assertEqual(r["slice_count"]["feedback"].format(word="five"),
                         "'slice_1_rest' must say that five people run away from the wave.")
        self.assertTrue(all(x["field"] == "slice_1_rest" for x in r.values()))

    def test_people_chosen_by_code(self):
        rng = random.Random(4)
        seen = {es.choose_people(TIDAL, None, rng) for _ in range(300)}
        self.assertEqual(seen, {3, 4, 5, 6})
        # 3 Kas (Aşama 3): selde de kişi sayısı koddan (3-6)
        self.assertEqual({es.choose_people(FLOOD, None, rng) for _ in range(300)}, {3, 4, 5, 6})
        spec = es.build_spec(TIDAL, None, "Coastal avenue behind a seawall", "riviera", "T2", "W3", "large SUV", 4)
        self.assertEqual(spec["people"], 4)
        self.assertEqual(build()[0]["people"], 5)
        with self.assertRaises(es.StructureError):
            es.build_spec(TIDAL, None, "Coastal avenue behind a seawall", "riviera", "T2", "W3", "large SUV")
        with self.assertRaises(es.StructureError):   # 3 Kas: selde kişi sayısı zorunlu
            es.build_spec(FLOOD, None, "Downtown city center", "riviera", "V1", "D2", "large SUV")

    def test_people_line_in_message(self):
        import core.creative_pipeline as cp
        for n, word in es.NUMBER_WORDS.items():
            spec, _, _ = build("T2", "W3", "riviera", "Coastal avenue behind a seawall", "large SUV", TIDAL, n)
            msg = cp._slices_message(spec, "P", "W", 3, 6, [], None)
            with self.subTest(n=n):
                self.assertIn(f"\nVEHICLE: large SUV\nPEOPLE RUNNING AWAY: {word} (slice_1_rest must say that {word} "
                              f"people run away from the wave)\n{es.word_budget_line(spec)}4-9s EVENT: ", msg)

    def test_people_out_of_range_caught_in_final_check(self):
        spec, slices, prompt = build("T2", "W3", "riviera", "Coastal avenue behind a seawall", "large SUV", TIDAL, 5)
        self.assertEqual(es.final_prompt_issues(spec, slices, prompt), [])
        for bad in (2, 7, None, "five"):
            with self.subTest(people=bad):
                self.assertIn("people", {i["rule"] for i in es.final_prompt_issues({**spec, "people": bad}, slices,
                                                                                    prompt)})
        # 3 Kas (Aşama 3): selde de kişi kuralı var; aralık dışı sayı yakalanır (önceden: selde sayı hiç olmamalı)
        fspec, fsl, fprompt = build()
        self.assertIn("people", {i["rule"] for i in es.final_prompt_issues({**fspec, "people": 7}, fsl, fprompt)})

    def test_flee_and_count_gates(self):
        spec, slices, _ = build("T4", "W2", "riviera", "Coastal road below a seafront promenade", "large SUV",
                                event=TIDAL, people=5)

        def codes(s1, sp=spec):
            sl = {**slices, "slice_1_rest": es.clean_slice(s1)}
            return {i["rule"] for i in es.final_prompt_issues(sp, sl, es.assemble_prompt(sp, sl))}
        ok = ["It smashes over the railings as five pedestrians run from the wave.",
              "Five residents sprint away from the promenade as it hits.",
              "Five people scatter up the steps away from the water.",
              "Five pedestrians are fleeing up the side street.",
              "Five people dash for the stairs as the water pours in.",
              "Five residents raced away from the seafront.",
              # 4 Eki: kuru provada reddedilen kaçış fiilleri
              "Five people scramble frantically, darting between shops.",
              "Five residents hurry toward higher ground."]
        for s1 in ok:
            with self.subTest(ok=s1):
                self.assertFalse(codes(s1) & {"slice_flee", "slice_count", "slice_words"})
        self.assertIn("slice_flee", codes("It smashes over the railings and five pedestrians watch the wave."))
        # "rush" kaçış sayılmaz: suyun kendisi de "rushes" (4 Eki, Bahadır)
        self.assertIn("slice_flee", codes("Five pedestrians stand still as the water rushes over the railings."))
        self.assertIn("slice_flee", codes("Five shoppers rush up the stairs away from the water."))
        self.assertIn("slice_count", codes("It smashes over the railings as pedestrians run from the wave."))
        # N'e özel: başka sayı ya da belirsiz miktar yetmez
        for s1 in ("It smashes over the railings as three pedestrians run from the wave.",
                   "It smashes over the railings as eight pedestrians run away.",
                   "A handful of people scatter up the steps away from the water.",
                   "Several pedestrians are fleeing up the side street.",
                   "A few residents run from the seafront."):
            with self.subTest(bad=s1):
                self.assertIn("slice_count", codes(s1))
        # aynı cümle N=3 olan spec'te geçer
        spec3 = es.build_spec(TIDAL, None, spec["spot"], spec["view"], "T4", "W2", "large SUV", 3)
        self.assertNotIn("slice_count", codes("It smashes over the railings as three pedestrians run from the wave.",
                                              spec3))
        both = codes("It smashes over the railings and pours between the parked cars.")
        self.assertTrue({"slice_flee", "slice_count"} <= both)
        # kapılar sadece slice_1_rest'e bakar: kaçış 4-9s'de yazılırsa sayılmaz
        sl = {**slices, "slice_1_rest": es.clean_slice("It smashes over the railings and pours into the street."),
              "slice_2": es.clean_slice(slices["slice_2"] + " as five people run")}
        self.assertTrue({"slice_flee", "slice_count"} <= {i["rule"] for i in es.slice_issues(spec, sl)})
        # feedback GPT'ye gider
        fb = {i["rule"]: i["feedback"] for i in es.slice_issues(spec, {**slices, "slice_1_rest": "It hits the road."})}
        self.assertEqual(fb["slice_flee"], "'slice_1_rest' must show people running away from the wave.")
        self.assertEqual(fb["slice_count"], "'slice_1_rest' must say that five people run away from the wave.")

    def test_cumulative_feedback(self):
        import asyncio
        import core.creative_pipeline as cp
        spec, good, _ = build("T4", "W2", "riviera", "Coastal road below a seafront promenade", "large SUV",
                              event=TIDAL, people=5)
        no_flee = {**good, "slice_1_rest": es.clean_slice("It smashes over the railings and pours into the street.")}
        no_w2 = {**good, "slice_3": es.clean_slice("A low wall collapses into the churning brown water nearby.")}
        answers, users = [no_flee, no_w2, good], []

        async def gpt(system, user, **kw):
            users.append(user)
            return answers[len(users) - 1]
        slices, attempts = asyncio.run(cp.write_slices(spec, "P", "W", [], gpt))
        self.assertEqual(len(attempts), 3)
        head = "YOUR PREVIOUS ANSWERS WERE REJECTED. Fix ALL of these and keep everything that was already correct: "
        flee = "'slice_1_rest' must show people running away from the wave."
        count = "'slice_1_rest' must say that five people run away from the wave."
        w2 = "'slice_3' must clearly show this event: a lamppost topples into the surge."
        self.assertNotIn("REJECTED", users[0])
        self.assertIn(head, users[1])
        self.assertIn(flee, users[1])
        self.assertIn(count, users[1])
        # 3. denemede 1. denemenin nedenleri de listede (düzeltilmiş olsa bile), tekrarsız
        tail = users[2].split(head, 1)[1]
        self.assertTrue(all(x in tail for x in (flee, count, w2)))
        self.assertEqual(tail.count(flee), 1)

    def test_flood_feedback_and_message_unchanged(self):
        import asyncio
        import core.creative_pipeline as cp
        spec = es.build_spec(FLOOD, None, "Downtown city center", "riviera", "V2", "D5", "delivery van", 5)
        self.assertEqual(cp._slices_message(spec, "PLACE X", "heavy rain", 3, 6, ["old story one", "old story two"],
                                            None),
                         "OPENING SENTENCE (fixed, already written): A waist-high wall of brown muddy floodwater "
                         "surges into the street.\nPLACE: PLACE X\nWEATHER: heavy rain\nPEOPLE VISIBLE: 3 to 6\n"
                         "VEHICLE: delivery van\n"
                         # 3 Kas (Aşama 3): selde kaçan kişi satırı
                         "PEOPLE RUNNING AWAY: five (slice_1_rest must say that five people run away from the water)\n"
                         + es.word_budget_line(spec) +   # 18 Eki (2): bütçe satırı
                         "4-9s EVENT: the delivery van is swept into another parked car and "
                         "both are shoved along\n9-15s EVENT: a city bus is shoved sideways by the current\n"
                         "RECENT STORIES:\n- old story one\n- old story two")
        # 3 Kas (Aşama 3): selde de dilim kapısı var -> birikimli geri bildirim (dev dalgayla aynı)
        self.assertTrue(cp._slices_message(spec, "PLACE X", "heavy rain", 3, 6, [], ["Fix A.", "Fix B."]).endswith(
            "RECENT STORIES:\n- (none)\n\nYOUR PREVIOUS ANSWERS WERE REJECTED. Fix ALL of these and keep everything "
            "that was already correct: Fix A. Fix B."))
        # sel yeniden denemesi birikmez: 3. mesajda sadece 2. denemenin nedeni var
        spec, good, _ = build("V1", "D2", "riviera", "Downtown city center", "large SUV")
        # 16 Eki: yumuşak kapıda araç adı yetiyor; ret için araç adı hiç yok
        bad_v1 = {**good, "slice_2": es.clean_slice("The churning brown water spins across the empty street past the curb.")}
        bad_d2 = {**good, "slice_3": es.clean_slice("A low wall collapses into the churning brown water nearby.")}
        answers, users = [bad_v1, bad_d2, good], []

        async def gpt(system, user, **kw):
            users.append(user)
            return answers[len(users) - 1]
        asyncio.run(cp.write_slices(spec, "P", "W", [], gpt))
        # 3 Kas (Aşama 3): selde de birikimli geri bildirim ve kaçan kişi satırı (önceden: tekil, satır yok)
        self.assertIn("YOUR PREVIOUS ANSWERS WERE REJECTED", users[2])
        self.assertIn("'slice_3' must clearly show", users[2])
        self.assertIn("PEOPLE RUNNING AWAY", users[0])

    def test_flood_has_people_gates(self):
        # 3 Kas (Aşama 3): selde de kaçış ve kişi sayısı kapısı (önceki test: "selde dilim kapısı yok")
        spec, slices, prompt = build()
        sl = {**slices, "slice_1_rest": es.clean_slice("It swallows the curbs and pours between the parked cars.")}
        rules = {i["rule"] for i in es.final_prompt_issues(spec, sl, es.assemble_prompt(spec, sl))}
        self.assertEqual(rules & {"slice_flee", "slice_count"}, {"slice_flee", "slice_count"})

    def test_all_combinations_pass_final_check(self):
        n, longest = 0, 0
        head = f"0-4s: {es.EVENT_KEY_VISUAL[TIDAL]} "
        for view in sk.REGION_VIEWS:
            for spot in sk.view_spots(TIDAL, view):
                pairs = es.allowed_pairs(TIDAL, view, spot)
                self.assertTrue(pairs, (view, spot))
                for b2, b3 in pairs:
                    self.assertNotIn((b2, b3), BT["excluded_pairs"])
                    for vehicle, _ in es.REGION_VEHICLES[view]:
                        # N her prompt'ta değişir (3-6 döngü): her sayı kelimesi kapıdan geçer
                        spec, slices, prompt = build(b2, b3, view, spot, vehicle, event=TIDAL, people=3 + n % 4)
                        issues = es.final_prompt_issues(spec, slices, prompt, es.assemble_story(spec, slices))
                        if issues:
                            self.fail(f"{view}/{spot}/{b2}+{b3}/{vehicle}: {issues}\n{prompt}")
                        self.assertTrue(prompt.startswith(head))
                        i = [prompt.index(f"{l}: ") for l in es.SLICE_LABELS]
                        self.assertEqual(i, sorted(i))
                        longest = max(longest, len(prompt))
                        n += 1
        # 17 Eki (W7 çıktı): 11 görünüm×spot × 52 çift + 6 seawall × 44 çift = 572 + 264 = 836 çift; × 3 araç
        # (W6 dışlaması artık noktayla: seawall'da W6 yok)
        # 3 Kas (Aşama 2): T6, W2, W6, W8 pasif, W9 + 3 hariç çift: 17 görünüm×spot × 30 çift × 3 araç
        # 3 Kas (sel doğrulama ayarı): T4 pasif (5 çift az)
        # 11 Kas (B3): W3, W4 pasif; W10-W12 (T8+W10 dışlı): 5 x 5 - 3 = 22 çift
        # 11 Kas (2) (0c): T5 pasif: 4 x 5 - 3 = 17 çift
        # 11 Kas (6): dışlama yok: 4 x 4 = 16 çift (11 Kas (5): 14)
        # 3 Ara 2026 (araç kuralı): T3 pasif: 3 x 4 = 12 çift
        self.assertEqual(n, 17 * 12 * 3)
        self.assertLess(longest, es.MAX_PROMPT_CHARS)

    def test_w6_never_on_seawall(self):
        # 3 Kas (Aşama 2): W6 pasif, hiçbir noktada seçilmez (seawall dışlaması verisi duruyor)
        for view in sk.REGION_VIEWS:
            self.assertNotIn("W6", {d for _, d in es.allowed_pairs(TIDAL, view, "Coastal avenue behind a seawall")})
            self.assertNotIn("W6", {d for _, d in es.allowed_pairs(TIDAL, view, "Coastal road below a seafront promenade")})
        self.assertEqual(BT["excluded_spots"]["W6"], {"Coastal avenue behind a seawall"})

    def test_recent_beats_blocked_and_events_separate(self):
        hist = [combo(tag="T1+W1", event=TIDAL), combo(tag="T2+W2", event=TIDAL), combo(tag="T3+W3", event=TIDAL),
                combo(tag="V4+D4")]
        rng = random.Random(3)
        for _ in range(200):
            b2, b3 = es.choose_beats(TIDAL, "riviera", "Coastal road below a seafront promenade", hist, rng)
            self.assertNotIn(b2, {"T1", "T2", "T3"})
            self.assertNotIn(b3, {"W1", "W2", "W3"})
        self.assertEqual(es.beat_history(TIDAL, hist), ["T1+W1", "T2+W2", "T3+W3"])
        es.remember_beats(FLOOD, "V5+D5")
        self.assertEqual(es.beat_history(TIDAL, []), [])


class TestNeverRunsOutOfCandidates(unittest.TestCase):
    """Son RECENT_BEAT_BLOCK üretim en kötü durumda RECENT_BEAT_BLOCK farklı 4-9s ve RECENT_BEAT_BLOCK farklı
    9-15s olayını engeller. Her yapılandırılmış olay × her görünüm × her spot için, olası her engel kümesinde en az
    bir izinli çift kalır: choose_beats StructureError'a düşmez."""

    def test_every_block_leaves_a_pair(self):
        from itertools import combinations
        for event in es.structured_events():
            # 10 Eki: küçük havuzlu olaylarda (volkan) olaya özel derinlik
            k = es.RECENT_BEAT_BLOCK_BY_EVENT.get(event, es.RECENT_BEAT_BLOCK)
            if event in es.BEAT_BLOCK_FALLBACK_EVENTS:   # 14 Eki: deprem aday kalmazsa 1'e düşer (TestEarthquake)
                k = 1
            b = es.EVENT_BEATS[event]
            blocks2 = [set(c) for c in combinations(b["slice_2"], k)]
            blocks3 = [set(c) for c in combinations(b["slice_3"], k)]
            # 4 Eki: görünümsüz olaylarda (heyelan) tek görünüm None
            for view in es.structure_views(event):
                for spot in sk.view_spots(event, view):
                    pairs = es.allowed_pairs(event, view, spot)
                    worst = min(sum(1 for v, d in pairs if v not in x2 and d not in x3)
                                for x2 in blocks2 for x3 in blocks3)
                    with self.subTest(event=event, view=view, spot=spot):
                        self.assertGreater(worst, 0)

    def test_choose_beats_long_run(self):
        # Gerçek akış: her seçim geçmişe eklenir; 200 üretim boyunca hiç aday tükenmez
        cases = [(FLOOD, "Downtown city center"), (TIDAL, "Coastal avenue behind a seawall")]
        cases += [(e, spot) for e in LANDSLIDE for spot in sk.EVENT_SKELETONS[e]["spots"]]
        for event, spot in cases:
            for view in es.structure_views(event):
                if spot not in sk.view_spots(event, view):
                    continue
                es._BEAT_MEMORY.clear()
                rng, hist = random.Random(7), []
                for _ in range(200):
                    p = es.choose_beats(event, view, spot, hist, rng)
                    hist.append(combo(view=view or "", tag=es.beat_tag(*p), spot=spot.lower(), event=event))
        es._BEAT_MEMORY.clear()


LANDSLIDE = (es.MUDSLIDE, es.SLOPE, es.VILLAGE)


class TestLandslideStructure(unittest.TestCase):
    """4 Eki, TASLAK (Bahadır hazırlığı, onay bekliyor): heyelan 3 olayı yapılandırılmış hatta, bölge görünümü yok.
    KİLİT: havuz metinleri, yasak eşleşmeler ve araç listeleri onaysız değişmez."""

    POOLS = {
        es.MUDSLIDE: ({
            "H1": "the {vehicle} is shoved sideways by the mud and slams into the car parked beside it",
            # 22 Eki (heyelan denetimi): H2, H4, H6, M3, M6; R2, R4, R6, S4; K3, L5, L6 metni değişti
            "H2": "the mud swings the {vehicle} sideways and drags it down the steep street",
            "H3": "the {vehicle} is spun around by the mud and dragged downhill",
            "H4": "the mud shoves the {vehicle} across the street and crushes it against the parked cars on the "
                  "other side",
            "H5": "the {vehicle} tips over onto its side in the mud",
            "H6": "the mud pushes the {vehicle} nose-first into the front steps of a house lining the street and "
                  "buries its front half",
        }, {
            # 21 Eki (genel kalite): kadraj dışı hedef düzeltmesi (M3, M4, M6, M8; S2, S7; L1, L4, L6)
            # 31 Eki (3), Bahadır: zayıf final M3, M4 yeni metin
            "M3": "the mud rams a parked minibus into the front of a house and the wall caves in",
            "M4": "the mud knocks a corner shop off its foundation and its walls fold into the street",
            "M6": "the mud rams the nearest house lining the street and buries its ground floor up to the windows",
            # 18 Eki (2): Parti 2
            "M7": "mud slams into a house across the street and bursts through its ground floor",
            "M8": "the mud shoves a parked truck sideways into a house on the street",
            "M9": "a mass of mud and uprooted trees crashes onto the houses across the street",
        }, {("H4", "M3"), ("H6", "M6"), ("H6", "M7"), ("H6", "M8"), ("H6", "M9"), ("H1", "M8"), ("H4", "M6"),
            ("H6", "M3"), ("H6", "M4"), ("H4", "M4")}, {}),   # 31 Eki (3)
        es.SLOPE: ({
            "R1": "the {vehicle} is shoved sideways across the road by the mud and rocks",
            # 22 Eki (2): R2 kısaldı, R2+S4 ve R2+S5 dışlamaları kalktı
            "R2": "the mud shoves the {vehicle} across the road into the rock face",
            "R3": "a rolling boulder strikes the {vehicle}, which spins and slides down the road",
            "R4": "a wave of mud and rocks hits the front of the {vehicle} and shoves it backwards down the road",
            "R5": "the {vehicle} tips over onto its side in the mud",
            "R6": "the mud spins the {vehicle} around and drags it backwards along the road toward the slope",
        }, {
            # 17 Eki (temizlik turu): S1, S6 çıktı
            "S2": "a large boulder rolls across the road and smashes into a stopped car",
            "S3": "a tree is torn out of the slope and slides across the road",
            "S4": "a huge slab of rock breaks off the slope and crashes onto the road in front of the stopped cars",
            "S5": "more of the slope gives way and a second surge of mud and rocks pours onto the road",
            # 18 Eki (2): Parti 2
            "S7": "the mud and boulders shove a stopped truck sideways toward the edge of the road",
        }, {("R3", "S2"), ("R1", "S7"), ("R4", "S7"), ("R2", "S7")}, {}),
        es.VILLAGE: ({
            "K1": "the {vehicle} is swept down the lane and rammed against a house wall",
            "K2": "the {vehicle} is spun around by the torrent and dragged along the lane",
            "K3": "the torrent shoves the {vehicle} down the lane and wedges it between two houses",
            "K4": "the {vehicle} tips over onto its side in the torrent",
            "K5": "the {vehicle} slams into a pile of logs and both are carried away",
            "K6": "the {vehicle} is shoved into a parked motorbike and both are carried along",
        }, {
            "L1": "a wooden house along the lane is struck and its wall collapses",   # 17 Eki: L2 çıktı
            "L3": "a large tree is uprooted and rolls down with the torrent",
            "L4": "a roof section is torn off a house along the lane and swept away",
            "L5": "the torrent smashes through the front wall of a wooden house along the lane",
            "L6": "the torrent shoves a parked car along the lane into the front of a house",
            # 18 Eki (2): Parti 2
            "L7": "the landslide rips a wooden house off its foundation and carries it down the slope",
        }, {("K1", "L1"), ("K1", "L5"), ("K1", "L6"), ("K1", "L7"), ("K3", "L6")},
            # kamera köy evinin üst kat balkonunda
            {"L1": {"Upper-floor balcony of a village house"}, "L7": {"Upper-floor balcony of a village house"}}),
    }
    VEHICLES = {es.MUDSLIDE: ["pickup truck", "delivery truck", "white van", "SUV"],
                es.SLOPE: ["pickup truck", "delivery truck", "white van", "SUV"],
                es.VILLAGE: ["pickup truck", "white van", "large SUV"]}

    def setUp(self):
        es._BEAT_MEMORY.clear()

    def build(self, event, b2, b3, spot, vehicle, people=5, s1=None):
        spec = es.build_spec(event, None, spot, None, b2, b3, vehicle, people)
        word = es.NUMBER_WORDS[people]
        # 22 Eki: 0-4s insan cümlesi kısaldı (önceki "Within seconds {word} residents run uphill from the flow."): uzun
        # heyelan beat'leriyle (H6 22, R2 23 kelime) 40-70 toplamı kod yedeğindeki gibi kısa insan cümlesiyle tutar
        # 31 Eki (3): "uphill" artık kapıda (insan yönü): sahte GPT cümlesi "run away from the mud"
        slices = fake_slices(b2, b3, vehicle, event, s1 or f"{word} residents run away from the mud.")
        return spec, slices, es.assemble_prompt(spec, slices)

    def test_names_from_code(self):
        self.assertEqual(sk.skeleton_events("landslide_disasters"), list(LANDSLIDE))
        for e in LANDSLIDE:
            self.assertNotIn(e, sk.REGION_VIEW_EVENTS)
            self.assertEqual(es.structure_views(e), [None])
        self.assertEqual(es.structure_views(FLOOD), list(sk.REGION_VIEWS))

    def test_pools_locked(self):
        for e, (s2, s3, pairs, spots) in self.POOLS.items():
            b = es.EVENT_BEATS[e]
            with self.subTest(event=e):
                self.assertEqual({k: v["text"] for k, v in b["slice_2"].items()}, s2)
                self.assertEqual({k: v["text"] for k, v in b["slice_3"].items()}, s3)
                self.assertEqual(b["excluded_pairs"], pairs)
                self.assertEqual(b["excluded_views"], {})
                self.assertEqual(b["excluded_spots"], spots)

    def test_vehicles_locked(self):
        self.assertEqual({e: [n for n, _ in es.EVENT_VEHICLES[e]] for e in LANDSLIDE}, self.VEHICLES)
        rng = random.Random(5)
        for e, names in self.VEHICLES.items():
            self.assertEqual({es.choose_event_vehicle(e, rng) for _ in range(200)}, set(names))
        spec = es.build_spec(es.VILLAGE, None, "High steps on the village square", None, "K2", "L3", "large SUV", 4)
        self.assertEqual(es.spec_vehicle_terms(spec), ("suv",))
        with self.assertRaises(es.StructureError):
            es.choose_event_vehicle(FLOOD)        # sel araç listesini görünümden alır, değişmedi
        with self.assertRaises(es.StructureError):
            es.spec_vehicle_terms({**spec, "vehicle": "SUV"})

    def test_key_visuals_pass_trigger_and_event_name(self):
        import core.creative_pipeline as cp
        for e in LANDSLIDE:
            with self.subTest(event=e):
                self.assertEqual(cp.EVENT_REQUIRED[e], [])
                found = {i["rule"] for i in cp.story_rule_issues(e, None, es.EVENT_KEY_VISUAL[e])}
                self.assertFalse(found & {"a_trigger_first", "e_event_and_ship_named", "required"})

    def test_canonical_terms_pass(self):
        for e in LANDSLIDE:
            for slot in ("slice_2", "slice_3"):
                for bid, beat in es.EVENT_BEATS[e][slot].items():
                    for vehicle in self.VEHICLES[e]:
                        text = cap(es.beat_text(e, slot, bid, vehicle))
                        with self.subTest(beat=bid, vehicle=vehicle):
                            self.assertEqual(es.missing_term_groups(beat["terms"], text), [])

    def test_variants_and_wrong_event(self):
        ok = {(es.MUDSLIDE, "H1"): "The mud shoves the SUV broadside into the neighboring parked car.",
              (es.MUDSLIDE, "H3"): "The pickup truck whirls around and is dragged down the slope.",
              (es.MUDSLIDE, "H4"): "The mud pushes the SUV across the street and crushes it against the parked cars.",
              (es.MUDSLIDE, "H6"): "The pickup truck is shoved nose-first into the front steps of a house and buried.",
              (es.MUDSLIDE, "M3"): "The mud slams a parked minibus into the front of a house and its wall caves in.",
              (es.MUDSLIDE, "M6"): "The flow slams into the nearest house and buries its ground floor.",
              (es.SLOPE, "R2"): "The mud rams the white van across both lanes into the rock face.",
              (es.SLOPE, "R4"): "A wave of mud and rocks hits the SUV and drives it backwards down the road.",
              (es.SLOPE, "S4"): "A huge slab of rock breaks off and crashes onto the road.",
              (es.VILLAGE, "K3"): "The torrent pushes the pickup truck down the lane and jams it between two houses.",
              (es.VILLAGE, "L6"): "The torrent drags a parked car along the lane into the front of a cottage.",
              (es.SLOPE, "R3"): "A boulder slams into the SUV, which skids and spins along the road.",
              (es.SLOPE, "S5"): "Another section of hillside gives way and fresh mud pours over the road.",
              (es.VILLAGE, "K5"): "The small van crashes into a stack of timber and both are swept away.",
              (es.VILLAGE, "K6"): "The torrent shoves the pickup truck into a moped and carries both along.",
              (es.VILLAGE, "L5"): "The torrent smashes through the front wall of a wooden cottage."}
        bad = {(es.MUDSLIDE, "H1"): "The SUV is pushed down the street by the mud.",
               (es.MUDSLIDE, "H4"): "The small car is pushed down the street.",
               (es.MUDSLIDE, "M3"): "A low garden wall collapses into the mud.",
               (es.MUDSLIDE, "M6"): "A tree along the street is torn out and swept downhill.",
               (es.SLOPE, "R2"): "The white van is shoved sideways across the road.",
               (es.SLOPE, "R4"): "The white van is shoved sideways across the road.",
               (es.SLOPE, "S4"): "A utility pole snaps across the road.",
               (es.VILLAGE, "L5"): "A pile of logs rolls down the lane.",
               (es.VILLAGE, "K6"): "The pickup truck is shoved into a parked car and both are carried along.",
               (es.VILLAGE, "L1"): "A stone wall is struck by the torrent."}
        for (e, bid), s in ok.items():
            slot = "slice_3" if bid[0] in "MSL" else "slice_2"
            with self.subTest(ok=bid):
                self.assertEqual(es.missing_term_groups(es.EVENT_BEATS[e][slot][bid]["terms"], s), [])
        for (e, bid), s in bad.items():
            slot = "slice_3" if bid[0] in "MSL" else "slice_2"
            with self.subTest(bad=bid):
                self.assertTrue(es.missing_term_groups(es.EVENT_BEATS[e][slot][bid]["terms"], s))

    def test_together_terms_h6_r6(self):
        # 4 Eki, Bahadır onayı: heyelana özel "birlikte" grubu; sel/tidal ortak _TOGETHER aynı
        self.assertEqual(es._TOGETHER, ("together", "bumper", "side by side", "in tandem", "locked", "both", "pair"))
        self.assertEqual(es._TOGETHER_LANDSLIDE, es._TOGETHER + ("the car behind it", "trailing", "following"))
        # 30 Eki (Aşama B): V8 ve T8 yeni metin (köşe dükkânı / evin önü); "birlikte" grubunu kullanan madde kalmadı
        self.assertNotIn(es._TOGETHER, es.EVENT_BEATS[FLOOD]["slice_2"]["V8"]["terms"])
        self.assertNotIn(es._TOGETHER, es.EVENT_BEATS[TIDAL]["slice_2"]["T8"]["terms"])
        # 22 Eki (heyelan denetimi): H6 ve R6 artık "birlikte" beat'i değil (H6 evin basamaklarına, R6 geri sürüklenir)
        h6 = es.EVENT_BEATS[es.MUDSLIDE]["slice_2"]["H6"]["terms"]
        r6 = es.EVENT_BEATS[es.SLOPE]["slice_2"]["R6"]["terms"]
        ok = [(h6, "The mud rams the pickup truck nose-first into the steps of a house and buries its front."),
              (h6, "The SUV is shoved into the porch of a house lining the street."),
              (r6, "The mud spins the white van around and drags it backwards toward the slope."),
              (r6, "The SUV whirls around and slides backwards along the road.")]
        for terms, text in ok:
            with self.subTest(ok=text):
                self.assertEqual(es.missing_term_groups(terms, text), [])
        bad = [(h6, "The pickup truck and the car behind it are pushed down the street together."),
               (r6, "The white van and the car behind it are shoved along the road together.")]
        for terms, text in bad:
            with self.subTest(bad=text):
                self.assertTrue(es.missing_term_groups(terms, text))
        # sel ve tidal: aynı ifade hâlâ reddedilir (ortak liste değişmedi)
        v8 = es.EVENT_BEATS[FLOOD]["slice_2"]["V8"]["terms"]
        self.assertTrue(es.missing_term_groups(v8, "The sedan and the car behind it are swept down the street."))

    # 22 Eki, Bahadır (heyelan denetimi): değişen 12 beat; araçlı metinlerde havalanma/devrilme yok (M3 park arabaları
    # devrilmez, açılış B ilk park arabasını devirir: ikisi aynı üretimde seçilmez)
    CHANGED_22OCT = {es.MUDSLIDE: ("H2", "H4", "H6", "M3", "M6"), es.SLOPE: ("R2", "R4", "R6", "S4"),
                     es.VILLAGE: ("K3", "L5", "L6")}
    NO_AIR = re.compile(r"(?:lift|lifts|lifted|lifting|airborne|flip|flips|flipped|flung|fling|tumble|tumbles|"
                        r"tumbled|into the air)")

    def test_changed_beats_no_lift_or_flip(self):
        import core.opening_axis as ox
        n = 0
        for e, ids in self.CHANGED_22OCT.items():
            for bid in ids:
                slot = "slice_2" if bid[0] in "HRK" else "slice_3"
                text = es.EVENT_BEATS[e][slot][bid]["text"]
                with self.subTest(beat=bid):
                    self.assertNotRegex(text, self.NO_AIR)
                    self.assertEqual(es.pool_lint_hits(text.replace("{vehicle}", "vehicle")), [])
                    self.assertNotIn((e, bid), es.POOL_LINT_GRANDFATHERED)
                    n += 1
        self.assertEqual(n, 12)
        # M3 (park arabaları sırası) açılış B (ilk park arabası devrilir) ile seçilmez; köy K1+L6 dışlaması kalır
        self.assertIn("M3", ox.beat_conflicts(es.MUDSLIDE, "B"))
        self.assertNotIn("B", ox.allowed(es.MUDSLIDE, None, "H1", "M3"))
        self.assertIn(("K1", "L6"), es.EVENT_BEATS[es.VILLAGE]["excluded_pairs"])
        self.assertEqual(ox.beat_conflicts(es.SLOPE, "B"), {"S4"})
        self.assertEqual(ox.beat_conflicts(es.SLOPE, "C"), {"S4"})

    def test_near_list_without_foreground(self):
        # 22 Eki, Bahadır: "in the foreground" yakınlık listesinden çıktı (yüz yasağıyla çelişiyor); diğerleri aynı
        self.assertEqual(es._AVA_NEAR, ("right below", "just below", "in the street below", "on the street below",
                                        "right beneath", "just beneath", "street below", "lower half"))
        self.assertNotIn("in the foreground", es._FIRE_TOR_NEAR)
        self.assertEqual(es.find_terms(es._FIRE_TOR_NEAR, "Three people run from it in the foreground."), [])

    def test_all_combinations_pass_final_check(self):
        n, longest = 0, 0
        for e in LANDSLIDE:
            head = f"0-4s: {es.EVENT_KEY_VISUAL[e]} "
            for spot in sk.view_spots(e, None):
                pairs = es.allowed_pairs(e, None, spot)
                self.assertTrue(pairs, (e, spot))
                for b2, b3 in pairs:
                    self.assertNotIn((b2, b3), es.EVENT_BEATS[e]["excluded_pairs"])
                    for vehicle in self.VEHICLES[e]:
                        lo, _ = sk.count_range(e, None)   # 3 Ara: marina 6-10 (diğerleri 3-6)
                        spec, slices, prompt = self.build(e, b2, b3, spot, vehicle, people=lo + n % 4)
                        issues = es.final_prompt_issues(spec, slices, prompt, es.assemble_story(spec, slices))
                        if issues:
                            self.fail(f"{e}/{spot}/{b2}+{b3}/{vehicle}: {issues}\n{prompt}")
                        self.assertTrue(prompt.startswith(head))
                        self.assertNotIn("Setting:", prompt)   # görünüm cümlesi yok
                        longest = max(longest, len(prompt))
                        n += 1
        # 18 Eki (2): çamur 3 × 30 × 4; yol 2 × 27 × 4; köy (32 + 32 + 22) × 3
        # 22 Eki: çamur 3 × 29 × 4 (H4+M6 bütçe); yol 2 × 24 × 4 (R2+S7, R2+S4, R2+S5); köy (31 + 31 + 21) × 3 (K5+L5
        # çıktı, K1+L5 ve K3+L6 eklendi). 22 Eki (2): yol 2 × 26 × 4 (R2 kısaldı, R2+S4 ve R2+S5 geri geldi)
        # 11 Kas (2): köy K2 K4 L3 L6 pasif: (13 + 13 + 7) x 3 (önceki 83 x 3)
        # 3 Ara 2026 (araç kuralı): sokak H1 H5, yamaç R1 R5, köy K6 pasif: 241 (önceki 625 - 249 + 99 = 475)
        self.assertEqual(n, 241)   # 31 Eki (3): 769; 6 Kas (2): sokak H3, yamaç R3 R6 pasif
        self.assertLess(longest, es.MAX_PROMPT_CHARS)

    def test_excluded_spots(self):
        # 17 Eki: S1 (korkuluk) havuzdan çıktı, nokta kısıtı onunla gitti
        self.assertNotIn("S1", es.EVENT_BEATS[es.SLOPE]["slice_3"])
        self.assertEqual(es.EVENT_BEATS[es.SLOPE]["excluded_spots"], {})
        self.assertNotIn("L1", {d for _, d in es.allowed_pairs(es.VILLAGE, None, "Upper-floor balcony of a village house")})
        self.assertIn("L1", {d for _, d in es.allowed_pairs(es.VILLAGE, None, "Terrace on the opposite hillside")})

    def test_people_gate_and_line(self):
        import core.creative_pipeline as cp
        for e in LANDSLIDE:
            self.assertEqual(sk.count_range(e, None), (3, 6))
            r = {x["rule"]: x for x in es.SLICE_RULES[e]}
            self.assertEqual(r["slice_flee"]["terms"], es.SLICE_RULES[TIDAL][0]["terms"])
            self.assertNotIn("rush", r["slice_flee"]["terms"])
            self.assertEqual(r["slice_flee"]["feedback"], "'slice_1_rest' must show people running away from the mud.")
        spec, slices, _ = self.build(es.MUDSLIDE, "H3", "M4", "Balcony across a steep hillside street", "SUV", 4)
        msg = cp._slices_message(spec, "P", "W", 3, 6, [], None)
        self.assertIn("\nVEHICLE: SUV\nPEOPLE RUNNING AWAY: four (slice_1_rest must say that four people run away "
                      "from the mud)\n" + es.word_budget_line(spec) + "4-9s EVENT: ", msg)   # 18 Eki (2): bütçe

        def codes(s1):
            sl = {**slices, "slice_1_rest": es.clean_slice(s1)}
            return {i["rule"] for i in es.final_prompt_issues(spec, sl, es.assemble_prompt(spec, sl))}
        self.assertFalse(codes("Four residents scramble uphill away from the mud.") & {"slice_flee", "slice_count"})
        self.assertIn("slice_count", codes("Five residents scramble uphill away from the mud."))
        self.assertIn("slice_count", codes("Several residents scramble uphill away from the mud."))
        self.assertIn("slice_flee", codes("Four residents watch from a doorway as it comes."))
        self.assertIn("slice_flee", codes("Four residents stand still as the mud rushes past."))
        fb = {i["rule"]: i["feedback"] for i in es.slice_issues(spec, {**slices, "slice_1_rest": "It hits the road."})}
        self.assertEqual(fb["slice_count"], "'slice_1_rest' must say that four people run away from the mud.")

    def test_scene_without_view(self):
        import asyncio
        import core.creative_pipeline as cp
        from core.trace_format import format_generation
        calls = []

        async def gpt(system, user, **kw):
            calls.append(user)
            sl = slices_from_message(user)
            return {**sl, "slice_1_rest": sl["slice_1_rest"].replace("pedestrians run from the wave",
                                                                     "residents run away from the mud")}
        for e in LANDSLIDE:
            with self.subTest(event=e):
                scene = asyncio.run(cp.build_creative_scene("landslide_disasters", e, [], [], gpt))
                t = scene["trace"]
                self.assertIsNone(t["view"])
                self.assertIn(t["vehicle"], self.VEHICLES[e])
                self.assertIn(t["people_running"], (3, 4, 5, 6))
                self.assertIn(f"|{t['spot'].lower()}##{t['beats']}|", scene["combo_key"])
                self.assertIsNone(sk.view_of_combo(scene["combo_key"]))
                self.assertEqual(es.beats_of_combo(scene["combo_key"]), t["beats"])
                self.assertEqual(es.beat_history(e, [scene["combo_key"]])[-1], t["beats"])
                self.assertTrue(sk.is_current_universe_combo(scene["combo_key"]))
                self.assertNotIn("None", scene["combo_key"])
                detail = "\n".join(body for _, body in format_generation(t))
                self.assertNotIn("Görünüm", detail)
                self.assertNotIn("None", scene["prompt"])
                spec, sl = scene["structure"]["spec"], scene["structure"]["slices"]
                self.assertEqual(es.final_prompt_issues(spec, sl, scene["prompt"], scene["story"]), [])
                self.assertIn("run away from the mud", calls[-1])

    def test_flood_and_tidal_messages_unchanged(self):
        import core.creative_pipeline as cp
        spec = es.build_spec(TIDAL, None, "Coastal avenue behind a seawall", "riviera", "T2", "W3", "large SUV", 5)
        self.assertEqual(
            cp._slices_message(spec, "P", "W", 3, 6, ["old"], ["Fix A."]),
            "OPENING SENTENCE (fixed, already written): A towering brown tidal wave thick with debris crashes over the "
            "waterfront onto the coastal street.\nPLACE: P\nWEATHER: W\nPEOPLE VISIBLE: 3 to 6\nVEHICLE: large SUV\n"
            "PEOPLE RUNNING AWAY: five (slice_1_rest must say that five people run away from the wave)\n"
            + es.word_budget_line(spec) +   # 21 Eki (Aşama 5): kıyı dalga da bütçe satırı alır (175 tavanı)
            "4-9s EVENT: the large SUV is carried down the street by the surge\n"
            "9-15s EVENT: a street tree is uprooted and carried along\nRECENT STORIES:\n- old\n\n"
            "YOUR PREVIOUS ANSWERS WERE REJECTED. Fix ALL of these and keep everything that was already correct: Fix A.")
        # 3 Kas (Aşama 3): selde de kaçan kişi satırı (dev dalgayla aynı biçim)
        fspec = es.build_spec(FLOOD, None, "Downtown city center", "riviera", "V2", "D5", "delivery van", 5)
        self.assertIn("PEOPLE RUNNING AWAY: five (slice_1_rest must say that five people run away from the water)\n",
                      cp._slices_message(fspec, "P", "W", 3, 6, [], None))


TORNADO = (es.LANDFALL, es.MARINA_TORNADO, es.AVENUE)


class TestTornadoStructure(unittest.TestCase):
    """4 Eki, TASLAK (Bahadır hazırlığı, onay bekliyor): hortum 3 olayı yapılandırılmış hatta, bölge görünümü yok
    (heyelandaki yol). KİLİT: havuz metinleri, yasak eşleşmeler, kamera dışlamaları ve araç listeleri onaysız değişmez."""

    POOLS = {
        es.LANDFALL: ({
            # 23 Eki (hortum denetimi): C1, C2, E1, E2 yeni metin; (C2, E1) ve E1 nokta dışlaması çıktı
            "C1": "the tornado shoves the {vehicle} sideways across the street and slams it into the far curb",
            "C2": "the tornado tips the {vehicle} over onto its side in the middle of the street",   # 17 Eki: C3, C6 çıktı
            "C4": "the {vehicle} slides along the street and slams into a parked car",
            "C5": "the {vehicle} is lifted off the road and flung down the street",
            # 11 Kas 2026 (2), Bahadır: C7, C8 (Bahadır'ın "C6"sı; C6 kimliği 4 Eki'de çıkan maddenin) yeni; C2 C5 pasif
            "C7": "the tornado tears the front off a waterfront café and drags its tables and chairs into the street",
            "C8": "the tornado rips the balconies off the front of a waterfront apartment block and throws the pieces "
                  "into the street",
        }, {
            "E1": "the tornado tears the roof off a waterfront building and scatters the pieces across the street",
            "E2": "the tornado tears the roof off a waterfront restaurant and flings it across the road",   # 17 Eki: E3, E6
            "E4": "the tornado uproots a large tree and flings it through the air",
            "E5": "the tornado lifts a wooden kiosk off the waterfront and smashes it into the building across the street",   # 31 Eki (2)
            # 18 Eki (2): Parti 2
            "E7": "the tornado shreds the top floor of a building across the street, debris spiraling up",
            # 11 Kas (2): E8 yeni; E4 E5 pasif
            "E8": "the tornado collapses the front wall of a waterfront house into the street, the rooms behind it torn "
                  "open",
        }, {("C8", "E1"), ("C7", "E8"), ("C8", "E7")}, {}),   # 11 Kas (4): (C8, E7)
        es.MARINA_TORNADO: ({
            # 23 Eki (hortum denetimi): Y1, Y3, Y5; Z1, Z2, Z3, Z6, Z7 yeni metin; Y3+Z4, Y3+Z2 eklendi
            "Y1": "the tornado shoves the {vehicle} sideways across the quay toward the water's edge",
            "Y2": "the {vehicle} tips over onto its side on the quay road",
            "Y3": "the {vehicle} slides along the quay and slams into the front of the marina office",
            "Y5": "the {vehicle} is lifted off the quay road and flung over the edge into the marina water",
            # 18 Eki (2): Parti 2
            "Y7": "the tornado rips the roof off the café across the quay and hurls it away",
            # 1 Ara 2026: Y9 (⭐ Hit kopyası (hortum) F3 metni)
            "Y9": "the tornado crosses the quay and smashes the moored boats against each other",
            # 3 Ara 2026 (madde 2): Y10 (Y2 pasif)
            "Y10": "the tornado lifts a moored sailboat out of the water and smashes it down onto the quay",
            "Y8": "the tornado smashes into the quayside building and its front wall bursts outward",   # 17 Eki: Y4, Y6 çıktı
        }, {
            "Z1": "the tornado rips the whole roof off the harbor café and flings it across the quay",
            "Z2": "the tornado rips the front off the marina office, sending its shutters and furniture across the quay",
            "Z3": "the tornado tears through the café terrace and hurls its heavy tables and chairs into the marina water",
            "Z4": "the tornado rips the roof off the marina office and scatters the pieces across the quay",
            "Z6": "the tornado bursts through the front of a quayside shop and hurls its contents across the quay",
            # 18 Eki (2): Parti 2
            "Z7": "the tornado lifts the café's heavy dark wooden pergola off the terrace and smashes it across the road",
            # 1 Ara 2026: Z8 (⭐ Hit kopyası (hortum) F2 metni)
            "Z8": "the tornado tears the roofs off a row of harbor-front houses and their walls collapse",
            # 1 Ara 2026 (3): Z9 (Z6 pasif yerine)
            "Z9": "the tornado hits the two-storey marina office and its upper floor collapses onto the quay",
        }, {("Y7", "Z4"), ("Y7", "Z1"), ("Y7", "Z3"), ("Y7", "Z7"), ("Y8", "Z2"), ("Y8", "Z6"), ("Y3", "Z4"),
            ("Y3", "Z2"), ("Y5", "Z3"), ("Y8", "Z9")}, {}),   # 29 Eki (4): Y5+Z3 (marina suyu iki kez); 1 Ara (4): Y8+Z9
        es.AVENUE: ({
            # 30 Eki, Bahadır (23 Eki önerileri): P1, P2, P5; Q3, Q4, Q6 yeni metin (Q2 altyazı sayı kuralına takıldı)
            "P1": "the tornado shoves the {vehicle} sideways across the avenue into the opposite curb",
            "P2": "the tornado tips the {vehicle} over onto its side in the middle of the avenue",   # 17 Eki: P3 çıktı
            "P4": "a falling palm tree crashes onto the {vehicle}, crushing its roof",
            "P5": "the {vehicle} is lifted off the avenue and flung into the side of a parked bus",
            "P6": "the {vehicle} is swept up into the air, spins, and crashes down across the avenue",
            # 18 Eki (2): Parti 2
            "P7": "the tornado flings a large truck across the avenue into the front of a building",
        }, {
            "Q1": "the tornado rips a row of palm trees out of the ground and flings them across the avenue",
            "Q2": "the tornado rips the top floor off an office building and hurls it across the avenue",   # 30 Eki (3)
            "Q3": "the tornado slams a parked bus onto its side across the avenue",
            "Q4": "the tornado tears the front wall off a corner café and hurls its tables across the avenue",
            "Q6": "the tornado rips the whole front off a row of shops and hurls the debris across the avenue",   # 17 Eki: Q5 çıktı
        }, {("P5", "Q4"), ("P4", "Q1"), ("P5", "Q3")},   # 30 Eki (2): (P5, Q3) şehir otobüsü iki kez
            {}),   # 10 Eki, Bahadır: kamera yüksek balkonda, Q5 dışlaması kalktı
    }
    SPOTS = {es.LANDFALL: ["Beachfront promenade", "Residential coastal district", "Downtown city center"],
             es.MARINA_TORNADO: ["High marina balcony"],
             # 10 Eki, Bahadır: cadde yüksek balkon noktaları
             es.AVENUE: ["High balcony over a downtown avenue", "Upper-floor balcony over a residential avenue",
                         "High balcony over a high-rise avenue"]}
    VEHICLES = ["pickup truck", "delivery truck", "white van", "SUV"]

    def setUp(self):
        es._BEAT_MEMORY.clear()

    def build(self, event, b2, b3, spot, vehicle, people=5):
        spec = es.build_spec(event, None, spot, None, b2, b3, vehicle, people)
        s1 = f"Within seconds {es.NUMBER_WORDS[people]} people run for cover from the tornado."
        slices = fake_slices(b2, b3, vehicle, event, s1)
        return spec, slices, es.assemble_prompt(spec, slices)

    def test_menu_and_category(self):
        import bot
        import core.creative_pipeline as cp
        from core.creative_engine import DOMAIN_ATTRIBUTES
        self.assertEqual(sk.skeleton_events("coastal_tornado_landfall"), list(TORNADO))   # 2 Ara: Özgürlük Anıtı menüden gizli (4 Kas)
        self.assertIn(es.LIBERTY, sk.MENU_HIDDEN_EVENTS)
        for e in ("Tornado approaching coastline", "Tornado rain bands and flying debris lash the waterfront"):
            self.assertIn(e, sk.REMOVED_EVENTS)          # kod silinmedi: havuzda, iskelet dışında
            self.assertNotIn(e, cp.EVENT_OUTCOMES)
            self.assertNotIn(e, cp.EVENT_REQUIRED)
        self.assertEqual(bot.EVENT_LABELS[es.MARINA_TORNADO], "🌪️ Hortum marina rıhtımını geçer")
        self.assertEqual(bot.EVENT_LABELS[es.AVENUE], "🌪️ Hortum sahil caddesini süpürür")
        env = DOMAIN_ATTRIBUTES["coastal_tornado_landfall"]["environments"]
        self.assertIn("Marina berthing pier", env)        # eski nokta silinmedi
        self.assertIn("High marina balcony", env)         # 4 Eki: marinanın yeni tek noktası
        self.assertEqual(len(env), 20)                    # 12 + rıhtım + yüksek teras + 3 cadde balkonu (10 Eki) + 3 Özgürlük Anıtı kadrajı (4 Kas)
        self.assertEqual(sk.PHENOMENA["Hortum"], list(TORNADO) + ["Tornado approaching an open beach", es.LIBERTY])
        # plaj olayı aynı kaldı
        self.assertEqual(sk.EVENT_SKELETONS["Tornado approaching an open beach"]["domain"], "open_beach_coastal_events")
        self.assertFalse(es.is_structured("Tornado approaching an open beach"))

    def test_skeletons_and_outcomes(self):
        import core.creative_pipeline as cp
        for e in TORNADO:
            s = sk.EVENT_SKELETONS[e]
            with self.subTest(event=e):
                self.assertEqual(list(s["spots"]), self.SPOTS[e])
                self.assertIsNone(s["ships"])            # marina dahil gemisiz
                self.assertEqual(s["weather"], sk.WEATHER_STORM)
                self.assertEqual(sk.count_range(e, None), (6, 10) if e == es.MARINA_TORNADO else (3, 6))   # 3 Ara
                self.assertEqual(cp.EVENT_REQUIRED[e], [])
                self.assertNotIn(e, sk.REGION_VIEW_EVENTS)
                self.assertEqual(es.structure_views(e), [None])
        self.assertEqual(sk.CAMERA_SPOTS["Marina berthing pier"], "on the berthing pier")   # tabloda kaldı
        self.assertEqual(sk.CAMERA_SPOTS["High marina balcony"], "on a high balcony overlooking the marina and quay")
        self.assertEqual(cp.EVENT_OUTCOMES[es.MARINA_TORNADO],
                         "the tornado tears across the marina quay, ripping awnings, signs and quay furniture loose and "
                         "hurling debris "
                         "toward the road")
        self.assertEqual(cp.EVENT_OUTCOMES[es.AVENUE],
                         "the tornado sweeps down the coastal avenue, uprooting palm trees and hurling signs and debris "
                         "along the road")

    def test_pools_locked(self):
        for e, (s2, s3, pairs, spots) in self.POOLS.items():
            b = es.EVENT_BEATS[e]
            with self.subTest(event=e):
                self.assertEqual({k: v["text"] for k, v in b["slice_2"].items()}, s2)
                self.assertEqual({k: v["text"] for k, v in b["slice_3"].items()}, s3)
                self.assertEqual(b["excluded_pairs"], pairs)
                self.assertEqual(b["excluded_views"], {})
                self.assertEqual(b["excluded_spots"], spots)
                self.assertEqual([n for n, _ in es.EVENT_VEHICLES[e]], self.VEHICLES)

    def test_key_visuals_pass_trigger_and_event_name(self):
        import core.creative_pipeline as cp
        for e in TORNADO:
            with self.subTest(event=e):
                found = {i["rule"] for i in cp.story_rule_issues(e, None, es.EVENT_KEY_VISUAL[e])}
                self.assertFalse(found & {"a_trigger_first", "e_event_and_ship_named", "required"})
                # kilit cümle olmadan tetik kuralı kalır
                self.assertIn("a_trigger_first", {i["rule"] for i in cp.story_rule_issues(e, None, "Cars sit still.")})

    def test_canonical_terms_pass(self):
        for e in TORNADO:
            for slot in ("slice_2", "slice_3"):
                for bid, beat in es.EVENT_BEATS[e][slot].items():
                    for vehicle in self.VEHICLES:
                        text = cap(es.beat_text(e, slot, bid, vehicle))
                        with self.subTest(beat=bid, vehicle=vehicle):
                            self.assertEqual(es.missing_term_groups(beat["terms"], text), [])

    def test_variants_and_wrong_event(self):
        ok = {(es.LANDFALL, "C1"): "A gust shoves the SUV broadside across the street.",
              # 23 Eki (hortum denetimi): E2, Z1, Z3, Y1 yeni metne göre
              (es.LANDFALL, "E2"): "The tornado rips the roof off a seafront restaurant and hurls it across the road.",
              (es.MARINA_TORNADO, "Z1"): "The tornado wrenches the roof off the harbor café and hurls it over the quay.",
              (es.MARINA_TORNADO, "Z3"): "The tornado rips through the terrace and flings its heavy tables into the "
                                         "harbor.",
              # 30 Eki: cadde P5, Q6 yeni metne göre
              (es.AVENUE, "P5"): "The tornado heaves the white van off the road and hurls it into the side of a parked "
                                 "bus.",
              (es.AVENUE, "P4"): "A falling palm tree crashes onto the white van, crushing its roof.",
              (es.LANDFALL, "C4"): "The SUV skids across the road and crashes into a stationary car.",
              # 31 Eki: E5 yeni metne göre (önceki "The tornado shears the front off a small store, launching its
              # shutters.")
              (es.LANDFALL, "E5"): "The tornado rips a beach kiosk loose and hurls it against the hotel facade.",
              (es.LANDFALL, "C5"): "The wind lifts the white van off the road and hurls it down the street.",
              (es.MARINA_TORNADO, "Y1"): "The tornado pushes the white van broadside across the quay toward the water.",
              (es.AVENUE, "Q6"): "The tornado tears the whole front off a row of stores and flings the debris down "
                                 "the avenue."}
        bad = {(es.LANDFALL, "E1"): "The tornado tears a billboard off its frame.",
               (es.MARINA_TORNADO, "Y3"): "The SUV is pushed along the quay into a stack of boxes.",
               (es.MARINA_TORNADO, "Z4"): "The marina office shakes in the wind.",
               (es.AVENUE, "P4"): "A palm tree crashes down, narrowly missing the car.",
               (es.LANDFALL, "C5"): "The SUV is pushed down the street by the wind.",
               (es.MARINA_TORNADO, "Y5"): "The white van is flung into a stack of dock boxes.",
               (es.MARINA_TORNADO, "Z3"): "The café terrace stands empty in the rain.",
               (es.AVENUE, "P6"): "The SUV and the car behind it are pushed along the avenue together.",
               (es.AVENUE, "Q4"): "The tornado tears the roof off a house and throws it aside."}
        for (e, bid), s in ok.items():
            slot = "slice_3" if bid[0] in "EZQ" else "slice_2"
            with self.subTest(ok=bid):
                self.assertEqual(es.missing_term_groups(es.EVENT_BEATS[e][slot][bid]["terms"], s), [])
        for (e, bid), s in bad.items():
            slot = "slice_3" if bid[0] in "EZQ" else "slice_2"
            with self.subTest(bad=bid):
                self.assertTrue(es.missing_term_groups(es.EVENT_BEATS[e][slot][bid]["terms"], s))

    def test_all_combinations_pass_final_check(self):
        n, longest = 0, 0
        for e in TORNADO:
            head = f"0-4s: {es.EVENT_KEY_VISUAL[e]} "
            for spot in sk.view_spots(e, None):
                pairs = es.allowed_pairs(e, None, spot)
                self.assertTrue(pairs, (e, spot))
                for b2, b3 in pairs:
                    self.assertNotIn((b2, b3), es.EVENT_BEATS[e]["excluded_pairs"])
                    # 3 Ara 2026 (madde 2): marina Y2 pasif, havuzda araçlı öğe kalmadı (araç ekseni yok)
                    for vehicle in (self.VEHICLES if es.uses_vehicle(e) else [None]):
                        lo, _ = sk.count_range(e, None)   # 3 Ara: marina 6-10 (diğerleri 3-6)
                        spec, slices, prompt = self.build(e, b2, b3, spot, vehicle, people=lo + n % 4)
                        issues = es.final_prompt_issues(spec, slices, prompt, es.assemble_story(spec, slices))
                        if issues:
                            self.fail(f"{e}/{spot}/{b2}+{b3}/{vehicle}: {issues}\n{prompt}")
                        self.assertTrue(prompt.startswith(head))
                        self.assertNotIn("Setting:", prompt)
                        longest = max(longest, len(prompt))
                        n += 1
        # 18 Eki (2): karaya vurma (19 + 16 + 19) × 4; marina 30 × 4; cadde 3 × 28 × 4
        # 23 Eki (hortum denetimi): karaya vurma 3 × 20 × 4 (C2+E1 ve E1 nokta dışlaması çıktı); marina 28 × 4 (Y3+Z4, Y3+Z2)
        # 29 Eki (4): marina 27 × 4 (Y5+Z3 dışlandı)
        # 11 Kas (2): karaya vurma C2 C5 E4 E5 pasif, C7 C8 E8 yeni, 2 hariç çift: 3 x 14 x 4
        # 1 Ara 2026: marina Y1 Y3 Y7 Z2 Z3 Z4 pasif, Y9 Z8 yeni: 3 × 3 - (Y8, Z6) = 8 çift
        # 3 Ara 2026 (madde 2): marina Y2 pasif, Y10 yeni; araç ekseni yok: 8 çift × 1
        # 3 Ara 2026 (araç kuralı, madde 1): karaya vurur C4 pasif: 156 -> 108
        self.assertEqual(n, 108 + 8 + 228)   # 1 Ara (3): Z6 pasif, Z9 aktif; 1 Ara (4): Y8+Z9 dışlı (Y8+Z6 gibi)   # 11 Kas (4): (C8, E7) dışlı, 13 çift   # 30 Eki (2): cadde (P5, Q3); 6 Kas: cadde P5 P7 pasif 19 çift; 6 Kas (2): marina Y5 Z7 pasif 18 çift
        self.assertLess(longest, es.MAX_PROMPT_CHARS)

    def test_excluded_spots(self):
        def d3(e, spot):
            return {d for _, d in es.allowed_pairs(e, None, spot)}
        # 23 Eki: E1 artık "a waterfront building" (kameranın verandalı evi değil), kıyı mahallesinde de seçilir
        for spot in sk.view_spots(es.LANDFALL, None):
            self.assertEqual(d3(es.LANDFALL, spot), {"E1", "E2", "E7", "E8"})   # 11 Kas (2): E4 E5 pasif, E8
        self.assertEqual(sk.view_spots(es.MARINA_TORNADO, None), ["High marina balcony"])
        self.assertEqual(d3(es.MARINA_TORNADO, "High marina balcony"), {"Z1", "Z8", "Z9"})   # 1 Ara (3): Z6 pasif, Z9   # 1 Ara: Z2 Z3 Z4 pasif, Z8
        # 10 Eki, Bahadır: cadde kamerası yüksek balkonda, her madde üç noktada da seçilebilir (17 Eki: Q5 çıktı)
        for spot in self.SPOTS[es.AVENUE]:
            self.assertEqual(d3(es.AVENUE, spot), {"Q1", "Q2", "Q3", "Q4", "Q6"})

    def test_people_gate_and_line(self):
        import core.creative_pipeline as cp
        for e in TORNADO:
            r = {x["rule"]: x for x in es.SLICE_RULES[e]}
            self.assertEqual(r["slice_flee"]["terms"], es.SLICE_RULES[TIDAL][0]["terms"])
            self.assertEqual(r["slice_flee"]["feedback"],
                             "'slice_1_rest' must show people running away from the tornado.")
        spec, slices, _ = self.build(es.AVENUE, "P1", "Q2", "Downtown city center", "SUV", 6)
        msg = cp._slices_message(spec, "P", "W", 3, 6, [], None)
        self.assertIn("\nVEHICLE: SUV\nPEOPLE RUNNING AWAY: six (slice_1_rest must say that six people run away "
                      "from the tornado)\n" + es.word_budget_line(spec) + "4-9s EVENT: ", msg)   # 18 Eki (2): bütçe

        def codes(s1):
            sl = {**slices, "slice_1_rest": es.clean_slice(s1)}
            return {i["rule"] for i in es.final_prompt_issues(spec, sl, es.assemble_prompt(spec, sl))}
        self.assertFalse(codes("Six pedestrians sprint for cover from the tornado.") & {"slice_flee", "slice_count"})
        self.assertIn("slice_count", codes("Four pedestrians sprint for cover from the tornado."))
        self.assertIn("slice_count", codes("A few pedestrians sprint for cover from the tornado."))
        self.assertIn("slice_flee", codes("Six pedestrians stare up at the funnel."))
        fb = {i["rule"]: i["feedback"] for i in es.slice_issues(spec, {**slices, "slice_1_rest": "It hits the road."})}
        self.assertEqual(fb["slice_count"], "'slice_1_rest' must say that six people run away from the tornado.")

    def test_scene_without_view(self):
        import asyncio
        import core.creative_pipeline as cp
        from core.trace_format import format_generation
        calls = []

        async def gpt(system, user, **kw):
            calls.append(user)
            sl = slices_from_message(user)
            return {**sl, "slice_1_rest": sl["slice_1_rest"].replace("pedestrians run from the wave",
                                                                     "pedestrians run from the tornado")}
        for e in TORNADO:
            with self.subTest(event=e):
                calls.clear()   # 11 Kas (3): olay başına çağrı listesi (HEDEF 8'de boş kalır)
                scene = asyncio.run(cp.build_creative_scene("coastal_tornado_landfall", e, [], [], gpt))
                t = scene["trace"]
                self.assertIsNone(t["view"])
                self.assertIsNone(scene["ship"])
                self.assertIn(t["vehicle"], self.VEHICLES if es.uses_vehicle(e) else [None])   # 3 Ara: marina araçsız
                self.assertIn(t["people_running"], range(sk.count_range(e, None)[0], sk.count_range(e, None)[1] + 1))
                self.assertIn(f"|{t['spot'].lower()}##{t['beats']}|", scene["combo_key"])
                self.assertIsNone(sk.view_of_combo(scene["combo_key"]))
                self.assertEqual(es.beats_of_combo(scene["combo_key"]), t["beats"])
                self.assertTrue(sk.is_current_universe_combo(scene["combo_key"]))
                self.assertNotIn("Görünüm", "\n".join(body for _, body in format_generation(t)))
                spec, sl = scene["structure"]["spec"], scene["structure"]["slices"]
                self.assertEqual(es.final_prompt_issues(spec, sl, scene["prompt"], scene["story"]), [])
                if es.code_story(e):   # 11 Kas (3): HEDEF 8'de GPT hikâye çağrısı yok
                    self.assertEqual(calls, [])
                    self.assertEqual(scene["structure"]["story_source"], "Hikâye: kod (birebir)")
                else:
                    self.assertIn("run away from the tornado", calls[-1])

    def test_flying_beats(self):
        # 4 Eki, Bahadır onayı: C5/C6, Y5/Y6, P5/P6 araç havalanır; Y6/P6 artık "birlikte itilir" değil.
        # 17 Eki: C6 ve Y6 (havada dönüp çakılma, fizik 2) çıktı
        for e, ids in ((es.LANDFALL, ("C5",)), (es.MARINA_TORNADO, ("Y5",)), (es.AVENUE, ("P5", "P6"))):
            for bid in ids:
                terms = es.EVENT_BEATS[e]["slice_2"][bid]["terms"]
                with self.subTest(beat=bid):
                    self.assertIs(terms[0], es._LIFT_AIR)
        self.assertEqual(es._LIFT_AIR, es._LIFT + ("swept up", "sweep up", "sweeps up", "ascend"))
        for w in ("into the air", "in the air", "through the air", "skyward", "aloft", "hover"):
            self.assertNotIn(w, es._LIFT_AIR)
        y5 = es.EVENT_BEATS[es.MARINA_TORNADO]["slice_2"]["Y5"]["terms"]
        # 4 Eki kuru prova: araba havalanmadan "into the air" başka nesneyle geçiyordu, artık reddedilir
        self.assertTrue(es.missing_term_groups(y5, "The small car hovers momentarily before crashing into dock boxes, "
                                                   "scattering shattered fragments into the air."))
        # 4 Eki kuru prova: doğru anlatılan Y3 reddediliyordu (Z3 yat maddesi marina yeniden tasarımında çıktı)
        y3 = es.EVENT_BEATS[es.MARINA_TORNADO]["slice_2"]["Y3"]["terms"]
        # 23 Eki: Y3 artık marina ofisinin önüne çarpar (önceki lamba direği)
        for text in ("The wind hurls the SUV across the quay, crashing it into the marina office.",
                     "The wind forces the SUV along the quay, crashing it with a crunch into the harbor office."):
            self.assertEqual(es.missing_term_groups(y3, text), [], text)
        for e in TORNADO:
            for beat in es.EVENT_BEATS[e]["slice_2"].values():
                self.assertNotIn(es._TOGETHER_LANDSLIDE, beat["terms"])
        # 22 Eki (heyelan denetimi): H6/R6 artık "birlikte" beat'i değil; liste hiçbir beat'te yok
        for e in es.EVENT_BEATS:
            for slot in ("slice_2", "slice_3"):
                for beat in es.EVENT_BEATS[e][slot].values():
                    self.assertNotIn(es._TOGETHER_LANDSLIDE, beat["terms"])

    def test_p4_hits_vehicle_and_marina_key(self):
        # 4 Eki, Bahadır: P4 palmiye araca çarpar; "narrowly/missing" artık geçmez
        import core.creative_pipeline as cp
        p4 = es.EVENT_BEATS[es.AVENUE]["slice_2"]["P4"]["terms"]
        self.assertNotIn("missing", p4[2])
        self.assertNotIn("narrowly", p4[2])
        for text in ("A palm tree crashes down, narrowly missing the car.",
                     "A palm tree sways beside the small car.",
                     "A palm tree crashes onto the road in front of the SUV."):
            self.assertTrue(es.missing_term_groups(p4, text), text)
        for text in ("A falling palm tree crashes onto the white van, crushing its roof.",
                     "A towering palm topples onto the SUV and crumples its roof.",
                     # 4 Eki ikinci tur: kuru provada "collapsing onto a small car" reddediliyordu
                     "A towering palm tree collapses onto the small car, crumpling its roof."):
            self.assertEqual(es.missing_term_groups(p4, text), [], text)
        self.assertIn(("P4", "Q1"), es.EVENT_BEATS[es.AVENUE]["excluded_pairs"])
        found = {i["rule"] for i in cp.story_rule_issues(es.MARINA_TORNADO, None, es.EVENT_KEY_VISUAL[es.MARINA_TORNADO])}
        self.assertFalse(found & {"a_trigger_first", "e_event_and_ship_named", "required"})

    def test_landslide_message_unchanged(self):
        # 4 Eki: hortum eklenirken heyelan mesajı bayt bayt aynı (sel ve tidal: test_flood_and_tidal_messages_unchanged)
        import core.creative_pipeline as cp
        spec = es.build_spec(es.MUDSLIDE, None, "Balcony across a steep hillside street", None, "H3", "M4", "SUV", 4)
        self.assertEqual(
            cp._slices_message(spec, "P", "W", 3, 6, [], ["Fix A.", "Fix B."]),
            # 3 Kas (Aşama 5): çamur seli kilit cümlesi yeni
            "OPENING SENTENCE (fixed, already written): A massive torrent of thick brown mud full of rocks, branches "
            "and debris is already bursting down the drenched steep street in pouring rain.\nPLACE: P\nWEATHER: W\n"
            "PEOPLE VISIBLE: 3 to 6\n"
            "VEHICLE: SUV\nPEOPLE RUNNING AWAY: four (slice_1_rest must say that four people run away from the mud)\n"
            + es.word_budget_line(spec) +   # 18 Eki (2): bütçe satırı
            "4-9s EVENT: the SUV is spun around by the mud and dragged downhill\n"
            "9-15s EVENT: the mud knocks a corner shop off its foundation and its walls fold into the street\n"
            "RECENT STORIES:\n- (none)\n\n"
            "YOUR PREVIOUS ANSWERS WERE REJECTED. Fix ALL of these and keep everything that was already correct: "
            "Fix A. Fix B.")

    def test_no_candidates_never(self):
        from itertools import combinations
        for e in TORNADO:
            # 17 Eki: karaya vuruş 4 + 4 kaldı, aday kalmazsa derinlik 1'e düşer (BEAT_BLOCK_FALLBACK_EVENTS)
            k = 1 if e in es.BEAT_BLOCK_FALLBACK_EVENTS else es.RECENT_BEAT_BLOCK
            b = es.EVENT_BEATS[e]
            for spot in sk.view_spots(e, None):
                pairs = es.allowed_pairs(e, None, spot)
                worst = min(sum(1 for v, d in pairs if v not in x2 and d not in x3)
                            for x2 in map(set, combinations(b["slice_2"], k))
                            for x3 in map(set, combinations(b["slice_3"], k)))
                with self.subTest(event=e, spot=spot):
                    self.assertGreater(worst, 0)


class TestMarinaRedesign(unittest.TestCase):
    """4 Eki, Bahadır: hortum marina olayı yeniden tasarlandı (yüksek teras, rıhtım/kafe sahneleri, 40-75 kelime)."""

    def setUp(self):
        es._BEAT_MEMORY.clear()

    def test_key_visual_rules(self):
        import core.creative_pipeline as cp
        key = es.EVENT_KEY_VISUAL[es.MARINA_TORNADO]
        # 1 Ara 2026 (3), Bahadır: "and umbrellas" çıktı
        self.assertEqual(key, "A violent tornado tears in from the sea onto the marina quay, ripping palms off the "
                              "ground.")
        found = {i["rule"] for i in cp.story_rule_issues(es.MARINA_TORNADO, None, key)}
        self.assertFalse(found & {"a_trigger_first", "e_event_and_ship_named", "required"})

    def test_total_words_override_only_marina(self):
        self.assertEqual(es.TOTAL_WORDS, (40, 70))
        # 10 Eki, Bahadır: orman yangını da 40-75 (TestFireStructure ayrıca kilitler)
        # 11 Kas (3): HEDEF 8'de üst sınır + devam cümlesi (2a)
        self.assertEqual(es.TOTAL_WORDS_BY_EVENT, {es.MARINA_TORNADO: (40, 75), es.WILDFIRE: (40, 87),
                                                   es.HELICOPTER: (40, 92),   # 10 Eki: helikopter; 11 Kas (2): 40-81
                                                   es.FIRE_TORNADO: (40, 87),   # 15 Eki: ateş hortumu
                                                   # 10 Eki: volkan
                                                   es.ERUPTION: (40, 75),
                                                   es.PYROCLASTIC: (40, 104),   # 11 Kas (A7): açılış E
                                                   es.VOLCANIC_BOMBS: (40, 86),
                                                   TIDAL: (40, 81), es.LANDFALL: (40, 81), es.VILLAGE: (40, 81),
                                                   **{e: (40, 70) for e in es.AVALANCHE_EVENTS},   # 13 Eki: çığ; 14 Eki (5): 40-70
                                                   **{e: (40, 70) for e in es.EARTHQUAKE_EVENTS},   # 14 Eki: deprem
                                                   es.METEOR: (40, 75),   # 29 Eki: meteor
                                                   FLOOD: (40, 80),   # 3 Kas: sel su cümleleri; 6 Kas kilit: 4 Kas hikâye sınırı pasif
                                                   es.LIBERTY: (40, 85)})   # 4 Kas: Özgürlük Anıtı
        w = "abcd"

        def total_rules(event, spot, b2, b3, vehicle, extra):
            spec = es.build_spec(event, None, spot, None, b2, b3, vehicle, 5)
            s2 = cap(es.beat_text(event, "slice_2", b2, vehicle))
            s3 = cap(es.beat_text(event, "slice_3", b3))
            sl = {"slice_1_rest": es.clean_slice("Five people run away from the tornado " + " ".join([w] * extra)),
                  "slice_2": es.clean_slice(s2 + PAD + " " + " ".join([w] * 8)), "slice_3": es.clean_slice(s3 + PAD)}
            n = len(es.plain_story(spec, sl).split())
            return n, {i["rule"] for i in es.slice_issues(spec, sl)}
        # marina: 75'e kadar geçer, 76 ve üstü kalır (iki taraf da denenir)
        seen = set()
        for extra in range(0, 12):
            # 23 Eki: Z3 uzadı (hortum denetimi), sınırı iki taraftan denemek için Z4
            # 3 Ara 2026 (madde 2): Y2 pasif, marina araçsız; Y8 ile
            n, rules = total_rules(es.MARINA_TORNADO, "High marina balcony", "Y8", "Z4", None, extra)
            seen.add(n)
            with self.subTest(event="marina", words=n):
                self.assertEqual("total_words" in rules, not 40 <= n <= 75)
        self.assertTrue({71, 75, 76} <= seen, seen)
        # karaya vurma ve cadde: 70 üstü kalır
        for event, spot, b2, b3 in ((es.LANDFALL, "Downtown city center", "C2", "E2"),   # 17 Eki: E3 çıktı
                                    (es.AVENUE, "High balcony over a downtown avenue", "P2", "Q3")):
            for extra in range(0, 12):
                n, rules = total_rules(event, spot, b2, b3, "SUV", extra)
                with self.subTest(event=event, words=n):
                    # 11 Kas (3): karaya vurma HEDEF 8 (40-81)
                    self.assertEqual("total_words" in rules, not 40 <= n <= es.TOTAL_WORDS_BY_EVENT.get(event, es.TOTAL_WORDS)[1])

    def test_y1_y3_accept(self):
        b = es.EVENT_BEATS[es.MARINA_TORNADO]["slice_2"]
        # 23 Eki (hortum denetimi): Y1 hortum aracı suyun kenarına iter, Y3 araç marina ofisine çarpar
        ok = {"Y1": ["The tornado shoves the white van sideways across the quay toward the water's edge.",
                     "The vortex pushes the SUV broadside along the quay.",
                     "The wind drags the pickup truck sideways over the wet stones toward the water."],
              "Y3": ["The SUV slides along the quay and slams into the front of the marina office.",
                     "The SUV skids down the quay and crashes into the harbor office.",
                     "The wind forces the white van along the quay until it hits the clubhouse."]}
        bad = {"Y1": "Flying debris rains down on the white van.",
               "Y3": "The SUV slides along the quay into a stack of boxes."}
        for bid, texts in ok.items():
            for t in texts:
                with self.subTest(ok=t):
                    self.assertEqual(es.missing_term_groups(b[bid]["terms"], t), [])
        for bid, t in bad.items():
            with self.subTest(bad=t):
                self.assertTrue(es.missing_term_groups(b[bid]["terms"], t))

    def test_new_z_terms(self):
        b = es.EVENT_BEATS[es.MARINA_TORNADO]["slice_3"]
        # 23 Eki (hortum denetimi): Z2 marina ofisinin önü, Z6 dükkân önü (cam/masa grubu çıktı)
        ok = {"Z2": "The tornado dislodges the marina office front, its shutters cartwheeling away.",
              "Z4": "The tornado peels the roof off the marina office, scattering pieces everywhere.",
              "Z6": "The quayside shop's front shatters and its goods fly across the quay."}
        for bid, t in ok.items():
            with self.subTest(ok=bid):
                self.assertEqual(es.missing_term_groups(b[bid]["terms"], t), [])
        self.assertTrue(es.missing_term_groups(b["Z6"]["terms"], "The shop stands dark in the storm."))
        # yeni söküm listesi hortuma özel; heyelanın ortak _TEAR listesi değişmedi
        self.assertIn("dislodge", es._TORNADO_RIP)
        self.assertNotIn("dislodge", es._TEAR)
        self.assertIn("collapse", es._CRASH_DOWN)
        self.assertIn("plummet", es._CRASH_DOWN)

    def test_camera_line_balcony(self):
        # 4 Eki, Bahadır: "High marina terrace" → "High marina balcony"; Kie'ye giden kamera cümlesi düzgün okunur
        from core.creative_engine import DOMAIN_ATTRIBUTES
        self.assertNotIn("High marina terrace", sk.CAMERA_SPOTS)
        self.assertEqual(list(sk.EVENT_SKELETONS[es.MARINA_TORNADO]["spots"]), ["High marina balcony"])
        env = DOMAIN_ATTRIBUTES["coastal_tornado_landfall"]["environments"]
        self.assertIn("High marina balcony", env)
        self.assertNotIn("High marina terrace", env)
        suffix = sk.style_suffix(es.MARINA_TORNADO, None, "High marina balcony")
        self.assertTrue(suffix.startswith("Handheld footage filmed on a high balcony overlooking "   # 21 Eki
                                          "the marina and quay, eye level"), suffix)
        for spot, cam in sk.CAMERA_SPOTS.items():
            self.assertFalse(cam.startswith("from "), spot)   # "standing from ..." kırık cümle olmasın

    def test_z6_break_group_only_marina(self):
        z6 = es.EVENT_BEATS[es.MARINA_TORNADO]["slice_3"]["Z6"]["terms"]
        for t in ("The whirlwind annihilates the shop's glass front, scattering tables and chairs down the quay.",
                  "The tornado strikes a quayside shop, splintering the glass facade and launching tables and chairs.",
                  "The tornado smashes the shop window and chairs and tables fly into the street.",
                  # 4 Eki ikinci tur: kuru provada "obliterates" reddediliyordu
                  "The tornado obliterates the shop's glass facade, violently propelling tables and chairs across the "
                  "drenched street.",
                  "The wind demolishes the shop window and flings tables and chairs.",
                  "The gust tears apart the shop's glass front, hurling tables.",
                  # 23 Eki: Z6 artık dükkânın kendisi (önceki cam ön yüz); bu üçünde "shop" eklendi
                  "The shop front blew apart and chairs flew into the street.",
                  "The shop's glass front ruptures and chairs fly.",
                  "The tornado pulverizes the shop window, scattering tables.",
                  "The storm wreaks havoc on the shop window, throwing chairs.",
                  "The tornado wrecks the shop's glass front and tables tumble out."):
            with self.subTest(text=t):
                self.assertEqual(es.missing_term_groups(z6, t), [])
        # yeni kelimeler başka hiçbir olayın terimlerinde yok (sadece marina Z6)
        new = {"annihilate", "splinter", "obliterate", "demolish", "wreck", "wreak", "rupture", "pulverize",
               "tear apart", "tears apart", "tore apart", "torn apart", "tearing apart",
               "blow apart", "blows apart", "blew apart", "blown apart", "blowing apart"}
        self.assertTrue(new <= set(z6[1]))
        for e, b in es.EVENT_BEATS.items():
            for slot in ("slice_2", "slice_3"):
                for bid, beat in b[slot].items():
                    if (e, bid) == (es.MARINA_TORNADO, "Z6"):
                        continue
                    words = {w for g in beat["terms"] for w in g}
                    self.assertFalse(words & new, (e, bid))

    def test_crash_down_addition_only_widens(self):
        # "collapse" eklenmesi P6'da hiçbir hikâyeyi reddetmeye başlamaz; sadece yeni ifadeleri kabul eder (17 Eki: C6
        # çıktı)
        for e, bid, area in ((es.AVENUE, "P6", "the avenue"),):
            terms = es.EVENT_BEATS[e]["slice_2"][bid]["terms"]
            for t in (f"The SUV is swept up into the air, spins, and crashes down onto {area}.",
                      f"The SUV is lifted, whirls and slams onto {area}.",
                      f"The SUV is lifted, spins and collapses onto {area}."):
                with self.subTest(beat=bid, text=t):
                    self.assertEqual(es.missing_term_groups(terms, t), [])



FIRE = (es.WILDFIRE, es.FACADE_FIRE, es.FIRE_TORNADO)


class TestFireStructure(unittest.TestCase):
    """8 Eki, TASLAK (Bahadır): 🔥 Yangın kategorisi, 3 olay yapılandırılmış hatta (heyelan/hortum deseni, bölge
    görünümü yok). KİLİT: kilit cümleler, kamera satırları, hava, havuz metinleri, yasak eşleşmeler, kamera
    dışlamaları, araç listeleri ve yağmur/uçma yasakları onaysız değişmez. Terim listeleri yangına özel ve yeni."""

    KEY = {
        es.WILDFIRE: "A towering wall of flames sweeps down the forested slope and slams into the edge of the "
                     "neighborhood, igniting roofs and trees.",
        es.FACADE_FIRE: "Flames race up the glass facade of a tower, blowing out windows and raining burning debris "
                        "onto the street.",
        # 15 Eki (2), Bahadır: dev hortum, ölçek kıyası (tests/test_fire_tornado_gate.py ayrıca kilitler). 16 Eki:
        # ortam ekseni; EVENT_KEY_VISUAL ilk ortamın cümlesi, üretimde noktanın ortamınınki (expected_key_visual)
        es.FIRE_TORNADO: es.FIRE_TOR_ENVS["forest_edge"]["key"],   # 18 Eki (2): dönen huni (test_fire_tornado_gate kilitler)
    }
    POOLS = {
        es.WILDFIRE: ({
            "K1": "the {vehicle} reverses hard down the road as a burning tree crashes across the lane in front of it",
            "K2": "a burning tree crashes down onto the {vehicle} and crushes its roof",   # 30 Eki (2)
            "K5": "the {vehicle} U-turns in a cloud of smoke and speeds away as the flames close the road behind it",
            # 18 Eki (2): Parti 2
            "K7": "a wall of flames races up the slope and engulfs the first houses across the street",
            "K8": "the flames leap across the street and ignite the roof of a house",
            "K9": "the {vehicle} speeds past as the roof of a burning house collapses onto the road behind it",
        }, {
            # 17 Eki (temizlik turu): L2 (çit), L6 (direk/tel) çıktı; K3, K4, K6 çıkış bekliyor (grup 4'ün altına düşerdi)
            "L1": "the flames leap onto the roofs of the nearest houses and ignite them one after another",
            "L3": "the fire races across a garden, engulfing a parked trailer and a woodpile",
            "L4": "the wall of flames swallows a row of trees along the road, sending sparks high into the air",
            "L5": "a house roof catches fire and its tiles burst apart in the heat",
            # 18 Eki (2): Parti 2
            "L7": "a house across the street is engulfed and its roof collapses in a burst of flames",
            # 11 Kas 2026 (2), Bahadır: L8, L9 yeni; K1 K5 L3 pasif
            "L8": "a burning house across the street collapses in on itself in a shower of sparks",
            "L9": "the flames engulf a wooden garage and its roof caves in onto the car inside",
        }, {("K1", "L4"), ("K7", "L1"), ("K7", "L5"), ("K7", "L7"), ("K8", "L1"), ("K8", "L5"), ("K8", "L7"),
            ("K7", "L8"), ("K8", "L8"),
            ("K9", "L7"), ("K9", "L8"),   # 11 Kas (3): K9 çatı çöker + ev/çatı çöker
            ("K2", "L9")},   # 11 Kas (4); (K9, L9) uygulanmadı (balkonda K9'un tek eşi kalırdı)
            {"L1": {"Balcony of a hillside house"}, "L5": {"Balcony of a hillside house"}}),
        es.FACADE_FIRE: ({
            "M6": "flaming debris smashes the windshield of the {vehicle} as it brakes hard",
            # 18 Eki (2): Parti 2
            "M7": "burning cladding panels peel off the facade beside the balcony and fall in flames",
            "M8": "flames race up the facade, panel after panel igniting right beside the balcony",
            "M9": "a huge sheet of burning facade tears loose and crashes down the tower",
            "M10": "thick fire pours out of the windows of the floor below the balcony",
            "M11": "a burning balcony slab on the floor above breaks off and crashes down the facade",   # 30 Eki
            # 3 Kas (devam): M6 pasif; M12 araç öğesi deneme
            "M12": "burning wreckage from the facade crashes onto the {vehicle} parked below and flames engulf it",
        }, {
            # 17 Eki (temizlik turu): N2 (tente), N6 (küçük eşya) çıktı; araç maddeleri M1-M5 çıkış bekliyor
            "N1": "a burning section of the roof caves in and a column of flames shoots up from the top floor",
            # 30 Eki, Bahadır (Aşama B): M11, N3, N5 yeni metin
            "N3": "a whole burning balcony tears off the facade and smashes onto the pavement below",
            "N4": "a wall of smoke and fire pours out of the upper floors and rolls up the tower",
            "N5": "the burning top floor caves in and flaming wreckage crashes onto the street",
            # 3 Kas (Aşama 2): N4 pasif; N7 deneme
            "N7": "a whole burning corner of the building breaks away and crashes onto the street below",
        }, {("M7", "N3"), ("M9", "N3"), ("M8", "N1"), ("M10", "N1"), ("M11", "N1"), ("M10", "N4"), ("M10", "N5"),
            ("M11", "N3"),   # 30 Eki (2): balkon iki kez
            ("M7", "N7"), ("M9", "N7"), ("M11", "N7"), ("M12", "N7"), ("M12", "N5")},   # 3 Kas
            {}),
        es.FIRE_TORNADO: ({
            # 15 Eki (2), Bahadır: hortumun büyüklüğü her maddede; T2, T4, T5, U3, U5 yeni (büyük hedefler)
            "T1": "the towering fire tornado lifts the {vehicle} off the road and flings it into a burning tree",
            "T2": "the huge fire tornado hurls a whole burning tree trunk onto the {vehicle}, crushing its roof",
            "T4": "the {vehicle} is shoved sideways as the huge base of the fire tornado sweeps past right behind it",
            "T5": "the huge fire tornado rolls the {vehicle} over onto its roof and it bursts into flames",
            "T6": "huge flaming debris flung by the towering tornado slams into the {vehicle}, which spins and stops "
                  "across the road",
            # 17 Eki, Bahadır (Parti 1): T3 çıktı (fizik 2), T7 yeni. 18 Eki: kısa metinler
            "T7": "the {vehicle} races away from the fire tornado as burning debris crashes down behind it",
            # 11 Kas 2026 (2), Bahadır: T8 yeni; T1 pasif
            "T8": "the base of the fire tornado sweeps over the parked {vehicle} and it bursts into flames where it "
                  "stands",
        }, {
            # 17 Eki, Bahadır: U1 "across the street", nokta kısıtı kalktı; U3-U5 çıktı (kırsal/boş arazi), U7-U11 yeni
            "U2": "the huge fire tornado uproots a cluster of burning trees and flings their trunks down the road",
            "U6": "the towering fire tornado sweeps over a parked trailer and tosses it aside in fire and smoke",
            "U10": "the porch and steps of a house across the street are ripped off and pulled in",
            "U11": "a wooden garage beside a house across the street bursts apart, burning boards spiraling up",
            # 18 Eki (2): column -> funnel
            "U1": "the fire tornado rips the burning roof off a house across the street into its funnel",
            "U7": "a wooden house across the street is torn from its foundation, planks spiraling into the funnel",
            "U8": "the roofs of two houses across the street are ripped off and sucked into the funnel",
            "U9": "the front wall of a house across the street tears away, rubble sucked into the funnel",
        }, {("T1", "U2"), ("T2", "U2"),
            # kod yedeğinin 75 kelimeye sığmadığı çiftler (18 Eki (2): kilit cümle 32-33 kelime)
            ("T6", "U2"), ("T6", "U6"), ("T8", "U2")},   # 11 Kas (2): T8 + U2
            {}),
    }
    # spot (kamera noktası) -> (kamera satırı, PLACE metni = Bahadır'ın ortam tarifi)
    SPOTS = {
        es.WILDFIRE: {
            "Balcony of a hillside house": ("on a balcony of a hillside house overlooking the street and the burning "
                                            "slope", "a hillside village neighborhood"),
            # 31 Eki (kamera-ortam tutarlılığı): önceki "on a roadside embankment above the village road"
            "Embankment above the village road": ("on a roadside embankment above the road",
                                                  "a hillside village neighborhood"),
        },
        es.FACADE_FIRE: {
            # 8 Eki (2), Bahadır: hepsi yüksek; kaldırım noktaları çıktı
            # 31 Eki (3): "the tower" -> "the burning building" (cephe C/E ortamı)
            "Balcony across from a downtown tower": ("on a high balcony across the street from the burning building",
                                                     "the downtown city center"),
            "Rooftop terrace across from a downtown tower": ("on a rooftop terrace across the street from the "
                                                             "burning building", "the downtown city center"),
            "Balcony across from a coastal high-rise": ("on a high balcony across the street from the burning "
                                                        "building", "a high-rise coastal city"),
            "Rooftop terrace across from a coastal high-rise": ("on a rooftop terrace across the street from the "
                                                                "burning building", "a high-rise coastal city"),
        },
        # 16 Eki, Bahadır: ortam ekseni, ortam başına 2 nokta (ağaçlık yerleşim, açık arazi yok)
        es.FIRE_TORNADO: {
            "High balcony at the edge of a wooded neighborhood": (   # 18 Eki (2): kısa kamera noktası
                "on a high balcony above the wooded neighborhood", "a residential area at the edge of a burning forest"),
            # 21 Eki (genel kalite): iki kamera noktası kısa (175)
            "Rooftop terrace above a wooded residential area": ("on a rooftop terrace above a wooded area",
                                                                "a residential area at the edge of a burning forest"),
            "High balcony over a tree-lined residential street": (
                "on a high balcony over a tree-lined street", "a burning tree-lined residential street"),
            "Upper-floor terrace above a street of houses": ("on an upper-floor terrace above a street of houses",
                                                             "a burning tree-lined residential street"),
            "Hillside terrace above a village": ("on a hillside terrace above the village houses",
                                                 "a village of houses at the edge of the burning woods"),
            "High balcony of a village house": ("on a high balcony of a village house",
                                                "a village of houses at the edge of the burning woods"),
        },
    }
    WEATHER = ["hot dry wind and thick smoke haze", "gusty dry wind under an orange smoky sky",
               "heavy smoke and scorching still air"]
    VEHICLES = ["pickup truck", "delivery truck", "white van", "SUV"]
    AWAY = {es.WILDFIRE: "the flames", es.FACADE_FIRE: "the flames", es.FIRE_TORNADO: "the fire tornado"}

    def setUp(self):
        es._BEAT_MEMORY.clear()

    def slices(self, e, b2, b3, vehicle, people):
        s1 = f"{cap(es.NUMBER_WORDS[people])} people run from {self.AWAY[e]}."
        if e == es.FIRE_TORNADO:   # 15 Eki (2): ateş hortumunda kaçanlar ön planda (yakınlık kapısı)
            # 16 Eki: kilit cümle 28-29 kelime; en uzun madde çifti (T3+U3) 75'e sığsın diye kısa insan cümlesi
            s1 = f"{cap(es.NUMBER_WORDS[people])} people run away right below."
        return {"slice_1_rest": es.clean_slice(s1),
                "slice_2": es.clean_slice(cap(es.beat_text(e, "slice_2", b2, vehicle))),
                "slice_3": es.clean_slice(cap(es.beat_text(e, "slice_3", b3)))}

    def build(self, e, b2, b3, spot, vehicle, people=5):
        spec = es.build_spec(e, None, spot, None, b2, b3, vehicle, people)
        slices = self.slices(e, b2, b3, vehicle, people)
        return spec, slices, es.assemble_prompt(spec, slices)

    def codes(self, spec, slices):
        return {i["rule"] for i in es.final_prompt_issues(spec, slices, es.assemble_prompt(spec, slices))}

    def test_menu_and_category(self):
        import bot
        import core.creative_pipeline as cp
        from core.creative_engine import DOMAIN_ATTRIBUTES, ENV_CENTRIC_DOMAINS, MARITIME_INSPIRATION_DOMAINS
        self.assertEqual(es.FIRE_EVENTS, FIRE + (es.HELICOPTER,))   # 10 Eki: 4. olay (TestHelicopter)
        self.assertEqual(bot.DOMAIN_LABELS["fire_disasters"], "🔥 Yangın")
        self.assertEqual([bot.EVENT_LABELS[e] for e in FIRE],
                         ["🔥 Orman yangını mahalleye ulaşır", "🔥 Apartman cephe yangını", "🔥 Ateş hortumu"])
        # 11 Kas (C1): cephe yangını menüden kalktı (sk.DISABLED_EVENTS), etiketi ve havuzu duruyor
        self.assertEqual(sk.skeleton_events("fire_disasters"),
                         [e for e in FIRE if e != es.FACADE_FIRE] + [es.HELICOPTER])
        self.assertEqual(DOMAIN_ATTRIBUTES["fire_disasters"]["ships"], [])
        self.assertEqual(DOMAIN_ATTRIBUTES["fire_disasters"]["environments"],
                         [s for e in FIRE for s in self.SPOTS[e]])
        self.assertIn("fire_disasters", MARITIME_INSPIRATION_DOMAINS)
        self.assertIn("fire_disasters", ENV_CENTRIC_DOMAINS)
        self.assertEqual(sk.PHENOMENA["Yangın"], list(FIRE) + [es.HELICOPTER])
        for e in FIRE:
            with self.subTest(event=e):
                self.assertTrue(es.is_structured(e))
                self.assertNotIn(e, sk.REGION_VIEW_EVENTS)
                self.assertEqual(es.structure_views(e), [None])
                self.assertEqual(cp.EVENT_REQUIRED[e], [])
                self.assertNotIn(e, cp.REQUIRED_APPROVED)      # TASLAK
                self.assertEqual(sk.count_range(e, None), (2, 3) if e == es.FIRE_TORNADO else (3, 6))   # 15 Eki (2)
                self.assertIsNone(sk.EVENT_SKELETONS[e]["ships"])
                self.assertEqual(sk.EVENT_SKELETONS[e]["domain"], "fire_disasters")

    def test_key_visuals_locked_and_pass(self):
        import core.creative_pipeline as cp
        for e in FIRE:
            with self.subTest(event=e):
                self.assertEqual(es.EVENT_KEY_VISUAL[e], self.KEY[e])
                found = {i["rule"] for i in cp.story_rule_issues(e, None, self.KEY[e])}
                self.assertFalse(found & {"a_trigger_first", "e_event_and_ship_named", "required"})
                self.assertIn("a_trigger_first", {i["rule"] for i in cp.story_rule_issues(e, None, "Cars sit still.")})
                self.assertEqual(es.rain_words(self.KEY[e]), [])

    def test_camera_lines_place_and_weather(self):
        from core.creative_engine import DOMAIN_ATTRIBUTES
        for e in FIRE:
            s = sk.EVENT_SKELETONS[e]
            with self.subTest(event=e):
                self.assertEqual(s["weather"], self.WEATHER)
                self.assertIs(s["weather"], sk.FIRE_WEATHER)
                self.assertEqual({k: v for k, v in s["spots"].items()}, {k: p for k, (_, p) in self.SPOTS[e].items()})
                for spot, (camera, place) in self.SPOTS[e].items():
                    self.assertEqual(sk.CAMERA_SPOTS[spot], camera)
                    suffix = sk.style_suffix(e, None, spot)
                    # 15 Eki (2): ateş hortumunda yüksek ve yakın bakış (eye level yok; 16 Eki: "towering" kilit cümlede)
                    after = (", high vantage, the tornado filling half the frame" if e == es.FIRE_TORNADO
                             else ", eye level")
                    self.assertTrue(suffix.startswith(f"Handheld footage filmed {camera}{after}"),   # 21 Eki
                                    suffix)
                    self.assertTrue(suffix.endswith(" No readable signs, text or flags."), suffix)
                    self.assertNotIn("phone", suffix.lower())
                    self.assertEqual(es.rain_words(suffix), [])
                    from core.trace_format import count_constraints
                    self.assertLessEqual(count_constraints(suffix)[0], 8)
                for x in list(s["spots"].values()) + s["weather"] + [s["text"]]:
                    self.assertEqual(es.rain_words(x), [], x)
        # 8 Eki (2): yangında alçak (kaldırım) kamera noktası yok; cephe yangınının 4 noktası da yüksek
        env = DOMAIN_ATTRIBUTES["fire_disasters"]["environments"]
        self.assertFalse([s for s in env if "sidewalk" in s.lower() or "sidewalk" in sk.CAMERA_SPOTS[s]])
        self.assertEqual(len(sk.EVENT_SKELETONS[es.FACADE_FIRE]["spots"]), 4)
        for spot in sk.EVENT_SKELETONS[es.FACADE_FIRE]["spots"]:
            self.assertRegex(sk.CAMERA_SPOTS[spot], r"^on a (high balcony|rooftop terrace) ")
        # mevcut olayların kamera satırları değişmedi (aynı ortam adları başka olaylarda)
        self.assertEqual(sk.CAMERA_SPOTS["Downtown city center"], "on a sidewalk across the street")
        self.assertEqual(sk.CAMERA_SPOTS["High-rise coastal city"], "on a sidewalk across the street")
        self.assertEqual(sk.LANDSLIDE_WEATHER, ["driving rain and wind", "heavy downpour under dark storm light",
                                                "steady heavy rain, grey low cloud"])

    def test_pools_locked(self):
        for e, (s2, s3, pairs, spots) in self.POOLS.items():
            b = es.EVENT_BEATS[e]
            with self.subTest(event=e):
                self.assertEqual({k: v["text"] for k, v in b["slice_2"].items()}, s2)
                self.assertEqual({k: v["text"] for k, v in b["slice_3"].items()}, s3)
                self.assertEqual(b["excluded_pairs"], pairs)
                self.assertEqual(b["excluded_views"], {})
                self.assertEqual(b["excluded_spots"], spots)
                self.assertEqual([n for n, _ in es.EVENT_VEHICLES[e]], self.VEHICLES)
                for t in list(s2.values()) + list(s3.values()):
                    self.assertEqual(es.rain_words(t), [], t)

    def test_fire_term_lists_are_new(self):
        # Yangın maddeleri kaynakta sadece _FIRE_* listelerini kullanır; mevcut sel/heyelan/hortum listelerine
        # (_TEAR, _CRASH_DOWN, _TORNADO_RIP...) başvuru yok. Kimlik (is) karşılaştırması kullanılmaz: Python aynı
        # içerikli sabit demetleri tek nesnede birleştirebilir.
        import ast
        import inspect
        tree = ast.parse(inspect.getsource(es))
        beats = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                     and any(getattr(t, "id", None) == "EVENT_BEATS" for t in n.targets))
        fire_names = {"WILDFIRE", "FACADE_FIRE", "FIRE_TORNADO"}
        seen = 0
        for key, val in zip(beats.keys, beats.values):
            if getattr(key, "id", None) not in fire_names:
                continue
            seen += 1
            for slot in ("slice_2", "slice_3"):
                slot_node = val.values[[k.value for k in val.keys].index(slot)]
                for bid_node, beat in zip(slot_node.keys, slot_node.values):
                    terms = beat.values[[k.value for k in beat.keys].index("terms")]
                    names = {n.id for n in ast.walk(terms) if isinstance(n, ast.Name)}
                    with self.subTest(beat=bid_node.value):
                        self.assertTrue(names and all(n.startswith("_FIRE_") for n in names), names)
        self.assertEqual(seen, 3)
        # mevcut ortak listeler aynı kaldı (örnek kilitler)
        self.assertEqual(es._CRASH_DOWN, ("crash", "slam", "smash", "land", "drop", "plunge", "plummet", "come down",
                                          "comes down", "came down", "fall", "fell", "hit", "strike", "struck",
                                          "collapse"))
        self.assertEqual(es._TEAR, ("tear", "tore", "torn", "rip", "wrench", "sweep", "swept", "carry", "carried",
                                    "pull", "snap", "break", "broke", "collapse", "flatten", "uproot"))
        self.assertEqual(es._FLEE, ("run", "ran", "running", "flee", "fled", "fleeing", "sprint", "scatter", "dash",
                                    "bolt", "race", "scramble", "dart", "hurry"))
        self.assertEqual(es.TOTAL_WORDS, (40, 70))
        # 10 Eki, Bahadır: orman yangını 40-75; 15 Eki: ateş hortumu da 40-75; cephe genel 40-70
        # 11 Kas (3): + devam cümlesi (2a)
        self.assertEqual(es.TOTAL_WORDS_BY_EVENT[es.WILDFIRE], (40, 87))
        self.assertEqual(es.TOTAL_WORDS_BY_EVENT[es.FIRE_TORNADO], (40, 87))
        self.assertNotIn(es.FACADE_FIRE, es.TOTAL_WORDS_BY_EVENT)

    def test_canonical_terms_pass(self):
        for e in FIRE:
            for slot in ("slice_2", "slice_3"):
                for bid, beat in es.EVENT_BEATS[e][slot].items():
                    for vehicle in self.VEHICLES:
                        text = cap(es.beat_text(e, slot, bid, vehicle))
                        with self.subTest(beat=bid, vehicle=vehicle):
                            self.assertEqual(es.missing_term_groups(beat["terms"], text), [])

    def test_variants_and_flame_contact(self):
        ok = {(es.WILDFIRE, "K1"): "The SUV backs up fast as a blazing pine topples across the lane ahead.",
              # 30 Eki (Aşama B): K2 yeni metne göre
              (es.WILDFIRE, "K2"): "A blazing pine topples onto the white van and crushes its roof.",
              (es.WILDFIRE, "K5"): "The pickup truck whips around in the smoke and races off as the fire seals the road.",
              (es.FIRE_TORNADO, "T1"): "The swirling flames heave the van off the road and hurl it into a burning "
                                       "tree.",
              (es.FIRE_TORNADO, "T7"): "The SUV speeds away from the fire tornado as flaming wreckage slams down "
                                       "behind it."}
        bad = {
            # sadece rüzgâr: alev bir şeye değmiyor
            (es.WILDFIRE, "L4"): "The hot wind bends a row of trees along the road.",
            (es.WILDFIRE, "L1"): "Strong wind sweeps over the roofs of the nearest houses.",
            (es.WILDFIRE, "K2"): "The SUV skids to a stop as the wind gusts across the road.",
            (es.FACADE_FIRE, "N4"): "A gust of wind rolls up the tower.",
            (es.FIRE_TORNADO, "U11"): "The wind rattles the door of a garage.",
            # olay eksik
            (es.FIRE_TORNADO, "T1"): "The van is pushed into a burning tree.",
            (es.FIRE_TORNADO, "T7"): "The SUV waits on the road.",
        }
        for (e, bid), s in ok.items():
            slot = "slice_2" if bid[0] in "KMT" else "slice_3"
            with self.subTest(ok=bid):
                self.assertEqual(es.missing_term_groups(es.EVENT_BEATS[e][slot][bid]["terms"], s), [])
        for (e, bid), s in bad.items():
            slot = "slice_2" if bid[0] in "KMT" else "slice_3"
            with self.subTest(bad=bid, text=s):
                self.assertTrue(es.missing_term_groups(es.EVENT_BEATS[e][slot][bid]["terms"], s))

    def test_rain_ban(self):
        for t in ("Heavy rain falls on the burning roofs.", "It is raining.", "The rain-soaked road shines.",
                  "Drenched trees burn.", "Cars roll over the wet asphalt.", "A downpour hits the street.",
                  "The street is soaked.", "Puddles reflect the flames.", "Rainy smoke drifts.",
                  "Embers fall as the rain starts."):
            with self.subTest(text=t):
                self.assertTrue(es.rain_words(t), t)
        for t in ("Embers rain onto the SUV.", "A shower of glowing embers rains onto the street.",
                  "Shattered glass rains onto the van.", "Raining burning debris onto the street.",
                  "Sparks rain down on the road.", "A shower of sparks whips across the street."):
            with self.subTest(text=t):
                self.assertEqual(es.rain_words(t), [], t)
        for e in FIRE:
            spot = next(iter(self.SPOTS[e]))
            b2, b3 = es.allowed_pairs(e, None, spot)[0]
            spec, slices, _ = self.build(e, b2, b3, spot, "SUV")
            with self.subTest(event=e):
                self.assertNotIn("fire_no_rain", self.codes(spec, slices))
                for f in es.SLICE_FIELDS:
                    wet = {**slices, f: es.clean_slice(slices[f].rstrip(".") + " on the wet road")}
                    self.assertIn("fire_no_rain", self.codes(spec, wet), f)
                rain = {**slices, "slice_3": es.clean_slice(slices["slice_3"].rstrip(".") + " in the heavy rain")}
                fb = {i["rule"]: i for i in es.slice_issues(spec, rain)}
                self.assertEqual(fb["fire_no_rain"]["missing"], "yağmur/ıslaklık yasak (rain)")
                self.assertEqual(fb["fire_no_rain"]["feedback"],
                                 "Remove 'rain': the air is hot and dry; no rain, wet or soaked surfaces anywhere.")
        # diğer olaylarda yağmur kapısı yok (heyelan yağmurlu kalır)
        spec = es.build_spec(es.MUDSLIDE, None, "Balcony across a steep hillside street", None, "H3", "M4", "SUV", 4)
        sl = {"slice_1_rest": "Four people run from the mud in the heavy rain.",
              "slice_2": "The SUV is spun around by the mud and dragged downhill in the rain.",
              "slice_3": "A utility pole snaps and falls into the mud on the wet street."}
        self.assertFalse({i["rule"] for i in es.slice_issues(spec, sl)} & {"fire_no_rain", "fire_no_lift"})

    def test_no_lift_only_wildfire_and_facade(self):
        self.assertEqual(es.NO_LIFT_SLICE, {es.WILDFIRE: ("slice_2",), es.FACADE_FIRE: ("slice_2",),
                                            es.HELICOPTER: ("slice_2",)})   # 10 Eki
        for e, b2, b3, spot in ((es.WILDFIRE, "K2", "L3", "Embankment above the village road"),
                                (es.FACADE_FIRE, "M6", "N1", "Rooftop terrace across from a downtown tower")):
            spec, slices, _ = self.build(e, b2, b3, spot, "SUV")
            self.assertNotIn("fire_no_lift", self.codes(spec, slices))
            for add in (", lifted off its wheels", " as it goes airborne", " and is swept up by the blast"):
                lifted = {**slices, "slice_2": es.clean_slice(slices["slice_2"].rstrip(".") + add)}
                with self.subTest(event=e, add=add):
                    self.assertIn("fire_no_lift", self.codes(spec, lifted))
            fb = {i["rule"]: i for i in es.slice_issues(spec, {**slices, "slice_2": "The SUV goes airborne."})}
            self.assertEqual(fb["fire_no_lift"]["feedback"], "In 'slice_2' the SUV stays on the ground: remove "
                                                             "'airborne'.")
        # ateş hortumunda araç havalanır (T1; 17 Eki: T3 çıktı)
        spec, slices, _ = self.build(es.FIRE_TORNADO, "T1", "U6", "Hillside terrace above a village", "SUV", 3)
        self.assertEqual(self.codes(spec, slices), set())

    def test_all_combinations_pass_final_check(self):
        n, longest = 0, 0
        for e in FIRE:
            for spot in sk.view_spots(e, None):
                # 16 Eki: ateş hortumunda kilit cümle noktanın ortamından
                head = f"0-4s: {es.expected_key_visual(e, spot) if e == es.FIRE_TORNADO else self.KEY[e]} "
                pairs = es.allowed_pairs(e, None, spot)
                self.assertTrue(pairs, (e, spot))
                for b2, b3 in pairs:
                    for vehicle in self.VEHICLES:
                        people = 2 + n % 2 if e == es.FIRE_TORNADO else 3 + n % 4   # 15 Eki (2): hortum 2-3
                        spec, slices, prompt = self.build(e, b2, b3, spot, vehicle, people=people)
                        issues = es.final_prompt_issues(spec, slices, prompt, es.assemble_story(spec, slices))
                        if issues:
                            self.fail(f"{e}/{spot}/{b2}+{b3}/{vehicle}: {issues}\n{prompt}")
                        self.assertTrue(prompt.startswith(head))
                        self.assertIn(sk.CAMERA_SPOTS[spot], prompt)
                        longest = max(longest, len(prompt))
                        n += 1
        # 18 Eki (2): orman balkon 15 + set 23; cephe 4 nokta × 17; ateş hortumu 6 nokta × 44 (6 × 8 - 4 hariç çift);
        # × 4 araç
        # 30 Eki (2): cephe (M11, N3). 3 Kas: cephe M6, N4 pasif, M12 + N7 deneme (5 hariç çift): 12 çift
        # 11 Kas (2): orman K1 K5 L3 pasif, L8 L9 yeni (balkon 12, set 16 çift); ateş hortumu T1 pasif, T8 yeni (T8+U2 hariç)
        # 11 Kas (3): orman (K9, L7) (K9, L8) dışlı: balkon 10, set 14. Ateş hortumu bütçe dışlaması (T4, T8 hiçbir finalle
        # 205'e sığmıyor): nokta başına 11 çift
        # 11 Kas (4): bütçe dışlaması kalktı (ateş hortumu 22 çift); orman (K2, L9) dışlı: balkon 9, set 13
        self.assertEqual(n, (9 + 13) * 4 + 12 * 4 * 4 + 22 * 6 * 4)   # 6 Kas: T5, T6, U6, U10 pasif, 22 çift
        self.assertLess(longest, es.MAX_PROMPT_CHARS)

    def test_excluded_spots(self):
        def d3(e, spot):
            return {d for _, d in es.allowed_pairs(e, None, spot)}
        self.assertFalse({"L1", "L5"} & d3(es.WILDFIRE, "Balcony of a hillside house"))
        self.assertTrue({"L1", "L5"} <= d3(es.WILDFIRE, "Embankment above the village road"))
        for spot in self.SPOTS[es.FIRE_TORNADO]:   # 17 Eki: U1 "across the street", her noktada seçilebilir
            self.assertIn("U1", d3(es.FIRE_TORNADO, spot))
        for spot in self.SPOTS[es.FACADE_FIRE]:
            # 17 Eki: N2, N6 çıktı. 3 Kas (Aşama 2): N4 pasif, N7 deneme
            self.assertEqual(d3(es.FACADE_FIRE, spot), {"N1", "N3", "N5", "N7"})

    def test_people_gate_and_line(self):
        import core.creative_pipeline as cp
        for e in FIRE:
            r = {x["rule"]: x for x in es.SLICE_RULES[e]}
            self.assertIs(r["slice_flee"]["terms"], es._FLEE)
            self.assertNotIn("rush", r["slice_flee"]["terms"])
            self.assertEqual(r["slice_flee"]["feedback"],
                             f"'slice_1_rest' must show people running away from {self.AWAY[e]}.")
        # 15 Eki (2): ateş hortumu 2-3 kişi, ön planda (yakınlık ipucu ve kapısı), dilim bütçesi satırı
        spec, slices, _ = self.build(es.FIRE_TORNADO, "T2", "U6", "Hillside terrace above a village", "SUV", 3)
        msg = cp._slices_message(spec, "P", "W", 2, 3, [], None)
        self.assertIn("\nVEHICLE: SUV\nPEOPLE RUNNING AWAY: three (slice_1_rest must say that three people run away "
                      "from the fire tornado, in the street right below, in the lower half of the frame)\nWORD BUDGET: ",   # 22 Eki
                      msg)

        def codes(s1):
            return self.codes(spec, {**slices, "slice_1_rest": es.clean_slice(s1)})
        self.assertFalse(codes("Three drivers sprint away from the fire tornado right below.")
                         & {"slice_flee", "slice_count", "slice_near_camera"})
        self.assertIn("slice_count", codes("Two drivers sprint away from the fire tornado right below."))
        self.assertIn("slice_flee", codes("Three drivers rush away from the fire tornado right below."))   # "rush" yok
        self.assertIn("slice_flee", codes("Three drivers stare at the fire tornado right below."))
        self.assertIn("slice_near_camera", codes("Three drivers sprint away from the fire tornado."))

    def test_message_camera_place_weather(self):
        import core.creative_pipeline as cp
        spec, _, _ = self.build(es.WILDFIRE, "K2", "L3", "Balcony of a hillside house", "white van", 4)
        msg = cp._slices_message(spec, "a hillside village neighborhood", self.WEATHER[1], 3, 6, [], None)
        self.assertEqual(
            msg,
            "OPENING SENTENCE (fixed, already written): " + self.KEY[es.WILDFIRE] + "\n"
            "PLACE: a hillside village neighborhood\nWEATHER: gusty dry wind under an orange smoky sky\n"
            "PEOPLE VISIBLE: 3 to 6\nVEHICLE: white van\n"
            "PEOPLE RUNNING AWAY: four (slice_1_rest must say that four people run away from the flames)\n"
            + es.word_budget_line(spec) +   # 18 Eki (2): bütçe satırı
            "4-9s EVENT: a burning tree crashes down onto the white van and crushes its roof\n"
            "9-15s EVENT: the fire races across a garden, engulfing a parked trailer and a woodpile\n"
            "RECENT STORIES:\n- (none)")
        self.assertEqual(es.rain_words(msg), [])
        self.assertEqual(spec["suffix"], sk.style_suffix(es.WILDFIRE, None, "Balcony of a hillside house"))

    def test_scene_without_view(self):
        import asyncio
        import core.creative_pipeline as cp
        calls = []

        async def gpt(system, user, **kw):
            calls.append(user)
            line = dict(l.split(": ", 1) for l in user.splitlines()
                        if l.startswith(("4-9s EVENT", "9-15s EVENT", "PEOPLE RUNNING AWAY")))
            word = line["PEOPLE RUNNING AWAY"].split()[0]
            away = line["PEOPLE RUNNING AWAY"].split("run away from ")[1].rstrip(")")
            # 15 Eki (2): ateş hortumunda yakınlık ipucu ve 10 kelimelik bütçe (kilit cümle 26 kelime)
            s1 = (f"{cap(word)} people run from it right below." if "fire tornado" in away
                  else f"{cap(word)} people run from {away}.")
            return {"slice_1_rest": s1,
                    "slice_2": cap(line["4-9s EVENT"]) + ".", "slice_3": cap(line["9-15s EVENT"]) + "."}
        for e in FIRE:
            with self.subTest(event=e):
                calls.clear()   # 11 Kas (3): olay başına çağrı listesi (HEDEF 8'de boş kalır)
                scene = asyncio.run(cp.build_creative_scene("fire_disasters", e, [], [], gpt))
                t = scene["trace"]
                self.assertIsNone(t["view"])
                self.assertIsNone(scene["ship"])
                self.assertIn(t["spot"], self.SPOTS[e])
                # 21 Eki (Aşama 5): ortam seçiliyse PLACE ortam metni; ışık listesi genişledi (kapsam)
                import core.scene_env as sv
                senv = scene["structure"]["axes"].get("ortam")
                self.assertEqual(t["place"], sv.env_text(e, senv) or self.SPOTS[e][t["spot"]][1])
                self.assertIn(t["weather"], self.WEATHER + list(sv.LIGHT_ADD[e]))
                self.assertIn(t["vehicle"], self.VEHICLES)
                self.assertIn(t["people_running"], (2, 3) if e == es.FIRE_TORNADO else (3, 4, 5, 6))
                self.assertIn(f"|{t['spot'].lower()}##{t['beats']}|", scene["combo_key"])
                self.assertTrue(scene["combo_key"].startswith("fire_disasters|none|"))
                self.assertTrue(sk.is_current_universe_combo(scene["combo_key"]))
                assert_frame_camera(self, scene)   # 21 Eki (Aşama 4): kamera yeri kadraj ekseninden
                spec, sl = scene["structure"]["spec"], scene["structure"]["slices"]
                self.assertEqual(es.final_prompt_issues(spec, sl, scene["prompt"], scene["story"]), [])
                if es.code_story(e):   # 11 Kas (3): HEDEF 8'de GPT hikâye çağrısı yok
                    self.assertEqual(calls, [])
                    self.assertEqual(scene["structure"]["story_source"], "Hikâye: kod (birebir)")
                else:
                    self.assertIn(f"run away from {self.AWAY[e]}", calls[-1])

    def test_no_candidates_never(self):
        from itertools import combinations
        for e in FIRE:
            # 17 Eki: orman yangını ve ateş hortumunda aday kalmazsa derinlik 1'e düşer (BEAT_BLOCK_FALLBACK_EVENTS)
            k = 1 if e in es.BEAT_BLOCK_FALLBACK_EVENTS else es.RECENT_BEAT_BLOCK
            b = es.EVENT_BEATS[e]
            for spot in sk.view_spots(e, None):
                pairs = es.allowed_pairs(e, None, spot)
                worst = min(sum(1 for v, d in pairs if v not in x2 and d not in x3)
                            for x2 in map(set, combinations(b["slice_2"], k))
                            for x3 in map(set, combinations(b["slice_3"], k)))
                with self.subTest(event=e, spot=spot):
                    self.assertGreater(worst, 0)


class TestOct10Changes(unittest.TestCase):
    """10 Eki, Bahadır: hortum cadde yüksek balkon, orman 75 kelime + terim genişletmesi. KİLİT."""

    def test_avenue_high_balcony_cameras(self):
        cams = {"High balcony over a downtown avenue": "on a high balcony across the street, overlooking the avenue",
                "Upper-floor balcony over a residential avenue":
                    "on an upper-floor balcony across the street, overlooking the avenue",
                "High balcony over a high-rise avenue": "on a high balcony across the street, overlooking the avenue"}
        places = ["a palm-lined coastal avenue downtown",
                  "a palm-lined coastal avenue through a residential neighborhood",
                  "a palm-lined coastal avenue below high-rise towers"]
        s = sk.EVENT_SKELETONS[es.AVENUE]
        self.assertEqual(list(s["spots"]), list(cams))
        self.assertEqual(list(s["spots"].values()), places)              # yer metinleri aynı kaldı
        for spot, cam in cams.items():
            self.assertEqual(sk.CAMERA_SPOTS[spot], cam)
            suffix = sk.style_suffix(es.AVENUE, None, spot)
            self.assertTrue(suffix.startswith(f"Handheld footage filmed {cam}, eye level,"), suffix)   # 21 Eki
        self.assertEqual(es.EVENT_BEATS[es.AVENUE]["excluded_spots"], {})

    def test_other_tornado_and_beach_cameras_unchanged(self):
        self.assertEqual({spot: sk.CAMERA_SPOTS[spot] for spot in sk.EVENT_SKELETONS[es.LANDFALL]["spots"]}, {
            "Beachfront promenade": "further along the promenade",
            "Residential coastal district": "on a front porch across the street",
            "Downtown city center": "on a sidewalk across the street"})
        self.assertEqual({spot: sk.CAMERA_SPOTS[spot] for spot in sk.EVENT_SKELETONS[es.MARINA_TORNADO]["spots"]},
                         {"High marina balcony": "on a high balcony overlooking the marina and quay"})
        beach = "Tornado approaching an open beach"
        self.assertEqual({spot: sk.CAMERA_SPOTS[spot] for spot in sk.EVENT_SKELETONS[beach]["spots"]}, {
            "Open sandy beach": "at the top of the beach", "Wide public beach": "at the top of the beach",
            "Coastal resort beach": "on a hotel terrace above the beach"})
        # eski cadde noktaları tablolarda kalır (başka olaylar kullanıyor)
        self.assertEqual(sk.CAMERA_SPOTS["High-rise coastal city"], "on a sidewalk across the street")
        self.assertIn("Downtown city center", sk.EVENT_SKELETONS[es.FLOOD]["spots"])
        from core.creative_engine import DOMAIN_ATTRIBUTES
        env = DOMAIN_ATTRIBUTES["coastal_tornado_landfall"]["environments"]
        for old in ("Downtown city center", "Residential coastal district", "High-rise coastal city"):
            self.assertIn(old, env)

    def test_wildfire_75_words_only(self):
        self.assertEqual(es.TOTAL_WORDS_BY_EVENT[es.WILDFIRE], (40, 87))   # 11 Kas (3): + devam cümlesi
        self.assertEqual(es.TOTAL_WORDS, (40, 70))

        def rules(event, spot, b2, b3, words):
            spec = es.build_spec(event, None, spot, None, b2, b3, "SUV", 5)
            s2 = es.clean_slice(cap(es.beat_text(event, "slice_2", b2, "SUV")))
            s3 = es.clean_slice(cap(es.beat_text(event, "slice_3", b3)))
            base = len(es.plain_story(spec, {"slice_1_rest": "", "slice_2": s2, "slice_3": s3}).split())
            extra = words - base - 6
            sl = {"slice_1_rest": es.clean_slice("Five people run from the flames" + " far" * extra),
                  "slice_2": s2, "slice_3": s3}
            self.assertEqual(len(es.plain_story(spec, sl).split()), words)
            return {i["rule"] for i in es.slice_issues(spec, sl)}
        for words, bad in ((70, False), (87, False), (88, True)):   # 11 Kas (3): 40-87
            with self.subTest(event="orman", words=words):
                self.assertEqual("total_words" in rules(es.WILDFIRE, "Embankment above the village road", "K2",
                                                         "L3", words), bad)
        for words, bad in ((70, False), (71, True)):
            with self.subTest(event="cephe", words=words):
                self.assertEqual("total_words" in rules(es.FACADE_FIRE, "Rooftop terrace across from a downtown tower",
                                                         "M6", "N3", words), bad)   # 18 Eki (2): M5 çıktı

    def test_fire_term_additions(self):
        for w in ("fiery", "aflame", "smolder", "smoulder"):
            self.assertIn(w, es._FIRE_FLAME)
        for w in ("maneuver", "manoeuvre", "evade", "sidestep", "careen", "zigzag"):
            self.assertIn(w, es._FIRE_SWERVE)
        # 18 Eki (2): K4 havuzdan çıktı; eklenen terimler aynı gruplarla (K4'ün eski grupları) denetlenir
        k4 = [es._FIRE_SWERVE, es._FIRE_FLAME, es._FIRE_TREE, es._FIRE_RAIL]
        # 8 Eki canlı ret: "fiery" ve "maneuvers" eşleşmiyordu
        for t in ("The SUV maneuvers around a falling fiery pine and slams into the guardrail.",
                  "The small car sidesteps a toppling pine, smouldering branches everywhere, and hits the barrier.",
                  "The white van careens past a fiery tree and crashes into the railing."):
            with self.subTest(text=t):
                self.assertEqual(es.missing_term_groups(k4, t), [])
        # sadece rüzgâr hâlâ geçmez
        self.assertTrue(es.missing_term_groups(k4, "The SUV maneuvers around a pine bending in the wind and hits the "
                                                   "guardrail."))


class TestHelicopter(unittest.TestCase):
    """10 Eki, Bahadır: 🔥 Yangın söndürme helikopteri (4. yangın olayı). Havuzlar ONAYLI. KİLİT."""

    E = es.HELICOPTER
    # 31 Eki (3), Bahadır: su tarifi (kova yükü bir anda geniş düşen tabaka)
    KEY = ("A firefighting helicopter swoops over a hillside neighborhood and its bucket releases its whole load at once "
           "in a wide falling sheet onto the wall of flames racing toward the houses.")
    S2 = {
        "F1": "the falling sheet of water slams into the flames, flattening a section of the wall into white steam",
        # 30 Eki, Bahadır (Aşama B): F2, F4, F6, G6, G7 yeni metin
        "F2": "the falling sheet of water crashes onto a burning roof and the charred roof caves in",
        "F3": "the {vehicle} speeds down the street as the helicopter's downdraft whips smoke and embers across the road",
        "F4": "the downdraft fans the flames into a wooden house and its roof collapses in a burst of sparks",   # 30 Eki (3)
        "F5": "the falling sheet of water smashes a burning wooden deck off the back of a house",   # 31 Eki (3)
        "F6": "a burning tree crashes across the road and the {vehicle} swerves into a garden wall, crumpling its front",
    }
    S3 = {
        "G1": "the flames fight back, a fresh burst of fire swallowing trees beside the water line",
        "G2": "the helicopter circles back and another falling sheet of water puts out a row of burning trees in steam",
        "G3": "the downdraft topples a burning tree onto the house next door, smashing through its roof",   # 30 Eki (2)
        # 17 Eki (temizlik turu): G4 çıktı (küçük/belirsiz, yakın 2)
        "G5": "the helicopter pulls up and away as the flames roar back behind it",
        "G6": "the downdraft knocks a burning carport roof flat onto the cars beneath it",
        "G7": "the falling sheet of water hits a burning garage across the street and its walls collapse in steam",
        # 11 Kas 2026 (2), Bahadır: G8, G9 yeni; F3 G1 G5 pasif
        "G8": "a burning wooden house beside the water line collapses in on itself in a burst of sparks and steam",
        "G9": "the downdraft tears the burning roof off a wooden shed and its walls fall in",
    }
    SPOTS = {"Balcony of a hillside house": "on a balcony of a hillside house overlooking the street and the burning "
                                            "slope",
             "Embankment above the village road": "on a roadside embankment above the road"}   # 31 Eki
    VEHICLES = ["pickup truck", "delivery truck", "white van", "SUV"]

    def setUp(self):
        es._BEAT_MEMORY.clear()

    def slices(self, b2, b3, vehicle, people, s1=None):
        return {"slice_1_rest": es.clean_slice(s1 or f"{cap(es.NUMBER_WORDS[people])} people run from the flames."),
                "slice_2": es.clean_slice(cap(es.beat_text(self.E, "slice_2", b2, vehicle))),
                "slice_3": es.clean_slice(cap(es.beat_text(self.E, "slice_3", b3)))}

    def build(self, b2, b3, spot="Embankment above the village road", vehicle="SUV", people=5, **kw):
        if not es.uses_vehicle(self.E):   # 3 Ara 2026 (araç kuralı): F6 pasif, helikopterde araçlı öğe kalmadı
            vehicle = None
        spec = es.build_spec(self.E, None, spot, None, b2, b3, vehicle, people)
        sl = self.slices(b2, b3, vehicle, people, **kw)
        return spec, sl

    def codes(self, spec, sl):
        return {i["rule"] for i in es.final_prompt_issues(spec, sl, es.assemble_prompt(spec, sl))}

    def test_menu_and_registrations(self):
        import bot
        import core.creative_pipeline as cp
        from core.creative_engine import DOMAIN_ATTRIBUTES
        self.assertEqual(self.E, "Firefighting helicopter drops water on the flames racing toward a hillside "
                                 "neighborhood")
        self.assertEqual(bot.EVENT_LABELS[self.E], "🔥 Yangın söndürme helikopteri")
        self.assertEqual(DOMAIN_ATTRIBUTES["fire_disasters"]["events"][-1], self.E)
        self.assertIn(self.E, es.FIRE_EVENTS)
        self.assertIn(self.E, es.NO_RAIN_EVENTS)
        self.assertEqual(es.WATER_DROP_EVENTS, (self.E,))
        self.assertEqual(cp.EVENT_REQUIRED[self.E], [])
        self.assertNotIn(self.E, cp.REQUIRED_APPROVED)
        self.assertIn(self.E, cp.EVENT_OUTCOMES)
        self.assertEqual(sk.count_range(self.E, None), (3, 6))
        self.assertEqual(es.TOTAL_WORDS_BY_EVENT[self.E], (40, 92))   # 11 Kas (3): + devam cümlesi (11)
        self.assertEqual(es.structure_views(self.E), [None])
        self.assertEqual([n for n, _ in es.EVENT_VEHICLES[self.E]], self.VEHICLES)

    def test_key_visual_and_pools_locked(self):
        import core.creative_pipeline as cp
        self.assertEqual(es.EVENT_KEY_VISUAL[self.E], self.KEY)
        found = {i["rule"] for i in cp.story_rule_issues(self.E, None, self.KEY)}
        self.assertFalse(found & {"a_trigger_first", "e_event_and_ship_named", "required"})
        b = es.EVENT_BEATS[self.E]
        self.assertEqual({k: v["text"] for k, v in b["slice_2"].items()}, self.S2)
        self.assertEqual({k: v["text"] for k, v in b["slice_3"].items()}, self.S3)
        self.assertEqual(b["excluded_pairs"], {("F1", "G3"), ("F2", "G2"), ("F5", "G3"),
                                               ("F2", "G8"), ("F4", "G8"), ("F4", "G9"),   # 11 Kas (2): aynı yapı iki kez
                                               ("F2", "G9"), ("F6", "G3")})   # 11 Kas (4)
        self.assertEqual(b["excluded_views"], {})
        # kamera evi: yanan çatıya/eve su (F2, F5) balkon noktasında seçilmez (17 Eki: G4 çıktı, kısıtı onunla gitti)
        # 30 Eki (2): G3 yan eve devrilen ağaç aynı sebeple
        self.assertEqual(b["excluded_spots"], {"F2": {"Balcony of a hillside house"},
                                               "F5": {"Balcony of a hillside house"},
                                               "G3": {"Balcony of a hillside house"}})

    def test_cameras_high_and_weather(self):
        s = sk.EVENT_SKELETONS[self.E]
        self.assertEqual(list(s["spots"]), list(self.SPOTS))
        self.assertEqual(set(s["spots"].values()), {"a hillside village neighborhood"})
        self.assertIs(s["weather"], sk.FIRE_WEATHER)
        for spot, cam in self.SPOTS.items():
            self.assertEqual(sk.CAMERA_SPOTS[spot], cam)
            suffix = sk.style_suffix(self.E, None, spot)
            self.assertTrue(suffix.startswith(f"Handheld footage filmed {cam}, eye level"))   # 21 Eki
            self.assertIn("the camera pans to follow the firefighting helicopter", suffix)
            self.assertTrue(suffix.endswith(" No readable signs, text or flags."))
            self.assertEqual(es.rain_words(suffix, True), [])
        # orman yangını aynı iki noktayı kullanmaya devam eder
        self.assertEqual(list(sk.EVENT_SKELETONS[es.WILDFIRE]["spots"]), list(self.SPOTS))

    def test_term_lists_fire_only_and_canonical_pass(self):
        import ast
        import inspect
        tree = ast.parse(inspect.getsource(es))
        beats = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                     and any(getattr(t, "id", None) == "EVENT_BEATS" for t in n.targets))
        node = next(v for k, v in zip(beats.keys, beats.values) if getattr(k, "id", None) == "HELICOPTER")
        names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        self.assertTrue(names and all(n.startswith("_FIRE_") for n in names), names)
        for slot in ("slice_2", "slice_3"):
            for bid, beat in es.EVENT_BEATS[self.E][slot].items():
                for v in self.VEHICLES:
                    text = cap(es.beat_text(self.E, slot, bid, v))
                    with self.subTest(beat=bid, vehicle=v):
                        self.assertEqual(es.missing_term_groups(beat["terms"], text), [])
                        self.assertEqual(es.rain_words(text, True), [])

    def test_variants_and_wrong_event(self):
        ok = {"F1": "The water crashes into the blaze, turning a stretch of flames into white vapor.",
              "F3": "The pickup truck races away as the rotor wash blasts smoke and sparks over the road.",
              "F6": "A blazing tree falls across the road and the SUV veers into a garden wall, crumpling its "
                    "front.",   # 30 Eki (Aşama B)
              "G2": "The chopper returns and dumps more water, dousing a line of burning pines in steam.",
              "G3": "The rotor wash knocks a burning pine onto the neighbouring house and it smashes the roof.",
              "G5": "The helicopter climbs away as the fire flares again behind it."}
        bad = {"F1": "The helicopter flies over the neighborhood.",
               "F4": "The helicopter roars low over the street.",
               "G2": "The helicopter circles back over the trees.",
               "G6": "A second helicopter appears over the road."}
        for bid, s in ok.items():
            slot = "slice_2" if bid[0] == "F" else "slice_3"
            with self.subTest(ok=bid):
                self.assertEqual(es.missing_term_groups(es.EVENT_BEATS[self.E][slot][bid]["terms"], s), [])
        for bid, s in bad.items():
            slot = "slice_2" if bid[0] == "F" else "slice_3"
            with self.subTest(bad=bid):
                self.assertTrue(es.missing_term_groups(es.EVENT_BEATS[self.E][slot][bid]["terms"], s))

    def test_water_not_rain(self):
        # su bırakma ıslaklığı serbest, yağış yine yasak
        for t in ("A drenching cascade of water spills across the road.", "The roofs are soaked and wet.",
                  "Water rains down on the burning roofs."):
            with self.subTest(text=t):
                self.assertEqual(es.rain_words(t, True), [])
        for t in ("Heavy rain falls on the flames.", "A downpour hits the street.", "The rain-soaked road.",
                  "Rainy smoke drifts."):
            with self.subTest(text=t):
                self.assertTrue(es.rain_words(t, True))
        # diğer yangın olaylarında "drench" hâlâ reddedilir (varsayılan davranış aynı)
        self.assertEqual(es.rain_words("A drenching cascade of water spills across the road."), ["drench"])
        with self.old_vehicle_beats():   # 3 Ara: F6 pasif; kural testi eski araçlı öğeyle
            spec, sl = self.build("F6", "G1", vehicle="white van")
            self.assertNotIn("fire_no_rain", self.codes(spec, sl))
            rain = {**sl, "slice_3": es.clean_slice(sl["slice_3"].rstrip(".") + " in the heavy rain")}
            self.assertIn("fire_no_rain", self.codes(spec, rain))
        wf = es.build_spec(es.WILDFIRE, None, "Embankment above the village road", None, "K2", "L3", "SUV", 5)
        wsl = {"slice_1_rest": "Five people run from the flames.",
               "slice_2": "The SUV skids to a stop as flames leap across the road and lick its hood.",
               "slice_3": "The fire races across a garden, engulfing a trailer and a woodpile on the drenched lawn."}
        self.assertIn("fire_no_rain", {i["rule"] for i in es.slice_issues(wf, wsl)})

    def old_vehicle_beats(self):
        """3 Ara 2026 (araç kuralı): F3 ve F6 pasif, helikopterde araç ekseni yok. Kapı kuralı testleri eski araçlı
        öğeleri geçici olarak aktif sayar (üretim davranışı değişmez)."""
        from unittest.mock import patch
        return patch.dict(es.DISABLED_BEATS, {self.E: es.DISABLED_BEATS[self.E] - {"F3", "F6"}})

    def test_no_vehicle_axis_after_3ara(self):
        self.assertFalse(es.uses_vehicle(self.E))
        self.assertTrue({"F3", "F6"} <= es.disabled_beats(self.E))

    def test_vehicle_required_only_in_vehicle_beats(self):
        with self.old_vehicle_beats():
            self._vehicle_required_only_in_vehicle_beats()

    def _vehicle_required_only_in_vehicle_beats(self):
        for b2 in ("F1", "F2", "F4", "F5"):
            spec, sl = self.build(b2, "G1", vehicle="pickup truck")
            with self.subTest(beat=b2):
                self.assertNotIn("beat_vehicle", self.codes(spec, sl))
        for b2 in ("F3", "F6"):
            spec, sl = self.build(b2, "G1", vehicle="pickup truck")
            no_vehicle = {**sl, "slice_2": es.clean_slice(sl["slice_2"].replace("pickup truck", "crowd"))}
            with self.subTest(beat=b2):
                self.assertNotIn("beat_vehicle", self.codes(spec, sl))
                self.assertIn("beat_vehicle", self.codes(spec, no_vehicle))

    def test_no_lift(self):
        with self.old_vehicle_beats():   # 3 Ara: F3 pasif; kural testi eski araçlı öğeyle
            spec, sl = self.build("F3", "G1")
            lifted = {**sl, "slice_2": es.clean_slice(sl["slice_2"].rstrip(".") + ", lifted off its wheels")}
            self.assertIn("fire_no_lift", self.codes(spec, lifted))

    def test_total_words_75(self):
        spec, sl = self.build("F2", "G2")
        base = len(es.plain_story(spec, {**sl, "slice_1_rest": ""}).split())
        for words, bad in ((92, False), (93, True)):   # 11 Kas (3): 40-92
            s1 = "Five people run from the flames" + " far" * (words - base - 6)
            sl2 = {**sl, "slice_1_rest": es.clean_slice(s1)}
            self.assertEqual(len(es.plain_story(spec, sl2).split()), words)
            with self.subTest(words=words):
                self.assertEqual("total_words" in {i["rule"] for i in es.slice_issues(spec, sl2)}, bad)

    def test_all_combinations_and_spot_exclusions(self):
        def pairs(spot):
            return es.allowed_pairs(self.E, None, spot)
        balcony = pairs("Balcony of a hillside house")
        self.assertFalse({v for v, _ in balcony} & {"F2", "F5"})
        self.assertNotIn("G3", {d for _, d in balcony})   # 30 Eki (2)
        # 17 Eki: G4 çıktı, 9-15s'de 5 madde. 30 Eki (2): G3 balkonda yok (F3, F4, F6 ile eşleşmesi düştü)
        # 11 Kas (2): F3 G1 G5 pasif, G8 G9 yeni; (F2, G8) (F4, G8) (F4, G9) hariç. Balkon 3 x 4 - 2, set 5 x 5 - 6
        # 11 Kas (3): bütçe dışlaması (F6, G2) (F6, G8)
        # 11 Kas (4): bütçe dışlaması kalktı; (F2, G9) (F6, G3) dışlı ((F2, G6) uygulanmadı: F2'nin tek eşi kalırdı)
        # 3 Ara 2026 (araç kuralı): F6 pasif; balkon 2 x 4 - 2 (F1, F4), set 4 x 5 - 7; araç ekseni yok
        self.assertEqual(len(balcony), 2 * 4 - 2)
        self.assertEqual(len(pairs("Embankment above the village road")), 13)
        n = 0
        for spot in self.SPOTS:
            for b2, b3 in pairs(spot):
                for v in (self.VEHICLES if es.uses_vehicle(self.E) else [None]):
                    spec, sl = self.build(b2, b3, spot=spot, vehicle=v, people=3 + n % 4)
                    issues = es.final_prompt_issues(spec, sl, es.assemble_prompt(spec, sl), es.assemble_story(spec, sl))
                    if issues:
                        self.fail(f"{spot}/{b2}+{b3}/{v}: {issues}")
                    n += 1
        self.assertEqual(n, 6 + 13)   # 3 Ara (araç kuralı): araç ekseni yok. Önceki (10 + 17) * 4   # 11 Kas (4)   # 11 Kas (2) (önceki 16 + 27; 30 Eki (2): G3 balkonda yok)
        # 4-9s dışlaması helikopterden önceki olaylarda hiçbir şeyi değiştirmez (onların dışlamalarının hepsi 9-15s).
        # 10 Eki: volkanda da 4-9s kamera dışlaması var (TestVolcano)
        for e, b in es.EVENT_BEATS.items():
            if e != self.E and e not in es.VOLCANO_EVENTS + es.AVALANCHE_EVENTS + es.EARTHQUAKE_EVENTS:   # 13 Eki: çığ; 14 Eki: deprem da
                self.assertFalse(set(b["excluded_spots"]) & set(b["slice_2"]), e)

    def test_no_candidates_never(self):
        from itertools import combinations
        b = es.EVENT_BEATS[self.E]
        for spot in self.SPOTS:
            ps_ = es.allowed_pairs(self.E, None, spot)
            # 11 Kas (2): helikopter BEAT_BLOCK_FALLBACK_EVENTS'te (aday kalmazsa derinlik 1)
            k = 1 if self.E in es.BEAT_BLOCK_FALLBACK_EVENTS else es.RECENT_BEAT_BLOCK
            worst = min(sum(1 for v, d in ps_ if v not in x2 and d not in x3)
                        for x2 in map(set, combinations(b["slice_2"], k))
                        for x3 in map(set, combinations(b["slice_3"], k)))
            with self.subTest(spot=spot):
                self.assertGreater(worst, 0)

    def test_scene_build(self):
        import asyncio
        import core.creative_pipeline as cp

        async def gpt(system, user, **kw):
            line = dict(l.split(": ", 1) for l in user.splitlines()
                        if l.startswith(("4-9s EVENT", "9-15s EVENT", "PEOPLE RUNNING AWAY")))
            word = line["PEOPLE RUNNING AWAY"].split()[0]
            return {"slice_1_rest": f"{cap(word)} people run from the flames.",
                    "slice_2": cap(line["4-9s EVENT"]) + ".", "slice_3": cap(line["9-15s EVENT"]) + "."}
        scene = asyncio.run(cp.build_creative_scene("fire_disasters", self.E, [], [], gpt))
        t = scene["trace"]
        self.assertIn(t["spot"], self.SPOTS)
        # 21 Eki (Aşama 4): kamera yeri kadraj ekseninden (kendi spotu, ödünç ya da kütüphane)
        assert_frame_camera(self, scene)
        self.assertTrue(scene["combo_key"].startswith("fire_disasters|none|firefighting helicopter"))
        spec, sl = scene["structure"]["spec"], scene["structure"]["slices"]
        self.assertEqual(es.final_prompt_issues(spec, sl, scene["prompt"], scene["story"]), [])


# 13 Eki (4), Bahadır: lav nehri çıkarıldı, volkan 3 olay
VOLC = (es.ERUPTION, es.PYROCLASTIC, es.VOLCANIC_BOMBS)
# 13 Eki, Bahadır: volkan kamera cümlesi, kamera sabit, takip (pan) yok. 13 Eki (3): tekrarsız şablon. 18 Eki: patlama
# ve bombalarda 175 kelime için kısa şablon (aynı kurallar); kül bulutu bu turda dokunulmadı (eski şablon)
VOLC_CAMERA_LONG = ("Handheld footage shot by a person standing {cam}, high vantage looking down over the village street "
                    "toward the erupting volcano; slight hand shake, the camera stays fixed on the {perch}, tilting down "
                    "no more than slightly and never descending, the erupting volcano always visible in the upper third "
                    "of the frame, a corner of the {perch} railing in the foreground; one continuous shot, no zoom, no "
                    "cuts.")
VOLC_CAMERA_SHORT = ("Handheld footage shot by a person standing {cam}, high vantage over the village street toward the "
                     "erupting volcano; slight hand shake, the camera stays fixed on the {perch}, tilting down only "
                     "slightly, never descending, the erupting volcano always visible in the upper third of the frame, a "
                     "{perch} railing corner in the foreground; one continuous shot, no zoom, no cuts.")
# 13 Eki (3), Bahadır kararı: volkan giyim/ışık satırları kısa ifade (aynı kısıtlar). 18 Eki: "matching the weather" çıktı
# 21 Eki (genel kalite): üniforma cümlesi çıktı, herkes sivil; kül bulutu da kısa satır; gerçek zaman cümlesi. Önceki:
# "Bystanders wear civilian clothes, no hi-vis PPE; responders wear service uniforms. Raw natural light (matching the
# weather), never glossy or CGI; no hazmat suits."
VOLC_GUARD_SHORT = ("All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. "
                    "Everything moves in real time, never in slow motion, people run at full speed.")
VOLC_GUARD_LONG = VOLC_GUARD_SHORT


def volc_camera(e):
    return VOLC_CAMERA_LONG if e == es.PYROCLASTIC else VOLC_CAMERA_SHORT


def volc_guard(e):
    return VOLC_GUARD_LONG if e == es.PYROCLASTIC else VOLC_GUARD_SHORT
# 13 Eki (4): bombalarda R6 ve T5 birlikte kelimesi kelimesine 175 kelimeyi aşıyor (balkon noktasında 178); gerçek akışta
# GPT kapının "kısalt" geri bildirimiyle kısaltır. Testlerdeki sahte GPT de kısa hâli yazar.
SHORT = {"a volcanic bomb hits a row of street trees and splits one in two as it falls in flames":
         "a volcanic bomb splits a street tree in two and it falls in flames",
         "a volcanic bomb lands in the middle of the street and the road blasts apart in a crater of sparks and rock":
         "a volcanic bomb lands mid-street and the road blasts apart in a crater"}


def short(text: str) -> str:
    return cap(SHORT.get(text[0].lower() + text[1:], text))


class TestVolcano(unittest.TestCase):
    """10 Eki, Bahadır: 🌋 Volkan (13 Eki 4: 3 olay, yapılandırılmış hat). Her madde somut temas/yıkım; terim kapısı baştan geniş
    (GPT'nin doğal anlatımı reddedilmez, sadece atmosfer cümlesi reddedilir). KİLİT."""

    NAMES = {es.ERUPTION: "Volcano erupts and a shockwave blows out windows",
             es.PYROCLASTIC: "Pyroclastic cloud races down into a village street",
             es.VOLCANIC_BOMBS: "Volcanic bombs slam into a village street"}
    LABELS = {es.ERUPTION: "🌋 Patlama şok dalgası camları kırıyor",
              es.PYROCLASTIC: "🌋 Kül bulutu köyü sarıyor", es.VOLCANIC_BOMBS: "🌋 Volkan bombaları çatıları deliyor"}
    KEY = {
        es.ERUPTION: "The volcano erupts above a village, a shockwave blowing out windows along the street as an ash "
                     "column towers into the sky.",
        es.PYROCLASTIC: "A pyroclastic cloud races down the volcano’s flank and slams into the street.",   # 31 Eki (2)
        es.VOLCANIC_BOMBS: "Glowing volcanic bombs streak down from the erupting volcano and slam into the street, "
                           "punching through roofs and igniting cars.",
    }
    HT, RT, VB = ("Hillside terrace facing the erupting volcano", "Rooftop terrace facing the erupting volcano",
                  "Balcony of a village house facing the erupting volcano")
    # 13 Eki: "facing the erupting volcano" kamera cümlesine taşındı
    # 31 Eki (kamera-ortam tutarlılığı): yer cümlesi ortamdan bağımsız. Önceki HT "on a hillside terrace above the
    # village", VB "on a village house balcony across the street" (21 Eki: kısa, 175)
    CAMS = {HT: "on a hillside terrace above the houses",
            RT: "on a rooftop terrace across the street",
            VB: "on a house balcony across the street"}
    PERCH = {HT: "terrace", RT: "rooftop", VB: "balcony"}
    POOLS = {
        es.ERUPTION: ({   # 17 Eki: S1 (vitrin camı) ve U1 (tabela/tente) çıktı; S6-S8, U7-U8 yeni (Parti 1)
            "S2": "the shockwave blows out the windows of the {vehicle}, which brakes hard",
            "S3": "the shockwave rips roof tiles off a house and hurls them into the street",
            "S4": "the shockwave bends a row of street trees flat and snaps power poles in two",
            "S5": "the shockwave topples a stone wall along the street and the stones scatter across the road",
            "S6": "the shockwave hits the house across the street and its front wall bursts outward",
            "S7": "the shockwave lifts the roof off a house across the street and hurls it away",
            "S8": "the shockwave shoves a large truck sideways down the street and flips it",
        }, {
            "U2": "a glowing rock from the eruption slams into a parked car and shatters its rear window",
            "U3": "the shop shutters buckle and burst outward into the street",
            "U4": "a second blast tears the front off a house across the street and the rubble spills into the road",
            "U5": "a bell tower cracks and its top section topples across the street",
            "U6": "the shockwave collapses a row of garden walls and a tin-roofed shed",
            "U7": "the shockwave rolls down the street and the houses on both sides collapse inward",
            "U8": "the shockwave tears the upper floor off a stone house across the street",
        }, {("S2", "U2"), ("S5", "U6"), ("S6", "U4"), ("S6", "U7"), ("S6", "U8"), ("S8", "U2")},
           {"S3": {RT, VB}, "U7": {RT, VB}}),
        es.PYROCLASTIC: ({   # 13 Eki: yukarıdan görünen büyük şeyler; 13 Eki (4): 6'şar madde
            "P1": "the cloud front slams into the houses across the street and tears the balconies off their facades",
            "P2": "the cloud snaps a row of street trees and power poles and they crash across the street",
            "P3": "the cloud rips roof tiles off the rooftops and hurls them down the street",
            "P4": "the cloud front flattens a row of palm trees and hurls their fronds ahead of it",
            "P5": "the cloud front shoves a stone garden wall over and rolls on across the street",
            "P6": "the cloud front rips the corrugated roofs off a row of low sheds and sends them flying",
            # 11 Kas (A4), Bahadır: birebir; P1, P3, P5 pasif
            "P7": "the ash cloud reaches the first houses at the foot of the slope and swallows them one by one",
            "P8": "the ash cloud pours over the edge of the town and buries the parked cars along the first street in "
                  "gray ash",
        }, {
            "Q1": "a house wall across the street collapses as the cloud engulfs it",
            "Q2": "the cloud engulfs a whole block and the upper-floor windows burst outward in a shower of glass",
            "Q3": "a chimney topples and crashes through a roof as the cloud passes over",
            "Q4": "the cloud hits a hillside retaining wall and the wall gives way, boulders tumbling into the street",
            "Q5": "the cloud slams the front off a shop building and the brickwork falls into the street",   # 11 Kas (2) (0b)
            "Q6": "the cloud flips a row of parked cars and piles them against a house wall",   # 30 Eki (Aşama B)
            # 6 Kas (2), Bahadır
            "Q7": "the cloud front tears the roof off the house right below before swallowing it",
            "Q8": "the cloud front knocks down the front wall of the two-storey house across the street, then swallows it",
        }, {("P3", "Q3"), ("P1", "Q1"), ("P3", "Q6"), ("P6", "Q3"), ("P6", "Q6"), ("P1", "Q6"), ("P5", "Q1"),
            ("P5", "Q4"), ("P3", "Q7"), ("P6", "Q7"), ("P1", "Q8"), ("P5", "Q8"), ("P8", "Q6"),   # 11 Kas
            ("P7", "Q1"), ("P7", "Q7"), ("P7", "Q8")},   # 11 Kas (4)
           {"P3": {RT, VB}, "Q3": {RT, VB}, "P6": {RT, VB}, "Q6": {RT, VB}, "Q7": {RT, VB}}),
        es.VOLCANIC_BOMBS: ({
            "R1": "a glowing rock punches through the roof of the {vehicle}",
            "R2": "a glowing rock smashes onto the street, bursts apart and sets a parked car on fire",
            "R3": "a glowing rock tears through a shop awning and sets it ablaze",
            "R4": "a glowing rock slams into a shop sign, which crashes onto the sidewalk",
            "R5": "a volcanic bomb punches through a stone wall and the wall bursts apart",
            # 17 Eki: R6 çıktı (fizik 2); R7-R9 yeni (Parti 1)
            "R7": "a huge glowing rock crashes through the roof of a house across the street",
            "R8": "a glowing rock slams into a house across the street and its wall bursts apart",
            "R9": "a glowing rock crashes through the front of a corner shop down the street and its wall caves in",   # 31 Eki
        }, {
            "T1": "glowing rocks slam into the roofs, sending tiles flying as flames rise",
            "T2": "a glowing rock bounces along the road and slams into a parked car",
            "T5": "a volcanic bomb lands in the middle of the street and the road blasts apart in a crater of sparks and "
                  "rock",
            "T6": "a volcanic bomb hits a house's upper floor and a section of the wall bursts outward in flames",
            # 17 Eki: T3 (vitrin), T4 (direk) çıktı; T7-T9 yeni (Parti 1)
            "T7": "a volcanic bomb slams into a parked van and flips it onto its side in a burst of sparks",   # 30 Eki
            "T8": "a huge glowing rock hits a house and its upper floor erupts in flames",
            "T9": "a glowing rock smashes into a large parked truck and flames wrap the cab",
        }, {("R2", "T2"), ("R1", "T2"), ("R5", "T6"), ("R7", "T1"), ("R7", "T7"), ("R8", "T6"),
            ("R1", "T9"), ("R2", "T9"), ("R1", "T7"), ("R2", "T7"),   # 18 Eki: yedeği sığmayan çift kalmadı
            ("R7", "T6"), ("R7", "T8"), ("R8", "T8")},   # 11 Kas (4): ev vurulur iki kez
           {"T1": {RT, VB}, "T7": {RT, VB}}),
    }
    VALID = {
        "S2": ["The shockwave blows out the windows of the SUV, which brakes hard.",
               "The white van's windshield shatters in the blast and the driver slams on the brakes.",
               "The pickup truck's windows burst inward as it skids to a halt.",
               "The blast shatters the small car's windscreen and it screeches to a stop.",
               "Every window of the SUV explodes and the vehicle jolts to a standstill."],
        "S3": ["The shockwave rips roof tiles off a house and hurls them into the street.",
               "The blast strips the shingles from a roof and flings them across the road.",
               "Roof tiles tear loose from a house and fly into the street.",
               "The pressure wave peels the tiles off a rooftop and scatters them over the cars.",
               "The blast wrenches slates from a roof and sends them crashing onto the pavement."],
        "U2": ["A glowing rock from the eruption slams into a parked car and shatters its rear window.",
               "A red-hot boulder crashes onto a parked sedan, caving in its roof.",
               "A glowing chunk of rock smashes into a parked car's rear window.",
               "A burning stone strikes a parked hatchback and its back glass bursts.",
               "A glowing volcanic rock punches through the rear window of a parked car."],
        "U3": ["The shop shutters buckle and burst outward into the street.",
               "The metal roller shutters of the shops bend and blow out across the pavement.",
               "A shop's security gate warps and tears loose into the street.",
               "The steel shutters bulge and rip apart, flying onto the sidewalk.",
               "Shop doors and shutters crumple and explode outward."],
        # 13 Eki: yeni lav ve kül bulutu maddeleri, her biri 5 doğal GPT cümlesi (yanlış ret kontrolü)
        "P1": ["The cloud front slams into the houses across the street and tears the balconies off their facades.",
               "The pyroclastic surge slams into the houses across the street and rips the balconies off their walls.",
               "The ash cloud hits the facades opposite and tears their balconies away.",
               "The cloud front smashes into the houses and the balconies break loose and crash into the street.",
               "The billowing cloud strips the balconies from the house fronts across the road."],
        "P2": ["The cloud snaps a row of street trees and power poles and they crash across the street.",
               "The surge snaps the street trees and power poles, which crash across the road.",
               "The ash cloud breaks a row of trees and utility poles and flings them over the street.",
               "Trees and power poles along the street topple as the cloud hits them.",
               "The cloud front flattens the roadside pines and a power pole across the street."],
        "P3": ["The cloud rips roof tiles off the rooftops and hurls them down the street.",
               "The pyroclastic surge strips the shingles from a roof and carries them away.",
               "The ash cloud tears tiles from the rooftops and whirls them into the air.",
               "Roof tiles peel off a house as the cloud blasts over it.",
               "The cloud front blows the slates off a roof and flings them into the street."],
        "Q1": ["A house wall across the street collapses as the cloud engulfs it.",
               "As the cloud engulfs it, a house wall across the street caves in.",
               "The surge swallows a cottage opposite and its front wall crumbles.",
               "A house across the road gives way as the ash cloud rolls over it.",
               "The wall of a house across the street topples inside the grey mass."],
        "Q2": ["The cloud engulfs a whole block and the upper-floor windows burst outward in a shower of glass.",
               "The cloud swallows the whole block and the upper windows blow out in a spray of glass.",
               "The surge engulfs the row of houses and every top-floor window shatters outward.",
               "The ash cloud envelops the block as the windows explode into shards.",
               "As the cloud covers the block, the upstairs windowpanes burst outward."],
        "Q3": ["A chimney topples and crashes through a roof as the cloud passes over.",
               "A chimney snaps off and smashes through a roof as the cloud rolls over.",
               "The cloud knocks a chimney down and it plunges through the roof.",
               "A brick chimney topples onto a roof and punches through it.",
               "As the surge passes, a chimney stack collapses into the house below."],
        "R1": ["A glowing rock punches through the roof of the SUV.",
               "A red-hot boulder crashes through the white van's roof.",
               "A glowing volcanic bomb smashes into the pickup truck's cabin roof.",
               "A burning chunk of rock pierces the roof of the small car.",
               "A glowing stone slams down onto the SUV's roof, caving it in."],
        "R2": ["A glowing rock smashes onto the street, bursts apart and sets a parked car on fire.",
               "A red-hot boulder shatters on the road and a parked sedan catches fire.",
               "A glowing bomb explodes against the asphalt, igniting a parked car.",
               "A burning rock bursts on the street and a parked vehicle goes up in flames.",
               "A glowing chunk crashes down beside a parked car and sets it ablaze."],
        "R3": ["A glowing rock tears through a shop awning and sets it ablaze.",
               "A red-hot boulder rips through a café canopy, which bursts into flames.",
               "A glowing stone punches through an awning and it catches fire.",
               "A burning volcanic bomb slashes the shop's awning and it ignites.",
               "A glowing rock crashes through the canvas awning, leaving it burning."],
        "R4": ["A glowing rock slams into a shop sign, which crashes onto the sidewalk.",
               "A red-hot boulder hits a shop sign and it falls onto the pavement.",
               "A glowing chunk of rock strikes a billboard, which plunges to the street.",
               "A burning stone smashes a shop sign off its brackets and it drops onto the sidewalk.",
               "A glowing bomb hits a shop sign, which topples onto the curb."],
        "T1": ["Glowing rocks slam into the roofs, sending tiles flying as flames rise.",
               "Red-hot boulders crash onto the rooftops, shattering the tiles.",
               "Glowing stones punch through the roofs of the houses.",
               "Burning chunks of rock smash into the roofs and the tiles burst apart.",
               "Glowing volcanic bombs hit the rooftops one after another, setting them on fire."],
        "T2": ["A glowing rock bounces along the road and slams into a parked car.",
               "A red-hot boulder skips across the asphalt and crashes into a parked sedan.",
               "A glowing chunk of rock rolls down the street and smashes into a parked car.",
               "A burning stone ricochets off the road and hits a parked vehicle.",
               "A glowing bomb bounces once and rams into the side of a parked car."],
        # 13 Eki (4): yeni maddeler, her biri 5 doğal GPT cümlesi (yanlış ret kontrolü)
        "S4": ["The shockwave bends a row of street trees flat and snaps power poles in two.",
               "The blast flattens the trees along the street and breaks the power poles.",
               "The pressure wave knocks the roadside trees over and snaps a utility pole.",
               "Street trees bend to the ground and power poles crack in the blast.",
               "The shock wave topples a line of olive trees and splits the telephone poles."],
        "S5": ["The shockwave topples a stone wall along the street and the stones scatter across the road.",
               "The blast knocks down a stone wall and its stones tumble across the road.",
               "The shock wave flattens a garden wall along the street.",
               "A long stone wall collapses in the blast, scattering rocks over the street.",
               "The pressure wave pushes over a brick wall beside the road."],
        "U4": ["A second blast tears the front off a house across the street and the rubble spills into the road.",
               "A second blast rips the front wall off a house and rubble pours into the street.",
               "Another blast caves in the front of a house across the road.",
               "A second shockwave strips the facade from a house, its rubble spilling into the street.",
               "A further blast makes the front of a house collapse into the road."],
        "U5": ["A bell tower cracks and its top section topples across the street.",
               "The church bell tower cracks and its upper section crashes into the street.",
               "A bell tower splits and the top of it falls across the road.",
               "The village belfry gives way and its top tumbles onto the street.",
               "The steeple cracks in the blast and its tip topples over the houses."],
        "U6": ["The shockwave collapses a row of garden walls and a tin-roofed shed.",
               "The blast knocks down a row of garden walls and a tin-roofed shed.",
               "Garden walls crumble and a metal shed collapses in the shockwave.",
               "The shock wave flattens a line of low walls and a small shed.",
               "A row of stone walls and a tin shed cave in under the blast."],
        "P4": ["The cloud front flattens a row of palm trees and hurls their fronds ahead of it.",
               "The ash cloud flattens a line of palms and flings their fronds ahead.",
               "The surge snaps the palm trees along the street and hurls the fronds forward.",
               "A row of palm trees bends flat as the cloud front tears through.",
               "The cloud knocks down the palms and their fronds fly ahead of it."],
        "P5": ["The cloud front shoves a stone garden wall over and rolls on across the street.",
               "The pyroclastic surge pushes over a stone garden wall and rolls across the street.",
               "The ash cloud knocks down a garden wall and keeps rolling.",
               "A stone wall crumbles as the cloud front shoves through it.",
               "The cloud flattens a low garden wall on its way across the street."],
        "P6": ["The cloud front rips the corrugated roofs off a row of low sheds and sends them flying.",
               "The surge tears the tin roofs off a row of sheds and flings them away.",
               "The ash cloud strips the metal roofs from the low sheds and sends them spinning.",
               "Corrugated roofs peel off the sheds and fly through the air in the cloud.",
               "The cloud front rips the sheet metal roofing off the huts and hurls it down the street."],
        # 11 Kas (A4)
        "P7": ["The ash cloud reaches the first houses at the foot of the slope and swallows them one by one.",
               "The grey cloud engulfs the first houses on the slope one after another.",
               "The ash cloud swallows the lowest houses of the town as it arrives.",
               "The cloud front buries the first houses at the edge of town in ash.",
               "The surge of ash envelops the houses at the foot of the slope."],
        "P8": ["The ash cloud pours over the edge of the town and buries the parked cars along the first street in "
               "gray ash.",
               "The grey cloud swallows the parked cars on the first street.",
               "The ash cloud buries a row of parked cars at the edge of town.",
               "The cloud front engulfs the cars parked along the street.",
               "The surge of ash covers and buries the parked vehicles in the first street."],
        "Q4": ["The cloud hits a hillside retaining wall and the wall gives way, boulders tumbling into the street.",
               "The cloud slams into a retaining wall on the hillside and it collapses, boulders rolling into the "
               "street.",
               "A hillside retaining wall gives way and big rocks tumble onto the road.",
               "The surge breaks a retaining wall and boulders crash down into the street.",
               "The retaining wall crumbles as the cloud hits, sending boulders into the street."],
        "Q5": ["The cloud blasts the front off a shop building and the brickwork falls into the street.",
               "The surge rips the front off a shop and the bricks crash into the street.",
               "The ash cloud tears away a store's facade and the brickwork tumbles down.",
               "A shop building's front wall collapses into the street as the cloud hits.",
               "The cloud front strips the storefront off a building and masonry falls onto the road."],
        # 30 Eki (Aşama B): Q6 ve T7 yeni metne göre
        "Q6": ["The cloud flips a row of parked cars and piles them against a house wall.",
               "The ash cloud overturns the parked cars and shoves them against the wall of a house.",
               "The surge tips a line of parked cars onto their sides and hurls them into a house.",
               "The cloud front flips the cars along the curb and jams them against a garden wall.",
               "The grey cloud flings the parked cars over and piles them up against a house."],
        # 6 Kas (2)
        "Q7": ["The cloud front tears the roof off the house right below before swallowing it.",
               "The ash cloud rips the roof off the house below and swallows it.",
               "The surge strips the rooftop off a house and engulfs the walls behind it.",
               "The grey cloud tears the tiles and rafters off the house right below.",
               "The cloud front peels the roof away from the house just below the camera."],
        "Q8": ["The cloud front knocks down the front wall of the two-storey house across the street, then swallows it.",
               "The ash cloud knocks down the front wall of a house and engulfs it.",
               "The surge hits the two-storey house and its front wall collapses before the cloud swallows it.",
               "The front wall of the house across the street caves in as the cloud arrives.",
               "The grey cloud knocked down the wall of a house across the street and rolled on."],
        "R5": ["A volcanic bomb punches through a stone wall and the wall bursts apart.",
               "A glowing boulder smashes through a stone wall, which bursts apart.",
               "A volcanic bomb slams into a garden wall and blasts it to pieces.",
               "A red-hot rock punches a hole in a stone wall and the wall crumbles.",
               "A glowing bomb crashes into a brick wall and shatters it."],
        "T5": ["A volcanic bomb lands in the middle of the street and the road blasts apart in a crater of sparks and "
               "rock.",
               "A volcanic bomb lands in the middle of the road and blasts a crater into the asphalt.",
               "A glowing boulder slams into the street, which bursts open in a shower of sparks.",
               "A red-hot rock hits the street and gouges a smoking crater.",
               "A glowing bomb crashes onto the road and the asphalt cracks open around it."],
        "T6": ["A volcanic bomb hits a house's upper floor and a section of the wall bursts outward in flames.",
               "A volcanic bomb slams into the upper floor of a house and the wall bursts outward in flames.",
               "A glowing rock hits a house's top floor, blowing out a section of wall in fire.",
               "A red-hot boulder punches into the second storey of a home and flames burst out.",
               "A glowing bomb crashes into a house's upper storey, setting it ablaze."],
        # 17 Eki, Bahadır (Parti 1): yeni maddeler, her biri 5 doğal GPT cümlesi (yanlış ret kontrolü)
        "S6": ["The shockwave hits the house across the street and its front wall bursts outward, bricks and roof "
               "tiles flying.",
               "The blast wave slams into the house opposite and blows its front wall out into the street.",
               "The pressure wave strikes a house across the road and its facade explodes outward in bricks and tiles.",
               "The shock wave hits the house across the street, bursting its front wall apart.",
               "The blast smashes the front wall of the house opposite outward, sending bricks flying."],
        "S7": ["The shockwave lifts the roof off a house across the street and hurls it down the road in pieces.",
               "The blast wave tears the whole roof off the house opposite and flings it down the street.",
               "The pressure wave rips the roof from a house across the road and scatters it in pieces.",
               "The shock wave blows the roof off a house across the street and sends it crashing down the road.",
               "The blast peels the roof away from the house opposite and throws the pieces into the street."],
        "S8": ["The shockwave shoves a large truck sideways down the street and flips it onto its side.",
               "The blast wave pushes a big truck across the road and tips it over.",
               "The pressure wave slams into a parked truck, drives it sideways and rolls it onto its side.",
               "The shock wave hurls a heavy truck along the street until it overturns.",
               "The blast shoves the large truck down the street and flips it over."],
        "U7": ["The shockwave rolls down the village street and the houses on both sides collapse inward one after "
               "another, walls and roofs crumbling.",
               "The blast wave races down the street and the houses on both sides cave in one by one.",
               "The pressure wave sweeps along the street and the houses crumble one after another.",
               "The shock wave tears down the village street, collapsing the houses on either side.",
               "The blast rolls through the street and house after house gives way, walls and roofs falling in."],
        "U8": ["The shockwave tears the upper floor off a stone house and its walls fall into the street in a "
               "cloud of dust.",
               "The blast wave rips the top floor from a stone house and the walls crash into the street.",
               "The pressure wave strips the upper storey off a house and its walls collapse onto the road.",
               "The shock wave blows the upper floor off a stone house, its walls tumbling into the street.",
               "The blast shears the upper level off a house and the stone walls crumble into the street."],
        "R7": ["A huge glowing rock crashes through the roof of a house across the street, tiles and burning "
               "timbers flying skyward.",
               "A red-hot boulder smashes through the roof of the house opposite, sending tiles into the air.",
               "A glowing volcanic bomb punches through a house's roof across the road, timbers flying.",
               "A massive burning rock slams down through the rooftop of a house across the street.",
               "A glowing chunk of rock crashes into the roof of the house opposite and the tiles burst upward."],
        "R8": ["A glowing rock slams into the side wall of a house and the wall bursts apart in a shower of sparks "
               "and stone.",
               "A red-hot boulder hits the side of a house and its wall explodes outward.",
               "A glowing volcanic bomb smashes into a house wall, blasting it apart in sparks.",
               "A burning rock strikes the side wall of a house and the stones burst out.",
               "A glowing chunk of rock crashes into a house and its side wall shatters."],
        # 31 Eki: R9 yeni metne göre (köşe dükkânının önü, duvarı çöker)
        "R9": ["A glowing rock crashes through the front of a corner shop down the street and its wall caves in.",
               "A red-hot boulder smashes into a corner shop and its front wall collapses onto the sidewalk.",
               "A glowing volcanic bomb punches through a corner store and the brick wall gives way.",
               "A burning rock slams into the shopfront down the street and the wall crumbles inward.",
               "A glowing chunk of rock hits a small bakery on the corner and its wall caves in."],
        "T7": ["A volcanic bomb slams into a parked van and flips it onto its side in a burst of sparks.",
               "A glowing rock crashes into a parked van and tips it over in a shower of sparks.",
               "A red-hot boulder hits a parked minivan and knocks it onto its side.",
               "A volcanic bomb smashes into a van by the curb and rolls it over in sparks.",
               "A huge glowing rock rams a parked van, overturning it in a burst of sparks."],
        "T8": ["A huge glowing rock hits a house and its whole upper floor erupts in flames, burning beams "
               "collapsing into the street.",
               "A red-hot boulder smashes into a house and the upper storey bursts into flames.",
               "A glowing volcanic bomb slams into a house, setting its top floor ablaze as beams crash down.",
               "A massive burning rock hits a home and its upper floor goes up in flames.",
               "A glowing rock punches into a house and the second floor catches fire and caves in."],
        "T9": ["A glowing rock smashes into a large parked truck and flames wrap the cab and the box behind it.",
               "A red-hot boulder slams into a parked truck and it bursts into flames.",
               "A glowing volcanic bomb crashes onto a big truck, setting its cab ablaze.",
               "A burning rock hits a parked lorry and fire engulfs the whole vehicle.",
               "A glowing chunk of rock smashes the cab of a parked truck and it catches fire."],
    }
    # Sadece atmosfer (kül sütunu, gökyüzü, duman, sönen ışıklar): hiçbir maddeden geçmemeli
    ATMOSPHERE = ["The ash column towers into the sky above the volcano.",
                  "Ash drifts down over the quiet village.",
                  "The sky turns orange and grey as the eruption glows.",
                  "Smoke billows from the crater high above the rooftops.",
                  "The streetlights flicker and go dark under the ash cloud.",
                  "The ash cloud swallows the sky above the village.",
                  "A deep orange glow spreads across the clouds over the street.",
                  "Grey ash keeps falling over the houses as the volcano smokes."]
    VEHICLES = ["pickup truck", "delivery truck", "white van", "SUV"]

    def setUp(self):
        es._BEAT_MEMORY.clear()

    def beats(self):
        for e in VOLC:
            for slot in ("slice_2", "slice_3"):
                for bid, beat in es.EVENT_BEATS[e][slot].items():
                    yield e, slot, bid, beat

    def build(self, e, b2, b3, spot=None, vehicle="SUV", people=5):
        spot = spot or self.HT
        vehicle = vehicle if es.uses_vehicle(e) else None   # 13 Eki: kül bulutu araçsız
        spec = es.build_spec(e, None, spot, None, b2, b3, vehicle, people)
        away = es.SLICE_RULES[e][1]["away_from"]
        s2, s3 = short(es.beat_text(e, "slice_2", b2, vehicle)), short(es.beat_text(e, "slice_3", b3))
        s2 += " as the volcano glows" if len(s2.split()) < 10 else ""
        sl = {"slice_1_rest": es.clean_slice(f"{cap(es.NUMBER_WORDS[people])} people run from {away}."),
              "slice_2": es.clean_slice(s2), "slice_3": es.clean_slice(s3)}
        return spec, sl

    def codes(self, spec, sl):
        return {i["rule"] for i in es.final_prompt_issues(spec, sl, es.assemble_prompt(spec, sl))}

    def test_category_and_menu(self):
        import bot
        import core.creative_pipeline as cp
        from core.creative_engine import DOMAIN_ATTRIBUTES, ENV_CENTRIC_DOMAINS, MARITIME_INSPIRATION_DOMAINS
        self.assertEqual(bot.DOMAIN_LABELS["volcano_disasters"], "🌋 Volkan")
        self.assertIn('volcano_disasters: "🌋 Volkan",', open(os.path.join(ROOT, "dashboard.html"), encoding="utf-8").read())
        self.assertEqual(es.VOLCANO_EVENTS, VOLC)
        self.assertEqual({e: e for e in VOLC}, {self.NAMES[e]: self.NAMES[e] for e in VOLC})
        self.assertEqual({e: bot.EVENT_LABELS[e] for e in VOLC}, self.LABELS)
        # 18 Eki (2): şok dalgası devre dışı (sk.DISABLED_EVENTS): menüde ve otomatik seçimde yok, havuzu duruyor
        self.assertEqual(sk.skeleton_events("volcano_disasters"), [es.PYROCLASTIC, es.VOLCANIC_BOMBS])
        self.assertEqual(sk.DISABLED_EVENTS, {es.ERUPTION, es.EARTHQUAKE_OLD_STREET,   # 3 Kas (Aşama 7)
                                              es.FACADE_FIRE})   # 11 Kas (C1)
        self.assertEqual(DOMAIN_ATTRIBUTES["volcano_disasters"]["environments"], list(self.CAMS))
        self.assertIn("volcano_disasters", MARITIME_INSPIRATION_DOMAINS)
        self.assertIn("volcano_disasters", ENV_CENTRIC_DOMAINS)
        self.assertIn("volcano_disasters", sk.NO_SIGNS_DOMAINS)
        self.assertEqual(sk.PHENOMENA["Volkan"], list(VOLC))
        # 13 Eki (4): lav nehri hiçbir listede yok (menü, olay havuzu, iskelet, kilit görsel, tekrar önleme)
        lava = "Lava river pours down into a village street"
        self.assertFalse(hasattr(es, "LAVA_RIVER"))
        for where in (bot.EVENT_LABELS, DOMAIN_ATTRIBUTES["volcano_disasters"]["events"], sk.EVENT_SKELETONS,
                      sk.EVENT_COUNT, es.EVENT_KEY_VISUAL, es.EVENT_BEATS, es.TOTAL_WORDS_BY_EVENT, es.SLICE_RULES,
                      es.RECENT_BEAT_BLOCK_BY_EVENT, cp.EVENT_OUTCOMES, cp.EVENT_REQUIRED):
            self.assertNotIn(lava, where)
        self.assertEqual(len(sk.skeleton_events("volcano_disasters")), 2)   # 18 Eki (2): şok dalgası devre dışı
        for e in VOLC:
            with self.subTest(event=e):
                self.assertLessEqual(len(bot.EVENT_LABELS[e]), 40)
                self.assertEqual(cp.EVENT_REQUIRED[e], [])
                self.assertIn(e, cp.EVENT_OUTCOMES)
                self.assertEqual(sk.count_range(e, None), (3, 6))
                # 11 Kas (A7): kül bulutu 40-92 (açılış E 37 kelime)
                # 11 Kas (3): + devam cümlesi
                self.assertEqual(es.TOTAL_WORDS_BY_EVENT[e], {es.PYROCLASTIC: (40, 104), es.VOLCANIC_BOMBS: (40, 86)}
                                 .get(e, (40, 75)))
                self.assertIn(e, es.NO_RAIN_EVENTS)
                if e == es.PYROCLASTIC:   # 13 Eki: araçsız
                    self.assertFalse(es.uses_vehicle(e))
                    self.assertNotIn(e, es.EVENT_VEHICLES)
                else:
                    self.assertTrue(es.uses_vehicle(e))
                    self.assertEqual([n for n, _ in es.EVENT_VEHICLES[e]], self.VEHICLES)
                self.assertNotIn(e, es.FIRE_EVENTS)
                self.assertNotIn(e, es.NO_LIFT_SLICE)
                self.assertEqual(es.structure_views(e), [None])

    def test_key_visuals_locked_and_pass(self):
        import core.creative_pipeline as cp
        for e in VOLC:
            with self.subTest(event=e):
                self.assertEqual(es.EVENT_KEY_VISUAL[e], self.KEY[e])
                found = {i["rule"] for i in cp.story_rule_issues(e, None, self.KEY[e])}
                self.assertFalse(found & {"a_trigger_first", "e_event_and_ship_named", "required"})
                self.assertEqual(es.rain_words(self.KEY[e]), [])

    def test_pools_locked(self):
        for e, (s2, s3, pairs, spots) in self.POOLS.items():
            b = es.EVENT_BEATS[e]
            with self.subTest(event=e):
                self.assertEqual({k: v["text"] for k, v in b["slice_2"].items()}, s2)
                self.assertEqual({k: v["text"] for k, v in b["slice_3"].items()}, s3)
                self.assertEqual(b["excluded_pairs"], pairs)
                self.assertEqual(b["excluded_views"], {})
                self.assertEqual(b["excluded_spots"], spots)
                for t in list(s2.values()) + list(s3.values()):
                    self.assertEqual(es.rain_words(t), [], t)

    def test_cameras_weather_volcano_visible(self):
        # 13 Eki: kamera sabit (pan-follow yok), lav sadece iki terasta
        self.assertEqual(sk.VOLCANO_WEATHER, ["ash-grey sky lit orange by a distant eruption plume"])
        from core.trace_format import count_constraints
        for e in VOLC:
            s = sk.EVENT_SKELETONS[e]
            cams = list(self.CAMS)
            with self.subTest(event=e):
                if e in es.VOLC_ENV_EVENTS:   # 18 Eki (3): bombalar / kül bulutu ağırlıklı ışık, mevcut metin bir seçenek
                    self.assertEqual(s["weather"], list(sk.VOLCANO_WEATHER_WEIGHTS[e]))
                    self.assertIn(sk.VOLCANO_WEATHER[0], s["weather"])
                else:
                    self.assertIs(s["weather"], sk.VOLCANO_WEATHER)
                self.assertEqual(list(s["spots"]), cams)
                for spot in cams:
                    self.assertEqual(sk.CAMERA_SPOTS[spot], self.CAMS[spot])
                    suffix = sk.style_suffix(e, None, spot)
                    self.assertTrue(suffix.startswith(sk.camera_rules(volc_camera(e).format(cam=self.CAMS[spot],
                                                                                            perch=self.PERCH[spot]))))
                    self.assertTrue(suffix.endswith(" No readable signs, text or flags."))
                    self.assertLessEqual(count_constraints(suffix)[0], 8)
                    self.assertEqual(es.rain_words(suffix), [])

    def test_term_lists_volcano_only(self):
        import ast
        import inspect
        tree = ast.parse(inspect.getsource(es))
        beats = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                     and any(getattr(t, "id", None) == "EVENT_BEATS" for t in n.targets))
        seen = 0
        for k, node in zip(beats.keys, beats.values):
            if getattr(k, "id", None) in ("ERUPTION", "PYROCLASTIC", "VOLCANIC_BOMBS"):
                seen += 1
                names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
                self.assertTrue(names and all(n.startswith("_VOLC_") for n in names), names)
        self.assertEqual(seen, 3)

    def test_canonical_and_five_valid_sentences_pass(self):
        self.assertEqual(set(self.VALID), {bid for _, _, bid, _ in self.beats()})
        for e, slot, bid, beat in self.beats():
            for v in self.VEHICLES:
                self.assertEqual(es.missing_term_groups(beat["terms"], cap(es.beat_text(e, slot, bid, v))), [], bid)
            self.assertGreaterEqual(len(self.VALID[bid]), 5)
            for s in self.VALID[bid]:
                with self.subTest(beat=bid, text=s):
                    self.assertEqual(es.missing_term_groups(beat["terms"], s), [])
                    self.assertEqual(es.rain_words(s), [])

    def test_atmosphere_only_rejected(self):
        for e, slot, bid, beat in self.beats():
            for s in self.ATMOSPHERE:
                with self.subTest(beat=bid, text=s):
                    self.assertTrue(es.missing_term_groups(beat["terms"], s))

    def test_single_large_rocks_gate(self):
        self.assertEqual(es.VOLC_SINGLE_ROCK_SLICES, {es.VOLCANIC_BOMBS: ("slice_2", "slice_3")})
        spec, sl = self.build(es.VOLCANIC_BOMBS, "R4", "T5")   # 17 Eki: T4 çıktı
        self.assertNotIn("volcano_single_rock", self.codes(spec, sl))
        for slot, text in (("slice_2", "A barrage of glowing rocks slams into a shop sign, which crashes onto the "
                                       "sidewalk."),
                           ("slice_3", "A shower of rocks lands in the street and the road blasts apart."),
                           ("slice_3", "Glowing pebbles hit the middle of the street and the road blasts apart."),
                           ("slice_2", "A hail of glowing rocks slams into a shop sign, which crashes down.")):
            with self.subTest(text=text):
                self.assertIn("volcano_single_rock", self.codes(spec, {**sl, slot: es.clean_slice(text)}))
        # çoğul büyük taşlar (T1) serbest; diğer volkan olaylarında bu kapı yok
        spec, sl = self.build(es.VOLCANIC_BOMBS, "R1", "T1")
        self.assertNotIn("volcano_single_rock", self.codes(spec, sl))
        spec, sl = self.build(es.ERUPTION, "S3", "U2")   # 17 Eki: S1 çıktı
        self.assertNotIn("volcano_single_rock", self.codes(spec, {**sl, "slice_3": "A barrage of glowing rocks slams "
                                                                                     "into a parked car and shatters "
                                                                                     "its rear window."}))

    def test_no_rain_gate(self):
        spec, sl = self.build(es.PYROCLASTIC, "P2", "Q2")
        self.assertNotIn("fire_no_rain", self.codes(spec, sl))
        self.assertIn("fire_no_rain", self.codes(spec, {**sl, "slice_3": "The cloud engulfs a whole block and the "
                                                                           "windows burst in the heavy rain."}))
        # "shower" serbest; kül/taş ile "rain" fiili de serbest (yanan/düşen nesne kuralı)
        self.assertEqual(es.rain_words("Glowing rocks rain down on the roofs in a shower of sparks."), [])

    def test_vehicle_gate(self):
        spec, sl = self.build(es.ERUPTION, "S2", "U3", vehicle="white van")   # 17 Eki: U1 çıktı
        self.assertNotIn("beat_vehicle", self.codes(spec, sl))
        self.assertIn("beat_vehicle", self.codes(spec, {**sl, "slice_2": "The shockwave blows out the windows of the "
                                                                         "bus, which brakes hard."}))
        spec, sl = self.build(es.ERUPTION, "S3", "U3")
        self.assertNotIn("beat_vehicle", self.codes(spec, sl))   # S3'te araç yok (17 Eki: S1 çıktı)

    def test_people_rule(self):
        for e, away in ((es.ERUPTION, "the eruption"), (es.PYROCLASTIC, "the cloud"),
                        (es.VOLCANIC_BOMBS, "the falling rocks")):
            r = {x["rule"]: x for x in es.SLICE_RULES[e]}
            self.assertIs(r["slice_flee"]["terms"], es._FLEE)
            self.assertEqual(r["slice_count"]["away_from"], away)

    def test_all_combinations_pass_final_check(self):
        n = 0
        for e in VOLC:
            for spot in sk.view_spots(e, None):
                for b2, b3 in es.allowed_pairs(e, None, spot):
                    for v in self.VEHICLES:
                        spec, sl = self.build(e, b2, b3, spot=spot, vehicle=v, people=3 + n % 4)
                        issues = es.final_prompt_issues(spec, sl, es.assemble_prompt(spec, sl),
                                                        es.assemble_story(spec, sl))
                        if issues:
                            self.fail(f"{e}/{spot}/{b2}+{b3}/{v}: {issues}")
                        n += 1
                        if not es.uses_vehicle(e):
                            break   # 13 Eki: kül bulutu araçsız (tek tur)
        # 18 Eki: patlama 43 + 31 + 31 ve bombalar 47 + 33 + 33 (× 4 araç; yedeği sığmayan çift kalmadı); kül bulutu
        # 28 + 13 + 13 (değişmedi)
        # 11 Kas (A4): kül bulutu 45 -> 56 çift (24 + 16 + 16)
        # 11 Kas (2): bombalar R3 T7 pasif (-18 çift x 4 araç)
        # 11 Kas (4): bombalar (R7, T6) (R7, T8) (R8, T8) (-9 çift x 4 araç), kül bulutu P7 ile Q1 Q7 Q8 (-7)
        self.assertEqual(n, (105 + 111) * 4 + 56 + 12 - 96 - 72 - 36 - 7)   # 3 Kas kilit istisnası: bombalar T5 pasif (-24 çift x 4 araç)
        # önceki: 30 Eki (2): bombalar (R1, T7), (R2, T7); 31 Eki (2): (R9, T5) +12

    def test_block_depth_and_never_runs_out(self):
        from itertools import combinations
        # 13 Eki (4), Bahadır: patlama ve bombalar standart 3, kül bulutu 2 (Bahadır kararı)
        self.assertEqual({e: k for e, k in es.RECENT_BEAT_BLOCK_BY_EVENT.items() if e in VOLC}, {es.PYROCLASTIC: 2})
        self.assertEqual(es.RECENT_BEAT_BLOCK, 3)                  # diğer olaylar değişmedi
        for e in VOLC:
            b, k = es.EVENT_BEATS[e], es.RECENT_BEAT_BLOCK_BY_EVENT.get(e, es.RECENT_BEAT_BLOCK)
            if e in es.BEAT_BLOCK_FALLBACK_EVENTS:   # 6 Kas: kül bulutu Q2 pasif, aday bitince 1
                k = 1
            for spot in sk.view_spots(e, None):
                ps_ = es.allowed_pairs(e, None, spot)
                worst = min(sum(1 for v, d in ps_ if v not in x2 and d not in x3)
                            for x2 in map(set, combinations(b["slice_2"], k))
                            for x3 in map(set, combinations(b["slice_3"], k)))
                with self.subTest(event=e, spot=spot):
                    self.assertGreater(worst, 0)
        # gerçek akış: 60 üretim boyunca, nokta değişse de aday hiç tükenmez
        rng = random.Random(7)
        for e in VOLC:
            es._BEAT_MEMORY.clear()
            for i in range(60):
                spots = sk.view_spots(e, None)
                spot = spots[i % len(spots)]
                b2, b3 = es.choose_beats(e, None, spot, [], rng)
                self.assertIn((b2, b3), es.allowed_pairs(e, None, spot))
                es.remember_beats(e, es.beat_tag(b2, b3))

    def test_scene_build(self):
        import asyncio
        import core.creative_pipeline as cp

        async def gpt(system, user, **kw):
            line = dict(l.split(": ", 1) for l in user.splitlines()
                        if l.startswith(("4-9s EVENT", "9-15s EVENT", "PEOPLE RUNNING AWAY")))
            word = line["PEOPLE RUNNING AWAY"].split()[0]
            away = line["PEOPLE RUNNING AWAY"].split("run away from ")[1].rstrip(")")
            s2 = short(line["4-9s EVENT"])
            s2 += " as the volcano glows" if len(s2.split()) < 10 else ""
            return {"slice_1_rest": f"{cap(word)} people run from {away}.", "slice_2": s2 + ".",
                    "slice_3": short(line["9-15s EVENT"]) + "."}
        for e in VOLC:
            with self.subTest(event=e):
                scene = asyncio.run(cp.build_creative_scene("volcano_disasters", e, [], [], gpt))
                t = scene["trace"]
                self.assertIn(t["spot"], self.CAMS)
                # 11 Kas (A3): kül bulutu birebir kadrajı K_V volkanı "upper half" ile verir
                if scene["structure"]["spec"]["frame"].get("type") == "K_V":
                    self.assertIn("the entire volcano from its base to its summit filling the upper half", scene["prompt"])
                else:
                    self.assertIn("the volcano always in the upper third", scene["prompt"])   # 21 Eki: kısa (175)
                self.assertTrue(scene["combo_key"].startswith("volcano_disasters|none|"))
                spec, sl = scene["structure"]["spec"], scene["structure"]["slices"]
                self.assertEqual(es.final_prompt_issues(spec, sl, scene["prompt"], scene["story"]), [])


def _volc_gpt(messages=None):
    """Ağsız sahte GPT: seçilen olay maddelerini birebir dilim yapar (kod seçimi; ücretli çağrı yok)."""
    async def gpt(system, user, **kw):
        if messages is not None:
            messages.append(user)
        line = dict(l.split(": ", 1) for l in user.splitlines()
                    if l.startswith(("4-9s EVENT", "9-15s EVENT", "PEOPLE RUNNING AWAY")))
        word = line["PEOPLE RUNNING AWAY"].split()[0]
        away = line["PEOPLE RUNNING AWAY"].split("run away from ")[1].rstrip(")")
        s2 = short(line["4-9s EVENT"])
        s2 += " as the volcano glows" if len(s2.split()) < 10 else ""
        return {"slice_1_rest": f"{cap(word)} people run from {away}.", "slice_2": s2 + ".",
                "slice_3": short(line["9-15s EVENT"]) + "."}
    return gpt


class TestVolcanoClose13Oct(unittest.TestCase):
    """13 Eki 2026, Bahadır: volkan kapandı. Kamera sabit ve tekrarsız (pan-follow yok), lav nehri çıkarıldı, 3 olayın
    havuzları 5-6 madde, aynı yapı iki dilimde yok, prompt en fazla 175 kelime. Ağ yok, ücretli çağrı yok."""

    HT, RT, VB = TestVolcano.HT, TestVolcano.RT, TestVolcano.VB
    # Aynı yapı kuralı (Bahadır): iki dilim aynı yapıyı (duvar, ağaç/direk, çatı, balkon, bina) kullanmaz. Dükkân ev
    # sayılmaz; U1 tabela/tente (S1 vitriniyle önceden serbest), R4 tabela (T3 vitriniyle önceden serbest).
    STRUCT = {
        # 17 Eki (Parti 1): S6 ev ön duvarı ev sayılır; S7 çatı (S3 gibi, ev cephesiyle aynı yapı değil); S8 kamyon araç
        es.ERUPTION: {"S2": {"vehicle"}, "S3": {"roof"}, "S4": {"treepole"}, "S5": {"wall"}, "S6": {"house"},
                      "S7": {"roof"}, "S8": {"vehicle"},
                      "U2": {"vehicle"}, "U3": {"shop"}, "U4": {"house"}, "U5": {"tower"},
                      "U6": {"wall", "shed"}, "U7": {"house"}, "U8": {"house"}},
        es.PYROCLASTIC: {"P1": {"house", "balcony"}, "P2": {"treepole"}, "P3": {"roof"}, "P4": {"treepole"},
                         "P5": {"wall"}, "P6": {"roof", "shed"},
                         "Q1": {"house", "wall"}, "Q2": {"window"}, "Q3": {"roof", "chimney"}, "Q4": {"wall"},
                         "Q5": {"shop"}, "Q6": {"vehicle", "house"},   # 30 Eki: Q6 park arabaları eve yığılır
                         "Q7": {"roof"}, "Q8": {"house", "wall"},   # 6 Kas (2)
                         # 11 Kas (A4): ilk evler (karşı ev değil: Q1/Q8 ile aynı yapı değil), park arabaları
                         "P7": {"first_houses"}, "P8": {"vehicle"}},
        # 17 Eki (Parti 1): R7 çatı, R8 duvar, R9 yol; T7 çatı, T8 ev üst katı, T9 kamyon araç
        es.VOLCANIC_BOMBS: {"R1": {"vehicle"}, "R2": {"vehicle"}, "R3": {"shop"}, "R4": {"sign"}, "R5": {"wall"},
                            "R7": {"roof"}, "R8": {"wall"}, "R9": {"shop"},   # 31 Eki: R9 köşe dükkânı (önceki yol)
                            "T1": {"roof"}, "T2": {"vehicle"}, "T5": {"road"}, "T6": {"house", "wall"},
                            "T7": {"vehicle"}, "T8": {"house", "floor"}, "T9": {"vehicle"}},   # 30 Eki: T7 minibüs
    }
    # 30 Eki (Aşama B): T7 ve Q6 yeni metin; sebebi kalkmış ama duran eski dışlamalar (çatı: R7 + T7, P3/P6 + Q6).
    # 30 Eki (2): araç iki kez (R1/R2 + T7) dışlaması onaylandı, bekleyen kalmadı
    PENDING = {}
    # 31 Eki (2), Bahadır: (R9, T5) kaldırıldı (gerekçesi yol idi)
    # 11 Kas (4), Bahadır: aynı tür orta + final (elle; yapı etiketlerinde yok)
    LEGACY = {es.VOLCANIC_BOMBS: {("R7", "T7"), ("R7", "T6"), ("R7", "T8"), ("R8", "T8")},
              es.PYROCLASTIC: {("P3", "Q6"), ("P6", "Q6"), ("P7", "Q1"), ("P7", "Q7"), ("P7", "Q8")}}
    NEW = {es.ERUPTION: ("S4", "S5", "U4", "U5", "U6"), es.PYROCLASTIC: ("P4", "P5", "P6", "Q4", "Q5", "Q6"),
           es.VOLCANIC_BOMBS: ("R5", "T5", "T6")}   # 17 Eki: R6 çıktı (Parti 1 yenileri TestPoolCleanup17Oct)

    def setUp(self):
        es._BEAT_MEMORY.clear()

    def test_every_volcano_prompt_has_fixed_camera(self):
        import asyncio
        import core.creative_pipeline as cp
        for e in VOLC:
            for spot in sk.view_spots(e, None):
                camera = volc_camera(e).format(cam=TestVolcano.CAMS[spot], perch=TestVolcano.PERCH[spot])
                with self.subTest(event=e, spot=spot):
                    suffix = sk.style_suffix(e, None, spot)
                    self.assertNotIn("pans to follow", suffix)
                    self.assertNotIn("eye level", suffix)
                    # 11 Kas (3): hareket cümlesi (2b) gerçek zaman cümlesinin önünde
                    guard = (volc_guard(e).replace(sk.REAL_TIME, f"{sk.FULL_MOTION} {sk.REAL_TIME}")
                             if e in sk.FULL_MOTION_EVENTS else volc_guard(e))
                    self.assertEqual(suffix, f"{sk.camera_rules(camera)} {guard} No readable signs, text or "
                                             f"flags.")
                    with patch.object(cp, "pick_setting", lambda ev, view=None, s=spot: (s, sk.VOLCANO_WEATHER[0])), \
                            patch.object(es, "choose_volc_spot", lambda ev, h=None, rng=None, s=spot: s):
                        scene = asyncio.run(cp.build_creative_scene("volcano_disasters", e, [], [], _volc_gpt()))
                    self.assertNotIn("pans to follow", scene["prompt"])
                    env = scene["trace"].get("volc_env")   # 18 Eki (3): bombalar / kül bulutu ortam ekseni
                    if e in es.VOLC_ENV_EVENTS:
                        self.assertIn(env, sk.VOLC_ENVS)
                        camera = camera.replace("the village street", sk.volc_env_text(e, env))
                        if sk.volc_env_text(e, env).endswith("the volcano"):   # 11 Kas (A5): kül bulutu, yön tekrarı yok
                            camera = camera.replace(" toward the erupting volcano;", ";")
                        suffix = sk.style_suffix(e, None, spot, volc_env=env)
                    else:
                        self.assertIsNone(env)
                    # 21 Eki (Aşama 4): kadraj ekseni; yerli nokta + korkuluk = bugünkü cümle birebir
                    f = scene["structure"]["spec"]["frame"]
                    if f.get("pos_spot") == spot and f.get("fg") == "korkuluk":   # 21 Eki: ortak kurallar son adımda
                        self.assertIn(sk.camera_rules(camera), scene["prompt"])
                        self.assertEqual(scene["style_suffix"], suffix)
                    assert_frame_camera(self, scene)
                    self.assertNotIn("eye level", scene["prompt"])

    def test_camera_sentence_has_no_repetition(self):
        from core.trace_format import count_constraints
        for e in VOLC:
            for spot in sk.view_spots(e, None):
                cam = sk.volcano_camera(spot)
                low = cam.lower()
                with self.subTest(event=e, spot=spot):
                    self.assertEqual(low.count("upper third"), 1)
                    self.assertEqual(len(re.findall(r"\btilt", low)), 1)
                    self.assertEqual(low.count("toward the erupting volcano"), 1)
                    self.assertEqual(low.count("visible"), 1)
                    self.assertEqual(len(re.findall(r"\bdescend", low)), 1)
                    self.assertEqual(low.count("railing"), 1)
                    for gone in ("above the rooftops", "only tilts slightly", "stays in the upper third",
                                 "moves closer to the ground", "stays fixed in place"):
                        self.assertNotIn(gone, low)
                    self.assertIn("slight hand shake", cam)
                    # 21 Eki (genel kalite): birleşik satırlar virgüllü (en fazla 8 kısıt kuralı aynı)
                    self.assertLessEqual(count_constraints(sk.style_suffix(e, None, spot))[0], 8)
        # diğer kategorilerin ortak giyim/ışık satırı değişmedi; lav hız cümlesi kalmadı
        # 21 Eki (genel kalite): ortak satır birleşik ve üniformasız
        self.assertIn(sk.ENV_GUARDRAILS, sk.style_suffix(es.MUDSLIDE, None, list(sk.EVENT_SKELETONS[es.MUDSLIDE]["spots"])[0]))
        self.assertFalse(hasattr(sk, "VOLCANO_LAVA_PACE") or hasattr(sk, "VOLCANO_LAVA_GUARDRAILS"))
        self.assertFalse(hasattr(es, "lava_fast_words") or set(es.EVENT_BANNED_WORDS) & set(VOLC))   # 13 Eki: sadece çığ

    def test_other_categories_keep_pan_follow(self):
        # 15 Eki (2): ateş hortumu kendi kamera cümlesinde (yüksek ve yakın), takip aynı (16 Eki: "the tornado")
        for spot in sk.EVENT_SKELETONS[es.FIRE_TORNADO]["spots"]:
            self.assertIn("slight hand shake, the camera follows the tornado",   # 21 Eki: kısa (175)
                          sk.style_suffix(es.FIRE_TORNADO, None, spot))
        for e in (es.WILDFIRE, es.FACADE_FIRE, es.HELICOPTER, es.LANDFALL, es.MARINA_TORNADO,
                  es.AVENUE, es.MUDSLIDE, es.SLOPE, es.VILLAGE, es.TIDAL):
            s = sk.EVENT_SKELETONS[e]
            for spot in s["spots"]:
                with self.subTest(event=e, spot=spot):
                    follow = ("the camera follows the tornado" if s["object"] == "tornado"   # 21 Eki: kısa (175)
                              else f"the camera pans to follow the {s['object']}")
                    self.assertIn(f"eye level, normal lens; slight hand shake, {follow}", sk.style_suffix(e, None, spot))
        self.assertEqual(set(sk.CAMERA_MOTION_EXTRA), {es.FLOOD})

    def test_pool_sizes_and_pair_counts(self):
        # 13 Eki (4): dilim başına madde sayısı ve kamera noktası başına izinli çift sayısı (rapor)
        sizes = {e: (len(es.EVENT_BEATS[e]["slice_2"]), len(es.EVENT_BEATS[e]["slice_3"])) for e in VOLC}
        # 17 Eki (temizlik + Parti 1): patlama 7 + 7, bombalar 8 + 7; kül bulutu dokunulmadı
        self.assertEqual(sizes, {es.ERUPTION: (7, 7), es.PYROCLASTIC: (8, 8), es.VOLCANIC_BOMBS: (8, 7)})   # 11 Kas: P7, P8
        pairs = {e: [len(es.allowed_pairs(e, None, s)) for s in (self.HT, self.RT, self.VB)] for e in VOLC}
        # 11 Kas (A4): kül bulutu 4-9s P2 P4 P7 P8 (P1 P3 P5 pasif): önceki [23, 11, 11]
        # 11 Kas (4): aynı tür dışlamaları (kül bulutu P7, bombalar R7/R8)
        self.assertEqual(pairs, {es.ERUPTION: [43, 31, 31], es.PYROCLASTIC: [21, 14, 14],
                                 es.VOLCANIC_BOMBS: [25, 19, 19]})   # 11 Kas (2): R3 T7 pasif (önceki [38, 26, 26])
        # önceki bombalar [46, 34, 34]; 18 Eki: sığmayan yok; 30 Eki (2): (R1, T7), (R2, T7); 31 Eki (2): (R9, T5) açıldı
        for e in VOLC:   # araçsız kül bulutu; patlama ve bombalarda araç sadece eski maddelerde
            for slot in ("slice_2", "slice_3"):
                for bid in self.NEW[e]:
                    if bid in es.EVENT_BEATS[e][slot]:
                        self.assertNotIn("{vehicle}", es.EVENT_BEATS[e][slot][bid]["text"])
        self.assertFalse(es.uses_vehicle(es.PYROCLASTIC))

    def test_new_beats_pass_alone_and_distinct(self):
        for e, ids in self.NEW.items():
            for bid in ids:
                slot = "slice_2" if bid in es.EVENT_BEATS[e]["slice_2"] else "slice_3"
                beat = es.EVENT_BEATS[e][slot][bid]
                text = es.clean_slice(cap(es.beat_text(e, slot, bid)))
                with self.subTest(beat=bid):
                    self.assertEqual(es.missing_term_groups(beat["terms"], text), [])
                    for v in TestVolcano.VALID[bid]:
                        self.assertEqual(es.missing_term_groups(beat["terms"], v), [], v)
                    for a in TestVolcano.ATMOSPHERE:
                        self.assertTrue(es.missing_term_groups(beat["terms"], a), a)
                    # kendi dilimindeki en az bir başka maddeden kalır (havuz içi ayırt edicilik)
                    others = [o for o, ob in es.EVENT_BEATS[e][slot].items()
                              if o != bid and es.missing_term_groups(ob["terms"], text)]
                    self.assertTrue(others, bid)
                    # Z6 (marina) kelimeleri volkanda yok
                    words = {w for g in beat["terms"] for w in g}
                    self.assertFalse(words & {"wreck", "demolish", "splinter", "obliterate", "tear apart",
                                              "blow apart", "rupture", "pulverize"})

    def test_forbidden_pairs_follow_same_structure_rule(self):
        for e, tags in self.STRUCT.items():
            b = es.EVENT_BEATS[e]
            self.assertEqual(set(tags), set(b["slice_2"]) | set(b["slice_3"]))
            expected = {(v, d) for v in b["slice_2"] for d in b["slice_3"] if tags[v] & tags[d]}
            # 17 Eki: kod yedeğinin sığmadığı çiftler de hariç (yapı kuralı dışında, test_story_fallback'te ölçülür)
            expected |= {es.ERUPTION: es._VOLC_ERUPTION_GAPS,
                         es.VOLCANIC_BOMBS: es._VOLC_BOMBS_GAPS}.get(e, set())
            expected = (expected - self.PENDING.get(e, set())) | self.LEGACY.get(e, set())
            with self.subTest(event=e):
                self.assertEqual(b["excluded_pairs"], expected)
        roof_rt_vb = {self.RT, self.VB}
        # 17 Eki: U7 (sokağın iki yanındaki evler çöker) kameranın durduğu evi de kapsar
        self.assertEqual(es.EVENT_BEATS[es.ERUPTION]["excluded_spots"], {"S3": roof_rt_vb, "U7": roof_rt_vb})
        self.assertEqual(es.EVENT_BEATS[es.PYROCLASTIC]["excluded_spots"],
                         {"P3": roof_rt_vb, "Q3": roof_rt_vb, "P6": roof_rt_vb, "Q6": roof_rt_vb, "Q7": roof_rt_vb})
        self.assertEqual(es.EVENT_BEATS[es.VOLCANIC_BOMBS]["excluded_spots"], {"T1": roof_rt_vb, "T7": roof_rt_vb})

    def test_volcano_prompt_max_175_words(self):
        self.assertEqual(es.VOLC_MAX_PROMPT_WORDS, 175)
        # 18 Eki: patlama ve bombalarda en uzun stil eki 96 kelime; 75 kelimelik hikâye + 3 etiket ile en fazla 174
        for e in (es.ERUPTION, es.VOLCANIC_BOMBS):
            longest = max(len(sk.style_suffix(e, None, s).split()) for s in sk.view_spots(e, None))
            # 21 Eki (genel kalite): gerçek zaman + ön plan yüzü, ortak kısaltmalar (önceki 96). 31 Eki: nötr balkon
            # cümlesi bir kelime kısa (önceki 95)
            # 11 Kas (3): bombalar HEDEF 8 (hareket cümlesi +21, tavan 205, GPT yok; sığma frame_budget'te); patlama
            # aynen
            self.assertEqual(longest, 104 if e == es.VOLCANIC_BOMBS else 94)   # 11 Kas (4): kısa hareket cümlesi
            if e == es.ERUPTION:
                self.assertLessEqual(longest + 75 + 3, 175)
        # kapı yine durur: kül bulutu balkonda bütçeyi aşan hikâye -> 175 üstü -> kısaltma geri bildirimi. 21 Eki (genel
        # kalite): kül bulutu eki kısaldı (106 -> 95), aşım için hikâye 75 yerine 80 kelime
        # 11 Kas (A7): kül bulutu tavanı 205; aşım için hikâye 115 kelime
        self.assertEqual(es.max_prompt_words(es.PYROCLASTIC), 215)   # 11 Kas (4): 215; aşım için hikâye 125 kelime
        spec, sl = TestVolcano.build(TestVolcano(), es.PYROCLASTIC, "P2", "Q2", spot=self.VB, people=4)
        pad = 125 - len(es.plain_story(spec, sl).split())
        long = {**sl, "slice_3": es.clean_slice(sl["slice_3"].rstrip(".") + " " + " ".join(["dust"] * pad))}
        self.assertEqual(len(es.plain_story(spec, long).split()), 125)
        self.assertGreater(len(es.assemble_prompt(spec, long).split()), 215)
        issue = next(i for i in es.final_prompt_issues(spec, long, es.assemble_prompt(spec, long))
                     if i["rule"] == "volcano_prompt_words")
        self.assertIn("shorten the three fields to at most", issue["feedback"])
        self.assertNotIn("volcano_prompt_words", TestVolcano.codes(TestVolcano(), spec, sl))   # kısa hâli geçer

    def test_100_productions_each_event(self):
        # her volkan olayı için 100 üretim (GPT'siz, kod seçimi): kural ihlali yok, prompt <= 175 kelime, standart
        # tekrar önleme (patlama ve bombalar 3, kül bulutu 2) korunur, her kamera noktası ve çok sayıda çift görülür
        import asyncio
        import core.creative_pipeline as cp
        for e in VOLC:
            es._BEAT_MEMORY.clear()
            b = es.EVENT_BEATS[e]
            depth = es.RECENT_BEAT_BLOCK_BY_EVENT.get(e, es.RECENT_BEAT_BLOCK)
            tags, spots, most = [], set(), 0
            with self.subTest(event=e):
                for _ in range(100):
                    scene = asyncio.run(cp.build_creative_scene("volcano_disasters", e, [], [], _volc_gpt()))
                    t, spec = scene["trace"], scene["structure"]["spec"]
                    sl = scene["structure"]["slices"]
                    pair = (spec["beat_2"], spec["beat_3"])
                    self.assertEqual(es.final_prompt_issues(spec, sl, scene["prompt"], scene["story"]), [])
                    self.assertNotIn(pair, b["excluded_pairs"])
                    for x in pair:
                        self.assertNotIn(t["spot"], b["excluded_spots"].get(x, set()))
                    # 6 Kas: kül bulutu aday bitince derinlik 1 (BEAT_BLOCK_FALLBACK_EVENTS)
                    for prev in tags[-(1 if e in es.BEAT_BLOCK_FALLBACK_EVENTS else depth):]:
                        self.assertNotEqual(pair[0], prev[0])
                        self.assertNotEqual(pair[1], prev[1])
                    n = len(scene["prompt"].split())
                    most = max(most, n)
                    self.assertLessEqual(n, es.max_prompt_words(e))   # 11 Kas (A7): kül bulutu 205
                    self.assertNotIn("pans to follow", scene["prompt"])
                    tags.append(pair)
                    spots.add(t["spot"])
                import core.proven_axes as pa   # 31 Eki (3): sadece KANITLI noktalar (hit + paylaşılan)
                self.assertEqual(spots, set(pa.spots(e, sk.view_spots(e, None))))
                # 11 Kas (4): kül bulutu P7 dışlamalarıyla havuz küçüldü (yamaç terasında 21 çift): en az 19
                self.assertGreaterEqual(len(set(tags)), 19)
                self.assertLessEqual(most, es.max_prompt_words(e))   # 11 Kas (A7): kül bulutu 205


class TestLandslideTestFixes23Oct(unittest.TestCase):
    """23 Eki 2026, Bahadır (heyelan testi sonrası): ev eş anlamlısı chalet, yedek insan cümlesi yönü, aynı tür araç
    iki kez yok, açılış B "tips ... over" (175 bütçesi)."""
    LANDSLIDE = (es.MUDSLIDE, es.SLOPE, es.VILLAGE)
    UPHILL = ("uphill", "up the street", "up the slope", "up the hill", "up the road", "up the lane")

    def test_chalet_in_house_group(self):
        self.assertIn("chalet", es._HOUSE)
        for t in ("wall", "house", "home", "cottage", "cabin"):   # eş anlamlı sadece ekleme
            self.assertIn(t, es._HOUSE)
        m8 = es.EVENT_BEATS[es.MUDSLIDE]["slice_3"]["M8"]
        ok = ["The mud shoves a parked truck sideways, crashing it into a chalet's wooden balcony.",
              "The parked truck is pushed sideways into the front of a wooden chalet.",
              "The mud drags a parked truck sideways and slams it into the chalets along the street.",
              "A parked truck slides sideways and rams the porch of a mountain cabin.",
              "The flow shoves the parked truck sideways into one of the homes on the street."]
        for s in ok:
            with self.subTest(s=s):
                self.assertEqual(es.beat_missing(m8, s), [])
        # atmosfer cümlesi hâlâ geçmez
        self.assertTrue(es.beat_missing(m8, "Rain keeps falling over the chalets on the hillside."))
        # M8'de "wall" zorunlu değil: ev grubunda seçeneklerden biri
        self.assertFalse([g for g in m8["terms"] if g == ("wall",)])
        # _HOUSE kullanan diğer heyelan maddeleri de chalet'yi kabul eder
        for e, slot, bid in ((es.MUDSLIDE, "slice_2", "H6"), (es.MUDSLIDE, "slice_3", "M6"),
                             (es.MUDSLIDE, "slice_3", "M7"), (es.MUDSLIDE, "slice_3", "M9"),
                             (es.VILLAGE, "slice_2", "K1"), (es.VILLAGE, "slice_2", "K3"),
                             (es.VILLAGE, "slice_3", "L5"), (es.VILLAGE, "slice_3", "L6")):
            groups = es.EVENT_BEATS[e][slot][bid]["terms"]
            self.assertTrue([g for g in groups if "chalet" in g], bid)

    def test_fallback_people_run_away_from_mud(self):
        for e in self.LANDSLIDE:
            for t in es.FALLBACK_PEOPLE[e]:
                with self.subTest(t=t):
                    for w in self.UPHILL:
                        self.assertNotIn(w, t.lower())
                    self.assertTrue(es.find_terms(es._FLEE, t))
                    self.assertNotIn("for higher ground", t)   # 23 Eki (2): yukarı = çamura doğru
        self.assertIn("{N} residents run down the street away from the mud.", es.FALLBACK_PEOPLE[es.MUDSLIDE])
        self.assertIn("{N} people flee from the mud toward the lower street.", es.FALLBACK_PEOPLE[es.MUDSLIDE])
        # köy "scramble up the stone steps" kalır (Bahadır, 23 Eki (2)); "flee from the torrent to higher ground" bu
        # turda değişmedi ("run for higher ground" kalıbı değil). 11 Kas (2) (7): köy birebir insan ekseni (3 cümle; önceki
        # havuz FALLBACK_PEOPLE_RETIRED'da)
        self.assertIn("{N} villagers scramble up the stone steps.", es.FALLBACK_PEOPLE_RETIRED[es.VILLAGE])
        self.assertIn("{N} villagers run up the stone steps of the nearest house.", es.FALLBACK_PEOPLE[es.VILLAGE])
        for e in self.LANDSLIDE:
            self.assertEqual(len(set(es.FALLBACK_PEOPLE[e])), 3 if e == es.VILLAGE else 6)

    def test_clashing_vehicles(self):
        trucks = ["pickup truck", "delivery truck"]
        self.assertEqual(es.clashing_vehicles(es.MUDSLIDE, None, "H2", "M8"), trucks)
        self.assertEqual(es.clashing_vehicles(es.SLOPE, None, "R3", "S7"), trucks)
        affected = {(e, d) for e in self.LANDSLIDE for v in es.EVENT_BEATS[e]["slice_2"]
                    for d in es.EVENT_BEATS[e]["slice_3"] if es.clashing_vehicles(e, None, v, d)}
        self.assertEqual(affected, {(es.MUDSLIDE, "M8"), (es.SLOPE, "S7"),
                                    (es.MUDSLIDE, "M3")})   # 31 Eki (3): M3 minibüs (beyaz van seçilmez)
        # "car" türünde araç yok: park arabalı maddeler (H1, H4, S2, S4, L6) bir şey elemez
        self.assertEqual(es.clashing_vehicles(es.MUDSLIDE, None, "H1", "M6"), [])
        # diğer olaylarda davranış aynı (hortum P7 "a large truck")
        self.assertEqual(es.clashing_vehicles(es.AVENUE, None, "P7", "Q1"), [])
        rng = random.Random(7)
        for _ in range(100):
            v = es.choose_event_vehicle(es.MUDSLIDE, rng, exclude=trucks)
            self.assertNotIn("truck", v)
        with self.assertRaises(es.StructureError):
            es.choose_event_vehicle(es.MUDSLIDE, rng, exclude=[v for v, _ in es.event_vehicles(es.MUDSLIDE, None)])

    def test_opening_b_tips_onto_side(self):
        import core.opening_axis as ox
        b = ox.OPENINGS[es.MUDSLIDE]["B"]
        self.assertIn("tips the first parked car over", b)
        self.assertNotRegex(b, r"\bflips?\b")
        self.assertEqual(ox.beat_conflicts(es.MUDSLIDE, "B"), {"H5", "M3"})


class TestTornadoAudit23Oct(unittest.TestCase):
    """23 Eki 2026, Bahadır (hortum denetimi): karaya vurur C1, C2, E1, E2; marina Y1, Y3, Y5, Z1, Z2, Z3, Z6, Z7 yeni
    metin. Sebep ekranda (hortum), büyük hedef, ince hedef yok; marina açılış C ile kamyon türü araç seçilmez."""
    OK = {(es.LANDFALL, "C1"): ["The tornado shoves the SUV sideways and slams it into the far curb.",
                                "The vortex pushes the pickup truck broadside across the street."],
          (es.LANDFALL, "C2"): ["The tornado tips the white van onto its side in the middle of the street.",
                                "The vortex rolls the SUV over onto its side."],
          (es.LANDFALL, "E1"): ["The tornado rips the roof off a waterfront building and scatters it.",
                                "The vortex tears the roofing off a seafront block, strewing pieces across the road."],
          (es.LANDFALL, "E2"): ["The tornado tears the roof off a waterfront restaurant and flings it away.",
                                "The vortex rips the roof off a seafront diner and hurls it across the road."],
          (es.MARINA_TORNADO, "Y1"): ["The tornado shoves the SUV sideways toward the water's edge.",
                                      "The vortex drags the white van broadside across the quay."],
          (es.MARINA_TORNADO, "Y3"): ["The pickup truck slides along the quay and crashes into the marina office.",
                                      "The SUV skids across the quay and slams against the harbor office."],
          (es.MARINA_TORNADO, "Y5"): ["The SUV is lifted off the quay and flung into the water.",
                                      "The tornado hoists the white van and hurls it into the harbor."],
          (es.MARINA_TORNADO, "Z1"): ["The tornado rips the whole roof off the harbor café and flings it away.",
                                      "The vortex tears the roof off the café and hurls it across the quay."],
          (es.MARINA_TORNADO, "Z2"): ["The tornado rips the front off the marina office, scattering its furniture.",
                                      "The vortex tears the shutters off the harbor office and flings them away."],
          (es.MARINA_TORNADO, "Z3"): ["The tornado tears through the café terrace and hurls its tables into the water.",
                                      "The vortex flings heavy chairs from the terrace into the harbor."],
          (es.MARINA_TORNADO, "Z6"): ["The tornado bursts through the front of a quayside shop and hurls its goods out.",
                                      "The vortex rips open a quayside store and flings its contents across the quay."],
          (es.MARINA_TORNADO, "Z7"): ["The tornado lifts the café's dark wooden pergola and smashes it across the road.",
                                      "The vortex tears the heavy pergola off the terrace and hurls it onto the road."]}
    ATMOSPHERE = "Dark clouds swirl above the quay as the wind howls."

    def test_new_texts_gate(self):
        for (e, bid), sents in self.OK.items():
            slot = "slice_3" if bid[0] in "EZ" else "slice_2"
            beat = es.EVENT_BEATS[e][slot][bid]
            for s in sents:
                with self.subTest(beat=bid, s=s):
                    self.assertEqual(es.missing_term_groups(beat["terms"], s), [])
            with self.subTest(beat=bid, atmosphere=True):
                self.assertTrue(es.missing_term_groups(beat["terms"], self.ATMOSPHERE))
            self.assertEqual(es.pool_lint_hits(beat["text"].replace("{vehicle}", "vehicle")), [], bid)
            self.assertNotIn((e, bid), es.POOL_LINT_GRANDFATHERED)
            if bid not in ("Y3", "Y5"):   # sebep ekranda: hortum öznede (Y3/Y5 araç kayar/fırlatılır)
                self.assertIn("tornado", beat["text"], bid)

    def test_exclusions(self):
        import core.opening_axis as ox
        self.assertEqual(es.EVENT_BEATS[es.LANDFALL]["excluded_pairs"], {("C8", "E1"), ("C7", "E8"),   # 11 Kas (2)
                                                                         ("C8", "E7")})   # 11 Kas (4)
        self.assertEqual(es.EVENT_BEATS[es.LANDFALL]["excluded_spots"], {})
        self.assertEqual(ox.beat_conflicts(es.LANDFALL, "C"), {"C2"})
        self.assertEqual(ox.beat_conflicts(es.LANDFALL, "D"), {"E1", "E2", "E8"})   # 11 Kas (2): E8 bütçe (D deneme)
        self.assertEqual(ox.beat_conflicts(es.LANDFALL, "C"), ox.candidate_beat_conflicts(es.LANDFALL, "C"))
        m = es.EVENT_BEATS[es.MARINA_TORNADO]["excluded_pairs"]
        self.assertTrue({("Y3", "Z4"), ("Y3", "Z2"), ("Y5", "Z3")} <= m)   # 29 Eki (4): + Y5+Z3
        self.assertEqual(len(m), 10)   # 1 Ara (4): + Y8+Z9

    def test_marina_opening_c_vehicle(self):
        import core.opening_axis as ox
        c = ox.text(es.MARINA_TORNADO, "C")
        self.assertEqual(es.clashing_vehicles(es.MARINA_TORNADO, None, "Y1", "Z1", c), ["pickup truck", "delivery truck"])
        for letter in ("A", "B", "D"):
            self.assertEqual(es.clashing_vehicles(es.MARINA_TORNADO, None, "Y1", "Z1", ox.text(es.MARINA_TORNADO, letter)),
                             [])
        # şimdilik sadece marina: yamaç B ("cutting off a pickup truck") ve volkan bombaları D açılışı aynı
        self.assertEqual(es.clashing_vehicles(es.VOLCANIC_BOMBS, None, "R1", "T1", ox.text(es.VOLCANIC_BOMBS, "D")), [])
        self.assertEqual(es.SAME_KIND_OPENING_EVENTS, {es.MARINA_TORNADO})


if __name__ == "__main__":
    unittest.main()
