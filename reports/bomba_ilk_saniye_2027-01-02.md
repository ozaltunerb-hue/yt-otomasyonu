# 🌋 Volkan bombası Hit kopyası: ilk saniye (2 Oca 2027)

Kie ve GPT çağrısı yapılmadı. Yalnız volkan bombası Hit kopyası (Hawaii, Washington, Napoli) değişti.

## Ne değişti
- Açılış (Bahadır'ın metni birebir): taşlar zaten patlayan yanardağdan yağıyor, en yakınları terasın altına düşüyor ve büyük, yedi kişi kameraya koşuyor.
- Coğrafya tarifi, orta, final (F_KAPUT), kamera metinleri ve stil eki aynen. Pasif Antigua eski açılışla duruyor.
- Balkon ve köşe çatı kamerasında "right below the camera", göz hizasında "right in front of the camera" (eski uyum kuralı).
- Onay yazıları yeni açılışa uyduruldu.

## Kelime / karakter (sınır 230 / 1400; 18 birleşimin hepsi sığıyor)
| | K1 | K2 | K4 | K5 | G2 | G5 |
|---|---|---|---|---|---|---|
| Hawaii | 217 / 1345 | 221 / 1368 | 221 / 1372 | 222 / 1371 | 219 / 1338 | 217 / 1326 |
| Washington | 219 / 1357 | 223 / 1380 | 223 / 1384 | 224 / 1383 | 221 / 1350 | 219 / 1338 |
| Napoli | 214 / 1332 | 218 / 1355 | 218 / 1359 | 219 / 1358 | 216 / 1325 | 214 / 1313 |

## Örnek promptlar
### Washington · K1
```
0-4s: Dark volcanic rocks glowing at their cracks, with no light trails behind them, are already raining down from the erupting volcano onto a village street in a Washington State town of wooden houses below the erupting Mount St. Helens, punching through roofs and igniting cars; the nearest rocks slam into the street right below the terrace, big in frame. Seven people already sprint toward the camera. 4-9s: A glowing rock collides with a shop sign, sending it crashing down, narrowly missing a fleeing pedestrian. 9-15s: Another glowing boulder bounds along the street and crushes the hood of a parked pickup truck right below the terrace, its windshield shattering. Handheld footage shot by a person standing on a rooftop terrace across the street, facing the erupting volcano, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows, the erupting volcano always visible above the rooftops; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. No explosions, no fireballs, no mushroom clouds; impacts throw up dust, sparks and debris. No person or face close to the camera.
```
### Napoli · G2
```
0-4s: Dark volcanic rocks glowing at their cracks, with no light trails behind them, are already raining down from the erupting volcano onto a village street in Naples, with Mount Vesuvius erupting above the city, punching through roofs and igniting cars; the nearest rocks slam into the street right in front of the camera, big in frame. Seven people already sprint toward the camera. 4-9s: A glowing rock collides with a shop sign, sending it crashing down, narrowly missing a fleeing pedestrian. 9-15s: Another glowing boulder bounds along the street and crushes the hood of a parked pickup truck right in front of the camera, its windshield shattering. Filmed from inside a shop, through its front window, at chest height, looking across the sidewalk to the street. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. The erupting volcano stays visible above the rooftops. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. No explosions, no fireballs, no mushroom clouds; impacts throw up dust, sparks and debris. No person or face close to the camera.
```

## Testler
Yeni: tests/test_bomba_ilk_saniye_2oca.py (18 metin birebir, kapılar, pasif Antigua, Onay; eski açılış geri konunca 40 tohumlu üretim bayt bayt aynı).
Önce 2626, sonra 2631 test.
