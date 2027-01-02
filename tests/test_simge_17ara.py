#!/usr/bin/env python3
"""
17 Ara 2026, Bahadır: simge denetimi + ateş hortumu coğrafyası + dolu/köprü düzeltmeleri + meteor Hat 1.

- Simge kuralı (tüm aktif modlar): insan yapımı, dünyaca tanınan, şehir merkezine yakın simge. Doğal simge (Mount
  Rainier, Pikes Peak, Matterhorn, Diamond Head, Sugarloaf, Volcán de Agua) ve okunur yazılı simge (Hollywood tabelası)
  yok. Rio istisnası: "standing on the mountain peak high above the city, large and clearly recognizable, untouched".
- 🔥 Ateş hortumu Hat 1: Los Angeles / Atina / Lizbon (metinler birebir), huni cümleleri hit ile birebir.
- 🧊 Hat 2 yeşil supercell: açılış birebir (ön cam kırılır + dönen huni), "the funnel", huni stil satırı, Rio cümlesi.
  Eski 🆕 Yeni → 🧊 Dev dolu fırtınası menüde yok.
- 🌉 Köprü: ilk cümle "slams into the bridge piers", altı kişi kameranın hemen altında koşar; orta ve final aynen.
- ☄️ Meteor Hat 1: Notion hit prompt'u birebir + üç değişiklik; ilk cümle "strikes the sea"; coğrafya M1-M4; kamera K1
  + menü.
- Tüm kombinasyonlar 230 kelime / 1400 karakter içinde. Gerçek Kie / GPT / Notion çağrısı yok.
"""
import os
import random
import re
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
for _k, _v in {"KIE_API_KEY": "ci-dummy", "OPENAI_API_KEY": "sk-ci-dummy", "NOTION_SOCIAL_TOKEN": "ci-dummy",
               "NOTION_DB_YOUTUBE_OTOMASYON": "ci-dummy"}.items():
    os.environ.setdefault(_k, _v)

import core.event_structure as es   # noqa: E402,F401  (döngüsel import sırası)
import core.acilis_kapisi as ak   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hat2 as h2   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402

RIO = "mountain peak high above the city"
BANNED = re.compile(r"Mount Rainier|Pikes Peak|Hollywood Sign", re.IGNORECASE)
# Talimat madde 6: ilk cümlede build-up fiili yok
BUILDUP = re.compile(r"(?<![\w-])(?:rises|builds|approaches|forms|begins|starts|gathers|slowly|drops toward)(?![\w-])",
                     re.IGNORECASE)
BOOM = re.compile(r"\bexplod\w*|\bmushroom\b|\bfireballs?\b", re.IGNORECASE)
NEGATIONS = ("No explosions, fire or mushroom clouds", "never a straight plume or explosion",
             "No explosions, no fireballs, no giant splashes", "No explosions, no fireballs, no mushroom clouds",
             "No mushroom clouds.",   # 17 Ara gece: ateş hortumu şehir kenarı stil eki
             "never a mushroom-shaped cap")   # 17 Ara sabah: huni tepesi cümlesi (olumsuzlama)


def all_prompts() -> list[tuple[str, str]]:
    out = [(v["key"], p) for v in ks.views() for _, p in v["prompts"]()]
    out += [("hat2:dolu_supercell", p) for *_, p in h2.combos()]
    return out


ALL = all_prompts()


def first_sentence(text: str) -> str:
    return ak.opening_of(text)



ESKI_ATES_22ARA4 = ("22 Ara (4. tur): ateş hortumu HIT_ATES birebir; eski katman (*_eski_22ara3) üretimde yok, "
                    "yeni kilit tests/test_ates_hit_birebir_22ara4.py")


