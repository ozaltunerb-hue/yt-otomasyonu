"""2 Oca 2027 (6) (Bahadır): 🧊 Dolu · Yeşil supercell (Hat 2): dolu ve hortum ilk karede, altı kişi kameraya koşuyor, tek
simge, sürekli hortum hasarı, sürekli dolu. Ağ yok: GPT, Kie, Notion, Telegram çağrılmaz."""
import os
import random
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402,F401  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hat2 as h2   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
from core.creative_pipeline import submit_issues   # noqa: E402

MOD = "dolu_supercell"
ACILIS = ("Giant hailstones are already smashing into a dark red pickup truck and the parked cars right in front of the "
          "camera, big in frame, under a deep green supercell sky, while a huge dark rotating funnel already reaches from the "
          "green cloud to the ground just behind the buildings, tearing roofs apart. Six people already sprint toward the "
          "camera, nobody standing still. Golf-ball hail piles up white in the pickup's bed.")
BG = "; behind, the funnel flings cars and uprooted trees through the air."
ORTA = {"M1": "The pickup's rear window shatters, then windshields burst one by one" + BG,
        "M2": "Hail smashes a bus stop's glass roof, scattering shards across the sidewalk" + BG,
        "M3": "The nearest car's sunroof caves in and its side windows burst" + BG}
FINAL = {"F1": "Then the funnel reaches the buildings at the street's end, hurling their roofs skyward.",
         "F2": "Then the funnel crosses the street's far end, flinging a parked car into the air."}
YASAK = "No explosions, fire or mushroom clouds; the funnel never reaches the camera."
SABIT = "the camera never pans, turns or follows; one continuous shot, no zoom, no cuts."
KAMERA = {"K1": "Filmed from the open rear door of a car parked right behind the pickup, at chest height, steady; " + SABIT,
          "K2": "Filmed from under the awning of a shop doorway on the sidewalk, at chest height, steady, looking along the "
                "street; " + SABIT}
STIL = ("Ordinary civilians in everyday clothes. Hail keeps shattering glass the whole time. Real time, never slow motion, "
        "people run at full speed. Raw natural light, never glossy or CGI. No readable signs, text or flags. The tornado is a "
        "clearly visible rotating funnel, never a smoke cloud.")
YAKIN = ", close and large right behind the street, clearly recognizable and untouched."
SETTING = {
    "G1": "Setting: a downtown Dallas street, Reunion Tower, a tall concrete tower topped by a lattice ball" + YAKIN,
    "G2": "Setting: a downtown Chicago street, Willis Tower, a very tall black stepped skyscraper with two antennas" + YAKIN,
    "G3": "Setting: a Washington DC street, Washington Monument, a tall white stone obelisk" + YAKIN,
    "G4": "Setting: a Rio de Janeiro street, Christ the Redeemer standing on the mountain peak high above the city, large and "
          "clearly recognizable, untouched.",
    "G5": "Setting: a downtown Calgary street, Calgary Tower, a tall tower with a red observation deck" + YAKIN}
SIMGE = {"G1": "Reunion Tower", "G2": "Willis Tower", "G3": "Washington Monument", "G4": "Christ the Redeemer",
         "G5": "Calgary Tower"}
ONAY = ("dolu zaten kamyonete ve arabalara çarpıyor, hortum ilk karede binaların arkasında yerde; altı kişi kameraya koşuyor, "
        "kasada buz; hortum ortada araba ve ağaç savuruyor, dolu sürekli")


class _Temiz(unittest.TestCase):
    def setUp(self):
        def reset():
            h2._MEMORY[MOD].clear()
            h2._LAST_ONAY.clear()
            ks._LAST_ONAY_CAM.pop(f"hat2:{MOD}", None)
        reset()
        self.addCleanup(reset)

    def sahne(self, g="G1", k="K1", seed=1):
        sc = h2.build_scene(MOD, [], random.Random(seed), geo=g, camera=k)
        return sc, {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}


