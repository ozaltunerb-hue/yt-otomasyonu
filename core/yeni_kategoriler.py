"""🆕 Yeni menüsü: 6 yeni kod hikâyeli kategori (8 Ara 2026, Bahadır).

🏜 Kum fırtınası, 🌉 Nehir taşkını ve köprü, 🧊 Dev dolu fırtınası, 🪨 Falez çöküşü, 🌧 Yağmur bombası, 🌋 Lav patlaması.
Mevcut hiçbir moda dokunmaz (volkan bombaları modu AYNEN durur; lav patlaması ayrı yeni moddur). Hikâye tamamen koddan
birebir (GPT hikâye yazmaz, sistem promptuna kural eklenmez). Metinler Bahadır'ın talimatından bayt bayt.

Prompt düzeni: "0-4s: {AÇILIŞ} 4-9s: {M} 9-15s: {F} {IŞIK} {KAMERA} {ORTAK_EK} [{MOD_EK}] {SETTING}"
(stil eki = IŞIK ... SETTING; Kie'ye ayrı gider).
Eksenler: K (kamera), M (orta 4-9s), F (final 9-15s), G (coğrafya), L (ışık).
Tekrar önleme: iskelet K|M|F son 5 üretimde tekrar etmez; K dönüşümlü (son len(K)-1 kamera elenir, art arda aynı K
gelmez); coğrafya son 2 (yalnız 🎲 Rastgele; menüden seçilen takılmaz); ışık son 1. Geçmiş: Notion "Eksenler"
(❌ İptal kayıtları sayılmaz); okunamazsa süreç hafızası.

HAT 2 İSTİSNASI (bilinçli, Bahadır): "kamera her zaman yüksek" kuralı yalnız kum K3 (benzinlik), nehir K3 (dashcam) ve
dolu K2 (vitrin) yeni açılarında esnetilir. Diğer tüm K'ler yüksek ve sabit.

v2 (9 Ara 2026, Bahadır): test videoları ve Onay'lara göre. Her MOD_EK sonunda patlama yasağı + sabit kamera satırı
(lavda sınır için kısa biçim), açılış/orta/finallerde patlama/ateş topu kelimesi yok, çıkanlar pasif (silinmedi), dolu
M2+F3 yasak, re-roll'da önceki Onay'ın M'si ve F'si alternatif varsa tekrar seçilmez. v1 metinleri MODES_V1.
"""
from __future__ import annotations

import re

import core.event_structure as es

MAX_WORDS = 230
MAX_CHARS = 1400
SKELETON_BLOCK = 5
GEO_BLOCK = 2
LIGHT_BLOCK = 1
SURUM = "v2"   # 9 Ara 2026: v2 (patlamasız finaller, açılış/havuz düzeltmeleri); v1 metinleri MODES_V1
DOMAIN = "yeni_disasters"            # Combo Key'in ilk parçası (Notion eksen sorgusu bununla); 6 mod ortak
CONFIG_KEY = "yeni_kategori"         # config["yeni_kategori"] = mod adı (ör. "kum_firtinasi")
GEO_KEY = "yeni_kategori_geo"        # config: menüden seçilen G (yoksa 🎲 Rastgele)
MENU_LABEL = "🆕 Yeni"
CANCELLED = "❌ İptal"
NEW_ANGLE = "yeni açı"

ORTAK_EK = ("the camera stays fixed, never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or "
            "face close to the camera. All people are ordinary civilians in everyday clothes, natural light, never CGI. "
            "Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or "
            "flags.")
HAND_SHAKE_END = "; slight hand shake,"
# Kelime kapısı (core.pool_word_gate genel kökleri) bu modlarda şu birebir ifadeleri yok sayar: kamera ekindeki takip
# YASAĞI ve Bahadır'ın talimatındaki iki "lifts" cümlesi (dalga/rüzgâr görünür güç).
ALLOWED_PHRASES = ("never pans, turns or follows", "The wave lifts the nearest boats",
                   "The burst of wind lifts the boats at the dock",
                   "crushes its cab flat",   # 9 Ara: lav F3 birebir (Bahadır kararı)
                   "no funnel, no tornado, nothing spinning")   # Aşama 6: yağmur MOD_EK birebir (olumsuz kalıp)
# Yasaklı araç/hareket fiilleri (3 Ara genel araç kuralı listesi): 6 modun hiçbir cümlesinde geçmez
VEHICLE_VERBS = ("shoved", "pushed", "slides", "skids", "spins", "flips", "tips over", "rolls", "tossed",
                 "crashes into", "swerves into")
RAIN_ROOT = re.compile(r"\brain(?:s|ed|y|ing)?\b", re.IGNORECASE)

# v1 (8 Ara 2026, 7ed02ff) metinleri bayt bayt; pasif. Aktif hâl aşağıda MODES (v2 = v1 + _V2 yaması).
MODES_V1 = {
    "kum_firtinasi": {
        "code": "kf",
        "button": "🏜 Kum fırtınası",
        "event": "Dust storm wall sweeps across a desert city",
        "notion_event": "Kum fırtınası",
        "spot": "high vantage facing the incoming dust wall",
        "tag": "KF",
        "opening": ("From the first frame a towering wall of orange dust, many times taller than the buildings, sweeps "
                    "across the city toward the camera; ten people on the street below run for the doorways as cars "
                    "switch on their headlights."),
        "mids": {
            "M1": "The dust wall swallows the far end of the street and the buildings vanish one by one.",
            "M2": "Palm trees bend hard and a shop awning tears loose and tumbles down the street.",
        },
        "finals": {
            "F1": "The dust wall reaches the camera and the whole street turns dark orange, headlights glowing through it.",
            "F2": "The tall gas station sign snaps at its pole and crashes down onto the forecourt.",
        },
        "cameras": {
            "K1": ("Handheld footage filmed on the rooftop terrace of a building at the end of a wide boulevard, high "
                   "vantage facing the incoming dust wall; slight hand shake,"),
            "K2": ("Handheld footage filmed from an upper-floor balcony on the corner of a crossroads, high vantage "
                   "facing the incoming dust wall; slight hand shake,"),
            "K3": ("Handheld footage filmed from under the canopy of a gas station, the fuel pumps in the foreground, "
                   "facing the incoming dust wall across the road; slight hand shake,"),
        },
        "camera_labels": {"K1": "geniş bulvarın sonundaki binanın çatı terası",
                          "K2": "kavşak köşesindeki üst kat balkonu",
                          "K3": "benzinlik saçağının altı, pompalar önde"},
        "new_angles": ("K3",),
        "geos": {
            "G1": {"name": "ABD Güneybatı", "button": "🇺🇸 ABD Güneybatı",
                   "text": ("Setting: a desert city of stucco houses, palm-lined boulevard, pickup trucks, in the "
                            "American Southwest.")},
            "G2": {"name": "Batı Teksas", "button": "🇺🇸 Batı Teksas",
                   "text": "Setting: a small West Texas town with a water tower, low brick shops and pickup trucks."},
            "G3": {"name": "Çöl şehri kenarı", "button": "🇺🇸 Çöl şehri kenarı",
                   "text": ("Setting: the outskirts of a desert city with a distant casino-hotel skyline, wide roads "
                            "and pickup trucks.")},
            "G4": {"name": "Kuzey Meksika", "button": "🇲🇽 Kuzey Meksika",
                   "text": ("Setting: a northern Mexican town of colorful stucco houses, a church bell tower and pickup "
                            "trucks.")},
        },
        "lights": {"L1": "Hot afternoon light.", "L2": "Low evening sun."},
        "confirm_desc": ("İlk karede binalardan kat kat yüksek turuncu toz duvarı şehrin üstünden kameraya doğru gelir; "
                         "aşağıda on kişi kapı aralıklarına koşar, arabalar farlarını yakar. Ortada toz duvarı caddenin "
                         "ucunu yutar (M1) ya da palmiyeler eğilir, dükkân tentesi kopup caddede yuvarlanır (M2). "
                         "Finalde toz duvarı kameraya ulaşır, cadde koyu turuncuya döner (F1) ya da benzinlik tabelası "
                         "direğinden kırılıp düşer (F2)."),
        "check": ("⚠️ Kontrol: ilk karede toz duvarı binalardan kat kat yüksek mi, kameraya doğru geliyor mu, kamera "
                  "sabit kalıyor mu (K3'te benzinlik pompaları önde)?"),
    },
    "nehir_kopru": {
        "code": "nk",
        "button": "🌉 Nehir taşkını ve köprü",
        "event": "Flooded river tears into a town bridge",
        "notion_event": "Nehir taşkını ve köprü",
        "spot": "looking at the bridge and the river",
        "tag": "NK",
        "opening": ("From the first frame a swollen brown river full of tree trunks races under a road bridge in a "
                    "town, already over its banks; eight people run off the bridge toward the camera."),
        "mids": {
            "M1": ("A huge floating tree trunk smashes into the bridge railing and tears a whole section of it into the "
                   "river."),
            "M2": ("The river spills into the riverside street and the parked cars start to float away with the "
                   "current."),
        },
        "finals": {
            "F1": "The middle span of the bridge breaks and drops into the river.",
            "F2": "The foundation of a riverside house gives way and the house sinks into the current.",
        },
        "cameras": {
            "K1": ("Handheld footage filmed from the upper floor of a riverside building, high vantage looking at the "
                   "bridge and the river; slight hand shake,"),
            "K2": ("Handheld footage filmed from a hillside terrace above the river town, high vantage looking down at "
                   "the bridge; slight hand shake,"),
            "K3": ("Dashcam footage from a car stopped on the road just before the bridge, the windshield, wipers and "
                   "dashboard edge in the foreground, the bridge and the river ahead;"),
        },
        "camera_labels": {"K1": "nehir kenarındaki binanın üst katı",
                          "K2": "nehir kasabasının üstündeki yamaç terası",
                          "K3": "köprünün hemen önünde duran arabanın dashcam'i"},
        "new_angles": ("K3",),
        "geos": {
            "G1": {"name": "ABD Ortabatı", "button": "🇺🇸 ABD Ortabatı",
                   "text": ("Setting: a small Midwestern American town with a steel truss bridge, red brick main "
                            "street and pickup trucks.")},
            "G2": {"name": "Vermont", "button": "🇺🇸 Vermont",
                   "text": ("Setting: a Vermont village with a red covered wooden bridge, white clapboard houses and a "
                            "church steeple.")},
            "G3": {"name": "Almanya", "button": "🇩🇪 Almanya",
                   "text": "Setting: a German valley town of half-timbered houses and an old stone arch bridge."},
            "G4": {"name": "Kuzey İtalya", "button": "🇮🇹 Kuzey İtalya",
                   "text": ("Setting: a northern Italian mountain town of stone houses with a stone bridge and a bell "
                            "tower.")},
        },
        "lights": {"L1": "Heavy rain under grey low clouds.", "L2": "Overcast light after the storm."},
        "confirm_desc": ("İlk karede ağaç gövdeleriyle dolu kabarmış kahverengi nehir kasabadaki köprünün altından "
                         "akar, çoktan taşmış; sekiz kişi köprüden kameraya doğru koşar. Ortada dev ağaç gövdesi köprü "
                         "korkuluğunu koparır (M1) ya da nehir kıyı caddesine taşar, park halindeki arabalar akıntıyla "
                         "yüzmeye başlar (M2). Finalde köprünün orta açıklığı kırılıp nehre düşer (F1) ya da kıyıdaki "
                         "evin temeli çöker, ev akıntıya gömülür (F2)."),
        "check": ("⚠️ Kontrol: ilk karede nehir köprünün altından taşkın akıyor mu, sekiz kişi köprüden kameraya "
                  "koşuyor mu, kamera sabit kalıyor mu (K3'te dashcam ön camı ve silecekler önde)?"),
    },
    "dolu": {
        "code": "dl",
        "button": "🧊 Dev dolu fırtınası",
        "event": "Giant hailstones pound a town street",
        "notion_event": "Dev dolu fırtınası",
        "spot": "busy street under giant hail",
        "tag": "DL",
        "opening": ("From the first frame golf-ball-sized hailstones pound a busy street, bouncing high off the "
                    "asphalt; six people run under the shop awnings holding bags over their heads."),
        "mids": {
            "M1": "The hail cracks the windshields of the parked cars one after another.",
            "M2": "A cafe's canvas awning rips under the weight of the hail and collapses.",
        },
        "finals": {
            "F1": "The glass roof of a bus shelter shatters under the hail as the people inside run out.",
            "F2": "Hailstones the size of baseballs smash through the windows of a parked car.",
        },
        "cameras": {
            "K1": "Handheld footage filmed on a high balcony above the street, high vantage; slight hand shake,",
            "K2": ("Handheld footage filmed from inside a shop behind its large front window, the glass and window "
                   "frame in the foreground, hail bouncing off the glass, the street outside; slight hand shake,"),
        },
        "camera_labels": {"K1": "caddenin üstündeki yüksek balkon",
                          "K2": "dükkânın büyük vitrin camının arkası"},
        "new_angles": ("K2",),
        "geos": {
            "G1": {"name": "Teksas", "button": "🇺🇸 Teksas",
                   "text": ("Setting: a Texas town of low brick shops, wide street, pickup trucks and an American flag "
                            "on a pole.")},
            "G2": {"name": "Colorado", "button": "🇺🇸 Colorado",
                   "text": "Setting: a Colorado city street with mountains behind, brick buildings and pickup trucks."},
            "G3": {"name": "Kuzey İtalya", "button": "🇮🇹 Kuzey İtalya",
                   "text": "Setting: a northern Italian town square of arcaded buildings and small cars."},
            "G4": {"name": "İspanya", "button": "🇪🇸 İspanya",
                   "text": "Setting: a Spanish town street of white houses with iron balconies and small cars."},
        },
        "lights": {"L1": "Dark green storm light.", "L2": "Grey storm light."},
        "confirm_desc": ("İlk karede golf topu büyüklüğünde dolu kalabalık caddeyi döver, asfalttan yükseğe sıçrar; "
                         "altı kişi başlarının üstünde çantalarla dükkân tentelerinin altına koşar. Ortada dolu park "
                         "halindeki arabaların ön camlarını art arda çatlatır (M1) ya da kafenin bez tentesi yırtılıp "
                         "çöker (M2). Finalde otobüs durağının cam çatısı parçalanır (F1) ya da beyzbol topu "
                         "büyüklüğünde dolu park halindeki arabanın camlarını kırar (F2)."),
        "check": ("⚠️ Kontrol: ilk karede dolu asfalttan sıçrıyor mu, altı kişi tentelere koşuyor mu, kamera sabit "
                  "kalıyor mu (K2'de vitrin camı ve çerçevesi önde)?"),
    },
    "falez": {
        "code": "fz",
        "button": "🪨 Falez çöküşü",
        "event": "Canyon wall collapses into a lake below tour boats",
        "notion_event": "Falez çöküşü",
        "spot": "looking at the canyon wall and the boats",
        "tag": "FZ",
        "opening": ("From the first frame a huge slab of the canyon wall above a lake cracks loose and starts to lean "
                    "out over the water; twelve tourist boats packed with people float right below it."),
        "mids": {
            "M1": "The slab plunges into the lake and a wall of water surges out toward the boats.",
            "M2": "Falling rocks smash the bow of the nearest tour boat and it starts to take on water.",
        },
        "finals": {
            "F1": "The wave lifts the nearest boats and throws them against each other.",
            "F2": "The wave sweeps over the small beach below and drags umbrellas and kayaks into the water.",
        },
        "cameras": {
            "K1": ("Handheld footage filmed from a viewpoint on the opposite cliff top, high vantage looking at the "
                   "canyon wall and the boats; slight hand shake,"),
            "K2": ("Handheld footage filmed from the upper deck of a large tour boat anchored further out, high vantage "
                   "looking at the cliff; slight hand shake,"),
        },
        "camera_labels": {"K1": "karşı falezin tepesindeki seyir noktası",
                          "K2": "açıkta demirli büyük tur teknesinin üst güvertesi"},
        "new_angles": ("K2",),
        "geos": {
            "G1": {"name": "Arizona", "button": "🇺🇸 Arizona",
                   "text": "Setting: a red-rock canyon lake in Arizona with houseboats and speedboats."},
            "G2": {"name": "Kaliforniya", "button": "🇺🇸 Kaliforniya",
                   "text": ("Setting: a Californian sea cliff above a beach full of sunbathers, surfboards and "
                            "lifeguard towers.")},
            "G3": {"name": "Portekiz", "button": "🇵🇹 Portekiz",
                   "text": ("Setting: golden limestone sea cliffs in southern Portugal above a beach full of sunbathers "
                            "and small boats.")},
        },
        "lights": {"L1": "Bright midday sun.", "L2": "Warm afternoon light."},
        "confirm_desc": ("İlk karede gölün üstündeki kanyon duvarından dev bir kaya dilimi kopar ve suya doğru "
                         "eğilmeye başlar; hemen altında insan dolu on iki tur teknesi yüzer. Ortada dilim göle düşer, "
                         "teknelere doğru su duvarı yükselir (M1) ya da düşen kayalar en yakın teknenin burnunu "
                         "parçalar, tekne su almaya başlar (M2). Finalde dalga en yakın tekneleri kaldırıp birbirine "
                         "çarpar (F1) ya da aşağıdaki küçük plajı süpürür, şemsiye ve kanoları suya çeker (F2). "
                         "Brezilya tipi kanyon gölü bilerek yok."),
        "check": ("⚠️ Kontrol: ilk karede kaya dilimi suya doğru eğiliyor mu, on iki tur teknesi altında mı, kamera "
                  "sabit ve yüksekte kalıyor mu?"),
    },
    "yagmur_bombasi": {
        "code": "yb",
        "button": "🌧 Yağmur bombası",
        "event": "Rain bomb crashes down onto a lake town",
        "notion_event": "Yağmur bombası",
        "spot": "high vantage over the lake and the waterfront",
        "tag": "YB",
        "opening": ("From the first frame a massive dark column of rain crashes down from a single storm cloud onto "
                    "the lake beside the town, the water exploding outward in a white ring."),
        "mids": {
            "M1": ("The burst of wind races across the lakeside park, flattening the trees; eight people run into the "
                   "hotel lobby."),
            "M2": "The burst of wind lifts the boats at the dock and throws them onto the pier.",
        },
        "finals": {
            "F1": "The rain wall hits the waterfront street and rips the roof off a lakeside cafe.",
            "F2": "A large tree snaps and falls across the waterfront street.",
        },
        "cameras": {
            "K1": ("Handheld footage filmed from the balcony of a lakeside hotel, high vantage looking at the lake and "
                   "the waterfront; slight hand shake,"),
            "K2": ("Handheld footage filmed from a hillside terrace above the lake town, high vantage; slight hand "
                   "shake,"),
            "K3": ("Security camera footage from a camera mounted high on the corner of a lakeside hotel, wide angle, "
                   "slightly grainy, the lake and the waterfront below;"),
        },
        "camera_labels": {"K1": "göl kenarındaki otelin balkonu",
                          "K2": "göl kasabasının üstündeki yamaç terası",
                          "K3": "otel köşesinde yükseğe monteli güvenlik kamerası"},
        "new_angles": ("K3",),
        "geos": {
            "G1": {"name": "Arizona", "button": "🇺🇸 Arizona",
                   "text": "Setting: an Arizona desert lake town with palm trees and boat docks."},
            "G2": {"name": "ABD Ortabatı", "button": "🇺🇸 ABD Ortabatı",
                   "text": ("Setting: a Midwestern American lake town with wooden docks, a white lighthouse and "
                            "pickup trucks.")},
            "G3": {"name": "İtalya göl", "button": "🇮🇹 İtalya göl",
                   "text": "Setting: an Italian lake town of pastel villas, stone promenade and small boats."},
        },
        "lights": {"L1": "Dark storm light.", "L2": "Late afternoon storm light."},
        "confirm_desc": ("İlk karede tek bir fırtına bulutundan dev koyu yağmur sütunu kasabanın yanındaki göle çöker, "
                         "su beyaz bir halka halinde dışa fışkırır. Ortada rüzgâr patlaması göl kenarı parkını geçip "
                         "ağaçları yatırır, sekiz kişi otel lobisine koşar (M1) ya da iskeledeki tekneleri kaldırıp "
                         "iskelenin üstüne atar (M2). Finalde yağmur duvarı sahil caddesine çarpar, göl kenarı kafenin "
                         "çatısını koparır (F1) ya da büyük bir ağaç kırılıp sahil caddesine devrilir (F2)."),
        "check": ("⚠️ Kontrol: ilk karede yağmur sütunu tek buluttan göle çöküyor mu, su beyaz halka halinde açılıyor "
                  "mu, kamera sabit kalıyor mu (K3'te güvenlik kamerası görüntüsü)?"),
    },
    "lav_patlamasi": {
        "code": "lv",
        "button": "🌋 Lav patlaması",
        "event": "Volcano erupts and glowing rocks fall onto a town",
        "notion_event": "Lav patlaması",
        "spot": "high vantage facing the erupting volcano",
        "tag": "LV",
        "opening": ("From the first frame the volcano right behind the town erupts in tall fountains of glowing lava "
                    "from its crater, and glowing rocks fall onto the street and punch through the roofs; eight people "
                    "sprint down the street toward the camera."),
        "mids": {
            "M1": "A glowing rock smashes through the roof of a house across the street and flames burst from its windows.",
            "M2": ("A glowing rock slams into the street right behind the fleeing people and shatters into burning "
                   "fragments."),
        },
        "finals": {
            "F1": "A glowing boulder smashes into a parked pickup truck and it bursts into flames.",
            "F2": "A large glowing rock crashes through the church roof and its bell tower starts to burn.",
        },
        "cameras": {
            "K1": ("Handheld footage filmed on a rooftop terrace across the street, high vantage facing the erupting "
                   "volcano, the whole volcano visible above the rooftops; slight hand shake,"),
            "K2": ("Handheld footage filmed from the upper floor of a corner building at a crossroads, high vantage "
                   "facing the erupting volcano above the rooftops; slight hand shake,"),
        },
        "camera_labels": {"K1": "karşıdaki çatı terası, volkanın tamamı çatıların üstünde",
                          "K2": "kavşaktaki köşe binanın üst katı"},
        "new_angles": (),
        "mod_ek": ("The lava flows only down the volcano's slope far above the town and never reaches the houses. The "
                   "glowing rocks are real volcanic rocks, never missiles, never fireballs, no explosions."),
        "geos": {
            "G1": {"name": "Hawaii (ABD)", "button": "🇺🇸 Hawaii (ABD)",
                   "text": ("Setting: a Hawaiian town of wooden plantation houses with tin roofs, palm trees and "
                            "pickup trucks.")},
            "G2": {"name": "Meksika", "button": "🇲🇽 Meksika",
                   "text": ("Setting: a Mexican town of colorful stucco houses with a tiled church dome and pickup "
                            "trucks.")},
            "G3": {"name": "Sicilya", "button": "🇮🇹 Sicilya",
                   "text": "Setting: a Sicilian town of grey stone houses with a baroque church and small cars."},
            "G4": {"name": "Güney Şili", "button": "🇨🇱 Güney Şili",
                   "text": ("Setting: a southern Chilean lake town of wooden houses with shingle roofs and pickup "
                            "trucks.")},
        },
        "lights": {"L1": "Dusk, the lava glowing against a darkening sky.",
                   "L2": "Hazy late afternoon light under the ash plume."},
        "confirm_desc": ("10 Eki volkan bombaları hit'i (2M) temelli; volkan bombaları moduna dokunulmadı. İlk karede "
                         "kasabanın hemen arkasındaki volkan kraterinden yüksek parlayan lav fıskiyeleriyle patlar, "
                         "parlayan kayalar caddeye düşüp çatıları deler; sekiz kişi caddeden kameraya doğru koşar. "
                         "Ortada parlayan kaya karşıdaki evin çatısını deler, pencerelerden alev çıkar (M1) ya da "
                         "kaçanların hemen arkasına çarpıp yanan parçalara ayrılır (M2). Finalde parlayan kaya park "
                         "halindeki kamyoneti alev aldırır (F1) ya da kilise çatısını deler, çan kulesi yanmaya başlar "
                         "(F2). Lav yalnız yamaçta akar, evlere ulaşmaz."),
        "check": ("⚠️ Kontrol: volkanın tamamı çatıların üstünde görünüyor mu, lav yalnız yamaçta mı (evlere "
                  "ulaşmıyor), kayalar füze/ateş topu gibi değil gerçek kaya mı, kamera sabit ve yüksekte mi?"),
        # Lav modunda "rain" kökü hiçbir cümlede geçmez (kül "yağmuru" çağrışımı yok)
        "forbid_rain": True,
    },
}

