"""22 Ara 2026 (4. tur) 🔥 Ateş hortumu: HIT_ATES birebir geri yükleme + simge yapı kaldırma (Bahadır).
GPT / Kie / Notion çağrısı yok.

⭐ Hit kopyası (ateş hortumu) HAT 1 promptu = HIT_ATES birebir, tek değişiklik "Greece" → şehir adı. Simge yapı
ateş hortumunun hiçbir modunda yok. Yandan geçiş (HAT 2) pasif. Diğer bütün modlar bayt bayt aynı.

1 Oca 2027 (Bahadır onayı): yalnız açılış (iki cümle) ilk saniyeye göre değişti; eskisi geri konunca metin yine HIT_ATES."""
import hashlib
import json
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
from test_kul_seattle_1oca import kul_washington   # noqa: E402  (1 Oca 2027: kül'de yalnız Washington -> Seattle değişti)

M = "ates"
Y = "ates_yandan"
FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "pre_ates_birebir_22ara.json")
# HIT_ATES'in sha256'sı (Notion 424d048d, 26 Kas 10:15 UTC; tests/test_hat1.py HIT_SHA["ates"])
HIT_ATES_SHA = hashlib.sha256(h1.HIT_ATES.encode("utf-8")).hexdigest()
SEHIR = {"A21": "Los Angeles", "A22": "Athens", "A23": "Lisbon", "A24": "Vancouver", "A25": "an Australian bush town"}
# 1 Oca 2027: Bahadır'ın onayladığı açılış, birebir; koddan bağımsız
ACILIS_1OCA = ("A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, already "
               "tears out of a burning forest into a residential area of {sehir}, its wide base engulfing the houses. "
               "Neighbors already sprint down the street below as cars speed past.")
ACILIS_HIT = ("A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out "
              "of a burning forest into a residential area of Greece, its wide base engulfing the houses. Neighbors flee "
              "down the street below as cars speed away past them.")
# Talimat madde 2: bu modda girmeyen cümleler
YASAK = {
    "S1-S3 sahne": ("down the boulevard", "the square", "the intersection", "{place}"),
    "kamera K2/K4/K5": ("opposite corner", "third-floor balcony", "corner building", "Filmed from"),
    "stil eki": ("Real time, never slow motion", "The funnel's top merges", "never a mushroom-shaped cap",
                 "No mushroom clouds."),
    "13.4": (ak.AKSIYON_134, ak.AKSIYON_134_UZUN),
    "fdc3149": ("advancing steadily", "keeps advancing", "ends much closer than it started",
                "the camera never moves closer", "The funnel advances", "The funnel crosses"),
    "simge": ("close and large right behind", "stays clearly recognizable and untouched", "untouched",
              "recognizable"),
    "durum açılışı": ("In the very first frame", "is already one block from the camera",
                      "Eight people and several cars"),
}


def _all():
    """Bütün aktif coğrafyalar × bütün kameralar × bütün beat'ler (süzgeç yok)."""
    for g in h1.geos(M):
        for b in h1.MODES[M]["beats"]:
            for k in h1.cameras(M):
                yield (g, b, k), h1.prompt(M, g, b, None, k)


def _sha_rows(rows):
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()


