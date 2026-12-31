# 1 Ara 2026, Bahadır: "büyük çeşitlilik talimatı". Hit kopyalarında hit metni aynen, eksenler (coğrafya, kamera
# noktası, düzen, ışık, final) değişir; iskelet anahtarı (kamera, düzen, final) son 5 üretimde tekrar etmez, coğrafya son
# 3, ışık son 1. Ağ yok: GPT, Kie, Notion sahte. Eski sürümler config sürüm anahtarıyla aynen çalışır (kendi testleri).
import asyncio
import contextlib
import hashlib
import json
import logging
import os
import random
import re
import sys
import unittest
from unittest.mock import AsyncMock, patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "scripts"), os.path.dirname(os.path.abspath(__file__))):
    if p not in sys.path:
        sys.path.insert(0, p)

import core.event_structure as es   # noqa: E402
import core.creative_pipeline as cp   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
import prompt_snapshot as ps   # noqa: E402

FIXTURES = os.path.join(ROOT, "tests", "fixtures")
MAX_WORDS, MAX_CHARS = 230, 1400


class _Quiet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.WARNING)
        cls._rec = patch.object(cp, "record_story_source", lambda entry: None)
        cls._rec.start()

    @classmethod
    def tearDownClass(cls):
        cls._rec.stop()
        logging.disable(logging.NOTSET)


def reset():
    ps.reset_memory()
    for name in dir(hp):
        v = getattr(hp, name)
        if name.startswith("_") and name.endswith("_MEMORY") and isinstance(v, (list, dict)):
            v.clear()


def gen(config: dict) -> dict:
    with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT"))):
        return asyncio.run(pg.generate_creative_prompts({"used_combos": [], "recent_topics": [], **config}))


def axes_of(d: dict) -> dict:
    return json.loads(d["axes_json"])["axes"]


def runs_40(config: dict) -> dict:
    runs = {}
    for s in range(1, 41):
        reset()
        random.seed(s)
        d = gen(config)
        sc = d["scenes"][0]
        axes = json.loads(d["axes_json"])
        axes.pop("caption", None)
        runs[str(s)] = {"prompt": sc["prompt"], "story": sc["story"], "suffix": sc["style_suffix"],
                        "combo": d["combo_key"], "axes": axes}
    return runs


def snapshot_hash(data: dict) -> str:
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def records_of(event: str, axes_list: list[dict]) -> list[dict]:
    return [{"eksenler": json.dumps({"event": event, "axes": a})} for a in axes_list]


class _DiversityChecks:
    """Ortak denetimler: CONFIG, EVENT, sıralı üretimde iskelet son 5 / coğrafya son 3 / ışık son 1 tekrar etmez."""
    CONFIG: dict = {}
    EVENT: str = ""

    def sequence(self, n=24, seed=5, records=False):
        reset()
        random.seed(seed)
        out, recs = [], []
        for _ in range(n):
            cfg = dict(self.CONFIG)
            if records:
                cfg["axes_loader"] = lambda dom, r=records_of(self.EVENT, recs): r
            d = gen(cfg)
            a = axes_of(d)
            out.append(a)
            recs.append(a)
            if records:   # Notion yolu: süreç hafızası kullanılmaz
                for name in dir(hp):
                    v = getattr(hp, name)
                    if name.startswith("_") and name.endswith("_MEMORY") and isinstance(v, list):
                        v.clear()
        return out

    def check_blocks(self, seq):
        for i, a in enumerate(seq):
            prev = seq[max(0, i - hp.DIV_SKELETON_BLOCK):i]
            self.assertNotIn(a["iskelet"], [p["iskelet"] for p in prev], (i, a["iskelet"]))
            if a.get("cografya_kaynak") != "menü":
                prev3 = seq[max(0, i - hp.DIV_GEO_BLOCK):i]
                self.assertNotIn(a["cografya"], [p["cografya"] for p in prev3], (i, a["cografya"]))
            if i:
                self.assertNotEqual(a["isik"], seq[i - 1]["isik"], i)

    def test_blocks_process_memory(self):
        self.check_blocks(self.sequence())

    def test_blocks_notion_history(self):
        self.check_blocks(self.sequence(records=True))


# ── 1) 🌊 Dev dalga ⭐ Hit kalıbı · 24 Eylül v2 ──────────────────────────────────────────────────────────────────────
DZ_HIT_TAIL_FIXED = (
    "Handheld phone footage filmed from a high balcony of a seafront building looking along the street, the balcony "
    "railing visible in the foreground; slight hand shake, the camera stays fixed; one continuous shot, no zoom, no "
    "cuts, no face close to the camera. Civilians in everyday clothes, never CGI. Raw natural overcast light under a "
    "grey sky, never glossy or cinematic; muddy brown water with real foam and debris. Real time, never slow motion, "
    "people run at full speed. No readable signs, text or flags.")
DZ_A1_ESKI = ("A colossal tidal wave rises behind {shops} across the street in {place} and crashes over their roofs into the "
              "street.")
# 16 Ara 2026 (2a/2b): açılış kapısı "rises" yakaladı; Hat 1 dalga ile aynı onaylı ilk kare cümlesi
DZ_A1_PRE_31ARA = ("In the very first frame a colossal tidal wave is already crashing over the roofs of {shops} across the "
                   "street in {place} and pouring into the street.")
DZ_A2_PRE_31ARA = ("A colossal tidal wave surges in from the sea at the far end of the street in {place} and rushes down it "
                   "toward the camera, between {shops} on both sides.")
DZ_S1_SHOPS_PRE_31ARA = "the row of seafront shops and houses"
DZ_PEOPLE_PRE_31ARA = "Five people watch from the rooftops across the street while six others run along the street below."
# 31 Ara 2026 (Bahadır): yalnız açılış; dalga ilk karede yakın ve büyük, insanlar zaten koşuyor
DZ_A1 = ("In the very first frame a colossal tidal wave is already crashing over the roofs of {shops} directly across from "
         "the camera, big in frame, in {place}, and pouring into the street.")
DZ_A2 = ("In the very first frame a colossal tidal wave is already rushing down the street toward the camera, half a block "
         "away, in {place}, between {shops} on both sides.")
DZ_PEOPLE = "Five people watch from rooftops while six others already sprint along the street below."
DZ_PLACES = {
    "D1": "a Portuguese seaside town of whitewashed houses with terracotta roofs, small fishing boats and hatchback cars, wide seafront road",
    "D2": "a Caribbean seafront town of colorful wooden houses with tin roofs, palm trees and pickup trucks, wide seafront road",
    "D3": "an Australian beach suburb of brick houses with red tile roofs, Norfolk pines and SUVs, wide seafront road",
    "D4": "a Mexican Pacific town of pink and yellow concrete houses, palm trees, old Beetles and pickups, wide seafront road",
    "D5": "a Greek island seafront of white cube houses with blue shutters, scooters and small cars, wide seafront road",
    "D6": "a US Gulf Coast town of raised wooden houses on stilts, power lines and pickup trucks, wide seafront road",
}
DZ_FINALS_PRE_17ARA_TOPLU = {"F1": "the wave smashes the front wall of a seafront house and pours inside.",
                             "F2": "the ground floors of a row of shops are swallowed and a roof caves in.",
                             "F3": "a fishing boat is carried into the street and slams into the parked cars."}
