"""17 Ara 2026 sabah (Bahadır): meteor + ateş hortumu + su modları kamera düzeltmeleri.

- ☄️ Meteor: orta cümle "floods the coastal road" ("carrying the parked cars" yok), stil ekinde boş deniz cümlesi,
  New York (M5) eklendi, Rio (M1) pasif; Sidney, Santa Monica, Lizbon kalır.
- 🔥 Ateş hortumu şehir kenarı: ilk cümlede "only one block away", stil ekinde huni tepesi cümlesi; G1 benzinlik
  marketi S2 meydanla hiçbir birleşimde gelmez (re-roll dahil). Sığma: iki tekrar birleşti (Bahadır onayı).
- Su modları (meteor, dev dalga, 24 Eylül, baraj): G6 yamaç yolundaki araba + G7 tepe kafesi (göz hizası, yüksek
  zemin). Baraj metni vadi kasabası. Menü grubu "👁 Göz hizası".
- Tüm birleşimler 230 kelime / 1400 karakter içinde.
"""
import random
import unittest

import core.event_structure as es
import core.baraj_v5 as b5
import core.hat1 as h1
import core.hit_prompts as hp
import core.kamera_simge as ks

VIEWS = {v["key"]: v for v in ks.views()}
WATER = ("hat1:meteor", "hat1:dalga", "dalga24")   # 2 Oca 2027 (4): barajda G6/G7 pasif
G6 = ("Filmed from the driver's seat of a car parked on a hillside road above the shore, through its windshield, at "
      "chest height, looking down at the seafront.")
G7 = ("Filmed from inside a café on the hill above the shore, through its front window, at chest height, looking down "
      "at the seafront.")


ESKI_ATES_22ARA4 = ("22 Ara (4. tur): ateş hortumu HIT_ATES birebir; eski katman (*_eski_22ara3) üretimde yok, "
                    "yeni kilit tests/test_ates_hit_birebir_22ara4.py")


class TestMeteor(unittest.TestCase):
    def test_orta_and_empty_sea(self):
        ps = list(h1.combos("meteor"))
        self.assertTrue(ps)
        for key, p in ps:
            self.assertNotIn("carrying the parked cars", p)
            if key[0] == "M2":   # 24 Ara: Sydney metni bilerek değişti, kilidi test_meteor_sydney_24ara.py
                continue
            self.assertIn("A giant wave slams onto the shore and floods the coastal road.", p)
            self.assertIn("The sea is empty open water, no cars, boats or objects floating in it.", p)

    def test_geos(self):
        self.assertEqual(h1.geos("meteor"), ["M2", "M3", "M4", "M5"])
        self.assertIn("pasif", h1.MODES["meteor"]["geos"]["M1"])
        ny = h1.MODES["meteor"]["geos"]["M5"]
        self.assertEqual(ny["text"], "New York Harbor, the Statue of Liberty close and large right behind")
        self.assertEqual(ny["landmark"], "Statue of Liberty")
        names = [h1.MODES["meteor"]["geos"][g]["name"] for g in h1.geos("meteor")]
        self.assertTrue(any("New York" in n for n in names))
        self.assertFalse(any("Rio" in n for n in names))
        self.assertEqual(sorted(h1.fitting_geos("meteor")), ["M2", "M3", "M4", "M5"])

    def test_ny_prompt(self):
        p = h1.prompt("meteor", "M5", "M_DALGA", None, "K1")
        self.assertIn("Setting: New York Harbor, the Statue of Liberty close and large right behind, overcast grey "
                      "sky.", p)
        self.assertNotIn("Christ the Redeemer", p)


