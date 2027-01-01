"""2 Oca 2027 (Bahadır): 🌍 Cadde yarılır: yarık kameranın önünde açılışı, tek simge, O_COKUS pasif, O_CATLAK + F5.
Metinler burada koddan bağımsız, elle yazılı. Ağ yok."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.creative_pipeline as cp   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
import core.yy_v9 as y9   # noqa: E402

KEY = "yer_yarilmasi"
ACILIS = ("The avenue is already torn open by a jagged fissure right in front of the camera, big in frame, asphalt slabs "
          "tilting. Cars and taxis stand stopped along both edges, a car already tipping nose-first into the crack, drivers "
          "fleeing. Six people already sprint toward the camera.")
ORTA = {"O_SU": "A water main bursts along the fissure.",
        "O_CATLAK": "A second crack races toward the camera between the cars."}
FINAL = {"F2": "The pedestrian overpass on the far edge snaps.", "F3": "The clock tower on the far side collapses.",
         "F4": "The facade of an apartment block peels away.",
         "F5": "The storefronts across the street collapse into the crack."}
ISIK = {"L1": "Midday sun.", "L2": "Sunset light.", "L3": "Rain-wet asphalt.", "L4": "Overcast light."}
SETTING = {"C1": "Setting: an avenue in Lisbon, lined with tiled facades.",
           "C5": "Setting: an avenue in New York, lined with brick buildings and yellow taxis.",
           "C7": "Setting: an avenue in San Francisco, lined with painted houses.",
           "C8": "Setting: an avenue in Seattle, lined with high-rise offices.",
           "C10": "Setting: an avenue in Los Angeles, lined with palm trees."}
SIMGE = {"C1": "25 de Abril Bridge", "C5": "Empire State Building", "C7": "Golden Gate Bridge", "C8": "Space Needle",
         "C10": "Griffith Observatory"}
# Simgenin kısa adı da yalnız bir kez (çift simge riski)
KOK = {"C1": "Bridge", "C5": "Empire", "C7": "Bridge", "C8": "Needle", "C10": "Griffith"}
SABIT = ("slight hand shake, the camera stays fixed on the fissure, shaking with the quake, and never moves forward or tilts "
         "down into it; the terrace railing stays at the bottom of the frame; no zoom, no cuts.")
TERAS = "Handheld footage shot by a person standing on the rooftop terrace {} normal lens; " + SABIT
KAMERA = {"K1": TERAS.format("of a corner building diagonally across the street, facing right,"),
          "K2": TERAS.format("of a corner building diagonally across the street, facing left,"),
          "K4": TERAS.format("right beside the fissure, looking along the street,"),
          "G2": ("Filmed from inside a shop, through its front window, at chest height, looking across the sidewalk to the "
                 "street. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts.")}
STIL = ("The ground keeps shaking and the asphalt keeps breaking, never a calm moment; the fissure stays a few car-widths "
        "wide, never a giant crater. Real earthquake footage: irregular broken asphalt, soil and rock, never thin drawn "
        "cracks, never glossy or CGI; no lava, no fire, no glowing light, no explosions. No readable signs or text. "
        "Everything moves in real time, never in slow motion, people run at full speed.")


def beklenen(g, k, m, f, li):
    return (f"0-4s: {ACILIS} 4-9s: {ORTA[m]} 9-15s: {FINAL[f]} {ISIK[li]} {KAMERA[k]} {STIL} The {SIMGE[g]} stands close and "
            f"large right behind the action, clearly recognizable, standing and untouched. {SETTING[g]}")


def _info(s):
    return {k: s[k] for k in ("prompt", "story", "style_suffix")}


class _Temiz(unittest.TestCase):
    def setUp(self):
        def temizle():
            y9._MEMORY.clear()
            ks._LAST_ONAY_CAM.pop(KEY, None)
        temizle()
        self.addCleanup(temizle)


class TestMetin(_Temiz):
    def test_every_combo_verbatim_and_fits(self):
        rows = list(y9.all_combos())
        self.assertEqual(len(rows), 1760)
        self.assertEqual({(k[0], k[1], k[3], k[4], k[5]) for k, _ in rows},
                         {(g, k, m, f, li) for g in SETTING for k in KAMERA for m in ORTA for f in FINAL for li in ISIK})
        for (g, k, _, m, f, li), p in rows:
            self.assertEqual(p, beklenen(g, k, m, f, li))
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
        self.assertEqual(len(list(y9.combos())), 1760)   # hiçbiri elenmez

    def test_landmark_exactly_once(self):
        for k, p in y9.all_combos():
            self.assertEqual(p.count(SIMGE[k[0]]), 1, k)
            self.assertEqual(p.count(KOK[k[0]]), 1, k)

    def test_passives_never_appear(self):
        self.assertIn("O_COKUS", y9.MIDS_PASIF)
        for sk in y9.skeletons():
            self.assertNotIn(sk.split("|")[2], ("O_COKUS", "O_BUS", "O_TRAM"))
            self.assertNotEqual(sk.split("|")[3], "F1")
        for k, p in y9.all_combos():
            for bad in ("near-side road", "full storey", "tram", " bus", "corner building on the far", "keeps widening"):
                self.assertNotIn(bad, p, k)

    def test_gates(self):
        for k, p in y9.all_combos():
            self.assertEqual(ak.opening_issues(ak.opening_of(p)), [], k)
            self.assertEqual(ak.opening_warnings(p), [], k)
            self.assertEqual(ds.issues(p, KEY), [], k)
            self.assertEqual(pg.event_fidelity_issues(hp.YER_YARILMASI_EVENT, y9.story(*k[:5])), [], k)


class TestUretim(_Temiz):
    def test_selection_kept_and_submit_check(self):
        r = random.Random(7)
        for g in (None, *SETTING):
            for k in (None, *km.cameras(KEY)):
                for _ in range(3):
                    s = y9.build_scene(None, hp.YER_YARILMASI_EVENT, None, r, geo=g, camera=k)
                    tb = s["structure"][KEY]
                    self.assertIn(g, (None, tb["geo"]))
                    self.assertIn(k, (None, tb["camera"]))
                    self.assertEqual(cp.submit_issues(s["structure"], _info(s)), [])
                    self.assertEqual(s["structure"]["caption_info"]["people"], 6)   # açılıştaki sayı

    def test_all_new_beats_are_picked(self):
        r, seen = random.Random(3), set()
        for _ in range(60):
            tb = y9.build_scene(None, hp.YER_YARILMASI_EVENT, None, r)["structure"][KEY]
            seen |= {tb["mid"], tb["final"]}
        self.assertEqual(seen, set(ORTA) | set(FINAL))

    def test_submit_check_rejects_changes(self):
        s = y9.build_scene(None, hp.YER_YARILMASI_EVENT, None, random.Random(1), geo="C8", camera="K4")
        p = s["prompt"]
        for bad in (p.replace(ACILIS, y9.YY_ACILIS_22ARA), p + " The Space Needle.", p.replace("big in frame, ", "")):
            self.assertNotEqual(bad, p)
            self.assertTrue(cp.submit_issues(s["structure"], {**_info(s), "prompt": bad}))
        self.assertIn("simge tek yerde geçmiyor", y9.issues(s["structure"], {**_info(s), "prompt": p + " Space Needle."}))


class TestOnay(_Temiz):
    def test_texts_have_only_active_codes(self):
        s = y9.build_scene(None, hp.YER_YARILMASI_EVENT, None, random.Random(2), geo="C1", camera="K4")
        for text in (bot.yer_yarilmasi_confirm_text(None, "C1"), s["structure"][KEY]["lines"].split("Önceki üretim")[0]):
            for bad in ("O_BUS", "O_TRAM", "O_COKUS", "F1", "tramvay", "sekiz", "eight", "—"):
                self.assertNotIn(bad, text)
        text = bot.yer_yarilmasi_confirm_text(None, "C1")
        self.assertIn("Açılış: yarık kameranın önünde, araba yarığa devriliyor, altı kişi kameraya koşuyor.", text)
        self.assertIn("orta (O_SU / O_CATLAK), final (F2 / F3 / F4 / F5)", text)

    def test_lisbon_button(self):
        labels = {b.callback_data: b.text for r in bot.yer_yarilmasi_geo_keyboard().inline_keyboard for b in r}
        self.assertEqual(labels["uret:yyg:C1"], "🇵🇹 Lizbon")


if __name__ == "__main__":
    unittest.main()
