"""1 Oca 2027 (Bahadır): kül bulutu Hit kopyası, Washington (V8) yerine Seattle / Space Needle (V9). GPT / Kie yok."""
import asyncio
import os
import random
import re
import sys
import unittest
from unittest.mock import AsyncMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402
import core.acilis_kapisi as ak   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
from core.creative_pipeline import submit_issues   # noqa: E402

SAHNE = ("Filmed on a phone from a third-floor balcony directly across the street from Seattle Center. A single Space "
         "Needle stands one block away, huge in frame; the Seattle Monorail runs on its elevated track across the left side with a "
         "train on it; downtown skyscrapers behind, snow-capped Mount Rainier on the right horizon.")
ACILIS = ("In the very first frame a towering ash column is already blasting from Mount Rainier's summit and its colossal "
          "grey cloud is already rolling over the downtown towers toward the camera. On the street right below the camera a dozen "
          "people already sprint toward the camera, cars already speeding away.")
ORTA = "One falls; right in front of him a power pole crashes across the road in sparks, and he scrambles up and runs on."
FINAL = "The cloud swallows the Space Needle and slams into the buildings around it, the disc at its top vanishing last."
STIL = ("Slight hand shake, the camera stays fixed, tilting down no more than slightly and never descending, the erupting "
        "volcano always visible in the upper third of the frame, a corner of the balcony railing in the foreground; one "
        "continuous shot, no zoom, no cuts. Bystanders wear civilian clothes. Raw natural light matching the weather, never "
        "glossy or CGI; no hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or "
        "flags.")
TAM = f"0-4s: {ACILIS} 4-9s: {ORTA} 9-15s: {FINAL} {SAHNE} {STIL}"
ONAY = ("Seattle — Space Needle, monoray, Rainier patlıyor; ortada biri düşer, önüne elektrik direği devrilir, kalkıp "
        "koşar; final bulut Space Needle'ı yutar")
EKVADOR = re.compile(r"church|chapel|square|adobe|plaza|town|village|volcano.s flank|lava|pole|yards|houses|roadside|"
                     r"terrace|Washington|Helens|lumber|water tower", re.IGNORECASE)


def kul_washington():
    """Eski kilitler (değişmeyen fixture'lar) için: Seattle yok, Washington (V8) yine aktif. Böylece kül dahil her şeyin
    Seattle dışında bayt bayt aynı kaldığı eski özetlerle doğrulanır."""
    geos = {g: ({k: x for k, x in v.items() if k != "pasif"} if g == "V8" else v)
            for g, v in h1.MODES["kul"]["geos"].items() if g != h1.SEATTLE}
    return patch.dict(h1.MODES["kul"]["geos"], geos, clear=True)


def _labels(kb):
    return [b.text for row in kb.inline_keyboard for b in row]


