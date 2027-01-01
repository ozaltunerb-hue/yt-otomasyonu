"""2 Oca 2027 (Bahadır): 🔥 Mahalle tahliyesi: tek simge, kameraya koşu, coğrafya → kamera → onay menüsü, seçim koruması.
Ağ yok: GPT, Kie, Notion, Telegram sahte."""
import asyncio
import json
import os
import random
import sys
import unittest
from unittest.mock import AsyncMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.ates_tahliye as at   # noqa: E402
import core.creative_pipeline as cp   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.event_structure as es   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
from test_hit_dugmeleri_1oca import _click   # noqa: E402

KEY = "ates_tahliye:mahalle"
GEOS, CAMS = ["G10", "G11", "G12"], ["K1", "K2", "K3", "K4", "G5"]
ACILIS = ("From the first frame the houses right across the street are burning as a wall of flames comes out of the "
          "forest behind them; a red fire engine stands in front and four firefighters spray the flames with hoses from "
          "the ground while twelve residents already sprint toward the camera, parents carrying children.")
SETTING = {"G10": "Setting: a Los Angeles hillside suburb.", "G11": "Setting: a pine-covered Athens hillside suburb.",
           "G12": "Setting: a Lisbon hillside suburb by the Monsanto forest."}
SIMGE = {"G10": "Griffith Observatory", "G11": "Acropolis", "G12": "25 de Abril Bridge"}


def _reset():
    at._MEMORY["mahalle"].clear()
    ks._LAST_ONAY_CAM.pop(KEY, None)


def _rec(sk, geo, status="✅ Tamamlandı", shared=False):
    return {"status": status, "shared": shared, "date": "2026-12-20T10:00:00.000+00:00", "eksenler": json.dumps(
        {"event": es.WILDFIRE, "axes": {"mod": "mahalle_tahliye", "surum": "v2", "iskelet": sk, "cografya": geo,
                                        "isik": "L1"}})}


def _build(seed=1, records=None, **kw):
    return at.build_scene("mahalle", records, rng=random.Random(seed), **kw)["structure"]["ates_tahliye"]


class _Temiz(unittest.TestCase):
    def setUp(self):
        _reset()
        self.addCleanup(_reset)


class TestMetin(_Temiz):
    def test_all_prompts(self):
        """360 birleşim: açılış ve Setting birebir, simge TEK yerde (son cümle), kapılar temiz; sığmayan yalnız Lizbon K4 F4."""
        rows = list(at.combos("mahalle"))
        self.assertEqual(len(rows), 360)
        disi = set()
        for (k, m, f, li, g), p in rows:
            self.assertTrue(p.startswith(f"0-4s: {ACILIS} 4-9s: "), (k, g))
            self.assertIn(f" {SETTING[g]} The {SIMGE[g]} stands close and large ", p)
            self.assertEqual(p.count(SIMGE[g]), 1, (k, g))
            self.assertEqual(p.count("Setting:"), 1)
            self.assertEqual(ds.issues(p, KEY), [])
            self.assertEqual(ak.opening_issues(ak.opening_of(p)), [])
            if len(p.split()) > 230 or len(p) > 1400:
                disi.add((g, k, m, f))
        self.assertEqual(disi, {("G12", "K4", "M1", "F4")})

    def test_heli_unchanged(self):
        for g in GEOS:
            self.assertEqual(at.GEOS_KS_HELI[g]["landmark"], at.GEOS_KS[g]["landmark"])
            self.assertIn(SIMGE[g], at.GEOS_KS_HELI[g]["text"])
        self.assertNotIn("line", at.ks_view("heli")["geos"]["G10"])
        self.assertIsNone(at.texts("heli")["acilis_onay"])


