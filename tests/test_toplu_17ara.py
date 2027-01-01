"""17 Ara 2026 BÜYÜK TOPLU DÜZELTME. GPT / Kie / Notion çağrısı yok (her şey kod hikâyesi + mock).

Madde 1: DOLU SAHNE kapısı bütün aktif modlarda (6+ koşan kişi, küçültücü ifade yok, kara sahnesinde araç, ilk
cümlede temas, kamera-sahne çelişkisi yok); 20 denemede bulamazsa "❌ Dolu sahne şartı sağlanamadı: <mod>".
Madde 2: yer yarılması trafik cümlesi, O_BUS / tramvay / F1 pasif, O_COKUS göz hizasında yok.
Madde 3: kül bulutu Hat 1 tabanı 25 Kas v8; "barely visible" / "middle or far" yok.
Madde 4: falez yeni açılış + beş farklı tekne + gerçek su; "twelve" yok.
Madde 5: yeni coğrafyalar menüde. Madde 6: hepsi 230 kelime / 1400 karakter içinde."""
import asyncio
import os
import sys
import unittest
from unittest.mock import AsyncMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.dolu_sahne as ds   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hat2 as h2   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
import core.yy_v9 as y   # noqa: E402

BEKLENEN_MODLAR = {"hat1:ates", "hat1:orman", "hat1:kul", "hat1:sel", "hat1:hortum", "hat1:cadde", "hat1:heyelan",
                   "hat1:dalga", "hat1:bomba", "hat1:meteor", "yeni:nehir_kopru", "yeni:falez", "yer_yarilmasi",
                   "baraj", "ates_tahliye:mahalle", "ates_tahliye:heli", "dalga24", "hat2:dolu_supercell"}
KUCULTUCU = ("barely visible", "far distance", "middle or far distance", "tiny figures")
_CACHE = {}


def _views() -> dict:
    if not _CACHE:
        for v in ds.all_views():
            _CACHE[v["key"]] = list(v["prompts"]())
    return _CACHE


def _bozuk(text: str, ifade: str) -> str:
    """Açılıştan sonra küçültücü bir cümle ekler (kamera cümlesine dokunmadan)."""
    i = text.index(". ") + 2
    return text[:i] + f"Eight people, {ifade}, sprint away at full speed. " + text[i:]


class TestKapiHerModda(unittest.TestCase):
    def test_all_active_modes_covered(self):
        self.assertTrue(BEKLENEN_MODLAR <= set(_views()), BEKLENEN_MODLAR - set(_views()))

    def test_every_offered_combo_passes(self):
        for key, items in _views().items():
            self.assertTrue(items, key)
            for k, p in items:
                self.assertEqual(ds.issues(p, key), [], (key, k))

    def test_limits(self):
        for key, items in _views().items():
            for k, p in items:
                self.assertLessEqual(len(p.split()), 230, (key, k))
                self.assertLessEqual(len(p), 1400, (key, k))

    def test_shrinking_phrase_blocked_in_every_mode(self):
        for key, items in _views().items():
            for ifade in KUCULTUCU:
                bad = _bozuk(items[0][1], ifade)
                self.assertTrue(any(x.startswith("dolu sahne (a)") for x in ds.issues(bad, key)), (key, ifade))

    def test_no_shrinking_phrase_in_any_offered_prompt(self):
        for key, items in _views().items():
            for k, p in items:
                if key == "hat1:heyelan" and k[0] == "L10":   # 26 Ara (Bahadır): Amalfi 11 Ara hit'i birebir, bayt kilitli
                    self.assertTrue(h1.amalfi_birebir(p), k)
                    continue
                low = ds.scene_text(p).lower()
                for ifade in KUCULTUCU:
                    self.assertNotIn(ifade, low, key)

    def test_people_count_rule(self):
        self.assertEqual(ds.people_count("Five people watch while six others run."), 11)
        txt = "In the very first frame a car slams into a wall. Three people run at full speed past parked cars."
        self.assertTrue(any("(a)" in x for x in ds.issues(txt, "hat1:orman")))   # 23 Ara: sel muaf (hit birebir)

    def test_vehicle_and_floating_rules(self):
        txt = ("In the very first frame the flood slams into the street. Eight people sprint at full speed toward "
               "the camera.")
        self.assertTrue(any("(b)" in x for x in ds.issues(txt, "hat1:sel")))
        sea = ("In the very first frame the wave slams into the harbor. Eight people sprint at full speed. "
               "Cars float on the surface of the bay.")
        self.assertTrue(any("(b)" in x for x in ds.issues(sea, "hat1:dalga")))

    def test_camera_scene_conflicts(self):
        gas = ks.EYE_CAMERAS["G1"]
        sq = ("In the very first frame the cloud slams into the town square, cars parked around it. Eight people "
              f"sprint at full speed. {gas}")
        self.assertTrue(any("(d)" in x for x in ds.issues(sq, "hat1:ates")))
        eye = ks.EYE_CAMERAS["G2"]
        col = ("In the very first frame the fissure tears across the street, cars stopped at the lights. Eight people "
               f"sprint at full speed. The near-side road drops a full storey. {eye}")
        self.assertTrue(any("(d)" in x for x in ds.issues(col, "yer_yarilmasi")))