# 17 Ara toplu (dolu sahne): rakamlı insan cümlesi +3 kelime; sığma için yalnız finaller kısaldı
DZ_FINALS = {"F1": "the wave smashes a seafront house's front wall and pours inside.",
             "F2": "a row of shops is swallowed and a roof caves in.",
             "F3": "a fishing boat slams into the parked cars."}
DZ_LIGHTS = {"L1": "Overcast light.", "L2": "Midday sun.", "L3": "Late afternoon golden light.", "L4": "Rain squall."}
DZ_FIXTURE_PRE_10ARA = os.path.join(FIXTURES, "dalga24_v2_runs_40.json")   # 10 Ara öncesi (dosya duruyor)
# 10 Ara 2026 (kamera çeşitliliği + simge yapı): D1-D6 pasif, D7-D12 simgeli, K2 karşı köşe, K4 eklendi, simge satırı.
# Aktif mod olduğu için 40 tohum değişti; yeni kilit ayrı dosyada (önceki 290b072f...).
DZ_FIXTURE_PRE_16ARA = os.path.join(FIXTURES, "dalga24_v2_ks_runs_40.json")   # 10 Ara kaydı (dosya duruyor)
# 16 Ara 2026 (birleşik talimat): A1 açılışı (2b), yakın simge satırı (3b), K4 pasif (4b), kamera son 2 (4a)
DZ_FIXTURE_PRE_17ARA_SABAH = os.path.join(FIXTURES, "dalga24_v2_ks_runs_40_17ara.json")   # 17 Ara simge kuralı (dosya duruyor)
DZ_FIXTURE_PRE_17ARA_TOPLU = os.path.join(FIXTURES, "dalga24_v2_ks_runs_40_17ara_sabah.json")   # 17 Ara sabah: G6/G7
# 17 Ara toplu (dolu sahne kapısı): rakamlı insan cümlesi + kısa finaller; eski metinler geri konunca eski kilit aynen
DZ_FIXTURE_PRE_31ARA = os.path.join(FIXTURES, "dalga24_v2_ks_runs_40_17ara_toplu.json")
DZ_FIXTURE = os.path.join(FIXTURES, "dalga24_v2_ks_runs_40_31ara.json")   # 31 Ara: yalnız açılış değişti
# 3 Ara 2026 (araç kuralı): dev dalga T3 pasif, normal sahnenin rastgele akışı değişti; dalga24 v2 metinleri aynı, 40
# tohumun 15'inde seçim farklı. Fixture yeniden yazıldı (önceki 38c0a00af5d63c00f986b4436d74889dfcff344fa3db682612c0c81108b0fb7a)
DZ_V2_SHA256_PRE_10ARA = "290b072f7f5ab32afd8d74635c885dd23ac5e695d00949dbb5dfdad60028624f"
DZ_V2_SHA256_PRE_16ARA = "792b5274183f888b926a5de6e8fdcacc7ff5234376232a3331ef18531cb14f77"   # v2 + 10 Ara
DZ_V2_SHA256_PRE_17ARA_SABAH = "eb2fd3720ff0e079df48cc9f91b3bcce3a59f0352f9ad86972fffbe6d06fbd29"   # 17 Ara simge kuralı
DZ_V2_SHA256_PRE_17ARA_TOPLU = "9b41eefb14a556eb8918b1f4e2f00acdb82df9b322220e563f9ff20f27933f13"   # 17 Ara sabah: G6/G7
DZ_V2_SHA256_PRE_31ARA = "33261153a626626ea81c8801b3e23e86645aa09ea63f3141e9017fc537c0412a"   # 17 Ara toplu (dolu sahne)
DZ_V2_SHA256 = "a80453034d89502c319cb7cc0e87772d57dde52edda0171d8b1d0796e0868366"   # 40 tohum, 31 Ara açılışı


def _dz_pre_31ara():
    """31 Ara öncesi açılış, insan cümlesi ve S1 dükkân ifadesi (eski kilitlerin kanıtı için)."""
    ctx = contextlib.ExitStack()
    ctx.enter_context(patch.dict(hp.DALGA24_V2_OPENINGS, {"A1": DZ_A1_PRE_31ARA, "A2": DZ_A2_PRE_31ARA}))
    ctx.enter_context(patch.dict(hp.DALGA24_V2["layouts"]["S1"], {"shops": DZ_S1_SHOPS_PRE_31ARA}))
    ctx.enter_context(patch.object(hp, "DALGA24_V2_PEOPLE", DZ_PEOPLE_PRE_31ARA))
    return ctx


