"""3 Ara 2026, Bahadır (son küçük düzeltme): menüden Donduran fırtına, ateş Hit kopyası v4 (M_HIT pasif + kalabalık
açılış), kül Hit kopyası v10 (kalabalık + "the volcano's cone"), marina kişi 6-10 + 6'dan az kapısı + kod yedeği."""
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.environ.setdefault("KIE_API_KEY", "test")
os.environ.setdefault("OPENAI_API_KEY", "test")
os.environ.setdefault("NOTION_SOCIAL_TOKEN", "test")
os.environ.setdefault("NOTION_DB_YOUTUBE_OTOMASYON", "test")

import core.event_structure as es   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.skeleton_pipeline as sk   # noqa: E402

M = es.MARINA_TORNADO
CROWD = "A crowd of people runs off the quay toward the buildings."


def _spec(people):
    spot = next(iter(sk.EVENT_SKELETONS[M]["spots"]))
    b2, b3 = es.allowed_pairs(M, None, spot)[0]
    return es.build_spec(M, None, spot, None, b2, b3, None, people)


def _rules(spec, s1):
    sl = {"slice_1_rest": s1, "slice_2": es.fallback_beat_slice(spec, "slice_2"),
          "slice_3": es.fallback_beat_slice(spec, "slice_3")}
    return {i["rule"] for i in es.slice_issues(spec, sl)}


class TestMarina(unittest.TestCase):
    def test_range_and_fallback(self):
        self.assertEqual(sk.count_range(M, None), (6, 10))
        self.assertEqual(es.FALLBACK_PEOPLE[M], (CROWD,))
        self.assertEqual(len(es.FALLBACK_PEOPLE_RETIRED[M]), 6)   # önceki havuz pasif
        self.assertEqual(es.MIN_PEOPLE_EVENTS, {M: 6})
        for n in range(6, 11):
            self.assertTrue(es.NUMBER_WORDS[n])

    def test_gate_rejects_fewer_than_six(self):
        spec = _spec(8)
        for s1 in ("Eight people run off the quay as three boat owners run toward the buildings.",
                   "Eight people and a few onlookers run from the tornado toward the buildings."):
            self.assertIn("people_min", _rules(spec, s1), s1)
        self.assertNotIn("people_min", _rules(spec, "Eight people run off the quay toward the buildings now."))
        self.assertNotIn("people_min", _rules(spec, "Eight people run from the tornado past two moored yachts."))

    def test_crowd_fallback_passes_count_rule(self):
        for n in (6, 10):
            codes = _rules(_spec(n), CROWD)
            self.assertNotIn("slice_count", codes)
            self.assertNotIn("people_min", codes)

    def test_other_events_untouched(self):
        self.assertEqual(sk.count_range(es.LANDFALL, None), (3, 6))
        self.assertEqual(sk.count_range(es.AVENUE, None), (3, 6))
        self.assertEqual(es.FALLBACK_PEOPLE[es.AVENUE][0], "{N} people sprint for cover from the tornado.")


class TestModes(unittest.TestCase):
    def test_menu(self):
        self.assertFalse(hp.DONMA_MENU_AKTIF)

    def test_ates_v4(self):
        self.assertEqual(hp.hit_kopya_v4_mids(), ["M_AGAC", "M_EV"])
        for _, p in hp.hit_kopya_v4_combos(with_mid=True):
            self.assertIn("A crowd of neighbors flees down the street below as cars speed away past them.", p)
            self.assertNotIn("shoved sideways", p)
        self.assertIn("hit'in kamyoneti pasif", hp.HIT_KOPYA_V4_CONFIRM_DESC)
        # v3 şablonu aynen
        self.assertIn("Neighbors flee down the street below", hp.hit_kopya_prompt("H2"))

    def test_kul_v10(self):
        for _, p in hp.hit_kopya_kul_v10_combos():
            self.assertIn("from the first frame a crowd of villagers sprints toward the camera right below it, big in "
                          "frame.", p)
            self.assertIn("the volcano's cone", p)
            self.assertNotIn("visible cone", p)
            self.assertNotIn("four villagers", p)
        self.assertNotIn("Dört köylü", hp.HIT_KOPYA_KUL_CONFIRM_DESC_V10)
        self.assertIn("Kalabalık ilk kareden kameraya", hp.HIT_KOPYA_KUL_CONFIRM_DESC_V10)


if __name__ == "__main__":
    unittest.main()
