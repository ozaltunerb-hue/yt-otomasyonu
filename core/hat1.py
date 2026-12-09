"""HAT 1: Hit kopyası dondurma (9 Ara 2026, Bahadır).

Hiti olan her kategorinin ⭐ Hit kopyası modu hit'in Kie prompt'uyla cümle cümle birebir. Değişebilen yalnız:
  (a) coğrafya/setting yuvası ({geo}; dev dalgada {geo} + {shops}),
  (b) TEK bir beat yuvası ({beat}; orta ya da final, hit'te hangisi daha zayıfsa).
Beat havuzunda yalnız kanıtlanmış parçalar aktif: hit'in kendi beat'i + 8 ve üstü puan almış paylaşılmış videolarda
geçen beat'ler. Hiç kanıtlı beat güvenlik kapısından geçemiyorsa (yasak fiil / patlama) en az riskli aday "koruma"
olarak aktif kalır (proven_axes.py yetersizlik koruması emsali). Diğerleri pasif: raporda "Hat 2 adayı".
Hit'teki takip eden kamera ifadeleri ("always in frame", "pans to follow", "eye level") "the camera never pans, turns or
follows" (ve "high vantage") ile değişti. İstisnalar (sonradan eklenen güvenlik kuralları) REPLACEMENTS'ta gerekçeli.

Eski modlar ve sürümleri (hit_kopya_*, dalga24, cadde_yaklasma, yer_yarilmasi) kodda aynen durur ve config ile çalışır;
Telegram'daki ⭐ Hit kopyası düğmeleri bu modüle bağlanır (config["hat1"] = mod anahtarı). GPT yok, hikâye koddan.

Prompt = hit şablonu (yuvalar doldurulur) + MOD_EK (simge yapı cümlesi). Stil eki = tail_start'tan sonrası + MOD_EK.
Tekrar önleme: coğrafya son 2 (yalnız 🎲 Rastgele), beat son 1, araç son 1. Geçmiş Notion "Eksenler" (❌ İptal
sayılmaz); okunamazsa süreç hafızası.
"""
from __future__ import annotations

import hashlib
import re

import core.event_structure as es

SURUM = "h1"
CONFIG_KEY = "hat1"          # config["hat1"] = mod anahtarı (ör. "ates")
GEO_KEY = "hat1_geo"         # config: menüden seçilen coğrafya (yoksa 🎲 Rastgele)
MAX_WORDS = 230
MAX_CHARS = 1400
GEO_BLOCK = 2
BEAT_BLOCK = 1
VEHICLE_BLOCK = 1
CANCELLED = "❌ İptal"
NEVER_FOLLOWS = "the camera never pans, turns or follows"
LANDMARK_LINE = "The {landmark} stays standing and untouched in the background."
# Sınır (230 kelime) aşılırsa önce bu talimatla eklenen MOD_EK kısalır: yer yarılması hit'i zaten ~220 kelime
LANDMARK_LINE_SHORT = "The {landmark} stays untouched in the background."
REGIONS = ("ABD", "Avrupa", "LatAm")

# Yasak fiiller (9 Ara talimatı: rolls, tip, crashes into, slides, tossed, shoves) ve çekimleri; tüm metinde
YASAK_FIIL_RX = re.compile(
    r"\b(?:rolls?|rolled|rolling|tips?|tipped|tipping|crash(?:es|ed|ing)? into|slides?|slid|sliding|toss(?:es|ed|ing)?|"
    r"shoves?|shoved|shoving)\b", re.IGNORECASE)
# Patlama yasağı (yeni kategoriler v2 kapısı): beat ve coğrafya metinlerinde geçemez
BOOM_RX = re.compile(r"explod\w*|\bblast\w*|fireball\w*|bursts into flames", re.IGNORECASE)
# Kapı istisnaları (9 Ara (3), Bahadır): hit'in kendi kanıtlanmış final cümleleri kapıya takılsa da aktif. İstisna
# yalnız bu BİREBİR cümleler için ve yalnız kendi modunda; metin kapıdan önce maskelenir, aynı kelimeler başka bir
# metinde (ya da cümle değiştirilmişse) kapı aynen hata verir. Beat metinleri bunlarla birebir aynı olmalı (test).
KAPI_ISTISNALARI = {
    "orman": ("The advancing fire consumes an entire line of trees, their tops exploding into fiery embers, rising "
              "into the swirling sky.",),
    "sel": ("The surge lifts the parked cars and carries them down the street, crashing into each other.",
            "The surge tips a large box truck onto its side and pushes it along the street."),
}


def _mask(mod: str, text: str) -> str:
    for s in KAPI_ISTISNALARI.get(mod, ()):
        text = text.replace(s, " ")
    return text

# ── Hit prompt'ları (Kie'ye giden TAM metin, Notion üretim kaydından birebir) ─────────────────────────────────────────
HIT_ATES = (  # 26 Kas 10:15 UTC, 424d048d-625e-8148-9f2a-ff2c5846e29c (28 Kas paylaşımı, Yunanistan, 508.005)
    "0-4s: A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out "
    "of a burning forest into a residential area of Greece, its wide base engulfing the houses. Neighbors flee down the "
    "street below as cars speed away past them. 4-9s: The pickup truck is shoved sideways as the huge base of the fire "
    "tornado sweeps past right behind it. 9-15s: A wooden garage beside a house across the street bursts apart, burning "
    "boards spiraling up. Handheld footage filmed on a rooftop terrace above a wooded residential area, high vantage, "
    "the tornado filling half the frame, top never cut off, people and cars fleeing below; slight hand shake, the "
    "camera stays fixed, an empty foreground; one continuous shot, no zoom, no cuts, no person or face close to the "
    "camera. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting "
    "debris, never a straight plume or explosion. Everything moves in real time, never in slow motion, people run at "
    "full speed. No readable signs, text or flags.")
HIT_ORMAN = (  # 9 Eki 21:52, 3f4d048d-625e-81f9-a10f-eaf888802f52 (19 Eki paylaşımı, 8.013.350)
    "0-4s: A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, "
    "igniting roofs and trees. Five people run desperately, scattering in various directions to escape the rapidly "
    "encroaching inferno. 4-9s: The white van accelerates, executing a sharp U-turn and leaves the scene, just as the "
    "flames close in behind. 9-15s: The advancing fire consumes an entire line of trees, their tops exploding into "
    "fiery embers, rising into the swirling sky. Handheld footage shot by a person standing on a balcony of a hillside "
    "house overlooking the street and the burning slope, eye level, normal lens; slight hand shake, the camera pans to "
    "follow the wall of flames; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; "
    "emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white "
    "hazmat suits. No readable signs, text or flags.")
HIT_KUL = (  # 13 Eki 11:23, 3f8d048d-625e-8183-aee5-ea111581308e (13 Eki paylaşımı, 2.128.943)
    "0-4s: A pyroclastic cloud races down the volcano’s flank and slams into a village street. Four villagers, caught "
    "in the chaos, immediately dart away, their figures barely visible against the ashen background. 4-9s: The deadly "
    "cloud crashes through, snapping street trees like twigs and toppling power poles, striking the ground with force. "
    "9-15s: The cloud's fury intensifies, slamming into a house, its walls crumbling under pressure, debris swirling "
    "amid the advancing ash. Handheld footage shot by a person standing on a hillside terrace above the village, high "
    "vantage looking down over the village street toward the erupting volcano; slight hand shake, the camera stays "
    "fixed on the terrace, tilting down no more than slightly and never descending, the erupting volcano always "
    "visible in the upper third of the frame, a corner of the terrace railing in the foreground; one continuous shot, "
    "no zoom, no cuts. Bystanders wear civilian clothes, no hi-vis PPE; responders wear service uniforms. Raw natural "
    "light matching the weather, never glossy or CGI; no hazmat suits. No readable signs, text or flags.")
