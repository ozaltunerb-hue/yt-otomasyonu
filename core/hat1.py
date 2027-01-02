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
CAMERA_KEY = "hat1_cam"      # 16 Ara: config: menüden seçilen kamera (yoksa 🎲 Rastgele)
MAX_WORDS = 230
MAX_CHARS = 1400
GEO_BLOCK = 2
BEAT_BLOCK = 1
VEHICLE_BLOCK = 1
# 22 Ara (madde 8): kül v11 odak binası yuvası; coğrafyada "focus" yoksa eski beyaz kilise metni
KUL_FOCUS_VARSAYILAN = ("a white church", "the church tower")
CANCELLED = "❌ İptal"
# 27 Ara (2): Kie'ye gönderilmeden önceki durumlar ("❌ Hata" yalnız Kie Task ID varsa gönderilmiş sayılır)
KIE_ONCESI_DURUMLAR = frozenset({"Başlatıldı", "Prompt Hazır", "✋ Onay Bekliyor", CANCELLED, "❌ Hata"})
NEVER_FOLLOWS = "the camera never pans, turns or follows"
LANDMARK_LINE_ESKI = "The {landmark} stays standing and untouched in the background."
# 16 Ara 2026 (Aşama 3b): simge yakın ve büyük (core/kamera_simge.LANDMARK_LINE, birebir; kısa hal yok)
LANDMARK_LINE = ("The {landmark} stands close and large right behind the action, filling a large part of the "
                 "background, clearly recognizable, standing and untouched.")
# 16 Ara 2026 (Aşama 2c): Hat 1 stil ekinde yoksa eklenen satır (hit'in kendi "Everything moves in real time, never in
# slow motion, people run at full speed." ifadesi aynı kural sayılır, tekrar eklenmez)
STYLE_LINE = "Real time, never slow motion, people run at full speed."
STYLE_LINE_WHY = "16 Ara (2c): stil ekine gerçek zaman satırı, olumsuz kısıtlardan önce"
# Sınır (230 kelime) aşılırsa önce bu talimatla eklenen MOD_EK kısalır: yer yarılması hit'i zaten ~220 kelime
LANDMARK_LINE_SHORT_ESKI = "The {landmark} stays untouched in the background."
LANDMARK_LINE_SHORT = LANDMARK_LINE
REGIONS = ("ABD", "Avrupa", "LatAm")
# 10 Ara 2026 (Bahadır), iki kalıcı kural (core/kamera_simge.py): hit kalıbı kalır ama kamera her üretimde farklı
# açıdan çeker (kamera yuvası {camera}: K1 hit kamerası, K2 karşı köşe aynı yükseklik, K3 daha yüksek/geride geniş +
# simge yapı) ve her aktif coğrafyanın setting metninde simge yapı arka planda geçer (uyuşmayan coğrafya "pasif").
KAMERA_YUVASI = "kamera yuvası (10 Ara: K1 hit kamerası, K2 karşı köşe, K3 yüksek ve geride)"
SURUM_KS = "h1-ks"   # Onay/Notion: kamera + simge yapı katmanı (SURUM aynen: eksen geçmişi kesintisiz)
CAMERA_BLOCK = 2   # 16 Ara (4a): son 2 üretimin kamerası + re-roll'un kamerası elenir (eski: 1)
# Hat 1 stil eki: hit'te "no person or face close to the camera" yoksa MOD_EK'e eklenir (insanlar orta/uzak mesafede)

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
    # 10 Ara (Bahadır, birebir verilen MOD_EK cümlesi): "slow-rolling" çamurun sıfatı, yuvarlanan araç değil
    "heyelan": ("The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like "
                "waves or white foam.",),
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
        "hit": HIT_ATES, "labels": True, "slot": "orta", "tail_start": "Handheld footage filmed",
        "replacements": (
            ("residential area of Greece,", "residential area of {geo},", "coğrafya yuvası"),
            ("Neighbors flee down the street below", "Six neighbors flee down the street below",
             "Aşama 3: rakamlı insan"),
            ("The pickup truck is shoved sideways as the huge base of the fire tornado sweeps past right behind it.",
             "{beat}", "beat yuvası (orta): hit ortası yasak fiil (shoved)"),
            ("on a rooftop terrace above a wooded residential area", "{camera}", KAMERA_YUVASI),
        ),
        "cameras": {
            "K1": "on a rooftop terrace above a wooded residential area",
            "K2": "on the rooftop terrace of a house on the opposite corner, at the same height, looking diagonally",
            "K3": "on a hillside terrace higher up and further back, the whole neighborhood and the {landmark} in view",
        },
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
            # 10 Ara: simge yapı zorunlu (setting metninde + landmark alanında); uyuşmayanlar pasif
            "A1": _geo("Los Angeles tepeleri", "ABD", "🇺🇸 Los Angeles",
                       "the Hollywood Hills of Los Angeles, Spanish-style houses among dry oaks below the Hollywood "
                       "Sign", landmark="Hollywood Sign",
                       eski="the California foothills, Spanish-style houses with red tile roofs among dry oaks, pickup "
                            "trucks"),
            "A2": _geo("Colorado Springs", "ABD", "🇺🇸 Colorado",
                       "Colorado Springs, log houses among pines below snowy Pikes Peak, pickup trucks",
                       landmark="summit of Pikes Peak",
                       eski="a Colorado mountain town, log houses among pines below snowy peaks, pickup trucks"),
            "A3": _geo("Teksas kasabası", "ABD", "🇺🇸 Teksas",
                       "a Texas Hill Country town, ranch houses near a tall white water tower, pickup trucks",
                       pasif="simge yapı yok (aday listesinde orman/kasaba simgesi yok)"),
            "A4": _geo("New England", "ABD", "🇺🇸 New England",
                       "a New England town, white clapboard houses and red barns near a white church steeple",
                       pasif="simge yapı yok"),
            "A5": _geo("Yunanistan (hit)", "Avrupa", "🇬🇷 Yunanistan",
                       "Greece, white houses with blue domes among pine trees, small cars and scooters",
                       pasif="aday listesinde Yunan simge yapısı yok"),
            "A6": _geo("Lizbon tepeleri", "Avrupa", "🇵🇹 Lizbon",
                       "the wooded hills of Lisbon, orange roofs among eucalyptus, the 25 de Abril Bridge in the "
                       "distance", landmark="25 de Abril Bridge",
                       eski="central Portugal, granite houses with orange roofs among eucalyptus, small cars",
                       pasif="10 Ara (2): A10 Sintra'ya dönüştü (köprü ormanlık tepelerden zorlama)"),
            "A7": _geo("Şili", "LatAm", "🇨🇱 Şili",
                       "central Chile, colorful tin-roof houses among pines with the Andes behind, pickup trucks",
                       pasif="aday listesinde Şili simge yapısı yok"),
            "A8": _geo("Washington", "ABD", "🇺🇸 Washington",
                       "a Washington State town, wooden houses among tall firs below snowy Mount Rainier",
                       landmark="peak of Mount Rainier"),
            "A9": _geo("Bavyera", "Avrupa", "🇩🇪 Bavyera",
                       "a Bavarian village, wooden chalets among pines below Neuschwanstein Castle, small cars",
                       landmark="Neuschwanstein Castle"),
            # 10 Ara (2) (Bahadır): A6 Lizbon yerine, metin birebir
            "A10": _geo("Sintra", "Avrupa", "🇵🇹 Sintra",
                        "the forested hills of Sintra, Portugal, stone villas among pines, with Pena Palace on the "
                        "hilltop in the background", landmark="Pena Palace"),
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
        "tail_start": "Handheld footage shot by a person standing",
        "replacements": (
            ("The advancing fire consumes an entire line of trees, their tops exploding into fiery embers, rising into "
             "the swirling sky.", "{beat}", "beat yuvası (final): hit finali (exploding) kapı istisnasıyla aktif, havuz F_HIT + F_CATI"),
            ("standing on a balcony of a hillside house overlooking", "standing on a balcony of a hillside house in "
             "{geo} overlooking", "coğrafya yuvası"),
            ("eye level, normal lens; slight hand shake, the camera pans to follow the wall of flames;",
             "high vantage, normal lens; slight hand shake, " + NEVER_FOLLOWS + ";", "kamera kuralı (eye level, pans)"),
            ("on a balcony of a hillside house in {geo} overlooking the street and the burning slope", "{camera}",
             KAMERA_YUVASI + " (coğrafya kamera cümlesinin içinde)"),
            ("No readable signs, text or flags.", STYLE_LINE + " No readable signs, text or flags.", STYLE_LINE_WHY),
        ),
        "cameras": {
            "K1": "on a balcony of a hillside house in {geo} overlooking the street and the burning slope",
            "K2": ("on a balcony of a house on the opposite corner of the street in {geo}, at the same height, looking "
                   "diagonally at the street and the burning slope"),
            "K3": ("on a balcony of a higher hillside house further back in {geo}, the whole street, the burning slope "
                   "and the {landmark} in view"),
        },
        "beats": {
            "F_HIT": {"text": "The advancing fire consumes an entire line of trees, their tops exploding into fiery "
                              "embers, rising into the swirling sky.", "active": True,
                      "kanit": "hit (19 Eki); kapı istisnası (KAPI_ISTISNALARI, 9 Ara (3))"},
            "F_CATI": {"text": "The flames reach the house right below the balcony and its roof caves in, a fountain "
                               "of sparks bursting up toward the camera.", "active": True,
                       "kanit": "23 Kas Hit kopyası orman v3, 8,5"},
        },
        "geos": {
            "O1": _geo("Los Angeles", "ABD", "🇺🇸 Los Angeles",
                       "a Los Angeles hillside suburb of red tile roofs below the Hollywood Sign",
                       landmark="Hollywood Sign", eski="a California hillside suburb of red tile roofs"),
            "O2": _geo("Colorado Springs", "ABD", "🇺🇸 Colorado", "a Colorado Springs suburb of log houses below "
                       "snowy Pikes Peak", landmark="summit of Pikes Peak", eski="a Colorado mountain town of log houses"),
            "O3": _geo("Teksas", "ABD", "🇺🇸 Teksas", "a Texas Hill Country town with a white water tower",
                       pasif="simge yapı yok"),
            "O4": _geo("New England", "ABD", "🇺🇸 New England", "a New England town with a white church steeple",
                       pasif="simge yapı yok"),
            "O5": _geo("Yunanistan", "Avrupa", "🇬🇷 Yunanistan", "a Greek village of white houses",
                       pasif="aday listesinde Yunan simge yapısı yok"),
            "O6": _geo("Portekiz", "Avrupa", "🇵🇹 Portekiz", "a Portuguese village of orange-roofed houses",
                       pasif="simge yapı yok (Lizbon köprüsü yanan yamaçla zorlama)"),
            "O7": _geo("Şili", "LatAm", "🇨🇱 Şili", "a Chilean town below the Andes",
                       pasif="aday listesinde Şili simge yapısı yok"),
            "O8": _geo("Washington", "ABD", "🇺🇸 Washington",
                       "a Washington State town of wooden houses below snowy Mount Rainier",
                       landmark="peak of Mount Rainier"),
            "O9": _geo("Big Sur", "ABD", "🇺🇸 Big Sur",
                       "a Big Sur hillside of wooden houses above the coast, Bixby Bridge in the distance",
                       landmark="Bixby Bridge"),
            "O10": _geo("Bavyera", "Avrupa", "🇩🇪 Bavyera",
                        "a Bavarian village of wooden chalets below Neuschwanstein Castle",
                        landmark="Neuschwanstein Castle"),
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
        "tail_start": "Handheld footage shot by a person standing",
        "replacements": (
            ("slams into a village street.", "slams into a village street in {geo}.", "coğrafya yuvası"),
            ("The deadly cloud crashes through, snapping street trees like twigs and toppling power poles, striking the "
             "ground with force.", "{beat}", "beat yuvası (orta, hit'te daha zayıf olan)"),
            ("on a hillside terrace above the village, high vantage looking down over the village street toward the "
             "erupting volcano", "{camera}", KAMERA_YUVASI),
            ("No readable signs, text or flags.", STYLE_LINE + " No readable signs, text or flags.", STYLE_LINE_WHY),
        ),
        "cameras": {
            "K1": ("on a hillside terrace above the village, high vantage looking down over the village street toward "
                   "the erupting volcano"),
            "K2": ("on the rooftop terrace of a house on the opposite corner, high vantage looking diagonally toward "
                   "the erupting volcano"),
            "K3": ("on a higher hillside terrace further back, high vantage over the whole village and the erupting "
                   "volcano, the {landmark} in view"),
        },
        "beats": {
            "M_HIT": {"text": "The deadly cloud crashes through, snapping street trees like twigs and toppling power "
                              "poles, striking the ground with force.", "active": True, "kanit": "hit (13 Eki)"},
            "M_DIREK": {"text": "One falls; right in front of him a power pole crashes across the road in sparks, and "
                                "he scrambles up and runs on.", "active": False, "kanit": None},
        },
        # 10 Ara (2) (Bahadır): "erupts" = simge patlayan volkanın kendisi (MOD_EK "stays untouched" satırı yok, K3
        # simgeyi ayrıca saymaz); "landmark_line" = coğrafyaya özel simge satırı (birebir verilen cümle)
        "cameras_erupts": {
            "K3": "on a higher hillside terrace further back, high vantage over the whole village and the erupting volcano",
        },
        "geos": {
            "V1": _geo("Hawaii (Big Island)", "ABD", "🇺🇸 Hawaii",
                       "a town of plantation houses and palm trees below Kīlauea on Hawaii's Big Island",
                       landmark="Kīlauea", erupts=True,
                       eski="a Hawaiian town of plantation houses and palm trees, the Diamond Head crater in the distance",
                       eski_landmark="Diamond Head crater (10 Ara (2): başka adada ve sönmüş, kaldırıldı)"),
            "V2": _geo("Washington", "ABD", "🇺🇸 Washington",
                       "a Washington State town of wooden houses among firs below the erupting Mount St. Helens",
                       landmark="peak of Mount Rainier",
                       landmark_line="Mount Rainier stands untouched far in the distance.",
                       eski="a Washington State town of wooden houses among firs, snowy Mount Rainier in the distance",
                       eski_landmark="peak of Mount Rainier (10 Ara (2): patlayan Mount St. Helens, Rainier asla "
                                     "patlamaz)"),
            "V3": _geo("Alaska", "ABD", "🇺🇸 Alaska", "an Alaskan town of colorful wooden houses and pickup trucks",
                       pasif="simge yapı yok"),
            "V4": _geo("Antigua Guatemala", "LatAm", "🇬🇹 Guatemala",
                       "Antigua Guatemala of colonial houses below the erupting Volcán de Fuego, Volcán de Agua in the "
                       "distance", landmark="cone of Volcán de Agua",
                       eski="Antigua Guatemala of colorful colonial houses, the cone of Volcán de Agua in the distance"),
            "V5": _geo("Ekvador", "LatAm", "🇪🇨 Ekvador",
                       "an Ecuadorian Andes town of white adobe houses with red tile roofs",
                       pasif="Cotopaxi patlayan volkanın kendisi olur (simge sağlam kalamaz)"),
            "V6": _geo("Sicilya", "Avrupa", "🇮🇹 Sicilya", "a Sicilian village of stone houses with terracotta roofs",
                       pasif="aday listesinde Sicilya simge yapısı yok"),
            "V7": _geo("Napoli", "Avrupa", "🇮🇹 Napoli", "Naples, with Mount Vesuvius erupting above the city",
                       landmark="Mount Vesuvius", erupts=True),
        },
        "mod_ek": "",
        "check": ("⚠️ Hit karşılaştırması: bulut ilk karede volkandan inip köy sokağına çarpıyor mu, volkan kadrajın üst "
                  "üçte birinde mi, kamera terasta sabit mi?"),
    },
    "sel": {
        "code": "h1s", "button": "⭐ Hit kopyası (ani sel)", "event": es.FLOOD, "domain": "urban_city_disasters",
        "notion_event": "Ani sel", "spot": "flat rooftop above a dense downtown street", "tag": "H1S",
        "source": "Kaynak: 30 Kas 09:54 UTC üretimi (30 Kas paylaşımı, ABD kıyı kasabası, 2.006.287), birebir",
        "hit": HIT_SEL, "labels": True, "slot": "final", "tail_start": "Handheld footage filmed",
        "replacements": (
            ("The surge lifts the parked cars and carries them down the street, crashing into each other.", "{beat}",
             "beat yuvası (final): hit finali (crashing into) kapı istisnasıyla aktif, havuz F_HIT + F2 + F3"),
            ("the floodwater always in frame", NEVER_FOLLOWS, "kamera kuralı (always in frame)"),
            ("Setting: a city district with wide asphalt roads, low wooden and brick houses, power lines, in driving "
             "rain", "Setting: {geo}, in driving rain", "coğrafya yuvası"),
            ("on a flat rooftop above a dense downtown street", "{camera}", KAMERA_YUVASI),
        ),
        "cameras": {
            "K1": "on a flat rooftop above a dense downtown street",
            "K2": ("on the flat rooftop of the building on the opposite corner of the street, at the same height, "
                   "looking diagonally down the street"),
            "K3": "on a higher rooftop further back, the whole flooded street and the {landmark} in view",
        },
        "beats": {
            "F_HIT": {"text": "The surge lifts the parked cars and carries them down the street, crashing into each "
                              "other.", "active": True, "kanit": "hit (30 Kas); kapı istisnası (KAPI_ISTISNALARI, 9 Ara (3))"},
            "F2": {"text": "The surge flips a parked car onto its roof and carries it down the street.", "active": True,
                   "kanit": "7 Ara Hit kopyası sel v1, 7,5-8"},
            "F3": {"text": "The surge tips a large box truck onto its side and pushes it along the street.",
                   "active": True, "kanit": "21 Kas Hit kopyası sel v1, 9; kapı istisnası (KAPI_ISTISNALARI, 9 Ara (3))"},
        },
        "geos": {
            "S1": _geo("New Orleans (hit kasabası)", "ABD", "🇺🇸 New Orleans (hit)",
                       "a New Orleans district with wide asphalt roads, low wooden and brick houses, power lines, St. "
                       "Louis Cathedral in the distance", landmark="St. Louis Cathedral",
                       eski="a city district with wide asphalt roads, low wooden and brick houses, power lines"),
            "S2": _geo("Miami", "ABD", "🇺🇸 Miami",
                       "a Miami district of pastel Art Deco buildings and palm trees, wide asphalt roads",
                       pasif="aday listesinde Miami simge yapısı yok"),
            "S3": _geo("Chicago", "ABD", "🇺🇸 Chicago",
                       "a Chicago district of brick buildings under elevated train tracks, wide asphalt roads, the "
                       "Willis Tower on the skyline", landmark="Willis Tower",
                       eski="a Chicago district of brick buildings under elevated train tracks, wide asphalt roads"),
            "S4": _geo("New York", "ABD", "🇺🇸 New York",
                       "a New York district of brownstone houses and yellow cabs, wide asphalt roads, the Empire State "
                       "Building on the skyline", landmark="Empire State Building",
                       eski="a New York district of brownstone houses and yellow cabs, wide asphalt roads"),
            "S5": _geo("Paris", "Avrupa", "🇫🇷 Paris",
                       "a Paris district of cream stone buildings with iron balconies, wide asphalt roads, the Eiffel "
                       "Tower in the distance", landmark="Eiffel Tower",
                       eski="a Paris district of cream stone buildings with iron balconies, wide asphalt roads"),
            "S6": _geo("Lizbon", "Avrupa", "🇵🇹 Lizbon",
                       "a Lisbon district of tiled houses with yellow trams, wide asphalt roads, the 25 de Abril Bridge "
                       "in the distance", landmark="25 de Abril Bridge",
                       eski="a Lisbon district of tiled houses with yellow trams, wide asphalt roads"),
            "S7": _geo("Buenos Aires", "LatAm", "🇦🇷 Buenos Aires",
                       "a Buenos Aires district of old stone buildings, wide asphalt roads, the Obelisco in the "
                       "distance", landmark="Obelisco",
                       eski="a Buenos Aires district of old stone buildings, wide asphalt roads"),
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
             # 31 Ara (Bahadır): ilk karede hortum karada ve yakın, insanlar zaten koşuyor (HORTUM_KACIS_H2 de değişti)
             "The tornado is already crossing from the quay onto the road across from the camera, tearing up spray and "
             "debris.",
             "İSTİSNA: 2 Ara araç kuralı (açılışta araç devrilmez), sonradan eklenen güvenlik satırı"),
            ("The tornado shoves the pickup truck sideways, crashing it into the stone quay's far curb.", "{beat}",
             "beat yuvası (orta): hit ortası yasak fiil (shoves, crashing into)"),
            ("the tornado always in frame", NEVER_FOLLOWS, "kamera kuralı (always in frame)"),
            ("Setting: a harbor town of colorful terraced houses along a stone quay with small sailboats.",
             "Setting: {geo}.", "coğrafya yuvası"),
            ("through an open upper-floor window across from a residential coastal street", "{camera}", KAMERA_YUVASI),
        ),
        "cameras": {
            "K1": "through an open upper-floor window across from a residential coastal street",
            "K2": ("through an open upper-floor window of the building on the opposite corner, at the same height, "
                   "looking diagonally along the coastal street"),
            "K3": ("through an open top-floor window of a taller building further back, the whole harbor and the "
                   "{landmark} in view"),
        },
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
                       "road", pasif="simge yapı yok"),
            "T2": _geo("New York limanı", "ABD", "🇺🇸 New York",
                       "a New York harbor waterfront of brick buildings and piers, wide quay road, the Statue of "
                       "Liberty in the distance", landmark="Statue of Liberty",
                       eski="a New York harbor waterfront of brick buildings and piers, wide quay road"),
            "T3": _geo("San Francisco", "ABD", "🇺🇸 San Francisco",
                       "a San Francisco waterfront of pastel houses on the hills, wide quay road, the Golden Gate "
                       "Bridge in the distance", landmark="Golden Gate Bridge",
                       eski="a San Francisco waterfront of pastel houses on the hills, wide quay road"),
            "T4": _geo("Florida", "ABD", "🇺🇸 Florida",
                       "a Florida harbor town of pastel Art Deco houses and palm trees, fishing boats, wide quay road",
                       pasif="aday listesinde Florida simge yapısı yok"),
            "T5": _geo("Renkli liman (hit)", "Avrupa", "🇪🇺 Renkli liman (hit)",
                       "a harbor town of colorful terraced houses along a stone quay with small sailboats",
                       pasif="hit limanı adsız, simge yapı yok"),
            "T6": _geo("Yunan adası", "Avrupa", "🇬🇷 Yunan adası",
                       "a Greek island harbor of white houses with blue domes and fishing boats, wide quay road",
                       pasif="aday listesinde Yunan simge yapısı yok"),
            "T7": _geo("Cartagena", "LatAm", "🇨🇴 Cartagena",
                       "a Cartagena harbor of colorful colonial houses with balconies and fishing boats, wide quay "
                       "road, the Clock Tower gate in the distance", landmark="Clock Tower gate",
                       eski="a Cartagena harbor of colorful colonial houses with balconies and fishing boats, wide "
                            "quay road"),
            "T8": _geo("Honolulu", "ABD", "🇺🇸 Honolulu",
                       "a Honolulu harbor of low pastel buildings and fishing boats, wide quay road, the Diamond Head "
                       "crater in the distance", landmark="Diamond Head crater"),
            "T9": _geo("San Juan", "LatAm", "🇵🇷 San Juan",
                       "an Old San Juan harbor of colorful colonial houses and fishing boats, wide quay road, El Morro "
                       "fortress in the distance", landmark="El Morro fortress"),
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
        "tail_start": "Handheld footage shot by a person standing",
        "replacements": (
            ("sweeps down a palm-lined coastal avenue,", "sweeps down a palm-lined coastal avenue of {geo},",
             "coğrafya yuvası"),
            ("The fierce twister launches bins and signage into the air, swirling debris still tumbling onward.",
             "{beat}", "beat yuvası (final, hit'te daha zayıf olan)"),
            ("eye level, normal lens; slight hand shake, the camera pans to follow the tornado;",
             "high vantage, normal lens; slight hand shake, " + NEVER_FOLLOWS + ";", "kamera kuralı (eye level, pans)"),
            ("on a high balcony across the street, overlooking the avenue", "{camera}", KAMERA_YUVASI),
            ("no white hazmat suits.", "no white hazmat suits. " + STYLE_LINE, STYLE_LINE_WHY + " (hit'te ayrı "
             "olumsuz satır yok: stil ekinin sonu)"),
        ),
        "cameras": {
            "K1": "on a high balcony across the street, overlooking the avenue",
            "K2": ("on a high balcony of the building on the opposite corner, at the same height, looking diagonally "
                   "along the avenue"),
            "K3": "on a rooftop terrace higher up and further back, overlooking the whole avenue and the {landmark}",
        },
        "beats": {
            "F_HIT": {"text": "The fierce twister launches bins and signage into the air, swirling debris still "
                              "tumbling onward.", "active": True, "kanit": "hit (17 Eki)"},
            "F1": {"text": "Right across the street, the tornado tears the roof off a building, the pieces flying past "
                           "the camera.", "active": True, "kanit": "17 Kas cadde Yaklaşma, 9"},
        },
        "geos": {
            "C1": _geo("Miami Beach", "ABD", "🇺🇸 Miami", "Miami Beach, pastel Art Deco hotels",
                       pasif="aday listesinde Miami simge yapısı yok"),
            "C2": _geo("Güney Kaliforniya", "ABD", "🇺🇸 Kaliforniya",
                       "a Southern California beach town, houses with red tile roofs",
                       pasif="simge yapı yok (Hollywood Sign sahil caddesinden görünmez)"),
            "C3": _geo("Hawaii", "ABD", "🇺🇸 Hawaii",
                       "Honolulu, low pastel hotels and surf shops, the Diamond Head crater behind",
                       landmark="Diamond Head crater", eski="Honolulu, low pastel hotels and surf shops"),
            "C4": _geo("Teksas körfezi", "ABD", "🇺🇸 Teksas", "Galveston, Texas, old brick storefronts and pickups",
                       pasif="simge yapı yok"),
            "C5": _geo("Rio", "LatAm", "🇧🇷 Rio",
                       "Rio de Janeiro, white apartment blocks, the Christ the Redeemer statue on the hill",
                       landmark="Christ the Redeemer statue", eski="Rio de Janeiro, white apartment blocks"),
            "C6": _geo("Lizbon", "Avrupa", "🇵🇹 Lizbon",
                       "Lisbon, tiled buildings and yellow trams, the 25 de Abril Bridge behind",
                       landmark="25 de Abril Bridge", eski="Lisbon, tiled buildings and yellow trams",
                       eski_landmark="red suspension bridge"),
            "C7": _geo("San Francisco", "ABD", "🇺🇸 San Francisco",
                       "San Francisco, the Golden Gate Bridge in the distance", landmark="Golden Gate Bridge"),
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
        "tail_start": "Handheld footage shot by a person standing",
        "replacements": (
            ("a busy avenue of Zurich with tram tracks and the Alps rising behind it", "a busy avenue of {geo}",
             "coğrafya yuvası"),
            ("People sprint away from its edges.", "Eight people sprint away from its edges.", "Aşama 3: rakamlı insan"),
            ("A tram brakes at the edge, tilts sideways and topples into the fissure in a burst of dust as more road "
             "breaks off.", "{beat}", "beat yuvası (orta)"),
            ("on the rooftop terrace of a corner building diagonally across the street", "{camera}", KAMERA_YUVASI),
        ),
        "cameras": {
            "K1": "on the rooftop terrace of a corner building diagonally across the street",
            "K2": "on the rooftop terrace of the opposite corner building at the same height",
            "K3": "on a higher rooftop terrace further back, the whole fissure and the {landmark} in view",
        },
        "beats": {
            "O_TRAM": {"text": "A tram brakes at the edge, tilts sideways and topples into the fissure in a burst of "
                               "dust as more road breaks off.", "active": True, "kanit": "hit (26 Kas)",
                       "geos": ("Y5", "Y8")},
            "O_BUS": {"text": "A city bus brakes at the edge, tilts sideways and topples into the fissure in a burst "
                              "of dust as more road breaks off.", "active": True, "kanit": "18 Kas yer yarılması v4, 8,5"},
            "O_SU": {"text": "A water main bursts and muddy water shoots up along the fissure.", "active": False,
                     "kanit": None},
        },
        "geos": {
            "Y1": _geo("San Francisco", "ABD", "🇺🇸 San Francisco", "San Francisco with the Golden Gate Bridge behind it",
                       landmark="Golden Gate Bridge", eski="San Francisco"),
            "Y2": _geo("Seattle", "ABD", "🇺🇸 Seattle", "Seattle with the Space Needle behind it",
                       landmark="Space Needle", eski="Seattle with glass towers"),
            "Y3": _geo("Chicago", "ABD", "🇺🇸 Chicago", "Chicago with the Willis Tower behind it",
                       landmark="Willis Tower", eski="Chicago with elevated train tracks and skyscrapers behind it"),
            "Y4": _geo("Los Angeles", "ABD", "🇺🇸 Los Angeles", "Los Angeles with the Hollywood Sign on the hills behind it",
                       landmark="Hollywood Sign", eski="Los Angeles with palm trees and low stucco buildings"),
            "Y5": _geo("Zürih (hit)", "Avrupa", "🇨🇭 Zürih (hit)", "Zurich with tram tracks and the Alps rising behind it",
                       pasif="Zürih'ten aday simge yapı görünmez (Matterhorn uzak)"),
            "Y6": _geo("Santiago", "LatAm", "🇨🇱 Santiago", "Santiago with the Andes rising behind it",
                       pasif="aday listesinde Şili simge yapısı yok"),
            "Y7": _geo("Buenos Aires", "LatAm", "🇦🇷 Buenos Aires", "Buenos Aires with the Obelisco behind it",
                       landmark="Obelisco", eski="Buenos Aires"),
            "Y8": _geo("Lizbon", "Avrupa", "🇵🇹 Lizbon", "Lisbon with tram tracks and the 25 de Abril Bridge behind it",
                       landmark="25 de Abril Bridge"),
            "Y9": _geo("Mexico City", "LatAm", "🇲🇽 Mexico City",
                       "Mexico City with the Angel of Independence column behind it",
                       landmark="Angel of Independence column"),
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
        "tail_start": "Handheld footage shot by a person standing",
        "replacements": (
            ("bursts through the drenched hillside village,", "bursts through {geo},", "coğrafya yuvası (ev tipi dahil)"),
            ("Villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks "
             "slams into houses, ripping through fences and sweeping away parked vehicles, chaos still unfolding.",
             "{beat}", "beat yuvası (final): araç ekseni {vehicle} (5c)"),
            ("eye level, normal lens; slight hand shake, the camera pans to follow the debris torrent;",
             "high vantage, normal lens; slight hand shake, " + NEVER_FOLLOWS + ";", "kamera kuralı (eye level, pans)"),
            ("on the high steps at the edge of the village square", "{camera}", KAMERA_YUVASI),
            ("No readable signs, text or flags.", STYLE_LINE + " No readable signs, text or flags.", STYLE_LINE_WHY),
        ),
        "cameras": {
            "K1": "on the high steps at the edge of the village square",
            "K2": "on the balcony of a house on the opposite corner of the village square, at the same height",
            "K3": "on a hillside terrace higher up and further back, the whole village and the {landmark} in view",
        },
        "beats": {
            "F_HIT": {"text": "Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, "
                              "logs, and rocks slams into houses, ripping through fences and sweeping away a parked "
                              "{vehicle}, chaos still unfolding.", "active": True,
                      "kanit": "hit (2 Eki); 'parked vehicles' → 'a parked {vehicle}' (5c araç çeşitliliği), "
                               "'Villagers' → 'Seven villagers' (Aşama 3)"},
        },
        "vehicles": ("pickup truck", "delivery van", "sedan", "school bus"),
        "geos": {
            "L1": _geo("Colorado", "ABD", "🇺🇸 Colorado",
                       "a drenched Colorado Springs hillside town of log cabins below Pikes Peak",
                       landmark="summit of Pikes Peak", eski="a drenched Colorado mountain town of log cabins"),
            "L2": _geo("Kaliforniya tepeleri", "ABD", "🇺🇸 Kaliforniya",
                       "the drenched Los Angeles hills of stucco houses with red tile roofs below the Hollywood Sign",
                       landmark="Hollywood Sign",
                       eski="the drenched California hills of stucco houses with red tile roofs"),
            "L3": _geo("Appalachia", "ABD", "🇺🇸 Appalachia",
                       "a drenched Appalachian town of white wooden houses with a church steeple",
                       pasif="simge yapı yok"),
            "L4": _geo("Washington", "ABD", "🇺🇸 Washington",
                       "a drenched Washington State hillside town of gray shingle houses below Mount Rainier",
                       landmark="peak of Mount Rainier",
                       eski="a drenched Washington State hillside town of gray shingle houses among firs"),
            "L5": _geo("İsviçre Alp köyü", "Avrupa", "🇨🇭 İsviçre",
                       "a drenched Swiss Alpine village of wooden chalets below the Matterhorn", landmark="Matterhorn",
                       eski="a drenched Swiss Alpine village of wooden chalets"),
            "L6": _geo("Brezilya yamaç mahallesi", "LatAm", "🇧🇷 Brezilya",
                       "a drenched Rio de Janeiro hillside neighborhood of brick houses below the Christ the Redeemer "
                       "statue", landmark="Christ the Redeemer statue",
                       eski="a drenched Brazilian hillside neighborhood of brick houses"),
            "L7": _geo("Kolombiya And kasabası", "LatAm", "🇨🇴 Kolombiya",
                       "a drenched Colombian Andes town of colorful colonial houses",
                       pasif="aday listesinde And kasabası simge yapısı yok"),
        },
        # 10 Ara: çamur akıntısı gerçekçilik satırı (dalga/köpük gibi görünmesin)
        "mod_ek": ("The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like "
                   "waves or white foam."),
        "check": ("⚠️ Hit karşılaştırması: çamur akıntısı ilk karede köyün ana caddesini nehre çeviriyor mu, insanlar "
                  "yukarı koşuyor mu, araç sürükleniyor mu, kamera merdivende yüksek ve sabit mi?"),
    },
    "dalga": {
        # 1 Oca 2027: h1d → h1w (22 Ara'da dolu aynı kodu aldı, dev dalga düğmesi dolu ekranını açıyordu)
        "code": "h1w", "button": "⭐ Hit kopyası (dev dalga)", "event": es.TIDAL, "domain": "urban_city_disasters",
        "notion_event": "Dev dalga", "spot": "coastal avenue behind a seawall", "tag": "H1D",
        "source": "Kaynak: 24 Eyl hit'i (1.419.930); Kie prompt'u kayıtta yok, Hit kalıbı · 24 Eylül v1 metni (D1+A1+F1)",
        "hit": HIT_DALGA, "labels": False, "slot": "final", "tail_start": "Handheld phone footage filmed from",
        "replacements": (
            ("the row of seafront shops and cafés with awnings", "{shops}", "coğrafya yuvası (dükkân sırası)"),
            ("in a grey British seaside town", "in {geo}", "coğrafya yuvası"),
            # 16 Ara (2b), TEK onaylı Hat 1 açılış değişikliği (ilk saniyeden aksiyon; yer tutucular aynen)
            ("A colossal tidal wave rises behind {shops} across the street in {geo} and crashes over their roofs into "
             "the street.", "In the very first frame a colossal tidal wave is already crashing over the roofs of "
             "{shops} directly across from the camera, big in frame, in {geo}, and pouring into the street.",
             "16 Ara (2b): açılış ilk saniyeden aksiyon (rises yasak kök); 31 Ara (Bahadır): dalga yakın ve büyük"),
            ("People watch from the rooftops across the street while others run along the street below.",
             "Five people watch from rooftops while six others already sprint along the street below.",
             "Aşama 3: rakamlı insan; 31 Ara (Bahadır): ilk karede zaten koşuyorlar"),
            ("Right below the balcony, the flood slams the cars against the building and tears away its ground-floor "
             "shopfronts.", "{beat}", "beat yuvası (final)"),
            ("the camera stays in place and turns slightly to follow the water", NEVER_FOLLOWS,
             "kamera kuralı (follow)"),
            ("a high balcony of a seafront building looking along the street, the balcony railing visible in the "
             "foreground", "{camera}", KAMERA_YUVASI),
            ("no face close to the camera", "no person or face close to the camera",
             "10 Ara gerçekçilik satırı (insanlar orta/uzak mesafede)"),
        ),
        "cameras": {
            "K1": ("a high balcony of a seafront building looking along the street, the balcony railing visible in the "
                   "foreground"),
            "K2": ("a high balcony of the building on the opposite corner, at the same height, looking diagonally "
                   "along the street, the balcony railing visible in the foreground"),
            "K3": ("a high balcony of a taller building further back, the whole street, the sea and the {landmark} in "
                   "view, the balcony railing in the foreground"),
        },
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
            "D1": _geo("New York", "ABD", "🇺🇸 New York", "a New York harbor street with the Statue of Liberty in the "
                       "distance", shops="the row of brick shops and diners", landmark="Statue of Liberty",
                       eski="a New York harbor street"),
            "D2": _geo("Miami Beach", "ABD", "🇺🇸 Miami", "Miami Beach",
                       shops="the row of pastel Art Deco hotels and cafés", pasif="aday listesinde Miami simge yapısı yok"),
            "D3": _geo("San Francisco", "ABD", "🇺🇸 San Francisco", "a San Francisco waterfront street with the Golden "
                       "Gate Bridge in the distance", shops="the row of pastel shops and cafés",
                       landmark="Golden Gate Bridge", eski="a San Francisco waterfront street"),
            "D4": _geo("New England", "ABD", "🇺🇸 New England", "a New England harbor town",
                       shops="the row of white clapboard shops", pasif="simge yapı yok"),
            "D5": _geo("İngiltere (hit)", "Avrupa", "🇬🇧 İngiltere (hit)", "a grey British seaside town",
                       shops="the row of seafront shops and cafés with awnings",
                       pasif="sahil kasabasından aday simge yapı görünmez (Big Ben Londra'da)"),
            "D6": _geo("Yunan adası", "Avrupa", "🇬🇷 Yunan adası",
                       "a Greek island town of white houses with blue domes", shops="the row of whitewashed tavernas",
                       pasif="aday listesinde Yunan simge yapısı yok"),
            "D7": _geo("Rio", "LatAm", "🇧🇷 Rio", "Rio de Janeiro with the Christ the Redeemer statue on the hill",
                       shops="the row of beachfront apartment blocks", landmark="Christ the Redeemer statue",
                       eski="Rio de Janeiro"),
            "D8": _geo("Honolulu", "ABD", "🇺🇸 Honolulu", "Waikiki in Honolulu with the Diamond Head crater in the "
                       "distance", shops="the row of beachfront hotels and surf shops", landmark="Diamond Head crater"),
            "D9": _geo("Lizbon", "Avrupa", "🇵🇹 Lizbon", "a Lisbon riverfront street with the 25 de Abril Bridge in the "
                       "distance", shops="the row of tiled shops and cafés", landmark="25 de Abril Bridge"),
        },
        "mod_ek": "",
        "check": ("⚠️ Hit karşılaştırması: dalga ilk karede dükkânların çatılarının üstünden caddeye çöküyor mu, "
                  "arabalar sürükleniyor mu, kamera balkonda sabit mi?"),
    },
}
# ── 16 Ara 2026 (Aşama 7a, Bahadır): 🌋 volkan bombası donmuş hit kopyası. Kaynak: Notion üretim kaydı
# 3f5d048d-625e-818e-9dbe-fc3ea785d84e (10 Eki 02:06 UTC, R4+T2; video 10 Eki, kayıtta 1.364.179 izlenme IG+FB),
# reports/hat1_hitler_2026-12-09.md ve dashboard_data/notion_runs.json ile bayt bayt aynı. Hit AYNEN; değişen yalnız
# coğrafya, simge ve kamera (kamera kuralı: "eye level", "pans to follow" yerine yüksek ve sabit). Beat yuvası hit'in
# kendi finali (tek aktif beat, değişmez).
HIT_BOMBA = (
    "0-4s: Glowing volcanic bombs streak down from the erupting volcano and slam into a village street, punching "
    "through roofs and igniting cars. Four people sprint away, dodging around the burning vehicles as the village "
    "transforms into a fiery maze. 4-9s: A projectile collides with a shop sign, sending it crashing down, narrowly "
    "missing a fleeing pedestrian. 9-15s: Another fiery boulder bounds along the street, smashing into a parked pickup "
    "truck, which erupts in flames. Handheld footage shot by a person standing on a rooftop terrace across the street, "
    "facing the erupting volcano, eye level, normal lens; slight hand shake, the camera pans to follow the glowing "
    "rocks, the erupting volcano always visible above the rooftops; no zoom, no cuts. Bystanders wear civilian clothes, "
    "never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, "
    "never glossy or CGI; no white hazmat suits. No readable signs, text or flags.")
