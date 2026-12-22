# 🔥 Ateş hortumu · Yandan geçiş · HAT 2 (22 Aralık, üçüncü tur)

Gerçek GPT/Kie denemesi yapılmadı, yalnız birim testleri.

## Amaç

Sabahki LA testi (aef6aa9, Hit kopyası modu, S3 kavşak, K1, M3 direk + F3 kamyonet) huniyi doğru verdi. Tek sorun
hortumun yerinde durmasıydı. fdc3149'da hortum kameraya doğru ilerletilince Seedance huniyi büyütüp ateş duvarına
çevirdi. Bu yeni mod sabahki promptu temel alıyor ve hortumu yandan yana hareket ettiriyor.

## Ne yapıldı

- Yeni mod: **🔥 Ateş hortumu · Yandan geçiş · HAT 2** (kod `h1x`, anahtar `ates_yandan`). Telegram'da 🆕 Hat 2
  menüsünde duruyor. Yangın kategorisinin menüsünde görünmüyor.
- Motor hat1 (aynı dosya, aynı seçim ve Onay kapıları). Temeli aef6aa9'daki ateş hortumu yapısı: huni cümleleri,
  S1-S3, coğrafyalar A21-A25, M/F havuzu, kamera cümleleri, stil eki. Kodda bu, fdc3149'un sakladığı
  `replacements_eski_22ara2` ve `beats_eski_22ara2` kopyası.
- fdc3149'dan gelenler bu modda **yok**: "advancing steadily … toward the camera" açılışı, "keeps advancing … ends much
  closer" stil cümlesi, M5, "the camera never moves closer", fdc3149'un tekrar elemeleri.
- ⭐ Hit kopyası (ateş hortumu) · HAT 1 modu ve diğer bütün modlar değişmedi (aşağıda kanıt).

### Değişen üç parça

| Madde | aef6aa9 | Bu mod |
|---|---|---|
| 3. Açılış (konum/hareket) | "is already one block from the camera on {yer}" | "is already at the left side of the {street / square / intersection} and sweeping quickly from left to right across it, passing in front of the camera at the same distance the whole time on {yer}" |
| 4. Stil eki | "A rotating funnel of flame with orbiting debris." | aynı cümle + "The funnel keeps moving sideways across the frame at a steady quick pace and never comes closer to the camera." |
| 5. Kamera cümlesi | "one continuous shot, no zoom, no cuts." | "one continuous shot, no zoom, no cuts, the framing stays the same from the first frame to the last." |

