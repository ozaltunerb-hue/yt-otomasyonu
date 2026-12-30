# "İlk saniye" taraması (30 Aralık 2026)

Salt okuma. Kod, prompt, test ve fixture değişmedi. Kie ve GPT çağrısı yapılmadı. Notion yalnız okundu.

## Özet

Menüde 44 aktif mod var: 11 HİT KOPYASI, 33 DİĞER.

| risk | toplam | hit kopyası | diğer |
|---|---|---|---|
| YÜKSEK | 8 | 2 | 6 |
| ORTA | 24 | 7 | 17 |
| DÜŞÜK | 12 | 2 | 10 |

1. **Açılış cümlesi her modda koddan geliyor.** GPT yalnız normal olayların bir kısmında ilk 4 saniyenin insan cümlesini yazıyor. Yani ilk cümle GPT'ye dokunmadan değiştirilebilir.
2. **Temas kapısı yalnız 4 modda çalışıyor:** Hat 2 dolu, Paris · Bir-Hakeim, köprü, falez. Bunların üçü istisnayla geçiyor (Paris, köprü, falez). Diğer 40 modda bu kapı yok.
3. **"already" yazmak tek başına yetmiyor.** New York dev dalga ve Twelve Apostles falez "already" ile başladı, yine de ilk 1,5-3 sn sakin ya da uzak kaldı. Sydney meteor ise işe yaradı. Yakınlık ve ilk karede koşan insan da yazılmalı (bu benim yorumum, az sayıda videoya dayanıyor).
4. **Hit kopyalarında açılış ayrılabiliyor.** 11 modun hepsinde açılış cümlesi promptta tek kez geçiyor; değişince geri kalan metin birebir kalır. Dikkat edilecek bağlar aşağıda.

## Karar isteyen noktalar

- **Kilitli modlar:** ateş hortumu, ani sel ve heyelanın Positano seçeneği. Açılış değişirse bu kilit testleri kırmızı olur. Senin açık onayın olmadan dokunulmaz.
- **Daha önce geri alınan açılışlar:** 22 Ara'da ani sel ve ateş hortumu "already" açılışına geçmişti. Ateş hortumu aynı gün, ani sel 23 Ara'da senin kararınla hit metnine döndü. Gerekçe: durum açılışı suyun yükselme kademesini ve hortumun ormandan çıkışını bozdu. Yeni açılış bu kademeyi korumalı.
- **Kelime payı:** sınır 230 kelime / 1400 karakter. En uzun birleşimi sınıra dayanan hit kopyaları: kül bulutu, ani sel, hortum, meteor, dolu, bombada karakter sınırı. Bunlarda yeni açılış eskisinden uzun olamaz.
- **Açılışa bağlı devam cümleleri:** kül bulutunda odak bina, ani selde ilk dalga, bombada yanan araçlar, meteorda su sütunu açılışta kalmalı. Ateş hortumu, cadde ve dev dalgada şehir yalnız ilk cümlede yazıyor.

## Riski nasıl verdim

- **YÜKSEK:** olay uzakta ya da sonradan geliyor, veya aynı kalıptaki video ilk saniyede sakin çıktı.
- **ORTA:** olay ilk cümlede ama mesafe yazmıyor ya da çarpma henüz gerçekleşmemiş.
- **DÜŞÜK:** olay ilk karede ve yakında.

Bu benim değerlendirmem. Geçme oranları ve ilk saniye gözlemleri Notion paylaşım notlarından. Video dosyalarını izlemedim.

## Sınırlar

- **Paylaşım tarihleri elle eşlendi.** Notion'daki paylaşım kayıtlarında üretim bağlantısı yok; eşleme olay adı ve nottan yapıldı. "Yok" = eşleşen kayıt bulamadım, hiç paylaşılmadığı kesin değil.
- **Son üretim** = Notion'da tamamlanmış son kayıt. İptal ve hatalar sayılmadı. "Eski açılışla" ya da sürüm notu varsa, o video bugünkü metni sınamıyor.
- **Alıntılar birer örnek.** Coğrafya, araç ve kişi sayısı seçime göre değişir. Normal olaylarda açılış dönüşümlü; parantezdeki sayı 40 denemede kaç kez geldiği. İnsan cümlesi GPT'den gelen olaylarda alıntı kod yedeğidir, canlıda farklı olabilir.
- **"⭐ Hit kopyası" dışındaki "Hit kalıbı" modlarını** DİĞER saydım, çünkü hit promptunun birebir kopyası değiller.


## Öncelik tablosu

Sıra: önce risk, sonra son üretim tarihi. Tarihler Türkiye saati.

