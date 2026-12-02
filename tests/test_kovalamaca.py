#!/usr/bin/env python3
"""1 Ara 2026 (3), Bahadır: 🚓 Kovalamaca + Hortum (deneme) + marina küçük düzeltme. Ağ yok, Kie/GPT çağrısı yok.
1 Ara (5): aktif sürüm v2 (tests/test_kovalamaca_v2.py); buradaki sahne testleri v1'i surum="v1" ile kilitler."""
import asyncio
import json
import logging
import os
import random
import re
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

import core.event_structure as es   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.pool_word_gate as gate   # noqa: E402
from core.creative_engine import join_story_and_style   # noqa: E402

OPENING = ("News helicopter footage from high above a wide multi-lane highway: a dark sedan races between the cars with "
           "three police cruisers, lights flashing, right behind it, while a huge dark tornado tears across the plain "
           "just ahead, filling the right half of the frame.")
MIDS = {
    "M1": ("Ahead, the tornado hits a semi-truck on the highway and tips it onto its side across the lanes; the sedan "
           "swerves around it with the police cruisers right behind."),
    "M2": "The tornado rips the whole roof off a farmhouse beside the highway in one piece as the chase races past it.",
}
FINALS = {
    "F1": ("The tornado crosses the highway right in front of the sedan; the sedan disappears into the debris cloud and "
           "is thrown off the road into the field, while the police cruisers brake hard and stop."),
    "F2": ("The tornado hits a gas station beside the highway and its steel canopy collapses onto the sedan as it races "
           "underneath, while the police cruisers brake hard and stop."),
    "F3": ("The tornado tears a roadside warehouse apart, its metal walls collapse across the lanes and the sedan "
           "crashes into the wreckage, while the police cruisers brake hard and stop."),
}
CAMERA = ("Filmed from a news helicopter high above, wide angle; the camera stays high, slowly tracking the chase along "
          "the highway, never descending, no zoom, one continuous shot, no news text or logos on screen.")
STYLE = ("Everything moves in real time, never in slow motion, natural daylight under a dark storm sky, real footage, "
         "never CGI, no readable signs, text or flags.")
GEOS = {
    "G1": "Setting: an Oklahoma-style highway across flat plains with grain silos, farm buildings and pickup trucks.",
    "G2": "Setting: a Texas suburban highway lined with single-storey brick houses, blank billboard posts and SUVs.",
    "G3": "Setting: a Kansas small-town highway with wooden farmhouses, power lines and pickup trucks.",
}


class _Quiet(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)
        hp._KOVALAMACA_MEMORY.clear()

    def tearDown(self):
        logging.disable(logging.NOTSET)
        hp._KOVALAMACA_MEMORY.clear()


