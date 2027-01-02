"""2 Oca 2027 (Bahadır): 🌪️ Hortum marina v3: tek açılış, K1 / K3, coğrafya → kamera menüsü, nesne havuzu, ışık prompt'ta,
kıyafet cümlesi yalnız bu modda. Ağ yok: GPT, Kie, Notion, Telegram sahte."""
import asyncio
import json
import os
import random
import sys
import unittest
from unittest.mock import AsyncMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.creative_pipeline as cp   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.event_structure as es   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.marina_axes as ma   # noqa: E402
import core.marina_v3 as mv   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
from test_hit_dugmeleri_1oca import _click   # noqa: E402

ACILIS = ("The tornado is already ashore, crossing the marina quay toward the road across from the camera, big in frame, "
          "tearing up spray and debris. Six people already sprint toward the camera, nobody standing still.")
KIYAFET = "All people are ordinary civilians, each person dressed differently, in varied everyday clothes and colors"
K3 = "filmed on the top floor of a waterfront building, facing the marina quay and the road behind it, high vantage"
SABIT = {"Y8": "The tornado smashes into the quayside building and its front wall bursts outward.",
         "Y9": "The tornado crosses the quay and smashes the moored boats against each other.",
         "Z1": "The tornado rips the whole roof off the harbor café and flings it across the quay.",
         "Z8": "The tornado tears the roofs off a row of harbor-front houses and their walls collapse.",
         "Z9": "The tornado hits the two-storey marina office and its upper floor collapses onto the quay."}
NESNE = {"yelkenli": "The tornado lifts a moored sailboat out of the water and smashes it down onto the quay.",
         "balikci": "The tornado lifts a moored fishing boat out of the water and smashes it down onto the quay.",
         "araba": "The tornado lifts a parked car off the quay and smashes it down onto the road.",
         "van": "The tornado lifts a parked cargo van off the quay and smashes it down onto the road."}
SINIR_DISI = {("K3", "G1", "balikci", "Z1", "heavy rain under black clouds", "korkuluk")}   # 191 kelime, seçilmez


def _rec(scene, status="✅ Tamamlandı", shared=False):
    return {"status": status, "shared": shared, "date": "2027-01-02T10:00:00.000+00:00", "eksenler": scene["axes_json"]}


def _info(scene):
    return {"prompt": scene["prompt"], "story": scene["story"], "style_suffix": scene["style_suffix"]}


class _Temiz(unittest.TestCase):
    def setUp(self):
        def reset():
            mv._MEMORY.clear()
            ks._LAST_ONAY_CAM.pop(mv.KEY, None)
        reset()
        self.addCleanup(reset)


