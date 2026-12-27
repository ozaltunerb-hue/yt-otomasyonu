from __future__ import annotations

"""
Notion Logger V2 — Her video üretimini Notion veritabanına kaydeder.
Adım adım durum güncellemesi, model/maliyet/süre takibi.
Inline database property'leriyle uyumlu.

NOT: Notion DB erişimi hazır olmadığında sessizce log'a yazar, pipeline'ı durdurmaz.
"""
import re
import json
import os
import time
import logging
import requests
from datetime import datetime, timezone
from config import settings
from core.creative_engine import is_current_universe_combo

log = logging.getLogger("NotionLogger")

NOTION_API_URL = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"

# Durum değerleri (Notion Select)
STATUS_STARTED = "Başlatıldı"
STATUS_PROMPT_DONE = "Prompt Hazır"
STATUS_VIDEO_GENERATING = "Video Üretiliyor"
STATUS_VIDEO_READY = "Video Hazır"
STATUS_MERGING = "Birleştiriliyor"
STATUS_UPLOADING = "Yükleniyor"
STATUS_COMPLETED = "✅ Tamamlandı"
STATUS_ERROR = "❌ Hata"
# TUR 29
STATUS_AWAITING_APPROVAL = "✋ Onay Bekliyor"      # Kie çağrısı yok; restart'ta sessizce İptal'e çekilir
STATUS_CANCELLED = "❌ İptal"                       # Kullanıcı iptali / onay süresi; kredi harcanmadı
STATUS_RECOVERED = "✅ Tamamlandı (Kurtarıldı)"     # Restart/zaman aşımı sonrası task ID ile tamamlandı
STATUS_TEST_DONE = "✅ Tamamlandı (Test Modu / YouTube Atlandı)"
# 14 Eki (Bahadır): video üretildi ama Telegram'a gönderilemedi (ağ hatası). Teslim sonradan olursa durum mod'a göre
# tamamlandıya döner ve Telegram File ID yazılır (bot.redeliver).
STATUS_UNDELIVERED = "⚠️ Teslim edilemedi"
STATUS_UPLOAD_FAILED = "✅ Tamamlandı (Upload Başarısız)"
# Teslim adayı: videosu olan bitmiş kayıtlar (Telegram File ID boşsa teslim edilmemiş sayılır)
DELIVERABLE_STATUSES = [STATUS_COMPLETED, STATUS_UPLOAD_FAILED, STATUS_TEST_DONE, STATUS_RECOVERED, STATUS_UNDELIVERED]

STORY_SOURCE_PROPERTY = "Hikâye kaynağı"
AXES_PROPERTY = "Eksenler"   # 21 Eki: core.axes_history.AXES_PROPERTY ile aynı
CAPTION_PROPERTY = "Caption"   # 21 Eki (Aşama 7)
# 18 Eki (3), Bahadır: bombalar ve kül bulutunda ortam (select). Seçenekler core.skeleton_pipeline.VOLC_ENVS etiketleri
ENV_PROPERTY = "Ortam"
ENV_OPTIONS = {"pastel kasaba caddesi": "pink", "Akdeniz tepe kasabası": "orange", "banliyö mahallesi": "green",
               "dağ eteği köyü": "brown"}
# TUR 29'da eklenen alanlar. ensure_schema() eksik olanları veritabanına ekler (idempotent).
EXTRA_PROPERTIES = {
    "Mod": {"select": {}},                 # TEST / YAYIN
    "Puan": {"select": {}},                # iyi / kötü (Telegram 👍/👎)
    "Kie Task ID": {"rich_text": {}},
    "Kamera": {"rich_text": {}},
    "Olay": {"rich_text": {}},
    "Commit": {"rich_text": {}},
    "Telegram File ID": {"rich_text": {}},
    # 17 Eki (Bahadır): yapılandırılmış hatta hikâyenin kaynağı ("GPT (deneme N)" / "kod yedeği (neden: ...)").
    # Ayrı istekle yazılır (record_story_source): alan yoksa ya da Notion reddederse diğer alanlar etkilenmez.
    STORY_SOURCE_PROPERTY: {"rich_text": {}},
    # 18 Eki (3): ayrı istekle yazılır (record_env_option); alan yoksa seçenekleriyle eklenir
    ENV_PROPERTY: {"select": {"options": [{"name": n, "color": c} for n, c in ENV_OPTIONS.items()]}},
    # 21 Eki (Gece 1 / Aşama 3): seçim anında tüm eksenler, tek satır JSON (core/axes_history.py). Ayrı istekle yazılır
    AXES_PROPERTY: {"rich_text": {}},
    # 21 Eki (Aşama 7): seçilen caption (kopyalanmaya hazır blok); Yeni caption'da güncellenir
    CAPTION_PROPERTY: {"rich_text": {}},
}
# Paylaşımlar veritabanı ("DeepMyster Youtube Otomasyonu" sayfasının altında). Eski API sürümünde (2022-06-28) veritabanı
# kimliğiyle erişilir; data source kimliği a41b9858-9e06-4d7c-a8e0-cbdb9e2b20b0. NOTION_DB_PAYLASIMLAR ile değişir.
SHARES_DB_ID = os.environ.get("NOTION_DB_PAYLASIMLAR", "effeab88-08cc-48c3-baaf-8013bd836154")
SHARE_NOTE = "sistem üretimi"
CAPTION_HISTORY_LIMIT = 20
# Eksen geçmişi sorgusu: kategorinin son kayıtları, durum filtresi YOK (iptal, hata, test dahil: seçilen her şey sayılır)
AXES_QUERY_PAGE_SIZE = 100

# 14 Eki (Bahadır, acil): "Durum" select'inde olması gereken seçenekler (ad -> renk). Yeni bir durum eklendiğinde
# BURAYA da eklenmeli: Notion'da hiç olmayan seçenekle filtre kuran sorgu 400 validation_error verir. 83b0d71'de
# "⚠️ Teslim edilemedi" sadece koda eklenmişti, get_used_combos 400 verdi ve hiçbir üretim başlamadı.
# ensure_schema eksik olanı ekler; mevcut seçenekleri silmez ve değiştirmez.
REQUIRED_STATUS_OPTIONS = {STATUS_UNDELIVERED: "red"}
_MISSING_OPTION_RE = re.compile(r'select option "(.+?)" not found')

