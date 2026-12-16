# 🧊 Hat 2 yeşil supercell dolu: açılış güçlendirme + çeşitlendirme (16 Ara 2026)

Sürüm: `hat2-v2 (16 Ara 5)`. Gerçek Kie / GPT / Notion çağrısı yok, testler mock.

## Ne değişti

- **Açılış (sabit, ilk cümle):** dolu ilk karede ön camları kırıyor, huni aynı anda sokağın ötesinde yerde ve çatıları söküyor.
  Talimattaki metin 230 kelimeye sığmadı. Bahadır'ın kısa hâli kullanıldı:
  "In the very first frame giant hailstones are already smashing the windshields of parked cars right in front of the camera under a deep green supercell sky, while a dark tornado already on the ground beyond the street tears roofs apart."
- **Dolu boyutu:** "Hailstones the size of golf balls" aynen. Cümle kısaldı (kasa dolu sahnesi çıktı, ilk 3 sn sakinliğin sebebiydi).
- **İnsanlar:** "Six people sprint at full speed past the camera across the street toward {sığınak}". Yürüme yok, kameranın önünden koşu.
- **Kamera menüsü:** K1 arka kapı (test edildi, yeri aynen, ilk seçenek), K2 dükkân saçağı, K3 araba içi. Üçünde de
  "the camera never pans, turns or follows; one continuous shot, no zoom, no cuts." ("no person or face close to the camera" Bahadır onayıyla çıktı.)
- **Coğrafya menüsü:** G1 Dallas (Reunion Tower), G2 Chicago (Willis Tower, kısa tarif), G3 Washington DC (Washington Monument), G4 Rio (Christ the Redeemer).
  Simge her zaman "close and large right behind the street, clearly recognizable and untouched". Huni simgeye ve kameraya ulaşmaz.
  Sığınak: Dallas gas station, Chicago ve DC building lobby, Rio shop. Rio'da okul otobüsü ve tuğla geçmiyor.
- **Orta havuzu (4-9 sn):** M1 pikap arka camı + sıra sıra ön camlar (test edildi), M2 otobüs durağının cam tavanı, M3 en yakın arabanın sunroof'u + yan camlar.
  Hepsinin sonunda "behind, the tornado keeps tearing roofs apart on the ground".
- **Final havuzu (9-15 sn):** F1 huni sokağın sonundaki binaların çatılarını söker, enkaz ve toz savrulur. F2 huni sokağın ucunda park etmiş arabayı kaldırıp savurur.
  "In the final seconds" yerine "Then". Patlama / ateş / mantar bulutu yok (yasak cümlesi her prompt'ta).
- **Stil eki (Bahadır'ın metni):** "Ordinary civilians in everyday clothes. Real time, never slow motion, people run at full speed. Raw natural light, never glossy or CGI. No readable signs, text or flags."
- **Tekrar önleme:** son 2 üretimin M'si gelmez (3 orta, her seferinde dönüyor). Final 2 seçenek olduğu için kademeli: art arda aynı final gelmez.
  🎲 coğrafyada son 2 coğrafya elenir; menüden seçilen coğrafya elenmez. 🎲 kamerada son 2 üretimin ve re-roll'un kamerası elenir.
  Re-roll (Onay ❌, aynı ✅ Üret düğmesi): seçili kamera korunur; önceki Onay'ın coğrafyası (🎲 ise), M'si ve F'si elenir.
  Geçmiş Notion "Eksenler"den (iptaller sayılmaz), okunamazsa süreç hafızası.
- **Kapılar:** ilk cümlede build-up fiili yok (rises, builds, approaches, forms, begins, starts, gathers, slowly, drops),
  "tornado already on the ground" ve "smashing the windshields" zorunlu, temas fiili, kelime ≤230, karakter ≤1400, metin birebir.
  ✋ Onay kapısı (c2ff2b4) aynen: Kie çağrısı Onay olmadan yapılmaz.
- **Bot akışı:** 🆕 Hat 2 → 🧊 DOLU → coğrafya (G1-G4 + 🎲) → kamera (K1-K3 + 🎲, "✓ son") → onay metni → ✅ Üret.
  Sohbette kalmış eski düğmeler (h2ok:h2d:K1 gibi) 🎲 coğrafyayla çalışır.

Not: talimattaki test maddesi "tornado is already on the ground" diyordu. Kısaltılmış açılışta "is" yok, test "tornado already on the ground" arıyor.

## Sınırlar (72 birleşimin hepsi sığıyor, hiçbiri seçimden çıkmadı)

| | Birleşim | Kelime | Karakter |
|---|---|---|---|
| En uzun | G4 Rio + K3 araba içi + M1 + F1 | 229 | 1351 |
| En kısa (kelime) | G3 DC + K1 arka kapı + M2 + F2 | 214 | 1267 |
| En kısa (karakter) | G3 DC + K1 arka kapı + M3 + F2 | 215 | 1261 |

İlk denemede Rio + K3 + F1 iki birleşimde 231 kelime çıktı. F1'de "into the air" yerine "skyward" yazıldı (Bahadır'ın "sorma, orta/final kısalt" talimatı).

## Örnek 3 tam prompt

**1) Chicago · K3 araba içi · M3 · F1 (225 kelime / 1336 karakter)**

