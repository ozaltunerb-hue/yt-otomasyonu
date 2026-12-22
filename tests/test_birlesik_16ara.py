"""16 Ara 2026 birleşik talimat (Aşama 3-9) testleri. GPT / Kie / Notion yok."""
import asyncio
import json
import os
import random
import sys
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.event_structure as es   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hat2 as h2   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.kayitli as kayit   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
from core.creative_pipeline import submit_issues   # noqa: E402

SEEDS = range(1, 41)


def _reset():
    for v in h1._MEMORY.values():
        v.clear()
    for v in yk._MEMORY.values():
        v.clear()
    yk._LAST_ONAY.clear()
    ks._LAST_ONAY_CAM.clear()
    h2._LAST_ONAY.clear()   # 16 Ara (5): Hat 2 re-roll hafızası
    import core.marina_axes as ma
    ma._MEMORY.clear()
    import pkgutil
    import core
    for mi in pkgutil.iter_modules(core.__path__):
        mod = sys.modules.get(f"core.{mi.name}")
        for name in dir(mod) if mod else []:
            if "MEMORY" in name:
                obj = getattr(mod, name)
                if isinstance(obj, list):
                    obj.clear()
                elif isinstance(obj, dict):
                    for v in obj.values():
                        if isinstance(v, list):
                            v.clear()


def _flags(key: str):
    """views() anahtarı → üretim bayrakları (olay, alan)."""
    import core.ates_tahliye as at
    if key.startswith("hat1:"):
        m = h1.MODES[key[5:]]
        return {"hat1": key[5:]}, m["event"], m["domain"]
    if key.startswith("yeni:"):
        return {"yeni_kategori": key[5:]}, yk.MODES[key[5:]]["event"], yk.DOMAIN
    if key.startswith("ates_tahliye:"):
        kind = key.split(":")[1]
        return {"ates_tahliye": kind}, at.MODES[kind]["event"], at.DOMAIN
    return {"kasirga": ({"kasirga": True}, hp.KASIRGA_EVENT, hp.KASIRGA_DOMAIN),
            "yer_yarilmasi": ({"yer_yarilmasi": True}, hp.YER_YARILMASI_EVENT, hp.YER_YARILMASI_DOMAIN),
            "baraj": ({"baraj": True}, hp.BARAJ_EVENT, hp.BARAJ_DOMAIN),
            "dalga24": ({"dalga24": True}, es.TIDAL, None)}[key]


def _cam_of(view: dict, prompt: str) -> str | None:
    """Prompt'taki kamera: herhangi bir aktif coğrafyayla biçimlenen kamera cümlesinin prompt'ta geçtiği en uzun eşleşme."""
    best, best_len = None, 0
    for k, t in view["cameras"].items():
        for g in view["geos"]:
            text = t(g) if callable(t) else str(t)
            if text and text in prompt and len(text) > best_len:
                best, best_len = k, len(text)
    return best


def _produce(flags, ev, dom):
    with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT"))), \
            patch.object(pg.settings, "IS_DRY_RUN", False):
        d = asyncio.run(pg.generate_creative_prompts({"domain": dom, "event": ev, **flags, "used_combos": [],
                                                      "recent_topics": []}))
    return d["scenes"][0]["prompt"]



def _yagmur_aktif():
    """16 Ara (4): 🌧 yağmur bombası pasif (menüde yok, üretilmez); kod ve metinler duruyor, metin testleri pasifi
    test süresince kaldırarak sürer."""
    from unittest.mock import patch as _p
    return _p.dict(yk.MODES_PASIF, {k: v for k, v in yk.MODES_PASIF.items() if k != "yagmur_bombasi"}, clear=True)