_TEXT_LIMIT = 2000   # Notion rich_text içerik sınırı; gövde blokları bu boyda parçalanır

# Tarihçe sorguları (2026-09-24). used_combos = "elde video var" sayımı (olay/gemi/görünüm LRU'su);
# recent_history = "yazıldı" sayımı, sadece hata kayıtları hariç.
# 1 Eki (Bahadır): TEST modunda biten kayıtlar da sayılır. Sebep: 15:34 ve 15:45 kıyı dalga üretimleri aynı
# görünümü aldı, ilk üretim TEST modunda bittiği için geçmişe girmemişti.
# 14 Eki: "⚠️ Teslim edilemedi" kayıtlarında da video var (LRU'da sayılır)
USED_COMBO_STATUSES = [STATUS_COMPLETED, STATUS_UPLOAD_FAILED, STATUS_TEST_DONE, STATUS_UNDELIVERED]
RECENT_HISTORY_EXCLUDE_STATUSES = [STATUS_ERROR]


_BODY_CHUNK = 1900   # 2 Ara (6): gövde paragrafı parçası, Notion'un saydığı UTF-16 birimiyle (emoji = 2)


def _utf16_len(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def _body_chunks(text: str, limit: int = _BODY_CHUNK) -> list[str]:
    """2 Ara (6): gövde metnini Notion sınırının (2000) altında parçalara böler. Notion uzunluğu UTF-16 birimiyle
    sayar; Python karakteriyle 2000'lik bölmede emoji/özel karakterli paragraf 2006 olup reddedilmişti. Parçalar
    birleşince metin aynen geri gelir."""
    text = text or ""
    if not text:
        return [""]
    out, cur, n = [], [], 0
    for ch in text:
        w = 2 if ord(ch) > 0xFFFF else 1
        if n + w > limit:
            out.append("".join(cur))
            cur, n = [], 0
        cur.append(ch)
        n += w
    out.append("".join(cur))
    return out


def _rt(text: str) -> dict:
    return {"rich_text": [{"text": {"content": (text or "")[:_TEXT_LIMIT]}}]}


def story_source_value(label: str) -> str:
    """Onay satırından ("Hikâye: GPT (deneme 2)") Notion değeri ("GPT (deneme 2)" / "kod yedeği (neden: ...)")."""
    label = (label or "").strip()
    return label.split(":", 1)[1].strip() if label.startswith("Hikâye:") else label


class NotionTracker:
    """Bir video üretim pipeline'ı boyunca Notion entry'sini yönetir."""

    # Veritabanındaki alan adları (ensure_schema doldurur). None = bilinmiyor, filtre uygulanmaz.
    _schema: set[str] | None = None

    def __init__(self, page_id: str | None = None):
        self.page_id = page_id
        self.enabled = settings.NOTION_ENABLED
        self._start_time = time.time()

    @classmethod
    def ensure_schema(cls) -> set[str] | None:
        """EXTRA_PROPERTIES'te olup veritabanında olmayan alanları ekler. Bot açılışında bir kez çağrılır.
        Başarısızsa None kalır; yeni alanlar yazılmaya çalışılır, Notion reddederse uyarı loglanır."""
        if not settings.NOTION_ENABLED or settings.IS_DRY_RUN:
            return None
        try:
            db = _notion_request("GET", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}")
            have = set(db.get("properties", {}))
        except Exception as e:
            log.warning(f"⚠️ Notion şema kontrolü başarısız (yeni alanlar yazılamayabilir): {e}")
            return None
        missing = {k: v for k, v in EXTRA_PROPERTIES.items() if k not in have}
        if missing:
            # 17 Eki: ekleme başarısızsa şema yine bilinir (mevcut alanlar); eksik alan yazılmaz, filtre/sorgu kırılmaz
            try:
                _notion_request("PATCH", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}",
                                json={"properties": missing})
                log.info(f"📋 Notion şemasına eklendi: {sorted(missing)}")
                have |= set(missing)
            except Exception as e:
                log.warning(f"⚠️ Notion alanları eklenemedi ({sorted(missing)}), yazılmayacak: {e}")
        cls._schema = have
        cls.ensure_status_options(db)
        if ENV_PROPERTY in have and ENV_PROPERTY not in missing:   # 18 Eki (3): alan önceden varsa eksik seçenekler
            cls.ensure_select_options(ENV_PROPERTY, ENV_OPTIONS, db)
        return have

    @staticmethod
    def ensure_status_options(db: dict | None = None) -> list[str]:
        """14 Eki: REQUIRED_STATUS_OPTIONS'ta olup "Durum" select'inde olmayan seçenekleri ekler (eklenenlerin adı).
        Mevcut seçenekler id/ad/renkleriyle aynen gönderilir (Notion listede olmayanı siler), sadece yenisi eklenir."""
        if not settings.NOTION_ENABLED or settings.IS_DRY_RUN:
            return []
        try:
            db = db or _notion_request("GET", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}")
            options = db.get("properties", {}).get("Durum", {}).get("select", {}).get("options", [])
            names = {o.get("name") for o in options}
            new = [{"name": n, "color": c} for n, c in REQUIRED_STATUS_OPTIONS.items() if n not in names]
            if not new:
                return []
            keep = [{k: o[k] for k in ("id", "name", "color") if k in o} for o in options]
            _notion_request("PATCH", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}",
                            json={"properties": {"Durum": {"select": {"options": keep + new}}}})
            added = [o["name"] for o in new]
            log.info(f"📋 Notion Durum seçeneği eklendi: {added}")
            return added
        except Exception as e:
            log.warning(f"⚠️ Notion Durum seçenekleri eklenemedi: {e}")
            return []

    @staticmethod
    def ensure_select_options(prop: str, required: dict[str, str], db: dict | None = None) -> list[str]:
        """18 Eki (3): select alanında olmayan seçenekleri ekler (ensure_status_options ile aynı yol: mevcutlar
        id/ad/renkleriyle aynen gönderilir, sadece yenisi eklenir). Eklenenlerin adı."""
        if not settings.NOTION_ENABLED or settings.IS_DRY_RUN:
            return []
        try:
            db = db or _notion_request("GET", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}")
            options = db.get("properties", {}).get(prop, {}).get("select", {}).get("options", [])
            names = {o.get("name") for o in options}
            new = [{"name": n, "color": c} for n, c in required.items() if n not in names]
            if not new:
                return []
            keep = [{k: o[k] for k in ("id", "name", "color") if k in o} for o in options]
            _notion_request("PATCH", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}",
                            json={"properties": {prop: {"select": {"options": keep + new}}}})
            added = [o["name"] for o in new]
            log.info(f"📋 Notion {prop} seçeneği eklendi: {added}")
            return added
        except Exception as e:
            log.warning(f"⚠️ Notion {prop} seçenekleri eklenemedi: {e}")
            return []

    def _filter(self, properties: dict) -> dict:
        """Şema biliniyorsa veritabanında olmayan alanları atar (Notion tüm isteği reddetmesin)."""
        if self._schema is None:
            return properties
        dropped = [k for k in properties if k not in self._schema]
        if dropped:
            log.warning(f"⚠️ Notion şemasında olmayan alanlar yazılmadı: {dropped}")
        return {k: v for k, v in properties.items() if k in self._schema}

    def _patch(self, properties: dict) -> None:
        if not self.enabled or not self.page_id or settings.IS_DRY_RUN:
            log.info(f"📝 Notion alanları (yazılmadı): {sorted(properties)}")
            return
        properties = self._filter(properties)
        if not properties:
            return
        try:
            _notion_request("PATCH", f"{NOTION_API_URL}/pages/{self.page_id}", json={"properties": properties})
        except Exception as e:
            log.warning(f"⚠️ Notion alan güncelleme hatası: {e}")

    def append_body(self, sections: list[tuple[str, str]]) -> None:
        """Sayfa gövdesine başlık + paragraf blokları ekler (TUR 29). Uzun metin 2000 karakterlik
        paragraflara bölünür: 'Prompt' alanının 2000 karakter sınırı gövdede yok."""
        if not self.enabled or not self.page_id or settings.IS_DRY_RUN:
            log.info(f"📝 Notion gövdesi (yazılmadı): {[t for t, _ in sections]}")
            return
        blocks = []
        for title, text in sections:
            blocks.append({"object": "block", "type": "heading_3",
                           "heading_3": {"rich_text": [{"text": {"content": title[:200]}}]}})
            for part in _body_chunks(text):   # 2 Ara (6): her parça 2000'in altında (UTF-16)
                blocks.append({"object": "block", "type": "paragraph",
                               "paragraph": {"rich_text": [{"text": {"content": part}}]}})
        try:
            for i in range(0, len(blocks), 100):   # Notion istek başına en fazla 100 blok
                _notion_request("PATCH", f"{NOTION_API_URL}/blocks/{self.page_id}/children",
                                json={"children": blocks[i:i + 100]})
        except Exception as e:
            log.warning(f"⚠️ Notion gövde yazma hatası: {e}")

    def record_final_prompt(self, prompt: str, selection: dict, commit: str) -> None:
        """Kie'ye GİDEN son prompt (preflight sonrası) + kamera/olay/commit (TUR 29). 'Prompt' alanı eskiden
        preflight öncesi metni tutuyordu; rewrite olunca Kie'ye gidenle aynı değildi."""
        self._patch({"Prompt": _rt(prompt), "Kamera": _rt(selection.get("camera", "")),
                     "Olay": _rt(selection.get("notion_event") or selection.get("event", "")),   # 27 Kas: 💧 Baraj
                     "Commit": _rt(commit)})

    def record_story_source(self, label: str) -> None:
        """17 Eki: hikâye kaynağı ayrı istekle (Prompt/Kamera/Olay yazımından bağımsız). Şema biliniyorsa ve alan
        yoksa _filter atar; şema bilinmiyorsa Notion'un reddi sadece uyarı olur (_patch), üretim sürer."""
        self._patch({STORY_SOURCE_PROPERTY: _rt(story_source_value(label))})

    def record_axes(self, axes_json: str) -> None:
        """21 Eki: "Eksenler" alanı (seçilen tüm eksenler, JSON) ayrı istekle; alan yoksa _filter atar, hata üretimi
        durdurmaz (_patch uyarı loglar)."""
        if axes_json:
            self._patch({AXES_PROPERTY: _rt(axes_json)})

    def get_axes_records(self, domain: str) -> list[dict] | None:
        """21 Eki: kategorinin (Combo Key "domain|..." ile başlayan) son kayıtları, eskiden yeniye, durum filtresi
        yok (iptaller dahil). Ham sözlük: combo_key, eksenler, ortam, prompt, status, date. Notion kapalıysa / dry-run
        ise None (geçmiş bilinmiyor, uyarı yok). Ağ/API hatası yükselir: çağıran süreç hafızasına düşer."""
        if not self.enabled or settings.IS_DRY_RUN:
            return None
        payload = {"filter": {"property": "Combo Key", "rich_text": {"starts_with": f"{domain}|"}},
                   "sorts": [{"property": "Tarih", "direction": "descending"}], "page_size": AXES_QUERY_PAGE_SIZE}
        response = _notion_request("POST", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}/query", json=payload)
        records = [axes_record(page) for page in reversed(response.get("results", []))]
        try:   # 9 Ara (Aşama 4): paylaşılmış iskelet+coğrafya kalıcı elenir; okunamazsa mevcut davranış
            return mark_shared(records, domain)
        except Exception as e:   # noqa: BLE001 - paylaşım okuma hatası üretimi durdurmaz
            log.warning(f"⚠️ Paylaşımlar okunamadı, paylaşılan iskelet+coğrafya kalıcı elemesi bu üretimde yok: {e}")
            return records

    def record_env_option(self, label: str) -> None:
        """18 Eki (3): "Ortam" select alanı (bombalar / kül bulutu) ayrı istekle; alan yoksa _filter atar."""
        self._patch({ENV_PROPERTY: {"select": {"name": label}}})

    def record_task(self, task_id: str) -> None:
        """Task ID polling başlamadan yazılır; restart olursa kurtarma bu alandan devam eder."""
        self.update_status(STATUS_VIDEO_GENERATING, {"Kie Task ID": _rt(task_id)})

    def set_rating(self, value: str) -> None:
        self._patch({"Puan": {"select": {"name": value}}})

    def set_telegram_file_id(self, file_id: str) -> None:
        self._patch({"Telegram File ID": _rt(file_id)})

    # ── 21 Eki (Aşama 7): caption ──────────────────────────────────────────────────────────────────────────────
    def record_caption(self, text: str) -> None:
        """Seçilen caption bloğu üretim kaydının "Caption" alanına (ayrı istek; hata üretimi durdurmaz)."""
        if text:
            self._patch({CAPTION_PROPERTY: _rt(text)})

    def get_caption_context(self) -> dict | None:
        """Caption geçmişi: Paylaşımlar'daki tüm satırlar + üretim kayıtlarındaki son 20 caption (Eksenler JSON'undaki
        "caption" meta). Notion kapalıysa / dry-run ise None. Ağ hatası yükselir (çağıran boş geçmişle devam eder)."""
        if not self.enabled or settings.IS_DRY_RUN:
            return None
        posted = shared_rows()
        payload = {"filter": {"property": CAPTION_PROPERTY, "rich_text": {"is_not_empty": True}},
                   "sorts": [{"property": "Tarih", "direction": "descending"}], "page_size": CAPTION_HISTORY_LIMIT}
        generated = []
        try:
            res = _notion_request("POST", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}/query", json=payload)
        except RuntimeError as e:
            if "Could not find property" not in str(e) and "property" not in str(e).lower():
                raise
            res = {"results": []}   # alan henüz yoksa (ilk açılış) üretilmiş geçmiş boş
        for page in reversed(res.get("results", [])):
            rec = axes_record(page)
            try:
                meta = json.loads(rec.get("eksenler") or "{}").get("caption")
            except ValueError:
                meta = None
            if meta:
                generated.append({**meta, "date": rec.get("date")})
        return {"posted": posted, "generated": generated}

    @staticmethod
    def find_shared_post(page_id: str) -> str | None:
        """Bu üretim için Paylaşımlar'da açılmış satır (Not alanında üretim kaydının kimliği), yoksa None."""
        key = (page_id or "").replace("-", "")
        if not key:
            return None
        res = _notion_request("POST", f"{NOTION_API_URL}/databases/{SHARES_DB_ID}/query",
                              json={"filter": {"property": "Not", "rich_text": {"contains": key}}, "page_size": 1})
        hits = res.get("results", [])
        return hits[0].get("id") if hits else None

    @staticmethod
    def add_shared_post(caption: dict, event_label: str, page_id: str, date_iso: str) -> tuple[str, bool]:
        """📤 Paylaştım: Paylaşımlar'a tek satır. Aynı üretim için ikinci kez basılırsa yeni satır açmaz.
        Dönüş: (satır kimliği, yeni mi)."""
        existing = NotionTracker.find_shared_post(page_id)
        if existing:
            return existing, False
        from core.caption import CTA_TYPES
        link = f"https://www.notion.so/{(page_id or '').replace('-', '')}"
        props = {"Başlık": {"title": [{"text": {"content": caption["title"][:200]}}]},
                 "Açıklama": _rt(caption["description"]), "CTA": _rt(caption.get("cta") or ""),
                 "CTA Tipi": {"select": {"name": CTA_TYPES[caption["cta_type"]]}},
                 "Hashtagler": _rt(" ".join(caption["hashtags"])),
                 "Kategori": {"select": {"name": caption["category"]}}, "Olay": _rt(event_label or ""),
                 "Paylaşım Tarihi": {"date": {"start": date_iso}}, "Platform": {"multi_select": [{"name": "Instagram"}]},
                 "Deneme Reel": {"checkbox": True}, "Not": _rt(f"{SHARE_NOTE} · {link}")}
        res = _notion_request("POST", f"{NOTION_API_URL}/pages",
                              json={"parent": {"database_id": SHARES_DB_ID}, "properties": props})
        return res.get("id", ""), True

    @staticmethod
    def find_undelivered(since_iso: str) -> list[dict]:
        """14 Eki: since_iso'dan beri videosu (Video URL) olup Telegram File ID'si boş kalan bitmiş kayıtlar, eskiden
        yeniye. Durum başına ayrı sorgu (hiç kullanılmamış select seçeneği 400 verir, boş sayılır)."""
        if not settings.NOTION_ENABLED or settings.IS_DRY_RUN:
            return []
        pages = []
        for s in DELIVERABLE_STATUSES:
            payload = {"filter": {"and": [
                {"property": "Tarih", "date": {"on_or_after": since_iso}},
                {"property": "Durum", "select": {"equals": s}},
                {"property": "Telegram File ID", "rich_text": {"is_empty": True}},
                {"property": "Video URL", "url": {"is_not_empty": True}},
            ]}, "page_size": 100}
            try:
                response = _notion_request("POST", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}/query",
                                           json=payload)
            except RuntimeError as e:
                if "not found" in str(e):
                    continue
                raise
            pages += response.get("results", [])
        return sorted((_page_record(p) for p in pages), key=lambda r: r["date"])

    @staticmethod
    def get_record(page_id: str) -> dict | None:
        """14 Eki: tek kaydın teslim için gereken alanları (/teslim düğmesi). Notion kapalıysa None."""
        if not settings.NOTION_ENABLED or settings.IS_DRY_RUN or not page_id:
            return None
        return _page_record(_notion_request("GET", f"{NOTION_API_URL}/pages/{page_id}"))

    @staticmethod
    def find_by_status(statuses: list[str]) -> list[dict]:
        """Verilen durumlardaki kayıtlar: [{"page_id", "status", "task_id", "mode", "title", "combo_key"}]."""
        if not settings.NOTION_ENABLED or settings.IS_DRY_RUN:
            return []
        # Durum başına ayrı sorgu: veritabanında hiç kullanılmamış bir select seçeneğiyle filtre Notion'da
        # 400 validation_error verir ("select option ... not found", 29 Eyl ilk açılış). O durum boş sayılır.
        pages = []
        for s in statuses:
            payload = {"filter": {"property": "Durum", "select": {"equals": s}}, "page_size": 100}
            try:
                response = _notion_request("POST", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}/query",
                                           json=payload)
            except RuntimeError as e:
                if "not found" in str(e):
                    continue
                raise
            pages += response.get("results", [])
        out = []
        for page in pages:
            props = page.get("properties", {})

            def text(name, kind="rich_text"):
                return "".join(x.get("plain_text") or x.get("text", {}).get("content", "")
                               for x in props.get(name, {}).get(kind, []) or [])
            out.append({"page_id": page.get("id", ""), "status": (props.get("Durum", {}).get("select") or {}).get("name", ""),
                        "task_id": text("Kie Task ID").strip(), "mode": (props.get("Mod", {}).get("select") or {}).get("name", ""),
                        "title": text("Video Adı", "title"), "combo_key": text("Combo Key")})
        return out

    def create_entry(self, config: dict, trigger: str = "auto") -> str:
        """
        Yeni Notion entry oluşturur (pipeline başlangıcı).

        Args:
            config: Üretim config'i (topic, model, clip_count, vb.)
            trigger: "auto" (cron) veya "manual"
        """
        if not self.enabled:
            log.info("📝 Notion devre dışı — giriş oluşturulmadı")
            return ""

        if settings.IS_DRY_RUN:
            log.info(f"🧪 DRY-RUN: Notion entry — konu: {config.get('topic', 'N/A')}")
            self.page_id = "dry-run-page-id"
            return self.page_id

        model_name = config.get("model", settings.DEFAULT_MODEL)

        properties = {
            "Video Adı": {"title": [{"text": {"content": config.get("topic", "YouTube Video")[:100]}}]},
            "Durum": {"select": {"name": STATUS_STARTED}},
            "Model": {"select": {"name": model_name}},
            "Tetikleyici": {"select": {"name": trigger}},
            "Konu": {"rich_text": [{"text": {"content": config.get("topic", "")[:2000]}}]},
            "Klip Sayısı": {"number": config.get("clip_count", 1)},
            "Tarih": {"date": {"start": datetime.now(timezone.utc).isoformat()}},
        }

        # V3: Combo key — tekrar önleme sistemi
        combo_key = config.get("combo_key", "")
        if combo_key:
            properties["Combo Key"] = {"rich_text": [{"text": {"content": combo_key}}]}
        if config.get("mode"):   # TUR 29: TEST / YAYIN
            properties["Mod"] = {"select": {"name": config["mode"]}}

        payload = {
            "parent": {"database_id": settings.NOTION_DB_ID},
            "properties": self._filter(properties),
        }

        try:
            response = _notion_request("POST", f"{NOTION_API_URL}/pages", json=payload)
            self.page_id = response.get("id", "")
            log.info(f"📋 Notion entry oluşturuldu: {self.page_id}")
            return self.page_id
        except Exception as e:
            log.warning(f"⚠️ Notion entry oluşturulamadı: {e}")
            return ""

    def update_status(self, status: str, extra_props: dict = None):
        """Mevcut entry'nin durumunu günceller."""
        if not self.enabled or not self.page_id:
            log.info(f"📝 Durum: {status}")
            return

        if settings.IS_DRY_RUN:
            log.info(f"🧪 DRY-RUN Notion güncelleme: {status}")
            return

        properties = {"Durum": {"select": {"name": status}}}
        if extra_props:
            properties.update(extra_props)
        properties = self._filter(properties)

        try:
            _notion_request("PATCH", f"{NOTION_API_URL}/pages/{self.page_id}", json={"properties": properties})
            log.info(f"📋 Notion durum güncellendi: {status}")
        except Exception as e:
            log.warning(f"⚠️ Notion güncelleme hatası: {e}")

    def update_with_prompts(self, prompt_data: dict):
        """Prompt üretildikten sonra günceller."""
        extra = {}
        title = prompt_data.get("youtube_title", "")
        if title:
            extra["Video Adı"] = {"title": [{"text": {"content": title[:100]}}]}

        # İlk sahne promptunu kaydet
        scenes = prompt_data.get("scenes", [])
        if scenes:
            first_prompt = scenes[0].get("prompt", "")[:2000]
            extra["Prompt"] = {"rich_text": [{"text": {"content": first_prompt}}]}

        # Beat 1 fiil rotasyonu için (TUR 17)
        verb = (prompt_data.get("beat1_action_verb") or "").strip()
        if verb:
            extra["Beat1 Fiil"] = {"rich_text": [{"text": {"content": verb[:100]}}]}

        self.update_status(STATUS_PROMPT_DONE, extra)

    def update_with_video(self, video_url: str):
        """Video URL'sini ekler."""
        extra = {}
        if video_url and video_url.startswith("http"):
            extra["Video URL"] = {"url": video_url}
        self.update_status(STATUS_VIDEO_READY, extra)

    def update_with_motion(self, motion_text: str):
        """Hareket profilini (infrastructure/motion_profile) 'Hareket' alanına yazar; durum değişmez."""
        if not self.enabled or not self.page_id:
            log.info(f"📝 Hareket: {motion_text}")
            return
        if settings.IS_DRY_RUN:
            log.info(f"🧪 DRY-RUN Notion hareket: {motion_text}")
            return
        extra = {"Hareket": {"rich_text": [{"text": {"content": motion_text[:2000]}}]}}
        try:
            _notion_request("PATCH", f"{NOTION_API_URL}/pages/{self.page_id}", json={"properties": extra})
            log.info(f"📋 Notion hareket profili kaydedildi: {motion_text[:80]}")
        except Exception as e:
            log.warning(f"⚠️ Notion hareket profili hatası: {e}")

    def update_with_youtube(self, youtube_url: str):
        """YouTube URL'sini ekler ve tamamlandı olarak işaretler."""
        elapsed = time.time() - self._start_time
        extra = {"Süre (sn)": {"number": round(elapsed, 1)}}
        if youtube_url and youtube_url.startswith("http"):
            extra["YouTube URL"] = {"url": youtube_url}
        self.update_status(STATUS_COMPLETED, extra)

    def update_with_error(self, error_msg: str):
        """Hata durumunu kaydeder."""
        elapsed = time.time() - self._start_time
        extra = {
            "Hata": {"rich_text": [{"text": {"content": str(error_msg)[:2000]}}]},
            "Süre (sn)": {"number": round(elapsed, 1)},
        }
        self.update_status(STATUS_ERROR, extra)

    def get_used_combos(self, days: int = 60) -> list[str]:
        """
        Son N günde kullanılmış combo_key'leri Notion'dan çeker.
        Tekrar önleme sistemi için kullanılır.

        FAIL-FAST: 3 deneme (2s/4s/8s backoff) sonrası hâlâ başarısızsa
        exception fırlatır. Sebebi: Notion outage anında boş liste dönmek
        creative engine'in son zamanlarda kullanılmış bir combo'yu yeniden
        seçmesine ve duplicate video upload'a yol açar — bir günü atlamak,
        duplicate yüklemekten daha az zararlı.

        Args:
            days: Kaç gün geriye bakılacak

        Sadece USED_COMBO_STATUSES durumundaki ve bugünkü evrene ait combo'lar sayılır.

        Returns:
            list[str]: "domain|ship|event|env|camera" combo_key listesi, kronolojik
            (son eleman en yeni; tüketiciler [-N:] ile en yeniyi alır).

        Raises:
            RuntimeError: Notion API 3 denemede de yanıt vermediyse.
        """
        if not self.enabled or settings.IS_DRY_RUN:
            return []

        from datetime import timedelta

        since = datetime.now(timezone.utc) - timedelta(days=days)
        since_iso = since.isoformat()

        def payload(statuses):
            return {
                "filter": {
                    "and": [
                        {
                            "property": "Tarih",
                            "date": {"on_or_after": since_iso}
                        },
                        {
                            "or": [
                                {"property": "Durum", "select": {"equals": s}}
                                for s in statuses
                            ]
                        }
                    ]
                },
                "sorts": [{"property": "Tarih", "direction": "descending"}],
                "page_size": 100,
            }

        max_attempts = 3
        last_exc = None
        for attempt in range(1, max_attempts + 1):
            try:
                # 14 Eki: seçenek yok hatası üretimi düşürmez (_query_status_filtered); ağ/5xx eskisi gibi
                response = _query_status_filtered(payload, USED_COMBO_STATUSES, "get_used_combos", required=True)

                combos = []  # Notion en yeni önce döner
                for page in response.get("results", []):
                    combo_text = _page_combo_key(page)
                    if is_current_universe_combo(combo_text):
                        combos.append(combo_text)

                log.info(f"📋 Notion'dan {len(combos)} kullanılmış combo yüklendi")
                return list(reversed(combos))

            except Exception as e:
                last_exc = e
                if attempt < max_attempts:
                    wait = 2 ** attempt  # 2s, 4s, 8s
                    log.warning(
                        f"⚠️ Notion combo sorgusu başarısız "
                        f"(deneme {attempt}/{max_attempts}): {e} — {wait}s bekleniyor..."
                    )
                    time.sleep(wait)
                else:
                    log.error(
                        f"❌ Notion combo sorgusu {max_attempts} denemede de başarısız: {e} "
                        f"— duplicate riski nedeniyle pipeline durduruluyor."
                    )

        raise RuntimeError(
            f"Notion get_used_combos {max_attempts} denemede de başarısız: {last_exc}"
        )

    def get_recent_history(self, days: int = 30, limit: int = 20) -> list[str]:
        """
        Son N günün konu ve başlıklarını çeker (GPT'ye negatif yönlendirme olarak vermek için).

        Hata kayıtları ve bugünkü evrene ait olmayan combo'lar (eski kargo/tug/trawler dönemi)
        alınmaz. Dönüş kronolojik: son eleman en yeni (yazıcı [-15:] ile en yeniyi alır).
        """
        if not self.enabled or settings.IS_DRY_RUN:
            return []

        from datetime import timedelta

        since = datetime.now(timezone.utc) - timedelta(days=days)
        since_iso = since.isoformat()

        def payload(statuses):
            return {
                "filter": {
                    "and": [
                        {
                            "property": "Tarih",
                            "date": {"on_or_after": since_iso}
                        },
                        *[
                            {"property": "Durum", "select": {"does_not_equal": s}}
                            for s in statuses
                        ],
                    ]
                },
                "sorts": [{"property": "Tarih", "direction": "descending"}],
                "page_size": 100,
            }

        try:
            response = _query_status_filtered(payload, RECENT_HISTORY_EXCLUDE_STATUSES, "get_recent_history")
            history = []  # en yeni önce toplanır, sonda kronolojiğe çevrilir
            for page in response.get("results", []):
                if not is_current_universe_combo(_page_combo_key(page)):
                    continue
                props = page.get("properties", {})
                # Konu
                topic_rt = props.get("Konu", {}).get("rich_text", [])
                if topic_rt:
                    t = topic_rt[0].get("text", {}).get("content", "")
                    if t and t not in history:
                        history.append(t)
                # Video Adı
                title_rt = props.get("Video Adı", {}).get("title", [])
                if title_rt:
                    t = title_rt[0].get("text", {}).get("content", "")
                    if t and t not in history:
                        history.append(t)
            return list(reversed(history[:limit]))
        except Exception as e:
            # 4 Eki, Bahadır: sessiz yedek yok. Boş geçmiş, çeşitlilik kapısını ve "farklı yaz" listesini kör eder.
            log.error(f"❌ Notion get_recent_history hatası, üretim durduruluyor: {e}")
            raise RuntimeError(f"Notion get_recent_history başarısız: {e}") from e

    def get_recent_beat1_verbs(self, limit: int = 10) -> list[str]:
        """Son `limit` hata-olmayan kaydın Beat 1 fiilleri (en yeni önce). Yazıcıya "farklı fiil seç"
        ipucu olarak gider (TUR 17). Hata olursa boş liste: ipucu, kapı değil."""
        if not self.enabled or settings.IS_DRY_RUN:
            return []
        def payload(statuses):
            return {
                "filter": {"and": [
                    {"property": "Beat1 Fiil", "rich_text": {"is_not_empty": True}},
                    *[{"property": "Durum", "select": {"does_not_equal": s}} for s in statuses],
                ]},
                "sorts": [{"property": "Tarih", "direction": "descending"}],
                "page_size": limit,
            }
        try:
            response = _query_status_filtered(payload, RECENT_HISTORY_EXCLUDE_STATUSES, "get_recent_beat1_verbs")
            verbs = []
            for page in response.get("results", []):
                rt = page.get("properties", {}).get("Beat1 Fiil", {}).get("rich_text", [])
                v = "".join(x.get("plain_text") or x.get("text", {}).get("content", "") for x in rt).strip().lower()
                if v:
                    verbs.append(v)
            return verbs
        except Exception as e:
            log.warning(f"⚠️ Notion Beat1 fiil geçmişi okunamadı (ipucu atlanır): {e}")
            return []

    def update_with_safety_info(self, safety_data: dict):
        """
        İçerik güvenliği telemetrisi — pre-flight, retry ve fallback bilgilerini kaydeder.

        Args:
            safety_data: {
                "preflight_risk_score": 1-10,
                "preflight_rewritten": True/False,
                "content_retries": 0-3,
                "model_fallback_used": True/False,
                "rejection_reasons": ["reason1", ...],
                "original_prompt": "...",
                "final_prompt": "...",
            }
        """
        if not self.enabled or not self.page_id:
            return

        if settings.IS_DRY_RUN:
            log.info(f"🧪 DRY-RUN Notion güvenlik telemetrisi: {safety_data}")
            return

        # Güvenlik bilgilerini tek bir metin alanında birleştir
        parts = []
        risk_score = safety_data.get("preflight_risk_score", 0)
        if risk_score > 0:
            parts.append(f"Pre-flight Risk: {risk_score}/10")
        if safety_data.get("preflight_rewritten"):
            parts.append("Pre-flight: GPT Rewrite uygulandı")
        if safety_data.get("preflight_advisory_risky"):   # 10 Eki: yapılandırılmış hat, danışman
            parts.append("Pre-flight: riskli (danışman, senaryo değişmedi)")
        retries = safety_data.get("content_retries", 0)
        if retries > 0:
            parts.append(f"Content Filter Retry: {retries}x")
        if safety_data.get("model_fallback_used"):
            parts.append("Model Fallback kullanıldı")
        reasons = safety_data.get("rejection_reasons", [])
        if reasons:
            parts.append(f"Ret sebepleri: {', '.join(reasons[:3])}")

        if not parts:
            return  # Güvenlik olayı yok — güncelleme gerek yok

        safety_text = " | ".join(parts)

        extra = {
            "Güvenlik": {"rich_text": [{"text": {"content": safety_text[:2000]}}]},
        }

        try:
            _notion_request("PATCH", f"{NOTION_API_URL}/pages/{self.page_id}", json={"properties": extra})
            log.info(f"📋 Notion güvenlik telemetrisi kaydedildi: {safety_text[:80]}")
        except Exception as e:
            log.warning(f"⚠️ Notion güvenlik telemetrisi hatası: {e}")


