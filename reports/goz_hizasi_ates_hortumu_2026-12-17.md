# Göz hizası kameralar + ateş hortumu şehir kenarı + falez + kopya raporu (17 Ara 2026 gece)

Gerçek Kie / GPT çağrısı yapılmadı. Testler mock. Notion yalnız okundu (son üretim tarihleri için). Başlamadan önce bot boştaydı: son üretim 16 Ara 23:20 UTC'de bitmişti, devam eden iş yoktu.

## Özet

- **Göz hizası kameralar**: 13 aktif moda 1-3 göz hizası kamera eklendi (G1-G5, metinler talimattan birebir + ortak cümle). Yüksek kameraların hepsi aynen duruyor. 4 modda göz hizası yok, falezde tek kamera; gerekçeleri aşağıdaki tabloda.
- **Telegram kamera menüsü** iki grup: "⬆️ Yüksek ▾" ve "👁 Göz hizası ▾" başlık satırları, altında kameralar. Başlık düğmesine basınca bir şey olmaz. Tek gruplu modlarda (Hat 2 dolu: hepsi göz hizası) başlık satırı çıkmaz. 🎲 Rastgele iki gruptan da seçer. Seçili kamera re-roll'da korunur.
- **🔥 Ateş hortumu (Hat 1, adı aynı)** şehir kenarına taşındı. Mekân ekseni S1-S3 (son 2 tekrar etmez), Los Angeles / Atina / Lizbon, orta M1-M3, final F1-F2. Huni cümleleri hit ile birebir. 378 birleşimin hepsi sığıyor.
- **🪨 Falez**: hikâye artık coğrafyaya göre. Deniz coğrafyalarında (San Francisco, Rio) "sea cliff above the ocean" ve "plunges into the ocean"; göl coğrafyasında (pasif Arizona) eski metin.
- **Kontroller**: değişen modların ilk cümlesinde build-up fiili yok. Tüm aktif modların tüm birleşimleri 230 kelime / 1400 karakter içinde. Simge kuralı ve ✋ Onay kapısı aynen.
- **Testler**: 2329 test yeşil, 4 grupta koşuldu .

## 1) Göz hizası kameralar

Nasıl çalışıyor: göz hizası kamera seçilince modun yüksek kamera cümlesinin tamamı ("Handheld footage ... high vantage ... railing ...; no zoom, no cuts") şu iki cümleyle değişir:

- havuz cümlesi, örnek G2: "Filmed from inside a shop, through its front window, at chest height, looking across the sidewalk to the street."
- ortak cümle: "Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts."

Modun kamera cümlesinde olup kamerayla ilgisi olmayan kısıtlar ayrı cümle olarak kalır (ör. kül bulutu: "The erupting volcano stays visible in the upper third of the frame."). Hikâyede yüksek kameraya bağlı konumlar uyarlanır (ör. volkan bombası "right below the terrace" → "right in front of the camera"). Göz hizası cümlesi yüksek kamera cümlesinden kısa olduğu için hiçbir modda sığma sorunu çıkmadı.

Kamera tehlikenin tam içinde kalmasın diye kural: suyun, çamurun ya da kül bulutunun sokağı doldurduğu modlarda yalnız camın arkasındaki konumlar (G1 benzinlik, G2 dükkân).