class TestSimgeKurali(unittest.TestCase):
    def test_no_banned_landmark_in_any_active_prompt(self):
        self.assertGreater(len(ALL), 1000)
        for key, p in ALL:
            if h1.SEATTLE_ACILIS in p:   # 1 Oca 2027 (Bahadır): kül Seattle, patlayan volkan Rainier (simge Space Needle)
                p = p.replace("Mount Rainier", "")
            self.assertIsNone(BANNED.search(p), (key, BANNED.search(p) and BANNED.search(p).group(0)))
            self.assertIsNone(h1.SIMGE_YASAK_RX.search(p), key)

    def test_no_banned_landmark_in_active_geos(self):
        for v in ks.views():
            for gid, g in v["geos"].items():
                self.assertIsNone(h1.SIMGE_YASAK_RX.search(f"{g['landmark']} {g['setting']}"), (v["key"], gid))
        for gid, g in h2.GEOS.items():
            self.assertIsNone(h1.SIMGE_YASAK_RX.search(h2.setting(gid)), gid)

    def test_rio_line(self):
        rio = [(k, p) for k, p in ALL if "Rio" in p or "Copacabana" in p]
        self.assertGreater(len(rio), 50)
        for key, p in rio:
            self.assertIn(RIO, p, key)
            self.assertIn("large and clearly recognizable, untouched", p, key)
            self.assertNotRegex(p, r"Redeemer[^.]{0,30}(?:right behind|close and large)", key)
        self.assertIn(RIO, h2.setting("G4"))

    def test_rio_geos_covered(self):
        keys = {k for k, p in ALL if "Rio" in p}
        for need in ("hat1:sel", "hat1:hortum", "hat1:cadde", "hat1:heyelan", "hat1:dalga",   # 17 Ara sabah: meteor Rio pasif
                     "yeni:falez", "dalga24", "hat2:dolu_supercell"):
            self.assertIn(need, keys)

    def test_volcano_is_event(self):
        """Bahadır kararı: patlayan volkan simge değil olayın kendisi (erupts); Antigua (ikinci doğal simge) pasif."""
        for mod in ("kul", "bomba"):
            for gid in h1.geos(mod):
                if (mod, gid) == ("kul", h1.SEATTLE):   # 1 Oca 2027: simge Space Needle, patlayan Rainier sahnede
                    continue
                self.assertTrue(h1.MODES[mod]["geos"][gid].get("erupts"), (mod, gid))
        self.assertIn("B4", h1.pasif_geos("bomba"))

    def test_pisa_kept_and_offlist_replaced(self):
        self.assertIn("G7", yk.MODES["nehir_kopru"]["geos"])   # Pisa kalır (Bahadır kararı)
        for key, p in ALL:
            for name in ("St. Louis Cathedral", "Obelisco", "Angel of Independence", "Clock Tower gate", "El Morro"):
                self.assertNotIn(name, p, key)

    def test_kasirga_pasif_and_off_menu(self):
        self.assertFalse(hp.KASIRGA_MENU_AKTIF)
        self.assertTrue(set(hp.kasirga_geos()) <= set(hp.KASIRGA_GEOS_KURAL_DISI_17ARA))   # kod duruyor
        self.assertNotIn("kasirga", {v["key"] for v in ks.views()})
        self.assertNotIn("kasirga", km.keys())
        import bot
        labels = [b.text for row in bot.domain_keyboard().inline_keyboard for b in row]
        self.assertNotIn(bot.KASIRGA_CATEGORY_BUTTON, labels)

    def test_no_india(self):
        for v in ks.views():
            for g in v["geos"].values():
                self.assertNotRegex(g["setting"], r"India|Indian|Mumbai|Delhi", v["key"])

    def test_pasif_geos_have_reason(self):
        for mod, pas in h1._GEOS_PASIF_17ARA.items():
            for gid in pas:
                self.assertNotIn(gid, h1.geos(mod))
                self.assertTrue(h1.MODES[mod]["geos"][gid]["pasif"].startswith("17 Ara"), (mod, gid))


