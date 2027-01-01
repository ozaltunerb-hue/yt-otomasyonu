"""HAT 1 (9 Ara 2026, Bahadır): Hit kopyası dondurma kilitleri (core/hat1.py).

- Hit metinleri Notion üretim kaydıyla bayt bayt (HIT_SHA); şablon = hit + gerekçeli değişiklikler (TEMPLATE_SHA).
  Dondurulmuş cümleler değişirse bu test kırmızı yanar.
- Her prompt ≤230 kelime ve ≤1400 karakter; yasak fiil ve patlama kapısı; kamera takip ifadesi yok.
- Aktif beat yalnız kanıtlı (hit / 8+ paylaşım) ya da gerekçeli koruma; diğerleri Hat 2 adayı.
- Coğrafya: en az yarısı ABD, kalanı Avrupa/LatAm, Asya yok; simge yapı yalnız MOD_EK'te, beat'te değil.
- Telegram: h1m → h1g → h1ok, pipeline'a hat1 + hat1_geo gider.
"""
import asyncio
import hashlib
import os
import random
import unittest
from unittest.mock import AsyncMock, patch

for _k, _v in {"KIE_API_KEY": "ci-dummy", "OPENAI_API_KEY": "sk-ci-dummy", "NOTION_SOCIAL_TOKEN": "ci-dummy",
               "NOTION_DB_YOUTUBE_OTOMASYON": "ci-dummy"}.items():
    os.environ.setdefault(_k, _v)

import core.event_structure as es   # noqa: E402  (döngüsel import sırası)
import core.hat1 as h1   # noqa: E402
import core.hit_prompts as hp   # noqa: E402

