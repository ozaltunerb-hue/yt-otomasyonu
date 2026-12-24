"""24 Ara 2026 (Bahadır): ☄️ meteor Hat 1, yalnız Sydney (M2). Bayt kontrolü: yeni açılış, boş su, trafik ve promenad
kalabalığı cümleleri prompt'ta birebir; diğer meteor coğrafyaları değişmedi; sığmayan kamera menüde ve 🎲'da yok."""
import hashlib
import random
import unittest

import bot
import core.acilis_kapisi as ak
import core.hat1 as h1

ILK = ("In the very first frame a huge blazing meteor is already streaking low over the harbour, trailing fire and "
       "smoke; twelve people on the promenade already run.")
CARPMA = "It strikes the sea; a towering water column erupts."
TRAFIK = "A giant wave slams ashore onto the coastal road packed with cars and taxis."
FINAL = ("The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks; the "
         "people and traffic flee away from the water, toward the camera.")
BOS_SU = "The harbour water stays open and empty."
# Sydney dışındaki bütün meteor birleşimleri (pasif Rio ve beat dahil), değişiklik öncesi 72dedd1 özeti
DIGER_SHA = (48, "2b3a69e1dc5a21d8fed244e91222c4db7e316416f40d6903c5b619bad506e5d8")
KAMERALAR = ["K1", "K2", "K5", "G7"]
# K1 (hit kamerası) tam metni
TAM_K1 = (
    f"0-4s: {ILK} {CARPMA} 4-9s: {TRAFIK} 9-15s: {FINAL} "
    "Handheld footage from the high terrace of a seafront villa, looking out over the promenade and the open sea; the "
    "impact point is visible offshore from the first second; slight hand shake, the camera stays fixed on the bay, never "
    "tilting down or descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: Sydney "
    "Harbour, the Sydney Opera House close and large right behind, overcast grey sky. All people are ordinary civilians in "
    "everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, "
    "people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays "
    f"white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage. {BOS_SU} The Sydney Opera "
    "House stays clearly recognizable and untouched.")


def sydney():
    return {k[3]: p for k, p in h1.combos("meteor") if k[0] == "M2"}


class TestSydney(unittest.TestCase):
    def test_full_text_k1(self):
        self.assertEqual(h1.prompt("meteor", "M2", "M_DALGA", None, "K1"), TAM_K1)

    def test_sentences_verbatim_in_every_camera(self):
        ps = sydney()
        self.assertEqual(list(ps), KAMERALAR)
        for cam, p in ps.items():
            self.assertTrue(p.startswith(f"0-4s: {ILK} {CARPMA} 4-9s: {TRAFIK} 9-15s: {FINAL} "), cam)
            for s in (ILK, CARPMA, TRAFIK, FINAL, BOS_SU):
                self.assertEqual(p.count(s), 1, (cam, s))
            self.assertLessEqual(len(p.split()), 230, cam)
            self.assertLessEqual(len(p), 1400, cam)
            self.assertEqual(ak.opening_warnings(p), [], cam)

    def test_no_old_water_or_people_lines(self):
        for cam, p in sydney().items():
            for s in ("floating in it", "carrying the parked cars", "Six people", "Four people", "strikes the sea just"):
                self.assertNotIn(s, p, cam)
            self.assertIn("people run at full speed", p)
            self.assertIn("never in slow motion", p)
            self.assertIn("The Sydney Opera House stays clearly recognizable and untouched.", p)

    def test_no_bus_anywhere(self):
        """24 Ara (2): ortada istenen otobüs, ilk karedeki bir arabayı otobüse dönüştürdü. Sığmayan kameralar dahil."""
        ps = {k[3]: p for k, p in h1.combos("meteor", active_only=False) if k[0] == "M2"}
        for cam in h1.cameras("meteor"):
            ps.setdefault(cam, h1.prompt("meteor", "M2", "M_DALGA", None, cam))
        self.assertGreaterEqual(len(ps), 6)
        for cam, p in ps.items():
            self.assertNotRegex(p.lower(), r"\b(mini|school)?bus(es)?\b", cam)
            self.assertIn(TRAFIK, p, cam)
        self.assertNotIn("otobüs", h1.MODES["meteor"]["geos"]["M2"]["check_ozel"])

    def test_beat_passes_word_gates(self):
        for s in (ILK, CARPMA, TRAFIK, FINAL):
            self.assertEqual(h1.lint("meteor", s), [])
            self.assertIsNone(h1.BOOM_RX.search(s))

    def test_menu_hides_unfit_cameras(self):
        self.assertEqual(h1.menu_cameras("meteor", "M2"), KAMERALAR)
        cbs = [b.callback_data for r in bot.hat1_camera_keyboard("meteor", "M2").inline_keyboard for b in r]
        self.assertEqual([c for c in cbs if c.startswith("uret:h1k:h1m:M2:")],
                         [f"uret:h1k:h1m:M2:{k}" for k in KAMERALAR + ["r"]])
        for k in ("K4", "G6"):
            self.assertEqual(bot.parse_hat1_cam("meteor", k, "M2"), (False, None))
            self.assertFalse(h1.fits("meteor", "M2", "M_DALGA", None, k))
            with self.assertRaises(h1.es.StructureError):
                h1.build_scene("meteor", [], rng=random.Random(1), geo="M2", camera=k)

    def test_random_never_picks_unfit(self):
        got = set()
        for i in range(80):
            sc = h1.build_scene("meteor", [], rng=random.Random(i), geo="M2")
            tb = sc["structure"]["hat1"]
            got.add(tb["camera"])
            self.assertEqual(h1.issues(sc["structure"], sc), [])
            self.assertIn(ILK, sc["prompt"])
            self.assertIn(TRAFIK, tb["lines"])
        self.assertEqual(got, set(KAMERALAR))
        for i in range(40):   # 🎲 coğrafya + menüden K4/G6: Sydney gelmez
            for k in ("K4", "G6"):
                tb = h1.build_scene("meteor", [], rng=random.Random(i), camera=k)["structure"]["hat1"]
                self.assertNotEqual(tb["geo"], "M2")

    def test_other_geos_unchanged(self):
        rows = sorted("meteor|" + "|".join(map(str, k)) + f"|{p}" for k, p in h1.combos("meteor", active_only=False)
                      if k[0] != "M2")
        self.assertEqual((len(rows), hashlib.sha256("\n".join(rows).encode()).hexdigest()), DIGER_SHA)
        for g in ("M3", "M4", "M5"):
            self.assertEqual(h1.menu_cameras("meteor", g), h1.cameras("meteor"))
            for k in h1.cameras("meteor"):
                p = h1.prompt("meteor", g, "M_DALGA", None, k)
                self.assertTrue(p.startswith(f"0-4s: {h1.METEOR_ACILIS_17ARA} Six people run off right below. 4-9s: "
                                             f"{h1.METEOR_ORTA_17ARA_SABAH} 9-15s: "), (g, k))
                self.assertIn(h1.METEOR_DENIZ_BOS, p)
                self.assertNotIn("twelve people", p)
        self.assertIn("pasif", h1.MODES["meteor"]["geos"]["M1"])


if __name__ == "__main__":
    unittest.main()
