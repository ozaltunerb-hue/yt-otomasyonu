#!/usr/bin/env python3
"""2 Ara 2026, Bahadır (toplu düzeltme madde 5): Onay mesajında iskelet karşılaştırması (yalnız gösterim, prompt aynı).
"Önceki üretim iskeleti: <aynı modun son TAMAMLANAN üretimi + tarih>" ve "Bu üretim iskeleti: <anahtar>"; ikisi aynıysa
ya da 2'den fazla öğe ortaksa başta "⚠️ BENZER İSKELET". Ağ yok, Kie/GPT yok."""
import json
import os
import random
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
import core.hit_prompts as hp   # noqa: E402
import core.marina_axes as ma   # noqa: E402

L = es.LANDFALL


def _rec(mod, iskelet, status="✅ Tamamlandı (Test Modu / YouTube Atlandı)", date="2026-12-01T10:00:00.000+00:00",
         event=L, surum="v1"):
    axes = {"mod": mod, "surum": surum}
    if iskelet:
        axes["iskelet"] = iskelet
    return {"eksenler": json.dumps({"v": 1, "event": event, "axes": axes}), "status": status, "date": date}


class TestCompare(unittest.TestCase):
    def test_same_and_similar(self):
        self.assertEqual(ma.skeleton_compare_lines(("K1|S0|F2", "2026-12-01T10:00"), "K1|S0|F2")[1],
                         "⚠️ BENZER İSKELET Bu üretim iskeleti: K1|S0|F2")
        self.assertEqual(ma.skeleton_compare_lines(("K1|S0|F2", "2026-12-01T10:00"), "K2|S0|F2")[1],
                         "Bu üretim iskeleti: K2|S0|F2")   # 3 öğeden 2'si ortak: uyarı yok
        # marina (4 öğe): 3 ortak = uyarı
        self.assertTrue(ma.skeleton_compare_lines(("K1|A|Y2|Z1", "x"), "K2|A|Y2|Z1")[1].startswith("⚠️ BENZER"))
        self.assertFalse(ma.skeleton_compare_lines(("K1|A|Y2|Z1", "x"), "K2|A|Y8|Z1")[1].startswith("⚠️"))

    def test_prev_line_format(self):
        lines = ma.skeleton_compare_lines(("K1|S0|F2", "2026-12-01T10:05:00.000+00:00"), "K2|S0|F1")
        self.assertEqual(lines[0], "Önceki üretim iskeleti: K1|S0|F2 (2026-12-01 10:05)")

    def test_only_completed_same_mode(self):
        recs = [_rec(hp.HIT_KOPYA_HORTUM_MOD, "K2|S0|F3", date="2026-11-30T09:00"),
                _rec("hortum_yaklasma", "K9|S9|F9", date="2026-11-30T10:00"),
                _rec(hp.HIT_KOPYA_HORTUM_MOD, "K1|S0|F1", status="❌ İptal", date="2026-12-01T09:00"),
                _rec(hp.HIT_KOPYA_HORTUM_MOD, "K1|S0|F2", status="❌ Hata", date="2026-12-01T09:30")]
        self.assertEqual(hp.div_prev_done(recs, L, hp.HIT_KOPYA_HORTUM_MOD), ("K2|S0|F3", "2026-11-30T09:00"))
        self.assertEqual(hp.div_prev_done([], L, hp.HIT_KOPYA_HORTUM_MOD), ("", ""))
        self.assertIsNone(hp.div_prev_done(None, L, hp.HIT_KOPYA_HORTUM_MOD))
        none = hp.div_compare_lines([], L, hp.HIT_KOPYA_HORTUM_MOD, "K1|S0|F1")
        self.assertEqual(none[0], "Önceki üretim iskeleti: yok (bu modda tamamlanan üretim yok)")
        unk = hp.div_compare_lines(None, L, hp.HIT_KOPYA_HORTUM_MOD, "K1|S0|F1")
        self.assertEqual(unk[0], "Önceki üretim iskeleti: bilinmiyor (Notion geçmişi okunamadı)")

    def test_hortum_hit_lines_and_prompt_unchanged(self):
        recs = [_rec(hp.HIT_KOPYA_HORTUM_MOD, "K1|S0|F1")]
        # 3 Ara 2026: aktif v2; bu test v1 kalıbını kilitler (config "hit_kopya_hortum_surum": "v1")
        sc = hp.hit_kopya_hortum_build_scene(None, L, [], recs, rng=random.Random(4), history_source="notion",
                                             surum="v1")
        tb = sc["structure"]["hit_kopya_hortum"]
        self.assertIn("Önceki üretim iskeleti: K1|S0|F1 (2026-12-01 10:00)", tb["lines"])
        self.assertIn(f"Bu üretim iskeleti: {tb['iskelet']}", tb["lines"])
        self.assertEqual(sc["prompt"], hp.hit_kopya_hortum_prompt(tb["geo"], tb["camera"], tb["final"], tb["light"]))
        self.assertNotIn("iskeleti", sc["prompt"])


if __name__ == "__main__":
    unittest.main()
