"""23 Ara 2026 (4. tur) 🌉 Nehir taşkını ve köprü: dev su duvarı → köprü çöküşü (Bahadır). GPT / Kie / Notion çağrısı yok.

0-15 sn metni talimattan birebir, tek akış. Coğrafya, simge, kamera, ışık ve diğer bütün modlar bayt bayt aynı."""
import collections
import json
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bot   # noqa: E402,F401  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
import test_sel_menu_23ara as tsm   # noqa: E402

M = "nehir_kopru"
KEY = f"yeni:{M}"
FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "pre_kopru_su_duvari_23ara.json")
# Talimattan birebir; koddan bağımsız
ACILIS = ("A towering wall of brown floodwater, higher than the bridge deck, rolls down the river from the left edge of "
          "the frame and crashes into the bridge, while brown water is already pouring over the riverside wall onto the "
          "street right below the camera. Six people sprint along that street toward the camera.")
ORTA = ("Water surges over the bridge deck and the whole span shudders and cracks as a loose river barge slams into a "
        "pier.")
FINAL = ("The middle span of the bridge sags, twists and breaks away into the river, and the brown current pours over the "
         "broken bridge.")
HIKAYE = f"0-4s: {ACILIS} 4-9s: {ORTA} 9-15s: {FINAL}"


def _clear(mod):
    yk._MEMORY[mod].clear()
    yk._LAST_ONAY.pop(mod, None)
    ks._LAST_ONAY_CAM.pop(f"yeni:{mod}", None)


def snapshot() -> dict:
    """Değişiklikten önce fixture'a yazıldı. Köprü dışındaki her şey + köprünün coğrafya/simge/kamera/ışık parçaları."""
    out = tsm.snapshot()
    out["prompts"].pop(KEY)
    out["prompts"]["hat1:sel"] = tsm._sha([f"{k!r}|{p}" for k, p in next(
        v for v in ds.all_views() if v["key"] == "hat1:sel")["prompts"]()])
    _clear("falez")
    out["runs"]["yeni:falez"] = tsm._sha([yk.build_scene("falez", None, random.Random(s))["prompt"] for s in range(40)])
    _clear("falez")
    m = yk.MODES[M]
    out["kopru"] = {"geos": {g: [v["text"], yk.landmark_line(M, g)] for g, v in m["geos"].items()},
                    "geos_pasif": sorted(m["geos_pasif"]), "cameras": m["cameras"], "lights": m["lights"],
                    "ortak_ek": m["ortak_ek"], "F1": m["finals"]["F1"]}
    return out


class _Temiz(unittest.TestCase):
    def setUp(self):
        _clear(M)
        self.addCleanup(_clear, M)


class TestMetin(_Temiz):
    def test_story_verbatim_in_every_combo(self):
        n = 0
        for (k, a, b, li, g), p in yk.combos(M):   # sığmayanlar dahil, göz hizası dahil
            self.assertTrue(p.startswith(HIKAYE + " "), (k, li, g))
            self.assertEqual(yk.story(M, a, b, g, k), HIKAYE)
            self.assertNotIn("giant splashes", p.lower())
            self.assertIn("The water spills sideways, never shooting up in a tall column. No explosions, no fireballs. ", p)
            n += 1
        self.assertEqual(n, 4 * 2 * 6)

    def test_single_flow_and_old_beats_pasif(self):
        m = yk.MODES[M]
        self.assertEqual((m["mids"], m["finals"]), ({"M6": ORTA}, {"F1": FINAL}))
        self.assertEqual(sorted(m["mids_pasif"]), ["M1", "M2", "M3", "M4", "M5"])
        self.assertIn("F2", m["finals_pasif"])
        for a in m["mids_pasif"]:
            with self.assertRaises(Exception):
                yk.story(M, a, "F1")

    def test_onay_lines_have_no_raw_template(self):
        for mod in (M, "falez"):
            _clear(mod)
            lines = yk.build_scene(mod, None, random.Random(4))["structure"]["yeni_kategori"]["lines"]
            self.assertNotIn("{", lines)
            self.assertIn(("tek akış" if mod == M else "iskelet son 5") + " · K dönüşümlü · coğrafya son 2", lines)
            _clear(mod)

    def test_gate_blocks_any_change(self):
        sc = yk.build_scene(M, [], random.Random(1), geo="G12", camera="K1")
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(yk.issues(sc["structure"], info), [])
        bad = {**info, "story": sc["story"].replace("Six", "Eight")}
        self.assertIn("0-15 sn metni talimat metniyle bayt bayt aynı değil", yk.issues(sc["structure"], bad))
        m = yk.MODES[M]
        eski, m["opening"] = m["opening"], m["opening"].replace("Six", "Eight")
        try:
            with self.assertRaisesRegex(Exception, "bayt bayt aynı değil"):   # şablonun kendisi bozulsa da
                yk.build_scene(M, [], random.Random(1))
        finally:
            m["opening"] = eski

    def test_exemptions_only_here(self):
        self.assertEqual(list(ds.HIZ_ARAC_MUAF), [KEY])
        self.assertEqual([k for k, m in yk.MODES.items() if m.get("izinli_ifadeler") or m.get("tek_akis")], [M])
        self.assertIn("rolls", yk.term_hits("A bus rolls over.", M))   # araç fiili yasağı köprüde de duruyor
        self.assertIn("crashes into", yk.term_hits("A car crashes into the wall.", M))

    def test_onay(self):
        sc = yk.build_scene(M, [], random.Random(2), geo="G12")
        st = sc["structure"]
        self.assertIsNone(ak.onay_warning_line(sc["prompt"], st))
        p = "0-4s: A wave crashes into the pier. 4-9s: x"   # satır yalnız köprüde kapalı
        self.assertIsNone(ak.onay_warning_line(p, st))
        for other in ({}, {"yeni_kategori": {"mod": "falez"}}, {"hat2": {"mod": "dolu_supercell"}}):
            self.assertIn("crashes into", ak.onay_warning_line(p, other))
        self.assertIn("0. saniyede kameranın altındaki caddeye su taşıyor mu, soldan güverteden yüksek su duvarı gelip "
                      "köprüye çarpıyor mu, altı kişi kameraya doğru koşuyor mu, 4-9 sn su güverteyi aşıyor ve mavna "
                      "çarpıyor mu, finalde orta açıklık çöküyor mu", st["yeni_kategori"]["lines"])