# ── v2 (9 Ara 2026, Bahadır): test videoları ve Onay'lara göre düzeltme ──────────────────────────────────────────────
# Ortak: her modun MOD_EK'inin SONUNA patlama yasağı + sabit kamera yüksekliği satırı (ORTAK_EK değişmez). Çıkan
# seçenekler silinmez: "mids_pasif" / "finals_pasif" altında v1 metniyle durur, seçilmez. v1 metinleri MODES_V1'de.
PATLAMA_YASAGI = ("No explosions, no fireballs, no giant splashes; the camera keeps the same height and position from "
                  "the first to the last frame.")
# Açılış/orta/final cümlelerinde geçemez (MOD_EK'lerdeki "no explosions / never fireballs" yasak cümleleri hariç)
# Lav (9 Ara karar A): sınıra sığmak için kısaltılmış patlama satırı
PATLAMA_YASAGI_LAV = "No explosions, fireballs or splashes; camera height and position never change."
BOOM_WORDS = re.compile(r"explod\w*|\bblast\w*|fireball\w*|bursts into flames", re.IGNORECASE)
_V2 = {
    "kum_firtinasi": {
        "opening": ("From the first frame a towering wall of orange dust, many times taller than the buildings, sweeps "
                    "across the town toward the camera; ten people in the street run for the doorways as cars switch "
                    "on their headlights."),
        "mids": {"M2": "Tumbleweeds race down the street and a shop awning tears loose and tumbles away."},
        "finals": {"F3": "The tall gas station sign shakes violently in the wind and vanishes into the dust."},
        "finals_pasif": ("F2",),
        "mod_ek": PATLAMA_YASAGI,
        "confirm_desc": ("İlk karede binalardan kat kat yüksek turuncu toz duvarı kasabanın üstünden kameraya doğru "
                         "gelir; caddede on kişi kapı aralıklarına koşar, arabalar farlarını yakar. Ortada toz duvarı "
                         "caddenin ucunu yutar (M1) ya da yuvarlanan kuru çalılar caddeden hızla geçer, dükkân tentesi "
                         "kopup uçar (M2). Finalde toz duvarı kameraya ulaşır, cadde koyu turuncuya döner (F1) ya da "
                         "yüksek benzinlik tabelası rüzgârda şiddetle sallanıp tozun içinde kaybolur (F3). F2 (tabela "
                         "pompaların yanına çakılır) pasif."),
    },
    "nehir_kopru": {
        "opening": ("From the first frame a swollen brown river full of tree trunks races under the town's road bridge, "
                    "already over its banks and pouring into the riverside street; eight people sprint off the bridge "
                    "toward the camera."),
        "finals": {"F1": ("The middle span of the bridge sags, twists and breaks away into the river, and the brown "
                          "current pours over the broken bridge."),
                   "F2": ("The foundation of a riverside house gives way and the current carries the house "
                          "downstream.")},
        "lights": {"L1": "Heavy rain streaks clearly across the frame under grey low clouds."},
        "mod_ek": "The water spills sideways, never shooting up in a tall column. " + PATLAMA_YASAGI,
        "confirm_desc": ("İlk karede ağaç gövdeleriyle dolu kabarmış kahverengi nehir kasabanın karayolu köprüsünün altından "
                         "akar, çoktan taşmış, kıyı caddesine dökülür; sekiz kişi köprüden kameraya doğru koşar. Ortada "
                         "dev ağaç gövdesi köprü korkuluğunu koparır (M1) ya da nehir kıyı caddesine taşar, park "
                         "halindeki arabalar akıntıyla yüzmeye başlar (M2). Finalde köprünün orta açıklığı sarkar, "
                         "bükülür ve kopup nehre gider, kahverengi akıntı kırık köprünün üstünden akar (F1) ya da kıyıdaki "
                         "evin temeli çöker, akıntı evi aşağı taşır (F2). Su yana akar, yükseğe fışkırmaz."),
    },
    "dolu": {
        "finals": {"F3": ("Under the weight of the hail the canvas awning over the shop entrance tears and collapses, "
                          "dumping a heap of ice onto the sidewalk.")},
        "finals_pasif": ("F2",),
        "yasak_ciftler": (("M2", "F3"),),   # aynı tente olayı iki kez olmasın (9 Ara karar)
        "mod_ek": PATLAMA_YASAGI,
        "confirm_desc": ("İlk karede golf topu büyüklüğünde dolu kalabalık caddeyi döver, asfalttan yükseğe sıçrar; "
                         "altı kişi başlarının üstünde çantalarla dükkân tentelerinin altına koşar. Ortada dolu park "
                         "halindeki arabaların ön camlarını art arda çatlatır (M1) ya da kafenin bez tentesi yırtılıp "
                         "çöker (M2). Finalde otobüs durağının cam çatısı parçalanır (F1) ya da dolunun ağırlığıyla "
                         "dükkân girişinin bez tentesi yırtılıp çöker, kaldırıma bir yığın buz döker (F3). M2+F3 yasak "
                         "(aynı tente), F2 (M1'in tekrarı) pasif."),
    },
    "falez": {
        # 9 Ara (2) Aşama 3: "packed with people" (sayısız) -> rakamla
        "opening": ("From the first frame a huge slab of the canyon wall above a lake cracks loose and starts to lean "
                    "out over the water; twelve tourist boats, each carrying eight people, float right below it."),
        "mod_ek": "Falling rock raises only brown dust, never fire. " + PATLAMA_YASAGI,
        "confirm_desc": (MODES_V1["falez"]["confirm_desc"].replace("insan dolu on iki tur teknesi",
                                                                    "her birinde sekiz kişi olan on iki tur teknesi")
                         + " Düşen kaya yalnız kahverengi toz kaldırır, ateş yok."),
    },
    "yagmur_bombasi": {
        "opening": ("From the first frame a massive dark column of rain pours down from a single storm cloud onto the "
                    "lake beside the town, the lake surface churning white where it hits; eight people on the "
                    "waterfront run for the buildings."),
        # M2 (tekneler iskeleye) finale taşındı (F3), F2 (ağaç devrilir) ortaya taşındı (M3, rakamlı insanla)
        "mids": {"M3": "A large tree snaps and falls across the waterfront street as four people run for the hotel."},
        "finals": {"F3": "The burst of wind lifts the boats at the dock and throws them onto the pier."},
        "mids_pasif": ("M2",),
        "finals_pasif": ("F2",),
        "mod_ek": PATLAMA_YASAGI,
        "confirm_desc": ("İlk karede tek bir fırtına bulutundan dev koyu yağmur sütunu kasabanın yanındaki göle iner, "
                         "çarptığı yerde göl yüzeyi beyaz köpürür; sahildeki sekiz kişi binalara koşar. Ortada rüzgâr "
                         "patlaması göl kenarı parkını geçip ağaçları yatırır, sekiz kişi otel lobisine koşar (M1) ya da "
                         "büyük bir ağaç kırılıp sahil caddesine devrilir, dört kişi otele koşar (M3). Finalde yağmur "
                         "duvarı sahil caddesine çarpar, göl kenarı kafenin çatısını koparır (F1) ya da rüzgâr patlaması "
                         "iskeledeki tekneleri kaldırıp iskelenin üstüne atar (F3). M2 ve F2 pasif (yer değiştirdiler)."),
    },
    "lav_patlamasi": {
        "opening": ("From the first frame the volcano right behind the town erupts in tall fountains of glowing lava "
                    "from its crater, and dark volcanic rocks with glowing cracks are already landing on the street "
                    "and punching through the roofs; eight people sprint down the street toward the camera."),
        "mids": {"M1": ("A dark volcanic rock with glowing cracks smashes through the roof of a house across the street "
                        "and flames burst from its windows."),
                 "M2": ("A dark volcanic rock with glowing cracks slams into the street right behind the fleeing "
                        "people and shatters into burning fragments.")},
        "finals": {"F2": ("A large dark volcanic rock with glowing cracks crashes through the church roof and its bell "
                          "tower starts to burn."),
                   "F3": "A heavy volcanic rock lands on a parked pickup truck and crushes its cab flat."},
        "finals_pasif": ("F1",),
        # 9 Ara karar A: 230 kelime sınırı için eski MOD_EK + ortak satır yerine lava özel kısa satır
        "mod_ek": ("Lava never reaches the houses. Rocks fall in short arcs, no smoke trails, never like meteors. "
                   + PATLAMA_YASAGI_LAV),
        "patlama_satiri": PATLAMA_YASAGI_LAV,
        # 9 Ara (2) Aşama 2: coğrafyanın en az yarısı ABD (1/4 idi) -> Washington + Alaska volkan kasabaları
        "geos": {
            "G5": {"name": "Washington (ABD)", "button": "🇺🇸 Washington (ABD)",
                   "text": "Setting: a Washington State mountain town of wooden houses among firs and pickup trucks."},
            "G6": {"name": "Alaska (ABD)", "button": "🇺🇸 Alaska (ABD)",
                   "text": "Setting: an Alaskan town of colorful wooden houses with tin roofs and pickup trucks."},
        },
        "confirm_desc": ("10 Eki volkan bombaları hit'i (2M) temelli; volkan bombaları moduna dokunulmadı. İlk karede "
                         "kasabanın hemen arkasındaki volkan kraterinden yüksek parlayan lav fıskiyeleriyle patlar, "
                         "parlak çatlaklı koyu volkanik kayalar caddeye düşüp çatıları deler; sekiz kişi caddeden "
                         "kameraya doğru koşar. Ortada parlak çatlaklı koyu kaya karşıdaki evin çatısını deler, "
                         "pencerelerden alev çıkar (M1) ya da kaçanların hemen arkasına çarpıp yanan parçalara ayrılır "
                         "(M2). Finalde kilise çatısını deler, çan kulesi yanmaya başlar (F2) ya da ağır volkanik kaya "
                         "park halindeki kamyonetin kabinini ezip dümdüz eder (F3). F1 (kamyonet alev alır) pasif. Lav "
                         "yalnız yamaçta akar, evlere ulaşmaz; kayalar kısa yaylarla, duman izi olmadan düşer."),
    },
}


# ── Aşama 6 (9 Ara 2026, Bahadır): YENİ KATEGORİ v3 metinleri, yalnız 🧊 dolu ve 🌧 yağmur bombası. _V2'nin üstüne
# uygulanır; değişen v2 metinleri _V2'de, v1 metinleri MODES_V1'de durur (silinmez). Pasifler "mids_pasif" /
# "finals_pasif" altına eklenir. Notion sürüm alanı (SURUM v2) aynen: eksen geçmişi ve paylaşım elemesi kesintisiz;
# metin sürümü "metin_surum" ile ✋ Onay'da görünür.
_V3 = {
    "dolu": {
        "metin_surum": "v3",
        "opening": ("From the first frame a dense curtain of golf-ball-sized hail hammers the street, bouncing high off "
                    "the asphalt and car roofs; six people sprint for cover holding bags over their heads."),
        "mids": {"M3": "The hail smashes the rear and side windows of the parked cars, glass scattering across the road."},
        # F1 (otobüs durağı) v3 metniyle yerinde: rakamlı iki kişi ("the people inside" sayısızdı); v1 metni MODES_V1
        "finals": {"F1": ("The glass roof of the bus shelter across the street breaks apart under the hail as two people "
                          "run from it."),
                   "F4": ("The large front window of the shop across the street cracks and caves inward in pieces "
                          "under the hail.")},
        "mids_pasif": ("M1",),     # ön camlar çatlar: M3 (yan ve arka camlar) yerine geçti
        "finals_pasif": ("F3",),   # tente finali: M2 (kafe tentesi) ile aynı olay
        "geos": {"G1": {"name": "Teksas", "button": "🇺🇸 Teksas",
                        "text": ("Setting: a Texas town of low brick shops, wide street, pickup trucks and a red-brick "
                                 "courthouse with a clock tower.")}},
        "confirm_desc": ("İlk karede golf topu büyüklüğünde yoğun bir dolu perdesi caddeyi döver, asfalttan ve araba "
                         "tavanlarından yükseğe sıçrar; altı kişi başlarının üstünde çantalarla sığınacak yere koşar. "
                         "Ortada kafenin bez tentesi yırtılıp çöker (M2) ya da dolu park halindeki arabaların arka ve "
                         "yan camlarını kırar, cam yola saçılır (M3). Finalde karşıdaki otobüs durağının cam çatısı "
                         "parçalanır, iki kişi kaçar (F1) ya da karşıdaki dükkânın büyük vitrin camı çatlayıp parça "
                         "parça içeri çöker (F4). M1 (ön camlar), F2 ve F3 (tente) pasif."),
        "check": ("⚠️ Kontrol: ilk karede yoğun dolu perdesi asfalttan ve araba tavanlarından sıçrıyor mu, altı kişi "
                  "koşuyor mu, kamera sabit kalıyor mu (K2'de vitrin camı ve çerçevesi önde)?"),
    },
    "yagmur_bombasi": {
        "metin_surum": "v3",
        "opening": ("From the first frame a dark curtain of torrential rain drops out of a single storm cloud onto the "
                    "lake beside the town and spreads sideways in a wide white wall where it hits the water; eight "
                    "people on the waterfront run for the buildings."),
        "mod_ek": "It is a rain downburst: no funnel, no tornado, nothing spinning. " + PATLAMA_YASAGI,
        "story_yasak_rx": r"\b(?:columns?|funnels?|tornado(?:es)?|spinning|spins?)\b",
        "confirm_desc": ("İlk karede tek bir fırtına bulutundan koyu bir sağanak perdesi kasabanın yanındaki göle "
                         "düşer, suya çarptığı yerde geniş beyaz bir duvar halinde yanlara yayılır; sahildeki sekiz kişi "
                         "binalara koşar. Ortada rüzgâr patlaması göl kenarı parkını geçip ağaçları yatırır, sekiz kişi "
                         "otel lobisine koşar (M1) ya da büyük bir ağaç kırılıp sahil caddesine devrilir, dört kişi "
                         "otele koşar (M3). Finalde yağmur duvarı sahil caddesine çarpar, göl kenarı kafenin çatısını "
                         "koparır (F1) ya da rüzgâr patlaması iskeledeki tekneleri kaldırıp iskelenin üstüne atar (F3). "
                         "Sütun yok, huni yok, hortum yok, dönme yok."),
        "check": ("⚠️ Kontrol: ilk karede sağanak perdesi tek buluttan göle düşüp yanlara beyaz duvar halinde yayılıyor "
                  "mu, hortum ya da huni gibi dönüyor mu (dönmemeli), kamera sabit kalıyor mu (K3'te güvenlik "
                  "kamerası)?"),
    },
}
MIN_ACTIVE_PER_SLICE = 2   # Aşama 6: her dilimde (M, F) en az 2 aktif seçenek (tests/test_asama6_yeni.py)