HIT_SEL = (  # 30 Kas 09:54 UTC, 428d048d-625e-81f7-9582-e02e9f728173 (30 Kas paylaşımı, 2.006.287)
    "0-4s: A waist-high wall of brown muddy floodwater surges into the street. Five people immediately flee from the "
    "overpowering surge. 4-9s: Water rises past the car windows. The green delivery van is lifted, spins around and "
    "slams into the parked cars along the street. 9-15s: A second surge, first-floor high, slams in. The surge lifts "
    "the parked cars and carries them down the street, crashing into each other. Handheld footage filmed on a flat "
    "rooftop above a dense downtown street, high vantage; slight hand shake, the camera stays fixed, tilting only "
    "slightly, never descending, the floodwater always in frame, an empty foreground; one continuous shot, no zoom, no "
    "cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, no hazmat "
    "suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. "
    "Setting: a city district with wide asphalt roads, low wooden and brick houses, power lines, in driving rain and "
    "wind, no readable signs, text or flags.")
HIT_HORTUM = (  # 31 Eki 09:52 UTC, 40ad048d-625e-8132-8cc5-fbae325422af (1 Kas paylaşımı, 10.373.869)
    "0-4s: The tornado makes landfall, crosses the seafront road and flips a parked car onto its side. Five people run "
    "away from the tornado. 4-9s: The tornado shoves the pickup truck sideways, crashing it into the stone quay's far "
    "curb. 9-15s: It tears the roof from a nearby waterfront building, scattering debris across the quay. Handheld "
    "footage filmed through an open upper-floor window across from a residential coastal street, high vantage; slight "
    "hand shake, the camera stays fixed, tilting only slightly, never descending, the tornado always in frame, the open "
    "window frame at one side; one continuous shot, no zoom, no cuts, no person or face close to the camera. Setting: a "
    "harbor town of colorful terraced houses along a stone quay with small sailboats. All people are ordinary civilians "
    "in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow "
    "motion, people run at full speed.")
HIT_CADDE = (  # 9 Eki 22:09, 3f4d048d-625e-8172-9c7d-c0024dbf49ac (17 Eki paylaşımı, 763.275)
    "0-4s: A violent tornado sweeps down a palm-lined coastal avenue, hurling signs, branches and debris along the "
    "road. Six people scramble in a panic, sprinting down the sidewalk to escape its furious path. 4-9s: The tornado "
    "lifts the white van skyward, spinning it wildly before it crashes onto the avenue. 9-15s: The fierce twister "
    "launches bins and signage into the air, swirling debris still tumbling onward. Handheld footage shot by a person "
    "standing on a high balcony across the street, overlooking the avenue, eye level, normal lens; slight hand shake, "
    "the camera pans to follow the tornado; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on "
    "civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or "
    "CGI; no white hazmat suits.")
HIT_YY = (  # 26 Kas 07:19 UTC, 424d048d-625e-8101-9aa3-d35323d09d3a (26 Kas paylaşımı, v6 Zürih, 507.476)
    "0-4s: From the very first frame a busy avenue of Zurich with tram tracks and the Alps rising behind it is breaking "
    "apart: a wide, jagged earthquake fissure cuts across the street from left to right in front of the camera, asphalt "
    "slabs dropping into it as it keeps widening. People sprint away from its edges. 4-9s: A tram brakes at the edge, "
    "tilts sideways and topples into the fissure in a burst of dust as more road breaks off. 9-15s: The corner "
    "building on the far edge, big in frame, tilts and collapses into the fissure in a roar of dust. Handheld footage "
    "shot by a person standing on the rooftop terrace of a corner building diagonally across the street, normal lens; "
    "slight hand shake, the camera stays fixed on the fissure, shaking with the quake; no zoom, no cuts. The terrace "
    "railing stays at the bottom of the frame the whole time; the camera never moves forward or tilts down into the "
    "fissure. The ground keeps shaking and the fissure keeps widening the whole time, never a calm moment. Real "
    "earthquake footage: irregular broken asphalt, soil and rock, never thin drawn cracks, never glossy or CGI; no "
    "lava, no fire, no glowing light, no explosions. No readable signs or text. Everything moves in real time, never "
    "in slow motion, people run at full speed.")
HIT_HEYELAN = (  # 1 Eki 22:09, 3ecd048d-625e-81c6-91a0-d7e7d290fd93 (2 Eki paylaşımı, 431.486)
    "A massive brown torrent bursts through the drenched hillside village, instantly transforming the main street into "
    "a churning river. Villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and "
    "rocks slams into houses, ripping through fences and sweeping away parked vehicles, chaos still unfolding. Handheld "
    "footage shot by a person standing on the high steps at the edge of the village square, eye level, normal lens; "
    "slight hand shake, the camera pans to follow the debris torrent; no zoom, no cuts. Bystanders wear civilian "
    "clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the "
    "weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags.")
# 24 Eyl dev dalga hit'inin (1.419.930) Kie prompt'u üretim kaydında YOK (3e5d048d "Video Hazır", Prompt boş). Hat 1
# referansı: Hit kalıbı · 24 Eylül v1 metni (hit gözleminden kurulan), D1 + A1 + F1, takip kamerası (9 Ara karar).
HIT_DALGA = (
    "A colossal tidal wave rises behind the row of seafront shops and cafés with awnings across the street in a grey "
    "British seaside town and crashes over their roofs into the street. People watch from the rooftops across the "
    "street while others run along the street below. The wave sweeps parked cars into the storefronts; vehicles smash "
    "like toys against the windows as the surging muddy water pushes half-submerged debris down the whole street toward "
    "the camera. Right below the balcony, the flood slams the cars against the building and tears away its ground-floor "
    "shopfronts. Handheld phone footage filmed from a high balcony of a seafront building looking along the street, the "
    "balcony railing visible in the foreground; slight hand shake, the camera stays in place and turns slightly to "
    "follow the water; one continuous shot, no zoom, no cuts, no face close to the camera. Civilians in everyday "
    "clothes, never CGI. Raw natural overcast light under a grey sky, never glossy or cinematic; muddy brown water with "
    "real foam and debris. Real time, never slow motion, people run at full speed. No readable signs, text or flags.")


def _geo(name: str, region: str, button: str, text: str, landmark: str | None = None, **extra) -> dict:
    return {"name": name, "region": region, "button": button, "text": text, "landmark": landmark, **extra}


