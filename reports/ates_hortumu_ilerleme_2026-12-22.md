# Ateş hortumu ilerleme düzeltmesi (22 Aralık, ikinci tur)

Gerçek GPT/Kie denemesi yapılmadı, yalnız birim testleri.

## Sorun

aef6aa9 sonrası ilk LA testinde (hit kamerası, M3 direk + F3 kamyonet) huni şekli düzeldi, mantar bulutu yoktu.
Ama hortum 15 saniye boyunca kavşağın arkasında yerinde durdu. Açılış yalnız hortumun nerede olduğunu söylüyordu,
nereye gittiğini söylemiyordu. 8. saniye civarında kamera da yakınlaştı.

## Değişen dosyalar

| Dosya | Değişiklik |
|---|---|
| `core/hat1.py` | Yeni `_apply_22ara_ilerleme()` bloğu (dosya sonu). `_fill` içinde sahneye göre açılış yönü yuvası (`{ilerle_acilis}`), `beat_text_of` içinde sahneye göre orta yuvası (`{ilerle_orta}`). Eski değerler `*_eski_22ara2` anahtarlarında. |
| `tests/test_ates_ilerleme_22ara2.py` | Yeni, 9 test (SON listesindeki her madde). |
| `tests/test_buyuk_duzeltme_22ara.py` | Tek satır: açılış beklentisi "one block from the camera on" yerine "one block from the camera and advancing steadily straight". Huni testi aynen. |

Not: "is already one block from the camera" ifadesi yalnız HAT 1 ateş hortumu modunda var (S1/S2/S3 sahneleri). Diğer
ateş modlarında (tahliyeler, eski Hit kopyası sürümleri) bu açılış yok; onlara dokunulmadı.

## Madde 1: Açılış, hem konum hem hareket

| Sahne | Yeni açılış ifadesi |
|---|---|
| S1 bulvar | "is already one block from the camera and advancing steadily straight **down the street** toward the camera on a wide boulevard at the edge of {şehir}, ..." |
| S2 meydan | "is already one block from the camera and advancing steadily straight **down the square** toward the camera on a café-lined square at the edge of {şehir}, burning hills beyond, ..." |
| S3 kavşak | "is already one block from the camera and advancing steadily straight **across the intersection** toward the camera on a traffic-light intersection with a gas station at the edge of {şehir}, ..." |

Açılışın geri kalanı aynen: huni tarifi, simge cümlesi, "its wide base engulfing the houses", sekiz kişi ve araçlar.

## Madde 2: İlerleme video boyunca

- 2.1 Stil ekine, huni stil cümlesinin hemen ardına: "The funnel keeps advancing toward the camera the whole time and ends much closer than it started."
- 2.2 Orta havuzuna M5 (sahneye göre):
  - S1/S2: "The funnel advances down the street toward the camera, swallowing parked cars as it comes."
  - S3: "The funnel crosses the intersection toward the camera, swallowing the traffic lights and stopped cars."
  - M5, F2 (otobüs) ve F3 (kamyonet) ile aktif: M5F2, M5F3. F1 pasif kaldığı için M5F1 de pasif.
- 2.3 M1, M3, M4, F2, F3 aktif kaldı. Aktif çiftler: M1F2, M3F2, M3F3, M4F2, M4F3, M5F2, M5F3 (7). M1+F3 yasak çifti aynen.

## Madde 3: Kamera yakınlaşmasın

Dört yüksek kameranın (K1 hit kamerası, K2 karşı köşe, K4 balkon, K5 köşe çatı) ortak kamera cümlesi:
"no zoom, no cuts, **the camera never moves closer, the framing stays the same from the first frame to the last**."

## Kelime sınırı (Madde 2.4 / 3.2)

Üç ekleme 420 birleşimin 29'unu 230'un üstüne çıkardı (en uzun 235: Griffith + M5F3 + kavşak). Kurala göre beat,
kamera, coğrafya elenmedi; huni ve simge cümlelerine dokunulmadı. Stil ekindeki iki tekrar çıktı:

| Çıkan | Neden tekrar |
|---|---|
| "the camera stays fixed," | Yeni cümle ("the camera never moves closer, the framing stays the same from the first frame to the last") aynı kısıtı daha güçlü söylüyor. |
| "one continuous shot," | "no cuts" aynı şeyi söylüyor. |

Sonuç: 420 birleşimin hepsi sığıyor, en uzun 228 kelime. Hiçbir şey elenmedi.

| Eksen | En kısa | En uzun | Birleşim |
|---|---|---|---|
| K1 / K2 / K4 / K5 | 197 / 196 / 197 / 197 | 228 / 227 / 228 / 228 | 105'er |
| S1 / S2 / S3 | 196 / 199 / 200 | 224 / 227 / 228 | 140'ar |
| M1F2 · M3F2 · M3F3 · M4F2 · M4F3 · M5F2 · M5F3 | 197 · 196 · 203 · 202 · 209 · 206 · 213 | 212 · 211 · 218 · 217 · 224 · 221 · 228 | 60'ar |
| A21 LA · A22 Atina · A23 Lizbon · A24 Vancouver · A25 Avustralya | 203 · 200 · 206 · 204 · 196 | 225 · 222 · 228 · 226 · 218 | 84'er |

