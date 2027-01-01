"""Ateş ailesi: iki yeni kod hikâyeli mod (2 Ara 2026 (7), Bahadır).

🔥 Mahalle tahliyesi (orman yangını olayı, es.WILDFIRE) ve 🚁 Helikopter tahliyesi (helikopter olayı, es.HELICOPTER).
Mevcut orman/helikopter modları (normal yol, Yaklaşma, Hit kopyası) AYNEN durur; bunlar Yangın olay menüsünde ek
satırdır. Hikâye tamamen koddan birebir (GPT hikâye yazmaz, sistem promptuna kural eklenmez).

Prompt düzeni: "0-4s: {AÇILIŞ} 4-9s: {M} 9-15s: {F} {KAMERA} {IŞIK} {STİL} {COĞRAFYA}" (stil eki = KAMERA ... COĞRAFYA).
İskelet anahtarı (K, M, F) son 5 üretimde tekrar etmez; coğrafya son 3, ışık son 1 (geçmiş Notion "Eksenler", iptaller
dahil; okunamazsa süreç hafızası). TEK SEFERLİK SABİTLEME: modun hiç TAMAMLANAN üretimi yoksa M/F sabit (iptal ya da
hata sabitlemeyi tüketmez, sonraki üretime kalır). Onay'da önceki/bu üretim iskelet satırları (hp.div_compare_lines).
"""
from __future__ import annotations

import core.event_structure as es

MAX_WORDS = 230
MAX_CHARS = 1400
SKELETON_BLOCK = 5
GEO_BLOCK = 3
LIGHT_BLOCK = 1
SURUM = "v1"                 # mahalle (tek sürüm) ve helikopter v1 (pasif)
# 3 Ara 2026 (4), Bahadır: 🚁 Helikopter tahliyesi v2 aktif (açılış + F3 + stil ekinde su cümlesi). v1 config
# "heli_tahliye_surum": "v1" ile bayt bayt aynı. Mahalle tek sürüm (v1), değişmedi.
SURUM_KEY = "heli_tahliye_surum"
# 9 Ara 2026 (Aşama 5b), Bahadır: 🔥 Mahalle v2 + 🚁 Helikopter v3 aktif. Yangın kameranın hemen karşısındaki evlerde;
# ilk kareden itfaiye aracı + rakamlı itfaiyeciler yerden hortumla; helikopter çelik halata asılı su kovası taşır (refill
# hose yok), su düştüğü yerde alevi söndürür; sivil helikopter, asla askeri. Eski sürümler config ile bayt bayt:
# "mahalle_tahliye_surum": "v1", "heli_tahliye_surum": "v1"/"v2".
SURUMLER = {"mahalle": ("v1", "v2"), "heli": ("v1", "v2", "v3")}
AKTIF_SURUM = {"mahalle": "v2", "heli": "v3"}
SURUM_KEYS = {"mahalle": "mahalle_tahliye_surum", "heli": SURUM_KEY}
DOMAIN = "fire_disasters"
CONFIG_KEY = "ates_tahliye"          # config["ates_tahliye"] = "mahalle" | "heli"
COMPLETED_PREFIX = "✅ Tamamlandı"

CAMERA = ("Handheld footage filmed from {k}, high vantage looking down the street toward the burning forest; slight "
          "hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no "
          "zoom, no cuts, no person or face close to the camera.")
CAMERAS = {
    "K1": "a high balcony across the street",
    "K2": "a rooftop terrace on the corner of the street",
    "K3": "an upstairs window of a house further down the street",
}
CAMERA_LABELS = {"K1": "karşıdaki yüksek balkon", "K2": "sokağın köşesindeki çatı terası",
                 "K3": "sokağın aşağısındaki bir evin üst kat penceresi"}
LIGHTS = {
    "L1": "Orange daylight under a smoke-filled sky.",
    "L2": "Late afternoon sun through thick smoke.",
    "L3": "Dusk, the sky glowing red.",
}
STYLE = ("Fire burns only on trees, yards, fences, roofs and cars, never flowing on the asphalt. Thick gray-brown smoke, "
         "real wildfire footage, never CGI, no Hollywood explosions. Everything moves in real time, never in slow "
         "motion, people run at full speed. No readable signs, text or flags.")
GEOS = {
    "G1": {"name": "Kaliforniya", "text": ("Setting: a California hillside suburb of stucco houses with tile roofs, pines "
                                           "and SUVs, wide street.")},
    "G2": {"name": "Portekiz", "text": ("Setting: a Portuguese village of granite houses with orange roofs among "
                                        "eucalyptus trees, small cars, wide street.")},
    "G3": {"name": "Avustralya", "text": ("Setting: an Australian bush suburb of brick houses with tin roofs among gum "
                                          "trees, utes, wide street.")},
    "G4": {"name": "Yunanistan", "text": ("Setting: a Greek seaside suburb of white houses among pine trees, scooters "
                                          "and small cars, wide street.")},
    "G5": {"name": "Kanada", "text": ("Setting: a Canadian mountain town of wooden houses among spruce trees, pickup "
                                      "trucks, wide street.")},
}
# Aşama 5b: v2 (mahalle) / v3 (heli) kamerası: yanan evler kameranın hemen karşısında
CAMERA_V3 = ("Handheld footage filmed from {k}, high vantage facing the burning houses; slight hand shake, the camera "
             "stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.")
CAMERAS_V3 = {
    "K1": "a high balcony right across the street",
    "K2": "a rooftop terrace right across the street",
    "K3": "an upstairs window right across the street",
}
CAMERA_LABELS_V3 = {"K1": "hemen karşıdaki yüksek balkon", "K2": "hemen karşıdaki çatı terası",
                    "K3": "hemen karşıdaki üst kat penceresi"}
# 10 Ara 2026 (Bahadır), iki kalıcı kural (core/kamera_simge.py), yalnız aktif sürümler (mahalle v2, heli v3; pasif
# sürümler bayt bayt aynı): kamera K1-K3 (hemen karşı) + K4 karşı köşe aynı yükseklik çapraz + K5 daha yüksek ve geride
# (bütün sokak ve simge yapı kadrajda); kamera önceki üretimle aynı olamaz. Coğrafya: simgeli GEOS_KS (G1-G5 bu
# sürümlerde pasif: aday listesinde simge yapı yok). Stil ekinin sonuna simge yapı satırı (kısa hal).
CAMERAS_KS = {
    **CAMERAS_V3,
    "K4": "an upper floor on the opposite corner, same height, looking diagonally",
    "K5": "a higher rooftop further back, the {landmark} in view",
}
CAMERA_LABELS_KS = {**CAMERA_LABELS_V3, "K4": "karşı köşedeki binanın üst katı, aynı yükseklik, çapraz",
                    "K5": "daha yüksek ve geride çatı terası, bütün sokak ve simge yapı"}
GEOS_KS = {
    "G6": {"name": "Los Angeles", "landmark": "Hollywood Sign", "region": "ABD",
           "text": "Setting: a Los Angeles hillside suburb, the Hollywood Sign behind."},
    "G7": {"name": "Colorado Springs", "landmark": "summit of Pikes Peak", "region": "ABD",
           "text": "Setting: a Colorado Springs suburb among pines, Pikes Peak behind."},
    "G8": {"name": "Washington", "landmark": "peak of Mount Rainier", "region": "ABD",
           "text": "Setting: a Washington town among firs, Mount Rainier behind."},
    "G9": {"name": "Bavyera", "landmark": "Neuschwanstein Castle", "region": "Avrupa",
           "text": "Setting: a Bavarian village, Neuschwanstein Castle on the hill."},
}
GEOS_KS_PASIF = {"G1": "simge yapı yok (Kaliforniya banliyösü; G6 Los Angeles eklendi)",
                 "G2": "aday listesinde Portekiz köyü simge yapısı yok", "G3": "aday listesinde Avustralya yok",
                 "G4": "simge yapı yok (Yunan banliyösü)", "G5": "aday listesinde Kanada yok"}
