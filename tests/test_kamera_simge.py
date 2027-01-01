"""Kamera çeşitliliği + simge yapı zorunluluğu (10 Ara 2026, Bahadır): iki kalıcı kural, tüm aktif üretim modları.

core/kamera_simge.views() Hat 1 (9 mod) + Yeni 6 + kasırga + yer yarılması v9 + baraj v5 + mahalle/helikopter tahliyesi
+ dev dalga 24 Eyl v2 görünümlerini verir; bu dosya hepsini aynı kurallarla gezer:
- en az 3 aktif kamera; hiçbir kamera cümlesinde takip/çevirme/göz hizası/yer seviyesi yok
- en az 3 aktif coğrafya, en az yarısı ABD, Asya yok; her coğrafyada simge yapı alanı dolu ve setting metninde geçiyor
- simge yapı hiçbir beat'te geçmiyor; MOD_EK simge satırı var
- her aktif prompt ≤230 kelime ve ≤1400 karakter ve simge satırını içeriyor
- art arda iki üretimde aynı kamera yok (süreç hafızasıyla 12 üretim)
- (kamera, coğrafya) paylaşılmış birleşimi kalıcı elenir
- Heyelan Hat 1 Onay "Hikâye" bölümünde final cümlesi bir kez
"""
import json
import os
import random
import unittest

for _k, _v in {"KIE_API_KEY": "ci-dummy", "OPENAI_API_KEY": "sk-ci-dummy", "NOTION_SOCIAL_TOKEN": "ci-dummy",
               "NOTION_DB_YOUTUBE_OTOMASYON": "ci-dummy"}.items():
    os.environ.setdefault(_k, _v)

import core.event_structure as es   # noqa: E402,F401  (döngüsel import sırası)
import core.hit_prompts as hp   # noqa: E402
import core.kamera_simge as ks   # noqa: E402

VIEWS = ks.views()
# 16 Ara 2026: + hat1:bomba (7a), - yeni:lav_patlamasi (7b, pasif)
EXPECTED_KEYS = ({f"hat1:{m}" for m in ("ates", "orman", "kul", "sel", "hortum", "cadde", "heyelan", "dalga", "bomba")}
                 | {f"yeni:{m}" for m in ("nehir_kopru", "falez")}   # 16 Ara ek (2): kum pasif; (4): yağmur pasif
                 | {"yer_yarilmasi", "baraj", "ates_tahliye:mahalle", "ates_tahliye:heli", "dalga24"}
                 | {"hat1:meteor"}   # 17 Ara: + meteor Hat 1; - yeni:dolu, - kasırga (pasif, simge kuralı)
                 | {"hat1:dolu"}   # 22 Ara (madde 10): ⭐ dolu hit kopyası
                 )   # 22 Ara (3. tur) hat1:ates_yandan eklendi; 22 Ara (4. tur) pasif (HIT_ATES birebir kararı)
# 17 Ara simge kuralı (Bahadır): talimattaki onaylı liste "en az 3 coğrafya, yarısı ABD" kuralının yerine geçer
# (aktif coğrafya sayısı, ABD sayısı); her modda en az bir ABD
# 17 Ara toplu (madde 5): ates/orman + Vancouver + bush, sel + Toronto/Köln/Hamburg/Londra, dalga + Sidney,
# nehir + Köln, falez + Twelve Apostles/Lake Powell
SIMGE_17ARA_SAYI = {"hat1:ates": (5, 1), "hat1:ates_yandan": (5, 1), "hat1:orman": (5, 1), "hat1:kul": (3, 2), "hat1:sel": (9, 4), "hat1:hortum": (4, 3),
                    "hat1:cadde": (3, 1), "hat1:heyelan": (3, 1), "hat1:dalga": (6, 3), "hat1:bomba": (3, 2),
                    "hat1:meteor": (4, 2), "yeni:nehir_kopru": (6, 3), "yeni:falez": (4, 2), "yer_yarilmasi": (5, 4),
                    "baraj": (1, 1), "ates_tahliye:mahalle": (3, 1), "ates_tahliye:heli": (3, 1), "dalga24": (4, 2),
                    "hat1:dolu": (4, 3)}   # 22 Ara (10): Dallas, Calgary, Chicago, Oklahoma City


def _cam_of(result: dict) -> str:
    axes = json.loads(result["axes_json"])["axes"]
    return axes.get("kamera") or axes["iskelet"].split("|")[0]


