#!/usr/bin/env python3
"""9 Ara 2026, Bahadır: marina paylaşılan videoların kalıcı tekrar önlemesine bağlandı (Aşama 4 ile aynı kural).

Paylaşılmış üretimin (iskelet anahtarı, coğrafya) birleşimi bir daha seçilmez: önce aynı coğrafyada başka iskelet,
yoksa başka coğrafya, hiç aday yoksa seçim aynen (log). "kalici" eski paylaşımlar son-N tekrar önlemesine girmez.
Paylaşım yoksa davranış aynen. Ağ yok, Kie/GPT yok."""
import asyncio
import json
import logging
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

import prompt_snapshot as ps   # noqa: E402
import core.axes_history as ah   # noqa: E402
import core.creative_pipeline as cp   # noqa: E402
import core.event_structure as es   # noqa: E402
import core.marina_axes as ma   # noqa: E402

M = es.MARINA_TORNADO
SPOT = ma.MARINA_SPOT


def _rec(axes, status="✅ Tamamlandı", date="2026-12-01T10:00:00.000+00:00", **flags):
    return {"axes": {k: None for k in ("kamera_noktasi", "acilis", "beats", "kamera", "iskelet", "ortam")} | axes,
            "status": status, "date": date, **flags}


def _raw(axes, shared=False, kalici=False, status="✅ Tamamlandı", date="2026-12-01T10:00:00.000+00:00"):
    return {"eksenler": json.dumps({"event": M, "axes": axes}), "status": status, "date": date, "shared": shared,
            "kalici": kalici}


class _Quiet(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)
        ma._MEMORY.clear()

    def tearDown(self):
        logging.disable(logging.NOTSET)
        ma._MEMORY.clear()


class TestHistory(_Quiet):
    def test_shared_pairs(self):
        full = [_rec({"kamera": "K2", "iskelet": "K2|A|Y8|Z8", "ortam": "G1"}, shared=True),
                _rec({"kamera": "K3", "iskelet": "K3|A|Y8|Z1", "ortam": "G2"}),
                _rec({"kamera": "K1", "iskelet": "K1|A|Y1|Z1", "ortam": "G3"}, status="❌ İptal", shared=True)]
        h = ma.history({"event_full": full})
        self.assertEqual(h["banned"], {("K2|A|Y8|Z8", "G1")})

    def test_kalici_only_permanent(self):
        old = _rec({"kamera": "K3", "iskelet": "K3|A|Y8|Z1", "ortam": "G4"}, shared=True, kalici=True)
        new = _rec({"kamera": "K2", "iskelet": "K2|A|Y8|Z8", "ortam": "G1"})
        h = ma.history({"event_full": [old, new], "event_shared": [old]})
        self.assertNotIn("K3|A|Y8|Z1", h["keys"])
        self.assertNotIn("G4", h["ortam"])
        self.assertNotIn("K3", h["kamera"])
        self.assertIn(("K3|A|Y8|Z1", "G4"), h["banned"])

    def test_event_shared_beyond_last_ten(self):
        recs = [_raw({"kamera": "K2", "iskelet": "K2|A|Y8|Z8", "ortam": "G1"}, shared=True, kalici=True)]
        recs += [_raw({"kamera": "K1", "iskelet": "K1|A|Y1|Z1", "ortam": "G2"}) for _ in range(12)]
        parsed = ah.build_history(recs)
        self.assertEqual(len(ah.event_records(parsed, M)), 10)
        self.assertFalse(any(r["shared"] for r in ah.event_records(parsed, M)))
        h = ma.history({"event_full": ah.event_records(parsed, M), "event_shared": ah.event_shared(parsed, M)})
        self.assertEqual(h["banned"], {("K2|A|Y8|Z8", "G1")})

    def test_no_shared_unchanged(self):
        full = [_rec({"kamera": "K2", "iskelet": "K2|A|Y8|Z8", "ortam": "G1"})]
        h = ma.history({"event_full": full})
        self.assertEqual(h["banned"], set())
        self.assertEqual(h["keys"], ["K1|tekne|Y1|ofis", "K2|A|Y8|Z8"])


class TestResolve(_Quiet):
    def test_banned_never_chosen(self):
        cands = ma.candidates(M, None, SPOT, "G1")
        keys = sorted({ma.skeleton_key(*c) for c in cands})
        banned = {(k, "G1") for k in keys[:-1]}
        for s in range(30):
            c, _ = ma.resolve(M, None, SPOT, "G1", *cands[s % len(cands)], [], random.Random(s), banned=banned)
            self.assertEqual(ma.skeleton_key(*c), keys[-1])

    def test_other_geo_not_affected(self):
        cands = ma.candidates(M, None, SPOT, "G2")
        first = cands[0]
        banned = {(ma.skeleton_key(*first), "G1")}
        c, _ = ma.resolve(M, None, SPOT, "G2", *first, [], random.Random(1), banned=banned)
        self.assertEqual(c, first)

    def test_all_banned_keeps_choice(self):
        cands = ma.candidates(M, None, SPOT, "G1")
        banned = {(ma.skeleton_key(*c), "G1") for c in cands}
        c, _ = ma.resolve(M, None, SPOT, "G1", *cands[0], [], random.Random(1), banned=banned)
        self.assertEqual(c, cands[0])

    def test_geo_switch_when_geo_exhausted(self):
        banned = {(ma.skeleton_key(*c), "G1") for c in ma.candidates(M, None, SPOT, "G1")}
        for s in range(20):
            g = ma.avoid_banned_geo(M, None, SPOT, "G1", [], banned, random.Random(s))
            self.assertIn(g, ("G2", "G3", "G4"))
        self.assertEqual(ma.avoid_banned_geo(M, None, SPOT, "G2", [], banned, random.Random(1)), "G2")


class TestPipeline(_Quiet):
    def _scene(self, seed, records):
        ps.reset_memory()
        ma._MEMORY.clear()
        random.seed(seed)
        return asyncio.run(cp.build_creative_scene(None, M, [], [], ps._fake_gpt, axes_loader=lambda d: records))

    def test_shared_pair_never_again(self):
        base = []
        for s in range(1, 25):
            ax = self._scene(s, base)["structure"]["axes"]
            shared = [_raw({k: ax[k] for k in ("kamera", "iskelet", "ortam", "acilis", "beats")}, shared=True,
                           kalici=True)]
            ax2 = self._scene(s, shared)["structure"]["axes"]
            self.assertNotEqual((ax2["iskelet"], ax2["ortam"]), (ax["iskelet"], ax["ortam"]), s)

    def test_without_shared_identical(self):
        ax = {"kamera": "K2", "iskelet": "K2|A|Y8|Z8", "ortam": "G1", "acilis": "A", "beats": "Y8+Z8"}
        flagged = [_raw(ax)]
        plain = [{k: v for k, v in r.items() if k not in ("shared", "kalici")} for r in flagged]
        for s in range(1, 15):
            a = self._scene(s, flagged)
            b = self._scene(s, plain)
            self.assertEqual(a["prompt"], b["prompt"], s)


if __name__ == "__main__":
    unittest.main()