def _page_combo_key(page: dict) -> str:
    """Notion sayfasından Combo Key metnini çıkarır; yoksa boş string."""
    combo_rt = page.get("properties", {}).get("Combo Key", {}).get("rich_text", [])
    return combo_rt[0].get("text", {}).get("content", "") if combo_rt else ""


def _query_status_filtered(build_payload, statuses, what: str, required: bool = False) -> dict:
    """Durum filtreli veritabanı sorgusu (14 Eki). Notion "select option ... not found" (400) derse üretim düşmez:
    önce ensure_schema bir kez çalışır ve sorgu tekrarlanır; yine olmazsa o durum filtreden çıkarılır, uyarı loglanır
    ve eldeki geçerli durumlarla devam edilir. Diğer hatalar (ağ, 5xx, başka 400) aynen yükselir.
    required: durum listesi boşalırsa sorgu yapılmaz, boş sonuç döner (equals/or filtresi boş olamaz)."""
    statuses = list(statuses)
    schema_fixed = False
    while True:
        if required and not statuses:
            log.warning(f"⚠️ Notion {what}: geçerli durum kalmadı, boş sonuçla devam")
            return {"results": []}
        try:
            return _notion_request("POST", f"{NOTION_API_URL}/databases/{settings.NOTION_DB_ID}/query",
                                   json=build_payload(statuses))
        except Exception as e:
            m = _MISSING_OPTION_RE.search(str(e))
            if not m:
                raise
            if not schema_fixed:
                schema_fixed = True
                log.warning(f"⚠️ Notion {what}: Durum seçeneği yok ({m.group(1)}); şema tamamlanıp yeniden deneniyor")
                NotionTracker.ensure_schema()
                continue
            if m.group(1) not in statuses:
                raise
            statuses.remove(m.group(1))
            log.warning(f"⚠️ Notion {what}: '{m.group(1)}' seçeneği hâlâ yok; filtreden çıkarıldı, kalan durumlarla devam")


