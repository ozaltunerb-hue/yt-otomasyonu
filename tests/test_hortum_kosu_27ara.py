"""27 Ara 2026 🌪️ Hortum karaya vurur · ⭐ Hit kopyası (hortum) h2 (Bahadır). GPT / Kie / Notion çağrısı yok.

Açılışta koşu yönü (kameraya doğru, duran yok) + ikinci final F_KILPAYI. Orta havuzu, kameralar, coğrafyalar, simgeler ve
stil eki aynı. Beklenen metinler elle yazılı (koddan bağımsız). 27 Ara (2): h3, C_TEKNE pasif, yerine nesne havuzu
(kilidi test_hortum_nesne_27ara2.py); buradaki açılış, final ve dönüşüm kilidi aynen geçerli. 31 Ara (Bahadır): yalnız
açılış değişti, ilk karede hortum karada ve insanlar zaten koşuyor."""
import hashlib
import json
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.hat1 as h1   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.prompt_generator as pg   # noqa: E402

M = "hortum"
ESKI_ILK = "The tornado makes landfall and crosses the seafront road in a wall of spray and debris."
ILK = ("The tornado is already crossing from the quay onto the road across from the camera, tearing up spray and "
       "debris.")   # 31 Ara
ESKI_KACIS = "Six people run away from the tornado."
YENI_KACIS = "Six people already sprint toward the camera, nobody standing still."   # 31 Ara
F_HIT = "It tears the roof from a nearby waterfront building, scattering debris across the quay."
F_KILPAYI = ("It tears the roof from a nearby waterfront building; a running man falls, the roof crashes down right "
             "beside him, and he scrambles up and runs.")
ORTA = {"C2": "The tornado slams into the first harbor-front house and its whole front wall bursts apart.",
        "N_YELKEN": "The tornado tears a moored sailboat off the quay and lifts it into the air.",
        "N_BALIKCI": "The tornado tears a moored fishing boat off the quay and lifts it into the air.",
        "N_ARABA": "The tornado tears a parked car off the quay road and lifts it into the air.",
        "N_KAMYONET": "The tornado tears a parked delivery van off the quay road and lifts it into the air."}
BEATS = {**{o: (o, F_HIT) for o in ORTA}, **{f"{o}+F_KILPAYI": (o, F_KILPAYI) for o in ORTA}}
GEOS, CAMS = ["T2", "T3", "T10", "T12"], ["K1", "K2", "K4", "K5"]
SEATTLE_K2_C2_KILPAYI = (
    "0-4s: " + ILK + " " + YENI_KACIS + " 4-9s: " + ORTA["C2"] + " 9-15s: " + F_KILPAYI + " Handheld footage filmed "
    "through an open upper-floor window of the building on the opposite corner, at the same height, looking diagonally "
    "along the coastal street, high vantage; slight hand shake, the camera stays fixed, tilting only slightly, never "
    "descending, the camera never pans, turns or follows, the open window frame at one side; one continuous shot, no "
    "zoom, no cuts, no person or face close to the camera. Setting: a Seattle waterfront of brick buildings and piers, "
    "wide quay road, the Space Needle right behind, with cars parked along the quay. All people are ordinary civilians "
    "in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow "
    "motion, people run at full speed. ")
# Değişiklikten ÖNCEKİ (5a0d5c2) aktif 32 birleşim: anahtar|metin
ONCE_SHA = "82167a8d6f2c99aa4f7bb26b816a842ee9638469ea2f9214ed3c0f5ced770b07"


def _final(beat):
    return "F_KILPAYI" if beat.endswith("F_KILPAYI") else "HIT"


def _rec(beat, status="✅ Tamamlandı", surum="h1", geo="T10", cam="K2"):
    axes = {"mod": "hat1_hortum", "surum": surum, "cografya": geo, "beat": beat, "arac": None, "kamera": cam}
    return {"status": status, "eksenler": json.dumps({"event": h1.MODES[M]["event"], "axes": axes})}


def _clear():
    h1._MEMORY[M].clear()
    h1._LAST_ONAY_BEAT.pop(M, None)
    ks._LAST_ONAY_CAM.pop(f"hat1:{M}", None)


def _onay(records, seed=0, **kw):
    return h1.build_scene(M, records, random.Random(seed), **kw)["structure"]["hat1"]


class _Temiz(unittest.TestCase):
    def setUp(self):
        _clear()
        self.addCleanup(_clear)


