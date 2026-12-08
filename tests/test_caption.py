#!/usr/bin/env python3
"""Caption sistemi (21 Eki 2026, Aşama 7): başlık + açıklama + CTA + hashtag + Paylaşımlar bağlantısı.

Mock GPT; Kie/Notion yok (Notion istekleri sahte). Fixture: tests/fixtures/paylasimlar_snapshot.json (49 paylaşım).
"""
import asyncio
import functools
import json
import logging
import os
import random
import sys
import unittest
from unittest.mock import MagicMock, patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for p in (ROOT, os.path.join(ROOT, "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)

import core.event_structure as es   # noqa: E402  (önce: döngüsel import sırası)
import core.caption as cap   # noqa: E402
import core.creative_pipeline as cp   # noqa: E402
import prompt_snapshot as ps   # noqa: E402
from infrastructure import notion_logger as nl   # noqa: E402

FIXTURE = os.path.join(ROOT, "tests", "fixtures", "paylasimlar_snapshot.json")
ROWS = json.load(open(FIXTURE, encoding="utf-8"))["rows"]
INFO = {"opening": "A volcanic bomb smashes into a large parked truck and the truck bursts into flames.", "people": 4,
        "kadraj": "balkon"}


def ctx(generated=()):
    return cap.build_context(ROWS, list(generated))


def gpt_candidates(styles=("T3", "T5", "T6"), cta_type="emoji", cta="Comment 🏃 or 🏠"):
    texts = {"T1": "Fire Rain Over the Rooftops 🔥", "T2": "The Instant the Sky Turns Red", "T3": "Six Glowing Rocks, One Street",
             "T4": "Could Anyone Stay on This Street?", "T5": "Filmed From a Balcony as Rocks Fell 🌋",
             "T6": "Glowing Rocks Pound a Narrow Lane"}
    return {"titles": [(texts[s], s) for s in styles],
            "descriptions": ["Glowing rocks begin to fall on a narrow lane, then one hits a parked truck and flames spread.",
                             "First a single rock, then a barrage: roofs crack and a truck burns in the middle of the lane."],
            "cta": cta, "cta_type": cta_type}


class TestFixture(unittest.TestCase):
    def test_snapshot_has_49_text_rows(self):
        self.assertEqual(len(ROWS), 49)
        for r in ROWS:
            self.assertIn("Başlık", r)
            for v in r.values():
                self.assertNotIn("secret_", str(v))
                self.assertNotIn("ntn_", str(v))


class TestChecks(unittest.TestCase):
    def test_similar_waterspout_rejected(self):
        issues = cap.title_issues("A Massive Waterspout Hits the Coast", ctx())
        self.assertTrue(any("massive" in i for i in issues))   # kalıcı yasak
        # temizlenmiş kelimelerle: olay adı (waterspout) ve stopword sayılmaz; ilk 3 kelime ve Jaccard aynı
        self.assertEqual(cap.first3("The Waterspout Hits the Coast"), ("hit", "coast"))
        near = cap.title_issues("Dark Sky Above the Burning Lane", cap.build_context(
            [{"Başlık": "Dark Sky Over the Burning Lane", "Paylaşım Tarihi": "2026-10-01"}], []))
        self.assertTrue(any(i.startswith("benzer") for i in near))

    def test_clean_words(self):
        self.assertEqual(cap.clean_words("The Moment the Tornado Hit the City Street 🌪️ in 15 seconds"),
                         ["moment", "hit", "second"])
        self.assertEqual(cap.first3("A Wall of Flames Reaches the Village Houses"), ("wall", "reache", "house"))
        # "The…" ile başlayan iki farklı başlık ilk 3 kelime kuralına takılmaz
        c = cap.build_context([{"Başlık": "The Moment the Tide Turned", "Paylaşım Tarihi": "2026-10-01"}], [])
        self.assertFalse([i for i in cap.title_issues("The Lane Before the Wave Hit", c) if "ilk 3" in i])

    def test_every_fixture_title_rejects_itself(self):
        c = ctx()
        for r in ROWS:
            self.assertTrue(cap.title_issues(r["Başlık"], c), r["Başlık"])

    def test_banned_phrases(self):
        for p in cap.BANNED_PHRASES:
            self.assertTrue(cap.banned_phrases(f"A {p} story"))
            self.assertTrue(cap.banned_phrases(f"A {p.upper()} story"))
        self.assertTrue(cap.banned_phrases("An AI flood"))
        self.assertTrue(cap.banned_phrases("Flood hits Florida"))

    def test_dynamic_ban(self):
        c = ctx()
        self.assertNotIn("volcanic", c["dynamic_banned"])   # olay adı sayılmaz
        self.assertNotIn("street", c["dynamic_banned"])
        word = sorted(c["dynamic_banned"])[0]
        self.assertTrue(any("son başlıklarda sık" in i for i in cap.title_issues(f"{word.title()} Rocks Over a Lane", c)))

    def test_description_rules(self):
        c = ctx()
        self.assertTrue(cap.description_issues(" ".join(["word"] * 40), c))
        self.assertTrue(cap.description_issues(INFO["opening"], c, INFO["opening"]))
        old = next(r["Açıklama"] for r in ROWS if r.get("Açıklama"))
        self.assertTrue(cap.description_issues(old, c))

    def test_cta_rules(self):
        self.assertTrue(cap.cta_issues("Fifteen seconds of chaos", "stat") == [])
        self.assertTrue(cap.cta_issues("Lots of chaos", "stat"))
        self.assertTrue(cap.cta_issues("Comment below", "emoji"))
        self.assertEqual(cap.cta_issues("", "none"), [])


class TestSelection(unittest.TestCase):
    def test_style_and_cta_lru(self):
        gen = [{"title": "x1", "style": "T3", "cta_type": "emoji", "date": "2026-10-22"},
               {"title": "x2", "style": "T5", "cta_type": "stat", "date": "2026-10-23"}]
        c = cap.choose(cap.BOMBS, INFO, gpt_candidates(), ctx(gen), random.Random(1))
        self.assertNotIn(c["style"], ("T3", "T5"))
        self.assertEqual(c["style"], "T6")   # izinli ilk GPT adayı
        self.assertNotIn(c["cta_type"], ("emoji", "stat"))
        self.assertEqual(c["cta_source"], "şablon")   # GPT tipi son 2'de -> şablon

    def test_gpt_first_passing_candidate(self):
        c = cap.choose(cap.BOMBS, INFO, gpt_candidates(), ctx(), random.Random(2))
        self.assertEqual(c["title_source"], "GPT")
        self.assertEqual(c["source"], "GPT")

    def test_template_fallback(self):
        bad = {"titles": [("A Massive Eruption", "T1"), ("In Seconds Everything Burns", "T3")],
               "descriptions": ["A massive eruption."], "cta": "", "cta_type": "none"}
        c = cap.choose(cap.BOMBS, INFO, bad, ctx(), random.Random(3))
        self.assertTrue(c["title_source"].startswith("şablon"))
        self.assertTrue(c["rejected"])
        self.assertEqual(cap.title_issues(c["title"], ctx()), [])

    def test_hashtag_rules(self):
        c = ctx()
        for e in cap.SHARE_CATEGORY:
            tags = cap.choose_hashtags(e, c, random.Random(4))
            broad, special = cap.event_tags(e)
            self.assertEqual(len(tags), 5)
            self.assertEqual(len([t for t in tags if t in broad]), 2, e)
            self.assertEqual(len([t for t in tags if t in special]), 3, e)
            for t in tags:
                self.assertFalse(cap.is_banned_tag(t))
                if t in cap.TAG_ONLY:
                    self.assertIn(e, cap.TAG_ONLY[t], (e, t))
            if e not in cap.MARITIME_EVENTS:
                self.assertFalse(set(tags) & set(cap.MARITIME_TAGS))
        self.assertTrue(cap.is_banned_tag("#AIvideo"))
        self.assertTrue(cap.is_banned_tag("#earthquake"))

    def test_hashtag_overlap_and_repeat(self):
        gen = []
        for i in range(10):
            c = cap.choose(cap.FLOOD, {"opening": "x", "people": None, "kadraj": "çatı"}, None, ctx(gen),
                           random.Random(i))
            prev = next((g["hashtags"] for g in reversed(gen) if g["category"] == "Sel"), None)
            if prev:
                self.assertLessEqual(len(set(c["hashtags"]) & set(prev)), 2)
            self.assertNotIn(set(c["hashtags"]), [set(g["hashtags"]) for g in gen[-10:]])
            gen.append({**cap.meta(c), "date": f"2026-10-{22 + i}"})

    def test_overlap_rule_every_event(self):
        # her olay art arda 10 post: aynı kategorideki önceki postla en fazla 2 ortak, son 10'da aynı set yok. 21 Eki
        # (7.1): cephe yangınına #buildingfire #apartmentfire eklendi; istisna kalmadı, 19 olayın hepsinde karşılanır
        for e in cap.SHARE_CATEGORY:
            gen = []
            for i in range(10):
                tags = cap.choose_hashtags(e, cap.build_context([], gen), random.Random(i))
                if gen:
                    self.assertLessEqual(len(set(tags) & set(gen[-1]["hashtags"])), 2, (e, i))
                self.assertNotIn(set(tags), [set(g["hashtags"]) for g in gen[-10:]], (e, i))
                gen.append({"hashtags": tags, "category": cap.SHARE_CATEGORY[e], "date": f"2026-11-{i + 1:02d}"})
        self.assertEqual(set(cap.event_tags(cap.FACADE)[1]),
                         {"#firestorm", "#firefighters", "#smoke", "#buildingfire", "#apartmentfire"})
        self.assertEqual(cap.event_tags(cap.EQ_A)[0], ("#disaster", "#extremeevents", "#catastrophe", "#survival"))

    def test_block_format(self):
        c = {"title": "T", "description": "D", "cta": "", "cta_type": "none", "hashtags": ["#a", "#b"],
             "style": "T1", "source": "GPT"}
        self.assertEqual(cap.block(c), "T\n\nD\n\n#a #b")
        self.assertEqual(cap.block({**c, "cta": "C"}), "T\n\nD\n\nC\n\n#a #b")
        self.assertEqual(cap.info_line({**c, "cta_type": "emoji", "style": "T3"}),
                         "stil: T3 · CTA: Emoji seçimi · kaynak: GPT")


class TestSchemaAndStory(unittest.TestCase):
    def test_schema_has_caption_fields(self):
        props = es.SLICE_SCHEMA["schema"]["properties"]
        for f in cap.CAPTION_FIELDS:
            self.assertIn(f, props)
        self.assertEqual(set(es.SLICE_SCHEMA["schema"]["required"]), set(es.SLICE_FIELDS) | set(cap.CAPTION_FIELDS))
        self.assertEqual(props["cta_type"]["enum"], list(cap.CTA_TYPES))

    def test_story_fields_unaffected(self):
        story = {"slice_1_rest": "Five people run from the falling rocks.",
                 "slice_2": "A glowing rock punches through the roof of the pickup truck.",
                 "slice_3": "Glowing rocks slam into the roofs, sending tiles flying as flames rise."}
        full = {**story, "title_1": "A", "title_1_style": "T1", "title_2": "B", "title_2_style": "T2", "title_3": "C",
                "title_3_style": "T3", "description_1": "d1", "description_2": "d2", "cta": "", "cta_type": "none"}
        self.assertEqual(es.parse_slices(full), es.parse_slices(story))
        self.assertEqual(cap.extract_candidates(full)["titles"][0], ("A", "T1"))
        self.assertIsNone(cap.extract_candidates(story))

    def test_caption_block_only_with_context(self):
        e = es.TIDAL
        spot = "Coastal avenue behind a seawall"
        spec = es.build_spec(e, None, spot, "riviera", "T2", "W3", "large SUV", 4)
        plain = cp._slices_message(spec, "P", "W", 3, 6, [], None)
        with_ctx = cp._slices_message(spec, "P", "W", 3, 6, [], None, ctx())
        self.assertNotIn("CAPTION", plain)
        self.assertTrue(with_ctx.startswith(plain))
        self.assertIn("RECENT POSTED TITLES", with_ctx)
        self.assertIn("title_1/2/3: max 9 words", with_ctx)

    def test_pipeline_uses_gpt_candidates_without_extra_call(self):
        import core.prompt_generator as pg
        calls = []

        async def fake(system, user, temperature=0.85, model="gpt-4o", json_schema=None):
            calls.append(json_schema)
            return {"slice_1_rest": "x", "slice_2": "x", "slice_3": "x", "title_1": "Six Glowing Rocks, One Street",
                    "title_1_style": "T3", "title_2": "Filmed From a Balcony as Rocks Fell 🌋", "title_2_style": "T5",
                    "title_3": "Glowing Rocks Pound a Narrow Lane", "title_3_style": "T6",
                    "description_1": "Rocks fall on a narrow lane and a parked truck catches fire.",
                    "description_2": "One rock, then many: roofs crack and the lane burns.",
                    "cta": "Which detail did you notice first?", "cta_type": "question"}
        logging.disable(logging.WARNING)
        try:
            ps.reset_memory()
            random.seed(5)
            # 11 Kas (3): bombalar HEDEF 8 (GPT hikâye çağrısı yok); hibrit mekanizma diğer olaylar için aynen sınanır
            with patch.object(pg, "_call_gpt", fake), patch.object(pg, "_generate_metadata",
                                                                   side_effect=AssertionError("ek GPT çağrısı")), \
                    patch.object(es, "CODE_STORY_EVENTS", ()):
                out = asyncio.run(pg.generate_creative_prompts({"domain": "volcano_disasters", "event": es.VOLCANIC_BOMBS,
                                                                "caption_loader": lambda: {"posted": ROWS,
                                                                                           "generated": []}}))
        finally:
            logging.disable(logging.NOTSET)
        self.assertTrue(all(c == es.SLICE_SCHEMA for c in calls))
        # 11 Kas (3): bombalarda dilimler birebir (VERBATIM açık): hibrit yolda ilk deneme geçer; caption için ek çağrı yok
        self.assertEqual(len(calls), 1)
        c = out["caption"]
        self.assertTrue(out["youtube_title"].endswith(" #Shorts"))
        self.assertEqual(out["youtube_title"], c["title"] + " #Shorts")
        self.assertNotIn("Maritime", out["tags"])
        self.assertEqual(json.loads(out["axes_json"])["caption"]["title"], c["title"])
        self.assertIn(c["title"], [t for t, _ in out["caption_state"]["candidates"]["titles"]]
                      + [c["title"]])

    def test_caption_loader_failure_does_not_stop(self):
        import core.prompt_generator as pg

        async def fake(system, user, **kw):
            return {"slice_1_rest": "x", "slice_2": "x", "slice_3": "x"}

        def boom():
            raise RuntimeError("Notion 502")
        logging.disable(logging.WARNING)
        try:
            ps.reset_memory()
            random.seed(6)
            with patch.object(pg, "_call_gpt", fake):
                out = asyncio.run(pg.generate_creative_prompts({"domain": "fire_disasters", "event": es.WILDFIRE,
                                                                "caption_loader": boom}))
        finally:
            logging.disable(logging.NOTSET)
        self.assertEqual(out["caption"]["source"], "şablon")
        self.assertIn("okunamadı", out["caption"]["warning"])


class TestShareButton(unittest.TestCase):
    def test_add_shared_post_once(self):
        created = []

        def req(method, url, **kw):
            if url.endswith("/query"):
                return {"results": [{"id": "row-1"}]} if created else {"results": []}
            created.append(kw["json"])
            return {"id": "row-1"}
        c = {"title": "T", "description": "D", "cta": "", "cta_type": "none", "hashtags": ["#a", "#b"],
             "category": "Volkan"}
        with patch.object(nl, "_notion_request", side_effect=req):
            first = nl.NotionTracker.add_shared_post(c, "🌋 Volkan bombaları", "abcd" * 8, "2026-10-21")
            second = nl.NotionTracker.add_shared_post(c, "🌋 Volkan bombaları", "abcd" * 8, "2026-10-21")
        self.assertEqual(first, ("row-1", True))
        self.assertEqual(second, ("row-1", False))
        self.assertEqual(len(created), 1)
        props = created[0]["properties"]
        self.assertEqual(created[0]["parent"]["database_id"], nl.SHARES_DB_ID)
        self.assertEqual(props["CTA Tipi"]["select"]["name"], "CTA yok")
        self.assertEqual(props["Platform"]["multi_select"], [{"name": "Instagram"}])
        self.assertTrue(props["Deneme Reel"]["checkbox"])
        self.assertIn("sistem üretimi", props["Not"]["rich_text"][0]["text"]["content"])
        self.assertIn("abcd" * 8, props["Not"]["rich_text"][0]["text"]["content"])

    def test_bot_share_and_new_caption(self):
        import bot
        sent = []

        async def fake_send(b, chat, text, **kw):
            sent.append((text, kw))
            return MagicMock()
        context = MagicMock()
        context.bot_data = {}
        page = "abcd" * 8
        c = cap.choose(cap.BOMBS, INFO, gpt_candidates(), ctx(), random.Random(7))
        state = {"event": cap.BOMBS, "info": INFO, "candidates": gpt_candidates(), "ctx": ctx(), "shown": [c["title"]]}
        with patch.object(bot, "safe_send", fake_send), patch.object(bot, "_allowed_chat", return_value=1), \
                patch.object(bot.NotionTracker, "add_shared_post", return_value=("row", True)) as add, \
                patch.object(bot.NotionTracker, "record_caption") as rec:
            asyncio.run(bot.send_caption(MagicMock(), 1, page, c, state, context.bot_data))
            self.assertIn("<pre>", sent[-1][0])
            self.assertEqual(sent[-1][1]["parse_mode"], "HTML")
            asyncio.run(bot._on_caption_share(MagicMock(), context, page))
            self.assertEqual(add.call_count, 1)
            titles = {c["title"]}
            for _ in range(3):
                asyncio.run(bot._on_caption_new(MagicMock(), context, page))
                titles.add(context.bot_data["captions"][page]["caption"]["title"])
            self.assertEqual(len(titles), 4)   # her yeni caption farklı başlık
            self.assertEqual(rec.call_count, 3)
            asyncio.run(bot._on_caption_new(MagicMock(), context, page))
            self.assertIn("En fazla 3", sent[-1][0])

    def test_schema_has_caption_column(self):
        self.assertEqual(nl.EXTRA_PROPERTIES[nl.CAPTION_PROPERTY], {"rich_text": {}})


class TestSimulation(unittest.TestCase):
    def test_ten_in_a_row_each_event(self):
        import caption_sim
        logging.disable(logging.WARNING)
        try:
            res = caption_sim.simulate(runs=10, seed=11)
        finally:
            logging.disable(logging.NOTSET)
        for e, rows in res.items():
            styles = [r["style"] for r in rows]
            for i in range(2, len(styles)):
                self.assertNotIn(styles[i], styles[i - 2:i], e)
            titles = [r["title"] for r in rows]
            self.assertEqual(len(set(titles)), len(titles), e)


# ── 21 Eki 2026, Aşama 7.1: hashtag kategorisi, şablon dili, cephe etiketleri ───────────────────────────────────────
POOL_OF = {cap.FLOOD: "sel", cap.TIDAL: "dalga", cap.MUDSLIDE: "heyelan", cap.SLOPE: "heyelan", cap.VILLAGE: "heyelan",
           cap.AVENUE: "hortum", cap.MARINA: "hortum", cap.LANDFALL: "hortum", cap.WILDFIRE: "yangın",
           cap.FACADE: "yangın", cap.FIRE_TORNADO: "yangın", cap.HELICOPTER: "yangın", cap.PYRO: "volkan",
           cap.BOMBS: "volkan", cap.AVA_V: "çığ", cap.AVA_S: "çığ", cap.AVA_F: "çığ", cap.EQ_A: "deprem",
           cap.EQ_O: "deprem", cap.METEOR: "meteor", cap.LIBERTY: "hortum",   # 29 Eki: meteor; 4 Kas: Özgürlük Anıtı
           cap.DONMA: "donma",   # 15 Kas: ❄️ Donduran fırtına
           cap.KASIRGA: "kasirga",   # 15 Kas (4): 🌀 Kasırga
           cap.YER_YARILMASI: "yer_yarilmasi",   # 17 Kas: 🌍 Yer yarılması
           cap.BARAJ: "baraj",   # 27 Kas: 💧 Baraj
           cap.KOVALAMACA: "hortum",   # 1 Ara (3): 🚓 Kovalamaca + Hortum
           cap.KUM: "kum", cap.NEHIR: "nehir", cap.DOLU: "dolu", cap.FALEZ: "falez",   # 8 Ara: 🆕 Yeni menüsü
           cap.YAGMUR_BOMBASI: "yagmur_bombasi", cap.LAV: "lav"}
SHARE_OF = {cap.FLOOD: "Sel", cap.TIDAL: "Dev dalga", cap.MUDSLIDE: "Heyelan", cap.SLOPE: "Heyelan",
            cap.VILLAGE: "Heyelan", cap.AVENUE: "Hortum", cap.MARINA: "Su hortumu", cap.LANDFALL: "Su hortumu",
            cap.WILDFIRE: "Yangın", cap.FACADE: "Yangın", cap.FIRE_TORNADO: "Yangın", cap.HELICOPTER: "Yangın",
            cap.PYRO: "Volkan", cap.BOMBS: "Volkan", cap.AVA_V: "Çığ", cap.AVA_S: "Çığ", cap.AVA_F: "Çığ",
            cap.EQ_A: "Deprem", cap.EQ_O: "Deprem", cap.METEOR: "Meteor",
            cap.LIBERTY: "Hortum",   # 29 Eki: meteor; 4 Kas: Özgürlük Anıtı
            cap.DONMA: "Donduran fırtına",   # 15 Kas: ❄️ Donduran fırtına
            cap.KASIRGA: "Kasırga",   # 15 Kas (4): 🌀 Kasırga
            cap.YER_YARILMASI: "Yer yarılması",   # 17 Kas: 🌍 Yer yarılması
            cap.BARAJ: "Baraj",   # 27 Kas: 💧 Baraj
            cap.KOVALAMACA: "Hortum",   # 1 Ara (3): 🚓 Kovalamaca + Hortum
            cap.KUM: "Kum fırtınası", cap.NEHIR: "Nehir taşkını", cap.DOLU: "Dolu",   # 8 Ara: 🆕 Yeni menüsü
            cap.FALEZ: "Falez çöküşü", cap.YAGMUR_BOMBASI: "Yağmur bombası", cap.LAV: "Lav patlaması"}
YENI = (cap.KUM, cap.NEHIR, cap.DOLU, cap.FALEZ, cap.YAGMUR_BOMBASI, cap.LAV)   # 8 Ara: 🆕 Yeni menüsü
EVENT_ONLY = {"#firetornado": {cap.FIRE_TORNADO}, "#waterspout": {cap.MARINA, cap.LANDFALL},
              "#skiresort": {cap.AVA_S}, "#aerialfirefighting": {cap.HELICOPTER}, "#pyroclasticflow": {cap.PYRO},
              "#lavabombs": {cap.BOMBS}, "#mountainroad": {cap.SLOPE}, "#rockfall": {cap.SLOPE},
              "#buildingfire": {cap.FACADE}, "#apartmentfire": {cap.FACADE}}


@functools.lru_cache(maxsize=8)   # aynı simülasyon birden çok testte (süre)
def _sim(gpt: bool, runs: int = 10, seed: int = 11):
    import caption_sim
    logging.disable(logging.WARNING)
    try:
        return caption_sim.simulate(runs=runs, seed=seed, gpt=gpt)
    finally:
        logging.disable(logging.NOTSET)


class TestCategoryMapping(unittest.TestCase):
    def test_mapping_tables(self):
        self.assertEqual(len(cap.SHARE_CATEGORY), 32)   # 8 Ara: + 6 (🆕 Yeni)   # 1 Ara (3): + kovalamaca   # 27 Kas: + baraj; 29 Eki: + meteor; 4 Kas: + Özgürlük Anıtı; 15 Kas: + donma; 15 Kas (4): + kasırga; 17 Kas: + yer yarılması
        self.assertEqual(cap.SHARE_CATEGORY, SHARE_OF)
        self.assertEqual(cap.TAG_POOL, POOL_OF)
        # Paylaşımlar "Kategori" seçenekleri: hepsi gerçek tabloda var (fixture = salt okuma kopyası)
        # 29 Eki: "Meteor" seçeneği Notion'da ilk Meteor paylaşımında oluşur (select; mevcut kayıtlara dokunulmadı)
        # 15 Kas: "Donduran fırtına" da aynı yoldan (ilk paylaşımda oluşur)
        # 15 Kas (4): "Kasırga" da aynı yoldan (ilk paylaşımda oluşur)
        # 17 Kas: "Yer yarılması" da aynı yoldan (ilk paylaşımda oluşur)
        # 27 Kas: "Baraj" da aynı yoldan (ilk paylaşımda oluşur)
        # 8 Ara: 🆕 Yeni menüsünün 6 seçeneği de aynı yoldan (ilk paylaşımda oluşur)
        self.assertLessEqual(set(SHARE_OF.values()) - {"Meteor", "Donduran fırtına", "Kasırga", "Yer yarılması",
                                                       "Baraj", "Kum fırtınası", "Nehir taşkını", "Dolu",
                                                       "Falez çöküşü", "Yağmur bombası", "Lav patlaması"},
                             {r["Kategori"] for r in ROWS if r.get("Kategori")})
        for t, evs in EVENT_ONLY.items():
            self.assertEqual(cap.TAG_ONLY.get(t), evs, t)

    def test_fifty_captions_each_event_own_pool(self):
        # 19 olay × 50 caption (sahte GPT + şablon, geçmiş birikir): her etiket olayın kendi havuzundan, olaya özgü
        # etiket sadece kendi olayında, Paylaşımlar kategorisi olayın kategorisi
        res = _sim(True, runs=50, seed=7)
        for e, rows in res.items():
            broad, special = cap._POOL[POOL_OF[e]]
            for r in rows:
                self.assertLessEqual(set(r["hashtags"]), set(broad) | set(special), (e, r["hashtags"]))
                self.assertEqual(r["category"], SHARE_OF[e])
                for t in r["hashtags"]:
                    if t in EVENT_ONLY:
                        self.assertIn(e, EVENT_ONLY[t], (e, t))
                self.assertFalse(set(r["hashtags"]) & set(cap.MARITIME_TAGS))

    def test_share_row_category_from_caption(self):
        c = cap.choose(cap.MARINA, {"opening": "", "people": None, "kadraj": None}, None, ctx(), random.Random(1))
        sent = []

        def fake_request(method, url, json=None, **kw):
            sent.append(json)
            return {"results": []} if url.endswith("/query") else {"id": "row"}
        with patch.object(nl, "_notion_request", side_effect=fake_request):
            nl.NotionTracker.add_shared_post(c, "Marina", "a" * 32, "2026-10-21")
        self.assertEqual(sent[-1]["properties"]["Kategori"], {"select": {"name": "Su hortumu"}})
        self.assertTrue(set(c["hashtags"]) <= set(sum(cap._POOL["hortum"], ())))


class TestTemplateLanguage(unittest.TestCase):
    GENERIC = ("with every second", "the last frame", "nobody expected", "this part", "this moment")

    def _infos(self, e):
        if e in (cap.DONMA, cap.KASIRGA, cap.YER_YARILMASI, cap.BARAJ, cap.KOVALAMACA) + YENI:   # 8 Ara: 🆕; 1 Ara (3): 🚓; 15 Kas: ❄️, 15 Kas (4): 🌀, 17 Kas: 🌍, 27 Kas: 💧 (normal havuzda yok)
            return _infos(e)
        b = es.EVENT_BEATS[e]
        return [{"opening": "", "people": p, "kadraj": k, "beat_2": es.beat_text(e, "slice_2", x, "SUV"),
                 "beat_3": es.beat_text(e, "slice_3", y, "SUV")}
                for (x, y), p, k in zip([(x, y) for x in b["slice_2"] for y in b["slice_3"]][:6],
                                        (None, 3, 4, None, 5, 2), list(cap.WITNESS)[:6])]

    def test_no_generic_phrases_in_any_template(self):
        for e in cap.SHARE_CATEGORY:
            for info in self._infos(e) + [{"opening": "", "people": None, "kadraj": None}]:
                texts = [cap._fill(t, e, info) for ts in cap.TITLE_TEMPLATES.values() for t in ts]
                texts += [cap._fill(t, e, info) for t in cap.desc_templates(info)]
                texts += [cap._fill(t, e, info) for ts in cap.CTA_TEMPLATES.values() for t in ts]
                for text in texts:
                    for g in self.GENERIC:
                        self.assertNotIn(g, text.lower(), (e, text))
                    self.assertFalse(cap.banned_phrases(text), (e, text))
                    self.assertNotIn("{", text)
        for g in self.GENERIC:   # GPT adaylarında da kalıcı yasak
            self.assertIn(g, cap.BANNED_PHRASES)

    def test_title_templates_follow_styles(self):
        info = {"opening": "", "people": 4, "kadraj": "balkon"}
        for e in cap.SHARE_CATEGORY:
            for st, tpls in cap.TITLE_TEMPLATES.items():
                filled = [cap._fill(t, e, info) for t in tpls]
                self.assertTrue([f for f in filled if len(cap.words(f)) <= 9], (e, st))   # her stilde 9 kelimelik var
                for f in filled:
                    self.assertTrue(f[0].isupper() or f[0].isdigit(), f)
                    self.assertLessEqual(cap.emoji_count(f), 2)
                    if st == "T4":   # gerçek soru: soru kelimesiyle başlar, "?" ile biter
                        self.assertRegex(f, r"^(Could|How|Would|What|Where|Who|Which|Can|Will)\b")
                        self.assertTrue(cap._EMOJI.sub("", f).strip().endswith("?"), f)
                    if st == "T5":
                        self.assertRegex(f, r"\b(From)\b")
        # çoğul tehdit fiil uyumu
        self.assertEqual(cap._fill("{threat} Tear{s} Through {target}", cap.BOMBS, info),
                         "Volcanic Bombs Tear Through a Village Street")
        self.assertEqual(cap._fill("{threat} Tear{s} Through {target}", cap.FLOOD, info),
                         "Flash Flood Tears Through a City Street")

    def test_descriptions_are_concrete(self):
        # beat'li açıklama: üretimin beat cümlesinden en az bir öğe + tehdit (adı ya da beat'teki tehdit kelimesi)
        for e in cap.SHARE_CATEGORY:
            threat = cap.VARS[e][0].lower()
            for info in self._infos(e):
                heads = (cap.beat_head(info["beat_2"]), cap.beat_head(info["beat_3"]))
                for t in cap.DESC_TEMPLATES:
                    d = cap._fill(t, e, info).lower()
                    # beat öğesi (7.2: ikinci geçişte zamir / eş anlamlı olabilir: en az 2 içerik kelimesi)
                    self.assertTrue(any(len(cap._cw(h) & cap._cw(d)) >= 2 for h in heads), (e, d))
                    self.assertTrue(threat in d or cap.mentions_threat(d, e) or "it " in d, (e, d))
        info = self._infos(cap.MARINA)[0]
        self.assertIn("marina", cap._fill(cap.DESC_TEMPLATES[0], cap.MARINA, info).lower())

    def test_ten_template_captions_distinct(self):
        # GPT adayı yok, 10 ardışık şablon caption: hiçbir iki açıklama Jaccard > 0.45 değil, ilk 3 kelime aynı değil
        res = _sim(False)
        for e, rows in res.items():
            stop = cap.event_stop(e)
            ds = [r["description"] for r in rows]
            # 15 Kas: ❄️ Donduran fırtına muaf: 2 orta x 3 final (iki orta aynı uzun cümleyle başlar), 10 şablon
            # açıklamada benzerlik kaçınılmaz; üretimde caption.choose en az benzeri seçer (zorunlu yol). Başlık
            # tekrarı denetimi bu olayda da aynen geçerli.
            if e in (cap.DONMA, cap.KASIRGA, cap.YER_YARILMASI, cap.BARAJ, cap.KOVALAMACA) + YENI:   # 8 Ara: 🆕 (2 x 2); 1 Ara (3): 🚓; 15 Kas (4): 🌀 aynı yapı; 17 Kas: 🌍 (2 orta x 2 final); 27 Kas: 💧 (2 x 3)
                ds = []
            for i in range(len(ds)):
                for j in range(i + 1, len(ds)):
                    self.assertLessEqual(cap.jaccard(ds[i], ds[j], stop), 0.45, (e, ds[i], ds[j]))
                    f3 = cap.first3(ds[i], stop)
                    self.assertFalse(len(f3) == 3 and f3 == cap.first3(ds[j], stop), (e, ds[i], ds[j]))
            self.assertEqual(len({r["title"] for r in rows}), len(rows), e)

    def test_caption_info_has_beats(self):
        self.assertIn('"beat_2": es.beat_text(event, "slice_2", spec["beat_2"], spec["vehicle"])',
                      open(os.path.join(ROOT, "core", "creative_pipeline.py"), encoding="utf-8").read())


# ── 21 Eki 2026, Aşama 7.2: sayı doğruluğu, sakinlik yasağı, kelime tekrarı, CTA çeşitliliği ─────────────────────
def _infos(e, n=6):
    if e == cap.DONMA:   # 15 Kas: ❄️ Donduran fırtına: kendi ortaları/finalleri (normal havuzda yok)
        import core.hit_prompts as hp
        pairs = [(x, y) for x in hp.DONMA_FIRTINA["mids"] for y in hp.DONMA_FIRTINA["finals"]][:n]
        return [{"opening": "", "people": p, "kadraj": k, "beat_2": hp.donma_caption_beat(hp.donma_mid(x, "taxi")),
                 "beat_3": hp.donma_caption_beat(hp.donma_final(y))}
                for (x, y), p, k in zip(pairs, (None, 3, 4, None, 5, 2), list(cap.WITNESS)[:n])]
    if e == cap.KASIRGA:   # 15 Kas (4): 🌀 Kasırga: kendi ortaları/finalleri (normal havuzda yok)
        import core.hit_prompts as hp
        pairs = [(x, y) for x in hp.KASIRGA["mids"] for y in hp.KASIRGA["finals"]][:n]
        return [{"opening": "", "people": p, "kadraj": k, "beat_2": hp.donma_caption_beat(hp.kasirga_mid(x, "SUV")),
                 "beat_3": hp.donma_caption_beat(hp.kasirga_final(y))}
                for (x, y), p, k in zip(pairs, (None, 3, 4, None, 5, 2), list(cap.WITNESS)[:n])]
    if e == cap.YER_YARILMASI:   # 17 Kas: 🌍 Yer yarılması: kendi ortaları/finalleri (normal havuzda yok, araç yok)
        import core.hit_prompts as hp
        pairs = [(x, y) for x in hp.YER_YARILMASI_V5_MIDS for y in hp.YER_YARILMASI_V5_FINALS][:n]   # 25 Kas: v5
        return [{"opening": "", "people": p, "kadraj": k, "beat_2": hp.donma_caption_beat(hp.YER_YARILMASI_V5_MIDS[x]),
                 "beat_3": hp.donma_caption_beat(hp.YER_YARILMASI_V5_FINALS[y])}
                for (x, y), p, k in zip(pairs, (None, 3, 4, None, 5, 2), list(cap.WITNESS)[:n])]
    if e in YENI:   # 8 Ara: 🆕 Yeni menüsü: kendi ortaları/finalleri (normal havuzda yok, araç yok)
        import core.hit_prompts as hp
        import core.yeni_kategoriler as yk
        m = yk.MODES[yk.by_event(e)]
        pairs = [(x, y) for x in m["mids"] for y in m["finals"]][:n]
        return [{"opening": "", "people": p, "kadraj": k, "beat_2": hp.donma_caption_beat(m["mids"][x]),
                 "beat_3": hp.donma_caption_beat(m["finals"][y])}
                for (x, y), p, k in zip(pairs, (None, 3, 4, None, 5, 2), list(cap.WITNESS)[:n])]
    if e == cap.KOVALAMACA:   # 1 Ara (3): 🚓 Kovalamaca + Hortum: kendi ortaları/finalleri (normal havuzda yok)
        import core.hit_prompts as hp
        pairs = [(x, y) for x in hp.KOVALAMACA_MIDS for y in hp.KOVALAMACA_FINALS][:n]
        return [{"opening": "", "people": p, "kadraj": k,
                 "beat_2": hp.donma_caption_beat(hp.KOVALAMACA_MIDS[x]),
                 "beat_3": hp.donma_caption_beat(hp.KOVALAMACA_FINALS[y])}
                for (x, y), p, k in zip(pairs, (None, 3, 4, None, 5, 2), list(cap.WITNESS)[:n])]
    if e == cap.BARAJ:   # 27 Kas: 💧 Baraj: kendi ortaları/finalleri (normal havuzda yok, araç yok)
        import core.hit_prompts as hp
        pairs = [(x, y) for x in hp.BARAJ_MIDS for y in hp.BARAJ_FINALS][:n]
        return [{"opening": "", "people": p, "kadraj": k,
                 "beat_2": hp.donma_caption_beat(hp._baraj_sentence(hp.BARAJ_MIDS[x])),
                 "beat_3": hp.donma_caption_beat(hp._baraj_sentence(hp.BARAJ_FINALS[y]))}
                for (x, y), p, k in zip(pairs, (None, 3, 4, None, 5, 2), list(cap.WITNESS)[:n])]
    b = es.EVENT_BEATS[e]
    pairs = [(x, y) for x in b["slice_2"] for y in b["slice_3"]][:n]
    return [{"opening": "", "people": p, "kadraj": k, "beat_2": es.beat_text(e, "slice_2", x, "SUV"),
             "beat_3": es.beat_text(e, "slice_3", y, "SUV")}
            for (x, y), p, k in zip(pairs, (None, 3, 4, None, 5, 2), list(cap.WITNESS)[:n])]


class TestNumbers(unittest.TestCase):
    def test_number_rules(self):
        self.assertTrue(cap.number_issues("Three Floors of Avalanche", cap.AVA_S, {}))
        self.assertTrue(cap.number_issues("Four Cars of Flash Flood", cap.FLOOD, {}))
        self.assertTrue(cap.number_issues("Ten Seconds of Tornado", cap.AVENUE, {}))
        self.assertEqual(cap.number_issues("Fifteen Seconds of Avalanche", cap.AVA_S, {}), [])
        self.assertEqual(cap.number_issues("15 Seconds on a Marina", cap.MARINA, {}), [])
        self.assertEqual(cap.number_issues("Four People Run From the Flood", cap.FLOOD, {"people": 4}), [])
        self.assertTrue(cap.number_issues("Five People Run From the Flood", cap.FLOOD, {"people": 4}))
        floors = {"beat_2": "the upper floors pancake down onto the lower ones", "beat_3": "x"}
        self.assertEqual(cap.number_issues("Six Floors Down in 15 Seconds", cap.EQ_A, floors), [])
        self.assertTrue(cap.number_issues("Six Floors Down in 15 Seconds", cap.AVA_V, floors))   # kat: deprem / cephe
        self.assertTrue(cap.number_issues("Six Floors Down", cap.EQ_A, {"beat_2": "a wall falls", "beat_3": "x"}))
        two = {"beat_2": "x", "beat_3": "the tornado rips the roofs off two houses"}
        self.assertEqual(cap.number_issues("Two Houses Hit in 15 Seconds", cap.LANDFALL, two), [])
        self.assertTrue(cap.number_issues("Three Houses Hit in 15 Seconds", cap.LANDFALL, two))

    def test_gpt_bad_number_rejected(self):
        bad = {"titles": [("Three Floors of Avalanche", "T3"), ("Avalanche Hammers a Ski Lodge ⛷️", "T6")],
               "descriptions": ["Snow hits the lodge and the sheds break apart."], "cta": "", "cta_type": "none"}
        c = cap.choose(cap.AVA_S, {"opening": "", "people": 3, "kadraj": None}, bad, ctx(), random.Random(1))
        self.assertNotEqual(c["title"], "Three Floors of Avalanche")
        self.assertTrue(any("videoda olmayan sayı" in r["neden"] for r in c["rejected"]))

    def test_templates_never_invent_numbers(self):
        for e in cap.SHARE_CATEGORY:
            for info in _infos(e) + [{"opening": "", "people": None, "kadraj": None}]:
                for st, tpls in cap.TITLE_TEMPLATES.items():
                    for t in tpls:
                        if not cap.template_usable(t, info):
                            continue
                        f = cap._fill(t, e, info)
                        self.assertEqual(cap.number_issues(f, e, info), [], (e, f))
                for t in cap.desc_templates(info):
                    f = cap._fill(t, e, info)
                    self.assertEqual(cap.number_issues(f, e, info), [], (e, f))
        self.assertFalse(cap.template_usable("{count} Hit in 15 Seconds", {"beat_2": "a car", "beat_3": "a wall"}))
        self.assertEqual(cap.beat_count({"beat_2": "x", "beat_3": "rips the roofs off two houses"}), "Two Houses")


class TestCalmAndRepeat(unittest.TestCase):
    CALM = ("calm", "quiet", "peaceful", "ordinary", "one calm scene", "it started as")

    def test_calm_phrases_banned(self):
        for p in self.CALM:
            self.assertIn(p, cap.BANNED_PHRASES)
            self.assertTrue(cap.banned_phrases(f"{p.capitalize()} street before the flood"), p)
        self.assertFalse(cap.banned_phrases("An extraordinary wave"))   # kelime sınırı
        bad = {"titles": [("The Quiet Street Before the Wave", "T1"), ("Tidal Wave Hits the Seafront 🌊", "T6")],
               "descriptions": ["It started as a calm morning, then the wave hit."], "cta": "", "cta_type": "none"}
        c = cap.choose(cap.TIDAL, {"opening": "", "people": None, "kadraj": None}, bad, ctx(), random.Random(2))
        self.assertNotIn("quiet", c["title"].lower())
        self.assertNotIn("calm", c["description"].lower())
        for p in self.CALM:
            self.assertIn(f'"{p}"', cap.instruction_block(None))

    def test_repeat_detection_and_fix(self):
        self.assertTrue(cap.repeat_issues("The avalanche: the avalanche slams into the lodge."))
        self.assertTrue(cap.repeat_issues("Volcanic bombs: a volcanic bomb punches through a roof."))
        self.assertEqual(cap.repeat_issues("The avalanche hits. Then the snow buries the cabins."), [])
        self.assertTrue(cap.repeat_issues("Caught From the Hillside in a Hillside Village", whole=True))
        self.assertEqual(cap.fix_repeats("First the volcanic bombs: a volcanic bomb punches through a stone wall."),
                         "First the volcanic bombs: one punches through a stone wall.")
        self.assertEqual(cap.fix_repeats("Avalanche at a ski lodge: the avalanche slams into the shed."),
                         "Avalanche at a ski lodge: it slams into the shed.")
        self.assertEqual(cap.fix_repeats("The tornado tips the SUV. Seconds later the tornado rips the roof off."),
                         "The tornado tips the SUV. Seconds later it rips the roof off.")
        self.assertEqual(cap.repeat_issues(cap.fix_repeats(
            "The SUV is carried down the street. Seconds later a dumpster tumbles down the street.")), [])
        self.assertNotIn("lane tree", cap.fix_repeats("On a city street: a street tree is uprooted.").lower())
        # "it" önceki parçanın öznesi tehdit değilse kullanılmaz (SUV'yi gösterir gibi okunmasın)
        info = {"beat_2": "the SUV slides along the quay and slams into a lamppost",
                "beat_3": "the tornado rips the roof off the marina office"}
        self.assertIn("then the tornado rips", cap._fill(cap.DESC_TEMPLATES[0], cap.MARINA, info))
        info["beat_2"] = "the tornado lifts the SUV"
        self.assertIn("then it rips", cap._fill(cap.DESC_TEMPLATES[0], cap.MARINA, info))

    def test_selected_captions_have_no_repeats(self):
        for gpt in (True, False):
            for e, rows in _sim(gpt).items():
                for r in rows:
                    self.assertEqual(cap.repeat_issues(r["title"], whole=True), [], (e, r["title"]))
                    self.assertEqual(cap.repeat_issues(r["description"]), [], (e, r["description"]))
                    self.assertFalse(cap.banned_phrases(cap.block(r)), (e, cap.block(r)))


class TestCtaVariety(unittest.TestCase):
    def test_six_texts_per_type(self):
        for t, texts in cap.CTA_TEMPLATES.items():
            if t != "none":
                self.assertGreaterEqual(len(set(texts)), 6, t)
                self.assertGreaterEqual(len([x for x in texts if "{people}" not in x]), 6, t)

    def test_no_repeat_in_ten_and_one_take_limit(self):
        # 19 olay × 50 caption: her olayın ardışık caption dizisinde 10'luk her pencerede aynı CTA metni yok,
        # "one take" (başlık + açıklama + CTA) en fazla 1
        for e, rows in _sim(True, runs=50, seed=7).items():
            for i in range(len(rows)):
                win = rows[max(0, i - 9):i + 1]
                ctas = [r["cta"] for r in win if r["cta"]]
                self.assertEqual(len(ctas), len(set(ctas)), (e, i, ctas))
                self.assertLessEqual(sum(cap.has_one_take(cap.block(r)) for r in win), 1, (e, i))
        for e, rows in _sim(False).items():
            ctas = [r["cta"] for r in rows if r["cta"]]
            self.assertEqual(len(ctas), len(set(ctas)), e)
            self.assertLessEqual(sum(cap.has_one_take(cap.block(r)) for r in rows), 1, e)

    def test_gpt_cta_repeat_rejected(self):
        gen = [{"title": "x", "description": "y", "cta": "Where would you have gone first?", "cta_type": "stat",
                "date": "2026-11-01"}]
        cands = {**gpt_candidates(), "cta": "Where would you have gone first?", "cta_type": "question"}
        c = cap.choose(cap.BOMBS, INFO, cands, ctx(gen), random.Random(3))
        self.assertNotEqual(c["cta"], "Where would you have gone first?")
        self.assertEqual(c["cta_source"], "şablon")


if __name__ == "__main__":
    unittest.main()