class TestTexts(unittest.TestCase):
    def test_texts_verbatim(self):
        self.assertEqual(hp.KOVALAMACA_OPENING, OPENING)
        self.assertEqual(hp.KOVALAMACA_MIDS, MIDS)
        self.assertEqual(hp.KOVALAMACA_FINALS, FINALS)
        self.assertEqual(hp.KOVALAMACA_CAMERA, CAMERA)
        self.assertEqual(hp.KOVALAMACA_STYLE, STYLE)
        self.assertEqual({k: v["text"] for k, v in hp.KOVALAMACA_GEOS.items()}, GEOS)
        self.assertEqual(hp.KOVALAMACA_BUTTON, "🚓 Kovalamaca + Hortum (deneme)")

    def test_prompt_layout(self):
        for g in GEOS:
            for m in MIDS:
                for f in FINALS:
                    with self.subTest(g=g, m=m, f=f):
                        want = f"0-4s: {OPENING} 4-9s: {MIDS[m]} 9-15s: {FINALS[f]} {CAMERA} {STYLE} {GEOS[g]}"
                        self.assertEqual(hp.kovalamaca_prompt(g, m, f), want)
                        self.assertEqual(join_story_and_style(hp.kovalamaca_story(m, f), hp.kovalamaca_tail(g)), want)

    def test_all_18_within_limits(self):
        rows = list(hp.kovalamaca_combos())
        self.assertEqual(len(rows), 18)
        for key, p in rows:
            with self.subTest(key=key):
                self.assertLessEqual(len(p.split()), 230)
                self.assertLessEqual(len(p), 1400)
        longest = max(rows, key=lambda r: (len(r[1].split()), len(r[1])))
        self.assertEqual((longest[0], len(longest[1].split()), len(longest[1])), (("G1", "M1", "F1"), 186, 1100))

    def test_no_real_institution_or_channel_names(self):
        texts = [p for _, p in hp.kovalamaca_combos()] + [hp.KOVALAMACA_CONFIRM_DESC, hp.KOVALAMACA_CHECK,
                                                          hp.KOVALAMACA_CAMERA_LINE, hp.KOVALAMACA_MODE_LABEL,
                                                          hp.KOVALAMACA_VERSION_LINE, hp.KOVALAMACA_BUTTON]
        texts += list(hp.KOVALAMACA_NAMES.values())
        for t in texts:
            with self.subTest(t=t[:60]):
                self.assertEqual(hp.kovalamaca_name_hits(t), [])

    def test_name_detector_catches(self):
        for t, name in (("the Police Department cars", "Police Department"), ("an FBI van", "FBI"),
                        ("county sheriff cruisers", "sheriff"), ("Oklahoma Highway Patrol", "Highway Patrol"),
                        ("a CNN helicopter", "CNN"), ("Fox News footage", "Fox"), ("KFOR live", "KFOR"),
                        ("state troopers", "troopers"), ("News 9 chopper", "News 9")):
            with self.subTest(t=t):
                self.assertIn(name, hp.kovalamaca_name_hits(t))
        self.assertEqual(hp.kovalamaca_name_hits("police cruisers and a news helicopter, abcde, foxglove"), [])


class TestScene(_Quiet):
    def test_build_scene_and_issues(self):
        sc = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, surum="v1", rng=random.Random(3))
        tb = sc["structure"]["kovalamaca"]
        self.assertEqual(sc["prompt"], hp.kovalamaca_prompt(tb["geo"], tb["mid"], tb["final"]))
        self.assertEqual(sc["notion_event"], "Kovalamaca + Hortum")
        self.assertEqual(hp.kovalamaca_issues(sc["structure"], {"prompt": sc["prompt"], "story": sc["story"],
                                                                "style_suffix": sc["style_suffix"]}), [])
        bad = sc["prompt"].replace("police cruisers", "Highway Patrol cruisers")
        issues = hp.kovalamaca_issues(sc["structure"], {"prompt": bad, "story": sc["story"],
                                                        "style_suffix": sc["style_suffix"]})
        self.assertTrue(any("birebir" in i for i in issues))
        self.assertTrue(any("Highway Patrol" in i for i in issues))
        axes = json.loads(sc["axes_json"])["axes"]
        self.assertEqual((axes["mod"], axes["kategori"], axes["olay"]), ("kovalamaca", "Hortum", "Kovalamaca + Hortum"))

    def test_onay_lines_no_blank(self):
        for seed in range(20):
            sc = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, surum="v1", rng=random.Random(seed))
            lines = sc["structure"]["kovalamaca"]["lines"]
            self.assertNotIn("\n\n", lines)
            self.assertTrue(all(x.strip() for x in lines.split("\n")))
            self.assertNotIn("None", lines)

    def test_repeat_rules(self):
        """G son 1, M son 1, F son 2 (süreç hafızası)."""
        r = random.Random(11)
        picks = [hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, surum="v1", rng=r)["structure"]["kovalamaca"]
                 for _ in range(60)]
        for a, b in zip(picks, picks[1:]):
            self.assertNotEqual(a["geo"], b["geo"])
            self.assertNotEqual(a["mid"], b["mid"])
        for a, b, c in zip(picks, picks[1:], picks[2:]):
            self.assertNotIn(c["final"], (a["final"], b["final"]))

    def test_repeat_rules_from_notion_records(self):
        rec = {"eksenler": json.dumps({"event": hp.KOVALAMACA_EVENT,
                                       "axes": {"mod": "kovalamaca", "cografya": "G2", "orta": "M1", "final": "F3"}})}
        rec2 = {"eksenler": json.dumps({"event": hp.KOVALAMACA_EVENT,
                                        "axes": {"mod": "kovalamaca", "cografya": "G1", "orta": "M2", "final": "F1"}})}
        for seed in range(15):
            tb = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, surum="v1", records=[rec, rec2],
                                           rng=random.Random(seed))["structure"]["kovalamaca"]
            self.assertEqual((tb["mid"], tb["final"]), ("M1", "F2"))
            self.assertNotEqual(tb["geo"], "G1")

    def test_menu_geo_kept(self):
        tb = hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, surum="v1", geo="G3")["structure"]["kovalamaca"]
        self.assertEqual((tb["geo"], tb["geo_source"]), ("G3", "menü"))
        with self.assertRaises(es.StructureError):
            hp.kovalamaca_build_scene(None, hp.KOVALAMACA_EVENT, surum="v1", geo="G4")
        with self.assertRaises(es.StructureError):
            hp.kovalamaca_build_scene(None, es.LANDFALL, surum="v1")

    def test_pipeline_no_gpt(self):
        import core.creative_pipeline as cp
        import core.prompt_generator as pg
        with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT çağrıldı"))), \
                patch.object(cp, "record_story_source", lambda entry: None):
            d = asyncio.run(pg.generate_creative_prompts({"domain": None, "event": hp.KOVALAMACA_EVENT,
                                                          "kovalamaca": True, "kovalamaca_geo": "G2",
                                                          "kovalamaca_surum": "v1",   # 1 Ara (6): aktif v3
                                                          "used_combos": [], "recent_topics": []}))
        sc = d["scenes"][0]
        self.assertTrue(sc["prompt"].endswith(GEOS["G2"]))
        self.assertEqual(d["selection"]["notion_event"], "Kovalamaca + Hortum")
        self.assertEqual(cp.submit_issues(d["structure"], {"prompt": sc["prompt"], "story": sc["story"],
                                                           "style_suffix": sc["style_suffix"]}), [])
        story = asyncio.run(cp.rewrite_structured(d["structure"], "test", AsyncMock(side_effect=AssertionError)))
        self.assertEqual(story, sc["story"])


