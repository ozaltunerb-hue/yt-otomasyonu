# 🌋 Kül v11 + 🪨 Falez + coğrafya dengesi + madde 0 tablosu, 18 Ara 2026

Gerçek Kie / GPT çağrısı yapılmadı; testler mock. Notion'dan yalnız okuma yapıldı (Üretim + Paylaşımlar dökümü).
Sınır 230 kelime / 1400 karakter. Simge kuralı, dolu sahne kapısı ve ✋ Onay kapısı aynen duruyor.

## 1) 🌋 Kül bulutu Hat 1 tabanı: v8 → v11 Ekvador

Kaynak: 3 Ara 02:18 UTC üretimi, Notion `42bd048d-625e-81d1-a98c-c4284ea1db8a` (commit fd6949d, iskelet K3|S2|F2),
4 Ara paylaşımı, **168.513** izlenme (v8: 16.112). Kie prompt'u Notion "Prompt" alanından bayt bayt alındı
(`HIT_KUL_V11`, testte Notion metniyle birebir karşılaştırılıyor).

Değişen yerler:
- **Coğrafya cümlesi** (menüye göre): "a small town of white adobe houses, spread out with yards and trees between
  them, old pickups and small trucks parked along the roadside," → "{coğrafya}, {o coğrafyanın araçları} parked along
  the roadside," (v8 ile aynı yuva).
- **Sığma:** Hawaii (234) ve Washington (236) sınırı aşıyordu. Değişebilen tek yer coğrafya cümlesi olduğu için
  yalnız o kısaldı: Hawaii "a Big Island town of plantation houses below Kīlauea", Washington "a fir-lined
  Washington town below Mount St. Helens". Napoli aynen.
- **Dolu sahne kapısı için zorunlu tek ek:** v11'in insan cümlesinde rakam yok ("People watch ... a crowd of
  villagers sprints"). Kapı (a) en az 6 kişiyi rakamla istiyor, Hat 1'in Aşama 3 kuralı da "a crowd" ifadesini
  yasaklıyor. Yalnız rakam girdi: "**Five** people watch from rooftops; from the first frame **twelve villagers
  sprint** toward the camera right below it, big in frame." (v8'deki "eight villagers sprint" emsali.)
- Stil satırı "Real time, never slow motion, people run at full speed." (16 Ara kuralı, kapı (a) için gerekli) v8'deki
  gibi ekleniyor.
- "No person or face close to the camera." **eklenmiyor**: v11'de yok, kalabalık kameranın hemen altında "big in
  frame" (ateş hortumu emsali).

Orta ("One falls; ... runs on.") ve final ("The cloud swallows the church tower ...") v11'in kendi metni, birebir.

**Kamera:** K1 (Hit kamerası) = v11'in tepe yolu virajı kamerası, birebir. 10 Ara'daki kalıcı kamera kuralı ve
testleri her Hat 1 modunda en az 2 yüksek kamera + göz hizası grubu istediği için menü duruyor: K2 karşı köşe, K4
balkon, K5 köşe çatı + G2 dükkân vitrini. Korkuluk ifadesi kameraya uyuyor: K1'de "roadside railing" (v11 birebir),
teras kameralarında "terrace railing". G1 (benzinlik) çıktı: v11 sahnesi kasaba meydanı ve kapı (d) benzinliği
meydanda yasaklıyor. **Karar (18 Ara, Bahadır):** kül bulutu tek kameraya kilitlenmiyor, istisna yazılmadı. Menü
kalıyor; v11 kamerası menüde ilk sırada "Hit kamerası" (K1). Aktif kamera sırası: K1, K2, K4, K5, G2.

Dolu sahne doğrulaması: 3 coğrafya × 5 kamera = **15 birleşim, hepsi kapıdan geçiyor**, en uzun 230 kelime / 1343
karakter.

Örnek (Napoli, K1, 226 kelime / 1312 karakter):
```
0-4s: A pyroclastic cloud races down the volcano’s flank and slams into the far side of the wide town square with a white church of Naples, with Mount Vesuvius erupting above the city, small cars, scooters and a city bus parked along the roadside, with an open stretch of road between the camera and the first houses. Glowing lava streaks down the volcano's cone. Five people watch from rooftops; from the first frame twelve villagers sprint toward the camera right below it, big in frame. 4-9s: One falls; right in front of him a power pole crashes across the road in sparks, and he scrambles up and runs on. 9-15s: The cloud swallows the church tower and slams into the houses around the square. Handheld footage shot by a person standing at a hillside road bend above the town, high vantage looking across the rooftops toward the erupting volcano; slight hand shake, the camera stays fixed, tilting down no more than slightly and never descending, the erupting volcano always visible in the upper third of the frame, a corner of the roadside railing in the foreground; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags.
```

