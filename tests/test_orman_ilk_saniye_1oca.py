"""1 Oca 2027 (11) (Bahadır): 🔥 orman yangını Hit kopyası (O11-O15): ilk saniye açılışı, göz hizası kamerada coğrafya, tek
simge. Metinler burada koddan bağımsız, elle yazılı."""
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

M = "orman"
ACILIS = ("A towering wall of flames already sweeps down the forested slope into the neighborhood, roofs and trees burning "
          "right in front of the camera, big in frame. Six people already sprint desperately toward the camera.")
ESKI = ("A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, igniting "
        "roofs and trees. Six people run desperately, scattering in various directions to escape the rapidly encroaching "
        "inferno.")
ORTA = ("The white van accelerates, executing a sharp U-turn and leaves the scene, just as the flames close in behind.")
FINAL = {"F_HIT": ("The advancing fire consumes an entire line of trees, their tops exploding into fiery embers, rising into "
                   "the swirling sky."),
         "F_CATI": ("The flames reach the house {yer} and its roof caves in, a fountain of sparks bursting up toward the "
                    "camera.")}
YER = {"O11": "a Los Angeles neighborhood among dry brush", "O12": "a pine-covered Athens neighborhood",
       "O13": "Lisbon's Monsanto forest", "O14": "a North Vancouver neighborhood among tall firs",
       "O15": "an Australian bush town of tin-roofed houses among gum trees"}
SIMGE = {"O11": "Griffith Observatory", "O12": "Acropolis", "O13": "25 de Abril Bridge",
         "O14": "downtown Vancouver skyline", "O15": None}
# Simgenin her yazılışı (kısa ad dahil): promptta toplam bir kez
SIMGE_KOK = {"O11": ("Griffith", "Observatory"), "O12": ("Acropolis",), "O13": ("25 de Abril", "Bridge"),
             "O14": ("downtown", "skyline")}
YUKSEK = "Handheld footage shot by a person standing {}, high vantage, normal lens; slight hand shake, the camera never " \
         "pans, turns or follows; no zoom, no cuts."
GOZ = "Filmed from {} in {{}}. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts."
KAMERA = {
    "K1": YUKSEK.format("on a balcony of a hillside house in {} overlooking the street and the burning slope"),
    "K2": YUKSEK.format("on a balcony of a house on the opposite corner of the street in {}, at the same height, looking "
                        "diagonally at the street and the burning slope"),
    "K4": YUKSEK.format("on a third-floor balcony in {} directly across the street from the action, looking slightly down at "
                        "the street and the burning slope"),
    "K5": YUKSEK.format("on the flat rooftop of the corner building in {} right beside the action, looking diagonally along "
                        "the street at the burning slope"),
    "G3": GOZ.format("inside a glass bus shelter on the sidewalk, at chest height, looking along the street"),
    "G5": GOZ.format("a building's front doorway under its awning, at chest height, looking out at the street"),
}
STIL = ("Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw "
        "natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people "
        "run at full speed. No readable signs, text or flags. No person or face close to the camera.")
SIMGE_SATIRI = (" The {} stands close and large right behind the action, filling a large part of the background, clearly "
                "recognizable, standing and untouched.")


def beklenen(g, k, f):
    final = FINAL[f].format(yer="right across the street" if k.startswith("G") else "right below the balcony")
    return (f"0-4s: {ACILIS} 4-9s: {ORTA} 9-15s: {final} {KAMERA[k].format(YER[g])} {STIL}"
            + (SIMGE_SATIRI.format(SIMGE[g]) if SIMGE[g] else ""))


HEPSI = [(g, k, f) for g in YER for k in KAMERA for f in FINAL]


