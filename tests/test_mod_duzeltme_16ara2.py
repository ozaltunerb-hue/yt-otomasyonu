"""16 Ara 2026 (2) 🆕 modları düzeltmesi testleri: simge yakın ve büyük, nehir-köprü, kamera menüsü, ilk karede temas.
GPT / Kie / Notion çağrısı yok."""
import os
import random
import sys
import unittest
from unittest.mock import patch   # 17 Ara: kasırga pasif, eski akış testleri

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.ates_tahliye as at   # noqa: E402
import core.baraj_v5 as b5   # noqa: E402
import core.hat2 as h2   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
import core.yy_v9 as y9   # noqa: E402

SEEDS = range(1, 41)
# 16 Ara (4): yeni:yagmur_bombasi pasif (menüde yok); YAKIN_MODLAR listesinde duruyor
SCOPE = {"yeni:nehir_kopru", "yeni:dolu", "yeni:falez", "kasirga", "yer_yarilmasi", "baraj",
         "ates_tahliye:heli"}
# 17 Ara: eski 🆕 dolu ve 🌀 kasırga pasif (views()'de yok); yakın simge kapsamı yalnız aktif modlarda sınanır
SCOPE_16ARA2 = set(SCOPE)
RIO = "standing on the mountain peak high above the city"
SCOPE = SCOPE - {"yeni:dolu", "kasirga"}


def _dolu_aktif():
    from unittest.mock import patch as _p
    return _p.dict(yk.MODES_PASIF, {k: v for k, v in yk.MODES_PASIF.items() if k != "dolu"}, clear=True)
FAR_LANDMARK_RX = ks.re.compile(r"in the background|in the distance", ks.re.IGNORECASE)


def _views():
    return {v["key"]: v for v in ks.views()}


def _reset():
    from tests.test_birlesik_16ara import _reset as r
    r()


class TestLandmarkClose(unittest.TestCase):
    def test_scope_is_every_non_3b_mode(self):
        views = _views()
        self.assertTrue(SCOPE <= set(views))
        self.assertEqual(set(ks.YAKIN_MODLAR) - {"hat2:dolu_supercell", "yeni:yagmur_bombasi"}, SCOPE_16ARA2)
        self.assertEqual(ks.LANDMARK_ESKI_MODLAR, {})   # 3b kalıbını kullanmayan aktif mod kalmadı
        self.assertEqual(ks.LANDMARK_LINE_YAKIN, "The {landmark} stands close and large right behind the action, "
                                                 "clearly recognizable, standing and untouched.")

    def test_every_prompt_close_and_large(self):
        views = _views()
        for key in sorted(SCOPE):
            v = views[key]
            prompts = v["prompts"]()
            self.assertTrue(prompts, key)
            for _, p in prompts:
                if RIO in p:   # 17 Ara: Rio istisnası (dağın tepesinde, "close and large" yok)
                    continue
                self.assertIn("close and large", p, key)
                self.assertIsNone(FAR_LANDMARK_RX.search(p), f"{key}: {p}")
                self.assertLessEqual(len(p.split()), 230, key)
                self.assertLessEqual(len(p), 1400, key)
        # 16 Ara (5): Hat 2 v2, 4 coğrafya; simge her birleşimde yakın ve büyük (17 Ara: Rio istisna cümlesi)
        for g, k, a, b, p in h2.combos():
            if g == "G4":
                self.assertIn("standing on the mountain peak high above the city", p)
                continue
            self.assertIn(f"{h2.GEOS[g]['landmark']}, {h2.GEOS[g]['desc']}, close and large right behind the street, "
                          "clearly recognizable and untouched.", p)
            self.assertIsNone(FAR_LANDMARK_RX.search(p), (g, k, a, b))

    def test_setting_has_no_far_phrase_for_landmark(self):
        views = _views()
        for key in sorted(SCOPE):
            for g, x in views[key]["geos"].items():
                self.assertIsNone(ks.FAR_RX_YAKIN.search(x["setting"]), f"{key} {g}: {x['setting']}")
                # 17 Ara: köprü G10/G11'de simge adı sığma için yalnız simge satırında
                self.assertIn(ks.landmark_core(x["landmark"]), x["setting"] + " " + views[key]["mod_ek"](g),
                              f"{key} {g}")
        self.assertNotIn("Gateway Arch standing close and large right behind the street", h2.DOLU_STORY)

    def test_40_seed_productions_close(self):
        from tests.test_birlesik_16ara import _flags, _produce
        views = _views()
        for key in sorted(SCOPE):
            _reset()
            flags, ev, dom = _flags(key)
            for s in SEEDS:
                random.seed(1000 + s)
                p = _produce(flags, ev, dom)
                if RIO not in p:   # 17 Ara: Rio istisnası
                    self.assertIn("close and large", p, f"{key} tohum {s}")
                self.assertIsNone(FAR_LANDMARK_RX.search(p), f"{key} tohum {s}")
            self.assertIn(key, views)

    def test_hat1_and_3b_modes_unchanged(self):
        views = _views()
        for key, v in views.items():
            if key in SCOPE:
                continue
            g = next(iter(v["geos"]))
            line = v["mod_ek"](g)
            self.assertNotIn(ks.LANDMARK_LINE_YAKIN.format(landmark=v["geos"][g]["landmark"]), line, key)


