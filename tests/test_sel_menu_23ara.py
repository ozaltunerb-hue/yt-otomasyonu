"""23 Ara 2026 (3. tur) 🌊 Ani sel kamera menüsü temizliği (Bahadır). GPT / Kie / Notion çağrısı yok.

⭐ Hit kopyası (ani sel) HAT 1 menüsünde yalnız yüksek ve coğrafyanın BÜTÜN araçlarıyla sınıra sığan kameralar görünür ve
seçilir. Prompt metinleri ve diğer bütün modlar (ateş hortumu dahil) bayt bayt aynı."""
import asyncio
import hashlib
import json
import os
import random
import sys
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.dolu_sahne as ds   # noqa: E402
import core.event_structure as es   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
from test_kul_seattle_1oca import kul_washington   # noqa: E402  (1 Oca 2027: kül'de yalnız Washington -> Seattle değişti)

M = "sel"
FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "pre_sel_menu_23ara.json")
# Elle yazılı beklenen menü (koddan bağımsız)
MENU = {"S3": ["K1", "K4"],                 # Chicago
        "S4": ["K1"],                       # New York
        "S9": ["K1", "K4", "K5"],           # Seattle
        "S11": ["K1", "K4", "K5"],          # Dallas
        "S12": ["K1", "K4", "K5"],          # Rio
        "S13": ["K1", "K4"],                # Toronto
        "S14": ["K1", "K4"],                # Köln
        "S15": ["K1", "K2", "K4", "K5"],    # Hamburg
        "S16": ["K1", "K4", "K5"]}          # Londra
# 31 Ara: açılış kısalınca sınıra sığan ama Bahadır kararıyla menüye alınmayan çiftler
SIGAN_KAPALI = {("S4", "K4"), ("S9", "K2"), ("S11", "K2"), ("S12", "K2"), ("S13", "K5"), ("S14", "K5")}
ACILIS_23ARA = ("A waist-high wall of brown muddy floodwater bursts into the street right below the camera, while a second "
                "wall of water surges in from the far end of the street at the same time. Five people immediately flee "
                "from the overpowering surge.")
ACILIS_31ARA = ("In the very first frame waist-high brown floodwater is already pouring between parked cars right below "
                "the camera, while a second wall of water surges in from the far end of the street. Five people are "
                "already sprinting for doorways.")


def _sha(rows):
    return {"n": len(rows), "sha": hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()}


def _kb(markup):
    return [f"{b.text}|{b.callback_data}" for row in markup.inline_keyboard for b in row]


def _clear(mod):
    h1._MEMORY[mod].clear()
    h1._LAST_ONAY_BEAT.pop(mod, None)
    ks._LAST_ONAY_CAM.pop(f"hat1:{mod}", None)


def snapshot() -> dict:
    """Değişiklikten önce fixture'a yazıldı; testte yeniden hesaplanıp karşılaştırılır."""
    out = {"prompts": {}, "menus": {}, "runs": {}}
    for v in ds.all_views():
        if v["key"] != f"hat1:{M}":
            out["prompts"][v["key"]] = _sha([f"{k!r}|{p}" for k, p in v["prompts"]()])
    for mod in h1.MODES:   # ani sel dahil: süzgeçsiz bütün birleşimler (pasif coğrafya, final ve göz hizası da)
        ps = list(h1.combos(mod, active_only=False))
        if mod == M:   # 31 Ara: yalnız açılış değişti; eskisi geri konunca bütün metinler 23 Ara ile bayt bayt aynı
            assert all(p.count(ACILIS_31ARA) == 1 for _, p in ps)
            ps = [(k, p.replace(ACILIS_31ARA, ACILIS_23ARA)) for k, p in ps]
        out["prompts"]["hat1_full:" + mod] = _sha([f"{k!r}|{p}" for k, p in ps])
        out["menus"]["geo:" + mod] = _kb(bot.hat1_geo_keyboard(mod))
        if mod == M:
            continue
        out["menus"]["kamera:" + mod] = {g: _kb(bot.hat1_camera_keyboard(mod, g)) for g in [*h1.fitting_geos(mod), "r"]}
        out["menus"]["kamera_metni:" + mod] = bot.hat1_camera_text(mod, None)
        if mod in h1.active_modes():   # tohumlu üretimler: seçim sırası da aynı
            _clear(mod)
            out["runs"][mod] = _sha([h1.build_scene(mod, None, random.Random(s))["prompt"] for s in range(40)])
            _clear(mod)
    for key in km.keys():
        out["menus"]["mod:" + key] = _kb(bot.mod_camera_keyboard(key, "x", "y"))
    return out


