"""16 Ara 2026 (Aşama 2): ilk saniyeden aksiyon, açılış fiili kapısı.

Tüm modların 0-4 sn açılışında yavaş başlangıç kökleri yasak (core/acilis_kapisi.py). Hat 1 / Hit kopyası ve eski
⭐ Hit kalıbı modlarında "uyarı" (açılış değiştirilmez, listelenir), diğer modlarda ve ⭐ Hit kopyası (dev dalga)
modunda "hata". Ağ yok, Kie/GPT/Notion yok.
"""
import hashlib
import json
import logging
import os
import random
import sys
import unittest
from unittest.mock import patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import core.acilis_kapisi as ak   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402

NEW_DALGA = ("In the very first frame a colossal tidal wave is already crashing over the roofs of {shops} directly across "
             "from the camera, big in frame, in {geo}, and pouring into the street.")   # 31 Ara (Bahadır): yakın ve büyük
NEW_DALGA_PEOPLE = "Five people watch from rooftops while six others already sprint along the street below."   # 31 Ara
# 16 Ara - 31 Ara arası açılış ve bütün birleşimlerin (pasifler dahil) o günkü özeti: açılış geri konunca metin aynı çıkar
PRE_31ARA_DALGA = ("In the very first frame a colossal tidal wave is already crashing over the roofs of {shops} across the "
                   "street in {geo} and pouring into the street. Five people watch from the rooftops across the street "
                   "while six others run along the street below.")
PRE_31ARA_DALGA_SHA = "25827ac3007e1c36f4971d37ba3d9a16c77652a8bb4b6defb22c146295cbd099"
NEW_YORK_31ARA = ("In the very first frame a colossal tidal wave is already crashing over the roofs of the brick shops and "
                  "diners directly across from the camera, big in frame, in a New York harbor street with the Statue of "
                  "Liberty right behind, and pouring into the street. Five people watch from rooftops while six others "
                  "already sprint along the street below.")   # Bahadır'ın verdiği metin, birebir
OLD_DALGA = "A colossal tidal wave rises behind"


class _Quiet(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)

    def tearDown(self):
        logging.disable(logging.NOTSET)


class TestGate(_Quiet):
    def test_banned_roots(self):
        for w in ("rise", "rises", "rising", "build", "builds", "building up", "approach", "approaches",
                  "approaching", "form", "forms", "forming", "begin", "begins", "start", "starts", "gather",
                  "gathers", "slowly"):
            with self.subTest(w=w):
                self.assertTrue(ak.opening_issues(f"The wave {w} over the town."))

    def test_hyphen_compounds_are_not_roots(self):
        for t in ("a street of high-rise offices", "low-rise surf shops", "white high-rises", "a rise-proof wall"):
            with self.subTest(t=t):
                self.assertEqual(ak.opening_issues(t), [])

    def test_opening_of(self):
        self.assertEqual(ak.opening_of("0-4s: A b. C d. 4-9s: E. 9-15s: F."), "A b. C d.")
        self.assertEqual(ak.opening_of("A wave crashes. People run."), "A wave crashes.")

    def test_levels(self):
        self.assertEqual(ak.level("hat1:ates"), ak.HATA)   # 17 Ara gece: şehir kenarı açılışı onaylı (önce UYARI)
        self.assertEqual(ak.level("hat1:dalga"), ak.HATA)
        self.assertEqual(ak.level("yeni:falez"), ak.HATA)
        self.assertEqual(ak.level("dalga24"), ak.HATA)
        self.assertEqual(ak.level("kul_yaklasma"), ak.UYARI)


