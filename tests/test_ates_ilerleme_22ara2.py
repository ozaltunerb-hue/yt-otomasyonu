"""22 Ara 2026 (2. tur) ateş hortumu ilerleme düzeltmesi (Bahadır). GPT / Kie / Notion çağrısı yok.

SON (1): bütün ateş hortumu açılışlarında "advancing" / "toward the camera"; stil ekinde 2.1 cümlesi; kamera
tariflerinde "never moves closer"; yeni orta beat (M5) havuzda ve seçilebiliyor; huni cümleleri aef6aa9'daki hâliyle
birebir; hiçbir birleşim 230 kelimeyi aşmıyor ve hiçbir beat/kamera/coğrafya elenmedi."""
import hashlib
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402,F401  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.hat1 as h1   # noqa: E402

M = "ates"
# aef6aa9 ateş hortumu şablonunun sha256'sı (git show aef6aa9:core/hat1.py, template("ates"))
AEF6AA9_SABLON_SHA = "79faa6b42a55b1b6f3813b9dd8c3329ab45c58ce7952925320ec8e10972eade5"
# aef6aa9 huni cümleleri (28 Kas Yunanistan tarifi), birebir
HUNI_ACILIS = ("0-4s: In the very first frame a colossal spinning fire tornado, a twisting funnel several times taller "
               "than the houses and trees, is already one block from the camera")
HUNI_TABAN = ", its wide base engulfing the houses."
HUNI_STIL = "A rotating funnel of flame with orbiting debris."
HUNI_KADRAJ = "the tornado filling half the frame, top never cut off"
YON = {"S1": "down the street", "S2": "down the square", "S3": "across the intersection"}
STIL_21 = "The funnel keeps advancing toward the camera the whole time and ends much closer than it started."
KAMERA_31 = "the camera never moves closer, the framing stays the same from the first frame to the last"
ORTA = {"S1": "The funnel advances down the street toward the camera, swallowing parked cars as it comes.",
        "S2": "The funnel advances down the street toward the camera, swallowing parked cars as it comes.",
        "S3": "The funnel crosses the intersection toward the camera, swallowing the traffic lights and stopped cars."}


def _hepsi():
    """Bütün aktif coğrafya × aktif beat × sahne × yüksek kamera (sığma süzgeci YOK)."""
    for g in h1.geos(M):
        for b in h1.active_beats(M, g):
            for v in h1.vehicles(M, g):
                for k in h1.cameras(M):
                    if h1.camera_scene_ok(M, v, k):
                        yield (g, b, v, k), h1.prompt(M, g, b, v, k)



ESKI_ATES_22ARA4 = ("22 Ara (4. tur): ateş hortumu HIT_ATES birebir; eski katman (*_eski_22ara3) üretimde yok, "
                    "yeni kilit tests/test_ates_hit_birebir_22ara4.py")


@unittest.skip(ESKI_ATES_22ARA4)
class TestAcilis(unittest.TestCase):
    def test_every_opening_advances_toward_camera(self):
        """1.1: her sahnede açılış hem konum hem hareket: kameradan bir sokak uzakta VE kameraya doğru ilerliyor."""
        n = 0
        for (g, b, v, k), p in _hepsi():
            n += 1
            first = ak.first_sentence(p)
            self.assertIn("advancing", first)
            self.assertIn("toward the camera", first)
            self.assertIn(f"is already one block from the camera and advancing steadily straight {YON[v]} toward the "
                          "camera on ", first, (g, b, v, k))
        self.assertGreater(n, 300)

    def test_rest_of_opening_unchanged(self):
        """1.2: huni tarifi, simge ve sekiz kişi + araçlar aynen."""
        for (g, b, v, k), p in _hepsi():
            self.assertTrue(p.startswith(HUNI_ACILIS), (g, b, v, k))
            self.assertIn(HUNI_TABAN + " Eight people and several cars flee at full speed toward and past the camera.",
                          p)
            self.assertIn("close and large right behind" if g != "A25" else "gum trees and tin-roofed houses", p)


