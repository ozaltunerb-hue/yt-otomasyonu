#!/usr/bin/env python3
"""
DeepMyster Telegram tetikleyici (python-telegram-bot, polling).

  /uret → 7 kategori butonu (+ 🔍 Ayrıntı / ✋ Onay aç-kapa) → kategorinin olay butonları (+ 🎲 Rastgele,
        🔙 Geri) → onay mesajı (kategori + olay + mod + tahmini maliyet) → ✅ Üret ile main.run_pipeline.
        Olay zorunlu olay olarak gider; ortam/gemi/kamera otomatik.
  Modlar (TUR 29): 🧪 TEST varsayılan, her açılışta TEST. Hat yayınla birebir aynı, sadece YouTube atlanır.
        /yayin + onay butonu ile YAYIN; settings.PUBLISH_LOCKED açılmadan YAYIN'a geçilemez.
  🔍 Ayrıntı: seçim, 5 aday, seçilen, simplifier, Kie'ye giden TAM prompt (4096'yı aşan mesaj bölünür).
  ✋ Onay: Kie'ye göndermeden önce "✅ Kie'ye gönder / ❌ İptal". Onaysız ücretli çağrı yok.
  Video altında 👍/👎 → Notion "Puan". Açılışta restart'tan kalan task'lar kurtarılır.
  Teslim güvencesi (14 Eki): Telegram gönderimleri ağ hatasında yeniden denenir; video teslim edilemezse Notion
        "⚠️ Teslim edilemedi" olur, "🔁 Yeniden gönder" düğmesi ve /teslim komutu Kie'ye çağrı yapmadan arşivden ya
        da Kie linkinden yeniden gönderir; açılışta son 24 saatin teslim edilmemiş kayıtları kurtarılır.

Kurallar:
  - Sadece TELEGRAM_CHAT_ID'deki sohbete cevap verir; diğerleri sessizce yok sayılır.
  - Aynı anda tek üretim (kilit). Meşgulken gelen seçim "üretim sürüyor" cevabı alır.
  - Açılışta bekleyen eski güncellemeler atılır: restart, eski bir buton basışını
    ücretli üretime çevirmez.
  - Token ve chat ID sadece ortamdan (.env / Railway Variables) okunur.

Çalıştırma: python bot.py   (Railway start komutu)
"""
from __future__ import annotations

import asyncio
import concurrent.futures
import html
import json
import random
import os
import secrets
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import httpx
from telegram import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.error import BadRequest, NetworkError
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

import main as pipeline
from config import settings
from core.creative_engine import DOMAIN_ATTRIBUTES, SIDE_LAUNCH_EVENT
from core.skeleton_pipeline import REGION_VIEW_EVENTS, REGION_VIEWS, domain_active, skeleton_events
from core.trace_format import format_final_prompt, format_generation, sections_to_text, split_message
from infrastructure.archive import update_meta
from infrastructure.notion_logger import (NotionTracker, STATUS_COMPLETED, STATUS_TEST_DONE, STATUS_UNDELIVERED,
                                          STATUS_UPLOAD_FAILED, _rt)
from infrastructure.video_downloader import cleanup_video, download_video
from infrastructure.run_status import status
from logger import get_logger

log = get_logger("DeepMysterBot")

# Buton etiketleri; anahtarlar MARITIME_INSPIRATION_DOMAINS ile birebir (test_telegram_bot denetler)
DOMAIN_LABELS = {
    "ferry_operations": "⛴️ Feribot",
    "shipyard_and_drydock_engineering": "🏗️ Tersane",
    "marina_and_yacht_operations": "⛵ Marina & Yat",
    "cruise_ship_operations": "🚢 Kruvaziyer",
    "coastal_tornado_landfall": "🌪️ Kıyı Hortumu",
    "urban_city_disasters": "🏙️ Şehir Afeti",
    "open_beach_coastal_events": "🏖️ Plaj & Sahil",
    "landslide_disasters": "⛰️ Heyelan",   # 2 Eki, Bahadır (TASLAK olaylar)
    "fire_disasters": "🔥 Yangın",          # 8 Eki, Bahadır (TASLAK olaylar)
    "volcano_disasters": "🌋 Volkan",       # 10 Eki, Bahadır (TASLAK olaylar)
    "avalanche_disasters": "❄️ Çığ",         # 13 Eki, Bahadır (TASLAK olaylar)
    "earthquake_disasters": "🏚️ Deprem",      # 14 Eki, Bahadır (TASLAK olaylar)
    "meteor_disasters": "☄️ Meteor",          # 29 Eki, Bahadır (TASLAK olay)
}

# Olay butonları; anahtarlar DOMAIN_ATTRIBUTES "events" ile birebir (test_telegram_bot denetler)
EVENT_LABELS = {
    # Feribot
    "Lashing chain snaps and a parked car breaks loose": "⛓️ Zincir kopar, araç kayar",
    "Loading ramp hinge snaps and the ramp drops": "🚧 Rampa menteşesi kopar",
    "Green wave breaks over the rail onto the vehicle deck": "🌊 Dalga araç güvertesine vurur",
    # Tersane
    SIDE_LAUNCH_EVENT: "🚢 Yandan suya indirme",
    "Restraining cable snaps during slipway launch": "🪢 Kızak halatı kopar",
    "Keel blocks collapse under the launching hull": "🧱 Omurga takozları çöker",
    "Drydock flood gate bursts open": "💦 Havuz kapağı patlar",
    "Timber shores snap and the hull tips on its keel blocks": "🪵 Destek kütükleri kırılır",
    "Crane sling snaps while lowering the hull into the water": "🏗️ Vinç askısı kopar",
    # Marina & Yat
    "Mooring line snaps in a storm gust": "🪢 Halat fırtınada kopar",   # 1 Eki: iskelet dışı, menüde görünmez
    "Yacht loses control and rams moored boats in the marina": "🛥️ Yat kontrolsüz marinaya dalar",   # 1 Eki: iskelet dışı, menüde görünmez
    "Jammed throttle sends the boat careening": "🚤 Gaz kolu takılır",
    "Storm surge wave lifts and buckles the floating pontoon": "🌊 Dalga yüzer iskeleyi büker",
    "Passing boat's wake slams the boat sideways": "💥 Geçen teknenin dalgası çarpar",
    # Kruvaziyer
    "Mooring line snaps and whips across the quay": "🪢 Halat kopar, rıhtımı savurur",
    "Gangway tears loose as the hull surges": "🪜 Yolcu köprüsü kopar",
    "Rogue wave breaks over the rail onto the pool deck": "🌊 Dev dalga havuz güvertesinde",
    "Heavy roll tilts the deck and sends loungers sliding": "↔️ Yalpa şezlongları kaydırır",
    # Kıyı Hortumu
    "Tornado forming offshore": "🌪️ Açıkta hortum oluşur",
    "Tornado approaching coastline": "🌪️ Hortum kıyıya yaklaşır",
    "Tornado making landfall": "🌪️ Hortum karaya vurur",
    "Coastal evacuation": "🏃 Kıyı tahliyesi",
    "Waterfront disruption": "🏚️ Sahil şeridi karışır",
    "Tornado rain bands and flying debris lash the waterfront": "🌧️ Yağmur ve uçan enkaz",
    # 4 Eki (TASLAK): yapılandırılmış hat hortum olayları
    "Tornado crosses a marina quay": "🌪️ Hortum marina rıhtımını geçer",
    "Tornado sweeps down a coastal avenue": "🌪️ Hortum sahil caddesini süpürür",
    "Tornado tears past the Statue of Liberty into Battery Park": "🗽 Özgürlük Anıtı hortumu",   # 4 Kas, Bahadır
    "Coastal debris movement": "🪨 Kıyıda enkaz savrulur",
    "Marina equipment reacting to severe weather": "⚓ Marina ekipmanı savrulur",
    # Şehir Afeti
    "Severe storm hitting downtown": "⛈️ Şehir merkezine fırtına",
    "Flash flooding in city streets": "🌊 Caddelerde ani sel",
    "Storm gust tears signs and scaffolding loose downtown": "🪧 Tabela ve iskele uçar",
    "Tidal wave surges over a coastal city street": "🌊 Kıyı şehrinde dev dalga baskını",
    "Falling outdoor objects caused by severe weather": "🧱 Yukarıdan nesneler düşer",
    "Sudden coastal storm reaching the urban district": "🌀 Kıyı fırtınası şehre ulaşır",
    "Major weather event disrupting city traffic": "🚗 Trafik felç olur",
    "Heavy rain overwhelming city streets": "🌧️ Sağanak caddeleri basar",
    # Plaj & Sahil
    "Tornado approaching an open beach": "🌪️ Hortum plaja yaklaşır",
    "Sudden extreme storm hitting the beach": "⛈️ Plaja ani fırtına",
    "Storm gust rips umbrellas and beach chairs into the air": "⛱️ Şemsiyeler havaya uçar",
    "Large waves reaching the beach": "🌊 Dev dalgalar plaja ulaşır",
    "Severe storm disrupting a beachfront area": "🌬️ Sahil şeridinde fırtına",
    "Beach evacuation during extreme weather": "🏃 Plaj tahliyesi",
    "Coastal flooding reaching the beachfront": "💧 Sel sahile ulaşır",
    # Heyelan (2 Eki, Bahadır; TASLAK)
    "Mudslide pours down a hillside street": "🌧️ Yamaç sokağına çamur seli",
    "Rain-soaked slope collapses onto a roadside": "⛰️ Yamaç çökmesi yola iner",
    "Mud and debris torrent tears through a hillside village": "🏘️ Köy yamacından çamur akıntısı",
    # Yangın (8 Eki, Bahadır; TASLAK)
    "Wall of flames sweeps into a hillside neighborhood": "🔥 Orman yangını mahalleye ulaşır",
    "Flames race up a tower facade": "🔥 Apartman cephe yangını",
    "Fire tornado tears across a burning roadside": "🔥 Ateş hortumu",
    "Firefighting helicopter drops water on the flames racing toward a hillside neighborhood": "🔥 Yangın söndürme helikopteri",   # 10 Eki
    # Volkan (10 Eki, Bahadır; TASLAK). Olay 1 düğmesi 40 karakter sınırı için kısaldı
    "Volcano erupts and a shockwave blows out windows": "🌋 Patlama şok dalgası camları kırıyor",
    "Pyroclastic cloud races down into a village street": "🌋 Kül bulutu köyü sarıyor",
    "Volcanic bombs slam into a village street": "🌋 Volkan bombaları çatıları deliyor",
    # Çığ (13 Eki, Bahadır; TASLAK). Bahadır'ın kısa adları: koy, kayak, orman
    "Avalanche slams into a mountain village": "🏔️ Çığ köyü yutuyor",
    "Avalanche crashes down onto a ski lodge": "⛷️ Çığ kayak merkezine iniyor",
    "Avalanche rips through a pine forest into a valley": "🌲 Çığ ormandan vadiye iniyor",
    # Deprem (14 Eki, Bahadır; TASLAK). Bahadır'ın anahtarları: apartment, old stone
    "Earthquake collapses an apartment block": "🏢 Apartman bloğu çöküyor",
    "Earthquake collapses a row of old stone houses": "🧱 Eski sokak çöküyor",
    # Meteor (29 Eki, Bahadır; TASLAK)
    "Meteor slams into the sea off the coast": "☄️ Denize dev meteor düşer",
}
RANDOM_LABEL = "🎲 Rastgele"
# Bölge görünümü menüsü (1 Eki, Bahadır): sadece REGION_VIEW_EVENTS (sel, kıyı dalga). Bayrak emojisi yok.
# Kısa kod = REGION_VIEWS sırası (0-5); 🎲 Rastgele = LRU.
VIEW_LABELS = {
    "gulf_metropolis": "🏜️ Körfez metropolü",
    "north_african_coast": "🌴 Kuzey Afrika kıyısı",
    "us_coastal_town": "🏖️ ABD kıyı kasabası",
    "north_european_seaside": "🏘️ Kuzey Avrupa sahili",
    "riviera": "🏛️ Fransız rivierası",
    "east_asian_coast": "🏙️ Doğu Asya kıyısı",
}
VIEW_KEYS = list(REGION_VIEWS)
if set(VIEW_LABELS) != set(VIEW_KEYS):
    raise RuntimeError(f"VIEW_LABELS görünümlerle uyuşmuyor: {set(VIEW_LABELS) ^ set(VIEW_KEYS)}")
VIEW_RANDOM_LABEL = "🎲 Rastgele (sıradaki görünüm)"
# Video başı ~175 Kie kredisi (BASLANGIC.md, 2026-09 ölçümü) + birkaç GPT çağrısı
ESTIMATED_COST = "~175 Kie kredisi + birkaç GPT çağrısı"

# Callback verisi kısa ID'lerle (Telegram 64 bayt sınırı): domain ve olay listedeki sıra numarası.
#   uret:d:<di>         → olay menüsü        uret:e:<di>:<ei|r> → onay mesajı (şehir olayında bölge menüsü)
#   uret:v:<di>:<ei>:<vi|r> → bölge seçildi, onay mesajı (sadece REGION_VIEW_EVENTS)
#   uret:ok:<di>:<ei|r>[:<vi|r>] → üretimi başlat     uret:back → kategori menüsü    uret:x → iptal
#   uret:t:<d|o>        → 🔍 Ayrıntı / ✋ Onay aç-kapa        uret:y:<ok|no> → yayın moduna geçiş onayı
#   uret:ap:<token>:<y|n> → Kie gönderim onayı               uret:r:<sayfa>:<g|b> → 👍 / 👎 puan
# Sıra değişirse eski butonun olayı kayar; onay mesajı olayı gösterdiği için fark edilmeden üretim başlamaz.
# 29 Eki: pasif kategoriler (skeleton_pipeline.DISABLED_DOMAINS) menüde yok ve seçilemez; sıra numaraları değişmez (DOMAIN_KEYS
# tüm kategoriler), yeni kategori sona eklenir.
CALLBACK_PREFIX = "uret:"
RANDOM_ID = "r"
DOMAIN_KEYS = list(DOMAIN_LABELS)
TELEGRAM_VIDEO_LIMIT = 50 * 1024 * 1024   # Bot API dosya gönderim sınırı
BUSY_TEXT = "⏳ Üretim sürüyor, bitince tekrar dene."
APPROVAL_TIMEOUT = 30 * 60   # ✋ Onay bu sürede gelmezse Kie'ye gönderilmez
APPROVAL_LOCKED_TEXT = "✋ Onay zorunlu: Kie'ye hiçbir istek Onay gösterilip ✅ basılmadan gitmez."   # 16 Ara (4)
MODE_TEST, MODE_PUBLISH = pipeline.MODE_TEST, pipeline.MODE_PUBLISH
RATINGS = {"g": ("iyi", "👍"), "b": ("kötü", "👎")}
BOT_COMMANDS = [
    BotCommand("uret", "Kategori ve olay seçip video üret"),
    BotCommand("test", "🧪 TEST moduna geç (YouTube'a yüklenmez)"),
    BotCommand("yayin", "📢 Yayın moduna geç (onaylı; şu an kilitli)"),
    BotCommand("teslim", "🔁 Teslim edilemeyen videoları yeniden gönder"),
    BotCommand("kayitli", "💾 Kayıtlı prompt'lar (yeni ✋ Onay ile aynen)"),   # 16 Ara (Aşama 6d)
]

# ── Teslim güvencesi (14 Eki 2026, Bahadır) ────────────────────────────────────────────────────────────────────────
# Olay: 14 Eki 09:31 çığ köyü videosu Kie'de üretildi ama Telegram'a gelmedi. "🧪 TEST üretimi tamamlandı" mesajı
# Telegram'a bağlanırken httpx.ConnectError ile düştü, hata yakalanmadığı için deliver_video hiç çalışmadı.
# Telegram çağrıları ağ hatasında (NetworkError, TimedOut, httpx bağlantı hatası) ilk denemeden sonra bu aralıklarla
# yeniden denenir; BadRequest (geçersiz istek) yeniden denenmez. Her gönderim ayrı korunur, biri diğerini kesmez.
SEND_RETRY_DELAYS = (2, 5, 10)
# Bağlantı bekleme süresi 5 sn -> 20 sn (ConnectError TLS el sıkışmasında çıktı); okuma/yazma makul sınırda
CONNECT_TIMEOUT = 20.0
READ_TIMEOUT = 20.0
WRITE_TIMEOUT = 30.0
POOL_TIMEOUT = 10.0
RECOVERY_WINDOW = timedelta(hours=24)   # açılış kurtarması: son 24 saat
RESEND_WINDOW = timedelta(days=15)      # /teslim: Kie linkinin ömrü (~15 gün)
NO_UNDELIVERED_TEXT = "✅ Teslim edilemeyen kayıt yok."

_production_lock = asyncio.Lock()


def default_cfg(mode: str = MODE_TEST) -> dict:
    """Mod ayarları. TEST: 🔍 Ayrıntı ve ✋ Onay açık. YAYIN: ikisi kapalı. Bot her açılışta TEST'le başlar."""
    # 16 Ara 2026 (4), Bahadır: ✋ Onay her modda zorunlu (YAYIN dahil); Kie istemcisi de ✅ izni olmadan çağrı atmaz
    return {"mode": mode, "detail": mode == MODE_TEST, "approval": True}