class TestMergedRepeats(unittest.TestCase):
    """Sığma için yalnız tekrarlar birleşti; kısıtlar duruyor."""

    def test_yeni(self):
        for mod in yk.active_modes():
            m = yk.MODES[mod]
            # 16 Ara (3): yağmur bombasında kamera kısıtı kamera cümlesinde (YAGMUR_KAMERA_16ARA3), ortak ek kısaldı
            # 17 Ara: köprüde "people run at full speed" açılışta söylendi, ortak ekten çıktı (tekrar)
            want = {"yagmur_bombasi": yk.YAGMUR_ORTAK_EK_16ARA3, "nehir_kopru": yk.NEHIR_ORTAK_EK_17ARA}
            self.assertEqual(m["ortak_ek"], want.get(mod, yk.ORTAK_EK_V8))
            if mod == "falez":   # 17 Ara toplu: "no giant splashes" -> gerçek su, sivri değil (Bahadır)
                self.assertTrue(m["mod_ek"].endswith("No explosions, no fireballs; " + yk.FALEZ_STIL_YENI + "."))
                continue
            if mod == "nehir_kopru":   # 23 Ara (4. tur): "no giant splashes" dev dalgayı küçültüyordu, çıktı
                self.assertTrue(m["mod_ek"].endswith(" No explosions, no fireballs."))
                self.assertTrue(m["mod_ek_eski_23ara"].endswith(yk.PATLAMA_YASAGI_V8))
                continue
            self.assertTrue(m["mod_ek"].endswith(yk.PATLAMA_YASAGI_V8))
            self.assertNotIn("same height and position", m["mod_ek"])
        self.assertIn("the camera stays fixed at the same height and position throughout, never pans, turns or follows",
                      yk.ORTAK_EK_V8)
        self.assertEqual(yk.PATLAMA_YASAGI_V8, "No explosions, no fireballs, no giant splashes.")
        for mod in ("kum_firtinasi", "lav_patlamasi"):   # pasif modlar aynen
            self.assertNotIn("ortak_ek", yk.MODES[mod])

    def test_kasirga_yy_baraj_heli(self):
        t = hp.kasirga_tail("K1", "G7")
        self.assertIn("the camera stays fixed on the street and never pans", t)
        self.assertIn("a balcony railing fixed at the bottom of the frame", t)
        self.assertNotIn("pouring rain", t)
        self.assertEqual(hp.kasirga_tail(), hp.KASIRGA["tail"])   # kamerasız v3 kilidi aynen
        t = y9.tail("K1", next(iter(hp._YY7["lights"])), "C1")
        self.assertIn("and never moves forward or tilts down into it; the terrace railing stays at the bottom", t)
        self.assertEqual(t.count("the whole time"), 0)
        t = b5.tail("K1", next(iter(hp.BARAJ_V3_LIGHTS)), "B12")   # 17 Ara: B1 pasif (Matterhorn)
        self.assertIn("the dam always in the upper half", t)
        self.assertIn("no zoom, no cuts", t)
        self.assertNotIn("one continuous shot", t)
        tx = at.texts("heli")
        self.assertNotIn("where the water hits, the flames go out", tx["opening"])
        self.assertIn(at.STYLE_V2_ADD, tx["style"])
        self.assertEqual(at.texts("mahalle")["camera_tpl"], at.CAMERA_V3)   # mahalle aynen


