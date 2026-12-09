#!/usr/bin/env python3
"""2 Ara 2026, Bahadır (toplu düzeltme): menü, ⭐ Hit kopyası (hortum) düğmesi. Ağ yok, Kie/GPT çağrısı yok.
Marina, kül bulutu v10 ve Onay iskelet satırı testleri ayrı dosyalarda (test_marina_2ara.py, test_hit_kopya_kul_v10.py,
test_onay_iskelet_2ara.py)."""
import os
import sys
import unittest
from unittest.mock import patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for p in (ROOT, os.path.join(ROOT, "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("KIE_API_KEY", "test")
os.environ.setdefault("OPENAI_API_KEY", "test")
os.environ.setdefault("NOTION_SOCIAL_TOKEN", "test")
os.environ.setdefault("NOTION_DB_YOUTUBE_OTOMASYON", "test")

import core.event_structure as es   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.skeleton_pipeline as sk   # noqa: E402


class TestMenu(unittest.TestCase):
    """Madde 1: Kovalamaca + Hortum (deneme) ve Özgürlük Anıtı hortumu menüde yok; kod pasif, yerinde."""

    @classmethod
    def setUpClass(cls):
        import bot
        cls.bot = bot
        cls.di = bot.DOMAIN_KEYS.index("coastal_tornado_landfall")

    def _texts(self):
        return [b.text for row in self.bot.event_keyboard(self.di).inline_keyboard for b in row]

    def test_buttons_gone(self):
        texts = self._texts()
        self.assertNotIn("🚓 Kovalamaca + Hortum (deneme)", texts)
        self.assertNotIn("🗽 Özgürlük Anıtı hortumu", texts)

    def test_code_passive(self):
        self.assertFalse(hp.KOVALAMACA_MENU_AKTIF)
        self.assertIn(es.LIBERTY, sk.MENU_HIDDEN_EVENTS)
        self.assertNotIn(es.LIBERTY, sk.DISABLED_EVENTS)   # kilit/snapshot aynen
        self.assertIn(es.LIBERTY, sk.EVENT_SKELETONS)
        self.assertEqual(self.bot.EVENT_LABELS[es.LIBERTY], "🗽 Özgürlük Anıtı hortumu")
        self.assertTrue(hp.kovalamaca_parts())

    def test_random_event_never_liberty(self):
        self.assertNotIn(es.LIBERTY, sk.skeleton_events("coastal_tornado_landfall"))


class TestHortumHitButton(unittest.TestCase):
    """Madde 4: ⭐ Hit kopyası (hortum) 🌪️ Kıyı Hortumu olay menüsünde (önce yalnız karaya vurur onay ekranındaydı)."""

    @classmethod
    def setUpClass(cls):
        import bot
        cls.bot = bot
        cls.di = bot.DOMAIN_KEYS.index("coastal_tornado_landfall")

    def test_button_in_event_menu(self):
        rows = self.bot.event_keyboard(self.di).inline_keyboard
        btn = [b for row in rows for b in row if b.text == "⭐ Hit kopyası (hortum)"]
        self.assertEqual(len(btn), 1)
        eid = self.bot.domain_events("coastal_tornado_landfall").index(es.LANDFALL)
        # 9 Ara (Hat 1): kategori menüsündeki düğme core/hat1.py'ye bağlı; eski hkh adımları kodda duruyor
        self.assertEqual(btn[0].callback_data, f"{self.bot.CALLBACK_PREFIX}h1m:h1h")
        self.assertEqual(self.bot.parse_selection(str(self.di), str(eid)), ("coastal_tornado_landfall", es.LANDFALL))

    def test_only_coastal_tornado(self):
        for di, d in enumerate(self.bot.DOMAIN_KEYS):
            if not self.bot.domain_active(d) or d == "coastal_tornado_landfall":
                continue
            texts = [b.text for row in self.bot.event_keyboard(di).inline_keyboard for b in row]
            self.assertNotIn("⭐ Hit kopyası (hortum)", texts)

    def test_confirm_screen_button_kept(self):
        texts = [b.text for row in self.bot.hortum_confirm_keyboard(str(self.di), "0").inline_keyboard for b in row]
        self.assertIn("⭐ Hit kopyası (hortum)", texts)

    def test_geo_menu(self):
        kb = self.bot.hit_kopya_hortum_geo_keyboard(str(self.di), "0")
        datas = [b.callback_data for row in kb.inline_keyboard for b in row]
        self.assertIn(f"{self.bot.CALLBACK_PREFIX}hkh:{self.di}:0:G1", datas)
        self.assertIn(f"{self.bot.CALLBACK_PREFIX}hkh:{self.di}:0:r", datas)


if __name__ == "__main__":
    unittest.main()
