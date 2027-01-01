"""23 Ara 2026 (6. tur) 🌉 Nehir taşkını ve köprü v4 (Bahadır): nehir baştan güverte seviyesinde, köprüde yaya yok.
GPT / Kie / Notion çağrısı yok.

v3'ten (90cc338) tek fark 0-4 sn ilk cümlesi. Sığmayan coğrafya + kamera çiftleri menüde ve 🎲'de yok. Coğrafya, simge,
kamera, ışık, stil eki ve diğer bütün modlar bayt bayt aynı."""
import hashlib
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
from test_kul_seattle_1oca import kul_washington   # noqa: E402  (1 Oca 2027: kül'de yalnız Washington -> Seattle değişti)
import test_sel_menu_23ara as tsm   # noqa: E402

M = "nehir_kopru"
KEY = f"yeni:{M}"
FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "pre_kopru_v4_23ara.json")
# Talimat metni (koddan bağımsız): yalnız 0-4 sn ilk cümlesi yeni, ikinci cümle, orta ve final v3 ile birebir
# 31 Ara (Bahadır): açılış hızlandı, dalga ilk karede zaten köprünün üstünden aşıyor; orta, final ve stil eki v4 ile aynı
ILK = ("In the very first frame a towering surge is already crashing over the bridge, big in frame, where only cars and a bus "
       "are crossing, no pedestrians.")
ILK_V4 = ("The swollen brown river already reaches the bridge deck, and a towering surge rolls in from the left and crashes "
          "over the bridge, where only cars and a bus are crossing, no pedestrians.")
ILK_V3 = ("A towering wall of brown floodwater, higher than the bridge deck, sweeps along the river's whole width from the "
          "left toward the bridge, while cars and a bus still cross it.")
IKINCI = ("Brown water already pours over the riverside wall onto the street right below the camera, and a dozen people "
          "already sprint along that street toward the camera, away from the river.")
IKINCI_V4 = ("Brown water already pours over the riverside wall onto the street right below the camera, and a dozen people "
             "sprint along that street toward the camera.")
# 31 Ara öncesi 36 birleşimin ve 40 tohumlu üretimin özeti (seçimler dahil)
PRE_31ARA_SHA = "c37febf2677ed9beca6c807fb4e42eb90f2040f50429647e752e66ce95bcb7f9"
PRE_31ARA_RUNS_SHA = "5e12384908a00c15a4d92e58ac7206abecab858baf465a806264441959c7ec8a"
ORTA = "The wall of water slams into the bridge and pours over the deck, pushing the cars sideways against the railings."
FINAL = "The middle span of the bridge sags, twists and breaks away, and the cars on it fall into the brown river."
CAMS = ["K1", "K5"]            # nehir kenarı üst kat, köprü yanı çatı
GEOS = ["G7", "G11", "G12"]    # Pisa, Paris, Köln


ACILIS = f"{ILK} {IKINCI}"
HIKAYE = f"0-4s: {ACILIS} 4-9s: {ORTA} 9-15s: {FINAL}"


def _kb(markup):
    return [f"{b.text}|{b.callback_data}" for row in markup.inline_keyboard for b in row]


def _clear(mod):
    yk._MEMORY[mod].clear()
    yk._LAST_ONAY.pop(mod, None)
    ks._LAST_ONAY_CAM.pop(f"yeni:{mod}", None)


