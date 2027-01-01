"""1 Oca 2027 (9) (Bahadır): ⛰️ heyelan Hit kopyası (Positano, Rio, Los Angeles) ilk saniye metni + kamera seçimi koruması.
Metinler burada koddan bağımsız, elle yazılı. Positano'nun tam metin kilidi: tests/test_amalfi_birebir_kilidi.py."""
import asyncio
import json
import os
import random
import sys
import unittest
from unittest.mock import AsyncMock, patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bot
import core.acilis_kapisi as ak
import core.dolu_sahne as ds
import core.hat1 as h1
from core.prompt_generator import event_fidelity_issues
from test_tur29_infra import _context, _update

M = "heyelan"
ILK = {
    "L10": "A massive brown torrent already churns down the main street right below the camera in a drenched hillside neighborhood of Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above the sea, below a church with a majolica-tiled dome.",
    "L9": "A massive brown torrent already churns down the main street right below the camera in a drenched Rio de Janeiro hillside neighborhood of colorful painted concrete houses stacked up the hillside below the Christ the Redeemer statue.",
    "L8": "A massive brown torrent already churns down the main street right below the camera in the drenched Los Angeles hills of stucco houses with red tile roofs.",
}
IKINCI = ("Seven villagers already sprint toward the camera as the wall of mud, logs, and rocks slams into houses, ripping "
          "through fences and sweeping away a parked {v}, chaos still unfolding.")
MENU = {"L10": ["K1", "K2"], "L9": ["K1", "K2", "K4", "K5", "G2"], "L8": ["K1", "K2", "K4", "K5", "G2"]}
ALT, ON = "right below the camera", "right in front of the camera"


def _kayit(geo, arac, kamera):
    ev = h1.MODES[M]["event"]
    return {"eksenler": json.dumps({"event": ev, "axes": {"mod": "hat1_heyelan", "surum": h1.surum_of(M), "cografya": geo,
                                                          "beat": "F_HIT", "arac": arac, "kamera": kamera}}),
            "status": "", "shared": True}


class TestMetin(unittest.TestCase):
    def setUp(self):
        h1._MEMORY[M].clear()
        self.addCleanup(h1._MEMORY[M].clear)

    def test_stories_verbatim_and_gates(self):
        n = 0
        for g, cams in MENU.items():
            for k in cams:
                for v in h1.vehicles(M, g):
                    ilk = ILK[g].replace(ALT, ON) if k == "G2" else ILK[g]
                    st, p = h1.story(M, g, "F_HIT", v, k), h1.prompt(M, g, "F_HIT", v, k)
                    self.assertEqual(st, f"{ilk} {IKINCI.format(v=v)}")
                    self.assertEqual((p.count(ALT), p.count(ON)), (0, 1) if k == "G2" else (1, 0))
                    self.assertLessEqual(len(p.split()), 230)
                    self.assertLessEqual(len(p), 1400)
                    self.assertTrue(h1.fits(M, g, "F_HIT", v, k))
                    self.assertEqual(ak.opening_kind(p), "durum")
                    self.assertEqual(ak.opening_issues(ak.opening_of(p)) + ds.issues(p, "hat1:heyelan")
                                     + event_fidelity_issues(h1.MODES[M]["event"], st), [])
                    n += 1
        self.assertEqual(n, 42)

    def test_la_landmark_only_in_style_line(self):
        for k in MENU["L8"]:
            self.assertNotIn("Griffith", h1.story(M, "L8", "F_HIT", "sedan", k))
            self.assertEqual(h1.prompt(M, "L8", "F_HIT", "sedan", k).count("Griffith Observatory"), 1)

    def test_onay_text(self):
        self.assertIn("çamur ilk karede kameranın altından akıyor, yedi kişi kameraya koşuyor",
                      bot.hat1_confirm_text(M, None, "L9"))
        for k, yer in (("K1", "altından"), ("G2", "önünden")):
            li = h1.build_scene(M, [], geo="L9", camera=k)["structure"]["hat1"]["lines"]
            self.assertIn(f"Açılış: çamur ilk karede kameranın {yer} akıyor, yedi kişi kameraya koşuyor", li)
        self.assertEqual([m for m in h1.MODES if h1.MODES[m].get("acilis_tr")], [M])


class TestKameraSecimi(unittest.TestCase):
    def setUp(self):
        h1._MEMORY[M].clear()
        self.addCleanup(h1._MEMORY[M].clear)

    def _click(self, data):
        upd = _update(data=data)
        with patch.object(bot, "hat1_last_camera", AsyncMock(return_value=None)):
            asyncio.run(bot.on_callback(upd, _context()))
        call = upd.callback_query.edit_message_text.await_args
        return call.args[0], [b.callback_data for r in call.kwargs["reply_markup"].inline_keyboard for b in r]

    def test_menu_and_click_reaches_production(self):
        for g, cams in MENU.items():
            text, cbs = self._click(f"uret:h1g:h1l:{g}")
            self.assertIn("Hangi kamera?", text)
            self.assertEqual([c.split(":")[-1] for c in cbs if c.startswith("uret:h1k:")], [*cams, "r"])
            for k in [*cams, "r"]:
                _, cbs = self._click(f"uret:h1k:h1l:{g}:{k}")
                self.assertIn(f"uret:h1ok:h1l:{g}:{k}", cbs)
                prod = AsyncMock()
                with patch.object(bot, "produce", prod), patch.object(bot, "_production_lock", asyncio.Lock()):
                    asyncio.run(bot.on_callback(_update(data=f"uret:h1ok:h1l:{g}:{k}"), _context()))
                kw = prod.await_args.kwargs
                self.assertEqual((kw["hat1"], kw["hat1_geo"], kw["hat1_cam"]), (M, g, None if k == "r" else k))

    def test_chosen_camera_survives_reroll_and_shared_filter(self):
        """Aynı kamera art arda, bütün araçları o kamerayla paylaşılmış olsa da seçilen kamera değişmez."""
        for g, cams in MENU.items():
            for k in cams:
                for recs in ([], [_kayit(g, v, k) for v in h1.vehicles(M, g)]):
                    self.assertEqual(len(h1.history(recs, M)), len(recs))
                    for s in range(6):
                        sc = h1.build_scene(M, recs, rng=random.Random(s), geo=g, camera=k)
                        tb = sc["structure"]["hat1"]
                        self.assertEqual((tb["geo"], tb["camera"]), (g, k))
                        self.assertEqual(h1.issues(sc["structure"], sc), [])

    def test_chosen_camera_with_random_geo(self):
        """🎲 coğrafya + seçilen kamera: Rio ve LA'nın hepsi paylaşılmış olsa da kamera korunur, üretim durmaz."""
        recs = [_kayit(g, v, "K4") for g in ("L8", "L9") for v in h1.vehicles(M, g)]
        for s in range(20):
            sc = h1.build_scene(M, recs, rng=random.Random(s), camera="K4")
            self.assertEqual(sc["structure"]["hat1"]["camera"], "K4")


if __name__ == "__main__":
    unittest.main()
