#!/usr/bin/env python3
"""3 Ara 2026, Bahadır: zayıf beat ve araç temizliği (tüm aktif modlar). Ağ yok, Kie/GPT yok.

Madde 1: GENEL ARAÇ KURALI + havuz lint'i. Aktif modlarda bir araç ancak GÖRÜNÜR bir güçle hareket eder; VEHICLE_VERBS
fiilleriyle araç anlatan cümle aktif öğede geçerse test kırmızı. İzin listesi: hit metinleri (raporlandı, dokunulmadı),
rafta olan Donduran fırtına, özne araç olmayan cümleler. Sel (normal sel + ⭐ Hit kopyası (ani sel)) taranmaz.
Madde 2: marina Y2 pasif, Y10 (tekne rıhtıma çarpar) yeni; iskelet türü Y9'dan ayrı, Y10 + tekneli final yasak."""
import logging
import os
import re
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

import core.ates_tahliye as at   # noqa: E402
import core.event_structure as es   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.marina_axes as ma   # noqa: E402
import core.opening_axis as ox   # noqa: E402
import core.skeleton_pipeline as sk   # noqa: E402
from core.skeleton_pipeline import count_range   # noqa: E402

# ── Madde 1: araç fiili lint'i ────────────────────────────────────────────────────────────────────────────────────────
VEHICLE_VERBS = ("shoved", "pushed", "slides", "slide", "skids", "spins", "flips", "tips over", "rolls", "tossed",
                 "crashes into", "swerves into")
VERB_RX = re.compile(r"\b(" + "|".join(re.escape(v) for v in VEHICLE_VERBS) + r")\b", re.IGNORECASE)
VEHICLE_RX = re.compile(r"\{vehicle\}|\b(?:car|cars|truck|trucks|van|vans|bus|buses|SUV|SUVs|pickup|pickups|sedan|"
                        r"sedans|minibus|tram|trams|motorbike|vehicle|vehicles|ute|utes|cruiser|cruisers)\b",
                        re.IGNORECASE)
# İzin listesi: cümle parçası -> gerekçe. Hit metinleri bilerek aynen (3 Ara talimatı 1b).
ALLOWED = {
    "crosses the seafront road and flips a parked car onto its side":
        "HIT: 31 Eki üretimi / 1 Kas liman kasabası hortum hiti (karaya vurur açılış C, Yaklaşma (hortum) açılışı)",
    "is shoved sideways as the huge base of the fire tornado sweeps past right behind it":
        "HIT: ateş hortumu hit prompt'u (T4, Hit kalıbı, Hit kopyası v4 M_HIT)",
    "is swept up into the air, spins, and crashes down across the avenue": "HIT: 17 Eki cadde hiti (P6)",
    "The tornado flips a parked {vehicle} and sends it rolling over and over down the avenue until it stops, crushed, "
    "on its roof": "HIT: 17 Eki cadde hitinin Kie metni (Yaklaşma (cadde) O2)",
    "freezes white and slides sideways into a lamppost": "Donduran fırtına rafta (15 Kas kararı: dokunma)",
    "freezes mid-turn and tips over onto its side": "Donduran fırtına rafta (15 Kas kararı: dokunma)",
    "swirling snow and ice rolls down {place} toward the camera":
        "özne kar fırtınası, araç hareket etmiyor (Donduran fırtına açılışı, rafta)",
    "a large boulder rolls across the road and smashes into a stopped car": "özne kaya, araç hareket etmiyor",
    "slides off the slope over the roadside guardrail and piles up against a stopped bus":
        "özne çamur, araç hareket etmiyor",
}
SEL_EVENTS = (es.FLOOD,)


def _walk(obj, out):
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            _walk(v, out)
    elif isinstance(obj, (list, tuple, set, frozenset)):
        for v in obj:
            _walk(v, out)
    return out


def active_texts() -> dict[str, list[str]]:
    """{mod: [metin]}: menüdeki her olayın aktif beat/açılış metni + menüdeki kod hikâyeli modların havuzları ya da tam
    prompt kombinasyonları. Pasif sözlükler (*_PASIF, *_V1...) taranmaz."""
    out: dict[str, list[str]] = {}
    for d in sk.DOMAIN_ATTRIBUTES:
        for e in sk.skeleton_events(d):
            if e in SEL_EVENTS:
                continue
            off = es.disabled_beats(e)
            texts = [es.EVENT_KEY_VISUAL.get(e) or ""]
            for slot in ("slice_2", "slice_3"):
                texts += [b["text"] for k, b in es.EVENT_BEATS.get(e, {}).get(slot, {}).items() if k not in off]
            texts += [ox.text(e, o) or "" for o in ox.options(e)]
            out[f"olay: {e}"] = texts
    out["Hit kalıbı (ateş hortumu)"] = [hp.HIT_PROMPTS[es.FIRE_TORNADO]["prompt"]]
    out["Hit kopyası (ateş hortumu) v4"] = [p for _, p in hp.hit_kopya_v4_combos(with_mid=True)]
    out["Yaklaşma (dev dalga 24 Eylül) v2"] = [p for _, p in hp.dalga24_v2_combos()]
    out["Yaklaşma (kül bulutu)"] = _walk(hp.YAKLASMA_KUL_BULUTU, [])
    out["Yaklaşma (orman)"] = _walk(hp.YAKLASMA_ORMAN, [])
    out["Yaklaşma (helikopter)"] = _walk(hp.YAKLASMA_HELIKOPTER, [])
    out["Yaklaşma (hortum)"] = _walk(hp.YAKLASMA_HORTUM, [])
    out["Yaklaşma (cadde)"] = _walk(hp.YAKLASMA_CADDE, [])
    out["Hit kopyası (orman)"] = _walk(hp.HIT_KOPYA_ORMAN, [])
    out["Hit kopyası (kül bulutu) v10"] = [p for _, p in hp.hit_kopya_kul_v10_combos()]
    out["Hit kopyası (hortum)"] = [p for _, p in hp.hit_kopya_hortum_combos()]
    out["Kasırga"] = _walk(hp.KASIRGA, [])
    out["Donduran fırtına"] = _walk(hp.DONMA_FIRTINA, [])
    out["Yer yarılması v7"] = [p for _, p in hp.yer_yarilmasi_v7_combos()]
    out["Baraj v4"] = [p for _, p in hp.baraj_v4_combos()]
    for kind in at.MODES:
        out[f"Ateş tahliye ({kind})"] = [p for _, p in at.combos(kind)]
    return out