def snapshot() -> dict:
    """Değişiklikten önce (90cc338) fixture'a yazıldı: köprü dışındaki her şey + köprünün sabit kalan parçaları."""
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

    def test_only_first_sentence_changed(self):
        """Yeni prompt, ilk cümle geri konunca v3 promptunun bayt bayt aynısı."""
        v3 = yk.MODES[M]["hikaye_birebir_eski_23ara_v3"]
        self.assertEqual(v3, f"0-4s: {ILK_V3} {IKINCI_V4} 4-9s: {ORTA} 9-15s: {FINAL}")
        for (k, _, _, li, g), p in yk.combos(M):
            self.assertEqual(p.count(ACILIS), 1)
            self.assertEqual(p.replace(ACILIS, f"{ILK_V3} {IKINCI_V4}"), f"{v3} {yk.tail(M, k, li, g)}")

    def test_fast_opening_31ara(self):
        """İlk karede dalga zaten köprünün üstünde ve büyük, insanlar zaten koşuyor; gelen dalga yok. K5 köprünün hemen
        yanında olduğu için "directly across from the camera" yazılmaz (Bahadır)."""
        import core.prompt_generator as pg
        for _, p in yk.combos(M, fit_only=True):
            op = ak.opening_of(p)
            for x in ("In the very first frame", "already crashing over the bridge", "big in frame", "already sprint",
                      "no pedestrians", "away from the river"):
                self.assertIn(x, op)
            for x in ("rolls in", "directly across"):
                self.assertNotIn(x, p)
            self.assertEqual(pg.event_fidelity_issues(yk.MODES[M]["event"], p), [])

    def test_only_opening_changed_31ara(self):
        """Eski açılış geri konunca 36 birleşim ve 40 tohumlu üretim (seçimler dahil) bayt bayt 31 Ara öncesi."""
        def sha(rows):
            return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()
        eski = f"{ILK_V4} {IKINCI_V4}"
        self.assertEqual(yk.MODES[M]["opening_eski_31ara"], eski)
        self.assertEqual(sha([f"{k!r}|{p.replace(ACILIS, eski)}" for k, p in yk.combos(M)]), PRE_31ARA_SHA)
        runs = [yk.build_scene(M, None, random.Random(s))["prompt"].replace(ACILIS, eski) for s in range(40)]
        self.assertEqual(sha(runs), PRE_31ARA_RUNS_SHA)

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
        self.assertEqual([k for k, m in yk.MODES.items() if m.get("izinli_ifadeler")], [M])
        self.assertEqual([k for k, m in yk.MODES.items() if m.get("menu_sigan")], [M])
        self.assertIn("rolls", yk.term_hits("The car rolls down the street.", M))   # yalnız suyun birebir ifadesi muaf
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
                      "güverteyi aşıp araçları itiyor mu, finalde orta açıklık kopup araçlar suya düşüyor mu, nehir ilk karede "
                      "güverte seviyesinde mi, dalga güvertenin üstünden aşıyor mu, köprüde yaya yok mu", text)
        self.assertIn("yaya yok", yk.MODES[M]["confirm_desc"])

    def test_other_modes_keep_opening_warning(self):
        """4.2 satırı ("crashes into") yalnız köprüde kapalı, diğer modlarda aynen."""
        p = "0-4s: A wave crashes into the pier. 4-9s: x"
        self.assertIsNone(ak.onay_warning_line(p, {"yeni_kategori": {"mod": M}}))
        for other in ({}, {"yeni_kategori": {"mod": "falez"}}, {"hat2": {"mod": "dolu_supercell"}}):
            self.assertIn("crashes into", ak.onay_warning_line(p, other))