class TestCameraRotation40(unittest.TestCase):
    """4a: aynı modda art arda aynı kamera gelirse kırılır (40 tohum, süreç hafızası = tamamlanan üretim)."""

    def test_no_repeat_all_modes(self):
        for v in ks.views():
            if v.get("tek_kamera"):   # 22 Ara (10): dolu hit kopyası tek kamera (hit'teki gibi, talimat)
                continue
            with self.subTest(mod=v["key"]):
                _reset()
                flags, ev, dom = _flags(v["key"])
                cams = []
                for s in SEEDS:
                    random.seed(1000 + s)
                    p = _produce(flags, ev, dom)
                    cams.append(_cam_of(v, p))
                    self.assertIsNotNone(cams[-1], f"{v['key']}: kamera bulunamadı: {p}")
                for i in range(1, len(cams)):
                    self.assertNotEqual(cams[i], cams[i - 1], f"{v['key']} tohum {i + 1}: {cams}")
                if v["key"].startswith("hat1:"):   # 4c: ≥4 kamera, son 2 üretim elenir
                    for i in range(2, len(cams)):
                        self.assertNotIn(cams[i], cams[i - 2:i], f"{v['key']} tohum {i + 1}: {cams}")

    def test_reroll_eliminates_cancelled_camera(self):
        """Re-roll: iptal edilen Onay geçmişe sayılmaz (records boş) ama o anki kamera elenir."""
        for mod in h1.active_modes():
            if h1.MODES[mod].get("camera_hit_istisna"):   # 22 Ara (10): dolu hit kopyası tek kamera (hit'teki gibi, talimat)
                continue
            for s in SEEDS:
                _reset()
                a = h1.build_scene(mod, [], rng=random.Random(s))["structure"]["hat1"]["camera"]
                b = h1.build_scene(mod, [], rng=random.Random(s))["structure"]["hat1"]["camera"]
                self.assertNotEqual(a, b, f"{mod} tohum {s}")

    def test_menu_camera_kept_on_reroll(self):
        for mod in h1.active_modes():
            if h1.MODES[mod].get("camera_hit_istisna"):   # 22 Ara (10): dolu hit kopyası tek kamera (hit'teki gibi, talimat)
                continue
            _reset()
            for s in range(1, 6):
                tb = h1.build_scene(mod, [], rng=random.Random(s), camera="K4")["structure"]["hat1"]
                self.assertEqual(tb["camera"], "K4")

    def test_rejected_pairs(self):
        geo = h1.fitting_geos("dalga")[0]
        with patch.object(ks, "REJECTED_PAIRS", [("hat1:dalga", "K1", geo)]):
            for s in SEEDS:
                _reset()
                ax = h1.pick("dalga", [], random.Random(s), geo)
                self.assertNotEqual(ax["camera"], "K1")
        self.assertEqual(ks.REJECTED_PAIRS, [])   # 4d: şimdilik boş


class TestCameras(unittest.TestCase):
    def test_k3_pasif_k4_k5_active(self):
        for mod in h1.active_modes():
            cams = h1.cameras(mod)
            if h1.MODES[mod].get("camera_hit_istisna"):   # 22 Ara (10): dolu hit kopyası tek kamera (hit'teki gibi, talimat)
                self.assertEqual(cams, ["K1"])
                continue
            self.assertNotIn("K3", cams, mod)
            self.assertIn("K4", cams, mod)
            self.assertIn("K5", cams, mod)
            self.assertRegex(h1.MODES[mod]["cameras"]["K4"], r"third-floor (balcony|terrace|window)")
            if mod in ("ates", "ates_yandan"):   # 22 Ara (3. tur): yandan geçiş aynı kameralar; 17 Ara gece: şehir kenarı sürümü, sığma için kısa ("on the flat rooftop right beside it")
                self.assertRegex(h1.MODES[mod]["cameras"]["K5"], r"flat rooftop right beside")
            else:
                self.assertRegex(h1.MODES[mod]["cameras"]["K5"], r"(rooftop( terrace)?|top-floor window) of the corner (building|house)")
            for k in [c for c in cams if not c.startswith("G")]:   # 17 Ara gece: göz hizası kameralar ayrı test
                self.assertNotRegex(h1.MODES[mod]["cameras"][k], r"second floor|second-floor|ground level")

    def test_every_view_has_two_cameras_per_geo(self):
        for v in ks.views():
            self.assertGreaterEqual(len(v["cameras"]), 1 if v.get("tek_kamera") else 2, v["key"])   # 22 Ara (10): dolu hit kopyası tek kamera (hit'teki gibi, talimat)