class TestBirebir(unittest.TestCase):
    def test_greece_back_is_byte_identical_to_hit(self):
        """Her coğrafyanın promptunda açılış yerine hit'in açılışı konunca HIT_ATES'in kendisi (1 Oca: açılış yeni)."""
        n = 0
        for g in h1.geos(M):
            city = h1.MODES[M]["geos"][g]["city"]
            self.assertEqual(city, SEHIR[g])
            for (gg, b, k), p in _all():
                if gg != g:
                    continue
                n += 1
                yeni = ACILIS_1OCA.format(sehir=SEHIR[g])
                self.assertEqual(ak.opening_of(p), yeni)
                geri = p.replace(yeni, ACILIS_HIT)
                self.assertEqual(geri, h1.HIT_ATES, (g, b, k))
                self.assertEqual(hashlib.sha256(geri.encode("utf-8")).hexdigest(), HIT_ATES_SHA)
                self.assertEqual(p, h1.ates_birebir_prompt(city))
        self.assertEqual(n, 5)
        self.assertEqual(h1.template(M), h1.HIT_ATES.replace(ACILIS_HIT, ACILIS_1OCA.format(sehir="{city}")))
        self.assertEqual(len(h1.MODES[M]["replacements"]), 3)   # şehir adı + 1 Oca açılışının iki parçası

    def test_opening_1oca_first_second(self):
        """Açılış hit'inkinden uzun değil; ateş duvarı yapan mesafe/ilerleme ifadeleri yok; Onay notu güncel."""
        for g, city in SEHIR.items():
            yeni, eski = ACILIS_1OCA.format(sehir=city), ACILIS_HIT.replace("Greece", city)
            self.assertLessEqual(len(yeni.split()), len(eski.split()))
            p = h1.prompt(M, g, "HIT", None, "K1")
            for s in ("one block", "toward the camera", "advancing", "much closer"):
                self.assertNotIn(s, p)
        self.assertIn("HIT_ATES, yalnız açılış güncellendi (1 Oca ilk saniye)", h1.confirm_desc(M))
        self.assertNotIn("HIT_ATES metni birebir", h1.confirm_desc(M))

    def test_build_scene_prompt_is_hit_for_every_geo(self):
        for g in h1.geos(M):
            h1._MEMORY[M].clear()
            sc = h1.build_scene(M, [], random.Random(7), geo=g, camera="K1")
            self.assertEqual(sc["prompt"], h1.ates_birebir_prompt(SEHIR[g]))
            self.assertEqual(sc["structure"]["hat1"]["prompt"], sc["prompt"])
        h1._MEMORY[M].clear()
        h1._LAST_ONAY_BEAT.clear()

    def test_random_and_reroll_keep_the_same_text(self):
        h1._MEMORY[M].clear()
        a = h1.build_scene(M, [], random.Random(1), geo="A21")["prompt"]
        b = h1.build_scene(M, [], random.Random(2), geo="A21")["prompt"]   # re-roll: aynı coğrafya
        self.assertEqual(a, b)
        for seed in range(20):   # 🎲 coğrafya: hep hit metni, yalnız şehir adı
            p = h1.build_scene(M, [], random.Random(seed))["prompt"]
            self.assertIn(p, {h1.ates_birebir_prompt(c) for c in SEHIR.values()})
        h1._MEMORY[M].clear()
        h1._LAST_ONAY_BEAT.clear()

    def test_word_and_char_limits(self):
        """Talimat 7: bütün coğrafyalar sığar (kısaltma yok)."""
        self.assertEqual(sorted(h1.fitting_geos(M)), sorted(SEHIR))
        self.assertEqual(h1.unfit_geos(M), [])
        for (g, _, _), p in _all():
            self.assertLessEqual(len(p.split()), h1.MAX_WORDS, g)
            self.assertLessEqual(len(p), h1.MAX_CHARS, g)
        self.assertEqual(len(h1.prompt(M, "A21", "HIT", None, "K1").split()), 181)

    def test_gates_pass_and_byte_check_catches_changes(self):
        h1._MEMORY[M].clear()
        sc = h1.build_scene(M, [], random.Random(3), geo="A22", camera="K1")
        st = sc["structure"]
        ok = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(h1.issues(st, ok), [])
        self.assertEqual(h1.birebir_issues(M, "A22", sc["prompt"]), [])
        bad = sc["prompt"].replace("Neighbors already sprint", "Six neighbors already sprint")
        self.assertNotEqual(bad, sc["prompt"])
        eski = h1.HIT_ATES.replace("Greece", SEHIR["A22"])   # 1 Oca öncesi açılış artık gönderilmez
        self.assertTrue(h1.birebir_issues(M, "A22", eski))
        self.assertTrue(h1.birebir_issues(M, "A22", bad))
        self.assertTrue(h1.issues(st, {**ok, "prompt": bad}))
        h1._MEMORY[M].clear()
        h1._LAST_ONAY_BEAT.clear()


