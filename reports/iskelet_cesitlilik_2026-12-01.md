# İskelet çeşitliliği raporu, 1 Aralık 2026 (Aşama 0, salt okuma)

Kaynak: mevcut kod (efecd27), 40 tohum (🎲 Rastgele, boş geçmiş), Kie/GPT çağrısı yok.
İskelet anahtarı = (kamera noktası, sahne düzeni, final türü). Normal olaylarda düzen = kadraj ekseni, final = 9-15s beat kimliği. Modlarda kamera noktası ve düzen çoğunlukla sabit olduğundan iskelet sayısı final sayısına eşit çıkar.
Toplam kombinasyon normal olaylarda yaklaşık (aktif orta × aktif final × kamera noktası × kadraj × ortam; yasak çiftler düşülmeden). Modlarda sözlük eksenlerinin çarpımı.

## Özet
- event:Avalanche crashes down onto a ski lodge: kombinasyon 6480, olası iskelet 36, 40 basışta iskelet 13, coğrafya 30, en sık ('Balcony of a chalet at the edge of the village', 'balkon', 'D4') ×9
- event:Avalanche rips through a pine forest into a valley: kombinasyon 4464, olası iskelet 24, 40 basışta iskelet 10, coğrafya 31, en sık ('Terrace at the edge of the village', 'teras', 'F4') ×8
- event:Avalanche slams into a mountain village: kombinasyon 4896, olası iskelet 24, 40 basışta iskelet 9, coğrafya 34, en sık ('Terrace at the edge of the village', 'teras', 'B4') ×11
- event:Earthquake collapses an apartment block: kombinasyon 2160, olası iskelet 20, 40 basışta iskelet 9, coğrafya 27, en sık ('High-floor balcony across the street', 'balkon', 'Q3') ×7
- event:Fire tornado tears across a burning roadside: kombinasyon 1296, olası iskelet 108, 40 basışta iskelet 23, coğrafya 3, en sık ('Upper-floor terrace above a street of houses', 'çatı', 'U7') ×3
- event:Firefighting helicopter drops water on the flames racing toward a hillside neighborhood: kombinasyon 300, olası iskelet 30, 40 basışta iskelet 19, coğrafya 2, en sık ('Embankment above the village road', 'K_H3', 'G6') ×5
- event:Flash flooding in city streets: kombinasyon 2304, olası iskelet 64, 40 basışta iskelet 19, coğrafya 6, en sık ('Downtown city center', 'balkon', 'D13') ×9
- event:Meteor slams into the sea off the coast: kombinasyon 288, olası iskelet 24, 40 basışta iskelet 7, coğrafya 3, en sık ('High terrace of a seafront villa', 'balkon', 'X2') ×12
- event:Mud and debris torrent tears through a hillside village: kombinasyon 288, olası iskelet 36, 40 basışta iskelet 15, coğrafya 2, en sık ('Upper-floor balcony of a village house', 'balkon', 'L4') ×7
- event:Mudslide pours down a hillside street: kombinasyon 240, olası iskelet 24, 40 basışta iskelet 12, coğrafya 2, en sık ('Balcony across a steep hillside street', 'balkon', 'M6') ×7
- event:Pyroclastic cloud races down into a village street: kombinasyon 576, olası iskelet 36, 40 basışta iskelet 14, coğrafya 4, en sık ('Hillside terrace facing the erupting volcano', 'tepe', 'Q5') ×6
- event:Rain-soaked slope collapses onto a roadside: kombinasyon 160, olası iskelet 20, 40 basışta iskelet 10, coğrafya 2, en sık ('Far edge of the road across from the slope', 'tepe', 'S2') ×7
- event:Tidal wave surges over a coastal city street: kombinasyon 864, olası iskelet 36, 40 basışta iskelet 23, coğrafya 6, en sık ('Coastal street of low shopfronts', 'K_R2', 'W10') ×4
- event:Tornado crosses a marina quay: kombinasyon 100, olası iskelet 10, 40 basışta iskelet 10, coğrafya 2, en sık ('High marina balcony', 'balkon', 'Z3') ×9
- event:Tornado making landfall: kombinasyon 288, olası iskelet 36, 40 basışta iskelet 11, coğrafya 2, en sık ('Downtown city center', 'çatı', 'E2') ×6
- event:Tornado sweeps down a coastal avenue: kombinasyon 240, olası iskelet 30, 40 basışta iskelet 22, coğrafya 2, en sık ('High balcony over a downtown avenue', 'balkon', 'Q4') ×6
- event:Tornado tears past the Statue of Liberty into Battery Park: kombinasyon 80, olası iskelet 20, 40 basışta iskelet 9, coğrafya 1, en sık ('Rooftop terrace of a Lower Manhattan high-rise facing the harbor', 'çatı', 'C1') ×10
- event:Volcanic bombs slam into a village street: kombinasyon 840, olası iskelet 30, 40 basışta iskelet 15, coğrafya 4, en sık ('Balcony of a village house facing the erupting volcano', 'K_B3', 'T6') ×6
- event:Wall of flames sweeps into a hillside neighborhood: kombinasyon 288, olası iskelet 36, 40 basışta iskelet 19, coğrafya 2, en sık ('Balcony of a hillside house', 'balkon', 'L4') ×3
- mode:baraj: kombinasyon 36, olası iskelet 3, 40 basışta iskelet 3, coğrafya 6, en sık ('sabit (mod kamerası)', 'sabit', 'F2') ×15
- mode:cadde: kombinasyon 108, olası iskelet 3, 40 basışta iskelet 3, coğrafya 5, en sık ('sabit (mod kamerası)', 'sabit', 'F1') ×14
- mode:dalga24: kombinasyon 48, olası iskelet 8, 40 basışta iskelet 4, coğrafya 5, en sık ('sabit (mod kamerası)', 'A1', 'F2') ×14
- mode:donma: kombinasyon 108, olası iskelet 3, 40 basışta iskelet 3, coğrafya 6, en sık ('sabit (mod kamerası)', 'sabit', 'F1') ×19
- mode:heli: kombinasyon 108, olası iskelet 2, 40 basışta iskelet 2, coğrafya 6, en sık ('sabit (mod kamerası)', 'sabit', 'J2') ×23
- mode:hit:forest_edge: kombinasyon None, olası iskelet None, 40 basışta iskelet 6, coğrafya 1, en sık ('sabit (mod kamerası)', 'sabit', 'U9') ×11
- mode:hit:tree_street: kombinasyon None, olası iskelet None, 40 basışta iskelet 6, coğrafya 1, en sık ('sabit (mod kamerası)', 'sabit', 'U9') ×11
- mode:hit:village_woods: kombinasyon None, olası iskelet None, 40 basışta iskelet 6, coğrafya 1, en sık ('sabit (mod kamerası)', 'sabit', 'U9') ×11
- mode:hk_ates: kombinasyon 5, olası iskelet 1, 40 basışta iskelet 1, coğrafya 5, en sık ('sabit (mod kamerası)', 'sabit', 'tek final (hit)') ×40
- mode:hk_kul: kombinasyon 16, olası iskelet 1, 40 basışta iskelet 1, coğrafya 4, en sık ('sabit (mod kamerası)', 'sabit', 'tek final (hit)') ×40
- mode:hk_orman: kombinasyon 36, olası iskelet 1, 40 basışta iskelet 1, coğrafya 5, en sık ('sabit (mod kamerası)', 'sabit', 'tek final (hit)') ×40
- mode:hk_sel: kombinasyon 27, olası iskelet 3, 40 basışta iskelet 3, coğrafya 6, en sık ('sabit (mod kamerası)', 'sabit', 'F2') ×17
- mode:hortum: kombinasyon 108, olası iskelet 3, 40 basışta iskelet 3, coğrafya 5, en sık ('sabit (mod kamerası)', 'sabit', 'F3') ×19
- mode:kasirga: kombinasyon 162, olası iskelet 3, 40 basışta iskelet 3, coğrafya 6, en sık ('sabit (mod kamerası)', 'sabit', 'F1') ×17
- mode:kul: kombinasyon 162, olası iskelet 3, 40 basışta iskelet 3, coğrafya 5, en sık ('sabit (mod kamerası)', 'sabit', 'L2') ×18
- mode:orman: kombinasyon 36, olası iskelet 1, 40 basışta iskelet 1, coğrafya 5, en sık ('sabit (mod kamerası)', 'sabit', 'N1') ×40
- mode:yaklasma:forest_edge: kombinasyon None, olası iskelet None, 40 basışta iskelet 4, coğrafya 4, en sık ('sabit (mod kamerası)', 'sabit', 'Y2') ×13
- mode:yaklasma:tree_street: kombinasyon None, olası iskelet None, 40 basışta iskelet 4, coğrafya 4, en sık ('sabit (mod kamerası)', 'sabit', 'Y2') ×13
- mode:yaklasma:village_woods: kombinasyon None, olası iskelet None, 40 basışta iskelet 4, coğrafya 4, en sık ('sabit (mod kamerası)', 'sabit', 'Y2') ×14
- mode:yy: kombinasyon 12, olası iskelet 2, 40 basışta iskelet 2, coğrafya 6, en sık ('sabit (mod kamerası)', 'sabit', 'F_GECIT') ×20
- mode:yy_v4: kombinasyon 6, olası iskelet 1, 40 basışta iskelet 1, coğrafya 6, en sık ('sabit (mod kamerası)', 'sabit', 'F3') ×40
- mode:yy_v5: kombinasyon None, olası iskelet None, 40 basışta iskelet 2, coğrafya 6, en sık ('sabit (mod kamerası)', 'sabit', 'F2') ×20