class TestSeattle(unittest.TestCase):
    def setUp(self):
        h1._MEMORY["kul"].clear()
        self.addCleanup(h1._MEMORY["kul"].clear)

    def test_full_text_single_combo(self):
        rows = [(k, p) for k, p in h1.combos("kul") if k[0] == "V9"]
        self.assertEqual(rows, [(("V9", "M_DIREK", None, "K4"), TAM)])
        self.assertLessEqual(len(TAM.split()), 230)
        self.assertLessEqual(len(TAM), 1400)
        self.assertEqual(ORTA, h1.KUL_V8_ORTA)   # 1 Oca (7): v11 hit ortası birebir
        self.assertEqual(ORTA, h1.MODES["kul"]["beats"]["M_DIREK"]["text"])

    def test_no_ecuador_words(self):
        self.assertEqual(EKVADOR.findall(TAM.replace("downtown", "").replace(ORTA, "")), [])

    def test_gates(self):
        self.assertEqual(ds.issues(TAM, "hat1:kul"), [])
        self.assertEqual(ak.opening_issues(ak.opening_of(TAM)), [])
        self.assertIsNone(ak.opening_warning_line(TAM))

    def test_exceptions_only_for_exact_sentence(self):
        bad = TAM.replace("cars already speeding away", "cars speeding away")
        self.assertTrue(ds.issues(bad, "hat1:kul"))
        self.assertTrue(ds.issues(TAM, "hat1:bomba"))
        self.assertTrue(h1.lint("kul", "A car is rolling over."))
        self.assertTrue(h1.lint("bomba", ACILIS))

    def test_menu(self):
        geos = _labels(bot.hat1_geo_keyboard("kul"))
        self.assertIn("🇺🇸 Seattle", geos)
        self.assertNotIn("🇺🇸 Washington", geos)
        self.assertEqual(h1.menu_cameras("kul", "V9"), ["K4"])
        self.assertEqual(h1.menu_cameras("kul", "V7"), ["K1", "K2", "K4", "K5", "G2"])
        self.assertIn(f"Sahne: {ONAY}", bot.hat1_confirm_text("kul", None, "V9"))
        self.assertNotIn("Sahne:", bot.hat1_confirm_text("kul", None, "V7"))
        for k in ("K1", "K2", "K5", "G2"):
            with self.assertRaises(h1.es.StructureError):
                h1.build_scene("kul", geo="V9", camera=k)

    def test_random_picks(self):
        seen = set()
        for s in range(60):
            h1._MEMORY["kul"].clear()
            tb = h1.build_scene("kul", [], random.Random(s))["structure"]["hat1"]
            seen.add(tb["geo"])
            self.assertEqual(tb["geo"] == "V9" and tb["camera"] != "K4", False)
        self.assertEqual(seen, {"V1", "V7", "V9"})
        for k in ("K1", "K2", "K5", "G2"):   # menüden başka kamera + 🎲 coğrafya: Seattle gelmez
            for s in range(10):
                h1._MEMORY["kul"].clear()
                self.assertNotEqual(h1.build_scene("kul", [], random.Random(s), camera=k)["structure"]["hat1"]["geo"], "V9")

    def test_random_camera_rotation(self):
        """🎲 art arda 200 üretim: son 2 üretimin kamerası tekrar etmez, üç coğrafya da gelir."""
        r, cams, geos = random.Random(7), [], []
        for _ in range(200):
            tb = h1.build_scene("kul", None, r)["structure"]["hat1"]
            self.assertNotIn(tb["camera"], cams[-2:])
            cams.append(tb["camera"])
            geos.append(tb["geo"])
        self.assertEqual(set(geos), {"V1", "V7", "V9"})
        self.assertEqual(set(cams), {"K1", "K2", "K4", "K5", "G2"})

    def test_production_path(self):
        m = h1.MODES["kul"]
        with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT"))):
            d = asyncio.run(pg.generate_creative_prompts({"domain": m["domain"], "event": m["event"], "hat1": "kul",
                                                          "hat1_geo": "V9", "used_combos": [], "recent_topics": []}))
        sc = d["scenes"][0]
        self.assertEqual(sc["prompt"], TAM)
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(submit_issues(d["structure"], info), [])
        self.assertEqual(pg.event_fidelity_issues(m["event"], sc["story"]), [])
        lines = d["structure"]["hat1"]["lines"]
        self.assertIn(f"Sahne: {ONAY}", lines)
        self.assertIn(ORTA, lines)
        self.assertNotIn("dokunulmaz", lines)
        # 1 Oca (8): Onay gösterimi
        self.assertIn("kül sütunu Rainier'in zirvesinden mi çıkıyor, kadrajda tek Space Needle mı var", lines)
        self.assertNotIn("monoray treni rayda", lines)

    def test_onay_place_line(self):
        """Yer satırı yalnız gösterim: Seattle'da balkon, Napoli'de eskisi; Notion ekseni ve combo anahtarı aynen."""
        from core.trace_format import format_generation
        old = h1.MODES["kul"]["spot"]
        for g, yer in (("V9", h1.SEATTLE_YER), ("V7", old)):
            sc = h1.build_scene("kul", [], random.Random(1), geo=g)
            self.assertIn(f"Yer: {yer}", str(format_generation(sc["trace"])))
            self.assertEqual(sc["spot"], old)
            self.assertIn(old, sc["combo_key"])
            self.assertIn(old, sc["axes_json"])


if __name__ == "__main__":
    unittest.main()
