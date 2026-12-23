# 🌊 Ani sel: açılışta su iki yerden geliyor (23 Aralık, 2. tur)

Yalnız "⭐ Hit kopyası (ani sel) · HAT 1" modunun 0-4 sn ilk cümlesi değişti. Gerçek GPT/Kie denemesi yapılmadı.

## Önce / sonra (Chicago, gümüş minibüs, hit kamerası K1)

Önce (201 kelime, 1.234 karakter):

```
0-4s: A waist-high wall of brown muddy floodwater surges into the street. Five people immediately flee from the overpowering surge. 4-9s: Water rises past the car windows. The silver minibus is lifted, spins around and slams into the parked cars along the street. 9-15s: A second surge, first-floor high, slams in. The surge lifts the parked cars and carries them down the street, crashing into each other. Handheld footage filmed on a flat rooftop above a dense downtown street, high vantage; slight hand shake, the camera stays fixed, tilting only slightly, never descending, the camera never pans, turns or follows, an empty foreground; one continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. Setting: a Chicago district of brick buildings under elevated train tracks, wide asphalt roads, the Willis Tower on the skyline, in driving rain and wind, no readable signs, text or flags. The Willis Tower stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched.
```

Sonra (224 kelime, 1.345 karakter):

```
0-4s: A waist-high wall of brown muddy floodwater bursts into the street right below the camera, while a second wall of water surges in from the far end of the street at the same time. Five people immediately flee from the overpowering surge. 4-9s: Water rises past the car windows. The silver minibus is lifted, spins around and slams into the parked cars along the street. 9-15s: A second surge, first-floor high, slams in. The surge lifts the parked cars and carries them down the street, crashing into each other. Handheld footage filmed on a flat rooftop above a dense downtown street, high vantage; slight hand shake, the camera stays fixed, tilting only slightly, never descending, the camera never pans, turns or follows, an empty foreground; one continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. Setting: a Chicago district of brick buildings under elevated train tracks, wide asphalt roads, the Willis Tower on the skyline, in driving rain and wind, no readable signs, text or flags. The Willis Tower stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched.
```

## Değişen tek şey ilk cümle

- Eski: `A waist-high wall of brown muddy floodwater surges into the street.`
- Yeni: `A waist-high wall of brown muddy floodwater bursts into the street right below the camera, while a second wall of water surges in from the far end of the street at the same time.`

Yeni cümle eskisiyle geri değiştirilince 90 birleşimin (9 coğrafya, araçlar, 5 kamera) hepsinde 0-15 sn metni hit metniyle
bayt bayt aynı (araç ifadesi dışında). Kamera, coğrafya, simge yapı ve stil eki metinlerinin özeti de önce/sonra aynı.

## Sınıra sığmayanlar (kısaltılmadı)

Cümle 23 kelime uzadı. Sınır 230 kelime / 1.400 karakter. 90 birleşimin 66'sı sığıyor, 24'ü sığmıyor. Önceden 90'ı da
sığıyordu. Dokuz coğrafyanın hepsi hâlâ üretilebiliyor.

| Coğrafya | Sığmayan kamera (kelime) | Kalan kameralar |
|---|---|---|
| Chicago | Karşı köşe K2 (235-236), Köşe çatı K5 (232-233) | K1, K4, G2 |
| New York | K2 (238), Balkon K4 (232), K5 (235) | K1, G2 |
| Seattle, Dallas | K2 (231; yalnız beyaz kamyon ve kırmızı kamyonet) | K1, K4, K5, G2; K2 yalnız gümüş minibüsle |
| Rio | K2 (231-232) | K1, K4, K5, G2 |
| Toronto | K2 (234), K5 (231) | K1, K4, G2 |
| Köln | K2 (234), K5 (231; 1.396 karakter) | K1, K4, G2 |
| Londra | K2 (233) | K1, K4, K5, G2 |
| Hamburg | yok | hepsi |

- En uzun birleşim: 238 kelime / 1.422 karakter (New York + K2, sığmıyor, gönderilmez).
- Gönderilebilen en uzun: 230 kelime / 1.398 karakter (Hamburg + K2).
- Coğrafya ya da kamera 🎲 Rastgele ise sistem sığan birleşimi seçiyor.
- **Menüden hem coğrafya hem sığmayan kamera elle seçilirse** (ör. Chicago + Karşı köşe) üretim "prompt 236 kelime" hatasıyla
  durur; Kie'ye gitmez, kredi harcanmaz. Menü düğmelerine dokunulmadı.

## Bilinmesi gereken

Dükkân camı kamerasında (G2) kamera göğüs hizasında, ama yeni cümle "right below the camera" diyor. Metin birebir istendiği
için uyarlanmadı.

## Diğer değişiklikler

- Bayt kontrolü: referans = hit metni + yeni ilk cümle. Araç dışında bir harf farklıysa Kie'ye gönderilmez.
- Onay "⚠️ Hit karşılaştırması" satırına iki su kaynağı sorusu eklendi.
- Onay "⚠️ Açılış uyarısı (madde 4.2)" satırı yalnız bu modda gösterilmiyor.
- Mod açıklaması: "değişen yalnız ilk cümle (su iki yerden) ve araç".

## Değişmeyenler

- 30 özet önce/sonra aynı: 18 aktif görünüm ve ani sel dışındaki 12 hat1 modunun (pasifler dahil) bütün birleşimleri.
- Normal hat: 19 olay x 20 tohum önce/sonra aynı.
- 🔥 Ateş hortumu: `HIT_ATES` ve bütün coğrafyalardaki promptu aynı (testle kilitli).

## Testler

8 parça: 390 + 344 + 329 + 252 + 326 + 249 + 281 + 289 = **2.460 test, 0 hata, 0 başarısız** (38 atlanan, eski ateş hortumu
kilitleri). 2 yeni test; mevcut ani sel testleri yeni referans metne göre güncellendi.

## Commit ve deploy

- Push öncesi Railway kontrolü: canlı `082a6384` (77e7951) SUCCESS, devam eden deploy yok.
- Kod commit'i **`2016001`**, push `master:main`. CI (GitHub Actions, run 51301394277): **success**.
- Railway deploy **`db6f73e8`: SUCCESS**.
