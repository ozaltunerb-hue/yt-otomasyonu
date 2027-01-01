"""1 Oca 2027 (Bahadır): ⭐ Hit kalıbı · 24 Eylül düğmesi → coğrafya → kamera → onay → üretim. Seçim prompt'a aynen
gider; 🎲 yalnız kullanıcı seçerse. Ağ yok: GPT, Kie, Notion, Telegram sahte."""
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
import core.creative_pipeline as cp   # noqa: E402
import core.dalga24_menu as dm   # noqa: E402
import core.event_structure as es   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
from test_hit_dugmeleri_1oca import _click   # noqa: E402

DOMAIN = "urban_city_disasters"
DI = str(bot.DOMAIN_KEYS.index(DOMAIN))
EI = str(bot.domain_events(DOMAIN).index(es.TIDAL))
GEOS = ["D7", "D10", "D11", "D12"]
CAMS = ["K1", "K2", "K3", "G6", "G7"]


def _reset():
    hp._DZ2_MEMORY.clear()
    es._BEAT_MEMORY.pop(es.TIDAL, None)
    ks._LAST_ONAY_CAM.pop("dalga24", None)


def _gen(seed=1, **extra) -> dict:
    random.seed(seed)
    return asyncio.run(pg.generate_creative_prompts({"domain": DOMAIN, "event": es.TIDAL, "dalga24": True,
                                                     "used_combos": [], "recent_topics": [], **extra}))


class _Temiz(unittest.TestCase):
    def setUp(self):
        _reset()
        self.addCleanup(_reset)
        p = patch.object(cp, "record_story_source", lambda entry: None)
        p.start()
        self.addCleanup(p.stop)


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
        text, rows = _click(f"uret:dz:{DI}:{EI}")
        self.assertEqual(text, "⭐ Hit kalıbı · 24 Eylül\nHangi coğrafya?")
        self.assertEqual(rows, [("🇵🇹 Lizbon", f"uret:dzg:{DI}:{EI}:D7"), ("🇺🇸 New York", f"uret:dzg:{DI}:{EI}:D10"),
                                ("🇺🇸 San Francisco", f"uret:dzg:{DI}:{EI}:D11"), ("🇧🇷 Rio", f"uret:dzg:{DI}:{EI}:D12"),
                                ("🎲 Rastgele", f"uret:dzg:{DI}:{EI}:r"), ("🔙 Geri", f"uret:e:{DI}:{EI}")])
        text, rows = _click(f"uret:dzg:{DI}:{EI}:D10")
        self.assertIn("Coğrafya: D10 New York · simge: Statue of Liberty\nHangi kamera?", text)
        self.assertEqual([t for t, _ in rows], ["⬆️ Yüksek ▾", "Hit kamerası", "Karşı köşe teras ✓ son", "Cadde çatısı",
                                               "👁 Göz hizası ▾", "Yamaç yolundaki araba", "Tepe kafesi", "🎲 Rastgele",
                                               "🔙 Geri"])
        self.assertEqual(rows[-1][1], f"uret:dz:{DI}:{EI}")
        text, rows = _click(f"uret:dzk:{DI}:{EI}:D10:K2")
        self.assertIn("Coğrafya: D10 New York", text)
        self.assertIn("K2 Karşı köşe teras", text)
        self.assertEqual(rows[0], ("✅ Üret", f"uret:dzok:{DI}:{EI}:D10:K2"))
        self.produce.assert_not_awaited()

    def test_every_choice_reaches_produce(self):
        for g in GEOS + ["r"]:
            for k in CAMS + ["r"]:
                self.produce.reset_mock()
                _click(f"uret:dzok:{DI}:{EI}:{g}:{k}")
                kw = self.produce.await_args.kwargs
                self.assertEqual((kw["dalga24"], kw["dalga24_geo"], kw["mod_cam"]),
                                 (True, None if g == "r" else g, None if k == "r" else k))

    def test_codes_unique(self):
        data = [d for _, d in _click(f"uret:dz:{DI}:{EI}")[1]]
        for g in GEOS + ["r"]:
            data += [d for t, d in _click(f"uret:dzg:{DI}:{EI}:{g}")[1] if "▾" not in t and "Geri" not in t]
        self.assertEqual(len(data), len(set(data)))
        self.assertTrue(all(len(d.encode()) <= 64 for d in data))

    def test_old_and_bad_buttons_never_produce(self):
        """Eski mesajdaki seçimsiz ✅ Üret sessizce rastgele üretmez, coğrafya ekranını açar."""
        self.assertIn("Hangi coğrafya?", _click(f"uret:dzok:{DI}:{EI}")[0])
        for bad in (f"dzg:{DI}:{EI}:D8", f"dzg:{DI}:{EI}", f"dzk:{DI}:{EI}:D10:K4", f"dzk:{DI}:{EI}:D10",
                    f"dzok:{DI}:{EI}:D10", f"dzok:{DI}:{EI}:D1:K1", "dz:0:0", f"dz:{DI}"):
            self.assertIn("Geçersiz seçim", _click("uret:" + bad)[0], bad)
        self.produce.assert_not_awaited()


