"""2 Oca 2027 (4) (Bahadır): 💧 Baraj yıkılır: su ilk karede caddede, tek simge, G6/G7 pasif, coğrafya → kamera → onay
menüsü, kamera koruması. Ağ yok: GPT, Kie, Notion, Telegram sahte."""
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
import core.baraj_v5 as b5   # noqa: E402
import core.creative_pipeline as cp   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.event_structure as es   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
from test_hit_dugmeleri_1oca import _click   # noqa: E402

CAMS = ["K1", "K3", "K4"]
ACILIS = ("A wall of muddy brown floodwater is already pouring from a torn-open, towering concrete dam in the upper half of "
          "the frame and down a Los Angeles hillside street right below the camera, big in frame. Six people already sprint "
          "toward the camera past cars parked along the roadside.")
MIDS = {"M1": "Another huge section of the dam wall breaks away and a higher wall of muddy brown floodwater rushes down "
              "toward the houses.",
        "M2": "Giant concrete blocks tumble from the dam as its center gives way and a higher wall of muddy brown "
              "floodwater bursts out toward the houses."}
FINALS = {"F1": "The muddy brown floodwater slams into the houses and sweeps the parked cars down the street.",
          "F2": "The muddy brown floodwater surges around a city bus in the street. The current carries the bus away on its "
                "side.",
          "F3": "The muddy brown floodwater tears a house from its foundation and carries it down the street."}
LIGHTS = {"L1": "Overcast light.", "L2": "Midday sun.", "L3": "Late afternoon golden light.", "L4": "Rain squall."}
SIMGE = ("The Griffith Observatory stands close and large right behind the action, clearly recognizable, standing and "
         "untouched.")
ACILIS_TR = "su barajdan zaten caddeye, kameranın altına akıyor; altı kişi kameraya koşuyor"


def _reset():
    b5._MEMORY.clear()
    ks._LAST_ONAY_CAM.pop("baraj", None)


def _rec(sk, status="✅ Tamamlandı", shared=False):
    return {"status": status, "shared": shared, "date": "2027-01-01T10:00:00.000+00:00", "eksenler": json.dumps(
        {"event": hp.BARAJ_EVENT, "axes": {"mod": "baraj", "surum": "v5", "iskelet": sk, "cografya": "B12", "isik": "L1"}})}


def _scene(seed=1, records=None, **kw):
    return hp.baraj_build_scene(None, hp.BARAJ_EVENT, None, records, rng=random.Random(seed), **kw)


def _build(seed=1, records=None, **kw):
    return _scene(seed, records, **kw)["structure"]["baraj"]


class _Temiz(unittest.TestCase):
    def setUp(self):
        _reset()
        self.addCleanup(_reset)


