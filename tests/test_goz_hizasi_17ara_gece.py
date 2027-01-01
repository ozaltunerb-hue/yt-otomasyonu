#!/usr/bin/env python3
"""
17 Ara 2026 gece, Bahadır: göz hizası kameralar + ateş hortumu şehir kenarı + falez düzeltmesi.

- Göz hizası (G1-G5, metinler birebir + ortak cümle): yüksek kameraların hepsi kalır; her aktif modda en az 2 göz hizası
  kamera ya da core.kamera_simge.EYE_SKIP'te gerekçe. Göz hizasında yüksek kamera cümlesi ("Handheld ... high vantage")
  kalmaz. Telegram kamera menüsü iki grup: "⬆️ Yüksek" ve "👁 Göz hizası"; 🎲 iki gruptan seçer; re-roll seçili kamerayı
  korur.
- 🔥 Ateş hortumu (Hat 1, ad aynı): "hillside neighborhood" yok, ilk cümlede "already moving down", huni cümleleri hit
  ile birebir, mekân ekseni S1-S3 son 2 tekrar etmez, Los Angeles / Atina / Lizbon, patlama ve mantar bulutu yok.
- 🪨 Falez: deniz coğrafyalarında "lake" yok, "sea cliff above the ocean" ve "the ocean" var; göl coğrafyasında eski metin.
- Tüm kombinasyonlar 230 kelime / 1400 karakter. Gerçek Kie / GPT / Notion çağrısı yok.
"""
import os
import random
import re
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
for _k, _v in {"KIE_API_KEY": "ci-dummy", "OPENAI_API_KEY": "sk-ci-dummy", "NOTION_SOCIAL_TOKEN": "ci-dummy",
               "NOTION_DB_YOUTUBE_OTOMASYON": "ci-dummy"}.items():
    os.environ.setdefault(_k, _v)

import core.event_structure as es   # noqa: E402,F401  (döngüsel import sırası)
import core.acilis_kapisi as ak   # noqa: E402
import core.ates_tahliye as at   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hat2 as h2   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
import core.yy_v9 as y9   # noqa: E402

BUILDUP = re.compile(r"(?<![\w-])(?:rises|builds|approaches|forms|begins|starts|gathers|slowly)(?![\w-])", re.I)
# 22 Ara (madde 1): huni cümlesi Yunanistan promptundan birebir, "ormandan çıkar" ve şekil yasakları çıktı.
# Eski (17 Ara gece) liste FUNNEL_ESKI_22ARA.
FUNNEL_ESKI_22ARA = ("A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, "
                     "tears out of a burning forest into", "its wide base engulfing the houses.",
                     "A rotating funnel of flame with orbiting debris, never a straight plume or explosion.",
                     "The fire tornado is a visibly rotating funnel of bright flame, never a smoke column.")
FUNNEL = ("a colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees,",
          "its wide base engulfing the houses.", "A rotating funnel of flame with orbiting debris.")
VIEWS = {v["key"]: v for v in ks.views()}
ALL = {k: v["prompts"]() for k, v in VIEWS.items()}



ESKI_ATES_22ARA4 = ("22 Ara (4. tur): ateş hortumu HIT_ATES birebir; eski katman (*_eski_22ara3) üretimde yok, "
                    "yeni kilit tests/test_ates_hit_birebir_22ara4.py")


