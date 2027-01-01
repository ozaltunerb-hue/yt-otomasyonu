"""22 Ara 2026 büyük düzeltme (Bahadır). GPT / Kie / Notion çağrısı yok.

SON (1) listesi: ateş hortumu promptunda yasak şekil kelimeleri yok; ateş hortumu ve hortum menülerinde göz hizası yok;
G1/G4 hiçbir modda seçilemiyor; ani selde araç son 2 üretimde tekrar etmiyor; köprü M1/M2 pasif; falez M2+F2
seçilemiyor; re-roll iki ve daha fazla seçenekte farklı orta/final; yeni açılışlar dolu sahne kapısından geçiyor; aktif
orta/final beatlerde "starts to", "begins to", "slowly", "gradually" yok; 13.4 cümlesi (Bahadır kararı: kısa hâli,
yalnız hiçbir birleşimi kaybettirmeyen modlarda).
Ek: Madde 1 huni cümleleri Yunanistan hit'inden, 4.1 açılışlar birebir, 5 araç havuzları, 7.1/7.2, 8 odak binası,
9.2 nötr kamera, 10 dolu hit kopyası birebir, 3.2 kayıtlı Onay engeli, 4.2 uyarı."""
import os
import random
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402,F401  (event_structure döngüsünü doğru sırayla yükler)
import core.acilis_kapisi as ak   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hat2 as h2   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_menu as km   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.kayitli as kayit   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
import core.yy_v9 as y9   # noqa: E402

SLOW_RX = re.compile(r"\b(?:starts? to|begins? to|slowly|gradually)\b", re.I)
# 28 Kas Yunanistan hit'i (26 Kas 10:15 UTC, Notion 424d048d-625e-8148-9f2a-ff2c5846e29c) huni ifadeleri
GREECE_FUNNEL = ("colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees",
                 "its wide base engulfing the houses", "A rotating funnel of flame with orbiting debris",
                 "the tornado filling half the frame, top never cut off")


def _all_views():
    return {v["key"]: v for v in ds.all_views()}


ESKI_ATES_22ARA4 = ("22 Ara (4. tur): ateş hortumu HIT_ATES birebir; eski katman (*_eski_22ara3) üretimde yok, "
                    "yeni kilit tests/test_ates_hit_birebir_22ara4.py")