def vehicle_verb_hits(texts: dict[str, list[str]] | None = None) -> dict[str, set[str]]:
    """{mod: {cümle}}: araç + VEHICLE_VERBS aynı cümlede, izin listesinde değil."""
    out: dict[str, set[str]] = {}
    for mode, items in (texts or active_texts()).items():
        for t in items:
            for sent in re.split(r"(?<=[.;])\s+|\b[0-9]+-[0-9]+s: ", t):
                if VERB_RX.search(sent) and VEHICLE_RX.search(sent) and not any(a in sent for a in ALLOWED):
                    out.setdefault(mode, set()).add(sent.strip())
    return out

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


class TestVehicleRule(_Quiet):
    def test_lint_no_vehicle_verbs_in_active_pools(self):
        hits = vehicle_verb_hits()
        self.assertEqual(hits, {}, "\n".join(f"{m}: {sorted(s)}" for m, s in hits.items()))

    def test_lint_catches(self):
        self.assertEqual(vehicle_verb_hits({"x": ["the {vehicle} slides along the street"]}),
                         {"x": {"the {vehicle} slides along the street"}})
        self.assertEqual(vehicle_verb_hits({"x": ["a cloud rolls up the street"]}), {})
        self.assertEqual(vehicle_verb_hits({"x": ["0-4s: The car is pushed away. 4-9s: x"]}),
                         {"x": {"The car is pushed away."}})

    def test_every_allowed_phrase_still_used(self):
        """İzin listesinde ölü kayıt yok: her parça aktif bir metinde geçiyor."""
        joined = "\n".join(t for items in active_texts().values() for t in items)
        for a in ALLOWED:
            self.assertIn(a, joined)

    def test_passive_kept_in_pool(self):
        passive = {es.LANDFALL: {"C4"}, es.TIDAL: {"T3"}, es.MUDSLIDE: {"H1", "H5"}, es.SLOPE: {"R1", "R5"},
                   es.VILLAGE: {"K6"}, es.HELICOPTER: {"F6"}}
        for e, ids in passive.items():
            b = es.EVENT_BEATS[e]
            for bid in ids:
                self.assertIn(bid, b["slice_2"])   # silinmedi
                self.assertIn(bid, es.disabled_beats(e))
                view = (es.structure_views(e) or [None])[0]
                for spot in sk.view_spots(e, view):
                    self.assertFalse([p for p in es.allowed_pairs(e, view, spot) if bid in p])
        self.assertNotIn("O1", hp.YAKLASMA_HORTUM["mids"])
        self.assertIn("spins it through the air", hp.HORTUM_PASIF["O1_V2"])
        self.assertNotIn("O1", hp.KASIRGA["mids"])
        self.assertIn("flips a parked {vehicle}", hp.KASIRGA_PASIF["O1_V3"])

    def test_hits_untouched(self):
        self.assertNotIn("T4", es.disabled_beats(es.FIRE_TORNADO))
        self.assertNotIn("P6", es.disabled_beats(es.AVENUE))
        self.assertIn("C", ox.options(es.LANDFALL))
        self.assertIn("O2", hp.YAKLASMA_CADDE["mids"])
        self.assertIn("flips a parked car onto its side", hp.YAKLASMA_HORTUM["opening"])

    def test_every_spot_still_selectable(self):
        for e in (es.LANDFALL, es.TIDAL, es.MUDSLIDE, es.SLOPE, es.VILLAGE, es.HELICOPTER):
            for view in (es.structure_views(e) or [None]):
                for spot in sk.view_spots(e, view):
                    self.assertTrue(es.allowed_pairs(e, view, spot), (e, view, spot))
            if e in (es.SLOPE, es.MUDSLIDE, es.TIDAL, es.LANDFALL, es.VILLAGE):
                self.assertIn(e, es.BEAT_BLOCK_FALLBACK_EVENTS)


if __name__ == "__main__":
    unittest.main()