HIT_SHA = {
    "ates": "813017e2a81db9969e4fe16e4eeb8875c26282ce81da92b1ad9eb29731eb10f2",
    "orman": "d6d580d516546710e4026001436750be3f605dcf4c193d9dd4be4eac0aae1ee5",
    # 17 Ara toplu (madde 3): kül Hat 1 tabanı 25 Kas v8 Guatemala (Notion 423d048d-625e-8142-b7b3-cde352e7d030,
    # f1b4def) birebir; önceki (13 Eki hit) 6d9d3f1c332bfc47560c064245126253e038356537bfa475d4d2a0a2f5affdea
    "kul": "0dc6afc301945319d63a02e3289a81cc22bd8a6d6949a3eadb10ea7431bfa047",   # 18 Ara: v11 Ekvador (v8: 145413957393bc48f4f1ebc18eaa0239775e71d5a5bc89b96fb2ae75549baaf2)
    "sel": "68b9c4c0b37b8f12ce7aa15f96b4404ae47a9d2f2bb85010c8ab2e656842a8eb",
    "hortum": "9ed961ca0c764e30e7d18b38d9d5cf3cbd4f79070670806f19c4848644ec78d9",
    "cadde": "566a7df73c9d273c3915ac181b6c813cf5a3f66fd113dfee4dc3f6d161244cf5",
    "yy": "ded4be3f6ed19eb9d5ded7f00bd4545c267c1b8982831ceba2c0471b37dfeb45",
    "heyelan": "ed4edb707565e4648367da93ad41bc1910d51f6f5381c0250db4954443e978de",
    "dalga": "1497bb3985db0724f066e998f0a621ca7f4288e7f4b21151e7c6e2e0a94ec975",
    # 16 Ara (7a): 10 Eki volkan bombası hit'i, Notion 3f5d048d-625e-818e-9dbe-fc3ea785d84e ile bayt bayt
    "bomba": "11ec08eb57a37b4ee2571fe2cb53b63d49ba41dd22bd26c6de6bf8fb064f0321",
    # 17 Ara: ☄️ meteor Hat 1 (Notion 408d048d hit prompt'u birebir, 0720c52)
    "meteor": "2bd3ce97cc0554e02ecdc296d01133e811d94c2c17fb64b3ca22002bb0f4b649",
    # 22 Ara (madde 10): ⭐ dolu hit kopyası, 16 Ara 16:07 UTC Dallas Hat 2 üretimi (Notion 438d048d-...-eafaf581306c)
    "dolu": "8478fb3ad4f76e6600fff507e5e47b7c0fccfb9df75a30d7cc1473b6d2f32a9f",
    # 22 Ara (3. tur): 🔥 Ateş hortumu · Yandan geçiş · HAT 2, ateş hortumuyla aynı hit (28 Kas Yunanistan)
    "ates_yandan": "813017e2a81db9969e4fe16e4eeb8875c26282ce81da92b1ad9eb29731eb10f2",
}
# 10 Ara 2026 (kamera çeşitliliği): hit kamera ifadesi {camera} yuvasına (K1 = hit'in kendi ifadesi), ates/orman/sel/
# cadde/dalga yakın insan ifadesi, heyelan çamur cümlesi. Hit metni (HIT_SHA) aynı. Önceki şablon hash'leri:
TEMPLATE_SHA_PRE_10ARA = {
    "ates": "29b12711f74bf3817e97945fc2f39f3c482e933a3aa1e077a2979096ed940e60",
    "orman": "f21873457ab019e2226d2dbfb83d6437866aa4b560aafd2ccf8a98120a6edf09",
    "kul": "33e1782e937fa4ef9010e0bb89ffc1506cdcfe3cb8470a04cf3e3c6a040a687b",
    "sel": "dd01185c07459d464dca0f42584846f53d05772849dfd51b25cb91e9a4aa28f3",
    "hortum": "18ea1a8a8befc18e9da0afd3254837fa4f3b0dea64af1d3e07aa71b19981fb65",
    "cadde": "b1288f7614681d8abff7ad15e8e7582c4904aa3f41141ccada21fa77b8b6aa9d",
    "yy": "0cc044f3da44096a6853210ebc6c8ecd10764e59d5a2e4b0829ff04ba6806d2a",
    "heyelan": "7ca58ea9e9681ad906916a7a40ec1a3d9b590443c53651932d3770a057b25b09",
    "dalga": "869b66dcdb815da531fc86a1385842a175b2bd20b2431a8f73c235514f373841",
}
# 16 Ara 2026 (birleşik talimat): dalga açılışı (2b), orman/kul/cadde/heyelan stil satırı (2c), yeni bomba (7a).
# Hit metinleri (HIT_SHA) aynı. Önceki şablon hash'leri:
TEMPLATE_SHA_PRE_16ARA = {
    "ates": "283231d9154e5acf8263e9dd2a2c82d2731013751d765d3335d85bbc4eeca259",
    "orman": "8e3a2718547c55b8ae7d3d91eaf6106d837f8dce7831f3a43151d80ad0e54545",
    "kul": "de5a92d5d8619934b69053c92fc0387d7f8e8300e61e4d9146bd8540cec8ffc0",
    "sel": "6cccea2e8f46ca8bf41f2ba62a7cf2cd33dd958dad94a4e4bdea7fa3568c9bff",
    "hortum": "152abc52003cad92daad5f34889b1a486b616401a39cd256e0b4e760404a9645",
    "cadde": "8df180fc72be151f493fc0f06a1e5f21247a3eddeff1d8fe7834a85840fda626",
    "yy": "c00a8b6ce50691cfa8edf45a91935d0f72592f4dfd46b99973203a54f2593447",
    "heyelan": "7829751395db3a37dbd49ad4012536d69d4a9cf65d33096dac95765d5c6f8ded",
    "dalga": "75daef94d56a84a7f31b381825efb35746d27d61cf3f2f3d66057c485339fba5",
}
# 16 Ara 2026 (3): yalnız volkan bombası şablonu değişti (taşlar, terasın altı, Seven people, glowing rock). Önceki:
TEMPLATE_SHA_PRE_16ARA3 = {"bomba": "0e2f7a5d0cb42ec72043d95668e45c43bbfa199d912d1e11527280fe1706483e"}
# 17 Ara 2026: ateş hortumu coğrafya yuvası "into a residential area of Greece," -> "into {geo}," (huni cümleleri aynen).
TEMPLATE_SHA_PRE_17ARA = {"ates": "283231d9154e5acf8263e9dd2a2c82d2731013751d765d3335d85bbc4eeca259"}
# 17 Ara 2026 gece: ateş hortumu şehir kenarı (ilk kare cümlesi, insan cümlesi, orta+final yuvası, iki tekrar çıktı;
# huni cümleleri aynen). Önceki:
TEMPLATE_SHA_PRE_17ARA_GECE = {"ates": "15dcd62608fd86b3b693c64a15619e986516bdc339c40a6594bc2498cd20b82d"}
# 17 Ara 2026 TOPLU (dolu sahne): orman/sel/hortum "Five"->"Six" (+ hortum rıhtım arabaları), meteor "Four"->"Six",
# kül v8 tabanı. Önceki:
TEMPLATE_SHA_PRE_17ARA_TOPLU = {
    "orman": "a4252fe6061b35fa6f4768e1fb4312c4010d15caf8a58a015a2549a7a395a7a1",
    "kul": "08deef889df6dd1f05fb89da04c9d0f599b50060c46406bace3d928020618630",
    "sel": "6cccea2e8f46ca8bf41f2ba62a7cf2cd33dd958dad94a4e4bdea7fa3568c9bff",
    "hortum": "152abc52003cad92daad5f34889b1a486b616401a39cd256e0b4e760404a9645",
    "meteor": "ce08fabc9e5dea834d921140ef4679d949557aa613578ad232574623cfc3bd97",
}
# 18 Ara 2026: kül tabanı v11 Ekvador. Önceki (v8):
TEMPLATE_SHA_PRE_18ARA = {"kul": "1653ad56331a50bb8e9d2392c9fd92a4ef66d5148d0ab332e69bc76b2f2e320c"}
# 22 Ara 2026 büyük düzeltme: ateş hortumu (huni cümlesi Yunanistan'dan, ormandan çıkış ve şekil yasakları çıktı),
# ani sel (açılış "already flooded" + araç yuvası), kül (odak binası yuvası). Önceki:
TEMPLATE_SHA_PRE_22ARA = {"ates": "48a78bcacc0b5c5173d92a307093193380aeb444ec2bc476cbf53b4c09379a7a",
                          "sel": "1647375dce210e71f65509161a1209f7be5578aa1c986bd256d74f4fcdd1719c",
                          "kul": "fa1e238820852203869b574afe834cf5841d5724acb60938bb38a3ffe119ece0"}
