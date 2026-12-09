#!/usr/bin/env python3
"""3 Ara 2026 (4), Bahadır: 🌋 ⭐ Hit kopyası (kül bulutu) v11 + 🚁 Helikopter tahliyesi v2. Ağ yok, Kie/GPT yok.

Kül v11 (v10 pasif): final düzene bağlı (S1→F1, S2→F2, S3→F3); K2 bakışı düzene göre; iskelet (K, S) son 5 (v10 + v11
kayıtları, 25 Kas + 1 Ara tohumu K1|S1); Onay'da "kişi aralığı: kalabalık" (prompta etkisi yok).
Heli v2 (v1 pasif): açılış + F3 birebir, stil ekinde "no Hollywood explosions." sonrasına su cümlesi; M1, M2, F2 aynen,
F1 pasif. Tüm kombinasyonlar 230 kelime / 1400 karakter içinde (heli en uzun 229 / 1386)."""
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
for k in ("KIE_API_KEY", "OPENAI_API_KEY", "NOTION_SOCIAL_TOKEN", "NOTION_DB_YOUTUBE_OTOMASYON"):
    os.environ.setdefault(k, "test")

import core.ates_tahliye as at   # noqa: E402
import core.event_structure as es   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.pool_word_gate as gate   # noqa: E402
import core.trace_format as tf   # noqa: E402

PY = es.PYROCLASTIC
K2_LOOK = {"S1": "looking up the main road toward the erupting volcano",
           "S2": "looking across the town square toward the erupting volcano",
           "S3": "looking along the riverside road toward the erupting volcano"}
FINAL_OF = {"S1": "F1", "S2": "F2", "S3": "F3"}

HELI_V2_OPENING = ("From the first frame a large red-and-white civilian firefighting helicopter, its refill hose hanging "
                   "below, flies low over a burning hillside neighborhood, releases one short drop of water onto the "
                   "burning trees beside the first houses and pulls away; a crowd of residents runs down the street "
                   "below and cars speed away.")
HELI_V2_F3 = "The helicopter makes a second low pass and drops more water onto the burning houses across the street."
WATER = "Where water lands, flames die into white smoke and never flare up."


def _kul_rec(sk, surum="v11", geo="V2", status="✅ Tamamlandı", date="2026-12-03T10:00:00.000+00:00"):
    axes = {"mod": hp.HIT_KOPYA_KUL_MOD, "surum": surum, "iskelet": sk, "cografya": geo}
    return {"eksenler": json.dumps({"event": PY, "axes": axes}), "status": status, "date": date}


def _heli_rec(sk, surum="v2", sabitleme=None, status="✅ Tamamlandı"):
    axes = {"mod": "heli_tahliye", "surum": surum, "iskelet": sk, "cografya": "G1", "isik": "L1"}
    if sabitleme:
        axes["sabitleme"] = sabitleme
    return {"eksenler": json.dumps({"event": es.HELICOPTER, "axes": axes}), "status": status,
            "date": "2026-12-03T10:00:00.000+00:00"}