class TestLandmarks(unittest.TestCase):
    def test_no_far_landmark_phrase_in_prompts(self):
        for v in ks.views():
            for g, d in v["geos"].items():
                self.assertNotRegex(d.get("setting") or "", ks.FAR_RX, f"{v['key']} {g}")
                # 17 Ara toplu: "Australian bush town" simgesiz istisna (Bahadır: simge gerekmez)
                self.assertTrue(d.get("landmark") or d.get("simge_istisna"), f"{v['key']} {g}: simgesiz aktif coğrafya")

    def test_hat1_landmark_line(self):
        for mod in h1.active_modes():
            _reset()
            sc = h1.build_scene(mod, [], rng=random.Random(3))
            p = sc["prompt"]
            if h1.MODES[mod].get("simge_kapali"):   # 22 Ara (4. tur): ateş hortumunda simge yok
                self.assertNotIn("untouched", p, mod)
                self.assertNotIn("close and large right behind", p, mod)
                continue
            if h1.MODES[mod]["geos"][sc["structure"]["hat1"]["geo"]].get("erupts"):
                continue   # simge patlayan volkanın kendisi: simge satırı yok
            if h1.MODES[mod]["geos"][sc["structure"]["hat1"]["geo"]].get("landmark_in_setting"):
                self.assertIn("standing close and large right behind the street", p)   # 22 Ara (10): dolu hit'i
                continue
            own = h1.MODES[mod]["geos"][sc["structure"]["hat1"]["geo"]].get("landmark_line")
            if own:   # 17 Ara: setting'de "close and large right behind" + kısa satır / Rio istisna satırı
                self.assertIn(own.format(landmark=h1.MODES[mod]["geos"][sc["structure"]["hat1"]["geo"]]["landmark"]),
                              p, mod)
                continue
            self.assertIn("stands close and large right behind the action, filling a large part of the background",
                          p, mod)
            self.assertNotRegex(p, ks.FAR_RX)

    def test_rio_and_city_bus(self):
        self.assertIn("colorful painted concrete houses stacked up the hillside", h1.MODES["heyelan"]["geos"]["L6"]["text"])
        self.assertNotIn("brick houses", h1.MODES["heyelan"]["geos"]["L6"]["text"])
        for g in ("L5", "L6"):
            vs = " ".join(h1.vehicles("heyelan", g).values()) if isinstance(h1.vehicles("heyelan", g), dict) \
                else " ".join(h1.vehicles("heyelan", g))
            self.assertNotIn("school bus", vs, g)

    def test_india_pasif(self):
        for pasif, choose in ((hp.HORTUM_GEOS_PASIF, hp.hortum_choose_geo), (hp.CADDE_GEOS_PASIF, hp.cadde_choose_geo),
                              (hp.DONMA_GEOS_PASIF, hp.donma_choose_geo)):
            self.assertIn("G6", pasif)
            for s in SEEDS:
                self.assertNotEqual(choose([], random.Random(s)), "G6")