# 22 Ara 2026 (4. tur): ateş hortumu HIT_ATES birebir (tek değişiklik "Greece" -> {city}). Önceki (2. tur, ilerleme):
TEMPLATE_SHA_PRE_22ARA4 = {"ates": "73e13fe5b0f58eca1b0abfd3393100b44b3b4ca70d723d4df44db4cdf5c54f7a"}
# 23 Ara 2026: ani sel açılışı hit metnine geri döndü. Önceki (22 Ara "already flooded"):
TEMPLATE_SHA_PRE_23ARA = {"sel": "8ea509af49b02ec08532ce614782b58f76af64fd98d6053b16f2cbba569f82b7"}
# 23 Ara (2. tur): yalnız ilk cümle (su iki yerden). Önceki (0-15 sn hit birebir + araç):
TEMPLATE_SHA_PRE_23ARA2 = {"sel": "2c98fe21d3fc2c7c4292612355c7e2bb604e879c040f9eb5c23acf49fdf41564"}
# 27 Ara 2026: hortum h2 (kaçış cümlesine koşu yönü, yuva orta + final; tests/test_hortum_kosu_27ara.py). Önceki (h1):
TEMPLATE_SHA_PRE_27ARA = {"hortum": "af74168a83d58bc223cd315944921561c49611c8619a46f66b0268fcd9a43c1a"}
# 27 Ara (2): hortum h3 (Setting'e nesne eki yuvası; tests/test_hortum_nesne_27ara2.py). Önceki (h2):
TEMPLATE_SHA_PRE_27ARA2 = {"hortum": "b49b7a55f431248bf3b8b36b86c0bf3d60811d207bddc6c5f35a0301a7426586"}
# 1 Oca 2027 (10): ateş hortumu açılışı, ilk saniye (Bahadır onayı). Önceki:
TEMPLATE_SHA_PRE_1OCA = {"ates": "7e0fd5e2bff134c8be0c2eba4fcca01974e5299e2efd7c7ee2bac65233d3e9b0"}
TEMPLATE_SHA = {
    "ates": "8dcd5d7bd94aa4c0825b599c87f280ec28915696863692ddeaf0611a10e4d473",   # 1 Oca 2027: HIT_ATES + yeni açılış
    "orman": "ba7268325741dabd29e25af2c60d83f70de94555683a13f2f6fbac63aaa9950e",
    "kul": "ead5f8aa0fe1e733ad3e3815b50ad01fd1f5969e2927b21fd56253187b28b4c1",   # 22 Ara (madde 8): odak binası
    "sel": "b9c148335748f9175b2b844727c45ef2a0daeac52da754d6fcae597200efb09d",   # 23 Ara (2. tur): ilk cümle, su iki yerden
    "hortum": "9422e63dc7722a1215a4e74d4a1071836bed717df0e8604ebed745b8c11c31ed",   # 27 Ara (2): h3
    "cadde": "305b4340344cdb371d7cfb2344bdaed837e3b7a4d84a738eb06fa45d67a14a46",
    "yy": "c00a8b6ce50691cfa8edf45a91935d0f72592f4dfd46b99973203a54f2593447",
    "heyelan": "47958c4b119e0c5cb8a36af0d9b8ab5e06531e3820650fe2a5c1b4c3bfade74a",
    "dalga": "d82c29ea1eca3694e0aa86de9ed2dc6ade4516cb2ab70bc2e5abf4bb0a17fcb8",
    "bomba": "d85b023acd5d6cf4cc58d44fc299874900e210bf01cb6929c5499e270c41858d",
    "meteor": "d1750ba820019df812d00441250b8ee5fe554debd463273ca0ae211bd824db22",   # 17 Ara
    "dolu": "e4ed3e1d27f5256d6327d1b61d44a50a0617213978d0a2edafd3a3cd0c30d7a5",   # 22 Ara (madde 10)
    # 22 Ara (3. tur): 🔥 Ateş hortumu · Yandan geçiş · HAT 2 (aef6aa9 79faa6b4... + açılış konumu, stil, kamera)
    "ates_yandan": "39170931ee2164c2edb07c9bdf958a4ab483b909030f54dde98971b3f16b5e3d",
}
# 17 Ara simge kuralı (Bahadır): ateş hortumu LA/Atina/Lizbon (ABD yarıdan az), heyelan LA + Rio (2), meteor Rio/Sidney/
# LA/Lizbon (Okyanusya). Bu modlarda "en az 3 coğrafya, yarısı ABD" kuralı yerine talimattaki liste geçer.
SIMGE_17ARA_ISTISNA = {"ates": 5, "ates_yandan": 5, "orman": 5, "cadde": 3, "heyelan": 3, "meteor": 4}   # 17 Ara toplu: ates/orman + Vancouver + bush
FOLLOW_PHRASES = ("always in frame", "pans to follow", "eye level", "turns slightly to follow", "camera follows")
ASIA = ("Japan", "Japanese", "Indonesia", "Javanese", "Vietnam", "China", "Chinese", "Korea", "India", "Philippin",
        "Thai", "East Asian")


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class TestFreeze(unittest.TestCase):
    def test_hit_texts_byte_exact(self):
        self.assertEqual({k: _sha(m["hit"]) for k, m in h1.MODES.items()}, HIT_SHA)
        self.assertEqual(h1.HIT_ORMAN, hp.HIT_PROMPTS[es.WILDFIRE]["prompt"])
        self.assertEqual(h1.HIT_KUL, hp.HIT_PROMPTS[es.PYROCLASTIC]["prompt"])
        self.assertEqual(h1.MODES["kul"]["hit"], h1.HIT_KUL_V11)   # 18 Ara: kül tabanı v11 (17 Ara toplu: v8)
        self.assertEqual(h1.MODES["kul"]["hit_eski_18ara"], h1.HIT_KUL_V8)
        self.assertEqual(h1.HIT_HORTUM, hp.HIT_KOPYA_HORTUM_HIT_PROMPT)
        self.assertEqual(h1.HIT_DALGA, hp.dalga24_story("D1", "A1", "F1") + " " + hp.dalga24_tail(True))

    def test_templates_frozen(self):
        """Dondurulmuş cümleler (şablon) değişirse kırmızı."""
        self.assertEqual({k: h1.frozen_hash(k) for k in h1.MODES}, TEMPLATE_SHA)

    def test_template_is_hit_plus_slots(self):
        for mod, m in h1.MODES.items():
            t = h1.template(mod)
            if m.get("slot") == "yok":   # 22 Ara (10): dolu hit kopyası, beat ve kamera yuvası yok (hit birebir)
                self.assertNotIn("{beat}", t)
                self.assertNotIn("{camera}", t)
                continue
            self.assertEqual(t.count("{beat}"), 1, mod)
            # 10 Ara: kamera yuvası; orman'da coğrafya yuvası kamera cümlesinin içinde
            self.assertEqual(t.count("{camera}"), 1, mod)
            self.assertTrue("{geo}" in t or all("{geo}" in c for c in m["cameras"].values()), mod)
            # hit'in yuva dışı her parçası şablonda aynen
            for old, new, why in m["replacements"]:
                self.assertTrue(why, mod)
                if old not in new:   # 16 Ara: ekleme tipi değişiklik (stil satırı eskinin önüne eklenir)
                    self.assertNotIn(old, t, mod)
            for s in h1.frozen_sentences(mod):
                self.assertIn(s, t)

    def test_every_output_contains_frozen_sentences(self):
        for mod in h1.MODES:
            fs = h1.frozen_sentences(mod)
            self.assertGreaterEqual(len(fs), 5, mod)
            for key, p in h1.combos(mod):
                # 16 Ara (3): kameraya uyan konum ifadesi; 17 Ara gece: göz hizasında yüksek kamera cümlesi beklenmez
                for s in h1.expected_frozen(mod, *key):
                    self.assertIn(s, p, (mod, key))
                if not key[3].startswith("G"):
                    for s in h1.frozen_sentences(mod, key[0]):   # 24 Ara: Sydney'in kendi cümleleri
                        self.assertIn(h1.beat_for_camera(mod, s, key[3]), p, mod)

    def test_hit_beat_is_in_pool(self):
        for mod, m in h1.MODES.items():
            if m.get("slot") == "yok":   # 22 Ara (10): dolu hit kopyası, beat yuvası yok
                continue
            # 17 Ara gece: ateşte yuva artık orta+final; hit ortasının havuzda kaldığı eski değişiklik setinden bakılır
            # 22 Ara (3. tur): yandan geçiş ateş hortumunun aef6aa9 kopyası, aynı eski değişiklik setinden bakılır
            reps = (h1.MODES["ates"]["replacements_17ara"] if mod in ("ates", "ates_yandan") else m["replacements"])
            beat_old = [old for old, new, _ in reps if new == "{beat}"][0]
            texts = [b["text"] for b in m["beats"].values()]
            if mod == "kul":   # 17 Ara toplu: v8 ortası M_DIREK'in eski hâli (havuzda kısa hâli, madde 6 sığma)
                self.assertEqual(m["beats"]["M_DIREK"]["text_eski_17ara_toplu"], beat_old)
            elif mod == "heyelan":   # 5c: "parked vehicles" -> "a parked {vehicle}"; Aşama 3: "Seven villagers"
                self.assertIn(beat_old.replace("parked vehicles", "a parked {vehicle}").replace(
                    "Villagers", "Seven villagers"), texts)
            else:
                self.assertIn(beat_old, texts, mod)