class TestMetin(_Temiz):
    def test_all_60_verbatim_and_fit(self):
        rows = list(h2.combos())
        self.assertEqual(len(rows), 60)
        for g, k, a, b, p in rows:
            self.assertEqual(p, " ".join([ACILIS, ORTA[a], FINAL[b], YASAK, KAMERA[k], STIL, SETTING[g]]), (g, k, a, b))
            self.assertLessEqual(len(p.split()), 230, (g, k, a, b))
            self.assertLessEqual(len(p), 1400, (g, k, a, b))

    def test_single_landmark(self):
        """Simge adı her promptta tek kez ve yalnız Setting cümlesinde; başka coğrafyanın simgesi hiç yok."""
        for g, k, a, b, p in h2.combos():
            for gg, ad in SIMGE.items():
                self.assertEqual(p.count(ad), 1 if gg == g else 0, (g, k, a, b, ad))
            self.assertIn(SIMGE[g], p[p.index("Setting: "):])

    def test_old_sentences_gone(self):
        for *_, p in h2.combos():
            for x in ("In the very first frame", "windshield of the car", "past the camera", "gas station", "building lobby",
                      "toward a shop", "power poles", "beyond the street", "Hailstones the size of golf balls"):
                self.assertNotIn(x, p)


class TestKapilar(_Temiz):
    def test_every_combo_passes_every_gate(self):
        event = h2.MODES[MOD]["event"]
        for g, k, a, b, p in h2.combos():
            key = (g, k, a, b)
            st, tl, first = h2.story(MOD, a, b, g), h2.tail(MOD, k, g), ak.opening_of(p)
            tb = {"mod": MOD, "surum": h2.SURUM, "camera": k, "mid": a, "final": b, "geo": g,
                  "iskelet": h2.skeleton_key(k, a, b)}
            self.assertEqual(submit_issues({"hat2": tb}, {"prompt": p, "story": st, "style_suffix": tl}), [], key)
            self.assertEqual(pg.event_fidelity_issues(event, st), [], key)
            self.assertEqual(ds.issues(p, f"hat2:{MOD}"), [], key)
            self.assertEqual(ak.opening_issues(first) + ak.contact_issues(first), [], key)
            self.assertEqual(ak.opening_warnings(p), [], key)
            self.assertEqual(ak.opening_kind(p), "durum", key)
            self.assertIsNone(h2.BUILDUP_RX.search(first), key)
            self.assertIsNone(h1.YASAK_FIIL_RX.search(p), key)   # "flings" listede değil, istisna gerekmedi
            self.assertIsNone(h1.BOOM_RX.search(re.sub(r"No explosions[^;]*;", "", p)), key)

    def test_gate_catches_missing_parts_and_second_landmark(self):
        for g, k, a, b, p in h2.combos():
            self.assertEqual(h2.metin_issues(p, g), [])
            self.assertTrue(h2.metin_issues(p.replace("never reaches the camera.", f"never reaches {SIMGE[g]}."), g))
            for part in (BG[2:-1], "Hail keeps shattering glass the whole time.", "Six people already sprint toward the camera"):
                self.assertTrue(h2.metin_issues(p.replace(part, "x"), g), part)


class TestOnayVeSecim(_Temiz):
    def test_onay_lines(self):
        for g in SIMGE:
            for k in KAMERA:
                sc, info = self.sahne(g, k)
                lines = sc["structure"]["hat2"]["lines"]
                self.assertEqual(submit_issues(sc["structure"], info), [])
                self.assertIn(f"Açılış (0-4s): {ONAY}", lines.split("\n"))
                self.assertNotIn("sığınak", lines)
                self.assertNotIn("ön camı", lines)

    def test_menu_choice_kept(self):
        seen = set()
        for seed in range(12):
            tb = self.sahne("G2", "K2", seed)[0]["structure"]["hat2"]
            self.assertEqual((tb["geo"], tb["camera"]), ("G2", "K2"))
            seen.add((tb["mid"], tb["final"]))
        self.assertGreater(len(seen), 1)

    def test_hit_copy_untouched(self):
        """⭐ Hit kopyası (dolu) 19 Ara hit'iyle birebir aynı kalır."""
        self.assertEqual(h1.build_scene("dolu", [], geo="D1", camera="K1")["prompt"], h1.HIT_DOLU)
        for x in ("flings cars", "whole time", "already sprint"):
            self.assertFalse([p for _, p in h1.combos("dolu") if x in p])


if __name__ == "__main__":
    unittest.main()
