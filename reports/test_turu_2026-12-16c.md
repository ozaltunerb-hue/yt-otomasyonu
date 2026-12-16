# 16 Aralık (3): test turu düzeltmeleri

Kapsam: 🌋 volkan bombası Hat 1, St. Louis (bütün modlar), 🆕 Hat 2 dolu, 🌊 dev dalga Hat 1 finali, 🌧 yağmur bombası.
Başka moda dokunulmadı. Silinen bir şey yok; eski metinler `*_eski_16ara3` / `replacements_16ara` / pasif listelerde duruyor.

## 1. 🌋 Volkan bombası
- Taşlar: "Dark volcanic rocks glowing at their cracks rain down, with no light trails behind them, and slam into a village street..."
- Yakınlık: açılışa "the nearest rocks slam into the street right below the terrace" eklendi. "Four people" yerine "Seven people".
- Final: yeni beat F_KAPUT ("crushes the hood of a parked pickup truck right below the terrace, its windshield shattering"). Eski F_HIT pasif, metni duruyor.
- Stil ekine: "No explosions, no fireballs, no mushroom clouds; impacts throw up dust, sparks and debris."
- Kapı: streak, trail, comet, meteor, fireball, projectile, erupts/bursts into flames, explode, explosion. İstisna yalnız iki olumsuz kalıp ("with no light trails behind them", "No explosions, no fireballs, no mushroom clouds").
- Bahadır kararları (sınır 230/1400 için):
  - Açılıştaki "from the erupting volcano" çıktı (volkan kamera cümlesinde iki kez geçiyor).
  - Yakın insan satırının kısa hâli: "No person or face close to the camera."
  - Ortada yalnız "A projectile" yerine "A glowing rock".
  - K4 (balkon) ve K5 (düz çatı) kameralarında "right below the terrace" yerine "right below the camera".
- Sonuç: 12 birleşim (Washington, Hawaii, Napoli × 4 kamera), en uzun 227 kelime / 1398 karakter. Antigua sığmıyor, seçilmez.

## 2. St. Louis ve Hat 2 Dallas
- St. Louis pasif: sel S8 ve köprü G5. New Orleans'taki "St. Louis Cathedral" başka şehir, dokunulmadı.
- Köprüde "en az 3 coğrafya, yarısı ABD" kuralı için yeni G9 Chicago (Bahadır kararı): "Setting: a Chicago riverside street with a steel bascule bridge and the Willis Tower." Köprü 72/72 sığıyor.
- Hat 2 dolu: hikâyede yalnız "riverfront street in St. Louis" yerine "downtown street in Dallas". Coğrafya cümlesi talimattan birebir.
- Sınır için tek tekrar birleştirildi: yakın simge satırı coğrafya cümlesiyle aynı şeyi söylüyordu. "clearly recognizable and untouched" kısıtı coğrafya cümlesinin sonuna geçti, ikinci "standing" çıktı. 230 kelime / 1311 karakter.

## 3. 🌊 Dev dalga finali
- F1 balkon kameralarında (K1, K2, K4) aynen. K5 (köşe çatı) için "Right below the camera,". Başka kelime değişmedi.

