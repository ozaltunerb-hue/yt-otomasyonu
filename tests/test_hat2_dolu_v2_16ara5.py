"""16 Ara 2026 (5) 🆕 Hat 2 yeşil supercell dolu v2: açılış güçlendirme + çeşitlendirme. GPT / Kie / Notion çağrısı yok.

Kamera K1-K3, coğrafya G1-G4, orta M1-M3, final F1-F2; 72 birleşimin hepsi 230 kelime / 1400 karakter içinde; ilk
cümlede huni yerde + ön camlar kırılıyor, build-up fiili yok; Rio'da okul otobüsü / tuğla yok; M/F tekrar önleme;
re-roll kamerayı korur, coğrafya/orta/final değişir; bot menüsü (coğrafya → kamera → onay → üret)."""
import asyncio
import os
import random
import sys
import unittest
from unittest.mock import AsyncMock, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.hat2 as h2   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
from core.creative_pipeline import submit_issues   # noqa: E402

MOD = "dolu_supercell"
BUILDUP = ("rises", "builds", "approaches", "forms", "begins", "starts", "gathers", "slowly", "drops")


def _reset():
    h2._MEMORY[MOD].clear()
    h2._LAST_ONAY.clear()
    ks._LAST_ONAY_CAM.clear()


def _rec(sc, status="✅ Yayınlandı"):
    return {"eksenler": sc["axes_json"], "status": status}