MODES["bomba"] = {
    "code": "h1b", "button": "⭐ Hit kopyası (volkan bombası)", "event": es.VOLCANIC_BOMBS,
    "domain": "volcano_disasters", "notion_event": "Volkan bombaları", "spot": "rooftop terrace across the street",
    "tag": "H1B",
    "source": ("Kaynak: 10 Eki 02:06 UTC üretimi (Notion 3f5d048d-625e-818e-9dbe-fc3ea785d84e, 10 Eki paylaşımı, "
               "1.364.179), birebir"),
    "hit": HIT_BOMBA, "labels": True, "slot": "final", "tail_start": "Handheld footage shot by a person standing",
    "replacements": (
        ("slam into a village street,", "slam into a village street in {geo},", "coğrafya yuvası"),
        ("Another fiery boulder bounds along the street, smashing into a parked pickup truck, which erupts in flames.",
         "{beat}", "beat yuvası (final): tek aktif beat hit'in kendi finali (16 Ara: yalnız coğrafya/simge/kamera değişir)"),
        ("eye level, normal lens; slight hand shake, the camera pans to follow the glowing rocks,",
         "high vantage, normal lens; slight hand shake, " + NEVER_FOLLOWS + ",", "kamera kuralı (eye level, pans)"),
        ("on a rooftop terrace across the street, facing the erupting volcano", "{camera}", KAMERA_YUVASI),
        ("No readable signs, text or flags.", STYLE_LINE + " No readable signs, text or flags.", STYLE_LINE_WHY),
    ),
    "cameras": {
        "K1": "on a rooftop terrace across the street, facing the erupting volcano",
        "K2": "on the rooftop terrace of the building on the opposite corner, facing the erupting volcano",
    },
    "beats": {
        "F_HIT": {"text": "Another fiery boulder bounds along the street, smashing into a parked pickup truck, which "
                          "erupts in flames.", "active": True, "kanit": "hit (10 Eki, 1.364.179)"},
    },
    "geos": {
        "B1": _geo("Hawaii (Big Island)", "ABD", "🇺🇸 Hawaii",
                   "a town of plantation houses below Kīlauea on Hawaii's Big Island", landmark="Kīlauea",
                   erupts=True),
        "B2": _geo("Washington", "ABD", "🇺🇸 Washington",
                   "a Washington State town of wooden houses below the erupting Mount St. Helens",
                   landmark="Mount St. Helens", erupts=True),
        "B3": _geo("Napoli", "Avrupa", "🇮🇹 Napoli", "Naples, with Mount Vesuvius erupting above the city",
                   landmark="Mount Vesuvius", erupts=True),
        "B4": _geo("Antigua Guatemala", "LatAm", "🇬🇹 Guatemala",
                   "Antigua Guatemala of colonial houses below the erupting Volcán de Fuego, Volcán de Agua right "
                   "behind", landmark="cone of Volcán de Agua"),
    },
    "mod_ek": "",
    "check": ("⚠️ Hit karşılaştırması: ilk karede parlayan volkan bombaları köy sokağına düşüp çatıları delip geçiyor "
              "mu, arabalar tutuşuyor mu, volkan çatıların üstünde görünüyor mu, kamera yüksek ve sabit mi?"),
}
# ── 16 Ara 2026 (Bahadır, birleşik talimat) ─────────────────────────────────────────────────────────────────────────
# Aşama 4b: uzak "tüm kasaba" kamerası K3 (insanlar ve simge küçük kalıyordu) bütün Hat 1 modlarında pasif (metni
# "cameras" içinde durur, seçilmez). Aşama 4c: her modda iki YAKIN, yüksek, sabit kamera (K4 üçüncü kat balkonu tam
# karşıda, K5 hemen yandaki köşe binasının düz çatısı). Hit'in kamera cümlesinin dil yapısına uyar (yuva "filmed
# {camera}" / "standing {camera}"; hortumda pencere, kül bulutunda teras: hit stil eki pencere çerçevesi ve teras
# korkuluğundan söz ediyor). İkinci kat ve yer seviyesi yok; "the camera never pans, turns or follows" hit'in stil
# ekinde (NEVER_FOLLOWS) zaten var.
CAMERAS_PASIF = {"K3": "16 Ara (4b): uzak tüm kasaba kamerası, insanlar ve simge küçük kalıyor"}
_K4 = "on a third-floor balcony directly across the street from the action, looking slightly down"
_K5 = "on the flat rooftop of the corner building right beside the action, looking diagonally along the street"
_KAMERA_16ARA = {
    # ateş hortumu hit'i ~200 kelime: kısa yakın kameralar (K1 dokuz kelime; simge satırıyla sınır 230/1400)
    "ates": {"K2": "on the rooftop terrace of the house on the opposite corner",
             "K4": "on a third-floor balcony right across the street",
             "K5": "on the flat rooftop of the corner building right beside it"},
    "orman": {"K4": ("on a third-floor balcony in {geo} directly across the street from the action, looking slightly "
                     "down at the street and the burning slope"),
              "K5": ("on the flat rooftop of the corner building in {geo} right beside the action, looking diagonally "
                     "along the street at the burning slope")},
    "kul": {"K4": ("on a third-floor terrace directly across the village street from the action, looking slightly down "
                   "toward the erupting volcano"),
            "K5": ("on the flat rooftop terrace of the corner building right beside the action, looking diagonally "
                   "along the street toward the erupting volcano")},
    "sel": {"K4": _K4, "K5": _K5},
    "hortum": {"K4": ("through an open third-floor window directly across the street from the action, looking slightly "
                      "down"),
               "K5": ("through an open top-floor window of the corner building right beside the action, looking "
                      "diagonally along the quay")},
    "cadde": {"K4": _K4 + " at the avenue",
              "K5": ("on the flat rooftop of the corner building right beside the action, looking diagonally along the "
                     "avenue")},
    "yy": {"K4": _K4, "K5": _K5},
    "heyelan": {"K4": ("on a third-floor balcony directly across the main street from the action, looking slightly "
                       "down"),
                "K5": ("on the flat rooftop of the corner house right beside the action, looking diagonally along the "
                       "main street")},
    "bomba": {"K4": "on a third-floor balcony directly across the street from the action, facing the erupting volcano",
              "K5": "on the flat rooftop of the corner building right beside the action, facing the erupting volcano"},
    "dalga": {"K2": ("a high balcony on the opposite corner, looking diagonally along the street, the balcony "
                     "railing visible in the foreground"),
              "K4": ("a third-floor balcony directly across the street from the action, looking slightly down, the "
                     "balcony railing visible at the bottom"),
              "K5": "the flat rooftop of the corner building right beside the action, looking diagonally along the street"},
}
# Telegram kamera menüsü (Aşama 5): kısa Türkçe adlar
CAMERA_BUTTONS = {"K1": "Hit kamerası", "K2": "Karşı köşe", "K3": "Geniş (pasif)", "K4": "Balkon", "K5": "Köşe çatı"}
CAMERA_BUTTONS.update(__import__("core.kamera_simge", fromlist=["EYE_BUTTONS"]).EYE_BUTTONS)   # 17 Ara gece
# Aşama 3c: öncelikli coğrafyalar (yalnız olaya uyan modlara; simge yakın ve büyük). Aşama 3d: Rio metni.
_GEOS_16ARA = {
    # kül: V2 (Rainier, uzak simge) pasif; Washington, simge patlayan St. Helens'in kendisi olarak geri (Kīlauea gibi;
    # "en az yarısı ABD" kuralı korunur)
    "kul": {
        "V8": _geo("Washington", "ABD", "🇺🇸 Washington",
                   "a Washington State town of wooden houses among firs below the erupting Mount St. Helens",
                   landmark="Mount St. Helens", erupts=True),
    },
    "sel": {
        "S8": _geo("St. Louis", "ABD", "🇺🇸 St. Louis",
                   "a St. Louis riverfront district of brick warehouses, wide asphalt roads, the Gateway Arch right "
                   "behind", landmark="Gateway Arch"),
        "S9": _geo("Seattle", "ABD", "🇺🇸 Seattle",
                   "a Seattle district of brick buildings, wide asphalt roads, the Space Needle right behind",
                   landmark="Space Needle"),
        "S10": _geo("Mexico City", "LatAm", "🇲🇽 Mexico City",
                    "a Mexico City district of colonial stone buildings, wide asphalt roads, the Angel of Independence "
                    "column right behind", landmark="Angel of Independence column"),
    },
    "hortum": {
        "T10": _geo("Seattle", "ABD", "🇺🇸 Seattle",
                    "a Seattle waterfront of brick buildings and piers, wide quay road, the Space Needle right behind",
                    landmark="Space Needle"),
        "T11": _geo("Rio", "LatAm", "🇧🇷 Rio",
                    "a Rio de Janeiro harbor of colorful painted buildings and fishing boats, wide quay road, Sugarloaf "
                    "Mountain right behind", landmark="Sugarloaf Mountain"),
    },
    "dalga": {
        "D10": _geo("Seattle", "ABD", "🇺🇸 Seattle", "a Seattle waterfront street with the Space Needle right behind",
                    shops="the row of brick shops and seafood cafés", landmark="Space Needle"),
    },
}
_GEO_TEXT_16ARA = {   # (mod, coğrafya): yeni metin (eski metin "eski_16ara" altında)
    ("heyelan", "L6"): ("a drenched Rio de Janeiro hillside neighborhood of colorful painted concrete houses stacked up "
                        "the hillside below the Christ the Redeemer statue"),
}
# Simge yakın olamayan coğrafya: pasif (Rainier, patlayan St. Helens kasabasından ~80 km uzakta)
_GEOS_PASIF_16ARA = {("kul", "V2"): "16 Ara (3b): simge (Mount Rainier) patlayan St. Helens kasabasından yakın ve büyük "
                                    "görünemez",
                     # 16 Ara (3b): yeni simge satırıyla hiçbir kamerada 230 kelime / 1400 karaktere sığmıyor
                     ("kul", "V4"): "16 Ara (3b): yakın simge satırıyla sığmıyor (Antigua, uzun coğrafya metni)",
                     ("ates", "A10"): "16 Ara (3b): yakın simge satırıyla sığmıyor (Sintra, uzun coğrafya metni)"}
# Aşama 3d: ABD dışı coğrafyada "school bus" yerine "city bus" (araç ekseni)
NON_US_VEHICLE = {"school bus": "city bus"}


def _close_text(text: str) -> str:
    """Simge için uzak mesafe ifadesi yerine yakın ifade (Aşama 3b)."""
    return (text.replace(" in the distance", " right behind").replace(" on the far hill", " on the hill right behind"))


def _apply_16ara() -> None:
    for mod, m in MODES.items():
        for k in CAMERAS_PASIF:
            if k in m["cameras"]:
                m.setdefault("cameras_pasif", {})[k] = CAMERAS_PASIF[k]
        new = _KAMERA_16ARA.get(mod, {})
        m["cameras_eski"] = {k: m["cameras"][k] for k in new if k in m["cameras"]}   # kısaltılan K2 (sınır)
        m["cameras"].update(new)
        for gid, g in _GEOS_16ARA.get(mod, {}).items():
            m["geos"][gid] = g
        for gid, g in m["geos"].items():
            new = _GEO_TEXT_16ARA.get((mod, gid)) or _close_text(g["text"])
            if new != g["text"]:
                g["eski_16ara"] = g["text"]
                g["text"] = new
            if g.get("landmark_line"):   # coğrafyaya özel uzak satır: 3b kalıbı geçerli (eski satır kayıtta)
                g["landmark_line_eski"] = g.pop("landmark_line")
            if (mod, gid) in _GEOS_PASIF_16ARA:
                g["pasif"] = _GEOS_PASIF_16ARA[(mod, gid)]


_apply_16ara()

# ── 16 Ara 2026 (3) (Bahadır, test turu düzeltmeleri) ──────────────────────────────────────────────────────────────
# (1) 🌋 volkan bombası: hit metninde YALNIZ onaylı değişiklikler (bombalar ışık izi bırakmayan çatlakları parlayan koyu
#     taşlar, düşüşler terasın hemen altına, Seven people, final kamyonetin kaputunu ezer, alev/patlama yok). Orta (4-9
#     sn) aynen, yalnız "A projectile" -> "A glowing rock" (yasak kelime; Bahadır kararı). Sınır (230/1400) için
#     Bahadır kararı: açılıştaki "from the erupting volcano" çıktı (volkan kamera cümlesinde iki kez geçiyor) ve yakın
#     insan satırı kısa hâli (CLOSE_LINE_SHORT). K4 (balkon) / K5 (düz çatı) kameralarında "right below the terrace"
#     -> "right below the camera" (camera_fix). Eski final F_HIT pasif (metniyle durur); eski şablon parçaları
#     "replacements_16ara" altında.
BOMBA_FINAL_16ARA3 = ("Another glowing boulder bounds along the street and crushes the hood of a parked pickup truck "
                      "right below the terrace, its windshield shattering.")
BOMBA_STIL_16ARA3 = "No explosions, no fireballs, no mushroom clouds; impacts throw up dust, sparks and debris."
_BOMBA_REPLACEMENTS_16ARA3 = (
    ("Glowing volcanic bombs streak down from the erupting volcano and slam",
     "Dark volcanic rocks glowing at their cracks rain down, with no light trails behind them, and slam",
     "16 Ara (3): bombalar ışık izi bırakmaz (Seedance kuyruklu yıldız çiziyordu); 'from the erupting volcano' sınır"),
    ("punching through roofs and igniting cars.",
     "punching through roofs and igniting cars; the nearest rocks slam into the street right below the terrace.",
     "16 Ara (3): düşüşler kameraya yakın"),
    ("Four people sprint away", "Seven people sprint away", "16 Ara (3): insan sayısı"),
    ("A projectile collides", "A glowing rock collides", "16 Ara (3): 'projectile' yasak (Bahadır kararı)"),
)
# Volkan bombası metninde (hikâye + stil eki) geçemez. İstisna yalnız Bahadır'ın yazdırdığı iki olumsuz kalıp.
BOMBA_YASAK_RX = re.compile(r"\b(?:streak\w*|trails?|comets?|meteor\w*|fireballs?|projectiles?|erupts in flames|"
                            r"bursts? into flames|explod\w*|explosions?)\b", re.IGNORECASE)
BOMBA_YASAK_ISTISNA = ("with no light trails behind them", "No explosions, no fireballs, no mushroom clouds")


def bomba_yasak(text: str) -> list[str]:
    for s in BOMBA_YASAK_ISTISNA:
        text = (text or "").replace(s, " ")
    return [f"volkan bombası yasak kelime: {x.group(0)}" for x in BOMBA_YASAK_RX.finditer(text or "")]


def _apply_16ara3() -> None:
    m = MODES["bomba"]
    m["replacements_16ara"] = m["replacements"]
    m["replacements"] = m["replacements"] + _BOMBA_REPLACEMENTS_16ARA3
    m["beats"]["F_HIT"]["active"] = False
    m["beats"]["F_HIT"]["kanit"] += "; PASİF: 16 Ara (3) 'erupts in flames' yasak, yerine F_KAPUT"
    m["beats"]["F_KAPUT"] = {"text": BOMBA_FINAL_16ARA3, "active": True,
                             "kanit": "16 Ara (3) Bahadır onayı (hit finalinin alevsiz, kameraya yakın hâli)"}
    m["landmark_short"] = True   # sınır: CLOSE_LINE_SHORT (Bahadır kararı)
    m["camera_fix"] = (("right below the terrace", "right below the camera"),)
    m["camera_fix_word"] = "terrace"
    m["mod_ek_eski_16ara3"] = m["mod_ek"]
    m["mod_ek"] = BOMBA_STIL_16ARA3
    m["check_eski_16ara3"] = m["check"]
    m["check"] = ("⚠️ Hit karşılaştırması: ilk karede çatlakları parlayan koyu taşlar ışık izi bırakmadan köy sokağına "
                  "düşüyor mu, en yakınları terasın hemen altına çarpıyor mu, yedi kişi kaçıyor mu, finalde kaya "
                  "kamyonetin kaputunu ezip ön camı kırıyor mu (alev ve patlama yok), kamera yüksek ve sabit mi?")
    # (3) 🌊 dev dalga: F1 "Right below the balcony," balkon olmayan kamerada "Right below the camera," olur
    MODES["dalga"]["camera_fix"] = (("Right below the balcony,", "Right below the camera,"),)
    MODES["dalga"]["camera_fix_word"] = "balcony"
    # (2) St. Louis (Gateway Arch) bütün modlarda pasif: Seedance Arch'ı çizmiyor (16 Ara köprü testinde dikilitaş)
    MODES["sel"]["geos"]["S8"]["pasif"] = ST_LOUIS_PASIF


ST_LOUIS_PASIF = "16 Ara (3): Seedance Gateway Arch'ı çizmiyor (köprü testinde yerine dikilitaş çizdi)"
_apply_16ara3()

# ── 17 Ara 2026 (Bahadır): SİMGE KURALI (tüm aktif modlar, tek kural) ───────────────────────────────────────────────
# Simge insan yapımı, dünyaca tanınan, şehir merkezine yakın bir yapı; "close and large right behind the action,
# clearly recognizable and untouched". YASAK: dağ/tepe/volkan gibi doğal simgeler (Mount Rainier, Pikes Peak, Matterhorn,
# Diamond Head, Sugarloaf, Volcán de Agua) ve üzerinde okunur yazı olan simgeler (Hollywood tabelası: "No readable signs"
# ile çelişir). Onaylı liste dışındaki insan yapımı simgeler (St. Louis Cathedral, Obelisco, Angel of Independence, Clock
# Tower gate, El Morro) değişir ya da pasif; Pisa Kulesi kalır (Bahadır kararı). Volkan modlarında patlayan volkan
# simge değil olayın kendisi ("erupts", Bahadır kararı). İSTİSNA: Rio'da Christ the Redeemer kalır ama satırı "standing
# on the mountain peak high above the city, large and clearly recognizable, untouched" ("right behind the street"
# denince Seedance heykeli yere indiriyor); setting metninde simge için "right behind" yok. Eski coğrafyalar "pasif"
# altında metniyle durur; yerine gelenler yeni anahtarla (paylaşılmış birleşim elemesi eski simgeyle karışmasın).
SIMGE_RIO_SATIRI = ("The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and "
                    "clearly recognizable, untouched.")
SIMGE_RIO_PHRASE = "standing on the mountain peak high above the city, large and clearly recognizable, untouched"
SIMGE_YASAK_RX = re.compile(r"Mount Rainier|Pikes Peak|Hollywood Sign|Matterhorn|Diamond Head|Sugarloaf|"
                            r"Volcán de Agua|Neuschwanstein|Bixby Bridge|St\. Louis Cathedral|Obelisco|"
                            r"Angel of Independence|Clock Tower gate|El Morro", re.IGNORECASE)