## 4. 🌧 Yağmur bombası
- Açılış (Bahadır'ın son hâli, eskisinin tamamının yerine): "...bending trees flat as eight people sprint for cover across the street." Sonra göl cümlesi geliyor. "explodes" kalmadı (kapı + test).
- F3 (Bahadır'ın kısa hâli): "The wind blast rips the moored boats loose and slams them onto the pier."
- Kamera cümlesinin sonuna: "the camera never tilts, pans or zooms, the frame stays the same from first to last second;"
- Kelime tavanı için birleştirilen tekrarlar (hepsi stil ekinde):
  - (a) Göl cümlesinin stil ekindeki kopyası. Cümle hikâyede duruyor.
  - (b) Ortak ekin kamera kısmı: "the camera stays fixed at the same height and position throughout, never pans, turns or follows; one continuous shot, no zoom". Bunu kamera cümlesi karşılıyor. "frame stays the same" sabit konumu ve dönmemeyi söylüyor. "one continuous shot" ise "no cuts" ile aynı.
  - (c) "natural light": ışık zaten ayrı cümlede veriliyor.
- Setting'deki simge adı kaldı (10 Ara kuralı).
- Rüzgârdaki "blast" patlama değil. Hikâye patlama kapısı bu iki birebir ifadeyi saymıyor. Açılış temas kapısına "hits the ground" eklendi.
- Sonuç: 72 birleşimin 64'ü sığıyor, F3 bunların 33'ünde. Seattle otel balkonunun 8 birleşiminin hepsi sığıyor: 223-227 kelime.

## Testler
- 2243 test: 4 grup sırayla (754, 459, 394, 612), en sonda ayrı olarak test_frame_axis (24). Hepsi yeşil, ağ denemesi 0.
- Yeni test dosyası: tests/test_test_turu_16ara3.py (12 test).
- Tüm kombinasyonlar ve 40 tohum snapshot'ı: fark yalnız bomba, dalga (yalnız K5 tohumları), sel, köprü, yağmur ve Hat 2'de. Diğer modlarda fark 0. Normal hat prompt_snapshot çıktısı önce/sonra birebir aynı (marina farkı eskiden beri var).

## Örnek prompt'lar
### Volkan bombası, Washington, hit kamerası (222 kelime / 1371 karakter)
0-4s: Dark volcanic rocks glowing at their cracks rain down, with no light trails behind them, and slam into a village street in a Washington State town of wooden houses below the erupting Mount St. Helens, punching through roofs and igniting cars; the nearest rocks slam into the street right below the terrace. Seven people sprint away, dodging around the burning vehicles as the village transforms into a fiery maze. 4-9s: A glowing rock collides with a shop sign, sending it crashing down, narrowly missing a fleeing pedestrian. 9-15s: Another glowing boulder bounds along the street and crushes the hood of a parked pickup truck right below the terrace, its windshield shattering. Handheld footage shot by a person standing on a rooftop terrace across the street, facing the erupting volcano, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows, the erupting volcano always visible above the rooftops; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. No explosions, no fireballs, no mushroom clouds; impacts throw up dust, sparks and debris. No person or face close to the camera.

### Hat 2 dolu, Dallas (230 kelime / 1311 karakter)
In the very first frame giant hailstones are already smashing into the parked cars of a downtown street in Dallas under a deep green-tinted supercell sky. Hailstones the size of golf balls bounce off the asphalt and pile up white in the bed of a dark red pickup truck parked at the curb right in front of the camera. Six people sprint across the street into a gas station. The pickup's rear window shatters, then the windshields of the parked cars along the street burst one after another and the gas station's front windows smash. In the final seconds a dark funnel drops from the base of the green cloud beyond the last buildings and touches down. Filmed from the open rear door of a car parked right behind the pickup, at chest height, steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, never hi-vis PPE on civilians; no white hazmat suits. Raw natural light matching the weather, never glossy or CGI. Real time, never slow motion, people run at full speed. No readable signs, text or flags. Setting: a downtown Dallas street, Reunion Tower — a tall concrete tower topped by a lattice ball — standing close and large right behind the street, clearly recognizable and untouched.

### Yağmur bombası, Seattle, otel balkonu (M1, F3, L1) (225 kelime / 1302 karakter)
0-4s: In the very first frame a solid grey wall of torrential rain pours straight down from the black cloud base onto the town, and where it hits the ground a white sheet of wind-driven spray blasts outward across the street, bending trees flat as eight people sprint for cover across the street. The rain falls from the sky; the lake stays below its banks, no wave comes out of the lake. 4-9s: The burst of wind races across the lakeside park, flattening the trees; eight people run into the hotel lobby. 9-15s: The wind blast rips the moored boats loose and slams them onto the pier. Dark storm light. Handheld footage filmed from the balcony of a lakeside hotel, high vantage looking at the lake and the waterfront; slight hand shake, the camera never tilts, pans or zooms, the frame stays the same from first to last second; no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. No explosions, no fireballs, no giant splashes. The Space Needle stands close and large right behind the action, clearly recognizable, standing and untouched. Setting: the Lake Union waterfront in Seattle with houseboats, beside the Space Needle.

