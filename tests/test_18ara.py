"""18 Ara 2026 (Bahadır). GPT / Kie / Notion çağrısı yok.

(1) 🌋 Kül bulutu Hat 1 tabanı: 4 Ara v11 Ekvador üretiminin Kie prompt'u birebir; yalnız coğrafya cümlesi değişir
    (+ dolu sahne rakamı). Bütün sunulan kombinasyonlar dolu sahne kapısından geçer, 230 kelime / 1400 karakter içinde.
(2) 🪨 Falez: tekne cümlesi rakamlı, 6 kişi muafiyeti yok.
(3) Ani selde Paris + Lizbon pasif; köprüde Pittsburgh (ABD 3/6)."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402,F401  (event_structure döngüsünü doğru sırayla yükler)
import core.dolu_sahne as ds   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402

# 3 Ara 02:18 UTC üretimi, Notion 42bd048d-625e-81d1-a98c-c4284ea1db8a "Prompt" alanı (4 Ara paylaşımı, 168.513), bayt bayt
V11_NOTION_PROMPT = (
    "0-4s: A pyroclastic cloud races down the volcano’s flank and slams into the far side of the wide town square with a "
    "white church of a small town of white adobe houses, spread out with yards and trees between them, old pickups and "
    "small trucks parked along the roadside, with an open stretch of road between the camera and the first houses. "
    "Glowing lava streaks down the volcano's cone. People watch from rooftops; from the first frame a crowd of villagers "
    "sprints toward the camera right below it, big in frame. 4-9s: One falls; right in front of him a power pole crashes "
    "across the road in sparks, and he scrambles up and runs on. 9-15s: The cloud swallows the church tower and slams "
    "into the houses around the square. Handheld footage shot by a person standing at a hillside road bend above the "
    "town, high vantage looking across the rooftops toward the erupting volcano; slight hand shake, the camera stays "
    "fixed, tilting down no more than slightly and never descending, the erupting volcano always visible in the upper "
    "third of the frame, a corner of the roadside railing in the foreground; one continuous shot, no zoom, no cuts. "
    "Bystanders wear civilian clothes. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. No "
    "readable signs, text or flags.")
GEO_SLOT_RX = re.compile(r"white church of (.+?) parked along the roadside, with an open stretch")


def _kul():
    return [(k, p) for k, p in h1.combos("kul")]


class TestKulV11(unittest.TestCase):
    def test_hit_is_v11_byte_exact(self):
        self.assertEqual(h1.HIT_KUL_V11, V11_NOTION_PROMPT)
        self.assertEqual(h1.MODES["kul"]["hit"], V11_NOTION_PROMPT)
        self.assertEqual(h1.KUL_V11_NOTION, "42bd048d-625e-81d1-a98c-c4284ea1db8a")

    def test_only_geo_sentence_changes_with_k1(self):
        """K1 (hit kamerası) ile: coğrafya yuvası + rakam + stil satırı dışında v11 metni bayt bayt aynı."""
        for (g, b, v, k), p in _kul():
            if k != "K1":
                continue
            # 22 Ara (madde 8): odak binası coğrafyaya göre ("a white church" / "the church tower" yerine)
            focus, focus_final = h1.KUL_FOCUS_22ARA[g]
            p = p.replace(f"square with {focus} of", "square with a white church of").replace(
                f"swallows {focus_final} and", "swallows the church tower and")
            m = GEO_SLOT_RX.search(p)
            self.assertTrue(m, g)
            back = p.replace(m.group(1), "a small town of white adobe houses, spread out with yards and trees between "
                                         "them, old pickups and small trucks")
            back = back.replace(h1.KUL_V11_PEOPLE[1], h1.KUL_V11_PEOPLE[0])
            back = back.replace(h1.STYLE_LINE + " ", "")
            self.assertEqual(back, V11_NOTION_PROMPT, g)

    def test_every_combo_passes_gate_and_limits(self):
        items = _kul()
        self.assertEqual(sorted({k[0] for k, _ in items}), ["V1", "V7", "V9"])   # 1 Oca 2027: Washington (V8) yerine Seattle
        for key, p in items:
            self.assertEqual(ds.issues(p, "hat1:kul"), [], key)
            self.assertLessEqual(len(p.split()), 230, key)
            self.assertLessEqual(len(p), 1400, key)
            self.assertNotIn("a crowd", p)
            if key[0] == h1.SEATTLE:   # kendi açılışı: tests/test_kul_seattle_1oca.py
                continue
            self.assertIn("twelve villagers sprint toward the camera right below it, big in frame", p)
        self.assertGreaterEqual(ds.people_count(items[0][1]), 6)

    def test_v11_middle_and_final(self):
        self.assertEqual(h1.active_beats("kul"), ["M_DIREK"])
        for (g, *_), p in _kul():
            if g == h1.SEATTLE:
                continue
            self.assertIn("4-9s: One falls; right in front of him a power pole crashes across the road in sparks, and he "
                          "scrambles up and runs on.", p)
            # 22 Ara (madde 8): odak binası coğrafyaya göre
            self.assertIn(f"9-15s: The cloud swallows {h1.KUL_FOCUS_22ARA[g][1]} and slams into the houses around the "
                          "square.", p)
            self.assertNotIn(ks.CLOSE_PHRASE, ds.scene_text(p).lower())

    def test_cameras(self):
        self.assertEqual(h1.MODES["kul"]["cameras"]["K1"], h1.KUL_V11_CAMERA)
        self.assertEqual(h1.cameras("kul"), ["K1", "K2", "K4", "K5", "G2"])
        for (g, b, v, k), p in _kul():
            if k == "K1":
                self.assertIn("a corner of the roadside railing in the foreground", p)
            elif g == h1.SEATTLE:
                self.assertIn("a corner of the balcony railing in the foreground", p)
            elif not ks.is_eye(k):
                self.assertIn("a corner of the terrace railing in the foreground", p)

    def test_scene_builds(self):
        h1._MEMORY["kul"].clear()
        tb = h1.build_scene("kul", geo="V7")
        self.assertIn("twelve villagers", tb["prompt"])


class TestFalez18Ara(unittest.TestCase):
    def test_boat_sentence_and_no_exempt(self):
        self.assertNotIn("yeni:falez", ds.PEOPLE_EXEMPT)
        items = [x for v in ds.all_views() if v["key"] == "yeni:falez" for x in v["prompts"]()]
        self.assertTrue(items)
        for k, p in items:
            self.assertIn("Five different boats spread across the water (tour boat, ferry, sailboats, motorboat), about "
                          "eight people on each already rushing to far rails.", p)   # 31 Ara
            self.assertEqual(ds.issues(p, "yeni:falez"), [], k)
            self.assertGreaterEqual(ds.people_count(p), 6, k)
        self.assertIn("yaklaşık sekiz kişi", yk.MODES["falez"]["confirm_desc"])
        self.assertNotIn("on iki tur teknesi", yk.MODES["falez"]["confirm_desc"])


class TestCografya18Ara(unittest.TestCase):
    def test_sel_paris_lisbon_pasif(self):
        self.assertNotIn("S5", h1.geos("sel"))
        self.assertNotIn("S6", h1.geos("sel"))
        self.assertIn("S5", h1.pasif_geos("sel"))
        self.assertIn("S6", h1.pasif_geos("sel"))

    def test_pittsburgh_bridge(self):
        g = yk.MODES["nehir_kopru"]["geos"]["G13"]
        self.assertEqual(yk.region("nehir_kopru", "G13"), "ABD")
        self.assertIn("Pittsburgh", g["text"])
        self.assertEqual(yk.region_counts("nehir_kopru")["ABD"], 3)
        items = [x for v in ds.all_views() if v["key"] == "yeni:nehir_kopru" for x in v["prompts"]()
                 if "G13" in str(x[0])]
        self.assertEqual(items, [])   # 23 Ara (6. tur): v4 açılışıyla Pittsburgh sınıra sığmıyor, metni duruyor
        items = [x for x in yk.combos("nehir_kopru") if x[0][4] == "G13"]
        for k, p in items:
            self.assertIn("The downtown Pittsburgh skyline stands close and large", p)
            self.assertEqual(ds.issues(p, "yeni:nehir_kopru"), [], k)


if __name__ == "__main__":
    unittest.main()
