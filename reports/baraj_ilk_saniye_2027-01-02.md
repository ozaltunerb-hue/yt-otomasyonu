# 💧 Baraj yıkılır: ilk saniye, orta/final uyumu, kamera menüsü (2 Oca 2027)

Kie ve GPT çağrısı yapılmadı. Yalnız Baraj yıkılır (v5, Los Angeles) değişti.

## Ne değişti
- Açılış (Bahadır'ın metni birebir): su ilk karede zaten yarılmış barajdan caddeye, kameranın altına akıyor ve büyük; altı kişi kameraya koşuyor.
- M1, M2 ve F1 buna uydu (birebir). F2, F3 ve ışıklar aynen.
- Simge (Griffith) yalnız simge satırında; denetim tam bir kez geçtiğini de kontrol ediyor.
- G6 ve G7 bu modda pasif; kameralar K1, K3, K4. Diğer su modlarında G6/G7 aynen.
- Menü: düğme → coğrafya → kamera → onay. Seçilen kamera re-roll, rotasyon ve paylaşım elemesinde değişmez; rotasyon yalnız 🎲 ile.
- Olay kontrolü (Bahadır onayı): "torn-open, towering concrete dam" ifadesi "bursts" sayılır; onsuz M1'li 36 birleşim Kie'den önce duruyordu. İfade yalnız bu modda geçer.
- Onay yazıları ve zorunlu ifade listesi yeni açılışa göre.

## Kelime / karakter (sınır 230 / 1400; 72 birleşimin hepsi sığıyor, en uzun 224 / 1323)
| | L1 | L2 | L3 | L4 |
|---|---|---|---|---|
| K1 M1 F1 | 206 / 1235 | 206 / 1231 | 208 / 1248 | 206 / 1232 |
| K1 M1 F2 | 211 / 1255 | 211 / 1251 | 213 / 1268 | 211 / 1252 |
| K1 M1 F3 | 206 / 1235 | 206 / 1231 | 208 / 1248 | 206 / 1232 |
| K1 M2 F1 | 209 / 1251 | 209 / 1247 | 211 / 1264 | 209 / 1248 |
| K1 M2 F2 | 214 / 1271 | 214 / 1267 | 216 / 1284 | 214 / 1268 |
| K1 M2 F3 | 209 / 1251 | 209 / 1247 | 211 / 1264 | 209 / 1248 |
| K3 M1 F1 | 213 / 1260 | 213 / 1256 | 215 / 1273 | 213 / 1257 |
| K3 M1 F2 | 218 / 1280 | 218 / 1276 | 220 / 1293 | 218 / 1277 |
| K3 M1 F3 | 213 / 1260 | 213 / 1256 | 215 / 1273 | 213 / 1257 |
| K3 M2 F1 | 216 / 1276 | 216 / 1272 | 218 / 1289 | 216 / 1273 |
| K3 M2 F2 | 221 / 1296 | 221 / 1292 | 223 / 1309 | 221 / 1293 |
| K3 M2 F3 | 216 / 1276 | 216 / 1272 | 218 / 1289 | 216 / 1273 |
| K4 M1 F1 | 214 / 1274 | 214 / 1270 | 216 / 1287 | 214 / 1271 |
| K4 M1 F2 | 219 / 1294 | 219 / 1290 | 221 / 1307 | 219 / 1291 |
| K4 M1 F3 | 214 / 1274 | 214 / 1270 | 216 / 1287 | 214 / 1271 |
| K4 M2 F1 | 217 / 1290 | 217 / 1286 | 219 / 1303 | 217 / 1287 |
| K4 M2 F2 | 222 / 1310 | 222 / 1306 | 224 / 1323 | 222 / 1307 |
| K4 M2 F3 | 217 / 1290 | 217 / 1286 | 219 / 1303 | 217 / 1287 |

## Örnek promptlar
### K1 + M2 + F2 + L1 (214 / 1271)
```
0-4s: A wall of muddy brown floodwater is already pouring from a torn-open, towering concrete dam in the upper half of the frame and down a Los Angeles hillside street right below the camera, big in frame. Six people already sprint toward the camera past cars parked along the roadside. 4-9s: Giant concrete blocks tumble from the dam as its center gives way and a higher wall of muddy brown floodwater bursts out toward the houses. 9-15s: The muddy brown floodwater surges around a city bus in the street. The current carries the bus away on its side. Overcast light. Handheld footage shot by a person standing on the rooftop terrace of a house in the town, high vantage looking toward the dam; slight hand shake, the camera stays fixed on the terrace, never descending, the dam always in the upper half, a corner of the terrace railing in the foreground; no zoom, no cuts. Real dam-break footage: churning floodwater, flowing like real water, never dust or smoke, broken concrete, never glossy or CGI; no explosions, no fire. Bystanders wear civilian clothes. No readable signs, text or flags. Everything moves in real time, people run at full speed. The Griffith Observatory stands close and large right behind the action, clearly recognizable, standing and untouched.
```
### K4 + M1 + F3 + L1 (214 / 1274)
```
0-4s: A wall of muddy brown floodwater is already pouring from a torn-open, towering concrete dam in the upper half of the frame and down a Los Angeles hillside street right below the camera, big in frame. Six people already sprint toward the camera past cars parked along the roadside. 4-9s: Another huge section of the dam wall breaks away and a higher wall of muddy brown floodwater rushes down toward the houses. 9-15s: The muddy brown floodwater tears a house from its foundation and carries it down the street. Overcast light. Handheld footage shot by a person standing on the top floor of a house on the opposite corner of the street, at the same height, looking diagonally toward the dam; slight hand shake, the camera stays fixed at the window frame, never descending, the dam always in the upper half, a corner of the window frame in the foreground; no zoom, no cuts. Real dam-break footage: churning floodwater, flowing like real water, never dust or smoke, broken concrete, never glossy or CGI; no explosions, no fire. Bystanders wear civilian clothes. No readable signs, text or flags. Everything moves in real time, people run at full speed. The Griffith Observatory stands close and large right behind the action, clearly recognizable, standing and untouched.
```

## Testler
Yeni: tests/test_baraj_menu_2oca.py (16 test: 72 metin birebir, olay kontrolü, tek simge, G6/G7 yok, kapılar, kamera koruması, menü).
Diğer aktif modların bütün birleşimleri, baraj v2-v4 ve sabit metinler değişiklikten önceki sürümle aynı.
Önce 2631, sonra 2647 test.
