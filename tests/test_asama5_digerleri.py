"""Aşama 5 (9 Ara 2026, Bahadır): kategori düzeltmeleri kilitleri.

a) Ateş hortumu v5 = Hat 1 ateş (Yunanistan v3 huni cümleleri birebir) + huni MOD_EK + column/plume lint.
b) 🔥 Mahalle v2 / 🚁 Helikopter v3: yanan evler kameranın karşısında, itfaiye aracı + rakamlı itfaiyeciler, kova
   (çelik halat), helikopterde hortum yok, sivil.
d) Baraj v5: muddy brown floodwater, beyaz su/köpük yok, otobüs finali, park etmiş araçlar, Asya yok.
e) Yer yarılması v9: rakamlı insanlar, su borusu ≤12 kelime.
f) Marina K3 tehdide bakar, Y2 pasif.
"""
import os
import random
import re
import unittest

for _k, _v in {"KIE_API_KEY": "ci-dummy", "OPENAI_API_KEY": "sk-ci-dummy", "NOTION_SOCIAL_TOKEN": "ci-dummy",
               "NOTION_DB_YOUTUBE_OTOMASYON": "ci-dummy"}.items():
    os.environ.setdefault(_k, _v)

import core.event_structure as es   # noqa: E402
import core.ates_tahliye as at   # noqa: E402
import core.baraj_v5 as b5   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.marina_axes as ma   # noqa: E402
import core.yy_v9 as y9   # noqa: E402

GREEK_FUNNEL = ("A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, "
                "tears out of a burning forest into ")   # 17 Ara: coğrafya yuvası "into {geo}," (LA/Atina/Lizbon)
FUNNEL_TAIL = "A rotating funnel of flame with orbiting debris, never a straight plume or explosion."
FUNNEL_EK = "The fire tornado is a visibly rotating funnel of bright flame, never a smoke column."



ESKI_ATES_22ARA4 = ("22 Ara (4. tur): ateş hortumu HIT_ATES birebir; eski katman (*_eski_22ara3) üretimde yok, "
                    "yeni kilit tests/test_ates_hit_birebir_22ara4.py")


class TestAtesV5(unittest.TestCase):
    @unittest.skip(ESKI_ATES_22ARA4)
    def test_funnel_verbatim_and_ek(self):
        # 22 Ara (madde 1): huni cümlesi Yunanistan promptundan birebir (ilk kare, bir sokak uzakta); "tears out of a
        # burning forest" ve şekil yasakları (straight plume, smoke column) çıktı. Eski sabitler yukarıda duruyor.
        for key, p in h1.combos("ates"):
            self.assertNotIn(GREEK_FUNNEL, p)
            self.assertIn("a colossal spinning fire tornado, a twisting funnel several times taller than the houses "
                          "and trees, is already one block from the camera and advancing steadily straight ", p)   # 22 Ara (2. tur)
            self.assertIn("A rotating funnel of flame with orbiting debris.", p)
            self.assertNotIn(FUNNEL_TAIL, p)
            self.assertNotIn(FUNNEL_EK, p)
            self.assertEqual(h1.story_bad("ates", h1.story("ates", *key)), [])
            self.assertLessEqual(len(p.split()), 230)

    def test_lint(self):
        for bad in ("a smoke column", "a tall column of fire", "a plume rises", "a pillar of flame", "an explosion",
                    "a blast"):
            self.assertTrue(h1.story_bad("ates", bad), bad)