CAMERA_BLOCK = 1
# 16 Ara (4b): uzak geniş kamera K5 pasif (aktif sürümlerde; metni CAMERAS_KS içinde duruyor)
CAMERAS_KS_PASIF = {"K5": "16 Ara (4b): daha yüksek ve geride çatı, bütün sokak (insanlar ve simge küçük)"}
HELI_SIVIL = "The helicopter is civilian, never military."
STYLE_V2_ANCHOR = "no Hollywood explosions."
STYLE_V2_ADD = "Where water lands, flames die into white smoke and never flare up."
REQUIRED = ("the camera stays fixed, never descending, never pans, turns or follows", "high vantage",
            "no Hollywood explosions", "never flowing on the asphalt", "never in slow motion", "never CGI")
# "explosion" yalnız "no Hollywood explosions" içinde, "propane" yalnız mahalle F4'te (core.pool_word_gate MODE_*)

MODES = {
    "mahalle": {
        "mod": "mahalle_tahliye",
        "event": es.WILDFIRE,
        "button": "🔥 Mahalle tahliyesi",
        "label": "🔥 Mahalle tahliyesi · kod hikâye",
        "spot": "high vantage over a residential street",
        "tag": "MT",
        "opening": ("From the first frame, a wall of flames races out of the burning forest into the backyards of a "
                    "residential street, the trees between the houses already burning; a dozen residents flee down "
                    "the street, parents carrying children, while cars back out of driveways and speed away."),
        "mids": {
            "M1": ("A fleeing man trips and falls; right in front of him a burning tree crashes across the sidewalk, "
                   "and he scrambles up and runs on."),
            "M2": "The flames leap onto the roofs of the first houses as a car speeds out through the thick smoke.",
        },
        "finals": {
            "F1": "The house across the street is fully engulfed and its roof collapses in a burst of sparks.",
            "F2": "The cars parked in the driveways catch fire one after another as the last residents run past.",
            "F3": "A burning power pole falls across the street right behind the last residents fleeing.",
            "F4": ("A propane tank beside a burning house bursts in a short flash of fire and black smoke, and the "
                   "residents nearby duck and run."),
        },
        "names": {"M1": "kaçan adam düşer, önüne yanan ağaç devrilir, kalkıp koşar",
                  "M2": "alevler ilk evlerin çatısına sıçrar, bir araba dumanın içinden çıkar",
                  "F1": "karşıdaki ev tamamen alev alır, çatısı kıvılcımlarla çöker",
                  "F2": "garaj yolundaki arabalar art arda alev alır",
                  "F3": "yanan elektrik direği son kaçanların hemen arkasına devrilir",
                  "F4": "yanan evin yanındaki propan tüpü kısa bir alevle patlar, yakındakiler eğilip kaçar"},
        "pin": ("M1", "F4"),
        # 9 Ara (Aşama 5b): v2 aktif. Açılış (yanan evler kameranın karşısında + itfaiye aracı + dört itfaiyeci) ve
        # kamera değişir; M/F aynen
        "v2": {
            "opening": ("From the first frame the houses right across the street are burning as a wall of flames comes "
                        "out of the forest behind them; a red fire engine stands in front and four firefighters spray "
                        "the flames with hoses from the ground while twelve residents already sprint toward the "
                        "camera, parents carrying children."),   # 2 Oca 2027: koşu kameraya (eski: flee down the street)
            "camera_v3": True,
            "confirm_desc": ("Kamera yanan evlerin hemen karşısında ve sabit. İlk karede karşıdaki evler yanıyor, "
                             "alev duvarı arkalarındaki ormandan çıkıyor; önde kırmızı itfaiye aracı, dört itfaiyeci "
                             "yerden hortumla alevlere su sıkar, on iki kişi kameraya koşuyor (çocuk taşıyan ebeveynler). "
                             "Ortada kaçan adam düşer ve önüne yanan ağaç devrilir ya da alevler ilk çatılara sıçrar. "
                             "Finalde karşıdaki evin çatısı çöker, ya da park halindeki arabalar art arda yanar, ya da "
                             "yanan direk devrilir, ya da propan tüpü kısa bir alevle patlar. İlk üretim bir kez M1 + "
                             "F4 ile gelir. Kamera (K1-K4 yüksek, G5 göz hizası), coğrafya (G10-G12), ışık (L1-L3), "
                             "iskelet ve kelime sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz."),
            "acilis_onay": ("karşıdaki evler ilk kareden yanıyor, önde itfaiye aracı ve dört itfaiyeci, on iki kişi "
                            "kameraya koşuyor"),
            "check": ("⚠️ Kontrol: ilk karede karşıdaki evler yanıyor mu, itfaiye aracı ve dört itfaiyeci hortumla "
                      "müdahale ediyor mu, on iki kişi kameraya koşuyor mu, ateş asfaltta akıyor mu, kamera sabit ve yüksekte kalıyor mu?"),
        },
        "confirm_desc": ("Yüksek noktadan sokak boyunca yanan ormana bakış, kamera sabit. İlk karede alev duvarı "
                         "ormandan evlerin arka bahçelerine girer, evlerin arasındaki ağaçlar yanıyor; bir düzine kişi "
                         "sokaktan kaçar (çocuk taşıyan ebeveynler), arabalar garaj yollarından çıkıp uzaklaşır. Ortada "
                         "kaçan adam düşer ve önüne yanan ağaç devrilir ya da alevler ilk çatılara sıçrar. Finalde "
                         "karşıdaki evin çatısı çöker, ya da park halindeki arabalar art arda yanar, ya da yanan direk "
                         "devrilir, ya da propan tüpü kısa bir alevle patlar. İlk üretim bir kez M1 + F4 ile gelir. "
                         "Kamera noktası (K1-K3), coğrafya (G1-G5), ışık (L1-L3), iskelet ve kelime sayısı ✋ Onay "
                         "mesajında. Hikâye için GPT çağrılmaz."),
        "check": ("⚠️ Kontrol: ilk karede alev duvarı ormandan arka bahçelere giriyor mu, kaçan aileler ve geri geri "
                  "çıkan arabalar var mı, ateş asfaltta akıyor mu, kamera sabit ve yüksekte kalıyor mu?"),
    },
    "heli": {
        "mod": "heli_tahliye",
        "event": es.HELICOPTER,
        "button": "🚁 Helikopter tahliyesi",
        "label": "🚁 Helikopter tahliyesi · kod hikâye",
        "spot": "high vantage over a residential street",
        "tag": "HT",
        "opening": ("From the first frame a firefighting helicopter, its refill hose hanging below, flies low over a "
                    "hillside neighborhood where flames are reaching the first houses and releases a huge stream of "
                    "water from its belly tank onto the burning trees beside them; residents run down the street "
                    "below and cars speed away."),
        "mids": {
            "M1": "Firefighters drag a hose across the street toward a burning house while residents run past them.",
            "M2": ("The wind pushes the flames over a fence and a burning tree crashes into the street behind the "
                   "fleeing residents."),
        },
        "finals": {
            "F1": "The water hits the burning roof and a huge cloud of white steam and smoke rises over the house.",
            "F2": ("Despite the water, the flames engulf the house across the street and its roof collapses in a burst "
                   "of sparks."),
            "F3": ("The helicopter makes a second low pass and releases another stream of water onto the burning houses "
                   "across the street."),
        },
        "names": {"M1": "itfaiyeciler hortumu yanan eve doğru sürükler, insanlar yanlarından koşar",
                  "M2": "rüzgâr alevleri çitin üstünden iter, yanan ağaç kaçanların arkasına devrilir",
                  "F1": "su yanan çatıya çarpar, evin üstünde dev beyaz buhar ve duman bulutu",
                  "F2": "suya rağmen karşıdaki ev alev alır, çatısı kıvılcımlarla çöker",
                  "F3": "helikopter ikinci kez alçaktan geçer, karşıdaki evlere yine su bırakır"},
        # 3 Ara (3): F1 (buhar bulutu) pasif, antiklimaks; metin geçmiş/denetim için durur, seçilmez
        "finals_pasif": ("F1",),
        # 3 Ara (3): M1+F1 sabitlemesi kaldırıldı; M2+F2 tek sefer. Yalnız "sabitleme": "M2+F2" taşıyan TAMAMLANAN
        # kayıt tüketir (eski M1+F1 üretimleri tüketmez)
        "pin": ("M2", "F2"),
        "pin_by_sabitleme": True,
        "confirm_desc": ("Yüksek noktadan sokak boyunca yanan ormana bakış, kamera sabit. İlk karede hortumu altında "
                         "sarkan yangın helikopteri yamaç mahallesinin üstünden alçaktan geçer, alevler ilk evlere "
                         "ulaşmış; gövde tankından yanan ağaçlara dev bir su bırakır, aşağıda insanlar koşar, arabalar "
                         "uzaklaşır. Göl/su alma sahnesi yok. Ortada itfaiyeciler hortum sürükler ya da rüzgâr alevi "
                         "çitin üstünden iter. Finalde suya rağmen karşıdaki evin çatısı çöker, ya da helikopter ikinci "
                         "kez su bırakır. İlk üretim bir kez M2 + F2 ile gelir. Kamera noktası (K1-K3), coğrafya "
                         "(G1-G5), ışık (L1-L3), iskelet ve kelime sayısı ✋ Onay mesajında. Hikâye için GPT "
                         "çağrılmaz."),
        "check": ("⚠️ Kontrol: ilk karede helikopter mahallenin üstünde suyu bırakıyor mu, göl ya da su alma sahnesi "
                  "çıktı mı, ateş asfaltta akıyor mu, kamera sabit ve yüksekte kalıyor mu?"),
        # Helikopter modunda göl/su alma sahnesi yok: bu kelimeler hiçbir metinde geçmez (Kie öncesi)
        "forbidden": ("lake", "reservoir", "refills", "refilling", "scoops", "dips its", "skims"),
        # 9 Ara (Aşama 5b): v3'te ayrıca yasak (helikopter hortumu ve askeri)
        "forbidden_v3": ("refill hose", "military helicopter", "army", "soldier", "black hawk", "chinook"),
        # 3 Ara (4): v2 (aktif). Yalnız açılış, F3 ve stil ekindeki su cümlesi değişir; M1, M2, F2 aynen, F1 pasif
        "v2": {
            "opening": ("From the first frame a large red-and-white civilian firefighting helicopter, its refill hose "
                        "hanging below, flies low over a burning hillside neighborhood, releases one short drop of "
                        "water onto the burning trees beside the first houses and pulls away; a crowd of residents "
                        "runs down the street below and cars speed away."),
            "finals": {"F3": "The helicopter makes a second low pass and drops more water onto the burning houses "
                             "across the street."},
            "names": {"F3": "helikopter ikinci kez alçaktan geçer, karşıdaki evlere yine su bırakır"},
            "style_add": True,
            "required": (STYLE_V2_ADD,),
            "confirm_desc": ("Yüksek noktadan sokak boyunca yanan ormana bakış, kamera sabit. İlk karede hortumu "
                             "altında sarkan büyük kırmızı-beyaz sivil yangın helikopteri yanan yamaç mahallesinin "
                             "üstünden alçaktan geçer, ilk evlerin yanındaki yanan ağaçlara kısa bir su bırakıp "
                             "uzaklaşır; aşağıda kalabalık sokaktan koşar, arabalar uzaklaşır. Su düşen yerde alev "
                             "beyaz dumana döner, yeniden parlamaz. Göl/su alma sahnesi yok. Ortada itfaiyeciler "
                             "hortum sürükler ya da rüzgâr alevi çitin üstünden iter. Finalde suya rağmen karşıdaki "
                             "evin çatısı çöker, ya da helikopter ikinci kez alçaktan geçip karşıdaki evlere yine su "
                             "bırakır. İlk üretim bir kez M2 + F2 ile gelir. Kamera noktası (K1-K3), coğrafya (G1-G5), "
                             "ışık (L1-L3), iskelet ve kelime sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz."),
            "check": ("⚠️ Kontrol: ilk karede helikopter mahallenin üstünde kısa bir su bırakıp uzaklaşıyor mu, su düşen "
                      "yerde alev beyaz dumana dönüyor mu, göl ya da su alma sahnesi çıktı mı, ateş asfaltta akıyor "
                      "mu, kamera sabit ve yüksekte kalıyor mu?"),
        },
        # 9 Ara (Aşama 5b): v3 aktif. Kova (çelik halat), itfaiye aracı + dört itfaiyeci, yanan evler kameranın
        # karşısında; M2 "crashes into" (yasak fiil) yerine "falls across"; F1 pasif aynen
        "v3": {
            "opening": ("From the first frame the houses right across the street are burning; a red fire engine stands "
                        "in front and four firefighters spray them with hoses. A red-and-white helicopter comes in low "
                        "with a water bucket on a steel cable and empties it onto a burning roof; where the water hits, "
                        "the flames go out. Six residents run below."),
            "mids": {
                "M1": "Two more firefighters drag a hose toward the burning house as the residents run past them.",
                "M2": "The wind pushes the flames over a fence and a burning tree falls behind the fleeing residents.",
            },
            "finals": {"F3": ("The helicopter makes a second low pass and empties its bucket onto the burning house "
                              "across the street; the flames go out where it hits.")},
            "names": {"M1": "iki itfaiyeci daha hortumu yanan eve doğru sürükler, insanlar yanlarından koşar",
                      "M2": "rüzgâr alevleri çitin üstünden iter, yanan ağaç kaçanların arkasına düşer",
                      "F3": "helikopter ikinci kez alçaktan geçip kovasını karşıdaki eve boşaltır, su düşen yerde "
                            "alev söner"},
            "style_add": True,
            "style_extra": HELI_SIVIL,
            "camera_v3": True,
            "required": (STYLE_V2_ADD, HELI_SIVIL, "water bucket on a steel cable", "four firefighters"),
            "confirm_desc": ("Kamera yanan evlerin hemen karşısında, yüksek ve sabit. İlk karede karşıdaki evler yanıyor; "
                             "önde kırmızı itfaiye aracı, dört itfaiyeci yerden hortumla su sıkar. Kırmızı-beyaz sivil "
                             "yangın helikopteri çelik halata asılı su kovasıyla alçaktan gelir, kovayı yanan çatıya "
                             "boşaltır; su düşen yerde alev söner. Altı kişi sokaktan koşar. Ortada iki itfaiyeci daha "
                             "hortum sürükler ya da rüzgâr alevi çitin üstünden iter, yanan ağaç sokağa düşer. Finalde "
                             "suya rağmen karşıdaki evin çatısı çöker, ya da helikopter ikinci kez kovasını boşaltır ve "
                             "alev söner. Askeri helikopter yok, helikopterde hortum yok, göl/su alma sahnesi yok. İlk "
                             "üretim bir kez M2 + F2 ile gelir. Kamera noktası (K1-K3), coğrafya (G1-G5), ışık (L1-L3), "
                             "iskelet ve kelime sayısı ✋ Onay mesajında. Hikâye için GPT çağrılmaz."),
            "check": ("⚠️ Kontrol: helikopterin altında çelik halata asılı kova var mı (hortum değil), su düştüğü yerde "
                      "alev sönüyor mu, itfaiye aracı ve dört itfaiyeci ilk karede mi, helikopter sivil mi, kamera "
                      "sabit ve yüksekte mi?"),
        },
    },
}
for _m in MODES.values():
    _m["pin_line"] = f"sabitleme: {'+'.join(_m['pin'])} (tek sefer)"
