"""25 Ara 2026 (Bahadır): ⛰️ heyelan Hat 1 + Amalfi Kıyısı / Positano (L10). 26 Ara: metin 11 Ara Rio promptunun birebir
kopyası oldu, tam metin kilidi tests/test_amalfi_birebir_kilidi.py. Burada: menü, 🎲, araç, kapı muafiyetinin sınırı ve
pasif heyelan coğrafyalarının (L1-L7) kilidi."""
import hashlib
import random
import unittest
from unittest.mock import patch

import bot
import core.acilis_kapisi as ak
import core.dolu_sahne as ds
import core.hat1 as h1

M, G = "heyelan", "L10"
KAMERALAR = ["K1", "K2"]
# Pasif L1-L7'nin bütün birleşimleri, da250eb özeti (1 Oca 2027'de L8/L9 açılışı değişti: test_heyelan_ilk_saniye_1oca.py)
DIGER_SHA = (140, "fb4195e81dc300d38fef77465660fa90a543a8687b97ceeeb1ebe1b18aa76143")


class TestAmalfi(unittest.TestCase):
    def setUp(self):
        h1._MEMORY[M].clear()
        self.addCleanup(h1._MEMORY[M].clear)

    def test_combos(self):
        got = {k: p for k, p in h1.combos(M) if k[0] == G}
        self.assertEqual(set(got), {(G, "F_HIT", "city bus", k) for k in KAMERALAR})   # araç rotasyonu kapalı
        for k, p in got.items():
            self.assertLessEqual(len(p.split()), 230, k)
            self.assertLessEqual(len(p), 1400, k)
            self.assertEqual(ak.opening_warnings(p), [], k)
            self.assertEqual(ds.issues(p, "hat1:heyelan"), [], k)

    def test_menu(self):
        self.assertIn(G, h1.fitting_geos(M))
        self.assertEqual(h1.menu_cameras(M, G), KAMERALAR)
        cbs = [b.callback_data for r in bot.hat1_camera_keyboard(M, G).inline_keyboard for b in r]
        self.assertEqual([c for c in cbs if c.startswith("uret:h1k:h1l:L10:")],
                         [f"uret:h1k:h1l:L10:{k}" for k in ("K1", "K2", "r")])
        for k in ("K4", "K5", "G2"):
            self.assertEqual(bot.parse_hat1_cam(M, k, G), (False, None))
            with self.assertRaises(h1.es.StructureError):
                h1.build_scene(M, [], geo=G, camera=k)

    def test_random(self):
        got = set()
        for i in range(80):
            sc = h1.build_scene(M, [], rng=random.Random(i), geo=G)
            tb = sc["structure"]["hat1"]
            got.add((tb["camera"], tb["vehicle"]))
            self.assertEqual(h1.issues(sc["structure"], sc), [])
        self.assertEqual(got, {("K1", "city bus"), ("K2", "city bus")})
        for k in [None, *h1.menu_cameras(M)]:   # 🎲 coğrafya: Amalfi yalnız K1/K2 ile gelir
            seen = [h1.build_scene(M, [], rng=random.Random(i), camera=k)["structure"]["hat1"] for i in range(60)]
            self.assertTrue(all(t["camera"] in KAMERALAR for t in seen if t["geo"] == G), k)
            self.assertEqual(any(t["geo"] == G for t in seen), k in (None, *KAMERALAR), k)

    def test_issues_catches_changed_text_and_closed_camera(self):
        sc = h1.build_scene(M, [], rng=random.Random(1), geo=G, camera="K1")
        with patch.dict(h1.MODES[M]["geos"][G], {"text": h1.AMALFI_COGRAFYA.replace("steep", "tall")}):
            sc2 = {**sc, "story": h1.story(M, G, "F_HIT", "city bus"), "prompt": h1.prompt(M, G, "F_HIT", "city bus")}
            self.assertTrue(any("hit birebir değil" in x for x in h1.issues(sc["structure"], sc2)))
        st = {**sc["structure"], "hat1": {**sc["structure"]["hat1"], "camera": "K4"}}
        self.assertTrue(any("kamera bu coğrafyada kapalı" in x for x in h1.issues(st, sc)))

    def test_gate_exemption_only_for_exact_text(self):
        """Dolu sahne kapısı yalnız bayt bayt Amalfi metninde muaf; tek harf fark ya da başka coğrafyada aynen çalışır."""
        p = h1.prompt(M, G, "F_HIT", "city bus", "K1")
        for bad in (p.replace("steep", "tall"), h1.HIT_RIO_11ARA):
            probs = ds.issues(bad, "hat1:heyelan")
            self.assertTrue(any("full speed" in x for x in probs))
            self.assertTrue(any("middle or far" in x for x in probs))
        self.assertTrue(ds.issues(p, "hat1:orman"))

    def test_other_geos_unchanged(self):
        rows = sorted("heyelan|" + "|".join(map(str, k)) + f"|{p}" for k, p in h1.combos(M, active_only=False)
                      if k[0] not in ("L8", "L9", G))
        self.assertEqual((len(rows), hashlib.sha256("\n".join(rows).encode()).hexdigest()), DIGER_SHA)
        for g in ("L8", "L9"):
            self.assertEqual(h1.menu_cameras(M, g), h1.cameras(M))
        for key in ("kamera_menu", "close_ozel", "aksiyon_yok", "birebir_ozel", "kaynak_ozel"):
            self.assertEqual([(m, g) for m in h1.MODES for g, v in h1.MODES[m]["geos"].items()
                              if v.get(key) and (m, g) != ("kul", h1.SEATTLE)], [(M, G)])   # 1 Oca 2027: kül Seattle


if __name__ == "__main__":
    unittest.main()