class TestMetin(_Temiz):
    def test_every_prompt_text_and_limits(self):
        """Seçilebilen birleşimlerin hepsi: yeni açılış, doğru orta + final, sınır içinde."""
        combos = dict(h1.combos(M))
        self.assertEqual({k[1] for k in combos}, set(BEATS))
        self.assertLessEqual({(g, b, None, k) for g in GEOS for b in ("C2", "C2+F_KILPAYI") for k in CAMS}, set(combos))
        for (g, b, _, k), p in combos.items():
            orta, final = BEATS[b]
            self.assertTrue(p.startswith(f"0-4s: {ILK} {YENI_KACIS} 4-9s: {ORTA[orta]} 9-15s: {final} Handheld "),
                            (g, b, k))
            self.assertLessEqual(len(p.split()), 230, (g, b, k))
            self.assertLessEqual(len(p), 1400, (g, b, k))

    def test_opening_already_happening(self):
        """31 Ara: açılış zaten süren durum; olay kapısı (Tornado making landfall) hikâyeyi geçirir."""
        self.assertFalse(pg.event_fidelity_issues(h1.MODES[M]["event"], f"{ILK} {YENI_KACIS}"))
        self.assertTrue(pg.event_fidelity_issues(h1.MODES[M]["event"], "A tornado spins over the quay."))
        for key, p in h1.combos(M, active_only=False):
            self.assertIn("already crossing from the quay", p, key)
            self.assertIn("already sprint toward the camera", p, key)
            self.assertNotIn("makes landfall", p, key)

    def test_opening_in_passive_combos_too(self):
        for key, p in h1.combos(M, active_only=False):
            self.assertEqual(p.count(YENI_KACIS), 1, key)
            self.assertNotIn(ESKI_KACIS, p, key)

    def test_only_two_changes(self):
        """Hit finalli birleşimlerde açılış cümlesi geri alınınca metin değişiklik öncesiyle bayt bayt aynı."""
        yeni, eski = f"{ILK} {YENI_KACIS}", f"{ESKI_ILK} {ESKI_KACIS}"
        rows = [f"{k!r}|{p.replace(yeni, eski)}" for k, p in h1.combos(M, active_only=False)
                if k[1] in ("C2", "C_TEKNE") and k[0] in GEOS and k[3] in CAMS]   # C_TEKNE 27 Ara (2)'den beri pasif
        self.assertEqual(len(rows), 32)
        self.assertEqual(hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest(), ONCE_SHA)
        for (g, b, v, k), p in h1.combos(M):
            if _final(b) == "F_KILPAYI":
                self.assertEqual(p.replace(F_KILPAYI, F_HIT), h1.prompt(M, g, BEATS[b][0], v, k))

    def test_seattle_k2_exact(self):
        p = h1.prompt(M, "T10", "C2+F_KILPAYI", None, "K2")
        self.assertTrue(p.startswith(SEATTLE_K2_C2_KILPAYI))
        self.assertEqual((len(p.split()), len(p)), (226, 1367))


class TestFinalDonusumu(_Temiz):
    def test_first_onay_is_kilpayi(self):
        """Eski kayıt (h1, hit finali), boş geçmiş ve okunamayan geçmiş: ilk Onay F_KILPAYI."""
        for recs in ([_rec("C2")], [_rec("C_TEKNE"), _rec("C2", "❌ İptal")], [], None):
            for s in range(20):
                _clear()
                tb = _onay(recs, s)
                self.assertEqual(_final(tb["beat"]), "F_KILPAYI", (recs, s))
                self.assertIn(F_KILPAYI, tb["prompt"])
                self.assertEqual(tb["surum"], "h3")

    def test_finals_alternate_and_all_pairs_come(self):
        for recs in ([_rec("C2")], None):   # Notion geçmişi büyümüyor (hepsi iptal) / süreç hafızası
            for kw in ({}, {"geo": "T10", "camera": "K2"}):
                _clear()
                beats = [_onay(recs, s, **kw)["beat"] for s in range(60)]
                for a, b in zip(beats, beats[1:]):
                    self.assertNotEqual(_final(a), _final(b), beats)
                # Seattle K2 + F_KILPAYI'ya yalnız C2 ve N_ARABA sığar; orta düzeyinde dört çift de gelir
                self.assertLessEqual(set(beats), set(BEATS))
                self.assertGreaterEqual({h1.orta_final_of(M, b) for b in beats},
                                        {("C2", "F_KILPAYI"), ("C_NESNE", "HIT"), ("C_NESNE", "F_KILPAYI")}, beats)
                if recs is None:
                    self.assertIn("C2", beats)

    def test_alternates_after_restart(self):
        """Yeniden başlatmada süreç hafızası boş: Notion'daki son kayda (iptal dahil) bakılır."""
        for status in ("✅ Tamamlandı", h1.CANCELLED):
            for son, want in (("C2+F_KILPAYI", "HIT"), ("C2", "F_KILPAYI")):
                for s in range(10):
                    _clear()
                    recs = [_rec("C_TEKNE+F_KILPAYI", surum="h2"), _rec("C_TEKNE", surum="h2"), _rec(son, status, "h2")]
                    self.assertEqual(_final(_onay(recs, s)["beat"]), want, (status, son))

    def test_reroll_keeps_menu_geo_and_camera(self):
        for g in GEOS:
            for k in CAMS:
                _clear()
                a, b = _onay([], 1, geo=g, camera=k), _onay([], 2, geo=g, camera=k)
                for tb in (a, b):
                    self.assertEqual((tb["geo"], tb["camera"], tb["geo_menu"], tb["camera_menu"]), (g, k, True, True))
                self.assertNotEqual(_final(a["beat"]), _final(b["beat"]))

    def test_shared_combo_does_not_break_alternation(self):
        """Seçilen şehirde bir finalin iki çifti de paylaşılmışsa yine aynı final üst üste gelmez."""
        recs = [{**_rec(b, surum="h2"), "shared": True} for b in ("C_TEKNE+F_KILPAYI", "C2+F_KILPAYI", "C2")]
        self.assertEqual(_final(_onay(recs, 3, geo="T10", camera="K2")["beat"]), "F_KILPAYI")

    def test_old_records_still_count(self):
        self.assertEqual([h["beat"] for h in h1.history([_rec("C2"), _rec("C2+F_KILPAYI", surum="h2")], M)],
                         ["C2", "C2+F_KILPAYI"])


class TestSurum(_Temiz):
    def test_version_only_here(self):
        self.assertEqual({m for m in h1.MODES if h1.surum_of(m) != "h1"}, {M})
        self.assertEqual({m for m in h1.MODES if h1.MODES[m].get("final_donusum")}, {M})
        self.assertIn("(sürüm h3)", bot.hat1_confirm_text(M))
        self.assertIn("(sürüm h1)", bot.hat1_confirm_text("orman"))
        self.assertIn("Sürüm: h3", _onay([])["lines"])


if __name__ == "__main__":
    unittest.main()
