"""
Kadraj ekseni (21 Eki 2026, Gece 1 / Aşama 4): kadraj tipi + ön plan + kamera modu.

Model: kanıtlanmış volkan/çığ/deprem kamera şablonu (yüksek, sabit, inmez, tehdit hep karede, ön plan, tek çekim).
Hiçbir yeni cümlede eye level / street level / ground level / sidewalk / pans to follow / follows the / tracking /
walks with / runs with yok (scripts/prompt_rules.py K1-K3, tests/test_frame_axis.py).

- Kadraj tipi: balkon, çatı, pencere, tepe, direk (+ teras: sadece mevcut teras/promenat/basamak noktaları). Olay
  başına izinli tipler FRAME_EVENTS. Ağırlık: direk 1 (test adayı), diğerleri 2.
- Spot (sahne, GPT PLACE, beat dışlamaları) eskisi gibi seçilir; kamera yeri kadrajdan gelir:
  1) kadraj = seçilen spotun kendi tipi -> spotun kendi kamera yeri,
  2) olayda o tipte başka bir spot varsa (ve seçilen beat'ler orada dışlanmamışsa) -> onun kamera yeri ("ödünç"),
  3) yoksa -> kütüphane yeri (olayın sahnesiyle).
- Kamera modu (sadece A/B spotlarda): A = bugünkü cümle kelimesi kelimesine, B = aynı yer için ana şablon.
- Volkan/çığ/deprem: mevcut cümleler aynen; sadece ön plan ekseni (mevcut korkuluk metni ya da "boş"). Korkuluk
  seçildiğinde cümle bugünküyle birebir aynı.
- Seçim ayrı bir rastgele akıştan (side_rng): ana akış tüketilmez, mevcut seçimler (spot, beat, ortam...) her tohumda
  aynı kalır.
"""
from __future__ import annotations

import hashlib
import random

# ── Kütüphane ────────────────────────────────────────────────────────────────────────────────────────────────────
FRAME_WEIGHTS = {"balkon": 2, "çatı": 2, "pencere": 2, "tepe": 2, "direk": 1, "teras": 2}
# Ön plan anahtarları -> metin (kütüphane şablonları). Volkan/çığ/deprem kendi metinleri NATIVE_FG'de.
# K5 (175 kelime): ön plan metinleri Bahadır'ın metinlerinden kısaldı (anlam aynı). Uzun hâlleri: "a corner of the
# balcony railing in the foreground", "the edge of a low parapet wall in the foreground", "the edge of the open window
# frame at one side of the frame", "a few leaves at the edge of the frame".
FG_TEXT = {"korkuluk": "a railing corner in the foreground",
           "parapet": "a low parapet edge in the foreground",
           "pencere": "the open window frame at one side",
           "yaprak": "a few leaves at the frame edge",
           "teras_korkuluk": "a railing corner in the foreground",
           "boş": "nothing in the foreground",
           # 11 Kas 2026 (2): birebir pencere kadrajlarının ön planı (orman K_O3, bombalar K_B3; metin kadraj cümlesinde)
           "pencere_kenari": "a window frame edge in the foreground"}
FRAME_FG = {"balkon": ("korkuluk", "boş"), "çatı": ("parapet", "boş"), "pencere": ("pencere",),
            "tepe": ("yaprak", "boş"), "direk": (), "teras": ("teras_korkuluk", "boş")}
# Kütüphane yeri (olayda o tipte spot yoksa): yer metni sahneyi içerir (sahne cümlede bir kez geçer)
LIB_POS = {"balkon": ("on a high balcony above {scene}", "balcony"), "çatı": ("on a flat rooftop above {scene}", "rooftop"),
           "tepe": ("on a hillside overlook above {scene}", "overlook"), "pencere": ("across from {scene}", "window"),
           "direk": ("", "")}
SHAKE = "slight hand shake"


def generic_camera(ftype: str, pos: str, perch: str, scene: str, threat: str, fg: str | None,
                   shake: str = SHAKE) -> str:
    """Ana şablondan türeyen cümle (yüksek bakış, sabit, inmez, tehdit hep karede, ön plan, tek çekim). Sahne yer
    metninin içinde (175 kelime için tekrar yok). fg: ön plan metni (direkte yok)."""
    tail = "one continuous shot, no zoom, no cuts."
    if ftype == "direk":
        return (f"Footage from a fixed high security camera on a tall pole above {scene}, slightly wide lens, no hand "
                f"shake, no on-screen text, no timestamp, high vantage looking down toward {threat}; the camera stays "
                f"fixed, {threat} always in frame; {tail}")
    if ftype == "pencere":
        return (f"Handheld footage filmed through an open upper-floor window {pos}, high vantage looking down toward "
                f"{threat}; {shake}, the camera stays fixed at the window, tilting only slightly, never descending, "
                f"{threat} always in frame, {fg}; {tail}")
    return (f"Handheld footage shot by a person standing {pos}, high vantage looking down toward {threat}; {shake}, "
            f"the camera stays fixed on the {perch}, tilting only slightly, never descending, {threat} always in frame, "
            f"{fg}; {tail}")


def helicopter_camera(pos: str) -> str:
    """29 Eki, Bahadır: helikopter kadrajı yüksek ve geniş (yamaç evinin çatı terası ya da yüksek balkon); mahalle ve
    alev duvarı aynı karede, helikopter büyük ve yakın (uzakta nokta değil), ön plan boş. "eye level", "normal lens",
    "pans to follow" yok. Ön plan ekseni yok; uzunluk eski mod B cümlesine yakın (175 kelime)."""
    return (f"Handheld footage shot by a person standing {pos}, high wide view of the neighborhood and the wall of "
            f"flames together, the helicopter large and close in frame, never a distant dot; slight hand shake, the "
            f"camera stays fixed, never descending, empty foreground; no zoom, no cuts.")


def fire_tornado_b(pos: str, perch: str, fg: str) -> str:
    """Ateş hortumu mod B: mod A'nın kuralları (hortum karenin yarısı, tepesi kesilmez, önde 2-3 kişi kaçar), takip
    yerine sabit kamera. 175 kelime için kısa (A'dan en fazla birkaç kelime uzun)."""
    return (f"Handheld footage shot by a person standing {pos}, high vantage, the tornado filling half the frame, top "
            f"never cut off, two or three people fleeing close below; slight hand shake, the camera stays fixed, {fg}; "
            f"one continuous shot, no zoom, no cuts.")