class TestViews(unittest.TestCase):
    def test_all_active_modes_covered(self):
        self.assertEqual({v["key"] for v in VIEWS}, EXPECTED_KEYS)

    def test_three_cameras(self):
        # 16 Ara (4b): uzak/geniş K3 tipi kameralar pasif; her modda en az 2, Hat 1'de en az 4 (4c: 2 yakın kamera)
        for v in VIEWS:
            if v.get("tek_kamera"):   # 22 Ara (10): dolu hit kopyası, kamera hit'teki gibi (talimat)
                self.assertEqual(len(v["cameras"]), 1, v["key"])
                continue
            self.assertGreaterEqual(len(v["cameras"]), 4 if v["key"].startswith("hat1:") else 2, v["key"])

    def test_camera_sentences_high_fixed(self):
        for v in VIEWS:
            for k, f in v["cameras"].items():
                for g in v["geos"]:
                    text = f(g)
                    self.assertEqual(ks.camera_issues(text), [], (v["key"], k, g, text))
                    self.assertNotIn("{landmark}", text)

    def test_geos_landmark_region(self):
        for v in VIEWS:
            geos = v["geos"]
            regions = [g["region"] for g in geos.values()]
            self.assertEqual((len(geos), regions.count("ABD")), SIMGE_17ARA_SAYI[v["key"]], (v["key"], regions))
            self.assertGreaterEqual(regions.count("ABD"), 1, v["key"])
            # 10 Ara (2) (Bahadır): kum fırtınasında Dubai (Orta Doğu) açık talimatla; 17 Ara: meteor Sidney
            # 17 Ara toplu: yüksek gelirli kitle coğrafyası Kanada + Okyanusya (Avustralya) her modda serbest
            allowed = ({"ABD", "Kanada", "Avrupa", "LatAm", "Okyanusya"}
                       | ({"Orta Doğu"} if v["key"] == "yeni:kum_firtinasi" else set())
                       | ({"Okyanusya"} if v["key"] == "hat1:meteor" else set()))
            self.assertTrue(set(regions) <= allowed, (v["key"], regions))
            for gid, g in geos.items():
                if g.get("simge_istisna"):   # 17 Ara toplu: Australian bush town, simge gerekmez
                    continue
                self.assertTrue(g["landmark"], (v["key"], gid))
                # 10 Ara (2): coğrafyaya özel simge satırı ("line") varsa simge o satırda da sayılır (Washington:
                # setting'de patlayan St. Helens, Rainier yalnız "stands untouched" satırında)
                where = g["setting"] + " " + (g.get("line") or "")
                self.assertIn(ks.landmark_core(g["landmark"]).lower(), where.lower(), (v["key"], gid))

    def test_landmark_never_in_beats(self):
        for v in VIEWS:
            beats = " ".join(v["beats"]).lower()
            for gid, g in v["geos"].items():
                if g.get("simge_istisna"):
                    continue
                self.assertNotIn(ks.landmark_core(g["landmark"]).lower(), beats, (v["key"], gid))

    def test_mod_ek_landmark_line(self):
        for v in VIEWS:
            for gid, g in v["geos"].items():
                line = v["mod_ek"](gid)
                if g.get("simge_kapali"):   # 22 Ara (4. tur): ateş hortumunda simge kuralı kapalı, satır yok
                    self.assertEqual(g["line"], "", (v["key"], gid))
                    self.assertEqual(line, "", (v["key"], gid))
                    continue
                if g.get("simge_istisna"):   # 17 Ara toplu: simgesiz bush kasabası, satır yok
                    self.assertEqual(g["line"], "", (v["key"], gid))
                    continue
                if g.get("simge_dogal"):   # 17 Ara toplu: doğal simge (Twelve Apostles, Lake Powell) setting cümlesinde
                    self.assertEqual(g["line"], "", (v["key"], gid))
                    self.assertIn(g["landmark"].lower(), g["setting"].lower(), (v["key"], gid))
                    continue
                if g.get("erupts"):   # 10 Ara (2): simge patlayan volkanın kendisi, "stays untouched" satırı yok
                    self.assertEqual(g["line"], "", (v["key"], gid))
                    self.assertNotIn(g["landmark"], line, (v["key"], gid))
                elif g.get("line") is not None:
                    self.assertTrue(g["line"], (v["key"], gid))
                    self.assertIn(g["line"], line, (v["key"], gid))
                else:
                    self.assertTrue(ks.landmark_line(g["landmark"], mod_key=v["key"]) in line
                                    or ks.landmark_line(g["landmark"], short=True, mod_key=v["key"]) in line,
                                    (v["key"], gid, line))

    def test_pasif_geos_have_reason(self):
        for v in VIEWS:
            for gid, why in v["pasif_geos"].items():
                self.assertNotIn(gid, v["geos"], v["key"])
                self.assertTrue(why, (v["key"], gid))

    def test_prompts_fit_and_carry_landmark(self):
        for v in VIEWS:
            rows = v["prompts"]()
            self.assertTrue(rows, v["key"])
            lines = {ks.landmark_line(g["landmark"], short=s, mod_key=v["key"])   # 16 Ara: eski satırlı modlar
                     for g in v["geos"].values() for s in (False, True)}
            lines |= {g["line"] for g in v["geos"].values() if g.get("line")}
            lines |= {g["setting"] for g in v["geos"].values() if g.get("erupts")}   # 10 Ara (2): simge = volkan
            lines |= {g["setting"] for g in v["geos"].values()   # 17 Ara toplu: doğal simge / bush istisnası
                      if g.get("simge_dogal") or g.get("simge_istisna")}
            for key, p in rows:
                self.assertLessEqual(len(p.split()), 230, (v["key"], key))
                self.assertLessEqual(len(p), 1400, (v["key"], key))
                self.assertTrue(any(x in p for x in lines), (v["key"], key))
                self.assertEqual(ks.camera_issues(p), [], (v["key"], key))