# ── Modlar ────────────────────────────────────────────────────────────────────────────────────────────────────────────
# replacements: (hit'teki birebir parça, şablondaki karşılığı, gerekçe). Şablon = hit + bu değişiklikler (sırayla).
# beats: {kod: {"text", "active", "kanit"}}; kanit None = Hat 2 adayı. "koruma" = kanıtlı beat kapıdan geçemedi.
MODES = {
    "ates": {
        "code": "h1a", "button": "⭐ Hit kopyası (ateş hortumu)", "event": es.FIRE_TORNADO, "domain": "fire_disasters",
        "notion_event": "Ateş hortumu", "spot": "rooftop terrace above a wooded residential area", "tag": "H1A",
        "source": ("Ateş hortumu v5 (Aşama 5a) · kaynak: 26 Kas 10:15 UTC üretimi (28 Kas paylaşımı, Yunanistan, "
                   "508.005), huni cümleleri birebir"),
        "hit": HIT_ATES, "labels": True, "slot": "orta", "tail_start": "Handheld footage filmed on a rooftop terrace",
        "replacements": (
            ("residential area of Greece,", "residential area of {geo},", "coğrafya yuvası"),
            ("Neighbors flee down the street below", "Six neighbors flee down the street below",
             "Aşama 3: rakamlı insan"),
            ("The pickup truck is shoved sideways as the huge base of the fire tornado sweeps past right behind it.",
             "{beat}", "beat yuvası (orta): hit ortası yasak fiil (shoved)"),
        ),
        "beats": {
            "M_HIT": {"text": "The pickup truck is shoved sideways as the huge base of the fire tornado sweeps past "
                              "right behind it.", "active": False,
                      "kanit": "hit (28 Kas) + 20 Kas Avustralya 8,5; PASİF: yasak fiil 'shoved'"},
            "M_AGAC": {"text": "A huge burning tree crashes across the road right behind the fleeing pickup truck.",
                       "active": True, "kanit": "koruma (kanıtlı orta yok; 1 Ara v4 ortası, en az riskli)"},
            "M_EV": {"text": "The fire whirl brushes the house across the street and its whole roof bursts into "
                             "flames.", "active": False, "kanit": None},
        },
        "geos": {
            "A1": _geo("Kaliforniya tepeleri", "ABD", "🇺🇸 Kaliforniya",
                       "the California foothills, Spanish-style houses with red tile roofs among dry oaks, pickup "
                       "trucks"),
            "A2": _geo("Colorado dağ kasabası", "ABD", "🇺🇸 Colorado",
                       "a Colorado mountain town, log houses among pines below snowy peaks, pickup trucks"),
            "A3": _geo("Teksas kasabası", "ABD", "🇺🇸 Teksas",
                       "a Texas Hill Country town, ranch houses near a tall white water tower, pickup trucks"),
            "A4": _geo("New England", "ABD", "🇺🇸 New England",
                       "a New England town, white clapboard houses and red barns near a white church steeple"),
            "A5": _geo("Yunanistan (hit)", "Avrupa", "🇬🇷 Yunanistan",
                       "Greece, white houses with blue domes among pine trees, small cars and scooters"),
            "A6": _geo("Portekiz", "Avrupa", "🇵🇹 Portekiz",
                       "central Portugal, granite houses with orange roofs among eucalyptus, small cars"),
            "A7": _geo("Şili", "LatAm", "🇨🇱 Şili",
                       "central Chile, colorful tin-roof houses among pines with the Andes behind, pickup trucks"),
        },
        # Aşama 5a: huni dili; hikâyede column/plume/pillar/explosion/blast kapısı (FIRE_TORNADO_BAD_RX)
        "mod_ek": "The fire tornado is a visibly rotating funnel of bright flame, never a smoke column.",
        "story_bad_rx": "fire_tornado",
        "check": ("⚠️ Hit karşılaştırması: ilk karede dönen dev huni kadrajın yarısını dolduruyor mu, tepesi kesilmiyor "
                  "mu, kamera terasta sabit mi, sokakta kaçan komşular ve arabalar var mı?"),
    },
    "orman": {
        "code": "h1o", "button": "⭐ Hit kopyası (orman yangını)", "event": es.WILDFIRE, "domain": "fire_disasters",
        "notion_event": "Orman yangını", "spot": "balcony of a hillside house", "tag": "H1O",
        "source": "Kaynak: 9 Eki 21:52 üretimi (19 Eki paylaşımı, 8.013.350), birebir",
        "hit": HIT_ORMAN, "labels": True, "slot": "final",
        "tail_start": "Handheld footage shot by a person standing on a balcony",
        "replacements": (
            ("The advancing fire consumes an entire line of trees, their tops exploding into fiery embers, rising into "
             "the swirling sky.", "{beat}", "beat yuvası (final): hit finali (exploding) kapı istisnasıyla aktif, havuz F_HIT + F_CATI"),
            ("standing on a balcony of a hillside house overlooking", "standing on a balcony of a hillside house in "
             "{geo} overlooking", "coğrafya yuvası"),
            ("eye level, normal lens; slight hand shake, the camera pans to follow the wall of flames;",
             "high vantage, normal lens; slight hand shake, " + NEVER_FOLLOWS + ";", "kamera kuralı (eye level, pans)"),
        ),
        "beats": {
            "F_HIT": {"text": "The advancing fire consumes an entire line of trees, their tops exploding into fiery "
                              "embers, rising into the swirling sky.", "active": True,
                      "kanit": "hit (19 Eki); kapı istisnası (KAPI_ISTISNALARI, 9 Ara (3))"},
            "F_CATI": {"text": "The flames reach the house right below the balcony and its roof caves in, a fountain "
                               "of sparks bursting up toward the camera.", "active": True,
                       "kanit": "23 Kas Hit kopyası orman v3, 8,5"},
        },
        "geos": {
            "O1": _geo("Kaliforniya", "ABD", "🇺🇸 Kaliforniya", "a California hillside suburb of red tile roofs"),
            "O2": _geo("Colorado", "ABD", "🇺🇸 Colorado", "a Colorado mountain town of log houses"),
            "O3": _geo("Teksas", "ABD", "🇺🇸 Teksas", "a Texas Hill Country town with a white water tower"),
            "O4": _geo("New England", "ABD", "🇺🇸 New England", "a New England town with a white church steeple"),
            "O5": _geo("Yunanistan", "Avrupa", "🇬🇷 Yunanistan", "a Greek village of white houses"),
            "O6": _geo("Portekiz", "Avrupa", "🇵🇹 Portekiz", "a Portuguese village of orange-roofed houses"),
            "O7": _geo("Şili", "LatAm", "🇨🇱 Şili", "a Chilean town below the Andes"),
        },
        "mod_ek": "",
        "check": ("⚠️ Hit karşılaştırması: alev duvarı ilk saniyelerde yamaçtan inip mahalleye çarpıyor mu, beyaz van "
                  "dönüp kaçıyor mu, kamera balkonda sabit mi?"),
    },
    "kul": {
        "code": "h1k", "button": "⭐ Hit kopyası (kül bulutu)", "event": es.PYROCLASTIC, "domain": "volcano_disasters",
        "notion_event": "Kül bulutu", "spot": "hillside terrace above the village", "tag": "H1K",
        "source": "Kaynak: 13 Eki 11:23 üretimi (13 Eki paylaşımı, 2.128.943), birebir",
        "hit": HIT_KUL, "labels": True, "slot": "orta",
        "tail_start": "Handheld footage shot by a person standing on a hillside terrace",
        "replacements": (
            ("slams into a village street.", "slams into a village street in {geo}.", "coğrafya yuvası"),
            ("The deadly cloud crashes through, snapping street trees like twigs and toppling power poles, striking the "
             "ground with force.", "{beat}", "beat yuvası (orta, hit'te daha zayıf olan)"),
        ),
        "beats": {
            "M_HIT": {"text": "The deadly cloud crashes through, snapping street trees like twigs and toppling power "
                              "poles, striking the ground with force.", "active": True, "kanit": "hit (13 Eki)"},
            "M_DIREK": {"text": "One falls; right in front of him a power pole crashes across the road in sparks, and "
                                "he scrambles up and runs on.", "active": False, "kanit": None},
        },
        "geos": {
            "V1": _geo("Hawaii", "ABD", "🇺🇸 Hawaii", "a Hawaiian town of wooden plantation houses and palm trees"),
            "V2": _geo("Kuzeybatı ABD", "ABD", "🇺🇸 Kuzeybatı",
                       "a Pacific Northwest mountain town of wooden houses among firs"),
            "V3": _geo("Alaska", "ABD", "🇺🇸 Alaska", "an Alaskan town of colorful wooden houses and pickup trucks"),
            "V4": _geo("Guatemala", "LatAm", "🇬🇹 Guatemala",
                       "a Guatemalan town of colorful colonial houses with a white church bell tower"),
            "V5": _geo("Ekvador", "LatAm", "🇪🇨 Ekvador",
                       "an Ecuadorian Andes town of white adobe houses with red tile roofs"),
            "V6": _geo("Sicilya", "Avrupa", "🇮🇹 Sicilya", "a Sicilian village of stone houses with terracotta roofs"),
        },
        "mod_ek": "",
        "check": ("⚠️ Hit karşılaştırması: bulut ilk karede volkandan inip köy sokağına çarpıyor mu, volkan kadrajın üst "
                  "üçte birinde mi, kamera terasta sabit mi?"),
    },
    "sel": {
        "code": "h1s", "button": "⭐ Hit kopyası (ani sel)", "event": es.FLOOD, "domain": "urban_city_disasters",
        "notion_event": "Ani sel", "spot": "flat rooftop above a dense downtown street", "tag": "H1S",
        "source": "Kaynak: 30 Kas 09:54 UTC üretimi (30 Kas paylaşımı, ABD kıyı kasabası, 2.006.287), birebir",
        "hit": HIT_SEL, "labels": True, "slot": "final", "tail_start": "Handheld footage filmed on a flat rooftop",
        "replacements": (
            ("The surge lifts the parked cars and carries them down the street, crashing into each other.", "{beat}",
             "beat yuvası (final): hit finali (crashing into) kapı istisnasıyla aktif, havuz F_HIT + F2 + F3"),
            ("the floodwater always in frame", NEVER_FOLLOWS, "kamera kuralı (always in frame)"),
            ("Setting: a city district with wide asphalt roads, low wooden and brick houses, power lines, in driving "
             "rain", "Setting: {geo}, in driving rain", "coğrafya yuvası"),
        ),
        "beats": {
            "F_HIT": {"text": "The surge lifts the parked cars and carries them down the street, crashing into each "
                              "other.", "active": True, "kanit": "hit (30 Kas); kapı istisnası (KAPI_ISTISNALARI, 9 Ara (3))"},
            "F2": {"text": "The surge flips a parked car onto its roof and carries it down the street.", "active": True,
                   "kanit": "7 Ara Hit kopyası sel v1, 7,5-8"},
            "F3": {"text": "The surge tips a large box truck onto its side and pushes it along the street.",
                   "active": True, "kanit": "21 Kas Hit kopyası sel v1, 9; kapı istisnası (KAPI_ISTISNALARI, 9 Ara (3))"},
        },
        "geos": {
            "S1": _geo("ABD kıyı kasabası (hit)", "ABD", "🇺🇸 ABD kasabası (hit)",
                       "a city district with wide asphalt roads, low wooden and brick houses, power lines"),
            "S2": _geo("Miami", "ABD", "🇺🇸 Miami",
                       "a Miami district of pastel Art Deco buildings and palm trees, wide asphalt roads"),
            "S3": _geo("Chicago", "ABD", "🇺🇸 Chicago",
                       "a Chicago district of brick buildings under elevated train tracks, wide asphalt roads"),
            "S4": _geo("New York", "ABD", "🇺🇸 New York",
                       "a New York district of brownstone houses and yellow cabs, wide asphalt roads"),
            "S5": _geo("Paris", "Avrupa", "🇫🇷 Paris",
                       "a Paris district of cream stone buildings with iron balconies, wide asphalt roads",
                       landmark="Eiffel Tower"),
            "S6": _geo("Lizbon", "Avrupa", "🇵🇹 Lizbon",
                       "a Lisbon district of tiled houses with yellow trams, wide asphalt roads"),
            "S7": _geo("Buenos Aires", "LatAm", "🇦🇷 Buenos Aires",
                       "a Buenos Aires district of old stone buildings, wide asphalt roads", landmark="Obelisco"),
        },
        "mod_ek": "",
        "check": ("⚠️ Hit karşılaştırması: su duvarı ilk saniyelerde caddeye giriyor mu, beş kişi kaçıyor mu, yeşil van "
                  "dönüp park hâlindeki arabalara çarpıyor mu, kamera çatıda sabit mi?"),
    },
    "hortum": {
        "code": "h1h", "button": "⭐ Hit kopyası (hortum)", "event": es.LANDFALL, "domain": "coastal_tornado_landfall",
        "notion_event": "Hortum karaya vurur", "spot": "open upper-floor window across from a residential coastal street",
        "tag": "H1H", "source": "Kaynak: 31 Eki 09:52 UTC üretimi (1 Kas paylaşımı, liman kasabası, 10.373.869), birebir",
        "hit": HIT_HORTUM, "labels": True, "slot": "orta", "tail_start": "Handheld footage filmed through",
        "replacements": (
            ("The tornado makes landfall, crosses the seafront road and flips a parked car onto its side.",
             "The tornado makes landfall and crosses the seafront road in a wall of spray and debris.",
             "İSTİSNA: 2 Ara araç kuralı (açılışta araç devrilmez), sonradan eklenen güvenlik satırı"),
            ("The tornado shoves the pickup truck sideways, crashing it into the stone quay's far curb.", "{beat}",
             "beat yuvası (orta): hit ortası yasak fiil (shoves, crashing into)"),
            ("the tornado always in frame", NEVER_FOLLOWS, "kamera kuralı (always in frame)"),
            ("Setting: a harbor town of colorful terraced houses along a stone quay with small sailboats.",
             "Setting: {geo}.", "coğrafya yuvası"),
        ),
        "beats": {
            "M_HIT": {"text": "The tornado shoves the pickup truck sideways, crashing it into the stone quay's far curb.",
                      "active": False, "kanit": "hit (1 Kas); PASİF: yasak fiil 'shoves', 'crashing into'"},
            "C2": {"text": "The tornado slams into the first harbor-front house and its whole front wall bursts apart.",
                   "active": True, "kanit": "koruma (2 Ara araçsız orta, liman evinin cephesi)"},
            "C_TEKNE": {"text": "The tornado tears a moored sailboat off the quay and lifts it into the air.",
                        "active": True, "kanit": "koruma (2 Ara araçsız orta; 22 Kas ve 5 Ara marina 8,5 tekne anı)"},
        },
        "geos": {
            "T1": _geo("Maine", "ABD", "🇺🇸 Maine",
                       "a Maine lobster harbor of gray shingle houses and a white lighthouse, lobster boats, wide quay "
                       "road"),
            "T2": _geo("New York limanı", "ABD", "🇺🇸 New York",
                       "a New York harbor waterfront of brick buildings and piers, wide quay road",
                       landmark="Statue of Liberty"),
            "T3": _geo("San Francisco", "ABD", "🇺🇸 San Francisco",
                       "a San Francisco waterfront of pastel houses on the hills, wide quay road",
                       landmark="Golden Gate Bridge"),
            "T4": _geo("Florida", "ABD", "🇺🇸 Florida",
                       "a Florida harbor town of pastel Art Deco houses and palm trees, fishing boats, wide quay road"),
            "T5": _geo("Renkli liman (hit)", "Avrupa", "🇪🇺 Renkli liman (hit)",
                       "a harbor town of colorful terraced houses along a stone quay with small sailboats"),
            "T6": _geo("Yunan adası", "Avrupa", "🇬🇷 Yunan adası",
                       "a Greek island harbor of white houses with blue domes and fishing boats, wide quay road"),
            "T7": _geo("Cartagena", "LatAm", "🇨🇴 Cartagena",
                       "a Cartagena harbor of colorful colonial houses with balconies and fishing boats, wide quay "
                       "road"),
        },
        "mod_ek": "",
        "check": ("⚠️ Hit karşılaştırması: hortum ilk karede karaya çıkıp sahil yolunu geçiyor mu, kamera pencerede "
                  "yüksek ve sabit mi (dönmüyor, takip etmiyor), liman geniş görünüyor mu?"),
    },
    "cadde": {
        "code": "h1c", "button": "⭐ Hit kopyası (hortum cadde)", "event": es.AVENUE,
        "domain": "coastal_tornado_landfall", "notion_event": "Hortum cadde", "spot": "high balcony over a high-rise avenue",
        "tag": "H1C", "source": "Kaynak: 9 Eki 22:09 üretimi (17 Eki paylaşımı, 763.275), birebir",
        "hit": HIT_CADDE, "labels": True, "slot": "final",
        "tail_start": "Handheld footage shot by a person standing on a high balcony",
        "replacements": (
            ("sweeps down a palm-lined coastal avenue,", "sweeps down a palm-lined coastal avenue of {geo},",
             "coğrafya yuvası"),
            ("The fierce twister launches bins and signage into the air, swirling debris still tumbling onward.",
             "{beat}", "beat yuvası (final, hit'te daha zayıf olan)"),
            ("eye level, normal lens; slight hand shake, the camera pans to follow the tornado;",
             "high vantage, normal lens; slight hand shake, " + NEVER_FOLLOWS + ";", "kamera kuralı (eye level, pans)"),
        ),
        "beats": {
            "F_HIT": {"text": "The fierce twister launches bins and signage into the air, swirling debris still "
                              "tumbling onward.", "active": True, "kanit": "hit (17 Eki)"},
            "F1": {"text": "Right across the street, the tornado tears the roof off a building, the pieces flying past "
                           "the camera.", "active": True, "kanit": "17 Kas cadde Yaklaşma, 9"},
        },
        "geos": {
            "C1": _geo("Miami Beach", "ABD", "🇺🇸 Miami", "Miami Beach, pastel Art Deco hotels"),
            "C2": _geo("Güney Kaliforniya", "ABD", "🇺🇸 Kaliforniya",
                       "a Southern California beach town, houses with red tile roofs"),
            "C3": _geo("Hawaii", "ABD", "🇺🇸 Hawaii", "Honolulu, low pastel hotels and surf shops"),
            "C4": _geo("Teksas körfezi", "ABD", "🇺🇸 Teksas", "Galveston, Texas, old brick storefronts and pickups"),
            "C5": _geo("Rio", "LatAm", "🇧🇷 Rio", "Rio de Janeiro, white apartment blocks",
                       landmark="Christ the Redeemer statue"),
            "C6": _geo("Lizbon", "Avrupa", "🇵🇹 Lizbon", "Lisbon, tiled buildings and yellow trams",
                       landmark="red suspension bridge"),
        },
        "mod_ek": "",
        "check": ("⚠️ Hit karşılaştırması: hortum ilk karede caddenin ortasında mı, beyaz van havaya kalkıyor mu, kamera "
                  "balkonda yüksek ve sabit mi?"),
    },
    "yy": {
        "code": "h1y", "button": "⭐ Hit kopyası (yer yarılması)", "event": "Earthquake fissure splits a city avenue",
        "domain": "fissure_disasters", "notion_event": "Yer yarılması", "spot": "rooftop terrace of a corner building",
        "tag": "H1Y", "source": "Kaynak: 26 Kas 07:19 UTC üretimi (26 Kas paylaşımı, v6 Zürih, 507.476), birebir",
        "hit": HIT_YY, "labels": True, "slot": "orta", "landmark_short": True,
        "tail_start": "Handheld footage shot by a person standing on the rooftop terrace",
        "replacements": (
            ("a busy avenue of Zurich with tram tracks and the Alps rising behind it", "a busy avenue of {geo}",
             "coğrafya yuvası"),
            ("People sprint away from its edges.", "Eight people sprint away from its edges.", "Aşama 3: rakamlı insan"),
            ("A tram brakes at the edge, tilts sideways and topples into the fissure in a burst of dust as more road "
             "breaks off.", "{beat}", "beat yuvası (orta)"),
        ),
        "beats": {
            "O_TRAM": {"text": "A tram brakes at the edge, tilts sideways and topples into the fissure in a burst of "
                               "dust as more road breaks off.", "active": True, "kanit": "hit (26 Kas)",
                       "geos": ("Y5",)},
            "O_BUS": {"text": "A city bus brakes at the edge, tilts sideways and topples into the fissure in a burst "
                              "of dust as more road breaks off.", "active": True, "kanit": "18 Kas yer yarılması v4, 8,5"},
            "O_SU": {"text": "A water main bursts and muddy water shoots up along the fissure.", "active": False,
                     "kanit": None},
        },
        "geos": {
            "Y1": _geo("San Francisco", "ABD", "🇺🇸 San Francisco", "San Francisco",
                       landmark="Golden Gate Bridge"),
            "Y2": _geo("Seattle", "ABD", "🇺🇸 Seattle", "Seattle with glass towers",
                       landmark="Space Needle"),
            "Y3": _geo("Chicago", "ABD", "🇺🇸 Chicago", "Chicago with elevated train tracks and skyscrapers behind it"),
            "Y4": _geo("Los Angeles", "ABD", "🇺🇸 Los Angeles", "Los Angeles with palm trees and low stucco buildings"),
            "Y5": _geo("Zürih (hit)", "Avrupa", "🇨🇭 Zürih (hit)", "Zurich with tram tracks and the Alps rising behind it"),
            "Y6": _geo("Santiago", "LatAm", "🇨🇱 Santiago", "Santiago with the Andes rising behind it"),
            "Y7": _geo("Buenos Aires", "LatAm", "🇦🇷 Buenos Aires", "Buenos Aires",
                       landmark="Obelisco"),
        },
        "mod_ek": "",
        "check": ("⚠️ Hit karşılaştırması: yarık ilk karede soldan sağa açılıyor mu, köşe binası çöküyor mu, korkuluk "
                  "altta sabit mi?"),
    },
    "heyelan": {
        "code": "h1l", "button": "⭐ Hit kopyası (köy çamur akıntısı)",
        "event": "Mud and debris torrent tears through a hillside village", "domain": "landslide_disasters",
        "notion_event": "Heyelan köy", "spot": "high steps on the village square", "tag": "H1L",
        "source": "Kaynak: 1 Eki 22:09 üretimi (2 Eki paylaşımı, 431.486), birebir",
        "hit": HIT_HEYELAN, "labels": False, "slot": "final",
        "tail_start": "Handheld footage shot by a person standing on the high steps",
        "replacements": (
            ("bursts through the drenched hillside village,", "bursts through {geo},", "coğrafya yuvası (ev tipi dahil)"),
            ("Villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks "
             "slams into houses, ripping through fences and sweeping away parked vehicles, chaos still unfolding.",
             "{beat}", "beat yuvası (final): araç ekseni {vehicle} (5c)"),
            ("eye level, normal lens; slight hand shake, the camera pans to follow the debris torrent;",
             "high vantage, normal lens; slight hand shake, " + NEVER_FOLLOWS + ";", "kamera kuralı (eye level, pans)"),
        ),
        "beats": {
            "F_HIT": {"text": "Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, "
                              "logs, and rocks slams into houses, ripping through fences and sweeping away a parked "
                              "{vehicle}, chaos still unfolding.", "active": True,
                      "kanit": "hit (2 Eki); 'parked vehicles' → 'a parked {vehicle}' (5c araç çeşitliliği), "
                               "'Villagers' → 'Seven villagers' (Aşama 3)"},
        },
        "vehicles": ("pickup truck", "delivery van", "sedan", "school bus"),
        "geos": {
            "L1": _geo("Colorado", "ABD", "🇺🇸 Colorado", "a drenched Colorado mountain town of log cabins"),
            "L2": _geo("Kaliforniya tepeleri", "ABD", "🇺🇸 Kaliforniya",
                       "the drenched California hills of stucco houses with red tile roofs"),
            "L3": _geo("Appalachia", "ABD", "🇺🇸 Appalachia",
                       "a drenched Appalachian town of white wooden houses with a church steeple"),
            "L4": _geo("Washington", "ABD", "🇺🇸 Washington",
                       "a drenched Washington State hillside town of gray shingle houses among firs"),
            "L5": _geo("İsviçre Alp köyü", "Avrupa", "🇨🇭 İsviçre", "a drenched Swiss Alpine village of wooden chalets"),
            "L6": _geo("Brezilya yamaç mahallesi", "LatAm", "🇧🇷 Brezilya",
                       "a drenched Brazilian hillside neighborhood of brick houses"),
            "L7": _geo("Kolombiya And kasabası", "LatAm", "🇨🇴 Kolombiya",
                       "a drenched Colombian Andes town of colorful colonial houses"),
        },
        "mod_ek": "",
        "check": ("⚠️ Hit karşılaştırması: çamur akıntısı ilk karede köyün ana caddesini nehre çeviriyor mu, insanlar "
                  "yukarı koşuyor mu, araç sürükleniyor mu, kamera merdivende yüksek ve sabit mi?"),
    },
    "dalga": {
        "code": "h1d", "button": "⭐ Hit kopyası (dev dalga)", "event": es.TIDAL, "domain": "urban_city_disasters",
        "notion_event": "Dev dalga", "spot": "coastal avenue behind a seawall", "tag": "H1D",
        "source": "Kaynak: 24 Eyl hit'i (1.419.930); Kie prompt'u kayıtta yok, Hit kalıbı · 24 Eylül v1 metni (D1+A1+F1)",
        "hit": HIT_DALGA, "labels": False, "slot": "final", "tail_start": "Handheld phone footage filmed from",
        "replacements": (
            ("the row of seafront shops and cafés with awnings", "{shops}", "coğrafya yuvası (dükkân sırası)"),
            ("in a grey British seaside town", "in {geo}", "coğrafya yuvası"),
            ("People watch from the rooftops across the street while others run along the street below.",
             "Five people watch from the rooftops across the street while six others run along the street below.",
             "Aşama 3: rakamlı insan"),
            ("Right below the balcony, the flood slams the cars against the building and tears away its ground-floor "
             "shopfronts.", "{beat}", "beat yuvası (final)"),
            ("the camera stays in place and turns slightly to follow the water", NEVER_FOLLOWS,
             "kamera kuralı (follow)"),
        ),
        "beats": {
            "F1": {"text": "Right below the balcony, the flood slams the cars against the building and tears away its "
                           "ground-floor shopfronts.", "active": True,
                   "kanit": "koruma (v1 finali; hit'in kendi finali kayıtta yok)"},
            "F2": {"text": "Right below the balcony, a city bus is swept off the road and carried along by the flood, "
                           "crashing into the cars piled against the building.", "active": False,
                   "kanit": "24 Kas Hit kalıbı · 24 Eylül, 8,5; PASİF: yasak fiil 'crashing into'"},
            "F3": {"text": "Right below the balcony, the surge rips a café terrace and its awning off the building and "
                           "drags them down the street with the cars.", "active": False, "kanit": None},
            "F4": {"text": "As the whole street turns into a raging river below the balcony, a second, even bigger wave "
                           "rises on the horizon.", "active": False, "kanit": None},
        },
        "geos": {
            "D1": _geo("New York", "ABD", "🇺🇸 New York", "a New York harbor street",
                       shops="the row of brick shops and diners", landmark="Statue of Liberty"),
            "D2": _geo("Miami Beach", "ABD", "🇺🇸 Miami", "Miami Beach",
                       shops="the row of pastel Art Deco hotels and cafés"),
            "D3": _geo("San Francisco", "ABD", "🇺🇸 San Francisco", "a San Francisco waterfront street",
                       shops="the row of pastel shops and cafés", landmark="Golden Gate Bridge"),
            "D4": _geo("New England", "ABD", "🇺🇸 New England", "a New England harbor town",
                       shops="the row of white clapboard shops"),
            "D5": _geo("İngiltere (hit)", "Avrupa", "🇬🇧 İngiltere (hit)", "a grey British seaside town",
                       shops="the row of seafront shops and cafés with awnings"),
            "D6": _geo("Yunan adası", "Avrupa", "🇬🇷 Yunan adası",
                       "a Greek island town of white houses with blue domes", shops="the row of whitewashed tavernas"),
            "D7": _geo("Rio", "LatAm", "🇧🇷 Rio", "Rio de Janeiro", shops="the row of beachfront apartment blocks",
                       landmark="Christ the Redeemer statue"),
        },
        "mod_ek": "",
        "check": ("⚠️ Hit karşılaştırması: dalga ilk karede dükkânların arkasından yükselip caddeye çöküyor mu, "
                  "arabalar sürükleniyor mu, kamera balkonda sabit mi?"),
    },
}
CODES = {m["code"]: k for k, m in MODES.items()}
# Hortum Hit kopyası 2 Ara ışık ekseni (L2 "Midday sun", L3 "Late afternoon golden light") Hat 1'de yok: hit'te ışık
# cümlesi yoktu. Kayıt (rapor/test): pasif ışıklar
PASIF_ISIKLAR = {"hortum": ("Midday sun.", "Late afternoon golden light.")}
_MEMORY: dict[str, list] = {k: [] for k in MODES}