# ── 10 Ara 2026 (Bahadır), iki kalıcı kural (core/kamera_simge.py) ───────────────────────────────────────────────────
# (1) Kamera çeşitliliği: her modda ≥3 aktif YÜKSEK ve SABİT kamera (K1 mevcut + K2 rolü karşı köşe aynı yükseklik + K3
#     rolü daha yüksek/geride geniş, simge yapı kadrajda). Alçak/yerden açılar (benzinlik saçağı, dashcam, vitrin içi)
#     pasif ("cameras_pasif", metniyle durur). Kamera cümlesindeki {landmark} coğrafyanın simge yapısıyla dolar.
# (2) Simge yapı zorunlu: her aktif coğrafyanın setting cümlesinde simge yapı arka planda + "landmark" alanı. Uyuşmayan
#     coğrafya pasif ("geos_pasif": {G: gerekçe}); yerine uyanı eklenir. Köprüde simge köprü olamaz, falezde çöken falez
#     olamaz, lavda volkanın kendisi değil (Diamond Head / Volcán de Agua arka planda).
_V4 = {
    "kum_firtinasi": {
        "cameras": {"K4": ("Handheld footage filmed from the top floor of a tall building further back, high vantage over "
                           "the whole town and the incoming dust wall, the {landmark} in view; slight hand shake,")},
        "camera_labels": {"K4": "geride yüksek binanın en üst katı, bütün kasaba ve simge yapı"},
        "cameras_pasif": {"K3": "alçak açı (benzinlik saçağının altı)"},
        "geos": {
            "G5": {"name": "Las Vegas", "button": "🇺🇸 Las Vegas", "landmark": "Las Vegas Strip skyline",
                   "text": ("Setting: the desert outskirts of Las Vegas, stucco houses, wide roads and pickup trucks, the "
                            "Las Vegas Strip skyline in the distance.")},
            "G6": {"name": "Dallas", "button": "🇺🇸 Dallas", "landmark": "Reunion Tower",
                   "text": ("Setting: a Dallas district of low brick shops, wide roads and pickup trucks, Reunion Tower "
                            "in the distance."),
                   "zorlama": "Dallas'ta toz fırtınası nadir ama gerçek (Batı Teksas'tan gelen haboob)"},
            "G7": {"name": "Mexico City", "button": "🇲🇽 Mexico City", "landmark": "Angel of Independence column",
                   "text": ("Setting: a Mexico City avenue of colonial stone buildings and small cars, the Angel of "
                            "Independence column in the distance.")},
        },
        "geos_pasif": {"G1": "simge yapı yok (adsız Güneybatı çöl şehri)", "G2": "simge yapı yok (Batı Teksas kasabası)",
                       "G3": "G5 Las Vegas'a dönüştü (adsız casino silueti)", "G4": "simge yapı yok (Kuzey Meksika)"},
    },
    "nehir_kopru": {
        "cameras": {"K4": ("Handheld footage filmed from the top floor of a building on the opposite bank, same "
                           "height, looking diagonally at the bridge; slight hand shake,")},
        "camera_labels": {"K4": "karşı kıyıdaki binanın üst katı, aynı yükseklik, çapraz"},
        "cameras_pasif": {"K3": "alçak açı (köprü önünde duran arabanın dashcam'i)"},
        # K2 (yamaç terası) K3 rolü: simge yapı kadrajda
        "camera_text": {"K2": ("Handheld footage filmed from a hillside terrace above the river town, high vantage "
                               "looking down at the bridge and the {landmark}; slight hand shake,")},
        "landmark_short": True,
        "geos": {
            "G5": {"name": "St. Louis", "button": "🇺🇸 St. Louis", "landmark": "Gateway Arch",
                   "text": "Setting: a St. Louis riverside street with a steel road bridge, the Gateway Arch behind."},
            "G6": {"name": "Washington", "button": "🇺🇸 Washington", "landmark": "peak of Mount Rainier",
                   "text": "Setting: a Washington river town with a steel truss bridge below snowy Mount Rainier."},
            "G7": {"name": "Pisa", "button": "🇮🇹 Pisa", "landmark": "Leaning Tower of Pisa",
                   "text": "Setting: riverside Pisa with a stone arch bridge, the Leaning Tower of Pisa behind."},
            "G8": {"name": "Bavyera", "button": "🇩🇪 Bavyera", "landmark": "Neuschwanstein Castle",
                   "text": "Setting: a Bavarian river town with a stone bridge, Neuschwanstein Castle on the hill."},
        },
        "geos_pasif": {"G1": "simge yapı yok (adsız Ortabatı kasabası)", "G2": "simge köprünün kendisi (Vermont kapalı "
                       "köprü)", "G3": "simge yapı yok (Alman vadi kasabası)", "G4": "simge yapı yok (Kuzey İtalya)"},
    },
    "dolu": {
        "cameras": {"K3": ("Handheld footage filmed from the top floor of the building on the opposite corner, at the "
                           "same height, looking diagonally down the street; slight hand shake,"),
                    "K4": ("Handheld footage filmed from a rooftop terrace higher up and further back, high vantage over "
                           "the whole street and the {landmark}; slight hand shake,")},
        "camera_labels": {"K3": "karşı köşedeki binanın üst katı, aynı yükseklik, çapraz",
                          "K4": "daha yüksek ve geride çatı terası, bütün cadde ve simge yapı"},
        "cameras_pasif": {"K2": "alçak açı (dükkân vitrininin içi)"},
        "geos": {
            "G5": {"name": "Dallas", "button": "🇺🇸 Dallas", "landmark": "Reunion Tower",
                   "text": ("Setting: a Dallas street of low brick shops, wide street and pickup trucks, Reunion Tower "
                            "in the distance.")},
            "G6": {"name": "Colorado Springs", "button": "🇺🇸 Colorado Springs", "landmark": "summit of Pikes Peak",
                   "text": ("Setting: a Colorado Springs street of brick buildings and pickup trucks, snowy Pikes Peak "
                            "behind.")},
            "G7": {"name": "Chicago", "button": "🇺🇸 Chicago", "landmark": "Willis Tower",
                   "text": ("Setting: a Chicago street of brick buildings under elevated train tracks and yellow cabs, "
                            "the Willis Tower on the skyline.")},
            "G8": {"name": "Barselona", "button": "🇪🇸 Barselona", "landmark": "Sagrada Família",
                   "text": ("Setting: a Barcelona street of stone buildings with iron balconies and small cars, the "
                            "Sagrada Família in the distance.")},
        },
        "geos_pasif": {"G1": "G5 Dallas'a dönüştü (adsız Teksas kasabası)", "G2": "G6 Colorado Springs'e dönüştü",
                       "G3": "simge yapı yok (Kuzey İtalya meydanı)", "G4": "G8 Barselona'ya dönüştü (adsız İspanya)"},
    },
    "falez": {
        "cameras": {"K3": ("Handheld footage filmed from a higher clifftop lookout further back, high vantage over the "
                           "whole cliff, the boats and the {landmark}; slight hand shake,")},
        "camera_labels": {"K3": "daha yüksek ve geride falez seyir noktası, bütün falez ve simge yapı"},
        "geos": {
            "G4": {"name": "Big Sur", "button": "🇺🇸 Big Sur", "landmark": "Bixby Bridge",
                   "text": ("Setting: a Big Sur sea cliff above a cove with kayaks and small tour boats, Bixby Bridge "
                            "in the distance.")},
            "G5": {"name": "San Francisco", "button": "🇺🇸 San Francisco", "landmark": "Golden Gate Bridge",
                   "text": ("Setting: a sea cliff at the edge of San Francisco Bay with tour boats and sailboats, the "
                            "Golden Gate Bridge in the distance.")},
            "G6": {"name": "Rio", "button": "🇧🇷 Rio", "landmark": "Christ the Redeemer statue",
                   "text": ("Setting: a granite sea cliff in Rio de Janeiro bay with tour boats, the Christ the Redeemer "
                            "statue on the far hill.")},
        },
        "geos_pasif": {"G1": "simge yapı yok (Arizona kanyon gölü)", "G2": "G4 Big Sur'a dönüştü (adsız Kaliforniya "
                       "falezi)", "G3": "simge yapı yok (Portekiz falezi)"},
    },
    "yagmur_bombasi": {
        "cameras": {"K4": ("Handheld footage filmed from the top floor of a waterfront building across the harbor, same "
                           "height, looking diagonally at the lake; slight hand shake,")},
        "camera_labels": {"K4": "limanın karşı yakasındaki binanın üst katı, aynı yükseklik, çapraz"},
        # K2 (yamaç terası) K3 rolü: simge yapı kadrajda
        "camera_text": {"K2": ("Handheld footage filmed from a hillside terrace above the lake town, high vantage, the "
                               "{landmark} in view; slight hand shake,")},
        "geos": {
            "G4": {"name": "Chicago", "button": "🇺🇸 Chicago", "landmark": "Willis Tower",
                   "text": "Setting: the Chicago lakefront with a harbor and boats, the Willis Tower on the skyline."},
            "G5": {"name": "Seattle", "button": "🇺🇸 Seattle", "landmark": "Space Needle",
                   "text": "Setting: the Lake Union waterfront in Seattle with houseboats, the Space Needle behind."},
            "G6": {"name": "Bavyera", "button": "🇩🇪 Bavyera", "landmark": "Neuschwanstein Castle",
                   "text": "Setting: a Bavarian lake town with small boats, Neuschwanstein Castle on the hill."},
        },
        "geos_pasif": {"G1": "simge yapı yok (Arizona göl kasabası)", "G2": "simge yapı yok (Ortabatı göl kasabası)",
                       "G3": "simge yapı yok (İtalyan gölü)"},
    },
    "lav_patlamasi": {
        "cameras": {"K3": ("Handheld footage filmed from a higher hillside terrace further back, over the whole town, "
                           "the volcano and the {landmark}; slight hand shake,")},
        "camera_labels": {"K3": "daha yüksek ve geride yamaç terası, bütün kasaba, volkan ve simge yapı"},
        "landmark_short": True,
        "geos": {
            "G1": {"name": "Hawaii (ABD)", "button": "🇺🇸 Hawaii (ABD)", "landmark": "Diamond Head crater",
                   "text": "Setting: a Hawaiian town of plantation houses, Diamond Head crater behind.",
                   "zorlama": "talimattaki örnek: Diamond Head arka planda (Oahu'da aktif volkan yok)"},
            "G5": {"name": "Washington (ABD)", "button": "🇺🇸 Washington (ABD)", "landmark": "peak of Mount Rainier",
                   "text": "Setting: a Washington town of wooden houses, snowy Mount Rainier behind.",
                   "zorlama": "Rainier da volkan: patlayan volkanla karışabilir (Onay'da kontrol)"},
            "G7": {"name": "Antigua Guatemala", "button": "🇬🇹 Antigua", "landmark": "Volcán de Agua cone",
                   "text": "Setting: Antigua Guatemala of colonial houses, Volcán de Agua behind."},
        },
        "geos_pasif": {"G2": "simge yapı yok (Meksika kasabası)", "G3": "simge yapı yok (Sicilya)",
                       "G4": "simge yapı yok (Güney Şili)", "G6": "simge yapı yok (Alaska)"},
    },
}


def _apply_v4(out: dict) -> dict:
    """10 Ara yaması: kameralar/coğrafyalar ekle, eski metinleri "*_pasif" altına (metniyle) taşı."""
    for mod, patch in _V4.items():
        m = out[mod]
        m["cameras_pasif"] = {k: {"text": m["cameras"].pop(k), "neden": why}
                              for k, why in patch.get("cameras_pasif", {}).items()}
        m["cameras_eski"] = {k: m["cameras"][k] for k in patch.get("camera_text", {})}
        m["cameras"].update(patch.get("camera_text", {}))
        m["cameras"].update(patch.get("cameras", {}))
        m["camera_labels"] = {**m["camera_labels"], **patch.get("camera_labels", {})}
        if patch.get("landmark_short"):
            m["landmark_short"] = True
        m["geos_eski"] = {g: dict(m["geos"][g]) for g in patch.get("geos", {}) if g in m["geos"]}
        m["geos"].update({g: dict(v) for g, v in patch.get("geos", {}).items()})
        m["geos_pasif"] = {g: {**m["geos"].pop(g), "neden": why} for g, why in patch.get("geos_pasif", {}).items()}
    return out





def _build_v2() -> dict:
    """MODES_V1 + _V2 (+ Aşama 6 _V3): değişen metinler yerinde, eklenenler sona, pasifler "mids_pasif"/"finals_pasif"
    altına (eski metniyle)."""
    import copy
    out = copy.deepcopy(MODES_V1)
    for mod, patch in [*_V2.items(), *_V3.items()]:
        m = out[mod]
        for group in ("mids", "finals"):
            pasif = patch.get(f"{group}_pasif", ())
            m[f"{group}_pasif"] = {**m.get(f"{group}_pasif", {}), **{k: m[group].pop(k) for k in pasif}}
            for k, v in patch.get(group, {}).items():
                m[group][k] = v
            m[group] = dict(sorted(m[group].items()))
        for k, v in patch.get("lights", {}).items():
            m["lights"][k] = v
        for k, v in patch.get("geos", {}).items():   # 9 Ara (2) Aşama 2: coğrafya ekleme/değişiklik
            m["geos"][k] = v
        for key in ("opening", "mod_ek", "confirm_desc", "patlama_satiri", "yasak_ciftler", "metin_surum",
                    "story_yasak_rx", "check"):
            if key in patch:
                m[key] = patch[key]
    return out


# ── 10 Ara (2) (Bahadır): küçük düzeltmeler (kamera/simge talimatının devamı). Metinler birebir verildiği gibi; çıkan
# coğrafya "geos_pasif" altında metniyle durur, değişenin eski hâli "geos_eski" altında. Coğrafya alanları:
#   "erupts": simge patlayan volkanın kendisi (MOD_EK "stays untouched" satırı yok, K3 "cameras_erupts" metni)
#   "landmark_line": coğrafyaya özel birebir simge satırı (Washington: Rainier patlamaz, St. Helens patlar)
_V5 = {
    "kum_firtinasi": {
        "geos": {
            "G8": {"name": "Dubai", "button": "🇦🇪 Dubai", "landmark": "Burj Khalifa",
                   "text": ("Setting: Dubai, low desert neighborhood of sand-colored villas and SUVs, with the Burj "
                            "Khalifa in the background.")},
        },
        "geos_pasif": {"G7": "10 Ara (2): G8 Dubai'ye dönüştü (Mexico City toz fırtınası için zorlama)"},
    },
    "lav_patlamasi": {
        "cameras_erupts": {"K3": ("Handheld footage filmed from a higher hillside terrace further back, over the whole "
                                  "town and the erupting volcano; slight hand shake,")},
        "geos": {
            "G1": {"name": "Hawaii (Big Island)", "button": "🇺🇸 Hawaii (ABD)", "landmark": "Kīlauea", "erupts": True,
                   "text": "Setting: a town of plantation houses below Kīlauea on Hawaii's Big Island."},
            "G5": {"name": "Washington (ABD)", "button": "🇺🇸 Washington (ABD)", "landmark": "peak of Mount Rainier",
                   "landmark_line": "Mount Rainier stands untouched far in the distance.",
                   "text": "Setting: a Washington town of wooden houses below the erupting Mount St. Helens."},
            # sınır için kısa simge satırı (patlayan Fuego + sağlam Agua eklenince 24 birleşimin 8'i sığıyordu)
            "G7": {"name": "Antigua Guatemala", "button": "🇬🇹 Antigua", "landmark": "Volcán de Agua cone",
                   "landmark_line": "Volcán de Agua stays untouched.",
                   "text": ("Setting: colonial Antigua Guatemala below the erupting Volcán de Fuego, Volcán de Agua "
                            "behind.")},
            "G8": {"name": "Napoli", "button": "🇮🇹 Napoli", "landmark": "Mount Vesuvius", "erupts": True,
                   "text": "Setting: Naples, with Mount Vesuvius erupting above the city."},
        },
    },
}


def _apply_v5(out: dict) -> dict:
    for mod, patch in _V5.items():
        m = out[mod]
        if patch.get("cameras_erupts"):
            m["cameras_erupts"] = dict(patch["cameras_erupts"])
        m["geos_eski"] = {**m.get("geos_eski", {}),
                          **{g: dict(m["geos"][g]) for g in patch.get("geos", {}) if g in m["geos"]}}
        m["geos"].update({g: dict(v) for g, v in patch.get("geos", {}).items()})
        m["geos_pasif"] = {**m.get("geos_pasif", {}),
                           **{g: {**m["geos"].pop(g), "neden": why} for g, why in patch.get("geos_pasif", {}).items()}}
    return out


YAGMUR_ACILIS_16ARA = ("In the very first frame a wall of torrential rain slams straight down onto the town and the water "
                       "explodes outward along the ground in every direction, flattening trees and sweeping across "
                       "the street.")
# ── 16 Ara 2026 (Bahadır, birleşik talimat): ilk saniyeden aksiyon, simge yakın ve büyük, kamera, yağmur bombası,
# lav pasif. Değişen metinlerin eski hâli "*_eski" / "*_pasif" altında durur (silinmez).
_V6 = {
    "falez": {
        # Aşama 2a: açılış fiili kapısı ("starts to lean" yavaş başlangıç kökü); yalnız fiil değişti
        "opening": ("From the first frame a huge slab of the canyon wall above a lake cracks loose and is already "
                    "leaning out over the water; twelve tourist boats, each carrying eight people, float right below "
                    "it."),
        "cameras_pasif": {"K3": "16 Ara (4b): uzak geniş kamera (insanlar ve simge küçük)"},
    },
    "kum_firtinasi": {"cameras_pasif": {"K4": "16 Ara (4b): uzak geniş kamera (bütün kasaba)"}},
    "nehir_kopru": {"cameras_pasif": {"K2": "16 Ara (4b): uzak yamaç terası (bütün kasaba)"}},
    "dolu": {"cameras_pasif": {"K4": "16 Ara (4b): uzak geniş kamera (bütün cadde, geride)"}},
    "lav_patlamasi": {"cameras_pasif": {"K3": "16 Ara (4b): uzak geniş kamera (bütün kasaba)"}},
    "yagmur_bombasi": {
        "cameras_pasif": {"K2": "16 Ara (4b): uzak yamaç terası (bütün göl kasabası)"},
        # Aşama 8: açılış birebir (Bahadır) + somut kaçış hedefli insan cümlesi
        "opening": (YAGMUR_ACILIS_16ARA + " Eight people sprint into the building across the street."),
        "mids": {"M3": "A large tree snaps and falls across the waterfront street as four people run into the hotel."},
        # column/funnel/spinning/rotating/vortex/twister tüm metinde yasak: eski olumsuz kalıp ("no funnel, ...
        # nothing spinning") çıktı; açılış zaten yağmurun dimdik düşüp yerde yayıldığını söylüyor (sınır 230)
        "mod_ek": PATLAMA_YASAGI,
        "metin_surum": "v4",
        "check": ("⚠️ Kontrol: ilk karede sağanak duvarı kasabaya dimdik çarpıp su yerde her yöne yayılıyor mu, "
                  "ağaçlar yatıyor mu, sekiz kişi karşıdaki binaya koşuyor mu, dönen bir şey yok mu, kamera sabit mi?"),
        "confirm_desc": ("İlk karede sağanak duvarı kasabaya dimdik çarpar, su yerde her yöne yayılır, ağaçları yatırıp "
                         "caddeyi süpürür; sahildeki sekiz kişi karşıdaki binaya koşar. Ortada rüzgâr patlaması göl "
                         "kenarı parkını geçip ağaçları yatırır, sekiz kişi otel lobisine koşar (M1) ya da büyük bir "
                         "ağaç kırılıp sahil caddesine devrilir, dört kişi otele koşar (M3). Finalde yağmur duvarı sahil "
                         "caddesine çarpar, göl kenarı kafenin çatısını koparır (F1) ya da rüzgâr patlaması iskeledeki "
                         "tekneleri kaldırıp iskelenin üstüne atar (F3). Sütun, huni, dönme yok."),
    },
}
# Aşama 8 (16 Ara): yağmur bombası metninde (tüm prompt) yasak kelimeler
YAGMUR_YASAK_RX = re.compile(r"\b(?:columns?|funnels?|spinning|rotating|vortex(?:es)?|vortices|twisters?)\b", re.I)
# Aşama 7b (16 Ara): menüden çıkan yeni kategori modları (kod ve metin duruyor, üretilmez)
MODES_PASIF = {"lav_patlamasi": "16 Ara (7b): lav patlaması v2 menüden çıktı; volkan bombası Hat 1'e geçti",
               # 16 Ara ek (2), Bahadır: kategori bırakıldı (kod, metinler ve K5 duruyor; üretilmez, menüde yok)
               "kum_firtinasi": "16 Ara ek (2): kum fırtınası kategorisi bırakıldı, menüden çıktı",
               # 16 Ara (4), Bahadır: 3 başarısız testten sonra bırakıldı (kod, metinler ve v5 duruyor; üretilmez)
               "yagmur_bombasi": "16 Ara (4): yağmur bombası 3 başarısız testten sonra bırakıldı, menüden çıktı",
               # 17 Ara, Bahadır (madde 3): yerini 🆕 Hat 2 yeşil supercell dolu aldı (kod ve metinler duruyor)
               "dolu": "17 Ara: eski 🧊 Dev dolu fırtınası menüden çıktı; yerini Hat 2 yeşil supercell aldı"}


