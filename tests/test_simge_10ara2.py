"""10 Ara (2) küçük düzeltmeler (Bahadır, kamera/simge talimatının devamı).

- Volkan (Hat 1 kül bulutu + lav patlaması): Hawaii = Kīlauea on Hawaii's Big Island (simge patlayan volkanın kendisi,
  "stays untouched" satırı yok, Diamond Head yok); Washington = Mount St. Helens patlar, "Mount Rainier stands
  untouched far in the distance." (Rainier asla patlamaz, beat'lerde yok); yeni Napoli (Vezüv); Antigua = Volcán de
  Fuego patlar, Volcán de Agua sağlam.
- Hat 1 ateş hortumu: A6 Lizbon pasif, A10 Sintra (Pena Palace).
- Kum fırtınası: G7 Mexico City pasif, G8 Dubai (Burj Khalifa).
- Dolu: "lakeside hotel" / "harbor" geçen aktif kamera yok (yağmur bombası kameraları dolu'ya düşmemiş).
"""
import os
import unittest

for _k, _v in {"KIE_API_KEY": "ci-dummy", "OPENAI_API_KEY": "sk-ci-dummy", "NOTION_SOCIAL_TOKEN": "ci-dummy",
               "NOTION_DB_YOUTUBE_OTOMASYON": "ci-dummy"}.items():
    os.environ.setdefault(_k, _v)

import core.event_structure as es   # noqa: E402,F401
import core.hat1 as h1   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402

RAINIER = "Mount Rainier stands untouched far in the distance."


def _h1_prompts(mod, geo):
    return [p for (g, *_), p in h1.combos(mod) if g == geo]


def _yk_prompts(mod, geo):
    return [p for key, p in yk.combos(mod, fit_only=True) if key[4] == geo]


class TestVolkanHat1(unittest.TestCase):
    def test_hawaii_kilauea(self):
        g = h1.MODES["kul"]["geos"]["V1"]
        self.assertEqual(g["landmark"], "Kīlauea")
        self.assertTrue(g["erupts"])
        self.assertIn("Kīlauea on Hawaii's Big Island", g["text"])
        self.assertEqual(h1.landmark_line("kul", "V1"), "")
        ps = _h1_prompts("kul", "V1")
        self.assertTrue(ps)
        for p in ps:
            self.assertNotIn("Diamond Head", p)
            self.assertNotIn("Kīlauea stays", p)

    def test_washington_st_helens(self):
        g = h1.MODES["kul"]["geos"]["V2"]
        self.assertIn("erupting Mount St. Helens", g["text"])
        self.assertNotIn("Rainier", g["text"])
        self.assertEqual(h1.landmark_line("kul", "V2"), RAINIER)
        for b in h1.MODES["kul"]["beats"].values():
            self.assertNotIn("Rainier", b["text"])
        ps = _h1_prompts("kul", "V2")
        self.assertTrue(ps)
        for p in ps:   # Rainier yalnız birebir satırda (ve K3'te kadrajda), asla patlayan değil
            self.assertIn(RAINIER, p)
            self.assertEqual(p.count("Rainier"), 2 if "the peak of Mount Rainier in view" in p else 1, p)
            self.assertNotRegex(p, r"erupting (?:the )?(?:peak of )?Mount Rainier|Rainier erupt")

    def test_naples(self):
        g = h1.MODES["kul"]["geos"]["V7"]
        self.assertEqual(g["text"], "Naples, with Mount Vesuvius erupting above the city")
        self.assertEqual((g["landmark"], g["region"], g.get("erupts")), ("Mount Vesuvius", "Avrupa", True))
        self.assertIn("V7", h1.geos("kul"))
        self.assertTrue(_h1_prompts("kul", "V7"))

    def test_antigua(self):
        g = h1.MODES["kul"]["geos"]["V4"]
        self.assertIn("erupting Volcán de Fuego", g["text"])
        self.assertIn("Volcán de Agua", g["text"])
        self.assertEqual(h1.landmark_line("kul", "V4"),
                         "The cone of Volcán de Agua stays standing and untouched in the background.")
        for k in h1.cameras("kul"):   # her kamera sığar
            self.assertTrue(h1.fits("kul", "V4", "M_HIT", None, k), k)

    def test_k3_erupting_geo(self):
        for gid in ("V1", "V7"):
            t = h1.camera_text("kul", "K3", gid)
            self.assertNotIn(h1.MODES["kul"]["geos"][gid]["landmark"], t)
            self.assertIn("erupting volcano", t)