class TestAllModes(_Quiet):
    def test_error_level_modes_clean(self):
        """"hata" seviyesindeki her aktif modun her birleşiminde açılış temiz."""
        for v in ks.views():
            if ak.level(v["key"]) != ak.HATA:
                continue
            seen = set()
            for _, p in v["prompts"]():
                o = ak.opening_of(p)
                if o in seen:
                    continue
                seen.add(o)
                with self.subTest(mod=v["key"], opening=o[:80]):
                    self.assertEqual(ak.opening_issues(o), [])

    def test_warning_level_listed_not_changed(self):
        """Uyarı seviyesindeki Hat 1 modları: kapıya takılan açılış raporlanır; bugün hiçbiri takılmıyor."""
        flagged = {}
        for v in ks.views():
            if ak.level(v["key"]) != ak.UYARI:
                continue
            for _, p in v["prompts"]():
                o = ak.opening_of(p)
                if ak.opening_issues(o):
                    flagged.setdefault(v["key"], o)
        self.assertEqual(flagged, {}, flagged)


class TestDalgaHat1(_Quiet):
    def test_new_opening_in_template(self):
        t = h1.template("dalga")
        self.assertIn(NEW_DALGA, t)
        self.assertNotIn(OLD_DALGA, t)
        self.assertIn(OLD_DALGA, h1.MODES["dalga"]["hit"])   # hit metni aynen (kayıt)

    def test_every_dalga_prompt_opens_in_action(self):
        for (g, b, v, k), p in h1.combos("dalga"):
            with self.subTest(geo=g, cam=k):
                self.assertTrue(p.startswith("In the very first frame a colossal tidal wave is already crashing over "
                                             "the roofs of "))
                self.assertEqual(ak.opening_issues(ak.opening_of(p)), [])

    def test_opening_close_and_already_running_31ara(self):
        """31 Ara (Bahadır): dalga kameranın karşısında ve büyük, insanlar zaten koşuyor; G6/G7 yamaçtan baktığı için
        orada yalnız "big in frame"."""
        cut = " The wave sweeps parked cars"
        for (g, b, v, k), p in h1.combos("dalga"):
            with self.subTest(geo=g, cam=k):
                o = p.split(cut)[0]
                self.assertIn(", big in frame, in ", o)
                self.assertIn("already sprint", o)
                self.assertTrue(o.endswith(f", and pouring into the street. {NEW_DALGA_PEOPLE}"))
                self.assertNotIn("across the street", o)
                (self.assertNotIn if ks.is_eye(k) else self.assertIn)("directly across from the camera", o)
                self.assertLessEqual(len(p.split()), 230)
                self.assertLessEqual(len(p), 1400)
        self.assertTrue(h1.prompt("dalga", "D1", "F1", None, "K1").startswith(NEW_YORK_31ARA + cut))

    def test_only_opening_changed_31ara(self):
        """Açılış geri konunca pasifler dahil 288 birleşim 31 Ara öncesiyle bayt bayt aynı (simge, final, stil eki)."""
        cut, rows = " The wave sweeps parked cars", []
        for key, p in h1.combos("dalga", active_only=False):
            g = h1.MODES["dalga"]["geos"][key[0]]
            self.assertEqual(p.count(cut), 1, key)
            rows.append(f"{key!r}|{PRE_31ARA_DALGA.format(shops=g['shops'], geo=g['text'])}{cut}{p.split(cut)[1]}")
        self.assertEqual(len(rows), 288)
        self.assertEqual(hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest(), PRE_31ARA_DALGA_SHA)

    def test_issues_catches_bad_opening(self):
        """Dev dalga Hat 1 son denetiminde kapı hata seviyesinde."""
        self.assertIn(ak.HATA, ak.level("hat1:dalga"))

    def test_dalga24_v2_opening(self):
        for _, p in hp.dalga24_v2_combos():
            self.assertNotIn(OLD_DALGA, p)


class TestStyleLine(_Quiet):
    def test_all_hat1_have_real_time_line(self):
        for mod in h1.active_modes():
            t = h1.template(mod).lower()
            with self.subTest(mod=mod):
                if mod == "ates_yandan":   # 22 Ara (4. tur): ates HIT_ATES birebir, genel kalıba uyar; 22 Ara (3. tur): yandan geçiş aynı; 17 Ara gece: "at full speed" insan cümlesinde, stil satırında tekrar yok
                    self.assertIn("real time, never in slow motion.", t)
                    self.assertIn("flee at full speed toward and past the camera", t)
                    continue
                self.assertTrue("real time, never slow motion, people run at full speed" in t
                                or "real time, never in slow motion, people run at full speed" in t)

    def test_line_before_negative_constraint(self):
        for mod in ("orman", "kul", "heyelan"):
            t = h1.template(mod)
            with self.subTest(mod=mod):
                self.assertIn(h1.STYLE_LINE + " No readable signs, text or flags.", t)
        self.assertTrue(h1.template("cadde").endswith(h1.STYLE_LINE))