class TestGozHizasiHavuz(unittest.TestCase):
    def test_pool_texts_verbatim(self):
        self.assertEqual(ks.EYE_CAMERAS["G1"], "Filmed from inside a gas station convenience store, through its front "
                         "glass, at chest height, looking out past the pumps to the road.")
        self.assertEqual(ks.EYE_CAMERAS["G4"], "Filmed from the driver's seat of a parked car, through its windshield, "
                         "at chest height.")
        self.assertEqual(ks.EYE_COMMON.lower(), "steady; the camera never pans, turns or follows; one continuous shot, "
                         "no zoom, no cuts.")
        self.assertEqual(set(ks.EYE_CAMERAS), {"G1", "G2", "G3", "G4", "G5", "G6", "G7"})   # 17 Ara sabah: G6/G7 su modları

    def test_every_active_mode_has_two_or_reason(self):
        for key in list(VIEWS) + ["hat2:dolu_supercell"]:
            cams = VIEWS[key]["cameras"] if key in VIEWS else h2.cameras("dolu_supercell")
            eye = [k for k in cams if ks.camera_group(key, k) == ks.GROUP_EYE]
            high = [k for k in cams if ks.camera_group(key, k) == ks.GROUP_HIGH]
            if len(eye) < 2:
                self.assertIn(key, ks.EYE_SKIP, key)
                self.assertTrue(ks.EYE_SKIP[key].strip(), key)
            if VIEWS.get(key, {}).get("tek_kamera"):   # 22 Ara (10): dolu hit kopyası tek kamera
                continue
            if key != "hat2:dolu_supercell":
                self.assertGreaterEqual(len(high), 2, key)   # yüksekler kalır

    def test_high_cameras_unchanged(self):
        self.assertEqual(h1.cameras("kul", include_pasif=False)[:4], ["K1", "K2", "K4", "K5"])
        self.assertEqual([k for k in yk.MODES["falez"]["cameras"] if not ks.is_eye(k)], ["K1", "K2", "K4"])
        self.assertEqual([k for k in VIEWS["yer_yarilmasi"]["cameras"] if not ks.is_eye(k)], ["K1", "K2", "K4"])
        self.assertEqual([k for k in VIEWS["baraj"]["cameras"] if not ks.is_eye(k)], ["K1", "K3", "K4"])

    def test_eye_prompts_have_no_high_camera_sentence(self):
        n = 0
        for key, ps in ALL.items():
            for _, p in ps:
                if ks.EYE_COMMON not in p:
                    continue
                n += 1
                self.assertNotIn("high vantage", p, key)
                self.assertNotIn("Handheld", p, key)
                self.assertTrue(any(s in p for s in ks.eye_texts()), key)   # 17 Ara sabah: baraj vadi metni
                self.assertEqual(ks.camera_issues(p), [], key)
        self.assertGreater(n, 500)   # 22 Ara: G1/G4 her yerde, göz hizası hortum modlarında pasif (1000'den az)

    def test_eye_skip_modes_have_no_eye_camera(self):
        # 17 Ara sabah: su modları yalnız yüksek zemindeki G6/G7'yi aldı; sokak seviyesi G1-G5 hâlâ yok
        for key in ("hat1:dalga", "hat1:meteor", "baraj", "dalga24"):
            for g in ("G1", "G2", "G3", "G4", "G5"):
                self.assertFalse(any(ks.EYE_CAMERAS[g] in p for _, p in ALL[key]), (key, g))

    def test_story_fixes(self):
        p = h1.prompt("bomba", "B1", h1.active_beats("bomba")[0], None, "G2")
        self.assertNotIn("right below the terrace", p)
        self.assertIn("right in front of the camera", p)
        p = at.prompt("heli", "G5", "M1", "F2", "L1", "G10")
        self.assertIn("Six residents run along the street.", p)
        self.assertNotIn("run below", p)

    def test_every_eye_camera_builds_in_every_geo(self):
        r = random.Random(7)
        for mod in h1.active_modes():
            if mod == "sel":   # 23 Ara (3. tur): ani selde göz hizası seçilemez (tests/test_sel_menu_23ara.py)
                continue
            for cam in ks.eye_cams(f"hat1:{mod}"):
                for g in h1.fitting_geos(mod):
                    if cam not in h1.menu_cameras(mod, g):   # 24 Ara: yalnız Sydney + G6 (sığmıyor, gizli)
                        # 26 Ara (Bahadır): heyelan Amalfi'de yalnız K1/K2 (tests/test_amalfi_birebir_kilidi.py)
                        # 1 Oca 2027 (Bahadır): kül Seattle tek kamera K4
                        self.assertIn((mod, g, cam), (("meteor", "M2", "G6"), ("heyelan", "L10", "G2"),
                                                      ("kul", "V9", "G2")))
                        continue
                    sc = h1.build_scene(mod, None, r, geo=g, camera=cam)
                    self.assertEqual(sc["structure"]["hat1"]["camera"], cam)
                    # 1 Oca 2027 (11): ormanda cümleye coğrafya eklenir (tests/test_orman_ilk_saniye_1oca.py)
                    havuz = ks.EYE_CAMERAS[cam][:-1] + " in " if mod == "orman" else ks.EYE_CAMERAS[cam]
                    self.assertIn(havuz, sc["prompt"])
                    self.assertIn("göz hizası", sc["structure"]["hat1"]["lines"])
        for mod in yk.active_modes():
            if mod == "nehir_kopru":   # 23 Ara (5. tur): köprüde göz hizası seçilemez (tests/test_kopru_v3_23ara.py)
                continue
            for cam in ks.eye_cams(f"yeni:{mod}"):
                for g in yk.MODES[mod]["geos"]:
                    sc = yk.build_scene(mod, None, r, geo=g, camera=cam)
                    self.assertEqual(sc["structure"]["yeni_kategori"]["camera"], cam)
        for cam in ks.eye_cams("yer_yarilmasi"):
            for g in y9.CITIES:
                sc = y9.build_scene(None, hp.YER_YARILMASI_EVENT, None, r, geo=g, camera=cam)
                self.assertIn(ks.EYE_CAMERAS[cam], sc["prompt"])

    def test_random_picks_both_groups(self):
        for mod in ("orman", "kul"):   # 23 Ara (3. tur): ani sel yalnız yüksek kamera; 22 Ara (2): ateş hortumunda göz hizası yok, orman var
            seen = set()
            ks._LAST_ONAY_CAM.pop(f"hat1:{mod}", None)   # 18 Ara: kül tek göz hizası (G2); önceki testin re-roll kamerası elenmesin
            for i in range(80):
                h1._MEMORY[mod].clear()
                seen.add(h1.pick(mod, [], random.Random(i))["camera"])
            self.assertTrue(seen & set(ks.EYE_CAMERAS), mod)
            self.assertTrue(seen - set(ks.EYE_CAMERAS), mod)
        seen = {at.build_scene("mahalle", None, random.Random(i))["structure"]["ates_tahliye"]["camera"]
                for i in range(40)}
        self.assertTrue(seen & {"G4", "G5"})

    def test_reroll_keeps_menu_camera(self):
        # 22 Ara (4. tur): ateş hortumu HIT_ATES birebir, tek kamera K1 (hit kamerası); K4 ve G1 yok
        hist = [{"cografya": "A21", "beat": "HIT", "arac": None, "kamera": "K1"}]
        for i in range(10):
            ax = h1.pick("ates", hist, random.Random(i), camera="K1")
            self.assertEqual(ax["camera"], "K1")
            self.assertTrue(ax["camera_menu"])
        for bad in ("K4", "G1"):
            with self.assertRaises(es.StructureError):
                h1._MEMORY["ates"].clear()
                h1.build_scene("ates", [], random.Random(1), camera=bad)
        h1._MEMORY["ates"].clear()