# ── Olaylar ──────────────────────────────────────────────────────────────────────────────────────────────────────
FLOOD = "Flash flooding in city streets"
TIDAL = "Tidal wave surges over a coastal city street"
MUDSLIDE = "Mudslide pours down a hillside street"
SLOPE = "Rain-soaked slope collapses onto a roadside"
VILLAGE = "Mud and debris torrent tears through a hillside village"
LANDFALL = "Tornado making landfall"
MARINA = "Tornado crosses a marina quay"
AVENUE = "Tornado sweeps down a coastal avenue"
WILDFIRE = "Wall of flames sweeps into a hillside neighborhood"
FACADE = "Flames race up a tower facade"
FIRE_TORNADO = "Fire tornado tears across a burning roadside"
HELICOPTER = "Firefighting helicopter drops water on the flames racing toward a hillside neighborhood"
ERUPTION = "Volcano erupts and a shockwave blows out windows"
PYROCLASTIC = "Pyroclastic cloud races down into a village street"
BOMBS = "Volcanic bombs slam into a village street"
AVA_VILLAGE = "Avalanche slams into a mountain village"
AVA_SKI = "Avalanche crashes down onto a ski lodge"
AVA_FOREST = "Avalanche rips through a pine forest into a valley"
EQ_APT = "Earthquake collapses an apartment block"
EQ_OLD = "Earthquake collapses a row of old stone houses"
METEOR = "Meteor slams into the sea off the coast"
LIBERTY = "Tornado tears past the Statue of Liberty into Battery Park"   # 4 Kas
VOLCANO = (ERUPTION, PYROCLASTIC, BOMBS)
AVALANCHE = (AVA_VILLAGE, AVA_SKI, AVA_FOREST)
EARTHQUAKE = (EQ_APT, EQ_OLD)

# types: izinli kadraj tipleri (görev listesi; "teras" = mevcut teras/promenat/basamak noktalarının tipi, sadece
# yerli/ödünç, kütüphanesi yok). scene / threat: şablondaki {sahne} / {tehdit}. lib: kütüphane yeri (tip -> (yer, perch))
FRAME_EVENTS = {
    FLOOD: {"types": ("balkon", "çatı", "pencere", "direk"), "scene": "the street",
            "threat": "the floodwater"},
    TIDAL: {"types": ("balkon", "çatı", "pencere", "direk", "teras"), "scene": "the coastal street",
            "threat": "the tidal wave"},
    MUDSLIDE: {"types": ("balkon", "çatı", "pencere"), "scene": "the steep hillside street", "threat": "the mud flow"},
    SLOPE: {"types": ("balkon", "çatı", "tepe"), "scene": "the hillside road", "threat": "the mud torrent",
            "lib": {"çatı": ("on the flat roof of a roadside shop", "roof")}},
    VILLAGE: {"types": ("balkon", "çatı", "tepe", "teras"), "scene": "the hillside village",
              "threat": "the debris torrent"},
    LANDFALL: {"types": ("balkon", "çatı", "pencere", "direk"), "scene": "the waterfront", "threat": "the tornado",
               "lib": {"balkon": ("on a high balcony of a seafront hotel", "balcony")}},
    MARINA: {"types": ("balkon", "çatı", "pencere", "direk"), "scene": "the marina and quay", "threat": "the tornado",
             "lib": {"çatı": ("on the flat rooftop of a marina hotel", "rooftop")}},
    AVENUE: {"types": ("balkon", "çatı", "pencere", "direk"), "scene": "the coastal avenue",
             "threat": "the tornado"},
    WILDFIRE: {"types": ("balkon", "çatı", "tepe"), "scene": "the burning slope",
               "threat": "the wall of flames"},
    # 31 Eki (3), spot-ortam tutarlılığı: "the burning tower" -> "the burning building" (cephe C/E ortamında kule yok)
    FACADE: {"types": ("balkon", "çatı", "pencere"), "scene": "the burning building", "threat": "the burning facade",
             "lib": {"pencere": ("of an apartment across from the burning building", "window")}},
    FIRE_TORNADO: {"types": ("balkon", "çatı", "tepe"), "scene": None, "threat": "the fire tornado"},
    # 29 Eki, Bahadır: helikopter sadece yamaç evinin çatı terası ya da yüksek balkon (tepe/set çıktı); kamera cümlesi
    # helicopter_camera
    HELICOPTER: {"types": ("balkon", "çatı"), "scene": "the hillside neighborhood",
                 "threat": "the helicopter",
                 "lib": {"çatı": ("on the rooftop terrace of a hillside house", "rooftop terrace"),
                         "balkon": ("on a high balcony of a hillside house", "balcony")}},
    ERUPTION: {"types": ("balkon", "çatı", "tepe", "pencere")},
    PYROCLASTIC: {"types": ("balkon", "çatı", "tepe", "pencere")},
    BOMBS: {"types": ("balkon", "çatı", "tepe", "pencere")},
    AVA_VILLAGE: {"types": ("balkon", "teras", "pencere")},
    AVA_SKI: {"types": ("balkon", "teras", "pencere")},
    AVA_FOREST: {"types": ("balkon", "teras", "pencere")},
    EQ_APT: {"types": ("balkon", "çatı", "pencere")},
    EQ_OLD: {"types": ("balkon", "çatı", "pencere")},
    # 29 Eki: meteor kadrajı kamera noktasının kendisi (K1 çatı terası, K2 yüksek balkon, K3 tepe terası); ödünç ve
    # kütüphane yeri yok, ön plan ekseni yok
    METEOR: {"types": ("çatı", "balkon", "tepe")},
    # 4 Kas: Özgürlük Anıtı kadrajı kamera noktasının kendisi (K1 çatı terası, K2 yüksek balkon, K3 otel terası);
    # meteor gibi ödünç, kütüphane, pencere ve ön plan ekseni yok
    LIBERTY: {"types": ("çatı", "balkon", "teras")},
}
# Ateş hortumu sahnesi ortamdan (event_structure.FIRE_TOR_ENVS)
FIRE_SCENE = {"forest_edge": "the wooded neighborhood", "tree_street": "the tree-lined street",
              "village_woods": "the village houses"}