class TestKulV11(unittest.TestCase):
    def setUp(self):
        hp._HKK_V11_MEMORY.clear()

    def test_active_and_v10_selectable(self):
        self.assertEqual(hp.HIT_KOPYA_KUL_AKTIF_SURUM, "v11")
        sc = hp.hit_kopya_kul_build_scene(None, PY, [], [], rng=random.Random(1), surum="v10")
        self.assertEqual(sc["structure"]["hit_kopya_kul"]["surum"], "v10")

    def test_every_combo_is_v10_plus_changes(self):
        rows = list(hp.hit_kopya_kul_v11_combos())
        self.assertEqual(len(rows), 54)
        for (g, k, s, f), p in rows:
            with self.subTest(g=g, k=k, s=s):
                self.assertEqual(f, FINAL_OF[s])
                exp = hp.hit_kopya_kul_v10_prompt(g, k, s, f)
                if k == "K2":
                    self.assertEqual(exp.count(K2_LOOK["S1"]), 1)
                    exp = exp.replace(K2_LOOK["S1"], K2_LOOK[s])
                    self.assertIn(K2_LOOK[s], p)
                self.assertEqual(p, exp)
        over = [(key, len(p.split()), len(p)) for key, p in rows if len(p.split()) > 230 or len(p) > 1400]
        self.assertEqual(over, [(("V5", "K1", "S2", "F2"), 231, 1324)])   # v10'dan bilinen; fits koruması seçmez
        self.assertFalse(hp.hit_kopya_kul_v11_fits("V5", "K1|S2|F2"))

    def test_final_bound_to_layout(self):
        self.assertEqual(sorted(hp.hit_kopya_kul_v11_skeletons()),
                         sorted(f"K{i}|S{j}|F{j}" for i in (1, 2, 3) for j in (1, 2, 3)))
        with self.assertRaises(es.StructureError):
            hp.hit_kopya_kul_v11_prompt("V2", "K1", "S2", "F1")

    def test_ks_never_in_last_five_with_seed(self):
        r = random.Random(11)
        recs = []
        seen = ["K1|S1", "K1|S1"]
        for i in range(60):
            sc = hp.hit_kopya_kul_build_scene(None, PY, [], recs, rng=r, history_source="notion")
            tb = sc["structure"]["hit_kopya_kul"]
            ks = "|".join(tb["iskelet"].split("|")[:2])
            self.assertNotIn(ks, seen[-5:], i)
            self.assertEqual(tb["final"], FINAL_OF[tb["layout"]])
            self.assertLessEqual(len(sc["prompt"].split()), 230)
            self.assertLessEqual(len(sc["prompt"]), 1400)
            seen.append(ks)
            recs.append(_kul_rec(tb["iskelet"], geo=tb["geo"], status="❌ İptal" if i % 4 == 0 else "✅ Tamamlandı"))

    def test_seed_blocks_k1_s1_first(self):
        for s in range(30):
            hp._HKK_V11_MEMORY.clear()
            tb = hp.hit_kopya_kul_build_scene(None, PY, [], [], rng=random.Random(s))["structure"]["hit_kopya_kul"]
            self.assertNotEqual(tb["iskelet"][:5], "K1|S1")

    def test_v10_records_count_by_ks(self):
        recs = [_kul_rec("K2|S2|F1", "v10"), _kul_rec("K3|S3|F1", "v10"), _kul_rec("K2|S1|F1", "v10"),
                _kul_rec("K3|S2|F2", "v11")]
        for s in range(30):
            tb = hp.hit_kopya_kul_build_scene(None, PY, [], recs, rng=random.Random(s),
                                              history_source="notion")["structure"]["hit_kopya_kul"]
            self.assertNotIn(tb["iskelet"][:5], {"K1|S1", "K2|S2", "K3|S3", "K2|S1", "K3|S2"})

    def test_issues_and_people_label(self):
        sc = hp.hit_kopya_kul_build_scene(None, PY, [], [], rng=random.Random(3))
        st = sc["structure"]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(hp.hit_kopya_kul_issues(st, info), [])
        tb = st["hit_kopya_kul"]
        wrong = {**tb, "final": "F1" if tb["layout"] != "S1" else "F2"}
        self.assertTrue(hp.hit_kopya_kul_issues({**st, "hit_kopya_kul": wrong}, info))
        self.assertEqual(tf._people_part(sc["trace"]), " · kişi aralığı: kalabalık")
        self.assertNotIn("kalabalık", sc["prompt"])
        old = hp.hit_kopya_kul_build_scene(None, PY, [], [], rng=random.Random(3), surum="v10")
        self.assertEqual(tf._people_part(old["trace"]), " · kişi aralığı: 4-4")
        axes = json.loads(sc["axes_json"])["axes"]
        self.assertEqual((axes["surum"], axes["iskelet"]), ("v11", tb["iskelet"]))

    def test_menu_geo_fit(self):
        for s in range(40):
            sc = hp.hit_kopya_kul_build_scene(None, PY, [], [], rng=random.Random(s), geo="V5")
            self.assertNotEqual(sc["structure"]["hit_kopya_kul"]["iskelet"], "K1|S2|F2")

    def test_confirm_text(self):
        import bot
        t = bot.hit_kopya_kul_confirm_text(None)
        self.assertIn(hp.HIT_KOPYA_KUL_VERSION_LINE_V11, t)
        self.assertIn(hp.HIT_KOPYA_KUL_CONFIRM_DESC_V11, t)


