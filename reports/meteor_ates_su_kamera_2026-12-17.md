# Meteor + ateş hortumu + su modları kamera düzeltmeleri (17 Ara 2026 sabah)

Gerçek Kie / GPT çağrısı yapılmadı, testler mock. Sınır 230 kelime / 1400 karakter. Simge kuralı ve ✋ Onay kapısı aynen.

## Özet

| mod | değişiklik | birleşim (sığan / toplam) | en uzun |
|---|---|---|---|
| ☄️ Meteor (Hat 1) | orta cümle, boş deniz cümlesi, New York eklendi, Rio pasif, G6/G7 | 24 / 24 | 227 / 1320 |
| 🔥 Ateş hortumu (Hat 1, şehir kenarı) | "only one block away", huni tepesi cümlesi, G1 + S2 yasak, orta/final kısa | 360 / 360 | 230 / 1357 |
| 🌊 Dev dalga (Hat 1) | G6/G7 | 30 / 30 | 226 / 1359 |
| 🌊 Dev dalga 24 Eylül | G6/G7 | 572 / 576 (sığmayan 4'ü eskiden beri K3) | 230 / 1363 |
| 💧 Baraj | G6/G7 (vadi kasabası metni) | 120 / 120 | 230 / 1357 |

## 1) ☄️ Meteor

- Orta: "A giant wave slams onto the shore and floods the coastal road." ("carrying the parked cars away" çıktı.)
- Stil ekine eklendi: "The sea is empty open water, no cars, boats or objects floating in it."
- Coğrafya: M5 New York eklendi ("New York Harbor, the Statue of Liberty close and large right behind"). M1 Rio pasif (kamera denize bakıyor, Christ the Redeemer kameranın arkasında kalıyor). Kalanlar: Sidney, Santa Monica, Lizbon, New York.
- Onay kontrol satırı güncellendi: deniz boş mu, sahil yolunu su basıyor mu.

**Örnek · M5 New York · G6 yamaç yolundaki araba** (220 kelime / 1272 karakter)

```
0-4s: In the very first frame a blazing meteor strikes the sea just off the coast, a huge column of water bursting into the sky. Four people run off right below. 4-9s: A giant wave slams onto the shore and floods the coastal road. 9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks. Filmed from the driver's seat of a car parked on a hillside road above the shore, through its windshield, at chest height, looking down at the seafront. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. The impact point is visible offshore from the first second. No person or face close to the camera. Setting: New York Harbor, the Statue of Liberty close and large right behind, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage. The sea is empty open water, no cars, boats or objects floating in it. The Statue of Liberty stays clearly recognizable and untouched.
```

## 2) 🔥 Ateş hortumu · şehir kenarı

- İlk cümle: "...is already moving down the [mekân] toward the camera, only one block away, its base tearing through parked cars and shop awnings."
- Stil eki: "The funnel's top merges into the dark smoke cloud, never a mushroom-shaped cap."
- Kamera-sahne eşleşmesi: G1 benzinlik marketi yalnız S1 bulvar ve S3 kavşak ile gelir, S2 meydanla hiçbir birleşimde gelmez. Re-roll'da menü kamerası G1 ise S2 elenir. Kie öncesi denetim de bu çifti reddeder.

**Sığma (senin onayınla).** İki ekleme sonrası 360 birleşimin 321'i 230'u aşıyordu (en uzun 247). Orta ve final hariç metin en kötü durumda 223 kelimeydi, yani yalnız orta/final kısaltmak yetmiyordu. Yapılan:
- "No mushroom clouds." çıktı: yeni cümledeki "never a mushroom-shaped cap" aynı yasağı söylüyor.
- Yüksek kameralarda "no person or face close to the camera" çıktı: insan cümlesindeki "toward and past the camera" ile çelişiyordu. Göz hizasında zaten yoktu.
- Orta: M1 "The funnel hurls a car skyward." · M2 "The funnel rips a roof off." · M3 "A burning power pole falls."
- Final: F1 "Debris flies past the camera." · F2 "The funnel flips a bus."
- Huni cümleleri, ilk kare cümlesi, insan cümlesi ve simge cümlesi aynen. Eski orta/final metinleri pasif kayıt olarak duruyor.

**Örnek 1 · A21 Los Angeles · S1 bulvar · K1 yüksek** (217 kelime / 1294 karakter)

```
0-4s: In the very first frame the fire tornado is already moving down the boulevard toward the camera, only one block away, its base tearing through parked cars and shop awnings. A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a wide boulevard at the edge of Los Angeles, the Griffith Observatory close and large right behind, its wide base engulfing the houses. Eight people and several cars flee at full speed toward and past the camera. 4-9s: The funnel hurls a car skyward. 9-15s: The funnel flips a bus. Handheld footage filmed on a rooftop terrace above the street, high vantage, the tornado filling half the frame, top never cut off; slight hand shake, the camera stays fixed, an empty foreground; one continuous shot, no zoom, no cuts. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves in real time, never in slow motion. No readable signs, text or flags. The fire tornado is a visibly rotating funnel of bright flame, never a smoke column. The funnel's top merges into the dark smoke cloud, never a mushroom-shaped cap. The Griffith Observatory stays clearly recognizable and untouched.
```

**Örnek 2 · A23 Lizbon · S3 kavşak · G1 benzinlik (en uzun birleşim)** (230 kelime / 1344 karakter)

```
0-4s: In the very first frame the fire tornado is already moving down the intersection toward the camera, only one block away, its base tearing through parked cars and shop awnings. A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a traffic-light intersection with a gas station at the edge of Lisbon, the 25 de Abril Bridge close and large right behind, its wide base engulfing the houses. Eight people and several cars flee at full speed toward and past the camera. 4-9s: The funnel rips a roof off. 9-15s: Debris flies past the camera. Filmed from inside a gas station convenience store, through its front glass, at chest height, looking out past the pumps to the road. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. The tornado's top is never cut off. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves in real time, never in slow motion. No readable signs, text or flags. The fire tornado is a visibly rotating funnel of bright flame, never a smoke column. The funnel's top merges into the dark smoke cloud, never a mushroom-shaped cap. The 25 de Abril Bridge stays clearly recognizable and untouched.
```

## 3) Su modlarına göz hizası kamera

Suyun ulaşmadığı yüksek zeminde iki kamera (metinler talimattan birebir):
- G6 Yamaç yolundaki araba: "Filmed from the driver's seat of a car parked on a hillside road above the shore, through its windshield, at chest height, looking down at the seafront."
- G7 Tepe kafesi: "Filmed from inside a café on the hill above the shore, through its front window, at chest height, looking down at the seafront."
- Ortak cümle: "Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts."
- Baraj metni: "...on a hillside road above the valley town, ... looking down at the town." ve "...café on the hill above the valley town, ... looking down at the town."

Göz hizasında modun yüksek kamera cümlesi tümüyle değişir. Kamerayla ilgisi olmayan kısıtlar ayrı cümle olarak kalır:
- Meteor: "The impact point is visible offshore from the first second. No person or face close to the camera."
- Dev dalga: "No person or face close to the camera." · 24 Eylül: "No face close to the camera."
- Baraj: "The dam stays in the upper half of the frame."

Hikâye uyarlaması (yalnız göz hizasında): dev dalga ve 24 Eylül finalindeki "Right below the balcony," kameranın binasına bağlıydı, "Down on the seafront," oldu ("against the building" de "against a building").

Menü: Hat 1 meteor ve dev dalgada Telegram kamera menüsünde "👁 Göz hizası" grubunda. 24 Eylül ve barajda kamera menüsü hiç yok (önceden de yoktu); orada G6/G7 🎲 ile gelir. G6/G7 diğer modlara eklenmedi.

**Örnek · Dev dalga · D10 · G7 tepe kafesi** (219 kelime / 1293 karakter)

```
In the very first frame a colossal tidal wave is already crashing over the roofs of the row of brick shops and seafood cafés across the street in a Seattle waterfront street with the Space Needle right behind and pouring into the street. Five people watch from the rooftops across the street while six others run along the street below. The wave sweeps parked cars into the storefronts; vehicles smash like toys against the windows as the surging muddy water pushes half-submerged debris down the whole street toward the camera. Down on the seafront, the flood slams the cars against a building and tears away its ground-floor shopfronts. Filmed from inside a café on the hill above the shore, through its front window, at chest height, looking down at the seafront. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. No person or face close to the camera. Civilians in everyday clothes, never CGI. Raw natural overcast light under a grey sky, never glossy or cinematic; muddy brown water with real foam and debris. Real time, never slow motion, people run at full speed. No readable signs, text or flags. The Space Needle stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched.
```

**Örnek · Dev dalga 24 Eylül · D7 Lizbon · G6 · S2 · F3** (228 kelime / 1315 karakter)

```
A colossal tidal wave surges in from the sea at the far end of the street in the Lisbon riverfront of tiled houses and trams, the 25 de Abril Bridge behind, wide seafront road and rushes down it toward the camera, between rows of shops and houses on both sides. People watch from the rooftops across the street while others run along the street below. The wave sweeps parked cars into the storefronts; vehicles smash like toys against the windows as the surging muddy water pushes half-submerged debris down the whole street toward the camera. Down on the seafront, a fishing boat is carried into the street and slams into the parked cars. Filmed from the driver's seat of a car parked on a hillside road above the shore, through its windshield, at chest height, looking down at the seafront. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. No face close to the camera. Civilians in everyday clothes, never CGI. Raw natural overcast light under a grey sky, never glossy or cinematic; muddy brown water with real foam and debris. Real time, never slow motion, people run at full speed. No readable signs, text or flags. The 25 de Abril Bridge stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched.
```

**Örnek · Baraj · B12 Los Angeles · G7 tepe kafesi** (207 kelime / 1227 karakter)

```
0-4s: Behind a Los Angeles hillside neighborhood below the Griffith Observatory, a towering concrete dam fills the upper half of the frame; from the very first frame a section of its wall bursts open and a wall of muddy brown floodwater pours out, while six people run down the street below past cars parked along the roadside. 4-9s: A huge section of the dam wall breaks away and a wall of muddy brown floodwater rushes down toward the houses. 9-15s: The muddy brown floodwater slams into the first houses and sweeps the parked cars down the street. Overcast light. Filmed from inside a café on the hill above the valley town, through its front window, at chest height, looking down at the town. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. The dam stays in the upper half of the frame. Real dam-break footage: churning floodwater, flowing like real water, never dust or smoke, broken concrete, never glossy or CGI; no explosions, no fire. Bystanders wear civilian clothes. No readable signs, text or flags. Everything moves in real time, people run at full speed. The Griffith Observatory stands close and large right behind the action, clearly recognizable, standing and untouched.
```

Not (baraj G6): 16 Ara'da uzak yamaç yolu kamerası K2 "insanlar ve simge küçük" diye pasife alınmıştı. G6 da yamaç yolunda. Telegram testinde bu açıdan bakmak gerekiyor.

## 4) Kontroller

- Değişen modların hiçbir birleşiminde açılışta build-up fiili yok (açılış kapısı testi).
- Değişen modların bütün aktif birleşimleri 230 / 1400 içinde. Tek istisna 24 Eylül'deki 4 eski K3 birleşimi (231-232 kelime). Bunlar bu değişiklikten önce de vardı ve sığma koruması onları seçmiyor.
- Yasak fiil ve beat lint'i temiz.

## 5) Testler

Yeni dosya: tests/test_meteor_ates_su_17ara_sabah.py (20 test).

Bilerek değişen davranışı kilitleyen 18 eski test güncellendi (eski değerler yorumda):
- Göz hizası havuzu G1-G7. Su modlarında sokak seviyesi G1-G5 hâlâ yok, yalnız G6/G7 var. Baraj yüksek kameraları aynen.
- Ateş hortumu: şablon hash'i, "No mushroom clouds." yerine yeni cümle (patlama taramasında olumsuzlama sayılır), yakın insan ifadesi hiçbir kamerada yok.
- Meteor: coğrafya M2-M5, ABD sayısı 2, kameralar K1/K2/K4/K5/G6/G7, birleşim 24, yeni orta cümle, Rio kapsama listesinden çıktı. Göz hizasında yakın insan kısıtı ayrı cümle.
- Dev dalga göz hizası finali "Down on the seafront,".
- 24 Eylül: iskelet 18 → 36. Hit karşılaştırması yalnız yüksek kameralarda. 40 üretimlik kilit dosyası yeni: tests/fixtures/dalga24_v2_ks_runs_40_17ara_sabah.json (40'ın 19'u göz hizası). Eski dosya ve hash duruyor.

Toplam: **2349 test, 0 hata, 0 başarısız** (bellek için 8 parçada sırayla koşuldu; ağ denemesi 0, gerçek dosyada değişiklik yok).

## 6) Commit / deploy

- Commit: **1fa6fd8** (main'e push edildi, 90353ff..1fa6fd8)
- Testler: 2349 yeşil (yerelde 8 parçada sırayla; CI'da da yeşil)
- GitHub CI: run 49963554929 **success**
- Railway deploy: **2ad228a9 SUCCESS** (eski e10986f0 REMOVED). Bot TEST modunda açıldı, açılışta 2 Telegram "Conflict" hatası çıktı (eski/yeni bot çakışması, normal), sonra tekrar etmedi.
- Push öncesi bot boştaydı: son üretim 01:20 UTC'de bitmişti, Railway'de bekleyen deploy yoktu.
- Telegram testi bekliyor: meteor New York + G6/G7, ateş hortumu (huni bir blok uzakta mı, tepe mantar gibi mi), baraj G6 (insanlar ve simge küçük mü).