@unittest.skip(ESKI_ATES_22ARA4)
class TestAtesHortumu(unittest.TestCase):
    def test_no_bad_shape_words(self):
        """1.4: kötü şekli anan yasak ifadeler (mushroom, smoke column, straight plume ...) promptta yok."""
        n = 0
        for _, p in h1.combos("ates"):
            n += 1
            low = p.lower()
            for w in ("mushroom", "smoke column", "plume", "column", "explosion", "cap"):
                self.assertNotRegex(low, rf"\b{w}\b", w)
        self.assertGreater(n, 100)
        self.assertEqual(h1.MODES["ates"]["mod_ek"], "")

    def test_funnel_sentences_from_greece_hit(self):
        """1.3: huni cümleleri Yunanistan hit'inden birebir; 1.5: ormandan çıkış cümlesi yok, açılış sahnede."""
        for w in GREECE_FUNNEL:
            self.assertIn(w, h1.HIT_ATES, w)
        for _, p in h1.combos("ates"):
            for w in GREECE_FUNNEL:
                self.assertIn(w, p, w)
            self.assertNotIn("tears out of a burning forest", p)
            self.assertNotIn("forest into", p)
            first = ak.first_sentence(p)
            self.assertIn("In the very first frame", first)
            # 22 Ara (2. tur): konumun hemen ardından ilerleme (test_ates_ilerleme_22ara2)
            self.assertIn("is already one block from the camera and advancing steadily straight ", first)
            self.assertEqual(p.count("fire tornado"), 1, "huni tek cümlede tarif edilir")

    def test_scenes_place_only(self):
        """1.6: S1 bulvar / S2 meydan / S3 kavşak yalnız mekân tarifi (hareket fiili yok)."""
        for sc in h1.MODES["ates"]["scenes"].values():
            self.assertNotRegex(sc["text"], r"\b(?:moves?|moving|tears?|sweeps?|races?|dives?|plunges?)\b")

    def test_beats_17(self):
        """1.7: M2 ve F1 pasif; M1, M3, F2 aktif; araba/kamyonet ve ağaç anları var."""
        b = h1.MODES["ates"]["beats"]
        act = h1.active_beats("ates")
        for k in act:
            self.assertNotIn("M2", k)
            self.assertNotIn("F1", k)
        self.assertTrue(any(k.startswith("M1") for k in act))
        self.assertTrue(any(k.startswith("M3") for k in act))
        self.assertTrue(any(k.endswith("F2") for k in act))
        texts = " ".join(b[k]["text"] for k in act)
        self.assertIn("A burning tree is torn out and thrown into the street.", texts)
        self.assertIn("The funnel lifts a pickup truck and hurls it across the {place}.", texts)
        self.assertNotIn("The funnel rips a roof off.", texts)
        self.assertNotIn("Debris flies past the camera.", texts)
        self.assertGreaterEqual(len(act), 2)

    def test_place_filled_in_beat(self):
        for (g, bt, v, k), p in h1.combos("ates"):
            self.assertNotIn("{", p)
            if bt.endswith("F3"):
                self.assertIn(f"across the {h1.MODES['ates']['scenes'][v]['place']}.", p)

    def test_every_active_pair_fits_every_camera(self):
        """1.8: hiçbir aktif çift sığma yüzünden düşmez (bütün coğrafya × sahne × kamera)."""
        for g in h1.geos("ates"):
            for bt in h1.active_beats("ates", g):
                for v in h1.vehicles("ates", g):
                    for k in h1.cameras("ates"):
                        if not h1.camera_scene_ok("ates", v, k):
                            continue
                        self.assertTrue(h1.fits("ates", g, bt, v, k), (g, bt, v, k))

    def test_reroll_gives_different_pair(self):
        """1.8: re-roll (son ✋ Onay iptal edildi, geçmişe sayılmadı) iki ve daha fazla seçenekte farklı orta/final."""
        for mod in ("ates", "kul", "sel", "hortum"):
            if len(h1.active_beats(mod)) < 2:
                continue
            for seed in range(15):
                h1._MEMORY[mod].clear()
                h1._LAST_ONAY_BEAT.pop(mod, None)
                first = h1.build_scene(mod, [], random.Random(seed))["structure"]["hat1"]
                second = h1.build_scene(mod, [], random.Random(seed))["structure"]["hat1"]
                self.assertNotEqual(first["beat"], second["beat"], (mod, seed))
        h1._LAST_ONAY_BEAT.clear()
        for mod in h1.MODES:
            h1._MEMORY[mod].clear()

    def test_reroll_keeps_single_option(self):
        self.assertEqual(h1.reroll_beats("dolu", ["HIT"]), ["HIT"])


class TestKameralar(unittest.TestCase):
    def test_no_eye_cams_in_tornado_modes(self):
        """Madde 2: hortum / ateş hortumu modlarında (ve menülerinde) göz hizası yok; yalnız yüksek kameralar."""
        for mod in ("ates", "hortum", "cadde"):
            cams = h1.cameras(mod)
            self.assertTrue(cams)
            for k in cams:
                self.assertFalse(ks.is_eye(k), (mod, k))
                self.assertEqual(ks.camera_group(f"hat1:{mod}", k), ks.GROUP_HIGH)
            self.assertEqual(ks.eye_cams(f"hat1:{mod}"), [])
            kb = bot.hat1_camera_keyboard(mod, "r")
            labels = [b.text for row in kb.inline_keyboard for b in row]
            self.assertFalse(any("Göz hizası" in x for x in labels), (mod, labels))

    def test_g1_g4_nowhere(self):
        """Madde 3: G1 ve G4 hiçbir aktif modda seçilemiyor (görünüm, menü, Hat 2 araba ön cam dahil)."""
        for key, v in _all_views().items():
            for k in v.get("cameras", {}):
                self.assertNotIn(k, ("G1", "G4"), key)
        for key in km.keys():
            for k in km.cameras(key):
                self.assertNotIn(k, ("G1", "G4"), key)
        for key, m in ks.EYE_MODES.items():
            self.assertNotIn("G1", m.get("cams", ()), key)
            self.assertNotIn("G4", m.get("cams", ()), key)
        self.assertNotIn("K3", h2.cameras("dolu_supercell"))
        self.assertNotIn("driver's seat", " ".join(h2.CAMERAS.values()))
        for mod in yk.active_modes():
            self.assertNotIn("G1", yk.MODES[mod]["cameras"])
            self.assertNotIn("G4", yk.MODES[mod]["cameras"])
        self.assertNotIn("G1", y9.CAMERAS)
        self.assertNotIn("G4", y9.CAMERAS)

    def test_kayitli_blocks_pasif_camera(self):
        """3.2: G1/G4 ile kaydedilmiş Onay yeniden gönderilemez."""
        rec = {"id": "x1", "prompt": "a b " + ks.EYE_CAMERAS["G4"], "story": "", "style_suffix": "", "kamera": ""}
        self.assertTrue(kayit.pasif_kamera(rec))
        self.assertTrue(kayit.pasif_kamera({"kamera": "G1", "prompt": "x"}))
        self.assertIsNone(kayit.pasif_kamera({"kamera": "K1", "prompt": "x"}))
        with mock.patch.object(kayit, "get", return_value=rec):
            with self.assertRaises(Exception):
                kayit.build_scene("x1")
            self.assertTrue(kayit.issues({"kayitli": {"id": "x1", "prompt": rec["prompt"]}},
                                         {"prompt": rec["prompt"]}))
            self.assertTrue(kayit.label(rec).startswith("⛔"))

    def test_yy_cokus_never_with_eye(self):
        """7.2: O_COKUS göz hizası kameralarla seçilmez."""
        for sk in y9.skeletons():
            k, _, m, _ = sk.split("|")
            if ks.is_eye(k):
                self.assertNotEqual(m, "O_COKUS")


