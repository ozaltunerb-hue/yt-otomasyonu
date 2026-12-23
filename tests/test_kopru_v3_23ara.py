"""23 Ara 2026 (5. tur) 🌉 Nehir taşkını ve köprü v3 (Bahadır): mavna yok, köprüde trafik, araçlar suya düşüyor.
GPT / Kie / Notion çağrısı yok.

0-15 sn metni talimattan (açılışta Bahadır'ın onayladığı üç kısaltma), tek akış, yalnız yüksek kameralar. Coğrafya, simge,
kamera, ışık, stil eki ve diğer bütün modlar bayt bayt aynı."""
import collections
import json
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
import test_sel_menu_23ara as tsm   # noqa: E402

M = "nehir_kopru"
KEY = f"yeni:{M}"
FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "pre_kopru_v3_23ara.json")
# Talimat metni (koddan bağımsız) + Bahadır'ın onayladığı üç kısaltma (birebir hali 232-240 kelime, sınır 230)
TALIMAT_ACILIS = ("A towering wall of brown floodwater, higher than the bridge deck, sweeps along the whole width of the river "
                  "from the left toward the bridge, while cars and a bus still cross the bridge. Brown water is already "
                  "pouring over the riverside wall onto the street right below the camera, and a dozen people sprint along "
                  "that street toward the camera.")
KISALTMA = (("the whole width of the river", "the river's whole width"), ("still cross the bridge", "still cross it"),
            ("is already pouring", "already pours"))
ORTA = "The wall of water slams into the bridge and pours over the deck, pushing the cars sideways against the railings."
FINAL = "The middle span of the bridge sags, twists and breaks away, and the cars on it fall into the brown river."
CAMS = ["K1", "K4", "K5"]


def _acilis():
    out = TALIMAT_ACILIS
    for old, new in KISALTMA:
        assert out.count(old) == 1, old
        out = out.replace(old, new)
    return out


ACILIS = _acilis()
HIKAYE = f"0-4s: {ACILIS} 4-9s: {ORTA} 9-15s: {FINAL}"


def _clear(mod):
    yk._MEMORY[mod].clear()
    yk._LAST_ONAY.pop(mod, None)
    ks._LAST_ONAY_CAM.pop(f"yeni:{mod}", None)


def snapshot() -> dict:
    """Değişiklikten önce (05b05a5) fixture'a yazıldı: köprü dışındaki her şey + köprünün sabit kalan parçaları."""
    out = tsm.snapshot()
    out["prompts"].pop(KEY)
    out["menus"].pop("mod:" + KEY)
    out["prompts"]["hat1:sel"] = tsm._sha([f"{k!r}|{p}" for k, p in next(
        v for v in ds.all_views() if v["key"] == "hat1:sel")["prompts"]()])
    _clear("falez")
    out["runs"]["yeni:falez"] = tsm._sha([yk.build_scene("falez", None, random.Random(s))["prompt"] for s in range(40)])
    _clear("falez")
    m = yk.MODES[M]
    high = {k: v for k, v in m["cameras"].items() if not ks.is_eye(k)}
    out["kopru"] = {"geos": {g: [v["text"], yk.landmark_line(M, g)] for g, v in m["geos"].items()},
                    "geos_pasif": sorted(m["geos_pasif"]), "lights": m["lights"], "ortak_ek": m["ortak_ek"],
                    "yuksek_kameralar": high, "mod_ek": m["mod_ek"],
                    "stil_eki": {f"{k}|{li}|{g}": yk.tail(M, k, li, g) for k in high for li in m["lights"]
                                 for g in m["geos"]}}
    return out


class _Temiz(unittest.TestCase):
    def setUp(self):
        _clear(M)
        self.addCleanup(_clear, M)