> In the very first frame giant hailstones are already smashing the windshields of parked cars right in front of the camera under a deep green supercell sky, while a dark tornado already on the ground beyond the street tears roofs apart. Hailstones the size of golf balls bounce off a dark red pickup truck at the curb. Six people sprint at full speed past the camera across the street toward a building lobby. The nearest car's sunroof caves in under the hail and its side windows burst; behind, the tornado keeps tearing roofs apart on the ground. Then the tornado reaches the buildings at the street's end, ripping off roofs and hurling debris and dust skyward. No explosions, fire or mushroom clouds; the tornado never reaches the camera or Willis Tower. Filmed from the driver's seat of a parked car through its windshield, at chest height, steady; hailstones hit the windshield in front of the lens; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. Ordinary civilians in everyday clothes. Real time, never slow motion, people run at full speed. Raw natural light, never glossy or CGI. No readable signs, text or flags. Setting: a downtown Chicago street, Willis Tower, a very tall black stepped skyscraper with two antennas, close and large right behind the street, clearly recognizable and untouched.

**2) Rio de Janeiro · K2 dükkân saçağı · M2 · F2 (223 kelime / 1304 karakter)**

> In the very first frame giant hailstones are already smashing the windshields of parked cars right in front of the camera under a deep green supercell sky, while a dark tornado already on the ground beyond the street tears roofs apart. Hailstones the size of golf balls bounce off a dark red pickup truck at the curb. Six people sprint at full speed past the camera across the street toward a shop. Hail smashes a nearby bus stop's glass roof, scattering shards across the sidewalk; behind, the tornado keeps tearing roofs apart on the ground. Then the tornado crosses the street's far end, lifting a parked car into the air and flinging it away. No explosions, fire or mushroom clouds; the tornado never reaches the camera or Christ the Redeemer. Filmed from under the awning of a shop doorway on the sidewalk, at chest height, steady, looking along the street; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. Ordinary civilians in everyday clothes. Real time, never slow motion, people run at full speed. Raw natural light, never glossy or CGI. No readable signs, text or flags. Setting: a Rio de Janeiro street, Christ the Redeemer, the giant white statue with open arms on the mountain peak, close and large right behind the street, clearly recognizable and untouched.

**3) Dallas · K1 arka kapı · M1 · F1 (218 kelime / 1285 karakter)**

> In the very first frame giant hailstones are already smashing the windshields of parked cars right in front of the camera under a deep green supercell sky, while a dark tornado already on the ground beyond the street tears roofs apart. Hailstones the size of golf balls bounce off a dark red pickup truck at the curb. Six people sprint at full speed past the camera across the street toward a gas station. The pickup's rear window shatters, then windshields along the street burst one by one; behind, the tornado keeps tearing roofs apart on the ground. Then the tornado reaches the buildings at the street's end, ripping off roofs and hurling debris and dust skyward. No explosions, fire or mushroom clouds; the tornado never reaches the camera or Reunion Tower. Filmed from the open rear door of a car parked right behind the pickup, at chest height, steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. Ordinary civilians in everyday clothes. Real time, never slow motion, people run at full speed. Raw natural light, never glossy or CGI. No readable signs, text or flags. Setting: a downtown Dallas street, Reunion Tower, a tall concrete tower topped by a lattice ball, close and large right behind the street, clearly recognizable and untouched.

## Değişen dosyalar

- `core/hat2.py`: v2 (kamera/coğrafya/orta/final havuzları, seçim + tekrar önleme, Onay satırları, kapılar). v1 kalıbı `MODES_V1` altında duruyor.
- `core/kamera_menu.py`: Hat 2 kameraları K1-K3 + "✓ son".
- `core/prompt_generator.py`: Hat 2 için Notion eksen geçmişi + coğrafya/kamera seçimi.
- `main.py`, `bot.py`: `hat2_geo` geçişi, coğrafya → kamera → onay → üret adımları, eski olay adı etiketi.
- Testler: yeni `tests/test_hat2_dolu_v2_16ara5.py` (16 test). v1 metnini kilitleyen 5 dosyadaki testler v2'ye güncellendi
  (`test_birlesik_16ara`, `test_mod_duzeltme_16ara2`, `test_test_turu_16ara3`, `test_hat2_onay_16ara4`, `test_donma_firtina`).

## Testler

Tam paket çevrimdışı, 4 grupta sırayla (`run_tests_offline.py --modules`): 570 + 644 + 409 + 655 = **2278 test, hepsi yeşil**
(önceki tur 2262; +16 yeni). Ağ denemesi 0, gerçek dosyalarda değişiklik yok. Hat 2 ile ilgili 6 modül son açıklama düzeltmesinden
sonra tekrar koştu: 107 test yeşil.

## Commit / deploy

- Commit: **620beef** (`git push origin master:main`, 6f7355b..620beef). Push öncesi Railway boştaydı (son üretim 16:11 UTC
  bitti, devam eden deploy yok).
- GitHub Actions CI 49853799861: **success**.
- Railway deploy **e309926d: SUCCESS** (16 Ara, 620beef); ca108b87 REMOVED.