del _m

_MEMORY: dict[str, list] = {"mahalle": [], "heli": []}


def surum_of(kind: str, surum: str | None = None) -> str:
    """Modun sürümü: geçerli config değeri ya da aktif sürüm."""
    return surum if surum in SURUMLER[kind] else AKTIF_SURUM[kind]


def texts(kind: str, surum: str | None = None) -> dict:
    """Sürümün metinleri: opening, mids, finals, names, style, confirm_desc, check, required (v1 = MODES aynen)."""
    m = MODES[kind]
    sv = surum_of(kind, surum)
    v = m.get(sv, {}) if sv != "v1" else {}
    style = STYLE
    if v.get("style_add"):
        assert STYLE.count(STYLE_V2_ANCHOR) == 1
        style = STYLE.replace(STYLE_V2_ANCHOR, f"{STYLE_V2_ANCHOR} {STYLE_V2_ADD}")
    if v.get("style_extra"):
        style = f"{style} {v['style_extra']}"
    v3cam = bool(v.get("camera_v3"))   # 10 Ara: aktif sürümler = kamera K1-K5 + simgeli coğrafya
    out = {"surum": sv, "opening": v.get("opening", m["opening"]), "mids": {**m["mids"], **v.get("mids", {})},
            "finals": {**m["finals"], **v.get("finals", {})}, "names": {**m["names"], **v.get("names", {})},
            "style": style, "confirm_desc": v.get("confirm_desc", m["confirm_desc"]),
            "check": v.get("check", m["check"]), "acilis_onay": v.get("acilis_onay"), "required": REQUIRED + tuple(v.get("required", ())),
            "camera_tpl": CAMERA_V3 if v3cam else CAMERA, "cameras": CAMERAS_KS if v3cam else CAMERAS,
            "camera_labels": CAMERA_LABELS_KS if v3cam else CAMERA_LABELS, "geos": GEOS_KS if v3cam else GEOS,
            "ks": v3cam,
            "forbidden": tuple(m.get("forbidden", ())) + (tuple(m.get("forbidden_v3", ())) if sv == "v3" else ())}
    return _heli_yakin(out) if kind == "heli" and v3cam else out   # 16 Ara (2)


