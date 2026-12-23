"""16 Ara 2026 ek talimat testleri: /kayitli Notion kalıcılığı (mock, gerçek Notion yok) + iki kameralı modlara 3. yakın
kamera (40 tohum + 360 re-roll'da art arda aynı kamera yok). GPT / Kie / Notion çağrısı yok."""
import json
import os
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402,F401  (event_structure döngüsünü doğru sırayla yükler)
import core.hit_prompts as hp   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
import core.kayitli as kayit   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
import core.yy_v9 as y9   # noqa: E402

SEEDS = range(1, 41)
REROLLS = 9   # tohum başına 9 iptal edilen Onay (re-roll) + 1 tamamlanan üretim: 40 × 9 = 360 re-roll

NEW_CAMS = {
    "yeni:nehir_kopru": ("K5", yk.MODES["nehir_kopru"]["cameras"].get("K5")),
    "yeni:dolu": ("K5", yk.MODES["dolu"]["cameras"].get("K5")),
    "yeni:falez": ("K4", yk.MODES["falez"]["cameras"].get("K4")),
    "kasirga": ("K4", hp.KASIRGA_CAMERAS.get("K4")),
    "yer_yarilmasi": ("K4", y9._SLOT_TEXTS.get("K4")),
}


# 17 Ara (simge kuralı): eski 🆕 dolu ve 🌀 kasırga pasif (menüde ve views()'de yok); kamera metinleri hâlâ sınanır
PASIF_17ARA = {"yeni:dolu", "kasirga"}
ACTIVE_CAMS = {k: v for k, v in NEW_CAMS.items() if k not in PASIF_17ARA}


def _reset():
    from tests.test_birlesik_16ara import _reset as r
    r()


def _build(key: str, records: list, rng):
    """Mod anahtarı -> (kamera, kayıt). Kayıt Notion "Eksenler" ham kaydı biçiminde (tamamlanan üretim)."""
    if key.startswith("yeni:"):
        sc = yk.build_scene(key[5:], records, rng=rng)
        cam = sc["structure"]["yeni_kategori"]["camera"]
    elif key == "kasirga":
        sc = hp.kasirga_build_scene(None, hp.KASIRGA_EVENT, records=records, rng=rng)
        cam = sc["structure"]["kasirga"]["camera"]
    else:
        sc = y9.build_scene(None, hp.YER_YARILMASI_EVENT, records=records, rng=rng)
        cam = sc["structure"]["yer_yarilmasi"]["camera"]
    rec = {"combo_key": sc.get("combo_key") or "", "eksenler": sc["structure"].get("axes_json") or "",
           "prompt": sc["prompt"], "ortam": "", "status": "✅ Tamamlandı", "date": "2026-12-16", "page_id": ""}
    return cam, rec


class TestKumPasif(unittest.TestCase):
    """16 Ara ek (2): kum fırtınası menüden çıktı; kod, metinler ve K5 duruyor."""

    def test_pasif_not_deleted(self):
        self.assertIn("kum_firtinasi", yk.MODES_PASIF)
        self.assertNotIn("kum_firtinasi", yk.active_modes())
        self.assertIsNone(yk.by_code(yk.MODES["kum_firtinasi"]["code"]))
        self.assertNotIn("yeni:kum_firtinasi", [v["key"] for v in ks.views()])
        m = yk.MODES["kum_firtinasi"]
        self.assertTrue(m["cameras"]["K5"].startswith("Handheld footage filmed from a third-floor balcony"))
        self.assertTrue(m["opening"] and m["mids"] and m["finals"] and m["geos"])
        with self.assertRaises(Exception):
            yk.build_scene("kum_firtinasi", [], rng=random.Random(1))

    def test_not_in_menu(self):
        texts = [b.text for row in bot.yeni_mode_keyboard().inline_keyboard for b in row]
        self.assertFalse(any("Kum" in t for t in texts), texts)
        self.assertIn("🔙 Geri", texts)