def _close_text(text: str) -> str:
    """Aşama 3b: simge için uzak mesafe ifadesi yerine yakın ifade."""
    return text.replace(" in the distance", " right behind").replace(" on the far hill", " on the hill right behind")


def _apply_v6(out: dict) -> dict:
    for mod, patch in _V6.items():
        m = out[mod]
        if "opening" in patch:
            m["opening_eski"] = m["opening"]
            m["opening"] = patch["opening"]
        for k, why in patch.get("cameras_pasif", {}).items():
            m.setdefault("cameras_pasif", {})[k] = {"text": m["cameras"].pop(k), "neden": why}
        for group in ("mids", "finals"):
            for k, v in patch.get(group, {}).items():
                m.setdefault(f"{group}_eski_16ara", {})[k] = m[group][k]
                m[group][k] = v
        for key in ("mod_ek", "metin_surum", "check", "confirm_desc"):
            if key in patch:
                m[f"{key}_eski_16ara"] = m.get(key)
                m[key] = patch[key]
    for mod, m in out.items():   # 3b: simge yakın ve büyük (uzak ifadeler ve coğrafyaya özel uzak satır yok)
        for g, v in m["geos"].items():
            new = _close_text(v["text"])
            if new != v["text"]:
                v["eski_16ara"] = v["text"]
                v["text"] = new
            if v.get("landmark_line"):
                v["landmark_line_eski"] = v.pop("landmark_line")
    return out


# ── 16 Ara 2026 ek talimat (Bahadır): iki kameralı modlara 3. YAKIN, YÜKSEK, SABİT kamera. Mevcut ikisinden farklı
# konum; simge yakın ve büyük (3b). Böylece "re-roll o anki kamerayı eler" ile "son üretimin kamerası elenir" birlikte
# tutar (core.kamera_simge.camera_pool). Yalnız ekleme: mevcut kamera metinleri değişmez.
_V7_CAMERAS = {
    # Bu modlarda sabit kamera cümlesi MOD_EK'te ("the camera keeps the same height and position from the first to the
    # last frame"); "never pans, turns or follows" eki 230 kelime sınırına sığmadığı için kamera cümlesine eklenmedi.
    "kum_firtinasi": {"K5": (
        "Handheld footage filmed from a third-floor balcony directly across the street from the action, looking "
        "slightly down, the balcony railing at the bottom; slight hand shake,",
        "karşıdaki binanın üçüncü kat balkonu, yakın, hafif aşağı bakış, korkuluk altta")},
    "nehir_kopru": {"K5": (
        "Handheld footage filmed from the flat rooftop of the riverside building right beside the bridge, looking "
        "diagonally along the bridge; slight hand shake,",
        "köprünün hemen yanındaki nehir kenarı binanın düz çatısı, yakın, köprü boyunca çapraz")},
    "dolu": {"K5": (
        "Handheld footage filmed from the flat rooftop of the corner building right beside the action, looking "
        "diagonally along the street, the {landmark} large behind it; slight hand shake,",
        "olayın hemen yanındaki köşe binanın düz çatısı, yakın, cadde boyunca çapraz, simge arkada büyük")},
    "falez": {"K4": (
        "Handheld footage filmed from a lookout on the cliff top right beside the slab, looking down at the boats; "
        "slight hand shake,",
        "kopan dilimin hemen yanındaki falez tepesi seyir noktası, yakın, teknelere aşağı bakış")},
}


def _apply_v7(out: dict) -> dict:
    for mod, cams in _V7_CAMERAS.items():
        m = out[mod]
        for k, (text, lab) in cams.items():
            assert k not in m["cameras"] and k not in m.get("cameras_pasif", {})
            m["cameras"][k] = text
            m["camera_labels"] = {**m["camera_labels"], k: lab}
    return out


# ── 16 Ara 2026 (2) (Bahadır, 🆕 modları düzeltmesi), yalnız aktif 4 mod (kum ve lav pasif, aynen):
# (1) Simge yakın ve büyük: kamera_simge.LANDMARK_LINE_YAKIN; setting'de simge için "behind"/"right behind"/"on the
#     skyline" kalktı. Sığma için stil ekindeki TEKRAR birleştirildi: ORTAK_EK'teki "the camera stays fixed, never pans,
#     turns or follows" ile PATLAMA_YASAGI'ndaki "the camera keeps the same height and position from the first to the
#     last frame" aynı kısıt -> ORTAK_EK_V8'de tek cümle ("... fixed at the same height and position throughout, never
#     pans, turns or follows"); patlama satırında yalnız yasak kalır (PATLAMA_YASAGI_V8). Kısıt kaldırılmadı.
# (2) Nehir: insanlar köprüden inmez (kıyı caddesinde kameraya koşar), final yalnız köprü çöküşü (F1); F2 (ev) ortaya M3.
# (6) İlk karede temas: açılışta somut temas fiili + kameraya yakın büyük hedef (core.acilis_kapisi.contact_issues).
#     Yağmur bombası açılışı ("slams straight down") kapıdan geçti, birebir kaldı.
ORTAK_EK_V8 = ("the camera stays fixed at the same height and position throughout, never pans, turns or follows; one "
               "continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary "
               "civilians in everyday clothes, natural light, never CGI. Everything moves in real time, never in slow "
               "motion, people run at full speed. No readable signs, text or flags.")
PATLAMA_YASAGI_V8 = "No explosions, no fireballs, no giant splashes."
NEHIR_ACILIS_V8 = ("From the first frame the swollen brown river is already slamming into the riverside street, shoving "
                   "parked cars against the storefronts, while eight people sprint along the riverside street toward "
                   "the camera, away from the water.")
_V8 = {
    "nehir_kopru": {
        "opening": NEHIR_ACILIS_V8,
        "mids": {"M3": "The foundation of a riverside house gives way and the current carries the house downstream."},
        "finals_pasif": {"F2": "16 Ara (2): final her zaman köprü çöküşü; ev temeli ortaya M3 olarak geçti"},
        "mod_ek": "The water spills sideways, never shooting up in a tall column. " + PATLAMA_YASAGI_V8,
        "geos": {"G5": "Setting: a St. Louis riverside street with a steel road bridge and the Gateway Arch.",
                 "G7": "Setting: riverside Pisa with a stone arch bridge and the Leaning Tower of Pisa."},
        "confirm_desc": ("İlk karede kabarmış kahverengi nehir kıyı caddesine çarpar, park halindeki arabaları vitrinlere "
                         "iter; sekiz kişi kıyı caddesi boyunca sudan uzaklaşarak kameraya koşar (köprüde kimse yok). "
                         "Ortada dev ağaç gövdesi köprü korkuluğunu koparır (M1), nehir kıyı caddesine taşar, arabalar "
                         "akıntıyla yüzmeye başlar (M2) ya da kıyıdaki evin temeli çöker, akıntı evi aşağı taşır (M3). "
                         "Finalde her zaman köprünün orta açıklığı sarkar, bükülür ve kopup nehre gider, kahverengi "
                         "akıntı kırık köprünün üstünden akar (F1). Su yana akar, yükseğe fışkırmaz. F2 (ev) ortaya "
                         "taşındı."),
        "check": ("⚠️ Kontrol: ilk karede nehir kıyı caddesine çarpıp arabaları itiyor mu, sekiz kişi caddede kameraya "
                  "koşuyor mu (köprüde insan yok), finalde köprü çöküyor mu, simge yakın ve büyük mü, kamera sabit mi?"),
    },
    "dolu": {
        "opening": ("From the first frame a dense curtain of golf-ball-sized hail is already slamming into the roofs and "
                    "hoods of the parked cars right below the camera, bouncing high off the asphalt; six people sprint "
                    "for cover holding bags over their heads."),
        "mod_ek": PATLAMA_YASAGI_V8,
        "camera_text": {"K5": ("Handheld footage filmed from the flat rooftop of the corner building right beside the "
                               "action, looking diagonally along the street; slight hand shake,")},
        "geos": {"G5": "Setting: a Dallas street of low brick shops, wide street, pickup trucks and Reunion Tower.",
                 "G6": "Setting: a Colorado Springs street of brick buildings and pickup trucks below snowy Pikes Peak.",
                 "G7": ("Setting: a Chicago street of brick buildings under elevated train tracks and yellow cabs, at the "
                        "foot of the Willis Tower."),
                 "G8": ("Setting: a Barcelona street of stone buildings with iron balconies and small cars, beside the "
                        "Sagrada Família.")},
        "confirm_open": ("İlk karede golf topu büyüklüğünde yoğun bir dolu perdesi kameranın hemen altındaki park "
                         "halindeki arabaların tavan ve kaputlarına çarpar, asfalttan yükseğe sıçrar; altı kişi "
                         "başlarının üstünde çantalarla sığınacak yere koşar."),
    },
    "falez": {
        "opening": ("From the first frame a huge slab of the canyon wall above a lake cracks loose and is already "
                    "leaning out over the water, falling rocks smashing onto the canopy of the nearest of twelve "
                    "tourist boats, each carrying eight people, floating right below it."),
        "mod_ek": "Falling rock raises only brown dust, never fire. " + PATLAMA_YASAGI_V8,
        "geos": {"G4": "Setting: a Big Sur sea cliff above a cove with kayaks and small tour boats, beside Bixby Bridge.",
                 "G5": ("Setting: a sea cliff at the edge of San Francisco Bay with tour boats and sailboats, beside the "
                        "Golden Gate Bridge."),
                 "G6": ("Setting: a granite sea cliff in Rio de Janeiro bay with tour boats, the Christ the Redeemer "
                        "statue on the hill above.")},
        "confirm_open": ("İlk karede gölün üstündeki kanyon duvarından dev bir kaya dilimi kopar, suya doğru eğilmiş "
                         "durur; düşen kayalar hemen altında yüzen, her birinde sekiz kişi olan on iki tur teknesinden "
                         "en yakınının tentesine çarpar."),
    },
    "yagmur_bombasi": {
        "mod_ek": PATLAMA_YASAGI_V8,
        "geos": {"G4": "Setting: the Chicago lakefront with a harbor and boats, at the foot of the Willis Tower.",
                 "G5": "Setting: the Lake Union waterfront in Seattle with houseboats, beside the Space Needle."},
    },
}


def _apply_v8(out: dict) -> dict:
    for mod, patch in _V8.items():
        m = out[mod]
        m["ortak_ek"] = ORTAK_EK_V8
        m["patlama_satiri"] = PATLAMA_YASAGI_V8
        m["mod_ek_eski_16ara2"] = m.get("mod_ek")
        m["mod_ek"] = patch["mod_ek"]
        if "opening" in patch:
            m["opening_eski_16ara2"] = m["opening"]
            m["opening"] = patch["opening"]
        for k, v in patch.get("mids", {}).items():
            assert k not in m["mids"]
            m["mids"][k] = v
        for k, why in patch.get("finals_pasif", {}).items():
            m.setdefault("finals_pasif", {})[k] = m["finals"].pop(k)
            m.setdefault("finals_pasif_neden", {})[k] = why
        for k, v in patch.get("camera_text", {}).items():
            m.setdefault("cameras_eski_16ara2", {})[k] = m["cameras"][k]
            m["cameras"][k] = v
        for g, text in patch.get("geos", {}).items():
            m["geos"][g]["eski_16ara2"] = m["geos"][g]["text"]
            m["geos"][g]["text"] = text
        if "confirm_desc" in patch:
            m["confirm_desc_eski_16ara2"] = m["confirm_desc"]
            m["confirm_desc"] = patch["confirm_desc"]
        if "confirm_open" in patch:   # yalnız açılış cümlesi değişti
            first, rest = m["confirm_desc"].split(". Ortada", 1)
            m["confirm_desc_eski_16ara2"] = m["confirm_desc"]
            m["confirm_desc"] = patch["confirm_open"].rstrip(".") + ". Ortada" + rest
        if "check" in patch:
            m["check_eski_16ara2"] = m["check"]
            m["check"] = patch["check"]
    return out


# ── 16 Ara 2026 (3) (Bahadır, test turu düzeltmeleri) ─────────────────────────────────────────────────────────────
# (2) St. Louis (Gateway Arch) bütün modlarda pasif: Seedance Arch'ı çizmiyor (16 Ara köprü testinde dikilitaş çizdi).
# (4) 🌧 yağmur bombası: yağmur duvarı görünmedi, gölden yola dalga gibi su yayıldı, final zayıf, kamera 9. sn'den sonra
#     yukarı kayıp yakınlaştı. Açılış Bahadır'ın metni ("explodes" yok); verdiği açılış eskisinin TAMAMININ yerine geçer,
#     ilk karede insan kalır ("so dense the far shore disappears" çıktı, sonu "as people sprint for cover across the
#     street", insanlar rakamla: "eight people", Bahadır kararı). Göl cümlesi hikâyede (açılışın sonunda). F3 güçlendi. Kamera cümlesine "never tilts,
#     pans or zooms" eklendi. Sınır (230/1400) için YALNIZ stil ekindeki tekrarlar birleşti, kısıt kalkmadı:
#       (a) göl cümlesinin stil ekindeki kopyası (hikâyede aynen var),
#       (b) ORTAK_EK_V8'in kamera kısmı ("the camera stays fixed at the same height and position throughout, never
#           pans, turns or follows; one continuous shot, no zoom, no cuts") yeni kamera cümlesiyle aynı kısıt: "pans"
#           ve "no zoom" kamera cümlesinde; "the frame stays the same from first to last second" sabit konumu ve
#           dönmeme/takip etmemeyi (turns, follows) söylüyor; "one continuous shot" = "no cuts" (baraj emsali). Kalan:
#           "no cuts, no person or face close to the camera.",
#       (c) "natural light": ışık ayrı cümlede ("Dark storm light." / "Late afternoon storm light."), Bahadır kararı.
#     Setting'deki simge adı kalır (10 Ara kuralı: simge setting cümlesinde de geçer).
#     Eski hâller "*_eski_16ara3" altında.
YAGMUR_ACILIS_16ARA3 = ("In the very first frame a solid grey wall of torrential rain pours straight down from the black "
                        "cloud base onto the town, and where it hits the ground a white sheet of wind-driven spray "
                        "blasts outward across the street, bending trees flat as eight people sprint for cover across "
                        "the street.")
YAGMUR_GOL_16ARA3 = "The rain falls from the sky; the lake stays below its banks, no wave comes out of the lake."
# Talimattaki F3 ("The blast of wind rips the moored boats off their lines and slams them one after another onto the
# pier.") sınırda çok az birleşime sığıyordu; Bahadır'ın kısalttığı hâli (anlam aynı):
YAGMUR_F3_16ARA3 = "The wind blast rips the moored boats loose and slams them onto the pier."
YAGMUR_KAMERA_16ARA3 = "the camera never tilts, pans or zooms, the frame stays the same from first to last second"
YAGMUR_ORTAK_EK_16ARA3 = ("no cuts, no person or face close to the camera. All people are ordinary civilians in everyday "
                          "clothes, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable "
                          "signs, text or flags.")
# Bahadır'ın birebir yazdırdığı rüzgâr ifadeleri: "blast" patlama değil (hikâye patlama kapısı bu iki ifadeyi saymaz)
YAGMUR_BLAST_ISTISNA = ("spray blasts outward across the street", "The wind blast rips the moored boats")
ST_LOUIS_PASIF = "16 Ara (3): Seedance Gateway Arch'ı çizmiyor (köprü testinde yerine dikilitaş çizdi)"


def _apply_16ara3(out: dict) -> dict:
    m = out["nehir_kopru"]
    m["geos_pasif"] = {**m.get("geos_pasif", {}), "G5": {**m["geos"].pop("G5"), "neden": ST_LOUIS_PASIF}}
    # "en az 3 coğrafya, en az yarısı ABD" kuralı (10 Ara) için yerine Chicago (Bahadır kararı): Willis Tower Chicago
    # Nehri kıyısında, açılır köprüler orada
    m["geos"]["G9"] = {"name": "Chicago", "button": "🇺🇸 Chicago", "landmark": "Willis Tower",
                       "text": "Setting: a Chicago riverside street with a steel bascule bridge and the Willis Tower."}
    m = out["yagmur_bombasi"]
    m["opening_eski_16ara3"] = m["opening"]
    m["opening"] = f"{YAGMUR_ACILIS_16ARA3} {YAGMUR_GOL_16ARA3}"
    m["finals_eski_16ara3"] = {"F3": m["finals"]["F3"]}
    m["finals"]["F3"] = YAGMUR_F3_16ARA3
    m["cameras_eski_16ara3"] = dict(m["cameras"])
    for k, v in m["cameras"].items():   # "...; slight hand shake," / "...below;" -> kamera kısıtı aynı cümlede
        m["cameras"][k] = f"{v.rstrip(',;')}{v[-1]} {YAGMUR_KAMERA_16ARA3};"
    m["ortak_ek_eski_16ara3"] = m["ortak_ek"]
    m["ortak_ek"] = YAGMUR_ORTAK_EK_16ARA3
    m["metin_surum_eski_16ara3"] = m.get("metin_surum")
    m["metin_surum"] = "v5"
    m["check_eski_16ara3"] = m["check"]
    m["check"] = ("⚠️ Kontrol: ilk karede gri yağmur duvarı kara bulut tabanından kasabaya dimdik iniyor mu, yere çarptığı "
                  "yerde beyaz su zerresi caddeye yayılıp ağaçları yatırıyor mu, insanlar sığınağa koşuyor mu, göl "
                  "kıyısını aşmıyor mu (gölden dalga yok), finalde tekneler iskeleye çarpıyor mu, kamera hiç oynamıyor mu?")
    m["confirm_desc_eski_16ara3"] = m["confirm_desc"]
    m["confirm_desc"] = ("İlk karede kara bulut tabanından gri, katı bir sağanak duvarı kasabaya dimdik iner; yere çarptığı "
                         "yerde rüzgârın sürdüğü beyaz su zerresi caddeye yayılır, ağaçları yatırır, insanlar sığınağa "
                         "koşar. Yağmur gökten düşer, göl kıyısını aşmaz, gölden dalga çıkmaz. Ortada rüzgâr patlaması "
                         "göl kenarı parkını geçip ağaçları yatırır, sekiz kişi otel lobisine koşar (M1) ya da büyük bir "
                         "ağaç kırılıp sahil caddesine devrilir, dört kişi otele koşar (M3). Finalde yağmur duvarı sahil "
                         "caddesine çarpar, göl kenarı kafenin çatısını koparır (F1) ya da rüzgâr bağlı tekneleri "
                         "halatlarından koparıp art arda iskeleye çarpar (F3). Kamera hiç eğilmez, dönmez, yakınlaşmaz.")
    return out