class TestAcilislar(unittest.TestCase):
    NEW = {
        # 23 Ara: ani sel çıktı, açılışı hit metnine birebir döndü (tests/test_sel_birebir_23ara.py)
        # 23 Ara (4. tur): köprü çıktı, açılış dev su duvarı (tests/test_kopru_v3_23ara.py)
        "yeni:falez": yk.FALEZ_ILK_31ARA,   # 31 Ara: dilim yakın ve büyük (önce FALEZ_ILK_22ARA)
        # 2 Oca 2027: yer yarılması açılışı üç cümle, ilki burada (tamamı tests/test_yer_yarilmasi_2oca.py)
        "yer_yarilmasi": y9.YY_ACILIS_2OCA.split(". ")[0] + ".",
    }

    def test_new_openings_verbatim_and_first(self):
        """4.1: yeni açılış ilk cümle, talimattan birebir; 4.2 uyarısı yok, tür 'durum'."""
        self.assertEqual(h1.SEL_ACILIS_22ARA, (
            "In the very first frame the street is already flooded waist-high, brown muddy water rushing between the "
            "parked cars toward the camera, and six people are sprinting through it toward the camera."))
        self.assertEqual(yk.NEHIR_ACILIS_22ARA, (
            "In the very first frame the river is already over its banks, brown floodwater foaming against the bridge "
            "piers and pouring across the riverside street, six people sprinting at full speed right below the camera."))
        self.assertEqual(yk.FALEZ_ILK_22ARA, (
            "In the very first frame a huge slab of the cliff is already breaking away and falling toward the water."))
        self.assertEqual(y9.YY_ACILIS_22ARA, (
            "In the very first frame the avenue is already split by a long fissure running down the middle of the "
            "street, asphalt slabs tilting, a car already tipping nose-first into the crack, stopped traffic and drivers "
            "fleeing, six people sprinting toward the camera."))
        views = _all_views()
        for key, first in self.NEW.items():
            ps = [p for _, p in views[key]["prompts"]()]
            self.assertTrue(ps, key)
            for p in ps:
                # köprü G2 (göz hizası, dükkân vitrini): "right below the camera" sokağa uyarlanır (ks fixes)
                want = first if "Filmed from inside a shop" not in p else first.replace(
                    "right below the camera.", "along the riverside street.")
                if "right beside the slab" in p:   # 31 Ara: falez K4 dilimin hemen yanında
                    want = yk.FALEZ_ILK_K4_31ARA
                self.assertEqual(ak.first_sentence(p), want, key)
                self.assertEqual(ak.opening_kind(p), "durum")
                self.assertEqual(ak.opening_warnings(p), [])

    def test_new_openings_pass_full_scene_gate(self):
        """Yeni açılışlı bütün sunulan birleşimler dolu sahne kapısından geçer."""
        views = _all_views()
        for key in self.NEW:
            for _, p in views[key]["prompts"]():
                self.assertEqual(ds.issues(p, key), [], key)

    def test_sel_22ara_opening_reverted(self):
        """23 Ara (Bahadır): 22 Ara "already flooded" açılışı kalktı; 31 Ara açılışı su kademesini (bel hizası) korur."""
        for _, p in h1.combos("sel"):
            self.assertNotIn(h1.SEL_ACILIS_22ARA, p)
            self.assertIn("waist-high brown floodwater is already pouring between parked cars right below the camera, "
                          "while a second wall of water surges in from the far end of the street. Five people are already "
                          "sprinting for doorways.", p)   # 31 Ara
            self.assertIn("Water rises past the car windows.", p)   # su davranışı aynen

    def test_warning_line(self):
        """4.2: 'already' olmadan çarpma fiili uyarı verir; 'already' varsa vermez."""
        self.assertEqual(ak.opening_warnings("0-4s: A wave slams into the street. Six people run."), ["slams into"])
        self.assertEqual(ak.opening_warnings("0-4s: In the very first frame the wave is already slamming into it."), [])
        self.assertIsNone(ak.opening_warning_line("0-4s: In the very first frame the street is already flooded."))
        self.assertIn("slams into", ak.opening_warning_line("0-4s: The cloud slams into the square."))

    def test_contact_gate_state_exempt(self):
        """4.1: talimattaki iki birebir durum açılışı (köprü/falez) temas kuralında aranmaz; genel muafiyet yok."""
        self.assertEqual(ak.contact_issues(yk.MODES["nehir_kopru"]["opening"]), [])
        self.assertEqual(ak.contact_issues(yk.MODES["falez"]["opening"]), [])
        self.assertTrue(ak.contact_issues("In the very first frame giant hailstones are already hammering a street."))


