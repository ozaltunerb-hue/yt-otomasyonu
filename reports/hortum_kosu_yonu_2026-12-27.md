# 🌪️ Hortum karaya vurur · ⭐ Hit kopyası (hortum) HAT 1 · h2 (27 Aralık 2026)

Gerçek GPT/Kie çağrısı yapılmadı. Taban: 5a0d5c2. Neden: 27 Aralık Seattle testinde (K2, C2) insanlar hortuma doğru koştu, biri 15 saniye kıpırdamadı.

## 1) Değişen metin

| Yer | Eski | Yeni |
|---|---|---|
| Açılış, 2. cümle | Six people run away from the tornado. | Six people run away from the tornado, sprinting toward the camera, nobody standing still. |
| Final havuzu | HIT | HIT + F_KILPAYI: It tears the roof from a nearby waterfront building; a running man falls, the roof crashes down right beside him, and he scrambles up and runs. |

Açılışın ilk cümlesi, orta havuzu, kameralar, coğrafyalar, simgeler ve stil eki aynı.

## 2) Seçim kuralı

- Aynı final üst üste gelmez; iptal edilen Onay da sayılır. Bot yeniden başlarsa Notion'daki son kayda bakılır.
- Eski kayıtların finali HIT olduğu için ilk Onay F_KILPAYI ile gelir.
- Orta ve final birlikte çift olarak takip edilir, son 3 çift tekrar etmez. Eski "aynı orta üst üste gelmez" kuralı bu modda bu yüzden değişti: iki eksen de sırayla dönseydi dört çiftin yalnız ikisi gelirdi.
- Menüden seçilen şehir ve kamera yeniden üretimde korunur. 🎲 seçilirse eskisi gibi değişebilir.

## 3) Seattle + K2 + C2 + F_KILPAYI (226 kelime / 1364 karakter)

> 0-4s: The tornado makes landfall and crosses the seafront road in a wall of spray and debris. Six people run away from the tornado, sprinting toward the camera, nobody standing still. 4-9s: The tornado slams into the first harbor-front house and its whole front wall bursts apart. 9-15s: It tears the roof from a nearby waterfront building; a running man falls, the roof crashes down right beside him, and he scrambles up and runs. Handheld footage filmed through an open upper-floor window of the building on the opposite corner, at the same height, looking diagonally along the coastal street, high vantage; slight hand shake, the camera stays fixed, tilting only slightly, never descending, the camera never pans, turns or follows, the open window frame at one side; one continuous shot, no zoom, no cuts, no person or face close to the camera. Setting: a Seattle waterfront of brick buildings and piers, wide quay road, the Space Needle right behind, with cars parked along the quay. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. The Space Needle stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched. Nonstop action from the first frame to the last.

## 4) Sınır kontrolü (kelime / karakter, en fazla 230 / 1400)

64 birleşimin hepsi sığıyor. En uzun 230 kelime / 1383 karakter.

| Coğrafya | Kamera | C2 + HIT | C_TEKNE + HIT | C2 + F_KILPAYI | C_TEKNE + F_KILPAYI |
|---|---|---|---|---|---|
| New York limanı | K1 | 207 / 1263 | 207 / 1248 | 219 / 1319 | 219 / 1304 |
| New York limanı | K2 | 218 / 1326 | 218 / 1311 | 230 / 1382 | 230 / 1367 |
| New York limanı | K4 | 211 / 1288 | 211 / 1273 | 223 / 1344 | 223 / 1329 |
| New York limanı | K5 | 214 / 1302 | 214 / 1287 | 226 / 1358 | 226 / 1343 |
| San Francisco | K1 | 207 / 1264 | 207 / 1249 | 219 / 1320 | 219 / 1305 |
| San Francisco | K2 | 218 / 1327 | 218 / 1312 | 230 / 1383 | 230 / 1368 |
| San Francisco | K4 | 211 / 1289 | 211 / 1274 | 223 / 1345 | 223 / 1330 |
| San Francisco | K5 | 214 / 1303 | 214 / 1288 | 226 / 1359 | 226 / 1344 |
| Seattle | K1 | 203 / 1245 | 203 / 1230 | 215 / 1301 | 215 / 1286 |
| Seattle | K2 | 214 / 1308 | 214 / 1293 | 226 / 1364 | 226 / 1349 |
| Seattle | K4 | 207 / 1270 | 207 / 1255 | 219 / 1326 | 219 / 1311 |
| Seattle | K5 | 210 / 1284 | 210 / 1269 | 222 / 1340 | 222 / 1325 |
| Rio | K1 | 205 / 1254 | 205 / 1239 | 217 / 1310 | 217 / 1295 |
| Rio | K2 | 216 / 1317 | 216 / 1302 | 228 / 1373 | 228 / 1358 |
| Rio | K4 | 209 / 1279 | 209 / 1264 | 221 / 1335 | 221 / 1320 |
| Rio | K5 | 212 / 1293 | 212 / 1278 | 224 / 1349 | 224 / 1334 |

## 5) Testler

- Tam paket: 2520 test, 0 hata, 0 başarısız, ağ denemesi 0.
- Yeni kilit `tests/test_hortum_kosu_27ara.py` (11 test): açılış her prompt'ta, ilk Onay F_KILPAYI, dönüşüm, yeniden üretimde şehir ve kamera, Seattle K2 tam metni.
- Şablon özeti `test_hat1.py` içinde h2 oldu. "Diğer modlar aynı" kilidi olan 4 testte (ateş hortumu, ani sel x2, köprü) yalnız hortum karşılaştırmadan çıktı; menüleri hâlâ kilitli.
- Altın prompt kilidi ve Amalfi kilidi değişmedi, yeşil.
- İlk koşuda 40 parçanın biri (p20) takıldı ve süre sınırında kesildi. Aynı modüller tek tek ve grup hâlinde yeniden koşuldu, hepsi yeşil; takılmanın nedeni bulunamadı.
