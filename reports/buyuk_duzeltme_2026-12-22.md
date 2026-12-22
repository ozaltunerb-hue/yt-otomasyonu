# DeepMyster · 22 Aralık büyük düzeltme raporu

Tarih: 22 Ara 2026. Gerçek GPT/Kie denemesi yapılmadı; yalnız birim testleri. Notion yalnız okundu.

## Özet

- 🔥 Ateş hortumu: huni cümlesi Yunanistan hit'inden birebir geri geldi, "ormandan çıkar" çelişkisi ve kötü şekil yasakları (mushroom, smoke column, straight plume) çıktı. Zayıf M2/F1 pasif, ağaç ve kamyonet anları eklendi. Re-roll artık farklı orta/final veriyor.
- Hortum ve ateş hortumunda göz hizası kamera yok. G1 (benzinlik) ve G4 (araba ön cam) bütün modlarda pasif; Hat 2'nin araba ön cam kamerası da pasif (Bahadır onayı). Bu kameralarla kayıtlı Onay'lar yeniden gönderilemiyor.
- Açılışlar "zaten var olan durum": ani sel, köprü, falez, yer yarılması talimattaki cümleyle başlıyor.
- Ani selde araç coğrafyaya göre, son 2 üretimde tekrar etmiyor, Onay'da renk ve tür var.
- Köprü M1/M2 pasif, mavna + tabliye ortaları eklendi. Falez M2+F2 yasak, K1 "canyon wall" nötr.
- Yer yarılması: yarık birkaç araba genişliğinde, dev çukur yok. Seattle açıklaması aşağıda.
- Kül v11: odak binası coğrafyaya göre (Washington su kulesi, Napoli kubbeli kilise, Hawaii şeker fabrikası bacası).
- ⭐ Hit kopyası (dolu): 19 Ara Dallas hit'i HAT 1'de birebir; Dallas, Calgary, Chicago, Oklahoma City. Menü: 🆕 Hat 2 içinde.
- Madde 13: yavaşlatan/tekrar eden beat kalmadı (Hat 2'de "keeps tearing roofs apart" değişti). 13.4 cümlesi Bahadır kararıyla kısa hâliyle ve yalnız kayıpsız 5 modda.

## Değişen dosyalar

| Dosya | Değişiklik |
|---|---|
| core/hat1.py | `_apply_22ara`: ateş hortumu (Madde 1), ani sel açılış + araç (4a, 5), kül odak binası (8); ⭐ dolu hit kopyası modu (10); re-roll beat hafızası (1.8); `beat_text_of` ({place}), `vehicle_line` (5.2); 13.4 stil eki sarmalayıcısı |
| core/kamera_simge.py | 22 Ara bölümü: hortum/ateş hortumunda göz hizası yok (2), G1/G4 her yerde pasif (3), `eye_pasif`; köprünün yeni açılışı göz hizası kamerada (G2 dükkân vitrini) "right below the camera" yerine "along the riverside street" |
| core/kayitli.py | `pasif_kamera`: G1/G4 kayıtlı Onay gönderilmez, listede ⛔ (3.2) |
| core/acilis_kapisi.py | 4.2 uyarı (`opening_warnings`, `opening_kind`), talimattaki iki birebir durum açılışı (köprü, falez) temas kuralından muaf (genel "already" muafiyeti yok, eski temassız açılışlar yine takılır), 13.4 sabitleri |
| core/yeni_kategoriler.py | `_apply_22ara`: köprü açılış + beatler (4b, 6), falez açılış + yasak çift + K1 (4c, 9); 13.4 sarmalayıcısı |
| core/yy_v9.py | 22 Ara: yeni açılış (4d), yarık genişliği (7.1), Setting cümlesi, birebir istisnalar; 13.4 sarmalayıcısı |
| core/hat2.py | K3 araba ön cam pasif (3), ortalardaki tekrar eden ifade (13.3); 13.4 sarmalayıcısı |
| core/baraj_v5.py, core/ates_tahliye.py, core/hit_prompts.py | 13.4 sarmalayıcısı (bu modlar sığmadığı için cümle eklenmiyor, kod hazır) |
| bot.py | 🆕 Hat 2 menüsüne "⭐ Hit kopyası (dolu) · HAT 1" düğmesi |
| main.py | Onay'da 4.2 açılış uyarısı satırı |
| tests/test_buyuk_duzeltme_22ara.py | yeni, 33 test (SON listesinin hepsi + ekler) |
| 14 eski test dosyası | eski davranışı kilitleyen beklentiler 22 Ara davranışına güncellendi, her biri "22 Ara" yorumlu (ayrıntı "Testler" bölümünde) |

## Madde 1: ateş hortumu

### 1.1 Notion'daki üç prompt (salt okunur)

| Kayıt | Notion | Not |
|---|---|---|
| 6 Kas hiti | 40ed048d-625e-81db-a114-c29e14ecd258 (4 Kas 21:13 UTC) | ilk hit, "a residential area" |
| 28 Kas Yunanistan (HAT 1 tabanı) | 424d048d-625e-8148-9f2a-ff2c5846e29c (26 Kas 10:15 UTC, 508.005) | `HIT_ATES` ile birebir aynı |
| 17 Ara sabahı Atina (Akropolis, K2) | 438d048d-625e-8159-bf29-e74fc02c4e4a (16 Ara 23:15 UTC) | huni cümleleri Yunanistan'la aynı + mod ekinde "never a smoke column" |
| Kötü sonuçlar (karşılaştırma için) | 439d048d-625e-8184 (17 Ara, G1/S3), 43bd048d-625e-8191 (19 Ara, G4/S2), 43bd048d-625e-81b3 (19 Ara, K1/S1) | 17 Ara gece eklenen açılış + şekil yasakları |

### 1.2 Huni cümleleri karşılaştırması

| Cümle | 6 Kas hiti | Yunanistan (taban) | Atina 17 Ara | 22 Ara öncesi (bugünkü) | 22 Ara sonrası |
|---|---|---|---|---|---|
| Huni tarifi | "A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a residential area, its wide base engulfing the houses." | aynı, "...into a residential area of Greece..." | aynı, Atina coğrafyası | önüne "In the very first frame the fire tornado is already moving down the {place} toward the camera, only one block away, its base tearing through parked cars and shop awnings." eklenmiş, sonra hit cümlesi aynen ("tears out of a burning forest into {sahne}"): huni hem caddede hem ormandan çıkıyor (çelişki) | "In the very first frame a colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, is already one block from the camera on {sahne}, its wide base engulfing the houses." (huni kelimeleri birebir; ormandan çıkış yok) |
| Kadraj | "the tornado filling half the frame, top never cut off" | aynı | aynı | aynı | aynı |
| Stil | "A rotating funnel of flame with orbiting debris, never a straight plume or explosion." | aynı | aynı | aynı | "A rotating funnel of flame with orbiting debris." (1.4: yasak şekil ifadesi çıktı) |
| Mod eki 1 | yok | yok | "The fire tornado is a visibly rotating funnel of bright flame, never a smoke column." | aynı | silindi (1.3 yeni yazılmış huni cümlesi + 1.4) |
| Mod eki 2 | yok | yok | yok | "The funnel's top merges into the dark smoke cloud, never a mushroom-shaped cap." | silindi |
| Notion 17 Ara 01:00 kaydında | | | | "No mushroom clouds." | yok |

Not: 1.3 "Yunanistan'dan birebir" ile 1.4 "never a straight plume or explosion yasak" çatıştı (bu ifade hit'te de vardı); 1.4 açıkça saydığı için ifade çıktı, cümlenin geri kalanı birebir. Açılıştaki "A colossal" büyük harfi, ilk kare cümlesinin içine girdiği için küçük harf oldu.

### 1.6 ve 1.7

- S1 bulvar / S2 meydan / S3 kavşak yalnız mekân tarifi (`{geo}` yuvası), hareket fiili yok (test).
- PASİF: M2 "The funnel rips a roof off.", F1 "Debris flies past the camera."
- AKTİF: M1 araba fırlar, M3 direk, F2 otobüs devrilir; EKLENDİ: M4 "A burning tree is torn out and thrown into the street.", F3 "The funnel lifts a pickup truck and hurls it across the {place}." (S1'de "boulevard", S2 "square", S3 "intersection").
- M1+F3 yasak çift (iki araç fırlatma arka arkaya). Aktif çiftler: M1F2, M3F2, M3F3, M4F2, M4F3.

### 1.8 Sığma ve re-roll

- Ateş hortumu promptu artık 168-196 kelime: bütün çiftler bütün coğrafya × sahne × kamera birleşimlerinde sığıyor (300 birleşim, test). Beat değiştirmeye gerek kalmadı.
- Re-roll: son ✋ Onay'ın beat'i (iptal edilip Notion geçmişine sayılmamış olsa bile) iki ve daha fazla seçenek varken yeniden seçilmez (`_LAST_ONAY_BEAT`, `reroll_beats`). Bütün Hat 1 modlarında geçerli; test ateş hortumu, kül, ani sel, hortum.

## Madde 2: hortum ve ateş hortumu kamera listesi

| Mod | Önce | Sonra (menüde de yalnız bunlar) |
|---|---|---|
| 🔥 Ateş hortumu (hat1:ates) | K1 Hit kamerası, K2 Karşı köşe, K4 Balkon, K5 Köşe çatı, G1 Benzinlik, G2 Dükkân, G4 Araba içi | K1 Hit kamerası, K2 Karşı köşe, K4 Balkon, K5 Köşe çatı |
| 🌪️ Hortum, karaya vurur (hat1:hortum) | K1, K2, K4, K5, G2 Dükkân, G5 Bina girişi | K1 Hit kamerası, K2 Karşı köşe, K4 Balkon, K5 Köşe çatı |
| 🌪️ Hortum, cadde (hat1:cadde) | K1, K2, K4, K5, G2, G5 | K1 Hit kamerası, K2 Karşı köşe, K4 Balkon, K5 Köşe çatı |

Not: Hortum kategorisinde başka aktif mod yok (kasırga ve eski hortum modları pasif).

## Madde 3: G1 / G4

- `EYE_MODES` listelerinden G1 ve G4 çıktı (metinleri `EYE_CAMERAS`'ta duruyor, eski kayıtlar okunabilsin). Etkilenen modlar: ateş hortumu, ani sel (G1), heyelan (G1), köprü (G1), falez (G4), yer yarılması (G1, G4), mahalle ve helikopter tahliyesi (G4).
- Hat 2 dolunun K3 kamerası ("driver's seat of a parked car through its windshield") G4 ile aynı açı: Bahadır onayıyla pasif. Hat 2'de K1 arka kapı ve K2 dükkân saçağı kaldı.
- 3.2: `/kayitli` kaydının kamerası G1/G4 ise (ya da prompt bu kameraların cümlesini içeriyorsa) üretim kurulmuyor, Kie öncesi denetim de reddediyor; listede ⛔ işareti.

## Madde 4: açılışlar

### 4.1 Yeni ilk cümleler (talimattan birebir)

- 🌊 Ani sel HAT 1: "In the very first frame the street is already flooded waist-high, ..." Su davranışı aynen ("Water rises past the car windows", ikinci dalga, finaller). Eski ikinci cümle "Six people immediately flee from the overpowering surge." çıktı: yeni cümle altı kişiyi zaten söylüyor, ikisi birlikte on iki kişi ve öznesiz "surge" olurdu.
- 🌉 Köprü: "In the very first frame the river is already over its banks, ..." Eski insan cümlesi aynı gerekçeyle çıktı. Dolu sahne kapısı kara sahnesinde araç istiyor, yeni cümlede araç yok: tek kısa durum cümlesi eklendi: "Cars parked along the street are already half under water." (eski açılıştaki "and its parked cars" aynı işi görüyordu).
- 🪨 Falez: ilk cümle "In the very first frame a huge slab of the cliff is already breaking away and falling toward the water." Eski ilk cümledeki ", a solid mass of rock, dust pouring from the crack" kısmı da çıktı (ilk cümle bütünüyle talimatın cümlesi). Tekne cümlesi aynen.
- 🌍 Yer yarılması: "In the very first frame the avenue is already split by a long fissure running down the middle of the street, ..." Eski trafik cümlesi ve "eight people" cümlesi çıktı (yeni cümlede "stopped traffic and drivers fleeing", "six people"). Şehir ve simge açılıştan stil ekinin sonuna "Setting: an avenue in {şehir}, lined with {karakter}." olarak geçti. Düzen ekseni (kavşak/bulvar/meydan) metinde artık yok, anahtar geçmiş için duruyor. "a car already tipping" yasak fiil kapısının, "never a giant crater" yasak kelime kapısının yalnız bu birebir ifadeler için istisnası (başka yerde geçerse hata aynen, test).
- 🆕 Yeni / Hat 2 temas kuralı (16 Ara) "already" durum açılışında aranmıyor.

### 4.2 Uyarı

Onay mesajında yeni satır: ilk cümlede surges into, slams into, crashes into, rises, approaches, begins, forms, breaks off, splits open, opens up, emerges fiillerinden biri "already" olmadan geçerse "⚠️ Açılış uyarısı (madde 4.2)". Kapı değil, üretimi durdurmaz. Bugün uyarı verenler: orman HAT 1 (slams into, Madde 12 gereği değişmedi), kül v11 (slams into), volkan bombası (slam into).

### 4.3 Bütün aktif modların açılışları

| Mod | Tür | 4.2 uyarı | İlk cümle (örnek) |
|---|---|---|---|
| hat1:ates | durum | - | In the very first frame a colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, is already one block from the camera on a wide boulevard at the edge of Los Angeles, the Griffith Observatory close and large right behind, its wide base engulfing the houses. (+14 coğrafya/sahne varyantı) |
| hat1:orman | çarpma | slams into | A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, igniting roofs and trees. |
| hat1:kul | çarpma | slams into | A pyroclastic cloud races down the volcano’s flank and slams into the far side of the wide town square with an old sugar mill chimney of a Big Island town of plantation houses below Kīlauea, pickup trucks and a tour bus parked along the roadside, with an open stretch of road between the camera and the first houses. (+2 coğrafya/sahne varyantı) |
| hat1:sel | durum | - | In the very first frame the street is already flooded waist-high, brown muddy water rushing between the parked cars toward the camera, and six people are sprinting through it toward the camera. |
| hat1:hortum | çarpma | - | The tornado makes landfall and crosses the seafront road in a wall of spray and debris. |
| hat1:cadde | çarpma | - | A violent tornado sweeps down a palm-lined coastal avenue of Lisbon, tiled buildings and yellow trams, the 25 de Abril Bridge behind, hurling signs, branches and debris along the road. (+2 coğrafya/sahne varyantı) |
| hat1:heyelan | çarpma | - | A massive brown torrent bursts through the drenched Los Angeles hills of stucco houses with red tile roofs below the Griffith Observatory, instantly transforming the main street into a churning river. (+1 coğrafya/sahne varyantı) |
| hat1:dalga | durum | - | In the very first frame a colossal tidal wave is already crashing over the roofs of the row of brick shops and diners across the street in a New York harbor street with the Statue of Liberty right behind and pouring into the street. (+5 coğrafya/sahne varyantı) |
| hat1:bomba | çarpma | slam into | Dark volcanic rocks glowing at their cracks rain down, with no light trails behind them, and slam into a village street in a town of plantation houses below Kīlauea on Hawaii's Big Island, punching through roofs and igniting cars; the nearest rocks slam into the street right below the terrace. (+6 coğrafya/sahne varyantı) |
| hat1:meteor | çarpma | - | In the very first frame a blazing meteor strikes the sea just off the coast, a huge column of water bursting into the sky. |
| hat1:dolu | durum | - | In the very first frame giant hailstones are already smashing into the parked cars of a downtown street in Dallas under a deep green-tinted supercell sky. (+3 coğrafya/sahne varyantı) |
| yeni:nehir_kopru | durum | - | In the very first frame the river is already over its banks, brown floodwater foaming against the bridge piers and pouring across the riverside street, six people sprinting at full speed right below the camera. |
| yeni:falez | durum | - | In the very first frame a huge slab of the cliff is already breaking away and falling toward the water. |
| yer_yarilmasi | durum | - | In the very first frame the avenue is already split by a long fissure running down the middle of the street, asphalt slabs tilting, a car already tipping nose-first into the crack, stopped traffic and drivers fleeing, six people sprinting toward the camera. |
| baraj | çarpma | - | Behind a Los Angeles hillside neighborhood below the Griffith Observatory, a towering concrete dam fills the upper half of the frame; from the very first frame a section of its wall bursts open and a wall of muddy brown floodwater pours out, while six people run down the street below past cars parked along the roadside. |
| ates_tahliye:mahalle | çarpma | - | From the first frame the houses right across the street are burning as a wall of flames comes out of the forest behind them; a red fire engine stands in front and four firefighters spray the flames with hoses from the ground while twelve residents flee down the street, parents carrying children. |
| ates_tahliye:heli | çarpma | - | From the first frame the houses right across the street are burning; a red fire engine stands in front and four firefighters spray them with hoses. |
| dalga24 | durum | - | In the very first frame a colossal tidal wave is already crashing over the roofs of the row of seafront shops and houses across the street in the Lisbon riverfront of tiled houses and trams, the 25 de Abril Bridge behind, wide seafront road and pouring into the street. (+11 coğrafya/sahne varyantı) |
| hat2:dolu_supercell | çarpma | - | In the very first frame the windshield of the car right in front of the camera shatters under giant hailstones beneath a deep green supercell sky, while a dark rotating funnel reaches down from the green cloud to the ground beyond the street, tearing roofs apart. |

Not: "çarpma" otomatik işaret ("already" yok). Mahalle ve helikopter tahliyesi "From the first frame the houses ... are burning" fiilen süren durum anlatıyor; hortum HAT 1 ("makes landfall"), cadde ("sweeps down"), heyelan ("bursts through"), meteor ("strikes"), baraj ("bursts open"), Hat 2 dolu ("shatters") çarpma anı. Bunlar talimatta 4.1 listesinde olmadığı için değiştirilmedi; ileride aynı "already" yapısına çevrilebilir.

## Madde 5: ani sel aracı

| Coğrafya | Araç havuzu |
|---|---|
| New York (S4) | yellow taxi van, white box truck |
| Londra (S16) | white delivery van |
| Köln (S14), Hamburg (S15) | white parcel van |
| Toronto (S13) | red pickup truck |
| Chicago, Seattle, Dallas, Rio | white box truck, silver minibus, red pickup truck |

Hareket aynen: "The {araç} is lifted, spins around and slams into the parked cars along the street." Araç ekseni son 2 üretimde tekrar etmez (havuz tek araçsa o gelir). Onay: "Araç: white delivery van (renk: beyaz, tür: teslimat minibüsü; son 2 üretimde tekrar etmez)". Sığma (1.8 kuralı): yeni açılış +5 kelime getirince New York + K2'de bazı birleşimler 231 kelimeye çıktı; beat'e dokunulmadı, K2 kamera cümlesindeki tekrar ("of the street") çıktı. 270 birleşimin hepsi sığıyor (en uzun 228).

## Madde 6: köprü

- PASİF: M2 "The river spills into the riverside street and the parked cars start to float away with the current." (yavaşlatan), M1 "A huge floating tree trunk smashes the bridge railing ..." (zayıf).
- EKLENDİ (birebir): M4 "A loose river barge, torn from its moorings, slams sideways into a bridge pier and the whole span shudders.", M5 "The floodwater rises over the bridge deck, sweeping cars along the bridge."
- F1 aynen. Aktif ortalar M3 (ev temeli), M4, M5. 144 birleşimin hepsi sığıyor (en uzun 228).

## Madde 7: yer yarılması

- 7.1: stil ekine "the fissure stays a few car-widths wide, never a giant crater" ("The ground keeps shaking and the fissure keeps widening, never a calm moment;" cümlesinin devamı).
- 7.2: O_COKUS göz hizası kameralarla zaten seçilmiyordu (17 Ara toplu, `EYE_MID_EXCLUDE`); test eklendi. G1/G4 pasif olduğu için göz hizasında yalnız G2 kaldı.

### 7.3 Seattle Onay'ı neden kapıdan geçti, video neden 0. saniyede sakin başladı

Kayıt: Notion 43ad048d-625e-81eb-a161-dba906861e3b (18 Ara 01:02 UTC, K1|S1|O_COKUS|F2, 18 Ara paylaşımı, geçme %52,3).

- Açılış yaklaşık 30 kelimelik sakin bir kuruluş sahnesiyle başlıyordu: "An intersection in Seattle, lined with high-rise offices beside the Space Needle, with cars and taxis stopped at the lights and drivers jumping out to run:". Yarık ancak iki noktadan sonra geliyordu ve süreç fiilleriyle anlatılıyordu: "a wide, jagged earthquake fissure cuts across the street ... as it keeps widening". Seedance bu yapıda önce sakin kavşağı kuruyor, yarığı sonra açıyor.
- 1 Ara (2) sığma düzeltmesinde açılıştaki "From the very first frame ... is breaking apart" ifadesi kelime bütçesi için çıkarılmıştı; o günden beri ilk kare ifadesi yarığa bağlı değildi.
- Kapı nasıl değerlendiriyordu: açılış kapısı (core/acilis_kapisi.py) ve dolu sahne kapısının (c) bölümü yalnız bir kara liste arıyor: rise, build, approach, form, begin, start, gather, slowly gibi kurulum kökleri. "cuts across", "keeps widening", "stopped at the lights" bu listede yok; kapı "already" ya da "ilk karede zaten var olan durum" şartı aramıyordu. Bu yüzden geçti.
- Düzeltme: açılış artık talimattaki durum cümlesi (ilk kelimeden itibaren yarık zaten var, araba zaten devriliyor). 4.2 uyarısı bütün modlarda "already" yoksa çarpma fiillerini Onay'da gösteriyor; yer yarılması denetimi yeni açılış cümlesini birebir arıyor.

## Madde 8: kül v11 odak binası

| Coğrafya | Meydan | Final |
|---|---|---|
| Hawaii (V1) | an old sugar mill chimney | The cloud swallows the sugar mill chimney |
| Napoli (V7) | a domed church | The cloud swallows the church dome |
| Washington (V8) | a lumber mill with a tall water tower | The cloud swallows the water tower |
| pasif coğrafyalar | Alaska cannery smokestack, Antigua sarı barok kilise, Ekvador kerpiç şapel, Sicilya çan kulesi | |

Sığma (1.8 kuralı): Washington'da odak binası +4 kelime getirince yüksek kameraların hiçbiri sığmıyordu (231-235). Beat'e dokunulmadı; yalnız coğrafya cümlesi kısaldı: "a fir-lined Washington town below Mount St. Helens" → "a fir-lined town below Mount St. Helens", "pickup trucks and a yellow school bus" → "pickup trucks and a school bus". Hawaii (+1 kelime) ve Washington K5'te yine 233 oldu: kül'ün K5 kamera cümlesindeki tekrarlar çıktı ("flat", "right", "erupting"; volkanın her an kadrajda olduğu stil ekinde aynen). Sonuç: 22 Ara öncesi gibi 15 birleşimin hepsi sığıyor (en uzun 230).

## Madde 9: falez

- M2+F2 yasak çift (iskelet yok, `story` hata verir, 20 rastgele üretimde gelmez: test). Aktif çiftler M1F1, M1F2, M2F1.
- 9.2: K1 "high vantage looking at the canyon wall and the boats" → "looking at the cliff face and the boats" (Lake Powell göl kanyonunda da doğru).

## Madde 10: ⭐ Hit kopyası (dolu)

- Kaynak: 16 Ara 16:07 UTC Hat 2 dolu üretimi, Notion 438d048d-625e-8183-bf58-eafaf581306c, 19 Ara paylaşımı (43.832 izlenme, paylaşım %4,9, geçme %23,4). Kie prompt'u `HIT_DOLU` olarak birebir; Dallas promptu hit'le bayt bayt aynı (test).
- Değişen yalnız "in {şehir}" ve Setting cümlesi. Hit tam 230 kelime: simge tarifleri Dallas'ınki kadar kısa tutuldu.

| Kod | Şehir | Setting |
|---|---|---|
| D1 | Dallas (hit) | a downtown Dallas street, Reunion Tower — a tall concrete tower topped by a lattice ball — ... (230 kelime) |
| D2 | Calgary | a downtown Calgary street, Calgary Tower — a slim concrete tower topped by a round deck — ... (230) |
| D3 | Chicago | a downtown Chicago street, Willis Tower — a very tall black stepped skyscraper with two antennas — ... (230) |
| D4 | Oklahoma City | a downtown Oklahoma City street, Devon Tower — a slim, very tall glass skyscraper — ... (229) |

- Kamera hit'teki gibi (arabanın açık arka kapısı, göğüs hizası, sabit): talimat gereği yüksek kamera kuralının istisnası, kamera menüsü tek seçenek (K1). Açılıştaki "dolu zaten yağıyor, kasa buz dolu" cümleleri birebir.
- Menü: 🆕 Hat 2 → "⭐ Hit kopyası (dolu) · HAT 1" → coğrafya → kamera → ✅ Üret. Domain hat2_disasters, Notion Olay "Dolu · yeşil supercell (Hit kopyası)".

## Madde 11: kamera envanteri (kod değişikliği yok, 22 Ara sonrası aktif hâl)

| Mod | Kod | Kamera adı | Grup | Metin (ilk 90 karakter) |
|---|---|---|---|---|
| hat1:ates | K1 | Hit kamerası | ⬆️ Yüksek | on a rooftop terrace above the street |
| hat1:ates | K2 | Karşı köşe | ⬆️ Yüksek | on the opposite corner's rooftop terrace |
| hat1:ates | K4 | Balkon | ⬆️ Yüksek | on a third-floor balcony across the street |
| hat1:ates | K5 | Köşe çatı | ⬆️ Yüksek | on the flat rooftop right beside it |
| hat1:orman | K1 | Hit kamerası | ⬆️ Yüksek | on a balcony of a hillside house in a Los Angeles neighborhood among dry brush, the Griffi |
| hat1:orman | K2 | Karşı köşe | ⬆️ Yüksek | on a balcony of a house on the opposite corner of the street in a Los Angeles neighborhood |
| hat1:orman | K4 | Balkon | ⬆️ Yüksek | on a third-floor balcony in a Los Angeles neighborhood among dry brush, the Griffith Obser |
| hat1:orman | K5 | Köşe çatı | ⬆️ Yüksek | on the flat rooftop of the corner building in a Los Angeles neighborhood among dry brush,  |
| hat1:orman | G3 | Otobüs durağı | 👁 Göz hizası | Filmed from inside a glass bus shelter on the sidewalk, at chest height, looking along the |
| hat1:orman | G5 | Bina girişi | 👁 Göz hizası | Filmed from a building's front doorway under its awning, at chest height, looking out at t |
| hat1:kul | K1 | Hit kamerası | ⬆️ Yüksek | at a hillside road bend above the town, high vantage looking across the rooftops toward th |
| hat1:kul | K2 | Karşı köşe | ⬆️ Yüksek | on the rooftop terrace of a house on the opposite corner, high vantage looking diagonally  |
| hat1:kul | K4 | Balkon | ⬆️ Yüksek | on a third-floor terrace directly across the village street from the action, looking sligh |
| hat1:kul | K5 | Köşe çatı | ⬆️ Yüksek | on the rooftop terrace of the corner building beside the action, looking diagonally along  |
| hat1:kul | G2 | Dükkân vitrini | 👁 Göz hizası | Filmed from inside a shop, through its front window, at chest height, looking across the s |
| hat1:sel | K1 | Hit kamerası | ⬆️ Yüksek | on a flat rooftop above a dense downtown street |
| hat1:sel | K2 | Karşı köşe | ⬆️ Yüksek | on the flat rooftop of the building on the opposite corner, at the same height, looking di |
| hat1:sel | K4 | Balkon | ⬆️ Yüksek | on a third-floor balcony directly across the street from the action, looking slightly down |
| hat1:sel | K5 | Köşe çatı | ⬆️ Yüksek | on the flat rooftop of the corner building right beside the action, looking diagonally alo |
| hat1:sel | G2 | Dükkân vitrini | 👁 Göz hizası | Filmed from inside a shop, through its front window, at chest height, looking across the s |
| hat1:hortum | K1 | Hit kamerası | ⬆️ Yüksek | through an open upper-floor window across from a residential coastal street |
| hat1:hortum | K2 | Karşı köşe | ⬆️ Yüksek | through an open upper-floor window of the building on the opposite corner, at the same hei |
| hat1:hortum | K4 | Balkon | ⬆️ Yüksek | through an open third-floor window directly across the street from the action, looking sli |
| hat1:hortum | K5 | Köşe çatı | ⬆️ Yüksek | through an open top-floor window of the corner building right beside the action, looking d |
| hat1:cadde | K1 | Hit kamerası | ⬆️ Yüksek | on a high balcony across the street, overlooking the avenue |
| hat1:cadde | K2 | Karşı köşe | ⬆️ Yüksek | on a high balcony of the building on the opposite corner, at the same height, looking diag |
| hat1:cadde | K4 | Balkon | ⬆️ Yüksek | on a third-floor balcony directly across the street from the action, looking slightly down |
| hat1:cadde | K5 | Köşe çatı | ⬆️ Yüksek | on the flat rooftop of the corner building right beside the action, looking diagonally alo |
| hat1:heyelan | K1 | Hit kamerası | ⬆️ Yüksek | on the high steps at the edge of the village square |
| hat1:heyelan | K2 | Karşı köşe | ⬆️ Yüksek | on the balcony of a house on the opposite corner of the village square, at the same height |
| hat1:heyelan | K4 | Balkon | ⬆️ Yüksek | on a third-floor balcony directly across the main street from the action, looking slightly |
| hat1:heyelan | K5 | Köşe çatı | ⬆️ Yüksek | on the flat rooftop of the corner house right beside the action, looking diagonally along  |
| hat1:heyelan | G2 | Dükkân vitrini | 👁 Göz hizası | Filmed from inside a shop, through its front window, at chest height, looking across the s |
| hat1:dalga | K1 | Hit kamerası | ⬆️ Yüksek | a high balcony of a seafront building looking along the street, the balcony railing visibl |
| hat1:dalga | K2 | Karşı köşe | ⬆️ Yüksek | a high balcony on the opposite corner, looking diagonally along the street, the balcony ra |
| hat1:dalga | K4 | Balkon | ⬆️ Yüksek | a third-floor balcony directly across the street from the action, looking slightly down, t |
| hat1:dalga | K5 | Köşe çatı | ⬆️ Yüksek | the flat rooftop of the corner building right beside the action, looking diagonally along  |
| hat1:dalga | G6 | Yamaç yolundaki araba | 👁 Göz hizası | Filmed from the driver's seat of a car parked on a hillside road above the shore, through  |
| hat1:dalga | G7 | Tepe kafesi | 👁 Göz hizası | Filmed from inside a café on the hill above the shore, through its front window, at chest  |
| hat1:bomba | K1 | Hit kamerası | ⬆️ Yüksek | on a rooftop terrace across the street, facing the erupting volcano |
| hat1:bomba | K2 | Karşı köşe | ⬆️ Yüksek | on the rooftop terrace of the building on the opposite corner, facing the erupting volcano |
| hat1:bomba | K4 | Balkon | ⬆️ Yüksek | on a third-floor balcony directly across the street from the action, facing the erupting v |
| hat1:bomba | K5 | Köşe çatı | ⬆️ Yüksek | on the flat rooftop of the corner building right beside the action, facing the erupting vo |
| hat1:bomba | G2 | Dükkân vitrini | 👁 Göz hizası | Filmed from inside a shop, through its front window, at chest height, looking across the s |
| hat1:bomba | G5 | Bina girişi | 👁 Göz hizası | Filmed from a building's front doorway under its awning, at chest height, looking out at t |
| hat1:meteor | K1 | Hit kamerası | ⬆️ Yüksek | the high terrace of a seafront villa, looking out over the promenade and the open sea |
| hat1:meteor | K2 | Karşı köşe | ⬆️ Yüksek | the high terrace of the neighboring seafront building, looking diagonally over the promena |
| hat1:meteor | K4 | Balkon | ⬆️ Yüksek | a third-floor balcony right above the coastal road, looking out over the promenade and the |
| hat1:meteor | K5 | Köşe çatı | ⬆️ Yüksek | the rooftop of the corner building on the promenade, looking diagonally along the coast |
| hat1:meteor | G6 | Yamaç yolundaki araba | 👁 Göz hizası | Filmed from the driver's seat of a car parked on a hillside road above the shore, through  |
| hat1:meteor | G7 | Tepe kafesi | 👁 Göz hizası | Filmed from inside a café on the hill above the shore, through its front window, at chest  |
| hat1:dolu | K1 | Hit kamerası | ⬆️ Yüksek | from the open rear door of a car parked right behind the pickup, at chest height, steady |
| yeni:nehir_kopru | K1 | Nehir kenarı üst kat | ⬆️ Yüksek | Handheld footage filmed from the upper floor of a riverside building, high vantage looking |
| yeni:nehir_kopru | K4 | Karşı kıyı | ⬆️ Yüksek | Handheld footage filmed from the top floor of a building on the opposite bank, same height |
| yeni:nehir_kopru | K5 | Köprü yanı çatı | ⬆️ Yüksek | Handheld footage filmed from the flat rooftop of the riverside building right beside the b |
| yeni:nehir_kopru | G2 | Dükkân vitrini | 👁 Göz hizası | Filmed from inside a shop, through its front window, at chest height, looking across the s |
| yeni:falez | K1 | Karşı falez | ⬆️ Yüksek | Handheld footage filmed from a viewpoint on the opposite cliff top, high vantage looking a |
| yeni:falez | K2 | Tekne üst güverte | ⬆️ Yüksek | Handheld footage filmed from the upper deck of a large tour boat anchored further out, hig |
| yeni:falez | K4 | Dilim yanı falez | ⬆️ Yüksek | Handheld footage filmed from a lookout on the cliff top right beside the slab, looking dow |
| yer_yarilmasi | K1 | Köşe çatı (sağa) | ⬆️ Yüksek | on the rooftop terrace of a corner building diagonally across the street, facing right |
| yer_yarilmasi | K2 | Köşe çatı (sola) | ⬆️ Yüksek | on the rooftop terrace of a corner building diagonally across the street, facing left |
| yer_yarilmasi | K4 | Yarık yanı çatı | ⬆️ Yüksek | on the rooftop terrace right beside the fissure, looking along the street, normal lens; |
| yer_yarilmasi | G2 | Dükkân vitrini | 👁 Göz hizası | Filmed from inside a shop, through its front window, at chest height, looking across the s |
| baraj | K1 | Hit kamerası | ⬆️ Yüksek | the rooftop terrace of a house in the town, high vantage looking toward the dam |
| baraj | K3 | Geniş (pasif) | ⬆️ Yüksek | the top floor of a building beside the river at the edge of town, looking up the valley to |
| baraj | K4 | Balkon | ⬆️ Yüksek | the top floor of a house on the opposite corner of the street, at the same height, looking |
| baraj | G6 | Yamaç yolundaki araba | 👁 Göz hizası | Filmed from the driver's seat of a car parked on a hillside road above the valley town, th |
| baraj | G7 | Tepe kafesi | 👁 Göz hizası | Filmed from inside a café on the hill above the valley town, through its front window, at  |
| ates_tahliye:mahalle | K1 | Hit kamerası | ⬆️ Yüksek | Handheld footage filmed from a high balcony right across the street, high vantage facing t |
| ates_tahliye:mahalle | K2 | Karşı köşe | ⬆️ Yüksek | Handheld footage filmed from a rooftop terrace right across the street, high vantage facin |
| ates_tahliye:mahalle | K3 | Geniş (pasif) | ⬆️ Yüksek | Handheld footage filmed from an upstairs window right across the street, high vantage faci |
| ates_tahliye:mahalle | K4 | Balkon | ⬆️ Yüksek | Handheld footage filmed from an upper floor on the opposite corner, same height, looking d |
| ates_tahliye:mahalle | G5 | Bina girişi | 👁 Göz hizası | Filmed from a building's front doorway under its awning, at chest height, looking out at t |
| ates_tahliye:heli | K1 | Hit kamerası | ⬆️ Yüksek | Handheld footage filmed from a high balcony right across the street, high vantage facing t |
| ates_tahliye:heli | K2 | Karşı köşe | ⬆️ Yüksek | Handheld footage filmed from a rooftop terrace right across the street, high vantage facin |
| ates_tahliye:heli | K3 | Geniş (pasif) | ⬆️ Yüksek | Handheld footage filmed from an upstairs window right across the street, high vantage faci |
| ates_tahliye:heli | K4 | Balkon | ⬆️ Yüksek | Handheld footage filmed from an upper floor on the opposite corner, same height, looking d |
| ates_tahliye:heli | G5 | Bina girişi | 👁 Göz hizası | Filmed from a building's front doorway under its awning, at chest height, looking out at t |
| dalga24 | K1 | Hit kamerası | ⬆️ Yüksek | a high balcony of a seafront building looking along the street, the balcony railing visibl |
| dalga24 | K2 | Karşı köşe | ⬆️ Yüksek | a rooftop terrace on the opposite corner, same height, looking diagonally along the seafro |
| dalga24 | K3 | Geniş (pasif) | ⬆️ Yüksek | a high rooftop on a street running down to the sea, looking straight down the street towar |
| dalga24 | G6 | Yamaç yolundaki araba | 👁 Göz hizası | Filmed from the driver's seat of a car parked on a hillside road above the shore, through  |
| dalga24 | G7 | Tepe kafesi | 👁 Göz hizası | Filmed from inside a café on the hill above the shore, through its front window, at chest  |
| hat2:dolu_supercell | K1 | Arka kapı (göğüs hizası) | göğüs hizası (Hat 2) | Filmed from the open rear door of a car parked right behind the pickup, at chest height, s |
| hat2:dolu_supercell | K2 | Dükkân saçağı | göğüs hizası (Hat 2) | Filmed from under the awning of a shop doorway on the sidewalk, at chest height, steady, l |

## Madde 12: dokunulmayanlar

- ☄️ Meteor: değişiklik yok (13.4 cümlesi de yok).
- 🌊 Dev dalga HAT 1 ve 🔥 Orman HAT 1: metin değişmedi. Madde 13 otomatik kontrolü: orman açılışı 4.2 uyarısı veriyor ("slams into"), dev dalga açılışı "already" durumunda; ikisinde de orta/finalde yavaşlatan ifade yok.
- 🌪️ Hortum HAT 1: hikâye aynen; yalnız Madde 2 kamera temizliği (G2/G5 çıktı) ve 13.4 kısa cümlesi (stil eki, kayıpsız).

## Madde 13

### 13.1-13.3 tarama

Bütün aktif modlarda (19 görünüm) 4-9s ve 9-15s bölümleri ile aktif orta/final beatleri tarandı: "starts to", "begins to", "slowly", "gradually", "keeps ...ing", "continues".

### 13.5 Pasife alınan / yerine konan beatler

| Mod | Pasif | Yerine | Gerekçe |
|---|---|---|---|
| 🔥 Ateş hortumu | M2 "The funnel rips a roof off.", F1 "Debris flies past the camera." | M4 ağaç sökülüp caddeye fırlar, F3 kamyonet bulvarın öbür yanına fırlar | 1.7 zayıf an |
| 🌉 Köprü | M2 "... the parked cars start to float away ..." | M5 "The floodwater rises over the bridge deck, sweeping cars along the bridge." | 13.3 yavaşlatan ("start to") + Madde 6 |
| 🌉 Köprü | M1 gövde korkuluğu kırar | M4 mavna köprü ayağına çarpar, köprü sarsılır | Madde 6 zayıf an |
| 🆕 Hat 2 dolu | üç ortanın sonundaki "behind, the funnel keeps tearing roofs apart" (açılıştaki "tearing roofs apart" tekrarı) | "behind, the funnel topples a row of power poles." | 13.3 tekrar eden ifade; ortaların ön planı aynen |
| 🪨 Falez | M2+F2 çifti | (çift yasak; M1F1, M1F2, M2F1 açık) | Madde 9 |

Diğer modlarda (kül, ani sel, heyelan, bomba, yer yarılması, baraj, tahliyeler, dalga24, dolu hit kopyası, cadde) yavaşlatan ya da tekrar eden beat bulunmadı. Not: ani selin şablona gömülü "Water rises past the car windows." cümlesi suyun yükselmesini söylüyor ama yavaşlatan listede değil; su davranışı talimat gereği aynen kaldı.

### 13.4 Aksiyon cümlesi (Bahadır kararı, 22 Ara)

Talimattaki 18 kelimelik cümle birçok modu 230 kelimenin üstüne çıkarıyordu. Karar: kısa hâli "Nonstop action from the first frame to the last." (8 kelime), stil ekinin sonunda; yalnız bugün sığan her birleşimi cümleyle de sığan modlara eklenir. Hiçbir modda bu cümle yüzünden kamera, beat ya da coğrafya elenmedi (test).

| Mod | 13.4 |
|---|---|
| 🔥 Ateş hortumu, 🌪️ hortum HAT 1, 🌪️ cadde, heyelan, 🪨 falez | eklendi (kayıp 0) |
| ani sel, kül, köprü, yer yarılması, baraj, mahalle tahliyesi, helikopter tahliyesi, dev dalga 24 Eylül, volkan bombası, Hat 2 dolu | 13.4 sığmadı (cümle eklenmedi) |
| dev dalga HAT 1, orman HAT 1, meteor, ⭐ dolu hit kopyası | muaf (Madde 10/12) |

## Testler

Tam çevrimdışı paket 8 parça hâlinde (4'erli iki grup, `scripts/run_tests_offline.py --modules`), 122 test modülünün hepsi parçalarda:

| Parça | Test | Hata | Başarısız |
|---|---|---|---|
| 1 | 340 | 0 | 0 |
| 2 | 471 | 0 | 0 |
| 3 | 262 | 0 | 0 |
| 4 | 228 | 0 | 0 |
| 5 | 228 | 0 | 0 |
| 6 | 191 | 0 | 0 |
| 7 | 332 | 0 | 0 |
| 8 | 361 | 0 | 0 |
| Toplam | 2413 | 0 | 0 |

Yeni test dosyası `tests/test_buyuk_duzeltme_22ara.py` (33 test) SON listesindeki her kontrolü kapsıyor: ateş hortumu huni cümlesi ve yasaklar, pasif/aktif beatler, re-roll, hortum modlarında göz hizası yok, G1/G4 pasif ve kayıtlı Onay reddi, dört yeni açılış birebir ve ilk cümle, 4.2 uyarısı, ani sel aracı (coğrafya, son 2, Onay satırı), köprü/falez/yer yarılması beatleri, kül odak binası, dolu hit kopyası (bayt karşılaştırması, 4 coğrafya, sığma), 13.4 kayıp yok.

### İlk tam koşuda çıkan kırmızılar

İlk koşuda 57 test kırmızıydı. Hepsi tek tek incelendi:

- **Gerçek hata (kod düzeltildi), 3 adet:**
  1. Köprünün yeni açılışı "six people sprinting at full speed right below the camera." ile bitiyor. Göz hizası kamerada (G2, dükkân vitrini) kamera sokağın içinde, bu cümle çelişiyordu. 17 Ara gece mekanizmasıyla göz hizasında "along the riverside street." oluyor; yüksek kameralarda cümle birebir.
  2. Temas kuralındaki "already" muafiyeti fazla genişti: eski temassız açılışları da (ör. "already hammering") geçirecekti. Muafiyet yalnız talimattaki iki birebir cümleye (köprü, falez) daraltıldı.
  3. Ani selde araç verilmeden çağrılan prompt fonksiyonu hata veriyordu (araç havuzu coğrafyaya bağlandığı için). Varsayılan artık o coğrafyanın havuzundaki ilk araç. Ayrıca pasife alınan ateş hortumu beatlerinin kanıt notuna "PASİF (gerekçe)" eklendi (Hat 2 adayı sanılmasın).
- **Eski beklenti (test güncellendi, geri kalanların hepsi, 14 dosya):** bugünkü talimatın bilerek değiştirdiği davranışı kilitleyen testlerdi: eski huni cümlesi ve şekil yasakları, ateş hortumunda G1/göz hizası ve 6 beat, köprü açılışı ve M1, falez "breaking off", Hat 2 K3 ve birleşim sayıları, kül "white church", dolu hit kopyasının tek kamerası (hit'teki gibi; dönüşüm ve "en az 4 kamera" testlerinde istisna), şablon hash'leri. Her değişiklik "22 Ara" yorumlu; eski değerler (hash, sayı, cümle) `*_ESKI_22ARA` / `*_ONCE_22ARA` adıyla testte duruyor.

## Railway ve Notion kontrolü (push öncesi)

- Railway günlüğü: son üretim 19 Ara 20:04 (Ani sel, ✅ Tamamlandı, Test Modu). Sonrasında yalnız Telegram "Bad Gateway / ConnectError" ağ hataları var, çalışan üretim yok.
- Notion son kayıt 19 Ara 20:01 UTC ✅ Tamamlandı. Yarım kalan iş yok.
- e8110f5 commit'i zaten origin/main'deydi (bugünkü işten önce master == origin/main 16dc13b).

## Commit, CI ve deploy

- Commit: aef6aa9 "22 Ara büyük düzeltme: ateş hortumu, kameralar, açılışlar, dolu hit kopyası" (26 dosya). Push: `git push origin master:main` (16dc13b → aef6aa9).
- GitHub CI (tests): aef6aa9 için completed / success.
- Railway: deploy 17a132ac-2ef6-47d2-8de1-a0d8a45310fd, commit aef6aa9, SUCCESS (22 Ara 12:25 TR). Bot 12:33 TR'de TEST modunda açıldı, açılış ve teslim kurtarması boş (yarım iş yok). Açılışta bir kez "Conflict: terminated by other getUpdates request" görüldü: eski kopya kapanırken iki kopyanın kısa süre aynı anda bağlanması, tekrar etmedi.
- Bu rapor ayrı bir commit ile eklendi (yalnız rapor değişti).

## Telegram testi bekleyenler

- 🔥 Ateş hortumu (yeni ilk kare, M4/F3), ani sel (araç satırı), köprü (mavna/tabliye), falez, yer yarılması (yarık genişliği), kül v11 (odak binası), ⭐ Hit kopyası (dolu).