# 16 Ara 2026 (2) (Bahadır, 🆕 modları düzeltmesi), yalnız 🚁 heli v3 (mahalle 3b kalıbında, aynen): simge yakın ve
# büyük (kamera_simge.LANDMARK_LINE_YAKIN; heli LANDMARK_ESKI_MODLAR'dan çıktı). Setting'de simge için "behind" kalktı.
# Sığma için TEKRARLAR birleşti (kısıt kalkmadı): (a) açılıştaki "where the water hits, the flames go out" stil ekindeki
# "Where water lands, flames die into white smoke and never flare up." ile aynı kural -> açılıştan çıktı, stil ekinde
# kaldı; (b) kamera cümlesinde "one continuous shot" ile "no cuts" aynı -> "no zoom, no cuts" kaldı.
HELI_OPENING_MERGE = ("empties it onto a burning roof; where the water hits, the flames go out.",
                      "empties it onto a burning roof.")
CAMERA_V3_HELI = CAMERA_V3.replace("; one continuous shot, no zoom, no cuts.", "; no zoom, no cuts.")
assert CAMERA_V3_HELI != CAMERA_V3
GEOS_KS_HELI = {g: dict(v) for g, v in GEOS_KS.items()}
for _g, _old, _new in (("G6", ", the Hollywood Sign behind.", " below the Hollywood Sign."),
                       ("G7", ", Pikes Peak behind.", " below Pikes Peak."),
                       ("G8", ", Mount Rainier behind.", " below Mount Rainier.")):
    assert GEOS_KS_HELI[_g]["text"].endswith(_old)
    GEOS_KS_HELI[_g]["text"] = GEOS_KS_HELI[_g]["text"][:-len(_old)] + _new


def _heli_yakin(out: dict) -> dict:
    assert out["opening"].count(HELI_OPENING_MERGE[0]) == 1
    return {**out, "opening": out["opening"].replace(*HELI_OPENING_MERGE), "camera_tpl": CAMERA_V3_HELI,
            "geos": GEOS_KS_HELI}


def kind_of(value) -> str | None:
    return value if value in MODES else None


def by_mod(mod: str | None) -> str | None:
    for kind, m in MODES.items():
        if m["mod"] == mod:
            return kind
    return None


def skeleton_key(camera: str, mid: str, final: str) -> str:
    return f"{camera}|{mid}|{final}"


def skeletons(kind: str, surum: str | None = "v1") -> list[str]:
    """İskeletler. surum v1 (varsayılan, eski davranış) = K1-K3; aktif sürümler (10 Ara) K1-K5."""
    m = MODES[kind]
    pasif = m.get("finals_pasif", ())
    cams = texts(kind, surum)["cameras"] if surum != "v1" else CAMERAS
    off = CAMERAS_KS_PASIF if cams is CAMERAS_KS else {}
    return [skeleton_key(k, a, b) for k in cams if k not in off for a in m["mids"] for b in m["finals"]
            if b not in pasif]


def adapt(kind: str, text: str, camera: str | None = None) -> str:
    """17 Ara gece: göz hizası kamerada hikâyedeki yüksek kamera konumu ("run below") uyar."""
    import core.kamera_simge as ks
    return ks.eye_fix_story(f"ates_tahliye:{kind}", text) if ks.is_eye(camera) else text


def story(kind: str, mid: str, final: str, surum: str | None = None, camera: str | None = None) -> str:
    m, t = MODES[kind], texts(kind, surum)
    if mid not in t["mids"] or final not in t["finals"]:
        raise es.StructureError(f"{m['label']}: orta/final yok ({mid}, {final})")
    a, b, c = es.SLICE_LABELS
    return adapt(kind, f"{a}: {t['opening']} {b}: {t['mids'][mid]} {c}: {t['finals'][final]}", camera)