class TestYenidenSecim(unittest.TestCase):
    CFG = {"hat1": "kul"}

    def _good(self):
        return _views()["hat1:kul"][0][1]

    def test_retry_until_pass(self):
        bad = {"scenes": [{"prompt": _bozuk(self._good(), "barely visible")}]}
        good = {"scenes": [{"prompt": self._good()}]}
        m = AsyncMock(side_effect=[bad, bad, good])
        with patch.object(pg, "_generate_creative_prompts_once", m):
            out = asyncio.run(pg.generate_creative_prompts(dict(self.CFG)))
        self.assertIs(out, good)
        self.assertEqual(m.await_count, 3)

    def test_gives_up_after_20(self):
        bad = {"scenes": [{"prompt": _bozuk(self._good(), "tiny figures")}]}
        m = AsyncMock(return_value=bad)
        with patch.object(pg, "_generate_creative_prompts_once", m):
            with self.assertRaises(ds.DoluSahneError) as cm:
                asyncio.run(pg.generate_creative_prompts(dict(self.CFG)))
        self.assertEqual(m.await_count, ds.MAX_TRIES)
        self.assertEqual(ds.MAX_TRIES, 20)
        self.assertEqual(str(cm.exception), "❌ Dolu sahne şartı sağlanamadı: hat1:kul")

    def test_telegram_message(self):
        txt = bot.stop_text("prompt kurma", "❌ Dolu sahne şartı sağlanamadı: hat1:kul")
        self.assertEqual(txt.splitlines()[0], "❌ Dolu sahne şartı sağlanamadı: hat1:kul")
        self.assertIn("Kredi harcanmadı.", txt)
        self.assertEqual(bot._REASON_STAGES["dolu_sahne"], "prompt kurma")

    def test_gpt_line_and_saved_prompt_not_gated(self):
        self.assertIsNone(ds.view_key_of({}))
        self.assertIsNone(ds.view_key_of({"hat1": "kul", "kayitli": "x"}))
        self.assertEqual(ds.view_key_of({"hat2": "dolu_supercell"}), "hat2:dolu_supercell")
        self.assertEqual(ds.view_key_of({"yeni_kategori": "falez"}), "yeni:falez")


