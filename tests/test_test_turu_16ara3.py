"""16 Ara 2026 (3) test turu düzeltmeleri (Bahadır): volkan bombası Hat 1, St. Louis pasif + Hat 2 dolu Dallas, dev
dalga final kamerası, yağmur bombası. Kie / GPT / Notion yok."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import core.event_structure  # noqa: E402,F401  (creative_pipeline ile döngüsel import sırası)
import core.creative_pipeline  # noqa: E402,F401
import core.acilis_kapisi as ak  # noqa: E402
import core.hat1 as h1  # noqa: E402
import core.hat2 as h2  # noqa: E402
import core.kamera_simge as ks  # noqa: E402
import core.yeni_kategoriler as yk  # noqa: E402

SEEDS = range(1, 41)


def _reset():
    ks._LAST_ONAY_CAM.clear()
    for d in (h1._MEMORY, yk._MEMORY):
        for k in d:
            d[k].clear()
    yk._LAST_ONAY.clear()


def _h1_issues(sc):
    return h1.issues(sc["structure"], {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]})


def _yk_issues(sc):
    return yk.issues(sc["structure"], {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]})



def _yagmur_aktif():
    """16 Ara (4): 🌧 yağmur bombası pasif (menüde yok, üretilmez); kod ve metinler duruyor, metin testleri pasifi
    test süresince kaldırarak sürer."""
    from unittest.mock import patch as _p
    return _p.dict(yk.MODES_PASIF, {k: v for k, v in yk.MODES_PASIF.items() if k != "yagmur_bombasi"}, clear=True)

class TestBomba(unittest.TestCase):
    def test_new_texts(self):
        _reset()
        for s in SEEDS:
            sc = h1.build_scene("bomba", [], rng=random.Random(s))
            p, cam = sc["prompt"], sc["structure"]["hat1"]["camera"]
            # 17 Ara gece: göz hizası kamerada "right in front of the camera"
            where = ("in front of the camera" if cam.startswith("G")
                     else "below the terrace" if cam in ("K1", "K2") else "below the camera")
            # 2 Oca 2027 (3): açılış onaylı değişti (tests/test_bomba_ilk_saniye_2oca.py)
            self.assertTrue(p.startswith("0-4s: Dark volcanic rocks glowing at their cracks, with no light trails behind "
                                         "them, are already raining down from the erupting volcano onto a village street "
                                         "in "), p)
            self.assertIn(f"punching through roofs and igniting cars; the nearest rocks slam into the street right "
                          f"{where}, big in frame. Seven people already sprint toward the camera.", p)
            # orta: yalnız "A projectile" -> "A glowing rock" (Bahadır kararı)
            self.assertIn("4-9s: A glowing rock collides with a shop sign, sending it crashing down, narrowly missing "
                          "a fleeing pedestrian.", p)
            self.assertIn(f"9-15s: Another glowing boulder bounds along the street and crushes the hood of a parked "
                          f"pickup truck right {where}, its windshield shattering.", p)
            self.assertIn(h1.BOMBA_STIL_16ARA3, sc["style_suffix"])
            self.assertIn("No person or face close to the camera.", p)   # kısa hal (sınır, Bahadır kararı)
            self.assertNotIn("Four people", p)
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
            self.assertEqual(_h1_issues(sc), [])

    def test_banned_words_gate(self):
        _reset()
        for key, p in h1.combos("bomba"):
            self.assertEqual(h1.bomba_yasak(p), [], key)
        for bad in ("bombs streak down", "a light trail", "like a comet", "a meteor", "a fireball", "A projectile",
                    "which erupts in flames", "the car bursts into flames", "the truck explodes", "an explosion"):
            self.assertTrue(h1.bomba_yasak(bad), bad)
        # istisna yalnız Bahadır'ın iki olumsuz kalıbı
        self.assertEqual(h1.bomba_yasak("with no light trails behind them. No explosions, no fireballs, no mushroom "
                                        "clouds"), [])
        sc = h1.build_scene("bomba", [], rng=random.Random(3))
        bad = sc["prompt"].replace("its windshield shattering.", "which explodes.")
        self.assertTrue(any("volkan bombası yasak kelime" in x for x in h1.issues(
            sc["structure"], {"prompt": bad, "story": sc["story"], "style_suffix": sc["style_suffix"]})))

    def test_old_final_pasif_and_fit(self):
        m = h1.MODES["bomba"]
        self.assertFalse(m["beats"]["F_HIT"]["active"])
        self.assertIn("erupts in flames", m["beats"]["F_HIT"]["text"])   # silinmedi
        self.assertEqual(h1.active_beats("bomba"), ["F_KAPUT"])
        self.assertEqual(h1.fitting_geos("bomba"), ["B1", "B2", "B3"])   # Antigua sığmaz
        # 17 Ara gece: göz hizası G2/G5 ile 18 (yüksek kameralarla 12, önceki değer)
        self.assertEqual(len([k for k, _ in h1.combos("bomba") if not k[3].startswith("G")]), 12)
        self.assertEqual(len(list(h1.combos("bomba"))), 18)
        self.assertEqual(h1.HIT_BOMBA.count("Glowing volcanic bombs streak down"), 1)   # hit kaydı aynen

    def test_mid_unchanged_except_word(self):
        mid = h1.story("bomba", "B2", "F_KAPUT", None, "K1").split("4-9s: ")[1].split(" 9-15s:")[0]
        hit_mid = h1.HIT_BOMBA.split("4-9s: ")[1].split(" 9-15s:")[0]
        self.assertEqual(mid, hit_mid.replace("A projectile", "A glowing rock"))


class TestStLouisAndDallas(unittest.TestCase):
    def test_st_louis_pasif_everywhere(self):
        for v in ks.views():
            for g, x in v["geos"].items():
                self.assertNotIn("St. Louis", x["setting"].replace("St. Louis Cathedral", ""), (v["key"], g))
                self.assertNotEqual(x["landmark"], "Gateway Arch", (v["key"], g))
            for _, p in v["prompts"]():
                self.assertNotIn("Gateway Arch", p, v["key"])
        self.assertIn("S8", h1.pasif_geos("sel"))
        self.assertIn("G5", yk.MODES["nehir_kopru"]["geos_pasif"])
        self.assertIn("Gateway Arch", yk.MODES["nehir_kopru"]["geos_pasif"]["G5"]["text"])   # silinmedi
        p = h2.build_scene("dolu_supercell")["prompt"]
        self.assertNotIn("St. Louis", p)
        self.assertNotIn("Gateway Arch", p)

    def test_nehir_chicago(self):
        g = yk.MODES["nehir_kopru"]["geos"]["G9"]
        self.assertEqual(g["landmark"], "Willis Tower")
        self.assertEqual(yk.region_counts("nehir_kopru")["ABD"], 3)   # 18 Ara: + G13 Pittsburgh
        # 17 Ara gece: göz hizası G1/G2 ile 120 (yüksek kameralarla 72, önceki değer)
        # 17 Ara toplu: + G12 Köln, açılışa park etmiş arabalar, M1 kısa (sığan yüksek kamera 88, toplam 148)
        # 18 Ara: + G13 Pittsburgh (yüksek 105, toplam 177)
        # 22 Ara: yeni açılış (zaten taşmış nehir) + M1/M2 pasif, M4/M5; G1 pasif (madde 3): yüksek 108 (hepsi), toplam 144
        self.assertEqual(len([k for k, _ in yk.combos("nehir_kopru", fit_only=True) if not k[0].startswith("G")]), 6)
        # 23 Ara (5. tur): tek akış, göz hizası pasif (36 birleşim); yağmur ışığı sığmıyor: 18 (4. turda G2 ile 30)
        # 23 Ara (6. tur): v4 açılışı +2 kelime: 3 coğrafya x 2 kamera
        self.assertEqual(len(list(yk.combos("nehir_kopru", fit_only=True))), 6)

    def test_hat2_dallas(self):
        # 16 Ara (5): v2'de Dallas G1 (menüden), Reunion Tower tarifi aynen; v1 kalıbı MODES_V1'de kayıtlı
        sc = h2.build_scene("dolu_supercell", geo="G1", camera="K1")
        p = sc["prompt"]
        self.assertIn("Setting: a downtown Dallas street, Reunion Tower, a tall concrete tower topped by a lattice "
                      "ball, close and large right behind the street, clearly recognizable and untouched.", p)
        self.assertEqual(h2.MODES_V1["dolu_supercell"]["story"],
                         h2.DOLU_STORY_16ARA2.replace("riverfront street in St. Louis", "downtown street in Dallas"))
        for keep in ("green supercell sky", "dark red pickup truck", "golf balls", "windshield"):   # 17 Ara açılış
            self.assertIn(keep, p)
        self.assertEqual(h2.GEOS["G1"]["landmark"], "Reunion Tower")
        self.assertLessEqual(len(p.split()), 230)
        self.assertLessEqual(len(p), 1400)


class TestDalgaFinalCamera(unittest.TestCase):
    def test_balcony_vs_other(self):
        for key, p in h1.combos("dalga"):
            cam = key[3]
            if cam.startswith("G"):   # 17 Ara sabah: göz hizası "Down on the seafront," (test_meteor_ates_su_17ara_sabah)
                self.assertIn("Down on the seafront, the flood slams the cars against a building", p, key)
                continue
            if "balcony" in h1.MODES["dalga"]["cameras"][cam]:
                self.assertIn("Right below the balcony, the flood slams", p, key)
            else:
                self.assertIn("Right below the camera, the flood slams the cars against the building and tears away "
                              "its ground-floor shopfronts.", p, key)
                self.assertNotIn("Right below the balcony", p, key)
        self.assertIn("K5", [k[3] for k, p in h1.combos("dalga") if "Right below the camera" in p])
        sc = h1.build_scene("dalga", [], rng=random.Random(1), camera="K5")
        self.assertEqual(_h1_issues(sc), [])


class TestYagmur(unittest.TestCase):
    def test_texts(self):
        m = yk.MODES["yagmur_bombasi"]
        self.assertEqual(m["opening"], (
            "In the very first frame a solid grey wall of torrential rain pours straight down from the black cloud base "
            "onto the town, and where it hits the ground a white sheet of wind-driven spray blasts outward across the "
            "street, bending trees flat as eight people sprint for cover across the street. The rain falls from the "
            "sky; the lake stays below its banks, no wave comes out of the lake."))
        self.assertEqual(m["finals"]["F3"], "The wind blast rips the moored boats loose and slams them onto the pier.")
        for k, text in m["cameras"].items():
            self.assertTrue(text.endswith("the camera never tilts, pans or zooms, the frame stays the same from first "
                                          "to last second;"), k)
        self.assertIn("lifts the boats", m["finals_eski_16ara3"]["F3"])   # eski hâller duruyor

    def test_no_explodes_and_gates(self):
        with _yagmur_aktif():   # 16 Ara (4): yağmur pasif; metin hâlâ sınanır
            self._no_explodes_and_gates()

    def _no_explodes_and_gates(self):
        _reset()
        for key, p in yk.combos("yagmur_bombasi", fit_only=True):
            self.assertNotRegex(p.lower(), r"explod")
            self.assertEqual(p.count(yk.YAGMUR_GOL_16ARA3), 1, key)   # stil ekindeki kopya birleşti
        for s in SEEDS:
            sc = yk.build_scene("yagmur_bombasi", [], rng=random.Random(s))
            self.assertEqual(_yk_issues(sc), [])
        sc = yk.build_scene("yagmur_bombasi", [], rng=random.Random(2))
        bad = sc["prompt"].replace("pours straight down", "explodes straight down")
        out = yk.issues(sc["structure"], {"prompt": bad, "story": sc["story"], "style_suffix": sc["style_suffix"]})
        self.assertIn("yağmur bombası yasak kelime: explodes", out)

    def test_fit_counts(self):
        rows = list(yk.combos("yagmur_bombasi", fit_only=True))
        self.assertEqual(len(rows), 64)
        self.assertEqual(sum(1 for k, _ in rows if k[2] == "F3"), 33)
        seattle_balcony = [p for k, p in yk.combos("yagmur_bombasi") if k[0] == "K1" and k[4] == "G5"]
        self.assertEqual(len(seattle_balcony), 8)
        self.assertTrue(all(len(p.split()) <= 230 and len(p) <= 1400 for p in seattle_balcony))

    def test_contact_gate(self):
        self.assertEqual(ak.contact_issues(yk.MODES["yagmur_bombasi"]["opening"]), [])
        self.assertTrue(ak.contact_issues("A wall of rain pours down onto the town."))


if __name__ == "__main__":
    unittest.main()