_P17 = {
    "dogal": "17 Ara simge kuralı: doğal simge (dağ/tepe/krater) yasak; aynı bölgede onaylı simge gerçekçi değil",
    "yazi": "17 Ara simge kuralı: Hollywood tabelası okunur yazı ('No readable signs' ile çelişir)",
    "liste": "17 Ara simge kuralı: onaylı liste dışı simge",
    "sehir": "17 Ara simge kuralı: şehir merkezinde değil (şato / kıyı köprüsü)",
}
# Ateş hortumu (madde 2): coğrafya metinleri talimattan BİREBİR. Hit'in huni cümleleri aynen; coğrafya yuvası "residential
# area of Greece," -> "{geo}," (verilen metinler "a hillside neighborhood of ..." ile başlıyor: "residential area of a
# hillside neighborhood" olmasın). Simge setting'de zaten "close and large right behind"; MOD_EK satırı tekrar etmesin
# diye kısa kalıp (aynı kısıtın kalanı: clearly recognizable and untouched).
SIMGE_KISA_SATIR = "The {landmark} stays clearly recognizable and untouched."
_ATES_17ARA = {
    "A11": _geo("Los Angeles · Griffith", "ABD", "🇺🇸 Los Angeles",
                "a hillside neighborhood of Los Angeles among dry brush, the Griffith Observatory with its white domes on "
                "the ridge close and large right behind", landmark="Griffith Observatory"),
    "A12": _geo("Atina · Akropolis", "Avrupa", "🇬🇷 Atina",
                "a pine-covered hillside neighborhood of Athens, the Acropolis with the Parthenon close and large right "
                "behind", landmark="Acropolis"),
    "A13": _geo("Lizbon · Monsanto", "Avrupa", "🇵🇹 Lizbon",
                "a wooded hillside neighborhood of Lisbon by the Monsanto forest, the red 25 de Abril suspension bridge "
                "close and large right behind", landmark="25 de Abril suspension bridge"),
}
# Orman yangını: coğrafya kamera cümlesinin içinde ("a balcony of a hillside house in {geo} overlooking ..."), bu yüzden
# kısa hâl; yerler ateş hortumunun üç coğrafyası (Bahadır kararı: yangın modlarına Atina + Lizbon)
_ORMAN_17ARA = {
    "O11": _geo("Los Angeles · Griffith", "ABD", "🇺🇸 Los Angeles",
                "a Los Angeles neighborhood among dry brush, the Griffith Observatory right behind",
                landmark="Griffith Observatory"),
    "O12": _geo("Atina · Akropolis", "Avrupa", "🇬🇷 Atina",
                "a pine-covered Athens neighborhood, the Acropolis right behind", landmark="Acropolis"),
    "O13": _geo("Lizbon · Monsanto", "Avrupa", "🇵🇹 Lizbon",
                "Lisbon's Monsanto forest, the 25 de Abril Bridge right behind",
                landmark="25 de Abril Bridge"),
}
_GEOS_17ARA = {
    "ates": _ATES_17ARA,
    "orman": _ORMAN_17ARA,
    "sel": {
        "S11": _geo("Dallas", "ABD", "🇺🇸 Dallas",
                    "a Dallas district of low brick buildings, wide asphalt roads, Reunion Tower right behind",
                    landmark="Reunion Tower"),
        "S12": _geo("Rio", "LatAm", "🇧🇷 Rio",
                    "a Rio de Janeiro district of white apartment blocks, wide asphalt roads, below the Christ the "
                    "Redeemer statue", landmark="Christ the Redeemer statue", landmark_line=SIMGE_RIO_SATIRI),
    },
    "hortum": {
        "T12": _geo("Rio", "LatAm", "🇧🇷 Rio",
                    "a Rio de Janeiro harbor of colorful painted buildings and fishing boats, wide quay road, below the "
                    "Christ the Redeemer statue", landmark="Christ the Redeemer statue",
                    landmark_line=SIMGE_RIO_SATIRI),
    },
    "cadde": {
        "C8": _geo("Rio", "LatAm", "🇧🇷 Rio", "Rio de Janeiro, white apartment blocks, below the Christ the Redeemer "
                   "statue", landmark="Christ the Redeemer statue", landmark_line=SIMGE_RIO_SATIRI),
    },
    "heyelan": {
        "L8": _geo("Los Angeles · Griffith", "ABD", "🇺🇸 Los Angeles",
                   "the drenched Los Angeles hills of stucco houses with red tile roofs below the Griffith Observatory",
                   landmark="Griffith Observatory"),
        "L9": _geo("Rio yamaç mahallesi", "LatAm", "🇧🇷 Rio",
                   "a drenched Rio de Janeiro hillside neighborhood of colorful painted concrete houses stacked up the "
                   "hillside below the Christ the Redeemer statue", landmark="Christ the Redeemer statue",
                   landmark_line=SIMGE_RIO_SATIRI),
    },
    "dalga": {
        "D11": _geo("Rio", "LatAm", "🇧🇷 Rio", "Rio de Janeiro below the Christ the Redeemer statue",
                    shops="the row of beachfront apartment blocks", landmark="Christ the Redeemer statue",
                    landmark_line=SIMGE_RIO_SATIRI),
    },
}
_GEOS_PASIF_17ARA = {
    "ates": {"A1": _P17["yazi"], "A2": _P17["dogal"] + " (Pikes Peak)", "A8": _P17["dogal"] + " (Mount Rainier)",
             "A9": _P17["sehir"] + " (Neuschwanstein; ateş hortumu şatonun yanında gerçekçi değil)"},
    "orman": {"O1": _P17["yazi"] + "; yerine O11 Griffith", "O2": _P17["dogal"] + " (Pikes Peak)",
              "O8": _P17["dogal"] + " (Mount Rainier)", "O9": _P17["sehir"] + " (Bixby Bridge, Big Sur kıyısı)",
              "O10": _P17["sehir"] + " (Neuschwanstein)"},
    "sel": {"S1": _P17["liste"] + " (St. Louis Cathedral); yerine S11 Dallas",
            "S7": _P17["liste"] + " (Obelisco); yerine S12 Rio", "S10": _P17["liste"] + " (Angel of Independence)"},
    "hortum": {"T7": _P17["liste"] + " (Clock Tower gate)", "T8": _P17["dogal"] + " (Diamond Head)",
               "T9": _P17["liste"] + " (El Morro)", "T11": _P17["dogal"] + " (Sugarloaf); yerine T12 Rio istisnası"},
    "cadde": {"C3": _P17["dogal"] + " (Diamond Head)", "C5": "17 Ara: Rio istisna cümlesi; yerine C8"},
    "heyelan": {"L1": _P17["dogal"] + " (Pikes Peak)", "L2": _P17["yazi"] + "; yerine L8 Griffith",
                "L4": _P17["dogal"] + " (Mount Rainier)", "L5": _P17["dogal"] + " (Matterhorn)",
                "L6": "17 Ara: Rio istisna cümlesi; yerine L9"},
    "dalga": {"D7": "17 Ara: Rio istisna cümlesi; yerine D11", "D8": _P17["dogal"] + " (Diamond Head)"},
    "bomba": {"B4": _P17["dogal"] + " (ikinci simge Volcán de Agua; zaten sığmıyordu)"},
}


def _apply_17ara() -> None:
    a = MODES["ates"]
    a["replacements_16ara"] = a["replacements"]
    a["replacements"] = tuple(("into a residential area of Greece,", "into {geo},", r[2] + " (17 Ara: yer metni "
                               "'a hillside neighborhood of ...' ile başlar)") if r[0] == "residential area of Greece,"
                              else r for r in a["replacements"])
    assert a["replacements"] != a["replacements_16ara"]
    for mod, new in _GEOS_17ARA.items():
        for gid, g in new.items():
            assert gid not in MODES[mod]["geos"], (mod, gid)
            MODES[mod]["geos"][gid] = g
    for gid in _ATES_17ARA:
        MODES["ates"]["geos"][gid]["landmark_line"] = SIMGE_KISA_SATIR.format(landmark=_ATES_17ARA[gid]["landmark"])
    for mod, pas in _GEOS_PASIF_17ARA.items():
        for gid, why in pas.items():
            g = MODES[mod]["geos"][gid]
            if g.get("pasif"):
                g["pasif_eski_17ara"] = g["pasif"]
            g["pasif"] = why


_apply_17ara()

# ── 17 Ara 2026 (Bahadır, madde 5): ☄️ METEOR Hat 1 (yeni dondurulmuş hit). Kaynak: Notion üretim kaydı
# 408d048d-625e-8159-a0da-fa7d1a7ecfb2 (29 Eki 10:58 UTC, 0720c52, W1+X1, Kie task e878faa4...; paylaşım 30 Eki "It hit
# the sea just off the coast", 441.905 izlenme, Notion notu "test 3, 9/10"). Kie'ye giden prompt BİREBİR; yalnız üç
# değişiklik: (a) açılış çarpma anıyla (gökte iz bırakarak gelme yok), (b) ortada dev dalga kıyıya vurup sahil yolunu ve
# arabaları süpürür (hit'in şok dalgası ortası pasif), (c) coğrafya menüsü M1-M4 (setting yuvası). Kamera: hit kamerası
# K1 + diğer Hat 1 modları gibi K2/K4/K5 (K3 pasif) ve Telegram kamera menüsü.
HIT_METEOR = (
    "0-4s: A blazing meteor tears across the sky trailing fire and smoke and slams into the sea just off the coast, "
    "erupting in a blinding flash and a towering column of water and steam. Four people run off right below. 4-9s: The "
    "shockwave hits the shore, snapping palm trees and ripping roof tiles off the villas. 9-15s: The falling water "
    "column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks. Handheld footage from the "
    "high terrace of a seafront villa, looking out over the promenade and the open sea; the impact point is visible "
    "offshore from the first second; slight hand shake, the camera stays fixed on the bay, never tilting down or "
    "descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: modern glass houses "
    "stepped down a green hillside, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat "
    "suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No "
    "readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, "
    "never a brown tsunami wall; every hit leaves lasting damage.")
METEOR_ACILIS_17ARA = ("In the very first frame a blazing meteor strikes the sea just off the coast, a huge column of "
                       "water bursting into the sky.")
METEOR_ORTA_17ARA = ("A giant wave slams onto the shore and sweeps across the coastal road, carrying the parked cars "
                     "away.")
MODES["meteor"] = {
    "code": "h1m", "button": "⭐ Hit kopyası (meteor)", "event": es.METEOR, "domain": "meteor_disasters",
    "notion_event": "Meteor denize düşer", "spot": "high terrace of a seafront villa", "tag": "H1M",
    "source": ("Kaynak: 29 Eki 10:58 UTC üretimi (Notion 408d048d-625e-8159-a0da-fa7d1a7ecfb2, 30 Eki paylaşımı, "
               "441.905), birebir + 17 Ara üç değişiklik"),
    "hit": HIT_METEOR, "labels": True, "slot": "orta", "tail_start": "Handheld footage from",
    "landmark_short": True,   # yakın insan satırı kısa hâli (hit'te "no person, face or tall building close" zaten var)
    "replacements": (
        ("A blazing meteor tears across the sky trailing fire and smoke and slams into the sea just off the coast, "
         "erupting in a blinding flash and a towering column of water and steam.", METEOR_ACILIS_17ARA,
         "17 Ara (a): ilk cümle çarpma anı; gökyüzünde iz bırakarak gelme yok"),
        ("The shockwave hits the shore, snapping palm trees and ripping roof tiles off the villas.", "{beat}",
         "17 Ara (b): beat yuvası (orta): dev dalga kıyıya vurur, sahil yolunu ve arabaları süpürür"),
        ("the high terrace of a seafront villa, looking out over the promenade and the open sea", "{camera}",
         KAMERA_YUVASI),
        ("Setting: modern glass houses stepped down a green hillside, overcast grey sky.",
         "Setting: {geo}, overcast grey sky.", "17 Ara (c): coğrafya yuvası"),
    ),
    "cameras": {
        "K1": "the high terrace of a seafront villa, looking out over the promenade and the open sea",
        "K2": "the high terrace of the neighboring seafront building, looking diagonally over the promenade and the sea",
        "K3": "a hillside terrace higher up and further back, the whole coast and the {landmark} in view",
        "K4": "a third-floor balcony right above the coastal road, looking out over the promenade and the open sea",
        "K5": "the rooftop of the corner building on the promenade, looking diagonally along the coast",
    },
    "cameras_pasif": dict(CAMERAS_PASIF),
    "beats": {
        "M_HIT": {"text": "The shockwave hits the shore, snapping palm trees and ripping roof tiles off the villas.",
                  "active": False, "kanit": "hit (30 Eki, 441.905); PASİF: 17 Ara (b) yerine dev dalga"},
        "M_DALGA": {"text": METEOR_ORTA_17ARA, "active": True, "kanit": "17 Ara (b) Bahadır talimatı"},
    },
    "geos": {
        "M1": _geo("Rio · Copacabana", "LatAm", "🇧🇷 Rio · Copacabana",
                   "Copacabana in Rio de Janeiro, white high-rises along the beach, below the Christ the Redeemer "
                   "statue", landmark="Christ the Redeemer statue", landmark_line=SIMGE_RIO_SATIRI),
        "M2": _geo("Sydney · Opera House", "Okyanusya", "🇦🇺 Sydney",
                   "Sydney Harbour, the Sydney Opera House close and large right behind", landmark="Sydney Opera House",
                   landmark_line=SIMGE_KISA_SATIR.format(landmark="Sydney Opera House")),
        "M3": _geo("Los Angeles · Santa Monica", "ABD", "🇺🇸 Los Angeles · Santa Monica",
                   "Santa Monica beach in Los Angeles, the Santa Monica Pier with its Ferris wheel close and large "
                   "right behind", landmark="Santa Monica Pier",
                   landmark_line=SIMGE_KISA_SATIR.format(landmark="Santa Monica Pier")),
        "M4": _geo("Lizbon · 25 de Abril", "Avrupa", "🇵🇹 Lizbon",
                   "the Lisbon riverfront, the red 25 de Abril Bridge close and large right behind",
                   landmark="25 de Abril Bridge", landmark_line=SIMGE_KISA_SATIR.format(landmark="25 de Abril Bridge")),
    },
    "mod_ek": "",
    "check": ("⚠️ Hit karşılaştırması: ilk karede meteor denize çarpıp dev su sütunu yükseliyor mu (gökte iz bırakarak "
              "gelme yok), ortada dev dalga sahil yolunu ve arabaları süpürüyor mu, finalde beyaz köpüklü sel "
              "promenada çöküp kioskları kırıyor mu, simge büyük ve sağlam mı, kamera yüksek ve sabit mi?"),
}

# ── 17 Ara 2026 gece (Bahadır, madde 2): 🔥 ATEŞ HORTUMU · ŞEHİR KENARI (Hat 1 adı aynı) ────────────────────────────
# Hit'in huni cümleleri BİREBİR ("A colossal spinning fire tornado, a twisting funnel several times taller than the
# houses and trees, tears out of a burning forest into {yer}, its wide base engulfing the houses.", "A rotating funnel
# of flame with orbiting debris, never a straight plume or explosion.", MOD_EK "The fire tornado is a visibly rotating
# funnel of bright flame, never a smoke column."). Sahne artık tepe mahallesi değil: mekân ekseni S1-S3 (her üretimde
# değişir, son 2 tekrar etmez). Eksen Hat 1'in "araç" yuvasında taşınır (tekrar önleme, paylaşılmış birleşim elemesi ve
# sığma koruması onu zaten tanıyor); Onay'da ve Notion'da "sahne" adıyla görünür. Coğrafya yalnız şehir + yakın simge.
# Orta (4-9 sn) ve final (9-15 sn) havuzları tek yuvada (M×F = 6 birleşim, "M1F2" gibi). İlk cümle "already moving
# down": huni yerinde dönmez, ilerler. Patlama ve mantar bulutu yok (stil ekinde ayrıca). Eski sürüm (tepe mahallesi,
# A11-A13, M_AGAC) pasif olarak metniyle durur: replacements_17ara / cameras_eski_17ara_gece.
ATES_SEHIR_SCENES = {   # yer metinleri kısa: huni cümlesi "tears out of a burning forest into {yer}" ormanı, ilk kare cümlesi
    # "parked cars and shop awnings" dükkânları ve arabaları zaten söylüyor
    "S1": {"place": "boulevard", "ad": "geniş bulvar, dükkânlar, park etmiş arabalar, sonda yanan çam ormanı",
           "text": "a wide boulevard at the edge of {city}, {landmark}"},
    "S2": {"place": "square", "ad": "meydan, kafeler ve trafik, arkada yanan tepeler",
           "text": "a café-lined square at the edge of {city}, burning hills beyond, {landmark}"},
    "S3": {"place": "intersection", "ad": "yoğun kavşak, trafik ışıkları, kenarda benzinlik",
           "text": "a traffic-light intersection with a gas station at the edge of {city}, {landmark}"},
}
ATES_SEHIR_OPENING = ("In the very first frame the fire tornado is already moving down the {place} toward the camera, "
                      "its base tearing through parked cars and shop awnings.")
ATES_SEHIR_PEOPLE = "Eight people and several cars flee at full speed toward and past the camera."
ATES_SEHIR_MIDS = {   # sığma için kısa (talimat: sığmazsa orta/final kısalır)
    "M1": "The funnel hurls a parked car through the air.",
    "M2": "The funnel rips a shop's awning and roof off, raining burning debris.",
    "M3": "A burning power pole falls in front of the fleeing people.",
}
ATES_SEHIR_FINALS = {
    "F1": "The funnel comes very close, burning debris flying past the camera.",
    "F2": "The funnel flips a city bus and drags it.",
}
ATES_SEHIR_GEOS = {
    "A21": _geo("Los Angeles · Griffith", "ABD", "🇺🇸 Los Angeles",
                "the Griffith Observatory close and large right behind", landmark="Griffith Observatory",
                city="Los Angeles"),
    "A22": _geo("Atina · Akropolis", "Avrupa", "🇬🇷 Atina",
                "the Acropolis close and large right behind", landmark="Acropolis", city="Athens"),
    "A23": _geo("Lizbon · 25 de Abril", "Avrupa", "🇵🇹 Lizbon",
                "the 25 de Abril Bridge close and large right behind", landmark="25 de Abril Bridge", city="Lisbon"),
}
ATES_SEHIR_CAMERAS = {   # yüksek kameralar aynı konumlar; "wooded residential area" şehir kenarına uydu
    "K1": "on a rooftop terrace above the street",
    "K2": "on the opposite corner's rooftop terrace",
    "K4": "on a third-floor balcony across the street",
    "K5": "on the flat rooftop right beside it",
}
ATES_SEHIR_STIL = "No mushroom clouds."   # patlama yasağı hit cümlesinde ("never a straight plume or explosion")


def _apply_17ara_gece() -> None:
    a = MODES["ates"]
    a["replacements_17ara"] = a["replacements"]
    a["replacements"] = (
        ("0-4s: A colossal spinning fire tornado", "0-4s: " + ATES_SEHIR_OPENING + " A colossal spinning fire tornado",
         "17 Ara gece: ilk kare, huni ilerliyor ({place} = sahne)"),
        ("into a residential area of Greece,", "into {geo},", "coğrafya + sahne yuvası (17 Ara gece: şehir kenarı)"),
        ("Neighbors flee down the street below as cars speed away past them.", ATES_SEHIR_PEOPLE,
         "17 Ara gece: insan cümlesi (talimattan birebir)"),
        ("The pickup truck is shoved sideways as the huge base of the fire tornado sweeps past right behind it. 9-15s: "
         "A wooden garage beside a house across the street bursts apart, burning boards spiraling up.", "{beat}",
         "17 Ara gece: orta + final yuvası (M1-M3 × F1-F2)"),
        ("on a rooftop terrace above a wooded residential area", "{camera}", KAMERA_YUVASI),
        # sığma (230/1400): talimattaki insan cümlesi ("flee at full speed toward and past the camera") aynı kısıtı
        # söylüyor; kamera cümlesindeki ve stil ekindeki tekrar çıktı (16 Ara köprüdeki birleşimle aynı yöntem)
        (", people and cars fleeing below;", ";", "17 Ara gece: tekrar (insan cümlesi)"),
        ("Everything moves in real time, never in slow motion, people run at full speed.",
         "Everything moves in real time, never in slow motion.", "17 Ara gece: tekrar (insan cümlesi)"),
    )
    a["cameras_eski_17ara_gece"] = {k: a["cameras"][k] for k in ATES_SEHIR_CAMERAS}
    a["cameras"].update(ATES_SEHIR_CAMERAS)
    for b in a["beats"].values():
        if b["active"]:
            b["active"] = False
            b["pasif"] = "17 Ara gece: şehir kenarı sürümü (orta + final havuzu)"
            b["kanit"] = f"{b.get('kanit') or ''} · PASİF: 17 Ara gece şehir kenarı sürümü".lstrip(" ·")
    for mk, mt in ATES_SEHIR_MIDS.items():
        for fk, ft in ATES_SEHIR_FINALS.items():
            a["beats"][mk + fk] = {"text": f"{mt} 9-15s: {ft}", "active": True, "orta": mk, "final": fk,
                                   "kanit": "17 Ara gece talimatı (şehir kenarı orta/final havuzu)"}
    for gid, g in a["geos"].items():
        if not g.get("pasif"):
            g["pasif"] = "17 Ara gece: şehir kenarı sürümü (yerine A21-A23, sahne ekseni S1-S3)"
    a["geos"].update(ATES_SEHIR_GEOS)
    for gid, g in ATES_SEHIR_GEOS.items():   # simge yer metninde "close and large right behind": kısa satır
        g["landmark_line"] = SIMGE_KISA_SATIR.format(landmark=g["landmark"])
    a["scenes"] = ATES_SEHIR_SCENES
    a["vehicles"] = tuple(ATES_SEHIR_SCENES)
    a["vehicle_block"] = 2   # sahne son 2 tekrar etmez
    a["slot_eski_17ara_gece"] = a["slot"]
    a["slot"] = "orta+final"
    a["mod_ek_eski_17ara_gece"] = a["mod_ek"]
    a["mod_ek"] = f"{a['mod_ek']} {ATES_SEHIR_STIL}"
    a["spot"] = "rooftop terrace above a street at the edge of the city"
    a["source"] = ("Ateş hortumu şehir kenarı (17 Ara gece) · kaynak: 26 Kas 10:15 UTC üretimi (28 Kas paylaşımı, "
                   "Yunanistan, 508.005), huni cümleleri birebir; sahne S1-S3, orta M1-M3, final F1-F2")
    a["check"] = ("⚠️ Hit karşılaştırması: ilk karede dönen dev huni caddede kameraya doğru ilerliyor mu (yerinde "
                  "dönmüyor), tepesi kesilmiyor mu, sekiz kişi ve arabalar kameraya doğru kaçıyor mu, simge yakın ve "
                  "büyük mü, patlama yok mu?")


_apply_17ara_gece()

# ── 17 Ara 2026 sabah (Bahadır): meteor + ateş hortumu düzeltmeleri ─────────────────────────────────────────────────
# ☄️ METEOR (Sidney testi: olay başlamadan denizde araba yüzüyordu, dalgadaki arabalar oyuncak gibiydi): orta cümleden
# "carrying the parked cars away" çıktı; stil ekine boş deniz cümlesi; New York (simge suyun içinde, kamera denize
# bakıyor) eklendi; Rio pasif (Christ the Redeemer karada, denize bakan kameranın arkasında kalıyor).
METEOR_ORTA_17ARA_SABAH = "A giant wave slams onto the shore and floods the coastal road."
METEOR_DENIZ_BOS = "The sea is empty open water, no cars, boats or objects floating in it."
METEOR_GEO_NY = _geo("New York · Özgürlük Anıtı", "ABD", "🇺🇸 New York",
                     "New York Harbor, the Statue of Liberty close and large right behind", landmark="Statue of Liberty",
                     landmark_line=SIMGE_KISA_SATIR.format(landmark="Statue of Liberty"))
METEOR_RIO_PASIF = ("17 Ara sabah: kamera denize bakıyor, Christ the Redeemer karada, kameranın arkasında kalıyor "
                    "(yön sorunu)")
# 🔥 ATEŞ HORTUMU şehir kenarı (LA testi: ilk 4 sn huni uzaktaydı, tepesi mantar bulutu gibiydi): ilk cümlede mesafe,
# stil ekinde huni tepesi duman bulutuna karışır. Kamera-sahne eşleşmesi: G1 benzinlik marketi yalnız S3 kavşak
# (benzinlikli) ve S1 bulvar ile, S2 meydan ile asla (re-roll'da G1 seçiliyse S2 elenir).
ATES_SEHIR_OPENING_17ARA_GECE = ATES_SEHIR_OPENING
ATES_SEHIR_OPENING = ("In the very first frame the fire tornado is already moving down the {place} toward the camera, "
                      "only one block away, its base tearing through parked cars and shop awnings.")
ATES_HUNI_TEPE = "The funnel's top merges into the dark smoke cloud, never a mushroom-shaped cap."
# Sığma (Bahadır onayı, 17 Ara sabah): iki eklemeyle 360 birleşimin 321'i 230'u aşıyordu (en uzun 247; orta+final
# hariç metin 223). İki TEKRAR birleşti (kısıt kalkmadı): (1) "No mushroom clouds." çıktı, yeni huni tepesi cümlesi
# "never a mushroom-shaped cap" aynı yasağı söylüyor; (2) yüksek kameralarda "no person or face close to the camera"
# çıktı: insan cümlesi "flee ... toward and past the camera" ile çelişiyordu (göz hizasında zaten yoktu). Orta ve
# final kısaldı (huni, ilk kare, insan ve simge cümlelerine dokunulmadı).
ATES_SEHIR_MIDS_17ARA_GECE = dict(ATES_SEHIR_MIDS)
ATES_SEHIR_FINALS_17ARA_GECE = dict(ATES_SEHIR_FINALS)
ATES_SEHIR_MIDS = {
    "M1": "The funnel hurls a car skyward.",
    "M2": "The funnel rips a roof off.",
    "M3": "A burning power pole falls.",
}
ATES_SEHIR_FINALS = {
    "F1": "Debris flies past the camera.",
    "F2": "The funnel flips a bus.",
}
ATES_YAKIN_INSAN = ("no zoom, no cuts, no person or face close to the camera.", "no zoom, no cuts.",
                    "17 Ara sabah: insan cümlesi 'toward and past the camera' ile çelişiyordu (sığma, Bahadır onayı)")
# (kamera, sahne) dışlamaları: mod -> {kamera: {sahne, ...}}
CAMERA_SCENE_EXCLUDE = {"ates": {"G1": {"S2"}}}


def camera_scene_ok(mod: str, vehicle: str | None, camera: str | None) -> bool:
    """17 Ara sabah: kamera ile sahne (araç yuvası) uyumlu mu (ateş hortumu G1 benzinlik meydanda yok)."""
    return vehicle not in (CAMERA_SCENE_EXCLUDE.get(mod) or {}).get(camera or "", ())


def _apply_17ara_sabah() -> None:
    m = MODES["meteor"]
    b = m["beats"]["M_DALGA"]
    b["text_eski_17ara"] = b["text"]
    b["text"] = METEOR_ORTA_17ARA_SABAH
    b["kanit"] = "17 Ara (b) Bahadır talimatı · 17 Ara sabah: 'carrying the parked cars away' çıktı (Sidney testi)"
    m["mod_ek_eski_17ara"] = m["mod_ek"]
    m["mod_ek"] = " ".join(x for x in (m["mod_ek"], METEOR_DENIZ_BOS) if x)
    assert "M5" not in m["geos"]
    m["geos"]["M5"] = METEOR_GEO_NY
    m["geos"]["M1"]["pasif"] = METEOR_RIO_PASIF
    m["check"] = ("⚠️ Hit karşılaştırması: ilk karede meteor denize çarpıp dev su sütunu yükseliyor mu (gökte iz "
                  "bırakarak gelme yok), deniz boş mu (yüzen araba, tekne yok), ortada dev dalga kıyıya vurup sahil "
                  "yolunu su basıyor mu, finalde beyaz köpüklü sel promenada çöküp kioskları kırıyor mu, simge büyük "
                  "ve sağlam mı, kamera sabit mi?")
    a = MODES["ates"]
    a["replacements_17ara_gece"] = a["replacements"]
    first = a["replacements"][0]
    assert ATES_SEHIR_OPENING_17ARA_GECE in first[1]
    a["replacements"] = ((first[0], first[1].replace(ATES_SEHIR_OPENING_17ARA_GECE, ATES_SEHIR_OPENING),
                          first[2] + " · 17 Ara sabah: 'only one block away' (LA testi: huni uzaktaydı)"),
                         *a["replacements"][1:], ATES_YAKIN_INSAN)
    a["no_close_line"] = True   # yakın insan satırı geri eklenmez (insanlar kameranın yanından geçiyor)
    a["mod_ek_eski_17ara_sabah"] = a["mod_ek"]
    a["mod_ek"] = f"{a['mod_ek_eski_17ara_gece']} {ATES_HUNI_TEPE}"   # "No mushroom clouds." yeni cümlede
    for mk, mt in ATES_SEHIR_MIDS.items():
        for fk, ft in ATES_SEHIR_FINALS.items():
            b = a["beats"][mk + fk]
            b["text_eski_17ara_gece"] = b["text"]
            b["text"] = f"{mt} 9-15s: {ft}"
            b["kanit"] = "17 Ara gece talimatı · 17 Ara sabah: sığma için kısa (Bahadır onayı)"


_apply_17ara_sabah()

REGIONS = ("ABD", "Avrupa", "LatAm", "Okyanusya")   # 17 Ara: meteor Sydney (talimatta açıkça)
CODES = {m["code"]: k for k, m in MODES.items()}
# Hortum Hit kopyası 2 Ara ışık ekseni (L2 "Midday sun", L3 "Late afternoon golden light") Hat 1'de yok: hit'te ışık
# cümlesi yoktu. Kayıt (rapor/test): pasif ışıklar
PASIF_ISIKLAR = {"hortum": ("Midday sun.", "Late afternoon golden light.")}
_MEMORY: dict[str, list] = {k: [] for k in MODES}   # 16 Ara: "bomba" dahil


def mode_of(value) -> str | None:
    return value if value in MODES else None


# 10 Ara 2026 (Bahadır): pasif Hat 1 modları (kod ve metin duruyor, menüde yok, üretilmez). yy: hit metni ~225-229
# kelime; simge (setting + satır) ve yakın insan satırı zorunlu eklenince 244-254 kelime, hit'e dokunmadan 230'a
# sığmıyor. Yer yarılması v9 (kod hikâye) aktif kalır.
MODES_PASIF = {"yy": "10 Ara: simge + yakın insan satırıyla 230 kelimeye sığmıyor (yer yarılması v9 aktif)"}


def active_modes() -> list[str]:
    return [k for k in MODES if k not in MODES_PASIF]


def by_code(code: str | None) -> str | None:
    """Kısa kod → aktif mod (pasif mod None)."""
    mod = CODES.get(code or "")
    return mod if mod not in MODES_PASIF else None


def template(mod: str) -> str:
    """Hit prompt'u + REPLACEMENTS (her biri hit'te tam bir kez geçmeli)."""
    m = MODES[mod]
    t = m["hit"]
    for old, new, _ in m["replacements"]:
        if t.count(old) != 1:
            raise es.StructureError(f"Hat 1 {mod}: şablon parçası hit'te tek değil: {old[:40]}")
        t = t.replace(old, new)
    return t


def geo_template(mod: str, geo: str | None = None) -> str:
    """Mod şablonu; 24 Ara: "sablon_ozel" olan coğrafyada (yalnız meteor Sydney) o coğrafyanın kendi cümleleri."""
    t = template(mod)
    for old, new, _ in (MODES[mod]["geos"].get(geo) or {}).get("sablon_ozel", ()):
        if t.count(old) != 1:
            raise es.StructureError(f"Hat 1 {mod} {geo}: coğrafyaya özel parça şablonda tek değil: {old[:40]}")
        t = t.replace(old, new)
    return t


def frozen_sentences(mod: str, geo: str | None = None) -> list[str]:
    """Şablonun yuvasız (dondurulmuş) parçaları: yuva içeren parçalar hariç, cümle/zaman etiketiyle bölünmüş."""
    parts = re.split(r"(?<=[.;:])\s+", geo_template(mod, geo))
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


def geos(mod: str, include_pasif: bool = False) -> list[str]:
    """Aktif coğrafyalar (10 Ara: simge yapısı olmayan/uyuşmayan coğrafya "pasif", seçilmez; kayıt için durur)."""
    return [g for g, v in MODES[mod]["geos"].items() if include_pasif or not v.get("pasif")]