class TestAtesHortumu(unittest.TestCase):
    # 22 Ara (madde 1): huni cümlesi Yunanistan promptundan, "ormandan çıkar" ve şekil yasakları çıktı (eski 4'lü liste
    # bu sınıfın 17 Ara hâli); stil satırı "A rotating funnel of flame with orbiting debris." olarak kaldı
    FUNNEL = ("a twisting funnel several times taller than the houses and trees,",
              ", its wide base engulfing the houses.",
              "the tornado filling half the frame, top never cut off",
              "A rotating funnel of flame with orbiting debris")
    # 17 Ara gece: şehir kenarı sürümü A21-A23 aktif; A11-A13 (aşağıdaki TEXTS) pasif, metinleri aynen duruyor
    TEXTS_17ARA_GECE = {
        "A21": "the Griffith Observatory close and large right behind",
        "A22": "the Acropolis close and large right behind",
        "A23": "the 25 de Abril Bridge close and large right behind",
    }
    TEXTS = {
        "A11": ("a hillside neighborhood of Los Angeles among dry brush, the Griffith Observatory with its white domes on "
                "the ridge close and large right behind"),
        "A12": "a pine-covered hillside neighborhood of Athens, the Acropolis with the Parthenon close and large right behind",
        "A13": ("a wooded hillside neighborhood of Lisbon by the Monsanto forest, the red 25 de Abril suspension bridge "
                "close and large right behind"),
    }

    def test_geos(self):
        # 17 Ara gece (önce A11-A13); 17 Ara toplu: + A24 Vancouver, A25 Australian bush town
        self.assertEqual(h1.geos("ates"), ["A21", "A22", "A23", "A24", "A25"])
        self.assertEqual(h1.fitting_geos("ates"), ["A21", "A22", "A23", "A24", "A25"])
        for gid, text in self.TEXTS_17ARA_GECE.items():
            self.assertEqual(h1.MODES["ates"]["geos"][gid]["text"], text)
        for gid, text in self.TEXTS.items():   # eski sürüm pasif, metin aynen
            self.assertEqual(h1.MODES["ates"]["geos"][gid]["text"], text)
            self.assertIn(gid, h1.pasif_geos("ates"))
        for gid in ("A1", "A2", "A8", "A9"):
            self.assertIn(gid, h1.pasif_geos("ates"))

    @unittest.skip(ESKI_ATES_22ARA4)
    def test_funnel_sentences_verbatim(self):
        for frag in self.FUNNEL:
            self.assertIn(frag, h1.HIT_ATES)
        for (g, b, v, k), p in h1.combos("ates"):
            for frag in self.FUNNEL:
                if k.startswith("G") and "top never cut off" in frag:   # 17 Ara gece: göz hizasında ayrı cümle
                    self.assertIn("The tornado's top is never cut off.", p, (g, k))
                    continue
                self.assertIn(frag, p, (g, k))
            text = self.TEXTS_17ARA_GECE.get(g) or h1.MODES["ates"]["geos"][g]["text"]   # 17 Ara toplu: A24/A25
            self.assertIn(f"{text}, its wide base engulfing the houses.", p)   # 17 Ara gece
            self.assertIn("is already one block from the camera and advancing steadily straight", p)   # 22 Ara (2. tur)

    def test_all_geos_rotate_cameras(self):
        for g in h1.geos("ates"):
            cams = {k for (gg, b, v, k), _ in h1.combos("ates") if gg == g}
            self.assertEqual(cams, set(h1.cameras("ates")), g)

    def test_fire_modes_get_athens_lisbon(self):
        """Bahadır kararı: yangın modlarına (orman, mahalle, helikopter) Atina + Lizbon."""
        import core.ates_tahliye as at
        names = {"orman": [h1.MODES["orman"]["geos"][g]["text"] for g in h1.geos("orman")]}
        for kind in at.MODES:
            names[kind] = [v["setting"] for v in at.ks_view(kind)["geos"].values()]
        for key, texts in names.items():
            joined = " ".join(texts)
            for city in ("Los Angeles", "Athens", "Lisbon"):
                self.assertIn(city, joined, key)


class TestHat2Dolu(unittest.TestCase):
    def test_opening_verbatim(self):
        self.assertEqual(h2.OPENING, (
            # 2 Oca 2027 (Bahadır): dolu zaten çarpıyor, huni zaten yerde
            "Giant hailstones are already smashing into a dark red pickup truck and the parked cars right in front of the "
            "camera, big in frame, under a deep green supercell sky, while a huge dark rotating funnel already reaches "
            "from the green cloud to the ground just behind the buildings, tearing roofs apart."))
        for g, k, a, b, p in h2.combos():
            first = first_sentence(p)
            self.assertIn("already smashing into a dark red pickup truck", first)
            self.assertIn("rotating funnel", first)
            self.assertEqual(ak.contact_issues(first), [])
            self.assertIsNone(BUILDUP.search(first), first)

    def test_the_funnel_and_style_line(self):
        for g, k, a, b, p in h2.combos():
            story = h2.story("dolu_supercell", a, b, g)
            self.assertNotIn("tornado", story.lower(), (g, a, b))
            self.assertIn("the funnel", story)
            self.assertIn("The tornado is a clearly visible rotating funnel, never a smoke cloud.", p)
        for v in [*h2.MIDS.values(), *h2.FINALS.values()]:
            self.assertIn("funnel", v)

    def test_limits_and_gate(self):
        rows = list(h2.combos())
        self.assertEqual(len(rows), 60)   # 17 Ara toplu: + G5 Calgary (90); 22 Ara: K3 (araba ön camı) pasif
        for g, k, a, b, p in rows:
            self.assertTrue(h2.fits(p), (g, k, a, b, len(p.split()), len(p)))
        sc = h2.build_scene("dolu_supercell", [], rng=random.Random(5), geo="G4")
        self.assertIn(RIO, sc["prompt"])

    def test_old_hail_off_menu(self):
        self.assertNotIn("dolu", yk.active_modes())
        self.assertIsNone(yk.by_code(yk.MODES["dolu"]["code"]))
        self.assertNotIn("yeni:dolu", km.keys())
        self.assertNotIn("yeni:dolu", {v["key"] for v in ks.views()})
        import bot
        texts = [b.text for row in bot.yeni_mode_keyboard().inline_keyboard for b in row]
        self.assertTrue(any("Nehir" in t for t in texts), texts)
        self.assertFalse(any("Dev dolu" in t for t in texts), texts)