## event:Avalanche crashes down onto a ski lodge
- Kamera noktaları (40 basışta görülen): Balcony of a chalet at the edge of the village; Terrace at the edge of the village; Terrace of the lift station
- Kadraj (düzen): balkon, teras
- Ortam/coğrafya değerleri (40 basışta): 30 farklı
- 4-9s (orta) aktif: C1: the avalanche slams into the lodge's wooden ski-storage shed and its dark planks burst outward | C2: the snow wall smashes the lodge's wooden entrance porch and its dark beams collapse | C3: the avalanche rips the wooden terrace deck off the lodge and the dark planks fly | C4: the avalanche smashes into a wooden snack cabin by the slope and flattens it | C5: the avalanche hits a stone service building and its wall bursts apart | C6: the avalanche slams into the ski lodge and caves in its whole ground floor
- 9-15s (final) aktif: D1: a second surge slams into the lodge and its whole wooden front bursts open, beams and planks flying | D2: the snow wall tears a wooden annex off the lodge and carries it downhill | D3: the avalanche lifts the lodge's roof deck and tosses it aside | D4: the snow blast smashes through a wooden ski-rental cabin beside the slope and its dark planks scatter | D5: the snow surge rips the roof off the chairlift station and hurls it down the slope | D6: the snow surge crashes through the lodge's side wall and dark timber beams burst out
- Toplam kombinasyon: 6480
- Farklı iskelet (olası): 36 · 40 basışta görülen: 13
- Coğrafi tür (40 basışta): 30
- En çok tekrar eden 3 iskelet: ('Balcony of a chalet at the edge of the village', 'balkon', 'D4') ×9; ('Balcony of a chalet at the edge of the village', 'balkon', 'D1') ×5; ('Balcony of a chalet at the edge of the village', 'balkon', 'D6') ×4
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Avalanche rips through a pine forest into a valley
- Kamera noktaları (40 basışta görülen): Balcony of a chalet at the edge of the village; Terrace at the edge of the village
- Kadraj (düzen): balkon, teras
- Ortam/coğrafya değerleri (40 basışta): 31 farklı
- 4-9s (orta) aktif: E1: the avalanche front hurls snapped pine trunks into a row of wooden cabins | E2: the avalanche slams a wall of snapped dark pine trunks into a wooden cabin and its side bursts open | E3: the avalanche rams a stone farmhouse's barn door and the dark planks burst inward | E4: the snow wall tears a woodshed apart and scatters the logs | E6: the snow blast peels the roof off a cabin | E7: the avalanche smashes through the front of a stone farmhouse and its roof caves in
- 9-15s (final) aktif: F1: a second surge slams into the cabins and their walls burst outward | F2: the snow blast rips a cabin's wooden porch and front steps off and sends them flying | F4: the snow blast knocks over a wooden water tower | F5: the snow cloud blows the front off a barn and the hay bursts out | F6: the snow wall flattens a long wooden barn and the dark boards scatter | F7: the avalanche front sweeps a wooden cabin off its base and breaks it apart
- Toplam kombinasyon: 4464
- Farklı iskelet (olası): 24 · 40 basışta görülen: 10
- Coğrafi tür (40 basışta): 31
- En çok tekrar eden 3 iskelet: ('Terrace at the edge of the village', 'teras', 'F4') ×8; ('Balcony of a chalet at the edge of the village', 'balkon', 'F4') ×6; ('Terrace at the edge of the village', 'teras', 'F1') ×5
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Avalanche slams into a mountain village
- Kamera noktaları (40 basışta görülen): Balcony of a chalet at the edge of the village; Terrace at the edge of the village
- Kadraj (düzen): balkon, teras
- Ortam/coğrafya değerleri (40 basışta): 34 farklı
- 4-9s (orta) aktif: A1: the snow blast drives heavy timber logs through a chalet wall and the wall caves in | A2: the snow blast tears a wooden chalet off its foundation and sweeps it down the slope | A3: the snow blast rips the roof off a barn and scatters the planks | A4: the snow wall rams a stone barn and its dark stones burst out in all directions | A5: the snow wall flattens a long wooden fence and a wooden shed beside the street, the dark boards flying | A6: the snow cloud smashes the balcony off a chalet facade
- 9-15s (final) aktif: B1: the snow blast smashes into a stone chalet and its gable wall collapses | B2: the snow wall slams into a chalet and shoves the whole timber house off its foundation | B3: the snow blast topples a wooden church bell tower across the street | B4: the snow wall crashes into a hillside retaining wall and the stones tumble out | B5: the snow blast rips the entire front wall off a long wooden chalet and the dark timber beams fly outward | B6: the snow wall carries a wooden shed off its base and breaks it apart
- Toplam kombinasyon: 4896
- Farklı iskelet (olası): 24 · 40 basışta görülen: 9
- Coğrafi tür (40 basışta): 34
- En çok tekrar eden 3 iskelet: ('Terrace at the edge of the village', 'teras', 'B4') ×11; ('Balcony of a chalet at the edge of the village', 'balkon', 'B6') ×8; ('Terrace at the edge of the village', 'teras', 'B1') ×5
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Earthquake collapses an apartment block
- Kamera noktaları (40 basışta görülen): High-floor balcony across the street; Rooftop terrace of a building across the street
- Kadraj (düzen): balkon, çatı
- Ortam/coğrafya değerleri (40 basışta): 27 farklı
- 4-9s (orta) aktif: P1: the upper floors pancake down onto the lower ones and a wall of dust surges across the street | P2: the whole front wall of the block peels off and crashes onto the street | P3: the neighboring apartment block leans and its side wall collapses | P4: a huge concrete slab from the collapsing block slams into the road and breaks it apart
- 9-15s (final) aktif: Q1: the building next door crumbles floor by floor into the same dust cloud | Q2: the corner of the block across the street breaks away and collapses onto the road | Q3: a row of low houses beside the block is flattened under falling concrete | Q4: a second apartment block across the street tilts and falls into the dust | Q5: the top floors of the apartment block across the street collapse straight down
- Toplam kombinasyon: 2160
- Farklı iskelet (olası): 20 · 40 basışta görülen: 9
- Coğrafi tür (40 basışta): 27
- En çok tekrar eden 3 iskelet: ('High-floor balcony across the street', 'balkon', 'Q3') ×7; ('Rooftop terrace of a building across the street', 'çatı', 'Q3') ×6; ('Rooftop terrace of a building across the street', 'çatı', 'Q5') ×6
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Fire tornado tears across a burning roadside
- Kamera noktaları (40 basışta görülen): High balcony at the edge of a wooded neighborhood; High balcony of a village house; High balcony over a tree-lined residential street; Hillside terrace above a village; Rooftop terrace above a wooded residential area; Upper-floor terrace above a street of houses
- Kadraj (düzen): balkon, tepe, çatı
- Ortam/coğrafya değerleri (40 basışta): 3 farklı
- 4-9s (orta) aktif: T2: the huge fire tornado hurls a whole burning tree trunk onto the {vehicle}, crushing its roof | T4: the {vehicle} is shoved sideways as the huge base of the fire tornado sweeps past right behind it | T7: the {vehicle} races away from the fire tornado as burning debris crashes down behind it | T8: the base of the fire tornado sweeps over the parked {vehicle} and it bursts into flames where it stands
- 9-15s (final) aktif: U1: the fire tornado rips the burning roof off a house across the street into its funnel | U2: the huge fire tornado uproots a cluster of burning trees and flings their trunks down the road | U7: a wooden house across the street is torn from its foundation, planks spiraling into the funnel | U8: the roofs of two houses across the street are ripped off and sucked into the funnel | U9: the front wall of a house across the street tears away, rubble sucked into the funnel | U11: a wooden garage beside a house across the street bursts apart, burning boards spiraling up
- Pasif: T1, T5, T6, U10, U6
- Toplam kombinasyon: 1296
- Farklı iskelet (olası): 108 · 40 basışta görülen: 23
- Coğrafi tür (40 basışta): 3
- En çok tekrar eden 3 iskelet: ('Upper-floor terrace above a street of houses', 'çatı', 'U7') ×3; ('Hillside terrace above a village', 'tepe', 'U9') ×3; ('Hillside terrace above a village', 'tepe', 'U8') ×3
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Firefighting helicopter drops water on the flames racing toward a hillside neighborhood
- Kamera noktaları (40 basışta görülen): Balcony of a hillside house; Embankment above the village road
- Kadraj (düzen): K_H3, balkon, çatı
- Ortam/coğrafya değerleri (40 basışta): 2 farklı
- 4-9s (orta) aktif: F1: the falling sheet of water slams into the flames, flattening a section of the wall into white steam | F2: the falling sheet of water crashes onto a burning roof and the charred roof caves in | F4: the downdraft fans the flames into a wooden house and its roof collapses in a burst of sparks | F5: the falling sheet of water smashes a burning wooden deck off the back of a house | F6: a burning tree crashes across the road and the {vehicle} swerves into a garden wall, crumpling its front
- 9-15s (final) aktif: G2: the helicopter circles back and another falling sheet of water puts out a row of burning trees in steam | G3: the downdraft topples a burning tree onto the house next door, smashing through its roof | G6: the downdraft knocks a burning carport roof flat onto the cars beneath it | G8: a burning wooden house beside the water line collapses in on itself in a burst of sparks and steam | G9: the downdraft tears the burning roof off a wooden shed and its walls fall in
- Pasif: F3, G1, G5, G7
- Toplam kombinasyon: 300
- Farklı iskelet (olası): 30 · 40 basışta görülen: 19
- Coğrafi tür (40 basışta): 2
- En çok tekrar eden 3 iskelet: ('Embankment above the village road', 'K_H3', 'G6') ×5; ('Balcony of a hillside house', 'K_H3', 'G6') ×3; ('Balcony of a hillside house', 'balkon', 'G6') ×3
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Flash flooding in city streets
- Kamera noktaları (40 basışta görülen): Commercial city streets; Dense urban downtown; Downtown city center; High-rise city district
- Kadraj (düzen): balkon, çatı
- Ortam/coğrafya değerleri (40 basışta): 6 farklı
- 4-9s (orta) aktif: V1: the {vehicle} is caught by the current, turns sideways and is dragged down the street | V2: the {vehicle} is swept into another parked car and both are shoved along | V9: the {vehicle} is shoved hard against the side of a parked city bus and pinned there | V10: the {vehicle} is rammed against a building front and pinned there by the current | V11: the {vehicle} is swept into a corner shop and its doors burst open as water pours inside | V12: the {vehicle} floats free and is carried fast down the middle of the street
- 9-15s (final) aktif: D10: the current shoves parked cars into a shopfront and its wall caves in | D12: the current piles a row of parked cars against the front of a shop | D13: the street becomes a fast brown river and the {vehicle} is carried away toward the intersection | D14: the current pushes a parked city bus against a shopfront and floodwater pours in through its doors | D15: the flood bursts open a row of shop shutters and pours into the stores | D16: the surge tears the ground-floor fronts off the shops across the street | D17: the surge tips a city bus onto its side and pushes it along the street | D18: the surge slams the {vehicle} into a building front and the shopfront caves in around it
- Pasif: D2, D3, D4, D5, D8, D9, V3, V4, V5, V6, V7, V8
- Toplam kombinasyon: 2304
- Farklı iskelet (olası): 64 · 40 basışta görülen: 19
- Coğrafi tür (40 basışta): 6
- En çok tekrar eden 3 iskelet: ('Downtown city center', 'balkon', 'D13') ×9; ('Dense urban downtown', 'çatı', 'D12') ×4; ('Downtown city center', 'balkon', 'D14') ×3
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Meteor slams into the sea off the coast
- Kamera noktaları (40 basışta görülen): High terrace of a seafront villa; Rooftop terrace of a hillside villa above the bay; Rooftop terrace of a modern seafront building
- Kadraj (düzen): balkon, çatı
- Ortam/coğrafya değerleri (40 basışta): 3 farklı
- 4-9s (orta) aktif: W1: the shockwave hits the shore, snapping palm trees and ripping roof tiles off the villas | W3: the blast rips the sunbeds off the villa terraces and smashes them into the pools | W5: the shockwave blasts the palm trees along the promenade flat | W6: the blast tears the roofs off the beach bars along the promenade
- 9-15s (final) aktif: X3: white, foaming seawater bursts into the villa gardens right below, knocking over the garden walls | X1: the falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks | X2: a white, steaming surge floods the coastal road and shoves parked cars into the villa walls | X4: white surf bursts over the seawall and smashes the beach bars and loungers into the road
- Pasif: W2
- Toplam kombinasyon: 288
- Farklı iskelet (olası): 24 · 40 basışta görülen: 7
- Coğrafi tür (40 basışta): 3
- En çok tekrar eden 3 iskelet: ('High terrace of a seafront villa', 'balkon', 'X2') ×12; ('High terrace of a seafront villa', 'balkon', 'X3') ×9; ('High terrace of a seafront villa', 'balkon', 'X1') ×8
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Mud and debris torrent tears through a hillside village
- Kamera noktaları (40 basışta görülen): High steps on the village square; Terrace on the opposite hillside; Upper-floor balcony of a village house
- Kadraj (düzen): K_Y3, balkon, tepe
- Ortam/coğrafya değerleri (40 basışta): 2 farklı
- 4-9s (orta) aktif: K1: the {vehicle} is swept down the lane and rammed against a house wall | K3: the torrent shoves the {vehicle} down the lane and wedges it between two houses | K5: the {vehicle} slams into a pile of logs and both are carried away | K6: the {vehicle} is shoved into a parked motorbike and both are carried along
- 9-15s (final) aktif: L1: a wooden house along the lane is struck and its wall collapses | L4: a roof section is torn off a house along the lane and swept away | L5: the torrent smashes through the front wall of a wooden house along the lane | L7: the landslide rips a wooden house off its foundation and carries it down the slope
- Pasif: K2, K4, L3, L6
- Toplam kombinasyon: 288
- Farklı iskelet (olası): 36 · 40 basışta görülen: 15
- Coğrafi tür (40 basışta): 2
- En çok tekrar eden 3 iskelet: ('Upper-floor balcony of a village house', 'balkon', 'L4') ×7; ('Terrace on the opposite hillside', 'tepe', 'L7') ×4; ('Upper-floor balcony of a village house', 'K_Y3', 'L4') ×4
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Mudslide pours down a hillside street
- Kamera noktaları (40 basışta görülen): Balcony across a steep hillside street; Rooftop terrace below a hillside street
- Kadraj (düzen): balkon, çatı
- Ortam/coğrafya değerleri (40 basışta): 2 farklı
- 4-9s (orta) aktif: H1: the {vehicle} is shoved sideways by the mud and slams into the car parked beside it | H2: the mud swings the {vehicle} sideways and drags it down the steep street | H4: the mud shoves the {vehicle} across the street and crushes it against the parked cars on the other side | H5: the {vehicle} tips over onto its side in the mud | H6: the mud pushes the {vehicle} nose-first into the front steps of a house lining the street and buries its front half
- 9-15s (final) aktif: M3: the mud rams a parked minibus into the front of a house and the wall caves in | M4: the mud knocks a corner shop off its foundation and its walls fold into the street | M6: the mud rams the nearest house lining the street and buries its ground floor up to the windows | M7: mud slams into a house across the street and bursts through its ground floor | M8: the mud shoves a parked truck sideways into a house on the street | M9: a mass of mud and uprooted trees crashes onto the houses across the street
- Pasif: H3
- Toplam kombinasyon: 240
- Farklı iskelet (olası): 24 · 40 basışta görülen: 12
- Coğrafi tür (40 basışta): 2
- En çok tekrar eden 3 iskelet: ('Balcony across a steep hillside street', 'balkon', 'M6') ×7; ('Balcony across a steep hillside street', 'balkon', 'M9') ×5; ('Rooftop terrace below a hillside street', 'çatı', 'M3') ×5
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Pyroclastic cloud races down into a village street
- Kamera noktaları (40 basışta görülen): Hillside terrace facing the erupting volcano; Rooftop terrace facing the erupting volcano
- Kadraj (düzen): K_V, tepe, çatı
- Ortam/coğrafya değerleri (40 basışta): 4 farklı
- 4-9s (orta) aktif: P2: the cloud snaps a row of street trees and power poles and they crash across the street | P4: the cloud front flattens a row of palm trees and hurls their fronds ahead of it | P7: the ash cloud reaches the first houses at the foot of the slope and swallows them one by one | P8: the ash cloud pours over the edge of the town and buries the parked cars along the first street in gray ash
- 9-15s (final) aktif: Q1: a house wall across the street collapses as the cloud engulfs it | Q3: a chimney topples and crashes through a roof as the cloud passes over | Q4: the cloud hits a hillside retaining wall and the wall gives way, boulders tumbling into the street | Q5: the cloud slams the front off a shop building and the brickwork falls into the street | Q7: the cloud front tears the roof off the house right below before swallowing it | Q8: the cloud front knocks down the front wall of the two-storey house across the street, then swallows it
- Pasif: P1, P3, P5, P6, Q2, Q6
- Toplam kombinasyon: 576
- Farklı iskelet (olası): 36 · 40 basışta görülen: 14
- Coğrafi tür (40 basışta): 4
- En çok tekrar eden 3 iskelet: ('Hillside terrace facing the erupting volcano', 'tepe', 'Q5') ×6; ('Rooftop terrace facing the erupting volcano', 'çatı', 'Q5') ×6; ('Hillside terrace facing the erupting volcano', 'tepe', 'Q8') ×6
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Rain-soaked slope collapses onto a roadside
- Kamera noktaları (40 basışta görülen): Behind the guardrail of a hillside road; Far edge of the road across from the slope
- Kadraj (düzen): balkon, tepe
- Ortam/coğrafya değerleri (40 basışta): 2 farklı
- 4-9s (orta) aktif: R1: the {vehicle} is shoved sideways across the road by the mud and rocks | R2: the mud shoves the {vehicle} across the road into the rock face | R4: a wave of mud and rocks hits the front of the {vehicle} and shoves it backwards down the road | R5: the {vehicle} tips over onto its side in the mud
- 9-15s (final) aktif: S2: a large boulder rolls across the road and smashes into a stopped car | S3: a tree is torn out of the slope and slides across the road | S4: a huge slab of rock breaks off the slope and crashes onto the road in front of the stopped cars | S5: more of the slope gives way and a second surge of mud and rocks pours onto the road | S7: the mud and boulders shove a stopped truck sideways toward the edge of the road
- Pasif: R3, R6
- Toplam kombinasyon: 160
- Farklı iskelet (olası): 20 · 40 basışta görülen: 10
- Coğrafi tür (40 basışta): 2
- En çok tekrar eden 3 iskelet: ('Far edge of the road across from the slope', 'tepe', 'S2') ×7; ('Behind the guardrail of a hillside road', 'balkon', 'S5') ×6; ('Behind the guardrail of a hillside road', 'balkon', 'S2') ×6
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Tidal wave surges over a coastal city street
- Kamera noktaları (40 basışta görülen): Coastal avenue behind a seawall; Coastal road below a seafront promenade; Coastal street of low shopfronts
- Kadraj (düzen): K_R1, K_R2, K_R4
- Ortam/coğrafya değerleri (40 basışta): 6 farklı
- 4-9s (orta) aktif: T2: the {vehicle} is carried down the street by the surge | T3: the {vehicle} is slammed into the car parked ahead and both are shoved along | T7: the {vehicle} is swept into a row of parked cars and piles up against them | T8: the {vehicle} is swept against a parked city bus and pinned there by the current
- 9-15s (final) aktif: W10: the wave smashes through the front wall of a seafront house and pours inside | W11: the surge swallows the ground floors of a row of shopfronts and a roof caves in | W12: the surge tears a wooden beach café off its foundations and smashes it against the apartment blocks | W13: the surge caves in the front of a seafront restaurant and drags its terrace into the street
- Pasif: T1, T4, T5, T6, W1, W2, W3, W4, W5, W6, W8, W9
- Toplam kombinasyon: 864
- Farklı iskelet (olası): 36 · 40 basışta görülen: 23
- Coğrafi tür (40 basışta): 6
- En çok tekrar eden 3 iskelet: ('Coastal street of low shopfronts', 'K_R2', 'W10') ×4; ('Coastal road below a seafront promenade', 'K_R4', 'W11') ×4; ('Coastal road below a seafront promenade', 'K_R1', 'W11') ×3
- Tekdüze eksenler (40 basışta tek değer): acilis=A