def tail(camera: str, light: str, geo: str, style: str = STYLE, camera_tpl: str = CAMERA,
         cameras: dict | None = None, geos: dict | None = None, landmark: bool = False,
         mod_key: str | None = None) -> str:
    """KAMERA + IŞIK + STİL + COĞRAFYA (Kie'ye stil eki olarak ayrı gider). style: sürümün stil eki (v1 = STYLE).
    camera_tpl/cameras: sürümün kamera cümlesi (Aşama 5b: v2 mahalle / v3 heli = CAMERA_V3).
    geos/landmark (10 Ara): aktif sürümlerin simgeli coğrafyası + sonda simge yapı satırı."""
    cameras = CAMERAS if cameras is None else cameras
    geos = GEOS if geos is None else geos
    if camera not in cameras or light not in LIGHTS or geo not in geos:
        raise es.StructureError(f"kamera/ışık/coğrafya yok ({camera}, {light}, {geo})")
    out = (f"{camera_tpl.format(k=cameras[camera].format(landmark=geos[geo].get('landmark') or ''))} {LIGHTS[light]} "
           f"{style} {geos[geo]['text']}")
    if landmark:
        import core.kamera_simge as ks
        out = f"{out} {ks.landmark_line(geos[geo]['landmark'], short=True, mod_key=mod_key)}"
    return out


def camera_text(kind: str, camera: str, geo: str, surum: str | None = None) -> str:
    t = texts(kind, surum)
    return t["cameras"][camera].format(landmark=t["geos"][geo].get("landmark") or "")


def kind_tail(kind: str, camera: str, light: str, geo: str, surum: str | None = None) -> str:
    import core.kamera_simge as ks
    t = texts(kind, surum)
    if ks.is_eye(camera) and t["ks"] and camera in t["cameras"]:   # 17 Ara gece: göz hizası (K1 ile kurulur)
        return ks.eye_apply(f"ates_tahliye:{kind}", kind_tail(kind, "K1", light, geo, surum), camera)
    return tail(camera, light, geo, t["style"], t["camera_tpl"], t["cameras"], t["geos"], t["ks"],
                mod_key=f"ates_tahliye:{kind}")


def fits(kind: str, camera: str, mid: str, final: str, light: str, geo: str, surum: str | None = None) -> bool:
    p = prompt(kind, camera, mid, final, light, geo, surum)
    return len(p.split()) <= MAX_WORDS and len(p) <= MAX_CHARS


# ── 2 Oca 2027 (Bahadır): 🔥 Mahalle tahliyesi menüsü, düğme → coğrafya → kamera → onay (bot.py mt/mtg/mtk/mtok,
# core/kamera_menu.py "ates_tahliye:mahalle"). Heli menüsüz, aynen.
CHECK_GOZ = ("kamera sabit ve yüksekte kalıyor mu?", "kamera göz hizasında ve sabit kalıyor mu?")
GEO_BUTTONS = {"G10": "🇺🇸 Los Angeles", "G11": "🇬🇷 Atina", "G12": "🇵🇹 Lizbon"}


def menu_geos(kind: str = "mahalle", surum: str | None = None) -> list[str]:
    return list(texts(kind, surum)["geos"])


def menu_cameras(kind: str = "mahalle", surum: str | None = None) -> list[str]:
    """Aktif kameralar. Sığmayan seçenek gizlenmez; onay ekranı uyarır (Bahadır kararı)."""
    return list(dict.fromkeys(s.split("|")[0] for s in skeletons(kind, texts(kind, surum)["surum"])))


def menu_ok(kind: str, geo: str | None, camera: str | None, surum: str | None = None) -> bool:
    return (texts(kind, surum)["ks"] and (geo is None or geo in menu_geos(kind, surum))
            and (camera is None or camera in menu_cameras(kind, surum)))


def fitting(kind: str, geo: str, camera: str, surum: str | None = None) -> list[str]:
    """Kamera + coğrafyada en az bir ışıkta sınıra sığan iskeletler."""
    return [s for s in skeletons(kind, texts(kind, surum)["surum"]) if s.split("|")[0] == camera
            and any(fits(kind, *s.split("|"), li, geo, surum) for li in LIGHTS)]


def menu_warning(kind: str, geo: str | None, camera: str | None) -> tuple[bool, str | None]:
    """Onay ekranı: (üretilebilir mi, uyarı). Yalnız coğrafya ve kamera birlikte seçilince."""
    if not geo or not camera:
        return True, None
    hepsi = [s for s in skeletons(kind, texts(kind)["surum"]) if s.split("|")[0] == camera]
    sigan = fitting(kind, geo, camera)
    if not sigan:
        return False, (f"⚠️ {geo} + {camera}: hiçbir orta/final birleşimi {MAX_WORDS} kelime / {MAX_CHARS} karaktere "
                       "sığmıyor. Kamera değiştirilmez, üretim kapalı; başka kamera ya da coğrafya seç.")
    dis = ["+".join(s.split("|")[1:]) for s in hepsi if s not in sigan]
    return True, (f"⚠️ {geo} + {camera}: {', '.join(dis)} sınıra sığmıyor, bu seçimde gelmez; kamera değişmez."
                  if dis else None)


def last_camera(kind: str, records: list | None = None) -> str | None:
    """"✓ son": Notion eksen geçmişi (iptaller sayılmaz); okunamazsa süreç hafızası."""
    import core.hit_prompts as hp
    if records is None:
        hist = list(_MEMORY[kind])
    else:
        hist = [h for rec in records if ((rec or {}).get("status") or "") != "❌ İptal" for s in SURUMLER[kind]
                for h in (hp.div_history([rec], MODES[kind]["event"], MODES[kind]["mod"], s) or [])]
    cams = [h["iskelet"].split("|")[0] for h in hist if h.get("iskelet")]
    return cams[-1] if cams else None


def ks_view(kind: str) -> dict:
    """core/kamera_simge.views() görünümü (aktif sürüm)."""
    import core.kamera_simge as ks
    t = texts(kind)
    return {
        "key": f"ates_tahliye:{kind}", "region_of": lambda g: GEOS_KS[g]["region"],
        "cameras": {k: (lambda g, k=k: camera_text(kind, k, g) if ks.is_eye(k) else
                        t["camera_tpl"].format(k=camera_text(kind, k, g))) for k in t["cameras"]
                    if k not in CAMERAS_KS_PASIF},
        "geos": {g: {"landmark": v["landmark"], "setting": v["text"], "region": v["region"],
                     # 2 Oca 2027: mahallede simge Setting'de yok, yalnız son cümlede
                     **({"line": ks.landmark_line(v["landmark"], short=True, mod_key=f"ates_tahliye:{kind}")}
                        if kind == "mahalle" else {})}
                 for g, v in t["geos"].items()},
        "pasif_geos": dict(GEOS_KS_PASIF),
        "beats": [t["opening"], *t["mids"].values(), *t["finals"].values()],
        "mod_ek": lambda g: ks.landmark_line(GEOS_KS[g]["landmark"], short=True, mod_key=f"ates_tahliye:{kind}"),
        "prompts": lambda: list(combos(kind, fit_only=True)),
    }


def prompt(kind: str, camera: str, mid: str, final: str, light: str, geo: str, surum: str | None = None) -> str:
    return f"{story(kind, mid, final, surum, camera)} {kind_tail(kind, camera, light, geo, surum)}"


def combos(kind: str, surum: str | None = None, fit_only: bool = False):
    t = texts(kind, surum)
    for sk in skeletons(kind, t["surum"]):
        k, a, b = sk.split("|")
        for li in LIGHTS:
            for g in t["geos"]:
                p = prompt(kind, k, a, b, li, g, surum)
                if fit_only and (len(p.split()) > MAX_WORDS or len(p) > MAX_CHARS):
                    continue
                yield (k, a, b, li, g), p