def mode_of(value) -> str | None:
    return value if value in MODES else None


def by_code(code: str | None) -> str | None:
    return CODES.get(code or "")


def template(mod: str) -> str:
    """Hit prompt'u + REPLACEMENTS (her biri hit'te tam bir kez geçmeli)."""
    m = MODES[mod]
    t = m["hit"]
    for old, new, _ in m["replacements"]:
        if t.count(old) != 1:
            raise es.StructureError(f"Hat 1 {mod}: şablon parçası hit'te tek değil: {old[:40]}")
        t = t.replace(old, new)
    return t


def frozen_sentences(mod: str) -> list[str]:
    """Şablonun yuvasız (dondurulmuş) parçaları: yuva içeren parçalar hariç, cümle/zaman etiketiyle bölünmüş."""
    parts = re.split(r"(?<=[.;:])\s+", template(mod))
    return [p for p in parts if "{" not in p]


def frozen_hash(mod: str) -> str:
    return hashlib.sha256(template(mod).encode("utf-8")).hexdigest()


def active_beats(mod: str, geo: str | None = None) -> list[str]:
    out = []
    for b, v in MODES[mod]["beats"].items():
        if not v["active"]:
            continue
        if geo is not None and v.get("geos") and geo not in v["geos"]:
            continue
        out.append(b)
    return out