class TestDalga24V2(_DiversityChecks, _Quiet):
    CONFIG = {"domain": "urban_city_disasters", "event": es.TIDAL, "dalga24": True}
    EVENT = es.TIDAL

    def test_active_version_and_menu(self):
        self.assertEqual(hp.DALGA24_SURUM, "v2")
        self.assertEqual({g: v["place"] for g, v in hp.DALGA24_V2["geos"].items() if g in DZ_PLACES}, DZ_PLACES)
        # 10 Ara: simgesiz D1-D6 pasif; 17 Ara simge kuralı: D8 San Juan + D9 Honolulu pasif
        self.assertEqual(set(hp.DALGA24_V2_GEOS_PASIF), set(DZ_PLACES) | {"D8", "D9"})
        self.assertEqual(hp.dalga24_v2_geos(), ["D7", "D10", "D11", "D12"])
        self.assertEqual({k: v["text"] for k, v in hp.DALGA24_V2["lights"].items()}, DZ_LIGHTS)
        for f, t in DZ_FINALS.items():
            self.assertTrue(hp.DALGA24_V2["finals"][f].endswith(t), f)
        for g, place in DZ_PLACES.items():
            self.assertEqual(hp.div_geo_issues(place), [], g)
        names = {v["name"] for v in hp.DALGA24_V2["geos"].values()}
        self.assertFalse(names & {"Japonya", "Endonezya"})
        # v1 aynen duruyor
        self.assertEqual(list(hp.DALGA_24EYLUL["geos"]), ["D1", "D2", "D3", "D4", "D5", "D6"])
        self.assertEqual(hp.DALGA_24EYLUL["geos"]["D3"]["name"], "Japonya")

    def test_hit_text_kept_only_axes_change(self):
        """Kamera noktası ve ışık yuvası hit'e döndürülünce stil eki hit'in (sabit kamera) stil ekiyle bayt bayt aynı;
        açılış 31 Ara'nın A1/A2 cümlesi (yalnız {place}/{shops} yuvası); insan + çekirdek aksiyon aynen."""
        n = 0
        import core.kamera_simge as ks
        for (g, k, s, f, li), p in hp.dalga24_v2_combos():
            if ks.is_eye(k):   # 17 Ara sabah: göz hizası G6/G7 (kamera cümlesi değişir; tests/test_meteor_ates_su_17ara_sabah)
                continue
            n += 1
            tail = hp.dalga24_v2_tail(k, li, g)
            lm = " " + (hp.DALGA24_V2["geos"][g].get("landmark_line")   # 17 Ara: Rio istisna satırı
                        or ks.landmark_line(hp.DALGA24_V2["geos"][g]["landmark"], short=True, mod_key="dalga24"))
            self.assertTrue(tail.endswith(lm))
            back = (tail[:-len(lm)].replace(hp.dalga24_v2_camera(k, g), hp._DZ2_HIT_TAIL_SPOT)
                    .replace(hp.DALGA24_V2["lights"][li]["tail"], hp._DZ2_HIT_TAIL_LIGHT))
            self.assertEqual(back, DZ_HIT_TAIL_FIXED)
            lay = hp.DALGA24_V2["layouts"][s]
            tmpl = DZ_A1 if lay["opening"] == "A1" else DZ_A2
            place = hp.DALGA24_V2["geos"][g]["place"]
            self.assertTrue(p.startswith(tmpl.format(place=place, shops=lay["shops"]) + " "), (g, s))
            self.assertIn(" " + hp.DALGA24_V2_PEOPLE + " " + hp._DZ["core"] + " Right below the ", p)   # 17 Ara toplu
            self.assertTrue(p.endswith(" " + tail))
            self.assertIn(DZ_FINALS[f], p)
            self.assertIn("the camera stays fixed", p)
            self.assertNotIn("turns slightly to follow", p)
            self.assertIn(s, hp.DALGA24_V2["camera_layouts"][k])
        # 16 Ara: K4 pasif (18 iskelet); yakın simge satırıyla 230 kelimeye sığanlar (sığmayan seçilmez)
        self.assertEqual(n, 288)   # 17 Ara toplu: kısa finallerle 288 (17 Ara 284, 16 Ara 428)
        self.assertEqual(len(hp.dalga24_v2_skeletons()), 36)   # 17 Ara sabah: 18 + G6/G7 (2 kamera x 3 düzen x 3 final)
        self.assertEqual(hp.dalga24_v2_tail("K1", "L1"), DZ_HIT_TAIL_FIXED)

    def test_limits_all_combos(self):
        words = max(len(p.split()) for _, p in hp.dalga24_v2_combos())
        chars = max(len(p) for _, p in hp.dalga24_v2_combos())
        self.assertLessEqual(words, MAX_WORDS)
        self.assertLessEqual(chars, MAX_CHARS)
        self.assertEqual((words, chars), (227, 1382))   # 31 Ara (17 Ara 230, 1363; 16 Ara 230, 1369; önceki 217, 1251)

    def test_opening_close_and_already_running_31ara(self):
        """S1/S3: dalga kameranın karşısında ve büyük; S2: yarım blok ötede caddeden geliyor; insanlar zaten koşuyor.
        G6/G7 yamaçtan baktığı için orada yalnız "big in frame"."""
        import core.kamera_simge as ks
        self.assertEqual(hp.DALGA24_V2_PEOPLE, DZ_PEOPLE)
        cut, seen = " The wave sweeps parked cars", set()
        for (g, k, s, f, li), p in hp.dalga24_v2_combos():
            o = p.split(cut)[0]
            seen.add((k, s))
            self.assertTrue(o.startswith("In the very first frame a colossal tidal wave is already "), (g, k, s))
            self.assertTrue(o.endswith(" " + DZ_PEOPLE), (g, k, s))
            self.assertIn("already sprint", o)
            self.assertNotIn("at the far end of the street", p)
            if s == "S2":
                self.assertIn("already rushing down the street toward the camera, half a block away, in ", o)
                self.assertIn("between rows of shops and houses on both sides.", o)
                continue
            self.assertIn(", big in frame, in ", o)
            self.assertIn(", and pouring into the street.", o)
            (self.assertNotIn if ks.is_eye(k) else self.assertIn)("directly across from the camera", o)
        self.assertEqual(len(seen), 12)

    def test_only_opening_changed_31ara(self):
        """Eski açılış geri konunca 576 birleşim ve 40 tohumlu üretim (seçimler dahil) bayt bayt 31 Ara öncesi."""
        with _dz_pre_31ara():
            rows = [f"{k!r}|{p}" for k, p in hp.dalga24_v2_combos()]
            old = runs_40(self.CONFIG)
        self.assertEqual(len(rows), 576)
        self.assertEqual(hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest(),
                         "c2b208c9b43af7027b0089f59cd1f03155f54aa8ce156604a027ca8c69d972f9")
        with open(DZ_FIXTURE_PRE_31ARA, encoding="utf-8") as fh:
            self.assertEqual(old, json.load(fh))
        self.assertEqual(snapshot_hash(old), DZ_V2_SHA256_PRE_31ARA)
        now = runs_40(self.CONFIG)
        self.assertEqual({s: r["axes"] for s, r in now.items()}, {s: r["axes"] for s, r in old.items()})

    def test_issues_catch_tamper(self):
        reset()
        random.seed(3)
        d = gen(self.CONFIG)
        st = d["structure"]
        sc = d["scenes"][0]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(hp.dalga24_issues(st, info), [])
        self.assertTrue(hp.dalga24_issues(st, {**info, "prompt": info["prompt"] + " X"}))
        bad = {**st, "dalga24": {**st["dalga24"], "camera": "K3", "layout": "S1"}}
        self.assertTrue(hp.dalga24_issues(bad, info))
        self.assertEqual(cp.submit_issues(st, info) if hasattr(cp, "submit_issues") else [], [])

    def test_onay_lines(self):
        reset()
        random.seed(4)
        d = gen(self.CONFIG)
        lines = d["structure"]["dalga24"]["lines"]
        for head in ("Mod: ⭐ Hit kalıbı · 24 Eylül (v2, çeşitlilik)", "Coğrafya: D", "Kamera noktası: K", "Düzen: S",
                     "Işık: L", "Final: F", "İskelet: K"):
            self.assertIn(head, lines)
        a = axes_of(d)
        self.assertEqual((a["mod"], a["surum"]), ("dalga24", "v2"))
        self.assertEqual(a["iskelet"], f"{a['kamera']}|{a['duzen']}|{a['final']}")

    def test_v1_selectable_and_unchanged_shape(self):
        reset()
        random.seed(2)
        d = gen({**self.CONFIG, "dalga24_surum": "v1"})
        self.assertNotIn("surum", d["structure"]["dalga24"])
        self.assertIn("turns slightly to follow the water", d["scenes"][0]["prompt"])

    def test_fixture_lock(self):
        runs = runs_40(self.CONFIG)
        with open(DZ_FIXTURE, encoding="utf-8") as fh:
            self.assertEqual(runs, json.load(fh))
        self.assertEqual(snapshot_hash(runs), DZ_V2_SHA256)
        for r in runs.values():
            self.assertLessEqual(len(r["prompt"].split()), MAX_WORDS)
            self.assertIn(hp.DALGA24_V2_PEOPLE, r["prompt"])

    def test_pre_17ara_toplu_lock(self):
        """17 Ara toplu öncesi kilit: insan cümlesi ve finaller eski hâline konunca 40 tohum bayt bayt aynı (dolu sahne
        kapısı eski metinde rakamsız insan cümlesi yüzünden hepsini reddeder; kilit yalnız metin kurulumunu sınar)."""
        from unittest.mock import patch
        import core.dolu_sahne as ds
        with _dz_pre_31ara(), patch.object(hp, "DALGA24_V2_PEOPLE", hp._DZ["people"]), \
                patch.dict(hp._DZ2["finals"], hp.DALGA24_V2_FINALS_ESKI_17ARA), \
                patch.object(ds, "view_key_of", lambda config: None):
            old = runs_40(self.CONFIG)
        with open(DZ_FIXTURE_PRE_17ARA_TOPLU, encoding="utf-8") as fh:
            self.assertEqual(old, json.load(fh))
        self.assertEqual(snapshot_hash(old), DZ_V2_SHA256_PRE_17ARA_TOPLU)