| mod | eklenen göz hizası kameralar | eklenmeyenler ve sebebi |
|---|---|---|
| 🔥 Ateş hortumu (Hat 1) | G1 benzinlik, G2 dükkân, G4 araba içi | G3, G5: talimatta yok |
| 🔥 Orman yangını (Hat 1) | G3 otobüs durağı, G4 araba içi, G5 bina girişi | G1: yangının yanında benzinlik (Seedance patlama çizer); G2: tepe mahallesinde dükkân vitrini zorlama |
| 🌋 Kül bulutu (Hat 1) | G1 benzinlik, G2 dükkân | G3, G4, G5: açık durak, sokaktaki araba ve açık kapı bulutun tam içinde |
| 🌊 Ani sel (Hat 1) | G1 benzinlik, G2 dükkân | G3: durak suyun içinde; G4: sel arabaları kaldırıyor; G5: açık kapıdan su giriyor (ikinci dalga birinci kat boyu) |
| 🌪️ Hortum (Hat 1) | G2 dükkân, G5 bina girişi | G1: rıhtımda benzinlik zorlama; G3: cam durak hortumun yolunda; G4: araba rıhtım yolunda |
| 🌪️ Cadde hortumu (Hat 1) | G2 dükkân, G5 bina girişi | G1: palmiyeli sahil caddesinde benzinlik zorlama; G3: durak hortumun geçtiği kaldırımda; G4: hortum minibüsü kaldırıyor, park etmiş araba aynı yolda |
| 🟤 Heyelan (Hat 1) | G1 benzinlik, G2 dükkân | G3: durak çamurun içinde; G4: çamur kamyoneti süpürüyor; G5: açık kapı çamur akan caddede |
| 🌋 Volkan bombası (Hat 1) | G2 dükkân, G5 bina girişi (saçak altı) | G1: yanan taşlar arasında benzinlik; G3: cam durak taş yağmurunun altında; G4: taşlar arabaları tutuşturuyor |
| 🌊 Dev dalga (Hat 1) | **yok** | dalga karşı çatıları aşıp sokağı dolduruyor ve kameranın binasının zemin kat vitrinlerini söküyor; göz hizasındaki her konum suyun tam içinde |
| ☄️ Meteor (Hat 1) | **yok** | dev dalga sahil yolunu ve arabaları süpürüyor, promenadı sel basıyor; sokak seviyesi suyun içinde |
| 🌉 Köprü (🆕) | G1 benzinlik, G2 dükkân | G3: durak suyun taştığı caddede; G4: araba suyun içinde; G5: açık kapı suyun yolunda |
| 🪨 Falez (🆕) | G4 araba içi (yalnız bir) | G1, G2, G3, G5 "sokağa" bakıyor, falez ve tekneler kadraja girmez. Kıyı yolunda park etmiş araba körfezi görür |
| 🌍 Yer yarılması | G1 benzinlik, G2 dükkân, G4 araba içi | G3: cam durak yarığın kenarındaki kaldırımda; G5: üç kamera yeterli |
| 💧 Baraj | **yok** | taşkın evleri ve arabaları süpürüyor; kasabada her göz hizası konumu selin yolunda |
| 🔥 Mahalle tahliyesi | G4 araba içi, G5 bina girişi | G1: banliyöde benzinlik yok, yangın yanında patlama riski; G2: banliyöde dükkân yok; G3: durak zorlama |
| 🚁 Helikopter tahliyesi | G4 araba içi, G5 bina girişi | G1: aynı + 110 birleşimin 15'i 230'a sığmıyor; G2, G3: aynı |
| 🌊 Dev dalga 24 Eylül | **yok** | aynı gerekçe (final kameranın altındaki cepheyi yıkıyor) |
| 🧊 Hat 2 dolu | ekleme yok | üç kamerası zaten göz hizası (arka kapı, dükkân saçağı, araba içi; 16 Ara 5). Menüde hepsi 👁 grubunda |

Hikâye uyarlamaları (yalnız göz hizası kamerada):
- Orman: "the house right below the balcony" → "the house right across the street"
- Volkan bombası: "right below the terrace" → "right in front of the camera"
- Köprü: "Six people sprint at full speed right below the camera away from the river" → "... along the street away from the river"
- Helikopter: "Six residents run below." → "Six residents run along the street."

Menü olan modlar: Hat 1 (10 mod), köprü, falez, yer yarılması, Hat 2. Baraj, ateş tahliye ve dalga 24 Eylül'de kamera menüsü hiç yoktu; orada göz hizası kameralar yalnız 🎲 ile gelir (menü eklemedim, istersen ekleriz).

Sabit kod notu: eski "alçak açı yok" kuralı (kamera_simge.CAMERA_BAD_RX, "eye level", "inside a shop") onaylı göz hizası cümleleri için istisna oldu. Takip/çevirme yasağı onlarda da geçerli.

## 2) 🔥 Ateş hortumu · şehir kenarı

