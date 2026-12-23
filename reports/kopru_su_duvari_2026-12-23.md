# 🌉 Nehir taşkını ve köprü: dev su duvarı → köprü çöküşü (23 Aralık, 4. tur)

Yalnız "🌉 Nehir taşkını ve köprü" modu değişti. Gerçek GPT/Kie denemesi yapılmadı.

## Önce / sonra (Köln, Hohenzollern + Katedral, nehir kenarı üst kat, bulutlu ışık)

Önce (220 kelime, 1320 karakter; mavnalı orta):

```
0-4s: In the very first frame the river is already over its banks, brown floodwater foaming against the bridge piers and pouring across the riverside street, six people sprinting at full speed right below the camera. Cars parked along the street are already half under water. 4-9s: A loose river barge, torn from its moorings, slams sideways into a bridge pier and the whole span shudders. 9-15s: The middle span of the bridge sags, twists and breaks away into the river, and the brown current pours over the broken bridge. Overcast light after the storm. Handheld footage filmed from the upper floor of a riverside building, high vantage looking at the bridge and the river; slight hand shake, the camera stays fixed at the same height and position throughout, never pans, turns or follows; no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, natural light, never CGI. Everything moves in real time, never in slow motion. No readable signs, text or flags. The water spills sideways, never shooting up in a tall column. No explosions, no fireballs, no giant splashes. The Cologne Cathedral stands close and large right behind the action, clearly recognizable, standing and untouched. Setting: a Cologne riverside street with a steel arch bridge over the Rhine.
```

Sonra (228 kelime, 1342 karakter):

```
0-4s: A towering wall of brown floodwater, higher than the bridge deck, rolls down the river from the left edge of the frame and crashes into the bridge, while brown water is already pouring over the riverside wall onto the street right below the camera. Six people sprint along that street toward the camera. 4-9s: Water surges over the bridge deck and the whole span shudders and cracks as a loose river barge slams into a pier. 9-15s: The middle span of the bridge sags, twists and breaks away into the river, and the brown current pours over the broken bridge. Overcast light after the storm. Handheld footage filmed from the upper floor of a riverside building, high vantage looking at the bridge and the river; slight hand shake, the camera stays fixed at the same height and position throughout, never pans, turns or follows; no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, natural light, never CGI. Everything moves in real time, never in slow motion. No readable signs, text or flags. The water spills sideways, never shooting up in a tall column. No explosions, no fireballs. The Cologne Cathedral stands close and large right behind the action, clearly recognizable, standing and untouched. Setting: a Cologne riverside street with a steel arch bridge over the Rhine.
```

## Ne değişti

- Açılış ve orta talimattan birebir, final (F1) aynen. Bütün birleşimlerde 0-15 sn metni bayt bayt aynı; bir harf farklıysa
  Kie'ye gönderilmez.
- Eski ortalar (ev, mavna, tabliye) pasif. Metinleri kayıtta duruyor.
- Stil ekinden yalnız "no giant splashes" çıktı. "never shooting up in a tall column" duruyor.
- Onay'da madde 4.2 açılış uyarısı bu modda gösterilmiyor, kontrol satırı güncellendi.
- 🎲 önce kamerayı, sonra ona sığan ışığı seçiyor. Eski sırayla her yağmurlu üretim aynı kameraya düşerdi.
- Kapılar: yeni metinde "at full speed" ve araç yok, "rolls" ile "crashes into" da araçlar için yasak fiiller. Metne kelime
  eklemek yerine bu kontroller yalnız bu modda ve yalnız bu ifadeler için kapatıldı; yerine bayt kontrolü var.
- Menüden seçilen kamera, o kamera + şehir daha önce paylaşılmış olsa bile korunuyor (tek akışta başka seçenek yok).

## Sığmayan birleşimler (kısaltılmadı)

48 birleşimin 30'u sığıyor, 18'i sığmıyor. Sığmayanların hepsi yağmur ışığı ("Heavy rain streaks...") + yüksek kamera.
Kelime / karakter (sınır 230 / 1.400):

| Coğrafya (yağmur ışığı) | Nehir kenarı üst kat | Karşı kıyı | Köprü yanı çatı |
|---|---|---|---|
| Pisa | 234 / 1.368 | 235 / 1.374 | 234 / 1.382 |
| Chicago | 235 / 1.381 | 236 / 1.387 | 235 / 1.395 |
| Washington DC | 235 / 1.387 | 236 / 1.393 | 235 / 1.401 |
| Paris | 234 / 1.370 | 235 / 1.376 | 234 / 1.384 |
| Köln | 234 / 1.377 | 235 / 1.383 | 234 / 1.391 |
| Pittsburgh | 235 / 1.396 | 236 / 1.402 | 235 / 1.410 |

- Bulutlu ışıkta 24 birleşimin hepsi sığıyor (en uzun 230 kelime / 1.367 karakter).
- Işık menüde seçilmiyor. Menüdeki her coğrafya + kamera çifti en az bir ışıkla sığdığı için hiçbir çift gizlenmedi.
- Sonuç: yüksek kameralar hep bulutlu ışıkla gelir. Yağmur yalnız dükkân vitrini kamerasında gelir.

## Karar bekleyen

Dükkân vitrini kamerası (G2, göğüs hizası) menüde duruyor. Yeni açılış "right below the camera" dediği için ani seldeki çelişki
burada da var. Talimatta kaldırılması yazmadığı için dokunulmadı. Kaldırılırsa bu modda yağmur ışığı hiç gelmez.

## 🔒 Kalıcı kilit testi

`tests/test_altin_prompt_kilidi.py` + `tests/fixtures/altin_promptlar.json`. Örnekler hit kamerasıyla, tam Kie promptu:

- ⭐ Hit kopyası (ateş hortumu), 5 coğrafya: Los Angeles, Atina, Lizbon, Vancouver, Avustralya çalılık kasabası.
- ⭐ Hit kopyası (ani sel), 9 coğrafya, sabit araçla: Chicago, Seattle, Dallas, Rio (gümüş minibüs); New York (sarı taksi
  minibüsü); Toronto (kırmızı kamyonet); Köln, Hamburg (beyaz kargo minibüsü); Londra (beyaz teslimat minibüsü).

Ek olarak iki modun seçilebilen bütün birleşimlerinin (diğer kamera ve araçlar) özeti de kilitli. Deneme: ateş hortumunda bir
şehir harfi ve ani selin Köşe çatı kamerasında bir harf değiştirildi, ikisinde de test kırmızı yandı.

## Değişmeyenler (değişiklikten önce alınan kayıtla karşılaştırıldı)

- Köprünün coğrafya, simge, kamera ve ışık metinleri.
- Diğer bütün modların promptları (ateş hortumu ve ani sel dahil), HAT 1 menüleri ve kamera menüleri. Falezin 60 tohumlu
  üretiminde Onay metni de önceki sürümle aynı.

## Testler

8 parça: 230 + 351 + 281 + 259 + 331 + 428 + 300 + 306 = **2.486 test, 0 hata, 0 başarısız** (38 atlanan). 15 yeni test: köprü 11,
kalıcı kilit 4. Köprünün eski metnini bekleyen eski testler yeni karara göre güncellendi.

## Commit ve deploy

- Push öncesi Railway kontrolü: canlı `6568216f` (340c295) SUCCESS, devam eden deploy yok.
- Kod commit'i **`05b05a5`**, push `master:main`. CI (GitHub Actions, run 51321122221): **success**.
- Railway deploy **`4d405ca0`: SUCCESS**.