class TestMetin(unittest.TestCase):
    def setUp(self):
        for d in (h1._LAST_ONAY_BEAT, ks._LAST_ONAY_CAM):
            self.addCleanup(d.pop, M if d is h1._LAST_ONAY_BEAT else f"hat1:{M}", None)
        h1._MEMORY[M].clear()
        self.addCleanup(h1._MEMORY[M].clear)

    def test_all_sixty_verbatim(self):
        self.assertEqual(len(HEPSI), 60)
        self.assertEqual({(g, k, f) for (g, f, _, k), _ in h1.combos(M)}, set(HEPSI))
        for g, k, f in HEPSI:
            self.assertEqual(h1.prompt(M, g, f, None, k), beklenen(g, k, f), (g, k, f))

    def test_landmark_exactly_once_and_only_in_last_sentence(self):
        for g, k, f in HEPSI:
            p = h1.prompt(M, g, f, None, k)
            if SIMGE[g] is None:
                self.assertNotIn("stands close and large", p)
                continue
            son = SIMGE_SATIRI.format(SIMGE[g])
            self.assertTrue(p.endswith(son), (g, k, f))
            for kok in SIMGE_KOK[g]:
                self.assertEqual(p.count(kok), 1, (g, k, f, kok))
                self.assertNotIn(kok, p[:-len(son)], (g, k, f))

    def test_eye_cameras_name_the_place_without_landmark(self):
        for g in YER:
            for k in KAMERA:
                for f in FINAL:
                    self.assertEqual(h1.prompt(M, g, f, None, k).count(YER[g]), 1, (g, k, f))
            for k in ("G3", "G5"):
                cam = h1.camera_text(M, k, g)
                self.assertIn(f"street in {YER[g]}.", cam)
                for kok in SIMGE_KOK.get(g, ()):
                    self.assertNotIn(kok, cam)

    def test_gates_and_limits(self):
        for g, k, f in HEPSI:
            st, tl = h1.story(M, g, f, None, k), h1.tail(M, g, f, None, k)
            p = f"{st} {tl}"
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
            self.assertTrue(h1.fits(M, g, f, None, k))
            self.assertEqual((ak.opening_kind(p), ak.opening_warnings(p)), ("durum", []))
            self.assertEqual(ak.opening_issues(ak.opening_of(p)) + ds.issues(p, "hat1:orman") + h1.lint(M, p)
                             + event_fidelity_issues(h1.MODES[M]["event"], st), [])
            tb = {"mod": M, "surum": h1.surum_of(M), "geo": g, "beat": f, "vehicle": None, "camera": k}
            self.assertEqual(h1.issues({h1.CONFIG_KEY: tb}, {"story": st, "style_suffix": tl, "prompt": p}), [])
            # eski açılış ya da coğrafyasız göz hizası cümlesi artık gönderilmez
            for a, b in ((ACILIS, ESKI), (f" in {YER[g]}", "")):
                kotu = {"story": st.replace(a, b), "style_suffix": tl.replace(a, b), "prompt": p.replace(a, b)}
                self.assertTrue(h1.issues({h1.CONFIG_KEY: tb}, kotu), (g, k, f))

    def test_passive_geos_keep_old_opening(self):
        for g in h1.pasif_geos(M):
            self.assertIn(ESKI, h1.prompt(M, g, "F_HIT", None, "K1"))
            for k in ("G3", "G5"):
                self.assertIn(ks.EYE_CAMERAS[k], h1.prompt(M, g, "F_HIT", None, k))   # coğrafya eklenmez

    def test_eye_place_only_in_this_mode(self):
        self.assertEqual([(m, g) for m in h1.MODES for g, d in h1.MODES[m]["geos"].items() if d.get("eye_geo")],
                         [(M, g) for g in YER])
        self.assertEqual(len(ks.EYE_TEXT_GEO), 10)

    def test_onay(self):
        tr = "alev zaten mahallede, kameranın önünde; altı kişi kameraya koşuyor"
        for g, k, _ in HEPSI:
            sc = h1.build_scene(M, [], rng=random.Random(1), geo=g, camera=k)
            tb = sc["structure"]["hat1"]
            self.assertEqual((tb["geo"], tb["camera"]), (g, k))
            self.assertIn(f"Açılış: {tr}", tb["lines"])
            for text in (tb["lines"], bot.hat1_confirm_text(M, None, g), sc["structure"]["story_source"]):
                self.assertNotIn("birebir", text)
                self.assertNotIn("yamaçtan inip", text)
            self.assertIn(tr, bot.hat1_confirm_text(M, None, g))


if __name__ == "__main__":
    unittest.main()