def fitting_geos(mod: str) -> list[str]:
    """16 Ara: aktif coğrafyalardan en az bir (beat, araç, kamera) birleşimi 230 kelime / 1400 karaktere sığanlar.
    Sığmayan coğrafya seçilmez (hit metnine dokunulmaz; raporda "sığmıyor")."""
    out = []
    for g in geos(mod):
        if any(fits(mod, g, b, v, k) for b in active_beats(mod, g) for v in (vehicles(mod, g) or (None,))
               for k in cameras(mod)):
            out.append(g)
    return out


def unfit_geos(mod: str) -> list[str]:
    return [g for g in geos(mod) if g not in fitting_geos(mod)]


def pasif_geos(mod: str) -> dict[str, str]:
    return {g: v["pasif"] for g, v in MODES[mod]["geos"].items() if v.get("pasif")}


def cameras(mod: str, include_pasif: bool = False) -> list[str]:
    """Aktif kameralar (16 Ara: K3 pasif, K4/K5 yakın kameralar)."""
    import core.kamera_simge as ks
    m = MODES[mod]
    return ([k for k in m["cameras"] if include_pasif or k not in m.get("cameras_pasif", {})]
            + ks.eye_cams(f"hat1:{mod}"))   # 17 Ara gece: göz hizası kameralar (yüksekler aynen)


def camera_text(mod: str, camera: str, geo: str) -> str:
    """Kamera yuvasının metni (coğrafya ve simge yapıyla biçimlenir: orman K1-K3 "{geo}", K3 "{landmark}")."""
    import core.kamera_simge as ks
    m = MODES[mod]
    if ks.is_eye(camera) and camera in ks.eye_cams(f"hat1:{mod}"):   # 17 Ara gece: göz hizası (tam cümle)
        return eye_geo(mod, geo, camera, ks.eye_sentence(f"hat1:{mod}", camera))
    if camera not in m["cameras"]:
        raise es.StructureError(f"{m['button']}: kamera yok ({camera})")
    g = m["geos"][geo]
    if g.get("kamera_metni") and camera in g["kamera_menu"]:   # 1 Oca 2027: kül Seattle (sahne + kamera birebir)
        return g["kamera_metni"]
    # 10 Ara (2): simge patlayan volkanın kendisiyse K3 simgeyi ayrıca saymaz ("cameras_erupts")
    text = (m.get("cameras_erupts") or {}).get(camera) if g.get("erupts") else None
    return (text or m["cameras"][camera]).format(geo=g["text"], landmark=g.get("landmark") or "")


def eye_geo(mod: str, geo: str, camera: str, text: str) -> str:
    """1 Oca 2027 (11): "eye_geo" coğrafyada (yalnız orman O11-O15) göz hizası cümlesine coğrafya tarifi eklenir (simge girmez)."""
    import core.kamera_simge as ks
    if not MODES[mod]["geos"][geo].get("eye_geo") or not ks.is_eye(camera):
        return text
    base = ks.eye_text(f"hat1:{mod}", camera)
    return text.replace(base, f"{base[:-1]} in {MODES[mod]['geos'][geo]['text']}.")


def vehicles(mod: str, geo: str | None = None) -> tuple[str, ...]:
    """Araç ekseni. 16 Ara (3d): ABD dışı coğrafyada "school bus" yerine "city bus"."""
    out = MODES[mod].get("vehicles", ())
    if geo is not None and MODES[mod]["geos"][geo].get("vehicles_pool"):   # 22 Ara (5): ani selde coğrafyaya göre
        return tuple(MODES[mod]["geos"][geo]["vehicles_pool"])
    if geo is not None and MODES[mod]["geos"][geo]["region"] != "ABD":
        out = tuple(NON_US_VEHICLE.get(v, v) for v in out)
    return out


# 17 Ara: meteor hit'inin kendi kalıbı aynı kısıtı (ve fazlasını) söylüyor; yakın insan satırı tekrar edilmez
CLOSE_PHRASE_METEOR = "no person, face or tall building close to the camera"


def close_line(mod: str) -> str:
    """10 Ara: hit'in stil ekinde "no person or face close to the camera" yoksa eklenen gerçekçilik satırı."""
    import core.kamera_simge as ks
    if MODES[mod].get("no_close_line"):   # 17 Ara sabah: ateş hortumu (insanlar kameranın yanından geçiyor)
        return ""
    if ks.CLOSE_PHRASE in template(mod).lower() or CLOSE_PHRASE_METEOR in template(mod).lower():
        return ""
    # 17 Ara toplu (madde 1a + 3): "all people stay at middle or far distance" küçültücü ifade, bütün modlarda kısa hâl
    return ks.CLOSE_LINE_SHORT


def mod_ek(mod: str, geo: str) -> str:
    """MOD_EK: modun sabit eki + yakın insan yasağı (hit'te yoksa) + simge yapı cümlesi."""
    m = MODES[mod]
    ek = m["geos"][geo].get("mod_ek_ozel", m.get("mod_ek"))   # 24 Ara: meteor Sydney
    parts = [ek or "", m["geos"][geo].get("close_ozel") or close_line(mod), landmark_line(mod, geo)]   # 26 Ara: Amalfi
    return " ".join(p for p in parts if p)


def landmark_line(mod: str, geo: str) -> str:
    """Simge satırı. 10 Ara (2): "landmark_line" coğrafyaya özel birebir cümle; "erupts" (simge patlayan volkanın
    kendisi) satır yok."""
    m = MODES[mod]
    g = m["geos"][geo]
    if g.get("landmark_line"):
        return g["landmark_line"]
    if g.get("erupts") or not g.get("landmark"):
        return ""
    return (LANDMARK_LINE_SHORT if m.get("landmark_short") else LANDMARK_LINE).format(landmark=g["landmark"])


def landmark_note(g: dict) -> str:
    """Onay satırı: simge yapının rolü."""
    if g.get("landmark_note"):   # 1 Oca 2027: kül Seattle, simge finalde yutulur
        return g["landmark_note"]
    if g.get("erupts"):
        return f" · simge: {g['landmark']} (patlayan volkanın kendisi)"
    return f" · simge yapı: {g['landmark']} (arka planda, dokunulmaz)" if g.get("landmark") else ""


def beat_for_camera(mod: str, text: str, camera: str) -> str:
    """16 Ara (3): metindeki kamera konumu kamera türüne uyar ("camera_fix"): dev dalgada balkon olmayan kamerada
    "Right below the balcony," -> "Right below the camera,"; volkan bombasında teras olmayan kamerada (K4 balkon, K5
    düz çatı) "right below the terrace" -> "right below the camera". Uyan kamerada metin aynen."""
    m = MODES[mod]
    if not m.get("camera_fix") or camera not in m["cameras"] or m["camera_fix_word"] in m["cameras"][camera]:
        return text
    for old, new in m["camera_fix"]:
        text = text.replace(old, new)
    return text


def expected_frozen(mod: str, geo: str, beat: str, vehicle: str | None, cam: str) -> list[str]:
    """Bu kamerayla prompt'ta aynen bulunması gereken dondurulmuş cümleler. 17 Ara gece: göz hizası kamerada yüksek
    kamera cümlesinin (K1 ile kurulan) içindeki parçalar beklenmez; hikâyedeki konum ifadesi göz hizasına uyar."""
    import core.kamera_simge as ks
    eye_sent = ""
    if ks.is_eye(cam):
        try:
            eye_sent = ks.CAM_SENTENCE_RX.search(_fill(mod, geo, beat, vehicle, "K1")).group(0)
        except (es.StructureError, AttributeError):
            eye_sent = ""
    out = []
    for s in frozen_sentences(mod, geo):
        if eye_sent and s in eye_sent:
            continue
        s = beat_for_camera(mod, s, cam)   # 16 Ara (3): kameraya uyan konum ifadesi
        if ks.is_eye(cam):
            s = ks.eye_fix_story(f"hat1:{mod}", s)
        out.append(s)
    return out


def _fill(mod: str, geo: str, beat: str, vehicle: str | None, camera: str = "K1") -> str:
    m = MODES[mod]
    if geo not in m["geos"]:
        raise es.StructureError(f"{m['button']}: coğrafya yok ({geo})")
    if beat not in m["beats"]:
        raise es.StructureError(f"{m['button']}: beat yok ({beat})")
    veh = vehicles(mod, geo)
    if veh and vehicle is None and m["geos"][geo].get("vehicles_pool"):   # 22 Ara (5): ani sel varsayılan = havuzun ilki
        vehicle = veh[0]
    if veh and vehicle not in veh:
        raise es.StructureError(f"{m['button']}: araç yok ({vehicle})")
    g = m["geos"][geo]
    import core.kamera_simge as ks
    eye = ks.is_eye(camera)
    if eye and camera not in ks.eye_cams(f"hat1:{mod}"):
        raise es.StructureError(f"{m['button']}: kamera yok ({camera})")
    base_cam = "K1" if eye else camera   # göz hizası: K1 ile kurulur, kamera cümlesi değişir
    sc = (m["scenes"].get(vehicle) if m.get("scenes") and g.get("city") else None)   # 17 Ara gece: sahne ekseni
    beat_text = beat_text_of(mod, beat, vehicle, geo)   # 22 Ara: {place} (ateş hortumu F3) yuvası
    sc_text = sc["text"] if sc else None
    if sc and m.get("simge_kapali") and g.get("landmark"):   # 22 Ara (4. tur): ateş hortumunda simge yok (yandan)
        assert sc_text.count(", {landmark}") == 1, sc_text
        sc_text = sc_text.replace(", {landmark}", "")
    geo_text = sc_text.format(city=g["city"], landmark=g["text"]) if sc else g["text"]
    text = beat_for_camera(mod, geo_template(mod, geo).format(geo=geo_text, beat=beat_text,
                                                     # 31 Ara: dev dalga açılışı kısalsın diye "the row of" yazılmaz
                                                     shops=g.get("shops", "").replace("the row of ", "the ", 1),
                                                     vehicles=g.get("vehicles", ""),   # 17 Ara toplu: kül v8
                                                     railing=(m.get("railings") or {}).get(base_cam, ""),   # 18 Ara
                                                     place=sc["place"] if sc else "street",
                                                     vehicle=vehicle or "",   # 22 Ara (5): ani sel aracı
                                                     focus=g.get("focus", KUL_FOCUS_VARSAYILAN[0]),   # 22 Ara (8)
                                                     focus_final=g.get("focus_final", KUL_FOCUS_VARSAYILAN[1]),
                                                     city=g.get("city", ""),   # 22 Ara (10): dolu şehir adı
                                                     # 22 Ara (2. tur): ateş hortumu açılışında sahneye göre yön
                                                     ilerle_acilis=(sc or {}).get("ilerle_acilis", "down the street"),
                                                     # 22 Ara (3. tur): yandan geçiş açılışında sahnenin yeri
                                                     yandan_yer=(sc or {}).get("yandan_yer", "street"),
                                                     # 27 Ara (2): hortum, kaldırılan nesne Setting satırında da
                                                     nesne_ek=m["beats"][beat].get("setting_ek", ""),
                                                     camera=camera_text(mod, base_cam, geo)), base_cam)
    return eye_geo(mod, geo, camera, ks.eye_apply(f"hat1:{mod}", text, camera)) if eye else text


def _split(mod: str, text: str) -> tuple[str, str]:
    import core.kamera_simge as ks
    ts = MODES[mod]["tail_start"]
    if " " + ts not in text:   # 17 Ara gece: göz hizası kamera cümlesi stil ekinin başı
        # 1 Oca 2027: kül Seattle'ın kamera cümlesi "Filmed on a phone" ile başlar
        ts = next((x for x in MODES[mod].get("tail_start_ek", ()) if " " + x in text), ks.EYE_START)
    i = text.index(" " + ts)
    return text[:i], text[i + 1:]


def story(mod: str, geo: str, beat: str, vehicle: str | None = None, camera: str = "K1") -> str:
    return _split(mod, _fill(mod, geo, beat, vehicle, camera))[0]


def tail(mod: str, geo: str, beat: str = None, vehicle: str | None = None, camera: str = "K1") -> str:
    beat = beat or next(iter(MODES[mod]["beats"]))
    veh = vehicle or (vehicles(mod, geo)[0] if vehicles(mod) else None)
    t = _split(mod, _fill(mod, geo, beat, veh, camera))[1]
    ek = mod_ek(mod, geo)
    return f"{t} {ek}" if ek else t


def prompt(mod: str, geo: str, beat: str, vehicle: str | None = None, camera: str = "K1") -> str:
    return f"{story(mod, geo, beat, vehicle, camera)} {tail(mod, geo, beat, vehicle, camera)}"


def fits(mod: str, geo: str, beat: str, vehicle: str | None = None, camera: str = "K1") -> bool:
    """Sığma koruması (10 Ara): simge yapı + kamera konumu eklenince ≤230 kelime ve ≤1400 karakter."""
    if not camera_menu_ok(mod, geo, camera):   # 23 Ara (3. tur): ani selde menüde olmayan kamera seçilemez
        return False
    return _fits_text(mod, geo, beat, vehicle, camera)


def camera_menu_ok(mod: str, geo: str, camera: str) -> bool:
    """23 Ara (3. tur, Bahadır): "menu_kamera_suzgeci" olan modda (yalnız ani sel) kamera bu coğrafyada seçilebilir mi:
    yüksek kamera + coğrafyanın BÜTÜN araçlarıyla sınıra sığıyor. Diğer modlarda her zaman True."""
    menu = MODES[mod]["geos"][geo].get("kamera_menu")   # 26 Ara: Amalfi'de yalnız K1 ve K2
    menu = menu or MODES[mod].get("kamera_menu_sabit", {}).get(geo)   # 31 Ara: ani sel, 23 Ara menüsü sabit
    if menu and camera not in menu:
        return False
    if not MODES[mod].get("menu_kamera_suzgeci"):
        return True
    import core.kamera_simge as ks
    return not ks.is_eye(camera) and all(_fits_text(mod, geo, b, v, camera) for b in active_beats(mod, geo)
                                         for v in (vehicles(mod, geo) or (None,)))


def menu_cameras(mod: str, geo: str | None = None) -> list[str]:
    """Telegram menüsünde görünen ve seçilebilen kameralar. geo None (🎲 coğrafya): en az bir coğrafyada seçilebilenler
    (pick o kameraya uyan coğrafyayı seçer). Süzgeçsiz modlarda cameras(mod) ile aynı."""
    if not MODES[mod].get("menu_kamera_suzgeci"):
        if geo and MODES[mod]["geos"][geo].get("kamera_sigma"):   # 24 Ara: meteor Sydney, sığmayan kamera gizli
            return [k for k in cameras(mod) if camera_menu_ok(mod, geo, k)
                    and all(_fits_text(mod, geo, b, v, k) for b in active_beats(mod, geo)
                            for v in (vehicles(mod, geo) or (None,)))]
        return cameras(mod)
    gs = [geo] if geo else geos(mod)
    return [k for k in cameras(mod) if any(camera_menu_ok(mod, g, k) for g in gs)]


def _fits_text(mod: str, geo: str, beat: str, vehicle: str | None = None, camera: str = "K1") -> bool:
    if not camera_scene_ok(mod, vehicle, camera):   # 17 Ara sabah: ateş hortumu G1 + S2 meydan yok
        return False
    p = prompt(mod, geo, beat, vehicle, camera)
    if len(p.split()) > MAX_WORDS or len(p) > MAX_CHARS:
        return False
    if mod in MODES_PASIF:
        return True
    import core.dolu_sahne as ds   # 17 Ara toplu (madde 1): dolu sahne şartını sağlamayan birleşim seçilmez
    return ds.ok(p, f"hat1:{mod}")


def combos(mod: str, active_only: bool = True):
    """(geo, beat, vehicle, kamera) -> prompt. active_only: aktif coğrafya + aktif beat (geo kısıtı dahil) + sığan;
    False: bütün coğrafya/beat/kamera (sınır süzgeci yok)."""
    m = MODES[mod]
    for g in geos(mod, include_pasif=not active_only):
        bs = active_beats(mod, g) if active_only else list(m["beats"])
        for b in bs:
            for v in (vehicles(mod, g) or (None,)):
                # 1 Oca 2027: kendi kamera metni olan coğrafyada (kül Seattle) başka kamera yok
                for k in (m["geos"][g]["kamera_menu"] if m["geos"][g].get("kamera_metni") else cameras(mod)):
                    if active_only and not fits(mod, g, b, v, k):
                        continue
                    yield (g, b, v, k), prompt(mod, g, b, v, k)


def region_counts(mod: str) -> dict:
    """Aktif coğrafyaların bölge sayısı."""
    out = {r: 0 for r in REGIONS}
    for gid in geos(mod):
        out[MODES[mod]["geos"][gid]["region"]] += 1
    return out


def ks_view(mod: str) -> dict:
    """core/kamera_simge.views(): testlerin tüm aktif modları tek yerden gezdiği görünüm."""
    m = MODES[mod]
    return {
        "key": f"hat1:{mod}", "region_of": lambda g: m["geos"][g]["region"],
        "cameras": {k: (lambda g, k=k: camera_text(mod, k, g)) for k in cameras(mod)},
        "geos": {g: {"landmark": m["geos"][g].get("landmark"), "setting": m["geos"][g]["text"],
                     "region": m["geos"][g]["region"], "line": landmark_line(mod, g),
                     "erupts": bool(m["geos"][g].get("erupts")),
                     "simge_istisna": m["geos"][g].get("simge_istisna"),   # 17 Ara toplu: bush
                     "simge_kapali": m.get("simge_kapali"),   # 22 Ara (4. tur): ateş hortumu, simge kuralı kapalı
                     # 22 Ara (10): dolu hit'inde simge Setting cümlesinin içinde, ayrı satır yok (doğal simge gibi)
                     "simge_dogal": bool(m["geos"][g].get("landmark_in_setting"))} for g in geos(mod)},
        "pasif_geos": pasif_geos(mod),
        "tek_kamera": m.get("camera_hit_istisna"),   # 22 Ara (10): dolu hit kopyası, kamera hit'teki gibi (tek)
        "beats": [v["text"] for v in m["beats"].values()],
        "mod_ek": lambda g: mod_ek(mod, g),
        "prompts": lambda: [(key, p) for key, p in combos(mod)],
    }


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


def surum_of(mod: str) -> str:
    """Modun metin sürümü (27 Ara: hortum "h2"; diğer modlar SURUM)."""
    return MODES[mod].get("surum", SURUM)


def beat_block(mod: str) -> int:
    """Beat tekrar önleme derinliği (27 Ara: hortumda orta+final çifti son 3, dört çift de sırayla gelir)."""
    return MODES[mod].get("beat_block", BEAT_BLOCK)


def final_of(mod: str, beat: str | None) -> str | None:
    """Orta+final çiftinin final kodu (yalnız "final_donusum" modunda; 27 Ara öncesi kayıtta "C2" = hit finali)."""
    if not MODES[mod].get("final_donusum"):
        return None
    return (MODES[mod]["beats"].get(beat or "") or {}).get("final")


def _onay_sonrasi_gonderildi(rec: dict) -> bool:
    """27 Ara (2): kayıt Kie'ye gönderilmiş mi: Kie Task ID var ya da durum gönderimden sonraki bir durum."""
    return bool(rec.get("task_id")) or (rec.get("status") or "") not in KIE_ONCESI_DURUMLAR


def nesne_of(mod: str, beat: str | None) -> str | None:
    """Beat'te hortumun kaldırdığı nesne (yalnız hortum; eski C_TEKNE kaydı N_YELKEN sayılır). Yoksa None."""
    return (MODES[mod]["beats"].get(beat or "") or {}).get("nesne")


def orta_final_of(mod: str, beat: str | None) -> tuple:
    """(orta, final): nesne havuzunun dört üyesi tek orta (C_NESNE) sayılır."""
    b = MODES[mod]["beats"].get(beat or "") or {}
    return ("C_NESNE" if b.get("nesne") else b.get("orta")), b.get("final")


def nesne_yasak(mod: str, hist: list[dict]) -> set[str]:
    """Şu an gelemeyecek nesneler: Kie'ye gönderilmiş son nesne + son "ara" - 1 nesnede geçen seyrek nesne. Nesnesiz
    ortalar (C2) sayılmadığı için kural üretim sayısına göre de sağlanır."""
    son = [n for n in (nesne_of(mod, h.get("beat")) for h in hist if h.get("gonderildi", True)) if n]
    return set(son[-1:]) | {n for n, ara in MODES[mod]["nesne_seyrek"].items() if n in son[-(ara - 1):]}


def pick_beat(mod: str, pool: list[str], hist: list[dict], rng=None) -> str:
    """Orta/final seçimi. Nesne havuzlu modda (hortum, 27 Ara 2): (1) yasak nesneler elenir, (2) aynı orta üç Onay üst
    üste gelmez (iptal edilen Onay geçmişe girmediği için yeniden üretimde hep aynı orta zorla seçiliyordu), (3)
    orta+final çifti eski kuralla (son beat_block), (4) çiftin nesnelerinden biri; son Onay'lardaki son nesne mümkünse gelmez."""
    import random
    import core.hit_prompts as hp
    if not MODES[mod].get("nesne_seyrek"):
        return hp._div_pick(reroll_beats(mod, pool), [h.get("beat") for h in hist if h.get("beat")], beat_block(mod), rng)
    yasak = nesne_yasak(mod, hist)
    pool = [b for b in pool if nesne_of(mod, b) not in yasak] or list(pool)
    son_onay = [orta_final_of(mod, h.get("beat"))[0] for h in _MEMORY[mod][-2:]]
    if len(son_onay) == 2 and son_onay[0] == son_onay[1]:
        pool = [b for b in pool if orta_final_of(mod, b)[0] != son_onay[0]] or pool
    cift = hp._div_pick(sorted({orta_final_of(mod, b) for b in pool}),
                        [orta_final_of(mod, h.get("beat")) for h in hist if h.get("beat")], beat_block(mod), rng)
    left = [b for b in pool if orta_final_of(mod, b) == cift]
    son_nesne = next((n for n in (nesne_of(mod, h.get("beat")) for h in reversed(_MEMORY[mod])) if n), None)
    left = [b for b in left if not son_nesne or nesne_of(mod, b) != son_nesne] or left
    return (rng or random).choice(left)


def last_final(mod: str, records: list | None = None) -> str | None:
    """Son ✋ Onay'ın finali, iptaller DAHİL: önce süreç hafızası, yoksa (yeniden başlatma) Notion'daki son kayıt."""
    if not MODES[mod].get("final_donusum"):
        return None
    if _LAST_ONAY_BEAT.get(mod):
        return final_of(mod, _LAST_ONAY_BEAT[mod])
    hist = history(records, mod, iptal_dahil=True) or _MEMORY[mod]
    return next((f for f in (final_of(mod, h.get("beat")) for h in reversed(hist)) if f), None)


def donusum_beats(mod: str, geo: str | None, son_final: str | None) -> list[str]:
    """Aktif beat'ler; "final_donusum" modunda son finalin çiftleri elenir, geçmiş yoksa "ilk_final" gelir."""
    bs = active_beats(mod, geo)
    ilk = MODES[mod].get("final_donusum")
    if not ilk:
        return bs
    left = [b for b in bs if (final_of(mod, b) != son_final if son_final else final_of(mod, b) == ilk)]
    return left or bs


def history(records: list | None, mod: str, iptal_dahil: bool = False) -> list[dict] | None:
    """Notion "Eksenler" ham kayıtlarından bu modun Hat 1 eksenleri (❌ İptal sayılmaz); okunamadıysa None."""
    import json
    if records is None:
        return None
    m = MODES[mod]
    out = []
    for rec in records:
        if ((rec or {}).get("status") or "") == CANCELLED and not iptal_dahil:
            continue
        try:
            data = json.loads((rec or {}).get("eksenler") or "")
        except (TypeError, ValueError, AttributeError):
            continue
        axes = data.get("axes") if isinstance(data, dict) else None
        if (isinstance(axes, dict) and data.get("event") == m["event"] and axes.get("mod") == f"hat1_{mod}"
                and axes.get("surum") in (SURUM, *m.get("surum_onceki", ()), surum_of(mod))):   # 27 Ara: hortum h1-h3
            # 10 Ara: kamera ekseni; öncesindeki kayıtlar hit kamerasıyla (K1) üretildi
            out.append({"cografya": axes.get("cografya"), "beat": axes.get("beat"), "arac": axes.get("arac"),
                        "kamera": axes.get("kamera") or "K1",
                        "shared": bool(rec.get("shared")), "kalici": bool(rec.get("kalici")),
                        **({"gonderildi": _onay_sonrasi_gonderildi(rec)} if m.get("nesne_seyrek") else {})})
    return out


def last_camera(mod: str, records: list | None = None) -> str | None:
    """16 Ara (Aşama 5): Telegram kamera menüsündeki "✓ son": Notion geçmişindeki son kamera (iptaller sayılmaz);
    okunamazsa süreç hafızası."""
    hist = history(records, mod)
    if hist is None:
        hist = _MEMORY[mod]
    cams = [h.get("kamera") for h in hist if h.get("kamera")]
    return cams[-1] if cams else None


def shared_combos(hist: list[dict]) -> set[tuple]:
    """Aşama 4: paylaşılmış üretimlerin (coğrafya, beat, araç) birleşimi; bu modda bir daha seçilmez."""
    return {(h.get("cografya"), h.get("beat"), h.get("arac")) for h in hist if h.get("shared")}


def pick(mod: str, hist: list[dict], rng=None, geo: str | None = None, camera: str | None = None,
         son_final: str | None = None) -> dict:
    """Eksen seçimi. 16 Ara: kamera her üretimde yeniden seçilir; son 2 üretimin kamerası + re-roll'un kamerası (son
    ✋ Onay, iptal edilmiş olabilir) elenir; reddedilen (kamera, coğrafya) çifti seçilmez (ks.REJECTED_PAIRS).
    camera: Telegram menüsünden seçilen kamera (Aşama 5); verilirse korunur, diğer eksenler ona sığacak şekilde.
    son_final: 27 Ara, "final_donusum" modunda (hortum) son Onay'ın finali; aynı final üst üste gelmez."""
    import core.hit_prompts as hp
    import core.kamera_simge as ks
    banned = shared_combos(hist)
    full_hist, hist = hist, hp.div_live(hist)   # eski paylaşımlar ("kalici") yalnız kalıcı elemede
    seen = {x: [h.get(x) for h in hist if h.get(x)] for x in ("cografya", "beat", "arac", "kamera")}
    geo_fixed = geo is not None
    # 16 Ara (4a): kamera birincil eksen; önce son 2 + re-roll elenmiş kameralar, coğrafya/beat/araç bunlara sığacak
    # şekilde seçilir (dar coğrafyada elemenin gevşememesi için). Menü kamerası verilirse yalnız o.
    all_cams = menu_cameras(mod, geo)   # 23 Ara (3. tur): ani selde yalnız menüdeki kameralar; diğer modlarda cameras(mod)
    # 27 Ara (2): nesne havuzunda da sığmayan (beat, kamera) aday değil
    suzgec = bool(MODES[mod].get("menu_kamera_suzgeci") or MODES[mod].get("nesne_seyrek"))
    cams = [camera] if camera else (ks.camera_pool(all_cams, hist, None, set(), mod_key=f"hat1:{mod}") or all_cams)

    def vehs(g):
        return list(vehicles(mod, g)) or [None]

    def open_combos(g):   # 17 Ara sabah: menü kamerasıyla uyumsuz sahne (G1 + S2) aday değil
        return [(b, v) for b in donusum_beats(mod, g, son_final) for v in vehs(g) if (g, b, v) not in banned
                and (not camera or camera_scene_ok(mod, v, camera))
                and (not suzgec or any(fits(mod, g, b, v, k) for k in cams))]

    def cam_ok(g):
        return [g2 for g2 in [g] if any(fits(mod, g, b, v, k) for b in active_beats(mod, g) for v in vehs(g)
                                        for k in cams)]
    if geo is None:   # 16 Ara: yalnız sığan birleşimi olan coğrafyalar (kamera seçildiyse o kamerayla)
        pool = [g for g in fitting_geos(mod) if cam_ok(g)] or fitting_geos(mod) or geos(mod)
        geo = hp._div_pick(pool, seen["cografya"], GEO_BLOCK, rng)
    fit_bv = [(b, v) for b in donusum_beats(mod, geo, son_final) for v in vehs(geo)
              if any(fits(mod, geo, b, v, k) for k in cams)]
    beat = pick_beat(mod, sorted({b for b, _ in fit_bv}) or active_beats(mod, geo), hist, rng)   # 22 Ara (1.8): re-roll'un beat'i (en az iki seçenek varken) gelmez
    fit_v = [v for b, v in fit_bv if b == beat and v is not None]
    vblock = MODES[mod].get("vehicle_block", VEHICLE_BLOCK)   # 17 Ara gece: ateş hortumu sahnesi son 2
    veh_ok = [v for v in vehicles(mod, geo) if not camera or camera_scene_ok(mod, v, camera)]
    vehicle = (hp._div_pick(fit_v or veh_ok or list(vehicles(mod, geo)), seen["arac"], vblock, rng)
               if vehicles(mod) else None)
    if (geo, beat, vehicle) in banned:   # Aşama 4: paylaşılmış birleşim bir daha seçilmez
        if not open_combos(geo) and not geo_fixed:
            # 1 Oca 2027 (9): "kamera_koru" (yalnız heyelan): menüden seçilen kameranın kapalı olduğu coğrafyaya geçilmez
            pool = [g for g in (fitting_geos(mod) or geos(mod)) if open_combos(g)
                    and (not (camera and MODES[mod].get("kamera_koru")) or cam_ok(g))]
            if pool:
                geo = hp._div_pick(pool, seen["cografya"], GEO_BLOCK, rng)
        combos_ = open_combos(geo)
        if combos_:
            beat = pick_beat(mod, sorted({b for b, _ in combos_}), hist, rng)
            vs = [v for b, v in combos_ if b == beat]
            vehicle = hp._div_pick(vs, seen["arac"], vblock, rng) if vs != [None] else None
        else:
            import logging
            logging.getLogger("Hat1").warning(f"⚠️ Hat 1 {mod}: paylaşılmış birleşim elenemedi (aday yok): "
                                              f"{geo}/{beat}/{vehicle}")
    if camera:   # menü seçimi korunur (re-roll diğer eksenleri değiştirir)
        return {"geo": geo, "beat": beat, "vehicle": vehicle, "camera": camera, "camera_menu": True}
    # 16 Ara: sığan kameralar; reddedilen çift, paylaşılmış (kamera, coğrafya), son 2 + re-roll kamerası elenir
    fit_cams = ([k for k in cams if fits(mod, geo, beat, vehicle, k)]
                or [k for k in all_cams if fits(mod, geo, beat, vehicle, k)]
                or [k for k in all_cams if camera_scene_ok(mod, vehicle, k)] or all_cams)
    cam_pool = ks.camera_pool(fit_cams, hist, geo, ks.shared_cam_geo(full_hist), mod_key=f"hat1:{mod}")
    camera = (rng or __import__("random")).choice(cam_pool)
    return {"geo": geo, "beat": beat, "vehicle": vehicle, "camera": camera, "camera_menu": False}


