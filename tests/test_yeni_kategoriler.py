#!/usr/bin/env python3
"""8 Ara 2026, Bahadır: 🆕 Yeni menüsü, 6 yeni kod hikâyeli kategori (core/yeni_kategoriler.py).
Metinler talimattan birebir; prompt sırası; tüm kombinasyonlarda ≤230 kelime / ≤1400 karakter; yasaklı araç fiilleri,
"a crowd", Asya setting'i, lav modunda "rain" kökü yok; dashcam/güvenlik kamerası cümlelerinde "hand shake" yok;
iskelet K|M|F son 5, K art arda aynı değil, coğrafya son 2 (yalnız rastgele), ışık son 1, iptaller sayılmaz (sahte
geçmiş); Onay satırları; pipeline (GPT yok) ve Telegram akışı. Ağ yok, Kie/GPT çağrısı yok.

9 Ara 2026 v2: SPEC = v1 metinleri (yk.MODES_V1'de bayt bayt), SPEC_V2 = aktif metinler (yk.MODES). Patlama/ateş
kelimesi yok, patlama yasağı satırı her promptta, açılışlarda rakamlı insan, pasifler seçilmez, dolu M2+F3 yasak,
re-roll'da önceki Onay'ın M/F'si tekrar etmez (tests/test_yeni_kategoriler.py TestV2)."""
import asyncio
import json
import logging
import os
import random
import re
import sys
import unittest
from unittest.mock import AsyncMock, patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for p in (ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("KIE_API_KEY", "test")
os.environ.setdefault("OPENAI_API_KEY", "test")
os.environ.setdefault("NOTION_SOCIAL_TOKEN", "test")
os.environ.setdefault("NOTION_DB_YOUTUBE_OTOMASYON", "test")

import core.yeni_kategoriler as yk   # noqa: E402
import core.kamera_simge as ks   # noqa: E402  (17 Ara gece)
import core.kamera_menu as km   # noqa: E402

ORTAK_EK = ("the camera stays fixed, never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or "
            "face close to the camera. All people are ordinary civilians in everyday clothes, natural light, never CGI. "
            "Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or "
            "flags.")
# Talimat metinleri birebir (8 Ara 2026, v1: artık yk.MODES_V1)
SPEC = {
    "kum_firtinasi": {
        "opening": "From the first frame a towering wall of orange dust, many times taller than the buildings, sweeps across the city toward the camera; ten people on the street below run for the doorways as cars switch on their headlights.",
        "M1": "The dust wall swallows the far end of the street and the buildings vanish one by one.",
        "M2": "Palm trees bend hard and a shop awning tears loose and tumbles down the street.",
        "F1": "The dust wall reaches the camera and the whole street turns dark orange, headlights glowing through it.",
        "F2": "The tall gas station sign snaps at its pole and crashes down onto the forecourt.",
        "K1": "Handheld footage filmed on the rooftop terrace of a building at the end of a wide boulevard, high vantage facing the incoming dust wall; slight hand shake,",
        "K2": "Handheld footage filmed from an upper-floor balcony on the corner of a crossroads, high vantage facing the incoming dust wall; slight hand shake,",
        "K3": "Handheld footage filmed from under the canopy of a gas station, the fuel pumps in the foreground, facing the incoming dust wall across the road; slight hand shake,",
        "G1": "Setting: a desert city of stucco houses, palm-lined boulevard, pickup trucks, in the American Southwest.",
        "G2": "Setting: a small West Texas town with a water tower, low brick shops and pickup trucks.",
        "G3": "Setting: the outskirts of a desert city with a distant casino-hotel skyline, wide roads and pickup trucks.",
        "G4": "Setting: a northern Mexican town of colorful stucco houses, a church bell tower and pickup trucks.",
        "L1": "Hot afternoon light.", "L2": "Low evening sun.",
    },
    "nehir_kopru": {
        "opening": "From the first frame a swollen brown river full of tree trunks races under a road bridge in a town, already over its banks; eight people run off the bridge toward the camera.",
        "M1": "A huge floating tree trunk smashes into the bridge railing and tears a whole section of it into the river.",
        "M2": "The river spills into the riverside street and the parked cars start to float away with the current.",
        "F1": "The middle span of the bridge breaks and drops into the river.",
        "F2": "The foundation of a riverside house gives way and the house sinks into the current.",
        "K1": "Handheld footage filmed from the upper floor of a riverside building, high vantage looking at the bridge and the river; slight hand shake,",
        "K2": "Handheld footage filmed from a hillside terrace above the river town, high vantage looking down at the bridge; slight hand shake,",
        "K3": "Dashcam footage from a car stopped on the road just before the bridge, the windshield, wipers and dashboard edge in the foreground, the bridge and the river ahead;",
        "G1": "Setting: a small Midwestern American town with a steel truss bridge, red brick main street and pickup trucks.",
        "G2": "Setting: a Vermont village with a red covered wooden bridge, white clapboard houses and a church steeple.",
        "G3": "Setting: a German valley town of half-timbered houses and an old stone arch bridge.",
        "G4": "Setting: a northern Italian mountain town of stone houses with a stone bridge and a bell tower.",
        "L1": "Heavy rain under grey low clouds.", "L2": "Overcast light after the storm.",
    },
    "dolu": {
        "opening": "From the first frame golf-ball-sized hailstones pound a busy street, bouncing high off the asphalt; six people run under the shop awnings holding bags over their heads.",
        "M1": "The hail cracks the windshields of the parked cars one after another.",
        "M2": "A cafe's canvas awning rips under the weight of the hail and collapses.",
        "F1": "The glass roof of a bus shelter shatters under the hail as the people inside run out.",
        "F2": "Hailstones the size of baseballs smash through the windows of a parked car.",
        "K1": "Handheld footage filmed on a high balcony above the street, high vantage; slight hand shake,",
        "K2": "Handheld footage filmed from inside a shop behind its large front window, the glass and window frame in the foreground, hail bouncing off the glass, the street outside; slight hand shake,",
        "G1": "Setting: a Texas town of low brick shops, wide street, pickup trucks and an American flag on a pole.",
        "G2": "Setting: a Colorado city street with mountains behind, brick buildings and pickup trucks.",
        "G3": "Setting: a northern Italian town square of arcaded buildings and small cars.",
        "G4": "Setting: a Spanish town street of white houses with iron balconies and small cars.",
        "L1": "Dark green storm light.", "L2": "Grey storm light.",
    },
    "falez": {
        "opening": "From the first frame a huge slab of the canyon wall above a lake cracks loose and starts to lean out over the water; twelve tourist boats packed with people float right below it.",
        "M1": "The slab plunges into the lake and a wall of water surges out toward the boats.",
        "M2": "Falling rocks smash the bow of the nearest tour boat and it starts to take on water.",
        "F1": "The wave lifts the nearest boats and throws them against each other.",
        "F2": "The wave sweeps over the small beach below and drags umbrellas and kayaks into the water.",
        "K1": "Handheld footage filmed from a viewpoint on the opposite cliff top, high vantage looking at the canyon wall and the boats; slight hand shake,",
        "K2": "Handheld footage filmed from the upper deck of a large tour boat anchored further out, high vantage looking at the cliff; slight hand shake,",
        "G1": "Setting: a red-rock canyon lake in Arizona with houseboats and speedboats.",
        "G2": "Setting: a Californian sea cliff above a beach full of sunbathers, surfboards and lifeguard towers.",
        "G3": "Setting: golden limestone sea cliffs in southern Portugal above a beach full of sunbathers and small boats.",
        "L1": "Bright midday sun.", "L2": "Warm afternoon light.",
    },
    "yagmur_bombasi": {
        "opening": "From the first frame a massive dark column of rain crashes down from a single storm cloud onto the lake beside the town, the water exploding outward in a white ring.",
        "M1": "The burst of wind races across the lakeside park, flattening the trees; eight people run into the hotel lobby.",
        "M2": "The burst of wind lifts the boats at the dock and throws them onto the pier.",
        "F1": "The rain wall hits the waterfront street and rips the roof off a lakeside cafe.",
        "F2": "A large tree snaps and falls across the waterfront street.",
        "K1": "Handheld footage filmed from the balcony of a lakeside hotel, high vantage looking at the lake and the waterfront; slight hand shake,",
        "K2": "Handheld footage filmed from a hillside terrace above the lake town, high vantage; slight hand shake,",
        "K3": "Security camera footage from a camera mounted high on the corner of a lakeside hotel, wide angle, slightly grainy, the lake and the waterfront below;",
        "G1": "Setting: an Arizona desert lake town with palm trees and boat docks.",
        "G2": "Setting: a Midwestern American lake town with wooden docks, a white lighthouse and pickup trucks.",
        "G3": "Setting: an Italian lake town of pastel villas, stone promenade and small boats.",
        "L1": "Dark storm light.", "L2": "Late afternoon storm light.",
    },
    "lav_patlamasi": {
        "opening": "From the first frame the volcano right behind the town erupts in tall fountains of glowing lava from its crater, and glowing rocks fall onto the street and punch through the roofs; eight people sprint down the street toward the camera.",
        "M1": "A glowing rock smashes through the roof of a house across the street and flames burst from its windows.",
        "M2": "A glowing rock slams into the street right behind the fleeing people and shatters into burning fragments.",
        "F1": "A glowing boulder smashes into a parked pickup truck and it bursts into flames.",
        "F2": "A large glowing rock crashes through the church roof and its bell tower starts to burn.",
        "K1": "Handheld footage filmed on a rooftop terrace across the street, high vantage facing the erupting volcano, the whole volcano visible above the rooftops; slight hand shake,",
        "K2": "Handheld footage filmed from the upper floor of a corner building at a crossroads, high vantage facing the erupting volcano above the rooftops; slight hand shake,",
        "MOD_EK": "The lava flows only down the volcano's slope far above the town and never reaches the houses. The glowing rocks are real volcanic rocks, never missiles, never fireballs, no explosions.",
        "G1": "Setting: a Hawaiian town of wooden plantation houses with tin roofs, palm trees and pickup trucks.",
        "G2": "Setting: a Mexican town of colorful stucco houses with a tiled church dome and pickup trucks.",
        "G3": "Setting: a Sicilian town of grey stone houses with a baroque church and small cars.",
        "G4": "Setting: a southern Chilean lake town of wooden houses with shingle roofs and pickup trucks.",
        "L1": "Dusk, the lava glowing against a darkening sky.", "L2": "Hazy late afternoon light under the ash plume.",
    },
}
# 9 Ara 2026 v2: talimat ve kararlardan birebir (aktif metinler)
PATLAMA = ("No explosions, no fireballs, no giant splashes; the camera keeps the same height and position from the "
           "first to the last frame.")
PATLAMA_LAV = "No explosions, fireballs or splashes; camera height and position never change."
SPEC_V2 = {mod: {k: v for k, v in want.items() if k != "MOD_EK"} for mod, want in SPEC.items()}
SPEC_V2["kum_firtinasi"].update({
    "opening": "From the first frame a towering wall of orange dust, many times taller than the buildings, sweeps across the town toward the camera; ten people in the street run for the doorways as cars switch on their headlights.",
    "M2": "Tumbleweeds race down the street and a shop awning tears loose and tumbles away.",
    "F3": "The tall gas station sign shakes violently in the wind and vanishes into the dust.",
    "MOD_EK": PATLAMA})
del SPEC_V2["kum_firtinasi"]["F2"]
SPEC_V2["nehir_kopru"].update({
    "opening": "From the first frame a swollen brown river full of tree trunks races under the town's road bridge, already over its banks and pouring into the riverside street; eight people sprint off the bridge toward the camera.",
    "F1": "The middle span of the bridge sags, twists and breaks away into the river, and the brown current pours over the broken bridge.",
    "F2": "The foundation of a riverside house gives way and the current carries the house downstream.",
    "L1": "Heavy rain streaks clearly across the frame under grey low clouds.",
    "MOD_EK": "The water spills sideways, never shooting up in a tall column. " + PATLAMA})
SPEC_V2["dolu"].update({
    "F3": "Under the weight of the hail the canvas awning over the shop entrance tears and collapses, dumping a heap of ice onto the sidewalk.",
    "MOD_EK": PATLAMA})
del SPEC_V2["dolu"]["F2"]
SPEC_V2["falez"].update({"MOD_EK": "Falling rock raises only brown dust, never fire. " + PATLAMA,
                         # 9 Ara (2) Aşama 3: rakamlı insan
                         "opening": "From the first frame a huge slab of the canyon wall above a lake cracks loose and starts to lean out over the water; twelve tourist boats, each carrying eight people, float right below it."})
SPEC_V2["yagmur_bombasi"].update({
    "opening": "From the first frame a massive dark column of rain pours down from a single storm cloud onto the lake beside the town, the lake surface churning white where it hits; eight people on the waterfront run for the buildings.",
    "M3": "A large tree snaps and falls across the waterfront street as four people run for the hotel.",
    "F3": "The burst of wind lifts the boats at the dock and throws them onto the pier.",
    "MOD_EK": PATLAMA})
del SPEC_V2["yagmur_bombasi"]["M2"], SPEC_V2["yagmur_bombasi"]["F2"]
SPEC_V2["lav_patlamasi"].update({
    "opening": "From the first frame the volcano right behind the town erupts in tall fountains of glowing lava from its crater, and dark volcanic rocks with glowing cracks are already landing on the street and punching through the roofs; eight people sprint down the street toward the camera.",
    "M1": "A dark volcanic rock with glowing cracks smashes through the roof of a house across the street and flames burst from its windows.",
    "M2": "A dark volcanic rock with glowing cracks slams into the street right behind the fleeing people and shatters into burning fragments.",
    "F2": "A large dark volcanic rock with glowing cracks crashes through the church roof and its bell tower starts to burn.",
    "F3": "A heavy volcanic rock lands on a parked pickup truck and crushes its cab flat.",
    "MOD_EK": "Lava never reaches the houses. Rocks fall in short arcs, no smoke trails, never like meteors. " + PATLAMA_LAV})
del SPEC_V2["lav_patlamasi"]["F1"]
# 9 Ara (2) Aşama 2: lav coğrafyasının en az yarısı ABD
SPEC_V2["lav_patlamasi"].update({
    "G5": "Setting: a Washington State mountain town of wooden houses among firs and pickup trucks.",
    "G6": "Setting: an Alaskan town of colorful wooden houses with tin roofs and pickup trucks."})
# 9 Ara (2) Aşama 6: dolu + yağmur bombası v3 metinleri (tests/test_asama6_yeni.py); pasifler v2 metniyle
_PRE6 = {mod: dict(want) for mod, want in SPEC_V2.items()}
SPEC_V2["dolu"].update({
    "opening": "From the first frame a dense curtain of golf-ball-sized hail hammers the street, bouncing high off the asphalt and car roofs; six people sprint for cover holding bags over their heads.",
    "M3": "The hail smashes the rear and side windows of the parked cars, glass scattering across the road.",
    "F1": "The glass roof of the bus shelter across the street breaks apart under the hail as two people run from it.",
    "F4": "The large front window of the shop across the street cracks and caves inward in pieces under the hail.",
    "G1": "Setting: a Texas town of low brick shops, wide street, pickup trucks and a red-brick courthouse with a clock tower."})
del SPEC_V2["dolu"]["M1"], SPEC_V2["dolu"]["F3"]
SPEC_V2["yagmur_bombasi"].update({
    "opening": "From the first frame a dark curtain of torrential rain drops out of a single storm cloud onto the lake beside the town and spreads sideways in a wide white wall where it hits the water; eight people on the waterfront run for the buildings.",
    "MOD_EK": "It is a rain downburst: no funnel, no tornado, nothing spinning. " + PATLAMA})
# 22 Ara (madde 6): köprü M1 ve M2 pasif (metinleri mids_pasif'te, gerekçeli)
PASIF_V2 = {"kum_firtinasi": ((), ("F2",)), "nehir_kopru": (("M1", "M2"), ()), "dolu": (("M1",), ("F2", "F3")), "falez": ((), ("F2",)),   # 1 Oca 2027: kano finali
            "yagmur_bombasi": (("M2",), ("F2",)), "lav_patlamasi": ((), ("F1",))}
# 10 Ara 2026 (Bahadır), kamera çeşitliliği + simge yapı (core/kamera_simge.py): aktif kamera ve coğrafya metinleri
# birebir. Alçak açılar (gas station / dashcam / dükkân camı / güvenlik kamerası) ve simgesiz coğrafyalar pasif
# (cameras_pasif / geos_pasif, metniyle); SPEC_V2 kamera/coğrafya metinleri 10 Ara öncesi kilit olarak duruyor.
# Kamera metnindeki {landmark} coğrafyanın simge yapısıyla dolar; stil ekinde setting'den önce simge satırı.
SPEC_10ARA_RAW = {'kum_firtinasi': {'cameras': {'K1': 'Handheld footage filmed on the rooftop terrace of a building at the end of a '
                                     'wide boulevard, high vantage facing the incoming dust wall; slight hand shake,',
                               'K2': 'Handheld footage filmed from an upper-floor balcony on the corner of a '
                                     'crossroads, high vantage facing the incoming dust wall; slight hand shake,',
                               'K4': 'Handheld footage filmed from the top floor of a tall building further back, '
                                     'high vantage over the whole town and the incoming dust wall, the {landmark} in '
                                     'view; slight hand shake,'},
                   'geos': {'G5': ('Setting: the desert outskirts of Las Vegas, stucco houses, wide roads and pickup '
                                   'trucks, the Las Vegas Strip skyline in the distance.',
                                   'Las Vegas Strip skyline'),
                            'G6': ('Setting: a Dallas district of low brick shops, wide roads and pickup trucks, '
                                   'Reunion Tower in the distance.',
                                   'Reunion Tower'),
                            'G7': ('Setting: a Mexico City avenue of colonial stone buildings and small cars, the '
                                   'Angel of Independence column in the distance.',
                                   'Angel of Independence column')},
                   'cameras_pasif': ['K3'],
                   'geos_pasif': ['G1', 'G2', 'G3', 'G4'],
                   'short': False},
 'nehir_kopru': {'cameras': {'K1': 'Handheld footage filmed from the upper floor of a riverside building, high '
                                   'vantage looking at the bridge and the river; slight hand shake,',
                             'K2': 'Handheld footage filmed from a hillside terrace above the river town, high '
                                   'vantage looking down at the bridge and the {landmark}; slight hand shake,',
                             'K4': 'Handheld footage filmed from the top floor of a building on the opposite bank, '
                                   'same height, looking diagonally at the bridge; slight hand shake,'},
                 'geos': {'G5': ('Setting: a St. Louis riverside street with a steel road bridge, the Gateway Arch '
                                 'behind.',
                                 'Gateway Arch'),
                          'G6': ('Setting: a Washington river town with a steel truss bridge below snowy Mount '
                                 'Rainier.',
                                 'peak of Mount Rainier'),
                          'G7': ('Setting: riverside Pisa with a stone arch bridge, the Leaning Tower of Pisa '
                                 'behind.',
                                 'Leaning Tower of Pisa'),
                          'G8': ('Setting: a Bavarian river town with a stone bridge, Neuschwanstein Castle on the '
                                 'hill.',
                                 'Neuschwanstein Castle')},
                 'cameras_pasif': ['K3'],
                 'geos_pasif': ['G1', 'G2', 'G3', 'G4'],
                 'short': True},
 'dolu': {'cameras': {'K1': 'Handheld footage filmed on a high balcony above the street, high vantage; slight hand '
                            'shake,',
                      'K3': 'Handheld footage filmed from the top floor of the building on the opposite corner, at '
                            'the same height, looking diagonally down the street; slight hand shake,',
                      'K4': 'Handheld footage filmed from a rooftop terrace higher up and further back, high vantage '
                            'over the whole street and the {landmark}; slight hand shake,'},
          'geos': {'G5': ('Setting: a Dallas street of low brick shops, wide street and pickup trucks, Reunion Tower '
                          'in the distance.',
                          'Reunion Tower'),
                   'G6': ('Setting: a Colorado Springs street of brick buildings and pickup trucks, snowy Pikes Peak '
                          'behind.',
                          'summit of Pikes Peak'),
                   'G7': ('Setting: a Chicago street of brick buildings under elevated train tracks and yellow cabs, '
                          'the Willis Tower on the skyline.',
                          'Willis Tower'),
                   'G8': ('Setting: a Barcelona street of stone buildings with iron balconies and small cars, the '
                          'Sagrada Família in the distance.',
                          'Sagrada Família')},
          'cameras_pasif': ['K2'],
          'geos_pasif': ['G1', 'G2', 'G3', 'G4'],
          'short': False},
 'falez': {'cameras': {'K1': 'Handheld footage filmed from a viewpoint on the opposite cliff top, high vantage '
                             'looking at the canyon wall and the boats; slight hand shake,',
                       'K2': 'Handheld footage filmed from the upper deck of a large tour boat anchored further out, '
                             'high vantage looking at the cliff; slight hand shake,',
                       'K3': 'Handheld footage filmed from a higher clifftop lookout further back, high vantage over '
                             'the whole cliff, the boats and the {landmark}; slight hand shake,'},
           'geos': {'G4': ('Setting: a Big Sur sea cliff above a cove with kayaks and small tour boats, Bixby Bridge '
                           'in the distance.',
                           'Bixby Bridge'),
                    'G5': ('Setting: a sea cliff at the edge of San Francisco Bay with tour boats and sailboats, the '
                           'Golden Gate Bridge in the distance.',
                           'Golden Gate Bridge'),
                    'G6': ('Setting: a granite sea cliff in Rio de Janeiro bay with tour boats, the Christ the '
                           'Redeemer statue on the far hill.',
                           'Christ the Redeemer statue')},
           'cameras_pasif': [],
           'geos_pasif': ['G1', 'G2', 'G3'],
           'short': False},
 'yagmur_bombasi': {'cameras': {'K1': 'Handheld footage filmed from the balcony of a lakeside hotel, high vantage '
                                      'looking at the lake and the waterfront; slight hand shake,',
                                'K2': 'Handheld footage filmed from a hillside terrace above the lake town, high '
                                      'vantage, the {landmark} in view; slight hand shake,',
                                'K3': 'Security camera footage from a camera mounted high on the corner of a '
                                      'lakeside hotel, wide angle, slightly grainy, the lake and the waterfront '
                                      'below;',
                                'K4': 'Handheld footage filmed from the top floor of a waterfront building across '
                                      'the harbor, same height, looking diagonally at the lake; slight hand shake,'},
                    'geos': {'G4': ('Setting: the Chicago lakefront with a harbor and boats, the Willis Tower on the '
                                    'skyline.',
                                    'Willis Tower'),
                             'G5': ('Setting: the Lake Union waterfront in Seattle with houseboats, the Space Needle '
                                    'behind.',
                                    'Space Needle'),
                             'G6': ('Setting: a Bavarian lake town with small boats, Neuschwanstein Castle on the '
                                    'hill.',
                                    'Neuschwanstein Castle')},
                    'cameras_pasif': [],
                    'geos_pasif': ['G1', 'G2', 'G3'],
                    'short': False},
 'lav_patlamasi': {'cameras': {'K1': 'Handheld footage filmed on a rooftop terrace across the street, high vantage '
                                     'facing the erupting volcano, the whole volcano visible above the rooftops; '
                                     'slight hand shake,',
                               'K2': 'Handheld footage filmed from the upper floor of a corner building at a '
                                     'crossroads, high vantage facing the erupting volcano above the rooftops; '
                                     'slight hand shake,',
                               'K3': 'Handheld footage filmed from a higher hillside terrace further back, over the '
                                     'whole town, the volcano and the {landmark}; slight hand shake,'},
                   'geos': {'G1': ('Setting: a Hawaiian town of plantation houses, Diamond Head crater behind.',
                                   'Diamond Head crater'),
                            'G5': ('Setting: a Washington town of wooden houses, snowy Mount Rainier behind.',
                                   'peak of Mount Rainier'),
                            'G7': ('Setting: Antigua Guatemala of colonial houses, Volcán de Agua behind.',
                                   'Volcán de Agua cone')},
                   'cameras_pasif': [],
                   'geos_pasif': ['G2', 'G3', 'G4', 'G6'],
                   'short': True}}
# 10 Ara (2) (Bahadır): kum G7 Mexico City pasif -> G8 Dubai; lav G1 Kīlauea (simge patlayan volkanın kendisi, satır
# yok), G5 St. Helens patlar + Rainier birebir satırı, G7 Fuego patlar + Agua sağlam (kısa satır), yeni G8 Napoli
# (patlayan Vezüv). 10 Ara ilk hâli SPEC_10ARA_ILK'te kilit olarak duruyor.
import copy as _copy   # noqa: E402
SPEC_10ARA_ILK = _copy.deepcopy(SPEC_10ARA_RAW)
SPEC_10ARA_RAW['kum_firtinasi']['geos'].pop('G7')
SPEC_10ARA_RAW['kum_firtinasi']['geos']['G8'] = (
    'Setting: Dubai, low desert neighborhood of sand-colored villas and SUVs, with the Burj Khalifa in the background.',
    'Burj Khalifa')
SPEC_10ARA_RAW['kum_firtinasi']['geos_pasif'] = ['G1', 'G2', 'G3', 'G4', 'G7']
SPEC_10ARA_RAW['lav_patlamasi']['geos'] = {
    'G1': ("Setting: a town of plantation houses below Kīlauea on Hawaii's Big Island.", 'Kīlauea'),
    'G5': ('Setting: a Washington town of wooden houses below the erupting Mount St. Helens.',
           'peak of Mount Rainier'),
    'G7': ('Setting: colonial Antigua Guatemala below the erupting Volcán de Fuego, Volcán de Agua behind.',
           'Volcán de Agua cone'),
    'G8': ('Setting: Naples, with Mount Vesuvius erupting above the city.', 'Mount Vesuvius')}
LINES_10ARA2 = {('lav_patlamasi', 'G1'): '', ('lav_patlamasi', 'G8'): '',
                ('lav_patlamasi', 'G5'): 'Mount Rainier stands untouched far in the distance.',
                ('lav_patlamasi', 'G7'): 'Volcán de Agua stays untouched.'}
ERUPTS_10ARA2 = {('lav_patlamasi', 'G1'), ('lav_patlamasi', 'G8')}
CAM_ERUPTS_10ARA2 = {'lav_patlamasi': {'K3': 'Handheld footage filmed from a higher hillside terrace further back, '
                                              'over the whole town and the erupting volcano; slight hand shake,'}}
SPEC_10ARA = {}
for _mod, _want in SPEC_V2.items():
    _raw = SPEC_10ARA_RAW[_mod]
    SPEC_10ARA[_mod] = {**{k: v for k, v in _want.items() if not (k[0] in "KG" and k[1:].isdigit())},
                        **_raw["cameras"], **{g: t for g, (t, _) in _raw["geos"].items()}}


# 10 Ara: sığan birleşim sayısı ve en uzun prompt (kelime, karakter)
N_FIT_10ARA = {"kum_firtinasi": 72, "nehir_kopru": 89, "dolu": 96, "falez": 72, "yagmur_bombasi": 96,
               "lav_patlamasi": 92}   # 10 Ara (2): lav 68 -> 92 (G8 Napoli)
LONGEST_10ARA = {"kum_firtinasi": (224, 1301), "nehir_kopru": (230, 1359), "dolu": (210, 1231), "falez": (221, 1271),
                 "yagmur_bombasi": (226, 1297), "lav_patlamasi": (230, 1372)}   # 10 Ara (2): lav (230, 1392) idi


# 16 Ara 2026 (birleşik talimat): falez açılışı (2a), yağmur açılışı/M3/ek (Aşama 8) bilerek değişti, lav pasif (7b):
# bu üçünün metin kilidi tests/test_birlesik_16ara.py'de. Diğerlerinde değişen yalnız simge satırı (3b), K3 tipi uzak
# kameralar pasif (4b) ve sayılar. nehir_kopru eski simge satırında (kamera_simge.LANDMARK_ESKI_MODLAR, sığmıyor).
# 16 Ara (2): 4 aktif modun metni değişti (yakın simge, temas açılışı, birleşik ek); kilit test_mod_duzeltme_16ara2'da
YK_16ARA_METIN_DEGISTI = {"falez", "yagmur_bombasi", "lav_patlamasi", "nehir_kopru", "dolu"}
CAMERAS_PASIF_16ARA = {"falez": ["K3"], "kum_firtinasi": ["K4"], "nehir_kopru": ["K2"], "dolu": ["K4"],
                       "yagmur_bombasi": ["K2"]}
N_FIT_16ARA = {"kum_firtinasi": 48, "nehir_kopru": 62, "dolu": 64, "falez": 40, "yagmur_bombasi": 72}
LONGEST_16ARA = {"kum_firtinasi": (229, 1347), "nehir_kopru": (230, 1337), "dolu": (223, 1317), "falez": (230, 1332),
                 "yagmur_bombasi": (226, 1336)}
# 16 Ara 2026 ek talimat: iki kameralı modlara 3. yakın yüksek sabit kamera (birebir metin; mevcut kameralar aynen)
CAMERAS_EK16ARA = {
    "kum_firtinasi": {"K5": "Handheld footage filmed from a third-floor balcony directly across the street from the "
                            "action, looking slightly down, the balcony railing at the bottom; slight hand shake,"},
    "nehir_kopru": {"K5": "Handheld footage filmed from the flat rooftop of the riverside building right beside the "
                          "bridge, looking diagonally along the bridge; slight hand shake,"},
    "dolu": {"K5": "Handheld footage filmed from the flat rooftop of the corner building right beside the action, "
                   "looking diagonally along the street, the {landmark} large behind it; slight hand shake,"},
    "falez": {"K4": "Handheld footage filmed from a lookout on the cliff top right beside the slab, looking down at "
                    "the boats; slight hand shake,"},
}
for _mod, _cams in CAMERAS_EK16ARA.items():
    SPEC_10ARA[_mod].update(_cams)
N_FIT_EK16ARA = {"kum_firtinasi": 72, "nehir_kopru": 94, "dolu": 96, "falez": 64, "yagmur_bombasi": 72}
# 16 Ara ek (2): kum fırtınası pasif (aktif modlar döngüsünde yok); 3. kamera ölçüsü (229, 1347) idi
LONGEST_EK16ARA = {"nehir_kopru": (230, 1351), "dolu": (226, 1343), "falez": (230, 1332), "yagmur_bombasi": (226, 1336)}
# 16 Ara (2) 🆕 modları düzeltmesi: yakın simge + birleşik ek; nehir F2 ortaya (M3) geçti, final yalnız F1
N_FIT_16ARA2 = {"nehir_kopru": 72, "dolu": 96, "falez": 72, "yagmur_bombasi": 72}
LONGEST_16ARA2 = {"nehir_kopru": (230, 1380), "dolu": (219, 1294), "falez": (226, 1319), "yagmur_bombasi": (212, 1259)}
# 16 Ara (3): nehirde St. Louis pasif + Chicago (G9); yağmur bombası yeni metinleri (72'nin 64'ü sığar, Bahadır kararı)
N_FIT_16ARA3 = {**N_FIT_16ARA2, "nehir_kopru": 72, "yagmur_bombasi": 64}
LONGEST_16ARA3 = {**LONGEST_16ARA2, "nehir_kopru": (230, 1380), "yagmur_bombasi": (230, 1339)}
# 16 Ara (4): 🌧 yağmur bombası pasif (menüde yok, aktif modlar döngüsünden çıktı); diğer değerler aynen
LONGEST_16ARA4 = {k: v for k, v in LONGEST_16ARA3.items() if k != "yagmur_bombasi"}
# 17 Ara (simge kuralı): 🧊 dolu pasif (yerini Hat 2 aldı); köprü yeni açılış + G10 DC/G11 Paris (72/72 sığar); falez
# G4 Big Sur ve G6 Rio pasif, G7 Rio istisna cümlesiyle (2 coğrafya: 48)
N_FIT_17ARA = {"nehir_kopru": 72, "falez": 48}   # yüksek kameralar (17 Ara gece öncesi toplam)
# 17 Ara gece: göz hizası kameralar eklendi (köprü G1/G2, falez G4)
N_FIT_17ARA_GECE = {"nehir_kopru": 120, "falez": 64}
LONGEST_17ARA = {"nehir_kopru": (229, 1352), "falez": (225, 1313)}
# 17 Ara gece: falez deniz metni ("the sea cliff above the ocean") en uzunu 1 karakter uzattı
LONGEST_17ARA_GECE_ONCE = {"nehir_kopru": (229, 1352), "falez": (225, 1314)}
# 17 Ara toplu: köprü + G12 Köln, açılışta park etmiş arabalar, M1 kısa; falez yeni açılış/tekneler + G8/G9
# 18 Ara: köprüye G13 Pittsburgh (+29), falez tekne cümlesi rakamlı (+2 kelime, 4 birleşim sınırı aşar). Önceki:
N_FIT_17ARA_TOPLU_ESKI = {"nehir_kopru": (148, 88), "falez": (128, 96)}
N_FIT_17ARA_TOPLU_ONCE_22ARA = {"nehir_kopru": (177, 105), "falez": (124, 92)}
# 22 Ara: G1/G4 pasif (göz hizası), köprü M1/M2 pasif + M4 mavna/M5 tabliye, falez M2+F2 yasak çift
N_FIT_17ARA_TOPLU = {"nehir_kopru": (6, 6),   # 23 Ara (6. tur): v4 açılışı +2 kelime (5. tur 18, 18)
                      "falez": (124, 124)}   # (toplam, yüksek kamera); 1 Oca 2027 (4): F3/F4 (144'ün 20'si sığmaz), önceki (48, 48), (72, 72)
# 18 Ara: Pittsburgh (köprü 1383 karakter), falez rakamlı tekne cümlesi (230). Önceki 17 Ara gece:
LONGEST_17ARA_GECE_ESKI = {"nehir_kopru": (230, 1374), "falez": (229, 1324)}
LONGEST_17ARA_GECE_ONCE_22ARA = {"nehir_kopru": (230, 1383), "falez": (230, 1330)}
LONGEST_17ARA_GECE = {"nehir_kopru": (229, 1359),   # 31 Ara açılışı, önceki (230, 1368)
                       "falez": (230, 1368)}   # 1 Oca 2027 (4) F3; önceki (230, 1364) 31 Ara açılışı, 22 Ara (230, 1332)


KOPRU_SU_FIILLERI = ("a towering surge rolls in from the left",)   # 23 Ara (6. tur): su, araç değil


def _dolu_aktif():
    """17 Ara: eski 🧊 dolu pasif; metin/kapı testleri pasifi test süresince kaldırır."""
    from unittest.mock import patch as _p
    return _p.dict(yk.MODES_PASIF, {k: v for k, v in yk.MODES_PASIF.items() if k != "dolu"}, clear=True)


def cam_10ara(mod: str, k: str, g: str, want: dict) -> str:
    if (mod, g) in ERUPTS_10ARA2 and k in CAM_ERUPTS_10ARA2.get(mod, {}):
        return CAM_ERUPTS_10ARA2[mod][k]
    return want[k].format(landmark=SPEC_10ARA_RAW[mod]["geos"][g][1])


def landmark_line_10ara(mod: str, geo: str) -> str:
    if (mod, geo) in LINES_10ARA2:
        return LINES_10ARA2[(mod, geo)]
    lm = SPEC_10ARA_RAW[mod]["geos"][geo][1]
    import core.kamera_simge as ks   # 16 Ara (3b): yakın simge satırı (eski satırlı modlar hariç)
    return ks.landmark_line(lm, short=bool(SPEC_10ARA_RAW[mod]["short"]), mod_key=f"yeni:{mod}")


BOOM = re.compile(r"explod\w*|\bblast\w*|fireball\w*|bursts into flames", re.IGNORECASE)
FORBIDDEN_VERBS = ("rolls", "tip", "tips", "crashes into", "slides", "tossed")

# HAT 2 istisnası (bilinçli): yalnız bu üç yeni açı "yüksek" değil
LOW_ANGLES = {("kum_firtinasi", "K3"), ("nehir_kopru", "K3"), ("dolu", "K2")}
NEW_ANGLES = {"kum_firtinasi": ("K3",), "nehir_kopru": ("K3",), "dolu": ("K2",), "falez": ("K2",),
              "yagmur_bombasi": ("K3",), "lav_patlamasi": ()}
ASIA = ("asia", "japan", "china", "chinese", "korea", "india", "indian", "thai", "vietnam", "indonesia", "bali",
        "philippin", "malaysia", "singapore", "taiwan", "nepal", "tokyo", "kyoto", "osaka", "beijing", "shanghai",
        "hong kong", "seoul", "bangkok", "manila", "jakarta", "mumbai", "delhi", "kathmandu", "hanoi")
NUMBER_WORDS = ("two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")


def _rec(mod, sk, geo="G1", light="L1", status="✅ Tamamlandı", date="2026-12-08T10:00:00.000+00:00"):
    axes = {"mod": mod, "surum": yk.SURUM, "iskelet": sk, "cografya": geo, "isik": light}
    return {"eksenler": json.dumps({"event": yk.MODES[mod]["event"], "axes": axes}), "status": status, "date": date}


class _Quiet(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)
        for v in yk._MEMORY.values():
            v.clear()
        yk._LAST_ONAY.clear()
        import core.kamera_simge as ks
        ks._LAST_ONAY_CAM.clear()   # 16 Ara: re-roll kamera hafızası (testler arası sızmasın)

    def tearDown(self):
        logging.disable(logging.NOTSET)
        for v in yk._MEMORY.values():
            v.clear()
        yk._LAST_ONAY.clear()


class TestTexts(unittest.TestCase):
    def test_verbatim(self):
        self.assertEqual(set(yk.MODES_V1), set(SPEC))
        self.assertEqual(yk.ORTAK_EK, ORTAK_EK)
        for mod, want in SPEC.items():
            m = yk.MODES_V1[mod]
            self.assertEqual(m["opening"], want["opening"], mod)
            for group in ("mids", "finals", "cameras", "lights"):
                for k, v in m[group].items():
                    self.assertEqual(v, want[k], (mod, k))
            for k, v in m["geos"].items():
                self.assertEqual(v["text"], want[k], (mod, k))
            have = set(m["mids"]) | set(m["finals"]) | set(m["cameras"]) | set(m["lights"]) | set(m["geos"])
            self.assertEqual(have, set(want) - {"opening", "MOD_EK"}, mod)
            self.assertEqual(m.get("mod_ek"), want.get("MOD_EK"), mod)
            self.assertEqual(m["new_angles"], NEW_ANGLES[mod], mod)
        self.assertEqual(len(yk.MODES_V1["falez"]["geos"]), 3)   # Brezilya tipi kanyon gölü bilerek yok
        self.assertNotIn("brazil", json.dumps(yk.MODES["falez"]).lower())

    def test_prompt_order(self):
        for mod, want in SPEC_10ARA.items():
            if mod in YK_16ARA_METIN_DEGISTI:
                continue
            for (k, a, b, li, g), p in yk.combos(mod):
                cam = cam_10ara(mod, k, g, want)
                parts = [f"0-4s: {want['opening']}", f"4-9s: {want[a]}", f"9-15s: {want[b]}", want[li], cam,
                         ORTAK_EK] + ([want["MOD_EK"]] if "MOD_EK" in want else []) + [landmark_line_10ara(mod, g),
                                                                                       yk._close_text(want[g])]
                parts = [x for x in parts if x]   # 10 Ara (2): patlayan simgede satır yok
                self.assertEqual(p, " ".join(parts), (mod, k, a, b, li, g))

    def test_all_combinations_limits(self):
        longest = {}
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            n = 0
            for key, p in yk.combos(mod, fit_only=True):   # 10 Ara: sığmayan birleşim seçilmez (yk.fits)
                n += 1
                self.assertLessEqual(len(p.split()), yk.MAX_WORDS, (mod, key))
                self.assertLessEqual(len(p), yk.MAX_CHARS, (mod, key))
                longest[mod] = max(longest.get(mod, (0, 0)), (len(p.split()), len(p)))
            m = yk.MODES[mod]
            # 17 Ara toplu (önceki N_FIT_17ARA_GECE, N_FIT_17ARA, N_FIT_16ARA3, ...)
            self.assertEqual((n, sum(1 for key, _ in yk.combos(mod, fit_only=True) if not key[0].startswith("G"))),
                             N_FIT_17ARA_TOPLU[mod], mod)
            self.assertLessEqual(n, len(yk.skeletons(mod)) * len(m["lights"]) * len(m["geos"]))
            for g in yk.menu_geos(mod):   # menüdeki her coğrafya × kamera en az bir sığan birleşim
                for k in yk.menu_cameras(mod, g):
                    self.assertTrue(any(key[0] == k and key[4] == g for key, _ in yk.combos(mod, fit_only=True)),
                                    (mod, k, g))
        # 9 Ara v2: en uzun lav 226/1357, nehir 229/1325; 10 Ara: kamera + simge yapı
        self.assertEqual(longest, LONGEST_17ARA_GECE)   # 17 Ara gece (önceki LONGEST_17ARA, LONGEST_16ARA4, LONGEST_16ARA3, ...)
        for mod, (w, c) in longest.items():
            self.assertLessEqual(w, 230, mod)
            self.assertLessEqual(c, 1400, mod)

    def test_vehicle_verbs_zero(self):
        self.assertEqual(yk.VEHICLE_VERBS, ("shoved", "pushed", "slides", "skids", "spins", "flips", "tips over",
                                            "rolls", "tossed", "crashes into", "swerves into"))
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            for key, text in yk.sentences(mod):
                for phrase in KOPRU_SU_FIILLERI if mod == "nehir_kopru" else ():   # 23 Ara (4. tur): su, araç değil
                    text = text.replace(phrase, " ")
                for v in yk.VEHICLE_VERBS:
                    self.assertIsNone(re.search(rf"\b{v}\b", text, re.IGNORECASE), (mod, key, v))

    def test_no_crowd_and_counts_in_words(self):
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            for key, text in yk.sentences(mod):
                self.assertNotIn("a crowd", text.lower(), (mod, key))
                self.assertIsNone(re.search(r"\d+\s+(?:people|tourist|boats)", text), (mod, key))
        counts = {"kum_firtinasi": "ten people", "nehir_kopru": "a dozen people", "dolu": "six people",   # 17 Ara köprü
                  "falez": "five different boats", "lav_patlamasi": "eight people",   # 17 Ara toplu: falez
                  "yagmur_bombasi": "eight people"}
        for mod, phrase in counts.items():
            if mod in yk.MODES_PASIF:
                continue
            self.assertIn(phrase, yk.MODES[mod]["opening"].lower(), mod)   # 16 Ara: yağmur "Eight people sprint"
        self.assertIn("eight people", yk.MODES["yagmur_bombasi"]["mids"]["M1"])
        self.assertIn("four people", yk.MODES["yagmur_bombasi"]["mids"]["M3"])
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            op = yk.MODES[mod]["opening"].lower()
            if "people" in op:
                self.assertTrue(any(re.search(rf"\b{w}\b", op) for w in (*NUMBER_WORDS, "dozen")), mod)   # köprü v3: "a dozen people"

    def test_no_asia_in_settings(self):
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            for g, v in m["geos"].items():
                low = (v["text"] + " " + v["name"]).lower()
                for bad in ASIA:
                    self.assertNotIn(bad, low, (mod, g, bad))

    def test_lav_no_rain_root(self):
        for key, text in yk.sentences("lav_patlamasi"):
            self.assertIsNone(re.search(r"\brain(?:s|ed|y|ing)?\b", text, re.IGNORECASE), key)
        for (k, a, b, li, g), p in yk.combos("lav_patlamasi"):
            self.assertNotIn("rain", re.findall(r"[a-z]+", p.lower()))
        self.assertIn("rain", yk.term_hits("Rain falls on the town.", "lav_patlamasi"))
        self.assertNotIn("rain", yk.term_hits("Heavy rain under grey low clouds.", "nehir_kopru"))

    def test_camera_endings_and_hand_shake(self):
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            for k, text in {**m["cameras"], **{k: v["text"] for k, v in m["cameras_pasif"].items()}}.items():
                if mod == "yagmur_bombasi" and k in m["cameras"]:   # 16 Ara (3): kamera kısıtı cümlenin sonunda
                    self.assertTrue(text.endswith(" the camera never tilts, pans or zooms, the frame stays the same "
                                                  "from first to last second;"), (mod, k))
                    text = text[:-len(" the camera never tilts, pans or zooms, the frame stays the same from first to "
                                      "last second;")]
                if k.startswith("G"):   # 17 Ara gece: göz hizası kamera (sabit, el sallantısı yok)
                    self.assertTrue(text.startswith("Filmed from"), (mod, k))
                    self.assertNotIn("hand shake", text, (mod, k))
                elif text.startswith(("Dashcam", "Security camera")):
                    self.assertNotIn("hand shake", text, (mod, k))
                    self.assertTrue(text.endswith(";"), (mod, k))
                else:
                    self.assertTrue(text.startswith("Handheld footage"), (mod, k))
                    self.assertTrue(text.endswith("; slight hand shake,"), (mod, k))
        # 10 Ara: alçak/araç içi açılar pasif (metni duruyor)
        self.assertTrue(yk.MODES["nehir_kopru"]["cameras_pasif"]["K3"]["text"].startswith("Dashcam"))
        # yağmur K3 güvenlik kamerası aktif: yüksekte sabit ("mounted high"), alçak açı değil
        self.assertTrue(yk.MODES["yagmur_bombasi"]["cameras"]["K3"].startswith("Security camera"))

    def test_high_camera_exception_only_three(self):
        """10 Ara: kamera her zaman yüksek ve sabit; 9 Ara'nın üç alçak açısı (LOW_ANGLES) pasif."""
        import core.kamera_simge as ks
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            for k, text in m["cameras"].items():
                self.assertNotIn((mod, k), LOW_ANGLES)
                if k.startswith("G"):   # 17 Ara gece: onaylı göz hizası havuzu (G1-G5), kendi denetimi var
                    self.assertEqual(text, ks.eye_sentence(f"yeni:{mod}", k), (mod, k))
                    continue
                self.assertTrue(any(w in text for w in ("high vantage", "mounted high", "same height",
                                                        "top floor", "higher",
                                                        # 16 Ara ek: 3. yakın kamera (talimat kalıbı)
                                                        "third-floor balcony", "flat rooftop", "on the cliff top")),
                                (mod, k))
                for g in m["geos"]:
                    self.assertEqual(ks.camera_issues(yk.camera_text(mod, k, g)), [], (mod, k, g))
                    if mod == "yagmur_bombasi":   # 16 Ara (3): kamera cümlesi (Bahadır), ortak ekle birleşti
                        self.assertIn("the camera never tilts, pans or zooms, the frame stays the same from first to "
                                      "last second", yk.tail(mod, k, "L1", g))
                        continue
                    self.assertIn("never pans, turns or follows", yk.tail(mod, k, "L1", g))   # 16 Ara (2): birleşik
                    self.assertIn("the camera stays fixed", yk.tail(mod, k, "L1", g))
        for mod, k in LOW_ANGLES:
            self.assertIn(k, yk.MODES[mod]["cameras_pasif"], (mod, k))

    def test_word_gate_clean(self):
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            for key, p in yk.combos(mod):
                self.assertEqual(yk.term_hits(p, mod), [], (mod, key))
        # izinli ifade dışındaki yasak kök yakalanır
        self.assertIn("lift", yk.term_hits("The tornado lifts a car.", "dolu"))
        self.assertIn("flips", yk.term_hits("A car flips over.", "dolu"))
        self.assertIn("a crowd", yk.term_hits("A crowd runs.", "dolu"))

    def test_event_fidelity(self):
        import core.prompt_generator as pg
        events = [m["event"] for m in yk.MODES.values()]
        self.assertEqual(len(set(events)), 6)
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            if m.get("forbid_rain"):
                self.assertNotIn("rain", m["event"].lower())
            for sk in yk.skeletons(mod):
                _, a, b = sk.split("|")
                self.assertEqual(pg.event_fidelity_issues(m["event"], yk.story(mod, a, b)), [], (mod, a, b))

    def test_caption_registered(self):
        import core.caption as cap
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            self.assertIn(m["event"], cap.SHARE_CATEGORY, mod)
            self.assertIn(m["event"], cap.VARS, mod)
            broad, special = cap.event_tags(m["event"])
            self.assertTrue(broad and special)
            for t in broad + special:
                self.assertFalse(cap.is_banned_tag(t), t)
        self.assertNotIn("#lavabombs", cap.event_tags(cap.LAV)[1])   # volkan bombaları etiketi lavda yok


class TestSelection(_Quiet):
    def _run(self, mod, n, seed, cancel_every=0):
        r = random.Random(seed)
        records, picks = [], []
        for i in range(n):
            tb = yk.build_scene(mod, records, rng=r, history_source="notion")["structure"]["yeni_kategori"]
            status = "❌ İptal" if cancel_every and i % cancel_every == cancel_every - 1 else "✅ Tamamlandı"
            records.append(_rec(mod, tb["iskelet"], tb["geo"], tb["light"], status=status,
                                date=f"2026-12-08T10:{i:02d}:00.000+00:00"))
            picks.append((tb, status))
        return picks

    def test_rotation_with_fake_history(self):
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            for seed in (1, 2, 3):
                picks = [tb for tb, _ in self._run(mod, 30, seed)]
                ncam = min(3, len(yk.menu_cameras(mod)))   # kural "son 2 üretimin kamerası" (17 Ara gece: 3'ten fazla kamera)
                for i, tb in enumerate(picks):
                    self.assertEqual(tb["iskelet"], f"{tb['camera']}|{tb['mid']}|{tb['final']}")
                    if not m.get("tek_akis"):   # 23 Ara (4. tur): köprüde iskelet = kamera (4 tane)
                        self.assertNotIn(tb["iskelet"], [p["iskelet"] for p in picks[max(0, i - 5):i]], (mod, seed, i))
                    self.assertNotIn(tb["camera"], [p["camera"] for p in picks[max(0, i - (ncam - 1)):i]],
                                     (mod, seed, i))
                    gb = min(2, len(yk.menu_geos(mod)) - 1)   # 17 Ara: falez 2 coğrafya -> son 1 (dönüşümlü)
                    self.assertNotIn(tb["geo"], [p["geo"] for p in picks[max(0, i - gb):i]], (mod, seed, i))
                    if i:
                        if not m.get("tek_akis"):   # köprüde yüksek kameraların tek sığan ışığı L2
                            self.assertNotEqual(tb["light"], picks[i - 1]["light"], (mod, seed, i))
                        self.assertNotEqual(tb["camera"], picks[i - 1]["camera"], (mod, seed, i))
                self.assertEqual({p["camera"] for p in picks}, set(yk.menu_cameras(mod)))

    def test_cancelled_not_counted(self):
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            # son tamamlanan K1; ardından iptal edilen K2 sayılmaz: K1 gelmez (art arda aynı K yok)
            recs = [_rec(mod, "K1|M1|F1", geo="G1", light="L1"),
                    _rec(mod, "K2|M2|F2", geo="G2", light="L2", status="❌ İptal")]
            for seed in range(12):
                tb = yk.build_scene(mod, recs, rng=random.Random(seed))["structure"]["yeni_kategori"]
                self.assertNotEqual(tb["camera"], "K1", mod)
                self.assertEqual(tb["light"], "L2", mod)   # ışık son 1 = L1 (iptal L2 sayılmaz)
                self.assertNotEqual(tb["geo"], "G1", mod)
            if len(yk.MODES[mod]["cameras"]) == 2:
                import core.kamera_simge as ks
                ks._LAST_ONAY_CAM.clear()
                tb = yk.build_scene(mod, recs, rng=random.Random(0))["structure"]["yeni_kategori"]
                other = next(k for k in yk.MODES[mod]["cameras"] if k != "K1")   # 16 Ara: K2 pasif olabilir
                self.assertEqual(tb["camera"], other, mod)   # iptal sayılsaydı K1 gelirdi
        # sahte geçmişte iptaller arada olsa da kurallar tamamlanan/bekleyen kayıtlar üzerinde tutar
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            picks = self._run(mod, 24, 5, cancel_every=3)
            live = [tb for tb, st in picks if st != "❌ İptal"]
            seq, prev = [], None
            for tb, st in picks:
                prev_live = [p for p in seq]
                if prev_live:
                    self.assertNotEqual(tb["camera"], prev_live[-1]["camera"], mod)
                    if not (prev and prev[1] == "❌ İptal") and not yk.MODES[mod].get("tek_akis"):
                        # 9 Ara v2: iptalden sonraki re-roll'da önce önceki Onay M/F kuralı (TestV2), son 5 onun içinde
                        self.assertNotIn(tb["iskelet"], [p["iskelet"] for p in prev_live[-5:]], mod)
                if st != "❌ İptal":
                    seq.append(tb)
                prev = (tb, st)
            self.assertTrue(live)

    def test_menu_geo_bypasses_block(self):
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            ga, gb = list(m["geos"])[:2]   # 10 Ara: aktif (simgeli) coğrafyalar
            recs = [_rec(mod, "K1|M1|F1", geo=ga), _rec(mod, "K2|M1|F2", geo=gb)]
            tb = yk.build_scene(mod, recs, rng=random.Random(1), geo=ga)["structure"]["yeni_kategori"]
            self.assertEqual(tb["geo"], ga)
            self.assertTrue(tb["geo_menu"])
            self.assertIn("(menüden)", tb["lines"])
            tb = yk.build_scene(mod, recs, rng=random.Random(1))["structure"]["yeni_kategori"]
            if len(m["geos"]) > 2:   # 17 Ara: falez 2 coğrafya, son kayıttan farklı olanı gelir
                self.assertNotIn(tb["geo"], (ga, gb))
            else:
                self.assertEqual(tb["geo"], ga)
            self.assertIn("(🎲 rastgele)", tb["lines"])
        with self.assertRaises(Exception):
            yk.build_scene("falez", [], geo="G1")   # 10 Ara: falez G1 pasif (simge yok)

    def test_memory_fallback(self):
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            r = random.Random(2)
            a = yk.build_scene(mod, None, rng=r)["structure"]["yeni_kategori"]
            b = yk.build_scene(mod, None, rng=r)["structure"]["yeni_kategori"]
            self.assertNotEqual(a["camera"], b["camera"])
            if not yk.MODES[mod].get("tek_akis"):   # 23 Ara (4. tur): köprüde ışık kameraya bağlı
                self.assertNotEqual(a["light"], b["light"])
            self.assertIn("Önceki üretim iskeleti: bilinmiyor", b["lines"])

    def test_confirm_lines(self):
        # 16 Ara ek (2): kum fırtınası pasif; örnek mod nehir köprü
        recs = [_rec("nehir_kopru", "K1|M2|F1", date="2026-12-08T09:30:00.000+00:00"),
                _rec("nehir_kopru", "K4|M1|F2", status="❌ İptal")]
        tb = yk.build_scene("nehir_kopru", recs, rng=random.Random(4))["structure"]["yeni_kategori"]
        text = tb["lines"]
        for part in ("Mod: 🌉 Nehir taşkını ve köprü · kod hikâye (🆕 Yeni)", "Sürüm: v2", f"Kamera: {tb['camera']} ",
                     f"Orta (4-9s): {tb['mid']} «", f"Final (9-15s): {tb['final']} «", f"Coğrafya: {tb['geo']} ",
                     f"Işık: {tb['light']} «", f"İskelet: {tb['iskelet']}",
                     "Önceki üretim iskeleti: K1|M2|F1 (2026-12-08 09:30)", f"Bu üretim iskeleti: {tb['iskelet']}",
                     f"Kelime: {len(tb['prompt'].split())} (en fazla 230) · karakter: {len(tb['prompt'])} (en fazla "
                     "1400)"):
            self.assertIn(part, text)
        self.assertNotIn("(yeni açı)", text)   # 10 Ara: nehir K3 (dashcam) pasif
        self.assertIn("simge yapı: ", text)
        self.assertIn("önceki üretimin kamerası tekrar etmez", text)
        with _dolu_aktif():   # 17 Ara: dolu pasif
            tb = yk.build_scene("dolu", [_rec("dolu", "K1|M1|F1")], rng=random.Random(1))["structure"]["yeni_kategori"]
        self.assertNotIn(tb["camera"], ("K1", "K2"))   # 10 Ara: dolu K2 (vitrin camı) pasif
        tb = yk.build_scene("nehir_kopru", [], rng=random.Random(1))["structure"]["yeni_kategori"]   # 16 Ara: lav pasif
        self.assertNotIn("yeni açı", tb["lines"])
        self.assertIn("Önceki üretim iskeleti: yok", tb["lines"])

    def test_issues_and_axes(self):
        sc = yk.build_scene("nehir_kopru", [], rng=random.Random(7))   # 16 Ara: lav pasif; 16 Ara ek (2): kum pasif
        st = sc["structure"]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(yk.issues(st, info), [])
        self.assertTrue(yk.issues(st, {**info, "prompt": sc["prompt"] + " Ash rain."}))
        bad = {**st, "yeni_kategori": {**st["yeni_kategori"], "final": "F9"}}
        self.assertTrue(yk.issues(bad, info))
        axes = json.loads(sc["axes_json"])
        self.assertEqual(axes["event"], yk.MODES["nehir_kopru"]["event"])
        self.assertEqual(axes["axes"]["mod"], "nehir_kopru")
        self.assertEqual(axes["axes"]["surum"], "v2")
        self.assertEqual(axes["axes"]["iskelet"], st["yeni_kategori"]["iskelet"])
        self.assertTrue(sc["combo_key"].startswith("yeni_disasters|"))
        self.assertEqual(sc["notion_event"], "Nehir taşkını ve köprü")


class TestV2(_Quiet):
    """9 Ara 2026 v2."""

    def test_version_and_texts(self):
        self.assertEqual(yk.SURUM, "v2")
        self.assertEqual(yk.PATLAMA_YASAGI, PATLAMA)
        self.assertEqual(yk.PATLAMA_YASAGI_LAV, PATLAMA_LAV)
        for mod, want in SPEC_10ARA.items():   # 10 Ara: aktif kamera/coğrafya metinleri
            if mod in YK_16ARA_METIN_DEGISTI:   # 16 Ara: metin kilidi test_birlesik_16ara'da
                continue
            m = yk.MODES[mod]
            self.assertEqual(m["opening"], want["opening"], mod)
            self.assertEqual(sorted(m["cameras_pasif"]),
                             sorted(SPEC_10ARA_RAW[mod]["cameras_pasif"] + CAMERAS_PASIF_16ARA.get(mod, [])), mod)
            self.assertEqual(sorted(m["geos_pasif"]), SPEC_10ARA_RAW[mod]["geos_pasif"], mod)
            for k, v in m["cameras_pasif"].items():   # pasif kamera metni 10 Ara öncesiyle birebir
                if k in CAMERAS_PASIF_16ARA.get(mod, []):   # 16 Ara pasifi: 10 Ara metniyle birebir
                    self.assertEqual(v["text"], SPEC_10ARA_RAW[mod]["cameras"][k], (mod, k))
                    continue
                self.assertEqual(v["text"], SPEC_V2[mod][k], (mod, k))
            for g, v in m["geos_pasif"].items():   # 10 Ara (2): kum G7 10 Ara metniyle pasif
                old = SPEC_10ARA_ILK[mod]["geos"][g][0] if g in SPEC_10ARA_ILK[mod]["geos"] else SPEC_V2[mod][g]
                self.assertEqual(v["text"], old, (mod, g))
            for g, v in m["geos"].items():
                self.assertEqual(v["landmark"], SPEC_10ARA_RAW[mod]["geos"][g][1], (mod, g))
            for group in ("mids", "finals", "cameras", "lights"):
                for k, v in m[group].items():
                    self.assertEqual(v, want[k], (mod, k))
            for k, v in m["geos"].items():   # 16 Ara (3b): "in the distance" -> "right behind"
                self.assertEqual(v["text"], yk._close_text(want[k]), (mod, k))
            have = set(m["mids"]) | set(m["finals"]) | set(m["cameras"]) | set(m["lights"]) | set(m["geos"])
            self.assertEqual(have, set(want) - {"opening", "MOD_EK"} - set(CAMERAS_PASIF_16ARA.get(mod, [])), mod)
            self.assertEqual(m["mod_ek"], want["MOD_EK"], mod)
            # ORTAK_EK değişmedi; patlama satırı MOD_EK'in sonunda
            self.assertTrue(m["mod_ek"].endswith(PATLAMA_LAV if mod == "lav_patlamasi" else PATLAMA), mod)

    def test_passives_kept_with_v1_text(self):
        for mod, (mp, fp) in PASIF_V2.items():
            m = yk.MODES[mod]
            if mod == "nehir_kopru":   # 23 Ara (4. tur): tek akış, M3-M5 de pasif
                mp = (*mp, "M3", "M4", "M5", "M6")   # 5. tur: M6 (mavna) da
            self.assertEqual(tuple(m["mids_pasif"]), mp, mod)
            if mod == "nehir_kopru":   # 16 Ara (2): F2 (ev) ortaya M3 olarak geçti, final yalnız köprü (F1)
                self.assertEqual(m["finals_pasif"]["F2"], m["mids_pasif"]["M3"]["text"])
                self.assertEqual(tuple(m["finals_pasif"]), ("F2", "F1"))   # 23 Ara (5. tur): F1 de pasif
                continue
            self.assertEqual(tuple(m["finals_pasif"]), fp, mod)
            if mod == "falez":   # 1 Oca 2027: F2 son aktif (17 Ara kısa) metniyle pasif
                self.assertEqual(m["finals_pasif"]["F2"], "The wave drags kayaks off the small beach below.")
                self.assertEqual(list(m["finals"]), ["F1", "F3", "F4"])   # 1 Oca 2027 (4)
                self.assertEqual({sk.split("|")[2] for sk in yk.skeletons(mod)}, {"F1", "F3", "F4"})
                continue
            old = {**SPEC[mod], **_PRE6[mod]}   # Aşama 6: dolu F3 v2 metniyle pasif
            for k in mp:
                self.assertEqual(m["mids_pasif"][k], old[k])
                self.assertNotIn(k, m["mids"])
            for k in fp:
                self.assertEqual(m["finals_pasif"][k], SPEC[mod].get(k, old[k]))
                self.assertNotIn(k, m["finals"])
            for sk in yk.skeletons(mod):
                _, a, b = sk.split("|")
                self.assertNotIn(a, mp)
                self.assertNotIn(b, fp)
        # v1 hâli bayt bayt duruyor
        self.assertEqual(yk.MODES_V1["lav_patlamasi"]["finals"]["F1"], SPEC["lav_patlamasi"]["F1"])

    def test_no_boom_words_and_forbidden_verbs(self):
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            texts = [("acilis", m["opening"])] + list(m["mids"].items()) + list(m["finals"].items())
            for k, t in texts:
                if mod == "yagmur_bombasi" and k == "acilis":   # 16 Ara (8): birebir açılışta "explodes outward" su
                    t = t.replace(yk.YAGMUR_ACILIS_16ARA, " ")
                if mod == "yagmur_bombasi":   # 16 Ara (3): rüzgâr "blast"ı, Bahadır'ın birebir iki ifadesi
                    for phrase in yk.YAGMUR_BLAST_ISTISNA:
                        t = t.replace(phrase, " ")
                for phrase in KOPRU_SU_FIILLERI if mod == "nehir_kopru" else ():
                    t = t.replace(phrase, " ")
                self.assertIsNone(BOOM.search(t), (mod, k, t))
                for v in FORBIDDEN_VERBS:
                    self.assertIsNone(re.search(rf"\b{v}\b", t, re.IGNORECASE), (mod, k, v))
        # v1'de yakalanan iki yer (yağmur açılışı "exploding", lav F1 "bursts into flames")
        self.assertTrue(BOOM.search(yk.MODES_V1["yagmur_bombasi"]["opening"]))
        self.assertTrue(BOOM.search(yk.MODES_V1["lav_patlamasi"]["finals"]["F1"]))

    def test_every_prompt_has_ban_line_and_limits(self):
        longest = (0, 0, None)
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            line = PATLAMA_LAV if mod == "lav_patlamasi" else PATLAMA
            line = yk.MODES[mod].get("patlama_satiri", line)   # 16 Ara (2): kamera tekrarı ortak eke birleşti
            ortak = yk.MODES[mod].get("ortak_ek", ORTAK_EK)
            for key, p in yk.combos(mod, fit_only=True):   # 10 Ara: sığmayan birleşim seçilmez
                self.assertIn(line, p, (mod, key))
                if key[0].startswith("G"):   # 17 Ara gece: göz hizasında kamera kısmı havuz + ortak cümle
                    self.assertIn(ortak.split(". ", 1)[1], p, (mod, key))
                    self.assertIn(ks.EYE_COMMON, p, (mod, key))
                else:
                    self.assertIn(ortak, p, (mod, key))
                self.assertLessEqual(len(p.split()), 230, (mod, key))
                self.assertLessEqual(len(p), 1400, (mod, key))
                self.assertEqual(yk.term_hits(p, mod), [], (mod, key))
                longest = max(longest, (len(p.split()), len(p), (mod, key)))
        self.assertEqual(longest[:2], max(LONGEST_17ARA_GECE.values()))   # 17 Ara (önceki LONGEST_16ARA2, LONGEST_EK16ARA)

    def test_openings_numbered_people(self):
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            op = m["opening"].lower()
            self.assertTrue(re.search(rf"\b(?:{'|'.join((*NUMBER_WORDS, 'dozen'))})\b[^;.]*\bpeople\b", op), mod)

    def test_yagmur_people_in_every_mid(self):
        m = yk.MODES["yagmur_bombasi"]
        self.assertEqual(list(m["finals"]), ["F1", "F3"])
        for k, t in m["mids"].items():
            self.assertTrue(re.search(rf"\b(?:{'|'.join(NUMBER_WORDS)}) people\b", t), k)

    def test_no_palms_outside_palm_geos(self):
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            palm_geos = [g for g, v in m["geos"].items() if "palm" in v["text"].lower()]
            for k, t in yk.sentences(mod):
                if "palm" in t.lower():
                    self.assertIn(k, palm_geos, (mod, k))
        self.assertNotIn("palm", yk.MODES["kum_firtinasi"]["mids"]["M2"].lower())

    def test_dolu_m2_f3_banned(self):
        self.assertNotIn("K1|M2|F3", yk.skeletons("dolu"))
        self.assertEqual(len(yk.skeletons("dolu")), 3 * 2 * 2)   # Aşama 6: M2/M3 × F1/F4; 16 Ara K1/K3 (K4 pasif); 16 Ara ek K5
        with self.assertRaises(Exception):
            yk.story("dolu", "M2", "F3")
        for seed in range(30):
            with _dolu_aktif():   # 17 Ara: dolu pasif
                tb = yk.build_scene("dolu", [], rng=random.Random(seed))["structure"]["yeni_kategori"]
            self.assertNotEqual((tb["mid"], tb["final"]), ("M2", "F3"))

    def test_pasif_in_onay_rejected(self):
        with _dolu_aktif():   # 17 Ara: dolu pasif
            sc = yk.build_scene("dolu", [], rng=random.Random(3))   # 16 Ara ek (2): kum pasif; dolu F2 pasif
        st = sc["structure"]
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(yk.issues(st, info), [])
        bad = {**st, "yeni_kategori": {**st["yeni_kategori"], "final": "F2"}}
        self.assertTrue(yk.issues(bad, info))
        old = {**st, "yeni_kategori": {**st["yeni_kategori"], "surum": "v1"}}
        self.assertTrue(yk.issues(old, info))

    def test_reroll_no_repeat_mid_final(self):
        """Onay -> ❌ İptal -> yeniden üret: alternatif varsa önceki Onay'ın M'si ve F'si seçilmez; iptal geçmişe
        sayılmaz. Tamamlanan üretimden sonra kural devreye girmez (normal rotasyon)."""
        for mod in yk.active_modes():   # 16 Ara: lav pasif
            if yk.MODES[mod].get("tek_akis"):   # 23 Ara (4. tur): köprüde tek M/F, re-roll kamerayı değiştirir
                continue
            for seed in range(8):
                yk._LAST_ONAY.clear()
                r = random.Random(seed)
                done = [_rec(mod, yk.skeletons(mod)[0], date="2026-12-09T09:00:00.000+00:00")]
                records = list(done)
                prev = None
                for i in range(4):   # üç re-roll
                    tb = yk.build_scene(mod, records, rng=r, history_source="notion")["structure"]["yeni_kategori"]
                    if prev:
                        pool = [s for s in yk.skeletons(mod) if s.split("|")[0] == tb["camera"]   # 10 Ara: sığanlar
                                and yk.fits(mod, *s.split("|"), tb["light"], tb["geo"])]
                        both = [s for s in pool if s.split("|")[1] != prev["mid"] and s.split("|")[2] != prev["final"]]
                        if both:
                            self.assertNotEqual(tb["mid"], prev["mid"], (mod, seed, i))
                            self.assertNotEqual(tb["final"], prev["final"], (mod, seed, i))
                        else:
                            self.assertNotEqual((tb["mid"], tb["final"]), (prev["mid"], prev["final"]))
                        self.assertIn("re-roll: önceki Onay", tb["lines"])
                    records.append(_rec(mod, tb["iskelet"], tb["geo"], tb["light"], status="❌ İptal",
                                        date=f"2026-12-09T10:0{i}:00.000+00:00"))
                    # iptaller canlı geçmişe sayılmaz
                    self.assertEqual(len(yk.history(records, mod)), 1)
                    prev = tb
                # tamamlanan üretim: geçmişin son kaydı = son Onay -> kural yok
                records.append(_rec(mod, prev["iskelet"], prev["geo"], prev["light"],
                                    date="2026-12-09T11:00:00.000+00:00"))
                self.assertIsNone(yk.reroll_avoid(mod, yk.history(records, mod)))
                tb = yk.build_scene(mod, records, rng=r, history_source="notion")["structure"]["yeni_kategori"]
                self.assertNotIn("re-roll: önceki Onay", tb["lines"])

    def test_reroll_pool(self):
        pool = ["K1|M1|F1", "K1|M1|F3", "K1|M2|F1"]
        self.assertEqual(yk.reroll_pool(pool, {"mid": "M1", "final": "F3"}), ["K1|M2|F1"])
        self.assertEqual(yk.reroll_pool(pool, {"mid": "M2", "final": "F1"}), ["K1|M1|F3"])
        self.assertEqual(yk.reroll_pool(["K1|M1|F1"], {"mid": "M1", "final": "F1"}), ["K1|M1|F1"])
        self.assertEqual(yk.reroll_pool(pool, None), pool)


class TestPipeline(_Quiet):
    def test_generate_creative_prompts_no_gpt(self):
        import core.creative_pipeline as cp
        import core.prompt_generator as pg
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            for geo in (None, yk.menu_geos(mod)[-1]):
                cfg = {"domain": yk.DOMAIN, "event": m["event"], "yeni_kategori": mod, "used_combos": [],
                       "recent_topics": [], **({"yeni_kategori_geo": geo} if geo else {})}
                with patch.object(pg, "_call_gpt", AsyncMock(side_effect=AssertionError("GPT çağrıldı"))), \
                        patch.object(cp, "record_story_source", lambda entry: None):
                    d = asyncio.run(pg.generate_creative_prompts(cfg))
                sc = d["scenes"][0]
                st = d["structure"]
                # 17 Ara gece: açılış coğrafyanın suyuna / göz hizası kameraya uyar (yk.adapt)
                tb = st["yeni_kategori"]
                self.assertTrue(sc["prompt"].startswith(
                    f"0-4s: {yk.adapt(mod, m['opening'], tb['geo'], tb['camera'])} 4-9s: "))
                ortak = m.get("ortak_ek", yk.ORTAK_EK)   # 16 Ara (2): ORTAK_EK_V8
                if tb["camera"].startswith("G"):   # 17 Ara gece: göz hizası kamerada kamera kısmı havuz + ortak cümle
                    self.assertIn(ortak.split(". ", 1)[1], sc["style_suffix"])
                    self.assertIn(ks.EYE_COMMON, sc["style_suffix"])
                else:
                    self.assertIn(ortak, sc["style_suffix"])
                self.assertEqual(st["yeni_kategori"]["mod"], mod)
                if geo:
                    self.assertEqual(st["yeni_kategori"]["geo"], geo)
                self.assertEqual(d["selection"]["notion_event"], m["notion_event"])
                self.assertEqual(d["selection"]["event"], m["event"])
                self.assertIsNotNone(d["caption"])
                info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
                self.assertEqual(cp.submit_issues(st, info), [])
                self.assertEqual(pg.event_fidelity_issues(m["event"], sc["story"]), [])
                story = asyncio.run(cp.rewrite_structured(st, "test", AsyncMock(side_effect=AssertionError("GPT"))))
                self.assertEqual(story, sc["story"])

    def test_invalid_mode(self):
        import core.prompt_generator as pg
        with self.assertRaises(ValueError):
            asyncio.run(pg.generate_creative_prompts({"yeni_kategori": "yok", "used_combos": [],
                                                      "recent_topics": []}))


class TestBot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import bot
        cls.bot = bot

    def _click(self, data, ctx=None):
        from test_tur29_infra import _context, _update
        ctx = ctx or _context()
        upd = _update(data=data)
        asyncio.run(self.bot.on_callback(upd, ctx))
        return upd

    def test_menu_flow(self):
        b = self.bot
        kb = b.domain_keyboard(b.default_cfg())
        row = next(r for r in kb.inline_keyboard if r[0].text == "🆕 Yeni")
        self.assertEqual((len(row), row[0].callback_data), (1, "uret:yk"))
        self.assertNotIn(yk.DOMAIN, b.DOMAIN_KEYS)
        upd = self._click("uret:yk")
        call = upd.callback_query.edit_message_text.await_args
        labels = [x.text for r in call.kwargs["reply_markup"].inline_keyboard for x in r]
        self.assertEqual(labels, ["🌉 Nehir taşkını ve köprü",
                                  "🪨 Falez çöküşü", "🔙 Geri"])   # 17 Ara: dolu pasif (yerini Hat 2 aldı)   # 16 Ara (7b): lav pasif; ek (2): kum; (4): yağmur
        for mod, m in ((k, yk.MODES[k]) for k in yk.active_modes()):   # 16 Ara: lav pasif
            upd = self._click(f"uret:ykm:{m['code']}")
            call = upd.callback_query.edit_message_text.await_args
            rows = call.kwargs["reply_markup"].inline_keyboard
            cbs = [x.callback_data for r in rows for x in r]
            self.assertEqual(cbs, [f"uret:ykg:{m['code']}:{g}" for g in yk.menu_geos(mod)]
                             + [f"uret:ykg:{m['code']}:r", *(["uret:pb"] if mod == "nehir_kopru" else []),   # 27 Ara: 🗼 Paris yalnız köprüde
                                 "uret:yk"])
            self.assertIn("🎲 Rastgele", [x.text for r in rows for x in r])
            g2 = yk.menu_geos(mod)[1]   # 10 Ara: aktif (simgeli) coğrafya
            with patch.object(self.bot, "mod_last_camera", AsyncMock(return_value=None)):   # 16 Ara (2): kamera menüsü
                upd = self._click(f"uret:ykg:{m['code']}:{g2}")
            call = upd.callback_query.edit_message_text.await_args
            self.assertIn("Hangi kamera?", call.args[0])
            self.assertEqual([x.callback_data for r in call.kwargs["reply_markup"].inline_keyboard for x in r],
                             # 17 Ara gece: iki grup, her grubun başında tıklanmayan başlık ("uret:hd")
                             # 22 Ara: tek grup kalan menüde (falez, G1/G4 pasif) başlık yok
                             [cb for _, cams in km.groups(f"yeni:{mod}")
                              for cb in (["uret:hd"] if len(km.groups(f"yeni:{mod}")) > 1 else [])
                              + [f"uret:ykk:{m['code']}:{g2}:{k}" for k in cams]]
                             + [f"uret:ykk:{m['code']}:{g2}:r", f"uret:ykm:{m['code']}"])
            upd = self._click(f"uret:ykk:{m['code']}:{g2}:r")
            call = upd.callback_query.edit_message_text.await_args
            text = call.args[0]
            for part in ("Kategori: 🆕 Yeni", f"Olay: {m['button']}", f"Coğrafya: {g2} {m['geos'][g2]['button']}",
                         m["confirm_desc"], "✋ Onay"):
                self.assertIn(part, text)
            cbs = [x.callback_data for r in call.kwargs["reply_markup"].inline_keyboard for x in r]
            self.assertEqual(cbs, [f"uret:ykok:{m['code']}:{g2}:r", "uret:x"])
            pasif = next(iter(m["geos_pasif"]))
            upd = self._click(f"uret:ykg:{m['code']}:{pasif}")
            self.assertIn("Geçersiz seçim", upd.callback_query.edit_message_text.await_args.args[0])
            for new in m["new_angles"]:
                if new in m["cameras"]:   # 10 Ara: pasif yeni açılar Onay'da yok
                    self.assertIn("yeni açı", text)

    def test_produce_kwargs(self):
        b = self.bot
        for data, geo in (("uret:ykok:nk:r", None), ("uret:ykok:nk:G12", "G12")):   # 23 Ara (6. tur): Chicago menüde yok
            runner = AsyncMock(return_value={"success": False, "reason": "cancelled"})
            with patch.object(b.pipeline, "run_pipeline", runner), patch.object(b, "_production_lock",
                                                                                asyncio.Lock()):
                upd = self._click(data)
            kw = runner.await_args.kwargs
            self.assertEqual((kw["domain"], kw["event"], kw["yeni_kategori"]),
                             (yk.DOMAIN, yk.MODES["nehir_kopru"]["event"], "nehir_kopru"))
            self.assertEqual(kw.get("yeni_kategori_geo"), geo)
            for other in ("ates_tahliye", "baraj", "kovalamaca", "hit_env", "approach_env"):
                self.assertNotIn(other, kw)
            started = upd.callback_query.edit_message_text.await_args_list[0].args[0]
            self.assertIn("🚀 Üretim başladı: 🆕 Yeni / 🌉 Nehir taşkını ve köprü", started)

    def test_invalid(self):
        for data in ("uret:yk:1", "uret:ykm:zz", "uret:ykm", "uret:ykg:kf:G9", "uret:ykg:fz:G1", "uret:ykok:kf",
                     "uret:ykok:xx:r"):
            upd = self._click(data)
            self.assertIn("Geçersiz seçim", upd.callback_query.edit_message_text.await_args.args[0], data)

    def test_labels(self):
        b = self.bot
        self.assertEqual(b.CODE_DOMAIN_LABELS[yk.DOMAIN], "🆕 Yeni")
        for m in yk.MODES.values():
            self.assertEqual(b.CODE_EVENT_LABELS[m["event"]], m["button"])


if __name__ == "__main__":
    unittest.main()