class TestKopru(unittest.TestCase):
    OPEN = ("In the very first frame a giant wall of brown floodwater slams into the bridge piers, shaking the whole span, "
            "and the water bursts over the riverside street toward the camera.")
    PEOPLE = "Six people sprint at full speed right below the camera away from the river."

    def test_opening(self):
        m = yk.MODES["nehir_kopru"]
        # 22 Ara (madde 4): açılış "zaten var olan durum" (talimat birebir) + park etmiş arabalar (dolu sahne);
        # 17 Ara toplu hâli opening_eski_22ara'da
        self.assertEqual(m["opening_eski_22ara"], f"{self.OPEN} {self.PEOPLE}".replace(
            "riverside street toward the camera", "riverside street and its parked cars toward the camera"))
        self.assertEqual(m["opening_eski_23ara"], yk.NEHIR_ACILIS_22ARA + " Cars parked along the street are already half under water.")
        rows = list(yk.combos("nehir_kopru", fit_only=True))
        self.assertTrue(rows)
        for key, p in rows:
            first = first_sentence(p.split("0-4s: ", 1)[1])
            self.assertIn("a towering surge is already crashing over the bridge, big in frame", first)   # 31 Ara
            self.assertIsNone(BUILDUP.search(first))

    def test_mid_and_final_unchanged(self):
        m = yk.MODES["nehir_kopru"]
        self.assertEqual(m["finals_eski_23ara_v2"], {"F1": ("The middle span of the bridge sags, twists and breaks away into the river, "
                                              "and the brown current pours over the broken bridge.")})
        # 17 Ara toplu (madde 6 sığma): M1 kısaldı, eski metin kayıtlı; 22 Ara (madde 6): M1 pasif, metni duruyor
        self.assertEqual(yk.NEHIR_M1_ESKI_17ARA_TOPLU, ("A huge floating tree trunk smashes into the bridge railing and "
                                                       "tears a whole section of it into the river."))
        self.assertNotIn("M1", m["mids"])
        self.assertEqual(m["mids_pasif"]["M1"]["text"] if isinstance(m["mids_pasif"]["M1"], dict)
                         else m["mids_pasif"]["M1"], yk.NEHIR_M1_17ARA_TOPLU)

    def test_fitting_cameras_per_geo(self):
        """23 Ara (6. tur): v4 açılışı 2 kelime uzun; ABD şehirleri ve karşı kıyı sığmıyor (Bahadır: gizlenir)."""
        rows = list(yk.combos("nehir_kopru", fit_only=True))
        for g in yk.MODES["nehir_kopru"]["geos"]:
            cams = {k for (k, a, b, li, gg), _ in rows if gg == g}
            self.assertEqual(cams, {"K1", "K5"} if g in ("G7", "G11", "G12") else set(), g)

    def test_washington_dc_paris(self):
        geos = yk.MODES["nehir_kopru"]["geos"]
        self.assertEqual(geos["G10"]["landmark"], "Washington Monument")
        self.assertEqual(geos["G11"]["landmark"], "Eiffel Tower")
        self.assertIn("G6", yk.MODES["nehir_kopru"]["geos_pasif"])
        self.assertIn("G8", yk.MODES["nehir_kopru"]["geos_pasif"])


