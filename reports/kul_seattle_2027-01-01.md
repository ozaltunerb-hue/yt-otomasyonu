# 🌋 Kül bulutu Hit kopyası: Washington → Seattle / Space Needle, 1 Oca 2027

Kie ve GPT çağrısı yapılmadı. Hawaii, Napoli ve diğer bütün modların metinleri bayt bayt aynı (2902 prompt karşılaştırıldı).

## Ne değişti
- Menüde Washington yerine **🇺🇸 Seattle** (V9). Washington (V8) pasif, metni kayıtta. Yeni anahtar, V8'in Notion geçmişi ve
  paylaşılmış birleşimleri Seattle'a sayılmasın diye.
- Tek kamera: K4 Balkon (Seattle Center'ın karşısında üçüncü kat). Diğer kameralar bu coğrafyada seçilemez.
- Sahne, kamera ve açılış talimattan birebir. Stil eki ve sabit kamera kısıtları v11'den aynen (terrace/roadside → balcony railing).
- Orta: "The cloud swallows the skyscrapers one by one as the monorail train brakes to a halt on its track." (19 kelime / 98 karakter; v11 ortası 23 / 113)
- Final: "The cloud swallows the Space Needle and slams into the buildings around it, the disc at its top vanishing last."

## Kelime / karakter
| Birleşim | Kelime | Karakter |
|---|---|---|
| Seattle, K4, M_DIREK (tek birleşim) | 221 / 230 | 1307 / 1400 |

## Kapılar
- Açılış kapısı ve olay kontrolü geçiyor, istisna gerekmedi.
- Üç istisna, yalnız Seattle'ın birebir cümleleri için: "rolling over" (yasak fiil), "a dozen people" (sayısız kalabalık),
  "a dozen" = 12 kişi (dolu sahne sayacı).
- Simge kuralı (17 Ara): Mount Rainier burada simge değil patlayan volkan; simge Space Needle finalde yutulur ("untouched" satırı yok).

## Eski Washington promptu (K1, 229 kelime / 1317 karakter)
```
0-4s: A pyroclastic cloud races down the volcano’s flank and slams into the far side of the wide town square with a lumber mill with a tall water tower of a fir-lined town below Mount St. Helens, pickup trucks and a school bus parked along the roadside, with an open stretch of road between the camera and the first houses. Glowing lava streaks down the volcano's cone. Five people watch from rooftops; from the first frame twelve villagers sprint toward the camera right below it, big in frame. 4-9s: One falls; right in front of him a power pole crashes across the road in sparks, and he scrambles up and runs on. 9-15s: The cloud swallows the water tower and slams into the houses around the square. Handheld footage shot by a person standing at a hillside road bend above the town, high vantage looking across the rooftops toward the erupting volcano; slight hand shake, the camera stays fixed, tilting down no more than slightly and never descending, the erupting volcano always visible in the upper third of the frame, a corner of the roadside railing in the foreground; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags.
```

## Seattle promptu
```
0-4s: In the very first frame Mount Rainier is already erupting and a colossal grey ash cloud is already rolling over the downtown towers toward the camera. On the street right below the camera a dozen people already sprint toward the camera, cars already speeding away. 4-9s: The cloud swallows the skyscrapers one by one as the monorail train brakes to a halt on its track. 9-15s: The cloud swallows the Space Needle and slams into the buildings around it, the disc at its top vanishing last. Filmed on a phone from a third-floor balcony directly across the street from Seattle Center. The Space Needle stands one block away, huge in frame; the Seattle Monorail runs on its elevated track across the left side with a train on it; downtown skyscrapers behind, snow-capped Mount Rainier on the right horizon. Natural colors, late afternoon light. Slight hand shake, the camera stays fixed, tilting down no more than slightly and never descending, the erupting volcano always visible in the upper third of the frame, a corner of the balcony railing in the foreground; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags.
```

## 1 Oca (7): orta cümle v11 hit'inkine döndü
Gökdelen + monoray cümlesi çıktı, yerine v11 hit ortası birebir geldi. Yukarıdaki orta cümle, 221 / 1307 sayısı ve Seattle promptu eski
hâldir. Diğer 2902 prompt bayt bayt aynı. Yeni: 225 / 230 kelime, 1322 / 1400 karakter. Yeni istisna yok.
```
0-4s: In the very first frame Mount Rainier is already erupting and a colossal grey ash cloud is already rolling over the downtown towers toward the camera. On the street right below the camera a dozen people already sprint toward the camera, cars already speeding away. 4-9s: One falls; right in front of him a power pole crashes across the road in sparks, and he scrambles up and runs on. 9-15s: The cloud swallows the Space Needle and slams into the buildings around it, the disc at its top vanishing last. Filmed on a phone from a third-floor balcony directly across the street from Seattle Center. The Space Needle stands one block away, huge in frame; the Seattle Monorail runs on its elevated track across the left side with a train on it; downtown skyscrapers behind, snow-capped Mount Rainier on the right horizon. Natural colors, late afternoon light. Slight hand shake, the camera stays fixed, tilting down no more than slightly and never descending, the erupting volcano always visible in the upper third of the frame, a corner of the balcony railing in the foreground; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags.
```

## 1 Oca (8): kül sütunu Rainier'in zirvesinden + tek Space Needle
20:17 üretiminde Rainier sakin kaldı, bulut gökdelenlerin arkasından bağımsız bir sütun olarak çıktı ve ikinci bir Space Needle çizildi.
Açılışın ilk cümlesi değişti, "The Space Needle stands" yerine "A single Space Needle stands" geldi, "Natural colors, late afternoon
light." silindi. Orta, final ve stil eki aynen. Diğer 2902 prompt bayt bayt aynı. 226 / 230 kelime, 1323 / 1400 karakter.
- Kapılar: açılış ve olay kontrolü geçiyor. "rolling over" istisnası birebir cümleye bağlı olduğu için yeni cümleye taşındı (yalnız
  kül Seattle). "blasting" açılış kapısında yasak değil.
- Onay (yalnız gösterim): "Yer" satırı "third-floor balcony across the street from Seattle Center"; karşılaştırma satırında monoray
  maddesi yerine "kül sütunu Rainier'in zirvesinden mi çıkıyor, kadrajda tek Space Needle mı var".
```
0-4s: In the very first frame a towering ash column is already blasting from Mount Rainier's summit and its colossal grey cloud is already rolling over the downtown towers toward the camera. On the street right below the camera a dozen people already sprint toward the camera, cars already speeding away. 4-9s: One falls; right in front of him a power pole crashes across the road in sparks, and he scrambles up and runs on. 9-15s: The cloud swallows the Space Needle and slams into the buildings around it, the disc at its top vanishing last. Filmed on a phone from a third-floor balcony directly across the street from Seattle Center. A single Space Needle stands one block away, huge in frame; the Seattle Monorail runs on its elevated track across the left side with a train on it; downtown skyscrapers behind, snow-capped Mount Rainier on the right horizon. Slight hand shake, the camera stays fixed, tilting down no more than slightly and never descending, the erupting volcano always visible in the upper third of the frame, a corner of the balcony railing in the foreground; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags.
```
