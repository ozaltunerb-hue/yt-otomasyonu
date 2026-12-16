# Simge denetimi + ateş hortumu + dolu/köprü + meteor Hat 1 (17 Ara 2026)

Gerçek Kie / GPT çağrısı yapılmadı. Testler mock. Notion yalnız okundu.

## Özet

- **Simge kuralı** bütün aktif modlarda uygulandı. Doğal simgeler (Mount Rainier, Pikes Peak, Matterhorn, Diamond Head, Sugarloaf), okunur yazılı simge (Hollywood tabelası) ve listede olmayan simgeler aktif prompt'lardan çıktı. Aktif 1985 prompt'un hiçbirinde yasaklı simge yok.
- **Rio istisnası**: Rio geçen her prompt'ta (166 prompt) cümle şu: "The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and clearly recognizable, untouched." Hiçbir yerde "right behind the street" yok.
- **🔥 Ateş hortumu Hat 1**: Los Angeles / Atina / Lizbon, metinler talimattaki gibi birebir. Huni cümleleri hit ile kelimesi kelimesine aynı. Hollywood, Washington, Colorado ve Bavyera pasif.
- **🧊 Hat 2 dolu**: yeni açılış birebir. Huni cümlelerinde "the funnel" kullanılıyor, stil ekine huni satırı eklendi, Rio istisna cümlesi uygulandı. Eski 🆕 Yeni → 🧊 Dev dolu fırtınası menüden kalktı (kod duruyor).
- **🌉 Köprü**: yeni ilk cümle eklendi, altı kişi kameranın hemen altında koşuyor. Orta (köprünün kırılması) ve final aynen kaldı.
- **☄️ Meteor Hat 1**: 30 Eki hit prompt'u birebir alındı, üzerine yalnız üç değişiklik yapıldı. Kamera K1 hit, menüde K1/K2/K4/K5.
- **Kontrol**: değişen modların ilk cümlesinde build-up fiili yok. Patlama ve mantar bulut yok (yalnız "No explosions..." gibi yasak cümlelerinde geçiyor). Onay kapısı aynen; tam hat testi her aktif modda ✅ olmadan Kie'ye istek gitmediğini doğruluyor.
- **Testler**: 2306 test, 4 grupta, hata 0, başarısız 0 (önceki 2278 + yeni tests/test_simge_17ara.py 28 test; 17 eski test dosyası 17 Ara'ya güncellendi, eski değerler yorumda).

## Senin kararların (sohbette soruldu)

- Volkan **olay** sayıldı. Patlayan volkan simge değil, olayın kendisi. Bu yüzden kül bulutu ve volkan bombası Kīlauea, St. Helens ve Vezüv ile kaldı. St. Helens'teki ikinci Rainier satırı ve Antigua'nın Volcán de Agua'sı (B4) çıktı.
- Listede olmayan simgelerden yalnız **Pisa kaldı**, diğerleri değişti.
- **🌀 Kasırga pasif.** Dört coğrafyası da kurala takılıyor ve onaylı listede Cat 5 kasırgaya uygun şehir yok. Menü düğmesi, bot girişi ve kamera menüsü kapalı. Kod, metin ve coğrafya tablosu aynen duruyor; yeniden açılırsa önce coğrafyalar değişmeli.
- **Yangın modlarına Atina + Lizbon** eklendi (orman, mahalle tahliyesi, helikopter tahliyesi). Baraj yalnız Los Angeles ile, heyelan Los Angeles + Rio ile kaldı.

## Denetim tablosu

| mod | coğrafya | eski simge | yeni simge / pasif | sebep |
|---|---|---|---|---|
| 🔥 Ateş hortumu (Hat 1) | A1 Los Angeles tepeleri | Hollywood Sign | A11 Los Angeles · Griffith Observatory | okunur yazı |
| 🔥 Ateş hortumu (Hat 1) | A2 Colorado Springs | Pikes Peak | pasif | doğal simge |
| 🔥 Ateş hortumu (Hat 1) | A8 Washington | Mount Rainier | pasif | doğal simge |
| 🔥 Ateş hortumu (Hat 1) | A9 Bavyera | Neuschwanstein | pasif | şehir merkezinde değil |
| 🔥 Ateş hortumu (Hat 1) | (yeni) | — | A12 Atina · Akropolis (Parthenon), A13 Lizbon · 25 de Abril | talimat |
| 🔥 Orman yangını (Hat 1) | O1 Los Angeles | Hollywood Sign | O11 Los Angeles · Griffith Observatory | okunur yazı |
| 🔥 Orman yangını (Hat 1) | O2 Colorado Springs / O8 Washington | Pikes Peak / Mount Rainier | pasif → O12 Atina · Akropolis | doğal simge |
| 🔥 Orman yangını (Hat 1) | O9 Big Sur / O10 Bavyera | Bixby Bridge / Neuschwanstein | pasif → O13 Lizbon · Monsanto + 25 de Abril | şehir merkezinde değil |
| 🌊 Ani sel (Hat 1) | S1 New Orleans | St. Louis Cathedral | S11 Dallas · Reunion Tower | liste dışı |
| 🌊 Ani sel (Hat 1) | S7 Buenos Aires | Obelisco | S12 Rio · Christ the Redeemer (istisna cümlesi) | liste dışı |
| 🌊 Ani sel (Hat 1) | S10 Mexico City | Angel of Independence | pasif | liste dışı, bölgede onaylı simge yok |
| 🌪️ Hortum (Hat 1) | T7 Cartagena | Clock Tower gate | pasif | liste dışı |
| 🌪️ Hortum (Hat 1) | T8 Honolulu | Diamond Head | pasif | doğal simge |
| 🌪️ Hortum (Hat 1) | T9 San Juan | El Morro | pasif | liste dışı |
| 🌪️ Hortum (Hat 1) | T11 Rio | Sugarloaf | T12 Rio · Christ the Redeemer (istisna cümlesi) | doğal simge |
| 🌪️ Cadde hortumu (Hat 1) | C3 Hawaii | Diamond Head | pasif | doğal simge |
| 🌪️ Cadde hortumu (Hat 1) | C5 Rio | Christ the Redeemer ("behind") | C8 Rio (istisna cümlesi) | Rio istisnası |
| 🟤 Heyelan (Hat 1) | L1 Colorado / L4 Washington / L5 İsviçre | Pikes Peak / Mount Rainier / Matterhorn | pasif | doğal simge |
| 🟤 Heyelan (Hat 1) | L2 Kaliforniya tepeleri | Hollywood Sign | L8 Los Angeles · Griffith Observatory | okunur yazı |
| 🟤 Heyelan (Hat 1) | L6 Rio | Christ the Redeemer | L9 Rio (aynı metin + istisna cümlesi) | Rio istisnası |
| 🌊 Dev dalga (Hat 1) | D7 Rio | Christ the Redeemer | D11 Rio (istisna cümlesi) | Rio istisnası |
| 🌊 Dev dalga (Hat 1) | D8 Honolulu | Diamond Head | pasif | doğal simge |
| 🌋 Volkan bombası (Hat 1) | B4 Antigua | Volcán de Agua (ikinci simge) | pasif | doğal simge (zaten sığmıyordu) |
| 🌋 Kül bulutu (Hat 1) | V8 Washington | St. Helens + Rainier satırı | Rainier satırı çıktı, St. Helens olay olarak kaldı | doğal simge |
| 🧊 Dolu (Hat 2) | G4 Rio | Christ the Redeemer ("behind the street") | istisna cümlesi | Rio istisnası |
| 🌉 Köprü (🆕) | G6 Washington | Mount Rainier | G10 Washington DC · Washington Monument (Potomac) | doğal simge |
| 🌉 Köprü (🆕) | G8 Bavyera | Neuschwanstein | G11 Paris · Eiffel Tower (Seine) | şehir merkezinde değil |
| 🌉 Köprü (🆕) | G7 Pisa | Leaning Tower of Pisa | kaldı (simge adı yalnız simge satırında) | senin kararın |
| 🪨 Falez (🆕) | G4 Big Sur | Bixby Bridge | pasif | şehir merkezinde değil |
| 🪨 Falez (🆕) | G6 Rio | Christ the Redeemer ("on the hill above") | G7 Rio (istisna cümlesi) | Rio istisnası |
| 🧊 Dev dolu fırtınası (🆕) | tümü | — | mod pasif, menüde yok | yerini Hat 2 aldı (talimat) |
| 🌍 Yer yarılması | C2 Mexico City | Angel of Independence | pasif | liste dışı |
| 🌍 Yer yarılması | C9 Los Angeles | Hollywood Sign | C10 Los Angeles · Griffith Observatory | okunur yazı |
| 💧 Baraj | B1 İsviçre / B9 Colorado / B10 Washington | Matterhorn / Pikes Peak / Mount Rainier | pasif | doğal simge |
| 💧 Baraj | B7 Bavyera | Neuschwanstein | pasif | şehir merkezinde değil |
| 💧 Baraj | B8 Los Angeles | Hollywood Sign | B12 Los Angeles · Griffith Observatory | okunur yazı |
| 🔥 Mahalle + 🚁 Helikopter tahliyesi | G6 Los Angeles | Hollywood Sign | G10 Los Angeles · Griffith Observatory | okunur yazı |
| 🔥 Mahalle + 🚁 Helikopter tahliyesi | G7 Colorado / G8 Washington | Pikes Peak / Mount Rainier | pasif | doğal simge |
| 🔥 Mahalle + 🚁 Helikopter tahliyesi | G9 Bavyera | Neuschwanstein | pasif → G11 Atina · Akropolis, G12 Lizbon · Monsanto + 25 de Abril | şehir merkezinde değil |
| 🌊 Dev dalga 24 Eylül | D8 San Juan | El Morro | pasif | liste dışı |
| 🌊 Dev dalga 24 Eylül | D9 Honolulu | Diamond Head | pasif | doğal simge |
| 🌊 Dev dalga 24 Eylül | D12 Rio | Christ the Redeemer ("behind") | istisna cümlesi | Rio istisnası |
| 🌀 Kasırga | G7 New Orleans / G8 Honolulu / G9 San Juan / G10 Cartagena | St. Louis Cathedral / Diamond Head / El Morro / Clock Tower gate | **mod pasif**, menüden kalktı (kod duruyor) | dört coğrafya da kural dışı |

Değişmeyenler (kurala uyuyor): kül bulutu V1 Kīlauea, V7 Vezüv; volkan bombası B1-B3; sel Chicago, New York, Paris, Lizbon, Seattle; hortum New York, San Francisco, Seattle; cadde Lizbon, San Francisco; dalga New York, San Francisco, Lizbon, Seattle; Hat 2 Dallas, Chicago, Washington DC; köprü Chicago; falez San Francisco; yer yarılması Lizbon, New York, San Francisco, Seattle; dalga 24 Eylül Lizbon, New York, San Francisco. Hindistan hiçbir modda yok.

Eski metinlerin hepsi kodda duruyor (pasif anahtarlar ve `*_eski_*` / `*_16ARA*` kopyaları). Silinen metin yok.

## Değişen modlar: ayrıntı

### 🔥 Ateş hortumu Hat 1
Coğrafya yuvası "into a residential area of Greece," → "into {geo},". Hit'in huni cümleleri ("A colossal spinning fire tornado ... tears out of a burning forest into", "its wide base engulfing the houses.", "the tornado filling half the frame, top never cut off", "A rotating funnel of flame with orbiting debris, never a straight plume or explosion.") üç coğrafyada da birebir. Metinde "close and large right behind" yer aldığı için sondaki simge satırı kısa: "The Acropolis stays clearly recognizable and untouched."

### 🧊 Hat 2 dolu (metin v3)
- Açılış talimattaki gibi birebir.
- Ortalar ve finaller "the funnel" diyor; yasak cümlesi "the funnel never reaches the camera ...". Stil ekinin sonunda: "The tornado is a clearly visible rotating funnel, never a smoke cloud."
- Kural "230 sınırı kalır, birleşim çıkarılmaz, sığmazsa orta/final kısalt". Yeni açılış uzun olduğu için ortalar ve finaller kısaldı. İnsan cümlesindeki "at full speed" stil ekinde zaten vardı, tekrar olarak çıktı. **72 birleşimin hepsi sığıyor**, en uzunu 230 kelime / 1377 karakter.

### 🌉 Köprü
İlk iki cümle talimattaki gibi birebir. Yeni açılış 13 kelime uzun. İlk denemede 72 birleşimin 59'u sığdı, sığma koruması da "iskelet son 5" tekrar önlemesini bozdu (testler yakaladı). Orta ve finale dokunmadan, yalnız tekrarları birleştirdim:
- Stil ekindeki ", people run at full speed" açılışta zaten söyleniyor, çıktı.
- "one continuous shot" ile "no cuts" aynı kısıt, "no zoom, no cuts" kaldı. 16 Ara'da heli ve barajda aynı birleşim yapılmıştı.
- Pisa (G7) setting'inde simge adı hem setting'de hem simge satırında geçiyordu. Setting'den çıktı: "riverside Pisa with a stone arch bridge over the Arno". DC ve Paris'te de böyle.

Sonuç: **72 birleşimin hepsi sığıyor** (en uzun 229 / 1360), tekrar önleme sağlam.

### ☄️ Meteor Hat 1
Kaynak: Notion üretim kaydı 408d048d (29 Eki, commit 0720c52, paylaşılan sayfa 441.905 görüntülenme, "test 3, 9/10"). Kie'ye giden son prompt 203 kelime.

Değişiklikler:
1. Açılış: ışık izi yok, ilk karede denize çarpma.
2. Orta: dev dalga kıyıya vurur, sahil yolunu ve arabaları süpürür.
3. Coğrafya menüsü: M1 Rio Copacabana (istisna cümlesi), M2 Sidney Opera House, M3 Los Angeles Santa Monica Pier + dönme dolap (yazı yok), M4 Lizbon 25 de Abril.

Ayrıca kamera yuvası açıldı: K1 hit'in kendisi, menüde K2/K4/K5. "Setting:" cümlesi coğrafyaya bağlandı. Yakın insan cümlesi hit'in kendi ifadesi ("no person, face or tall building close to the camera"), ayrıca ikinci bir satır eklenmedi. 16 birleşimin hepsi sığıyor (en uzun 226 / 1347). Meteor ilk cümle kapısı "hata" seviyesinde.

**Orijinal (30 Eki hit, Kie'ye giden son prompt):**

```
0-4s: A blazing meteor tears across the sky trailing fire and smoke and slams into the sea just off the coast, erupting in a blinding flash and a towering column of water and steam. Four people run off right below. 4-9s: The shockwave hits the shore, snapping palm trees and ripping roof tiles off the villas. 9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks. Handheld footage from the high terrace of a seafront villa, looking out over the promenade and the open sea; the impact point is visible offshore from the first second; slight hand shake, the camera stays fixed on the bay, never tilting down or descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: modern glass houses stepped down a green hillside, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage.
```

**Yeni (M1 Rio, K1 hit kamerası):**

```
0-4s: In the very first frame a blazing meteor strikes the sea just off the coast, a huge column of water bursting into the sky. Four people run off right below. 4-9s: A giant wave slams onto the shore and sweeps across the coastal road, carrying the parked cars away. 9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks. Handheld footage from the high terrace of a seafront villa, looking out over the promenade and the open sea; the impact point is visible offshore from the first second; slight hand shake, the camera stays fixed on the bay, never tilting down or descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: Copacabana in Rio de Janeiro, white high-rises along the beach, below the Christ the Redeemer statue, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage. The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and clearly recognizable, untouched.
```

### Diğer küçük değişiklikler
- **Mahalle ve helikopter tahliyesinde** artık 3 aktif coğrafya var, bu yüzden "coğrafya son 3" kuralı imkânsızdı (her üretim tekrar ederdi). Kural "son 2" oldu.
- **Falez**: 2 aktif coğrafya kaldı, coğrafya dönüşümlü (son 1).
- **Dev dalga 24 Eylül**: coğrafya 4'e düştü. Sığmayan birleşimden kaçan yedek yol tekrar önlemeyi yok sayıyordu, artık kademeli koruyor (iskelet son 5, coğrafya son 3).
- **Meteor K5**: diğer Hat 1 modları gibi köşe binası çatısı ("the rooftop of the corner building on the promenade").

## Açık not
- 🪨 Falez hikâyesi "canyon wall above a lake" diyor, ama aktif iki coğrafya (San Francisco G5, Rio G7) deniz falezi. Bu çelişki 17 Ara'dan önce de vardı (G5). Hikâyeye dokunmadım; istersen bir sonraki turda düzeltelim.
- 🟤 Heyelan Los Angeles metninde hit'ten gelen "villagers / village square" ifadeleri duruyor (şablon kilitli).

## 230 / 1400 sınırı (aktif modlar, yalnız sığan birleşimler seçilir)

| mod | birleşim | en uzun kelime | en uzun karakter |
|---|---|---|---|
| hat1:ates | 12 | 221 | 1316 |
| hat1:orman | 24 | 228 | 1382 |
| hat1:kul | 12 | 220 | 1357 |
| hat1:sel | 84 | 218 | 1328 |
| hat1:hortum | 32 | 196 | 1194 |
| hat1:cadde | 24 | 206 | 1240 |
| hat1:heyelan | 32 | 213 | 1333 |
| hat1:dalga | 20 | 226 | 1359 |
| hat1:bomba | 12 | 227 | 1398 |
| hat1:meteor | 16 | 226 | 1347 |
| yeni:nehir_kopru | 72 | 229 | 1360 |
| yeni:falez | 48 | 225 | 1313 |
| yer_yarilmasi | 792 | 230 | 1363 |
| baraj | 72 | 230 | 1357 |
| ates_tahliye:mahalle | 267 | 230 | 1385 |
| ates_tahliye:heli | 110 | 230 | 1398 |
| dalga24 | 284 | 230 | 1363 |
| hat2:dolu_supercell | 72 | 230 | 1377 |

## Örnek prompt'lar (değişen her moddan bir tane)

### 🧊 Dolu · yeşil supercell (Hat 2) · G4 Rio (217 kelime / 1282 karakter)

```
In the very first frame the windshield of the car right in front of the camera shatters under giant hailstones beneath a deep green supercell sky, while a dark rotating funnel reaches down from the green cloud to the ground beyond the street, tearing roofs apart. Hailstones the size of golf balls bounce off a dark red pickup truck at the curb. Six people sprint past the camera across the street toward a shop. The pickup's rear window shatters, then windshields burst one by one; behind, the funnel keeps tearing roofs apart. Then the funnel reaches the buildings at the street's end, hurling their roofs skyward. No explosions, fire or mushroom clouds; the funnel never reaches the camera or Christ the Redeemer. Filmed from the open rear door of a car parked right behind the pickup, at chest height, steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. Ordinary civilians in everyday clothes. Real time, never slow motion, people run at full speed. Raw natural light, never glossy or CGI. No readable signs, text or flags. The tornado is a clearly visible rotating funnel, never a smoke cloud. Setting: a Rio de Janeiro street, Christ the Redeemer standing on the mountain peak high above the city, large and clearly recognizable, untouched.
```

### 🔥 Ateş hortumu (Hat 1) · A12 (209 kelime / 1265 karakter)

```
0-4s: A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a pine-covered hillside neighborhood of Athens, the Acropolis with the Parthenon close and large right behind, its wide base engulfing the houses. Six neighbors flee down the street below as cars speed away past them. 4-9s: A huge burning tree crashes across the road right behind the fleeing pickup truck. 9-15s: A wooden garage beside a house across the street bursts apart, burning boards spiraling up. Handheld footage filmed on a rooftop terrace above a wooded residential area, high vantage, the tornado filling half the frame, top never cut off, people and cars fleeing below; slight hand shake, the camera stays fixed, an empty foreground; one continuous shot, no zoom, no cuts, no person or face close to the camera. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. The fire tornado is a visibly rotating funnel of bright flame, never a smoke column. The Acropolis stays clearly recognizable and untouched.
```

### 🔥 Orman yangını (Hat 1) · O13 (213 kelime / 1298 karakter)

```
0-4s: A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, igniting roofs and trees. Five people run desperately, scattering in various directions to escape the rapidly encroaching inferno. 4-9s: The white van accelerates, executing a sharp U-turn and leaves the scene, just as the flames close in behind. 9-15s: The advancing fire consumes an entire line of trees, their tops exploding into fiery embers, rising into the swirling sky. Handheld footage shot by a person standing on a balcony of a hillside house in Lisbon's Monsanto forest, the 25 de Abril Bridge right behind overlooking the street and the burning slope, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. No person or face close to the camera; all people stay at middle or far distance. The 25 de Abril Bridge stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched.
```

### 🌊 Ani sel (Hat 1) · S12 (198 kelime / 1209 karakter)

```
0-4s: A waist-high wall of brown muddy floodwater surges into the street. Five people immediately flee from the overpowering surge. 4-9s: Water rises past the car windows. The green delivery van is lifted, spins around and slams into the parked cars along the street. 9-15s: A second surge, first-floor high, slams in. The surge lifts the parked cars and carries them down the street, crashing into each other. Handheld footage filmed on a flat rooftop above a dense downtown street, high vantage; slight hand shake, the camera stays fixed, tilting only slightly, never descending, the camera never pans, turns or follows, an empty foreground; one continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. Setting: a Rio de Janeiro district of white apartment blocks, wide asphalt roads, below the Christ the Redeemer statue, in driving rain and wind, no readable signs, text or flags. The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and clearly recognizable, untouched.
```

### 🌪️ Hortum (Hat 1) · T12 (183 kelime / 1121 karakter)

```
0-4s: The tornado makes landfall and crosses the seafront road in a wall of spray and debris. Five people run away from the tornado. 4-9s: The tornado slams into the first harbor-front house and its whole front wall bursts apart. 9-15s: It tears the roof from a nearby waterfront building, scattering debris across the quay. Handheld footage filmed through an open upper-floor window across from a residential coastal street, high vantage; slight hand shake, the camera stays fixed, tilting only slightly, never descending, the camera never pans, turns or follows, the open window frame at one side; one continuous shot, no zoom, no cuts, no person or face close to the camera. Setting: a Rio de Janeiro harbor of colorful painted buildings and fishing boats, wide quay road, below the Christ the Redeemer statue. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and clearly recognizable, untouched.
```

### 🌪️ Cadde hortumu (Hat 1) · C8 (188 kelime / 1160 karakter)

```
0-4s: A violent tornado sweeps down a palm-lined coastal avenue of Rio de Janeiro, white apartment blocks, below the Christ the Redeemer statue, hurling signs, branches and debris along the road. Six people scramble in a panic, sprinting down the sidewalk to escape its furious path. 4-9s: The tornado lifts the white van skyward, spinning it wildly before it crashes onto the avenue. 9-15s: The fierce twister launches bins and signage into the air, swirling debris still tumbling onward. Handheld footage shot by a person standing on a high balcony across the street, overlooking the avenue, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No person or face close to the camera; all people stay at middle or far distance. The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and clearly recognizable, untouched.
```

### 🟤 Heyelan (Hat 1) · L8 (203 kelime / 1261 karakter)

```
A massive brown torrent bursts through the drenched Los Angeles hills of stucco houses with red tile roofs below the Griffith Observatory, instantly transforming the main street into a churning river. Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked pickup truck, chaos still unfolding. Handheld footage shot by a person standing on the high steps at the edge of the village square, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera; all people stay at middle or far distance. The Griffith Observatory stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched.
```

### 🌊 Dev dalga (Hat 1) · D11 (215 kelime / 1294 karakter)

```
In the very first frame a colossal tidal wave is already crashing over the roofs of the row of beachfront apartment blocks across the street in Rio de Janeiro below the Christ the Redeemer statue and pouring into the street. Five people watch from the rooftops across the street while six others run along the street below. The wave sweeps parked cars into the storefronts; vehicles smash like toys against the windows as the surging muddy water pushes half-submerged debris down the whole street toward the camera. Right below the balcony, the flood slams the cars against the building and tears away its ground-floor shopfronts. Handheld phone footage filmed from a high balcony of a seafront building looking along the street, the balcony railing visible in the foreground; slight hand shake, the camera never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face close to the camera. Civilians in everyday clothes, never CGI. Raw natural overcast light under a grey sky, never glossy or cinematic; muddy brown water with real foam and debris. Real time, never slow motion, people run at full speed. No readable signs, text or flags. The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and clearly recognizable, untouched.
```

### ☄️ Meteor (Hat 1) · M2 (209 kelime / 1229 karakter)

```
0-4s: In the very first frame a blazing meteor strikes the sea just off the coast, a huge column of water bursting into the sky. Four people run off right below. 4-9s: A giant wave slams onto the shore and sweeps across the coastal road, carrying the parked cars away. 9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks. Handheld footage from the high terrace of a seafront villa, looking out over the promenade and the open sea; the impact point is visible offshore from the first second; slight hand shake, the camera stays fixed on the bay, never tilting down or descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: Sydney Harbour, the Sydney Opera House close and large right behind, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage. The Sydney Opera House stays clearly recognizable and untouched.
```

### 🌉 Köprü (🆕 Yeni) · G10 (228 kelime / 1346 karakter)

```
0-4s: In the very first frame a giant wall of brown floodwater slams into the bridge piers, shaking the whole span, and the water bursts over the riverside street toward the camera. Six people sprint at full speed right below the camera away from the river. 4-9s: A huge floating tree trunk smashes into the bridge railing and tears a whole section of it into the river. 9-15s: The middle span of the bridge sags, twists and breaks away into the river, and the brown current pours over the broken bridge. Heavy rain streaks clearly across the frame under grey low clouds. Handheld footage filmed from the upper floor of a riverside building, high vantage looking at the bridge and the river; slight hand shake, the camera stays fixed at the same height and position throughout, never pans, turns or follows; no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, natural light, never CGI. Everything moves in real time, never in slow motion. No readable signs, text or flags. The water spills sideways, never shooting up in a tall column. No explosions, no fireballs, no giant splashes. The Washington Monument stands close and large right behind the action, clearly recognizable, standing and untouched. Setting: a Washington DC riverside street with a stone arch bridge over the Potomac.
```

### 🪨 Falez (🆕 Yeni) · G7 (220 kelime / 1284 karakter)

```
0-4s: From the first frame a huge slab of the canyon wall above a lake cracks loose and is already leaning out over the water, falling rocks smashing onto the canopy of the nearest of twelve tourist boats, each carrying eight people, floating right below it. 4-9s: The slab plunges into the lake and a wall of water surges out toward the boats. 9-15s: The wave lifts the nearest boats and throws them against each other. Bright midday sun. Handheld footage filmed from a viewpoint on the opposite cliff top, high vantage looking at the canyon wall and the boats; slight hand shake, the camera stays fixed at the same height and position throughout, never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Falling rock raises only brown dust, never fire. No explosions, no fireballs, no giant splashes. The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and clearly recognizable, untouched. Setting: a granite sea cliff in Rio de Janeiro bay with tour boats, below the Christ the Redeemer statue.
```

### 🌍 Yer yarılması · C10 (230 kelime / 1350 karakter)

```
0-4s: An intersection in Los Angeles, lined with palm trees below the Griffith Observatory: a wide, jagged earthquake fissure cuts across the street from left to right in front of the camera, asphalt slabs dropping into it as it keeps widening. From the first frame eight people sprint away from its edges toward the camera. 4-9s: A city bus brakes at the edge, tilts sideways and topples into the fissure in a burst of dust as more road breaks off. 9-15s: The clock tower on the far side cracks and collapses into the fissure. Midday sun. Handheld footage shot by a person standing on the rooftop terrace of a corner building diagonally across the street, facing right, normal lens; slight hand shake, the camera stays fixed on the fissure, shaking with the quake, and never moves forward or tilts down into it; the terrace railing stays at the bottom of the frame; no zoom, no cuts. The ground keeps shaking and the fissure keeps widening, never a calm moment. Real earthquake footage: irregular broken asphalt, soil and rock, never thin drawn cracks, never glossy or CGI; no lava, no fire, no glowing light, no explosions. No readable signs or text. Everything moves in real time, never in slow motion, people run at full speed. The Griffith Observatory stands close and large right behind the action, clearly recognizable, standing and untouched.
```

### 💧 Baraj · B12 (213 kelime / 1269 karakter)

```
0-4s: Behind a Los Angeles hillside neighborhood below the Griffith Observatory, a towering concrete dam fills the upper half of the frame; from the very first frame a section of its wall bursts open and a wall of muddy brown floodwater pours out, while six people run down the street below past cars parked along the roadside. 4-9s: A huge section of the dam wall breaks away and a wall of muddy brown floodwater rushes down toward the houses. 9-15s: The muddy brown floodwater slams into the first houses and sweeps the parked cars down the street. Overcast light. Handheld footage shot by a person standing on the rooftop terrace of a house in the town, high vantage looking toward the dam; slight hand shake, the camera stays fixed on the terrace, never descending, the dam always in the upper half, a corner of the terrace railing in the foreground; no zoom, no cuts. Real dam-break footage: churning floodwater, flowing like real water, never dust or smoke, broken concrete, never glossy or CGI; no explosions, no fire. Bystanders wear civilian clothes. No readable signs, text or flags. Everything moves in real time, people run at full speed. The Griffith Observatory stands close and large right behind the action, clearly recognizable, standing and untouched.
```

### 🔥 Mahalle tahliyesi · G11 (218 kelime / 1318 karakter)

```
0-4s: From the first frame the houses right across the street are burning as a wall of flames comes out of the forest behind them; a red fire engine stands in front and four firefighters spray the flames with hoses from the ground while twelve residents flee down the street, parents carrying children. 4-9s: A fleeing man trips and falls; right in front of him a burning tree crashes across the sidewalk, and he scrambles up and runs on. 9-15s: The house across the street is fully engulfed and its roof collapses in a burst of sparks. Handheld footage filmed from a high balcony right across the street, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts. Orange daylight under a smoke-filled sky. Fire burns only on trees, yards, fences, roofs and cars, never flowing on the asphalt. Thick gray-brown smoke, real wildfire footage, never CGI, no Hollywood explosions. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Setting: a pine-covered Athens hillside suburb, the Acropolis behind. The Acropolis stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched.
```

### 🚁 Helikopter tahliyesi · G12 (228 kelime / 1361 karakter)

```
0-4s: From the first frame the houses right across the street are burning; a red fire engine stands in front and four firefighters spray them with hoses. A red-and-white helicopter comes in low with a water bucket on a steel cable and empties it onto a burning roof. Six residents run below. 4-9s: Two more firefighters drag a hose toward the burning house as the residents run past them. 9-15s: Despite the water, the flames engulf the house across the street and its roof collapses in a burst of sparks. Handheld footage filmed from a high balcony right across the street, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; no zoom, no cuts. Orange daylight under a smoke-filled sky. Fire burns only on trees, yards, fences, roofs and cars, never flowing on the asphalt. Thick gray-brown smoke, real wildfire footage, never CGI, no Hollywood explosions. Where water lands, flames die into white smoke and never flare up. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. The helicopter is civilian, never military. Setting: a Lisbon hillside suburb by the Monsanto forest and the 25 de Abril Bridge. The 25 de Abril Bridge stands close and large right behind the action, clearly recognizable, standing and untouched.
```

### 🌊 Dev dalga 24 Eylül · D12 (214 kelime / 1279 karakter)

```
In the very first frame a colossal tidal wave is already crashing over the roofs of the row of seafront shops and houses across the street in Copacabana in Rio of white high-rises below the Christ the Redeemer statue, wide seafront road and pouring into the street. People watch from the rooftops across the street while others run along the street below. The wave sweeps parked cars into the storefronts; vehicles smash like toys against the windows as the surging muddy water pushes half-submerged debris down the whole street toward the camera. Right below the balcony, the wave smashes the front wall of a seafront house and pours inside. Handheld phone footage filmed from a high balcony of a seafront building looking along the street, the balcony railing visible in the foreground; slight hand shake, the camera stays fixed; one continuous shot, no zoom, no cuts, no face close to the camera. Civilians in everyday clothes, never CGI. Raw natural overcast light under a grey sky, never glossy or cinematic; muddy brown water with real foam and debris. Real time, never slow motion, people run at full speed. No readable signs, text or flags. The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and clearly recognizable, untouched.
```