def load_telegram_config() -> tuple[str, int]:
    """TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID. Eksik/bozuksa açık mesajla durur."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        raise SystemExit("TELEGRAM_BOT_TOKEN ve TELEGRAM_CHAT_ID ortam değişkenleri gerekli (.env / Railway Variables).")
    try:
        return token, int(chat_id)
    except ValueError:
        raise SystemExit(f"TELEGRAM_CHAT_ID sayı olmalı, gelen: {chat_id!r}")


def is_authorized(update: Update, allowed_chat_id: int) -> bool:
    chat = update.effective_chat
    return chat is not None and chat.id == allowed_chat_id


def domain_events(domain: str) -> list[str]:
    """Menüdeki olaylar. creative (varsayılan) ve skeleton hatlarında aynı 22 olay; eski hatta hepsi."""
    if settings.PROMPT_PIPELINE in ("creative", "skeleton"):
        return skeleton_events(domain)
    return DOMAIN_ATTRIBUTES[domain]["events"]


def _onoff(v: bool) -> str:
    return "AÇIK" if v else "KAPALI"


def mode_label(mode: str) -> str:
    return "🧪 TEST (YouTube'a yüklenmez)" if mode == MODE_TEST else "📢 YAYIN"


def menu_text(cfg: dict) -> str:
    return (f"Mod: {mode_label(cfg['mode'])}\n🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n\n"
            "Hangi kategori?")


def domain_keyboard(cfg: dict | None = None) -> InlineKeyboardMarkup:
    buttons = [InlineKeyboardButton(label, callback_data=f"{CALLBACK_PREFIX}d:{i}")
               for i, (d, label) in enumerate(DOMAIN_LABELS.items()) if domain_active(d)]   # 29 Eki: pasif yok
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    # 15 Kas: ❄️ Donduran fırtına, kod hikâyeli ayrı kategori (normal havuzda yok; sıra numaraları değişmez)
    # 3 Ara 2026 (son küçük düzeltme, madde 1): menüden kalktı (hp.DONMA_MENU_AKTIF False); kod pasif kalır
    if _hp().DONMA_MENU_AKTIF:
        rows.append([InlineKeyboardButton(DONMA_CATEGORY_BUTTON, callback_data=f"{CALLBACK_PREFIX}df")])
    # 15 Kas (4): 🌀 Kasırga, kod hikâyeli ayrı kategori (normal havuzda yok; sıra numaraları değişmez)
    # 17 Ara: simge kuralıyla dört coğrafya da pasif, kasırga menüden kalktı (hp.KASIRGA_MENU_AKTIF False; kod durur)
    if _hp().KASIRGA_MENU_AKTIF:
        rows.append([InlineKeyboardButton(KASIRGA_CATEGORY_BUTTON, callback_data=f"{CALLBACK_PREFIX}ks")])
    # 17 Kas: 🌍 Yer yarılması, kod hikâyeli ayrı kategori (normal havuzda yok; sıra numaraları değişmez)
    rows.append([InlineKeyboardButton(YER_YARILMASI_CATEGORY_BUTTON, callback_data=f"{CALLBACK_PREFIX}yy")])
    # 27 Kas: 💧 Baraj, kod hikâyeli ayrı kategori (normal havuzda yok; sıra numaraları değişmez)
    rows.append([InlineKeyboardButton(BARAJ_CATEGORY_BUTTON, callback_data=f"{CALLBACK_PREFIX}bj")])
    # 8 Ara: 🆕 Yeni, 6 kod hikâyeli yeni kategori tek başlık altında (normal havuzda yok; sıra numaraları değişmez)
    rows.append([InlineKeyboardButton(YENI_CATEGORY_BUTTON, callback_data=f"{CALLBACK_PREFIX}yk")])
    # 16 Ara (Aşama 9): 🆕 Hat 2 test modları (core/hat2.py)
    rows.append([InlineKeyboardButton(HAT2_CATEGORY_BUTTON, callback_data=f"{CALLBACK_PREFIX}h2")])
    if cfg is not None:
        rows.append([InlineKeyboardButton(f"🔍 Ayrıntı: {_onoff(cfg['detail'])}", callback_data=f"{CALLBACK_PREFIX}t:d"),
                     InlineKeyboardButton(f"✋ Onay: {_onoff(cfg['approval'])}", callback_data=f"{CALLBACK_PREFIX}t:o")])
    return InlineKeyboardMarkup(rows)


def event_keyboard(di: int) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(EVENT_LABELS[e], callback_data=f"{CALLBACK_PREFIX}e:{di}:{ei}")]
            for ei, e in enumerate(domain_events(DOMAIN_KEYS[di]))]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}e:{di}:{RANDOM_ID}")])
    # 9 Ara: HAT 1. Kategorinin ⭐ Hit kopyası düğmeleri core/hat1.py'ye bağlı (eski hks/hkk/hkh adımları kodda duruyor,
    # menüde yok). Düğme yalnız modun olayı kategoride aktifse görünür
    for hm in hat1_modes_for(DOMAIN_KEYS[di]):
        rows.append([InlineKeyboardButton(_h1().MODES[hm]["button"],
                                          callback_data=f"{CALLBACK_PREFIX}h1m:{_h1().MODES[hm]['code']}")])
    if kovalamaca_available(DOMAIN_KEYS[di]):   # 1 Ara (3): 🚓 Kovalamaca + Hortum (deneme), yalnız Kıyı Hortumu
        rows.append([InlineKeyboardButton(_hp().KOVALAMACA_BUTTON, callback_data=f"{CALLBACK_PREFIX}kv")])
    for kind in ATES_TAHLIYE_ACTIONS.values():   # 2 Ara (7): 🔥 Mahalle / 🚁 Helikopter tahliyesi, yalnız Yangın
        if ates_tahliye_available(DOMAIN_KEYS[di], kind):
            rows.append([InlineKeyboardButton(_at().MODES[kind]["button"],
                                              callback_data=f"{CALLBACK_PREFIX}{ATES_TAHLIYE_CODES[kind]}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}back")])
    return InlineKeyboardMarkup(rows)


def view_keyboard(di: str, ei: str) -> InlineKeyboardMarkup:
    """Bölge adımı: 🎲 Rastgele, 6 görünüm, ⬅️ Geri (olay menüsüne)."""
    buttons = [InlineKeyboardButton(VIEW_LABELS[v], callback_data=f"{CALLBACK_PREFIX}v:{di}:{ei}:{vi}")
               for vi, v in enumerate(VIEW_KEYS)]
    rows = [[InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}v:{di}:{ei}:{RANDOM_ID}")]]
    rows += [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton("⬅️ Geri", callback_data=f"{CALLBACK_PREFIX}d:{di}")])
    return InlineKeyboardMarkup(rows)


def parse_view(vid: str) -> tuple[bool, str | None]:
    """Kısa kod → (geçerli mi, görünüm). 'r' = rastgele (None)."""
    if vid == RANDOM_ID:
        return True, None
    if vid.isdigit() and int(vid) < len(VIEW_KEYS):
        return True, VIEW_KEYS[int(vid)]
    return False, None


def view_label(view: str | None) -> str:
    return VIEW_LABELS[view] if view else VIEW_RANDOM_LABEL


def confirm_keyboard(di: str, eid: str, vid: str | None = None) -> InlineKeyboardMarkup:
    tail = f":{vid}" if vid is not None else ""
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}ok:{di}:{eid}{tail}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


# ── ⭐ Hit kalıbı (12 Kas 2026, Bahadır): hit videonun prompt çerçevesi, olaylar havuzdan. Sadece hp.HIT_ACTIVE_EVENTS
# (ateş hortumu); kül bulutu ve orman metinleri core/hit_prompts.py'de kayıtlı, butonları yok.
HIT_BUTTON = "⭐ Hit kalıbı"


def _hp():
    import core.hit_prompts as hp   # geç import: event_structure döngüsel import sırası
    return hp


def hit_confirm_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    """Normal onay (✅ Üret / ❌ İptal) + altta ⭐ Hit kalıbı."""
    rows = [list(r) for r in confirm_keyboard(di, eid).inline_keyboard]
    row = [InlineKeyboardButton(HIT_BUTTON, callback_data=f"{CALLBACK_PREFIX}h:{di}:{eid}")]
    sel = parse_selection(di, eid)
    # 16 Kas: ⭐ Hit kalıbı · Yaklaşma (ateş hortumu) menüden kalktı (APPROACH_MENU = False); kodu ve ya/yav/yaok adımları
    # duruyor. Yerine ⭐ Hit kopyası
    if APPROACH_MENU and sel is not None and _hp().yaklasma_is_active(sel[1]):
        row.append(InlineKeyboardButton(APPROACH_BUTTON, callback_data=f"{CALLBACK_PREFIX}ya:{di}:{eid}"))
    if sel is not None and _hp().hit_kopya_is_active(sel[1]):   # 16 Kas: ⭐ Hit kopyası (ateş hortumu)
        row.append(InlineKeyboardButton(HIT_KOPYA_BUTTON, callback_data=f"{CALLBACK_PREFIX}h1m:h1a"))   # 9 Ara: Hat 1
    rows.append(row)
    return InlineKeyboardMarkup(rows)


def hit_env_keyboard(di: str, eid: str, event: str) -> InlineKeyboardMarkup:
    import core.event_structure as es
    rows = [[InlineKeyboardButton(f"{es.FIRE_TOR_ENVS[e]['label']} ({e})",
                                  callback_data=f"{CALLBACK_PREFIX}hv:{di}:{eid}:{i}")]
            for i, e in enumerate(_hp().envs(event))]
    rows.append([InlineKeyboardButton("⬅️ Geri", callback_data=f"{CALLBACK_PREFIX}e:{di}:{eid}")])
    return InlineKeyboardMarkup(rows)


def hit_produce_keyboard(di: str, eid: str, k: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}hok:{di}:{eid}:{k}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def parse_hit(di_raw: str, eid: str, k: str | None = None) -> tuple[str, str, str | None] | None:
    """Kısa ID → (domain, olay, ortam). Olay hit kalıbı açık olmalı; k verilmişse ortam sırası. Geçersizse None."""
    sel = parse_selection(di_raw, eid)
    if sel is None or sel[1] is None or not _hp().is_active(sel[1]):
        return None
    if k is None:
        return sel[0], sel[1], None
    envs = _hp().envs(sel[1])
    if not k.isdigit() or int(k) >= len(envs):
        return None
    return sel[0], sel[1], envs[int(k)]


def hit_confirm_text(domain: str, event: str, env: str, cfg: dict | None = None) -> str:
    import core.event_structure as es
    hp = _hp()
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {HIT_BUTTON} (kaynak: {hp.HIT_PROMPTS[event]['source']})\n"
            f"Ortam: {es.FIRE_TOR_ENVS[env]['label']} ({env})\n"
            "Kamera, kadraj, stil ve kural cümleleri hit prompt'taki gibi birebir; açılış, insan cümlesi, araç ve "
            "4-9s / 9-15s olayları havuzdan (hit'in kendi çifti T4+U11 hiç gelmez). Hikâye için GPT çağrılmaz.")


# ── ⭐ Hit kalıbı · Yaklaşma (12 Kas 2026 (3), Bahadır): tehdit uzaktan cadde boyunca kameraya doğru gelir, final hemen
# alttaki evde. Hikâye tamamen koddan (core/hit_prompts.py YAKLASMA_ATES_HORTUMU), GPT yok. Adımlar: ya → yav → yaok
APPROACH_BUTTON = "⭐ Hit kalıbı · Yaklaşma"
APPROACH_MENU = False   # 16 Kas: menüde yok (pasif); True yaparsan buton geri gelir


def approach_env_keyboard(di: str, eid: str, event: str) -> InlineKeyboardMarkup:
    import core.event_structure as es
    rows = [[InlineKeyboardButton(f"{es.FIRE_TOR_ENVS[e]['label']} ({e})",
                                  callback_data=f"{CALLBACK_PREFIX}yav:{di}:{eid}:{i}")]
            for i, e in enumerate(_hp().yaklasma_envs(event))]
    rows.append([InlineKeyboardButton("⬅️ Geri", callback_data=f"{CALLBACK_PREFIX}e:{di}:{eid}")])
    return InlineKeyboardMarkup(rows)


def approach_produce_keyboard(di: str, eid: str, k: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}yaok:{di}:{eid}:{k}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def parse_approach(di_raw: str, eid: str, k: str | None = None) -> tuple[str, str, str | None] | None:
    """Kısa ID → (domain, olay, ortam). Olayda Yaklaşma modu açık olmalı; k verilmişse ortam sırası. Geçersizse None."""
    sel = parse_selection(di_raw, eid)
    if sel is None or sel[1] is None or not _hp().yaklasma_is_active(sel[1]):
        return None
    if k is None:
        return sel[0], sel[1], None
    envs = _hp().yaklasma_envs(sel[1])
    if not k.isdigit() or int(k) >= len(envs):
        return None
    return sel[0], sel[1], envs[int(k)]


def approach_confirm_text(domain: str, event: str, env: str, cfg: dict | None = None) -> str:
    import core.event_structure as es
    hp = _hp()
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {APPROACH_BUTTON}\n"
            f"Ortam: {es.FIRE_TOR_ENVS[env]['label']} ({env})\n"
            "Kamera: " + ("takip (yaklaşan hortumu yavaşça takip eder)" if hp.YAKLASMA_KAMERA_TAKIP else "sabit")
            + f"\nHortum tarifi: {hp.YAKLASMA_TARIF}\n"
            "Hortum caddenin ucundan kameraya doğru gelir, 4-9s orta O1-O5, final terasın hemen altındaki evde "
            "(Y1-Y4). Coğrafya (G1-G5), orta/final kodu ve kelime sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz.")


# ── ⭐ Hit kopyası (ateş hortumu) (16 Kas 2026, Bahadır): 5 Kas 00:13 üretiminin (6 Kas paylaşımı) Kie prompt'u
# kelimesi kelimesine (core/hit_prompts.py HIT_KOPYA_ATES). GPT yok. 26 Kas v3: coğrafya menüsü. Adımlar: hk (H1-H5 +
# 🎲 Rastgele + 🔙 Geri) → hk:<di>:<eid>:<Hx|r> (onay metni) → hkok:<di>:<eid>:<Hx|r> (üretim). Kie yine ✋ Onay'a bağlı
HIT_KOPYA_BUTTON = "⭐ Hit kopyası"


def parse_hit_kopya_geo(gid: str) -> tuple[bool, str | None]:
    """Kısa kod → (geçerli mi, H). 'r' = 🎲 Rastgele (None). Eski G1-G6 düğmeleri geçersiz."""
    if gid == RANDOM_ID:
        return True, None
    if gid in _hp().hit_kopya_menu_geos():   # 1 Ara v4: H2-H5
        return True, gid
    return False, None


def hit_kopya_geo_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    """v3: H1-H5 (okunur ad) + 🎲 Rastgele (son 2 coğrafya elenir) + 🔙 Geri (ateş hortumu onay ekranına)."""
    hp = _hp()
    buttons = [InlineKeyboardButton(hp.hit_kopya_menu_label(g), callback_data=f"{CALLBACK_PREFIX}hk:{di}:{eid}:{g}")
               for g in hp.hit_kopya_menu_geos()]   # 1 Ara v4: H2-H5
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}hk:{di}:{eid}:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}e:{di}:{eid}")])
    return InlineKeyboardMarkup(rows)


def hit_kopya_geo_label(geo: str | None) -> str:
    hp = _hp()
    if hp.hit_kopya_ates_surum() == "v4":   # 1 Ara: çeşitlilik sürümü
        return hp.hit_kopya_menu_text(geo) if geo else f"🎲 Rastgele (son {hp.DIV_GEO_BLOCK} coğrafya elenir)"
    return hp.hit_kopya_geo_text(geo) if geo else f"🎲 Rastgele (son {hp.HIT_KOPYA_GEO_BLOCK} coğrafya elenir)"


def hit_kopya_produce_keyboard(di: str, eid: str, gid: str = RANDOM_ID) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}hkok:{di}:{eid}:{gid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def parse_hit_kopya(di_raw: str, eid: str) -> tuple[str, str] | None:
    sel = parse_selection(di_raw, eid)
    if sel is None or sel[1] is None or not _hp().hit_kopya_is_active(sel[1]):
        return None
    return sel


def hit_kopya_confirm_text(domain: str, event: str, cfg: dict | None = None, geo: str | None = None) -> str:
    hp = _hp()
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {hp.HIT_KOPYA_MODE_LABEL}\n"
            + (hp.HIT_KOPYA_V4_VERSION_LINE if hp.hit_kopya_ates_surum() == "v4" else hp.HIT_KOPYA_VERSION_LINE)
            + "\n" + f"Coğrafya: {hit_kopya_geo_label(geo)}\n"
            + hp.HIT_KOPYA_SOURCE
            + "\n" + (hp.HIT_KOPYA_V4_CONFIRM_DESC if hp.hit_kopya_ates_surum() == "v4" else hp.HIT_KOPYA_CONFIRM_DESC))


# ── ⭐ Hit kalıbı · 24 Eylül (12 Kas 2026 (5), Bahadır): dev dalga, 24 Eyl hit kurgusu.
# 1 Oca 2027 adımlar: dz (coğrafya + 🎲) → dzg:..:<D|r> (kamera + 🎲) → dzk:..:<D|r>:<K|r> (onay metni) →
# dzok:..:<D|r>:<K|r> (üretim). Seçenekler core/dalga24_menu.py. Hikâye tamamen koddan (core/hit_prompts.py DALGA_24EYLUL), GPT yok
DALGA24_BUTTON = "⭐ Hit kalıbı · 24 Eylül"


def dalga24_view_keyboard(di: str, ei: str) -> InlineKeyboardMarkup:
    """Bölge menüsü (aynen) + Geri'nin üstünde ⭐ Hit kalıbı · 24 Eylül."""
    rows = [list(r) for r in view_keyboard(di, ei).inline_keyboard]
    rows.insert(len(rows) - 1, [InlineKeyboardButton(DALGA24_BUTTON, callback_data=f"{CALLBACK_PREFIX}dz:{di}:{ei}")])
    return InlineKeyboardMarkup(rows)


def dalga24_geo_keyboard(di: str, ei: str) -> InlineKeyboardMarkup:
    """Coğrafyalar + 🎲 Rastgele + 🔙 Geri (olayın bölge menüsüne)."""
    import core.dalga24_menu as dm
    buttons = [InlineKeyboardButton(dm.geo_button(g), callback_data=f"{CALLBACK_PREFIX}dzg:{di}:{ei}:{g}")
               for g in dm.geos()]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}dzg:{di}:{ei}:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}e:{di}:{ei}")])
    return InlineKeyboardMarkup(rows)


def dalga24_geo_text(geo: str | None) -> str:
    hp = _hp()
    if geo:
        g = hp.DALGA24_V2["geos"][geo]
        return f"{geo} {g['name']} · simge: {g['landmark']}"
    return f"🎲 Rastgele (son {hp.DIV_GEO_BLOCK} coğrafya elenir)"


def parse_dalga24_geo(gid: str) -> tuple[bool, str | None]:
    import core.dalga24_menu as dm
    if gid == RANDOM_ID:
        return True, None
    return (True, gid) if gid in dm.geos() else (False, None)


def dalga24_produce_keyboard(di: str, ei: str, gid: str, kid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}dzok:{di}:{ei}:{gid}:{kid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def parse_dalga24(di_raw: str, eid: str) -> tuple[str, str] | None:
    sel = parse_selection(di_raw, eid)
    if sel is None or sel[1] is None or not _hp().dalga24_is_active(sel[1]):
        return None
    return sel


def dalga24_confirm_text(domain: str, event: str, cfg: dict | None = None, geo: str | None = None,
                         cam: str | None = None) -> str:
    hp = _hp()
    if hp.dalga24_surum() == "v2":   # 1 Ara 2026: çeşitlilik sürümü
        return (confirm_text(domain, event, cfg)
                + f"\n\nMod: {DALGA24_BUTTON} (v2, çeşitlilik)\nCoğrafya: {dalga24_geo_text(geo)}\n"
                f"Kamera: {mod_camera_text('dalga24', cam)}, sabit\n"
                "Hit metni aynen; koddan seçilen eksenler: düzen (S1-S3), ışık (L1-L4), final (F1-F3). İskelet son 5 üretimde tekrar etmez. Seçim ve kelime sayısı ✋ Onay "
                "mesajında. Zaman etiketi yok. Hikâye için GPT çağrılmaz.")
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {DALGA24_BUTTON}\n"
            "Kamera: " + ("takip (yerinde durur, suyu izlemek için hafifçe döner)" if hp.DALGA24_KAMERA_TAKIP
                          else "sabit")
            + "\nSahil binasının yüksek balkonu, korkuluk görünür, gri kapalı gün; dalga dükkânların arkasından ya da "
            "caddenin başından gelir, arabalar sürüklenir, sel kameraya doğru gelir. Coğrafya (D1-D6), açılış (A1/A2), "
            "final (F1-F4), kelime sayısı ✋ Onay mesajında. Zaman etiketi yok. Hikâye için GPT çağrılmaz.")


# ── ⭐ Hit kalıbı · Yaklaşma (kül bulutu) (12 Kas 2026 (6), Bahadır): ortam sorulmaz (coğrafya LRU). Adımlar: ky (onay
# metni) → kyok (üretim). Kayıtlı kül bulutu hit prompt'unun butonu gizli kalır (hp.HIT_ACTIVE_EVENTS değişmedi)
KUL_BUTTON = "⭐ Hit kalıbı · Yaklaşma"


def kul_confirm_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    """Normal onay (✅ Üret / ❌ İptal) + altta ⭐ Hit kalıbı · Yaklaşma."""
    rows = [list(r) for r in confirm_keyboard(di, eid).inline_keyboard]
    rows.append([InlineKeyboardButton(KUL_BUTTON, callback_data=f"{CALLBACK_PREFIX}ky:{di}:{eid}")])
    return InlineKeyboardMarkup(rows)


def kul_produce_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}kyok:{di}:{eid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def parse_kul(di_raw: str, eid: str) -> tuple[str, str] | None:
    sel = parse_selection(di_raw, eid)
    if sel is None or sel[1] is None or not _hp().kul_is_active(sel[1]):
        return None
    return sel


def kul_confirm_text(domain: str, event: str, cfg: dict | None = None) -> str:
    hp = _hp()
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {hp.KUL_MODE_LABEL}\n"
            "Kamera: " + ("takip (terasta kalır, bulutu izlemek için yavaşça aşağı eğilir)" if hp.KUL_YAKLASMA_KAMERA_TAKIP
                          else "sabit (terasta)")
            + "\nYamaç terası, volkan kadrajın üst kısmında; bulut yamaçtan caddeye iner, kameraya doğru gelir. "
            "Coğrafya (V1-V6), araç, orta (K1/K2/K5), final (L1/L2/L4), kelime sayısı ✋ Onay mesajında. Hikâye için GPT "
            "çağrılmaz.")


# ── ⭐ Hit kalıbı · Yaklaşma (orman yangını) (13 Kas 2026, Bahadır): ortam sorulmaz (coğrafya LRU). Adımlar: oy (onay
# metni) → oyok (üretim). Kayıtlı orman hit prompt'unun butonu gizli kalır (hp.HIT_ACTIVE_EVENTS değişmedi)
ORMAN_BUTTON = "⭐ Hit kalıbı · Yaklaşma"


def orman_confirm_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    """Normal onay (✅ Üret / ❌ İptal) + altta ⭐ Hit kalıbı · Yaklaşma."""
    rows = [list(r) for r in confirm_keyboard(di, eid).inline_keyboard]
    row = [InlineKeyboardButton(ORMAN_BUTTON, callback_data=f"{CALLBACK_PREFIX}oy:{di}:{eid}")]
    sel = parse_selection(di, eid)
    if sel is not None and _hp().hit_kopya_orman_is_active(sel[1]):   # 20 Kas: ⭐ Hit kopyası (orman yangını)
        row.append(InlineKeyboardButton(HIT_KOPYA_BUTTON, callback_data=f"{CALLBACK_PREFIX}h1m:h1o"))   # 9 Ara: Hat 1
    rows.append(row)
    return InlineKeyboardMarkup(rows)


def orman_produce_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}oyok:{di}:{eid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def parse_orman(di_raw: str, eid: str) -> tuple[str, str] | None:
    sel = parse_selection(di_raw, eid)
    if sel is None or sel[1] is None or not _hp().orman_is_active(sel[1]):
        return None
    return sel


def orman_confirm_text(domain: str, event: str, cfg: dict | None = None) -> str:
    hp = _hp()
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {hp.ORMAN_MODE_LABEL}\n"
            "Kamera: " + hp.orman_camera_label(hp.ORMAN_YAKLASMA_KAMERA_TAKIP)
            + "\nYamaçtaki bir evin balkonu, korkuluk görünür; alev duvarı ormanlık yamaçtan iner, mahalleye çarpar, "
            "kameraya doğru gelir. Coğrafya (R1-R6), araç, orta (M1-M3), final (N1-N3), kelime sayısı ✋ Onay "
            "mesajında. Hikâye için GPT çağrılmaz.")


# ── ⭐ Hit kopyası (orman yangını) (20 Kas 2026, Bahadır): v2 = 9 Eki hit'inin iskeleti ve dili, 6-8 kişi, düşen adam
# + ağaç/direk, çatı çöker; v3 (21 Kas) sabit kamera + sabit korkuluk; coğrafya ve araç değişir (hit_prompts.py
# HIT_KOPYA_ORMAN, v1 _V1 ve v2 _V2 pasif). GPT yok. Adımlar: hko
# (onay metni) → hkook (üretim). Kie yine ✋ Onay'a bağlı. Ateş hortumu Hit kopyası (hk/hkok) değişmez
def hit_kopya_orman_produce_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}hkook:{di}:{eid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def parse_hit_kopya_orman(di_raw: str, eid: str) -> tuple[str, str] | None:
    sel = parse_selection(di_raw, eid)
    if sel is None or sel[1] is None or not _hp().hit_kopya_orman_is_active(sel[1]):
        return None
    return sel


def hit_kopya_orman_confirm_text(domain: str, event: str, cfg: dict | None = None) -> str:
    hp = _hp()
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {hp.HIT_KOPYA_ORMAN_MODE_LABEL}\n"
            + hp.HIT_KOPYA_ORMAN_SOURCE
            + "\n" + hp.HIT_KOPYA_ORMAN_CONFIRM_DESC)


# ── ⭐ Hit kopyası (ani sel) (21 Kas 2026, Bahadır): 5 Kas sel hit'inin (355K) iskeleti ve dili (hit_prompts.py
# HIT_KOPYA_SEL). GPT yok. Şehir Afeti olay menüsünde ayrı satır. Adımlar: hks (6 görünüm + 🎲 Rastgele + Geri) →
# hks:<vi|r> (onay metni) → hksok:<vi|r> (üretim). Kie yine ✋ Onay'a bağlı. Normal sel akışı (e/v/ok) değişmez
HIT_KOPYA_SEL_BUTTON = "⭐ Hit kopyası (ani sel)"


def hit_kopya_sel_available(domain: str) -> bool:
    hp = _hp()
    return domain == hp.HIT_KOPYA_SEL_DOMAIN and domain_active(domain) and \
        any(hp.hit_kopya_sel_is_active(e) for e in domain_events(domain))


def hit_kopya_sel_view_keyboard() -> InlineKeyboardMarkup:
    """6 görünüm + 🎲 Rastgele (son 2 görünüm elenir) + ⬅️ Geri (Şehir Afeti olay menüsüne)."""
    di = DOMAIN_KEYS.index(_hp().HIT_KOPYA_SEL_DOMAIN)
    buttons = [InlineKeyboardButton(VIEW_LABELS[v], callback_data=f"{CALLBACK_PREFIX}hks:{vi}")
               for vi, v in enumerate(VIEW_KEYS)]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}hks:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("⬅️ Geri", callback_data=f"{CALLBACK_PREFIX}d:{di}")])
    return InlineKeyboardMarkup(rows)


def hit_kopya_sel_produce_keyboard(vid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}hksok:{vid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def hit_kopya_sel_view_text(view: str | None) -> str:
    return VIEW_LABELS[view] if view else "🎲 Rastgele (son 2 görünüm elenir)"


def hit_kopya_sel_confirm_text(view: str | None, cfg: dict | None = None) -> str:
    hp = _hp()
    cfg = cfg or default_cfg()
    return (f"Kategori: {DOMAIN_LABELS[hp.HIT_KOPYA_SEL_DOMAIN]}\n"
            f"Olay: {selection_label(hp.HIT_KOPYA_SEL_EVENTS[0])}\n"
            f"Bölge: {hit_kopya_sel_view_text(view)}\n"
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi (hikâye için GPT yok)\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else "")
            + f"\n\nMod: {hp.HIT_KOPYA_SEL_MODE_LABEL}\n"
            + hp.HIT_KOPYA_SEL_VERSION_LINE + "\n"
            + hp.HIT_KOPYA_SEL_SOURCE + "\n"
            + f"Kamera: {hp.HIT_KOPYA_SEL_CAMERA}\n"
            + hp.HIT_KOPYA_SEL_CONFIRM_DESC)


# ── ⭐ Hit kopyası (kül bulutu) (24 Kas 2026, Bahadır): 13 Eki kül bulutu hit'inin (2,1M) iskeleti ve dili
# (hit_prompts.py HIT_KOPYA_KUL). GPT yok. Volkan olay menüsünde ayrı satır. Adımlar: hkk (V1-V6 + 🎲 Rastgele + 🔙 Geri)
# → hkk:<Vx|r> (onay metni) → hkkok:<Vx|r> (üretim). Kie yine ✋ Onay'a bağlı. Kül bulutunun diğer akışları değişmez
HIT_KOPYA_KUL_BUTTON = "⭐ Hit kopyası (kül bulutu)"


def hit_kopya_kul_available(domain: str) -> bool:
    hp = _hp()
    return domain == hp.HIT_KOPYA_KUL_DOMAIN and domain_active(domain) and \
        any(hp.hit_kopya_kul_is_active(e) for e in domain_events(domain))


def parse_hit_kopya_kul_geo(gid: str) -> tuple[bool, str | None]:
    """Kısa kod → (geçerli mi, V). 'r' = 🎲 Rastgele (None)."""
    if gid == RANDOM_ID:
        return True, None
    if gid in _hp().hit_kopya_kul_menu_geos():   # 2 Ara: v10'da + V7, V8 (V1 İtalya, V3 Japonya pasif)
        return True, gid
    return False, None


def hit_kopya_kul_geo_keyboard() -> InlineKeyboardMarkup:
    """v7-v8: V2, V4, V5, V6 (okunur ad) + 🎲 Rastgele (son 2 coğrafya elenir) + 🔙 Geri (Volkan olay menüsüne)."""
    hp = _hp()
    di = DOMAIN_KEYS.index(hp.HIT_KOPYA_KUL_DOMAIN)
    buttons = [InlineKeyboardButton(hp.HIT_KOPYA_KUL_GEO_BUTTONS_V10[g], callback_data=f"{CALLBACK_PREFIX}hkk:{g}")
               for g in hp.hit_kopya_kul_menu_geos()]   # 2 Ara (madde 3): v10'da V7 Cava, V8 Ekvador
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}hkk:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}d:{di}")])
    return InlineKeyboardMarkup(rows)