## event:Tornado crosses a marina quay
- Kamera noktaları (40 basışta görülen): High marina balcony
- Kadraj (düzen): balkon, çatı
- Ortam/coğrafya değerleri (40 basışta): 2 farklı
- 4-9s (orta) aktif: Y1: the tornado shoves the {vehicle} sideways across the quay toward the water's edge | Y2: the {vehicle} tips over onto its side on the quay road | Y3: the {vehicle} slides along the quay and slams into the front of the marina office | Y7: the tornado rips the roof off the café across the quay and hurls it away | Y8: the tornado smashes into the quayside building and its front wall bursts outward
- 9-15s (final) aktif: Z1: the tornado rips the whole roof off the harbor café and flings it across the quay | Z2: the tornado rips the front off the marina office, sending its shutters and furniture across the quay | Z3: the tornado tears through the café terrace and hurls its heavy tables and chairs into the marina water | Z4: the tornado rips the roof off the marina office and scatters the pieces across the quay | Z6: the tornado bursts through the front of a quayside shop and hurls its contents across the quay
- Pasif: Y5, Z7
- Toplam kombinasyon: 100
- Farklı iskelet (olası): 10 · 40 basışta görülen: 10
- Coğrafi tür (40 basışta): 2
- En çok tekrar eden 3 iskelet: ('High marina balcony', 'balkon', 'Z3') ×9; ('High marina balcony', 'balkon', 'Z4') ×8; ('High marina balcony', 'balkon', 'Z6') ×6
- Tekdüze eksenler (40 basışta tek değer): spot=High marina balcony