class TestMetin(_Temiz):
    def test_story_verbatim_in_every_combo(self):
        n = 0
        for (k, a, b, li, g), p in yk.combos(M):   # sığmayanlar dahil
            self.assertEqual(p, f"{HIKAYE} {yk.tail(M, k, li, g)}", (k, li, g))
            self.assertEqual(yk.story(M, a, b, g, k), HIKAYE)
            n += 1
        self.assertEqual(n, 3 * 2 * 6)

    def test_no_barge(self):
        for _, p in yk.combos(M):
            self.assertNotIn("barge", p.lower())
        for _, text in yk.sentences(M):
            self.assertNotIn("barge", text.lower())
        self.assertNotIn("mavna", yk.MODES[M]["confirm_desc"] + yk.MODES[M]["check"])

    def test_single_flow_and_old_beats_pasif(self):
        m = yk.MODES[M]
        self.assertEqual((m["mids"], m["finals"]), ({"M7": ORTA}, {"F3": FINAL}))
        self.assertEqual(sorted(m["mids_pasif"]), ["M1", "M2", "M3", "M4", "M5", "M6"])
        self.assertEqual(sorted(m["finals_pasif"]), ["F1", "F2"])
        self.assertIn("barge", m["mids_pasif"]["M6"]["text"])   # silinmedi
        for a, b in (("M6", "F3"), ("M7", "F1")):
            with self.assertRaises(Exception):
                yk.story(M, a, b)

    def test_gate_blocks_any_change(self):
        sc = yk.build_scene(M, [], random.Random(1), geo="G12", camera="K1")
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(yk.issues(sc["structure"], info), [])
        bad = {**info, "story": sc["story"].replace("dozen", "few")}
        self.assertIn("0-15 sn metni talimat metniyle bayt bayt aynı değil", yk.issues(sc["structure"], bad))
        m = yk.MODES[M]
        eski, m["mids"] = m["mids"], {"M7": ORTA.replace("cars", "vans")}
        try:
            with self.assertRaisesRegex(Exception, "bayt bayt aynı değil"):   # şablonun kendisi bozulsa da
                yk.build_scene(M, [], random.Random(1))
        finally:
            m["mids"] = eski

    def test_exemptions_only_here(self):
        self.assertEqual(list(ds.HIZ_MUAF), [KEY])
        self.assertEqual([k for k, m in yk.MODES.items() if m.get("tek_akis")], [M])
        self.assertEqual([k for k, m in yk.MODES.items() if m.get("izinli_ifadeler")], [])
        p = yk.prompt(M, "K1", "M7", "F3", "L2", "G12")
        self.assertEqual(ds.issues(p, KEY), [])
        aracsiz = p.replace("cars", "boats").replace("a bus", "a boat")   # araç şartı köprüde artık normal aranır
        self.assertIn("dolu sahne (b): kara sahnesinde araç ifadesi yok", ds.issues(aracsiz, KEY))
        self.assertEqual(ak.contact_issues(ACILIS), [])
        self.assertTrue(ak.contact_issues(ACILIS.replace("towering", "tall")))   # istisna yalnız birebir cümle

    def test_onay(self):
        st = yk.build_scene(M, [], random.Random(2), geo="G12")["structure"]
        text = st["yeni_kategori"]["lines"]
        self.assertNotIn("{", text)
        self.assertIn("tek akış", text)
        self.assertIn("⚠️ Kontrol: 0. sn'de kameranın altındaki caddeye su taşıyor mu, su duvarı nehrin bütün genişliğinde "
                      "soldan akıyor mu, köprüde araçlar ve otobüs var mı, aşağıda kalabalık kameraya koşuyor mu, 4-9 sn su "
                      "güverteyi aşıp araçları itiyor mu, finalde orta açıklık kopup araçlar suya düşüyor mu", text)

    def test_other_modes_keep_opening_warning(self):
        """4.2 satırı ("crashes into") yalnız köprüde kapalı, diğer modlarda aynen."""
        p = "0-4s: A wave crashes into the pier. 4-9s: x"
        self.assertIsNone(ak.onay_warning_line(p, {"yeni_kategori": {"mod": M}}))
        for other in ({}, {"yeni_kategori": {"mod": "falez"}}, {"hat2": {"mod": "dolu_supercell"}}):
            self.assertIn("crashes into", ak.onay_warning_line(p, other))