# ── 2) 🔥 ⭐ Hit kopyası (ateş hortumu) v4 ───────────────────────────────────────────────────────────────────────────
HKA_GEOS = {"H2": "tin-roof houses on stilts among gum trees, utes", "H3": "granite houses with orange roofs among eucalyptus, small cars",
            "H4": "white stone houses among olive groves, small cars and scooters", "H5": "wooden shingle houses among pines, pickup trucks"}
HKA_FINALS = {"F_EV": "the fire whirl hits a two-storey house, its roof bursts into flames and caves in",
              "F_ARAC": "the fire whirl crosses the road, lifts a burning car and throws it against a house",
              "F_AGAC": "a row of roadside trees ignite one after another as the fire whirl passes"}
# 1 Ara (2): orta ekseni eklendi; ilk v4 kilidi hit_kopya_ates_v4_runs_40.json (a336df6c) tarihçe olarak duruyor
HKA_FIXTURE = os.path.join(FIXTURES, "hit_kopya_ates_v4_runs_40_1ara2.json")
HKA_V4_SHA256 = "92e1be11b7770f2d058dc6e141dc99bfce3973b5860be671d5ebba4facfa13e8"
HKA_MIDS = {"M_HIT": "The {vehicle} is shoved sideways as the huge base of the fire tornado sweeps past right behind it.",
            "M_AGAC": "A huge burning tree crashes across the road right behind the fleeing pickup truck.",
            "M_EV": "The fire whirl brushes the house across the street and its whole roof bursts into flames."}
# 3 Ara 2026 (son küçük düzeltme, madde 2): M_HIT pasif + açılışta kalabalık. Değişiklik öncesi kilit (yukarıdaki
# fixture) bu iki değişiklik geri alınarak bayt bayt doğrulanır; yeni hâlin kilidi ayrı fixture'da.
HKA_FIXTURE_3ARA = os.path.join(FIXTURES, "hit_kopya_ates_v4_runs_40_3ara.json")


def hka_v4_pre_3ara():
    """3 Ara öncesi ateş v4 davranışı (M_HIT aktif, eski açılış cümlesi)."""
    from unittest.mock import patch as _p
    return [_p.dict(hp.HIT_KOPYA_ATES_V4["mids"]["M_HIT"], {"active": True}),
            _p.object(hp, "HIT_KOPYA_ATES_V4_OPENING", hp.HIT_KOPYA_ATES_V4_OPENING_PASIF),
            _p.object(hp, "HIT_KOPYA_ATES_V4_REQUIRED", hp.HIT_KOPYA_REQUIRED)]


class TestHitKopyaAtesV4(_DiversityChecks, _Quiet):
    CONFIG = {"domain": "fire_disasters", "event": es.FIRE_TORNADO, "hit_kopya_ates": True}
    EVENT = es.FIRE_TORNADO

    def test_axes(self):
        self.assertEqual(hp.HIT_KOPYA_ATES_SURUM_AKTIF, "v4")
        self.assertEqual(hp.hit_kopya_v4_geos(), ["H2", "H3", "H4", "H5"])
        self.assertFalse(hp.HIT_KOPYA_ATES_V4["geos"]["H1"]["active"])
        self.assertNotIn("Kolumbiyas", json.dumps(hp.HIT_KOPYA_ATES_V4, ensure_ascii=False).replace("Kolumbiyası", ""))
        for g, t in HKA_GEOS.items():
            place = hp.HIT_KOPYA_ATES_V4["geos"][g]["place"]
            self.assertIn(t + ", wide road", place)
            self.assertEqual(hp.div_geo_issues(place), [])
        for f, t in HKA_FINALS.items():
            self.assertEqual(hp.HIT_KOPYA_ATES_V4["finals"][f], t[0].upper() + t[1:] + ".")
        self.assertEqual(hp.HIT_KOPYA_ATES_V4["lights"]["L4"], "Hazy smoke-filled light.")
        self.assertGreaterEqual(len(hp.HIT_KOPYA_ATES_V4["finals"]), 3)
        # v3 aynen
        self.assertEqual(list(hp.HIT_KOPYA_ATES["geos"]), ["H1", "H2", "H3", "H4", "H5"])

    def test_hit_text_kept(self):
        """K1 + F_GARAJ + ışık cümlesi çıkarılıp coğrafya v3 yerine konunca v3 prompt'u bayt bayt; hortum cümlesi ve
        kamera kilidi her kombinasyonda aynen."""
        n = 0
        for (g, k, f, li), p in hp.hit_kopya_v4_combos():
            n += 1
            self.assertIn("A colossal spinning fire tornado, a twisting funnel several times taller than the houses and "
                          "trees, tears out of a burning forest into a residential area of ", p)
            self.assertIn("high vantage, the tornado filling half the frame, top never cut off, people and cars fleeing "
                          "below; slight hand shake, the camera stays fixed, an empty foreground;", p)
            self.assertIn(" " + hp.HIT_KOPYA_ATES_V4["lights"][li] + " Handheld footage filmed on ", p)
            if k == "K1" and f == "F_GARAJ":
                back = (p.replace(hp.HIT_KOPYA_ATES_V4["geos"][g]["place"], hp.HIT_KOPYA_ATES["geos"][g]["place"])
                         .replace(" " + hp.HIT_KOPYA_ATES_V4["lights"][li] + " ", " ", 1)
                         .replace(hp.HIT_KOPYA_ATES_V4_OPENING, hp.HIT_KOPYA_ATES_V4_OPENING_PASIF))   # 3 Ara
                self.assertEqual(back, hp.hit_kopya_prompt(g))
        self.assertEqual(n, 4 * 2 * 4 * 4)
        self.assertEqual(len(hp.hit_kopya_v4_skeletons()), 8)

    def test_limits_all_combos(self):
        words = max(len(p.split()) for _, p in hp.hit_kopya_v4_combos())
        chars = max(len(p) for _, p in hp.hit_kopya_v4_combos())
        self.assertLessEqual((words, chars), (MAX_WORDS, MAX_CHARS))
        self.assertLessEqual(chars, MAX_CHARS)
        self.assertEqual((words, chars), (211, 1236))   # 3 Ara: kalabalık açılışı (+3 kelime); önceki (208, 1224)

    def test_menu_bot_flow(self):
        import bot
        from test_tur29_infra import _context, _update
        di, ei = str(bot.DOMAIN_KEYS.index("fire_disasters")), str(bot.domain_events("fire_disasters").index(es.FIRE_TORNADO))
        upd = _update(data=f"uret:hk:{di}:{ei}")
        asyncio.run(bot.on_callback(upd, _context()))
        menu = upd.callback_query.edit_message_text.await_args.kwargs["reply_markup"]
        self.assertEqual([[b.text for b in r] for r in menu.inline_keyboard],
                         [["H2 Avustralya", "H3 Portekiz"], ["H4 Yunanistan", "H5 Şili"], ["🎲 Rastgele"], ["🔙 Geri"]])
        upd = _update(data=f"uret:hk:{di}:{ei}:H1")   # pasif H1 geçersiz
        asyncio.run(bot.on_callback(upd, _context()))
        self.assertNotIn("Mod: ⭐ Hit kopyası", upd.callback_query.edit_message_text.await_args.args[0])
        upd = _update(data=f"uret:hk:{di}:{ei}:H4")
        asyncio.run(bot.on_callback(upd, _context()))
        text = upd.callback_query.edit_message_text.await_args.args[0]
        self.assertIn(hp.HIT_KOPYA_V4_VERSION_LINE, text)
        self.assertIn("Coğrafya: H4 Yunanistan «Greece, white stone houses", text)

    def test_menu_geo_and_issues(self):
        reset()
        random.seed(1)
        d = gen({**self.CONFIG, "hit_kopya_ates_geo": "H5"})
        tb = d["structure"]["hit_kopya_ates"]
        self.assertEqual((tb["geo"], tb["surum"]), ("H5", "v4"))
        sc = d["scenes"][0]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(hp.hit_kopya_issues(d["structure"], info), [])
        self.assertTrue(hp.hit_kopya_issues(d["structure"], {**info, "prompt": info["prompt"].replace("stays fixed", "pans")}))
        with self.assertRaises(es.StructureError):
            gen({**self.CONFIG, "hit_kopya_ates_geo": "H1"})

    def test_fixture_lock(self):
        runs = runs_40(self.CONFIG)
        with open(HKA_FIXTURE_3ARA, encoding="utf-8") as fh:   # 3 Ara: yeni hâl
            self.assertEqual(runs, json.load(fh))
        for s, r in runs.items():
            self.assertIn(hp.HIT_KOPYA_ATES_V4_OPENING, r["prompt"], s)
            self.assertNotIn("shoved sideways", r["prompt"], s)
        import contextlib
        with contextlib.ExitStack() as st:   # değişiklik öncesi kilit: iki değişiklik geri alınınca bayt bayt aynı
            for p in hka_v4_pre_3ara():
                st.enter_context(p)
            old = runs_40(self.CONFIG)
        with open(HKA_FIXTURE, encoding="utf-8") as fh:
            self.assertEqual(old, json.load(fh))
        self.assertEqual(snapshot_hash(old), HKA_V4_SHA256)

    def test_mid_pool_1ara2(self):
        """Orta havuzu: M_AGAC + M_EV birebir eklendi. 3 Ara: hit'in kendi ortası (M_HIT, shoved sideways) bu modda
        pasif (silinmedi)."""
        self.assertEqual({m: v["text"] for m, v in hp.HIT_KOPYA_ATES_V4["mids"].items()}, HKA_MIDS)
        self.assertEqual(hp.hit_kopya_v4_mids(), ["M_AGAC", "M_EV"])
        self.assertEqual(hp.hit_kopya_v4_mids(active_only=False), ["M_HIT", "M_AGAC", "M_EV"])
        self.assertFalse(hp.HIT_KOPYA_ATES_V4["mids"]["M_HIT"]["active"])
        self.assertTrue(hp.HIT_KOPYA_ATES_V4["mids"]["M_HIT"]["hit"])
        story = hp._hit_kopya_split()[0]
        self.assertIn("4-9s: " + HKA_MIDS["M_HIT"], story)   # hit metninin kendi ortası
        combos = list(hp.hit_kopya_v4_combos(with_mid=True))
        self.assertEqual(len(combos), 4 * 2 * 4 * 4 * 2)   # 3 Ara: M_HIT pasif
        self.assertEqual((max(len(p.split()) for _, p in combos), max(len(p) for _, p in combos)), (208, 1224))
        for (g, k, f, li, m), p in combos:
            self.assertIn("4-9s: " + HKA_MIDS[m].format(vehicle="pickup truck") + " 9-15s: ", p)
            if m == "M_HIT":
                self.assertEqual(p, hp.hit_kopya_v4_prompt(g, k, f, li))
        seq = self.sequence(n=20)
        self.assertEqual({a["orta"] for a in seq}, {"M_AGAC", "M_EV"})   # 3 Ara: M_HIT pasif
        for i in range(1, len(seq)):
            self.assertNotEqual(seq[i]["orta"], seq[i - 1]["orta"], i)
        seq = self.sequence(n=12, records=True)
        for i in range(1, len(seq)):
            self.assertNotEqual(seq[i]["orta"], seq[i - 1]["orta"], i)