# Spot -> (yerli tip, tür, kamera yeri, perch). Tür: "AB" (mod A bugünkü cümle / B şablon), "sabit" (alçak kamera
# yüksek yere taşındı, mod A yok), "yerli" (volkan/çığ/deprem: bugünkü cümle + ön plan ekseni).
AB, FIXED, NATIVE = "AB", "sabit", "yerli"
SPOT_FRAME = {
    FLOOD: {"Downtown city center": ("balkon", FIXED, "on a high balcony over a downtown street", "balcony"),
            "Dense urban downtown": ("çatı", FIXED, "on a flat rooftop above a dense downtown street", "rooftop"),
            "Commercial city streets": ("pencere", FIXED, "across from a commercial street", "window"),
            "High-rise city district": ("balkon", FIXED, "on a high balcony of a high-rise above the street",
                                        "balcony")},
    TIDAL: {"Coastal road below a seafront promenade": ("teras", AB, "at the railing of a raised seafront promenade",
                                                        "promenade"),
            "Coastal street of low shopfronts": ("balkon", AB, "on a second-floor balcony", "balcony"),
            "Coastal avenue behind a seawall": ("teras", AB, "on top of the seawall", "seawall")},
    MUDSLIDE: {"Balcony across a steep hillside street": ("balkon", AB, "on a balcony across the steep hillside street",
                                                          "balcony"),
               "Rooftop terrace below a hillside street": ("çatı", AB, "on a rooftop terrace just below the hillside "
                                                                       "street", "rooftop terrace"),
               "Side stairway off a narrow hillside lane": ("pencere", FIXED, "across from the narrow hillside lane",
                                                            "window")},
    SLOPE: {"Behind the guardrail of a hillside road": ("balkon", FIXED, "on the high balcony of a roadside house "
                                                                        "facing the slope", "balcony"),
            "Far edge of the road across from the slope": ("tepe", FIXED, "on the opposite slope of the valley above "
                                                                          "the road", "slope")},
    VILLAGE: {"Terrace on the opposite hillside": ("tepe", AB, "on a terrace on the opposite hillside", "terrace"),
              "High steps on the village square": ("teras", AB, "on the high steps at the edge of the village square",
                                                   "steps"),
              "Upper-floor balcony of a village house": ("balkon", AB, "on the upper-floor balcony of a village house",
                                                         "balcony")},
    LANDFALL: {"Beachfront promenade": ("balkon", FIXED, "on a high balcony of a seafront hotel above the promenade",
                                        "balcony"),
               "Residential coastal district": ("pencere", FIXED, "across from a residential coastal street", "window"),
               # 31 Eki (kamera-ortam tutarlılığı): önceki "...above the downtown waterfront" (C liman kasabası ortamı
               # ve konut noktasının ödünç çatı kadrajıyla çelişiyordu)
               "Downtown city center": ("çatı", FIXED, "on a flat rooftop above the waterfront", "rooftop")},
    MARINA: {"High marina balcony": ("balkon", AB, "on a high balcony overlooking the marina", "balcony")},
    AVENUE: {"High balcony over a downtown avenue": ("balkon", AB, "on a high balcony across the street", "balcony"),
             "Upper-floor balcony over a residential avenue": ("balkon", AB, "on an upper-floor balcony across the "
                                                                             "street", "balcony"),
             "High balcony over a high-rise avenue": ("balkon", AB, "on a high balcony across the street", "balcony")},
    WILDFIRE: {"Balcony of a hillside house": ("balkon", AB, "on a balcony of a hillside house", "balcony"),
               # 31 Eki (kamera-ortam tutarlılığı): önceki "...above the village road" (E "rural town" ortamı)
               "Embankment above the village road": ("tepe", AB, "on a roadside embankment above the road",
                                                     "embankment")},
    # 31 Eki (3), spot-ortam tutarlılığı: "from the tower" -> "from the burning building" (cephe C/E ortamında kule yok)
    FACADE: {"Balcony across from a downtown tower": ("balkon", AB, "on a high balcony across the street from the "
                                                                    "burning building", "balcony"),
             "Rooftop terrace across from a downtown tower": ("çatı", AB, "on a rooftop terrace across the street from "
                                                                          "the burning building", "rooftop terrace"),
             "Balcony across from a coastal high-rise": ("balkon", AB, "on a high balcony across the street from the "
                                                                       "burning building", "balcony"),
             "Rooftop terrace across from a coastal high-rise": ("çatı", AB, "on a rooftop terrace across the street "
                                                                             "from the burning building",
                                                                 "rooftop terrace")},
    FIRE_TORNADO: {"High balcony at the edge of a wooded neighborhood": ("balkon", AB, "on a high balcony above the "
                                                                                       "wooded neighborhood", "balcony"),
                   "Rooftop terrace above a wooded residential area": ("çatı", AB, "on a rooftop terrace above a wooded "
                                                                                   "residential area", "rooftop terrace"),
                   "High balcony over a tree-lined residential street": ("balkon", AB, "on a high balcony overlooking "
                                                                                       "a tree-lined residential street",
                                                                         "balcony"),
                   "Upper-floor terrace above a street of houses": ("çatı", AB, "on an upper-floor terrace above a "
                                                                                "street of houses", "terrace"),
                   "Hillside terrace above a village": ("tepe", AB, "on a hillside terrace above the village houses",
                                                        "terrace"),
                   "High balcony of a village house": ("balkon", AB, "on a high balcony of a village house", "balcony")},
    # 29 Eki: balkon mod A (eye level, pans to follow) çıktı: sabit, yüksek balkon
    HELICOPTER: {"Balcony of a hillside house": ("balkon", FIXED, "on a high balcony of a hillside house", "balcony"),
                 "Embankment above the village road": ("tepe", AB, "on a roadside embankment above the road",
                                                       "embankment")},   # 31 Eki: önceki "...above the village road"
}
for _e in VOLCANO:
    SPOT_FRAME[_e] = {"Hillside terrace facing the erupting volcano": ("tepe", NATIVE, None, "terrace"),
                      "Rooftop terrace facing the erupting volcano": ("çatı", NATIVE, None, "rooftop"),
                      "Balcony of a village house facing the erupting volcano": ("balkon", NATIVE, None, "balcony")}
for _e in AVALANCHE:
    SPOT_FRAME[_e] = {"Terrace at the edge of the village": ("teras", NATIVE, None, None),
                      "Balcony of a chalet at the edge of the village": ("balkon", NATIVE, None, None),
                      "Terrace of the lift station": ("teras", NATIVE, None, None)}
for _e in EARTHQUAKE:
    SPOT_FRAME[_e] = {"Rooftop terrace of a building across the street": ("çatı", NATIVE, None, None),
                      "High-floor balcony across the street": ("balkon", NATIVE, None, None)}
