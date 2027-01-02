from __future__ import annotations

"""
Prompt Generator — "DeepMyster" Doğukan Metodolojisi & Yaratıcı Serbestlik Pipeline.

Akış:
  1. Creative Engine'den katalizör alır: 7 domain (ferry, shipyard, marina, cruise + tornado, urban,
     beach), gemi/olay/ortam (uyumsuz kombinasyonlar filtreli) + Notion negatif geçmiş.
  2. GPT-4o ile (config.DEFAULT_DURATION saniyelik) tek kesintisiz çekim 3 beat'lik senaryo yazar (5 aday).
  3. Senaryo kapıları: görünürlük, yüksek aksiyon, Beat 3 devam eden tehlike, cast aralığı,
     özet-beat tutarlılığı, gemi-ortam uyumu. Geçenler skorlanır.
  4. Simplifier 45–60 kelimelik hikayeye indirir (TUR 24; K görünmez sebep, L fizik, M uzunluk); çıktı kapısı (SIMPLIFIER_GATES: A Beat 3 devamı/zayıf son,
     B kamera öznesi, C Beat 1 fiili, E kişi sayısı, F gemi adı, G ilk cümlede tepki, H env-centric'te en az
     1 insan, I ilk cümlede durağan insan, J insanlara yeni zarar fiili) + geri bildirimli retry.
     Yazıcıya Beat 1 fiil rotasyonu ipucu (Notion "Beat1 Fiil" + koşu içi). Sessiz fallback yok.
     Preflight/Kie rewrite'ından dönen hikaye de aynı kapılardan geçer (C hariç, make_story_validator).
  5. Regex sanitizer, stil eki (kamera + gerçekçilik) ve YouTube metadata (merak odaklı, no-spoiler).
"""
import re
import random
import json
import asyncio
import logging
import threading
from openai import OpenAI
from config import settings
from core.creative_engine import (
    get_creative_catalyst,
    build_scenario_writer_system,
    build_prompt_simplifier_system,
    compute_duration_breakpoints,
    choose_camera_archetype,
    CAMERA_ARCHETYPES,
    YOUTUBE_METADATA_SYSTEM,
    VESSEL_UNIVERSE,
    SHIP_NAME_PATTERNS,
    SHIP_INCOMPATIBLE,
    DOMAIN_CAST_RANGES,
    ENV_CENTRIC_DOMAINS,
    ENV_CENTRIC_MIN_PEOPLE,
    cast_range,
    apply_style_lock,
    style_lock_suffix,
    scene_physics_rules,
    SHIP_VISUALS,
    EVENT_BEAT_PLANS,
    REPEATABLE_EVENTS,
    SIDE_LAUNCH_EVENT,
    SIDE_LAUNCH_ENV,
    EVENT_GUIDANCE,
    EVENT_WEIGHTS,
)

log = logging.getLogger("PromptGenerator")

from core.creative_engine import MARITIME_INSPIRATION_DOMAINS as _DOMAINS
MARITIME_INSPIRATION_DOMAINS_TITLES = {k: v["title"] for k, v in _DOMAINS.items()}


def clean_youtube_title(title: str) -> str:
    """Başlığın başındaki 'DeepMyster:' vb. otomatik kanal öneklerini temizler."""
    if not title:
        return "Extreme Waves Crash Vessel in Storm #Shorts"
    cleaned = re.sub(r"^(?:\[?DeepMyster\]?[\s:\-\|]+)+", "", title.strip(), flags=re.IGNORECASE).strip()
    return cleaned if cleaned else title


# ── OpenAI Client Singleton (TCP bağlantı yeniden kullanımı) ──
_openai_client: OpenAI | None = None
_openai_lock = threading.Lock()


def _get_openai_client() -> OpenAI:
    """OpenAI client singleton — her çağrıda yeni bağlantı açmaz."""
    global _openai_client
    if _openai_client is None:
        with _openai_lock:
            if _openai_client is None:
                _openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
    return _openai_client


async def _call_gpt(system_prompt: str, user_message: str, temperature: float = 0.85, model: str = "gpt-4o",
                    json_schema: dict | None = None) -> dict:
    """GPT'yi çağır ve JSON yanıtı parse et (varsayılan gpt-4o; iskelet boşlukları gpt-4o-mini).
    json_schema verilirse OpenAI structured outputs (strict şema); model reddederse (refusal) hata, yedek yok."""
    try:
        client = _get_openai_client()
        response_format = ({"type": "json_schema", "json_schema": json_schema} if json_schema
                           else {"type": "json_object"})
        response = await asyncio.to_thread(
            client.chat.completions.create,
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=temperature,
            max_tokens=1000,
            response_format=response_format,
        )
        message = response.choices[0].message
        if json_schema and getattr(message, "refusal", None):
            raise RuntimeError(f"GPT şemalı yanıtı reddetti: {message.refusal}")
        raw = message.content
        return json.loads(raw)
    except json.JSONDecodeError as e:
        log.error(f"❌ GPT yanıtı JSON parse edilemedi: {e}", exc_info=True)
        raise
    except Exception as e:
        log.error(f"❌ GPT çağrısı başarısız: {e}", exc_info=True)
        raise


def validate_silent_visibility(scenario: dict) -> tuple[bool, list[str]]:
    """
    Sessiz Ekran Görünürlük Kontrolü (Hafif Mantıksal Sanity Check).
    
    Kontroller:
      1. Görünmez sualtı olayları (underwater rudder, submerged shaft, sonar screen) var mı?
      2. Senaryo özeti ve fiziksel hareket tanımlı mı?
    """
    failures = []
    desc = scenario.get("scene_description", "")
    summary = scenario.get("scenario_summary", "")
    full_text = f"{desc} {summary}".lower()

    # Görünmez / Sualtı / Sadece sesle anlaşılan yasaklı anahtar kelimeler
    invisible_keywords = [
        "underwater rudder", "submerged shaft", "engine room blackout",
        "sonar screen", "radar glitch", "radio static", "alarm sound only"
    ]
    for kw in invisible_keywords:
        if kw in full_text:
            failures.append(f"Görünmez/Sualtı öğesi tespit edildi: '{kw}'")

    if not summary and not desc:
        failures.append("Senaryo açıklaması veya özeti boş")

    is_valid = len(failures) == 0
    return is_valid, failures


# ── Aksiyon/Tehlike Yoğunluğu Kontrolü — kelime listeleri ──
_HIGH_ACTION_KEYWORDS = [
    "colli",       # collision, collide, colliding
    "crash", "slam", "snap", "flood", "swing", "list", "capsiz",
    "ruptur", "strain", "jam", "buckle", "shear", "sever", "detach",
    "spark", "smoke", "drift", "surge", "topple", "tilt", "sink",
    "grind", "wedge", "brace", "scramble", "out of control",
    # 2026-09-24: GPT'nin Beat 1'de gerçekte kullandığı fiiller (N3 dry-run).
    # roll/fall/pitch bilinçli yok: "clouds rolling in", "rain falling", "pitch black".
    "shake", "gush", "collapse", "hurl", "yank", "sweep", "whip", "plunge",
    "veer", "lash", "pound", "batter", "heave", "shatter", "twist", "barrel",
    "slide", "slip", "spray", "flip", "tumble",
    # 2026-09-24 N14: tornado/rüzgâr açılışları ("spins", "knocks", "swirling")
    "knock", "spin", "swirl", "shift", "rush", "sway", "jolt", "jerk",
    # 2026-09-24 N14c: yedek liste için son ekleme. Ana yol artık GPT'nin
    # bildirdiği beat1_action_verb; bu liste sonsuz genişletilmeyecek.
    "lift", "scatter", "erupt",
]

_STATIC_KEYWORDS = [
    "driving", "parking", "loading", "waiting", "standing by", "routine",
    "calm", "normal operations", "peacefully", "smoothly", "uneventful",
    "idle", "quietly", "nothing unusual", "business as usual",
]

# ── Beat 1'e özel: durgun kurulum kalıpları (2026-09-23 tespit edildi) ──
_STATIC_START_PATTERNS = [
    "one passenger standing", "one crew member standing",
    "can be seen at", "can be seen near",
    "watching as", "watches as",
    "starts to gather", "start to gather",
    "focuses on", "focused on",
    "positioned near", "stands near",
    "prepares to", "preparing to",
    "quietly waits", "silently waits",
]
# "a/the calm" (TUR 29): düz alt dize "shattering the calm"ı da reddediyordu; sakinliği bozan fiilden sonra serbest
_CALM_RE = re.compile(r"\b(?P<prev>[\w'-]+\s+)?(?:a|the)\s+calm\b")
_CALM_BREAKER_RE = re.compile(r"^(?:shatter|break|broke|disrupt|pierc|rip|tear|tore|split|interrupt|end)", re.IGNORECASE)
# "Two yachts can be seen..." gibi genel "Two X can be seen" kalıbı (yukarıdaki
# "can be seen at/near" ikilisinin kaçırdığı, "at/near" olmayan varyantlar için)
_STATIC_START_REGEX = re.compile(r"\btwo\s+\w+[\w\s]{0,30}\bcan be seen\b", re.IGNORECASE)

# Kelime sınırlı kalıplar (2026-09-24 tespit edildi). Substring değil regex:
# "is visible" düz aramada "is visibly buckling"i, "opens on" ise "hatch opens
# onto"yu yanlışlıkla reddederdi.
_STATIC_START_REGEXES = [
    ("<iki X görülebilir kalıbı>", _STATIC_START_REGEX),
    ("is visible", re.compile(r"\bis\s+visible\b")),
    ("visible from", re.compile(r"\bvisible\s+from\b")),
    ("as X approaches", re.compile(r"\bas\s+(?:it|the\s+(?:[\w-]+\s+){0,3}?[\w-]+)\s+(?:is\s+)?approach(?:es|ing)\b")),
    ("scene opens", re.compile(r"\bscene\s+opens\b")),
    ("observing as", re.compile(r"\bobserv(?:es|ing)\s+as\b")),
    # TUR 29: "bustling" çıktı: mekân sıfatı ("winds tear through a bustling street"), Beat 1 fiili ayrıca aranıyor
    ("looming", re.compile(r"\blooming\b")),
    ("signals for/to", re.compile(r"\bsignals?\s+(?:for|to)\b")),
]

# Kamera/görüntü öznesiyle açılış (2026-09-24): "The image captures…", "A fixed camera shows…".
# Bildirilen fiil ("straining") geçerli olsa bile özne kamera olunca Kie durgun/kurulum
# tarzı açabilir. Sadece cümle BAŞI (BEAT etiketi atlanarak); ortadaki "…as the camera
# captures" serbest. "From the bow of…, the catamaran lurches" gibi konum girişleri serbest:
# orada özne hâlâ tekne.
_CAMERA_NOUNS = (r"(?:image|scene|camera|cam|cctv|shot|footage|video|frame|feed|view|lens|"
                 r"recording|clip|picture|surveillance)")
_CAMERA_VERBS = (r"(?:captures?|captured|shows?|opens?|catches|catch|films?|records?|reveals?|depicts?|"
                 r"displays?|pans?|focuses|frames?|zooms?|cuts?|begins?|starts?|looks|observes?|features?|"
                 r"presents?|is\s+trained|is\s+fixed|is\s+(?:capturing|showing|filming|recording|focusing|panning))")
_CAMERA_SUBJECT_RE = re.compile(
    r"^\s*(?:beat\s*\d+\s*(?:\([^)]*\))?\s*[:\-—]\s*)?"
    r"(?:"
    rf"(?:(?:the|a|an|this)\s+)?(?:[\w-]+\s+){{0,3}}?{_CAMERA_NOUNS}s?"
    r"(?:\s+(?:from|of|on)\s+(?:[\w'-]+\s+){0,5}?[\w'-]+)?"
    rf"\s+{_CAMERA_VERBS}\b"
    r"|(?:we|viewers?)\s+see\b|in\s+the\s+frame\b|on\s+(?:the\s+)?screen\b"
    r")",
    re.IGNORECASE,
)
_STATIC_START_REGEXES.append(("kamera öznesiyle açılış", _CAMERA_SUBJECT_RE))


def _static_start_hits(vstart_low: str) -> list[str]:
    """Beat 1 blacklist: visible_start'ta eşleşen durgun kurulum kalıpları (küçük harf girdi)."""
    hits = [p for p in _STATIC_START_PATTERNS if p in vstart_low]
    if any(not (m["prev"] and _CALM_BREAKER_RE.match(m["prev"].strip())) for m in _CALM_RE.finditer(vstart_low)):
        hits.append("a/the calm")
    hits += [label for label, rx in _STATIC_START_REGEXES if rx.search(vstart_low)]
    return hits


_STRONG_OPENING_VERBS = [
    "crashes", "slams", "strikes", "surges", "swings", "snaps",
    "lurches", "breaks", "tears", "bursts", "rips",
]

# ── Beat 1 whitelist: ilk cümlede en az bir aksiyon fiili (2026-09-24) ──
# Kök + serbest ek: "crash" → crash/crashes/crashing. Kelime başına sabitli (\b).
# Sondaki "e" atılır ki buckle→buckling, scramble→scrambling da eşleşsin.
_BEAT1_ACTION_STEMS = sorted(set(
    re.sub(r"e$", "", s) for s in
    _HIGH_ACTION_KEYWORDS
    + [re.sub(r"(es|s)$", "", v) for v in _STRONG_OPENING_VERBS]  # crashes→crash, lurches→lurch
))
_BEAT1_ACTION_REGEX = re.compile(
    r"\b(?:" + "|".join(r"\s+".join(map(re.escape, s.split())) for s in _BEAT1_ACTION_STEMS) + r")[\w-]*",
    re.IGNORECASE,
)
# Kökü eşleşip anlamı durgun olan kelimeler
_BEAT1_FALSE_FRIENDS = {
    "several", "severe", "severely", "severity",   # sever
    "listen", "listens", "listening", "listless",  # list
    "sparkle", "sparkles", "sparkling",            # spark
    "surgeon", "surgery",                          # surg(e)
    "floodlight", "floodlights", "floodlit",       # flood
    "ripple", "ripples", "rippling",               # rip
    "smoky",                                       # smok(e)
    "slip", "slipway", "slipways", "slippery",     # slip: "yacht in its slip" (marina rıhtımı)
    "shaky",                                       # shak(e): "shaky footage"
    "heavy", "heavier", "heaviest", "heavily", "heaven",  # heav(e)
    "barrel",                                      # tekil isim: "an oil barrel"
    "lashings",                                    # isim: araç bağlama zincirleri
    "battery", "batteries",                        # batter
    "flip-flop", "flip-flops", "flippers",         # flip
    "spinnaker", "spinnakers", "spine", "spines", "spinal", "spindle", "spindles",  # spin
    "shifty", "jerky", "knockout", "knockouts",    # shift, jerk, knock
    "liftgate", "liftgates", "lifter", "lifters",  # lift
    "scattered", "scatterbrained",                 # scatter: "scattered clouds"
    # Bilinçli olarak YOK: "rush" ("rush hour"), "shift" ("night shift"), "lift"
    # ("travel lift") ve "lifts" ("ski lifts") fiil olarak da kullanılıyor
    # ("crew rush to...", "begins to shift", "a gust lifts"). Kabul edilmiş risk.
    "bracelet", "snapshot", "breakwater", "breakfast",
}
# GPT'nin alan içine sızdırdığı "BEAT 2 (1-8s):" gibi etiketler
_BEAT_LABEL_RE = re.compile(r"^\s*BEAT\s*\d+\s*(?:\([^)]*\))?\s*[:\-—]\s*", re.IGNORECASE)


def _action_words(text: str, first_sentence_only: bool) -> list[str]:
    """Metindeki aksiyon fiillerini döndürür (false friend'ler elenir, etiket temizlenir)."""
    text = _BEAT_LABEL_RE.sub("", text or "").strip()
    if first_sentence_only:
        text = re.split(r"(?<=[.!?])\s+", text, maxsplit=1)[0]
    words = [m.group(0).lower() for m in _BEAT1_ACTION_REGEX.finditer(text)]
    return [w for w in words if w not in _BEAT1_FALSE_FRIENDS]


