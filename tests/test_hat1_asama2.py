"""Aşama 2 (9 Ara 2026, Bahadır): coğrafya kuralı. Hat 1 modları (core/hat1.py) ve 🆕 Yeni 6 mod
(core/yeni_kategoriler.py): seçeneklerin en az yarısı ABD, kalanı Avrupa/LatAm, Asya yok; simge yapı yalnız MOD_EK'te
arka planda ("stays standing and untouched"), hiçbir açılış/orta/final cümlesinde hedef olmaz.
"""
import os
import unittest

for _k, _v in {"KIE_API_KEY": "ci-dummy", "OPENAI_API_KEY": "sk-ci-dummy", "NOTION_SOCIAL_TOKEN": "ci-dummy",
               "NOTION_DB_YOUTUBE_OTOMASYON": "ci-dummy"}.items():
    os.environ.setdefault(_k, _v)

import core.event_structure as es   # noqa: E402,F401
import core.hat1 as h1   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402

ASIA = ("Japan", "Japanese", "Indonesia", "Javanese", "Vietnam", "China", "Chinese", "Korea", "India", "Philippin",
        "Thai", "East Asian", "🇯🇵", "🇮🇩", "🇵🇭", "🇨🇳", "🇻🇳", "🇰🇷", "🇮🇳", "🇹🇭")
# Bilinen simge yapılar: beat cümlelerinde asla geçmez (hedef olmaz)
LANDMARKS = ("Statue of Liberty", "Golden Gate", "Space Needle", "Eiffel", "Christ the Redeemer", "Cristo",
             "Obelisco", "red suspension bridge")


class TestYeniGeography(unittest.TestCase):
    def test_regions(self):
        for mod, m in yk.MODES.items():
            rc = yk.region_counts(mod)
            self.assertGreaterEqual(rc["ABD"] * 2, len(m["geos"]), (mod, rc))
            for gid, g in m["geos"].items():
                for a in ASIA:
                    self.assertNotIn(a, g["text"] + g["button"], (mod, gid))

    def test_lav_usa(self):
        self.assertEqual(yk.region_counts("lav_patlamasi"), {"ABD": 3, "Avrupa": 1, "LatAm": 2})
        self.assertEqual(list(yk.MODES["lav_patlamasi"]["geos"]), ["G1", "G2", "G3", "G4", "G5", "G6"])

    def test_landmark_never_beat(self):
        for mod, m in yk.MODES.items():
            beats = [m["opening"], *m["mids"].values(), *m["finals"].values()]
            for b in beats:
                for lm in LANDMARKS:
                    self.assertNotIn(lm.lower(), b.lower(), (mod, lm))
            for gid, g in m["geos"].items():
                if g.get("landmark"):
                    self.assertIn(yk.LANDMARK_LINE.format(landmark=g["landmark"]),
                                  yk.tail(mod, next(iter(m["cameras"])), next(iter(m["lights"])), gid))
        for mod, m in h1.MODES.items():
            for b in m["beats"].values():
                for lm in LANDMARKS:
                    self.assertNotIn(lm.lower(), b["text"].lower(), (mod, lm))

    def test_limits(self):
        for mod in yk.MODES:
            for key, p in yk.combos(mod):
                self.assertLessEqual(len(p.split()), yk.MAX_WORDS, (mod, key))
                self.assertLessEqual(len(p), yk.MAX_CHARS, (mod, key))


if __name__ == "__main__":
    unittest.main()