def shared_rows() -> list[dict]:
    """Paylaşımlar'daki tüm satırlar (metin alanları), eskiden yeniye (tests/fixtures/paylasimlar_snapshot.json biçimi)."""
    rows, cursor = [], None
    while True:
        body = {"page_size": 100, **({"start_cursor": cursor} if cursor else {})}
        res = _notion_request("POST", f"{NOTION_API_URL}/databases/{SHARES_DB_ID}/query", json=body)
        for page in res.get("results", []):
            props = page.get("properties", {})

            def val(name):
                x = props.get(name) or {}
                kind = x.get("type")
                if kind in ("title", "rich_text"):
                    return "".join(i.get("plain_text") or i.get("text", {}).get("content", "") for i in x[kind])
                if kind == "select":
                    return (x["select"] or {}).get("name")
                if kind == "date":
                    return (x["date"] or {}).get("start")
                return None
            rows.append({k: val(k) for k in ("Başlık", "Açıklama", "CTA", "CTA Tipi", "Hashtagler", "Kategori", "Olay",
                                             "Paylaşım Tarihi", "Not")})
        if not res.get("has_more"):
            break
        cursor = res.get("next_cursor")
    return sorted(rows, key=lambda r: (r.get("Paylaşım Tarihi") or "", r.get("Başlık") or ""))


