"""22 Ara 2026 (3. tur) 🔥 Ateş hortumu · Yandan geçiş · HAT 2 (Bahadır). GPT / Kie / Notion çağrısı yok.

Temel aef6aa9 ateş hortumu yapısı; fdc3149 değişiklikleri yok; huni soldan sağa geçer. ⭐ Hit kopyası (ateş hortumu)
HAT 1 modu aynen durur."""
import hashlib
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.kamera_simge as ks   # noqa: E402

M = "ates_yandan"
# aef6aa9 ateş hortumu şablonunun sha256'sı (git show aef6aa9:core/hat1.py, template("ates"))
AEF6AA9_SABLON_SHA = "79faa6b42a55b1b6f3813b9dd8c3329ab45c58ce7952925320ec8e10972eade5"
# ⭐ Hit kopyası (ateş hortumu) HAT 1 şablonu bugün (fdc3149, tests/test_hat1.py TEMPLATE_SHA["ates"]): değişmez
HIT_KOPYA_SABLON_SHA = "73e13fe5b0f58eca1b0abfd3393100b44b3b4ca70d723d4df44db4cdf5c54f7a"
# aef6aa9 huni cümleleri, birebir
HUNI_BAS = ("0-4s: In the very first frame a colossal spinning fire tornado, a twisting funnel several times taller "
            "than the houses and trees, ")
HUNI_TABAN = ", its wide base engulfing the houses."
HUNI_STIL = "A rotating funnel of flame with orbiting debris."
HUNI_KADRAJ = "the tornado filling half the frame, top never cut off"
YER = {"S1": "street", "S2": "square", "S3": "intersection"}
ACILIS = ("is already at the left side of the {yer} and sweeping quickly from left to right across it, passing in front "
          "of the camera at the same distance the whole time on ")
STIL = "The funnel keeps moving sideways across the frame at a steady quick pace and never comes closer to the camera."
KAMERA = "no zoom, no cuts, the framing stays the same from the first frame to the last."
FDC3149 = ("advancing", "toward the camera on", "keeps advancing", "ends much closer than it started",
           "the camera never moves closer", "The funnel advances down the street", "The funnel crosses the intersection")
YUKSEK = ["K1", "K2", "K4", "K5"]
# Sığmayan birleşimler (talimat 7: kısaltılmadı, raporlandı; fits() bunları seçmez). (coğrafya, beat, sahne, kamera)
# Hepsi M4F3 (ağaç + kamyonet), 231-234 kelime; karakter sınırı hiçbirinde aşılmıyor.
SIGMAYAN = {
    ("A21", "M4F3", "S3", "K1"), ("A21", "M4F3", "S3", "K4"), ("A21", "M4F3", "S3", "K5"),
    ("A24", "M4F3", "S2", "K1"), ("A24", "M4F3", "S2", "K4"), ("A24", "M4F3", "S2", "K5"),
    ("A23", "M4F3", "S2", "K1"), ("A23", "M4F3", "S2", "K2"), ("A23", "M4F3", "S2", "K4"), ("A23", "M4F3", "S2", "K5"),
    ("A23", "M4F3", "S3", "K1"), ("A23", "M4F3", "S3", "K2"), ("A23", "M4F3", "S3", "K4"), ("A23", "M4F3", "S3", "K5"),
    ("A24", "M4F3", "S3", "K1"), ("A24", "M4F3", "S3", "K2"), ("A24", "M4F3", "S3", "K4"), ("A24", "M4F3", "S3", "K5"),
}


def _hepsi():
    """Bütün aktif coğrafya × aktif beat × sahne × kamera (sığma süzgeci YOK)."""
    for g in h1.geos(M):
        for b in h1.active_beats(M, g):
            for v in h1.vehicles(M, g):
                for k in h1.cameras(M):
                    if h1.camera_scene_ok(M, v, k):
                        yield (g, b, v, k), h1.prompt(M, g, b, v, k)


def _w(p):
    return len(p.split())


ESKI_ATES_22ARA4 = ("22 Ara (4. tur): ateş hortumu HIT_ATES birebir; eski katman (*_eski_22ara3) üretimde yok, "
                    "yeni kilit tests/test_ates_hit_birebir_22ara4.py")