class TestKameraMenusu(unittest.TestCase):
    def test_groups(self):
        for key in km.keys():
            gs = km.groups(key)
            names = [g for g, _ in gs]
            self.assertTrue(set(names) <= {ks.GROUP_HIGH, ks.GROUP_EYE}, key)
            self.assertEqual(sum(len(c) for _, c in gs), len(km.cameras(key)), key)
            if key == "yeni:nehir_kopru":   # 23 Ara (5. tur): köprüde yalnız yüksek kameralar
                self.assertEqual(names, [ks.GROUP_HIGH])
            elif key not in ks.EYE_SKIP or ks.eye_cams(key):   # 22 Ara (3): falez göz hizası G1/G4 idi, pasif
                self.assertIn(ks.GROUP_EYE, names, key)
        # 22 Ara (3): G1 ve G4 pasif
        self.assertEqual(km.groups("yer_yarilmasi"), [(ks.GROUP_HIGH, ["K1", "K2", "K4"]),
                                                      (ks.GROUP_EYE, ["G2"])])
        self.assertEqual(km.groups("yeni:falez"), [(ks.GROUP_HIGH, ["K1", "K2", "K4"])])

    def test_bot_keyboards_have_two_headers(self):
        try:
            import bot
        except Exception as e:   # noqa: BLE001
            self.skipTest(f"bot yüklenemedi: {e}")
        # 22 Ara (2): ateş hortumunda göz hizası yok, menüde de yok; iki başlık orman menüsünde sınanır
        kb0 = bot.hat1_camera_keyboard("ates", "A21")
        texts0 = [b.text for row in kb0.inline_keyboard for b in row]
        self.assertNotIn(f"{ks.GROUP_EYE} ▾", texts0)
        g = h1.fitting_geos("orman")[0]
        kb = bot.hat1_camera_keyboard("orman", g)
        texts = [b.text for row in kb.inline_keyboard for b in row]
        self.assertIn(f"{ks.GROUP_HIGH} ▾", texts)
        self.assertIn(f"{ks.GROUP_EYE} ▾", texts)
        self.assertLess(texts.index(f"{ks.GROUP_HIGH} ▾"), texts.index("Hit kamerası"))
        self.assertNotIn("Benzinlik marketi", texts)   # 22 Ara (3): G1 pasif
        self.assertIn(bot.RANDOM_LABEL, texts)
        heads = [b for row in kb.inline_keyboard for b in row if b.text.endswith(" ▾")]
        self.assertTrue(all(b.callback_data.endswith(bot.CAMERA_GROUP_HEADER) for b in heads))
        kb2 = bot.mod_camera_keyboard("yeni:nehir_kopru", "ykk:x:G9", "yke")
        texts2 = [b.text for row in kb2.inline_keyboard for b in row]
        self.assertNotIn(f"{ks.GROUP_EYE} ▾", texts2)   # 23 Ara (5. tur): köprüde yalnız yüksek kameralar
        self.assertNotIn("Dükkân vitrini", texts2)
        # tek gruplu mod (Hat 2: üç kamera da göz hizası): başlık satırı yok
        rows = bot.camera_group_rows("hat2:dolu_supercell", ["K1", "K2", "K3"], str, lambda k: f"x:{k}")
        self.assertFalse([b for r in rows for b in r if b.text.endswith(" ▾")])
        self.assertEqual(sum(len(r) for r in rows), 3)