class TestMetin(_Temiz):
    def test_all_combinations(self):
        """1056 birleşim: tek açılış, K2 yok, metinler birebir, ışık yerinde, bütün kapılar temiz; 190'ı aşan tek birleşim."""
        rows = list(mv.combos())
        self.assertEqual((len(rows), len(set(rows))), (1056, 1056))
        disi = set()
        for row in rows:
            k, g, m, f, li, fg = row
            p = mv.prompt(*row)
            self.assertTrue(p.startswith(f"0-4s: {ACILIS} 4-9s: "))
            self.assertIn(f" 4-9s: {({**SABIT, **NESNE})[m]} 9-15s: {SABIT[f]} {mv.light_text(li)} Handheld footage ", p)
            self.assertIn(f"Setting: {ma.GEOS[g]}. {KIYAFET}, no hazmat suits, natural light, never CGI.", p)
            self.assertIn(K3 if k == "K3" else "filmed on a high balcony overlooking the marina, high vantage", p)
            for yok in ("rooftop terrace on the opposite corner", "open sea", "ripping palms", "in everyday clothes"):
                self.assertNotIn(yok, p)
            probs = mv.text_issues(mv.story(m, f), mv.tail(k, g, li, fg), p)
            if not mv.fits(*row):
                disi.add(row)
                self.assertEqual(len(probs), 1, probs)
                self.assertLessEqual(len(p.split()), 230)
            else:
                self.assertEqual(probs, [], row)
            self.assertIsNone(ak.opening_warning_line(p))
        self.assertEqual(disi, SINIR_DISI)
        self.assertEqual({r[0] for r in rows}, {"K1", "K3"})

    def test_lights(self):
        self.assertEqual([mv.light_text(x) for x in mv.lights()],
                         ["Dark green storm light.", "Heavy rain under black clouds.", "Howling wind and rain.",
                          "Stormy late-afternoon light."])

    def test_camera_word_only_in_the_two_sentences(self):
        self.assertEqual(mv.camera_word_issues(mv.story("Y8", "Z1")), [])
        for bad in (mv.story("Y8", "Z1") + " It races at the camera.", mv.story("Y8", "Z1").replace("Six", "Seven"),
                    mv.story("Y8", "Z1").replace("big in frame", "huge"), mv.story("Y8", "Z1") + " " + mv.INSAN):
            self.assertTrue(mv.camera_word_issues(bad), bad)
        self.assertNotIn(mv.MARINA, es.CAMERA_EXEMPT_EVENTS)

    def test_final_check_rejects_changes(self):
        sc = mv.build_scene(None, random.Random(1))
        self.assertEqual(cp.submit_issues(sc["structure"], _info(sc)), [])
        for key in ("prompt", "story", "style_suffix"):
            self.assertTrue(cp.submit_issues(sc["structure"], {**_info(sc), key: _info(sc)[key] + " x"}), key)
        over = dict(zip(("camera", "geo", "mid", "final", "light", "fg"), next(iter(SINIR_DISI))))
        row = tuple(over.values())
        self.assertTrue(mv.issues({"marina": over}, {"prompt": mv.prompt(*row), "story": mv.story(row[2], row[3]),
                                                     "style_suffix": mv.tail(row[0], row[1], row[4], row[5])}))

    def test_clothing_and_opening_only_here(self):
        """Kıyafet ve açılış cümlesi başka hiçbir modda yok; ortak stil eki ve v2 marina değişmedi."""
        import prompt_snapshot as ps
        metin = [p for v in ds.all_views() for _, p in v["prompts"]()]
        metin += [ps.snapshot_event(e, 1)["prompt"] for e in ps.active_events()]
        self.assertGreater(len(metin), 1000)
        for p in metin:
            self.assertNotIn("each person dressed differently", p)
            self.assertNotIn(mv.ACILIS, p)
        self.assertEqual(ma.CAMERA_POINTS["K3"], "the top floor of a waterfront building, facing the open sea across the "
                                                 "marina where the tornado comes in")