# 22 Ara 2026 (madde 1.8, Bahadır): re-roll'da en az iki geçerli orta/final seçeneği varsa farklı bir çift gelir. Son
# ✋ Onay'ın beat'i (iptal edilmiş olabilir; iptaller Notion geçmişine sayılmadığı için eski kural onu görmüyordu: araba
# içi kamerayla re-roll birebir aynı senaryoyu verdi) aday kalan varsa elenir. Sığma beat'i asla zayıf olana çevirmez:
# sınıra sığmayan birleşimde önce kamera/sahne metni kısalır (ateş hortumunda bütün çiftler bütün kameralarda sığar, test).
_LAST_ONAY_BEAT: dict[str, str] = {}


def reroll_beats(mod: str, pool: list[str]) -> list[str]:
    rr = _LAST_ONAY_BEAT.get(mod)
    left = [b for b in pool if b != rr]
    return left if (rr and left) else list(pool)


def beat_text_of(mod: str, beat: str, vehicle: str | None = None, geo: str | None = None) -> str:
    """Beat metni: {vehicle} (heyelan araç ekseni) ve {place} (22 Ara: ateş hortumu sahnesi, ör. "boulevard")."""
    m = MODES[mod]
    t = ((m["geos"].get(geo) or {}).get("beat_ozel") or {}).get(beat) or m["beats"][beat]["text"]   # 24 Ara: Sydney
    if "{place}" in t:
        g = m["geos"].get(geo) or {}
        sc = (m.get("scenes") or {}).get(vehicle) if g.get("city") else None
        t = t.replace("{place}", sc["place"] if sc else "street")
    if "{ilerle_orta}" in t:   # 22 Ara (2. tur): ateş hortumu M5 sahneye göre (S1/S2 cadde, S3 kavşak)
        g = m["geos"].get(geo) or {}
        sc = (m.get("scenes") or {}).get(vehicle) if g.get("city") else None
        t = t.replace("{ilerle_orta}", (sc or {}).get("ilerle_orta") or m["ilerle_orta_varsayilan"])
    return t.replace("{vehicle}", vehicle) if ("{vehicle}" in t and vehicle) else t


def vehicle_line(mod: str, vehicle: str) -> str:
    """Onay araç satırı. 22 Ara (5.2): ani selde aracın rengi ve türü."""
    tr = (MODES[mod].get("vehicle_tr") or {}).get(vehicle)
    if not tr:
        return f"Araç: {vehicle}"
    return (f"Araç: {vehicle} (renk: {tr[0]}, tür: {tr[1]}; son {MODES[mod].get('vehicle_block', VEHICLE_BLOCK)} "
            "üretimde tekrar etmez)")


def _beat_shown(mod: str, text: str, camera: str) -> str:
    """Onay satırındaki beat metni: kameraya uyan konum + göz hizası hikâye uyumu (17 Ara sabah)."""
    import core.kamera_simge as ks
    text = beat_for_camera(mod, text, camera)
    return ks.eye_fix_story(f"hat1:{mod}", text) if ks.is_eye(camera) else text


def lines(tb: dict) -> str:
    m = MODES[tb["mod"]]
    g = m["geos"][tb["geo"]]
    text = tb["prompt"]
    b = m["beats"][tb["beat"]]
    out = [
        f"Mod: {m['button']} · {hat_label(tb['mod'])}" + (f" ({m.get('mod_notu', 'hit birebir, dondurulmuş')})" if hat_label(tb['mod']) == "HAT 1"
                                                            else " (hat1 motoru, aef6aa9 tabanı)"),
        f"Sürüm: {surum_of(tb['mod'])} · {SURUM_KS} (kamera çeşitliliği + simge yapı)",
        g.get("kaynak_ozel") or m["source"],
        f"Coğrafya: {tb['geo']} {g['name']} ({g['region']})" + (" (menüden)" if tb.get("geo_menu") else " (🎲 rastgele)")
        + (f" «{g['city']}» (prompt'ta 'Greece' yerine)" if m.get("hit_birebir") else f" «{g['text']}»")
        + landmark_note(g, tb["mod"]),
        f"Sahne: {g['onay_ozel']}" if g.get("onay_ozel") else None,
        # 1 Oca 2027 (9): heyelan açılışının Türkçesi (G2'de kameranın önünden)
        ("Açılış: " + (m["acilis_tr"].replace("altından", "önünden") if tb.get("camera", "K1").startswith("G") else
                       m["acilis_tr"])) if m.get("acilis_tr") else None,
        f"Açılış: {m['acilis_onay']}" if m.get("acilis_onay") else None,   # 1 Oca 2027 (11): orman
        None if m["slot"] == "yok" else f"Beat yuvası ({m['slot']}): {tb['beat']} "
        f"«{_beat_shown(tb['mod'], beat_text_of(tb['mod'], tb['beat'], tb.get('vehicle'), tb['geo']), tb.get('camera', 'K1'))}» · "
        f"kanıt: {(g.get('kanit_ozel') or {}).get(tb['beat']) or b['kanit']}",
        (f"Orta: C_NESNE · nesne: {b['nesne']} · Setting eki: " + (f"«{b['setting_ek']}»" if b["setting_ek"] else
         "yok (park halindeki arabalar zaten var)")) if b.get("nesne") and b["active"] else None,
        (f"Sahne: {tb['vehicle']} «{m['scenes'][tb['vehicle']]['ad']}» (son {m.get('vehicle_block', VEHICLE_BLOCK)} "
         "tekrar etmez)" if m.get("scenes") else vehicle_line(tb['mod'], tb['vehicle'])) if tb.get("vehicle") else None,
        f"Kamera: {tb.get('camera', 'K1')} {CAMERA_ROLES.get(tb.get('camera', 'K1'), '')}, "
        f"{'göz hizası' if tb.get('camera', 'K1').startswith('G') else ('yüksek (HIT_ATES metnindeki hit kamerası, tek seçenek)' if m.get('hit_birebir') else ('göğüs hizası (hit kamerası, talimat istisnası)' if m.get('camera_hit_istisna') else 'yüksek'))} ve sabit "
        f"({NEVER_FOLLOWS}) «{camera_text(tb['mod'], tb.get('camera', 'K1'), tb['geo'])}» · "
        + ("menüden seçildi (re-roll korur)" if tb.get("camera_menu") else
           f"🎲 son {CAMERA_BLOCK} üretimin ve re-roll'un kamerası elendi") + ", paylaşılmış kamera+coğrafya elenir",
        f"Kelime: {len(text.split())} (en fazla {MAX_WORDS}) · karakter: {len(text)} (en fazla {MAX_CHARS})",
        tb.get("axes_line"),
        (m["hit_birebir"] + ("" if tb.get("geo_menu") else " (coğrafya 🎲: re-roll yalnız şehir adını değiştirebilir)"))
        if m.get("hit_birebir") else None,
        g.get("check_ozel") or m["check"],
    ]
    return "\n".join(x for x in out if x and x.strip())


def confirm_desc(mod: str) -> str:
    m = MODES[mod]
    act = ", ".join(active_beats(mod))
    if m.get("hit_birebir"):   # 22 Ara (4. tur): ateş hortumu HIT_ATES birebir
        return (f"HAT 1: HIT_ATES, {ATES_ACILIS_NOT}. 'Greece' yerine seçilen şehir adı. {m['source']}. "
                f"Kamera hit'teki (yüksek, sabit), tek seçenek. {m['hit_birebir']}. Simge yapı yok. Kelime sayısı "
                "✋ Onay mesajında. Hikâye için GPT çağrılmaz.")
    if m.get("hikaye_birebir"):   # 23 Ara: ani sel
        return (f"HAT 1: {m['hikaye_birebir']}. {m['source']}. Coğrafya ve kamera seçilir. Coğrafya, araç ve kelime "
                "sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz.")
    if hat_label(mod) != "HAT 1":   # 22 Ara (3. tur): yandan geçiş (hat1 motoru, aef6aa9 tabanı)
        return (f"{hat_label(mod)} (hat1 motoru): {m['source']}. Orta + final havuzu: {act}. Yalnız yüksek kamera, "
                "sabit, zoom yok. Coğrafya, sahne, beat ve kelime sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz.")
    if m.get("acilis_tr"):   # 1 Oca 2027 (9): heyelan
        return (f"HAT 1: hit'in Kie prompt'u, değişen coğrafya, araç ve açılış: {m['acilis_tr']} (göz hizası kamerada "
                f"önünden). {m['source']}. Kamera menüden, sabit. Coğrafya, araç ve kelime sayısı ✋ Onay mesajında. "
                "Hikâye için GPT çağrılmaz.")
    if m.get("acilis_onay"):   # 1 Oca 2027 (11): orman
        return (f"HAT 1: hit'in Kie prompt'u, açılış yeni: {m['acilis_onay']}. Orta cümle hit'teki gibi. Seçilen: coğrafya, "
                f"kamera ve {m['slot']} ({act}). {m['source']}. Kamera sabit. Coğrafya, beat ve kelime sayısı ✋ Onay "
                "mesajında. Hikâye için GPT çağrılmaz.")
    return (f"HAT 1: hit'in Kie prompt'u cümle cümle birebir. Değişen yalnız coğrafya ve tek beat yuvası ({m['slot']}: "
            f"{act}). {m['source']}. Kamera yüksek ve sabit. Coğrafya, beat ve kelime sayısı ✋ Onay mesajında. "
            "Hikâye için GPT çağrılmaz.")


CAMERA_ROLES = {"K1": "(hit kamerası)", "K2": "(karşı köşe, aynı yükseklik)",
                "K3": "(daha yüksek ve geride, geniş; 16 Ara pasif)", "K4": "(yakın: üçüncü kat balkonu, tam karşıda)",
                "K5": "(yakın: hemen yandaki köşe binasının çatısı)"}
CAMERA_ROLES.update(__import__("core.kamera_simge", fromlist=["EYE_ROLES"]).EYE_ROLES)   # 17 Ara gece


def build_scene(mod: str, records: list | None = None, rng=None, history_source: str = "bellek",
                geo: str | None = None, camera: str | None = None) -> dict:
    """Sahne (GPT yok, normal hat yok). records = Notion "Eksenler" ham kayıtları (None = okunamadı: süreç hafızası).
    geo: menüden seçilen coğrafya (None = 🎲 Rastgele). camera: menüden seçilen kamera (None = 🎲 Rastgele, 16 Ara)."""
    import random
    import core.axes_history as ah
    import core.hit_prompts as hp
    from core.skeleton_pipeline import SKELETON_CAMERA
    if mod in MODES_PASIF:
        raise es.StructureError(f"{MODES[mod]['button']}: HAT 1 modu pasif ({MODES_PASIF[mod]})")
    if mod not in MODES:
        raise es.StructureError(f"Hat 1 modu yok: {mod}")
    m = MODES[mod]
    if geo is not None and geo not in fitting_geos(mod):   # 16 Ara: sığmayan coğrafya da seçilemez
        raise es.StructureError(f"{m['button']}: coğrafya yok, pasif ya da 230 kelimeye sığmıyor ({geo})")
    r = rng or random
    hist = history(records, mod)
    if hist is None:
        hist = list(_MEMORY[mod])
    geo_menu = geo is not None
    if camera is not None and camera not in menu_cameras(mod, geo):
        raise es.StructureError(f"{m['button']}: kamera yok ya da pasif ({camera})"
                                + (f", coğrafya {geo or '🎲'}" if m.get("menu_kamera_suzgeci") else ""))
    ax = pick(mod, hist, r, geo, camera, last_final(mod, records))
    import core.kamera_simge as ks
    ks.remember_onay(f"hat1:{mod}", ax["camera"])   # 16 Ara (4a): re-roll bu kamerayı eler
    _LAST_ONAY_BEAT[mod] = ax["beat"]   # 22 Ara (1.8): re-roll bu beat'i (orta/final çifti) eler
    geo, beat, vehicle, camera = ax["geo"], ax["beat"], ax["vehicle"], ax["camera"]
    hp.div_remember(_MEMORY[mod], {"cografya": geo, "beat": beat, "arac": vehicle, "kamera": camera})
    st_text = story(mod, geo, beat, vehicle, camera)
    tl = tail(mod, geo, beat, vehicle, camera)
    text = f"{st_text} {tl}"
    beat_text = beat_for_camera(mod, beat_text_of(mod, beat, vehicle, geo), camera)
    if ks.is_eye(camera):   # 17 Ara sabah: göz hizasında hikâye uyumu (dev dalga "Down on the seafront,")
        beat_text = ks.eye_fix_story(f"hat1:{mod}", beat_text)
    a, b, c = es.SLICE_LABELS
    if m["labels"]:
        opening = st_text.split(f" {b}: ")[0][len(f"{a}: "):]
        mid_text = st_text.split(f" {b}: ")[1].split(f" {c}: ")[0]
        final_text = st_text.split(f" {c}: ")[1]
    else:   # 10 Ara: etiketsiz hikâyede final cümlesi açılıştan ayrılır (Onay'da iki kez görünmesin)
        assert st_text.endswith(beat_text), (mod, beat)
        opening, mid_text, final_text = st_text[:-len(beat_text)].rstrip(), "-", beat_text
    plain = " ".join(x for x in (opening, mid_text, final_text) if x != "-")
    slot_code = beat
    bt = m["beats"][beat]
    if m["slot"] == "orta+final":   # 17 Ara gece: ateş hortumu orta + final havuzu
        mid, final = (bt["orta"], mid_text), (bt["final"], final_text)
    else:
        mid = (slot_code, mid_text) if m["slot"] == "orta" else ("HIT", mid_text)
        final = (slot_code, final_text) if m["slot"] == "final" else ("HIT", final_text)
    repeat = (f"coğrafya son {GEO_BLOCK}" + (" (menü seçimi, elenmedi)" if geo_menu else "") + (f" · orta+final çifti son {beat_block(mod)}, aynı final üst üste gelmez" + (" · nesne üst üste gelmez, yelkenli en fazla 3 nesnede bir (yalnız Kie'ye gönderilenler)" if m.get("nesne_seyrek") else "") if m.get("final_donusum")
                 else f" · beat son {BEAT_BLOCK}")
              + ((f" · sahne son {m.get('vehicle_block', VEHICLE_BLOCK)}" if m.get("scenes") else
                  f" · araç son {VEHICLE_BLOCK}") if vehicle else "")
              + (" · kamera menüden (korunur)" if ax.get("camera_menu") else f" · kamera son {CAMERA_BLOCK} + re-roll")
              + f" · paylaşılan kamera+coğrafya kalıcı (geçmiş: {history_source}, iptaller sayılmaz)")
    g = m["geos"][geo]
    base_trace = {"pipeline": "creative", "structured": True, "domain": m["domain"], "event": m["event"],
                  "ship": "None", "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": g["text"],
                  "outcome": "-", "recent_count": 0}
    label = f"{m['button']} · {hat_label(mod)}"
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera=f"{camera} {CAMERA_ROLES.get(camera, '')}, sabit ({NEVER_FOLLOWS}); {camera_text(mod, camera, geo)}",
        opening=opening, mid=mid, final=final, plain=plain, vehicle=vehicle, spot=g.get("yer_ozel") or m["spot"],
        axes={"sürüm": surum_of(mod), "coğrafya": f"{geo} {g['name']}" + (" (menü)" if geo_menu else ""), "beat": beat,
              ("sahne" if m.get("scenes") else "araç"): vehicle, "kamera": camera,
              "kamera modu": "göz hizası, sabit" if camera.startswith("G") else "sabit"},
        repeat=repeat)
    trace = {**trace, "mode": f"hat1_{mod}", "surum": surum_of(mod), "cografya": geo, "axes_source": history_source}
    tb = {"mod": mod, "event": m["event"], "surum": surum_of(mod), "geo": geo, "geo_menu": geo_menu, "beat": beat,
          "vehicle": vehicle, "camera": camera, "camera_menu": bool(ax.get("camera_menu")), "story": st_text, "suffix": tl, "prompt": text, "axes_line": axes_line}
    tb["lines"] = lines(tb)
    axes = {"spot": m["spot"], "view": None, "light": None, "vehicle": vehicle, "people": None,
            "beats": f"{m['tag']}:{geo}:{beat}", "mod": f"hat1_{mod}", "surum": surum_of(mod), "kategori": m["notion_event"],
            "cografya": geo, "cografya_menu": geo_menu, "beat": beat, "arac": vehicle, "kamera": camera,
            "sahne": vehicle if m.get("scenes") else None,
            **({"nesne": nesne_of(mod, beat)} if m.get("nesne_seyrek") else {}),
            "simge": None if m.get("simge_kapali") else g.get("landmark"), "iskelet": f"{geo}|{beat}"}
    axes_json = ah.axes_json(m["event"], axes, {"cografya": []})
    structure = {CONFIG_KEY: tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {geo} {g['name']} · {label}",
                 "story_source": f"Hikâye: kod ({m.get('hikaye_notu', 'hit birebir')}) · {label}", "story_source_kind": "code",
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
    if tb.get("surum") != surum_of(mod):
        return [f"{m['button']}: sürüm yok ({tb.get('surum')})"]
    cam = tb.get("camera", "K1")
    try:
        want_story = story(mod, tb.get("geo"), tb.get("beat"), tb.get("vehicle"), cam)
        want_tail = tail(mod, tb.get("geo"), tb.get("beat"), tb.get("vehicle"), cam)
    except (es.StructureError, KeyError, TypeError, ValueError) as e:
        return [str(e)]
    out = []
    import core.kamera_simge as ks
    if tb.get("geo") not in geos(mod):
        out.append(f"coğrafya pasif ({tb.get('geo')})")
    if (not m["geos"][tb["geo"]].get("landmark") and not m["geos"][tb["geo"]].get("simge_istisna")
            and not m.get("simge_kapali")):   # 22 Ara (4. tur): ateş hortumunda simge kuralı kapalı
        out.append(f"simge yapı yok ({tb.get('geo')})")
    out += ks.camera_issues(camera_text(mod, cam, tb["geo"]))
    if cam not in cameras(mod):   # 16 Ara (4b): pasif kamera gönderilmez
        out.append(f"kamera pasif ({cam})")
    elif m["geos"][tb["geo"]].get("kamera_menu") and not camera_menu_ok(mod, tb["geo"], cam):   # 26 Ara: Amalfi
        out.append(f"kamera bu coğrafyada kapalı ({cam}, {tb['geo']})")
    if cam in ks.rejected(f"hat1:{mod}", tb.get("geo")):   # 4d
        out.append(f"reddedilen kamera+coğrafya ({cam}, {tb.get('geo')})")
    if not camera_scene_ok(mod, tb.get("vehicle"), cam):   # 17 Ara sabah: ateş hortumu G1 benzinlik + S2 meydan yok
        out.append(f"kamera sahneyle uyumsuz ({cam}, {tb.get('vehicle')})")
    if tb.get("beat") not in active_beats(mod, tb.get("geo")):
        out.append(f"beat aktif değil ({tb.get('beat')})")
    if info.get("style_suffix") != want_tail:
        out.append("stil eki hit şablonu değil")
    if info.get("story") != want_story:
        out.append("hikâye şablonla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    if text != f"{want_story} {want_tail}":
        out.append("prompt şablonla yeniden kurulanla birebir aynı değil")
    if ks.is_eye(cam):
        # 1 Oca 2027 (11): ormanda havuz cümlesine coğrafya eklenir; kapı cümlenin coğrafyasız hâlini arar
        base = ks.eye_text(f"hat1:{mod}", cam)
        out += ks.eye_issues(text.replace(eye_geo(mod, tb["geo"], cam, base), base), cam)
    for s in expected_frozen(mod, tb.get("geo"), tb.get("beat"), tb.get("vehicle"), cam):
        if s not in text:
            out.append(f"dondurulmuş cümle eksik: {s[:50]}")
    out += lint(mod, text)
    if m.get("yasak_kelime_rx"):   # 27 Ara (2): hortumda bus / taxi yok
        out += [f"yasak kelime: {x.group(0)}" for x in m["yasak_kelime_rx"].finditer(text)]
    out += [f"beat: {x}" for x in beat_lint(mod, tb["beat"])]
    if m.get("hit_birebir"):   # 22 Ara (4. tur): içerik kapısı yerine bayt kontrolü (hit'in "Neighbors" rakamsız)
        out += birebir_issues(mod, tb["geo"], text)
    else:
        # 1 Oca 2027: kül Seattle'ın birebir insan cümlesi ("a dozen people") sayısız kalabalık sayılmaz
        out += crowd_issues(want_story.replace(m["geos"][tb["geo"]].get("kalabalik_istisna") or "\0", " "))
    # 23 Ara: ani sel, gönderilecek metnin kendi 0-15 sn'si (şablon değil) hit ile karşılaştırılır
    out += sel_birebir_issues(mod, tb.get("vehicle"), text[:-len(want_tail) - 1])
    # 26 Ara: Amalfi, gönderilecek metin 11 Ara Rio promptundan (+ 3 değişiklik + 1 Oca 2027 açılışı) kurulan metinle
    # karşılaştırılır
    if m["geos"][tb["geo"]].get("birebir_ozel") and not amalfi_birebir(text):
        out.append("hit birebir değil: metin 11 Ara Rio promptu (yalnız coğrafya, araç, simge, açılış) ile bayt bayt aynı değil")
    out += story_bad(mod, want_story)
    if mod == "bomba":   # 16 Ara (3): ışık izi / alev / patlama kelimeleri (hikâye + stil eki)
        out += bomba_yasak(text)
    import core.acilis_kapisi as ak   # 16 Ara (2a): açılış fiili kapısı ("hata" seviyesindeki Hat 1 modları)
    if ak.level(f"hat1:{mod}") == ak.HATA:
        out += ak.opening_issues(ak.opening_of(want_story))
    if m["labels"]:
        for lab in es.SLICE_LABELS:
            if f"{lab}: " not in text:
                out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {MAX_WORDS})")
    if len(text) > MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {MAX_CHARS})")
    if mod not in MODES_PASIF:   # 17 Ara toplu (madde 1): Onay'dan önce dolu sahne kapısı
        import core.dolu_sahne as ds
        out += ds.issues(text, f"hat1:{mod}")
    return out


# ── 17 Ara 2026 TOPLU DÜZELTME (Bahadır): dolu sahne kapısı + kül bulutu v8 temeli + yüksek gelirli coğrafyalar ─────
# (1) Dolu sahne (core/dolu_sahne.py): en az 6 kişi rakamla. Hit cümlelerinde YALNIZ rakam değişti (orman/sel/hortum
#     "Five" -> "Six", meteor "Four" -> "Six"); hortumda kara sahnesi araç ifadesi setting'e ("with cars parked along the
#     quay"); yakın insan satırı kısa hâl (close_line, "middle or far distance" küçültücü).
# (3) 🌋 Kül bulutu: temel 25 Kas Guatemala v8 üretiminin Kie prompt'u BİREBİR (Notion 423d048d-625e-8142-b7b3-
#     cde352e7d030, f1b4def, paylaşım 25 Kas). Değişen yalnız coğrafya cümlesi ({geo} + coğrafyanın park halindeki
#     araçları) ve madde 1 gereği insan sayısı ("People watch ... four villagers" -> "Five people watch ... eight
#     villagers"). Orta yuvası v8'in kendi ortası (M_DIREK); 13 Eki hit ortası pasif. Kamera cümlesi v8'de 13 Eki hit'iyle
#     bayt bayt aynı: kamera menüsü (K1/K2/K4/K5 + G1/G2) aynen.
# (4) ateş hortumu: benzinlik kamerası G1 yalnız S3 (benzinlikli kavşak); S1 bulvarında benzinlik yok.
# (5) yeni coğrafyalar (gerçekçilik gerekçesi raporda).
HIT_KUL_V8 = (   # 25 Kas 09:54 UTC, 423d048d-625e-8142-b7b3-cde352e7d030 (25 Kas paylaşımı, Guatemala, "ilk başarılı v8")
    "0-4s: A pyroclastic cloud races down the volcano’s flank and slams into the far end of the wide main road of a small "
    "town of low pastel houses with tin roofs, spread out with yards and trees between them, old pickups and a painted "
    "school bus parked along the roadside, with an open stretch of road between the camera and the first houses. Glowing "
    "lava streaks down the volcano's visible cone. People watch from the rooftops while four villagers sprint up the road "
    "toward the camera. 4-9s: One falls; right in front of him a power pole crashes across the road in sparks, and he "
    "scrambles up and runs on. 9-15s: The cloud sweeps the parked vehicles along and slams into a house. Handheld footage "
    "shot by a person standing on a hillside terrace above the village, high vantage looking down over the village street "
    "toward the erupting volcano; slight hand shake, the camera stays fixed on the terrace, tilting down no more than "
    "slightly and never descending, the erupting volcano always visible in the upper third of the frame, a corner of the "
    "terrace railing in the foreground; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes, no hi-vis "
    "PPE; responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. "
    "No readable signs, text or flags.")
KUL_V8_NOTION = "423d048d-625e-8142-b7b3-cde352e7d030"
KUL_V8_VEHICLES = {   # coğrafya cümlesinin araç kısmı (v8'de "old pickups and a painted school bus" Guatemala'nın)
    "V1": "pickup trucks and a tour bus",
    "V7": "small cars, scooters and a city bus",
    "V8": "pickup trucks and a yellow school bus",
}
KUL_V8_REPLACEMENTS = (
    ("a small town of low pastel houses with tin roofs, spread out with yards and trees between them, old pickups and a "
     "painted school bus parked along the roadside,", "{geo}, {vehicles} parked along the roadside,",
     "17 Ara toplu (3): coğrafya cümlesi (yer + o coğrafyanın park halindeki araçları)"),
    ("People watch from the rooftops while four villagers sprint up the road toward the camera.",
     "Five people watch from the rooftops while eight villagers sprint up the road toward the camera.",
     "17 Ara toplu (1a): dolu sahne en az 6 kişi, rakamla (Aşama 3 kuralı)"),
    ("One falls; right in front of him a power pole crashes across the road in sparks, and he scrambles up and runs on.",
     "{beat}", "beat yuvası (orta): v8'in kendi ortası"),
    ("on a hillside terrace above the village, high vantage looking down over the village street toward the erupting "
     "volcano", "{camera}", KAMERA_YUVASI),
    ("No readable signs, text or flags.", STYLE_LINE + " No readable signs, text or flags.", STYLE_LINE_WHY),
    # (6) sığma: yüksek kameralarda (K1/K2/K4/K5) 235-245 kelime; talimat gereği yalnız orta ve final kısaldı (açılış,
    # coğrafya, insan ve simge cümlelerine dokunulmadı). Orta: KUL_V8_ORTA_KISA (M_DIREK metni).
    ("The cloud sweeps the parked vehicles along and slams into a house.",
     "The cloud sweeps the parked vehicles into a house.", "17 Ara toplu (6): sığma, final kısaldı (v8 finalinin özü)"),
)
KUL_V8_ORTA = "One falls; right in front of him a power pole crashes across the road in sparks, and he scrambles up and runs on."
KUL_V8_ORTA_KISA = "One falls as a power pole crashes down beside him."
_RAKAM_17ARA = {   # mod: (hit'teki birebir parça, yeni, gerekçe) — dolu sahne (a)
    "orman": ("Five people run desperately,", "Six people run desperately,"),
    "sel": ("Five people immediately flee", "Six people immediately flee"),
    "hortum": ("Five people run away from the tornado.", "Six people run away from the tornado."),
    "meteor": ("Four people run off right below.", "Six people run off right below."),
}
HORTUM_ARAC_17ARA = ("Setting: {geo}.", "Setting: {geo}, with cars parked along the quay.",
                     "17 Ara toplu (1b): kara sahnesinde araç ifadesi (açılışta araç devrilmez kuralı aynen)")
SIMGE_ISTISNA_BUSH = ("17 Ara toplu (5): talimat: yakın simge yoksa kasaba tarifi + 'Australian bush town' yeterli")
_GEOS_17ARA_TOPLU = {
    "sel": {
        "S13": _geo("Toronto · CN Tower", "Kanada", "🇨🇦 Toronto",
                    "a Toronto district of brick buildings and streetcar tracks, wide asphalt roads, the CN Tower right "
                    "behind", landmark="CN Tower"),
        "S14": _geo("Köln · Katedral", "Avrupa", "🇩🇪 Köln",
                    "a Cologne district of old stone buildings by the Rhine, wide asphalt roads, Cologne Cathedral right "
                    "behind", landmark="Cologne Cathedral"),
        "S15": _geo("Hamburg · Elbphilharmonie", "Avrupa", "🇩🇪 Hamburg",
                    "a Hamburg harbor district of brick warehouses, wide asphalt roads, the Elbphilharmonie right behind",
                    landmark="Elbphilharmonie"),
        "S16": _geo("Londra · Tower Bridge", "Avrupa", "🇬🇧 Londra",
                    "a London district of brick terraces by the Thames, wide asphalt roads, Tower Bridge right behind",
                    landmark="Tower Bridge"),
    },
    "orman": {
        "O14": _geo("Vancouver · BC", "Kanada", "🇨🇦 Vancouver",
                    "a North Vancouver neighborhood among tall firs, the downtown Vancouver skyline right behind",
                    landmark="downtown Vancouver skyline"),
        "O15": _geo("Avustralya çalılık kasabası", "Okyanusya", "🇦🇺 Avustralya",
                    "an Australian bush town of tin-roofed houses among gum trees", simge_istisna=SIMGE_ISTISNA_BUSH),
    },
    "ates": {
        "A24": _geo("Vancouver · BC", "Kanada", "🇨🇦 Vancouver",
                    "the downtown Vancouver skyline close and large right behind",
                    landmark="downtown Vancouver skyline", city="Vancouver"),
        "A25": _geo("Avustralya çalılık kasabası", "Okyanusya", "🇦🇺 Avustralya",
                    "gum trees and tin-roofed houses all around", city="an Australian bush town",
                    simge_istisna=SIMGE_ISTISNA_BUSH),
    },
    "dalga": {
        "D12": _geo("Sidney · Opera House", "Okyanusya", "🇦🇺 Sidney",
                    "Sydney Harbour with the Sydney Opera House right behind",
                    shops="the row of harbourside cafés and shops", landmark="Sydney Opera House"),
    },
}
# Eklenmeyenler (gerçekçilik): raporda gerekçe
EKLENMEYEN_17ARA_TOPLU = {
    "Toronto · dev dalga": "Toronto Ontario Gölü kıyısında; gölde dev deniz dalgası (tsunami) gerçekçi değil",
    "Londra · hortum (karaya vurur / cadde)": ("Hat 1 hortum modu deniz kıyısında karaya vuran hortum, cadde modu "
                                               "palmiyeli sahil caddesi; Londra Thames kıyısında, ikisine de uymuyor"),
    "Hamburg · fırtına kabarması": "ayrı fırtına kabarması modu yok; 1962 Hamburg taşkını gibi caddeyi su basması olarak sel modunda",
}