class TestGirmeyenler(unittest.TestCase):
    def test_pool_camera_style_134_fdc3149_landmark_absent(self):
        for (g, b, k), p in _all():
            for grup, parcalar in YASAK.items():
                for s in parcalar:
                    self.assertNotIn(s, p, (grup, s, g))
            for s in h1.ATES_BIREBIR_YASAK:
                self.assertNotIn(s, p)
        a = h1.MODES[M]
        self.assertEqual(list(a["beats"]), ["HIT"])
        self.assertEqual(h1.active_beats(M), ["HIT"])
        self.assertNotIn("scenes", a)
        self.assertEqual(h1.vehicles(M), ())
        self.assertEqual(h1.cameras(M), ["K1"])
        self.assertEqual(ks.eye_cams(f"hat1:{M}"), [])
        self.assertEqual(a["mod_ek"], "")
        self.assertEqual(h1.mod_ek(M, "A21"), "")
        self.assertNotIn(f"hat1:{M}", ak.AKSIYON_MODLAR)
        self.assertIn(f"hat1:{M}", ak.AKSIYON_MUAF)
        # Eski hâller silinmedi (kayıt)
        for key in ("replacements", "beats", "scenes", "cameras", "check"):
            self.assertIn(f"{key}_eski_22ara3", a)
        self.assertTrue(any(k.startswith("M5") for k in a["beats_eski_22ara3"]))

    def test_camera_menu_single_hit_option(self):
        kb = bot.hat1_camera_keyboard(M, "A21")
        texts = [b.text for row in kb.inline_keyboard for b in row]
        self.assertEqual(texts, ["📍 Hit kamerası (HIT_ATES metnindeki)", "🔙 Geri"])
        self.assertEqual(bot.parse_hat1_cam(M, "K1"), (True, "K1"))
        for c in ("K2", "K3", "K4", "K5", "G1", "G2"):
            self.assertEqual(bot.parse_hat1_cam(M, c), (False, None))
        self.assertIn("Hit birebir: re-roll metni değiştirmez", bot.hat1_camera_text(M, "K1"))
        self.assertEqual(h1.camera_text(M, "K1", "A21"), "on a rooftop terrace above a wooded residential area")
        self.assertIn(h1.camera_text(M, "K1", "A21"), h1.HIT_ATES)

    def test_onay_lines(self):
        h1._MEMORY[M].clear()
        lines = h1.build_scene(M, [], random.Random(5), geo="A21", camera="K1")["structure"]["hat1"]["lines"]
        self.assertIn("Hit birebir: re-roll metni değiştirmez", lines)
        self.assertIn(h1.ATES_BIREBIR_CHECK, lines)
        for s in ("ormandan mahalleye", "kameraya doğru ilerliyor", "dönen alev", "ateş duvarına", "tam hızda",
                  "kameranın yakınında kimse yok", "yüksek ve sabit", "zoom yok"):
            self.assertIn(s, h1.ATES_BIREBIR_CHECK)
        self.assertIn("simge yapı: kapalı", lines)
        self.assertNotIn("Beat yuvası", lines)
        self.assertNotIn("Sahne:", lines)
        h1._MEMORY[M].clear()
        h1._LAST_ONAY_BEAT.clear()


class TestSimgeYok(unittest.TestCase):
    def test_no_landmark_sentence_in_any_fire_tornado_mode(self):
        """Ateş hortumunun hiçbir modunda (Hit kopyası + pasif yandan geçiş) simge cümlesi yok."""
        fire = [k for k, v in h1.MODES.items() if v["event"] == h1.es.FIRE_TORNADO]
        self.assertEqual(sorted(fire), [M, Y])
        for mod in fire:
            self.assertTrue(h1.MODES[mod].get("simge_kapali"))
            for g in h1.geos(mod, include_pasif=True):
                self.assertEqual(h1.landmark_line(mod, g), "")
            for g in h1.geos(mod):   # üretilebilen coğrafyalar (pasif eski coğrafyalar kayıt, seçilemez)
                old = h1.MODES[mod]["geos"][g].get("landmark_line") or ""
                lm = h1.MODES[mod]["geos"][g].get("landmark")
                for (gg, *_), p in h1.combos(mod, active_only=False):
                    if gg != g:
                        continue
                    if lm:
                        self.assertNotIn(lm, p)
                    self.assertNotIn("recognizable and untouched", p)
                    self.assertNotIn("close and large right behind", p)
                    if old:
                        self.assertNotIn(old, p)
        self.assertEqual(ks.views()[0]["key"], "hat1:ates")
        self.assertTrue(all(v["simge_kapali"] for v in h1.ks_view(M)["geos"].values()))

    def test_geo_menu_still_works(self):
        kb = bot.hat1_geo_keyboard(M)
        texts = [b.text for row in kb.inline_keyboard for b in row]
        for g in SEHIR:
            self.assertIn(h1.MODES[M]["geos"][g]["button"], texts)
        self.assertEqual(bot.parse_hat1_geo(M, "A23"), (True, "A23"))

    def test_yandan_only_landmark_sentence_changed(self):
        """Yandan geçiş kodu duruyor: simge bayrağı geri alınınca bütün birleşimleri değişiklik öncesiyle aynı."""
        with open(FIXTURE, encoding="utf-8") as f:
            want = json.load(f)["ates_yandan_full"]
        flag = h1.MODES[Y].pop("simge_kapali")
        try:
            rows = [f"{key!r}|{p}" for key, p in h1.combos(Y, active_only=False)]
        finally:
            h1.MODES[Y]["simge_kapali"] = flag
        self.assertEqual((len(rows), _sha_rows(rows)), (want["n"], want["sha"]))