class TestSecim(_Temiz):
    def test_menu_choice_kept(self):
        """Seçilen coğrafya ve kamera 40 re-roll'da da (iptal, paylaşım) değişmez."""
        for g in ma.GEOS:
            for k in mv.CAMERAS:
                recs = []
                for i in range(40):
                    sc = mv.build_scene(recs, random.Random(i), geo=g, camera=k)
                    tb = sc["structure"]["marina"]
                    self.assertEqual((tb["geo"], tb["camera"]), (g, k))
                    recs.append(_rec(sc, "❌ İptal" if i % 3 else "✅ Tamamlandı", shared=i % 3 == 0))

    def test_random_rotates(self):
        recs, cams, geos = [], [], []
        for i in range(60):
            sc = mv.build_scene(recs, random.Random(i))
            tb = sc["structure"]["marina"]
            cams.append(tb["camera"])
            geos.append(tb["geo"])
            recs.append(_rec(sc))
        self.assertTrue(all(a != b for a, b in zip(cams, cams[1:])))
        self.assertTrue(all(g not in geos[max(0, i - 2):i] for i, g in enumerate(geos)))

    def test_object_never_repeats(self):
        """Aynı nesne arka arkaya gelmez: Notion geçmişiyle (iptaller dahil), bellekle ve menü seçimiyle."""
        for notion in (True, False):
            for status in ("✅ Tamamlandı", "❌ İptal"):
                for menu in ({}, {"geo": "G1", "camera": "K3"}):
                    mv._MEMORY.clear()
                    recs, objs = [], []
                    for i in range(120):
                        sc = mv.build_scene(recs if notion else None, random.Random(i), **menu)
                        recs.append(_rec(sc, status))
                        objs.append(sc["structure"]["marina"]["nesne"])
                    dolu = [o for o in objs if o]
                    self.assertEqual(set(dolu), set(NESNE))
                    self.assertIn(None, objs)   # Y8 / Y9 da geliyor
                    self.assertTrue(all(a != b for a, b in zip(dolu, dolu[1:])))

    def test_old_sailboat_record_counts(self):
        eski = {"status": "✅ Tamamlandı", "eksenler": json.dumps({"event": mv.MARINA, "axes": {
            "beats": "Y10+Z1", "kamera": "K2", "ortam": "G1", "iskelet": "K2|A|tekne-rihtim|Z1"}})}
        for i in range(60):
            self.assertNotEqual(mv.build_scene([eski], random.Random(i))["structure"]["marina"]["nesne"], "yelkenli")
        self.assertEqual(mv.last_camera([eski]), "K2")

    def test_over_limit_never_chosen(self):
        for i in range(400):
            sc = mv.build_scene([], random.Random(i), geo="G1", camera="K3")
            self.assertLessEqual(len(sc["prompt"].split()), 190)

    def test_invalid_choice_stops(self):
        for kw in ({"camera": "K2"}, {"geo": "G9"}):
            with self.assertRaises(es.StructureError):
                mv.build_scene([], random.Random(1), **kw)

    def test_onay_lines(self):
        for i in range(40):
            tb = mv.build_scene([], random.Random(i), geo="G4", camera="K1")["structure"]["marina"]
            s = tb["lines"]
            self.assertIn("Açılış (0-4s): hortum zaten karada, kameranın karşısında; altı kişi kameraya koşuyor", s)
            self.assertIn(f"Işık: «{mv.light_text(tb['light'])}»", s)
            self.assertIn("Coğrafya: G4 Norveç", s)
            self.assertEqual(s.count("menüden seçildi"), 2)
            if tb["nesne"]:
                self.assertIn(f"nesne: {mv.NESNE_LABELS[tb['nesne']]} «{NESNE[tb['nesne']]}»", s)

    def _generate(self, **config):
        with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT"))):
            return asyncio.run(pg.generate_creative_prompts({"domain": mv.DOMAIN, "used_combos": [], "recent_topics": [],
                                                             **config}))

    def test_pipeline(self):
        """Menü seçimi üretim hattından geçer, GPT çağrılmaz, Kie öncesi son denetim temiz. Notion hatası durdurmaz."""
        def bozuk(_):
            raise RuntimeError("notion")
        for loader in (None, lambda d: [], bozuk):
            d = self._generate(event=mv.MARINA, marina_geo="G2", mod_cam="K3", axes_loader=loader)
            sc, tb = d["scenes"][0], d["structure"]["marina"]
            self.assertEqual((tb["geo"], tb["camera"]), ("G2", "K3"))
            self.assertEqual(cp.submit_issues(d["structure"], sc), [])
            self.assertEqual(pg.event_fidelity_issues(mv.MARINA, sc["story"]), [])
            hikaye = asyncio.run(cp.rewrite_structured(d["structure"], "ret", AsyncMock(side_effect=AssertionError)))
            self.assertEqual(hikaye, sc["story"])

    def test_random_event_uses_v3(self):
        """🎲 olay marinayı seçerse de v3 kurulur (GPT yok)."""
        with patch.object(cp, "choose_event_and_ship", lambda *a: (mv.DOMAIN, mv.MARINA, None)):
            self.assertIn("marina", self._generate(event=None)["structure"])

    def test_old_version_behind_switch(self):
        with patch.object(mv, "MARINA_V3", False):
            self.assertFalse(mv.active(mv.MARINA))
        self.assertTrue(mv.active(mv.MARINA))
        self.assertFalse(mv.active("Tornado making landfall"))