- Huni cümleleri hit ile birebir: "A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into ...", "its wide base engulfing the houses.", "A rotating funnel of flame with orbiting debris, never a straight plume or explosion.", "The fire tornado is a visibly rotating funnel of bright flame, never a smoke column."
- İlk cümle talimattaki gibi: "In the very first frame the fire tornado is already moving down the boulevard / square / intersection toward the camera, its base tearing through parked cars and shop awnings."
- Mekân ekseni: S1 geniş bulvar, S2 kafeli meydan + arkada yanan tepeler, S3 trafik ışıklı kavşak + benzinlik. Son 2 üretimde tekrar etmez.
- Coğrafya: A21 Los Angeles · Griffith Observatory, A22 Atina · Akropolis, A23 Lizbon · 25 de Abril Köprüsü (hepsi "close and large right behind").
- İnsanlar: "Eight people and several cars flee at full speed toward and past the camera."
- Patlama yok: hit cümlesi ("never a straight plume or explosion") + yeni "No mushroom clouds." Hikâyede patlama kelimesi kapısı aynen.
- Kameralar: yüksekler K1/K2/K4/K5 (konumlar aynı, metin şehir kenarına uydu: K1 "on a rooftop terrace above the street") + G1/G2/G4.
- İlk cümle kapısı bu modda artık "hata" seviyesinde (açılış onaylı değişti).
- Eski sürüm silinmedi: A11-A13 tepe mahallesi coğrafyaları ve M_AGAC ortası pasif olarak metinleriyle duruyor.

**Sığma (talimat: sormadan kısalt).** İlk ölçüm 250-267 kelimeydi. Yalnız orta/final kısaltmak yetmedi, şu tekrarları da çıkardım (huni cümlelerine, ilk kare cümlesine, insan cümlesine ve simgeye dokunmadım):
- Orta ve finaller kısa yazıldı (aşağıda).
- Yer metinleri: S1'deki "dükkânlar ve park etmiş arabalar" ilk kare cümlesinde ("parked cars and shop awnings") zaten var; "sonda yanan çam ormanı" huni cümlesindeki "tears out of a burning forest" ile aynı. Bu yüzden S1 kısa: "a wide boulevard at the edge of {şehir}".
- Kamera cümlesindeki "people and cars fleeing below" ve stil ekindeki "people run at full speed", talimattaki insan cümlesiyle aynı şeyi söylüyor; ikisi çıktı (16 Ara köprüde aynı yöntem).
- Simge ifadesi "with its white domes" çıktı, "close and large right behind" kaldı.
- Göz hizasında "no person or face close to the camera" yok: insanlar talimat gereği kameranın yanından geçiyor (Hat 2 göz hizasıyla aynı karar). Göz hizasında "The tornado's top is never cut off." kalıyor.

Sonuç: 3 coğrafya × 3 sahne × 6 orta/final × 7 kamera = **378 birleşimin hepsi sığıyor**, en uzun 230 kelime / 1373 karakter.

Orta (4-9 sn): M1 "The funnel hurls a parked car through the air." · M2 "The funnel rips a shop's awning and roof off, raining burning debris." · M3 "A burning power pole falls in front of the fleeing people."
Final (9-15 sn): F1 "The funnel comes very close, burning debris flying past the camera." · F2 "The funnel flips a city bus and drags it."

Not: "devirir" için "tips over" kullanılamadı (Hat 1 yasak fiil listesinde "tips"), "flips" kullanıldı.

### Örnek 1 · A21 Los Angeles · S1 bulvar · K1 yüksek (218 kelime / 1285 karakter)

```
0-4s: In the very first frame the fire tornado is already moving down the boulevard toward the camera, its base tearing through parked cars and shop awnings. A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a wide boulevard at the edge of Los Angeles, the Griffith Observatory close and large right behind, its wide base engulfing the houses. Eight people and several cars flee at full speed toward and past the camera. 4-9s: The funnel hurls a parked car through the air. 9-15s: The funnel flips a city bus and drags it. Handheld footage filmed on a rooftop terrace above the street, high vantage, the tornado filling half the frame, top never cut off; slight hand shake, the camera stays fixed, an empty foreground; one continuous shot, no zoom, no cuts, no person or face close to the camera. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves in real time, never in slow motion. No readable signs, text or flags. The fire tornado is a visibly rotating funnel of bright flame, never a smoke column. No mushroom clouds. The Griffith Observatory stays clearly recognizable and untouched.
```

### Örnek 2 · A22 Atina · S2 meydan · G1 benzinlik (221 kelime / 1313 karakter)