def _apply_17ara_toplu() -> None:
    global REGIONS
    REGIONS = ("ABD", "Kanada", "Avrupa", "LatAm", "Okyanusya")
    k = MODES["kul"]
    k["hit_eski_17ara_toplu"] = k["hit"]
    k["replacements_eski_17ara_toplu"] = k["replacements"]
    k["hit"] = HIT_KUL_V8
    k["replacements"] = KUL_V8_REPLACEMENTS
    k["source_eski_17ara_toplu"] = k["source"]
    k["source"] = (f"Kaynak: 25 Kas 09:54 UTC üretimi (Notion {KUL_V8_NOTION}, f1b4def, 25 Kas paylaşımı, Guatemala v8), "
                   "birebir; coğrafya cümlesi + 17 Ara toplu insan sayısı")
    k["beats"]["M_HIT"]["active"] = False
    k["beats"]["M_HIT"]["kanit"] += "; PASİF: 17 Ara toplu, temel 25 Kas v8 (orta yuvası v8'in kendi ortası)"
    k["beats"]["M_DIREK"]["active"] = True
    assert k["beats"]["M_DIREK"]["text"] == KUL_V8_ORTA
    k["beats"]["M_DIREK"]["text_eski_17ara_toplu"] = KUL_V8_ORTA
    k["beats"]["M_DIREK"]["text"] = KUL_V8_ORTA_KISA   # (6) sığma: v8 ortasının kısa hâli
    k["beats"]["M_DIREK"]["kanit"] = "25 Kas v8 Guatemala (paylaşım 25 Kas, ilk başarılı v8): temelin kendi ortası"
    for gid, veh in KUL_V8_VEHICLES.items():
        k["geos"][gid]["vehicles"] = veh
    k["check_eski_17ara_toplu"] = k["check"]
    k["check"] = ("⚠️ v8 karşılaştırması: bulut ilk karede volkandan inip geniş ana yolun ucuna çarpıyor mu, yol "
                  "kenarında park halindeki araçlar var mı, sekiz kişi yoldan kameraya doğru koşuyor mu, biri düşüp "
                  "direk önüne devrilince kalkıp koşuyor mu, kamera terasta sabit mi?")
    for mod, (old, new) in _RAKAM_17ARA.items():
        m = MODES[mod]
        m.setdefault("replacements_eski_17ara_toplu", m["replacements"])
        m["replacements"] = (*m["replacements"], (old, new, "17 Ara toplu (1a): dolu sahne en az 6 kişi"))
    h = MODES["hortum"]
    h["replacements"] = tuple(r if r[1] != HORTUM_ARAC_17ARA[0] else (r[0], HORTUM_ARAC_17ARA[1], r[2] + " · "
                              + HORTUM_ARAC_17ARA[2]) for r in h["replacements"])
    assert any(HORTUM_ARAC_17ARA[1] == r[1] for r in h["replacements"])
    for mod, new in _GEOS_17ARA_TOPLU.items():
        for gid, g in new.items():
            assert gid not in MODES[mod]["geos"], (mod, gid)
            MODES[mod]["geos"][gid] = g
    for gid in ("A24",):
        MODES["ates"]["geos"][gid]["landmark_line"] = SIMGE_KISA_SATIR.format(landmark=MODES["ates"]["geos"][gid]["landmark"])
    CAMERA_SCENE_EXCLUDE["ates"]["G1"] = {"S1", "S2"}


_apply_17ara_toplu()


# ── 18 Ara 2026 (Bahadır) ────────────────────────────────────────────────────────────────────────────────────────
# (1) 🌋 Kül bulutu Hat 1 tabanı: 25 Kas v8 Guatemala yerine 4 Ara paylaşılan ⭐ Hit kopyası v11 Ekvador üretiminin Kie
#     prompt'u BİREBİR (Notion 42bd048d-625e-81d1-a98c-c4284ea1db8a, 3 Ara 02:18 UTC üretimi, fd6949d, iskelet
#     K3|S2|F2; paylaşım 4 Ara, 168.513 izlenme, v8'in ~10 katı). Değişen yalnız coğrafya cümlesi ({geo} + o
#     coğrafyanın park halindeki araçları; v8 ile aynı yuva). Orta ve final v11'in kendi metni. Kamera: K1 ("Hit
#     kamerası") = v11'in tepe yolu virajı kamerası birebir; 10 Ara kalıcı kamera kuralı gereği menü (K2/K4/K5 + G2)
#     aynen durur. Korkuluk ifadesi kameraya uyar: K1 "roadside railing" (v11 birebir), teras kameralarında "terrace
#     railing" (13 Eki / v8 metni).
#     Dolu sahne kapısı (a) için zorunlu tek ek: v11'in insan cümlesi rakamsız ("People watch ... a crowd of
#     villagers"); "a crowd" Hat 1 Aşama 3 kuralıyla da yasak (sayısız kalabalık, crowd_issues). Yalnız rakam girdi:
#     "Five people watch ... twelve villagers sprint" (v8'deki "eight villagers sprint" emsali), cümlenin geri kalanı
#     aynen. Stil satırı (STYLE_LINE, "people run at full speed") 16 Ara kuralı, v8'de olduğu gibi eklenir.
#     Yakın insan satırı ("No person or face close to the camera.") eklenmez: v11'de yok ve kalabalık kameranın hemen
#     altında, "big in frame" (ateş hortumu emsali, no_close_line).
HIT_KUL_V11 = (   # 3 Ara 02:18 UTC, 42bd048d-625e-81d1-a98c-c4284ea1db8a (4 Ara paylaşımı, Ekvador v11, 168.513)
    "0-4s: A pyroclastic cloud races down the volcano’s flank and slams into the far side of the wide town square with a "
    "white church of a small town of white adobe houses, spread out with yards and trees between them, old pickups and "
    "small trucks parked along the roadside, with an open stretch of road between the camera and the first houses. "
    "Glowing lava streaks down the volcano's cone. People watch from rooftops; from the first frame a crowd of villagers "
    "sprints toward the camera right below it, big in frame. 4-9s: One falls; right in front of him a power pole crashes "
    "across the road in sparks, and he scrambles up and runs on. 9-15s: The cloud swallows the church tower and slams "
    "into the houses around the square. Handheld footage shot by a person standing at a hillside road bend above the "
    "town, high vantage looking across the rooftops toward the erupting volcano; slight hand shake, the camera stays "
    "fixed, tilting down no more than slightly and never descending, the erupting volcano always visible in the upper "
    "third of the frame, a corner of the roadside railing in the foreground; one continuous shot, no zoom, no cuts. "
    "Bystanders wear civilian clothes. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. No "
    "readable signs, text or flags.")
KUL_V11_NOTION = "42bd048d-625e-81d1-a98c-c4284ea1db8a"
KUL_V11_CAMERA = ("at a hillside road bend above the town, high vantage looking across the rooftops toward the erupting "
                  "volcano")
KUL_V11_RAILINGS = {"K1": "roadside", "K2": "terrace", "K3": "terrace", "K4": "terrace", "K5": "terrace"}
KUL_V11_PEOPLE = ("People watch from rooftops; from the first frame a crowd of villagers sprints toward the camera right "
                  "below it, big in frame.",
                  "Five people watch from rooftops; from the first frame twelve villagers sprint toward the camera right "
                  "below it, big in frame.")
KUL_V11_REPLACEMENTS = (
    ("a small town of white adobe houses, spread out with yards and trees between them, old pickups and small trucks "
     "parked along the roadside,", "{geo}, {vehicles} parked along the roadside,",
     "18 Ara (1): coğrafya cümlesi (yer + o coğrafyanın park halindeki araçları), v8 ile aynı yuva"),
    (*KUL_V11_PEOPLE, "18 Ara (1): dolu sahne (a) en az 6 kişi rakamla + Aşama 3 sayısız kalabalık yasağı; yalnız rakam"),
    ("One falls; right in front of him a power pole crashes across the road in sparks, and he scrambles up and runs on.",
     "{beat}", "beat yuvası (orta): v11'in kendi ortası (tek aktif beat, metin birebir)"),
    (KUL_V11_CAMERA, "{camera}", "kamera yuvası: K1 = v11'in kendi kamerası (birebir), K2/K4/K5 + göz hizası menüde"),
    ("a corner of the roadside railing in the foreground", "a corner of the {railing} railing in the foreground",
     "korkuluk kameraya uyar: K1 roadside (v11 birebir), teras kameraları terrace"),
    ("No readable signs, text or flags.", STYLE_LINE + " No readable signs, text or flags.", STYLE_LINE_WHY),
)


# Sığma (230 kelime): v11 metni ~214 kelime; coğrafya cümlesi uzun olan Hawaii (234) ve Washington (236) sınırı aşıyordu.
# Talimat gereği değişebilen tek yer coğrafya cümlesi olduğundan yalnız o kısaldı (simge adı cümlede aynen).
KUL_V11_GEO_TEXT = {
    "V1": "a Big Island town of plantation houses below Kīlauea",
    "V8": "a fir-lined Washington town below Mount St. Helens",
}


# (3) Coğrafya dengesi: ani selde ABD 4 / Avrupa 5 idi; Paris ve Lizbon pasif (ABD 4, Avrupa 3, Kanada 1, LatAm 1)
SEL_PASIF_18ARA = {"S5": "18 Ara (3): coğrafya dengesi, ABD payı (Paris pasif)",
                   "S6": "18 Ara (3): coğrafya dengesi, ABD payı (Lizbon pasif)"}


def _apply_18ara() -> None:
    k = MODES["kul"]
    for key in ("hit", "replacements", "source", "cameras", "cameras_pasif", "cameras_erupts", "check"):
        k[f"{key}_eski_18ara"] = k.get(key)
    k["hit"] = HIT_KUL_V11
    k["replacements"] = KUL_V11_REPLACEMENTS
    k["source"] = (f"Kaynak: 3 Ara 02:18 UTC üretimi (Notion {KUL_V11_NOTION}, fd6949d, 4 Ara paylaşımı, Ekvador v11, "
                   "168.513), birebir; yalnız coğrafya cümlesi (+ dolu sahne rakamı)")
    k["cameras"] = {**k["cameras"], "K1": KUL_V11_CAMERA}
    k["railings"] = KUL_V11_RAILINGS
    k["no_close_line"] = True
    k["beats"]["M_DIREK"]["text"] = KUL_V8_ORTA   # v11 ortası = v8'in uzun ortası (birebir)
    k["beats"]["M_DIREK"]["active"] = True
    k["beats"]["M_DIREK"]["kanit"] = "4 Ara v11 Ekvador (168.513): tabanın kendi ortası, birebir"
    k["beats"]["M_HIT"]["active"] = False
    k["check"] = ("⚠️ v11 karşılaştırması: bulut ilk karede volkandan inip beyaz kiliseli meydanın ucuna çarpıyor mu, "
                  "kalabalık ilk karede kameranın altında kameraya koşuyor mu (kadrajda büyük), biri düşüp direk "
                  "devrilince kalkıp koşuyor mu, bulut kilise kulesini yutuyor mu, kamera tepe yolu virajında sabit mi?")
    for gid, text in KUL_V11_GEO_TEXT.items():   # sığma: yalnız coğrafya cümlesi kısaldı
        g = k["geos"][gid]
        g["text_eski_18ara"] = g["text"]
        g["text"] = text
    for gid, why in SEL_PASIF_18ARA.items():   # (3) coğrafya dengesi: kod ve metin duruyor, seçilmez
        g = MODES["sel"]["geos"][gid]
        assert not g.get("pasif"), gid
        g["pasif"] = why


_apply_18ara()


# ── 22 Ara 2026 BÜYÜK DÜZELTME (Bahadır) ────────────────────────────────────────────────────────────────────────────
# Rapor: reports/buyuk_duzeltme_2026-12-22.md. Eski değerler "*_eski_22ara" anahtarlarında.
#
# MADDE 1 🔥 ATEŞ HORTUMU (en önemli). Notion karşılaştırması: 28 Kas Yunanistan hit'i (26 Kas 10:15 UTC, 508.005,
#   HAT 1 tabanı HIT_ATES) huni cümleleri; 17 Ara gece eklenen "ilk karede huni zaten {place}'te ilerliyor" cümlesi
#   hit'in "tears out of a burning forest into" cümlesinin ÖNÜNE eklenmişti (huni hem caddede hem ormandan çıkıyor:
#   çelişki) ve mod ekine iki yeni huni cümlesi yazılmıştı (smoke column / mushroom-shaped cap).
#   1.3: huni cümlesi Yunanistan prompt'undan birebir ("a colossal spinning fire tornado, a twisting funnel several
#        times taller than the houses and trees, ... its wide base engulfing the houses"); mod ekindeki yeni yazılmış
#        iki huni cümlesi silindi (mod eki boş).
#   1.4: kötü şekli anan yasak ifadeler çıktı: stil ekindeki "never a straight plume or explosion" (hit'te vardı;
#        talimat 1.4 açıkça sayıyor, 1.3'ün üstünde), mod ekindeki "never a smoke column", "never a mushroom-shaped
#        cap". Yerine bir şey eklenmedi.
#   1.5: "ormandan çıkıp meydana dalar" (tears out of a burning forest into) silindi; açılış yalnız "ilk karede huni
#        zaten bulvarda/meydanda/kavşakta, kameradan bir sokak uzaklıkta".
#   1.6: S1 bulvar / S2 meydan / S3 kavşak yalnız mekân tarifi ({geo} yuvası; değişmedi).
#   1.7: PASİF M2 "The funnel rips a roof off." ve F1 "Debris flies past the camera."; AKTİF M1 araba fırlar, M3 direk,
#        F2 otobüs devrilir + eksikler eklendi: M4 "a burning tree is torn out and thrown into the street", F3 "the
#        funnel lifts a pickup truck and hurls it across the {place}" (S1'de "boulevard"). M1+F3 (iki araç fırlatma
#        arka arkaya) yasak çift.
#   1.8: bütün aktif çiftler bütün kamera/sahne/coğrafyalarda sınıra sığar (test); re-roll beat hafızası
#        (_LAST_ONAY_BEAT, reroll_beats) iki ve daha fazla seçenekte farklı çift verir.
ATES_ACILIS_ESKI_22ARA = ("0-4s: A colossal spinning fire tornado, a twisting funnel several times taller than the "
                          "houses and trees, tears out of a burning forest into a residential area of Greece, its wide "
                          "base engulfing the houses.")
ATES_ACILIS_22ARA = ("0-4s: In the very first frame a colossal spinning fire tornado, a twisting funnel several times "
                     "taller than the houses and trees, is already one block from the camera on {geo}, its wide base "
                     "engulfing the houses.")
ATES_STIL_ESKI_22ARA = "A rotating funnel of flame with orbiting debris, never a straight plume or explosion."
ATES_STIL_22ARA = "A rotating funnel of flame with orbiting debris."
ATES_YASAK_SEKIL_22ARA = ("mushroom", "smoke column", "straight plume", "plume", "column", "cap,", "cap.",
                          "No mushroom clouds")
ATES_MIDS_22ARA = {"M1": ("The funnel hurls a car skyward.", True), "M2": ("The funnel rips a roof off.", False),
                   "M3": ("A burning power pole falls.", True),
                   "M4": ("A burning tree is torn out and thrown into the street.", True)}
ATES_FINALS_22ARA = {"F1": ("Debris flies past the camera.", False), "F2": ("The funnel flips a bus.", True),
                     "F3": ("The funnel lifts a pickup truck and hurls it across the {place}.", True)}
ATES_YASAK_CIFT_22ARA = {("M1", "F3"): "iki araç fırlatma arka arkaya (orta araba, final kamyonet)"}
ATES_PASIF_NEDEN_22ARA = {"M2": "22 Ara (1.7): zayıf an (çatı uçar), pasif",
                          "F1": "22 Ara (1.7): zayıf final (moloz geçer), pasif"}

# MADDE 4a 🌊 ANİ SEL HAT 1: açılışın yalnız ilk cümlesi "zaten var olan durum" (su davranışı aynen). Eski ikinci
#   cümle "Six people immediately flee from the overpowering surge." çıktı: yeni cümle altı kişiyi zaten söylüyor
#   (ikisi birlikte on iki kişi ve öznesiz "surge" olurdu).
# MADDE 5: "the green delivery van" coğrafyaya göre (aynı hareket: kalkar, döner, park etmiş arabalara çarpar); araç
#   ekseni son 2 üretimde tekrar etmez (coğrafyanın havuzu tek araçsa o gelir); Onay'da renk ve tür.
SEL_ACILIS_ESKI_22ARA = ("A waist-high wall of brown muddy floodwater surges into the street. Six people immediately "
                         "flee from the overpowering surge.")
SEL_ACILIS_22ARA = ("In the very first frame the street is already flooded waist-high, brown muddy water rushing "
                    "between the parked cars toward the camera, and six people are sprinting through it toward the "
                    "camera.")
SEL_ARAC_ESKI_22ARA = "The green delivery van is lifted"
SEL_ARAC_22ARA = "The {vehicle} is lifted"
SEL_ARAC_TR_22ARA = {"yellow taxi van": ("sarı", "taksi minibüsü"), "white box truck": ("beyaz", "kasalı kamyon"),
                     "white delivery van": ("beyaz", "teslimat minibüsü"), "white parcel van": ("beyaz", "kargo minibüsü"),
                     "red pickup truck": ("kırmızı", "kamyonet"), "silver minibus": ("gümüş", "minibüs")}
SEL_ARAC_DIGER_22ARA = ("white box truck", "silver minibus", "red pickup truck")
SEL_ARAC_GEO_22ARA = {"S4": ("yellow taxi van", "white box truck"),   # New York
                      "S16": ("white delivery van",),                  # Londra
                      "S14": ("white parcel van",), "S15": ("white parcel van",),   # Köln, Hamburg
                      "S13": ("red pickup truck",)}                    # Toronto
SEL_ARAC_BLOCK_22ARA = 2
# 1.8 kuralı: yeni açılış +5 kelime getirince New York + K2'de bazı beat/araç birleşimleri 231 kelimeye çıktı; beat'e
# dokunulmadı, K2 kamera cümlesindeki tekrar ("of the street", cümle sonunda "down the street" zaten var) çıktı.
SEL_K2_22ARA = ("on the flat rooftop of the building on the opposite corner of the street, at the same height, looking "
                "diagonally down the street",
                "on the flat rooftop of the building on the opposite corner, at the same height, looking diagonally "
                "down the street")

# MADDE 8 🌋 KÜL v11: "wide town square with a white church" ve final "the cloud swallows the church tower" coğrafyaya
#   göre odak binası (Washington kereste fabrikası + su kulesi, Napoli kubbeli kilise, Hawaii şeker fabrikası bacası).
KUL_FOCUS_22ARA = {
    "V1": ("an old sugar mill chimney", "the sugar mill chimney"),              # Hawaii
    "V2": ("a lumber mill with a tall water tower", "the water tower"),         # Washington (pasif)
    "V3": ("a wooden cannery with a tall smokestack", "the cannery smokestack"),   # Alaska (pasif)
    "V4": ("a yellow baroque church", "the church facade"),                     # Antigua (pasif)
    "V5": ("a whitewashed adobe chapel", "the chapel"),                         # Ekvador (pasif)
    "V6": ("a stone bell tower", "the bell tower"),                             # Sicilya (pasif)
    "V7": ("a domed church", "the church dome"),                                # Napoli
    "V8": ("a lumber mill with a tall water tower", "the water tower"),         # Washington
}
KUL_KILISE_ESKI_22ARA = ("with a white church of", "The cloud swallows the church tower")
# 1.8 kuralı (beat asla zayıflamaz, önce sahne metni kısalır): Washington odak binası +4 kelime getirince yüksek
# kameraların hiçbirinde sığmıyordu (231-235); yalnız coğrafya cümlesi kısaldı ("Washington" yazısı çıktı, simge
# Mount St. Helens aynen; "yellow school bus" -> "school bus").
KUL_KISA_22ARA = {"V8": {"text": "a fir-lined town below Mount St. Helens", "vehicles": "pickup trucks and a school bus"}}
# Hawaii (+1 kelime, "an old sugar mill chimney") ve Washington K5'te 233 kelimeye çıktı (22 Ara öncesi kül'ün 15
# birleşiminin hepsi sığıyordu): K5 kamera cümlesi kısaldı, anlam aynı ("right", "flat", "erupting" tekrarları; volkanın
# her an kadrajda olduğu stil ekinde aynen duruyor). Böylece 15 birleşimin hepsi yine sığar.
KUL_K5_22ARA = ("on the rooftop terrace of the corner building beside the action, looking diagonally along the street "
                "toward the volcano")


def _apply_22ara() -> None:
    a = MODES["ates"]
    for key in ("replacements", "beats", "mod_ek", "check"):
        a[f"{key}_eski_22ara"] = a[key]
    reps = []
    for old, new, why in a["replacements"]:
        if old == "0-4s: A colossal spinning fire tornado":   # 17 Ara gece açılışı (çelişki) çıktı
            continue
        if old == "into a residential area of Greece,":   # açılış tek parça değişimle kuruluyor
            continue
        reps.append((old, new, why))
    reps.insert(0, (ATES_ACILIS_ESKI_22ARA, ATES_ACILIS_22ARA,
                    "22 Ara (1.3 + 1.5): huni cümlesi Yunanistan hit'inden birebir; 'tears out of a burning forest "
                    "into' çıktı, huni ilk karede {geo} sahnesinde, kameradan bir sokak uzakta"))
    reps.append((ATES_STIL_ESKI_22ARA, ATES_STIL_22ARA, "22 Ara (1.4): kötü şekli anan yasak ifade çıktı"))
    a["replacements"] = tuple(reps)
    a["mod_ek"] = ""   # 1.3/1.4: yeni yazılmış iki huni cümlesi silindi
    beats = {}
    for mk, (mt, ma) in ATES_MIDS_22ARA.items():
        for fk, (ft, fa) in ATES_FINALS_22ARA.items():
            key = f"{mk}{fk}"
            old = a["beats"].get(key) or {}
            active = ma and fa and (mk, fk) not in ATES_YASAK_CIFT_22ARA
            why = (ATES_PASIF_NEDEN_22ARA.get(mk) or ATES_PASIF_NEDEN_22ARA.get(fk)
                   or (f"22 Ara: yasak çift, {ATES_YASAK_CIFT_22ARA[(mk, fk)]}" if (mk, fk) in ATES_YASAK_CIFT_22ARA
                       else None))
            kanit = old.get("kanit") or "22 Ara talimatı (1.7)"
            beats[key] = {"text": f"{mt} 9-15s: {ft}", "active": active, "orta": mk, "final": fk,
                          "kanit": f"PASİF ({why}); eski kanıt: {kanit}" if why else kanit,
                          **({"pasif": why} if why else {})}
    for k, v in a["beats"].items():   # eski tek beat'ler (M_HIT/M_AGAC/M_EV) pasif kayıt olarak durur
        if k not in beats:
            beats[k] = v
    a["beats"] = beats
    a["check"] = ("⚠️ Kontrol: ilk karede dev ateş hortumu zaten bulvar/meydan/kavşakta, kameradan bir sokak uzakta "
                  "mı (ormandan çıkış yok), huni dönen alevden mi, tepesi kesilmiyor mu, sekiz kişi ve arabalar "
                  "kameraya doğru kaçıyor mu, orta ve final büyük an mı, kamera sabit mi?")
    s = MODES["sel"]
    for key in ("replacements", "check"):
        s[f"{key}_eski_22ara"] = s[key]
    reps = [r for r in s["replacements"] if r[0] != "Five people immediately flee"]
    reps.insert(0, ("A waist-high wall of brown muddy floodwater surges into the street. Five people immediately flee "
                    "from the overpowering surge.", SEL_ACILIS_22ARA,
                    "22 Ara (4a): ilk cümle zaten var olan durum (su davranışı aynen); eski insan cümlesi yeni cümlede"))
    reps.append(("The green delivery van is lifted", SEL_ARAC_22ARA,
                 "22 Ara (5): araç coğrafyaya göre (aynı hareket), son 2 üretimde tekrar etmez"))
    s["replacements"] = tuple(reps)
    assert s["cameras"]["K2"] == SEL_K2_22ARA[0]
    s["cameras_eski_22ara"] = dict(s["cameras"])
    s["cameras"] = {**s["cameras"], "K2": SEL_K2_22ARA[1]}
    s["vehicles"] = tuple(dict.fromkeys(v for vs in (*SEL_ARAC_GEO_22ARA.values(), SEL_ARAC_DIGER_22ARA) for v in vs))
    s["vehicle_block"] = SEL_ARAC_BLOCK_22ARA
    s["vehicle_tr"] = SEL_ARAC_TR_22ARA
    for gid, g in s["geos"].items():
        g["vehicles_pool"] = SEL_ARAC_GEO_22ARA.get(gid, SEL_ARAC_DIGER_22ARA)
    s["check"] = s["check"].replace("yeşil minibüs", "araç (coğrafyaya göre)") if "yeşil minibüs" in s["check"] \
        else s["check"]
    k = MODES["kul"]
    for key in ("replacements", "check"):
        k[f"{key}_eski_22ara"] = k[key]
    k["replacements"] = tuple(k["replacements"]) + (
        (KUL_KILISE_ESKI_22ARA[0], "with {focus} of", "22 Ara (8): meydanın odak binası coğrafyaya göre"),
        (KUL_KILISE_ESKI_22ARA[1], "The cloud swallows {focus_final}", "22 Ara (8): final odak binasını yutar"))
    k["cameras_eski_22ara"] = dict(k["cameras"])
    k["cameras"] = {**k["cameras"], "K5": KUL_K5_22ARA}
    for gid, vals in KUL_KISA_22ARA.items():
        for f, v in vals.items():
            k["geos"][gid][f"{f}_eski_22ara"] = k["geos"][gid][f]
            k["geos"][gid][f] = v
    for gid, (focus, final) in KUL_FOCUS_22ARA.items():
        k["geos"][gid]["focus"] = focus
        k["geos"][gid]["focus_final"] = final
    k["check"] = (k["check"].replace("beyaz kiliseli meydanın", "odak binalı meydanın (coğrafyaya göre)")
                  .replace("kilise kulesini", "odak binasını"))


_apply_22ara()


# MADDE 10 ⭐ HIT KOPYASI (DOLU)  [hit tam 230 kelime: simge tarifleri Dallas'ınki kadar kısa, şehir adı iki kelimeyse
#   tarif iki kelime kısa; hepsi ≤230, test]: Hat 2 yeşil supercell dolusu Dallas üretimi (16 Ara 16:07 UTC, Notion
#   438d048d-625e-8183-bf58-eafaf581306c, hat2-v1; 19 Ara paylaşımı 43.832 izlenme, paylaşım %4,9) Kie prompt'u
#   BİREBİR dondurulmuş hit. Değişen yalnız coğrafya + simge (şehir adı "in {city}" ve Setting cümlesi). Kamera hit'teki
#   gibi (arabanın açık arka kapısı, göğüs hizası, sabit): talimat açıkça "kamera hit'teki gibi" dediği için yüksek
#   kamera kuralının istisnası, kamera menüsü tek seçenek. Açılıştaki "dolu zaten yağıyor, kasa buz dolu" birebir.
HIT_DOLU = (
    "In the very first frame giant hailstones are already smashing into the parked cars of a downtown street in Dallas "
    "under a deep green-tinted supercell sky. Hailstones the size of golf balls bounce off the asphalt and pile up white "
    "in the bed of a dark red pickup truck parked at the curb right in front of the camera. Six people sprint across the "
    "street into a gas station. The pickup's rear window shatters, then the windshields of the parked cars along the "
    "street burst one after another and the gas station's front windows smash. In the final seconds a dark funnel drops "
    "from the base of the green cloud beyond the last buildings and touches down. Filmed from the open rear door of a car "
    "parked right behind the pickup, at chest height, steady; the camera never pans, turns or follows; one continuous "
    "shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday "
    "clothes, never hi-vis PPE on civilians; no white hazmat suits. Raw natural light matching the weather, never glossy "
    "or CGI. Real time, never slow motion, people run at full speed. No readable signs, text or flags. Setting: a "
    "downtown Dallas street, Reunion Tower — a tall concrete tower topped by a lattice ball — standing close and large "
    "right behind the street, clearly recognizable and untouched.")
DOLU_NOTION = "438d048d-625e-8183-bf58-eafaf581306c"
DOLU_KAMERA = "from the open rear door of a car parked right behind the pickup, at chest height, steady"
DOLU_GEO_KALIP = ("a downtown {city} street, {landmark} — {desc} — standing close and large right behind the street, "
                  "clearly recognizable and untouched.")
DOLU_GEOS = {   # (ad, bölge, düğme, şehir, simge, simge tarifi)
    "D1": ("Dallas (hit)", "ABD", "🇺🇸 Dallas", "Dallas", "Reunion Tower", "a tall concrete tower topped by a lattice ball"),
    "D2": ("Calgary", "Kanada", "🇨🇦 Calgary", "Calgary", "Calgary Tower", "a slim concrete tower topped by a round deck"),
    "D3": ("Chicago", "ABD", "🇺🇸 Chicago", "Chicago", "Willis Tower",
           "a very tall black stepped skyscraper with two antennas"),
    "D4": ("Oklahoma City", "ABD", "🇺🇸 Oklahoma City", "Oklahoma City", "Devon Tower",
           "a slim, very tall glass skyscraper"),
}