class TestSecim(_Temiz):
    def test_menu(self):
        """Yalnız sığan çiftler: Pisa, Paris, Köln × nehir kenarı üst kat, köprü yanı çatı. Eski düğmeler de geçmez."""
        kb = _kb(bot.yeni_geo_keyboard(M))
        self.assertEqual([x.rsplit(":", 1)[1] for x in kb[:-1]], [*GEOS, "r"])
        for g in yk.MODES[M]["geos"]:
            self.assertEqual(bot.parse_yeni_geo(M, g), (True, g) if g in GEOS else (False, None))
            self.assertEqual(yk.menu_cameras(M, g), CAMS if g in GEOS else [])
        for g in [None, *GEOS]:
            self.assertEqual(km.cameras(KEY, g), CAMS)
            kb = _kb(bot.mod_camera_keyboard(KEY, "x", "y", geo=g))
            self.assertEqual([x.split("|")[0] for x in kb],
                             ["Nehir kenarı üst kat", "Köprü yanı çatı", bot.RANDOM_LABEL, "🔙 Geri"])
            for k in ("K4", *ks.EYE_CAMERAS):
                self.assertEqual(km.parse(KEY, k, geo=g), (False, None))
                with self.assertRaises(Exception):
                    yk.build_scene(M, [], random.Random(1), geo=g, camera=k)
        for g in set(yk.MODES[M]["geos"]) - set(GEOS):
            with self.assertRaisesRegex(Exception, "sığmıyor"):
                yk.build_scene(M, [], random.Random(1), geo=g)
        self.assertNotIn("K4", bot.yeni_confirm_text(M, geo="G12"))
        self.assertIn("K4", yk.MODES[M]["cameras"])   # kod silinmedi
        self.assertNotIn("iki grup", bot.mod_camera_text(KEY, None))
        self.assertIn("iki gruptan", bot.mod_camera_text("yer_yarilmasi", None))   # diğer modlarda aynen

    def test_other_modes_not_filtered(self):
        for mod in yk.active_modes():
            if mod != M:
                self.assertEqual(yk.menu_geos(mod), list(yk.MODES[mod]["geos"]))
                for g in [None, *yk.MODES[mod]["geos"]]:
                    self.assertEqual(yk.menu_cameras(mod, g), list(yk.MODES[mod]["cameras"]))

    def test_unfit_combos(self):
        hepsi = dict(yk.combos(M))
        sigan = {k for k, _ in yk.combos(M, fit_only=True)}
        self.assertEqual(sigan, {(k, "M7", "F3", "L2", g) for k in CAMS for g in GEOS})
        for key, p in hepsi.items():
            if key in sigan:
                self.assertLessEqual((len(p.split()), len(p)), (229, 1359), key)
            else:   # 31 Ara: açılış kısaldı; ABD şehirleri ve karşı kıyı sığsa da seçilmez (menu_sabit, Bahadır)
                self.assertFalse(yk.fits(M, *key), key)
        self.assertEqual([k for k, m in yk.MODES.items() if m.get("menu_sabit")], [M])
        self.assertEqual(len(yk.prompt(M, "K5", "M7", "F3", "L2", "G12").split()), 229)   # Köln + köprü yanı çatı

    def test_every_menu_pair_fits(self):
        for g in [None, *GEOS]:
            for k in [None, *CAMS]:
                _clear(M)
                for seed in range(12):
                    sc = yk.build_scene(M, None, random.Random(seed), geo=g, camera=k)
                    self.assertLessEqual(len(sc["prompt"].split()), 230)
                    self.assertLessEqual(len(sc["prompt"]), 1400)
                    tb = sc["structure"]["yeni_kategori"]
                    self.assertIn(tb["geo"], [g] if g else GEOS)
                    self.assertIn(tb["camera"], [k] if k else CAMS)

    def test_random_rotates(self):
        """🎲: iki kamera sırayla (art arda aynı kamera yok), coğrafya son 2'de tekrar etmez."""
        tbs = [yk.build_scene(M, None, random.Random(s))["structure"]["yeni_kategori"] for s in range(60)]
        cams, geos = [x["camera"] for x in tbs], [x["geo"] for x in tbs]
        self.assertEqual((set(cams), set(geos)), (set(CAMS), set(GEOS)))
        for i in range(2, len(tbs)):
            self.assertNotEqual(cams[i], cams[i - 1])
            self.assertNotIn(geos[i], geos[i - 2:i])

    def test_old_and_shared_history(self):
        """Eski kayıtlar (mavna, dükkân vitrini, karşı kıyı, ABD şehirleri) ve paylaşımlar seçimi bozmaz."""
        eski = [{"iskelet": f"{k}|{a}", "cografya": g, "isik": "L1", "shared": True}
                for k, a in (("G2", "M6|F1"), ("K1", "M6|F1"), ("K4", "M7|F3")) for g in ("G12", "G9", "G13")]
        for seed in range(20):
            self.assertEqual(yk.pick(M, eski, random.Random(seed), "G12")["camera"], "K5")
            ax = yk.pick(M, eski, random.Random(seed), "G12", None, "K1")   # menüden seçilen kamera korunur
            self.assertEqual((ax["camera"], ax["geo"]), ("K1", "G12"))
        hist = list(eski)
        for k in CAMS:   # altı birleşim teker teker paylaşılır; hepsi bitince de seçim sığan bir çift olur
            for g in GEOS:
                for seed in range(20):
                    ax = yk.pick(M, hist, random.Random(seed))
                    self.assertIn((ax["camera"], ax["geo"], ax["light"]), {(a, b, "L2") for a in CAMS for b in GEOS})
                hist.append({"iskelet": f"{k}|M7|F3", "cografya": g, "isik": "L2", "shared": True})
        ax = yk.pick(M, hist, random.Random(1))
        self.assertTrue(yk.fits(M, ax["camera"], ax["mid"], ax["final"], ax["light"], ax["geo"]))


class TestAyni(unittest.TestCase):
    maxDiff = None

    @kul_washington()
    def test_everything_else_unchanged(self):
        """Köprünün coğrafya/simge/yüksek kamera/ışık/stil eki + diğer bütün modların prompt, menü ve üretimleri aynı."""
        with open(FIXTURE, encoding="utf-8") as f:
            want = json.load(f)
        now = json.loads(json.dumps(snapshot()))
        self.assertIn("hat1:ates", want["prompts"])
        self.assertIn("hat1_full:sel", want["prompts"])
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


if __name__ == "__main__":
    unittest.main()