@unittest.skip(ESKI_ATES_22ARA4)
class TestAtesHortumuSehirKenari(unittest.TestCase):
    def test_no_hillside_neighborhood_and_first_sentence(self):
        for _, p in ALL["hat1:ates"]:
            self.assertNotIn("hillside neighborhood", p)
            first = re.split(r"(?<=[.!?])\s+", ak.opening_of(p))[0]
            # 22 Ara (madde 1): ilk karede huni zaten bir sokak uzakta ("already moving down" eski)
            self.assertIn("is already one block from the camera", first)
            self.assertIsNone(BUILDUP.search(first), first)

    def test_funnel_sentences_verbatim_with_hit(self):
        for s in FUNNEL[:2]:   # 22 Ara: huni cümleleri Yunanistan promptunda (h1.HIT_ATES) birebir
            self.assertIn(s.rstrip(",").lower(), h1.HIT_ATES.lower())
        for _, p in ALL["hat1:ates"]:
            for s in FUNNEL:
                self.assertIn(s, p)

    def test_scene_geo_mid_final_axes(self):
        a = h1.MODES["ates"]
        self.assertEqual(set(a["scenes"]), {"S1", "S2", "S3"})
        # 17 Ara toplu: + A24 Vancouver (şehir kenarı), A25 Australian bush town (simge istisnası)
        self.assertEqual(h1.geos("ates"), ["A21", "A22", "A23", "A24", "A25"])
        self.assertEqual({a["geos"][g]["landmark"] for g in h1.geos("ates")},
                         {"Griffith Observatory", "Acropolis", "25 de Abril Bridge", "downtown Vancouver skyline", None})
        self.assertEqual(len(h1.active_beats("ates")), 7)   # 22 Ara (2. tur): + M5F2, M5F3 (22 Ara: 5)
        for g in h1.geos("ates"):
            if a["geos"][g].get("simge_istisna"):
                continue
            self.assertIn("close and large right behind", a["geos"][g]["text"])
        self.assertEqual(h1.cameras("ates"), ["K1", "K2", "K4", "K5"])   # 22 Ara (2): göz hizası yok

    def test_people_and_no_explosion(self):
        for _, p in ALL["hat1:ates"]:
            self.assertIn("Eight people and several cars flee at full speed toward and past the camera.", p)
            # 22 Ara (madde 1): kötü şekil yasakları (mushroom, smoke column, straight plume) silindi
            for bad in ("mushroom", "smoke column", "straight plume"):
                self.assertNotIn(bad, p)
            story = h1._split("ates", p)[0]
            self.assertEqual(h1.story_bad("ates", story), [])
            self.assertEqual(h1.lint("ates", p), [])

    def test_scene_last_two_not_repeated(self):
        hist, scenes = [], []
        r = random.Random(3)
        for _ in range(12):
            ax = h1.pick("ates", hist, r)
            scenes.append(ax["vehicle"])
            hist.append({"cografya": ax["geo"], "beat": ax["beat"], "arac": ax["vehicle"], "kamera": ax["camera"]})
        for i in range(2, len(scenes)):
            self.assertNotIn(scenes[i], scenes[i - 2:i])

    def test_all_combos_fit_and_gate(self):
        allc = [(k, p) for k, p in h1.combos("ates", active_only=False)
                if k[0] in h1.geos("ates") and k[1] in h1.active_beats("ates")]
        self.assertEqual(len(allc), 5 * 7 * 3 * 4)   # 22 Ara (2. tur): 7 beat (M5F2/M5F3), 4 yüksek kamera (22 Ara: 5*5*3*4)
        for _, p in allc:
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
        self.assertEqual(ak.level("hat1:ates"), ak.HATA)
        sc = h1.build_scene("ates", None, random.Random(1))
        self.assertIn("Sahne: S", sc["structure"]["hat1"]["lines"])

    def test_old_version_kept(self):
        a = h1.MODES["ates"]
        self.assertIn("A11", a["geos"])
        self.assertTrue(a["geos"]["A11"]["pasif"])
        self.assertFalse(a["beats"]["M_AGAC"]["active"])
        self.assertTrue(a["replacements_17ara"])