def hat2_candidates(mod: str) -> list[str]:
    return [b for b, v in MODES[mod]["beats"].items() if not v["active"]]


def geos(mod: str) -> list[str]:
    return list(MODES[mod]["geos"])


def vehicles(mod: str) -> tuple[str, ...]:
    return MODES[mod].get("vehicles", ())


def mod_ek(mod: str, geo: str) -> str:
    """MOD_EK: modun sabit eki + simge yapı cümlesi (varsa)."""
    m = MODES[mod]
    parts = [m.get("mod_ek") or ""]
    lm = m["geos"][geo].get("landmark")
    if lm:
        parts.append((LANDMARK_LINE_SHORT if m.get("landmark_short") else LANDMARK_LINE).format(landmark=lm))
    return " ".join(p for p in parts if p)


def _fill(mod: str, geo: str, beat: str, vehicle: str | None) -> str:
    m = MODES[mod]
    if geo not in m["geos"]:
        raise es.StructureError(f"{m['button']}: coğrafya yok ({geo})")
    if beat not in m["beats"]:
        raise es.StructureError(f"{m['button']}: beat yok ({beat})")
    veh = vehicles(mod)
    if veh and vehicle not in veh:
        raise es.StructureError(f"{m['button']}: araç yok ({vehicle})")
    g = m["geos"][geo]
    beat_text = m["beats"][beat]["text"].format(vehicle=vehicle) if veh else m["beats"][beat]["text"]
    return template(mod).format(geo=g["text"], beat=beat_text, shops=g.get("shops", ""))