class TestAniSelArac(unittest.TestCase):
    def test_pools_by_geo(self):
        """Madde 5: araç coğrafyaya göre."""
        self.assertEqual(h1.vehicles("sel", "S4"), ("yellow taxi van", "white box truck"))
        self.assertEqual(h1.vehicles("sel", "S16"), ("white delivery van",))
        self.assertEqual(h1.vehicles("sel", "S14"), ("white parcel van",))
        self.assertEqual(h1.vehicles("sel", "S15"), ("white parcel van",))
        self.assertEqual(h1.vehicles("sel", "S13"), ("red pickup truck",))
        for g in ("S3", "S9", "S11", "S12"):
            self.assertEqual(h1.vehicles("sel", g), ("white box truck", "silver minibus", "red pickup truck"))
        for _, p in h1.combos("sel"):
            self.assertNotIn("green delivery van", p)
            self.assertRegex(p, r"The (?:yellow taxi van|white box truck|white delivery van|white parcel van|red "
                                r"pickup truck|silver minibus) is lifted, spins around and slams into the parked cars")

    def test_no_repeat_last_two(self):
        """Madde 5: üç araçlı havuzda araç son 2 üretimde tekrar etmez."""
        h1._MEMORY["sel"].clear()
        h1._LAST_ONAY_BEAT.pop("sel", None)
        seen = []
        for seed in range(12):
            sc = h1.build_scene("sel", None, random.Random(seed), geo="S3")
            seen.append(sc["structure"]["hat1"]["vehicle"])
        for i in range(2, len(seen)):
            self.assertNotIn(seen[i], seen[i - 2:i], seen)
        h1._MEMORY["sel"].clear()
        h1._LAST_ONAY_BEAT.pop("sel", None)

    def test_onay_shows_color_and_type(self):
        """5.2: Onay'da aracın rengi ve türü."""
        h1._MEMORY["sel"].clear()
        sc = h1.build_scene("sel", None, random.Random(3), geo="S16")
        self.assertIn("Araç: white delivery van (renk: beyaz, tür: teslimat minibüsü", sc["structure"]["hat1"]["lines"])
        h1._MEMORY["sel"].clear()
        h1._LAST_ONAY_BEAT.pop("sel", None)