class TestYerYarilmasi(unittest.TestCase):
    def test_traffic_and_passives(self):
        bus = hp.YER_YARILMASI_V6_MIDS["O_BUS"]
        tram = hp.YER_YARILMASI_V6_TRAM_MIDS["O_TRAM"]
        corner = hp._YY7["finals"]["F1"].split("{taraf}")[0]
        items = _views()["yer_yarilmasi"]
        self.assertGreater(len(items), 1000)
        for k, p in items:
            # 2 Oca 2027: trafik açılışın ikinci cümlesinde (22 Ara'da "stopped traffic and drivers fleeing")
            self.assertIn("Cars and taxis stand stopped along both edges", p)
            self.assertNotIn(bus, p)
            self.assertNotIn(tram, p)
            self.assertNotIn(corner, p)
            self.assertNotIn("O_BUS", k)
            self.assertNotIn("O_TRAM", k)
            self.assertNotEqual(k[4], "F1")
            self.assertNotEqual(k[3], "O_COKUS", k)   # 2 Oca 2027: her kamerada pasif

    def test_code_kept(self):
        self.assertIn("O_BUS", y.MIDS_PASIF)
        self.assertIn("O_TRAM", y.MIDS_PASIF)
        self.assertIn("F1", y.FINALS_PASIF)
        self.assertIn("F1", hp._YY7["finals"])


class TestKulV8(unittest.TestCase):
    def test_v8_base(self):
        # 18 Ara: kül tabanı v11 Ekvador (tests/test_18ara.py); v8 tabanı kayıtta aynen durur
        items = _views()["hat1:kul"]
        for _, p in items:
            self.assertNotIn("barely visible", p)
            self.assertNotIn("middle or far", p)
        self.assertEqual(h1.MODES["kul"]["hit_eski_18ara"], h1.HIT_KUL_V8)
        self.assertEqual(h1.MODES["kul"]["replacements_eski_18ara"], h1.KUL_V8_REPLACEMENTS)
        self.assertEqual(h1.KUL_V8_NOTION, "423d048d-625e-8142-b7b3-cde352e7d030")   # 25 Kas v8 Guatemala

    def test_geos_and_cameras_unchanged(self):
        self.assertEqual(sorted({k[0] for k, _ in _views()["hat1:kul"]}), sorted(h1.fitting_geos("kul")))


class TestFalez(unittest.TestCase):
    def test_new_texts(self):
        for _, p in _views()["yeni:falez"]:
            self.assertNotIn("twelve tourist boats", p.lower())
            self.assertNotIn("each carrying eight people", p)
            self.assertIn("already breaking away", p)   # 22 Ara (4c): ilk cümle talimattan birebir
            self.assertIn("five different boats", p.lower())
            self.assertIn("never spiky", p)
            self.assertNotIn("no giant splashes", p)

    def test_new_geos(self):
        geos = yk.MODES["falez"]["geos"]
        self.assertIn("Twelve Apostles", geos["G8"]["button"])
        self.assertIn("Lake Powell", geos["G9"]["button"])
        self.assertTrue({"G8", "G9"} <= {k[-1] for k, _ in _views()["yeni:falez"]} | set(geos))


class TestYeniCografyalar(unittest.TestCase):
    def test_menus(self):
        self.assertTrue({"S13", "S14", "S15", "S16"} <= set(h1.fitting_geos("sel")))
        self.assertTrue({"O14", "O15"} <= set(h1.fitting_geos("orman")))
        self.assertTrue({"A24", "A25"} <= set(h1.fitting_geos("ates")))
        self.assertIn("D12", h1.fitting_geos("dalga"))
        self.assertIn("G5", h2.GEOS)
        self.assertIn("Calgary", h2.GEOS["G5"]["button"])
        self.assertIn("G12", yk.MODES["nehir_kopru"]["geos"])
        kb = bot.hat1_geo_keyboard("sel")
        labels = [b.text for row in kb.inline_keyboard for b in row]
        self.assertIn("🇬🇧 Londra", labels)

    def test_new_geos_in_offered_combos(self):
        v = _views()
        self.assertTrue({"S13", "S14", "S15", "S16"} <= {k[0] for k, _ in v["hat1:sel"]})
        self.assertIn("G5", {k[0] for k, _ in v["hat2:dolu_supercell"]})


class TestDalga24(unittest.TestCase):
    def test_v2_people_numbered_v1_unchanged(self):
        for _, p in _views()["dalga24"]:
            self.assertIn(hp.DALGA24_V2_PEOPLE, p)
        self.assertEqual(hp._DZ["people"],
                         "People watch from the rooftops across the street while others run along the street below.")


if __name__ == "__main__":
    unittest.main()