def _dolu_mode() -> dict:
    geos_ = {}
    for gid, (name, region, button, city, lm, desc) in DOLU_GEOS.items():
        geos_[gid] = _geo(name, region, button, DOLU_GEO_KALIP.format(city=city, landmark=lm, desc=desc),
                          landmark=lm, city=city, landmark_in_setting=True)
    assert geos_["D1"]["text"] in HIT_DOLU, "Dallas setting hit'te birebir olmalı"
    return {
        "code": "h1d", "button": "⭐ Hit kopyası (dolu)", "event": "Giant hail and a tornado under a green supercell",
        "domain": "hat2_disasters", "notion_event": "Dolu · yeşil supercell (Hit kopyası)", "spot": "open rear door of a car",
        "tag": "H1D",
        "source": (f"Kaynak: 16 Ara 16:07 UTC Hat 2 dolu üretimi (Notion {DOLU_NOTION}, 19 Ara paylaşımı, Dallas, 43.832, "
                   "paylaşım %4,9), birebir; yalnız coğrafya + simge"),
        "hit": HIT_DOLU, "labels": False, "slot": "yok", "tail_start": "Filmed from the open rear door",
        "replacements": (
            ("street in Dallas under", "street in {city} under", "coğrafya yuvası (şehir adı)"),
            ("Setting: " + geos_["D1"]["text"], "Setting: {geo}", "coğrafya + simge yuvası"),
        ),
        "cameras": {"K1": DOLU_KAMERA},
        "camera_hit_istisna": "22 Ara (10): kamera hit'teki gibi (göğüs hizası, araba arka kapısı); talimat",
        "beats": {"HIT": {"text": "", "active": True, "kanit": "19 Ara Dallas paylaşımı (43.832, paylaşım %4,9)"}},
        "geos": geos_, "mod_ek": "", "no_close_line": True,
        "check": ("⚠️ Hit karşılaştırması: ilk karede dolu zaten park etmiş arabalara çarpıyor mu, kamyonet kasası buz "
                  "dolu mu, altı kişi benzinliğe koşuyor mu, camlar sırayla patlıyor mu, sonda yeşil bulutun altından "
                  "huni iniyor mu, kamera arka kapıda sabit mi, simge yakın ve büyük mü?"),
    }


MODES["dolu"] = _dolu_mode()
CODES["h1d"] = "dolu"
_MEMORY["dolu"] = []
_landmark_line_22ara = landmark_line


def landmark_line(mod: str, geo: str) -> str:
    """22 Ara (10): dolu hit'inin simge cümlesi Setting'in kendisi; ayrıca simge satırı eklenmez."""
    if MODES[mod]["geos"][geo].get("landmark_in_setting"):
        return ""
    return _landmark_line_22ara(mod, geo)


# MADDE 13.4: stil ekinin sonunda aksiyon cümlesi (core.acilis_kapisi.AKSIYON_134; muaflar AKSIYON_MUAF)
_tail_eski_22ara = tail


def tail(mod: str, geo: str, beat: str = None, vehicle: str | None = None, camera: str = "K1") -> str:
    import core.acilis_kapisi as ak
    t = _tail_eski_22ara(mod, geo, beat, vehicle, camera)
    if MODES[mod]["geos"][geo].get("aksiyon_yok"):   # 26 Ara: Amalfi (11 Ara Rio promptunda bu cümle yok)
        return t
    return ak.aksiyon_ekle(f"hat1:{mod}", t)


# ── 22 Ara 2026 (2. tur) 🔥 ATEŞ HORTUMU İLERLEME (Bahadır) ──────────────────────────────────────────────────────────
# Rapor: reports/ates_hortumu_ilerleme_2026-12-22.md. LA testi (hit kamerası, M3 + F3): huni şekli düzeldi ama hortum
# 15 sn kavşağın arkasında yerinde durdu; 8. sn civarı kamera yakınlaştı. aef6aa9 açılışı yalnız NEREDE olduğunu
# söylüyordu. Huni cümleleri (Yunanistan tarifi) ve aef6aa9'un diğer düzeltmeleri aynen; değişen:
#   1.1 açılış: "is already one block from the camera" + "and advancing steadily straight {yön} toward the camera"
#       (S1 "down the street", S2 "down the square", S3 "across the intersection").
#   2.1 stil eki: huni sürekli ilerler, sonda çok daha yakın (huni stil cümlesinin hemen ardından, cümle aynen).
#   2.2 orta havuzu: M5 sahneye göre (S1/S2 cadde, S3 kavşak); M1/M3/M4, F2/F3 aynen aktif.
#   3.1 bütün yüksek kameralar (K1 hit, K2 karşı köşe, K4 balkon, K5 köşe çatı) ortak kamera cümlesi "no zoom, no
#       cuts" + "the camera never moves closer, the framing stays the same from the first frame to the last".
#   2.4 / 3.2 sığma: üç ekleme 420 birleşimin 29'unu 230'un üstüne çıkardı (en uzun 235, A21 Griffith + M5F3 + S3).
#       Beat, kamera, coğrafya ELENMEDİ; huni ve simge cümlelerine dokunulmadı. Stil ekindeki iki TEKRAR çıktı:
#       "one continuous shot," ("no cuts" aynı şeyi söylüyor) ve "the camera stays fixed," (yeni "the camera never
#       moves closer, the framing stays the same from the first frame to the last" aynı kısıtı daha güçlü söylüyor).
#       Sonuç: 420 birleşimin hepsi sığar (test).
ATES_ACILIS_KONUM_22ARA2 = "is already one block from the camera on {geo}"
ATES_ACILIS_ILERLE_22ARA2 = ("is already one block from the camera and advancing steadily straight {ilerle_acilis} "
                             "toward the camera on {geo}")
ATES_ILERLE_ACILIS_22ARA2 = {"S1": "down the street", "S2": "down the square", "S3": "across the intersection"}
ATES_ILERLE_STIL_22ARA2 = ("The funnel keeps advancing toward the camera the whole time and ends much closer than it "
                           "started.")
ATES_ILERLE_ORTA_22ARA2 = {
    "S1": "The funnel advances down the street toward the camera, swallowing parked cars as it comes.",
    "S2": "The funnel advances down the street toward the camera, swallowing parked cars as it comes.",
    "S3": "The funnel crosses the intersection toward the camera, swallowing the traffic lights and stopped cars.",
}
ATES_KAMERA_ESKI_22ARA2 = "no zoom, no cuts."
ATES_TEKRAR_22ARA2 = (("slight hand shake, the camera stays fixed, an empty foreground;",
                       "slight hand shake, an empty foreground;",
                       "22 Ara (2. tur, 2.4): tekrar, yeni kamera cümlesi (never moves closer, framing stays) söylüyor"),
                      ("one continuous shot, no zoom, no cuts.", "no zoom, no cuts.",
                       "22 Ara (2. tur, 2.4): tekrar, 'no cuts' aynı şeyi söylüyor"))
ATES_KAMERA_22ARA2 = ("no zoom, no cuts, the camera never moves closer, the framing stays the same from the first "
                      "frame to the last.")


def _apply_22ara_ilerleme() -> None:
    a = MODES["ates"]
    for key in ("replacements", "beats", "check"):
        a[f"{key}_eski_22ara2"] = a[key] if key != "beats" else dict(a[key])
    reps = list(a["replacements"])
    old, new, why = reps[0]
    assert old == ATES_ACILIS_ESKI_22ARA and new.count(ATES_ACILIS_KONUM_22ARA2) == 1, "22 Ara açılışı bekleniyor"
    reps[0] = (old, new.replace(ATES_ACILIS_KONUM_22ARA2, ATES_ACILIS_ILERLE_22ARA2),
               why + " · 22 Ara (2. tur, 1.1): ilk karede hem yakında hem kameraya doğru ilerliyor")
    reps.append((ATES_STIL_22ARA, f"{ATES_STIL_22ARA} {ATES_ILERLE_STIL_22ARA2}",
                 "22 Ara (2. tur, 2.1): huni video boyunca ilerler (huni stil cümlesi aynen)"))
    reps.extend(ATES_TEKRAR_22ARA2)
    reps.append((ATES_KAMERA_ESKI_22ARA2, ATES_KAMERA_22ARA2,
                 "22 Ara (2. tur, 3.1): bütün yüksek kameralar yakınlaşmaz, kadraj sabit"))
    a["replacements"] = tuple(reps)
    for sid, sc in a["scenes"].items():
        sc["ilerle_acilis"] = ATES_ILERLE_ACILIS_22ARA2[sid]
        sc["ilerle_orta"] = ATES_ILERLE_ORTA_22ARA2[sid]
    a["ilerle_orta_varsayilan"] = ATES_ILERLE_ORTA_22ARA2["S1"]
    for fk, (ft, fa) in ATES_FINALS_22ARA.items():
        why = ATES_PASIF_NEDEN_22ARA.get(fk)
        kanit = "22 Ara (2. tur) talimatı (2.2): huni kameraya doğru ilerler"
        a["beats"][f"M5{fk}"] = {"text": f"{{ilerle_orta}} 9-15s: {ft}", "active": fa, "orta": "M5", "final": fk,
                                 "kanit": f"PASİF ({why}); {kanit}" if why else kanit, **({"pasif": why} if why else {})}
    a["check"] = ("⚠️ Kontrol: ilk karede dev ateş hortumu zaten bulvar/meydan/kavşakta, kameradan bir sokak uzakta "
                  "ve kameraya doğru ilerliyor mu, 15 sn boyunca yaklaşıp sonda çok daha yakında mı (yerinde durmuyor), "
                  "huni dönen alevden mi, tepesi kesilmiyor mu, sekiz kişi ve arabalar kameraya doğru kaçıyor mu, orta "
                  "ve final büyük an mı, kamera sabit ve hiç yakınlaşmıyor mu (zoom yok)?")


_apply_22ara_ilerleme()


# ── 22 Ara 2026 (3. tur) 🔥 ATEŞ HORTUMU · YANDAN GEÇİŞ · HAT 2 (Bahadır) ─────────────────────────────────────────────
# Rapor: reports/ates_yandan_gecis_2026-12-22.md. Sabahki LA testi (aef6aa9, Hit kopyası, S3 kavşak, K1, M3 + F3) huniyi
# doğru verdi, tek sorun hortumun yerinde durmasıydı; fdc3149'da "kameraya doğru" ilerletince Seedance huniyi büyütüp
# ateş duvarına çevirdi. Bu mod AYRI bir mod (⭐ Hit kopyası (ateş hortumu) HAT 1 aynen durur): temeli aef6aa9'daki
# ateş hortumu yapısı (replacements_eski_22ara2 / beats_eski_22ara2: huni cümleleri, S1-S3, M/F havuzu, kamera
# cümleleri, stil eki), fdc3149 değişiklikleri YOK (advancing açılışı, "keeps advancing" stil cümlesi, M5, "never moves
# closer", tekrar elemeleri). Değişen yalnız:
#   (3) açılışta konum/hareket kısmı: "is already one block from the camera on {geo}" yerine sola yerleşik, soldan
#       sağa geçen huni (S1 street, S2 square, S3 intersection; talimattan birebir). Huni tarifi kelimeleri aynen.
#   (4) stil ekine, huni stil cümlesinin hemen ardına tek cümle (talimattan birebir).
#   (5) kamera: yalnız yüksek kameralar (K1 hit, K2 karşı köşe, K4 balkon, K5 köşe çatı; göz hizası yok); kamera
#       cümlesi "no zoom, no cuts, the framing stays the same from the first frame to the last." (talimattan birebir).
#   (6) yandan harekete uymayan beat: aef6aa9 havuzunda huninin kameraya yaklaşmasını gerektiren aktif beat yok (M1
#       araba fırlar, M3 direk düşer, M4 ağaç sokağa savrulur, F2 otobüs devrilir, F3 kamyonet {place} boyunca
#       savrulur: hepsi huninin olduğu yerde). F1 "Debris flies past the camera." (moloz kameranın yanından geçer,
#       yakınlık ister) ve M2 aef6aa9'daki gibi pasif; M1+F3 yasak çifti aynen. Ek pasif yok.
#   (7) sığma (230/1400): bu modda hiçbir metin kısaltılmadı; sığmayan birleşim olsaydı fits() onu seçmezdi, rapora
#       yazılırdı (test: hepsi sığar).
YANDAN_MOD = "ates_yandan"
YANDAN_KONUM_ESKI = "is already one block from the camera on {geo}"   # aef6aa9 açılışındaki konum kısmı
YANDAN_KONUM = ("is already at the left side of the {yandan_yer} and sweeping quickly from left to right across it, "
                "passing in front of the camera at the same distance the whole time on {geo}")
YANDAN_YER = {"S1": "street", "S2": "square", "S3": "intersection"}
YANDAN_STIL = "The funnel keeps moving sideways across the frame at a steady quick pace and never comes closer to the camera."
YANDAN_KAMERA_ESKI = "no zoom, no cuts."
YANDAN_KAMERA = "no zoom, no cuts, the framing stays the same from the first frame to the last."
# fdc3149'a özgü cümleler (bu modda GİRMEZ; test)
YANDAN_YASAK_FDC3149 = ("advancing steadily", "toward the camera on", "keeps advancing toward the camera",
                        "ends much closer than it started", "the camera never moves closer",
                        "The funnel advances down the street toward the camera",
                        "The funnel crosses the intersection toward the camera")
YANDAN_PASIF_EK: dict[str, str] = {}   # (6): yandan harekete uymadığı için bu modda ayrıca pasif yapılan beat yok
YANDAN_PASIF_KALAN = {"M2": "aef6aa9 (22 Ara 1.7): zayıf an (çatı uçar)",
                      "F1": "aef6aa9 (22 Ara 1.7): zayıf final; ayrıca moloz kameranın yanından geçer (yakınlık ister)",
                      "M1+F3": "aef6aa9: iki araç fırlatma arka arkaya (yasak çift)"}


def _yandan_mode() -> dict:
    import copy
    a = MODES["ates"]
    y = copy.deepcopy({k: v for k, v in a.items() if "_eski" not in k and not k.startswith("replacements_")
                       and k not in ("replacements", "beats", "check", "ilerle_orta_varsayilan")})
    reps = list(a["replacements_eski_22ara2"])   # aef6aa9 şablonu (sha 79faa6b4…)
    old, new, why = reps[0]
    assert old == ATES_ACILIS_ESKI_22ARA and new == ATES_ACILIS_22ARA and new.count(YANDAN_KONUM_ESKI) == 1
    reps[0] = (old, new.replace(YANDAN_KONUM_ESKI, YANDAN_KONUM),
               why + " · 22 Ara (3. tur, Yandan geçiş): huni ilk karede solda, soldan sağa aynı mesafeden geçer")
    reps.append((ATES_STIL_22ARA, f"{ATES_STIL_22ARA} {YANDAN_STIL}",
                 "22 Ara (3. tur, Yandan geçiş 4): huni yana doğru hareket eder, kameraya yaklaşmaz"))
    reps.append((YANDAN_KAMERA_ESKI, YANDAN_KAMERA, "22 Ara (3. tur, Yandan geçiş 5): zoom yok, kadraj sabit"))
    beats = copy.deepcopy(a["beats_eski_22ara2"])
    assert not any(k.startswith("M5") for k in beats)
    for sid, sc in y["scenes"].items():
        sc.pop("ilerle_acilis", None)
        sc.pop("ilerle_orta", None)
        sc["yandan_yer"] = YANDAN_YER[sid]
    y.update({
        "code": "h1x", "button": "🔥 Ateş hortumu · Yandan geçiş", "hat": "HAT 2", "hat2_menu": True,
        "tag": "H1X", "replacements": tuple(reps), "beats": beats,
        "source": ("Ateş hortumu · Yandan geçiş (22 Ara, 3. tur) · temel: aef6aa9 ateş hortumu (22 Ara sabah LA testi), "
                   "huni cümleleri birebir; fdc3149 değişiklikleri yok; huni soldan sağa geçer"),
        "check": ("⚠️ Kontrol: ilk karede dev ateş hortumu zaten caddenin/meydanın/kavşağın SOLUNDA mı, 15 sn boyunca "
                  "soldan sağa hızla geçiyor mu (yerinde durmuyor), kameraya hep aynı mesafede mi (büyüyüp ateş duvarına "
                  "dönmüyor), huni dönen alevden mi, tepesi kesilmiyor mu, sekiz kişi ve arabalar kaçıyor mu, kamera "
                  "yüksek ve sabit mi, zoom yok mu?"),
    })
    return y


MODES[YANDAN_MOD] = _yandan_mode()
CODES["h1x"] = YANDAN_MOD
_MEMORY[YANDAN_MOD] = []


def hat_label(mod: str) -> str:
    """Onay/menü etiketi: varsayılan "HAT 1"; 22 Ara (3. tur) yandan geçiş modu "HAT 2" (motor hat1)."""
    return MODES[mod].get("hat", "HAT 1")


def hat2_menu_modes() -> list[str]:
    """🆕 Hat 2 menüsünde duran hat1 motorlu modlar (kategori menüsünde görünmez)."""
    return [k for k in active_modes() if MODES[k].get("hat2_menu")]


# ── 22 Ara 2026 (4. tur) 🔥 ATEŞ HORTUMU: HIT_ATES BİREBİR GERİ YÜKLEME + SİMGE YAPI KALDIRMA (Bahadır) ──────────────
# Rapor: reports/ates_hit_birebir_2026-12-22.md. Karar: hit videolarında hortum ormandan çıkıp mahalleye dalıyor ve
# kameraya doğru ilerliyordu; 17 Ara'dan beri yapılan değişiklikler (durum açılışı, S1-S3 sahne havuzu, simge yapı,
# kaldırılan olumsuzlar, fdc3149 ilerleme cümleleri, yandan geçiş) bunu bozdu. Artık:
#   1. ⭐ Hit kopyası (ateş hortumu) HAT 1 promptu = HIT_ATES BİREBİR; tek değişiklik "a residential area of Greece"
#      içindeki "Greece" yerine menüden seçilen coğrafyanın şehir adı ("city" alanı). Başka kelime yok.
#   2. Bu modda prompta girmez: S1-S3 sahne havuzu, M/F beat havuzu ve rotasyonu, K2/K4/K5 kamera cümleleri ve kamera
#      menüsünün eklediği metin, stil eki eklemeleri, 13.4 "Nonstop action…", fdc3149 cümleleri, M5, simge cümleleri.
#      Eski hâller "*_eski_22ara3" anahtarlarında kayıtlı (silinmedi).
#   3. Simge yapı kuralı (10 Ara) ateş hortumunun TÜM modlarında kapalı ("simge_kapali"); coğrafya menüsü aynen.
#   4. 🔥 Ateş hortumu · Yandan geçiş · HAT 2 pasif (MODES_PASIF): menüde yok, h1x kodu geçersiz, kod duruyor.
#   5. Kamera menüsü tek seçenek "📍 Hit kamerası (HIT_ATES metnindeki)"; 🎲 yok. Re-roll aynı metni üretir.
#   6. Onay "⚠️ Kontrol" satırı hit metnine göre.
#   7. Kapılar: hit metninin kendisi (rakamsız "Neighbors", yasak fiil "shoved", en az 6 kişi şartı) kapıya takılır;
#      talimat birebir istediği için bu modda içerik kapılarının yerine BAYT kontrolü var (issues(): gönderilecek metin
#      = HIT_ATES, "Greece" → şehir adı). "shoved" cümlesi yalnız birebir hâliyle KAPI_ISTISNALARI'nda.
ATES_BIREBIR = "ates"
ATES_BIREBIR_GEO_ESKI = "a residential area of Greece,"
ATES_BIREBIR_GEO = "a residential area of {city},"
ATES_BIREBIR_KAMERA = "on a rooftop terrace above a wooded residential area"   # HIT_ATES'teki (yuva değil, metinde aynen)
ATES_BIREBIR_KAMERA_DUGME = "📍 Hit kamerası (HIT_ATES metnindeki)"
ATES_BIREBIR_REROLL = "Hit birebir: re-roll metni değiştirmez"
ATES_BIREBIR_ORTA = ("The pickup truck is shoved sideways as the huge base of the fire tornado sweeps past right behind "
                     "it.")
ATES_SIMGE_KAPALI = "22 Ara (4. tur): simge yapı kuralı ateş hortumunun bütün modlarında kapalı"
YANDAN_PASIF = "22 Ara (4. tur): HIT_ATES birebir kararı, yandan geçiş menüden kalktı (kod duruyor)"
ATES_BIREBIR_CHECK = ("⚠️ Kontrol (hit metnine göre): huni ilk saniyeden ormandan mahalleye dalıyor mu, 15 sn boyunca "
                      "evlerin arasından kameraya doğru ilerliyor mu, huni dönen alev mi (düz sütun veya patlama değil), "
                      "ateş duvarına dönmüyor mu, insanlar aşağıdaki sokakta tam hızda kaçıyor mu, kameranın yakınında "
                      "kimse yok mu, kamera yüksek ve sabit mi, zoom yok mu?")
# Bu modda prompta girmemesi gereken parçalar (test)
ATES_BIREBIR_YASAK = (
    "advancing steadily", "keeps advancing", "ends much closer than it started", "the camera never moves closer",
    "close and large right behind", "stays clearly recognizable and untouched", "Nonstop action",
    "In the very first frame", "is already one block from the camera", "Eight people and several cars",
    "The funnel advances", "The funnel crosses", "never comes closer", "the framing stays the same",
    "Real time, never slow motion",
)


# 1 Oca 2027 (10) (Bahadır onayı, 31 Ara kilit izni dahil): ilk saniye. Açılışta hortum cümlesine yalnız "already" girer,
# insan cümlesi "zaten koşuyor" olur; hortumun şekli, ormandan çıkışı, orta, final, kamera ve stil eki hit ile aynı.
# Mesafe ya da kameraya ilerleme ("one block", "toward the camera", "advancing") bilerek YOK: fdc3149'da ateş duvarı yaptı.
ATES_ACILIS_1OCA = (
    ("taller than the houses and trees, tears out of a burning forest",
     "taller than the houses and trees, already tears out of a burning forest",
     "1 Oca 2027 (10): hortum ilk karede zaten ormandan çıkıyor"),
    ("Neighbors flee down the street below as cars speed away past them.",
     "Neighbors already sprint down the street below as cars speed past.",
     "1 Oca 2027 (10): insanlar ilk karede zaten koşuyor"),
)
ATES_ACILIS_NOT = "yalnız açılış güncellendi (1 Oca ilk saniye)"


def ates_birebir_prompt(city: str) -> str:
    """Beklenen metin: HIT_ATES, yalnız "Greece" yerine şehir adı + 1 Oca 2027 açılışı."""
    assert HIT_ATES.count(ATES_BIREBIR_GEO_ESKI) == 1
    text = HIT_ATES.replace(ATES_BIREBIR_GEO_ESKI, ATES_BIREBIR_GEO.format(city=city))
    for old, new, _ in ATES_ACILIS_1OCA:
        assert text.count(old) == 1
        text = text.replace(old, new)
    return text


def _apply_22ara_birebir() -> None:
    import copy
    a = MODES[ATES_BIREBIR]
    for key in ("replacements", "beats", "check", "cameras", "cameras_pasif", "mod_ek", "slot", "scenes", "vehicles",
                "vehicle_block", "source", "no_close_line", "ilerle_orta_varsayilan"):
        if key in a:
            a[f"{key}_eski_22ara3"] = copy.deepcopy(a[key])
    for key in ("scenes", "vehicle_block", "ilerle_orta_varsayilan"):
        a.pop(key, None)
    a.update({
        "replacements": ((ATES_BIREBIR_GEO_ESKI, ATES_BIREBIR_GEO,
                          "22 Ara (4. tur): tek değişiklik, 'Greece' yerine menüden seçilen coğrafyanın şehir adı"),),
        "beats": {"HIT": {"text": "", "active": True,
                          "kanit": "HIT_ATES birebir (26 Kas 10:15 UTC, 28 Kas paylaşımı, Yunanistan, 508.005)"}},
        "cameras": {"K1": ATES_BIREBIR_KAMERA}, "cameras_pasif": {}, "vehicles": (),
        "camera_hit_istisna": "22 Ara (4. tur): kamera HIT_ATES metnindeki (yüksek çatı terası), tek seçenek",
        "camera_buttons": {"K1": ATES_BIREBIR_KAMERA_DUGME},
        "mod_ek": "", "no_close_line": True, "slot": "yok", "labels": True,
        "hit_birebir": ATES_BIREBIR_REROLL, "simge_kapali": ATES_SIMGE_KAPALI,
        "source": ("Kaynak: HIT_ATES birebir (26 Kas 10:15 UTC üretimi, Notion 424d048d-625e-8148-9f2a-ff2c5846e29c, "
                   "28 Kas paylaşımı, Yunanistan, 508.005); tek değişiklik 'Greece' → şehir adı"),
        "check": ATES_BIREBIR_CHECK,
    })
    for g in a["geos"].values():
        assert g.get("pasif") or g.get("city"), "aktif ateş hortumu coğrafyasında şehir adı (city) olmalı"
    MODES[YANDAN_MOD]["simge_kapali"] = ATES_SIMGE_KAPALI
    MODES_PASIF[YANDAN_MOD] = YANDAN_PASIF
    KAPI_ISTISNALARI[ATES_BIREBIR] = (ATES_BIREBIR_ORTA,)
    assert template(ATES_BIREBIR) == HIT_ATES.replace(ATES_BIREBIR_GEO_ESKI, ATES_BIREBIR_GEO)


_apply_22ara_birebir()


def _apply_1oca_ates() -> None:
    a = MODES[ATES_BIREBIR]
    a["replacements"] = (*a["replacements"], *ATES_ACILIS_1OCA)
    a["source"] = ("Kaynak: HIT_ATES (26 Kas 10:15 UTC üretimi, Notion 424d048d-625e-8148-9f2a-ff2c5846e29c, 28 Kas "
                   f"paylaşımı, Yunanistan, 508.005); 'Greece' → şehir adı, {ATES_ACILIS_NOT}")
    assert template(ATES_BIREBIR) == ates_birebir_prompt("{city}")


_apply_1oca_ates()
_landmark_line_22ara3 = landmark_line


def landmark_line(mod: str, geo: str) -> str:
    """22 Ara (4. tur): ateş hortumu modlarında simge cümlesi yok."""
    if MODES[mod].get("simge_kapali"):
        return ""
    return _landmark_line_22ara3(mod, geo)


_landmark_note_22ara3 = landmark_note


def landmark_note(g: dict, mod: str | None = None) -> str:
    if mod and MODES[mod].get("simge_kapali"):
        return " · simge yapı: kapalı (22 Ara, ateş hortumu)"
    return _landmark_note_22ara3(g)


def camera_button(mod: str, camera: str) -> str:
    """Kamera menüsü düğmesi (22 Ara 4. tur: hit birebir modunda modun kendi etiketi)."""
    return (MODES[mod].get("camera_buttons") or {}).get(camera) or CAMERA_BUTTONS.get(camera, camera)


def birebir_issues(mod: str, geo: str, text: str) -> list[str]:
    """Hit birebir modunda bayt kontrolü: metin = hit, yalnız 'Greece' → şehir adı + 1 Oca 2027 açılışı."""
    if not MODES[mod].get("hit_birebir"):
        return []
    want = ates_birebir_prompt(MODES[mod]["geos"][geo]["city"])
    return [] if text == want else ["hit birebir değil: metin HIT_ATES ('Greece' → şehir adı, 1 Oca açılışı) ile bayt bayt aynı değil"]


# ── 23 Ara 2026 🌊 ANİ SEL: 0-15 sn HİT METNİNE BİREBİR GERİ DÖNÜŞ (Bahadır) ─────────────────────────────────────────
# Rapor: reports/ani_sel_acilis_2026-12-23.md. Karar: hit'te su bel hizasında duvar gibi caddeye GİRİYOR, sonra camları
# aşıyor, sonra kat hizasında ikinci dalga geliyor; 22 Ara (4a) "already flooded waist-high" açılışı bu kademeyi bozdu.
#   1. Açılış + orta + final = HIT_SEL'in 0-15 sn'si birebir ("Five people" dahil). Tek fark "The green delivery van"
#      yerine araç ekseni (22 Ara madde 5, mekanizma aynen).
#   2. F2/F3 finalleri pasif (hit finali değil); metinleri kayıtta durur.
#   3. En az 6 kişi kapısı bu modda muaf (dolu_sahne.PEOPLE_EXEMPT); yerine BAYT kontrolü (sel_birebir_issues, issues()).
#   Coğrafya, simge, kamera ve stil eki aynen.
SEL_BIREBIR = "sel"
SEL_HIT_ARAC = "The green delivery van"
SEL_HIT_HIKAYE = HIT_SEL[:HIT_SEL.index(" Handheld footage filmed")]
SEL_FINAL_PASIF = "23 Ara: 0-15 sn hit metni birebir, hit finali değil"


def _apply_23ara_sel() -> None:
    import copy
    s = MODES[SEL_BIREBIR]
    for key in ("replacements", "beats", "check"):
        s[f"{key}_eski_23ara"] = copy.deepcopy(s[key])
    acilis = [r for r in s["replacements"] if r[1] == SEL_ACILIS_22ARA]
    assert len(acilis) == 1, "22 Ara açılış değişimi bir kez olmalı"
    s["replacements"] = tuple(r for r in s["replacements"] if r is not acilis[0])
    for b in ("F2", "F3"):
        v = s["beats"][b]
        v.update(active=False, pasif=SEL_FINAL_PASIF, kanit=f"PASİF ({SEL_FINAL_PASIF}); eski kanıt: {v['kanit']}")
    assert s["check"].count("yeşil van") == 1 and "beş kişi" in s["check"]   # hit metni: "Five people"
    s["check"] = s["check"].replace("yeşil van", "seçilen araç")
    s["hikaye_birebir"] = "0-15 sn hit metni birebir, değişen yalnız araç"


_apply_23ara_sel()


# 23 Ara (2. tur, Bahadır): açılışın YALNIZ ilk cümlesi değişti. Chicago testinde su yalnız caddenin uzak ucundan ve 4.
# saniyede geldi; hit videosunda (kare kare) su 0. saniyede kameranın yanında, aynı anda uzak uçtan ikinci duvar geliyor.
# Referans metin = hit metni + yalnız bu ilk cümle. Rapor: reports/ani_sel_iki_kaynak_2026-12-23.md. Sınıra sığmayan
# coğrafya + araç + kamera birleşimi kısaltılmaz, mevcut sığma kuralı (fits) onu seçmez.
# 31 Ara (Bahadır): açılışın iki cümlesi değişti; ilk karede su kameranın altında ve beş kişi zaten koşuyor.
SEL_ILK_CUMLE_HIT = ("A waist-high wall of brown muddy floodwater surges into the street. Five people immediately flee from "
                     "the overpowering surge.")
SEL_ILK_CUMLE = ("In the very first frame waist-high brown floodwater is already pouring between parked cars right below "
                 "the camera, while a second wall of water surges in from the far end of the street. Five people are "
                 "already sprinting for doorways.")
SEL_REFERANS_HIKAYE = SEL_HIT_HIKAYE.replace(SEL_ILK_CUMLE_HIT, SEL_ILK_CUMLE)
SEL_CHECK_EK = ("su 0. saniyede kameranın hemen altından giriyor mu, aynı anda caddenin ucundan ikinci su duvarı "
                "geliyor mu")