class TestHat1CloseLine(unittest.TestCase):
    def test_close_line_and_mudflow(self):
        import core.hat1 as h1
        for mod in h1.MODES:
            for key, p in h1.combos(mod, active_only=False):
                if mod == "meteor":   # 17 Ara: hit'in kendi ifadesi ("no person, face or tall building close ...")
                    if ks.is_eye(key[3]):   # 17 Ara sabah: göz hizası G6/G7, kısıt ayrı cümle (EYE_MODES keep)
                        self.assertIn(ks.CLOSE_PHRASE, p.lower(), (mod, key))
                        continue
                    self.assertIn(h1.CLOSE_PHRASE_METEOR, p.lower(), (mod, key))
                    continue
                if mod == "kul":   # 18 Ara: v11 birebir, kalabalık kameranın altında "big in frame" (bütün kameralar)
                    self.assertNotIn(ks.CLOSE_PHRASE, p.lower(), (mod, key))
                    continue
                if mod == "ates":   # 22 Ara (4. tur): HIT_ATES birebir, ifade hit'in kendi kamera cümlesinde (bir kez)
                    self.assertEqual(p.lower().count(ks.CLOSE_PHRASE), 1, (mod, key))
                    continue
                if mod == "ates_yandan":   # 22 Ara (3. tur): yandan geçiş aynı; 17 Ara gece göz hizası, 17 Ara sabah tüm kameralar: insanlar kameranın yanından geçer
                    self.assertNotIn(ks.CLOSE_PHRASE, p.lower(), (mod, key))
                    continue
                self.assertIn(ks.CLOSE_PHRASE, p.lower(), (mod, key))
        self.assertIn("The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never "
                      "ocean-like waves or white foam.", h1.mod_ek("heyelan", h1.geos("heyelan")[0]))

    def test_heyelan_onay_final_once(self):
        import core.hat1 as h1
        h1._MEMORY["heyelan"].clear()
        for seed in range(6):
            res = h1.build_scene("heyelan", None, rng=random.Random(seed))
            tb = res["structure"]["hat1"]
            final = h1.beat_text_of("heyelan", tb["beat"], None, tb["geo"])   # 1 Oca 2027: coğrafyanın kendi metni
            tr = res["trace"]   # Onay "Hikâye" bölümü = açılış + orta + final (hp.mode_display)
            hik = " ".join(x for x in (tr["key_visual"], tr["beat_2_text"], tr["beat_3_text"]) if x and x != "-")
            self.assertEqual(hik.count(final.split("{")[0]), 1, (seed, hik))