class _Temiz(unittest.TestCase):
    def setUp(self):
        _clear(M)
        self.addCleanup(_clear, M)


class TestMenu(_Temiz):
    def test_menu_per_geo(self):
        self.assertEqual(h1.fitting_geos(M), list(MENU))   # coğrafya menüsü aynı
        for g, want in MENU.items():
            self.assertEqual(h1.menu_cameras(M, g), want, g)
            data = [x.split("|")[1] for x in _kb(bot.hat1_camera_keyboard(M, g))]
            code = h1.MODES[M]["code"]
            self.assertEqual(data, [f"uret:h1k:{code}:{g}:{k}" for k in want + ["r"]] + [f"uret:h1m:{code}"], g)

    def test_visible_cameras_fit_with_every_vehicle(self):
        for g in MENU:
            for k in h1.menu_cameras(M, g):
                for v in h1.vehicles(M, g):
                    p = h1.prompt(M, g, "F_HIT", v, k)
                    self.assertLessEqual(len(p.split()), 230, (g, k, v))
                    self.assertLessEqual(len(p), 1400, (g, k, v))

    def test_hidden_high_cameras_really_do_not_fit(self):
        for g, menu in MENU.items():
            for k in {"K1", "K2", "K4", "K5"} - set(menu):
                ps = [h1.prompt(M, g, "F_HIT", v, k) for v in h1.vehicles(M, g)]
                self.assertEqual(any(len(p.split()) > 230 or len(p) > 1400 for p in ps), (g, k) not in SIGAN_KAPALI, (g, k))

    def test_hidden_pairs_cannot_be_selected(self):
        for g, menu in MENU.items():
            for k in [*ks.EYE_CAMERAS, "K1", "K2", "K3", "K4", "K5"]:
                self.assertEqual(bot.parse_hat1_cam(M, k, g), (True, k) if k in menu else (False, None), (g, k))
                if k not in menu:
                    with self.assertRaises(es.StructureError):
                        h1.build_scene(M, [], random.Random(1), geo=g, camera=k)

    def test_eye_cameras_not_selectable_anywhere(self):
        self.assertEqual(h1.menu_cameras(M), ["K1", "K2", "K4", "K5"])   # 🎲 coğrafya
        labels = [x.split("|")[0] for x in _kb(bot.hat1_camera_keyboard(M, "r"))]
        for t in (*ks.EYE_BUTTONS.values(), f"{ks.GROUP_EYE} ▾"):
            self.assertNotIn(t, labels)
        for k in ks.EYE_CAMERAS:
            self.assertEqual(bot.parse_hat1_cam(M, k), (False, None))
        self.assertNotIn("iki gruptan", bot.hat1_camera_text(M, None))
        self.assertIn("G2", h1.cameras(M))   # kod silinmedi
        self.assertIn(ks.EYE_CAMERAS["G2"], h1.prompt(M, "S3", "F_HIT", "silver minibus", "G2"))

    def test_random_only_picks_menu_pairs(self):
        seen = set()
        for seed in range(60):   # art arda üretim: son 2 + re-roll elemesi de menü dışına çıkmaz
            ax = h1.build_scene(M, None, random.Random(seed))["structure"]["hat1"]
            self.assertIn(ax["camera"], MENU[ax["geo"]])
            seen.add(ax["camera"])
        self.assertEqual(seen, {"K1", "K2", "K4", "K5"})
        for g in MENU:
            _clear(M)
            for seed in range(12):
                ax = h1.build_scene(M, None, random.Random(seed), geo=g)["structure"]["hat1"]
                self.assertIn(ax["camera"], MENU[g])
        for k in h1.menu_cameras(M):   # 🎲 coğrafya + menüden kamera
            _clear(M)
            for seed in range(12):
                ax = h1.build_scene(M, None, random.Random(seed), camera=k)["structure"]["hat1"]
                self.assertEqual(ax["camera"], k)
                self.assertIn(k, MENU[ax["geo"]])

    def test_shared_combos_never_push_outside_menu(self):
        """Paylaşılmış birleşimler elenince coğrafya değişse bile çift menüde kalır (Karşı köşe yalnız Hamburg)."""
        for g0 in MENU:
            hist = [{"cografya": g0, "beat": "F_HIT", "arac": v, "kamera": "K1", "shared": True, "kalici": False}
                    for v in h1.vehicles(M, g0)]
            for k in [None, *h1.menu_cameras(M)]:
                for seed in range(8):
                    ax = h1.pick(M, hist, random.Random(seed), None, k)
                    self.assertIn(ax["camera"], MENU[ax["geo"]], (g0, k))
                    self.assertTrue(h1.fits(M, ax["geo"], ax["beat"], ax["vehicle"], ax["camera"]))

    def test_old_message_button_is_rejected(self):
        """Eski Telegram mesajındaki düğme (Chicago + Karşı köşe / Dükkân vitrini) üretim başlatmaz."""
        code = h1.MODES[M]["code"]
        for k in ("K2", "K5", "G2"):
            for action in ("h1k", "h1ok"):
                q = MagicMock()
                q.edit_message_text = AsyncMock()
                with patch.object(bot, "produce", new=AsyncMock()) as prod:
                    asyncio.run(bot._on_hat1(q, MagicMock(), action, [code, "S3", k], bot.default_cfg()))
                prod.assert_not_called()
                self.assertIn("Geçersiz seçim", q.edit_message_text.call_args.args[0])


