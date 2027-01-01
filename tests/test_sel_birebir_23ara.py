"""23 Ara 2026 🌊 Ani sel: 0-15 sn hit metnine birebir geri dönüş (Bahadır). GPT / Kie / Notion çağrısı yok.

⭐ Hit kopyası (ani sel) HAT 1 açılış + orta + final = HIT_SEL'in 0-15 sn'si, tek fark araç ifadesi. Coğrafya, simge,
kamera, stil eki ve diğer bütün modlar (ateş hortumu dahil) bayt bayt aynı.

23 Ara (2. tur): yalnız ilk cümle değişti (su kameranın altından ve aynı anda caddenin ucundan); referans = REFERANS.
31 Ara (Bahadır onayı): yalnız açılış (iki cümle) değişti, ilk karede su kameranın altında ve insanlar zaten koşuyor."""
import hashlib
import json
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402,F401  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.hat1 as h1   # noqa: E402
from test_kul_seattle_1oca import kul_washington   # noqa: E402  (1 Oca 2027: kül'de yalnız Washington -> Seattle değişti)

M = "sel"
FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "pre_sel_birebir_23ara.json")
# Notion 428d048d-625e-81f7-9582-e02e9f728173 (30 Kas 09:54 UTC), "Konu" alanı = prompt'un 0-15 sn'si; koddan bağımsız
HIT_0_15 = ("0-4s: A waist-high wall of brown muddy floodwater surges into the street. Five people immediately flee from "
            "the overpowering surge. 4-9s: Water rises past the car windows. The green delivery van is lifted, spins "
            "around and slams into the parked cars along the street. 9-15s: A second surge, first-floor high, slams in. "
            "The surge lifts the parked cars and carries them down the street, crashing into each other.")

ILK_HIT = ("A waist-high wall of brown muddy floodwater surges into the street. Five people immediately flee from the "
           "overpowering surge.")
# 31 Ara: Bahadır'ın onayladığı açılış, birebir; koddan bağımsız
ILK_YENI = ("In the very first frame waist-high brown floodwater is already pouring between parked cars right below the "
            "camera, while a second wall of water surges in from the far end of the street. Five people are already "
            "sprinting for doorways.")
# 23 Ara (2. tur) açılışı: yenisi bundan uzun olamaz
ILK_23ARA = ("A waist-high wall of brown muddy floodwater bursts into the street right below the camera, while a second "
             "wall of water surges in from the far end of the street at the same time. Five people immediately flee from "
             "the overpowering surge.")
REFERANS = HIT_0_15.replace(ILK_HIT, ILK_YENI)
# Yeni cümleyle 230 kelime / 1400 karaktere sığmayan (coğrafya, kamera): bütün araçlarıyla / bazı araçlarıyla
# 31 Ara: S4 K4, S12 K2, S13 K5, S14 K5 (ve S9, S11 K2) artık sığıyor ama Bahadır kararıyla menü 23 Ara'daki gibi kalır
SIGMAYAN = {("S3", "K2"), ("S3", "K5"), ("S4", "K2"), ("S4", "K4"), ("S4", "K5"), ("S12", "K2"), ("S13", "K2"),
            ("S13", "K5"), ("S14", "K2"), ("S14", "K5"), ("S16", "K2")}
SIGMAYAN_ARAC = {(g, "K2", v) for g in ("S9", "S11") for v in ("white box truck", "red pickup truck")}


def _sha_rows(rows):
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()


def _fixture():
    with open(FIXTURE, encoding="utf-8") as f:
        return json.load(f)


class _Temiz(unittest.TestCase):
    def setUp(self):
        self._clear()
        self.addCleanup(self._clear)

    @staticmethod
    def _clear():
        h1._MEMORY[M].clear()
        h1._LAST_ONAY_BEAT.pop(M, None)