class TestYyHat1Pasif(unittest.TestCase):
    """10 Ara (Bahadır): yy Hat 1 230 kelimeye sığmıyor -> pasif (kod duruyor, menüde yok); yer yarılması v9 aktif."""
    def test_pasif(self):
        import core.hat1 as h1
        self.assertIn("yy", h1.MODES)
        self.assertIn("yy", h1.MODES_PASIF)
        self.assertNotIn("yy", h1.active_modes())
        self.assertIsNone(h1.by_code(h1.MODES["yy"]["code"]))
        with self.assertRaises(es.StructureError):
            h1.build_scene("yy", None, rng=random.Random(1))

    def test_bot_menu(self):
        import bot
        cbs = [b.callback_data for r in bot.yer_yarilmasi_event_keyboard().inline_keyboard for b in r]
        self.assertFalse(any(":h1m:h1y" in c or c.endswith("h1m:h1y") for c in cbs), cbs)
        for dom in bot.DOMAIN_KEYS:
            self.assertNotIn("yy", bot.hat1_modes_for(dom), dom)


class TestCameraRotation(unittest.TestCase):
    N = 12

    def _run(self, name, build, reset):
        reset()
        cams = [_cam_of(build(random.Random(s))) for s in range(self.N)]
        for a, b in zip(cams, cams[1:]):
            self.assertNotEqual(a, b, (name, cams))
        # 16 Ara (4b): K3 pasif; 2 kameralı modlarda dönüşüm iki kamera arasında
        self.assertGreaterEqual(len(set(cams)), 2 if name.split(":")[0] in ("yeni", "kasirga", "yy_v9") else 3,
                                (name, cams))

    def test_hat1(self):
        import core.hat1 as h1
        for mod in h1.active_modes():
            if h1.MODES[mod].get("camera_hit_istisna"):   # 22 Ara (10): tek kamera (hit'teki gibi), dönüşüm yok
                continue
            self._run(f"hat1:{mod}", lambda r, m=mod: h1.build_scene(m, None, rng=r), h1._MEMORY[mod].clear)

    def test_yeni(self):
        import core.yeni_kategoriler as yk
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            self._run(f"yeni:{mod}", lambda r, m=mod: yk.build_scene(m, None, rng=r), yk._MEMORY[mod].clear)

    def test_kasirga(self):
        def reset():
            hp._KASIRGA_CAMERA_MEMORY.clear()
            hp._KASIRGA_GEO_MEMORY.clear()
        self._run("kasirga", lambda r: hp.kasirga_build_scene(hp.KASIRGA_DOMAIN, hp.KASIRGA_EVENT, rng=r), reset)

    def test_yy_v9(self):
        import core.yy_v9 as y9
        self._run("yy_v9", lambda r: y9.build_scene(hp.YER_YARILMASI_DOMAIN, hp.YER_YARILMASI_EVENT, rng=r),
                  y9._MEMORY.clear)

    def test_baraj_v5(self):
        import core.baraj_v5 as b5
        self._run("baraj_v5", lambda r: b5.build_scene(hp.BARAJ_DOMAIN, hp.BARAJ_EVENT, rng=r), b5._MEMORY.clear)

    def test_tahliye(self):
        import core.ates_tahliye as at
        for kind in at.MODES:
            self._run(f"tahliye:{kind}", lambda r, k=kind: at.build_scene(k, None, rng=r), at._MEMORY[kind].clear)


class TestSharedCameraGeo(unittest.TestCase):
    def test_pool(self):
        hist = [{"kamera": "K2", "cografya": "G1", "shared": True}, {"kamera": "K1", "cografya": "G2"}]
        banned = ks.shared_cam_geo(hist)
        self.assertEqual(banned, {("K2", "G1")})
        self.assertEqual(ks.camera_pool(["K1", "K2", "K3"], hist, "G1", banned), ["K3"])
        # 16 Ara (4a): son 2 üretimin kamerası elenir (K2, K1); son 1 ile eski davranış
        self.assertEqual(ks.camera_pool(["K1", "K2", "K3"], hist, "G2", banned), ["K3"])
        self.assertEqual(ks.camera_pool(["K1", "K2", "K3"], hist, "G2", banned, block=1), ["K2", "K3"])

    def test_skeleton_filter(self):
        sks = ["K1|M1|F1", "K2|M1|F1", "K3|M1|F1"]
        hist = [{"kamera": "K3"}]
        out = ks.skeleton_camera_filter(sks, hist, "G1", {("K1", "G1")})
        self.assertEqual(out, ["K2|M1|F1"])


if __name__ == "__main__":
    unittest.main()