class TestYandanPasif(unittest.TestCase):
    def test_not_in_menus_nor_random(self):
        self.assertIn(Y, h1.MODES)   # kod silinmedi
        self.assertIn(Y, h1.MODES_PASIF)
        self.assertNotIn(Y, h1.active_modes())
        self.assertEqual(h1.hat2_menu_modes(), [])
        self.assertIsNone(h1.by_code("h1x"))
        texts = [b.text for row in bot.hat2_mode_keyboard().inline_keyboard for b in row]
        self.assertFalse([t for t in texts if "Yandan" in t])
        cbs = [b.callback_data for row in bot.hat2_mode_keyboard().inline_keyboard for b in row]
        self.assertNotIn(f"{bot.CALLBACK_PREFIX}h1m:h1x", cbs)
        for di, domain in enumerate(bot.DOMAIN_KEYS):
            self.assertNotIn(Y, bot.hat1_modes_for(domain))
            ev = [b.callback_data for row in bot.event_keyboard(di).inline_keyboard for b in row]
            self.assertNotIn(f"{bot.CALLBACK_PREFIX}h1m:h1x", ev)
        self.assertNotIn(f"hat1:{Y}", [v["key"] for v in ks.views()])
        with self.assertRaises(Exception):
            h1.build_scene(Y, [], random.Random(1))


class TestDigerleriDegismedi(unittest.TestCase):
    @kul_washington()
    def test_all_other_modes_byte_identical(self):
        """Ateş hortumu dışındaki bütün görünümler (dolu_sahne.all_views) ve bütün hat1 modlarının (pasif dahil)
        bütün birleşimleri, değişiklik öncesi (78a2c7c) özetleriyle bayt bayt aynı."""
        with open(FIXTURE, encoding="utf-8") as f:
            want = json.load(f)["views"]
        for key in ("hat1:sel", "hat1_full:sel"):   # 23 Ara: ani sel bilerek değişti (test_sel_birebir_23ara kilitli)
            want.pop(key)
        want.pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
        for key in ("hat1:meteor", "hat1_full:meteor"):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
            want.pop(key)
        for key in ("hat1:heyelan", "hat1_full:heyelan"):   # 25 Ara: heyelana Amalfi (L10) eklendi (Bahadır onayı), kilidi test_heyelan_amalfi_25ara.py
            want.pop(key)
        for key in ("hat1:hortum", "hat1_full:hortum"):   # 27 Ara: hortum h2 bilerek değişti (Bahadır), kilidi test_hortum_kosu_27ara.py
            want.pop(key)
        now = {}
        for v in ds.all_views():
            ps = v["prompts"]()
            now[v["key"]] = {"n": len(ps), "sha": _sha_rows([f"{k!r}|{p}" for k, p in ps])}
        for mod in h1.MODES:
            rows = [f"{key!r}|{p}" for key, p in h1.combos(mod, active_only=False)]
            now["hat1_full:" + mod] = {"n": len(rows), "sha": _sha_rows(rows)}
        self.assertEqual(len(want), 20)   # 24 Ara: meteor çıktı (26); 25 Ara: heyelan çıktı (24); 27 Ara: hortum çıktı (22)
        for key, val in want.items():
            self.assertEqual(now.get(key), val, key)
        fire = {"hat1:ates", "hat1_full:ates", "hat1_full:ates_yandan", "hat1:sel", "hat1_full:sel",
                "yeni:nehir_kopru", "hat1:meteor", "hat1_full:meteor", "hat1:heyelan", "hat1_full:heyelan",
                "hat1:hortum", "hat1_full:hortum"}
        self.assertEqual(set(now) - set(want), fire)


if __name__ == "__main__":
    unittest.main()