## 2) 🪨 Falez

- Tekne cümlesi talimattaki gibi: "Five different boats spread across the water — a tour boat, a ferry, sailboats and
  a motorboat — with about eight people on each deck."
- 6 kişi muafiyeti kalktı (`PEOPLE_EXEMPT` boş); falez kapıdan normal geçiyor.
- Önceden kalma hata düzeldi: 17 Ara'da Onay açıklaması güncellenmemişti, hâlâ "on iki tur teknesi" diyordu. Artık
  yeni açılışı ve beş tekneyi anlatıyor.
- 124 birleşim, hepsi kapıdan geçiyor (önce 128; cümle 2 kelime uzadı, 4 birleşim sınırı aşıyor ve seçilmiyor). En
  uzun 230 / 1330.

## 3) Coğrafya dengesi

- 🌊 Ani sel: Paris (S5) ve Lizbon (S6) **pasif** (kod duruyor). Şimdi ABD 4, Avrupa 3, Kanada 1, LatAm 1.
- 🌉 Köprü: **🇺🇸 Pittsburgh (G13)** eklendi. "Setting: a Pittsburgh riverside street with a yellow steel bridge over
  the Allegheny." Simge: "The downtown Pittsburgh skyline stands close and large right behind the action ...". Neden
  Pittsburgh: üç nehrin kavşağı, sarı çelik köprüler, gerçek taşkın tarihi (1936). Portland'ın tek tanınır simgesi
  yazılı tabela (White Stag), simge kuralına takılır. Köprüde ABD 3 / 6 (önce 2 / 5). 29 yeni birleşim, hepsi
  kapıdan geçiyor.

## 4) Madde 0 tablosu (kül dışında hiçbir taban değişmedi)

| Kategori | Şu anki taban (tarih) | En son paylaşılan başarılı üretim | En çok izlenen paylaşım | Öneri |
|---|---|---|---|---|
| 🔥 Ateş hortumu | 26 Kas üretimi (28 Kas paylaşımı, 508.005) | 14 Ara Hat 1 California, 4.714 | 9 Eki ilk ateş hortumu ve 26 Eki dağ köyü, ikisi de ~1.000.000 | 26 Eki dağ köyünün Kie prompt'unu çıkarıp aday yap (aynı izlenme, 7,5 kat gönderim). Taban şimdilik kalsın. |
| 🔥 Orman yangını | 9 Eki üretimi (19 Eki, 10.091.360) | 23 Kas Hit kopyası v3, 4.862 | Taban = 19 Eki, 10.091.360 | Değiştirme. |
| 🌋 Kül bulutu | **YENİ:** v11 Ekvador (4 Ara, 168.513) | 4 Ara v11 Ekvador, 168.513 | 13 Eki, 2.128.943 | v11 kalsın. 13 Eki metni kapıya takılıyor ("barely visible", araç yok). |
| 🌊 Ani sel | 30 Kas üretimi (30 Kas, 2.006.287) | 7 Ara Hit kopyası sel, riviera, 290.278 | Taban = 30 Kas, 2.006.287 | Değiştirme. |
| 🌪️ Hortum (liman) | 31 Eki üretimi (1 Kas, 10.373.869) | 5 Ara marina modu, Avustralya, 148.852 | Taban = 1 Kas, 10.373.869 (kanal rekoru) | Değiştirme. |
| 🌪️ Cadde | 9 Eki üretimi (17 Eki, 763.275) | 17 Kas cadde Yaklaşma, 70.793 | Taban = 17 Eki, 763.275 | Değiştirme. |
| ⛰️ Heyelan | 1 Eki üretimi (2 Eki, 431.486) | 15 Ara Hat 1 Rio, 514.000 | 15 Ara Hat 1 Rio, 514.000 | Değiştirme: 15 Ara zaten bu tabandan çıktı. Brezilya kitlesi simgeden geldi. |
| 🌊 Dev dalga | 24 Eyl hit'i (1.419.930), Kie prompt'u kayıtta yok | 17 Ara Hat 1 New York (ölçüm yok); 13 Ara Hat 1 SF, 20.356 | 24 Eyl, 1.419.930; ikinci 28 Eki arşiv videosu, 1.000.998 | 28 Eki videosunun üretim kaydını bul. Prompt'u varsa kayıtlı bir 1M taban olur. |
| 💣 Volkan bombası | 10 Eki üretimi (10 Eki, 1.364.179) | 3 Kas (31 Eki üretimi), izlenme kayıtlı değil | Taban = 10 Eki, 1.364.179 | Değiştirme. |
| ☄️ Meteor | 29 Eki üretimi (30 Eki, 441.905) | 9 Kas eski arşiv testi, 111.645 | Taban = 30 Eki, 441.905 | Değiştirme. |