def _beat1_action_words(visible_start: str) -> list[str]:
    """visible_start'ın İLK cümlesindeki aksiyon fiillerini döndürür (boş liste = durgun)."""
    return _action_words(visible_start, first_sentence_only=True)


# Anahtar kelime → kelime başında eşleşen regex (TUR 29): düz alt dize araması "realistic"i "list",
# "pajamas"ı "jam" sayıyordu; aksiyon kapısı sakin metni geçiriyor, skor anlamsız kelimeyle şişiyordu.
_ACTION_KEYWORD_RES = {
    kw: re.compile(r"\b" + r"\s+".join(map(re.escape, re.sub(r"e$", "", kw).split())) + r"[\w-]*", re.IGNORECASE)
    for kw in _HIGH_ACTION_KEYWORDS
}


def _action_keyword_hits(text: str) -> list[str]:
    """_HIGH_ACTION_KEYWORDS'ten kelime başında eşleşenler; false friend'ler (several, listen...) sayılmaz."""
    return [kw for kw, rx in _ACTION_KEYWORD_RES.items()
            if any(m.group(0).lower() not in _BEAT1_FALSE_FRIENDS for m in rx.finditer(text or ""))]


# ── Beat 3 kapısı: sonuç hâlâ tehlikeli ve sürüyor mu (2026-09-24) ──
# Kalıp önündeki en fazla 3 kelimede olumsuzluk varsa eşleşme sayılmaz:
# "shows no sign of stopping", "never settles", "far from calm" istediğimiz sonlar.
_NEGATION_BEFORE_RE = re.compile(
    r"\b(?:no|not|never|without|unable\s+to|fails?\s+to|cannot|can't|refuses?\s+to|far\s+from)\s+(?:\w+\s+){0,2}$"
)
# Kelime sınırlı: "to safety", "safety lines", "steadily rising" eşleşmez.
_BEAT3_BLACKLIST = [
    ("steady", re.compile(r"\bstead(?:y|ies|ied|ying)\b")),
    ("settle", re.compile(r"\bsettl(?:e|es|ed|ing)\b")),
    ("rest/halt/stop", re.compile(r"\b(?:comes?|came|coming|grinds?|ground|jerks?|screeches?)\s+to\s+(?:a\s+)?(?:rest|halt|stop|standstill)\b")),
    ("stop", re.compile(r"\bstop(?:s|ped|ping)\b")),
    # K1 dry-run 2 #2: "then abruptly halts halfway" (TUR 17)
    ("halt", re.compile(r"\bhalt(?:s|ed|ing)?\b")),
    ("calm", re.compile(r"\bcalm(?:s|ed|ing|ly)?\b")),
    ("anticipation", re.compile(r"\banticipation\b")),
    ("watch in/intently", re.compile(r"\bwatch(?:es|ing|ed)?\s+(?:in|intently)\b")),
    # Kaçışın hedefi sayılmaz (TUR 25, Tersane #2): "workers scramble to a safe distance" hâlâ hareket
    ("safe", re.compile(r"(?<!\bto\sa\s)(?<!\btoward\sa\s)(?<!\btowards\sa\s)(?<!\bfor\sa\s)\bsafe(?:ly)?\b"
                        r"(?!\s+(?:distance|spot|area|place|zone|ground)\b)|\bsafety\s+returns\b")),
    ("resolve", re.compile(r"\bresolv(?:e|es|ed|ing)\b")),
    ("under control", re.compile(r"\bunder\s+control\b")),
    ("recover", re.compile(r"\brecover(?:s|ed|ing)?\b")),
    ("cautious distance", re.compile(r"\bmaintain(?:s|ing)?\s+a\s+cautious\s+distance\b")),
    # TUR 24 Tersane: "workers struggle to stabilize the vessel" geçmişti ("destabilizing" eşleşmez)
    ("stabilize", re.compile(r"\bstabili[sz](?:e|es|ed|ing|ation)\b")),
    ("regain control", re.compile(r"\bregain(?:s|ed|ing)?\s+(?:\w+\s+)?control\b")),
    # Zayıf büyüklük (TUR 17, K1 dry-run #3: "continues causing ripples that rock nearby boats")
    ("zayıf büyüklük", re.compile(r"\bripples?\b|\brippling\b|\bgentl[ey]\b|\bslight(?:ly)?\b|\bmild(?:ly)?\b|"
                                  r"\bbob(?:s|bing|bed)?\b|\bsoftly\b|\bminor\b")),
    # İzleyerek bitiş (2026-09-24, r9#5 "...tangling around a piling as they watch."):
    # "continues to thrash" işareti olsa da son kare izleyen insanlarda kalıyor.
    ("izleyerek bitiş", re.compile(
        r"\b(?:as|while)\s+(?:[\w'-]+\s+){0,3}(?:watch(?:es|ing)?|looks?\s+on|looking\s+on|"
        r"star(?:e|es|ing)|observ(?:e|es|ing))\b\W*$")),
]
# still/continues/keeps'ten sonra gelirse "devam eden aksiyon" sayılmayan fiiller
_BEAT3_STATIC_VERBS = {
    "standing", "waiting", "watching", "sitting", "looking", "staring", "observing",
    "idling", "resting", "remaining",
    # İnsan jesti tehlike değil: "workers still gesturing anxiously" devam işareti sayılıyordu (TUR 17)
    "gesturing", "inspecting", "pointing", "assessing", "signaling", "signalling",
    "stand", "wait", "watch", "sit", "look", "stare", "observe", "remain",
}
# "still water" eşleşmez. TUR 25: "still visibly in motion" / "still in motion" de devam işareti (Tersane #1)
# TUR 27: araya tek sıfat girebilir ("still in heightened motion")
_STILL_RE = re.compile(r"\bstill\s+(?:\w+ly\s+)?(being\s+\w+|in\s+(?:\w+\s+)?motion|\w+ing)\b")
_CONTINUE_RE = re.compile(r"\bcontinu(?:e|es|ed|ing)\s+(?:to\s+)?(\w+)")
_KEEP_RE = re.compile(r"\bkeeps?\s+(?:on\s+)?(\w+ing)\b")


# ── Beat 1 ana yol: GPT'nin bildirdiği aksiyon fiili (2026-09-24 N14c) ──
# Sabit kelime listesi her yeni fiilde genişletilmek zorundaydı. Yazıcı artık
# "beat1_action_verb" alanında fiili bildirir; kod fiilin gerçekten ilk cümlede,
# olumsuzlanmamış ve insan/kamera fiili olmadan geçtiğini doğrular.
_BEAT1_NON_ACTION_VERBS = _BEAT3_STATIC_VERBS | {
    "react", "reacts", "reacting", "see", "sees", "seeing", "gather", "gathers", "gathering",
    "show", "shows", "showing", "catch", "catches", "capture", "captures", "film", "films",
    "appear", "appears", "notice", "notices",
}


def _declared_beat1_verb_ok(scenario: dict) -> bool:
    """GPT'nin bildirdiği beat1_action_verb gerçek bir tehlike fiili olarak ilk cümlede mi?"""
    verb = (scenario.get("beat1_action_verb") or "").strip().lower()
    # Kelime türünü kod bilemez; bilinen durgun isimler (spinnaker, heavy) fiil sayılmaz
    if not verb or " " in verb or verb in _BEAT1_NON_ACTION_VERBS or verb in _BEAT1_FALSE_FRIENDS:
        return False
    first = re.split(
        r"(?<=[.!?])\s+", _BEAT_LABEL_RE.sub("", scenario.get("visible_start", "") or "").strip(), maxsplit=1
    )[0].lower()
    m = re.search(rf"\b{re.escape(verb)}\b", first)   # fiil gerçekten ilk cümlede mi
    return bool(m) and not _NEGATION_BEFORE_RE.search(first[:m.start()])


def _beat3_blacklist_hits(text: str) -> list[str]:
    """Olumsuzlanmamış 'çözülmüş/sakinleşmiş son' kalıpları."""
    low = text.lower()
    hits = []
    for label, rx in _BEAT3_BLACKLIST:
        if any(not _NEGATION_BEFORE_RE.search(low[:m.start()]) for m in rx.finditer(low)):
            hits.append(label)
    return hits


def _beat3_ongoing_markers(text: str) -> list[str]:
    """still/continues/keeps + hareketli fiil. Durgun fiiller (watching, standing) sayılmaz."""
    low = _BEAT_LABEL_RE.sub("", text or "").lower()
    markers = []
    for rx in (_STILL_RE, _CONTINUE_RE, _KEEP_RE):
        for m in rx.finditer(low):
            if m.group(1).split()[-1] not in _BEAT3_STATIC_VERBS:
                markers.append(m.group(0))
    return markers


def validate_beat3_ongoing_danger(scenario: dict) -> tuple[bool, list[str]]:
    """Beat 3 (visible_consequence) tehlike sürerken mi bitiyor?

    Red: çözülmüş/sakinleşmiş son kalıbı (blacklist) VEYA hiç devam eden aksiyon
    işareti yok (still/continues/keeps + hareketli fiil ya da aksiyon fiili).
    """
    consequence = _BEAT_LABEL_RE.sub("", scenario.get("visible_consequence", "") or "").strip()
    if not consequence:
        return False, ["Beat 3 boş"]
    failures = []
    hits = _beat3_blacklist_hits(consequence)
    if hits:
        failures.append(f"Beat 3 tehlike çözülmüş/sakinleşmiş bitiyor: {hits}")
    # TUR 27: "forcing about five spectators to sprint back" / "the wave races" aksiyon sayılmıyordu
    if not (_beat3_ongoing_markers(consequence) or _action_words(consequence, first_sentence_only=False)
            or _TAIL_MOTION_RE.search(consequence)):
        failures.append("Beat 3'te devam eden aksiyon yok (still/continues/keeps veya aksiyon fiili)")
    else:
        # TUR 24: cümle ortasındaki bir aksiyon fiili yetiyordu ("tilting ... as workers struggle to
        # stabilize"); hareket son kelimelerde de sürmeli.
        last = re.split(r"(?<=[.!?])\s+", consequence.rstrip(".!? "))[-1]
        tail = " ".join(last.split()[-_BEAT3_TAIL_WORDS:])
        if not (_beat3_ongoing_markers(tail) or _action_words(tail, first_sentence_only=False)
                or _TAIL_MOTION_RE.search(tail)):
            failures.append(f"Beat 3 son {_BEAT3_TAIL_WORDS} kelimede hareket yok: '{tail}'")
    return not failures, failures


_BEAT3_TAIL_WORDS = 12
# Kuyrukta hareket sayılan ek fiiller (Beat 1 listesine bilinçli girmeyenler: "clouds rolling in" Beat 1'de
# durgun açılıştı, sonda ise hareket). K1 dry-run: "...as it moves parallel to the waterline" reddediliyordu.
_TAIL_MOTION_RE = re.compile(
    r"\b(?:mov(?:e|es|ing)|advanc(?:e|es|ing)|roll(?:s|ing)?|fall(?:s|ing)?|pour(?:s|ing)?|rac(?:e|es|ing)|"
    r"charg(?:e|es|ing)|spread(?:s|ing)?|ris(?:e|es|ing)|churn(?:s|ing)?|rock(?:s|ing)|careen(?:s|ing)?|"
    r"skid(?:s|ding)?|fly(?:ing)?|flies|rotat(?:e|es|ing)|thrash(?:es|ing)?|"
    # TUR 29: "throwing debris high into the air" hareket sayılmıyordu
    r"throw(?:s|ing|n)?|threw|toss(?:es|ed|ing)?|fling(?:s|ing)?|flung|"
    # TUR 27: kaçışla biten son hareket sayılır ("the four workers run back from the edge")
    r"run(?:s|ning)?|ran|flee(?:s|ing)?|fled|sprint(?:s|ing)?|dash(?:es|ing)?|retreat(?:s|ing)?|bolt(?:s|ing)?)\b",
    re.IGNORECASE)

# Simplifier uzunluğu (TUR 24): hedef 45-60 kelime (önce 25-45); kapı iki yana 5 kelime tolerans tanır.
SIMPLIFIER_MIN_WORDS, SIMPLIFIER_MAX_WORDS = 40, 65


# ── Cast sayı kapısı (2026-09-24) ──
# Yazıcıya DOMAIN_CAST_RANGES aralığı talimat olarak gidiyordu ama kontrol eden kapı yoktu
# (N14c ferry: "four crew members and about a dozen passengers" = 16, aralık 2-5).
# Sayı Beat 1'de bir kez söylenir; Beat 2/3 genelde "the workers" diye geri atıf yapar.
_CAST_NUM_WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen twenty".split())}
_CAST_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50}
_CAST_PERSON = (
    r"(?:people|persons?|deckhands?|crew\s+members?|crewmembers?|crewmen|crew|workers?|"
    r"dockworkers?|dockhands?|staff(?:\s+members?)?|passengers?|guests?|tourists?|officers?|"
    r"captains?|sailors?|technicians?|engineers?|riggers?|bystanders?|pedestrians?|beachgoers?|"
    r"spectators?|onlookers?|attendants?|lifeguards?|men|women|man|woman|swimmers?|surfers?|"
    r"stewards?|mechanics?|operators?|welders?|visitors?|holidaymakers?|sunbathers?|guards?|mariners?|"
    # TUR 10: "a jet ski with two riders" tanınmıyordu, kapı "hiç insan yok" diyordu
    r"riders?|drivers?|divers?|boaters?|skippers?|kayakers?|jet\s+skiers?|owners?|residents?|"
    r"shoppers?|commuters?|motorists?|cyclists?|rescuers?|firefighters?|paramedics?|pilots?|"
    r"waiters?|bartenders?|"
    # TUR 16: env-centric arka plan insanları
    r"watchers?|observers?|figures?|crowds?|"
    # TUR 24 K1 dry-run: "sending civilians scrambling" insan sayılmıyordu
    r"civilians?|locals?|families|children|evacuees?)"
)
_CAST_NUM = (
    r"(?:\d{1,3}|(?:twenty|thirty|forty|fifty)(?:[\s-](?:one|two|three|four|five|six|seven|eight|nine))?|"
    + "|".join(sorted(_CAST_NUM_WORDS, key=len, reverse=True))
    + r"|a\s+dozen|half\s+a\s+dozen|a\s+couple\s+of|a\s+pair\s+of|a\s+single|a\s+lone|a\s+solitary)"
)
_CAST_HEDGE = r"(?:about|approximately|around|roughly|some|nearly|almost)"
# Sayı ile kişi ismi arasında en fazla 2 niteleyici ("three dock workers"); bağlaç/edat varsa
# eşleşmez, böylece "two cars slide as workers" 2 kişi sayılmaz.
_CAST_MOD = r"(?:(?!(?:and|or|as|while|with|of|the|a|an|to|from|on|in|at|by|near|who|that|are|is)\b)[\w'-]+\s+){0,2}"
_CAST_RE = re.compile(
    rf"\b(?P<hedge>{_CAST_HEDGE}\s+)?(?P<num>{_CAST_NUM})\s+{_CAST_MOD}{_CAST_PERSON}\b(?!\s+of\b)", re.I)
_CAST_SUBSET_RE = re.compile(rf"\b{_CAST_NUM}\s+of\s+(?:the|them|these|those)\b", re.I)
_CAST_VAGUE_RE = re.compile(
    rf"\b(?:several|a\s+few|a\s+handful\s+of|a\s+group\s+of|a\s+crowd\s+of|dozens\s+of|many|numerous|"
    rf"multiple|various)\s+(?:[\w'-]+\s+){{0,2}}{_CAST_PERSON}\b", re.I)
_CAST_ANY_PERSON_RE = re.compile(rf"\b{_CAST_PERSON}\b", re.I)


def _cast_value(num: str) -> int:
    s = re.sub(r"\s+", " ", num.lower())
    if s.isdigit():
        return int(s)
    if s in _CAST_NUM_WORDS:
        return _CAST_NUM_WORDS[s]
    fixed = {"a dozen": 12, "half a dozen": 6, "a couple of": 2, "a pair of": 2,
             "a single": 1, "a lone": 1, "a solitary": 1}
    if s in fixed:
        return fixed[s]
    parts = re.split(r"[\s-]", s)
    return _CAST_TENS[parts[0]] + (_CAST_NUM_WORDS[parts[1]] if len(parts) > 1 else 0)


