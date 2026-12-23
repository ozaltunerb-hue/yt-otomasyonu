# 🌊 Ani sel: 0-15 sn hit metnine birebir geri dönüş (23 Aralık)

Yalnız "⭐ Hit kopyası (ani sel) · HAT 1" değişti. Gerçek GPT/Kie denemesi yapılmadı.

## Hit kaydı

- Notion üretim kaydı `428d048d-625e-81f7-9582-e02e9f728173`, 30 Kas 09:54 UTC, "Could You Outrun the Flash Flood?",
  30 Kas paylaşımı, 2.006.287 izlenme. Tek aday. (09:53'teki `428d048d…817e` kaydı iptal edilmiş, videosu yok.)
- Koddaki `HIT_SEL`, Notion kaydının yerel yedeğindeki prompt'la bayt bayt aynı.

Hit'in 0-15 sn metni:

```
0-4s: A waist-high wall of brown muddy floodwater surges into the street. Five people immediately flee from the overpowering surge. 4-9s: Water rises past the car windows. The green delivery van is lifted, spins around and slams into the parked cars along the street. 9-15s: A second surge, first-floor high, slams in. The surge lifts the parked cars and carries them down the street, crashing into each other.
```

## Önce / sonra (Toronto, kırmızı pikap, hit finali)

Önce:

```
0-4s: In the very first frame the street is already flooded waist-high, brown muddy water rushing between the parked cars toward the camera, and six people are sprinting through it toward the camera. 4-9s: Water rises past the car windows. The red pickup truck is lifted, spins around and slams into the parked cars along the street. 9-15s: A second surge, first-floor high, slams in. The surge lifts the parked cars and carries them down the street, crashing into each other.
```

Sonra:

```
0-4s: A waist-high wall of brown muddy floodwater surges into the street. Five people immediately flee from the overpowering surge. 4-9s: Water rises past the car windows. The red pickup truck is lifted, spins around and slams into the parked cars along the street. 9-15s: A second surge, first-floor high, slams in. The surge lifts the parked cars and carries them down the street, crashing into each other.
```

Hit ile yeni metin arasındaki tek fark: `green delivery van` → `red pickup truck`.

## Ne değişti

1. **0-4 sn:** hit cümleleri geri geldi. Kişi sayısı hit'teki gibi beş (önce altıydı).
2. **4-9 sn:** zaten hit'le aynıydı, yalnız araç değişiyor.
3. **9-15 sn:** finalde hit'ten farklı iki cümle dönüşümlü geliyordu; ikisi pasif, artık hep hit finali var. Metinleri kodda duruyor:
   - F2: "The surge flips a parked car onto its roof and carries it down the street."
   - F3: "The surge tips a large box truck onto its side and pushes it along the street."
4. **Onay satırı:** "yeşil van" yerine "seçilen araç"; kişi sayısı "beş" (hit metni).
5. **Kapı:** hit metni yalnız "en az 6 kişi" şartına takılıyordu. Bu modda o şart kalktı, yerine bayt kontrolü geldi:
   0-15 sn, araç dışında hit'ten bir harf bile farklıysa Kie'ye gönderilmez. Diğer kapılar açık.

Coğrafya, simge, kamera ve stil ekine dokunulmadı (coğrafya × kamera 80 metnin özeti önce/sonra aynı).
90 birleşimin (coğrafya × araç × kamera) hepsi sığıyor: 187-215 kelime, en uzun 1.311 karakter.

## Bilmen gerekenler

- **Araç döngüsü** aynen duruyor. Üç araçlı coğrafyalarda (Chicago, Seattle, Dallas, Rio) aynı araç son 2 üretimde
  gelmiyor (test edildi). Havuzu küçük coğrafyalarda bu garanti yok: Toronto, Köln, Hamburg ve Londra'nın tek,
  New York'un iki aracı var. Coğrafya 🎲 iken 540 üretimlik denemede araç 47 kez (%9) son 2 üretimden biriyle aynı
  geldi; hepsi Toronto, Köln ve Hamburg'da. Bu durum 22 Aralık'tan beri var, değiştirilmedi.
- **Paylaşılmış birleşim kuralı:** final tek olduğu için paylaşılınca bir daha seçilmeyen birleşim sayısı 54'ten 18'e
  indi (coğrafya × araç). Hepsi tükenirse üretim durmaz, uyarı yazıp tekrar kullanır.

## Değişmeyenler

- 30 özet önce/sonra aynı: 18 aktif görünüm ve 12 hat1 modunun (pasifler dahil) bütün birleşimleri. Ateş hortumu dahil,
  `HIT_ATES` aynı.
- Normal hat: 19 olay × 20 tohum önce/sonra aynı.

## Testler

8 parça: 311 + 289 + 336 + 493 + 213 + 343 + 217 + 256 = **2.458 test, 0 hata, 0 başarısız** (38 atlanan, 22 Ara'dan
kalan eski ateş hortumu kilitleri). Yeni dosya `tests/test_sel_birebir_23ara.py` (10 test). 22 Ara açılışını ve
F2/F3'ü kilitleyen eski testler bu karara göre güncellendi (`test_hat1`, `test_buyuk_duzeltme_22ara`,
`test_toplu_17ara`, `test_ates_hit_birebir_22ara4`).

## Commit ve deploy

- Push öncesi Railway kontrolü: canlı `f3a80c1c` (472ef74) SUCCESS, devam eden deploy yok.
- Kod commit'i **`3195b28`**, push `master:main`. CI (GitHub Actions "tests", run 51292510745): **success**.
- Railway deploy **`81f645a6`: SUCCESS** (08:59 UTC oluştu).