def _split(mod: str, text: str) -> tuple[str, str]:
    ts = MODES[mod]["tail_start"]
    i = text.index(" " + ts)
    return text[:i], text[i + 1:]


def story(mod: str, geo: str, beat: str, vehicle: str | None = None) -> str:
    return _split(mod, _fill(mod, geo, beat, vehicle))[0]


def tail(mod: str, geo: str, beat: str = None, vehicle: str | None = None) -> str:
    beat = beat or next(iter(MODES[mod]["beats"]))
    veh = vehicle or (vehicles(mod)[0] if vehicles(mod) else None)
    t = _split(mod, _fill(mod, geo, beat, veh))[1]
    ek = mod_ek(mod, geo)
    return f"{t} {ek}" if ek else t


def prompt(mod: str, geo: str, beat: str, vehicle: str | None = None) -> str:
    return f"{story(mod, geo, beat, vehicle)} {tail(mod, geo, beat, vehicle)}"


def combos(mod: str, active_only: bool = True):
    """(geo, beat, vehicle) -> prompt; aktif beat'ler (geo kısıtı dahil)."""
    m = MODES[mod]
    for g in m["geos"]:
        bs = active_beats(mod, g) if active_only else list(m["beats"])
        for b in bs:
            for v in (vehicles(mod) or (None,)):
                yield (g, b, v), prompt(mod, g, b, v)


