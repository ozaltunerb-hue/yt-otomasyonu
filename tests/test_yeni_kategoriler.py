#!/usr/bin/env python3
"""8 Ara 2026, Bahadır: 🆕 Yeni menüsü, 6 yeni kod hikâyeli kategori (core/yeni_kategoriler.py).
Metinler talimattan birebir; prompt sırası; tüm kombinasyonlarda ≤230 kelime / ≤1400 karakter; yasaklı araç fiilleri,
"a crowd", Asya setting'i, lav modunda "rain" kökü yok; dashcam/güvenlik kamerası cümlelerinde "hand shake" yok;
iskelet K|M|F son 5, K art arda aynı değil, coğrafya son 2 (yalnız rastgele), ışık son 1, iptaller sayılmaz (sahte
geçmiş); Onay satırları; pipeline (GPT yok) ve Telegram akışı. Ağ yok, Kie/GPT çağrısı yok."""
import asyncio
import json
import logging
import os
import random
import re
import sys
import unittest
from unittest.mock import AsyncMock, patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for p in (ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("KIE_API_KEY", "test")
os.environ.setdefault("OPENAI_API_KEY", "test")
os.environ.setdefault("NOTION_SOCIAL_TOKEN", "test")
os.environ.setdefault("NOTION_DB_YOUTUBE_OTOMASYON", "test")

import core.yeni_kategoriler as yk   # noqa: E402

ORTAK_EK = ("the camera stays fixed, never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or "
            "face close to the camera. All people are ordinary civilians in everyday clothes, natural light, never CGI. "
            "Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or "
            "flags.")
# Talimat metinleri birebir (8 Ara 2026)
SPEC = {
    "kum_firtinasi": {
        "opening": "From the first frame a towering wall of orange dust, many times taller than the buildings, sweeps across the city toward the camera; ten people on the street below run for the doorways as cars switch on their headlights.",
        "M1": "The dust wall swallows the far end of the street and the buildings vanish one by one.",
        "M2": "Palm trees bend hard and a shop awning tears loose and tumbles down the street.",
        "F1": "The dust wall reaches the camera and the whole street turns dark orange, headlights glowing through it.",
        "F2": "The tall gas station sign snaps at its pole and crashes down onto the forecourt.",
        "K1": "Handheld footage filmed on the rooftop terrace of a building at the end of a wide boulevard, high vantage facing the incoming dust wall; slight hand shake,",
        "K2": "Handheld footage filmed from an upper-floor balcony on the corner of a crossroads, high vantage facing the incoming dust wall; slight hand shake,",
        "K3": "Handheld footage filmed from under the canopy of a gas station, the fuel pumps in the foreground, facing the incoming dust wall across the road; slight hand shake,",
        "G1": "Setting: a desert city of stucco houses, palm-lined boulevard, pickup trucks, in the American Southwest.",
        "G2": "Setting: a small West Texas town with a water tower, low brick shops and pickup trucks.",
        "G3": "Setting: the outskirts of a desert city with a distant casino-hotel skyline, wide roads and pickup trucks.",
        "G4": "Setting: a northern Mexican town of colorful stucco houses, a church bell tower and pickup trucks.",
        "L1": "Hot afternoon light.", "L2": "Low evening sun.",
    },
    "nehir_kopru": {
        "opening": "From the first frame a swollen brown river full of tree trunks races under a road bridge in a town, already over its banks; eight people run off the bridge toward the camera.",
        "M1": "A huge floating tree trunk smashes into the bridge railing and tears a whole section of it into the river.",
        "M2": "The river spills into the riverside street and the parked cars start to float away with the current.",
        "F1": "The middle span of the bridge breaks and drops into the river.",
        "F2": "The foundation of a riverside house gives way and the house sinks into the current.",
        "K1": "Handheld footage filmed from the upper floor of a riverside building, high vantage looking at the bridge and the river; slight hand shake,",
        "K2": "Handheld footage filmed from a hillside terrace above the river town, high vantage looking down at the bridge; slight hand shake,",
        "K3": "Dashcam footage from a car stopped on the road just before the bridge, the windshield, wipers and dashboard edge in the foreground, the bridge and the river ahead;",
        "G1": "Setting: a small Midwestern American town with a steel truss bridge, red brick main street and pickup trucks.",
        "G2": "Setting: a Vermont village with a red covered wooden bridge, white clapboard houses and a church steeple.",
        "G3": "Setting: a German valley town of half-timbered houses and an old stone arch bridge.",
        "G4": "Setting: a northern Italian mountain town of stone houses with a stone bridge and a bell tower.",
        "L1": "Heavy rain under grey low clouds.", "L2": "Overcast light after the storm.",
    },
    "dolu": {
        "opening": "From the first frame golf-ball-sized hailstones pound a busy street, bouncing high off the asphalt; six people run under the shop awnings holding bags over their heads.",
        "M1": "The hail cracks the windshields of the parked cars one after another.",
        "M2": "A cafe's canvas awning rips under the weight of the hail and collapses.",
        "F1": "The glass roof of a bus shelter shatters under the hail as the people inside run out.",
        "F2": "Hailstones the size of baseballs smash through the windows of a parked car.",
        "K1": "Handheld footage filmed on a high balcony above the street, high vantage; slight hand shake,",
        "K2": "Handheld footage filmed from inside a shop behind its large front window, the glass and window frame in the foreground, hail bouncing off the glass, the street outside; slight hand shake,",
        "G1": "Setting: a Texas town of low brick shops, wide street, pickup trucks and an American flag on a pole.",
        "G2": "Setting: a Colorado city street with mountains behind, brick buildings and pickup trucks.",
        "G3": "Setting: a northern Italian town square of arcaded buildings and small cars.",
        "G4": "Setting: a Spanish town street of white houses with iron balconies and small cars.",
        "L1": "Dark green storm light.", "L2": "Grey storm light.",
    },
    "falez": {
        "opening": "From the first frame a huge slab of the canyon wall above a lake cracks loose and starts to lean out over the water; twelve tourist boats packed with people float right below it.",
        "M1": "The slab plunges into the lake and a wall of water surges out toward the boats.",
        "M2": "Falling rocks smash the bow of the nearest tour boat and it starts to take on water.",
        "F1": "The wave lifts the nearest boats and throws them against each other.",
        "F2": "The wave sweeps over the small beach below and drags umbrellas and kayaks into the water.",
        "K1": "Handheld footage filmed from a viewpoint on the opposite cliff top, high vantage looking at the canyon wall and the boats; slight hand shake,",
        "K2": "Handheld footage filmed from the upper deck of a large tour boat anchored further out, high vantage looking at the cliff; slight hand shake,",
        "G1": "Setting: a red-rock canyon lake in Arizona with houseboats and speedboats.",
        "G2": "Setting: a Californian sea cliff above a beach full of sunbathers, surfboards and lifeguard towers.",
        "G3": "Setting: golden limestone sea cliffs in southern Portugal above a beach full of sunbathers and small boats.",
        "L1": "Bright midday sun.", "L2": "Warm afternoon light.",
    },
    "yagmur_bombasi": {
        "opening": "From the first frame a massive dark column of rain crashes down from a single storm cloud onto the lake beside the town, the water exploding outward in a white ring.",
        "M1": "The burst of wind races across the lakeside park, flattening the trees; eight people run into the hotel lobby.",
        "M2": "The burst of wind lifts the boats at the dock and throws them onto the pier.",
        "F1": "The rain wall hits the waterfront street and rips the roof off a lakeside cafe.",
        "F2": "A large tree snaps and falls across the waterfront street.",
        "K1": "Handheld footage filmed from the balcony of a lakeside hotel, high vantage looking at the lake and the waterfront; slight hand shake,",
        "K2": "Handheld footage filmed from a hillside terrace above the lake town, high vantage; slight hand shake,",
        "K3": "Security camera footage from a camera mounted high on the corner of a lakeside hotel, wide angle, slightly grainy, the lake and the waterfront below;",
        "G1": "Setting: an Arizona desert lake town with palm trees and boat docks.",
        "G2": "Setting: a Midwestern American lake town with wooden docks, a white lighthouse and pickup trucks.",
        "G3": "Setting: an Italian lake town of pastel villas, stone promenade and small boats.",
        "L1": "Dark storm light.", "L2": "Late afternoon storm light.",
    },
    "lav_patlamasi": {
        "opening": "From the first frame the volcano right behind the town erupts in tall fountains of glowing lava from its crater, and glowing rocks fall onto the street and punch through the roofs; eight people sprint down the street toward the camera.",
        "M1": "A glowing rock smashes through the roof of a house across the street and flames burst from its windows.",
        "M2": "A glowing rock slams into the street right behind the fleeing people and shatters into burning fragments.",
        "F1": "A glowing boulder smashes into a parked pickup truck and it bursts into flames.",
        "F2": "A large glowing rock crashes through the church roof and its bell tower starts to burn.",
        "K1": "Handheld footage filmed on a rooftop terrace across the street, high vantage facing the erupting volcano, the whole volcano visible above the rooftops; slight hand shake,",
        "K2": "Handheld footage filmed from the upper floor of a corner building at a crossroads, high vantage facing the erupting volcano above the rooftops; slight hand shake,",
        "MOD_EK": "The lava flows only down the volcano's slope far above the town and never reaches the houses. The glowing rocks are real volcanic rocks, never missiles, never fireballs, no explosions.",
        "G1": "Setting: a Hawaiian town of wooden plantation houses with tin roofs, palm trees and pickup trucks.",
        "G2": "Setting: a Mexican town of colorful stucco houses with a tiled church dome and pickup trucks.",
        "G3": "Setting: a Sicilian town of grey stone houses with a baroque church and small cars.",
        "G4": "Setting: a southern Chilean lake town of wooden houses with shingle roofs and pickup trucks.",
        "L1": "Dusk, the lava glowing against a darkening sky.", "L2": "Hazy late afternoon light under the ash plume.",
    },
}
# HAT 2 istisnası (bilinçli): yalnız bu üç yeni açı "yüksek" değil
LOW_ANGLES = {("kum_firtinasi", "K3"), ("nehir_kopru", "K3"), ("dolu", "K2")}
NEW_ANGLES = {"kum_firtinasi": ("K3",), "nehir_kopru": ("K3",), "dolu": ("K2",), "falez": ("K2",),
              "yagmur_bombasi": ("K3",), "lav_patlamasi": ()}
ASIA = ("asia", "japan", "china", "chinese", "korea", "india", "indian", "thai", "vietnam", "indonesia", "bali",
        "philippin", "malaysia", "singapore", "taiwan", "nepal", "tokyo", "kyoto", "osaka", "beijing", "shanghai",
        "hong kong", "seoul", "bangkok", "manila", "jakarta", "mumbai", "delhi", "kathmandu", "hanoi")
NUMBER_WORDS = ("two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")


def _rec(mod, sk, geo="G1", light="L1", status="✅ Tamamlandı", date="2026-12-08T10:00:00.000+00:00"):
    axes = {"mod": mod, "surum": "v1", "iskelet": sk, "cografya": geo, "isik": light}
    return {"eksenler": json.dumps({"event": yk.MODES[mod]["event"], "axes": axes}), "status": status, "date": date}


class _Quiet(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)
        for v in yk._MEMORY.values():
            v.clear()

    def tearDown(self):
        logging.disable(logging.NOTSET)
        for v in yk._MEMORY.values():
            v.clear()


class TestTexts(unittest.TestCase):
    def test_verbatim(self):
        self.assertEqual(set(yk.MODES), set(SPEC))
        self.assertEqual(yk.ORTAK_EK, ORTAK_EK)
        for mod, want in SPEC.items():
            m = yk.MODES[mod]
            self.assertEqual(m["opening"], want["opening"], mod)
            for group in ("mids", "finals", "cameras", "lights"):
                for k, v in m[group].items():
                    self.assertEqual(v, want[k], (mod, k))
            for k, v in m["geos"].items():
                self.assertEqual(v["text"], want[k], (mod, k))
            have = set(m["mids"]) | set(m["finals"]) | set(m["cameras"]) | set(m["lights"]) | set(m["geos"])
            self.assertEqual(have, set(want) - {"opening", "MOD_EK"}, mod)
            self.assertEqual(m.get("mod_ek"), want.get("MOD_EK"), mod)
            self.assertEqual(m["new_angles"], NEW_ANGLES[mod], mod)
        self.assertEqual(len(yk.MODES["falez"]["geos"]), 3)   # Brezilya tipi kanyon gölü bilerek yok
        self.assertNotIn("brazil", json.dumps(yk.MODES["falez"]).lower())

    def test_prompt_order(self):
        for mod, want in SPEC.items():
            for (k, a, b, li, g), p in yk.combos(mod):
                parts = [f"0-4s: {want['opening']}", f"4-9s: {want[a]}", f"9-15s: {want[b]}", want[li], want[k],
                         ORTAK_EK] + ([want["MOD_EK"]] if "MOD_EK" in want else []) + [want[g]]
                self.assertEqual(p, " ".join(parts), (mod, k, a, b, li, g))

    def test_all_combinations_limits(self):
        longest = {}
        for mod in yk.MODES:
            n = 0
            for key, p in yk.combos(mod):
                n += 1
                self.assertLessEqual(len(p.split()), yk.MAX_WORDS, (mod, key))
                self.assertLessEqual(len(p), yk.MAX_CHARS, (mod, key))
                longest[mod] = max(longest.get(mod, (0, 0)), (len(p.split()), len(p)))
            m = yk.MODES[mod]
            self.assertEqual(n, len(m["cameras"]) * 4 * len(m["lights"]) * len(m["geos"]))
        self.assertEqual(longest["lav_patlamasi"], (215, 1275))
        for mod, (w, c) in longest.items():
            if mod != "lav_patlamasi":
                self.assertLessEqual((w, c), (180, 1050), mod)

    def test_vehicle_verbs_zero(self):
        self.assertEqual(yk.VEHICLE_VERBS, ("shoved", "pushed", "slides", "skids", "spins", "flips", "tips over",
                                            "rolls", "tossed", "crashes into", "swerves into"))
        for mod in yk.MODES:
            for key, text in yk.sentences(mod):
                for v in yk.VEHICLE_VERBS:
                    self.assertIsNone(re.search(rf"\b{v}\b", text, re.IGNORECASE), (mod, key, v))

    def test_no_crowd_and_counts_in_words(self):
        for mod in yk.MODES:
            for key, text in yk.sentences(mod):
                self.assertNotIn("a crowd", text.lower(), (mod, key))
                self.assertIsNone(re.search(r"\d+\s+(?:people|tourist|boats)", text), (mod, key))
        counts = {"kum_firtinasi": "ten people", "nehir_kopru": "eight people", "dolu": "six people",
                  "falez": "twelve tourist boats packed with people", "lav_patlamasi": "eight people"}
        for mod, phrase in counts.items():
            self.assertIn(phrase, yk.MODES[mod]["opening"], mod)
        # Yağmur bombası açılışında kişi yok (talimat); kişi sayısı M1'de sayı kelimesiyle
        self.assertNotIn("people", yk.MODES["yagmur_bombasi"]["opening"])
        self.assertIn("eight people", yk.MODES["yagmur_bombasi"]["mids"]["M1"])
        for mod in yk.MODES:
            op = yk.MODES[mod]["opening"].lower()
            if "people" in op:
                self.assertTrue(any(re.search(rf"\b{w}\b", op) for w in NUMBER_WORDS), mod)

    def test_no_asia_in_settings(self):
        for mod, m in yk.MODES.items():
            for g, v in m["geos"].items():
                low = (v["text"] + " " + v["name"]).lower()
                for bad in ASIA:
                    self.assertNotIn(bad, low, (mod, g, bad))

    def test_lav_no_rain_root(self):
        for key, text in yk.sentences("lav_patlamasi"):
            self.assertIsNone(re.search(r"\brain(?:s|ed|y|ing)?\b", text, re.IGNORECASE), key)
        for (k, a, b, li, g), p in yk.combos("lav_patlamasi"):
            self.assertNotIn("rain", re.findall(r"[a-z]+", p.lower()))
        self.assertIn("rain", yk.term_hits("Rain falls on the town.", "lav_patlamasi"))
        self.assertNotIn("rain", yk.term_hits("Heavy rain under grey low clouds.", "nehir_kopru"))

    def test_camera_endings_and_hand_shake(self):
        for mod, m in yk.MODES.items():
            for k, text in m["cameras"].items():
                if text.startswith(("Dashcam", "Security camera")):
                    self.assertNotIn("hand shake", text, (mod, k))
                    self.assertTrue(text.endswith(";"), (mod, k))
                else:
                    self.assertTrue(text.startswith("Handheld footage"), (mod, k))
                    self.assertTrue(text.endswith("; slight hand shake,"), (mod, k))
        self.assertTrue(yk.MODES["nehir_kopru"]["cameras"]["K3"].startswith("Dashcam"))
        self.assertTrue(yk.MODES["yagmur_bombasi"]["cameras"]["K3"].startswith("Security camera"))

    def test_high_camera_exception_only_three(self):
        for mod, m in yk.MODES.items():
            for k, text in m["cameras"].items():
                high = "high vantage" in text or "mounted high" in text
                self.assertEqual(not high, (mod, k) in LOW_ANGLES, (mod, k))
                self.assertIn("the camera stays fixed, never pans, turns or follows",
                              yk.tail(mod, k, "L1", "G1"))

    def test_word_gate_clean(self):
        for mod in yk.MODES:
            for key, p in yk.combos(mod):
                self.assertEqual(yk.term_hits(p, mod), [], (mod, key))
        # izinli ifade dışındaki yasak kök yakalanır
        self.assertIn("lift", yk.term_hits("The tornado lifts a car.", "dolu"))
        self.assertIn("flips", yk.term_hits("A car flips over.", "dolu"))
        self.assertIn("a crowd", yk.term_hits("A crowd runs.", "dolu"))

    def test_event_fidelity(self):
        import core.prompt_generator as pg
        events = [m["event"] for m in yk.MODES.values()]
        self.assertEqual(len(set(events)), 6)
        for mod, m in yk.MODES.items():
            if m.get("forbid_rain"):
                self.assertNotIn("rain", m["event"].lower())
            for a in m["mids"]:
                for b in m["finals"]:
                    self.assertEqual(pg.event_fidelity_issues(m["event"], yk.story(mod, a, b)), [], (mod, a, b))

    def test_caption_registered(self):
        import core.caption as cap
        for mod, m in yk.MODES.items():
            self.assertIn(m["event"], cap.SHARE_CATEGORY, mod)
            self.assertIn(m["event"], cap.VARS, mod)
            broad, special = cap.event_tags(m["event"])
            self.assertTrue(broad and special)
            for t in broad + special:
                self.assertFalse(cap.is_banned_tag(t), t)
        self.assertNotIn("#lavabombs", cap.event_tags(cap.LAV)[1])   # volkan bombaları etiketi lavda yok


class TestSelection(_Quiet):
    def _run(self, mod, n, seed, cancel_every=0):
        r = random.Random(seed)
        records, picks = [], []
        for i in range(n):
            tb = yk.build_scene(mod, records, rng=r, history_source="notion")["structure"]["yeni_kategori"]
            status = "❌ İptal" if cancel_every and i % cancel_every == cancel_every - 1 else "✅ Tamamlandı"
            records.append(_rec(mod, tb["iskelet"], tb["geo"], tb["light"], status=status,
                                date=f"2026-12-08T10:{i:02d}:00.000+00:00"))
            picks.append((tb, status))
        return picks

    def test_rotation_with_fake_history(self):
        for mod, m in yk.MODES.items():
            for seed in (1, 2, 3):
                picks = [tb for tb, _ in self._run(mod, 30, seed)]
                ncam = len(m["cameras"])
                for i, tb in enumerate(picks):
                    self.assertEqual(tb["iskelet"], f"{tb['camera']}|{tb['mid']}|{tb['final']}")
                    self.assertNotIn(tb["iskelet"], [p["iskelet"] for p in picks[max(0, i - 5):i]], (mod, seed, i))
                    self.assertNotIn(tb["camera"], [p["camera"] for p in picks[max(0, i - (ncam - 1)):i]],
                                     (mod, seed, i))
                    self.assertNotIn(tb["geo"], [p["geo"] for p in picks[max(0, i - 2):i]], (mod, seed, i))
                    if i:
                        self.assertNotEqual(tb["light"], picks[i - 1]["light"], (mod, seed, i))
                        self.assertNotEqual(tb["camera"], picks[i - 1]["camera"], (mod, seed, i))
                self.assertEqual({p["camera"] for p in picks}, set(m["cameras"]))

    def test_cancelled_not_counted(self):
        for mod in yk.MODES:
            # son tamamlanan K1; ardından iptal edilen K2 sayılmaz: K1 gelmez (art arda aynı K yok)
            recs = [_rec(mod, "K1|M1|F1", geo="G1", light="L1"),
                    _rec(mod, "K2|M2|F2", geo="G2", light="L2", status="❌ İptal")]
            for seed in range(12):
                tb = yk.build_scene(mod, recs, rng=random.Random(seed))["structure"]["yeni_kategori"]
                self.assertNotEqual(tb["camera"], "K1", mod)
                self.assertEqual(tb["light"], "L2", mod)   # ışık son 1 = L1 (iptal L2 sayılmaz)
                self.assertNotEqual(tb["geo"], "G1", mod)
            if len(yk.MODES[mod]["cameras"]) == 2:
                tb = yk.build_scene(mod, recs, rng=random.Random(0))["structure"]["yeni_kategori"]
                self.assertEqual(tb["camera"], "K2", mod)   # iptal K2 sayılsaydı K1 gelirdi
        # sahte geçmişte iptaller arada olsa da kurallar tamamlanan/bekleyen kayıtlar üzerinde tutar
        for mod in yk.MODES:
            picks = self._run(mod, 24, 5, cancel_every=3)
            live = [tb for tb, st in picks if st != "❌ İptal"]
            seq = []
            for tb, st in picks:
                prev_live = [p for p in seq]
                if prev_live:
                    self.assertNotEqual(tb["camera"], prev_live[-1]["camera"], mod)
                    self.assertNotIn(tb["iskelet"], [p["iskelet"] for p in prev_live[-5:]], mod)
                if st != "❌ İptal":
                    seq.append(tb)
            self.assertTrue(live)

    def test_menu_geo_bypasses_block(self):
        for mod, m in yk.MODES.items():
            recs = [_rec(mod, "K1|M1|F1", geo="G1"), _rec(mod, "K2|M1|F2", geo="G2")]
            tb = yk.build_scene(mod, recs, rng=random.Random(1), geo="G1")["structure"]["yeni_kategori"]
            self.assertEqual(tb["geo"], "G1")
            self.assertTrue(tb["geo_menu"])
            self.assertIn("(menüden)", tb["lines"])
            tb = yk.build_scene(mod, recs, rng=random.Random(1))["structure"]["yeni_kategori"]
            self.assertNotIn(tb["geo"], ("G1", "G2"))
            self.assertIn("(🎲 rastgele)", tb["lines"])
        with self.assertRaises(Exception):
            yk.build_scene("falez", [], geo="G4")   # falez'de G4 yok

    def test_memory_fallback(self):
        for mod in yk.MODES:
            r = random.Random(2)
            a = yk.build_scene(mod, None, rng=r)["structure"]["yeni_kategori"]
            b = yk.build_scene(mod, None, rng=r)["structure"]["yeni_kategori"]
            self.assertNotEqual(a["camera"], b["camera"])
            self.assertNotEqual(a["light"], b["light"])
            self.assertIn("Önceki üretim iskeleti: bilinmiyor", b["lines"])

    def test_confirm_lines(self):
        recs = [_rec("kum_firtinasi", "K1|M2|F1", date="2026-12-08T09:30:00.000+00:00"),
                _rec("kum_firtinasi", "K2|M1|F2", status="❌ İptal")]
        tb = yk.build_scene("kum_firtinasi", recs, rng=random.Random(4))["structure"]["yeni_kategori"]
        text = tb["lines"]
        for part in ("Mod: 🏜 Kum fırtınası · kod hikâye (🆕 Yeni)", "Sürüm: v1", f"Kamera: {tb['camera']} ",
                     f"Orta (4-9s): {tb['mid']} «", f"Final (9-15s): {tb['final']} «", f"Coğrafya: {tb['geo']} ",
                     f"Işık: {tb['light']} «", f"İskelet: {tb['iskelet']}",
                     "Önceki üretim iskeleti: K1|M2|F1 (2026-12-08 09:30)", f"Bu üretim iskeleti: {tb['iskelet']}",
                     f"Kelime: {len(tb['prompt'].split())} (en fazla 230) · karakter: {len(tb['prompt'])} (en fazla "
                     "1400)"):
            self.assertIn(part, text)
        self.assertEqual("(yeni açı)" in text, tb["camera"] == "K3")
        tb = yk.build_scene("dolu", [_rec("dolu", "K1|M1|F1")], rng=random.Random(1))["structure"]["yeni_kategori"]
        self.assertEqual(tb["camera"], "K2")
        self.assertIn("Kamera: K2 dükkânın büyük vitrin camının arkası (yeni açı), sabit", tb["lines"])
        tb = yk.build_scene("lav_patlamasi", [], rng=random.Random(1))["structure"]["yeni_kategori"]
        self.assertNotIn("yeni açı", tb["lines"])
        self.assertIn("Önceki üretim iskeleti: yok", tb["lines"])

    def test_issues_and_axes(self):
        sc = yk.build_scene("lav_patlamasi", [], rng=random.Random(7))
        st = sc["structure"]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(yk.issues(st, info), [])
        self.assertTrue(yk.issues(st, {**info, "prompt": sc["prompt"] + " Ash rain."}))
        bad = {**st, "yeni_kategori": {**st["yeni_kategori"], "final": "F9"}}
        self.assertTrue(yk.issues(bad, info))
        axes = json.loads(sc["axes_json"])
        self.assertEqual(axes["event"], yk.MODES["lav_patlamasi"]["event"])
        self.assertEqual(axes["axes"]["mod"], "lav_patlamasi")
        self.assertEqual(axes["axes"]["surum"], "v1")
        self.assertEqual(axes["axes"]["iskelet"], st["yeni_kategori"]["iskelet"])
        self.assertTrue(sc["combo_key"].startswith("yeni_disasters|"))
        self.assertEqual(sc["notion_event"], "Lav patlaması")


class TestPipeline(_Quiet):
    def test_generate_creative_prompts_no_gpt(self):
        import core.creative_pipeline as cp
        import core.prompt_generator as pg
        for mod, m in yk.MODES.items():
            for geo in (None, list(m["geos"])[-1]):
                cfg = {"domain": yk.DOMAIN, "event": m["event"], "yeni_kategori": mod, "used_combos": [],
                       "recent_topics": [], **({"yeni_kategori_geo": geo} if geo else {})}
                with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT çağrıldı"))), \
                        patch.object(cp, "record_story_source", lambda entry: None):
                    d = asyncio.run(pg.generate_creative_prompts(cfg))
                sc = d["scenes"][0]
                st = d["structure"]
                self.assertTrue(sc["prompt"].startswith(f"0-4s: {m['opening']} 4-9s: "))
                self.assertIn(yk.ORTAK_EK, sc["style_suffix"])
                self.assertEqual(st["yeni_kategori"]["mod"], mod)
                if geo:
                    self.assertEqual(st["yeni_kategori"]["geo"], geo)
                self.assertEqual(d["selection"]["notion_event"], m["notion_event"])
                self.assertEqual(d["selection"]["event"], m["event"])
                self.assertIsNotNone(d["caption"])
                info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
                self.assertEqual(cp.submit_issues(st, info), [])
                self.assertEqual(pg.event_fidelity_issues(m["event"], sc["story"]), [])
                story = asyncio.run(cp.rewrite_structured(st, "test", AsyncMock(side_effect=AssertionError("GPT"))))
                self.assertEqual(story, sc["story"])

    def test_invalid_mode(self):
        import core.prompt_generator as pg
        with self.assertRaises(ValueError):
            asyncio.run(pg.generate_creative_prompts({"yeni_kategori": "yok", "used_combos": [],
                                                      "recent_topics": []}))


class TestBot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import bot
        cls.bot = bot

    def _click(self, data, ctx=None):
        from test_tur29_infra import _context, _update
        ctx = ctx or _context()
        upd = _update(data=data)
        asyncio.run(self.bot.on_callback(upd, ctx))
        return upd

    def test_menu_flow(self):
        b = self.bot
        kb = b.domain_keyboard(b.default_cfg())
        row = next(r for r in kb.inline_keyboard if r[0].text == "🆕 Yeni")
        self.assertEqual((len(row), row[0].callback_data), (1, "uret:yk"))
        self.assertNotIn(yk.DOMAIN, b.DOMAIN_KEYS)
        upd = self._click("uret:yk")
        call = upd.callback_query.edit_message_text.await_args
        labels = [x.text for r in call.kwargs["reply_markup"].inline_keyboard for x in r]
        self.assertEqual(labels, ["🏜 Kum fırtınası", "🌉 Nehir taşkını ve köprü", "🧊 Dev dolu fırtınası",
                                  "🪨 Falez çöküşü", "🌧 Yağmur bombası", "🌋 Lav patlaması", "🔙 Geri"])
        for mod, m in yk.MODES.items():
            upd = self._click(f"uret:ykm:{m['code']}")
            call = upd.callback_query.edit_message_text.await_args
            rows = call.kwargs["reply_markup"].inline_keyboard
            cbs = [x.callback_data for r in rows for x in r]
            self.assertEqual(cbs, [f"uret:ykg:{m['code']}:{g}" for g in m["geos"]]
                             + [f"uret:ykg:{m['code']}:r", "uret:yk"])
            self.assertIn("🎲 Rastgele", [x.text for r in rows for x in r])
            upd = self._click(f"uret:ykg:{m['code']}:G2")
            call = upd.callback_query.edit_message_text.await_args
            text = call.args[0]
            for part in ("Kategori: 🆕 Yeni", f"Olay: {m['button']}", f"Coğrafya: G2 {m['geos']['G2']['button']}",
                         m["confirm_desc"], "✋ Onay"):
                self.assertIn(part, text)
            cbs = [x.callback_data for r in call.kwargs["reply_markup"].inline_keyboard for x in r]
            self.assertEqual(cbs, [f"uret:ykok:{m['code']}:G2", "uret:x"])
            for new in m["new_angles"]:
                self.assertIn("yeni açı", text)

    def test_produce_kwargs(self):
        b = self.bot
        for data, geo in (("uret:ykok:lv:r", None), ("uret:ykok:lv:G3", "G3")):
            runner = AsyncMock(return_value={"success": False, "reason": "cancelled"})
            with patch.object(b.pipeline, "run_pipeline", runner), patch.object(b, "_production_lock",
                                                                                asyncio.Lock()):
                upd = self._click(data)
            kw = runner.await_args.kwargs
            self.assertEqual((kw["domain"], kw["event"], kw["yeni_kategori"]),
                             (yk.DOMAIN, yk.MODES["lav_patlamasi"]["event"], "lav_patlamasi"))
            self.assertEqual(kw.get("yeni_kategori_geo"), geo)
            for other in ("ates_tahliye", "baraj", "kovalamaca", "hit_env", "approach_env"):
                self.assertNotIn(other, kw)
            started = upd.callback_query.edit_message_text.await_args_list[0].args[0]
            self.assertIn("🚀 Üretim başladı: 🆕 Yeni / 🌋 Lav patlaması", started)

    def test_invalid(self):
        for data in ("uret:yk:1", "uret:ykm:zz", "uret:ykm", "uret:ykg:kf:G9", "uret:ykg:fz:G4", "uret:ykok:kf",
                     "uret:ykok:xx:r"):
            upd = self._click(data)
            self.assertIn("Geçersiz seçim", upd.callback_query.edit_message_text.await_args.args[0], data)

    def test_labels(self):
        b = self.bot
        self.assertEqual(b.CODE_DOMAIN_LABELS[yk.DOMAIN], "🆕 Yeni")
        for m in yk.MODES.values():
            self.assertEqual(b.CODE_EVENT_LABELS[m["event"]], m["button"])


if __name__ == "__main__":
    unittest.main()
