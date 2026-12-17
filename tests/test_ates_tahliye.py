#!/usr/bin/env python3
"""2 Ara 2026 (7), Bahadır: ateş ailesi iki yeni mod, 🔥 Mahalle tahliyesi (orman) + 🚁 Helikopter tahliyesi.
Metinler birebir, iskelet (K, M, F) son 5, coğrafya son 3, ışık son 1, tek seferlik sabitleme (iptalde kalır), Onay
iskelet satırları, kelime kapısı. Ağ yok, Kie/GPT çağrısı yok."""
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

import core.ates_tahliye as at   # noqa: E402
import core.event_structure as es   # noqa: E402
import core.pool_word_gate as gate   # noqa: E402

CAMERA = ("Handheld footage filmed from {k}, high vantage looking down the street toward the burning forest; slight hand "
          "shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, "
          "no cuts, no person or face close to the camera.")
K = {"K1": "a high balcony across the street", "K2": "a rooftop terrace on the corner of the street",
     "K3": "an upstairs window of a house further down the street"}
L = {"L1": "Orange daylight under a smoke-filled sky.", "L2": "Late afternoon sun through thick smoke.",
     "L3": "Dusk, the sky glowing red."}
STYLE = ("Fire burns only on trees, yards, fences, roofs and cars, never flowing on the asphalt. Thick gray-brown smoke, "
         "real wildfire footage, never CGI, no Hollywood explosions. Everything moves in real time, never in slow "
         "motion, people run at full speed. No readable signs, text or flags.")
G = {
    "G1": "Setting: a California hillside suburb of stucco houses with tile roofs, pines and SUVs, wide street.",
    "G2": ("Setting: a Portuguese village of granite houses with orange roofs among eucalyptus trees, small cars, wide "
           "street."),
    "G3": "Setting: an Australian bush suburb of brick houses with tin roofs among gum trees, utes, wide street.",
    "G4": "Setting: a Greek seaside suburb of white houses among pine trees, scooters and small cars, wide street.",
    "G5": "Setting: a Canadian mountain town of wooden houses among spruce trees, pickup trucks, wide street.",
}
MAHALLE = {
    "opening": ("From the first frame, a wall of flames races out of the burning forest into the backyards of a "
                "residential street, the trees between the houses already burning; a dozen residents flee down the "
                "street, parents carrying children, while cars back out of driveways and speed away."),
    "mids": {"M1": ("A fleeing man trips and falls; right in front of him a burning tree crashes across the sidewalk, "
                    "and he scrambles up and runs on."),
             "M2": "The flames leap onto the roofs of the first houses as a car speeds out through the thick smoke."},
    "finals": {"F1": "The house across the street is fully engulfed and its roof collapses in a burst of sparks.",
               "F2": "The cars parked in the driveways catch fire one after another as the last residents run past.",
               "F3": "A burning power pole falls across the street right behind the last residents fleeing.",
               "F4": ("A propane tank beside a burning house bursts in a short flash of fire and black smoke, and the "
                      "residents nearby duck and run.")},
}
HELI = {
    "opening": ("From the first frame a firefighting helicopter, its refill hose hanging below, flies low over a "
                "hillside neighborhood where flames are reaching the first houses and releases a huge stream of water "
                "from its belly tank onto the burning trees beside them; residents run down the street below and cars "
                "speed away."),
    "mids": {"M1": "Firefighters drag a hose across the street toward a burning house while residents run past them.",
             "M2": ("The wind pushes the flames over a fence and a burning tree crashes into the street behind the "
                    "fleeing residents.")},
    "finals": {"F1": "The water hits the burning roof and a huge cloud of white steam and smoke rises over the house.",
               "F2": ("Despite the water, the flames engulf the house across the street and its roof collapses in a "
                      "burst of sparks."),
               "F3": ("The helicopter makes a second low pass and releases another stream of water onto the burning "
                      "houses across the street.")},
}
WANT = {"mahalle": MAHALLE, "heli": HELI}