class TestMenu(_Temiz):
    def setUp(self):
        super().setUp()
        self.produce = AsyncMock()
        for name, value in (("produce", self.produce), ("_production_lock", asyncio.Lock()),
                            ("mod_last_camera", AsyncMock(return_value="K1"))):
            p = patch.object(bot, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.olay = bot._marina_event_cb()

    def test_screens(self):
        for data in (self.olay, bot._marina_event_cb("ok")):   # eski mesajdaki ✅ Üret de coğrafya ekranını açar
            text, rows = _click("uret:" + data)
            self.assertIn("Hangi coğrafya?", text)
            self.assertEqual(rows[:-1], [("Akdeniz", "uret:mrg:G1"), ("Karayipler", "uret:mrg:G2"),
                                         ("Avustralya", "uret:mrg:G3"), ("Norveç", "uret:mrg:G4"),
                                         ("🎲 Rastgele", "uret:mrg:r")])
        text, rows = _click("uret:mrg:G3")
        self.assertIn("Hangi kamera?", text)
        self.assertEqual(rows, [("Yüksek balkon ✓ son", "uret:mrk:G3:K1"), ("Sahil binası üst katı", "uret:mrk:G3:K3"),
                                ("🎲 Rastgele", "uret:mrk:G3:r"), ("🔙 Geri", "uret:" + self.olay)])
        text, rows = _click("uret:mrk:G3:K3")
        self.assertEqual(rows, [("✅ Üret", "uret:mrok:G3:K3"), ("❌ İptal", "uret:x")])
        self.assertIn("Açılış: hortum zaten karada, kameranın karşısında; altı kişi kameraya koşuyor", text)
        self.assertIn("G3 Avustralya (menüden, re-roll'da korunur)", text)
        self.assertIn("K3 Sahil binası üst katı (menüden, re-roll'da korunur)", text)
        self.assertEqual(_click("uret:mrk:r:r")[0].count("🎲 Rastgele"), 2)
        self.produce.assert_not_awaited()

    def test_every_choice_reaches_produce(self):
        for g in (*ma.GEOS, "r"):
            for k in ("K1", "K3", "r"):
                self.produce.reset_mock()
                _click(f"uret:mrok:{g}:{k}")
                call = self.produce.await_args
                self.assertEqual(call.args[2:], (mv.DOMAIN, mv.MARINA))
                self.assertEqual((call.kwargs["marina_geo"], call.kwargs["mod_cam"]),
                                 (None if g == "r" else g, None if k == "r" else k))

    def test_bad_buttons_never_produce(self):
        for bad in ("mrg", "mrg:G9", "mrg:G1:K1", "mrk:G1", "mrk:G1:K2", "mrok", "mrok:G1", "mrok:G1:K2", "mrok:G9:K1",
                    "mrok:G1:K1:x"):
            self.assertIn("Geçersiz seçim", _click("uret:" + bad)[0], bad)
        self.produce.assert_not_awaited()

    def test_choice_reaches_pipeline(self):
        run = AsyncMock(return_value={"success": False, "reason": "test"})
        with patch("main.run_pipeline", run):
            asyncio.run(bot._produce(AsyncMock(), 1, mv.DOMAIN, mv.MARINA, marina_geo="G4", mod_cam="K1"))
        self.assertEqual((run.await_args.kwargs["marina_geo"], run.await_args.kwargs["mod_cam"]), ("G4", "K1"))


if __name__ == "__main__":
    unittest.main()