class TestFalez(unittest.TestCase):
    def test_sea_geos_no_lake(self):
        m = yk.MODES["falez"]
        for (k, a, b, li, g), p in yk.combos("falez"):
            if g == "G9":   # 17 Ara toplu: Lake Powell göl (Bahadır, 9 Ara hit coğrafyası)
                self.assertEqual(m["geos"][g]["su"], "göl")
                self.assertNotIn("ocean", p.lower())
                continue
            self.assertEqual(m["geos"][g]["su"], "deniz")
            self.assertNotIn("lake", p.lower())
            # 17 Ara toplu: yeni açılış (Bahadır birebir) "toward the water"; M1 kısa hâli "plunges in"
            self.assertIn("big in frame, is already breaking away and falling. ", p)   # 31 Ara (önce 22 Ara 4a)
            if a == "M1":
                self.assertIn("The slab plunges in", p)

    def test_lake_geo_keeps_lake(self):
        self.assertEqual(yk.MODES["falez"]["geos_pasif"]["G1"]["su"], "göl")
        # 17 Ara toplu: yeni açılışta deniz kelimesi yok ("toward the water"); göl coğrafyasında "ocean" çıkmaz
        self.assertNotIn("ocean", yk.adapt("falez", yk.MODES["falez"]["opening"], "G1"))

    def test_build_scene_story_and_caption(self):
        sc = yk.build_scene("falez", None, random.Random(4), geo="G5")
        self.assertNotIn("lake", sc["story"])
        self.assertNotIn("lake", sc["plain_story"])
        self.assertNotIn("lake", sc["structure"]["caption_info"]["opening"])


class TestSinir(unittest.TestCase):
    def test_all_active_prompts_within_limits(self):
        for key, ps in ALL.items():
            self.assertTrue(ps, key)
            for _, p in ps:
                self.assertLessEqual(len(p.split()), 230, key)
                self.assertLessEqual(len(p), 1400, key)

    def test_eye_cams_fit_every_geo(self):
        for mod in h1.active_modes():
            if mod == "sel":   # 23 Ara (3. tur): ani selde göz hizası seçilemez
                continue
            for cam in ks.eye_cams(f"hat1:{mod}"):
                for g in h1.fitting_geos(mod):
                    # 24 Ara: Sydney G6 232 kelime, menüde gizli; 26 Ara (Bahadır): Amalfi'de yalnız K1/K2
                    if (mod, g, cam) in (("meteor", "M2", "G6"), ("heyelan", "L10", "G2"), ("kul", "V9", "G2")):   # 1 Oca: Seattle
                        self.assertNotIn(cam, h1.menu_cameras(mod, g))
                        continue
                    self.assertTrue(any(h1.fits(mod, g, b, v, cam) for b in h1.active_beats(mod, g)
                                        for v in (h1.vehicles(mod, g) or (None,))), (mod, cam, g))


if __name__ == "__main__":
    unittest.main()