class TestPrompt(_Temiz):
    def test_choice_in_prompt(self):
        """Her coğrafya × kamera: prompt seçimi taşır, mevcut kalıpla bayt bayt aynıdır, sınıra sığar."""
        self.assertEqual((dm.geos(), dm.cameras()), (GEOS, CAMS))
        for g in GEOS:
            self.assertEqual(dm.cameras(g), CAMS)
            for k in CAMS:
                with self.subTest(geo=g, kamera=k):
                    d = _gen(dalga24_geo=g, mod_cam=k)
                    dz, p = d["structure"]["dalga24"], d["scenes"][0]["prompt"]
                    self.assertEqual((dz["geo"], dz["camera"]), (g, k))
                    self.assertIn(hp.DALGA24_V2["geos"][g]["place"], p)
                    self.assertIn(hp.dalga24_v2_landmark_line(g), p)
                    self.assertIn(hp.dalga24_v2_camera(k, g), p)
                    self.assertEqual(p, hp.dalga24_v2_prompt(g, k, dz["layout"], dz["final"], dz["light"]))
                    self.assertLessEqual(len(p.split()), 230)
                    self.assertLessEqual(len(p), 1400)

    def test_choice_kept_on_repeat_and_shared(self):
        """Aynı seçim art arda ve (kamera, coğrafya) paylaşılmış olsa da korunur; iskelet değişir."""
        runs = [_gen(s, dalga24_geo="D10", mod_cam="K1")["structure"]["dalga24"] for s in range(6)]
        self.assertEqual({(r["geo"], r["camera"]) for r in runs}, {("D10", "K1")})
        self.assertEqual(len({r["iskelet"] for r in runs}), 6)
        recs = [{"shared": True, "eksenler": json.dumps({"event": es.TIDAL, "axes": {
            "mod": "dalga24", "surum": "v2", "iskelet": "K1|S1|F1", "cografya": "D10"}})}]
        dz = _gen(dalga24_geo="D10", mod_cam="K1", axes_loader=lambda dom: recs)["structure"]["dalga24"]
        self.assertEqual((dz["geo"], dz["camera"]), ("D10", "K1"))
        self.assertNotEqual(dz["iskelet"], "K1|S1|F1")

    def test_partial_random(self):
        self.assertGreater(len({_gen(s, dalga24_geo="D12")["structure"]["dalga24"]["camera"] for s in range(6)}), 1)
        runs = [_gen(s, mod_cam="G7")["structure"]["dalga24"] for s in range(6)]
        self.assertEqual({r["camera"] for r in runs}, {"G7"})
        self.assertGreater(len({r["geo"] for r in runs}), 1)
        self.assertEqual(dm.geos(), GEOS)   # daraltma modülün listelerine sızmaz

    def test_full_random_is_old_path(self):
        with patch.object(dm, "apply", side_effect=AssertionError("menü yolu")):
            self.assertEqual(_gen()["structure"]["dalga24"]["surum"], "v2")

    def test_invalid_choice_stops(self):
        for bad in ({"dalga24_geo": "D8"}, {"mod_cam": "K4"}):
            with self.assertRaises(es.StructureError):
                _gen(**bad)

    def test_last_camera(self):
        self.assertIsNone(km.last_camera("dalga24", None))
        _gen(mod_cam="K3")
        self.assertEqual(km.last_camera("dalga24", None), "K3")
        rec = lambda k, st: {"status": st, "eksenler": json.dumps({"event": es.TIDAL, "axes": {   # noqa: E731
            "mod": "dalga24", "surum": "v2", "iskelet": f"{k}|S1|F1", "cografya": "D7"}})}
        self.assertEqual(km.last_camera("dalga24", [rec("G6", "ok"), rec("K1", "❌ İptal")]), "G6")
        self.assertEqual(km.domain_of("dalga24"), DOMAIN)


class TestPipeline(_Temiz):
    def test_bot_to_kie(self):
        """bot._produce → run_pipeline → Kie'ye giden prompt (Kie sahte): seçilen coğrafya ve kamera."""
        import main
        from test_tur29_infra import TestPipelineTur29, _Reporter
        runner = AsyncMock(return_value={"success": False, "reason": "cancelled"})
        with patch.object(bot.pipeline, "run_pipeline", runner), patch.object(bot, "_production_lock", asyncio.Lock()):
            _click(f"uret:dzok:{DI}:{EI}:D11:K3")
        kw = {k: runner.await_args.kwargs[k] for k in ("dalga24", "dalga24_geo", "mod_cam")}
        self.assertEqual(kw, {"dalga24": True, "dalga24_geo": "D11", "mod_cam": "K3"})

        async def fake_gen(config):
            cfg = {k: v for k, v in config.items() if k not in ("axes_loader", "caption_loader")}
            return await pg.generate_creative_prompts({**cfg, "domain": DOMAIN})
        t = TestPipelineTur29("test_test_mode_never_uploads_and_archives_full_meta")
        t.setUp()
        try:
            orig = main.run_pipeline

            async def run_with(**k):
                return await orig(**k, **kw)
            with patch.object(main, "run_pipeline", run_with):
                r = t.run_pipe(gen=AsyncMock(side_effect=fake_gen), reporter=_Reporter(approve=True, needs_approval=True),
                               event=es.TIDAL)
        finally:
            t.doCleanups()
        self.assertTrue(r["success"], r)
        sent = t.create.await_args.args[1]
        self.assertIn("the Golden Gate Bridge behind", sent)
        self.assertIn(hp.dalga24_v2_camera("K3", "D11"), sent)


if __name__ == "__main__":
    unittest.main()