| mod adı | etiket | risk | son üretim | son paylaşım |
|---|---|---|---|---|
| ⭐ Hit kopyası (hortum) | HİT KOPYASI | YÜKSEK | 27.12.2026 | 28.12.2026 (Seattle) |
| ⭐ Hit kopyası (ani sel) | HİT KOPYASI | YÜKSEK | 23.12.2026 | 30.12.2026 (Chicago) |
| 🪨 Falez çöküşü | DİĞER | YÜKSEK | 18.12.2026 ("breaking off" ile) | 22.12.2026 (Twelve Apostles) |
| ⭐ Hit kalıbı · 24 Eylül | DİĞER (hit'ten türetilmiş) | YÜKSEK | 28.11.2026 (v1) | 29.11.2026 (Endonezya, v1) |
| ⭐ Hit kalıbı · Yaklaşma (hortum karaya vurur) | DİĞER (hit'ten türetilmiş) | YÜKSEK | 28.11.2026 | Yok |
| ⭐ Hit kalıbı · Yaklaşma (kül bulutu) | DİĞER (hit'ten türetilmiş) | YÜKSEK | 23.11.2026 | 14.11.2026 (Endonezya) |
| 🌋 Kül bulutu köyü sarıyor | DİĞER | YÜKSEK | 05.11.2026 | 07.11.2026 (kum fırtınası olarak) |
| 🌊 Caddelerde ani sel | DİĞER | YÜKSEK | 04.11.2026 | 05.11.2026 |
| ⭐ Hit kopyası (köy çamur akıntısı) | HİT KOPYASI | ORTA | 27.12.2026 | 27.12.2026 (Positano) |
| 🌉 Nehir taşkını ve köprü | DİĞER | ORTA | 23.12.2026 | 25.12.2026 (Köln) |
| ⭐ Hit kopyası (ateş hortumu) | HİT KOPYASI | ORTA | 22.12.2026 | 24.12.2026 (Los Angeles) |
| ⭐ Hit kopyası (orman yangını) | HİT KOPYASI | ORTA | 19.12.2026 | 20.12.2026 (Avustralya) |
| ⭐ Hit kopyası (dev dalga) | HİT KOPYASI | ORTA | 16.12.2026 | 17.12.2026 (New York) |
| ⭐ Hit kopyası (volkan bombası) | HİT KOPYASI | ORTA | 16.12.2026 (eski açılışla) | Yok |
| 💧 Baraj yıkılır | DİĞER | ORTA | 05.12.2026 (v4) | 06.12.2026 (Japonya, v4) |
| 🌪️ Hortum marina rıhtımını geçer | DİĞER | ORTA | 05.12.2026 | 05.12.2026 (Avustralya) |
| ⭐ Hit kalıbı · Yaklaşma (hortum cadde) | DİĞER (hit'ten türetilmiş) | ORTA | 15.11.2026 | 17.11.2026 |
| ⭐ Hit kalıbı · Yaklaşma (helikopter) | DİĞER (hit'ten türetilmiş) | ORTA | 14.11.2026 | 19.11.2026 (İsviçre) |
| ⭐ Hit kalıbı (ateş hortumu) | DİĞER (hit'ten türetilmiş) | ORTA | 12.11.2026 | Yok |
| 🌊 Kıyı şehrinde dev dalga baskını | DİĞER | ORTA | 11.11.2026 | 28.10.2026 |
| 🏘️ Köy yamacından çamur akıntısı | DİĞER | ORTA | 10.11.2026 | 11.11.2026 |
| 🔥 Orman yangını mahalleye ulaşır | DİĞER | ORTA | 10.11.2026 | 10.11.2026 (arşiv videosu) |
| 🔥 Ateş hortumu | DİĞER | ORTA | 05.11.2026 | 06.11.2026 |
| 🏢 Apartman bloğu çöküyor | DİĞER | ORTA | 04.11.2026 | 14.10.2026 |
| 🌪️ Hortum karaya vurur | DİĞER | ORTA | 31.10.2026 | 01.11.2026 |
| 🔥 Yangın söndürme helikopteri | DİĞER | ORTA | 31.10.2026 | 04.11.2026 |
| 🌋 Volkan bombaları çatıları deliyor | DİĞER | ORTA | 31.10.2026 | 03.11.2026 |
| ☄️ Denize dev meteor düşer | DİĞER | ORTA | 31.10.2026 | 09.11.2026 (arşiv videosu) |
| 🌪️ Hortum sahil caddesini süpürür | DİĞER | ORTA | 10.10.2026 | 17.10.2026 |
| ⛰️ Yamaç çökmesi yola iner | DİĞER | ORTA | 04.10.2026 | 07.10.2026 |
| ⭐ Hit kopyası (kül bulutu) | HİT KOPYASI | ORTA | Hat 1 ile hiç üretilmedi (kaynak v11: 03.12.2026) | Hat 1 ile yok (kaynak v11: 04.12.2026) |
| ⭐ Hit kopyası (hortum cadde) | HİT KOPYASI | ORTA | Hiç üretilmedi (27.12 Onay'da iptal) | Yok |
| 🗼 Paris · Bir-Hakeim | DİĞER | DÜŞÜK | 27.12.2026 | 29.12.2026 |
| ⭐ Hit kopyası (meteor) | HİT KOPYASI | DÜŞÜK | 26.12.2026 | 26.12.2026 (Sydney) |
| 🌍 Cadde yarılır | DİĞER | DÜŞÜK | 18.12.2026 (eski açılışla) | 18.12.2026 (Seattle) |
| 🧊 DOLU · YEŞİL SUPERCELL | DİĞER | DÜŞÜK | 17.12.2026 (eski açılışla) | 19.12.2026 (ilk sürüm, Dallas) |
| 🚁 Helikopter tahliyesi | DİĞER | DÜŞÜK | 05.12.2026 (v2) | Yok |
| 🔥 Mahalle tahliyesi | DİĞER | DÜŞÜK | 03.12.2026 (v1) | 03.12.2026 (Kanada, v1) |
| ⭐ Hit kalıbı · Yaklaşma (orman yangını) | DİĞER (hit'ten türetilmiş) | DÜŞÜK | 20.11.2026 | Yok |
| 🌧️ Yamaç sokağına çamur seli | DİĞER | DÜŞÜK | 31.10.2026 | 21.10.2026 |
| 🏔️ Çığ köyü yutuyor | DİĞER | DÜŞÜK | 14.10.2026 | 15.10.2026 |
| ⛷️ Çığ kayak merkezine iniyor | DİĞER | DÜŞÜK | 14.10.2026 | Yok |
| 🌲 Çığ ormandan vadiye iniyor | DİĞER | DÜŞÜK | 14.10.2026 | Yok |
| ⭐ Hit kopyası (dolu) | HİT KOPYASI | DÜŞÜK | Hat 1 ile hiç üretilmedi (kaynak: 16.12.2026) | Hat 1 ile yok (kaynak: 19.12.2026) |

## Mod mod döküm

### 1. ⭐ Hit kopyası (ateş hortumu)

**HİT KOPYASI** · Yangın · risk **ORTA**

- **Kod:** core/hat1.py · MODES["ates"], build_scene
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a residential area of Los Angeles, its wide base engulfing the houses. Neighbors flee down the street below as cars speed away past them.”
- **Fiiller:** tears out of, engulfing, flee, speed away. **İşaretli kelime:** yok
- **İlk kare insan:** Komşular kaçıyor (flee), arabalar hızla uzaklaşıyor
- **Durum/çarpma:** ÇARPMA: hortum ormandan çıkıyor ("already" yok)
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** Hitin 1. ve 2. cümlesi; tek fark Greece → şehir. Kalan birebir kalır. Şehir adı YALNIZ 1. cümlede, yeni cümle onu taşımalı
- **Kilit:** KİLİTLİ: altın prompt testi + `birebir_issues` bayt kontrolü
- **Risk nedeni:** Huni ilk cümlede var ama mesafesi yazmıyor. 24 Ara LA videosu bu metinle: geçme %35,1

### 2. ⭐ Hit kopyası (orman yangını)

**HİT KOPYASI** · Yangın · risk **ORTA**

- **Kod:** core/hat1.py · MODES["orman"], build_scene
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, igniting roofs and trees. Six people run desperately, scattering in various directions to escape the rapidly encroaching inferno.”
- **Fiiller:** sweeps down, slams into, igniting, run, scattering. **İşaretli kelime:** yok
- **İlk kare insan:** Altı kişi koşuyor
- **Durum/çarpma:** ÇARPMA: alev iniyor ve mahalleye çarpıyor
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** Hitin 1. ve 2. cümlesi; tek fark Five → Six. Kalan birebir kalır. Açılışta coğrafya yok, en temiz değişecek mod
- **Kilit:** Açılışa özel bayt kilidi yok
- **Risk nedeni:** 20 Ara videosunda ilk karede ağaç hattı yanıyor, ama ilk 2-3 sn insanlar küçük

### 3. ⭐ Hit kopyası (kül bulutu)

**HİT KOPYASI** · Volkan · risk **ORTA**

- **Kod:** core/hat1.py · MODES["kul"], build_scene
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “A pyroclastic cloud races down the volcano’s flank and slams into the far side of the wide town square with an old sugar mill chimney of a Big Island town of plantation houses below Kīlauea, pickup trucks and a tour bus parked along the roadside, with an open stretch of road between the camera and the first houses. Glowing lava streaks down the volcano's cone. Five people watch from rooftops; from the first frame twelve villagers sprint toward the camera right below it, big in frame.”
- **Fiiller:** races down, slams into, streaks down, watch, sprint. **İşaretli kelime:** **the far side**
- **İlk kare insan:** Beş kişi çatıda duruyor (watch), on iki kişi ilk kareden kameraya koşuyor
- **Durum/çarpma:** ÇARPMA: bulut iniyor, meydanın UZAK tarafına çarpıyor
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** Hitin (3 Ara v11) ilk 3 cümlesi; yer, araç ve sayı yuvaları farklı. Kalan birebir kalır, ama final odak binayı ("swallows the …") anar: {focus} açılışta kalmalı
- **Kilit:** Açılışa özel bayt kilidi yok
- **Risk nedeni:** Olay "far side", yani uzakta; kalabalık yakında koştuğu için YÜKSEK değil

### 4. ⭐ Hit kopyası (ani sel)

**HİT KOPYASI** · Şehir Afeti · risk **YÜKSEK**

- **Kod:** core/hat1.py · MODES["sel"], build_scene
- **Setting:** “Setting: a Chicago district of brick buildings under elevated train tracks, wide asphalt roads, the Willis Tower on the skyline, in driving rain and wind, no readable signs, text or flags.”
- **Açılış:** “A waist-high wall of brown muddy floodwater bursts into the street right below the camera, while a second wall of water surges in from the far end of the street at the same time. Five people immediately flee from the overpowering surge.”
- **Fiiller:** bursts into, surges in, flee. **İşaretli kelime:** **from the far end**
- **İlk kare insan:** Beş kişi "immediately flee": suyu görünce kaçmaya başlıyor, yani ilk karede koşmuyor olabilir
- **Durum/çarpma:** ÇARPMA: su caddeye giriyor
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** 1. cümle hitten zaten farklı (23 Ara: hitte "surges into the street"). 2. cümle hitin. Kalan birebir kalır; "A second surge" finali için açılışta ilk su dalgası bulunmalı
- **Kilit:** KİLİTLİ: altın prompt testi + `sel_birebir_issues` bayt kontrolü
- **Risk nedeni:** 30 Ara Chicago: 0. sn sakin sokak, üç kişi YÜRÜYOR, su ~0,5 sn'de giriyor, geçme %23,5-30,1. 23 Ara Hamburg (eski açılış): geçme %35,6-39

### 5. ⭐ Hit kopyası (hortum)

**HİT KOPYASI** · Kıyı Hortumu · risk **YÜKSEK**

- **Kod:** core/hat1.py · MODES["hortum"], build_scene
- **Setting:** “Setting: a New York harbor waterfront of brick buildings and piers, wide quay road, the Statue of Liberty right behind, with cars parked along the quay.”
- **Açılış:** “The tornado makes landfall and crosses the seafront road in a wall of spray and debris. Six people run away from the tornado, sprinting toward the camera, nobody standing still.”
- **Fiiller:** makes landfall, crosses, run, sprinting. **İşaretli kelime:** **still** ("nobody standing still", olumsuz: sorun değil)
- **İlk kare insan:** Altı kişi kameraya koşuyor, duran yok
- **Durum/çarpma:** ÇARPMA: hortum karaya vuruyor
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** Hitin 1. cümlesi, ama "flips a parked car onto its side" 2 Ara araç kuralıyla çıkmış, yerine "wall of spray and debris" gelmiş. Kalan birebir kalır; coğrafya Setting satırında, açılışa bağlı değil
- **Kilit:** İlk cümle `test_hortum_kosu_27ara` ve `test_zayif_beat_3ara` içinde yazılı
- **Risk nedeni:** 28 Ara Seattle bu açılışla: hortum ilk 6 sn suda, insanlar küçük. Metinde ilk karede hasar yok

### 6. ⭐ Hit kopyası (hortum cadde)

**HİT KOPYASI** · Kıyı Hortumu · risk **ORTA**

- **Kod:** core/hat1.py · MODES["cadde"], build_scene
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “A violent tornado sweeps down a palm-lined coastal avenue of Lisbon, tiled buildings and yellow trams, the 25 de Abril Bridge behind, hurling signs, branches and debris along the road. Six people scramble in a panic, sprinting down the sidewalk to escape its furious path.”
- **Fiiller:** sweeps down, hurling, scramble, sprinting. **İşaretli kelime:** yok
- **İlk kare insan:** Altı kişi kaldırımda koşuyor
- **Durum/çarpma:** ÇARPMA (süren hareket): hortum caddeyi süpürüyor
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** Hitin 1. ve 2. cümlesi; tek fark "of {geo}". Kalan birebir kalır; şehir YALNIZ 1. cümlede
- **Kilit:** Açılışa özel bayt kilidi yok
- **Risk nedeni:** Hareket baştan var, yakınlık yazmıyor. Aynı cümleli 17 Kas Yaklaşma videosunda ilk karede dev huni vardı

### 7. ⭐ Hit kopyası (köy çamur akıntısı)

**HİT KOPYASI** · Heyelan · risk **ORTA**

- **Kod:** core/hat1.py · MODES["heyelan"], build_scene
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “A massive brown torrent bursts through the drenched Los Angeles hills of stucco houses with red tile roofs below the Griffith Observatory, instantly transforming the main street into a churning river. Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked pickup truck, chaos still unfolding.”
- **Fiiller:** bursts through, transforming, sprint, slams into, sweeping away. **İşaretli kelime:** **still** ("still unfolding": sürüyor anlamında, sorun değil)
- **İlk kare insan:** Yedi köylü koşuyor ("caught unaware": hazırlıksız)
- **Durum/çarpma:** ÇARPMA: çamur fışkırıyor, caddeyi nehre çeviriyor
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** Etiketsiz; hikâyenin tamamı 2 cümle. Yalnız 1. cümle değişirse 2. cümle ve kalan birebir kalır. 2. cümle açılış+orta+final olduğu için ona dokunulmamalı
- **Kilit:** Positano (L10) KİLİTLİ: `amalfi_birebir` bayt testi. L8/L9'da böyle kilit yok
- **Risk nedeni:** 27 Ara Positano: ilk ~1 sn sakin, geçme %17,6-21,2. Stil ekinde "slow-rolling" var

### 8. ⭐ Hit kopyası (dev dalga)

**HİT KOPYASI** · Şehir Afeti · risk **ORTA**

- **Kod:** core/hat1.py · MODES["dalga"], build_scene
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “In the very first frame a colossal tidal wave is already crashing over the roofs of the row of brick shops and diners across the street in a New York harbor street with the Statue of Liberty right behind and pouring into the street. Five people watch from the rooftops across the street while six others run along the street below.”
- **Fiiller:** is already crashing over, pouring into, watch, run. **İşaretli kelime:** yok
- **İlk kare insan:** Beş kişi çatıda duruyor (watch), altı kişi caddede koşuyor
- **Durum/çarpma:** DURUM: "already crashing over the roofs"
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** Açılış hitten zaten farklı (hit kaydı: "rises behind … and crashes over"). Hitin kendi Kie promptu kayıtta yok, "birebir" referansı 24 Eylül v1 metni. Kalan birebir kalır; yer ve dükkân YALNIZ 1. cümlede
- **Kilit:** Açılışa özel bayt kilidi yok
- **Risk nedeni:** Metin durum, ama 17 Ara New York bu metinle: dalga 0-3 sn caddenin sonunda kaldı

### 9. ⭐ Hit kopyası (volkan bombası)

**HİT KOPYASI** · Volkan · risk **ORTA**

- **Kod:** core/hat1.py · MODES["bomba"], build_scene
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “Dark volcanic rocks glowing at their cracks rain down, with no light trails behind them, and slam into a village street in a town of plantation houses below Kīlauea on Hawaii's Big Island, punching through roofs and igniting cars; the nearest rocks slam into the street right below the terrace. Seven people sprint away, dodging around the burning vehicles as the village transforms into a fiery maze.”
- **Fiiller:** rain down, slam into, punching, igniting, sprint, dodging. **İşaretli kelime:** yok
- **İlk kare insan:** Yedi kişi koşuyor
- **Durum/çarpma:** ÇARPMA: kayalar yağıyor ve çarpıyor (sürekli)
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** 1. cümle hitten zaten farklı (16 Ara). Kalan birebir kalır; 2. cümledeki "the burning vehicles" için açılışta araçlar yanmalı
- **Kilit:** `test_test_turu_16ara3` ilk kelimeleri arıyor
- **Risk nedeni:** Sürekli vuruş ve yakın temas yazılı, ama cümle düşüşle başlıyor; bugünkü açılışla hiç video yok

### 10. ⭐ Hit kopyası (meteor)

**HİT KOPYASI** · Meteor · risk **DÜŞÜK**

- **Kod:** core/hat1.py · MODES["meteor"], build_scene
- **Setting:** “Setting: Sydney Harbour, the Sydney Opera House close and large right behind, overcast grey sky.”
- **Açılış:** “In the very first frame a huge blazing meteor is already streaking low over the harbour, trailing fire and smoke; twelve people on the promenade already run. It strikes the sea; a towering water column erupts.”
- **Açılış, M3 (diğer coğrafyalar):** “In the very first frame a blazing meteor strikes the sea just off the coast, a huge column of water bursting into the sky. Six people run off right below.”
- **Fiiller:** M2: is already streaking, run, strikes, erupts · M3-M5: strikes, bursting, run. **İşaretli kelime:** yok
- **İlk kare insan:** M2: on iki kişi zaten koşuyor · M3-M5: altı kişi koşuyor
- **Durum/çarpma:** M2 Sydney DURUM · M3-M5 ÇARPMA
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** Açılış hitten zaten farklı (17 ve 24 Ara). Kalan birebir kalır; finaldeki "falling water column" için açılışta su sütunu bulunmalı
- **Kilit:** `test_meteor_sydney_24ara` ve `test_buyuk_duzeltme_22ara` ilk kelimeleri arıyor
- **Risk nedeni:** 26 Ara Sydney: meteor 0. sn'de gökte, geçme %15-20,2, 15,5 saatte 3,4M. M3-M5 için risk ORTA

### 11. ⭐ Hit kopyası (dolu)

**HİT KOPYASI** · Hat 2 menüsü · risk **DÜŞÜK**

- **Kod:** core/hat1.py · MODES["dolu"], build_scene
- **Setting:** “Setting: a downtown Dallas street, Reunion Tower — a tall concrete tower topped by a lattice ball — standing close and large right behind the street, clearly recognizable and untouched.”
- **Açılış:** “In the very first frame giant hailstones are already smashing into the parked cars of a downtown street in Dallas under a deep green-tinted supercell sky. Hailstones the size of golf balls bounce off the asphalt and pile up white in the bed of a dark red pickup truck parked at the curb right in front of the camera.”
- **Fiiller:** are already smashing, bounce, pile up; sprint (3. cümle). **İşaretli kelime:** yok
- **İlk kare insan:** İlk iki cümlede insan yok; 3. cümlede altı kişi koşuyor
- **Durum/çarpma:** DURUM: "already smashing into the parked cars"
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı Hat 1'de çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Hit:** Hitin 1. ve 2. cümlesi; tek fark şehir adı. Kalan birebir kalır (şehir ayrıca Setting'de var)
- **Kilit:** `test_buyuk_duzeltme_22ara` ilk kelimeleri arıyor
- **Risk nedeni:** Dolu ilk karede var ve yakında. 19 Ara notu: açılış statik ama dolu görünüyor

### 12. 🧊 DOLU · YEŞİL SUPERCELL

**DİĞER** · Hat 2 · risk **DÜŞÜK**

- **Kod:** core/hat2.py · MODES["dolu_supercell"], build_scene
- **Setting:** “Setting: a downtown Dallas street, Reunion Tower, a tall concrete tower topped by a lattice ball, close and large right behind the street, clearly recognizable and untouched.”
- **Açılış:** “In the very first frame the windshield of the car right in front of the camera shatters under giant hailstones beneath a deep green supercell sky, while a dark rotating funnel reaches down from the green cloud to the ground beyond the street, tearing roofs apart. Hailstones the size of golf balls bounce off a dark red pickup truck at the curb.”
- **Fiiller:** shatters, reaches down, tearing, bounce; sprint (3. cümle). **İşaretli kelime:** yok
- **İlk kare insan:** İlk iki cümlede insan yok; 3. cümlede altı kişi kameranın yanından koşuyor
- **Durum/çarpma:** ÇARPMA, ama ilk karede ve kameranın dibinde
- **Hikâye:** kod. **Temas kapısı:** VAR (istisnasız geçiyor)
- **Risk nedeni:** Cam ilk karede kırılıyor, huni yerde. Bugünkü açılışla video yok

### 13. 🗼 Paris · Bir-Hakeim

**DİĞER** · Hat 2 (köprü menüsü) · risk **DÜŞÜK**

- **Kod:** core/kopru_paris.py · PROMPT, build_scene
- **Setting:** “Setting: Paris, cars stranded in the floodwater.”
- **Açılış:** “The Seine is already over its banks, brown floodwater foaming against the stone piers of the Bir-Hakeim bridge and pouring across the riverside road below the camera. A tour boat torn loose drifts toward the bridge, a metro train stands on the upper viaduct, and eight people run along the flooded quay toward the camera, away from the river, nobody standing still, nobody on the bridge.”
- **Fiiller:** is already over, foaming, pouring, drifts, stands, run. **İşaretli kelime:** **still** ("nobody standing still", olumsuz: sorun değil)
- **İlk kare insan:** Sekiz kişi kameraya koşuyor, duran yok
- **Durum/çarpma:** DURUM: "already over its banks"
- **Hikâye:** kod. **Temas kapısı:** VAR, ama İSTİSNA: `CONTACT_ISTISNA_MOD` yalnız bu mod
- **Risk nedeni:** 29 Ara: geçme %20,7. Tekne "drifts", tren "stands": yavaş öğeler

### 14. 🌉 Nehir taşkını ve köprü

**DİĞER** · Yeni · risk **ORTA**

- **Kod:** core/yeni_kategoriler.py · MODES["nehir_kopru"], build_scene
- **Setting:** “Setting: riverside Pisa with a stone arch bridge over the Arno.”
- **Açılış:** “The swollen brown river already reaches the bridge deck, and a towering surge rolls in from the left and crashes over the bridge, where only cars and a bus are crossing, no pedestrians. Brown water already pours over the riverside wall onto the street right below the camera, and a dozen people sprint along that street toward the camera.”
- **Fiiller:** already reaches, rolls in, crashes over, pours, sprint. **İşaretli kelime:** yok
- **İlk kare insan:** On iki kişi (a dozen) kameraya koşuyor
- **Durum/çarpma:** Karışık: nehir DURUM, dalga ÇARPMA ("rolls in")
- **Hikâye:** kod. **Temas kapısı:** VAR, ama İSTİSNA: `CONTACT_ISTISNA_22ARA`
- **Risk nedeni:** 25 Ara Köln bu metinle: dalga 1-7 sn büyüyerek geliyor

### 15. 🪨 Falez çöküşü

**DİĞER** · Yeni · risk **YÜKSEK**

- **Kod:** core/yeni_kategoriler.py · MODES["falez"], build_scene
- **Setting:** “Setting: a sea cliff at the edge of San Francisco Bay with tour boats and sailboats, beside the Golden Gate Bridge.”
- **Açılış:** “In the very first frame a huge slab of the cliff is already breaking away and falling toward the water. Five different boats spread across the water — a tour boat, a ferry, sailboats and a motorboat — with about eight people on each deck.”
- **Fiiller:** is already breaking away, falling, spread. **İşaretli kelime:** yok
- **İlk kare insan:** Koşan yok: teknelerde duran yolcular (güvertede ~8'er kişi)
- **Durum/çarpma:** DURUM: "already breaking away"
- **Hikâye:** kod. **Temas kapısı:** VAR, ama İSTİSNA: `CONTACT_ISTISNA_22ARA`
- **Risk nedeni:** 22 Ara Twelve Apostles neredeyse aynı cümleyle: ilk 1,5 sn sakin. Kamera karşı falezde, uzak

### 16. 🌍 Cadde yarılır

**DİĞER** · Yer yarılması · risk **DÜŞÜK**

- **Kod:** core/yy_v9.py · build_scene
- **Setting:** “Setting: an avenue in Lisbon, lined with tiled facades and tram tracks beside the 25 de Abril Bridge.”
- **Açılış:** “In the very first frame the avenue is already split by a long fissure running down the middle of the street, asphalt slabs tilting, a car already tipping nose-first into the crack, stopped traffic and drivers fleeing, six people sprinting toward the camera.”
- **Fiiller:** is already split, tilting, already tipping, fleeing, sprinting. **İşaretli kelime:** yok
- **İlk kare insan:** Altı kişi kameraya koşuyor, sürücüler kaçıyor
- **Durum/çarpma:** DURUM: "already split"
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Risk nedeni:** Yalnız metne göre; bu açılışla video yok. 18 Ara Seattle (geçme %52) ESKİ açılışla üretildi

### 17. 💧 Baraj yıkılır

**DİĞER** · Baraj · risk **ORTA**

- **Kod:** core/baraj_v5.py · build_scene
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “Behind a Los Angeles hillside neighborhood below the Griffith Observatory, a towering concrete dam fills the upper half of the frame; from the very first frame a section of its wall bursts open and a wall of muddy brown floodwater pours out, while six people run down the street below past cars parked along the roadside.”
- **Fiiller:** fills, bursts open, pours out, run. **İşaretli kelime:** yok
- **İlk kare insan:** Altı kişi aşağıda koşuyor
- **Durum/çarpma:** ÇARPMA, ama "from the very first frame"
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Risk nedeni:** Cümle duran barajla başlıyor, olay arkada. 6 Ara: su 1. sn'de, FB'de ilk 4 sn'de ~%45'e düşüş

### 18. 🔥 Mahalle tahliyesi

**DİĞER** · Yangın · risk **DÜŞÜK**

- **Kod:** core/ates_tahliye.py · MODES["mahalle"], build_scene
- **Setting:** “Setting: a Los Angeles hillside suburb, the Griffith Observatory behind.”
- **Açılış:** “From the first frame the houses right across the street are burning as a wall of flames comes out of the forest behind them; a red fire engine stands in front and four firefighters spray the flames with hoses from the ground while twelve residents flee down the street, parents carrying children.”
- **Fiiller:** are burning, comes out of, stands, spray, flee. **İşaretli kelime:** yok
- **İlk kare insan:** On iki sakin kaçıyor, dört itfaiyeci duruyor ve su sıkıyor
- **Durum/çarpma:** DURUM: evler ilk kareden yanıyor ("already" yok)
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Risk nedeni:** Olay karşı kaldırımda ve büyük. Bugünkü açılışla video yok

### 19. 🚁 Helikopter tahliyesi

**DİĞER** · Yangın · risk **DÜŞÜK**

- **Kod:** core/ates_tahliye.py · MODES["heli"], build_scene
- **Setting:** “Setting: a Los Angeles hillside suburb below the Griffith Observatory.”
- **Açılış:** “From the first frame the houses right across the street are burning; a red fire engine stands in front and four firefighters spray them with hoses. A red-and-white helicopter comes in low with a water bucket on a steel cable and empties it onto a burning roof. Six residents run below.”
- **Fiiller:** are burning, stands, spray, comes in low, empties, run. **İşaretli kelime:** yok
- **İlk kare insan:** Altı sakin koşuyor, dört itfaiyeci duruyor
- **Durum/çarpma:** DURUM: evler ilk kareden yanıyor; helikopter sonradan geliyor
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Risk nedeni:** Yangın yakın ve ilk karede. Bugünkü açılışla video yok

### 20. ⭐ Hit kalıbı · 24 Eylül

**DİĞER (hit'ten türetilmiş)** · Şehir Afeti (dev dalga) · risk **YÜKSEK**

- **Kod:** core/hit_prompts.py · dalga24_apply, dalga24_v2_prompt
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “In the very first frame a colossal tidal wave is already crashing over the roofs of the row of seafront shops and houses across the street in the Lisbon riverfront of tiled houses and trams, the 25 de Abril Bridge behind, wide seafront road and pouring into the street. Five people watch from the rooftops across the street while six others run along the street below.”
- **Açılış, S2 düzeni:** “A colossal tidal wave surges in from the sea at the far end of the street in the Lisbon riverfront of tiled houses and trams, the 25 de Abril Bridge behind, wide seafront road and rushes down it toward the camera, between rows of shops and houses on both sides. Five people watch from the rooftops across the street while six others run along the street below.”
- **Fiiller:** S1/S3: is already crashing over, pouring · S2: surges in, rushes down · watch, run. **İşaretli kelime:** **at the far end**
- **İlk kare insan:** Beş kişi çatıda duruyor (watch), altı kişi koşuyor
- **Durum/çarpma:** S1/S3 DURUM · S2 ÇARPMA
- **Hikâye:** kod. **Temas kapısı:** yok (temas kapısı çağrılmıyor; açılış fiili kapısı çalışıyor)
- **Risk nedeni:** S2 düzeni birleşimlerin üçte biri ve dalga caddenin uzak ucunda başlıyor. 24 Kas'ta aynı kurgu: ilk 4-5 sn dalga ufukta. S1/S3 için risk ORTA

### 21. ⭐ Hit kalıbı (ateş hortumu)

**DİĞER (hit'ten türetilmiş)** · Yangın · risk **ORTA**

- **Kod:** core/hit_prompts.py · apply, build_prompt
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a residential area, its wide base engulfing the houses. Three residents run away in the street right below.”
- **Fiiller:** tears out of, engulfing, run away. **İşaretli kelime:** yok
- **İlk kare insan:** 2-3 kişi kaçıyor
- **Durum/çarpma:** ÇARPMA
- **Hikâye:** kod. **Temas kapısı:** yok (hiçbir açılış kapısı yok, yalnız Onay uyarısı)
- **Risk nedeni:** ⭐ Hit kopyası (ateş hortumu) ile aynı huni cümlesi; mesafe yazmıyor. Kişi sayısı az

### 22. ⭐ Hit kalıbı · Yaklaşma (kül bulutu)

**DİĞER (hit'ten türetilmiş)** · Volkan · risk **YÜKSEK**

- **Kod:** core/hit_prompts.py · kul_apply, kul_prompt
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “A broad grey volcano rises above the far end of the street in a village of stone houses with terracotta roofs and erupts violently, a massive explosion column bursting from its summit as a pyroclastic cloud races down its flank into the street, rolling toward the camera. Three people run up the street below, away from the cloud. Ash rains down from the very first frame.”
- **Fiiller:** rises above, erupts, bursting, races down, rolling, run. **İşaretli kelime:** **above the far end**, **rises**
- **İlk kare insan:** 3-4 kişi koşuyor
- **Durum/çarpma:** ÇARPMA: volkan yükseliyor, patlıyor, bulut iniyor
- **Hikâye:** kod. **Temas kapısı:** yok (hiçbir açılış kapısı yok, yalnız Onay uyarısı)
- **Risk nedeni:** "rises above the far end of the street": yavaş ve uzak başlıyor, bulut cümlenin sonunda

### 23. ⭐ Hit kalıbı · Yaklaşma (orman yangını)

**DİĞER (hit'ten türetilmiş)** · Yangın · risk **DÜŞÜK**

- **Kod:** core/hit_prompts.py · orman_apply, orman_prompt
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “From the very first frame a hillside neighborhood of wooden suburban houses is burning: the house right across from the balcony, close and big in frame, is engulfed in flames from ground to roof as a towering wall of flames races down the pine-covered slope behind it. Three people run up the street below, away from the flames.”
- **Fiiller:** is burning, is engulfed, races down, run. **İşaretli kelime:** yok
- **İlk kare insan:** 3-4 kişi koşuyor
- **Durum/çarpma:** DURUM: karşı ev ilk kareden yanıyor
- **Hikâye:** kod. **Temas kapısı:** yok (hiçbir açılış kapısı yok, yalnız Onay uyarısı)
- **Risk nedeni:** Yanan ev yakın ve büyük; kamera alevi takip için dönüyor

### 24. ⭐ Hit kalıbı · Yaklaşma (helikopter)

**DİĞER (hit'ten türetilmiş)** · Yangın · risk **ORTA**

- **Kod:** core/hit_prompts.py · heli_apply, heli_prompt
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “Wildfire is burning through a Canadian lakeside town of log houses below snowy peaks, the houses right below engulfed in flames, embers raining onto the street, while on the distant lake an orange S-64 Skycrane rises off the water, water dripping from the long hose hanging from its belly. Three people run below.”
- **Fiiller:** is burning, engulfed, raining, rises off, dripping, run. **İşaretli kelime:** **distant**, **rises**
- **İlk kare insan:** 3-4 kişi koşuyor
- **Durum/çarpma:** Karışık: yangın DURUM, helikopter uzakta kalkıyor
- **Hikâye:** kod. **Temas kapısı:** yok (hiçbir açılış kapısı yok, yalnız Onay uyarısı)
- **Risk nedeni:** Yakında yangın var, ama asıl kahraman "distant lake" üzerinde "rises"

### 25. ⭐ Hit kalıbı · Yaklaşma (hortum karaya vurur)

**DİĞER (hit'ten türetilmiş)** · Kıyı Hortumu · risk **YÜKSEK**

- **Kod:** core/hit_prompts.py · hortum_apply, hortum_prompt
- **Setting:** “Setting: red wooden boathouses on stilts along a fjord quay, white wooden houses and steep green mountains behind.”
- **Açılış:** “The tornado makes landfall from the sea at a Norwegian fishing harbor of red wooden boathouses and white wooden houses, crosses the seafront road and flips a parked car onto its side, then heads up the street toward the camera. Three people run away from the tornado.”
- **Fiiller:** makes landfall, crosses, flips, heads up, run. **İşaretli kelime:** yok
- **İlk kare insan:** 3 ya da 5 kişi koşuyor
- **Durum/çarpma:** ÇARPMA: denizden geliyor, sonra araba deviriyor
- **Hikâye:** kod. **Temas kapısı:** yok (hiçbir açılış kapısı yok, yalnız Onay uyarısı)
- **Risk nedeni:** Olay denizden başlıyor ve sırayla geliyor; Seattle'daki "hortum suda" sorununun aynı kalıbı

### 26. ⭐ Hit kalıbı · Yaklaşma (hortum cadde)

**DİĞER (hit'ten türetilmiş)** · Kıyı Hortumu · risk **ORTA**

- **Kod:** core/hit_prompts.py · cadde_apply, cadde_prompt
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “A violent tornado sweeps down a palm-lined coastal avenue of a Californian beach town, hurling signs, branches and debris along the road. Five people scramble in a panic, sprinting down the sidewalk to escape its furious path.”
- **Fiiller:** sweeps down, hurling, scramble, sprinting. **İşaretli kelime:** yok
- **İlk kare insan:** 5-6 kişi kaldırımda koşuyor
- **Durum/çarpma:** ÇARPMA (süren hareket)
- **Hikâye:** kod. **Temas kapısı:** yok (hiçbir açılış kapısı yok, yalnız Onay uyarısı)
- **Risk nedeni:** 17 Kas videosunda ilk karede dev huni vardı; metinde yakınlık yazmıyor

### 27. 🌪️ Hortum karaya vurur

**DİĞER** · Kıyı Hortumu · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış A (36/40):** “A violent tornado makes landfall on the waterfront, tearing roofs and signs into the air. Six people run off the waterfront into the side street behind the houses.”
- **Açılış, C (4/40):** “The tornado makes landfall, crosses the seafront road and flips a parked car onto its side.”
- **Fiiller:** makes landfall, tearing. **İşaretli kelime:** yok
- **İlk kare insan:** Altı kişi koşuyor (örnekte)
- **Durum/çarpma:** ÇARPMA
- **Hikâye:** kod (GPT yok). **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** Çatılar ilk cümlede sökülüyor ama hortum karaya yeni çıkıyor

### 28. 🌪️ Hortum marina rıhtımını geçer

**DİĞER** · Kıyı Hortumu · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: a Caribbean marina lined with colorful wooden houses, palm trees and catamarans.”
- **Açılış A (27/40):** “A violent tornado tears in from the sea onto the marina quay, ripping palms off the ground. A crowd of people runs off the quay toward the buildings.”
- **Açılış, B (13/40):** “The tornado reaches the marina and slams the moored yachts into one another.”
- **Fiiller:** tears in, ripping · B: reaches, slams. **İşaretli kelime:** yok
- **İlk kare insan:** "A crowd of people runs" (örnekte)
- **Durum/çarpma:** ÇARPMA
- **Hikâye:** açılış cümlesi, orta ve final kod; yalnız insan cümlesi GPT. **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** 5 Ara: FB'de ilk 3 sn'de ~%55'e sert düşüş; 22 Kas'ta ise ilk karede dev hortum vardı

### 29. 🌪️ Hortum sahil caddesini süpürür

**DİĞER** · Kıyı Hortumu · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış A (30/40):** “A violent tornado sweeps down a palm-lined coastal avenue, hurling signs, branches and debris along the road. Four onlookers dash away from the swirling debris.”
- **Açılış, D (10/40):** “The tornado sweeps down to the intersection and flings the cars there into one another.”
- **Fiiller:** sweeps down, hurling · D: flings. **İşaretli kelime:** yok
- **İlk kare insan:** Dört-altı kişi koşuyor (örnekte)
- **Durum/çarpma:** ÇARPMA (süren hareket)
- **Hikâye:** açılış cümlesi, orta ve final kod; yalnız insan cümlesi GPT. **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** Hareket var, yakınlık yazmıyor

### 30. 🌊 Caddelerde ani sel

**DİĞER** · Şehir Afeti · risk **YÜKSEK**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: a city district with sand-colored flat-roofed buildings, narrow streets, cloth awnings, arched doorways, in driving rain and wind, no readable signs, text or flags.”
- **Açılış A (36/40):** “A waist-high wall of brown muddy floodwater surges into the street. Six people run up the steps of the nearest building.”
- **Açılış, E (4/40):** “A wall of brown floodwater swings around the corner of an intersection and shoves parked cars sideways.”
- **Fiiller:** surges into · E: swings around, shoves. **İşaretli kelime:** yok
- **İlk kare insan:** Dört-altı kişi koşuyor (örnekte)
- **Durum/çarpma:** ÇARPMA: su caddeye giriyor
- **Hikâye:** açılış cümlesi, orta ve final kod; yalnız insan cümlesi GPT. **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** A cümlesi, 23 Ara Hamburg'daki (geçme %35,6-39) ilk cümlenin aynısı

### 31. 🌊 Kıyı şehrinde dev dalga baskını

**DİĞER** · Şehir Afeti · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: a seafront district with sand-colored flat-roofed buildings, narrow streets, cloth awnings, arched doorways, in stormy late-afternoon light, no readable signs, text or flags.”
- **Açılış A (40/40):** “A towering brown tidal wave thick with debris crashes over the waterfront onto the coastal street. Six people race up the steps of the building below the camera as the wave hits.”
- **Fiiller:** crashes over, race up. **İşaretli kelime:** yok
- **İlk kare insan:** Altı kişi merdivene koşuyor
- **Durum/çarpma:** ÇARPMA
- **Hikâye:** kod (GPT yok). **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** Dalga ilk cümlede kıyıyı aşıyor, ama "already" yok ve caddeye yeni geliyor

### 32. 🌧️ Yamaç sokağına çamur seli

**DİĞER** · Heyelan · risk **DÜŞÜK**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: a mountain town of wooden chalets with balconies among tall pine trees, no readable signs, text or flags.”
- **Açılış A (36/40):** “A massive torrent of thick brown mud full of rocks, branches and debris is already bursting down the drenched steep street in pouring rain. Three residents sprint away from the mud.”
- **Açılış, D (4/40):** “Thick brown mud full of rocks, branches and debris pours down the steep street in waves, dragging flower pots and parked motorbikes with it.”
- **Fiiller:** is already bursting down · D: pours down, dragging. **İşaretli kelime:** yok
- **İlk kare insan:** Üç kişi koşuyor (örnekte)
- **Durum/çarpma:** A DURUM · D ÇARPMA
- **Hikâye:** açılış cümlesi, orta ve final kod; yalnız insan cümlesi GPT. **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** 40 denemenin 36'sında "already" cümlesi geliyor

### 33. ⛰️ Yamaç çökmesi yola iner

**DİĞER** · Heyelan · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: a mountain road through a small village with a bus stop and parked motorbikes, no readable signs, text or flags.”
- **Açılış A (39/40):** “The saturated slope collapses and a fast torrent of thick brown mud full of rocks, branches and debris surges across the road. Three drivers sprint for the far side of the road.”
- **Açılış, B (1/40):** “A mass of thick brown mud full of rocks, branches and debris breaks off the slope and buries the road, cutting off a pickup truck.”
- **Fiiller:** collapses, surges across · B: breaks off, buries. **İşaretli kelime:** **the far side** (insanların koştuğu yön, olay değil: sorun değil)
- **İlk kare insan:** Üç sürücü koşuyor (örnekte)
- **Durum/çarpma:** ÇARPMA: yamaç çöküyor
- **Hikâye:** açılış cümlesi, orta ve final kod; yalnız insan cümlesi GPT. **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** Çöküş anı yazılı; model önce sağlam yamacı gösterebilir

### 34. 🏘️ Köy yamacından çamur akıntısı

**DİĞER** · Heyelan · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: a hill village of stone farmhouses and barns around a narrow square, no readable signs, text or flags.”
- **Açılış A (37/40):** “A massive torrent of thick brown mud full of rocks, branches and debris bursts through the drenched hillside village. Three villagers run down the lane away from the mud.”
- **Açılış, B (3/40):** “The terraced hillside fields above the village turn to thick brown mud full of rocks, branches and debris and slide into the top row of houses.”
- **Fiiller:** bursts through · B: turn to, slide into. **İşaretli kelime:** yok
- **İlk kare insan:** Üç köylü koşuyor
- **Durum/çarpma:** ÇARPMA
- **Hikâye:** kod (GPT yok). **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** Heyelan Hit kopyası ile aynı kalıp (Positano: ilk ~1 sn sakin)

### 35. 🔥 Orman yangını mahalleye ulaşır

**DİĞER** · Yangın · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: a hillside neighborhood of stucco houses with red tile roofs above dry brush slopes, no readable signs, text or flags.”
- **Açılış A (36/40):** “A towering wall of flames sweeps down the forested slope and slams into the edge of the neighborhood, igniting roofs and trees. Three people run up the steps of the nearest house.”
- **Açılış, B (4/40):** “The wall of flames crests the ridge and slams into the first garden fences and trees of the neighborhood.”
- **Fiiller:** sweeps down, slams into, igniting · B: crests, slams. **İşaretli kelime:** yok
- **İlk kare insan:** Üç kişi merdivene koşuyor
- **Durum/çarpma:** ÇARPMA
- **Hikâye:** kod (GPT yok). **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** Orman Hit kopyası ile aynı ilk cümle

### 36. 🔥 Ateş hortumu

**DİĞER** · Yangın · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış:** “A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a residential area, its wide base engulfing the houses. Three residents run away in the street right below.”
- **Fiiller:** tears out of / tears from / tears down, engulfing. **İşaretli kelime:** yok
- **İlk kare insan:** İki-üç kişi kaçıyor
- **Durum/çarpma:** ÇARPMA
- **Hikâye:** kod (GPT yok). **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** Huni ilk cümlede, mesafe yazmıyor

### 37. 🔥 Yangın söndürme helikopteri

**DİĞER** · Yangın · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış A (24/40):** “A firefighting helicopter swoops over a hillside neighborhood and its bucket releases its whole load at once in a wide falling sheet onto the wall of flames racing toward the houses. Five people sprint across the gardens toward the houses below the camera.”
- **Açılış, D (16/40):** “The flames reach the back gardens as a firefighting helicopter passes just above the rooftops with its water bucket.”
- **Fiiller:** swoops, releases, racing · D: reach, passes. **İşaretli kelime:** yok
- **İlk kare insan:** Beş kişi koşuyor
- **Durum/çarpma:** ÇARPMA (süren hareket)
- **Hikâye:** kod (GPT yok). **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** Su ilk cümlede dökülüyor; alevler evlere henüz ulaşmamış

### 38. 🌋 Kül bulutu köyü sarıyor

**DİĞER** · Volkan · risk **YÜKSEK**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış E (23/40):** “The whole volcano looms directly behind the town, its summit crater erupting a towering column of black ash, and part of the column collapses into a churning gray ash cloud that pours down the slope toward the first houses. Six people sprint into the open doorway of the house right below.”
- **Açılış, A (17/40):** “A pyroclastic cloud races down the volcano’s flank and slams into the street.”
- **Fiiller:** A: races down, slams into · E: looms, erupting, collapses, pours down. **İşaretli kelime:** yok
- **İlk kare insan:** Beş-altı kişi koşuyor
- **Durum/çarpma:** ÇARPMA
- **Hikâye:** kod (GPT yok). **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** 40 denemenin 23'ünde E geliyor: volkan "looms" ile duruyor, bulut evlere doğru yeni iniyor

### 39. 🌋 Volkan bombaları çatıları deliyor

**DİĞER** · Volkan · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** ayrı Setting satırı yok; yer bilgisi açılış ya da kamera cümlesinde
- **Açılış A (34/40):** “Glowing volcanic bombs streak down from the erupting volcano and slam into the street, punching through roofs and igniting cars. Three people sprint down the street toward the corner shop and run inside.”
- **Açılış, C (6/40):** “Glowing rocks slam into the street one after another, throwing sparks and smoke off the asphalt.”
- **Fiiller:** streak down, slam into, punching, igniting. **İşaretli kelime:** yok
- **İlk kare insan:** Üç-altı kişi koşuyor
- **Durum/çarpma:** ÇARPMA (sürekli)
- **Hikâye:** kod (GPT yok). **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** Kayalar gökten düşerek başlıyor

### 40. 🏔️ Çığ köyü yutuyor

**DİĞER** · Çığ · risk **DÜŞÜK**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: steep forested slopes, tall narrow wooden houses with heavy roofs, heavy overcast sky.”
- **Açılış A (36/40):** “A powder avalanche is already roaring down the steep slope into the first chalets of a village, a wall of snow bursting over their roofs and through the street. Six residents run from it just below.”
- **Açılış, B (4/40):** “The avalanche breaks loose and slams into the highest barn of the village in the first second.”
- **Fiiller:** is already roaring down, bursting · B: breaks loose, slams. **İşaretli kelime:** yok
- **İlk kare insan:** Altı kişi koşuyor (örnekte)
- **Durum/çarpma:** A DURUM · B ÇARPMA
- **Hikâye:** açılış cümlesi, orta ve final kod; yalnız insan cümlesi GPT. **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** 40 denemenin 36'sında "already"; yalnız metne göre

### 41. ⛷️ Çığ kayak merkezine iniyor

**DİĞER** · Çığ · risk **DÜŞÜK**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: steep forested slopes, tall narrow wooden houses with heavy roofs, heavy overcast sky.”
- **Açılış A (35/40):** “An avalanche is already roaring down the ski slope into a mountain lodge, snow bursting over its terrace and walls. Six guests run from it just below.”
- **Açılış, B (5/40):** “The avalanche breaks off the top of the piste and roars down beneath the chairlift line into the resort.”
- **Fiiller:** is already roaring down, bursting · B: breaks off, roars down. **İşaretli kelime:** yok
- **İlk kare insan:** Altı misafir koşuyor (örnekte)
- **Durum/çarpma:** A DURUM · B ÇARPMA
- **Hikâye:** açılış cümlesi, orta ve final kod; yalnız insan cümlesi GPT. **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** 40 denemenin 35'inde "already"; yalnız metne göre

### 42. 🌲 Çığ ormandan vadiye iniyor

**DİĞER** · Çığ · risk **DÜŞÜK**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: steep forested slopes, tall narrow wooden houses with heavy roofs, heavy overcast sky.”
- **Açılış A (35/40):** “An avalanche is already roaring down through a pine forest into the cabins at its edge, a white cloud rolling over their roofs. Six residents run from it just below.”
- **Açılış, B (5/40):** “The avalanche bursts out of the forest snapping trees and reaches the fence of the first house.”
- **Fiiller:** is already roaring down, rolling · B: bursts out, reaches. **İşaretli kelime:** yok
- **İlk kare insan:** Altı kişi koşuyor (örnekte)
- **Durum/çarpma:** A DURUM · B ÇARPMA
- **Hikâye:** açılış cümlesi, orta ve final kod; yalnız insan cümlesi GPT. **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** 40 denemenin 35'inde "already"; yalnız metne göre

### 43. 🏢 Apartman bloğu çöküyor

**DİĞER** · Deprem · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: a dense hillside neighbourhood of apartment blocks, wide avenue, heavy grey overcast sky.”
- **Açılış A (33/40):** “The ground is already shaking violently and a six-storey apartment block across the street collapses floor by floor, a huge dust cloud bursting out of it. Six neighbours dash away just below.”
- **Açılış, B (7/40):** “The residential apartment block topples forward from its front facade into the street.”
- **Fiiller:** is already shaking, collapses, bursting · B: topples. **İşaretli kelime:** yok
- **İlk kare insan:** Dört-altı kişi koşuyor (örnekte)
- **Durum/çarpma:** A: sarsıntı DURUM, çöküş ÇARPMA · B ÇARPMA
- **Hikâye:** açılış cümlesi, orta ve final kod; yalnız insan cümlesi GPT. **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** "already" sarsıntıya ait, bina çöküşü ilk karede başlamış yazılmıyor

### 44. ☄️ Denize dev meteor düşer

**DİĞER** · Meteor · risk **ORTA**

- **Kod:** core/creative_pipeline.py · _build_structured_scene (metin: event_structure / opening_axis)
- **Setting:** “Setting: modern glass houses stepped down a green hillside, overcast grey sky.”
- **Açılış:** “A blazing meteor tears across the sky trailing fire and smoke and slams into the sea just off the coast, erupting in a blinding flash and a towering column of water and steam. Six residents run on the coastal road right below.”
- **Fiiller:** tears across, slams into, erupting. **İşaretli kelime:** yok
- **İlk kare insan:** Altı kişi koşuyor (örnekte)
- **Durum/çarpma:** ÇARPMA: önce gökte, sonra denizde
- **Hikâye:** açılış cümlesi, orta ve final kod; yalnız insan cümlesi GPT. **Temas kapısı:** yok (normal olaylarda hiçbir açılış kapısı yok)
- **Risk nedeni:** Meteor hareketi baştan var ama "already" yok; Sydney metni bunun düzeltilmiş hâli