MODES = _apply_16ara3(_apply_v8(_apply_v7(_apply_v6(_apply_v5(_apply_v4(_build_v2()))))))

# ── 17 Ara 2026 (Bahadır): simge kuralı (core/hat1.py 17 Ara bölümü) + köprü açılışı + eski dev dolu pasif ─────────
# (4) 🌉 KÖPRÜ: 16 Ara Washington paylaşımı (geçme %40, ilk saniyeler sakin). İlk cümle talimattan BİREBİR; insanlar uzakta
#     yürümesin: kameranın hemen altında nehirden uzağa tam hızla koşarlar. Orta (köprü korkuluğu/taşma/ev) ve final (köprü
#     kopma anı) AYNEN.
# Simge: Washington (Mount Rainier, doğal) -> Washington DC (Potomac üstünde taş köprü, Washington Monument); Bavyera
# (şato, şehir merkezi değil) -> Paris (Seine üstünde taş köprü, Eiffel). Köprünün kendisi simge olamaz (köprü kopuyor):
# Tower Bridge / Golden Gate seçilmedi. Falez: Big Sur (Bixby Bridge, şehir değil) pasif; Rio istisna cümlesiyle.
NEHIR_ACILIS_17ARA = ("In the very first frame a giant wall of brown floodwater slams into the bridge piers, shaking the "
                      "whole span, and the water bursts over the riverside street toward the camera. Six people sprint at "
                      "full speed right below the camera away from the river.")
SIMGE_RIO_SATIRI = ("The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and "
                    "clearly recognizable, untouched.")
_V17 = {
    "nehir_kopru": {
        "geos": {
            # simge adı simge satırında (yakın kalıp) geçiyor; setting'de tekrar edilmez (sınır)
            "G10": {"name": "Washington DC", "button": "🇺🇸 Washington DC", "landmark": "Washington Monument",
                    "text": "Setting: a Washington DC riverside street with a stone arch bridge over the Potomac."},
            "G11": {"name": "Paris", "button": "🇫🇷 Paris", "landmark": "Eiffel Tower",
                    "text": "Setting: a Paris riverside street with a stone arch bridge over the Seine."},
        },
        "geos_pasif": {"G6": "17 Ara simge kuralı: doğal simge (Mount Rainier); yerine G10 Washington DC",
                       "G8": "17 Ara simge kuralı: şato şehir merkezinde değil (Neuschwanstein); yerine G11 Paris"},
    },
    "falez": {
        "geos": {
            "G7": {"name": "Rio", "button": "🇧🇷 Rio", "landmark": "Christ the Redeemer statue",
                   "landmark_line": SIMGE_RIO_SATIRI,
                   "text": ("Setting: a granite sea cliff in Rio de Janeiro bay with tour boats, below the Christ the "
                            "Redeemer statue.")},
        },
        "geos_pasif": {"G4": "17 Ara simge kuralı: şehir merkezinde değil (Bixby Bridge, Big Sur kıyısı)",
                       "G6": "17 Ara: Rio istisna cümlesi ('on the hill above' yerine dağın tepesinde); yerine G7"},
    },
}
NEHIR_ORTAK_EK_17ARA = (ORTAK_EK_V8.replace("never in slow motion, people run at full speed.", "never in slow motion.")
                        # 17 Ara (2): "one continuous shot" ile "no cuts" aynı kısıt (16 Ara heli/baraj emsali); 72/72 sığar
                        .replace("; one continuous shot, no zoom, no cuts", "; no zoom, no cuts"))
assert NEHIR_ORTAK_EK_17ARA.count("no zoom, no cuts") == 1 and "one continuous shot" not in NEHIR_ORTAK_EK_17ARA
assert NEHIR_ORTAK_EK_17ARA != ORTAK_EK_V8
NEHIR_CONFIRM_OPEN_17ARA = ("İlk karede dev bir kahverengi taşkın suyu duvarı köprü ayaklarına çarpar, bütün açıklığı "
                            "sarsar, su kıyı caddesinin üstünden kameraya doğru taşar; altı kişi kameranın hemen altında "
                            "nehirden uzağa tam hızla koşar.")


def _apply_17ara(out: dict) -> dict:
    for mod, patch in _V17.items():
        m = out[mod]
        for g, v in patch["geos"].items():
            assert g not in m["geos"] and g not in m.get("geos_pasif", {}), (mod, g)
            m["geos"][g] = dict(v)
        m["geos_pasif"] = {**m.get("geos_pasif", {}),
                           **{g: {**m["geos"].pop(g), "neden": why} for g, why in patch["geos_pasif"].items()}}
    m = out["nehir_kopru"]
    m["opening_eski_17ara"] = m["opening"]
    m["opening"] = NEHIR_ACILIS_17ARA
    # Sınır (230/1400): açılış +13 kelime. Yalnız tekrar birleşti: açılıştaki "Six people sprint at full speed" ile
    # ortak ekteki "people run at full speed" aynı kısıt -> ortak ekten çıktı (yalnız bu modda)
    # Pisa (G7): simge adı setting'de ve simge satırında iki kez -> setting'den çıktı (G10/G11 gibi); eski metin saklı
    g7 = m["geos"]["G7"]
    g7["text_eski_17ara"] = g7["text"]
    assert g7["text"] == "Setting: riverside Pisa with a stone arch bridge and the Leaning Tower of Pisa."
    g7["text"] = "Setting: riverside Pisa with a stone arch bridge over the Arno."
    m["ortak_ek_eski_17ara"] = m["ortak_ek"]
    m["ortak_ek"] = NEHIR_ORTAK_EK_17ARA
    first, rest = m["confirm_desc"].split(". Ortada", 1)
    m["confirm_desc_eski_17ara"] = m["confirm_desc"]
    m["confirm_desc"] = NEHIR_CONFIRM_OPEN_17ARA.rstrip(".") + ". Ortada" + rest
    m["check_eski_17ara"] = m["check"]
    m["check"] = ("⚠️ Kontrol: ilk karede kahverengi su duvarı köprü ayaklarına çarpıp açıklığı sarsıyor mu, su kıyı "
                  "caddesinden kameraya taşıyor mu, altı kişi kameranın hemen altında nehirden uzağa koşuyor mu (uzakta "
                  "yürüyen yok), finalde köprü kopuyor mu, simge yakın ve büyük mü, kamera sabit mi?")
    return out


MODES = _apply_17ara(MODES)


# ── 17 Ara 2026 gece (Bahadır) ────────────────────────────────────────────────────────────────────────────────────
# (1) GÖZ HİZASI KAMERALAR: core.kamera_simge.EYE_MODES (köprü G1/G2, falez G4). Kamera listesine eklenir; stil eki
#     modun ilk yüksek kamerasıyla kurulur, kamera cümlesi (kamera metni + ortak ekin kamera kısmı) göz hizası cümlesiyle
#     değişir (ks.eye_apply). Yüksek kameraların hepsi aynen.
# (3) FALEZ ÇELİŞKİSİ: hikâye "canyon wall above a lake" diyordu, aktif iki coğrafya (San Francisco, Rio) deniz falezi.
#     Hikâye coğrafyanın suyuna göre: göl ("su": "göl", yalnız pasif G1 Arizona) eski metin aynen; deniz coğrafyalarında
#     "sea cliff above the ocean" ve "the ocean". Dalga ve tekne cümlelerinde gölü söyleyen başka ifade yok ("the water",
#     "the small beach"); kontrol testte (deniz coğrafyasında "lake" geçmez).
FALEZ_DENIZ_17ARA_GECE = (("the canyon wall above a lake", "the sea cliff above the ocean"),
                          ("plunges into the lake", "plunges into the ocean"))


def _apply_17ara_gece(out: dict) -> dict:
    import core.kamera_simge as ks
    for mod, m in out.items():
        cams = ks.eye_cams(f"yeni:{mod}")
        if not cams:
            continue
        m["eye_base"] = next(iter(m["cameras"]))
        for k in cams:
            assert k not in m["cameras"], (mod, k)
            m["cameras"][k] = ks.eye_sentence(f"yeni:{mod}", k)
            m["camera_labels"][k] = ks.EYE_ROLES[k].strip("()")
    f = out["falez"]
    for g in list(f["geos"].values()) + list(f.get("geos_pasif", {}).values()):
        g["su"] = "göl" if "lake" in g["text"] else "deniz"
    f["su_variants"] = {"deniz": FALEZ_DENIZ_17ARA_GECE}
    for old, _ in FALEZ_DENIZ_17ARA_GECE:
        assert (old in f["opening"]) or any(old in v for v in f["mids"].values()), old
    return out


MODES = _apply_17ara_gece(MODES)


# ── 17 Ara 2026 TOPLU DÜZELTME (Bahadır) ────────────────────────────────────────────────────────────────────────
# (4) 🪨 FALEZ (17 Ara SF tekne güvertesi testi 6,5: ilk 2 sn sakin, dilim toz kayması gibi indi, 12 tekne klon gibi):
#     açılış ilk cümlesi talimattan BİREBİR; "twelve tourist boats, each carrying eight people" yerine talimattaki beş
#     farklı tekne cümlesi BİREBİR (ayrı cümle; eski açılışın "falling rocks smashing onto the canopy" kısmı çıktı, M2
#     aynı anı söylüyor). Stil ekinde "no giant splashes" -> "the splash and wave look like real water, never spiky".
#     Coğrafya: Avustralya Twelve Apostles (deniz) + ABD Lake Powell (göl; 9 Ara hitinin coğrafyası, doğal manzara simge
#     sayılır, istisna: simge satırı yok, falez kendisi). Golden Gate, tekne güvertesi kamerası (K2) ve F1 aynen.
#     Sığma (madde 6): yalnız orta/final kısaldı (FALEZ_KISA_17ARA).
# (1b) 🌉 KÖPRÜ: kara sahnesinde araç (açılışta su kıyı caddesinin park halindeki arabalarının üstünden taşar).
# (5) 🌉 KÖPRÜ: Köln (Ren taşkını, Cologne Cathedral).
FALEZ_ACILIS_17ARA_TOPLU = ("In the very first frame a huge slab of the cliff is already breaking off and falling toward "
                            "the water, a solid mass of rock, dust pouring from the crack. Five different boats spread "
                            "across the water — a tour boat, a ferry, sailboats and a motorboat — with people on their "
                            "decks.")
FALEZ_STIL_ESKI = "no giant splashes"
FALEZ_STIL_YENI = "the splash and wave look like real water, never spiky"
FALEZ_KISA_17ARA = {   # sığma: orta/final (gerekirse); anahtar -> (eski, yeni)
    # San Francisco / Rio yüksek kameralarda 233-237 kelimeydi; F1 (dalga tekneleri savurur) talimat gereği aynen
    "M1": ("The slab plunges into the lake and a wall of water surges out toward the boats.",
           "The slab plunges in and water surges toward the boats."),
    "M2": ("Falling rocks smash the bow of the nearest tour boat and it starts to take on water.",
           "Falling rocks smash the nearest boat's bow."),
    "F2": ("The wave sweeps over the small beach below and drags umbrellas and kayaks into the water.",
           "The wave drags kayaks off the small beach below."),
}
FALEZ_GEOS_17ARA_TOPLU = {
    "G8": {"name": "Twelve Apostles", "button": "🇦🇺 Twelve Apostles", "landmark": "Twelve Apostles",
           "landmark_line": "",
           "text": ("Setting: the limestone sea stacks of the Twelve Apostles on the Great Ocean Road, close and "
                    "large."), "su": "deniz", "simge_dogal": True,
           "simge_neden": "talimat: Twelve Apostles onaylı listede (madde 5); setting 'close and large' diyor"},
    "G9": {"name": "Lake Powell (9 Ara hit)", "button": "🇺🇸 Lake Powell", "landmark": "Lake Powell",
           "landmark_line": "",
           "text": "Setting: the red sandstone canyon walls of Lake Powell, Arizona, close and large.",   # simge kuralı (16 Ara 3b)
           "su": "göl", "simge_dogal": True,
           "simge_neden": "talimat: 9 Ara hitinin coğrafyası; doğal manzara burada simge sayılır (istisna)"},
}
NEHIR_M1_ESKI_17ARA_TOPLU = ("A huge floating tree trunk smashes into the bridge railing and tears a whole section of it "
                             "into the river.")
NEHIR_M1_17ARA_TOPLU = "A huge floating tree trunk smashes the bridge railing and tears a section into the river."
NEHIR_ACILIS_ARAC_17ARA = ("the water bursts over the riverside street toward the camera",
                           "the water bursts over the riverside street and its parked cars toward the camera")
NEHIR_GEOS_17ARA_TOPLU = {
    "G12": {"name": "Köln", "button": "🇩🇪 Köln", "landmark": "Cologne Cathedral",
            "text": "Setting: a Cologne riverside street with a steel arch bridge over the Rhine."},
}


def _apply_17ara_toplu(out: dict) -> dict:
    f = out["falez"]
    f["opening_eski_17ara_toplu"] = f["opening"]
    f["opening"] = FALEZ_ACILIS_17ARA_TOPLU
    for key in ("mod_ek", "patlama_satiri"):
        assert f[key].count(FALEZ_STIL_ESKI) == 1, key
        f[f"{key}_eski_17ara_toplu"] = f[key]
        f[key] = f[key].replace("no fireballs, " + FALEZ_STIL_ESKI, "no fireballs; " + FALEZ_STIL_YENI)
    for k, (old, new) in FALEZ_KISA_17ARA.items():
        pool = f["mids"] if k in f["mids"] else f["finals"]
        assert pool[k] == old, k
        pool[k] = new
    f["kisa_eski_17ara_toplu"] = {k: v[0] for k, v in FALEZ_KISA_17ARA.items()}
    for g, v in FALEZ_GEOS_17ARA_TOPLU.items():
        assert g not in f["geos"] and g not in f.get("geos_pasif", {}), g
        f["geos"][g] = dict(v)
    f["confirm_desc_eski_17ara_toplu"] = f["confirm_desc"]
    f["confirm_desc"] = (f["confirm_desc"].replace("insan dolu on iki tur teknesi", "güvertelerinde insanlar olan beş "
                                                   "farklı tekne (tur teknesi, feribot, yelkenliler, sürat teknesi)"))
    f["check_eski_17ara_toplu"] = f["check"]
    f["check"] = ("⚠️ Kontrol: ilk karede dev kaya dilimi kopmuş, katı kaya kütlesi olarak suya düşüyor mu (toz kayması "
                  "değil), suda beş farklı tekne var mı (klon değil), dalga gerçek su gibi mi (sivri değil), dalga "
                  "tekneleri savuruyor mu, kamera sabit mi?")
    n = out["nehir_kopru"]
    assert n["opening"].count(NEHIR_ACILIS_ARAC_17ARA[0]) == 1
    n["opening_eski_17ara_toplu"] = n["opening"]
    n["opening"] = n["opening"].replace(*NEHIR_ACILIS_ARAC_17ARA)
    # (6) sığma: araç ifadesi +3 kelime; açılış/insan/simge korunur, yalnız orta M1 kısaldı (eski metin M1_eski_17ara_toplu)
    assert n["mids"]["M1"] == NEHIR_M1_ESKI_17ARA_TOPLU
    n["mids"] = {**n["mids"], "M1": NEHIR_M1_17ARA_TOPLU}
    for g, v in NEHIR_GEOS_17ARA_TOPLU.items():
        assert g not in n["geos"] and g not in n.get("geos_pasif", {}), g
        n["geos"][g] = dict(v)
    return out


MODES = _apply_17ara_toplu(MODES)


# ── 18 Ara 2026 (Bahadır) ────────────────────────────────────────────────────────────────────────────────────────
# (2) 🪨 FALEZ: tekne cümlesi talimattan BİREBİR, rakamlı kişiyle ("about eight people on each deck"); falezin 6 kişi
#     muafiyeti kalktı (core/dolu_sahne.PEOPLE_EXEMPT boş), kapıdan normal geçer.
# (3) 🌉 KÖPRÜ: ABD payı için Pittsburgh (nehir kavşağı, sarı çelik köprüler; simge yakın ve büyük şehir silueti).
FALEZ_TEKNE_ESKI_18ARA = "with people on their decks."
FALEZ_TEKNE_18ARA = "with about eight people on each deck."
FALEZ_CONFIRM_ACILIS_18ARA = ("İlk karede falezden dev bir kaya dilimi çoktan kopmuş, katı kaya kütlesi olarak suya düşer, "
                              "çatlaktan toz dökülür; suya dağılmış beş farklı tekne (tur teknesi, feribot, yelkenliler, "
                              "sürat teknesi), her güvertede yaklaşık sekiz kişi.")
NEHIR_GEOS_18ARA = {
    "G13": {"name": "Pittsburgh", "button": "🇺🇸 Pittsburgh", "landmark": "downtown Pittsburgh skyline",
            "text": "Setting: a Pittsburgh riverside street with a yellow steel bridge over the Allegheny.",
            "simge_neden": ("18 Ara: üç nehrin kavşağı, sarı çelik köprüler (1936 St. Patrick's Day taşkını gerçek); "
                            "simge şehir silueti, köprünün hemen arkasında yakın ve büyük")},
}


def _apply_18ara(out: dict) -> dict:
    f = out["falez"]
    assert f["opening"].count(FALEZ_TEKNE_ESKI_18ARA) == 1
    f["opening_eski_18ara"] = f["opening"]
    f["opening"] = f["opening"].replace(FALEZ_TEKNE_ESKI_18ARA, FALEZ_TEKNE_18ARA)
    f["confirm_desc_eski_18ara"] = f["confirm_desc"]
    # 17 Ara toplu'daki Onay metni değişimi eşleşmemişti (metin hâlâ eski "on iki tur teknesi" açılışını anlatıyordu):
    # açılış cümlesi yeni açılışa göre baştan yazıldı, orta/final kısmı aynen
    first, rest = f["confirm_desc"].split(" Ortada", 1)
    assert "on iki tur teknesi" in first
    f["confirm_desc"] = (FALEZ_CONFIRM_ACILIS_18ARA + " Ortada" + rest)
    n = out["nehir_kopru"]
    for g, v in NEHIR_GEOS_18ARA.items():
        assert g not in n["geos"] and g not in n.get("geos_pasif", {}), g
        n["geos"][g] = dict(v)
    return out


MODES = _apply_18ara(MODES)
CODES = {m["code"]: mod for mod, m in MODES.items()}


_MEMORY: dict[str, list] = {mod: [] for mod in MODES}
# Re-roll (9 Ara 2026): bu süreçteki son ✋ Onay'ın eksenleri (mod -> {"iskelet", "mid", "final"}). İptal edilen
# Onay tamamlanan üretim geçmişine sayılmaz; yeniden üretimde (son Onay canlı geçmişin son kaydı değilse) alternatif
# varsa onun M'si ve F'si yeniden seçilmez.
_LAST_ONAY: dict[str, dict] = {}


# ── Coğrafya kuralı (9 Ara (2) Aşama 2): en az yarısı ABD, kalanı Avrupa ve Latin Amerika, Asya yok (pasif). Simge
# yapı (geo "landmark") yalnız MOD_EK'te arka planda durur, asla beat hedefi olmaz (lint: tests/test_hat1_asama2).
REGIONS = ("ABD", "Kanada", "Avrupa", "LatAm", "Orta Doğu", "Okyanusya")   # 17 Ara toplu: Kanada, Okyanusya
_LATAM_FLAGS = ("🇲🇽", "🇨🇱", "🇧🇷", "🇦🇷", "🇨🇴", "🇪🇨", "🇬🇹", "🇵🇪")
# 10 Ara (2) (Bahadır): kum fırtınasında Dubai (Asya kuralının dışında, açık talimat)
_MIDEAST_FLAGS = ("🇦🇪",)
LANDMARK_LINE = "The {landmark} stays standing and untouched in the background."


