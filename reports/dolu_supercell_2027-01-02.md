# 🧊 Dolu · Yeşil supercell (Hat 2): yeni açılış, tek simge, sürekli hasar (2 Oca 2027)

Kie ve GPT çağrısı yapılmadı. Yalnız bu mod değişti; ⭐ Hit kopyası (dolu) dahil diğer bütün modlar aynı.

## Ne değişti
- Açılış, insan ve golf topu cümlesi Bahadır'ın metni birebir; sığınak ifadeleri çıktı.
- Ortaların arka planı: "behind, the funnel flings cars and uprooted trees through the air".
- Stil ekine "Hail keeps shattering glass the whole time." eklendi ("Real time..." cümlesinden önce).
- Yasak cümlesinden simge adı çıktı; simge yalnız Setting'de, her promptta tek kez.
- Finaller, K1/K2, Setting ve stil ekinin kalanı aynı.
- Son denetim artık yeni açılışı, insan cümlesini, orta arka planını, sürekli dolu cümlesini ve tek simgeyi arıyor.
- Onay: "Açılış (0-4s)" satırı eklendi, "sığınak" çıktı, test notu yeni açılışa göre yazıldı.

## 60 birleşim (kelime / karakter, sınır 230 / 1400)
Hepsi sığıyor. En uzun kelime 229, en çok karakter 1388 (Chicago K2).

| | M1 F1 | M1 F2 | M2 F1 | M2 F2 | M3 F1 | M3 F2 |
|---|---|---|---|---|---|---|
| Dallas K1 | 225 / 1355 | 226 / 1349 | 226 / 1362 | 227 / 1356 | 225 / 1348 | 226 / 1342 |
| Dallas K2 | 227 / 1373 | 228 / 1367 | 228 / 1380 | 229 / 1374 | 227 / 1366 | 228 / 1360 |
| Chicago K1 | 225 / 1363 | 226 / 1357 | 226 / 1370 | 227 / 1364 | 225 / 1356 | 226 / 1350 |
| Chicago K2 | 227 / 1381 | 228 / 1375 | 228 / 1388 | 229 / 1382 | 227 / 1374 | 228 / 1368 |
| Washington DC K1 | 221 / 1339 | 222 / 1333 | 222 / 1346 | 223 / 1340 | 221 / 1332 | 222 / 1326 |
| Washington DC K2 | 223 / 1357 | 224 / 1351 | 224 / 1364 | 225 / 1358 | 223 / 1350 | 224 / 1344 |
| Rio de Janeiro K1 | 221 / 1328 | 222 / 1322 | 222 / 1335 | 223 / 1329 | 221 / 1321 | 222 / 1315 |
| Rio de Janeiro K2 | 223 / 1346 | 224 / 1340 | 224 / 1353 | 225 / 1347 | 223 / 1339 | 224 / 1333 |
| Calgary K1 | 224 / 1350 | 225 / 1344 | 225 / 1357 | 226 / 1351 | 224 / 1343 | 225 / 1337 |
| Calgary K2 | 226 / 1368 | 227 / 1362 | 227 / 1375 | 228 / 1369 | 226 / 1361 | 227 / 1355 |

## Kapılar
60 birleşimin hepsi açılış, olay, dolu sahne, temas / yavaş fiil, yasak fiil ve Kie öncesi son denetimden geçiyor. "flings" yasak
listede değil, istisna eklenmedi.

## Örnek 1: Dallas + K1 + M1 + F1, 225 / 1355

```text
Giant hailstones are already smashing into a dark red pickup truck and the parked cars right in front of the camera, big in frame, under a deep green supercell sky, while a huge dark rotating funnel already reaches from the green cloud to the ground just behind the buildings, tearing roofs apart. Six people already sprint toward the camera, nobody standing still. Golf-ball hail piles up white in the pickup's bed. The pickup's rear window shatters, then windshields burst one by one; behind, the funnel flings cars and uprooted trees through the air. Then the funnel reaches the buildings at the street's end, hurling their roofs skyward. No explosions, fire or mushroom clouds; the funnel never reaches the camera. Filmed from the open rear door of a car parked right behind the pickup, at chest height, steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. Ordinary civilians in everyday clothes. Hail keeps shattering glass the whole time. Real time, never slow motion, people run at full speed. Raw natural light, never glossy or CGI. No readable signs, text or flags. The tornado is a clearly visible rotating funnel, never a smoke cloud. Setting: a downtown Dallas street, Reunion Tower, a tall concrete tower topped by a lattice ball, close and large right behind the street, clearly recognizable and untouched.
```

## Örnek 2: Chicago + K2 + M2 + F2, 229 / 1382

```text
Giant hailstones are already smashing into a dark red pickup truck and the parked cars right in front of the camera, big in frame, under a deep green supercell sky, while a huge dark rotating funnel already reaches from the green cloud to the ground just behind the buildings, tearing roofs apart. Six people already sprint toward the camera, nobody standing still. Golf-ball hail piles up white in the pickup's bed. Hail smashes a bus stop's glass roof, scattering shards across the sidewalk; behind, the funnel flings cars and uprooted trees through the air. Then the funnel crosses the street's far end, flinging a parked car into the air. No explosions, fire or mushroom clouds; the funnel never reaches the camera. Filmed from under the awning of a shop doorway on the sidewalk, at chest height, steady, looking along the street; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. Ordinary civilians in everyday clothes. Hail keeps shattering glass the whole time. Real time, never slow motion, people run at full speed. Raw natural light, never glossy or CGI. No readable signs, text or flags. The tornado is a clearly visible rotating funnel, never a smoke cloud. Setting: a downtown Chicago street, Willis Tower, a very tall black stepped skyscraper with two antennas, close and large right behind the street, clearly recognizable and untouched.
```

## Testler
Yeni: tests/test_dolu_supercell_2oca.py (8 test). Tam paket önce 2666, sonra 2674. Beş özet kaydında (tests/fixtures/pre_*.json)
yalnız "hat2:dolu_supercell" satırı güncellendi.
