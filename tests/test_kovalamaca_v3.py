#!/usr/bin/env python3
"""1 Ara 2026 (6), Bahadır: 🚓 Kovalamaca + Hortum v3 (şehir otoyolu, kuş bakışı). Açılış, kamera, M1-M2, F1-F3,
G1-G3 tamamen yeni, stil eki aynen, ilk v3 üretimi tek sefer M1+F1. Ağ yok, Kie/GPT çağrısı yok."""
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

OPENING = ("Bird's-eye news helicopter footage looking steeply down on a busy city freeway interchange with concrete "
           "overpasses and ramps: a dark sedan weaves at high speed between the heavy traffic, cutting across lanes, "
           "with five police cruisers, lights flashing, chasing close behind, while a huge dark tornado tears through "
           "the edge of the city right beside the interchange.")
CAMERA = ("Filmed from a news helicopter high above, a steep bird's-eye view looking down at about 60 degrees, the "
          "tornado's dark base and lower funnel in frame; slowly tracking the chase, never descending, never tilting "
          "up to the horizon, no zoom, one continuous shot, no news text or logos on screen.")
MIDS = {
    "M1": ("The sedan cuts across three lanes, squeezes between two trucks and swerves down an exit ramp, the police "
           "cruisers pushing through the traffic behind it as the tornado crosses the freeway behind them."),
    "M2": ("The tornado crosses the freeway just ahead, cars brake hard as dust and debris sweep across the lanes, and "
           "the sedan weaves between the stopped cars with the police cruisers right behind."),
}
FINALS = {
    "F1": ("The tornado hits the overpass above the chase and a whole section collapses onto the road just behind the "
           "sedan, while the police cruisers brake hard and stop."),
    "F2": ("The sedan races onto a side street between houses, the tornado tears the roofs off the row of houses beside "
           "it and the sedan disappears into the debris cloud, while the police cruisers brake hard and stop."),
    "F3": ("The tornado tears apart a warehouse beside the frontage road, its metal walls collapse across the road right "
           "in front of the sedan and it crashes into the wreckage, while the police cruisers brake hard and stop."),
}
GEOS = {
    "G1": ("Setting: the edge of Oklahoma City, a freeway interchange with concrete overpasses, office buildings, car "
           "dealerships and suburban houses."),
    "G2": ("Setting: a Dallas-style freeway interchange with stacked concrete overpasses, glass office towers, strip "
           "malls and heavy traffic."),
    "G3": "Setting: a Kansas City-style freeway with overpasses, warehouses, gas stations and suburban neighborhoods.",
}
STYLE = ("Everything moves in real time, never in slow motion, natural daylight under a dark storm sky, real footage, "
         "never CGI, no readable signs, text or flags.")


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