class TestKoruma(_Temiz):
    def test_choice_kept_on_reroll(self):
        """Seçilen kamera + coğrafya: her re-roll'da aynı; yalnız orta/final/ışık döner. Sabitleme açık ve kapalı."""
        for recs in (None, [_rec("K1|M1|F4", "G10")]):
            for g in GEOS:
                for k in CAMS:
                    _reset()
                    with self.subTest(geo=g, kamera=k, kayit=bool(recs)):
                        runs = [_build(s, recs, geo=g, camera=k) for s in range(6)]
                        self.assertEqual({(r["geo"], r["camera"]) for r in runs}, {(g, k)})
                        self.assertGreater(len({r["iskelet"] for r in runs}), 1)
                        for r in runs:
                            self.assertLessEqual(len(r["prompt"].split()), 230)
                            self.assertIn("menüden seçildi, re-roll'da korunur", r["lines"])

    def test_choice_kept_when_shared(self):
        """(iskelet, coğrafya) paylaşılmış olsa da seçim değişmez, iskelet değişir."""
        recs = [_rec(s, "G12", shared=True) for s in at.fitting("mahalle", "G12", "K4") if s != "K4|M2|F3"]
        for s in range(8):
            _reset()
            r = _build(s, recs, geo="G12", camera="K4")
            self.assertEqual((r["geo"], r["iskelet"]), ("G12", "K4|M2|F3"))
            _reset()
            self.assertEqual(_build(s, recs, camera="K4")["camera"], "K4")
            _reset()
            self.assertEqual(_build(s, recs, geo="G12")["geo"], "G12")

    def test_random_rotates(self):
        """🎲: aynı coğrafyada re-roll önceki kamerayı eler; kamera seçili + 🎲 coğrafyada coğrafya döner."""
        cams = [_build(s, geo="G11")["camera"] for s in range(12)]
        self.assertTrue(all(a != b for a, b in zip(cams, cams[1:])), cams)
        self.assertGreaterEqual(len(set(cams)), 4)
        _reset()
        geos = [_build(s, camera="G5")["geo"] for s in range(6)]
        self.assertEqual(set(geos), set(GEOS))
        _reset()
        runs = [_build(s) for s in range(12)]
        self.assertTrue(all(a["camera"] != b["camera"] for a, b in zip(runs, runs[1:])))
        self.assertEqual({r["geo"] for r in runs}, set(GEOS))
        self.assertNotIn("menüden seçildi", runs[0]["lines"])

    def test_pin_skipped_only_where_it_does_not_fit(self):
        r = _build(geo="G12", camera="K4")
        self.assertNotIn("pinned", r)
        self.assertNotEqual(r["iskelet"], "K4|M1|F4")
        _reset()
        r = _build(geo="G10", camera="K4")
        self.assertEqual((r.get("pinned"), r["iskelet"]), (True, "K4|M1|F4"))

    def test_nothing_fits_stops(self):
        """Hiçbir birleşim sığmazsa kamera değişmez: onay uyarır, ✅ Üret yok, üretim hata verir."""
        with patch.object(at, "MAX_WORDS", 100):
            ok, why = at.menu_warning("mahalle", "G12", "K4")
            self.assertFalse(ok)
            self.assertIn("hiçbir orta/final birleşimi", why)
            with self.assertRaisesRegex(es.StructureError, "sığmıyor"):
                _build(geo="G12", camera="K4")
        self.assertEqual(at.menu_warning("mahalle", "G10", "K1"), (True, None))
        self.assertIn("M1+F4 sınıra sığmıyor", at.menu_warning("mahalle", "G12", "K4")[1])

    def test_invalid_choice_stops(self):
        for bad in ({"geo": "G1"}, {"camera": "K5"}, {"camera": "G4"}):
            with self.assertRaises(es.StructureError):
                _build(**bad)

    def test_last_camera(self):
        self.assertIsNone(km.last_camera(KEY, None))
        self.assertEqual(km.last_camera(KEY, [_rec("K3|M1|F1", "G10"), _rec("K2|M1|F1", "G10", "❌ İptal")]), "K3")
        self.assertEqual(km.domain_of(KEY), "fire_disasters")

    def test_pipeline_gates(self):
        """Seçim üretim hattından geçer; dolu sahne + Kie öncesi son denetim temiz, GPT yok."""
        for g, k in (("G10", "K1"), ("G12", "K4"), ("G11", "G5")):
            with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT"))), \
                    patch.object(cp, "record_story_source", lambda e: None):
                d = asyncio.run(pg.generate_creative_prompts(
                    {"domain": at.DOMAIN, "event": es.WILDFIRE, "ates_tahliye": "mahalle", "ates_tahliye_geo": g,
                     "mod_cam": k, "used_combos": [], "recent_topics": []}))
            tb, sc = d["structure"]["ates_tahliye"], d["scenes"][0]
            self.assertEqual((tb["geo"], tb["camera"]), (g, k))
            self.assertEqual(cp.submit_issues(d["structure"], {x: sc[x] for x in ("prompt", "story", "style_suffix")}), [])