def region_counts(mod: str) -> dict:
    out = {r: 0 for r in REGIONS}
    for g in MODES[mod]["geos"].values():
        out[g["region"]] += 1
    return out


def lint(mod: str, text: str) -> list[str]:
    """Kie öncesi kelime kapısı: yasak fiiller (tüm metin), patlama kelimeleri (beat + coğrafya metinleri)."""
    out = [f"yasak fiil: {x.group(0)}" for x in YASAK_FIIL_RX.finditer(_mask(mod, text or ""))]
    return out


def beat_lint(mod: str, beat: str) -> list[str]:
    text = _mask(mod, MODES[mod]["beats"][beat]["text"])
    out = [f"yasak fiil: {x.group(0)}" for x in YASAK_FIIL_RX.finditer(text)]
    out += [f"patlama: {x.group(0)}" for x in BOOM_RX.finditer(text)]
    return out


# Aşama 3 (9 Ara): açılış/orta/final metinlerinde sayısız kalabalık yok; insanlar rakamla (two-twelve). "the (fleeing)
# people" gibi önceki rakamlı gruba dönüş serbest.
CROWD_RX = re.compile(r"\ba crowd\b|\bcrowds?\b|\bdozens\b|\bhundreds\b|\bmany people\b|\b(?:people|villagers|"
                      r"neighbors|bystanders|tourists|others|residents|onlookers|pedestrians)\b", re.IGNORECASE)
_NUM_BEFORE = re.compile(r"\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)(?:\s+[\w-]+){0,2}\s*$",
                         re.IGNORECASE)
_THE_BEFORE = re.compile(r"\bthe(?:\s+[\w-]+)?\s*$", re.IGNORECASE)


# Aşama 5a: ateş hortumu hikâye metinlerinde (açılış/orta/final) huniyi bozan kelimeler
FIRE_TORNADO_BAD_RX = re.compile(r"\b(?:smoke column|columns?|plumes?|pillars?|explosions?|explod\w*|blasts?)\b",
                                 re.IGNORECASE)
STORY_BAD = {"fire_tornado": FIRE_TORNADO_BAD_RX}


def story_bad(mod: str, text: str) -> list[str]:
    rx = STORY_BAD.get(MODES[mod].get("story_bad_rx") or "")
    return [f"huni dili dışı: {x.group(0)}" for x in rx.finditer(text or "")] if rx else []


def crowd_issues(text: str) -> list[str]:
    out = []
    for x in CROWD_RX.finditer(text or ""):
        pre = text[max(0, x.start() - 40):x.start()]
        if x.group(0).lower() in ("a crowd", "crowd", "crowds", "dozens", "hundreds", "many people") or not (
                _NUM_BEFORE.search(pre) or _THE_BEFORE.search(pre)):
            out.append(f"sayısız kalabalık: {x.group(0)}")
    return out


def history(records: list | None, mod: str) -> list[dict] | None:
    """Notion "Eksenler" ham kayıtlarından bu modun Hat 1 eksenleri (❌ İptal sayılmaz); okunamadıysa None."""
    import json
    if records is None:
        return None
    m = MODES[mod]
    out = []
    for rec in records:
        if ((rec or {}).get("status") or "") == CANCELLED:
            continue
        try:
            data = json.loads((rec or {}).get("eksenler") or "")
        except (TypeError, ValueError, AttributeError):
            continue
        axes = data.get("axes") if isinstance(data, dict) else None
        if (isinstance(axes, dict) and data.get("event") == m["event"] and axes.get("mod") == f"hat1_{mod}"
                and axes.get("surum") == SURUM):
            out.append({"cografya": axes.get("cografya"), "beat": axes.get("beat"), "arac": axes.get("arac"),
                        "shared": bool(rec.get("shared")), "kalici": bool(rec.get("kalici"))})
    return out


def shared_combos(hist: list[dict]) -> set[tuple]:
    """Aşama 4: paylaşılmış üretimlerin (coğrafya, beat, araç) birleşimi; bu modda bir daha seçilmez."""
    return {(h.get("cografya"), h.get("beat"), h.get("arac")) for h in hist if h.get("shared")}


def pick(mod: str, hist: list[dict], rng=None, geo: str | None = None) -> dict:
    import core.hit_prompts as hp
    banned = shared_combos(hist)
    hist = hp.div_live(hist)   # eski paylaşımlar ("kalici") yalnız kalıcı elemede
    seen = {x: [h.get(x) for h in hist if h.get(x)] for x in ("cografya", "beat", "arac")}
    geo_fixed = geo is not None
    vehs = list(vehicles(mod)) or [None]

    def open_combos(g):
        return [(b, v) for b in active_beats(mod, g) for v in vehs if (g, b, v) not in banned]
    if geo is None:
        geo = hp._div_pick(geos(mod), seen["cografya"], GEO_BLOCK, rng)
    beat = hp._div_pick(active_beats(mod, geo), seen["beat"], BEAT_BLOCK, rng)
    vehicle = hp._div_pick(list(vehicles(mod)), seen["arac"], VEHICLE_BLOCK, rng) if vehicles(mod) else None
    if (geo, beat, vehicle) in banned:   # Aşama 4: paylaşılmış birleşim bir daha seçilmez
        if not open_combos(geo) and not geo_fixed:
            pool = [g for g in geos(mod) if open_combos(g)]
            if pool:
                geo = hp._div_pick(pool, seen["cografya"], GEO_BLOCK, rng)
        combos_ = open_combos(geo)
        if combos_:
            beat = hp._div_pick(sorted({b for b, _ in combos_}), seen["beat"], BEAT_BLOCK, rng)
            vs = [v for b, v in combos_ if b == beat]
            vehicle = hp._div_pick(vs, seen["arac"], VEHICLE_BLOCK, rng) if vs != [None] else None
        else:
            import logging
            logging.getLogger("Hat1").warning(f"⚠️ Hat 1 {mod}: paylaşılmış birleşim elenemedi (aday yok): "
                                              f"{geo}/{beat}/{vehicle}")
    return {"geo": geo, "beat": beat, "vehicle": vehicle}