FALEZ_ILK = ("In the very first frame a huge cliff slab directly across from the camera, big in frame, is already breaking "
             "away and falling.")
FALEZ_TEKNE = ("Five different boats spread across the water (tour boat, ferry, sailboats, motorboat), about eight people on "
               "each already rushing to far rails.")
FALEZ_ACILIS_PRE_31ARA = ("In the very first frame a huge slab of the cliff is already breaking away and falling toward the "
                          "water. Five different boats spread across the water — a tour boat, a ferry, sailboats and a "
                          "motorboat — with about eight people on each deck.")
# 31 Ara öncesi 72 birleşimin ve 40 tohumlu üretimin özeti (seçimler dahil)
FALEZ_PRE_31ARA_SHA = "18047335587ee22cd1eef0775ac54d79c9b964c6319bee1add851e5e64633870"
FALEZ_PRE_31ARA_RUNS_SHA = "8b7eebfa6fb971c102bdc3663c33078a242288869edcb3bf8bce816697650d27"


def _sha_lines(rows):
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()


class TestFalez31Ara(_Quiet):
    """31 Ara (Bahadır): yalnız açılış; dilim ilk karede yakın ve büyük, teknelerdekiler zaten kaçıyor."""

    def _runs(self):
        yk._MEMORY["falez"].clear()
        yk._LAST_ONAY.pop("falez", None)
        ks._LAST_ONAY_CAM.pop("yeni:falez", None)
        return [yk.build_scene("falez", None, random.Random(s)) for s in range(40)]

    def tearDown(self):
        yk._MEMORY["falez"].clear()
        yk._LAST_ONAY.pop("falez", None)
        ks._LAST_ONAY_CAM.pop("yeni:falez", None)
        super().tearDown()

    def test_opening_close_and_already_running(self):
        """K1/K2 "directly across from the camera, big in frame"; K4 dilimin yanında: yalnız "big in frame"."""
        seen = set()
        for (k, a, b, li, g), p in yk.combos("falez", fit_only=True):   # 1 Oca 2027 (4): F3/F4 K1/K2'de bazen sığmaz
            seen.add((k, g))
            ilk = FALEZ_ILK if k != "K4" else FALEZ_ILK.replace(" directly across from the camera, big", ", big")
            self.assertTrue(p.startswith(f"0-4s: {ilk} {FALEZ_TEKNE} 4-9s: "), (k, g))
            self.assertIn("already breaking away", ilk)
            self.assertIn("big in frame", ilk)
            self.assertIn("already", FALEZ_TEKNE)
            self.assertIn("spread across the water", p)
            self.assertEqual("directly across from the camera" in p, k != "K4")
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
        self.assertEqual(len(seen), 12)   # 3 kamera × 4 coğrafya, hiçbiri düşmedi

    def test_gates_clean(self):
        """Temas kapısı istisnası birebir cümle; olay kapısı ve son denetim temiz."""
        import core.prompt_generator as pg
        for k in ("K1", "K4"):
            self.assertEqual(ak.contact_issues(yk.adapt("falez", yk.MODES["falez"]["opening"], "G5", k)), [])
        self.assertTrue(ak.contact_issues(FALEZ_ILK.replace("huge", "large")))
        for sc in self._runs():
            self.assertEqual(yk.issues(sc["structure"], {"prompt": sc["prompt"], "story": sc["story"],
                                                         "style_suffix": sc["style_suffix"]}), [])
            self.assertEqual(pg.event_fidelity_issues(yk.MODES["falez"]["event"], sc["story"]), [])

    def test_f2_passive_1oca(self):
        """1 Oca 2027: kano finali hiçbir birleşimde, üretimde, Onay açıklamasında yok; M1/M2 + F1/F3/F4."""
        rows = list(yk.combos("falez", fit_only=True))
        self.assertEqual(len(rows), 124)
        self.assertEqual({(a, b) for (_, a, b, _, _), _ in rows}, {(a, b) for a in ("M1", "M2") for b in ("F1", "F3", "F4")})
        for text in [p for _, p in rows] + [sc["prompt"] for sc in self._runs()]:
            self.assertNotIn("kayak", text)
        self.assertNotIn("(F2)", yk.MODES["falez"]["confirm_desc"])
        with self.assertRaises(Exception):
            yk.story("falez", "M1", "F2")

    def test_only_opening_changed(self):
        """Eski açılış (ve 1 Oca 2027'de pasif olan F2) geri konunca 72 birleşim ve 40 tohumlu üretim bayt bayt 31 Ara
        öncesi: 1 Oca'da da F2 ve yeni F3/F4 dışında hiçbir metin ve seçim kuralı değişmedi."""
        m = yk.MODES["falez"]
        with patch.dict(m, {"opening": FALEZ_ACILIS_PRE_31ARA, "finals": {"F1": m["finals"]["F1"], "F2": m["finals_pasif"]["F2"]}}):
            self.assertEqual(_sha_lines([f"{k!r}|{p}" for k, p in yk.combos("falez")]), FALEZ_PRE_31ARA_SHA)
            self.assertEqual(_sha_lines([sc["prompt"] for sc in self._runs()]), FALEZ_PRE_31ARA_RUNS_SHA)