class TestWordGate(unittest.TestCase):
    def test_kovalamaca_texts_pass(self):
        self.assertEqual(gate.scan_kovalamaca(), {})

    def test_allowance_only_this_event(self):
        # 3 Ara 2026 (madde 2): marina Y10 ("lifts a moored sailboat") da birebir talimat, ayrı kayıt
        self.assertEqual(set(gate.EVENT_ALLOWED_PHRASES), {hp.KOVALAMACA_EVENT, es.MARINA_TORNADO})
        self.assertEqual(gate.EVENT_ALLOWED_PHRASES[es.MARINA_TORNADO],
                         ("the tornado lifts a moored sailboat out of the water",))
        self.assertEqual(gate.KOVALAMACA, hp.KOVALAMACA_EVENT)
        self.assertIn("thrown", FINALS["F1"])
        self.assertIn("tips it onto its side", MIDS["M1"])
        v3 = [hp.KOVALAMACA_V3_OPENING] + [g["text"] for g in hp.KOVALAMACA_V3_GEOS.values()]   # 1 Ara (6)
        for phrase in gate.EVENT_ALLOWED_PHRASES[hp.KOVALAMACA_EVENT]:
            self.assertTrue(any(phrase in t for t in list(MIDS.values()) + list(FINALS.values()) + v3), phrase)
        # izin başka olaya taşmaz: yasak kökle birleşen metin diğer olayda takılır, bu olayda izinli kısım silinir
        text = "the van tips it onto its side and flips"
        self.assertIn("flip", gate.term_hits(text, es.MARINA_TORNADO))
        self.assertIn("flip", gate.term_hits(text, hp.KOVALAMACA_EVENT))