class TestSecim(_Temiz):
    def test_unfit_combos(self):
        """Sığmayan: yağmur ışığı (L1) + yüksek kameralar, bütün coğrafyalarda. Menüdeki her çift en az bir ışıkla sığar."""
        hepsi = {k for k, _ in yk.combos(M)}
        sigan = {k for k, _ in yk.combos(M, fit_only=True)}
        self.assertEqual(hepsi - sigan, {(k, "M6", "F1", "L1", g) for k in ("K1", "K4", "K5") for g in yk.MODES[M]["geos"]})
        for g in yk.MODES[M]["geos"]:
            for k in km.cameras(KEY):
                self.assertTrue(any((k, "M6", "F1", li, g) in sigan for li in yk.MODES[M]["lights"]), (g, k))

    def _ok(self, p):
        self.assertLessEqual(len(p.split()), 230)
        self.assertLessEqual(len(p), 1400)

    def test_every_menu_pair_fits(self):
        for g in [None, *yk.MODES[M]["geos"]]:
            for k in [None, *km.cameras(KEY)]:
                _clear(M)
                for seed in range(6):
                    sc = yk.build_scene(M, None, random.Random(seed), geo=g, camera=k)
                    self._ok(sc["prompt"])
                    tb = sc["structure"]["yeni_kategori"]
                    self.assertIn(tb["geo"], [g] if g else yk.MODES[M]["geos"])
                    self.assertIn(tb["camera"], [k] if k else km.cameras(KEY))

    def test_random_rotates_cameras(self):
        """🎲: ışığın sığması kamerayı tek seçeneğe düşürmez; dört kamera da dengeli gelir, son 2'de tekrar yok."""
        cams = [yk.build_scene(M, None, random.Random(s))["structure"]["yeni_kategori"]["camera"] for s in range(80)]
        say = collections.Counter(cams)
        self.assertEqual(set(say), {"K1", "K4", "K5", "G2"})
        self.assertLessEqual(max(say.values()), 40)
        for i in range(2, len(cams)):
            self.assertNotIn(cams[i], cams[i - 2:i])

    def test_shared_pairs(self):
        """Paylaşılmış kamera + coğrafya: 🎲'de gelmez, menüden seçilen kamera başka kameraya dönmez, metin hep sığar."""
        hist = [{"iskelet": f"{k}|M6|F1", "cografya": "G12", "isik": "L2", "shared": True} for k in ("K1", "K4", "K5")]
        for seed in range(20):
            self.assertEqual(yk.pick(M, hist, random.Random(seed), "G12")["camera"], "G2")
            ax = yk.pick(M, hist, random.Random(seed), "G12", None, "K1")
            self.assertEqual((ax["camera"], ax["geo"]), ("K1", "G12"))
            ax = yk.pick(M, hist, random.Random(seed), None, None, "K1")
            self.assertEqual(ax["camera"], "K1")
            self.assertNotEqual(ax["geo"], "G12")
            for h in (hist, hist + [{"iskelet": "G2|M6|F1", "cografya": "G12", "isik": "L1", "shared": True}]):
                ax = yk.pick(M, h, random.Random(seed))
                self.assertTrue(yk.fits(M, ax["camera"], ax["mid"], ax["final"], ax["light"], ax["geo"]))


class TestAyni(unittest.TestCase):
    maxDiff = None

    def test_everything_else_unchanged(self):
        """Köprünün coğrafya/simge/kamera/ışık metinleri + diğer bütün modların prompt, menü ve tohumlu üretimleri aynı."""
        with open(FIXTURE, encoding="utf-8") as f:
            want = json.load(f)
        now = json.loads(json.dumps(snapshot()))
        self.assertIn("hat1:ates", want["prompts"])
        self.assertIn("hat1_full:sel", want["prompts"])
        for part in want:
            self.assertEqual(now[part], want[part], part)


if __name__ == "__main__":
    unittest.main()