@unittest.skip(ESKI_ATES_22ARA4)
class TestIlerleme(unittest.TestCase):
    def test_style_sentence(self):
        for _, p in _hepsi():
            self.assertEqual(p.count(STIL_21), 1)
            self.assertIn(HUNI_STIL + " " + STIL_21, p)   # huni stil cümlesi aynen, hemen ardından
            self.assertIn(STIL_21, h1.tail(M, "A21", "M3F3", "S3", "K1"))   # stil ekinde (hikâyede değil)

    def test_new_mid_beats_in_pool(self):
        """2.2: M5 havuzda (F2, F3 ile aktif; F1 pasif kalır), metni sahneye göre."""
        act = h1.active_beats(M)
        self.assertIn("M5F2", act)
        self.assertIn("M5F3", act)
        self.assertNotIn("M5F1", act)
        for v, t in ORTA.items():
            self.assertEqual(h1.beat_text_of(M, "M5F2", v, "A21"), f"{t} 9-15s: The funnel flips a bus.")
            p = h1.prompt(M, "A21", "M5F3", v, "K1")
            self.assertIn(f"4-9s: {t} 9-15s: ", p)
            self.assertNotIn("{", p)
            self.assertEqual(h1.beat_lint(M, "M5F3"), [])

    def test_old_beats_still_active(self):
        """2.3: M1, M3, F2, F3 aktif (M1+F3 yasak çift aynen)."""
        act = h1.active_beats(M)
        for b in ("M1F2", "M3F2", "M3F3", "M4F2", "M4F3"):
            self.assertIn(b, act)
        self.assertNotIn("M1F3", act)

    def test_new_mid_selectable(self):
        """M5 build_scene ile gerçekten seçiliyor (rastgele tohumlarla)."""
        seen = set()
        for seed in range(80):
            h1._MEMORY[M].clear()
            h1._LAST_ONAY_BEAT.pop(M, None)
            sc = h1.build_scene(M, [], random.Random(seed))
            tb = sc["structure"]["hat1"]
            seen.add(tb["beat"][:2])
            if tb["beat"].startswith("M5"):
                self.assertIn(ORTA[tb["vehicle"]], tb["prompt"])
        h1._LAST_ONAY_BEAT.clear()
        h1._MEMORY[M].clear()
        self.assertIn("M5", seen)


@unittest.skip(ESKI_ATES_22ARA4)
class TestKamera(unittest.TestCase):
    def test_never_moves_closer_on_every_high_camera(self):
        """3.1: hit kamerası, karşı köşe, balkon, köşe çatı: 'no zoom' + 'never moves closer' kamera cümlesinde."""
        self.assertEqual(h1.cameras(M), ["K1", "K2", "K4", "K5"])
        for (g, b, v, k), p in _hepsi():
            cam = p[p.index("Handheld footage filmed"):p.index(" Civilians in everyday clothes")]
            self.assertIn("no zoom, no cuts, " + KAMERA_31 + ".", cam, k)
            self.assertIn(h1.camera_text(M, k, g), cam)


@unittest.skip(ESKI_ATES_22ARA4)
class TestDegismeyen(unittest.TestCase):
    def test_funnel_sentences_identical_to_aef6aa9(self):
        """Huni cümleleri aef6aa9 hâliyle birebir; 22 Ara (2. tur) değişiklikleri geri alınınca şablon aef6aa9'un kendisi."""
        t = h1.template(M)
        for s in (HUNI_ACILIS, HUNI_TABAN, HUNI_STIL, HUNI_KADRAJ):
            self.assertEqual(t.count(s), 1, s)
        self.assertEqual(h1.ATES_STIL_22ARA, HUNI_STIL)
        geri = (t.replace(" and advancing steadily straight {ilerle_acilis} toward the camera", "")
                .replace(" " + STIL_21, "")
                .replace("no zoom, no cuts, " + KAMERA_31 + ".", "one continuous shot, no zoom, no cuts.")
                .replace("slight hand shake, an empty foreground;",
                         "slight hand shake, the camera stays fixed, an empty foreground;"))
        self.assertEqual(hashlib.sha256(geri.encode("utf-8")).hexdigest(), AEF6AA9_SABLON_SHA)
        self.assertEqual(h1.MODES[M]["mod_ek"], "")


@unittest.skip(ESKI_ATES_22ARA4)
class TestSigma(unittest.TestCase):
    def test_nothing_over_230_nothing_dropped(self):
        """2.4 / 3.2: hiçbir birleşim 230'u aşmıyor; bütün coğrafya, beat ve kamera seçilebilir durumda."""
        n = 0
        for key, p in _hepsi():
            n += 1
            self.assertLessEqual(len(p.split()), h1.MAX_WORDS, key)
            self.assertLessEqual(len(p), h1.MAX_CHARS, key)
            self.assertTrue(h1.fits(M, *key), key)
        self.assertEqual(n, 420)
        self.assertEqual(h1.unfit_geos(M), [])
        self.assertEqual(sorted(h1.geos(M)), ["A21", "A22", "A23", "A24", "A25"])
        self.assertEqual(len(h1.active_beats(M)), 7)
        self.assertEqual(sorted(h1.vehicles(M)), ["S1", "S2", "S3"])


if __name__ == "__main__":
    unittest.main()