```
0-4s: In the very first frame the fire tornado is already moving down the square toward the camera, its base tearing through parked cars and shop awnings. A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a café-lined square at the edge of Athens, burning hills beyond, the Acropolis close and large right behind, its wide base engulfing the houses. Eight people and several cars flee at full speed toward and past the camera. 4-9s: The funnel rips a shop's awning and roof off, raining burning debris. 9-15s: The funnel comes very close, burning debris flying past the camera. Filmed from inside a gas station convenience store, through its front glass, at chest height, looking out past the pumps to the road. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. The tornado's top is never cut off. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves in real time, never in slow motion. No readable signs, text or flags. The fire tornado is a visibly rotating funnel of bright flame, never a smoke column. No mushroom clouds. The Acropolis stays clearly recognizable and untouched.
```

### Örnek 3 · A23 Lizbon · S3 kavşak · G4 araba içi (219 kelime / 1286 karakter)

```
0-4s: In the very first frame the fire tornado is already moving down the intersection toward the camera, its base tearing through parked cars and shop awnings. A colossal spinning fire tornado, a twisting funnel several times taller than the houses and trees, tears out of a burning forest into a traffic-light intersection with a gas station at the edge of Lisbon, the 25 de Abril Bridge close and large right behind, its wide base engulfing the houses. Eight people and several cars flee at full speed toward and past the camera. 4-9s: A burning power pole falls in front of the fleeing people. 9-15s: The funnel comes very close, burning debris flying past the camera. Filmed from the driver's seat of a parked car, through its windshield, at chest height. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. The tornado's top is never cut off. Civilians in everyday clothes, no hazmat suits, never CGI. A rotating funnel of flame with orbiting debris, never a straight plume or explosion. Everything moves in real time, never in slow motion. No readable signs, text or flags. The fire tornado is a visibly rotating funnel of bright flame, never a smoke column. No mushroom clouds. The 25 de Abril Bridge stays clearly recognizable and untouched.
```

## 3) 🪨 Falez

- Coğrafyalara su türü eklendi: San Francisco (G5) ve Rio (G7) deniz, pasif Arizona (G1) göl.
- Deniz coğrafyasında: açılış "a huge slab of the sea cliff above the ocean cracks loose", orta M1 "The slab plunges into the ocean". Diğer dalga ve tekne cümlelerinde gölü söyleyen ifade yoktu ("the water", "the small beach"), aynen kaldı.
- Onay ekranı, sade hikâye ve caption girdisi de aynı metni kullanıyor. Testte: deniz coğrafyasında hiçbir birleşimde "lake" geçmiyor.
- Notion'daki Olay etiketi ("Canyon wall collapses into a lake below tour boats") değişmedi: eksen geçmişi bu etikete bağlı.

## 4) Kopya raporu (yalnız rapor, değişiklik yok)

Ölçüm: her modun sığan bütün birleşimlerinde hikâye kısmı (stil ekinden önceki 0-15 sn metni). "Ortak hikâye" = bütün birleşimlerde kelimesi kelimesine aynı kalan cümlelerin hikâyedeki payı. Kamera hariç değişen eksenler modun kendi tanımından.

| mod | farklı hikâye | coğrafya (yer tarifi) | kamera dışında değişen eksenler | ortak hikâye payı |
|---|---|---|---|---|
| ☄️ Meteor (Hat 1) | 1 | 4 | yalnız coğrafya (Setting stil ekinde) | %100 |
| 🌊 Ani sel (Hat 1) | 3 | 7 | coğrafya, final (3) | %77 |
| 🔥 Orman yangını (Hat 1) | 3 | 3 | coğrafya (kamera cümlesinde), final (2) | %71 |
| 🌪️ Hortum (Hat 1) | 2 | 4 | coğrafya, orta (2) | %71 |
| 🌋 Kül bulutu (Hat 1) | 3 | 3 | coğrafya | %67 |
| 🌉 Köprü | 6 | 4 | orta (3), ışık (2), coğrafya | %64 |
| 🧊 Hat 2 dolu | 24 | 4 | orta, final, coğrafya | %61 |
| 🪨 Falez | 4 | 2 | orta (2), final (2), ışık (2), coğrafya | %59 |
| 💧 Baraj | 18 | **1** | orta, final, ışık | %56 |
| 🔥 Mahalle tahliyesi | 8 | 3 | orta, final, ışık, coğrafya | %56 |
| 🚁 Helikopter tahliyesi | 8 | 3 | orta, final, ışık, coğrafya | %51 |
| 🌊 Dev dalga (Hat 1) | 10 | 5 | coğrafya, final | %44 |
| 🌊 Dev dalga 24 Eylül | 72 | 4 | açılış, orta, final, ışık, coğrafya | %41 |
| 🌪️ Cadde hortumu (Hat 1) | 6 | 3 | coğrafya, final | %40 |
| 🌋 Volkan bombası (Hat 1) | 9 | 3 | coğrafya, final | %32 |
| 🌍 Yer yarılması | 372 | 5 | düzen (sokak/meydan/kavşak), orta (3-4), final (4), ışık, coğrafya | %14 |
| 🔥 Ateş hortumu (Hat 1, yeni) | 54 | 3 × 3 sahne | sahne, orta (3), final (2), coğrafya | %13 |
| 🟤 Heyelan (Hat 1) | 8 | 2 | final, araç, coğrafya | %0 (coğrafya cümlelerin içinde) |