class TestAyni(unittest.TestCase):
    maxDiff = None

    @kul_washington()
    def test_prompts_menus_and_runs_unchanged(self):
        """Ani selin bütün prompt metinleri + diğer bütün modların prompt, menü ve tohumlu üretimleri önce/sonra aynı."""
        with open(FIXTURE, encoding="utf-8") as f:
            want = json.load(f)
        now = json.loads(json.dumps(snapshot()))
        self.assertIn("hat1_full:sel", want["prompts"])
        want["prompts"].pop("yeni:nehir_kopru"), now["prompts"].pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
        want["menus"].pop("mod:yeni:nehir_kopru"), now["menus"].pop("mod:yeni:nehir_kopru")   # 23 Ara (5. tur): köprüde göz hizası çıktı
        for d in (want, now):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
            for part, key in (("prompts", "hat1:meteor"), ("prompts", "hat1_full:meteor"), ("menus", "kamera:meteor"),
                              ("runs", "meteor")):
                d[part].pop(key)
        for d in (want, now):   # 25 Ara: heyelana Amalfi (L10) eklendi (Bahadır onayı), kilidi test_heyelan_amalfi_25ara.py
            for part, key in (("prompts", "hat1:heyelan"), ("prompts", "hat1_full:heyelan"), ("runs", "heyelan")):
                d[part].pop(key)
        for d in (want, now):   # 27 Ara: hortum h2 bilerek değişti (Bahadır), menüleri aynı; kilidi test_hortum_kosu_27ara.py
            for part, key in (("prompts", "hat1:hortum"), ("prompts", "hat1_full:hortum"), ("runs", "hortum")):
                d[part].pop(key)
        now["menus"]["geo:heyelan"].remove("🇮🇹 Amalfi (Positano)|uret:h1g:h1l:L10")   # 25 Ara: yalnız yeni düğme; menünün kalanı kilitli
        now["menus"]["kamera:heyelan"].pop("L10")
        for key in ("geo:dalga", "kamera:dalga"):   # 1 Oca: yalnız dev dalganın düğme kodu değişti (h1d → h1w); menünün kalanı kilitli
            want["menus"][key] = json.loads(json.dumps(want["menus"][key]).replace(":h1d", ":h1w"))
        for part in want:
            self.assertEqual(now[part], want[part], part)

    def test_filter_only_in_sel(self):
        self.assertEqual([m for m in h1.MODES if h1.MODES[m].get("menu_kamera_suzgeci")], [M])
        for mod in h1.MODES:
            if mod != M:
                self.assertEqual(h1.menu_cameras(mod), h1.cameras(mod))

    def test_fire_tornado_locked(self):
        self.assertEqual(hashlib.sha256(h1.HIT_ATES.encode("utf-8")).hexdigest(),
                         "813017e2a81db9969e4fe16e4eeb8875c26282ce81da92b1ad9eb29731eb10f2")
        for g in h1.geos("ates"):
            self.assertEqual(h1.prompt("ates", g, "HIT", None, "K1"),
                             h1.HIT_ATES.replace("Greece", h1.MODES["ates"]["geos"][g]["city"])
                             # 1 Oca 2027: yalnız açılış değişti (Bahadır onayı)
                             .replace("trees, tears out of", "trees, already tears out of")
                             .replace("Neighbors flee down the street below as cars speed away past them.",
                                      "Neighbors already sprint down the street below as cars speed past."))


if __name__ == "__main__":
    unittest.main()
