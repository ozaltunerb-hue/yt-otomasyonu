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
    out["Hit kopyası (hortum) v2"] = [p for _, p in hp.hit_kopya_hortum_v2_combos()]   # 3 Ara: v1 pasif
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


# ── Madde 3: ⭐ Hit kopyası (hortum) v2 ───────────────────────────────────────────────────────────────────────────
HKH2_OPENING = "The tornado makes landfall and crosses the seafront road in a wall of spray and debris."
HKH2_C2 = "The tornado slams into the first harbor-front house and its whole front wall bursts apart."
HKH_OPENING_V1 = "The tornado makes landfall, crosses the seafront road and flips a parked car onto its side."
HKH_C1 = "The tornado shoves the pickup truck sideways, crashing it into the stone quay's far curb."


class TestHitKopyaHortumV2(_Quiet):
    def setUp(self):
        super().setUp()
        hp._HKH2_MEMORY.clear()
        hp._HKH_MEMORY.clear()

    def test_active_version_and_texts(self):
        self.assertEqual(hp.HIT_KOPYA_HORTUM_AKTIF_SURUM, "v2")
        self.assertEqual(hp.hit_kopya_hortum_surum(), "v2")
        self.assertEqual(hp.hit_kopya_hortum_surum("v1"), "v1")
        v2 = hp.HIT_KOPYA_HORTUM_V2
        self.assertEqual(v2["mids"], {"C2": HKH2_C2})
        self.assertEqual(v2["lights"], {"L1": "Overcast light.", "L4": "Rain squall.", "L5": "Dark storm clouds."})
        for k in ("K1", "K2"):
            self.assertIn("the camera never pans, turns or follows", v2["cameras"][k]["text"])
            self.assertNotIn("always in frame", v2["cameras"][k]["text"])
            self.assertEqual(v2["cameras"][k]["text"].replace("the camera never pans, turns or follows",
                                                             "the tornado always in frame"),
                             hp.HIT_KOPYA_HORTUM["cameras"][k]["text"])
        # v1 verisi aynen (pasif kalıp)
        self.assertIn(HKH_OPENING_V1, hp.HIT_KOPYA_HORTUM_HIT_PROMPT)
        self.assertIn(HKH_C1, hp.HIT_KOPYA_HORTUM_HIT_PROMPT)
        self.assertEqual(set(hp.HIT_KOPYA_HORTUM["lights"]), {"L1", "L2", "L3", "L4"})
        self.assertEqual(hp.HIT_KOPYA_HORTUM_V2_PASIF["C1"], HKH_C1)
        self.assertEqual((hp.HIT_KOPYA_HORTUM_V2_PASIF["L2"], hp.HIT_KOPYA_HORTUM_V2_PASIF["L3"]),
                         ("Midday sun.", "Late afternoon golden light."))

    def test_all_combos(self):
        n, longest = 0, (0, 0, None)
        for (g, k, f, li, m), p in hp.hit_kopya_hortum_v2_combos():
            n += 1
            longest = max(longest, (len(p.split()), len(p), (g, k, f, li, m)))
            self.assertTrue(p.startswith("0-4s: " + HKH2_OPENING + " Five people run away from the tornado. 4-9s: "
                                         + HKH2_C2 + " 9-15s: "), (g, k, f, li))
            for bad in (HKH_OPENING_V1, HKH_C1, "flips", "always in frame", "Midday sun.", "Late afternoon golden"):
                self.assertNotIn(bad, p)
            self.assertIn("the camera stays fixed", p)
            self.assertIn("the camera never pans, turns or follows", p)
            self.assertIn("high vantage", p)
            self.assertIn(hp.HIT_KOPYA_HORTUM_V2["lights"][li] + " Handheld footage", p)
            story = p.split(" Handheld footage")[0].rsplit(" ", 3)[0]
            self.assertNotIn("{vehicle}", p)
            self.assertFalse(VEHICLE_RX.search(p.split(" 9-15s: ")[0]), (g, k, f, li))   # açılış + orta araçsız
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
            # v1'e dönüş: yalnız a-d değişiklikleri geri alınınca v1 kalıbıyla aynı (L5 hariç)
            if li != "L5":
                back = (p.replace(HKH2_OPENING, HKH_OPENING_V1).replace(HKH2_C2, HKH_C1)
                         .replace("the camera never pans, turns or follows", "the tornado always in frame"))
                self.assertEqual(back, hp.hit_kopya_hortum_prompt(g, k, f, li), (g, k, f, li))
        self.assertEqual(n, 6 * 2 * 3 * 3 * 1)   # coğrafya × kamera × final × ışık × orta
        self.assertEqual(longest[:2], (163, 984))

    def test_scene_and_axes(self):
        import json
        seen_l, seen_f = set(), set()
        for s in range(12):
            sc = hp.hit_kopya_hortum_build_scene(None, es.LANDFALL, [], None, rng=__import__("random").Random(s))
            tb = sc["structure"]["hit_kopya_hortum"]
            self.assertEqual(tb["surum"], "v2")
            self.assertEqual(tb["mid"], "C2")
            info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
            self.assertEqual(hp.hit_kopya_hortum_issues(sc["structure"], info), [])
            self.assertTrue(hp.hit_kopya_hortum_issues(sc["structure"], {**info, "prompt": sc["prompt"].replace(
                HKH2_OPENING, HKH_OPENING_V1)}))
            axes = json.loads(sc["axes_json"])["axes"]
            self.assertIsNone(axes["vehicle"])
            self.assertEqual((axes["surum"], axes["orta"]), ("v2", "C2"))
            self.assertIn("Araç: yok", tb["lines"])
            self.assertIn(hp.HIT_KOPYA_HORTUM_VERSION_LINE_V2, tb["lines"])
            seen_l.add(tb["light"])
            seen_f.add(tb["final"])
        self.assertEqual(seen_l, {"L1", "L4", "L5"})
        self.assertEqual(seen_f, {"F1", "F2", "F3"})

    def test_history_only_v2(self):
        import json

        def rec(surum, sk, li):
            return {"eksenler": json.dumps({"event": es.LANDFALL, "axes": {"mod": hp.HIT_KOPYA_HORTUM_MOD,
                                                                            "surum": surum, "iskelet": sk,
                                                                            "cografya": "G1", "isik": li}})}
        recs = [rec("v1", "K1|S0|F1", "L1"), rec("v2", "K2|S0|F2", "L4")]
        for s in range(20):
            sc = hp.hit_kopya_hortum_build_scene(None, es.LANDFALL, [], recs, rng=__import__("random").Random(s))
            tb = sc["structure"]["hit_kopya_hortum"]
            self.assertNotEqual(tb["iskelet"], "K2|S0|F2")
            self.assertNotEqual(tb["light"], "L4")

    def test_v1_via_config_unchanged(self):
        import random
        a = hp.hit_kopya_hortum_build_scene(None, es.LANDFALL, [], None, rng=random.Random(7), surum="v1")
        hp._HKH_MEMORY.clear()
        self.assertEqual(a["structure"]["hit_kopya_hortum"]["surum"], "v1")
        self.assertIn(HKH_OPENING_V1, a["prompt"])
        self.assertIn(HKH_C1, a["prompt"])

    def test_bot_confirm_text_v2(self):
        import bot
        text = bot.hit_kopya_hortum_confirm_text("coastal_tornado_landfall", es.LANDFALL, None, "G2")
        self.assertIn(hp.HIT_KOPYA_HORTUM_VERSION_LINE_V2, text)
        self.assertIn(hp.HIT_KOPYA_HORTUM_CONFIRM_DESC_V2, text)
        self.assertNotIn("devirir", text)
        self.assertNotIn("—", text)


if __name__ == "__main__":
    unittest.main()