Tüm coğrafyalarda ortak kalan sahne cümleleri (en çok tekrar edenler):
- **Meteor**: hikâyenin tamamı ("a blazing meteor strikes the sea just off the coast", "Four people run off right below", "A giant wave slams onto the shore ...", "The falling water column crashes onto the promenade ..."). Kamera dışında yalnız Setting değişiyor.
- **Ani sel**: "A waist-high wall of brown muddy floodwater surges into the street", "Five people immediately flee", "The green delivery van is lifted, spins around ...", "A second surge, first-floor high, slams in".
- **Orman**: "A towering wall of flames sweeps down the forested slope ...", "Five people run desperately ...", "The white van accelerates, executing a sharp U-turn ...".
- **Hortum**: "The tornado makes landfall and crosses the seafront road ...", "Five people run away from the tornado", "It tears the roof from a nearby waterfront building ...".
- **Kül bulutu**: "Four villagers, caught in the chaos ...", "The deadly cloud crashes through, snapping street trees ...", "The cloud's fury intensifies, slamming into a house ...".
- **Baraj**: tek coğrafya (Los Angeles), "Behind a Los Angeles hillside neighborhood ... a towering concrete dam" ve "six people run down the street below" her üretimde.
- **Mahalle / helikopter**: "From the first frame the houses right across the street are burning ...", "a red fire engine stands in front and four firefighters spray ...". "hillside" her prompt'ta (411/411 ve 174/174).
- **Dev dalga + 24 Eylül**: "Five people watch from the rooftops across the street while six others run along the street below", "The wave sweeps parked cars into the storefronts; vehicles smash like toys ...".
- Sahne kalıbı sayımı: "hillside neighborhood" baraj 72/72, heyelan 24/48; "rooftop terrace" yer yarılması 792/2904, dalga 24 Eylül 96/284; "balcony" dalga 24 Eylül 144/284. Ateş hortumunda artık "hillside neighborhood", "six neighbors" ve "wooden garage" hiç geçmiyor.

**En çok kopya riski taşıyan 5 mod:**
1. ☄️ Meteor: tek hikâye, %100 ortak; yalnız Setting ve kamera değişiyor.
2. 🌊 Ani sel (Hat 1): 3 hikâye, %77 ortak (açılış, insanlar, orta sabit; yalnız final değişiyor).
3. 🔥 Orman yangını (Hat 1): 3 hikâye, %71 ortak (açılış, insanlar, orta sabit).
4. 🌪️ Hortum (Hat 1): 2 hikâye, %71 ortak (açılış, insanlar, final sabit).
5. 🌋 Kül bulutu (Hat 1): 3 hikâye, %67 ortak (insanlar, orta, final sabit; yalnız coğrafya).

Ayrıca dikkat: 💧 Baraj tek coğrafyada (Los Angeles), hikâye değişse de yer hep aynı.

## 5) Kullanılmayan kategoriler (yalnız rapor, dokunulmadı)

Kaynak: Notion üretim tablosu, 1 Eylül'den bugüne 420 kayıt. "Son üretim" = iptal olmayan son kayıt (menüdeki o düğmenin hattı). Bugün 17 Ara; 30 gün sınırı 17 Kas.