class TestSecim(_Temiz):
    def test_eye_cameras_not_selectable(self):
        self.assertEqual(km.cameras(KEY), CAMS)
        self.assertIn("G2", yk.MODES[M]["cameras_pasif"])   # kod silinmedi
        kb = [f"{b.text}|{b.callback_data}" for r in bot.mod_camera_keyboard(KEY, "x", "y").inline_keyboard for b in r]
        self.assertEqual(len(kb), 3 + 2)   # üç kamera, 🎲, 🔙; grup başlığı yok
        self.assertFalse([x for x in kb if "vitrin" in x or "Göz" in x or "▾" in x])
        self.assertNotIn("iki grup", bot.mod_camera_text(KEY, None))
        self.assertIn("iki gruptan", bot.mod_camera_text("yer_yarilmasi", None))   # diğer modlarda aynen
        for k in ks.EYE_CAMERAS:
            self.assertEqual(km.parse(KEY, k), (False, None))   # eski Telegram düğmesi de geçmez
            with self.assertRaises(Exception):
                yk.build_scene(M, [], random.Random(1), camera=k)

    def test_unfit_combos(self):
        """Sığmayan: yağmur ışığı (L1), bütün kamera ve coğrafyalarda. Bulutlu ışıkta 18 birleşimin hepsi sığar."""
        hepsi = {k for k, _ in yk.combos(M)}
        sigan = {k for k, _ in yk.combos(M, fit_only=True)}
        self.assertEqual(sigan, {(k, "M7", "F3", "L2", g) for k in CAMS for g in yk.MODES[M]["geos"]})
        self.assertEqual({x[3] for x in hepsi - sigan}, {"L1"})

    def test_every_menu_pair_fits(self):
        for g in [None, *yk.MODES[M]["geos"]]:
            for k in [None, *CAMS]:
                _clear(M)
                for seed in range(6):
                    sc = yk.build_scene(M, None, random.Random(seed), geo=g, camera=k)
                    self.assertLessEqual(len(sc["prompt"].split()), 230)
                    self.assertLessEqual(len(sc["prompt"]), 1400)
                    tb = sc["structure"]["yeni_kategori"]
                    self.assertIn(tb["geo"], [g] if g else yk.MODES[M]["geos"])
                    self.assertIn(tb["camera"], [k] if k else CAMS)

    def test_random_rotates_cameras(self):
        """🎲: göz hizası hiç gelmez, üç yüksek kamera dengeli, son 2'de tekrar yok."""
        cams = [yk.build_scene(M, None, random.Random(s))["structure"]["yeni_kategori"]["camera"] for s in range(80)]
        self.assertEqual(set(collections.Counter(cams)), set(CAMS))
        for i in range(2, len(cams)):
            self.assertNotIn(cams[i], cams[i - 2:i])

    def test_old_history(self):
        """Eski kayıtlar (M6|F1, dükkân vitrini, yağmur) seçimi bozmaz; paylaşılmış kamera + şehir 🎲'de gelmez."""
        hist = [{"iskelet": f"{k}|M6|F1", "cografya": "G12", "isik": "L1", "shared": True} for k in ("G2", "K1", "K4")]
        for seed in range(20):
            self.assertEqual(yk.pick(M, hist, random.Random(seed), "G12")["camera"], "K5")
            ax = yk.pick(M, hist, random.Random(seed), "G12", None, "K1")   # menüden seçilen kamera korunur
            self.assertEqual((ax["camera"], ax["geo"]), ("K1", "G12"))
            for h in (hist, hist + [{"iskelet": "K5|M7|F3", "cografya": "G12", "isik": "L2", "shared": True}]):
                ax = yk.pick(M, h, random.Random(seed))
                self.assertTrue(yk.fits(M, ax["camera"], ax["mid"], ax["final"], ax["light"], ax["geo"]))


class TestAyni(unittest.TestCase):
    maxDiff = None

    def test_everything_else_unchanged(self):
        """Köprünün coğrafya/simge/yüksek kamera/ışık/stil eki + diğer bütün modların prompt, menü ve üretimleri aynı."""
        with open(FIXTURE, encoding="utf-8") as f:
            want = json.load(f)
        now = json.loads(json.dumps(snapshot()))
        self.assertIn("hat1:ates", want["prompts"])
        self.assertIn("hat1_full:sel", want["prompts"])
        for part in want:
            self.assertEqual(now[part], want[part], part)


if __name__ == "__main__":
    unittest.main()