class TestMeteorHat1(unittest.TestCase):
    def test_hit_verbatim_from_notion(self):
        # Notion 408d048d-625e-8159-a0da-fa7d1a7ecfb2 "Kie'ye giden son prompt" (203 kelime)
        self.assertEqual(len(h1.HIT_METEOR.split()), 203)
        self.assertTrue(h1.HIT_METEOR.startswith("0-4s: A blazing meteor tears across the sky trailing fire and smoke"))
        self.assertTrue(h1.HIT_METEOR.endswith("every hit leaves lasting damage."))

    def test_only_three_changes_plus_camera_slot(self):
        reps = h1.MODES["meteor"]["replacements"]
        self.assertEqual(len(reps), 5)   # 17 Ara toplu: + "Four people" -> "Six people" (dolu sahne a)
        t = h1.template("meteor")
        for s in ("Six people run off right below.",
                  "9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the "
                  "beach kiosks.",
                  "the impact point is visible offshore from the first second; slight hand shake, the camera stays fixed "
                  "on the bay, never tilting down or descending; no zoom, no cuts, no person, face or tall building close "
                  "to the camera.",
                  "Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown "
                  "tsunami wall; every hit leaves lasting damage."):
            self.assertIn(s, t)
        self.assertNotIn("tears across the sky", t)
        self.assertNotIn("trailing fire", t)
        self.assertNotIn("blinding flash", t)

    def test_first_sentence(self):
        rows = list(h1.combos("meteor"))
        self.assertEqual(len(rows), 22)   # 24 Ara: Sydney K4/G6 sığmıyor (17 Ara sabah 24)
        for key, p in rows:
            if key[0] == "M2":   # 24 Ara: Sydney açılışı bilerek değişti, kilidi test_meteor_sydney_24ara.py
                continue
            first = first_sentence(p.split("0-4s: ", 1)[1])
            self.assertEqual(first, "In the very first frame a blazing meteor strikes the sea just off the coast, a huge "
                                    "column of water bursting into the sky.")
            self.assertIn("strikes the sea", first)
            self.assertIsNone(BUILDUP.search(first))
            self.assertIn("A giant wave slams onto the shore and floods the coastal road.", p)   # 17 Ara sabah
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
        self.assertEqual(ak.level("hat1:meteor"), ak.HATA)

    def test_geos_and_cameras(self):
        self.assertEqual(h1.geos("meteor"), ["M2", "M3", "M4", "M5"])   # 17 Ara sabah: Rio pasif, New York
        g = h1.MODES["meteor"]["geos"]
        self.assertIn("Copacabana", g["M1"]["text"])
        self.assertIn("Sydney Opera House", g["M2"]["text"])
        self.assertIn("Santa Monica Pier with its Ferris wheel", g["M3"]["text"])
        self.assertIn("25 de Abril Bridge", g["M4"]["text"])
        self.assertEqual(h1.cameras("meteor"), ["K1", "K2", "K4", "K5", "G6", "G7"])   # 17 Ara sabah: G6/G7
        self.assertEqual(h1.MODES["meteor"]["cameras"]["K1"],
                         "the high terrace of a seafront villa, looking out over the promenade and the open sea")

    def test_build_scene_and_menu(self):
        sc = h1.build_scene("meteor", [], rng=random.Random(2), geo="M2", camera="K5")   # 24 Ara: K4 gizli
        self.assertEqual(sc["structure"]["hat1"]["camera"], "K5")
        self.assertIn("Sydney Opera House", sc["prompt"])
        import bot
        self.assertIn("meteor", bot.hat1_modes_for("meteor_disasters"))


class TestChangedModesChecks(unittest.TestCase):
    def test_no_explosion_and_buildup(self):
        keys = ("hat1:ates", "hat1:meteor", "hat2:dolu_supercell", "yeni:nehir_kopru")
        for key, p in ALL:
            if key not in keys:
                continue
            text = p.split("0-4s: ", 1)[-1]
            self.assertIsNone(BUILDUP.search(first_sentence(text)), key)
            masked = p.replace("No explosions, no fireballs.", " ")   # 23 Ara (4. tur): köprünün yeni yasak satırı
            for n in NEGATIONS:
                masked = masked.replace(n, " ")
            self.assertIsNone(BOOM.search(masked), (key, BOOM.search(masked) and BOOM.search(masked).group(0)))

    def test_all_limits(self):
        for key, p in ALL:
            self.assertLessEqual(len(p.split()), 230, key)
            self.assertLessEqual(len(p), 1400, key)


if __name__ == "__main__":
    unittest.main()