class TestCombos(unittest.TestCase):
    def setUp(self):
        _reset()

    def test_every_geo_camera_builds_within_limits(self):
        seen = set()
        for g in h2.GEOS:
            for k in h2.CAMERAS:
                for seed in range(6):
                    sc = h2.build_scene(MOD, rng=random.Random(seed), geo=g, camera=k)
                    tb = sc["structure"]["hat2"]
                    self.assertEqual((tb["geo"], tb["camera"]), (g, k))
                    p = sc["prompt"]
                    self.assertLessEqual(len(p.split()), 230, (g, k, tb["iskelet"]))
                    self.assertLessEqual(len(p), 1400, (g, k, tb["iskelet"]))
                    info = {"prompt": p, "story": sc["story"], "style_suffix": sc["style_suffix"]}
                    self.assertEqual(submit_issues(sc["structure"], info), [])
                    seen.add((g, k))
        self.assertEqual(len(seen), 10)   # 17 Ara toplu: + G5 Calgary; 22 Ara (Bahadır): K3 araba ön cam kamerası pasif (CAMERAS_PASIF)

    def test_all_72_fit(self):
        rows = list(h2.combos())
        self.assertEqual(len(rows), 5 * 2 * 3 * 2)   # 17 Ara toplu: + G5 Calgary; 22 Ara (Bahadır): K3 araba ön cam kamerası pasif (CAMERAS_PASIF)
        for g, k, a, b, p in rows:
            self.assertTrue(h2.fits(p), (g, k, a, b, len(p.split()), len(p)))

    def test_first_sentence(self):
        for g, k, a, b, p in h2.combos():
            first = ak.opening_of(p)
            self.assertEqual(first, h2.OPENING)
            for need in h2.OPENING_NEEDS:   # 17 Ara: ön cam kırılır + dönen huni (16 Ara (5): tornado already on ...)
                self.assertIn(need, first)
            for w in BUILDUP:
                self.assertNotRegex(first.lower(), rf"(?<![\w-]){w}(?![\w-])", w)
            self.assertEqual(ak.opening_issues(first), [])
            self.assertEqual(ak.contact_issues(first), [])
            self.assertEqual(list(h2.BUILDUP_RX.finditer(first)), [])

    def test_buildup_gate_catches(self):
        sc = h2.build_scene(MOD, rng=random.Random(1))
        bad = sc["structure"]["hat2"]["story"].replace("already reaches from the green cloud to the ground",
                                                       "slowly drops toward the ground")   # 2 Oca 2027 açılışı
        self.assertTrue(list(h2.BUILDUP_RX.finditer(ak.opening_of(bad))))

    def test_rio_no_school_bus_or_brick(self):
        for g, k, a, b, p in h2.combos():
            if g == "G4":
                self.assertNotIn("school bus", p.lower())
                self.assertNotIn("brick", p.lower())
                self.assertIn("Christ the Redeemer standing on the mountain peak high above the city", p)   # 17 Ara
                self.assertIn("Rio de Janeiro street", p)

    def test_texts(self):
        self.assertIn("Golf-ball hail", h2.HAIL)   # dolu boyutu aynı (2 Oca 2027: yeni cümle)
        self.assertEqual(h2.GEOS["G2"]["desc"], "a very tall black stepped skyscraper with two antennas")
        self.assertEqual(h2.GEOS["G1"]["desc"], "a tall concrete tower topped by a lattice ball")
        self.assertEqual(h2.GEOS["G3"]["desc"], "a tall white stone obelisk")
        self.assertEqual(h2.STYLE, "Ordinary civilians in everyday clothes. Hail keeps shattering glass the whole time. "   # 2 Oca 2027
                                   "Real time, never slow motion, people run at full speed. Raw natural light, never glossy or CGI. No readable signs, text or flags."
                                   " The tornado is a clearly visible rotating funnel, never a smoke cloud.")   # 17 Ara
        for k, cam in h2.CAMERAS.items():
            self.assertTrue(cam.endswith("the camera never pans, turns or follows; one continuous shot, no zoom, "
                                         "no cuts."), k)
            self.assertIn("at chest height, steady", cam)
        self.assertTrue(h2.CAMERAS["K1"].startswith("Filmed from the open rear door of a car parked right behind the "
                                                    "pickup, at chest height, steady"))
        # 22 Ara (Bahadır): K3 araba ön cam kamerası pasif (CAMERAS_PASIF)
        self.assertNotIn("K3", h2.CAMERAS)
        self.assertIn("hailstones hit the windshield in front of the lens", h2.CAMERAS_PASIF["K3"]["text"])
        for mid in h2.MIDS.values():
            # 2 Oca 2027: sürekli hortum hasarı (22 Ara'da "topples a row of power poles" idi)
            self.assertIn("behind, the funnel flings cars and uprooted trees through the air", mid)
        for mid in h2.MIDS_ESKI_22ARA.values():
            self.assertIn("the funnel keeps tearing roofs apart", mid)
        for g, k, a, b, p in h2.combos():
            self.assertIn("Six people already sprint toward the camera, nobody standing still.", p)   # 2 Oca 2027
            self.assertIn("No explosions, fire or mushroom clouds; the funnel never reaches the camera", p)
            self.assertNotIn("In the final seconds", p)
            self.assertNotIn("in the background", p)
            if g == "G4":   # 17 Ara: Rio istisnası ("right behind the street" asla)
                self.assertNotIn("right behind the street", p)
            else:
                self.assertIn("close and large right behind the street, clearly recognizable and untouched.", p)
            self.assertIn("No readable signs, text or flags.", p)
            rest = p.replace("No explosions, fire or mushroom clouds", "")
            self.assertNotRegex(rest.lower(), r"explo|fireball|mushroom|\bfire\b|flames")

    def test_issues_catch_tampering(self):
        sc = h2.build_scene(MOD, rng=random.Random(3))
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertTrue(submit_issues(sc["structure"], {**info, "prompt": sc["prompt"] + " x"}))
        tb = dict(sc["structure"]["hat2"], mid="M9")
        self.assertTrue(h2.issues({"hat2": tb}, info))