def hit_kopya_kul_produce_keyboard(gid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}hkkok:{gid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def hit_kopya_kul_geo_label(geo: str | None) -> str:
    hp = _hp()
    v10 = hp.HIT_KOPYA_KUL_AKTIF_SURUM in ("v10", "v11")   # 2 Ara: v10 coğrafya son 3, V7/V8 adları (v11 aynen)
    if geo:
        return f"{geo} {hp.HIT_KOPYA_KUL_GEO_BUTTONS_V10[geo]}" if v10 else hp.hit_kopya_kul_geo_text(geo)
    return f"🎲 Rastgele (son {hp.HIT_KOPYA_KUL_V10_GEO_BLOCK if v10 else hp.HIT_KOPYA_KUL_GEO_BLOCK} coğrafya elenir)"


def hit_kopya_kul_confirm_text(geo: str | None, cfg: dict | None = None) -> str:
    hp = _hp()
    cfg = cfg or default_cfg()
    return (f"Kategori: {DOMAIN_LABELS[hp.HIT_KOPYA_KUL_DOMAIN]}\n"
            f"Olay: {selection_label(hp.HIT_KOPYA_KUL_EVENTS[0])}\n"
            f"Coğrafya: {hit_kopya_kul_geo_label(geo)}\n"
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi (hikâye için GPT yok)\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else "")
            + f"\n\nMod: {hp.HIT_KOPYA_KUL_MODE_LABEL}\n"
            + {"v11": hp.HIT_KOPYA_KUL_VERSION_LINE_V11,   # 3 Ara (4): v11
               "v10": hp.HIT_KOPYA_KUL_VERSION_LINE_V10,   # 2 Ara (madde 3): v10
               "v9": hp.HIT_KOPYA_KUL_VERSION_LINE_V9}.get(hp.HIT_KOPYA_KUL_AKTIF_SURUM, hp.HIT_KOPYA_KUL_VERSION_LINE)
            + "\n" + hp.HIT_KOPYA_KUL_SOURCE + "\n"
            + "Kamera: " + (hp.HIT_KOPYA_KUL_CAMERA_V10 if hp.HIT_KOPYA_KUL_AKTIF_SURUM in ("v10", "v11")
                            else hp.HIT_KOPYA_KUL_CAMERA) + "\n"
            + {"v11": hp.HIT_KOPYA_KUL_CONFIRM_DESC_V11,   # 3 Ara (4)
               "v10": hp.HIT_KOPYA_KUL_CONFIRM_DESC_V10,
               "v9": hp.HIT_KOPYA_KUL_CONFIRM_DESC_V9}.get(hp.HIT_KOPYA_KUL_AKTIF_SURUM, hp.HIT_KOPYA_KUL_CONFIRM_DESC))


# ── ⭐ Hit kalıbı · Yaklaşma (helikopter) (13 Kas 2026, Bahadır): ortam sorulmaz (coğrafya LRU). Adımlar: hy (onay
# metni) → hyok (üretim). Helikopterin normal yolu değişmez
HELI_BUTTON = "⭐ Hit kalıbı · Yaklaşma"


def heli_confirm_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    """Normal onay (✅ Üret / ❌ İptal) + altta ⭐ Hit kalıbı · Yaklaşma."""
    rows = [list(r) for r in confirm_keyboard(di, eid).inline_keyboard]
    rows.append([InlineKeyboardButton(HELI_BUTTON, callback_data=f"{CALLBACK_PREFIX}hy:{di}:{eid}")])
    return InlineKeyboardMarkup(rows)


def heli_produce_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}hyok:{di}:{eid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def parse_heli(di_raw: str, eid: str) -> tuple[str, str] | None:
    sel = parse_selection(di_raw, eid)
    if sel is None or sel[1] is None or not _hp().heli_is_active(sel[1]):
        return None
    return sel


def heli_confirm_text(domain: str, event: str, cfg: dict | None = None) -> str:
    hp = _hp()
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {hp.HELI_MODE_LABEL}\n"
            "Kamera: " + hp.heli_camera_label(hp.HELI_YAKLASMA_KAMERA_TAKIP)
            + "\nGöl kenarındaki bir evin yüksek terası, korkuluk görünür; yangın kasabaya girmiş, helikopter kovayı "
            "gölden doldurur ve yangının üstüne boşaltır. Coğrafya (L1-L6), araç, orta (H1-H3), final (J1-J3), kelime "
            "sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz.")


# ── ⭐ Hit kalıbı · Yaklaşma (hortum) (14 Kas 2026, Bahadır): kanal rekoru (10M+) kalıbı; ortam sorulmaz (coğrafya
# LRU). Adımlar: ty (onay metni) → tyok (üretim). "Hortum karaya vurur" normal yolu (kilitli) değişmez
HORTUM_BUTTON = "⭐ Hit kalıbı · Yaklaşma"


def hortum_confirm_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    """Normal onay (✅ Üret / ❌ İptal) + altta ⭐ Hit kalıbı · Yaklaşma."""
    rows = [list(r) for r in confirm_keyboard(di, eid).inline_keyboard]
    rows.append([InlineKeyboardButton(HORTUM_BUTTON, callback_data=f"{CALLBACK_PREFIX}ty:{di}:{eid}")])
    # 1 Ara 2026: ⭐ Hit kopyası (hortum), 1 Kas liman kasabası hiti
    rows.append([InlineKeyboardButton(_hp().HIT_KOPYA_HORTUM_BUTTON, callback_data=f"{CALLBACK_PREFIX}h1m:h1h")])   # 9 Ara
    return InlineKeyboardMarkup(rows)


# ── ⭐ Hit kopyası (hortum) (1 Ara 2026, Bahadır): 1 Kas liman kasabası hitinin Kie prompt'u birebir, eksenler
# değişir. Adımlar: hkh (G1-G6 + 🎲 Rastgele + 🔙 Geri) → hkh:<di>:<eid>:<Gx|r> (onay metni) → hkhok:<di>:<eid>:<Gx|r>
# (üretim). Kie yine ✋ Onay'a bağlı
# 2 Ara 2026 (madde 4): düğme yalnız "Hortum karaya vurur" onay ekranındaydı (olay seçilmeden görünmüyordu); artık
# 🌪️ Kıyı Hortumu olay menüsünde de ayrı satır (callback aynı: hkh:<di>:<eid>, eid = karaya vurur sırası)
def hit_kopya_hortum_available(domain: str) -> bool:
    hp = _hp()
    return (domain == hp.HIT_KOPYA_HORTUM_DOMAIN and domain_active(domain)
            and hp.HIT_KOPYA_HORTUM_EVENTS[0] in domain_events(domain))


def parse_hit_kopya_hortum_geo(gid: str) -> tuple[bool, str | None]:
    if gid == RANDOM_ID:
        return True, None
    if gid in _hp().HIT_KOPYA_HORTUM["geos"]:
        return True, gid
    return False, None


def hit_kopya_hortum_geo_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    hp = _hp()
    buttons = [InlineKeyboardButton(f"{g} {v['name']}", callback_data=f"{CALLBACK_PREFIX}hkh:{di}:{eid}:{g}")
               for g, v in hp.HIT_KOPYA_HORTUM["geos"].items()]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}hkh:{di}:{eid}:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}e:{di}:{eid}")])
    return InlineKeyboardMarkup(rows)


def hit_kopya_hortum_geo_label(geo: str | None) -> str:
    hp = _hp()
    if geo:
        v = hp.HIT_KOPYA_HORTUM["geos"][geo]
        return f"{geo} {v['name']} «{v['place']}»"
    return f"🎲 Rastgele (son {hp.DIV_GEO_BLOCK} coğrafya elenir)"


def hit_kopya_hortum_confirm_text(domain: str, event: str, cfg: dict | None = None, geo: str | None = None) -> str:
    hp = _hp()
    v2 = hp.hit_kopya_hortum_surum() == "v2"   # 3 Ara 2026: v2 aktif (v1 yalnız config ile)
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {hp.HIT_KOPYA_HORTUM_MODE_LABEL}\n"
            + (hp.HIT_KOPYA_HORTUM_VERSION_LINE_V2 + "\n" if v2 else "")
            + f"Coğrafya: {hit_kopya_hortum_geo_label(geo)}\n"
            + (hp.HIT_KOPYA_HORTUM_SOURCE_V2 if v2 else hp.HIT_KOPYA_HORTUM_SOURCE) + "\n"
            + (hp.HIT_KOPYA_HORTUM_CONFIRM_DESC_V2 if v2 else hp.HIT_KOPYA_HORTUM_CONFIRM_DESC))


def hit_kopya_hortum_produce_keyboard(di: str, eid: str, gid: str = RANDOM_ID) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}hkhok:{di}:{eid}:{gid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


# ── 🔥 Mahalle tahliyesi + 🚁 Helikopter tahliyesi (2 Ara 2026 (7), Bahadır): Yangın olay menüsünde iki ayrı satır
# (core/ates_tahliye.py). Hikâye koddan birebir, GPT yok. Adımlar: ht (onay metni) → htok (üretim); 2 Oca 2027 mahalle:
# mt (coğrafya + 🎲) → mtg:<G|r> (kamera + 🎲) → mtk:<G|r>:<K|r> (onay metni) → mtok:<G|r>:<K|r> (üretim). Kie
# yine ✋ Onay'a bağlı. Mevcut orman ve helikopter akışları (normal, Yaklaşma, Hit kopyası) değişmez
ATES_TAHLIYE_ACTIONS = {"mt": "mahalle", "ht": "heli"}
ATES_TAHLIYE_CODES = {v: k for k, v in ATES_TAHLIYE_ACTIONS.items()}


def _at():
    import core.ates_tahliye as at
    return at


def ates_tahliye_available(domain: str, kind: str) -> bool:
    at = _at()
    return (domain == at.DOMAIN and domain_active(domain) and kind in at.MODES
            and at.MODES[kind]["event"] in domain_events(domain))


def ates_tahliye_produce_keyboard(kind: str, secim: str = "") -> InlineKeyboardMarkup:
    """secim (2 Oca 2027, mahalle): ":<G|r>:<K|r>", ✅ Üret seçimi taşır (re-roll'da korunur)."""
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}{ATES_TAHLIYE_CODES[kind]}ok{secim}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


MAHALLE_KEY = "ates_tahliye:mahalle"   # core/kamera_menu anahtarı


def mahalle_geo_keyboard() -> InlineKeyboardMarkup:
    """Coğrafyalar + 🎲 Rastgele + 🔙 Geri (Yangın olay menüsüne)."""
    at = _at()
    buttons = [InlineKeyboardButton(at.GEO_BUTTONS[g], callback_data=f"{CALLBACK_PREFIX}mtg:{g}") for g in at.menu_geos()]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}mtg:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}d:{DOMAIN_KEYS.index(at.DOMAIN)}")])
    return InlineKeyboardMarkup(rows)


def mahalle_geo_text(geo: str | None) -> str:
    at = _at()
    return (f"{geo} {at.texts('mahalle')['geos'][geo]['name']} (menüden, re-roll'da korunur)" if geo
            else f"🎲 Rastgele (son {at.GEO_BLOCK} coğrafya elenir)")


def ates_tahliye_confirm_text(kind: str, cfg: dict | None = None, geo: str | None = None, cam: str | None = None) -> str:
    at = _at()
    m = at.MODES[kind]
    cfg = cfg or default_cfg()
    return (f"Kategori: {DOMAIN_LABELS[at.DOMAIN]}\n"
            f"Olay: {m['button']} ({selection_label(m['event'])})\n"
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi (hikâye için GPT yok)\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else "")
            + f"\n\nMod: {m['label']}\n"
            + (f"Coğrafya: {mahalle_geo_text(geo)}\nKamera: {mod_camera_text(MAHALLE_KEY, cam)}, sabit, hemen "   # 2 Oca 2027
               "karşıdaki yanan evlere bakar\n" + "".join(f"{w}\n" for w in (at.menu_warning(kind, geo, cam)[1],) if w)
               if kind == "mahalle"
               else "Kamera: sabit, yüksek nokta (K1-K3), hemen karşıdaki yanan evlere bakar\n"   # 9 Ara (5b)
               if at.texts(kind)["camera_tpl"] == at.CAMERA_V3
               else "Kamera: sabit, yüksek nokta (K1-K3), sokak boyunca yanan ormana bakar\n")
            + at.texts(kind)["confirm_desc"])   # 3 Ara (4): aktif sürümün açıklaması (9 Ara: mahalle v2, heli v3)


async def _on_ates_tahliye(query, context, action: str, args: list[str], cfg: dict) -> None:
    """🔥 Mahalle: mt (coğrafya) → mtg (kamera) → mtk (onay metni) → mtok (üretim). 🚁 Helikopter: ht → htok. Mahallenin
    eski mesajındaki seçimsiz ✅ Üret (mtok) üretmez, coğrafya ekranını açar (2 Oca 2027)."""
    at = _at()
    kind = "mahalle" if action.startswith("mt") else ATES_TAHLIYE_ACTIONS.get(action.removesuffix("ok"))
    geo = cam = None
    if kind == "mahalle":
        import core.kamera_menu as km
        if action == "mtok" and not args:
            action = "mt"
        ok = (len(args) == {"mt": 0, "mtg": 1}.get(action, 2)
              and (not args or args[0] == RANDOM_ID or args[0] in at.menu_geos()))
        geo = args[0] if ok and args and args[0] != RANDOM_ID else None
        ok_cam, cam = km.parse(MAHALLE_KEY, args[1], RANDOM_ID) if ok and len(args) == 2 else (True, None)
        ok = ok and ok_cam
    else:
        ok = not args
    if kind is None or not ok or not ates_tahliye_available(at.DOMAIN, kind):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    m = at.MODES[kind]
    if action == "mt":
        await query.edit_message_text(f"{m['button']}\nHangi coğrafya?", reply_markup=mahalle_geo_keyboard())
        return
    if action == "mtg":
        last = await mod_last_camera(MAHALLE_KEY)
        await query.edit_message_text(f"{m['button']}\nCoğrafya: {mahalle_geo_text(geo)}\nHangi kamera?",
                                      reply_markup=mod_camera_keyboard(MAHALLE_KEY, f"mtk:{args[0]}", "mt", last, geo))
        return
    if kind == "mahalle" and (action == "mtk" or not at.menu_warning(kind, geo, cam)[0]):
        # Hiçbir orta/final sığmıyorsa kamera değişmez: uyarı görünür, ✅ Üret yok
        kb = (ates_tahliye_produce_keyboard(kind, f":{args[0]}:{args[1]}") if at.menu_warning(kind, geo, cam)[0]
              else InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Kamera seç", callback_data=f"{CALLBACK_PREFIX}mtg:{args[0]}"),
                                          InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x")]]))
        await query.edit_message_text(ates_tahliye_confirm_text(kind, cfg, geo, cam), reply_markup=kb)
        return
    if not action.endswith("ok"):
        await query.edit_message_text(ates_tahliye_confirm_text(kind, cfg), reply_markup=ates_tahliye_produce_keyboard(kind))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[at.DOMAIN]} / {m['button']}"
                   + (f" / {mahalle_geo_text(geo)}" if kind == "mahalle" else "") + "\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), at.DOMAIN, m["event"], cfg=run_cfg,
                      bot_data=context.bot_data, ates_tahliye=kind,
                      **({"ates_tahliye_geo": geo, "mod_cam": cam} if kind == "mahalle" else {}))


# ── 🌪️ Hortum marina v3 (2 Oca 2027, Bahadır): olay düğmesi → coğrafya → mrg (kamera) → mrk (onay metni) → mrok (üretim)
def _mv():
    import core.marina_v3 as mv
    return mv


def _marina_event_cb(action: str = "e") -> str:
    mv = _mv()
    return f"{action}:{DOMAIN_KEYS.index(mv.DOMAIN)}:{domain_events(mv.DOMAIN).index(mv.MARINA)}"


def marina_geo_keyboard() -> InlineKeyboardMarkup:
    """G1-G4 + 🎲 Rastgele + 🔙 Geri (olay menüsüne)."""
    import core.marina_axes as ma
    mv = _mv()
    buttons = [InlineKeyboardButton(ma.GEO_LABELS[g], callback_data=f"{CALLBACK_PREFIX}mrg:{g}") for g in mv.GEOS]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}mrg:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}d:{DOMAIN_KEYS.index(mv.DOMAIN)}")])
    return InlineKeyboardMarkup(rows)


def marina_geo_text(geo: str | None) -> str:
    import core.marina_axes as ma
    return (f"{geo} {ma.GEO_LABELS[geo]} (menüden, re-roll'da korunur)" if geo
            else f"🎲 Rastgele (son {_mv().GEO_BLOCK} coğrafya elenir)")


def marina_confirm_text(cfg: dict | None = None, geo: str | None = None, cam: str | None = None) -> str:
    mv, cfg = _mv(), cfg or default_cfg()
    kamera = mod_camera_text(mv.KEY, cam) if cam else "🎲 Rastgele (son üretimin kamerası elenir)"
    return (f"Kategori: {DOMAIN_LABELS[mv.DOMAIN]}\n"
            f"Olay: {selection_label(mv.MARINA)}\n"
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi + 1 danışman preflight GPT çağrısı (hikâye için GPT yok)\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else "")
            + f"\n\nCoğrafya: {marina_geo_text(geo)}\nKamera: {kamera}, sabit\n"
            f"Açılış: {mv.ACILIS_ONAY}\n"
            "Seçilen nesne (yelkenli / balıkçı teknesi / araba / kargo vanı), ışık, final ve kelime sayısı ✋ Onay mesajında.")


async def _on_marina(query, context, action: str, args: list[str], cfg: dict) -> None:
    """Coğrafya → kamera → onay metni → üretim. Kie yine ✋ Onay'a bağlı. Eski mesajdaki seçimsiz ✅ Üret (ok:<di>:<ei>)
    üretmez, coğrafya ekranını açar."""
    import core.kamera_menu as km
    mv = _mv()
    label = selection_label(mv.MARINA)
    if action == "mr":
        await query.edit_message_text(f"{label}\nHangi coğrafya?", reply_markup=marina_geo_keyboard())
        return
    ok = len(args) == (1 if action == "mrg" else 2) and (args[0] == RANDOM_ID or args[0] in mv.GEOS)
    ok_cam, cam = km.parse(mv.KEY, args[1], RANDOM_ID) if ok and len(args) == 2 else (True, None)
    if not ok or not ok_cam or not mv.active(mv.MARINA):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    geo = None if args[0] == RANDOM_ID else args[0]
    if action == "mrg":
        last = await mod_last_camera(mv.KEY)
        await query.edit_message_text(f"{label}\nCoğrafya: {marina_geo_text(geo)}\nHangi kamera?",
                                      reply_markup=mod_camera_keyboard(mv.KEY, f"mrk:{args[0]}", _marina_event_cb(), last))
        return
    if action == "mrk":
        await query.edit_message_text(marina_confirm_text(cfg, geo, cam), reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}mrok:{args[0]}:{args[1]}"),
            InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x")]]))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[mv.DOMAIN]} / {label} / {marina_geo_text(geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), mv.DOMAIN, mv.MARINA, cfg=run_cfg,
                      bot_data=context.bot_data, marina_geo=geo, mod_cam=cam)


# ── HAT 1 (9 Ara 2026, Bahadır): ⭐ Hit kopyası dondurma (core/hat1.py). Hit'in Kie prompt'u cümle cümle birebir;
# değişen yalnız coğrafya ve tek beat yuvası. Adımlar: h1m:<kod> (coğrafya + 🎲 Rastgele + 🔙 Geri) → h1g:<kod>:<G|r>
# (onay metni) → h1ok:<kod>:<G|r> (üretim). Kie yine ✋ Onay'a bağlı. Eski Hit kopyası adımları kodda duruyor.
def _h1():
    import core.hat1 as h1
    return h1


def hat1_modes_for(domain: str) -> list[str]:
    """Kategori menüsünde Hat 1 düğmesi görünen modlar: modun olayı bu kategoride aktif."""
    if not domain_active(domain):
        return []
    evs = domain_events(domain)
    return [k for k in _h1().active_modes()   # 10 Ara: pasif Hat 1 modu (yy) menüde yok
            if _h1().MODES[k]["domain"] == domain and _h1().MODES[k]["event"] in evs
            and not _h1().MODES[k].get("hat2_menu")]   # 22 Ara (3. tur): yandan geçiş yalnız 🆕 Hat 2 menüsünde


def parse_hat1_geo(mod: str, gid: str) -> tuple[bool, str | None]:
    if gid == RANDOM_ID:
        return True, None
    if gid in _h1().fitting_geos(mod):   # 10 Ara: yalnız aktif (simgeli); 16 Ara: sığan
        return True, gid
    return False, None


def hat1_geo_keyboard(mod: str) -> InlineKeyboardMarkup:
    h1 = _h1()
    m = h1.MODES[mod]
    buttons = [InlineKeyboardButton(m["geos"][gid]["button"], callback_data=f"{CALLBACK_PREFIX}h1g:{m['code']}:{gid}")
               for gid in h1.fitting_geos(mod)]   # 10 Ara: pasif coğrafya menüde yok; 16 Ara: sığmayan da yok
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}h1g:{m['code']}:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}back")])
    return InlineKeyboardMarkup(rows)


def hat1_geo_text(mod: str, geo: str | None) -> str:
    h1 = _h1()
    if geo:
        g = h1.MODES[mod]["geos"][geo]
        return f"{geo} {g['name']} ({g['region']})"
    return f"🎲 Rastgele (son {h1.GEO_BLOCK} coğrafya elenir)"


def hat1_produce_keyboard(mod: str, gid: str = RANDOM_ID, kid: str = RANDOM_ID) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}h1ok:{_h1().MODES[mod]['code']}:{gid}:{kid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


# ── 16 Ara 2026 (Aşama 5, Bahadır): coğrafyadan sonra kamera menüsü. Modun aktif kameraları kısa Türkçe adla +
# 🎲 Rastgele; son kullanılan kameranın yanında "✓ son". Seçilen kamera re-roll'da korunur (diğer eksenler değişir);
# 🎲 Rastgele'de son 2 üretimin ve re-roll'un kamerası elenir (core/kamera_simge.camera_pool).
HAT1_CAM_LAST = "✓ son"
CAMERA_GROUP_HEADER = "hd"   # 17 Ara gece: grup başlığı düğmesi (basınca bir şey olmaz)


def camera_group_rows(view_key: str, cams: list[str], label, callback) -> list[list]:
    """17 Ara gece (Bahadır): kamera menüsü iki grup, "⬆️ Yüksek" ve "👁 Göz hizası". Her grubun başında tıklanmayan
    başlık satırı, altında ikişerli kamera düğmeleri. Boş grup gösterilmez. 🎲 Rastgele iki gruptan da seçer."""
    import core.kamera_simge as ks
    rows = []
    found = [(g, [k for k in cams if ks.camera_group(view_key, k) == g]) for g in (ks.GROUP_HIGH, ks.GROUP_EYE)]
    found = [(g, group) for g, group in found if group]
    for g, group in found:
        if len(found) > 1:   # tek gruplu modda (Hat 2 hepsi göz hizası, kasırga hepsi yüksek) başlık gereksiz
            rows.append([InlineKeyboardButton(f"{g} ▾", callback_data=f"{CALLBACK_PREFIX}{CAMERA_GROUP_HEADER}")])
        buttons = [InlineKeyboardButton(label(k), callback_data=callback(k)) for k in group]
        rows += [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    return rows


def parse_hat1_cam(mod: str, kid: str, geo: str | None = None) -> tuple[bool, str | None]:
    if kid == RANDOM_ID:
        return True, None
    if kid in _h1().menu_cameras(mod, geo):   # 23 Ara (3. tur): ani selde coğrafyaya göre; diğer modlarda aynı liste
        return True, kid
    return False, None


def hat1_camera_keyboard(mod: str, gid: str, last: str | None = None) -> InlineKeyboardMarkup:
    h1 = _h1()
    code = h1.MODES[mod]["code"]
    if h1.MODES[mod].get("hit_birebir"):   # 22 Ara (4. tur): ateş hortumu HIT_ATES birebir, tek seçenek, 🎲 yok
        rows = [[InlineKeyboardButton(h1.camera_button(mod, k), callback_data=f"{CALLBACK_PREFIX}h1k:{code}:{gid}:{k}")]
                for k in h1.cameras(mod)]
        rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}h1m:{code}")])
        return InlineKeyboardMarkup(rows)
    rows = camera_group_rows(f"hat1:{mod}", h1.menu_cameras(mod, None if gid == RANDOM_ID else gid),
                             lambda k: h1.CAMERA_BUTTONS.get(k, k) + (f" {HAT1_CAM_LAST}" if k == last else ""),
                             lambda k: f"{CALLBACK_PREFIX}h1k:{code}:{gid}:{k}")
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}h1k:{code}:{gid}:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}h1m:{code}")])
    return InlineKeyboardMarkup(rows)


def hat1_camera_text(mod: str, cam: str | None) -> str:
    h1 = _h1()
    import core.kamera_simge as ks
    if h1.MODES[mod].get("hit_birebir"):   # 22 Ara (4. tur): tek kamera, metin hit'teki
        return f"{h1.camera_button(mod, 'K1')} · {h1.MODES[mod]['hit_birebir']}"
    if cam:
        return (f"{ks.camera_group(f'hat1:{mod}', cam)} · {cam} {h1.CAMERA_BUTTONS.get(cam, cam)} "
                "(menüden, re-roll'da korunur)")
    grup = "" if h1.MODES[mod].get("menu_kamera_suzgeci") else ", iki gruptan"   # 23 Ara (3. tur): ani sel yalnız yüksek
    return (f"🎲 Rastgele{grup} (son {h1.CAMERA_BLOCK} üretimin ve re-roll'un kamerası elenir)")


