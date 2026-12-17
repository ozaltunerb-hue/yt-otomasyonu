# 🛠️ BÜYÜK TOPLU DÜZELTME, 17 Ara 2026

Gerçek Kie / GPT çağrısı yapılmadı; testler mock. Notion'dan yalnız okuma yapıldı (Üretim + Paylaşımlar dökümü).
Sınır 230 kelime / 1400 karakter. Simge kuralı ve ✋ Onay kapısı aynen duruyor.

## 0) RAPOR: Hat 1 temelleri (yalnız 🌋 kül bulutu değişti, diğerleri onayına bekliyor)

| Kategori | Hat 1 tabanı (tarih) | En son paylaşılan başarılı üretim (tarih, izlenme) | Farklar (kişi / araç / yol / kamera) |
|---|---|---|---|
| 🔥 Ateş hortumu | 26 Kas üretimi (28 Kas, Yunanistan, 508.005) | 14 Ara Hat 1, California (10 Ara üretimi), 4.714 | Aynı taban. Kişi: üretimde "Six neighbors" (aynı). Araç: pickup + kaçan arabalar (aynı). Yol: orman kenarı mahalle caddesi. Kamera: çatı terası, yüksek (aynı). Fark yok; düşük izlenme metinden değil gibi görünüyor. |
| 🔥 Orman yangını | 9 Eki üretimi (19 Eki, 10.091.360) | 23 Kas ⭐ Hit kopyası v3, California, 4.862 | v3'te 6-8 kişi + düşen adam, sabit kamera + sabit korkuluk; Hat 1'de 5 kişi idi (şimdi 6). Araç ikisinde de var. Yol: v3 ana cadde, Hat 1 mahalle yolu. Kamera: v3 sabit korkuluk, Hat 1 hit kamerası. |
| 🌋 Kül bulutu | **ESKİ:** 13 Eki üretimi (13 Eki, 2.128.943) → **YENİ:** 25 Kas v8 Guatemala (16.112) | 4 Ara ⭐ v11 Ekvador, 168.513 | v11: kalabalık "big in frame", kilise meydanı, eski pickup'lar, tepe yolu virajı kamerası. v8: 5 izleyen + 8 koşan, park etmiş araçlar, yamaç terası. Eski Hat 1: rakamsız insan, araç yok, "barely visible". Talimat gereği v8 alındı; v11 daha çok izlendi, bilgi olarak not ediyorum. |
| 🌊 Ani sel | 30 Kas üretimi (30 Kas, ABD kıyı kasabası, 2.006.287) | 7 Ara ⭐ Hit kopyası sel v1, riviera, 290.278 | Aynı şablon (5 Kas hit). Kişi: üretimde 5 → Hat 1'de şimdi 6. Araç: beyaz SUV + park etmiş arabalar (aynı). Kamera: yüksek çatı (aynı). |
| 🌪️ Hortum (liman) | 31 Eki üretimi (1 Kas, 10.373.869) | 5 Ara marina modu, Avustralya, 148.852 | Marina: "Eight people", palmiye, yelkenli rıhtıma, balkon kamerası, park etmiş araç yok. Hat 1: 5 kişi idi (şimdi 6) + rıhtımda park etmiş arabalar eklendi. |
| 🌪️ Cadde (sahil caddesi) | 9 Eki üretimi (17 Eki, 763.275) | 17 Kas cadde Yaklaşma, 70.793 | Yaklaşma: 6 kişi, palmiyeli sahil caddesi, pickup havaya; normal lens. Hat 1: "middle or far distance" stil satırı vardı (kaldırıldı). |
| ⛰️ Heyelan | 1 Eki üretimi (2 Eki, 431.486) | 15 Ara Hat 1 Rio (11 Ara üretimi), 514.000 | Aynı taban. Kişi: "Seven villagers" (aynı). Araç: park etmiş okul otobüsü (aynı). Kamera: köy meydanı basamakları, yüksek (aynı). |
| 🌊 Dev dalga | 24 Eyl hit'i (1.419.930), Kie prompt'u kayıtta yok | 17 Ara Hat 1 New York (16 Ara üretimi), izlenme henüz yok; önceki 13 Ara Hat 1 SF 20.356 | Aynı taban. Kişi: 5 izleyen + 6 koşan (aynı). Araç: park etmiş arabalar vitrinlere (aynı). Kamera: K5 (aynı). |
| 💣 Yağmur bombası (Hat 1 bomba) | 10 Eki üretimi (10 Eki, 1.364.179) | En son paylaşılan = taban | Fark yok. |
| ☄️ Meteor | 29 Eki üretimi (30 Eki, 441.905) | En son paylaşılan = taban | Fark: üretimde "Four people" vardı; kapı gereği "Six people". |