class TestYeni(unittest.TestCase):
    def test_lav_pasif(self):
        self.assertNotIn("lav_patlamasi", yk.active_modes())
        self.assertIsNone(yk.by_code(yk.MODES["lav_patlamasi"]["code"]))

    def test_texts_16ara_verbatim(self):
        """Metni bilerek değişen yeni kategoriler (eski 10 Ara kilidinden çıkarıldı)."""
        self.assertEqual(yk.MODES["falez"]["opening_eski_16ara2"],   # 16 Ara (2): ilk karede temas açılışı geldi
                         "From the first frame a huge slab of the canyon wall above a lake cracks loose and is already "
                         "leaning out over the water; twelve tourist boats, each carrying eight people, float right "
                         "below it.")
        y = yk.MODES["yagmur_bombasi"]
        self.assertEqual(yk.YAGMUR_ACILIS_16ARA,
                         "In the very first frame a wall of torrential rain slams straight down onto the town and the "
                         "water explodes outward along the ground in every direction, flattening trees and sweeping "
                         "across the street.")
        # 16 Ara (3): açılış yeniden değişti (tests/test_test_turu_16ara3.py); 16 Ara hâli kayıtta
        self.assertEqual(y["opening_eski_16ara3"], yk.YAGMUR_ACILIS_16ARA + " Eight people sprint into the building "
                                                                            "across the street.")
        self.assertEqual(y["mids"]["M3"], "A large tree snaps and falls across the waterfront street as four people "
                                          "run into the hotel.")
        self.assertEqual(y["mod_ek_eski_16ara2"], yk.PATLAMA_YASAGI)
        self.assertEqual(y["mod_ek"], yk.PATLAMA_YASAGI_V8)   # 16 Ara (2): kamera tekrarı ORTAK_EK_V8'e birleşti
        for mod in ("falez", "yagmur_bombasi"):
            self.assertEqual(yk.MODES[mod]["opening"], yk.MODES[mod]["opening"].strip())

    def test_yagmur_opening_and_ban(self):
        m = yk.MODES["yagmur_bombasi"]
        self.assertTrue(m["opening"].startswith(yk.YAGMUR_ACILIS_16ARA3))   # 16 Ara (3)
        for w in ("column", "funnel", "spinning", "rotating", "vortex", "twister"):
            self.assertRegex(f"a {w} of rain", yk.YAGMUR_YASAK_RX)
        _reset()
        for s in SEEDS:
            with _yagmur_aktif():   # 16 Ara (4): yağmur pasif; metin hâlâ sınanır
                p = yk.build_scene("yagmur_bombasi", [], rng=random.Random(s))["prompt"]
            self.assertIsNone(yk.YAGMUR_YASAK_RX.search(p), p)
            self.assertRegex(p, r"(run|sprint)\w* into the (building|hotel)")   # somut kaçış hedefi


class TestBomba(unittest.TestCase):
    def test_hit_verbatim_from_record(self):
        rep = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports",
                                "hat1_hitler_2026-12-09.md"), encoding="utf-8").read()
        hit = rep.split("## Volkan bombaları")[1].split("```")[1].strip()
        self.assertEqual(h1.HIT_BOMBA, hit)

    def test_only_geo_landmark_camera_change(self):
        _reset()
        for s in SEEDS:
            p = h1.build_scene("bomba", [], rng=random.Random(s))["prompt"]
            # 16 Ara (3): taşlar/yakınlık/final onaylı değişti (tests/test_test_turu_16ara3.py); hit'ten kalanlar:
            for keep in ("and slam into a village street",
                         "dodging around the burning vehicles as the village transforms into a fiery maze.",
                         "collides with a shop sign, sending it crashing down, narrowly missing a fleeing pedestrian."):
                self.assertIn(keep, p)
            self.assertIn("never pans, turns or follows", p)
            self.assertNotIn("pans to follow", p)
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)