## 5) Testler

Yeni: `tests/test_18ara.py` (kül v11 Notion metniyle bayt bayt, K1'de yalnız coğrafya yuvası + rakam + stil satırı
farkı, 15 birleşim kapıda ve sınırda, falez tekne cümlesi ve muafiyet yok, Paris/Lizbon pasif, Pittsburgh).
Bilinçli değişiklik nedeniyle güncellenen eski beklentiler: kül hit/şablon hash'i (eskiler `*_PRE_18ARA`), sel bölge
sayısı (4, 1, 3, 1), köprü ABD 3 ve birleşim 148 → 177, falez 128 → 124, en uzun prompt değerleri, kül yakın insan
satırı istisnası, Hawaii coğrafya metni, kül göz hizası (yalnız G2).

## 6) Kararlar (18 Ara, Bahadır) ve 🌊 dev dalga 28 Eki araştırması

- 🔥 Ateş hortumu tabanı ve diğer tüm tabanlar **değişmedi** (yalnız kül v11 değişti).
- 🌋 Kül bulutu tek kameraya kilitlenmedi (bkz. madde 1, Kamera).

**28 Eki paylaşımı "They ran. The wave was faster. 🌊" (1.000.998):** Kie prompt'u **bulunamadı**, taban değişmedi.

- Paylaşımlar kaydı: Notion `407d048d-625e-81ec-a80c-ca3d541321b4`. Olay: "Kıyı kasabası caddesine dev dalga, yüksek
  balkondan (koşan insanlar, pikap, evler yıkılıyor)". Not alanı: "**Arşivden, daha önce paylaşılmamış video.**"
  Kayıtta üretim sayfası, Kie Task ID veya prompt bağlantısı yok.
- Üretim tablosu (DeepMyster Youtube Otomasyonu) 28 Eki öncesi tarandı: dalga / tsunami / pikap / balkon geçen tüm
  kayıtlar. Bu tarife uyan kayıt yok. En yakın adaylar ve neden uymadıkları:
  - 4 Eki 10:07 UTC `3efd048d-625e-818b-9113-fd06aa490974` (Kie 9e5aea55…): ikinci kat balkonu + pikap var, ama
    palmiyeli bulvar ve cam kuleler, koşan insan yok, kamera göz hizasında dalgayı takip ediyor.
  - 4 Eki 11:06 UTC `3efd048d-625e-8137-aa87-c4b1719b2339` (Kie 7c0c2ecd…): beş kişi kaçıyor + pikap + ahşap evler,
    ama kamera dalgakıran üstünde, balkon değil; evler yıkılmıyor.
  - 4 Eki 10:31 ve 1 Eki 14:31 kayıtları: promenat / dalgakıran kamerası, koşan insanlar kameraya gelmiyor.
- 24 Eyl hit'i (1.419.930) gibi bu video da bot kaydından önceki / dışındaki arşivden geliyor görünüyor. 12-26 Eyl
  arasındaki 35 kaydın prompt'u ve videosu zaten kurtarılamamıştı (panel yedeği notu).
- Öneri: video dosyası sende varsa ilk kareye bakıp 24 Eylül modu (DALGA24) ile aynı sahne mi kontrol edelim. Bunun
  için bir şey değiştirmedim.

## 7) Tam test paketi

8 parçada sırayla, çevrimdışı: 324 + 464 + 269 + 244 + 228 + 191 + 332 + 328 = **2380 test, hepsi yeşil**, ağ denemesi
0, gerçek dosya değişikliği yok. İlk koşuda 1 eski beklenti düştü: `test_hat1_asama2.test_regions` köprüde "ABD tam
2" istiyordu (17 Ara Köln istisnası). Pittsburgh ile köprü ABD 3 / 6 oldu ve genel kurala ("en az yarısı ABD")
uyuyor; istisna kaldırıldı, parça tekrar koşturuldu, yeşil.
