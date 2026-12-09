# 2 Ara 2026, Bahadır: 💧 Baraj v4 = v3 + kamera noktası (K1 v3 noktası, K2 yamaç yolu, K3 nehir kenarı binanın en üst
# katı) + iskelet anahtarı (K, M, F) son 5, coğrafya son 3, ışık son 1; 27 Kas paylaşılan üretim (İsviçre, K1, M2, F3)
# tohum. Kamera cümlesinde yalnız konum ifadesi değişir. v3 config "baraj_surum": "v3" ile bayt bayt aynı.
# Ağ yok: GPT, Kie, Notion sahte.
import json
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_cesitlilik_1ara import (FIXTURES, _DiversityChecks, _Quiet, axes_of, gen, hp, records_of,   # noqa: E402
                                  reset, runs_40, snapshot_hash)

BJ4_FIXTURE = os.path.join(FIXTURES, "baraj_v4_runs_40.json")
BJ4_SHA256 = "f0cf9316193ef7ba5efdb0149db40bd5a3d1c8fb576e3277deb945651e4b5544"
V3_CAMERA = ("Handheld footage shot by a person standing on the rooftop terrace of a house in the town, high vantage "
             "looking toward the dam; slight hand shake, the camera stays fixed on the terrace, never descending, the dam "
             "always visible in the upper half of the frame, a corner of the terrace railing in the foreground; one "
             "continuous shot, no zoom, no cuts.")
CAMERAS = {
    "K2": ("Handheld footage shot by a person standing on a hillside road above the town, looking across the rooftops "
           "toward the dam; slight hand shake, the camera stays fixed at the roadside railing, never descending, the "
           "dam always visible in the upper half of the frame, a corner of the roadside railing in the foreground; one "
           "continuous shot, no zoom, no cuts."),
    "K3": ("Handheld footage shot by a person standing on the top floor of a building beside the river at the edge of "
           "town, looking up the valley toward the dam; slight hand shake, the camera stays fixed at the window frame, "
           "never descending, the dam always visible in the upper half of the frame, a corner of the window frame in "
           "the foreground; one continuous shot, no zoom, no cuts."),
}
LOCKS = ("the camera stays fixed", "never descending", "the dam always visible in the upper half of the frame",
         "one continuous shot, no zoom, no cuts.")
CONFIG = {"domain": "dam_disasters", "event": "Dam wall bursts above a town", "baraj": True}
# 9 Ara 2026 (Aşama 5d): aktif sürüm v5 (tests/test_asama5_baraj.py). Bu dosya v4'ü (config "baraj_surum": "v4")
# bayt bayt kilitler: modül boyunca aktif sürüm v4'e sabitlenir.
_AKTIF = {}


def setUpModule():
    _AKTIF["v"] = hp.BARAJ_AKTIF_SURUM
    hp.BARAJ_AKTIF_SURUM = "v4"


def tearDownModule():
    hp.BARAJ_AKTIF_SURUM = _AKTIF["v"]


class TestBarajV4Texts(unittest.TestCase):
    def test_active(self):
        self.assertEqual(hp.BARAJ_AKTIF_SURUM, "v4")
        self.assertEqual(hp.baraj_surum(), "v4")
        self.assertEqual([hp.baraj_surum(v) for v in ("v2", "v3", "v4")], ["v2", "v3", "v4"])

    def test_k1_is_v3_bytes(self):
        self.assertIn(V3_CAMERA, hp.BARAJ_STYLE)
        self.assertEqual(hp.baraj_v4_style("K1"), hp.BARAJ_STYLE)
        n = 0
        for (g, k, m, f, li), p in hp.baraj_v4_combos():
            if k == "K1":
                n += 1
                self.assertEqual(p, hp.baraj_v3_prompt(g, m, f, li))
        self.assertEqual(n, 144)

    def test_only_location_changes(self):
        for k, cam in CAMERAS.items():
            style = hp.baraj_v4_style(k)
            self.assertEqual(style.replace(cam, V3_CAMERA), hp.BARAJ_STYLE, k)
            for lock in LOCKS:
                self.assertIn(lock, cam)
            for (g, kk, m, f, li), p in hp.baraj_v4_combos():
                if kk != k:
                    continue
                self.assertEqual(p.replace(cam, V3_CAMERA), hp.baraj_v3_prompt(g, m, f, li))
                low = p.lower()
                self.assertNotIn("terrace", low)
                self.assertNotIn("balcony", low)
                self.assertNotIn("high vantage", low)
                self.assertIn("a towering concrete dam fills the upper half of the frame", p.split("4-9s: ")[0])

    def test_limits(self):
        c = list(hp.baraj_v4_combos())
        self.assertEqual(len(c), 432)
        self.assertEqual(len(hp.baraj_v4_skeletons()), 18)
        for _, p in c:
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
        self.assertEqual((max(len(p.split()) for _, p in c), max(len(p) for _, p in c)), (215, 1214))