class TestHat2(unittest.TestCase):
    def test_dolu_verbatim(self):
        sc = h2.build_scene("dolu_supercell")
        p = sc["prompt"]
        self.assertTrue(h2.DOLU_STORY_16ARA.startswith("In the very first frame giant hailstones are already hammering a riverfront "
                                     "street in St. Louis under a deep green-tinted supercell sky"))
        self.assertTrue(h2.DOLU_STORY_16ARA2.startswith("In the very first frame giant hailstones are already smashing "
                                                        "into the parked cars of a riverfront street in St. Louis"))
        self.assertTrue(p.startswith(h2.OPENING))   # 16 Ara (5): v2 açılışı (huni ilk karede yerde)
        self.assertTrue(h2.DOLU_CAMERA.startswith(h2.CAMERAS["K1"].split("; the camera")[0]))   # K1 aynı yer
        self.assertIn("Real time, never slow motion, people run at full speed.", p)
        self.assertIn("No readable signs, text or flags.", p)
        self.assertLessEqual(len(p.split()), h2.MAX_WORDS)
        self.assertLessEqual(len(p), h2.MAX_CHARS)
        info = {"prompt": p, "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(submit_issues(sc["structure"], info), [])
        self.assertTrue(submit_issues(sc["structure"], {**info, "prompt": p + " x"}))

    def test_menu(self):
        kb = bot.domain_keyboard(bot.default_cfg())
        self.assertIn(bot.HAT2_CATEGORY_BUTTON, [b.text for row in kb.inline_keyboard for b in row])
        self.assertEqual([b.text for row in bot.hat2_mode_keyboard().inline_keyboard for b in row][0],
                         "🧊 DOLU · YEŞİL SUPERCELL")


class TestHat1CameraMenu(unittest.TestCase):
    def test_keyboard(self):
        kb = bot.hat1_camera_keyboard("dalga", "D1", last="K4")
        texts = [b.text for row in kb.inline_keyboard for b in row]
        self.assertIn("Balkon ✓ son", texts)
        self.assertIn("Köşe çatı", texts)
        self.assertIn(bot.RANDOM_LABEL, texts)
        self.assertFalse(any("Geniş" in t for t in texts))   # K3 pasif
        self.assertEqual(bot.parse_hat1_cam("dalga", "K3"), (False, None))
        self.assertEqual(bot.parse_hat1_cam("dalga", "K5"), (True, "K5"))
        self.assertEqual(bot.parse_hat1_cam("dalga", bot.RANDOM_ID), (True, None))

    def test_last_camera(self):
        _reset()
        tb = h1.build_scene("orman", None, rng=random.Random(1))["structure"]["hat1"]
        self.assertEqual(h1.last_camera("orman", None), tb["camera"])


class TestKayitAndCredit(unittest.TestCase):
    def test_credit_line(self):
        self.assertIn("okunamadı", bot.credit_line(None))
        self.assertIn("⚠️ Kredi yetersiz", bot.credit_line(100))
        self.assertNotIn("yetersiz", bot.credit_line(500))

    def test_save_and_verbatim_reonay(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"KAYITLI_PROMPT_PATH": os.path.join(d, "k.json")}):
            _reset()
            sc = h1.build_scene("sel", [], rng=random.Random(5))
            info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
            rid = kayit.save(info, sc["structure"], kayit.NEDEN_RET, event=sc["event"], domain=sc["domain"])
            rec = kayit.get(rid)
            self.assertEqual(rec["prompt"], sc["prompt"])
            self.assertEqual(rec["mod"], "hat1_sel")
            self.assertTrue(rec["cografya"] and rec["kamera"] and rec["ts"])
            self.assertEqual(kayit.recent()[0]["id"], rid)
            back = kayit.build_scene(rid)
            self.assertEqual(back["prompt"], sc["prompt"])
            binfo = {"prompt": back["prompt"], "story": back["story"], "style_suffix": back["style_suffix"]}
            self.assertEqual(submit_issues(back["structure"], binfo), [])
            self.assertTrue(submit_issues(back["structure"], {**binfo, "prompt": "değişti"}))

    def test_saved_reonay_forces_approval(self):
        """/kayitli seçimi Onay kapalı olsa da Onay açık üretir (Onay'sız Kie'ye gitmez)."""
        import inspect
        src = inspect.getsource(bot._on_saved)
        self.assertIn('"approval": True', src)

    def test_autosave_on_kie_errors(self):
        import main
        src = inspect_src = __import__("inspect").getsource(main.run_pipeline_impl) if hasattr(main, "run_pipeline_impl") \
            else open(main.__file__, encoding="utf-8").read()
        for reason in ("🚫 Kie reddi", "❌ hata", "⏳ zaman aşımı"):
            self.assertIn(f'_autosave(meta, "{reason}")', inspect_src or src)


if __name__ == "__main__":
    unittest.main()