def _cast_counts(text: str) -> list[tuple[int, bool, str]]:
    """(sayı, hedge'li mi, eşleşen ifade) listesi; 'one of the deckhands' gibi alt kümeler hariç."""
    text = _CAST_SUBSET_RE.sub(" ", _BEAT_LABEL_RE.sub("", text or ""))
    return [(_cast_value(m["num"]), bool(m["hedge"]), m.group(0)) for m in _CAST_RE.finditer(text)]


def validate_cast_size(scenario: dict, domain_id: str, event: str = "", ship: str = "") -> tuple[bool, list[str]]:
    """Ekrandaki kişi sayısı DOMAIN_CAST_RANGES aralığında mı, beat'ler boyunca artmıyor mu?

    Env-centric domainlerde sayı serbest, 3 beat'te en az 1 insan ifadesi şart (TUR 16). Beat 1 toplamı aralıkta olmalı (hedge'li sayıda üstte
    %20 / en az 1, altta 1 tolerans). Belirsiz ifade, sayısız kişi veya hiç insan yoksa red.
    Beat 2/3'te Beat 1'den FAZLA kişi red; eşit/az (geri atıf, alt küme) kabul.
    """
    if domain_id in ENV_CENTRIC_DOMAINS:
        # Sayı serbest, ama en az 1 insan (arka plan ölçeği) şart (TUR 16)
        people = [p for k in ("visible_start", "physical_movement", "visible_consequence")
                  for p in _person_mentions(scenario.get(k, ""))]
        if len(people) < ENV_CENTRIC_MIN_PEOPLE:
            return False, [f"Cast: env-centric sahnede hiç insan yok (en az {ENV_CENTRIC_MIN_PEOPLE})"]
        return True, []
    if domain_id not in DOMAIN_CAST_RANGES:
        return True, []
    lo, hi = cast_range(domain_id, event, ship)   # olaya (TUR 27) veya gemiye (TUR 29) özel aralık varsa o
    beat1 = scenario.get("visible_start", "") or ""
    beat1_counts = _cast_counts(beat1)
    if not beat1_counts:
        if _CAST_VAGUE_RE.search(beat1):
            return False, [f"Cast: Beat 1'de belirsiz kişi ifadesi, sayı yok (aralık {lo}-{hi})"]
        if _CAST_ANY_PERSON_RE.search(beat1):
            return False, [f"Cast: Beat 1'de kişi var ama sayı yok (aralık {lo}-{hi})"]
        return False, [f"Cast: Beat 1'de tanınan sayılı kişi ifadesi yok (aralık {lo}-{hi})"]

    total = sum(n for n, _, _ in beat1_counts)
    hedged = any(h for _, h, _ in beat1_counts)
    up_tol = max(1, round(hi * 0.2)) if hedged else 0
    low_tol = 1 if hedged else 0
    phrases = [p for _, _, p in beat1_counts]
    failures = []
    if total > hi + up_tol:
        failures.append(f"Cast: {total} kişi, üst sınır {hi} aşıldı {phrases}")
    if total < lo - low_tol:
        failures.append(f"Cast: {total} kişi, alt sınır {lo} altında {phrases}")
    for label, key in (("Beat 2", "physical_movement"), ("Beat 3", "visible_consequence")):
        for n, _, phrase in _cast_counts(scenario.get(key, "")):
            if n > total:
                failures.append(f"Cast: {label}'de Beat 1'den fazla kişi ({phrase} > {total})")
    return not failures, failures


# ── Gemi ↔ ortam uyumu (2026-09-24, TUR 10) ──
def validate_ship_setting(scenario: dict, ship: str) -> tuple[bool, list[str]]:
    """Senaryo, atanan gemide olmayan bir mekân kuruyor mu? (tender botta havuz güvertesi gibi)

    Catalyst uyumsuz ortam/olayı zaten seçmez; bu kapı yazıcının domain rehberinden
    kendiliğinden eklediği mekânları yakalar.
    """
    terms = SHIP_INCOMPATIBLE.get(ship or "", {}).get("scenario_terms")
    if not terms:
        return True, []
    text = " ".join(scenario.get(k, "") or "" for k in
                    ("scenario_summary", "visible_start", "physical_movement", "visible_consequence"))
    hits = sorted({m.group(0).lower() for m in re.finditer(terms, text, re.IGNORECASE)})
    if hits:
        return False, [f"Gemi-ortam: '{ship}' ile uyumsuz mekân {hits}"]
    return True, []


# ── Özet ↔ beat tutarlılığı (2026-09-24, TUR 6) ──
# Faz 3: özet "beachgoers scramble for safety" diyor, 3 beat'te insan yok; simplifier özeti de
# okuduğu için insanlar Kie prompt'una taşındı. Kişi ismi gibi görünen nesne ifadeleri hariç.
_PERSON_FALSE_FRIENDS_RE = re.compile(
    r"\bguard\s*rails?\b|\bguardrails?\b|\blifeguard\s+(?:tower|stand|station|hut|chair|post)s?\b|\bman-made\b|"
    r"\bpassengers?\s+(?:car\s+)?(?:ferry|ferries|ship|ships|vessel|vessels|deck|decks|terminal|gangway|ramp|"
    r"lounge|area|seats?|cabins?|liner)\b|"
    r"\bcrew\s+(?:quarters|cabins?|deck|boat|tender|lift)\b",
    re.IGNORECASE,
)


def _person_mentions(text: str) -> list[str]:
    """Metindeki kişi isimleri; 'guard rail', 'Passenger Car Ferry' gibi nesne ifadeleri sayılmaz."""
    return [m.group(0) for m in _CAST_ANY_PERSON_RE.finditer(_PERSON_FALSE_FRIENDS_RE.sub(" ", text or ""))]


def validate_scenario_consistency(scenario: dict) -> tuple[bool, list[str]]:
    """Özet, 3 beat'te olmayan insanları sahneye sokuyor mu? (simplifier özeti de okur)"""
    summary_people = _person_mentions(scenario.get("scenario_summary", ""))
    beat_people = [p for k in ("visible_start", "physical_movement", "visible_consequence")
                   for p in _person_mentions(scenario.get(k, ""))]
    if summary_people and not beat_people:
        return False, [f"Özet beat'lerde olmayan insanlardan bahsediyor: {summary_people}"]
    return True, []