class TestLimitsAndGates(unittest.TestCase):
    def test_limits(self):
        """10 Ara: aktif modların aktif (coğrafya, beat, araç, kamera) birleşimleri; sığmayan birleşim seçilmez
        (h1.fits). yy pasif (MODES_PASIF): simge + yakın insan satırıyla sığmıyor."""
        longest = (0, 0)
        for mod in h1.active_modes():
            self.assertTrue(list(h1.combos(mod)), mod)
            for key, p in h1.combos(mod):
                self.assertLessEqual(len(p.split()), 230, (mod, key))
                self.assertLessEqual(len(p), 1400, (mod, key))
                longest = max(longest, (len(p.split()), len(p)))
        self.assertLessEqual(longest[0], 230)

    def test_camera_never_follows(self):
        for mod in h1.MODES:
            t = h1.template(mod).lower()
            for ph in FOLLOW_PHRASES:
                self.assertNotIn(ph, t, (mod, ph))
        for mod in ("orman", "sel", "hortum", "cadde", "heyelan", "dalga"):
            self.assertIn(h1.NEVER_FOLLOWS, h1.template(mod), mod)

    def test_active_beats_pass_gates(self):
        for mod, m in h1.MODES.items():
            self.assertTrue(h1.active_beats(mod), mod)
            for b in h1.active_beats(mod):
                self.assertEqual(h1.beat_lint(mod, b), [], (mod, b))
                self.assertTrue(m["beats"][b]["kanit"], (mod, b))
            for _, p in h1.combos(mod):
                self.assertEqual(h1.lint(mod, p), [], mod)

    def test_banned_verbs(self):
        for bad in ("rolls over", "tips onto", "crashes into", "slides", "tossed", "shoves", "shoved",
                    "crashing into"):
            self.assertTrue(h1.YASAK_FIIL_RX.search(f"The car {bad} the wall."), bad)
        for ok in ("crashes across", "crashes onto", "lifts it"):
            self.assertIsNone(h1.YASAK_FIIL_RX.search(f"The car {ok} the wall."), ok)

    def test_inactive_reasons(self):
        """Kanıtlı ama pasif beat'ler kapıya takılanlar; kanıtsız pasifler Hat 2 adayı."""
        self.assertFalse(h1.MODES["ates"]["beats_eski_22ara3"]["M_HIT"]["active"])   # 22 Ara (4. tur): eski havuz kayıt
        self.assertEqual(list(h1.MODES["ates"]["beats"]), ["HIT"])   # 22 Ara (4. tur): HIT_ATES birebir, havuz yok
        self.assertFalse(h1.MODES["hortum"]["beats"]["M_HIT"]["active"])
        for mod, m in h1.MODES.items():
            for b in h1.hat2_candidates(mod):
                v = m["beats"][b]
                self.assertTrue(v["kanit"] is None or "PASİF" in v["kanit"], (mod, b))

    def test_gate_exceptions_9ara3(self):
        """9 Ara (3), Bahadır: hit'in kanıtlı finalleri kapıya takılsa da aktif; istisna yalnız birebir cümle."""
        orman_fhit = ("The advancing fire consumes an entire line of trees, their tops exploding into fiery embers, "
                      "rising into the swirling sky.")
        sel_fhit = "The surge lifts the parked cars and carries them down the street, crashing into each other."
        sel_f3 = "The surge tips a large box truck onto its side and pushes it along the street."
        want = {("orman", "F_HIT"): orman_fhit, ("sel", "F_HIT"): sel_fhit, ("sel", "F3"): sel_f3}
        heyelan_ek = ("The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like "
                      "waves or white foam.")   # 10 Ara: Bahadır'ın birebir MOD_EK cümlesi ("slow-rolling" çamur sıfatı)
        # 22 Ara (4. tur): HIT_ATES birebir, hit ortasının "shoved" cümlesi yalnız birebir hâliyle
        ates_mhit = "The pickup truck is shoved sideways as the huge base of the fire tornado sweeps past right behind it."
        self.assertIn(ates_mhit, h1.HIT_ATES)
        self.assertEqual(h1.KAPI_ISTISNALARI, {"orman": (orman_fhit,), "sel": (sel_fhit, sel_f3),
                                               "heyelan": (heyelan_ek,), "ates": (ates_mhit,),
                                               "kul": (h1.SEATTLE_BULUT,)})   # 1 Oca 2027: Seattle açılışı
        for (mod, b), text in want.items():
            v = h1.MODES[mod]["beats"][b]
            self.assertEqual(v["text"], text, (mod, b))            # metin birebir (dokunulmadı)
            self.assertEqual(v["active"], (mod, b) != ("sel", "F3"), (mod, b))   # 23 Ara: sel yalnız hit finali
            self.assertEqual(h1.beat_lint(mod, b), [], (mod, b))
            # istisna olmasaydı kapıya takılırdı
            raw = [x.group(0) for x in h1.YASAK_FIIL_RX.finditer(text)] + [x.group(0) for x in h1.BOOM_RX.finditer(text)]
            self.assertTrue(raw, (mod, b))
        # havuzlar
        self.assertEqual(h1.active_beats("orman"), ["F_HIT", "F_CATI"])
        self.assertEqual(h1.active_beats("sel"), ["F_HIT"])   # 23 Ara: 0-15 sn hit birebir
        self.assertEqual(h1.BEAT_BLOCK, 1)
        # tam prompt kapıdan geçer
        for mod, b in want:
            for g in h1.geos(mod):
                self.assertEqual(h1.lint(mod, h1.prompt(mod, g, b)), [], (mod, g, b))
        # aynı kelimeler başka metinde: kapı hâlâ hata verir
        g = h1.geos("sel")[0]
        p = h1.prompt("sel", g, "F2")
        self.assertTrue(h1.lint("sel", p + " A bus is crashing into the wall."))
        self.assertTrue(h1.lint("sel", p + " A van tips onto its side."))
        self.assertTrue(h1.lint("sel", sel_fhit.replace("cars", "buses")))       # cümle değişirse istisna yok
        self.assertTrue(h1.lint("sel", sel_fhit + " The bus is crashing into the van."))
        self.assertTrue(h1.lint("orman", sel_fhit))                            # istisna yalnız kendi modunda
        self.assertTrue(h1.lint("ates", sel_f3))
        self.assertEqual(h1.lint("sel", sel_fhit + " " + sel_f3), [])
        with patch.dict(h1.MODES["sel"]["beats"], {"FX": {"text": "The truck is crashing into the van.",
                                                         "active": True, "kanit": "x"}}):
            self.assertTrue(h1.beat_lint("sel", "FX"))
        with patch.dict(h1.MODES["orman"]["beats"], {"FX": {"text": "Their tops exploding into embers.",
                                                           "active": True, "kanit": "x"}}):
            self.assertTrue(h1.beat_lint("orman", "FX"))

    def test_yy_tram_only_in_tram_city(self):
        # 10 Ara: Y5 Zürih pasif (simge yok), tramvaylı Y8 Lizbon (yy Hat 1 modu pasif, metinler duruyor)
        self.assertEqual(h1.active_beats("yy", "Y8"), ["O_TRAM", "O_BUS"])
        for g in h1.geos("yy"):
            if g != "Y8":
                self.assertEqual(h1.active_beats("yy", g), ["O_BUS"])

    def test_hortum_lights_passive(self):
        for _, p in h1.combos("hortum", active_only=False):
            for li in h1.PASIF_ISIKLAR["hortum"]:
                self.assertNotIn(li, p)