class TestRepeat(unittest.TestCase):
    def setUp(self):
        _reset()

    def test_memory_mid_final_no_repeat(self):
        sks = []
        for seed in range(30):
            sks.append(h2.build_scene(MOD, rng=random.Random(seed))["structure"]["hat2"]["iskelet"])
        mids = [s.split("|")[1] for s in sks]
        finals = [s.split("|")[2] for s in sks]
        for i in range(2, len(sks)):
            self.assertNotIn(mids[i], mids[i - 2:i], sks)   # 3 orta: son 2 elenir
        for i in range(1, len(sks)):
            self.assertNotEqual(finals[i], finals[i - 1], sks)   # 2 final: kademeli, art arda aynı gelmez

    def test_notion_history_used(self):
        recs = []
        for seed in range(12):
            h2._MEMORY[MOD].clear()   # Notion yolu: süreç hafızası değil kayıtlar
            sc = h2.build_scene(MOD, records=list(recs), rng=random.Random(seed), history_source="notion")
            tb = sc["structure"]["hat2"]
            prev = [h2.history(recs, MOD)[i]["iskelet"].split("|") for i in range(-2, 0)] if len(recs) >= 2 else []
            self.assertNotIn(tb["mid"], [x[1] for x in prev])
            if prev:
                self.assertNotEqual(tb["final"], prev[-1][2])
                self.assertNotEqual(tb["camera"], prev[-1][0])   # 🎲 kamera: son üretim elenir
            self.assertFalse(tb["reroll"])
            recs.append(_rec(sc))
        cancelled = [dict(r, status="❌ İptal") for r in recs]
        self.assertEqual(h2.history(cancelled, MOD), [])   # iptaller sayılmaz

    def test_reroll_keeps_camera_changes_geo_mid_final(self):
        recs = []
        for seed in range(15):
            first = h2.build_scene(MOD, records=list(recs), rng=random.Random(seed), camera="K2")["structure"]["hat2"]
            # ❌ İptal → Notion geçmişine sayılmaz; aynı düğme (kamera K2) tekrar basılır = re-roll
            second = h2.build_scene(MOD, records=list(recs), rng=random.Random(seed + 100),
                                    camera="K2")["structure"]["hat2"]
            self.assertTrue(second["reroll"])
            self.assertEqual(second["camera"], "K2")
            self.assertNotEqual(second["geo"], first["geo"])
            self.assertNotEqual(second["mid"], first["mid"])
            self.assertNotEqual(second["final"], first["final"])
            self.assertIn("re-roll", second["lines"])
            recs.append({"eksenler": h2.build_scene(MOD, records=list(recs), rng=random.Random(seed + 200),
                                                    camera="K2")["axes_json"], "status": "✅"})

    def test_menu_geo_kept_on_reroll(self):
        a = h2.build_scene(MOD, records=[], rng=random.Random(1), geo="G4")["structure"]["hat2"]
        b = h2.build_scene(MOD, records=[], rng=random.Random(2), geo="G4")["structure"]["hat2"]
        self.assertEqual((a["geo"], b["geo"]), ("G4", "G4"))   # menü seçimi elenmez
        self.assertNotEqual(a["camera"], b["camera"])   # 🎲 kamera: re-roll'un kamerası elenir
        self.assertNotEqual((a["mid"], a["final"]), (b["mid"], b["final"]))

    def test_last_camera(self):
        sc = h2.build_scene(MOD, rng=random.Random(1), camera="K2")   # 22 Ara (Bahadır): K3 araba ön cam kamerası pasif (CAMERAS_PASIF)
        self.assertEqual(km.last_camera("hat2:dolu_supercell", None), "K2")
        self.assertEqual(km.last_camera("hat2:dolu_supercell", [_rec(sc)]), "K2")
        with self.assertRaises(Exception):
            h2.build_scene(MOD, rng=random.Random(1), camera="K3")


