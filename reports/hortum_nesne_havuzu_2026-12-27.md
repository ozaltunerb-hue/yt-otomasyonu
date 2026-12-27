# 🌪️ Hortum karaya vurur · ⭐ Hit kopyası (hortum) HAT 1 · h3 nesne havuzu (27 Aralık 2026)

Gerçek GPT/Kie çağrısı yapılmadı. Taban: b9362bd. Neden: tekne her hortum videosunda havaya kalktı, üç yeniden üretimin üçü de C_TEKNE geldi.

## 1) Neden hep C_TEKNE geliyordu

Kodda C_TEKNE'yi seçtiren bir "koruma" kuralı yoktu; "koruma" yalnız Onay'da görünen kanıt etiketiydi. Zorlayan, orta+final çiftinde "son 3 tekrar etmez" kuralıydı: iptalleri görmediği için yeniden üretimde C2 elenmiş kalıyor, C_TEKNE tek aday oluyordu.

## 2) Değişen

- C_TEKNE pasif. Yerine C_NESNE: N_YELKEN, N_BALIKCI, N_ARABA, N_KAMYONET. Metinler talimattaki gibi, nesne Setting satırında da geçiyor (N_ARABA hariç).
- Havuz tek orta sayılır, C2 ile aynı sırada döner.
- Kie'ye gönderilen son nesne tekrar gelmez; yelkenli iki başka nesneden önce gelmez. Eski C_TEKNE üretimleri yelkenli sayılır.
- Aynı orta (nesne havuzu ya da C2) üç Onay üst üste gelmez. Bu yalnız botun kendi hafızasında tutulur, iptaller nesne geçmişine girmez.
- Prompt'ta bus / taxi geçerse Kie öncesi kapı durdurur.

## 3) Aktif ortalar

C2 ve C_NESNE (dört nesne). Her biri HIT ve F_KILPAYI finaliyle.

## 4) Sınırı aşan 30 birleşim (160 içinden; hepsi F_KILPAYI finalli, seçilmiyor, karar bekliyor)

| Şehir | Kamera | Nesne | Kelime | Karakter |
|---|---|---|---|---|
| New York limanı | K2 | N_YELKEN | 237 | 1402 |
| New York limanı | K2 | N_BALIKCI | 239 | 1410 |
| New York limanı | K2 | N_ARABA | 231 | 1367 |
| New York limanı | K2 | N_KAMYONET | 241 | 1420 |
| New York limanı | K4 | N_BALIKCI | 232 | 1372 |
| New York limanı | K4 | N_KAMYONET | 234 | 1382 |
| New York limanı | K5 | N_YELKEN | 233 | 1378 |
| New York limanı | K5 | N_BALIKCI | 235 | 1386 |
| New York limanı | K5 | N_KAMYONET | 237 | 1396 |
| San Francisco | K2 | N_YELKEN | 237 | 1403 |
| San Francisco | K2 | N_BALIKCI | 239 | 1411 |
| San Francisco | K2 | N_ARABA | 231 | 1368 |
| San Francisco | K2 | N_KAMYONET | 241 | 1421 |
| San Francisco | K4 | N_BALIKCI | 232 | 1373 |
| San Francisco | K4 | N_KAMYONET | 234 | 1383 |
| San Francisco | K5 | N_YELKEN | 233 | 1379 |
| San Francisco | K5 | N_BALIKCI | 235 | 1387 |
| San Francisco | K5 | N_KAMYONET | 237 | 1397 |
| Seattle | K2 | N_YELKEN | 233 | 1384 |
| Seattle | K2 | N_BALIKCI | 235 | 1392 |
| Seattle | K2 | N_KAMYONET | 237 | 1402 |
| Seattle | K5 | N_BALIKCI | 231 | 1368 |
| Seattle | K5 | N_KAMYONET | 233 | 1378 |
| Rio | K2 | N_YELKEN | 235 | 1393 |
| Rio | K2 | N_BALIKCI | 237 | 1401 |
| Rio | K2 | N_KAMYONET | 239 | 1411 |
| Rio | K4 | N_KAMYONET | 232 | 1373 |
| Rio | K5 | N_YELKEN | 231 | 1369 |
| Rio | K5 | N_BALIKCI | 233 | 1377 |
| Rio | K5 | N_KAMYONET | 235 | 1387 |

## 5) Seattle + K2 (N_KAMYONET + HIT, 225 kelime / 1346 karakter)

0-4s: The tornado makes landfall and crosses the seafront road in a wall of spray and debris. Six people run away from the tornado, sprinting toward the camera, nobody standing still. 4-9s: The tornado tears a parked delivery van off the quay road and lifts it into the air. 9-15s: It tears the roof from a nearby waterfront building, scattering debris across the quay. Handheld footage filmed through an open upper-floor window of the building on the opposite corner, at the same height, looking diagonally along the coastal street, high vantage; slight hand shake, the camera stays fixed, tilting only slightly, never descending, the camera never pans, turns or follows, the open window frame at one side; one continuous shot, no zoom, no cuts, no person or face close to the camera. Setting: a Seattle waterfront of brick buildings and piers, wide quay road, the Space Needle right behind, with cars parked along the quay, and a delivery van parked on the quay road. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. The Space Needle stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched. Nonstop action from the first frame to the last.

## 6) Testler

Yeni kilit: `tests/test_hortum_nesne_27ara2.py` (11 test, 800 simüle seçim). Altın prompt kilidi ve Amalfi kilidi değiştirilmedi.

Tam paket: 2531 test, 0 hata, 0 başarısız. İlk koşuda 40 parçanın 6'sı aynı anda takılıp süre sınırında kesildi; o parçaların 18 modülü tek tek yeniden koşuldu, hepsi yeşil. Takılmanın nedeni bulunamadı.
