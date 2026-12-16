"""Aşama 6 (9 Ara 2026, Bahadır): YENİ KATEGORİ v3 metinleri: 🧊 dolu ve 🌧 yağmur bombası.

Dolu: yeni açılış, M3 (arka/yan camlar), F1 (durak, iki kişi), F4 (vitrin), M1 + F3 pasif, G1 adliye saat kulesi,
K2 vitrin açısı duruyor. Yağmur bombası: sağanak perdesi açılışı, "no funnel" MOD_EK, column/funnel/tornado/spinning
hikâye lint'i. Her dilimde en az 2 aktif.
"""
import os
import random
import unittest

for _k, _v in {"KIE_API_KEY": "ci-dummy", "OPENAI_API_KEY": "sk-ci-dummy", "NOTION_SOCIAL_TOKEN": "ci-dummy",
               "NOTION_DB_YOUTUBE_OTOMASYON": "ci-dummy"}.items():
    os.environ.setdefault(_k, _v)

import core.hat1 as h1   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402

DOLU_OPEN = ("From the first frame a dense curtain of golf-ball-sized hail hammers the street, bouncing high off the "
             "asphalt and car roofs; six people sprint for cover holding bags over their heads.")
DOLU_M = "The hail smashes the rear and side windows of the parked cars, glass scattering across the road."
DOLU_F = "The large front window of the shop across the street cracks and caves inward in pieces under the hail."
DOLU_F2 = "The glass roof of the bus shelter across the street breaks apart under the hail as two people run from it."
YB_OPEN = ("From the first frame a dark curtain of torrential rain drops out of a single storm cloud onto the lake "
           "beside the town and spreads sideways in a wide white wall where it hits the water; eight people on the "
           "waterfront run for the buildings.")
YB_EK = "It is a rain downburst: no funnel, no tornado, nothing spinning."


def _all(mod):
    m = yk.MODES[mod]
    for sk in yk.skeletons(mod):
        k, a, b = sk.split("|")
        for g in m["geos"]:
            for li in m["lights"]:
                yield (k, a, b, g, li), yk.prompt(mod, k, a, b, li, g)



def _yagmur_aktif():
    """16 Ara (4): 🌧 yağmur bombası pasif (menüde yok, üretilmez); kod ve metinler duruyor, metin testleri pasifi
    test süresince kaldırarak sürer."""
    from unittest.mock import patch as _p
    return _p.dict(yk.MODES_PASIF, {k: v for k, v in yk.MODES_PASIF.items() if k != "yagmur_bombasi"}, clear=True)

def _dolu_aktif():
    """17 Ara: eski 🧊 Dev dolu fırtınası pasif (yerini Hat 2 aldı); metin testleri pasifi test süresince kaldırır."""
    from unittest.mock import patch as _p
    return _p.dict(yk.MODES_PASIF, {k: v for k, v in yk.MODES_PASIF.items() if k != "dolu"}, clear=True)


class TestDolu(unittest.TestCase):
    def test_texts(self):
        m = yk.MODES["dolu"]
        self.assertEqual(m["opening_eski_16ara2"], DOLU_OPEN)   # 16 Ara (2): ilk karede temas açılışı yerine geçti
        self.assertEqual(m["mids"]["M3"], DOLU_M)
        self.assertEqual(m["finals"]["F4"], DOLU_F)
        self.assertEqual(m["finals"]["F1"], DOLU_F2)
        self.assertIn("M1", m["mids_pasif"])
        self.assertIn("F3", m["finals_pasif"])
        self.assertIn("F2", m["finals_pasif"])
        self.assertNotIn("M1", m["mids"])
        self.assertNotIn("F3", m["finals"])
        self.assertIn("K2", m["cameras_pasif"])   # 10 Ara: dükkân camı kamerası pasif (metni duruyor)
        self.assertIn("large front window", m["cameras_pasif"]["K2"]["text"])
        self.assertIn("a red-brick courthouse with a clock tower", m["geos_pasif"]["G1"]["text"])
        self.assertNotIn("American flag", m["geos_pasif"]["G1"]["text"])
        self.assertEqual(m["metin_surum"], "v3")

    def test_old_texts_kept(self):
        self.assertIn("windshields", yk.MODES["dolu"]["mids_pasif"]["M1"])
        self.assertIn("canvas awning", yk.MODES["dolu"]["finals_pasif"]["F3"])
        self.assertIn("American flag", yk.MODES_V1["dolu"]["geos"]["G1"]["text"])