class TestMetin(_Temiz):
    def test_all_72_prompts(self):
        """Hikâye birebir, simge TEK yerde (son cümle), G6/G7 yok, sınır içinde, bütün kapılar temiz."""
        rows = list(b5.combos(fit_only=False))
        self.assertEqual({k for k, _ in rows}, {("B12", k, m, f, li) for k in CAMS for m in MIDS for f in FINALS for li in LIGHTS})
        self.assertEqual(len(rows), 72)
        for (g, k, m, f, li), p in rows:
            with self.subTest(key=(k, m, f, li)):
                st, tl = b5.story(g, m, f), b5.tail(k, li, g)
                self.assertEqual(st, f"0-4s: {ACILIS} 4-9s: {MIDS[m]} 9-15s: {FINALS[f]}")
                self.assertTrue(tl.startswith(LIGHTS[li]))
                self.assertTrue(p.endswith(SIMGE))
                self.assertEqual(p.count("Griffith"), 1)
                self.assertNotIn("Filmed from", p)
                self.assertNotIn(ks.EYE_COMMON, p)
                self.assertLessEqual(len(p.split()), 230)
                self.assertLessEqual(len(p), 1400)
                tb = {"surum": "v5", "geo": g, "camera": k, "mid": m, "final": f, "light": li, "iskelet": f"{k}|{m}|{f}",
                      "story": st}
                info = {"prompt": p, "story": st, "style_suffix": tl}
                self.assertEqual(b5.issues(tb, info), [])
                self.assertEqual(cp.submit_issues({"baraj": tb}, info), [])
                self.assertEqual(ds.issues(p, "baraj"), [])
                self.assertEqual(ak.opening_issues(ak.opening_of(p)) + ak.opening_warnings(p), [])
                self.assertEqual(ak.opening_kind(p), "durum")
                self.assertEqual([x.group(0) for x in h1.YASAK_FIIL_RX.finditer(st)], [])

    def test_event_gate_all_72(self):
        """Olay kontrolü (main.py, Kie'den önce): 72 birleşimin hepsi geçer; eşanlam yalnız barajda, kapı hâlâ çalışır."""
        for (g, k, m, f, li), p in b5.combos(fit_only=False):
            self.assertEqual(pg.event_fidelity_issues(hp.BARAJ_EVENT, b5.story(g, m, f)), [], (m, f))
        for v in ds.all_views():
            if v["key"] != "baraj":
                self.assertFalse(any("torn-open, towering concrete dam" in p for _, p in v["prompts"]()), v["key"])
        self.assertTrue(pg.event_fidelity_issues(hp.BARAJ_EVENT, "A wall of floodwater pours down a street."))

    def test_gate_requires_new_opening_and_single_landmark(self):
        tb = {"surum": "v5", "geo": "B12", "camera": "K1", "mid": "M1", "final": "F1", "light": "L1", "iskelet": "K1|M1|F1"}
        st, tl = b5.story("B12", "M1", "F1"), b5.tail("K1", "L1", "B12")
        req = " | ".join(b5.required("K1", "B12"))
        for eski in ("people run down the street below", "from the very first frame a section of its wall bursts open"):
            self.assertNotIn(eski, req)
            self.assertIn(eski, hp.BARAJ_V3_REQUIRED)   # v3/v4 listesi aynen
        for parca in ("already pouring", "right below the camera, big in frame", "Six people already sprint toward the camera"):
            bozuk = st.replace(parca, "x")
            self.assertNotEqual(bozuk, st)
            out = b5.issues(tb, {"prompt": f"{bozuk} {tl}", "story": bozuk, "style_suffix": tl})
            self.assertTrue(any("eksik" in x for x in out), (parca, out))
        iki = f"{st} {tl} Griffith Observatory"
        self.assertIn("simge tek yerde geçmiyor (2)", b5.issues(tb, {"prompt": iki, "story": st, "style_suffix": tl}))

    def test_eye_cameras_passive_only_here(self):
        self.assertEqual(b5.menu_cameras(), CAMS)
        self.assertEqual(ks.eye_cams("baraj"), [])
        self.assertEqual({s.split("|")[0] for s in b5.skeletons()}, set(CAMS))
        for k in ("G6", "G7"):
            self.assertNotIn(k, b5.CAMERAS)
            self.assertTrue(ks.EYE_PASIF_NEDEN["baraj"][k])
            with self.assertRaises(es.StructureError):
                _build(camera=k)
        for key in ("hat1:meteor", "hat1:dalga", "dalga24"):
            self.assertEqual(ks.eye_cams(key), ["G6", "G7"])

    def test_v4_unchanged(self):
        t = _scene(surum="v4")["prompt"]
        self.assertIn("a section of its wall bursts open and a wall of foaming floodwater pours out, while people run down "
                      "the street below", t)


class TestKoruma(_Temiz):
    def test_choice_kept(self):
        """Seçilen kamera: re-roll'da, son üretimlerde kullanılmışken ve paylaşılmışken aynı; diğer eksenler döner."""
        for k in CAMS:
            son2 = [_rec(f"{k}|M1|F1", shared=True), _rec(f"{k}|M2|F2")]
            for recs in (None, son2):
                _reset()
                with self.subTest(kamera=k, kayit=bool(recs)):
                    runs = [_build(s, recs, camera=k, geo="B12" if s % 2 else None) for s in range(8)]
                    self.assertEqual({r["camera"] for r in runs}, {k})
                    self.assertGreater(len({r["iskelet"] for r in runs}), 1)
                    for r in runs:
                        self.assertIn("menüden seçildi, re-roll'da korunur", r["lines"])
                        self.assertFalse(recs and r["iskelet"] == f"{k}|M1|F1")   # paylaşılmış iskelet gelmez

    def test_kept_even_if_everything_shared(self):
        recs = [_rec(s, shared=True) for s in b5.skeletons()]
        for k in CAMS:
            self.assertEqual(_build(3, recs, camera=k)["camera"], k)

    def test_random_rotates(self):
        cams = [_build(s)["camera"] for s in range(15)]
        self.assertTrue(all(a != b for a, b in zip(cams, cams[1:])), cams)
        self.assertEqual(set(cams), set(CAMS))
        _reset()
        self.assertNotIn("menüden seçildi", _build()["lines"])
        for s in range(20):   # son 2 üretimin kamerası 🎲'de elenir
            _reset()
            self.assertEqual(_build(s, [_rec("K1|M1|F1"), _rec("K3|M1|F1")])["camera"], "K4")

    def test_invalid_and_unfit_stop(self):
        for bad in ("K2", "K5", "G6"):
            with self.assertRaises(es.StructureError):
                _build(camera=bad)
        with patch.object(hp, "BARAJ_MAX_WORDS", 100), self.assertRaisesRegex(es.StructureError, "sığmıyor"):
            _build(camera="K4")

    def test_last_camera(self):
        self.assertIsNone(km.last_camera("baraj", None))
        self.assertEqual(km.last_camera("baraj", [_rec("K3|M1|F1"), _rec("K4|M1|F1", "❌ İptal")]), "K3")
        self.assertEqual(km.domain_of("baraj"), hp.BARAJ_DOMAIN)

    def test_pipeline(self):
        """Seçim üretim hattından geçer, Kie öncesi son denetim temiz, GPT yok."""
        for k in CAMS:
            with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT"))), \
                    patch.object(cp, "record_story_source", lambda e: None):
                d = asyncio.run(pg.generate_creative_prompts(
                    {"domain": hp.BARAJ_DOMAIN, "event": hp.BARAJ_EVENT, "baraj": True, "baraj_geo": "B12", "mod_cam": k,
                     "used_combos": [], "recent_topics": []}))
            sc = d["scenes"][0]
            self.assertEqual(d["structure"]["baraj"]["camera"], k)
            self.assertEqual(cp.submit_issues(d["structure"], {x: sc[x] for x in ("prompt", "story", "style_suffix")}), [])


