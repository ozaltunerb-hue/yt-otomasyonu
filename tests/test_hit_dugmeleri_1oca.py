"""1 Oca 2027 (Bahadır): her ⭐ Hit kopyası / ⭐ Hit kalıbı / HAT 2 düğmesi doğru modu ve doğru coğrafya ekranını açar.

Hata: 22 Ara'da (aef6aa9) dolu Hit kopyası, dev dalganın "h1d" kodunu aldı; dev dalga düğmesi dolu ekranını açıyordu.
Test gerçek menüyü gezer, düğmelere bot.on_callback üzerinden basar ve ✅ Üret'e kadar gider (bot.produce taklit: Kie/GPT
çağrısı yok). Menüye yeni bir ⭐ düğme eklenirse BEKLENEN tablosuna da eklenmeli."""
import asyncio
import os
import sys
import unittest
from collections import Counter
from unittest.mock import AsyncMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bot   # noqa: E402  (event_structure döngüsünü doğru sırayla yükler)
import core.dalga24_menu as dm   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hat2 as h2   # noqa: E402
from test_tur29_infra import _context, _update   # noqa: E402

KOPYA, YAKLASMA = "⭐ Hit kopyası", "⭐ Hit kalıbı · Yaklaşma"
HORTUM, CADDE = "Tornado making landfall", "Tornado sweeps down a coastal avenue"
DALGA, SEL = "Tidal wave surges over a coastal city street", "Flash flooding in city streets"
ORMAN = "Wall of flames sweeps into a hillside neighborhood"
ATES = "Fire tornado tears across a burning roadside"
HELI = "Firefighting helicopter drops water on the flames racing toward a hillside neighborhood"
KUL, BOMBA = "Pyroclastic cloud races down into a village street", "Volcanic bombs slam into a village street"
DOLU = "Giant hail and a tornado under a green supercell"
# (ekran, düğme) → (üretime giden olay, mod anahtarı, değeri). Ekran: kategori kodu ya da olayın adı
BEKLENEN = {
    ("coastal_tornado_landfall", "⭐ Hit kopyası (hortum)"): (HORTUM, "hat1", "hortum"),
    ("coastal_tornado_landfall", "⭐ Hit kopyası (hortum cadde)"): (CADDE, "hat1", "cadde"),
    (HORTUM, YAKLASMA): (HORTUM, "hortum_yaklasma", True),
    (HORTUM, "⭐ Hit kopyası (hortum)"): (HORTUM, "hat1", "hortum"),
    (CADDE, YAKLASMA): (CADDE, "cadde_yaklasma", True),
    ("urban_city_disasters", "⭐ Hit kopyası (ani sel)"): (SEL, "hat1", "sel"),
    ("urban_city_disasters", "⭐ Hit kopyası (dev dalga)"): (DALGA, "hat1", "dalga"),
    (DALGA, "⭐ Hit kalıbı · 24 Eylül"): (DALGA, "dalga24", True),
    ("landslide_disasters", "⭐ Hit kopyası (köy çamur akıntısı)"):
        ("Mud and debris torrent tears through a hillside village", "hat1", "heyelan"),
    ("fire_disasters", "⭐ Hit kopyası (ateş hortumu)"): (ATES, "hat1", "ates"),
    ("fire_disasters", "⭐ Hit kopyası (orman yangını)"): (ORMAN, "hat1", "orman"),
    (ORMAN, YAKLASMA): (ORMAN, "orman_yaklasma", True),
    (ORMAN, KOPYA): (ORMAN, "hat1", "orman"),
    (ATES, "⭐ Hit kalıbı"): (ATES, "hit_env", "forest_edge"),
    (ATES, KOPYA): (ATES, "hat1", "ates"),
    (HELI, YAKLASMA): (HELI, "heli_yaklasma", True),
    (KUL, YAKLASMA): (KUL, "kul_yaklasma", True),
    ("volcano_disasters", "⭐ Hit kopyası (kül bulutu)"): (KUL, "hat1", "kul"),
    ("volcano_disasters", "⭐ Hit kopyası (volkan bombası)"): (BOMBA, "hat1", "bomba"),
    ("meteor_disasters", "⭐ Hit kopyası (meteor)"): ("Meteor slams into the sea off the coast", "hat1", "meteor"),
    ("yk", "🗼 Paris · Bir-Hakeim (Hat 2)"):
        ("Flooded Seine breaks the Bir-Hakeim metro bridge in Paris", "hat2", "paris_birhakeim"),
    ("h2", "🧊 DOLU · YEŞİL SUPERCELL"): (DOLU, "hat2", "dolu_supercell"),
    ("h2", "⭐ Hit kopyası (dolu) · HAT 1"): (DOLU, "hat1", "dolu"),
}


def _rows(kb) -> list[tuple[str, str]]:
    return [(b.text, b.callback_data) for r in kb.inline_keyboard for b in r] if kb else []


def _click(data: str) -> tuple[str, list[tuple[str, str]]]:
    upd = _update(data=data)
    asyncio.run(bot.on_callback(upd, _context()))
    call = upd.callback_query.edit_message_text.await_args
    return call.args[0], _rows(call.kwargs.get("reply_markup"))


