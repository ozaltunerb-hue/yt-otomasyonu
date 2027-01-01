"""🔒 KALICI KİLİT TESTİ: ⭐ Hit kopyası (ateş hortumu) ve ⭐ Hit kopyası (ani sel) altın promptları (Bahadır, 23 Ara 2026).

Bu iki modun Kie promptunda tek bir harf değişirse test KIRMIZI yanar. Bahadır AÇIKÇA söylemeden bu test ya da
tests/fixtures/altin_promptlar.json GÜNCELLENMEZ, ATLANMAZ, PASİF YAPILMAZ. Test kırmızıysa düzeltilecek olan koddur.

"ornekler": her aktif coğrafya için bir tam prompt (hit kamerası; ani selde coğrafyanın sabit bir aracı).
"hepsi_sha": iki modda seçilebilen BÜTÜN birleşimlerin özeti (diğer kamera ve araçlar da kilitli).

31 Ara 2026: Bahadır'ın açık onayıyla YALNIZ ani selin açılışı değişti. test_only_sel_opening_changed_31ara, açılış geri
konunca 23 Ara altın dosyasının bayt bayt aynı çıktığını (ateş hortumu ve promptun kalanı değişmedi) kanıtlar.
1 Oca 2027: Bahadır'ın açık onayıyla YALNIZ ateş hortumunun açılışı değişti (ilk saniye). test_only_ates_opening_changed_1oca,
eski açılış geri konunca 31 Ara altın dosyasının bayt bayt aynı çıktığını kanıtlar."""
import hashlib
import json
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402,F401  (event_structure döngüsünü doğru sırayla yükler)
import core.hat1 as h1   # noqa: E402

ALTIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "altin_promptlar.json")
ALTIN_SHA = "c00d2eeb9ac3f6d3ec99c36fabe3c4dffa3bdc17b7488fa9357c8ab9206f0bbd"   # altın dosyanın kendisi de kilitli
ALTIN_SHA_31ARA = "dde00922cc1d521fd26805cd3d7b3553503828a18aaa8351031f12dc1efeabd9"   # 1 Oca 2027 öncesi altın dosya
ALTIN_SHA_23ARA = "b66caec2e3e09c5641404b29ac016ca55ba8732a94da1dd2f8bc8f260810fb98"   # 31 Ara öncesi altın dosya
ACILIS_23ARA = ("A waist-high wall of brown muddy floodwater bursts into the street right below the camera, while a second "
                "wall of water surges in from the far end of the street at the same time. Five people immediately flee "
                "from the overpowering surge.")
ACILIS_31ARA = ("In the very first frame waist-high brown floodwater is already pouring between parked cars right below "
                "the camera, while a second wall of water surges in from the far end of the street. Five people are "
                "already sprinting for doorways.")
ATES_1OCA = (("trees, tears out of", "trees, already tears out of"),
             ("Neighbors flee down the street below as cars speed away past them.",
              "Neighbors already sprint down the street below as cars speed past."))
BEAT = {"ates": "HIT", "sel": "F_HIT"}
# Kilitteki coğrafyalar ve ani selin sabit araçları
KILIT = {"ates": {"A21": None, "A22": None, "A23": None, "A24": None, "A25": None},
         "sel": {"S3": "silver minibus", "S4": "yellow taxi van", "S9": "silver minibus", "S11": "silver minibus",
                 "S12": "silver minibus", "S13": "red pickup truck", "S14": "white parcel van",
                 "S15": "white parcel van", "S16": "white delivery van"}}


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def altin(metin=lambda p: p) -> dict:
    return {"ornekler": {mod: {g: {"ad": h1.MODES[mod]["geos"][g]["name"], "kamera": "K1", "arac": v,
                                   "prompt": metin(h1.prompt(mod, g, BEAT[mod], v, "K1"))} for g, v in geos.items()}
                         for mod, geos in KILIT.items()},
            "hepsi_sha": {mod: _sha("\n".join(f"{k!r}|{metin(p)}" for k, p in h1.combos(mod))) for mod in KILIT}}


def _ates_eski(p: str) -> str:
    """1 Oca 2027 öncesi ateş hortumu açılışı geri konur; diğer promptlar aynen."""
    if all(p.count(yeni) == 1 for _, yeni in ATES_1OCA):
        for eski, yeni in ATES_1OCA:
            p = p.replace(yeni, eski)
    return p


def _oku() -> dict:
    with open(ALTIN, encoding="utf-8") as f:
        return json.load(f)


class TestAltinPrompt(unittest.TestCase):
    maxDiff = None

    def test_golden_file_untouched(self):
        self.assertEqual(_sha(json.dumps(_oku(), ensure_ascii=False, sort_keys=True)), ALTIN_SHA)

    def test_only_sel_opening_changed_31ara(self):
        for _, p in h1.combos("sel"):
            self.assertEqual(p.count(ACILIS_31ARA), 1)
        for _, p in h1.combos("ates"):
            self.assertNotIn(ACILIS_31ARA, p)
        eski = altin(lambda p: _ates_eski(p).replace(ACILIS_31ARA, ACILIS_23ARA))   # 1 Oca: ateş açılışı da geri
        self.assertEqual(_sha(json.dumps(eski, ensure_ascii=False, sort_keys=True)), ALTIN_SHA_23ARA)

    def test_only_ates_opening_changed_1oca(self):
        for _, p in h1.combos("ates"):
            for eski, yeni in ATES_1OCA:
                self.assertEqual((p.count(eski), p.count(yeni)), (0, 1))
        for _, p in h1.combos("sel"):
            self.assertEqual(_ates_eski(p), p)
        self.assertEqual(_sha(json.dumps(altin(_ates_eski), ensure_ascii=False, sort_keys=True)), ALTIN_SHA_31ARA)

    def test_every_active_geo_is_locked(self):
        for mod, geos in KILIT.items():
            self.assertEqual(h1.fitting_geos(mod), list(geos), mod)

    def test_prompts_byte_identical(self):
        want = _oku()
        for mod, geos in KILIT.items():
            for g, v in geos.items():
                w = want["ornekler"][mod][g]
                self.assertEqual(v, w["arac"])
                self.assertEqual(h1.prompt(mod, g, BEAT[mod], v, "K1"), w["prompt"], (mod, g))
        self.assertEqual(altin(), want)

    def test_scene_sent_to_kie_is_golden(self):
        """Üretim yolunun (build_scene) verdiği metin de altın prompt."""
        want = _oku()["ornekler"]
        for mod, geos in KILIT.items():
            for g, v in geos.items():
                for seed in range(40):
                    sc = h1.build_scene(mod, [], random.Random(seed), geo=g, camera="K1")
                    if sc["structure"]["hat1"]["vehicle"] == v:
                        break
                self.assertEqual(sc["prompt"], want[mod][g]["prompt"], (mod, g))
        for mod in KILIT:
            h1._MEMORY[mod].clear()
            h1._LAST_ONAY_BEAT.pop(mod, None)


if __name__ == "__main__":
    unittest.main()