## event:Tornado making landfall
- Kamera noktaları (40 basışta görülen): Beachfront promenade; Downtown city center; Residential coastal district
- Kadraj (düzen): balkon, direk, çatı
- Ortam/coğrafya değerleri (40 basışta): 2 farklı
- 4-9s (orta) aktif: C1: the tornado shoves the {vehicle} sideways across the street and slams it into the far curb | C4: the {vehicle} slides along the street and slams into a parked car | C8: the tornado rips the balconies off the front of a waterfront apartment block and throws the pieces into the street | C7: the tornado tears the front off a waterfront café and drags its tables and chairs into the street
- 9-15s (final) aktif: E1: the tornado tears the roof off a waterfront building and scatters the pieces across the street | E2: the tornado tears the roof off a waterfront restaurant and flings it across the road | E7: the tornado shreds the top floor of a building across the street, debris spiraling up | E8: the tornado collapses the front wall of a waterfront house into the street, the rooms behind it torn open
- Pasif: C2, C5, E4, E5
- Toplam kombinasyon: 288
- Farklı iskelet (olası): 36 · 40 basışta görülen: 11
- Coğrafi tür (40 basışta): 2
- En çok tekrar eden 3 iskelet: ('Downtown city center', 'çatı', 'E2') ×6; ('Beachfront promenade', 'balkon', 'E1') ×5; ('Downtown city center', 'çatı', 'E1') ×5
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Tornado sweeps down a coastal avenue
- Kamera noktaları (40 basışta görülen): High balcony over a downtown avenue; High balcony over a high-rise avenue; Upper-floor balcony over a residential avenue
- Kadraj (düzen): balkon, çatı
- Ortam/coğrafya değerleri (40 basışta): 2 farklı
- 4-9s (orta) aktif: P1: the tornado shoves the {vehicle} sideways across the avenue into the opposite curb | P2: the tornado tips the {vehicle} over onto its side in the middle of the avenue | P4: a falling palm tree crashes onto the {vehicle}, crushing its roof | P6: the {vehicle} is swept up into the air, spins, and crashes down across the avenue
- 9-15s (final) aktif: Q1: the tornado rips a row of palm trees out of the ground and flings them across the avenue | Q2: the tornado rips the top floor off an office building and hurls it across the avenue | Q3: the tornado slams a parked bus onto its side across the avenue | Q4: the tornado tears the front wall off a corner café and hurls its tables across the avenue | Q6: the tornado rips the whole front off a row of shops and hurls the debris across the avenue
- Pasif: P5, P7
- Toplam kombinasyon: 240
- Farklı iskelet (olası): 30 · 40 basışta görülen: 22
- Coğrafi tür (40 basışta): 2
- En çok tekrar eden 3 iskelet: ('High balcony over a downtown avenue', 'balkon', 'Q4') ×6; ('High balcony over a high-rise avenue', 'balkon', 'Q6') ×4; ('High balcony over a high-rise avenue', 'balkon', 'Q3') ×4
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Tornado tears past the Statue of Liberty into Battery Park
- Kamera noktaları (40 basışta görülen): High apartment balcony in Battery Park City looking across the harbor; Rooftop terrace of a Lower Manhattan high-rise facing the harbor
- Kadraj (düzen): balkon, çatı
- Ortam/coğrafya değerleri (40 basışta): 1 farklı
- 4-9s (orta) aktif: B1: the tornado tears the roof off the ferry terminal and hurls the metal sheets across the road | B2: the tornado rips the tall park trees out by the roots and throws them across the lawn | B3: the tornado smashes the waterfront café pavilion apart and flings its walls into the street | B5: the tornado strips the scaffolding off a building front and throws it into the street
- 9-15s (final) aktif: C1: the tornado crosses onto the avenue directly below the camera, tearing out the street trees and blasting debris against the building fronts | C2: the tornado tears the entire roof off the low brick building below and hurls it across the avenue | C3: the tornado tips a delivery truck onto its side in the middle of the avenue and drags it along | C4: the tornado collapses the front wall of the old waterfront warehouse into the street | C6: the tornado drives the {vehicle} along the avenue and slams it into the building corner below
- Pasif: B4, B6
- Toplam kombinasyon: 80
- Farklı iskelet (olası): 20 · 40 basışta görülen: 9
- Coğrafi tür (40 basışta): 1
- En çok tekrar eden 3 iskelet: ('Rooftop terrace of a Lower Manhattan high-rise facing the harbor', 'çatı', 'C1') ×10; ('Rooftop terrace of a Lower Manhattan high-rise facing the harbor', 'çatı', 'C4') ×6; ('Rooftop terrace of a Lower Manhattan high-rise facing the harbor', 'çatı', 'C3') ×6
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Volcanic bombs slam into a village street
- Kamera noktaları (40 basışta görülen): Balcony of a village house facing the erupting volcano; Rooftop terrace facing the erupting volcano
- Kadraj (düzen): K_B3, balkon, çatı
- Ortam/coğrafya değerleri (40 basışta): 4 farklı
- 4-9s (orta) aktif: R1: a glowing rock punches through the roof of the {vehicle} | R2: a glowing rock smashes onto the street, bursts apart and sets a parked car on fire | R4: a glowing rock slams into a shop sign, which crashes onto the sidewalk | R5: a volcanic bomb punches through a stone wall and the wall bursts apart | R7: a huge glowing rock crashes through the roof of a house across the street | R8: a glowing rock slams into a house across the street and its wall bursts apart | R9: a glowing rock crashes through the front of a corner shop down the street and its wall caves in
- 9-15s (final) aktif: T1: glowing rocks slam into the roofs, sending tiles flying as flames rise | T2: a glowing rock bounces along the road and slams into a parked car | T6: a volcanic bomb hits a house's upper floor and a section of the wall bursts outward in flames | T8: a huge glowing rock hits a house and its upper floor erupts in flames | T9: a glowing rock smashes into a large parked truck and flames wrap the cab
- Pasif: R3, T5, T7
- Toplam kombinasyon: 840
- Farklı iskelet (olası): 30 · 40 basışta görülen: 15
- Coğrafi tür (40 basışta): 4
- En çok tekrar eden 3 iskelet: ('Balcony of a village house facing the erupting volcano', 'K_B3', 'T6') ×6; ('Rooftop terrace facing the erupting volcano', 'çatı', 'T9') ×5; ('Balcony of a village house facing the erupting volcano', 'balkon', 'T8') ×4
- Tekdüze eksenler (40 basışta tek değer): yok