SPOT_FRAME[METEOR] = {"Rooftop terrace of a hillside villa above the bay": ("çatı", NATIVE, None, None),
                      # 29 Eki (3): K2 villa terası (yüksek apartman yok); kadraj tipi balkon kaldı
                      "High terrace of a seafront villa": ("balkon", NATIVE, None, None),
                      "Hilltop terrace above a coastal town": ("tepe", NATIVE, None, None),
                      # 3 Kas (Aşama 6): K4 DENEME, çatı terası
                      "Rooftop terrace of a modern seafront building": ("çatı", NATIVE, None, None)}
SPOT_FRAME[LIBERTY] = {"Rooftop terrace of a Lower Manhattan high-rise facing the harbor": ("çatı", NATIVE, None, None),
                       "High apartment balcony in Battery Park City looking across the harbor":
                           ("balkon", NATIVE, None, None),
                       "Top-floor terrace of a waterfront hotel next to Battery Park": ("teras", NATIVE, None, None)}
# Kadrajı sadece kendi kamera noktası olan aileler (kütüphane yeri, pencere ve ön plan ekseni yok)
OWN_SPOT_ONLY = ("meteor", "liberty")   # 4 Kas: Özgürlük Anıtı
# 3 Kas 2026, Bahadır (toplu düzeltme, Aşama 4): PASİF kamera noktaları (kadraj rotasyonundan çıktı; spot sahne olarak
# seçilmeye devam eder, kamera başka bir noktadan/kütüphaneden gelir). Silinmedi: SPOT_FRAME'de durur.
# Dev dalga "on top of the seawall": kötü sonuç verdi.
RETIRED_CAMERA_SPOTS = {TIDAL: {"Coastal avenue behind a seawall"},
                        # 11 Kas 2026 (2), Bahadır: orman yangını "tepe @ Embankment above the village road" kadrajı (mod B ve
                        # ödünç) ve ona bağlı yaprak ön planı PASİF; Embankment SPOTU aktif (31 Eki hit'i bu spottan çatı
                        # kadrajıyla). "lib:tepe": tepe kütüphane yeri de yok (yaprak ön planı geri gelmesin)
                        WILDFIRE: {"Embankment above the village road", "lib:tepe"},
                        # 11 Kas (2): heyelan köy "teras @ High steps on the village square" PASİF (spot sahne olarak kalır,
                        # bu kadrajla eşleşmez; teras tipinin kütüphanesi yok). "lib:çatı": köyün kütüphane çatı kadrajı
                        # hiç rotasyonda değildi; teras gidince yetersizlik koruması onu (balkon riskliyken) getiriyordu,
                        # önceki gibi rotasyon dışında kalır
                        VILLAGE: {"High steps on the village square", "lib:çatı"}}
# 11 Kas 2026 (2), Bahadır: PASİF ön planlar (olay -> kadraj tipi -> ön plan anahtarları). Heyelan köy tepe kadrajında yaprak
# (boş ön plan kalır); orman yangınında yaprak sadece pasif tepe kadrajındaydı (kayıt)
PASSIVE_FG = {VILLAGE: {"tepe": {"yaprak"}}, WILDFIRE: {"tepe": {"yaprak"}}}


def retired_positions(event: str) -> set[str]:
    return set(RETIRED_CAMERA_SPOTS.get(event, set()))