Sahneye göre yer adı: S1 street, S2 square, S3 intersection (talimattaki sırayla). Huni tarifi ("a colossal spinning
fire tornado, a twisting funnel several times taller than the houses and trees, … its wide base engulfing the houses")
bayt bayt aynı.

Not: aef6aa9'da coğrafya metni "one block from the camera **on {yer}**" diye bağlanıyordu. Aynı bağlantı korundu,
"on {yer}" talimattaki cümlenin hemen ardına geldi ("… at the same distance the whole time on a café-lined square at
the edge of Los Angeles, …"). İstersen bu bağlantıyı değiştiririm.

### Kamera

Yalnız yüksek kameralar: K1 hit kamerası, K2 karşı köşe, K4 balkon, K5 köşe çatı. Göz hizası yok, K3 pasif (16 Ara).
Menüden ya da 🎲 ile başka kamera seçilemez (test).

## Pasif yapılan beatler (madde 6)

Bu modda **ek pasif beat yok.** aef6aa9 havuzundaki aktif beatlerin hiçbiri huninin kameraya yaklaşmasını
gerektirmiyor:

| Beat | Metin | Durum |
|---|---|---|
| M1 | The funnel hurls a car skyward. | aktif |
| M3 | A burning power pole falls. | aktif |
| M4 | A burning tree is torn out and thrown into the street. | aktif |
| F2 | The funnel flips a bus. | aktif |
| F3 | The funnel lifts a pickup truck and hurls it across the {place}. | aktif (yana savurma, yandan harekete uyar) |
| M2 | The funnel rips a roof off. | pasif (aef6aa9'dan beri, zayıf an) |
| F1 | Debris flies past the camera. | pasif (aef6aa9'dan beri; ayrıca moloz kameranın yanından geçer, yakınlık ister) |
| M1+F3 | iki araç fırlatma arka arkaya | yasak çift (aef6aa9'dan beri) |
| M5 | fdc3149 "kameraya doğru ilerler" | bu modda hiç yok |

Aktif çiftler: M1F2, M3F2, M3F3, M4F2, M4F3 (5).

## Örnek tam prompt: LA · Griffith, S2 meydan

Hit kamerası K1, M3 direk + F3 kamyonet (sabah testindeki orta/final). **224 kelime, 1304 karakter.**

> 0-4s: In the very first frame a colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, is already at the left side of the square and sweeping quickly from left to right across it, passing in front of the camera at the same distance the whole time on a café-lined square at the edge of Los Angeles, burning hills beyond, the Griffith Observatory close and large right behind, its wide base engulfing the houses. Eight people and several cars flee at full speed toward and past the camera. 4-9s: A burning power pole falls. 9-15s: The funnel lifts a pickup truck and hurls it across the square. Handheld footage filmed on a rooftop terrace above the street, high vantage, the tornado filling half the frame, top never cut off; slight hand shake, the camera stays fixed, an empty foreground; one continuous shot, no zoom, no cuts, the framing stays the same from the first frame to the last. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting debris. The funnel keeps moving sideways across the frame at a steady quick pace and never comes closer to the camera. Everything moves in real time, never in slow motion. No readable signs, text or flags. The Griffith Observatory stays clearly recognizable and untouched.

## Kelime/karakter sınırı (madde 7)

300 birleşim (5 coğrafya × 5 çift × 3 sahne × 4 kamera). **282'si sığıyor, 18'i sığmıyor.** Talimat gereği hiçbir
metin kısaltılmadı. Sığmayan birleşim seçilmez (mevcut `fits()` süzgeci): menüde ve 🎲'de gelmez.

- **En uzun birleşim: 234 kelime** (A23 Lizbon + M4F3 + S3 kavşak + K1/K4/K5; 1338-1345 karakter).
- En uzun sığan: 230 kelime (A21 LA + M4F3 + S3 + K2). En kısa: 206.
- Karakter sınırı (1400) hiçbir birleşimde aşılmıyor (en çok 1364).

Sığmayan 18 birleşimin hepsi **M4F3** (ağaç + kamyonet):

| Coğrafya | Sahne | Kamera | Kelime |
|---|---|---|---|
| A21 LA | S3 kavşak | K1 / K4 / K5 | 231 |
| A23 Lizbon | S2 meydan | K1 / K2 / K4 / K5 | 233 / 232 / 233 / 233 |
| A23 Lizbon | S3 kavşak | K1 / K2 / K4 / K5 | 234 / 233 / 234 / 234 |
| A24 Vancouver | S2 meydan | K1 / K4 / K5 | 231 |
| A24 Vancouver | S3 kavşak | K1 / K2 / K4 / K5 | 232 / 231 / 232 / 232 |

Eksene göre en kısa / en uzun kelime:

| Eksen | Değerler |
|---|---|
| Çift M1F2 · M3F2 · M3F3 · M4F2 · M4F3 | 207-222 · 206-221 · 213-228 · 212-227 · 219-234 |
| Coğrafya A21 · A22 · A23 · A24 · A25 | 213-231 · 210-228 · 216-234 · 214-232 · 206-224 |
| Sahne S1 · S2 · S3 | 206-230 · 209-233 · 210-234 |
| Kamera K1 · K2 · K4 · K5 | 207-234 · 206-233 · 207-234 · 207-234 |

### 13.4 aksiyon cümlesi bu modda yok

aef6aa9'da ateş hortumu stil ekinin sonunda "Nonstop action from the first frame to the last." vardı. Bu modda
eklenseydi 91 birleşim daha sınırı aşardı. 22 Ara kararına göre (13.4 yalnız hiç birleşim kaybettirmeyen modlarda)
eklenmedi. Karar senin: eklensin istersen sığmayan sayısı 18'den 109'a çıkar.

## Testler

Yeni `tests/test_ates_yandan_22ara3.py` (13 test):

- Huni cümleleri aef6aa9 ile bayt bayt aynı: bugünkü üç değişiklik geri alınınca şablon aef6aa9 şablonunun
  sha256'sı (`79faa6b4…`).
- Açılış her sahnede talimattaki cümle (S1 street, S2 square, S3 intersection); açılış fiili kapısı temiz.
- Stil cümlesi tek sefer, huni stil cümlesinin hemen ardında, hikâyede değil stil ekinde.
- fdc3149 cümleleri ve M5 bu modun hiçbir promptunda ve beat'inde yok.
- Yalnız K1/K2/K4/K5 seçilebiliyor: G1-G5 ve K3 menüden reddediliyor, `build_scene` hata veriyor; 60 rastgele
  üretimde kamera hep yüksek, dördü de geliyor, hiçbiri sınırı aşmıyor.
- Her kamera cümlesinde "no zoom, no cuts, the framing stays the same from the first frame to the last."
- Beat havuzu: 5 aktif çift, ek pasif yok.
- Sığma: sığmayan 18 birleşim listesi birebir, `fits()` hepsini eliyor; LA S2 örneği 224 / 1304.
- ⭐ Hit kopyası (ateş hortumu) HAT 1 şablon hash'i değişmedi (`73e13fe5…`), etiketi "HAT 1".
- Menü: 🆕 Hat 2'de "🔥 Ateş hortumu · Yandan geçiş · HAT 2" düğmesi var, Yangın kategorisinde yok; Onay
  satırlarında "HAT 2".

Diğer modlar değişmedi: değişiklikten önce ve sonra 31 görünümün (bütün hat1 modlarının pasif dahil tüm
birleşimleri + `kamera_simge.views()`) prompt hash'leri karşılaştırıldı, hepsi aynı.

### Eski testlerde güncellenen beklentiler

Kod hatası yoktu. Bütün hat1 modlarını gezen eski testler ateş hortumu istisnasını yalnız `ates` adıyla tanıyordu.
Yeni mod aynı yapıda olduğu için istisna ona da uygulandı (her satırda "22 Ara (3. tur)" yorumu):

- `test_hat1`: hit hash'i (ateşle aynı), yeni şablon hash'i (`39170931…`), simge coğrafya sayısı (5), hit ortası
  kontrolü ateşin eski değişiklik setinden, Onay etiketi `hat_label`.
- `test_kamera_simge`: görünüm listesi, simge sayısı (5, 1), yakın insan satırı istisnası.
- `test_opening_verbs`: gerçek zaman satırı istisnası.
- `test_birlesik_16ara`: K5 kısa kamera cümlesi istisnası.

### Tam paket

Çevrimdışı paket 8 parça hâlinde (`scripts/run_tests_offline.py --modules`, 124 test modülü):

| Parça | Test | Hata | Başarısız |
|---|---|---|---|
| 1 | 225 | 0 | 0 |
| 2 | 408 | 0 | 0 |
| 3 | 432 | 0 | 0 |
| 4 | 301 | 0 | 0 |
| 5 | 239 | 0 | 0 |
| 6 | 240 | 0 | 0 |
| 7 | 244 | 0 | 0 |
| 8 | 346 | 0 | 0 |
| Toplam | 2435 | 0 | 0 |

Engellenen ağ denemesi 0, gerçek dosyalarda değişiklik yok. (İlk koşuda parça 4, 5, 6 ve 8'de yukarıdaki eski
beklentiler kırmızıydı; güncellemeden sonra bu dört parça yeniden koşuldu, yeşil.)

## Değişen dosyalar

| Dosya | Değişiklik |
|---|---|
| `core/hat1.py` | Dosya sonunda yeni mod bloğu (`_yandan_mode`, `hat_label`, `hat2_menu_modes`). `_fill` içinde `{yandan_yer}` yuvası. Onay satırı ve açıklamada etiket `hat_label` (diğer modlarda "HAT 1" aynen). |
| `core/kamera_simge.py` | Yeni modun göz hizası gerekçesi (yalnız yüksek kamera). |
| `bot.py` | 🆕 Hat 2 menüsüne düğme; Yangın kategorisinde gizli; HAT 1 metinleri `hat_label`. |
| `tests/…` | Yeni test dosyası + dört eski testte istisna. |

## Railway (push öncesi)

11:25 UTC kontrol: canlı deploy `29979319` (468f8ca) SUCCESS, devam eden deploy yok. Son kayıt 10:45 UTC bot açılışı
(tek seferlik "Conflict", eski kopya kapanırken). Ondan sonra yeni üretim yok, bot boşta.

## Commit, push, deploy

- Commit: `3cd3244` "22 Ara (3. tur): yeni mod 🔥 Ateş hortumu · Yandan geçiş · HAT 2", push `master:main`
  (468f8ca..3cd3244). Push'tan hemen önce (11:27 UTC) Railway yeniden kontrol edildi: hâlâ boşta.
- GitHub CI: run 51045738877 **success**.
- Railway deploy: `b805c5fa` **SUCCESS** (3cd3244). Bot 11:34:36 UTC'de açıldı ("DeepMyster Telegram botu başlıyor",
  mod TEST), açılış ve teslim kurtarması boş.
- 11:34:41'de tek seferlik Telegram "Conflict": eski kopya kapanırken iki kopya birkaç saniye çakıştı (her deploy'da
  normal). 11:35:56 kontrolünde tekrar etmedi.

Telegram testi bekliyor: ilk karede huni solda mı, 15 sn boyunca soldan sağa geçiyor mu, kameraya hep aynı mesafede
mi (büyüyüp ateş duvarına dönmüyor), kamera zoom yapmıyor mu.