class TestGeography(unittest.TestCase):
    def test_regions(self):
        for mod, m in h1.MODES.items():
            rc = h1.region_counts(mod)   # 10 Ara: aktif coğrafyalar
            if mod in SIMGE_17ARA_ISTISNA:
                self.assertEqual(len(h1.geos(mod)), SIMGE_17ARA_ISTISNA[mod], mod)
                self.assertGreaterEqual(rc["ABD"], 1, mod)
            elif mod == "sel":   # 17 Ara toplu: Toronto/Köln/Hamburg/Londra; 18 Ara: Paris + Lizbon pasif -> ABD 4, Avrupa 3
                self.assertEqual((rc["ABD"], rc["Kanada"], rc["Avrupa"], rc["LatAm"]), (4, 1, 3, 1))
            else:
                self.assertGreaterEqual(len(h1.geos(mod)), 3, mod)
                self.assertGreaterEqual(rc["ABD"] * 2, len(h1.geos(mod)), mod)
            self.assertEqual(sum(rc.values()), len(h1.geos(mod)), mod)
            for g in (m["geos"][x] for x in h1.geos(mod)):
                self.assertIn(g["region"], h1.REGIONS)
                for a in ASIA:
                    self.assertNotIn(a, g["text"] + g.get("shops", ""), (mod, a))

    def test_landmark_only_background(self):
        for mod, m in h1.MODES.items():
            for gid in h1.geos(mod):
                g = m["geos"][gid]
                lm = g.get("landmark")
                if m.get("simge_kapali"):   # 22 Ara (4. tur): ateş hortumunda simge kuralı kapalı
                    self.assertEqual(h1.landmark_line(mod, gid), "")
                    self.assertNotIn("untouched", h1.mod_ek(mod, gid))
                    continue
                if g.get("simge_istisna"):   # 17 Ara toplu: Australian bush town, simge gerekmez
                    self.assertFalse(lm, (mod, gid))
                    continue
                self.assertTrue(lm, (mod, gid))   # 10 Ara: her aktif coğrafyada simge yapı zorunlu
                ek = h1.mod_ek(mod, gid)
                if g.get("erupts"):   # 10 Ara (2): simge patlayan volkanın kendisi (Kīlauea, Vezüv), satır yok
                    self.assertNotIn("stays", h1.landmark_line(mod, gid))
                    self.assertNotIn(lm, ek)
                    self.assertIn(lm, g["text"])
                elif g.get("landmark_in_setting"):   # 22 Ara (10): dolu hit'inin simge cümlesi Setting'in kendisi
                    self.assertEqual(h1.landmark_line(mod, gid), "")
                    self.assertIn(lm, g["text"])
                    if gid == h1.SEATTLE:   # 1 Oca 2027: simge odak, finalde yutulur (tests/test_kul_seattle_1oca.py)
                        continue
                    self.assertIn("standing close and large right behind the street", g["text"])
                elif g.get("landmark_line"):   # 10 Ara (2): Washington, Rainier birebir satır
                    self.assertIn(g["landmark_line"], ek)
                    self.assertIn("untouched", g["landmark_line"])
                else:   # 16 Ara (3b): simge yakın ve büyük
                    self.assertIn(f"The {lm} stands close and large right behind the action", ek)
                    self.assertIn("clearly recognizable, standing and untouched.", ek)   # 16 Ara (3b)
                for b in m["beats"].values():
                    self.assertNotIn(lm.lower(), b["text"].lower(), (mod, lm))
                for b in h1.active_beats(mod, gid):
                    # 22 Ara (5): ani selde araç havuzu coğrafyaya göre
                    p = h1.prompt(mod, gid, b, (h1.vehicles(mod, gid) or (None,))[0], (g.get("kamera_menu") or ("K1",))[0])
                    if (mod, gid) == ("kul", h1.SEATTLE):   # 1 Oca 2027: odak simge finalde de geçer
                        self.assertIn(g["text"], p)
                        continue
                    # 10 Ara: simge yalnız setting metninde ve MOD_EK satırında (arka planda), başka yerde yok
                    self.assertIn(g["text"], p, (mod, gid))
                    self.assertNotIn(lm, p.replace(g["text"], "").replace(ek, ""), (mod, gid))

    def test_heyelan_axes(self):
        m = h1.MODES["heyelan"]
        self.assertEqual(h1.vehicles("heyelan"), ("pickup truck", "delivery van", "sedan", "school bus"))
        names = " ".join(g["name"] for g in m["geos"].values())
        for want in ("Colorado", "İsviçre", "Brezilya", "Kolombiya", "Kaliforniya"):
            self.assertIn(want, names)
        # 17 Ara: L9 = pasif L6'nın metni aynen, yalnız Rio istisna satırı (landmark_line) yeni
        self.assertEqual(m["geos"]["L9"]["text"], m["geos"]["L6"]["text"])
        texts = [g["text"] for gid, g in m["geos"].items() if gid != "L6"]
        self.assertEqual(len(set(texts)), len(texts))
        for t in texts:
            self.assertRegex(t, r"(cabins|houses|chalets)")   # ev tipi coğrafyadan
        for _, p in h1.combos("heyelan"):
            self.assertNotIn("shove", p.lower())