# ── 3) 🌍 Yer yarılması v7 ────────────────────────────────────────────────────────────────────────────────────────
YY_V6_REST = (": a wide, jagged earthquake fissure cuts across the street from left to right in front of the camera, "
              "asphalt slabs dropping into it as it keeps widening. People sprint away from its edges.")
YY_CITIES = {"C1": ("Lisbon", "tiled facades and tram tracks"), "C2": ("Mexico City", "colonial stone facades"),
             "C3": ("Naples", "laundry-hung old apartment blocks"), "C4": ("Cape Town", "painted houses and palm trees"),
             "C5": ("New York", "brick buildings and yellow taxis"), "C6": ("Zurich", "stone buildings and tram tracks")}
# 1 Ara (2): kısa açılış; ilk v7 kilidi yer_yarilmasi_v7_runs_40.json (b109d3f8) tarihçe olarak duruyor
YY_FIXTURE = os.path.join(FIXTURES, "yer_yarilmasi_v7_runs_40_1ara2.json")
YY_V7_SHA256 = "9d0005dd605150c3f69711f86859a1612cfb4957b7b9c56cc199854eb1c8aa83"


class TestYerYarilmasiV7(_DiversityChecks, _Quiet):
    # 3 Ara 2026: aktif v8 (tests/test_zayif_beat_3ara.py); bu sınıf v7'yi kilitler (config ile bayt bayt)
    CONFIG = {"domain": "fissure_disasters", "event": "Earthquake fissure splits a city avenue", "yer_yarilmasi": True,
              "yer_yarilmasi_surum": "v7"}
    EVENT = "Earthquake fissure splits a city avenue"

    def test_axes_and_opening(self):
        self.assertEqual(hp.YER_YARILMASI_AKTIF_SURUM, "v9")   # 9 Ara 2026 (5e): v9 aktif; v8 ve v7 config ile
        self.assertEqual({k: (v["city"], v["character"]) for k, v in hp.YER_YARILMASI_V7["cities"].items()}, YY_CITIES)
        self.assertEqual({k: v["side"] for k, v in hp.YER_YARILMASI_V7["cameras"].items()},
                         {"K1": "facing right", "K2": "facing left"})
        self.assertEqual(hp.YER_YARILMASI_V7["lights"], {"L1": "Midday sun.", "L2": "Sunset light.",
                                                         "L3": "Rain-wet asphalt.", "L4": "Overcast light."})
        self.assertEqual(hp.YER_YARILMASI_V7["finals"]["F3"],
                         "The clock tower on the far side cracks and collapses into the fissure.")
        self.assertEqual(hp.YER_YARILMASI_V7["finals"]["F4"],
                         "The whole facade of an apartment block peels away into the fissure.")
        for c, (city, ch) in YY_CITIES.items():
            for s_ in ("S1", "S2", "S3"):
                lay = hp.YER_YARILMASI_V7["layouts"][s_]
                t = lay["text"]
                self.assertEqual(hp.yer_yarilmasi_v7_opening(c, s_),
                                 f"{t[0].upper()}{t[1:]} in {city}, lined with {ch}" + YY_V6_REST)
                self.assertNotIn(lay["yon"], hp.yer_yarilmasi_v7_opening(c, s_))   # {yön} pasif
            self.assertEqual("O_TRAM" in hp.yer_yarilmasi_v7_mids(c), c in ("C1", "C6"))
        self.assertNotIn("S3", [sk.split("|")[1] for sk in hp.yer_yarilmasi_v7_skeletons() if sk.endswith("|F2")])

    def test_hit_tail_kept(self):
        for k in ("K1", "K2"):
            for li, light in hp.YER_YARILMASI_V7["lights"].items():
                tail = hp.yer_yarilmasi_v7_tail(k, li)
                side = hp.YER_YARILMASI_V7["cameras"][k]["side"]
                self.assertEqual(tail.replace(f", {side}, normal lens;", ", normal lens;"),
                                 light + " " + hp.yer_yarilmasi_tail())

    def test_limits_and_fit_guard(self):
        allc = list(hp.yer_yarilmasi_v7_all_combos())
        ok = list(hp.yer_yarilmasi_v7_combos())
        self.assertEqual((len(allc), len(ok)), (704, 704))   # 1 Ara (2): kısa açılışla hepsi sığar
        self.assertEqual(max(len(p.split()) for _, p in allc), 223)
        self.assertEqual(max(len(p) for _, p in allc), 1269)
        self.assertEqual(len({(k[1], k[2], k[4]) for k, _ in ok}), 22)
        for seed in range(1, 41):
            reset()
            random.seed(seed)
            p = gen(self.CONFIG)["scenes"][0]["prompt"]
            self.assertLessEqual(len(p.split()), MAX_WORDS, seed)

    def test_final_block_2(self):
        """1 Ara (2): F1 köşe binası ve F2 üst geçit yeniden seçilebilir; final son 2 tekrar etmez."""
        fitting = {sk.split("|")[2] for sk in hp.yer_yarilmasi_v7_skeletons() if hp.yer_yarilmasi_v7_fit_options(sk)}
        self.assertEqual(fitting, {"F1", "F2", "F3", "F4"})
        for records in (False, True):
            seq = self.sequence(n=24, records=records)
            self.assertEqual({a["final"] for a in seq}, {"F1", "F2", "F3", "F4"})
            for i in range(1, len(seq)):
                self.assertNotIn(seq[i]["final"], [p["final"] for p in seq[max(0, i - 2):i]], (records, i))

    def test_menu_bot_flow(self):
        import bot
        from test_tur29_infra import _context, _update
        upd = _update(data="uret:yye")
        asyncio.run(bot.on_callback(upd, _context()))
        menu = upd.callback_query.edit_message_text.await_args.kwargs["reply_markup"]
        self.assertEqual([b.callback_data for r in menu.inline_keyboard for b in r][:6],   # 10 Ara: v9 simgeli şehirler
                         [f"uret:yyg:{c}" for c in ("C1", "C5", "C7", "C8", "C10", "r")])   # 17 Ara: C2/C9 pasif
        from unittest.mock import AsyncMock, patch as _patch
        with _patch.object(bot, "mod_last_camera", AsyncMock(return_value=None)):   # 16 Ara (2): kamera menüsü
            upd = _update(data="uret:yyg:C5")
            asyncio.run(bot.on_callback(upd, _context()))
        menu = upd.callback_query.edit_message_text.await_args.kwargs["reply_markup"]
        self.assertIn("uret:yyk:C5:r", [b.callback_data for r in menu.inline_keyboard for b in r])
        upd = _update(data="uret:yyk:C5:r")
        asyncio.run(bot.on_callback(upd, _context()))
        text = upd.callback_query.edit_message_text.await_args.args[0]
        import core.yy_v9 as y9
        self.assertIn(y9.VERSION_LINE, text)   # 9 Ara 2026: bot aktif sürümü (v9) gösterir
        self.assertIn("C5 🇺🇸 New York", text)
        reset()
        random.seed(2)
        d = gen({**self.CONFIG, "yer_yarilmasi_geo": "C5"})
        self.assertEqual(d["structure"]["yer_yarilmasi"]["geo"], "C5")
        self.assertIn("in New York, lined with brick buildings and yellow taxis", d["scenes"][0]["prompt"])

    def test_issues(self):
        reset()
        random.seed(9)
        d = gen(self.CONFIG)
        sc = d["scenes"][0]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(hp.yer_yarilmasi_issues(d["structure"], info), [])
        self.assertTrue(hp.yer_yarilmasi_issues(d["structure"], {**info, "prompt": info["prompt"] + " balcony"}))

    def test_fixture_lock(self):
        runs = runs_40(self.CONFIG)
        with open(YY_FIXTURE, encoding="utf-8") as fh:
            self.assertEqual(runs, json.load(fh))
        self.assertEqual(snapshot_hash(runs), YY_V7_SHA256)