class TestBarajV4Build(_DiversityChecks, _Quiet):
    CONFIG = CONFIG
    EVENT = "Dam wall bursts above a town"

    def check_blocks(self, seq):
        super().check_blocks(seq)
        self.assertNotEqual(seq[0]["iskelet"], "K1|M2|F3")   # 27 Kas tohumu
        if seq[0].get("cografya_kaynak") != "menü":
            self.assertNotEqual(seq[0]["cografya"], "B1")
        for a in seq:
            self.assertEqual(a["iskelet"], f"{a['kamera']}|{a['orta']}|{a['final']}")
            self.assertEqual(a["surum"], "v4")

    def test_seed_first_run(self):
        for s in range(1, 41):
            reset()
            random.seed(s)
            a = axes_of(gen(CONFIG))
            self.assertNotEqual(a["iskelet"], "K1|M2|F3", s)
            self.assertNotEqual(a["cografya"], "B1", s)

    def test_all_cameras_used(self):
        self.assertEqual({a["kamera"] for a in self.sequence(n=18)}, {"K1", "K2", "K3"})

    def test_issues(self):
        reset()
        random.seed(3)
        d = gen(CONFIG)
        sc = d["scenes"][0]
        tb = d["structure"]["baraj"]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(tb["surum"], "v4")
        self.assertEqual(hp.baraj_issues(d["structure"], info), [])
        self.assertTrue(hp.baraj_issues(d["structure"], {**info, "prompt": info["prompt"] + " fire"}))
        other = {"K1": "K2", "K2": "K3", "K3": "K1"}[tb["camera"]]
        bad = {**d["structure"], "baraj": {**tb, "camera": other}}
        self.assertTrue(hp.baraj_issues(bad, info))
        self.assertIn(f"Kamera noktası: {tb['camera']}", tb["lines"])
        self.assertIn(f"Bu üretim iskeleti: ", tb["lines"])
        self.assertIn("Önceki üretim iskeleti: K1|M2|F3 (2026-11-27)", tb["lines"])   # Notion yok: tohum
        tb2 = {"geo": "B1", "camera": "K2", "mid": "M1", "final": "F1", "light": "L1", "iskelet": "K2|M1|F1"}
        p = hp.baraj_v4_prompt("B1", "K2", "M1", "F1", "L1")
        info2 = {"prompt": p, "story": hp.baraj_v3_story("B1", "M1", "F1"), "style_suffix": hp.baraj_v4_tail("K2", "L1")}
        self.assertEqual(hp.baraj_v4_issues(tb2, info2), [])
        p_bad = p.replace("roadside railing in the foreground", "terrace railing in the foreground")
        self.assertTrue(any("terrace" in x for x in hp.baraj_v4_issues(tb2, {**info2, "prompt": p_bad})))

    def test_compare_lines(self):
        def rec(axes, status="✅ Tamamlandı", date="2026-11-27T09:34:00.000+00:00"):
            return {"status": status, "date": date,
                    "eksenler": json.dumps({"event": hp.BARAJ_EVENT, "axes": {"mod": "baraj", **axes}})}
        self.assertEqual(hp.baraj_v4_compare_lines(None, "K2|M1|F1"),
                         ["Önceki üretim iskeleti: K1|M2|F3 (2026-11-27)", "Bu üretim iskeleti: K2|M1|F1"])
        r = [rec({"surum": "v1", "orta": "M2", "final": "F3"}),
             rec({"surum": "v3", "orta": "M1", "final": "F1"}, status="❌ İptal")]
        self.assertEqual(hp.baraj_v4_compare_lines(r, "K1|M2|F3"),
                         ["Önceki üretim iskeleti: K1|M2|F3 (2026-11-27 09:34)",
                          "⚠️ BENZER İSKELET Bu üretim iskeleti: K1|M2|F3"])
        r.append(rec({"surum": "v4", "orta": "M1", "final": "F2", "iskelet": "K3|M1|F2"}, date="2026-12-03T10:00"))
        self.assertEqual(hp.baraj_v4_compare_lines(r, "K2|M1|F1")[0], "Önceki üretim iskeleti: K3|M1|F2 (2026-12-03 10:00)")

    def test_history_v3_geo_light_counted(self):
        recs = records_of(self.EVENT, [{"mod": "baraj", "surum": "v3", "cografya": g, "isik": "L2",
                                        "iskelet": "K0|S0|F1"} for g in ("B3", "B4", "B5")])
        for s in range(1, 21):
            reset()
            random.seed(s)
            a = axes_of(gen({**CONFIG, "axes_loader": lambda dom: recs}))
            self.assertNotIn(a["cografya"], ("B3", "B4", "B5"))
            self.assertNotEqual(a["isik"], "L2")
            self.assertNotEqual(a["iskelet"], "K1|M2|F3")

    def test_v3_config_bytes(self):
        with open(os.path.join(FIXTURES, "baraj_v3_runs_40.json"), encoding="utf-8") as fh:
            self.assertEqual(runs_40({**CONFIG, "baraj_surum": "v3"}), json.load(fh))

    def test_fixture_lock(self):
        runs = runs_40(CONFIG)
        with open(BJ4_FIXTURE, encoding="utf-8") as fh:
            self.assertEqual(runs, json.load(fh))
        self.assertEqual(snapshot_hash(runs), BJ4_SHA256)

    def test_bot_confirm_text(self):
        import bot
        t = bot.baraj_confirm_text()
        self.assertIn(hp.BARAJ_V4_MODE_LABEL, t)
        self.assertIn(hp.BARAJ_V4_VERSION_LINE, t)
        self.assertIn(hp.BARAJ_V4_CAMERA_MENU_LINE, t)


if __name__ == "__main__":
    unittest.main()