class TestTextsV3(unittest.TestCase):
    def test_active_and_verbatim(self):
        self.assertEqual(hp.KOVALAMACA_AKTIF_SURUM, "v3")
        self.assertEqual(hp.kovalamaca_surum(), "v3")
        self.assertEqual(hp.KOVALAMACA_V3_OPENING, OPENING)
        self.assertEqual(hp.KOVALAMACA_V3_CAMERA, CAMERA)
        self.assertEqual(hp.KOVALAMACA_V3_MIDS, MIDS)
        self.assertEqual(hp.KOVALAMACA_V3_FINALS, FINALS)
        self.assertEqual({k: v["text"] for k, v in hp.KOVALAMACA_V3_GEOS.items()}, GEOS)
        self.assertEqual(hp.KOVALAMACA_V3_GEO_BUTTONS, {"G1": "Oklahoma City", "G2": "Dallas", "G3": "Kansas City"})
        self.assertEqual(hp.KOVALAMACA_STYLE, STYLE)

    def test_v1_v2_texts_kept(self):
        self.assertIn("F3", hp.KOVALAMACA_FINALS)
        self.assertEqual(list(hp.KOVALAMACA_V2_MIDS), ["M1", "M2", "M3"])
        self.assertEqual(hp.kovalamaca_parts("v2")["geos"], hp.KOVALAMACA_GEOS)
        self.assertEqual(hp.kovalamaca_parts("v1")["geos"], hp.KOVALAMACA_GEOS)
        self.assertEqual(len(list(hp.kovalamaca_combos("v1"))), 18)
        self.assertEqual(len(list(hp.kovalamaca_combos("v2"))), 27)

    def test_prompt_layout_and_18_within_limits(self):
        rows = list(hp.kovalamaca_combos("v3"))
        self.assertEqual(len(rows), 18)
        for (g, m, f), p in rows:
            with self.subTest(g=g, m=m, f=f):
                want = f"0-4s: {OPENING} 4-9s: {MIDS[m]} 9-15s: {FINALS[f]} {CAMERA} {STYLE} {GEOS[g]}"
                self.assertEqual(p, want)
                self.assertEqual(join_story_and_style(hp.kovalamaca_story(m, f, "v3"), hp.kovalamaca_tail(g, "v3")),
                                 want)
                self.assertLessEqual(len(p.split()), 230)
                self.assertLessEqual(len(p), 1400)
        longest = max(rows, key=lambda r: (len(r[1].split()), len(r[1])))
        self.assertEqual((longest[0], len(longest[1].split()), len(longest[1])), (("G1", "M1", "F3"), 225, 1381))

    def test_no_real_institution_or_channel_names(self):
        texts = [p for _, p in hp.kovalamaca_combos("v3")]
        texts += [hp.KOVALAMACA_V3_CONFIRM_DESC, hp.KOVALAMACA_V3_CAMERA_LINE, hp.KOVALAMACA_V3_MODE_LABEL,
                  hp.KOVALAMACA_V3_VERSION_LINE, hp.KOVALAMACA_V3_PIN_LINE, hp.KOVALAMACA_V3_CHECK,
                  hp.KOVALAMACA_V3_CAMERA_SHORT, *hp.KOVALAMACA_V3_NAMES.values(),
                  *hp.KOVALAMACA_V3_GEO_BUTTONS.values()]
        for t in texts:
            with self.subTest(t=t[:60]):
                self.assertEqual(hp.kovalamaca_name_hits(t), [])

    def test_word_gate(self):
        self.assertEqual(gate.scan_kovalamaca(), {})
        items = [t for _, _, t in gate.kovalamaca_items()]
        for t in [OPENING, *MIDS.values(), *FINALS.values(), *GEOS.values()]:
            self.assertIn(t, items)
        # izin yalnız bu olayda: başka olayda "concrete" yine takılır
        self.assertIn("concrete", gate.term_hits(GEOS["G1"], "Tornado making landfall"))