| menüdeki düğme | son üretim | not |
|---|---|---|
| ❄️ Çığ köyü yutuyor | 14 Eki | |
| ❄️ Çığ kayak merkezine iniyor | 14 Eki | |
| ❄️ Çığ ormandan vadiye iniyor | 14 Eki | 1 kayıt |
| 🏚️ Deprem · Apartman bloğu çöküyor | 4 Kas | |
| ⛰️ Yamaç çökmesi yola iner | 4 Eki | 5 Ara kaydı iptal |
| 🌧️ Yamaç sokağına çamur seli | 31 Eki | |
| 🌋 Volkan bombaları (normal hat) | 31 Eki | Hat 1 volkan bombası 16 Ara'da üretildi |
| 🔥 Yangın söndürme helikopteri (normal hat) | 31 Eki | 🚁 tahliye modu 5 Ara |
| 🌪️ Hortum karaya vurur (normal hat) | 31 Eki | ⭐ hortum Hit kopyası (eski) 2 Ara |
| 🌪️ Hortum sahil caddesini süpürür (normal hat) | 9 Eki | Yaklaşma modu 15 Kas |
| 🌊 Caddelerde ani sel (normal hat) | 4 Kas | eski sel Hit kopyası 5 Ara |
| 🌊 Kıyı şehrinde dev dalga (normal hat) | 11 Kas | dalga 24 Eylül 28 Kas, Hat 1 dalga 16 Ara |
| 🏘️ Köy yamacından çamur akıntısı (normal hat) | 10 Kas | Hat 1 heyelan 11 Ara |
| 🔥 Orman yangını mahalleye ulaşır (normal hat) | 10 Kas | Hat 1 orman 10 Ara |
| 🔥 Ateş hortumu (normal hat) | 12 Kas | 5 Ara kaydı iptal; Hat 1 ateş hortumu 16 Ara |
| 🌋 Kül bulutu (normal hat) | 4 Kas | eski kül Hit kopyası 3 Ara |
| ☄️ Denize dev meteor düşer (normal hat) | 4 Kas | |
| ⭐ Hit kopyası (hortum) · Hat 1 | hiç | Hat 1 sürümüyle kayıt yok |
| ⭐ Hit kopyası (hortum cadde) · Hat 1 | hiç | |
| ⭐ Hit kopyası (ani sel) · Hat 1 | hiç | |
| ⭐ Hit kopyası (kül bulutu) · Hat 1 | hiç | |
| ⭐ Hit kopyası (meteor) · Hat 1 | hiç | 17 Ara'da eklendi |

Son 30 günde üretilenler (karşılaştırma için): marina rıhtımı 5 Ara, yer yarılması 5 Ara, baraj 5 Ara, mahalle tahliyesi 3 Ara, helikopter tahliyesi 5 Ara, falez 9 Ara, köprü 16 Ara, Hat 2 dolu 16 Ara, Hat 1 ateş hortumu / dev dalga / volkan bombası 16 Ara, Hat 1 heyelan 11 Ara, Hat 1 orman 10 Ara.

## 10) 🌍 Yer yarılması (yalnız rapor, değişiklik yok)

Aktif sürüm v9. Notion'da v9 ile hiç üretim yok: son yer yarılması üretimi 5 Ara (v8, Mexico City, şimdi pasif). Aşağıdaki "son üretim" o coğrafyanın iptal olmayan son kaydı.

| aktif coğrafya | simge | kameralar | orta havuzu | final havuzu | son üretim |
|---|---|---|---|---|---|
| C1 Lizbon | 25 de Abril Bridge | ⬆️ K1, K2, K4 · 👁 G1, G2, G4 | O_BUS, O_TRAM, O_SU, O_COKUS | F1, F2, F3, F4 | hiç |
| C5 New York | Empire State Building | aynı | O_BUS, O_SU, O_COKUS | F1, F2, F3, F4 | 2 Ara (v7) |
| C7 San Francisco | Golden Gate Bridge | aynı | O_BUS, O_SU, O_COKUS | F1, F2, F3, F4 | hiç |
| C8 Seattle | Space Needle | aynı | O_BUS, O_SU, O_COKUS | F1, F2, F3, F4 | hiç |
| C10 Los Angeles | Griffith Observatory | aynı | O_BUS, O_SU, O_COKUS | F1, F2, F3, F4 | hiç (eski C9 Hollywood) |

Orta: O_BUS şehir otobüsü yarığa devrilir, O_TRAM tramvay yarığa devrilir (yalnız Lizbon), O_SU su borusu patlar, O_COKUS yakın taraftaki yol kaldırımla bir kat çöker. Final: F1 köşe binası yarığa çöker, F2 yaya üst geçidi kopar, F3 saat kulesi çöker, F4 apartman cephesi yarığa dökülür. Pasif: C2 Mexico City, C3 Napoli, C4 Cape Town, C6 Zürih, C9 Los Angeles (Hollywood).