class TestMenu(_Temiz):
    def setUp(self):
        super().setUp()
        self.produce = AsyncMock()
        for name, value in (("produce", self.produce), ("_production_lock", asyncio.Lock()),
                            ("mod_last_camera", AsyncMock(return_value="K1"))):
            p = patch.object(bot, name, value)
            p.start()
            self.addCleanup(p.stop)

    def test_screens(self):
        self.assertEqual(_click("uret:bj")[1], [("💧 Baraj yıkılır", "uret:bje"), ("🔙 Geri", "uret:back")])
        text, rows = _click("uret:bje")
        self.assertIn("Hangi coğrafya?", text)
        self.assertEqual(rows, [("🇺🇸 Los Angeles", "uret:bjg:B12"), ("🎲 Rastgele", "uret:bjg:r"), ("🔙 Geri", "uret:bj")])
        text, rows = _click("uret:bjg:B12")
        self.assertIn("Hangi kamera?", text)
        self.assertEqual(rows, [("Çatı terası ✓ son", "uret:bjk:B12:K1"), ("Nehir kenarı üst kat", "uret:bjk:B12:K3"),
                                ("Karşı köşe üst kat", "uret:bjk:B12:K4"), ("🎲 Rastgele", "uret:bjk:B12:r"),
                                ("🔙 Geri", "uret:bje")])
        self.assertEqual(_click("uret:bjk:B12:K4")[1], [("✅ Üret", "uret:bjok:B12:K4"), ("❌ İptal", "uret:x")])
        self.produce.assert_not_awaited()

    def test_confirm_and_onay_text(self):
        secili, rastgele = _click("uret:bjk:B12:K3")[0], _click("uret:bjk:r:r")[0]
        for t in (secili, rastgele):
            self.assertIn("Açılış: " + ACILIS_TR, t)
            for ad in ("K1 çatı terası", "K3 nehir kenarı", "K4 karşı köşedeki"):
                self.assertIn(ad, t)
            for yok in ("K2", "yamaç", "G6", "G7", "iki gruptan"):
                self.assertNotIn(yok, t)
        self.assertIn("K3 Nehir kenarı üst kat (menüden, re-roll'da korunur)", secili)
        self.assertIn("Kamera: 🎲 Rastgele", rastgele)
        lines = _build(camera="K4")["lines"]
        self.assertIn("Açılış (0-4s): " + ACILIS_TR, lines)
        self.assertIn("kamera K1 / K3 / K4", lines)
        self.assertNotIn("K2", lines)

    def test_every_choice_reaches_produce(self):
        for g in ("B12", "r"):
            for k in CAMS + ["r"]:
                self.produce.reset_mock()
                _click(f"uret:bjok:{g}:{k}")
                kw = self.produce.await_args.kwargs
                self.assertEqual((kw["baraj"], kw["baraj_geo"], kw["mod_cam"]),
                                 (True, None if g == "r" else g, None if k == "r" else k))

    def test_old_and_bad_buttons_never_produce(self):
        self.assertIn("Hangi kamera?", _click("uret:bjok:B12")[0])   # eski mesajdaki kamerasız ✅ Üret
        for bad in ("bjg", "bjg:B1", "bjg:B12:K1", "bjk", "bjk:B12", "bjk:B12:K2", "bjk:B12:G6", "bjok", "bjok:B1:K1",
                    "bjok:B12:G7", "bjok:B12:K1:x"):
            self.assertIn("Geçersiz seçim", _click("uret:" + bad)[0], bad)
        self.produce.assert_not_awaited()

    def test_choice_reaches_pipeline(self):
        run = AsyncMock(return_value={"success": False, "reason": "test"})
        with patch("main.run_pipeline", run):
            asyncio.run(bot._produce(AsyncMock(), 1, hp.BARAJ_DOMAIN, hp.BARAJ_EVENT, baraj=True, baraj_geo="B12",
                                     mod_cam="K1"))
        kw = run.await_args.kwargs
        self.assertEqual((kw["baraj"], kw["baraj_geo"], kw["mod_cam"]), (True, "B12", "K1"))


if __name__ == "__main__":
    unittest.main()