class TestThirdCamera(unittest.TestCase):
    def test_three_active_cameras_and_texts(self):
        views = {v["key"]: v for v in ks.views()}
        for key, (k, text) in NEW_CAMS.items():
            with self.subTest(mod=key):
                self.assertTrue(text, f"{key}: yeni kamera yok")
                if key in PASIF_17ARA:
                    self.assertNotIn(key, views)
                    self.assertFalse(ks.camera_issues(text), text)
                    continue
                self.assertGreaterEqual(len(views[key]["cameras"]), 3)
                self.assertIn(k, views[key]["cameras"])
                self.assertFalse(ks.camera_issues(text), text)
                self.assertNotRegex(text, r"(?i)second floor|second-floor|ground level|eye level|further back")
                self.assertRegex(text, r"(?i)right beside|directly across")   # yakın konum

    def test_no_other_view_changed_camera_count(self):
        """Kapsam dışı modlarda kamera listesi aynen (Hat 1: 4, baraj 3, ateş tahliye 4, dalga24 3, yağmur bombası 3)."""
        expect = {"baraj": 3, "dalga24": 3, "yeni:yagmur_bombasi": 3, "ates_tahliye:mahalle": 4, "ates_tahliye:heli": 4}
        for v in ks.views():   # 17 Ara gece: göz hizası kameralar (G1-G5) sayılmaz, yüksekler aynen
            high = [k for k in v["cameras"] if not ks.is_eye(k)]
            if v.get("tek_kamera"):   # 22 Ara (10): dolu hit kopyası tek kamera (hit'teki gibi, talimat)
                self.assertEqual(len(high), 1, v["key"])
            elif v["key"].startswith("hat1:"):
                self.assertEqual(len(high), 4, v["key"])
            elif v["key"] in expect:
                self.assertEqual(len(high), expect[v["key"]], v["key"])
            else:
                self.assertIn(v["key"], NEW_CAMS)

    def test_new_camera_fits_every_geo(self):
        for key in ACTIVE_CAMS:
            v = next(x for x in ks.views() if x["key"] == key)
            k = NEW_CAMS[key][0]
            text_of = v["cameras"][k]
            prompts = v["prompts"]()
            for g in v["geos"]:
                with self.subTest(mod=key, geo=g):
                    self.assertTrue(any(text_of(g) in p for _, p in prompts), f"{key} {g}: {k} hiç sığmıyor")

    def test_40_seeds_360_rerolls_no_consecutive_camera(self):
        for key in ACTIVE_CAMS:
            with self.subTest(mod=key):
                _reset()
                records: list = []
                seq, done = [], []
                n_reroll = 0
                for s in SEEDS:
                    rng = random.Random(7000 + s)
                    for _ in range(REROLLS):   # iptal edilen Onay: geçmişe yazılmaz, kamerası re-roll'da elenir
                        cam, _rec = _build(key, records, rng)
                        seq.append(cam)
                        n_reroll += 1
                    cam, rec = _build(key, records, rng)   # tamamlanan üretim
                    seq.append(cam)
                    done.append(cam)
                    records.append(rec)
                self.assertEqual(n_reroll, 360)
                rep = [i for i in range(1, len(seq)) if seq[i] == seq[i - 1]]
                if key == "yeni:nehir_kopru":
                    # 23 Ara (6. tur): menüde 2 kamera kaldı; re-roll kamerası ile son üretimin kamerası birlikte
                    # elenemez, ks.camera_pool'daki yazılı kural geçerli: son ÜRETİMİN kamerası hiç tekrar etmez
                    n = REROLLS + 1
                    for i, cam in enumerate(seq[n:], start=n):
                        self.assertNotEqual(cam, done[i // n - 1], (key, i))
                else:
                    self.assertEqual(rep, [], f"{key}: art arda aynı kamera {len(rep)} kez")
                rep_done = [i for i in range(1, len(done)) if done[i] == done[i - 1]]
                self.assertEqual(rep_done, [], f"{key}: tamamlanan üretimlerde art arda aynı kamera")
                self.assertEqual(set(seq), set(yk.menu_cameras(key[5:])) if key == "yeni:nehir_kopru" else
                                 set(next(v for v in ks.views() if v["key"] == key)["cameras"]))


class FakeNotion:
    """Notion API taklidi (gerçek ağ yok): sayfa oluşturma, sorgu, okuma, gövde, güncelleme."""

    def __init__(self, fail: bool = False):
        self.fail = fail
        self.pages: dict[str, dict] = {}
        self.calls: list[tuple] = []

    def __call__(self, method, url, **kw):
        self.calls.append((method, url, kw.get("json")))
        if self.fail:
            raise RuntimeError("Notion API hatası: 503")
        if method == "POST" and url.endswith("/pages"):
            body = kw["json"]
            pid = f"{len(self.pages) + 1:032x}"
            props = {}
            for name, v in body["properties"].items():
                kind = next(iter(v))
                val = v[kind]
                if kind in ("title", "rich_text"):
                    val = [{"plain_text": x["text"]["content"]} for x in val]
                props[name] = {"type": kind, kind: val}
            self.pages[pid] = {"id": pid, "properties": props, "children": body.get("children", []),
                               "parent": body["parent"]}
            return {"id": f"{pid[:8]}-{pid[8:12]}-{pid[12:16]}-{pid[16:20]}-{pid[20:]}"}
        if method == "POST" and url.endswith("/query"):
            rows = sorted(self.pages.values(), key=lambda p: p["properties"]["Tarih"]["date"]["start"], reverse=True)
            return {"results": rows[:kw["json"]["page_size"]]}
        if method == "GET" and "/blocks/" in url:
            pid = url.split("/blocks/")[1].split("/")[0]
            out = []
            for b in self.pages[pid]["children"]:
                rt = [{"plain_text": x["text"]["content"]} for x in b["paragraph"]["rich_text"]]
                out.append({"type": "paragraph", "paragraph": {"rich_text": rt}})
            return {"results": out}
        if method == "GET" and "/pages/" in url:
            return self.pages[url.rsplit("/", 1)[1]]
        if method == "PATCH" and "/pages/" in url:
            pid = url.rsplit("/", 1)[1]
            for name, v in kw["json"]["properties"].items():
                kind = next(iter(v))
                self.pages[pid]["properties"][name] = {"type": kind, kind: v[kind]}
            return {"id": pid}
        raise AssertionError(f"beklenmeyen Notion çağrısı {method} {url}")


def _scene():
    import core.hat1 as h1
    _reset()
    sc = h1.build_scene("sel", [], rng=random.Random(5))
    info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
    return sc, info


class TestKayitliNotion(unittest.TestCase):
    def setUp(self):
        kayit._CACHE.clear()

    def tearDown(self):
        kayit._CACHE.clear()

    def test_tests_never_reach_real_notion(self):
        self.assertFalse(kayit.notion_on())   # unittest altında, yamalanmamış: kapalı
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"KAYITLI_PROMPT_PATH": os.path.join(d, "k.json")}), \
                patch("infrastructure.notion_logger.requests.request", side_effect=AssertionError("ağ")):
            sc, info = _scene()
            rid = kayit.save(info, sc["structure"], kayit.NEDEN_ELLE)
            self.assertTrue(kayit.is_local(rid))

    def test_save_fields_and_verbatim_reonay(self):
        fake = FakeNotion()
        with patch.object(kayit, "_notion", fake):
            sc, info = _scene()
            rid = kayit.save(info, sc["structure"], kayit.NEDEN_ELLE, event=sc["event"], domain=sc["domain"],
                             page_id="abc")
            self.assertTrue(kayit.is_notion_id(rid))
            page = fake.pages[rid]
            self.assertEqual(page["parent"], {"database_id": kayit.NOTION_DB_ID})
            props = page["properties"]
            prompt = "".join(x["plain_text"] for x in props["Prompt"]["rich_text"])
            self.assertEqual(prompt, sc["prompt"])   # kelimesi kelimesine
            self.assertEqual(props["Mod"]["select"]["name"], "hat1_sel")
            self.assertEqual(props["Kaynak"]["select"]["name"], "💾 Kaydet")
            self.assertFalse(props["Kullanıldı"]["checkbox"])
            title = props["Başlık"]["title"][0]["plain_text"]
            self.assertRegex(title, r"^hat1_sel · \S.* · \d\d\.\d\d \d\d:\d\d$")
            self.assertTrue(props["Coğrafya"]["rich_text"] and props["Kamera"]["rich_text"])
            self.assertTrue(props["Tarih"]["date"]["start"])
            # ikinci basış ikinci kayıt açmaz
            self.assertEqual(kayit.save(info, sc["structure"], kayit.NEDEN_ELLE), rid)
            self.assertEqual(len(fake.pages), 1)
            # yeni süreç gibi: önbellek boş, Notion'dan okunur
            kayit._CACHE.clear()
            lst = kayit.recent()
            self.assertEqual([r["id"] for r in lst], [rid])
            self.assertIn("hat1_sel", kayit.label(lst[0]))
            back = kayit.build_scene(rid)
            self.assertEqual(back["prompt"], sc["prompt"])
            self.assertEqual(back["story"], sc["story"])
            self.assertEqual(back["style_suffix"], sc["style_suffix"])
            from core.creative_pipeline import submit_issues
            binfo = {"prompt": back["prompt"], "story": back["story"], "style_suffix": back["style_suffix"]}
            self.assertEqual(submit_issues(back["structure"], binfo), [])
            self.assertTrue(kayit.mark_used(rid))
            self.assertTrue(fake.pages[rid]["properties"]["Kullanıldı"]["checkbox"])
            self.assertIn("✓ kullanıldı", kayit.label(kayit.get(rid)))

    def test_kaynak_mapping(self):
        fake = FakeNotion()
        with patch.object(kayit, "_notion", fake):
            for i, (reason, want) in enumerate([(kayit.NEDEN_RET, "Kie hatası"), (kayit.NEDEN_HATA, "Kie hatası"),
                                                (kayit.NEDEN_ZAMAN, "Zaman aşımı")]):
                rid = kayit.save({"prompt": f"p{i}"}, None, reason)
                self.assertEqual(fake.pages[rid]["properties"]["Kaynak"]["select"]["name"], want)

    def test_notion_failure_falls_back_to_local_with_warning(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"KAYITLI_PROMPT_PATH": os.path.join(d, "k.json")}), \
                patch.object(kayit, "_notion", FakeNotion(fail=True)):
            sc, info = _scene()
            rid = kayit.save(info, sc["structure"], kayit.NEDEN_ELLE)
            self.assertTrue(kayit.is_local(rid))
            self.assertIn("⚠️ Notion'a kaydedilemedi, yerel yedekte", bot.save_result_text(rid))
            kayit._CACHE.clear()
            self.assertEqual([r["id"] for r in kayit.recent()], [rid])   # Notion okunamasa da yerel yedek listelenir
            self.assertEqual(kayit.get(rid)["prompt"], sc["prompt"])
        self.assertIn("Notion", bot.save_result_text("a" * 32))
        self.assertNotIn("yerel", bot.save_result_text("a" * 32))
        self.assertEqual(bot.save_result_text(None), "⚠️ Prompt kaydedilemedi.")

    def test_autosave_local_note(self):
        import main
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"KAYITLI_PROMPT_PATH": os.path.join(d, "k.json")}), \
                patch.object(kayit, "_notion", FakeNotion(fail=True)):
            note = main._autosave({"_kayit": {"info": {"prompt": "x y"}, "structure": {}}}, kayit.NEDEN_HATA)
            self.assertIn("yerel yedekte", note)
        with patch.object(kayit, "_notion", FakeNotion()):
            self.assertEqual(main._autosave({"_kayit": {"info": {"prompt": "z"}, "structure": {}}}, kayit.NEDEN_ZAMAN), "")
        self.assertEqual(main._autosave({}, kayit.NEDEN_HATA), "")

    def test_migrate_local_once_without_deleting(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "k.json")
            old = [{"id": "a1b2c3d4", "ts": "2026-12-16T10:00:00+00:00", "reason": kayit.NEDEN_RET, "event": "e",
                    "domain": "dm", "page_id": "", "prompt": "story text suffix", "story": "story text",
                    "style_suffix": "suffix", "mod": "kasirga", "cografya": "G7", "kamera": "K1"}]
            with open(p, "w", encoding="utf-8") as f:
                json.dump(old, f)
            fake = FakeNotion()
            with patch.dict(os.environ, {"KAYITLI_PROMPT_PATH": p}), patch.object(kayit, "_notion", fake):
                self.assertEqual(kayit.migrate_local(), 1)
                self.assertEqual(kayit.migrate_local(), 0)   # ikinci kez taşınmaz
                rows = json.load(open(p, encoding="utf-8"))
                self.assertEqual(len(rows), 1)               # dosyadan silinmez
                nid = rows[0]["notion_id"]
                self.assertEqual(len(fake.pages), 1)
                kayit._CACHE.clear()
                self.assertEqual([r["id"] for r in kayit.recent()], [nid])   # taşınan yerel kayıt iki kez listelenmez
                rec = kayit.get(nid)
                self.assertEqual((rec["story"], rec["style_suffix"], rec["domain"]), ("story text", "suffix", "dm"))
                title = fake.pages[nid]["properties"]["Başlık"]["title"][0]["plain_text"]
                self.assertEqual(title, "kasirga · G7 · 16.12 13:00")

    def test_mark_used_on_kie_submit_wired(self):
        src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py"),
                   encoding="utf-8").read()
        i = src.index("async def on_task_created")
        self.assertIn("kayit.mark_used", src[i:i + 1200])
        import inspect
        self.assertIn("migrate_local", inspect.getsource(bot.post_init))


if __name__ == "__main__":
    unittest.main()