async def hat1_last_camera(mod: str) -> str | None:
    """Son kullanılan kamera: Notion eksen geçmişi (iptaller sayılmaz), okunamazsa süreç hafızası."""
    h1 = _h1()
    try:
        records = await asyncio.wait_for(asyncio.to_thread(NotionTracker().get_axes_records,
                                                           h1.MODES[mod]["domain"]), timeout=8)
    except Exception as e:   # noqa: BLE001 - menü okuma hatası akışı durdurmaz
        log.warning(f"⚠️ Hat 1 son kamera okunamadı: {e}")
        records = None
    return h1.last_camera(mod, records)


def hat1_confirm_text(mod: str, cfg: dict | None = None, geo: str | None = None) -> str:
    h1 = _h1()
    m = h1.MODES[mod]
    cfg = cfg or default_cfg()
    return (f"Kategori: {DOMAIN_LABELS.get(m['domain']) or CODE_DOMAIN_LABELS.get(m['domain'], m['domain'])}\n"
            f"Olay: {selection_label(m['event'])}\n"
            f"Coğrafya: {hat1_geo_text(mod, geo)}\n"
            # 1 Oca 2027: coğrafyanın kendi sahne açıklaması (kül Seattle)
            + (f"Sahne: {m['geos'][geo]['onay_ozel']}\n" if geo and m["geos"][geo].get("onay_ozel") else "") +
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi (hikâye için GPT yok)\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else "")
            + f"\n\nMod: {m['button']} · {h1.hat_label(mod)} (sürüm {h1.surum_of(mod)})\n"
            + h1.confirm_desc(mod))


async def _on_hat1(query, context, action: str, args: list[str], cfg: dict) -> None:
    """HAT 1 adımları: h1m:<kod> (coğrafya) → h1g:<kod>:<G|r> (kamera, 16 Ara) → h1k:<kod>:<G|r>:<K|r> (onay metni)
    → h1ok:<kod>:<G|r>[:<K|r>] (üretim)."""
    h1 = _h1()
    mod = h1.by_code(args[0]) if args else None
    if mod is None:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    m = h1.MODES[mod]
    if action == "h1m":
        if len(args) != 1:
            await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
            return
        await query.edit_message_text(f"{m['button']} · {h1.hat_label(mod)}\nHangi coğrafya?", reply_markup=hat1_geo_keyboard(mod))
        return
    ok, geo = parse_hat1_geo(mod, args[1]) if len(args) in (2, 3) else (False, None)
    ok_cam, cam = parse_hat1_cam(mod, args[2], geo) if len(args) == 3 else (True, None)
    if not ok or not ok_cam or (action == "h1k" and len(args) != 3) or (action == "h1g" and len(args) != 2):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "h1g":   # 16 Ara (Aşama 5): kamera menüsü
        last = await hat1_last_camera(mod)
        await query.edit_message_text(f"{m['button']} · {h1.hat_label(mod)}\nCoğrafya: {hat1_geo_text(mod, geo)}\nHangi kamera?",
                                      reply_markup=hat1_camera_keyboard(mod, args[1], last))
        return
    if action == "h1k":
        await query.edit_message_text(hat1_confirm_text(mod, cfg, geo) + f"\nKamera: {hat1_camera_text(mod, cam)}",
                                      reply_markup=hat1_produce_keyboard(mod, args[1], args[2]))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {m['button']} · {h1.hat_label(mod)} / {hat1_geo_text(mod, geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), m["domain"], m["event"], cfg=run_cfg,
                      bot_data=context.bot_data, hat1=mod, hat1_geo=geo, hat1_cam=cam)


# ── 16 Ara 2026 (2) (Bahadır): Hat 1 kamera menüsünün aynısı 🆕 Yeni modları, 🆕 Hat 2, kasırga ve yer yarılması
# için (core/kamera_menu.py). Coğrafyadan sonra aktif kameralar kısa Türkçe adla + 🎲 Rastgele + 🔙 Geri; son kamerada
# "✓ son". ✅ Üret düğmesi kamerayı taşır: re-roll'da korunur, diğer eksenler değişir; 🎲 Rastgele'de 4a kuralı.
def mod_camera_keyboard(key: str, next_cb: str, back_cb: str, last: str | None = None,
                        geo: str | None = None) -> InlineKeyboardMarkup:
    import core.kamera_menu as km
    rows = camera_group_rows(key, km.cameras(key, geo), lambda k: km.button(key, k) + (f" {km.LAST}" if k == last else ""),
                             lambda k: f"{CALLBACK_PREFIX}{next_cb}:{k}")
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}{next_cb}:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}{back_cb}")])
    return InlineKeyboardMarkup(rows)


def mod_camera_text(key: str, cam: str | None) -> str:
    import core.kamera_menu as km
    import core.kamera_simge as ks
    if cam:
        return f"{ks.camera_group(key, cam)} · {cam} {km.button(key, cam)} (menüden, re-roll'da korunur)"
    grup = "" if key in ("yeni:nehir_kopru", "baraj") else ", iki gruptan"   # 23 Ara (5. tur): köprüde yalnız yüksek kameralar
    return f"🎲 Rastgele{grup} (son 2 üretimin ve re-roll'un kamerası elenir)"


async def mod_last_camera(key: str) -> str | None:
    """Son kullanılan kamera: Notion eksen geçmişi (iptaller sayılmaz), okunamazsa süreç hafızası."""
    import core.kamera_menu as km
    try:
        records = await asyncio.wait_for(asyncio.to_thread(NotionTracker().get_axes_records, km.domain_of(key)),
                                         timeout=8)
    except Exception as e:   # noqa: BLE001 - menü okuma hatası akışı durdurmaz
        log.warning(f"⚠️ Son kamera okunamadı ({key}): {e}")
        records = None
    return km.last_camera(key, records)


# ── 🆕 Hat 2 (16 Ara 2026, Aşama 9): test modları, hikâye koddan birebir. 16 Ara (5) adımlar: h2 (modlar + 🔙 Geri)
# → h2m:<kod> (coğrafya G + 🎲) → h2g:<kod>:<G|r> (kamera K + 🎲) → h2k:<kod>:<G|r>:<K|r> (onay metni) →
# h2ok:<kod>:<G|r>:<K|r> (üretim). Eski düğmeler (h2ok:<kod>[:<K>], h2k:<kod>:<K>) 🎲 coğrafyayla çalışır.
# Kie yine ✋ Onay'a bağlı.
HAT2_CATEGORY_BUTTON = "🆕 Hat 2"


def hat2_geo_keyboard(mod: str) -> InlineKeyboardMarkup:
    """G (okunur ad) + 🎲 Rastgele (son 2 coğrafya elenir) + 🔙 Geri (Hat 2 menüsüne)."""
    import core.hat2 as h2
    code = h2.MODES[mod]["code"]
    buttons = [InlineKeyboardButton(g["button"], callback_data=f"{CALLBACK_PREFIX}h2g:{code}:{gid}")
               for gid, g in h2.GEOS.items()]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}h2g:{code}:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}h2")])
    return InlineKeyboardMarkup(rows)


def hat2_geo_text(geo: str | None) -> str:
    import core.hat2 as h2
    if geo:
        g = h2.GEOS[geo]
        return f"{geo} {g['name']} · simge: {g['landmark']}"
    return f"🎲 Rastgele (son {h2.GEO_BLOCK} coğrafya elenir)"


def parse_hat2_geo(gid: str) -> tuple[bool, str | None]:
    import core.hat2 as h2
    if gid == RANDOM_ID:
        return True, None
    return (True, gid) if gid in h2.GEOS else (False, None)


def hat2_mode_keyboard() -> InlineKeyboardMarkup:
    import core.hat2 as h2
    rows = [[InlineKeyboardButton(h2.MODES[k]["button"], callback_data=f"{CALLBACK_PREFIX}h2m:{h2.MODES[k]['code']}")]
            for k in h2.active_modes()]
    if "dolu" in _h1().active_modes():   # 22 Ara (madde 10): Hat 2 dolu hit'inin HAT 1 dondurulmuş kopyası
        rows.append([InlineKeyboardButton(_h1().MODES["dolu"]["button"] + " · HAT 1",
                                          callback_data=f"{CALLBACK_PREFIX}h1m:{_h1().MODES['dolu']['code']}")])
    for hm in _h1().hat2_menu_modes():   # 22 Ara (3. tur): 🔥 Ateş hortumu · Yandan geçiş · HAT 2 (hat1 motoru)
        rows.append([InlineKeyboardButton(f"{_h1().MODES[hm]['button']} · {_h1().hat_label(hm)}",
                                          callback_data=f"{CALLBACK_PREFIX}h1m:{_h1().MODES[hm]['code']}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}back")])
    return InlineKeyboardMarkup(rows)


def hat2_confirm_text(mod: str, cfg: dict | None = None, geo: str | None = None) -> str:
    import core.hat2 as h2
    m = h2.MODES[mod]
    cfg = cfg or default_cfg()
    return (f"Kategori: {HAT2_CATEGORY_BUTTON}\nMod: {m['button']} (test, sürüm {h2.SURUM})\n"
            f"Coğrafya: {hat2_geo_text(geo)}\n"
            f"Orta M1-M3, final F1-F2 (son {h2.MF_BLOCK} üretimin M'si ve F'si tekrar gelmez)\n"
            f"Mod: {mode_label(cfg['mode'])}\n🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi (hikâye için GPT yok)\n\nÜretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else ""))


async def _on_hat2(query, context, action: str, args: list[str], cfg: dict) -> None:
    import core.hat2 as h2
    if action == "h2":
        await query.edit_message_text(f"{HAT2_CATEGORY_BUTTON}: hangi test modu?", reply_markup=hat2_mode_keyboard())
        return
    mod = h2.by_code(args[0]) if args else None
    if mod is None:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    m = h2.MODES[mod]
    import core.kamera_menu as km
    key = f"hat2:{mod}"
    if action == "h2m":   # 16 Ara (5): coğrafya menüsü
        if len(args) != 1:
            await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
            return
        await query.edit_message_text(f"{HAT2_CATEGORY_BUTTON} / {m['button']}\nHangi coğrafya?",
                                      reply_markup=hat2_geo_keyboard(mod))
        return
    # Argümanlar: yeni biçim <kod>:<G|r>[:<K|r>]; eski düğmeler <kod>[:<K>] (coğrafya 🎲)
    gid, kid = RANDOM_ID, RANDOM_ID
    legacy = (action == "h2ok" and len(args) in (1, 2)) or (action == "h2k" and len(args) == 2)
    if legacy:
        kid = args[1] if len(args) == 2 else RANDOM_ID
        ok = True
    else:
        want = 2 if action == "h2g" else 3
        ok = len(args) == want
        if ok:
            gid = args[1]
            kid = args[2] if want == 3 else RANDOM_ID
    ok_geo, geo = parse_hat2_geo(gid) if ok else (False, None)
    ok_cam, cam = km.parse(key, kid, RANDOM_ID) if ok else (False, None)
    if not (ok and ok_geo and ok_cam):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "h2g":   # kamera menüsü (K1 ilk seçenek)
        last = await mod_last_camera(key)
        await query.edit_message_text(f"{HAT2_CATEGORY_BUTTON} / {m['button']}\nCoğrafya: {hat2_geo_text(geo)}\n"
                                      "Hangi kamera?",
                                      reply_markup=mod_camera_keyboard(key, f"h2k:{m['code']}:{gid}",
                                                                       f"h2m:{m['code']}", last))
        return
    if action == "h2k":
        await query.edit_message_text(hat2_confirm_text(mod, cfg, geo) + f"\nKamera: {mod_camera_text(key, cam)}",
                                      reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}h2ok:{m['code']}:{gid}:{kid}"),
            InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x")]]))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {HAT2_CATEGORY_BUTTON} / {m['button']} / {hat2_geo_text(geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), h2.DOMAIN, m["event"], cfg=run_cfg,
                      bot_data=context.bot_data, hat2=mod, hat2_geo=geo, mod_cam=cam)


# ── 🆕 Yeni (8 Ara 2026, Bahadır): 6 kod hikâyeli yeni kategori tek başlık altında (core/yeni_kategoriler.py). Hikâye
# koddan birebir, GPT yok. Adımlar: yk (6 mod + 🔙 Geri) → ykm:<kod> (coğrafya G + 🎲 Rastgele + 🔙 Geri) →
# ykg:<kod>:<Gx|r> (onay metni) → ykok:<kod>:<Gx|r> (üretim). Kie yine ✋ Onay'a bağlı. Mevcut modlar değişmez.
YENI_CATEGORY_BUTTON = "🆕 Yeni"


def _yk():
    import core.yeni_kategoriler as yk
    return yk


def yeni_mode_keyboard() -> InlineKeyboardMarkup:
    """6 mod (her biri ayrı satır) + 🔙 Geri (kategori menüsüne)."""
    yk = _yk()
    rows = [[InlineKeyboardButton(m["button"], callback_data=f"{CALLBACK_PREFIX}ykm:{m['code']}")]
            for k, m in yk.MODES.items() if k in yk.active_modes()]   # 16 Ara (7b): lav patlaması pasif
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}back")])
    return InlineKeyboardMarkup(rows)


def parse_yeni_geo(mod: str, gid: str) -> tuple[bool, str | None]:
    """Kısa kod → (geçerli mi, G). 'r' = 🎲 Rastgele (None)."""
    if gid == RANDOM_ID:
        return True, None
    if gid in _yk().menu_geos(mod):   # 23 Ara (6. tur): köprüde yalnız sığan coğrafyalar; diğer modlarda aynı liste
        return True, gid
    return False, None


def yeni_geo_keyboard(mod: str) -> InlineKeyboardMarkup:
    """G (okunur ad) + 🎲 Rastgele (son 2 coğrafya elenir) + 🔙 Geri (🆕 Yeni menüsüne)."""
    yk = _yk()
    m = yk.MODES[mod]
    buttons = [InlineKeyboardButton(g["button"], callback_data=f"{CALLBACK_PREFIX}ykg:{m['code']}:{gid}")
               for gid, g in m["geos"].items() if gid in yk.menu_geos(mod)]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}ykg:{m['code']}:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}yk")])
    return InlineKeyboardMarkup(rows)


def yeni_geo_text(mod: str, geo: str | None) -> str:
    yk = _yk()
    return (f"{geo} {yk.MODES[mod]['geos'][geo]['button']}" if geo
            else f"🎲 Rastgele (son {yk.GEO_BLOCK} coğrafya elenir)")


def yeni_produce_keyboard(mod: str, gid: str = RANDOM_ID, kid: str = RANDOM_ID) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}ykok:{_yk().MODES[mod]['code']}:{gid}:{kid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def yeni_confirm_text(mod: str, cfg: dict | None = None, geo: str | None = None) -> str:
    yk = _yk()
    m = yk.MODES[mod]
    cfg = cfg or default_cfg()
    cams = " / ".join(f"{k} {yk.camera_label(mod, k)}" for k in yk.menu_cameras(mod, geo))
    return (f"Kategori: {YENI_CATEGORY_BUTTON}\n"
            f"Olay: {m['button']}\n"
            f"Coğrafya: {yeni_geo_text(mod, geo)}\n"
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi (hikâye için GPT yok)\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else "")
            + f"\n\nMod: {m['button']} · kod hikâye (sürüm {yk.surum_label(mod)})\n"
            + f"Kamera: sabit, dönüşümlü ({cams})\n"
            + m["confirm_desc"]
            + " Kamera, orta (M), final (F), ışık (L), iskelet ve kelime sayısı ✋ Onay mesajında.")


def yeni_geo_menu(mod: str) -> InlineKeyboardMarkup:
    """Coğrafya menüsü. 27 Ara: 🌉 köprüde mevcut modların altında (🔙 Geri'den önce) 🗼 Paris · Bir-Hakeim (Hat 2)."""
    kb = yeni_geo_keyboard(mod)
    if mod != "nehir_kopru":
        return kb
    import core.kopru_paris as kp
    rows = [list(r) for r in kb.inline_keyboard]
    rows.insert(-1, [InlineKeyboardButton(kp.BUTTON, callback_data=f"{CALLBACK_PREFIX}pb")])
    return InlineKeyboardMarkup(rows)


def paris_confirm_text(cfg: dict | None = None) -> str:
    import core.kopru_paris as kp
    cfg = cfg or default_cfg()
    return (f"Kategori: {_yk().MODES['nehir_kopru']['button']}\nMod: {kp.BUTTON} (test, sürüm {kp.SURUM})\n"
            "Tek hikâye, talimattan birebir: coğrafya ve kamera seçimi yok\n"
            f"Kelime: {len(kp.PROMPT.split())} · karakter: {len(kp.PROMPT)}\n"
            f"Mod: {mode_label(cfg['mode'])}\n🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: her zaman açık\n"
            "Tahmini maliyet: ~175 Kie kredisi (hikâye için GPT yok)\n\nÜretim sadece ✅ Üret'e basınca başlar.\n"
            "✋ Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim.")


async def _on_paris(query, context, action: str, args: list[str], cfg: dict) -> None:
    """🗼 Paris · Bir-Hakeim (Hat 2), 27 Ara: pb (onay metni) → pbok (üretim). Hat 2 motoru, kod hikâye."""
    import core.kopru_paris as kp
    if args:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "pb":
        await query.edit_message_text(paris_confirm_text(cfg), reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}pbok"),
            InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x")]]))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {kp.BUTTON}\nMod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), kp.DOMAIN, kp.EVENT, cfg=run_cfg,
                      bot_data=context.bot_data, hat2=kp.MOD)


async def _on_yeni(query, context, action: str, args: list[str], cfg: dict) -> None:
    """🆕 Yeni adımları: yk (mod menüsü) → ykm:<kod> (coğrafya) → ykg:<kod>:<Gx|r> (onay metni) → ykok:<kod>:<Gx|r>."""
    yk = _yk()
    if action == "yk":
        if args:
            await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
            return
        await query.edit_message_text(f"{YENI_CATEGORY_BUTTON}: hangi kategori?", reply_markup=yeni_mode_keyboard())
        return
    mod = yk.by_code(args[0]) if args else None
    if mod is None:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    m = yk.MODES[mod]
    if action == "ykm":
        if len(args) != 1:
            await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
            return
        await query.edit_message_text(f"{m['button']}\nHangi coğrafya?", reply_markup=yeni_geo_menu(mod))
        return
    import core.kamera_menu as km
    key = f"yeni:{mod}"
    ok, geo = parse_yeni_geo(mod, args[1]) if len(args) in (2, 3) else (False, None)
    ok_cam, cam = km.parse(key, args[2], RANDOM_ID, geo) if len(args) == 3 else (True, None)
    if (not ok or not ok_cam or (action == "ykg" and len(args) != 2) or (action == "ykk" and len(args) != 3)):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "ykg":   # 16 Ara (2): kamera menüsü
        last = await mod_last_camera(key)
        await query.edit_message_text(f"{m['button']}\nCoğrafya: {yeni_geo_text(mod, geo)}\nHangi kamera?",
                                      reply_markup=mod_camera_keyboard(key, f"ykk:{m['code']}:{args[1]}",
                                                                       f"ykm:{m['code']}", last, geo))
        return
    if action == "ykk":
        await query.edit_message_text(yeni_confirm_text(mod, cfg, geo) + f"\nKamera: {mod_camera_text(key, cam)}",
                                      reply_markup=yeni_produce_keyboard(mod, args[1], args[2]))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {YENI_CATEGORY_BUTTON} / {m['button']} / {yeni_geo_text(mod, geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), yk.DOMAIN, m["event"], cfg=run_cfg,
                      bot_data=context.bot_data, yeni_kategori=mod, yeni_kategori_geo=geo, mod_cam=cam)


# ── 🚓 Kovalamaca + Hortum (deneme) (1 Ara 2026 (3), Bahadır): 🌪️ Kıyı Hortumu olay menüsünde ayrı satır. Hikâye
# koddan birebir, GPT yok. Adımlar: kv (G1-G3 + 🎲 Rastgele + 🔙 Geri) → kv:<Gx|r> (onay metni) → kvok:<Gx|r> (üretim).
# Kie yine ✋ Onay'a bağlı. Kıyı Hortumu'nun diğer olayları değişmez
def kovalamaca_available(domain: str) -> bool:
    # 2 Ara (madde 1): menüden kalktı (hp.KOVALAMACA_MENU_AKTIF False); eski düğme "Geçersiz seçim" döner
    return _hp().KOVALAMACA_MENU_AKTIF and domain == _hp().KOVALAMACA_MENU_DOMAIN and domain_active(domain)


def parse_kovalamaca_geo(gid: str) -> tuple[bool, str | None]:
    if gid == RANDOM_ID:
        return True, None
    if gid in _hp().kovalamaca_parts()["geos"]:   # 1 Ara (6): aktif sürümün coğrafyası (v3)
        return True, gid
    return False, None


def kovalamaca_geo_keyboard() -> InlineKeyboardMarkup:
    hp = _hp()
    di = DOMAIN_KEYS.index(hp.KOVALAMACA_MENU_DOMAIN)
    k = hp.kovalamaca_parts()   # 1 Ara (6): aktif sürümün butonları (v3: Oklahoma City / Dallas / Kansas City)
    rows = [[InlineKeyboardButton(f"{g} {k['geo_buttons'][g]}", callback_data=f"{CALLBACK_PREFIX}kv:{g}")]
            for g in k["geos"]]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}kv:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}d:{di}")])
    return InlineKeyboardMarkup(rows)


def kovalamaca_geo_text(geo: str | None) -> str:
    hp = _hp()
    return (f"{geo} {hp.kovalamaca_parts()['geo_buttons'][geo]}" if geo
            else f"🎲 Rastgele (son {hp.KOVALAMACA_GEO_BLOCK} coğrafya elenir)")


def kovalamaca_produce_keyboard(gid: str = RANDOM_ID) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}kvok:{gid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def kovalamaca_confirm_text(cfg: dict | None = None, geo: str | None = None) -> str:
    """Onay metni: boş satır yok (1 Ara (3), Bahadır)."""
    hp = _hp()
    cfg = cfg or {}
    lines = [f"Kategori: {DOMAIN_LABELS[hp.KOVALAMACA_MENU_DOMAIN]}",
             f"Olay: {hp.KOVALAMACA_BUTTON}",
             f"Coğrafya: {kovalamaca_geo_text(geo)}",
             f"Mod: {mode_label(cfg.get('mode', MODE_TEST))}",
             f"Hikâye: {hp.kovalamaca_parts()['label']}",   # 1 Ara (5): aktif sürüm (v2)
             hp.kovalamaca_parts()["version_line"],
             hp.kovalamaca_parts()["camera_line"],
             hp.kovalamaca_parts()["confirm_desc"]]
    return "\n".join(x for x in lines if x and x.strip())


def hortum_produce_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}tyok:{di}:{eid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def parse_hortum(di_raw: str, eid: str) -> tuple[str, str] | None:
    sel = parse_selection(di_raw, eid)
    if sel is None or sel[1] is None or not _hp().hortum_is_active(sel[1]):
        return None
    return sel


def hortum_confirm_text(domain: str, event: str, cfg: dict | None = None) -> str:
    hp = _hp()
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {hp.HORTUM_MODE_LABEL}\n"
            "Kamera: sabit (hafifçe eğilir)"
            + "\nLiman caddesinin karşısındaki açık üst kat penceresi, pencere çerçevesi bir yanda; hortum denizden "
            "karaya çıkar, sahil yolunu geçer, caddeden kameraya doğru gelir. Coğrafya (G1-G6), araç, orta (O2), "
            "final (F1-F3), kelime sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz.")


# ── ⭐ Hit kalıbı · Yaklaşma (cadde) (15 Kas 2026, Bahadır): 17 Eki hit'i (1,2M) kalıbı; ortam sorulmaz (coğrafya
# LRU). Adımlar: cy (onay metni) → cyok (üretim). "Hortum sahil caddesini süpürür" normal yolu değişmez
CADDE_BUTTON = "⭐ Hit kalıbı · Yaklaşma"


def cadde_confirm_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    """Normal onay (✅ Üret / ❌ İptal) + altta ⭐ Hit kalıbı · Yaklaşma."""
    rows = [list(r) for r in confirm_keyboard(di, eid).inline_keyboard]
    rows.append([InlineKeyboardButton(CADDE_BUTTON, callback_data=f"{CALLBACK_PREFIX}cy:{di}:{eid}")])
    return InlineKeyboardMarkup(rows)