# ── 11 Kas 2026, Bahadır: BİREBİR KADRAJLAR (kamera cümlesi kelimesi kelimesine; spottan bağımsız) ─────────────────────
# Olay -> {kadraj kimliği: (kamera cümlesi, ön plan anahtarı | None)}. Seçilen kadrajın cümlesi stil ekinin kamera
# cümlesidir; ön plan kadraja bağlı (her kadrajın kendi ön planı, yaprak yok). Kilitli olaylarda kayıt YOK.
# - Dev dalga: K_R1-K_R3 (yüksek çatı / otel pencere / tepe terası). Eski "balkon" (ikinci kat balkonu) ve "teras" (sahil
#   korkuluğu) PASİF: alçak çiziliyordu; hit videolarda (24 Eyl, 3 Eki, 13 Eki) mod A cümlesi (eye level, pans to follow)
#   kullanılmıştı, bugünkü mod B cümleleri hiçbir hit'te yok. Kadrajlar SPOT_FRAME'de durur (silinmedi), rotasyona girmez.
# - Kül bulutu: K_V (volkanın tamamı, kasaba kenarındaki yüksek çatı terası). Eski yerli kadrajlar (yamaç terası, çatı
#   terası) hit'te kullanıldı (13 Eki 2,13M yamaç; 25 Eki 102K çatı): pasife alınmadı, K_V ile birlikte rotasyonda
#   (VERBATIM_WITH_NATIVE). Balkon zaten rotasyonda değildi (pa.PASSIVE_SPOTS).
FRAME_NEVER_PANS = "the camera never pans, turns or follows"
# 11 Kas 2026 (2), Bahadır (0d): K_V ve K_R1-K_R3'te "the camera never pans..." önüne sabitlik eki. Önceki metinler ";
# the camera never pans, turns or follows." ile bitiyordu (11 Kas)
FRAME_STAYS_FIXED = "the camera stays fixed, never descending, "
VERBATIM_FRAMES = {
    TIDAL: {
        # 12 Kas 2026, Bahadır (2): K_R1, K_R2, K_R4'te "high vantage, wide angle, " sonrasına tehlikenin boyutu parçası
        # (ateş hortumu kalıbı): "the tidal wave filling half the frame, its crest never cut off, people fleeing below, ".
        # Önceki metinler aynı, bu parça olmadan. K_R3 (pasif) aynen
        # 11 Kas 2026 (8), Bahadır (1): K_R1, K_R2 ve kül bulutu K_V "Filmed from" -> "Handheld footage filmed from",
        # sabitlik cümlesinin başına "slight hand shake, " (diğer olayların kadraj kalıbı). Önceki metinler aynı, bu iki ek
        # olmadan
        "K_R1": ("Handheld footage filmed from the flat rooftop of a six-story apartment block right on the seafront, "
                 "high vantage, wide angle, the tidal wave filling half the frame, its crest never cut off, people fleeing below, the whole coastal street and the sea behind it in frame; slight hand shake, "
                 "the camera stays fixed, never descending, the camera never pans, turns or follows.", "parapet"),
        "K_R2": ("Handheld footage filmed from a top-floor window of a tall seafront hotel, high vantage, wide angle, "
                 "the tidal wave filling half the frame, its crest never cut off, people fleeing below, looking straight down the coastal street toward the sea; slight hand shake, the camera stays fixed, "
                 "never descending, the camera never pans, turns or follows.", "pencere"),
        "K_R3": ("Filmed from a high rooftop terrace on the hillside just above the seafront, high vantage, wide angle, "
                 "the coastal street and the apartment blocks below in frame; the camera stays fixed, never descending, "
                 "the camera never pans, turns or follows.", "teras_korkuluk"),   # 11 Kas (8): PASİF (denize uzak)
        # 11 Kas 2026 (8), Bahadır (2): K_R3 yerine yakın kadraj (birebir; ön plan korkuluk köşesi)
        "K_R4": ("Handheld footage filmed from the top-floor balcony of a seafront hotel right on the promenade, high "
                 "vantage, wide angle, the tidal wave filling half the frame, its crest never cut off, people fleeing below, the sea and the coastal street directly below in frame; slight hand shake, the "
                 "camera stays fixed, never descending, the camera never pans, turns or follows.", "korkuluk"),
    },
    PYROCLASTIC: {
        "K_V": ("Handheld footage filmed from a high rooftop terrace at the edge of the town, wide angle, the entire "
                "volcano from its base to its summit filling the upper half of the frame directly behind the houses, the "
                "town below in the lower half; slight hand shake, the camera stays fixed, never descending, the camera "
                "never pans, turns or follows.", None),   # 11 Kas (8) (1): elde çekim ifadesi
    },
    # 11 Kas 2026 (2), Bahadır: kilitli olaylara birebir kadraj (seçim spottan bağımsız; yerli kadrajlarla birlikte döner,
    # VERBATIM_WITH_NATIVE). Metin ön planı ve tek çekim kuyruğunu içerir (FULL_TEXT_FRAMES); "no person or face close
    # to the camera" camera_rules'tan gelir (Bahadır'ın metniyle birebir aynı sonuç)
    WILDFIRE: {
        "K_O3": ("Handheld footage filmed from the top-floor window of a tall house high on the hillside, high vantage, "
                 "wide angle, the burning slope and the street below both in frame; slight hand shake, the camera stays "
                 "fixed, never descending, the camera never pans, turns or follows, a window frame edge in the "
                 "foreground; one continuous shot, no zoom, no cuts.", "pencere_kenari"),
    },
    # helikopter kadraj kalıbıyla (helicopter_camera: geniş mahalle + alev duvarı, helikopter büyük ve yakın, ön plan boş)
    HELICOPTER: {
        "K_H3": ("Handheld footage filmed from the flat rooftop of a three-story house at the top of the street, high "
                 "wide view of the neighborhood and the wall of flames together, the helicopter large and close in "
                 "frame, never a distant dot; slight hand shake, the camera stays fixed, never descending, empty "
                 "foreground; no zoom, no cuts.", "boş"),
    },
    # mevcut bombalar kalıbı (volcano_camera): ortam metni "high vantage over {street} toward the erupting volcano"
    # yerinde, sabitlik cümlesi diğerleriyle aynı; sadece kamera noktası ve ön plan yeni. camera_rules kısaltmaları
    # (" toward the erupting volcano;" -> " toward the volcano;", üst üçte bir) diğer bombalar kadrajlarındaki gibi
    BOMBS: {
        "K_B3": ("Handheld footage filmed from the top-floor window of a tall house at the end of the street, high "
                 "vantage over {street} toward the erupting volcano; slight hand shake, the camera stays fixed, tilting "
                 "only slightly, never descending, the erupting volcano always visible in the upper third of the frame, "
                 "a window frame edge in the foreground; one continuous shot, no zoom, no cuts.", "pencere_kenari"),
    },
    VILLAGE: {
        "K_Y3": ("Handheld footage filmed from the flat rooftop of a tall stone house at the bottom of the village, high "
                 "vantage, facing up the slope with the lanes and houses below in frame; slight hand shake, the camera "
                 "stays fixed, tilting only slightly, never descending, the debris torrent in frame, a low parapet "
                 "edge in the foreground; one continuous shot, no zoom, no cuts.", "parapet"),   # 11 Kas (3): "always" çıktı
    },
}
# 11 Kas (2): PASİF birebir kadrajlar (rotasyona girmez, metin kayıtta). Heyelan köy K_Y3 havuz kelime kapısının
# "always in frame" köküne takıldı (core/pool_word_gate.py): talimat gereği eklenmedi, karar Bahadır'da (açmak: bu kümeden
# çıkar)
# 11 Kas (3), Bahadır (3): K_Y3 "the debris torrent always in frame" -> "the debris torrent in frame", AKTİF
# 11 Kas 2026 (8), Bahadır (2): dev dalga K_R3 (tepe terası, denize uzak) PASİF; yerine K_R4
PASSIVE_VERBATIM_FRAMES: dict[str, set[str]] = {TIDAL: {"K_R3"}}
# Metni ön planı ve kuyruğu zaten içeren birebir kadrajlar (verbatim_camera ön plan eklemez)
FULL_TEXT_FRAMES = {"K_O3", "K_H3", "K_B3", "K_Y3"}
# Birebir kadrajların yanında olayın yerli kadrajı da rotasyonda kalan olaylar (kül bulutu: hit kadrajı pasife alınamadı;
# 11 Kas (2): kilitli dört olayda yeni kadraj eklendi, mevcut kadrajlar duruyor)
VERBATIM_WITH_NATIVE = (PYROCLASTIC, WILDFIRE, HELICOPTER, BOMBS, VILLAGE)
# Birebir kadrajın ön plan cümlesi (FG_TEXT ile aynı metinler, cümle başı büyük harf)
_VERBATIM_TAIL = "one continuous shot, no zoom, no cuts."


def is_verbatim_frame(event: str, frame: dict | None) -> bool:
    return bool(frame) and frame.get("type") in VERBATIM_FRAMES.get(event, {})


def verbatim_variants(event: str) -> list[dict]:
    off = PASSIVE_VERBATIM_FRAMES.get(event, set())   # 11 Kas (2): pasif birebir kadrajlar
    return [{"type": k, "pos_spot": None, "fg": fg, "mode": None} for k, (_, fg) in VERBATIM_FRAMES.get(event, {}).items()
            if k not in off]


def verbatim_camera(event: str, frame: dict, volc_env: str | None = None) -> str:
    """Birebir kadrajın kamera cümlesi + ön plan + tek çekim kuyruğu (camera_rules ön plan yüzü yasağını ekler).
    11 Kas (2): FULL_TEXT_FRAMES metni olduğu gibi ({street}: volkan ortam metni, bombalar K_B3)."""
    text, fg = VERBATIM_FRAMES[event][frame["type"]]
    if frame["type"] in FULL_TEXT_FRAMES:
        if "{street}" in text:
            from core.skeleton_pipeline import volc_env_text
            text = text.replace("{street}", volc_env_text(event, volc_env) if volc_env else "the village street")
        return text
    if fg:
        lead = FG_TEXT[fg][0].upper() + FG_TEXT[fg][1:]
        return f"{text} {lead}, {_VERBATIM_TAIL}"
    return f"{text} {_VERBATIM_TAIL[0].upper()}{_VERBATIM_TAIL[1:]}"