def axes_record(page: dict) -> dict:
    """Notion sayfası -> eksen geçmişi ham kaydı (21 Eki; ayrıştırma core.axes_history.parse_record)."""
    props = page.get("properties", {})

    def text(name, kind="rich_text"):
        return "".join(x.get("plain_text") or x.get("text", {}).get("content", "")
                       for x in props.get(name, {}).get(kind, []) or [])
    return {"combo_key": text("Combo Key"), "eksenler": text(AXES_PROPERTY), "prompt": text("Prompt"),
            "ortam": (props.get(ENV_PROPERTY, {}).get("select") or {}).get("name", ""),
            "status": (props.get("Durum", {}).get("select") or {}).get("name", ""),
            "date": (props.get("Tarih", {}).get("date") or {}).get("start") or "",
            "task_id": text("Kie Task ID").strip(),   # 27 Ara (2): Kie'ye gönderilmiş mi (hortum nesne havuzu)
            "page_id": (page.get("id") or "").replace("-", "")}


# 9 Ara (Aşama 4): Paylaşımlar satırının "Not" alanındaki üretim kaydı linki (📤 Paylaştım düğmesi yazar)
_SHARED_LINK_RE = re.compile(r"notion\.so/(?:[^\s/]*-)?([0-9a-f]{32})", re.IGNORECASE)
# Paylaşılmış üretim kayıtları süreç boyunca önbellekte (sayfa id -> axes_record); kayıtlar değişmez
_SHARED_RECORD_CACHE: dict[str, dict] = {}