def cadde_produce_keyboard(di: str, eid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}cyok:{di}:{eid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def parse_cadde(di_raw: str, eid: str) -> tuple[str, str] | None:
    sel = parse_selection(di_raw, eid)
    if sel is None or sel[1] is None or not _hp().cadde_is_active(sel[1]):
        return None
    return sel


def cadde_confirm_text(domain: str, event: str, cfg: dict | None = None) -> str:
    hp = _hp()
    return (confirm_text(domain, event, cfg)
            + f"\n\nMod: {hp.CADDE_MODE_LABEL}\n"
            + hp.CADDE_CAMERA_LINE
            + "\nHit'in kendi prompt'u: caddenin karşısındaki yüksek balkon, normal lens, kamera hortumu sadece hafifçe "
            "takip eder; hortum palmiyeli sahil caddesini süpürür; park halindeki araç savrulup hurda halinde kalır; "
            "final kameraya yakın. Coğrafya (G1-G6), araç, orta (O1-O2), final (F1-F3), kişi sayısı, kelime sayısı ✋ Onay "
            "mesajında. Hikâye için GPT çağrılmaz.")


# ── ❄️ Donduran fırtına (15 Kas 2026, Bahadır): kod hikâyeli yeni kategori, tek olay. Normal kategori havuzunda
# (DOMAIN_LABELS / DOMAIN_ATTRIBUTES) YOK: düğmesi kategori menüsünün sonunda ayrı satır, sıra numaraları değişmez.
# Adımlar: df (olay menüsü) → dfe (onay metni) → dfok (üretim) → Kie'den önce ✋ Onay. Hikâye için GPT çağrılmaz.
DONMA_CATEGORY_BUTTON = "❄️ Donduran fırtına"
KASIRGA_CATEGORY_BUTTON = "🌀 Kasırga"   # 15 Kas (4)
YER_YARILMASI_CATEGORY_BUTTON = "🌍 Yer yarılması"   # 17 Kas
BARAJ_CATEGORY_BUTTON = "💧 Baraj"   # 27 Kas
CODE_DOMAIN_LABELS = {"frozen_storm_disasters": DONMA_CATEGORY_BUTTON,
                      "hurricane_disasters": KASIRGA_CATEGORY_BUTTON,   # 15 Kas (4): + 🌀 Kasırga
                      "fissure_disasters": YER_YARILMASI_CATEGORY_BUTTON,   # 17 Kas: + 🌍 Yer yarılması
                      "dam_disasters": BARAJ_CATEGORY_BUTTON,   # 27 Kas: + 💧 Baraj
                      "tornado_chase_highway": "🌪️ Kıyı Hortumu",   # 1 Ara (3): 🚓 Kovalamaca + Hortum (deneme)
                      "yeni_disasters": "🆕 Yeni",
                      "hat2_disasters": "🆕 Hat 2",   # 16 Ara: Hat 2 test modları
                      "kayitli_prompt": "💾 Kayıtlı prompt"}   # 16 Ara: /kayitli
CODE_EVENT_LABELS = {"Storm's eye freezes the city": "❄️ Buz fırtınası şehri dondurur",   # 15 Kas (3): sadece etiket
                     "Hurricane winds batter a coastal town": "🌀 Kasırga kıyı kasabasını döver",   # 15 Kas (4)
                     "Earthquake fissure splits a city avenue": "🌍 Cadde yarılır",   # 17 Kas
                     "Dam wall bursts above a town": "💧 Baraj yıkılır",   # 27 Kas
                     "Police chase races a tornado down a highway": "🚓 Kovalamaca + Hortum (deneme)",   # 1 Ara (3)
                     # 8 Ara: 🆕 Yeni menüsü (core.yeni_kategoriler.MODES[*]["event"] → düğme adı)
                     "Dust storm wall sweeps across a desert city": "🏜 Kum fırtınası",
                     "Flooded river tears into a town bridge": "🌉 Nehir taşkını ve köprü",
                     "Giant hailstones pound a town street": "🧊 Dev dolu fırtınası",
                     "Canyon wall collapses into a lake below tour boats": "🪨 Falez çöküşü",
                     "Rain bomb crashes down onto a lake town": "🌧 Yağmur bombası",
                     "Volcano erupts and glowing rocks fall onto a town": "🌋 Lav patlaması"}


def _register_hat2_labels() -> None:
    """16 Ara (4): 🆕 Hat 2 modlarının olayları (core.hat2.MODES[*]["event"], eski adlar dahil) → düğme adı.
    Eksikti: produce() selection_label'da KeyError ile try bloğundan önce düşüyordu (16 Ara 16:58 TR)."""
    import core.hat2 as h2
    for m in h2.MODES.values():
        for k in ("event", "event_eski_16ara3", "event_eski_16ara5"):
            if m.get(k):
                CODE_EVENT_LABELS.setdefault(m[k], f"{h2.MENU_LABEL} / {m['button']}")
    import core.kopru_paris as kp   # 27 Ara
    CODE_EVENT_LABELS.setdefault(kp.EVENT, kp.BUTTON)


_register_hat2_labels()


def donma_event_keyboard() -> InlineKeyboardMarkup:
    """Tek olay + 🔙 Geri (🎲 Rastgele yok: kategoride tek olay var)."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(_hp().DONMA_EVENT_LABEL, callback_data=f"{CALLBACK_PREFIX}dfe")],
        [InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}back")],
    ])


def donma_produce_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}dfok"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def donma_confirm_text(cfg: dict | None = None) -> str:
    hp = _hp()
    cfg = cfg or default_cfg()
    return (f"Kategori: {DONMA_CATEGORY_BUTTON}\n"
            f"Olay: {hp.DONMA_EVENT_LABEL}\n"
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi + 1 danışman preflight GPT çağrısı (hikâye için GPT yok)\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else "")
            + f"\n\nMod: {hp.DONMA_MODE_LABEL}\n"
            + hp.DONMA_CAMERA_LINE
            + "\n" + hp.DONMA_CONFIRM_DESC   # 15 Kas (3): fırtına cephesi (eski metin hp.DONMA_PASIF CONFIRM_DESC_V2)
            + " Coğrafya (G1-G6), araç, orta (O1-O2), final (F1-F3), kişi sayısı, kelime sayısı ✋ Onay mesajında.")


# ── 🌀 Kasırga (15 Kas 2026 (4), Bahadır): kod hikâyeli yeni kategori, tek olay. Normal kategori havuzunda
# (DOMAIN_LABELS / DOMAIN_ATTRIBUTES) YOK: düğmesi kategori menüsünün sonunda ayrı satır, sıra numaraları değişmez.
# Adımlar: ks (olay menüsü) → kse (onay metni) → ksok (üretim) → Kie'den önce ✋ Onay. Hikâye için GPT çağrılmaz.
def kasirga_event_keyboard() -> InlineKeyboardMarkup:
    """Tek olay + 🔙 Geri (🎲 Rastgele yok: kategoride tek olay var)."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(_hp().KASIRGA_EVENT_LABEL, callback_data=f"{CALLBACK_PREFIX}kse")],
        [InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}back")],
    ])


# 21 Kas: olay → coğrafya ekranı (G1-G6 + 🎲 Rastgele + 🔙 Geri; Şehir Afeti sel görünüm menüsü gibi). Adımlar:
# kse (coğrafya ekranı) → ksg:<Gx|r> (onay metni) → ksok:<Gx|r> (üretim). Menüden seçilen G o üretim için sabit,
# diğer eksenler LRU; 🎲 Rastgele bugünkü LRU seçimi (son 3 elenir). Argümansız eski ksok = 🎲 Rastgele.
def parse_kasirga_geo(gid: str) -> tuple[bool, str | None]:
    """Kısa kod → (geçerli mi, G). 'r' = 🎲 Rastgele (None)."""
    if gid == RANDOM_ID:
        return True, None
    if gid in _hp().kasirga_geos():   # 10 Ara: yalnız aktif (simgeli) coğrafyalar
        return True, gid
    return False, None


def kasirga_geo_keyboard() -> InlineKeyboardMarkup:
    """G1-G6 (okunur ad) + 🎲 Rastgele (son 3 coğrafya elenir) + 🔙 Geri (Kasırga olay menüsüne)."""
    hp = _hp()
    buttons = [InlineKeyboardButton(hp.KASIRGA_GEO_BUTTONS[g], callback_data=f"{CALLBACK_PREFIX}ksg:{g}")
               for g in hp.kasirga_geos()]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}ksg:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}ks")])
    return InlineKeyboardMarkup(rows)


def kasirga_geo_text(geo: str | None) -> str:
    hp = _hp()
    return (f"{geo} {hp.KASIRGA_GEO_BUTTONS[geo]}" if geo
            else f"🎲 Rastgele (son {hp.KASIRGA_GEO_BLOCK} coğrafya elenir)")


def kasirga_produce_keyboard(gid: str = RANDOM_ID, kid: str = RANDOM_ID) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}ksok:{gid}:{kid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def kasirga_confirm_text(cfg: dict | None = None, geo: str | None = None) -> str:
    hp = _hp()
    cfg = cfg or default_cfg()
    return (f"Kategori: {KASIRGA_CATEGORY_BUTTON}\n"
            f"Olay: {hp.KASIRGA_EVENT_LABEL}\n"
            f"Coğrafya: {kasirga_geo_text(geo)}\n"
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi + 1 danışman preflight GPT çağrısı (hikâye için GPT yok)\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else "")
            + f"\n\nMod: {hp.KASIRGA_MODE_LABEL}\n"
            + hp.KASIRGA_VERSION_LINE + "\n"
            + hp.KASIRGA_CAMERA_LINE
            + "\n" + hp.KASIRGA_CONFIRM_DESC
            + " Coğrafya (G1-G6), araç, orta (O2-O3), final (F1-F3), kişi sayısı, kelime sayısı ✋ Onay mesajında.")


# ── 🌍 Yer yarılması (17 Kas 2026, Bahadır): kod hikâyeli yeni kategori, tek olay. Normal kategori havuzunda
# (DOMAIN_LABELS / DOMAIN_ATTRIBUTES) YOK: düğmesi kategori menüsünün sonunda ayrı satır, sıra numaraları değişmez.
# Adımlar: yy (olay menüsü) → yye (25 Kas v5: coğrafya ekranı) → yyg:<Gx|r> (onay metni) → yyok:<Gx|r> (üretim) → Kie'den
# önce ✋ Onay. Hikâye için GPT çağrılmaz. Argümansız eski yyok düğmesi = 🎲 Rastgele.
def yer_yarilmasi_event_keyboard() -> InlineKeyboardMarkup:
    """Tek olay + 🔙 Geri (🎲 Rastgele yok: kategoride tek olay var)."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(_hp().YER_YARILMASI_EVENT_LABEL, callback_data=f"{CALLBACK_PREFIX}yye")],
        # 9 Ara: Hat 1 düğmesi; 10 Ara: yy Hat 1 pasif (core/hat1.py MODES_PASIF), düğme yalnız aktifse
        *([[InlineKeyboardButton(_h1().MODES["yy"]["button"], callback_data=f"{CALLBACK_PREFIX}h1m:h1y")]]
          if "yy" in _h1().active_modes() else []),
        [InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}back")],
    ])


def parse_yer_yarilmasi_geo(gid: str) -> tuple[bool, str | None]:
    """Kısa kod → (geçerli mi, G). 'r' = 🎲 Rastgele (None)."""
    if gid == RANDOM_ID:
        return True, None
    if gid in _hp().yer_yarilmasi_menu_geos():   # 1 Ara v7: C1-C6 (v6 Y1-Y6, eski G1-G6 düğmeleri geçersiz)
        return True, gid
    return False, None


def yer_yarilmasi_geo_keyboard() -> InlineKeyboardMarkup:
    """Y1-Y6 (26 Kas v6, okunur ad) + 🎲 Rastgele (son 3 coğrafya elenir) + 🔙 Geri (Yer yarılması olay menüsüne)."""
    hp = _hp()
    labels = hp.yer_yarilmasi_menu_buttons()   # 1 Ara: aktif sürümün menüsü (v7 C1-C6)
    buttons = [InlineKeyboardButton(labels[g], callback_data=f"{CALLBACK_PREFIX}yyg:{g}")
               for g in hp.yer_yarilmasi_menu_geos()]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}yyg:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}yy")])
    return InlineKeyboardMarkup(rows)


def yer_yarilmasi_geo_text(geo: str | None) -> str:
    hp = _hp()
    return (f"{geo} {hp.yer_yarilmasi_menu_buttons()[geo]}" if geo
            else f"🎲 Rastgele (son {hp.YER_YARILMASI_GEO_BLOCK} coğrafya elenir)")


def yer_yarilmasi_produce_keyboard(gid: str = RANDOM_ID, kid: str = RANDOM_ID) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}yyok:{gid}:{kid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def yer_yarilmasi_confirm_text(cfg: dict | None = None, geo: str | None = None) -> str:
    hp = _hp()
    cfg = cfg or default_cfg()
    return (f"Kategori: {YER_YARILMASI_CATEGORY_BUTTON}\n"
            f"Olay: {hp.YER_YARILMASI_EVENT_LABEL}\n"
            f"Coğrafya: {yer_yarilmasi_geo_text(geo)}\n"
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi + 1 danışman preflight GPT çağrısı (hikâye için GPT yok)\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else "")
            + f"\n\nMod: {hp.yer_yarilmasi_menu_texts()[0]}\n"   # 1 Ara: aktif sürüm (v7)
            + hp.yer_yarilmasi_menu_texts()[1] + "\n"
            + hp.YER_YARILMASI_CAMERA_LINE
            + "\n" + hp.yer_yarilmasi_menu_texts()[2]
            + (" Kamera, ışık, orta (O_SU / O_CATLAK), final (F2 / F3 / F4 / F5), kelime sayısı ve tam prompt ✋ Onay "
               "mesajında." if hp.yer_yarilmasi_surum() == "v9"   # 2 Oca 2027: yalnız aktif kodlar
               else " Kamera tarafı, düzen, ışık, orta (O_BUS / O_TRAM / O_SU / O_COKUS), final (F1-F4), kelime sayısı ve "
               "tam prompt ✋ Onay mesajında." if hp.yer_yarilmasi_surum() == "v8"   # 3 Ara v8
               else " Kamera tarafı, düzen, ışık, orta (O_BUS / O_TRAM), final (F1-F4), kelime sayısı ve tam prompt ✋ "
               "Onay mesajında." if hp.yer_yarilmasi_surum() == "v7"
               else " Orta (O_BUS / O_TRAM), final (F_BINA / F_GECIT), kelime sayısı ve tam prompt ✋ Onay mesajında."))


# ── 💧 Baraj (27 Kas 2026, Bahadır): kod hikâyeli yeni kategori, tek olay "Baraj yıkılır". Normal kategori havuzunda
# (DOMAIN_LABELS / DOMAIN_ATTRIBUTES) YOK: düğmesi kategori menüsünün sonunda ayrı satır, sıra numaraları değişmez.
# Adımlar: bj (olay menüsü) → bje (coğrafya ekranı) → bjg:<Bx|r> (onay metni) → bjok:<Bx|r> (üretim) → Kie'den önce
# ✋ Onay. Hikâye için GPT çağrılmaz.
def baraj_event_keyboard() -> InlineKeyboardMarkup:
    """Tek olay + 🔙 Geri (🎲 Rastgele yok: kategoride tek olay var)."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(_hp().BARAJ_EVENT_LABEL, callback_data=f"{CALLBACK_PREFIX}bje")],
        [InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}back")],
    ])


def parse_baraj_geo(gid: str) -> tuple[bool, str | None]:
    """Kısa kod → (geçerli mi, B). 'r' = 🎲 Rastgele (None)."""
    if gid == RANDOM_ID:
        return True, None
    if gid in _hp().baraj_active_geos():   # 9 Ara (5d)
        return True, gid
    return False, None


def baraj_geo_keyboard() -> InlineKeyboardMarkup:
    """B1-B6 (okunur ad) + 🎲 Rastgele (son 2 coğrafya elenir) + 🔙 Geri (Baraj olay menüsüne)."""
    hp = _hp()
    buttons = [InlineKeyboardButton(hp.baraj_geo_buttons()[g], callback_data=f"{CALLBACK_PREFIX}bjg:{g}")
               for g in hp.baraj_active_geos()]   # 9 Ara (5d): v5'te Asya (B3) pasif
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(RANDOM_LABEL, callback_data=f"{CALLBACK_PREFIX}bjg:{RANDOM_ID}")])
    rows.append([InlineKeyboardButton("🔙 Geri", callback_data=f"{CALLBACK_PREFIX}bj")])
    return InlineKeyboardMarkup(rows)


def baraj_geo_text(geo: str | None) -> str:
    hp = _hp()
    return (f"{geo} {hp.baraj_geo_buttons()[geo]}" if geo
            else f"🎲 Rastgele (son {hp.BARAJ_GEO_BLOCK} coğrafya elenir)")


def baraj_produce_keyboard(gid: str = RANDOM_ID, kid: str | None = None) -> InlineKeyboardMarkup:
    """kid (2 Oca 2027 (4), v5): ✅ Üret seçilen kamerayı taşır (re-roll'da korunur)."""
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Üret", callback_data=f"{CALLBACK_PREFIX}bjok:{gid}" + (f":{kid}" if kid else "")),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def baraj_confirm_text(cfg: dict | None = None, geo: str | None = None, cam: str | None = None) -> str:
    hp = _hp()
    import core.baraj_v5 as b5
    cfg = cfg or default_cfg()
    return (f"Kategori: {BARAJ_CATEGORY_BUTTON}\n"
            f"Olay: {hp.BARAJ_EVENT_LABEL}\n"
            f"Coğrafya: {baraj_geo_text(geo)}\n"
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            "Tahmini maliyet: ~175 Kie kredisi + 1 danışman preflight GPT çağrısı (hikâye için GPT yok)\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else "")
            + "\n\nMod: " + {"v5": b5.MODE_LABEL, "v4": hp.BARAJ_V4_MODE_LABEL, "v3": hp.BARAJ_V3_MODE_LABEL}.get(
                hp.baraj_surum(), hp.BARAJ_MODE_LABEL) + "\n"   # 1 Ara; 2 Ara v4; 9 Ara v5
            + {"v5": b5.VERSION_LINE, "v4": hp.BARAJ_V4_VERSION_LINE, "v3": hp.BARAJ_V3_VERSION_LINE}.get(
                hp.baraj_surum(), hp.BARAJ_VERSION_LINE) + "\n"
            + (f"Kamera: {mod_camera_text('baraj', cam)}, sabit, hiç inmez" if hp.baraj_surum() == "v5"   # 2 Oca 2027 (4)
               else hp.BARAJ_V4_CAMERA_MENU_LINE if hp.baraj_surum() == "v4" else hp.BARAJ_CAMERA_LINE)
            + "\n" + {"v5": b5.CONFIRM_DESC, "v4": hp.BARAJ_V4_CONFIRM_DESC, "v3": hp.BARAJ_V3_CONFIRM_DESC}.get(
                hp.baraj_surum(), hp.BARAJ_CONFIRM_DESC)
            + (" Işık (L1-L4)," if hp.baraj_surum() in ("v3", "v4", "v5") else "")
            + " Orta (M1 / M2), final (F1 / F2 / F3), kelime sayısı ve tam prompt ✋ Onay mesajında.")


def approval_keyboard(token: str, save: bool = False) -> InlineKeyboardMarkup:
    rows = [[
        InlineKeyboardButton("✅ Kie'ye gönder", callback_data=f"{CALLBACK_PREFIX}ap:{token}:y"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}ap:{token}:n"),
    ]]
    if save:   # 16 Ara (Aşama 6b): 💾 Kaydet (onayı bozmaz; Kie'ye göndermez)
        rows.append([InlineKeyboardButton("💾 Kaydet", callback_data=f"{CALLBACK_PREFIX}sv:{token}")])
    return InlineKeyboardMarkup(rows)


# ── 16 Ara 2026 (Aşama 6a): Onay'da Kie kredi bakiyesi. Kaynak: KieClient.get_credit (GET {base}/chat/credit, ücretsiz),
# üretim başında okunan değer (main meta["credit_before"]); Onay için ek çağrı yok. Bir video ~175,5 kredi
# (seedance-2-fast, 15 sn).
KIE_VIDEO_KREDI = 175.5


def credit_line(credit) -> str:
    if credit is None:
        return "💳 Kie kredisi: okunamadı (bakiye doğrulanamadı)"
    try:
        value = float(credit)
    except (TypeError, ValueError):
        return f"💳 Kie kredisi: okunamadı ({str(credit)[:40]})"
    line = f"💳 Kie kredisi: {value:g} (bu video ~{KIE_VIDEO_KREDI:g})"
    if value < KIE_VIDEO_KREDI:
        line += "\n⚠️ Kredi yetersiz"
    return line


def saved_list_keyboard(records: list[dict]) -> InlineKeyboardMarkup:
    import core.kayitli as kayit
    return InlineKeyboardMarkup([[InlineKeyboardButton(kayit.label(r), callback_data=f"{CALLBACK_PREFIX}kl:{r['id']}")]
                                 for r in records])


def saved_confirm_keyboard(rid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Onay'a getir", callback_data=f"{CALLBACK_PREFIX}kok:{rid}"),
        InlineKeyboardButton("❌ İptal", callback_data=f"{CALLBACK_PREFIX}x"),
    ]])


def publish_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Yayına geç", callback_data=f"{CALLBACK_PREFIX}y:ok"),
        InlineKeyboardButton("❌ Vazgeç", callback_data=f"{CALLBACK_PREFIX}y:no"),
    ]])


def resend_keyboard(page_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton(
        "🔁 Yeniden gönder", callback_data=f"{CALLBACK_PREFIX}rs:{page_id.replace('-', '')}")]])


CAPTION_MAX_REGEN = 3   # 21 Eki (Aşama 7): 🔄 Yeni caption en fazla 3 kez (GPT çağrısı yok)


def caption_keyboard(page_id: str) -> InlineKeyboardMarkup:
    page = page_id.replace("-", "")
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("📤 Paylaştım", callback_data=f"{CALLBACK_PREFIX}cs:{page}"),
        InlineKeyboardButton("🔄 Yeni caption", callback_data=f"{CALLBACK_PREFIX}cn:{page}"),
    ]])


def caption_text(caption: dict) -> str:
    """Kopyalanmaya hazır tek parça blok (HTML <pre>, tek dokunuşla kopyalanır) + küçük bilgi satırı."""
    import core.caption as cap
    text = f"<pre>{html.escape(cap.block(caption))}</pre>\n{html.escape(cap.info_line(caption))}"
    if caption.get("warning"):
        text += f"\n{html.escape(caption['warning'])}"
    return text


async def send_caption(bot, chat_id: int, page_id: str, caption: dict | None, state: dict | None,
                       bot_data: dict) -> None:
    """21 Eki (Aşama 7): video hazır mesajının altında caption bloğu ve butonlar. Durum bu süreçte saklanır (Yeni caption
    GPT'siz: kalan GPT adaylarından ve şablonlardan)."""
    if not caption:
        return
    key = (page_id or "").replace("-", "")
    if key:
        bot_data.setdefault("captions", {})[key] = {**(state or {}), "caption": caption, "page_id": page_id,
                                                     "regen": 0, "shared": False}
    await safe_send(bot, chat_id, caption_text(caption), parse_mode="HTML",
                    reply_markup=caption_keyboard(page_id) if key else None)


def rating_keyboard(page_id: str) -> InlineKeyboardMarkup:
    page = page_id.replace("-", "")
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("👍", callback_data=f"{CALLBACK_PREFIX}r:{page}:g"),
        InlineKeyboardButton("👎", callback_data=f"{CALLBACK_PREFIX}r:{page}:b"),
    ]])


def parse_selection(di_raw: str, eid: str | None = None) -> tuple[str, str | None] | None:
    """Kısa ID → (domain, olay). Olay None = rastgele (motor seçer). Geçersizse None."""
    if not di_raw.isdigit() or int(di_raw) >= len(DOMAIN_KEYS):
        return None
    domain = DOMAIN_KEYS[int(di_raw)]
    if not domain_active(domain):   # 29 Eki: pasif kategori (eski buton) seçilemez
        return None
    if eid is None or eid == RANDOM_ID:
        return domain, None
    events = domain_events(domain)
    if not eid.isdigit() or int(eid) >= len(events):
        return None
    return domain, events[int(eid)]


def selection_label(event: str | None) -> str:
    """16 Ara (4): bilinmeyen olayda KeyError yok (Hat 2 dolu supercell bu yüzden sessizce düşüyordu); olay adı döner."""
    if not event:
        return RANDOM_LABEL
    return EVENT_LABELS.get(event) or CODE_EVENT_LABELS.get(event) or event


def confirm_text(domain: str, event: str | None, cfg: dict | None = None, view: str | None = None) -> str:
    cfg = cfg or default_cfg()
    return (f"Kategori: {DOMAIN_LABELS[domain]}\n"
            f"Olay: {selection_label(event)}{'' if event else ' (motor seçer)'}\n"
            + (f"Bölge: {view_label(view)}\n" if event in REGION_VIEW_EVENTS else "") +
            f"Mod: {mode_label(cfg['mode'])}\n"
            f"🔍 Ayrıntı: {_onoff(cfg['detail'])} · ✋ Onay: {_onoff(cfg['approval'])}\n"
            f"Tahmini maliyet: {ESTIMATED_COST}\n\n"
            "Üretim sadece ✅ Üret'e basınca başlar."
            + ("\n✋ Onay açık: Kie'ye göndermeden önce son prompt'u gösterip onay isteyeceğim." if cfg["approval"] else ""))


