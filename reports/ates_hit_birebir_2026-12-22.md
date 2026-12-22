# 🔥 Ateş hortumu: HIT_ATES birebir geri yükleme + simge yapı kaldırma (22 Aralık, dördüncü tur)

Gerçek GPT/Kie denemesi yapılmadı, yalnız birim testleri ve çevrimdışı ölçüm.

## Karar (Bahadır, 22 Ara)

Hit videolarında hortum ormandan çıkıp mahalleye dalıyor ve kameraya doğru ilerliyordu. 17 Aralık'tan beri yapılan
değişiklikler (durum açılışı, sahne havuzu, simge yapı, kaldırılan olumsuzlar, fdc3149 ilerleme cümleleri, yandan
geçiş) bunu bozdu. Artık hit metni birebir kullanılıyor.

## Ne yapıldı

1. **⭐ Hit kopyası (ateş hortumu) · HAT 1** promptu = `core/hat1.py` içindeki `HIT_ATES` metninin birebir kopyası.
   Tek değişiklik: "a residential area of Greece" içindeki "Greece" yerine menüden seçilen coğrafyanın şehir adı.
2. Bu modda prompta **girmeyenler**: S1-S3 sahne havuzu, M/F beat havuzu ve rotasyonu, K2/K4/K5 kamera cümleleri
   ve kamera menüsünün eklediği metin, stil eki eklemeleri, 13.4 "Nonstop action…", fdc3149 cümleleri ("advancing
   steadily", "keeps advancing… ends much closer", "the camera never moves closer"), M5, simge cümleleri. Eski
   ayarlar silinmedi, `*_eski_22ara3` anahtarlarında kayıtlı.
3. **Simge yapı kuralı** ateş hortumunun bütün modlarında kapalı (`simge_kapali`). Coğrafya menüsü aynen çalışıyor.
4. **🔥 Ateş hortumu · Yandan geçiş · HAT 2** pasif (`MODES_PASIF`): 🆕 Hat 2 menüsünde yok, `h1x` kodu "Geçersiz
   seçim" verir, 🎲'de seçilemez. Kodu duruyor. Simge ifadesi bu modun metninden de çıktı (yalnız o).
5. **Kamera menüsü** tek seçenek: "📍 Hit kamerası (HIT_ATES metnindeki)" + 🔙 Geri (🎲 yok). Kamera cümlesi
   hit'teki gibi ("on a rooftop terrace above a wooded residential area", yüksek, sabit). Onay'da
   "Hit birebir: re-roll metni değiştirmez" satırı var.
6. **Onay "⚠️ Kontrol" satırı** hit metnine göre: huni ilk saniyeden ormandan mahalleye dalıyor mu, 15 sn boyunca
   evlerin arasından kameraya doğru ilerliyor mu, huni dönen alev mi (düz sütun veya patlama değil), ateş duvarına
   dönmüyor mu, insanlar aşağıdaki sokakta tam hızda kaçıyor mu, kameranın yakınında kimse yok mu, kamera yüksek ve
   sabit mi, zoom yok mu.
7. **Sığma**: bütün coğrafyalar sığıyor (180-183 kelime, en fazla 230). Kısaltma yapılmadı, gerek olmadı.

## LA için üretilen tam prompt (181 kelime, 1063 karakter)

```
0-4s: A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a residential area of Los Angeles, its wide base engulfing the houses. Neighbors flee down the street below as cars speed away past them. 4-9s: The pickup truck is shoved sideways as the huge base of the fire tornado sweeps past right behind it. 9-15s: A wooden garage beside a house across the street bursts apart, burning boards spiraling up. Handheld footage filmed on a rooftop terrace above a wooded residential area, high vantage, the tornado filling half the frame, top never cut off, people and cars fleeing below; slight hand shake, the camera stays fixed, an empty foreground; one continuous shot, no zoom, no cuts, no person or face close to the camera. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags.
```

**HIT_ATES ile farkı** (kelime kelime karşılaştırma): tek fark `Greece,` → `Los Angeles,`. HIT_ATES 180 kelime /
1058 karakter; LA'da şehir adı iki kelime olduğu için 181 / 1063.

## Bütün coğrafyalar

| Kod | Menü adı | Prompt'taki şehir adı | Kelime | Karakter |
|---|---|---|---|---|
| A21 | Los Angeles · Griffith | Los Angeles | 181 | 1063 |
| A22 | Atina · Akropolis | Athens | 180 | 1058 |
| A23 | Lizbon · 25 de Abril | Lisbon | 180 | 1058 |
| A24 | Vancouver · BC | Vancouver | 180 | 1061 |
| A25 | Avustralya çalılık kasabası | an Australian bush town | 183 | 1075 |

Not: A25'in şehir adı alanı "an Australian bush town" (17 Ara'dan beri böyle). Prompt'ta "a residential area of an
Australian bush town" oluyor. Menü adlarındaki "Griffith", "Akropolis" gibi simge adları yalnız Telegram düğmesinde;
prompt'a girmiyor.

## Bilmen gereken iki nokta

- **Kapılar hit metnini reddediyordu.** HIT_ATES'in kendisi üç kapıya takılıyor: "Neighbors flee" rakamsız (Aşama 3
  kalabalık kuralı), "shoved" yasak fiil, en az 6 kişi şartı (dolu sahne). Talimat birebir istediği için bu modda bu
  üç içerik kapısının yerine **bayt kontrolü** var: Kie'ye gitmeden hemen önce metin, HIT_ATES'in "Greece" → şehir
  adı hâliyle bayt bayt karşılaştırılıyor; tek harf farkı olursa gönderilmez. "shoved" istisnası yalnız hit'in
  birebir cümlesi için (`KAPI_ISTISNALARI`), başka metinde kapı aynen çalışır.