def pin_pending(records: list | None, kind: str, memory: list | None = None) -> bool:
    """Tek seferlik sabitleme: modun hiç TAMAMLANAN üretimi yoksa True (iptal/hata sabitlemeyi tüketmez). records None
    (Notion okunamadı) = süreç hafızası: bu süreçte bu mod hiç seçilmediyse True."""
    import json
    mod = MODES[kind]["mod"]
    if records is None:
        return not (memory or [])
    for rec in records:
        if not ((rec or {}).get("status") or "").startswith(COMPLETED_PREFIX):
            continue
        try:
            data = json.loads((rec or {}).get("eksenler") or "")
        except (TypeError, ValueError, AttributeError):
            continue
        axes = data.get("axes") if isinstance(data, dict) else None
        if isinstance(axes, dict) and data.get("event") == MODES[kind]["event"] and axes.get("mod") == mod:
            if MODES[kind].get("pin_by_sabitleme") and axes.get("sabitleme") != "+".join(MODES[kind]["pin"]):
                continue
            return False
    return True


def lines(tb: dict) -> str:
    """✋ Onay satırları (boş satır yok)."""
    m, t = MODES[tb["kind"]], texts(tb["kind"], tb.get("surum"))
    text = tb["prompt"]
    out = [
        f"Mod: {m['label']}",
        f"Sürüm: {t['surum']}" if len(SURUMLER[tb["kind"]]) > 1 else None,
        (f"Kamera noktası: {tb['camera']} ({t['camera_labels'][tb['camera']]}), sabit «"
         f"{camera_text(tb['kind'], tb['camera'], tb['geo'], tb.get('surum'))}» · "
         + ("menüden seçildi, re-roll'da korunur" if tb.get("camera_menu") else "önceki üretimin kamerası tekrar etmez")
         if t["ks"] else f"Kamera noktası: {tb['camera']} ({t['camera_labels'][tb['camera']]}), sabit"),
        f"Açılış (0-4s): {t['acilis_onay']}" if t["acilis_onay"] else None,   # 2 Oca 2027 (yalnız mahalle v2)
        f"Orta (4-9s): {tb['mid']} «{t['mids'][tb['mid']]}»",
        f"Final (9-15s): {tb['final']} «{t['finals'][tb['final']]}»",
        m["pin_line"] if tb.get("pinned") else None,
        f"Işık: {tb['light']} «{LIGHTS[tb['light']]}»",
        f"Coğrafya: {tb['geo']} {t['geos'][tb['geo']]['name']} «{t['geos'][tb['geo']]['text']}»"
        + (f" · simge yapı: {t['geos'][tb['geo']]['landmark']} (arka planda, dokunulmaz)" if t["ks"] else "")
        + (" · menüden seçildi, re-roll'da korunur" if tb.get("geo_menu") else ""),
        f"İskelet: {tb['iskelet']} (son {SKELETON_BLOCK} üretimde tekrar etmez; coğrafya son {GEO_BLOCK}, ışık son "
        f"{LIGHT_BLOCK})",
        f"Kelime: {len(text.split())} (en fazla {MAX_WORDS}) · karakter: {len(text)} (en fazla {MAX_CHARS})",
        tb.get("axes_line"),
    ]
    out += tb.get("compare_lines") or []
    out.append(t["check"].replace(*CHECK_GOZ) if t["acilis_onay"] and tb["camera"].startswith("G") else t["check"])
    return "\n".join(x for x in out if x and x.strip())


