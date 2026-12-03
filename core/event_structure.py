"""
Yapılandırılmış olay hattı (3 Eki 2026, Bahadır): olayın kurgusu kodda, GPT sadece cümle yazar.

Hikâye üç zaman diliminden oluşur ("0-4s: ... 4-9s: ... 9-15s: ..."). Etiketleri ve 0-4s'nin kilit görselini kod
yazar; 4-9s ve 9-15s'de ne olacağını kod havuzdan seçer (Notion geçmişi + süreç hafızası, LRU, son üretimlerde
geçen olay tekrar gelmez). GPT strict JSON şemasıyla üç alanı döndürür: slice_1_rest (kilit görselin devamı),
slice_2, slice_3. Kie'ye gönderimden hemen önce final_prompt_issues son prompt'u spec'ten yeniden kurup birebir
karşılaştırır; tek madde tutmazsa istek gitmez (kapalı başarısızlık, sessiz yedek yok).

Kaynak: 3 Eki sel testleri. Zaman damgalı prompt'la Seedance 15 sn'nin tamamını aksiyonla doldurdu; serbest
GPT ise su duvarını zayıf yazdı, son saniyeleri genel cümleyle ("more cars") bitirdi. Yeni olay eklemek sadece
veri eklemektir (EVENT_KEY_VISUAL + EVENT_BEATS); import anı denetimi eksik veriyi yakalar.
"""
from __future__ import annotations

import contextvars
import random
import re
import threading

import config
from core.skeleton_pipeline import (EVENT_SKELETONS, REGION_VIEW_EVENTS, REGION_VIEWS, VOLC_ENV_WEIGHTS, VOLC_ENVS,
                                     volc_env_text,
                                    VOLC_SPOT_KIND, VOLC_SPOT_WEIGHTS, VOLCANO_WEATHER_WEIGHTS, count_range,
                                    style_suffix, view_spots)
from core.trace_format import count_constraints

FLOOD = "Flash flooding in city streets"
TIDAL = "Tidal wave surges over a coastal city street"
MUDSLIDE = "Mudslide pours down a hillside street"
SLOPE = "Rain-soaked slope collapses onto a roadside"
VILLAGE = "Mud and debris torrent tears through a hillside village"
LANDFALL = "Tornado making landfall"
MARINA_TORNADO = "Tornado crosses a marina quay"
AVENUE = "Tornado sweeps down a coastal avenue"
# 🔥 Yangın (TASLAK, 8 Eki, Bahadır)
WILDFIRE = "Wall of flames sweeps into a hillside neighborhood"
FACADE_FIRE = "Flames race up a tower facade"
FIRE_TORNADO = "Fire tornado tears across a burning roadside"
# 10 Eki, Bahadır (havuzlar onaylı): yangın söndürme helikopteri
HELICOPTER = "Firefighting helicopter drops water on the flames racing toward a hillside neighborhood"
FIRE_EVENTS = (WILDFIRE, FACADE_FIRE, FIRE_TORNADO, HELICOPTER)
# 🌋 Volkan (TASLAK, 10 Eki, Bahadır)
ERUPTION = "Volcano erupts and a shockwave blows out windows"
PYROCLASTIC = "Pyroclastic cloud races down into a village street"
VOLCANIC_BOMBS = "Volcanic bombs slam into a village street"
# 13 Eki (4), Bahadır: lav nehri çıkarıldı (4 testte de kabul edilmedi; arşiv: EVENT_BEATS üstündeki ARŞİV notu)
VOLCANO_EVENTS = (ERUPTION, PYROCLASTIC, VOLCANIC_BOMBS)
# ❄️ Çığ (TASLAK, 13 Eki, Bahadır). Bahadır'ın kısa adları: koy, kayak, orman
AVALANCHE_VILLAGE = "Avalanche slams into a mountain village"
AVALANCHE_SKI = "Avalanche crashes down onto a ski lodge"
AVALANCHE_FOREST = "Avalanche rips through a pine forest into a valley"
AVALANCHE_EVENTS = (AVALANCHE_VILLAGE, AVALANCHE_SKI, AVALANCHE_FOREST)
# 🏚️ Deprem (TASLAK, 14 Eki, Bahadır). Bahadır'ın anahtarları: apartment, old stone
EARTHQUAKE_APARTMENT = "Earthquake collapses an apartment block"
EARTHQUAKE_OLD_STREET = "Earthquake collapses a row of old stone houses"
EARTHQUAKE_EVENTS = (EARTHQUAKE_APARTMENT, EARTHQUAKE_OLD_STREET)
# ☄️ Meteor (TASLAK, 29 Eki, Bahadır): denize dev meteor düşer. Kadraj (kamera noktası), ortam ve ışık her üretimde
# değişir (son 2 tekrar etmez); araç yok
METEOR = "Meteor slams into the sea off the coast"
METEOR_EVENTS = (METEOR,)
# 🗽 Özgürlük Anıtı hortumu (4 Kas 2026, Bahadır, Bölüm B). Hortum kategorisi, kilitsiz. "Hortum karaya vurur" ile aynı
# yapılandırılmış hat; veri AYRI (karaya vurur'un verisine dokunulmaz)
LIBERTY = "Tornado tears past the Statue of Liberty into Battery Park"

SLICE_LABELS = ("0-4s", "4-9s", "9-15s")
SLICE_FIELDS = ("slice_1_rest", "slice_2", "slice_3")
# Kelime aralıkları (etiketsiz). Toplam = kilit görsel + üç alan. 4 Eki, Bahadır: kuru provada 7 denemenin 3'ü
# sınır aşımıyla kaldı; 6-14/10-20/40-60'tan genişletildi. Genel 40-60 kuralı (creative_pipeline "length")
# yapılandırılmış olaylarda yerini bu toplama bırakır; diğer olaylarda aynen geçerli.
SLICE_WORDS = {"slice_1_rest": (6, 18), "slice_2": (10, 24), "slice_3": (10, 24)}
TOTAL_WORDS = (40, 70)
# Olaya özel toplam kelime aralığı (genel TOTAL_WORDS yerine). 4 Eki, Bahadır: hortum marina 40-75
TOTAL_WORDS_BY_EVENT = {"Tornado crosses a marina quay": (40, 75),
                        # 10 Eki, Bahadır: orman yangını 40-75 (kilit cümle 22 kelime; diğer yangınlar 40-70)
                        "Wall of flames sweeps into a hillside neighborhood": (40, 75),
                        # 10 Eki, Bahadır: helikopter 40-75 (kilit cümle 24 kelime)
                        "Firefighting helicopter drops water on the flames racing toward a hillside neighborhood": (40, 75),
                        # 15 Eki, Bahadır: ateş hortumu 40-75 (GPT insan cümlesini uzun yazıyor; diğer yangınlar aynı)
                        "Fire tornado tears across a burning roadside": (40, 75),
                        # 10 Eki, Bahadır: volkanın 4 olayı 40-75
                        "Volcano erupts and a shockwave blows out windows": (40, 75),
                        "Pyroclastic cloud races down into a village street": (40, 75),
                        "Volcanic bombs slam into a village street": (40, 75),
                        # 13 Eki, Bahadır: çığ 40-75 (volkan gibi). 14 Eki (5), Bahadır kararı: 40-70 (yamaçlı
                        # kamera şablonuyla stil eki en fazla 101 kelime; 70 + 3 etiket + 101 = 174 ≤ 175)
                        "Avalanche slams into a mountain village": (40, 70), "Avalanche crashes down onto a ski lodge": (40, 70), "Avalanche rips through a pine forest into a valley": (40, 70),
                        # 14 Eki, Bahadır: deprem 40-70 (çığ gibi)
                        "Earthquake collapses an apartment block": (40, 70), "Earthquake collapses a row of old stone houses": (40, 70),
                        # 29 Eki, Bahadır: meteor 40-75 (diğer yapılandırılmış olaylarla aynı; kilit cümle 33 kelime)
                        "Meteor slams into the sea off the coast": (40, 75)}
# 3 Kas 2026, Bahadır (sel su kontrolü, seçim c): VERBATIM su seviyesi cümleleri 4-9s ve 9-15s'ye eklendi; SADECE selde
# hikâye 40-80, 4-9s en fazla 26, 9-15s en fazla 30 kelime, son prompt 185 (PROMPT_WORDS_BY_EVENT). Diğer olaylar aynı.
TOTAL_WORDS_BY_EVENT[FLOOD] = (40, 80)
SLICE_WORDS_BY_EVENT = {FLOOD: {"slice_2": (10, 26), "slice_3": (10, 30)}}
# 4 Kas (A6), Bahadır kararı: sel insan hikâyesi ekseni (b/c cümleleri 4-9s / 9-15s'e ekleniyor). Sadece selde: tavan
# 215 kelime (PROMPT_WORDS_BY_EVENT), karakter 1400 aynen; sınırlar frame_budget ölçümünün en büyükleri: 4-9s 43, 9-15s
# 45, hikâye 40-116. Önceki 26 / 30 / 40-80 / 185.
# 6 Kas 2026, Bahadır (KİLİT, Aşama 0): sel 3249de8 hâline döndü (4 Kas 02:00, 8/10). 4 Kas sınırları PASİF (bu sözlük
# okunmaz, kayıt). Sel üç sınır da 3 Kas değerinde: yukarıdaki (40, 80) ve (10, 26) / (10, 30), prompt 185.
FLOOD_4KAS_PASSIVE_LIMITS = {"prompt_words": 215, "total": (40, 116),
                             "slices": {"slice_2": (10, 43), "slice_3": (10, 45)}}
# 4 Kas (2), Bahadır kararı: Özgürlük Anıtı hikâyesi 40-85 (kilit cümle 32 kelime; ölçülen 71-83)
TOTAL_WORDS_BY_EVENT[LIBERTY] = (40, 85)
# 11 Kas 2026, Bahadır (A7): kül bulutu açılış E 37 kelime; en uzun kod yedeği hikâyesi 92 (E + P8 + Q8)
TOTAL_WORDS_BY_EVENT[PYROCLASTIC] = (40, 92)
# 11 Kas 2026 (2), Bahadır (8): helikopter birebir insan cümleleri (en uzun 12 kelime) + G8 ile en uzun kod yedeği hikâyesi 81.
# Önceki 40-75
TOTAL_WORDS_BY_EVENT[HELICOPTER] = (40, 81)


def slice_words(event: str, field: str) -> tuple[int, int]:
    """Dilimin kelime aralığı (olaya özel aralık yoksa SLICE_WORDS)."""
    return SLICE_WORDS_BY_EVENT.get(event, {}).get(field, SLICE_WORDS[field])
# Kie seedance-2-fast prompt sınırı 20000 karakter (docs.kie.ai/market/bytedance/seedance-2-fast, 4 Eki doğrulandı).
# Bizim sınırımız onun çok altında: en uzun stil eki 742 + 60 kelimelik hikâye (kelime başına 8 karakterle ~480)
# ≈ 1224; 1200 bu hikâyeyi haksız reddederdi. Tam kapsam testinde ölçülen en uzun prompt 1062. 70 kelimelik
# toplamla (4 Eki): ölçülen ortalama kelime uzunluğu 5,58 harf -> ~1221; 1400'e ulaşmak için ortalama 8,6 harf
# gerekir. Aşım dilim kalite kapısında GPT'ye "kısalt" geri bildirimi olur; son denetimde kapalı başarısızlık.
SEEDANCE_PROMPT_LIMIT = 20000
MAX_PROMPT_CHARS = 1400
RECENT_BEAT_BLOCK = 3          # son N üretimde geçen 4-9s / 9-15s olayı tekrar seçilmez
# Olaya özel engelleme derinliği (10 Eki, volkan): havuzu küçük (dilim başına 3-4 madde) olaylarda 3 derinlik, kamera
# dışlamalarıyla birlikte adayı bitirir. Değerler her kamera noktasında en kötü durumda en az bir çift kalacak şekilde
# seçildi (TestVolcano.test_no_candidates_never); 0 = engelleme yok, sadece LRU. Diğer olaylar RECENT_BEAT_BLOCK.
# 13 Eki (4), Bahadır: volkan havuzları 5-6 maddeye çıktı; patlama ve bombalar standart 3 (önceki geçici değerler
# patlama 1, lav 1, bombalar 1, piroklastik 0). Kül bulutu 2 (Bahadır kararı): çatı maddeleri (P3, P6, Q3, Q6) çatı
# terası ve balkonda seçilmediği için orada 4 × 4 madde ve 8 yasak çift kalıyor, 3 derinlik en kötü durumda adayı
# bitirir.
RECENT_BEAT_BLOCK_BY_EVENT = {PYROCLASTIC: 2,
                              # 11 Kas (6), Bahadır: dev dalga 2 (4 x 4 havuzda 3 derinlik tek döngüye zorluyordu: 40
                              # basışta 4 çift). Sadece orta/final; diğer eksenler aynen
                              TIDAL: 2,
                              # 13 Eki, çığ: köy standart 3; kayak 2 (istasyon terasında teleferik ve çatı maddeleri
                              # yok, 4 × 4 madde, 3 derinlik en kötü durumda adayı bitirir); orman 2 (balkonda çatı
                              # maddesi yok, 10 yasak çift, aynı sebep). Bahadır talimatı: aday kalmazsa 2.
                              # 14 Eki (3), zayıf madde temizliği: yasak çiftler arttı (köy 10, kayak 11, orman 18).
                              # Köy 2 (balkonda 4 × 4 madde, 3 derinlikte aday biter); kayak 2 (istasyon terası);
                              # orman 1 (balkonda E1/E2'nin tek eşi F4, 2 derinlikte aday biter). Testli.
                              AVALANCHE_VILLAGE: 2, AVALANCHE_SKI: 2, AVALANCHE_FOREST: 1,
                              # 14 Eki, Bahadır: deprem havuzları 4 + 4, son 2 üretimin maddeleri elenir. Apartmanda
                              # balkon noktası (*) maddeleri elediği için 3 × 3 kalır; 2 derinlikte kalan tek çift yasak
                              # çifte denk gelebilir: o durumda 1'e düşer (BEAT_BLOCK_FALLBACK_EVENTS, testli)
                              EARTHQUAKE_APARTMENT: 2, EARTHQUAKE_OLD_STREET: 2,
                              # 29 Eki: meteor havuzu puanlamadan sonra 2 + 2 madde, kod yedeğine sığan 3 çift. 1
                              # derinlikte bile (M6+N3 sonrası) aday kalmıyor: engelleme yok, en uzun süredir
                              # kullanılmayan çift (LRU) seçilir; 3 çift sırayla döner
                              METEOR: 0}
# Aday kalmazsa derinliği 1'e düşen olaylar (14 Eki, deprem). Diğer olaylarda davranış aynı (aday bitince hata).
# 17 Eki (temizlik turu): hortum karaya vuruş (4 + 4 kaldı), orman yangını (balkonda 3 + 3) ve çığ köy (6 yeni hariç
# çift, balkonda 7 çift) de: en kötü durumda olaya özel derinlik adayı bitirir, 1 derinlikte en az 3 çift kalır.
# 18 Eki: ateş hortumu listeden çıktı (kısa metinlerle 45 izinli çift, 3 derinlikte en kötü durumda 12 çift kalıyor;
# 17 Eki'de 23 çiftle eklenmişti)
# 18 Eki (2): cephe yangını da (Parti 2 sonrası 6 + 4 madde, 7 hariç çift: 3 derinlikte en kötü durumda aday biter,
# 1 derinlikte 9 çift kalır)
# 4 Kas (4): Özgürlük Anıtı da (B4, B6 pasif: 4-9s'te 4 madde, 15 çift; 3 derinlikte 48 geçerli sırada aday biter,
# ör. B1+C3, B3+C2, B5+C4 sonrası sadece B2 kalır ve B2'nin C1/C6 eşi dışlı; 1 derinlikte her zaman aday var)
BEAT_BLOCK_FALLBACK_EVENTS = (EARTHQUAKE_APARTMENT, EARTHQUAKE_OLD_STREET, LANDFALL, WILDFIRE, AVALANCHE_VILLAGE,
                              FACADE_FIRE, LIBERTY,
                              PYROCLASTIC,   # 6 Kas, Bahadır kararı: Q2 pasif (çatı terası/balkon 3 final)
                              # 6 Kas (2): T1 ve H3 pasif, 3 derinlikte sırayla aday bitebilir (dev dalga T2/T8 + W1
                              # yasak; sokak H1 + M8 yasak). Aday varken seçim aynı, sadece çıkmazda derinlik 1.
                              TIDAL, MUDSLIDE,
                              # 11 Kas (2): heyelan köy K2 K4 L3 L6 pasif (dilim başına 4; köy evi balkonunda 9-15s'te L4 L5),
                              # helikopter F3 G1 G5 pasif (yamaç evi balkonunda 4-9s'te F1 F4 F6): 3 derinlikte aday biter
                              VILLAGE, HELICOPTER,
                              # 11 Kas (3): ateş hortumu bütçe dışlamasıyla 4-9s'te fiilen T2, T7 (T4, T8 sığmıyor)
                              FIRE_TORNADO,
                              # 1 Ara 2026 (büyük çeşitlilik): marina dilim başına 3 (Y2 Y8 Y9 / Z1 Z8 Z9; 1 Ara (3) Z6 yerine Z9)
                              MARINA_TORNADO,
                              # 3 Ara 2026 (araç kuralı): yamaç R1 R5 pasif, 4-9s'te R2 R4 kaldı
                              SLOPE)

# ── Kilit görsel (0-4s'nin ilk cümlesi, kod yazar) ──────────────────────────────────────────────────────────
EVENT_KEY_VISUAL = {
    # 3 Eki, Bahadır onayı. Kaynak: zaman damgalı Seedance testi (fd6882cd) ve stil ekindeki kamera nesnesi.
    FLOOD: "A waist-high wall of brown muddy floodwater surges into the street.",
    # 4 Eki, Bahadır onayı. Kaynak: EVENT_OUTCOMES'taki kahverengi molozlu dalga (1 Eki, 6 görünüm videosu).
    TIDAL: "A towering brown tidal wave thick with debris crashes over the waterfront onto the coastal street.",
    # TASLAK (4 Eki, Bahadır hazırlığı, onay bekliyor): heyelan
    # 21 Eki (genel kalite), Bahadır: çamur gri lapa gibi çıktı; "mud" geçen ilk ifadeye doku. Önceki: "A massive wall
    # of brown mud and rocks tears loose...", "...a fast torrent of brown mud and rocks surges across the road.", "A
    # massive torrent of brown mud, logs and rocks bursts through the drenched hillside village."
    # 3 Kas 2026, Bahadır (toplu düzeltme, Aşama 5): açılış A testi kuru, eski bir heyelan izi üretti (yağmur ve çamur
    # yok, aksiyon 1/10). Kilitli köy olayının kilit cümlesine ve hit prompt'lara (1 Eki 22:09 köy, 425K+; yamaç 296K+)
    # yaklaştırıldı: "torrent" (akan), "drenched" + "in pouring rain" (ıslak, yağmur görünür), "is already bursting"
    # (hareket ilk karede; çığ/deprem kanıtlı kalıbı "is already ..."), kopma anı ("tears loose from the saturated
    # hillside") yok. Önceki A: "A massive wall of thick brown mud full of rocks, branches and debris tears loose from
    # the saturated hillside and pours down the steep street." (25 kelime; yeni 24)
    MUDSLIDE: "A massive torrent of thick brown mud full of rocks, branches and debris is already bursting down the "
              "drenched steep street in pouring rain.",
    SLOPE: "The saturated slope collapses and a fast torrent of thick brown mud full of rocks, branches and debris "
           "surges across the road.",
    VILLAGE: "A massive torrent of thick brown mud full of rocks, branches and debris bursts through the drenched "
             "hillside village.",
    # TASLAK (4 Eki, Bahadır hazırlığı, onay bekliyor): hortum
    LANDFALL: "A violent tornado makes landfall on the waterfront, tearing roofs and signs into the air.",
    # 4 Eki, Bahadır: marina test videosunda sorun çıktı. Eski: "A violent tornado crosses the marina, bending masts
    # and ripping covers off the yachts as it sweeps toward the quay road." Ara taslak (canlıya alınmadı; Z6/Y5 ile
    # aynı nesneler, 22 kelime): "A violent tornado slams into the marina, ripping covers off the yachts and hurling
    # deck chairs and dock boxes across the quay."
    # 4 Eki, Bahadır: marina yeniden tasarımı (yüksek teras, rıhtım ve kafe sahneleri). Önceki canlı metin:
    # "A violent tornado slams into the marina, ripping covers off the yachts and hurling debris across the quay."
    # 1 Ara 2026 (3), Bahadır: yalnız "and umbrellas" çıktı. Önceki: "A violent tornado tears in from the sea onto the
    # marina quay, ripping palms and umbrellas off the ground."
    MARINA_TORNADO: "A violent tornado tears in from the sea onto the marina quay, ripping palms off the ground.",
    AVENUE: "A violent tornado sweeps down a palm-lined coastal avenue, hurling signs, branches and debris along the "
            "road.",
    # TASLAK (8 Eki, Bahadır): yangın kilit cümleleri, Bahadır'ın metni birebir
    WILDFIRE: "A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, "
              "igniting roofs and trees.",
    FACADE_FIRE: "Flames race up the glass facade of a tower, blowing out windows and raining burning debris onto the "
                 "street.",
    # 15 Eki (2), Bahadır: hortum dev ve karenin ana unsuru, ölçek kıyası. Önceki: "A violent fire tornado tears across
    # a burning roadside, hurling flames, burning branches and embers across the road."
    # 16 Eki, Bahadır: ortam ekseni (FIRE_TOR_ENVS). Gerçek kilit cümle seçilen ortamınkidir (event_key_visual); bu
    # değer ilk ortamın cümlesi (varsayılan). Önceki (15 Eki 2): "A colossal fire tornado, several times taller than the
    # tallest buildings and trees, tears across the burning roadside, its wide base engulfing a field of flames."
    # 18 Eki (2), Bahadır: dönen huni (videolarda düz yangın sütunu çıkıyordu). Önceki başlangıç: "A colossal fire
    # tornado, several times taller than the houses and trees, ..."
    FIRE_TORNADO: "A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, "
                  "tears out of a burning forest into a residential area, its wide base engulfing the houses.",
    # 10 Eki, Bahadır onayı: helikopter kilit cümlesi birebir. 31 Eki (3), Bahadır (su tarifi: Seedance suyu ince,
    # sürekli bir sütun gibi çiziyordu): önceki "...and drops a huge load of water onto the wall of flames racing toward
    # the houses."
    HELICOPTER: "A firefighting helicopter swoops over a hillside neighborhood and its bucket releases its whole load "
                "at once in a wide falling sheet onto the wall of flames racing toward the houses.",
    # 10 Eki, Bahadır: volkan kilit cümleleri birebir
    ERUPTION: "The volcano erupts above a village, a shockwave blowing out windows along the street as an ash column "
              "towers into the sky.",
    # 31 Eki (2), Bahadır: ortam nötr ("a village street" -> "the street"; banliyö/kasaba ortamıyla çelişiyordu).
    # Önceki kül bulutu "...and slams into a village street.", bombalar "...and slam into a village street, punching..."
    PYROCLASTIC: "A pyroclastic cloud races down the volcano’s flank and slams into the street.",
    VOLCANIC_BOMBS: "Glowing volcanic bombs streak down from the erupting volcano and slam into the street, "
                    "punching through roofs and igniting cars.",
    # 13 Eki, Bahadır: çığ kilit cümleleri birebir. 14 Eki (ilk test dersi): ilk temas ilk 2 saniyede, kameranın hemen
    # altındaki yapıya (köy testinde ilk ev ~5. sn'de vuruldu). Bahadır kararı (14 Eki): b kuralı (hikâyede "camera"
    # yok) korunur, metindeki "right below the camera" yerine "right below the railing". Önceki köy: "...slams into a mountain village, a wall
    # of snow engulfing the first chalets."; kayak: "...hits a mountain lodge, a cloud of snow bursting over its
    # terrace."; orman: "...rips through a pine forest above a valley and hits the houses below, a white cloud rolling
    # over them."
    # 14 Eki (2), Bahadır: köyde "village" eklendi (olay adı kapısı en az 2 kök ister; GPT ipucu kaldırıldı)
    # 14 Eki (4), Bahadır: çığ ilk ~10 sn yavaş yaklaştı (ilk temas 11. sn). Çığ ilk karede evlerin içinde ("is
    # already crashing"); "right below the railing" çıktı (insanların yakınlığı kodda aynen: slice_near_camera).
    # Önceki köy: "A powder avalanche thunders down the slope and smashes into the village chalets right below the
    # railing, snow bursting over their roofs and through the street."; kayak: "An avalanche crashes down the ski
    # slope and slams into the lodge right below the railing, a cloud of snow bursting over its terrace."; orman:
    # "A huge avalanche rips through the pine forest above and hits the cabins right below the railing, a white cloud
    # rolling over their roofs."
    # 14 Eki (5), Bahadır: yamaç açıkça anılır ("roaring down the steep slope / ski slope / through a pine forest").
    # Önceki (4): köy "...is already crashing into the first chalets of a village..."; kayak "...is already slamming
    # into a mountain lodge, snow bursting over its terrace and walls."; orman "...is already ripping through a pine
    # forest and hitting the cabins at its edge, a white cloud rolling over their roofs."
    AVALANCHE_VILLAGE: "A powder avalanche is already roaring down the steep slope into the first chalets of a village, a "
                       "wall of snow bursting over their roofs and through the street.",
    AVALANCHE_SKI: "An avalanche is already roaring down the ski slope into a mountain lodge, snow bursting over its "
                   "terrace and walls.",
    AVALANCHE_FOREST: "An avalanche is already roaring down through a pine forest into the cabins at its edge, a white "
                      "cloud rolling over their roofs.",
    # 14 Eki, Bahadır: deprem kilit cümleleri birebir (aksiyon ilk karede: "is already shaking")
    EARTHQUAKE_APARTMENT: "The ground is already shaking violently and a six-storey apartment block across the street "
                          "collapses floor by floor, a huge dust cloud bursting out of it.",
    EARTHQUAKE_OLD_STREET: "The ground is already shaking violently and a row of old stone houses along the street "
                           "collapses one after another, dust and rubble bursting into the street.",
    # 29 Eki, Bahadır: meteor kilit cümlesi birebir (0-4s)
    METEOR: "A blazing meteor tears across the sky trailing fire and smoke and slams into the sea just off the coast, "
            "erupting in a blinding flash and a towering column of water and steam.",
    # 4 Kas 2026, Bahadır (B3): Özgürlük Anıtı hortumu kilit cümlesi birebir (tek açılış, sadece bu olay)
    LIBERTY: "A colossal wedge tornado, far wider than Liberty Island, tears across New York Harbor past the Statue of "
             "Liberty, ripping spray off the water, and slams into the Battery Park waterfront promenade.",
}

# ── Bölge araçları (4-9s'deki {vehicle}). Görünüm tariflerindeki araçlardan. terms: dilimde aranan ad. ──────
# 17 Eki, Bahadır (temizlik turu): küçük araç yok (küçük araba, hatchback, kompakt, küçük van videoda kayboluyor).
# Önceki: north_african_coast small hatchback / small car, north_european_seaside small car / hatchback, riviera
# small car / hatchback, east_asian_coast small boxy car / compact car / small van. Eski adlar RETIRED_VEHICLES'ta.
# 3 Kas 2026, Bahadır (sel su kontrolü): sahnede tek kahraman araç; her araç arka plandan ayrışan tek renkte (sel + dev
# dalga ortak liste). Önceki adlar: white SUV / large SUV / SUV, pickup truck, sedan, delivery van, box truck, delivery
# truck (eski kayıtlar REGION_VEHICLE_COLOR_RENAMES ile okunur). Notion combo key sıfırlanması kabul edildi.
REGION_VEHICLES = {
    "gulf_metropolis": [("red SUV", ("suv",)), ("yellow pickup truck", ("pickup", "truck")),
                        ("blue sedan", ("sedan", "saloon"))],
    "north_african_coast": [("red SUV", ("suv",)), ("yellow pickup truck", ("pickup", "truck")),
                            ("green delivery van", ("van",))],
    "us_coastal_town": [("yellow pickup truck", ("pickup", "truck")), ("red SUV", ("suv",)),
                        ("blue sedan", ("sedan", "saloon"))],
    "north_european_seaside": [("red SUV", ("suv",)), ("orange delivery truck", ("truck", "lorry")),
                               ("green delivery van", ("van",))],
    "riviera": [("red SUV", ("suv",)), ("yellow pickup truck", ("pickup", "truck")),
                ("green delivery van", ("van",))],
    "east_asian_coast": [("red SUV", ("suv",)), ("orange box truck", ("truck", "lorry")),
                         ("green delivery van", ("van",))],
}
REGION_VEHICLE_COLOR_RENAMES = {"white SUV": "red SUV", "large SUV": "red SUV", "SUV": "red SUV",
                                "pickup truck": "yellow pickup truck", "sedan": "blue sedan",
                                "delivery van": "green delivery van", "box truck": "orange box truck",
                                "delivery truck": "orange delivery truck"}
# ── Olay araçları: bölge görünümü olmayan olaylarda (TASLAK, 4 Eki, heyelan). Görünümlü olaylar REGION_VEHICLES. ─
# 17 Eki: "small car" -> "delivery truck"; köyde "small van" / "old hatchback" -> "white van" / "large SUV"
_BIG_VEHICLES = [("pickup truck", ("pickup", "truck")), ("delivery truck", ("truck", "lorry")), ("white van", ("van",)),
                 ("SUV", ("suv",))]
EVENT_VEHICLES = {
    MUDSLIDE: _BIG_VEHICLES,
    SLOPE: _BIG_VEHICLES,
    VILLAGE: [("pickup truck", ("pickup", "truck")), ("white van", ("van",)), ("large SUV", ("suv",))],
    # TASLAK (4 Eki, hortum)
    LANDFALL: _BIG_VEHICLES,
    MARINA_TORNADO: _BIG_VEHICLES,
    AVENUE: _BIG_VEHICLES,
    # TASLAK (8 Eki, yangın). Orman ve cephe yangınında araç havalanmaz (NO_LIFT_SLICE); ateş hortumunda havalanır
    WILDFIRE: _BIG_VEHICLES,
    FACADE_FIRE: _BIG_VEHICLES,
    FIRE_TORNADO: _BIG_VEHICLES,
    # 10 Eki: helikopter (araç sadece F3/F6'da; havalanmaz, NO_LIFT_SLICE)
    HELICOPTER: _BIG_VEHICLES,
    # 10 Eki: volkan. 13 Eki: lav ve kül bulutu araçsız (havuzlarında {vehicle} yok, uses_vehicle)
    ERUPTION: _BIG_VEHICLES,
    VOLCANIC_BOMBS: _BIG_VEHICLES,
    # 4 Kas (B8), Bahadır: tek kahraman araç, belirgin renk
    LIBERTY: [("yellow taxi", ("taxi", "cab")), ("red SUV", ("suv",)), ("blue sedan", ("sedan", "saloon"))],
}
# 17 Eki: çıkarılan küçük araç adları -> yerine gelen büyük araç (eski kayıt/fixture okunurken; üretimde seçilmez).
# Görünümlü olaylarda karşılık görünümün listesinden (RETIRED_VEHICLES_BY_VIEW), diğerlerinde olayın listesinden.
RETIRED_VEHICLES = {"small car": "delivery truck", "small hatchback": "large SUV", "hatchback": "large SUV",
                    "small boxy car": "large SUV", "compact car": "orange box truck", "small van": "white van",
                    "old hatchback": "large SUV"}
RETIRED_VEHICLES_BY_VIEW = {   # 3 Kas: karşılıklar renkli adlarla (REGION_VEHICLE_COLOR_RENAMES)
    "north_african_coast": {"small hatchback": "red SUV", "small car": "yellow pickup truck"},
    "north_european_seaside": {"small car": "red SUV", "hatchback": "orange delivery truck"},
    "riviera": {"small car": "red SUV", "hatchback": "yellow pickup truck"},
    "east_asian_coast": {"small boxy car": "red SUV", "compact car": "orange box truck",
                         "small van": "green delivery van"},
}


def retired_vehicle(old: str, view: str | None) -> str:
    """Çıkarılan araç adının bugünkü karşılığı (görünüm varsa görünümün listesinden)."""
    return RETIRED_VEHICLES_BY_VIEW.get(view, {}).get(old) or RETIRED_VEHICLES[old]

# ── Olay havuzları. terms: her gruptan en az bir terim dilimde geçmeli (kök + eşanlamlı; çekimler otomatik:
# s/es/d/ed/ing/ies, ünsüz ikizleşmesi, e düşmesi). Düzensiz çekimler (spun, swept, tore...) ayrıca yazılır. ──
_DRAG = ("drag", "sweep", "swept", "carry", "carried", "shove", "push", "haul", "pull", "wash", "slide", "slid",
         "drift", "tow", "sweep away")
_SPIN = ("spin", "spun", "twirl", "whirl", "rotate", "swing", "swung", "pivot", "turn", "twist", "spiral")
_LIFT = ("lift", "hoist", "raise", "heave", "off its wheels", "off the ground", "off the road", "off the pavement",
         "airborne", "pick up", "picked up")
_POLE = ("lamppost", "lamp post", "streetlight", "street light", "street lamp", "streetlamp", "light pole",
         "lamp pole", "utility pole", "pole")
_HIT = ("into", "against", "crash", "slam", "smash", "collide", "ram", "hit", "strike", "struck", "plow", "plough",
        "bang", "jam", "pin", "wedge", "press", "hurl", "throw", "threw", "thrown")
_CAR = ("car", "cars", "vehicle", "sedan", "hatchback", "suv", "van", "truck", "pickup")
# Kıyı dev dalga (4 Eki). Sel girdileriyle aynı terimler burada adlandırıldı; sel girdileri olduğu gibi kalır.
_SIDEWAYS = ("sideways", "sideway", "broadside", "side-on", "side on")
_FLING = ("fling", "flung", "toss", "hurl", "throw", "threw", "thrown", "launch")
_SHOP = ("storefront", "store front", "shopfront", "shop front", "shop window", "shop", "store", "facade", "façade",
         "building")
_CURB = ("sidewalk", "pavement", "curb", "kerb", "footpath")
_TIP = ("tip", "topple", "overturn", "flip", "roll over", "rolls over", "rolled over", "capsize", "keel over",
        "on its side", "onto its side", "on to its side", "on its roof")
_BACKWARD = ("backward", "backwards", "in reverse", "rear-first", "rear first", "tail-first", "tail first",
             "rear end first", "boot first", "trunk first")
_TOGETHER = ("together", "bumper", "side by side", "in tandem", "locked", "both", "pair")
_ROW = ("row", "line", "one by one", "one after another", "one after the other", "in turn", "in sequence",
        "in succession",
        "sequence")   # 4 Eki, Bahadır: kuru provada "A sequence of parked vehicles" reddedildi
_RIP_AWAY = ("rip", "tear", "tore", "torn", "wrench", "break loose", "breaks loose", "broke loose", "pull", "drag",
             "sweep", "swept", "carry", "carried", "peel", "wash")
_FALL = ("topple", "fall", "fell", "collapse", "crash", "snap", "tip", "keel over", "go down", "goes down",
         "went down", "bend", "buckle", "give way", "gives way")
# Heyelan (TASLAK, 4 Eki). Kıyı dev dalga/sel girdilerindeki aynı terimler adlandırıldı; o girdiler olduğu gibi kalır.
_COLLAPSE = ("collapse", "crumble", "topple", "fall", "fell", "give way", "gives way", "gave way", "burst", "break",
             "broke", "cave", "tumble", "burst apart")
_UPROOT = ("uproot", "rip", "tear", "tore", "torn", "topple", "fall", "fell", "wrench", "pull", "snap", "carry",
           "carried", "sweep", "swept", "wash")
_FENCE = ("fence", "fences", "fencing", "picket")
_TEAR = ("tear", "tore", "torn", "rip", "wrench", "sweep", "swept", "carry", "carried", "pull", "snap", "break",
         "broke", "collapse", "flatten", "uproot")
_BURY = ("bury", "buried", "engulf", "swallow", "submerge", "sink", "sank", "sunk", "to its windows",
         "up to its windows", "window-deep", "door-deep")
# 23 Eki, Bahadır (heyelan testi): GPT "crashing it into a chalet's wooden balcony" yazdı, M8 reddedildi. "chalet"
# eklendi (çoğul ve "chalet's" çekimle eşleşir; home, cottage, cabin zaten vardı)
_HOUSE = ("wall", "house", "home", "building", "facade", "façade", "cottage", "cabin", "doorway", "chalet")
_GUARDRAIL = ("guardrail", "guard rail", "crash barrier", "barrier", "railing")
_ROCK = ("boulder", "rock", "stone")
_LOGS = ("log", "logs", "timber", "lumber", "woodpile", "wood pile", "tree trunk", "trunks")
_BUMP = ("bump", "knock", "clip", "scrape", "graze", "jostle", "hit", "slam", "crash", "ram", "smash", "collide")
_NEIGHBOR = ("beside", "next", "another", "other", "second", "parked", "adjacent", "neighboring", "neighbouring")
# Heyelan H6/R6 (4 Eki, Bahadır onayı): kuru provada GPT "the car behind it", "the trailing car" yazdı. Ortak
# _TOGETHER (sel, kıyı dev dalga) değişmez; çıplak "behind" bilerek yok.
_TOGETHER_LANDSLIDE = _TOGETHER + ("the car behind it", "trailing", "following")
# 22 Eki (heyelan denetimi): yeni H6 (evin ön basamakları) ve R2 (yolun karşısındaki kaya duvarı)
_STEPS = ("front steps", "steps", "stairs", "stairway", "stoop", "doorstep", "porch", "entrance")
_ROCK_FACE = ("rock face", "rock wall", "cliff", "slope", "hillside", "embankment", "rock", "rocks")
# Hortum (TASLAK, 4 Eki). Mevcut listeler yeniden kullanılır; aşağıdakiler sadece hortum girdilerinde.
_BLOW = ("blow", "blew", "blown", "gust")
_WINDSHIELD = ("windshield", "windscreen", "front glass", "glass", "window")
_AIRBORNE = ("fly", "flew", "flying", "whirl", "swirl", "blow", "blew", "blown", "scatter", "spin", "spun")
_SIGN = ("sign", "signboard", "signpost", "billboard", "hoarding", "advertising board")
_SHELTER = ("bus shelter", "bus stop", "shelter")
_BOAT = ("yacht", "boat", "sailboat", "motorboat", "cruiser")
# Uçma maddeleri (4 Eki, Bahadır onayı): C5/C6, Y5/Y6, P5/P6 araç havalanır
# 4 Eki, Bahadır: sadece fiilli kalıplar; "into the air" gibi yer ifadeleri başka nesneyle eşleşiyordu (kuru provada
# "hovers ... fragments into the air" Y5'ten geçti). "ascend" eklendi, "hover" bilerek yok.
_LIFT_AIR = _LIFT + ("swept up", "sweep up", "sweeps up", "ascend")
_CRASH_DOWN = ("crash", "slam", "smash", "land", "drop", "plunge", "plummet", "come down", "comes down", "came down",
               "fall", "fell", "hit", "strike", "struck",
               "collapse")   # 4 Eki, Bahadır: sadece kabulü genişletir
# Marina söküm/fırlatma (4 Eki, Bahadır): hortuma özel; heyelanın ortak _TEAR listesi değişmez
_TORNADO_RIP = ("tear", "tore", "torn", "rip", "wrench", "strip", "peel", "dislodge", "snap", "break", "broke",
                "sweep", "swept", "carry", "carried") + _FLING + _AIRBORNE
# 23 Eki (hortum denetimi): marina ofisi (Y3, Z2) ve marina suyu (Y5, Z3); sadece marina girdilerinde
_MARINA_OFFICE = ("office", "marina office", "harbor office", "harbour office", "harbormaster", "harbourmaster",
                  "clubhouse", "building")
_MARINA_WATER = ("water", "sea", "harbor", "harbour", "basin", "splash")
_DOWNHILL = ("downhill", "down the hill", "down the slope", "down the street", "down the lane", "along the lane",
             "down the road", "along the road")
# Yangın (TASLAK, 8 Eki, Bahadır): yangına özel YENİ listeler; mevcut sel/heyelan/hortum listelerine dokunulmaz ve
# onlardan türetilmez. Alevin bir şeye değdiği görünmeli: alev/tutuşma grupları sadece "rüzgâr esiyor" anlatımını
# geçirmez. Çok kelimeli terimlerde çekim sadece son kelimeye uygulanır, diğer çekimler ayrıca yazılır.
_FIRE_FLAME = ("flame", "fire", "blaze", "burn", "burnt", "inferno", "ablaze", "alight", "afire", "firestorm",
               "fiery", "aflame", "smolder", "smoulder")   # 10 Eki, Bahadır: canlıda "fiery" reddedildi
_FIRE_IGNITE = ("ignite", "catch fire", "catches fire", "caught fire", "catching fire", "set alight", "sets alight",
                "setting alight", "set ablaze", "sets ablaze", "setting ablaze", "set on fire", "sets on fire",
                "setting on fire", "set fire", "sets fire", "setting fire", "burst into flame", "bursts into flame",
                "burst into flames", "bursts into flames", "bursting into flames", "go up in flames",
                "goes up in flames", "went up in flames", "going up in flames", "engulf", "consume", "torch",
                "kindle", "swallow", "devour", "envelop", "ablaze", "alight", "on fire", "in flames")
_FIRE_EMBER = ("ember", "spark", "cinder", "glowing ash", "burning ash", "firebrand")
_FIRE_FALL = ("fall", "fell", "fallen", "crash", "topple", "drop", "collapse", "come down", "comes down",
              "came down", "coming down", "tumble", "plunge", "slam", "smash", "land")
_FIRE_TREE = ("tree", "pine", "trunk", "branch", "limb", "bough")
# 17 Eki (yumuşak kapı düzeltmesi): helikopterde "treetops" ağaç sayılır (2i kuru deneme yanlış reddi, G1). Sadece
# helikopter (F4, G1, G2); orman yangınının _FIRE_TREE listesi değişmez.
_FIRE_HELI_TREE = _FIRE_TREE + ("treetop", "treeline", "tree line")
_FIRE_REVERSE = ("reverse", "back up", "backs up", "backed up", "backing up", "backward", "backwards", "retreat")
_FIRE_BACK = _FIRE_REVERSE + ("back away", "backs away", "backed away", "backing away", "lurch back",
                              "lurches back", "lurched back", "lurching back", "jerk back", "jerks back",
                              "jerked back", "pull back", "pulls back", "pulled back", "roll back", "rolls back",
                              "rolled back")
_FIRE_STOP = ("skid", "stop", "brake", "halt", "screech", "jolt", "slide", "slid")
_FIRE_TOUCH = ("lick", "touch", "reach", "scorch", "sear", "engulf", "wrap", "lap", "curl", "blister", "char",
               "singe", "envelop", "cover", "brush", "swallow")
_FIRE_FRONT = ("hood", "bonnet", "bumper", "grille", "grill", "front", "windshield", "windscreen")
_FIRE_ROOF = ("roof", "rooftop", "roofs")
_FIRE_SWERVE = ("swerve", "veer", "dodge", "weave", "steer", "jerk", "lurch", "swing", "swung",
                # 10 Eki, Bahadır: canlıda "maneuvers" reddedildi
                "maneuver", "manoeuvre", "evade", "sidestep", "careen", "zigzag")
_FIRE_RAIL = ("guardrail", "guard rail", "crash barrier", "barrier", "railing")
_FIRE_UTURN = ("u-turn", "turn around", "turns around", "turned around", "turning around", "whip around",
               "whips around", "whipped around", "wheel around", "wheels around", "spin around", "spins around",
               "spun around", "swing around", "swings around", "swung around", "turn back", "turns back",
               "turned back", "about-face")
_FIRE_CLOSE = ("close", "block", "cut off", "cuts off", "seal", "swallow", "engulf", "cover", "fill", "consume",
               "behind")
_FIRE_SPEED = ("race", "speed", "sped", "flee", "fled", "accelerate", "tear", "tore", "hurtle", "barrel", "zoom",
               "dash", "bolt", "drive", "drove", "away")
_FIRE_GLASS = ("window", "glass", "windshield", "windscreen")
_FIRE_CRACK = ("crack", "shatter", "split", "craze", "burst", "break", "broke", "blow out",
               "blows out", "blew out", "explode")
_FIRE_HOUSE = ("roof", "rooftop", "house", "home", "cottage")
_FIRE_FENCE = ("fence", "fencing", "picket", "palisade")
_FIRE_POLE = ("power pole", "utility pole", "telephone pole", "electricity pole", "pole", "pylon")
_FIRE_WIRE = ("wire", "cable", "power line", "line")
_FIRE_SNAP = ("snap", "break", "broke", "sever", "part", "fall", "fell", "drop", "whip", "lash", "spark")
_FIRE_PANEL = ("panel", "cladding", "sheet", "section", "slab")
_FIRE_DEBRIS = ("debris", "wreckage", "rubble", "fragment", "chunk", "piece", "panel", "cladding")
_FIRE_CRUSH = ("crush", "crumple", "cave", "flatten", "dent", "roof", "smash")
_FIRE_CURB = ("curb", "kerb", "sidewalk", "pavement", "footpath")
_FIRE_AWNING = ("awning", "canopy", "sunshade", "shade")
_FIRE_FLOOR = ("floor", "storey", "story", "level", "above", "upper", "higher")
_FIRE_BLOWOUT = ("blow out", "blows out", "blew out", "blowing out", "burst", "shatter", "explode", "smash", "break",
                 "broke", "pop")
_FIRE_PEEL = ("peel", "tear", "tore", "torn", "rip", "strip", "detach", "break", "broke", "come loose",
              "comes loose", "fall", "fell", "tumble", "drop", "plunge")
_FIRE_SMOKE = ("smoke",)
_FIRE_POUR = ("pour", "billow", "roll", "surge", "erupt", "belch", "spew", "gush", "burst", "climb")
_FIRE_TOWER = ("tower", "facade", "façade", "building", "floor", "storey", "story")
_FIRE_BALCONY = ("balcony", "balconies", "terrace")
_FIRE_FURNITURE = ("plant", "furniture", "chair", "table", "sofa", "cushion", "pot")
# Ateş hortumu (15 Eki, Bahadır): 10:44 testinde GPT'nin doğru T6/U4 cümleleri reddedildi. Kapı anlam bazlı (deprem
# yaklaşımı): her maddede NESNE + EYLEM grupları, eş anlamlılar geniş; listeler SADECE ateş hortumunun (_FIRE_TOR_*),
# diğer yangın olaylarının ortak listeleri değişmez. T maddelerinde araç grubu var: U maddelerinin cümleleri (çatı,
# ağaç, çalı yığını...) T sayılmasın. "spinning/whirling/swirling" hortumun kendi sıfatı olduğu için dönme grubu tek
# başına ayırt edici değil: T3 aşağı iniş (_FIRE_TOR_DOWN), T6 enkaz + çarpma ister. Yanlış pozitif testi:
# tests/test_fire_tornado_gate.py.
_FIRE_TOR_VEH = ("vehicle", "car", "suv", "truck", "pickup", "van")
# "into the air" araç grubuyla birlikte güvenli (8 Eki'de tek başına bilerek yoktu)
_FIRE_TOR_LIFT = ("lift", "hoist", "raise", "heave", "airborne", "aloft", "skyward", "skywards", "into the air",
                  "into the sky", "into the vortex", "into the funnel", "into the column", "suck into", "sucks into", "sucked into", "sucking into",
                  "drawn into", "pulled into", "swept into", "into the tornado",
                  "into the fire tornado", "into the whirlwind", "off its wheels",
                  "off the ground", "off the road", "off the asphalt", "off the pavement", "off the tarmac", "from the road",
                  "from the asphalt", "from the ground", "from the pavement", "upward", "upwards", "up into", "pick up",
                  "picks up", "picked up", "sweep up", "sweeps up", "swept up", "suck up", "sucks up", "sucked up",
                  "pluck", "snatch", "rise", "rose", "risen", "ascend", "levitate", "haul up", "hauls up", "hauled up",
                  "yank up", "yanks up", "yanked up", "carry up", "carries up", "carried up", "loft")
_FIRE_TOR_HURL = ("fling", "flung", "toss", "hurl", "throw", "threw", "thrown", "launch", "slam", "smash", "crash",
                  "hurtle", "ram", "dash", "pitch", "send", "sent", "drive", "drove", "driven", "hit", "strike",
                  "struck", "plow", "plough", "wrap", "impale", "pin", "wedge", "carry", "carried", "deposit", "dump",
                  "drop", "shove", "propel", "catapult", "bash", "batter")
# Bütün ağaç (T1, U2); "fir" yok ("fired" ile karışır). T2 dalı ayrıca.
_FIRE_TOR_TREE = ("tree", "pine", "trunk", "oak", "cedar", "cypress", "eucalyptus", "poplar", "olive", "birch", "spruce")
# 15 Eki (2): T2 dal yerine bütün ağaç gövdesi aracın üstüne; "onto" yok (T1 "aracı ağaca fırlatır" ile karışır)
_FIRE_TOR_TRUNK = _FIRE_TOR_TREE + ("log", "timber")
_FIRE_TOR_CRUSH = ("crush", "cave", "flatten", "crumple", "pin", "bury", "dent", "squash", "roof", "cab", "on top of",
                   "land on", "lands on", "landed on", "fall on", "falls on", "fell on", "drop on", "drops on",
                   "dropped on", "pancake", "buckle")
_FIRE_TOR_SPIN = ("spin", "spun", "twirl", "whirl", "rotate", "twist", "spiral", "tumble", "cartwheel", "roll", "flip",
                  "end over end", "somersault", "revolve", "corkscrew", "pirouette", "turn over", "turns over",
                  "turned over", "gyrate")
_FIRE_TOR_DOWN = ("crash down", "crashes down", "crashed down", "slam down", "slams down", "slammed down",
                  "smash down", "smashes down", "smashed down", "come down", "comes down", "came down", "coming down",
                  "drop", "plunge", "plummet", "land", "fall", "fell", "onto the road", "onto the asphalt",
                  "onto the pavement", "onto the tarmac", "onto the ground", "to the ground", "back onto", "back down",
                  "down onto", "down on", "hit the road", "hits the road", "hit the ground", "hits the ground",
                  "slam onto", "slams onto", "slammed onto", "crash onto", "crashes onto", "crashed onto",
                  "smash onto", "smashes onto", "smashed onto", "thud", "touch down", "touches down")
# T3 (15 Eki (4), Bahadır): canlıda doğru T3 cümleleri reddedildi ("draws the van upward ... crashes", "engulfs a van
# ... crashing down", "caught in the vortex ... crashing"). Şart: araç + hortuma kapılma/kaldırma + çarpma/iniş; dönme
# şart değil. "crash/slam/smash" tek başına iniş sayılır, bu yüzden T1 (ağaca çarpar) ve T5 (ters döner) cümleleri
# "unless" ile ayrılır. "whirl/spin" kapılma sayılmaz ("fire whirl" hortumun adı).
# 17 Eki: T3 havuzdan çıktı (RETIRED_BEATS); aşağıdaki listeler artık hiçbir maddede kullanılmıyor (arşiv, madde geri
# gelirse hazır).
_FIRE_TOR_SWEPT = _FIRE_TOR_LIFT + ("draw", "drew", "drawn", "pull", "suck", "catch", "caught", "grab", "snatch",
                                    "engulf", "swallow", "whisk", "carry", "carried", "seize", "scoop", "haul", "drag",
                                    "yank", "overhead", "high above", "midair", "mid-air", "in the air")
_FIRE_TOR_LANDING = _FIRE_TOR_DOWN + ("crashing down", "slamming down", "smashing down", "come crashing",
                                      "comes crashing", "came crashing", "coming crashing", "crash", "slam", "smash",
                                      "hit", "strike", "struck", "fallen", "down")
_FIRE_TOR_T3_UNLESS = _FIRE_TOR_TREE + ("upside down", "onto its roof", "on its roof", "onto its side", "overturn",
                                        "belly up", "roll over", "rolls over", "rolled over")
_FIRE_TOR_SKID = ("skid", "slide", "slid", "fishtail", "sideways", "swerve", "veer", "slew", "drift", "broadside",
                  "careen", "lurch", "spin out", "spins out", "spun out", "slip", "swing", "swung", "jackknife", "yaw",
                  "sidelong", "crabwise")
_FIRE_TOR_EMBER = _FIRE_EMBER + ("ash",)
# T4 (15 Eki (2)): hortumun tabanı aracın hemen arkasından geçer. "by" yok (T6 "flung by the tornado")
_FIRE_TOR_PASS = ("behind", "past", "passes", "passed", "passing", "alongside", "right next", "next to", "inches",
                  "close", "beside", "cross", "at its back", "in its wake", "graze", "skim", "brush past",
                  "brushes past", "just miss", "just misses", "just missed", "rake", "tail")
# T5 (15 Eki (2)): araç takla atar/ters döner. "roll" tek başına var ("rolls the van over")
_FIRE_TOR_FLIP = ("roll over", "rolls over", "rolled over", "rolling over", "roll", "flip", "overturn", "tip over",
                  "tips over", "tipped over", "onto its roof", "on its roof", "onto its side", "upside down",
                  "capsize", "turn over", "turns over", "turned over", "topple", "keel over", "keels over",
                  "keeled over", "somersault", "cartwheel", "belly up", "wheels up", "upend",
                  # 15 Eki (3): "is knocked over" (denetim boşluğu)
                  "knock over", "knocks over", "knocked over", "knocking over")
# T5 tutuşma: "catch/caught/lick/spread" yok ("caught in the vortex" T3 cümlesini T5 sayıyordu)
_FIRE_TOR_IGNITE = _FIRE_IGNITE + ("take hold", "takes hold", "took hold", "taking hold", "flare up", "flares up",
                                   "flared up", "light up", "lights up", "lit up", "erupt in flame", "erupts in flame",
                                   "erupted in flame", "erupt in flames", "erupts in flames", "erupted in flames",
                                   "erupting in flames", "start burning", "starts burning", "started burning",
                                   "begin burning", "begins burning", "began burning", "start to burn",
                                   "starts to burn", "started to burn", "begin to burn", "begins to burn",
                                   "began to burn", "scorch", "sear", "char", "blacken", "smolder", "smoulder",
                                   "blister", "melt", "erupt into flames", "erupts into flames", "erupted into flames",
                                   "fireball", "inferno")
_FIRE_TOR_DEBRIS = _FIRE_DEBRIS + ("shard", "scrap", "plank", "board", "firebrand", "projectile", "fireball")
_FIRE_TOR_IMPACT = ("slam", "smash", "crash", "collide", "hit", "strike", "struck", "pound", "ram", "batter", "punch",
                    "plow", "plough", "bash", "smack", "barrel into", "barrels into", "barreled into", "barrelled into",
                    "sideswipe", "clip", "clout", "thump", "pummel", "hammer", "t-bone", "knock", "crunch", "dent",
                    "cave", "tear into", "tears into", "tore into", "rip into", "rips into", "ripped into", "plunge into",
                    "plunges into", "plunged into", "shove", "slap", "thud", "impact")
_FIRE_TOR_TURNSTOP = ("spin", "spun", "whirl", "twirl", "rotate", "pivot", "skid", "slew", "slide", "slid", "fishtail",
                      "swing around", "swings around", "swung around", "whip around", "whips around", "whipped around",
                      "turn sideways", "turns sideways", "turned sideways", "sideways", "crosswise", "broadside",
                      "sidelong", "halt", "stop", "rest", "stall", "standstill", "stranded", "block", "jackknife",
                      "careen", "grind", "ground to", "screech", "shudder")
# 15 Eki (2): "barn/shed/building" U3'ün (ahır) nesnesi, burada yok
_FIRE_TOR_HOUSE = ("house", "home", "cottage", "cabin", "farmhouse", "bungalow", "dwelling", "homestead")
_FIRE_TOR_RIP = ("rip", "tear", "tore", "torn", "wrench", "strip", "peel", "snap", "break", "broke", "broken", "lift",
                 "hurl", "fling", "flung", "toss", "throw", "threw", "thrown", "scatter", "blow off", "blows off",
                 "blew off", "blown off", "blow away", "blows away", "blew away", "blown away", "sweep", "swept",
                 "carry", "carried", "pull", "uproot", "suck", "spit", "yank", "pluck", "snatch", "wrest", "lose",
                 "loses", "lost", "drag", "haul", "rend", "shred", "detach", "free", "loose", "launch", "send", "sent",
                 "whisk", "heave", "pry", "prise", "dislodge", "shear", "claw", "sever", "split", "hoist")
_FIRE_TOR_UPROOT = _FIRE_TOR_RIP + ("root", "out of the ground", "from the ground", "out of the earth",
                                    "from the earth", "from the soil", "topple", "knock down", "knocks down",
                                    "knocked down", "flatten")
# U3 (15 Eki (2)): tabela yerine ahır. Marina Z6 kelimeleri (wreck, demolish, splinter, tear apart...) bilerek yok.
_FIRE_TOR_BARN = ("barn", "shed", "stable", "outbuilding", "farm building", "storehouse", "granary", "hayloft",
                  "toolshed")
_FIRE_TOR_WRECK = _FIRE_TOR_RIP + ("swallow", "engulf", "consume", "devour", "apart", "to pieces", "shred", "explode",
                                   "burst", "collapse", "flatten", "smash", "crush", "cave", "crumple", "level", "raze",
                                   "gut",
                                   # 15 Eki (3): "knocks down/over the barn" (denetim boşluğu)
                                   "knock down", "knocks down", "knocked down", "knocking down", "knock over",
                                   "knocks over", "knocked over", "knocking over")
# U5 (15 Eki (2)): çit yerine odun yığını. "plank/beam/timber" yok (U3 ahırının tahtaları)
_FIRE_TOR_LOGS = ("log", "woodpile", "wood pile", "firewood", "lumber", "log pile", "cordwood", "woodstack",
                  "wood stack")
_FIRE_TOR_SCATTER = _FIRE_TOR_RIP + ("blast", "apart", "fly", "flies", "flew", "flying", "explode", "burst", "plow",
                                     "plough", "smash")
# Çalı yığını (U4): "debris" yok (U1'in "burning debris" cümlesi U4 sayılıyordu). 15 Eki (2): "pile/heap/stack/dry
# wood" yok (U5 odun yığını U4 sayılmasın); "pile of brush" brush ile geçer
_FIRE_TOR_BRUSH = ("brush", "brushwood", "scrub", "scrubland", "undergrowth", "shrub", "bush", "dry grass", "grass",
                   "twig", "thicket", "bramble", "kindling", "foliage", "vegetation", "leaves", "hay", "straw",
                   "chaparral", "sagebrush", "weeds", "tumbleweed")
_FIRE_TOR_INTAKE = ("suck", "draw", "drew", "drawn", "pull", "engulf", "lift", "swallow", "inhale", "scoop", "gather",
                    "gulp", "devour", "sweep up", "sweeps up", "swept up", "snatch", "pick up", "picks up", "picked up",
                    "take in", "takes in", "took in", "taken in", "vacuum", "consume", "absorb", "ingest", "whip up",
                    "whips up", "whipped up", "haul", "drag", "grab", "seize", "hoover", "siphon", "into the vortex",
                    "into the funnel", "into the column", "envelop", "wrap", "catch", "caught", "hoist", "raise",
                    "heave", "yank", "pluck", "rip up", "rips up", "ripped up", "tear up", "tears up", "tore up")
_FIRE_TOR_EJECT = ("spit", "spat", "spew", "hurl", "fling", "flung", "toss", "throw", "threw", "thrown", "scatter",
                   "eject", "spray", "shower", "fountain", "blast", "launch", "burst", "explode", "jet", "cascade",
                   "rain", "arc", "spill", "belch", "disgorge", "release", "send", "sent", "shoot", "shot", "flying",
                   "expel", "sling", "slung", "catapult", "hurtle", "strew", "strewn", "flick", "fan out", "fans out",
                   "fanned out", "propel", "discharge", "pour")
_FIRE_TOR_TRAILER = ("trailer", "caravan", "camper", "motorhome", "mobile home", "rv")
# 17 Eki (Parti 1): yeni yerleşim beat'lerinin nesne ve sütun grupları
_FIRE_TOR_COLUMN = ("column", "vortex", "funnel", "tornado", "whirlwind", "into the fire", "into the flames")
_FIRE_TOR_WALL = ("front wall", "facade", "façade", "house front", "front of the house", "front of a house",
                  "front of the home", "outer wall", "exterior wall")
_FIRE_TOR_PORCH = ("porch", "front steps", "steps", "stairs", "staircase", "stairway", "veranda", "stoop", "entrance")
_FIRE_TOR_GARAGE = ("garage", "carport", "workshop")
_FIRE_TOR_WHOLE = ("foundation", "whole house", "entire house", "whole home", "entire home", "whole", "entire",
                   "swallow", "devour", "gulp")
_FIRE_TOR_PLANKS = ("plank", "beam", "timber", "board", "rafter", "lumber")   # "splinter" yok (sadece marina Z6)
_FIRE_TOR_ROW = ("two houses", "both houses", "two homes", "pair of houses", "one after another", "one after the other",
                 "one by one", "in a row", "row of houses", "next house", "neighboring house", "neighbouring house",
                 "second house", "house next door", "in turn", "in quick succession")
# 11 Kas 2026 (2) (T8): hortumun tabanı park hâlindeki aracın üstünden geçer (geçiş + yerinde tutuşma). Genel "past/behind"
# yok (T4 yana itme, T7 kaçış); devirme/kaldırma/yana kayma/kaçış "unless" ile T8 sayılmaz
_FIRE_TOR_OVER = ("base", "sweeps over", "sweep over", "swept over", "sweeping over", "sweeps across", "sweep across",
                  "swept across", "passes over", "pass over", "passed over", "passing over", "moves over", "moved over",
                  "crosses over", "engulf", "swallow", "envelop")
_FIRE_TOR_ESCAPE = ("race", "speed", "sped", "accelerate", "flee", "fled", "escape", "drive away", "drives away",
                    "drove away", "driving away", "pull away", "pulls away", "pulled away", "zoom", "dash", "bolt",
                    "outrun", "hurtle", "barrel", "tear away", "tears away", "tore away", "floor it", "floors it")
_FIRE_TOR_TOSS = _FIRE_TOR_RIP + ("tip", "topple", "overturn", "flip", "roll", "knock", "capsize", "upend",
                                  "bowl over", "bowls over", "bowled over", "shove", "push", "slam", "smash", "crush",
                                  "engulf", "swallow", "flatten", "crumple", "overwhelm", "bounce", "tumble",
                                  "cartwheel")
_FIRE_FUEL = ("trailer", "caravan", "camper", "woodpile", "wood pile", "firewood", "log pile", "log", "logs")
_FIRE_TILE = ("tile", "shingle", "slate")
# Helikopter (10 Eki, Bahadır): su, buhar, helikopter, rotor rüzgârı. Yeni listeler; mevcutlar değişmez.
_FIRE_WATER = ("water", "deluge", "cascade", "torrent", "spray", "retardant", "slurry", "waterload",
               "sheet", "load")   # 31 Eki (3): su tarifi "falling sheet", "whole load" (eş anlamlı ekleme)
_FIRE_STEAM = ("steam", "vapor", "vapour", "mist", "white cloud", "white smoke")
_FIRE_HELI = ("helicopter", "chopper", "rotorcraft", "aircraft", "heli")
_FIRE_DROP = ("drop", "dump", "release", "unload", "pour", "spill", "fall", "fell", "crash", "slam", "douse",
              "drench", "unleash", "let go", "lets go")
_FIRE_DOUSE = ("extinguish", "douse", "drench", "quench", "smother", "snuff", "put out", "puts out", "knock down",
               "knocks down", "flatten", "collapse", "die down", "dies down", "die out", "dies out", "sink", "sank",
               "shrink", "fizzle", "beat back", "beats back", "kill")
_FIRE_DOWNDRAFT = ("downdraft", "down draft", "downwash", "rotor wash", "rotorwash", "rotor", "blade", "gust", "blast",
                   "wind")
_FIRE_SMOKE_EMBER = ("smoke", "ember", "spark", "ash", "cinder")
_FIRE_BEND = ("bend", "bent", "sway", "thrash", "whip", "flatten", "lash", "shake", "shook", "toss", "scatter", "blow",
              "blew", "blown", "swirl", "fling", "flung")
_FIRE_LOW = ("low", "skim", "swoop", "roar", "thunder", "buzz", "sweep", "swept", "hover", "fly", "flies", "flew",
             "pass", "scream")
_FIRE_PATH = ("road", "street", "lane", "in front", "ahead", "path")
_FIRE_RETURN = ("fight back", "fights back", "flare", "reignite", "re-ignite", "rekindle", "surge", "burst", "erupt",
                "roar back", "roars back", "fresh", "again", "renewed")
_FIRE_AGAIN = ("another", "second", "again", "circle back", "circles back", "circled back", "return", "come back",
               "comes back", "came back", "fresh", "new", "more")
_FIRE_RETREAT = ("sink", "sank", "shrink", "retreat", "die down", "dies down", "recede", "fall back", "falls back",
                 "fell back", "subside", "dwindle", "ebb", "beaten back", "pushed back", "driven back")
_FIRE_LEAP = ("leap", "jump", "spread", "race", "catch", "ignite", "engulf", "climb", "lick", "reach")
_FIRE_PULLUP = ("pull up", "pulls up", "pulled up", "pulling up", "climb", "rise", "rose", "peel away", "peels away",
                "bank away", "banks away", "fly off", "flies off", "flew off", "away", "veer off", "veers off", "soar")
_FIRE_SECOND = ("second", "another", "other", "new", "two", "pair")
# 🌋 Volkan (10 Eki, Bahadır): yeni _VOLC_* listeleri, baştan geniş eş anlamlılarla (terim kapısı kuralı: GPT'nin
# doğal anlatımı reddedilmemeli). Mevcut listeler değişmez ve kullanılmaz. Çok kelimeli terimde çekim sadece son
# kelimede; diğer çekimler ayrıca yazıldı.
_VOLC_ROCK = ("rock", "boulder", "stone", "bomb", "chunk", "block", "lump", "fragment", "ejecta", "projectile",
              "fireball", "hunk", "slab")
_VOLC_SMASH = ("smash", "slam", "crash", "hit", "strike", "struck", "punch", "pierce", "puncture", "tear", "tore",
               "torn", "rip", "burst", "shatter", "crush", "crumple", "cave", "dent", "break", "broke", "blast",
               "blow out", "blows out", "blew out", "blown out", "explode", "destroy",
               "plow", "plough", "ram", "bash", "batter", "pound", "hammer", "split",
               "gouge", "land", "drill", "bore", "slice", "cleave", "impact")
_VOLC_SHOCK = ("shockwave", "shock wave", "blast wave", "pressure wave", "blast", "shock", "concussion", "air blast",
               "wave of pressure", "explosion")
_VOLC_SHOP = ("shop", "store", "storefront", "shopfront", "shop front", "window", "display", "café", "cafe",
              "boutique", "bakery", "facade", "façade", "glass front", "showroom")
_VOLC_GLASS = ("window", "windshield", "windscreen", "glass", "pane", "windowpane", "sunroof", "glazing")
_VOLC_BURST = ("burst", "shatter", "blow out", "blows out", "blew out", "blown out", "explode", "smash", "break",
               "broke", "pop", "implode", "cave in", "caves in", "caved in", "crack",
               "blast out", "blasts out", "blasted out", "spray", "shard", "fragment", "punch out",
               "punches out", "blow in", "blows in", "blew in", "blown in")
_VOLC_BRAKE = ("brake", "stop", "halt", "skid", "screech", "jolt", "standstill", "stop short", "stops short",
               "decelerate", "lurch")
_VOLC_TILE = ("tile", "shingle", "slate", "roofing", "roof", "terracotta", "pantile")
_VOLC_ROOF = ("roof", "rooftop", "tile", "shingle", "slate", "roofing", "rafter", "beam", "eave", "chimney")
_VOLC_VEH_ROOF = ("roof", "top", "sunroof", "cabin", "hood", "bonnet", "windshield", "windscreen")
_VOLC_RIP = ("rip", "tear", "tore", "torn", "strip", "peel", "wrench", "yank", "blow off", "blows off", "blew off",
             "blown off", "break loose", "breaks loose", "broke loose", "break free", "breaks free", "broke free",
             "come loose", "comes loose", "came loose", "detach", "dislodge", "lift", "shear", "snap", "pry",
             "blow the roof off", "blows the roof off", "blew the roof off", "blowing the roof off",
             "blow the tiles off", "blows the tiles off", "blew the tiles off")
_VOLC_FLING = ("hurl", "fling", "flung", "throw", "threw", "thrown", "toss", "send", "sent", "scatter", "spray",
               "sweep", "swept", "carry", "carried", "blow", "blew", "blown", "whirl", "fly", "flies", "flew",
               "shower", "cascade", "pelt", "rocket", "catapult", "launch", "hurtle", "slam", "smash", "crash",
               "tumble", "sail", "spin", "spun", "suck", "drag")
_VOLC_SIGN = ("sign", "signboard", "billboard", "placard", "banner", "signpost", "hoarding", "plaque", "awning",
              "canopy")
_VOLC_AWNING = ("awning", "canopy", "sunshade", "shade", "overhang", "tarp", "tarpaulin", "canvas", "marquee",
                "blind", "sunblind", "parasol", "umbrella")
_VOLC_FALL = ("fall", "fell", "fallen", "crash", "slam", "smash", "drop", "plunge", "plummet", "topple", "tumble",
              "collapse", "land", "hit", "strike", "struck", "come down", "comes down", "came down", "coming down",
              "hurtle", "thud", "give way", "gives way", "gave way", "keel over", "keels over", "keeled over",
              "go down", "goes down", "went down")
_VOLC_CAR = ("car", "cars", "vehicle", "sedan", "hatchback", "suv", "van", "truck", "pickup", "automobile", "coupe",
             "minivan", "jeep", "taxi", "wagon", "convertible")
# 30 Eki (Aşama B): bombalar T7 ve kül bulutu Q6 aracı devirir (volkan listeleri ayrı kalır, _TIP ile aynı terimler)
_VOLC_FLIP = ("flip", "tip", "topple", "overturn", "roll over", "rolls over", "rolled over", "keel over", "on its side",
              "onto its side", "on to its side", "on its roof", "on their sides", "onto their sides", "on their roofs")
_VOLC_SHUTTER =("shutter", "roller shutter", "grille", "grate", "shop door", "door", "security gate", "metal blind",
                 "gate")
_VOLC_BUCKLE = ("buckle", "bend", "bent", "warp", "twist", "crumple", "bulge", "burst", "explode", "blow out",
                "blows out", "blew out", "blown out", "break", "broke", "tear", "tore", "torn", "rip", "fly", "flies",
                "flew", "cave", "pop", "snap", "fold", "blast")
_VOLC_ENGULF = ("engulf", "surround", "swallow", "envelop", "encircle", "consume", "devour", "bury", "buried",
                "swamp", "submerge", "close around", "closes around", "closed around", "flow around", "flows around",
                "flowed around", "wrap", "inundate", "overrun", "overwhelm", "overtake", "drown", "smother",
                "gulp", "eat")
_VOLC_PUSH = ("push", "shove", "drag", "carry", "carried", "sweep", "swept", "bulldoze", "plow", "plough", "force",
              "drive", "drove", "nudge", "heave", "slide", "slid", "roll", "propel", "ram", "move", "shunt",
              "bear", "bore")
_VOLC_WALL = ("wall", "garden wall", "stone wall", "brick wall", "boundary wall", "masonry", "brick",
              "retaining wall", "stonework")   # 13 Eki
_VOLC_TOPPLE = ("topple", "collapse", "crumble", "knock down", "knocks down", "knocked down", "flatten",
                "bulldoze", "burst", "break", "broke", "smash", "crush", "give way", "gives way", "gave way", "cave",
                "tumble", "fall", "fell", "burst through", "bursts through", "tear down", "tears down",
                "tore down", "push over", "pushes over", "pushed over", "breach", "overrun", "swallow",
                # 13 Eki (yeni lav L1): sadece kabulü genişletir
                "cave in", "caves in", "caved in", "uproot", "buckle", "sweep", "swept", "sweep away", "engulf", "bury", "buried", "shatter", "split", "crack", "pour over", "pours over",
                "poured over", "spill over", "spills over", "spilled over", "flow over", "flows over", "flowed over",
                # 13 Eki (2), yavaş lav L1: sadece kabulü genişletir
                "grind", "crawl over", "crawls over", "crawled over", "crawl across", "crawls across",
                "crawled across", "creep over", "creeps over", "crept over", "shove over", "shoves over",
                "shoved over", "push over", "bulge")
_VOLC_FENCE = ("fence", "fencing", "picket", "palisade", "railing", "gate", "hedge", "paling")
# 13 Eki (lav L2): kulübe/baraka
_VOLC_SHED = ("shed", "woodshed", "toolshed", "hut", "shack", "outbuilding", "outhouse", "barn", "lean-to",
              "storeroom", "storehouse", "garage", "cabin", "kiosk", "coop", "stable")
_VOLC_IGNITE = ("ignite", "catch fire", "catches fire", "caught fire", "catching fire", "burst into flames",
                "bursts into flames", "burst into flame", "bursts into flame", "go up in flames", "goes up in flames",
                "went up in flames", "set alight", "sets alight", "set ablaze", "sets ablaze", "set on fire",
                "sets on fire", "set fire", "sets fire", "ablaze", "alight", "on fire", "in flames", "aflame",
                "flare", "burn", "combust", "kindle", "torch", "blaze", "flame", "fire", "smolder", "smoulder",
                "inferno", "erupt in flames", "erupts in flames", "erupted in flames")   # 13 Eki
_VOLC_HOUSE = ("house", "home", "cottage", "building", "villa", "dwelling", "wall", "corner",
               "townhouse", "farmhouse", "residence")   # 13 Eki ("facade" bilerek yok: dükkân cephesi M3 ayrı kalsın)
# 13 Eki (lav M4; 13 Eki 4: bombalar T6): kat
_VOLC_FLOOR = ("floor", "storey", "story", "ground floor", "first floor", "lower floor", "level")
# Çökme (13 Eki, lav L3/M2 ve kül bulutu Q1). Çıplak "fall/fell/drop/crash/snap/break" bilerek yok: "ash keeps falling
# over the houses" gibi atmosfer cümlesi ev + düşme ile Q1'den geçmesin (önceki listede vardı, sadece eski M2'de).
# "burst/shatter" da yok: M1/M4'ün "flames bursting" cümlesi M2'den geçmesin (havuz içi ayırt edicilik testi).
# 13 Eki eklemelerinde de marina Z6 kelimeleri (wreck, demolish, splinter, tear/blow apart) bilerek yok
_VOLC_COLLAPSE = ("collapse", "cave", "cave in", "caves in", "caved in", "give way", "gives way", "gave way", "sag",
                  "bulge",   # 13 Eki (2), L3
                  "buckle", "crumble", "come down", "comes down", "came down", "fold", "tumble", "implode", "topple",
                  "crack", "split", "disintegrate", "slump", "crush", "flatten",
                  "crash down", "crashes down", "crashed down", "fall in", "falls in", "fell in",
                  "break apart", "breaks apart", "broke apart", "burst open", "bursts open")
_VOLC_POLE = ("utility pole", "power pole", "telephone pole", "electricity pole", "telegraph pole", "pole", "pylon",
              "lamppost", "lamp post", "streetlight", "street light", "light pole", "mast")
_VOLC_SPARK = ("spark", "arc", "flash", "cinder", "fireball", "ember", "electric arc", "glow")
_VOLC_CRUSH = ("crush", "smash", "shatter", "burst", "break", "broke", "cave", "flatten",
               "destroy", "swallow", "engulf", "bulldoze", "plow", "plough", "burst through",
               "bursts through", "tear through", "tears through", "tore through", "punch through", "punches through",
               "crash through", "crashes through", "crashed through", "blow out", "blows out", "blew out", "pour through",
               "pours through", "poured through", "flood", "fill",
               # 13 Eki (lav L2/M1): sadece kabulü genişletir
               "crumple", "topple", "collapse", "cave", "snap", "buckle", "sweep",
               "swept", "carry", "carried", "bury", "buried", "consume", "devour", "pour into", "pours into",
               "poured into", "break through", "breaks through", "broke through", "surge through", "surges through",
               "surged through", "flow through", "flows through", "flowed through", "pour in", "pours in",
               "poured in")
_VOLC_CLOUD = ("cloud", "pyroclastic", "ash cloud", "ash flow", "surge", "flow", "avalanche", "wall of ash",
               "ash wall", "billow", "plume", "cloud front", "debris cloud", "grey mass", "gray mass", "ash", "dust",
               "mass", "torrent")
# 13 Eki (kül bulutu P1): balkonlar
_VOLC_BALCONY = ("balcony", "veranda", "loggia", "railing", "balustrade")
# 13 Eki (kül bulutu Q3): baca
_VOLC_CHIMNEY = ("chimney", "chimney stack", "chimneystack", "smokestack", "flue", "chimney pot")
# 13 Eki (4): lav nehri çıktı; lava özel listeler (_LAVA_FAST, _LAVA_IMPACT, _LAVA_PEOPLE_FADE, _VOLC_HEAT, _VOLC_DOOR,
# _VOLC_LAVA) silindi, içerikleri EVENT_BEATS üstündeki ARŞİV notunda.
# 13 Eki (3), Bahadır kararı: volkan Kie prompt'u (hikâye + stil eki) en fazla 175 kelime
VOLC_MAX_PROMPT_WORDS = 175
# 29 Eki (2), Bahadır: sadece meteor 205 kelime (29 Eki (3); önce 195, 202) ve 11 kısıt (tek meteor / beyaz su / kalıcı hasar cümlesi ve kamera
# kuyruğu stil ekini uzattı). Diğer olaylar 175 / 8 / 1400.
PROMPT_WORDS_BY_EVENT = {"Meteor slams into the sea off the coast": 205,   # 29 Eki (3), Bahadır: 195 -> 202 -> 205
                         # 3 Kas, Bahadır (sel su cümleleri, seçim c): 185. 4 Kas (A6) 215 PASİF (6 Kas kilit:
                         # FLOOD_4KAS_PASSIVE_LIMITS)
                         "Flash flooding in city streets": 185,
                         # 4 Kas (2), Bahadır kararı: Özgürlük Anıtı 205 (kilit cümle 32 kelime; 175'e hiçbir
                         # kombinasyon sığmıyordu), kısa ortam metniyle
                         LIBERTY: 205,
                         # 11 Kas 2026, Bahadır (A7): kül bulutu açılış E (37 kelime) + kadraj K_V + P8/Q8 kod yedeği
                         # 175'e sığmıyordu (en kötü 205). Sadece kül bulutu; diğer tavanlar aynen
                         PYROCLASTIC: 205,
                         # 11 Kas 2026 (2), Bahadır (8): yeni kadrajlar (K_O3, K_H3, K_B3, K_R1-3 sabitlik eki) ve birebir
                         # insan cümleleri 175'e sığmıyordu. Olay bazında, rotasyondaki tüm kombinasyonların ölçülen en
                         # büyüğü (scripts/frame_budget.py ile aynı döngü). Karaya vurur (166) ve diğer olaylar aynen
                         WILDFIRE: 194, HELICOPTER: 182, VOLCANIC_BOMBS: 182, VILLAGE: 179, TIDAL: 188}
# 11 Kas 2026 (3), Bahadır (5): devam cümlesi (2a) + hareket cümlesi (2b) ~34 kelime ekledi. Aşan olayın tavanı en fazla
# 205; karaya vurur ölçülen en büyük 198. Hâlâ sığmayan kombinasyonlar bütçe dışlamasıyla kapalı (BUDGET_PAIRS_11KAS_3)
PROMPT_WORDS_BY_EVENT.update({WILDFIRE: 205, HELICOPTER: 205, LANDFALL: 198, VOLCANIC_BOMBS: 205, VILLAGE: 205,
                              FIRE_TORNADO: 205, TIDAL: 205})
# 11 Kas (4), Bahadır (2): ateş hortumu, kül bulutu, dev dalga 215 / 1400; diğerleri aynen
PROMPT_WORDS_BY_EVENT.update({FIRE_TORNADO: 215, PYROCLASTIC: 215, TIDAL: 215})
# 12 Kas 2026, Bahadır (3): dev dalga K_R1/K_R2/K_R4 tehlikenin boyutu parçası (~16 kelime) 215'e sığmıyordu; sadece
# dev dalga 230 kelime (karakter 1400 aynen). Diğer tavanlar aynen
PROMPT_WORDS_BY_EVENT.update({TIDAL: 230})
CONSTRAINTS_BY_EVENT = {"Meteor slams into the sea off the coast": 11}
PROMPT_CHARS_BY_EVENT: dict[str, int] = {}


def max_prompt_words(event: str) -> int:
    if event == MARINA_TORNADO:   # 2 Ara (madde 2): marina v2 (kamera noktası + Setting satırı) 190; v1 175 aynen
        import core.marina_axes as ma
        if ma.MARINA_SURUM == "v2":
            return ma.MAX_WORDS
    return PROMPT_WORDS_BY_EVENT.get(event, VOLC_MAX_PROMPT_WORDS)


def max_constraints(event: str) -> int:
    return CONSTRAINTS_BY_EVENT.get(event, 8)


def max_prompt_chars(event: str) -> int:
    return PROMPT_CHARS_BY_EVENT.get(event, MAX_PROMPT_CHARS)
# 13 Eki (4) yeni volkan maddeleri: çan kulesi (U5), oluklu sac çatı (P6), yol/krater (T5)
_VOLC_TOWER = ("bell tower", "belfry", "church tower", "clock tower", "steeple", "campanile", "spire", "tower")
_VOLC_METAL_ROOF = ("corrugated", "sheet metal", "metal sheet", "tin roof", "metal roof", "roofing sheet", "roof")
_VOLC_ROAD = ("road", "street", "asphalt", "pavement", "tarmac", "cobble", "cobblestone", "roadway")
_VOLC_CRATER = ("crater", "hole", "pit", "blast", "explode", "shatter", "crack", "burst", "split open", "splits open",
                "rip open", "rips open", "tear open", "tears open", "erupt", "heave", "buckle", "gouge")
_VOLC_TREE = ("tree", "trunk", "branch", "limb", "bough", "pine", "palm", "oak", "olive", "cypress", "elm", "maple",
              "frond",   # 13 Eki (4), P4
              "sapling", "twig", "log")
_VOLC_SNAP = ("snap", "break", "broke", "split", "crack", "shear", "topple", "fall", "fell", "flatten",
              "uproot", "tear", "tore", "torn", "rip", "bend", "bent", "collapse", "crash", "shatter", "fly", "flies",
              "flew", "hurl", "fling", "flung", "whirl", "blow", "blew", "blown", "go down", "goes down", "went down",
              "snap off", "snaps off", "snapped off",
              "knock down", "knocks down", "knocked down", "crash", "uproot", "sweep", "swept")   # 13 Eki
# Volkan bombaları (Bahadır): taşlar tek tek ve büyük görünmeli; genel/küçük anlatım (barrage, shower of rocks,
# pebbles...) kapıdan geçmez (VOLC_SINGLE_ROCK_FORBIDDEN)
_VOLC_SMALL_ROCKS = ("barrage", "volley", "hail of", "shower of rocks", "shower of stones", "shower of debris",
                     "rain of", "swarm", "pebble", "gravel", "grit", "small stone", "small rock", "tiny rock",
                     "tiny stone", "lapilli", "spray of rocks", "spray of stones", "hail")
# ❄️ Çığ (13 Eki, Bahadır): yeni _AVA_* listeleri (volkan derslerinden: nesne + fiil aranır; tek kelime eşleşmesi gevşek,
# anlam sıkı). "wall" tek başına duvar nesnesi değil ("snow wall" çığın kendisi): duvar grupları niteli ("stone wall").
# Marina Z6 kelimeleri (wreck, demolish, splinter, tear/blow apart...) bilerek yok.
_AVA_TREE = ("tree", "pine", "fir", "spruce", "larch", "conifer", "trunk")
_AVA_CHALET = ("chalet", "house", "home", "cabin", "cottage", "hut", "lodge", "building")
_AVA_SHED = ("shed", "woodshed", "hut", "shack", "outbuilding", "cabin", "storehouse", "barn", "annex", "lean-to",
             "extension", "wing")
_AVA_CABIN = ("cabin", "hut", "chalet", "house", "cottage", "lodge", "shed", "home")
_AVA_BARN = ("barn", "stable", "hayloft", "shed")
_AVA_HAY = ("hay", "straw", "bale")
_AVA_ROOF = ("roof", "rooftop", "roof deck", "roofing", "rafter", "shingle", "eave")
_AVA_STONEWALL = ("stone wall", "garden wall", "brick wall", "dry-stone wall", "retaining wall", "boundary wall",
                  "low wall", "field wall", "stonework", "masonry", "stones", "boulder", "rocks")
_AVA_FARMHOUSE = ("farmhouse", "farm house", "stone house", "stone wall", "farm", "stone cottage")
_AVA_STONEHOUSE = ("stone house", "house", "farmhouse", "cottage", "building", "home")
_AVA_FENCE = ("fence", "fencing", "fence post", "post", "railing", "barrier", "snow barrier", "safety fence", "rail",
              "balustrade", "handrail", "netting", "net", "snow fence")
_AVA_BALCONY = ("balcony", "veranda", "loggia")
_AVA_HOUSES = ("house", "chalet", "home", "cottage", "building", "cabin")
_AVA_TOWER = ("bell tower", "belfry", "church tower", "steeple", "spire", "campanile", "tower")
# 14 Eki (3): teleferik maddesi kalmadı; liste havuz kontrolünde (istasyon terası dışlaması) kullanılıyor
_AVA_LIFT = ("ski-lift", "ski lift", "chairlift", "chair lift", "lift tower", "lift pylon", "gondola", "cable",
             "pylon", "tower", "lift station", "station")
_AVA_LOGS = ("log", "firewood", "woodpile", "wood pile", "timber", "plank", "board", "trunk")
_AVA_WATERTOWER = ("water tower", "water tank", "tank", "tower", "cistern")
# 14 Eki, Bahadır (ilk test dersi): zayıf maddeler büyük ve koyu ahşap/taş nesneyle değişti. Yeni terimler: ahşap
# cephe (B5, D1), taş ahır (A4), kütük yığını (C6), kulübe (D4). "wall" tek başına yine yok ("snow wall").
_AVA_FACADE = ("front wall", "facade", "façade", "front", "side wall", "timber wall", "wooden wall", "outer wall",
               "beam", "timber", "plank", "board")
_AVA_STONEBARN = ("barn", "stable", "stone", "stones", "masonry", "stonework", "boulder", "rocks")
_AVA_LOGPILE = ("log", "timber", "woodpile", "wood pile", "log pile", "firewood", "trunk", "lumber")
_AVA_LODGE_TARGET = ("lodge", "building", "hotel", "chalet")
_AVA_HUT = ("ski-rental", "rental", "cabin", "hut", "shack", "shed", "kiosk", "booth",
            "storage", "ski-storage", "snack", "snack bar", "cafe", "café")   # 14 Eki (3): C1, C4
_AVA_FLY = ("fly", "flies", "flew", "flying", "scatter", "spray", "explode", "spill", "hurl", "fling", "flung",
            "launch", "shoot", "shot")
# 14 Eki (2), Bahadır: A4 false reject ("crashes into a sturdy stone barn, sending its dark stones ricocheting").
# Temas fiilleri: nesne (taş ahır) ayrıca aranır, fiil tek başına yetmez.
_AVA_IMPACT = ("crash", "collide", "slam", "hit", "ram", "smash", "strike", "struck", "plow", "plough", "ricochet",
               "send", "sent", "scatter", "burst", "explode")
# 14 Eki (3), Bahadır: zayıf madde temizliğinin yeni nesneleri. "wall" tek başına yine yok ("snow wall").
_AVA_STONECHALET = ("stone chalet", "stone house", "chalet", "house", "gable", "gable wall", "stone wall", "stonework",
                    "masonry", "stones")
_AVA_STAIRS = ("staircase", "stairs", "stairway", "steps", "stair")
_AVA_PORCH = ("porch", "entrance", "entryway", "doorway", "veranda", "portico", "canopy", "front")
_AVA_DECK = ("deck", "decking", "terrace", "platform", "boardwalk")
_AVA_STONEBUILDING = ("stone building", "service building", "building", "stone", "stones", "masonry", "stonework",
                      "outbuilding", "block")
_AVA_BARNDOOR = ("barn door", "barn", "door", "gate", "farmhouse", "stable")
_AVA_FLATTEN = ("flatten", "level", "mow down", "mows down", "mowed down", "knock down", "knocks down", "knocked down",
                "snap", "break", "broke", "topple", "uproot", "bend", "bent", "crush", "sweep", "swept", "tear", "tore",
                "torn", "rip", "whip", "swallow", "engulf", "bury", "buried", "fell", "lay flat", "lays flat",
                "laid flat", "push over", "pushes over", "pushed over")
_AVA_HURL = ("hurl", "fling", "flung", "throw", "threw", "thrown", "toss", "carry", "carried", "sweep", "swept", "drive",
             "drove", "send", "sent", "scatter", "launch", "propel", "shove", "push", "ram", "smash", "slam", "crash",
             "spear", "batter", "pile")
_AVA_RIP = ("rip", "tear", "tore", "torn", "wrench", "strip", "peel", "lift", "blow off", "blows off", "blew off",
            "blown off", "break loose", "breaks loose", "broke loose", "break away", "breaks away", "broke away", "shear",
            "pull", "yank", "snap off", "snaps off", "snapped off", "pry", "knock off", "knocks off", "knocked off",
            "smash", "scatter")
_AVA_SWEEP = ("sweep", "swept", "carry", "carried", "push", "shove", "drag", "slide", "slid", "bulldoze", "knock",
              "toss", "hurl", "fling", "flung", "roll", "tumble", "lift", "shift", "rip", "tear", "tore", "torn",
              "wrench", "dislodge", "pluck", "throw", "threw", "thrown", "move")
_AVA_COLLAPSE = ("collapse", "cave in", "caves in", "caved in", "give way", "gives way", "gave way", "crumble",
                 "topple", "burst", "shatter", "split", "crack", "break apart", "breaks apart", "broke apart",
                 "fall apart", "falls apart", "fell apart", "cave", "implode", "buckle", "fold", "smash", "crush",
                 "flatten", "disintegrate", "break up", "breaks up", "broke up", "break", "broke", "tumble")
_AVA_BLOWOUT = ("blow out", "blows out", "blew out", "blown out", "blow", "blew", "blown", "burst", "shatter",
                "explode", "smash", "break", "broke", "implode", "cave in", "caves in", "pop", "crack", "blast")
_AVA_TOPPLE = ("topple", "knock over", "knocks over", "knocked over", "knock down", "knocks down", "knocked down",
               "fall", "fell", "crash", "collapse", "tip", "keel over", "keels over", "keeled over", "bring down",
               "brings down", "brought down", "go down", "goes down", "went down", "flatten", "snap", "break", "broke",
               "tumble", "shove over", "shoves over", "shoved over", "push over", "pushes over", "pushed over", "mow down",
               "mows down", "mowed down", "buckle",
               "knock")   # "knocks a bell tower across the street" (ayrık, B3)
_AVA_SHATTER = ("shatter", "smash", "burst", "explode", "break", "broke", "blow out", "blows out", "blew out",
                "blown out", "implode", "crack", "cave in", "caves in", "crush", "blast")
_AVA_LIFT_UP = ("lift", "toss", "fling", "flung", "hurl", "throw", "threw", "thrown", "rip", "tear", "tore", "torn",
                "peel", "blow off", "blows off", "blew off", "flip", "heave", "sweep", "swept", "carry", "carried",
                "launch", "strip", "wrench")
# Çığ yasak kelimeleri (13 Eki, Bahadır): araç ve insan kurtarma yok, çığın kendisi ana aktör; yazı yok. Yavaşlatıcı
# kelimeler de yasak (toz çığı saatte 100+ km). "calmly/gradually/softly/peacefully" Bahadır'ın örneklerine eklendi.
_AVA_BANNED = ("rescue", "helicopter", "skier", "snowmobile", "vehicle", "truck", "car", "cargo", "tugboat", "ship",
               "boat", "siren", "text", "sign", "logo")
_AVA_SLOW = ("slowly", "gently", "calm", "calmly", "gradually", "softly", "peacefully")
# 🏚️ Deprem (14 Eki, Bahadır): _EQ_* listeleri. Nesne + fiil aranır. "wall" tek başına yok ("wall of dust" tozun
# kendisi). Yasak: ölü/yaralı/gömülme/kurtarma, araç ve gemi, ülke/şehir adı, yavaşlatıcılar.
# 14 Eki (2), Bahadır: 11:19 testinde eski sokak 3 denemede de "seçilen olay görünmüyor" kapısına takıldı; GPT'nin doğru
# ama serbest cümleleri reddedildi (simülasyon cümleleri madde metnine yakın yazılmıştı). Deprem kapısı anlam bazlı:
# her maddede NESNE (toz, kat, cephe, ev, moloz...) + EYLEM (çöker, akar, ilerler...) grupları; eş anlamlılar geniş.
# Gruplar maddeleri birbirinden ayıracak şekilde seçildi (yanlış pozitif testi: tests/test_earthquake.py).
_EQ_FALLV = ("collapse", "crumble", "cave", "cave in", "caves in", "caved in", "fall", "fell", "fallen", "topple",
             "tumble", "succumb", "fold", "give way", "gives way", "gave way", "come down", "comes down", "came down",
             "coming down", "pancake", "crash", "slam", "drop", "plunge", "implode", "buckle", "disintegrate", "crush",
             "flatten", "level", "reduce", "sink", "sank", "sag", "break apart", "breaks apart", "broke apart",
             "fall apart", "falls apart", "fell apart", "go down", "goes down", "went down", "smash", "crumple",
             "shatter", "rubble", "stack", "squash")
_EQ_MOVE = ("pour", "rush", "surge", "roll", "race", "sweep", "swept", "advance", "speed", "sped", "run", "ran", "flood",
            "cascade", "billow", "spread", "stream", "fill", "engulf", "swallow", "charge", "spill", "flow", "travel",
            "barrel", "tear through", "tears through", "tore through", "blast", "boil", "gush", "sweep through")
_EQ_DUST = ("dust", "dust cloud", "cloud", "smoke", "plume", "haze")
_EQ_UPPER = ("upper", "top", "higher", "high", "lower", "beneath", "underneath", "below them", "on top of")
_EQ_FLOORS = ("floor", "storey", "story", "level", "upper floors")
# "face" tek başına "facing" ile karışır (Q2 "facing blocks" P2 sanılıyordu)
_EQ_FRONT = ("front wall", "facade", "façade", "front", "face of", "outer wall", "exterior wall", "exterior")
_EQ_PEEL = ("peel", "tear", "tore", "torn", "rip", "strip", "shear", "slide", "slid", "come away", "comes away",
            "came away", "break away", "breaks away", "broke away", "break off", "breaks off", "broke off", "split off",
            "detach", "fall away", "falls away", "fell away", "drop away", "tear loose", "tears loose", "tore loose",
            "come loose", "comes loose", "came loose", "break loose", "breaks loose", "broke loose", "shed", "slough")
_EQ_NEXTDOOR = ("next door", "next-door", "neighbouring", "neighboring", "neighbor", "neighbour", "adjacent",
                "next to it", "alongside", "beside it", "nearby")
_EQ_OTHER = ("second", "another", "across", "opposite", "other", "far side")
_EQ_LEAN = ("lean", "tilt", "sway", "list", "keel", "tip", "tip over", "topple", "buckle", "sag", "bend", "bent", "slump",
            "slant", "pitch")
_EQ_BUILDING = ("building", "block", "apartment", "apartments", "tower", "high-rise", "mid-rise", "flats", "structure")
# "piece" yok: "in one piece" cepheyi (P2) beton parçası (P4) sandırıyordu
_EQ_SLAB = ("slab", "concrete", "chunk", "section", "panel")
_EQ_ROAD = ("road", "street", "asphalt", "pavement", "roadway", "tarmac", "lane", "alley")
_EQ_IMPACT = ("slam", "crash", "smash", "break", "broke", "crack", "split", "shatter", "hit", "punch", "gouge", "land",
              "fall", "fell", "drop", "plunge", "strike", "struck", "smack", "pierce", "tear", "rip", "crater")
_EQ_HOUSES = ("house", "home", "cottage", "dwelling", "townhouse", "bungalow")
_EQ_WALLS = ("stone wall", "walls", "masonry", "brickwork", "stonework", "brick wall")
_EQ_ROOF = ("roof", "rooftop", "tiles", "rafters")
_EQ_CHIMNEY = ("chimney", "chimneys", "chimney stack")   # 30 Eki: T3 baca
_EQ_RUBBLE = ("rubble", "debris", "stones", "masonry", "bricks", "heap", "pile", "ruins")
_EQ_SPREAD = ("slide", "slid", "spill", "pour", "spread", "tumble", "scatter", "fan out", "fans out", "fanned out", "flow",
              "roll", "surge", "sweep", "swept", "slump", "stream", "cascade", "shift")
_EQ_CORNER = ("corner", "junction", "intersection", "crossroads", "end of the row", "end house")
_EQ_NEXTONE = ("next", "neighbouring", "neighboring", "adjacent", "another house", "following", "neighbour house",
               "one more house")
# 18 Eki (2): T7 yana çöker (T1 "sıradaki ev çöker, toz büyür" cümlesinden ayırır)
_EQ_SIDEWAYS = ("sideways", "on its side", "onto its side", "keels over", "keel over", "tips over", "tip over",
                "topples over", "topple over", "falls sideways", "leans over")
_EQ_CHAIN = ("house after house", "each house", "every house", "one after another", "one by one", "house by house",
             "building after building", "in turn", "domino", "one house after another", "each of the houses",
             # 17 Eki (yumuşak kapı düzeltmesi): 2i kuru deneme yanlış reddi ("collapse sequentially")
             "sequentially", "in sequence", "in succession", "one by one down the street")
_EQ_PROGRESS = ("down the street", "along the street", "along the row", "toward us", "towards us", "our way", "closer",
                "nearer", "advance", "progress", "race", "speed", "sped", "run", "ran", "sweep", "swept", "rush",
                "spread", "move", "march", "roll", "travel", "chase", "accelerate", "charge", "near us")
_EQ_BANNED = ("dead", "death", "bodies", "body", "victim", "injured", "injury", "blood", "trapped", "buried", "burial",
              "rescue", "rescuer", "casualty", "corpse", "killed",
              "vehicle", "truck", "car", "trailer", "ship", "boat", "cargo", "tugboat", "siren", "text", "sign", "logo",
              # ülke ve şehir adları (Bahadır: ülke adı yok)
              "turkey", "türkiye", "turkish", "syria", "syrian", "japan", "japanese", "italy", "italian", "greece",
              "greek", "iran", "iranian", "nepal", "mexico", "mexican", "chile", "haiti", "china", "chinese", "india",
              "indian", "pakistan", "afghanistan", "morocco", "ecuador", "peru", "indonesia", "philippines", "istanbul",
              "ankara", "izmir", "antakya", "hatay", "tokyo", "kobe", "rome", "athens", "tehran", "kathmandu")
_EQ_SLOW = ("slowly", "gently", "calm", "calmly", "gradually", "softly", "peacefully")
_FIRE_BURST = ("burst", "shatter", "crack", "explode", "split", "pop", "fly", "flies", "flew", "break",
               "broke")

# 17 Eki (Parti 1, madde 1 kuralı): kod yedeğinin 175 kelimeye sığmadığı çiftler hariç (beat silinmez). Ölçüm:
# tests/test_story_fallback.py (FALLBACK_GAPS_EXCLUDED).
# 18 Eki: kısa metinler ve kısa stil eki (96 kelime) ile sığmayan çift kalmadı (17 Eki: bombalar 7, şok dalgası 1)
# ☄️ Meteor (29 Eki (2), Bahadır): tek meteor, tek çarpma; sonuç zinciri şok dalgası + beyaz buhar, ardından alçak,
# geniş, BEYAZ, köpüklü taşkın. Nesne koruma kapısı (METEOR_OBJECT_GATES): GPT'nin 4-9s / 9-15s cümlesi seçilen
# maddenin İKİ ana nesnesini de taşır ("furniture scatters" gibi genelleme reddedilir). Gruplar beat terimleriyle aynı.
_MET_PALM = ("palm", "palm tree")
_MET_ROOFTILE = ("roof", "rooftop", "tile", "roof tile")
_MET_STEAM = ("steam", "spray")
_MET_CAR = ("car", "vehicle")
_MET_SUNBED = ("sunbed", "sun lounger")
_MET_POOL = ("pool", "terrace")
_MET_FLOOD = ("flood",)
_MET_PROMENADE = ("promenade", "kiosk")
_MET_SURGE = ("surge", "flood")
_MET_GARDEN = ("garden",)
_MET_WALL = ("wall",)
_MET_SURF = ("seawall", "surf")
_MET_BAR = ("bar", "beach bar", "lounger")
# 29 Eki (3), Bahadır: W2, W3, X1, X3 yeni metin; nesneler W2 buhar/sprey + araç, W3 şezlong + havuz/teras, X1 taşkın +
# promenat/büfe, X3 bahçe + duvar
METEOR_OBJECT_GATES = {"W1": (_MET_PALM, _MET_ROOFTILE), "W2": (_MET_STEAM, _MET_CAR),
                       "W3": (_MET_SUNBED, _MET_POOL), "X1": (_MET_FLOOD, _MET_PROMENADE),
                       "X2": (_MET_SURGE, _MET_CAR), "X3": (_MET_GARDEN, _MET_WALL), "X4": (_MET_SURF, _MET_BAR),
                       # 6 Kas (2), Bahadır: W5 palmiye + promenat, W6 çatı + plaj barı
                       "W5": (_MET_PALM, _MET_PROMENADE), "W6": (_MET_ROOFTILE, _MET_BAR)}
# Tek meteor (kural 2): GPT'nin insan cümlesi, 4-9s ve 9-15s'te yasak (kod yedeği de aynı denetimden geçer)
METEOR_ONE_BANNED = ("rain", "shower", "fragment", "debris", "ember", "fireball", "meteors", "meteorite", "second",
                     "another", "streak", "chunk", "falling rock")
# Tsunami değil (kural 3): beat lint + GPT ret
METEOR_TSUNAMI_BANNED = ("tsunami", "wall of water", "towering wave", "giant wave", "tidal", "brown", "muddy",
                         "rises up", "rising wall")
# Suyun geçtiği dilimde beyaz su kelimesi zorunlu (kural 3)
METEOR_WATER = ("water", "seawater", "sea", "surge", "flood", "surf", "spray", "wave", "foam")
METEOR_WHITE = ("white", "foaming", "steaming")
# Kalıcı hasar (kural 4): her W/X maddesinde ve GPT'nin 4-9s / 9-15s cümlesinde en az biri (çekimleriyle)
METEOR_DAMAGE = ("snap", "rip", "tear", "tore", "torn", "flip", "smash", "shove", "knock over", "knocks over",
                 "knocked over", "knocking over", "crush", "topple", "break", "broke", "broken",
                 "blasts")   # 6 Kas (2): W5 "blasts ... flat" (fiil; "the blast" ismi sayılmaz)
# Ek kural (29 Eki, Bahadır): sakin/atmosferik beat yok. Bu fiiller hiçbir meteor beat'inde (lint) ve GPT'nin yazdığı
# dilimlerde (EVENT_BANNED_WORDS) geçmez. Çekimleri find_terms ile eşleşir (billows, drifting, stood, staring...)
METEOR_STATIC = ("billow", "drift", "rolls slowly", "roll slowly", "rolling slowly", "rolled slowly", "watch", "stare",
                 "stand", "stood", "calm", "calmly", "gentle", "gently", "slowly", "gradually", "softly", "peacefully",
                 "linger", "gaze", "hover")
# Ek kural (29 Eki): her beat'te ekranda büyük temas (ev, araç, insan, ağaç). Lint her meteor beat'inde birini arar
METEOR_CONTACT = ("house", "home", "villa", "roof", "building", "garden", "terrace", "car", "vehicle", "people",
                  "person", "resident", "palm", "tree",
                  "beach bar", "kiosk")   # 29 Eki (2): plaj barı yapı (X4); 29 Eki (3): plaj büfesi (X1)
_VOLC_BOMBS_GAPS = set()
_VOLC_ERUPTION_GAPS = set()
EVENT_BEATS = {
    FLOOD: {
        "slice_2": {
            "V1": {"text": "the {vehicle} is caught by the current, turns sideways and is dragged down the street",
                   "terms": [("sideways", "sideway", "broadside", "side-on", "side on") + _SPIN, _DRAG]},
            "V2": {"text": "the {vehicle} is swept into another parked car and both are shoved along",
                   "terms": [_HIT, ("another", "second", "other", "next", "parked") ]},
            "V3": {"text": "the {vehicle} is lifted off its wheels and spun around",
                   "terms": [_LIFT, _SPIN]},
            "V4": {"text": "the {vehicle} is pushed onto the sidewalk and slams into a lamppost",
                   "terms": [("sidewalk", "pavement", "curb", "kerb", "footpath"), _POLE]},
            "V5": {"text": "the {vehicle} tips over onto its side in the current",
                   "terms": [("tip", "topple", "overturn", "flip", "roll over", "rolls over", "rolled over", "capsize",
                              "keel over", "on its side", "onto its side", "on to its side", "on its roof")]},
            # 30 Eki, Bahadır (Aşama B zayıf beat değişimi): V6, V7, V8 metni değişti, kodlar aynı. Önceki V6 "the
            # {vehicle} is carried backwards down the street, bumping parked cars" (farklılık 2), V7 "the {vehicle} is
            # rammed against a building wall" (hasarsız temas), V8 "the {vehicle} and the car behind it are dragged
            # away together, bumper to bumper" (farklılık 2)
            # 30 Eki (2), Bahadır: V6 ikinci metin ("...a parked van and flips it onto its side": araç van seçilirse
            # van içine van)
            "V6": {"text": "the {vehicle} is shoved into the side of a parked city bus and crumples against it",
                   "terms": [_HIT, ("bus", "buses", "city bus"), ("crumple", "crush", "dent", "cave", "buckle",
                                                                  "smash")]},
            "V7": {"text": "the {vehicle} is rammed against a building wall, crumpling its whole front end",
                   "terms": [("wall", "building", "facade", "façade", "house", "shopfront", "storefront"), _HIT,
                             ("crumple", "crush", "dent", "cave", "smash", "buckle", "front end")]},
            "V8": {"text": "the {vehicle} is swept into the front of a corner shop and the brick wall caves in",
                   "terms": [_SHOP + ("corner shop", "wall", "brick wall", "brickwork"), _HIT,
                             ("cave", "cave in", "caves in", "caved in", "collapse", "crumble", "give way", "gives way",
                              "gave way", "burst", "break", "broke", "topple", "fall in", "falls in")]},
            # 3 Kas 2026, Bahadır (sel su kontrolü): su gücüne uygun yeni öğeler, DENEME (TRIAL_BEATS). V9 V6'nın, V10
            # V7'nin yerine (araç kendi kendine ezilmez: "crumples" yok), V11 V8'in yerine (duvar yıkılmaz, kapı patlar)
            "V9": {"text": "the {vehicle} is shoved hard against the side of a parked city bus and pinned there",
                   "terms": [_HIT, ("bus", "buses", "city bus"), ("pin", "pinned", "trap", "wedge", "stuck", "held",
                                                                  "jam")]},
            "V10": {"text": "the {vehicle} is rammed against a building front and pinned there by the current",
                    "terms": [("wall", "building", "facade", "façade", "house", "shopfront", "storefront", "front"),
                              _HIT, ("pin", "pinned", "trap", "wedge", "stuck", "held", "jam")]},
            # 6 Kas (kilit): 3249de8 metni. 4 Kas (3) metni PASİF: FLOOD_4KAS_PASSIVE_TEXTS
            "V11": {"text": "the {vehicle} is swept into a corner shop and its doors burst open as water pours inside",
                    "terms": [_SHOP + ("corner shop",), ("door", "doors", "doorway", "entrance"),
                              ("burst", "break", "broke", "smash", "pour", "flood", "rush", "gush")]},
            "V12": {"text": "the {vehicle} floats free and is carried fast down the middle of the street",
                    "terms": [("float", "drift", "bob", "adrift", "buoyant"), _DRAG]},
        },
        "slice_3": {
            "D2": {"text": "a lamppost topples into the current",
                   "terms": [_POLE, ("topple", "fall", "fell", "collapse", "crash", "snap", "tip", "keel over",
                                     "go down", "goes down", "went down", "bend", "buckle", "give way", "gives way")]},
            "D3": {"text": "a street tree is uprooted and carried along",
                   "terms": [("tree", "trees"), ("uproot", "rip", "tear", "tore", "torn", "topple", "fall", "fell",
                                                 "wrench", "pull", "snap", "carry", "carried", "sweep", "swept")]},
            "D4": {"text": "a dumpster tumbles down the street and smashes into a parked car",
                   "terms": [("dumpster", "skip", "trash bin", "rubbish bin", "garbage bin", "waste container",
                              "garbage container", "trash container", "container", "bin"),
                             ("tumble", "roll", "smash", "slam", "crash", "barrel", "bounce", "hurtle", "careen",
                              "ram")]},
            "D5": {"text": "a city bus is shoved sideways by the current",
                   "terms": [("bus", "buses"), ("shove", "push", "sideways", "sweep", "swept", "drag", "slide", "slid",
                                                "tilt", "lurch", "skid", "swing", "swung", "turn")]},
            "D8": {"text": "a car is lifted off the road and spins away downstream",
                   "terms": [_CAR, _LIFT, _SPIN + ("drift", "float away", "downstream")]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "D9": {"text": "the flood bursts through the ground floor of a building across the street",
                   "terms": [("building", "house", "shop", "storefront", "shopfront", "facade", "façade",
                             "ground floor", "doorway", "entrance"), ("burst", "smash", "crash", "pour", "flood",
                             "break", "broke", "sweep", "swept", "surge", "rush", "cave", "give way", "gives way")]},
            # 3 Kas 2026, Bahadır (toplu düzeltme, Aşama 2): D2 (lamba direği) ve D4 (çöp konteyneri) pasif; yerine güçlü,
            # somut, büyük hedefli final. DENEME (TRIAL_BEATS: en fazla %20, art arda gelmez)
            # 3 Kas (sel su kontrolü), Bahadır: D10 kısaldı, anlam aynı (9-15s ikinci dalga ilk kat yüksekliğinde: çöküş
            # artık fiziksel olarak açıklanıyor). Önceki "the current shoves a row of parked cars into the front of a shop
            # and its wall caves in"
            # 6 Kas (kilit): D10, D12, D13, D14, D17, D18 3249de8 metinleri. 4 Kas (A5) "right below the camera" hâlleri
            # PASİF: FLOOD_4KAS_PASSIVE_TEXTS
            "D10": {"text": "the current shoves parked cars into a shopfront and its wall caves in",
                    "terms": [_CAR + ("row", "vehicles"), _SHOP + ("front", "wall", "brick wall"),
                              ("cave", "cave in", "caves in", "caved in", "collapse", "crumble", "give way",
                               "gives way", "burst", "break", "smash", "crush")]},
            # 3 Kas (sel su kontrolü), Bahadır: yeni güçlü finaller, DENEME. D11 eklenmedi ("glass doors": havuz
            # lint'inde ince hedef)
            "D12": {"text": "the current piles a row of parked cars against the front of a shop",
                    "terms": [_CAR + ("row", "vehicles"), _SHOP + ("front",),
                              ("pile", "piled", "stack", "jam", "wedge", "shove", "push", "pin", "heap")]},
            "D13": {"text": "the street becomes a fast brown river and the {vehicle} is carried away toward the "
                            "intersection",
                    "terms": [("river", "torrent", "flood", "current", "water"), _DRAG + ("away",)]},
            "D14": {"text": "the current pushes a parked city bus against a shopfront and floodwater pours in through "
                            "its doors",
                    "terms": [("bus", "buses"), _SHOP + ("front",),
                              ("pour", "flood", "rush", "surge", "burst", "gush", "stream")]},
            "D15": {"text": "the flood bursts open a row of shop shutters and pours into the stores",
                    "terms": [_SHOP + ("shutter", "shutters"), ("burst", "break", "broke", "smash", "rip", "tear",
                                                               "force"),
                              ("pour", "flood", "rush", "surge", "gush", "stream")]},
            "D16": {"text": "the surge tears the ground-floor fronts off the shops across the street",
                    "terms": [_SHOP + ("ground floor", "ground-floor", "front", "fronts"),
                              ("tear", "tore", "torn", "rip", "wrench", "strip", "smash", "burst", "break", "broke")]},
            "D17": {"text": "the surge tips a city bus onto its side and pushes it along the street",
                    "terms": [("bus", "buses"), ("tip", "topple", "overturn", "on its side", "onto its side",
                                                 "keel over", "roll over"), _DRAG]},
            "D18": {"text": "the surge slams the {vehicle} into a building front and the shopfront caves in around it",
                    "terms": [_HIT, _SHOP + ("building", "front", "wall"), ("cave", "cave in", "caves in", "caved in", "collapse", "crumble", "give way",
                               "gives way", "burst", "break", "smash", "crush")]},
        },
        # Aynı videoda tekrar/çelişki (Bahadır onayı, 3 Eki)
        # 17 Eki (temizlik turu): D1, D6, D7 çıktı; (V7,D6) (V6,D1) (V8,D1) çiftleri ve D7'nin görünüm/nokta kısıtı
        # onlarla gitti (önceki: "excluded_views": {"D7": {"gulf_metropolis"}}, "excluded_spots": {"D7": {"High-rise
        # city district"}})
        # 18 Eki (2): D9 binanın zemin katı, V7 bina duvarı (aynı yapı)
        # 30 Eki (3), Bahadır: (V6, D5) şehir otobüsü iki kez
        "excluded_pairs": {("V3", "D8"), ("V4", "D2"), ("V7", "D9"), ("V6", "D5"),
                           ("V8", "D10"), ("V2", "D10"),   # 3 Kas: dükkân duvarı iki kez (V8), park arabaları (V2)
                           # 3 Kas (sel su kontrolü): aynı hedef iki kez. Otobüs (V9), dükkân (V11), bina önü (V10),
                           # kahraman araç iki kez sürüklenir (V12), park arabaları (V2)
                           ("V9", "D5"), ("V9", "D14"), ("V9", "D17"),
                           # 6 Kas (kilit): 3249de8 dışlamaları geri. 4 Kas çift değişiklikleri PASİF:
                           # FLOOD_4KAS_PASSIVE_PAIRS
                           ("V11", "D10"), ("V11", "D12"), ("V11", "D14"), ("V11", "D15"), ("V11", "D16"),
                           ("V11", "D18"), ("V10", "D18"), ("V12", "D13"), ("V2", "D12"),
                           ("V11", "D13")},   # 3 Kas: bütçe 185 (Doğu Asya + açılış D, ortam metni kısaldıktan sonra)
        "excluded_views": {},
        "excluded_spots": {},
    },
    # 4 Eki, Bahadır onayı (havuzlar ve yasak eşleşmeler).
    TIDAL: {
        "slice_2": {
            "T1": {"text": "the {vehicle} is lifted and flung against a storefront",
                   "terms": [_LIFT + _FLING, _SHOP]},
            # 4 Eki, Bahadır: araç havalanmaz, su taşır (eski: "is lifted and carried down the street on top of
            # the surge")
            "T2": {"text": "the {vehicle} is carried down the street by the surge",
                   "terms": [("carry", "carried", "sweep", "swept", "drag", "dragged", "push", "pushed", "wash",
                              "washed"), ("down the street", "along the street", "down the road")]},
            "T3": {"text": "the {vehicle} is slammed into the car parked ahead and both are shoved along",
                   "terms": [_HIT, ("ahead", "in front", "another", "second", "other", "next", "parked")]},
            # 30 Eki, Bahadır (Aşama B): T4 ve T8 metni değişti, kodlar aynı. Önceki T4 "the {vehicle} is spun sideways
            # and dragged along the street" (farklılık 2), T8 "the {vehicle} and the car behind it are dragged away
            # together, bumper to bumper" (farklılık 2)
            "T4": {"text": "the {vehicle} is hurled onto the roof of a parked car, crushing it flat",
                   "terms": [_LIFT + _FLING, _CAR + ("parked",), ("crush", "flatten", "flat", "crumple", "cave",
                                                                  "smash", "dent")]},
            "T5": {"text": "the {vehicle} tips over onto its side in the churning water",
                   "terms": [_TIP]},
            "T6": {"text": "the {vehicle} is pushed onto the sidewalk and slams into a lamppost",
                   "terms": [_CURB, _POLE]},
            # 4 Eki, Bahadır: "thrust" (kuru provada "thrust backward" reddedildi); _DRAG selle ortak, ona eklenmez
            # 11 Kas 2026 (5), Bahadır: T7 ve T8 metni değişti, kodlar aynı (5 Onay testinden 1'i geçti). Önceki T7
            # "the {vehicle} is carried backwards down the street, bumping parked cars", T8 "the {vehicle} is driven
            # into the front of a house and the porch collapses onto it"
            "T7": {"text": "the {vehicle} is swept into a row of parked cars and piles up against them",
                   "terms": [_DRAG + ("thrust", "slam", "ram", "pile", "piles up"),
                             ("row of parked cars", "parked cars", "parked", "row")]},
            # 11 Kas (6), Bahadır: T8 yine değişti, kod aynı. Önceki (11 Kas (5)) "the {vehicle} is rammed into a
            # ground-floor shopfront and the front wall caves in onto it"
            "T8": {"text": "the {vehicle} is swept against a parked city bus and pinned there by the current",
                   "terms": [_DRAG + _HIT + ("pin", "pinned", "trap", "trapped"), ("bus", "buses", "city bus")]},
        },
        "slice_3": {
            "W1": {"text": "a row of parked vehicles is ripped loose one by one and washed away",
                   "terms": [_ROW, _CAR, _RIP_AWAY]},
            "W2": {"text": "a lamppost topples into the surge",
                   "terms": [_POLE, _FALL]},
            "W3": {"text": "a street tree is uprooted and carried along",
                   "terms": [("tree", "trees"), ("uproot", "rip", "tear", "tore", "torn", "topple", "fall", "fell",
                                                 "wrench", "pull", "snap", "carry", "carried", "sweep", "swept",
                                                 "wash")]},
            "W4": {"text": "a roadside kiosk is torn off its base and swept away",
                   "terms": [("kiosk", "booth", "newsstand", "news stand", "snack bar", "hut", "shack"),
                             ("tear", "tore", "torn", "rip", "wrench", "sweep", "swept", "carry", "carried", "wash",
                              "pull", "snap", "break", "broke", "topple", "lift", "uproot")]},
            "W5": {"text": "a city bus is shoved sideways by the surge",
                   "terms": [("bus", "buses"), ("shove", "push", "sideways", "sweep", "swept", "drag", "slide", "slid",
                                                "tilt", "lurch", "skid", "swing", "swung", "turn")]},
            "W6": {"text": "a low wall collapses into the water",
                   "terms": [("wall", "walls"), ("collapse", "crumble", "topple", "fall", "fell", "give way",
                                                 "gives way", "gave way", "burst", "break", "broke", "cave",
                                                 "tumble", "burst apart")]},
            "W8": {"text": "a dumpster tumbles down the street and smashes into a parked car",
                   "terms": [("dumpster", "skip", "trash bin", "rubbish bin", "garbage bin", "waste container",
                              "garbage container", "trash container", "container", "bin"),
                             ("tumble", "roll", "smash", "slam", "crash", "barrel", "bounce", "hurtle", "careen",
                              "ram")]},
            # 3 Kas 2026, Bahadır (Aşama 2): W2 (lamba direği), W6 (alçak duvar), W8 (çöp konteyneri) pasif; yerine
            # güçlü final. DENEME (TRIAL_BEATS)
            "W9": {"text": "the surge rams a floating car through the front of a seafront café and its wall caves in",
                   "terms": [_CAR, ("café", "cafe", "shop", "storefront", "shopfront", "front", "wall"),
                             ("cave", "cave in", "caves in", "caved in", "collapse", "crumble", "give way",
                              "gives way", "burst", "break", "smash", "crush")]},
            # 11 Kas 2026, Bahadır (B3): yapısal finaller birebir (W_A, W_B, W_C). Ana öğe (deneme değil)
            "W10": {"text": "the wave smashes through the front wall of a seafront house and pours inside",
                    "terms": [_HOUSE, ("smash", "burst", "break", "broke", "crash", "tear", "tore", "pour", "cave",
                                       "collapse")]},
            "W11": {"text": "the surge swallows the ground floors of a row of shopfronts and a roof caves in",
                    "terms": [_SHOP + ("ground floor", "ground floors"),
                              ("swallow", "engulf", "submerge", "bury", "flood", "cave", "cave in", "caves in",
                               "caved in", "collapse", "crumble", "give way", "gives way")]},
            "W12": {"text": "the surge tears a wooden beach café off its foundations and smashes it against the "
                            "apartment blocks",
                    "terms": [("café", "cafe", "beach café", "beach cafe", "beach bar", "kiosk", "hut", "shack"),
                              ("tear", "tore", "torn", "rip", "wrench", "sweep", "swept", "carry", "carried", "smash",
                               "slam", "crash", "foundation", "foundations")]},
            # 11 Kas 2026 (5), Bahadır: yeni yapısal final (birebir)
            "W13": {"text": "the surge caves in the front of a seafront restaurant and drags its terrace into the street",
                    "terms": [("restaurant", "café", "cafe", "terrace", "shopfront", "front", "building"),
                              ("cave", "cave in", "caves in", "caved in", "collapse", "crumble", "drag", "tear", "tore",
                               "rip", "smash", "give way", "gives way")]},
        },
        # 11 Kas (6), Bahadır: orta hep araç, final hep yapısal: aktif öğeler arasında dışlama yok ((T8, W11) (T8, W13)
        # kalktı; (T8, W10) zaten yoktu). Kalan çiftlerin hepsi pasif öğe içerir (kayıt, seçimi etkilemez)
        "excluded_pairs": {("T6", "W2"), ("T2", "W1"), ("T8", "W1"), ("T3", "W8"),
                           ("T1", "W9"), ("T8", "W9"), ("T3", "W9")},   # 17 Eki: (T1,W7) W7 ile gitti. 3 Kas: bina önü / araç iki kez
        "excluded_views": {},
        # Kamera seawall'un üstünde duruyor: "alçak duvar çöker" olayı kameranın durduğu duvar gibi çizilir
        "excluded_spots": {"W6": {"Coastal avenue behind a seawall"}},
    },
    # ── Heyelan (TASLAK, 4 Eki, Bahadır hazırlığı; onay bekliyor) ──
    MUDSLIDE: {
        "slice_2": {
            "H1": {"text": "the {vehicle} is shoved sideways by the mud and slams into the car parked beside it",
                   "terms": [_SIDEWAYS, _HIT, _NEIGHBOR]},
            # 22 Eki, Bahadır (heyelan denetimi, zayıf beat'ler): H2, H4, H6, M3, M6; R2, R4, R6, S4; K3, L5, L6 metni
            # değişti, kodlar aynı. Önceki H2: "the {vehicle} is pushed down the street by the mud, bumping parked cars"
            "H2": {"text": "the mud swings the {vehicle} sideways and drags it down the steep street",
                   "terms": [_SIDEWAYS + _SPIN, _DRAG + _DOWNHILL]},
            "H3": {"text": "the {vehicle} is spun around by the mud and dragged downhill",
                   "terms": [_SPIN, _DRAG + _DOWNHILL]},
            # Önceki: "the {vehicle} is buried to its windows and pushed against a house wall"
            "H4": {"text": "the mud shoves the {vehicle} across the street and crushes it against the parked cars on "
                           "the other side",
                   "terms": [_HIT + ("crush",), _NEIGHBOR]},
            "H5": {"text": "the {vehicle} tips over onto its side in the mud",
                   "terms": [_TIP]},
            # Önceki: "the {vehicle} and the car behind it are pushed down the street together, bumper to bumper"
            "H6": {"text": "the mud pushes the {vehicle} nose-first into the front steps of a house lining the street "
                           "and buries its front half",
                   "terms": [_HOUSE + _STEPS, _HIT + _BURY]},
        },
        "slice_3": {
            # 22 Eki: önceki "a garden wall along the street collapses and its stones tumble downhill" (21 Eki: "a
            # low garden wall collapses and its stones tumble down the street"). Açılış B ile seçilmez (opening_axis).
            # 31 Eki (3), Bahadır (zayıf final): M3 ve M4 metni değişti, kodlar aynı. Önceki M3 "the mud shoves the row
            # of parked cars along the curb downhill, one car after another" (sırayla itilen arabalar, kalıcı hasar yok)
            "M3": {"text": "the mud rams a parked minibus into the front of a house and the wall caves in",
                   "terms": [_CAR + ("minibus", "minibuses", "minivan", "bus"), _HOUSE,
                             _HIT + _COLLAPSE + ("cave", "cave in", "caves in")]},
            # Önceki: "a tree is torn out of the slope and carried down with the mud" (yamaç kadrajda tanımlı değil).
            # 31 Eki (3): önceki "a tree along the street is torn out and swept downhill" (ağaç sökülür, zayıf final)
            "M4": {"text": "the mud knocks a corner shop off its foundation and its walls fold into the street",
                   "terms": [_SHOP + ("corner shop",), ("foundation", "foundations", "knock", "shove", "push", "tear",
                                                        "tore", "torn", "rip", "sweep", "swept", "lift", "off its"),
                             _COLLAPSE + ("fold", "cave", "cave in", "caves in", "crumple")]},
            # Önceki: "the mud rams a house corner and tears off its wooden porch" (21 Eki 17:39 testi H2+M6: 12. sn'de
            # kamera tanımsız "ev köşesi"ne döndü, gizli kesme)
            # 22 Eki: önceki "the mud rams the nearest house and tears off its wooden porch"
            "M6": {"text": "the mud rams the nearest house lining the street and buries its ground floor up to the "
                           "windows",
                   "terms": [_HOUSE + ("ground floor",), _HIT + _BURY + ("up to the windows", "to the windows")]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "M7": {"text": "mud slams into a house across the street and bursts through its ground floor",
                   "terms": [_HOUSE + ("ground floor",), ("burst", "smash", "crash", "slam", "break", "broke",
                             "ram", "plow", "plough", "tear", "tore", "pour", "flood", "sweep", "swept")]},
            # Önceki: "the mud shoves a large truck sideways into the front of a house"
            "M8": {"text": "the mud shoves a parked truck sideways into a house on the street",
                   "terms": [_CAR, _SIDEWAYS + _DRAG, _HOUSE + ("front of a house", "front of the house")]},
            "M9": {"text": "a mass of mud and uprooted trees crashes onto the houses across the street",
                   "terms": [("tree", "trees", "trunk", "trunks"), _HOUSE, ("crash", "slam", "smash", "hit",
                             "bury", "buried", "engulf", "sweep", "swept", "pile", "pour")]},
        },
        # 18 Eki (2): M1 çıktı; ev duvarı/ön cephe iki kez (H4: M7, M8, M9), araç yana itilir (H1: M8)
        # 22 Eki: H4 artık ev değil, park hâlindeki arabalar (H4-ev çiftleri çıktı; H4+M3 park arabaları itilir). Ev iki
        # kez kuralı yeni H6'ya geçti (araç evin ön basamaklarına gömülür: M6 eve gömülür, M7, M8 eve itilir, M9)
        # 22 Eki: H4+M6 175 bütçesi (açılış B ile kod yedeği sığmıyor; metinler onaylı, kısaltılmadı)
        "excluded_pairs": {("H4", "M3"), ("H6", "M6"), ("H6", "M7"), ("H6", "M8"), ("H6", "M9"), ("H1", "M8"),
                           ("H4", "M6"),
                           ("H6", "M3"),    # 31 Eki (3): yeni M3 araç evin önüne (H6 ile aynı: araç ev önüne gömülür)
                           ("H6", "M4"), ("H4", "M4")},   # 31 Eki (3): yeni M4 ile kod yedeği 175'e sığmıyor (frame_budget)
        "excluded_views": {},
        "excluded_spots": {},
    },
    SLOPE: {
        "slice_2": {
            "R1": {"text": "the {vehicle} is shoved sideways across the road by the mud and rocks",
                   "terms": [_SIDEWAYS + ("across the road", "across both lanes"), _DRAG]},
            # 22 Eki (heyelan denetimi): önceki "the {vehicle} is pushed against the guardrail and pinned there"
            # 22 Eki (2): kısaldı (bütçe dışlamaları kalksın). Önceki: "the mud shoves the {vehicle} across both lanes
            # and slams it into the rock face on the far side of the road"
            "R2": {"text": "the mud shoves the {vehicle} across the road into the rock face",
                   "terms": [_HIT, _ROCK_FACE]},
            "R3": {"text": "a rolling boulder strikes the {vehicle}, which spins and slides down the road",
                   "terms": [_ROCK, _SPIN + ("slide", "slid", "skid")]},
            # Önceki: "the {vehicle} is buried to its windows in the mud and pushed toward the road edge"
            "R4": {"text": "a wave of mud and rocks hits the front of the {vehicle} and shoves it backwards down the "
                           "road",
                   "terms": [_BACKWARD, _DRAG + _HIT]},
            "R5": {"text": "the {vehicle} tips over onto its side in the mud",
                   "terms": [_TIP]},
            # Önceki: "the {vehicle} and the car behind it are shoved along the road together"
            "R6": {"text": "the mud spins the {vehicle} around and drags it backwards along the road toward the slope",
                   "terms": [_SPIN, _DRAG + _BACKWARD]},
        },
        "slice_3": {
            # 21 Eki (genel kalite): kadraj dışı hedef. Önceki: "...smashes into a parked car" (dağ yolunda park yeri
            # tanımlı değil)
            "S2": {"text": "a large boulder rolls across the road and smashes into a stopped car",
                   "terms": [_ROCK, ("roll", "tumble", "bounce", "crash", "smash", "slam", "hurtle", "careen",
                                     "barrel", "ram", "hit", "strike", "struck"), _CAR]},
            "S3": {"text": "a tree is torn out of the slope and slides across the road",
                   "terms": [("tree", "trees"), _UPROOT + ("slide", "slid")]},
            # 22 Eki: önceki "a utility pole snaps and falls across the road" (ince hedef, kadrajda tanımlı değil)
            "S4": {"text": "a huge slab of rock breaks off the slope and crashes onto the road in front of the stopped "
                           "cars",
                   "terms": [("slab", "rock", "chunk", "block of rock", "rock face", "cliff"),
                             ("break off", "breaks off", "broke off", "crash", "slam", "smash", "fall", "fell", "drop",
                              "plunge", "land", "tumble", "topple", "collapse", "split", "shear off", "shears off")]},
            "S5": {"text": "more of the slope gives way and a second surge of mud and rocks pours onto the road",
                   "terms": [("more", "second", "another", "again", "fresh", "new", "further"),
                             ("slope", "hillside", "mud", "rock", "rocks", "landslide", "torrent", "surge"),
                             ("give way", "gives way", "gave way", "collapse", "pour", "surge", "slide", "slid",
                              "crash", "tumble", "break", "broke", "burst")]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            # Önceki: "the mud and boulders shove a large truck sideways toward the edge of the road"
            "S7": {"text": "the mud and boulders shove a stopped truck sideways toward the edge of the road",
                   "terms": [_CAR, _SIDEWAYS + _DRAG, ("edge", "shoulder", "verge", "side of the road", "roadside",
                             "drop-off", "drop off")]},
        },
        # 17 Eki (temizlik turu): S1 (korkuluk) ve S6 (sıralı araçlar) çıktı; (R2,S1) (R6,S6) ve S1'in nokta kısıtı
        # onlarla gitti (önceki: {"S1": {"Behind the guardrail of a hillside road"}})
        # 18 Eki (2): S7 kamyon yana/yol kenarına itilir (R1 yana itilir, R4 yol kenarına itilir)
        # 22 Eki: R2 araç iki şeridi geçip itilir (S7 gibi); R4 artık geriye itilir (yine araç itilir, çift kalır)
        # 22 Eki (2): R2 kısaldı (12 kelime), bütçe için konan R2+S4, R2+S5 dışlamaları kalktı
        "excluded_pairs": {("R3", "S2"), ("R1", "S7"), ("R4", "S7"), ("R2", "S7")},
        "excluded_views": {},
        "excluded_spots": {},
    },
    VILLAGE: {
        "slice_2": {
            "K1": {"text": "the {vehicle} is swept down the lane and rammed against a house wall",
                   "terms": [_DRAG, _HIT, _HOUSE]},
            "K2": {"text": "the {vehicle} is spun around by the torrent and dragged along the lane",
                   "terms": [_SPIN, _DRAG]},
            # 22 Eki (heyelan denetimi): önceki "the {vehicle} is buried to its windows and pushed against a fence"
            "K3": {"text": "the torrent shoves the {vehicle} down the lane and wedges it between two houses",
                   "terms": [_DRAG, _HIT + ("between",), _HOUSE]},
            "K4": {"text": "the {vehicle} tips over onto its side in the torrent",
                   "terms": [_TIP]},
            "K5": {"text": "the {vehicle} slams into a pile of logs and both are carried away",
                   "terms": [_LOGS, _DRAG]},
            "K6": {"text": "the {vehicle} is shoved into a parked motorbike and both are carried along",
                   "terms": [("motorbike", "motorcycle", "moped", "scooter", "bike"), _DRAG]},
        },
        "slice_3": {
            # 21 Eki (genel kalite): kadraj dışı hedef. Önceki: "a wooden house corner is struck and its wall collapses"
            "L1": {"text": "a wooden house along the lane is struck and its wall collapses",
                   "terms": [("house", "home", "cottage", "cabin", "building"), _COLLAPSE]},
            "L3": {"text": "a large tree is uprooted and rolls down with the torrent",
                   "terms": [("tree", "trees"), _UPROOT + ("roll", "tumble")]},
            # Önceki: "a roof section is torn off a shed and swept away" (kulübe kadrajda tanımlı değil)
            "L4": {"text": "a roof section is torn off a house along the lane and swept away",
                   "terms": [("roof", "roofing", "rooftop"), _TEAR]},
            # 22 Eki: önceki "a pile of logs breaks loose and rolls down the lane" (K5 kütük tekrarı)
            "L5": {"text": "the torrent smashes through the front wall of a wooden house along the lane",
                   "terms": [_HOUSE, ("smash", "burst", "crash", "break", "broke", "tear", "tore", "rip", "ram", "slam",
                                      "plow", "plough", "punch", "cave", "collapse")]},
            # 22 Eki: önceki "a stone wall along the lane collapses and its stones tumble into the torrent" (21 Eki: "a
            # stone wall collapses and its stones tumble into the torrent")
            "L6": {"text": "the torrent shoves a parked car along the lane into the front of a house",
                   "terms": [_CAR, _DRAG, _HOUSE]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "L7": {"text": "the landslide rips a wooden house off its foundation and carries it down the slope",
                   "terms": [("house", "home", "cottage", "cabin", "building"), _TEAR + ("foundation", "rip off",
                             "sweep away")]},
        },
        # 17 Eki: (K3,L2) L2 ile gitti. 18 Eki (2): L7 ev temelinden kopar, K1 ev duvarı (aynı yapı)
        # 22 Eki: (K5,L5) çıktı (L5 artık kütük değil); L5 ev ön duvarı (K1 ev duvarı), L6 araç itilir (K3 araç itilir)
        "excluded_pairs": {("K1", "L1"), ("K1", "L5"), ("K1", "L6"), ("K1", "L7"), ("K3", "L6")},
        "excluded_views": {},
        # Kamera bir köy evinin üst kat balkonunda: "ev köşesi vurulur, duvarı çöker" kameranın durduğu ev gibi çizilir
        "excluded_spots": {"L1": {"Upper-floor balcony of a village house"},
                           "L7": {"Upper-floor balcony of a village house"}},   # 18 Eki: kameranın evi olabilir
    },
    # ── Hortum (TASLAK, 4 Eki, Bahadır hazırlığı; onay bekliyor) ──
    LANDFALL: {
        "slice_2": {
            # 23 Eki, Bahadır (hortum denetimi): C1, C2, E1, E2 metni değişti, kodlar aynı (sebep ekranda: hortum).
            # Önceki C1 "the {vehicle} is shoved sideways across the street by the wind", C2 "the {vehicle} tips over
            # onto its side as roof tiles rain down around it"
            "C1": {"text": "the tornado shoves the {vehicle} sideways across the street and slams it into the far curb",
                   "terms": [_SIDEWAYS, _DRAG + _BLOW]},
            "C2": {"text": "the tornado tips the {vehicle} over onto its side in the middle of the street",
                   "terms": [_TIP]},
            "C4": {"text": "the {vehicle} slides along the street and slams into a parked car",
                   "terms": [_DRAG + ("skid",), _HIT, ("parked", "another", "second", "other", "next",
                                                        "stationary")]},
            # 4 Eki, Bahadır onayı: uçma güncellemesi (eski C5 "a fallen tree branch crashes onto the roof of the
            # {vehicle}", eski C6 "the {vehicle} is pushed onto the sidewalk against a shop front")
            "C5": {"text": "the {vehicle} is lifted off the road and flung down the street",
                   "terms": [_LIFT_AIR, _FLING + ("hurtle", "tumble", "slam", "crash")]},
            # 11 Kas 2026 (2), Bahadır: yeni orta öğeler (birebir). Bahadır'ın "C6"sı kodda C8 (C6 kimliği 4 Eki'de çıkarılan
            # maddenin, RETIRED_BEATS: Notion geçmişi karışmasın). C8'in ilk metni "...and scatters the pieces across the
            # street" kelime kapısına takıldı (scatter): Bahadır'ın verdiği yedek ifade "throws the pieces into the street"
            "C8": {"text": "the tornado rips the balconies off the front of a waterfront apartment block and throws the "
                           "pieces into the street",
                   "terms": [("balcony", "balconies", "apartment block", "apartment building", "apartment", "block",
                              "building", "facade", "façade"), _TORNADO_RIP]},
            "C7": {"text": "the tornado tears the front off a waterfront café and drags its tables and chairs into the "
                           "street",
                   "terms": [("café", "cafe", "coffee shop", "restaurant", "bar", "diner", "bistro", "shop", "storefront"), _TORNADO_RIP + _DRAG]},
        },
        "slice_3": {
            # Önceki E1 "the tornado tears the roof off a house and scatters the pieces across the street" (şehir
            # merkezinde ev yok), E2 "the tornado rips a billboard frame from its supports and throws it aside" (ince)
            "E1": {"text": "the tornado tears the roof off a waterfront building and scatters the pieces across the "
                           "street",
                   "terms": [("roof", "roofs", "roofing"), _TEAR + ("scatter", "peel", "strip", "rip off")]},
            "E2": {"text": "the tornado tears the roof off a waterfront restaurant and flings it across the road",
                   "terms": [("roof", "roofs", "roofing"), _TEAR + _FLING + ("rip off",)]},
            "E4": {"text": "the tornado uproots a large tree and flings it through the air",
                   "terms": [("tree", "trees"), _UPROOT + _FLING]},
            # 31 Eki, Bahadır (üretim bulgusu d): E5 metni değişti, kod aynı. Önceki "the tornado rips the front off a
            # small shop, sending shutters and signs flying" (ince hedef: GPT sadece kepenk ve tabelayı yazdı).
            # 31 Eki (2), Bahadır: her ortamda geçerli (otel/promenat yok). Önceki "the tornado lifts a beach kiosk off
            # the promenade and smashes it into the hotel wall" (promenat kamerası otel balkonunda; C/D'de otel yok)
            "E5": {"text": "the tornado lifts a wooden kiosk off the waterfront and smashes it into the building across "
                           "the street",
                   "terms": [("kiosk", "kiosks", "beach kiosk", "beach hut", "booth", "stall", "beach bar"),
                             _LIFT_AIR + _TEAR + _FLING, _HIT]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "E7": {"text": "the tornado shreds the top floor of a building across the street, debris spiraling up",
                   "terms": [("floor", "storey", "story", "top floor", "building", "upper floor"),
                             _TORNADO_RIP + ("shred", "spiral", "rip apart")]},   # "tear apart" sadece marina Z6
            # 11 Kas 2026 (2), Bahadır: yeni final (birebir)
            "E8": {"text": "the tornado collapses the front wall of a waterfront house into the street, the rooms behind "
                           "it torn open",
                   "terms": [_HOUSE, _COLLAPSE + _TEAR]},
        },
        # 4 Eki: C5/C6 uçma maddesi oldu, ağaç (C5/E4) ve dükkân önü (C6/E5) artık ortak nesne değil, o iki çift kalktı.
        # 18 Eki (2): E7 bina üst katı, 4-9s'de bina yok. 23 Eki: (C2, E1) çatı iki kez çıktı (C2'de kiremit yok); E1 ve
        # E2 (ikisi de çatı) aynı dilimde, birlikte seçilmez
        # 11 Kas (2): aynı enkaz/yapı iki dilimde yok: C8 + E1 (parçalar iki kez sokağa), C7 + E8 (ön cephe iki kez)
        # 11 Kas (4), Bahadır (5): C8 (balkonlar kopar) + E7 (üst kat parçalanır)
        "excluded_pairs": {("C8", "E1"), ("C7", "E8"), ("C8", "E7")},
        "excluded_views": {},
        # 23 Eki: E1'in kıyı mahallesi dışlaması çıktı (önceki "a house" kameranın durduğu verandalı ev gibi
        # çiziliyordu; şimdi "a waterfront building")
        "excluded_spots": {},
    },
    MARINA_TORNADO: {
        # 4 Eki, Bahadır: marina yeniden tasarımı. Y1/Y3 yeni metin; Z1-Z6 tamamen yeni (direk ve yat sahneleri çıktı)
        "slice_2": {
            # 23 Eki, Bahadır (hortum denetimi): Y1, Y3, Y5; Z1, Z2, Z3, Z6, Z7 metni değişti, kodlar aynı. Önceki Y1
            # "the {vehicle} is hit by flying debris and slides sideways across the quay" (sebep küçük döküntü)
            "Y1": {"text": "the tornado shoves the {vehicle} sideways across the quay toward the water's edge",
                   "terms": [_SIDEWAYS, _DRAG + _BLOW + ("hurl", "force")]},
            "Y2": {"text": "the {vehicle} tips over onto its side on the quay road",
                   "terms": [_TIP]},
            # Önceki Y3 "...slams into a lamppost" (ince), Y5 "...flung into a stack of dock boxes" (küçük, açık renk)
            "Y3": {"text": "the {vehicle} slides along the quay and slams into the front of the marina office",
                   "terms": [_DRAG + _BLOW + ("hurl", "force", "skid"), _HIT, _MARINA_OFFICE]},
            "Y5": {"text": "the {vehicle} is lifted off the quay road and flung over the edge into the marina water",
                   "terms": [_LIFT_AIR, _FLING + ("slam", "smash", "crash", "hurtle", "plunge", "drop", "fall", "fell"),
                             _MARINA_WATER]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "Y7": {"text": "the tornado rips the roof off the café across the quay and hurls it away",
                   "terms": [("roof", "roofing"), ("café", "cafe", "bar", "restaurant", "building"), _TORNADO_RIP]},
            # 1 Ara 2026, Bahadır (büyük çeşitlilik): kayan araç / eş anlamlı ortalar pasif olunca dilim 3'e indi;
            # ⭐ Hit kopyası (hortum) F3 metni (birebir) 4-9s'e eklendi
            "Y9": {"text": "the tornado crosses the quay and smashes the moored boats against each other",
                   "terms": [("boat", "boats", "yacht", "yachts", "sailboat", "sailboats", "vessel", "vessels"),
                             ("smash", "slam", "crash", "collide", "ram", "hurl", "toss", "fling", "against")]},
            # 3 Ara 2026, Bahadır (zayıf beat ve araç temizliği, madde 2): Y2 (araç yan yatar) pasif; orta en az 3 kalsın
            # diye Y10 (birebir). Tür "tekne" ama iskelet anahtarında Y9 (tekne çarpışması) ile aynı tür sayılmaz; Y10 +
            # tekne finali aynı üretimde gelmez (marina_axes.forbidden)
            "Y10": {"text": "the tornado lifts a moored sailboat out of the water and smashes it down onto the quay",
                    "terms": [("boat", "boats", "yacht", "yachts", "sailboat", "sailboats", "vessel", "vessels"),
                              _TORNADO_RIP + ("lift", "smash", "slam", "crash", "hurl", "fling", "drop", "onto the quay")]},
            "Y8": {"text": "the tornado smashes into the quayside building and its front wall bursts outward",
                   "terms": [("building", "front wall", "wall", "facade", "façade", "shopfront", "storefront"),
                             ("smash", "burst", "blow out", "blows out", "explode", "shatter", "collapse", "tear",
                             "tore", "rip", "cave")]},
        },
        "slice_3": {
            # Önceki Z1 "the tornado tears the awning off the harbor café and flings it across the quay" (ince), Z2
            # "the tornado rips the front off a small kiosk, sending its shutters and signs flying" (küçük), Z3 "a wall
            # of dust and debris rolls across the quay and engulfs the café terrace" (temas yok)
            "Z1": {"text": "the tornado rips the whole roof off the harbor café and flings it across the quay",
                   "terms": [("roof", "roofing"), ("café", "cafe", "bar", "restaurant", "building"), _TORNADO_RIP]},
            "Z2": {"text": "the tornado rips the front off the marina office, sending its shutters and furniture across "
                           "the quay",
                   "terms": [_MARINA_OFFICE + ("shutter", "shutters"), _TORNADO_RIP]},
            "Z3": {"text": "the tornado tears through the café terrace and hurls its heavy tables and chairs into the "
                           "marina water",
                   "terms": [("table", "tables", "chair", "chairs", "furniture"),
                             _TORNADO_RIP + ("tear through", "tears through", "tore through", "tearing through"),
                             _MARINA_WATER]},
            "Z4": {"text": "the tornado rips the roof off the marina office and scatters the pieces across the quay",
                   "terms": [("roof", "roofing"), ("office", "building", "hut", "cabin", "clubhouse", "shed",
                                                   "kiosk"), _TORNADO_RIP]},
            # Önceki Z6 "the tornado shatters the glass front of a quayside shop and hurls tables and chairs into the
            # street" (cam); Z7 "the tornado lifts the whole café terrace off the quay and scatters it across the road"
            # (teras zemin, kalkmaz)
            "Z6": {"text": "the tornado bursts through the front of a quayside shop and hurls its contents across the "
                           "quay",
                   "terms": [("shop", "store", "shopfront", "storefront", "shop front", "boutique"),
                             ("hurl", "fling", "flung", "throw", "threw", "thrown", "tear through", "tears through",
                              "tore through", "rip", "tear", "tore",
                              "shatter", "smash", "burst", "break", "broke", "explode", "blow out", "blew out",
                              "annihilate", "splinter",   # 4 Eki, Bahadır: kuru provada reddediliyordu
                              # 4 Eki, Bahadır: "obliterates" reddediliyordu. Çok kelimeli terimlerde çekim sadece
                              # son kelimeye uygulandığı için "tears/tore/torn apart" vb. ayrıca yazıldı
                              "obliterate", "demolish", "wreck", "wreak", "rupture", "pulverize",
                              "tear apart", "tears apart", "tore apart", "torn apart", "tearing apart",
                              "blow apart", "blows apart", "blew apart", "blown apart", "blowing apart")]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "Z7": {"text": "the tornado lifts the café's heavy dark wooden pergola off the terrace and smashes it across "
                           "the road",
                   "terms": [("pergola", "gazebo", "wooden frame", "wooden canopy", "canopy", "beams"),
                             _TORNADO_RIP + ("lift", "scatter", "fling", "hurl", "smash", "crash", "slam")]},
            # 1 Ara 2026, Bahadır (büyük çeşitlilik): temizlikten sonra en az 3 görsel farklı final kalsın diye, ⭐ Hit
            # kopyası (hortum) F2 metni (Bahadır'ın talimatından birebir; F3 bağlı tekneler 4-9s'te Y9)
            "Z8": {"text": "the tornado tears the roofs off a row of harbor-front houses and their walls collapse",
                   "terms": [("roof", "roofs", "roofing"),
                             ("house", "houses", "home", "homes", "building", "buildings", "row"),
                             _TORNADO_RIP + ("collapse", "cave", "crumble", "fall", "fell", "topple")]},
            # 1 Ara 2026 (3), Bahadır: Z6 (dükkân cephesi) pasif, yerine yeni final (birebir)
            "Z9": {"text": "the tornado hits the two-storey marina office and its upper floor collapses onto the quay",
                   "terms": [_MARINA_OFFICE + ("upper floor", "top floor", "second floor", "two-storey"),
                             _COLLAPSE + ("cave", "cave in", "caves in", "crash", "smash")]},
        },
        # Aynı nesne iki kez: kutu (Y5/Z5), sandık (Y4/Z5)
        # 17 Eki: Y4 ve Z5 çıktı. 18 Eki (2): çatı iki kez (Y7: Z4), kafe iki kez (Y7: Z1, Z3, Z7), rıhtım binası cephesi
        # iki kez (Y8: Z2, Z6)
        # 23 Eki: Y7/Y8 çiftleri yeni metinlerde de geçerli (Y7 kafe çatısı: Z1 kafe çatısı, Z3 kafe terası, Z4 çatı,
        # Z7 kafe pergolası; Y8 rıhtım binası cephesi: Z2 ofis cephesi, Z6 dükkân cephesi). Yeni: marina ofisi iki kez
        # (Y3: Z2, Z4)
        # 29 Eki (4), Bahadır: marina suyuna fırlatma iki kez (Y5 araç: Z3 masalar)
        "excluded_pairs": {("Y7", "Z4"), ("Y7", "Z1"), ("Y7", "Z3"), ("Y7", "Z7"), ("Y8", "Z2"), ("Y8", "Z6"),
                           ("Y3", "Z4"), ("Y3", "Z2"), ("Y5", "Z3"),
                           ("Y8", "Z9")},   # 1 Ara (4), Bahadır: rıhtım binası + marina ofisi iki kez (Y8+Z6 gibi)
        "excluded_views": {},
        "excluded_spots": {},
    },
    AVENUE: {
        "slice_2": {
            # 30 Eki, Bahadır (23 Eki önerileri onaylandı): P1, P2, P5; Q2, Q3, Q4, Q6 metni değişti, kodlar aynı (sebep
            # ekranda: hortum; ince hedef yok). Önceki P1 "the {vehicle} is shoved sideways across the avenue by the
            # wind", P2 "the {vehicle} tips over onto its side"
            "P1": {"text": "the tornado shoves the {vehicle} sideways across the avenue into the opposite curb",
                   "terms": [_SIDEWAYS, _DRAG + _BLOW]},
            "P2": {"text": "the tornado tips the {vehicle} over onto its side in the middle of the avenue",
                   "terms": [_TIP]},
            # 4 Eki, Bahadır: cadde test videosunda sorun çıktı; palmiye artık araca çarpar (eski: "a palm tree
            # crashes onto the road in front of the {vehicle}"; "narrowly/missing" kaldırıldı)
            "P4": {"text": "a falling palm tree crashes onto the {vehicle}, crushing its roof",
                   "terms": [("palm", "palms", "palm tree", "tree", "trunk"),
                             ("crash", "fall", "fell", "topple", "slam", "smash", "drop", "come down", "comes down",
                              "came down", "collapse"), ("roof", "rooftop", "crush", "crumple", "cave", "flatten",
                                                         "dent")]},
            # 4 Eki, Bahadır onayı: uçma güncellemesi (eski P5 "slides into a bus shelter, shattering its glass",
            # eski P6 "and the car behind it are pushed along the avenue together"). 30 Eki: önceki P5 "the {vehicle} is
            # lifted off the avenue and flung into a bus shelter, shattering its glass" (ince: durak camı)
            # 31 Eki (2), Bahadır: "city bus" -> "bus" (kasaba/banliyö ortamı). Önceki "...into the side of a parked
            # city bus"
            "P5": {"text": "the {vehicle} is lifted off the avenue and flung into the side of a parked bus",
                   "terms": [_LIFT_AIR, _FLING + ("slam", "smash", "crash", "hurtle"), ("bus", "buses", "city bus")]},
            # 30 Eki: P6 metni aynı; açılış B (minibüs havalanır) ile seçilmez (opening_axis.BEAT_CONFLICTS)
            "P6": {"text": "the {vehicle} is swept up into the air, spins, and crashes down across the avenue",
                   "terms": [_LIFT_AIR, _SPIN, _CRASH_DOWN]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "P7": {"text": "the tornado flings a large truck across the avenue into the front of a building",
                   "terms": [_CAR, _FLING + _DRAG + ("slam", "smash", "crash"), ("building", "front", "facade",
                             "façade", "storefront", "shopfront", "wall")]},
        },
        "slice_3": {
            "Q1": {"text": "the tornado rips a row of palm trees out of the ground and flings them across the avenue",
                   "terms": [("palm", "palms", "palm tree", "tree", "trees"), _UPROOT + _FLING]},
            # 30 Eki: önceki Q3 "the tornado hurls a cloud of signs, branches and bins along the avenue" (küçük), Q4 "the
            # tornado tears the roof off a bus shelter and throws it aside" (küçük, kadraj dışı), Q6 "the tornado rips
            # the awnings off a row of shops and flings them high" (ince: tente). Q4 metni Bahadır'ın (23 Eki önerisi
            # yerine). Q2: ilk iki öneri ("...a two-story building...") altyazı sayı kuralına takıldı
            # (caption.number_issues: kat sayısı sadece deprem/cephe yangınında). 30 Eki (3), Bahadır: önceki Q2 "the
            # tornado tears a billboard from its frame and sends it spinning away" (ince: reklam panosu, kadraj dışı)
            "Q2": {"text": "the tornado rips the top floor off an office building and hurls it across the avenue",
                   "terms": [("top floor", "upper floor", "floor", "storey", "story", "office building", "building",
                              "office block", "tower"), _TEAR + _FLING]},
            # 31 Eki (2), Bahadır: "parked city bus" -> "parked bus". Önceki "the tornado slams a parked city bus onto
            # its side across the avenue"
            "Q3": {"text": "the tornado slams a parked bus onto its side across the avenue",
                   "terms": [("bus", "buses", "city bus"), _TIP + _FLING + _HIT]},
            "Q4": {"text": "the tornado tears the front wall off a corner café and hurls its tables across the avenue",
                   "terms": [("café", "cafe", "restaurant", "bar", "coffee shop", "corner café", "corner cafe"),
                             ("front wall", "front", "wall", "facade", "façade", "table", "tables", "furniture"),
                             _TEAR + _FLING]},
            "Q6": {"text": "the tornado rips the whole front off a row of shops and hurls the debris across the avenue",
                   "terms": [("shop", "shops", "store", "stores", "shopfront", "shopfronts", "storefront", "storefronts"),
                             ("front", "facade", "façade", "wall", "debris"), _TEAR + _FLING]},
        },
        # Aynı nesne iki kez: lamba (P3/Q5), otobüs durağı (P5/Q4), palmiye (P4/Q1)
        # 30 Eki (2), Bahadır: (P5, Q3) şehir otobüsü iki kez. (P5, Q4) eski durak gerekçesi kalktı, duruyor
        "excluded_pairs": {("P5", "Q4"), ("P4", "Q1"), ("P5", "Q3")},   # 17 Eki: (P3,Q5) P3 ve Q5 ile gitti
        "excluded_views": {},
        # 10 Eki, Bahadır: kamera yüksek balkonda, Q5 dışlaması kalktı (eski: kamera kaldırımdaydı, "sokak
        # lambaları devrilir" kameranın durduğu kaldırıma düşüyordu: {"Q5": {"Downtown city center",
        # "High-rise coastal city"}})
        "excluded_spots": {},
    },
    # ── Yangın (TASLAK, 8 Eki, Bahadır): metinler ve yasak eşleşmeler Bahadır'ın, terim grupları yangına özel ──
    WILDFIRE: {
        "slice_2": {
            "K1": {"text": "the {vehicle} reverses hard down the road as a burning tree crashes across the lane in front "
                           "of it",
                   "terms": [_FIRE_REVERSE, _FIRE_FLAME, _FIRE_TREE, _FIRE_FALL]},
            # 30 Eki, Bahadır (Aşama B): K2 metni değişti, kod aynı. Önceki "the {vehicle} skids to a stop as flames
            # leap across the road and lick its hood" (hasarsız temas)
            # 30 Eki (2), Bahadır: ikinci metin ("flaming branches crash onto the {vehicle}'s roof..." çıkarılan K3'e
            # benziyordu, dal ince hedef)
            "K2": {"text": "a burning tree crashes down onto the {vehicle} and crushes its roof",
                   "terms": [_FIRE_TREE, _FIRE_FALL, ("crush", "crumple", "cave", "flatten", "dent", "roof")]},
            "K5": {"text": "the {vehicle} U-turns in a cloud of smoke and speeds away as the flames close the road "
                           "behind it",
                   "terms": [_FIRE_UTURN, _FIRE_FLAME, _FIRE_CLOSE]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "K7": {"text": "a wall of flames races up the slope and engulfs the first houses across the street",
                   "terms": [_FIRE_FLAME, _FIRE_HOUSE, _FIRE_IGNITE + _FIRE_LEAP + ("hit", "slam", "sweep",
                             "swept", "consume")]},
            "K8": {"text": "the flames leap across the street and ignite the roof of a house",
                   "terms": [_FIRE_FLAME, _FIRE_ROOF, _FIRE_IGNITE + _FIRE_LEAP]},
            # 30 Eki (2), Bahadır: önceki K9 "the {vehicle} speeds down the road past burning houses as flames lick the
            # asphalt" (farklılık 2: K5, temas yok)
            "K9": {"text": "the {vehicle} speeds past as the roof of a burning house collapses onto the road behind it",
                   "terms": [_FIRE_SPEED, _FIRE_HOUSE, _FIRE_FALL + ("cave", "cave in", "caves in", "give way",
                                                                     "gives way")]},
        },
        "slice_3": {
            "L1": {"text": "the flames leap onto the roofs of the nearest houses and ignite them one after another",
                   "terms": [_FIRE_FLAME, _FIRE_HOUSE, _FIRE_IGNITE]},
            "L3": {"text": "the fire races across a garden, engulfing a parked trailer and a woodpile",
                   "terms": [_FIRE_FLAME, _FIRE_FUEL, _FIRE_IGNITE]},
            "L4": {"text": "the wall of flames swallows a row of trees along the road, sending sparks high into the air",
                   "terms": [_FIRE_FLAME, _FIRE_TREE, _FIRE_IGNITE]},
            "L5": {"text": "a house roof catches fire and its tiles burst apart in the heat",
                   "terms": [_FIRE_ROOF, _FIRE_IGNITE, _FIRE_TILE, _FIRE_BURST]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "L7": {"text": "a house across the street is engulfed and its roof collapses in a burst of flames",
                   "terms": [_FIRE_HOUSE, _FIRE_FLAME + _FIRE_IGNITE, _FIRE_FALL + ("cave", "cave in", "caves in",
                             "fall in", "give way", "gives way", "engulf")]},
            # 11 Kas 2026 (2), Bahadır: yeni finaller (birebir)
            "L8": {"text": "a burning house across the street collapses in on itself in a shower of sparks",
                   "terms": [_FIRE_HOUSE, _FIRE_FLAME, _FIRE_FALL + ("cave", "cave in", "caves in", "give way",
                                                                     "gives way")]},
            "L9": {"text": "the flames engulf a wooden garage and its roof caves in onto the car inside",
                   "terms": [("garage", "garages", "carport", "shed", "outbuilding", "workshop"),
                             _FIRE_FLAME + _FIRE_IGNITE, _FIRE_FALL + ("cave", "cave in", "caves in", "give way",
                                                                       "gives way")]},
        },
        # 17 Eki: (K3,L2) (K6,L2) L2 ile gitti. 18 Eki (2): evler/çatı iki kez (K7, K8: L1, L5, L7)
        "excluded_pairs": {("K1", "L4"), ("K7", "L1"), ("K7", "L5"), ("K7", "L7"), ("K8", "L1"), ("K8", "L5"),
                           ("K8", "L7"),
                           ("K7", "L8"), ("K8", "L8"),   # 11 Kas (2): evler iki kez (K7, K8 ile L8; L1/L5/L7 kuralı)
                           # 11 Kas (3), Bahadır (4): K9 (çatı çöker) L7 / L8 (ev/çatı çöker) ile eşleşmez. (K8, L1)
                           # (K8, L5) (K7, L1) zaten dışlı
                           ("K9", "L7"), ("K9", "L8"),
                           # 11 Kas (4), Bahadır (5): (K2, L9) araç ezilir iki kez. (K9, L9) UYGULANMADI: K9'un köy evi
                           # balkonunda tek final eşi kalıyordu (L4; en az 2 eş kuralı)
                           ("K2", "L9")},
        "excluded_views": {},
        # Kamera bir yamaç evinin balkonunda (Bahadır onayı, 8 Eki): ev çatısını yakan maddeler o noktada seçilmez
        "excluded_spots": {"L1": {"Balcony of a hillside house"}, "L5": {"Balcony of a hillside house"}},
    },
    FACADE_FIRE: {
        "slice_2": {
            "M6": {"text": "flaming debris smashes the windshield of the {vehicle} as it brakes hard",
                   "terms": [_FIRE_FLAME, _FIRE_DEBRIS, _FIRE_GLASS, _FIRE_STOP]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "M7": {"text": "burning cladding panels peel off the facade beside the balcony and fall in flames",
                   "terms": [_FIRE_FLAME, _FIRE_PANEL, _FIRE_PEEL + _FIRE_FALL]},
            "M8": {"text": "flames race up the facade, panel after panel igniting right beside the balcony",
                   "terms": [_FIRE_FLAME, _FIRE_PANEL + _FIRE_TOWER, _FIRE_IGNITE + _FIRE_LEAP]},
            "M9": {"text": "a huge sheet of burning facade tears loose and crashes down the tower",
                   "terms": [_FIRE_FLAME, _FIRE_PANEL + ("facade", "façade"), _FIRE_PEEL + _FIRE_FALL]},
            "M10": {"text": "thick fire pours out of the windows of the floor below the balcony",
                    "terms": [_FIRE_FLAME, _FIRE_GLASS + _FIRE_FLOOR, _FIRE_POUR]},
            # 30 Eki, Bahadır (Aşama B): M11, N3, N5 metni değişti, kodlar aynı. Önceki M11 "the flames leap up the
            # facade to the balconies above in a roaring wall" (farklılık 2: M8)
            "M11": {"text": "a burning balcony slab on the floor above breaks off and crashes down the facade",
                    "terms": [_FIRE_FLAME, _FIRE_BALCONY + ("balcony slab",), _FIRE_PEEL + _FIRE_FALL]},
            # 3 Kas (devam), Bahadır: M6 pasif kalınca araç ekseni boştu. Büyük, sabit, somut hedef: park hâlindeki
            # araç; araç hareket etmez (spin/lift/roll yok). DENEME (TRIAL_BEATS)
            "M12": {"text": "burning wreckage from the facade crashes onto the {vehicle} parked below and flames engulf it",
                    "terms": [_FIRE_FLAME, _FIRE_DEBRIS, _FIRE_IGNITE + ("engulf", "swallow", "wrap")]},
        },
        "slice_3": {
            # 31 Eki (3), Bahadır (zayıf final): N1 metni değişti, kod aynı. Önceki "the flames climb floor after floor,
            # blowing out window after window" (tırmanma + cam, kalıcı yapı hasarı yok)
            "N1": {"text": "a burning section of the roof caves in and a column of flames shoots up from the top floor",
                   "terms": [_FIRE_FLAME, ("roof", "rooftop", "roofs", "top floor", "upper floor"),
                             _FIRE_FALL + ("cave", "cave in", "caves in", "give way", "gives way")]},
            # Önceki N3 "burning panels peel off the facade and tumble down in a trail of sparks" (farklılık 2: M7)
            # 30 Eki (2): cephe yangınında araç yok (önceki "...smashes onto the cars parked below")
            "N3": {"text": "a whole burning balcony tears off the facade and smashes onto the pavement below",
                   "terms": [_FIRE_FLAME, _FIRE_BALCONY, _FIRE_PEEL + _FIRE_FALL]},
            "N4": {"text": "a wall of smoke and fire pours out of the upper floors and rolls up the tower",
                   "terms": [_FIRE_SMOKE, _FIRE_FLAME, _FIRE_POUR, _FIRE_TOWER]},
            # Önceki N5 "a row of windows explodes outward, spraying glass and flames over the street" (ince: cam)
            "N5": {"text": "the burning top floor caves in and flaming wreckage crashes onto the street",
                   "terms": [_FIRE_FLOOR + ("top floor",), _FIRE_FALL + ("cave", "cave in", "caves in", "give way",
                                                                         "gives way"), _FIRE_FLAME]},
            # 3 Kas 2026, Bahadır (Aşama 2): N4 (duman ve ateş tırmanır, kalıcı yapı hasarı yok: antiklimaks) pasif;
            # yerine güçlü final. DENEME (TRIAL_BEATS). N6 kimliği RETIRED_BEATS'te (tekrar kullanılmaz)
            "N7": {"text": "a whole burning corner of the building breaks away and crashes onto the street below",
                   "terms": [_FIRE_FLAME, ("corner", "building", "facade", "façade", "tower"),
                             _FIRE_FALL + ("break away", "breaks away", "broke away", "cave", "collapse")]},
        },
        # 17 Eki: (M5,N2) N2 ile gitti. 18 Eki (2): M1-M5 çıktı; panel/cephe parçası iki kez (M7, M9: N3), pencereden
        # ateş/kat kat tırmanma iki kez (M8, M10, M11: N1; M10: N4, N5)
        "excluded_pairs": {("M7", "N3"), ("M9", "N3"), ("M8", "N1"), ("M10", "N1"), ("M11", "N1"), ("M10", "N4"),
                           ("M10", "N5"),
                           ("M11", "N3"),   # 30 Eki (2), Bahadır: balkon iki kez
                           ("M7", "N7"), ("M9", "N7"), ("M11", "N7"),   # 3 Kas: cephe parçası düşer iki kez
                           ("M12", "N7"), ("M12", "N5")},   # 3 Kas (devam): enkaz yere/araca iki kez; iki deneme birlikte yok
        "excluded_views": {},
        "excluded_spots": {},
    },
    FIRE_TORNADO: {
        "slice_2": {
            # 15 Eki (2), Bahadır: her maddede hortumun büyüklüğü; cam/çit/tabela/ince hedef yok (T2, T4, T5, U3, U5 yeni)
            "T1": {"text": "the towering fire tornado lifts the {vehicle} off the road and flings it into a burning "
                           "tree",
                   "terms": [_FIRE_TOR_VEH, _FIRE_TOR_LIFT, _FIRE_TOR_HURL, _FIRE_TOR_TREE, _FIRE_FLAME]},
            "T2": {"text": "the huge fire tornado hurls a whole burning tree trunk onto the {vehicle}, crushing its roof",
                   "terms": [_FIRE_TOR_VEH, _FIRE_FLAME, _FIRE_TOR_TRUNK, _FIRE_TOR_CRUSH]},
            "T4": {"text": "the {vehicle} is shoved sideways as the huge base of the fire tornado sweeps past right "
                           "behind it",
                   "terms": [_FIRE_TOR_VEH, _FIRE_TOR_SKID, _FIRE_TOR_PASS]},
            "T5": {"text": "the huge fire tornado rolls the {vehicle} over onto its roof and it bursts into flames",
                   "terms": [_FIRE_TOR_VEH, _FIRE_TOR_FLIP, _FIRE_TOR_IGNITE]},
            "T6": {"text": "huge flaming debris flung by the towering tornado slams into the {vehicle}, which spins "
                           "and stops across the road",
                   "terms": [_FIRE_TOR_VEH, _FIRE_TOR_DEBRIS, _FIRE_TOR_IMPACT, _FIRE_TOR_TURNSTOP]},
            # 17 Eki, Bahadır (Parti 1): araç hortumdan kaçar, arkasına yanan moloz düşer. 18 Eki: Parti 1 metinleri
            # kısaldı (≤16 kelime, kod yedeği 75 kelimeye sığsın; önceki uzun metinler commit d77655d)
            "T7": {"text": "the {vehicle} races away from the fire tornado as burning debris crashes down behind it",
                   "terms": [_FIRE_TOR_VEH, _FIRE_TOR_ESCAPE, _FIRE_TOR_DEBRIS]},
            # 11 Kas 2026 (2), Bahadır: yeni orta öğe (birebir; T1 pasif, 4-9s'te 4 aktif kalsın)
            "T8": {"text": "the base of the fire tornado sweeps over the parked {vehicle} and it bursts into flames where "
                           "it stands",
                   "terms": [_FIRE_TOR_VEH, _FIRE_TOR_OVER, _FIRE_TOR_IGNITE],
                   "unless": _FIRE_TOR_FLIP + _FIRE_TOR_LIFT + _FIRE_TOR_SKID + _FIRE_TOR_ESCAPE},
        },
        "slice_3": {
            # 17 Eki, Bahadır: "across the street" (ev kameranın durduğu ev değil), nokta kısıtı kalktı. Önceki: "the
            # towering fire tornado rips the burning roof off a house and sucks the sheets into its column"
            # 18 Eki (2): "column" -> "funnel", ≤16 kelime. Önceki: "the towering fire tornado rips the burning roof off
            # a house across the street and sucks the sheets into its column"
            "U1": {"text": "the fire tornado rips the burning roof off a house across the street into its funnel",
                   # 18 Eki (2) kuru deneme: nesne ev VEYA çatı ("yanks a burning roof into its vortex" evsiz
                   # reddediliyordu); çatı grubu ayrıca duruyor
                   # (araç tavanı "its roof" sayılmaz: sadece yanan çatı bileşikleri)
                   "terms": [_FIRE_TOR_HOUSE + ("burning roof", "blazing roof", "flaming roof", "roof of a house",
                                                "house roof", "house's roof"), _FIRE_ROOF, _FIRE_TOR_RIP, _FIRE_FLAME],
                   # 17 Eki: iki evin çatısı sırayla (U8) U1 sayılmaz (eski sıkı kapı raporu; üretim kapısı nesneye bakar)
                   "unless": _FIRE_TOR_ROW},
            "U2": {"text": "the huge fire tornado uproots a cluster of burning trees and flings their trunks down the "
                           "road",
                   "terms": [_FIRE_TOR_TREE, _FIRE_TOR_UPROOT, _FIRE_FLAME]},
            "U6": {"text": "the towering fire tornado sweeps over a parked trailer and tosses it aside in fire and "
                           "smoke",
                   "terms": [_FIRE_TOR_TRAILER, _FIRE_TOR_TOSS, _FIRE_FLAME]},
            # 17 Eki, Bahadır (Parti 1): yerleşim yıkımı, büyük ve koyu yapı + hortum sütunu (U3 ahır, U4 çalı yığını,
            # U5 odun yığını yerine)
            "U7": {"text": "a wooden house across the street is torn from its foundation, planks spiraling into the "
                           "funnel",
                   "terms": [_FIRE_TOR_HOUSE, _FIRE_TOR_WHOLE, _FIRE_TOR_PLANKS]},
            "U8": {"text": "the roofs of two houses across the street are ripped off and sucked into the funnel",
                   "terms": [_FIRE_ROOF, _FIRE_TOR_RIP, _FIRE_TOR_ROW]},
            "U9": {"text": "the front wall of a house across the street tears away, rubble sucked into the funnel",
                   "terms": [_FIRE_TOR_WALL, _FIRE_TOR_RIP, _FIRE_TOR_INTAKE]},   # 18 Eki: kısa metinde alev yok
            "U10": {"text": "the porch and steps of a house across the street are ripped off and pulled in",
                    "terms": [_FIRE_TOR_PORCH, _FIRE_TOR_RIP, _FIRE_TOR_INTAKE + _FIRE_TOR_COLUMN]},   # 18 Eki: kıvılcım yok
            "U11": {"text": "a wooden garage beside a house across the street bursts apart, burning boards spiraling "
                            "up",
                    "terms": [_FIRE_TOR_GARAGE, _FIRE_TOR_WRECK, _FIRE_FLAME]},
        },
        # 15 Eki (2): T2 ağaç gövdesi / U2 yanan ağaçlar. 17 Eki: (T4,U4) (T2,U5) U4/U5 ile gitti.
        # 17 Eki (Parti 1, madde 1 kuralı): kod yedeğinin kelime sınırına sığmayan çiftler de hariç (kilit cümle 28-29 +
        # insan cümlesi 6-7 + uzun çift > 75). 18 Eki: yeni metinler ≤16 kelime, 23 çiftten sadece T6+U1 sığmıyordu.
        # 18 Eki (2): kilit cümle 32-33 kelime (dönen huni); U1 16 kelimeye kısaldı, T6+U1 sığıyor; T6 (19 + araç) U2 ve
        # U6 (17'şer) ile 75'i aşıyor
        # 11 Kas (2): T8 (18 kelime + araç) U2 ile 75'i aşıyor (aynı kural: sığmayan çift hariç; tavanlar aynen)
        "excluded_pairs": {("T1", "U2"), ("T2", "U2"), ("T6", "U2"), ("T6", "U6"), ("T8", "U2")},
        "excluded_views": {},
        # 17 Eki, Bahadır: U1 "across the street" oldu, nokta kısıtı kalktı. Önceki (16 Eki): U1 sadece köy yamaç
        # terasında (balkonlar, çatı ve üst kat terası hariç)
        "excluded_spots": {},
    },
    # ── Helikopter (10 Eki, Bahadır: havuzlar ve yasak eşleşmeler ONAYLI, metin birebir) ──
    HELICOPTER: {
        "slice_2": {
            # 31 Eki (3), Bahadır (su tarifi: kova yükü bir anda geniş düşen bir tabaka, ince sütun değil): F1, F2, G2,
            # G7 metninde su ifadesi değişti, kodlar aynı. Önceki F1 "the water load slams into the flames, ..."
            "F1": {"text": "the falling sheet of water slams into the flames, flattening a section of the wall into "
                           "white steam",
                   "terms": [_FIRE_WATER, _FIRE_FLAME, _FIRE_STEAM]},
            # 30 Eki, Bahadır (Aşama B): F2, F4, F6; G6, G7 metni değişti, kodlar aynı. Önceki F2 "the helicopter drops
            # a second load and the water crashes down onto burning rooftops, sending steam and sparks billowing"
            # (durağan), F4 "the helicopter roars low over the street, its downdraft bending the burning trees and
            # scattering embers" (hasarsız), F6 "the {vehicle} brakes hard as a drenching cascade of water spills
            # across the road in front of it" (hasarsız temas)
            # 31 Eki (3): önceki F2 "the water load crashes onto a burning roof and the charred roof caves in"
            "F2": {"text": "the falling sheet of water crashes onto a burning roof and the charred roof caves in",
                   "terms": [_FIRE_WATER, _FIRE_HOUSE, ("cave", "cave in", "caves in", "caved in", "collapse", "fall in",
                                                        "falls in", "give way", "gives way", "crumble", "buckle")]},
            "F3": {"text": "the {vehicle} speeds down the street as the helicopter's downdraft whips smoke and embers "
                           "across the road",
                   "terms": [_FIRE_SPEED, _FIRE_DOWNDRAFT, _FIRE_SMOKE_EMBER]},
            # 30 Eki (3), Bahadır: F4 ikinci metin (önceki "the helicopter's downdraft rips burning branches off the
            # trees and hurls them onto the street": dallar boş sokağa, hasarsız)
            "F4": {"text": "the downdraft fans the flames into a wooden house and its roof collapses in a burst of sparks",
                   "terms": [_FIRE_DOWNDRAFT, _FIRE_HOUSE, _FIRE_FALL + ("cave", "cave in", "caves in", "give way",
                                                                         "gives way"), _FIRE_FLAME]},
            # 31 Eki (3), Bahadır (zayıf final): F5 metni değişti, kod aynı. Önceki "a wall of water falls on a burning
            # house, the flames collapsing into thick white steam" (söndürme, kalıcı hasar yok)
            "F5": {"text": "the falling sheet of water smashes a burning wooden deck off the back of a house",
                   "terms": [_FIRE_WATER, ("deck", "decks", "decking", "porch", "veranda", "verandah", "terrace"),
                             _FIRE_FALL + ("knock", "rip", "tear", "tore", "torn", "break", "broke", "off")]},
            "F6": {"text": "a burning tree crashes across the road and the {vehicle} swerves into a garden wall, "
                           "crumpling its front",
                   "terms": [_FIRE_TREE, _FIRE_FALL, ("swerve", "veer", "skid", "slide", "slid", "swing", "swung"),
                             ("wall", "garden wall", "crumple", "crush", "dent", "smash", "slam", "crash")]},
        },
        "slice_3": {
            "G1": {"text": "the flames fight back, a fresh burst of fire swallowing trees beside the water line",
                   "terms": [_FIRE_FLAME, _FIRE_RETURN, _FIRE_HELI_TREE]},
            # 31 Eki (3): önceki G2 "the helicopter circles back and drops another huge load, extinguishing ..."
            "G2": {"text": "the helicopter circles back and another falling sheet of water puts out a row of burning "
                           "trees in steam",
                   "terms": [_FIRE_HELI, _FIRE_DROP + _FIRE_WATER, _FIRE_HELI_TREE, _FIRE_DOUSE]},
            # 30 Eki (2), Bahadır: önceki G3 "thick white steam rolls over the street as the wall of flames sinks back
            # toward the slope" (atmosferik, aksiyon 2)
            "G3": {"text": "the downdraft topples a burning tree onto the house next door, smashing through its roof",
                   "terms": [_FIRE_HELI_TREE, _FIRE_DOWNDRAFT, _FIRE_HOUSE, _FIRE_FALL]},
            "G5": {"text": "the helicopter pulls up and away as the flames roar back behind it",
                   "terms": [_FIRE_HELI, _FIRE_PULLUP, _FIRE_FLAME, _FIRE_RETURN]},
            # 30 Eki: önceki G6 "a second helicopter swoops in and drops water on the flames along the road"
            # (farklılık 2), G7 "burning treetops erupt as the helicopter's water load hits the ridge above the houses"
            # (yakınlık 2: sırt uzakta)
            "G6": {"text": "the downdraft knocks a burning carport roof flat onto the cars beneath it",
                   "terms": [_FIRE_DOWNDRAFT, ("carport", "carport roof", "car port", "canopy", "roof"),
                             ("knock", "flatten", "flat", "collapse", "crush", "crash", "cave", "fall", "fell",
                              "topple")]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            # 31 Eki (3): önceki G7 "the water load hits a burning garage across the street and its walls collapse in
            # steam"
            "G7": {"text": "the falling sheet of water hits a burning garage across the street and its walls collapse in "
                           "steam",
                   "terms": [("garage", "garages", "outbuilding", "workshop", "shed"), _FIRE_WATER,
                             ("collapse", "cave", "cave in", "caves in", "crumble", "give way", "gives way", "fall",
                              "fell", "topple", "buckle")]},
            # 11 Kas 2026 (2), Bahadır: yeni finaller (birebir; kalıcı hasar)
            "G8": {"text": "a burning wooden house beside the water line collapses in on itself in a burst of sparks and "
                           "steam",
                   "terms": [_FIRE_HOUSE, _FIRE_FLAME, _FIRE_FALL + ("cave", "cave in", "caves in", "give way",
                                                                     "gives way")]},
            "G9": {"text": "the downdraft tears the burning roof off a wooden shed and its walls fall in",
                   "terms": [("shed", "sheds", "outbuilding", "workshop", "garage", "barn", "hut"), _FIRE_DOWNDRAFT,
                             _FIRE_FALL + ("tear", "tore", "torn", "rip", "ripped", "fall in", "falls in", "cave",
                                           "caves in", "give way", "gives way")]},
        },
        # 11 Kas (2): aynı yapı iki dilimde yok: ev (F2, F4 ile G8), çatı çöküşü (F4 ile G9)
        "excluded_pairs": {("F1", "G3"), ("F2", "G2"), ("F5", "G3"), ("F2", "G8"), ("F4", "G8"), ("F4", "G9"),
                           # 11 Kas (4), Bahadır (5): çatı çöker iki kez (F2, G9), ağaç devrilir iki kez (F6, G3).
                           # (F2, G6) UYGULANMADI: G9 ile birlikte F2'nin sette tek final eşi kalıyordu (G3)
                           ("F2", "G9"), ("F6", "G3")},
        "excluded_views": {},
        # Kamera bir yamaç evinin balkonunda (orman yangınındaki L1/L5 gibi): yanan çatıya/eve su düşmesi (F2, F5)
        # ve alevin ıskalanan bir çatıya sıçraması (G4) kameranın durduğu ev gibi çizilebilir; o noktada seçilmez
        # 17 Eki: G4 çıktı (ince/uzak), nokta kısıtı onunla gitti
        # 30 Eki (2): G3 "the house next door" (ağaç yan eve devrilir) aynı sebeple
        # 30 Eki (3): F4 (ahşap evin çatısı çöker) balkonda dışlanmadı: balkonda 4-9s'de F1/F3/F6 kalıyor, son beat
        # engeli adayı bitiriyordu (TestHelicopter.test_no_candidates_never)
        "excluded_spots": {"F2": {"Balcony of a hillside house"}, "F5": {"Balcony of a hillside house"},
                           "G3": {"Balcony of a hillside house"}},
    },
    # ── 🌋 Volkan (TASLAK, 10 Eki, Bahadır). Her madde somut temas/yıkım (atmosfer maddesi yok); U2 ve Q3 Bahadır'ın
    # metni birebir, diğerleri Bahadır'ın Türkçe tarifinden. Yasak eşleşmeler: aynı nesne iki kez. ──
    # ── ARŞİV: 🌋 Lav nehri (10-13 Eki 2026, ÇIKARILDI 13 Eki, Bahadır). 4 testte de kabul edilmedi: gerçek lav yürüme
    # hızından yavaş ilerler ve evi saniyeler içinde yıkmaz; Seedance lavı hızlandırıyor, ev yıkımı gerçek dışı çıkıyor.
    # Ders: olay/madde yazarken "gerçekte bunu yapar mı" kontrolü. Son hâli (kod silindi, geri almak için commit d58330a):
    # olay "Lava river pours down into a village street", menü "🌋 Lav nehri sokağı yutuyor", sadece yamaç ve çatı terası,
    # araçsız. Kilit görsel: "A thick lava front crawls down the volcano’s flank into a village street, setting the
    # houses ahead of it alight." Stil eki ek cümlesi: "The lava is thick, black-crusted and tar-like, advancing at a
    # slow walking pace." (lavda "emergency responders" kısıtı yoktu, 8 kısıt). Havuz: L1 lav taş duvarı itip üstünden
    # geçer, L2 sıcaklık ağaçları tutuşturur, L3 ev köşesi şişip çöker, L4 çit + kulübe / M1 kapı ve pencereler patlar,
    # M2 ev duvarı çöker, M3 dükkân cephesi, M4 bina birinci katı. Yasak çiftler (L1,M2) (L1,M4) (L3,M1) (L3,M2)
    # (L3,M4). Kapılar: hız/sıvı kelimeleri (race, rush, surge, torrent, gush, flood, rapids, like water, wave, pour,
    # stream; insan kaçışı ve alev öznesi serbest), çarpma fiilleri (crash, slam, smash, hurl, blast, ram, plow),
    # araç ve balkon kelimeleri, insan cümlesinde fade/vanish süsü.
    ERUPTION: {
        "slice_2": {
            "S2": {"text": "the shockwave blows out the windows of the {vehicle}, which brakes hard",
                   "terms": [_VOLC_GLASS, _VOLC_BURST, _VOLC_BRAKE]},
            "S3": {"text": "the shockwave rips roof tiles off a house and hurls them into the street",
                   "terms": [_VOLC_TILE, _VOLC_RIP, _VOLC_FLING]},
            # 13 Eki (4), Bahadır: S4-S5 birebir (S6 "roof tiles off the houses" S3 ile aynı nesne, Bahadır kararıyla yok)
            "S4": {"text": "the shockwave bends a row of street trees flat and snaps power poles in two",
                   "terms": [_VOLC_TREE + _VOLC_POLE, _VOLC_SNAP]},
            "S5": {"text": "the shockwave topples a stone wall along the street and the stones scatter across the road",
                   "terms": [_VOLC_WALL, _VOLC_TOPPLE]},
            # 17 Eki, Bahadır (Parti 1): karşıdaki ev ve büyük kamyon (S1 vitrin camı yerine). 18 Eki: kısa metinler
            "S6": {"text": "the shockwave hits the house across the street and its front wall bursts outward",
                   "terms": [_VOLC_SHOCK, _VOLC_HOUSE, _VOLC_BURST + _VOLC_FLING]},
            "S7": {"text": "the shockwave lifts the roof off a house across the street and hurls it away",
                   "terms": [_VOLC_SHOCK, _VOLC_ROOF, _VOLC_RIP + _VOLC_FLING]},
            "S8": {"text": "the shockwave shoves a large truck sideways down the street and flips it",
                   "terms": [_VOLC_SHOCK, _VOLC_CAR, _VOLC_PUSH + ("flip", "overturn", "tip over", "roll over",
                                                                    "onto its side", "on its side")]},
        },
        "slice_3": {
            "U2": {"text": "a glowing rock from the eruption slams into a parked car and shatters its rear window",
                   "terms": [_VOLC_ROCK, _VOLC_CAR, _VOLC_SMASH]},
            "U3": {"text": "the shop shutters buckle and burst outward into the street",
                   "terms": [_VOLC_SHUTTER, _VOLC_BUCKLE]},
            # 13 Eki (4), Bahadır: U5-U6 birebir. U4 Bahadır'ın metninin temaslı hâli (Bahadır kararı; önerilen metin
            # "a second blast sends a wave of dust and rubble through the village street" bir şeye çarpmıyordu)
            "U4": {"text": "a second blast tears the front off a house across the street and the rubble spills into the "
                           "road",
                   "terms": [_VOLC_HOUSE, _VOLC_RIP + _VOLC_COLLAPSE]},
            "U5": {"text": "a bell tower cracks and its top section topples across the street",
                   "terms": [_VOLC_TOWER, _VOLC_COLLAPSE + _VOLC_FALL]},
            "U6": {"text": "the shockwave collapses a row of garden walls and a tin-roofed shed",
                   "terms": [_VOLC_WALL + _VOLC_SHED, _VOLC_COLLAPSE + _VOLC_TOPPLE]},
            # 17 Eki, Bahadır (Parti 1): evler çöker (U1 tabela/tente yerine)
            "U7": {"text": "the shockwave rolls down the street and the houses on both sides collapse inward",
                   "terms": [_VOLC_SHOCK, _VOLC_HOUSE, _VOLC_COLLAPSE]},
            "U8": {"text": "the shockwave tears the upper floor off a stone house across the street",
                   "terms": [_VOLC_SHOCK, _VOLC_HOUSE + _VOLC_FLOOR, _VOLC_RIP + _VOLC_COLLAPSE + _VOLC_FALL]},
        },
        # Aynı yapı iki dilimde yok: vitrin/kepenk aynı dükkân cephesi (S1,U3); araç camı iki kez (S2,U2); duvar iki
        # kez (S5,U6, 13 Eki 4). Ev cephesi (U4) S3'ün çatısı ve S5'in sokak duvarıyla aynı yapı sayılmadı. 17 Eki:
        # (S1,U3) S1 ile gitti. 17 Eki (Parti 1), aynı yapı iki dilimde yok: ev (S6 ön duvar: U4, U7, U8), araç (S8
        # kamyon: U2). S7 (çatı) S3 gibi: ev cephesi/katıyla aynı yapı sayılmaz.
        "excluded_pairs": {("S2", "U2"), ("S5", "U6"), ("S6", "U4"), ("S6", "U7"), ("S6", "U8"), ("S8", "U2")}
                          | _VOLC_ERUPTION_GAPS,
        "excluded_views": {},
        # Kamera evinin/terasın çatısı: "çatı kiremitleri kopar" çatı terasında ve köy evi balkonunda seçilmez.
        # 17 Eki: U7 (sokağın iki yanındaki evler çöker) aynı sebeple: kameranın durduğu ev de sokakta
        "excluded_spots": {"S3": {"Rooftop terrace facing the erupting volcano", "Balcony of a village house facing the erupting volcano"},
                           "U7": {"Rooftop terrace facing the erupting volcano", "Balcony of a village house facing the erupting volcano"}},
    },
    # 13 Eki, Bahadır: kül bulutu maddeleri yukarıdan görünen büyük şeylere çevrildi (birebir). Gerekçe: tente,
    # sandalye, çöp kutusu, araba camı teras kamerasında seçilmiyor. Araç hareketi yok. Kilit görsel aynı. Önceki
    # havuz (10 Eki): P1 tente + sandalye, P2 kaçan araç, P3 kiremit / Q1 ağaçlar, Q2 park halindeki araba camı, Q3 çatı.
    PYROCLASTIC: {
        "slice_2": {
            "P1": {"text": "the cloud front slams into the houses across the street and tears the balconies off their "
                           "facades",
                   "terms": [_VOLC_CLOUD, _VOLC_BALCONY, _VOLC_RIP + _VOLC_FALL]},
            "P2": {"text": "the cloud snaps a row of street trees and power poles and they crash across the street",
                   "terms": [_VOLC_TREE + _VOLC_POLE, _VOLC_SNAP]},
            "P3": {"text": "the cloud rips roof tiles off the rooftops and hurls them down the street",
                   "terms": [_VOLC_CLOUD, _VOLC_TILE, _VOLC_RIP + _VOLC_FLING]},
            # 13 Eki (4), Bahadır: P4-P6 birebir. P4 P2 ile aynı nesne (ağaç) ama aynı dilimde, Bahadır kararıyla var
            "P4": {"text": "the cloud front flattens a row of palm trees and hurls their fronds ahead of it",
                   "terms": [_VOLC_TREE, _VOLC_SNAP]},
            "P5": {"text": "the cloud front shoves a stone garden wall over and rolls on across the street",
                   "terms": [_VOLC_WALL, _VOLC_TOPPLE + ("shove", "push")]},   # "shoves a wall over" (ayrık)
            "P6": {"text": "the cloud front rips the corrugated roofs off a row of low sheds and sends them flying",
                   "terms": [_VOLC_SHED + _VOLC_METAL_ROOF, _VOLC_RIP + _VOLC_FLING]},
            # 11 Kas 2026, Bahadır (kül bulutu yeniden tasarım, A4): birebir (M_A, M_B). Bulut 4-9s'te kasabanın
            # kenarına/ilk evlere ulaşır (açılış E: bulut yamaçtan ilk evlere doğru iner). Ana öğe (deneme değil)
            "P7": {"text": "the ash cloud reaches the first houses at the foot of the slope and swallows them one by one",
                   "terms": [_VOLC_CLOUD, _VOLC_HOUSE, _VOLC_ENGULF]},
            "P8": {"text": "the ash cloud pours over the edge of the town and buries the parked cars along the first "
                           "street in gray ash",
                   "terms": [_VOLC_CLOUD, _VOLC_CAR, _VOLC_ENGULF]},
        },
        "slice_3": {
            "Q1": {"text": "a house wall across the street collapses as the cloud engulfs it",
                   "terms": [_VOLC_HOUSE, _VOLC_COLLAPSE]},
            "Q2": {"text": "the cloud engulfs a whole block and the upper-floor windows burst outward in a shower of "
                           "glass",
                   "terms": [_VOLC_GLASS, _VOLC_BURST]},
            "Q3": {"text": "a chimney topples and crashes through a roof as the cloud passes over",
                   "terms": [_VOLC_CHIMNEY, _VOLC_FALL + _VOLC_SMASH]},
            # 13 Eki (4), Bahadır: Q4-Q6 birebir
            "Q4": {"text": "the cloud hits a hillside retaining wall and the wall gives way, boulders tumbling into the "
                           "street",
                   "terms": [_VOLC_WALL + _VOLC_ROCK, _VOLC_COLLAPSE + _VOLC_FALL]},
            # 11 Kas 2026 (2), Bahadır (0b): "blasts" -> "slams" (kül bulutu patlama kapısı). Önceki "the cloud blasts the
            # front off a shop building and the brickwork falls into the street"
            "Q5": {"text": "the cloud slams the front off a shop building and the brickwork falls into the street",
                   "terms": [_VOLC_SHOP + _VOLC_WALL, _VOLC_RIP + _VOLC_COLLAPSE + _VOLC_FALL]},
            # 30 Eki, Bahadır (Aşama B): Q6 metni değişti, kod aynı. Önceki "the cloud engulfs a house and its balcony
            # and flat roof slab tear away" (farklılık 2: P1)
            "Q6": {"text": "the cloud flips a row of parked cars and piles them against a house wall",
                   "terms": [_VOLC_CAR, _VOLC_FLIP + _VOLC_FLING + ("pile", "shove", "push", "pin", "jam", "wedge")]},
            # 6 Kas (2), Bahadır: birebir, DENEME (TRIAL_BEATS). Yıkım bulutun ÖNÜNDE görünür, tozun içinde kaybolmaz
            "Q7": {"text": "the cloud front tears the roof off the house right below before swallowing it",
                   "terms": [_VOLC_ROOF, _VOLC_RIP]},
            "Q8": {"text": "the cloud front knocks down the front wall of the two-storey house across the street, then "
                           "swallows it",
                   "terms": [_VOLC_HOUSE + _VOLC_WALL, ("knock down", "knocks down", "knocked down") + _VOLC_COLLAPSE]},
        },
        # Kural (13 Eki): aynı yapı iki dilimde yok. Çatı (P3,Q3) (P3,Q6) (P6,Q3) (P6,Q6); ev cephesi/duvarı (P1,Q1);
        # balkon (P1,Q6); duvar (P5,Q1) (P5,Q4). Dükkân binası (Q5) ev sayılmaz. 6 Kas (2): aynı kural Q7 (çatı: P3, P6) ve
        # Q8 (ev duvarı: P1, P5)
        "excluded_pairs": {("P3", "Q3"), ("P1", "Q1"), ("P3", "Q6"), ("P6", "Q3"), ("P6", "Q6"), ("P1", "Q6"),
                           ("P5", "Q1"), ("P5", "Q4"), ("P3", "Q7"), ("P6", "Q7"), ("P1", "Q8"), ("P5", "Q8"),
                           ("P8", "Q6"),   # 11 Kas: park arabaları iki dilimde yok (Q6 pasif, kural kaydı)
                           # 11 Kas (4), Bahadır (5): P7 (bulut ilk evleri yutar) + ev yutulur/çöker finalleri
                           ("P7", "Q1"), ("P7", "Q7"), ("P7", "Q8")},
        "excluded_views": {},
        # Kamera evinin/terasın çatısı: çatı maddeleri (P3 kiremit, P6 sac çatı, Q3 baca, Q6 çatı döşemesi) çatı
        # terasında ve köy evi balkonunda seçilmez, sadece yamaç terasında
        "excluded_spots": {"P3": {"Rooftop terrace facing the erupting volcano", "Balcony of a village house facing the erupting volcano"}, "Q3": {"Rooftop terrace facing the erupting volcano", "Balcony of a village house facing the erupting volcano"},
                           "P6": {"Rooftop terrace facing the erupting volcano", "Balcony of a village house facing the erupting volcano"}, "Q6": {"Rooftop terrace facing the erupting volcano", "Balcony of a village house facing the erupting volcano"},
                           # 6 Kas (2): Q7 çatı maddesi, aynı kural
                           "Q7": {"Rooftop terrace facing the erupting volcano", "Balcony of a village house facing the erupting volcano"}},
    },
    VOLCANIC_BOMBS: {
        "slice_2": {
            "R1": {"text": "a glowing rock punches through the roof of the {vehicle}",
                   "terms": [_VOLC_ROCK, _VOLC_SMASH, _VOLC_VEH_ROOF]},
            "R2": {"text": "a glowing rock smashes onto the street, bursts apart and sets a parked car on fire",
                   "terms": [_VOLC_ROCK, _VOLC_CAR, _VOLC_IGNITE]},
            "R3": {"text": "a glowing rock tears through a shop awning and sets it ablaze",
                   "terms": [_VOLC_ROCK, _VOLC_AWNING, _VOLC_IGNITE + _VOLC_SMASH]},
            "R4": {"text": "a glowing rock slams into a shop sign, which crashes onto the sidewalk",
                   "terms": [_VOLC_ROCK, _VOLC_SIGN, _VOLC_FALL]},
            # 13 Eki (4), Bahadır: R5-R6 birebir
            "R5": {"text": "a volcanic bomb punches through a stone wall and the wall bursts apart",
                   "terms": [_VOLC_ROCK, _VOLC_WALL, _VOLC_SMASH]},
            # 17 Eki, Bahadır (Parti 1): büyük ve yakın hedefler (ev çatısı, ev duvarı, yol). 18 Eki: kısa metinler
            "R7": {"text": "a huge glowing rock crashes through the roof of a house across the street",
                   "terms": [_VOLC_ROCK, _VOLC_HOUSE + _VOLC_ROOF, _VOLC_SMASH]},
            "R8": {"text": "a glowing rock slams into a house across the street and its wall bursts apart",
                   "terms": [_VOLC_ROCK, _VOLC_HOUSE + _VOLC_WALL, _VOLC_BURST + _VOLC_SMASH]},
            # 31 Eki, Bahadır (üretim bulgusu f): R9 metni değişti, kod aynı. Önceki "a glowing rock hits the road ahead
            # and sends burning chunks across the street" (kalıcı hasar yok). "corner shop down the street": açılış B
            # ("roof of the house across the street") ile aynı yapı olmasın
            "R9": {"text": "a glowing rock crashes through the front of a corner shop down the street and its wall "
                           "caves in",
                   # nesne grubu duvar (_VOLC_WALL), dükkân çapada (BEAT_ANCHORS). Nesne _VOLC_SHOP olsaydı "corner ...
                   # wall" R7'nin ev grubuna, korunan R3/R4'ün dükkân cümleleri de R9'a benzetiliyordu
                   "terms": [_VOLC_ROCK, _VOLC_WALL, _VOLC_SHOP, _VOLC_COLLAPSE + _VOLC_SMASH]},
        },
        "slice_3": {
            "T1": {"text": "glowing rocks slam into the roofs, sending tiles flying as flames rise",
                   "terms": [_VOLC_ROCK, _VOLC_ROOF, _VOLC_SMASH]},
            "T2": {"text": "a glowing rock bounces along the road and slams into a parked car",
                   "terms": [_VOLC_ROCK, _VOLC_CAR, _VOLC_SMASH]},
            # 13 Eki (4), Bahadır: T5-T6 birebir
            "T5": {"text": "a volcanic bomb lands in the middle of the street and the road blasts apart in a crater of "
                           "sparks and rock",
                   "terms": [_VOLC_ROCK, _VOLC_ROAD, _VOLC_CRATER]},
            "T6": {"text": "a volcanic bomb hits a house's upper floor and a section of the wall bursts outward in flames",
                   "terms": [_VOLC_ROCK, _VOLC_HOUSE + _VOLC_FLOOR, _VOLC_BURST + _VOLC_IGNITE + _VOLC_SMASH]},
            # 17 Eki, Bahadır (Parti 1)
            # 30 Eki, Bahadır (Aşama B): T7 metni değişti, kod aynı. Önceki "glowing rocks hit a row of houses and set
            # their roofs ablaze" (farklılık 2: T1)
            "T7": {"text": "a volcanic bomb slams into a parked van and flips it onto its side in a burst of sparks",
                   "terms": [_VOLC_ROCK, _VOLC_CAR, _VOLC_FLIP + _VOLC_SMASH]},
            "T8": {"text": "a huge glowing rock hits a house and its upper floor erupts in flames",
                   "terms": [_VOLC_ROCK, _VOLC_HOUSE + _VOLC_FLOOR, _VOLC_IGNITE + _VOLC_COLLAPSE + _VOLC_SMASH]},
            "T9": {"text": "a glowing rock smashes into a large parked truck and flames wrap the cab",
                   "terms": [_VOLC_ROCK, _VOLC_CAR, _VOLC_SMASH + _VOLC_IGNITE]},
        },
        # araç iki kez (R2,T2) (R1,T2); dükkân yangını iki kez (R3,T3); 13 Eki (4): duvar iki kez (R5,T6), ağaç/direk
        # iki kez (R6,T4). 17 Eki: (R3,T3) (R6,T4) T3/T4/R6 ile gitti. 17 Eki (Parti 1), aynı yapı iki dilimde yok
        # (13 Eki kuralı; çatı ve cephe/kat aynı yapı sayılmaz): çatı (R7: T1, T7), duvar (R8: T6), yol (R9: T5), araç
        # (R1, R2: T9 kamyon)
        "excluded_pairs": {("R2", "T2"), ("R1", "T2"), ("R5", "T6"),
                           ("R7", "T1"), ("R7", "T7"), ("R8", "T6"), ("R1", "T9"), ("R2", "T9"),
                           ("R1", "T7"), ("R2", "T7"),   # 30 Eki (2), Bahadır: T7 araç (araç iki kez)
                           # 11 Kas (4), Bahadır (5): ev vurulur iki kez
                           ("R7", "T6"), ("R7", "T8"), ("R8", "T8")}
                          | _VOLC_BOMBS_GAPS,
        # 31 Eki (2), Bahadır: ("R9", "T5") kaldırıldı (gerekçesi "yol iki kez" idi; yeni R9 köşe dükkânı, yol değil)
        "excluded_views": {},
        # Kamera evinin/terasın çatısı: "taşlar çatılara çarpar" çatı terasında ve köy evi balkonunda seçilmez.
        # 17 Eki: T7 (bir sıra evin çatısı) aynı sebeple
        "excluded_spots": {"T1": {"Rooftop terrace facing the erupting volcano", "Balcony of a village house facing the erupting volcano"},
                           "T7": {"Rooftop terrace facing the erupting volcano", "Balcony of a village house facing the erupting volcano"}},
    },
    # ── ❄️ Çığ (TASLAK, 13 Eki, Bahadır). Maddeler Bahadır'ın metni birebir; araç ve kurtarma yok. Yasak çiftler: aynı
    # yapı sınıfı iki dilimde yok. 14 Eki (3), Bahadır: zayıf madde temizliği. Kural: her madde kameraya yakın, BÜYÜK,
    # KOYU ve kar bulutunda kaybolmayan bir nesneye temas eder (ince direk/kablo/korkuluk, cam, uzak yamaç, gömülme
    # yok). Havuz kontrolü: tests/test_pool_lint.py (çığda zorunlu). Kamera dışlamaları:
    # (*) çatı/kule/balkon: sadece köy kenarı terasında (kamera dağ evi balkonundaysa kendi binası olabilir).
    # (‡) teras döşemesi (C3): teras noktalarında seçilmez, sadece balkonda (kamera kendi durduğu terasa bakabilir).
    # (†) teleferik: istasyon terasında seçilmez. 14 Eki (3) itibarıyla teleferik maddesi kalmadı; kural testte duruyor
    # (teleferik kelimesi geçen her kayak maddesi istasyon terasında dışlanmalı), madde geri gelirse dışlama eklenir.
    AVALANCHE_VILLAGE: {
        "slice_2": {
            # 14 Eki (3): önceki "the snow wall flattens a row of pine trees and hurls the trunks ahead of it" (uzak)
            # 30 Eki, Bahadır (Aşama B): önceki "the snow blast hurls a stack of heavy timber logs into a chalet wall"
            # (hasarsız temas: duvarda iz yok)
            "A1": {"text": "the snow blast drives heavy timber logs through a chalet wall and the wall caves in",
                   "terms": [_AVA_LOGPILE, _AVA_HURL + _AVA_SWEEP + _AVA_IMPACT, _AVA_HOUSES, _AVA_COLLAPSE]},
            "A2": {"text": "the snow blast tears a wooden chalet off its foundation and sweeps it down the slope",
                   "terms": [_AVA_CHALET, _AVA_SWEEP]},
            # 14 Eki (2), false reject taraması: "sending its roof flying"
            "A3": {"text": "the snow blast rips the roof off a barn and scatters the planks",
                   "terms": [_AVA_ROOF, _AVA_RIP + _AVA_LIFT_UP + _AVA_FLY]},
            # 14 Eki, Bahadır: A4 taş duvar (küçük) yerine taş ahır. Önceki: "the snow wall shoves a stone wall over
            # and rolls on through the village street"
            "A4": {"text": "the snow wall rams a stone barn and its dark stones burst out in all directions",
                   "terms": [_AVA_STONEBARN, _AVA_COLLAPSE + _AVA_BLOWOUT + _AVA_FLY + _AVA_IMPACT]},
            # 14 Eki (3): önceki "the snow blast snaps a row of wooden fence posts and power poles" (ince)
            "A5": {"text": "the snow wall flattens a long wooden fence and a wooden shed beside the street, the dark "
                           "boards flying",
                   "terms": [_AVA_FENCE + _AVA_SHED, _AVA_FLATTEN + _AVA_COLLAPSE + _AVA_FLY + _AVA_SWEEP]},
            # 14 Eki (2), false reject taraması: "balcony crashing off"
            "A6": {"text": "the snow cloud smashes the balcony off a chalet facade",
                   "terms": [_AVA_BALCONY, _AVA_RIP + _AVA_COLLAPSE + _AVA_FLY + ("crash",)]},
        },
        "slice_3": {
            # 14 Eki (3): önceki "a second wave hits a chalet and its front wall bursts inward" (B5 ile aynı)
            "B1": {"text": "the snow blast smashes into a stone chalet and its gable wall collapses",
                   "terms": [_AVA_STONECHALET, _AVA_COLLAPSE + _AVA_IMPACT]},
            # 14 Eki (3): önceki "the snow wall buries a whole row of houses up to their roofs" (beyaz üstüne beyaz)
            # 30 Eki (2), Bahadır: önceki "the snow wall tears a wooden balcony and its staircase off a chalet and
            # the dark timbers crash into the street" (farklılık 2: A6)
            "B2": {"text": "the snow wall slams into a chalet and shoves the whole timber house off its foundation",
                   "terms": [_AVA_CHALET, _AVA_SWEEP + _AVA_IMPACT]},
            "B3": {"text": "the snow blast topples a wooden church bell tower across the street",
                   "terms": [_AVA_TOWER, _AVA_TOPPLE]},
            "B4": {"text": "the snow wall crashes into a hillside retaining wall and the stones tumble out",
                   "terms": [_AVA_STONEWALL, _AVA_COLLAPSE + _AVA_TOPPLE]},
            # 14 Eki, Bahadır: pencere yerine büyük ahşap cephe. Önceki: "the snow cloud blows the windows out of a
            # long wooden building"
            "B5": {"text": "the snow blast rips the entire front wall off a long wooden chalet and the dark timber "
                           "beams fly outward",
                   "terms": [_AVA_FACADE, _AVA_RIP + _AVA_BLOWOUT + _AVA_FLY]},
            "B6": {"text": "the snow wall carries a wooden shed off its base and breaks it apart",
                   "terms": [_AVA_SHED, _AVA_SWEEP + _AVA_COLLAPSE]},
        },
        # 14 Eki (3) sınıflar: ahşap kulübe (A5,B6), dağ evi bütün yapı (A2,B6); çatı/kule (A3,B3); taş yapı (A4 taş
        # ahır: B1 taş dağ evi, B4 istinat duvarı); dağ evi duvarı/cephe (A1 kütükler duvara, A6 balkon cephesi: B1
        # kalkan duvarı, B5 ön duvar); balkon (A6,B2)
        # 17 Eki, Bahadır (temizlik turu, madde 1): kod yedeğinin kelime sınırına sığmadığı 6 çift de hariç (kilit
        # cümle 29 + uzun A/B çifti + en kısa insan cümlesi toplam 70'i aşıyordu; GPT iki denemede kalırsa üretim
        # duruyordu). Beat silinmedi.
        "excluded_pairs": {("A1", "B1"), ("A1", "B5"), ("A2", "B6"), ("A3", "B3"), ("A4", "B1"), ("A4", "B4"),
                           ("A5", "B6"), ("A6", "B1"), ("A6", "B2"), ("A6", "B5"),
                           ("A2", "B2"), ("A2", "B5"), ("A4", "B5"), ("A5", "B5")},
        # 30 Eki: A1+B2 köy kenarı terasında 175'e sığmamıştı ve dışlanmıştı; 30 Eki (2) yeni B2 ile sığıyor, dışlama kalktı.
        # 30 Eki (3), Bahadır: (A4, B2) ve (A5, B2) bütçe dışlamaları da kalktı (yeni B2 sığıyor); (A2, B2) anlam
        # yüzünden duruyor (dağ evi iki kez temelinden kopar)
        "excluded_views": {},
        "excluded_spots": {"A3": {"Balcony of a chalet at the edge of the village"},
                           "A6": {"Balcony of a chalet at the edge of the village"},
                           "B2": {"Balcony of a chalet at the edge of the village"},
                           "B3": {"Balcony of a chalet at the edge of the village"}},
    },
    AVALANCHE_SKI: {
        "slice_2": {
            # 14 Eki (3): önceki "the avalanche front mows down a row of ski-lift towers, one after another" (uzak)
            "C1": {"text": "the avalanche slams into the lodge's wooden ski-storage shed and its dark planks burst "
                           "outward",
                   "terms": [_AVA_HUT, _AVA_COLLAPSE + _AVA_BLOWOUT + _AVA_FLY + _AVA_IMPACT]},
            # 14 Eki (3): önceki "the snow wall shatters a glass-fronted lodge entrance" (küçük/cam)
            "C2": {"text": "the snow wall smashes the lodge's wooden entrance porch and its dark beams collapse",
                   "terms": [_AVA_PORCH, _AVA_COLLAPSE + _AVA_SHATTER + _AVA_RIP]},
            # 14 Eki (3): önceki "the avalanche rips the wooden terrace railing off the lodge and sweeps it away" (ince)
            "C3": {"text": "the avalanche rips the wooden terrace deck off the lodge and the dark planks fly",
                   "terms": [_AVA_DECK, _AVA_RIP + _AVA_SWEEP + _AVA_FLY + _AVA_LIFT_UP]},
            # 14 Eki (3): önceki "the snow blast flattens a line of wooden snow barriers and orange safety fences"
            # 30 Eki (2), Bahadır: önceki "the avalanche smashes a wooden snack cabin by the slope and its dark boards
            # scatter" (farklılık 2)
            "C4": {"text": "the avalanche smashes into a wooden snack cabin by the slope and flattens it",
                   "terms": [_AVA_HUT, _AVA_FLATTEN + _AVA_COLLAPSE + _AVA_IMPACT]},
            # 14 Eki (3): önceki "the avalanche hits a stone chairlift station and its upper wall breaks apart" (uzak)
            "C5": {"text": "the avalanche hits a stone service building and its wall bursts apart",
                   "terms": [_AVA_STONEBUILDING, _AVA_COLLAPSE + _AVA_BLOWOUT]},
            # 14 Eki, Bahadır: çam ormanı (beyaz üstüne beyaz) yerine koyu kütük yığını. Önceki: "the avalanche
            # rolls through a grove of pines and snaps them like matchsticks"
            # 30 Eki (2), Bahadır: önceki "the avalanche shoves a stack of dark timber logs down the slope into the
            # lodge wall" (hasarsız temas). 30 Eki (3): çığda araç yok, ikinci metin ("...hurls a parked snow groomer
            # into the lodge wall and the wall caves in") çıktı
            "C6": {"text": "the avalanche slams into the ski lodge and caves in its whole ground floor",
                   "terms": [_AVA_LODGE_TARGET + ("ski lodge", "ground floor"), _AVA_IMPACT, _AVA_COLLAPSE]},
        },
        "slice_3": {
            # 14 Eki, Bahadır: pencere yerine büyük ahşap cephe. Önceki: "a second surge buries the lodge's ground
            # floor, snow bursting through the windows"
            "D1": {"text": "a second surge slams into the lodge and its whole wooden front bursts open, beams and "
                           "planks flying",
                   "terms": [_AVA_FACADE, _AVA_BLOWOUT + _AVA_COLLAPSE + _AVA_RIP + _AVA_FLY]},
            "D2": {"text": "the snow wall tears a wooden annex off the lodge and carries it downhill",
                   "terms": [_AVA_SHED, _AVA_SWEEP]},
            # 14 Eki (2), false reject taraması: "roof deck flying aside"
            "D3": {"text": "the avalanche lifts the lodge's roof deck and tosses it aside",
                   "terms": [_AVA_ROOF, _AVA_LIFT_UP + _AVA_FLY]},
            # 14 Eki, Bahadır: ince çelik ışık kulesi yerine ahşap kiralama kulübesi. Önceki: "the snow blast knocks
            # over a floodlight tower and its steel frame crashes down"
            "D4": {"text": "the snow blast smashes through a wooden ski-rental cabin beside the slope and its dark "
                           "planks scatter",
                   "terms": [_AVA_HUT, _AVA_SHATTER + _AVA_COLLAPSE + _AVA_FLY]},
            # 14 Eki (3): önceki "the avalanche sweeps a small wooden hut off its base and breaks it up" ("small")
            # 30 Eki (2), Bahadır: önceki "the avalanche sweeps a wooden ski-rental cabin off its base and breaks its
            # dark planks apart" (farklılık 2: D4). Teleferik istasyonu çatısı (†, *): sadece köy kenarı terasında
            "D5": {"text": "the snow surge rips the roof off the chairlift station and hurls it down the slope",
                   "terms": [_AVA_ROOF + ("station", "lift station", "chairlift station"),
                             _AVA_RIP + _AVA_FLY + _AVA_HURL]},
            # 14 Eki (3): önceki "the snow cloud engulfs the chairlift cables and a cable pylon topples" (ince)
            "D6": {"text": "the snow surge crashes through the lodge's side wall and dark timber beams burst out",
                   "terms": [_AVA_FACADE, _AVA_BLOWOUT + _AVA_COLLAPSE + _AVA_FLY + _AVA_IMPACT]},
        },
        # 14 Eki (3) sınıflar: ahşap kulübe/ek bina (C1 kayak deposu, C4 büfe: D2 ek bina, D4 ve D5 kiralama kulübesi);
        # loca cephesi/duvarı (C2 giriş sundurması, C6 kütükler duvara: D1 ön cephe, D6 yan duvar); döşeme (C3 teras
        # döşemesi, D3 çatı döşemesi). C5 taş servis binasının eşi yok.
        "excluded_pairs": {("C1", "D2"), ("C1", "D4"), ("C1", "D5"), ("C2", "D1"), ("C2", "D6"), ("C3", "D3"),
                           ("C4", "D2"), ("C4", "D4"), ("C4", "D5"), ("C6", "D1"), ("C6", "D6")},
        "excluded_views": {},
        "excluded_spots": {"C3": {"Terrace at the edge of the village", "Terrace of the lift station"},
                           "D3": {"Balcony of a chalet at the edge of the village", "Terrace of the lift station"},
                           # 30 Eki (2): D5 teleferik istasyonu çatısı (†, *)
                           "D5": {"Balcony of a chalet at the edge of the village", "Terrace of the lift station"}},
    },
    AVALANCHE_FOREST: {
        "slice_2": {
            "E1": {"text": "the avalanche front hurls snapped pine trunks into a row of wooden cabins",
                   "terms": [_AVA_TREE + _AVA_LOGS, _AVA_CABIN, _AVA_HURL]},
            # 14 Eki (3): önceki "the snow cloud swallows a stand of tall pines whole, their tops whipping flat"
            "E2": {"text": "the avalanche slams a wall of snapped dark pine trunks into a wooden cabin and its side "
                           "bursts open",
                   "terms": [_AVA_TREE + _AVA_LOGS, _AVA_CABIN, _AVA_HURL + _AVA_BLOWOUT + _AVA_COLLAPSE]},
            # 14 Eki (3): önceki "the avalanche sweeps a wooden footbridge off its piers" (uzak)
            "E3": {"text": "the avalanche rams a stone farmhouse's barn door and the dark planks burst inward",
                   "terms": [_AVA_BARNDOOR, _AVA_BLOWOUT + _AVA_COLLAPSE + _AVA_IMPACT]},
            "E4": {"text": "the snow wall tears a woodshed apart and scatters the logs",
                   "terms": [_AVA_SHED + _AVA_LOGS, _AVA_RIP + _AVA_COLLAPSE + _AVA_HURL]},
            # 14 Eki (2), false reject taraması: "sending its roof flying off"
            "E6": {"text": "the snow blast peels the roof off a cabin",
                   "terms": [_AVA_ROOF, _AVA_RIP + _AVA_LIFT_UP + _AVA_FLY]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "E7": {"text": "the avalanche smashes through the front of a stone farmhouse and its roof caves in",
                   "terms": [_AVA_FARMHOUSE, _AVA_IMPACT + _AVA_COLLAPSE + _AVA_SHATTER]},
        },
        "slice_3": {
            "F1": {"text": "a second surge slams into the cabins and their walls burst outward",
                   "terms": [_AVA_CABIN, _AVA_COLLAPSE + _AVA_BLOWOUT]},
            # 14 Eki (3): önceki "the snow wall buries a wooden cabin to the roofline" (gömülme)
            "F2": {"text": "the snow blast rips a cabin's wooden porch and front steps off and sends them flying",
                   "terms": [_AVA_PORCH + _AVA_STAIRS, _AVA_RIP + _AVA_FLY + _AVA_LIFT_UP + _AVA_SWEEP]},
            "F4": {"text": "the snow blast knocks over a wooden water tower",
                   "terms": [_AVA_WATERTOWER, _AVA_TOPPLE]},
            "F5": {"text": "the snow cloud blows the front off a barn and the hay bursts out",
                   "terms": [_AVA_BARN + _AVA_HAY, _AVA_RIP + _AVA_BLOWOUT]},
            # 14 Eki (3): önceki "the avalanche sweeps a row of fences and a footbridge railing away" (ince)
            "F6": {"text": "the snow wall flattens a long wooden barn and the dark boards scatter",
                   "terms": [_AVA_BARN + ("building", "shed"), _AVA_FLATTEN + _AVA_COLLAPSE + _AVA_FLY]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "F7": {"text": "the avalanche front sweeps a wooden cabin off its base and breaks it apart",
                   "terms": [_AVA_CABIN, _AVA_SWEEP + _AVA_COLLAPSE + _AVA_HURL]},
        },
        # 14 Eki (3) sınıflar: ahşap kabin/ahır (E1, E2, E4: F1, F2, F5, F6); ağaç gövdesi (E1, E2: F3); taş çiftlik
        # evi (E3, E5: F3); ahır (E3 ahır kapısı: F5, F6). E6 (kabin çatısı) çatı sınıfı, F'de çatı yok.
        # 17 Eki (temizlik turu): F3 (uzak vadi tabanı) çıktı; F3 çiftleri onunla gitti. 18 Eki (2): E5 çıktı (yerine E7
        # taş çiftlik evi), F7 yeni
        "excluded_pairs": {("E1", "F1"), ("E1", "F2"), ("E1", "F5"), ("E1", "F6"),
                           ("E2", "F1"), ("E2", "F2"), ("E2", "F5"), ("E2", "F6"),
                           ("E3", "F5"), ("E3", "F6"),
                           ("E4", "F1"), ("E4", "F2"), ("E4", "F5"), ("E4", "F6"),
                           ("E1", "F7"), ("E2", "F7"), ("E4", "F7")},   # 18 Eki (2): F7 ahşap kabin
        "excluded_views": {},
        "excluded_spots": {"E6": {"Balcony of a chalet at the edge of the village"}},
    },
    # ── 🏚️ Deprem (TASLAK, 14 Eki, Bahadır). Maddeler Bahadır'ın metni birebir (onaylı düzeltmeler: Q2 yıkım fiili, R3
    # yapı teması, T2 "toward us"). Çöken bina her zaman konut. (*) yüksek açı gerektirir: sadece çatı terasında, yüksek
    # kat balkonunda seçilmez. Yasak çiftler: aynı yapı/görüntü iki dilimde yok.
    EARTHQUAKE_APARTMENT: {
        "slice_2": {
            "P1": {"text": "the upper floors pancake down onto the lower ones and a wall of dust surges across the street",
                   "terms": [_EQ_UPPER, _EQ_FLOORS, _EQ_FALLV]},
            "P2": {"text": "the whole front wall of the block peels off and crashes onto the street",
                   "terms": [_EQ_FRONT, _EQ_PEEL + _EQ_FALLV]},
            "P3": {"text": "the neighboring apartment block leans and its side wall collapses",
                   "terms": [_EQ_NEXTDOOR, _EQ_BUILDING, _EQ_LEAN]},
            "P4": {"text": "a huge concrete slab from the collapsing block slams into the road and breaks it apart",
                   "terms": [_EQ_SLAB, _EQ_ROAD, _EQ_IMPACT]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
        },
        "slice_3": {
            "Q1": {"text": "the building next door crumbles floor by floor into the same dust cloud",
                   "terms": [_EQ_NEXTDOOR, _EQ_BUILDING, _EQ_FALLV]},
            # 30 Eki, Bahadır (Aşama B): Q2 metni değişti, kod aynı. Önceki "the dust wave rolls down the street and the
            # upper floors of the apartment blocks opposite cave in" (atmosferik, kontrast 2). Q1 ve Q5 değişmedi: ilk
            # metinler ("cars") depremin yasak kelimesine, 30 Eki (2) ikinci metinler deprem kurallarına takıldı (Q1
            # "a huge section of the facade...": büyük yapı nesnesi yok, zorunlu lint; Q5 "concrete balconies": balkon yok)
            "Q2": {"text": "the corner of the block across the street breaks away and collapses onto the road",
                   "terms": [_EQ_CORNER + ("corner of the block",), _EQ_PEEL + _EQ_FALLV]},
            "Q3": {"text": "a row of low houses beside the block is flattened under falling concrete",
                   "terms": [_EQ_HOUSES, _EQ_FALLV]},
            "Q4": {"text": "a second apartment block across the street tilts and falls into the dust",
                   "terms": [_EQ_OTHER, _EQ_BUILDING, _EQ_LEAN]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "Q5": {"text": "the top floors of the apartment block across the street collapse straight down",
                   "terms": [("top floors", "top floor", "upper floors", "upper floor", "top storeys", "top storey",
                              "upper storeys",
                              # 18 Eki (2) kuru deneme: "the upper levels collapse" tanınmıyordu
                              "upper levels", "upper level", "top levels", "top level", "upper stories", "top stories",
                              "upper storey"), _EQ_FALLV],   # bileşik terimler (Q2 "upper floors" tek yer)
                   "unless": _EQ_DUST},   # eski sıkı kapı raporu: tozlu üst kat çökmesi Q2'dir
        },
        # komşu blok (P3 eğilir, yan duvarı çöker: Q1 yan bina, Q4 eğilip düşen ikinci blok); toz dalgası (P1,Q2)
        # 18 Eki (2): üst katlar çöker iki kez (P1: Q5)
        "excluded_pairs": {("P3", "Q1"), ("P3", "Q4"), ("P1", "Q2"), ("P1", "Q5")},
        "excluded_views": {},
        "excluded_spots": {"P2": {"High-floor balcony across the street"}, "Q4": {"High-floor balcony across the street"}},
    },
    EARTHQUAKE_OLD_STREET: {
        "slice_2": {
            "R1": {"text": "the facade of the nearest old stone house slides off in one piece and crashes down",
                   "terms": [_EQ_FRONT, _EQ_PEEL + _EQ_FALLV]},
            "R2": {"text": "the stone walls of two houses fold inward and their roofs fall in",
                   "terms": [_EQ_WALLS + _EQ_HOUSES, _EQ_FALLV, _EQ_ROOF],
                   "unless": _EQ_CHIMNEY},   # 30 Eki: eski sıkı kapı raporu: çatıdan düşen baca T3'tür
            # 30 Eki (2), Bahadır: önceki R3 "a thick dust cloud pours down the narrow street as the stone houses keep
            # falling" (atmosferik, kontrast 2). İlk öneri ("a stone arch...") "arch" kuralına takılmıştı
            "R3": {"text": "a two-story stone house folds in on itself and its stones spill across the street",
                   # kendi içine çöker + taşları saçılır (R1 cephe kayması, R4 köşe evi cümleleri R3 sayılmasın)
                   "terms": [_EQ_HOUSES + ("stone house",), ("fold", "folds in", "in on itself", "implode"), _EQ_RUBBLE]},
            "R4": {"text": "a corner stone house crumbles and its rubble spreads across the junction",
                   "terms": [_EQ_CORNER, _EQ_HOUSES + _EQ_RUBBLE, _EQ_FALLV + _EQ_SPREAD]},
        },
        "slice_3": {
            "T1": {"text": "the next house in the row caves in and the dust cloud grows",
                   # 18 Eki (2) kuru deneme: "the adjacent building collapses" (eski sokakta bina = ev) tanınmıyordu
                   "terms": [_EQ_NEXTONE, _EQ_HOUSES + ("building", "stone building"), _EQ_FALLV],
                   "unless": _EQ_CHIMNEY},   # 30 Eki: yan eve düşen baca T3'tür (eski sıkı kapı raporu)
            # 30 Eki, Bahadır (Aşama B): T3, T4 metni değişti, kodlar aynı. Önceki T3 "the rubble heap of a fallen
            # house slides out into the street" (kontrast 2), T4 "the roof of a stone house falls in and its walls
            # collapse into the street" (farklılık 2: R2)
            "T3": {"text": "a heavy stone chimney topples off a roof and smashes through the house next door",
                   "terms": [_EQ_CHIMNEY, _EQ_FALLV + _EQ_IMPACT]},
            "T4": {"text": "the front wall of a stone house bursts outward into the street",
                   # dışa patlama fiili (R1 cephe kayması cümleleri T4 sayılmasın)
                   "terms": [_EQ_FRONT + _EQ_WALLS, ("burst", "outward", "outwards", "blow out", "blows out", "blew out",
                                                     "explode", "bulge", "push out", "pushed out", "blast out",
                                                     "blasts out", "punch out", "punches out")]},
            # 18 Eki (2), Bahadır (Parti 2): yeni beat'ler (≤16 kelime)
            "T5": {"text": "the upper floor of a stone house slides off and crashes onto the street below",
                   "terms": [("upper floor", "upper storey", "top floor", "top storey", "floor", "storey"),
                             _EQ_PEEL + _EQ_FALLV]},   # nesne kat (T4 çatı/T1 ev cümlelerini almasın)
            "T7": {"text": "a stone house across the street collapses sideways in a huge wall of dust and rubble",
                   "terms": [_EQ_HOUSES, _EQ_FALLV + _EQ_LEAN, _EQ_SIDEWAYS, _EQ_DUST + _EQ_RUBBLE]},
        },
        # çatı içe göçer (R2,T4); toz bulutu (R3,T1); moloz sokağa yayılır (R4,T3)
        # 18 Eki (2): cephe/üst kat kayar (R1: T5), toz ve moloz (R3, R4: T7)
        "excluded_pairs": {("R2", "T4"), ("R3", "T1"), ("R4", "T3"), ("R1", "T5"), ("R3", "T7"), ("R4", "T7"),
                           ("R1", "T4")},   # 30 Eki (2), Bahadır: cephe iki kez (R1 kayar, T4 dışa patlar)
        "excluded_views": {},
        "excluded_spots": {"R1": {"High-floor balcony across the street"}},
    },
    # ── ☄️ Meteor (TASLAK, 29 Eki (2), Bahadır): yeni kurgu, maddeler Bahadır'ın metni birebir. Havuza girmeyenler
    # (METEOR_HELD_BEATS): W2 ve X1 hasar fiili yok (kural 4), W3 "awnings" ve X3 "fences" kalıcı havuz lintinde ince
    # hedef. Eski M/N havuzu RETIRED_BEATS'te.
    METEOR: {
        "slice_2": {
            "W1": {"text": "the shockwave hits the shore, snapping palm trees and ripping roof tiles off the villas",
                   "terms": [_MET_PALM, _MET_ROOFTILE]},
            # 29 Eki (3), Bahadır: yeni metin (önceki "...engulfs the seafront houses": hasar fiili yoktu)
            "W2": {"text": "a ring of white steam and spray races ashore and flips the cars on the seafront road",
                   "terms": [_MET_STEAM, _MET_CAR]},
            # 29 Eki (3), Bahadır: yeni metin (önceki "...pergolas and awnings...": ince hedef)
            "W3": {"text": "the blast rips the sunbeds off the villa terraces and smashes them into the pools",
                   "terms": [_MET_SUNBED, _MET_POOL]},
            # 6 Kas (2), Bahadır: birebir, DENEME (TRIAL_BEATS). W2 ("flips the cars") bunlar eklendikten sonra PASİF
            "W5": {"text": "the shockwave blasts the palm trees along the promenade flat",
                   "terms": [_MET_PALM, _MET_PROMENADE]},
            "W6": {"text": "the blast tears the roofs off the beach bars along the promenade",
                   "terms": [_MET_ROOFTILE, _MET_BAR]},
        },
        "slice_3": {
            # 29 Eki (3), Bahadır: "knocking down" -> "knocking over" (hasar listesinde knock over)
            "X3": {"text": "white, foaming seawater bursts into the villa gardens right below, knocking over the garden "
                           "walls",
                   "terms": [_MET_GARDEN, _MET_WALL]},
            # 29 Eki (3), Bahadır: yeni metin (önceki "...pours across the promenade": hasar fiili yoktu)
            "X1": {"text": "the falling water column crashes onto the promenade as a white, foaming flood, smashing the "
                           "beach kiosks",
                   "terms": [_MET_FLOOD, _MET_PROMENADE]},
            "X2": {"text": "a white, steaming surge floods the coastal road and shoves parked cars into the villa walls",
                   "terms": [_MET_SURGE, _MET_CAR]},
            "X4": {"text": "white surf bursts over the seawall and smashes the beach bars and loungers into the road",
                   "terms": [_MET_SURF, _MET_BAR]},
        },
        # Aynı nesne iki dilimde (29 Eki (3), Bahadır): araba (W2: X2), şezlong (W3: X4). Sığma (Bahadır kararı): W2+X1
        # (17 + 17 kelime) O1 + öğle/kapalı ışıkta 205'i 1 kelime aşıyordu
        # 6 Kas (2): plaj barı (W6: X4), aynı kural
        "excluded_pairs": {("W2", "X2"), ("W3", "X4"), ("W2", "X1"), ("W6", "X4")},
        "excluded_views": {},
        "excluded_spots": {},
    },
    # ── 🗽 Özgürlük Anıtı hortumu (4 Kas 2026, Bahadır, B4/B5): maddeler Bahadır'ın metni birebir; özne ("the
    # tornado") cümle olsun diye başta (C5 kendi öznesiyle). Kabul listesinden (B12) geçmeyenler havuzda değil:
    # LIBERTY_HELD_BEATS (B4 "railing", B6 "fence": havuz lintinde ince hedef; C5 puanı 3'ün altında).
    LIBERTY: {
        "slice_2": {
            "B1": {"text": "the tornado tears the roof off the ferry terminal and hurls the metal sheets across the road",
                   "terms": [("roof", "roofs", "roofing", "terminal", "ferry terminal"), _TEAR + _FLING + ("rip off",),
                             ("sheet", "sheets", "metal")]},
            "B2": {"text": "the tornado rips the tall park trees out by the roots and throws them across the lawn",
                   "terms": [("tree", "trees"), _UPROOT + _FLING + ("root", "roots")]},
            "B3": {"text": "the tornado smashes the waterfront café pavilion apart and flings its walls into the street",
                   "terms": [("café", "cafe", "pavilion"), ("smash", "shatter", "break", "broke", "tear", "tore", "rip",
                                                            "apart") + _FLING]},
            # 4 Kas (2), Bahadır: B4 ve B6 yeni metin (ilk hâlleri lint'e takıldı: railing, fence), DENEME
            "B4": {"text": "the tornado shoves the {vehicle} across the road and slams it into the seawall",
                   "terms": [_HIT + ("shove", "push"), ("seawall", "sea wall", "wall")]},
            "B6": {"text": "the tornado shoves a city bus across the road and slams it into the side of the ferry "
                           "terminal",
                   "terms": [("bus", "buses", "city bus"), _HIT + ("shove", "push"), ("terminal", "ferry terminal")]},
            "B5": {"text": "the tornado strips the scaffolding off a building front and throws it into the street",
                   "terms": [("scaffolding", "scaffold"), _TEAR + _FLING + ("strip",)]},
        },
        "slice_3": {
            "C1": {"text": "the tornado crosses onto the avenue directly below the camera, tearing out the street trees "
                           "and blasting debris against the building fronts",
                   "terms": [("tree", "trees", "street trees"), ("debris",), _TEAR + ("blast",)]},
            "C2": {"text": "the tornado tears the entire roof off the low brick building below and hurls it across the "
                           "avenue",
                   "terms": [("roof", "roofs", "roofing"), _TEAR + _FLING + ("rip off",)]},
            "C3": {"text": "the tornado tips a delivery truck onto its side in the middle of the avenue and drags it along",
                   "terms": [("truck", "delivery truck", "lorry"), _TIP + _DRAG]},
            "C4": {"text": "the tornado collapses the front wall of the old waterfront warehouse into the street",
                   "terms": [("warehouse", "front wall", "wall"), ("collapse", "topple", "crumble", "fall", "fell",
                                                                   "cave", "give way", "gives way")]},
            "C6": {"text": "the tornado drives the {vehicle} along the avenue and slams it into the building corner below",
                   "terms": [_HIT + ("drive", "drove", "driven"), ("building", "corner", "building corner")]},
        },
        # B5 çift dışlamaları (Bahadır): (B4, C6) aynı araç iki kez itiliyor, (B6, C3) iki ağır araç üst üste.
        # 4 Kas (2): (B2, C1) iki dilimde de ağaç sökülüyor
        # 4 Kas (3), Bahadır: (B1, C2) iki dilimde de çatı söküp fırlatma; C6 sadece B5 ile (büyük 4-9s olaylarından
        # sonra tek araçlık final antiklimaks: B1 B2 B3 B6 dışlı, B4 zaten dışlı)
        "excluded_pairs": {("B4", "C6"), ("B6", "C3"), ("B2", "C1"),
                           ("B1", "C2"), ("B1", "C6"), ("B2", "C6"), ("B3", "C6"), ("B6", "C6")},
        "excluded_views": {},
        "excluded_spots": {},
    },
}
# 4 Kas (B12): kabul listesinden geçmeyen Özgürlük Anıtı maddeleri (havuza girmedi; Bahadır kararı bekler). Metin birebir.
# 4 Kas (2): B4 ve B6 yeni metinle havuzda; ilk hâlleri LIBERTY_RETIRED_TEXTS'te
LIBERTY_RETIRED_TEXTS = {
    "B4": ("the tornado shoves the {vehicle} sideways across the road and into the seawall railing",
           "havuz lintinde ince hedef: railing"),
    "B6": ("the tornado shoves a city bus sideways across the road and slams it into the park fence",
           "havuz lintinde ince hedef: fence"),
}
LIBERTY_HELD_BEATS = {
    "C5": ("a wall of debris swallows the entire waterfront road below the camera",
           "puan: kontrast 2, çizilebilirlik 2 (somut hedef yok, enkaz bulutu toz gibi çizilir; 17 Eki E3 dersi)"),
}
# 4 Kas (2): Bahadır'ın çift dışlamaları excluded_pairs'te (B4, B6 havuza girdi); bekleyen yok
LIBERTY_HELD_PAIRS: dict = {}
# 6 ölçüt puanı (büyüklük, kontrast, yakınlık, çizilebilirlik, aksiyon, farklılık); havuzdakilerin hepsi en az 3
LIBERTY_BEAT_SCORES = {"B1": (4, 4, 3, 4, 5, 4), "B2": (4, 3, 4, 4, 5, 4), "B3": (4, 4, 4, 4, 5, 4),
                       "B4": (4, 4, 4, 4, 5, 4), "B5": (3, 3, 4, 3, 4, 4), "B6": (5, 4, 4, 4, 5, 4),
                       "C1": (5, 4, 5, 4, 5, 3), "C2": (5, 4, 4, 4, 5, 4), "C3": (4, 4, 4, 4, 5, 4),
                       "C4": (4, 4, 3, 4, 5, 4), "C5": (4, 2, 4, 2, 3, 3), "C6": (4, 4, 4, 4, 5, 3)}

# 6 Kas 2026, Bahadır (KİLİT, Aşama 0): sel 3249de8 hâline döndü (4 Kas 02:00, 8/10 videonun kodu). 4 Kas'ta eklenenler
# PASİF, silinmedi; hiçbir üretim yolu okumaz. Tek istisna A1 ({vehicle} boşluk düzeltmesi, Seçim satırı/GPT mesajı).
FLOOD_4KAS_PASSIVE_TEXTS = {
    "V11": "the {vehicle} is swept up onto the sidewalk and slammed against a stone wall",
    "D10": "the current shoves parked cars into a shopfront in the street right below the camera and its wall caves in",
    "D12": "the current piles a row of parked cars against the front of a shop in the street right below the camera",
    "D13": "the street right below the camera becomes a fast brown river and the {vehicle} is carried away toward the "
           "intersection",
    "D14": "the current shoves a city bus into a shopfront right below the camera",
    "D17": "the surge tips a city bus onto its side in the street right below the camera and pushes it along",
    "D18": "the surge slams the {vehicle} into the shopfront right below the camera",
}
FLOOD_4KAS_PASSIVE_PAIRS = {"added": {("V1", "D13"), ("V9", "D13"), ("V9", "D12"), ("V2", "D13")},
                            "removed": {("V11", "D10"), ("V11", "D12"), ("V11", "D14"), ("V11", "D15"), ("V11", "D16"),
                                        ("V11", "D13")}}
FLOOD_4KAS_PASSIVE_WATER = "Water rises past the car windows and races toward the camera."

# Olay -> seçilemeyen beat'ler (havuzda ve lint'te durur, çift seçiminde yok). 29 Eki (2): meteor [DALGA] bayrağı
# kaldırıldı; mekanizma boş.
# 3 Kas 2026, Bahadır (toplu düzeltme, Aşama 2): kilitsiz olaylarda zayıf öğeler PASİF (silinmedi). Kilitli olaylara
# (LOCKED_EVENTS) dokunulmaz.
#   sel D2 (lamba direği), D4 (çöp konteyneri), V4 (4-9s: lamba direği, ince hedef)
#   dev dalga W2 (lamba direği), W6 (alçak duvar), W8 (çöp konteyneri), T6 (4-9s: lamba direği)
#   cephe N4 (duman ve ateş tırmanır, kalıcı hasar yok: antiklimaks), M6 (4-9s: ön cam + fren: ince hedef, antiklimaks)
# 3 Kas 2026, KİLİT İSTİSNASI (tek seferlik, Bahadır onaylı): kilitli iki olayda birer zayıf öğe PASİF (silinmedi):
#   helikopter G7 (buhar finali), volkan bombaları T5 ("crater of sparks"). Kilitli olaylarda başka pasif öğe yok;
#   orman L4 aynen kalır. LOCKED_PASSIVE_EXCEPTION testle kilitli (tests/test_toplu_3kas.py).
# 3 Kas (sel su kontrolü), Bahadır: V3 ve D8 (kaldırma + dönme: araç şekil değiştiriyor), V5 (4-9s'de yan yatmaya
#   yetecek su yok), V6 ve V7 ("crumples": yerine V9, V10), V8 (tuğla duvar çöker; yerine V11), D3 (uproot), D9 ("bursts
#   through": duvar delme) PASİF. D10 aktif (9-15s ikinci dalga çöküşü açıklıyor)
# 3 Kas (sel doğrulama ayarı), Bahadır: dev dalga T4 PASİF (kaldırma + ezilme: araç şekil değiştiriyor); T8, W3, W9 aktif
# 3 Ara 2026, Bahadır (zayıf beat ve araç temizliği, madde 1, GENEL ARAÇ KURALI): aktif modlarda bir araç ancak GÖRÜNÜR
#   bir güçle hareket eder (su sürükler, zemin altından çöker, hortum/bulut/alev açıkça temas eder). shoved, pushed,
#   slides, slide, skids, spins, flips, tips over, rolls, tossed, crashes into, swerves into fiilleriyle araç anlatan
#   öğeler PASİF (sel hariç; hit metinlerinden gelenler aynen, raporlandı). Bu dosyada: karaya vurur C4 (slides), dev
#   dalga T3 (shoved along), heyelan sokak H1 (shoved) H5 (tips over), yamaç R1 (shoved) R5 (tips over), köy K6 (shoved),
#   helikopter F6 (swerves into). Kilitli olaylar (karaya vurur, köy, helikopter) bu talimatla bilerek değişti. Lint:
#   tests/test_zayif_beat_3ara.py (VEHICLE_VERBS)
DISABLED_BEATS: dict[str, set[str]] = {
    FLOOD: {"D2", "D4", "V4", "V3", "V5", "V6", "V7", "V8", "D3", "D8", "D9"},
    # 6 Kas: W9 (ikinci araç riski)
    # 6 Kas (2): T1 (araç havaya kalkar, fırlar)
    # 11 Kas (B3, B4), Bahadır: W3 (ağaç), W4 (büfe) zayıf final; yerine W10-W12 yapısal final. Hit kontrolü: W3'ün tek
    # üretimi 4 Eki 10:25 (dükkân sokağı, balkon; seawall yok), 13 Eki 247K açıklaması "wave cleared the sea wall": eşleşmez.
    # W4 hiçbir tamamlanmış üretimde yok. T5 AKTİF: tek tamamlanmış üretimi 4 Eki 10:16 (seawall) 13 Eki 247K adayı,
    # paylaşım-üretim bağı yok (karar Bahadır'da)
    # 11 Kas 2026 (2), Bahadır (0c): T5 PASİF (araç yan yatar; 13 Eki 247K eşleşmesi belirsizdi, karar Bahadır'ın)
    # 11 Kas (5), Bahadır: W1 (park araç sırası) ve W5 (otobüs) orta dilimin araç maddeleriyle aynı tür: PASİF
    TIDAL: {"W2", "W6", "W8", "T6", "T4", "W9", "T1", "W3", "W4", "T5", "W1", "W5",
            "T3"},   # 3 Ara (araç kuralı)
    FACADE_FIRE: {"N4", "M6"},
    # 6 Kas (2), Bahadır (kalan havuz temizliği): sokak H3 (döner); yamaç R3, R6 (döner). Sokak H4 (ezer) AKTİF: H6 bütün aktif M
    # beatlerle dışlı, gerçekte seçilemiyor; H4 de gitse 4-9s gerçek havuz 3 kalırdı (en az 4 kuralı, cadde P4 emsali)
    MUDSLIDE: {"H3", "H1", "H5"},   # 3 Ara (araç kuralı): H1, H5
    # 3 Ara (araç kuralı): R1, R5. S7 (taş ve çamur duran kamyonu iter) araç kuralına takılmaz ama R5 pasif olunca hiç
    # eşi kalmadı ((R1,S7) (R2,S7) (R4,S7) "araç iki kez" dışlı): seçilemediği için pasif sayıldı
    SLOPE: {"R3", "R6", "R1", "R5", "S7"},
    # 6 Kas 2026, Bahadır (havuz temizliği): dönen, takla atan, havaya kalkan, fırlatılan aracı Seedance şekil değiştirerek
    # çiziyor (3-5 Kas videoları); küçük final antiklimaks. Ateş hortumu T6 (araç döner), U10 (küçük final), T5 (ters döner),
    # U6 (römork savrulur). T5 ve U6 15 Eki 10,7K videosunda geçmiş olabilir, hit değil: Bahadır pasif dedi. Kilitten ÖNCE
    # pasif (kilit baseline'ı bu hâl, kilit istisnası değil). T4, U11 (5 Kas 9/10) aynen.
    FIRE_TORNADO: {"T5", "T6", "U6", "U10", "T1"},   # 11 Kas (2): + T1
    # Kül bulutu Q2: ince cam hedefi, tozda kayboluyor (hit değil: hit P2+Q1 yamaç terası). Çatı terası ve balkonda 9-15s'te
    # Q1 Q4 Q5 kalır (Q3, Q6 orada dışlı), 2 derinlikte 8/646 sırada aday biter: BEAT_BLOCK_FALLBACK_EVENTS'te (Bahadır kararı)
    # 6 Kas (2): P6 (sac çatılar uçar), Q6 (arabalar takla atar); yerine Q7, Q8 deneme
    # 11 Kas (A4), Bahadır: P1, P3, P5 bulutu 4-9s'te zaten kasabanın içinde (karşı evler, çatılar, sokak) gösteriyor; yeni
    # açılış E'de bulut ilk evlere doğru iniyor. Hiçbiri 100K+ hit'te yok (hit'ler P2+Q1, P2+Q5). P2 hit (aktif), P4 aktif
    PYROCLASTIC: {"Q2", "P6", "Q6", "P1", "P3", "P5"},
    # Hortum marina Y5: araç havalanır, suya fırlar. 6 Kas (2): Z7 (pergola havaya kalkar)
    # 1 Ara 2026 (büyük çeşitlilik, Bahadır): kayan araç Y1, Y3; eş anlamlı nokta (kafe çatısı / ofis çatısı / ofis
    # önü) Y7, Z4 (Z1 "whole roof" kalır), Z2 (ofis önü + uçan mobilya); uçan masa/sandalye Z3. Yerine Y9, Z8
    # (dilim başına 3 öğe: MARINA_TORNADO BEAT_BLOCK_FALLBACK_EVENTS'te).
    # 1 Ara 2026 (3), Bahadır: Z6 (dükkân cephesi) pasif, yerine Z9 (iki katlı marina ofisinin üst katı çöker)
    # 3 Ara 2026, Bahadır (madde 2): Y2 ("tips over onto its side": sebepsiz yan yatma) pasif, yerine Y10
    MARINA_TORNADO: {"Y5", "Z7", "Y1", "Y3", "Y7", "Z2", "Z3", "Z4", "Z6", "Y2"},
    # Hortum cadde P5 (araç havalanır, fırlar), P7 (kamyon fırlatılır). P6 AKTİF: 17 Eki 684K hitinde kullanılmış (Bahadır kararı)
    AVENUE: {"P5", "P7"},
    # 6 Kas (2): Meteor W2 ("flips the cars") PASİF: 4-9s'e W5, W6 eklendi, 4 öğe kaldı
    METEOR: {"W2"},
    # 11 Kas 2026 (2), Bahadır (kilitli olaylar bilerek değişti, onaylı; hit'te kullanılmış olanlar dahil):
    #   helikopter F3 (araç kaçar, hasar yok), G1 ve G5 (alev geri döner, kalıcı hasar yok)
    #   bombalar R3 (tente: ince hedef), T7 (araç yan yatar)
    HELICOPTER: {"G7", "F3", "G1", "G5", "F6"},   # 3 Ara (araç kuralı): F6
    VOLCANIC_BOMBS: {"T5", "R3", "T7"},
    # 11 Kas (2): orman K1 (geri vites), K5 (U dönüşü), L3 (römork/odun yığını); karaya vurur C2 (yan yatar), C5 (havalanır),
    # E4 (ağaç havada), E5 (büfe havalanır); heyelan köy K2 (döner), K4 (yan yatar), L3 (ağaç yuvarlanır), L6 (araç
    # itilir); ateş hortumu T1 (araç havalanır). Orman L4, karaya vurur C1 / E1 / açılış C, bombalar R4 / T2 aynen
    WILDFIRE: {"K1", "K5", "L3"},
    LANDFALL: {"C2", "C5", "E4", "E5", "C4"},   # 3 Ara (araç kuralı): C4
    VILLAGE: {"K2", "K4", "L3", "L6", "K6"},   # 3 Ara (araç kuralı): K6
    # 4 Kas (4), Bahadır: 4-9s'te araç YOK. Hortum karaya ~11. sn'de ulaşıyor; B4 aracı 4-9s'te ittirdiği için Seedance
    # aracı suya koydu (önce tekne, karaya yaklaşınca araba; yoldaki araba da şekil değiştirdi, 04:56 videosu 3/10).
    # B4 (sedan seawall'a) ve B6 (otobüs terminale) PASİF. Araçlar sadece 9-15s'te (C3 kamyon, C6 sedan yalnız B5 ile).
    # (B4, C6) ve (B6, C3) dışlamaları boşta kaldı, kayıtta durur. Kilit: tests/test_ozgurluk_kadraj_4kas.py
    LIBERTY: {"B4", "B6"},
}
LOCKED_PASSIVE_EXCEPTION: dict[str, set[str]] = {HELICOPTER: {"G7"}, VOLCANIC_BOMBS: {"T5"}}
# SEL_DOGRULAMA — 2 iyi videodan sonra %20'ye dönecek. Bayrak otomatik kapanmaz; sadece Bahadır'ın talimatıyla kapanır.
# 3 Kas 2026, Bahadır (sel su kontrolü + sel doğrulama ayarı). Bayrak açıkken selde:
#   - D5 PASİF (ikinci dalga cümlesinden sonra antiklimaks). D5 kanıtlı statüsünü korur (TRIAL_BEATS'te değil), sadece
#     seçilmez (SEL_DOGRULAMA_PASSIVE, disabled_beats)
#   - deneme mekanizması (%20 tavan + "art arda deneme yok") devre dışı: seçim LRU ile tüm aktif öğeler arasında eşit
# Bayrak kapanınca eski davranış aynen geri gelir: D5 aktif, deneme payı TRIAL_BEAT_SHARE (%20), art arda deneme yok.
# Bayrak çalışma anında okunur (testler açıp kapatabilir).
SEL_DOGRULAMA = True
SEL_DOGRULAMA_PASSIVE: dict[str, set[str]] = {FLOOD: {"D5"}}


def sel_dogrulama_on(event: str) -> bool:
    return SEL_DOGRULAMA and event in SEL_DOGRULAMA_PASSIVE


# 4 Kas 2026, Bahadır (B2): 🗽 Özgürlük Anıtı hortumu doğrulama bayrağı. Açıkken tüm öğeler (beat, insan) eşit, LRU ile
# seçilir; deneme tavanı (%20) ve "art arda deneme yok" devre dışı. Tüm öğeler DENEME. Bayrak OTOMATİK KAPANMAZ, sadece
# Bahadır'ın talimatıyla kapanır. Çalışma anında okunur (testler açıp kapatabilir).
OZGURLUK_DOGRULAMA = True


def dogrulama_on(event: str) -> bool:
    """Olayda doğrulama bayrağı açık mı (sel: SEL_DOGRULAMA, Özgürlük Anıtı: OZGURLUK_DOGRULAMA)."""
    return sel_dogrulama_on(event) or (OZGURLUK_DOGRULAMA and event == LIBERTY)


def disabled_beats(event: str) -> set[str]:
    """Olayın seçilemeyen beat'leri: kalıcı pasifler (DISABLED_BEATS) + SEL_DOGRULAMA açıkken geçici pasifler."""
    off = set(DISABLED_BEATS.get(event, set()))
    return off | SEL_DOGRULAMA_PASSIVE.get(event, set()) if sel_dogrulama_on(event) else off
# 3 Kas (Aşama 2): pasif öğelerin yerine gelen yeni öğeler DENEME: aday çiftlerin en fazla %20'si (TRIAL_BEAT_SHARE),
# son üretimde deneme öğesi geçtiyse bu üretimde gelmez (art arda iki kez yok). Kilitli olaylarda kayıt yok.
TRIAL_BEATS: dict[str, set[str]] = {
    FLOOD: {"D10", "V9", "V10", "V11", "V12", "D12", "D13", "D14", "D15", "D16", "D17", "D18"},   # 3 Kas: sel su kontrolü
    TIDAL: {"W9"},
    FACADE_FIRE: {"N7", "M12"},   # 3 Kas (devam): M12 araç öğesi
    PYROCLASTIC: {"Q7", "Q8"},    # 6 Kas (2)
    METEOR: {"W5", "W6"},         # 6 Kas (2)
    # 4 Kas (B2): Özgürlük Anıtı tüm öğeler DENEME (OZGURLUK_DOGRULAMA açıkken eşit LRU)
    LIBERTY: {"B1", "B2", "B3", "B4", "B5", "B6", "C1", "C2", "C3", "C4", "C6"},
}
TRIAL_BEAT_SHARE = 0.20
# Olaya özel deneme payı (boş: her olayda TRIAL_BEAT_SHARE). 3 Kas (sel doğrulama ayarı): selin geçici %50'si kalktı;
# SEL_DOGRULAMA açıkken selde deneme mekanizması hiç çalışmaz (choose_beats), kapanınca %20.
TRIAL_BEAT_SHARE_BY_EVENT: dict[str, float] = {}


def trial_beat_share(event: str) -> float:
    return TRIAL_BEAT_SHARE_BY_EVENT.get(event, TRIAL_BEAT_SHARE)
# 29 Eki (2), Bahadır: yeni W/X maddelerinden havuza girmeyenler (yerine yeni madde Bahadır'ın kararıyla). Puan sırası:
# büyüklük, kontrast, yakınlık, çizilebilirlik, aksiyon, farklılık.
# 29 Eki (3): W2, W3, X1 yeni metinle, X3 "knocking over" ile havuza girdi; bekleyen madde yok.
METEOR_HELD_BEATS: dict[str, tuple] = {}
# Havuzdaki maddelerin puanları (rapor ve test; hepsi en az 3)
METEOR_BEAT_SCORES = {"W1": (4, 3, 4, 4, 5, 4), "W2": (5, 4, 4, 4, 5, 4), "W3": (4, 3, 4, 4, 5, 4),
                      "X1": (5, 4, 3, 4, 5, 4), "X2": (5, 4, 4, 4, 5, 4), "X3": (4, 4, 5, 4, 4, 4),
                      "X4": (4, 4, 3, 4, 5, 4),
                      "W5": (4, 3, 4, 4, 5, 3), "W6": (4, 3, 3, 4, 5, 4)}   # 6 Kas (2): W5 W1 ile aynı nesne (farklılık 3)

# ── 17 Eki 2026, Bahadır (temizlik turu): kurala göre çıkarılan beat'ler. Kural: denetimde (scratch/
# asama3_havuz_denetimi.md) ZAYIF/ÇIKAR + en az biri: ince/uzak/küçük hedef, fizik ≤2, aksiyon ≤2, yakın ≤2, büyük ≤2,
# koyu 1, boş arazi/kırsal (ateş hortumu U3-U5). Korunan (üretilmiş videoda kullanılmış) ve grubu 4'ün altına
# düşürecek olanlar çıkarılmadı. Kimlikler tekrar kullanılmaz (Notion geçmişindeki combo_key'ler eski beat'i gösterir).
# Bu kayıt: eski kayıt/fixture okunurken (tests/test_rejected_real.py) ve devir notu için; üretimde seçilmez.
RETIRED_BEATS = {
    FLOOD: {"D1": ("a row of parked cars is ripped loose one by one and dragged away", "fizik(2)"),
            "D6": ("a low wall collapses into the water", "ince/alçak duvar, büyük(2), aksiyon(2)"),
            "D7": ("a wooden fence is torn away and carried off", "ince (çit), büyük(2)")},
    TIDAL: {"W7": ("shopfront windows burst and the surge pours through, carrying out chairs and tables",
                   "ince (cam, mobilya), fizik(2)")},
    MUDSLIDE: {"M1": ("a row of parked cars is pushed down the street one by one", "fizik(2); " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
               "M2": ("a utility pole snaps and falls into the mud", "ince (direk), büyük(2); " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
               "M5": ("a wooden fence is torn away and carried off", "ince (çit), büyük(2); " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı")},
    SLOPE: {"S1": ("a section of the guardrail is bent and torn away by the mud", "ince (bariyer), büyük(2)"),
            "S6": ("a row of parked cars is shoved toward the road edge", "fizik(2)")},
    VILLAGE: {"L2": ("a stretch of wooden fence is torn away and carried off", "ince (çit), büyük(2)")},
    LANDFALL: {"C3": ("a flying street sign slams into the windshield of the {vehicle}",
                      "ince (tabela, cam), büyük(2), fizik(2)"),
               "C6": ("the {vehicle} is swept up into the air, spins, and crashes down onto the sidewalk", "fizik(2)"),
               "E3": ("a wall of dust and debris sweeps across the street and engulfs the end of the block",
                      "uzak, yakın(2)"),
               "E6": ("the tornado tears away a section of fence and carries it down the street", "ince (çit), büyük(2)")},
    MARINA_TORNADO: {"Y4": ("a flying wooden crate smashes the windshield of the {vehicle}",
                            "ince (cam), büyük(2), yakın(2), fizik(2)"),
                     "Y6": ("the {vehicle} is swept up into the air, spins, and crashes down onto the quay", "fizik(2)"),
                     "Z5": ("the tornado sweeps dock boxes and rubbish bins off the quay and hurls them across the road",
                            "küçük/uzak, büyük(2), yakın(2)")},
    AVENUE: {"P3": ("the {vehicle} is pushed against a lamppost and pinned there", "aksiyon(2)"),
             "Q5": ("the tornado topples a line of street lamps one by one", "ince (direk), büyük(2)")},
    WILDFIRE: {"K3": ("a burning branch falls onto the {vehicle}, setting its roof alight", "küçük (dal); " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
               "K4": ("the {vehicle} swerves around a falling burning pine and slams into the guardrail",
                      "fizik(2), bariyer; " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
               "K6": ("embers rain onto the {vehicle} as it races down the road, its rear window cracking in the heat",
                      "cam, büyük(2), fizik(2); " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
               "L2": ("a shower of glowing embers rains onto the street and sets a wooden fence alight",
                      "ince (çit), büyük(2)"),
               "L6": ("the flames climb a power pole and snap the wires, which whip across the street in a shower of "
                      "sparks", "ince (direk, tel), büyük(1), fizik(2)")},
    FACADE_FIRE: {"M1": ("a burning panel crashes onto the {vehicle} parked below, crushing its roof",
                         "cephe yangınında araç (yakın 2); " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
                  "M2": ("shattered glass rains onto the {vehicle} as it speeds away from the tower",
                         "cam, cephe yangınında araç; " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
                  "M3": ("burning debris lands on the hood of the {vehicle}, which lurches back in a hurry",
                         "cephe yangınında araç (yakın 2); " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
                  "M4": ("the {vehicle} swerves around a falling flaming panel and mounts the curb",
                         "cephe yangınında araç (yakın 2, fizik 2); " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
                  "M5": ("a burning awning drops onto the {vehicle}, which reverses sharply",
                         "tente, cephe yangınında araç; " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
                  "N2": ("a balcony awning catches fire and the flames leap to the floor above", "ince (tente)"),
                  "N6": ("the fire jumps to the neighboring balcony, igniting its plants and furniture",
                         "küçük, büyük(2)")},
    FIRE_TORNADO: {"T3": ("the {vehicle} is sucked up into the towering fire tornado, spins, and crashes down onto the "
                          "road in sparks", "fizik(2)"),
                   "U3": ("the towering fire tornado swallows a wooden barn and tears it to pieces, burning planks "
                          "whirling into the column", "kırsal/boş arazi (Bahadır)"),
                   "U4": ("the towering tornado sucks up a huge burning brush pile and spits it across the road in "
                          "sparks", "boş arazi, büyük(2), koyu(1), fizik(2)"),
                   "U5": ("the huge fire tornado tears through a big woodpile and hurls the burning logs high across "
                          "the field", "boş arazi (field)")},
    HELICOPTER: {"G4": ("embers blow past the helicopter as flames leap to a roof the water missed",
                        "küçük/belirsiz, yakın(2), fizik(2)")},
    ERUPTION: {"S1": ("the shockwave bursts the shop windows along the street one after another",
                      "ince (cam), büyük(2), fizik(2)"),
               "U1": ("a shop sign and an awning tear loose and slam onto the road", "ince (tabela, tente), büyük(2)")},
    VOLCANIC_BOMBS: {"R6": ("a volcanic bomb hits a row of street trees and splits one in two as it falls in flames",
                            "fizik(2)"),
                     "T3": ("a glowing rock smashes through a shop window and sets the curtains on fire",
                            "ince (cam), büyük(2), fizik(2)"),
                     "T4": ("a glowing rock splits a utility pole and its cable falls into the street spitting sparks",
                            "ince (direk, kablo), büyük(1), fizik(2)")},
    EARTHQUAKE_OLD_STREET: {"T2": ("the collapse runs down the street, house after house, toward us",
                                   "fizik(2) (zincirleme çöküş); " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı")},
    # 29 Eki (2), Bahadır: meteor yeni kurgu (tek çarpma, beyaz taşkın). İlk test videosunda su sütunu dumana döndü,
    # 5-9s boş, gökten ikinci meteorlar yağıp hasarsız söndü. M3-M5, N4, N5 ilk turda puanlamada düşmüştü (havuza hiç
    # girmedi). Kimlikler tekrar kullanılmaz.
    METEOR: {"M1": ("a blast of wind hits the waterfront, bending palm trees flat and blowing loungers and umbrellas off "
                    "the villa terraces", "29 Eki (2) yeni kurgu"),
             "M2": ("burning chunks of rock crash down across the hillside, smashing into roofs and setting a parked car "
                    "on fire", "29 Eki (2): ikinci meteor / parça yağmuru"),
             "M3": ("the sea pulls back sharply from the beach, exposing the seabed as people on the promenade turn and "
                    "run", "puan: yakınlık 2"),
             "M4": ("people on the terraces below are knocked to the ground by the shockwave, then scramble up and run "
                    "inland", "puan: büyüklük 2, çizilebilirlik 2"),
             "M5": ("a second, smaller fireball streaks down and explodes on the hillside behind the houses",
                    "puan: yakınlık 2; ikinci meteor"),
             "M6": ("the blast rolls over the bay and hurls parked cars and palm trees across the coastal road",
                    "29 Eki (2) yeni kurgu"),
             "N1": ("a towering wave rises from the impact and races toward the coast, crashing over the seawall into the "
                    "first row of modern houses", "29 Eki (2): tsunami duvarı yasak"),
             "N2": ("the wave sweeps cars off the coastal road and drives them into the villa gardens",
                    "29 Eki (2) yeni kurgu"),
             "N3": ("flaming debris sets the roofs of the hillside houses ablaze while people sprint up the street",
                    "29 Eki (2): parça yağmuru"),
             "N4": ("a shower of seawater and burning fragments falls over the whole neighborhood as people run for "
                    "cover under the balconies", "puan: çizilebilirlik 2"),
             "N5": ("a second, larger fireball slams into the sea closer to the shore, throwing a wall of spray over the "
                    "promenade", "puan: farklılık 2; ikinci meteor"),
             "N6": ("the shockwave tears roof tiles and solar panels off the houses and sends them flying over the "
                    "street", "29 Eki (2) yeni kurgu")},
    AVALANCHE_FOREST: {"E5": ("the avalanche hits a stone farmhouse wall and the wall cracks open", "aksiyon(2); " + "çıkış bekliyordu; 18 Eki Parti 2 ile çıktı"),
                       "F3": ("the avalanche carries a pile of broken trunks across the valley floor into a stone house",
                              "uzak, yakın(2)")},
}


# ── HİBRİT HİKÂYE (16 Eki 2026, Bahadır): yumuşak beat kontrolü ────────────────────────────────────────────────────
# Ders: doğru GPT cümleleri fiil/kelime-grubu zincirine (kaldırma + çarpma...) takılıp 3 denemede reddediliyordu, üretim
# boşa gidiyordu. Yeni kapı her beat için SADECE ana nesneye bakar: (i) seçilen beat'in nesne grubu cümlede var mı,
# (ii) cümle aynı dilimdeki seçilmeyen başka bir beat'in nesne grubunu daha çok anıyor mu (yanlış beat). Araçlı
# beat'lerde ana nesne seçilen araçtır (araç adı terimleri); diğerlerinde aşağıdaki tablo, mevcut terim gruplarından
# nesne grubunun sırasını verir (eylem grupları artık kapı değil, sadece eski kapı raporunda: strict_beat_issues).
OBJECT_GROUPS = {
    FLOOD: {"D9": 0, "D2": 0, "D3": 0, "D4": 0, "D5": 0, "D8": 0, "D10": 1,   # 3 Kas: D10 dükkân
            "D12": 1, "D14": 0, "D15": 0, "D16": 0, "D17": 0},   # 3 Kas (sel su kontrolü): dükkân, otobüs
    TIDAL: {"W1": 1, "W2": 0, "W3": 0, "W4": 0, "W5": 0, "W6": 0, "W8": 0, "W9": 1,   # 3 Kas: W9 kafe
            "W10": 0, "W11": 0, "W12": 0, "W13": 0},   # 11 Kas: ev, dükkân sırası, plaj kafesi; 11 Kas (5): restoran
    # 18 Eki (2) kuru deneme: M8'in nesnesi ev (kamyon evin önüne; "house's facade" M7'ye benzetiliyordu)
    # 22 Eki: M6 ev (M7 ile aynı). 31 Eki (3): M3 ev (minibüs evin önüne; nesne minibüs olunca "house, wall" M6'nın
    # nesnesi sayılıyordu, kod yedeği M6'ya benzetildi), M4 dükkân
    MUDSLIDE: {"M9": 1, "M8": 2, "M7": 0, "M3": 1, "M4": 0, "M6": 0},
    SLOPE: {"S7": 0, "S2": 0, "S3": 0, "S4": 0, "S5": 1},
    VILLAGE: {"L7": 0, "L1": 0, "L3": 0, "L4": 0, "L5": 0, "L6": 0},
    LANDFALL: {"E7": 0, "E1": 0, "E2": 0, "E4": 0, "E5": 0, "C8": 0, "C7": 0, "E8": 0},   # 11 Kas (2): balkonlar, kafe, ev
    MARINA_TORNADO: {"Z7": 0, "Y8": 0, "Y7": 0, "Z1": 0, "Z2": 0, "Z3": 0, "Z4": 0, "Z6": 0, "Z8": 1, "Y9": 0, "Y10": 0,
                     "Z9": 0},   # 1 Ara (3): Z9 marina ofisi
    AVENUE: {"P7": 0, "Q1": 0, "Q2": 0, "Q3": 0, "Q4": 0, "Q6": 0},
    WILDFIRE: {"L7": 0, "K8": 1, "K7": 1, "L1": 1, "L3": 1, "L4": 1, "L5": 0, "L8": 0, "L9": 0},   # 11 Kas (2): ev, garaj
    FACADE_FIRE: {"M11": 1, "M10": 1, "M9": 1, "M8": 1, "M7": 1, "N1": 1, "N3": 1, "N4": 0, "N5": 0, "N7": 1},   # 31 Eki (3): N1 çatı
    FIRE_TORNADO: {"U1": 0, "U2": 0, "U6": 0, "U7": 0, "U8": 0, "U9": 0, "U10": 0, "U11": 0},
    HELICOPTER: {"G7": 0, "F1": 0, "F2": 1, "F4": 0, "F5": 1, "G1": 2, "G2": 0, "G3": 0, "G5": 0, "G6": 1,
                 "G8": 0, "G9": 0},   # 11 Kas (2): ev, kulübe   # 31 Eki (3): F5 güverte
    ERUPTION: {"S3": 0, "S4": 0, "S5": 0, "S6": 1, "S7": 1, "S8": 1, "U2": 1, "U3": 0, "U4": 0, "U5": 0, "U6": 0,
               "U7": 1, "U8": 1},
    PYROCLASTIC: {"P7": 1, "P8": 1, "Q7": 0, "Q8": 0, "P1": 1, "P2": 0, "P3": 1, "P4": 0, "P5": 0, "P6": 0, "Q1": 0, "Q2": 0, "Q3": 0, "Q4": 0, "Q5": 0,
                  "Q6": 0},
    VOLCANIC_BOMBS: {"R2": 1, "R3": 1, "R4": 1, "R5": 1, "R7": 1, "R8": 1, "R9": 1, "T1": 1, "T2": 1, "T5": 1, "T6": 1,
                     "T7": 1, "T8": 1, "T9": 1},
    AVALANCHE_VILLAGE: {"A1": 0, "A2": 0, "A3": 0, "A4": 0, "A5": 0, "A6": 0, "B1": 0, "B2": 0, "B3": 0, "B4": 0,
                        "B5": 0, "B6": 0},
    AVALANCHE_SKI: {"C1": 0, "C2": 0, "C3": 0, "C4": 0, "C5": 0, "C6": 0, "D1": 0, "D2": 0, "D3": 0, "D4": 0, "D5": 0,
                    "D6": 0},
    AVALANCHE_FOREST: {"F7": 0, "E7": 0, "E1": 0, "E2": 0, "E3": 0, "E4": 0, "E6": 0, "F1": 0, "F2": 0, "F4": 0, "F5": 0, "F6": 0},
    EARTHQUAKE_APARTMENT: {"Q5": 0, "P1": 1, "P2": 0, "P3": 1, "P4": 0, "Q1": 1, "Q2": 0, "Q3": 0, "Q4": 1},
    EARTHQUAKE_OLD_STREET: {"T7": 0, "T5": 0, "R1": 0, "R2": 0, "R3": 0, "R4": 1, "T1": 1, "T3": 0, "T4": 0},   # 18 Eki: T2 çıktı
    # 29 Eki (2): meteor nesneleri palmiye (W1), araç (X2), bar/şezlong (X4); iki nesne zorunluluğu METEOR_OBJECT_GATES
    METEOR: {"W1": 0, "W2": 1, "W3": 0, "W5": 0, "W6": 1, "X1": 1, "X2": 1, "X3": 0, "X4": 1},
    LIBERTY: {"B1": 0, "B2": 0, "B3": 0, "B5": 0, "B6": 0, "C1": 0, "C2": 0, "C3": 0, "C4": 0},   # 4 Kas: Özgürlük Anıtı
}

# 31 Eki, Bahadır (üretim bulgusu a): birleşik hedefli beat'lerde ("roof of a burning house", "front of a corner shop")
# asıl hedef (çapa) GPT cümlesinde zorunlu. Sebep: K9'da {vehicle} var, nesnesi araç; yumuşak kapı sadece aracı arıyor
# ("delivery truck" geçti), "burning house" hiç denetlenmiyordu. Eski terim grubu da kurtarmazdı: _FIRE_HOUSE "roof"
# içeriyor, "the collapsing roof" o grubu karşılıyor. Çapa = ilk kelimeyi (roof/front/side) tutup asıl hedefi düşürme
# riski olan beat'ler (31 Eki taraması). Kod yedeği beat metnini aynen kullanır: her çapa kendi metninde geçer (lint).
# Araç-üstüne-araç beat'leri (gelgit T4 "roof of a parked car") çapasız: hedef terimi seçilen aracın terimiyle çakışır.
_ANCHOR_HOUSE = ("house", "home", "cottage", "cabin", "bungalow", "chalet", "villa", "building", "dwelling")
_ANCHOR_SHOP = ("shop", "store", "storefront", "shopfront", "shop front", "corner shop", "boutique", "bakery", "café",
                "cafe")
_ANCHOR_BUS = ("bus", "buses", "city bus")
BEAT_ANCHORS = {
    FLOOD: {"V6": _ANCHOR_BUS, "V8": _ANCHOR_SHOP, "D10": _ANCHOR_SHOP,   # 3 Kas: D10 dükkân önü
            # 3 Kas (sel su kontrolü): otobüs ve dükkân hedefli yeni öğeler
            "V9": _ANCHOR_BUS, "V11": _ANCHOR_SHOP, "D12": _ANCHOR_SHOP, "D14": _ANCHOR_BUS, "D16": _ANCHOR_SHOP,
            "D18": _ANCHOR_SHOP},
    # 3 Kas: W9 kafe önü. 11 Kas (5): T8 artık dükkân önü (önceki _ANCHOR_HOUSE, ev önü)
    # 11 Kas (6): T8 park hâlindeki şehir otobüsü (önceki çapa dükkân önü)
    TIDAL: {"T8": _ANCHOR_BUS, "W9": _ANCHOR_SHOP},
    MUDSLIDE: {"H6": _ANCHOR_HOUSE, "M3": _ANCHOR_HOUSE},   # 31 Eki (3): M3 minibüs evin önüne
    VILLAGE: {"L6": _ANCHOR_HOUSE},
    MARINA_TORNADO: {"Y3": _MARINA_OFFICE},
    AVENUE: {"P5": ("bus", "buses"),   # 31 Eki (2): metin "parked bus" (önceki çapa _ANCHOR_BUS, "city bus" dahil)
             "P7": _ANCHOR_HOUSE + _ANCHOR_SHOP + ("facade", "façade", "office", "hotel", "restaurant")},
    WILDFIRE: {"K8": _ANCHOR_HOUSE, "K9": ("burning house", "burning home")},
    VOLCANIC_BOMBS: {"R9": _ANCHOR_SHOP},
    LANDFALL: {"C7": _ANCHOR_SHOP, "E8": _ANCHOR_HOUSE},   # 11 Kas (2): kafe ön cephesi, evin ön duvarı
}


def beat_anchor_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    """31 Eki: seçilen beat'in çapası (BEAT_ANCHORS) kendi diliminde geçmeli."""
    out = []
    for slot, bid in (("slice_2", spec["beat_2"]), ("slice_3", spec["beat_3"])):
        anchor = BEAT_ANCHORS.get(spec["event"], {}).get(bid)
        if anchor and not find_terms(anchor, slices.get(slot, "")):
            label = "4-9s" if slot == "slice_2" else "9-15s"
            out.append(_issue("beat_anchor", f"{label}: maddenin asıl hedefi ({bid}: {anchor[0]}) yok",
                              f"'{slot}' must keep the exact target '{anchor[0]}' of this event: "
                              f"{beat_text(spec['event'], slot, bid, spec['vehicle'])}."))
    return out


# 31 Eki, Bahadır (üretim bulgusu b, c): yangın olaylarında GPT çıktısında yasak kökler. torrent ("the fiery torrent"),
# disintegrat ("the trailer disintegrates"), explod ("its roof exploding": videoda havai fişek gibi kıvılcım). Dört
# yangın olayının havuz, kilit, açılış, ortam ve yedek insan metinlerinde bu kökler yok (31 Eki taraması; lint havuz,
# kilit ve yedek insan metnini denetler).
FIRE_BANNED_ROOTS = ("torrent", "disintegrat", "explod")
_FIRE_ROOT_RE = re.compile(r"\b(?:" + "|".join(FIRE_BANNED_ROOTS) + r")\w*", re.IGNORECASE)


def fire_root_words(text: str) -> list[str]:
    return list(dict.fromkeys(m.group(0).lower() for m in _FIRE_ROOT_RE.finditer(text or "")))


# 3 Kas 2026, Bahadır (sel su kontrolü): selde araç dönmez, ters dönmez, havaya kalkmaz, burnunun üstüne dikilmez, ağaç
# sökülmez (FLOOD_BANNED_ROOTS, her dilimde). Çöküş ve yan yatma (FLOOD_COLLAPSE_ROOTS) sadece 9-15s VERBATIM havuz
# metninde serbest (ikinci dalga ilk kat yüksekliğinde); GPT kendi çöküşünü yazamaz. Sadece sel (dev dalga açılış D'deki
# suyun "collapses" ifadesi reddedilmesin diye dev dalgaya genişletilmedi).
FLOOD_GATE_EVENTS = (FLOOD,)
FLOOD_BANNED_ROOTS = (r"spin\w*", r"spun", r"flip\w*", r"upside[\s-]+down", r"lift(?:s|ed|ing)?\s+off",
                      r"off\s+its\s+wheels", r"off\s+the\s+road", r"on(?:to)?\s+its\s+nose", r"uproot\w*")
FLOOD_COLLAPSE_ROOTS = (r"collaps\w*", r"cav(?:e|es|ed|ing)\s+in", r"crumbl\w*", r"tip(?:s|ped|ping)?\s+over",
                        r"onto\s+its\s+side")
_FLOOD_ROOT_RE = re.compile(r"\b(?:" + "|".join(FLOOD_BANNED_ROOTS) + r")\b", re.IGNORECASE)
_FLOOD_COLLAPSE_RE = re.compile(r"\b(?:" + "|".join(FLOOD_COLLAPSE_ROOTS) + r")\b", re.IGNORECASE)


def flood_root_words(text: str, collapse: bool = True) -> list[str]:
    found = [m.group(0).lower() for m in _FLOOD_ROOT_RE.finditer(text or "")]
    if collapse:
        found += [m.group(0).lower() for m in _FLOOD_COLLAPSE_RE.finditer(text or "")]
    return list(dict.fromkeys(found))


def _without_pool_text(spec: dict, slot: str, text: str) -> str:
    """Dilimden seçilen beat'in havuz metni (ve su cümlesi) çıkarılmış hâli: kalan kısım koddan gelmeyen metindir."""
    pool = beat_text(spec["event"], slot, spec["beat_2"] if slot == "slice_2" else spec["beat_3"], spec["vehicle"])
    level = WATER_LEVEL_LINES.get(spec["event"], {}).get(slot, "")
    rest = re.sub(re.escape(pool.rstrip(".")), " ", text, flags=re.IGNORECASE)
    return rest.replace(level, " ") if level else rest


def flood_root_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    """Selde yasak kökler. Çöküş kökleri sadece seçilen 9-15s havuz metninde serbest (GPT kendi çöküşünü yazamaz)."""
    out = []
    for f in SLICE_FIELDS:
        text = slices.get(f, "")
        roots = flood_root_words(text, collapse=False)
        roots += [w for w in flood_root_words(_without_pool_text(spec, "slice_3", text) if f == "slice_3" else text)
                  if w not in roots]
        if roots:
            label = SLICE_LABELS[SLICE_FIELDS.index(f)]
            out.append(_issue("flood_banned_root", f"{label}: selde yasak kök ({', '.join(roots)})",
                              f"In '{f}' remove {', '.join(repr(w) for w in roots)}: floodwater pushes, drags, floats "
                              f"and piles vehicles; it never spins, flips or lifts them, and nothing collapses unless "
                              f"the given event says so."))
    return out


# 4 Kas 2026, Bahadır (A4): selde insanlar her hikâyede kurtulur. GPT çıktısında insan öznesi + swept / carried away /
# drown / vanish / disappear aynı cümlede yasak. Koddan gelen birebir cümleler muaf (beat metni, su cümlesi, hikâye
# cümleleri: D13 "the {vehicle} is carried away" araç, insan değil).
_LOSS_PEOPLE = (r"\b(?:people|person|persons|pedestrians?|residents?|man|men|woman|women|group|groups|child|children|"
                r"crowd|crowds|families|family|they|them|everyone|someone|shoppers|onlookers|bystanders)\b")
_LOSS_RE = re.compile(r"\b(?:swept|sweeps?\s+(?:\w+\s+)?away|sweeping\s+(?:\w+\s+)?away|carr(?:y|ies|ied|ying)\s+"
                      r"(?:\w+\s+)?away|drown\w*|vanish\w*|disappear\w*)\b", re.IGNORECASE)


def code_sentences(spec: dict) -> set[str]:
    """Koddan birebir gelen cümleler (VERBATIM beat dilimleri, su cümleleri, hikâye/insan ekseni cümleleri)."""
    out = set()
    for slot in ("slice_2", "slice_3"):
        for form in verbatim_forms(spec, slot):
            out.update(_sentences(form))
    line = people_line_text(spec, spec.get("people_line"))
    if line:
        out.add(line)
    return out


def flood_people_loss_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    code = code_sentences(spec)
    found = []
    for f in SLICE_FIELDS:
        for sent in _sentences(slices.get(f, "")):
            if sent in code or not re.search(_LOSS_PEOPLE, sent, re.IGNORECASE):
                continue
            found += [m.group(0) for m in _LOSS_RE.finditer(sent)]
    if not found:
        return []
    words = list(dict.fromkeys(w.lower() for w in found))
    return [_issue("flood_people_loss", f"selde insan kaybolmaz ({', '.join(words)})",
                   f"Remove {', '.join(repr(w) for w in words)}: the people always reach safety; they are never swept "
                   f"or carried away, never drown, vanish or disappear.")]


# 4 Kas 2026, Bahadır (B11): 🗽 Özgürlük Anıtı kapısı, SADECE bu olay, GPT çıktısında. Koddan birebir gelen cümleler
# (havuz maddeleri, insan ekseni) muaf.
#   - çapa: 0-4s'te (kilit cümle + insan cümlesi) "Statue of Liberty" zorunlu
#   - yasak kökler: dönme, ters dönme, havalanma, burnunun üstüne dikilme, gökdelen/kule/ikiz kule/World Trade
#   - anıt asla zarar görmez: "statue" ile aynı cümlede yıkım/hasar kökü yasak
LIBERTY_ANCHOR = "statue of liberty"
LIBERTY_BANNED_ROOTS = (r"spin\w*", r"spun", r"flip\w*", r"upside[\s-]+down", r"lift(?:s|ed|ing)?\s+off",
                        r"off\s+its\s+wheels", r"off\s+the\s+road", r"on(?:to)?\s+its\s+nose", r"skyscraper\w*",
                        r"tower\w*", r"twin\w*", r"world\s+trade")
LIBERTY_STATUE_DAMAGE = (r"toppl\w*", r"collaps\w*", r"destroy\w*", r"torn", r"rip\w*", r"break\w*", r"broke\w*",
                         r"crumbl\w*", r"fall\w*", r"fell", r"damag\w*")
_LIBERTY_ROOT_RE = re.compile(r"\b(?:" + "|".join(LIBERTY_BANNED_ROOTS) + r")\b", re.IGNORECASE)
_LIBERTY_DAMAGE_RE = re.compile(r"\b(?:" + "|".join(LIBERTY_STATUE_DAMAGE) + r")\b", re.IGNORECASE)


def liberty_gate_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    if spec["event"] != LIBERTY:
        return []
    out = []
    opening = f"{spec['key_visual']} {slices.get('slice_1_rest', '')}"
    if LIBERTY_ANCHOR not in opening.lower():
        out.append(_issue("liberty_anchor", "0-4s: Statue of Liberty yok",
                          "The first seconds must show the Statue of Liberty."))
    code = code_sentences(spec)
    gpt = [s for f in SLICE_FIELDS for s in _sentences(slices.get(f, "")) if s not in code]
    roots = list(dict.fromkeys(m.group(0).lower() for s in gpt for m in _LIBERTY_ROOT_RE.finditer(s)))
    if roots:
        out.append(_issue("liberty_banned_root", f"Özgürlük Anıtı'nda yasak kök ({', '.join(roots)})",
                          f"Remove {', '.join(repr(w) for w in roots)}: nothing spins, flips or is lifted off the "
                          f"ground, and there are no skyscrapers or towers in the story."))
    hurt = list(dict.fromkeys(m.group(0).lower() for s in gpt if re.search(r"\bstatue\b", s, re.IGNORECASE)
                              for m in _LIBERTY_DAMAGE_RE.finditer(s)))
    if hurt:
        out.append(_issue("liberty_statue_damage", f"anıt zarar görmez ({', '.join(hurt)})",
                          f"Remove {', '.join(repr(w) for w in hurt)} from the sentence about the statue: the Statue of "
                          f"Liberty always stays standing and intact."))
    return out


# 31 Eki, Bahadır (üretim bulgusu c): insanlar dağılmaz, koşar ("Three people scatter in panic"). Sadece insan öznesi:
# insan sözcüğü (ya da they/everyone) + en fazla iki -ly zarfı + scatter. Enkaz cümleleri ("scatters the pieces",
# "the stones scatter") etkilenmez.
_PEOPLE_SUBJECTS = ("people", "residents", "villagers", "onlookers", "pedestrians", "bystanders", "tourists", "drivers",
                    "neighbors", "neighbours", "guests", "skiers", "locals", "families", "figures", "children",
                    "workers", "crowd", "crowds", "passersby", "passers-by", "spectators", "beachgoers", "shoppers",
                    "diners", "everyone", "they")
_PEOPLE_SCATTER_RE = re.compile(r"\b(?:" + "|".join(re.escape(w) for w in _PEOPLE_SUBJECTS) + r")\b,?"
                                r"(?:\s+\w+ly){0,2}\s+scatter(?:s|ed|ing)?\b", re.IGNORECASE)


def people_scatter(text: str) -> list[str]:
    return [m.group(0) for m in _PEOPLE_SCATTER_RE.finditer(text or "")]


# 31 Eki, Bahadır (üretim bulgusu g): GPT araca havuzda olmayan bir hareket ekleyemez ("engulfs a truck ... as it rolls
# downhill"). Özne araç sözcüğü ya da (aynı cümlede araç geçiyorsa) it/they. Hareket o dilimin havuz metninde (0-4s'de
# kilit cümlede) aynı gruptan bir fiille geçiyorsa serbest: eş anlamlı serbest (T7 "races away" -> GPT "speeds away";
# K9 "speeds past", K1 "reverses", K5 "U-turns ... speeds away"). Sadece ayrılma ve yuvarlanma: "slides", "is shoved",
# "spins" gibi olayın kendi itişleri listede yok.
_MOVE_VEHICLES = ("car", "cars", "truck", "trucks", "van", "vans", "suv", "suvs", "pickup", "pickups", "sedan", "sedans",
                  "bus", "vehicle", "vehicles", "lorry", "jeep", "taxi", "trailer", "minivan")
# grup -> (havuzda serbest bırakan kökler, GPT çıktısında aranan hareketler)
_MOVE_GROUPS = {
    "roll": (("roll",), (r"roll(?:s|ed|ing)?\s+(?:down|downhill|away|off|back|backwards?)",)),
    "depart": (("speed", "race", "drive", "pull", "accelerat", "careen", "revers", "u-turn", "swerv", "flee", "escape"),
               (r"(?:drives?|drove|driving|driven)\s+(?:off|away)", r"(?:speeds?|sped|speeding)\s+(?:off|away)",
                r"rac(?:es?|ed|ing)\s+(?:off|away)", r"pull(?:s|ed|ing)?\s+(?:away|off)",
                r"accelerat(?:es?|ed|ing)\s+(?:away|off)", r"careen(?:s|ed|ing)?")),
}
_VEH_RX = r"(?:" + "|".join(_MOVE_VEHICLES) + r")"
_MOVE_RES = {g: re.compile(rf"\b(?P<subj>{_VEH_RX}|it|they)\s+(?:\w+ly\s+)?(?P<move>{'|'.join(rxs)})\b", re.IGNORECASE)
             for g, (_, rxs) in _MOVE_GROUPS.items()}


def invented_vehicle_moves(text: str, pool_text: str) -> list[str]:
    """Araç öznesiyle havuzda olmayan ayrılma/yuvarlanma hareketleri (cümle cümle)."""
    pool = (pool_text or "").lower()
    out = []
    for sentence in re.split(r"(?<=[.!?;])\s+", text or ""):
        has_vehicle = re.search(rf"\b{_VEH_RX}\b", sentence, re.IGNORECASE)
        for group, rx in _MOVE_RES.items():
            if any(root in pool for root in _MOVE_GROUPS[group][0]):
                continue
            for m in rx.finditer(sentence):
                if m.group("subj").lower() in ("it", "they") and not has_vehicle:
                    continue
                out.append(m.group("move"))
    return list(dict.fromkeys(out))


# 31 Eki (3), Bahadır (üretim günü bulguları): GPT'nin EKLEDİĞİ zayıf kelimeler. Seçilen beat, kilit/açılış metninde
# geçen kelime muaf (bizim metnimiz); kod yedeğinin insan cümlesi de muaf (kodun yazdığı, GPT değil). Kök eşleşmesi
# kelime başından (\bkök\w*); çok kelimeli ifadeler birebir; "!" ile biten kök sadece kendi çekimleri ("trail!":
# trails, trailing; "trailer" değil).
# Volkan: kayalar füze gibi duman izli düşüyordu, Hollywood patlaması ("plummets", "streak", "crater of sparks")
VOLC_GPT_BANNED = ("plummet", "streak", "trail!", "missile", "rocket", "explod", "crater of sparks", "shower of")
# Ses yazılmaz (videoda görünmez): "with a loud thud"
SOUND_GPT_BANNED = ("thud", "bang", "boom", "deafen", "loud", "screech", "rumbl")
# Soyut final ("causing more destruction", "threatens further devastation"): görünen bir şey değil
ABSTRACT_GPT_BANNED = ("destruct", "devastat", "chaos", "havoc", "further damage")
# Helikopter: su ince, sürekli bir sütun/fışkırma gibi çiziliyordu (sonra yerden yukarı fışkırıyor gibi)
HELI_WATER_GPT_BANNED = ("column", "stream", "jet!", "spray", "geyser", "pours continuously")
# Araç hareketi (araç geçen cümlede): "lifts the pickup, spinning it", "cars cascading in waves"
VEHICLE_MOTION_GPT_BANNED = ("spin", "spun", "lift", "cascad", "tumbl")
# Heyelan/çamur/sel/dev dalga: insanlar çamura/suya doğru ya da yokuş yukarı koşmaz ("scramble to higher ground")
UPHILL_EVENTS = (MUDSLIDE, SLOPE, VILLAGE, FLOOD, TIDAL)
UPHILL_GPT_BANNED = ("uphill", "up the street", "up the hill", "up the lane", "higher ground", "toward the mud",
                     "towards the mud", "toward the water", "towards the water")
_PEOPLE_RX = r"\b(?:" + "|".join(re.escape(w) for w in _PEOPLE_SUBJECTS) + r")\b"
_PEOPLE_SCRAMBLE_RE = re.compile(_PEOPLE_RX + r",?(?:\s+\w+ly){0,2}\s+scrambl\w*", re.IGNORECASE)
# 3 Kas 2026, Bahadır (toplu düzeltme, Aşama 4): kapı ekleri. Hepsi global ve gpt_added_issues mantığıyla: seçilen
# beat/kilit/açılış metninde ve kod yedeğinin insan cümlesinde geçen kök muaf (prompt metni değişmez, sadece GPT'nin
# eklediği kötü çıktı reddedilir). Kök eşleşmesi kelime başından, büyük/küçük harf duyarsız.
# Uydurma yuvarlanma/kaldırma: "rolling away", "before rolling", "as it rolls", "lifted effortlessly"
MOTION_GPT_BANNED = ("rolling away", "before rolling", "as it rolls", "lifted effortlessly")
# Hollywood / abartı: "bombardment", "obliterates", "fiery hail", "fiery downfall"
HYPE_GPT_BANNED = ("bombardment", "obliterat", "fiery hail", "fiery downfall")
# Belirsiz kaçış hedefi ("run to safety", "away from danger", "from the threat"): hedef somut olmalı
VAGUE_TARGET_GPT_BANNED = ("danger", "threat", "safety")
# 11 Kas 2026, Bahadır (B5): olaya özel belirsiz kaçış hedefi (genel liste aynen). Dev dalga: "inland"
VAGUE_TARGET_GPT_BANNED_BY_EVENT = {TIDAL: ("inland",)}
# 11 Kas 2026, Bahadır (A6): kül bulutunda patlama/mantar bulutu çağrışımı yasak (sadece bu olay; genel liste aynen)
PYRO_GPT_BANNED = ("fireball", "blast", "explosion", "explod", "nuclear", "mushroom")
# Ses kelimeleri (SOUND_GPT_BANNED'e ek). "thunder" sadece ses anlamında: thunder/thunders/thundered/thundering/
# thunderous; "thunderstorm", "thundercloud" hava durumu, serbest.
SOUND_GPT_BANNED_EXTRA = ("roar", "thunder!", "thunderous", "crash sound", "scream", "echo", "hiss")
# İnsan fiili "dash" (insan öznesi + dash/dashes/dashed/dashing); scramble gibi
_PEOPLE_DASH_RE = re.compile(_PEOPLE_RX + r",?(?:\s+\w+ly){0,2}\s+dash(?:es|ed|ing)?\b", re.IGNORECASE)


def _root_rx(words) -> re.Pattern:
    def one(w):
        if w.endswith("!"):
            return re.escape(w[:-1]) + r"(?:s|ed|ing)?\b"
        return re.escape(w) + (r"\w*" if " " not in w else r"\b")
    return re.compile(r"\b(?:" + "|".join(one(w) for w in words) + r")", re.IGNORECASE)


def _added_words(words, text: str, pool: str) -> list[str]:
    """text'te geçen yasak kelimeler (pool'da da geçen kök/ifade muaf)."""
    rx = _root_rx(words)
    pool_hits = {w for w in words if _root_rx((w,)).search(pool or "")}
    return list(dict.fromkeys(m.group(0).lower() for m in rx.finditer(text or "")
                              if not any(_root_rx((w,)).fullmatch(m.group(0)) for w in pool_hits)))


def _sentences(text: str) -> list[str]:
    return [x for x in re.split(r"(?<=[.!?;])\s+", text or "") if x]


def _code_people_line(spec: dict, text: str) -> bool:
    """Dilim kod yedeğinin kendi insan cümlesi mi (GPT yazmadı)."""
    word = people_word(spec)   # kişi kuralı olmayan olayda boş (fallback_candidates ile aynı biçim)
    lines = set()
    for t in fallback_people_pool(spec):
        line = clean_slice(t.format(N=word.capitalize()))
        lines.add(line)
        m = _MUD_RE.search(line)   # mud_texture'ın dokulu hâli (ilk "mud" ifadesi)
        if m:
            new = MUD_TEXTURE[0].upper() + MUD_TEXTURE[1:] if m.start() == 0 else MUD_TEXTURE
            lines.add(line[:m.start()] + new + line[m.end():])
    return (text or "") in lines


def gpt_added_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    """31 Eki (3) kapı ekleri: sadece GPT'nin eklediği kelimeler (seçilen beat/kilit/açılış ve kod yedeği muaf)."""
    event = spec["event"]
    pool = " ".join([spec["key_visual"], beat_text(event, "slice_2", spec["beat_2"], spec.get("vehicle")),
                     beat_text(event, "slice_3", spec["beat_3"], spec.get("vehicle"))])   # 4 Kas (A1): araçla
    fields = [f for f in SLICE_FIELDS if not (f == "slice_1_rest" and _code_people_line(spec, slices.get(f, "")))]
    text = " ".join(slices.get(f, "") for f in fields)
    out = []

    def add(code, words, missing, feedback):
        if words:
            out.append(_issue(code, f"{missing} ({', '.join(words)})",
                              f"Remove {', '.join(repr(w) for w in words)}: {feedback}"))
    scramble = [m.group(0) for m in _PEOPLE_SCRAMBLE_RE.finditer(text)
                if not re.search(r"\bscrambl", pool, re.IGNORECASE)]
    add("people_scramble", scramble, "insanlar 'scramble' etmez",
        "people run, sprint or flee; they never scramble.")
    # 3 Kas (Aşama 4): insan + dash, uydurma hareket, abartı, belirsiz kaçış hedefi, ek ses kelimeleri
    dash = [m.group(0) for m in _PEOPLE_DASH_RE.finditer(text) if not re.search(r"\bdash", pool, re.IGNORECASE)]
    add("people_dash", dash, "insanlar 'dash' etmez", "people run or sprint; they never dash.")
    add("invented_motion", _added_words(MOTION_GPT_BANNED, text, pool), "uydurma hareket",
        "things only move the way the given event says; nothing rolls away or is lifted effortlessly.")
    add("hype_word", _added_words(HYPE_GPT_BANNED, text, pool), "abartı kelimesi",
        "describe the concrete hit plainly; no bombardment, obliteration, fiery hail or fiery downfall.")
    add("vague_target", _added_words(VAGUE_TARGET_GPT_BANNED + VAGUE_TARGET_GPT_BANNED_BY_EVENT.get(event, ()), text,
                                     pool), "belirsiz kaçış hedefi",
        "name a concrete place people run to, like a building entrance, a stairway or the back of a truck; never "
        "safety, danger or a threat.")
    if event in VOLC_ENV_EVENTS:
        add("volcano_banned_root", _added_words(VOLC_GPT_BANNED, text, pool), "volkanda yasak kelime",
            "rocks fall and smash; no missiles, trails, streaks, explosions or showers.")
    if event == PYROCLASTIC:   # 11 Kas (A6)
        add("pyro_blast_word", _added_words(PYRO_GPT_BANNED, text, pool), "kül bulutunda patlama kelimesi",
            "the ash cloud pours, rolls, swallows and buries; never a fireball, blast, explosion or mushroom cloud.")
    if event in UPHILL_EVENTS:
        people_sents = " ".join(x for x in _sentences(text) if re.search(_PEOPLE_RX, x, re.IGNORECASE))
        add("people_uphill", _added_words(UPHILL_GPT_BANNED, people_sents, pool), "insan yönü (yokuş yukarı / akıntıya doğru)",
            "people run away from the flow along the street, never uphill, up the street or toward the mud or water.")
    add("sound_word", _added_words(SOUND_GPT_BANNED + SOUND_GPT_BANNED_EXTRA, text, pool), "ses kelimesi",
        "write only what is visible, never sounds.")
    add("abstract_final", _added_words(ABSTRACT_GPT_BANNED, text, pool), "soyut ifade",
        "end on a concrete visible hit, not on destruction, devastation, chaos or havoc.")
    if event in WATER_DROP_EVENTS:
        add("heli_water_shape", _added_words(HELI_WATER_GPT_BANNED, text, pool), "su sütun/fışkırma gibi",
            "the bucket releases its whole load at once in a wide falling sheet; never a column, stream, jet or spray.")
    veh_sents = " ".join(x for x in _sentences(text) if re.search(rf"\b{_VEH_RX}\b|minibus", x, re.IGNORECASE))
    moves = [w for w in _added_words(VEHICLE_MOTION_GPT_BANNED, veh_sents, pool)
             # "cascading" sadece araç öznesiyle ("cars cascading"; "the deluge cascading over its path" su)
             if not w.startswith("cascad") or re.search(rf"\b{_VEH_RX}\b(?:\W+\w+){{0,2}}\W+{w}", veh_sents,
                                                        re.IGNORECASE)]
    add("vehicle_motion", moves, "araca uydurma hareket",
        "the vehicle only does what the given event says; no lifting, spinning, tumbling or cascading.")
    return out


def gpt_quality_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    """31 Eki kapıları (GPT çıktısı ve kod yedeği aynı denetim): çapa, yangın kökleri, insan + scatter, uydurma araç
    hareketi. 31 Eki (3): gpt_added_issues (scramble, volkan kökleri, insan yönü, ses, soyut final, helikopter suyu,
    araç hareketi)."""
    event = spec["event"]
    out = beat_anchor_issues(spec, slices) + gpt_added_issues(spec, slices)
    gpt_text = " ".join(slices.get(f, "") for f in SLICE_FIELDS)
    if event in FIRE_EVENTS:
        roots = fire_root_words(gpt_text)
        if roots:
            out.append(_issue("fire_banned_root", f"yangında yasak kök ({', '.join(roots)})",
                              f"Remove {', '.join(repr(w) for w in roots)}: fire burns, spreads, engulfs and collapses "
                              f"things; nothing explodes, disintegrates or flows like a torrent."))
    if event in FLOOD_GATE_EVENTS:   # 3 Kas (sel su kontrolü): yasak kökler
        out += flood_root_issues(spec, slices)
        # 6 Kas (kilit): 4 Kas (A4) flood_people_loss_issues PASİF (hikâye ekseniyle birlikte; fonksiyon duruyor)
    out += liberty_gate_issues(spec, slices)   # 4 Kas (B11): sadece Özgürlük Anıtı
    scattered = people_scatter(gpt_text)
    if scattered:
        out.append(_issue("people_scatter", f"insanlar dağılmaz, koşar ({'; '.join(scattered)})",
                          "People never 'scatter': write that they run, sprint or flee."))
    pools = {"slice_1_rest": spec["key_visual"],
             "slice_2": EVENT_BEATS[event]["slice_2"][spec["beat_2"]]["text"],
             "slice_3": EVENT_BEATS[event]["slice_3"][spec["beat_3"]]["text"]}
    for f in SLICE_FIELDS:
        moves = invented_vehicle_moves(slices.get(f, ""), pools[f])
        if moves:
            label = SLICE_LABELS[SLICE_FIELDS.index(f)]
            out.append(_issue("invented_vehicle_move", f"{label}: araca havuzda olmayan hareket ({', '.join(moves)})",
                              f"In '{f}' remove {', '.join(repr(w) for w in moves)}: the vehicle only does what the "
                              f"given event says."))
    return out

# Sert kurallara 16 Eki eklemeleri (yapılandırılmış hat, sadece GPT'nin yazdığı üç dilim; mevcut kurallar aynen durur):
# çekim/kayıt kelimeleri (b kuralının "camera/video/phone/footage" listesine ek), ülke/bölge adı, can kaybı. Eski hat
# (story_rule_issues) değişmez. "die/dies" yok ("the flames die down"), "kill" yok ("kill the flames"), "bodies" yok
# ("car bodies"), "alpine" yok (sıfat).
HARD_CAMERA_EXTRA = ("filming", "filmed", "recording", "recorded", "camcorder", "smartphone", "cellphone")
HARD_PLACE_NAMES = ("turkey", "türkiye", "turkish", "syria", "syrian", "japan", "japanese", "italy", "italian", "greece",
                    "greek", "iran", "iranian", "nepal", "mexico", "mexican", "chile", "haiti", "china", "chinese",
                    "india", "indian", "pakistan", "afghanistan", "morocco", "moroccan", "ecuador", "peru", "indonesia",
                    "philippines", "istanbul", "ankara", "izmir", "antakya", "hatay", "tokyo", "kobe", "rome", "athens",
                    "tehran", "kathmandu", "usa", "u.s.", "america", "american", "united states", "california",
                    "florida", "texas", "carolina", "europe", "european", "asia", "asian", "africa", "african",
                    "australia", "australian", "canada", "canadian", "brazil", "spain", "spanish", "france", "french",
                    "germany", "german", "britain", "british", "england", "portugal", "norway", "norwegian",
                    "switzerland", "swiss", "austria", "austrian", "alps", "himalaya", "himalayas", "sahara",
                    "mediterranean", "riviera", "caribbean", "hawaii", "scandinavia", "scandinavian", "middle east",
                    "tunisia", "tunisian", "dubai", "qatar", "taiwan", "holland", "dutch", "netherlands", "iceland")
HARD_DEATH = ("dead", "death", "deaths", "died", "killed", "corpse", "corpses", "victim", "victims", "casualty",
              "casualties", "blood", "bloody", "bloodied", "injured", "injury", "injuries", "wounded", "lifeless",
              "fatal", "fatally", "perish", "perished")
HARD_EXTRA_RULES = (
    ("hard_camera", HARD_CAMERA_EXTRA, "çekim/kayıt kelimesi",
     "Remove {words}: describe only the scene itself, never filming or recording."),
    ("hard_place_name", HARD_PLACE_NAMES, "ülke/bölge adı",
     "Remove {words}: never name a country, city or region."),
    ("hard_death", HARD_DEATH, "can kaybı ifadesi",
     "Remove {words}: no dead, injured or bleeding people."),
)


# 17 Eki, Bahadır (yumuşak kapı düzeltmesi): bu olaylarda "başka beat'e daha çok benziyor" kontrolü yalnızca seçilen
# beat'in kendi nesnesi cümlede YOKSA devreye girer (o durumda zaten beat_object reddi verilir). Sebep: helikopterde
# su bırakma beat'leri (F1 su/alev, F2 çatılar, F5 ev) aynı su kelimelerini paylaşıyor; "A cascade of water hits a
# burning house" F5 için doğru cümle, F1'in nesnesi (water, cascade) daha çok geçtiği için reddediliyordu (2i).
OWN_OBJECT_ENOUGH_EVENTS = (HELICOPTER,)


def beat_object_terms(spec: dict, slot: str, bid: str) -> tuple[str, ...]:
    """Beat'in ana nesne grubu: araçlı beat'te seçilen aracın terimleri, diğerlerinde OBJECT_GROUPS'un gösterdiği
    mevcut terim grubu."""
    beat = EVENT_BEATS[spec["event"]][slot][bid]
    if "{vehicle}" in beat["text"]:
        return spec_vehicle_terms(spec)
    return tuple(beat["terms"][OBJECT_GROUPS[spec["event"]][bid]])


def _object_spans(terms, text: str) -> list[tuple[int, int]]:
    """Nesnenin metindeki anılma yerleri; iç içe eşleşmeler birleşir ("palm tree" = 1 yer)."""
    from core.creative_pipeline import term_pattern
    low = (text or "").lower()
    merged: list[list[int]] = []
    for s, e in sorted((m.start(), m.end()) for t in terms for m in term_pattern(t).finditer(low)):
        if merged and s < merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return [tuple(x) for x in merged]


def object_mentions(terms, text: str, exclude: list[tuple[int, int]] = ()) -> int:
    """Nesnenin kaç ayrı yerde anıldığı; exclude ile çakışan yerler sayılmaz (seçilen beat'in kendi nesnesi)."""
    return sum(1 for s, e in _object_spans(terms, text) if not any(s < xe and xs < e for xs, xe in exclude))


def _group_match_ratio(beat: dict, text: str) -> float:
    return sum(1 for g in beat["terms"] if find_terms(g, text)) / len(beat["terms"])


def soft_beat_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    """Yumuşak beat kontrolü (16 Eki): (i) seçilen beat'in nesnesi dilimde var mı; (ii) aynı dilimde seçilmeyen ve
    nesnesi farklı bir beat cümleye daha çok benziyor mu: o beat'in nesnesi (seçilen nesneyle çakışmayan yerlerde)
    daha çok anılıyor VE o beat'in terim gruplarından en az seçilen kadarı cümlede var. Terim grupları sadece bu
    karşılaştırmada kullanılır, tek başına kapı değil (fiil zinciri ret sebebi olmaz)."""
    event, out = spec["event"], []
    beats = EVENT_BEATS[event]
    for slot, bid in (("slice_2", spec["beat_2"]), ("slice_3", spec["beat_3"])):
        text = slices.get(slot, "")
        label = "4-9s" if slot == "slice_2" else "9-15s"
        own = beat_object_terms(spec, slot, bid)
        own_spans = _object_spans(own, text)
        event_text = beat_text(event, slot, bid, spec["vehicle"])
        if not own_spans:
            if "{vehicle}" in beats[slot][bid]["text"]:   # araçlı beat'in nesnesi araç: eski araç kuralının metni
                out.append(_issue("beat_vehicle", f"{label}: araç ({spec['vehicle']})",
                                  f"'{slot}' must name the {spec['vehicle']}."))
            else:
                out.append(_issue("beat_object", f"{label}: seçilen olayın nesnesi ({bid}: {own[0]}) yok",
                                  f"'{slot}' must clearly show this event: {event_text}."))
            continue
        if event in OWN_OBJECT_ENOUGH_EVENTS:   # 17 Eki: kendi nesnesi varsa benzerlik kontrolü yok (helikopter)
            continue
        # 11 Kas (3): HEDEF 8 (ilk 5 kilitli olay dahil) hikâyesi koddan, birebir; diğer olaylarda koşul aynen
        if (event not in VERBATIM_OFF_EVENTS or code_story(event)) and text in verbatim_forms(spec, slot):
            # 3 Kas (sel su kontrolü): VERBATIM dilim seçilen havuz metninin kendisi; "başka olaya benziyor" kıyası
            # GPT'nin başka olayı anlatmasını yakalamak için (sel D18 havuz metni D10'a benzetiliyordu)
            continue
        own_ratio = _group_match_ratio(beats[slot][bid], text)
        # 3 Kas (sel su kontrolü): kilitsiz olaylarda pasif öğe (DISABLED_BEATS, seçilemez) benzerlik adayı değil (sel
        # D18 pasif D9'a benzetiliyordu). Kilitli olaylarda davranış aynı.
        off = disabled_beats(event) if event not in VERBATIM_OFF_EVENTS else set()
        for other in beats[slot]:
            if other in off:
                continue
            terms = beat_object_terms(spec, slot, other)
            if other == bid or set(terms) == set(own):
                continue
            if (object_mentions(terms, text, own_spans) > len(own_spans)
                    and _group_match_ratio(beats[slot][other], text) >= own_ratio):
                out.append(_issue("beat_other_object", f"{label}: cümle başka olaya ({other}) daha çok benziyor",
                                  f"'{slot}' must show this event, not another one: {event_text}."))
                break
    return out


def strict_beat_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    """ESKİ (16 Eki öncesi) beat kapısı: araç adı + tüm terim grupları (fiil zinciri dahil). Artık kapı değil; sadece
    kuru prova raporunda "eski kapıda geçer miydi" ölçümü için."""
    event, out = spec["event"], []
    beats = EVENT_BEATS[event]
    s2, s3 = slices.get("slice_2", ""), slices.get("slice_3", "")
    if "{vehicle}" in beats["slice_2"][spec["beat_2"]]["text"] and not find_terms(spec_vehicle_terms(spec), s2):
        out.append(_issue("beat_vehicle", f"4-9s: araç ({spec['vehicle']})",
                          f"'slice_2' must name the {spec['vehicle']}."))
    for slot, bid, text in (("slice_2", spec["beat_2"], s2), ("slice_3", spec["beat_3"], s3)):
        if beat_missing(beats[slot][bid], text):
            label = "4-9s" if slot == "slice_2" else "9-15s"
            out.append(_issue("beat_terms", f"{label}: seçilen olay ({bid}) görünmüyor",
                              f"'{slot}' must clearly show this event: {beat_text(event, slot, bid, spec['vehicle'])}."))
    return out


def hard_extra_issues(slices: dict[str, str]) -> list[dict]:
    """16 Eki sert eklemeleri (çekim kelimesi, ülke/bölge adı, can kaybı), GPT'nin yazdığı üç dilimde."""
    text = " ".join(slices.get(f, "") for f in SLICE_FIELDS)
    out = []
    for code, terms, missing, feedback in HARD_EXTRA_RULES:
        found = find_terms(terms, text)
        if found:
            out.append(_issue(code, f"{missing} ({', '.join(found)})",
                              feedback.format(words=", ".join(repr(w) for w in found))))
    return out


# ── Yangın kapıları (TASLAK, 8 Eki, Bahadır). Sadece FIRE_EVENTS; diğer olayların denetimi değişmez. ─────────────
# Yağmur/ıslaklık yasağı: kilit cümle, havuz, hava, yer metni, stil eki ve GPT hikâyesinde. "rain" fiili sadece
# yanan/düşen bir şeyle birlikte geçerse serbest ("embers rain onto", "raining burning debris": Bahadır'ın kendi
# metinleri); yağış anlamındaki her "rain" reddedilir.
NO_RAIN_EVENTS = FIRE_EVENTS + VOLCANO_EVENTS   # 10 Eki: volkan da ateş benzeri (yağmur yok, "fall/shower")
_FIRE_WET = ("wet", "wetness", "soak", "drench", "rain-soaked", "waterlogged", "puddle", "downpour", "drizzle",
             "rainfall", "rainstorm", "raindrop", "rainwater", "rainy", "sleet", "damp", "monsoon")
_RAIN_TOKENS = ("rain", "rains", "rained", "raining")
_RAIN_FALLING_OK = ("ember", "spark", "cinder", "ash", "debris", "glass", "shard", "burning", "flaming", "glowing",
                    "fragment", "panel", "branch", "piece", "firebrand", "rubble", "flame")
_RAIN_WINDOW = 3
# Volkan bombaları (10 Eki, Bahadır): bu dilimlerde genel/küçük taş anlatımı (_VOLC_SMALL_ROCKS) reddedilir
VOLC_SINGLE_ROCK_SLICES = {VOLCANIC_BOMBS: ("slice_2", "slice_3")}
# Olaya özel yasak kelimeler, GPT'nin yazdığı üç dilimde (13 Eki, çığ; mekanizma lav için kurulmuştu):
# (kod, terimler, Telegram satırı, GPT geri bildirimi)
EVENT_BANNED_WORDS = {e: (("avalanche_banned", _AVA_BANNED, "çığda yasak kelime",
                           "Remove {words}: the avalanche itself is the only actor; no rescue, vehicles, boats, sirens or "
                           "readable text."),
                          ("avalanche_no_slow", _AVA_SLOW, "çığ yavaş/sakin değil",
                           "A powder avalanche moves at over 100 km/h and is violent: remove {words}."))
                      for e in AVALANCHE_EVENTS}
# 14 Eki, Bahadır: deprem yasakları (ölü/yaralı/gömülme/kurtarma, araç ve gemi, ülke/şehir adı, yazı) ve yavaşlatıcılar
# (bina ani ve hızlı çöker)
EVENT_BANNED_WORDS.update({e: (("earthquake_banned", _EQ_BANNED, "depremde yasak kelime",
                                "Remove {words}: show only the buildings collapsing; no dead, injured or trapped "
                                "people, no rescue, no vehicles or boats, no country or city names, no readable text."),
                               ("earthquake_no_slow", _EQ_SLOW, "deprem yavaş/sakin değil",
                                "The buildings collapse suddenly and fast: remove {words}."))
                           for e in EARTHQUAKE_EVENTS})
# 29 Eki, Bahadır (ek kural): meteorda sakin/atmosferik fiil yok; 0. saniyeden 15. saniyeye aksiyon kesintisiz
EVENT_BANNED_WORDS[METEOR] = (("meteor_no_static", METEOR_STATIC, "meteorda durağan/sakin fiil",
                               "Every second is violent, nonstop action: remove {words}. No one stands or watches; "
                               "nothing drifts, billows or moves slowly."),
                              # 29 Eki (2): tek meteor, tsunami değil
                              ("meteor_one_impact", METEOR_ONE_BANNED, "meteorda ikinci meteor / parça yağmuru",
                               "There is only one meteor and one impact; nothing else falls from the sky: remove "
                               "{words}."),
                              ("meteor_no_tsunami", METEOR_TSUNAMI_BANNED, "meteorda tsunami / kahverengi su",
                               "The water is a low, wide, white, foaming, steaming flood, never a tsunami or a brown "
                               "rising wall: remove {words}."))
# 175 kelime kapısı olan olaylar (13 Eki: volkan + çığ; 14 Eki: deprem)
# ── Tüm eksenlerde tekrar önleme (21 Eki 2026, Gece 1 / Aşama 3) ──────────────────────────────────────────────────
# Spot, ışık/hava, araç, kişi sayısı: son AXIS_BLOCK kullanılan değer seçilemez. 2 ya da daha az seçenekli eksende
# sadece son 1, tek seçenekli eksende hiç eleme yok. Geçmiş Notion "Eksenler" alanından (iptaller dahil), okunamazsa
# süreç hafızası (_AXES_MEMORY). Boş geçmişte aday listesi tam liste: rastgele çekim eskisiyle birebir aynı.
AXIS_BLOCK = 2
_AXES_MEMORY: dict[str, list[dict]] = {}
_AXES_MEMORY_LIMIT = 12


def axis_block_depth(n_options: int) -> int:
    return 0 if n_options <= 1 else (1 if n_options <= 2 else AXIS_BLOCK)


def lru_axis(options: list, used: list) -> tuple[list, list]:
    """(adaylar, elenenler). used eskiden yeniye; boş değerler sayılmaz. Seçenek sırası korunur."""
    depth = axis_block_depth(len(set(options)))
    recent = [u for u in used if u is not None and u != ""][-depth:] if depth else []
    blocked = set(recent)
    cands = [o for o in options if o not in blocked]
    if not cands:   # güvenlik: hepsi eleniyorsa eleme yok
        return list(options), []
    return cands, [o for o in options if o in blocked]


def remember_axes(event: str, axes: dict) -> None:
    """Seçim anında eksen değerlerini süreç hafızasına yazar (Notion okunamazsa yedek)."""
    with _ENV_LOCK:
        mem = _AXES_MEMORY.setdefault(event, [])
        mem.append(dict(axes))
        del mem[:-_AXES_MEMORY_LIMIT]


def axes_memory(event: str) -> list[dict]:
    with _ENV_LOCK:
        return [dict(a) for a in _AXES_MEMORY.get(event, [])]


WORD_CAP_EVENTS = VOLCANO_EVENTS + AVALANCHE_EVENTS + EARTHQUAKE_EVENTS + (FIRE_TORNADO,)   # 15 Eki (2)
WORD_CAP_EVENTS += (FLOOD, TIDAL)   # 21 Eki (Aşama 5): sel ve kıyı dalga da 175 tavanlı (GPT bütçesi + kod yedeği)
WORD_CAP_EVENTS += METEOR_EVENTS   # 29 Eki: meteor
WORD_CAP_EVENTS += (LIBERTY,)      # 4 Kas: Özgürlük Anıtı

# ── Ortam havuzu (14 Eki (4), Bahadır; şimdilik sadece çığ) ──────────────────────────────────────────────────────────
# Ders: köy ve kayak videoları birbirinin aynısıydı (aynı balkon korkuluğu, aynı bulut, aynı koşan insanlar). Her
# üretimde dağ, yerleşim, ışık ve kamera noktası koddan seçilir; menüde ek ekran yok, GPT'ye yeni kural yok. Ortam
# satırı stil ekine girer ("Setting: dağ, yerleşim, ışık."). LRU kategori bazında (köy, kayak, orman ortak): her
# eksende son ENV_BLOCK üretimin değerleri elenir, aday kalmazsa 1'e düşer. Ülke, şehir, bayrak, yazı yok (testli).
# 14 Eki, Bahadır: deprem de ortam havuzunda (şehir, sokak, ışık + kamera noktası; EQ_ENV_AXES). LRU her kategoride
# ayrı (çığ ve deprem birbirini elemez).
ENV_EVENTS = AVALANCHE_EVENTS + EARTHQUAKE_EVENTS
ENV_AXES = {
    # 14 Eki (5), Bahadır kararı: "wide rounded snowy highlands" yamaç dik görünmeyebilir; "wide snowy highlands
    # below a steep slope" (Bahadır'ın 10 kelimelik metni 15 kelime sınırına sığmıyordu, kısaltıldı)
    "mountain": ("jagged rocky peaks", "wide snowy highlands below a steep slope", "steep forested slopes",
                 "sheer cliffs above a narrow valley"),
    "village": ("dark timber chalets", "red timber houses", "log cabins and a large lodge", "stone-and-timber houses",
                "tall narrow wooden houses with heavy roofs"),
    "light": ("heavy overcast sky", "falling snow and low cloud", "pale low winter sun",
              "late-afternoon blue-grey light", "bright cold sunny day"),
}
ENV_BLOCK = 2
SETTING_MAX_WORDS = 15
# Beat uyumu: taş BİNA maddeleri (taş dağ evi, taş servis binası, taş çiftlik evi ve ahır kapısı, taş ev) tamamen
# kütük yerleşimde anlamsız; bu maddeler seçilince o yerleşim elenir. Taş ahır (A4) ve istinat duvarı (B4) her
# yerleşimde olur (ahşap köylerde de taş ahır ve duvar bulunur).
STONE_BUILDING_BEATS = {AVALANCHE_VILLAGE: {"B1"}, AVALANCHE_SKI: {"C5"}, AVALANCHE_FOREST: {"E3", "E7"}}   # 18 Eki: E5 -> E7
WOOD_ONLY_VILLAGES = ("log cabins and a large lodge",)
_ENV_MEMORY: list[dict] = []
_ENV_MEMORY_LIMIT = 12
_ENV_LOCK = threading.Lock()

# ── 🏚️ Deprem ortamı (14 Eki, Bahadır). Eksenler: şehir (yerleşim), sokak, ışık; LRU son 2 (aday kalmazsa 1, sonra 0),
# satır en fazla 15 kelime. Uyum (kodda):
# - Apartman olayı: beton/yamaç/cadde apartmanları; "narrow residential street" yok.
# - Eski sokak: tuğla-taş konutlar ve yamaçta eski taş evler (Bahadır: "taş evlerle uyumlu ifade"); "wide avenue" yok.
# - "apartment blocks lining a wide avenue" sadece meydan kenarıyla (sakin sokakla çelişir, "wide avenue" tekrar olur).
# - Beyaz üstüne beyaz: "hazy dusty morning" seçilince şehir koyu tonlu ifadesiyle yazılır (EQ_DARK_CITY).
# 3 Kas 2026, Bahadır (toplu düzeltme, Aşama 7): deprem ortamlarında modern yapılar (cam cepheli ofis blokları, beton
# apartmanlar, modern caddeler). Çok eski taş yapı ortamları PASİF (EQ_PASSIVE_CITIES; silinmedi), "Eski sokak" olayı
# pasif (skeleton_pipeline.DISABLED_EVENTS). Mevcut modern/nötr ortamlar KANITLI; yeni modern ortamlar DENEME
# (EQ_TRIAL_VALUES: aday üçlülerin en fazla %20'si, son üretimde deneme değeri geçtiyse gelmez).
EQ_ENV_AXES = {
    "city": ("concrete mid-rise apartment blocks", "old brick-and-stone residential buildings",
             "a dense hillside neighbourhood of apartment blocks", "apartment blocks lining a wide avenue",
             "a dense hillside neighbourhood of old stone houses",
             "glass-fronted office blocks beside modern apartments", "modern concrete apartment blocks and offices"),
    "light": ("hazy dusty morning", "heavy grey overcast sky", "late-afternoon low sun", "blue dawn light"),
    "street": ("wide avenue", "narrow residential street", "tree-lined square edge", "quiet residential street",
               "busy modern boulevard"),
}
EQ_PASSIVE_CITIES = ("old brick-and-stone residential buildings", "a dense hillside neighbourhood of old stone houses")
EQ_TRIAL_VALUES = {"glass-fronted office blocks beside modern apartments", "modern concrete apartment blocks and offices",
                   "busy modern boulevard"}
EQ_TRIAL_SHARE = 0.20
EQ_EVENT_CITIES = {
    EARTHQUAKE_APARTMENT: ("concrete mid-rise apartment blocks", "a dense hillside neighbourhood of apartment blocks",
                           "apartment blocks lining a wide avenue",
                           "glass-fronted office blocks beside modern apartments",   # 3 Kas: DENEME
                           "modern concrete apartment blocks and offices"),          # 3 Kas: DENEME
    EARTHQUAKE_OLD_STREET: ("old brick-and-stone residential buildings",
                            "a dense hillside neighbourhood of old stone houses"),
}
EQ_EVENT_STREETS = {
    EARTHQUAKE_APARTMENT: ("wide avenue", "tree-lined square edge", "quiet residential street",
                           "busy modern boulevard"),   # 3 Kas: DENEME
    EARTHQUAKE_OLD_STREET: ("narrow residential street", "tree-lined square edge", "quiet residential street"),
}
EQ_AVENUE_CITY = "apartment blocks lining a wide avenue"
EQ_AVENUE_STREETS = ("tree-lined square edge",)   # "wide avenue" sokağı şehirde zaten var (tekrar olmasın)
EQ_HAZY_LIGHT = "hazy dusty morning"
EQ_DARK_CITY = {
    "concrete mid-rise apartment blocks": "dark grey concrete mid-rise apartment blocks",
    "a dense hillside neighbourhood of apartment blocks": "a dense hillside neighbourhood of dark apartment blocks",
    "apartment blocks lining a wide avenue": "dark-toned apartment blocks lining a wide avenue",
    "old brick-and-stone residential buildings": "dark old brick-and-stone residential buildings",
    "a dense hillside neighbourhood of old stone houses": "a dense hillside neighbourhood of dark stone houses",
    "glass-fronted office blocks beside modern apartments": "dark glass-fronted office blocks beside modern apartments",
    "modern concrete apartment blocks and offices": "dark modern concrete apartment blocks and offices",
}
_EQ_ENV_MEMORY: list[dict] = []


def _is_eq_env(env: dict) -> bool:
    return "city" in env


def eq_city_text(env: dict) -> str:
    """Prompta giden şehir ifadesi (pus/toz ışığında koyu tonlu)."""
    return EQ_DARK_CITY[env["city"]] if env["light"] == EQ_HAZY_LIGHT else env["city"]


def setting_line(env: dict) -> str:
    if _is_eq_env(env):   # 14 Eki: deprem
        return f"Setting: {eq_city_text(env)}, {env['street']}, {env['light']}."
    return f"Setting: {env['mountain']}, {env['village']}, {env['light']}."


def env_weather(env: dict) -> str:
    """GPT'ye giden WEATHER satırı (ortamın kendisi)."""
    if _is_eq_env(env):
        return f"{eq_city_text(env)}, {env['street']}, {env['light']}"
    return f"{env['mountain']}, {env['village']}, {env['light']}"


def environment_label(env: dict) -> str:
    """Telegram onay/Notion satırı (Bahadır okusun diye; değerler prompttaki İngilizce metin)."""
    if _is_eq_env(env):
        return (f"Ortam: şehir = {eq_city_text(env)} · sokak = {env['street']} · ışık = {env['light']} · "
                f"kamera = {env['spot']}")
    return (f"Ortam: dağ = {env['mountain']} · yerleşim = {env['village']} · ışık = {env['light']} · "
            f"kamera = {env['spot']}")


def _env_memory(event: str) -> list[dict]:
    return _EQ_ENV_MEMORY if event in EARTHQUAKE_EVENTS else _ENV_MEMORY


def _lru_candidates(values, used: list) -> list:
    for depth in (ENV_BLOCK, 1, 0):
        blocked = set(used[-depth:]) if depth else set()
        left = [v for v in values if v not in blocked]
        if left:
            return left
    return list(values)


def choose_env_spot(event: str, spots: list[str], rng: random.Random | None = None,
                    used: list[str] | None = None) -> str:
    """Kamera noktası ekseni: kategoride son ENV_BLOCK üretimin noktaları elenir (aday kalmazsa 1). used: 21 Eki,
    Notion'dan kurulan kategori geçmişi (eskiden yeniye); None ise süreç hafızası."""
    rng = rng or random
    if used is None:
        with _ENV_LOCK:
            used = [m["spot"] for m in _env_memory(event)]
    return rng.choice(_lru_candidates(spots, [u for u in used if u]))


def choose_environment(event: str, spot: str, b2: str, b3: str, rng: random.Random | None = None,
                       mem: list[dict] | None = None) -> dict:
    """Dağ, yerleşim, ışık: LRU + beat uyumu + satır en fazla SETTING_MAX_WORDS kelime. Aday kalmazsa StructureError.
    mem: 21 Eki, Notion'dan kurulan kategori ortam geçmişi (eskiden yeniye); None ise süreç hafızası."""
    rng = rng or random
    if event in EARTHQUAKE_EVENTS:
        return _choose_eq_environment(event, spot, rng, mem)
    if mem is None:
        with _ENV_LOCK:
            mem = list(_ENV_MEMORY)
    mem = [m for m in mem if m and all(m.get(a) for a in ("mountain", "village", "light"))]
    villages = ENV_AXES["village"]
    if {b2, b3} & STONE_BUILDING_BEATS.get(event, set()):
        villages = tuple(v for v in villages if v not in WOOD_ONLY_VILLAGES)
    cands = {"mountain": _lru_candidates(ENV_AXES["mountain"], [m["mountain"] for m in mem]),
             "village": _lru_candidates(villages, [m["village"] for m in mem]),
             "light": _lru_candidates(ENV_AXES["light"], [m["light"] for m in mem])}
    combos = [{"mountain": m, "village": v, "light": li} for m in cands["mountain"] for v in cands["village"]
              for li in cands["light"]
              if len(setting_line({"mountain": m, "village": v, "light": li}).split()) <= SETTING_MAX_WORDS]
    if not combos:
        raise StructureError(f"{event}: ortam adayı kalmadı ({cands})")
    return {**rng.choice(combos), "spot": spot}


def _choose_eq_environment(event: str, spot: str, rng, mem: list[dict] | None = None) -> dict:
    """Deprem: şehir, sokak, ışık. Her eksende son ENV_BLOCK üretimin değeri elenir; uyumlu ve en fazla 15 kelimelik
    üçlü kalmazsa derinlik birlikte 1'e, sonra 0'a düşer."""
    if mem is None:
        with _ENV_LOCK:
            mem = list(_EQ_ENV_MEMORY)
    mem = [m for m in mem if m and all(m.get(a) for a in ("city", "street", "light"))]

    def is_trial(env):   # 3 Kas (Aşama 7): yeni modern ortamlar DENEME
        return bool({env["city"], env["street"]} & EQ_TRIAL_VALUES)

    def candidates(depth):
        recent = mem[-depth:] if depth else []
        blocked = {a: {m[a] for m in recent} for a in ("city", "street", "light")}
        combos = []
        for c in EQ_EVENT_CITIES[event]:
            # 3 Kas (Aşama 7): eski taş yapı ortamları pasif. Olayın tüm şehirleri pasifse (pasif "Eski sokak" olayı koddan
            # doğrudan çağrılırsa) eski hâli: olay zaten menüde ve rotasyonda yok
            if c in EQ_PASSIVE_CITIES and not set(EQ_EVENT_CITIES[event]) <= set(EQ_PASSIVE_CITIES):
                continue
            for st in EQ_EVENT_STREETS[event]:
                for li in EQ_ENV_AXES["light"]:
                    if c in blocked["city"] or st in blocked["street"] or li in blocked["light"]:
                        continue
                    if c == EQ_AVENUE_CITY and st not in EQ_AVENUE_STREETS:
                        continue
                    env = {"city": c, "street": st, "light": li}
                    if len(setting_line(env).split()) <= SETTING_MAX_WORDS:
                        combos.append(env)
        return combos
    has_trial = any(is_trial(e) for e in candidates(0))
    # Deneme kararı önce (en fazla %20; son üretim deneme ise hayır), sonra derinlik döngüsü o grupta; grupta aday
    # kalmazsa diğer grup (aday tükenmez). Deneme değeri olmayan olayda eski yol (rastgele çekim sırası aynı).
    want_trial = has_trial and not (mem and is_trial(mem[-1])) and rng.random() < EQ_TRIAL_SHARE
    groups = ((lambda e: is_trial(e) == want_trial), (lambda e: True)) if has_trial else ((lambda e: True),)
    for keep in groups:
        for depth in (ENV_BLOCK, 1, 0):
            combos = [e for e in candidates(depth) if keep(e)]
            if combos:
                return {**rng.choice(combos), "spot": spot}
    raise StructureError(f"{event}: deprem ortam adayı kalmadı")


def remember_environment(env: dict) -> None:
    mem = _EQ_ENV_MEMORY if _is_eq_env(env) else _ENV_MEMORY
    with _ENV_LOCK:
        mem.append(dict(env))
        del mem[:-_ENV_MEMORY_LIMIT]


# ── ☄️ Meteor ortam ekseni (29 Eki, Bahadır; metinler birebir). Kadraj = kamera noktası (spot, son 2 hariç), ışık =
# iskeletin hava listesi (son 2 hariç), ortam = aşağıdaki 4 seçenek (son 2 hariç, olayın eksen geçmişindeki "env").
# Stil ekine "Setting: ortam, ışık." satırı, GPT'ye PLACE satırı olarak gider.
METEOR_ENVS = {"O1": "white modern Mediterranean villas with glass railings and pools",
               "O2": "modern glass houses stepped down a green hillside",
               "O3": "a palm-lined coastal suburb of modern homes",
               # 3 Kas 2026, Bahadır (Aşama 6): farklı kıyı, DENEME (proven_axes.EXTRA_TRIALS); yüksek kule yok (O4 dersi)
               "O5": "a sandy bay lined with low modern beach hotels"}
# 29 Eki (3), Bahadır: O4 pasif (2. test videosunda yüksek kuleler sebepsiz yer ve şekil değiştirdi). Kimlik tekrar
# kullanılmaz; eski Notion kaydındaki "O4" tekrar önlemede zararsız.
METEOR_RETIRED_ENVS = {"O4": "modern seafront apartment towers and low houses along a promenade"}
SETTING_EVENTS = ENV_EVENTS + METEOR_EVENTS   # build_spec: ortam satırı taşıyabilen olaylar


def choose_meteor_env(rng: random.Random | None = None, used: list[str] | None = None) -> str:
    """Meteor ortamı: son 2 üretimin ortamı elenir (lru_axis), kalanlardan rastgele."""
    return (rng or random).choice(lru_axis(list(METEOR_ENVS), used or [])[0])


def meteor_setting(env: str, light: str) -> str:
    return f"Setting: {METEOR_ENVS[env]}, {light}."


# ── 🔥 Ateş hortumu ortam ekseni (16 Eki, Bahadır) ────────────────────────────────────────────────────────────────
# Ders: canlı üretimlerde hortum ilk 10 sn boş yanan tarlada ilerledi, ev en sonda göründü (kilit cümle "burning
# roadside ... a field of flames", noktalar "valley road"). Sahne her zaman içinde ev olan, ağaçlık bir yerleşim; açık
# arazi yok. Her ortamın kendi kilit cümlesi ve iki kamera noktası var. LRU: son FIRE_TOR_ENV_BLOCK ortam elenir (3
# ortamda art arda aynı ortam gelmez). Süreç hafızası (çığ gibi). Kilit cümlelerde ve noktalarda açık arazi sözcüğü yok,
# her kilit cümlede ev ve ağaç birlikte (testli). Stil ekinde "Setting:" satırı yok: ortam kilit cümle + yer metni +
# kamera noktasıyla söylenir.
FIRE_TOR_ENVS = {
    "forest_edge": {"label": "orman kenarı yerleşim",
                    "key": EVENT_KEY_VISUAL[FIRE_TORNADO],
                    "spots": ("High balcony at the edge of a wooded neighborhood",
                              "Rooftop terrace above a wooded residential area")},
    "tree_street": {"label": "ağaçlık mahalle sokağı",
                    "key": "A colossal spinning fire tornado, a twisting funnel several times taller than the houses "
                           "and trees, tears down a burning tree-lined street, its wide base engulfing the houses and "
                           "cars along it.",
                    "spots": ("High balcony over a tree-lined residential street",
                              "Upper-floor terrace above a street of houses")},
    "village_woods": {"label": "köy kenarı, çevresi orman",
                      "key": "A colossal spinning fire tornado, a twisting funnel several times taller than the houses "
                             "and trees, tears from the burning woods into a village, its wide base engulfing the first "
                             "houses and trees.",
                      "spots": ("Hillside terrace above a village", "High balcony of a village house")},
}
FIRE_TOR_ENV_BLOCK = 2
# Kilit cümlede, yer metninde ve kamera noktasında olmaması gereken açık arazi sözcükleri (testli)
FIRE_TOR_OPEN_LAND = ("field", "roadside", "meadow", "farm", "farmland", "open land", "valley road", "pasture",
                      "prairie", "grassland", "empty lot", "vacant lot", "wasteland")
_FIRE_TOR_ENV_MEMORY: list[str] = []


def fire_env_of_spot(spot: str) -> str:
    for name, env in FIRE_TOR_ENVS.items():
        if spot in env["spots"]:
            return name
    raise StructureError(f"Ateş hortumu kamera noktası hiçbir ortamda yok: {spot}")


# 12 Kas 2026, Bahadır: ⭐ Hit kalıbı modu (core/hit_prompts.py). Sadece o modda dolu: seçilen ortam zorlanır, hit
# çifti dışlanır. Varsayılan None: normal üretim yolu birebir aynı
HIT_OVERRIDE: contextvars.ContextVar = contextvars.ContextVar("hit_override", default=None)


def choose_fire_env(rng: random.Random | None = None, used: list[str] | None = None) -> str:
    """Ortam: son FIRE_TOR_ENV_BLOCK üretimin ortamları elenir (aday kalmazsa 1, sonra 0). used: 21 Eki, Notion
    geçmişi (eskiden yeniye); None ise süreç hafızası."""
    hit = HIT_OVERRIDE.get()
    if hit and hit.get("fire_env"):   # 12 Kas: ⭐ Hit kalıbı (Telegram'da seçilen ortam)
        return hit["fire_env"]
    if used is None:
        with _ENV_LOCK:
            used = list(_FIRE_TOR_ENV_MEMORY)
    used = [u for u in used if u]
    return (rng or random).choice(_lru_candidates_depth(list(FIRE_TOR_ENVS), used, FIRE_TOR_ENV_BLOCK))


def _lru_candidates_depth(values, used: list, block: int) -> list:
    for depth in (block, 1, 0):
        blocked = set(used[-depth:]) if depth else set()
        left = [v for v in values if v not in blocked]
        if left:
            return left
    return list(values)


def remember_fire_env(name: str) -> None:
    with _ENV_LOCK:
        _FIRE_TOR_ENV_MEMORY.append(name)
        del _FIRE_TOR_ENV_MEMORY[:-_ENV_MEMORY_LIMIT]


def fire_env_label(name: str, spot: str) -> str:
    """Telegram onay/Notion satırı (çığ/deprem biçimi)."""
    return f"Ortam: {FIRE_TOR_ENVS[name]['label']} ({name}) · kamera = {spot}"


# ── 🌋 Bombalar ve kül bulutu ortam ekseni + yer ağırlığı + ışık (18 Eki (3), Bahadır) ─────────────────────────────
# Hep aynı köy sokağı ve aynı gökyüzü çıkıyordu; yer eşit ağırlıkla, hafızasız seçiliyordu. Ortam (sk.VOLC_ENVS) kamera
# cümlesine ve GPT'nin PLACE satırına girer, kilit cümleye girmez. LRU: son VOLC_ENV_BLOCK ortam ve son VOLC_SPOT_BLOCK
# yer elenir (aday kalmazsa daha sığ), kalanlar ağırlıklı seçilir. Süreç hafızası (ateş hortumu gibi); yer geçmişi
# Notion kayıtlarından da okunur (combo_key'de yer var). Hava ağırlıklı rastgele (sk.VOLCANO_WEATHER_WEIGHTS).
VOLC_ENV_EVENTS = (PYROCLASTIC, VOLCANIC_BOMBS)
VOLC_ENV_BLOCK = 2
VOLC_SPOT_BLOCK = 2   # 21 Eki (Gece 1 / Aşama 3): tüm eksenlerde son 2 (önceki 1); ağırlıklar aynı
_VOLC_ENV_MEMORY: dict[str, list[str]] = {}
_VOLC_SPOT_MEMORY: dict[str, list[str]] = {}


def _weighted_choice(weights: dict[str, int], allowed: list[str], rng) -> str:
    keys = [k for k in weights if k in allowed]
    return (rng or random).choices(keys, weights=[weights[k] for k in keys], k=1)[0]


def choose_volc_env(event: str, rng: random.Random | None = None, used: list[str] | None = None) -> str:
    """Ortam: son VOLC_ENV_BLOCK üretimin ortamı elenir, kalanlardan ağırlıklı (olay başına ayrı hafıza). used: 21 Eki,
    Notion geçmişi (eskiden yeniye); None ise süreç hafızası."""
    if used is None:
        with _ENV_LOCK:
            used = list(_VOLC_ENV_MEMORY.get(event, []))
    used = [u for u in used if u]
    weights = VOLC_ENV_WEIGHTS[event]
    return _weighted_choice(weights, _lru_candidates_depth(list(weights), used, VOLC_ENV_BLOCK), rng)


def remember_volc_env(event: str, name: str) -> None:
    with _ENV_LOCK:
        mem = _VOLC_ENV_MEMORY.setdefault(event, [])
        mem.append(name)
        del mem[:-_ENV_MEMORY_LIMIT]


def volc_spot_weight(spot: str) -> int:
    return VOLC_SPOT_WEIGHTS[VOLC_SPOT_KIND[spot]]


def volc_spot_history(event: str, history: list[str]) -> list[str]:
    """Olayın yer geçmişi, eskiden yeniye: Notion kayıtları (combo_key) + süreç hafızası (daha yeni)."""
    with _ENV_LOCK:
        memory = list(_VOLC_SPOT_MEMORY.get(event, []))
    spots = {sp.lower(): sp for sp in EVENT_SKELETONS[event]["spots"]}
    notion = []
    for h in history or []:
        parts = (h or "").split("|")
        if len(parts) == 5 and parts[2].strip().lower() == event.lower():
            sp = spots.get(parts[3].split("#")[0].strip().lower())
            if sp:
                notion.append(sp)
    return notion + memory


def choose_volc_spot(event: str, history: list[str] | None = None, rng: random.Random | None = None,
                     used: list[str] | None = None) -> str:
    """Kamera noktası: son VOLC_SPOT_BLOCK yer elenir; kalanlardan ağırlıklı (balkon 2, çatı/yamaç 1). used: 21 Eki,
    Notion eksen geçmişi (eskiden yeniye); None ise combo_key geçmişi + süreç hafızası."""
    spots = list(EVENT_SKELETONS[event]["spots"])
    if used is None:
        used = volc_spot_history(event, history or [])
    left = _lru_candidates_depth(spots, [u for u in used if u], VOLC_SPOT_BLOCK)
    return _weighted_choice({sp: volc_spot_weight(sp) for sp in spots}, left, rng)


def remember_volc_spot(event: str, spot: str) -> None:
    with _ENV_LOCK:
        mem = _VOLC_SPOT_MEMORY.setdefault(event, [])
        mem.append(spot)
        del mem[:-_ENV_MEMORY_LIMIT]


def choose_volc_weather(event: str, rng: random.Random | None = None, used: list[str] | None = None) -> str:
    """Işık: ağırlıklı; 21 Eki: son AXIS_BLOCK ışık elenir (lru_axis), ağırlıklar aynı."""
    weights = VOLCANO_WEATHER_WEIGHTS[event]
    return _weighted_choice(weights, lru_axis(list(weights), used or [])[0], rng)


def volc_env_label(name: str, spot: str) -> str:
    """Telegram onay/Notion gövde satırı (ateş hortumu biçimi)."""
    return f"Ortam: {VOLC_ENVS[name]['label']} ({name}) · kamera = {spot}"


def volc_place(event: str, name: str) -> str:
    """GPT'ye giden PLACE: ortam metni + volkana göre konum (iskelet yer metninin sonu)."""
    tail = "on the lower flank of the volcano" if event == PYROCLASTIC else "below the erupting volcano"
    return f"{volc_env_text(event, name)}, {tail}"


def expected_key_visual(event: str, spot: str, opening: str | None = None) -> str:
    """Spec'in kilit cümlesi: ateş hortumunda kamera noktasının ortamından (16 Eki), diğer olaylarda sabit. Bilinmeyen
    olayda boş metin (son denetim tutmaz)."""
    if event == FIRE_TORNADO:
        return FIRE_TOR_ENVS[fire_env_of_spot(spot)]["key"]
    if opening and opening != "A":   # 21 Eki (Aşama 6): açılış varyantı (core/opening_axis.py); A = bugünkü
        from core.opening_axis import text as opening_text
        return opening_text(event, opening)
    return EVENT_KEY_VISUAL.get(event, "")


def event_key_visual(event: str, fire_env: str | None = None) -> str:
    """Olayın kilit cümlesi. Ateş hortumunda seçilen ortamınki (16 Eki), diğer olaylarda EVENT_KEY_VISUAL."""
    if event == FIRE_TORNADO and fire_env is not None:
        return FIRE_TOR_ENVS[fire_env]["key"]
    return EVENT_KEY_VISUAL[event]
# Orman ve cephe yangınında araç havalanmaz (Bahadır onayı, 8 Eki): 4-9s'de kalkma ifadesi reddedilir
NO_LIFT_SLICE = {WILDFIRE: ("slice_2",), FACADE_FIRE: ("slice_2",),
                 HELICOPTER: ("slice_2",)}   # 10 Eki: helikopterde de araç havalanmaz
# Helikopter (10 Eki, Bahadır): ıslaklığın sebebi yağmur değil, helikopterin bıraktığı su. Bu olayda su bırakma
# ıslaklığı (wet, soak, drench...) serbest ve "rain" fiili suyla birlikte de geçebilir ("water rains down"); yağış
# ("heavy rain", downpour, rainfall, rain-soaked...) yine reddedilir.
WATER_DROP_EVENTS = (HELICOPTER,)
_WATER_DROP_OK = ("wet", "wetness", "soak", "drench", "waterlogged", "puddle", "damp")
_WATER_FALLING_OK = ("water", "spray", "droplet", "load")
_FIRE_NO_LIFT = ("lift", "hoist", "airborne", "off its wheels", "off the ground", "swept up", "sweep up", "sweeps up",
                 "levitate")


def rain_words(text: str, water_drop: bool = False) -> list[str]:
    """Yağış/ıslaklık ifadeleri. Yanan/düşen bir nesnenin yanında (±3 kelime) geçen "rain" fiili sayılmaz.
    water_drop (helikopter, 10 Eki): su bırakma ıslaklığı serbest, "rain" suyla birlikte de serbest; yağış yasak."""
    wet = tuple(w for w in _FIRE_WET if w not in _WATER_DROP_OK) if water_drop else _FIRE_WET
    falling_ok = _RAIN_FALLING_OK + (_WATER_FALLING_OK if water_drop else ())
    found = find_terms(wet, text)
    tokens = re.findall(r"[a-z]+(?:-[a-z]+)*", (text or "").lower())
    for i, tok in enumerate(tokens):
        if tok in _RAIN_TOKENS:
            near = tokens[max(0, i - _RAIN_WINDOW):i] + tokens[i + 1:i + 1 + _RAIN_WINDOW]
            if not any(w.startswith(ok) for w in near for ok in falling_ok):
                found.append(tok)
    return list(dict.fromkeys(found))

# ── Olaya özel dilim kapıları (4 Eki, Bahadır onayı): terimlerden biri dilimde geçmeli. Çekimler otomatik
# (find_terms). "people": True olan kuralın terimi koddan gelir: spec'teki N'in sayı kelimesi (kod N'i olayın kişi
# aralığından seçer, GPT cümleye döker). "away_from": kaçılan şey (mesaj satırı ve geri bildirim). ───────────────
NUMBER_WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}   # 15 Eki (2): ateş hortumu 2-3
NUMBER_WORDS.update({7: "seven", 8: "eight", 9: "nine", 10: "ten"})   # 3 Ara: marina 6-10
# 3 Ara 2026, Bahadır (son küçük düzeltme, madde 4): marinada GPT'nin 0-4s insan cümlesinde 6'dan az kişi sayısı
# geçerse kapı reddeder (mevcut 2 deneme + kod yedeği akışı aynen). Sayı kelimesi/rakamı + en fazla iki kelime + kişi adı.
MIN_PEOPLE_EVENTS = {MARINA_TORNADO: 6}
_PERSON_NOUNS = (r"(?:people|persons?|onlookers?|men|man|women|woman|owners?|staff|workers?|sailors?|tourists?|"
                 r"pedestrians?|residents?|bystanders?|visitors?|spectators?|guests?|locals?|figures?|crew|members?|"
                 r"famil(?:y|ies)|children|child|kids?|yachtsmen|dockworkers?|fishermen)")
_SMALL_COUNT_RE = re.compile(r"\b(?:two|three|four|five|[1-5]|a few|a couple|a pair|a handful)\b(?:\s+of)?"
                             r"(?:\s+[a-z'-]+){0,2}?\s+" + _PERSON_NOUNS + r"\b", re.IGNORECASE)


def min_people_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    """Kişi alt sınırı olan olayda (marina) 0-4s insan cümlesinde alt sınırdan az kişi sayısı yazılamaz."""
    lo = MIN_PEOPLE_EVENTS.get(spec["event"])
    if lo is None:
        return []
    hit = _SMALL_COUNT_RE.search(slices.get("slice_1_rest", ""))
    if not hit:
        return []
    return [_issue("people_min", f"0-4s: {lo}'dan az kişi ({hit.group(0)})",
                   f"'slice_1_rest' says '{hit.group(0)}'; at least {lo} people run away, never fewer.")]
_FLEE = ("run", "ran", "running", "flee", "fled", "fleeing", "sprint", "scatter", "dash", "bolt", "race",
         # 4 Eki, Bahadır: kuru provada "scramble", "darting" reddedildi. "rush" YOK (su da "rushes")
         "scramble", "dart", "hurry")


def _people_rules(away_from: str) -> list[dict]:
    return [
        {"rule": "slice_flee", "field": "slice_1_rest", "terms": _FLEE,
         "missing": "0-4s: insanların kaçışı",
         "feedback": f"'slice_1_rest' must show people running away from {away_from}."},
        {"rule": "slice_count", "field": "slice_1_rest", "people": True, "away_from": away_from,
         "missing": "0-4s: kaçan kişi sayısı ({word})",
         "feedback": "'slice_1_rest' must say that {word} people run away from " + away_from + "."},
    ]


# ❄️ Çığ (14 Eki, Bahadır, ilk test dersi): 0-4s'deki insan cümlesi kameraya yakın yeri söyler ("near the railing",
# "in the street below"). Bahadır kararı: b kuralı korunur, "camera" kelimesi hikâyede yine yasak; yakınlık
# korkuluk/sokak/teras ile söylenir. Eş anlamlılar ekleme; yakınlık bildirmeyen cümle reddedilir.
# 22 Eki, Bahadır (genel kalite devam): kaçanlar kameranın yanında değil, aşağıdaki sokakta ve karenin alt yarısında
# ("no person or face close to the camera" ile çelişmesin). Korkuluk / teras / balkon ifadeleri listeden çıktı (kontrol
# gevşemedi: kalan ifadelerin hepsi aynı); "lower half" ve "street below" eklendi. Önceki ilk terimler: "near the
# railing", "by the railing", ..., "close to the terrace", "beneath the balcony".
# 22 Eki, Bahadır: "in the foreground" çıktı (yüz yasağıyla çelişiyor); diğerleri aynı.
_AVA_NEAR = ("right below", "just below", "in the street below", "on the street below",
             "right beneath", "just beneath", "street below", "lower half")
_AVA_NEAR_RULE = {"rule": "slice_near_camera", "field": "slice_1_rest", "terms": _AVA_NEAR,
                  "missing": "0-4s: insanlar aşağıdaki sokakta değil",
                  "feedback": "'slice_1_rest' must place the running people in the street right below, in the lower "
                              "half of the frame (never use the word camera)."}
# 🔥 Ateş hortumu (16 Eki, ortam ekseni): yakınlık yeni mekânlara göre (evlerin arası, aşağıdaki bahçe/avlu, balkonun/
# terasın hemen altı, aşağıdaki sokak). Çığ/deprem listesi değişmez; "road below" tek başına yakın sayılmaz.
_FIRE_TOR_NEAR = _AVA_NEAR + ("between the houses", "between the nearby houses", "among the houses below",
                              "in the yard below", "in the yards below", "across the yard below", "through the yard below",
                              "in the garden below", "in the gardens below", "through the garden below",
                              "across the garden below", "along the street below", "down the street below",
                              "across the street below", "through the street below", "street right below",
                              "street just below")
_FIRE_TOR_NEAR_RULE = {**_AVA_NEAR_RULE, "terms": _FIRE_TOR_NEAR}
# ☄️ Meteor (3 Kas 2026, Bahadır, Aşama 6): koşan insanlar kameraya yakın, kıyı yolunda / promenatta / teraslarda,
# hemen aşağıda. Yakınlık kuralı (slice_near_camera) meteorda yer + "below" ifadeleriyle (önceki: _AVA_NEAR_RULE,
# "in the street right below")
_MET_PLACES = ("terraces", "terrace", "terrace steps", "promenade", "coastal road", "seafront road")
_MET_NEAR = tuple(f"{p} {b}" for p in _MET_PLACES for b in ("below", "right below", "just below"))
_MET_NEAR_RULE = {**_AVA_NEAR_RULE, "terms": _MET_NEAR,
                  "missing": "0-4s: insanlar aşağıdaki kıyı yolunda / teraslarda değil",
                  "feedback": "'slice_1_rest' must place the running people on the coastal road, the promenade or the "
                              "terraces right below, in the lower half of the frame (never use the word camera)."}

SLICE_RULES = {
    # 3 Kas (Aşama 3): selde de kaçan kişi sayısı (insan ekseni). 6 Kas (kilit): 4 Kas (A4) hikâye ekseni PASİF, kural geri
    FLOOD: _people_rules("the water"),
    TIDAL: _people_rules("the wave"),
    # TASLAK (4 Eki, heyelan)
    MUDSLIDE: _people_rules("the mud"),
    SLOPE: _people_rules("the mud"),
    VILLAGE: _people_rules("the mud"),
    # TASLAK (4 Eki, hortum)
    LANDFALL: _people_rules("the tornado"),
    MARINA_TORNADO: _people_rules("the tornado"),
    AVENUE: _people_rules("the tornado"),
    # TASLAK (8 Eki, yangın): mevcut kaçış listesi (_FLEE, "rush" yok)
    WILDFIRE: _people_rules("the flames"),
    FACADE_FIRE: _people_rules("the flames"),
    # 15 Eki (2), Bahadır: ateş hortumunda 2-3 kişi ön planda kaçar (çığdaki yakınlık kapısının aynısı)
    # 16 Eki: yakınlık listesi yerleşim mekânlarına göre (_FIRE_TOR_NEAR_RULE)
    FIRE_TORNADO: _people_rules("the fire tornado") + [_FIRE_TOR_NEAR_RULE],
    HELICOPTER: _people_rules("the flames"),   # 10 Eki: orman gibi
    # 10 Eki: volkan, insanlar kaçar (mevcut _FLEE); kimse lav/taşla temas etmez
    ERUPTION: _people_rules("the eruption"),
    PYROCLASTIC: _people_rules("the cloud"),
    VOLCANIC_BOMBS: _people_rules("the falling rocks"),
    # 13 Eki: çığ, insanlar çığdan kaçar (mevcut _FLEE); kurtarma yok
    # 14 Eki, Bahadır: insanlar ön planda, kameraya yakın (_AVA_NEAR_RULE)
    AVALANCHE_VILLAGE: _people_rules("the avalanche") + [_AVA_NEAR_RULE],
    AVALANCHE_SKI: _people_rules("the avalanche") + [_AVA_NEAR_RULE],
    AVALANCHE_FOREST: _people_rules("the avalanche") + [_AVA_NEAR_RULE],
    # 14 Eki: deprem, insanlar kameraya yakın (çığdaki yakınlık kapısının aynısı)
    EARTHQUAKE_APARTMENT: _people_rules("the collapsing buildings") + [_AVA_NEAR_RULE],
    EARTHQUAKE_OLD_STREET: _people_rules("the collapsing buildings") + [_AVA_NEAR_RULE],
    # 29 Eki: meteor, kamera yüksekte; insanlar aşağıdaki sokakta kaçar (her karede insan, ön planda yüz yok)
    # 3 Kas (Aşama 6): insanlar kıyı yolunda ya da teraslarda (kameraya yakın, hemen aşağıda)
    METEOR: _people_rules("the impact") + [_MET_NEAR_RULE],
    # 4 Kas (B9): Özgürlük Anıtı, karaya vurur gibi (insan cümlesi VERBATIM: P1-P3, {N} = 3-6)
    LIBERTY: _people_rules("the tornado"),
}


SLICE_RULES_RETIRED: dict = {}   # 4 Kas (A4)'te selin kişi kuralları buradaydı; 6 Kas (kilit) SLICE_RULES'a döndü


def cumulative_feedback(event: str) -> bool:
    """GPT geri bildirimi birikimli mi (dilim kapısı olan olaylar; sel 4 Kas'ta kişi kuralı kalksa da eskisi gibi)."""
    return bool(SLICE_RULES.get(event)) or event in SLICE_RULES_RETIRED


def has_people_rule(event: str) -> bool:
    return any(r.get("people") for r in SLICE_RULES.get(event, ()))


def choose_people(event: str, ship: str | None, rng: random.Random | None = None,
                  used: list[int] | None = None) -> int | None:
    """Kaçan kişi sayısı N (olayın kişi aralığından); kişi kuralı olmayan olayda None."""
    if not has_people_rule(event):
        return None
    lo, hi = count_range(event, ship)
    # 21 Eki: son AXIS_BLOCK sayı elenir. choice(range listesi) boş geçmişte randint ile aynı çekimi yapar
    return (rng or random).choice(lru_axis(list(range(lo, hi + 1)), used or [])[0])


class StructureError(RuntimeError):
    """Yapılandırılmış hat verisi/çıktısı kullanılamaz; Kie'ye gidilmez (sessiz yedek yok)."""


class StructuredRejectError(StructureError):
    """Preflight ya da Kie içerik filtresi, bizim yazarın tek yeniden yazımından sonra da reddetti. Akış durur:
    run_pipeline yeni senaryo denemez (Bahadır onayı, 4 Eki: "bir kez yeniden çağır, ikinci retta dur ve bildir")."""


def structured_events() -> tuple[str, ...]:
    return tuple(EVENT_KEY_VISUAL)


def is_structured(event: str) -> bool:
    return event in EVENT_KEY_VISUAL


# ── Terim eşleşmesi (creative_pipeline ile aynı çekim kuralı) ───────────────────────────────────────────────
def find_terms(terms, text: str) -> list[str]:
    from core.creative_pipeline import find_terms as _find
    return _find(terms, text)


def missing_term_groups(groups, text: str) -> list[tuple[str, ...]]:
    return [g for g in groups if not find_terms(g, text)]


def beat_missing(beat: dict, text: str) -> list[tuple[str, ...]]:
    """Maddenin görünmeyen terim grupları. 15 Eki (4): "unless" (isteğe bağlı, şimdilik sadece ateş hortumu T3)
    terimlerinden biri geçerse cümle başka maddeyi anlatıyordur; o terimler eksik grup gibi döner."""
    out = missing_term_groups(beat["terms"], text)
    hit = find_terms(beat.get("unless", ()), text)
    return out + ([("unless",) + tuple(hit)] if hit else [])


# ── Seçim ───────────────────────────────────────────────────────────────────────────────────────────────────
_BEAT_MEMORY: dict[str, list[str]] = {}
_BEAT_MEMORY_LIMIT = 12
_BEAT_LOCK = threading.Lock()


def beat_tag(b2: str, b3: str) -> str:
    return f"{b2}+{b3}"


def beats_of_combo(combo_key: str) -> str | None:
    """combo_key yer parçasındaki olay çifti ("spot#görünüm#V3+D5"), yoksa None."""
    parts = (combo_key or "").split("|")
    if len(parts) != 5:
        return None
    place = parts[3].split("#")
    if len(place) < 3 or not re.fullmatch(r"[A-Z]\d+\+[A-Z]\d+", place[2].strip().upper()):
        return None
    return place[2].strip().upper()


def remember_beats(event: str, tag: str) -> None:
    with _BEAT_LOCK:
        _BEAT_MEMORY.setdefault(event, []).append(tag)
        del _BEAT_MEMORY[event][:-_BEAT_MEMORY_LIMIT]


def beat_history(event: str, history: list[str]) -> list[str]:
    """Olayın olay çifti geçmişi, eskiden yeniye: Notion combo_key'leri + süreç hafızası (hafıza daha yeni)."""
    same = [h for h in history if len(h.split("|")) == 5 and h.split("|")[2].strip().lower() == event.lower()]
    with _BEAT_LOCK:
        memory = list(_BEAT_MEMORY.get(event, []))
    notion = [t for t in (beats_of_combo(h) for h in same) if t and t not in memory]
    return notion + memory


def allowed_pairs(event: str, view: str | None, spot: str) -> list[tuple[str, str]]:
    b = EVENT_BEATS[event]
    def ok3(d):
        return view not in b["excluded_views"].get(d, set()) and spot not in b["excluded_spots"].get(d, set())

    def ok2(v):   # 10 Eki: kamera noktası dışlaması 4-9s maddesinde de olabilir (helikopter F2/F5)
        return spot not in b["excluded_spots"].get(v, set())
    off = disabled_beats(event)   # 29 Eki: bayrakla kapalı beat'ler (meteor [DALGA]); 3 Kas: + SEL_DOGRULAMA
    budget = BUDGET_PAIRS_11KAS_3.get(event, set())   # 11 Kas (3): 205'e sığmayan çiftler
    hit = HIT_OVERRIDE.get()
    if hit:   # 12 Kas: ⭐ Hit kalıbı, hit videonun kendi çifti (ateş hortumu T4+U11) hiç seçilmez
        budget = set(budget) | set(hit.get("banned_pairs", {}).get(event, set()))
    return [(v, d) for v in b["slice_2"] for d in b["slice_3"]
            if (v, d) not in b["excluded_pairs"] and (v, d) not in budget and ok2(v) and ok3(d) and v not in off
            and d not in off]


def choose_beats(event: str, view: str | None, spot: str, history: list[str],
                 rng: random.Random | None = None) -> tuple[str, str]:
    """İzinli çiftler içinden: son RECENT_BEAT_BLOCK üretimde geçen 4-9s/9-15s olayları elenir, kalanlardan en uzun
    süredir kullanılmayan çift (eşitlikte rastgele). Aday kalmazsa StructureError (yedek yok)."""
    rng = rng or random
    seen = beat_history(event, history)
    depth = RECENT_BEAT_BLOCK_BY_EVENT.get(event, RECENT_BEAT_BLOCK)
    # 14 Eki: deprem olaylarında aday kalmazsa derinlik 1'e düşer; diğer olaylarda tek deneme (davranış aynı)
    depths = [depth] + ([1] if event in BEAT_BLOCK_FALLBACK_EVENTS and depth > 1 else [])
    for d in depths:
        recent = seen[-d:] if d else []
        blocked2 = {t.split("+")[0] for t in recent}
        blocked3 = {t.split("+")[1] for t in recent}
        pairs = [p for p in allowed_pairs(event, view, spot) if p[0] not in blocked2 and p[1] not in blocked3]
        if pairs:
            break
    if not pairs:
        raise StructureError(f"{event}: seçilebilir olay çifti kalmadı (görünüm={view}, yer={spot}, son={recent})")
    new_trial = TRIAL_BEATS.get(event, set())
    import core.proven_axes as pa
    # 3 Kas (sel doğrulama ayarı): SEL_DOGRULAMA açıkken selde deneme payı ve "art arda deneme yok" yok (eşit LRU)
    # 4 Kas (B2): OZGURLUK_DOGRULAMA açıkken Özgürlük Anıtı da aynı
    if new_trial and pa.ROTATION_ON and not dogrulama_on(event):
        # 3 Kas (Aşama 2): deneme öğeleri en fazla %20 (aday çiftlerde hem kanıtlı hem deneme varsa), art arda gelmez
        # (son üretimde deneme öğesi geçtiyse sadece kanıtlı çiftler). Sadece TRIAL_BEATS olan (kilitsiz) olaylarda.
        def is_trial(p):
            return p[0] in new_trial or p[1] in new_trial
        last_tag = seen[-1] if seen else ""
        last_trial = any(x in new_trial for x in last_tag.split("+"))
        proven_pairs = [p for p in pairs if not is_trial(p)]
        trial_pairs = [p for p in pairs if is_trial(p)]
        if not proven_pairs:
            # LRU kanıtlı çiftlerin hepsini elediyse kanıtlı çiftlerde derinlik 1 (son çift tekrar etmez); deneme payı
            # yine en fazla %20 kalır (aday tükenmez)
            proven_pairs = [p for p in allowed_pairs(event, view, spot) if not is_trial(p) and beat_tag(*p) != last_tag]
        if proven_pairs and (last_trial or not trial_pairs or rng.random() >= trial_beat_share(event)):
            pairs = proven_pairs
        elif trial_pairs and not last_trial:
            pairs = trial_pairs
    trial = TRIAL_FINALS.get(event, set())
    if trial and pa.ROTATION_ON:
        # 31 Eki (3): kalıcı hasarsız finaller DENEME. Sadece LRU ile aday tükenince kesin dışlama yerine %10 ağırlık:
        # kalıcı hasarlı final varsa %90 onlardan; LRU hepsini elediyse onlarda derinlik 1 (son final tekrar etmez)
        keep = [p for p in pairs if p[1] not in trial]
        if not keep:
            last3 = {t.split("+")[1] for t in seen[-1:]}
            keep = [p for p in allowed_pairs(event, view, spot) if p[1] not in trial and p[1] not in last3
                    and p[0] not in blocked2]
        if keep and (rng.random() >= TRIAL_FINAL_SHARE or not [p for p in pairs if p[1] in trial]):
            pairs = keep
        elif keep:
            pairs = [p for p in pairs if p[1] in trial]

    def last(p):
        return max((i for i, t in enumerate(seen) if t == beat_tag(*p)), default=-1)
    best = min(last(p) for p in pairs)
    return rng.choice([p for p in pairs if last(p) == best])


# 31 Eki (3), Bahadır: helikopterde söndürmeyle / alev geri dönüşüyle biten finaller (kalıcı hasar yok) DENEME. Rotasyon
# G3, G6, G7; LRU onları elediğinde %10 ağırlıkla deneme finali (kesin dışlama balkonda adayı bitiriyor: G3 balkonda yok)
TRIAL_FINALS = {HELICOPTER: {"G1", "G2", "G5"}}
TRIAL_FINAL_SHARE = 0.10


def choose_vehicle(view: str, rng: random.Random | None = None, used: list[str] | None = None,
                   exclude: list[str] = ()) -> str:
    if view not in REGION_VEHICLES:
        raise StructureError(f"Görünümün araç listesi yok: {view}")
    return (rng or random).choice(lru_axis(_vehicle_options(REGION_VEHICLES[view], exclude), used or [])[0])


# 23 Eki, Bahadır (heyelan testi): seçilen çiftte sabit geçen araçla (M8 "a parked truck", S7 "a stopped truck") aynı
# türdeki araç seçilmez ("the pickup truck ... a parked truck" iki kamyon). Şimdilik heyelan olaylarında; diğer
# olaylarda (sel/dev dalga sedan + "car", hortum P7 ve volkan S8/T9 kamyon) davranış aynı.
# 31 Eki (3): minibüs van türünden (heyelan M3 "parked minibus": seçilen araç beyaz van olmaz)
VEHICLE_KINDS = (("truck", "lorry", "pickup"), ("car", "sedan", "saloon", "hatchback"), ("van", "minibus"), ("suv",))
SAME_KIND_VEHICLE_EVENTS = {MUDSLIDE, SLOPE, VILLAGE}
# 23 Eki, Bahadır (hortum denetimi): açılıştaki sabit araç da sayılır (marina C "drags a pickup truck along the quay").
# Şimdilik sadece marina; diğer olayların açılış-araç çakışmaları raporda
SAME_KIND_OPENING_EVENTS = {MARINA_TORNADO}


def clashing_vehicles(event: str, view: str | None, b2: str, b3: str, opening_text: str | None = None) -> list[str]:
    """Olay çiftinin (ve açılışın) sabit araçlarıyla ({vehicle} dışında) aynı türdeki araç adları; bunlar seçilmez."""
    texts = []
    if event in SAME_KIND_VEHICLE_EVENTS:
        beats = EVENT_BEATS[event]
        texts += [beats[s][b]["text"].replace("{vehicle}", "") for s, b in (("slice_2", b2), ("slice_3", b3))]
    if opening_text and event in SAME_KIND_OPENING_EVENTS:
        texts.append(opening_text)
    if not texts:
        return []
    fixed = " ".join(texts)
    kinds = [set(k) for k in VEHICLE_KINDS if find_terms(k, fixed)]
    return [v for v, terms in event_vehicles(event, view) if any(k & set(terms) for k in kinds)]


def _vehicle_options(vehicles, exclude) -> list[str]:
    out = [v for v, _ in vehicles if v not in exclude]
    if not out:
        raise StructureError(f"Seçilebilir araç kalmadı (elenen: {list(exclude)})")
    return out


def vehicle_terms(view: str, vehicle: str) -> tuple[str, ...]:
    for v, terms in REGION_VEHICLES.get(view, []):
        if v in (vehicle, REGION_VEHICLE_COLOR_RENAMES.get(vehicle)):   # 3 Kas: eski renksiz ad
            return terms
    raise StructureError(f"Araç görünümde yok: {vehicle} / {view}")


# Görünümü olmayan olaylar (TASLAK, 4 Eki, heyelan): araç olayın kendi listesinden (EVENT_VEHICLES).
def event_vehicles(event: str, view: str | None) -> list[tuple[str, tuple[str, ...]]]:
    """Olayın araç listesi: görünüm varsa görünümün (REGION_VEHICLES), yoksa olayın (EVENT_VEHICLES)."""
    if view is not None:
        if view not in REGION_VEHICLES:
            raise StructureError(f"Görünümün araç listesi yok: {view}")
        return REGION_VEHICLES[view]
    if event not in EVENT_VEHICLES:
        raise StructureError(f"Olayın araç listesi yok: {event}")
    return EVENT_VEHICLES[event]


def choose_event_vehicle(event: str, rng: random.Random | None = None, used: list[str] | None = None,
                         exclude: list[str] = ()) -> str:
    return (rng or random).choice(lru_axis(_vehicle_options(event_vehicles(event, None), exclude), used or [])[0])


def uses_vehicle(event: str) -> bool:
    """Olay havuzunda {vehicle} geçen madde var mı. Yoksa (13 Eki: lav, kül bulutu) araç seçilmez, GPT'ye gitmez."""
    b = EVENT_BEATS[event]
    off = disabled_beats(event)   # 3 Kas: pasif beat sayılmaz (cephe M6 pasif: cephe yangınında araç yok)
    return any("{vehicle}" in beat["text"] for slot in ("slice_2", "slice_3") for bid, beat in b[slot].items()
               if bid not in off)


def spec_vehicle_terms(spec: dict) -> tuple[str, ...]:
    if spec["vehicle"] is None:
        return ()
    renamed = REGION_VEHICLE_COLOR_RENAMES.get(spec["vehicle"]) if spec["view"] is not None else None
    for v, terms in event_vehicles(spec["event"], spec["view"]):
        if v in (spec["vehicle"], renamed):   # 3 Kas: eski renksiz ad (deploy öncesi başlamış üretim)
            return terms
    raise StructureError(f"Araç listede yok: {spec['vehicle']} / {spec['event']} / {spec['view']}")


def structure_views(event: str) -> list[str | None]:
    """Olayın görünümleri: bölge görünümlü olaylarda 6 görünüm, diğerlerinde [None]."""
    return list(REGION_VIEWS) if event in REGION_VIEW_EVENTS else [None]


def beat_text(event: str, slot: str, beat_id: str, vehicle: str | None = None) -> str:
    return EVENT_BEATS[event][slot][beat_id]["text"].format(vehicle=vehicle or "")


# ── GPT çıktısı: strict JSON şeması ──────────────────────────────────────────────────────────────────────────
SLICE_SCHEMA = {
    "name": "story_slices",
    "strict": True,
    "schema": {
        "type": "object",
        "properties": {f: {"type": "string"} for f in SLICE_FIELDS},
        "required": list(SLICE_FIELDS),
        "additionalProperties": False,
    },
}
# 21 Eki (Aşama 7): caption alanları aynı strict şemada (ek GPT çağrısı yok). Hikâye alanları ve kapıları aynı.
from core.caption import CAPTION_FIELDS as _CAPTION_FIELDS, schema_properties as _caption_props   # noqa: E402
SLICE_SCHEMA["schema"]["properties"].update(_caption_props())
SLICE_SCHEMA["schema"]["required"] = list(SLICE_FIELDS) + list(_CAPTION_FIELDS)


def parse_slices(raw) -> dict[str, str]:
    """GPT yanıtı → {alan: metin}. Biçim hatası StructureError (geri bildirimle düzeltilmez, akış durur).
    21 Eki (Aşama 7): yanıt caption alanlarını da taşıyabilir (core.caption.CAPTION_FIELDS); hikâye dilimleri aynı."""
    if not isinstance(raw, dict):
        raise StructureError(f"GPT yanıtı nesne değil: {type(raw).__name__}")
    from core.caption import CAPTION_FIELDS
    keys = set(raw)
    if keys == set(SLICE_FIELDS) | set(CAPTION_FIELDS):
        keys = set(SLICE_FIELDS)
    if keys != set(SLICE_FIELDS):
        raise StructureError(f"GPT yanıtı alanları hatalı: eksik={sorted(set(SLICE_FIELDS) - keys)}, "
                             f"fazla={sorted(keys - set(SLICE_FIELDS))}")
    out = {}
    for f in SLICE_FIELDS:
        v = raw[f]
        if not isinstance(v, str) or not v.strip():
            raise StructureError(f"GPT yanıtında '{f}' boş ya da metin değil")
        out[f] = clean_slice(v)
    return out


def clean_slice(text: str) -> str:
    """Boşlukları tekler, sondaki noktalama tek noktaya iner (birleştirmede '!.' gibi kırık metin olmasın)."""
    t = re.sub(r"\s+", " ", text).strip()
    return re.sub(r"[.!?…]+$", "", t).rstrip() + "."


# ── Birleştirme ve spec ─────────────────────────────────────────────────────────────────────────────────────
def build_spec(event: str, ship: str | None, spot: str, view: str | None, b2: str, b3: str, vehicle: str,
               people: int | None = None, setting: str | None = None, volc_env: str | None = None,
               frame: dict | None = None, scene_env: str | None = None, opening: str | None = None,
               light: str | None = None) -> dict:
    """Kie'ye gidecek prompt'u kuran ve denetleyen her şey (slices hariç). people: kaçan kişi sayısı N (sadece
    kişi kuralı olan olaylarda, zorunlu)."""
    if not is_structured(event):
        raise StructureError(f"Yapılandırılmış olay değil: {event}")
    if has_people_rule(event) != (people is not None):
        raise StructureError(f"Kaçan kişi sayısı uyuşmuyor: {event} / {people}")
    if uses_vehicle(event) != (vehicle is not None):   # 13 Eki: araçsız olayda araç yok
        raise StructureError(f"Araç uyuşmuyor: {event} / {vehicle}")
    if setting is not None and (event not in SETTING_EVENTS or len(setting.split()) > SETTING_MAX_WORDS):
        raise StructureError(f"Ortam satırı bu olayda kullanılamaz ya da uzun: {event} / {setting}")
    if volc_env is not None and (event not in VOLC_ENV_EVENTS or volc_env not in VOLC_ENVS):   # 18 Eki (3)
        raise StructureError(f"Volkan ortamı bu olayda kullanılamaz: {event} / {volc_env}")
    fire_env = fire_env_of_spot(spot) if event == FIRE_TORNADO else None
    spec = {"event": event, "ship": ship, "spot": spot, "view": view, "beat_2": b2, "beat_3": b3,
            "vehicle": vehicle, "key_visual": expected_key_visual(event, spot, opening),
            "suffix": style_suffix(event, ship, spot, view, setting, volc_env, frame, fire_env, scene_env, light)}
    if light is not None:
        spec["view_light"] = light   # 3 Kas: sel / dev dalga ışığı Setting satırında (VIEW_LIGHT_EVENTS)
    if scene_env is not None:
        spec["scene_env"] = scene_env   # 21 Eki (Aşama 5): ortam ekseni (9 olay)
    if opening is not None:
        spec["opening"] = opening       # 21 Eki (Aşama 6): açılış ekseni (18 olay)
    if frame is not None:
        spec["frame"] = dict(frame)   # 21 Eki (Aşama 4): kadraj ekseni (son denetim stil ekini bununla yeniden kurar)
    if volc_env is not None:
        spec["volc_env"] = volc_env   # 18 Eki (3): bombalar / kül bulutu ortamı (stil ekinde kamera cümlesi)
    if people is not None:
        spec["people"] = people
    if setting is not None:
        spec["setting"] = setting   # 14 Eki (4): çığ ortam satırı (stil ekinde)
    if event == FIRE_TORNADO:
        spec["fire_env"] = fire_env_of_spot(spot)   # 16 Eki: ortam kamera noktasından (kilit cümle onun)
    return spec


def people_word(spec: dict) -> str:
    return NUMBER_WORDS.get(spec.get("people"), "")


def people_line(spec: dict) -> str:
    """GPT'ye giden kaçan kişi satırı (kişi kuralı olan olaylarda), yoksa boş."""
    rule = next((r for r in SLICE_RULES.get(spec["event"], ()) if r.get("people")), None)
    if not rule:
        return ""
    w = people_word(spec)
    # 14 Eki: çığda insanlar ön planda. (14 Eki (2): köydeki "village street" ipucu kaldırıldı, "village" kilit
    # cümlede)
    # 22 Eki (genel kalite devam): önceki ipucu ", close by: near the railing or in the street right below"
    near = (", in the street right below, in the lower half of the frame"
            if spec["event"] in AVALANCHE_EVENTS + EARTHQUAKE_EVENTS + (FIRE_TORNADO,) else "")
    # 3 Kas (Aşama 6): meteorda mevcut yakınlık satırının yeri kıyı yolu / teraslar (önceki "in the street right below")
    if spec["event"] in METEOR_EVENTS:
        near = ", on the coastal road and terraces right below, in the lower half of the frame"
    return (f"PEOPLE RUNNING AWAY: {w} (slice_1_rest must say that {w} people run away from "
            f"{rule['away_from']}{near})\n")


# ❄️ Çığ (14 Eki (2), Bahadır): köy testi 3 denemede de 40-75 toplamını aştı. GPT'ye dilim bütçesi açıkça yazılır.
# Kapı aralıkları (SLICE_WORDS, TOTAL_WORDS_BY_EVENT) aynı; sadece GPT satırı. 14 Eki (5): toplam 70 ve köy kilit
# cümlesi 28 kelime; 0-4s insan cümlesine sabit 10 kelime (sayı + kaçış + yakın yer), 4-9s ve 9-15s kalanı eşit
# paylaşır (en fazla 18). Önceki: 4-9s/9-15s 18, 0-4s kalan.
# 15 Eki (2): ateş hortumu da (kilit cümle 18 -> 26 kelime, toplam 75)
BUDGET_EVENTS = AVALANCHE_EVENTS + EARTHQUAKE_EVENTS + (FIRE_TORNADO,)   # 14 Eki: deprem de
# 18 Eki (2), kuru deneme: Parti 2 olaylarında GPT toplamı 71-78 kelime yazıp yedeğe düşüyordu (bütçe satırı yoktu)
BUDGET_EVENTS += (FLOOD, MUDSLIDE, SLOPE, VILLAGE, WILDFIRE, FACADE_FIRE, HELICOPTER, LANDFALL, MARINA_TORNADO, AVENUE)
# 18 Eki (3), Bahadır kararı: ortam metni stil ekini uzattı (bombalar 103, kül bulutu 113 kelime); GPT'ye söylenen toplam
# 175 - stil eki - 3 etiket (kapı aralığı aynı, 40-75). Geçmiş GPT hikâyelerinin kül bulutunda çoğu 175'i aşacaktı.
BUDGET_EVENTS += VOLC_ENV_EVENTS
BUDGET_EVENTS += (TIDAL,)   # 21 Eki (Aşama 5): kıyı dalga (sel zaten listede)
# GPT'ye söylenen toplam = min(olay toplamı, 175 - stil eki - 3): volkan ortam olayları + sel + kıyı dalga (Aşama 5)
CAP_BUDGET_EVENTS = VOLC_ENV_EVENTS + (FLOOD, TIDAL)
# 21 Eki (genel kalite): stil eki uzadı (gerçek zaman, ön plan yüzü); 175 tavanlı diğer olaylarda da GPT bütçesi stil
# ekine göre (yoksa bütçeye uyan GPT hikâyesi 176-178 kelimeyle son denetimden dönüyordu)
CAP_BUDGET_EVENTS += AVALANCHE_EVENTS + EARTHQUAKE_EVENTS + (FIRE_TORNADO,)
BUDGET_EVENTS += METEOR_EVENTS        # 29 Eki: meteor (kilit cümle 33 kelime, toplam 75, prompt 175)
CAP_BUDGET_EVENTS += METEOR_EVENTS
BUDGET_EVENTS += (LIBERTY,)           # 4 Kas: Özgürlük Anıtı (kilit cümle 32 kelime)
CAP_BUDGET_EVENTS += (LIBERTY,)
BUDGET_SLICE_MAX = 18
BUDGET_SLICE_1 = 10


def word_budget_line(spec: dict) -> str:
    """GPT'ye giden dilim kelime bütçesi satırı (BUDGET_EVENTS), yoksa boş."""
    event = spec["event"]
    if event not in BUDGET_EVENTS:
        return ""
    lo1, hi1 = SLICE_WORDS["slice_1_rest"]
    lo2 = SLICE_WORDS["slice_2"][0]
    key = len(spec["key_visual"].split())
    total = TOTAL_WORDS_BY_EVENT.get(event, TOTAL_WORDS)[1]
    if event in CAP_BUDGET_EVENTS:   # 18 Eki (3) / 21 Eki: prompt 175 kelimeye sığsın (3 = dilim etiketleri)
        total = min(total, max_prompt_words(event) - 3 - len(spec["suffix"].split()))
    s1 = min(hi1, BUDGET_SLICE_1)
    s23 = max(lo2, min(BUDGET_SLICE_MAX, (total - key - s1) // 2))
    return (f"WORD BUDGET: the opening sentence has {key} words; slice_1_rest {lo1} to {s1} words, slice_2 {lo2} to "
            f"{s23} words, slice_3 {lo2} to {s23} words; the opening plus the three fields must total at most {total} "
            f"words.\n")


def assemble_story(spec: dict, slices: dict[str, str]) -> str:
    s1, s2, s3 = (slices[f] for f in SLICE_FIELDS)
    a, b, c = SLICE_LABELS
    return f"{a}: {spec['key_visual']} {s1} {b}: {s2} {c}: {s3}"


def plain_story(spec: dict, slices: dict[str, str]) -> str:
    """Etiketsiz düz metin (YouTube metadata, çeşitlilik ölçümü)."""
    return " ".join([spec["key_visual"]] + [slices[f] for f in SLICE_FIELDS])


def assemble_prompt(spec: dict, slices: dict[str, str]) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(assemble_story(spec, slices), spec["suffix"])


# ── Son denetim (Kie'den hemen önce) ─────────────────────────────────────────────────────────────────────────
_LABEL_LIKE = re.compile(r"\b\d{1,2}\s*[-–—]\s*\d{1,2}\s*(?:s|sec|secs|seconds?)\b", re.IGNORECASE)


def _issue(code: str, missing: str, feedback: str = "") -> dict:
    return {"rule": code, "missing": missing, "feedback": feedback}


def slice_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    """Dilim içeriği: kelime aralıkları, etiket benzeri ifade, satır sonu, seçilen olay ve araç terimleri.
    feedback GPT'ye gider (kalite kapısı); yapı hataları final_prompt_issues'ta."""
    event = spec["event"]
    out = []
    for f in SLICE_FIELDS:
        text = slices.get(f, "")
        lo, hi = slice_words(event, f)   # 3 Kas: selde 4-9s 26, 9-15s 30
        n = len(text.split())
        if not lo <= n <= hi:
            out.append(_issue("slice_words", f"{f}: {lo}-{hi} kelime ({n} kelime)",
                              f"'{f}' must be {lo} to {hi} words; it has {n}."))
        if _LABEL_LIKE.search(text) or any(l in text for l in SLICE_LABELS):
            out.append(_issue("slice_label", f"{f}: dilim içinde zaman etiketi",
                              f"Do not write time labels like '0-4s' in '{f}'; the code adds them."))
        if "\n" in text:
            out.append(_issue("slice_newline", f"{f}: satır sonu", f"Write '{f}' as one line."))
    prompt_len = len(assemble_prompt(spec, slices))
    max_chars = max_prompt_chars(event)
    if prompt_len > max_chars:
        out.append(_issue("prompt_chars", f"prompt {prompt_len} karakter (en fazla {max_chars})",
                          f"The full prompt is {prompt_len} characters; shorten the three fields so it is at most "
                          f"{max_chars}."))
    total = len(plain_story(spec, slices).split())
    tw = TOTAL_WORDS_BY_EVENT.get(event, TOTAL_WORDS)
    if not tw[0] <= total <= tw[1]:
        out.append(_issue("total_words", f"toplam {tw[0]}-{tw[1]} kelime ({total})",
                          f"The three fields plus the fixed opening must total {tw[0]} to {tw[1]} "
                          f"words; now {total}."))
    for r in SLICE_RULES.get(event, ()):
        word = people_word(spec)
        terms = (word,) if r.get("people") else r["terms"]
        if r.get("people") and event in MIN_PEOPLE_EVENTS and word:   # 3 Ara: marinada "crowd" da sayılır (6+)
            terms = (word, "crowd")
        if not (all(terms) and find_terms(terms, slices.get(r["field"], ""))):
            out.append(_issue(r["rule"], r["missing"].format(word=word), r["feedback"].format(word=word)))
    # 16 Eki, Bahadır (hibrit hikâye): beat kapısı yumuşak (sadece ana nesne; araçlı beat'te araç adı). Eski kapı
    # (araç adı + tüm terim grupları) strict_beat_issues'ta, sadece raporda.
    out += min_people_issues(spec, slices)   # 3 Ara: marina 6'dan az kişi yok
    out += soft_beat_issues(spec, slices)
    out += hard_extra_issues(slices)   # 16 Eki: çekim kelimesi, ülke/bölge adı, can kaybı
    out += gpt_quality_issues(spec, slices)   # 31 Eki: çapa, yangın kökleri, insan + scatter, uydurma araç hareketi
    # Yangın (8 Eki): yağmur/ıslaklık yasağı (kilit cümle dahil tüm hikâye) ve 4-9s'de araç havalanmaz
    if event in NO_RAIN_EVENTS:
        wet = rain_words(plain_story(spec, slices), event in WATER_DROP_EVENTS)
        if wet:
            out.append(_issue("fire_no_rain", f"yağmur/ıslaklık yasak ({', '.join(wet)})",
                              f"Remove {', '.join(repr(w) for w in wet)}: the air is hot and dry; no rain, wet or "
                              f"soaked surfaces anywhere."))
    for slot in NO_LIFT_SLICE.get(event, ()):
        lifted = find_terms(_FIRE_NO_LIFT, slices.get(slot, ""))
        if lifted:
            label = "4-9s" if slot == "slice_2" else "9-15s"
            out.append(_issue("fire_no_lift", f"{label}: araç havalanmaz ({', '.join(lifted)})",
                              f"In '{slot}' the {spec['vehicle']} stays on the ground: remove "
                              f"{', '.join(repr(w) for w in lifted)}."))
    # Volkan bombaları (10 Eki, Bahadır): taşlar tek tek ve büyük; genel/küçük taş anlatımı reddedilir
    for slot in VOLC_SINGLE_ROCK_SLICES.get(event, ()):
        small = find_terms(_VOLC_SMALL_ROCKS, slices.get(slot, ""))
        if small:
            label = "4-9s" if slot == "slice_2" else "9-15s"
            out.append(_issue("volcano_single_rock", f"{label}: taşlar tek tek ve büyük olmalı ({', '.join(small)})",
                              f"In '{slot}' show single large glowing rocks, each bigger than a softball: remove "
                              f"{', '.join(repr(w) for w in small)}."))
    # 13 Eki: GPT'nin yazdığı dilimlerde olaya özel yasak kelimeler (çığ)
    gpt_text = " ".join(slices.get(f, "") for f in SLICE_FIELDS)
    for code, terms, missing, feedback in EVENT_BANNED_WORDS.get(event, ()):
        found = find_terms(terms, gpt_text)
        if found:
            out.append(_issue(code, f"{missing} ({', '.join(found)})",
                              feedback.format(words=", ".join(repr(w) for w in found))))
    if event in METEOR_EVENTS:   # 29 Eki (2): beyaz su, kalıcı hasar, nesne koruma
        out += meteor_slice_issues(spec, slices)
        out += meteor_cgi_issues(spec, slices)   # 3 Kas (Aşama 6): CGI kökleri, kamera hareketi
    if event in WORD_CAP_EVENTS:   # 13 Eki (3): volkan (ve çığ) prompt'u en fazla 175 kelime
        n_words = len(assemble_prompt(spec, slices).split())
        cap = max_prompt_words(event)
        if n_words > cap:
            budget = cap - (n_words - len(" ".join(slices[f] for f in SLICE_FIELDS).split()))
            out.append(_issue("volcano_prompt_words", f"prompt {n_words} kelime (en fazla {cap})",
                              f"The full prompt is {n_words} words; shorten the three fields to at most {budget} words "
                              f"in total."))
    out += verbatim_issues(spec, slices)   # 3 Kas (Aşama 1): 4-9s / 9-15s birebir havuz metni
    return out


# ☄️ 3 Kas 2026, Bahadır (Aşama 6): 2. meteor videosundaki CGI hissi. GPT çıktısında yasak kökler ve kamera hareketi
# kelimeleri. Muafiyet sadece seçilen beat metni (kilit cümle muaf DEĞİL: "towering column of water" kilit cümlede var,
# GPT'nin tekrarlaması reddedilir; kilit cümlenin kendisi dilimlerde değil).
METEOR_CGI_BANNED = ("spiky", "column of water", "frozen trail", "wall of white")
METEOR_CAMERA_MOVES = ("drift!", "pan!", "pans", "panned", "panning", "tilt!", "follow!")


def meteor_cgi_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    event = spec["event"]
    pool = " ".join([beat_text(event, "slice_2", spec["beat_2"]), beat_text(event, "slice_3", spec["beat_3"])])
    fields = [f for f in SLICE_FIELDS if not (f == "slice_1_rest" and _code_people_line(spec, slices.get(f, "")))]
    text = " ".join(slices.get(f, "") for f in fields)
    out = []
    cgi = _added_words(METEOR_CGI_BANNED, text, pool)
    if cgi:
        out.append(_issue("meteor_cgi", f"CGI hissi ({', '.join(cgi)})",
                          f"Remove {', '.join(repr(w) for w in cgi)}: describe real water, spray and smoke, no stylized "
                          f"shapes."))
    moves = _added_words(METEOR_CAMERA_MOVES, text, pool)
    if moves:
        out.append(_issue("meteor_camera_move", f"kamera hareketi kelimesi ({', '.join(moves)})",
                          f"Remove {', '.join(repr(w) for w in moves)}: describe only the scene, never camera "
                          f"movement."))
    return out


def meteor_slice_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    """29 Eki (2), Bahadır (sadece meteor; GPT çıktısı ve kod yedeği aynı denetim):
    - suyun geçtiği her dilimde white / foaming / steaming,
    - 4-9s ve 9-15s'te en az bir hasar fiili (METEOR_DAMAGE),
    - 4-9s ve 9-15s seçilen maddenin iki ana nesnesini de taşır (METEOR_OBJECT_GATES)."""
    out = []
    for f in SLICE_FIELDS:
        text = slices.get(f, "")
        if find_terms(METEOR_WATER, text) and not find_terms(METEOR_WHITE, text):
            out.append(_issue("meteor_white_water", f"{f}: su beyaz/köpüklü/buharlı değil",
                              f"In '{f}' the water must be described as white, foaming or steaming."))
    for slot, bid in (("slice_2", spec["beat_2"]), ("slice_3", spec["beat_3"])):
        text = slices.get(slot, "")
        label = "4-9s" if slot == "slice_2" else "9-15s"
        if not find_terms(METEOR_DAMAGE, text):
            out.append(_issue("meteor_damage", f"{label}: kalıcı hasar fiili yok",
                              f"'{slot}' must show lasting damage with a verb like snap, rip, tear, flip, smash, shove, "
                              f"knock over, crush, topple or break."))
        missing = [g[0] for g in METEOR_OBJECT_GATES.get(bid, ()) if not find_terms(g, text)]
        if missing:
            out.append(_issue("meteor_objects", f"{label}: maddenin nesnesi yok ({bid}: {', '.join(missing)})",
                              f"'{slot}' must keep the exact objects of this event: "
                              f"{beat_text(spec['event'], slot, bid)}."))
    return out


def final_prompt_issues(spec: dict, slices: dict[str, str], prompt: str, story: str | None = None) -> list[dict]:
    """Kie'ye gidecek son prompt'un tam denetimi. Boş liste = gönderilebilir. Her madde kapalı başarısızlık."""
    from core.creative_pipeline import STORY_RULES, story_rule_issues
    out = []
    expected_suffix = style_suffix(spec["event"], spec["ship"], spec["spot"], spec["view"], spec.get("setting"),
                                   spec.get("volc_env"), spec.get("frame"),
                                   fire_env_of_spot(spec["spot"]) if spec["event"] == FIRE_TORNADO else None,
                                   spec.get("scene_env"), spec.get("view_light"))
    expected_key = expected_key_visual(spec["event"], spec["spot"], spec.get("opening"))
    if spec.get("key_visual") != expected_key:
        out.append(_issue("key_visual", "kilit görsel spec'te değişmiş"))
    if spec.get("suffix") != expected_suffix:
        out.append(_issue("suffix", "stil eki beklenenle aynı değil"))
    if has_people_rule(spec["event"]):
        lo, hi = count_range(spec["event"], spec["ship"])
        if not (isinstance(spec.get("people"), int) and lo <= spec["people"] <= hi and people_word(spec)):
            out.append(_issue("people", f"kaçan kişi sayısı {lo}-{hi} değil ({spec.get('people')})"))
    elif "people" in spec:
        out.append(_issue("people", "kişi kuralı olmayan olayda kaçan kişi sayısı var"))
    if uses_vehicle(spec["event"]) != (spec.get("vehicle") is not None):
        out.append(_issue("vehicle", f"araç uyuşmuyor ({spec.get('vehicle')})"))
    rebuilt_story = assemble_story({**spec, "key_visual": expected_key}, slices)
    rebuilt = assemble_prompt({**spec, "key_visual": expected_key,
                               "suffix": expected_suffix}, slices)
    if prompt != rebuilt:
        out.append(_issue("rebuild", "prompt koddan yeniden kurulan metinle birebir aynı değil"))
    if story is not None and story != rebuilt_story:
        out.append(_issue("rebuild_story", "hikâye koddan yeniden kurulan metinle birebir aynı değil"))
    head = f"{SLICE_LABELS[0]}: {expected_key} "
    if not prompt.startswith(head):
        out.append(_issue("key_visual", "0-4s kilit görselle başlamıyor"))
    positions = [prompt.find(f"{l}: ") for l in SLICE_LABELS]
    if any(prompt.count(f"{l}:") != 1 for l in SLICE_LABELS) or positions != sorted(positions) or -1 in positions:
        out.append(_issue("labels", "zaman etiketleri eksik, fazla ya da sırası yanlış"))
    out += slice_issues(spec, slices)
    n_constraints = count_constraints(expected_suffix)[0]
    if n_constraints > max_constraints(spec["event"]):
        out.append(_issue("suffix_constraints", f"stil eki {n_constraints} kısıt (en fazla "
                                                f"{max_constraints(spec['event'])})"))
    suffix_wet = rain_words(expected_suffix, spec["event"] in WATER_DROP_EVENTS)
    if spec["event"] in NO_RAIN_EVENTS and suffix_wet:   # 8 Eki: yangında stil eki de yağmursuz
        out.append(_issue("fire_no_rain_suffix", f"stil ekinde yağmur/ıslaklık ({', '.join(suffix_wet)})"))
    if len(prompt) > max_prompt_chars(spec["event"]) and not any(i["rule"] == "prompt_chars" for i in out):
        out.append(_issue("prompt_chars", f"prompt {len(prompt)} karakter (en fazla "
                                          f"{max_prompt_chars(spec['event'])})"))
    # 6 sabit kural (genel 40-60 "length" yerine TOTAL_WORDS; olay grupları ve çeşitlilik burada değil)
    fixed = set(STORY_RULES)
    for i in verbatim_story_exempt(spec, slices, story_rule_issues(spec["event"], spec["ship"],
                                                                   plain_story(spec, slices), expected_suffix)):
        if i["rule"] in fixed:
            out.append(i)
    return out


# 3 Kas 2026, Bahadır (sel su kontrolü): selde yüzdürme izinli etki (V12 "floats free and is carried fast"). d kuralının
# (ölçek küçültücü) "floats" eşleşmesi sadece VERBATIM havuz dilimlerinden geliyorsa ret yok; GPT'nin yazdığı dilimde
# (kişi cümlesi ya da bayrak kapalıyken) aynı kelime yine reddedilir.
FLOAT_EXEMPT_EVENTS = (FLOOD,)


# 4 Kas 2026, Bahadır (A5, A4, B5): koddan birebir gelen metinde kameraya yakınlık ("races toward the camera", "right
# below the camera"). b kuralı (hikâyede kamera kelimesi yok) sadece GPT'nin yazdığı kısımda geçerli: kamera kelimesi
# yalnızca birebir kod cümlelerinden geliyorsa ret yok.
CAMERA_EXEMPT_EVENTS = (LIBERTY,   # 6 Kas (kilit): sel çıktı (3249de8 metinlerinde kamera kelimesi yok)
                        # 11 Kas (2) (7): Bahadır'ın birebir insan cümlelerinde "below the camera" (orman I4, helikopter I2);
                        # sadece koddan gelen cümle muaf, GPT cümlesinde kural aynen
                        WILDFIRE, HELICOPTER,
                        # 11 Kas (8) (3): dev dalga I10-I12 "toward the camera" / "below the camera" (birebir kod cümlesi)
                        TIDAL)


def verbatim_story_exempt(spec: dict, slices: dict[str, str], issues: list[dict]) -> list[dict]:
    out = issues
    if spec["event"] in CAMERA_EXEMPT_EVENTS:   # kod yedeği de birebir kod metni (VERBATIM bayrağından bağımsız)
        from core.creative_pipeline import CAMERA_WORDS
        code = code_sentences(spec)
        # 11 Kas (8): dev dalgada spec insan kimliği taşımıyorsa (kod yedeği kendi seçti) havuzdaki aktif cümleler de
        # koddan sayılır (birebir eşleşme). Sadece dev dalga: kilitli olayların davranışı aynı
        if spec["event"] == TIDAL and not spec.get("people_line"):
            code |= {people_line_text(spec, i) for i, _ in fallback_candidates_ids(spec)}
        rest = [spec["key_visual"]] + [s for f in SLICE_FIELDS for s in _sentences(slices.get(f, "")) if s not in code]
        if not find_terms(CAMERA_WORDS, " ".join(rest)):
            out = [i for i in out if i["rule"] != "b_no_camera_words"]
    if spec["event"] not in FLOAT_EXEMPT_EVENTS:
        return out
    from core.creative_pipeline import SCALE_REDUCERS
    rest = [spec["key_visual"], slices.get("slice_1_rest", "")] + [_without_pool_text(spec, f, slices.get(f, ""))
                                                                    for f in ("slice_2", "slice_3")]
    if find_terms(SCALE_REDUCERS, " ".join(rest)):
        return out
    return [i for i in out if i["rule"] != "d_no_scale_reducers"]


# ── KOD YEDEĞİ (16 Eki 2026, Bahadır: hibrit hikâye) ─────────────────────────────────────────────────────────
# GPT iki denemede de kapıdan geçemezse üretim durmaz: üç dilim koddaki onaylı metinlerden kurulur. 0-4s: kilit cümle
# (zaten kodda) + olayın/ortamın insan cümlesi havuzundan biri (rastgele, kelime sınırlarına sığanlar arasından);
# 4-9s ve 9-15s: seçilen beat'in kod metni olduğu gibi. Beat metni dilim alt sınırından (10 kelime) kısaysa tek sabit
# geçiş kalıbı (FALLBACK_TRANSITION) başa eklenir. Yedek de son denetimden (final_prompt_issues) geçer; hiçbir uygun
# insan cümlesi sığmazsa StructureError (Kie'ye gidilmez). Hangi kombinasyonların sığmadığı
# tests/test_story_fallback.py'de tek tek sayılır (havuzdan çıkarılmaz, Bahadır karar verir).
FALLBACK_TRANSITION = "Seconds later, in full view, "
# 11 Kas 2026 (5), Bahadır (6): dev dalgada dolgu bağlantısı yok (kaynağı bu kalıp; dev dalgada W5 tetikliyordu, W5 pasif)
NO_TRANSITION_EVENTS = (TIDAL,)
# {N}: kaçan kişi sayısı (büyük harfle). Kişi kuralı olmayan olayda (sel) sayı yok.
_FB_TORNADO = ("{N} people sprint for cover from the tornado.", "{N} onlookers run inland away from the tornado.",
               "{N} residents flee from the tornado toward the buildings.",
               "{N} pedestrians scramble for cover as the tornado hits.", "{N} people run from the tornado.",
               "{N} onlookers dash away from the swirling debris.")
_FB_FLAMES = ("{N} residents run from the flames down the street.", "{N} villagers flee from the fire toward the road.",
              "{N} people sprint away from the flames.", "{N} residents scramble downhill away from the fire.",
              "{N} people run from the flames.", "{N} villagers dash away from the burning slope.")
# 22 Eki (genel kalite devam): korkuluk / teras / balkon geçen insan cümleleri "in the street right below" oldu
# 31 Eki, Bahadır (insan + scatter yasağı): "scatter" geçen yedek insan cümleleri "flee" oldu (kelime sayısı aynı).
# Önceki: "{N} people scatter in the street below." (çığ köy/orman, kayak, meteor), "{N} residents scatter in the
# street below." (deprem)
_FB_AVA_NEAR = ("{N} villagers run away right below.", "{N} people flee in the street right below.",
                "{N} villagers sprint off right below.", "{N} residents run from it just below.",
                "{N} people flee in the street below.", "{N} villagers dash away just beneath.")
_FB_EQ_NEAR = ("{N} residents run away in the street below.", "{N} neighbours flee in the street right below.",
               "{N} people sprint off right below.", "{N} residents flee in the street below.",
               "{N} people run away in the street right below.", "{N} neighbours dash away just below.")
# 3 Kas 2026, Bahadır (toplu düzeltme, Aşama 3): sel ve dev dalgada insan ekseni (diğer olaylardaki kişi ekseniyle aynı
# biçim: kaçan kişi sayısı {N} + insan cümlesi). Kaçış hedefi somut (bina girişi, merdiven, otopark merdiveni), fiil
# "run" ya da "sprint" (scatter/scramble/dash yok), yokuş yukarı / higher ground yok. Cümle LRU ile döner
# (PEOPLE_AXIS_EVENTS, eksen "insan"): I1-I2 KANITLI (eski kalıp), I3-I6 DENEME (en fazla %20, art arda gelmez).
# Önceki havuzlar FALLBACK_PEOPLE_RETIRED'da (pasif, silinmedi).
FALLBACK_PEOPLE_RETIRED = {
    METEOR: ("{N} people run off right below.", "{N} residents flee in the street right below.",
             "{N} people sprint inland in the street below.", "{N} residents run from it just below.",
             "{N} people flee in the street below.", "{N} neighbours dash inland right below."),
    FLOOD: ("Pedestrians scramble onto steps and ledges as it hits.", "People run for the doorways as the water hits.",
            "Pedestrians flee up the steps of the nearest buildings.",
            "Residents climb onto high ledges as the water spreads.",
            "People scramble away from the curb toward higher steps.",
            "Pedestrians dash for the doorways as the street floods."),
    TIDAL: ("{N} pedestrians run from the wave toward the buildings.", "{N} residents sprint away from the wave up the street.",
            "{N} people flee from the wave toward higher steps.", "{N} pedestrians scramble up the steps away from the wave.",
            "{N} people run inland as the wave hits.", "{N} residents dash away from the wave."),
}
FALLBACK_PEOPLE = {
    # I1 eski "People run for the doorways as the water hits.", I2 eski "Pedestrians flee up the steps of the nearest
    # buildings." (kişi sayısı ve "run" ile)
    FLOOD: ("{N} pedestrians run for the doorways as the water hits.",
            "{N} people run up the steps of the nearest building.",
            "{N} people sprint into the entrance of an office building.",
            "{N} pedestrians run for the stairway of a parking garage.",
            "{N} people sprint into a hotel lobby across the street.",
            "{N} pedestrians run up the stairs of a shopping arcade."),
    # I1, I2 eski cümleler (1. ve 5.) birebir. 11 Kas (7), Bahadır: I1 metni değişti (önceki "{N} pedestrians run from
    # the wave toward the buildings."; kayıt FALLBACK_PEOPLE_RETIRED[TIDAL])
    TIDAL: ("{N} pedestrians run from the wave into the nearest apartment entrance.", "{N} people run inland as the wave hits.",
            "{N} people sprint into the entrance of a seafront hotel.",
            "{N} pedestrians run up the stairs of an apartment building.",
            "{N} residents sprint for the stairway of a parking garage.",
            "{N} people run for the doorway of a seafront café.",
            # 11 Kas 2026, Bahadır (B5): hedefli kaçış, birebir (I_A, I_B, I_C -> I7, I8, I9; başa kişi sayısı {N})
            "{N} people run up the street away from the sea toward the apartment entrances.",
            "{N} people run up the stairs of an apartment building.",
            "{N} people run up the side lane toward the hill behind the town.",
            # 11 Kas 2026 (8), Bahadır (3): yön kameraya göre (insanlar dalgadan kaçıp kameraya doğru koşar), birebir
            # (I10, I11, I12). I1-I9 PASİF (DISABLED_PEOPLE_LINES; silinmedi). I12 Bahadır onayıyla kısa hâl: verilen
            # metin ("...as the wave hits the street behind them.", 20 kelime) 0-4s insan dilimi sınırına (18) sığmıyordu
            "{N} people sprint up the street toward the camera, the wave right behind them.",
            "{N} pedestrians run toward the camera and into the apartment entrance right below it.",
            "{N} people race up the steps of the building below the camera as the wave hits."),
    # 23 Eki, Bahadır (heyelan testi): çamur yukarıdan geliyor; "uphill" / "up the street" insanları çamura doğru
    # koşturuyordu. Önceki: "{N} residents run uphill away from the mud.", "{N} people flee from the mud up the
    # street.", "{N} pedestrians scramble uphill as the mud hits.", "{N} pedestrians dash uphill away from the flow."
    # 23 Eki (2), Bahadır: "{N} people run for higher ground." de çıktı (üç heyelan olayında; yukarı = çamura doğru).
    # Yerine gelen aynı uzunlukta (6 kelime): en kısa cümle sıkışık kombinasyonları 175'e sığdırıyor
    MUDSLIDE: ("{N} residents run down the street away from the mud.",
               "{N} people flee from the mud toward the lower street.",
               "{N} pedestrians scramble away as the mud hits.", "{N} residents sprint away from the mud.",
               "{N} people run from the mud.", "{N} pedestrians dash away from the flow."),
    SLOPE: ("{N} drivers scramble out and run from the mud.", "{N} drivers flee from the mud along the road.",
            "{N} residents run away from the mud.", "{N} drivers sprint for the far side of the road.",
            "{N} people run from the mud.", "{N} drivers dash away as the mud hits."),
    # 23 Eki: MUDSLIDE gibi. Önceki: "{N} villagers run uphill away from the mud.", "{N} residents dash uphill
    # between the houses."
    # 11 Kas 2026 (2), Bahadır (7): heyelan köy, orman, helikopter, karaya vurur ve bombalarda insan cümlesi BİREBİR eksen
    # (GPT yazmaz, LRU, {N} kişi aralığından). Önceki havuzlar FALLBACK_PEOPLE_RETIRED'da (pasif, silinmedi)
    VILLAGE: ("{N} villagers run down the lane away from the mud.",
              "{N} villagers run up the stone steps of the nearest house.",
              "{N} residents sprint across the square into the doorway of a stone barn."),
    LANDFALL: ("{N} people sprint into the entrance of the building across the street.",
               "{N} pedestrians run up the steps of the nearest building.",
               "{N} people run off the waterfront into the side street behind the houses."),
    # 3 Ara 2026, Bahadır (son küçük düzeltme, madde 4): marina kod yedeği tek insan cümlesi (kalabalık, sayı yok).
    # Önceki havuz (_FB_TORNADO) FALLBACK_PEOPLE_RETIRED[MARINA_TORNADO]'da (pasif, silinmedi)
    MARINA_TORNADO: ("A crowd of people runs off the quay toward the buildings.",),
    AVENUE: _FB_TORNADO,
    WILDFIRE: ("{N} residents run down the street toward the parked cars at the bottom of the hill.",
               "{N} people run up the steps of the nearest house.",
               "{N} neighbors sprint down the road toward the town below.",
               "{N} people run across the street into the house below the camera."),
    HELICOPTER: ("{N} residents run down the street toward the parked cars.",
                 "{N} people sprint across the gardens toward the houses below the camera.",
                 "{N} neighbors run down the road toward the bottom of the hill."),
    # 31 Eki (3), Bahadır (spot-ortam): "tower" -> "building" (cephe C/E ortamında kule yok). Önceki "...from the burning
    # tower.", "...sprint away from the tower.", "...dash across the street away from the tower."
    FACADE_FIRE: ("{N} pedestrians run from the burning building.", "{N} people flee from the flames across the street.",
                  "{N} pedestrians sprint away from the building.", "{N} residents scramble away from the falling debris.",
                  "{N} people run from the flames.", "{N} pedestrians dash across the street away from the building."),
    # 31 Eki (2), Bahadır: volkan yedek insan cümlelerinde "villagers" -> "residents" (banliyö/kasaba ortamı). Önceki
    # metinler aynı, sadece "villagers" kelimesi
    ERUPTION: ("{N} residents run from the eruption down the street.", "{N} residents flee from the eruption toward the houses.",
               "{N} people sprint away from the eruption.", "{N} residents scramble down the street away from it.",
               "{N} people run from the eruption.", "{N} residents dash away along the village street."),
    # 6 Kas 2026, Bahadır (Aşama 4): kül bulutu insan ekseni P1-P3 birebir (VERBATIM, {N} = 3-6), hepsi DENEME. Önceki
    # havuz FALLBACK_PEOPLE_RETIRED'da. 6'dan az: bilerek (PEOPLE_POOL_MIN_EXEMPT)
    PYROCLASTIC: ("{N} people sprint into the open doorway of the house right below.",
                  "{N} people run for the garage of a house across the street below.",
                  "{N} people sprint down the street toward a stone archway below."),
    VOLCANIC_BOMBS: ("{N} residents run into the doorway of the house across the street.",
                     "{N} people sprint down the street toward the corner shop and run inside.",
                     "{N} villagers run under the stone archway at the end of the street."),
    AVALANCHE_VILLAGE: _FB_AVA_NEAR, AVALANCHE_FOREST: _FB_AVA_NEAR,
    AVALANCHE_SKI: ("{N} guests run away right below.", "{N} guests flee in the street right below.",
                    "{N} people sprint off right below.", "{N} guests run from it just below.",
                    "{N} people flee in the street below.", "{N} guests dash away just beneath."),
    EARTHQUAKE_APARTMENT: _FB_EQ_NEAR, EARTHQUAKE_OLD_STREET: _FB_EQ_NEAR,
    # 29 Eki: meteor (kilit cümle 33 kelime; en kısa cümle 6 kelime, sığma çiftleri ona göre)
    # 3 Kas 2026, Bahadır (Aşama 6): insanlar kameraya yakın: kıyı yolunda ve teraslarda, hemen aşağıda koşar (önceki
    # havuz FALLBACK_PEOPLE_RETIRED'da). Fiil run/sprint; "no person or face close to the camera" ile çelişmesin diye
    # "right below" / "just below" (kameranın dibinde değil, karenin alt kısmında)
    # 205 tavanında pay 0-1 kelime: en kısa cümle eskisi gibi 6 kelime
    METEOR: ("{N} people run on terraces below.", "{N} residents sprint across terraces below.",
             "{N} people run along the promenade below.", "{N} residents run down terrace steps below.",
             "{N} people sprint along the coastal road below.", "{N} residents run on the coastal road right below."),
    # 4 Kas (B9), Bahadır: Özgürlük Anıtı insan ekseni P1-P3 birebir (VERBATIM, {N} = 3-6). 6'dan az: bilerek
    # (PEOPLE_POOL_MIN_EXEMPT)
    LIBERTY: ("{N} people sprint off the waterfront promenade into the building entrances below.",
              "{N} people sprint across the park lawn toward the subway entrance.",
              "{N} people run into the lobby of the building below."),
}
PEOPLE_POOL_MIN_EXEMPT = {LIBERTY: 3, PYROCLASTIC: 3, MARINA_TORNADO: 1,   # 3 Ara: marina tek kalabalık cümlesi
                          # 11 Kas (2) (7): birebir insan ekseni, Bahadır'ın cümle sayısı (bilerek 6'dan az)
                          WILDFIRE: 4, HELICOPTER: 3, LANDFALL: 3, VOLCANIC_BOMBS: 3, VILLAGE: 3}
# 11 Kas (2) (7): önceki yedek insan havuzları (pasif, silinmedi). Hortum marina ve cadde _FB_TORNADO ile aynen
FALLBACK_PEOPLE_RETIRED.update({
    WILDFIRE: _FB_FLAMES, HELICOPTER: _FB_FLAMES, LANDFALL: _FB_TORNADO,
    VOLCANIC_BOMBS: ("{N} residents run from the falling rocks.", "{N} residents flee down the street from the rocks.",
                     "{N} people sprint away from the falling rocks.", "{N} residents scramble for cover from the rocks.",
                     "{N} people run for cover from it.", "{N} residents dash away between the houses."),
    VILLAGE: ("{N} villagers run down the lane away from the mud.",
              # 30 Eki (2), Bahadır: önceki "{N} residents flee from the torrent to higher ground." (yukarı = çamura doğru)
              "{N} residents sprint along the lane as the mud torrent smashes into the houses behind them.",
              "{N} villagers scramble up the stone steps.", "{N} villagers sprint away from the mud.",
              "{N} people flee from the mud.", "{N} residents dash away between the houses."),
})
FALLBACK_PEOPLE_RETIRED[MARINA_TORNADO] = _FB_TORNADO   # 3 Ara: marinanın önceki yedek insan cümleleri (pasif)
FALLBACK_PEOPLE_RETIRED[PYROCLASTIC] = (   # 6 Kas: kül bulutunun önceki yedek insan cümleleri (pasif, silinmedi)
    "{N} residents run from the cloud down the street.", "{N} residents flee from the cloud between the houses.",
    "{N} people sprint away from the cloud.", "{N} residents scramble away from the cloud.",
    "{N} people run from the cloud.", "{N} residents dash down the street away from it.")
# 🔥 Ateş hortumu: ortama göre (kilit cümle 28-29 kelime, en uzun beat çifti 39: insan cümlesi 6-7 kelime)
FALLBACK_PEOPLE_FIRE_ENV = {
    # 11 Kas (4), Bahadır (4): "dash" -> "run" (forest_edge/5, tree_street/5, village_woods/6); başka değişiklik yok.
    # forest_edge/5 artık forest_edge/1 ile aynı metin (talimat birebir)
    "forest_edge": ("{N} people run between the houses below.", "{N} neighbors flee in the yard below.",
                    "{N} people sprint away right below.", "{N} residents run away in the street right below.",
                    "{N} people run between the houses below.", "{N} neighbors run through the yard below."),
    "tree_street": ("{N} people run down the street below.", "{N} residents flee in the street below.",
                    "{N} people sprint away right below.", "{N} neighbors run along the street below.",
                    "{N} people run away in the street right below.", "{N} residents run across the street below."),
    "village_woods": ("{N} villagers run between the houses below.", "{N} villagers flee down the street below.",
                      "{N} people sprint away right below.", "{N} villagers run through the yard below.",
                      "{N} people run away in the street right below.", "{N} villagers run in the gardens below."),
}


PEOPLE_AXIS_EVENTS = (FLOOD, TIDAL, LIBERTY, PYROCLASTIC,   # 4 Kas (B9): Özgürlük Anıtı P1-P3; 6 Kas: kül bulutu P1-P3
                      WILDFIRE, HELICOPTER, LANDFALL, VOLCANIC_BOMBS, VILLAGE)   # 11 Kas (2) (7): birebir insan ekseni
PEOPLE_AXIS_PROVEN = ("I1", "I2")
PEOPLE_AXIS_TRIAL_SHARE = 0.20
# 11 Kas 2026, Bahadır (B5): olaya özel kanıtlı/ana insan cümleleri ve PASİF insan cümleleri (silinmedi; kimlikler sıra
# numarasıyla sabit). Dev dalga I2 "run inland" hedefsiz (hiçbir üretimde yok, kod yedeği metni): yerine I7-I9 ana öğe
# 11 Kas (8), Bahadır (3): dev dalga ana öğeleri I10-I12 (önceki ("I1", "I7", "I8", "I9"); eşit LRU, deneme yok)
PEOPLE_AXIS_PROVEN_BY_EVENT = {TIDAL: ("I10", "I11", "I12"),
                               # 11 Kas (2) (7): Bahadır'ın cümleleri hepsi ana öğe (deneme yok; eşit LRU)
                               WILDFIRE: ("I1", "I2", "I3", "I4"), HELICOPTER: ("I1", "I2", "I3"),
                               LANDFALL: ("I1", "I2", "I3"), VOLCANIC_BOMBS: ("I1", "I2", "I3"),
                               VILLAGE: ("I1", "I2", "I3")}
# 11 Kas (7), Bahadır: dev dalga I6 ("run for the doorway of a seafront café": insanlar dalgaya doğru koşuyor) PASİF
# 11 Kas (8), Bahadır (3): dev dalgada önceki aktif cümlelerin hepsi (I1, I3, I4, I5, I7, I8, I9) PASİF, aktif I10-I12
DISABLED_PEOPLE_LINES: dict[str, set[str]] = {TIDAL: {"I1", "I2", "I3", "I4", "I5", "I6", "I7", "I8", "I9"}}


def people_axis_proven(event: str) -> tuple[str, ...]:
    return PEOPLE_AXIS_PROVEN_BY_EVENT.get(event, PEOPLE_AXIS_PROVEN)

# ── SEL İNSAN HİKÂYESİ EKSENİ (4 Kas 2026, Bahadır, A4) ─────────────────────────────────────────────────────────────
# Selde tek cümlelik insan ekseni (I1-I6, FALLBACK_PEOPLE[FLOOD]) yerine her videoda AYNI insanları üç dilim boyunca
# takip eden hikâye: a cümlesi 0-4s'e (kilit cümleden sonra), b cümlesi 4-9s'e, c cümlesi 9-15s'e (beat metninin
# sonuna) eklenir. Metinler BİREBİR koddan (VERBATIM); GPT'nin yazdığı insan cümleleri atılır. İnsanlar her hikâyede
# kurtulur (suda kaybolma, boğulma, sürüklenme yok; GPT çıktısında flood_people_loss_issues). I1-I6 selde PASİF
# (silinmedi). Eksen anahtarı "insan" (Notion "Eksenler"; değerler H1-H5), LRU; hepsi DENEME (SEL_DOGRULAMA açıkken
# eşit LRU). Hikâye cümlelerindeki cam/pencere/korkuluk detayları ana beat değil: havuz lintinde ince hedef sayılmaz
# (STORY_LINT_THIN_OK).
# 4 Kas (2), Bahadır kararı (bütçe): kısa hâller (anlam aynı), sel tavanı 215, karakter 1400 aynen, ortam metni aynen.
# İlk hâller (205'te hiçbir kombinasyon sığmadı) FLOOD_STORIES_LONG'da.
FLOOD_STORIES = {
    "H1": ("Two people run for the doorway right below the camera.",
           "Waist-deep, they cling to a railing as a shop window bursts.",
           "They climb the steps as the surge bursts the windows behind them."),
    "H2": ("A small group is trapped at the bus stop right below.",
           "Holding hands, they push along the wall as a shop window shatters.",
           "They rush through an apartment door as the windows behind them burst."),
    "H3": ("Three people run along the sidewalk right below the camera.",
           "Waist-deep, they wade on as a shop window bursts beside them.",
           "They reach a raised doorway as the surge slams the windows around them."),
    "H4": ("A man pulls a woman toward the shop entrance right below.",
           "Chest-deep, they watch the shop's glass door burst in front of them.",
           "They climb the stone steps as the surge bursts the first-floor windows."),
    "H5": ("Four people splash across the intersection right below the camera.",
           "They grab a stair railing as a shop window bursts next to them.",
           "They pull each other through a door as the surge hits the windows."),
}
FLOOD_STORIES_LONG = {
    "H1": ("Two people run toward the doorway of the building right below the camera.",
           "The water reaches their waist and they cling to a railing as the shop window beside them bursts.",
           "They pull themselves up the steps below as the surge bursts the first-floor windows behind them."),
    "H2": ("A small group is caught at the bus stop right below the camera.",
           "Holding on to each other, they push along the wall as a shop window shatters beside them.",
           "They rush through an open apartment door as the surge bursts the ground-floor windows behind them."),
    "H3": ("Three people run along the sidewalk right below the camera toward a raised doorway.",
           "Waist-deep, they wade on as a shop window bursts and water pours inside.",
           "They reach the doorway steps and climb as the surge slams into the windows around them."),
    "H4": ("A man pulls a woman out of the street toward the shop entrance right below the camera.",
           "The water rises to their chests as the shop's glass door bursts in front of them.",
           "They climb onto the stone steps of the building below as the surge bursts the first-floor windows."),
    "H5": ("Four people splash across the flooded intersection right below the camera.",
           "They hold the railing of a building's steps as a shop window bursts next to them.",
           "They pull each other up the steps and through the door as the surge hits the windows below."),
}
# 6 Kas 2026, Bahadır (KİLİT, Aşama 0): hikâye ekseni PASİF (H1-H5 ve uzun hâlleri kayıtta), sel I1-I6'ya döndü. Sel
# kilitli (LOCKED_EVENTS): açılırsa snapshot farkı 0 kuralı kırılır.
STORY_AXIS: dict[str, dict] = {}
STORY_SLICE_INDEX = {"slice_1_rest": 0, "slice_2": 1, "slice_3": 2}
# Hikâye ekseni lintinde ince hedef sayılmayan detaylar (insanların yanındaki tehlike / tutunma yeri, ana beat değil)
STORY_LINT_THIN_OK = ("glass", "shop window", "pane", "window pane", "windowpane", "railing")
# 4 Kas (A3/A4/B9): 0-4s insan cümlesi VERBATIM olan olaylar (GPT'nin insan cümlesi atılır, seçilen eksen öğesi birebir).
# Dev dalga I1-I6 ({N} dolu), sel hikâye a cümlesi, Özgürlük Anıtı P1-P3 ({N} dolu). Kilitli olaylar yok.
# 6 Kas (kilit): sel çıktı (3249de8'de selin 0-4s insan cümlesini GPT yazar, kod yedeğinde I1-I6)
VERBATIM_PEOPLE_EVENTS = (TIDAL, LIBERTY, PYROCLASTIC,   # 6 Kas: kül bulutu (GPT'nin insan cümlesi atılır)
                          WILDFIRE, HELICOPTER, LANDFALL, VOLCANIC_BOMBS, VILLAGE)   # 11 Kas (2) (7)
# 11 Kas (2) (7): 4-9s / 9-15s dilimleri GPT'de kalan (VERBATIM_OFF_EVENTS) ama 0-4s insan cümlesi birebir olan olaylar
PEOPLE_ONLY_VERBATIM_EVENTS = (WILDFIRE, HELICOPTER, LANDFALL, VOLCANIC_BOMBS, VILLAGE)
# Eksen öğesi kimlik öneki (Özgürlük Anıtı P, diğerleri I; sel hikâyesi H pasif)
PEOPLE_ID_PREFIX = {LIBERTY: "P", PYROCLASTIC: "P"}


def story_axis_on(event: str) -> bool:
    return event in STORY_AXIS


def people_line_id(i: int, event: str | None = None) -> str:
    return f"{PEOPLE_ID_PREFIX.get(event, 'I')}{i + 1}"


def fallback_people_pool(spec: dict) -> tuple[str, ...]:
    if spec["event"] == FIRE_TORNADO:
        return FALLBACK_PEOPLE_FIRE_ENV[spec["fire_env"]]
    if story_axis_on(spec["event"]):   # 4 Kas (A4): selde 0-4s insan cümlesi hikâyenin a cümlesi
        return tuple(s[0] for s in STORY_AXIS[spec["event"]].values())
    return FALLBACK_PEOPLE[spec["event"]]


def people_line_text(spec: dict, line_id: str | None) -> str | None:
    """Eksen öğesinin 0-4s cümlesi ({N} dolu, kod yedeğiyle aynı biçim); bilinmeyen kimlikte None."""
    for i, t in enumerate(fallback_people_pool(spec)):
        if people_line_id(i, spec["event"]) == line_id:
            return clean_slice(t.format(N=people_word(spec).capitalize()))
    return None


def story_sentence(spec: dict, slot: str) -> str | None:
    """Selde seçilen hikâyenin o dilimdeki cümlesi (spec["people_line"]); hikâye ekseni yoksa None."""
    story = STORY_AXIS.get(spec["event"], {}).get(spec.get("people_line"))
    return story[STORY_SLICE_INDEX[slot]] if story else None


# 3 Kas 2026, Bahadır (sel su kontrolü): su seviyesi profili koddan, dilimin başında birebir (VERBATIM ve kod yedeği aynı
# metin; GPT değiştiremez). 0-4s açılış A aynen (bel hizası). Sadece sel.
# 6 Kas (kilit): 3249de8 cümlesi. 4 Kas (A5) hâli PASİF: FLOOD_4KAS_PASSIVE_WATER
WATER_LEVEL_LINES = {FLOOD: {"slice_2": "Water rises past the car windows.",
                             "slice_3": "A second surge, first-floor high, slams in."}}


# 11 Kas 2026 (3), Bahadır (5): devam (2a) + hareket (2b) cümleleriyle tavan 205'te hâlâ sığmayan çiftler. Sığmayan =
# rotasyondaki hiçbir kadraj ve insan cümlesiyle sığmıyor (scripts/frame_budget.py döngüsü). Dışlanmasalar üretimdeki
# sığma koruması rotasyon dışı kadraja düşer; ateş hortumunda tek sığan mod A (göz hizası, takip eden kamera): yüksek-sabit
# kuralına aykırı. Açılışa bağlı olanlar opening_axis.BUDGET_TRIPLES_11KAS_3'te. Kayıt; açmak: kümeden çıkar
# 11 Kas (4): kayıt (önceki tur); aktif liste BUDGET_PAIRS_11KAS_3 madde 1-2'den sonra sıfırdan hesaplandı
BUDGET_PAIRS_11KAS_3_ESKI = {
    FIRE_TORNADO: {("T4", "U1"), ("T4", "U2"), ("T4", "U7"), ("T4", "U8"), ("T4", "U9"), ("T4", "U11"),
                   ("T8", "U1"), ("T8", "U7"), ("T8", "U8"), ("T8", "U9"), ("T8", "U11")},
    HELICOPTER: {("F6", "G2"), ("F6", "G8")},
    TIDAL: {("T3", "W11"), ("T3", "W12"), ("T8", "W5"), ("T8", "W11"), ("T8", "W12")},   # rotasyon açılışı A ile
}
BUDGET_PAIRS_11KAS_3: dict[str, set] = {}
# 11 Kas 2026 (3), Bahadır (2a): 9-15s cümlesinden hemen sonra birebir devam cümlesi (HEDEF 8). Dilim 9-15s'in parçası:
# kod yedeği, birebir hâl ve son denetim aynı metni görür; 9-15s ve toplam kelime üst sınırı cümle kadar uzar
CONTINUATION_LINES = {
    TIDAL: "Until the last frame, the floodwater keeps surging through the street.",
    PYROCLASTIC: "Until the last frame, the ash cloud keeps rolling over the town.",
    WILDFIRE: "Until the last frame, the flames keep spreading from house to house.",
    HELICOPTER: "Until the last frame, the flames keep spreading toward the houses.",
    LANDFALL: "Until the last frame, the tornado keeps tearing through the street.",
    VOLCANIC_BOMBS: "Until the last frame, glowing rocks keep slamming into the street.",
    VILLAGE: "Until the last frame, the mud keeps pouring down the lane.",
    FIRE_TORNADO: "Until the last frame, the fire tornado keeps tearing through the houses.",
}
for _e, _c in CONTINUATION_LINES.items():
    _lo, _hi = slice_words(_e, "slice_3")
    SLICE_WORDS_BY_EVENT.setdefault(_e, {})["slice_3"] = (_lo, _hi + len(_c.split()))
    _tlo, _thi = TOTAL_WORDS_BY_EVENT.get(_e, TOTAL_WORDS)
    TOTAL_WORDS_BY_EVENT[_e] = (_tlo, _thi + len(_c.split()))


def fallback_beat_slice(spec: dict, slot: str) -> str:
    """Seçilen beat'in kod metni; dilim alt sınırından kısaysa sabit geçiş kalıbıyla. 3 Kas: selde su seviyesi cümlesi
    başta (WATER_LEVEL_LINES). 4 Kas (A4): selde seçilen hikâyenin b/c cümlesi sonda (spec["people_line"])."""
    bid = spec["beat_2"] if slot == "slice_2" else spec["beat_3"]
    text = beat_text(spec["event"], slot, bid, spec["vehicle"])
    level = WATER_LEVEL_LINES.get(spec["event"], {}).get(slot)
    if (len(text.split()) + (len(level.split()) if level else 0) < SLICE_WORDS[slot][0]
            and spec["event"] not in NO_TRANSITION_EVENTS):
        text = FALLBACK_TRANSITION + text
    text = clean_slice(text[0].upper() + text[1:])
    out = f"{level} {text}" if level else text
    story = story_sentence(spec, slot)
    out = f"{out} {story}" if story else out
    cont = CONTINUATION_LINES.get(spec["event"]) if slot == "slice_3" else None   # 11 Kas (3), 2a
    return f"{out} {cont}" if cont else out


def _fallback_fits(spec: dict, slices: dict[str, str]) -> bool:
    """Kelime/karakter sınırları (dilim aralıkları, toplam aralık, 175 kelime, karakter)."""
    for f in SLICE_FIELDS:
        lo, hi = slice_words(spec["event"], f)
        if not lo <= len(slices[f].split()) <= hi:
            return False
    lo, hi = TOTAL_WORDS_BY_EVENT.get(spec["event"], TOTAL_WORDS)
    if not lo <= len(plain_story(spec, slices).split()) <= hi:
        return False
    prompt = assemble_prompt(spec, slices)
    if len(prompt.split()) > max_prompt_words(spec["event"]):   # yedekte 175 kelime (16 Eki); meteor 195 (29 Eki)
        return False
    return len(prompt) <= max_prompt_chars(spec["event"])


def fallback_candidates_ids(spec: dict) -> list[tuple[str, dict[str, str]]]:
    """Kelime sınırlarına sığan yedek dilim takımları, insan cümlesinin eksen kimliğiyle (I1, I2, ...; selde H1-H5).
    4 Kas (A4): selde her hikâyenin b/c cümlesi kendi adayının 4-9s / 9-15s diliminde."""
    word = people_word(spec).capitalize()
    s2, s3 = fallback_beat_slice(spec, "slice_2"), fallback_beat_slice(spec, "slice_3")
    out = []
    off = DISABLED_PEOPLE_LINES.get(spec["event"], set())   # 11 Kas: pasif insan cümleleri
    for i, t in enumerate(fallback_people_pool(spec)):
        if people_line_id(i, spec["event"]) in off:
            continue
        if story_axis_on(spec["event"]):
            sp = {**spec, "people_line": people_line_id(i, spec["event"])}
            s2, s3 = fallback_beat_slice(sp, "slice_2"), fallback_beat_slice(sp, "slice_3")
        sl = {"slice_1_rest": clean_slice(t.format(N=word)), "slice_2": s2, "slice_3": s3}
        textured = mud_texture(spec, sl)   # 21 Eki (genel kalite): sığarsa dokulu hâl
        if textured is not None and _fallback_fits(spec, textured):
            out.append((people_line_id(i, spec["event"]), textured))
        elif _fallback_fits(spec, sl):
            out.append((people_line_id(i, spec["event"]), sl))
    return out


def fallback_candidates(spec: dict) -> list[dict[str, str]]:
    """Kelime sınırlarına sığan yedek dilim takımları (her biri havuzdan bir insan cümlesiyle)."""
    return [sl for _, sl in fallback_candidates_ids(spec)]


def choose_people_line(spec: dict, used: list | None, rng: random.Random) -> tuple[str | None, list]:
    """3 Kas (Aşama 3): insan ekseni (PEOPLE_AXIS_EVENTS). Sığan cümleler içinden: KANITLI (I1, I2) LRU ile; DENEME
    (I3+) en fazla %20 ve son üretim deneme ise gelmez. (kimlik, elenenler). Diğer olaylarda (None, [])."""
    if spec["event"] not in PEOPLE_AXIS_EVENTS:
        return None, []
    opts = [i for i, _ in fallback_candidates_ids(spec)]
    if not opts:
        return None, []
    recent = [u for u in (used or []) if u]
    proven_ids = people_axis_proven(spec["event"])   # 11 Kas: olaya özel (dev dalga I1, I7-I9)
    proven = [i for i in opts if i in proven_ids]
    trial = [i for i in opts if i not in proven_ids]
    last_trial = bool(recent) and recent[-1] not in proven_ids
    use_trial = bool(trial) and not last_trial and (not proven or rng.random() < PEOPLE_AXIS_TRIAL_SHARE)
    group = trial if use_trial else (proven or trial)
    # 4 Kas: doğrulama bayrağı açıkken Özgürlük Anıtı öğeleri eşit LRU. 6 Kas (kilit): sel çıktı (3249de8'de selin insan
    # ekseni I1-I2 KANITLI, I3-I6 DENEME; SEL_DOGRULAMA sadece beat seçimini eşitler)
    if OZGURLUK_DOGRULAMA and spec["event"] == LIBERTY:
        group = opts

    def last_seen(v):
        return max((k for k, u in enumerate(recent) if u == v), default=-1)
    best = min(last_seen(v) for v in group)
    pick = rng.choice([v for v in group if last_seen(v) == best])
    return pick, [v for v in opts if v != pick and v in recent[-1:]]


# 21 Eki (genel kalite), Bahadır: heyelanda çamur gri lapa gibi çıktı. Kilit cümlede "mud" yoksa (yamaç C, köy C/D) kod
# yedeğinde "mud" geçen ilk ifadeye doku eklenir; kilit cümlede varsa dokuyu kilit cümle taşır.
MUD_TEXTURE = "thick brown mud full of rocks, branches and debris"
LANDSLIDE_EVENTS = (MUDSLIDE, SLOPE, VILLAGE)
_MUD_RE = re.compile(r"\b(?:the )?mud(?: and (?:rocks|boulders))?\b", re.I)


def mud_texture(spec: dict, slices: dict[str, str]) -> dict[str, str] | None:
    """Kod yedeği dilimlerinde ilk "mud" ifadesi dokulu (kilit cümlede "mud" yoksa); değişiklik yoksa None."""
    if spec["event"] not in LANDSLIDE_EVENTS or "mud" in spec["key_visual"].lower():
        return None
    for f in SLICE_FIELDS:
        m = _MUD_RE.search(slices[f])
        if m:
            new = MUD_TEXTURE[0].upper() + MUD_TEXTURE[1:] if m.start() == 0 else MUD_TEXTURE
            return {**slices, f: slices[f][:m.start()] + new + slices[f][m.end():]}
    return None


# ── BİREBİR DİLİM (3 Kas 2026, Bahadır: toplu düzeltme, Aşama 1) ─────────────────────────────────────────────────
# Ders: GPT onaylı havuz cümlelerini yeniden yazıyordu ("rolling away", "fiery hail", uydurma araç hareketi, soyut
# final); kelime kara listesi eş anlamlıyla aşılıyordu. Kod yedeği metinleri hep temiz çıktı. Bayrak açık olayda 4-9s
# ve 9-15s dilimleri seçilen beat'in kod metninden (kod yedeğiyle aynı biçim: fallback_beat_slice) KELİMESİ KELİMESİNE
# gelir; GPT'nin döndürdüğü slice_2/slice_3 kullanılmaz, GPT sadece 0-4s insan cümlesini yazar. GPT'nin system
# prompt'u ve mesajı değişmedi (yeni kural/ipucu yok). Dilimler arası bağlaç: kısa beat'te kodun sabit geçişi
# (FALLBACK_TRANSITION). Son denetim (final_prompt_issues -> slice_issues) dilimlerin birebir havuz metni olduğunu
# doğrular; değilse ret.
# Kilitli (kanıtlanmış) olaylar: orman yangını, helikopter, hortum karaya vurur, volkan bombaları, heyelan köy.
# 6 Kas 2026, Bahadır: + Caddelerde ani sel (3249de8 hâli), Özgürlük Anıtı hortumu. Kilit: prompt_snapshot farkı 0
# (40 tohum, tests/fixtures/locked_prompts_40.json).
# 6 Kas (Aşama 5): + Ateş hortumu (havuz temizliğinden sonraki hâli; 5 Kas 00:13 T4+U11 9/10).
LOCKED_EVENTS = (WILDFIRE, HELICOPTER, LANDFALL, VOLCANIC_BOMBS, VILLAGE, FLOOD, LIBERTY, FIRE_TORNADO)
# 3 Kas (devam), Bahadır kararı: ilk 5 kilitli olayda KAPALI (GPT dilimleri HEAD'deki gibi kullanılır; snapshot farkı 0
# olsa da GPT yolu değişmesin). Diğerlerinde AÇIK. 6 Kas: bu küme kilit listesinden AYRI; sonradan kilide giren olaylar
# VERBATIM kalır (kilitlendikleri hâlin GPT yolu değişmesin).
VERBATIM_OFF_EVENTS = (WILDFIRE, HELICOPTER, LANDFALL, VOLCANIC_BOMBS, VILLAGE)
# 11 Kas 2026 (3), Bahadır (1): HEDEF 8'de hikâye TAMAMEN koddan (açılış + insan + orta + final + devam cümlesi; GPT
# hikâye çağrısı yok, creative_pipeline). 4-9s / 9-15s birebir havuz metni: VERBATIM_OFF_EVENTS'teki 5 olay da açık
# (tuple kayıt olarak durur)
CODE_STORY_EVENTS = (WILDFIRE, HELICOPTER, LANDFALL, VOLCANIC_BOMBS, VILLAGE, FIRE_TORNADO, PYROCLASTIC, TIDAL)
VERBATIM_SLICES = {e: e not in VERBATIM_OFF_EVENTS or e in CODE_STORY_EVENTS for e in EVENT_KEY_VISUAL}


# 15 Kas 2026: ⭐ Hit kalıbı · Yaklaşma (cadde) gibi modlar, olayı kilitli olmasa da bu üretimde GPT hikâye çağrısı
# yapılmasın diye olayı geçici olarak "hikâye koddan" sayar (varsayılan boş: normal yol aynen)
CODE_STORY_FORCE: contextvars.ContextVar = contextvars.ContextVar("code_story_force", default=frozenset())


def code_story(event: str) -> bool:
    return event in CODE_STORY_EVENTS or event in CODE_STORY_FORCE.get()


def verbatim_on(event: str) -> bool:
    return bool(VERBATIM_SLICES.get(event))


def verbatim_forms(spec: dict, slot: str) -> set[str]:
    """Dilimin kabul edilen birebir hâlleri: beat'in kod metni (kod yedeğiyle aynı biçim) ve heyelanda çamur dokulu
    hâli (mud_texture kod yedeğinde ilk "mud" ifadesine dokuyu ekler)."""
    text = fallback_beat_slice(spec, slot)
    forms = {text}
    m = _MUD_RE.search(text)
    if spec["event"] in LANDSLIDE_EVENTS and m:
        new = MUD_TEXTURE[0].upper() + MUD_TEXTURE[1:] if m.start() == 0 else MUD_TEXTURE
        forms.add(text[:m.start()] + new + text[m.end():])
    return forms


def verbatim_people_forms(spec: dict, line: str) -> set[str]:
    """11 Kas (2) (7): insan cümlesinin kabul edilen birebir hâlleri: kendisi ve heyelanda kod yedeğinin çamur dokulu hâli
    (mud_texture, kilit cümlede "mud" yoksa ilk "mud" ifadesi dokulu)."""
    forms = {line}
    textured = mud_texture(spec, {"slice_1_rest": line, "slice_2": "", "slice_3": ""})
    if textured is not None:
        forms.add(textured["slice_1_rest"])
    return forms


def verbatim_people_line(spec: dict) -> str | None:
    """4 Kas (A3/A4/B9): 0-4s insan cümlesi VERBATIM olan olayda seçilen eksen öğesinin cümlesi ({N} dolu); seçim
    yoksa (spec["people_line"] boş) ya da olay listede değilse None (GPT cümlesi kalır, eski davranış)."""
    if spec["event"] not in VERBATIM_PEOPLE_EVENTS:
        return None
    if not verbatim_on(spec["event"]) and spec["event"] not in PEOPLE_ONLY_VERBATIM_EVENTS:
        return None
    return people_line_text(spec, spec.get("people_line"))


def apply_verbatim(spec: dict, slices: dict[str, str]) -> dict[str, str]:
    """Bayrak açıksa 4-9s ve 9-15s dilimleri seçilen beat'in kod metniyle değiştirilir (GPT metni atılır). 4 Kas:
    VERBATIM_PEOPLE_EVENTS'te 0-4s insan cümlesi de seçilen eksen öğesinden birebir."""
    if not verbatim_on(spec["event"]):
        line = verbatim_people_line(spec)   # 11 Kas (2) (7): sadece insan cümlesi birebir (GPT dilimleri kalır)
        return {**slices, "slice_1_rest": line} if line is not None else slices
    out = {**slices, "slice_2": fallback_beat_slice(spec, "slice_2"),
           "slice_3": fallback_beat_slice(spec, "slice_3")}
    line = verbatim_people_line(spec)
    if line is not None:
        out["slice_1_rest"] = line
    return out


def verbatim_issues(spec: dict, slices: dict[str, str]) -> list[dict]:
    """Bayrak açıksa 4-9s ve 9-15s seçilen havuz metniyle birebir aynı olmalı (4 Kas: insan cümlesi de)."""
    if not verbatim_on(spec["event"]):
        line = verbatim_people_line(spec)   # 11 Kas (2) (7): sadece insan cümlesi
        if line is not None and slices.get("slice_1_rest", "") not in verbatim_people_forms(spec, line):
            return [_issue("verbatim_people", "0-4s: insan cümlesi seçilen eksen öğesiyle birebir aynı değil",
                           f"'slice_1_rest' must be exactly: {line}")]
        return []
    out = []
    for slot in ("slice_2", "slice_3"):
        if slices.get(slot, "") not in verbatim_forms(spec, slot):
            label = "4-9s" if slot == "slice_2" else "9-15s"
            out.append(_issue("verbatim_slice", f"{label}: havuz metniyle birebir aynı değil",
                              f"'{slot}' must be exactly: {fallback_beat_slice(spec, slot)}"))
    line = verbatim_people_line(spec)
    if line is not None and slices.get("slice_1_rest", "") not in verbatim_people_forms(spec, line):   # 11 Kas (3)
        out.append(_issue("verbatim_people", "0-4s: insan cümlesi seçilen eksen öğesiyle birebir aynı değil",
                          f"'slice_1_rest' must be exactly: {line}"))
    return out


def build_fallback(spec: dict, rng: random.Random | None = None, line: str | None = None) -> dict[str, str]:
    """Kod yedeği dilimleri. Sığan insan cümlesi yoksa StructureError (kelime sınırı; kombinasyon raporda).
    line: 3 Kas (Aşama 3), insan ekseninin seçtiği cümle kimliği (sığıyorsa o kullanılır)."""
    if line is not None:
        chosen = [sl for i, sl in fallback_candidates_ids(spec) if i == line]
        if chosen:
            return chosen[0]
    cands = fallback_candidates(spec)
    if not cands:
        raise StructureError(f"Kod yedeği kelime sınırına sığmadı: {spec['event']} / {spec['spot']} / "
                             f"{spec['beat_2']}+{spec['beat_3']} / {spec['vehicle']}")
    return (rng or random).choice(cands)


# ── KALICI HAVUZ LİNTİ (17 Eki 2026, Bahadır: temizlik turu) ────────────────────────────────────────────────────
# Yapılandırılmış hattaki her beat metni ve her araç adı aşağıdaki sözcükleri içeremez; içerirse modül açılışta
# StructureError verir (uyarı değil, HATA). Ders: ince/uzak hedef (direk, tel, çit, tabela, cam), açık arazi ve küçük
# araç videoda kayboluyor ya da yanlış ortam çiziliyor; kusur bizim taraftan gelmesin.
# Mevcut ama kurala göre korunan beat'ler (daha önce üretilmiş videoda kullanıldı ya da zayıflığı sadece tekrar/koyu)
# POOL_LINT_GRANDFATHERED'da tek tek, gerekçeyle durur. Listeye yeni madde eklemek Bahadır onayı ister; listedeki bir
# beat değişir, çıkar ya da artık ihlal etmezse açılış yine hata verir (liste her zaman birebir güncel).
POOL_LINT_THIN = ("glass", "pole", "wire", "cable", "fence", "fencing", "picket", "sign", "signboard", "signpost",
                  "awning", "railing", "guardrail", "guard rail", "window pane", "windowpane", "pane", "windshield",
                  "windscreen", "shop window", "rear window", "lamppost", "lamp post", "street lamp", "streetlamp",
                  "streetlight", "street light", "low wall", "power line", "crate")
POOL_LINT_OPEN_LAND = ("field", "fields", "empty land", "open land", "open ground", "plot", "meadow", "pasture",
                       "farmland", "grassland", "prairie", "empty lot", "vacant lot", "wasteland", "valley floor")
POOL_LINT_SMALL_VEHICLE = ("small car", "small van", "small boxy car", "small vehicle", "small hatchback", "hatchback",
                           "compact", "compact car", "subcompact", "mini car", "minicar", "microcar")
POOL_LINT_SHIP = ("cargo", "tugboat", "tug boat", "fishing boat", "trawler", "freighter", "container ship", "tanker",
                  "commercial ship", "barge")
# 18 Eki (2): ateş hortumu beat'lerinde düz sütun / patlama çağrıştıran sözcükler (videoda huni yerine sütun çıkıyordu)
FIRE_TOR_SHAPE_BANNED = ("column", "plume", "pillar", "explosion", "explode", "blast")
POOL_LINT_RULES = (("ince/uzak hedef", POOL_LINT_THIN), ("açık arazi", POOL_LINT_OPEN_LAND),
                   ("küçük araç", POOL_LINT_SMALL_VEHICLE), ("ticari gemi", POOL_LINT_SHIP))
_PROTECTED = "korunan: daha önce üretilmiş videoda kullanıldı"
_ONLY_REPEAT = "denetimde sadece tekrar/koyu zayıflığı (kural dışı, silinmez)"
_KEPT = "denetimde KALSIN (zayıf değil)"
_WAITING = "çıkış bekliyor: grup 4'ün altına düşerdi, yerine yeni beat sonraki partide"
# (olay, beat) -> gerekçe. Kül bulutu bu turda dokunulmaz (Bahadır).
POOL_LINT_GRANDFATHERED = {
    (FLOOD, "V4"): _KEPT + " (özne araç, direk ikincil)", (FLOOD, "D2"): _PROTECTED + " (3 Eki Kie sel testi V6+D2)",
    (TIDAL, "T6"): _PROTECTED, (TIDAL, "W2"): _PROTECTED, (TIDAL, "W6"): _PROTECTED,
    # 31 Eki, Bahadır: karaya vurur E5 yeni metin (plaj büfesi), koruması kalktı
    # 23 Eki, Bahadır: marina Y3, Z1, Z2, Z6 yeni metin, korumaları kalktı (lint'ten korumasız geçer)
    # 30 Eki, Bahadır: cadde P5, Q3, Q6 ve cephe N5 yeni metin, korumaları kalktı
    (FACADE_FIRE, "M6"): _PROTECTED,
    (ERUPTION, "S4"): _KEPT + " (özne ağaç sırası)", (ERUPTION, "U2"): _KEPT + " (özne araç)",
    (PYROCLASTIC, "P2"): _PROTECTED + "; kül bulutu bu turda dokunulmaz",
    (PYROCLASTIC, "Q2"): _PROTECTED + "; kül bulutu bu turda dokunulmaz",
    (VOLCANIC_BOMBS, "R3"): _PROTECTED, (VOLCANIC_BOMBS, "R4"): _PROTECTED,
    (AVALANCHE_VILLAGE, "A5"): _PROTECTED + " (özne kulübe, çit ikincil)",
}


def pool_lint_hits(text: str) -> list[tuple[str, list[str]]]:
    """Metindeki yasak sözcükler, kural adıyla: [(kural, [sözcükler])]."""
    return [(name, found) for name, terms in POOL_LINT_RULES for found in [find_terms(terms, text)] if found]


def pool_lint_errors() -> list[str]:
    """Havuz lintinin tüm ihlalleri (boş liste = temiz): muaf olmayan beat'ler, araç adları ve güncel olmayan muafiyet
    kayıtları."""
    out = []
    for event, b in EVENT_BEATS.items():
        for slot in ("slice_2", "slice_3"):
            for bid, beat in b[slot].items():
                hits = pool_lint_hits(beat["text"].replace("{vehicle}", "vehicle"))
                if hits and (event, bid) not in POOL_LINT_GRANDFATHERED:
                    out.append(f"{event}/{bid}: {hits}")
                if not hits and (event, bid) in POOL_LINT_GRANDFATHERED:
                    out.append(f"{event}/{bid}: muafiyet gereksiz (ihlal yok)")
    for slot in ("slice_2", "slice_3"):   # 18 Eki (2): ateş hortumu dönen huni; sütun/patlama sözcüğü yok
        for bid, beat in EVENT_BEATS[FIRE_TORNADO][slot].items():
            shape = find_terms(FIRE_TOR_SHAPE_BANNED, beat["text"])
            if shape:
                out.append(f"{FIRE_TORNADO}/{bid}: ateş hortumu beat'inde şekil sözcüğü ({', '.join(shape)})")
    for event in METEOR_EVENTS:   # 29 Eki (ek kural): meteor beat'inde durağan fiil yok, her beat'te büyük temas var
        for slot in ("slice_2", "slice_3"):
            for bid, beat in EVENT_BEATS[event][slot].items():
                static = find_terms(METEOR_STATIC, beat["text"])
                if static:
                    out.append(f"{event}/{bid}: meteor beat'inde durağan fiil ({', '.join(static)})")
                if not find_terms(METEOR_CONTACT, beat["text"]):
                    out.append(f"{event}/{bid}: meteor beat'inde ev/araç/insan/ağaç teması yok")
                if min(METEOR_BEAT_SCORES.get(bid, (0,))) < 3:
                    out.append(f"{event}/{bid}: meteor beat puanı 3'ün altında ya da puansız")
                # 29 Eki (2): kalıcı hasar fiili, tsunami / ikinci meteor yok, su beyaz, nesne koruma kaydı var
                if not find_terms(METEOR_DAMAGE, beat["text"]):
                    out.append(f"{event}/{bid}: meteor beat'inde hasar fiili yok")
                bad = find_terms(METEOR_TSUNAMI_BANNED + METEOR_ONE_BANNED, beat["text"])
                if bad:
                    out.append(f"{event}/{bid}: meteor beat'inde yasak kök ({', '.join(bad)})")
                if find_terms(METEOR_WATER, beat["text"]) and not find_terms(METEOR_WHITE, beat["text"]):
                    out.append(f"{event}/{bid}: meteor beat'inde su beyaz değil")
                if bid not in METEOR_OBJECT_GATES or any(not find_terms(g, beat["text"])
                                                         for g in METEOR_OBJECT_GATES[bid]):
                    out.append(f"{event}/{bid}: meteor nesne koruma kaydı yok ya da metinle uyuşmuyor")
            for bid in METEOR_HELD_BEATS:
                if bid in EVENT_BEATS[event][slot]:
                    out.append(f"{event}/{bid}: puanı düşük madde havuzda")
    for event in VOLCANO_EVENTS:   # 18 Eki: volkan beat'inde "rain" fiili yok (yağmur kapısı/yağış çağrışımı)
        for slot in ("slice_2", "slice_3"):
            for bid, beat in EVENT_BEATS[event][slot].items():
                rain = [t for t in re.findall(r"[a-z]+", beat["text"].lower()) if t in _RAIN_TOKENS]
                if rain:
                    out.append(f"{event}/{bid}: volkan beat'inde 'rain' fiili ({', '.join(rain)})")
    # 31 Eki: çapa kendi beat metninde geçer; yangın kökleri yangın havuzunda, insan + scatter yedek insan cümlesinde yok
    for event, anchors in BEAT_ANCHORS.items():
        for bid, anchor in anchors.items():
            beat = EVENT_BEATS[event]["slice_2"].get(bid) or EVENT_BEATS[event]["slice_3"].get(bid)
            if beat is None or not find_terms(anchor, beat["text"]):
                out.append(f"{event}/{bid}: çapa kaydı havuzda yok ya da metinle uyuşmuyor")
    for event in FIRE_EVENTS:
        texts = [b["text"] for s in ("slice_2", "slice_3") for b in EVENT_BEATS[event][s].values()]
        texts += [EVENT_KEY_VISUAL[event]] + list(FALLBACK_PEOPLE.get(event, ()))
        roots = fire_root_words(" ".join(texts))
        if roots:
            out.append(f"{event}: yangın havuzunda yasak kök ({', '.join(roots)})")
    for event, pool in list(FALLBACK_PEOPLE.items()) + list(FALLBACK_PEOPLE_FIRE_ENV.items()):
        for t in pool:
            if people_scatter(t):
                out.append(f"{event}: yedek insan cümlesinde scatter ({t})")
    for event, bid in POOL_LINT_GRANDFATHERED:
        if bid not in EVENT_BEATS.get(event, {}).get("slice_2", {}) and bid not in EVENT_BEATS.get(event, {}).get(
                "slice_3", {}):
            out.append(f"{event}/{bid}: muafiyet kaydı havuzda olmayan beat için")
    vehicles = [(v, n) for v, lst in REGION_VEHICLES.items() for n, _ in lst] + \
               [(e, n) for e, lst in EVENT_VEHICLES.items() for n, _ in lst]
    for owner, name in vehicles:
        hits = pool_lint_hits(name)
        if hits:
            out.append(f"araç {owner}/{name}: {hits}")
    for view, text in REGION_VIEWS.items():   # görünüm tarifi stil ekine girer: küçük araç / ticari gemi yok
        hits = [h for h in pool_lint_hits(text) if h[0] in ("küçük araç", "ticari gemi")]
        if hits:
            out.append(f"görünüm {view}: {hits}")
    return out


# ── Import anı tutarlılık denetimi: eksik/yanlış veri üretimde değil, açılışta patlasın ──────────────────────
def _validate_data() -> None:
    end = int(SLICE_LABELS[-1].split("-")[1].rstrip("s"))
    if end != config.VIDEO_DURATION_SECONDS:
        raise StructureError(f"Son zaman etiketi {SLICE_LABELS[-1]} video süresiyle ({config.VIDEO_DURATION_SECONDS} sn) "
                             f"uyuşmuyor")
    if set(REGION_VEHICLES) != set(REGION_VIEWS):
        raise StructureError(f"Araç listesi görünümlerle uyuşmuyor: {set(REGION_VEHICLES) ^ set(REGION_VIEWS)}")
    for view, vehicles in REGION_VEHICLES.items():
        if not vehicles or any(not t for _, t in vehicles):
            raise StructureError(f"Görünümde araç/terim yok: {view}")
    if set(EVENT_VEHICLES) - set(EVENT_KEY_VISUAL):
        raise StructureError(f"Araç listesi yapılandırılmamış olayda: {set(EVENT_VEHICLES) - set(EVENT_KEY_VISUAL)}")
    if set(SLICE_RULES) - set(EVENT_KEY_VISUAL):
        raise StructureError(f"Dilim kapısı yapılandırılmamış olayda: {set(SLICE_RULES) - set(EVENT_KEY_VISUAL)}")
    for event, key in EVENT_KEY_VISUAL.items():
        if event not in EVENT_BEATS or not key.endswith(".") or "\n" in key:
            raise StructureError(f"Kilit görsel/olay havuzu eksik: {event}")
        b = EVENT_BEATS[event]
        ids = list(b["slice_2"]) + list(b["slice_3"])
        if len(ids) != len(set(ids)) or not b["slice_2"] or not b["slice_3"]:
            raise StructureError(f"Olay havuzu boş ya da id tekrarı: {event}")
        for slot in ("slice_2", "slice_3"):
            for bid, beat in b[slot].items():
                if not beat.get("text") or not beat.get("terms") or any(not g for g in beat["terms"]):
                    raise StructureError(f"Olay verisi eksik: {event}/{bid}")
        for v, d in b["excluded_pairs"]:
            if v not in b["slice_2"] or d not in b["slice_3"]:
                raise StructureError(f"Yasak eşleşme bilinmeyen id: {v}-{d}")
        for d in b["excluded_views"]:
            if d not in b["slice_3"]:
                raise StructureError(f"Bölge kısıtı bilinmeyen id: {d}")
        for d in b["excluded_spots"]:   # 10 Eki: kamera noktası dışlaması 4-9s ya da 9-15s maddesinde
            if d not in b["slice_3"] and d not in b["slice_2"]:
                raise StructureError(f"Bölge kısıtı bilinmeyen id: {d}")
        for r in SLICE_RULES.get(event, ()):
            if r["field"] not in SLICE_FIELDS or not (r.get("people") or r.get("terms")):
                raise StructureError(f"Dilim kapısı hatalı: {event}/{r.get('rule')}")
        if has_people_rule(event):
            lo, hi = count_range(event, None)
            if any(n not in NUMBER_WORDS for n in range(lo, hi + 1)):
                raise StructureError(f"Kişi aralığının sayı kelimesi yok: {event} {lo}-{hi}")
        if event in REGION_VIEW_EVENTS:
            if event in EVENT_VEHICLES or b["excluded_views"] and set().union(*b["excluded_views"].values()) - set(REGION_VIEWS):
                raise StructureError(f"Görünümlü olayda olay araç listesi ya da bilinmeyen görünüm: {event}")
        elif b["excluded_views"]:
            raise StructureError(f"Görünümsüz olayda görünüm kısıtı var: {event}")
        elif not uses_vehicle(event):   # 13 Eki: araçsız olayın araç listesi olmaz
            # 3 Kas: araçlı beat'leri pasif olan olay (cephe M6) listesini korur (pasif öğe geri açılırsa kullanılır)
            has_off_vehicle = any("{vehicle}" in b[s][bid]["text"] for s in ("slice_2", "slice_3")
                                  for bid in disabled_beats(event) if bid in b[s])
            if event in EVENT_VEHICLES and not has_off_vehicle:
                raise StructureError(f"Araçsız olayda araç listesi var: {event}")
        elif not EVENT_VEHICLES.get(event) or any(not t for _, t in EVENT_VEHICLES[event]):
            raise StructureError(f"Görünümsüz olayın araç listesi yok: {event}")
        for code, terms, *_ in EVENT_BANNED_WORDS.get(event, ()):   # 13 Eki: kod metinleri yasak kelime içermez
            fixed = " ".join([key] + [beat["text"] for slot in ("slice_2", "slice_3") for beat in b[slot].values()])
            if not terms or find_terms(terms, fixed):
                raise StructureError(f"Yasak kelime kod metninde: {event}/{code}")
        for d, spots in b["excluded_spots"].items():
            if spots - set(EVENT_SKELETONS[event]["spots"]):
                raise StructureError(f"Bilinmeyen spot: {event}/{d}: {spots - set(EVENT_SKELETONS[event]['spots'])}")
        for view in structure_views(event):
            for spot in view_spots(event, view):
                if not allowed_pairs(event, view, spot):
                    raise StructureError(f"İzinli olay çifti yok: {event} / {view} / {spot}")
    # 16 Eki: ateş hortumu ortam ekseni. Her nokta tam bir ortamda; ortam noktaları iskeletle aynı; kilit cümleler tek
    # satır ve noktayla biter
    tor_spots = [s for env in FIRE_TOR_ENVS.values() for s in env["spots"]]
    if sorted(tor_spots) != sorted(EVENT_SKELETONS[FIRE_TORNADO]["spots"]) or len(tor_spots) != len(set(tor_spots)):
        raise StructureError("Ateş hortumu ortam noktaları iskeletle uyuşmuyor")
    for name, env in FIRE_TOR_ENVS.items():
        if not env["key"].endswith(".") or "\n" in env["key"] or not env["label"]:
            raise StructureError(f"Ateş hortumu ortam verisi hatalı: {name}")
    # 16 Eki (hibrit hikâye): her araçsız beat'in nesne grubu var; her olayın (ateş hortumunda her ortamın) en az 6
    # insan cümlesi var
    for event, b in EVENT_BEATS.items():
        for slot in ("slice_2", "slice_3"):
            for bid, beat in b[slot].items():
                if "{vehicle}" in beat["text"]:
                    if bid in OBJECT_GROUPS.get(event, {}):
                        raise StructureError(f"Araçlı beat'te nesne grubu sırası olmaz: {event}/{bid}")
                elif not 0 <= OBJECT_GROUPS.get(event, {}).get(bid, -1) < len(beat["terms"]):
                    raise StructureError(f"Nesne grubu eksik/hatalı: {event}/{bid}")
        pools = (FALLBACK_PEOPLE_FIRE_ENV.values() if event == FIRE_TORNADO else [FALLBACK_PEOPLE.get(event, ())])
        if any(len(p) < PEOPLE_POOL_MIN_EXEMPT.get(event, 6) for p in pools):
            raise StructureError(f"Yedek insan cümlesi havuzu 6'dan az: {event}")
    for event, off in list(DISABLED_BEATS.items()) + list(SEL_DOGRULAMA_PASSIVE.items()):   # 29 Eki: kapalı beat'ler havuzda olmalı
        if off - set(EVENT_BEATS[event]["slice_2"]) - set(EVENT_BEATS[event]["slice_3"]):
            raise StructureError(f"Kapalı beat havuzda yok: {event}/{off}")
    for light in EVENT_SKELETONS[METEOR]["weather"]:   # 29 Eki: meteor ortam satırı her ışıkla en fazla 15 kelime
        for env in METEOR_ENVS:
            if len(meteor_setting(env, light).split()) > SETTING_MAX_WORDS:
                raise StructureError(f"Meteor ortam satırı uzun: {env} / {light}")
    for event, retired in RETIRED_BEATS.items():   # 17 Eki: çıkarılan kimlik havuza geri gelmez (Notion geçmişi)
        for bid in retired:
            if bid in EVENT_BEATS[event]["slice_2"] or bid in EVENT_BEATS[event]["slice_3"]:
                raise StructureError(f"Çıkarılmış beat kimliği yeniden kullanılmış: {event}/{bid}")
    # 17 Eki: kalıcı havuz linti (ince/uzak hedef, açık arazi, küçük araç, ticari gemi). Uyarı değil, hata.
    errors = pool_lint_errors()
    if errors:
        raise StructureError("Havuz linti: " + "; ".join(errors))


_validate_data()