class TestKopruFalezYy(unittest.TestCase):
    def test_kopru_beats(self):
        """Madde 6: M1/M2 pasif; mavna ve tabliye ortaları ve F1 kayıtta (23 Ara 5. tur: v3 metni)."""
        n = yk.MODES["nehir_kopru"]
        self.assertNotIn("M1", n["mids"])
        self.assertNotIn("M2", n["mids"])
        self.assertIn("M1", n["mids_pasif"])
        self.assertIn("M2", n["mids_pasif"])
        self.assertEqual(n["mids_eski_23ara"]["M4"], ("A loose river barge, torn from its moorings, slams sideways into a bridge pier "
                                           "and the whole span shudders."))
        self.assertEqual(n["mids_eski_23ara"]["M5"], "The floodwater rises over the bridge deck, sweeping cars along the bridge.")
        self.assertEqual(n["finals_pasif"]["F1"]["text"], ("The middle span of the bridge sags, twists and breaks away into the river, "
                                             "and the brown current pours over the broken bridge."))
        for sk in yk.skeletons("nehir_kopru"):
            self.assertNotIn(sk.split("|")[1], ("M1", "M2"))

    def test_falez_pair_banned(self):
        """Madde 9: M2+F2 seçilemez (iskelet yok, story hata verir)."""
        for sk in yk.skeletons("falez"):
            _, a, b = sk.split("|")
            self.assertNotEqual((a, b), ("M2", "F2"))
        with self.assertRaises(Exception):
            yk.story("falez", "M2", "F2")
        for seed in range(20):
            yk._MEMORY["falez"].clear()
            tb = yk.build_scene("falez", None, random.Random(seed))["structure"]["yeni_kategori"]
            self.assertNotEqual((tb["mid"], tb["final"]), ("M2", "F2"))
        yk._MEMORY["falez"].clear()

    def test_falez_k1_neutral(self):
        """9.2: deniz falezinde 'canyon wall' geçmez."""
        for (k, a, b, li, g), p in yk.combos("falez"):
            if yk.MODES["falez"]["geos"][g].get("su") == "deniz":
                self.assertNotIn("canyon wall", p)

    def test_yy_crater_line(self):
        """7.1: yarık birkaç araba genişliğinde, dev çukur değil."""
        for _, p in y9.combos():
            self.assertIn("the fissure stays a few car-widths wide, never a giant crater", p)
            self.assertNotIn("eight people", p)
            self.assertNotIn("from left to right", p)

    def test_yy_issues_exceptions_only_exact(self):
        """İstisna yalnız talimattaki birebir ifade: başka 'crater' / 'tipping' kapıya takılır."""
        sc = y9.build_scene(hp.YER_YARILMASI_DOMAIN, hp.YER_YARILMASI_EVENT, None, random.Random(1))
        st = sc["structure"]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(y9.issues(st, info), [])
        bad = dict(info, prompt=sc["prompt"] + " A crater opens.")
        self.assertTrue(any("crater" in x for x in y9.issues(st, bad)))


class TestKulOdak(unittest.TestCase):
    def test_focus_by_geo(self):
        """Madde 8: odak binası coğrafyaya göre; final onu yutar."""
        want = {"V7": ("a domed church", "the church dome"),
                "V1": ("an old sugar mill chimney", "the sugar mill chimney")}
        for (g, b, v, k), p in h1.combos("kul"):
            self.assertNotIn("white church", p)
            self.assertNotIn("church tower", p)
            if g == h1.SEATTLE:   # 1 Oca 2027: V8 yerine Seattle, kendi metni
                continue
            focus, final = want[g]
            self.assertIn(f"wide town square with {focus} of ", p)
            self.assertIn(f"The cloud swallows {final} and slams", p)
        for k in h1.cameras("kul"):
            self.assertTrue(any(kk == k for (g, b, v, kk), _ in h1.combos("kul")), k)


