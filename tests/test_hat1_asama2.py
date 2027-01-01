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
            # 17 Ara toplu'da köprü ABD 2 / 5 istisnasıydı; 18 Ara Pittsburgh (G13) ile ABD 3 / 6, genel kurala döndü
            self.assertGreaterEqual(rc["ABD"] * 2, len(m["geos"]), (mod, rc))
            for gid, g in m["geos"].items():
                for a in ASIA:
                    self.assertNotIn(a, g["text"] + g["button"], (mod, gid))

    def test_lav_usa(self):
        # 10 Ara: simge yapı zorunlu; G1 Hawaii (Diamond Head), G5 Washington (Mount Rainier), G7 Antigua (Volcán de Agua)
        # aktif, simgesizler pasif (geos_pasif, metniyle)
        # 10 Ara (2): G1 Kīlauea (patlayan), G5 St. Helens patlar + Rainier sağlam, G7 Fuego patlar + Agua sağlam,
        # yeni G8 Napoli (patlayan Vezüv)
        self.assertEqual(yk.region_counts("lav_patlamasi"), {"ABD": 2, "Kanada": 0, "Avrupa": 1, "LatAm": 1,
                                                               "Orta Doğu": 0, "Okyanusya": 0})   # 17 Ara toplu: bölgeler
        self.assertEqual(list(yk.MODES["lav_patlamasi"]["geos"]), ["G1", "G5", "G7", "G8"])
        self.assertEqual(sorted(yk.MODES["lav_patlamasi"]["geos_pasif"]), ["G2", "G3", "G4", "G6"])

    def test_landmark_never_beat(self):
        for mod, m in yk.MODES.items():
            beats = [m["opening"], *m["mids"].values(), *m["finals"].values()]
            for b in beats:
                for lm in LANDMARKS:
                    self.assertNotIn(lm.lower(), b.lower(), (mod, lm))
            for gid, g in m["geos"].items():
                if g.get("landmark"):
                    self.assertIn(yk.landmark_line(mod, gid),   # 10 Ara: sınır için kısa hal (landmark_short)
                                  yk.tail(mod, next(iter(m["cameras"])), next(iter(m["lights"])), gid))
        for mod, m in h1.MODES.items():
            for b in m["beats"].values():
                for lm in LANDMARKS:
                    self.assertNotIn(lm.lower(), b["text"].lower(), (mod, lm))

    def test_limits(self):
        for mod in yk.MODES:
            self.assertTrue(list(yk.combos(mod, fit_only=True)), mod)
            for key, p in yk.combos(mod, fit_only=True):   # 10 Ara: sığmayan birleşim seçilmez (yk.fits)
                self.assertLessEqual(len(p.split()), yk.MAX_WORDS, (mod, key))
                self.assertLessEqual(len(p), yk.MAX_CHARS, (mod, key))


class TestCrowdNumbers(unittest.TestCase):
    """Aşama 3: aktif açılış/orta/final metinlerinde sayısız kalabalık yok, insanlar rakamla."""

    def test_lint_catches(self):
        for bad in ("A crowd runs.", "Crowds flee.", "Dozens of people run.", "Hundreds watch.", "Many people run.",
                    "People sprint away.", "Villagers flee."):
            self.assertTrue(h1.crowd_issues(bad), bad)
        for ok in ("Six people sprint away.", "Eight people run; the fleeing people hide.", "four firefighters"):
            self.assertEqual(h1.crowd_issues(ok), [], ok)

    def test_hat1_stories(self):
        for mod in h1.MODES:
            if h1.MODES[mod].get("hit_birebir"):   # 22 Ara (4. tur): HIT_ATES birebir ("Neighbors" rakamsız, hit'teki gibi)
                continue
            for key, _ in h1.combos(mod):
                s = h1.story(mod, *key)
                if (mod, key[0]) == ("kul", h1.SEATTLE):   # 1 Oca 2027: birebir "a dozen people" sayılı (12)
                    s = s.replace("a dozen people", "twelve people")
                self.assertEqual(h1.crowd_issues(s), [], (mod, key))

    def test_yeni_beats(self):
        for mod, m in yk.MODES.items():
            for s in (m["opening"], *m["mids"].values(), *m["finals"].values()):
                if mod == "falez" and s == m["opening"]:   # 17 Ara toplu: Bahadır'ın birebir tekne cümlesi ("with
                    continue                               # people on their decks"), rakamsız; açık karar raporda
                if mod == "nehir_kopru":   # 23 Ara (5. tur): "a dozen people" sayılı (12)
                    s = s.replace("a dozen people", "twelve people").replace(", no pedestrians", "")   # 6. tur: yaya YOK
                self.assertEqual(h1.crowd_issues(s), [], (mod, s))


if __name__ == "__main__":
    unittest.main()