class TestYagmur(unittest.TestCase):
    def test_texts(self):
        # 16 Ara (Aşama 8): açılış birleşik talimattan aynen + somut kaçış hedefi; ek cümle bütçe için çıktı
        # (yasak kelimeler artık kod kapısında: YAGMUR_YASAK_RX, tests/test_birlesik_16ara.py)
        m = yk.MODES["yagmur_bombasi"]
        # 16 Ara (3): açılış Bahadır'ın yeni metni + göl cümlesi (16 Ara hâli "opening_eski_16ara3")
        self.assertEqual(m["opening_eski_16ara3"],
                         yk.YAGMUR_ACILIS_16ARA + " Eight people sprint into the building across the street.")
        self.assertEqual(m["opening"], yk.YAGMUR_ACILIS_16ARA3 + " " + yk.YAGMUR_GOL_16ARA3)
        self.assertNotEqual(m["opening"], YB_OPEN)
        for key, p in _all("yagmur_bombasi"):
            self.assertIsNone(yk.YAGMUR_YASAK_RX.search(p), key)
            self.assertEqual(yk.story_lint("yagmur_bombasi", yk.story("yagmur_bombasi", key[1], key[2])), [])

    def test_lint(self):
        for bad in ("a dark column of rain", "a funnel cloud", "a tornado", "the rain is spinning"):
            self.assertTrue(yk.story_lint("yagmur_bombasi", bad), bad)
        self.assertEqual(yk.story_lint("dolu", "a column"), [])


class TestCommon(unittest.TestCase):
    def test_min_active_and_limits(self):
        for mod in ("dolu", "yagmur_bombasi"):
            m = yk.MODES[mod]
            self.assertGreaterEqual(len(m["mids"]), yk.MIN_ACTIVE_PER_SLICE)
            self.assertGreaterEqual(len(m["finals"]), yk.MIN_ACTIVE_PER_SLICE)
            # 16 Ara (3) (Bahadır kararı): yağmur bombasında 72 birleşimin 64'ü sığar; sığmayan seçilmez (yk.fits).
            # Her kamera, orta ve final sığan birleşimlerde var.
            rows = [(key, p) for key, p in _all(mod)
                    if mod != "yagmur_bombasi" or yk.fits(mod, key[0], key[1], key[2], key[4], key[3])]
            if mod == "yagmur_bombasi":
                self.assertGreaterEqual(len(rows), 64)
                for i, group in ((0, m["cameras"]), (1, m["mids"]), (2, m["finals"])):
                    self.assertEqual({key[i] for key, _ in rows}, set(group))
            for key, p in rows:
                self.assertLessEqual(len(p.split()), 230, key)
                self.assertLessEqual(len(p), 1400, key)
                st = yk.story(mod, key[1], key[2])
                self.assertEqual(h1.crowd_issues(st), [])
                self.assertIsNone(h1.YASAK_FIIL_RX.search(st))
                self.assertEqual(yk.term_hits(p, mod), [])

    def test_build(self):
        for mod in ("dolu", "yagmur_bombasi"):
            for s in range(15):
                with _yagmur_aktif(), _dolu_aktif():   # 16 Ara (4): yağmur pasif; metin hâlâ sınanır
                    sc = yk.build_scene(mod, rng=random.Random(s))
                info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
                self.assertEqual(yk.issues(sc["structure"], info), [])
                self.assertIn("metin v5" if mod == "yagmur_bombasi" else "metin v3",   # 16 Ara (3): yağmur v5
                              sc["structure"]["yeni_kategori"]["lines"])   # 16 Ara: yağmur v4

    def test_other_modes_untouched(self):
        for mod in yk.MODES:
            if mod not in ("dolu", "yagmur_bombasi"):
                self.assertNotIn("metin_surum", yk.MODES[mod])


if __name__ == "__main__":
    unittest.main()