class TestHitBirebir(_Temiz):
    def test_story_is_hit_for_every_geo_vehicle_camera(self):
        self.assertTrue(h1.HIT_SEL.startswith(HIT_0_15 + " Handheld footage filmed"))
        self.assertEqual(HIT_0_15.count(ILK_HIT), 1)
        gorulen = set()
        # sığma süzgeci yok: her coğrafya x araç x kamera (sığmayanlar dahil) aynı metni kurar
        for g, v, k in [(g, v, k) for g in h1.geos(M) for v in h1.vehicles(M, g) for k in h1.cameras(M)]:
            b, p = "F_HIT", h1.prompt(M, g, "F_HIT", v, k)
            hikaye = h1.story(M, g, b, v, k)
            self.assertTrue(p.startswith(hikaye + " "))
            self.assertEqual(hikaye.count(f"The {v} is lifted"), 1)
            self.assertEqual(hikaye.replace(f"The {v}", "The green delivery van"), REFERANS, (g, b, v, k))
            self.assertEqual(hikaye.replace(ILK_YENI, ILK_HIT).replace(f"The {v}", "The green delivery van"), HIT_0_15)
            gorulen.add((g, v, k))
        self.assertEqual(len(gorulen), 90)

    def test_opening_already_happening(self):
        """31 Ara: ilk karede su kameranın altında ve insanlar zaten koşuyor; açılış eskisinden uzun değil."""
        for g, v, k in [(g, v, k) for g in h1.geos(M) for v in h1.vehicles(M, g) for k in h1.cameras(M)]:
            p = h1.prompt(M, g, "F_HIT", v, k)
            self.assertTrue(p.startswith("0-4s: In the very first frame"), (g, v, k))
            self.assertTrue(p.startswith(f"0-4s: {ILK_YENI} 4-9s: Water rises past the car windows."), (g, v, k))
            self.assertIn("already pouring", p)
            self.assertIn("already sprinting", p)
            self.assertNotIn("immediately flee", p)
        self.assertIn("waist-high", ILK_YENI)
        self.assertIn("second wall of water", ILK_YENI)
        self.assertLessEqual(len(ILK_YENI.split()), len(ILK_23ARA.split()))
        self.assertLessEqual(len(ILK_YENI), len(ILK_23ARA))

    def test_fitting_combos(self):
        """Sığmayan birleşim kısaltılmaz, seçilmez. 23 Ara (3. tur): göz hizası G2 ve herhangi bir araçla sığmayan kamera da
        seçilmez (menü: test_sel_menu_23ara.py); New York'ta yalnız hit kamerası kalır."""
        hepsi = {(g, v, k) for g in h1.geos(M) for v in h1.vehicles(M, g) for k in h1.cameras(M)}
        sunulan = {(g, v, k): p for (g, _, v, k), p in h1.combos(M)}
        self.assertEqual(hepsi - set(sunulan),
                         {(g, v, k) for g, v, k in hepsi if k == "G2" or (g, k) in SIGMAYAN
                          or any((g, k, v2) in SIGMAYAN_ARAC for v2 in h1.vehicles(M, g))})
        self.assertEqual(len(sunulan), 46)
        self.assertEqual(h1.fitting_geos(M), h1.geos(M))
        for g in h1.geos(M):
            self.assertGreaterEqual(len({k for g2, _, k in sunulan if g2 == g}), 1 if g == "S4" else 2, g)
        for p in sunulan.values():
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)

    def test_build_scene(self):
        for seed in range(30):
            sc = h1.build_scene(M, [], random.Random(seed))
            tb = sc["structure"]["hat1"]
            self.assertEqual(sc["story"].replace(f"The {tb['vehicle']}", "The green delivery van"), REFERANS)
            self.assertEqual(tb["beat"], "F_HIT")

    def test_only_hit_final_active(self):
        self.assertEqual(h1.active_beats(M), ["F_HIT"])
        for b in ("F2", "F3"):
            self.assertIn("PASİF", h1.MODES[M]["beats"][b]["kanit"])

    def test_byte_gate_blocks_changes(self):
        sc = h1.build_scene(M, [], random.Random(3), geo="S13", camera="K1")
        st = sc["structure"]
        ok = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(h1.issues(st, ok), [])
        for old, new in (("Five people", "Six people"), ("already pouring", "pouring"), (ILK_YENI, ILK_23ARA), (ILK_YENI, ILK_HIT), ("surges in from", "surges  in from"), ("waist-high", "knee-high"),
                         ("The red pickup truck", "The green delivery van")):
            bad = sc["prompt"].replace(old, new)
            self.assertNotEqual(bad, sc["prompt"])
            self.assertTrue([x for x in h1.issues(st, {**ok, "prompt": bad}) if "hit birebir değil" in x], old)

    def test_byte_gate_catches_template_drift(self):
        """Şablonun kendisi bozulsa da (metin şablonla tutarlı olsa bile) üretim durur."""
        s = h1.MODES[M]
        eski = s["replacements"]
        s["replacements"] = eski + (("Five people", "Six people", "deneme"),)
        try:
            with self.assertRaisesRegex(Exception, "hit birebir değil"):
                h1.build_scene(M, [], random.Random(1))
        finally:
            s["replacements"] = eski

    def test_onay_lines(self):
        lines = h1.build_scene(M, [], random.Random(5), geo="S13")["structure"]["hat1"]["lines"]
        kontrol = [x for x in lines.split("\n") if x.startswith("⚠️ Hit karşılaştırması")]
        self.assertEqual(len(kontrol), 1)
        self.assertIn("seçilen araç dönüp", kontrol[0])
        self.assertIn("beş kişi kaçıyor mu", kontrol[0])
        self.assertIn("su 0. saniyede kameranın hemen altından giriyor mu, aynı anda caddenin ucundan ikinci su duvarı "
                      "geliyor mu", kontrol[0])
        self.assertNotIn("yeşil van", lines)

    def test_opening_warning_hidden_only_here(self):
        """Madde 4.2 satırı yalnız bu modda gösterilmez; diğer modlarda aynen."""
        p = "0-4s: A wave slams into the street. 4-9s: x"
        self.assertIsNone(ak.onay_warning_line(p, h1.build_scene(M, [], random.Random(2))["structure"]))
        beklenen = ak.opening_warning_line(p)
        self.assertIn("slams into", beklenen)
        for st in [None, {}, {"hat2": {"mod": "dolu"}}] + [{"hat1": {"mod": m}} for m in h1.MODES if m != M]:
            self.assertEqual(ak.onay_warning_line(p, st), beklenen, st)
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py"),
                  encoding="utf-8") as f:
            src = f.read()
        self.assertIn('onay_warning_line(info.get("prompt", ""), structure)', src)
        self.assertNotIn("opening_warning_line", src)