## 1) DOLU SAHNE kapısı

Yeni dosya `core/dolu_sahne.py`. Onay'dan önce, bütün kod hikâyeli aktif modlarda çalışır:

- **a)** sahnede en az 6 kişi (rakamla, toplanır) + "run / sprint / flee / at full speed"; "barely visible", "far distance", "middle or far", "tiny figures", "small/distant figures", "specks" yasak.
- **b)** kara sahnesinde en az 1 araç ifadesi; deniz/göl yüzeyinde yüzen araç yasak (deniz modları falez ve meteor araç şartından muaf).
- **c)** ilk cümlede temas fiili, build-up fiili yok (mevcut açılış kapısı).
- **d)** göz hizası kamera kendi kaldırımını/yolunu çökerten beat ile birlikte olmaz; benzinlik kamerası (G1) yalnız yol/cadde sahnesinde (meydan sahnesinde yok).

Nasıl çalışır: her modun seçim fonksiyonu kapıdan geçmeyen kombinasyonu hiç seçmez. Ek güvence olarak `generate_creative_prompts` sahneyi kapıya sokar; geçmezse aynı modu yeniden kurar (en fazla 20 deneme, sonsuz döngü yok). 20 denemede bulunamazsa Telegram'a tam olarak **"❌ Dolu sahne şartı sağlanamadı: &lt;mod&gt;"** + "Kredi harcanmadı." yazar. GPT'li normal hat ve /kayitli birebir gönderim kapı dışı (yeniden kurulum GPT çağırırdı / kayıt aynen gider).

Mod bazında (sığan kombinasyonlar; "önce" = bu düzeltmeden önceki metinlerle):

| Mod | Önce kombinasyon | Önce takılan (şart) | Şimdi kombinasyon | Şimdi takılan | Düzeltme |
|---|---|---|---|---|---|
| hat1:ates | 360 | 0 | 570 | 0 | değişiklik gerekmedi |
| hat1:orman | 42 | 42 ((a) 42) | 70 | 0 | insan cümlesi rakamsızdı / 5 kişi → 6 kişi |
| hat1:kul | 18 | 18 ((a) 18, (b) 18, (d) 3) | 18 | 0 | "barely visible" + "middle or far" stil cümlesi, araç yok → v8 tabanı, araç yuvası, 5+8 kişi |
| hat1:sel | 126 | 126 ((a) 126) | 198 | 0 | 5 kişi → 6 kişi |
| hat1:hortum | 48 | 48 ((a) 48, (b) 48) | 48 | 0 | 5 kişi + araç yok → 6 kişi + rıhtımda park etmiş arabalar |
| hat1:cadde | 36 | 36 ((a) 36) | 36 | 0 | "middle or far" stil cümlesi → yakın kişi satırı kısaldı |
| hat1:heyelan | 48 | 48 ((a) 48, (d) 8) | 48 | 0 | stil cümlesi + göz hizası/benzinlik çelişkisi → stil düzeldi, benzinlik kamerası yalnız yol sahnesinde |
| hat1:dalga | 30 | 0 | 36 | 0 | değişiklik gerekmedi |
| hat1:bomba | 18 | 0 | 18 | 0 | değişiklik gerekmedi |
| hat1:meteor | 24 | 24 ((a) 24) | 24 | 0 | "Four people" → "Six people" |
| yeni:nehir_kopru | 120 | 120 ((b) 120, (d) 24) | 148 | 0 | açılışta araç yok + göz hizası çelişkisi → açılışa park etmiş arabalar; sığma için orta M1 kısaldı ("A huge floating tree trunk smashes the bridge railing and tears a section into the river.") |
| yeni:falez | 64 | 0 | 128 | 0 | (yeni metin) kapıdan geçiyor; sayı kuralından muaf (aşağıda açık karar) |
| yer_yarilmasi | 2904 | 1640 ((b) 1280, (d) 792) | 1400 | 0 | açılışta araç yok (b) + göz hizası kamerası ile kendi kaldırımını çökerten beat (d) → trafik cümlesi, O_COKUS göz hizasında yok |
| baraj | 120 | 0 | 120 | 0 | değişiklik gerekmedi |
| ates_tahliye:mahalle | 411 | 0 | 411 | 0 | değişiklik gerekmedi |
| ates_tahliye:heli | 174 | 0 | 174 | 0 | değişiklik gerekmedi |
| dalga24 | 572 | 572 ((a) 572) | 576 | 0 | insan cümlesi rakamsız → "Five people ... six others", finaller kısaldı |
| hat2:dolu_supercell | 72 | 0 | 90 | 0 | değişiklik gerekmedi |

