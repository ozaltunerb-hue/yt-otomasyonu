"""25 Ara 2026 (Bahadır): ⛰️ heyelan Hat 1 + Amalfi Kıyısı / Positano (L10). Bayt kontrolü: coğrafya ve simge cümlesi
prompt'ta birebir, geri kalan her şey Rio (L9) promptuyla aynı; diğer heyelan coğrafyaları değişmedi; K1 öncelikli değil."""
import hashlib
import random
import unittest

import bot
import core.acilis_kapisi as ak
import core.dolu_sahne as ds
import core.hat1 as h1

M, G = "heyelan", "L10"
COGRAFYA = ("drenched Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above the "
            "sea, the domed church with its majolica-tiled dome near the beach, narrow winding coastal road with traffic")
SIMGE = "Positano's pastel cliffside houses and the domed church stay clearly recognizable, the church untouched."
KAMERALAR = ["K2", "K4", "K5", "G2", "K1"]
# L1-L9'un bütün birleşimleri (pasifler dahil), değişiklik öncesi ef1b875 özeti
DIGER_SHA = (180, "28cca798e2e2fdb14a7380344ff30638d287b192a34781a4054bfb8f08297525")
TAM_K2 = (
    f"A massive brown torrent bursts through {COGRAFYA}, instantly transforming the main street into a churning river. "
    "Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams "
    "into houses, ripping through fences and sweeping away a parked city bus, chaos still unfolding. Handheld footage "
    "shot by a person standing on the balcony of a house on the opposite corner of the village square, at the same "
    "height, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. "
    "Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw "
    "natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people "
    "run at full speed. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy "
    "and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera. "
    f"{SIMGE} Nonstop action from the first frame to the last.")


class TestAmalfi(unittest.TestCase):
    def setUp(self):
        h1._MEMORY[M].clear()
        self.addCleanup(h1._MEMORY[M].clear)

    def test_full_text_k2(self):
        self.assertEqual(h1.prompt(M, G, "F_HIT", "city bus", "K2"), TAM_K2)

    def test_only_geo_and_landmark_differ_from_rio(self):
        rio = h1.MODES[M]["geos"]["L9"]
        n = 0
        for (g, b, v, k), p in h1.combos(M):
            if g != G:
                continue
            n += 1
            self.assertEqual((p.count(COGRAFYA), p.count(SIMGE)), (1, 1), k)
            self.assertEqual(p.replace(COGRAFYA, rio["text"]).replace(SIMGE, rio["landmark_line"]),
                             h1.prompt(M, "L9", b, v, k), (v, k))
            self.assertLessEqual(len(p.split()), 230, k)
            self.assertLessEqual(len(p), 1400, k)
            self.assertEqual(ak.opening_warnings(p), [], k)
            self.assertEqual(ds.issues(p, "hat1:heyelan"), [], k)
            self.assertNotIn("school bus", p)
        self.assertEqual(n, len(KAMERALAR) * 4)

    def test_menu(self):
        self.assertIn(G, h1.fitting_geos(M))
        self.assertEqual(h1.menu_cameras(M, G), KAMERALAR)
        cbs = [b.callback_data for r in bot.hat1_camera_keyboard(M, G).inline_keyboard for b in r]
        got = [c for c in cbs if c.startswith("uret:h1k:h1l:L10:")]
        self.assertEqual(got, [f"uret:h1k:h1l:L10:{k}" for k in ("K2", "K4", "K5", "K1", "G2", "r")])
        self.assertTrue(all(len(c.encode()) <= 64 for c in cbs))

    def test_random_prefers_other_than_rio_camera(self):
        got = set()
        for i in range(80):
            sc = h1.build_scene(M, [], rng=random.Random(i), geo=G)
            got.add(sc["structure"]["hat1"]["camera"])
            self.assertEqual(h1.issues(sc["structure"], sc), [])
        self.assertEqual(got, set(KAMERALAR) - {"K1"})
        tb = h1.build_scene(M, [], rng=random.Random(1), geo=G, camera="K1")["structure"]["hat1"]
        self.assertEqual(tb["camera"], "K1")   # menüden elle seçilebilir
        geos = {h1.build_scene(M, [], rng=random.Random(i))["structure"]["hat1"]["geo"] for i in range(60)}
        self.assertIn(G, geos)

    def test_unfit_camera_would_be_hidden(self):
        """Sığmayan kamera menüden ve 🎲'dan düşer (bugün beşi de sığıyor; kural etkin mi)."""
        from unittest.mock import patch
        real = h1._fits_text
        with patch.object(h1, "_fits_text", lambda m, g, b, v=None, k="K1": k != "K5" and real(m, g, b, v, k)):
            self.assertEqual(h1.menu_cameras(M, G), ["K2", "K4", "G2", "K1"])
            got = {h1.build_scene(M, [], rng=random.Random(i), geo=G)["structure"]["hat1"]["camera"] for i in range(40)}
            self.assertNotIn("K5", got)

    def test_other_geos_unchanged(self):
        rows = sorted("heyelan|" + "|".join(map(str, k)) + f"|{p}" for k, p in h1.combos(M, active_only=False) if k[0] != G)
        self.assertEqual((len(rows), hashlib.sha256("\n".join(rows).encode()).hexdigest()), DIGER_SHA)
        for g in ("L8", "L9"):
            self.assertEqual(h1.menu_cameras(M, g), h1.cameras(M))
        self.assertEqual([(m, g) for m in h1.MODES for g, v in h1.MODES[m]["geos"].items() if v.get("kamera_son")],
                         [(M, G)])


if __name__ == "__main__":
    unittest.main()