## event:Wall of flames sweeps into a hillside neighborhood
- Kamera noktaları (40 basışta görülen): Balcony of a hillside house; Embankment above the village road
- Kadraj (düzen): K_O3, balkon, çatı
- Ortam/coğrafya değerleri (40 basışta): 2 farklı
- 4-9s (orta) aktif: K2: a burning tree crashes down onto the {vehicle} and crushes its roof | K7: a wall of flames races up the slope and engulfs the first houses across the street | K8: the flames leap across the street and ignite the roof of a house | K9: the {vehicle} speeds past as the roof of a burning house collapses onto the road behind it
- 9-15s (final) aktif: L1: the flames leap onto the roofs of the nearest houses and ignite them one after another | L4: the wall of flames swallows a row of trees along the road, sending sparks high into the air | L5: a house roof catches fire and its tiles burst apart in the heat | L7: a house across the street is engulfed and its roof collapses in a burst of flames | L8: a burning house across the street collapses in on itself in a shower of sparks | L9: the flames engulf a wooden garage and its roof caves in onto the car inside
- Pasif: K1, K5, L3
- Toplam kombinasyon: 288
- Farklı iskelet (olası): 36 · 40 basışta görülen: 19
- Coğrafi tür (40 basışta): 2
- En çok tekrar eden 3 iskelet: ('Balcony of a hillside house', 'balkon', 'L4') ×3; ('Embankment above the village road', 'K_O3', 'L4') ×3; ('Balcony of a hillside house', 'K_O3', 'L9') ×3
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:baraj
- (eksenler 40 basıştan; menü durumu: menüde)
- Toplam kombinasyon: 36
- Farklı iskelet (olası): 3 · 40 basışta görülen: 3
- Coğrafi tür (40 basışta): 6
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'F2') ×15; ('sabit (mod kamerası)', 'sabit', 'F3') ×15; ('sabit (mod kamerası)', 'sabit', 'F1') ×10
- Tekdüze eksenler (40 basışta tek değer): spot=rooftop terrace of a house in the town