class TestMenu(_Temiz):
    def setUp(self):
        super().setUp()
        self.produce = AsyncMock()
        for name, value in (("produce", self.produce), ("_production_lock", asyncio.Lock()),
                            ("mod_last_camera", AsyncMock(return_value="K2"))):
            p = patch.object(bot, name, value)
            p.start()
            self.addCleanup(p.stop)

    def test_screens(self):
        text, rows = _click("uret:mt")
        self.assertEqual(text, "🔥 Mahalle tahliyesi\nHangi coğrafya?")
        di = bot.DOMAIN_KEYS.index("fire_disasters")
        self.assertEqual(rows, [("🇺🇸 Los Angeles", "uret:mtg:G10"), ("🇬🇷 Atina", "uret:mtg:G11"),
                                ("🇵🇹 Lizbon", "uret:mtg:G12"), ("🎲 Rastgele", "uret:mtg:r"), ("🔙 Geri", f"uret:d:{di}")])
        self.assertIn(("🔥 Mahalle tahliyesi", "uret:mt"), _click(f"uret:d:{di}")[1])
        text, rows = _click("uret:mtg:G12")
        self.assertIn("Coğrafya: G12 Lizbon", text)
        self.assertEqual([t for t, _ in rows], ["⬆️ Yüksek ▾", "Karşı balkon", "Karşı çatı terası ✓ son",
                                               "Karşı üst kat penceresi", "Karşı köşe üst kat", "👁 Göz hizası ▾",
                                               "Bina girişi", "🎲 Rastgele", "🔙 Geri"])
        self.assertEqual(rows[-1][1], "uret:mt")
        text, rows = _click("uret:mtk:G12:K4")
        self.assertEqual(rows, [("✅ Üret", "uret:mtok:G12:K4"), ("❌ İptal", "uret:x")])
        self.assertIn("M1+F4 sınıra sığmıyor", text)
        self.produce.assert_not_awaited()

    def test_confirm_text(self):
        high, eye = _click("uret:mtk:G10:K1")[0], _click("uret:mtk:G11:G5")[0]
        for t in (high, eye):
            self.assertIn("on iki kişi kameraya koşuyor", t)
            self.assertIn("K1-K4 yüksek, G5 göz hizası", t)
            self.assertIn("G10-G12", t)
            self.assertNotIn("K1-K3", t)
            self.assertNotIn("G1-G5", t)
            self.assertNotIn("yüksek ve sabit", t)
        self.assertIn("Kamera: ⬆️ Yüksek · K1", high)
        self.assertIn("Kamera: 👁 Göz hizası · G5", eye)

    def test_onay_lines(self):
        eye, high = _build(geo="G10", camera="G5")["lines"], _build(geo="G10", camera="K1")["lines"]
        for t in (eye, high):
            self.assertIn("Açılış (0-4s): karşıdaki evler ilk kareden yanıyor", t)
            self.assertIn("on iki kişi kameraya koşuyor", t)
        self.assertNotIn("yüksek", eye)
        self.assertIn("göz hizasında ve sabit", eye)
        self.assertIn("sabit ve yüksekte", high)

    def test_every_choice_reaches_produce(self):
        for g in GEOS + ["r"]:
            for k in CAMS + ["r"]:
                self.produce.reset_mock()
                _click(f"uret:mtok:{g}:{k}")
                kw = self.produce.await_args.kwargs
                self.assertEqual((kw["ates_tahliye"], kw["ates_tahliye_geo"], kw["mod_cam"]),
                                 ("mahalle", None if g == "r" else g, None if k == "r" else k))

    def test_old_and_bad_buttons_never_produce(self):
        self.assertIn("Hangi coğrafya?", _click("uret:mtok")[0])
        for bad in ("mtg", "mtg:G1", "mtk:G10", "mtk:G10:K5", "mtok:G10", "mtok:G1:K1", "mtok:G10:G4", "mt:G10", "ht:G10"):
            self.assertIn("Geçersiz seçim", _click("uret:" + bad)[0], bad)
        with patch.object(at, "MAX_WORDS", 100):
            text, rows = _click("uret:mtok:G12:K4")
            self.assertIn("hiçbir orta/final birleşimi", text)
            self.assertNotIn("✅ Üret", [t for t, _ in rows])
        self.produce.assert_not_awaited()

    def test_heli_flow_unchanged(self):
        self.assertEqual(_click("uret:ht")[1], [("✅ Üret", "uret:htok"), ("❌ İptal", "uret:x")])
        _click("uret:htok")
        self.assertEqual(self.produce.await_args.kwargs["ates_tahliye"], "heli")
        self.assertNotIn("mod_cam", self.produce.await_args.kwargs)


class TestUretim(_Temiz):
    def test_choice_reaches_pipeline(self):
        run = AsyncMock(return_value={"success": False, "reason": "test"})
        with patch("main.run_pipeline", run):
            asyncio.run(bot._produce(AsyncMock(), 1, at.DOMAIN, es.WILDFIRE, ates_tahliye="mahalle",
                                     ates_tahliye_geo="G12", mod_cam="K4"))
        kw = run.await_args.kwargs
        self.assertEqual((kw["ates_tahliye"], kw["ates_tahliye_geo"], kw["mod_cam"]), ("mahalle", "G12", "K4"))


if __name__ == "__main__":
    unittest.main()