def _secenek(label: str, data: str) -> bool:
    """Geri / İptal / kamera grup başlığı dışındaki düğmeler."""
    return "Geri" not in label and "İptal" not in label and data != f"{bot.CALLBACK_PREFIX}{bot.CAMERA_GROUP_HEADER}"


def _ekran(data: str) -> str:
    _, action, *args = data.split(":")
    if action == "d":
        return bot.DOMAIN_KEYS[int(args[0])]
    if action == "e":
        return bot.parse_selection(*args)[1]
    return "yk" if action == "ykm" else action


def menu_dugmeleri() -> dict:
    """/uret menüsünü gezer: {(ekran, düğme): callback_data}, bütün ⭐ düğmeler + HAT 2 düğmeleri."""
    out = {}
    for _, root in _rows(bot.domain_keyboard(bot.default_cfg())):
        if root.split(":")[1] == "t" or root.endswith(f":{bot.RANDOM_ID}"):
            continue
        for label, data in _click(root)[1]:
            if not _secenek(label, data) or data.endswith(f":{bot.RANDOM_ID}"):
                continue
            if label.startswith("⭐") or root == "uret:h2":
                out[(_ekran(root), label)] = data
                continue
            for label2, data2 in _click(data)[1]:
                if label2.startswith("⭐") or "Hat 2" in label2:
                    out[(_ekran(data), label2)] = data2
    return out


class TestHitDugmeleri(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        self.produce = AsyncMock()
        for name, value in (("produce", self.produce), ("_production_lock", asyncio.Lock()),
                            ("hat1_last_camera", AsyncMock(return_value=None)),
                            ("mod_last_camera", AsyncMock(return_value=None))):
            p = patch.object(bot, name, value)
            p.start()
            self.addCleanup(p.stop)

    def test_every_button_opens_its_own_mode(self):
        buttons = menu_dugmeleri()
        self.assertEqual(set(buttons), set(BEKLENEN))
        for (ekran, label), (event, key, value) in BEKLENEN.items():
            with self.subTest(ekran=ekran, dugme=label):
                text, rows = _click(buttons[(ekran, label)])
                if key == "hat1":   # başlık ve coğrafya ekranı modun kendisinin
                    m = h1.MODES[value]
                    self.assertEqual(text, f"{m['button']} · {h1.hat_label(value)}\nHangi coğrafya?")
                    self.assertTrue(m["button"].startswith(label.removesuffix(" · HAT 1")))
                    self.assertEqual([t for t, _ in rows[:-2]], [m["geos"][g]["button"] for g in h1.fitting_geos(value)])
                elif value == "dolu_supercell":
                    self.assertIn(f"{label}\nHangi coğrafya?", text)
                    self.assertEqual([t for t, _ in rows[:-2]], [g["button"] for g in h2.GEOS.values()])
                elif key == "dalga24":   # 1 Oca: ilk ekran onay değil, coğrafya seçimi
                    self.assertEqual(text, f"{label}\nHangi coğrafya?")
                    self.assertEqual([t for t, _ in rows], [dm.geo_button(g) for g in dm.geos()]
                                     + [bot.RANDOM_LABEL, "🔙 Geri"])
                else:
                    self.assertIn(label, text)
                for _ in range(5):   # ilk seçenekle ✅ Üret'e kadar
                    if any(t == "✅ Üret" for t, _ in rows):
                        break
                    text, rows = _click(next(d for t, d in rows if _secenek(t, d)))
                self.produce.reset_mock()
                _click(dict(rows)["✅ Üret"])
                self.produce.assert_awaited_once()
                self.assertEqual(self.produce.await_args.args[3], event)
                self.assertEqual(self.produce.await_args.kwargs.get(key), value)

    def test_dalga_geo_screen(self):
        """Hatanın kendisi: dev dalga düğmesi dolunun Dallas/Calgary/Oklahoma City ekranını açıyordu."""
        di = bot.DOMAIN_KEYS.index("urban_city_disasters")
        text, rows = _click(dict(_rows(bot.event_keyboard(di)))["⭐ Hit kopyası (dev dalga)"])
        self.assertTrue(text.startswith("⭐ Hit kopyası (dev dalga) · HAT 1"), text)
        self.assertEqual([t for t, _ in rows], ["🇺🇸 New York", "🇺🇸 San Francisco", "🇵🇹 Lizbon", "🇺🇸 Seattle", "🇧🇷 Rio",
                                               "🇦🇺 Sidney", bot.RANDOM_LABEL, "🔙 Geri"])

    def test_codes_are_unique(self):
        """İki mod aynı kısa kodu paylaşamaz (pasifler dahil); her kod kendi modunu açar."""
        for h in (h1, h2):
            tekrar = [c for c, n in Counter(m["code"] for m in h.MODES.values()).items() if n > 1]
            self.assertEqual(tekrar, [], h.__name__)
            for mod in h.active_modes():
                self.assertEqual(h.by_code(h.MODES[mod]["code"]), mod)


if __name__ == "__main__":
    unittest.main()