class TestScene(unittest.TestCase):
    def setUp(self):
        for v in h1._MEMORY.values():
            v.clear()

    def test_build_and_issues(self):
        for mod in h1.active_modes():   # 10 Ara: yy pasif
            sc = h1.build_scene(mod, rng=random.Random(3))
            info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
            self.assertEqual(h1.issues(sc["structure"], info), [], mod)
            # 17 Ara gece: göz hizası kamerada ilk dondurulmuş cümle prompt'ta olmayabilir; bulunanı boz
            s0 = [s for s in h1.frozen_sentences(mod) if s in info["prompt"]][0]
            bad = dict(info, prompt=info["prompt"].replace(s0, "X."))
            self.assertTrue(h1.issues(sc["structure"], bad), mod)
            self.assertIn(h1.hat_label(mod), sc["structure"]["hat1"]["lines"])   # 22 Ara (3. tur): yandan geçiş HAT 2

    def test_repeat_prevention(self):
        hist = [{"cografya": "A1", "beat": "M_AGAC", "arac": None}, {"cografya": "A2", "beat": "M_AGAC", "arac": None}]
        for s in range(30):
            ax = h1.pick("ates", hist, random.Random(s))
            self.assertNotIn(ax["geo"], ("A1", "A2"))
        ax = h1.pick("ates", hist, random.Random(1), geo="A1")
        self.assertEqual(ax["geo"], "A1")

    def test_generate_creative_prompts(self):
        import core.prompt_generator as pg
        from core.creative_pipeline import submit_issues
        for mod in h1.active_modes():   # 10 Ara: yy pasif
            m = h1.MODES[mod]
            random.seed(5)
            with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT"))):
                d = asyncio.run(pg.generate_creative_prompts({"domain": m["domain"], "event": m["event"], "hat1": mod,
                                                              "hat1_geo": h1.geos(mod)[0],
                                                              "used_combos": [], "recent_topics": []}))
            sc = d["scenes"][0]
            self.assertEqual(submit_issues(d["structure"], {"prompt": sc["prompt"], "story": sc["story"],
                                                            "style_suffix": sc["style_suffix"]}), [])
            self.assertEqual(pg.event_fidelity_issues(m["event"], sc["story"]), [], mod)
            self.assertIn(f'"mod":"hat1_{mod}"', d["axes_json"])