(aef6aa9'da en uzun birleşim 187 kelimeydi.)

## Örnek tam prompt (LA, hit kamerası K1, kavşak S3, M3 direk + F3 kamyonet: testteki birleşim)

215 kelime, 1289 karakter:

> 0-4s: In the very first frame a colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, is already one block from the camera and advancing steadily straight across the intersection toward the camera on a traffic-light intersection with a gas station at the edge of Los Angeles, the Griffith Observatory close and large right behind, its wide base engulfing the houses. Eight people and several cars flee at full speed toward and past the camera. 4-9s: A burning power pole falls. 9-15s: The funnel lifts a pickup truck and hurls it across the intersection. Handheld footage filmed on a rooftop terrace above the street, high vantage, the tornado filling half the frame, top never cut off; slight hand shake, an empty foreground; no zoom, no cuts, the camera never moves closer, the framing stays the same from the first frame to the last. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting debris. The funnel keeps advancing toward the camera the whole time and ends much closer than it started. Everything moves in real time, never in slow motion. No readable signs, text or flags. The Griffith Observatory stays clearly recognizable and untouched. Nonstop action from the first frame to the last.

Aynı yer ve kamera, yeni orta M5 + F3: 225 kelime, 1364 karakter. Orta cümlesi: "4-9s: The funnel crosses the intersection toward the camera, swallowing the traffic lights and stopped cars."

## Testler

Yeni `tests/test_ates_ilerleme_22ara2.py` (9 test):

- Bütün açılışlarda (420 birleşim) "advancing" ve "toward the camera" var, sahneye göre yön doğru.
- Açılışın geri kalanı (huni, taban, sekiz kişi, simge) aynen.
- Stil ekinde 2.1 cümlesi tek sefer, huni stil cümlesinin hemen ardında.
- Dört kameranın kamera cümlesinde "no zoom, no cuts, the camera never moves closer, ..." var.
- M5F2 / M5F3 havuzda, metni sahneye göre, yasak fiil yok; `build_scene` ile gerçekten seçiliyor.
- M1, M3, M4, F2, F3 aktif; M1F3 yasak.
- Huni cümleleri aef6aa9 ile birebir: bugünkü dört değişiklik geri alınınca şablon, aef6aa9 şablonunun sha256'sıyla aynı (`79faa6b4…`). Yani başka hiçbir parça değişmedi.
- 420 birleşimin hepsi ≤230 kelime ve ≤1400 karakter. 5 coğrafya, 7 beat, 3 sahne, 4 kamera seçilebilir.

### Tam paket

Tam çevrimdışı paket 8 parça hâlinde (4'erli iki grup, `scripts/run_tests_offline.py --modules`), 123 test modülünün hepsi parçalarda:

| Parça | Test | Hata | Başarısız |
|---|---|---|---|
| 1 | 392 | 0 | 0 |
| 2 | 445 | 0 | 0 |
| 3 | 312 | 0 | 0 |
| 4 | 240 | 0 | 0 |
| 5 | 236 | 0 | 0 |
| 6 | 243 | 0 | 0 |
| 7 | 344 | 0 | 0 |
| 8 | 210 | 0 | 0 |
| Toplam | 2422 | 0 | 0 |

Engellenen ağ denemesi 0, gerçek dosyalarda değişiklik yok.

### İlk tam koşuda çıkan kırmızılar

İlk koşuda 6 test kırmızıydı. Kod hatası yoktu; hepsi bugünkü talimatın bilerek değiştirdiği davranışı kilitleyen eski
beklentilerdi. Test güncellendi, her satırda "22 Ara (2. tur)" yorumu ve eski değer duruyor:

- `test_goz_hizasi_17ara_gece` (2 test): aktif beat 5 → 7, birleşim 300 → 420.
- `test_meteor_ates_su_17ara_sabah`: birleşim 300 → 420.
- `test_simge_17ara`, `test_asama5_digerleri`: açılış "one block from the camera on" → "one block from the camera and advancing steadily straight" (huni kısmı aynen kontrol ediliyor).
- `test_hat1` (şablon hash): ateş hortumu 79faa6b4… → 73e13fe5…. Yeni testte, bugünkü değişiklikler geri alınınca 79faa6b4… çıktığı ayrıca doğrulanıyor.

## Railway (push öncesi)

Son üretim 22 Ara 09:47:50 UTC'de başlayıp 09:50:39'da bitti (LA testi, ✅ Tamamlandı, Test Modu). Ondan sonra
günlükte yeni kayıt yok. Çalışan üretim yok, bot boşta.

## Commit, push, deploy

- Commit: `fdc3149` "22 Ara (2. tur): ateş hortumu ilerleme + kamera yakınlaşmaz", push `master:main` (d454b71..fdc3149). Push'tan hemen önce (10:26 UTC) Railway yeniden kontrol edildi: hâlâ boşta.
- GitHub CI: run 51033937867 **success** (10:34:58 UTC).
- Railway deploy: `ca589b8f` **SUCCESS** (fdc3149). Bot 10:34:34 UTC'de açıldı ("DeepMyster Telegram botu başlıyor", mod TEST), açılış ve teslim kurtarması boş.
- 10:34:39'da tek seferlik Telegram "Conflict (terminated by other getUpdates request)": eski kopya kapanırken iki kopya birkaç saniye çakıştı. 10:37'deki kontrolde tekrar etmedi, eski deploy REMOVED.

Telegram testi bekliyor: ilk karede huni yakında ve kameraya doğru ilerliyor mu, 15 sn boyunca yaklaşıp sonda çok daha yakında mı, kamera hiç yakınlaşmıyor mu.