Not: 🔥 ateş hortumunda benzinlik kamerası G1 ile meydan sahneleri S1/S2 birleşimi (30 adet) artık hiç sunulmuyor; G1 yalnız yol sahnesi S3 ile çıkıyor.

## 2) 🌍 Yer yarılması

- Açılışa trafik: "..., with cars and taxis stopped at the lights and drivers jumping out to run".
- O_BUS (otobüs), O_TRAM (tramvay) ortası ve F1 köşe binası finali **PASİF** (kod duruyor: `MIDS_PASIF`, `FINALS_PASIF`).
- O_COKUS (yakın yol çöker) göz hizası kameralarla hiç birleşmiyor.
- Sığma için yalnız orta/final kısaldı: O_SU "A water main bursts along the fissure.", O_COKUS "The near-side road drops a full storey.", F2-F4 kısa hâl. Açılış, insan ve simge cümlelerine dokunulmadı.
- 1440 birleşimin 1400'ü sığıyor ve kapıdan geçiyor (en uzun 229 kelime / 1350 karakter).

Örnek (228 kelime / 1332 karakter):
```
0-4s: An intersection in Lisbon, lined with tiled facades and tram tracks beside the 25 de Abril Bridge, with cars and taxis stopped at the lights and drivers jumping out to run: a wide, jagged earthquake fissure cuts across the street from left to right in front of the camera, asphalt slabs dropping into it as it keeps widening. From the first frame eight people sprint away from its edges toward the camera. 4-9s: The near-side road drops a full storey. 9-15s: The pedestrian overpass on the far edge snaps. Midday sun. Handheld footage shot by a person standing on the rooftop terrace of a corner building diagonally across the street, facing right, normal lens; slight hand shake, the camera stays fixed on the fissure, shaking with the quake, and never moves forward or tilts down into it; the terrace railing stays at the bottom of the frame; no zoom, no cuts. The ground keeps shaking and the fissure keeps widening, never a calm moment. Real earthquake footage: irregular broken asphalt, soil and rock, never thin drawn cracks, never glossy or CGI; no lava, no fire, no glowing light, no explosions. No readable signs or text. Everything moves in real time, never in slow motion, people run at full speed. The 25 de Abril Bridge stands close and large right behind the action, clearly recognizable, standing and untouched.
```

## 3) 🌋 Kül bulutu Hat 1: ESKİ ve YENİ prompt

Taban: 25 Kas v8 Guatemala Kie prompt'u (Notion 423d048d-625e-8142-b7b3-cde352e7d030, commit f1b4def) birebir. Coğrafyalar (Hawaii, Napoli, Washington) ve kamera menüsü aynı; değişen yalnız coğrafya cümlesi. Stil: "No person or face close to the camera; all people stay at middle or far distance." → "No person or face close to the camera."

Sığma (madde 6): yüksek kameralarda 235-245 kelime çıktı. Açılış, simge ve insan cümlesine dokunmadan yalnız orta ("One falls as a power pole crashes down beside him.") ve final ("The cloud sweeps the parked vehicles into a house.") kısaldı. 18 birleşimin hepsi sığıyor (en uzun 229 / 1345).

**ESKİ** (210 kelime / 1300 karakter):
```
0-4s: A pyroclastic cloud races down the volcano’s flank and slams into a village street in Naples, with Mount Vesuvius erupting above the city. Four villagers, caught in the chaos, immediately dart away, their figures barely visible against the ashen background. 4-9s: The deadly cloud crashes through, snapping street trees like twigs and toppling power poles, striking the ground with force. 9-15s: The cloud's fury intensifies, slamming into a house, its walls crumbling under pressure, debris swirling amid the advancing ash. Handheld footage shot by a person standing on a hillside terrace above the village, high vantage looking down over the village street toward the erupting volcano; slight hand shake, the camera stays fixed on the terrace, tilting down no more than slightly and never descending, the erupting volcano always visible in the upper third of the frame, a corner of the terrace railing in the foreground; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes, no hi-vis PPE; responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. No person or face close to the camera; all people stay at middle or far distance.
```