# ── 4) 🌋 ⭐ Hit kopyası (kül bulutu) v9 ─────────────────────────────────────────────────────────────────────────────
HKK_OLD = "People watch from the rooftops while four villagers sprint up the road toward the camera."
HKK_NEW = "People watch from rooftops; from the first frame four villagers sprint up the road just below the terrace."
HKK_FIXTURE = os.path.join(FIXTURES, "hit_kopya_kul_v9_runs_40.json")
HKK_V9_SHA256 = "adc6be6928a28f772151600715cba04a1aa4b8778c1c431695ed32448001f50f"


class TestHitKopyaKulV9(_Quiet):
    # 2 Ara (madde 3): aktif sürüm v10; v9 config "hit_kopya_kul_surum": "v9" ile bayt bayt aynı (bu sınıf v9'u kilitler)
    CONFIG = {"domain": "volcano_disasters", "event": es.PYROCLASTIC, "hit_kopya_kul": True, "hit_kopya_kul_surum": "v9"}

    def test_single_change_only(self):
        self.assertEqual(hp.HIT_KOPYA_KUL_AKTIF_SURUM, "v11")   # 3 Ara (4): v11 (v9 config ile)
        for g in hp.hit_kopya_kul_geos():
            v8, v9 = hp.hit_kopya_kul_prompt(g), hp.hit_kopya_kul_prompt(g, "v9")
            self.assertEqual(v8.count(HKK_OLD), 1)
            self.assertEqual(v9, v8.replace(HKK_OLD, HKK_NEW))
            self.assertLessEqual((len(v9.split()), len(v9)), (MAX_WORDS, MAX_CHARS))
            self.assertLessEqual(len(v9), MAX_CHARS)
            self.assertEqual(hp.hit_kopya_kul_tail(g, "v9"), hp.hit_kopya_kul_tail(g))

    def test_build_and_issues(self):
        reset()
        random.seed(4)
        d = gen(self.CONFIG)
        tb = d["structure"]["hit_kopya_kul"]
        sc = d["scenes"][0]
        self.assertEqual(tb["surum"], "v9")
        self.assertIn(HKK_NEW, sc["prompt"])
        self.assertNotIn(HKK_OLD, sc["prompt"])
        self.assertEqual(axes_of(d)["surum"], "v9")
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(hp.hit_kopya_kul_issues(d["structure"], info), [])
        self.assertTrue(hp.hit_kopya_kul_issues(d["structure"], {**info, "prompt": hp.hit_kopya_kul_prompt(tb["geo"])}))
        self.assertIn(hp.HIT_KOPYA_KUL_VERSION_LINE_V9, tb["lines"])

    def test_v8_selectable(self):
        reset()
        random.seed(4)
        d = gen({**self.CONFIG, "hit_kopya_kul_surum": "v8"})
        self.assertIn(HKK_OLD, d["scenes"][0]["prompt"])
        self.assertNotIn("surum", d["structure"]["hit_kopya_kul"])

    def test_fixture_lock(self):
        runs = runs_40(self.CONFIG)
        with open(HKK_FIXTURE, encoding="utf-8") as fh:
            self.assertEqual(runs, json.load(fh))
        self.assertEqual(snapshot_hash(runs), HKK_V9_SHA256)
        with open(os.path.join(FIXTURES, "hit_kopya_kul_v8_runs_40.json"), encoding="utf-8") as fh:
            v8 = json.load(fh)
        for k in runs:   # v8 kaydıyla aynı tohum: yalnız tek cümle ve sürüm farklı
            self.assertEqual(runs[k]["prompt"], v8[k]["prompt"].replace(HKK_OLD, HKK_NEW), k)