def _rec(kind, sk, geo="G1", light="L1", status="✅ Tamamlandı", date="2026-12-02T10:00:00.000+00:00",
         sabitleme=None):
    m = at.MODES[kind]
    axes = {"mod": m["mod"], "surum": "v1", "iskelet": sk, "cografya": geo, "isik": light}
    if sabitleme:
        axes["sabitleme"] = sabitleme
    return {"eksenler": json.dumps({"event": m["event"], "axes": axes}), "status": status, "date": date}


class _Quiet(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)
        for v in at._MEMORY.values():
            v.clear()

    def tearDown(self):
        logging.disable(logging.NOTSET)
        for v in at._MEMORY.values():
            v.clear()


class TestTexts(unittest.TestCase):
    def test_verbatim(self):
        self.assertEqual(at.CAMERA, CAMERA)
        self.assertEqual(at.CAMERAS, K)
        self.assertEqual(at.LIGHTS, L)
        self.assertEqual(at.STYLE, STYLE)
        self.assertEqual({k: v["text"] for k, v in at.GEOS.items()}, G)
        for kind, want in WANT.items():
            m = at.MODES[kind]
            self.assertEqual((m["opening"], m["mids"], m["finals"]), (want["opening"], want["mids"], want["finals"]))
        self.assertEqual(at.MODES["mahalle"]["button"], "🔥 Mahalle tahliyesi")
        self.assertEqual(at.MODES["heli"]["button"], "🚁 Helikopter tahliyesi")
        self.assertEqual((at.MODES["mahalle"]["event"], at.MODES["heli"]["event"]), (es.WILDFIRE, es.HELICOPTER))

    def test_all_combinations_layout_and_limits(self):
        counts = {}
        for kind, want in WANT.items():
            rows = list(at.combos(kind, "v1"))   # 3 Ara (4): heli v1 pasif (config), v2 test_heli_v2.py
            counts[kind] = (len(rows), len(at.skeletons(kind)))
            for (k, m, f, li, g), p in rows:
                with self.subTest(kind=kind, k=k, m=m, f=f, li=li, g=g):
                    exp = (f"0-4s: {want['opening']} 4-9s: {want['mids'][m]} 9-15s: {want['finals'][f]} "
                           f"{CAMERA.format(k=K[k])} {L[li]} {STYLE} {G[g]}")
                    self.assertEqual(p, exp)
                    self.assertLessEqual(len(p.split()), 230)
                    self.assertLessEqual(len(p), 1400)
        self.assertEqual(counts, {"mahalle": (360, 24), "heli": (180, 12)})   # 3 Ara (3): heli F1 pasif
        # 9 Ara (5b): mahalle v1 pasif (config), v2 tests/test_asama5_tahliye.py
        self.assertEqual(max(len(p.split()) for _, p in at.combos("mahalle", "v1")), 221)
        self.assertEqual(max(len(p) for _, p in at.combos("mahalle", "v1")), 1308)
        self.assertEqual(max(len(p.split()) for _, p in at.combos("heli", "v1")), 217)
        self.assertEqual(max(len(p) for _, p in at.combos("heli", "v1")), 1317)

    def test_explosion_and_propane_only_where_allowed(self):
        for kind in at.MODES:
            for (k, m, f, li, g), p in at.combos(kind):
                low = p.lower()
                self.assertEqual(low.count("explosion"), 1)
                self.assertIn("no hollywood explosions", low)
                self.assertEqual("propane" in low, kind == "mahalle" and f == "F4")
                if kind == "heli":
                    for bad in ("lake", "reservoir", "scoop"):
                        self.assertNotIn(bad, low)

    def test_word_gate(self):
        self.assertEqual(gate.scan_tahliye(), {})
        self.assertIn("explosion", gate.mode_term_hits("A big explosion. no Hollywood explosions", "mahalle_tahliye"))
        self.assertIn("propane", gate.mode_term_hits(MAHALLE["finals"]["F4"], "mahalle_tahliye", "F1"))
        self.assertEqual(gate.mode_term_hits(MAHALLE["finals"]["F4"], "mahalle_tahliye", "F4"), [])
        self.assertIn("propane", gate.mode_term_hits(MAHALLE["finals"]["F4"], "heli_tahliye", "F4"))
        self.assertIn("fly", gate.mode_term_hits(HELI["opening"], "mahalle_tahliye"))   # izin yalnız helikopterde
        self.assertEqual(gate.mode_term_hits(HELI["opening"], "heli_tahliye"), [])
        self.assertIn("concrete", gate.mode_term_hits("a concrete wall", "heli_tahliye"))
        # genel kapı ve başka olaylar değişmedi
        self.assertIn("follow", gate.term_hits(CAMERA.format(k=K["K1"]), es.WILDFIRE))
        self.assertNotIn("mahalle_tahliye", gate.EVENT_ALLOWED_PHRASES)