## mode:cadde
- geos: G1: a Californian beach town | G2: a Brazilian beach city with wavy mosaic sidewalks | G3: an Australian beach town of low-rise surf shops and cafes | G4: a Mexican beach town of colorful low buildings | G5: a Spanish seaside town of low whitewashed houses | G6: an Indian seaside town of low pastel buildings
- vehicles: 0: white van | 1: pickup truck | 2: SUV
- mids: O1: The tornado lifts a parked {vehicle} skyward, spinning it wildly before it crashes, wrecked, onto the avenue. | O2: The tornado flips a parked {vehicle} and sends it rolling over and over down the avenue until it stops, crushed, on its roof.
- finals: F1: Right across the street, the tornado tears the roof off a building, the pieces flying past the camera. | F2: Right across the street, the tornado rips the balconies and front wall off a building, debris flying past the camera. | F3: Right below the balcony, the tornado rips the palm trees out by the roots and hurls them past the camera.
- opening (sabit): A violent tornado sweeps down a palm-lined coastal avenue of {place}, hurling signs, branches and debris along the road.
- tail (sabit): Handheld footage shot by a person standing on a high balcony across the street, overlooking the avenue, eye level, normal lens; slight hand shake, the camera follows the tornado only slightly, keeping the avenue in frame; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits.
- Toplam kombinasyon: 108
- Farklı iskelet (olası): 3 · 40 basışta görülen: 3
- Coğrafi tür (40 basışta): 5
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'F1') ×14; ('sabit (mod kamerası)', 'sabit', 'F2') ×13; ('sabit (mod kamerası)', 'sabit', 'F3') ×13
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:dalga24
- geos: D1: a grey British seaside town | D2: a Portuguese seaside town | D3: a Japanese coastal town | D4: a Chilean port town | D5: an Italian seaside town | D6: an Indonesian coastal town
- openings: A1: A colossal tidal wave rises behind {shops} across the street in {place} and crashes over their roofs into the street. | A2: A colossal tidal wave surges in from the sea at the far end of the street in {place} and rushes down it toward the camera, between {shops} on both sides.
- finals: F1: Right below the balcony, the flood slams the cars against the building and tears away its ground-floor shopfronts. | F2: Right below the balcony, a city bus is swept off the road and carried along by the flood, crashing into the cars piled against the building. | F3: Right below the balcony, the surge rips a café terrace and its awning off the building and drags them down the street with the cars. | F4: As the whole street turns into a raging river below the balcony, a second, even bigger wave rises on the horizon.
- people (sabit): People watch from the rooftops across the street while others run along the street below.
- core (sabit): The wave sweeps parked cars into the storefronts; vehicles smash like toys against the windows as the surging muddy water pushes half-submerged debris down the whole street toward the camera.
- tail (sabit): Handheld phone footage filmed from a high balcony of a seafront building looking along the street, the balcony railing visible in the foreground; slight hand shake, {camera}; one continuous shot, no zoom, no cuts, no face close to the camera. Civilians in everyday clothes, never CGI. Raw natural overcast light under a grey sky, never glossy or cinematic; muddy brown water with real foam and debris. Real time, never slow motion, people run at full speed. No readable signs, text or flags.
- Toplam kombinasyon: 48
- Farklı iskelet (olası): 8 · 40 basışta görülen: 4
- Coğrafi tür (40 basışta): 5
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'A1', 'F2') ×14; ('sabit (mod kamerası)', 'A1', 'F1') ×11; ('sabit (mod kamerası)', 'A1', 'F4') ×9
- Tekdüze eksenler (40 basışta tek değer): acilis=A

## mode:donma
- geos: G1: a New York avenue of brownstone buildings | G2: a Paris boulevard of cream stone buildings | G3: a London street of red-brick terraces | G4: a Berlin boulevard lined with linden trees | G5: a Rio avenue of palm trees and pastel buildings | G6: a Mumbai street of old colonial buildings
- vehicles: 0: city bus | 1: taxi | 2: delivery van
- mids: O1: The frost catches the people and the dog mid-stride, freezing them solid into white ice statues, and a moving {vehicle} freezes white and slides sideways into a lamppost. | O2: The frost catches the people and the dog mid-stride, freezing them solid into white ice statues, and a {vehicle} freezes mid-turn and tips over onto its side.
- finals: F1: Right across the street, the frost climbs the building, its windows bursting white with ice, then ice races over the balcony railing in front of the camera. | F2: Right below the balcony, a tree and a row of parked cars freeze solid, the tree splitting with a crack, and white frost creeps up the railing in front of the camera. | F3: The blizzard hits the camera's building, ice racing up the facade and over the balcony railing as frost spreads across the edges of the frame.
- opening (sabit): A freezing blizzard front of dense, swirling snow and ice rolls down {place} toward the camera, and everything it swallows turns white with frost in an instant, trees and parked cars freezing solid.
- tail (sabit): Handheld footage shot by a person standing on a high balcony across the street, high vantage, normal lens; slight hand shake, the camera stays fixed, tilting only slightly, the blizzard always in frame; one continuous shot, no zoom, no cuts. Everything the frost touches freezes instantly and stays frozen white; frozen people stand still like statues, no blood, no injuries, no faces close to the camera. Raw natural light under a dark storm sky, never glossy or CGI. No readable signs or text. Everything moves in real time, never in slow motion, people run at full speed.
- Toplam kombinasyon: 108
- Farklı iskelet (olası): 3 · 40 basışta görülen: 3
- Coğrafi tür (40 basışta): 6
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'F1') ×19; ('sabit (mod kamerası)', 'sabit', 'F2') ×11; ('sabit (mod kamerası)', 'sabit', 'F3') ×10
- Tekdüze eksenler (40 basışta tek değer): spot=high balcony across the street

## mode:heli
- geos: L1: a Canadian lakeside town of log houses below snowy peaks | L2: a lakeside mountain town of wooden cabins among tall pines | L3: an Italian lakeside town of terracotta villas and cypress trees | L4: a Swiss lakeside village of wooden chalets below the Alps | L5: a Greek lakeside village of whitewashed houses and olive trees | L6: an Australian lakeside town of weatherboard houses among eucalyptus
- vehicles: 0: pickup truck | 1: SUV | 2: white van
- mids: H1: Down in the street, a wall of flames engulfs a fleeing {vehicle}, as the Skycrane flies in from the lake. | H2: Down in the street, a huge burning pine crashes onto {art} {vehicle} trying to escape, as the Skycrane flies in from the lake. | H3: Down in the street, the flames reach a parked {vehicle} and it explodes into a fireball, as the Skycrane flies in from the lake.
- finals: J1: The Skycrane stops right above the burning houses below, in front of the camera, and dumps its belly tank onto a burning roof, the roof caving in with a blast of steam and sparks. | J2: The Skycrane sweeps low over the burning roofs below, in front of the camera, releasing its belly tank onto the flames, a roof collapsing in a blast of steam and sparks.
- opening (sabit): Wildfire is burning through {place}, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly.
- tail (sabit): Handheld footage from the top-floor balcony of a tall building, high vantage looking steeply down on the burning houses and the street, the lake far in the distance beyond them, the Skycrane large in frame, never flying over the camera, a corner of the balcony railing in the foreground; slight hand shake, the camera stays fixed; one continuous shot, no zoom, no cuts. Water comes only out of the belly tank and lands right on the burning roofs, never on the camera. Realistic wildfire: towering, roaring flames and thick smoke, never thin lines of fire. Real time, never slow motion. No readable signs, text or flags.
- Toplam kombinasyon: 108
- Farklı iskelet (olası): 2 · 40 basışta görülen: 2
- Coğrafi tür (40 basışta): 6
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'J2') ×23; ('sabit (mod kamerası)', 'sabit', 'J1') ×17
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:hit:forest_edge
- (eksenler 40 basıştan; menü durumu: menüde yok/pasif)
- Toplam kombinasyon: ?
- Farklı iskelet (olası): ? · 40 basışta görülen: 6
- Coğrafi tür (40 basışta): 1
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'U9') ×11; ('sabit (mod kamerası)', 'sabit', 'U8') ×8; ('sabit (mod kamerası)', 'sabit', 'U11') ×7
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:hit:tree_street
- (eksenler 40 basıştan; menü durumu: menüde yok/pasif)
- Toplam kombinasyon: ?
- Farklı iskelet (olası): ? · 40 basışta görülen: 6
- Coğrafi tür (40 basışta): 1
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'U9') ×11; ('sabit (mod kamerası)', 'sabit', 'U8') ×8; ('sabit (mod kamerası)', 'sabit', 'U11') ×7
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:hit:village_woods
- (eksenler 40 basıştan; menü durumu: menüde yok/pasif)
- Toplam kombinasyon: ?
- Farklı iskelet (olası): ? · 40 basışta görülen: 6
- Coğrafi tür (40 basışta): 1
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'U9') ×11; ('sabit (mod kamerası)', 'sabit', 'U8') ×8; ('sabit (mod kamerası)', 'sabit', 'U11') ×7
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:hk_ates
- geos: H1: British Columbia | H2: the Australian bush | H3: central Portugal | H4: Greece | H5: southern Chile
- vehicles: 0: pickup truck
- template (sabit): 0-4s: A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a residential area of {place}, its wide base engulfing the houses. Neighbors flee down the street below as cars speed away past them. 4-9s: The {vehicle} is shoved sideways as the huge base of the fire tornado sweeps past right behind it. 9-15s: A wooden garage beside a house across the street bursts apart, burning boards spiraling up. Handheld footage filmed on a rooftop terrace above a wooded residential area, high vantage, the tornado filling half the frame, top never cut off, people and cars fleeing below; slight hand shake, the camera stays fixed, an empty foreground; one continuous shot, no zoom, no cuts, no person or face close to the camera. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags.
- Toplam kombinasyon: 5
- Farklı iskelet (olası): 1 · 40 basışta görülen: 1
- Coğrafi tür (40 basışta): 5
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'tek final (hit)') ×40
- Tekdüze eksenler (40 basışta tek değer): spot=rooftop terrace above a wooded residential area, vehicle=pickup truck