YANDAN_PASIF_22ARA4 = ("22 Ara (4. tur): yandan geçiş pasif (menüde yok, üretilmez); simge cümlesi çıktı, "
                       "kilit tests/test_ates_hit_birebir_22ara4.py")


class TestHuni(unittest.TestCase):
    def test_funnel_sentences_byte_identical_to_aef6aa9(self):
        t = h1.template(M)
        for s in (HUNI_BAS, HUNI_TABAN, HUNI_STIL, HUNI_KADRAJ):
            self.assertEqual(t.count(s), 1, s)
        self.assertTrue(t.startswith(HUNI_BAS))
        self.assertEqual(h1.ATES_STIL_22ARA, HUNI_STIL)
        # Üç değişiklik (açılış konumu, stil cümlesi, kamera cümlesi) geri alınınca şablon aef6aa9'un kendisi
        geri = (t.replace(h1.YANDAN_KONUM, h1.YANDAN_KONUM_ESKI)
                .replace(" " + STIL, "")
                .replace(KAMERA, "no zoom, no cuts."))
        self.assertEqual(hashlib.sha256(geri.encode("utf-8")).hexdigest(), AEF6AA9_SABLON_SHA)
        self.assertEqual(h1.MODES[M]["mod_ek"], "")

    def test_opening_per_scene(self):
        n = 0
        for (g, b, v, k), p in _hepsi():
            n += 1
            first = ak.opening_of(p)
            self.assertTrue(p.startswith(HUNI_BAS + ACILIS.format(yer=YER[v])), (g, b, v, k))
            self.assertIn(HUNI_TABAN + " Eight people and several cars flee at full speed toward and past the camera.",
                          p)
            self.assertEqual(ak.opening_issues(first), [])
        self.assertEqual(n, 300)

    def test_style_sentence_right_after_funnel_style(self):
        for _, p in _hepsi():
            self.assertEqual(p.count(STIL), 1)
            self.assertIn(HUNI_STIL + " " + STIL, p)
        self.assertIn(STIL, h1.tail(M, "A21", "M3F3", "S2", "K1"))
        self.assertNotIn(STIL, h1.story(M, "A21", "M3F3", "S2", "K1"))


class TestFdc3149Yok(unittest.TestCase):
    def test_no_fdc3149_sentences_and_no_m5(self):
        self.assertFalse([b for b in h1.MODES[M]["beats"] if b.startswith("M5")])
        for b in h1.MODES[M]["beats"].values():
            self.assertNotIn("{ilerle_orta}", b["text"])
        for _, p in _hepsi():
            for s in FDC3149:
                self.assertNotIn(s, p)
        self.assertNotIn("ilerle_acilis", h1.template(M))
        for sc in h1.MODES[M]["scenes"].values():
            self.assertNotIn("ilerle_acilis", sc)
            self.assertNotIn("ilerle_orta", sc)


class TestKamera(unittest.TestCase):
    def test_only_high_cameras(self):
        self.assertEqual(h1.cameras(M), YUKSEK)
        self.assertEqual(ks.eye_cams(f"hat1:{M}"), [])
        self.assertIn(f"hat1:{M}", ks.EYE_SKIP)
        for c in ("G1", "G2", "G3", "G4", "G5", "K3"):
            self.assertEqual(bot.parse_hat1_cam(M, c), (False, None))
            with self.assertRaises(Exception):
                h1.build_scene(M, [], random.Random(1), camera=c)

    @unittest.skip(YANDAN_PASIF_22ARA4)
    def test_random_camera_is_always_high(self):
        seen = set()
        for seed in range(60):
            h1._MEMORY[M].clear()
            h1._LAST_ONAY_BEAT.pop(M, None)
            sc = h1.build_scene(M, [], random.Random(seed))
            tb = sc["structure"]["hat1"]
            seen.add(tb["camera"])
            self.assertIn(tb["camera"], YUKSEK)
            self.assertLessEqual(_w(tb["prompt"]), h1.MAX_WORDS)
            self.assertLessEqual(len(tb["prompt"]), h1.MAX_CHARS)
        h1._MEMORY[M].clear()
        h1._LAST_ONAY_BEAT.clear()
        self.assertEqual(seen, set(YUKSEK))

    def test_camera_sentence_no_zoom_framing(self):
        for (g, b, v, k), p in _hepsi():
            cam = p[p.index("Handheld footage filmed"):p.index(" Civilians in everyday clothes")]
            self.assertIn(KAMERA, cam, k)
            self.assertIn(h1.camera_text(M, k, g), cam)