**YENİ** (219 kelime / 1286 karakter):
```
0-4s: A pyroclastic cloud races down the volcano’s flank and slams into the far end of the wide main road of Naples, with Mount Vesuvius erupting above the city, small cars, scooters and a city bus parked along the roadside, with an open stretch of road between the camera and the first houses. Glowing lava streaks down the volcano's visible cone. Five people watch from the rooftops while eight villagers sprint up the road toward the camera. 4-9s: One falls as a power pole crashes down beside him. 9-15s: The cloud sweeps the parked vehicles into a house. Handheld footage shot by a person standing on a hillside terrace above the village, high vantage looking down over the village street toward the erupting volcano; slight hand shake, the camera stays fixed on the terrace, tilting down no more than slightly and never descending, the erupting volcano always visible in the upper third of the frame, a corner of the terrace railing in the foreground; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes, no hi-vis PPE; responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. No person or face close to the camera.
```

## 4) 🪨 Falez

- Açılış birebir: "In the very first frame a huge slab of the cliff is already breaking off and falling toward the water, a solid mass of rock, dust pouring from the crack."
- "twelve tourist boats, each carrying eight people" → "five different boats spread across the water — a tour boat, a ferry, sailboats and a motorboat — with people on their decks".
- Stil "no giant splashes" → "the splash and wave look like real water, never spiky".
- Yeni coğrafyalar: 🇦🇺 Twelve Apostles ("the limestone sea stacks of the Twelve Apostles on the Great Ocean Road, close and large"), 🇺🇸 Lake Powell ("the red sandstone canyon walls of Lake Powell, Arizona"). Doğal manzara simge sayıldı (istisna). Lake Powell cümlesinin sonuna simge kuralı gereği ", close and large" ekledim (Twelve Apostles cümlesiyle aynı biçim).
- Golden Gate, tekne güvertesi kamerası, "wave throws boats" finali duruyor.
- "already breaking off" açılış kapısına temas fiili olarak eklendi (kopma ilk karede, build-up değil).
- **Açık karar:** talimattaki tekne cümlesinde rakamlı kişi yok; falez 6 kişi sayısı şartından muaf tutuldu (diğer şartlar geçerli). İstersen "with people on their decks" yerine rakam koyarız.
- 128 birleşim, hepsi sığıyor ve kapıdan geçiyor.

ESKİ (San Francisco örneği):
```
0-4s: From the first frame a huge slab of the sea cliff above the ocean cracks loose and is already leaning out over the water, falling rocks smashing onto the canopy of the nearest of twelve tourist boats, each carrying eight people, floating right below it. 4-9s: The slab plunges into the ocean and a wall of water surges out toward the boats. 9-15s: The wave lifts the nearest boats and throws them against each other. Bright midday sun. Handheld footage filmed from the upper deck of a large tour boat anchored further out, high vantage looking at the cliff; slight hand shake, the camera stays fixed at the same height and position throughout, never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Falling rock raises only brown dust, never fire. No explosions, no fireballs, no giant splashes. The Golden Gate Bridge stands close and large right behind the action, clearly recognizable, standing and untouched. Setting: a sea cliff at the edge of San Francisco Bay with tour boats and sailboats, beside the Golden Gate Bridge.
```

YENİ (Twelve Apostles, 207 kelime / 1183 karakter):
```
0-4s: In the very first frame a huge slab of the cliff is already breaking off and falling toward the water, a solid mass of rock, dust pouring from the crack. Five different boats spread across the water — a tour boat, a ferry, sailboats and a motorboat — with people on their decks. 4-9s: The slab plunges in and water surges toward the boats. 9-15s: The wave lifts the nearest boats and throws them against each other. Bright midday sun. Handheld footage filmed from a viewpoint on the opposite cliff top, high vantage looking at the canyon wall and the boats; slight hand shake, the camera stays fixed at the same height and position throughout, never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Falling rock raises only brown dust, never fire. No explosions, no fireballs; the splash and wave look like real water, never spiky. Setting: the limestone sea stacks of the Twelve Apostles on the Great Ocean Road, close and large.
```

## 5) Yeni coğrafyalar (yüksek gelirli kitle)