class TestMarinaKanit(unittest.TestCase):
    def test_22kas_marked(self):
        import core.marina_axes as ma
        k = ma.KANITLANMIS_22KAS
        self.assertEqual((k["kamera"], k["acilis"], k["orta"], k["final"]), (ma.SEED[0]["kamera"], ma.SEED[0]["acilis"],
                                                                         ma.SEED[0]["orta"], ma.SEED[0]["final"]))
        self.assertTrue(ma.kanitlanmis("orta", "Y1"))
        self.assertFalse(ma.kanitlanmis("orta", "Y2"))


class TestBot(unittest.TestCase):
    def test_flow(self):
        import bot
        from test_tur29_infra import _context, _update
        ctx = _context()
        upd = _update(data="uret:h1m:h1l")
        asyncio.run(bot.on_callback(upd, ctx))
        kb = upd.callback_query.edit_message_text.await_args.kwargs["reply_markup"]
        cbs = [b.callback_data for r in kb.inline_keyboard for b in r]
        self.assertEqual(cbs[:2], [f"uret:h1g:h1l:L{i}" for i in (8, 9)])   # 17 Ara: L8 LA Griffith + L9 Rio
        self.assertIn("uret:h1g:h1l:r", cbs)
        upd = _update(data="uret:h1g:h1l:L9")
        # 16 Ara (Aşama 5): kamera menüsü; "✓ son" Notion'dan okunur (testte ağ yok, taklit)
        with patch.object(bot, "hat1_last_camera", AsyncMock(return_value="K4")):
            asyncio.run(bot.on_callback(upd, ctx))
        text = upd.callback_query.edit_message_text.await_args.args[0]
        self.assertIn("HAT 1", text)
        self.assertIn("L9 Rio yamaç mahallesi", text)   # 17 Ara (16 Ara: L5 İsviçre, pasif)
        kb = upd.callback_query.edit_message_text.await_args.kwargs["reply_markup"]
        labels = [b.text for r in kb.inline_keyboard for b in r]
        self.assertIn(f"Balkon {bot.HAT1_CAM_LAST}", labels)
        self.assertEqual(sum(bot.HAT1_CAM_LAST in t for t in labels), 1)
        upd = _update(data="uret:h1ok:h1l:L9")
        runner = AsyncMock(return_value={"success": False, "reason": "cancelled"})
        with patch.object(bot.pipeline, "run_pipeline", runner), patch.object(bot, "_production_lock", asyncio.Lock()):
            asyncio.run(bot.on_callback(upd, ctx))
        kw = runner.await_args.kwargs
        self.assertEqual((kw["hat1"], kw["hat1_geo"], kw["event"]),
                         ("heyelan", "L9", "Mud and debris torrent tears through a hillside village"))
        for bad in ("uret:h1m", "uret:h1m:zz", "uret:h1g:h1l:Q9", "uret:h1ok:h1l", "uret:h1g:h1l:L3",
                    "uret:h1g:h1l:L5", "uret:h1m:h1y"):   # 10 Ara: pasif coğrafya ve pasif yy Hat 1; 17 Ara L5
            upd = _update(data=bad)
            asyncio.run(bot.on_callback(upd, ctx))
            self.assertIn("Geçersiz", upd.callback_query.edit_message_text.await_args.args[0])

    def test_buttons_in_category_menus(self):
        import bot
        # 16 Ara: volcano_disasters + h1b (volkan bombası)
        want = {"fire_disasters": ["h1a", "h1o"], "volcano_disasters": ["h1k", "h1b"], "landslide_disasters": ["h1l"],
                "urban_city_disasters": ["h1s", "h1w"], "coastal_tornado_landfall": ["h1h", "h1c"]}
        for dom, codes in want.items():
            kb = bot.event_keyboard(bot.DOMAIN_KEYS.index(dom))
            got = [b.callback_data.split(":")[-1] for r in kb.inline_keyboard for b in r if ":h1m:" in b.callback_data]
            self.assertEqual(got, codes, dom)
            for r in kb.inline_keyboard:
                for b in r:
                    self.assertLessEqual(len(b.callback_data.encode()), 64)
        cbs = [b.callback_data for r in bot.yer_yarilmasi_event_keyboard().inline_keyboard for b in r]
        self.assertNotIn("uret:h1m:h1y", cbs)   # 10 Ara: yy Hat 1 pasif
        self.assertIn("uret:yye", cbs)   # eski yer yarılması akışı menüde aynen


if __name__ == "__main__":
    unittest.main()