def build_scene(kind: str, records: list | None = None, rng=None, history_source: str = "bellek",
                surum: str | None = None, geo: str | None = None, camera: str | None = None) -> dict:
    """Sahne (GPT yok, normal hat yok). records = Notion "Eksenler" ham kayıtları (None = okunamadı: süreç hafızası).
    geo / camera (2 Oca 2027): menüden seçilenler (None = 🎲); seçilen hiçbir adımda değişmez, yalnız diğer eksenler döner."""
    import random
    import core.axes_history as ah
    import core.hit_prompts as hp
    from core.skeleton_pipeline import SKELETON_CAMERA
    if kind not in MODES:
        raise es.StructureError(f"ateş tahliye modu yok: {kind}")
    m = MODES[kind]
    t = texts(kind, surum)
    sv = t["surum"]
    event, mod = m["event"], m["mod"]
    geo_menu, cam_menu = geo, camera
    if (geo_menu or cam_menu) and not menu_ok(kind, geo_menu, cam_menu, sv):
        raise es.StructureError(f"{m['label']}: menü seçimi geçersiz ({geo_menu} / {cam_menu})")
    r = rng or random
    if sv == "v1":
        hist = hp.div_history(records, event, mod, SURUM)
    else:   # heli v2: iskelet anahtarı (K, M, F) v1 ile aynı; geçmiş v1 + v2 kayıtları (kayıt sırasıyla)
        hist = None if records is None else [
            h for rec in records for s in SURUMLER[kind] for h in hp.div_history([rec], event, mod, s)]
    if hist is None:
        hist = list(_MEMORY[kind])
    full_hist, hist = hist, hp.div_live(hist)   # Aşama 4: eski paylaşımlar yalnız kalıcı elemede
    seen = {x: [h.get(x) for h in hist if h.get(x)] for x in ("iskelet", "cografya", "isik")}
    pinned = pin_pending(records, kind, _MEMORY[kind])
    geos = t["geos"]
    pool = skeletons(kind, sv)
    if pinned:   # tek sefer: M/F sabit, kamera noktası iskelet LRU'su ile
        pool = [s for s in pool if s.split("|")[1:] == list(m["pin"])]
    if t["ks"]:   # 10 Ara: coğrafya/ışık önce; sığan iskelet; kamera önceki üretimle aynı değil; (kamera, coğrafya)
        import core.kamera_simge as ks   # paylaşılmışı kalıcı elenir
        isiklar = list(LIGHTS)
        if cam_menu:   # 2 Oca 2027: kamera menüden; sığan birleşim yoksa kamera değişmez, üretim durur
            pool = [x for x in pool if x.split("|")[0] == cam_menu]
            uygun = [g for g in ([geo_menu] if geo_menu else geos) if fitting(kind, g, cam_menu, sv)]
            if not uygun:
                raise es.StructureError(f"{m['label']}: {geo_menu or 'bütün coğrafyalar'} + {cam_menu} ile hiçbir "
                                        f"orta/final {MAX_WORDS} kelime / {MAX_CHARS} karaktere sığmıyor")
            geo = geo_menu or hp._div_pick(uygun, seen["cografya"], GEO_BLOCK, r)
            if not any(fits(kind, *x.split("|"), li, geo, sv) for x in pool for li in LIGHTS):
                pool = fitting(kind, geo, cam_menu, sv)   # tek seferlik M/F bu seçime sığmıyor: sabitleme bu kez yok
            isiklar = [li for li in LIGHTS if any(fits(kind, *x.split("|"), li, geo, sv) for x in pool)]
        else:
            geo = geo_menu or hp._div_pick(list(geos), seen["cografya"], GEO_BLOCK, r)
        light = hp._div_pick(isiklar, seen["isik"], LIGHT_BLOCK, r)
        pool = [x for x in pool if fits(kind, *x.split("|"), light, geo, sv)] or pool
        cam_hist = [{"kamera": h["iskelet"].split("|")[0], "cografya": h.get("cografya"), "shared": h.get("shared")}
                    for h in full_hist if h.get("iskelet")]
        live_cams = [{"kamera": x.split("|")[0]} for x in seen["iskelet"]]
        if not cam_menu:
            pool = ks.skeleton_camera_filter(pool, live_cams, geo, ks.shared_cam_geo(cam_hist),
                                             mod_key=f"ates_tahliye:{kind}")
        sk = hp._div_pick(pool, seen["iskelet"], SKELETON_BLOCK, r)
    else:
        sk = hp._div_pick(pool, seen["iskelet"], SKELETON_BLOCK, r)
        geo = hp._div_pick(list(geos), seen["cografya"], GEO_BLOCK, r)
        light = hp._div_pick(list(LIGHTS), seen["isik"], LIGHT_BLOCK, r)
    camera, mid, final = sk.split("|")
    banned = hp.shared_pairs(full_hist)
    if (geo_menu or cam_menu) and (sk, geo) in banned:   # 2 Oca 2027: paylaşım elemesi menü seçimini değiştirmez
        adaylar = [x for x in skeletons(kind, sv) if cam_menu in (None, x.split("|")[0])]
        sigmaz = {(x, g) for x in adaylar for g in geos if not fits(kind, *x.split("|"), light, g, sv)}
        sk, geo = hp.avoid_shared(sk, geo, pool if any((x, geo) not in banned for x in pool) else adaylar, list(geos),
                                  banned | sigmaz, seen["iskelet"], seen["cografya"], SKELETON_BLOCK, GEO_BLOCK, r,
                                  geo_fixed=bool(geo_menu))
        camera, mid, final = sk.split("|")
    elif (sk, geo) in banned:   # Aşama 4: paylaşılmış iskelet+coğrafya bir daha seçilmez
        sk, geo = hp.avoid_shared(sk, geo, pool, list(geos), banned, seen["iskelet"], seen["cografya"],
                                  SKELETON_BLOCK, GEO_BLOCK, r)
        camera, mid, final = sk.split("|")
    pinned = pinned and (mid, final) == tuple(m["pin"])   # 2 Oca 2027: menü seçimi sabitlemeyi atlatabilir
    hp.div_remember(_MEMORY[kind], {"iskelet": sk, "cografya": geo, "isik": light})
    if t["ks"]:
        import core.kamera_simge as ks
        ks.remember_onay(f"ates_tahliye:{kind}", camera)   # 16 Ara (4a): re-roll bu kamerayı eler
    st_text = story(kind, mid, final, sv, camera)
    tl = kind_tail(kind, camera, light, geo, sv)
    text = prompt(kind, camera, mid, final, light, geo, sv)
    op_t, mid_t, fin_t = (adapt(kind, x, camera) for x in (t["opening"], t["mids"][mid], t["finals"][final]))
    plain = " ".join([op_t, mid_t, fin_t])
    repeat = (f"iskelet son {SKELETON_BLOCK} · coğrafya son {GEO_BLOCK} · ışık son {LIGHT_BLOCK} "
              f"(geçmiş: {history_source})")
    if pinned:
        repeat = f"{m['pin_line']} · {repeat}"
    if geo_menu or cam_menu:
        repeat += " · menüden (korunur): " + ", ".join(x for x in (geo_menu, cam_menu) if x)
    base_trace = {"pipeline": "creative", "structured": True, "domain": DOMAIN, "event": event, "ship": "None",
                  "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": geos[geo]["text"],
                  "outcome": "-", "recent_count": 0}
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=m["label"],
        camera=f"{camera} {t['camera_labels'][camera]}, sabit (never pans, turns or follows)",
        opening=op_t, mid=(mid, mid_t), final=(final, fin_t), plain=plain,
        spot=t["camera_labels"][camera], weather=LIGHTS[light],
        axes={"sürüm": sv, "kamera noktası": camera, "orta": mid, "final": final, "ışık": light,
              "coğrafya": f"{geo} {geos[geo]['name']}",
              "kamera modu": "göz hizası, sabit" if camera.startswith("G") else "elde, sabit"},
        repeat=repeat)
    trace = {**trace, "mode": mod, "surum": sv, "cografya": geo, "axes_source": history_source,
             "no_vehicle_axis": True, "no_people_axis": True}
    tb = {"kind": kind, "event": event, "surum": sv, "camera": camera, "mid": mid, "final": final,
          "light": light, "geo": geo, "iskelet": sk, "story": st_text, "suffix": tl, "prompt": text,
          "axes_line": axes_line, "compare_lines": hp.div_compare_lines(records, event, mod, sk)}
    if pinned:
        tb["pinned"] = True
    if geo_menu:
        tb["geo_menu"] = True
    if cam_menu:
        tb["camera_menu"] = True
    tb["lines"] = lines(tb)
    axes = {"spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": f"{m['tag']}:{sk}",
            "mod": mod, "surum": sv, "kamera": camera, "orta": mid, "final": final, "isik": light,
            "cografya": geo, "iskelet": sk}
    if t["ks"]:
        axes["simge"] = geos[geo]["landmark"]
    if pinned:
        axes["sabitleme"] = "+".join(m["pin"])
    axes_json = ah.axes_json(event, axes, {"cografya": []})
    structure = {"ates_tahliye": tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {geo} {geos[geo]['name']} · kamera = {camera} ({m['label']})",
                 "story_source": f"Hikâye: kod (birebir) · {m['label']}", "story_source_kind": "code",
                 "caption_info": {"opening": op_t, "people": None, "kadraj": None,
                                  "beat_2": hp.donma_caption_beat(mid_t),
                                  "beat_3": hp.donma_caption_beat(fin_t)},
                 "caption_candidates": None}
    problems = issues(structure, {"prompt": text, "story": st_text, "style_suffix": tl})
    if problems:
        raise es.StructureError(f"{m['label']} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{DOMAIN}|none|{event.lower()}|{m['spot']}##{m['tag']}:{geo}:{sk}|{SKELETON_CAMERA}"
    return {"domain": DOMAIN, "event": event, "ship": None, "spot": m["spot"], "story": st_text, "plain_story": plain,
            "style_suffix": tl, "prompt": text, "combo_key": combo, "trace": trace, "structure": structure,
            "axes_json": axes_json}


def safety_issues(kind: str, story_text: str, tail_text: str) -> list[str]:
    """Aşama 5b kapıları (mahalle v2 / heli v3): helikopter cümlesinde "hose" yok (itfaiyeci hortumu serbest), askeri
    helikopter yok, yasak fiiller, sayısız kalabalık."""
    import re
    import core.hat1 as h1
    out = []
    for s in re.split(r"(?<=[.;])\s+", f"{story_text} {tail_text}"):
        low = s.lower()
        if re.search(r"\bhoses?\b", low) and "firefighter" not in low:
            out.append(f"hortum yalnız itfaiyecide: {s[:60]}")
        if "helicopter" in low and re.search(r"\bhoses?\b", low):
            out.append(f"helikopterde hortum: {s[:60]}")
        if re.search(r"\b(military|army|soldiers?)\b", low) and "never military" not in low:
            out.append(f"askeri: {s[:60]}")
    out += [f"yasak fiil: {x.group(0)}" for x in h1.YASAK_FIIL_RX.finditer(story_text)]
    out += h1.crowd_issues(story_text)
    return out


def issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: gönderilecek metin koddan yeniden kurulanla birebir aynı mı + zorunlu/yasak. Boş = gönder."""
    import core.pool_word_gate as pwg
    tb = structure.get("ates_tahliye") or {}
    kind = tb.get("kind")
    if kind not in MODES:
        return [f"ateş tahliye modu geçersiz ({kind})"]
    m = MODES[kind]
    sv = tb.get("surum") or SURUM
    if sv not in SURUMLER[kind]:
        return [f"{m['label']}: sürüm yok ({sv})"]
    try:
        want = prompt(kind, tb.get("camera"), tb.get("mid"), tb.get("final"), tb.get("light"), tb.get("geo"), sv)
        want_story = story(kind, tb["mid"], tb["final"], sv, tb["camera"])
        want_tail = kind_tail(kind, tb["camera"], tb["light"], tb["geo"], sv)
    except (es.StructureError, KeyError, TypeError) as e:
        return [str(e)]
    out = []
    if texts(kind, sv)["ks"]:   # 10 Ara: kamera lint + simge yapı
        import core.kamera_simge as ks
        if ks.is_eye(tb["camera"]):   # 17 Ara gece: göz hizası tam cümle
            out += ks.camera_issues(camera_text(kind, tb["camera"], tb["geo"], sv))
            out += ks.eye_issues(info.get("prompt", "") or "", tb["camera"])
        else:
            out += ks.camera_issues(texts(kind, sv)["camera_tpl"].format(k=camera_text(kind, tb["camera"], tb["geo"],
                                                                                        sv)))
        if not GEOS_KS[tb["geo"]].get("landmark"):
            out.append(f"simge yapı yok ({tb['geo']})")
    if tb.get("iskelet") != skeleton_key(tb["camera"], tb["mid"], tb["final"]):
        out.append("iskelet anahtarı eksenlerle aynı değil")
    if info.get("style_suffix") != want_tail:
        out.append("stil eki kalıp değil")
    if info.get("story") != want_story:
        out.append("hikâye kalıpla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != want:
        out.append("prompt kalıpla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    for need in texts(kind, sv)["required"]:
        if tb["camera"].startswith("G") and need in EYE_NOT_REQUIRED:   # 17 Ara gece: yüksek kamera ifadeleri
            continue
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    for bad in texts(kind, sv)["forbidden"]:
        if bad in low:
            out.append(f"bu modda olmayan ifade var: {bad}")
    if sv != "v1" and (kind, sv) in (("mahalle", "v2"), ("heli", "v3")):
        out += safety_issues(kind, want_story, want_tail)
    for term in pwg.mode_term_hits(text, m["mod"], tb.get("final")):
        out.append(f"yasak kök: {term}")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {MAX_WORDS})")
    if len(text) > MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {MAX_CHARS})")
    return out


# ── 17 Ara 2026 (Bahadır, simge kuralı; core/hat1.py 17 Ara bölümü) ─────────────────────────────────────────────────
# Hollywood tabelası (okunur yazı), Pikes Peak / Mount Rainier (doğal), Neuschwanstein (şehir merkezi değil) pasif.
# Yerine ateş hortumunun üç coğrafyası (Bahadır kararı: yangın modlarına Atina + Lizbon): Los Angeles · Griffith,
# Atina · Akropolis, Lizbon · Monsanto. Mahalle 3b kalıbında ("behind" serbest), heli yakın kalıpta ("behind" yok).
GEOS_KS_PASIF_17ARA = {"G6": "17 Ara simge kuralı: Hollywood tabelası okunur yazı; yerine G10 Griffith",
                       "G7": "17 Ara simge kuralı: doğal simge (Pikes Peak)",
                       "G8": "17 Ara simge kuralı: doğal simge (Mount Rainier)",
                       "G9": "17 Ara simge kuralı: şato şehir merkezinde değil (Neuschwanstein); yerine G11 Atina"}
GEOS_KS_PASIF_METIN_17ARA = {g: GEOS_KS.pop(g) for g in GEOS_KS_PASIF_17ARA}
GEOS_KS_HELI_PASIF_METIN_17ARA = {g: GEOS_KS_HELI.pop(g) for g in GEOS_KS_PASIF_17ARA}
GEOS_KS_PASIF.update(GEOS_KS_PASIF_17ARA)
GEOS_KS.update({
    "G10": {"name": "Los Angeles · Griffith", "landmark": "Griffith Observatory", "region": "ABD",
            "text": "Setting: a Los Angeles hillside suburb, the Griffith Observatory behind."},
    "G11": {"name": "Atina · Akropolis", "landmark": "Acropolis", "region": "Avrupa",
            "text": "Setting: a pine-covered Athens hillside suburb, the Acropolis behind."},
    "G12": {"name": "Lizbon · Monsanto", "landmark": "25 de Abril Bridge", "region": "Avrupa",
            "text": "Setting: a Lisbon hillside suburb by the Monsanto forest, the 25 de Abril Bridge behind."},
})
GEOS_KS_HELI.update({
    "G10": {**GEOS_KS["G10"], "text": "Setting: a Los Angeles hillside suburb below the Griffith Observatory."},
    "G11": {**GEOS_KS["G11"], "text": "Setting: a pine-covered Athens hillside suburb below the Acropolis."},
    "G12": {**GEOS_KS["G12"], "text": "Setting: a Lisbon hillside suburb by the Monsanto forest and the 25 de Abril Bridge."},
})
# 2 Oca 2027 (Bahadır): 🔥 Mahalle, simge yalnız son cümlede; Setting'deki ", the ... behind" çıktı. Heli'nin Setting
# metinleri yukarıda ayrı yazılı (GEOS_KS_HELI), aynen.
GEOS_KS["G10"] = {**GEOS_KS["G10"], "text": "Setting: a Los Angeles hillside suburb."}
GEOS_KS["G11"] = {**GEOS_KS["G11"], "text": "Setting: a pine-covered Athens hillside suburb."}
GEOS_KS["G12"] = {**GEOS_KS["G12"], "text": "Setting: a Lisbon hillside suburb by the Monsanto forest."}
# 3 aktif coğrafyada "son 3" imkânsız (her üretim tekrar ederdi); kural "son 2" (her coğrafya 2 üretim arayla döner).
GEO_BLOCK_10ARA = GEO_BLOCK
GEO_BLOCK = min(GEO_BLOCK, len(GEOS_KS) - 1)


# ── 17 Ara 2026 gece (Bahadır, madde 1): GÖZ HİZASI KAMERALAR (core.kamera_simge.EYE_MODES: mahalle ve heli G4 araba
# içi + G5 bina girişi). Yüksek kameralar (K1-K4) aynen. Göz hizasında yüksek kamera cümlesinin zorunlu ifadeleri
# ("high vantage", "the camera stays fixed, never descending, ...") beklenmez; sabitlik ortak cümlede. Heli açılışındaki
# "Six residents run below." göz hizasında "run along the street".
EYE_NOT_REQUIRED = ("the camera stays fixed, never descending, never pans, turns or follows", "high vantage")


def _add_eye() -> None:
    import core.kamera_simge as ks
    for k in ks.eye_cams("ates_tahliye:mahalle"):
        assert ks.eye_cams("ates_tahliye:heli") == ks.eye_cams("ates_tahliye:mahalle")   # CAMERAS_KS ortak
        CAMERAS_KS[k] = ks.eye_sentence("ates_tahliye:mahalle", k)
        CAMERA_LABELS_KS[k] = ks.EYE_ROLES[k].strip("()")


_add_eye()


# 22 Ara 2026 MADDE 13.4: stil ekinin sonunda aksiyon cümlesi (core.acilis_kapisi.AKSIYON_134; göz hizası K1 ile
# kurulduğu için cümle zaten içindeyse tekrar eklenmez)
_kind_tail_134_eski = kind_tail


def kind_tail(kind: str, camera: str, light: str, geo: str, surum: str | None = None) -> str:
    import core.acilis_kapisi as ak
    out = _kind_tail_134_eski(kind, camera, light, geo, surum)
    return ak.aksiyon_ekle(f"ates_tahliye:{kind}", out) if surum in (None, texts(kind)["surum"]) else out