class TestHeliV2(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)
        for v in at._MEMORY.values():
            v.clear()

    def tearDown(self):
        logging.disable(logging.NOTSET)

    def test_texts(self):
        # 9 Ara (5b): aktif mahalle v2 + heli v3; v2 config ile (tests/test_asama5_tahliye.py)
        self.assertEqual(at.AKTIF_SURUM, {"mahalle": "v2", "heli": "v3"})
        v1, v2 = at.texts("heli", "v1"), at.texts("heli", "v2")
        self.assertEqual(v2["opening"], HELI_V2_OPENING)
        self.assertEqual(v2["finals"]["F3"], HELI_V2_F3)
        self.assertEqual({k: v2["mids"][k] for k in ("M1", "M2")}, {k: v1["mids"][k] for k in ("M1", "M2")})
        self.assertEqual(v2["finals"]["F2"], v1["finals"]["F2"])
        self.assertEqual(v2["style"], at.STYLE.replace("no Hollywood explosions.", f"no Hollywood explosions. {WATER}"))
        self.assertEqual(v1["style"], at.STYLE)
        self.assertEqual(at.texts("mahalle")["style"], at.STYLE)

    def test_combos_limits(self):
        rows = list(at.combos("heli", "v2"))
        self.assertEqual(len(rows), 180)
        for (k, m, f, li, g), p in rows:
            self.assertNotEqual(f, "F1")
            self.assertTrue(p.startswith(f"0-4s: {HELI_V2_OPENING} 4-9s: "))
            self.assertIn(f"no Hollywood explosions. {WATER} Everything moves", p)
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
        self.assertEqual(max(len(p.split()) for _, p in rows), 229)
        self.assertEqual(max(len(p) for _, p in rows), 1386)
        self.assertEqual(gate.scan_tahliye(), {})

    def test_scene_history_pin_and_issues(self):
        old = [_heli_rec("K1|M2|F2", "v1", sabitleme="M2+F2"), _heli_rec("K2|M1|F3", "v1")]
        sc = at.build_scene("heli", old, rng=random.Random(4), surum="v2")
        tb = sc["structure"]["ates_tahliye"]
        self.assertEqual(tb["surum"], "v2")
        self.assertFalse(tb.get("pinned"))   # v1'de tamamlanan M2+F2 sabitlemeyi tüketti
        self.assertNotIn(tb["iskelet"], {"K1|M2|F2", "K2|M1|F3"})   # v1 kayıtları iskelet geçmişinde
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(at.issues(sc["structure"], info), [])
        self.assertIn("Sürüm: v2", tb["lines"])
        self.assertEqual(json.loads(sc["axes_json"])["axes"]["surum"], "v2")
        bad = {**sc["structure"], "ates_tahliye": {**tb, "surum": "v1"}}
        self.assertTrue(at.issues(bad, info))
        fresh = at.build_scene("heli", [], rng=random.Random(4), surum="v2")["structure"]["ates_tahliye"]
        self.assertTrue(fresh.get("pinned"))
        self.assertEqual((fresh["mid"], fresh["final"]), ("M2", "F2"))

    def test_v1_config_and_pipeline(self):
        import core.creative_pipeline as cp
        import core.prompt_generator as pg
        for surum, opening in (("v1", at.MODES["heli"]["opening"]), ("v2", HELI_V2_OPENING)):
            cfg = {"domain": "fire_disasters", "event": es.HELICOPTER, "ates_tahliye": "heli", "used_combos": [],
                   "recent_topics": []}
            if surum:
                cfg[at.SURUM_KEY] = surum
            with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT çağrıldı"))), \
                    patch.object(cp, "record_story_source", lambda entry: None):
                d = asyncio.run(pg.generate_creative_prompts(cfg))
            sc = d["scenes"][0]
            self.assertTrue(sc["prompt"].startswith(f"0-4s: {opening} 4-9s: "))
            self.assertEqual(WATER in sc["prompt"], surum == "v2")
            self.assertEqual(cp.submit_issues(d["structure"], {"prompt": sc["prompt"], "story": sc["story"],
                                                               "style_suffix": sc["style_suffix"]}), [])

    def test_confirm_text(self):
        import bot
        t = bot.ates_tahliye_confirm_text("heli")
        self.assertIn("sivil yangın helikopteri", t)
        self.assertIn(at.texts("mahalle")["confirm_desc"], bot.ates_tahliye_confirm_text("mahalle"))


if __name__ == "__main__":
    unittest.main()
