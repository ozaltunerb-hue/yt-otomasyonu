#!/usr/bin/env python3
"""2 Ara 2026, Bahadır (toplu düzeltme madde 3): 🌋 ⭐ Hit kopyası (kül bulutu) v10. Ağ yok, Kie/GPT çağrısı yok.

v9 metni üzerine yalnız kamera noktası (K1-K3), düzen (S1-S3), final (F1-F3; F2 yalnız S2, F3 yalnız S3), insan
cümlesi, giyim cümlesi ve V7/V8 coğrafyası değişir. İskelet (K, S, F) son 5 (25 Kas + 1 Ara tohumu), coğrafya son 3,
230 kelime / 1400 karakter (aşan V5 + K2|S2|F2 seçilmez). v9 config ile bayt bayt aynı."""
import json
import os
import random
import sys
import unittest
from unittest.mock import patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for p in (ROOT, os.path.join(ROOT, "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("KIE_API_KEY", "test")
os.environ.setdefault("OPENAI_API_KEY", "test")
os.environ.setdefault("NOTION_SOCIAL_TOKEN", "test")
os.environ.setdefault("NOTION_DB_YOUTUBE_OTOMASYON", "test")

import core.event_structure as es   # noqa: E402
import core.hit_prompts as hp   # noqa: E402

PY = es.PYROCLASTIC
K_TEXT = {
    "K1": ("Handheld footage shot by a person standing on a hillside terrace above the village, high vantage looking "
           "down over the village street toward the erupting volcano"),
    "K2": ("Handheld footage shot by a person standing on a rooftop at the entrance of the town, high vantage looking "
           "up the main road toward the erupting volcano"),
    "K3": ("Handheld footage shot by a person standing at a hillside road bend above the town, high vantage looking "
           "across the rooftops toward the erupting volcano"),
}
RAIL = {"K1": "the terrace railing", "K2": "the rooftop railing", "K3": "the roadside railing"}
# 2 Ara (6): devam cümlesi; K1 hit metni aynen, K2/K3'te "on the terrace" yok
FIXED = {"K1": "the camera stays fixed on the terrace", "K2": "the camera stays fixed", "K3": "the camera stays fixed"}
S_TEXT = {"S1": "the far end of the wide main road",
          "S2": "the far side of the wide town square with a white church",
          "S3": "the far end of the wide riverside road with a stone bridge"}
F_TEXT = {"F1": "The cloud sweeps the parked vehicles along and slams into a house.",
          "F2": "The cloud swallows the church tower and slams into the houses around the square.",
          "F3": "The cloud pours over the stone bridge and buries the cars on it."}


def _expected(geo, k, s, f):
    """v9 metninden bağımsız kurulum: talimattaki değişiklikler sırayla."""
    v9 = hp._HKK["template"].format(houses=hp.HIT_KOPYA_KUL_V10_HOUSES[geo],
                                    vehicles=hp.HIT_KOPYA_KUL_V10_VEHICLES[geo]).replace(hp.HIT_KOPYA_KUL_V9_OLD,
                                                                                         hp.HIT_KOPYA_KUL_V9_NEW)
    # 3 Ara 2026 (son küçük düzeltme, madde 3): ilk karede kalabalık + "the volcano's cone"
    return (v9.replace("from the first frame four villagers sprint up the road just below the terrace.",
                       "from the first frame a crowd of villagers sprints toward the camera right below it, big in "
                       "frame.")
            .replace("the volcano's visible cone", "the volcano's cone")
            .replace(S_TEXT["S1"], S_TEXT[s]).replace(F_TEXT["F1"], F_TEXT[f]).replace(K_TEXT["K1"], K_TEXT[k])
            .replace("the terrace railing", RAIL[k])
            .replace("the camera stays fixed on the terrace", FIXED[k])
            .replace("Bystanders wear civilian clothes, no hi-vis PPE; responders wear service uniforms.",
                     "Bystanders wear civilian clothes."))


def _rec(axes, status="✅ Tamamlandı", date="2026-12-01T17:48:00.000+00:00"):
    return {"eksenler": json.dumps({"v": 1, "event": PY, "axes": {"mod": hp.HIT_KOPYA_KUL_MOD, **axes}}),
            "status": status, "date": date}


class TestTexts(unittest.TestCase):
    def test_active(self):
        self.assertEqual(hp.HIT_KOPYA_KUL_AKTIF_SURUM, "v11")   # 3 Ara (4): v11 aktif; v10 config ile (bu dosya v10'u kilitler)
        self.assertEqual(hp.hit_kopya_kul_menu_geos(), ["V2", "V4", "V5", "V6", "V7", "V8"])
        self.assertEqual(hp.hit_kopya_kul_geos(), ["V2", "V4", "V5", "V6"])   # v8/v9 aynen
        self.assertEqual(list(hp.HIT_KOPYA_KUL_HOUSES), ["V1", "V2", "V3", "V4", "V5", "V6"])   # pasif sürümler aynen

    def test_new_geos(self):
        self.assertEqual(hp.HIT_KOPYA_KUL_V10_HOUSES["V7"], "red clay-tiled Javanese houses")
        self.assertEqual(hp.HIT_KOPYA_KUL_V10_VEHICLES["V7"], "motorbikes and small vans")
        self.assertEqual(hp.HIT_KOPYA_KUL_V10_HOUSES["V8"], "white adobe houses")   # 2 Ara (6)
        self.assertEqual(hp.HIT_KOPYA_KUL_V10_VEHICLES["V8"], "old pickups and small trucks")
        for g in ("V2", "V4", "V5", "V6"):
            self.assertEqual(hp.HIT_KOPYA_KUL_V10_HOUSES[g], hp.HIT_KOPYA_KUL_HOUSES[g])
            self.assertEqual(hp.HIT_KOPYA_KUL_V10_VEHICLES[g], hp.HIT_KOPYA_KUL_VEHICLES[g])

    def test_skeletons(self):
        sks = hp.hit_kopya_kul_v10_skeletons()
        self.assertEqual(len(sks), 15)
        for sk in sks:
            k, s, f = sk.split("|")
            self.assertTrue(f == "F1" or (f, s) in (("F2", "S2"), ("F3", "S3")), sk)

    def test_every_combo_exact(self):
        n = 0
        for (g, k, s, f), p in hp.hit_kopya_kul_v10_combos():
            self.assertEqual(p, _expected(g, k, s, f))
            n += 1
        self.assertEqual(n, 90)

    def test_limits_all_fit(self):
        """2 Ara (6): K2/K3'te "on the terrace" çıkınca eski aşan V5 + K2|S2|F2 de sığar (228); 90 kombinasyon.
        3 Ara: kalabalık cümlesi +1 kelime ("visible" çıktı -1 olsa da): V5 + K1|S2|F2 231 kelime, kısaltılmadı
        (Bahadır kararı bekliyor); sığma koruması seçmez."""
        over = [(c, len(p.split())) for c, p in hp.hit_kopya_kul_v10_combos()
                if len(p.split()) > 230 or len(p) > 1400]
        self.assertEqual(over, [(("V5", "K1", "S2", "F2"), 231)])
        self.assertTrue(hp.hit_kopya_kul_v10_fits("V5", "K2|S2|F2"))
        self.assertFalse(hp.hit_kopya_kul_v10_fits("V5", "K1|S2|F2"))
        fits = [len(p.split()) for (g, k, s, f), p in hp.hit_kopya_kul_v10_combos()
                if hp.hit_kopya_kul_v10_fits(g, f"{k}|{s}|{f}")]
        self.assertEqual(len(fits), 89)
        self.assertEqual(max(fits), 230)

    def test_church_and_terrace_counts(self):
        """2 Ara (6): "church" en fazla 2 kez; K2/K3'te "terrace" hiç yok; K1 terası aynen."""
        for (g, k, s, f), p in hp.hit_kopya_kul_v10_combos():
            self.assertLessEqual(p.lower().count("church"), 2, (g, k, s, f))
            if k == "K1":
                self.assertIn("the camera stays fixed on the terrace, tilting", p)
            else:
                self.assertNotIn("terrace", p.lower(), (g, k, s, f))
                self.assertIn("the camera stays fixed, tilting", p)

    def test_v9_config_unchanged(self):
        for g in hp.hit_kopya_kul_geos():
            sc = hp.hit_kopya_kul_build_scene(None, PY, [], None, rng=random.Random(1), geo=g, surum="v9")
            self.assertEqual(sc["prompt"], hp.hit_kopya_kul_prompt(g, "v9"))
            self.assertNotIn("iskelet", json.loads(sc["axes_json"])["axes"])


class TestScene(unittest.TestCase):
    def setUp(self):
        hp._HKK_V10_MEMORY.clear()
        # 3 Ara (4): aktif sürüm v11; bu sınıf v10'u (config "hit_kopya_kul_surum": "v10" ile aynı yol) kilitler
        p = patch.object(hp, "HIT_KOPYA_KUL_AKTIF_SURUM", "v10")
        p.start()
        self.addCleanup(p.stop)

    def test_scene_and_issues(self):
        r = random.Random(7)
        for _ in range(30):
            sc = hp.hit_kopya_kul_build_scene(None, PY, [], None, rng=r)
            tb = sc["structure"]["hit_kopya_kul"]
            self.assertEqual(tb["surum"], "v10")
            self.assertEqual(sc["prompt"], _expected(tb["geo"], tb["camera"], tb["layout"], tb["final"]))
            self.assertEqual(hp.hit_kopya_kul_issues(sc["structure"], {"prompt": sc["prompt"], "story": sc["story"],
                                                                         "style_suffix": sc["style_suffix"]}), [])
            self.assertLessEqual(len(sc["prompt"].split()), 230)
            self.assertIn("Bu üretim iskeleti: ", tb["lines"])

    def test_skeleton_never_recent_five_with_seed(self):
        r = random.Random(2)
        seen = ["K1|S1|F1", "K1|S1|F1"]
        for _ in range(40):
            sc = hp.hit_kopya_kul_build_scene(None, PY, [], None, rng=r)
            sk = sc["structure"]["hit_kopya_kul"]["iskelet"]
            self.assertNotIn(sk, seen[-5:])
            seen.append(sk)

    def test_notion_history_and_geo_three(self):
        recs = [_rec({"surum": "v9", "cografya": "V2"}),
                _rec({"surum": "v10", "iskelet": "K2|S3|F3", "cografya": "V7"}, status="❌ İptal"),
                _rec({"surum": "v10", "iskelet": "K3|S2|F2", "cografya": "V8"})]
        for s in range(30):
            sc = hp.hit_kopya_kul_build_scene(None, PY, [], recs, rng=random.Random(s), history_source="notion")
            tb = sc["structure"]["hit_kopya_kul"]
            self.assertNotIn(tb["iskelet"], ("K1|S1|F1", "K2|S3|F3", "K3|S2|F2"))
            self.assertNotIn(tb["geo"], ("V2", "V7", "V8"))

    def test_menu_geo_fit(self):
        for s in range(30):
            sc = hp.hit_kopya_kul_build_scene(None, PY, [], None, rng=random.Random(s), geo="V5")
            self.assertLessEqual(len(sc["prompt"].split()), 230)

    def test_compare_lines(self):
        recs = [_rec({"surum": "v9", "cografya": "V2"})]
        sc = hp.hit_kopya_kul_build_scene(None, PY, [], recs, rng=random.Random(3), history_source="notion")
        lines = sc["structure"]["hit_kopya_kul"]["lines"]
        self.assertIn("Önceki üretim iskeleti: K1|S1|F1 (2026-12-01 17:48)", lines)
        same = hp.div_compare_lines(recs, PY, hp.HIT_KOPYA_KUL_MOD, "K1|S1|F1", surum_keys={"v9": "K1|S1|F1"})
        self.assertTrue(same[1].startswith("⚠️ BENZER İSKELET Bu üretim iskeleti: K1|S1|F1"))
        diff = hp.div_compare_lines(recs, PY, hp.HIT_KOPYA_KUL_MOD, "K2|S1|F1")
        self.assertEqual(diff[1], "Bu üretim iskeleti: K2|S1|F1")


class TestBot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import bot
        cls.bot = bot

    def test_geo_menu(self):
        kb = self.bot.hit_kopya_kul_geo_keyboard()
        texts = [b.text for row in kb.inline_keyboard for b in row]
        self.assertIn("🇮🇩 Endonezya (Cava)", texts)
        self.assertIn("🇪🇨 Ekvador", texts)
        self.assertEqual(self.bot.parse_hit_kopya_kul_geo("V8"), (True, "V8"))
        self.assertEqual(self.bot.parse_hit_kopya_kul_geo("V1"), (False, None))

    def test_confirm_text(self):
        with patch.object(hp, "HIT_KOPYA_KUL_AKTIF_SURUM", "v10"):   # 3 Ara (4): v11 aktif, v10 metni burada
            t = self.bot.hit_kopya_kul_confirm_text("V7")
        self.assertIn(hp.HIT_KOPYA_KUL_VERSION_LINE_V10, t)
        self.assertIn("V7 🇮🇩 Endonezya (Cava)", t)


if __name__ == "__main__":
    unittest.main()