## mode:hk_kul
- (eksenler 40 basıştan; menü durumu: menüde)
- Toplam kombinasyon: 16
- Farklı iskelet (olası): 1 · 40 basışta görülen: 1
- Coğrafi tür (40 basışta): 4
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'tek final (hit)') ×40
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:hk_orman
- geos: G1: a Californian suburb | G2: an Australian bush town | G3: a Greek village | G4: a Canadian mountain town | G5: a Portuguese village | G6: a Chilean town
- vehicles: 0: a white van | 1: a pickup truck | 2: an SUV
- obstacles: O1: burning tree | O2: burning power pole
- template (sabit): 0-4s: A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, igniting roofs and trees. {people} people run desperately up the street toward the camera, scattering to escape the rapidly encroaching inferno, as {vehicle} speeds past them. 4-9s: One man trips and falls on the road; right in front of him a {obstacle} crashes down in a burst of sparks, and he scrambles up and keeps running. 9-15s: The flames reach the house right below the balcony and its roof caves in, a fountain of sparks bursting up toward the camera. Handheld footage shot by a person standing on a balcony of a hillside house in {place} overlooking the street and the burning slope, eye level, normal lens; slight hand shake, the camera stays fixed on the street; a dark metal balcony railing stays fixed at the bottom of the frame the whole time; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags.
- Toplam kombinasyon: 36
- Farklı iskelet (olası): 1 · 40 basışta görülen: 1
- Coğrafi tür (40 basışta): 5
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'tek final (hit)') ×40
- Tekdüze eksenler (40 basışta tek değer): spot=balcony of a hillside house

## mode:hk_sel
- vehicles: 0: orange delivery truck | 1: green delivery van | 2: white SUV
- mids: M1: The {vehicle} floats free and is carried fast down the middle of the street. | M2: The {vehicle} is caught by the current, turns sideways and is dragged down the street. | M3: The {vehicle} is lifted, spins around and slams into the parked cars along the street.
- finals: F1: The surge lifts the parked cars and carries them down the street, crashing into each other. | F2: The surge flips a parked car onto its roof and carries it down the street. | F3: The surge tips a large box truck onto its side and pushes it along the street.
- template (sabit): 0-4s: A waist-high wall of brown muddy floodwater surges into the street. {People} people immediately flee from the overpowering surge. 4-9s: Water rises past the car windows. {M} 9-15s: A second surge, first-floor high, slams in. {F} Handheld footage filmed on a flat rooftop above a dense downtown street, high vantage; slight hand shake, the camera stays fixed, tilting only slightly, never descending, the floodwater always in frame, an empty foreground; one continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. Setting: {SETTING}, in {LIGHT}, no readable signs, text or flags.
- Toplam kombinasyon: 27
- Farklı iskelet (olası): 3 · 40 basışta görülen: 3
- Coğrafi tür (40 basışta): 6
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'F2') ×17; ('sabit (mod kamerası)', 'sabit', 'F3') ×13; ('sabit (mod kamerası)', 'sabit', 'F1') ×10
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:hortum
- geos: G1: a Norwegian fishing harbor of red wooden boathouses and white wooden houses | G2: an Italian harbor town of pastel houses climbing the hillside | G3: an Irish harbor town of painted terraced houses | G4: a Danish harbor town of brick canal houses | G5: a Brazilian harbor town of colonial houses | G6: an Indian harbor town of Portuguese-style houses
- vehicles: 0: pickup truck | 1: delivery van | 2: SUV
- mids: O1: The tornado lifts the {vehicle} off the street, spins it through the air and smashes it down onto the quay. | O2: The tornado lifts the {vehicle} off the quay and hurls it, in one piece, into the harbor water.
- finals: F1: Right across from the window, the tornado tears the roof off a house, the pieces flying past the camera. | F2: Right across from the window, the tornado rips the whole front wall off a house, furniture swirling up into the funnel. | F3: Right below the window, the tornado hits the row of houses, roofs and balconies peeling off one after another.
- opening (sabit): The tornado makes landfall from the sea at {place}, crosses the seafront road and flips a parked car onto its side, then heads up the street toward the camera.
- tail (sabit): Handheld footage filmed through an open upper-floor window across from the harbor street, high vantage; slight hand shake, the camera stays fixed, tilting only slightly, never descending, the tornado always in frame, the open window frame at one side; one continuous shot, no zoom, no cuts, no person or face close to the camera. {scene} All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed.
- Toplam kombinasyon: 108
- Farklı iskelet (olası): 3 · 40 basışta görülen: 3
- Coğrafi tür (40 basışta): 5
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'F3') ×19; ('sabit (mod kamerası)', 'sabit', 'F2') ×11; ('sabit (mod kamerası)', 'sabit', 'F1') ×10
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:kasirga
- geos: G1: a Florida beach town of low pastel houses | G2: a Philippine coastal town of tin-roofed houses | G3: a Mexican Caribbean town of colorful concrete houses | G4: an Indian coastal town of old concrete buildings | G5: a Cuban seaside town of faded colonial houses | G6: a Japanese coastal town of low tiled houses
- vehicles: 0: pickup truck | 1: SUV | 2: small car
- mids: O1: A violent gust flips a parked {vehicle} onto its roof and sends it skidding across the wet road. | O2: A shop awning rips loose and slams down onto a parked {vehicle}, smashing its windshield. | O3: A big tree is ripped out by its roots and crashes across the road onto a parked {vehicle}, crushing its roof.
- finals: F1: Right across the street, the wind peels the whole roof off a house, metal sheets and tiles flying past the camera. | F2: Right across the street, a wooden power pole snaps at its base and crashes down across the road, live wires whipping and sparking. | F3: Across the street, a large blank billboard rips loose and cartwheels down the road toward the camera.
- opening (sabit): Category 5 hurricane winds and torrential sideways rain hammer a street in {place}, palm trees bent almost flat, one palm torn out by its roots and hurled across the road, branches, roof sheets and debris flying everywhere in total chaos.
- tail (sabit): Handheld footage shot by a person standing on a high balcony across the street, eye level, normal lens; the camera stays fixed on the street and never pans, shaking in the wind, rain streaking across the lens; a balcony railing stays fixed at the bottom of the frame the whole time; no zoom, no cuts. No tornado funnel, no flood waves. Bystanders wear everyday clothes. Raw natural light under a dark grey sky in pouring rain, never glossy or CGI. No readable signs or text. Everything moves in real time, never in slow motion.
- Toplam kombinasyon: 162
- Farklı iskelet (olası): 3 · 40 basışta görülen: 3
- Coğrafi tür (40 basışta): 6
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'F1') ×17; ('sabit (mod kamerası)', 'sabit', 'F3') ×13; ('sabit (mod kamerası)', 'sabit', 'F2') ×10
- Tekdüze eksenler (40 basışta tek değer): spot=high balcony across the street

