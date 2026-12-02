#!/usr/bin/env python3
"""3 Ara 2026, Bahadır: zayıf beat ve araç temizliği (tüm aktif modlar). Ağ yok, Kie/GPT yok.

Madde 2: marina Y2 pasif, Y10 (tekne rıhtıma çarpar) yeni; iskelet türü Y9'dan ayrı, Y10 + tekneli final yasak."""
import logging
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for p in (ROOT, os.path.join(ROOT, "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("KIE_API_KEY", "test")
os.environ.setdefault("OPENAI_API_KEY", "test")
os.environ.setdefault("NOTION_SOCIAL_TOKEN", "test")
os.environ.setdefault("NOTION_DB_YOUTUBE_OTOMASYON", "test")

import core.event_structure as es   # noqa: E402
import core.marina_axes as ma   # noqa: E402
import core.opening_axis as ox   # noqa: E402
from core.skeleton_pipeline import count_range   # noqa: E402

M = es.MARINA_TORNADO
Y10 = "the tornado lifts a moored sailboat out of the water and smashes it down onto the quay"


class _Quiet(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)
        ma._MEMORY.clear()

    def tearDown(self):
        logging.disable(logging.NOTSET)
        ma._MEMORY.clear()


class TestMarina(_Quiet):
    def test_y2_passive_y10_verbatim(self):
        b = es.EVENT_BEATS[M]
        off = es.disabled_beats(M)
        self.assertIn("Y2", b["slice_2"])   # silinmedi
        self.assertIn("Y2", off)
        self.assertEqual(b["slice_2"]["Y10"]["text"], Y10)
        mids = [k for k in b["slice_2"] if k not in off]
        self.assertGreaterEqual(len(mids), 3)
        self.assertIn("Y10", mids)

    def test_y10_type_not_y9(self):
        self.assertEqual(ma.type_of("Y9"), "tekne")
        self.assertNotEqual(ma.type_of("Y10"), ma.type_of("Y9"))
        self.assertIn(ma.type_of("Y10"), ma.BOAT_TYPES)
        self.assertNotEqual(ma.skeleton_key("K2", "A", "Y9", "Z1"), ma.skeleton_key("K2", "A", "Y10", "Z1"))

    def test_y10_never_with_boat_final(self):
        # bugün aktif finallerde tekne yok; kural tekneli final türüne karşı
        self.assertTrue(ma.forbidden("K2|A|tekne-rihtim|tekne"))
        self.assertTrue(ma.forbidden("K3|A|tekne-rihtim|tekne-rihtim"))
        self.assertFalse(ma.forbidden("K2|A|tekne-rihtim|Z1"))
        for env in ma.GEOS:
            for k, o, b2, b3 in ma.candidates(M, None, ma.MARINA_SPOT, env):
                if b2 == "Y10":
                    self.assertNotIn(ma.type_of(b3), ma.BOAT_TYPES)
                    for w in ("boat", "yacht", "sailboat", "vessel"):
                        self.assertNotIn(w, es.EVENT_BEATS[M]["slice_3"][b3]["text"])

    def test_y10_selectable_and_fits(self):
        lo, hi = count_range(M, None)
        n = 0
        for env in ma.GEOS:
            for k, o, b2, b3 in ma.candidates(M, None, ma.MARINA_SPOT, env):
                if b2 != "Y10":
                    continue
                for fg in ("korkuluk", "boş"):
                    frame = {"type": "balkon", "pos_spot": ma.MARINA_SPOT, "fg": fg, "mode": "B", "marina_k": k}
                    for p in (lo, hi):
                        spec = es.build_spec(M, None, ma.MARINA_SPOT, None, b2, b3, None, p, None, None, frame, env,
                                             o, None)
                        for x in es.fallback_candidates(spec):
                            prompt = es.assemble_prompt(spec, x)
                            self.assertLessEqual(len(prompt.split()), 230)
                            self.assertLessEqual(len(prompt), 1400)
                            n += 1
        self.assertGreater(n, 0)

    def test_marina_has_no_vehicle_axis(self):
        self.assertFalse(es.uses_vehicle(M))


if __name__ == "__main__":
    unittest.main()