class TestSelection(_Quiet):
    def test_first_pinned_then_skeleton_geo_light_lru(self):
        for kind, pin in (("mahalle", ("M1", "F4")), ("heli", ("M2", "F2"))):
            r = random.Random(3)
            records = []
            picks = []
            for i in range(30):
                tb = at.build_scene(kind, records, rng=r, history_source="notion")["structure"]["ates_tahliye"]
                picks.append(tb)
                records.append(_rec(kind, tb["iskelet"], tb["geo"], tb["light"],
                                    date=f"2026-12-02T10:{i:02d}:00.000+00:00",
                                    sabitleme="+".join(pin) if tb.get("pinned") else None))
            self.assertTrue(picks[0].get("pinned"), kind)
            self.assertEqual((picks[0]["mid"], picks[0]["final"]), pin)
            self.assertIn(f"sabitleme: {'+'.join(pin)} (tek sefer)", picks[0]["lines"])
            for i, tb in enumerate(picks):
                if i:
                    self.assertFalse(tb.get("pinned"))
                    self.assertNotIn("sabitleme", tb["lines"])
                prev = picks[max(0, i - 5):i]
                self.assertNotIn(tb["iskelet"], [p["iskelet"] for p in prev])
                # 17 Ara: 3 aktif coğrafya, "son 3" imkânsız -> son 2 (at.GEO_BLOCK)
                self.assertEqual(at.GEO_BLOCK, 2)
                self.assertNotIn(tb["geo"], [p["geo"] for p in picks[max(0, i - at.GEO_BLOCK):i]])
                if i:
                    self.assertNotEqual(tb["light"], picks[i - 1]["light"])
                self.assertEqual(tb["iskelet"], f"{tb['camera']}|{tb['mid']}|{tb['final']}")

    def test_pin_survives_cancel(self):
        for kind, pin in (("mahalle", ("M1", "F4")), ("heli", ("M2", "F2"))):
            sk = f"K2|{pin[0]}|{pin[1]}"
            cancelled = [_rec(kind, sk, status="❌ İptal")]
            tb = at.build_scene(kind, cancelled, rng=random.Random(1))["structure"]["ates_tahliye"]
            self.assertTrue(tb.get("pinned"))
            self.assertEqual((tb["mid"], tb["final"]), pin)
            self.assertNotEqual(tb["iskelet"], sk)   # iskelet son 5 iptaller dahil
            done = [_rec(kind, sk, sabitleme="+".join(pin))]
            tb = at.build_scene(kind, done, rng=random.Random(1))["structure"]["ates_tahliye"]
            self.assertFalse(tb.get("pinned"))
            # başka modun tamamlanan kaydı sabitlemeyi tüketmez
            other = "heli" if kind == "mahalle" else "mahalle"
            tb = at.build_scene(kind, [_rec(other, "K1|M1|F1")], rng=random.Random(1))["structure"]["ates_tahliye"]
            self.assertTrue(tb.get("pinned"))

    def test_heli_3ara_f1_pasif_and_m2f2_pin(self):
        """3 Ara (3): heli F1 (buhar) hiç seçilmez; eski M1+F1 sabitlemeli ya da sabitlemesiz tamamlanan kayıt
        M2+F2 sabitlemesini tüketmez; yalnız sabitleme M2+F2 taşıyan tamamlanan kayıt tüketir. Mahalle aynen."""
        self.assertNotIn("F1", {sk.split("|")[2] for sk in at.skeletons("heli")})
        self.assertEqual({sk.split("|")[2] for sk in at.skeletons("mahalle")}, {"F1", "F2", "F3", "F4"})
        self.assertEqual(at.MODES["mahalle"]["pin"], ("M1", "F4"))
        old = [_rec("heli", "K1|M1|F1", sabitleme="M1+F1"), _rec("heli", "K3|M2|F3")]
        tb = at.build_scene("heli", old, rng=random.Random(5))["structure"]["ates_tahliye"]
        self.assertTrue(tb.get("pinned"))
        self.assertEqual((tb["mid"], tb["final"]), ("M2", "F2"))
        self.assertIn("sabitleme: M2+F2 (tek sefer)", tb["lines"])
        self.assertTrue(at.pin_pending([_rec("heli", "K1|M2|F2", sabitleme="M2+F2", status="❌ İptal")], "heli"))
        self.assertFalse(at.pin_pending(old + [_rec("heli", "K1|M2|F2", sabitleme="M2+F2")], "heli"))
        # mahalle: sabitlemesiz tamamlanan kayıt da tüketir (değişmedi)
        self.assertFalse(at.pin_pending([_rec("mahalle", "K1|M2|F1")], "mahalle"))
        r = random.Random(9)
        recs = []
        for i in range(40):
            tb = at.build_scene("heli", recs, rng=r)["structure"]["ates_tahliye"]
            self.assertNotEqual(tb["final"], "F1")
            recs.append(_rec("heli", tb["iskelet"], tb["geo"], tb["light"], date=f"2026-12-03T10:{i:02d}:00.000+00:00",
                             sabitleme="M2+F2" if tb.get("pinned") else None))
        self.assertEqual(sum(1 for x in recs if "sabitleme" in x["eksenler"]), 1)
        self.assertNotIn("M1 + F1", at.MODES["heli"]["confirm_desc"])
        self.assertIn("M2 + F2", at.MODES["heli"]["confirm_desc"])

    def test_memory_fallback(self):
        r = random.Random(2)
        a = at.build_scene("heli", None, rng=r)["structure"]["ates_tahliye"]
        b = at.build_scene("heli", None, rng=r)["structure"]["ates_tahliye"]
        self.assertTrue(a.get("pinned"))
        self.assertFalse(b.get("pinned"))
        self.assertNotEqual(a["iskelet"], b["iskelet"])
        self.assertIn("Önceki üretim iskeleti: bilinmiyor", b["lines"])

    def test_compare_lines(self):
        recs = [_rec("mahalle", "K3|M2|F1", date="2026-12-02T09:30:00.000+00:00"),
                _rec("mahalle", "K1|M1|F2", status="❌ İptal")]
        tb = at.build_scene("mahalle", recs, rng=random.Random(4))["structure"]["ates_tahliye"]
        self.assertIn("Önceki üretim iskeleti: K3|M2|F1 (2026-12-02 09:30)", tb["lines"])
        self.assertIn(f"Bu üretim iskeleti: {tb['iskelet']}", tb["lines"])
        tb = at.build_scene("heli", [], rng=random.Random(4))["structure"]["ates_tahliye"]
        self.assertIn("Önceki üretim iskeleti: yok", tb["lines"])

    def test_issues_and_axes(self):
        sc = at.build_scene("mahalle", [], rng=random.Random(7))
        st = sc["structure"]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(at.issues(st, info), [])
        self.assertTrue(at.issues(st, {**info, "prompt": sc["prompt"] + " Huge explosion."}))
        bad = {**st, "ates_tahliye": {**st["ates_tahliye"], "final": "F1"}}
        self.assertTrue(at.issues(bad, info))
        axes = json.loads(sc["axes_json"])
        self.assertEqual(axes["event"], es.WILDFIRE)
        self.assertEqual(axes["axes"]["mod"], "mahalle_tahliye")
        self.assertEqual(axes["axes"]["iskelet"], st["ates_tahliye"]["iskelet"])
        self.assertEqual(axes["axes"]["sabitleme"], "M1+F4")
        self.assertTrue(sc["combo_key"].startswith("fire_disasters|"))