FALEZ_GEOS = ("G5", "G7", "G8", "G9")
FALEZ_CAMS = ("K1", "K2", "K4")


class TestFalezFinalKamera1Oca(_Quiet):
    """1 Oca 2027 (4, Bahadır): F3 feribot + F4 sürat teknesi; menüden seçilen kamera her durumda korunur."""

    def setUp(self):
        super().setUp()
        self._clear()

    def tearDown(self):
        self._clear()
        super().tearDown()

    @staticmethod
    def _clear():
        yk._MEMORY["falez"].clear()
        yk._LAST_ONAY.pop("falez", None)
        ks._LAST_ONAY_CAM.pop("yeni:falez", None)

    @staticmethod
    def _rec(iskelet, geo, shared=False, status="✅ Yayınlandı"):
        js = json.dumps({"event": yk.MODES["falez"]["event"], "axes": {
            "mod": "falez", "surum": yk.SURUM, "iskelet": iskelet, "cografya": geo, "isik": "L1"}})
        return {"eksenler": js, "status": status, "shared": shared}

    def _rerolls(self, n, cam=None, geo=None, records=None, seed=0):
        """Art arda n ✋ Onay (hepsi iptal: geçmişe girmez)."""
        self._clear()
        r = random.Random(seed)
        return [yk.build_scene("falez", records if records is not None else [], r, geo=geo, camera=cam)
                ["structure"]["yeni_kategori"] for _ in range(n)]

    def test_final_texts_exact(self):
        f = yk.MODES["falez"]
        self.assertEqual(f["finals"], {
            "F1": "The wave lifts the nearest boats and throws them against each other.",
            "F3": "The wave slams into the ferry's side, tilting it hard as passengers cling to the rails.",
            "F4": "The wave throws a motorboat onto the rocks at the foot of the cliff."})
        self.assertEqual(f["mids"], {"M1": "The slab plunges in and water surges toward the boats.",
                                     "M2": "Falling rocks smash the nearest boat's bow."})
        self.assertIn("dalga feribota yandan çarpıp yatırıyor (F3)", f["confirm_desc"])
        self.assertIn("dalga sürat teknesini kayalara fırlatıyor (F4)", f["confirm_desc"])

    def test_ferry_in_every_opening(self):
        """F3 açılıştaki feribota atıf yapar; F4 açılıştaki sürat teknesine."""
        for g in FALEZ_GEOS:
            for k in FALEZ_CAMS:
                op = yk.adapt("falez", yk.MODES["falez"]["opening"], g, k)
                self.assertIn("ferry", op, (g, k))
                self.assertIn("motorboat", op, (g, k))

    def test_unfit_combinations_known_and_never_picked(self):
        """Metin kısaltılmadı: sığmayan 20 birleşim yalnız K1/K2 × San Francisco/Rio; üretimde hiç seçilmez."""
        bad = {(k, a, b, g) for (k, a, b, li, g), p in yk.combos("falez")
               if not yk.fits("falez", k, a, b, li, g)}
        want = {(k, "M1", b, g) for k in ("K1", "K2") for b in ("F3", "F4") for g in ("G5", "G7")}
        want |= {(k, "M2", "F3", "G7") for k in ("K1", "K2")}
        self.assertEqual(bad, want)
        for cam in (None, *FALEZ_CAMS):
            for geo in (None, *FALEZ_GEOS):
                for tb in self._rerolls(12, cam, geo):
                    self.assertLessEqual(len(tb["prompt"].split()), 230)

    def test_reroll_never_repeats_and_reaches_new_finals(self):
        """Art arda 6 re-roll: aynı M+F üst üste gelmez; her kamera × coğrafyada yeni finaller de gelir."""
        for cam in (None, *FALEZ_CAMS):
            for geo in (None, *FALEZ_GEOS):
                got = set()
                for seed in range(10):
                    pairs = [(t["mid"], t["final"]) for t in self._rerolls(7, cam, geo, seed=seed)]
                    self.assertTrue(all(x != y for x, y in zip(pairs, pairs[1:])), (cam, geo, pairs))
                    got |= set(pairs)
                self.assertTrue({b for _, b in got} & {"F3", "F4"}, (cam, geo, got))

    def test_menu_camera_kept_on_reroll(self):
        for cam in FALEZ_CAMS:
            hist = [self._rec(f"{cam}|M1|F1", "G8"), self._rec(f"{cam}|M2|F1", "G9")]   # son iki üretim de bu kamera
            for geo in (None, *FALEZ_GEOS):
                for records in ([], hist):
                    for tb in self._rerolls(7, cam, geo, records):
                        self.assertEqual(tb["camera"], cam)
                        self.assertIn("menüden seçildi, re-roll'da korunur", tb["lines"])
                        self.assertNotIn("K dönüşümlü", tb["lines"])

    def test_menu_camera_kept_when_shared(self):
        """Kamera eskiden yalnız paylaşım elemesinde değişebiliyordu: birleşimlerin bir kısmı ya da tamamı paylaşılmış."""
        for cam in FALEZ_CAMS:
            sks = [s for s in yk.skeletons("falez") if s.startswith(cam)]
            for geo in FALEZ_GEOS:
                for n in range(1, len(sks) + 1):
                    records = [self._rec(s, geo, shared=True) for s in sks[:n]]
                    for g in (geo, None):
                        for tb in self._rerolls(7, cam, g, records, seed=n):
                            self.assertEqual(tb["camera"], cam, (geo, n))
                            self.assertLessEqual(len(tb["prompt"].split()), 230)
                            if g is None:   # 🎲 coğrafya: paylaşılmamış bir birleşim hep var
                                self.assertNotIn((tb["iskelet"], tb["geo"]), {(s, geo) for s in sks[:n]})

    def test_random_camera_still_rotates(self):
        """🎲: re-roll kamerası ve son üretimin kamerası art arda gelmez, üç kamera da görülür."""
        for geo in (None, *FALEZ_GEOS):
            cams = [t["camera"] for t in self._rerolls(12, None, geo)]
            self.assertTrue(all(x != y for x, y in zip(cams, cams[1:])), cams)
            self.assertEqual(set(cams), set(FALEZ_CAMS))
        for last in FALEZ_CAMS:
            for tb in self._rerolls(7, None, None, [self._rec(f"{last}|M1|F1", "G8")]):
                self.assertNotEqual(tb["camera"], last)
                self.assertIn("önceki üretimin kamerası tekrar etmez", tb["lines"])
                self.assertIn("K art arda aynı gelmez", tb["lines"])


if __name__ == "__main__":
    unittest.main()