def lines(tb: dict) -> str:
    m = MODES[tb["mod"]]
    g = m["geos"][tb["geo"]]
    text = tb["prompt"]
    b = m["beats"][tb["beat"]]
    out = [
        f"Mod: {m['button']} · HAT 1 (hit birebir, dondurulmuş)",
        f"Sürüm: {SURUM}",
        m["source"],
        f"Coğrafya: {tb['geo']} {g['name']} ({g['region']})" + (" (menüden)" if tb.get("geo_menu") else " (🎲 rastgele)")
        + f" «{g['text']}»" + (f" · simge yapı: {g['landmark']} (arka planda, dokunulmaz)" if g.get("landmark") else ""),
        f"Beat yuvası ({m['slot']}): {tb['beat']} «{b['text'].format(vehicle=tb.get('vehicle'))}» · kanıt: {b['kanit']}",
        f"Araç: {tb['vehicle']}" if tb.get("vehicle") else None,
        f"Kamera: hit kamerası, yüksek ve sabit ({NEVER_FOLLOWS})",
        f"Kelime: {len(text.split())} (en fazla {MAX_WORDS}) · karakter: {len(text)} (en fazla {MAX_CHARS})",
        tb.get("axes_line"),
        m["check"],
    ]
    return "\n".join(x for x in out if x and x.strip())


def confirm_desc(mod: str) -> str:
    m = MODES[mod]
    act = ", ".join(active_beats(mod))
    return (f"HAT 1: hit'in Kie prompt'u cümle cümle birebir. Değişen yalnız coğrafya ve tek beat yuvası ({m['slot']}: "
            f"{act}). {m['source']}. Kamera yüksek ve sabit. Coğrafya, beat ve kelime sayısı ✋ Onay mesajında. "
            "Hikâye için GPT çağrılmaz.")


def build_scene(mod: str, records: list | None = None, rng=None, history_source: str = "bellek",
                geo: str | None = None) -> dict:
    """Sahne (GPT yok, normal hat yok). records = Notion "Eksenler" ham kayıtları (None = okunamadı: süreç hafızası).
    geo: menüden seçilen coğrafya (None = 🎲 Rastgele)."""
    import random
    import core.axes_history as ah
    import core.hit_prompts as hp
    from core.skeleton_pipeline import SKELETON_CAMERA
    if mod not in MODES:
        raise es.StructureError(f"Hat 1 modu yok: {mod}")
    m = MODES[mod]
    if geo is not None and geo not in m["geos"]:
        raise es.StructureError(f"{m['button']}: coğrafya yok ({geo})")
    r = rng or random
    hist = history(records, mod)
    if hist is None:
        hist = list(_MEMORY[mod])
    geo_menu = geo is not None
    ax = pick(mod, hist, r, geo)
    geo, beat, vehicle = ax["geo"], ax["beat"], ax["vehicle"]
    hp.div_remember(_MEMORY[mod], {"cografya": geo, "beat": beat, "arac": vehicle})
    st_text = story(mod, geo, beat, vehicle)
    tl = tail(mod, geo, beat, vehicle)
    text = f"{st_text} {tl}"
    beat_text = m["beats"][beat]["text"].format(vehicle=vehicle)
    a, b, c = es.SLICE_LABELS
    if m["labels"]:
        opening = st_text.split(f" {b}: ")[0][len(f"{a}: "):]
        mid_text = st_text.split(f" {b}: ")[1].split(f" {c}: ")[0]
        final_text = st_text.split(f" {c}: ")[1]
    else:
        opening, mid_text, final_text = st_text, "-", beat_text
    plain = " ".join(x for x in (opening, mid_text, final_text) if x != "-")
    slot_code = beat
    mid = (slot_code, mid_text) if m["slot"] == "orta" else ("HIT", mid_text)
    final = (slot_code, final_text) if m["slot"] == "final" else ("HIT", final_text)
    repeat = (f"coğrafya son {GEO_BLOCK}" + (" (menü seçimi, elenmedi)" if geo_menu else "") + f" · beat son {BEAT_BLOCK}"
              + (f" · araç son {VEHICLE_BLOCK}" if vehicle else "") + f" (geçmiş: {history_source}, iptaller sayılmaz)")
    g = m["geos"][geo]
    base_trace = {"pipeline": "creative", "structured": True, "domain": m["domain"], "event": m["event"],
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": g["text"],
                  "outcome": "-", "recent_count": 0}
    label = f"{m['button']} · HAT 1"
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=label, camera=f"hit kamerası, sabit ({NEVER_FOLLOWS})",
        opening=opening, mid=mid, final=final, plain=plain, vehicle=vehicle, spot=m["spot"],
        axes={"sürüm": SURUM, "coğrafya": f"{geo} {g['name']}" + (" (menü)" if geo_menu else ""), "beat": beat,
              "araç": vehicle, "kamera modu": "sabit"},
        repeat=repeat)
    trace = {**trace, "mode": f"hat1_{mod}", "surum": SURUM, "cografya": geo, "axes_source": history_source}
    tb = {"mod": mod, "event": m["event"], "surum": SURUM, "geo": geo, "geo_menu": geo_menu, "beat": beat,
          "vehicle": vehicle, "story": st_text, "suffix": tl, "prompt": text, "axes_line": axes_line}
    tb["lines"] = lines(tb)
    axes = {"spot": m["spot"], "view": None, "light": None, "vehicle": vehicle, "people": None,
            "beats": f"{m['tag']}:{geo}:{beat}", "mod": f"hat1_{mod}", "surum": SURUM, "kategori": m["notion_event"],
            "cografya": geo, "cografya_menu": geo_menu, "beat": beat, "arac": vehicle,
            "iskelet": f"{geo}|{beat}"}
    axes_json = ah.axes_json(m["event"], axes, {"cografya": []})
    structure = {CONFIG_KEY: tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {geo} {g['name']} · {label}",
                 "story_source": f"Hikâye: kod (hit birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": None, "kadraj": None,
                                  "beat_2": hp.donma_caption_beat(mid_text) if mid_text != "-" else None,
                                  "beat_3": hp.donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = issues(structure, {"prompt": text, "story": st_text, "style_suffix": tl})
    if problems:
        raise es.StructureError(f"{m['button']} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{m['domain']}|none|{m['event'].lower()}|{m['spot']}##{m['tag']}:{geo}:{beat}|{SKELETON_CAMERA}"
    return {"domain": m["domain"], "event": m["event"], "ship": None, "spot": m["spot"], "story": st_text,
            "plain_story": plain, "style_suffix": tl, "prompt": text, "combo_key": combo, "trace": trace,
            "structure": structure, "axes_json": axes_json, "notion_event": m["notion_event"]}


def issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin şablondan yeniden kurulanla birebir aynı mı + dondurulmuş cümleler +
    kapılar. Boş = gönder."""
    tb = structure.get(CONFIG_KEY) or {}
    mod = tb.get("mod")
    if mod not in MODES:
        return [f"Hat 1 modu geçersiz ({mod})"]
    m = MODES[mod]
    if tb.get("surum") != SURUM:
        return [f"{m['button']}: sürüm yok ({tb.get('surum')})"]
    try:
        want_story = story(mod, tb.get("geo"), tb.get("beat"), tb.get("vehicle"))
        want_tail = tail(mod, tb.get("geo"), tb.get("beat"), tb.get("vehicle"))
    except (es.StructureError, KeyError, TypeError) as e:
        return [str(e)]
    out = []
    if tb.get("beat") not in active_beats(mod, tb.get("geo")):
        out.append(f"beat aktif değil ({tb.get('beat')})")
    if info.get("style_suffix") != want_tail:
        out.append("stil eki hit şablonu değil")
    if info.get("story") != want_story:
        out.append("hikâye şablonla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    if text != f"{want_story} {want_tail}":
        out.append("prompt şablonla yeniden kurulanla birebir aynı değil")
    for s in frozen_sentences(mod):
        if s not in text:
            out.append(f"dondurulmuş cümle eksik: {s[:50]}")
    out += lint(mod, text)
    out += [f"beat: {x}" for x in beat_lint(mod, tb["beat"])]
    out += crowd_issues(want_story)
    out += story_bad(mod, want_story)
    if m["labels"]:
        for lab in es.SLICE_LABELS:
            if f"{lab}: " not in text:
                out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {MAX_WORDS})")
    if len(text) > MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {MAX_CHARS})")
    return out