**Kalabalık kontrolü:**
- Bugünkü aktif metinlerin hiçbirinde (18 modun bütün sığan birleşimleri) "a crowd", "hundreds of people", "crowds", "dozens" ya da "marathon" yok. Yer yarılmasının insan cümlesi: "From the first frame eight people sprint away from its edges toward the camera."
- 5 Ara testindeki kayıt (v8, Mexico City, K2|S3|O_SU|F3) gerçekten "From the first frame **a crowd** sprints away from its edges toward the camera." diyordu. Maraton görüntüsünün kaynağı bu cümle. v9'da "eight people" oldu ve son denetimde kalabalık kapısı var (rakamsız kalabalık Kie'ye gidemez).

## 6) Kontroller

- Değişen modların ilk cümlesinde build-up fiili yok (rises, builds, approaches, forms, begins, starts, gathers, slowly). Göz hizası kameralar açılışı değiştirmiyor; ateş hortumunun yeni açılışı testli.
- 230 / 1400 sınırı (aktif modlar, yalnız sığan birleşimler seçilir):

| mod | birleşim | göz hizası birleşim | en uzun kelime | en uzun karakter |
|---|---|---|---|---|
| hat1:ates | 378 | 162 | 230 | 1373 |
| hat1:orman | 42 | 18 | 228 | 1382 |
| hat1:kul | 18 | 6 | 220 | 1357 |
| hat1:sel | 126 | 42 | 218 | 1328 |
| hat1:hortum | 48 | 16 | 196 | 1194 |
| hat1:cadde | 36 | 12 | 206 | 1240 |
| hat1:heyelan | 48 | 16 | 213 | 1333 |
| hat1:dalga | 20 | 0 | 226 | 1359 |
| hat1:bomba | 18 | 6 | 227 | 1398 |
| hat1:meteor | 16 | 0 | 226 | 1347 |
| yeni:nehir_kopru | 120 | 48 | 229 | 1360 |
| yeni:falez | 64 | 16 | 225 | 1314 |
| yer_yarilmasi | 2904 | 2112 | 230 | 1363 |
| baraj | 72 | 0 | 230 | 1357 |
| ates_tahliye:mahalle | 411 | 144 | 230 | 1385 |
| ates_tahliye:heli | 174 | 64 | 230 | 1398 |
| dalga24 | 284 | 0 | 230 | 1363 |
| hat2:dolu_supercell | 72 | (hepsi) | 230 | 1377 |

## Testler

- Toplam **2329 test, 0 hata** (4 grup: 579 + 675 + 436 + 639). Önceki toplam 2306, yeni dosya tests/test_goz_hizasi_17ara_gece.py 23 test.
- Yeni testler: her aktif modda en az 2 göz hizası kamera ya da raporlu gerekçe; havuz metinleri birebir; yüksek kameralar aynen; menü iki grup (bot klavyeleri dahil); 🎲 iki gruptan seçer; re-roll seçili kamerayı korur; ateş hortumunda "hillside neighborhood" yok, ilk cümlede "already moving down", build-up fiili yok, huni cümleleri hit ile birebir, 378 birleşim sığıyor, sahne son 2 tekrar etmez; falez deniz coğrafyasında "lake" yok; 230/1400.
- Yeni davranışla çakışan 27 eski test güncellendi, eski değerler yorumda ya da `_17ARA` / `_PRE_17ARA_GECE` sabitlerinde duruyor. Hepsi beklenen türden: kamera sayısını 4 sayanlar, her prompt'ta yüksek kamera cümlesi arayanlar, ateşin eski A11-A13 coğrafyaları ve şablon hash'i, menü düğme listeleri (başlık satırı), birleşim sayıları (köprü 72 → 120, falez 48 → 64, bomba 12 → 18; yüksek kameralarla eski sayılar ayrıca kilitli).
- Testlerin yakaladığı iki gerçek hata düzeltildi: (1) ateş hortumu eski (pasif) coğrafyayla kurulunca "moving down the  toward" (mekân boş) çıkıyordu, artık "street"; (2) eski pasif M_AGAC beat'inin kanıt notunda "PASİF" yoktu.

## Commit / deploy

Push öncesi: tam test paketi yerelde yeşil, Railway boşta (son üretim 16 Ara 23:20 UTC). Commit hash ve CI + Railway deploy sonucu teslim mesajında.