@unittest.skip(ESKI_ATES_22ARA4)
class TestAtes(unittest.TestCase):
    def test_opening_and_style(self):
        # 22 Ara (madde 1): ilk karede huni zaten bir sokak uzakta; kötü şekil yasakları (mushroom cap) silindi
        for _, p in h1.combos("ates"):
            first = p.split(". ")[0]
            self.assertIn("is already one block from the camera", first)
            self.assertNotIn("mushroom", p)
            self.assertNotIn("No mushroom clouds.", p)

    def test_funnel_sentences_untouched(self):
        # 22 Ara (madde 1): M2/F1 pasif (aktif M3F2); huni cümleleri Yunanistan promptundan, ormandan çıkış ve
        # "never a straight plume / smoke column" yasakları çıktı
        p = h1.prompt("ates", "A22", "M3F2", "S1", "K2")
        for s in ("a colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees,",
                  "its wide base engulfing the houses.",
                  "A rotating funnel of flame with orbiting debris.",
                  "Eight people and several cars flee at full speed toward and past the camera.",
                  "The Acropolis stays clearly recognizable and untouched."):
            self.assertIn(s, p)

    def test_g1_never_with_s2(self):
        keys = [k for k, _ in h1.combos("ates")]
        # 22 Ara: 5 coğrafya x 5 beat x 3 sahne x 4 yüksek kamera; göz hizası (G1 dahil) hortum modlarında yok
        # (17 Ara toplu: 570, G1 yalnız S3)
        self.assertEqual(len(keys), 420)   # 22 Ara (2. tur): 7 beat (22 Ara: 300)
        self.assertFalse([k for k in keys if k[3] == "G1"])
        self.assertFalse(h1.fits("ates", "A21", "M1F2", "S2", "G1"))

    def test_pick_g1_never_s2(self):
        for i in range(120):
            ax = h1.pick("ates", [], random.Random(i))
            self.assertFalse(ax["camera"] == "G1" and ax["vehicle"] == "S2", ax)
        # 22 Ara: G1 pasif, menüden de seçilemez
        hist = [{"cografya": "A21", "beat": "M1F2", "arac": "S1", "kamera": "K4"}]
        with self.assertRaises(es.StructureError):
            h1.pick("ates", hist, random.Random(1), camera="G1")

    def test_issue_gate(self):
        # 22 Ara: G1 pasif; G1 kayıtlı bir Onay kapıdan geçmez
        tb = {"mod": "ates", "surum": h1.SURUM, "geo": "A21", "beat": "M1F2", "vehicle": "S2", "camera": "G1"}
        st, tl = h1.story("ates", "A21", "M1F2", "S2", "K1"), h1.tail("ates", "A21", "M1F2", "S2", "K1")
        out = h1.issues({h1.CONFIG_KEY: tb}, {"story": st, "style_suffix": tl, "prompt": f"{st} {tl}"})
        self.assertTrue(any("kamera yok (G1)" in x for x in out), out)

    def test_build_scene_never_g1_s2(self):
        r = random.Random(3)
        for i in range(40):
            sc = h1.build_scene("ates", None, r)
            tb = sc["structure"][h1.CONFIG_KEY]
            self.assertFalse(tb["camera"] == "G1" and tb["vehicle"] == "S2")