def region(mod: str, geo: str) -> str:
    button = MODES[mod]["geos"][geo]["button"]
    if button.startswith("🇺🇸"):
        return "ABD"
    if button.startswith(_LATAM_FLAGS):
        return "LatAm"
    if button.startswith(_MIDEAST_FLAGS):
        return "Orta Doğu"
    if button.startswith("🇨🇦"):   # 17 Ara toplu
        return "Kanada"
    if button.startswith(("🇦🇺", "🇳🇿")):
        return "Okyanusya"
    return "Avrupa"


def region_counts(mod: str) -> dict:
    out = {r: 0 for r in REGIONS}
    for g in MODES[mod]["geos"]:
        out[region(mod, g)] += 1
    return out


def by_code(code: str | None) -> str | None:
    mod = CODES.get(code or "")
    return mod if mod not in MODES_PASIF else None   # 16 Ara (7b): pasif mod seçilemez


def active_modes() -> list[str]:
    """Menüde üretime açık modlar (16 Ara: lav patlaması pasif)."""
    return [m for m in MODES if m not in MODES_PASIF]


# 17 Ara toplu (madde 1): dolu sahne kapısının uygulandığı yeni modlar = 17 Ara'da menüde aktif olanlar (yükleme anı).
# Pasif modlar (yağmur bombası, kum, eski dolu ...) üretilmez; testler onları geçici açtığında eski metin sınanır.
# Pasif bir mod yeniden açılırken bu kümeye eklenmeli (yağmur bombası: kara sahnesinde araç cümlesi yok).
_DOLU_SAHNE_MODLARI: set = set()


def mod_of(value) -> str | None:
    return value if value in MODES else None


def by_event(event: str | None) -> str | None:
    for mod, m in MODES.items():
        if m["event"] == event:
            return mod
    return None


def landmark_line(mod: str, geo: str) -> str:
    """Simge satırı. 10 Ara (2): "landmark_line" coğrafyaya özel birebir cümle; "erupts" (simge patlayan volkanın
    kendisi) satır yok."""
    import core.kamera_simge as ks
    g = MODES[mod]["geos"][geo]
    if g.get("landmark_line"):
        return g["landmark_line"]
    if g.get("erupts") or g.get("simge_dogal"):   # 17 Ara toplu: doğal manzara simgesi (falez) satır yok
        return ""
    return ks.landmark_line(g.get("landmark"), short=bool(MODES[mod].get("landmark_short")), mod_key=f"yeni:{mod}")


def camera_text(mod: str, camera: str, geo: str) -> str:
    """Kamera cümlesi; K3 rolündeki {landmark} coğrafyanın simge yapısıyla dolar (10 Ara). 10 Ara (2): simge patlayan
    volkanın kendisiyse "cameras_erupts" metni."""
    m = MODES[mod]
    g = m["geos"][geo]
    text = (m.get("cameras_erupts") or {}).get(camera) if g.get("erupts") else None
    return (text or m["cameras"][camera]).format(landmark=g.get("landmark") or "")


def is_new_angle(mod: str, camera: str) -> bool:
    return camera in MODES[mod]["new_angles"]


def camera_label(mod: str, camera: str) -> str:
    lab = MODES[mod]["camera_labels"][camera]
    return f"{lab} ({NEW_ANGLE})" if is_new_angle(mod, camera) else lab


def skeleton_key(camera: str, mid: str, final: str) -> str:
    return f"{camera}|{mid}|{final}"


def skeletons(mod: str) -> list[str]:
    m = MODES[mod]
    banned = set(m.get("yasak_ciftler", ()))
    return [skeleton_key(k, a, b) for k in m["cameras"] for a in m["mids"] for b in m["finals"] if (a, b) not in banned]


def adapt(mod: str, text: str, geo: str | None = None, camera: str | None = None) -> str:
    """17 Ara gece: hikâye parçası coğrafyanın suyuna (falez deniz/göl) ve göz hizası kameraya uyar."""
    import core.kamera_simge as ks
    m = MODES[mod]
    if geo is not None and m.get("su_variants"):
        g = m["geos"].get(geo) or m.get("geos_pasif", {}).get(geo) or {}
        for old, new in m["su_variants"].get(g.get("su"), ()):
            text = text.replace(old, new)
    for old, new in (m.get("kamera_uyum") or {}).get(camera, ()):   # 31 Ara: falez K4 (dilimin hemen yanı)
        text = text.replace(old, new)
    if ks.is_eye(camera):
        text = ks.eye_fix_story(f"yeni:{mod}", text)
    return text


def story(mod: str, mid: str, final: str, geo: str | None = None, camera: str | None = None) -> str:
    """geo/camera (17 Ara gece): falez suyu ve göz hizası uyumu; verilmezse metin aynen."""
    m = MODES[mod]
    if mid not in m["mids"] or final not in m["finals"] or (mid, final) in m.get("yasak_ciftler", ()):
        raise es.StructureError(f"{m['button']}: orta/final yok ({mid}, {final})")
    a, b, c = es.SLICE_LABELS
    return adapt(mod, f"{a}: {m['opening']} {b}: {m['mids'][mid]} {c}: {m['finals'][final]}", geo, camera)


def tail(mod: str, camera: str, light: str, geo: str) -> str:
    """IŞIK + KAMERA + ORTAK_EK + [MOD_EK] + SETTING (Kie'ye stil eki olarak ayrı gider)."""
    import core.kamera_simge as ks
    m = MODES[mod]
    if camera not in m["cameras"] or light not in m["lights"] or geo not in m["geos"]:
        raise es.StructureError(f"{m['button']}: kamera/ışık/coğrafya yok ({camera}, {light}, {geo})")
    if ks.is_eye(camera):   # 17 Ara gece: yüksek kamerayla kurulur, kamera cümlesi göz hizasıyla değişir
        return ks.eye_apply(f"yeni:{mod}", tail(mod, m["eye_base"], light, geo), camera)
    parts = [m["lights"][light], camera_text(mod, camera, geo), m.get("ortak_ek", ORTAK_EK)]
    if m.get("mod_ek"):
        parts.append(m["mod_ek"])
    if landmark_line(mod, geo):   # 9 Ara (2): simge yapı arka planda, dokunulmaz (10 Ara: sınır için kısa hal)
        parts.append(landmark_line(mod, geo))
    parts.append(m["geos"][geo]["text"])
    return " ".join(parts)


def prompt(mod: str, camera: str, mid: str, final: str, light: str, geo: str) -> str:
    return f"{story(mod, mid, final, geo, camera)} {tail(mod, camera, light, geo)}"


def combos(mod: str, fit_only: bool = False):
    m = MODES[mod]
    for sk in skeletons(mod):
        k, a, b = sk.split("|")
        for li in m["lights"]:
            for g in m["geos"]:
                p = prompt(mod, k, a, b, li, g)
                if fit_only and not (_fits_text(p) and _sabit_ok(mod, k, li, g)):
                    continue
                yield (k, a, b, li, g), p


def _fits_text(p: str) -> bool:
    return len(p.split()) <= MAX_WORDS and len(p) <= MAX_CHARS


def _sabit_ok(mod: str, camera: str, light: str, geo: str) -> bool:
    """31 Ara: "menu_sabit" olan modda (yalnız köprü) sığsa bile listede olmayan kamera + ışık + coğrafya seçilmez."""
    sabit = MODES[mod].get("menu_sabit")
    return not sabit or (camera, light, geo) in sabit


def fits(mod: str, camera: str, mid: str, final: str, light: str, geo: str) -> bool:
    """Sığma koruması (10 Ara): simge yapı + kamera konumu eklenince bazı birleşimler 230 kelimeyi aşar; seçilmez."""
    return _sabit_ok(mod, camera, light, geo) and _fits_text(prompt(mod, camera, mid, final, light, geo))


def camera_menu_ok(mod: str, geo: str, camera: str) -> bool:
    """23 Ara (6. tur): "menu_sigan" olan modda (yalnız köprü) kamera bu coğrafyada en az bir ışık/orta/finalle sınıra
    sığıyor mu. Diğer modlarda her zaman True."""
    return not MODES[mod].get("menu_sigan") or any(
        fits(mod, *s.split("|"), li, geo) for s in skeletons(mod) if s.split("|")[0] == camera for li in MODES[mod]["lights"])


def menu_geos(mod: str, camera: str | None = None) -> list[str]:
    """Menüde görünen ve 🎲'nin seçebildiği coğrafyalar: en az bir kamerası (camera verilirse o kamera) sığanlar."""
    cams = [camera] if camera else MODES[mod]["cameras"]
    return [g for g in MODES[mod]["geos"] if any(camera_menu_ok(mod, g, k) for k in cams)]


def menu_cameras(mod: str, geo: str | None = None) -> list[str]:
    """Menüde görünen kameralar; geo None (🎲 coğrafya): en az bir coğrafyada sığanlar."""
    gs = [geo] if geo else MODES[mod]["geos"]
    return [k for k in MODES[mod]["cameras"] if any(camera_menu_ok(mod, g, k) for g in gs)]


def ks_view(mod: str) -> dict:
    """core/kamera_simge.views() görünümü."""
    m = MODES[mod]
    return {
        "key": f"yeni:{mod}", "region_of": lambda g: region(mod, g),
        "cameras": {k: (lambda g, k=k: camera_text(mod, k, g)) for k in m["cameras"]},
        "geos": {g: {"landmark": v.get("landmark"), "setting": v["text"], "region": region(mod, g),
                     "line": landmark_line(mod, g), "erupts": bool(v.get("erupts")),
                     "simge_dogal": bool(v.get("simge_dogal"))} for g, v in m["geos"].items()},   # 17 Ara toplu
        "pasif_geos": {g: v["neden"] for g, v in m.get("geos_pasif", {}).items()},
        "beats": [m["opening"], *m["mids"].values(), *m["finals"].values()],
        "mod_ek": lambda g: " ".join(x for x in (m.get("mod_ek") or "", landmark_line(mod, g)) if x),
        "prompts": lambda: list(combos(mod, fit_only=True)),
    }


def sentences(mod: str) -> list[tuple[str, str]]:
    """Modun bütün cümleleri (tür/kimlik, metin): açılış, ortalar, finaller, kameralar, ışıklar, coğrafyalar, ekler."""
    m = MODES[mod]
    out = [("acilis", m["opening"])]
    out += [(k, v) for k, v in {**m["mids"], **m["finals"], **m["cameras"], **m["lights"]}.items()]
    out += [(k, v["text"]) for k, v in m["geos"].items()]
    out.append(("ortak_ek", m.get("ortak_ek", ORTAK_EK)))
    if m.get("mod_ek"):
        out.append(("mod_ek", m["mod_ek"]))
    return out


def term_hits(text: str, mod: str) -> list[str]:
    """Kie öncesi kelime kapısı: genel yasak kökler (core.pool_word_gate, izinli birebir ifadeler hariç) + yasaklı araç
    fiilleri + lav modunda "rain" kökü."""
    import core.pool_word_gate as pwg
    low = text or ""
    for phrase in ALLOWED_PHRASES:
        low = low.replace(phrase, " ")
    out = [k for k, rx in pwg._BANNED_RE.items() if rx.search(low)]
    fiil = text or ""
    for phrase in MODES[mod].get("izinli_ifadeler", ()):   # 23 Ara (4. tur): köprü, suyun birebir fiilleri (araç değil)
        fiil = fiil.replace(phrase, " ")
    out += [v for v in VEHICLE_VERBS if re.search(rf"\b{v}\b", fiil, re.IGNORECASE)]
    if MODES[mod].get("forbid_rain") and RAIN_ROOT.search(text or ""):
        out.append("rain")
    if re.search(r"\ba crowd\b", text or "", re.IGNORECASE):
        out.append("a crowd")
    return out


def story_lint(mod: str, story_text: str) -> list[str]:
    """Aşama 6: moda özel hikâye yasağı (yağmur bombası: column/funnel/tornado/spinning; MOD_EK'teki "no funnel, no
    tornado, nothing spinning" hikâye değil, sayılmaz)."""
    rx = MODES[mod].get("story_yasak_rx")
    return [f"hikâyede yasak kelime: {x.group(0)}" for x in re.finditer(rx, story_text, re.I)] if rx else []


def surum_label(mod: str) -> str:
    ms = MODES[mod].get("metin_surum")
    return f"{SURUM} · metin {ms} (Aşama 6)" if ms else SURUM


def history(records: list | None, mod: str) -> list[dict] | None:
    """Notion "Eksenler" ham kayıtlarından bu modun eksenleri (❌ İptal kayıtları sayılmaz); okunamadıysa None."""
    import core.hit_prompts as hp
    if records is None:
        return None
    live = [r for r in records if ((r or {}).get("status") or "") != CANCELLED]
    return hp.div_history(live, MODES[mod]["event"], mod, SURUM)


def reroll_pool(pool: list[str], avoid: dict | None) -> list[str]:
    """Re-roll (9 Ara 2026): önceki Onay'ın M'si de F'si de farklı olan iskeletler; yoksa en az biri farklı olanlar;
    o da yoksa havuz aynen. avoid None = kural yok."""
    if not avoid:
        return pool
    both = [s for s in pool if s.split("|")[1] != avoid.get("mid") and s.split("|")[2] != avoid.get("final")]
    either = [s for s in pool if s.split("|")[1] != avoid.get("mid") or s.split("|")[2] != avoid.get("final")]
    return both or either or pool


def reroll_avoid(mod: str, hist: list[dict]) -> dict | None:
    """Bu süreçteki son Onay canlı geçmişin son kaydı değilse (iptal edildi, geçmişe sayılmadı) onun M/F'si; değilse
    None. Süreç hafızası yolunda son Onay zaten geçmişin son kaydıdır (kural devreye girmez)."""
    prev = _LAST_ONAY.get(mod)
    if not prev or MODES[mod].get("tek_akis"):   # 23 Ara (4. tur): köprüde tek orta + tek final, elenecek seçenek yok
        return None
    if hist and (hist[-1] or {}).get("iskelet") == prev["iskelet"]:
        return None
    return prev


def pick(mod: str, hist: list[dict], rng=None, geo: str | None = None, avoid: dict | None = None,
         camera: str | None = None) -> dict:
    """Eksen seçimi: K dönüşümlü (son len(K)-1 elenir), iskelet K|M|F son 5, coğrafya son 2 (menü seçimi hariç),
    ışık son 1. avoid: re-roll'da önceki Onay'ın {"mid", "final"}'ı (önce bu kural, iskelet son 5 onun içinde)."""
    import core.hit_prompts as hp
    m = MODES[mod]
    full_hist, hist = hist, hp.div_live(hist)   # Aşama 4: eski paylaşımlar yalnız kalıcı elemede
    seen = {x: [h.get(x) for h in hist if h.get(x)] for x in ("iskelet", "cografya", "isik")}
    import core.kamera_simge as ks
    geo_fixed = geo is not None
    if geo is None:
        geo = hp._div_pick(menu_geos(mod, camera), seen["cografya"], GEO_BLOCK, rng)
    light = hp._div_pick(list(m["lights"]), seen["isik"], LIGHT_BLOCK, rng)
    tek_akis, camera_menu = bool(m.get("tek_akis")), camera is not None
    if tek_akis and not camera_menu:
        # 23 Ara (4. tur): önce kamera (dönüşümlü), sonra ona sığan ışık. Yağmur ışığı yüksek kameralarda sınıra
        # sığmıyor; ışık önce seçilseydi her yağmur üretimi aynı kameraya düşerdi.
        ok_k = [k for k in m["cameras"] if any(fits(mod, *s.split("|"), li, geo) for li in m["lights"]
                                               for s in skeletons(mod) if s.split("|")[0] == k)]
        shared_k = ks.shared_cam_geo([{"kamera": (h.get("iskelet") or "").split("|")[0], "cografya": h.get("cografya"),
                                       "shared": h.get("shared")} for h in full_hist])
        ok_k = [k for k in ok_k if (k, geo) not in shared_k] or ok_k
        camera = (rng or __import__("random")).choice(ks.camera_pool(
            ok_k, [{"kamera": s.split("|")[0]} for s in seen["iskelet"]], geo, set(), mod_key=f"yeni:{mod}"))
    # 10 Ara: sığan iskeletler (bu coğrafya + ışık); (kamera, coğrafya) paylaşılmış birleşimi kalıcı elenir
    fit_sks = [s for s in skeletons(mod) if fits(mod, *s.split("|"), light, geo)]
    if not fit_sks:   # 16 Ara: yedek ışıkta da son ışık önce elenir (dönüşüm bozulmasın)
        recent_l = seen["isik"][-LIGHT_BLOCK:]
        ok_l = [li for li in m["lights"] if any(fits(mod, *s.split("|"), li, geo) for s in skeletons(mod))]
        light = next((li for li in ok_l if li not in recent_l), ok_l[0] if ok_l else light)
        fit_sks = [s for s in skeletons(mod) if fits(mod, *s.split("|"), light, geo)] or skeletons(mod)
    if camera:   # 16 Ara (2): Telegram kamera menüsü; kamera korunur, ışık/iskelet ona sığacak şekilde
        def _cam_sks(li):
            return [s for s in skeletons(mod) if s.split("|")[0] == camera and fits(mod, *s.split("|"), li, geo)]
        if not _cam_sks(light):
            ok_l = [li for li in m["lights"] if _cam_sks(li)]
            light = next((li for li in ok_l if li not in seen["isik"][-LIGHT_BLOCK:]), ok_l[0] if ok_l else light)
        fit_sks = _cam_sks(light) or [s for s in skeletons(mod) if s.split("|")[0] == camera]
    cam_hist = [{"kamera": s.split("|")[0], "cografya": h.get("cografya"), "shared": h.get("shared")}
                for h in full_hist for s in [h.get("iskelet") or ""] if s]
    cam_banned = ks.shared_cam_geo(cam_hist)
    cams = sorted({s.split("|")[0] for s in fit_sks})
    cams = [c for c in cams if (c, geo) not in cam_banned] or cams
    cams_all = cams

    def _pref(cs):
        return cs
    if avoid:   # re-roll: önceki Onay'ın M'si de F'si de farklı sığan iskeleti olan kameralar önce
        def _both(c):
            return [s for s in fit_sks if s.split("|")[0] == c and s.split("|")[1] != avoid.get("mid")
                    and s.split("|")[2] != avoid.get("final")]
        def _pair(c):   # 16 Ara: ikisi birden olmuyorsa en azından (M, F) çifti farklı bir iskeleti olan kamera
            return [s for s in fit_sks if s.split("|")[0] == c
                    and (s.split("|")[1], s.split("|")[2]) != (avoid.get("mid"), avoid.get("final"))]

        def _pref(cs):
            return [c for c in cs if _both(c)] or [c for c in cs if _pair(c)] or cs
        cams = _pref(cams)
    seen_k = [s.split("|")[0] for s in seen["iskelet"]]
    # 16 Ara (4a): son 2 üretimin kamerası + re-roll'un kamerası (son ✋ Onay) elenir; reddedilen çift seçilmez (4d)
    cam_seen = [{"kamera": k} for k in seen_k]
    pool_k = ks.camera_pool(cams, cam_seen, geo, set(), mod_key=f"yeni:{mod}")
    # 16 Ara ek talimat: re-roll M/F tercihi kamerayı tekrar ettiriyorsa (havuz yalnız re-roll'un ya da son üretimin
    # kamerası) kamera kuralı önce gelir; M/F tercihi kalan kameralar içinde uygulanır. Çatışma yoksa seçim aynen.
    blocked = {ks.reroll_camera(f"yeni:{mod}"), seen_k[-1] if seen_k else None} - {None}
    if set(pool_k) & blocked and cams != cams_all:
        pool_all = ks.camera_pool(cams_all, cam_seen, geo, set(), mod_key=f"yeni:{mod}")
        if not set(pool_all) & blocked:
            pool_k = _pref(pool_all)
    camera = camera or (rng or __import__("random")).choice(pool_k)
    pool = reroll_pool([s for s in fit_sks if s.split("|")[0] == camera], avoid)
    sk = hp._div_pick(pool, seen["iskelet"], SKELETON_BLOCK, rng)
    banned = hp.shared_pairs(full_hist)
    if m.get("kamera_koru") and (sk, geo) in banned:
        # 1 Oca 2027 (4), yalnız falez: menüden seçilen kamera paylaşım elemesinde de değişmez; 🎲'de eski kural (önce
        # aynı kamera, sonra diğerleri). Sınıra sığmayan iskelet + coğrafya da aday olmaz (F3/F4 her yerde sığmıyor).
        sigmaz = {(s, g) for s in skeletons(mod) for g in m["geos"] if not fits(mod, *s.split("|"), light, g)}
        cams_ok = [camera] if camera_menu else menu_cameras(mod)
        sk, geo = hp.avoid_shared(sk, geo, pool if any((s, geo) not in banned for s in pool)
                                  else [s for s in skeletons(mod) if s.split("|")[0] in cams_ok],
                                  menu_geos(mod, camera if camera_menu else None), banned | sigmaz, seen["iskelet"],
                                  seen["cografya"], SKELETON_BLOCK, GEO_BLOCK, rng, geo_fixed=geo_fixed)
    elif (sk, geo) in banned:   # Aşama 4: paylaşılmış iskelet+coğrafya bir daha seçilmez (aynı kamera havuzu önce)
        # 23 Ara (4. tur): tek akışta menüden seçilen kamera başka kamerayla değişmez
        sk, geo = hp.avoid_shared(sk, geo, pool if (tek_akis and camera_menu) or any((s, geo) not in banned for s in pool)
                                  else [s for s in skeletons(mod) if s.split("|")[0] in menu_cameras(mod)],
                                  menu_geos(mod, camera if camera_menu else None), banned, seen["iskelet"], seen["cografya"], SKELETON_BLOCK,
                                  GEO_BLOCK, rng, geo_fixed=geo_fixed)
    k, a, b = sk.split("|")
    if tek_akis and not fits(mod, k, a, b, light, geo):   # paylaşım elemesi kamerayı değiştirdiyse ışık yine sığsın
        light = next((li for li in m["lights"] if fits(mod, k, a, b, li, geo)), light)
    return {"camera": k, "mid": a, "final": b, "geo": geo, "light": light, "iskelet": sk}