def _choose_verbatim(event: str, native_frame: dict | None, hist: list[dict], rng: random.Random) -> tuple[dict, list]:
    """Birebir kadrajlar (+ VERBATIM_WITH_NATIVE'de yerli kadraj) arasından son 1 hariç eşit seçim (kadraj ekseni LRU)."""
    opts = verbatim_variants(event) + ([native_frame] if native_frame else [])
    used = [h.get("kadraj") for h in hist if h.get("kadraj") not in (None, "", "-")]
    last = used[-1:] if len(opts) > 1 else []
    cands = [f for f in opts if f["type"] not in last] or opts
    pick = rng.choice(cands)
    return pick, [f["type"] for f in opts if f not in cands]

# Volkan/çığ/deprem ön planı: (bugünkü metin, "boş" metni). Volkanda bugünkü metin perch'li ({perch} doldurulur).
NATIVE_FG = {"volcano": ("a {perch} railing corner in the foreground", "nothing in the foreground"),
             "volcano_long": ("a corner of the {perch} railing in the foreground", "nothing in the foreground"),
             "avalanche": ("the nearest buildings and a corner of the railing fill the lower half",
                           "the nearest buildings fill the lower half"),
             "earthquake": ("the street and a corner of the railing fill the lower part", "the street fills the lower part")}
NATIVE_FG_KEYS = ("korkuluk", "boş")


def family(event: str) -> str | None:
    if event in VOLCANO:
        return "volcano"
    if event in AVALANCHE:
        return "avalanche"
    if event in EARTHQUAKE:
        return "earthquake"
    if event == FIRE_TORNADO:
        return "fire_tornado"
    if event == METEOR:
        return "meteor"
    if event == LIBERTY:
        return "liberty"
    return None


def native(event: str, spot: str) -> tuple:
    return SPOT_FRAME[event][spot]


def fg_options(event: str, ftype: str, pos_spot: str | None, mode: str | None) -> tuple[str, ...]:
    """Ön plan anahtarları. Mod A'da yok (bugünkü cümle). Yerli (volkan/çığ/deprem) noktada korkuluk / boş."""
    if mode == "A" or family(event) in OWN_SPOT_ONLY or event == HELICOPTER:   # 29 Eki: meteor, helikopter
        return ()
    if pos_spot and native(event, pos_spot)[1] == NATIVE:
        return NATIVE_FG_KEYS
    off = PASSIVE_FG.get(event, {}).get(ftype, set())   # 11 Kas (2): pasif ön planlar
    return tuple(g for g in FRAME_FG[ftype] if g not in off)


def family_window(event: str, volc_env: str | None = None) -> str:
    """Volkan/çığ/deprem pencere kadrajı: ailenin kanıtlanmış şablonu, yer pencere (175 kelime için kısa)."""
    from core.skeleton_pipeline import VOLCANO_SHORT_CAMERA_EXCLUDED, volc_env_text
    tail = "one continuous shot, no zoom, no cuts."
    if event in VOLCANO:
        street = volc_env_text(event, volc_env) if volc_env else "the village street"
        if event in VOLCANO_SHORT_CAMERA_EXCLUDED:
            return (f"Handheld footage filmed through an open upper-floor window, high vantage looking down over "
                    f"{street} toward the erupting volcano; slight hand shake, the camera stays fixed at the window, "
                    f"tilting down no more than slightly and never descending, the erupting volcano always visible in the "
                    f"upper third of the frame, the edge of the open window frame at one side; {tail}")
        return (f"Handheld footage filmed through an open upper-floor window, high vantage over {street} toward the "
                f"erupting volcano; slight hand shake, the camera stays fixed at the window, tilting down only "
                f"slightly, never descending, the erupting volcano always visible in the upper third of the frame, the "
                f"open window frame edge at one side; {tail}")
    if event in AVALANCHE:
        return ("Handheld footage through an open chalet window, high vantage looking up a steep snowy slope where the "
                "avalanche is descending into the buildings just below it; the slope and the avalanche fill the upper "
                "half of the frame, the nearest buildings and the open window frame fill the lower half; slight hand "
                "shake, the camera stays fixed, tilting slightly and never descending; " + tail)
    return ("Handheld footage through an open upper-floor window, high vantage looking across the street at the buildings "
            "collapsing opposite; the collapsing buildings and the dust fill the upper two thirds of the frame, the "
            "street and the open window frame fill the lower part; strong hand shake from the ground tremor, the camera "
            "stays fixed and never descends; " + tail)


# 31 Eki (3), Bahadır (spot-ortam tutarlılığı): ortamla çelişen yer kelimesi sadece o ortamda nötr. Ortam A'daki kamera
# cümleleri (KANITLI; orman yangını balkonu 3M hit'in birebir cümlesi) aynen kalır.
ENV_CAMERA_NEUTRAL = {
    (HELICOPTER, "E"): (("high wide view of the neighborhood", "high wide view of the houses"),),   # bağ vadisi köyü
    (WILDFIRE, "E"): (("of a hillside house", "of a house"),),                                       # kırsal kasaba
    (VILLAGE, "E"): (("village square", "village lane"),),                                           # meydansız köy
}


def frame_camera(event: str, spot: str, frame: dict, volc_env: str | None = None, fire_env: str | None = None,
                 legacy=None, scene_env: str | None = None) -> str:
    """Kadraja göre kamera cümlesi; ortamla çelişen yer kelimesi o ortamda nötr (ENV_CAMERA_NEUTRAL)."""
    cam = _frame_camera(event, spot, frame, volc_env, fire_env, legacy, scene_env)
    for old, new in ENV_CAMERA_NEUTRAL.get((event, scene_env), ()):
        cam = cam.replace(old, new)
    return cam