| Coğrafya | Mod | Simge |
|---|---|---|
| 🇨🇦 Calgary | 🧊 Hat 2 dolu (G5) | Calgary Tower (Alberta "hail alley", gerçek dolu koridoru) |
| 🇨🇦 Toronto | 🌊 ani sel (S13) | CN Tower |
| 🇨🇦 Vancouver | 🔥 orman (O14), 🔥 ateş hortumu (A24) | şehir kenarı, Vancouver silueti |
| 🇦🇺 Twelve Apostles | 🪨 falez (G8) | doğal simge |
| 🇺🇸 Lake Powell | 🪨 falez (G9) | doğal simge |
| 🇦🇺 Sidney | 🌊 dev dalga (D12) | Opera House + Harbour Bridge |
| 🇦🇺 Avustralya bush kasabası | 🔥 orman (O15), 🔥 ateş hortumu (A25) | simge yok; "Australian bush town" yeterli (simge istisnası) |
| 🇩🇪 Köln | 🌊 ani sel (S14), 🌉 nehir/köprü (G12, Ren) | Köln Katedrali |
| 🇩🇪 Hamburg | 🌊 ani sel (S15, fırtına kabarması gibi) | Elbphilharmonie |
| 🇬🇧 Londra | 🌊 ani sel (S16) | Tower Bridge |

Eklenmeyenler ve sebebi:
- Toronto dev dalga: Ontario Gölü kıyısı, gerçekte tsunami yok.
- Londra hortum / cadde: hortum modları liman ve sahil caddesi kalıbı; Londra kıyı şehri değil, gerçekçi durmaz.
- Hamburg ayrı storm surge modu yok; sel moduna eklendi.
- Brezilya/Asya kapatılmadı; yeni ABD/Kanada/Avustralya/Avrupa coğrafyalarıyla oranları düştü (Rio vb. menüde duruyor).

**Açık karar (coğrafya dengesi):** 🌊 ani selde artık ABD 4, Avrupa 5 (Paris, Lizbon, Köln, Hamburg, Londra), Kanada 1, Rio 1. 🌉 köprüde ABD 2 / 5. "Önce ABD" isteniyorsa önerim selde Paris ve Lizbon'u pasife almak (kod duruyor). Şimdilik dokunmadım.

## 6) Denetimler

- Build-up fiili yok: açılış kapısı her modda.
- Bütün sunulan kombinasyonlar 230 kelime / 1400 karakter içinde. Aşanlarda yalnız orta/final kısaldı (kül, yer yarılması, falez, dalga24 finalleri, Calgary simge tarifi kısaldı).

## 7) Testler

Yeni: `tests/test_toplu_17ara.py` (21 test) + dev dalga v2 eski kilit testi (1): kapı her aktif modda, küçültücü ifadeli prompt hiçbir modda geçmiyor, 20 deneme + Telegram mesajı, yer yarılması trafik / O_BUS-tramvay-F1 yok, kül "barely visible" yok, falez "twelve tourist boats" yok + "already breaking off" var, yeni coğrafyalar menüde, dalga24 v1 metni değişmedi.

Tam paket çevrimdışı, 8 parçada sırayla: **2371 test, hepsi yeşil** (önceki 2349 + 22 yeni). Ağ denemesi 0, gerçek dosyalarda değişiklik yok.

Eski testlerde güncellenen beklentiler (bilinçli değişiklikler): Hat 1 şablon hash'leri (orman/sel/hortum/meteor kişi sayısı, kül v8; eskiler `TEMPLATE_SHA_PRE_17ARA_TOPLU`), kül hit hash'i (v8), dev dalga v2 40 tohum kilidi (yeni dosya `dalga24_v2_ks_runs_40_17ara_toplu.json`; eski metinler geri konunca eski kilit bayt bayt aynı), coğrafya sayıları, Hat 2 kombinasyonu 72 → 90, köprü 120 → 148, ateş hortumu 360 → 570, benzinlik kamerası meydan sahnesinde artık yok.

## 8) Commit / deploy

Commit **50a9a82** (bekleyen rapor commit'i e8110f5 ile birlikte) `master:main` push edildi. Push öncesi bot boştaydı (Notion son kayıt 17 Ara 03:52 UTC, üretim yok), Railway'de bekleyen deploy yoktu. GitHub CI (tests): **success**. Railway deploy **845b86b0: SUCCESS** (18 Ara 01:55 TR).