# ── 5) 💧 Baraj v3 ─────────────────────────────────────────────────────────────────────────────────────────────────
BJ_OPENING = ("Behind {geo}, a towering concrete dam fills the upper half of the frame; from the very first frame a "
              "section of its wall bursts open and a wall of foaming floodwater pours out, while people run down the "
              "street below past cars parked along the roadside.")
BJ_FIXTURE = os.path.join(FIXTURES, "baraj_v3_runs_40.json")
BJ_V3_SHA256 = "0ef7c6ec908d8574c4adef49884959396ede86fb729d7ff79a243e9e5eca9990"


class TestBarajV3(_DiversityChecks, _Quiet):   # 2 Ara: aktif v4 (tests/test_baraj_v4.py); v3 config ile bayt bayt aynı
    CONFIG = {"domain": "dam_disasters", "event": "Dam wall bursts above a town", "baraj": True, "baraj_surum": "v3"}
    EVENT = "Dam wall bursts above a town"

    def check_blocks(self, seq):   # 3 final: iskelet kademeli (son 2), coğrafya son 3, ışık son 1
        for i, a in enumerate(seq):
            self.assertNotIn(a["iskelet"], [p["iskelet"] for p in seq[max(0, i - 2):i]], i)
            self.assertNotIn(a["cografya"], [p["cografya"] for p in seq[max(0, i - 3):i]], i)
            if i:
                self.assertNotEqual(a["isik"], seq[i - 1]["isik"], i)
                self.assertNotEqual(a["orta"], seq[i - 1]["orta"], i)

    def test_texts(self):
        self.assertEqual(hp.baraj_surum("v3"), "v3")   # 2 Ara: aktif v4, v3 config ile
        for g, v in hp.BARAJ_GEOS.items():
            self.assertTrue(hp.baraj_v3_story(g, "M1", "F1").startswith("0-4s: " + BJ_OPENING.format(geo=v["place"]) + " 4-9s: "))
        self.assertEqual(hp.BARAJ_V3_LIGHTS["L4"], "Rain squall.")
        for (g, m, f, li), p in hp.baraj_v3_combos():
            self.assertTrue(p.endswith(hp.BARAJ_STYLE))   # stil eki aynen
            self.assertIn(hp.BARAJ_MIDS[m], p)
            self.assertIn(hp.BARAJ_FINALS[f], p)
            self.assertIn(" " + hp.BARAJ_V3_LIGHTS[li] + hp.BARAJ_STYLE, p)

    def test_limits(self):
        c = list(hp.baraj_v3_combos())
        self.assertEqual(len(c), 144)
        self.assertEqual((max(len(p.split()) for _, p in c), max(len(p) for _, p in c)), (208, 1189))

    def test_issues(self):
        reset()
        random.seed(3)
        d = gen(self.CONFIG)
        sc = d["scenes"][0]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(d["structure"]["baraj"]["surum"], "v3")
        self.assertEqual(hp.baraj_issues(d["structure"], info), [])
        self.assertTrue(hp.baraj_issues(d["structure"], {**info, "prompt": info["prompt"] + " fire"}))

    def test_fixture_lock(self):
        runs = runs_40(self.CONFIG)
        with open(BJ_FIXTURE, encoding="utf-8") as fh:
            self.assertEqual(runs, json.load(fh))
        self.assertEqual(snapshot_hash(runs), BJ_V3_SHA256)


# ── 6) 🌪️ ⭐ Hit kopyası (hortum) + marina temizliği ───────────────────────────────────────────────────────────────
HKH_HIT = ("0-4s: The tornado makes landfall, crosses the seafront road and flips a parked car onto its side. Five people run "
           "away from the tornado. 4-9s: The tornado shoves the pickup truck sideways, crashing it into the stone quay's "
           "far curb. 9-15s: It tears the roof from a nearby waterfront building, scattering debris across the quay. "
           "Handheld footage filmed through an open upper-floor window across from a residential coastal street, high "
           "vantage; slight hand shake, the camera stays fixed, tilting only slightly, never descending, the tornado "
           "always in frame, the open window frame at one side; one continuous shot, no zoom, no cuts, no person or face "
           "close to the camera. Setting: a harbor town of colorful terraced houses along a stone quay with small "
           "sailboats. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. "
           "Everything moves in real time, never in slow motion, people run at full speed.")
HKH_FIXTURE = os.path.join(FIXTURES, "hit_kopya_hortum_v1_runs_40.json")
HKH_SHA256 = "96b56c449bda3b8eea62605282417f241da03673c685aed480bfd7b8f0b02bc2"