class TestBeat(unittest.TestCase):
    def test_beat_pool(self):
        """Aktif: aef6aa9'daki beş çift; M2, F1 pasif, M1+F3 yasak (ek pasif yok)."""
        self.assertEqual(h1.active_beats(M), ["M1F2", "M3F2", "M3F3", "M4F2", "M4F3"])
        self.assertEqual(h1.YANDAN_PASIF_EK, {})
        for b in ("M1F3", "M2F2", "M2F3", "M1F1", "M3F1", "M4F1"):
            self.assertFalse(h1.MODES[M]["beats"][b]["active"], b)
        for b in h1.active_beats(M):
            self.assertEqual(h1.beat_lint(M, b), [])


@unittest.skip(YANDAN_PASIF_22ARA4)
class TestSigma(unittest.TestCase):
    def test_unfit_combos_reported_and_never_selected(self):
        """Talimat 7: kısaltma yok. Sığmayan 18 birleşim kayıtlı, fits() onları seçmez, gerisi sığar."""
        unfit = set()
        for key, p in _hepsi():
            over = _w(p) > h1.MAX_WORDS or len(p) > h1.MAX_CHARS
            self.assertEqual(h1.fits(M, *key), not over, key)
            if over:
                unfit.add(key)
                self.assertLessEqual(_w(p), 234, key)
                self.assertLessEqual(len(p), h1.MAX_CHARS, key)
        self.assertEqual(unfit, SIGMAYAN)
        self.assertEqual(sorted(h1.fitting_geos(M)), ["A21", "A22", "A23", "A24", "A25"])

    def test_la_griffith_square_example(self):
        p = h1.prompt(M, "A21", "M3F3", "S2", "K1")
        self.assertEqual((_w(p), len(p)), (224, 1304))
        self.assertIn("the left side of the square", p)
        self.assertIn("Griffith Observatory", p)


@unittest.skip(ESKI_ATES_22ARA4)
class TestDegismeyen(unittest.TestCase):
    def test_hit_kopya_ates_template_unchanged(self):
        self.assertEqual(h1.frozen_hash("ates"), HIT_KOPYA_SABLON_SHA)
        self.assertEqual(h1.MODES["ates"]["button"], "⭐ Hit kopyası (ateş hortumu)")
        self.assertEqual(h1.hat_label("ates"), "HAT 1")
        self.assertIn("advancing steadily", h1.prompt("ates", "A21", "M3F3", "S3", "K1"))
        self.assertNotIn("yandan_yer", h1.template("ates"))


@unittest.skip(YANDAN_PASIF_22ARA4)
class TestMenu(unittest.TestCase):
    def test_in_hat2_menu_not_in_category(self):
        texts = [b.text for row in bot.hat2_mode_keyboard().inline_keyboard for b in row]
        self.assertIn("🔥 Ateş hortumu · Yandan geçiş · HAT 2", texts)
        cbs = [b.callback_data for row in bot.hat2_mode_keyboard().inline_keyboard for b in row]
        self.assertIn(f"{bot.CALLBACK_PREFIX}h1m:h1x", cbs)
        self.assertEqual(h1.by_code("h1x"), M)
        self.assertNotIn(M, bot.hat1_modes_for("fire_disasters"))
        self.assertIn("ates", bot.hat1_modes_for("fire_disasters"))
        self.assertIn("HAT 2", bot.hat1_confirm_text(M))

    def test_onay_lines_label(self):
        h1._MEMORY[M].clear()
        sc = h1.build_scene(M, [], random.Random(3), geo="A21", camera="K1")
        self.assertIn("🔥 Ateş hortumu · Yandan geçiş · HAT 2", sc["structure"]["hat1"]["lines"])
        self.assertNotIn("· HAT 1", sc["structure"]["hat1"]["lines"])
        h1._MEMORY[M].clear()
        h1._LAST_ONAY_BEAT.clear()


if __name__ == "__main__":
    unittest.main()