def _frame_camera(event: str, spot: str, frame: dict, volc_env: str | None = None, fire_env: str | None = None,
                  legacy=None, scene_env: str | None = None) -> str:
    """Kadraja göre kamera cümlesi. legacy(event, spot, volc_env) -> bugünkü cümle (skeleton_pipeline verir)."""
    if is_verbatim_frame(event, frame):   # 11 Kas: birebir kadraj
        return verbatim_camera(event, frame, volc_env)
    ftype, pos_spot, fg, mode = frame["type"], frame.get("pos_spot"), frame.get("fg"), frame.get("mode")
    fam = family(event)
    if pos_spot and (mode == "A" or native(event, pos_spot)[1] == NATIVE):
        cam = legacy(event, pos_spot, volc_env)
        if native(event, pos_spot)[1] == NATIVE and fg == "boş" and fam not in OWN_SPOT_ONLY:
            from core.skeleton_pipeline import VOLCANO_SHORT_CAMERA_EXCLUDED
            key = (("volcano_long" if event in VOLCANO_SHORT_CAMERA_EXCLUDED else "volcano") if fam == "volcano"
                   else fam)
            old, new = NATIVE_FG[key]
            old = old.format(perch=native(event, pos_spot)[3])
            assert cam.count(old) == 1, (event, pos_spot, old)
            cam = cam.replace(old, new)
        return cam
    if ftype == "pencere" and fam in ("volcano", "avalanche", "earthquake"):
        return family_window(event, volc_env)
    data = FRAME_EVENTS[event]
    scene = FIRE_SCENE[fire_env] if fam == "fire_tornado" else data["scene"]
    if scene_env and scene_env != "A":   # 21 Eki (Aşama 5): ortam seçiliyse sahne genel, ayrıntı Setting satırından
        from core.scene_env import GENERIC_SCENE
        scene = GENERIC_SCENE.get(event, scene)
    if pos_spot:
        _, _, pos, perch = native(event, pos_spot)
        if frame.get("marina_k"):   # 2 Ara (madde 2): marina kamera noktası K1-K3 (K1 = bu yer metni, birebir)
            from core.marina_axes import camera_pos
            pos = camera_pos(frame["marina_k"])
    else:
        pos, perch = data.get("lib", {}).get(ftype, LIB_POS[ftype])
        pos = pos.format(scene=scene or "")
    fg_text = FG_TEXT[fg] if fg else None
    if event == HELICOPTER:   # 29 Eki: yüksek, geniş, helikopter büyük ve yakın
        return helicopter_camera(pos)
    if fam == "fire_tornado":
        return fire_tornado_b(pos, perch, fg_text)
    return generic_camera(ftype, pos, perch, scene, data["threat"], fg_text)


# ── Seçim ────────────────────────────────────────────────────────────────────────────────────────────────────────
def side_rng() -> random.Random:
    """Ana rastgele akışı TÜKETMEYEN ikinci akış (durumun özetinden tohum): mevcut seçimler tohum başına aynı kalır."""
    digest = hashlib.sha256(repr(random.getstate()).encode()).hexdigest()
    return random.Random(int(digest[:16], 16))


def frame_depth(n_types: int) -> int:
    """Kadraj LRU derinliği: son 2 hariç; 3 ya da daha az seçenekte son 1; tek seçenekte yok."""
    return 0 if n_types <= 1 else (1 if n_types <= 3 else 2)


def _lru(options: list, used: list, depth: int) -> tuple[list, list]:
    recent = [u for u in used if u not in (None, "", "-")][-depth:] if depth else []
    cands = [o for o in options if o not in set(recent)]
    if not cands:
        return list(options), []
    return cands, [o for o in options if o in set(recent)]


def _weighted(options: list[str], rng) -> str:
    return rng.choices(options, weights=[FRAME_WEIGHTS[o] for o in options], k=1)[0]


def choose_frame(event: str, spot: str, pool: list[str], risky: set[str], hist: list[dict],
                 rng: random.Random, blocked: set[str] | None = None) -> tuple[dict, dict]:
    """11 Kas: birebir kadrajlı olaylarda (VERBATIM_FRAMES) kadraj birebir kadrajlardan (+ yerli kadraj, kül bulutu);
    diğer olaylarda _choose_frame_core aynen (aynı rastgele çekimler)."""
    if not verbatim_variants(event):   # 11 Kas (2): aktif birebir kadrajı olmayan olay (pasif K_Y3) eski yol
        return _choose_frame_core(event, spot, pool, risky, hist, rng, blocked)
    native_frame, excluded = (_choose_frame_core(event, spot, pool, risky, hist, rng, blocked)
                              if event in VERBATIM_WITH_NATIVE else (None, {}))
    frame, gone = _choose_verbatim(event, native_frame, hist, rng)
    if frame is not native_frame:
        excluded = {}
    excluded["kadraj"] = gone
    return frame, excluded