class TestLav(unittest.TestCase):
    def test_geos(self):
        m = yk.MODES["lav_patlamasi"]
        self.assertEqual(m["geos"]["G1"]["landmark"], "Kīlauea")
        self.assertIn("Kīlauea on Hawaii's Big Island", m["geos"]["G1"]["text"])
        self.assertIn("erupting Mount St. Helens", m["geos"]["G5"]["text"])
        self.assertEqual(yk.landmark_line("lav_patlamasi", "G5"), RAINIER)
        self.assertIn("erupting Volcán de Fuego", m["geos"]["G7"]["text"])
        self.assertEqual(yk.landmark_line("lav_patlamasi", "G7"), "Volcán de Agua stays untouched.")
        self.assertEqual(m["geos"]["G8"]["text"], "Setting: Naples, with Mount Vesuvius erupting above the city.")
        self.assertEqual(yk.region("lav_patlamasi", "G8"), "Avrupa")
        # eski metinler geos_eski altında (silinmedi)
        self.assertIn("Diamond Head", m["geos_eski"]["G1"]["text"])
        self.assertIn("Rainier", m["geos_eski"]["G5"]["text"])

    def test_prompts(self):
        for gid in ("G1", "G8"):
            self.assertEqual(yk.landmark_line("lav_patlamasi", gid), "")
            for p in _yk_prompts("lav_patlamasi", gid):
                self.assertNotIn("stays untouched", p)
                self.assertNotIn("Diamond Head", p)
        ps = _yk_prompts("lav_patlamasi", "G5")
        self.assertTrue(ps)
        for p in ps:
            self.assertIn(RAINIER, p)
            self.assertEqual(p.count("Rainier"), 2 if "the peak of Mount Rainier;" in p else 1, p)
            self.assertNotRegex(p, r"erupting (?:the )?(?:peak of )?Mount Rainier|Rainier erupt")
        for gid in yk.MODES["lav_patlamasi"]["geos"]:
            for k in yk.MODES["lav_patlamasi"]["cameras"]:
                self.assertTrue(any(key[0] == k and key[4] == gid
                                    for key, _ in yk.combos("lav_patlamasi", fit_only=True)), (k, gid))


class TestAtesSintra(unittest.TestCase):
    def test_sintra(self):
        geos = h1.MODES["ates"]["geos"]
        self.assertNotIn("A6", h1.geos("ates"))
        self.assertIn("25 de Abril Bridge", geos["A6"]["text"])   # pasif, metniyle duruyor
        self.assertEqual(geos["A10"]["text"], "the forested hills of Sintra, Portugal, stone villas among pines, with "
                                              "Pena Palace on the hilltop in the background")
        self.assertEqual(geos["A10"]["landmark"], "Pena Palace")
        self.assertIn("A10", h1.geos("ates"))
        for p in (p for (g, *_), p in h1.combos("ates") if g == "A10"):
            self.assertIn("The Pena Palace stays standing and untouched in the background.", p)


class TestKumDubai(unittest.TestCase):
    def test_dubai(self):
        m = yk.MODES["kum_firtinasi"]
        self.assertIn("G7", m["geos_pasif"])
        self.assertIn("Mexico City", m["geos_pasif"]["G7"]["text"])
        self.assertNotIn("G7", m["geos"])
        self.assertEqual(m["geos"]["G8"]["text"], "Setting: Dubai, low desert neighborhood of sand-colored villas and "
                                                  "SUVs, with the Burj Khalifa in the background.")
        self.assertEqual(m["geos"]["G8"]["landmark"], "Burj Khalifa")
        for p in _yk_prompts("kum_firtinasi", "G8"):
            self.assertIn("The Burj Khalifa stays standing and untouched in the background.", p)


class TestDoluKamera(unittest.TestCase):
    def test_no_lake_cameras(self):
        for k, t in yk.MODES["dolu"]["cameras"].items():
            self.assertNotIn("lakeside hotel", t.lower(), k)
            self.assertNotIn("harbor", t.lower(), k)


if __name__ == "__main__":
    unittest.main()
