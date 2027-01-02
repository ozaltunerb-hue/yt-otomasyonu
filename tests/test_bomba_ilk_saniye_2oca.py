"""2 Oca 2027 (3) (Bahadır): 🌋 volkan bombası Hit kopyası (B1-B3): taşlar yanardağdan yağıyor, kameraya koşu. Metinler burada
koddan bağımsız, elle yazılı."""
import hashlib
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bot
import core.acilis_kapisi as ak
import core.dolu_sahne as ds
import core.hat1 as h1
import core.kamera_simge as ks
from core.prompt_generator import event_fidelity_issues

M, F = "bomba", "F_KAPUT"
ACILIS = ("Dark volcanic rocks glowing at their cracks, with no light trails behind them, are already raining down from the "
          "erupting volcano onto a village street in {}, punching through roofs and igniting cars; the nearest rocks slam into "
          "the street right {}, big in frame. Seven people already sprint toward the camera.")
ESKI = ("Dark volcanic rocks glowing at their cracks rain down, with no light trails behind them, and slam into a village "
        "street in {}, punching through roofs and igniting cars; the nearest rocks slam into the street right {}. Seven people "
        "sprint away, dodging around the burning vehicles as the village transforms into a fiery maze.")
ESKI_RUNS_SHA = "19c324ea175a7652f9a81a5b22c46cb9fc6c5307b8c7b3b1a0551234240d75df"   # a597bba, 40 tohum
ESKI_PARCA = ("rain down,", "and slam into a village street", "sprint away", "dodging around the burning vehicles",
              "fiery maze")
YER = {"B1": "a town of plantation houses below Kīlauea on Hawaii's Big Island",
       "B2": "a Washington State town of wooden houses below the erupting Mount St. Helens",
       "B3": "Naples, with Mount Vesuvius erupting above the city"}
ORTA = "A glowing rock collides with a shop sign, sending it crashing down, narrowly missing a fleeing pedestrian."
FINAL = ("Another glowing boulder bounds along the street and crushes the hood of a parked pickup truck right {}, its "
         "windshield shattering.")
YUKSEK = ("Handheld footage shot by a person standing {}, facing the erupting volcano, high vantage, normal lens; slight hand "
          "shake, the camera never pans, turns or follows, the erupting volcano always visible above the rooftops; no zoom, no "
          "cuts.")
GOZ = ("Filmed from {}. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. The erupting "
       "volcano stays visible above the rooftops.")
KAMERA = {   # kamera cümlesi, hikâyedeki konum
    "K1": (YUKSEK.format("on a rooftop terrace across the street"), "below the terrace"),
    "K2": (YUKSEK.format("on the rooftop terrace of the building on the opposite corner"), "below the terrace"),
    "K4": (YUKSEK.format("on a third-floor balcony directly across the street from the action"), "below the camera"),
    "K5": (YUKSEK.format("on the flat rooftop of the corner building right beside the action"), "below the camera"),
    "G2": (GOZ.format("inside a shop, through its front window, at chest height, looking across the sidewalk to the street"),
           "in front of the camera"),
    "G5": (GOZ.format("a building's front doorway under its awning, at chest height, looking out at the street"),
           "in front of the camera"),
}
STIL = ("Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw "
        "natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people "
        "run at full speed. No readable signs, text or flags. No explosions, no fireballs, no mushroom clouds; impacts throw up "
        "dust, sparks and debris. No person or face close to the camera.")
HEPSI = [(g, k) for g in YER for k in KAMERA]
TR = "taşlar patlayan yanardağdan yağıyor, terasın altına düşüyor, yedi kişi kameraya koşuyor"


def beklenen(g, k):
    kam, yer = KAMERA[k]
    return f"0-4s: {ACILIS.format(YER[g], yer)} 4-9s: {ORTA} 9-15s: {FINAL.format(yer)} {kam} {STIL}"


class TestBombaIlkSaniye(unittest.TestCase):
    def setUp(self):
        for d, k in ((h1._LAST_ONAY_BEAT, M), (ks._LAST_ONAY_CAM, f"hat1:{M}")):
            self.addCleanup(d.pop, k, None)
        h1._MEMORY[M].clear()
        self.addCleanup(h1._MEMORY[M].clear)

    def test_all_eighteen_verbatim(self):
        self.assertEqual(len(HEPSI), 18)
        self.assertEqual({(g, k) for (g, f, _, k), _ in h1.combos(M) if f == F}, set(HEPSI))
        self.assertEqual(len(list(h1.combos(M))), 18)
        for g, k in HEPSI:
            p = h1.prompt(M, g, F, None, k)
            self.assertEqual(p, beklenen(g, k), (g, k))
            for x in ESKI_PARCA:
                self.assertNotIn(x, p, (g, k))

    def test_gates_limits_and_old_opening_blocked(self):
        for g, k in HEPSI:
            st, tl = h1.story(M, g, F, None, k), h1.tail(M, g, F, None, k)
            p = f"{st} {tl}"
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
            self.assertEqual((ak.opening_kind(p), ak.opening_warnings(p)), ("durum", []))
            self.assertEqual(ak.opening_issues(ak.opening_of(p)) + ds.issues(p, "hat1:bomba") + h1.lint(M, p)
                             + h1.bomba_yasak(p) + event_fidelity_issues(h1.MODES[M]["event"], st), [])
            tb = {"mod": M, "surum": h1.surum_of(M), "geo": g, "beat": F, "vehicle": None, "camera": k}
            self.assertEqual(h1.issues({h1.CONFIG_KEY: tb}, {"story": st, "style_suffix": tl, "prompt": p}), [])
            a, b = "Seven people already sprint toward the camera.", "Seven people sprint away."
            kotu = {"story": st.replace(a, b), "style_suffix": tl, "prompt": p.replace(a, b)}
            self.assertTrue(h1.issues({h1.CONFIG_KEY: tb}, kotu), (g, k))

    def test_only_opening_changed_in_seeded_runs(self):
        """Eski açılış geri konunca 40 tohumlu üretim (coğrafya ve kamera seçimi dahil) 2 Oca öncesiyle bayt bayt aynı."""
        rows = []
        for s in range(40):
            sc = h1.build_scene(M, None, rng=random.Random(s))
            tb = sc["structure"]["hat1"]
            yer = KAMERA[tb["camera"]][1]
            rows.append(sc["prompt"].replace(ACILIS.format(YER[tb["geo"]], yer), ESKI.format(YER[tb["geo"]], yer)))
        self.assertEqual(hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest(), ESKI_RUNS_SHA)

    def test_passive_geo_keeps_old_opening(self):
        self.assertEqual(list(h1.pasif_geos(M)), ["B4"])
        self.assertIn("as the village transforms into a fiery maze.", h1.prompt(M, "B4", F, None, "K1"))

    def test_onay(self):
        for g, k in HEPSI:
            sc = h1.build_scene(M, [], rng=random.Random(1), geo=g, camera=k)
            tb = sc["structure"]["hat1"]
            self.assertEqual((tb["geo"], tb["camera"], sc["prompt"]), (g, k, beklenen(g, k)))
            self.assertIn(f"Açılış: {TR}", tb["lines"])
            self.assertIn(TR, bot.hat1_confirm_text(M, None, g))
            for text in (tb["lines"], bot.hat1_confirm_text(M, None, g), sc["structure"]["story_source"]):
                self.assertNotIn("birebir", text)
                self.assertNotIn("yedi kişi kaçıyor", text)


if __name__ == "__main__":
    unittest.main()
