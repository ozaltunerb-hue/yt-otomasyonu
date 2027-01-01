# ⛰️ Heyelan Hit kopyası: ilk saniye (Positano, Rio, Los Angeles), 1 Oca 2027

Kie ve GPT çağrısı yapılmadı. Kilitli Positano açılışı Bahadır onayıyla değişti. Pasif coğrafyalar (L1-L7) ve diğer bütün modlar bayt bayt aynı.

## Ne değişti
- İlk cümle: çamur ilk karede zaten ana caddede, kameranın hemen altından akıyor. Göz hizası kamerada (G2) "right in front of the camera".
- İkinci cümlenin başı: "Seven villagers already sprint toward the camera as the wall of mud". Devamı ve araç aynen.
- Los Angeles: gözlemevi açılıştan çıktı, yalnız stil ekindeki simge cümlesinde.
- Onay: "Açılış: çamur ilk karede kameranın altından akıyor, yedi kişi kameraya koşuyor" satırı, açıklama ve karşılaştırma satırı.
- Stil eki, kamera metinleri, simge cümleleri ve araç havuzu aynen.

## Kamera seçimi
- Ekran zaten vardı: Positano K1, K2; Rio ve Los Angeles K1, K2, K4, K5, G2; ayrıca 🎲.
- Coğrafya da seçiliyken kamera zaten korunuyordu (re-roll ve paylaşım elemesi dahil).
- Kapatılan açık (`kamera_koru`, yalnız heyelan): 🎲 coğrafya + K4/K5/G2 seçilip Rio ve LA'nın bütün araçları paylaşılmışsa kod o kameranın kapalı olduğu Positano'ya geçiyor, üretim hatayla duruyordu.

## Kapılar
Açılış fiili, olay, dolu sahne ve gönderim öncesi son kontrol 42/42 geçiyor. Yeni istisna yok; Positano'nun 26 Ara'daki bayt bayt muafiyeti yeni metne bağlandı.

## Kelime / karakter (sınır 230 / 1400)
| Coğrafya | Kamera | Kelime | Karakter |
|---|---|---|---|
| Positano | K1 | 191 | 1173 |
| Positano | K2 | 198 | 1212 |
| Rio | K1 | 204-205 | 1238-1245 |
| Rio | K2 | 211-212 | 1277-1284 |
| Rio | K4 | 208-209 | 1282-1289 |
| Rio | K5 | 211-212 | 1292-1299 |
| Rio | G2 | 204-205 | 1244-1251 |
| Los Angeles | K1 | 197-198 | 1189-1196 |
| Los Angeles | K2 | 204-205 | 1228-1235 |
| Los Angeles | K4 | 201-202 | 1233-1240 |
| Los Angeles | K5 | 204-205 | 1243-1250 |
| Los Angeles | G2 | 197-198 | 1195-1202 |

## Örnek promptlar
### Positano, K1, city bus
```
A massive brown torrent already churns down the main street right below the camera in a drenched hillside neighborhood of Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above the sea, below a church with a majolica-tiled dome. Seven villagers already sprint toward the camera as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked city bus, chaos still unfolding. Handheld footage shot by a person standing on the high steps at the edge of the village square, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera; all people stay at middle or far distance. Positano's majolica-tiled church dome stays standing and untouched in the background.
```
### Rio, G2, city bus
```
A massive brown torrent already churns down the main street right in front of the camera in a drenched Rio de Janeiro hillside neighborhood of colorful painted concrete houses stacked up the hillside below the Christ the Redeemer statue. Seven villagers already sprint toward the camera as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked city bus, chaos still unfolding. Filmed from inside a shop, through its front window, at chest height, looking across the sidewalk to the street. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera. The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and clearly recognizable, untouched. Nonstop action from the first frame to the last.
```
### Los Angeles, K1, sedan
```
A massive brown torrent already churns down the main street right below the camera in the drenched Los Angeles hills of stucco houses with red tile roofs. Seven villagers already sprint toward the camera as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked sedan, chaos still unfolding. Handheld footage shot by a person standing on the high steps at the edge of the village square, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera. The Griffith Observatory stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched. Nonstop action from the first frame to the last.
```

## Testler
Önce 138 modül / 2585 test yeşil, sonra 139 modül / 2591 test yeşil. 8415 özet karşılaştırıldı, değişen 88'in hepsi heyelan L8-L10 ve heyelan Onay açıklaması.
