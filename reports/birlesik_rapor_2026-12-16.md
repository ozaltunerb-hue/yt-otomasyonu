# DeepMyster · 16 Aralık birleşik talimat raporu

Talimat: simge, ilk saniye aksiyon, kamera, kayıt (Aşama 1-11). Kie, ücretli ya da gerçek GPT çağrısı yapılmadı.
GPT sistem promptuna kural eklenmedi. Silinen bir şey yok; kaldırılanlar pasif.

## Aşama 1: Salt okuma raporu (değişiklik öncesi, HEAD 5ccff3b)

Kaynak: `core/kamera_simge.views()` (menüde üretime açık kod hikâyeli modların tamamı) + 40 tohum prompt anlık görüntüsü (views() dışında kalan ama menüde düğmesi duran eski ⭐ Hit kalıbı modları ve GPT'li normal olaylar). Hiçbir dosya değişmeden üretildi.

### 1.1 Özet tablo (kod hikâyeli modlar)

| Mod | Hat | Açılış varyantı | Aktif kamera | Aktif coğrafya (simgeli) | Stil eki "Real time..." | Araç ekseni | Açılış kapısı (2a ön tarama) |
|---|---|---|---|---|---|---|---|
| hat1:ates | Hat 1 | 5 | K1, K2, K3 | 5 (5) | VAR | cars, pickup truck, pickup trucks | temiz |
| hat1:orman | Hat 1 | 1 | K1, K2, K3 | 5 (5) | YOK | white van | temiz |
| hat1:kul | Hat 1 | 4 | K1, K2, K3 | 4 (4) | YOK | - | temiz |
| hat1:sel | Hat 1 | 1 | K1, K2, K3 | 6 (6) | VAR | box truck, car, cars, green delivery van, trams, yellow cabs | temiz |
| hat1:hortum | Hat 1 | 1 | K1, K2, K3 | 5 (5) | VAR | - | temiz |
| hat1:cadde | Hat 1 | 4 | K1, K2, K3 | 4 (4) | YOK | trams, white van | temiz |
| hat1:heyelan | Hat 1 | 5 | K1, K2, K3 | 5 (5) | YOK | delivery van, pickup truck, school bus, sedan | temiz |
| hat1:dalga | Hat 1 | 5 | K1, K2, K3 | 5 (5) | VAR | cars | rises |
| yeni:kum_firtinasi | Kod hikâye | 1 | K1, K2, K4 | 3 (3) | VAR | cars, pickup trucks, suvs | temiz |
| yeni:nehir_kopru | Kod hikâye | 1 | K1, K2, K4 | 4 (4) | VAR | cars | temiz |
| yeni:dolu | Kod hikâye | 1 | K1, K3, K4 | 4 (4) | VAR | bus, car, cars, pickup trucks, yellow cabs | temiz |
| yeni:falez | Kod hikâye | 1 | K1, K2, K3 | 3 (3) | VAR | - | starts |
| yeni:yagmur_bombasi | Kod hikâye | 1 | K1, K2, K3, K4 | 3 (3) | VAR | - | temiz |
| yeni:lav_patlamasi | Kod hikâye | 1 | K1, K2, K3 | 4 (4) | VAR | pickup truck | temiz |
| kasirga | Kod hikâye | 8 | K1, K2, K3 | 4 (4) | YOK | car, pickup truck, suv | temiz |
| yer_yarilmasi | Kod hikâye | 18 | K1, K2, K3 | 6 (6) | VAR | city bus, taxis, tram | temiz |
| baraj | Kod hikâye | 5 | K1, K2, K3, K4 | 5 (5) | YOK | bus, cars, city bus | temiz |
| ates_tahliye:mahalle | Kod hikâye | 1 | K1, K2, K3, K4, K5 | 4 (4) | VAR | car, cars | temiz |
| ates_tahliye:heli | Kod hikâye | 1 | K1, K2, K3, K4, K5 | 4 (4) | VAR | cars | temiz |
| dalga24 | Kod hikâye | 18 | K1, K2, K3, K4 | 6 (6) | VAR | cars, trams | rises |

### 1.2 Mod ayrıntısı (tam metin)

#### hat1:ates (Hat 1)

- Açılış (0-4 sn), 5 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 3:
  - «A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a residential area of Colorado Springs, log houses among pines below snowy Pikes Peak, pickup trucks, its wide base engulfing the houses. Six neighbors flee down the street below as cars speed away past them.»
  - «A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a residential area of a Bavarian village, wooden chalets among pines below Neuschwanstein Castle, small cars, its wide base engulfing the houses. Six neighbors flee down the street below as cars speed away past them.»
  - «A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a residential area of a Washington State town, wooden houses among tall firs below snowy Mount Rainier, its wide base engulfing the houses. Six neighbors flee down the street below as cars speed away past them.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «on a rooftop terrace above a wooded residential area»
  - K2: «on the rooftop terrace of a house on the opposite corner, at the same height, looking diagonally»
  - K3: «on a hillside terrace higher up and further back, the whole neighborhood and the Hollywood Sign in view»
- Aktif coğrafyalar + simge cümlesi:
  - A1 [ABD] simge: Hollywood Sign · setting «the Hollywood Hills of Los Angeles, Spanish-style houses among dry oaks below the Hollywood Sign» · satır «The Hollywood Sign stays standing and untouched in the background.»
  - A2 [ABD] simge: summit of Pikes Peak · setting «Colorado Springs, log houses among pines below snowy Pikes Peak, pickup trucks» · satır «The summit of Pikes Peak stays standing and untouched in the background.»
  - A8 [ABD] simge: peak of Mount Rainier · setting «a Washington State town, wooden houses among tall firs below snowy Mount Rainier» · satır «The peak of Mount Rainier stays standing and untouched in the background.»
  - A9 [Avrupa] simge: Neuschwanstein Castle · setting «a Bavarian village, wooden chalets among pines below Neuschwanstein Castle, small cars» · satır «The Neuschwanstein Castle stays standing and untouched in the background.»
  - A10 [Avrupa] simge: Pena Palace · setting «the forested hills of Sintra, Portugal, stone villas among pines, with Pena Palace on the hilltop in the background» · satır «The Pena Palace stays standing and untouched in the background.»
- Pasif coğrafyalar: A3 (simge yapı yok (aday listesinde orman/kasaba simgesi yok)); A4 (simge yapı yok); A5 (aday listesinde Yunan simge yapısı yok); A6 (10 Ara (2): A10 Sintra'ya dönüştü (köprü ormanlık tepelerden zorlama)); A7 (aday listesinde Şili simge yapısı yok)
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: cars, pickup truck, pickup trucks

#### hat1:orman (Hat 1)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, igniting roofs and trees. Five people run desperately, scattering in various directions to escape the rapidly encroaching inferno.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «on a balcony of a hillside house in a Los Angeles hillside suburb of red tile roofs below the Hollywood Sign overlooking the street and the burning slope»
  - K2: «on a balcony of a house on the opposite corner of the street in a Los Angeles hillside suburb of red tile roofs below the Hollywood Sign, at the same height, looking diagonally at the street and the burning slope»
  - K3: «on a balcony of a higher hillside house further back in a Los Angeles hillside suburb of red tile roofs below the Hollywood Sign, the whole street, the burning slope and the Hollywood Sign in view»
- Aktif coğrafyalar + simge cümlesi:
  - O1 [ABD] simge: Hollywood Sign · setting «a Los Angeles hillside suburb of red tile roofs below the Hollywood Sign» · satır «The Hollywood Sign stays standing and untouched in the background.»
  - O2 [ABD] simge: summit of Pikes Peak · setting «a Colorado Springs suburb of log houses below snowy Pikes Peak» · satır «The summit of Pikes Peak stays standing and untouched in the background.»
  - O8 [ABD] simge: peak of Mount Rainier · setting «a Washington State town of wooden houses below snowy Mount Rainier» · satır «The peak of Mount Rainier stays standing and untouched in the background.»
  - O9 [ABD] simge: Bixby Bridge · setting «a Big Sur hillside of wooden houses above the coast, Bixby Bridge in the distance» · satır «The Bixby Bridge stays standing and untouched in the background.»
  - O10 [Avrupa] simge: Neuschwanstein Castle · setting «a Bavarian village of wooden chalets below Neuschwanstein Castle» · satır «The Neuschwanstein Castle stays standing and untouched in the background.»
- Pasif coğrafyalar: O3 (simge yapı yok); O4 (simge yapı yok); O5 (aday listesinde Yunan simge yapısı yok); O6 (simge yapı yok (Lizbon köprüsü yanan yamaçla zorlama)); O7 (aday listesinde Şili simge yapısı yok)
- Stil eki: YOK
- Araç ifadeleri: white van

#### hat1:kul (Hat 1)

- Açılış (0-4 sn), 4 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 3:
  - «A pyroclastic cloud races down the volcano’s flank and slams into a village street in Antigua Guatemala of colonial houses below the erupting Volcán de Fuego, Volcán de Agua in the distance. Four villagers, caught in the chaos, immediately dart away, their figures barely visible against the ashen background.»
  - «A pyroclastic cloud races down the volcano’s flank and slams into a village street in Naples, with Mount Vesuvius erupting above the city. Four villagers, caught in the chaos, immediately dart away, their figures barely visible against the ashen background.»
  - «A pyroclastic cloud races down the volcano’s flank and slams into a village street in a Washington State town of wooden houses among firs below the erupting Mount St. Helens. Four villagers, caught in the chaos, immediately dart away, their figures barely visible against the ashen background.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «on a hillside terrace above the village, high vantage looking down over the village street toward the erupting volcano»
  - K2: «on the rooftop terrace of a house on the opposite corner, high vantage looking diagonally toward the erupting volcano»
  - K3: «on a higher hillside terrace further back, high vantage over the whole village and the erupting volcano»
- Aktif coğrafyalar + simge cümlesi:
  - V1 [ABD] simge: Kīlauea · setting «a town of plantation houses and palm trees below Kīlauea on Hawaii's Big Island» · satır «(satır yok: simge patlayan volkanın kendisi)»
  - V2 [ABD] simge: peak of Mount Rainier · setting «a Washington State town of wooden houses among firs below the erupting Mount St. Helens» · satır «Mount Rainier stands untouched far in the distance.»
  - V4 [LatAm] simge: cone of Volcán de Agua · setting «Antigua Guatemala of colonial houses below the erupting Volcán de Fuego, Volcán de Agua in the distance» · satır «The cone of Volcán de Agua stays standing and untouched in the background.»
  - V7 [Avrupa] simge: Mount Vesuvius · setting «Naples, with Mount Vesuvius erupting above the city» · satır «(satır yok: simge patlayan volkanın kendisi)»
- Pasif coğrafyalar: V3 (simge yapı yok); V5 (Cotopaxi patlayan volkanın kendisi olur (simge sağlam kalamaz)); V6 (aday listesinde Sicilya simge yapısı yok)
- Stil eki: YOK
- Araç ifadeleri: yok

#### hat1:sel (Hat 1)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «A waist-high wall of brown muddy floodwater surges into the street. Five people immediately flee from the overpowering surge.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «on a flat rooftop above a dense downtown street»
  - K2: «on the flat rooftop of the building on the opposite corner of the street, at the same height, looking diagonally down the street»
  - K3: «on a higher rooftop further back, the whole flooded street and the St. Louis Cathedral in view»
- Aktif coğrafyalar + simge cümlesi:
  - S1 [ABD] simge: St. Louis Cathedral · setting «a New Orleans district with wide asphalt roads, low wooden and brick houses, power lines, St. Louis Cathedral in the distance» · satır «The St. Louis Cathedral stays standing and untouched in the background.»
  - S3 [ABD] simge: Willis Tower · setting «a Chicago district of brick buildings under elevated train tracks, wide asphalt roads, the Willis Tower on the skyline» · satır «The Willis Tower stays standing and untouched in the background.»
  - S4 [ABD] simge: Empire State Building · setting «a New York district of brownstone houses and yellow cabs, wide asphalt roads, the Empire State Building on the skyline» · satır «The Empire State Building stays standing and untouched in the background.»
  - S5 [Avrupa] simge: Eiffel Tower · setting «a Paris district of cream stone buildings with iron balconies, wide asphalt roads, the Eiffel Tower in the distance» · satır «The Eiffel Tower stays standing and untouched in the background.»
  - S6 [Avrupa] simge: 25 de Abril Bridge · setting «a Lisbon district of tiled houses with yellow trams, wide asphalt roads, the 25 de Abril Bridge in the distance» · satır «The 25 de Abril Bridge stays standing and untouched in the background.»
  - S7 [LatAm] simge: Obelisco · setting «a Buenos Aires district of old stone buildings, wide asphalt roads, the Obelisco in the distance» · satır «The Obelisco stays standing and untouched in the background.»
- Pasif coğrafyalar: S2 (aday listesinde Miami simge yapısı yok)
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: box truck, car, cars, green delivery van, trams, yellow cabs

#### hat1:hortum (Hat 1)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «The tornado makes landfall and crosses the seafront road in a wall of spray and debris. Five people run away from the tornado.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «through an open upper-floor window across from a residential coastal street»
  - K2: «through an open upper-floor window of the building on the opposite corner, at the same height, looking diagonally along the coastal street»
  - K3: «through an open top-floor window of a taller building further back, the whole harbor and the Statue of Liberty in view»
- Aktif coğrafyalar + simge cümlesi:
  - T2 [ABD] simge: Statue of Liberty · setting «a New York harbor waterfront of brick buildings and piers, wide quay road, the Statue of Liberty in the distance» · satır «The Statue of Liberty stays standing and untouched in the background.»
  - T3 [ABD] simge: Golden Gate Bridge · setting «a San Francisco waterfront of pastel houses on the hills, wide quay road, the Golden Gate Bridge in the distance» · satır «The Golden Gate Bridge stays standing and untouched in the background.»
  - T7 [LatAm] simge: Clock Tower gate · setting «a Cartagena harbor of colorful colonial houses with balconies and fishing boats, wide quay road, the Clock Tower gate in the distance» · satır «The Clock Tower gate stays standing and untouched in the background.»
  - T8 [ABD] simge: Diamond Head crater · setting «a Honolulu harbor of low pastel buildings and fishing boats, wide quay road, the Diamond Head crater in the distance» · satır «The Diamond Head crater stays standing and untouched in the background.»
  - T9 [LatAm] simge: El Morro fortress · setting «an Old San Juan harbor of colorful colonial houses and fishing boats, wide quay road, El Morro fortress in the distance» · satır «The El Morro fortress stays standing and untouched in the background.»
- Pasif coğrafyalar: T1 (simge yapı yok); T4 (aday listesinde Florida simge yapısı yok); T5 (hit limanı adsız, simge yapı yok); T6 (aday listesinde Yunan simge yapısı yok)
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: yok

#### hat1:cadde (Hat 1)

- Açılış (0-4 sn), 4 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 3:
  - «A violent tornado sweeps down a palm-lined coastal avenue of Honolulu, low pastel hotels and surf shops, the Diamond Head crater behind, hurling signs, branches and debris along the road. Six people scramble in a panic, sprinting down the sidewalk to escape its furious path.»
  - «A violent tornado sweeps down a palm-lined coastal avenue of Lisbon, tiled buildings and yellow trams, the 25 de Abril Bridge behind, hurling signs, branches and debris along the road. Six people scramble in a panic, sprinting down the sidewalk to escape its furious path.»
  - «A violent tornado sweeps down a palm-lined coastal avenue of Rio de Janeiro, white apartment blocks, the Christ the Redeemer statue on the hill, hurling signs, branches and debris along the road. Six people scramble in a panic, sprinting down the sidewalk to escape its furious path.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «on a high balcony across the street, overlooking the avenue»
  - K2: «on a high balcony of the building on the opposite corner, at the same height, looking diagonally along the avenue»
  - K3: «on a rooftop terrace higher up and further back, overlooking the whole avenue and the Diamond Head crater»
- Aktif coğrafyalar + simge cümlesi:
  - C3 [ABD] simge: Diamond Head crater · setting «Honolulu, low pastel hotels and surf shops, the Diamond Head crater behind» · satır «The Diamond Head crater stays standing and untouched in the background.»
  - C5 [LatAm] simge: Christ the Redeemer statue · setting «Rio de Janeiro, white apartment blocks, the Christ the Redeemer statue on the hill» · satır «The Christ the Redeemer statue stays standing and untouched in the background.»
  - C6 [Avrupa] simge: 25 de Abril Bridge · setting «Lisbon, tiled buildings and yellow trams, the 25 de Abril Bridge behind» · satır «The 25 de Abril Bridge stays standing and untouched in the background.»
  - C7 [ABD] simge: Golden Gate Bridge · setting «San Francisco, the Golden Gate Bridge in the distance» · satır «The Golden Gate Bridge stays standing and untouched in the background.»
- Pasif coğrafyalar: C1 (aday listesinde Miami simge yapısı yok); C2 (simge yapı yok (Hollywood Sign sahil caddesinden görünmez)); C4 (simge yapı yok)
- Stil eki: YOK
- Araç ifadeleri: trams, white van

#### hat1:heyelan (Hat 1)

- Açılış (0-4 sn), 5 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 3:
  - «A massive brown torrent bursts through a drenched Colorado Springs hillside town of log cabins below Pikes Peak, instantly transforming the main street into a churning river.»
  - «A massive brown torrent bursts through a drenched Rio de Janeiro hillside neighborhood of brick houses below the Christ the Redeemer statue, instantly transforming the main street into a churning river.»
  - «A massive brown torrent bursts through a drenched Swiss Alpine village of wooden chalets below the Matterhorn, instantly transforming the main street into a churning river.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «on the high steps at the edge of the village square»
  - K2: «on the balcony of a house on the opposite corner of the village square, at the same height»
  - K3: «on a hillside terrace higher up and further back, the whole village and the summit of Pikes Peak in view»
- Aktif coğrafyalar + simge cümlesi:
  - L1 [ABD] simge: summit of Pikes Peak · setting «a drenched Colorado Springs hillside town of log cabins below Pikes Peak» · satır «The summit of Pikes Peak stays standing and untouched in the background.»
  - L2 [ABD] simge: Hollywood Sign · setting «the drenched Los Angeles hills of stucco houses with red tile roofs below the Hollywood Sign» · satır «The Hollywood Sign stays standing and untouched in the background.»
  - L4 [ABD] simge: peak of Mount Rainier · setting «a drenched Washington State hillside town of gray shingle houses below Mount Rainier» · satır «The peak of Mount Rainier stays standing and untouched in the background.»
  - L5 [Avrupa] simge: Matterhorn · setting «a drenched Swiss Alpine village of wooden chalets below the Matterhorn» · satır «The Matterhorn stays standing and untouched in the background.»
  - L6 [LatAm] simge: Christ the Redeemer statue · setting «a drenched Rio de Janeiro hillside neighborhood of brick houses below the Christ the Redeemer statue» · satır «The Christ the Redeemer statue stays standing and untouched in the background.»
- Pasif coğrafyalar: L3 (simge yapı yok); L7 (aday listesinde And kasabası simge yapısı yok)
- Stil eki: YOK
- Araç ifadeleri: delivery van, pickup truck, school bus, sedan

#### hat1:dalga (Hat 1)

- Açılış (0-4 sn), 5 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 3:
  - «A colossal tidal wave rises behind the row of beachfront apartment blocks across the street in Rio de Janeiro with the Christ the Redeemer statue on the hill and crashes over their roofs into the street.»
  - «A colossal tidal wave rises behind the row of beachfront hotels and surf shops across the street in Waikiki in Honolulu with the Diamond Head crater in the distance and crashes over their roofs into the street.»
  - «A colossal tidal wave rises behind the row of brick shops and diners across the street in a New York harbor street with the Statue of Liberty in the distance and crashes over their roofs into the street.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «a high balcony of a seafront building looking along the street, the balcony railing visible in the foreground»
  - K2: «a high balcony of the building on the opposite corner, at the same height, looking diagonally along the street, the balcony railing visible in the foreground»
  - K3: «a high balcony of a taller building further back, the whole street, the sea and the Statue of Liberty in view, the balcony railing in the foreground»
- Aktif coğrafyalar + simge cümlesi:
  - D1 [ABD] simge: Statue of Liberty · setting «a New York harbor street with the Statue of Liberty in the distance» · satır «The Statue of Liberty stays standing and untouched in the background.»
  - D3 [ABD] simge: Golden Gate Bridge · setting «a San Francisco waterfront street with the Golden Gate Bridge in the distance» · satır «The Golden Gate Bridge stays standing and untouched in the background.»
  - D7 [LatAm] simge: Christ the Redeemer statue · setting «Rio de Janeiro with the Christ the Redeemer statue on the hill» · satır «The Christ the Redeemer statue stays standing and untouched in the background.»
  - D8 [ABD] simge: Diamond Head crater · setting «Waikiki in Honolulu with the Diamond Head crater in the distance» · satır «The Diamond Head crater stays standing and untouched in the background.»
  - D9 [Avrupa] simge: 25 de Abril Bridge · setting «a Lisbon riverfront street with the 25 de Abril Bridge in the distance» · satır «The 25 de Abril Bridge stays standing and untouched in the background.»
- Pasif coğrafyalar: D2 (aday listesinde Miami simge yapısı yok); D4 (simge yapı yok); D5 (sahil kasabasından aday simge yapı görünmez (Big Ben Londra'da)); D6 (aday listesinde Yunan simge yapısı yok)
- Stil eki: VAR (birebir)
- Araç ifadeleri: cars

#### yeni:kum_firtinasi (Kod hikâye)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «From the first frame a towering wall of orange dust, many times taller than the buildings, sweeps across the town toward the camera; ten people in the street run for the doorways as cars switch on their headlights.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «Handheld footage filmed on the rooftop terrace of a building at the end of a wide boulevard, high vantage facing the incoming dust wall; slight hand shake,»
  - K2: «Handheld footage filmed from an upper-floor balcony on the corner of a crossroads, high vantage facing the incoming dust wall; slight hand shake,»
  - K4: «Handheld footage filmed from the top floor of a tall building further back, high vantage over the whole town and the incoming dust wall, the Las Vegas Strip skyline in view; slight hand shake,»
- Aktif coğrafyalar + simge cümlesi:
  - G5 [ABD] simge: Las Vegas Strip skyline · setting «Setting: the desert outskirts of Las Vegas, stucco houses, wide roads and pickup trucks, the Las Vegas Strip skyline in the distance.» · satır «The Las Vegas Strip skyline stays standing and untouched in the background.»
  - G6 [ABD] simge: Reunion Tower · setting «Setting: a Dallas district of low brick shops, wide roads and pickup trucks, Reunion Tower in the distance.» · satır «The Reunion Tower stays standing and untouched in the background.»
  - G8 [Orta Doğu] simge: Burj Khalifa · setting «Setting: Dubai, low desert neighborhood of sand-colored villas and SUVs, with the Burj Khalifa in the background.» · satır «The Burj Khalifa stays standing and untouched in the background.»
- Pasif coğrafyalar: G1 (simge yapı yok (adsız Güneybatı çöl şehri)); G2 (simge yapı yok (Batı Teksas kasabası)); G3 (G5 Las Vegas'a dönüştü (adsız casino silueti)); G4 (simge yapı yok (Kuzey Meksika)); G7 (10 Ara (2): G8 Dubai'ye dönüştü (Mexico City toz fırtınası için zorlama))
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: cars, pickup trucks, suvs

#### yeni:nehir_kopru (Kod hikâye)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «From the first frame a swollen brown river full of tree trunks races under the town's road bridge, already over its banks and pouring into the riverside street; eight people sprint off the bridge toward the camera.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «Handheld footage filmed from the upper floor of a riverside building, high vantage looking at the bridge and the river; slight hand shake,»
  - K2: «Handheld footage filmed from a hillside terrace above the river town, high vantage looking down at the bridge and the Gateway Arch; slight hand shake,»
  - K4: «Handheld footage filmed from the top floor of a building on the opposite bank, same height, looking diagonally at the bridge; slight hand shake,»
- Aktif coğrafyalar + simge cümlesi:
  - G5 [ABD] simge: Gateway Arch · setting «Setting: a St. Louis riverside street with a steel road bridge, the Gateway Arch behind.» · satır «The Gateway Arch stays untouched in the background.»
  - G6 [ABD] simge: peak of Mount Rainier · setting «Setting: a Washington river town with a steel truss bridge below snowy Mount Rainier.» · satır «The peak of Mount Rainier stays untouched in the background.»
  - G7 [Avrupa] simge: Leaning Tower of Pisa · setting «Setting: riverside Pisa with a stone arch bridge, the Leaning Tower of Pisa behind.» · satır «The Leaning Tower of Pisa stays untouched in the background.»
  - G8 [Avrupa] simge: Neuschwanstein Castle · setting «Setting: a Bavarian river town with a stone bridge, Neuschwanstein Castle on the hill.» · satır «The Neuschwanstein Castle stays untouched in the background.»
- Pasif coğrafyalar: G1 (simge yapı yok (adsız Ortabatı kasabası)); G2 (simge köprünün kendisi (Vermont kapalı köprü)); G3 (simge yapı yok (Alman vadi kasabası)); G4 (simge yapı yok (Kuzey İtalya))
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: cars

#### yeni:dolu (Kod hikâye)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «From the first frame a dense curtain of golf-ball-sized hail hammers the street, bouncing high off the asphalt and car roofs; six people sprint for cover holding bags over their heads.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «Handheld footage filmed on a high balcony above the street, high vantage; slight hand shake,»
  - K3: «Handheld footage filmed from the top floor of the building on the opposite corner, at the same height, looking diagonally down the street; slight hand shake,»
  - K4: «Handheld footage filmed from a rooftop terrace higher up and further back, high vantage over the whole street and the Reunion Tower; slight hand shake,»
- Aktif coğrafyalar + simge cümlesi:
  - G5 [ABD] simge: Reunion Tower · setting «Setting: a Dallas street of low brick shops, wide street and pickup trucks, Reunion Tower in the distance.» · satır «The Reunion Tower stays standing and untouched in the background.»
  - G6 [ABD] simge: summit of Pikes Peak · setting «Setting: a Colorado Springs street of brick buildings and pickup trucks, snowy Pikes Peak behind.» · satır «The summit of Pikes Peak stays standing and untouched in the background.»
  - G7 [ABD] simge: Willis Tower · setting «Setting: a Chicago street of brick buildings under elevated train tracks and yellow cabs, the Willis Tower on the skyline.» · satır «The Willis Tower stays standing and untouched in the background.»
  - G8 [Avrupa] simge: Sagrada Família · setting «Setting: a Barcelona street of stone buildings with iron balconies and small cars, the Sagrada Família in the distance.» · satır «The Sagrada Família stays standing and untouched in the background.»
- Pasif coğrafyalar: G1 (G5 Dallas'a dönüştü (adsız Teksas kasabası)); G2 (G6 Colorado Springs'e dönüştü); G3 (simge yapı yok (Kuzey İtalya meydanı)); G4 (G8 Barselona'ya dönüştü (adsız İspanya))
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: bus, car, cars, pickup trucks, yellow cabs

#### yeni:falez (Kod hikâye)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «From the first frame a huge slab of the canyon wall above a lake cracks loose and starts to lean out over the water; twelve tourist boats, each carrying eight people, float right below it.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «Handheld footage filmed from a viewpoint on the opposite cliff top, high vantage looking at the canyon wall and the boats; slight hand shake,»
  - K2: «Handheld footage filmed from the upper deck of a large tour boat anchored further out, high vantage looking at the cliff; slight hand shake,»
  - K3: «Handheld footage filmed from a higher clifftop lookout further back, high vantage over the whole cliff, the boats and the Bixby Bridge; slight hand shake,»
- Aktif coğrafyalar + simge cümlesi:
  - G4 [ABD] simge: Bixby Bridge · setting «Setting: a Big Sur sea cliff above a cove with kayaks and small tour boats, Bixby Bridge in the distance.» · satır «The Bixby Bridge stays standing and untouched in the background.»
  - G5 [ABD] simge: Golden Gate Bridge · setting «Setting: a sea cliff at the edge of San Francisco Bay with tour boats and sailboats, the Golden Gate Bridge in the distance.» · satır «The Golden Gate Bridge stays standing and untouched in the background.»
  - G6 [LatAm] simge: Christ the Redeemer statue · setting «Setting: a granite sea cliff in Rio de Janeiro bay with tour boats, the Christ the Redeemer statue on the far hill.» · satır «The Christ the Redeemer statue stays standing and untouched in the background.»
- Pasif coğrafyalar: G1 (simge yapı yok (Arizona kanyon gölü)); G2 (G4 Big Sur'a dönüştü (adsız Kaliforniya falezi)); G3 (simge yapı yok (Portekiz falezi))
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: yok

#### yeni:yagmur_bombasi (Kod hikâye)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «From the first frame a dark curtain of torrential rain drops out of a single storm cloud onto the lake beside the town and spreads sideways in a wide white wall where it hits the water; eight people on the waterfront run for the buildings.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «Handheld footage filmed from the balcony of a lakeside hotel, high vantage looking at the lake and the waterfront; slight hand shake,»
  - K2: «Handheld footage filmed from a hillside terrace above the lake town, high vantage, the Willis Tower in view; slight hand shake,»
  - K3: «Security camera footage from a camera mounted high on the corner of a lakeside hotel, wide angle, slightly grainy, the lake and the waterfront below;»
  - K4: «Handheld footage filmed from the top floor of a waterfront building across the harbor, same height, looking diagonally at the lake; slight hand shake,»
- Aktif coğrafyalar + simge cümlesi:
  - G4 [ABD] simge: Willis Tower · setting «Setting: the Chicago lakefront with a harbor and boats, the Willis Tower on the skyline.» · satır «The Willis Tower stays standing and untouched in the background.»
  - G5 [ABD] simge: Space Needle · setting «Setting: the Lake Union waterfront in Seattle with houseboats, the Space Needle behind.» · satır «The Space Needle stays standing and untouched in the background.»
  - G6 [Avrupa] simge: Neuschwanstein Castle · setting «Setting: a Bavarian lake town with small boats, Neuschwanstein Castle on the hill.» · satır «The Neuschwanstein Castle stays standing and untouched in the background.»
- Pasif coğrafyalar: G1 (simge yapı yok (Arizona göl kasabası)); G2 (simge yapı yok (Ortabatı göl kasabası)); G3 (simge yapı yok (İtalyan gölü))
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: yok

#### yeni:lav_patlamasi (Kod hikâye)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «From the first frame the volcano right behind the town erupts in tall fountains of glowing lava from its crater, and dark volcanic rocks with glowing cracks are already landing on the street and punching through the roofs; eight people sprint down the street toward the camera.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «Handheld footage filmed on a rooftop terrace across the street, high vantage facing the erupting volcano, the whole volcano visible above the rooftops; slight hand shake,»
  - K2: «Handheld footage filmed from the upper floor of a corner building at a crossroads, high vantage facing the erupting volcano above the rooftops; slight hand shake,»
  - K3: «Handheld footage filmed from a higher hillside terrace further back, over the whole town and the erupting volcano; slight hand shake,»
- Aktif coğrafyalar + simge cümlesi:
  - G1 [ABD] simge: Kīlauea · setting «Setting: a town of plantation houses below Kīlauea on Hawaii's Big Island.» · satır «(satır yok: simge patlayan volkanın kendisi)»
  - G5 [ABD] simge: peak of Mount Rainier · setting «Setting: a Washington town of wooden houses below the erupting Mount St. Helens.» · satır «Mount Rainier stands untouched far in the distance.»
  - G7 [LatAm] simge: Volcán de Agua cone · setting «Setting: colonial Antigua Guatemala below the erupting Volcán de Fuego, Volcán de Agua behind.» · satır «Volcán de Agua stays untouched.»
  - G8 [Avrupa] simge: Mount Vesuvius · setting «Setting: Naples, with Mount Vesuvius erupting above the city.» · satır «(satır yok: simge patlayan volkanın kendisi)»
- Pasif coğrafyalar: G2 (simge yapı yok (Meksika kasabası)); G3 (simge yapı yok (Sicilya)); G4 (simge yapı yok (Güney Şili)); G6 (simge yapı yok (Alaska))
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: pickup truck

#### kasirga (Kod hikâye)

- Açılış (0-4 sn), 8 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 3:
  - «Category 5 hurricane winds and torrential sideways rain hammer a street in a Cartagena street of colonial houses, the Clock Tower gate behind, palm trees bent almost flat, one palm torn out by its roots and hurled across the road, branches, roof sheets and debris flying everywhere in total chaos. Five people struggle along the sidewalk toward the camera, bent double against the wind, clinging to railings, one knocked off his feet by a gust.»
  - «Category 5 hurricane winds and torrential sideways rain hammer a street in a Cartagena street of colonial houses, the Clock Tower gate behind, palm trees bent almost flat, one palm torn out by its roots and hurled across the road, branches, roof sheets and debris flying everywhere in total chaos. Four people struggle along the sidewalk toward the camera, bent double against the wind, clinging to railings, one knocked off his feet by a gust.»
  - «Category 5 hurricane winds and torrential sideways rain hammer a street in a Honolulu street of pastel buildings, Diamond Head crater behind, palm trees bent almost flat, one palm torn out by its roots and hurled across the road, branches, roof sheets and debris flying everywhere in total chaos. Five people struggle along the sidewalk toward the camera, bent double against the wind, clinging to railings, one knocked off his feet by a gust.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «on a high balcony across the street, high vantage, normal lens;»
  - K2: «on a high balcony on the opposite corner, same height, looking diagonally, normal lens;»
  - K3: «on a higher balcony further back over the street and the St. Louis Cathedral, normal lens;»
- Aktif coğrafyalar + simge cümlesi:
  - G7 [ABD] simge: St. Louis Cathedral · setting «a New Orleans street of balconied houses, St. Louis Cathedral behind» · satır «(satır yok)»
  - G8 [ABD] simge: Diamond Head crater · setting «a Honolulu street of pastel buildings, Diamond Head crater behind» · satır «(satır yok)»
  - G9 [LatAm] simge: El Morro fortress · setting «an Old San Juan street of colonial houses, El Morro fortress behind» · satır «(satır yok)»
  - G10 [LatAm] simge: Clock Tower gate · setting «a Cartagena street of colonial houses, the Clock Tower gate behind» · satır «(satır yok)»
- Pasif coğrafyalar: G1 (aday listesinde Florida simge yapısı yok); G2 (Asya (Filipinler)); G3 (simge yapı yok (Meksika Karayipleri)); G4 (Asya (Hindistan)); G5 (aday listesinde Küba simge yapısı yok); G6 (Asya (Japonya))
- Stil eki: YOK
- Araç ifadeleri: car, pickup truck, suv

#### yer_yarilmasi (Kod hikâye)

- Açılış (0-4 sn), 18 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 3:
  - «A city square in Lisbon, lined with tiled facades and tram tracks, the 25 de Abril Bridge behind: a wide, jagged earthquake fissure cuts across the street from left to right in front of the camera, asphalt slabs dropping into it as it keeps widening. From the first frame eight people sprint away from its edges toward the camera.»
  - «A city square in Los Angeles, lined with palm trees, the Hollywood Sign on the hills behind: a wide, jagged earthquake fissure cuts across the street from left to right in front of the camera, asphalt slabs dropping into it as it keeps widening. From the first frame eight people sprint away from its edges toward the camera.»
  - «A city square in Mexico City, lined with colonial stone facades, the Angel of Independence column behind: a wide, jagged earthquake fissure cuts across the street from left to right in front of the camera, asphalt slabs dropping into it as it keeps widening. From the first frame eight people sprint away from its edges toward the camera.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «on the rooftop terrace of a corner building diagonally across the street, facing right»
  - K2: «on the rooftop terrace of a corner building diagonally across the street, facing left»
  - K3: «on a higher rooftop terrace further back, the whole fissure and the 25 de Abril Bridge in view, normal lens;»
- Aktif coğrafyalar + simge cümlesi:
  - C1 [Avrupa] simge: 25 de Abril Bridge · setting «Lisbon, lined with tiled facades and tram tracks, the 25 de Abril Bridge behind» · satır «(satır yok)»
  - C2 [LatAm] simge: Angel of Independence column · setting «Mexico City, lined with colonial stone facades, the Angel of Independence column behind» · satır «(satır yok)»
  - C5 [ABD] simge: Empire State Building · setting «New York, lined with brick buildings and yellow taxis, the Empire State Building behind» · satır «(satır yok)»
  - C7 [ABD] simge: Golden Gate Bridge · setting «San Francisco, lined with painted houses, the Golden Gate Bridge behind» · satır «(satır yok)»
  - C8 [ABD] simge: Space Needle · setting «Seattle, lined with high-rise offices, the Space Needle behind» · satır «(satır yok)»
  - C9 [ABD] simge: Hollywood Sign · setting «Los Angeles, lined with palm trees, the Hollywood Sign on the hills behind» · satır «(satır yok)»
- Pasif coğrafyalar: C3 (simge yapı yok (Napoli)); C4 (Afrika, aday listesinde yok (Cape Town)); C6 (Zürih'ten aday simge yapı görünmez)
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: city bus, taxis, tram

#### baraj (Kod hikâye)

- Açılış (0-4 sn), 5 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 3:
  - «Behind a Colorado Springs neighborhood below snowy Pikes Peak, a towering concrete dam fills the upper half of the frame; from the very first frame a section of its wall bursts open and a wall of muddy brown floodwater pours out, while six people run down the street below past cars parked along the roadside.»
  - «Behind a Los Angeles hillside neighborhood below the Hollywood Sign, a towering concrete dam fills the upper half of the frame; from the very first frame a section of its wall bursts open and a wall of muddy brown floodwater pours out, while six people run down the street below past cars parked along the roadside.»
  - «Behind a small Bavarian town below Neuschwanstein Castle, a towering concrete dam fills the upper half of the frame; from the very first frame a section of its wall bursts open and a wall of muddy brown floodwater pours out, while six people run down the street below past cars parked along the roadside.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «the rooftop terrace of a house in the town, high vantage looking toward the dam»
  - K2: «a hillside road above the town, looking across the rooftops toward the dam and the Matterhorn»
  - K3: «the top floor of a building beside the river at the edge of town, looking up the valley toward the dam»
  - K4: «the top floor of a house on the opposite corner of the street, at the same height, looking diagonally toward the dam»
- Aktif coğrafyalar + simge cümlesi:
  - B1 [Avrupa] simge: Matterhorn · setting «a small mountain town in the Swiss Alps below the Matterhorn» · satır «(satır yok)»
  - B7 [Avrupa] simge: Neuschwanstein Castle · setting «a small Bavarian town below Neuschwanstein Castle» · satır «(satır yok)»
  - B8 [ABD] simge: Hollywood Sign · setting «a Los Angeles hillside neighborhood below the Hollywood Sign» · satır «(satır yok)»
  - B9 [ABD] simge: summit of Pikes Peak · setting «a Colorado Springs neighborhood below snowy Pikes Peak» · satır «(satır yok)»
  - B10 [ABD] simge: peak of Mount Rainier · setting «a small Washington town below snowy Mount Rainier» · satır «(satır yok)»
- Pasif coğrafyalar: B2 (aday listesinde Norveç simge yapısı yok); B3 (Asya (Japonya)); B4 (aday listesinde Kolombiya And simge yapısı yok); B5 (aday listesinde Avusturya simge yapısı yok (Bavyera B7 eklendi)); B6 (aday listesinde Şili simge yapısı yok)
- Stil eki: YOK
- Araç ifadeleri: bus, cars, city bus

#### ates_tahliye:mahalle (Kod hikâye)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «From the first frame the houses right across the street are burning as a wall of flames comes out of the forest behind them; a red fire engine stands in front and four firefighters spray the flames with hoses from the ground while twelve residents flee down the street, parents carrying children.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «Handheld footage filmed from a high balcony right across the street, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.»
  - K2: «Handheld footage filmed from a rooftop terrace right across the street, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.»
  - K3: «Handheld footage filmed from an upstairs window right across the street, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.»
  - K4: «Handheld footage filmed from an upper floor on the opposite corner, same height, looking diagonally, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.»
  - K5: «Handheld footage filmed from a higher rooftop further back, the Hollywood Sign in view, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.»
- Aktif coğrafyalar + simge cümlesi:
  - G6 [ABD] simge: Hollywood Sign · setting «Setting: a Los Angeles hillside suburb, the Hollywood Sign behind.» · satır «(satır yok)»
  - G7 [ABD] simge: summit of Pikes Peak · setting «Setting: a Colorado Springs suburb among pines, Pikes Peak behind.» · satır «(satır yok)»
  - G8 [ABD] simge: peak of Mount Rainier · setting «Setting: a Washington town among firs, Mount Rainier behind.» · satır «(satır yok)»
  - G9 [Avrupa] simge: Neuschwanstein Castle · setting «Setting: a Bavarian village, Neuschwanstein Castle on the hill.» · satır «(satır yok)»
- Pasif coğrafyalar: G1 (simge yapı yok (Kaliforniya banliyösü; G6 Los Angeles eklendi)); G2 (aday listesinde Portekiz köyü simge yapısı yok); G3 (aday listesinde Avustralya yok); G4 (simge yapı yok (Yunan banliyösü)); G5 (aday listesinde Kanada yok)
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: car, cars

#### ates_tahliye:heli (Kod hikâye)

- Açılış (0-4 sn), 1 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 1:
  - «From the first frame the houses right across the street are burning; a red fire engine stands in front and four firefighters spray them with hoses. A red-and-white helicopter comes in low with a water bucket on a steel cable and empties it onto a burning roof; where the water hits, the flames go out. Six residents run below.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «Handheld footage filmed from a high balcony right across the street, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.»
  - K2: «Handheld footage filmed from a rooftop terrace right across the street, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.»
  - K3: «Handheld footage filmed from an upstairs window right across the street, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.»
  - K4: «Handheld footage filmed from an upper floor on the opposite corner, same height, looking diagonally, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.»
  - K5: «Handheld footage filmed from a higher rooftop further back, the Hollywood Sign in view, high vantage facing the burning houses; slight hand shake, the camera stays fixed, never descending, never pans, turns or follows; one continuous shot, no zoom, no cuts.»
- Aktif coğrafyalar + simge cümlesi:
  - G6 [ABD] simge: Hollywood Sign · setting «Setting: a Los Angeles hillside suburb, the Hollywood Sign behind.» · satır «(satır yok)»
  - G7 [ABD] simge: summit of Pikes Peak · setting «Setting: a Colorado Springs suburb among pines, Pikes Peak behind.» · satır «(satır yok)»
  - G8 [ABD] simge: peak of Mount Rainier · setting «Setting: a Washington town among firs, Mount Rainier behind.» · satır «(satır yok)»
  - G9 [Avrupa] simge: Neuschwanstein Castle · setting «Setting: a Bavarian village, Neuschwanstein Castle on the hill.» · satır «(satır yok)»
- Pasif coğrafyalar: G1 (simge yapı yok (Kaliforniya banliyösü; G6 Los Angeles eklendi)); G2 (aday listesinde Portekiz köyü simge yapısı yok); G3 (aday listesinde Avustralya yok); G4 (simge yapı yok (Yunan banliyösü)); G5 (aday listesinde Kanada yok)
- Stil eki: VAR (hit'in kendi ifadesi: "Everything moves in real time, never in slow motion, people run at full speed")
- Araç ifadeleri: cars

#### dalga24 (Kod hikâye)

- Açılış (0-4 sn), 18 varyant (coğrafya/yerleşime göre yer tutucu dolar); ilk 3:
  - «A colossal tidal wave rises behind the harbor-front buildings lining the harbor square across the street in Copacabana in Rio of white high-rises, the Christ the Redeemer statue behind, wide seafront road and crashes over their roofs into the street.»
  - «A colossal tidal wave rises behind the harbor-front buildings lining the harbor square across the street in Old San Juan of colorful colonial houses, El Morro fortress behind, wide seafront road and crashes over their roofs into the street.»
  - «A colossal tidal wave rises behind the harbor-front buildings lining the harbor square across the street in Waikiki in Honolulu of hotels and palm trees, Diamond Head crater behind, wide seafront road and crashes over their roofs into the street.»
- Aktif kameralar (ilk aktif coğrafyayla biçimlenmiş):
  - K1: «a high balcony of a seafront building looking along the street, the balcony railing visible in the foreground»
  - K2: «a rooftop terrace on the opposite corner, same height, looking diagonally along the seafront road, the terrace railing visible in the foreground»
  - K3: «a high rooftop on a street running down to the sea, looking straight down the street toward the water, the rooftop railing visible in the foreground»
  - K4: «a higher rooftop further back over the whole seafront and the 25 de Abril Bridge, the rooftop railing visible in the foreground»
- Aktif coğrafyalar + simge cümlesi:
  - D7 [Avrupa] simge: 25 de Abril Bridge · setting «the Lisbon riverfront of tiled houses and trams, the 25 de Abril Bridge behind, wide seafront road» · satır «(satır yok)»
  - D8 [LatAm] simge: El Morro fortress · setting «Old San Juan of colorful colonial houses, El Morro fortress behind, wide seafront road» · satır «(satır yok)»
  - D9 [ABD] simge: Diamond Head crater · setting «Waikiki in Honolulu of hotels and palm trees, Diamond Head crater behind, wide seafront road» · satır «(satır yok)»
  - D10 [ABD] simge: Statue of Liberty · setting «the Lower Manhattan waterfront of brick buildings, the Statue of Liberty behind, wide seafront road» · satır «(satır yok)»
  - D11 [ABD] simge: Golden Gate Bridge · setting «the San Francisco bayfront of painted houses, the Golden Gate Bridge behind, wide seafront road» · satır «(satır yok)»
  - D12 [LatAm] simge: Christ the Redeemer statue · setting «Copacabana in Rio of white high-rises, the Christ the Redeemer statue behind, wide seafront road» · satır «(satır yok)»
- Pasif coğrafyalar: D1 (aday listesinde Portekiz sahil kasabası simgesi yok (Lizbon D7 eklendi)); D2 (simge yapı yok (genel Karayip kasabası; San Juan D8 eklendi)); D3 (aday listesinde Avustralya yok); D4 (simge yapı yok (Meksika Pasifik kasabası)); D5 (simge yapı yok (Yunan adası)); D6 (simge yapı yok (Körfez kasabası))
- Stil eki: VAR (birebir)
- Araç ifadeleri: cars, trams

### 1.3 views() dışında kalıp menüde düğmesi duran modlar

Bunlar 10 Ara kamera/simge kuralının görünümüne (views) hiç girmemiş: simge alanı yok, kamera tek/sabit hit kamerası. Talimat bu modları adıyla saymıyor; Aşama 10 diff listesi dışında kaldıkları için metinlerine dokunulmadı (karar Bahadır'ın, bkz. açık kararlar).

| Menü yolu | Anahtar | Açılış varyantı | Kamera noktaları | Coğrafya kodları | Stil satırı (40 tohum) | Araç | Açılış kapısı |
|---|---|---|---|---|---|---|---|
| 🌋 Kül bulutu → ⭐ Hit kalıbı · Yaklaşma | kul_yaklasma | 10 | Hillside terrace facing the erupting volcano; Rooftop terrace facing the erupting volcano | V2, V3, V4, V5, V6 | 40/40 | parked car, pickup truck, small bus | rises |
| 🔥 Orman yangını → ⭐ Hit kalıbı · Yaklaşma | orman_yaklasma | 10 | Balcony of a hillside house; Embankment above the village road | R2, R3, R4, R5, R6 | 40/40 | SUV, pickup truck, white van | temiz |
| 🚁 Helikopter → ⭐ Hit kalıbı · Yaklaşma | heli_yaklasma | 12 | Balcony of a hillside house; Embankment above the village road | L1, L2, L3, L4, L5, L6 | 0/40 | SUV, pickup truck, white van | rises |
| 🌪️ Hortum karaya vurur → ⭐ Hit kalıbı · Yaklaşma (hortum) | hortum_yaklasma | 10 | Beachfront promenade; Downtown city center; Residential coastal district | G1, G2, G4, G5, G6 | 40/40 | SUV, delivery van, pickup truck | temiz |
| 🌪️ Hortum cadde → ⭐ Hit kalıbı · Yaklaşma (cadde) | cadde_yaklasma | 10 | High balcony over a downtown avenue; High balcony over a high-rise avenue; Upper-floor balcony over a residential avenue | G2, G3, G4, G5, G6 | 0/40 | SUV, pickup truck, white van | temiz |
| 🔥 Ateş hortumu → ⭐ Hit kalıbı (orman kenarı) | hit:forest_edge | 10 | High balcony at the edge of a wooded neighborhood; Rooftop terrace above a wooded residential area | - | 40/40 | SUV, delivery truck, pickup truck, white van | temiz |
| 🔥 Ateş hortumu → ⭐ Hit kalıbı (ağaçlı cadde) | hit:tree_street | 11 | High balcony over a tree-lined residential street; Upper-floor terrace above a street of houses | - | 40/40 | SUV, delivery truck, pickup truck, white van | temiz |
| 🔥 Ateş hortumu → ⭐ Hit kalıbı (köy/orman) | hit:village_woods | 11 | High balcony of a village house; Hillside terrace above a village | - | 40/40 | SUV, delivery truck, pickup truck, white van | temiz |

- kul_yaklasma kapıya takılan açılış (örnek, tam metin): «A tall cone volcano rises above the far end of the street in a town of pastel colonial houses and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Three people run up the street below, away from the cloud. Ash rains down from the very first frame.»
- heli_yaklasma kapıya takılan açılış (örnek, tam metin): «Wildfire is burning through a Canadian lakeside town of log houses below snowy peaks, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Four people run below.»

Normal (GPT'li) olaylar: açılışı her üretimde GPT yazar ya da kod yedeği; sabit açılış cümlesi, simge alanı ve kamera listesi yok. Menüdeki aktif olaylar ve 40 tohumda gözlenen kamera noktası sayısı:

- Avalanche crashes down onto a ski lodge: açılış varyantı 23, kamera noktası 3, stil satırı 40/40
- Avalanche rips through a pine forest into a valley: açılış varyantı 20, kamera noktası 2, stil satırı 40/40
- Avalanche slams into a mountain village: açılış varyantı 21, kamera noktası 2, stil satırı 40/40
- Earthquake collapses an apartment block: açılış varyantı 23, kamera noktası 2, stil satırı 40/40
- Fire tornado tears across a burning roadside: açılış varyantı 27, kamera noktası 6, stil satırı 40/40
- Firefighting helicopter drops water on the flames racing toward a hillside neighborhood: açılış varyantı 21, kamera noktası 2, stil satırı 40/40
- Flash flooding in city streets: açılış varyantı 17, kamera noktası 4, stil satırı 40/40
- Meteor slams into the sea off the coast: açılış varyantı 19, kamera noktası 3, stil satırı 40/40
- Mud and debris torrent tears through a hillside village: açılış varyantı 15, kamera noktası 3, stil satırı 40/40
- Mudslide pours down a hillside street: açılış varyantı 19, kamera noktası 2, stil satırı 40/40
- Pyroclastic cloud races down into a village street: açılış varyantı 17, kamera noktası 2, stil satırı 40/40
- Rain-soaked slope collapses onto a roadside: açılış varyantı 22, kamera noktası 2, stil satırı 40/40
- Tidal wave surges over a coastal city street: açılış varyantı 11, kamera noktası 3, stil satırı 40/40
- Tornado crosses a marina quay: açılış varyantı 2, kamera noktası 1, stil satırı 40/40
- Tornado making landfall: açılış varyantı 14, kamera noktası 3, stil satırı 40/40
- Tornado sweeps down a coastal avenue: açılış varyantı 23, kamera noktası 3, stil satırı 40/40
- Tornado tears past the Statue of Liberty into Battery Park: açılış varyantı 12, kamera noktası 2, stil satırı 40/40
- Volcanic bombs slam into a village street: açılış varyantı 15, kamera noktası 2, stil satırı 40/40
- Wall of flames sweeps into a hillside neighborhood: açılış varyantı 17, kamera noktası 2, stil satırı 40/40

### 1.4 (a) Kamera neden aynı gelebiliyor (koddan)

- Seçim her üretimde yeniden yapılıyor (`build_scene` → `pick`), ama tekrar önleme yalnız **tamamlanmış son 1
  üretime** bakıyor: `core/kamera_simge.py` `CAMERA_BLOCK = 1`, `camera_pool()` yalnız `last_camera(hist)`'i eler.
  Hat 1 (`core/hat1.py` `CAMERA_BLOCK = 1`), kasırga (`KASIRGA_CAMERA_BLOCK = 1`), ateş tahliye (`CAMERA_BLOCK = 1`),
  yer yarılması v9 / baraj v5 / dalga24 v2 (`skeleton_camera_filter`, aynı kural). Yeni kategoriler K'yi "son
  len(K)-1" ile döndürüyor (3 kamerada son 2).
- Anahtar **mod başına**: geçmiş Notion "Eksenler"den o modun olayı + `mod` + `surum` ile süzülüyor
  (`h1.history`, `hp.div_history`). Global değil.
- **Re-roll mevcut kamerayı elemiyor.** Re-roll = ✋ Onay'da ❌ İptal, sonra yeniden /uret. İptal kaydı "❌ İptal"
  durumunda kalır ve geçmişe sayılmaz (doğru), ama iptal edilen Onay'ın kamerası hiçbir yerde tutulmuyor. Bu yüzden
  aynı kamera hemen tekrar gelebiliyor. Yeni kategorilerde `_LAST_ONAY` var ama yalnız orta/finali eliyor, kamerayı
  değil. Hat 1, kasırga, yer yarılması, baraj, tahliye, dalga24'te re-roll hafızası hiç yok.
- Havuz daralınca kural düşüyor: `camera_pool()` aday kalmazsa önce "önceki kamera serbest", sonra listenin tamamı.
  Hat 1'de 230 kelime / 1400 karakter süzgecinden (`fits`) sonra 1-2 kamera kalan birleşimlerde önceki kamera
  serbest kalıyor.
- Notion okunamazsa geçmiş süreç hafızası (`_MEMORY`); bot yeniden başlayınca boş, ilk üretimde eleme yok.

### 1.5 (b) Hindistan coğrafyası içeren modlar

| Mod | Kod | Metin | Durum (değişiklik öncesi) |
|---|---|---|---|
| ⭐ Hit kalıbı · Yaklaşma (hortum) | `YAKLASMA_HORTUM` G6 | "an Indian harbor town of Portuguese-style houses" | **aktif, menüde** |
| ⭐ Hit kalıbı · Yaklaşma (cadde) | `YAKLASMA_CADDE` G6 | "an Indian seaside town of low pastel buildings" | **aktif, menüde** |
| ❄️ Donduran fırtına | `DONMA_FIRTINA` G6 | "a Mumbai street of old colonial buildings" | mod menüde değil (3 Ara) |
| 🌀 Kasırga | `KASIRGA` G4 | "an Indian coastal town of old concrete buildings" | pasif (10 Ara) |

views() içindeki kod hikâyeli modlarda Hindistan yok.

### 1.6 (c) "school bus" geçen ABD dışı coğrafyalar

- ⭐ Hit kopyası (köy çamur akıntısı) `hat1:heyelan`: araç ekseni `("pickup truck", "delivery van", "sedan",
  "school bus")` coğrafyadan bağımsız. ABD dışı aktif coğrafyalar **L5 İsviçre Alp köyü** ve **L6 Brezilya (Rio)**
  ile "school bus" birleşimi üretilebiliyor.
- `HIT_KOPYA_KUL_VEHICLES` V5 "old pickups and a painted school bus" (eski ⭐ Hit kopyası kül bulutu v8, menüde
  değil; Hat 1 kül bulutu bu tabloyu kullanmıyor).

### 1.7 (d) Rio heyelan coğrafya metni (tam hali)

`core/hat1.py` heyelan L6 "Brezilya yamaç mahallesi":
«a drenched Rio de Janeiro hillside neighborhood of brick houses below the Christ the Redeemer statue»
(simge: Christ the Redeemer statue; satır: «The Christ the Redeemer statue stays standing and untouched in the
background.»)


---

## 2. Yapılanlar (Aşama 2-9)

### 2.1 Aşama 2: ilk saniye aksiyonu

- **2a açılış kapısı** `core/acilis_kapisi.py`: rise/rises/rising, build/builds/building up, approach*, form*,
  begin(s), start(s), gather(s), slowly. Tireli birleşikler sayılmaz ("high-rise", "low-rise"). Seviye: Hat 1 ve
  Hit kopyası / eski hit kalıbı modlarında **uyarı** (açılış değişmez, listelenir), diğer modlarda ve `hat1:dalga`'da
  **hata** (Kie öncesi `issues()` reddeder). Test: `tests/test_opening_verbs.py`.
- **2b dalga**: Hat 1 dalga açılışı onaylı cümleyle değişti (yer tutucular aynı). Kapı dalga için "hata".
- Kapının hata seviyesi gereği **dalga24 v2 A1** de aynı ilk kare cümlesine geçti ("rises" vardı) ve **🪨 falez**
  açılışı "starts" yerine "cracks loose and is already leaning out over the water" oldu. Bu ikisi talimatta adıyla
  yazmıyor; 2a'nın "diğer modlarda hata" kuralının zorunlu sonucu (karar notu).
- **2c stil satırı** "Real time, never slow motion, people run at full speed." orman, kül bulutu, cadde, heyelan ve
  volkan bombası Hat 1 eklerine (olumsuz kısıtlardan önce). ateş, sel, hortum, dalga'da aynı anlamlı satır zaten
  vardı ("Everything moves in real time, never in slow motion, people run at full speed."), ikinci kez eklenmedi.

### 2.2 Aşama 3: simge yapı

- **3b** simge satırı: «The {LANDMARK} stands close and large right behind the action, filling a large part of the
  background, clearly recognizable, standing and untouched.» Coğrafya metinlerinde "in the distance" → "right
  behind", "on the far hill" → "on the hill right behind" (eski metinler `eski_16ara` alanında).
- **Eski satırda kalan modlar** (`kamera_simge.LANDMARK_ESKI_MODLAR`, gerekçeli; yeni satır bu modlarda 230 kelimeye
  sığmıyor ya da kamera dönüşümünü bozuyor): 🌀 Kasırga, 🌍 Yer yarılması, 💧 Baraj, 🚁 Helikopter tahliyesi,
  🌉 Nehir taşkını. Karar senin: bu modlarda hikâye kısaltılırsa yeni satıra geçebilir.
- **3c** öncelikli coğrafyalar eklendi: sel S8 St. Louis (Gateway Arch), S9 Seattle (Space Needle), S10 Mexico City
  (Angel of Independence); hortum T10 Seattle, T11 Rio (Sugarloaf); dalga D10 Seattle. Hindistan pasif:
  Hortum Yaklaşma G6, Cadde Yaklaşma G6, Donduran fırtına G6 (Kasırga G4 zaten pasifti).
- **3d** Rio: "colorful painted concrete houses stacked up the hillside". ABD dışında "school bus" → "city bus"
  (heyelan L5 İsviçre, L6 Rio).

### 2.3 Aşama 4: kamera

- **4a** kamera her /uret ve re-roll'da yeniden seçilir; son 2 üretimin kamerası (iptaller sayılmaz) + re-roll'un o
  anki kamerası (son ✋ Onay) elenir. Hat 1'de kamera birincil eksen: önce izinli kameralar, coğrafya/beat/araç onlara
  sığacak şekilde seçilir. 40 tohum testi: `tests/test_birlesik_16ara.py` (tüm aktif modlar; art arda aynı kamera
  yok, Hat 1'de son 2 de yok, iptal edilen Onay'ın kamerası re-roll'da gelmez).
- **Çatışma (karar notu):** 2 kameralı modlarda (🆕 Yeni modları, Kasırga, Yer yarılması) "re-roll kamerasını ele"
  ile "son üretimin kamerasını ele" aynı anda tutamıyor. Son üretim önce geliyor (yoksa son paylaşılan videonun
  iskeleti aynen tekrar edebiliyordu, denemede görüldü). Hat 1'de 4 kamera var, iki kural birlikte tutuyor. Öneri:
  bu modlara da bir yakın kamera eklemek.
- **4b** uzak/geniş K3 tipi kameralar pasif: Hat 1 K3 (tüm modlar), falez K3, kum K4, nehir K2, dolu K4, yağmur K2,
  Kasırga K3, Yer yarılması K3, Baraj K2, Mahalle tahliyesi K5, dalga24 v2 K4.
- **4c** her aktif Hat 1 modunda 2 yakın, yüksek, sabit kamera: K4 "third-floor balcony right across the street",
  K5 "flat rooftop of the corner building right beside it". Bütçe ve sahne gereği metin farkları: ateş kısaltılmış,
  kül bulutunda "terrace", hortumda pencere ("third-floor window", "top-floor window of the corner building"; hortum
  hit kamerası da pencere), heyelanda "corner house". İkinci kat ve yer seviyesi yok.
- **4d** `kamera_simge.REJECTED_PAIRS` (mod, kamera, coğrafya), şimdilik boş; test elemeyi doğruluyor.

### 2.4 Aşama 5: Telegram kamera menüsü (Hat 1)

/uret → kategori → Hat 1 modu → coğrafya → **kamera** (Hit kamerası, Karşı köşe, Balkon, Köşe çatı + 🎲 Rastgele +
🔙 Geri). Son kullanılan kameranın yanında "✓ son" (Notion geçmişi, okunamazsa süreç hafızası). Seçilen kamera
re-roll'da korunur; 🎲 Rastgele 4a kuralıyla. Onay metninde "Kamera:" satırı. Diğer kod hikâyeli modlarda menü yok
(kapsam: Hat 1).

### 2.5 Aşama 6: kredi ve kayıt

- **6a** ✋ Onay mesajında «💳 Kie kredisi: X (bu video ~175,5)»; X < 175,5 ise «⚠️ Kredi yetersiz». Değer üretim
  başında zaten okunan `KieClient.get_credit()` (GET `{base}/chat/credit`, ücretsiz) sonucudur; Onay için ek çağrı
  yok. Okunamazsa «okunamadı».
- **6b** Onay'da «💾 Kaydet»: tam prompt + hikâye + stil eki + mod + coğrafya + kamera + tarih (`core/kayitli.py`).
- **6c** Otomatik kayıt: Kie içerik filtresi / preflight reddi, Kie zaman aşımı ve beklenmeyen hata. Kullanıcı
  iptali kaydedilmez.
- **6d** /kayitli: son 10 kayıt düğme olarak; seçilen prompt önce gösterilir, «✅ Onay'a getir» ile yeni bir ✋ Onay
  açılır (Onay ayarı kapalı olsa da zorla açık). Prompt kayıttakiyle bayt bayt aynı değilse Kie öncesi reddedilir.
- **Açık karar (önemli):** kayıtlar `data/kayitli_promptlar.json` dosyasında (git'e girmez). Railway'de volume yoksa
  her deploy'da sıfırlanır. Kalıcı olsun istersen ya Railway volume bağlanıp `KAYITLI_PROMPT_PATH` ona gösterilir ya
  da Notion'a ayrı bir "Kayıtlı prompt" tablosu açılır.

### 2.6 Aşama 7: volkan bombası

- **7a** ⭐ Hit kopyası (volkan bombası) Hat 1 modu `h1b`, volkan kategorisinde kül bulutunun altında. Hit prompt
  **Notion üretim kaydı 3f5d048d-625e-818e-9dbe-fc3ea785d84e** (10 Eki 02:06 UTC, R4+T2) metnidir;
  `reports/hat1_hitler_2026-12-09.md` ve `dashboard_data/notion_runs.json` ile bayt bayt aynı (test kilitli). Kayıttaki
  izlenme 1.364.179 (IG+FB); talimattaki "~2M" ile fark var, video aynı (10 Eki paylaşımı).
  Değişen yalnız: coğrafya yuvası, kamera yuvası (K1 hit'in kendi ifadesi; K2/K4/K5), kamera kuralı ("eye level" →
  "high vantage", "pans to follow" → "never pans, turns or follows") ve 2c stil satırı. Coğrafyalar: Hawaii
  (Kīlauea), Washington (St. Helens), Napoli (Vezüv), Antigua (Volcán de Agua). En uzun 196 kelime.
- **7b** 🌋 Lav patlaması v2 pasif (`yk.MODES_PASIF`), menüden çıktı, kodu duruyor.

### 2.7 Aşama 8: yağmur bombası

Açılış talimattan aynen + somut kaçış hedefi: «Eight people sprint into the building across the street.» M3 «…as
four people run into the hotel.» Yasak: column, funnel, spinning, rotating, vortex, twister (kod kapısı
`YAGMUR_YASAK_RX`, tüm prompt'ta; test). Birebir açılıştaki "explodes outward" suyun yayılması, patlama kelime
kapısından muaf. Bütçe için eski ek cümle ("It is a rain downburst…") çıktı (yasak artık kod kapısında). 72 birleşim.

### 2.8 Aşama 9: Hat 2

Ana menüde «🆕 Hat 2» → «🧊 DOLU · YEŞİL SUPERCELL» → onay metni → ✅ Üret (`core/hat2.py`). Hikâye ve kamera
cümlesi talimattan aynen; stil eki Hat 1 ile aynı içerik (gündelik kıyafetli siviller, ham doğal ışık, gerçek zaman,
okunur yazı yok, Gateway Arch dokunulmaz). **214 kelime / 1221 karakter, sınıra sığıyor.** Kie öncesi birebir,
limit, kamera sabitlik ve açılış kapısı denetimi.

### 2.9 Testlerin ortaya çıkardığı ek düzeltmeler

- `core/yy_v9.py` build_scene'de `ks` içe aktarması eksikti (bu çalışmada eklenen satır); Yer yarılması üretimi
  çökerdi. 40 tohum testi yakaladı, düzeltildi.
- Kül bulutu Hat 1: Rainier (V2, uzak simge) pasif olunca "en az yarısı ABD" bozuldu; Washington V8 olarak geri geldi
  (simge patlayan St. Helens'in kendisi). Antigua (kül V4) ve Sintra (ateş A10) yeni simge satırıyla hiçbir kamerada
  sığmadığı için gerekçeli pasif.
- 🆕 Yeni: yedek ışık seçiminde son ışık önce elenir; re-roll'da M/F çiftini değiştirebilen kamera öne alınır.

### 2.10 Kapının yakalayıp DEĞİŞTİRMEDİĞİ açılışlar (uyarı seviyesi, tam metin)

Aktif Hat 1 modlarının hiçbirinde açılış yakalanmadı (dalga 2b ile düzeldi). Yakalananlar eski hit kalıbı (Yaklaşma) modları; talimat gereği dokunulmadı:

**⭐ Hit kalıbı · Yaklaşma (kül bulutu)** (`kul_yaklasma`, uyarı, 10 farklı açılış, değiştirilmedi):

- [rises] «A tall cone volcano rises above the far end of the street in a town of pastel colonial houses and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Three people run up the street below, away from the cloud. Ash rains down from the very first frame.»
- [rises] «A snow-capped cone volcano rises above the far end of the street in a town of tiled-roof Japanese houses and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Four people run up the street below, away from the cloud. Ash rains down from the very first frame.»
- [rises] «A perfectly cone-shaped volcano rises above the far end of the street in a town of concrete houses with tin roofs and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Three people run up the street below, away from the cloud. Ash rains down from the very first frame.»
- [rises] «A snow-capped Andean volcano rises above the far end of the street in a town of colorful wooden houses and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Four people run up the street below, away from the cloud. Ash rains down from the very first frame.»
- [rises] «A snow-capped cone volcano rises above the far end of the street in a town of tiled-roof Japanese houses and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Three people run up the street below, away from the cloud. Ash rains down from the very first frame.»
- [rises] «A steep green volcano rises above the far end of the street in a village of tin-roofed houses among palm trees and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Four people run up the street below, away from the cloud. Ash rains down from the very first frame.»
- [rises] «A snow-capped Andean volcano rises above the far end of the street in a town of colorful wooden houses and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Three people run up the street below, away from the cloud. Ash rains down from the very first frame.»
- [rises] «A steep green volcano rises above the far end of the street in a village of tin-roofed houses among palm trees and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Three people run up the street below, away from the cloud. Ash rains down from the very first frame.»
- [rises] «A tall cone volcano rises above the far end of the street in a town of pastel colonial houses and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Four people run up the street below, away from the cloud. Ash rains down from the very first frame.»
- [rises] «A perfectly cone-shaped volcano rises above the far end of the street in a town of concrete houses with tin roofs and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Four people run up the street below, away from the cloud. Ash rains down from the very first frame.»

**⭐ Hit kalıbı · Yaklaşma (helikopter)** (`heli_yaklasma`, uyarı, 12 farklı açılış, değiştirilmedi):

- [rises] «Wildfire is burning through a Canadian lakeside town of log houses below snowy peaks, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Four people run below.»
- [rises] «Wildfire is burning through a Swiss lakeside village of wooden chalets below the Alps, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Four people run below.»
- [rises] «Wildfire is burning through a Greek lakeside village of whitewashed houses and olive trees, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Three people run below.»
- [rises] «Wildfire is burning through an Australian lakeside town of weatherboard houses among eucalyptus, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Three people run below.»
- [rises] «Wildfire is burning through an Australian lakeside town of weatherboard houses among eucalyptus, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Four people run below.»
- [rises] «Wildfire is burning through a lakeside mountain town of wooden cabins among tall pines, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Three people run below.»
- [rises] «Wildfire is burning through a lakeside mountain town of wooden cabins among tall pines, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Four people run below.»
- [rises] «Wildfire is burning through an Italian lakeside town of terracotta villas and cypress trees, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Four people run below.»
- [rises] «Wildfire is burning through an Italian lakeside town of terracotta villas and cypress trees, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Three people run below.»
- [rises] «Wildfire is burning through a Canadian lakeside town of log houses below snowy peaks, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Three people run below.»
- [rises] «Wildfire is burning through a Swiss lakeside village of wooden chalets below the Alps, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Three people run below.»
- [rises] «Wildfire is burning through a Greek lakeside village of whitewashed houses and olive trees, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Four people run below.»

Hata seviyesinde yakalananlar yalnız pasif/eski sürümler (dalga24 v1, yer yarılması v4/v5/v6; "rising" orada coğrafya tasviri). Aktif modlarda hata yok.

---

## 3. Kapanış soruları (push öncesi)

### 3.1 Kasırga neden yeni 16 Ara kayıt dosyası aldı?

- Kasırgayı etkileyen tek değişiklik **4b: K3 kamerası pasif** ("higher balcony further back… Clock Tower gate", geniş
  ve uzak). Hindistan/Asya pasifliği kasırgayı **etkilemedi**: G1-G6 (Hindistan G4 ve Filipinler G2 dahil) 10 Ara'dan
  beri zaten pasif, aktif coğrafyalar simgeli kıyı şehirleri.
- 40 tohum karşılaştırması: 11/40 farklı, **11'inin hepsi yalnız kamera** (K3 → K1 ya da K2). Hikâye, kişi, araç,
  O/F beat'i, coğrafya, simge satırı aynı. Kasırga eski simge satırında kalıyor (`LANDMARK_ESKI_MODLAR`).
- Prompt'ta değişen tek cümle kamera cümlesi:
  önce «Handheld footage shot by a person standing on a higher balcony further back over the street and the Clock
  Tower gate, normal lens; …» → sonra «Handheld footage shot by a person standing on a high balcony across the street,
  high vantage, normal lens; …» (gerisi bayt bayt aynı).
- Sığan birleşim 418 → 288 (K3'lü birleşimler düştü). 10 Ara kayıt dosyası ve sabiti silinmedi, doğrulanmaya devam
  ediyor; canlı kayıt yeni `tests/fixtures/kasirga_ks_runs_40_16ara.json`.

### 3.2 Rio heyelan ve "city bus"

- Evet: L6 metni «…hillside neighborhood of brick houses…» → «…hillside neighborhood of **colorful painted concrete
  houses stacked up the hillside**…» (eski metin `eski_16ara` alanında).
- Evet: araç ekseni coğrafyaya bağlandı (`h1.vehicles`). ABD coğrafyaları (L1-L4) «school bus»; ABD dışı L5 İsviçre ve
  L6 Rio «city bus» (L7 Kolombiya pasif, o da city bus). 40 tohumda "school bus" yalnız 7 kez ve yalnız ABD
  coğrafyalarında (Los Angeles, Washington); diğer Hat 1 modlarında hiç geçmiyor.
- Örnek Rio prompt'u (L6, kamera K1, araç city bus, 211 kelime / 1309 karakter):

```
A massive brown torrent bursts through a drenched Rio de Janeiro hillside neighborhood of colorful painted concrete houses stacked up the hillside below the Christ the Redeemer statue, instantly transforming the main street into a churning river. Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked city bus, chaos still unfolding. Handheld footage shot by a person standing on the high steps at the edge of the village square, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera; all people stay at middle or far distance. The Christ the Redeemer statue stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched.
```

### 3.3 Volkan bombası prompt'unun kaynağı

Bulundu, mod eklendi. Kaynak: **Notion üretim kaydı `3f5d048d-625e-818e-9dbe-fc3ea785d84e`** (10 Eki 2026 02:06 UTC,
olay Volcanic bombs, R4+T2). Aynı metin repoda iki yerde, ikisi de **commit 0234f5a** ("Hat 1: Hit kopyası dondurma +
Aşama 0 raporu") ile girmiş: `reports/hat1_hitler_2026-12-09.md` ve `dashboard_data/notion_runs.json`. Kodda
`HIT_BOMBA` bu metinle bayt bayt aynı, test (`TestBomba.test_hit_verbatim_from_record`) rapordaki metinden okuyup karşılaştırıyor.
Not: kayıttaki izlenme 1.364.179; talimattaki "~2M" ile birebir değil, tarih ve olay tutuyor.

### 3.4 Kie bakiye uç noktası ve Onay görünümü

- Var: `infrastructure/kie_client.py` `KieClient.get_credit()` → `GET {KIE_BASE_URL}/chat/credit`, ücretsiz sorgu,
  `data` alanını döner. Bu çalışmada canlı çağrılmadı (talimat: Kie çağrısı yok); uç nokta önceden üretim başında
  kullanılıyordu (`meta["credit_before"]`). Onay bu değeri kullanır, **ek çağrı yok**.
- ✋ Onay mesajındaki satır (örnek değerlerle, `bot.credit_line`):
  - «💳 Kie kredisi: 1234.5 (bu video ~175.5)»
  - «💳 Kie kredisi: 120 (bu video ~175.5)» + alt satır «⚠️ Kredi yetersiz»
  - okunamazsa «💳 Kie kredisi: okunamadı (bakiye doğrulanamadı)»

### 3.5 Kamera tekrar önleme

- Re-roll o anki kamerayı eliyor: 9 Hat 1 modu × 40 tohum = **360 re-roll denemesi, aynı kamera 0**. Menüden seçilen
  kamera re-roll'da bilerek korunuyor.
- 40 tohum testi: 20 aktif mod × 39 ardışık çift = 780 çift, **art arda aynı kamera 0**. Hat 1'de ek olarak son 2
  üretimin kamerası da hiç gelmedi. 2 kameralı modlar (🆕 Yeni, kasırga, yer yarılması) zorunlu olarak K1/K2
  dönüşümlü (bkz. 2.3 çatışma notu).

### 3.6 Telegram kamera menüsü

- Yalnız Hat 1 modlarında (9 mod: ateş h1a, orman h1o, kül bulutu h1k, sel h1s, hortum h1h, cadde h1c, heyelan h1l,
  dalga h1d, volkan bombası h1b). Hepsinde aynı düzen:
  «Hit kamerası | Karşı köşe» / «Balkon | Köşe çatı» / «🎲 Rastgele» / «🔙 Geri». K3 "Geniş" pasif, menüde yok.
- "✓ son" çalışıyor: Notion eksen geçmişindeki son kamera (iptaller sayılmaz) düğmenin yanına eklenir. Notion
  okunamazsa süreç hafızası (denendi: üretimden sonra K5 «✓ son» oldu; hiç üretim yoksa işaret yok). Testli.

### 3.7 Lav patlaması "40 hata"

- Snapshot'taki 40 hata pasifliğin kanıtı: `yk.build_scene("lav_patlamasi")` artık «mod pasif» diye reddediyor
  (snapshot betiği tüm modları zorla dener). Aynı durum 10 Ara'dan beri pasif olan `hat1:yy` için de önceki kayıtta
  vardı.
- Testler: aktif mod döngüleri `yk.active_modes()` kullanıyor (lav dışarıda). Daha önce `test_simge_10ara2.TestLav`
  `skipTest` ile atlanıyordu; **kaldırıldı**. Yerine atlanmayan iki test: pasiflik (üretim reddedilir, menüde yok,
  aktif listede yok) ve verinin silinmediği (coğrafya ve eski metinler duruyor). Pakette 16 Ara kaynaklı atlanan ya da
  kırık test yok.

---

## 4. Test sonucu (Aşama 10)

Son kod üzerinde, çevrimdışı koşucu (`scripts/run_tests_offline.py`), gruplar sırayla, frame_budget en sonda:
1abc 456 · de 263 · fi 22 · ghijk 375 · lmnopqr 324 · s 214 · t 308 · uvwxyz 215 · fa (frame_budget) 24 →
**toplam 2201 test, hepsi yeşil**. Engellenen ağ denemesi 0, gerçek dosyalarda değişiklik yok. Yeni test dosyaları:
`tests/test_birlesik_16ara.py` (23), `tests/test_opening_verbs.py` (12).

40 tohum snapshot karşılaştırması (değişiklik öncesi 5ccff3b ile): 77 anahtardan 25'i farklı. Farkların hepsi bu
talimatın istediği yerlerde: Hat 1 modları, 🆕 Yeni (metin + kamera pasifleri; lav 40 = pasif ret), simge satırı
(mahalle, dalga24), K3 tipi kamera pasifi (kasırga, yer yarılması, baraj, heli: yalnız kamera ekseni), Hindistan
tohumları (donma, hortum/cadde Yaklaşma). Açıklanamayan fark yok.