def _allowed_chat(context: ContextTypes.DEFAULT_TYPE) -> int:
    return context.bot_data["allowed_chat_id"]


def _cfg(context: ContextTypes.DEFAULT_TYPE) -> dict:
    return context.bot_data.setdefault("cfg", default_cfg(MODE_TEST))


class TelegramReporter(pipeline.PipelineReporter):
    """Pipeline (ayrı thread + event loop) → bot loop'u. 🔍 Ayrıntı mesajları ve ✋ Onay beklemesi (TUR 29).
    Onay beklenirken restart olursa future kaybolur, Kie çağrılmaz."""

    def __init__(self, bot, chat_id: int, loop: asyncio.AbstractEventLoop, approvals: dict,
                 detail: bool, approval: bool, labels: dict | None = None, timeout: float = APPROVAL_TIMEOUT,
                 saves: dict | None = None):
        self.bot, self.chat_id, self.loop, self.approvals = bot, chat_id, loop, approvals
        # 16 Ara (4): ✋ Onay zorunlu; approval parametresi geriye uyum için duruyor, Onay her zaman istenir
        self.detail, self.needs_approval, self.labels, self.timeout = detail, True, labels or {}, timeout
        self.saves = saves if saves is not None else {}   # 16 Ara: 💾 Kaydet (token -> kayıt bilgisi)

    async def _on_bot_loop(self, coro):
        return await asyncio.wrap_future(asyncio.run_coroutine_threadsafe(coro, self.loop))

    async def _send_sections(self, sections: list[tuple[str, str]], reply_markup=None) -> bool:
        """14 Eki: her parça ağ hatasında yeniden denenir; gitmeyen parça pipeline'ı düşürmez (False döner)."""
        parts = split_message(sections_to_text(sections))
        ok = True
        for i, part in enumerate(parts):
            markup = reply_markup if i == len(parts) - 1 else None
            msg = await self._on_bot_loop(safe_send(self.bot, self.chat_id, part, reply_markup=markup))
            ok = ok and msg is not None
        return ok

    async def generation(self, trace: dict, prompt_data: dict | None = None) -> None:
        if self.detail and trace:
            await self._send_sections(format_generation(trace, self.labels))

    async def final_prompt(self, info: dict) -> None:
        # Onay açıksa son prompt onay mesajında gösterilir (çift mesaj olmasın)
        if self.detail and not self.needs_approval:
            await self._send_sections([format_final_prompt(info)])

    async def approve(self, info: dict) -> bool:
        token = secrets.token_hex(4)
        fut: concurrent.futures.Future = concurrent.futures.Future()
        self.approvals[token] = fut
        title, body = format_final_prompt(info)
        can_save = bool(info.get("kayit"))
        if can_save:   # 16 Ara (Aşama 6b): 💾 Kaydet için Kie'ye gidecek prompt bu süreçte tutulur
            self.saves[token] = info["kayit"]
        sent = await self._send_sections(
            [(title, body + "\n\n" + credit_line(info.get("kie_credit"))
              + "\n\n✋ Kie'ye gönderilsin mi? Onay gelmeden ücretli çağrı yapılmaz.")],
            approval_keyboard(token, save=can_save))
        if not sent:   # 14 Eki: onay mesajı gitmediyse görünmeyen onayı 30 dk beklemek yerine iptal (Kie çağrılmaz)
            self.approvals.pop(token, None)
            log.error("❌ Onay mesajı Telegram'a gönderilemedi; Kie'ye gönderilmedi.")
            return False
        try:
            approved = bool(await asyncio.wait_for(asyncio.wrap_future(fut), self.timeout))
            if approved:   # 16 Ara (4): ✅ basıldı -> Onay'da gösterilen prompt için tek kullanımlık Kie izni
                from infrastructure.kie_client import grant_approval
                grant_approval(info.get("prompt") or "")
            return approved
        except asyncio.TimeoutError:
            self.approvals.pop(token, None)
            await self._on_bot_loop(safe_send(self.bot, self.chat_id,
                                              "⌛ Onay süresi doldu. Kie'ye gönderilmedi, kredi harcanmadı."))
            return False


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_authorized(update, _allowed_chat(context)):
        return
    await update.effective_message.reply_text(
        "DeepMyster üretim botu. /uret ile kategori ve olay seçip video üret. "
        f"Mod: {mode_label(_cfg(context)['mode'])}. /test · /yayin")