class TestPinV3(_Quiet):
    def test_first_v3_production_pinned_then_normal(self):
        r = random.Random(5)
        picks = [hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, rng=r)["structure"]["kovalamaca"]
                 for _ in range(60)]
        self.assertEqual((picks[0]["surum"], picks[0]["mid"], picks[0]["final"], picks[0].get("pinned")),
                         ("v3", "M1", "F1", True))
        self.assertIn("sabitleme: M1+F1 (tek sefer)", picks[0]["lines"])
        for tb in picks[1:]:
            self.assertFalse(tb.get("pinned"))
            self.assertNotIn("sabitleme", tb["lines"])
        for a, b in zip(picks, picks[1:]):
            self.assertNotEqual(a["geo"], b["geo"])
            self.assertNotEqual(a["mid"], b["mid"])
        for a, b, c in zip(picks, picks[1:], picks[2:]):
            self.assertNotIn(c["final"], (a["final"], b["final"]))
        self.assertEqual({tb["mid"] for tb in picks}, {"M1", "M2"})
        self.assertEqual({tb["final"] for tb in picks}, {"F1", "F2", "F3"})

    def test_pin_from_notion_records_and_menu_geo(self):
        old = [_rec(None, "G2", "M1", "F3"), _rec("v2", "G1", "M3", "F4")]   # v1/v2 kayıtları sabitlemeyi bozmaz
        for seed in range(10):
            sc = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, records=old, rng=random.Random(seed), geo="G2")
            tb = sc["structure"]["kovalamaca"]
            self.assertEqual((tb["geo"], tb["geo_source"], tb["mid"], tb["final"]), ("G2", "menü", "M1", "F1"))
            axes = json.loads(sc["axes_json"])["axes"]
            self.assertEqual((axes["surum"], axes["sabitleme"]), ("v3", "M1+F1"))
        done = old + [_rec("v3", "G2", "M1", "F1")]
        for seed in range(15):
            tb = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, records=done,
                                           rng=random.Random(seed))["structure"]["kovalamaca"]
            self.assertFalse(tb.get("pinned"))
            self.assertEqual(tb["mid"], "M2")
            self.assertNotEqual(tb["geo"], "G2")

    def test_cancelled_keeps_pin_with_notion(self):
        """İptal Notion'a yazılmaz: kayıt yoksa sabitleme bir sonrakine kalır."""
        for _ in range(3):
            tb = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, records=[], rng=random.Random(1),
                                           geo="G1")["structure"]["kovalamaca"]
            self.assertEqual((tb["mid"], tb["final"], tb.get("pinned")), ("M1", "F1", True))

    def test_issues_and_lines(self):
        sc = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, rng=random.Random(1), geo="G3")
        tb = sc["structure"]["kovalamaca"]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(hp.kovalamaca_issues(sc["structure"], info), [])
        self.assertTrue(sc["prompt"].startswith("0-4s: " + OPENING))
        self.assertTrue(sc["prompt"].endswith(GEOS["G3"]))
        lines = tb["lines"]
        self.assertNotIn("\n\n", lines)
        self.assertNotIn("None", lines)
        self.assertIn(hp.KOVALAMACA_V3_MODE_LABEL, lines)
        self.assertIn("G3 Kansas City", lines)
        self.assertIn(hp.KOVALAMACA_V3_CHECK, lines)
        bad = sc["prompt"].replace("five police cruisers", "three police cruisers")
        self.assertTrue(hp.kovalamaca_issues(sc["structure"], {**info, "prompt": bad}))

    def test_pipeline_no_gpt(self):
        import core.creative_pipeline as cp
        import core.prompt_generator as pg
        cfg = {"domain": None, "event": hp.KOVALAMACA_EVENT, "kovalamaca": True, "kovalamaca_geo": "G2",
               "used_combos": [], "recent_topics": []}
        with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT çağrıldı"))), \
                patch.object(cp, "record_story_source", lambda entry: None):
            d = asyncio.run(pg.generate_creative_prompts(cfg))
        sc = d["scenes"][0]
        self.assertEqual(cp.submit_issues(d["structure"], {"prompt": sc["prompt"], "story": sc["story"],
                                                           "style_suffix": sc["style_suffix"]}), [])
        self.assertEqual(sc["prompt"], hp.kovalamaca_prompt("G2", "M1", "F1", "v3"))


class TestBotV3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import bot
        cls.bot = bot

    def test_geo_keyboard_v3(self):
        b = self.bot
        texts = [x.text for row in b.kovalamaca_geo_keyboard().inline_keyboard for x in row]
        self.assertEqual(texts[:3], ["G1 Oklahoma City", "G2 Dallas", "G3 Kansas City"])
        self.assertEqual(b.parse_kovalamaca_geo("G3"), (True, "G3"))
        self.assertEqual(b.kovalamaca_geo_text("G2"), "G2 Dallas")

    def test_confirm_text_v3(self):
        b = self.bot
        t = b.kovalamaca_confirm_text({"mode": b.MODE_TEST}, "G2")
        self.assertIn(hp.KOVALAMACA_V3_MODE_LABEL, t)
        self.assertIn(hp.KOVALAMACA_V3_VERSION_LINE, t)
        self.assertIn(hp.KOVALAMACA_V3_CAMERA_LINE, t)
        self.assertIn("M1 + F1", t)
        self.assertNotIn("\n\n", t)
        self.assertEqual(hp.kovalamaca_name_hits(t), [])


if __name__ == "__main__":
    unittest.main()