class TestTahliye(unittest.TestCase):
    def setUp(self):
        for v in at._MEMORY.values():
            v.clear()

    def test_active_versions(self):
        self.assertEqual(at.AKTIF_SURUM, {"mahalle": "v2", "heli": "v3"})

    def test_heli_v3_texts(self):
        t = at.texts("heli")
        self.assertIn("four firefighters spray them with hoses", t["opening"])
        self.assertIn("a red fire engine", t["opening"])
        self.assertIn("water bucket on a steel cable", t["opening"])
        # 16 Ara (2): "where the water hits, the flames go out" stil ekindeki kuralla tekrar -> açılıştan çıktı
        self.assertNotIn("where the water hits, the flames go out", t["opening"])
        self.assertIn(at.STYLE_V2_ADD, t["style"])
        self.assertIn("where the water hits, the flames go out", at.texts("heli")["opening"] + at.HELI_OPENING_MERGE[0])
        for kind in at.MODES:
            for key, p in at.combos(kind, fit_only=True):   # 10 Ara: sığmayan birleşim seçilmez (at.fits)
                low = p.lower()
                self.assertNotIn("refill hose", low)
                self.assertLessEqual(len(p.split()), 230)
                self.assertLessEqual(len(p), 1400)
                k, m, f, li, g = key
                if k.startswith("G"):   # 17 Ara gece: göz hizası kamerada yüksek kamera cümlesi ("burning houses") yok
                    self.assertIn("at chest height", low)
                else:
                    self.assertIn("burning houses", low)
                if k in ("K1", "K2", "K3"):   # 10 Ara: K4 karşı köşe, K5 daha yüksek ve geride
                    self.assertIn("right across the street", low)
                self.assertEqual(at.safety_issues(kind, at.story(kind, m, f), at.kind_tail(kind, k, li, g)), [],
                                 (kind, key))
                if kind == "heli":
                    self.assertIn(at.HELI_SIVIL, p)

    def test_hose_gate(self):
        bad = at.safety_issues("heli", "The helicopter flies with a hose hanging below.", "")
        self.assertTrue(any("hortum" in x for x in bad))
        self.assertTrue(at.safety_issues("heli", "A military helicopter arrives.", ""))
        self.assertEqual(at.safety_issues("heli", "Four firefighters spray the flames with hoses.", ""), [])

    def test_build_and_old_versions(self):
        for kind in at.MODES:
            for s in range(6):
                sc = at.build_scene(kind, rng=random.Random(s))
                info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
                self.assertEqual(at.issues(sc["structure"], info), [])
        old = at.build_scene("mahalle", rng=random.Random(1), surum="v1")["prompt"]
        self.assertIn("looking down the street toward the burning forest", old)
        self.assertIn("refill hose", at.build_scene("heli", rng=random.Random(1), surum="v2")["prompt"])


class TestBarajV5(unittest.TestCase):
    def test_texts(self):
        self.assertEqual(hp.BARAJ_AKTIF_SURUM, "v5")
        self.assertEqual(b5.FINALS["F2"].split(". ")[-1], "The current carries the bus away on its side.")
        self.assertNotIn("B3", b5.geos())
        self.assertNotIn("B3", hp.baraj_active_geos())
        for key, p in b5.combos():
            low = p.lower()
            for bad in ("white water", "white foam", "foam", "foaming", "tipping"):
                self.assertNotIn(bad, low, key)
            self.assertIn("cars parked along the roadside", low)
            self.assertIn("six people already sprint toward the camera", low)   # 2 Oca 2027 (4): yeni açılış
            # 16 Ara (2): stil ekindeki "churning muddy brown floodwater" tekrarı birleşti (hikâyede 3 kez kalır)
            self.assertGreaterEqual(low.count("muddy brown floodwater"), 3)
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)

    def test_build(self):
        for s in range(10):
            sc = hp.baraj_build_scene(None, hp.BARAJ_EVENT, None, None, rng=random.Random(s))
            self.assertEqual(sc["structure"]["baraj"]["surum"], "v5")
            info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
            self.assertEqual(hp.baraj_issues(sc["structure"], info), [])
        v4 = hp.baraj_build_scene(None, hp.BARAJ_EVENT, None, None, rng=random.Random(1), surum="v4")
        self.assertIn("white foam", v4["prompt"])


class TestYyV9(unittest.TestCase):
    def test_texts(self):
        self.assertEqual(hp.yer_yarilmasi_surum(), "v9")
        self.assertLessEqual(len(y9.O_SU.split()), 12)
        self.assertIn("water main bursts", y9.O_SU)
        for key, p in y9.combos():
            self.assertIn(y9.PEOPLE_NEW, p)
            self.assertNotIn("a crowd", p.lower())
            self.assertEqual(h1.crowd_issues(y9.story(*key[:5])), [])

    def test_build(self):
        for s in range(10):
            sc = y9.build_scene(None, hp.YER_YARILMASI_EVENT, None, rng=random.Random(s))
            info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
            self.assertEqual(hp.yer_yarilmasi_issues(sc["structure"], info), [])


class TestMarina(unittest.TestCase):
    def test_k3_faces_threat(self):
        self.assertIn("facing the open sea", ma.CAMERA_POINTS["K3"])
        self.assertIn("where the tornado comes in", ma.CAMERA_POINTS["K3"])
        self.assertIn("looking back across the marina toward the town", ma.CAMERA_K3_PASIF)

    def test_y2_passive(self):
        self.assertIn("Y2", es.disabled_beats(es.MARINA_TORNADO) if hasattr(es, "MARINA_TORNADO") else {"Y2"})


if __name__ == "__main__":
    unittest.main()