class TestPipeline(_Quiet):
    def test_generate_creative_prompts_no_gpt(self):
        import core.creative_pipeline as cp
        import core.prompt_generator as pg
        for kind, event in (("mahalle", es.WILDFIRE), ("heli", es.HELICOPTER)):
            with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT çağrıldı"))), \
                    patch.object(cp, "record_story_source", lambda entry: None):
                d = asyncio.run(pg.generate_creative_prompts({"domain": "fire_disasters", "event": event,
                                                              "ates_tahliye": kind, "used_combos": [],
                                                              "recent_topics": []}))
            sc = d["scenes"][0]
            st = d["structure"]
            want = at.texts(kind)   # 3 Ara (4): aktif sürüm (heli v2)
            # 17 Ara gece: göz hizası kamerada heli açılışı "run below" -> "run along the street" (at.adapt)
            self.assertTrue(sc["prompt"].startswith(f"0-4s: {at.adapt(kind, want['opening'], st['ates_tahliye']['camera'])} 4-9s: "))
            self.assertIn(want["style"], sc["prompt"])
            self.assertEqual(st["ates_tahliye"]["kind"], kind)
            self.assertEqual(cp.submit_issues(st, {"prompt": sc["prompt"], "story": sc["story"],
                                                   "style_suffix": sc["style_suffix"]}), [])