class TestNehirKopru(unittest.TestCase):
    def test_no_people_on_or_off_bridge(self):
        m = yk.MODES["nehir_kopru"]
        self.assertEqual(m["opening_eski_17ara"], (   # 17 Ara: yeni açılış test_simge_17ara'da
            "From the first frame the swollen brown river is already slamming into the riverside street, shoving "
            "parked cars against the storefronts, while eight people sprint along the riverside street toward the "
            "camera, away from the water."))
        texts = [m["opening"], *m["mids"].values(), *m["finals"].values()]
        for t in texts:
            self.assertNotRegex(t, r"(?i)off the bridge|on the bridge|across the bridge")

    def test_final_always_bridge_collapse(self):
        m = yk.MODES["nehir_kopru"]
        self.assertEqual(list(m["finals"]), ["F3"])   # 23 Ara (5. tur): v3, araçlar suya düşer
        self.assertIn("middle span of the bridge sags, twists and breaks away", m["finals"]["F3"])
        self.assertIn("F2", m["finals_pasif"])
        self.assertEqual(m["mids_eski_23ara"]["M3"], "The foundation of a riverside house gives way and the current carries the "
                                          "house downstream.")
        self.assertEqual(list(m["mids"]), ["M7"])   # 23 Ara (5. tur): tek akış
        self.assertIn("The water spills sideways, never shooting up in a tall column.", m["mod_ek"])
        for s in SEEDS:
            _reset()
            tb = yk.build_scene("nehir_kopru", [], rng=random.Random(s))["structure"]["yeni_kategori"]
            self.assertEqual(tb["final"], "F3")

    def test_k4_kept_but_hidden(self):
        """23 Ara (6. tur): v4 açılışıyla karşı kıyı hiçbir coğrafyada 230 kelimeye sığmıyor; metni duruyor, menüde yok."""
        self.assertIn("K4", yk.MODES["nehir_kopru"]["cameras"])
        self.assertNotIn("K4", km.cameras("yeni:nehir_kopru"))


class TestContactOpening(unittest.TestCase):
    def test_new_openings_have_contact_verb(self):
        for mod in yk.active_modes():
            self.assertEqual(ak.contact_issues(yk.MODES[mod]["opening"]), [], mod)
        self.assertEqual(ak.contact_issues(ak.opening_of(h2.OPENING)), [])   # 16 Ara (5): v2 açılışı

    def test_gate_breaks_without_contact(self):
        self.assertTrue(ak.contact_issues(yk.MODES["dolu"]["opening_eski_16ara2"]))
        self.assertTrue(ak.contact_issues(ak.opening_of(h2.DOLU_STORY_16ARA)))
        self.assertTrue(ak.contact_issues("From the first frame the river races toward the town."))
        tb = {"yeni_kategori": {}}
        self.assertIsInstance(yk.issues(tb, {}), list)

    def test_submit_gate_blocks_no_contact(self):
        with _dolu_aktif():   # 17 Ara: dolu pasif, kapı yine sınanır
            sc = yk.build_scene("dolu", [], rng=random.Random(1))
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(yk.issues(sc["structure"], info), [])
        old = yk.MODES["dolu"]["opening"]
        try:
            yk.MODES["dolu"]["opening"] = yk.MODES["dolu"]["opening_eski_16ara2"]
            self.assertTrue(any("temas" in x for x in yk.issues(sc["structure"], info)))
        finally:
            yk.MODES["dolu"]["opening"] = old