async def cmd_uret(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_authorized(update, _allowed_chat(context)):
        return
    if _production_lock.locked():
        await update.effective_message.reply_text(BUSY_TEXT)
        return
    cfg = _cfg(context)
    await update.effective_message.reply_text(menu_text(cfg), reply_markup=domain_keyboard(cfg))


async def cmd_teslim(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/teslim (14 Eki): son 15 günde videosu olup Telegram'a teslim edilmemiş kayıtlar, her biri "🔁 Yeniden
    gönder" düğmesiyle. Kie'ye çağrı yok."""
    if not is_authorized(update, _allowed_chat(context)):
        return
    chat_id = _allowed_chat(context)
    try:
        since = (datetime.now(timezone.utc) - RESEND_WINDOW).isoformat()
        records = await asyncio.to_thread(NotionTracker.find_undelivered, since)
    except Exception as e:
        log.warning(f"⚠️ /teslim: Notion sorgusu başarısız: {e}")
        await safe_send(context.bot, chat_id, f"⚠️ Teslim listesi okunamadı: {str(e)[:200]}")
        return
    if not records:
        await safe_send(context.bot, chat_id, NO_UNDELIVERED_TEXT)
        return
    await safe_send(context.bot, chat_id, f"📦 Teslim edilemeyen {len(records)} kayıt:")
    for rec in records:
        await safe_send(context.bot, chat_id, f"{rec['date'][:16].replace('T', ' ')} UTC | {rec['title'][:80]}",
                        reply_markup=resend_keyboard(rec["page_id"]))


async def cmd_test(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_authorized(update, _allowed_chat(context)):
        return
    context.bot_data["cfg"] = default_cfg(MODE_TEST)
    await update.effective_message.reply_text(
        "🧪 TEST modu açık. Hat gerçek üretimle birebir aynı, sadece YouTube'a yüklenmez. "
        "🔍 Ayrıntı ve ✋ Onay açık. /uret ile başla.")


async def cmd_yayin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_authorized(update, _allowed_chat(context)):
        return
    lock = "\n🔒 Yayın kilidi şu an kapalı: onaylasan da TEST'te kalır." if settings.PUBLISH_LOCKED else ""
    await update.effective_message.reply_text(
        "📢 Yayın moduna geçilsin mi? Bu modda videolar YouTube'a yüklenir; 🔍 Ayrıntı kapanır, ✋ Onay açık kalır."
        + lock,
        reply_markup=publish_keyboard())


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Menü adımları: kategori → olay → onay → üretim. Üretimi sadece ✅ Üret başlatır.
    Ayar, yayın onayı, Kie onayı ve puan butonları üretim sürerken de çalışır."""
    query = update.callback_query
    if not is_authorized(update, _allowed_chat(context)):
        return
    await query.answer()
    action, *args = (query.data or "").removeprefix(CALLBACK_PREFIX).split(":")
    cfg = _cfg(context)

    if action == "x" and not args:
        await query.edit_message_text("❌ İptal edildi. /uret ile yeniden başlayabilirsin.")
        return
    if action == CAMERA_GROUP_HEADER and not args:   # 17 Ara gece: kamera menüsü grup başlığı, menü aynen kalır
        return
    if action == "ap" and len(args) == 2 and args[1] in ("y", "n"):
        await _on_approval(query, context, *args)
        return
    if action == "sv" and len(args) == 1:   # 16 Ara (Aşama 6b): 💾 Kaydet
        await _on_save(query, context, args[0])
        return
    if action in ("kl", "kok") and len(args) == 1:   # 16 Ara (Aşama 6d): /kayitli seçimi → yeni ✋ Onay
        await _on_saved(query, context, action, args[0], cfg)
        return
    if action == "r" and len(args) == 2 and args[1] in RATINGS:
        await _on_rating(query, context, *args)
        return
    if action == "rs" and len(args) == 1 and len(args[0]) == 32:   # 14 Eki: 🔁 Yeniden gönder
        await _on_resend(query, context, args[0])
        return
    if action in ("cs", "cn") and len(args) == 1 and len(args[0]) == 32:   # 21 Eki (Aşama 7): caption butonları
        await (_on_caption_share if action == "cs" else _on_caption_new)(query, context, args[0])
        return
    if action == "t" and args in (["d"], ["o"]):
        if args[0] == "d":
            cfg["detail"] = not cfg["detail"]
        else:   # 16 Ara (4): ✋ Onay zorunlu, kapatılamaz
            cfg["approval"] = True
        await query.edit_message_text(menu_text(cfg) + ("" if args[0] == "d" else f"\n\n{APPROVAL_LOCKED_TEXT}"),
                                      reply_markup=domain_keyboard(cfg))
        return
    if action == "y" and args in (["ok"], ["no"]):
        if args[0] == "no":
            await query.edit_message_text(f"Vazgeçildi. Mod: {mode_label(cfg['mode'])}")
        elif settings.PUBLISH_LOCKED:
            await query.edit_message_text("🔒 Yayın modu kilitli (kullanıcı onayı bekleniyor). Mod: "
                                          f"{mode_label(cfg['mode'])}. YouTube'a hiçbir şey yüklenmez.")
        else:
            context.bot_data["cfg"] = default_cfg(MODE_PUBLISH)
            await query.edit_message_text("📢 YAYIN modu açık: videolar YouTube'a yüklenir. 🔍 Ayrıntı kapalı "
                                          "(/uret menüsünden açılabilir), ✋ Onay zorunlu. /test ile geri dön.")
        return
    if _production_lock.locked():
        await query.edit_message_text(BUSY_TEXT)
        return
    if action == "back" and not args:
        await query.edit_message_text(menu_text(cfg), reply_markup=domain_keyboard(cfg))
        return
    if action in ("h", "hv", "hok"):   # 12 Kas: ⭐ Hit kalıbı
        await _on_hit(query, context, action, args, cfg)
        return
    if action in ("ya", "yav", "yaok"):   # 12 Kas (3): ⭐ Hit kalıbı · Yaklaşma (16 Kas: menüde yok, adımlar duruyor)
        await _on_approach(query, context, action, args, cfg)
        return
    if action in ("kv", "kvok"):   # 1 Ara (3): 🚓 Kovalamaca + Hortum (deneme)
        await _on_kovalamaca(query, context, action, args, cfg)
        return
    if action in ("h1m", "h1g", "h1k", "h1ok"):   # 9 Ara: HAT 1 (Hit kopyası dondurma); 16 Ara: h1k kamera
        await _on_hat1(query, context, action, args, cfg)
        return
    if action in ("h2", "h2m", "h2g", "h2k", "h2ok"):   # 16 Ara (Aşama 9): 🆕 Hat 2; (5) h2g coğrafya
        await _on_hat2(query, context, action, args, cfg)
        return
    if action in ("pb", "pbok"):   # 27 Ara: 🗼 Paris · Bir-Hakeim (Hat 2), 🌉 köprü menüsünde
        await _on_paris(query, context, action, args, cfg)
        return
    if action in ("yk", "ykm", "ykg", "ykk", "ykok"):   # 8 Ara: 🆕 Yeni menüsü (6 kod hikâyeli mod)
        await _on_yeni(query, context, action, args, cfg)
        return
    if action in ("mt", "mtg", "mtk", "mtok", "ht", "htok"):   # 2 Ara (7): 🔥 Mahalle / 🚁 Helikopter tahliyesi
        await _on_ates_tahliye(query, context, action, args, cfg)
        return
    if action in ("hkh", "hkhok"):   # 1 Ara: ⭐ Hit kopyası (hortum)
        await _on_hit_kopya_hortum(query, context, action, args, cfg)
        return
    if action in ("hk", "hkok"):   # 16 Kas: ⭐ Hit kopyası (ateş hortumu)
        await _on_hit_kopya(query, context, action, args, cfg)
        return
    if action in ("hko", "hkook"):   # 20 Kas: ⭐ Hit kopyası (orman yangını)
        await _on_hit_kopya_orman(query, context, action, args, cfg)
        return
    if action in ("hks", "hksok"):   # 21 Kas: ⭐ Hit kopyası (ani sel)
        await _on_hit_kopya_sel(query, context, action, args, cfg)
        return
    if action in ("hkk", "hkkok"):   # 24 Kas: ⭐ Hit kopyası (kül bulutu)
        await _on_hit_kopya_kul(query, context, action, args, cfg)
        return
    if action in ("dz", "dzg", "dzk", "dzok"):   # 12 Kas (5): ⭐ Hit kalıbı · 24 Eylül (dev dalga); 1 Oca: coğrafya, kamera
        await _on_dalga24(query, context, action, args, cfg)
        return
    if action in ("ky", "kyok"):   # 12 Kas (6): ⭐ Hit kalıbı · Yaklaşma (kül bulutu)
        await _on_kul(query, context, action, args, cfg)
        return
    if action in ("oy", "oyok"):   # 13 Kas: ⭐ Hit kalıbı · Yaklaşma (orman yangını)
        await _on_orman(query, context, action, args, cfg)
        return
    if action in ("hy", "hyok"):   # 13 Kas: ⭐ Hit kalıbı · Yaklaşma (helikopter)
        await _on_heli(query, context, action, args, cfg)
        return
    if action in ("ty", "tyok"):   # 14 Kas: ⭐ Hit kalıbı · Yaklaşma (hortum)
        await _on_hortum(query, context, action, args, cfg)
        return
    if action in ("cy", "cyok"):   # 15 Kas: ⭐ Hit kalıbı · Yaklaşma (cadde)
        await _on_cadde(query, context, action, args, cfg)
        return
    if action in ("df", "dfe", "dfok"):   # 15 Kas: ❄️ Donduran fırtına
        await _on_donma(query, context, action, args, cfg)
        return
    if action in ("ks", "kse", "ksg", "ksk", "ksok"):   # 15 Kas (4): 🌀 Kasırga
        await _on_kasirga(query, context, action, args, cfg)
        return
    if action in ("yy", "yye", "yyg", "yyk", "yyok"):   # 17 Kas: 🌍 Yer yarılması
        await _on_yer_yarilmasi(query, context, action, args, cfg)
        return
    if action in ("mrg", "mrk", "mrok"):   # 2 Oca 2027: 🌪️ Hortum marina v3
        await _on_marina(query, context, action, args, cfg)
        return
    if action in ("bj", "bje", "bjg", "bjk", "bjok"):   # 27 Kas: 💧 Baraj
        await _on_baraj(query, context, action, args, cfg)
        return

    sel, view = None, None
    if action == "d" and len(args) == 1:
        sel = parse_selection(args[0])
    elif action in ("e", "ok") and len(args) == 2:
        sel = parse_selection(*args)
    elif action in ("v", "ok") and len(args) == 3:
        # Bölge adımı sadece şehir olaylarında (1 Eki)
        sel = parse_selection(*args[:2])
        valid, view = parse_view(args[2])
        if not valid or sel is None or sel[1] not in REGION_VIEW_EVENTS:
            sel = None
    if sel is None:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event = sel

    if action in ("e", "ok") and _mv().active(event):   # 2 Oca 2027: marina menüsü (eski ✅ Üret de buraya gelir)
        await _on_marina(query, context, "mr", [], cfg)
        return
    if action == "d":
        await query.edit_message_text(f"{DOMAIN_LABELS[domain]}: hangi olay?", reply_markup=event_keyboard(int(args[0])))
    elif action == "e" and event in REGION_VIEW_EVENTS:
        await query.edit_message_text(f"{DOMAIN_LABELS[domain]} / {EVENT_LABELS[event]}\nBölge: hangi görünüm?",
                                      reply_markup=dalga24_view_keyboard(*args) if _hp().dalga24_is_active(event)
                                      else view_keyboard(*args))
    elif action == "e":
        keyboard = (hit_confirm_keyboard(*args) if _hp().is_active(event)
                    else kul_confirm_keyboard(*args) if _hp().kul_is_active(event)   # 12 Kas (6)
                    else orman_confirm_keyboard(*args) if _hp().orman_is_active(event)   # 13 Kas
                    else heli_confirm_keyboard(*args) if _hp().heli_is_active(event)   # 13 Kas: helikopter
                    else hortum_confirm_keyboard(*args) if _hp().hortum_is_active(event)   # 14 Kas: hortum
                    else cadde_confirm_keyboard(*args) if _hp().cadde_is_active(event)   # 15 Kas: cadde
                    else confirm_keyboard(*args))
        await query.edit_message_text(confirm_text(domain, event, cfg), reply_markup=keyboard)
    elif action == "v":
        await query.edit_message_text(confirm_text(domain, event, cfg, view), reply_markup=confirm_keyboard(*args))
    else:
        run_cfg = dict(cfg)   # üretim başlarken mod sabitlenir; sonradan değişiklik bu üretimi etkilemez
        async with _production_lock:
            started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)}"
                       + (f" / {view_label(view)}" if event in REGION_VIEW_EVENTS else "") + "\n"
                       f"Mod: {mode_label(run_cfg['mode'])}\n"
                       + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                          else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
            try:   # 14 Eki: bilgi mesajı gitmese de üretim başlar (kullanıcı ✅ Üret'e bastı)
                await tg_retry(lambda: query.edit_message_text(started))
            except Exception as e:
                log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
            await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                          view=view)


async def _on_hit(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kalıbı adımları: h (ortam menüsü) → hv (onay metni) → hok (üretim). Kie yine ✋ Onay'a bağlı."""
    parsed = parse_hit(*args) if len(args) == (2 if action == "h" else 3) else None
    if parsed is None or (action != "h" and parsed[2] is None):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event, env = parsed
    if action == "h":
        await query.edit_message_text(f"{DOMAIN_LABELS[domain]} / {EVENT_LABELS[event]}\n{HIT_BUTTON}: hangi ortam?",
                                      reply_markup=hit_env_keyboard(args[0], args[1], event))
        return
    if action == "hv":
        await query.edit_message_text(hit_confirm_text(domain, event, env, cfg),
                                      reply_markup=hit_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {HIT_BUTTON} ({env})\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      hit_env=env)


async def _on_approach(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kalıbı · Yaklaşma adımları: ya (ortam menüsü) → yav (onay metni) → yaok (üretim). Kie yine ✋ Onay'a bağlı."""
    parsed = parse_approach(*args) if len(args) == (2 if action == "ya" else 3) else None
    if parsed is None or (action != "ya" and parsed[2] is None):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event, env = parsed
    if action == "ya":
        await query.edit_message_text(f"{DOMAIN_LABELS[domain]} / {EVENT_LABELS[event]}\n{APPROACH_BUTTON}: hangi "
                                      "ortam?", reply_markup=approach_env_keyboard(args[0], args[1], event))
        return
    if action == "yav":
        await query.edit_message_text(approach_confirm_text(domain, event, env, cfg),
                                      reply_markup=approach_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {APPROACH_BUTTON} "
                   f"({env})\nMod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      approach_env=env)


async def _on_hit_kopya(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kopyası (ateş hortumu) adımları: hk (coğrafya menüsü) → hk:<Hx|r> (onay metni) → hkok:<Hx|r>
    (üretim). Kie yine ✋ Onay'a bağlı."""
    parsed = parse_hit_kopya(*args[:2]) if len(args) in (2, 3) else None
    if parsed is None or (action == "hkok" and len(args) != 3):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event = parsed
    if action == "hk" and len(args) == 2:
        await query.edit_message_text(f"{_hp().HIT_KOPYA_MODE_LABEL}\nHangi coğrafya?",
                                      reply_markup=hit_kopya_geo_keyboard(*args))
        return
    ok, geo = parse_hit_kopya_geo(args[2])
    if not ok:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "hk":
        await query.edit_message_text(hit_kopya_confirm_text(domain, event, cfg, geo),
                                      reply_markup=hit_kopya_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {HIT_KOPYA_BUTTON} / "
                   f"{hit_kopya_geo_label(geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      hit_kopya_ates=True, hit_kopya_ates_geo=geo)


async def _on_kovalamaca(query, context, action: str, args: list[str], cfg: dict) -> None:
    """🚓 Kovalamaca + Hortum (deneme) adımları: kv (coğrafya menüsü) → kv:<Gx|r> (onay metni) → kvok:<Gx|r> (üretim)."""
    hp = _hp()
    if not kovalamaca_available(hp.KOVALAMACA_MENU_DOMAIN):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "kv" and not args:
        await query.edit_message_text(f"{hp.KOVALAMACA_BUTTON}\nHangi coğrafya?", reply_markup=kovalamaca_geo_keyboard())
        return
    ok, geo = parse_kovalamaca_geo(args[0]) if len(args) == 1 else (False, None)
    if not ok:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "kv":
        await query.edit_message_text(kovalamaca_confirm_text(cfg, geo), reply_markup=kovalamaca_produce_keyboard(args[0]))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[hp.KOVALAMACA_MENU_DOMAIN]} / {hp.KOVALAMACA_BUTTON} / "
                   f"{kovalamaca_geo_text(geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), hp.KOVALAMACA_DOMAIN, hp.KOVALAMACA_EVENT, cfg=run_cfg,
                      bot_data=context.bot_data, kovalamaca=True, kovalamaca_geo=geo)


async def _on_hit_kopya_hortum(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kopyası (hortum) adımları: hkh (coğrafya menüsü) → hkh:<Gx|r> (onay metni) → hkhok:<Gx|r> (üretim)."""
    parsed = parse_hortum(*args[:2]) if len(args) in (2, 3) else None
    if parsed is None or (action == "hkhok" and len(args) != 3):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event = parsed
    hp = _hp()
    if action == "hkh" and len(args) == 2:
        await query.edit_message_text(f"{hp.HIT_KOPYA_HORTUM_MODE_LABEL}\nHangi coğrafya?",
                                      reply_markup=hit_kopya_hortum_geo_keyboard(*args))
        return
    ok, geo = parse_hit_kopya_hortum_geo(args[2])
    if not ok:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "hkh":
        await query.edit_message_text(hit_kopya_hortum_confirm_text(domain, event, cfg, geo),
                                      reply_markup=hit_kopya_hortum_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / "
                   f"{hp.HIT_KOPYA_HORTUM_BUTTON} / {hit_kopya_hortum_geo_label(geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      hit_kopya_hortum=True, hit_kopya_hortum_geo=geo)


async def _on_hit_kopya_orman(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kopyası (orman yangını) adımları: hko (onay metni) → hkook (üretim). Kie yine ✋ Onay'a bağlı."""
    parsed = parse_hit_kopya_orman(*args) if len(args) == 2 else None
    if parsed is None:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event = parsed
    if action == "hko":
        await query.edit_message_text(hit_kopya_orman_confirm_text(domain, event, cfg),
                                      reply_markup=hit_kopya_orman_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {HIT_KOPYA_BUTTON}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      hit_kopya_orman=True)


async def _on_hit_kopya_sel(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kopyası (ani sel) adımları: hks (görünüm menüsü) → hks:<vi|r> (onay metni) → hksok:<vi|r> (üretim).
    Kie yine ✋ Onay'a bağlı."""
    hp = _hp()
    if not hit_kopya_sel_available(hp.HIT_KOPYA_SEL_DOMAIN):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "hks" and not args:
        await query.edit_message_text(f"{hp.HIT_KOPYA_SEL_MODE_LABEL}\nHangi bölge?",
                                      reply_markup=hit_kopya_sel_view_keyboard())
        return
    ok, view = parse_view(args[0]) if len(args) == 1 else (False, None)
    if not ok:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "hks":
        await query.edit_message_text(hit_kopya_sel_confirm_text(view, cfg),
                                      reply_markup=hit_kopya_sel_produce_keyboard(args[0]))
        return
    run_cfg = dict(cfg)
    domain, event = hp.HIT_KOPYA_SEL_DOMAIN, hp.HIT_KOPYA_SEL_EVENTS[0]
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {HIT_KOPYA_SEL_BUTTON} / "
                   f"{hit_kopya_sel_view_text(view)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      view=view, hit_kopya_sel=True)


async def _on_hit_kopya_kul(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kopyası (kül bulutu) adımları: hkk (coğrafya menüsü) → hkk:<Vx|r> (onay metni) → hkkok:<Vx|r>
    (üretim). Kie yine ✋ Onay'a bağlı."""
    hp = _hp()
    if not hit_kopya_kul_available(hp.HIT_KOPYA_KUL_DOMAIN):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "hkk" and not args:
        await query.edit_message_text(f"{hp.HIT_KOPYA_KUL_MODE_LABEL}\nHangi coğrafya?",
                                      reply_markup=hit_kopya_kul_geo_keyboard())
        return
    ok, geo = parse_hit_kopya_kul_geo(args[0]) if len(args) == 1 else (False, None)
    if not ok:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "hkk":
        await query.edit_message_text(hit_kopya_kul_confirm_text(geo, cfg),
                                      reply_markup=hit_kopya_kul_produce_keyboard(args[0]))
        return
    run_cfg = dict(cfg)
    domain, event = hp.HIT_KOPYA_KUL_DOMAIN, hp.HIT_KOPYA_KUL_EVENTS[0]
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {HIT_KOPYA_KUL_BUTTON} / "
                   f"{hit_kopya_kul_geo_label(geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      hit_kopya_kul=True, hit_kopya_kul_geo=geo)


async def _on_dalga24(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kalıbı · 24 Eylül adımları: dz (coğrafya) → dzg (kamera) → dzk (onay metni) → dzok (üretim). Kie yine ✋
    Onay'a bağlı. Eski mesajdaki seçimsiz ✅ Üret (dzok:di:ei) üretmez, coğrafya ekranını açar."""
    import core.kamera_menu as km
    if action == "dzok" and len(args) == 2:
        action = "dz"
    parsed = parse_dalga24(*args[:2]) if len(args) == {"dz": 2, "dzg": 3}.get(action, 4) else None
    ok, geo = parse_dalga24_geo(args[2]) if parsed and len(args) > 2 else (True, None)
    ok_cam, cam = km.parse("dalga24", args[3], RANDOM_ID, geo) if parsed and len(args) > 3 else (True, None)
    if parsed is None or not ok or not ok_cam:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event = parsed
    if action == "dz":
        await query.edit_message_text(f"{DALGA24_BUTTON}\nHangi coğrafya?", reply_markup=dalga24_geo_keyboard(*args))
        return
    di, ei, gid = args[:3]
    if action == "dzg":
        last = await mod_last_camera("dalga24")
        await query.edit_message_text(f"{DALGA24_BUTTON}\nCoğrafya: {dalga24_geo_text(geo)}\nHangi kamera?",
                                      reply_markup=mod_camera_keyboard("dalga24", f"dzk:{di}:{ei}:{gid}",
                                                                       f"dz:{di}:{ei}", last, geo))
        return
    if action == "dzk":
        await query.edit_message_text(dalga24_confirm_text(domain, event, cfg, geo, cam),
                                      reply_markup=dalga24_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {DALGA24_BUTTON} / "
                   f"{dalga24_geo_text(geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      dalga24=True, dalga24_geo=geo, mod_cam=cam)


async def _on_kul(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kalıbı · Yaklaşma (kül bulutu) adımları: ky (onay metni) → kyok (üretim). Kie yine ✋ Onay'a bağlı."""
    parsed = parse_kul(*args) if len(args) == 2 else None
    if parsed is None:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event = parsed
    if action == "ky":
        await query.edit_message_text(kul_confirm_text(domain, event, cfg), reply_markup=kul_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {KUL_BUTTON}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      kul_yaklasma=True)


async def _on_orman(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kalıbı · Yaklaşma (orman yangını) adımları: oy (onay metni) → oyok (üretim). Kie yine ✋ Onay'a bağlı."""
    parsed = parse_orman(*args) if len(args) == 2 else None
    if parsed is None:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event = parsed
    if action == "oy":
        await query.edit_message_text(orman_confirm_text(domain, event, cfg),
                                      reply_markup=orman_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {ORMAN_BUTTON}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      orman_yaklasma=True)


async def _on_heli(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kalıbı · Yaklaşma (helikopter) adımları: hy (onay metni) → hyok (üretim). Kie yine ✋ Onay'a bağlı."""
    parsed = parse_heli(*args) if len(args) == 2 else None
    if parsed is None:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event = parsed
    if action == "hy":
        await query.edit_message_text(heli_confirm_text(domain, event, cfg),
                                      reply_markup=heli_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {HELI_BUTTON}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      heli_yaklasma=True)


async def _on_hortum(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kalıbı · Yaklaşma (hortum) adımları: ty (onay metni) → tyok (üretim). Kie yine ✋ Onay'a bağlı."""
    parsed = parse_hortum(*args) if len(args) == 2 else None
    if parsed is None:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event = parsed
    if action == "ty":
        await query.edit_message_text(hortum_confirm_text(domain, event, cfg),
                                      reply_markup=hortum_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {HORTUM_BUTTON}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      hortum_yaklasma=True)


async def _on_cadde(query, context, action: str, args: list[str], cfg: dict) -> None:
    """⭐ Hit kalıbı · Yaklaşma (cadde) adımları: cy (onay metni) → cyok (üretim). Kie yine ✋ Onay'a bağlı."""
    parsed = parse_cadde(*args) if len(args) == 2 else None
    if parsed is None:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    domain, event = parsed
    if action == "cy":
        await query.edit_message_text(cadde_confirm_text(domain, event, cfg),
                                      reply_markup=cadde_produce_keyboard(*args))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DOMAIN_LABELS[domain]} / {selection_label(event)} / {CADDE_BUTTON}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), domain, event, cfg=run_cfg, bot_data=context.bot_data,
                      cadde_yaklasma=True)


async def _on_donma(query, context, action: str, args: list[str], cfg: dict) -> None:
    """❄️ Donduran fırtına adımları: df (olay menüsü) → dfe (onay metni) → dfok (üretim). Kie yine ✋ Onay'a bağlı."""
    if args or not _hp().DONMA_MENU_AKTIF:   # 3 Ara: menüden kalktı, eski düğme geçersiz
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    hp = _hp()
    if action == "df":
        await query.edit_message_text(f"{DONMA_CATEGORY_BUTTON}: hangi olay?", reply_markup=donma_event_keyboard())
        return
    if action == "dfe":
        await query.edit_message_text(donma_confirm_text(cfg), reply_markup=donma_produce_keyboard())
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {DONMA_CATEGORY_BUTTON} / {hp.DONMA_EVENT_LABEL}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), hp.DONMA_DOMAIN, hp.DONMA_EVENT, cfg=run_cfg,
                      bot_data=context.bot_data, donma_firtina=True)


async def _on_kasirga(query, context, action: str, args: list[str], cfg: dict) -> None:
    """🌀 Kasırga adımları: ks (olay menüsü) → kse (coğrafya ekranı) → ksg:<Gx|r> (onay metni) → ksok:<Gx|r>
    (üretim). Kie yine ✋ Onay'a bağlı."""
    hp = _hp()
    if not hp.KASIRGA_MENU_AKTIF:   # 17 Ara: eski düğmeler (menüden kalktı, simge kuralı)
        await query.edit_message_text(f"{KASIRGA_CATEGORY_BUTTON} pasif: {hp.KASIRGA_PASIF_NEDEN}. /uret ile başka "
                                      "kategori seç.")
        return
    if action in ("ks", "kse") and args:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "ks":
        await query.edit_message_text(f"{KASIRGA_CATEGORY_BUTTON}: hangi olay?", reply_markup=kasirga_event_keyboard())
        return
    if action == "kse":
        await query.edit_message_text(f"{hp.KASIRGA_EVENT_LABEL}\nHangi coğrafya?", reply_markup=kasirga_geo_keyboard())
        return
    if action == "ksok" and not args:   # eski mesajdaki argümansız düğme: 🎲 Rastgele (eski davranış)
        args = [RANDOM_ID]
    import core.kamera_menu as km
    ok, geo = parse_kasirga_geo(args[0]) if len(args) in (1, 2) else (False, None)
    ok_cam, cam = km.parse("kasirga", args[1], RANDOM_ID) if len(args) == 2 else (True, None)
    if not ok or not ok_cam or (action == "ksg" and len(args) != 1) or (action == "ksk" and len(args) != 2):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "ksg":   # 16 Ara (2): kamera menüsü
        last = await mod_last_camera("kasirga")
        await query.edit_message_text(f"{hp.KASIRGA_EVENT_LABEL}\nCoğrafya: {kasirga_geo_text(geo)}\nHangi kamera?",
                                      reply_markup=mod_camera_keyboard("kasirga", f"ksk:{args[0]}", "kse", last))
        return
    if action == "ksk":
        await query.edit_message_text(kasirga_confirm_text(cfg, geo) + f"\nKamera: {mod_camera_text('kasirga', cam)}",
                                      reply_markup=kasirga_produce_keyboard(args[0], args[1]))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {KASIRGA_CATEGORY_BUTTON} / {hp.KASIRGA_EVENT_LABEL} / "
                   f"{kasirga_geo_text(geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), hp.KASIRGA_DOMAIN, hp.KASIRGA_EVENT, cfg=run_cfg,
                      bot_data=context.bot_data, kasirga=True, kasirga_geo=geo, mod_cam=cam)


async def _on_yer_yarilmasi(query, context, action: str, args: list[str], cfg: dict) -> None:
    """🌍 Yer yarılması adımları: yy (olay menüsü) → yye (coğrafya ekranı) → yyg:<Gx|r> (onay metni) → yyok:<Gx|r>
    (üretim). Kie yine ✋ Onay'a bağlı."""
    hp = _hp()
    if action in ("yy", "yye") and args:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "yy":
        await query.edit_message_text(f"{YER_YARILMASI_CATEGORY_BUTTON}: hangi olay?",
                                      reply_markup=yer_yarilmasi_event_keyboard())
        return
    if action == "yye":
        await query.edit_message_text(f"{hp.YER_YARILMASI_EVENT_LABEL}\nHangi coğrafya?",
                                      reply_markup=yer_yarilmasi_geo_keyboard())
        return
    if action == "yyok" and not args:   # eski mesajdaki argümansız düğme: 🎲 Rastgele
        args = [RANDOM_ID]
    import core.kamera_menu as km
    ok, geo = parse_yer_yarilmasi_geo(args[0]) if len(args) in (1, 2) else (False, None)
    ok_cam, cam = km.parse("yer_yarilmasi", args[1], RANDOM_ID) if len(args) == 2 else (True, None)
    if not ok or not ok_cam or (action == "yyg" and len(args) != 1) or (action == "yyk" and len(args) != 2):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "yyg":   # 16 Ara (2): kamera menüsü
        last = await mod_last_camera("yer_yarilmasi")
        await query.edit_message_text(f"{hp.YER_YARILMASI_EVENT_LABEL}\nCoğrafya: {yer_yarilmasi_geo_text(geo)}\n"
                                      "Hangi kamera?",
                                      reply_markup=mod_camera_keyboard("yer_yarilmasi", f"yyk:{args[0]}", "yye", last))
        return
    if action == "yyk":
        await query.edit_message_text(yer_yarilmasi_confirm_text(cfg, geo)
                                      + f"\nKamera: {mod_camera_text('yer_yarilmasi', cam)}",
                                      reply_markup=yer_yarilmasi_produce_keyboard(args[0], args[1]))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {YER_YARILMASI_CATEGORY_BUTTON} / {hp.YER_YARILMASI_EVENT_LABEL} / "
                   f"{yer_yarilmasi_geo_text(geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), hp.YER_YARILMASI_DOMAIN, hp.YER_YARILMASI_EVENT,
                      cfg=run_cfg, bot_data=context.bot_data, yer_yarilmasi=True, yer_yarilmasi_geo=geo, mod_cam=cam)


async def _on_baraj(query, context, action: str, args: list[str], cfg: dict) -> None:
    """💧 Baraj adımları: bj (olay menüsü) → bje (coğrafya) → bjg:<Bx|r> (kamera) → bjk:<Bx|r>:<Kx|r> (onay metni) →
    bjok:<Bx|r>:<Kx|r> (üretim). Kie yine ✋ Onay'a bağlı. Kamera adımı yalnız v5'te (2 Oca 2027 (4)); eski mesajdaki
    kamerasız ✅ Üret üretmez, kamera ekranını açar. v2-v4: bjg → onay metni → bjok:<Bx|r>, eskisi gibi."""
    hp = _hp()
    if action in ("bj", "bje") and args:
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "bj":
        await query.edit_message_text(f"{BARAJ_CATEGORY_BUTTON}: hangi olay?", reply_markup=baraj_event_keyboard())
        return
    if action == "bje":
        await query.edit_message_text(f"{hp.BARAJ_EVENT_LABEL}\nHangi coğrafya?", reply_markup=baraj_geo_keyboard())
        return
    menu, cam = hp.baraj_surum() == "v5", None
    if menu and action == "bjok" and len(args) == 1:
        action = "bjg"
    ok, geo = parse_baraj_geo(args[0]) if len(args) == (2 if menu and action != "bjg" else 1) else (False, None)
    if ok and len(args) == 2:
        import core.kamera_menu as km
        ok, cam = km.parse("baraj", args[1], RANDOM_ID)
    if not ok or (action == "bjk" and not menu):
        await query.edit_message_text("Geçersiz seçim. /uret ile tekrar dene.")
        return
    if action == "bjg" and menu:
        last = await mod_last_camera("baraj")
        await query.edit_message_text(f"{hp.BARAJ_EVENT_LABEL}\nCoğrafya: {baraj_geo_text(geo)}\nHangi kamera?",
                                      reply_markup=mod_camera_keyboard("baraj", f"bjk:{args[0]}", "bje", last))
        return
    if action == "bjk":
        await query.edit_message_text(baraj_confirm_text(cfg, geo, cam),
                                      reply_markup=baraj_produce_keyboard(args[0], args[1]))
        return
    if action == "bjg":
        await query.edit_message_text(baraj_confirm_text(cfg, geo), reply_markup=baraj_produce_keyboard(args[0]))
        return
    run_cfg = dict(cfg)
    async with _production_lock:
        started = (f"🚀 Üretim başladı: {BARAJ_CATEGORY_BUTTON} / {hp.BARAJ_EVENT_LABEL} / {baraj_geo_text(geo)}\n"
                   f"Mod: {mode_label(run_cfg['mode'])}\n"
                   + ("Senaryo → video. YouTube'a yüklenmez." if run_cfg["mode"] == MODE_TEST
                      else "Senaryo → video → YouTube.") + " Birkaç dakika sürer.")
        try:
            await tg_retry(lambda: query.edit_message_text(started))
        except Exception as e:
            log.warning(f"⚠️ 'Üretim başladı' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), hp.BARAJ_DOMAIN, hp.BARAJ_EVENT, cfg=run_cfg,
                      bot_data=context.bot_data, baraj=True, baraj_geo=geo, mod_cam=cam)


async def _on_caption_share(query, context, page: str) -> None:
    """📤 Paylaştım: Paylaşımlar'a tek satır (aynı üretim için ikinci kez basılırsa yeni satır açmaz)."""
    import core.caption as cap
    chat = _allowed_chat(context)
    state = context.bot_data.setdefault("captions", {}).get(page)
    if not state:
        await safe_send(context.bot, chat, "Caption bu oturumda yok (bot yeniden başlamış). Paylaşımlar'a elle ekle.")
        return
    try:
        row, new = await asyncio.to_thread(NotionTracker.add_shared_post, state["caption"],
                                           EVENT_LABELS.get(state.get("event"))
                                           or CODE_EVENT_LABELS.get(state.get("event"), state.get("event") or ""),
                                           state["page_id"], cap.today_tr())
    except Exception as e:
        log.warning(f"⚠️ Paylaşımlar'a yazılamadı: {e}")
        await safe_send(context.bot, chat, f"❌ Paylaşımlar'a yazılamadı: {str(e)[:200]}")
        return
    state["shared"] = True
    await safe_send(context.bot, chat, "📤 Paylaşımlar'a kaydedildi." if new
                    else "📤 Bu üretim zaten Paylaşımlar'da; yeni satır açılmadı.")


async def _on_caption_new(query, context, page: str) -> None:
    """🔄 Yeni caption: GPT ÇAĞRISI YOK; kalan GPT adayları + şablonlar, aynı kontrollerle (en fazla 3 kez)."""
    import core.caption as cap
    chat = _allowed_chat(context)
    state = context.bot_data.setdefault("captions", {}).get(page)
    if not state:
        await safe_send(context.bot, chat, "Caption bu oturumda yok (bot yeniden başlamış).")
        return
    if state["regen"] >= CAPTION_MAX_REGEN:
        await safe_send(context.bot, chat, f"🔄 En fazla {CAPTION_MAX_REGEN} kez yeni caption üretilir.")
        return
    shown = state.setdefault("shown", [state["caption"]["title"]])
    descs = state.setdefault("descriptions", [state["caption"]["description"]])
    tag_sets = state.setdefault("tag_sets", [state["caption"]["hashtags"]])
    c = cap.choose(state["event"], state.get("info") or {}, state.get("candidates"), state.get("ctx") or {},
                   random.Random(), exclude_titles=shown, exclude_tag_sets=tag_sets, exclude_descriptions=descs)
    state["regen"] += 1
    shown.append(c["title"])
    descs.append(c["description"])
    tag_sets.append(c["hashtags"])
    state["caption"] = c
    await asyncio.to_thread(NotionTracker(page_id=state["page_id"]).record_caption, cap.block(c))
    await safe_send(context.bot, chat, caption_text(c), parse_mode="HTML", reply_markup=caption_keyboard(state["page_id"]))


async def _on_approval(query, context, token: str, answer: str) -> None:
    fut = context.bot_data.setdefault("approvals", {}).pop(token, None)
    await query.edit_message_reply_markup(reply_markup=None)
    if fut is None or fut.done():
        await safe_send(context.bot, _allowed_chat(context),
                        "Bu onay artık geçerli değil (süresi doldu veya bot yeniden başladı).")
        return
    approved = answer == "y"
    fut.set_result(approved)
    await safe_send(context.bot, _allowed_chat(context), "✅ Onaylandı, Kie'ye gönderiliyor." if approved
                    else "❌ İptal edildi. Kie'ye gönderilmeyecek, kredi harcanmayacak.")


async def _on_save(query, context, token: str) -> None:
    """💾 Kaydet: Onay mesajındaki prompt + mod + coğrafya + kamera + tarih (core/kayitli.py). Onayı bozmaz."""
    import core.kayitli as kayit
    k = context.bot_data.setdefault("saves", {}).get(token)
    if not k:
        await safe_send(context.bot, _allowed_chat(context), "Bu prompt artık kaydedilemiyor (bot yeniden başladı).")
        return
    rid = await asyncio.to_thread(kayit.save, k["info"], k.get("structure"), kayit.NEDEN_ELLE, k.get("event", ""),
                                  k.get("domain", ""), k.get("page_id", ""))
    await safe_send(context.bot, _allowed_chat(context), save_result_text(rid))


def save_result_text(rid: str | None) -> str:
    """💾 Kaydet sonucu (16 Ara ek talimat): Notion'a yazıldıysa normal, yerel yedeğe düştüyse uyarı."""
    import core.kayitli as kayit
    if not rid:
        return "⚠️ Prompt kaydedilemedi."
    if kayit.is_local(rid):
        return f"💾 {kayit.YEREL_UYARI} ({rid}). /kayitli ile geri getirilir."
    return "💾 Notion \"Kayıtlı Promptlar\"a kaydedildi. /kayitli ile geri getirilir."


async def cmd_kayitli(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/kayitli (16 Ara, Aşama 6d): son kayıtlı prompt'lar. Seçilen prompt yeni ✋ Onay'da AYNEN döner."""
    import core.kayitli as kayit
    if not is_authorized(update, _allowed_chat(context)):
        return
    records = await asyncio.to_thread(kayit.recent)
    if not records:
        await update.effective_message.reply_text("💾 Kayıtlı prompt yok.")
        return
    await update.effective_message.reply_text(f"💾 Son {len(records)} kayıtlı prompt:",
                                              reply_markup=saved_list_keyboard(records))


async def _on_saved(query, context, action: str, rid: str, cfg: dict) -> None:
    import core.kayitli as kayit
    rec = await asyncio.to_thread(kayit.get, rid)
    if not rec:
        await query.edit_message_text("Kayıt bulunamadı. /kayitli ile tekrar dene.")
        return
    if action == "kl":
        await query.edit_message_text(
            f"💾 {kayit.label(rec)}\n\n{rec['prompt'][:3000]}\n\n✋ Onay her zaman açık: önce yeni Onay mesajı gelir, "
            "Onay'sız Kie'ye gitmez.", reply_markup=saved_confirm_keyboard(rid))
        return
    if _production_lock.locked():
        await query.edit_message_text(BUSY_TEXT)
        return
    run_cfg = {**cfg, "approval": True}   # Onay'sız Kie'ye asla gitmez
    async with _production_lock:
        try:
            await tg_retry(lambda: query.edit_message_text(f"🚀 Kayıtlı prompt {rid} hazırlanıyor, ✋ Onay gelecek."))
        except Exception as e:
            log.warning(f"⚠️ 'Kayıtlı prompt' mesajı güncellenemedi: {e}")
        await produce(context.bot, _allowed_chat(context), rec.get("domain") or kayit.DOMAIN, None, cfg=run_cfg,
                      bot_data=context.bot_data, kayitli=rid)


async def _on_rating(query, context, page: str, code: str) -> None:
    value, icon = RATINGS[code]
    await asyncio.to_thread(NotionTracker(page_id=page).set_rating, value)
    archive_dir = context.bot_data.setdefault("archives", {}).get(page)
    if archive_dir:
        try:
            update_meta(archive_dir, rating=value)
        except OSError as e:
            log.warning(f"⚠️ Puan meta.json'a yazılamadı: {e}")
    await query.edit_message_reply_markup(reply_markup=None)
    await safe_send(context.bot, _allowed_chat(context), f"{icon} Puan kaydedildi: {value}")


async def _on_resend(query, context, page: str) -> None:
    """🔁 Yeniden gönder (14 Eki): kaydı Notion'dan okur, Kie'ye çağrı yapmadan arşivden ya da Kie linkinden gönderir."""
    chat_id = _allowed_chat(context)
    try:
        rec = await asyncio.to_thread(NotionTracker.get_record, page)
    except Exception as e:
        await safe_send(context.bot, chat_id, f"⚠️ Kayıt okunamadı: {str(e)[:200]}")
        return
    if not rec:
        await safe_send(context.bot, chat_id, "⚠️ Kayıt bulunamadı (Notion kapalı ya da kayıt silinmiş).")
        return
    if rec["telegram_file_id"]:
        await safe_send(context.bot, chat_id, f"✅ Bu video zaten teslim edildi: {rec['title'][:80]}")
        return
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except Exception as e:
        log.warning(f"⚠️ Düğme kaldırılamadı: {e}")
    await redeliver(context.bot, chat_id, context.bot_data, rec)


def _run_pipeline_blocking(kwargs: dict) -> dict:
    # Pipeline kendi event loop'unda, ayrı thread'de: bot üretim sırasında cevap vermeye devam eder
    return asyncio.run(pipeline.run_pipeline(**kwargs))


# 16 Ara 2026 (4), Bahadır (sessiz hata yok): üretim akışındaki her hata Telegram'a kısa Türkçe mesajla gider.
STAGE_PREP = "hazırlık"
_REASON_STAGES = {"no_valid_scenario": "senaryo", "structure_check": "prompt kurma", "event_mismatch": "prompt kurma",
                  "dolu_sahne": "prompt kurma",   # 17 Ara toplu (madde 1)
                  "preflight_api": "prompt kurma", "preflight_content": "prompt kurma", "content_filter": "Kie"}


def stop_text(stage: str, error, credit_spent: bool = False, keep_lines: bool = False) -> str:
    """"❌ Üretim durdu: <aşama> — <kısa hata>"; Kie task açılmadıysa "Kredi harcanmadı." eklenir."""
    err = str(error or "Bilinmeyen hata").strip()
    if err.startswith("❌ Dolu sahne şartı sağlanamadı"):   # 17 Ara toplu (madde 1): talimattaki mesaj aynen
        return err.splitlines()[0] + ("" if credit_spent else "\nKredi harcanmadı.")
    short = err[:1500] if keep_lines else (" ".join(err.split())[:300] or "Bilinmeyen hata")
    return f"❌ Üretim durdu: {stage or 'bilinmeyen aşama'} — {short}" + ("" if credit_spent else "\nKredi harcanmadı.")


async def produce(bot, chat_id: int, *args, **kwargs) -> None:
    """Üretimi başlatır; _produce içinde (etiket, ayar, rapor kurulumu dahil) yakalanmamış hiçbir hata sessiz kalmaz.
    16 Ara (4): Hat 2 dolu supercell'de selection_label KeyError'u try bloğundan önce fırlıyor, Telegram'a hiçbir şey
    gitmiyordu."""
    try:
        await _produce(bot, chat_id, *args, **kwargs)
    except Exception as e:   # noqa: BLE001 - son güvenlik ağı
        log.error(f"❌ Telegram üretimi başlamadan/teslimde çöktü: {e}", exc_info=True)
        if status.data.get("state") == "running":
            status.fail(f"Telegram üretimi çöktü: {e}")
        await safe_send(bot, chat_id, stop_text(STAGE_PREP, f"{type(e).__name__}: {e}"))


async def _produce(bot, chat_id: int, domain: str, event: str | None = None, cfg: dict | None = None,
                  bot_data: dict | None = None, view: str | None = None, hit_env: str | None = None,
                  approach_env: str | None = None, dalga24: bool = False, kul_yaklasma: bool = False,
                  orman_yaklasma: bool = False, heli_yaklasma: bool = False,
                  hortum_yaklasma: bool = False, cadde_yaklasma: bool = False,
                  donma_firtina: bool = False, kasirga: bool = False, hit_kopya_ates: bool = False,
                  yer_yarilmasi: bool = False, hit_kopya_orman: bool = False, hit_kopya_sel: bool = False,
                  kasirga_geo: str | None = None, hit_kopya_kul: bool = False,
                  hit_kopya_kul_geo: str | None = None, yer_yarilmasi_geo: str | None = None,
                  hit_kopya_ates_geo: str | None = None, baraj: bool = False,
                  baraj_geo: str | None = None, hit_kopya_hortum: bool = False,
                  hit_kopya_hortum_geo: str | None = None, kovalamaca: bool = False,
                  kovalamaca_geo: str | None = None, ates_tahliye: str | None = None,
                  yeni_kategori: str | None = None, yeni_kategori_geo: str | None = None,
                  hat1: str | None = None, hat1_geo: str | None = None, hat1_cam: str | None = None,
                  hat2: str | None = None, kayitli: str | None = None, mod_cam: str | None = None,
                  hat2_geo: str | None = None, dalga24_geo: str | None = None,
                  ates_tahliye_geo: str | None = None, marina_geo: str | None = None) -> None:
    """Pipeline'ı çalıştırır, sonucu ve videoyu sohbete gönderir. Hiçbir hata dışarı sızmaz.
    TEST modunda skip_upload: YouTube adımı hiç çağrılmaz; hattın geri kalanı yayınla birebir aynı.
    14 Eki: her Telegram gönderimi ayrı korunur (safe_send / deliver_video); sonuç mesajı düşse de video gönderilir."""
    cfg = cfg or default_cfg(MODE_TEST)
    bot_data = bot_data if bot_data is not None else {}
    reporter = TelegramReporter(bot, chat_id, asyncio.get_running_loop(), bot_data.setdefault("approvals", {}),
                                cfg["detail"], cfg["approval"],
                                {"domain": DOMAIN_LABELS.get(domain) or CODE_DOMAIN_LABELS.get(domain, domain),
                                 "event": selection_label(event)},
                                saves=bot_data.setdefault("saves", {}))
    kwargs = {"domain": domain, "event": event, "trigger": "manual", "mode": cfg["mode"],
              "skip_upload": cfg["mode"] == MODE_TEST, "reporter": reporter, "view": view}
    if hit_env:   # 12 Kas: ⭐ Hit kalıbı (Telegram'da seçilen ortam)
        kwargs["hit_env"] = hit_env
    if approach_env:   # 12 Kas (3): ⭐ Hit kalıbı · Yaklaşma
        kwargs["approach_env"] = approach_env
    if dalga24:   # 12 Kas (5): ⭐ Hit kalıbı · 24 Eylül
        kwargs["dalga24"] = True
        if dalga24_geo:   # 1 Oca 2027: coğrafya menüsü (None = 🎲)
            kwargs["dalga24_geo"] = dalga24_geo
    if kul_yaklasma:   # 12 Kas (6): ⭐ Hit kalıbı · Yaklaşma (kül bulutu)
        kwargs["kul_yaklasma"] = True
    if orman_yaklasma:   # 13 Kas: ⭐ Hit kalıbı · Yaklaşma (orman yangını)
        kwargs["orman_yaklasma"] = True
    if heli_yaklasma:   # 13 Kas: ⭐ Hit kalıbı · Yaklaşma (helikopter)
        kwargs["heli_yaklasma"] = True
    if hortum_yaklasma:   # 14 Kas: ⭐ Hit kalıbı · Yaklaşma (hortum)
        kwargs["hortum_yaklasma"] = True
    if cadde_yaklasma:   # 15 Kas: ⭐ Hit kalıbı · Yaklaşma (cadde)
        kwargs["cadde_yaklasma"] = True
    if donma_firtina:   # 15 Kas: ❄️ Donduran fırtına
        kwargs["donma_firtina"] = True
    if kasirga:   # 15 Kas (4): 🌀 Kasırga
        kwargs["kasirga"] = True
        if kasirga_geo:   # 21 Kas: coğrafya menüsü (None = Rastgele)
            kwargs["kasirga_geo"] = kasirga_geo
    if hit_kopya_ates:   # 16 Kas: ⭐ Hit kopyası (ateş hortumu)
        kwargs["hit_kopya_ates"] = True
        if hit_kopya_ates_geo:   # 26 Kas v3: coğrafya menüsü (None = Rastgele)
            kwargs["hit_kopya_ates_geo"] = hit_kopya_ates_geo
    if yer_yarilmasi:   # 17 Kas: 🌍 Yer yarılması
        kwargs["yer_yarilmasi"] = True
        if yer_yarilmasi_geo:   # 25 Kas: coğrafya menüsü (None = Rastgele)
            kwargs["yer_yarilmasi_geo"] = yer_yarilmasi_geo
    if hit_kopya_orman:   # 20 Kas: ⭐ Hit kopyası (orman yangını)
        kwargs["hit_kopya_orman"] = True
    if hit_kopya_sel:   # 21 Kas: ⭐ Hit kopyası (ani sel)
        kwargs["hit_kopya_sel"] = True
    if hit_kopya_kul:   # 24 Kas: ⭐ Hit kopyası (kül bulutu)
        kwargs["hit_kopya_kul"] = True
        if hit_kopya_kul_geo:   # coğrafya menüsü (None = Rastgele)
            kwargs["hit_kopya_kul_geo"] = hit_kopya_kul_geo
    if hit_kopya_hortum:   # 1 Ara: ⭐ Hit kopyası (hortum)
        kwargs["hit_kopya_hortum"] = True
        if hit_kopya_hortum_geo:   # coğrafya menüsü (None = Rastgele)
            kwargs["hit_kopya_hortum_geo"] = hit_kopya_hortum_geo
    if kovalamaca:   # 1 Ara (3): 🚓 Kovalamaca + Hortum (deneme)
        kwargs["kovalamaca"] = True
        if kovalamaca_geo:   # coğrafya menüsü (None = Rastgele)
            kwargs["kovalamaca_geo"] = kovalamaca_geo
    if ates_tahliye:   # 2 Ara (7): 🔥 Mahalle / 🚁 Helikopter tahliyesi ("mahalle" / "heli")
        kwargs["ates_tahliye"] = ates_tahliye
        if ates_tahliye_geo:   # 2 Oca 2027: mahalle coğrafya menüsü (None = 🎲)
            kwargs["ates_tahliye_geo"] = ates_tahliye_geo
    if yeni_kategori:   # 8 Ara: 🆕 Yeni menüsü (core.yeni_kategoriler.MODES anahtarı)
        kwargs["yeni_kategori"] = yeni_kategori
        if yeni_kategori_geo:   # coğrafya menüsü (None = Rastgele)
            kwargs["yeni_kategori_geo"] = yeni_kategori_geo
    if hat1:   # 9 Ara: HAT 1 (core.hat1.MODES anahtarı)
        kwargs["hat1"] = hat1
        if hat1_geo:   # coğrafya menüsü (None = Rastgele)
            kwargs["hat1_geo"] = hat1_geo
        if hat1_cam:   # 16 Ara: kamera menüsü (None = Rastgele)
            kwargs["hat1_cam"] = hat1_cam
    if hat2:   # 16 Ara: HAT 2 test modu (core.hat2.MODES anahtarı)
        kwargs["hat2"] = hat2
        if hat2_geo:   # 16 Ara (5): coğrafya menüsü (None = 🎲)
            kwargs["hat2_geo"] = hat2_geo
    if kayitli:   # 16 Ara: /kayitli kaydı (prompt aynen, Onay zorunlu)
        kwargs["kayitli"] = kayitli
    if marina_geo:   # 2 Oca 2027: 🌪️ marina coğrafya menüsü (None = 🎲)
        kwargs["marina_geo"] = marina_geo
    if mod_cam and (yeni_kategori or kasirga or yer_yarilmasi or hat2 or dalga24 or ates_tahliye or baraj
                    or _mv().active(event)):   # 16 Ara (2): kamera menüsü (None = 🎲)
        kwargs["mod_cam"] = mod_cam
    if baraj:   # 27 Kas: 💧 Baraj
        kwargs["baraj"] = True
        if baraj_geo:   # coğrafya menüsü (None = Rastgele)
            kwargs["baraj_geo"] = baraj_geo
    try:
        result = await asyncio.to_thread(_run_pipeline_blocking, kwargs)
    except Exception as e:
        log.error(f"❌ Telegram üretimi çöktü: {e}", exc_info=True)
        status.fail(f"Telegram üretimi çöktü: {e}")
        await safe_send(bot, chat_id, stop_text(getattr(e, "stage", "") or "senaryo", f"{type(e).__name__}: {e}",
                                                bool(getattr(e, "credit_spent", False))))
        return

    if not result or not result.get("success"):
        result = result or {}
        reason = result.get("reason")
        error = result.get("error") or reason or "Bilinmeyen hata"
        if status.data.get("state") == "running":
            status.fail(error)
        if reason == "cancelled":
            await safe_send(bot, chat_id, "❌ İptal edildi. Kie'ye gönderilmedi, kredi harcanmadı.")
            return
        if reason == "kie_timeout":
            await safe_send(bot, chat_id, f"⏳ Kie zaman aşımı. Task {result.get('task_id')} Kie'de sürüyor olabilir; "
                                          "takip ediliyor, bitince video gelir.")
            asyncio.get_running_loop().create_task(follow_task(bot, chat_id, result.get("notion_page_id", ""), bot_data))
            return
        # Kalite kapısı retlerinde deneme başına tek satır özet (TUR 25): ham JSON 500 karakterde kesiliyordu
        # 16 Ara (4): "❌ Üretim durdu: <aşama> — <kısa hata>" (+ kredi harcanmadıysa not)
        stage = result.get("stage") or _REASON_STAGES.get(reason or "") or "bilinmeyen aşama"
        summary = result.get("error_summary")
        text = stop_text(stage, summary or error, bool(result.get("credit_spent")), keep_lines=bool(summary))
        for part in split_message(text):
            await safe_send(bot, chat_id, part)
        return

    title = result.get("title", "")
    youtube_url = result.get("youtube_url", "")
    is_test = result.get("mode") == MODE_TEST
    # 10 Eki, Bahadır: yapılandırılmış hatta danışman preflight riskli dediyse sonuç mesajında da (YAYIN dahil)
    warning = f"\n{result['preflight_warning']}" if result.get("preflight_warning") else ""
    if youtube_url:
        text = f"✅ Yüklendi: {title}\n{youtube_url}{warning}"
    elif is_test:
        text = f"🧪 TEST üretimi tamamlandı (YouTube'a yüklenmedi): {title}{warning}"
    else:
        text = f"⚠️ Video üretildi ama YouTube'a yüklenmedi: {title}{warning}"
    await safe_send(bot, chat_id, text)   # 14 Eki: düşse bile video aşağıda ayrıca gönderilir
    await deliver_video(bot, chat_id, result.get("video_path", ""), title, result.get("mode", ""),
                        result.get("notion_page_id", ""), result.get("archive_dir", ""), bot_data,
                        video_url=result.get("video_cdn_url", ""))   # 14 Eki: dosya yoksa Kie linki
    await send_caption(bot, chat_id, result.get("notion_page_id", ""), result.get("caption"),
                       result.get("caption_state"), bot_data)   # 21 Eki (Aşama 7)


def _is_network_error(e: Exception) -> bool:
    """Yeniden denenecek hata: ağ/zaman aşımı (TimedOut NetworkError'ın alt sınıfı). BadRequest de NetworkError'dan
    türer ama geçersiz istektir, yeniden denenmez."""
    return (isinstance(e, NetworkError) and not isinstance(e, BadRequest)) or isinstance(e, httpx.TransportError)


async def tg_retry(make_call, delays=None):
    """Telegram çağrısı; ağ hatasında SEND_RETRY_DELAYS aralıklarıyla yeniden (ilk deneme + her aralık için bir
    deneme). make_call her denemede yeni coroutine üretir. Son hata yükselir."""
    delays = SEND_RETRY_DELAYS if delays is None else delays
    for attempt, delay in enumerate((0, *delays)):
        if delay:
            await asyncio.sleep(delay)
        try:
            return await make_call()
        except Exception as e:
            if not _is_network_error(e) or attempt == len(delays):
                raise
            log.warning(f"⚠️ Telegram ağ hatası (deneme {attempt + 1}/{len(delays) + 1}): {e}; {delays[attempt]} sn "
                        f"sonra tekrar")


async def safe_send(bot, chat_id: int, text: str, **kwargs):
    """send_message, ağ hatasında yeniden denenir; tüm denemeler düşerse None (hata dışarı sızmaz)."""
    try:
        return await tg_retry(lambda: bot.send_message(chat_id, text, **kwargs))
    except Exception as e:
        log.error(f"❌ Telegram mesajı gönderilemedi: {type(e).__name__}: {e} | {text[:80]}")
        return None


def done_status(rec: dict) -> str:
    """Teslim sonradan olursa dönülecek tamamlandı durumu (mod ve YouTube'a göre)."""
    if rec.get("mode") == MODE_TEST:
        return STATUS_TEST_DONE
    return STATUS_COMPLETED if rec.get("youtube_url") else STATUS_UPLOAD_FAILED


async def deliver_video(bot, chat_id: int, path: str, title: str, mode: str, page_id: str, archive_dir: str,
                        bot_data: dict, prefix: str = "", video_url: str = "", restore_status: str = "") -> bool:
    """Videoyu 👍/👎 ile gönderir; Telegram file_id'yi Notion'a ve meta.json'a yazar (kalıcı kopya). True = teslim.
    14 Eki: teslim edilemezse Notion "⚠️ Teslim edilemedi" ve "🔁 Yeniden gönder" düğmeli bildirim; restore_status
    verilirse (sonradan teslim) Notion durumu ona döner."""
    caption = ("🧪 TEST | " if mode == MODE_TEST else "") + prefix + title
    msg = await send_video_file(bot, chat_id, path, caption, reply_markup=rating_keyboard(page_id) if page_id else None,
                                video_url=video_url)
    if page_id and archive_dir:
        bot_data.setdefault("archives", {})[page_id.replace("-", "")] = archive_dir
    file_id = getattr(getattr(msg, "video", None), "file_id", None) if msg else None
    if not isinstance(file_id, str):
        await _mark_undelivered(bot, chat_id, bot_data, page_id, title)
        return False
    if page_id:
        key = page_id.replace("-", "")
        bot_data.setdefault("delivered", set()).add(key)
        bot_data.setdefault("undelivered", {}).pop(key, None)
        await asyncio.to_thread(NotionTracker(page_id=page_id).set_telegram_file_id, file_id)
        if restore_status:
            await asyncio.to_thread(NotionTracker(page_id=page_id).update_status, restore_status)
    if archive_dir:
        try:
            update_meta(archive_dir, telegram_file_id=file_id)
        except OSError as e:
            log.warning(f"⚠️ file_id meta.json'a yazılamadı: {e}")
    return True


async def _mark_undelivered(bot, chat_id: int, bot_data: dict, page_id: str, title: str) -> None:
    if not page_id:
        return
    key = page_id.replace("-", "")
    bot_data.setdefault("undelivered", {})[key] = title
    try:
        await asyncio.to_thread(NotionTracker(page_id=page_id).update_status, STATUS_UNDELIVERED,
                                {"Hata": _rt("Video üretildi ama Telegram'a gönderilemedi (ağ hatası). /teslim ya da "
                                             "🔁 Yeniden gönder ile Kie'ye çağrı yapmadan yeniden gönderilir.")})
    except Exception as e:
        log.warning(f"⚠️ Teslim edilemedi durumu Notion'a yazılamadı: {e}")
    await safe_send(bot, chat_id, f"⚠️ Video teslim edilemedi: {title[:80]}\nKie'ye yeni çağrı yapmadan yeniden "
                                  "göndermek için düğmeye bas ya da /teslim yaz.", reply_markup=resend_keyboard(page_id))


async def send_video_file(bot, chat_id: int, path: str, caption: str, reply_markup=None, video_url: str = ""):
    """Kaynak: yerel/arşiv dosyası, yoksa Kie linki (indirilir; Kie API çağrısı değil, ücretsiz). 14 Eki: gönderim ağ
    hatasında yeniden denenir. None = gönderilemedi (sebep sohbete yazılır)."""
    tmp = ""
    if (not path or not os.path.exists(path)) and video_url:
        try:
            tmp = path = await asyncio.to_thread(download_video, video_url)
        except Exception as e:
            log.warning(f"⚠️ Kie linkinden indirilemedi: {e}")
            path = ""
    try:
        if not path or not os.path.exists(path):
            await safe_send(bot, chat_id, "⚠️ Video dosyası bulunamadı, Telegram'a gönderilemedi.")
            return None
        if os.path.getsize(path) > TELEGRAM_VIDEO_LIMIT:
            await safe_send(bot, chat_id, "⚠️ Video 50 MB'tan büyük, Telegram'a gönderilemedi.")
            return None

        async def send():
            with open(path, "rb") as f:
                return await bot.send_video(chat_id, video=f, caption=caption[:1024], supports_streaming=True,
                                            read_timeout=180, write_timeout=180, reply_markup=reply_markup)
        try:
            return await tg_retry(send)
        except Exception as e:
            log.error(f"❌ Video Telegram'a gönderilemedi: {e}", exc_info=True)
            await safe_send(bot, chat_id, f"⚠️ Video Telegram'a gönderilemedi: {str(e)[:300]}")
            return None
    finally:
        if tmp:
            cleanup_video(tmp)


def _archive_for(page_id: str, bot_data: dict) -> str:
    """Kaydın bu konteynerdeki arşiv klasörü (bot_data ya da meta.json'daki notion_page_id), yoksa ''."""
    key = page_id.replace("-", "")
    if bot_data.get("archives", {}).get(key):
        return bot_data["archives"][key]
    root = settings.ARCHIVE_DIR
    try:
        names = sorted(os.listdir(root), reverse=True)
    except OSError:
        return ""
    for name in names:
        try:
            with open(os.path.join(root, name, "meta.json"), encoding="utf-8") as f:
                if str(json.load(f).get("notion_page_id", "")).replace("-", "") == key:
                    return os.path.join(root, name)
        except (OSError, ValueError):
            continue
    return ""


async def redeliver(bot, chat_id: int, bot_data: dict, rec: dict) -> bool:
    """Teslim edilmemiş kaydı Kie'ye çağrı yapmadan gönderir (arşiv, yoksa Kie linki). Aynı kayıt iki kez gitmez:
    teslim edilenler bot_data["delivered"] ve Notion Telegram File ID ile, sürmekte olanlar "redelivering" ile."""
    key = rec["page_id"].replace("-", "")
    busy = bot_data.setdefault("redelivering", set())
    if key in busy or key in bot_data.setdefault("delivered", set()) or rec.get("telegram_file_id"):
        return False
    busy.add(key)
    try:
        archive_dir = _archive_for(rec["page_id"], bot_data)
        path = os.path.join(archive_dir, "video.mp4") if archive_dir else ""
        return await deliver_video(bot, chat_id, path, rec.get("title", ""), rec.get("mode", ""), rec["page_id"],
                                   archive_dir, bot_data, prefix="♻️ Kurtarıldı: ", video_url=rec.get("video_url", ""),
                                   restore_status=done_status(rec))
    finally:
        busy.discard(key)


async def redeliver_missing(bot, chat_id: int, bot_data: dict, started_at: datetime) -> list[str]:
    """Açılış kurtarması (14 Eki): bot açılmadan önceki 24 saatte videosu olup Telegram File ID'si boş kalan
    kayıtlar. Açılıştan sonra başlayan üretimler alınmaz (kendi teslimleriyle çakışmasın). Teslim edilenlerin id'si."""
    since = (started_at - RECOVERY_WINDOW).isoformat()
    try:
        records = await asyncio.to_thread(NotionTracker.find_undelivered, since)
    except Exception as e:
        log.warning(f"⚠️ Teslim kurtarması: Notion sorgusu başarısız: {e}")
        return []
    done = []
    for rec in records:
        if rec["date"] and rec["date"] >= started_at.isoformat():
            continue
        if await redeliver(bot, chat_id, bot_data, rec):
            done.append(rec["page_id"])
    return done


async def _recovered_video(bot, chat_id: int, bot_data: dict, item: dict) -> None:
    await deliver_video(bot, chat_id, item["video_path"], item.get("title", ""), item.get("mode", ""),
                        item.get("page_id", ""), item.get("archive_dir", ""), bot_data, prefix="♻️ Kurtarıldı: ",
                        video_url=item.get("video_url", ""))


async def follow_task(bot, chat_id: int, page_id: str, bot_data: dict) -> None:
    """Zaman aşımına düşen task'ı arka planda bekler (yeni ücretli çağrı yok)."""
    if not page_id:
        return
    results = await pipeline.recover_pending_tasks(
        on_video=lambda item: _recovered_video(bot, chat_id, bot_data, item), only_page_id=page_id)
    if any(r["action"] == "still_running" for r in results):
        await safe_send(bot, chat_id, "⏳ Task hâlâ bitmedi; bir sonraki bot açılışında tekrar denenecek.")
    for r in results:
        if r["action"] == "failed":
            await safe_send(bot, chat_id, f"❌ Kie task başarısız: {r.get('error', '')[:300]}")


async def post_init(app: Application) -> None:
    """Açılış: BotFather komut listesi, Notion şeması, restart'tan kalan üretimlerin kurtarılması."""
    try:
        await app.bot.set_my_commands(BOT_COMMANDS)
    except Exception as e:
        log.warning(f"⚠️ Bot komut listesi ayarlanamadı: {e}")
    await asyncio.to_thread(NotionTracker.ensure_schema)
    chat_id = app.bot_data["allowed_chat_id"]
    try:   # 16 Ara ek talimat: yerel yedekte kalmış kayıtlı prompt'lar Notion "Kayıtlı Promptlar"a taşınır
        import core.kayitli as kayit
        await asyncio.to_thread(kayit.migrate_local)
    except Exception as e:   # noqa: BLE001
        log.warning(f"⚠️ Kayıtlı prompt taşıması yapılamadı: {e}")

    started_at = datetime.now(timezone.utc)

    async def recover() -> None:
        results = await pipeline.recover_pending_tasks(
            on_video=lambda item: _recovered_video(app.bot, chat_id, app.bot_data, item))
        log.info(f"♻️ Açılış kurtarması: {[(r['action'], r['page_id'][:8]) for r in results]}")
        # 14 Eki: son 24 saatte üretilip Telegram'a teslim edilmemiş videolar (Kie'ye yeni çağrı yok)
        sent = await redeliver_missing(app.bot, chat_id, app.bot_data, started_at)
        log.info(f"♻️ Teslim kurtarması: {[p[:8] for p in sent]}")

    app.create_task(recover())


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.error(f"Telegram handler hatası: {context.error}", exc_info=context.error)


def build_application(token: str, allowed_chat_id: int) -> Application:
    # concurrent_updates: üretim sürerken yeni /uret, onay ve puan butonları cevap alabilsin
    # 14 Eki: bağlantı bekleme 5 sn -> 20 sn (gönderimler ve long polling)
    app = (Application.builder().token(token).concurrent_updates(True).post_init(post_init)
           .connect_timeout(CONNECT_TIMEOUT).read_timeout(READ_TIMEOUT).write_timeout(WRITE_TIMEOUT)
           .pool_timeout(POOL_TIMEOUT).get_updates_connect_timeout(CONNECT_TIMEOUT).build())
    app.bot_data["allowed_chat_id"] = allowed_chat_id
    app.bot_data["cfg"] = default_cfg(MODE_TEST)   # her açılışta TEST (yayın modu hafızada tutulmaz)
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("uret", cmd_uret))
    app.add_handler(CommandHandler("test", cmd_test))
    app.add_handler(CommandHandler("yayin", cmd_yayin))
    app.add_handler(CommandHandler("teslim", cmd_teslim))
    app.add_handler(CommandHandler("kayitli", cmd_kayitli))   # 16 Ara (Aşama 6d)
    app.add_handler(CallbackQueryHandler(on_callback, pattern=f"^{CALLBACK_PREFIX}"))
    app.add_error_handler(on_error)
    return app


def run() -> None:
    token, chat_id = load_telegram_config()
    status.enable(os.environ.get("STATUS_FILE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "status.json"))
    log.info(f"🤖 DeepMyster Telegram botu başlıyor (izinli sohbet: {chat_id}, mod: TEST)")
    build_application(token, chat_id).run_polling(
        allowed_updates=[Update.MESSAGE, Update.CALLBACK_QUERY],
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    run()