class TestBot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import bot
        cls.bot = bot

    def test_fire_menu_buttons(self):
        b = self.bot
        di = b.DOMAIN_KEYS.index("fire_disasters")
        rows = [(x.text, x.callback_data) for r in b.event_keyboard(di).inline_keyboard for x in r]
        self.assertIn(("🔥 Mahalle tahliyesi", "uret:mt"), rows)
        self.assertIn(("🚁 Helikopter tahliyesi", "uret:ht"), rows)
        for i, d in enumerate(b.DOMAIN_KEYS):
            if d == "fire_disasters" or not b.domain_active(d):
                continue
            cbs = [x.callback_data for r in b.event_keyboard(i).inline_keyboard for x in r]
            self.assertNotIn("uret:mt", cbs, d)
            self.assertNotIn("uret:ht", cbs, d)

    def test_confirm_and_produce_keyboard(self):
        b = self.bot
        for kind, pin in (("mahalle", "M1 + F4"), ("heli", "M2 + F2")):
            t = b.ates_tahliye_confirm_text(kind, {"mode": b.MODE_TEST, "detail": True, "approval": True})
            self.assertIn(at.MODES[kind]["label"], t)
            self.assertIn(pin, t)
            cbs = [x.callback_data for r in b.ates_tahliye_produce_keyboard(kind).inline_keyboard for x in r]
            self.assertEqual(cbs, [f"uret:{b.ATES_TAHLIYE_CODES[kind]}ok", "uret:x"])
        self.assertIn("göl/su alma sahnesi yok", b.ates_tahliye_confirm_text("heli"))
        self.assertIn("çelik halata asılı su kovası", b.ates_tahliye_confirm_text("heli"))   # 9 Ara (5b): v3


if __name__ == "__main__":
    unittest.main()