class TestHitKopyaHortum(_DiversityChecks, _Quiet):
    # 3 Ara 2026: aktif v2 (tests/test_zayif_beat_3ara.py); bu sınıf v1 kalıbını kilitler (config ile bayt bayt)
    CONFIG = {"domain": "coastal_tornado_landfall", "event": es.LANDFALL, "hit_kopya_hortum": True,
              "hit_kopya_hortum_surum": "v1"}
    EVENT = es.LANDFALL

    def check_blocks(self, seq):   # 6 iskelet: kademeli son 5; coğrafya son 3; ışık son 1
        for i, a in enumerate(seq):
            self.assertNotIn(a["iskelet"], [p["iskelet"] for p in seq[max(0, i - 5):i]], i)
            self.assertNotIn(a["cografya"], [p["cografya"] for p in seq[max(0, i - 3):i]], i)
            if i:
                self.assertNotEqual(a["isik"], seq[i - 1]["isik"], i)

    def test_hit_prompt_verbatim_from_records(self):
        self.assertEqual(hp.HIT_KOPYA_HORTUM_HIT_PROMPT, HKH_HIT)
        path = os.path.join(ROOT, "dashboard_data", "notion_runs.json")
        if not os.path.exists(path):   # yerel üretim kaydı (gitignore): CI'da yok, yalnız sabit metin denetlenir
            self.skipTest("dashboard_data/notion_runs.json yok (CI)")
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        rows = [v for v in d.values() if isinstance(v, list)][0]
        rec = [r for r in rows if r.get("id") == "40ad048d-625e-8132-8cc5-fbae325422af"][0]
        self.assertEqual(rec["prompt"], HKH_HIT)

    def test_only_axes_change(self):
        n = 0
        for (g, k, f, li), p in hp.hit_kopya_hortum_combos():
            n += 1
            back = p.replace(hp.HIT_KOPYA_HORTUM["geos"][g]["place"], hp._HKH_HIT_SETTING).replace(
                hp.HIT_KOPYA_HORTUM["cameras"][k]["text"], hp._HKH_HIT_CAMERA).replace(
                hp.HIT_KOPYA_HORTUM["finals"][f], hp._HKH_HIT_FINAL).replace(
                " " + hp.HIT_KOPYA_HORTUM["lights"][li] + " Handheld", " Handheld")
            self.assertEqual(back, HKH_HIT, (g, k, f, li))
            self.assertNotIn(hp._HKH_HIT_SETTING, p)
            self.assertEqual(hp.div_geo_issues(hp.HIT_KOPYA_HORTUM["geos"][g]["place"]), [])
            self.assertIn("wide quay road", p)
        self.assertEqual(n, 144)
        self.assertEqual(len(hp.hit_kopya_hortum_skeletons()), 6)
        words = max(len(p.split()) for _, p in hp.hit_kopya_hortum_combos())
        chars = max(len(p) for _, p in hp.hit_kopya_hortum_combos())
        self.assertEqual((words, chars), (162, 986))

    def test_build_issues_and_bot(self):
        import bot
        from test_tur29_infra import _context, _update
        reset()
        random.seed(2)
        d = gen({**self.CONFIG, "hit_kopya_hortum_geo": "G3"})
        tb = d["structure"]["hit_kopya_hortum"]
        sc = d["scenes"][0]
        self.assertEqual(tb["geo"], "G3")
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(hp.hit_kopya_hortum_issues(d["structure"], info), [])
        self.assertEqual(cp.submit_issues(d["structure"], info), [])
        self.assertTrue(hp.hit_kopya_hortum_issues(d["structure"], {**info, "prompt": HKH_HIT}))
        di = str(bot.DOMAIN_KEYS.index("coastal_tornado_landfall"))
        ei = str(bot.domain_events("coastal_tornado_landfall").index(es.LANDFALL))
        upd = _update(data=f"uret:hkh:{di}:{ei}")
        asyncio.run(bot.on_callback(upd, _context()))
        menu = upd.callback_query.edit_message_text.await_args.kwargs["reply_markup"]
        self.assertEqual([b.callback_data for r in menu.inline_keyboard for b in r][:6],
                         [f"uret:hkh:{di}:{ei}:G{i}" for i in range(1, 7)])
        upd = _update(data=f"uret:hkh:{di}:{ei}:G2")
        asyncio.run(bot.on_callback(upd, _context()))
        self.assertIn("Mod: ⭐ Hit kopyası (hortum)", upd.callback_query.edit_message_text.await_args.args[0])
        upd = _update(data=f"uret:hkhok:{di}:{ei}:G2")
        runner = AsyncMock(return_value={"success": False, "reason": "cancelled"})
        with patch.object(bot.pipeline, "run_pipeline", runner), patch.object(bot, "_production_lock", asyncio.Lock()):
            asyncio.run(bot.on_callback(upd, _context()))
        kw = runner.await_args.kwargs
        self.assertEqual((kw["hit_kopya_hortum"], kw["hit_kopya_hortum_geo"], kw["event"]), (True, "G2", es.LANDFALL))

    def test_fixture_lock(self):
        runs = runs_40(self.CONFIG)
        with open(HKH_FIXTURE, encoding="utf-8") as fh:
            self.assertEqual(runs, json.load(fh))
        self.assertEqual(snapshot_hash(runs), HKH_SHA256)


class TestMarinaCleanup(_Quiet):
    def test_pool_and_opening_seed(self):
        import core.opening_axis as ox
        off = es.disabled_beats(es.MARINA_TORNADO)
        self.assertTrue({"Y1", "Y3", "Y7", "Z2", "Z3", "Z4", "Y5", "Z7"} <= off)
        b = es.EVENT_BEATS[es.MARINA_TORNADO]
        active2 = [k for k in b["slice_2"] if k not in off]
        active3 = [k for k in b["slice_3"] if k not in off]
        self.assertEqual((active2, active3), (["Y9", "Y10", "Y8"], ["Z1", "Z8", "Z9"]))   # 1 Ara (3): Z6 pasif, Z9; 3 Ara: Y2 pasif, Y10
        for k in active2 + active3:
            text = b["slice_2" if k in active2 else "slice_3"][k]["text"]
            self.assertNotIn("slides", text)
            self.assertFalse(hp.DIV_FLYING_FURNITURE_RX.search(text), k)
        self.assertIn(es.MARINA_TORNADO, es.BEAT_BLOCK_FALLBACK_EVENTS)
        self.assertEqual(ox.OPENING_HISTORY_SEED[es.MARINA_TORNADO], ("B",))
        self.assertEqual(ox.OPENING_GUARD_BLOCK[es.MARINA_TORNADO], 5)
        rng = random.Random(1)
        # 22 Kas B tohumu: geçmiş boşken ve son 5'te B varken B gelmez
        for used in ([], ["A"], ["A", "A", "A"], ["B", "A", "A", "A"]):
            for _ in range(20):
                letter, _ = ox.choose(es.MARINA_TORNADO, None, "Y2", "Z1", used, rng)
                self.assertNotEqual(letter, "B", used)


# ── 7) Onay metni küçük temizlik (yalnız gösterim) ───────────────────────────────────────────────────────────────
class TestOnayBosSatirlar(_Quiet):
    def test_empty_values_not_shown(self):
        from core.trace_format import format_generation, sections_to_text
        base = {"pipeline": "creative", "structured": True, "domain": "d", "event": "e", "spot": "s", "beats": "A+B",
                "key_visual": "k", "beat_2_text": "b2", "beat_3_text": "b3", "story": "x", "story_words": 1}
        for tr in ({**base, "count_range": ["?", "?"], "weather": "-", "vehicle": None},
                   {**base, "count_range": ["-", "-"], "weather": None, "vehicle": "None"},
                   {**base, "count_range": None, "weather": "", "vehicle": ""}):
            shown = sections_to_text(format_generation(tr, {}))
            for bad in ("kişi aralığı", "hava:", "Araç:"):
                self.assertNotIn(bad, shown, tr)
        shown = sections_to_text(format_generation({**base, "count_range": [3, 5], "weather": "rain",
                                                    "vehicle": "SUV"}, {}))
        for good in (" · hava: rain", " · kişi aralığı: 3-5", "Araç: SUV"):
            self.assertIn(good, shown)

    def test_modes_show_no_empty_lines(self):
        from core.trace_format import format_generation, sections_to_text
        for cfg in (TestDalga24V2.CONFIG, TestHitKopyaHortum.CONFIG, TestBarajV3.CONFIG, TestYerYarilmasiV7.CONFIG):
            reset()
            random.seed(1)
            shown = sections_to_text(format_generation(gen(cfg)["trace"], {}))
            for bad in ("kişi aralığı: ?-?", "kişi aralığı: --", "kişi aralığı: ---", "hava: -", "Araç: None"):
                self.assertNotIn(bad, shown, (cfg, bad))


if __name__ == "__main__":
    unittest.main()