def lines(tb: dict) -> str:
    """✋ Onay satırları (diğer kod-hikâye modlarıyla aynı düzen)."""
    m = MODES[tb["mod"]]
    text = tb["prompt"]
    out = [
        f"Mod: {m['button']} · kod hikâye ({MENU_LABEL})",
        f"Sürüm: {tb.get('surum') or SURUM}" + (f" · metin {m['metin_surum']} (Aşama 6)" if m.get("metin_surum") else ""),
        f"Kamera: {tb['camera']} {camera_label(tb['mod'], tb['camera'])}, sabit "
        f"«{camera_text(tb['mod'], tb['camera'], tb['geo'])}» · "
        + ("menüden seçildi, re-roll'da korunur" if tb.get("camera_menu") else "önceki üretimin kamerası tekrar etmez"),
        f"Orta (4-9s): {tb['mid']} «{m['mids'][tb['mid']]}»",
        f"Final (9-15s): {tb['final']} «{m['finals'][tb['final']]}»",
        f"Coğrafya: {tb['geo']} {m['geos'][tb['geo']]['name']}"
        + (" (menüden)" if tb.get("geo_menu") else " (🎲 rastgele)") + f" «{m['geos'][tb['geo']]['text']}»"
        + (f" · simge: {m['geos'][tb['geo']].get('landmark')} (patlayan volkanın kendisi)"
           if m['geos'][tb['geo']].get("erupts")
           else f" · simge yapı: {m['geos'][tb['geo']].get('landmark')} (yakın ve büyük, dokunulmaz)"),
        f"Işık: {tb['light']} «{m['lights'][tb['light']]}»",
        (f"İskelet: {tb['iskelet']} (tek akış: orta ve final sabit; değişen kamera ve coğrafya)"
         if m.get("tek_akis") else
         f"İskelet: {tb['iskelet']} (son {SKELETON_BLOCK} üretimde tekrar etmez; "
         + ("K menüden, sabit" if tb.get("camera_menu") else "K art arda aynı gelmez") + f"; coğrafya son "
         f"{GEO_BLOCK} (yalnız rastgele), ışık son {LIGHT_BLOCK})"),
        f"Kelime: {len(text.split())} (en fazla {MAX_WORDS}) · karakter: {len(text)} (en fazla {MAX_CHARS})",
        tb.get("axes_line"),
    ]
    out += tb.get("compare_lines") or []
    out.append(m["check"])
    return "\n".join(x for x in out if x and x.strip())


