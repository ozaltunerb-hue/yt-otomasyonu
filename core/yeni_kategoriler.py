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
"""
from __future__ import annotations

import re

import core.event_structure as es

MAX_WORDS = 230
MAX_CHARS = 1400
SKELETON_BLOCK = 5
GEO_BLOCK = 2
LIGHT_BLOCK = 1
SURUM = "v1"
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
                   "The burst of wind lifts the boats at the dock")
# Yasaklı araç/hareket fiilleri (3 Ara genel araç kuralı listesi): 6 modun hiçbir cümlesinde geçmez
VEHICLE_VERBS = ("shoved", "pushed", "slides", "skids", "spins", "flips", "tips over", "rolls", "tossed",
                 "crashes into", "swerves into")
RAIN_ROOT = re.compile(r"\brain(?:s|ed|y|ing)?\b", re.IGNORECASE)

MODES = {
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
CODES = {m["code"]: mod for mod, m in MODES.items()}

_MEMORY: dict[str, list] = {mod: [] for mod in MODES}


def by_code(code: str | None) -> str | None:
    return CODES.get(code or "")


def mod_of(value) -> str | None:
    return value if value in MODES else None


def by_event(event: str | None) -> str | None:
    for mod, m in MODES.items():
        if m["event"] == event:
            return mod
    return None


def is_new_angle(mod: str, camera: str) -> bool:
    return camera in MODES[mod]["new_angles"]


def camera_label(mod: str, camera: str) -> str:
    lab = MODES[mod]["camera_labels"][camera]
    return f"{lab} ({NEW_ANGLE})" if is_new_angle(mod, camera) else lab


def skeleton_key(camera: str, mid: str, final: str) -> str:
    return f"{camera}|{mid}|{final}"


def skeletons(mod: str) -> list[str]:
    m = MODES[mod]
    return [skeleton_key(k, a, b) for k in m["cameras"] for a in m["mids"] for b in m["finals"]]


def story(mod: str, mid: str, final: str) -> str:
    m = MODES[mod]
    if mid not in m["mids"] or final not in m["finals"]:
        raise es.StructureError(f"{m['button']}: orta/final yok ({mid}, {final})")
    a, b, c = es.SLICE_LABELS
    return f"{a}: {m['opening']} {b}: {m['mids'][mid]} {c}: {m['finals'][final]}"


def tail(mod: str, camera: str, light: str, geo: str) -> str:
    """IŞIK + KAMERA + ORTAK_EK + [MOD_EK] + SETTING (Kie'ye stil eki olarak ayrı gider)."""
    m = MODES[mod]
    if camera not in m["cameras"] or light not in m["lights"] or geo not in m["geos"]:
        raise es.StructureError(f"{m['button']}: kamera/ışık/coğrafya yok ({camera}, {light}, {geo})")
    parts = [m["lights"][light], m["cameras"][camera], ORTAK_EK]
    if m.get("mod_ek"):
        parts.append(m["mod_ek"])
    parts.append(m["geos"][geo]["text"])
    return " ".join(parts)


def prompt(mod: str, camera: str, mid: str, final: str, light: str, geo: str) -> str:
    return f"{story(mod, mid, final)} {tail(mod, camera, light, geo)}"


def combos(mod: str):
    m = MODES[mod]
    for sk in skeletons(mod):
        k, a, b = sk.split("|")
        for li in m["lights"]:
            for g in m["geos"]:
                yield (k, a, b, li, g), prompt(mod, k, a, b, li, g)


def sentences(mod: str) -> list[tuple[str, str]]:
    """Modun bütün cümleleri (tür/kimlik, metin): açılış, ortalar, finaller, kameralar, ışıklar, coğrafyalar, ekler."""
    m = MODES[mod]
    out = [("acilis", m["opening"])]
    out += [(k, v) for k, v in {**m["mids"], **m["finals"], **m["cameras"], **m["lights"]}.items()]
    out += [(k, v["text"]) for k, v in m["geos"].items()]
    out.append(("ortak_ek", ORTAK_EK))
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
    out += [v for v in VEHICLE_VERBS if re.search(rf"\b{v}\b", text or "", re.IGNORECASE)]
    if MODES[mod].get("forbid_rain") and RAIN_ROOT.search(text or ""):
        out.append("rain")
    if re.search(r"\ba crowd\b", text or "", re.IGNORECASE):
        out.append("a crowd")
    return out


def history(records: list | None, mod: str) -> list[dict] | None:
    """Notion "Eksenler" ham kayıtlarından bu modun eksenleri (❌ İptal kayıtları sayılmaz); okunamadıysa None."""
    import core.hit_prompts as hp
    if records is None:
        return None
    live = [r for r in records if ((r or {}).get("status") or "") != CANCELLED]
    return hp.div_history(live, MODES[mod]["event"], mod, SURUM)


def pick(mod: str, hist: list[dict], rng=None, geo: str | None = None) -> dict:
    """Eksen seçimi: K dönüşümlü (son len(K)-1 elenir), iskelet K|M|F son 5, coğrafya son 2 (menü seçimi hariç),
    ışık son 1."""
    import core.hit_prompts as hp
    m = MODES[mod]
    seen = {x: [h.get(x) for h in hist if h.get(x)] for x in ("iskelet", "cografya", "isik")}
    cams = list(m["cameras"])
    seen_k = [s.split("|")[0] for s in seen["iskelet"]]
    camera = hp._div_pick(cams, seen_k, len(cams) - 1, rng)
    pool = [s for s in skeletons(mod) if s.split("|")[0] == camera]
    sk = hp._div_pick(pool, seen["iskelet"], SKELETON_BLOCK, rng)
    if geo is None:
        geo = hp._div_pick(list(m["geos"]), seen["cografya"], GEO_BLOCK, rng)
    light = hp._div_pick(list(m["lights"]), seen["isik"], LIGHT_BLOCK, rng)
    k, a, b = sk.split("|")
    return {"camera": k, "mid": a, "final": b, "geo": geo, "light": light, "iskelet": sk}


def lines(tb: dict) -> str:
    """✋ Onay satırları (diğer kod-hikâye modlarıyla aynı düzen)."""
    m = MODES[tb["mod"]]
    text = tb["prompt"]
    out = [
        f"Mod: {m['button']} · kod hikâye ({MENU_LABEL})",
        f"Sürüm: {tb.get('surum') or SURUM}",
        f"Kamera: {tb['camera']} {camera_label(tb['mod'], tb['camera'])}, sabit «{m['cameras'][tb['camera']]}»",
        f"Orta (4-9s): {tb['mid']} «{m['mids'][tb['mid']]}»",
        f"Final (9-15s): {tb['final']} «{m['finals'][tb['final']]}»",
        f"Coğrafya: {tb['geo']} {m['geos'][tb['geo']]['name']}"
        + (" (menüden)" if tb.get("geo_menu") else " (🎲 rastgele)") + f" «{m['geos'][tb['geo']]['text']}»",
        f"Işık: {tb['light']} «{m['lights'][tb['light']]}»",
        f"İskelet: {tb['iskelet']} (son {SKELETON_BLOCK} üretimde tekrar etmez; K art arda aynı gelmez; coğrafya son "
        f"{GEO_BLOCK} (yalnız rastgele), ışık son {LIGHT_BLOCK})",
        f"Kelime: {len(text.split())} (en fazla {MAX_WORDS}) · karakter: {len(text)} (en fazla {MAX_CHARS})",
        tb.get("axes_line"),
    ]
    out += tb.get("compare_lines") or []
    out.append(m["check"])
    return "\n".join(x for x in out if x and x.strip())


def build_scene(mod: str, records: list | None = None, rng=None, history_source: str = "bellek",
                geo: str | None = None) -> dict:
    """Sahne (GPT yok, normal hat yok). records = Notion "Eksenler" ham kayıtları (None = okunamadı: süreç hafızası).
    geo: menüden seçilen G (None = 🎲 Rastgele)."""
    import random
    import core.axes_history as ah
    import core.hit_prompts as hp
    from core.skeleton_pipeline import SKELETON_CAMERA
    if mod not in MODES:
        raise es.StructureError(f"yeni kategori modu yok: {mod}")
    m = MODES[mod]
    if geo is not None and geo not in m["geos"]:
        raise es.StructureError(f"{m['button']}: coğrafya yok ({geo})")
    event = m["event"]
    r = rng or random
    hist = history(records, mod)
    if hist is None:
        hist = list(_MEMORY[mod])
    geo_menu = geo is not None
    ax = pick(mod, hist, r, geo)
    camera, mid, final, geo, light, sk = (ax["camera"], ax["mid"], ax["final"], ax["geo"], ax["light"],
                                          ax["iskelet"])
    hp.div_remember(_MEMORY[mod], {"iskelet": sk, "cografya": geo, "isik": light})
    st_text = story(mod, mid, final)
    tl = tail(mod, camera, light, geo)
    text = prompt(mod, camera, mid, final, light, geo)
    plain = " ".join([m["opening"], m["mids"][mid], m["finals"][final]])
    repeat = (f"iskelet son {SKELETON_BLOCK} · K dönüşümlü · coğrafya son {GEO_BLOCK}"
              + (" (menü seçimi, elenmedi)" if geo_menu else "") + f" · ışık son {LIGHT_BLOCK} "
              f"(geçmiş: {history_source}, iptaller sayılmaz)")
    base_trace = {"pipeline": "creative", "structured": True, "domain": DOMAIN, "event": event, "ship": "None",
                  "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": m["geos"][geo]["text"],
                  "outcome": "-", "recent_count": 0}
    label = f"{m['button']} · kod hikâye"
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera=f"{camera} {camera_label(mod, camera)}, sabit (never pans, turns or follows)",
        opening=m["opening"], mid=(mid, m["mids"][mid]), final=(final, m["finals"][final]), plain=plain,
        spot=camera_label(mod, camera), weather=m["lights"][light],
        axes={"sürüm": SURUM, "kamera": camera, "orta": mid, "final": final, "ışık": light,
              "coğrafya": f"{geo} {m['geos'][geo]['name']}" + (" (menü)" if geo_menu else ""),
              "kamera modu": "sabit"},
        repeat=repeat)
    trace = {**trace, "mode": mod, "surum": SURUM, "cografya": geo, "axes_source": history_source,
             "no_vehicle_axis": True, "no_people_axis": True}
    live = None if records is None else [x for x in records if ((x or {}).get("status") or "") != CANCELLED]
    tb = {"mod": mod, "event": event, "surum": SURUM, "camera": camera, "mid": mid, "final": final, "light": light,
          "geo": geo, "geo_menu": geo_menu, "iskelet": sk, "story": st_text, "suffix": tl, "prompt": text,
          "axes_line": axes_line, "compare_lines": hp.div_compare_lines(live, event, mod, sk)}
    tb["lines"] = lines(tb)
    axes = {"spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": f"{m['tag']}:{sk}",
            "mod": mod, "surum": SURUM, "kategori": m["notion_event"], "kamera": camera, "orta": mid, "final": final,
            "isik": light, "cografya": geo, "cografya_menu": geo_menu, "iskelet": sk}
    axes_json = ah.axes_json(event, axes, {"cografya": []})
    structure = {"yeni_kategori": tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {geo} {m['geos'][geo]['name']} · kamera = {camera} ({label})",
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": m["opening"], "people": None, "kadraj": None,
                                  "beat_2": hp.donma_caption_beat(m["mids"][mid]),
                                  "beat_3": hp.donma_caption_beat(m["finals"][final])},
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
        want_story = story(mod, tb["mid"], tb["final"])
        want_tail = tail(mod, tb["camera"], tb["light"], tb["geo"])
    except (es.StructureError, KeyError, TypeError) as e:
        return [str(e)]
    out = []
    if tb.get("iskelet") != skeleton_key(tb["camera"], tb["mid"], tb["final"]):
        out.append("iskelet anahtarı eksenlerle aynı değil")
    if info.get("style_suffix") != want_tail:
        out.append("stil eki kalıp değil")
    if info.get("story") != want_story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != want:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    if ORTAK_EK not in text:
        out.append("ortak ek eksik")
    if m.get("mod_ek") and m["mod_ek"] not in text:
        out.append("mod eki eksik")
    for term in term_hits(text, mod):
        out.append(f"yasak kök: {term}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {MAX_WORDS})")
    if len(text) > MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {MAX_CHARS})")
    return out