class TestDoluHitKopyasi(unittest.TestCase):
    def test_dallas_byte_exact(self):
        """Madde 10: Dallas = 19 Ara paylaşılan Hat 2 üretiminin Kie prompt'u birebir."""
        self.assertEqual(h1.prompt("dolu", "D1", "HIT", None, "K1"), h1.HIT_DOLU)
        self.assertIn("In the very first frame giant hailstones are already smashing into the parked cars",
                      h1.HIT_DOLU)
        self.assertIn("pile up white in the bed of a dark red pickup truck", h1.HIT_DOLU)

    def test_only_geo_changes(self):
        base = h1.HIT_DOLU
        for g, (name, region, button, city, lm, desc) in h1.DOLU_GEOS.items():
            p = h1.prompt("dolu", g, "HIT", None, "K1")
            self.assertLessEqual(len(p.split()), 230)
            self.assertLessEqual(len(p), 1400)
            self.assertIn(f"street in {city} under", p)
            self.assertIn(f"Setting: a downtown {city} street, {lm} — {desc} — standing close and large", p)
            a, b = base.split("Setting: ")
            self.assertEqual(p.split("Setting: ")[0], a.replace("street in Dallas under", f"street in {city} under"))
        self.assertEqual({v[3] for v in h1.DOLU_GEOS.values()}, {"Dallas", "Calgary", "Chicago", "Oklahoma City"})

    def test_build_and_menu(self):
        h1._MEMORY["dolu"].clear()
        sc = h1.build_scene("dolu", None, random.Random(2))
        self.assertEqual(h1.issues(sc["structure"], {"prompt": sc["prompt"], "story": sc["story"],
                                                     "style_suffix": sc["style_suffix"]}), [])
        self.assertEqual(h1.cameras("dolu"), ["K1"])
        kb = bot.hat2_mode_keyboard()
        cbs = [b.callback_data for row in kb.inline_keyboard for b in row]
        self.assertTrue(any(c.endswith("h1m:h1d") for c in cbs), cbs)
        h1._MEMORY["dolu"].clear()


class TestMadde13(unittest.TestCase):
    def test_no_slow_words_in_active_beats(self):
        """13.3: aktif orta/final beatlerde yavaşlatan ifade yok (bütün aktif modlar)."""
        for key, v in _all_views().items():
            for b in (v.get("beats") or [])[1:]:
                self.assertIsNone(SLOW_RX.search(b), (key, b))
        for b in list(h2.MIDS.values()) + list(h2.FINALS.values()):
            self.assertIsNone(SLOW_RX.search(b))
            self.assertNotIn("keeps", b)

    def test_slow_words_in_prompt_beats(self):
        """13.3: 4-9s / 9-15s bölümlerinde (şablona gömülü kısımlar dahil) yavaşlatan ifade yok."""
        for key, v in _all_views().items():
            for _, p in v["prompts"]()[:400]:
                for seg in re.split(r"\b(?:4-9s|9-15s):", p)[1:]:
                    seg = re.split(r"Handheld|Filmed", seg)[0]
                    self.assertIsNone(SLOW_RX.search(seg), (key, seg[:100]))

    def test_134_sentence(self):
        """13.4 (Bahadır kararı): kısa cümle yalnız AKSIYON_MODLAR'da ve stil ekinin sonunda; o modlarda bugün sığan
        her birleşim cümleyle de sığar; diğer modlarda cümle yok (kamera/beat elenmedi)."""
        self.assertEqual(ak.AKSIYON_134, "Nonstop action from the first frame to the last.")
        views = _all_views()
        for key, v in views.items():
            ps = [p for _, p in v["prompts"]()]
            if key == "hat1:heyelan":   # 26 Ara (Bahadır): Amalfi (L10) 11 Ara hit'i birebir, cümle yok; diğerlerinde var
                import core.hat1 as h1
                amalfi = [p for k, p in v["prompts"]() if k[0] == "L10"]
                self.assertTrue(amalfi and all(h1.amalfi_birebir(p) for p in amalfi))
                ps = [p for p in ps if p not in amalfi]
            if key in ak.AKSIYON_MODLAR:
                self.assertTrue(ps)
                for p in ps:
                    self.assertTrue(p.endswith(ak.AKSIYON_134), key)
                    self.assertLessEqual(len(p.split()), 230)
                    self.assertLessEqual(len(p), 1400)
            else:
                for p in ps:
                    self.assertNotIn(ak.AKSIYON_134, p, key)
        for key in ak.AKSIYON_MUAF:
            self.assertNotIn(key, ak.AKSIYON_MODLAR)

    def test_134_no_combo_lost(self):
        """Cümle eklenen modda cümlesiz hâlde sığan birleşim sayısı aynı (kayıp 0)."""
        views = _all_views()
        with mock.patch.object(ak, "AKSIYON_MODLAR", frozenset()):
            before = {k: len(views[k]["prompts"]()) for k in ak.AKSIYON_MODLAR}
        for k, n in before.items():
            self.assertEqual(len(views[k]["prompts"]()), n, k)


if __name__ == "__main__":
    unittest.main()
