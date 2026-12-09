#!/usr/bin/env python3
"""2 Ara 2026, Bahadır (toplu düzeltme madde 2): 🌪️ Hortum marina rıhtımını geçer çeşitliliği. Ağ yok, Kie/GPT yok.

Kamera noktası K1-K3, coğrafya G1-G4 (Setting satırı; eski ortam A/B pasif), iskelet anahtarı (kamera, açılış türü,
orta türü, final türü) son 5 + K1/tekne/ofis yasağı, 22 Kasım tohumu, iptaller sayılmaz, v1 (1 Ara) bayt bayt aynı."""
import hashlib
import json
import logging
import os
import random
import sys
import unittest
from unittest.mock import patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for p in (ROOT, os.path.join(ROOT, "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("KIE_API_KEY", "test")
os.environ.setdefault("OPENAI_API_KEY", "test")
os.environ.setdefault("NOTION_SOCIAL_TOKEN", "test")
os.environ.setdefault("NOTION_DB_YOUTUBE_OTOMASYON", "test")

import prompt_snapshot as ps   # noqa: E402
import core.event_structure as es   # noqa: E402
import core.marina_axes as ma   # noqa: E402
import core.opening_axis as ox   # noqa: E402
from core.skeleton_pipeline import count_range   # noqa: E402
import core.skeleton_pipeline as sk   # noqa: E402  (3 Ara: v1 kilidi için EVENT_COUNT)

M = es.MARINA_TORNADO
SPOT = ma.MARINA_SPOT
# 1 Ara 2026 davranışı (v1), 40 tohum prompt_snapshot özeti (HEAD 9ae880a'da alındı). 3 Ara 2026 (madde 2): beat
# havuzu v1 ile ortak; Y2 pasif + Y10 olunca v1 özeti de değişti (v1 kamera/ortam kalıbı aynen). Önceki özet
# e46eef50a9051004b22af43576cd4843b1d0a8decbe686ab43287ff2012951f5
V1_DIGEST = "012bf35e0feac2df65c4ac9da9cd41e5b05178d44338bb1012aa586fd52d197d"
SETTINGS = {
    "G1": ("Setting: a Mediterranean marina below white stone houses with terracotta roofs, sailing yachts and small "
           "fishing boats."),
    "G2": "Setting: a Caribbean marina lined with colorful wooden houses, palm trees and catamarans.",
    "G3": "Setting: an Australian marina below glass apartment towers, motor yachts and speedboats.",
    "G4": "Setting: a Norwegian harbor marina with red wooden boathouses, white houses and small sailboats.",
}
CAMS = {
    "K1": "a high balcony overlooking the marina",
    "K2": "a rooftop terrace on the opposite corner of the marina, looking across the moored boats toward the quay",
    # 9 Ara 2026 (Aşama 5f): K3 tehdidin geldiği yöne bakar; eski metin ma.CAMERA_K3_PASIF
    "K3": "the top floor of a waterfront building, facing the open sea across the marina where the tornado comes in",
}


class _Quiet(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)
        ma._MEMORY.clear()

    def tearDown(self):
        logging.disable(logging.NOTSET)
        ma._MEMORY.clear()


def _rec(axes, status="✅ Tamamlandı", date="2026-12-01T10:00:00.000+00:00"):
    return {"axes": {k: None for k in ("kamera_noktasi", "acilis", "beats", "kamera", "iskelet", "ortam")} | axes,
            "status": status, "date": date}


class TestTexts(_Quiet):
    def test_texts_verbatim(self):
        self.assertEqual(ma.CAMERA_POINTS, CAMS)
        for g, line in SETTINGS.items():
            self.assertEqual(f"Setting: {ma.GEOS[g]}.", line)

    def test_types_and_key(self):
        self.assertEqual(ma.skeleton_key("K1", "B", "Y1", "Z4"), "K1|tekne|Y1|ofis")
        self.assertEqual(ma.skeleton_key("K2", "A", "Y9", "Z9"), "K2|A|tekne|ofis")
        self.assertTrue(ma.forbidden("K1|tekne|Y2|ofis"))
        self.assertTrue(ma.forbidden("K1|A|tekne|ofis"))
        self.assertFalse(ma.forbidden("K2|A|tekne|ofis"))
        self.assertFalse(ma.forbidden("K1|A|tekne|Z8"))

    def test_skeleton_count(self):
        keys = {ma.skeleton_key(*c) for c in ma.candidates(M, None, SPOT, "G1")}
        self.assertEqual(len(keys), 37)   # 3 kamera × (A: 8 çift + B: 5 çift) − 2 yasak
        for g in ("G2", "G3"):
            self.assertEqual(ma.candidates(M, None, SPOT, g), ma.candidates(M, None, SPOT, "G1"))
        # 2 Ara (6): G4 Norveç + açılış A ("ripping palms") yok; G4'te yalnız B adayları (3 kamera × 5 çift − 1 yasak)
        g4 = ma.candidates(M, None, SPOT, "G4")
        self.assertEqual(g4, [c for c in ma.candidates(M, None, SPOT, "G1") if c[1] != "A"])
        self.assertEqual(len(g4), 14)

    def test_norway_never_opening_a(self):
        """2 Ara (6): G4 + açılış A ilk seçimse açılış değişir; 40 tohumda Norveç promptunda ripping palms yok."""
        rng = random.Random(5)
        for trial in range(200):
            k = rng.choice(list(ma.CAMERA_POINTS))
            got, _ = ma.resolve(M, None, SPOT, "G4", k, "A", "Y2", "Z1", [], rng)
            self.assertNotEqual(got[1], "A")
        for s in range(1, 41):
            p = ps.snapshot_event(M, s)["prompt"]
            if SETTINGS["G4"] in p:
                self.assertNotIn("ripping palms", p)


class TestHistory(_Quiet):
    def test_seed_first_and_cancelled_skipped(self):
        full = [_rec({"kamera_noktasi": SPOT, "acilis": "A", "beats": "Y2+Z1"}, date="2026-11-30T09:00"),
                _rec({"kamera": "K2", "iskelet": "K2|A|tekne|Z8", "ortam": "G3"}, status="❌ İptal",
                     date="2026-12-01T12:00"),
                _rec({"kamera": "K3", "iskelet": "K3|A|Y8|Z1", "ortam": "G1"}, status="❌ İptal",
                     date="2026-12-01T13:00")]
        h = ma.history({"event_full": full})
        self.assertEqual(h["keys"], ["K1|tekne|Y1|ofis", "K1|A|Y2|Z1"])
        self.assertEqual(h["ortam"], [])
        self.assertEqual(h["last_done"], ("K1|A|Y2|Z1", "2026-11-30T09:00"))

    def test_memory_without_notion(self):
        ma.remember({"iskelet": "K2|A|Y8|Z8", "kamera": "K2", "ortam": "G2"})
        h = ma.history({"event": []})
        self.assertEqual(h["keys"], ["K1|tekne|Y1|ofis", "K2|A|Y8|Z8"])
        self.assertEqual(h["source"], "bellek")

    def test_old_hotel_rooftop_record(self):
        h = ma.history({"event_full": [_rec({"kamera_noktasi": None, "acilis": "A", "beats": "Y9+Z8"})]})
        self.assertEqual(h["keys"][-1], "K-otel|A|tekne|Z8")


class TestResolve(_Quiet):
    def test_never_recent_five(self):
        rng = random.Random(3)
        all_c = ma.candidates(M, None, SPOT, "G1")
        for trial in range(300):
            recent = [ma.skeleton_key(*rng.choice(all_c)) for _ in range(5)]
            k, o, b2, b3 = rng.choice(all_c)
            got, _ = ma.resolve(M, None, SPOT, "G1", k, o, b2, b3, recent, rng)
            self.assertIn(got, all_c)
            self.assertNotIn(ma.skeleton_key(*got), recent)
            self.assertFalse(ma.forbidden(ma.skeleton_key(*got)))

    def test_keeps_first_choice_when_free(self):
        # 3 Ara 2026 (madde 2): Y2 pasif, Y10 ile
        got, _ = ma.resolve(M, None, SPOT, "G1", "K2", "A", "Y10", "Z1", ["K1|A|Y10|Z1"], random.Random(1))
        self.assertEqual(got, ("K2", "A", "Y10", "Z1"))

    def test_forbidden_first_choice_changes_camera(self):
        got, _ = ma.resolve(M, None, SPOT, "G1", "K1", "A", "Y9", "Z9", [], random.Random(1))
        self.assertEqual(got[1:], ("A", "Y9", "Z9"))
        self.assertIn(got[0], ("K2", "K3"))

    def test_geo_last_two(self):
        for s in range(50):
            g, gone = ma.choose_geo(["G1", "G3", "G4"], random.Random(s))
            self.assertNotIn(g, ("G3", "G4"))
            self.assertEqual(set(gone), {"G3", "G4"})


class TestPrompts(_Quiet):
    def test_snapshot_seeds(self):
        """40 tohum (geçmiş boş, 22 Kas tohumu): Setting her zaman G, kamera K yeri, kilit cümleleri, sınır."""
        keys = []
        for s in range(1, 41):
            r = ps.snapshot_event(M, s)
            self.assertNotIn("error", r)
            p = r["prompt"]
            self.assertEqual(sum(line in p for line in SETTINGS.values()), 1)
            self.assertEqual(sum(f"filmed on {c}, high vantage;" in p for c in CAMS.values()), 1)
            self.assertNotIn("luxury marina", p)
            self.assertNotIn("marina hotel", p)
            for need in ("the camera stays fixed, tilting only slightly, never descending",
                         "the camera never pans, turns or follows", "one continuous shot, no zoom, no cuts"):
                self.assertIn(need, p)
            self.assertLessEqual(len(p.split()), 190)
            self.assertLessEqual(len(p), 1400)
            keys.append(r["axes"]["beats"])
        self.assertGreater(len(set(keys)), 4)

    def test_all_combinations_fit(self):
        """Tüm (kamera, açılış, çift, coğrafya, ön plan, araç, kişi) kombinasyonlarında kod yedeği sığar."""
        lo, hi = count_range(M, None)
        # 3 Ara 2026 (madde 2): Y2 pasif, havuzda araçlı öğe yok (araç ekseni yok)
        veh = [v for v, _ in es.event_vehicles(M, None)] if es.uses_vehicle(M) else [None]
        n, longest = 0, 0
        for k, o, b2, b3 in ma.candidates(M, None, SPOT, "G1"):
            for g in ma.GEOS:
                for fg in ("korkuluk", "boş"):
                    frame = {"type": "balkon", "pos_spot": SPOT, "fg": fg, "mode": "B", "marina_k": k}
                    for v in veh:
                        if v is not None and v in es.clashing_vehicles(M, None, b2, b3, ox.text(M, o)):
                            continue
                        for p in (lo, hi):
                            spec = es.build_spec(M, None, SPOT, None, b2, b3, v, p, None, None, frame, g, o, None)
                            c = es.fallback_candidates(spec)
                            self.assertTrue(c, (k, o, b2, b3, g, fg, v, p))
                            longest = max([longest] + [len(es.assemble_prompt(spec, x).split()) for x in c])
                            self.assertLessEqual(len(spec["suffix"].split()) + 75 + 3, ma.MAX_WORDS)
                            n += 1
        # 3 Ara (madde 2): Y10 ile 174 (tavan 190). 3 Ara (son küçük düzeltme, madde 4): kod yedeği kalabalık
        # cümlesi (10 kelime) ile 176
        self.assertLessEqual(longest, 176)
        self.assertGreater(n, 500)   # 3 Ara (madde 2): araç ekseni yok (önceki > 1000, 4 araç)

    def test_v1_config_byte_identical(self):
        # 3 Ara 2026 (son küçük düzeltme, madde 4): kişi aralığı 6-10 ve kod yedeği insan cümlesi marinanın her
        # sürümünde ortak; v1 kilidi bunlar ve 6'dan az kapısı önceki hâline döndürülünce bayt bayt aynı
        with patch.object(ma, "MARINA_SURUM", "v1"), \
                patch.dict(sk.EVENT_COUNT, {M: (3, 6)}), \
                patch.dict(es.FALLBACK_PEOPLE, {M: es.FALLBACK_PEOPLE_RETIRED[M]}), \
                patch.dict(es.MIN_PEOPLE_EVENTS, clear=True):
            snap = {str(s): ps.snapshot_event(M, s) for s in range(1, 41)}
            self.assertEqual(es.max_prompt_words(M), 175)
        digest = hashlib.sha256(json.dumps(snap, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        self.assertEqual(digest, V1_DIGEST)

    def test_cap(self):
        self.assertEqual(es.max_prompt_words(M), 190)
        self.assertEqual(es.max_prompt_chars(M), 1400)

    def test_axes_and_onay_lines(self):
        import asyncio
        import core.creative_pipeline as cp
        random.seed(5)
        scene = asyncio.run(cp.build_creative_scene(None, M, [], [], ps._fake_gpt))
        axes = scene["structure"]["axes"]
        self.assertIn(axes["kamera"], CAMS)
        self.assertEqual(axes["iskelet"], ma.skeleton_key(axes["kamera"], axes["acilis"], *axes["beats"].split("+")))
        self.assertIn(axes["ortam"], SETTINGS)
        line = scene["structure"]["axes_line"]
        self.assertIn("Kamera noktası: ", line)
        self.assertIn("Önceki üretim iskeleti: K1 · tekne çarpışması · Y1 · marina ofisi", line)
        self.assertIn("Bu üretim iskeleti: ", line)


if __name__ == "__main__":
    unittest.main()
