#!/usr/bin/env python3
"""1 Ara 2026 (5), Bahadır: 🚓 Kovalamaca + Hortum v2 (yeni açılış + kamera, M3, F4, F3 pasif, tek seferlik M3+F4).
Ağ yok, Kie/GPT çağrısı yok."""
import asyncio
import json
import logging
import os
import random
import sys
import unittest
from unittest.mock import AsyncMock, patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for p in (ROOT, os.path.join(ROOT, "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("KIE_API_KEY", "test")
os.environ.setdefault("OPENAI_API_KEY", "test")
os.environ.setdefault("NOTION_SOCIAL_TOKEN", "test")
os.environ.setdefault("NOTION_DB_YOUTUBE_OTOMASYON", "test")

import core.hit_prompts as hp   # noqa: E402
import core.pool_word_gate as gate   # noqa: E402
from core.creative_engine import join_story_and_style   # noqa: E402

OPENING = ("News helicopter footage from very high above a wide multi-lane highway: a dark sedan clearly leads the "
           "chase, racing down the open lanes with three police cruisers, lights flashing, close behind it, while a "
           "huge dark tornado tears across the plain right beside the highway ahead, filling the right half of the "
           "frame.")
CAMERA = ("Filmed from a news helicopter much higher above, wide angle, the whole stretch of highway and the tornado "
          "in frame; the camera stays high, slowly tracking the chase along the highway, never descending, no zoom, "
          "one continuous shot, no news text or logos on screen.")
M3 = ("The tornado crosses the highway between the sedan and the police cruisers; dust and debris sweep across the "
      "lanes and the cruisers swerve and slow down.")
F4 = ("The sedan skids to a stop at the edge of the debris, the driver jumps out and runs across the field as the "
      "tornado swallows the empty sedan behind him, while the police cruisers brake hard and stop.")
STYLE = ("Everything moves in real time, never in slow motion, natural daylight under a dark storm sky, real footage, "
         "never CGI, no readable signs, text or flags.")
GEOS = {
    "G1": "Setting: an Oklahoma-style highway across flat plains with grain silos, farm buildings and pickup trucks.",
    "G2": "Setting: a Texas suburban highway lined with single-storey brick houses, blank billboard posts and SUVs.",
    "G3": "Setting: a Kansas small-town highway with wooden farmhouses, power lines and pickup trucks.",
}


def _rec(surum, geo, mid, final):
    axes = {"mod": "kovalamaca", "cografya": geo, "orta": mid, "final": final}
    if surum:
        axes["surum"] = surum
    return {"eksenler": json.dumps({"event": hp.KOVALAMACA_EVENT, "axes": axes})}


class _Quiet(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)
        hp._KOVALAMACA_MEMORY.clear()

    def tearDown(self):
        logging.disable(logging.NOTSET)
        hp._KOVALAMACA_MEMORY.clear()


class TestTextsV2(unittest.TestCase):
    def test_active_and_verbatim(self):
        self.assertEqual(hp.KOVALAMACA_AKTIF_SURUM, "v2")
        self.assertEqual(hp.kovalamaca_surum(), "v2")
        self.assertEqual(hp.kovalamaca_surum("v1"), "v1")
        self.assertEqual(hp.KOVALAMACA_V2_OPENING, OPENING)
        self.assertEqual(hp.KOVALAMACA_V2_CAMERA, CAMERA)
        self.assertEqual(hp.KOVALAMACA_M3, M3)
        self.assertEqual(hp.KOVALAMACA_F4, F4)
        self.assertEqual(hp.KOVALAMACA_STYLE, STYLE)
        self.assertEqual({k: v["text"] for k, v in hp.KOVALAMACA_GEOS.items()}, GEOS)

    def test_mids_finals(self):
        self.assertEqual(list(hp.KOVALAMACA_V2_MIDS), ["M1", "M2", "M3"])
        self.assertEqual(list(hp.KOVALAMACA_V2_FINALS), ["F1", "F2", "F4"])
        for k in ("M1", "M2"):
            self.assertEqual(hp.KOVALAMACA_V2_MIDS[k], hp.KOVALAMACA_MIDS[k])
        for k in ("F1", "F2"):
            self.assertEqual(hp.KOVALAMACA_V2_FINALS[k], hp.KOVALAMACA_FINALS[k])
        self.assertIn("F3", hp.KOVALAMACA_FINALS)   # silinmedi, v2'de pasif
        self.assertNotIn("F3", hp.KOVALAMACA_V2_FINALS)
        self.assertEqual(hp.KOVALAMACA_V2_PASIF, ("F3",))

    def test_prompt_layout_and_27_within_limits(self):
        rows = list(hp.kovalamaca_combos("v2"))
        self.assertEqual(len(rows), 27)
        for (g, m, f), p in rows:
            with self.subTest(g=g, m=m, f=f):
                want = (f"0-4s: {OPENING} 4-9s: {hp.KOVALAMACA_V2_MIDS[m]} 9-15s: {hp.KOVALAMACA_V2_FINALS[f]} "
                        f"{CAMERA} {STYLE} {GEOS[g]}")
                self.assertEqual(p, want)
                self.assertEqual(join_story_and_style(hp.kovalamaca_story(m, f, "v2"), hp.kovalamaca_tail(g, "v2")),
                                 want)
                self.assertLessEqual(len(p.split()), 230)
                self.assertLessEqual(len(p), 1400)
        longest = max(rows, key=lambda r: (len(r[1].split()), len(r[1])))
        self.assertEqual((longest[0], len(longest[1].split()), len(longest[1])), (("G1", "M1", "F4"), 209, 1221))

    def test_v1_unchanged(self):
        self.assertEqual(len(list(hp.kovalamaca_combos())), 18)
        self.assertEqual(len(list(hp.kovalamaca_combos("v1"))), 18)
        self.assertNotIn(OPENING, hp.kovalamaca_prompt("G1", "M1", "F3"))

    def test_no_real_institution_or_channel_names(self):
        texts = [p for _, p in hp.kovalamaca_combos("v2")]
        texts += [hp.KOVALAMACA_V2_CONFIRM_DESC, hp.KOVALAMACA_V2_CAMERA_LINE, hp.KOVALAMACA_V2_MODE_LABEL,
                  hp.KOVALAMACA_V2_VERSION_LINE, hp.KOVALAMACA_V2_PIN_LINE, *hp.KOVALAMACA_V2_NAMES.values()]
        for t in texts:
            with self.subTest(t=t[:60]):
                self.assertEqual(hp.kovalamaca_name_hits(t), [])

    def test_word_gate(self):
        self.assertEqual(gate.scan_kovalamaca(), {})
        items = [t for _, _, t in gate.kovalamaca_items()]
        for t in (OPENING, M3, F4):
            self.assertIn(t, items)


class TestPinV2(_Quiet):
    def test_first_v2_production_pinned_then_normal(self):
        """Süreç hafızası: ilk üretim M3+F4, sonrakiler normal tekrar önleme."""
        r = random.Random(5)
        picks = [hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, rng=r)["structure"]["kovalamaca"]
                 for _ in range(60)]
        self.assertEqual((picks[0]["mid"], picks[0]["final"], picks[0].get("pinned")), ("M3", "F4", True))
        self.assertIn(hp.KOVALAMACA_V2_PIN_LINE, picks[0]["lines"])
        for tb in picks[1:]:
            self.assertFalse(tb.get("pinned"))
            self.assertNotIn("sabitleme", tb["lines"])
            self.assertIn(tb["final"], ("F1", "F2", "F4"))
        for a, b in zip(picks, picks[1:]):
            self.assertNotEqual(a["geo"], b["geo"])
            self.assertNotEqual(a["mid"], b["mid"])
        for a, b, c in zip(picks, picks[1:], picks[2:]):
            self.assertNotIn(c["final"], (a["final"], b["final"]))
        self.assertEqual({tb["mid"] for tb in picks}, {"M1", "M2", "M3"})
        self.assertEqual({tb["final"] for tb in picks}, {"F1", "F2", "F4"})

    def test_pin_from_notion_records(self):
        v1 = [_rec(None, "G2", "M1", "F3"), _rec("v1", "G1", "M2", "F1")]
        for seed in range(10):
            sc = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, records=v1, rng=random.Random(seed), geo="G3")
            tb = sc["structure"]["kovalamaca"]
            self.assertEqual((tb["geo"], tb["mid"], tb["final"]), ("G3", "M3", "F4"))
            axes = json.loads(sc["axes_json"])["axes"]
            self.assertEqual((axes["surum"], axes["sabitleme"]), ("v2", "M3+F4"))
            self.assertIn("sabitleme: M3+F4 (tek sefer)", tb["lines"])
        done = v1 + [_rec("v2", "G3", "M3", "F4")]
        for seed in range(15):
            tb = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, records=done,
                                           rng=random.Random(seed))["structure"]["kovalamaca"]
            self.assertFalse(tb.get("pinned"))
            self.assertNotEqual(tb["mid"], "M3")
            self.assertEqual(tb["final"], "F2")   # son 2 final (F1 ... F4) elenir
            self.assertNotEqual(tb["geo"], "G3")

    def test_v1_config_never_pinned(self):
        for seed in range(10):
            hp._KOVALAMACA_MEMORY.clear()
            tb = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, rng=random.Random(seed),
                                           surum="v1")["structure"]["kovalamaca"]
            self.assertFalse(tb.get("pinned"))
            self.assertEqual(tb["surum"], "v1")
            self.assertNotIn("M3", tb["mid"])
            self.assertNotIn("sabitleme", tb["lines"])

    def test_issues_and_lines(self):
        sc = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, rng=random.Random(1))
        tb = sc["structure"]["kovalamaca"]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(hp.kovalamaca_issues(sc["structure"], info), [])
        self.assertTrue(sc["prompt"].startswith("0-4s: " + OPENING))
        self.assertIn(CAMERA, sc["style_suffix"])
        lines = tb["lines"]
        self.assertNotIn("\n\n", lines)
        self.assertNotIn("None", lines)
        self.assertIn(hp.KOVALAMACA_V2_MODE_LABEL, lines)
        bad = sc["prompt"].replace("very high above", "high above")
        self.assertTrue(hp.kovalamaca_issues(sc["structure"], {**info, "prompt": bad}))

    def test_pipeline_no_gpt_v2_and_v1_config(self):
        import core.creative_pipeline as cp
        import core.prompt_generator as pg
        out = {}
        for surum in (None, "v1"):
            hp._KOVALAMACA_MEMORY.clear()
            cfg = {"domain": None, "event": hp.KOVALAMACA_EVENT, "kovalamaca": True, "kovalamaca_geo": "G1",
                   "used_combos": [], "recent_topics": []}
            if surum:
                cfg["kovalamaca_surum"] = surum
            with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT çağrıldı"))), \
                    patch.object(cp, "record_story_source", lambda entry: None):
                d = asyncio.run(pg.generate_creative_prompts(cfg))
            sc = d["scenes"][0]
            self.assertEqual(cp.submit_issues(d["structure"], {"prompt": sc["prompt"], "story": sc["story"],
                                                               "style_suffix": sc["style_suffix"]}), [])
            out[surum] = sc["prompt"]
        self.assertEqual(out[None], hp.kovalamaca_prompt("G1", "M3", "F4", "v2"))
        self.assertTrue(out["v1"].startswith("0-4s: " + hp.KOVALAMACA_OPENING))


class TestBotV2(unittest.TestCase):
    def test_confirm_text_v2(self):
        import bot
        t = bot.kovalamaca_confirm_text({"mode": bot.MODE_TEST}, "G2")
        self.assertIn(hp.KOVALAMACA_V2_MODE_LABEL, t)
        self.assertIn(hp.KOVALAMACA_V2_VERSION_LINE, t)
        self.assertIn(hp.KOVALAMACA_V2_CAMERA_LINE, t)
        self.assertNotIn("\n\n", t)
        self.assertEqual(hp.kovalamaca_name_hits(t), [])


if __name__ == "__main__":
    unittest.main()