def _apply_23ara_sel_iki_kaynak() -> None:
    s = MODES[SEL_BIREBIR]
    assert HIT_SEL.count(SEL_ILK_CUMLE_HIT) == 1
    s["replacements"] = ((SEL_ILK_CUMLE_HIT, SEL_ILK_CUMLE,
                          "23 Ara (2. tur): su 0. saniyede kameranın altından ve aynı anda caddenin ucundan gelir"),
                         *s["replacements"])
    assert s["check"].endswith(" sabit mi?")
    s["check"] = f"{s['check'][:-1]}, {SEL_CHECK_EK}?"
    s["hikaye_birebir"] = "0-15 sn hit metni birebir, değişen yalnız ilk cümle (su iki yerden) ve araç"
    s["acilis_uyarisi_kapali"] = "23 Ara (2. tur): madde 4.2 uyarısı bu modda yanlış alarm (hit metninin kendi fiili)"


_apply_23ara_sel_iki_kaynak()


def sel_birebir_issues(mod: str, vehicle: str | None, story_text: str) -> list[str]:
    """Ani sel bayt kontrolü: 0-15 sn metni = hit + yeni ilk cümle, yalnız "The green delivery van" → seçilen araç."""
    if not MODES[mod].get("hikaye_birebir"):
        return []
    want = SEL_REFERANS_HIKAYE.replace(SEL_HIT_ARAC, f"The {vehicle}")
    return [] if story_text == want else ["hit birebir değil: 0-15 sn metni referans metinle (HIT_SEL + yeni ilk cümle, "
                                          "yeşil van → seçilen araç) bayt bayt aynı değil"]


# 23 Ara (3. tur, Bahadır): yalnız KAMERA MENÜSÜ. Göz hizası kamera (G2) açılıştaki "right below the camera" ile çelişiyor;
# sınıra sığmayan coğrafya + kamera çifti menüde görünmez, 🎲 de seçmez (camera_menu_ok). Kamera metinleri kayıtta durur,
# prompt metinleri değişmez. Rapor: reports/ani_sel_menu_2026-12-23.md
MODES[SEL_BIREBIR]["menu_kamera_suzgeci"] = "23 Ara (3. tur): yalnız yüksek ve bütün araçlarla sınıra sığan kameralar"
# 31 Ara (Bahadır): açılış kısalınca sığan yeni kameralar menüye girmez, 23 Ara menüsü aynen kalır.
MODES[SEL_BIREBIR]["kamera_menu_sabit"] = {
    "S3": ("K1", "K4"), "S4": ("K1",), "S9": ("K1", "K4", "K5"), "S11": ("K1", "K4", "K5"), "S12": ("K1", "K4", "K5"),
    "S13": ("K1", "K4"), "S14": ("K1", "K4"), "S15": ("K1", "K2", "K4", "K5"), "S16": ("K1", "K4", "K5")}


# ── 24 Ara 2026 ☄️ METEOR · yalnız SYDNEY (M2) (Bahadır) ────────────────────────────────────────────────────────────
# Rapor: reports/meteor_sydney_2026-12-24.md. Taban: 17 Ara 01:15 UTC ilk Sydney üretimi (Notion 439d048d-625e-81e8-
# 99e6-fb804c6c48c5, 90353ff). Diğer meteor coğrafyaları bayt bayt aynı kalır, bu yüzden değişiklikler coğrafya kaydında:
#   1. İlk karede meteor ZATEN gökte ve insanlar koşuyor (17 Ara "gökte iz bırakarak gelme yok" kuralı Sydney'de
#      Bahadır'ın talimatıyla kalktı); çarpma ve su sütunu hemen ardından, 0-4 sn içinde.
#   2. Trafik yalnız yolda (ortada), insanlar ve araçlar finalde de kadrajda, sudan uzağa kameraya doğru.
#   3. Deniz: METEOR_DENIZ_BOS (nesne adı sayan olumsuz cümle) yerine olumlu "stays open and empty".
#   Sığma: hit cümlesi silinmedi. K4 (231) ve G6 (232) sınırı aşar: menüde yok, 🎲 seçmez.
SYDNEY_ILK_CUMLE = ("In the very first frame a huge blazing meteor is already streaking low over the harbour, trailing "
                    "fire and smoke; twelve people on the promenade already run.")
SYDNEY_CARPMA = "It strikes the sea; a towering water column erupts."
# 24 Ara (2): ilk karede olmayan otobüs ortada istenince Seedance bir arabayı otobüse çevirdi; orta ve final bölümü
# yeni araç türü ya da kişi istemez.
SYDNEY_TRAFIK = "A giant wave slams ashore onto the coastal road packed with cars and taxis."
SYDNEY_FINAL_ESKI = "smashing the beach kiosks."
SYDNEY_FINAL = ("smashing the beach kiosks; the people and traffic flee away from the water, toward the camera.")
SYDNEY_BOS_SU = "The harbour water stays open and empty."


def _apply_24ara_sydney() -> None:
    m = MODES["meteor"]
    m["geos"]["M2"].update({
        "sablon_ozel": (
            (f"{METEOR_ACILIS_17ARA} {_RAKAM_17ARA['meteor'][1]}", f"{SYDNEY_ILK_CUMLE} {SYDNEY_CARPMA}",
             "24 Ara (3): ilk karede zaten süren durum (meteor gökte, on iki kişi koşuyor), ardından çarpma"),
            (SYDNEY_FINAL_ESKI, SYDNEY_FINAL, "24 Ara (4): insanlar ve trafik sona kadar kadrajda, kameraya doğru"),
        ),
        "beat_ozel": {"M_DALGA": SYDNEY_TRAFIK},
        "kanit_ozel": {"M_DALGA": "24 Ara Bahadır talimatı: sahil yolunda yoğun trafik (yalnız Sydney)"},
        "mod_ek_ozel": SYDNEY_BOS_SU,
        "kamera_sigma": True,
        "check_ozel": ("⚠️ Sydney karşılaştırması: ilk karede meteor zaten limanın üstünde ve insanlar koşuyor mu, hemen "
                       "ardından denize çarpıp dev su sütunu yükseliyor mu, liman suyu boş mu (araba, tekne yok), "
                       "arabalar ve taksiler yalnız sahil yolunda mı, finalde insanlar ve trafik hâlâ kadrajda "
                       "ve kameraya doğru mu kaçıyor, Opera Binası büyük ve sağlam mı, kamera sabit mi?"),
    })


_apply_24ara_sydney()


# ── 26 Ara 2026 ⛰️ HEYELAN · AMALFİ / POSITANO (L10) = 11 ARA RİO PROMPTU BİREBİR (Bahadır) ────────────────────────
# Rapor: reports/heyelan_amalfi_birebir_2026-12-26.md (25 Ara ilk hâli: reports/heyelan_amalfi_2026-12-25.md, e21d4b3).
# Referans: Notion 433d048d-625e-8139-9d05-e8d0a32a153a (5ccff3b, 11 Ara 18:48 UTC, 15 Ara paylaşımı), 182 kelime /
# 1125 karakter. Değişen yalnız üç parça: coğrafya, araç (school bus -> city bus), simge cümlesi. K2'de ayrıca yalnız
# kamera konumu. 16-22 Ara şablon ekleri ("Real time...", kısa yakın insan satırı, "Nonstop action...") L10'da yok.
# Rio (L9) ve Los Angeles (L8) bugünkü metinleriyle kalır; bu yüzden bütün farklar coğrafya kaydında.
# Dolu sahne kapısı: hit'te "at full speed" yok ve "middle or far distance" var; core/dolu_sahne.py bu iki şartı yalnız
# amalfi_birebir() olan metinde aramaz.
HIT_RIO_11ARA = (
    "A massive brown torrent bursts through a drenched Rio de Janeiro hillside neighborhood of brick houses below the "
    "Christ the Redeemer statue, instantly transforming the main street into a churning river. Seven villagers, caught "
    "unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams into houses, ripping "
    "through fences and sweeping away a parked school bus, chaos still unfolding. Handheld footage shot by a person "
    "standing on the high steps at the edge of the village square, high vantage, normal lens; slight hand shake, the "
    "camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on "
    "civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; "
    "no white hazmat suits. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, "
    "heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera; all people stay "
    "at middle or far distance. The Christ the Redeemer statue stays standing and untouched in the background.")
AMALFI_COGRAFYA = ("a drenched hillside neighborhood of Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked "
                   "up the steep cliffside above the sea, below a church with a majolica-tiled dome")
AMALFI_SIMGE_SATIRI = "Positano's majolica-tiled church dome stays standing and untouched in the background."
# 1 Oca 2027 (9) (Bahadır, kilit onayıyla): üç aktif coğrafyanın (L8, L9, L10) ilk cümlesi ve ikinci cümlenin başı.
# Rapor: reports/heyelan_ilk_saniye_2027-01-01.md. Çamur ilk karede zaten akıyor, yedi kişi kameraya koşuyor. Göz hizası
# kamerada (G2) "right below the camera" → "right in front of the camera" (core/kamera_simge.py fixes). Değişiklik
# coğrafya kaydında durur: pasif L1-L7 ve mod şablonu aynen.
HEYELAN_ACILIS_HIT = "A massive brown torrent bursts through {geo}, instantly transforming the main street into a churning river."
HEYELAN_ACILIS = ("A massive brown torrent already churns down the main street right below the camera in {geo}.")
HEYELAN_KACIS_HIT = "Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud"
HEYELAN_KACIS = "Seven villagers already sprint toward the camera as the wall of mud"
HEYELAN_ACILIS_TR = "çamur ilk karede kameranın altından akıyor, yedi kişi kameraya koşuyor"
HEYELAN_LA = "the drenched Los Angeles hills of stucco houses with red tile roofs"   # gözlemevi yalnız stil ekinde
AMALFI_DEGISIKLIK = (
    (HEYELAN_ACILIS_HIT.format(geo="a drenched Rio de Janeiro hillside neighborhood of brick houses below the Christ the "
                                   "Redeemer statue"), HEYELAN_ACILIS.format(geo=AMALFI_COGRAFYA)),
    (HEYELAN_KACIS_HIT, HEYELAN_KACIS),
    ("a parked school bus", "a parked city bus"),
    ("The Christ the Redeemer statue stays standing and untouched in the background.", AMALFI_SIMGE_SATIRI),
)
AMALFI_KAMERALAR = ("K1", "K2")
MODES["heyelan"]["geos"]["L10"] = _geo(
    "Amalfi Kıyısı · Positano", "Avrupa", "🇮🇹 Amalfi (Positano)", AMALFI_COGRAFYA,
    landmark="majolica-tiled church dome", landmark_line=AMALFI_SIMGE_SATIRI,
    sablon_ozel=((f"{STYLE_LINE} ", "", "26 Ara: 11 Ara Rio promptunda gerçek zaman satırı yok"),),
    close_ozel="No person or face close to the camera; all people stay at middle or far distance.",
    aksiyon_yok=True, vehicles_pool=("city bus",), kamera_sigma=True, kamera_menu=AMALFI_KAMERALAR, birebir_ozel=True,
    kaynak_ozel=("Kaynak: 11 Ara 18:48 UTC Rio üretimi (15 Ara paylaşımı, Notion 433d048d-625e-8139-9d05-e8d0a32a153a) "
                 "birebir; değişen yalnız coğrafya, araç (city bus), simge cümlesi ve 1 Oca 2027 açılışı"))


def _apply_1oca_heyelan() -> None:
    m = MODES["heyelan"]
    beat = m["beats"]["F_HIT"]["text"]
    assert beat.count(HEYELAN_KACIS_HIT) == 1
    m["geos"]["L8"]["text"] = HEYELAN_LA
    for g in ("L8", "L9", "L10"):
        geo = m["geos"][g]
        geo["sablon_ozel"] = (*geo.get("sablon_ozel", ()), (HEYELAN_ACILIS_HIT, HEYELAN_ACILIS,
                                                          "1 Oca 2027 (9): çamur ilk karede zaten akıyor"))
        geo["beat_ozel"] = {"F_HIT": beat.replace(HEYELAN_KACIS_HIT, HEYELAN_KACIS)}
        geo["kanit_ozel"] = {"F_HIT": "hit finali; cümlenin başı 1 Oca 2027 Bahadır metni (kameraya koşu)"}
    m["acilis_tr"] = HEYELAN_ACILIS_TR
    m["kamera_koru"] = True   # bkz. pick()
    assert m["source"].endswith(", birebir")
    m["source"] = m["source"].replace(", birebir", "; açılış 1 Oca 2027'de değişti")
    m["check"] = ("⚠️ Hit karşılaştırması: çamur ilk karede kameranın hemen altından (göz hizasında önünden) akıyor mu, "
                  "yedi kişi kameraya koşuyor mu, araç sürükleniyor mu, kamera sabit mi?")


_apply_1oca_heyelan()


def amalfi_birebir_prompt(camera: str = "K1") -> str:
    """Beklenen Amalfi metni: 11 Ara Rio promptu + 3 değişiklik + 1 Oca 2027 açılışı; K2'de yalnız kamera konumu farklı."""
    cams = MODES["heyelan"]["cameras"]
    out = HIT_RIO_11ARA
    for old, new in (*AMALFI_DEGISIKLIK, (cams["K1"], cams[camera])):
        assert out.count(old) == 1, old
        out = out.replace(old, new)
    return out


def amalfi_birebir(text: str) -> bool:
    return any(text == amalfi_birebir_prompt(k) for k in AMALFI_KAMERALAR)


# ── 27 Ara 2026 🌪️ HORTUM KARAYA VURUR · ⭐ Hit kopyası (hortum) h2 (Bahadır) ────────────────────────────────────────
# Rapor: reports/hortum_kosu_yonu_2026-12-27.md. Seattle testinde (K2, C2) insanlar hortuma doğru koştu, biri 15 sn hiç
# kıpırdamadı; koşu yönü yazmıyordu.
#   1. Açılışın yalnız ikinci cümlesi: kameraya doğru koşu, duran yok.
#   2. İkinci final F_KILPAYI. Orta havuzu aynen; yuva artık orta+final. Hit finalli çiftin kodu ortanın kendi kodu
#      ("C2") kalır: 27 Ara öncesi Notion kayıtları ve paylaşılan birleşim elemesi kesintisiz sayılır.
#   3. Aynı final üst üste gelmez (iptal edilen Onay dahil); kayıt yoksa ilk Onay F_KILPAYI. İki eksen de son 1 olsaydı
#      dört çiftin yalnız ikisi gelirdi, bu yüzden tekrar önleme çiftte ve son 3.
HORTUM_KACIS_H2 = "Six people already sprint toward the camera, nobody standing still."
HORTUM_FINAL_HIT = "It tears the roof from a nearby waterfront building, scattering debris across the quay."
HORTUM_FINAL_KILPAYI = ("It tears the roof from a nearby waterfront building; a running man falls, the roof crashes "
                        "down right beside him, and he scrambles up and runs.")


def _apply_27ara_hortum() -> None:
    m = MODES["hortum"]
    kacis_h1 = _RAKAM_17ARA["hortum"][1]
    yeni = []
    for old, new, why in m["replacements"]:
        if new == kacis_h1:
            new, why = HORTUM_KACIS_H2, f"{why} · 27 Ara: koşu yönü (kameraya doğru, duran yok)"
        elif new == "{beat}":
            old, why = f"{old} 9-15s: {HORTUM_FINAL_HIT}", f"{why} · 27 Ara: orta + final yuvası"
        yeni.append((old, new, why))
    assert sum(r[1] == HORTUM_KACIS_H2 for r in yeni) == 1
    m["replacements"] = tuple(yeni)
    beats = {}
    for b, v in m["beats"].items():
        beats[b] = {**v, "text": f"{v['text']} 9-15s: {HORTUM_FINAL_HIT}", "orta": b, "final": "HIT"}
    for b, v in m["beats"].items():
        if v["active"]:
            beats[f"{b}+F_KILPAYI"] = {**v, "text": f"{v['text']} 9-15s: {HORTUM_FINAL_KILPAYI}", "orta": b,
                                       "final": "F_KILPAYI",
                                       "kanit": f"{v['kanit']} · final: 27 Ara Bahadır talimatı"}
    m["beats"] = beats
    m["slot"] = "orta+final"
    m["surum"] = "h2"
    m["final_donusum"] = "F_KILPAYI"   # geçmiş yoksa gelecek final
    m["beat_block"] = 3
    m["source"] += "; 27 Ara (h2): kaçış cümlesine koşu yönü, ikinci final F_KILPAYI"
    assert m["check"].endswith("?")
    m["check"] = (m["check"][:-1] + ", altı kişi hortumdan uzağa, kameraya doğru koşuyor mu, yerinde duran var mı?")


_apply_27ara_hortum()


# ── 27 Ara 2026 (2) 🌪️ hortum h3: C_TEKNE -> nesne havuzu C_NESNE (Bahadır) ────────────────────────────────────────
# Rapor: reports/hortum_nesne_havuzu_2026-12-27.md. Tekne her hortum videosunda havaya kalkıyordu, üç yeniden üretimin
# üçünde de C_TEKNE geldi.
#   1. C_TEKNE pasif; yerine dört nesne (aynı cümle yapısı). Beat kodu nesnenin kodu ("N_ARABA", "N_ARABA+F_KILPAYI").
#   2. Nesne Setting satırında da geçer (ilk karede görünür); N_ARABA'da ek yok, "cars parked along the quay" var.
#   3. Seçim: pick_beat / nesne_yasak. Havuz tek orta sayılır, C2 ile eşit sırada. Eski C_TEKNE kaydı N_YELKEN sayılır.
#      "koruma" kodda yalnız Onay'daki kanıt etiketiydi; zorlayan, iptalleri görmeyen "çift son 3" kuralıydı.
#   4. Sınıra (230 kelime / 1400 karakter) sığmayan birleşim seçilmez, metin kısaltılmaz (raporda liste).
HORTUM_NESNELER = {   # kod: (orta cümlesi, Setting eki)
    "N_YELKEN": ("The tornado tears a moored sailboat off the quay and lifts it into the air.",
                 ", and a sailboat moored at the pier"),
    "N_BALIKCI": ("The tornado tears a moored fishing boat off the quay and lifts it into the air.",
                  ", and a fishing boat moored at the pier"),
    "N_ARABA": ("The tornado tears a parked car off the quay road and lifts it into the air.", ""),
    "N_KAMYONET": ("The tornado tears a parked delivery van off the quay road and lifts it into the air.",
                   ", and a delivery van parked on the quay road"),
}
HORTUM_NESNE_SEYREK = {"N_YELKEN": 3}   # en fazla 3 üretimde bir
HORTUM_YASAK_KELIME_RX = re.compile(r"\b(?:bus|buses|taxis?)\b", re.IGNORECASE)


def _apply_27ara_nesne() -> None:
    m = MODES["hortum"]
    ek = "with cars parked along the quay"
    assert sum(r[1].count(ek + ".") for r in m["replacements"]) == 1
    m["replacements"] = tuple((old, new.replace(ek + ".", ek + "{nesne_ek}."), why + (
        " · 27 Ara (2): kaldırılan nesne Setting'de" if ek in new else "")) for old, new, why in m["replacements"])
    for b, v in m["beats"].items():
        if v["orta"] == "C_TEKNE":
            v.update(active=False, nesne="N_YELKEN", setting_ek="",
                     kanit="PASİF 27 Ara (2): yerine nesne havuzu C_NESNE")
        elif v["active"]:
            v["kanit"] = v["kanit"].replace("koruma (2 Ara araçsız orta, liman evinin cephesi)",
                                            "2 Ara araçsız orta, liman evinin cephesi")
    for kod, (cumle, setting) in HORTUM_NESNELER.items():
        for son, final, metin in (("", "HIT", HORTUM_FINAL_HIT), ("+F_KILPAYI", "F_KILPAYI", HORTUM_FINAL_KILPAYI)):
            m["beats"][kod + son] = {"text": f"{cumle} 9-15s: {metin}", "active": True, "orta": kod, "final": final,
                                     "nesne": kod, "setting_ek": setting,
                                     "kanit": "27 Ara (2) Bahadır talimatı, C_TEKNE cümle yapısı"}
    m["nesne_seyrek"] = HORTUM_NESNE_SEYREK
    m["yasak_kelime_rx"] = HORTUM_YASAK_KELIME_RX
    m["surum_onceki"] = ("h2",)
    m["surum"] = "h3"
    m["source"] += "; 27 Ara (h3): C_TEKNE yerine nesne havuzu"
    m["check"] = m["check"][:-1] + ", hortumun kaldırdığı nesne ilk karede görünüyor mu?"


_apply_27ara_nesne()


# ── 1 Oca 2027 🌋 KÜL BULUTU · SEATTLE / SPACE NEEDLE (V9) (Bahadır) ────────────────────────────────────────────────
# Rapor: reports/kul_seattle_2027-01-01.md. Washington (V8) pasif, yerine Seattle. v11 iskeleti (zaman etiketleri, bulut
# yutma finali, sabit kamera + stil eki) aynen; sahne/kamera ve açılış Bahadır'ın metni birebir. Kilise/meydan/kasaba
# yok. Yeni anahtar: V8'in Notion geçmişi ve paylaşılmış birleşimleri Seattle'a sayılmasın. Diğer kül coğrafyaları
# bayt bayt aynı, bu yüzden bütün farklar coğrafya kaydında.
SEATTLE = "V9"
SEATTLE_SAHNE = (
    "Filmed on a phone from a third-floor balcony directly across the street from Seattle Center. A single Space Needle "
    "stands one block away, huge in frame; the Seattle Monorail runs on its elevated track across the left side with a train "
    "on it; downtown skyscrapers behind, snow-capped Mount Rainier on the right horizon.")
# 1 Oca (8) Bahadır: kül sütunu Rainier'in zirvesinden çıkar (20:17 üretiminde bulut gökdelenlerin arkasından, dağdan
# bağımsız çıktı) + tek Space Needle
SEATTLE_BULUT = ("In the very first frame a towering ash column is already blasting from Mount Rainier's summit and its "
                 "colossal grey cloud is already rolling over the downtown towers toward the camera.")
SEATTLE_INSAN = ("On the street right below the camera a dozen people already sprint toward the camera, cars already "
                 "speeding away.")
SEATTLE_ACILIS = f"{SEATTLE_BULUT} {SEATTLE_INSAN}"
SEATTLE_ORTA = KUL_V8_ORTA   # 1 Oca (7) Bahadır: v11 hit ortası birebir (gökdelen + monoray cümlesi çıktı)
SEATTLE_FINAL = ("The cloud swallows the Space Needle and slams into the buildings around it, the disc at its top vanishing "
                 "last.")
SEATTLE_ONAY = ("Seattle — Space Needle, monoray, Rainier patlıyor; ortada biri düşer, önüne elektrik direği devrilir, "
                "kalkıp koşar; final bulut Space Needle'ı yutar")
SEATTLE_YER = "third-floor balcony across the street from Seattle Center"   # yalnız Onay'daki "Yer:" satırı
# "rolling over" bulutun hareketi (yuvarlanan araç değil); istisna yalnız bu birebir cümle
KAPI_ISTISNALARI["kul"] = (SEATTLE_BULUT,)


def _apply_1oca_seattle() -> None:
    k = MODES["kul"]
    k["geos"]["V8"]["pasif"] = "1 Oca 2027 (Bahadır): yerine V9 Seattle · Space Needle"
    t = template("kul")
    a, b = t.index("A pyroclastic cloud"), t.index(" 4-9s: ")
    k["tail_start_ek"] = ("Filmed on a phone",)
    k["geos"][SEATTLE] = _geo(
        "Seattle", "ABD", "🇺🇸 Seattle", "A single Space Needle stands one block away, huge in frame",
        landmark="Space Needle", landmark_in_setting=True,
        landmark_note=" · simge yapı: Space Needle (finalde bulut yutar) · patlayan volkan: Mount Rainier",
        sablon_ozel=(
            (t[a:b], SEATTLE_ACILIS, "açılış birebir (Bahadır)"),
            ("The cloud swallows {focus_final} and slams into the houses around the square.", SEATTLE_FINAL,
             "v11 finalinin yapısı, odak Space Needle"),
            ("Handheld footage shot by a person standing {camera}; slight hand shake,", "{camera} Slight hand shake,",
             "sahne/kamera birebir (Bahadır), sabit kamera kısıtları aynen"),
            ("a corner of the {railing} railing", "a corner of the balcony railing", "korkuluk kameraya uyar"),
        ),
        beat_ozel={"M_DIREK": SEATTLE_ORTA},
        kanit_ozel={"M_DIREK": "4 Ara v11 Ekvador (168.513): hit ortası birebir"},
        kamera_sigma=True, kamera_menu=("K4",), kamera_metni=SEATTLE_SAHNE, kalabalik_istisna=SEATTLE_INSAN,
        onay_ozel=SEATTLE_ONAY, yer_ozel=SEATTLE_YER,
        kaynak_ozel=("Kaynak: v11 Ekvador iskeleti (4 Ara paylaşımı, 168.513); orta cümle v11'den birebir; Seattle sahnesi, "
                     "açılışı ve finali 1 Oca 2027 talimatı"),
        check_ozel=("⚠️ Seattle karşılaştırması: ilk karede Rainier patlıyor ve kül bulutu gökdelenlerin üstünden geliyor mu, "
                    "insanlar kameraya doğru koşuyor mu, Space Needle bir sokak ötede ve büyük mü, kül sütunu "
                    "Rainier'in zirvesinden mi çıkıyor, kadrajda tek Space Needle mı var, finalde tepedeki disk en son mu "
                    "kayboluyor, kamera üçüncü kat balkonunda sabit mi?"))


_apply_1oca_seattle()


# ── 1 Oca 2027 (11) 🔥 ORMAN YANGINI · ⭐ Hit kopyası: ilk saniye + göz hizasında coğrafya + tek simge (Bahadır) ──────
# Rapor: reports/orman_ilk_saniye_2027-01-01.md. Yalnız aktif O11-O15; pasif O1-O10, şablon ve hit sabiti aynen.
#   1. Açılışın iki cümlesi: alev ilk karede zaten mahallede ve kameranın önünde, altı kişi zaten kameraya koşuyor.
#   2. Göz hizası (G3, G5) cümlesi coğrafyayı da söyler; eskiden kamera cümlesiyle birlikte düşüyordu.
#   3. Simge yalnız son cümlede; kamera cümlesindeki "..., the <simge> right behind" çıktı.
# Orta, finaller, kamera metinlerinin kalanı ve stil eki aynen.
ORMAN_ACILIS_ESKI = (
    "A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, igniting roofs "
    "and trees. Six people run desperately, scattering in various directions to escape the rapidly encroaching inferno.")
ORMAN_ACILIS = (
    "A towering wall of flames already sweeps down the forested slope into the neighborhood, roofs and trees burning right "
    "in front of the camera, big in frame. Six people already sprint desperately toward the camera.")
ORMAN_ACILIS_TR = "alev zaten mahallede, kameranın önünde; altı kişi kameraya koşuyor"


def _apply_1oca_orman() -> None:
    import core.kamera_simge as ks
    m = MODES["orman"]
    for gid in geos("orman"):
        g = m["geos"][gid]
        g["sablon_ozel"] = ((ORMAN_ACILIS_ESKI, ORMAN_ACILIS, "1 Oca 2027 (11): alev ilk karede zaten mahallede ve yakın"),)
        if g.get("landmark"):
            g["text_eski_1oca"] = g["text"]
            ek = f", the {g['landmark']} right behind"
            assert g["text"].endswith(ek), gid
            g["text"] = g["text"][:-len(ek)]
        g["eye_geo"] = True
    ks.EYE_TEXT_GEO += [eye_geo("orman", g, k, ks.eye_text("hat1:orman", k))
                        for g in geos("orman") for k in ks.eye_cams("hat1:orman")]
    m["acilis_onay"] = ORMAN_ACILIS_TR
    m["mod_notu"] = "hit kopyası, açılış 1 Oca 2027'de değişti"
    m["hikaye_notu"] = "hit kopyası, yeni açılış"
    assert m["source"].endswith(", birebir")
    m["source"] = m["source"].replace(", birebir", "; açılış 1 Oca 2027'de değişti")
    m["check"] = ("⚠️ Hit karşılaştırması: ilk karede alev zaten mahallede, kameranın önünde ve büyük mü, altı kişi kameraya "
                  "koşuyor mu, beyaz van dönüp kaçıyor mu, kamera sabit mi, simge varsa tek mi?")


_apply_1oca_orman()


# ── 2 Oca 2027 (3) (Bahadır): 🌋 volkan bombası Hit kopyası, ilk saniye ─────────────────────────────────────────────
# Yalnız aktif B1-B3'ün açılışı ("sablon_ozel"; mod şablonu ve pasif B4 aynen): taşlar ilk karede zaten patlayan
# yanardağdan yağıyor, en yakınları terasın altında ve büyük, yedi kişi kameraya koşuyor. Coğrafya tarifi, orta, final,
# kamera metinleri ve stil eki aynen. K4/K5 ve göz hizasında "right below the terrace" uyumu eskisi gibi çalışır.
BOMBA_ACILIS_ESKI = (
    "Dark volcanic rocks glowing at their cracks rain down, with no light trails behind them, and slam into a village street "
    "in {geo}, punching through roofs and igniting cars; the nearest rocks slam into the street right below the terrace. "
    "Seven people sprint away, dodging around the burning vehicles as the village transforms into a fiery maze.")
BOMBA_ACILIS = (
    "Dark volcanic rocks glowing at their cracks, with no light trails behind them, are already raining down from the "
    "erupting volcano onto a village street in {geo}, punching through roofs and igniting cars; the nearest rocks slam into "
    "the street right below the terrace, big in frame. Seven people already sprint toward the camera.")
BOMBA_ACILIS_TR = "taşlar patlayan yanardağdan yağıyor, terasın altına düşüyor, yedi kişi kameraya koşuyor"


def _apply_2oca_bomba() -> None:
    m = MODES["bomba"]
    for gid in geos("bomba"):
        m["geos"][gid]["sablon_ozel"] = ((BOMBA_ACILIS_ESKI, BOMBA_ACILIS,
                                          "2 Oca 2027 (3): taşların kaynağı yanardağ, kameraya koşu"),)
    m["acilis_onay"] = BOMBA_ACILIS_TR
    m["mod_notu"] = "hit kopyası, açılış 2 Oca 2027'de değişti"
    m["hikaye_notu"] = "hit kopyası, yeni açılış"
    assert m["source"].endswith(", birebir")
    m["source"] = m["source"].replace(", birebir", "; açılış 2 Oca 2027'de değişti")
    m["check"] = ("⚠️ Hit karşılaştırması: ilk karede çatlakları parlayan koyu taşlar ışık izi bırakmadan patlayan yanardağdan "
                  "yağıyor mu, en yakınları kameranın hemen önüne düşüyor ve büyük mü, yedi kişi kameraya koşuyor mu, finalde "
                  "kaya kamyonetin kaputunu ezip ön camı kırıyor mu (alev ve patlama yok), kamera sabit mi?")


_apply_2oca_bomba()