class TestSuGozHizasi(unittest.TestCase):
    def test_pool_texts_verbatim(self):
        self.assertEqual(ks.EYE_CAMERAS["G6"], G6)
        self.assertEqual(ks.EYE_CAMERAS["G7"], G7)
        self.assertEqual(ks.EYE_COMMON.lower(), "steady; the camera never pans, turns or follows; one continuous shot, "
                         "no zoom, no cuts.")
        for k in ("G6", "G7"):
            self.assertIn("town", ks.eye_text("baraj", k))
            self.assertNotIn("shore", ks.eye_text("baraj", k))
            self.assertNotIn("seafront", ks.eye_text("baraj", k))

    def test_water_modes_have_two_eye_cameras(self):
        for key in WATER:
            eye = [k for k in VIEWS[key]["cameras"] if ks.camera_group(key, k) == ks.GROUP_EYE]
            self.assertGreaterEqual(len(eye), 2, key)
            self.assertEqual(eye, ["G6", "G7"], key)
            self.assertNotIn(key, ks.EYE_SKIP)

    def test_eye_prompts_in_every_water_mode(self):
        for key in WATER:
            ps = VIEWS[key]["prompts"]()
            for cam in ("G6", "G7"):
                txt = ks.eye_text(key, cam)
                hits = [p for _, p in ps if txt in p]
                self.assertTrue(hits, (key, cam))
                for p in hits:
                    self.assertIn(ks.EYE_COMMON, p)
                    self.assertNotIn("Handheld", p)
                    self.assertNotIn("high vantage", p)
                    self.assertNotIn("balcony", p.split(txt)[0][-200:] if key != "dalga24" else "")
                    self.assertEqual(ks.camera_issues(p), [])

    def test_g6_g7_only_in_water_modes(self):
        for key, v in VIEWS.items():
            if key in WATER:
                continue
            self.assertFalse({"G6", "G7"} & set(v["cameras"]), key)

    def test_story_fixes(self):
        p = h1.prompt("dalga", "D10", "F1", None, "G6")
        self.assertNotIn("Right below the balcony", p)
        self.assertIn("Down on the seafront, the flood slams the cars against a building", p)
        p = hp.dalga24_v2_prompt("D7", "G7", "S1", "F3", "L1")
        self.assertNotIn("Right below the", p)
        self.assertIn("Down on the seafront, a fishing boat", p)

    def test_menu_group(self):
        import core.kamera_menu as km
        for mod in ("meteor", "dalga"):
            for cam in ("G6", "G7"):
                self.assertIn(cam, h1.cameras(mod))
                self.assertEqual(ks.camera_group(f"hat1:{mod}", cam), ks.GROUP_EYE)
        self.assertEqual(ks.EYE_BUTTONS["G6"], "Yamaç yolundaki araba")
        self.assertEqual(ks.EYE_BUTTONS["G7"], "Tepe kafesi")
        self.assertTrue(km)

    def test_hat1_build_scene_eye(self):
        r = random.Random(5)
        for mod in ("meteor", "dalga"):
            for cam in ("G6", "G7"):
                for g in h1.fitting_geos(mod):
                    if cam not in h1.menu_cameras(mod, g):   # 24 Ara: yalnız Sydney + G6 (sığmıyor, gizli)
                        self.assertEqual((mod, g, cam), ("meteor", "M2", "G6"))
                        continue
                    sc = h1.build_scene(mod, None, r, geo=g, camera=cam)
                    self.assertEqual(sc["structure"]["hat1"]["camera"], cam)
                    self.assertIn(ks.EYE_CAMERAS[cam], sc["prompt"])

    def test_baraj_never_picks_eye_dalga24_does(self):   # 2 Oca 2027 (4): barajda G6/G7 pasif
        seen = set()
        for i in range(60):
            b5._MEMORY.clear()
            seen.add(b5.build_scene(None, hp.BARAJ_EVENT, None, random.Random(i))["structure"]["baraj"]["camera"])
        self.assertEqual(seen, {"K3", "K4"})   # K1: 27 Kas tohumu boş geçmişte son kamera sayılır, 🎲 eler
        for cam in ("G6", "G7"):
            tb = {"geo": "B12", "camera": cam, "mid": "M1", "final": "F2", "light": "L1",
                  "iskelet": hp.div_skeleton_key(cam, "M1", "F2")}
            st, tl = b5.story("B12", "M1", "F2"), b5.tail("K1", "L1", "B12")
            self.assertEqual(b5.issues(tb, {"story": st, "style_suffix": tl, "prompt": f"{st} {tl}"}),
                             ["kamera/orta/final/ışık aktif seçenek değil"])
        self.assertIn("G6|S1|F1", hp.dalga24_v2_skeletons())

    def test_dalga24_issue_gate_eye(self):
        dz = {"surum": "v2", "geo": "D7", "camera": "G6", "layout": "S2", "final": "F1", "light": "L1"}
        story = hp.dalga24_v2_story("D7", "G6", "S2", "F1")
        tail = hp.dalga24_v2_tail("G6", "L1", "D7")
        out = hp.dalga24_v2_issues(dz, {"story": story, "style_suffix": tail, "prompt": hp.dalga24_v2_prompt(
            "D7", "G6", "S2", "F1", "L1")})
        self.assertEqual(out, [])


class TestSigma(unittest.TestCase):
    def test_changed_modes_all_fit(self):
        for mod in ("meteor", "dalga", "ates"):
            for g in h1.geos(mod):
                for b in h1.active_beats(mod, g):
                    for v in (h1.vehicles(mod, g) or (None,)):
                        for k in h1.cameras(mod):
                            if not h1.camera_scene_ok(mod, v, k):
                                continue
                            if (mod, g) == ("meteor", "M2") and k in ("K4", "G6"):   # 24 Ara: sığmıyor, seçilmez
                                self.assertFalse(h1.fits(mod, g, b, v, k))
                                continue
                            p = h1.prompt(mod, g, b, v, k)
                            self.assertLessEqual(len(p.split()), 230, (mod, g, b, v, k))
                            self.assertLessEqual(len(p), 1400, (mod, g, b, v, k))
        for _, p in b5.combos(fit_only=False):
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
        for (g, k, s, f, li), p in hp.dalga24_v2_combos(fit_only=False):
            if ks.is_eye(k):
                self.assertLessEqual(len(p.split()), 230)
                self.assertLessEqual(len(p), 1400)

    def test_opening_gate(self):
        import core.acilis_kapisi as ak
        for key in ("hat1:meteor", "hat1:ates", "hat1:dalga", "dalga24", "baraj"):
            for _, p in VIEWS[key]["prompts"]():
                self.assertEqual(ak.opening_issues(ak.opening_of(p)), [], key)   # build-up fiili yok
        for mod in ("meteor", "ates", "dalga"):
            for _, p in h1.combos(mod):
                self.assertEqual(h1.lint(mod, p), [], mod)
            for b in h1.active_beats(mod):
                self.assertEqual(h1.beat_lint(mod, b), [], (mod, b))


if __name__ == "__main__":
    unittest.main()