def _choose_frame_core(event: str, spot: str, pool: list[str], risky: set[str], hist: list[dict],
                       rng: random.Random, blocked: set[str] | None = None) -> tuple[dict, dict]:
    """(frame, elenenler). pool: bu üretimde kamera yeri ödünç alınabilecek spotlar (görünüm/ortam süzülmüş). risky:
    seçilen beat'lerin dışlandığı spotlar (orada kamera olmaz; pencere balkon riskini de taşır). blocked: 21 Eki
    (Aşama 5) ortamla çelişen kamera noktaları (spot adı ya da "lib:<tip>")."""
    blocked = (blocked or set()) | retired_positions(event)   # 3 Kas: pasif kamera noktaları
    # 31 Eki (3): rotasyon sadece KANITLI kadraj/ön plan (+ yetersizlik koruması); pencere DENEME (core.proven_axes)
    import core.proven_axes as pa
    rot = pa.allowed_variants(event, spot, _all_frames_core(event, spot, pool, risky, blocked))   # 11 Kas: yerli varyantlar
    g_types, g_fgs = pa.frame_guards(event, spot, rot)   # koruma tipleri / ön planları (en fazla %20)

    def in_rot(t, ps="*", m="*", fg="*"):
        return any(f["type"] == t and (ps == "*" or f.get("pos_spot") == ps) and (m == "*" or f.get("mode") == m)
                   and (fg == "*" or f.get("fg") == fg) for f in rot)
    pool = [s for s in pool if s not in blocked]
    if family(event) in OWN_SPOT_ONLY:   # 29 Eki: meteor kadrajı kendi kamera noktası (ödünç yok)
        pool = [spot]
    types = FRAME_EVENTS[event]["types"]
    fam = family(event)
    risky_types = {native(event, s)[0] for s in risky if s in SPOT_FRAME[event]}
    if "balkon" in risky_types:
        risky_types.add("pencere")
    available, pos_for = [], {}
    for t in types:
        if native(event, spot)[0] == t and spot not in blocked:
            available.append(t)
            pos_for[t] = [spot]
            continue
        natives = [s for s in pool if s in SPOT_FRAME[event] and native(event, s)[0] == t]
        usable = [s for s in natives if s not in risky]
        if natives:
            if usable:
                available.append(t)
                pos_for[t] = usable
        elif t not in risky_types and (fam not in ("volcano", "avalanche", "earthquake") or t == "pencere") \
                and t != "teras" and f"lib:{t}" not in blocked and fam not in OWN_SPOT_ONLY:
            available.append(t)
            pos_for[t] = [None]
    if not available:   # güvenlik: seçilen spotun kendi tipi her zaman vardır (izinli listede değilse bile)
        t = native(event, spot)[0]
        available, pos_for = [t], {t: [spot]}
        # 3 Kas: kendi noktası pasifse ve başka aday yoksa ilk pasif olmayan nokta (yoksa eski davranış)
        alt = [s for s in SPOT_FRAME[event] if s not in blocked]
        if spot in blocked and alt:
            t = native(event, alt[0])[0]
            available, pos_for = [t], {t: [alt[0]]}
    # 31 Eki (3): rotasyon süzgeci (aday kalmazsa eski liste: aday hiç tükenmez)
    available = [t for t in available if in_rot(t)] or available
    pos_for = {t: ([p for p in ps if in_rot(t, p)] or ps) for t, ps in pos_for.items()}
    excluded = {}
    # 31 Eki (3): derinlik rotasyondaki tip sayısıyla (2 tipte son 1; tüm tip sayısı ikisini de elerdi)
    used_k = [h.get("kadraj") for h in hist]
    guarded = pa.guard_lru(available, used_k, frame_depth(len(types)), g_types & set(available))
    if guarded:   # 31 Eki (3): koruma tipi en fazla %20, art arda gelmez; kanıtlı tip tekrar edebilir
        cands, excluded["kadraj"] = guarded
        ftype = pa.guard_pick(rng, cands, g_types, FRAME_WEIGHTS)
    else:
        cands, excluded["kadraj"] = _lru(available, used_k, min(frame_depth(len(types)), frame_depth(len(available))))
        ftype = _weighted(cands, rng)
    pos_spot = pos_for[ftype][0] if len(pos_for[ftype]) == 1 else rng.choice(pos_for[ftype])
    mode = None
    if pos_spot and native(event, pos_spot)[1] == AB:
        if pos_spot == spot:   # 21 Eki (Aşama 5): mod A sadece kendi spotunun kendi eski cümlesi
            modes = [m for m in ("A", "B") if in_rot(ftype, pos_spot, m)] or ["A", "B"]
            modes, excluded["kamera_modu"] = _lru(modes, [h.get("kamera_modu") for h in hist], 1 if len(modes) > 1 else 0)
            mode = rng.choice(modes)
        # ödünç nokta: mod ekseni yok (None), cümle her zaman yeni sabit-yüksek şablon (mod A ödünç alınmaz)
    fgs = list(fg_options(event, ftype, pos_spot, mode))
    fgs = [g for g in fgs if in_rot(ftype, pos_spot, mode, g)] or fgs
    fg = None
    if fgs:
        g_fg = {g for g in fgs if (ftype, pos_spot, mode, g) in g_fgs}
        guarded = pa.guard_lru(fgs, [h.get("on_plan") for h in hist], 1, g_fg)
        if guarded:   # 31 Eki (3): koruma ön planı en fazla %20
            fgs, excluded["on_plan"] = guarded
            fg = pa.guard_pick(rng, fgs, g_fg)
        else:
            fgs, excluded["on_plan"] = _lru(fgs, [h.get("on_plan") for h in hist], 1 if len(fgs) > 1 else 0)
            fg = rng.choice(fgs)
    return {"type": ftype, "pos_spot": pos_spot, "fg": fg, "mode": mode}, excluded


def frame_label(frame: dict | None) -> str:
    if not frame:
        return "-"
    mode = {"A": "A (mevcut)", "B": "B (sabit)"}.get(frame.get("mode"), "-")
    return (f"kadraj={frame['type']} · ön plan={frame.get('fg') or '-'} · kamera modu={mode}"
            + (f" · kamera noktası={frame['pos_spot']}" if frame.get("pos_spot") else " · kamera noktası=kütüphane"))


def all_frames(event: str, spot: str, pool: list[str], risky: set[str] | None = None,
               blocked: set[str] | None = None) -> list[dict]:
    """Bu spotta olası tüm kadraj varyantları (testler, kural denetimi, K5 sığma koruması). risky verilirse seçilen
    beat'lerin dışlandığı spotlar ödünç alınmaz; blocked: ortamla çelişen noktalar (choose_frame ile aynı süzgeç).
    11 Kas: birebir kadrajlı olayda birebir kadrajlar (+ kül bulutunda yerli varyantlar)."""
    if verbatim_variants(event):
        native = _all_frames_core(event, spot, pool, risky, blocked) if event in VERBATIM_WITH_NATIVE else []
        return verbatim_variants(event) + native
    return _all_frames_core(event, spot, pool, risky, blocked)


def _all_frames_core(event: str, spot: str, pool: list[str], risky: set[str] | None = None,
                     blocked: set[str] | None = None) -> list[dict]:
    risky = risky or set()
    blocked = (blocked or set()) | retired_positions(event)   # 3 Kas: pasif kamera noktaları (choose_frame ile aynı)
    pool = [s for s in pool if s not in blocked]
    if family(event) in OWN_SPOT_ONLY:   # 29 Eki: choose_frame ile aynı
        pool = [spot]
    risky_types = {native(event, s)[0] for s in risky if s in SPOT_FRAME[event]}
    if "balkon" in risky_types:
        risky_types.add("pencere")
    out = []
    for t in FRAME_EVENTS[event]["types"]:
        if native(event, spot)[0] == t and spot not in blocked:
            spots = [spot]
        else:
            natives = [s for s in pool if s in SPOT_FRAME[event] and native(event, s)[0] == t]
            if natives:
                natives = [s for s in natives if s not in risky]
                if not natives:
                    continue
            elif t in risky_types:
                continue
            if natives:
                spots = natives
            elif t == "teras" or (family(event) in ("volcano", "avalanche", "earthquake") and t != "pencere") \
                    or f"lib:{t}" in blocked or family(event) in OWN_SPOT_ONLY:
                continue
            else:
                spots = [None]
        for ps in spots:
            modes = ["A", "B"] if ps == spot and native(event, ps)[1] == AB else [None]
            for m in modes:
                fgs = fg_options(event, t, ps, m) or (None,)
                for fg in fgs:
                    out.append({"type": t, "pos_spot": ps, "fg": fg, "mode": m})
    return out