class TestBotFlow(unittest.TestCase):
    def setUp(self):
        _reset()

    def _q(self):
        q = MagicMock()
        q.edit_message_text = AsyncMock()
        return q

    def _buttons(self, q):
        kb = q.edit_message_text.call_args.kwargs["reply_markup"]
        return [(b.text, b.callback_data) for row in kb.inline_keyboard for b in row]

    def test_steps(self):
        q = self._q()
        from unittest.mock import patch
        with patch.object(bot, "mod_last_camera", AsyncMock(return_value="K2")):
            asyncio.run(bot._on_hat2(q, MagicMock(), "h2m", ["h2d"], bot.default_cfg()))
            btn = self._buttons(q)
            self.assertEqual([t for t, _ in btn][:4], ["🇺🇸 Dallas · Reunion Tower", "🇺🇸 Chicago · Willis Tower",
                                                     "🇺🇸 Washington DC · Anıt", "🇧🇷 Rio · Kurtarıcı İsa"])
            self.assertIn(bot.RANDOM_LABEL, [t for t, _ in btn])
            self.assertTrue(btn[0][1].endswith("h2g:h2d:G1"))
            asyncio.run(bot._on_hat2(q, MagicMock(), "h2g", ["h2d", "G4"], bot.default_cfg()))
            btn = self._buttons(q)
            self.assertEqual(btn[0][0], "Arka kapı (göğüs hizası)")   # K1 ilk seçenek
            self.assertIn("Dükkân saçağı ✓ son", [t for t, _ in btn])
            self.assertNotIn("Araba içi", [t for t, _ in btn])   # 22 Ara: K3 (araba ön camı) pasif, menüde yok
            self.assertTrue(btn[0][1].endswith("h2k:h2d:G4:K1"))
            self.assertIn("Rio de Janeiro", q.edit_message_text.call_args.args[0])
            asyncio.run(bot._on_hat2(q, MagicMock(), "h2k", ["h2d", "G4", "K2"], bot.default_cfg()))
            text = q.edit_message_text.call_args.args[0]
            self.assertIn("Christ the Redeemer", text)
            self.assertIn("Dükkân saçağı (menüden", text)
            self.assertTrue(self._buttons(q)[0][1].endswith("h2ok:h2d:G4:K2"))
            for bad in (("h2g", ["h2d", "G9"]), ("h2k", ["h2d", "G1", "K7"]), ("h2k", ["h2d", "G1", "K3"]), ("h2ok", ["h2d", "G1", "K1", "x"]),
                        ("h2m", ["h2d", "G1"])):
                asyncio.run(bot._on_hat2(q, MagicMock(), bad[0], bad[1], bot.default_cfg()))
                self.assertIn("Geçersiz", q.edit_message_text.call_args.args[0], bad)

    def test_produce_args(self):
        from unittest.mock import patch
        for args, want in ((["h2d", "G2", "K2"], ("G2", "K2")),   # 22 Ara (Bahadır): K3 araba ön cam kamerası pasif (CAMERAS_PASIF) (["h2d", bot.RANDOM_ID, bot.RANDOM_ID], (None, None)),
                           (["h2d", "K1"], (None, "K1")), (["h2d"], (None, None))):   # son ikisi eski düğmeler
            q = self._q()
            with patch.object(bot, "produce", AsyncMock()) as prod, \
                    patch.object(bot, "_production_lock", asyncio.Lock()), \
                    patch.object(bot, "_allowed_chat", MagicMock(return_value=1)):
                asyncio.run(bot._on_hat2(q, MagicMock(), "h2ok", args, bot.default_cfg()))
            kw = prod.await_args.kwargs
            self.assertEqual((kw["hat2"], kw["hat2_geo"], kw["mod_cam"]), (MOD,) + want, args)

    def test_label_and_pipeline_kwargs(self):
        self.assertEqual(bot.selection_label(h2.MODES[MOD]["event"]), "🆕 Hat 2 / 🧊 DOLU · YEŞİL SUPERCELL")
        self.assertEqual(bot.selection_label(h2.MODES[MOD]["event_eski_16ara5"]),
                         "🆕 Hat 2 / 🧊 DOLU · YEŞİL SUPERCELL")
        import inspect
        import main
        self.assertIn("hat2_geo", inspect.signature(main.run_pipeline).parameters)
        # bot.produce sarmalı (*args/**kwargs); hat2_geo'nun gerçek üretime geçişi test_hat2_onay_16ara4 akışında (G1)


class TestPromptGenerator(unittest.TestCase):
    def setUp(self):
        _reset()

    def test_config_geo_camera_and_history(self):
        import core.prompt_generator as pg
        sc0 = h2.build_scene(MOD, rng=random.Random(5), geo="G1", camera="K1")
        _reset()
        loader = MagicMock(return_value=[_rec(sc0)])
        cfg = {"hat2": MOD, "hat2_geo": "G3", "mod_cam": "K2", "axes_loader": loader, "domain": h2.DOMAIN,
               "event": h2.MODES[MOD]["event"]}
        from unittest.mock import patch
        with patch.object(h2, "build_scene", wraps=h2.build_scene) as spy:
            out = asyncio.run(pg.generate_creative_prompts(cfg))
        loader.assert_called_once_with(h2.DOMAIN)
        args, kw = spy.call_args
        self.assertEqual(args[0], MOD)
        self.assertEqual(args[1], [_rec(sc0)])
        self.assertEqual((kw["geo"], kw["camera"], kw["history_source"]), ("G3", "K2", "notion"))
        prompt = out["scenes"][0]["prompt"]
        self.assertIn("Washington Monument", prompt)
        self.assertIn("awning of a shop doorway", prompt)


if __name__ == "__main__":
    unittest.main()