class TestAracDongusu(_Temiz):
    def test_vehicle_not_repeated_in_last_two(self):
        """Üç araçlı coğrafyalarda aynı araç son 2 üretimde gelmez (beat havuzu tek olsa da)."""
        for g in ("S3", "S9", "S11", "S12"):
            self._clear()
            seen = [h1.build_scene(M, None, random.Random(s), geo=g)["structure"]["hat1"]["vehicle"] for s in range(12)]
            for i in range(1, len(seen)):
                self.assertNotIn(seen[i], seen[max(0, i - 2):i], (g, seen))


class TestDigerleriDegismedi(unittest.TestCase):
    @kul_washington()
    def test_other_modes_byte_identical(self):
        want = _fixture()["views"]
        now = {}
        for v in ds.all_views():
            if v["key"] != f"hat1:{M}":
                ps = v["prompts"]()
                now[v["key"]] = {"n": len(ps), "sha": _sha_rows([f"{k!r}|{p}" for k, p in ps])}
        for mod in h1.MODES:
            if mod != M:
                rows = [f"{key!r}|{p}" for key, p in h1.combos(mod, active_only=False)]
                now["hat1_full:" + mod] = {"n": len(rows), "sha": _sha_rows(rows)}
        self.assertEqual(len(want), 30)
        want.pop("yeni:nehir_kopru"), now.pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
        for key in ("hat1:meteor", "hat1_full:meteor"):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
            want.pop(key), now.pop(key)
        for key in ("hat1:heyelan", "hat1_full:heyelan"):   # 25 Ara: heyelana Amalfi (L10) eklendi (Bahadır onayı), kilidi test_heyelan_amalfi_25ara.py
            want.pop(key), now.pop(key)
        for key in ("hat1:hortum", "hat1_full:hortum"):   # 27 Ara: hortum h2 bilerek değişti (Bahadır), kilidi test_hortum_kosu_27ara.py
            want.pop(key), now.pop(key)
        self.assertEqual(now, want)

    def test_fire_tornado_locked(self):
        self.assertEqual(hashlib.sha256(h1.HIT_ATES.encode("utf-8")).hexdigest(), _fixture()["hit_ates_sha"])
        for g in h1.geos("ates"):
            self.assertEqual(h1.prompt("ates", g, "HIT", None, "K1"),
                             h1.HIT_ATES.replace("Greece", h1.MODES["ates"]["geos"][g]["city"])
                             # 1 Oca 2027: yalnız açılış değişti (Bahadır onayı)
                             .replace("trees, tears out of", "trees, already tears out of")
                             .replace("Neighbors flee down the street below as cars speed away past them.",
                                      "Neighbors already sprint down the street below as cars speed past."))

    def test_sel_geo_landmark_camera_style_unchanged(self):
        """Talimat 6: 0-15 sn dışındaki her şey (kamera, stil eki, coğrafya, simge) ve menüler aynı."""
        want = _fixture()
        tails = [f"{g}|{k}|{h1.tail(M, g, 'F_HIT', None, k)}" for g in h1.geos(M, include_pasif=True)
                 for k in h1.cameras(M)]
        self.assertEqual({"n": len(tails), "sha": _sha_rows(tails)}, want["sel_tail"])
        self.assertEqual({"geos": h1.geos(M), "fitting": h1.fitting_geos(M), "cameras": h1.cameras(M)},
                         want["sel_menu"])


if __name__ == "__main__":
    unittest.main()