# ── Simplifier çıktı kapısı (2026-09-24, TUR 5) ──
# Senaryo kapıları senaryoya bakıyordu; simplifier çıktısı Kie'ye kontrolsüz gidiyordu.
# Faz 1 ölçümü (20 çıktı): Beat 3 %10, Beat 1 fiili düşmüş %15, kişi sayısı düşmüş %20.
def _verb_stem(word: str) -> str:
    w = word.lower()
    for suf in ("ing", "es", "ed", "s", "e"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


# G (TUR 9): ilk cümlede duygusal insan tepkisi. Kie "startling three workers"ı 4 sn donuk duran
# işçiler olarak çizdi; ilk cümle hareket + fiziksel etki taşımalı.
_REACTION_RE = re.compile(
    r"\b(?:startl(?:e|es|ed|ing)|alarm(?:ed|ing)|in alarm|shock(?:ed|ing)?|stun(?:s|ned|ning)|"
    r"frighten(?:s|ed|ing)?|surpris(?:e|es|ed|ing)|panic(?:s|ked|king)?|terrified|horrified)\b",
    re.IGNORECASE,
)

# Kişi ile fiil arasında en fazla 4 kelime; bağlaç varsa ayrı yan cümledir, eşleşmez (TUR 17).
_CLAUSE_GAP = r"(?:(?!(?:as|while|and|when|but|then|before|after)\b)[\w'-]+\s+){0,4}?"

# I (TUR 17): ilk cümlede durağan insan fiili. K1 dry-run #4 "three dockworkers ... stand near the yacht"
# = Video 2'deki 4 sn donuk işçiler. Kişi ismi + fiil birlikte aranır ("standing water" eşleşmez).
_STATIC_HUMAN_RE = re.compile(
    rf"\b{_CAST_PERSON}\s+{_CLAUSE_GAP}(?:stand(?:s|ing)?|stood|watch(?:es|ing|ed)?|look(?:s|ing|ed)?|"
    rf"star(?:e|es|ed|ing)|gaz(?:e|es|ed|ing)|paus(?:e|es|ed|ing)|hesitat(?:e|es|ed|ing)|"
    rf"wait(?:s|ed|ing)?|observ(?:e|es|ed|ing))\b",
    re.IGNORECASE,
)

# J (TUR 17): insanlara yeni zarar fiili. K1 dry-run #1: senaryo "setting three crew members into
# action", simplifier "sweeping three crew members" yaptı. Aynı kök senaryoda bir kişiye uygulanmış olmalı.
_HARM_VERB = (
    r"sweep(?:s|ing)?|swept|hurl(?:s|ed|ing)?|throw(?:s|ing|n)?|threw|toss(?:es|ed|ing)?|"
    r"knock(?:s|ed|ing)?|drag(?:s|ged|ging)?|wash(?:es|ed|ing)?|fling(?:s|ing)?|flung|"
    r"slam(?:s|med|ming)?|crush(?:es|ed|ing)?|pin(?:s|ned|ning)?|trap(?:s|ped|ping)?|"
    r"engulf(?:s|ed|ing)?|batter(?:s|ed|ing)?|toppl(?:e|es|ed|ing)"
)
# Kişi doğrudan nesne olmalı: arada edat varsa ("flinging chairs past beachgoers") zarar sandalyeye.
_OBJECT_GAP = (r"(?:(?!(?:as|while|and|when|but|then|before|after|past|toward|towards|at|near|into|onto|"
               r"over|around|beside|by|from|through|across|behind|in|on|to|of|with|along|under)\b)[\w'-]+\s+){0,4}?")
_HARM_ON_PERSON_RE = re.compile(rf"\b(?P<verb>{_HARM_VERB})\s+{_OBJECT_GAP}{_CAST_PERSON}\b", re.IGNORECASE)
_HARM_IRREGULAR = {"swept": "sweep", "threw": "throw", "thrown": "throw", "flung": "fling",
                   "slammed": "slam", "slamming": "slam", "pinned": "pin", "pinning": "pin",
                   "trapped": "trap", "trapping": "trap", "dragged": "drag", "dragging": "drag"}


def _harm_stems(text: str) -> dict[str, str]:
    """Metinde kişiye uygulanan zarar fiilleri: {kök: eşleşen ifade}."""
    out = {}
    for m in _HARM_ON_PERSON_RE.finditer(_PERSON_FALSE_FRIENDS_RE.sub(" ", text or "")):
        w = m["verb"].lower()
        out.setdefault(_HARM_IRREGULAR.get(w, _verb_stem(w)), m.group(0))
    return out


# ── Görünür tetik + fizik kapıları (TUR 24) ──
# Tersane "unexpected friction", marina "workers push against the docks", feribot farları yanık
# sürülen arabalar. Senaryo kapısı + simplifier çıktı kapısı (K, L) aynı regex'leri kullanır.
_INVISIBLE_CAUSE_RE = re.compile(
    # TUR 26: "unexpectedly" zarfı çıktı ("the cable snaps unexpectedly" tetiği görünür); "unexpected" sıfatı kalır
    r"\bfriction\b|\bunexpected\b|\binstabilit(?:y|ies)\b|\bfor\s+no\s+(?:apparent\s+)?reason\b|"
    r"\bmysterious(?:ly)?\b|\b(?:unseen|invisible)\s+(?:force|cause|pressure)s?\b|\bout\s+of\s+nowhere\b",
    re.IGNORECASE,
)
# TUR 25: "The cruise liner experiences a heavy roll" reddediliyordu; roll kendi olay havuzumuzdaki tetik
_TRIGGER_EXTRA_RE = re.compile(r"\b(?:heel(?:s|ed|ing)?|gives?\s+way|gave\s+way|given\s+way|giving\s+way|broke|tore|torn|"
                               r"roll(?:s|ed|ing)?|lurch(?:es|ed|ing)?|"
                               # TUR 28: side launch zorunlu ilk cümlesi "tips sideways off the quay edge"
                               r"tip(?:s|ped|ping)|drop(?:s|ped|ping)?)\b", re.IGNORECASE)
_TRIGGER_STOPWORDS = {"the", "a", "an", "and", "over", "onto", "into", "from", "with", "its", "their", "across",
                      "under", "hard", "suddenly", "loose", "down"}
_VESSEL_OBJECT = (r"(?:yachts?|boats?|hulls?|vessels?|ships?|catamarans?|ferr(?:y|ies)|liners?|powerboats?|"
                  r"sailboats?|jet\s+skis?|tenders?|docks?|pontoons?)")
_HAND_PUSH_RE = re.compile(
    rf"\b{_CAST_PERSON}\s+{_CLAUSE_GAP}(?:push(?:es|ed|ing)?|shov(?:e|es|ed|ing)|pull(?:s|ed|ing)?|"
    rf"hold(?:s|ing)?\s+back|held\s+back|heav(?:e|es|ed|ing))\s+(?:(?:against|on|at|back)\s+)?"
    rf"(?:the\s+|a\s+|an\s+)?(?:[\w-]+\s+){{0,3}}?{_VESSEL_OBJECT}\b(?!'s)",
    re.IGNORECASE,
)
_DRIVING_RE = re.compile(
    r"\bdriv(?:e|es|ing|en)\b(?!\s+(?:rain|spray|wind|sleet|snow|seas?)\b)|\bdrove\b|"
    r"\bheadlights?\s+(?:on|blazing|glaring|lit|shining|flashing)\b|\bhonk(?:s|ing)?\b",
    re.IGNORECASE,
)
_SIDE_LAUNCH_FLEE_RE = re.compile(
    r"\b(?:run(?:s|ning)?|ran|flee(?:s|ing)?|fled|scrambl(?:e|es|ing)|dash(?:es|ing)?|sprint(?:s|ing)?|"
    r"retreat(?:s|ing)?|rac(?:e|es|ing)|bolt(?:s|ing)?|stagger(?:s|ing)?|div(?:e|es|ing)|leap(?:s|ing)?|"
    r"jump(?:s|ing)?|back\s+away|backing\s+away)\b", re.IGNORECASE)
# TUR 28: side launch'ta "slipway" ve burun/kıç kameraya dönük düşüş yasak; ilk cümle yan düşüşü anlatır
_SIDE_LAUNCH_BANNED_RE = re.compile(r"\bslipways?\b|\b(?:bow|stern)[\s-]+first\b", re.IGNORECASE)
_SIDE_FALL_RE = re.compile(r"\b(?:sideways|broadside|long\s+side)\b", re.IGNORECASE)


def _side_launch_text_issues(first_part: str, full_text: str) -> list[str]:
    """Side launch metin kuralları: yasak kelimeler yok, ilk cümle yan düşüş (sideways/broadside/long side)."""
    issues = []
    banned = sorted({m.group(0).lower() for m in _SIDE_LAUNCH_BANNED_RE.finditer(full_text or "")})
    if banned:
        issues.append(f"yasak ifade {banned}")
    first = re.split(r"(?<=[.!?])\s+", _BEAT_LABEL_RE.sub("", first_part or "").strip(), maxsplit=1)[0]
    if not _SIDE_FALL_RE.search(first):
        issues.append("ilk cümle yan düşüşü anlatmıyor (sideways/broadside/long side yok)")
    return issues


_SLIPWAY_WATER_RE = re.compile(r"\bwater\b|\bsea\b|\bharbou?r\b|\briver\b|\bbasin\b|\bsplash", re.IGNORECASE)


def _physics_hits(text: str, domain_id: str) -> list[str]:
    """Metindeki fizik ihlalleri: insan gemiyi/iskeleyi elle itiyor, feribotta araba sürülüyor."""
    hits = [f"elle itme ('{m.group(0)}')" for m in _HAND_PUSH_RE.finditer(text or "")]
    if domain_id == "ferry_operations":
        hits += [f"araç sürülüyor ('{m.group(0)}')" for m in _DRIVING_RE.finditer(text or "")]
    return hits


def validate_visible_trigger(scenario: dict, domain_id: str = "") -> tuple[bool, list[str]]:
    """Kamerada görünen somut bir tetik var mı, görünmez/soyut sebep yok mu? (TUR 24)

    visible_trigger alanı dolu, aksiyon fiili içeriyor ve içerik kelimelerinden biri Beat 1-2'de geçiyor.
    Özet ve beat'lerde friction/unexpected/instability gibi görünmez sebepler reddedilir.
    """
    failures = []
    trigger = (scenario.get("visible_trigger") or "").strip()
    text = " ".join(scenario.get(k, "") or "" for k in
                    ("scenario_summary", "visible_start", "physical_movement", "visible_consequence"))
    invisible = sorted({m.group(0).lower() for m in _INVISIBLE_CAUSE_RE.finditer(f"{trigger} {text}")})
    if invisible:
        failures.append(f"Tetik: görünmez/soyut sebep {invisible}")
    if not trigger:
        failures.append("Tetik: visible_trigger boş")
        return False, failures
    # Çevre odaklı domainlerde tetik doğa olayının kendisi ("a tornado forms offshore"); fiil şartı gemi domainlerinde
    if (domain_id not in ENV_CENTRIC_DOMAINS
            and not (_action_words(trigger, first_sentence_only=False) or _TRIGGER_EXTRA_RE.search(trigger))):
        failures.append(f"Tetik: aksiyon fiili yok ('{trigger}')")
    beats12 = " ".join(scenario.get(k, "") or "" for k in ("visible_start", "physical_movement")).lower()
    words = [w for w in re.findall(r"[a-z-]+", trigger.lower()) if len(w) >= 4 and w not in _TRIGGER_STOPWORDS]
    if words and not any(_verb_stem(w) in beats12 for w in words):
        failures.append(f"Tetik Beat 1-2'de görünmüyor ('{trigger}')")
    return not failures, failures


def validate_scene_physics(scenario: dict, catalyst: dict) -> tuple[bool, list[str]]:
    """Sahne fiziği (TUR 24): elle gemi itme yok, feribotta sürüş yok, kızak sahnesi suya iner."""
    domain_id = catalyst.get("domain_id", "")
    text = " ".join(scenario.get(k, "") or "" for k in
                    ("scenario_summary", "visible_start", "physical_movement", "visible_consequence"))
    failures = [f"Fizik: {h}" for h in _physics_hits(text, domain_id)]
    if (domain_id == "shipyard_and_drydock_engineering"
            and catalyst.get("forced_environment") in ("Construction slipway", SIDE_LAUNCH_ENV)
            and not _SLIPWAY_WATER_RE.search(text)):
        failures.append("Fizik: kızak sahnesinde suya iniş yok (water/sea/basin)")
    if catalyst.get("forced_event") == SIDE_LAUNCH_EVENT:
        # TUR 27: Beat 3'te dalga karşı rıhtıma vurur ve insanlar kaçar (izlemekle kalmaz)
        b3 = scenario.get("visible_consequence", "") or ""
        if not (re.search(r"\bwaves?\b|\bwall\s+of\s+water\b|\bsurge\b", b3, re.I)
                and re.search(r"\b(?:quay|quayside|dock|pier|wharf)\b", b3, re.I)):
            failures.append("Side launch: Beat 3'te rıhtıma vuran dalga yok")
        if not _SIDE_LAUNCH_FLEE_RE.search(b3):
            failures.append("Side launch: Beat 3'te rıhtımdaki insanlar kaçmıyor")
        failures += [f"Side launch: {m}" for m in _side_launch_text_issues(
            scenario.get("visible_start", ""), " ".join(scenario.get(k, "") or "" for k in
                                                        ("scenario_summary", "visible_start", "physical_movement",
                                                         "visible_consequence")))]
    return not failures, failures


def _simplified_checks(prompt: str, scenario: dict, domain_id: str, ship: str = "",
                       event: str = "") -> list[tuple[str, str]]:
    """(log için Türkçe hata, simplifier retry'ına İngilizce düzeltme talimatı) listesi.

    ship: atanan gemi (catalyst['forced_ship']); verilmezse F kontrolü atlanır.
    """
    sentences = re.split(r"(?<=[.!?])\s+", _BEAT_LABEL_RE.sub("", prompt or "").strip())
    first, last = sentences[0], sentences[-1]
    if not first:
        return [("Simplifier: boş prompt", "Return a non-empty prompt.")]
    issues = []

    # A — Beat 3 devamı: son cümle senaryo Beat 3 kapısından geçmeli
    b3_ok, b3_fail = validate_beat3_ongoing_danger({"visible_consequence": last})
    if not b3_ok:
        issues.append((f"Simplifier son cümle: {b3_fail}",
                       "End the final sentence mid-action with the danger still unfolding (keep 'still'/'continues'/"
                       "'keeps' from the scenario); never end on the danger stopping or on people watching."))

    # B — kamera öznesiyle açılış
    if _CAMERA_SUBJECT_RE.search(first):
        issues.append(("Simplifier: kamera öznesiyle açılış",
                       "Start with the physical thing in danger as the subject; never make the camera, image, "
                       "scene or footage the subject."))

    # C — Beat 1 fiil sadakati: yazıcının bildirdiği fiil (kök eşleşmesi) ilk cümlede
    verb = (scenario.get("beat1_action_verb") or "").strip()
    if verb and " " not in verb:
        stem = _verb_stem(verb)
        if not any(_verb_stem(w) == stem for w in re.findall(r"[\w-]+", first)):
            issues.append((f"Simplifier: Beat 1 fiili '{verb}' ilk cümlede yok (zaman sıkışması)",
                           f"The first sentence must show the scenario's opening action with the verb '{verb}' "
                           "(any tense); do not pull the later escalation into the first sentence."))

    # E — sayı sadakati: gemi domainlerinde senaryodaki kişi sayısı aynen korunmalı
    if domain_id in DOMAIN_CAST_RANGES:
        scen_counts = _cast_counts(scenario.get("visible_start", ""))
        total = sum(n for n, _, _ in scen_counts)
        if total:
            phrases = " and ".join(p for _, _, p in scen_counts)
            per_sentence = [_cast_counts(s) for s in sentences]
            stated = next((c for c in per_sentence if c), [])
            stated_total = sum(n for n, _, _ in stated)
            later_over = [p for c in per_sentence for n, _, p in c if n > total]
            if not stated:
                issues.append((f"Simplifier: kişi sayısı düşmüş (senaryo: {phrases})",
                               f"Keep the exact head count from the scenario: '{phrases}'."))
            elif stated_total != total or later_over:
                issues.append((f"Simplifier: kişi sayısı değişmiş ({stated_total} ≠ {total}, senaryo: {phrases})",
                               f"Keep the exact head count from the scenario: '{phrases}'; do not add people."))

    # H — env-centric'te en az 1 insan (TUR 16): 8 gerçek env-centric çıktının 8'i insansızdı
    if domain_id in ENV_CENTRIC_DOMAINS and len(_person_mentions(prompt)) < ENV_CENTRIC_MIN_PEOPLE:
        issues.append(("Simplifier: insan yok (env-centric en az 1)",
                       "Keep at least one human from the scenario in the prompt as background scale "
                       "(e.g. rooftop watchers, sidewalk bystanders); never drop all people."))

    # G — ilk cümlede insan tepkisi yok (TUR 9)
    reaction = _REACTION_RE.search(first)
    if reaction:
        issues.append((f"Simplifier: ilk cümlede insan tepkisi ('{reaction.group(0)}')",
                       f"Remove '{reaction.group(0)}' from the first sentence; pair the opening action with a visible "
                       "physical effect on an object instead, and move people's reactions to a later sentence."))

    # I — ilk cümlede durağan insan fiili yok (TUR 17)
    static = _STATIC_HUMAN_RE.search(first)
    if static:
        issues.append((f"Simplifier: ilk cümlede durağan insan ('{static.group(0)}')",
                       f"In the first sentence people must be moving (bracing, scrambling, lunging), never "
                       f"'{static.group(0)}'; keep the same people and count, move any watching to a later sentence."))

    # J — insanlara senaryoda olmayan zarar fiili yok (TUR 17)
    scen_text = " ".join(scenario.get(k, "") or "" for k in
                         ("scenario_summary", "visible_start", "physical_movement", "visible_consequence"))
    scen_harms = _harm_stems(scen_text)
    for stem, phrase in _harm_stems(prompt).items():
        if stem not in scen_harms:
            issues.append((f"Simplifier: insanlara yeni zarar fiili ('{phrase}')",
                           f"Do not change what happens to people: '{phrase}' is not in the scenario. "
                           "Keep the scenario's own verbs for people."))

    # K — görünmez/soyut sebep yok (TUR 24): Tersane "skews sideways from unexpected friction"
    invisible = sorted({m.group(0).lower() for m in _INVISIBLE_CAUSE_RE.finditer(prompt or "")})
    if invisible:
        issues.append((f"Simplifier: görünmez sebep {invisible}",
                       f"Remove {invisible}; name the visible physical trigger from the scenario instead "
                       f"(e.g. '{scenario.get('visible_trigger') or 'the snapping line'}')."))

    # L — fizik (TUR 24): insan gemiyi/iskeleyi elle itmez, feribotta araba sürülmez
    physics = _physics_hits(prompt, domain_id)
    if physics:
        issues.append((f"Simplifier: fizik ihlali {physics}",
                       "People never push, pull or hold a vessel or dock by hand; cars on a ferry deck are parked "
                       "and driverless, headlights off, and only skid or slide. Rewrite those parts."))

    # N — side launch (TUR 28): "slipway"/bow-first/stern-first yok, ilk cümle yan düşüş
    if event == SIDE_LAUNCH_EVENT:
        sl = _side_launch_text_issues(prompt, prompt)
        if sl:
            issues.append((f"Simplifier: side launch {sl}",
                           "Never write 'slipway' (say 'side-launch berth at the quay edge') and never 'bow-first' or "
                           "'stern-first'. The first sentence must show the passenger car ferry, its entire long side "
                           "facing the camera, tipping sideways off the quay edge and dropping broadside into the water."))

    # M — uzunluk (TUR 24): hedef 45-60, kapı toleranslı
    n_words = len((prompt or "").split())
    if not SIMPLIFIER_MIN_WORDS <= n_words <= SIMPLIFIER_MAX_WORDS:
        issues.append((f"Simplifier: kelime sayısı {n_words} (hedef 45-60)",
                       f"Your prompt has {n_words} words; write 45 to 60 words, keeping the final outcome as its "
                       "own full sentence with the danger still moving."))

    # F — gemi adı (TUR 8): gemi domainlerinde atanan geminin tipi prompt'ta geçmeli;
    # "the vessel" tek başına Kie'ye kargo gemisi çizdiriyordu.
    if domain_id in DOMAIN_CAST_RANGES and ship and ship.lower() != "none":
        pattern = SHIP_NAME_PATTERNS.get(ship)
        if pattern is None:
            raise RuntimeError(f"SHIP_NAME_PATTERNS'ta '{ship}' yok — evren dışı gemi, config hatası.")
        if not re.search(pattern, prompt, re.IGNORECASE):
            issues.append((f"Simplifier: gemi adı yok (atanan: {ship})",
                           f"Name the vessel by its type ('the {ship.lower()}'); never call it only "
                           "'the vessel', 'the ship' or 'the boat'."))
    return issues


def validate_simplified_prompt(prompt: str, scenario: dict, domain_id: str, ship: str = "") -> tuple[bool, list[str]]:
    """Simplifier ham çıktısı (stil kilidi öncesi) Kie'ye gitmeye uygun mu?

    A: son cümle Beat 3 kapısından geçer (izleyerek bitiş dahil). B: kamera öznesiyle açılmaz.
    C: yazıcının bildirdiği Beat 1 fiili ilk cümlede. E: gemi domainlerinde kişi sayısı korunur.
    F: gemi domainlerinde atanan geminin tipi adıyla geçer (ship verilirse).
    G: ilk cümlede duygusal insan tepkisi (startled, alarmed, shocked...) yok.
    H: env-centric domainlerde en az 1 insan ifadesi var.
    I: ilk cümlede durağan insan (stand/watch/look...) yok. J: insanlara senaryoda olmayan zarar fiili yok.
    K: görünmez/soyut sebep (friction, unexpected...) yok. L: elle gemi itme, feribotta araç sürme yok.
    M: 40-65 kelime (hedef 45-60).
    """
    failures = [msg for msg, _ in _simplified_checks(prompt, scenario, domain_id, ship)]
    return not failures, failures


# Simplifier çıktı kapıları: harf → hata mesajı öneki. Testler ve README kapı tablosu bu kayda
# bağlıdır (tests/test_docs_sync.py); yeni kapı eklenince buraya ve README'ye eklenir.
SIMPLIFIER_GATES = {
    "A": "Simplifier son cümle",
    "B": "Simplifier: kamera",
    "C": "Simplifier: Beat 1 fiili",
    "E": "Simplifier: kişi sayısı",
    "F": "Simplifier: gemi adı",
    "G": "Simplifier: ilk cümlede insan tepkisi",
    "H": "Simplifier: insan yok",
    "I": "Simplifier: ilk cümlede durağan",
    "J": "Simplifier: insanlara yeni zarar",
    "K": "Simplifier: görünmez sebep",
    "L": "Simplifier: fizik ihlali",
    "M": "Simplifier: kelime sayısı",
    "N": "Simplifier: side launch",
}

# Güvenlik rewrite'ı riskli kelime Beat 1 fiilinin kendisiyse onu değiştirmek zorunda; C bu yüzden
# rewrite sonrası uygulanmaz (TUR 21). M de uygulanmaz (TUR 24): güvenlik rewrite'ı birkaç kelime
# kısaltabilir, uzunluk yüzünden hazır bir videoyu düşürmeyiz. Diğer kapıların hepsi uygulanır.
_REWRITE_SKIPPED_GATES = (SIMPLIFIER_GATES["C"], SIMPLIFIER_GATES["M"])


def make_story_validator(gate_context: dict | None):
    """Preflight/Kie rewrite'ından dönen hikaye için kapı fonksiyonu (TUR 21).

    gate_context: {"scenario", "domain_id", "ship"} (prompt_data["gate_context"]). Yoksa None.
    Dönen fonksiyon: hikaye -> [(Türkçe hata, İngilizce düzeltme talimatı), ...]; boş liste = geçti.
    """
    if not gate_context:
        return None
    scenario = gate_context.get("scenario") or {}
    domain_id = gate_context.get("domain_id", "")
    ship = gate_context.get("ship") or ""
    event = gate_context.get("event") or ""

    def validator(story: str) -> list[tuple[str, str]]:
        return [(m, h) for m, h in _simplified_checks(story, scenario, domain_id, ship, event)
                if not m.startswith(_REWRITE_SKIPPED_GATES)]
    return validator


class EventMismatchError(RuntimeError):
    """Menüden seçilen zorunlu olay, seçilen senaryoda veya Kie'ye gidecek hikayede yok (TUR 29). Kie çağrılmaz."""


# Olay metninden anahtar kök çıkarımı: bağlaç/edat ve olayı taşımayan dolgu kelimeleri sayılmaz
_EVENT_STOPWORDS = {
    "with", "from", "into", "onto", "over", "under", "their", "while", "during", "after", "before", "that",
    "this", "caused", "causing", "sends", "send", "sending", "making", "makes", "reaching", "reacting",
    "throws", "huge", "degrees", "edge", "loose",
}


def _event_stems(text: str) -> set[str]:
    """4+ harfli içerik kelimelerinin 4 harflik kökleri (snaps/snapping → snap, coastal/coastline → coas)."""
    return {_verb_stem(w)[:4] for w in re.findall(r"[a-z]+", (text or "").lower())
            if len(w) >= 4 and w not in _EVENT_STOPWORDS}


# Olay köklerinin anlamca eşdeğerleri (TUR 31, veri): "a sudden deluge turns the street into a river" sel
# olayını taşır ama "flood" kelimesi yok; kelime eşleşmesi onu reddediyordu. Metindeki eşanlamlı kök, olayın
# kökü sayılır. Eşik (2 kök) aynı kaldı: sadece "street" geçen bir yağmur hikâyesi hâlâ sel sayılmaz.
_EVENT_SYNONYMS = {
    "floo": {"delu", "torr", "gush", "inun", "subm", "swam"},        # flood: deluge, torrent, gushing, inundate...
    "torn": {"twis", "funn", "vort"},                                # tornado: twister, funnel, vortex
    "wave": {"swel", "brea"},                                        # wave: swell, breaker
    "snap": {"brea", "crac", "part", "seve"},                        # snaps: breaks, cracks, parts, severs
    "cabl": {"rope", "line", "wire", "haws"},                        # cable: rope, line, wire, hawser
    "moor": {"hawe", "haws", "rope"},                                # mooring line
    "stre": {"road", "aven", "boul", "inte"},                        # street: road, avenue, boulevard, intersection
    "gust": {"wind", "blas", "squa"},                                # gust: wind, blast, squall
    "rogu": {"gian", "mons", "towe", "mass"},                        # rogue wave: giant, monster, towering, massive
    # 15 Kas (3): ❄️ Donduran fırtına iç anahtarı "Storm's eye freezes the city" aynı kaldı, hikâye artık "blizzard"
    "stor": {"bliz"},                                                # storm: blizzard
}

# Kelime öbeği eşanlamlıları (Bahadır onayı, 30 Eyl): hortum hikâyeleri "touches down" ve "toward the shore"
# yazıyordu, olay adı kontrolü landfall/coastline arıyordu (kuru prova, iki hortum olayı %50).
_EVENT_PHRASE_SYNONYMS = {
    r"\btouch(?:es|ed|ing)?\s+down\b": "land",                          # touch down = landfall
    r"\bshores?\b": "coas",                                              # shore = coastline
    # inland/ashore: Bahadır onayı, 30 Eyl (hedefli provada "surges inland" yazan iniş hikâyesi kaldı)
    r"\binland\b": "land",                                               # inland = landfall
    r"\bashore\b": "land",                                               # ashore = landfall
    # 31 Ara (Bahadır onayı): hortum Hit kopyasının açılışı; rıhtımdan yola geçen hortum karaya vurmuştur
    r"\bcrossing from the quay onto the road\b": "land",
    # 2 Oca 2027 (4) (Bahadır onayı): baraj yıkılır açılışı; yarılmış baraj = "Dam wall bursts"
    r"\btorn-open, towering concrete dam\b": "burs",
}


def text_event_stems(text: str) -> set[str]:
    """Metnin olay kökleri: kendi kökleri + eşanlamlı kökler + kelime öbeği eşanlamlıları."""
    stems = _event_stems(text)
    stems |= {canon for canon, syns in _EVENT_SYNONYMS.items() if syns & stems}
    stems |= {canon for pat, canon in _EVENT_PHRASE_SYNONYMS.items() if re.search(pat, text or "", re.IGNORECASE)}
    return stems


def event_fidelity_issues(event: str, text: str, min_hits: int = 2) -> list[str]:
    """Menü olayı metinde görünüyor mu? Olayın anahtar köklerinden en az `min_hits` tanesi (olay daha az kök
    taşıyorsa hepsi) metinde geçmeli; eşanlamlı kökler (_EVENT_SYNONYMS) da sayılır. Boş liste = uyuşuyor.
    Yeni prompt kuralı değil: GPT'ye gitmez, sadece seçilen olayla videonun aynı olay olduğunu denetler."""
    if not event:
        return []
    key = _event_stems(event)
    text_stems = text_event_stems(text)
    found = key & text_stems
    need = min(min_hits, len(key))
    if len(found) >= need:
        return []
    return [f"Olay uyuşmuyor: menü olayı '{event}' metinde yok "
            f"(ortak kök {sorted(found) or 'yok'}, gereken {need}, olay kökleri {sorted(key)})"]


def scenario_text(scenario: dict) -> str:
    """Olay denetimi için senaryonun anlatı alanları tek metin."""
    return " ".join(scenario.get(k, "") or "" for k in
                    ("scenario_summary", "visible_trigger", "visible_start", "physical_movement", "visible_consequence"))


def scenario_gate_results(scenario: dict, catalyst: dict) -> dict[str, tuple[bool, list[str]]]:
    """Tüm senaryo kapıları tek yerde (üretim + dry-run aynı listeyi kullanır)."""
    return {
        "visibility": validate_silent_visibility(scenario),
        "high_action": validate_high_action(scenario),
        "beat3": validate_beat3_ongoing_danger(scenario),
        "cast": validate_cast_size(scenario, catalyst["domain_id"], catalyst.get("forced_event", ""),
                                   catalyst.get("forced_ship") or ""),
        "consistency": validate_scenario_consistency(scenario),
        "ship_setting": validate_ship_setting(scenario, catalyst["forced_ship"]),
        "trigger": validate_visible_trigger(scenario, catalyst["domain_id"]),
        "physics": validate_scene_physics(scenario, catalyst),
    }


def validate_high_action(scenario: dict) -> tuple[bool, list[str]]:
    """
    Aksiyon/Tehlike Yoğunluğu Kontrolü (Sakin/Statik Sahne Reddi).

    Kontroller:
      1. En az bir aktif tehlike/aksiyon kelimesi (collision, snap, flood, list,
         capsize, ...) var mı?
      2. Yoksa, sakin/rutin dile işaret eden anahtar kelimeler (driving, loading,
         waiting, routine, calm, ...) tespit edilip nedeni açıkça loglanır.
      3. Beat 1 (visible_start) durgun bir kurulum kalıbıyla mı başlıyor?
    """
    failures = []
    visible_start = scenario.get("visible_start", "")
    movement = scenario.get("physical_movement", "")
    consequence = scenario.get("visible_consequence", "")
    summary = scenario.get("scenario_summary", "")
    full_text = f"{visible_start} {movement} {consequence} {summary}".lower()

    matched_action = _action_keyword_hits(full_text)
    matched_static = [kw for kw in _STATIC_KEYWORDS if kw in full_text]

    if not matched_action:
        if matched_static:
            failures.append(
                f"Sakin/rutin dil tespit edildi, dengeleyecek aksiyon kelimesi yok: {matched_static}"
            )
        else:
            failures.append(
                "Aktif tehlike/aksiyon anahtar kelimesi bulunamadı — sahne çok sakin/statik olabilir"
            )

    if not (_declared_beat1_verb_ok(scenario) or _beat1_action_words(visible_start)):
        failures.append("Beat 1'de aksiyon fiili yok, tehlike başlamamış")

    matched_static_start = _static_start_hits(visible_start.lower())
    if matched_static_start:
        failures.append(f"Beat 1 durgun kurulumla başlıyor: {matched_static_start}")

    is_valid = len(failures) == 0
    return is_valid, failures


def score_scenario(scenario: dict) -> int:
    """Kapıdan GEÇEN bir senaryonun aksiyon yoğunluğunu puanlar (LLM çağrısı yok, kod tabanlı).

    Girdi: scenario dict (visible_start, physical_movement, visible_consequence,
           scenario_summary alanlarını içeren GPT-4o çıktısı).
    Çıktı: int (negatif olabilir, üst sınır yok). Yüksek skor = daha güçlü/anlık aksiyon.
    """
    movement = scenario.get("physical_movement", "")
    consequence = scenario.get("visible_consequence", "")
    summary = scenario.get("scenario_summary", "")
    visible_start = scenario.get("visible_start", "")
    full_text = f"{movement} {consequence} {summary}".lower()
    vstart_low = visible_start.lower().strip()

    score = 0
    score += len(_action_keyword_hits(full_text))

    if "already" in vstart_low:
        score += 3

    first_words = [w.strip(",.;:") for w in vstart_low.split()[:6]]
    if any(v in first_words for v in _STRONG_OPENING_VERBS):
        score += 2

    if "suddenly" in vstart_low:
        score += 1

    if _static_start_hits(vstart_low):
        score -= 5

    # Beat 3 hâlâ sürüyor (still/continues/keeps + hareketli fiil). Aksiyon
    # kelimeleri yukarıda full_text içinde zaten sayıldı, ayrıca puanlanmaz.
    if _beat3_ongoing_markers(consequence):
        score += 2

    return score


class NoValidScenarioError(RuntimeError):
    """5 senaryo denemesinin hiçbiri kalite kapısından geçemediğinde fırlatılır.

    attempts: [{"attempt", "failures", ...}] (TUR 25): Telegram'a kısa özet için yapısal liste.
    trace: generate_prompts ayrıntı kaydı (TUR 29, Telegram "🔍 Ayrıntı" ve Notion için).
    """

    def __init__(self, message: str, attempts: list[dict] | None = None, trace: dict | None = None):
        super().__init__(message)
        self.attempts = attempts or []
        self.trace = trace or {}

    def short_summary(self, max_reason: int = 90) -> str:
        """Deneme başına tek satır: '#1 Beat 3 son 12 kelimede hareket yok (+1)'. Liste yoksa mesajın başı."""
        if not self.attempts:
            return str(self)[:300]
        lines = [str(self).split(" Denemeler:")[0]]
        for i, a in enumerate(self.attempts, 1):
            fails = a.get("failures") or ["?"]
            reason = re.split(r":\s+'", fails[0], maxsplit=1)[0]   # alıntılanan metni at, kısa listeler kalır
            if len(reason) > max_reason:
                reason = reason[:max_reason - 1] + "…"
            extra = f" (+{len(fails) - 1})" if len(fails) > 1 else ""
            lines.append(f"#{a.get('attempt', i)} {reason}{extra}")
        return "\n".join(lines)


async def generate_prompts(config: dict) -> dict:
    """Prompt hattı seçici. config["prompt_pipeline"] ya da settings.PROMPT_PIPELINE:
    "creative" (TUR 31, varsayılan) = GPT-4o hikâyeyi kendisi yazar; "skeleton" (TUR 30) = iskelet hattı;
    "legacy" = eski yazıcı/simplifier/kapı hattı. Hiçbiri silinmedi."""
    if settings.IS_DRY_RUN:
        log.info("🧪 DRY-RUN: Doğukan standardında DeepMyster mock promptları üretiliyor...")
        return _dry_run_output()
    pipeline = (config.get("prompt_pipeline") or settings.PROMPT_PIPELINE or "creative").lower()
    if pipeline == "legacy":
        return await generate_legacy_prompts(config)
    if pipeline == "skeleton":
        return await generate_skeleton_prompts(config)
    if pipeline != "creative":
        raise ValueError(f"Bilinmeyen PROMPT_PIPELINE: {pipeline} (creative / skeleton / legacy)")
    return await generate_creative_prompts(config)


async def generate_creative_prompts(config: dict) -> dict:
    """17 Ara 2026 toplu düzeltme (madde 1): kod hikâyeli modlarda ✋ Onay'dan önce DOLU SAHNE kapısı
    (core/dolu_sahne.py). Kapıdan geçmeyen kombinasyon gönderilmez: aynı mod en fazla 20 kez yeniden kurulur (her
    kurulum yeni kombinasyon seçer; seçim zaten kapıdan geçmeyeni elemeye çalışır), bulunamazsa DoluSahneError ->
    Telegram "❌ Dolu sahne şartı sağlanamadı: <mod>". GPT'li normal hat (anahtarsız) kapı dışı: yeniden kurulum GPT
    çağırırdı."""
    import core.dolu_sahne as ds
    key = ds.view_key_of(config)
    if key is None:
        return await _generate_creative_prompts_once(config)
    problems: list[str] = []
    for attempt in range(1, ds.MAX_TRIES + 1):
        out = await _generate_creative_prompts_once(config)
        text = ((out.get("scenes") or [{}])[0]).get("prompt") or ""
        problems = ds.issues(text, key)
        if not problems:
            if attempt > 1:
                log.info(f"✅ Dolu sahne: {key} {attempt}. denemede geçti")
            return out
        log.warning(f"⚠️ Dolu sahne ({key}) {attempt}/{ds.MAX_TRIES}: " + "; ".join(problems))
    raise ds.DoluSahneError(key, problems)


async def _generate_creative_prompts_once(config: dict) -> dict:
    """Creative hattı (TUR 31): Python olay/gemi/yer/hava seçer, GPT-4o 40-60 kelimelik hikâyeyi yazar,
    iskeletle aynı kamera satırı ve stil eki eklenir. 5 aday, skor, simplifier, A-N kapıları yok."""
    from core.creative_pipeline import build_creative_scene

    used = list(config.get("used_combos", []))
    topics = list(config.get("recent_topics", []))
    history = list(dict.fromkeys(used + topics))
    # 21 Eki (Aşama 7): caption bağlamı (Paylaşımlar + son 20 üretilmiş caption). Okunamazsa boş bağlamla devam
    import core.caption as cap
    caption_warning = None
    posted, generated = [], []
    loader = config.get("caption_loader")
    if loader is not None:
        try:
            got = await asyncio.to_thread(loader)
            posted, generated = list(got.get("posted") or []), list(got.get("generated") or [])
        except Exception as e:   # noqa: BLE001 - caption geçmişi üretimi durdurmaz
            log.warning(f"⚠️ Caption geçmişi okunamadı, boş geçmişle devam: {e}")
            caption_warning = "⚠️ caption geçmişi Notion'dan okunamadı"
    caption_ctx = cap.build_context(posted, generated)
    hit_env = config.get("hit_env")
    if hit_env:   # 12 Kas: ⭐ Hit kalıbı (Telegram). Normal seçim, ortam zorlanır, hit çifti dışlanır; GPT yok
        import core.event_structure as es
        import core.hit_prompts as hp
        token = es.HIT_OVERRIDE.set(hp.override(config.get("event"), hit_env))
        try:
            scene = await build_creative_scene(config.get("domain") or None, config.get("event"), history, topics,
                                               hp.no_gpt, axes_loader=config.get("axes_loader"),
                                               caption_ctx=caption_ctx if loader is not None else None)
        finally:
            es.HIT_OVERRIDE.reset(token)
        scene = hp.apply(scene, hit_env)
    elif config.get("approach_env"):   # 12 Kas (3): ⭐ Hit kalıbı · Yaklaşma (Telegram). Ortam zorlanır; GPT yok
        import core.event_structure as es
        import core.hit_prompts as hp
        approach_env = config["approach_env"]
        token = es.HIT_OVERRIDE.set(hp.yaklasma_override(config.get("event"), approach_env))
        # 12 Kas (4): coğrafya geçmişi, seçimin zaten okuduğu Notion "Eksenler" kayıtlarından (ek okuma yok);
        # okunamadıysa/yükleyici yoksa süreç hafızası
        raw_loader, seen_records = config.get("axes_loader"), {}

        def capture_loader(dom):
            seen_records["records"] = raw_loader(dom)
            return seen_records["records"]
        try:
            scene = await build_creative_scene(config.get("domain") or None, config.get("event"), history, topics,
                                               hp.no_gpt, axes_loader=capture_loader if raw_loader else None,
                                               caption_ctx=caption_ctx if loader is not None else None)
        finally:
            es.HIT_OVERRIDE.reset(token)
        scene = hp.yaklasma_apply(scene, approach_env, history,
                                  geo_used=hp.yaklasma_geo_history(seen_records.get("records")))
    elif config.get("dalga24"):   # 12 Kas (5): ⭐ Hit kalıbı · 24 Eylül (dev dalga, Telegram). GPT yok, etiket yok
        import core.hit_prompts as hp
        raw_loader, seen_records = config.get("axes_loader"), {}

        def capture_loader(dom):
            seen_records["records"] = raw_loader(dom)
            return seen_records["records"]
        scene = await build_creative_scene(config.get("domain") or None, config.get("event"), history, topics,
                                           hp.no_gpt, axes_loader=capture_loader if raw_loader else None,
                                           caption_ctx=caption_ctx if loader is not None else None)
        if config.get("dalga24_geo") or config.get("mod_cam"):   # 1 Oca 2027: menüden seçilen coğrafya / kamera
            import core.dalga24_menu as dm
            scene = dm.apply(scene, history, records=seen_records.get("records"),
                             geo=config.get("dalga24_geo") or None, camera=config.get("mod_cam") or None)
        else:
            scene = hp.dalga24_apply(scene, history, geo_used=hp.dalga24_geo_history(seen_records.get("records")),
                                     surum=config.get(hp.DALGA24_SURUM_KEY),   # 1 Ara: v2 çeşitlilik (None = aktif)
                                     records=seen_records.get("records"))
    elif config.get("kul_yaklasma"):   # 12 Kas (6): ⭐ Hit kalıbı · Yaklaşma (kül bulutu, Telegram). GPT yok
        import core.hit_prompts as hp
        raw_loader, seen_records = config.get("axes_loader"), {}

        def capture_loader(dom):
            seen_records["records"] = raw_loader(dom)
            return seen_records["records"]
        scene = await build_creative_scene(config.get("domain") or None, config.get("event"), history, topics,
                                           hp.no_gpt, axes_loader=capture_loader if raw_loader else None,
                                           caption_ctx=caption_ctx if loader is not None else None)
        recs = seen_records.get("records")
        scene = hp.kul_apply(scene, history, geo_used=hp.kul_axes_history(recs, "cografya"),
                             vehicle_used=hp.kul_axes_history(recs, "arac"))
    elif config.get("orman_yaklasma"):   # 13 Kas: ⭐ Hit kalıbı · Yaklaşma (orman yangını, Telegram). GPT yok
        import core.hit_prompts as hp
        raw_loader, seen_records = config.get("axes_loader"), {}

        def capture_loader(dom):
            seen_records["records"] = raw_loader(dom)
            return seen_records["records"]
        scene = await build_creative_scene(config.get("domain") or None, config.get("event"), history, topics,
                                           hp.no_gpt, axes_loader=capture_loader if raw_loader else None,
                                           caption_ctx=caption_ctx if loader is not None else None)
        recs = seen_records.get("records")
        scene = hp.orman_apply(scene, history, geo_used=hp.orman_axes_history(recs, "cografya"),
                               vehicle_used=hp.orman_axes_history(recs, "arac"))
    elif config.get("heli_yaklasma"):   # 13 Kas: ⭐ Hit kalıbı · Yaklaşma (helikopter, Telegram). GPT yok
        import core.hit_prompts as hp
        raw_loader, seen_records = config.get("axes_loader"), {}

        def capture_loader(dom):
            seen_records["records"] = raw_loader(dom)
            return seen_records["records"]
        scene = await build_creative_scene(config.get("domain") or None, config.get("event"), history, topics,
                                           hp.no_gpt, axes_loader=capture_loader if raw_loader else None,
                                           caption_ctx=caption_ctx if loader is not None else None)
        recs = seen_records.get("records")
        scene = hp.heli_apply(scene, history, geo_used=hp.heli_axes_history(recs, "cografya"),
                              vehicle_used=hp.heli_axes_history(recs, "arac"))
    elif config.get("hortum_yaklasma"):   # 14 Kas: ⭐ Hit kalıbı · Yaklaşma (hortum karaya vurur, Telegram). GPT yok
        import core.hit_prompts as hp
        raw_loader, seen_records = config.get("axes_loader"), {}

        def capture_loader(dom):
            seen_records["records"] = raw_loader(dom)
            return seen_records["records"]
        scene = await build_creative_scene(config.get("domain") or None, config.get("event"), history, topics,
                                           hp.no_gpt, axes_loader=capture_loader if raw_loader else None,
                                           caption_ctx=caption_ctx if loader is not None else None)
        recs = seen_records.get("records")
        scene = hp.hortum_apply(scene, history, geo_used=hp.hortum_axes_history(recs, "cografya"),
                                vehicle_used=hp.hortum_axes_history(recs, "arac"))
    elif config.get("cadde_yaklasma"):   # 15 Kas: ⭐ Hit kalıbı · Yaklaşma (cadde, hortum sahil caddesi). GPT yok
        import core.event_structure as es
        import core.hit_prompts as hp
        raw_loader, seen_records = config.get("axes_loader"), {}

        def capture_loader(dom):
            seen_records["records"] = raw_loader(dom)
            return seen_records["records"]
        # cadde kilitli değil (normal yolda GPT yazar): bu üretimde normal sahne kod hikâyesiyle kurulur, GPT çağrılmaz
        token = es.CODE_STORY_FORCE.set(frozenset({config.get("event")}))
        try:
            scene = await build_creative_scene(config.get("domain") or None, config.get("event"), history, topics,
                                               hp.no_gpt, axes_loader=capture_loader if raw_loader else None,
                                               caption_ctx=caption_ctx if loader is not None else None)
        finally:
            es.CODE_STORY_FORCE.reset(token)
        recs = seen_records.get("records")
        scene = hp.cadde_apply(scene, history, geo_used=hp.cadde_axes_history(recs, "cografya"),
                               vehicle_used=hp.cadde_axes_history(recs, "arac"))
    elif config.get("kayitli"):   # 16 Ara (Aşama 6d): /kayitli ile seçilen prompt AYNEN (yeniden seçim yok)
        import core.kayitli as kayit
        scene = kayit.build_scene(config.get("kayitli"))
    elif config.get("hat2"):   # 16 Ara (Aşama 9): HAT 2 test modu (core/hat2.py). Hikâye koddan birebir, GPT yok
        import core.hat2 as h2
        if h2.mode_of(config.get("hat2")) is None:
            raise ValueError(f"Hat 2 modu geçersiz: {config.get('hat2')!r}")
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # 16 Ara (5): Notion "Eksenler" geçmişi (M/F/coğrafya/kamera tekrarı); okunamazsa süreç hafızası
            try:
                records = await asyncio.to_thread(raw_loader, h2.DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Hat 2 eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = h2.build_scene(config.get("hat2"), records, history_source=source,
                               geo=config.get("hat2_geo") or None,   # 16 Ara (5): coğrafya menüsü (None = 🎲)
                               camera=config.get("mod_cam") or None)   # kamera menüsü (None = 🎲)
    elif config.get("hat1"):   # 9 Ara: HAT 1 (Hit kopyası dondurma, core/hat1.py). Hit prompt'u birebir, GPT yok
        import core.hat1 as h1
        hmod = h1.mode_of(config.get("hat1"))
        if hmod is None:
            raise ValueError(f"Hat 1 modu geçersiz: {config.get('hat1')!r}")
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller sayılmaz); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, h1.MODES[hmod]["domain"])
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Hat 1 eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = h1.build_scene(hmod, records, history_source=source, geo=config.get(h1.GEO_KEY) or None,
                               camera=config.get(h1.CAMERA_KEY) or None)   # 16 Ara: kamera menüsü
    elif config.get("donma_firtina"):   # 15 Kas: ❄️ Donduran fırtına (yeni kategori, tek olay). GPT yok, normal hat yok
        import core.hit_prompts as hp
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, hp.DONMA_DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Donduran fırtına eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = hp.donma_build_scene(config.get("domain") or None, config.get("event") or hp.DONMA_EVENT, history,
                                     records, history_source=source)
    elif config.get("kasirga"):   # 15 Kas (4): 🌀 Kasırga (yeni kategori, tek olay). GPT yok, normal hat yok
        import core.hit_prompts as hp
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, hp.KASIRGA_DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Kasırga eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = hp.kasirga_build_scene(config.get("domain") or None, config.get("event") or hp.KASIRGA_EVENT,
                                       history, records, history_source=source,
                                       geo=config.get("kasirga_geo"),   # 21 Kas: coğrafya menüsü (None = 🎲)
                                       camera=config.get("mod_cam") or None)   # 16 Ara (2): kamera menüsü
    elif config.get("yer_yarilmasi"):   # 17 Kas: 🌍 Yer yarılması (yeni kategori, tek olay). GPT yok, normal hat yok
        import core.hit_prompts as hp
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, hp.YER_YARILMASI_DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Yer yarılması eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        if config.get(hp.YER_YARILMASI_SURUM_KEY) == "v4":   # v4 kalıbı duruyor (menüde yok)
            scene = hp.yer_yarilmasi_build_scene(config.get("domain") or None,
                                                 config.get("event") or hp.YER_YARILMASI_EVENT, history, records,
                                                 history_source=source)
        elif config.get(hp.YER_YARILMASI_SURUM_KEY) == "v5":   # 25 Kas v5 kalıbı duruyor (pasif, menüde yok)
            scene = hp.yer_yarilmasi_v5_build_scene(config.get("domain") or None,
                                                    config.get("event") or hp.YER_YARILMASI_EVENT, history, records,
                                                    history_source=source,
                                                    geo=config.get(hp.YER_YARILMASI_GEO_KEY) or None)
        elif hp.yer_yarilmasi_surum(config.get(hp.YER_YARILMASI_SURUM_KEY)) == "v9":   # 9 Ara (5e): v9 (aktif)
            import core.yy_v9 as y9
            scene = y9.build_scene(config.get("domain") or None, config.get("event") or hp.YER_YARILMASI_EVENT,
                                   records, history_source=source, geo=config.get(hp.YER_YARILMASI_GEO_KEY) or None,
                                   camera=config.get("mod_cam") or None)   # 16 Ara (2): kamera menüsü
        elif hp.yer_yarilmasi_surum(config.get(hp.YER_YARILMASI_SURUM_KEY)) == "v8":   # 3 Ara: v8 (9 Ara'dan beri config)
            scene = hp.yer_yarilmasi_v8_build_scene(config.get("domain") or None,
                                                    config.get("event") or hp.YER_YARILMASI_EVENT, history, records,
                                                    history_source=source,
                                                    geo=config.get(hp.YER_YARILMASI_GEO_KEY) or None)
        elif hp.yer_yarilmasi_surum(config.get(hp.YER_YARILMASI_SURUM_KEY)) == "v7":   # 1 Ara: v7 (3 Ara'dan beri pasif)
            scene = hp.yer_yarilmasi_v7_build_scene(config.get("domain") or None,
                                                    config.get("event") or hp.YER_YARILMASI_EVENT, history, records,
                                                    history_source=source,
                                                    geo=config.get(hp.YER_YARILMASI_GEO_KEY) or None)
        else:   # 26 Kas: v6 hit kopyası (1 Ara'dan beri pasif: "yer_yarilmasi_surum": "v6"); menü Y1-Y6 (None = 🎲)
            scene = hp.yer_yarilmasi_v6_build_scene(config.get("domain") or None,
                                                    config.get("event") or hp.YER_YARILMASI_EVENT, history, records,
                                                    history_source=source,
                                                    geo=config.get(hp.YER_YARILMASI_GEO_KEY) or None)
    elif config.get("baraj"):   # 27 Kas: 💧 Baraj (yeni kategori, tek olay). Hikâye koddan birebir, GPT yok, normal hat yok
        import core.hit_prompts as hp
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, hp.BARAJ_DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Baraj eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = hp.baraj_build_scene(config.get("domain") or None, config.get("event") or hp.BARAJ_EVENT, history,
                                     records, history_source=source,
                                     geo=config.get(hp.BARAJ_GEO_KEY) or None,   # menü B (None = 🎲)
                                     surum=config.get(hp.BARAJ_SURUM_KEY),   # 1 Ara: v3 (None = aktif)
                                     camera=config.get("mod_cam") or None)   # 2 Oca 2027 (4): kamera menüsü (v5)
    elif config.get("hit_kopya_ates"):   # 16 Kas: ⭐ Hit kopyası (ateş hortumu). Hit prompt'u birebir, GPT yok
        import core.hit_prompts as hp
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, hp.HIT_KOPYA_DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Hit kopyası eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = hp.hit_kopya_build_scene(config.get("domain") or None, config.get("event") or hp.FIRE_TORNADO,
                                         history, records, history_source=source,
                                         geo=config.get(hp.HIT_KOPYA_GEO_KEY) or None,   # 26 Kas v3: menü H
                                         surum=config.get(hp.HIT_KOPYA_ATES_SURUM_KEY))   # 1 Ara: v4 (None = aktif)
    elif config.get("hit_kopya_orman"):   # 20 Kas: ⭐ Hit kopyası (orman yangını) v2. Hit iskeleti, GPT yok
        import core.hit_prompts as hp
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, hp.HIT_KOPYA_ORMAN_DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Hit kopyası (orman) eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = hp.hit_kopya_orman_build_scene(config.get("domain") or None,
                                               config.get("event") or hp.HIT_KOPYA_ORMAN_EVENTS[0], history,
                                               records, history_source=source)
    elif config.get("hit_kopya_sel"):   # 21 Kas: ⭐ Hit kopyası (ani sel). 5 Kas hit iskeleti, GPT yok
        import core.hit_prompts as hp
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, hp.HIT_KOPYA_SEL_DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Hit kopyası (ani sel) eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = hp.hit_kopya_sel_build_scene(config.get("domain") or None,
                                             config.get("event") or hp.HIT_KOPYA_SEL_EVENTS[0], history,
                                             records, history_source=source, view=config.get("view") or None)
    elif config.get("hit_kopya_kul"):   # 24 Kas: ⭐ Hit kopyası (kül bulutu). 13 Eki hit iskeleti, GPT yok
        import core.hit_prompts as hp
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, hp.HIT_KOPYA_KUL_DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Hit kopyası (kül bulutu) eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = hp.hit_kopya_kul_build_scene(config.get("domain") or None,
                                             config.get("event") or hp.HIT_KOPYA_KUL_EVENTS[0], history,
                                             records, history_source=source,
                                             geo=config.get(hp.HIT_KOPYA_KUL_GEO_KEY) or None,
                                             surum=config.get(hp.HIT_KOPYA_KUL_SURUM_KEY))   # 1 Ara: v9 (None = aktif)
    elif config.get("hit_kopya_hortum"):   # 1 Ara: ⭐ Hit kopyası (hortum). 1 Kas hit prompt'u birebir, GPT yok
        import core.hit_prompts as hp
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, hp.HIT_KOPYA_HORTUM_DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Hit kopyası (hortum) eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = hp.hit_kopya_hortum_build_scene(config.get("domain") or None, config.get("event") or hp.es.LANDFALL,
                                                history, records, history_source=source,
                                                geo=config.get(hp.HIT_KOPYA_HORTUM_GEO_KEY) or None,
                                                surum=config.get(hp.HIT_KOPYA_HORTUM_SURUM_KEY))   # 3 Ara: v2 (None = aktif)
    elif config.get("kovalamaca"):   # 1 Ara (3): 🚓 Kovalamaca + Hortum (deneme). Hikâye koddan birebir, GPT yok
        import core.hit_prompts as hp
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, hp.KOVALAMACA_DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Kovalamaca eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = hp.kovalamaca_build_scene(config.get("domain") or None, config.get("event") or hp.KOVALAMACA_EVENT,
                                          history, records, history_source=source,
                                          geo=config.get(hp.KOVALAMACA_GEO_KEY) or None,
                                          surum=config.get(hp.KOVALAMACA_SURUM_KEY))   # 1 Ara (5): v2 (None = aktif)
    elif config.get("ates_tahliye"):   # 2 Ara (7): 🔥 Mahalle tahliyesi / 🚁 Helikopter tahliyesi. Kod hikâye, GPT yok
        import core.ates_tahliye as at
        kind = at.kind_of(config.get("ates_tahliye"))
        if kind is None:
            raise ValueError(f"ateş tahliye modu geçersiz: {config.get('ates_tahliye')!r}")
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller dahil); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, at.DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Ateş tahliye eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = at.build_scene(kind, records, history_source=source,
                               surum=config.get(at.SURUM_KEYS[kind]),   # 3 Ara (4) / 9 Ara (5b): eski sürüm config ile
                               geo=config.get("ates_tahliye_geo") or None,   # 2 Oca 2027: mahalle menüsü (None = 🎲)
                               camera=config.get("mod_cam") or None)
    elif config.get("yeni_kategori"):   # 8 Ara: 🆕 Yeni menüsü (6 kod hikâyeli mod). Hikâye koddan birebir, GPT yok
        import core.yeni_kategoriler as yk
        ymod = yk.mod_of(config.get("yeni_kategori"))
        if ymod is None:
            raise ValueError(f"yeni kategori modu geçersiz: {config.get('yeni_kategori')!r}")
        records, source, raw_loader = None, "yok", config.get("axes_loader")
        if raw_loader:   # Notion "Eksenler" geçmişi (iptaller sayılmaz); okunamazsa süreç hafızası, üretim durmaz
            try:
                records = await asyncio.to_thread(raw_loader, yk.DOMAIN)
                if records is not None and not isinstance(records, list):
                    raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
                source = "notion" if records is not None else "bellek"
            except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
                log.warning(f"⚠️ Yeni kategori eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
                records, source = None, "bellek"
        scene = yk.build_scene(ymod, records, history_source=source,
                               geo=config.get(yk.GEO_KEY) or None,   # menü G (None = 🎲)
                               camera=config.get("mod_cam") or None)   # 16 Ara (2): kamera menüsü
    else:
        import core.marina_v3 as mv
        scene = await build_creative_scene(config.get("domain") or None, config.get("event") or None, history,
                                           topics, _call_gpt, view=config.get("view") or None,
                                           axes_loader=config.get("axes_loader"),   # 21 Eki: Notion eksen geçmişi
                                           caption_ctx=caption_ctx if loader is not None else None,
                                           marina_scene=lambda: mv.scene_from_config(config))   # 2 Oca 2027
    domain, event, ship, story = scene["domain"], scene["event"], scene["ship"], scene["story"]
    # 21 Eki (Aşama 7): eski denizcilik odaklı metadata çağrısı (ayrı GPT çağrısı) kaldırıldı. Caption hikâye
    # çağrısının adaylarından (yapılandırılmış hat) ya da şablondan; Kie prompt'una girmez.
    st = scene.get("structure") or {}
    info = st.get("caption_info") or {"opening": scene.get("plain_story") or story, "people": None, "kadraj": None}
    candidates = st.get("caption_candidates")
    caption = cap.choose(event, info, candidates, caption_ctx, random.Random()) if event in cap.SHARE_CATEGORY \
        else None
    if caption is not None:
        caption["warning"] = caption_warning
    axes_json = scene.get("axes_json", "")
    if caption is not None and axes_json:
        try:
            data = json.loads(axes_json)
            data["caption"] = cap.meta(caption)
            axes_json = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        except ValueError:
            pass
    title = caption["title"] if caption else event
    return {
        "caption": caption, "caption_block": cap.block(caption) if caption else "",
        "caption_state": {"event": event, "info": info, "candidates": candidates, "ctx": caption_ctx,
                          "shown": [caption["title"]] if caption else [],
                          "tag_sets": [caption["hashtags"]] if caption else []},
        "youtube_title_raw": title,
        "scenes": [{"scene_number": 1, "prompt": scene["prompt"], "story": story,
                    "style_suffix": scene["style_suffix"], "duration": settings.DEFAULT_DURATION}],
        # Yapılandırılmış olaylarda Kie öncesi son denetimin spec'i (TUR 3: before_submit); diğerlerinde None
        "structure": scene.get("structure"),
        # 21 Eki (Aşama 7): YouTube verisi caption'dan (YouTube akışı kapalı; sadece veri)
        "youtube_title": f"{title} #Shorts",
        "youtube_description": (caption["description"] + (f"\n\n{caption['cta']}" if caption and caption["cta"] else ""))
                               if caption else "",
        "tags": [t.lstrip("#") for t in caption["hashtags"]] if caption else [],
        # Notion "Konu" tam hikâyeyi tutar: sonraki üretimde "bunlardan farklı yaz" listesi buradan gelir
        "scenario_summary": story,
        "combo_key": scene["combo_key"],
        "axes_json": axes_json,   # 21 Eki: Notion "Eksenler" (seçim anında yazılır; Aşama 7: caption meta dahil)
        "total_duration": settings.DEFAULT_DURATION,
        "animal": ship or "None", "talent": event, "category": domain,
        "beat1_action_verb": "",
        "gate_context": None,
        "scenario_text": story,
        "selection": {"domain_id": domain, "event": event, "environment": scene["spot"],
                      "ship": ship or "None", "camera": scene["trace"]["camera"],
                      # 27 Kas: 💧 Baraj, Notion üretim kaydı "Olay" Türkçe ad (iç anahtar aynı)
                      **({"notion_event": scene["notion_event"]} if scene.get("notion_event") else {})},
        "trace": scene["trace"],
    }


async def generate_skeleton_prompts(config: dict) -> dict:
    """İskelet hattı (TUR 30): olay başına kilitli hikaye + gpt-4o-mini boşluk doldurma + tek kamera satırı.
    Yazıcı sistem prompt'u, 5 aday, skor, simplifier ve A-N kapıları bu hatta çalışmaz."""
    from core.skeleton_pipeline import build_skeleton_scene, first_sentence

    history = list(dict.fromkeys(list(config.get("used_combos", [])) + list(config.get("recent_topics", []))))
    scene = await build_skeleton_scene(config.get("domain") or None, config.get("event") or None, history, _call_gpt)
    domain, event, ship, story = scene["domain"], scene["event"], scene["ship"], scene["story"]
    metadata = await _generate_metadata(
        {"vessel_class": ship or "None", "incident_type": event, "scenario_summary": story},
        {"domain_title": MARITIME_INSPIRATION_DOMAINS_TITLES.get(domain, domain)})
    return {
        "scenes": [{"scene_number": 1, "prompt": scene["prompt"], "story": story,
                    "style_suffix": scene["style_suffix"], "duration": settings.DEFAULT_DURATION}],
        "youtube_title": clean_youtube_title(metadata.get("youtube_title", "")),
        "youtube_description": metadata.get("youtube_description", ""),
        "tags": metadata.get("tags", []),
        "scenario_summary": first_sentence(story),
        "combo_key": scene["combo_key"],
        "total_duration": settings.DEFAULT_DURATION,
        "animal": ship or "None", "talent": event, "category": domain,
        "beat1_action_verb": "",
        # Rewrite sonrası A-N kapıları bu hatta yok (iskelet hikayesi); olay denetimi scenario_text ile yapılır
        "gate_context": None,
        "scenario_text": story,
        "selection": {"domain_id": domain, "event": event, "environment": scene["slots"]["spot"],
                      "ship": ship or "None", "camera": scene["trace"]["camera"]},
        "trace": scene["trace"],
    }


async def generate_legacy_prompts(config: dict) -> dict:
    """
    Eski hat (settings.PROMPT_PIPELINE="legacy"): Doğukan metodolojisinde yaratıcı serbestlikli prompt pipeline'ı.
    """
    used_combos = config.get("used_combos", [])
    recent_topics = config.get("recent_topics", [])
    combined_history = list(dict.fromkeys(used_combos + recent_topics))
    # Beat 1 fiil rotasyonu (TUR 17): Notion'daki son fiiller + bu koşudaki önceki adayların fiilleri
    recent_verbs = list(config.get("recent_verbs") or [])
    # Telegram /uret (bot.py): verilirse 5 senaryonun hepsi bu domain'den; kapılar/puan/dedup aynı
    domain = config.get("domain") or None
    event = config.get("event") or None   # Telegram olay menüsü: 5 senaryonun hepsi bu olayla

    # ── ADIM 1 & 2: Kombinasyon Seçimi ve GPT-4o Senaryo Üretimi (5 deneme, skorla en iyisi) ──
    max_scenario_attempts = 5
    max_dedup_attempts = 50
    accepted = []   # kapıdan geçenler: {scenario, catalyst, camera_archetype, combo_key, score}
    attempt_log = []  # HİÇBİRİ geçmezse hata mesajında kullanılacak
    # Ayrıntı kaydı (TUR 29): Telegram "🔍 Ayrıntı" + Notion gövdesi. Seçim mantığını değiştirmez.
    trace = {"domain": domain, "event": event, "candidates": [], "chosen": {}, "simplifier": []}

    for attempt in range(max_scenario_attempts):
        # Geçerli bir catalyst bul (used_combos'ta olmayan)
        for _ in range(max_dedup_attempts):
            catalyst = get_creative_catalyst(recent_history=combined_history, domain=domain, event=event)
            camera_archetype = choose_camera_archetype(catalyst["domain_id"], catalyst["forced_environment"])
            combo_key = f"{catalyst['domain_id']}|{catalyst['forced_ship'].lower()}|{catalyst['forced_event'].lower()}|{catalyst['forced_environment'].lower()}|{camera_archetype}"
            # Tekrarı serbest olay (TUR 27, side launch) 60 günlük dedup'a takılmaz
            if combo_key not in used_combos or catalyst["forced_event"] in REPEATABLE_EVENTS:
                break

        log.info(f"🧭 Denizcilik Alanı ({attempt+1}/{max_scenario_attempts}): [{catalyst['domain_id']}] {catalyst['domain_title']}")
        log.info(f"⚓ Seçilen Gemi: {catalyst['forced_ship']} | 🌊 Olay: {catalyst['forced_event']} | 🌍 Ortam: {catalyst['forced_environment']}")
        log.info(f"🎥 Kamera Arketipi: [{camera_archetype}]")

        catalyst["recent_verbs"] = list(dict.fromkeys(recent_verbs))
        raw_scenario = await _generate_scenario(catalyst, camera_archetype)
        verb = (raw_scenario.get("beat1_action_verb") or "").strip().lower()
        if verb:
            recent_verbs.insert(0, verb)
        gates = scenario_gate_results(raw_scenario, catalyst)
        is_valid = all(ok for ok, _ in gates.values())
        failures = [f for _, fs in gates.values() for f in fs]

        combined_history.append(combo_key)
        used_combos.append(combo_key)
        trace["candidates"].append({
            "n": attempt + 1, "domain_id": catalyst["domain_id"], "event": catalyst["forced_event"],
            "environment": catalyst["forced_environment"], "ship": catalyst["forced_ship"], "camera": camera_archetype,
            "summary": raw_scenario.get("scenario_summary", ""), "passed": is_valid, "failures": failures,
            "score": score_scenario(raw_scenario) if is_valid else None,
        })

        if is_valid:
            score = score_scenario(raw_scenario)
            accepted.append({
                "scenario": raw_scenario, "catalyst": catalyst,
                "camera_archetype": camera_archetype, "combo_key": combo_key,
                "score": score, "n": attempt + 1,
            })
            log.info(f"✅ Senaryo {attempt+1}/{max_scenario_attempts} kapıdan geçti (skor={score}): {raw_scenario.get('scenario_summary', '')}")
        else:
            attempt_log.append({"attempt": attempt + 1, "combo_key": combo_key, "failures": failures})
            log.warning(
                f"⚠️ Senaryo {attempt+1}/{max_scenario_attempts} reddedildi: {failures} "
                f"| Reddedilen senaryo: {raw_scenario.get('scenario_summary', '')}"
            )

    if not accepted:
        raise NoValidScenarioError(
            f"{max_scenario_attempts} senaryo denemesi kalite kapısından geçemedi. Bu tur video üretilmedi. "
            f"Denemeler: {json.dumps(attempt_log, ensure_ascii=False)}",
            attempts=attempt_log, trace=trace,
        )

    # ── ADIM 3: Seedance 2 Mini Doğukan Promptu (45–60 Kelime, TUR 24 — DEFAULT_DURATION Standardı) ──
    # Skor sırasıyla sadeleştirilir; simplifier çıktı kapısından ilk geçen senaryo kullanılır.
    log.info(f"✂️ Sahne Doğukan standardına sadeleştiriliyor (45–60 kelime {settings.DEFAULT_DURATION}s)...")
    ranked = rank_candidates(accepted)
    try:
        best, simplified, simplify_attempts = await simplify_with_gate(ranked, presorted=True)
    except NoValidScenarioError as e:
        trace["simplifier"] = e.attempts
        e.trace = trace
        raise
    scenario, catalyst, camera_archetype, combo_key = (
        best["scenario"], best["catalyst"], best["camera_archetype"], best["combo_key"]
    )
    trace["chosen"] = {
        "n": best["n"], "score": best["score"], "order": [c["n"] for c in ranked],
        "rule": ("olay ağırlığına göre rastgele sıra (EVENT_WEIGHTS), olay içinde skor sırası"
                 if EVENT_WEIGHTS.get(catalyst["domain_id"]) else "skor sırası (en yüksek önce)")
                + "; simplifier kapısından ilk geçen aday seçilir",
    }
    trace["simplifier"] = simplify_attempts
    log.info(
        f"🏆 Senaryo seçildi (skor={best['score']}, {len(accepted)}/{max_scenario_attempts} kapıdan geçti, "
        f"{len(simplify_attempts)} simplifier denemesi): {scenario.get('scenario_summary', '')}"
    )
    raw_prompt_text = simplified.get("prompt", "").strip()
    raw_word_count = len(raw_prompt_text.split())

    # ── Cerrahi Safety Sanitizer — SADECE GPT'nin özgür metnine uygulanır ──
    # Stil kilidi (STYLE_LOCK_SUFFIX) bizim elle yazdığımız, önceden denetlenmiş
    # sabit metindir; sanitizer'dan SONRA eklenir ki regex kuralları (örn. "cgi"
    # kelimesi) kilidin kendi dilini ("CGI-clean" gibi) yanlışlıkla bozmasın.
    from core.prompt_sanitizer import sanitize_prompt
    sanitized_raw, changes = sanitize_prompt(raw_prompt_text)
    if changes:
        raw_prompt_text = sanitized_raw
        log.info(f"   🛡️ Prompt sanitize edildi: {len(changes)} değişiklik")

    # ── Sabit Stil Kilidi — GPT ne yazarsa yazsın değişmez şekilde, sanitizer'dan SONRA eklenir ──
    prompt_text = apply_style_lock(raw_prompt_text, camera_archetype, catalyst)
    word_count = len(prompt_text.split())

    log.info(
        f"   → GPT prompt [{raw_word_count} kelime, Doğukan hedefi 45-60] + stil kilidi "
        f"→ Kie'ye giden nihai prompt [{word_count} kelime]: {prompt_text}"
    )

    simplified_scenes = [{
        "scene_number": 1,
        "prompt": prompt_text,
        # TUR 12: Kie retry'ında GPT sadece hikayeyi yeniden yazar, stil eki değişmeden eklenir
        "story": raw_prompt_text,
        "style_suffix": style_lock_suffix(camera_archetype, catalyst),
        "duration": settings.DEFAULT_DURATION,
    }]

    # ── ADIM 4: YouTube Metadata (Merak Odaklı, No-Spoiler) ──
    log.info("📺 YouTube metadata üretiliyor...")
    metadata = await _generate_metadata(scenario, catalyst)

    # ── Sonuç Birleştir ──
    clean_title = clean_youtube_title(metadata.get("youtube_title", "Massive Ocean Swell Hits Vessel Deck #Shorts"))
    vessel = scenario.get("vessel_class", catalyst['forced_ship'])
    incident = scenario.get("incident_type", catalyst['forced_event'])
    # combo_key zaten yukarıda belirlenmişti

    result = {
        "scenes": simplified_scenes,
        "youtube_title": clean_title,
        "youtube_description": metadata.get("youtube_description", ""),
        "tags": metadata.get("tags", ["DeepMyster", "Shorts", "Maritime", "CCTV", "CruiseShip", "Ferry", "RoughSeas"]),
        "scenario_summary": scenario.get("scenario_summary", ""),
        "combo_key": combo_key,
        "total_duration": settings.DEFAULT_DURATION,
        "animal": vessel,
        "talent": incident,
        "category": catalyst["domain_id"],
        "beat1_action_verb": scenario.get("beat1_action_verb", ""),
        # Rewrite sonrası aynı kapılar için bağlam (TUR 21, make_story_validator)
        "gate_context": {"scenario": scenario, "domain_id": catalyst["domain_id"],
                         "ship": catalyst.get("forced_ship") or "", "event": catalyst.get("forced_event") or ""},
        # Seçilen adayın kimliği (TUR 29): meta.json, Notion, Telegram ayrıntısı
        "selection": {"domain_id": catalyst["domain_id"], "event": catalyst.get("forced_event") or "",
                      "environment": catalyst.get("forced_environment") or "", "ship": catalyst.get("forced_ship") or "",
                      "camera": camera_archetype},
        "trace": trace,
    }

    log.info(f"✅ DeepMyster Pipeline hazır: \"{result['youtube_title']}\" ({settings.DEFAULT_DURATION}s tek kesintisiz çekim)")
    return result


async def _generate_scenario(catalyst: dict, camera_archetype: str) -> dict:
    """Katman 2: GPT-4o'ya yaratıcı yönetmenlik rolü vererek özgün denizcilik senaryosu ürettir."""
    duration = settings.DEFAULT_DURATION
    early, late = compute_duration_breakpoints(duration)
    history_text = "\n".join(f"- {h}" for h in catalyst.get("recent_history", [])[-15:]) if catalyst.get("recent_history") else "None (First run)"
    library = catalyst.get("existing_library_reference") or []
    event_guidance = EVENT_GUIDANCE.get(catalyst.get("forced_event") or "")
    if event_guidance:   # TUR 28: side launch'a "slipway" sızmasın
        library = [s for s in library if "slipway" not in s.lower()]
    library_text = "\n".join(f"🔸 {s}" for s in library)
    archetype = CAMERA_ARCHETYPES.get(camera_archetype, CAMERA_ARCHETYPES["fixed_cctv"])
    # Env-centric'te gemi küpeştesinden çekim önerilmez (TUR 10)
    guidance = archetype["gpt_guidance"]
    if catalyst.get("domain_id") in ENV_CENTRIC_DOMAINS:
        guidance = archetype.get("gpt_guidance_env", guidance)

    # Domain'in "camera_styles" örnekleri hep sabit CCTV tonunda — atanan arketip
    # CCTV değilse çelişki yaratmaması için bu satırı atlıyoruz.
    camera_styles_line = (
        f"RECOMMENDED CAMERA STYLES: {', '.join(catalyst['camera_styles'])}\n"
        if camera_archetype == "fixed_cctv" else ""
    )

    # Kıyafet kuralı domain'e göre (TUR 20): env-centric'e car-deck/pool-deck/boat owner metni gidiyordu
    # (TUR 14'te stil kilidi düzeltilmişti, yazıcı mesajı kalmıştı).
    if catalyst.get("domain_id") in ENV_CENTRIC_DOMAINS:
        clothing_rule = (
            "Dress bystanders, residents, pedestrians, and beachgoers in ordinary civilian clothing suited to the "
            "setting and weather — never hi-vis PPE on civilians; emergency responders (firefighters, police, "
            "lifeguards, paramedics) wear their standard service uniforms; never white hazmat/astronaut suits."
        )
        if (catalyst.get("forced_ship") or "None") != "None":
            clothing_rule += " Marina and dock workers wear high-visibility orange or yellow PPE."
    else:
        clothing_rule = (
            "Dress crew/staff in authentic high-visibility orange, red, or yellow PPE, wetsuits, or coveralls — never "
            "white hazmat/astronaut suits. Dress passengers, boat owners, guests, and vehicle drivers/occupants in "
            "ordinary civilian clothing appropriate to the setting (swimwear/resort wear for pool/deck scenes, casual "
            "clothing for car-deck scenes, yacht-casual for marina scenes) — never hi-vis PPE on civilians."
        )

    # Beat 1 fiil rotasyonu (TUR 17): "lurches" üst üste geliyordu ve Kie'de görsele dönmüyordu
    recent_verbs = [v for v in (catalyst.get("recent_verbs") or []) if v][:10]
    verbs_line = (
        f"RECENTLY USED OPENING VERBS (choose a different beat1_action_verb; prefer verbs with large, "
        f"clearly visible displacement): {', '.join(recent_verbs)}\n"
        if recent_verbs else ""
    )

    # chase_pov testte tek-tekne fırtına sahnesine düşüyordu — bu kural olmadan
    # GPT "kovalama" kavramını göz ardı edip sadece kendi teknesini anlatıyordu.
    chase_pov_directive = (
        "\n8. MANDATORY FOR CHASE POV: Include TWO distinct vessels — the "
        "observer vessel the camera films from, and a second, clearly separate "
        "vessel actively in crisis that remains visible throughout the shot. "
        "This is NOT a single-vessel storm scene. If a natural two-vessel setup "
        "doesn't fit this domain, pick a different incident within the same "
        "domain rather than defaulting to a single vessel."
        if camera_archetype == "chase_pov" else ""
    )

    # Sahne fiziği + görünür gövde tarifi (TUR 24): stil ekindeki kuralların aynısı yazıcıya da gider
    ship_visual = SHIP_VISUALS.get(catalyst.get("forced_ship") or "")
    physics = scene_physics_rules(catalyst.get("domain_id", ""), catalyst.get("forced_ship") or "",
                                  catalyst.get("forced_environment") or "")
    physics_line = f"SCENE PHYSICS (MANDATORY): {' '.join(physics)}\n" if physics else ""
    beat_plan = EVENT_BEAT_PLANS.get(catalyst.get("forced_event") or "")
    if beat_plan:
        physics_line += f"BEAT PLAN (MANDATORY): {beat_plan}\n"

    user_message = f"""You are directing a new {duration}-second continuous raw documentary scene for DeepMyster.

MANDATORY ASSIGNMENT: You MUST base your scenario exactly on this combination:
- Vessel Type: {catalyst['forced_ship']}{f' ({ship_visual})' if ship_visual else ''}
- Event/Incident: {catalyst['forced_event']}
- Environment: {catalyst['forced_environment']}
Do not deviate from these core elements. The Event/Incident is the visible physical trigger: show it on camera.
{physics_line}
CAMERA PERSPECTIVE FOR THIS SCENE (MANDATORY): {guidance}

EXPLORATION DOMAIN: {catalyst['domain_title']}
DOMAIN INSPIRATION & GUIDANCE: {event_guidance[0] if event_guidance else catalyst['guidance']}
EXAMPLE ELEMENTS FOR INSPIRATION: {', '.join(event_guidance[1] if event_guidance else catalyst['example_elements'])}
{camera_styles_line}
DEEPMYSTER BRAND UNIVERSE & EXISTING REFERENCE SAMPLES (FOR INSPIRATION & TONE):
{library_text}

RECENT PRODUCTION HISTORY (DO NOT REPEAT THESE RECENT CONCEPTS):
{history_text}
{verbs_line}
CREATIVE DIRECTIVE:
1. Use the brand library samples above to understand our tone, but DO NOT copy or mechanically re-skin them.
2. Use EXACTLY the assigned Vessel Type above. DeepMyster's vessel universe is limited to: {', '.join(VESSEL_UNIVERSE)}. If the Vessel Type is 'None', show no vessel at all. The physical crisis must be within or inspired by the '{catalyst['domain_title']}' domain.
3. The crisis must be completely visible and intuitive on a silent screen within 2-3 seconds.
4. Structure the {duration}-second single continuous take: visible start (0-{early}s) -> physical escalation & contextual crew/mechanical response ({early}-{late}s) -> concrete physical state change at {duration}s.
5. Keep human presence natural and context-appropriate. No cartoonish shoehorned actions.
6. The scene must show CONSTANT HIGH ACTION — something actively breaking, colliding, flooding, swinging, or in danger in real time. Never calm, static, or purely observational.
7. {clothing_rule} Depict raw, natural weather and lighting — never glossy, CGI-clean, or cinematic, Hollywood-polished.{chase_pov_directive}"""

    system_prompt = build_scenario_writer_system(duration, catalyst.get("domain_id", ""), catalyst.get("forced_event", ""),
                                                 catalyst.get("forced_ship") or "")
    result = await _call_gpt(system_prompt, user_message, temperature=0.85)

    # Savunma katmanı: GPT alan içine "BEAT 1:" gibi etiket sızdırırsa temizle
    for field in ("visible_start", "physical_movement", "visible_consequence"):
        if isinstance(result.get(field), str):
            result[field] = _BEAT_LABEL_RE.sub("", result[field]).strip()

    # Geriye dönük uyumluluk alanları
    if "scene_description" not in result:
        result["scene_description"] = (
            f"From {result.get('observer_camera', 'fixed CCTV')}, {result.get('visible_start', '')} "
            f"leads to {result.get('physical_movement', '')}, finally {result.get('visible_consequence', '')}."
        )

    return result


async def _simplify_prompt(scenario: dict, catalyst: dict, feedback: list[str] | None = None) -> dict:
    """Katman 3: Senaryoyu Seedance 2 Mini için 45–60 kelimelik yüksek sinyalli prompt'a çevir.

    feedback: önceki denemenin çıktı kapısında kaldığı noktalar (İngilizce düzeltme talimatları).
    GPT boş dönerse {"prompt": ""} döner; yedek prompt yok, kapı bunu başarısız deneme sayar.
    """
    duration = settings.DEFAULT_DURATION
    early, late = compute_duration_breakpoints(duration)
    user_message = f"""Convert this realistic maritime incident into a 45–60 word Seedance 2 Mini prompt following the Doğukan methodology:

VESSEL CLASS: {scenario.get('vessel_class', 'Vessel')}
INCIDENT: {scenario.get('incident_type', 'Physical Emergency')}
SUMMARY: {scenario.get('scenario_summary', '')}
VISIBLE START (0-{early}s): {scenario.get('visible_start', '')}
VISIBLE TRIGGER: {scenario.get('visible_trigger', '')}
PHYSICAL MOVEMENT ({early}-{late}s): {scenario.get('physical_movement', '')}
FINAL OUTCOME ({duration}s): {scenario.get('visible_consequence', '')}

REQUIREMENTS:
- 45 to 60 words. The final outcome gets its own full sentence (at least 12 words) with the danger still moving.
- Single unbroken {duration}-second continuous shot.
- STRICT CHRONOLOGICAL FLOW: Start -> STRONG VISIBLE PHYSICAL MOVEMENT -> Final Outcome.
- STRONG VISIBLE ACTION: You MUST include at least one aggressive, highly visible physical action (e.g. swings, veers, slams, pitches, slides). Passive verbs (like 'approaches') are NOT enough.
- STRICT INVENTORY: Do NOT add new elements, people, vessels, or objects not explicitly detailed above. 
- Do NOT include any camera, POV, lighting, or shot-type description (e.g., no "From the escort boat", no "CCTV", no "lens").
- Preserve PPE colors and raw weather details from the scenario exactly — never white hazmat suits, never glossy/CGI-clean water or ice.
- Keep the visible trigger on camera; never write friction, 'an unexpected force' or any unseen cause. People never push or hold a vessel or dock by hand."""

    if feedback:
        user_message += "\n\nYOUR PREVIOUS ATTEMPT WAS REJECTED. Fix these points:\n" + "\n".join(
            f"- {f}" for f in feedback
        )

    system_prompt = build_prompt_simplifier_system(duration, catalyst.get("domain_id", ""))
    result = await _call_gpt(system_prompt, user_message, temperature=0.75)

    # Eski yedek prompt kaldırıldı (2026-09-24): env-centric'te "On a rolling None in rough
    # seas" üretiyor, varsayılanı Beat 3 kara listesindeki "settling" idi.
    if not result.get("prompt"):
        result = {**result, "prompt": ""}
    return result


SIMPLIFIER_MAX_RETRIES = 2


def rank_candidates(candidates: list[dict]) -> list[dict]:
    """Simplifier sırası (TUR 28). Ağırlıklı domainde olay grupları EVENT_WEIGHTS'e göre ağırlıklı rastgele
    sıralanır, grup içinde skor sırası. Skor tek başına belirleseydi side launch ('tips' güçlü açılış fiili
    değil, skor 4-5) vinç adayına (skor 8) yeniliyordu. Ağırlıksız domainde sadece skor sırası."""
    by_score = sorted(candidates, key=lambda c: c["score"], reverse=True)
    domain = next((c["catalyst"].get("domain_id") for c in candidates), "")
    weights = EVENT_WEIGHTS.get(domain)
    if not weights:
        return by_score
    groups = {}
    for c in by_score:
        groups.setdefault(c["catalyst"].get("forced_event", ""), []).append(c)
    order, remaining = [], list(groups)
    while remaining:
        ev = random.choices(remaining, weights=[weights.get(e, 1) for e in remaining], k=1)[0]
        remaining.remove(ev)
        order += groups[ev]
    return order


async def simplify_with_gate(candidates: list[dict], presorted: bool = False) -> tuple[dict, dict, list[dict]]:
    """Kabul edilmiş senaryoları skor sırasıyla sadeleştirir; çıktı kapısından ilk geçeni döndürür.

    Her senaryo için 1 + SIMPLIFIER_MAX_RETRIES deneme (retry'da GPT'ye neden kaldığı söylenir),
    sonra sıradaki senaryo. Hiçbiri geçmezse NoValidScenarioError (sessiz fallback yok).
    candidates: {"scenario", "catalyst", "score", ...} sözlükleri.
    Dönüş: (seçilen aday, simplifier sonucu, deneme kaydı).
    """
    attempts = []
    for cand in (candidates if presorted else sorted(candidates, key=lambda c: c["score"], reverse=True)):
        scenario, catalyst = cand["scenario"], cand["catalyst"]
        feedback = None
        for attempt in range(1 + SIMPLIFIER_MAX_RETRIES):
            simplified = await _simplify_prompt(scenario, catalyst, feedback)
            issues = _simplified_checks(simplified.get("prompt", ""), scenario, catalyst.get("domain_id", ""),
                                        catalyst.get("forced_ship") or "", catalyst.get("forced_event") or "")
            attempts.append({
                "n": cand.get("n"), "summary": scenario.get("scenario_summary", ""), "attempt": attempt + 1,
                "prompt": simplified.get("prompt", ""), "failures": [m for m, _ in issues],
            })
            if not issues:
                return cand, simplified, attempts
            log.warning(f"⚠️ Simplifier çıktısı kapıdan geçmedi (deneme {attempt + 1}): {[m for m, _ in issues]}")
            feedback = [hint for _, hint in issues]
    raise NoValidScenarioError(
        f"Hiçbir senaryonun simplifier çıktısı kapıdan geçmedi. "
        f"Denemeler: {json.dumps(attempts, ensure_ascii=False)}",
        attempts=attempts,
    )


async def _generate_metadata(scenario: dict, catalyst: dict) -> dict:
    """YouTube title, description, tags üret — merak odaklı ve no-spoiler."""
    user_message = f"""Create YouTube Shorts metadata for this maritime incident (NO SPOILERS IN TITLE):

VESSEL: {scenario.get('vessel_class', 'Vessel')}
INCIDENT: {scenario.get('incident_type', 'Emergency')}
SCENARIO SUMMARY: {scenario.get('scenario_summary', '')}
DOMAIN: {catalyst.get('domain_title', 'Maritime Operations')}

STRICT RULE: The title MUST highlight the immediate physical crisis and danger, NEVER revealing the ending or resolution! Max 55 characters."""

    result = await _call_gpt(YOUTUBE_METADATA_SYSTEM, user_message, temperature=0.8)

    raw_title = result.get("youtube_title", "")
    result["youtube_title"] = clean_youtube_title(raw_title)

    # 21 Eki (Aşama 7): zorla eklenen "Maritime / CCTV / Ocean / RoughSeas" etiketleri kaldırıldı (eski hatlar)
    result["tags"] = [t for t in result.get("tags", []) if str(t).lower() not in
                      ("maritime", "cctv", "ocean", "roughseas")]

    return result


def _dry_run_output() -> dict:
    """DRY-RUN modunda 45-60 kelimelik 12s DeepMyster standardı mock çıktısı."""
    return {
        "scenes": [
            {
                "scene_number": 1,
                "prompt": "A heavy wash surges over the stern ramp of a passenger car ferry, flooding the open vehicle deck as two deckhands in orange hi-vis coveralls grab the railing. Seawater keeps sweeping between the parked cars. Fixed car deck CCTV camera, raw overcast daylight.",
                "duration": settings.DEFAULT_DURATION,
            }
        ],
        "youtube_title": "⚠️ Storm Wash Floods Ferry Car Deck #Shorts",
        "youtube_description": "Car deck CCTV captures a storm wash flooding the open vehicle deck of a passenger car ferry. #DeepMyster #Shorts #Maritime #CCTV #RoughSeas",
        "tags": ["DeepMyster", "Shorts", "Maritime", "CCTV", "Ferry", "CarDeck", "RoughSeas", "Ocean"],
        "scenario_summary": "A storm wash floods the open vehicle deck of a passenger car ferry and keeps sweeping between the parked cars.",
        "combo_key": "ferry_operations|passenger car ferry|water flooding open vehicle deck|open vehicle deck|fixed_cctv",
        "total_duration": settings.DEFAULT_DURATION,
        "animal": "Passenger Car Ferry",
        "talent": "Water flooding open vehicle deck",
        "category": "ferry_operations",
    }