class TestBot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import bot
        cls.bot = bot

    def _datas(self, kb):
        return [b.callback_data for row in kb.inline_keyboard for b in row]

    def _texts(self, kb):
        return [b.text for row in kb.inline_keyboard for b in row]

    def test_button_only_in_coastal_tornado(self):
        b = self.bot
        for di, d in enumerate(b.DOMAIN_KEYS):
            if not b.domain_active(d):
                continue
            texts = self._texts(b.event_keyboard(di))
            with self.subTest(d=d):
                # 2 Ara 2026 (madde 1): düğme menüden kalktı (hp.KOVALAMACA_MENU_AKTIF False); açıkken yalnız Kıyı Hortumu
                self.assertNotIn("🚓 Kovalamaca + Hortum (deneme)", texts)
                with patch.object(hp, "KOVALAMACA_MENU_AKTIF", True):
                    texts_on = self._texts(b.event_keyboard(di))
                self.assertEqual("🚓 Kovalamaca + Hortum (deneme)" in texts_on, d == "coastal_tornado_landfall")

    def test_geo_keyboard_and_parse(self):
        b = self.bot
        datas = self._datas(b.kovalamaca_geo_keyboard())
        pre = b.CALLBACK_PREFIX
        self.assertEqual(datas[:4], [f"{pre}kv:G1", f"{pre}kv:G2", f"{pre}kv:G3", f"{pre}kv:r"])
        self.assertEqual(b.parse_kovalamaca_geo("G2"), (True, "G2"))
        self.assertEqual(b.parse_kovalamaca_geo("r"), (True, None))
        self.assertEqual(b.parse_kovalamaca_geo("G9"), (False, None))
        self.assertEqual(self._datas(b.kovalamaca_produce_keyboard("G1"))[0], f"{pre}kvok:G1")

    def test_confirm_text_no_blank_line(self):
        b = self.bot
        for geo in (None, "G1", "G2", "G3"):
            for mode in (b.MODE_TEST, b.MODE_PUBLISH):
                t = b.kovalamaca_confirm_text({"mode": mode, "detail": True, "approval": True}, geo)
                with self.subTest(geo=geo, mode=mode):
                    self.assertNotIn("\n\n", t)
                    self.assertTrue(all(x.strip() for x in t.split("\n")))
                    self.assertIn("🚓 Kovalamaca + Hortum (deneme)", t)

    def test_labels(self):
        b = self.bot
        self.assertEqual(b.selection_label(hp.KOVALAMACA_EVENT), "🚓 Kovalamaca + Hortum (deneme)")
        self.assertEqual(b.CODE_DOMAIN_LABELS[hp.KOVALAMACA_DOMAIN], "🌪️ Kıyı Hortumu")


class TestMarina(unittest.TestCase):
    def test_opening_a(self):
        self.assertEqual(es.EVENT_KEY_VISUAL[es.MARINA_TORNADO],
                         "A violent tornado tears in from the sea onto the marina quay, ripping palms off the ground.")

    def test_z6_passive_z9_active(self):
        beats = es.EVENT_BEATS[es.MARINA_TORNADO]
        off = es.disabled_beats(es.MARINA_TORNADO)
        self.assertIn("Z6", beats["slice_3"])   # silinmedi, pasif
        self.assertIn("Z6", off)
        self.assertEqual(beats["slice_3"]["Z9"]["text"],
                         "the tornado hits the two-storey marina office and its upper floor collapses onto the quay")
        mids = [b for b in beats["slice_2"] if b not in off]
        finals = [b for b in beats["slice_3"] if b not in off]
        self.assertEqual((mids, finals), (["Y9", "Y10", "Y8"], ["Z1", "Z8", "Z9"]))   # 3 Ara: Y2 pasif, Y10
        self.assertGreaterEqual(len(finals), 3)
        self.assertIn(("Y8", "Z9"), beats["excluded_pairs"])   # 1 Ara (4): Y8+Z6 engeli gibi
        self.assertTrue(es.missing_term_groups(beats["slice_3"]["Z9"]["terms"],
                                               "The shop stands dark in the storm."))
        self.assertFalse(es.missing_term_groups(beats["slice_3"]["Z9"]["terms"], beats["slice_3"]["Z9"]["text"]))


if __name__ == "__main__":
    unittest.main()