class TestCameraMenu(unittest.TestCase):
    @patch("core.hit_prompts.KASIRGA_MENU_AKTIF", True)   # 17 Ara: kasırga pasif; eski akış kodda duruyor, sınanır
    def test_keyboards(self):
        want = {"yeni:nehir_kopru": ["Nehir kenarı üst kat", "Köprü yanı çatı"],   # 23 Ara (6. tur): karşı kıyı sığmıyor
                "kasirga": ["Karşı balkon", "Karşı köşe balkon", "Yan balkon"],
                "yer_yarilmasi": ["Köşe çatı (sağa)", "Köşe çatı (sola)", "Yarık yanı çatı"]}
        self.assertEqual(set(km.keys()), {"yeni:nehir_kopru", "yeni:falez",   # 16 Ara (4): yağmur pasif
                                          "hat2:dolu_supercell", "kasirga", "yer_yarilmasi"})   # 17 Ara: dolu pasif
        for key in km.keys():
            cams = km.cameras(key)
            kb = bot.mod_camera_keyboard(key, "nx:a", "bk", last=cams[-1])
            texts = [b.text for row in kb.inline_keyboard for b in row]
            # 17 Ara gece: iki gruplu modda "⬆️ Yüksek ▾" / "👁 Göz hizası ▾" başlık satırları; kamera düğmesi değil
            heads = [t for t in texts if t.endswith(" ▾")]
            self.assertEqual(len(heads), 2 if len(km.groups(key)) == 2 else 0, key)
            texts = [t for t in texts if not t.endswith(" ▾")]
            self.assertEqual(texts[-2:], [bot.RANDOM_LABEL, "🔙 Geri"], key)
            self.assertEqual(len(texts), len(cams) + 2, key)
            self.assertTrue(texts[len(cams) - 1].endswith("✓ son"), texts)
            for k in cams:
                # 17 Ara gece: göz hizası kameraların düğmesi ortak havuzdan (ks.EYE_BUTTONS)
                self.assertTrue(k in km.BUTTONS[key] or k in ks.EYE_BUTTONS, (key, k))
            for row in kb.inline_keyboard:
                for b in row:
                    self.assertLessEqual(len(b.callback_data.encode()), 64)
            if key in want:
                self.assertEqual([km.button(key, k) for k in cams if not ks.is_eye(k)], want[key])   # 17 Ara gece: yüksekler aynen
        self.assertEqual(km.parse("kasirga", "K3", "r"), (False, None))   # pasif kamera menüde yok
        self.assertEqual(km.parse("kasirga", "K4", "r"), (True, "K4"))
        self.assertEqual(km.parse("kasirga", "r", "r"), (True, None))

    def test_menu_camera_kept_on_reroll(self):
        for mod in yk.active_modes():
            for k in yk.menu_cameras(mod):
                _reset()
                axes = set()
                for s in range(1, 9):   # re-roll: iptal edilen Onay geçmişe sayılmaz, kamera korunur
                    tb = yk.build_scene(mod, [], rng=random.Random(s), camera=k)["structure"]["yeni_kategori"]
                    self.assertEqual(tb["camera"], k)
                    axes.add((tb["mid"], tb["final"], tb["light"], tb["geo"]))
                self.assertGreater(len(axes), 1, f"{mod} {k}: diğer eksenler değişmiyor")
        for k in km.cameras("kasirga"):
            for s in SEEDS:
                tb = hp.kasirga_build_scene(None, hp.KASIRGA_EVENT, records=[], rng=random.Random(s),
                                            camera=k)["structure"]["kasirga"]
                self.assertEqual(tb["camera"], k)
        for k in km.cameras("yer_yarilmasi"):
            for s in range(1, 11):
                tb = y9.build_scene(None, hp.YER_YARILMASI_EVENT, records=[], rng=random.Random(s),
                                    camera=k)["structure"]["yer_yarilmasi"]
                self.assertEqual(tb["camera"], k)

    def test_last_camera_marker(self):
        _reset()
        with _dolu_aktif():   # 17 Ara: dolu pasif
            tb = yk.build_scene("dolu", None, rng=random.Random(3))["structure"]["yeni_kategori"]
        self.assertEqual(km.last_camera("yeni:dolu", None), tb["camera"])
        _reset()
        tb = y9.build_scene(None, hp.YER_YARILMASI_EVENT, None, rng=random.Random(3))["structure"]["yer_yarilmasi"]
        self.assertEqual(km.last_camera("yer_yarilmasi", None), tb["camera"])

    @patch("core.hit_prompts.KASIRGA_MENU_AKTIF", True)   # 17 Ara: kasırga pasif; eski akış kodda duruyor, sınanır
    def test_bot_steps(self):
        import asyncio
        from unittest.mock import AsyncMock, MagicMock, patch
        q = MagicMock()
        q.edit_message_text = AsyncMock()
        with patch.object(bot, "mod_last_camera", AsyncMock(return_value="K5")):
            # 23 Ara (6. tur): Köln (G12); Chicago (G9) sınıra sığmıyor, menüde yok
            asyncio.run(bot._on_yeni(q, MagicMock(), "ykg", ["nk", "G12"], bot.default_cfg()))
            kb = q.edit_message_text.call_args.kwargs["reply_markup"]
            self.assertIn("Köprü yanı çatı ✓ son", [b.text for row in kb.inline_keyboard for b in row])
            asyncio.run(bot._on_yeni(q, MagicMock(), "ykk", ["nk", "G12", "K5"], bot.default_cfg()))
            self.assertIn("Köprü yanı çatı (menüden", q.edit_message_text.call_args.args[0])
            kb = q.edit_message_text.call_args.kwargs["reply_markup"]
            self.assertTrue(kb.inline_keyboard[0][0].callback_data.endswith("ykok:nk:G12:K5"))
            asyncio.run(bot._on_kasirga(q, MagicMock(), "ksg", ["G7"], bot.default_cfg()))
            asyncio.run(bot._on_kasirga(q, MagicMock(), "ksk", ["G7", "K3"], bot.default_cfg()))
            self.assertIn("Geçersiz", q.edit_message_text.call_args.args[0])   # pasif kamera
            asyncio.run(bot._on_yer_yarilmasi(q, MagicMock(), "yyk", ["C1", "K4"], bot.default_cfg()))
            self.assertIn("Yarık yanı çatı", q.edit_message_text.call_args.args[0])
            asyncio.run(bot._on_hat2(q, MagicMock(), "h2g", ["h2d", "G1"], bot.default_cfg()))   # 16 Ara (5)
            kb = q.edit_message_text.call_args.kwargs["reply_markup"]
            self.assertIn("Arka kapı (göğüs hizası)", [b.text for row in kb.inline_keyboard for b in row])


if __name__ == "__main__":
    unittest.main()