def shared_production_ids(rows: list[dict] | None = None) -> set[str]:
    """Paylaşımlar'da linki olan üretim kayıtlarının kimlikleri (tiresiz, küçük harf)."""
    rows = shared_rows() if rows is None else rows
    return {m.group(1).lower() for r in rows for m in _SHARED_LINK_RE.finditer(r.get("Not") or "")}


def mark_shared(records: list[dict], domain: str, fetch=None, ids: set[str] | None = None) -> list[dict]:
    """Aşama 4: eksen geçmişindeki paylaşılmış kayıtlara "shared": True. Son sayfada olmayan paylaşılmış kayıtlar (bu
    kategoriden) "kalici": True ile listenin BAŞINA eklenir: tekrar önleme sırasını (son N) bozmaz, yalnız
    paylaşılmış iskelet+coğrafya birleşimini kalıcı olarak eler. Paylaşımlar okunamazsa hata yükselir (çağıran
    mevcut davranışa düşer ve loglar)."""
    ids = shared_production_ids() if ids is None else ids
    fetch = fetch or (lambda pid: axes_record(_notion_request("GET", f"{NOTION_API_URL}/pages/{pid}")))
    have = set()
    for r in records:
        pid = (r.get("page_id") or "").lower()
        have.add(pid)
        r["shared"] = pid in ids
    extra = []
    for pid in sorted(ids - have):
        rec = _SHARED_RECORD_CACHE.get(pid)
        if rec is None:
            try:
                rec = fetch(pid)
            except Exception as e:   # noqa: BLE001 - tek sayfa okunamazsa atlanır
                log.warning(f"⚠️ Paylaşılmış kayıt okunamadı ({pid[:8]}): {e}")
                continue
            _SHARED_RECORD_CACHE[pid] = rec
        if (rec.get("combo_key") or "").startswith(f"{domain}|"):
            extra.append({**rec, "shared": True, "kalici": True})
    extra.sort(key=lambda r: r.get("date") or "")
    return extra + records


