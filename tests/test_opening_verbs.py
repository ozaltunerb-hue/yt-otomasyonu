"""16 Ara 2026 (Aşama 2): ilk saniyeden aksiyon, açılış fiili kapısı.

Tüm modların 0-4 sn açılışında yavaş başlangıç kökleri yasak (core/acilis_kapisi.py). Hat 1 / Hit kopyası ve eski
⭐ Hit kalıbı modlarında "uyarı" (açılış değiştirilmez, listelenir), diğer modlarda ve ⭐ Hit kopyası (dev dalga)
modunda "hata". Ağ yok, Kie/GPT/Notion yok.
"""
import logging
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import core.acilis_kapisi as ak   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_simge as ks   # noqa: E402

NEW_DALGA = ("In the very first frame a colossal tidal wave is already crashing over the roofs of {shops} across the "
             "street in {geo} and pouring into the street.")
OLD_DALGA = "A colossal tidal wave rises behind"


class _Quiet(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)

    def tearDown(self):
        logging.disable(logging.NOTSET)


class TestGate(_Quiet):
    def test_banned_roots(self):
        for w in ("rise", "rises", "rising", "build", "builds", "building up", "approach", "approaches",
                  "approaching", "form", "forms", "forming", "begin", "begins", "start", "starts", "gather",
                  "gathers", "slowly"):
            with self.subTest(w=w):
                self.assertTrue(ak.opening_issues(f"The wave {w} over the town."))

    def test_hyphen_compounds_are_not_roots(self):
        for t in ("a street of high-rise offices", "low-rise surf shops", "white high-rises", "a rise-proof wall"):
            with self.subTest(t=t):
                self.assertEqual(ak.opening_issues(t), [])

    def test_opening_of(self):
        self.assertEqual(ak.opening_of("0-4s: A b. C d. 4-9s: E. 9-15s: F."), "A b. C d.")
        self.assertEqual(ak.opening_of("A wave crashes. People run."), "A wave crashes.")

    def test_levels(self):
        self.assertEqual(ak.level("hat1:ates"), ak.HATA)   # 17 Ara gece: şehir kenarı açılışı onaylı (önce UYARI)
        self.assertEqual(ak.level("hat1:dalga"), ak.HATA)
        self.assertEqual(ak.level("yeni:falez"), ak.HATA)
        self.assertEqual(ak.level("dalga24"), ak.HATA)
        self.assertEqual(ak.level("kul_yaklasma"), ak.UYARI)


class TestAllModes(_Quiet):
    def test_error_level_modes_clean(self):
        """"hata" seviyesindeki her aktif modun her birleşiminde açılış temiz."""
        for v in ks.views():
            if ak.level(v["key"]) != ak.HATA:
                continue
            seen = set()
            for _, p in v["prompts"]():
                o = ak.opening_of(p)
                if o in seen:
                    continue
                seen.add(o)
                with self.subTest(mod=v["key"], opening=o[:80]):
                    self.assertEqual(ak.opening_issues(o), [])

    def test_warning_level_listed_not_changed(self):
        """Uyarı seviyesindeki Hat 1 modları: kapıya takılan açılış raporlanır; bugün hiçbiri takılmıyor."""
        flagged = {}
        for v in ks.views():
            if ak.level(v["key"]) != ak.UYARI:
                continue
            for _, p in v["prompts"]():
                o = ak.opening_of(p)
                if ak.opening_issues(o):
                    flagged.setdefault(v["key"], o)
        self.assertEqual(flagged, {}, flagged)


class TestDalgaHat1(_Quiet):
    def test_new_opening_in_template(self):
        t = h1.template("dalga")
        self.assertIn(NEW_DALGA, t)
        self.assertNotIn(OLD_DALGA, t)
        self.assertIn(OLD_DALGA, h1.MODES["dalga"]["hit"])   # hit metni aynen (kayıt)

    def test_every_dalga_prompt_opens_in_action(self):
        for (g, b, v, k), p in h1.combos("dalga"):
            with self.subTest(geo=g, cam=k):
                self.assertTrue(p.startswith("In the very first frame a colossal tidal wave is already crashing over "
                                             "the roofs of "))
                self.assertEqual(ak.opening_issues(ak.opening_of(p)), [])

    def test_issues_catches_bad_opening(self):
        """Dev dalga Hat 1 son denetiminde kapı hata seviyesinde."""
        self.assertIn(ak.HATA, ak.level("hat1:dalga"))

    def test_dalga24_v2_opening(self):
        for _, p in hp.dalga24_v2_combos():
            self.assertNotIn(OLD_DALGA, p)


class TestStyleLine(_Quiet):
    def test_all_hat1_have_real_time_line(self):
        for mod in h1.active_modes():
            t = h1.template(mod).lower()
            with self.subTest(mod=mod):
                if mod == "ates_yandan":   # 22 Ara (4. tur): ates HIT_ATES birebir, genel kalıba uyar; 22 Ara (3. tur): yandan geçiş aynı; 17 Ara gece: "at full speed" insan cümlesinde, stil satırında tekrar yok
                    self.assertIn("real time, never in slow motion.", t)
                    self.assertIn("flee at full speed toward and past the camera", t)
                    continue
                self.assertTrue("real time, never slow motion, people run at full speed" in t
                                or "real time, never in slow motion, people run at full speed" in t)

    def test_line_before_negative_constraint(self):
        for mod in ("orman", "kul", "heyelan"):
            t = h1.template(mod)
            with self.subTest(mod=mod):
                self.assertIn(h1.STYLE_LINE + " No readable signs, text or flags.", t)
        self.assertTrue(h1.template("cadde").endswith(h1.STYLE_LINE))


if __name__ == "__main__":
    unittest.main()