def build_scene(mod: str, records: list | None = None, rng=None, history_source: str = "bellek",
                geo: str | None = None, camera: str | None = None) -> dict:
    """Sahne (GPT yok, normal hat yok). records = Notion "Eksenler" ham kayıtları (None = okunamadı: süreç hafızası).
    geo: menüden seçilen G (None = 🎲 Rastgele)."""
    import random
    import core.axes_history as ah
    import core.hit_prompts as hp
    from core.skeleton_pipeline import SKELETON_CAMERA
    if mod not in MODES:
        raise es.StructureError(f"yeni kategori modu yok: {mod}")
    if mod in MODES_PASIF:
        raise es.StructureError(f"{MODES[mod]['button']}: mod pasif ({MODES_PASIF[mod]})")
    m = MODES[mod]
    if geo is not None and geo not in m["geos"]:
        raise es.StructureError(f"{m['button']}: coğrafya yok ({geo})")
    if camera is not None and camera not in m["cameras"]:
        raise es.StructureError(f"{m['button']}: kamera yok ya da pasif ({camera})")
    if (geo and geo not in menu_geos(mod)) or (camera and camera not in menu_cameras(mod, geo)):   # 23 Ara (6. tur)
        raise es.StructureError(f"{m['button']}: bu birleşim {MAX_WORDS} kelime sınırına sığmıyor ({geo}, {camera})")
    event = m["event"]
    r = rng or random
    hist = history(records, mod)
    if hist is None:
        hist = list(_MEMORY[mod])
    geo_menu = geo is not None
    cam_menu = bool(m.get("kamera_koru")) and camera is not None   # 1 Oca 2027 (4): yalnız falez, Onay metni için
    avoid = reroll_avoid(mod, hist)
    ax = pick(mod, hist, r, geo, avoid, camera)
    camera, mid, final, geo, light, sk = (ax["camera"], ax["mid"], ax["final"], ax["geo"], ax["light"],
                                          ax["iskelet"])
    hp.div_remember(_MEMORY[mod], {"iskelet": sk, "cografya": geo, "isik": light})
    _LAST_ONAY[mod] = {"iskelet": sk, "mid": mid, "final": final}
    import core.kamera_simge as ks
    ks.remember_onay(f"yeni:{mod}", camera)   # 16 Ara (4a): re-roll bu kamerayı eler
    st_text = story(mod, mid, final, geo, camera)
    tl = tail(mod, camera, light, geo)
    text = prompt(mod, camera, mid, final, light, geo)
    op_t, mid_t, fin_t = (adapt(mod, x, geo, camera) for x in (m["opening"], m["mids"][mid], m["finals"][final]))
    plain = " ".join([op_t, mid_t, fin_t])
    repeat = (("tek akış" if m.get("tek_akis") else f"iskelet son {SKELETON_BLOCK}") + (" · K menüden (korunur)" if cam_menu else " · K dönüşümlü") + f" · coğrafya son {GEO_BLOCK}"
              + (" (menü seçimi, elenmedi)" if geo_menu else "") + f" · ışık son {LIGHT_BLOCK} "
              f"(geçmiş: {history_source}, iptaller sayılmaz)"
              + (f" · re-roll: önceki Onay {avoid['mid']}/{avoid['final']} elendi" if avoid else ""))
    base_trace = {"pipeline": "creative", "structured": True, "domain": DOMAIN, "event": event, "ship": "None",
                  "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": m["geos"][geo]["text"],
                  "outcome": "-", "recent_count": 0}
    label = f"{m['button']} · kod hikâye"
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera=f"{camera} {camera_label(mod, camera)}, sabit (never pans, turns or follows)",
        opening=op_t, mid=(mid, mid_t), final=(final, fin_t), plain=plain,
        spot=camera_label(mod, camera), weather=m["lights"][light],
        axes={"sürüm": SURUM, "kamera": camera, "orta": mid, "final": final, "ışık": light,
              "coğrafya": f"{geo} {m['geos'][geo]['name']}" + (" (menü)" if geo_menu else ""),
              "kamera modu": "göz hizası, sabit" if ks.is_eye(camera) else "sabit"},
        repeat=repeat)
    trace = {**trace, "mode": mod, "surum": SURUM, "cografya": geo, "axes_source": history_source,
             "no_vehicle_axis": True, "no_people_axis": True}
    live = None if records is None else [x for x in records if ((x or {}).get("status") or "") != CANCELLED]
    tb = {"mod": mod, "event": event, "surum": SURUM, "camera": camera, "mid": mid, "final": final, "light": light,
          "geo": geo, "geo_menu": geo_menu, "iskelet": sk, "story": st_text, "suffix": tl, "prompt": text,
          "axes_line": axes_line, "compare_lines": hp.div_compare_lines(live, event, mod, sk)}
    if cam_menu:
        tb["camera_menu"] = True
    tb["lines"] = lines(tb)
    axes = {"spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": f"{m['tag']}:{sk}",
            "mod": mod, "surum": SURUM, "kategori": m["notion_event"], "kamera": camera, "orta": mid, "final": final,
            "isik": light, "cografya": geo, "cografya_menu": geo_menu, "iskelet": sk,
            "simge": m["geos"][geo].get("landmark")}
    axes_json = ah.axes_json(event, axes, {"cografya": []})
    structure = {"yeni_kategori": tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {geo} {m['geos'][geo]['name']} · kamera = {camera} ({label})",
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": op_t, "people": None, "kadraj": None,
                                  "beat_2": hp.donma_caption_beat(mid_t),
                                  "beat_3": hp.donma_caption_beat(fin_t)},
                 "caption_candidates": None}
    problems = issues(structure, {"prompt": text, "story": st_text, "style_suffix": tl})
    if problems:
        raise es.StructureError(f"{m['button']} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{DOMAIN}|none|{event.lower()}|{m['spot']}##{m['tag']}:{geo}:{sk}|{SKELETON_CAMERA}"
    return {"domain": DOMAIN, "event": event, "ship": None, "spot": m["spot"], "story": st_text, "plain_story": plain,
            "style_suffix": tl, "prompt": text, "combo_key": combo, "trace": trace, "structure": structure,
            "axes_json": axes_json, "notion_event": m["notion_event"]}


def issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin koddan yeniden kurulanla birebir aynı mı + yasak kökler. Boş = gönder."""
    tb = structure.get("yeni_kategori") or {}
    mod = tb.get("mod")
    if mod not in MODES:
        return [f"yeni kategori modu geçersiz ({mod})"]
    m = MODES[mod]
    if (tb.get("surum") or SURUM) != SURUM:
        return [f"{m['button']}: sürüm yok ({tb.get('surum')})"]
    try:
        want = prompt(mod, tb.get("camera"), tb.get("mid"), tb.get("final"), tb.get("light"), tb.get("geo"))
        want_story = story(mod, tb["mid"], tb["final"], tb["geo"], tb["camera"])
        want_tail = tail(mod, tb["camera"], tb["light"], tb["geo"])
    except (es.StructureError, KeyError, TypeError) as e:
        return [str(e)]
    out = []
    import core.kamera_simge as ks
    if not m["geos"][tb["geo"]].get("landmark"):
        out.append(f"simge yapı yok ({tb['geo']})")
    out += ks.camera_issues(camera_text(mod, tb["camera"], tb["geo"]))
    if tb.get("iskelet") != skeleton_key(tb["camera"], tb["mid"], tb["final"]):
        out.append("iskelet anahtarı eksenlerle aynı değil")
    if info.get("style_suffix") != want_tail:
        out.append("stil eki kalıp değil")
    if info.get("story") != want_story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if m.get("hikaye_birebir") and info.get("story") != m["hikaye_birebir"]:   # 23 Ara (4. tur): köprü
        out.append("0-15 sn metni talimat metniyle bayt bayt aynı değil")
    if info.get("prompt") != want:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    oe = m.get("ortak_ek", ORTAK_EK)
    if ks.is_eye(tb["camera"]):   # 17 Ara gece: ortak ekin kamera kısmı göz hizası cümlesine geçti
        oe = oe.split(". ", 1)[1]
        out += ks.eye_issues(text, tb["camera"])
    if oe not in text:
        out.append("ortak ek eksik")
    if m.get("mod_ek") and m["mod_ek"] not in text:
        out.append("mod eki eksik")
    if m.get("patlama_satiri", PATLAMA_YASAGI) not in text:
        out.append("patlama yasağı satırı eksik")
    story_text = info.get("story", "") or ""
    if mod == "yagmur_bombasi":   # 16 Ara (8): birebir açılıştaki "explodes outward" suyun yayılması, patlama değil
        story_text = story_text.replace(YAGMUR_ACILIS_16ARA, " ")
        for phrase in YAGMUR_BLAST_ISTISNA:   # 16 Ara (3): rüzgâr "blast"ı (birebir ifadeler), patlama değil
            story_text = story_text.replace(phrase, " ")
        if re.search(r"\bexplod\w*", text, re.I):   # 16 Ara (3): "explodes" yağmur bombası metninde hiç yok
            out.append("yağmur bombası yasak kelime: explodes")
        out += [f"yağmur bombası yasak kelime: {x.group(0)}" for x in YAGMUR_YASAK_RX.finditer(text)]
    if f"yeni:{mod}" in ks.YAKIN_MODLAR:   # 16 Ara (2) (6): ilk karede temas fiili
        import core.acilis_kapisi as ak
        out += [f"açılış kapısı: {x}" for x in ak.contact_issues(m["opening"])]
    for hit in BOOM_WORDS.findall(story_text):
        out.append(f"hikâyede patlama/ateş kelimesi: {hit}")
    out += story_lint(mod, info.get("story", "") or "")
    for term in term_hits(text, mod):
        out.append(f"yasak kök: {term}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {MAX_WORDS})")
    if len(text) > MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {MAX_CHARS})")
    if mod in _DOLU_SAHNE_MODLARI:   # 17 Ara toplu (madde 1): dolu sahne kapısı; 17 Ara'da menüde aktif olan modlar
        import core.dolu_sahne as ds
        out += ds.issues(text, f"yeni:{mod}")
    return out


_DOLU_SAHNE_MODLARI.update(active_modes())   # 17 Ara toplu: yükleme anındaki aktif modlar (bkz. tanım)


# ── 22 Ara 2026 BÜYÜK DÜZELTME (Bahadır) ────────────────────────────────────────────────────────────────────────────
# MADDE 4: açılış "gelen çarpma" değil "zaten var olan durum" (Seedance çarpma anında ilk 2-4 saniyeyi sakin başlatıyor).
#   4b 🌉 KÖPRÜ: ilk cümle talimattan BİREBİR. Eski ikinci cümle ("Six people sprint at full speed right below the
#      camera away from the river.") çıktı: yeni cümle altı kişiyi zaten söylüyor. Dolu sahne (b) kara sahnesinde araç
#      ister, yeni cümlede araç yok: tek kısa durum cümlesi eklendi (NEHIR_ARAC_22ARA; eskiden açılıştaki "and its
#      parked cars" aynı işi görüyordu).
#   4c 🪨 FALEZ: yalnız ilk cümle talimattan BİREBİR (eski ilk cümlenin ", a solid mass of rock, dust pouring from the
#      crack" kısmı da çıktı); tekne cümlesi aynen.
# MADDE 6 🌉 KÖPRÜ: PASİF M2 (su caddeye taşar, arabalar yüzmeye başlar: "start to" yavaşlatan) ve M1 (gövde korkuluğu
#   kırar: zayıf). EKLE M4 (mavna ayağa çarpar, köprü sarsılır) ve M5 (su köprü tabliyesini aşar, arabaları sürükler),
#   metinler talimattan BİREBİR. F1 aynen.
# MADDE 9 🪨 FALEZ: M2+F2 çifti tamamen pasif (yasak çift). 9.2: K1 kamerasındaki "canyon wall" (deniz falezlerinde
#   yanlış) nötr "cliff face" oldu (göl coğrafyası Lake Powell'da da doğru).
NEHIR_ACILIS_22ARA = ("In the very first frame the river is already over its banks, brown floodwater foaming against the "
                      "bridge piers and pouring across the riverside street, six people sprinting at full speed right "
                      "below the camera.")
NEHIR_ARAC_22ARA = "Cars parked along the street are already half under water."
NEHIR_PASIF_22ARA = {"M1": "22 Ara (6): zayıf an (gövde korkuluğu kırar), pasif",
                     "M2": "22 Ara (6): yavaşlatan ifade ('start to float away'), pasif"}
NEHIR_YENI_22ARA = {
    "M4": "A loose river barge, torn from its moorings, slams sideways into a bridge pier and the whole span shudders.",
    "M5": "The floodwater rises over the bridge deck, sweeping cars along the bridge.",
}
FALEZ_ILK_ESKI_22ARA = ("In the very first frame a huge slab of the cliff is already breaking off and falling toward the "
                        "water, a solid mass of rock, dust pouring from the crack.")
FALEZ_ILK_22ARA = "In the very first frame a huge slab of the cliff is already breaking away and falling toward the water."
FALEZ_K1_22ARA = ("looking at the canyon wall and the boats", "looking at the cliff face and the boats")
FALEZ_YASAK_22ARA = (("M2", "F2"),)


def _apply_22ara(out: dict) -> dict:
    import core.acilis_kapisi as ak
    assert ak.CONTACT_ISTISNA_22ARA[:2] == (NEHIR_ACILIS_22ARA, FALEZ_ILK_22ARA)   # temas kuralı istisnası birebir
    n = out["nehir_kopru"]
    for key in ("opening", "mids", "confirm_desc", "check"):
        n[f"{key}_eski_22ara"] = n[key]
    n["opening"] = f"{NEHIR_ACILIS_22ARA} {NEHIR_ARAC_22ARA}"
    n["mids_pasif"] = {**n.get("mids_pasif", {}), **{k: {"text": n["mids"][k], "neden": v}
                                                     for k, v in NEHIR_PASIF_22ARA.items()}}
    n["mids"] = {**{k: v for k, v in n["mids"].items() if k not in NEHIR_PASIF_22ARA}, **NEHIR_YENI_22ARA}
    first, rest = n["confirm_desc"].split(" Ortada", 1) if " Ortada" in n["confirm_desc"] else (n["confirm_desc"], "")
    n["confirm_desc"] = ("İlk karede nehir çoktan taşmış, kahverengi sel suyu köprü ayaklarında köpürüyor ve kıyı "
                         "caddesine dökülüyor, altı kişi kameranın hemen altında tam hızda koşuyor; park etmiş arabalar "
                         "yarıya kadar suda. Ortada: ev temeli çöker / başıboş mavna köprü ayağına çarpar / su köprü "
                         "tabliyesini aşıp arabaları sürükler. Final: köprünün orta açıklığı çöker.")
    n["check"] = ("⚠️ Kontrol: ilk karede nehir zaten taşmış mı (sakin başlangıç yok), altı kişi kameranın altında "
                  "koşuyor mu, orta büyük an mı (mavna / tabliye / ev), final köprü açıklığı çöküyor mu, kamera sabit mi?")
    f = out["falez"]
    for key in ("opening", "cameras", "check"):
        f[f"{key}_eski_22ara"] = f[key]
    assert f["opening"].count(FALEZ_ILK_ESKI_22ARA) == 1
    f["opening"] = f["opening"].replace(FALEZ_ILK_ESKI_22ARA, FALEZ_ILK_22ARA)
    assert f["cameras"]["K1"].count(FALEZ_K1_22ARA[0]) == 1
    f["cameras"] = {**f["cameras"], "K1": f["cameras"]["K1"].replace(*FALEZ_K1_22ARA)}
    f["yasak_ciftler"] = tuple(f.get("yasak_ciftler") or ()) + FALEZ_YASAK_22ARA
    return out


MODES = _apply_22ara(MODES)


# MADDE 13.4: stil ekinin sonunda aksiyon cümlesi (core.acilis_kapisi.AKSIYON_134)
_tail_eski_22ara = tail


def tail(mod: str, camera: str, light: str, geo: str) -> str:
    import core.acilis_kapisi as ak
    return ak.aksiyon_ekle(f"yeni:{mod}", _tail_eski_22ara(mod, camera, light, geo))


# ── 23 Ara 2026 (4. tur) 🌉 KÖPRÜ: DEV SU DUVARI → KÖPRÜ ÇÖKÜŞÜ (Bahadır) ─────────────────────────────────────────────
# 19 Ara Köln testi: ilk 3 saniye nehir sakin, su caddeye 6. saniyede geliyor. Ani selde işe yarayan formül: su iki
# yerden, biri kameranın dibinde. Açılış, orta ve final talimattan BİREBİR, tek akış (çeşitlilik coğrafya + kamera +
# ışık). Stil ekinden yalnız ", no giant splashes" çıktı. Coğrafya, simge, kamera, ışık metinleri aynen. Sınıra sığmayan
# birleşim (yağmur ışığı L1 + yüksek kameralar) kısaltılmaz, seçilmez. Rapor: reports/kopru_su_duvari_2026-12-23.md
NEHIR_ACILIS_23ARA = ("A towering wall of brown floodwater, higher than the bridge deck, rolls down the river from the "
                      "left edge of the frame and crashes into the bridge, while brown water is already pouring over the "
                      "riverside wall onto the street right below the camera. Six people sprint along that street toward "
                      "the camera.")
NEHIR_ORTA_23ARA = ("Water surges over the bridge deck and the whole span shudders and cracks as a loose river barge slams "
                    "into a pier.")
NEHIR_FINAL_23ARA = ("The middle span of the bridge sags, twists and breaks away into the river, and the brown current "
                     "pours over the broken bridge.")
NEHIR_PATLAMA_23ARA = "No explosions, no fireballs."
NEHIR_PASIF_23ARA = "23 Ara (4. tur): tek akış (su duvarı, tabliye + mavna, çöküş), pasif"


def _apply_23ara_kopru(out: dict) -> dict:
    n = out["nehir_kopru"]
    for key in ("opening", "mids", "mod_ek", "patlama_satiri", "confirm_desc", "check"):
        n[f"{key}_eski_23ara"] = n[key]
    assert n["finals"] == {"F1": NEHIR_FINAL_23ARA} and n["mod_ek"].count(n["patlama_satiri"]) == 1
    n["opening"] = NEHIR_ACILIS_23ARA
    n["mids_pasif"] = {**n["mids_pasif"], **{k: {"text": v, "neden": NEHIR_PASIF_23ARA} for k, v in n["mids"].items()}}
    n["mids"] = {"M6": NEHIR_ORTA_23ARA}
    n["mod_ek"] = n["mod_ek"].replace(n["patlama_satiri"], NEHIR_PATLAMA_23ARA)
    n["patlama_satiri"] = NEHIR_PATLAMA_23ARA
    n["tek_akis"] = True
    a, b, c = es.SLICE_LABELS
    n["hikaye_birebir"] = f"{a}: {NEHIR_ACILIS_23ARA} {b}: {NEHIR_ORTA_23ARA} {c}: {NEHIR_FINAL_23ARA}"
    n["izinli_ifadeler"] = ("rolls down the river from the left edge", "crashes into the bridge")
    n["acilis_uyarisi_kapali"] = "23 Ara (4. tur): açılış talimattan birebir, su aynı anda kameranın altında"
    n["confirm_desc"] = ("İlk karede köprü tabliyesinden yüksek kahverengi su duvarı soldan gelip köprüye çarpar, aynı anda "
                         "su kıyı duvarını aşıp kameranın hemen altındaki caddeye dökülür; altı kişi kameraya doğru "
                         "koşar. Ortada su tabliyeyi aşar, mavna ayağa çarpar, açıklık sarsılıp çatlar. Finalde köprünün "
                         "orta açıklığı çöker. Tek akış; değişen coğrafya, kamera ve ışık.")
    n["check"] = ("⚠️ Kontrol: 0. saniyede kameranın altındaki caddeye su taşıyor mu, soldan güverteden yüksek su duvarı "
                  "gelip köprüye çarpıyor mu, altı kişi kameraya doğru koşuyor mu, 4-9 sn su güverteyi aşıyor ve mavna "
                  "çarpıyor mu, finalde orta açıklık çöküyor mu")
    return out


MODES = _apply_23ara_kopru(MODES)


# ── 23 Ara 2026 (5. tur) 🌉 KÖPRÜ v3: MAVNA ÇIKTI, KÖPRÜDE TRAFİK, ARAÇLAR SUYA DÜŞÜYOR (Bahadır) ──────────────────
# 23 Ara Köln testi (05b05a5): mavna güvertede giden gemi olarak çizildi, köprüde araç yok, aşağıda 4 kişi, su duvarı
# nehir boyunca akmıyor. Orta ve final talimattan BİREBİR. Açılışın talimattaki hali yüksek kameralarda hiç sığmıyordu
# (232-240 kelime); Bahadır'ın onayladığı üç kısaltmayla 228-230: "the river's whole width", "still cross it",
# "already pours". Göz hizası (G2) pasif: açılış "right below the camera" diyor. Yağmur ışığı (L1) hiçbir yüksek
# kamerada sığmıyor, seçilmez. Stil eki, coğrafya, simge, ışık, yüksek kameralar aynen. Rapor: reports/kopru_v3_2026-12-23.md
NEHIR_ACILIS_V3 = ("A towering wall of brown floodwater, higher than the bridge deck, sweeps along the river's whole width "
                   "from the left toward the bridge, while cars and a bus still cross it. Brown water already pours over "
                   "the riverside wall onto the street right below the camera, and a dozen people sprint along that street "
                   "toward the camera.")
NEHIR_ORTA_V3 = ("The wall of water slams into the bridge and pours over the deck, pushing the cars sideways against the "
                 "railings.")
NEHIR_FINAL_V3 = ("The middle span of the bridge sags, twists and breaks away, and the cars on it fall into the brown "
                  "river.")
NEHIR_PASIF_V3 = "23 Ara (5. tur): köprü v3 (mavna yok, köprüde trafik, araçlar suya düşer), pasif"
NEHIR_GOZ_PASIF_V3 = "23 Ara (5. tur): açılış 'right below the camera' diyor, göz hizası kamerayla çelişiyor"


def _apply_23ara_kopru_v3(out: dict) -> dict:
    import core.kamera_simge as ks
    n = out["nehir_kopru"]
    for key in ("opening", "mids", "finals", "hikaye_birebir", "confirm_desc", "check"):
        n[f"{key}_eski_23ara_v2"] = n[key]
    n["opening"] = NEHIR_ACILIS_V3
    for grup, yeni in (("mids", {"M7": NEHIR_ORTA_V3}), ("finals", {"F3": NEHIR_FINAL_V3})):
        assert not set(yeni) & (set(n[grup]) | set(n[f"{grup}_pasif"]))
        n[f"{grup}_pasif"] = {**n[f"{grup}_pasif"], **{k: {"text": v, "neden": NEHIR_PASIF_V3} for k, v in n[grup].items()}}
        n[grup] = yeni
    goz = [k for k in n["cameras"] if ks.is_eye(k)]
    n["cameras_pasif"] = {**n["cameras_pasif"], **{k: {"text": n["cameras"][k], "neden": NEHIR_GOZ_PASIF_V3} for k in goz}}
    n["cameras"] = {k: v for k, v in n["cameras"].items() if k not in goz}
    a, b, c = es.SLICE_LABELS
    n["hikaye_birebir"] = f"{a}: {NEHIR_ACILIS_V3} {b}: {NEHIR_ORTA_V3} {c}: {NEHIR_FINAL_V3}"
    n["izinli_ifadeler"] = ()   # yeni metinde araç fiili yasağına takılan ifade yok
    n["confirm_desc"] = ("İlk karede güverteden yüksek kahverengi su duvarı nehrin bütün genişliğinde soldan köprüye doğru "
                         "gelir, köprüden arabalar ve bir otobüs geçiyor; aynı anda su kıyı duvarını aşıp kameranın hemen "
                         "altındaki caddeye dökülür, on iki kişi kameraya doğru koşar. Ortada su köprüye çarpar, güverteyi "
                         "aşar ve arabaları korkuluklara iter. Finalde orta açıklık kopar, üstündeki arabalar nehre düşer. "
                         "Tek akış; değişen coğrafya ve kamera.")
    n["check"] = ("⚠️ Kontrol: 0. sn'de kameranın altındaki caddeye su taşıyor mu, su duvarı nehrin bütün genişliğinde "
                  "soldan akıyor mu, köprüde araçlar ve otobüs var mı, aşağıda kalabalık kameraya koşuyor mu, 4-9 sn su "
                  "güverteyi aşıp araçları itiyor mu, finalde orta açıklık kopup araçlar suya düşüyor mu")
    return out


MODES = _apply_23ara_kopru_v3(MODES)


# ── 23 Ara 2026 (6. tur) 🌉 KÖPRÜ v4: NEHİR BAŞTAN GÜVERTE SEVİYESİNDE, KÖPRÜDE YAYA YOK (Bahadır) ──────────────────
# 23 Ara 15:55 Köln testi (90cc338): su duvarı güvertenin altında kaldı, Seedance köprüye yaya ekledi. Yalnız 0-4 sn İLK
# cümlesi değişti (talimattan BİREBİR, +2 kelime); kalan her şey v3 ile aynı. Sığmayan coğrafya + kamera çiftleri
# kısaltılmaz: menüde görünmez, 🎲 seçmez ("menu_sigan"). Rapor: reports/kopru_v4_2026-12-23.md
NEHIR_ILK_V4 = ("The swollen brown river already reaches the bridge deck, and a towering surge rolls in from the left and "
                "crashes over the bridge, where only cars and a bus are crossing, no pedestrians.")


def _apply_23ara_kopru_v4(out: dict) -> dict:
    n = out["nehir_kopru"]
    for key in ("opening", "hikaye_birebir", "izinli_ifadeler", "confirm_desc", "check"):
        n[f"{key}_eski_23ara_v3"] = n[key]
    ilk_v3 = n["opening"].split(". ", 1)[0] + "."
    assert n["hikaye_birebir"].count(ilk_v3) == 1
    n["opening"] = n["opening"].replace(ilk_v3, NEHIR_ILK_V4)
    n["hikaye_birebir"] = n["hikaye_birebir"].replace(ilk_v3, NEHIR_ILK_V4)
    n["izinli_ifadeler"] = ("a towering surge rolls in from the left",)   # suyun fiili, araç değil
    n["menu_sigan"] = "23 Ara (6. tur): yalnız sınıra sığan coğrafya + kamera çiftleri seçilebilir"
    desc_v3 = ("İlk karede güverteden yüksek kahverengi su duvarı nehrin bütün genişliğinde soldan köprüye doğru gelir, "
               "köprüden arabalar ve bir otobüs geçiyor;")
    assert n["confirm_desc"].count(desc_v3) == 1
    n["confirm_desc"] = n["confirm_desc"].replace(desc_v3, (
        "İlk karede kabarmış nehir zaten güverte seviyesinde; soldan gelen dev dalga köprünün üstünden aşar, köprüden "
        "yalnız arabalar ve bir otobüs geçiyor, yaya yok;"))
    n["check"] += ", nehir ilk karede güverte seviyesinde mi, dalga güvertenin üstünden aşıyor mu, köprüde yaya yok mu"
    return out


MODES = _apply_23ara_kopru_v4(MODES)


# ── 31 Ara 2026 🪨 FALEZ: YALNIZ AÇILIŞ HIZLANDI (Bahadır) ──────────────────────────────────────────────────────────
# 22 Ara Twelve Apostles videosu: açılış "already breaking away" dediği hâlde ilk 1,5 sn sakindi, dilim uzaktı. Dilim
# artık ilk karede kameranın karşısında ve büyük, teknelerdekiler zaten kaçıyor. Dört coğrafyada kısa metin (uzun hâli San
# Francisco/Rio'yu 230 kelimenin üstüne çıkarıyordu). K4 dilimin hemen yanında durduğu için orada "directly across from
# the camera" yazılmaz. Orta/final, kameralar, coğrafyalar ve stil eki aynen.
FALEZ_ILK_31ARA = ("In the very first frame a huge cliff slab directly across from the camera, big in frame, is already "
                   "breaking away and falling.")
FALEZ_ILK_K4_31ARA = "In the very first frame a huge cliff slab, big in frame, is already breaking away and falling."
FALEZ_TEKNE_31ARA = ("Five different boats spread across the water (tour boat, ferry, sailboats, motorboat), about eight "
                     "people on each already rushing to far rails.")
FALEZ_K4_UYUM_31ARA = (" directly across from the camera, big in frame,", ", big in frame,")


def _apply_31ara_falez(out: dict) -> dict:
    import core.acilis_kapisi as ak
    assert FALEZ_ILK_31ARA.replace(*FALEZ_K4_UYUM_31ARA) == FALEZ_ILK_K4_31ARA
    assert {FALEZ_ILK_31ARA, FALEZ_ILK_K4_31ARA} <= set(ak.CONTACT_ISTISNA_22ARA)   # temas kuralı istisnası birebir
    f = out["falez"]
    f["opening_eski_31ara"] = f["opening"]
    f["opening"] = f"{FALEZ_ILK_31ARA} {FALEZ_TEKNE_31ARA}"
    f["kamera_uyum"] = {"K4": (FALEZ_K4_UYUM_31ARA,)}
    return out


MODES = _apply_31ara_falez(MODES)


# ── 31 Ara 2026 🌉 KÖPRÜ: YALNIZ AÇILIŞ HIZLANDI (Bahadır) ──────────────────────────────────────────────────────────
# 25 Ara Köln videosu: dalga 1-7 sn büyüyerek geldi ("rolls in"). Dalga artık ilk karede zaten köprünün üstünden aşıyor
# ve büyük, insanlar zaten koşuyor. Talimattaki "directly across from the camera" yazılmaz (234 kelimeyle hiçbir birleşim
# sığmıyordu, K5 köprünün hemen yanında). Metin 1 kelime kısaldığı için üç ABD şehri ve karşı kıyı sığar hâle geldi;
# menü Bahadır kararıyla 23 Ara'daki altı birleşimde sabit ("menu_sabit"). Orta, final, kamera, coğrafya, stil eki aynen.
NEHIR_ILK_31ARA = ("In the very first frame a towering surge is already crashing over the bridge, big in frame, where only "
                   "cars and a bus are crossing, no pedestrians.")
NEHIR_IKINCI_31ARA = ("Brown water already pours over the riverside wall onto the street right below the camera, and a dozen "
                      "people already sprint along that street toward the camera, away from the river.")


def _apply_31ara_kopru(out: dict) -> dict:
    import core.acilis_kapisi as ak
    assert NEHIR_ILK_31ARA in ak.CONTACT_ISTISNA_22ARA   # temas kuralı istisnası birebir
    n = out["nehir_kopru"]
    for key in ("opening", "hikaye_birebir"):
        n[f"{key}_eski_31ara"] = n[key]
    eski, n["opening"] = n["opening"], f"{NEHIR_ILK_31ARA} {NEHIR_IKINCI_31ARA}"
    assert n["hikaye_birebir"].count(eski) == 1
    n["hikaye_birebir"] = n["hikaye_birebir"].replace(eski, n["opening"])
    n["menu_sabit"] = frozenset((k, "L2", g) for k in ("K1", "K5") for g in ("G7", "G11", "G12"))
    return out


MODES = _apply_31ara_kopru(MODES)


# ── 1 Oca 2027 🪨 FALEZ: F2 (KANO/KAYAK FİNALİ) TAMAMEN PASİF (Bahadır) ─────────────────────────────────────────────
# 31 Ara gecesi re-roll yalnız M1+F2 ile M2+F1 arasında gidip geldi: reroll_pool M'si de F'si de farklı iskelet arar,
# M2+F2 yasak olduğu için her birinin tek karşılığı diğeriydi (M1+F1'in karşılığı hiç yoktu). F2 zayıf final, pasif.
# Kalan M1+F1 ve M2+F1; tek final kaldığı için re-roll yine ikisi arasında gidip gelir (yeni final kararı Bahadır'da).
# Açılış, M1, M2, F1, kameralar, coğrafyalar, ışıklar, stil eki ve seçim kuralları aynen; Onay açıklamasından yalnız F2
# ifadesi çıktı.
FALEZ_F2_NEDEN_1OCA = "1 Oca 2027: zayıf final (dalga kanoları plajdan sürükler), pasif"
FALEZ_F2_ONAY_1OCA = " ya da aşağıdaki küçük plajı süpürür, şemsiye ve kanoları suya çeker (F2)"


def _apply_1oca_falez(out: dict) -> dict:
    f = out["falez"]
    f["finals_pasif"] = {**f.get("finals_pasif", {}), "F2": f["finals"]["F2"]}
    f["finals_pasif_neden"] = {**f.get("finals_pasif_neden", {}), "F2": FALEZ_F2_NEDEN_1OCA}
    f["finals"] = {k: v for k, v in f["finals"].items() if k != "F2"}
    assert f["confirm_desc"].count(FALEZ_F2_ONAY_1OCA) == 1
    f["confirm_desc_eski_1oca"] = f["confirm_desc"]
    f["confirm_desc"] = f["confirm_desc"].replace(FALEZ_F2_ONAY_1OCA, "")
    return out


MODES = _apply_1oca_falez(MODES)


# ── 1 Oca 2027 (4) 🪨 FALEZ: İKİ YENİ FİNAL (F3 FERİBOT, F4 SÜRAT TEKNESİ) + SEÇİLEN KAMERA KORUNUR (Bahadır) ──────────
# Metinler talimattan birebir, kısaltılmaz. Açılış, M1, M2, F1 aynen; F2 pasif. 144 birleşimin 20'si 230 kelimeyi aşar
# (K1/K2'de San Francisco ve Rio); fits() onları seçtirmez, metin kararı Bahadır'da. "kamera_koru": bkz. pick().
FALEZ_FINAL_1OCA = {
    "F3": "The wave slams into the ferry's side, tilting it hard as passengers cling to the rails.",
    "F4": "The wave throws a motorboat onto the rocks at the foot of the cliff.",
}
FALEZ_F1_ONAY_1OCA = "Finalde dalga en yakın tekneleri kaldırıp birbirine çarpar (F1)."
FALEZ_FINAL_ONAY_1OCA = ("Finalde dalga en yakın tekneleri kaldırıp birbirine çarpar (F1), dalga feribota yandan çarpıp "
                         "yatırıyor (F3) ya da dalga sürat teknesini kayalara fırlatıyor (F4).")


def _apply_1oca_falez_final(out: dict) -> dict:
    f = out["falez"]
    f["finals"] = {**f["finals"], **FALEZ_FINAL_1OCA}
    assert f["confirm_desc"].count(FALEZ_F1_ONAY_1OCA) == 1
    f["confirm_desc"] = f["confirm_desc"].replace(FALEZ_F1_ONAY_1OCA, FALEZ_FINAL_ONAY_1OCA)
    f["kamera_koru"] = True
    return out


MODES = _apply_1oca_falez_final(MODES)