def _page_record(page: dict) -> dict:
    """Notion sayfası -> teslim kaydı (14 Eki)."""
    props = page.get("properties", {})

    def text(name, kind="rich_text"):
        return "".join(x.get("plain_text") or x.get("text", {}).get("content", "")
                       for x in props.get(name, {}).get(kind, []) or [])
    return {"page_id": page.get("id", ""), "status": (props.get("Durum", {}).get("select") or {}).get("name", ""),
            "mode": (props.get("Mod", {}).get("select") or {}).get("name", ""), "title": text("Video Adı", "title"),
            "combo_key": text("Combo Key"), "task_id": text("Kie Task ID").strip(),
            "telegram_file_id": text("Telegram File ID").strip(),
            "video_url": props.get("Video URL", {}).get("url") or "",
            "youtube_url": props.get("YouTube URL", {}).get("url") or "",
            "date": (props.get("Tarih", {}).get("date") or {}).get("start") or ""}


def _notion_request(method: str, url: str, **kwargs) -> dict:
    """Notion API'ye istek gönderir — geçici ağ hataları + 429/5xx için retry mekanizmalı."""
    headers = {
        "Authorization": f"Bearer {settings.NOTION_TOKEN}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json",
    }

    _TRANSIENT_KEYWORDS = ("eof", "ssl", "broken pipe", "connection reset", "timeout", "connection aborted")
    _TRANSIENT_STATUS = {429, 500, 502, 503, 504}
    max_retries = 3
    last_status_err = None

    for attempt in range(1, max_retries + 1):
        try:
            response = requests.request(method, url, headers=headers, timeout=15, **kwargs)
        except requests.RequestException as e:
            err_lower = str(e).lower()
            if attempt < max_retries and any(kw in err_lower for kw in _TRANSIENT_KEYWORDS):
                wait = 2 ** attempt
                log.warning(f"⚠️ Notion geçici ağ hatası (deneme {attempt}/{max_retries}): {e} — {wait}s bekliyor...")
                time.sleep(wait)
                continue
            raise RuntimeError(f"Notion API bağlantı hatası: {e}")

        if response.status_code in _TRANSIENT_STATUS:
            last_status_err = f"{response.status_code} — {response.text[:200]}"
            if attempt < max_retries:
                wait = 2 ** attempt
                log.warning(
                    f"⚠️ Notion geçici sunucu hatası (deneme {attempt}/{max_retries}): "
                    f"HTTP {response.status_code} — {wait}s bekliyor..."
                )
                time.sleep(wait)
                continue
            raise RuntimeError(f"Notion API hatası: {last_status_err}")

        if response.status_code not in (200, 201):
            raise RuntimeError(f"Notion API hatası: {response.status_code} — {response.text[:200]}")

        return response.json()

    raise RuntimeError(f"Notion API {max_retries} denemede de başarısız ({last_status_err or 'bilinmeyen sebep'})")