- **Re-roll:** coğrafya menüden seçildiyse re-roll aynı metni üretir. Coğrafya 🎲 Rastgele ise re-roll yalnız şehir
  adını değiştirebilir (son 2 coğrafya elenir); Onay satırı bu durumda bunu da yazıyor.

## Değişmediği doğrulananlar

Değişiklikten önce (78a2c7c) ve sonra bayt özetleri (sha256) karşılaştırıldı:

- **29 özet aynı:** 18 aktif görünümün (ateş hortumu dışındaki bütün `kamera_simge.views()` + Hat 2 dolu, toplam 3.094
  birleşim) ve 11 hat1 modunun (pasif yy dahil, ateş hortumu hariç, süzgeçsiz bütün birleşimler, 1.741 birleşim) promptları. Kalıcı
  test: `tests/test_ates_hit_birebir_22ara4.py` (fixture `tests/fixtures/pre_ates_birebir_22ara.json`).
- **19 yapılandırılmış olay × 20 tohum aynı** (`scripts/prompt_snapshot.py` yolu, normal hat dahil; normal hattaki
  "Fire tornado" olayı da aynı, onda simge zaten yoktu).
- Değişen yalnız ateş hortumu: Hit kopyası modu ve pasif yandan geçiş. Yandan geçişte simge bayrağı geri alınınca
  3.240 birleşimin hepsi değişiklik öncesiyle bayt bayt aynı (yani orada değişen yalnız simge ifadesi).

## Testler

Yeni dosya `tests/test_ates_hit_birebir_22ara4.py` (13 test):

- Her coğrafyada şehir adı yerine "Greece" konunca metin HIT_ATES ile bayt bayt aynı (sha dahil); build_scene ile de.
- Bu modda havuz, kamera (K2/K4/K5, göz hizası), stil eki, 13.4, fdc3149, durum açılışı ve simge cümleleri yok.
- Ateş hortumunun hiçbir modunda (Hit kopyası + yandan geçiş) simge cümlesi ya da simge adı yok; coğrafya menüsü çalışıyor.
- Yandan geçiş: 🆕 Hat 2 menüsünde, kategori menülerinde, `h1x` kodunda ve görünümlerde yok; üretilemez; kodu duruyor.
- Kamera menüsü tek düğme "📍 Hit kamerası (HIT_ATES metnindeki)"; Onay'da re-roll ve Kontrol satırı.
- Bayt kontrolü tek kelimelik değişikliği yakalıyor ("Six neighbors" → reddedilir).
- Ateş hortumu dışındaki bütün modlar önce/sonra bayt bayt aynı.

Eski kilitler yeni karara göre güncellendi:

- `test_hat1`: ateş şablon hash'i (`7e0fd5e2…`, önceki `73e13fe5…` kayıtta), kapı istisnası listesi, simge testi, M_HIT eski havuzda.
- `test_kamera_simge`: görünüm listesinden yandan geçiş çıktı, simge kapalı coğrafyalarda satır yok, yakın insan ifadesi hit'te bir kez.
- `test_hat1_asama2`: hit birebir modunda "Neighbors" kalabalık kuralından muaf.
- Atlanan (skip, gerekçeli) eski sınıflar: `test_meteor_ates_su_17ara_sabah.TestAtes` (17 Ara durum açılışı / G1-S2),
  `test_buyuk_duzeltme_22ara.TestAtesHortumu` (22 Ara sahne havuzu), `test_ates_yandan_22ara3` içinde menü, sığma,
  🎲 kamera ve "Hit kopyası değişmedi" testleri (mod pasif). Bu katmanlar üretimde yok; kod ve eski ayarlar duruyor.

### Sonuç

Çevrimdışı paket 8 parça hâlinde (`scripts/run_tests_offline.py --modules`, 4'erli iki grup, 125 test modülü):
246 + 361 + 232 + 408 + 417 + 300 + 243 + 241 = **2.448 test, 0 hata, 0 başarısız**. Bunların 38'i atlandı (skip):
hepsi yukarıda listelenen, bu turda gerekçeyle kapatılan eski ateş hortumu kilitleri; başka atlanan test yok.
Önceki tur 2.435 testti, +13 yeni test. Engellenen ağ denemesi 0, gerçek dosyalarda değişiklik yok.

Not: Parça 1 iki kez, diğer parçalar aynı anda koşarken `test_orman_yaklasma` civarında işlemci kullanmadan
bekledi (kodla ilgisi yok: aynı parça tek başına 246 test, takılmadan yeşil; modül tek başına 8 sn). Parça 1 son
hâliyle tek başına koşuldu, yeşil.

## Commit ve deploy

- Push öncesi Railway kontrolü (13:27 UTC): canlı `74696d57` (78a2c7c) SUCCESS, devam eden deploy yok.
- Kod commit'i **`7602bef`**, push `master:main`.
- CI (GitHub Actions "tests", run 51069598234): **success**.
- Railway deploy **`d28b8ccd`: SUCCESS** (13:28 UTC oluştu, CI'ı bekledi); eski `74696d57` REMOVED.
- Bot açılışı 13:36 UTC: açılış ve teslim kurtarması boş; bir kez Telegram "Conflict" (eski ve yeni bot birkaç
  saniye çakışır, normal), sonrasında tekrar etmedi.

## Telegram testi için

⭐ Hit kopyası (ateş hortumu) → coğrafya (ör. 🇺🇸 Los Angeles) → 📍 Hit kamerası → ✋ Onay'da metnin yukarıdaki LA
promptuyla aynı olduğunu ve "Hit birebir: re-roll metni değiştirmez" satırını gör. Videoda Kontrol satırındaki
maddelere bak.