## mode:kul
- geos: V1: a village of stone houses with terracotta roofs | V2: a village of tin-roofed houses among palm trees | V3: a town of tiled-roof Japanese houses | V4: a town of colorful wooden houses | V5: a town of pastel colonial houses | V6: a town of concrete houses with tin roofs
- vehicles: 0: parked car | 1: pickup truck | 2: small bus
- mids: K1: Halfway down the street, the cloud snaps a row of street trees and power poles and they crash across the road. | K2: Halfway down the street, the cloud swallows a {vehicle} and hurls it, in one piece, against a house wall. | K5: Halfway down the street, the blast of the cloud slams a {vehicle} sideways into a shopfront, glass exploding around it.
- finals: L1: Right below the terrace, the cloud engulfs the nearest house and its front wall collapses, debris swirling in the ash. | L2: Right below the terrace, the cloud tears the roof off the nearest house and sweeps it away in pieces. | L4: Right below the terrace, the grey cloud surges over the nearest houses and swallows the street, darkness racing up toward the camera.
- opening (sabit): {volcano} rises above the far end of the street in {place} and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera.
- tail (sabit): Handheld footage shot from a terrace above the town, high vantage looking down the street, the whole erupting volcano visible in the upper part of the frame, a corner of the terrace railing in the foreground; slight hand shake, {camera}; one continuous shot, no zoom, no cuts, no face close to the camera. Civilians in everyday clothes, never CGI. A dense, boiling grey pyroclastic cloud growing larger as it approaches, never a thin smoke plume. Raw natural light under an ash-grey sky lit orange by the eruption. Real time, never slow motion, people run at full speed. No readable signs, text or flags.
- Toplam kombinasyon: 162
- Farklı iskelet (olası): 3 · 40 basışta görülen: 3
- Coğrafi tür (40 basışta): 5
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'L2') ×18; ('sabit (mod kamerası)', 'sabit', 'L1') ×12; ('sabit (mod kamerası)', 'sabit', 'L4') ×10
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:orman
- geos: R1: a hillside neighborhood of wooden suburban houses | R2: a hillside neighborhood of tin-roofed weatherboard houses | R3: a hillside village of whitewashed terracotta-roofed houses | R4: a hillside town of dark-roofed timber houses | R5: a hillside village of tile-roofed stone houses | R6: a hillside town of colorful wooden houses
- vehicles: 0: white van | 1: pickup truck | 2: SUV
- mids: M2: Beside the street, big in frame, a burning tree crashes down onto a {vehicle} parked in a driveway, crushing its roof in a burst of sparks. | M3: Beside the street, big in frame, flames from a burning house pour over the {vehicle} in its driveway, its windows bursting as it catches fire.
- finals: N1: Right below the balcony, big in frame, the flames reach the nearest house and its roof caves in, a fountain of sparks bursting up toward the camera.
- opening (sabit): From the very first frame {place} is burning: the house right across from the balcony, close and big in frame, is engulfed in flames from ground to roof as a towering wall of flames races down the {forest} slope behind it.
- tail (sabit): Handheld footage shot from the balcony of a hillside house overlooking the street and the burning slope, high vantage, normal lens, a corner of the balcony railing in the foreground; slight hand shake, {camera}; no zoom, no cuts. Fire spreads only through trees, yards and houses, never along the asphalt; burning vehicles stay whole; no explosions. Never a calm moment. Civilians in everyday clothes, never CGI. Realistic wildfire: towering, roaring, solid flames and thick smoke, never see-through, never thin lines or strips of fire. Raw natural light under an orange smoky sky. Real time, never slow motion, people run at full speed.
- Toplam kombinasyon: 36
- Farklı iskelet (olası): 1 · 40 basışta görülen: 1
- Coğrafi tür (40 basışta): 5
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'N1') ×40
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:yaklasma:forest_edge
- (eksenler 40 basıştan; menü durumu: menüde yok/pasif)
- Toplam kombinasyon: ?
- Farklı iskelet (olası): ? · 40 basışta görülen: 4
- Coğrafi tür (40 basışta): 4
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'Y2') ×13; ('sabit (mod kamerası)', 'sabit', 'Y3') ×11; ('sabit (mod kamerası)', 'sabit', 'Y4') ×10
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:yaklasma:tree_street
- (eksenler 40 basıştan; menü durumu: menüde yok/pasif)
- Toplam kombinasyon: ?
- Farklı iskelet (olası): ? · 40 basışta görülen: 4
- Coğrafi tür (40 basışta): 4
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'Y2') ×13; ('sabit (mod kamerası)', 'sabit', 'Y3') ×11; ('sabit (mod kamerası)', 'sabit', 'Y4') ×10
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:yaklasma:village_woods
- (eksenler 40 basıştan; menü durumu: menüde yok/pasif)
- Toplam kombinasyon: ?
- Farklı iskelet (olası): ? · 40 basışta görülen: 4
- Coğrafi tür (40 basışta): 4
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'Y2') ×14; ('sabit (mod kamerası)', 'sabit', 'Y4') ×10; ('sabit (mod kamerası)', 'sabit', 'Y3') ×10
- Tekdüze eksenler (40 basışta tek değer): yok

## mode:yy
- (eksenler 40 basıştan; menü durumu: menüde)
- Toplam kombinasyon: 12
- Farklı iskelet (olası): 2 · 40 basışta görülen: 2
- Coğrafi tür (40 basışta): 6
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'F_GECIT') ×20; ('sabit (mod kamerası)', 'sabit', 'F_BINA') ×20
- Tekdüze eksenler (40 basışta tek değer): spot=rooftop terrace of a corner building

## mode:yy_v4
- geos: G1: a wide palm-lined boulevard in a Southern Californian city | G2: a busy downtown avenue of brick buildings and glass towers in an American city | G3: a busy avenue of colonial-style buildings and jacaranda trees in Mexico City | G4: a crowded avenue of tall apartment blocks in São Paulo | G5: a busy avenue of Santiago with the Andes rising behind it | G6: a busy shopping street lined with narrow buildings in a Japanese city
- mids: O3: A city bus brakes at the edge, tilts sideways and topples into the fissure in a burst of dust as more road breaks off.
- finals: F3: The corner building on the far edge, big in frame, tilts and collapses into the fissure in a roar of dust.
- opening (sabit): From the very first frame {place} is breaking apart: a wide, jagged earthquake fissure cuts across the street from left to right in front of the camera, asphalt slabs dropping into it as it keeps widening. People sprint away from its edges.
- tail (sabit): Handheld footage shot by a person standing on the rooftop terrace of a corner building diagonally across the street, normal lens; slight hand shake, the camera stays fixed on the fissure, shaking with the quake; no zoom, no cuts. The terrace railing stays at the bottom of the frame the whole time; the camera never moves forward or tilts down into the fissure. The ground keeps shaking and the fissure keeps widening the whole time, never a calm moment. Real earthquake footage: irregular broken asphalt, soil and rock, never thin drawn cracks, never glossy or CGI; no lava, no fire, no glowing light, no explosions. No readable signs or text. Everything moves in real time, never in slow motion, people run at full speed.
- Toplam kombinasyon: 6
- Farklı iskelet (olası): 1 · 40 basışta görülen: 1
- Coğrafi tür (40 basışta): 6
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'F3') ×40
- Tekdüze eksenler (40 basışta tek değer): spot=rooftop terrace of a corner building

## mode:yy_v5
- (eksenler 40 basıştan; menü durumu: menüde yok/pasif)
- Toplam kombinasyon: ?
- Farklı iskelet (olası): ? · 40 basışta görülen: 2
- Coğrafi tür (40 basışta): 6
- En çok tekrar eden 3 iskelet: ('sabit (mod kamerası)', 'sabit', 'F2') ×20; ('sabit (mod kamerası)', 'sabit', 'F1') ×20
- Tekdüze eksenler (40 basışta tek değer): spot=rooftop terrace of a corner building

