# 🧭 DeepMyster (YT_Otomasyonu) — BAŞLANGIÇ REHBERİ & DERSLER

> **Bu dosyayı her oturum başında İLK oku.** Bu dosya DeepMyster pipeline'ının GÜNCEL DURUMUNUN tek doğru kaynağıdır (single source of truth). `README.md`, `filo.json` ve `_knowledge/deploy-registry.md` burasıyla çelişmemeli — çelişki görürsen bu dosyayı esas al.

---

## 🔴 GÜNCEL DURUM (Son doğrulama: 2026-09-24)

| Alan | Değer |
|---|---|
| **Süre** | 15 saniye — `config.DEFAULT_DURATION` üzerinden `.env`'deki `DEFAULT_DURATION` ile dinamik, hardcoded değil |
| **Video Modeli** | `bytedance/seedance-2-fast` (Seedance 2 Mini), 480p — Seedance Full, Veo 3.1 ve Wan 2.6 ile karşılaştırıldıktan sonra bilinçli olarak seçildi |
| **Gemi/Olay Çeşitliliği** | 8 domain: 4 gemi (`ferry_operations`, `shipyard_and_drydock_engineering`, `marina_and_yacht_operations`, `cruise_ship_operations`) + 4 çevre odaklı (`coastal_tornado_landfall`, `urban_city_disasters`, `open_beach_coastal_events`, `landslide_disasters` 2 Eki). Menüde 24 aktif olay (iskelet hattı). 9 gemilik evren `DOMAIN_ATTRIBUTES`'tan türer: Passenger Car Ferry, High-speed Catamaran, Luxury Motor Yacht, Sailing Yacht, Runaway Powerboat, Jet Ski, Ocean Cruise Liner, Mega Cruise Ship, Cruise Tender Boat. **Kargo, tanker, konteyner, römorkör, balıkçı teknesi YOK** (2026-09-24 kargo temizliği; testler bu kelimeleri yasaklar). Uyumsuz kombinasyonlar seçilmez (`SHIP_INCOMPATIBLE`, `VESSEL_ENVIRONMENTS`: tender'da havuz güvertesi yok, tornado'da gemi sadece marina/limanda) |
| **Kalite Kapıları** | Senaryo: görünürlük, yüksek aksiyon, Beat 3 devam eden tehlike, cast aralığı (`DOMAIN_CAST_RANGES`), özet-beat tutarlılığı, gemi-ortam uyumu. Simplifier çıktısı (`SIMPLIFIER_GATES`, retry'lı): A Beat 3 devamı (zayıf büyüklük / halt dahil), B kamera öznesi, C Beat 1 fiili, E kişi sayısı, F gemi adı, G ilk cümlede insan tepkisi, H çevre odaklıda en az 1 insan, I ilk cümlede durağan insan, J insanlara yeni zarar fiili, K görünmez sebep, L fizik ihlali, M kelime sayısı, N side launch metni (tablo: README "Kalite Kapıları"). Senaryo kapılarına TUR 24'te görünür tetik ve sahne fiziği eklendi. Preflight/Kie rewrite'ından dönen hikaye de aynı kapılardan geçer (C ve M hariç). Preflight: geçersiz cevapta 3 deneme, `PreflightError` (api/content). Hiçbir kapıda sessiz fallback yok |
| **Her Videoda İnsan** | Gemi domainlerinde sayılı mürettebat/yolcu (`DOMAIN_CAST_RANGES`); çevre odaklı domainlerde en az 1 izleyici/sivil (senaryo kapısı + H). 2026-09-24 öncesi 8 env-centric çıktının 8'i insansızdı |
| **Beat 1 Fiil Rotasyonu** | Notion "Beat1 Fiil" alanı; son 10 fiil + koşu içi önceki adayların fiilleri yazıcıya "farklı, belirgin hareketli fiil seç" ipucu olarak gider (kapı değil) |
| **Hareket Ölçümü** | Her üretim videosu için `infrastructure/motion_profile.py` (ffmpeg) Notion "Hareket" alanına ilk 3 sn / sonrası oranını yazar. Baz: iki test videosunda ≈0.5 |
| **Kamera Sistemi** | 3 ağırlıklı arketip: `fixed_cctv` (varsayılan/en sık), `bystander_handheld`, `chase_pov` — kamera sabitliği ve gerçekçilik güvenceleriyle |
| **Sivil/Mürettebat Kıyafeti** | Ayrım net: mürettebat/personel = turuncu/kırmızı/sarı PPE; yolcu/misafir/sürücü = sıradan sivil kıyafet (asla PPE değil) |
| **Aksiyon/Kalite Kapısı** | `validate_high_action` aktif — sakin/statik senaryoları reddedip yeniden dener |
| **YouTube Yükleme** | `YOUTUBE_PRIVACY=private` — videolar OTOMATİK PUBLIC OLMAZ; kullanıcı videoyu manuel inceleyip yapay zeka etiketini (AI-disclosure toggle) işaretledikten sonra elle public yapar |
| **YouTube OAuth Token** | ⚠️ Google uygulaması **TESTING** modunda: refresh token 7 gün sonra ölür. (12 Eki 2026 düzeltmesi: "7 Eki'de Production'a alındı" kaydı YANLIŞTI, kullanıcı doğruladı; Railway'de invalid_grant görüldü.) Her 7 günde bir `refresh_youtube_token.bat` (masaüstü kısayolu) çalıştırılır; panel son geçerliliği gösterir. Production'a alınırsa sınır kalkar; BİTTİ yazısı görülmeden pencere kapatılmaz. Betik önce yerel `.env` + `master.env`'e, sonra Railway'e yazar; adım logu `dashboard_data/token_refresh_runs.log` |
| **Cron / Otomasyon** | ❌ Cron KALDIRILDI (2026-09-26). Üretim Telegram botundan: `python bot.py` (Railway start komutu), `/uret` → domain seç. Sadece `TELEGRAM_CHAT_ID` sohbeti, tek seferde tek üretim. Otomatik Kie harcaması yok |
| **Notion Dedup/Log** | ✅ AKTİF (2026-09-12) — `NOTION_ENABLED=True`, veritabanı kuruldu ve doğrulandı |

---

## 📋 DEVİR: 12 Kasım ⭐ Hit kalıbı modları (2bb750f → 88b3b3c → 1915a2f → 82a8942, hepsi canlı)

Hit seviyesi video için Telegram'da GPT'siz, hikâyesi tamamen koddan gelen modlar (`core/hit_prompts.py`). Her mod normal
hattın sahnesini kurar (kayıt, görünüm), metni kendi kalıbıyla değiştirir, kendi son denetimini yapar (`*_issues`,
`cp.submit_issues` dalı) ve yeniden yazımda aynı hikâyeyi döner. Normal yol, kilitli olaylar ve diğer modlar her turda 40
tohum snapshot ile bayt bayt aynı doğrulandı.
- Ateş hortumu "⭐ Hit kalıbı · Yaklaşma" v2 (`YAKLASMA_ATES_HORTUMU`; v1 `_V1` pasif): G1-G5 coğrafya (son 3, G1 tohum),
  O1-O5 orta (T* bu modda yok; O5 araç savurma SADECE bu modda), Y1-Y4 final, O1+Y1 / O4+Y1 yasak. config `approach_env`.
- Dev dalga "⭐ Hit kalıbı · 24 Eylül" (`DALGA_24EYLUL`): zaman etiketi YOK, D1-D6 / A1-A2 / F1-F4. config `dalga24`.
- Kül bulutu "⭐ Hit kalıbı · Yaklaşma" (`YAKLASMA_KUL_BULUTU`): V1-V6 / K1-K4 (K2 araç savurma) / L1-L4, kendi araç havuzu,
  kişi 3/4. config `kul_yaklasma`. Eski kül bulutu hit butonu gizli.
- Helikopter "⭐ Hit kalıbı · Yaklaşma" (13 Kas, `YAKLASMA_HELIKOPTER`): göl kenarı kasaba, kova gölden dolar ve yangına
  boşalır. L1-L6 (son 3, Türkiye yok) / H1-H3 orta (H1 araçsız) / J1-J3 final (son 1, yasak çift yok), araç son 2,
  kişi 3/4. Suyun öznesi HER ZAMAN kova ("helicopter's" yasak, son denetimde de). config `heli_yaklasma`, bot hy/hyok.
  Test `tests/test_heli_yaklasma.py`; en uzun kombinasyon 224/1333.
- Hortum "⭐ Hit kalıbı · Yaklaşma (hortum)" (14 Kas, `YAKLASMA_HORTUM`): kanal rekoru (10M+, 31 Eki C1+E1, pencere
  kadrajı) kalıbı. Liman kasabası G1-G6 (son 3, G3 tohum: ilk üretimde G3 gelmez, Türkiye yok) / O1-O3 orta (O1 = hit C1,
  O3 araçsız; araç savurma serbest) / F1-F3 final (son 1, yasak çift yok), araç pickup truck/delivery van/SUV son 2, kişi
  3/5. Kie öncesi `hortum_camera_issues`: "high vantage", "open upper-floor window" ve G1-G6 yer metni zorunlu. config
  `hortum_yaklasma`, bot ty/tyok. "Hortum karaya vurur" normal yolu (kilitli) değişmez. Test
  `tests/test_hortum_yaklasma.py`; 324 kombinasyon, en uzun 182/1073.
  - **15 Kas güncellemesi** (commit "hortum: Yaklasma cografya sahneleri + O1 guclu + O3 pasif + cadde Hit kalibi
    Yaklasma"). Sebep, 15 Kas üretimleri: stil ekindeki sabit "Setting: colorful houses along a stone quay with small
    sailboats." her ülkede aynı renkli liman evlerini çizdirdi; O3 kadrajı tekne havuzuna kilitledi (İtalya 4/10); O1
    (aracı kaldırıma itme) iki üretimde de çizilmedi. Değişiklik: her coğrafyanın yeni `place` metni + kendi `scene`
    cümlesi (stil ekinde kamera cümlesinin hemen arkasında; `hortum_tail(geo)`), sabit cümle `HORTUM_PASIF["STIL_V1"]`.
    Yeni O1 "lifts the {vehicle} off the street, spins it through the air and smashes it down onto the quay"; O2 aynı;
    eski O1 ve O3 pasif (O1_V1, O3_V1). Aktif orta O1, O2 (ikisinde araç: araç geçmişi ve Notion `arac` her üretimde).
    F1/F2'den "colorful" çıktı (F1_V1, F2_V1). Eski yer metinleri G1_V1-G6_V1 (G2 metni aynı kaldı). Kie öncesi ek
    zorunlu: seçilen sahne cümlesi; ek yasak: "colorful houses along a stone quay". Onay'da Coğrafya altında "Sahne:"
    satırı. 216 kombinasyon, en uzun 193/1139 (G1 + pickup truck + O1 + F2). Geçmişteki eski O3 kaydı LRU'yu bozmaz.
- Cadde "⭐ Hit kalıbı · Yaklaşma (cadde)" (15 Kas, `YAKLASMA_CADDE`): "🌪️ Hortum sahil caddesini süpürür" olayı. Temel
  17 Eki hit'i (1,2M; Onay P6+Q3, beyaz minibüs, yüksek cam korkuluklu balkon). Hortum moduyla aynı düzen: G1-G6 sahil
  şehri (ABD, Brezilya, Avustralya, Meksika, İspanya, Hindistan; son 3, G1 tohum: ilk 3 üretimde G1 gelmez) / O1-O2 orta
  (ikisi de araçlı) / F1-F3 final (son 1, yasak çift yok), araç white van/pickup truck/SUV son 2, kişi 3/5. Stil eki
  sabit (cam korkuluklu yüksek balkon, palmiyeli cadde, gri fırtına bulutu). Kie öncesi `cadde_camera_issues`: "high
  vantage", "glass railing", yer metni zorunlu; "pans to follow", "eye level", "Full action", "Until the last frame"
  yasak. Cadde kilitli değil (normal yolda GPT yazar): bu modda normal sahne `es.CODE_STORY_FORCE` ile kod hikâyesinden
  kurulur, GPT çağrılmaz (varsayılan boş, normal yol aynen). Onay'da O1/O2 "⚠️ Araç ortası" uyarısı. config
  `cadde_yaklasma`, bot cy/cyok (sahil caddesi onay ekranında Üret/İptal altında). Normal sahil caddesi yolu değişmez.
  Test `tests/test_cadde_yaklasma.py`; 216 kombinasyon, en uzun 189 kelime (G2 + white van + O1 + F2) / 1141 kr (G3 +
  pickup truck + O2 + F2). 40 tohum: 19 olay + 10 eski mod diff 0, sadece hortum modu değişti.
  - **15 Kas (2) alçak ölçek güncellemesi** (commit "cadde Yaklasma: alcak olcek + park halindeki arac + hortum O1
    uyarisi"). Sebep: 15 Kas ilk cadde Yaklaşma üretimi (İspanya, O1 + F2) 6/10 aldı. "white apartment blocks",
    "high-rise hotels", "high balcony" ve "wide avenue" ifadeleri kamerayı 10. kata çıkardı; cadde dev bir bulvar oldu,
    insanlar ve araç küçücük kaldı. Savrulan minibüs yere indikten sonra yoluna devam etti (sürülen araç olarak çizildi).
    Hedef hit'in ölçeği: alçak binalar, iki şeritli cadde, 3. kat balkon, park halindeki araç savrulup hurda kalır.
    Değişiklik: G3 "low-rise surf shops and cafes", G5 "low whitewashed houses", G6 "an Indian seaside town of low pastel
    buildings" (G1/G2/G4, LRU, G1 tohumu aynı). O1/O2 "a parked {vehicle}", O1 tavanının üstüne çakılıp hurda kalır, O2
    yuvarlanıp yan yatmış ezik halde durur. F1/F2 "the building across the street". Stil eki "third-floor balcony" +
    "a two-lane palm-lined avenue with cars parked on both sides, low-rise buildings, the sea at its end". Eski metinler
    `CADDE_PASIF` (G3_V1, G5_V1, G6_V1, O1_V1, O2_V1, F1_V1, F2_V1, STIL_V1, KAMERA_SATIRI_V1). Kie öncesi ek zorunlu:
    "third-floor balcony", "a parked"; ek yasak: "high-rise", "apartment block", "wide palm-lined avenue". Onay kamera
    satırı `CADDE_CAMERA_LINE` "cam korkuluklu 3. kat balkon" (bot ön ekranı da). 216 kombinasyon, en uzun 205 kelime
    (G3 + white van + O1 + F2, eşitleri var) / 1239 kr (G3 + pickup truck + O2 + F2). Açılış, insan, araç aynı.
    Hortum Yaklaşma: Onay uyarısı artık O1 ve O2'de (`HORTUM_VEHICLE_WARNING` = cadde uyarısıyla aynı metin; eski
    `HORTUM_O2_WARNING` pasif). Hortum prompt metni değişmedi (40 tohum prompt hash'i testte kilitli).
  - **15 Kas (3) hit prompt'una dönüş** (commit "cadde Yaklasma: hit promptuna donus (normal lens, hafif takip)").
    Sebep: mod 17 Eki hit'inden (1,2M) çok uzaklaştı: 200 kelime, geniş açı, uzun kamera kuralları, "the sea at its
    end". 15 Kas Meksika üretiminde hortum ilk 6 saniye caddenin ucunda kaldı, video 2/10. Karar: hit'in kendi Kie
    prompt'u birebir, sadece 4 değişiklik: (1) coğrafya kelimesi, (2) park halindeki araç ve hurda kalması, (3) kameraya
    yakın final, (4) "pans to follow" yerine hafif takip (hit'te kamera hortumu takip edip döndüğü için final
    kaybolmuştu). "eye level, normal lens" hit'te vardı ve kamera yine yüksekte çıktı; normal lens hortumu büyük ve yakın
    gösteriyor, bu yüzden geri geldi. Yeni metin: açılış "...coastal avenue of {place}, hurling signs, branches and
    debris along the road.", insan hit'in cümlesi (kişi 5/6: "... people scramble in a panic, sprinting down the sidewalk
    to escape its furious path."), O1 "lifts a parked {vehicle} skyward ... crashes, wrecked, onto the avenue", O2
    "... until it stops, crushed, on its roof", F1/F2 "Right across the street, ... a building", F3 aynı, stil eki hit'in
    eki ("Handheld footage shot by a person standing on a high balcony across the street, overlooking the avenue, eye
    level, normal lens; slight hand shake, the camera follows the tornado only slightly, keeping the avenue in frame; no
    zoom, no cuts. ..."). Coğrafya G1-G6 metinleri, LRU'lar ve G1 tohumu aynı. Önceki metinlerin hepsi `CADDE_PASIF`
    (_V2: ACILIS, INSAN_3, INSAN_5, O1, O2, F1, F2, F3, KAMERA, STIL, KAMERA_SATIRI, ZORUNLU, YASAK; açılış, insan ve F3
    için ilk kayıt bu _V2'dir, F3_V2 aktif F3 ile aynı). Kie öncesi kontrol (eski kuralların yerine): zorunlu "high
    balcony across the street", "normal lens", "a parked" + seçilen place; yasak "pans to follow", "third-floor", "glass
    railing", "the sea at its end", "Full action", "Until the last frame". "eye level" yasağı sadece bu modda kalktı,
    diğer modların kuralları aynı. Onay kamera satırı "Kamera: hit kamerası (yüksek balkon, normal lens, hafif takip)",
    bot ön ekranı da. 216 kombinasyon: en kısa 143 kelime / 884 kr, en uzun 158 kelime (G3 + white van + O2 + F2) / 958
    kr (G3 + pickup truck + O2 + F2). 40 tohum: sadece cadde modu değişti, diğer her yer diff 0.
- ❄️ Donduran fırtına (15 Kas, YENİ KATEGORİ, `DONMA_FIRTINA`; commit "yeni kategori: Donduran firtina (kod hikaye)"):
  tek olay "❄️ Fırtınanın gözü şehri dondurur" (`DONMA_EVENT` "Storm's eye freezes the city", domain
  `frozen_storm_disasters`). İlham The Day After Tomorrow. Karar (15 Kas, Bahadır): insanlar kaçarken donar, sokakta köpek
  de donar, kan yok; Kie reddederse öğrenmiş oluruz. Parçalar: G1-G6 şehir caddesi (ABD/New York, Fransa/Paris,
  İngiltere/Londra, Almanya/Berlin, Brezilya/Rio, Hindistan/Mumbai; son 3), açılış (fırtınanın gözü + beyaz don duvarı +
  donan fıskiye), insan 5/6 kişi + köpek, araç city bus/taxi/delivery van (son 2), O1 (araç donup direğe kayar) / O2 (araç
  donup yan yatar) (son 1), F1 karşı bina / F2 balkon altı ağaç + park halindeki arabalar / F3 kameranın binası (son 1),
  stil eki yüksek balkon + normal lens + sabit + kan yok. Normal hat YOK: olay yapılandırılmış havuzda değil, sahne
  `hp.donma_build_scene` ile tamamen koddan (GPT hikâye çağrısı yok; danışman preflight eskisi gibi). Kie öncesi
  `donma_camera_issues`: zorunlu "storm's eye", "freez", "normal lens", "no blood" + place; yasak "pans to follow", "Full
  action", "Until the last frame", "blood-", "corpse", "dead". Kie reddinde mevcut davranış (aynı prompt bir kez daha,
  ikinci retta dur, ret mesajı Telegram'a). Bot: kategori menüsünün sonunda ayrı düğme (df → dfe → dfok; DOMAIN_LABELS ve
  sıra numaraları değişmedi), config `donma_firtina`. Notion: üretim veritabanında "Kategori" alanı yok, kategori
  "Eksenler" JSON'unda metin (`kategori: "Donduran fırtına"`); Paylaşımlar "Kategori" caption'dan. 216 kombinasyon: en
  kısa 200, en uzun 213 kelime (G5 + city bus/delivery van + O1 + F2) / 1204 kr (G5 + delivery van + O1 + F2); yedek
  kısaltma ("No readable signs or text.") gerekmedi. Test `tests/test_donma_firtina.py`. 40 tohum: 19 olay + 12 mod diff 0.
  - **15 Kas (2)** (commit "donma: goz halka + yuksek kamera + fiskiye cikti + uzak donma"). Sebep: ilk donduran fırtına
    üretimi (Londra, O2 + F3) Kie'den geçti, 7,5/10 aldı. Donma anı ve final çok iyiydi. Sorunlar: (1) açılıştaki
    fıskiye kamerayı sokak seviyesine, ön bahçeye indirdi; (2) fırtınanın gözü siyah bir huni, yani hortum gibi çizildi;
    (3) donan insanların yüzleri kameraya çok yakındı; (4) otobüs devrilmedi. Değişenler (eskiler `DONMA_PASIF` *_V1,
    pasif): G5 "a Rio avenue of palm trees and pastel buildings"; açılış "Above {place}, the storm's eye opens, a vast
    circular hole in the black clouds with a calm pale sky inside the ring, ... freezing everything it passes." (fıskiye
    çıktı); insan "... sprint down the middle of the street ahead of it."; O1/O2 "far below the camera" + "ice statues";
    F2 "a tree and parked cars ... and frost creeps up the railing"; stil eki "high vantage looking down over the street"
    + "No funnel, no tornado." + "Natural light under a dark sky, never CGI." ("No readable signs or text." çıktı).
    F1, F3, araçlar, bütün LRU'lar aynı. Yedek kısaltma artık "Everything moves in real time, never in slow motion, people
    run at full speed." → "People run at full speed." (`DONMA_TAIL_SHORTEN_TO`); gerekmedi. 216 kombinasyon: en kısa
    218, en uzun 225 kelime (G5 + city bus/delivery van + O1 + F2) / 1285 kr (G5 + delivery van + O1 + F1). Kie öncesi
    zorunlu: "storm's eye", "circular hole", "freez", "high vantage", "normal lens", "No funnel", "no blood", "far below
    the camera" + place; yasak: "fountain" + eskiler. Onay uyarısına: "Kamera yüksekte mi, gökte huni değil halka
    şeklinde göz mü?". 40 tohum: 19 olay + 12 mod diff 0.
  - **15 Kas (3)** (commit "donma: goz yerine buz firtinasi cephesi, 1. surume donus"). Sebep: 2. sürüm (New York) çok
    yapay çıktı. "Circular hole" tarifi bilim kurgu bir göz ve ışık sütunu çizdirdi. Buz dalga gibi aktı. İnsanlar ve
    köpek daha donmadan heykel gibi kayarak geldi. 1. sürüm (Londra) daha gerçekçiydi; tek sorunu fıskiyenin kamerayı
    yere indirmesiydi. Göz iki denemede de çalışmadı (biri hortuma, biri bilim kurguya benzedi). Gözden tamamen
    vazgeçildi; tehdit caddeden gelen bir kar ve buz fırtınası cephesi oldu. Bahadır'ın altın kuralı: video asla yapay
    görünmeyecek. Metinler 1. sürüme döndü (insan, O1, O2, F2 = *_V1). Değişenler: açılış "A freezing blizzard front of
    dense, swirling snow and ice rolls down {place} toward the camera, ..." (göz yok, fıskiye yok); F3 "frost wall" yerine
    "blizzard"; stil eki 1. sürüm + "high vantage" + "the blizzard always in frame". Coğrafya (G5 kısa hâli dahil),
    araçlar ve bütün LRU'lar aynı. 2. sürüm metinlerinin hepsi `DONMA_PASIF` *_V2 (açılış, insan, O1, O2, F2, F3, kamera,
    stil eki, olay etiketi, uyarı, zorunlu/yasak, hava satırı, bot ön ekran açıklaması), pasif. Görünen olay adı "❄️ Buz
    fırtınası şehri dondurur" (sadece etiket; `DONMA_EVENT` iç anahtarı, LRU geçmişi ve Notion alanları aynı). Kie öncesi
    zorunlu: "blizzard", "freez", "high vantage", "normal lens", "no blood", "never glossy or CGI" + place; yasak:
    "storm's eye", "circular hole", "fountain", "far below the camera", "pans to follow", "Full action", "Until the last
    frame", "blood-", "corpse", "dead". Onay uyarısı: "⚠️ Gerçekçilik: insanlar ve köpek donmadan önce gerçekten koşuyor mu
    (kaymıyor mu), kan/yara yok mu, kamera yüksekte mi, video yapay görünüyor mu?". Onay/izleme hava satırı
    `DONMA_WEATHER`, bot ön ekranı `DONMA_CONFIRM_DESC`. Zorunlu olay denetimi (`event_fidelity_issues`) iç anahtar
    "Storm's eye freezes the city"nin 2 kökünü arıyor; yeni hikâyede yalnız "free" kalıyordu, her üretim Kie'den önce
    duracaktı. Bahadır onayıyla `_EVENT_SYNONYMS`'e `"stor": {"bliz"}` eklendi (sadece ekleme; normal hatta "stor" kökü
    taşıyan olay yok). 216 kombinasyon: en kısa 202 kelime / 1178 kr, en uzun 214 kelime (G5 + city bus/delivery van + O1
    + F2) / 1232 kr (G5 + delivery van + O1 + F2); yedek kısaltma gerekmedi. 40 tohum: 19 olay + 12 mod diff 0.
  - **15 Kas (4) rafa kalktı.** Donduran fırtına 3 denemeden sonra rafa kalktı. Seedance "insan koşarken donup buz
    heykele dönüşür" sahnesini gerçekçi çizemedi: figürler kaydı ya da donduktan sonra koşmaya devam etti. Göz ve
    fırtına cephesi hortum gibi çizildi. Mod kodda kalıyor, menüde kalabilir, dokunulmadı.
- **15 Kas (4)**: 🌀 Kasırga (YENİ KATEGORİ, `KASIRGA`; commit "yeni kategori: Kasirga (kod hikaye)"). Tek olay "🌀
  Kasırga kıyı kasabasını döver" (iç anahtar `KASIRGA_EVENT` "Hurricane winds batter a coastal town", domain
  `hurricane_disasters`). Bahadır'ın altın kuralı: video asla yapay görünmeyecek; kısa, sade, gerçek görüntülere benzer
  prompt. Odak rüzgâr: hortumla ilgisi yok (huni yok), dev dalga/sel dalgası yok. Yapı `DONMA_FIRTINA` ile aynı: GPT
  yok, hikâye koddan birebir (`hp.kasirga_build_scene`), olay yapılandırılmış havuzda değil (rastgele domain rotasyonu ve
  snapshot'lar değişmesin diye `es.CODE_STORY_FORCE` yolu kullanılmadı; o yol olayın normal havuzda olmasını ister).
  Coğrafya G1-G6 (son 3): Florida, Filipinler, Meksika Karayip, Hindistan, Küba, Japonya. Kişi 4/5, araç pickup truck /
  SUV / small car (son 2), orta O1 (araç devrilir) / O2 (tente + çatı sacı araca), final F1 (karşı evin çatısı) / F2
  (balkon altında palmiye) / F3 (boş reklam panosu), orta/final son 1. Prompt: açılış + insan + orta + final + stil eki
  (eye level, normal lens, rüzgârla sarsılan el, lenste yağmur; "No tornado funnel, no flood waves."). 216 kombinasyon:
  en kısa 156 kelime, en uzun 167 kelime (G1 + pickup truck + O2 + F2), en uzun 971 kr (G3 + pickup truck + O2 + F2).
  Kie öncesi zorunlu: "Hurricane", "sideways rain", "normal lens", "No tornado funnel" + place; yasak (stil ekindeki
  olumsuzlama cümlesi çıkarıldıktan sonra, harf büyüklüğü fark etmez): tornado, funnel, twister, waterspout, surge,
  tsunami, tidal, flood wave, pans to follow, Full action, Until the last frame. Zorunlu olay denetimi açık: "Hurricane
  winds" her açılışta (hurr + wind), eş anlamlı eklenmedi. Bot: kategori menüsünün sonunda (donmanın altında) `uret:ks`
  → `kse` → `ksok`, ✋ Onay Kie'den önce. Notion: kategori Eksenler JSON'unda `kategori` = "Kasırga" (metin), Paylaşımlar
  "Kategori" caption'dan ("Kasırga", seçenek ilk yazımda oluşur); caption tabloları + caption_sim bu olayı tanıyor.
  Testler `tests/test_kasirga.py`; 40 tohum: 19 olay + 13 mod (donma dahil) diff 0 (`OTHERS_SHA256`, ed5a9ab hâli).
- **15 Kas (5)**: 🌀 Kasırga şiddet güncellemesi (commit "kasirga: kategori 5 siddet + saganak + kaos + agac O3 + sabit
  kamera + yeni F2"). SEBEP: ilk kasırga üretimi (Florida, O2 + F2) 7/10 aldı. Çok gerçekçiydi, tentenin pikabın üstüne
  çakılması iyiydi. Ama kasırga hissi yoktu: yağmur hiç çizilmedi, gökyüzü aydınlıktı; palmiyeler hafif eğildi; "heavy
  hand shake" kamerayı sağa sola döndürdü; palmiye finali okunmadı. Bahadır'ın notu: gerçek kasırga videolarında ağaçlar
  kökünden sökülür, çok şiddetli yağmur yağar, tam bir kaos olur. Hedef: gerçekçiliği koruyarak gerçek kasırga şiddeti.
  DEĞİŞİKLİK: açılış "Category 5 hurricane winds and torrential sideways rain ... debris flying everywhere in total
  chaos."; insan cümlesine "one knocked off his feet by a gust"; yeni O3 (kökünden sökülen ağaç park halindeki araca
  çöker; araçlı); yeni F2 (karşıdaki dükkânın ön cephesi kopar); stil eki kamera "the camera stays fixed on the street,
  shaking in the wind", ışık "dark grey sky in pouring rain"; G5 "a Cuban seaside town" ("street" tekrarı düzeldi). Eski
  metinler `hp.KASIRGA_PASIF` (_V1: G5, açılış, insan, F2, kamera, stil eki, Onay kamera satırı, uyarı, hava, bot
  açıklaması, zorunlu liste, vehicle_mids, görünüm metinleri). Kie öncesi zorunlu: "Category 5", "torrential sideways
  rain", "normal lens", "stays fixed on the street", "pouring rain", "No tornado funnel" + place; yasak listeye "heavy
  hand shake" eklendi. Onay kamera satırı "Kamera: hit kamerası (yüksek balkon, normal lens, sabit, rüzgârla sarsılır,
  lenste yağmur)", uyarıya "Sağanak yağmur, karanlık gökyüzü ve kaos var mı?". O1-O3 hepsi araçlı: araç geçmişi her
  üretimde ilerler, Notion `arac` yazılır. 324 kombinasyon: en kısa 174 kelime, en uzun 183 (G1 + pickup truck + O2 + F1
  dahil eşit uzunlukta çok kombinasyon), en uzun 1063 kr (G3 + pickup truck + O2 + F2). Olay kapısı küçük harfe bakmıyor
  ("hurricane winds" geçiyor), eş anlamlı eklenmedi. 40 tohum: diğer 19 olay + 13 mod + kilitli hash diff 0.
- **16 Kas**: 🔥 Ateş hortumu "⭐ Hit kopyası" modu (`HIT_KOPYA_ATES`; commit "ates hortumu: Hit kopyasi modu (4 Kas hit
  promptu birebir)"). SEBEP: ateş hortumu Yaklaşma modundan çıkan video (Portekiz, 16 Kas paylaşımı) zayıf kaldı. Hortum
  uzaktan başladığı için ilk saniyeler boştu. En iyi ateş hortumu (6 Kas paylaşımı, 5 Kas 00:13 üretimi, Notion üretim
  kaydı "Filmed as the truck is swept away", T4+U11, forest_edge, çatı terası) tamamen farklıydı: hortum ilk saniyeden
  kadrajın yarısını dolduran bir dev. KARAR: "Hit kopyası" yöntemi. Hit'in Kie prompt'u (`HIT_PROMPTS[FIRE_TORNADO]`)
  kelimesi kelimesine kullanılır, sadece coğrafya (`{place}`, "into a residential area of {place}") ve araç
  (`{vehicle}`) değişir. GPT çağrılmaz. Yaklaşma modu pasif: butonu menüden kalktı (`bot.APPROACH_MENU = False`), kodu ve
  `ya/yav/yaok` adımları duruyor. NOT: Notion üretim veritabanındaki "Prompt" alanı her üretimin Kie prompt'unu
  saklıyor; gelecekteki hit kopyaları oradan alınacak. Yapı `KASIRGA`/`DONMA_FIRTINA` ile aynı kod-hikâye yolu
  (`hp.hit_kopya_build_scene`, config/structure anahtarı `hit_kopya_ates`, Notion `axes.mod` = `hit_kopya_ates`).
  Coğrafya G1-G6 (Kanada göl kasabası, Avustralya, Portekiz, Kaliforniya, Yunanistan, Şili; son 3, G3 tohumu: ilk 3
  üretimde Portekiz gelmez), araç pickup truck / SUV / delivery van (son 2). Combo `##HK:G*` (olay çifti değil, normal
  hattın T*/U* LRU'su etkilenmez). 18 kombinasyon: en kısa 178 kelime (G4 + SUV), en uzun 180 kelime, en uzun 1059 kr
  (G3 + pickup truck). Kie öncesi zorunlu: "several times taller than the houses", "the tornado filling half the frame",
  "rooftop terrace", "never CGI" + place; yasak: "pans to follow", "Full action", "Until the last frame", "approaches
  from", "in the distance". Olay kapısı eş anlamlı eklemeden geçiyor. Bot: ateş hortumu onay ekranında "⭐ Hit kalıbı"
  yanında "⭐ Hit kopyası" (`uret:hk` → `hkok`), ✋ Onay Kie'den önce; Onay satırları mod, coğrafya, araç, kaynak,
  kelime/karakter, eksenler, tekrar önleme, "⚠️ Hit karşılaştırması". Test `tests/test_hit_kopya_ates.py`; 40 tohum:
  diğer 19 olay + 13 mod + 🌀 Kasırga diff 0 (`OTHERS_SHA256`, 20124a8 hâli).
- **17 Kas**: 🔥 Ateş hortumu "⭐ Hit kopyası": hortum hızlı ilerler (commit "hit kopyasi ates: hortum hizli ilerler
  (sadece hareket)"). SEBEP: Hit kopyası ilk iki üretim (Yunanistan, Kanada): hortum ilk saniyeden büyük ve hortum
  şekli Kanada'da iyi, ama iki videoda da hortum neredeyse yerinde duruyor, ilerlemiyor. Bahadır'ın kararı: SADECE
  hortumun hızlı ilerlemesi düzeltilecek, başka hiçbir şeye dokunulmayacak. Şablonda iki ekleme: açılışa "…residential
  area of {place}, racing fast across the neighborhood, its wide base engulfing the houses."; stil ekinde "A rotating
  funnel of flame with orbiting debris, never a straight plume or explosion." arkasına "The fire tornado keeps moving
  fast the whole time, never standing still." Coğrafya, araç, LRU'lar, olaylar (T4, U11), kamera ve diğer bütün
  cümleler aynen. Eski şablon `hp.HIT_KOPYA_ATES_V1` (`hp.HIT_KOPYA_PASIF`), pasif. Kie öncesi zorunlu listeye "racing
  fast across the neighborhood" ve "never standing still" eklendi, yasak liste aynı. 18 kombinasyon: en kısa 195
  kelime / 1151 kr (G4 + SUV), en uzun 197 kelime / 1169 kr (G3 + pickup truck). 40 tohum: diğer her yerde diff 0.
- **17 Kas (2)**: 🌍 Yer yarılması (YENİ KATEGORİ, `YER_YARILMASI`; 2012 filmi esinli; commit "yeni kategori: Yer
  yarilmasi (kod hikaye)"). Tek olay "🌍 Cadde yarılır" (iç anahtar `YER_YARILMASI_EVENT` "Earthquake fissure splits a
  city avenue", domain `fissure_disasters`). Yapı `KASIRGA` ile aynı: GPT yok, hikâye koddan birebir
  (`hp.yer_yarilmasi_build_scene`), olay normal havuzda değil (Kasırga gibi `es.CODE_STORY_FORCE` yerine kendi sahnesi;
  o yol olayın normal havuzda olmasını ister, havuza eklemek domain rotasyonunu ve snapshot'ları değiştirirdi). Prompt =
  AÇILIŞ + ORTA + FİNAL + STİL, metinler Bahadır'ın talimatından birebir. Coğrafya G1-G6 (son 3): Güney Kaliforniya
  bulvarı, ABD şehir merkezi, Mexico City, São Paulo, Santiago, Japon alışveriş caddesi. Orta O1 (park halindeki
  arabalar uçuruma kayar) / O2 (şehir otobüsü devrilir), final F1 (karşı binanın cephesi çöker) / F2 (caddenin bir
  bölümü araçlarla çöker), orta/final son 1. Araç ve kişi ekseni yok (metinde sabit "Five or six people"). 24
  kombinasyon: en kısa 185 kelime / 1059 kr (G4 + O2 + F2), en uzun 201 kelime (G2 + O2 + F1) / 1120 kr (G2 + O1 + F1).
  Kie öncesi zorunlu: "earthquake fissure", "chasm", "high balcony", "normal lens" + place; yasak (harf büyüklüğü fark
  etmez): tornado, funnel, tsunami, drone, aerial, slow-motion. Zorunlu olay denetimi açık, eş anlamlı gerekmedi (eart +
  fiss + aven her açılışta). Bot: kategori menüsünün sonunda (Kasırga'nın altında) `uret:yy` → `yye` → `yyok`, ✋ Onay
  Kie'den önce; Onay "Mod: Yer yarılması · kod hikâye", G/O/F kodları ve tam prompt. Preflight danışman (prompt
  değişmez). Notion: Eksenler `kategori` = "Yer yarılması", Paylaşımlar "Kategori" caption'dan (seçenek ilk yazımda
  oluşur; #earthquake yasaklı etiket olduğu için kullanılmaz). Testler `tests/test_yer_yarilmasi.py`; 40 tohum: 19 olay
  + 15 mod (Kasırga ve Hit kopyası dahil) diff 0 (`OTHERS_SHA256`, a4d9673 hâli).
  **18 Kas v2 (açık yarık + balkon kilidi):** açılış "has already torn open ... a long, straight chasm ... keeps ripping
  wider" (yarık ilk karede açık, yuvarlak çukur değil düz yarık); stile "The balcony railing stays at the bottom of the
  frame the whole time; the camera never moves forward or tilts down into the chasm." eklendi, ", never hi-vis PPE on
  civilians" çıktı. Eski metinler `YER_YARILMASI_OPENING_V1` / `YER_YARILMASI_TAIL_V1` / `YER_YARILMASI_MODE_LABEL_V1`
  (pasif). Zorunluya + "has already torn open", "long, straight chasm", "balcony railing stays", "never moves forward";
  yasağa + sinkhole, crater, rips open. 24 kombinasyon 210-226 kelime / 1190-1251 kr. Onay "Mod: Yer yarılması · kod
  hikâye (v2: açık yarık + balkon kilidi)". O/F/G ve LRU aynı. Kendi 40 tohum kilidi `YY_SHA256` (v1'e çevrilince
  `YY_V1_SHA256`: fark yalnızca açılış + stil).
  **18 Kas v3 (816dc36):** ilk saniyede yarılma, tek orta O2 (otobüs), tek final F1 (bina); O1/F2 `_PASIF`, v2 `_V2`.
  Tek seçenekte `_yy_pick` LRU atlar (rastgelelik tüketmez, coğrafya seçimi tohum tohum aynı).
  **18 Kas v4 (e0ca7fd, canlı, deploy 04188ff0):** yarık caddeyi yatay (soldan sağa) kameranın önünden keser, kamera
  çaprazdaki köşe binanın çatı terası, tek orta O3 (otobüs fren yapar), tek final F3 (köşe binası kadrajda büyük). v3
  açılış/O2/F1/stil/listeler/etiket/kamera satırı/onay açıklaması/spot `_V3` pasif. Spot (combo + Eksenler) "rooftop
  terrace of a corner building", caption kadraj "teras". 6 kombinasyon 222-227 kelime / 1256-1280 kr. `YY_SHA256`
  14a7c607…, `YY_V3_SHA256` 99c49edd…, `OTHERS_SHA256` 608f98ca… aynen. Testler `.venv` Python'u ile (sistem
  Python'unda telegram yok). Açık: gerçek Telegram üretim testi.
  **25 Kas v5 (AKTİF):** kamera, açılış, stil eki, G1-G6 ve F1 (v4 F3 cümlesi) v4 ile bayt bayt aynı (v4 sabitleri okunur).
  Orta M1 (park halindeki arabalar) / M2 (teslimat kamyonu); M3 (tramvay) yalnız yer metninde tramvay geçen coğrafyada,
  G1-G6'da yok, pasif. Final F1 (köşe binası) / F2 (yaya üst geçidi). Coğrafya menüsü: `yye` (G1-G6 + 🎲) → `yyg:<Gx|r>` →
  `yyok:<Gx|r>`; menü seçimi LRU'ya takılmaz, 🎲 son 3. Orta/final LRU yalnız M*+F* kayıtlarından. v4 silinmedi: config
  `yer_yarilmasi_surum` = "v4" (menüde yok), `YY_SHA256` aynen. 🔍 Ayrıntı'da "Araç: None" yalnız v5'te kalkar (trace
  `no_vehicle_axis`). 24 kombinasyon 206-222 kelime / 1211-1273 kr. Testler `tests/test_yer_yarilmasi_v5.py`, kayıt
  `tests/fixtures/yer_yarilmasi_v5_runs_40.json`. Açık: gerçek Telegram üretim testi.
- **27 Kas**: 💧 Baraj (YENİ KATEGORİ, `BARAJ_*`, kod hikâye v1). Tek olay "💧 Baraj yıkılır" (iç anahtar `BARAJ_EVENT`
  "Dam wall bursts above a town", domain `dam_disasters`). Hikâye koddan birebir, GPT yok, normal havuzda yok (Yer
  yarılması düzeni). Prompt = AÇILIŞ + ORTA + FİNAL + STİL EKİ, metinler Bahadır'ın talimatından birebir (çatı terası,
  baraj kadrajın üst yarısında). Coğrafya menüsü B1-B6 (İsviçre, Norveç, Japonya, Kolombiya, Avusturya, Şili) + 🎲 (son 2
  elenir; menü seçimi LRU'ya takılmaz), orta M1/M2 son 1, final F1-F3 son 1. Bot: `bj` → `bje` → `bjg:<Bx|r>` (onay) →
  `bjok:<Bx|r>`. Yasak (stil eki hariç): explosion, explode, fire, flames, slowly, calm. Notion: üretim kaydı "Olay" =
  "Baraj yıkılır" (`selection["notion_event"]`), Eksenler `kategori` "Baraj" + `cografya`/`orta`/`final`. 🔍 Ayrıntı'da boş
  "Araç" ve "kişi aralığı" basılmaz (`no_vehicle_axis`, `no_people_axis`). 36 kombinasyon, en uzun 175 kelime / 994 kr
  (B1 + M2 + F1). Testler `tests/test_baraj.py`, kayıt `tests/fixtures/baraj_v1_runs_40.json`. Açık: Telegram üretim testi.
- **8 Ara**: 🆕 Yeni menüsü (6 YENİ KATEGORİ, `core/yeni_kategoriler.py`, kod hikâye v1, GPT yok): 🏜 Kum fırtınası
  (`kum_firtinasi`), 🌉 Nehir taşkını ve köprü (`nehir_kopru`), 🧊 Dev dolu fırtınası (`dolu`), 🪨 Falez çöküşü (`falez`),
  🌧 Yağmur bombası (`yagmur_bombasi`), 🌋 Lav patlaması (`lav_patlamasi`; volkan bombaları modu AYNEN, ayrı mod). Ortak
  domain `yeni_disasters`, config `yeni_kategori` + `yeni_kategori_geo`. Prompt: AÇILIŞ / M / F + IŞIK KAMERA ORTAK_EK
  [MOD_EK] SETTING. İskelet K|M|F son 5, K dönüşümlü (art arda aynı K yok), coğrafya son 2 (yalnız 🎲), ışık son 1; geçmiş
  Notion, ❌ İptal sayılmaz. HAT 2 istisnası (bilinçli): yalnız kum K3 benzinlik, nehir K3 dashcam, dolu K2 vitrin yüksek
  değil. Bot: `yk` → `ykm:<kod>` → `ykg:<kod>:<Gx|r>` → `ykok:<kod>:<Gx|r>`. Caption: 6 yeni olay `cap.SHARE_CATEGORY`
  (Notion seçenekleri ilk paylaşımda oluşur). En uzun: lav 215/1275, diğerleri ≤180/1047. Testler
  `tests/test_yeni_kategoriler.py`. Açık: Telegram üretim testleri.
- Coğrafya/araç geçmişi: seçimin zaten okuduğu Notion "Eksenler" kaydından (`axes.mod` + `cografya`/`arac`), yedek süreç
  hafızası. Beat kaydı modun çifti (O*+Y*, A*+F*, K*+L*).
- Onay görüntüsü: `hp.mode_display` → trace + `axes_line`; 1. Seçim / 3. Hikâye / Eksenler gerçek prompt parçalarını gösterir
  (normal yol metni aynı). Sınırlar 230 kelime / 1400 kr; Yaklaşma v2 ve kül bulutu en uzun kombinasyon TAM 230.
- Testler: `tests/test_yaklasma.py`, `tests/test_dalga_24eylul.py`, `tests/test_kul_yaklasma.py` ("tüm kombinasyonlar" testi
  metin uzarsa düşer). Railway logunda pipeline sonrası "Event loop is closed" (httpx aclose) zararsız, dokunulmadı.

## 📋 DEVİR: 11 Kasım (7) dev dalga insan cümleleri + onay metni

Dev dalga I6 ("run for the doorway of a seafront café": dalgaya doğru) PASİF (`es.DISABLED_PEOPLE_LINES`); I1 "{N} pedestrians
run from the wave into the nearest apartment entrance." (önceki kayıt `FALLBACK_PEOPLE_RETIRED[TIDAL]`). Onay metni "son N
üretimin olayları elendi" olayın gerçek tekrar engelini yazar (`trace_format._beat_block`; dev dalga 2).

## 📋 DEVİR: 11 Kasım (6) dev dalga T8 otobüs + dışlama yok + tekrar engeli 2

T8 "the {vehicle} is swept against a parked city bus and pinned there by the current" (çapa otobüs). Dev dalgada aktif
öğeler arasında dışlama yok (4 x 4 = 16 çift). Orta/final tekrar engeli 2 (`RECENT_BEAT_BLOCK_BY_EVENT`; diğer eksenler
aynen): 40 basışta 16 çiftin 16'sı (önceki 4 çiftlik döngü). Açık gözlem: karaya vurur 40 basışta 13 çiftin 4'ü, 4 üretimde
bir aynı sıra (dokunulmadı).

## 📋 DEVİR: 11 Kasım (5) dev dalga orta/final temizliği

Test `tests/test_11kas_3.py` (TestTidalRound5). Sadece dev dalga değişti (40 tohum EK KONTROL). T7 "...is swept into a row
of parked cars and piles up against them", T8 "...is rammed into a ground-floor shopfront and the front wall caves in onto
it" (çapa dükkân), W13 yeni yapısal final, W1 W5 pasif. Final havuzu W10-W13. Dışlama (T8, W11) (T8, W13); (T8, W10) kalktı
(gerekçesi "ev önü" idi, yeni T8 ev değil; kalsaydı T8'in tek eşi kalırdı). Dolgu bağlantısı ("Seconds later, in full view,"
= `es.FALLBACK_TRANSITION`) dev dalgada kapalı (`es.NO_TRANSITION_EVENTS`); başka yerde: çığ orman E6, F4 (dokunulmadı),
`core/caption.py` açıklama şablonu (prompt değil). Onay metninde "son N hikâye GPT'ye verildi" kod hikâyesinde yazılmaz.

## 📋 DEVİR: 11 Kasım (4) kısa hareket cümlesi + 215 tavanı + bütçe dışlamaları geri açıldı

Test `tests/test_11kas_3.py` (TestRound4). `sk.FULL_MOTION` = "Full action from the very first frame to the last."; ateş
hortumu, kül bulutu, dev dalga tavanı 215 / 1400. Bütçe dışlamaları sıfırdan: çift dışlaması yok (`BUDGET_PAIRS_11KAS_3`
boş; önceki liste `_ESKI` kayıt), sadece kül bulutu E + P8 + Q4 / Q8 (`ox.BUDGET_TRIPLES_11KAS_3`). Ateş hortumu T4 / T8
(T4 + U11 dahil) ve dev dalga T8 geri, kül bulutu A + E sırayla. Ateş hortumu insan cümlelerinde "dash" -> "run"
(forest_edge/5 artık forest_edge/1 ile aynı metin). Aynı tür dışlamaları: orman (K2, L9); helikopter (F2, G9) (F6, G3);
karaya vurur (C8, E7); bombalar (R7, T6) (R7, T8) (R8, T8); kül bulutu P7 ile Q1 Q7 Q8. UYGULANMAYAN: orman (K9, L9) ve
helikopter (F2, G6) (spot içinde ortanın tek final eşi kalıyordu). Sığma korumasında alçak mod A kamera hiçbir koşulda yok
(`creative_pipeline`, `pa.LOW` süzgeci).

## 📋 DEVİR: 11 Kasım (3) HEDEF 8 hikâyesi tamamen koddan + devam/hareket cümleleri + bütçe dışlamaları

Kie/GPT çağrısı yok; test `tests/test_11kas_3.py`. HEDEF 8 = orman, helikopter, karaya vurur, bombalar, heyelan köy, ateş
hortumu, kül bulutu, dev dalga. Sel ve Özgürlük Anıtı 40 tohumda aynen; yeni hâl kilit baseline'ı.
- **GPT hikâye çağrısı yok (`es.CODE_STORY_EVENTS`):** dilimler `es.build_fallback` ile (kod yedeğiyle aynı fonksiyon), kaynak
  "Hikâye: kod (birebir)", onay/izde GPT deneme bloğu yok (`trace_format`). Kie reddi sonrası yeniden yazım GPT'siz (aynı
  hikâye). Preflight aynen. Caption adayları yok: başlık/açıklama şablondan (`cap.choose`, ek GPT çağrısı yok).
  `VERBATIM_SLICES` HEDEF 8'de açık (`VERBATIM_OFF_EVENTS` tuple kayıt).
- **2a devam cümlesi** `es.CONTINUATION_LINES` (9-15s'in parçası; 9-15s ve toplam üst sınırı cümle kadar uzun). **2b**
  `sk.FULL_MOTION`, gerçek zaman cümlesinin önünde (`sk.FULL_MOTION_EVENTS`).
- **K_Y3** "always" çıktı, aktif. **Orman** (K9, L7) (K9, L8) dışlı.
- **Tavan:** HEDEF 8'de 205 (karaya vurur 198). **Bütçe dışlamaları** (205'e hiçbir rotasyon kadrajıyla sığmayan; dışlanmasa
  sığma koruması alçak mod A kameraya düşerdi): `es.BUDGET_PAIRS_11KAS_3` (ateş hortumu T4/T8'in tüm eşleri, helikopter
  F6+G2/G8, dev dalga T3+W11/W12, T8+W5/W11/W12) ve `ox.BUDGET_TRIPLES_11KAS_3` (kül bulutu açılış E tüm çiftler: E fiilen
  kapalı; dev dalga C/D). Sonuç: ateş hortumu 4-9s'te fiilen T2, T7; dev dalga T2, T3, T7 (Bahadır kararı bekliyor).

## 📋 DEVİR: 11 Kasım (2) 6 kilitli olay bilerek değişti + kül bulutu / dev dalga kararları + birebir insan ekseni

Kie/GPT çağrısı yok; test `tests/test_11kas_2.py`. Bahadır onayıyla orman, helikopter, karaya vurur, bombalar, heyelan köy, ateş
hortumu + kül bulutu, dev dalga değişti; sel (3249de8) ve Özgürlük Anıtı 40 tohumda bayt bayt aynı. Yeni hâl kilit baseline'ı
(`tests/fixtures/locked_prompts_40.json`, `tests/snapshots/prompts_baseline.json`). Rapor: `reports/havuz_denetim_2026-11-11b.md`.
- **Dünkü 4 karar:** kül bulutu A + E sırayla (aynen); Q5 "blasts" -> "slams", `KNOWN_HITS`'ten çıktı; dev dalga T5 pasif;
  K_V ve K_R1-K_R3'e "the camera stays fixed, never descending," (sözlükte "never pans" kalır).
- **Birebir kadraj (spottan bağımsız, yerli kadrajlarla döner; `fx.VERBATIM_FRAMES`, `fx.VERBATIM_WITH_NATIVE`):** orman
  K_O3, helikopter K_H3, bombalar K_B3 (bombalar kalıbı, ortam metni yerinde; `{street}`). Metin ön planı ve kuyruğu içerir:
  `fx.FULL_TEXT_FRAMES`. Heyelan köy **K_Y3 EKLENMEDİ**: "always in frame" kelime kapısına takıldı, metin pasif
  (`fx.PASSIVE_VERBATIM_FRAMES`, açmak: kümeden çıkar).
- **Pasif kadraj:** orman tepe @ Embankment (+ yaprak) ve köy teras @ basamaklar: `fx.RETIRED_CAMERA_SPOTS` (spotlar sahne
  olarak aktif). Köy tepe yaprak ön planı: `fx.PASSIVE_FG`. "lib:tepe" (orman) ve "lib:çatı" (köy): hiç rotasyonda olmayan
  kütüphane kadrajları koruma yoluyla gelmesin.
- **Pasif beat:** orman K1 K5 L3; helikopter F3 G1 G5; karaya vurur C2 C5 E4 E5; bombalar R3 T7; köy K2 K4 L3 L6; ateş
  hortumu T1. **Yeni:** orman L8 L9; helikopter G8 G9; karaya vurur C7, C8 (Bahadır'ın "C6"sı: C6 kimliği 4 Eki'de çıkarılan
  maddenin; "scatters" kapıya takıldı, yedek ifade "throws the pieces into the street"), E8; ateş hortumu T8 (`_FIRE_TOR_OVER`
  + "unless"). Aynı yapı dışlamaları: orman (K7/K8, L8); helikopter (F2, G8) (F4, G8) (F4, G9); karaya vurur (C8, E1)
  (C7, E8); ateş hortumu (T8, U2) sığmıyor. Bombalar R1/R2 -> T2/T9 yok kuralı zaten dışlamalarda (testli).
- **İnsan cümlesi birebir (orman, helikopter, karaya vurur, bombalar, köy):** `es.PEOPLE_ONLY_VERBATIM_EVENTS`; 4-9s/9-15s
  GPT'de kalır (VERBATIM kapalı), 0-4s seçilen cümle (LRU, hepsi ana öğe). Önceki havuzlar `FALLBACK_PEOPLE_RETIRED`.
  "below the camera" cümleleri `es.CAMERA_EXEMPT_EVENTS` (sadece kod cümlesi muaf). Köyde çamur dokulu hâl de birebir
  (`es.verbatim_people_forms`).
- **Tavan (olay bazlı, ölçülen en büyük):** orman 194, helikopter 182 (hikâye 40-81), bombalar 182, köy 179, dev dalga 188;
  karaya vurur ve ateş hortumu 175 aynen; kül bulutu 205 (K_V 210'a çıkan birkaç kombinasyonda sığma koruması yerli kadraja
  geçer). Köy ve helikopter `es.BEAT_BLOCK_FALLBACK_EVENTS`'te (çıkmazda derinlik 1). Karaya vurur D + E8 bütçe dışlaması.

## 📋 DEVİR: 11 Kasım kül bulutu yeniden tasarım + dev dalga yüksek kadraj + cephe pasif + kilitli 8 denetim

Kie/GPT çağrısı yok; test `tests/test_11kas.py`. Kilitli 8 olay 40 tohumda fark 0; 40 tohum EK KONTROL'de sadece kül bulutu ve
dev dalga değişti (cephe yangını aktif listeden çıktı, promptları bayt bayt aynı). Rapor: `reports/havuz_denetim_2026-11-11.md`
(betik `scripts/havuz_denetim.py`, salt okuma).
- **Hit kuralı:** pasife alınacak her öğe Notion Paylaşımlar (100K+) + üretim kayıtlarıyla eşlendi. Hit'te kullanılanlar
  pasife alınmadı: kül bulutu açılış A, yamaç ve çatı terası kadrajı, P2, Q5; dev dalga T5 (13 Eki 247K adayı, karar Bahadır'da).
- **Kül bulutu:** açılış E birebir (`ox.OPENINGS`), B C D pasif, rotasyon A + E (`pa.PRIMARY`). Kadraj K_V birebir
  (`fx.VERBATIM_FRAMES`; yerli hit kadrajlarla birlikte, `fx.VERBATIM_WITH_NATIVE`), balkon pasif (`pa.PASSIVE_SPOTS`).
  4-9s P7 P8 birebir (ana öğe), P1 P3 P5 pasif (bulutu zaten kasabanın içinde gösteriyordu). Ortamlar `sk.PYRO_ENV_TEXTS`
  "right at the foot of the volcano" (bombalar aynen; K_V Setting satırında bu ek yok). Kelime kapısı sadece kül bulutu:
  `gate.EVENT_BANNED_TERMS`, `es.PYRO_GPT_BANNED`; Q5 "blasts" `KNOWN_HITS`'te. Tavan 205 / 1400, hikâye 40-92.
- **Dev dalga:** kadraj K_R1-K_R3 birebir, spottan bağımsız, ön plan kadraja bağlı (parapet / pencere / teras korkuluğu);
  balkon ve teras rotasyonda değil (SPOT_FRAME'de durur). 9-15s W10-W12 yapısal final (ana öğe), W3 W4 pasif. İnsan I7-I9
  birebir (`{N}` önekiyle), I2 pasif (`es.DISABLED_PEOPLE_LINES`), kanıtlı I1 I7 I8 I9 (`es.PEOPLE_AXIS_PROVEN_BY_EVENT`).
  GPT kapısı "inland" (`es.VAGUE_TARGET_GPT_BANNED_BY_EVENT`). Rotasyon dışı açılış C/D için bütçe dışlaması
  (`ox.BUDGET_CONFLICTS`; üretim davranışı aynı).
- **Cephe yangını:** `sk.DISABLED_EVENTS` (menüde ve otomatik seçimde yok; kod, havuz, testler yerinde).
- `scripts/prompt_rules.py` K3 sabitlik sözlüğüne "never pans" eklendi (birebir kadrajlar "the camera never pans, turns or follows").

## 📋 DEVİR: 6 Kasım (2) kalan havuz temizliği

Kie/GPT çağrısı yok; test `tests/test_havuz_6kas_2.py`. Kilitli 8 olay ve izin listesi dışındaki tüm olaylar 40 tohumda bayt bayt aynı.
- **Pasif:** kül bulutu P6 Q6, meteor W2, dev dalga T1 + açılış B, sokak heyelanı H3, yamaç heyelanı R3 R6, marina Z7, cadde açılış B.
- **Sokak H4 AKTİF (Bahadır kararı):** H6 bütün aktif M beatleriyle dışlı, gerçekte seçilemiyor. H4 de pasif olsa 4-9s'te gerçek havuz 3 olurdu (en az 4 kuralı). Cadde P4 ve P6 aktif (Bahadır kararı).
- **Yeni, DENEME (`es.TRIAL_BEATS`):** kül bulutu Q7 Q8, meteor W5 W6. Aynı yapı kuralı: (P3,Q7) (P6,Q7) (P1,Q8) (P5,Q8) (W6,X4); Q7 çatı terası ve balkonda yok. `METEOR_DAMAGE`'a "blasts" eklendi (W5 birebir metni kapıdan geçsin diye).
- **Ortam:** kül bulutu pastel_town `sk.PYRO_ENV_TEXTS` kopyası ("a street of colorful painted stucco houses with balconies"), bombalar kilitli olduğu için `sk.VOLC_ENVS` aynen; metin her zaman `sk.volc_env_text(event, name)` ile okunur. Sokak B "stucco", cephe E "brick".
- **Kamera:** `sk.NEVER_PANS_EVENTS` (cephe, sokak, yamaç, marina, cadde) "the camera never pans, turns or follows". Değişim olay bazlı (`style_suffix`): şablon ortak, kilitli olaylarda "always in frame" aynen.
- **Dev dalga rotasyonu:** B koruma harfiydi (`pa.GUARD`); şimdi rotasyonda sadece A var, C ve D havuzda ama seçilmiyor (Bahadır kararı: A ile devam).
- **Aday tükenmesi:** dev dalga ve sokak `es.BEAT_BLOCK_FALLBACK_EVENTS`'e girdi (çıkmazda derinlik 1, aday varken seçim aynı).
- **Kelime kapısı `KNOWN_HITS` 16 kayıt:** 12 deprem/çığ + sokak H4, cadde P4, P6 (2).

---

## 📋 DEVİR: 6 Kasım kilit (8 olay) + havuz temizliği + kelime kapısı + kül bulutu insan ekseni

Kie/GPT çağrısı yok; test `tests/test_kilit_6kas.py`, `tests/test_pool_word_gate.py`.
- **KİLİT 8 olay** (`es.LOCKED_EVENTS`): orman yangını, helikopter, hortum karaya vurur, volkan bombaları, heyelan köy,
  Caddelerde ani sel, Özgürlük Anıtı, Ateş hortumu. Kilit = 40 tohum özeti `tests/fixtures/locked_prompts_40.json`
  (`scripts/locked_prompts.py check`; `write` sadece Bahadır onayıyla). `es.VERBATIM_OFF_EVENTS` ilk 5 olay: VERBATIM
  bayrağı artık kilit listesinden AYRI (sel, anıt, ateş hortumu kilitli ama VERBATIM açık).
- **Sel 3249de8 hâline döndü** (4 Kas 02:00, 8/10): 40 tohumda bayt bayt aynı (kaynak ağacı ayrı çıkarılıp ölçüldü). 4 Kas
  eklentileri PASİF, silinmedi: `es.FLOOD_STORIES` H1-H5 (`es.STORY_AXIS` boş), `es.FLOOD_4KAS_PASSIVE_TEXTS`, `_WATER`,
  `_PAIRS`, `_LIMITS` (215). Kapı `flood_people_loss_issues` çağrılmıyor. Sel 0-4s insan cümlesini yine GPT yazar. Tek
  istisna A1 ({vehicle} boşluğu: Seçim satırı ve GPT mesajı; prompt farkı yok).
- **Pasif** (`es.DISABLED_BEATS`): ateş hortumu T5 T6 U6 U10 (kilitten önce), kül bulutu Q2, dev dalga W9, marina Y5, cadde P5 P7.
- **Bahadır kararıyla aktif:** cadde P6 (17 Eki 684K hiti, notion_runs satır 1275), meteor W2 (bu tur; 4-9s'te 3 öğe). Ateş
  hortumu T4 + U11 (5 Kas 9/10) seçilebilir.
- **Kül bulutu aday kuralı:** Q2 pasifken çatı terası ve balkonda 9-15s Q1 Q4 Q5; `BEAT_BLOCK_FALLBACK_EVENTS`'te (aday bitince
  derinlik 1, normal akış aynı; testli).
- **Dev dalga kamera:** `sk.TIDAL_FRAME_NEW` "the camera never pans, turns or follows" (`camera_rules`; tehdit metni sadece
  dev dalgada, şablon ortak değil).
- **Kelime kapısı** `core/pool_word_gate.py`: kilitsiz aktif havuz metinleri (kilit cümle, açılış, beat, ortam, stil eki).
  Bugünkü takılmalar `KNOWN_HITS` (dokunulmadı); yeni takılma testi kırar. "the camera never pans, turns or follows" tam
  ifadesi `ALLOWED_PHRASES`'te (içinde "follows" var ama takibi yasaklıyor). Takılan kayıtlar ve diğer kameralardaki "always in frame" ayrı tur kararı.
- **Kül bulutu insan ekseni:** P1-P3 birebir (`es.VERBATIM_PEOPLE_EVENTS`), hepsi DENEME; önceki havuz `FALLBACK_PEOPLE_RETIRED`.
- **Ateş hortumu iyi video:** `tests/fixtures/fire_tornado_good_videos.json` (5 Kas 00:13, T4+U11, forest_edge, çatı terası, 9/10).
- Hit verisi sınırı: `notion_runs.json` 31 Eki'ye, `paylasimlar_snapshot.json` 20 Eki'ye kadar; paylaşım ile üretim arasında
  doğrudan bağ yok (tarih, nokta, açıklama metniyle eşlendi).

## 📋 DEVİR: 4 Kasım (4) 🗽 Özgürlük Anıtı kadraj + 4-9s araç düzeltmesi

Kie/GPT çağrısı yok; test `tests/test_ozgurluk_kadraj_4kas.py` (KİLİT: B4, B6, K3 pasif; K1 kanıtlı; mutasyon
testleriyle). Sebep: 04:56 videosu 3/10 (K3 + B4 + C1): hortum karaya ~11. sn'de ulaştı, 4-9s'te itilen sedan suda
tekneye dönüştü; K3 alçak, yan bakıyor, cam korkuluk kadrajı kapatıyor. Kayıt `tests/fixtures/liberty_good_videos.json`
(`bad_videos`). Kilitli 5 ve diğer 14 olay 40 tohumda fark 0; baseline'da sadece anıt değişti.
- **4-9s'te araç yok:** B4, B6 PASİF (`es.DISABLED_BEATS`). Aktif 4-9s B1 B2 B3 B5; araç sadece 9-15s'te (C3 kamyon,
  C6 sedan yalnız B5 ile). (B4, C6), (B6, C3) dışlamaları boşta, kayıtta. 15 çift. Küçük havuz 3 derinlikte bazı
  sıralarda adayı bitirdiği için anıt `es.BEAT_BLOCK_FALLBACK_EVENTS`'te (aday kalmazsa 1'e düşer; normal akış aynı).
- **Kadraj:** K1 KANITLI (`pa.PROVEN_SPOTS`), K2 DENEME (`pa.EXTRA_TRIALS["spot"]`: en fazla %20, art arda yok), K3
  PASİF (`pa.PASSIVE_SPOTS`; silinmedi). Seçim `cp._proven_spot` (meteorla aynı yol). OZGURLUK_DOGRULAMA açık; sadece
  beat/insan eksenini eşitler, kadrajı etkilemez. 5×100 üretimde K1 %80-84, art arda K2 0.
- Bilinen (dokunulmadı): sel baseline'ı seed 10/12'de HEAD kodundan farklı (a39d616 (V11, D18) dışlaması sonrası
  yenilenmemiş); bu değişiklikten değil.

## 📋 DEVİR: 4 Kasım sel hikâye ekseni + 🗽 Özgürlük Anıtı hortumu

Kie/GPT çağrısı yok; test `tests/test_sel_ozgurluk_4kas.py`. Kilitli 5 olay 40 tohumda fark 0; baseline'da sadece sel,
dev dalga (prompt aynı, hikâye kaynağı etiketi) ve yeni olay değişti.
- **A1** `{vehicle}` boşluğu: `beat_text(... slice_3 ...)` araçsız çağrılıyordu (Onay "Seçim" satırı, GPT mesajı, kapı
  havuzu). Sadece sel D13/D18'de etkiliydi (kilitli olaylarda 9-15s'te araç yok). Kod yedeği / VERBATIM zaten doluydu.
- **A2** (V1, D13) dışlı; (V12, D13) 3 Kas'tan beri dışlı.
- **A3/A4** 0-4s insan cümlesi VERBATIM (`es.VERBATIM_PEOPLE_EVENTS`: sel, dev dalga, anıt; `spec["people_line"]`). Selde
  `es.FLOOD_STORIES` H1-H5 (kısa hâl, Bahadır 4 Kas (2)): a 0-4s, b 4-9s sonu, c 9-15s sonu. I1-I6 pasif, selde kişi sayısı
  ekseni yok (`SLICE_RULES[FLOOD] = []`, eskisi `SLICE_RULES_RETIRED`), eksen anahtarı "insan" = H1-H5. Kapı
  `es.flood_people_loss_issues`. Koddan gelen "camera" b kuralından muaf (`es.CAMERA_EXEMPT_EVENTS`).
- **A5** su 4-9s "…and races toward the camera."; D10 D12 D13 D14 D17 D18 "right below the camera". D15/D16, D5 ve pasifler aynı.
- **A6** sel tavanı 215, karakter 1400, 4-9s 43, 9-15s 45, hikâye 40-116. 4 Kas (2/3): D14, D18 kısaldı; V11 yeni metin
  ("swept up onto the sidewalk and slammed against a stone wall", dükkân dışlamaları kalktı). Bütçe dışlaması kalan:
  (V9, D13), (V9, D12); ayrıca (V2, D13) aynı araç iki kez. Aktif çift 38 (V11 8, D14 5, D18 5).
- **B** `es.LIBERTY` "Tornado tears past the Statue of Liberty into Battery Park" (Hortum menüsünde sona eklendi). Veri
  karaya vurur'dan ayrı. `es.OZGURLUK_DOGRULAMA` açık (eşit LRU, hepsi deneme; sadece Bahadır kapatır). Havuz B1-B6 /
  C1 C2 C3 C4 C6 (B4, B6 yeni metinle; ilk hâlleri `es.LIBERTY_RETIRED_TEXTS`), C5 puan → `es.LIBERTY_HELD_BEATS`.
  Dışlı: (B4, C6), (B6, C3), (B2, C1); 27 çift. Kadraj K1-K3 kendi noktası
  (`fx.OWN_SPOT_ONLY`), ışık L1-L3 birebir Setting satırında, ortam kısa hâl (Bahadır kararı), tavan 205, hikâye 40-85.
  Kapı `es.liberty_gate_issues`.

## 📋 DEVİR: 3 Kasım toplu düzeltme (kilit kuralı + 8 aşama)

Kie/GPT çağrısı yok; doğrulama offline (sahte GPT, snapshot, unit test: `tests/test_toplu_3kas.py`).
- **KİLİT:** kanıtlanmış 5 olay (`es.LOCKED_EVENTS`: orman yangını, helikopter, hortum karaya vurur, volkan bombaları,
  heyelan köy) prompt_snapshot farkı 0 (20 ve 40 tohum). Bu olaylara pasif/deneme/insan ekseni eklenmez (testli).
- **1 Birebir dilim** (`es.VERBATIM_SLICES`, kilitsiz olaylarda AÇIK, kilitli 5 olayda KAPALI: GPT dilimi HEAD'deki
  gibi): 4-9s ve 9-15s seçilen beat'in kod metninden
  (`fallback_beat_slice`) kelimesi kelimesine; GPT'nin slice_2/slice_3'ü atılır (denemede `gpt_slices` olarak kayıtlı),
  GPT sadece 0-4s insan cümlesini yazar. Son denetim `verbatim_slice` ile doğrular. System prompt değişmedi. GPT
  metnini sınayan eski test modülleri bayrağı modül boyunca kapatır (setUpModule), birebir yol test_toplu_3kas'ta.
- **2 Zayıf öğeler pasif** (`es.DISABLED_BEATS`): sel D2, D4, V4; dev dalga W2, W6, W8, T6; cephe N4, M6 (cephede artık
  `uses_vehicle` pasif beat'i saymaz). Yeni DENEME öğeler (`es.TRIAL_BEATS`, en fazla %20, art arda yok): sel D10, dev
  dalga W9, cephe N7 ve M12 (park hâlindeki araç alevler içinde; araç ekseni geri geldi).
- **3 İnsan ekseni** sel + dev dalga (`es.PEOPLE_AXIS_EVENTS`, eksen "insan" I1-I6): selde kişi kuralı ve 3-6 kişi;
  I1-I2 KANITLI (eski kalıp), I3-I6 DENEME. Eski havuzlar `es.FALLBACK_PEOPLE_RETIRED`.
- **4 Kapı ekleri** (`es.gpt_added_issues`, havuz/kilit/kod yedeği muaf): rolling away / before rolling / as it rolls /
  lifted effortlessly, bombardment / obliterat / fiery hail / fiery downfall, insan + dash, danger / threat / safety, ses
  ekleri (roar, thunder, crash sound, scream, echo, hiss). Dev dalga "on top of the seawall" kamera noktası pasif
  (`fx.RETIRED_CAMERA_SPOTS`).
- **5 Çamur seli kilit cümlesi** (A): "...is already bursting down the drenched steep street in pouring rain."
- **6 Meteor**: K4 "Rooftop terrace of a modern seafront building", O5, ışık "clear early-morning light" DENEME
  (`pa.EXTRA_TRIALS`; koruma+deneme toplam %20, art arda yok). İnsanlar kıyı yolu/promenat/teraslarda (`es._MET_NEAR`,
  GPT satırı "on the coastal road and terraces right below"). Kapı `es.meteor_cgi_issues` (spiky, column of water, frozen
  trail, wall of white; drift/pan/tilt/follow; kilit cümle muaf DEĞİL).
- **7 Deprem**: "Eski sokak" olayı pasif (`sk.DISABLED_EVENTS`), eski taş şehirler pasif (`es.EQ_PASSIVE_CITIES`),
  yeni modern şehir/sokak DENEME (`es.EQ_TRIAL_VALUES`).
- **8**: menü eşlemesi doğru. 🚢 Kruvaziyer ve 🏖️ Plaj & Sahil PASİF (`sk.CAMERA_RULE_DISABLED_DOMAINS`: 6 olayın
  kamerası göz hizası + takip). Tersane pasif. Meteor GPT satırı ("on the coastal road and terraces right below")
  sadece meteorda; diğer olayların satırı HEAD ile aynı (`tests/fixtures/people_line_head.json`), sel Aşama 3 ile yeni.
- Kilitli olayların zayıf öğeleri (helikopter G7, bombalar T5, orman L4) dokunulmadı; L4 9 Eki 21:52 K5+L4 üretiminde
  (orman paylaşımının tek tamamlanmış üretimi), G7 hiç üretilmedi, T5 üretildi (13 Eki) ama paylaşılmadı.

## 📋 DEVİR: Kanıtlı formül kuralı + üretim günü düzeltmeleri (31 Eki 2026, üçüncü tur)

Ders: hit formül (açılış A + orijinal kamera) 9/10; 21 Eki sonrası denenmemiş seçenekler (pencere, volkan açılış D +
şafak, orman açılış C) sorun çıkardı.
- **`core/proven_axes.py`**: KANITLI = 21 Eki öncesi orijinal değerler + paylaşılan videoda kullanılanlar (Notion
  Paylaşımlar ↔ üretim "Eksenler"; eşleme modül başında). Rotasyon sadece KANITLI; DENEME kodda kalır. Eksende KANITLI
  2'den azsa `GUARD` (gerekçeli) ya da kadraj/ön planda en az riskli deneme 2'ye tamamlar. Pencere ve volkan açılış D
  hiçbir zaman. `ROTATION_ON = False` eski davranış (sadece mekanik testleri). Bağlantılar: `opening_axis.choose`,
  `scene_env.choose_env`, `frame_axis.choose_frame`, `creative_pipeline` (ışık, volkan/meteor noktası, meteor ortamı,
  K5 sığma koruması önce rotasyon). LRU derinliği rotasyondaki seçenek sayısıyla (2 seçenekte son 1).
- **Volkan hit:** bombalar 10 Eki (çatı, hava "ash-grey ... plume"), kül bulutu 13 Eki 11:23 (yamaç terası, korkuluk).
  Nokta = kadraj: bombalar çatı + balkon (18 Eki paylaşımı), kül bulutu yamaç + çatı (25 Eki paylaşımı). Hit'te
  "bombs" var (kilit cümle): "volcanic bomb" ifadesine dokunulmadı.
- **GPT kapısı ekleri** (`es.gpt_added_issues`): scramble (insan), volkan kökleri, insan yönü (heyelan/sel/dalga), ses,
  soyut final, helikopter suyu, araç hareketi. Seçilen beat/kilit/açılış metni ve kod yedeğinin insan cümlesi muaf.
- **Finaller:** heyelan M3 (minibüs evin önüne, nesne ev), M4 (köşe dükkânı); cephe N1 (çatı çöker); helikopter F5
  (güverte). (H6,M3) benzer, (H6,M4) (H4,M4) bütçe dışlandı. Helikopter su tarifi "falling sheet" (kilit, B/C, F1/F2/G2/G7).
- **Spot-ortam:** cephe kamerası "the tower" -> "the burning building"; açılış D cephe C/E ortamında seçilmez.
- **31 Eki (4) yüksek-sabit kamera kuralı kanıtlı/deneme kuralının ÜSTÜNDE:** AB noktalarının mod A eski cümlesi
  (eye level / normal lens / pans to follow / "the camera follows the ...") `proven_axes.LOW`: hiçbir rotasyonda,
  korumada, son çarede yok. 3M orman yangını hit'inin kamerası da buydu (balkon, eye level, pans to follow). Aynı noktanın
  mod B'si KANITLI. Koruma payı %20 (`GUARD_SHARE`), helikopter G1/G2/G5 deneme finali %10 (`es.TRIAL_FINALS`).

## 📋 DEVİR: GPT kapısı, hortum E5, volkan R9, kamera-ortam tutarlılığı (31 Eki 2026)

31 Eki Onay bulguları (GPT kapıdan geçti ama zayıf yazdı) için koddaki kapılar; GPT'ye yeni hint yok, geri bildirim
mekanizması aynı (`es.gpt_quality_issues`, `slice_issues` içinde; GPT çıktısı ve kod yedeği aynı denetim):
- **Çapa** (`es.BEAT_ANCHORS`): K9 araçlı olduğu için yumuşak kapının nesnesi araçtı ("burning house" denetlenmiyordu;
  eski sıkı grup `_FIRE_HOUSE` de "roof" içeriyor). Birleşik hedefli 11 beat'e çapa: sel V6/V8, gelgit T8, çamur H6,
  köy L6, marina Y3, cadde P5/P7, orman K8/K9, bombalar R9. Gelgit T4 ("roof of a parked car") çapasız: hedef araç terimiyle çakışır.
- **Yangın kökleri** (`es.FIRE_BANNED_ROOTS`: torrent, disintegrat, explod) dört yangın olayında. Havuz/kilit/açılış/ortam/yedek metinlerinde yok.
- **İnsan + scatter** (`es.people_scatter`): tüm olaylar; enkaz cümleleri serbest. Yedek insan cümlelerindeki 5 "scatter" -> "flee".
- **Uydurma araç hareketi** (`es.invented_vehicle_moves`): ayrılma/yuvarlanma; havuzda aynı gruptan fiil varsa serbest (eş anlamlı).
  Son 15 Onay'da 1 red (bombalar T9 "rolls downhill"), yanlış red 0; 100 hikâyede ilk sürümün tek yanlış reddi (ateş hortumu T7) grupla kalktı.
- **Havuz:** karaya vurur E5 plaj büfesi (koruması kalktı), bombalar R9 köşe dükkânı (19 kelime, testte istisna; nesne grubu duvar, dükkân çapada).
- **Kamera nötr:** volkan "above the houses" / "a house balcony", orman+helikopter set "above the road", karaya vurur çatı "above the
  waterfront", meteor K3 "above the coast". Kalan yerleşim çelişkileri kilit/açılış/havuz metninde (rapor; dokunulmadı).

## 📋 DEVİR: ☄️ Meteor (4): O4 pasif, K2 villa terası, ön planda yüksek bina yok, X3 (29 Eki 2026)

2. test videosu: kameranın yanındaki dev kule ve O4'ün yüksek binaları sebepsiz yer/şekil değiştirdi. O4 pasif
(`es.METEOR_RETIRED_ENVS`); K2 "High terrace of a seafront villa" (kadraj tipi balkon); meteorda ön plan cümlesi
`sk.METEOR_NO_FACE` ("no person, face or tall building close to the camera"; diğer olaylar aynı). X3 "knocking over" ile
havuzda. Bahadır kararı: W2+X1 dışlandı (yeni ön plan cümlesiyle O1 + öğle/kapalı ışıkta 205'i 1 kelime aşıyordu). 9 çift,
972 kombinasyon, sığmayan 0.

## 📋 DEVİR: ☄️ Meteor (3): yeni W2/W3/X1, tavan 205 (29 Eki 2026)

Bahadır kararları: meteor tavanı 195 -> 202 -> 205 (202'de 1008 kombinasyonun 204'ü 1-3 kelime aşıyordu; 205'te 0).
W2, W3, X1, X3 yeni metin; X3 yine havuza girmedi ("knocking down" hasar listesinde yok, listede "knock over"). X1 için
temas listesine "kiosk" eklendi (plaj büfesi yapı; "beach bar" gibi). Dışlanan çiftler (aynı nesne): W2+X2 araba, W3+X4
şezlong. Seçilebilir 7 çift: W1+X1, W1+X2, W1+X4, W2+X1, W2+X4, W3+X1, W3+X2. Aşağıdaki (2) notunun "push edilmedi"
durumu bu turla kapandı.

## 📋 DEVİR: ☄️ Meteor (2): tek çarpma zinciri, tsunami yasağı, kalıcı hasar (29 Eki 2026, PUSH EDİLMEDİ)

Yerel dal `meteor-2-bekliyor` (main'e gitmedi; canlı hâlâ 285c4c0). Sebep: Bahadır'ın kuralı "195'e sığmayan kombinasyon
olursa push etme". Kamera kuyruğu birebir ("the camera stays fixed on the bay, never tilting down or descending";
ortak kısaltma `_FIXED_ON` "on the bay"i silmesin diye muaf) ve tek kural cümlesiyle (`sk.METEOR_RULE`) stil eki 125-129
kelime; hikâye en az 70 (kilit 33 + insan 6 + W 15 + X 16). 195'te kod yedeği HİÇBİR kombinasyona sığmıyor (en kısa 198);
tavan 202 olursa 288/288 sığıyor ve son denetimden geçiyor (karakter en fazla 1196).
- Havuz: W1 / X2, X4 (2 çift). Havuza girmeyen (`es.METEOR_HELD_BEATS`): W2, X1 hasar fiili yok (engulfs, crashes/pours
  listede değil); W3 "awnings", X3 "fences" kalıcı lintte ince hedef. Puanların hepsi ≥3. Eski M/N havuzu RETIRED_BEATS'te;
  dalga bayrağı ve DISABLED_BEATS meteor kaydı kalktı.
- Kapılar (GPT ve kod yedeği): `meteor_one_impact` (rain, shower, fragment, debris, ember, fireball, meteors, meteorite,
  second, another, streak, chunk, falling rock), `meteor_no_tsunami`, `meteor_white_water`, `meteor_damage`,
  `meteor_objects` (`es.METEOR_OBJECT_GATES`). Eski iki GPT cümlesi ret alıyor (test).
- Sınırlar olaya göre: `es.PROMPT_WORDS_BY_EVENT` (meteor 195), `es.CONSTRAINTS_BY_EVENT` (11), diğerleri 175 / 8 / 1400.
- Karar bekleyen: meteor tavanı 202 (tek satır) ya da metin kısaltma; W2/W3/X1/X3 için yeni metin.

---

## 📋 DEVİR: ☄️ Meteor + deniz kategorileri pasif + helikopter kadrajı (29 Eki 2026)

Kie ve gerçek GPT çağrısı yok (kuru deneme de yok). Meteor dışındaki aktif olayların promptu önce/sonra birebir aynı
(`scripts/prompt_snapshot.py diff`: sadece helikopter kamera cümlesi ve yeni Meteor).

**Deniz kategorileri pasif:** ⛴️ Feribot, 🏗️ Tersane, ⛵ Marina & Yat Telegram menüsünde yok, eski düğmesi seçilemez,
rastgele kategori seçimine girmez (`sk.SEA_CATEGORIES_ACTIVE = False`, `sk.DISABLED_DOMAINS`). Kod, havuzlar, iskeletler,
testler yerinde. Açmak: `SEA_CATEGORIES_ACTIVE = True`. 🚢 Kruvaziyer aktif. Menü sıra numaraları değişmedi
(`bot.DOMAIN_KEYS` tüm kategoriler; Meteor sona eklendi).

**Helikopter kadrajı:** sadece yamaç evinin çatı terası ya da yüksek balkon (set/tepe kadrajı ve balkon mod A çıktı).
Cümle `fx.helicopter_camera`: "high wide view of the neighborhood and the wall of flames together, the helicopter large
and close in frame, never a distant dot; ... the camera stays fixed, never descending, empty foreground". "eye level",
"normal lens", "pans to follow" yok. Ön plan ekseni yok. Hikâye, beat, ortam seçimleri aynı (snapshot: 20/20 tohumda
sadece kamera cümlesi değişti, en uzun prompt 174). Hortum karaya vurur: tüm kadrajlar zaten yüksekti, dokunulmadı.

**☄️ Meteor (TASLAK)** `Meteor slams into the sea off the coast`, kategori `meteor_disasters`, menüde "☄️ Meteor" →
"☄️ Denize dev meteor düşer". Kilit cümle (33 kelime), kadraj K1-K3 (= kamera noktası, ödünç/kütüphane/ön plan yok,
`fx.OWN_SPOT_ONLY`), ortam O1-O4 (`es.METEOR_ENVS`), ışık 3 (`sk.METEOR_WEATHER`) Bahadır'ın metni birebir; her eksende son
2 tekrar etmez (Notion "Eksenler"). Kamera kuyruğuna Bahadır kararıyla "the camera stays fixed, never descending" eklendi
(K3 kuralı). Stil eki: Setting satırı + ENV_GUARDRAILS + gerçek zaman + yazı/tabela yok (8 kısıt), 95-99 kelime.
Hikâye 40-75, prompt en fazla 175, kişi 3-6, insanlar aşağıdaki sokakta (`_AVA_NEAR_RULE`). Araç yok.
- **Ek kural (puanlama):** 6 ölçütte 3'ün altındaki madde havuzda yok: M3, M4, M5, N4, N5 (`es.METEOR_HELD_BEATS`, puan +
  gerekçe). Havuz: M1, M2, M6 / N1, N2, N3, N6 (`es.METEOR_BEAT_SCORES`). Durağan fiil (`es.METEOR_STATIC`: billow, drift,
  rolls slowly, watch, stare, stand, calm, gently, slowly...) beat'te lint HATASI, GPT dilimlerinde ret
  (`meteor_no_static`). Her beat'te ev/araç/insan/ağaç teması lint'te zorunlu (`es.METEOR_CONTACT`).
- **[DALGA] bayrağı:** `es.METEOR_WAVE_ENABLED = False`; N1, N2 seçilmez (`es.DISABLED_BEATS`, genel mekanizma). M3 bayrağa
  bağlıydı ama puanlamada düştü (havuzda yok).
- **Seçilebilir çiftler (dalga kapalı):** M1+N3, M6+N3, M6+N6. Dışlananlar: M2+N3 (yanan çatı iki kez); kod yedeği hiç
  sığmayan M1+N6, M2+N6, N1'in tüm eşleri (kilit 33 + insan 6 + çift > 75). M2 dalga kapalıyken hiç seçilmez. Tekrar
  önleme derinliği 0 (3 çift LRU ile döner; 1 derinlikte M6+N3 sonrası aday kalmıyor).
- **Sığma koruması (meteor ortamı):** en uzun ortam (O4/O1) öğle/kapalı ışıkla M1+N3 ve M6+N6'da kod yedeğini 175'i 1-2
  kelime aşırıyor; o durumda sığan bir ortam/ışık seçilir (önce aynı ışık + tekrar önlemeye uyan ortam). Kayıt:
  `axes_excluded["ortam_sığmadı"]`.
- **Paylaşımlar Kategori:** caption `SHARE_CATEGORY` "Meteor" (Notion select seçeneği ilk yazımda oluşur; mevcut kayıtlara
  dokunulmadı), hashtag havuzu "meteor".
- Testler: `tests/test_meteor.py` (kilit metinler, kamera K1-K3, puan/lint, bayrak, tüm çiftlerde kod yedeği son
  denetimden geçer, 100 üretimde eksen tekrar önleme, sığma koruması, 6 örnek temiz, deniz kategorileri pasif, helikopter
  kadrajı).

**Açık kararlar (Bahadır):** Meteor havuzu ince (3 çift, M2 kullanılmıyor): M3/M4/M5/N4/N5 yerine yeni madde ve/veya N1
kısaltma (23 kelime, hiçbir eşle sığmıyor), M1/N6 kısaltma. Sığma koruması yerine kamera kuyruğundan "never descending"
çıkarılırsa (2 kelime) tüm ortam/ışık kombinasyonları sığar. 23 Ekim gecesinden bekleyenler (cadde P/Q önerileri, Y5+Z3,
köy "higher ground", Z7 18 kelime, açılış-araç kuralı genişlemesi) bu turda dokunulmadı.

---

## 📋 DEVİR: 🧹 Havuz temizliği + Parti 1 yeni beat'ler + kalıcı lint + Notion "Hikâye kaynağı" (17 Eki 2026)

Amaç: kusur sadece video motorundan gelsin, bizim taraftan hiç gelmesin. Kie çağrısı yok. Kül bulutuna dokunulmadı.

**Kural (çıkarma):** denetimde (`scratch/asama3_havuz_denetimi.md`) ZAYIF/ÇIKAR ve en az biri: ince/uzak/küçük hedef
(direk, tel, çit, tabela, cam, bariyer, tente, alçak duvar), fizik ≤2, aksiyon ≤2, yakın ≤2, büyük ≤2, koyu 1, boş arazi/
kırsal, cephe yangınında araç. Sadece tekrar(2)/koyu(2) yüzünden zayıf olan kalır. Daha önce videosu üretilmiş beat
KORUNAN (Notion'daki 40 videolu kayıt + 3 Eki sel testi V6+D2), çıkarılmaz. Grup 4'ün altına düşecekse ya da bir nokta
seçilemez olacaksa o grupta çıkarma yok: ÇIKIŞ BEKLİYOR.
- **Çıkanlar** (`es.RETIRED_BEATS`, kimlikler tekrar kullanılmaz): sel D1 D6 D7 · dalga W7 · yamaç S1 S6 · heyelan köy L2 ·
  hortum karaya C3 C6 E3 E6 · marina Y4 Y6 Z5 · cadde P3 Q5 · orman yangını L2 L6 · cephe N2 N6 · ateş hortumu T3 U3 U4 U5 ·
  helikopter G4 · şok dalgası S1 U1 · bombalar R6 T3 T4 · çığ orman F3.
- **Korunan ama kurala göre zayıf:** sel D2 · dalga W1 W2 W6 · yokuş M3 · yamaç R2 S4 · marina Z6 · cadde P6 Q3 Q6 ·
  orman K5 · cephe M6 · şok S2 U3 · bombalar R3 R4.
- **Çıkış bekliyor** (yerine yeni beat gelince çıkar): yokuş M1 M2 M5 · orman yangını K3 K4 K6 · cephe M1-M5 (araç
  beat'leri) · deprem eski sokak T2 · çığ orman E5 (çıkarsa balkon noktasında 1 derinlikte bile çift kalmıyor).
- **Küçük araç yok:** `REGION_VEHICLES`/`EVENT_VEHICLES` ve görünüm tarifleri büyük araç (large SUV, pickup, delivery/box
  truck, van). Eski adlar `RETIRED_VEHICLES(_BY_VIEW)` ile eski kayıt okunurken çevrilir.

**Parti 1 yeni beat'ler (Bahadır'ın metni birebir):** ateş hortumu T7, U7-U11 · bombalar R7-R9, T7-T9 · şok dalgası S6-S8,
U7-U8. U1 metni "across the street", nokta kısıtı kalktı. Havuzlar: ateş hortumu 6+8, bombalar 8+7, şok 7+7.
- Hariç çiftler: aynı yapı iki dilimde yok (bombalar R7×T1/T7 çatı, R8×T6 duvar, R9×T5 yol, R1/R2×T9 araç; şok S6×U4/U7/U8
  ev, S8×U2 araç). Kamera evi: şok U7 ve bombalar T7 çatı terası/köy evi balkonunda seçilmez.
- **Kod yedeği sığmayan çiftler hariç** (madde 1 kuralı): çığ köy A2/A4/A5 × B2/B5 (6), bombalar R7×T5/T8/T9, R8×T5/T8/T9,
  R9×T8 (7), şok S7×U8 (1), ateş hortumu 23 çift (yeni U7-U11 20-24 kelime; kilit 28-29 + insan 6 + çift > 75). Ateş
  hortumunda T6/T7 sadece U2/U6 ile eşleşir. **U10 hiç seçilemez** (24 kelime, her eşle 75'i 1-2 kelime aşıyor):
  kısaltma Bahadır onayı bekliyor (öneri: "...pulls them into its column" sonundaki "in a storm of sparks" çıkarsa 19).
- U8 ve U9 metninde büyüklük sıfatı yok (Bahadır'ın metni; kilit cümle ölçeği verir), testte istisna.
- Aday kalmazsa derinlik 1'e düşen olaylar (`BEAT_BLOCK_FALLBACK_EVENTS`): deprem + ateş hortumu, hortum karaya vuruş,
  orman yangını, çığ köy (normal akışta derinlik aynı).

**Yumuşak kapı düzeltmeleri:** helikopterde kendi nesnesi varsa "başka beat'e benziyor" kontrolü yok
(`OWN_OBJECT_ENOUGH_EVENTS`; F5 "cascade of water hits a burning house" F1'e benzetiliyordu) · helikopter ağaç listesi
"treetop(s)" tanır (`_FIRE_HELI_TREE`, orman yangını aynı) · deprem T2 nesnesi evler/binalar, "sequentially" zincir
grubunda. Regresyon: `tests/fixtures/rejected_real.json` 5 yeni kayıt ("origin" alanlı).

**Kalıcı lint** (`es.pool_lint_errors`, modül açılışında HATA): ince/uzak hedef, açık arazi, küçük araç, ticari gemi
sözcükleri beat metninde, araç adında ve görünüm tarifinde yok. Mevcut korunan/KALSIN/çıkış bekleyen 31 beat
`POOL_LINT_GRANDFATHERED`'da gerekçesiyle (liste birebir güncel olmak zorunda). Yeni beat lint'ten geçmeden paket açılmaz.

**Notion "Hikâye kaynağı":** `EXTRA_PROPERTIES`'te (`ensure_schema` ekler; ekleyemezse şema yine bilinir, alan yazılmaz).
Her yapılandırılmış üretimde ayrı istekle "GPT (deneme N)" / "kod yedeği (neden: ...)". İstatistik:
`tools\fallback_report.py --notion` (salt okuma). `data/story_source_log.jsonl` aynen sürer.

**Gerçek GPT kuru deneme** (`scratch/dry_run_parti1_17eki.json`, 54 çağrı, ~0,25 $, Kie yok, olay başına 10):
ateş hortumu GPT 9/10 (yedek 1: U1 cümlesinde "house" yok), bombalar GPT 6/10, şok dalgası GPT 5/10. Volkan yedek
nedeni yine uzunluk (175 kelime / toplam 75), 16 Eki ile aynı düzey (%41). Yeni beat'li 15 üretimin 9'u GPT.

**Testler:** `tests/test_pool_cleanup.py` (lint, kural, her yeni beat ayrı test: metin, kapı, her izinli kombinasyonda
yedek + son denetim, yakınlık, paraphrase, yanlış nesne; Notion alanı). Kilitli havuz testleri yeni havuzlara göre
güncellendi.

**Açık kararlar (Bahadır):** U10 kısaltma · çıkış bekleyenlerin yerine Parti 2 beat'leri · volkan uzunluk kaynaklı yedek
oranı · yeni ev beat'lerinde (U7-U11) "across the street" yok (kameranın evi gibi çizilme riski; U1'deki gibi eklenebilir).

**18 Eki, küçük düzeltme turu:** Parti 1'in 17 metni Bahadır'ın kısa metinleriyle değişti (≤16 kelime, anahtarlar aynı;
ev beat'lerinde "across the street" var, bombalar T7'de "rain" fiili yok). U9/U10 terimlerinden alev grubu çıktı (kısa
metinde yok). Yedeği sığmayan hariç çift: ateş hortumu 23 -> 1 (T6+U1: T6 19 + araç, U1 21 kelime), bombalar 7 -> 0, şok
dalgası 1 -> 0; çığ köyün 6 çifti (1. madde, değişmedi) duruyor. Ateş hortumunda T6 7, T7 8 farklı U ile eşleşir; U10
artık seçilebilir; ateş hortumu "aday kalmazsa 1'e düş" listesinden çıktı (3 derinlikte en kötü durumda 12 çift).
Volkan stil eki patlama ve bombalarda kısaldı (en uzun 106 -> 96 kelime; 96 + 75 + 3 = 174, kurallar ve 8 kısıt aynı;
`sk.VOLCANO_SHORT_CAMERA_EXCLUDED`: kül bulutu eski metinde, dokunulmadı). Lint: volkan beat'inde "rain" fiili HATA.
Kuru deneme (`scratch/dry_run_kisa_18eki.json`, 42 çağrı, ~0,20 $): ateş hortumu GPT 9/10, bombalar 8/10, şok dalgası
10/10 (17 Eki: 9/6/5).

**18 Eki (2): ateş hortumu şekli + Parti 2 + şok dalgası devre dışı** (Kie yok; kül bulutu, bombalar, eski gemi hattı
değişmedi):
- **Ateş hortumu şekli:** 3 kilit cümle "A colossal spinning fire tornado, a twisting funnel several times taller than the
  houses and trees, ..." (32-33 kelime, bütçe kendiliğinden 4-9s/9-15s 16 kelime). U1/U7/U8/U9 "column" -> "funnel"
  (U1 16 kelimeye kısaldı). Stil ekinde `sk.FIRE_TORNADO_SHAPE` ("visibly rotating funnel of flame with debris orbiting
  it, never a straight smoke plume or an explosion"); 175 için kamera cümlesi ve 2 balkon noktası kısaldı (en uzun ek
  96, en uzun prompt 174). Lint: ateş hortumu beat'inde column/plume/pillar/explosion/blast HATA
  (`es.FIRE_TOR_SHAPE_BANNED`). Yedeği sığmayan hariç çiftler T1+U2, T2+U2, T6+U2, T6+U6.
- **Parti 2:** 41 metinden 26'sı eklendi (yokuş M7-M9, yamaç S7, köy L7, sel D9, orman K7-K9 L7, cephe M7-M11, helikopter
  G7, karaya E7, marina Y7 Y8 Z7, cadde P7, deprem apartman Q5, eski sokak T5 T7, çığ orman E7 F7). 15'i eklenmedi
  (aynı dilimde aynı anlam 10, 16 kelimeyi aşan 3, deprem kilit kuralı 2: gömülme / balkon düşmesi): liste ve neden
  `tests/test_pool_cleanup.py` `PARTI2_NOT_ADDED`. Çıkış bekleyenlerin hepsi çıktı (yokuş M1 M2 M5, orman K3 K4 K6, cephe
  M1-M5, eski sokak T2, çığ orman E5); grandfather 31 -> 25. Cephe yangını `BEAT_BLOCK_FALLBACK_EVENTS`'e girdi.
- **Şok dalgası devre dışı:** `sk.DISABLED_EVENTS` (tek bayrak). Menüde ve otomatik seçimde yok; havuz, iskelet ve tüm
  testler duruyor. Açmak için kümeden çıkar. Volkan menüsü 2 olay: kül bulutu ve bombalar volkan seçimlerinin 1/2'sini
  alır (önce 1/3). Eski Telegram düğmeleri indeks bazlı: eski mesajdaki düğme kayabilir.
- **Kelime bütçesi satırı** Parti 2 olaylarına da (`es.BUDGET_EVENTS`: sel, yokuş, yamaç, köy, orman, cephe, helikopter,
  karaya, marina, cadde). Kuru denemede GPT toplamı 71-78 kelime yazıp yedeğe düşüyordu; satırla ikinci denemede 21/21 GPT.
- **Nesne kapısı (eş anlamlı ekleme):** deprem T1 "building", Q5 "upper levels/stories", ateş hortumu U1 nesnesi ev veya
  yanan çatı ("burning roof"; araç tavanı sayılmaz), yokuş M8 nesnesi ev (kamyon evin önüne; M7'ye benzetiliyordu).
- **Kuru deneme** (`scratch/dry_run_parti2_18eki.json` 70 üretim, `_2` 21, `_3` 12; toplam ~0,86 $ dahil yanlışlıkla
  başlayan 0,17 $): ilk koşu GPT 62/70, düzeltmeden sonra 31/33. Kalan yedek nedeni "0-4s insanlar kameraya yakın
  değil" (deprem, çığ orman, ateş hortumu); yakınlık kuralına dokunulmadı, karar Bahadır'da.

**18 Eki (3): bombalar ve kül bulutu ortam ekseni + yer ağırlığı + ışık** (Kie/GPT yok; kilit cümleler, havuzlar,
çiftler, hariç çiftler, kapılar aynı; şok dalgası devre dışı ve dokunulmadı):
- **Ortam** (`sk.VOLC_ENVS`, `es.choose_volc_env`): pastel kasaba caddesi "a street of colorful concrete houses with
  parked trucks" · Akdeniz tepe kasabası "a wide hillside-town street of stone and painted houses" · banliyö mahallesi
  "a suburban street of detached houses, garages and palm trees" · dağ eteği köyü "a village street of wooden and stone
  houses among trees" (≤10 kelime; A, B, D Bahadır'ın metninden kısaldı). Kamera cümlesinde "the village street" yerine
  ve GPT PLACE satırında; kilit cümleye girmez. Son 2 ortam tekrar etmez (olay başına süreç hafızası). Ağırlık: bombalar
  eşit, kül bulutu A=2 B=2 C=1 D=1. Onay: "Ortam: ..." satırı + Yer satırında "ortam: ..."; Notion "Ortam" select alanı
  (`ENV_PROPERTY`, ensure_schema seçenekleriyle ekler, ayrı istekle yazılır).
- **Yer ağırlığı** (`sk.VOLC_SPOT_KIND`): köy evi balkonu = balkon 2; çatı terası = çatı 1; yamaç terası = yamaç 1. Son
  yer arka arkaya gelmez (süreç hafızası + Notion combo_key). Yer metinleri aynı.
- **Işık** (`sk.VOLCANO_WEATHER_WEIGHTS`): bombalar eski metin 1, "warm orange dusk sky glowing from the eruption" 2,
  "pink-orange dawn light under a dark ash sky" 1, "dark night sky lit by glowing lava and fires" 1 (Bahadır'ınki 10
  kelimeydi). Kül bulutu eski metin 2, dusk 1, "bright hazy daylight under a dark ash sky" 1; gece yok. Işık sadece GPT
  WEATHER satırına gider (stil ekinde ışık satırı yok, kod yedeğinde ışık Kie'ye ulaşmaz).
- **175:** ortam stil ekini 6-7 kelime uzattı (en uzun: bombalar 103, kül bulutu 113). Kod yedeğiyle her kombinasyon
  sığıyor (en uzun bombalar 174, kül bulutu 173). Bahadır kararı: bu iki olay da `BUDGET_EVENTS`'te; GPT'ye söylenen toplam
  175 - stil eki - 3 (kül bulutu 59-69, bombalar 69-75; kapı aralığı 40-75 aynı). Ölçüm: eski GPT hikâyelerinin kül
  bulutunda 17'de 12-14'ü, bombalarda 24'te 3-5'i bütçesiz 175'i aşacaktı. Testler: `tests/test_volcano_env.py`.

---

## 📋 DEVİR: 🔥 Ateş hortumu ortam ekseni + 🧩 hibrit hikâye modu (16 Eki 2026)

**1) Ateş hortumu ortam ekseni** (commit "ateş hortumu: ortam ekseni"): hortum boş tarlada ilerliyordu. 3 ortam
(`es.FIRE_TOR_ENVS`: orman kenarı yerleşim, ağaçlık mahalle sokağı, köy kenarı), ortam başına kilit cümle (28-29 kelime,
ev + ağaç) ve 2 yüksek nokta; LRU son 2 (art arda aynı ortam yok). Açık arazi sözcüğü yok (testli). Yakınlık listesi
`_FIRE_TOR_NEAR` ("between the houses", "in the yard below"...; "road below" tek başına yakın değil). Stil eki 175 için
kısaldı (kurallar aynı), en uzun prompt 175. U1 (ev çatısı) kamera bir evin üstündeyken seçilmez (sadece köy yamaç
terası). Onayda "Ortam: ..." satırı. Beat'ler DEĞİŞMEDİ: U3 ahır, U4 çalı yığını, U5 "field" ortamla uyumsuz (karar bekliyor).

**2) Hibrit hikâye** (commit "hibrit hikâye modu"): yapılandırılmış hatta GPT en fazla 2 deneme
(`cp.STRUCTURED_MAX_ATTEMPTS`), geçemezse kod yedeği (`es.build_fallback`), üretim durmaz. Beat kapısı yumuşak:
ana nesne (`es.OBJECT_GROUPS`, araçlı beat'te araç adı) + "başka beat'e daha çok benziyor mu". Eski sıkı kapı sadece
raporda (`strict_beat_issues`). Yeni sert kurallar: çekim kelimesi, ülke/bölge adı, can kaybı. Onayda
"Hikâye: GPT (deneme N)" / "Hikâye: kod yedeği (neden: ...)". İstatistik `data/story_source_log.jsonl` →
`tools/fallback_report.py`. Eski hat (MAX_ATTEMPTS 3) ve Kie reddi sonrası yeniden yazım (3 deneme) değişmedi.
- Kalite garantisi `tests/test_story_fallback.py`: 30.254 kombinasyon (hava/ortam dahil 139.634) yedek prompt son
  denetimden geçer. Sığmayan 7 beat çifti `FALLBACK_GAPS`'te (bombalar R6+T5: 175 aşımı; çığ köy A2/A4/A5 × B2/B5: 70
  aşımı). Havuzdan çıkarılmadı; bu çiftlerde GPT de 2 kez kalırsa üretim durur. Karar Bahadır'da.
- 2i gerçek GPT kuru deneme (`scripts/dry_run_hybrid.py`): 3 $ sınırında durdu, 543 çağrı, 344 üretim (olay başına
  16-18). İlk denemede geçme eski kapı 119/344, yeni kapı 148/344. Yedeğe düşme 57/344 (%16,6). Baskın neden uzunluk
  (toplam kelime, 175 kelime), yakınlık; yumuşak kapı tek başına hiç yedeğe düşürmedi. %10 üstü olaylar ve gözlenen
  yumuşak kapı yanlış retleri (helikopter F5↔F1, deprem T2 "house after house") onay bekliyor; kapı gevşetilmedi.
  133 eski-kapı yanlış reddi `tests/fixtures/rejected_real.json`'a eklendi ("source" alanlı).
- Not: tek test dosyası başına koşunca `core.creative_pipeline` önce import edilirse döngüsel import hatası (HEAD'de de
  var); tam paket sırası yüzünden görünmüyor.

---

## 📋 DEVİR: 🔥 Ateş hortumu T3 kapısı + canlı ret dosyası (15 Eki 2026, dördüncü tur)

Canlıda 3 doğru T3 cümlesi reddedildi. Hepsi "yere iniş" grubuna takıldı: "crashes" tek başına sayılmıyordu, "crashing
down" listede yoktu. Biri ayrıca "kaldırma"ya takıldı ("engulfs").
- T3 artık araç + hortuma kapılma/kaldırma (`_FIRE_TOR_SWEPT`) + çarpma/iniş (`_FIRE_TOR_LANDING`); dönme şart değil.
- Yeni `beat_missing` + isteğe bağlı "unless" (sadece T3): ağaç ya da ters dönme geçen cümle T3 sayılmaz. Bu olmadan
  T1/T5'ten 8 cümle T3 sayılıyordu.
- Denetim (her T/U maddesine 4 GPT tarzı cümle): ilk ölçüm 1/48 ret (T3), düzeltmeden sonra 0. T3'e 8 yeni cümle: önce
  3/8 ret, sonra 0. Maddeler arası yanlış pozitif yok.
- **Canlı retler tek dosyada:** `tests/fixtures/rejected_real.json` (`test_rejected_real.py`). Yeni canlı ret görülünce
  oraya ekle. Doğru retler ("insanlar kameraya yakın değil") ayrı listede, ret sürmeli.
- Diğer olaylar HEAD ile aynı. En uzun prompt 174.

---

## 📋 DEVİR: 🔥 Ateş hortumu terim boşlukları (15 Eki 2026, üçüncü tur)

Denetimdeki boşluklar ateş hortumunda ölçüldü. Kaldırma ("picks up", "rises into the air", "carried aloft", "torn off the
road", "lifts") ve yana itme ("drives/forces sideways") zaten geçiyordu; testle kilitlendi. Eksik olan devirmeydi:
T5'e "knock(s/ed) over", U3'e "knock(s/ed) down/over" eklendi (`_FIRE_TOR_FLIP`, `_FIRE_TOR_WRECK`). Testler: 25 boşluk
cümlesi, maddeler arası yanlış pozitif, aynı fiillerle hortumsuz 9 cümle reddedilir. Diğer olaylar HEAD ile aynı. En uzun
prompt 174. Not: kapı olayı yapanı denetlemez (hortum olmadan "residents knock over ... burning shed" U3 sayılır).

---

## 📋 DEVİR: 🔥 Ateş hortumu büyüdü: dev hortum, yakın kamera, ön planda 2-3 kişi (15 Eki 2026, ikinci tur)

Sadece ateş hortumu; diğer olaylar aynı. Henüz video testi yok.
- Kilit cümle (26 kelime, ölçek kıyası): "A colossal fire tornado, several times taller than the tallest buildings and
  trees, tears across the burning roadside, its wide base engulfing a field of flames." Önceki 18 kelimeydi.
- Kamera (`fire_tornado_camera`): yüksek bakış, hortuma yakın; gövde karenin en az yarısı, tepe ve bulut kesilmez; önde
  2-3 kişi kaçar; el titremesi ve takip aynı, "eye level, normal lens" çıktı. Giyim/ışık kısa satır
  (`FIRE_TORNADO_GUARDRAILS`), kısıt 8 -> 7.
- Kişi 3-6 -> 2-3 (`NUMBER_WORDS`'e "two"); insanlar ön planda: çığdaki yakınlık kapısı (`slice_near_camera`) ve
  "near the railing or on the road right below" ipucu.
- Beat'ler en fazla 18 kelime ve hepsinde hortumun büyüklüğü var. Yeni hedefler: T2 cam -> ağaç gövdesi araca, T4 kor ->
  dev taban arkadan geçer, T5 korkuluk -> araç ters döner ve yanar, U3 tabela -> ahır, U5 çit -> odun yığını. Yeni
  yasak çift T2/U5 (yanan odun).
- 175 kelime: WORD BUDGET satırı (0-4s 10, 4-9s/9-15s 18, toplam 75) ve WORD_CAP_EVENTS'e eklendi. En uzun prompt
  kuramsal ve simülasyonda 174.
- Risk: kilit cümle 8 kelime uzadı; GPT bütçeyi aşarsa (eskiden 81/73 yazmıştı) 75 sınırına takılır.
- Havuz lint uyarısı 55 -> 52 (ateş hortumu 3 -> 0).

---

## 📋 DEVİR: 🔥 Ateş hortumu kapısı anlam bazlı + 75 kelime (15 Eki 2026)

**Olay:** 15 Eki 10:44 ateş hortumu (T6+U4) 3 denemede kapıdan geçmedi (Kie'ye gitmedi). İki sebep: GPT'nin doğru
T6/U4 cümleleri reddedildi ("collides ... skid ... halts", "engulfs ... ejecting"); 2. ve 3. deneme toplamı 81 ve 73
kelime (sınır 70).
- Ateş hortumu T1-T6/U1-U6 terimleri NESNE + EYLEM gruplarına çevrildi (`_FIRE_TOR_*`, sadece bu olay; orman, cephe,
  helikopter aynı). T maddelerinde araç grubu var (U cümleleri T sayılmasın). "spinning/whirling" hortumun sıfatı:
  T3 aşağı iniş, T6 enkaz + çarpma ister.
- Toplam 40-75 (sadece ateş hortumu). GPT'ye yeni satır yok: WORD BUDGET sadece çığ/deprem; 75 GPT'ye ret geri
  bildiriminde gider. En uzun prompt: simülasyonda 145, kuramsal en fazla 149 kelime (175 altı).
- Testler (`tests/test_fire_tornado_gate.py`): 6 gerçek ret geçer, 12 madde x 5 serbest + 3 kontrol cümlesi geçer,
  maddeler arası yanlış pozitif yok, 200 sahte üretim ilk denemede geçer.
- Salt okuma denetimi (her madde 5 serbest cümle, kod değişmedi): hiçbir olay %20'yi aşmadı. En yüksekler kıyı hortumu
  sahil caddesi 10/60, karaya vuruş 9/60, heyelan çamur 7/60. Ortak boşluklar: hortum kaldırma grubunda "picks up",
  "rises", "carried aloft", "torn off the road" yok; itme grubunda "drives/forces sideways" yok; devrilme gruplarında
  "knocks down/over" yok. Onay bekliyor, dokunulmadı.

---

## 📋 DEVİR: 🏚️ Deprem kapısı anlam bazlı (14 Eki 2026, ikinci tur)

**Ders:** simülasyon cümleleri madde metnine yakın olunca kapı fazla sıkı kalmıştı; gerçek GPT paraphrase'iyle test
edilmeli. 11:19 testinde 🧱 Eski sokak 3 denemede de "seçilen olay görünmüyor" kapısına takıldı (Kie'ye gitmedi). R3 ve
T2 için GPT'nin doğru ama serbest cümleleri reddedildi ("cascades down the street", "each house succumbing", "advances
... toward us").
- Deprem madde terimleri NESNE + EYLEM gruplarına çevrildi (`_EQ_FALLV`, `_EQ_MOVE`, `_EQ_DUST`, `_EQ_CHAIN`,
  `_EQ_PROGRESS`...); kelimesi kelimesine eşleşme yok. Örn. R3 = toz + akış eylemi; T2 = ev ev zincir + ilerleme.
  Sadece deprem; diğer kategorilerin kapıları ve 55 uyarı aynı.
- Testler: 6 reddedilen gerçek cümle (`REJECTED_REAL`) geçer; 16 maddenin her biri için madde metninden farklı 5 serbest
  cümle (`FREE`) geçer; bir maddenin cümlesi başka maddeden geçmez (yasak çiftler hariç: aynı görüntü bilerek iki
  dilimde yok); insan yakınlık kapısı aynı.
- Yanlış eşleşme düzeltmeleri: "face" tek başına yok ("facing" cephe sanılıyordu), "piece" yok ("in one piece" beton
  parçası sanılıyordu), "ripple" yok (genel ölçek küçültücü kuralına takılır).
- Serbest üsluplu simülasyon (5 farklı üslup, Kie/GPT yok): apartman 100/100, eski sokak 100/100 ilk denemede.

---

## 📋 DEVİR: 🏚️ Deprem kategorisi eklendi (14 Eki 2026, TASLAK, henüz video testi yok)

`earthquake_disasters` "🏚️ Deprem", 2 olay yapılandırılmış hatta, çığ yapısı birebir (kod havuzu, sabit yüksek kamera,
araçsız, 175 kelime kapısı, yasak kelimeler, ortam havuzu, yakınlık kapısı, havuz kontrolü):
🏢 Apartman bloğu çöküyor (`EARTHQUAKE_APARTMENT`, P1-P4 / Q1-Q4), 🧱 Eski sokak çöküyor (`EARTHQUAKE_OLD_STREET`, R1-R4 /
T1-T4). Kilit cümleler ve maddeler Bahadır'ın metni. Onaylı düzeltmeler: Q2 "...the upper floors of the apartment blocks
opposite cave in" (gömme fiili çıktı), R3 "...as the stone houses keep falling" (yapı teması), T2 "...toward us"
("camera" kelimesi hikâyede yasak).
- **Kurallar:** çöken bina her zaman konut; dükkan, kapı, kemer, ofis, cam/pencere, balkon düşmesi yok. Yasak
  (`earthquake_banned`): dead, bodies, victims, injured, blood, trapped, buried, rescue, casualties, araç/gemi, ülke ve
  şehir adları, yazı. Yavaşlatıcılar da yasak (bina ani ve hızlı çöker). İnsanlar 3-6, kameraya yakın (yakınlık kapısı).
  Giyim/ışık: "Bystanders wear everyday clothes; raw natural light, no hazmat suits." + "No readable signs, text or flags."
- **Kamera:** "Rooftop terrace of a building across the street" ("a rooftop terrace"), "High-floor balcony across the
  street" ("a high-floor balcony"). Bahadır'ın şablonu birebir (`earthquake_camera`). (*) maddeler P2, Q4, R1 sadece çatı
  terasında. Stil eki en fazla 95 kelime, prompt en fazla 167 (ölçülen), sınır 175. Hikâye 40-70.
- **Ortam** (`EQ_ENV_AXES`, deprem LRU'su çığdan ayrı): şehir, sokak, ışık + kamera noktası, son 2 elenir (aday kalmazsa
  birlikte 1, sonra 0). Uyum: apartman olayında beton/yamaç/cadde apartmanları, "narrow residential street" yok; eski
  sokakta tuğla-taş konutlar ve "a dense hillside neighbourhood of old stone houses" (benim ifadem: yamaç değerinin taş
  evlerle uyumlu hâli), "wide avenue" yok. "apartment blocks lining a wide avenue" sadece "tree-lined square edge" ile.
  "hazy dusty morning" seçilince şehir koyu tonlu yazılır (beyaz üstüne beyaz olmasın, `EQ_DARK_CITY`).
- **Yasak çiftler:** apartman (P3,Q1) (P3,Q4) komşu blok, (P1,Q2) toz dalgası; eski sokak (R2,T4) çatı, (R3,T1) toz,
  (R4,T3) moloz. İzinli çift (çatı / balkon): apartman 13/7, eski sokak 13/9.
- **Tekrar önleme 2**; apartmanda balkon noktasında 3 × 3 kalır ve kalan tek çift yasak çifte denk gelebilir, o durumda 1'e
  düşer (`BEAT_BLOCK_FALLBACK_EVENTS`, sadece deprem; diğer olaylarda davranış aynı).
- **Havuz kontrolü** depremde zorunlu; "floor", "storey", "slab", "block" sadece deprem için büyük nesne sayılır.
- **Simülasyon** (Kie/GPT yok, sahte GPT her maddenin 5 doğal cümlesinden rastgele yazar): 2 × 100 üretimin hepsi tamamlandı;
  175 aşımı 0, (*) ihlali 0, boş havuz 0, art arda aynı ortam 0, art arda aynı madde 0. Apartman 100/100 ilk denemede;
  eski sokak 94/100 (6 ret: örnek cümle 10 kelimenin altında, ikinci denemede geçti). Yedek derinlik (1) apartmanda 4 kez.
- **Notion:** kategori ya da olay için select alanı yok (olay metin, kombinasyon anahtarı metin); yeni şema seçeneği
  gerekmedi. Deprem kombinasyonları geçmişe sayılıyor (`MARITIME_INSPIRATION_DOMAINS`).

---

## 📋 DEVİR: ACİL: Notion Durum seçeneği eksikti, hiçbir üretim başlamadı (14 Eki 2026)

83b0d71'de "⚠️ Teslim edilemedi" koda (`USED_COMBO_STATUSES`) eklendi ama Notion "Durum" select'ine eklenmedi;
`get_used_combos` 400 validation_error ("select option ... not found") verdi, 10:12 çığ kayak üretimi başlamadan
durdu. Testler Notion'u sahte kullandığı için yakalamadı.
- **Ders:** yeni bir durum eklendiğinde `notion_logger.REQUIRED_STATUS_OPTIONS`'a da eklenmeli (ad -> renk).
  `ensure_schema` (bot açılışında) eksik seçeneği ekler; mevcut seçenekleri id/ad/renkleriyle aynen korur.
- **Savunma:** Durum filtreli sorgular (`_query_status_filtered`: get_used_combos, get_recent_history,
  get_recent_beat1_verbs) "seçenek yok" hatasında önce şemayı tamamlayıp yeniden dener, yine olmazsa o durumu
  filtreden çıkarıp uyarıyla devam eder. Ağ ve 5xx hatalarında davranış aynı (3 deneme, sonra durur).

---

## 📋 DEVİR: Telegram teslim güvencesi (14 Eki 2026)

**Olay:** 14 Eki 09:28 çığ köyü (A2+B5) Kie'de üretildi (task 4a81a741), Notion "✅ Tamamlandı" oldu ama video Telegram'a
gelmedi. **Kök neden (Railway logu):** `produce` sonundaki "🧪 TEST üretimi tamamlandı" mesajı Telegram'a bağlanırken
`httpx.ConnectError` ile düştü; hata yakalanmadığı için `deliver_video` hiç çalışmadı. Son 30 üretimde tek vaka. Video
kurtarıldı (mesaj 702), Notion'a File ID yazıldı.
- **1) Yeniden deneme:** `bot.tg_retry` / `safe_send`: ağ hatasında ilk denemeden sonra 2, 5, 10 sn arayla (BadRequest
  yeniden denenmez). Sonuç mesajı ve video ayrı korunur, biri diğerini kesmez. Üretim yolundaki tüm gönderimler
  (sonuç, hata, onay, iptal, puan, takip) bu yoldan. Onay mesajı gitmezse üretim iptal (görünmeyen onay beklenmez).
- **2) Kayıt ve açılış kurtarması:** video gitmezse Notion `⚠️ Teslim edilemedi` (`STATUS_UNDELIVERED`, LRU'da sayılır,
  panelde "Teslim edilemedi"). Açılışta son 24 saatin (açılıştan önce) videosu olup File ID'si boş kayıtları
  `redeliver_missing` arşivden ya da Kie linkinden "♻️ Kurtarıldı" notuyla gönderir; teslimde File ID yazılır, durum
  mod'a göre tamamlandıya döner. Tekilleştirme: File ID + `bot_data["delivered"]` + `redelivering`.
- **3) `/teslim` ve "🔁 Yeniden gönder":** son 15 günün teslim edilmemiş kayıtları; Kie'ye çağrı yok.
- **4) Zaman aşımı:** bağlantı 5 -> 20 sn (gönderim ve long polling), okuma 20, yazma 30, havuz 10.
- Not: Railway'de arşiv diski geçici; deploy sonrası kaynak Kie linki. `C:\DeepMyster_videolar` Railway'den görünmez.
- Bilinen risk: video yüklemesi TimedOut verip aslında gitmişse yeniden deneme aynı videoyu ikinci kez gönderebilir.

---

## 📋 DEVİR: ❄️ Çığ: yamaç kadraja girdi (14 Eki 2026, beşinci tur)

**Ders (14 Eki kayak testi):** yamaç kadrajda olmayınca çığ görünmedi; model çatıdan kayan kar çizdi. Kamera şablonu
düzeltildi: "...high vantage looking up a steep snowy slope where the avalanche is descending into the buildings just
below it; the slope and the avalanche fill the upper half of the frame, the nearest buildings and a corner of the
railing fill the lower half; ...". Kilit cümleler yamacı açıkça anıyor ("is already roaring down the steep slope / the
ski slope / through a pine forest into ..."), olay adı kapısı kendi başına geçiyor.
- Dağ ekseni: "wide rounded snowy highlands" -> "wide snowy highlands below a steep slope" (Bahadır'ın 10 kelimelik
  metni Setting 15 kelime sınırına hiç sığmıyordu; Bahadır kararıyla kısaltıldı).
- Stil eki en fazla 102 kelime. Bahadır kararı: çığ hikâye toplamı 40-75 -> 40-70 (70 + 3 etiket + 102 = 175).
  WORD BUDGET: 0-4s 6-10 kelime, 4-9s ve 9-15s kalanı eşit paylaşır (köy 15, kayak/orman 18).

---

## 📋 DEVİR: ❄️ Çığ: aksiyon ilk saniyeden + her üretimde farklı ortam (14 Eki 2026, dördüncü tur)

**Ders (14 Eki testleri):** köy (A5+B3) iyi çıktı ama kayak (C5+D6) ve köy videoları birbirinin aynısıydı (aynı balkon
korkuluğu, aynı yaklaşan bulut, aynı koşan insanlar). Çığ ilk ~10 sn yavaş yaklaştı, ilk temas 11. sn'de oldu.
**Şartlar:** aksiyon 0. saniyeden 15. saniyeye kesintisiz; her üretimde ortam farklı.

- **Kilit cümleler** "is already ..." (çığ ilk karede evlerin içinde): köy "...is already crashing into the first
  chalets of a village...", kayak "...is already slamming into a mountain lodge...", orman "...is already ripping
  through a pine forest and hitting the cabins at its edge...". Olay adı kapısı kendi başına geçiyor. İnsan yakınlık
  kapısı (`slice_near_camera`) aynen.
- **Kamera:** "high vantage looking at the avalanche crashing through the buildings just below" (yaklaşma yok).
  Giyim/ışık satırı "raw natural light" oldu (ışık artık ortamdan; "overcast daylight" güneşli günle çelişirdi).
- **Ortam havuzu** (`es.ENV_AXES`, `choose_environment`, `choose_env_spot`): dağ (4), yerleşim (5), ışık (5) ve kamera
  noktası. Her eksende son 2 üretimin değeri elenir (aday kalmazsa 1). LRU **kategori bazında** (köy, kayak, orman
  ortak) ve süreç hafızasında (Railway yeniden başlarsa sıfırlanır). Stil ekinde "Setting: dağ, yerleşim, ışık."
  (en fazla 15 kelime; daha uzun üçlüler seçilmez). GPT'ye WEATHER satırı olarak gider. Telegram onay mesajında ve
  Notion'da "Ortam: dağ = ... · yerleşim = ... · ışık = ... · kamera = ..." satırı.
- **Beat uyumu:** taş bina maddeleri (B1, C5, E3, E5, F3) seçilince "log cabins and a large lodge" elenir. Taş ahır (A4)
  ve istinat duvarı (B4) her yerleşimde olur.
- Stil eki en fazla 78 kelime, prompt en fazla 156 kelime. Ülke, şehir, bayrak, yazı sızıntısı testle yasak.
- **Yayılma planı** (aynı mekanizma, sırayla, her biri ayrı tur ve video testiyle): 1) heyelan, 2) yangın, 3) hortum,
  4) sel ve dev dalga (şehir görünümleriyle çakışmasın diye görünümlü olaylarda sadece ışık ekseni), 5) volkan en son.
  Her kategoride önce eksen değerleri Bahadır'dan, sonra beat uyumu ve kelime bütçesi kontrolü.

---

## 📋 DEVİR: ❄️ Çığ zayıf madde temizliği + havuz kontrol testi (14 Eki 2026, üçüncü tur)

14 Eki testinde A5 (ince direkler) çıktı. Kural (Bahadır): her madde kameraya yakın, BÜYÜK, KOYU ve kar bulutunda
kaybolmayan bir nesneye temas eder. 15 madde değişti (kimlikler aynı, metin Bahadır'ın): A1, A5, B1, B2, C1, C2, C3,
C4, C5, D5, D6, E2, E3, F2, F6. Teleferik maddesi kalmadı.
- **Kamera dışlamaları:** (*) çatı/kule/balkon sadece köy kenarı terasında: A3, A6, B2 (yeni), B3, D3, E6. C3 (teras
  döşemesi) teras noktalarında seçilmez, sadece balkonda (kamera kendi terasının söküldüğünü sanmasın). (†)
  teleferik kuralı `tests/test_pool_lint.py` içinde duruyor: teleferik kelimesi geçen kayak maddesi istasyon
  terasında dışlanmalı.
- **Yasak çiftler** (`excluded_pairs` yorumları): köy 10, kayak 11, orman 18. İzinli çift (köy kenarı terası / balkon /
  istasyon): köy 26/10, kayak 20/20/15, orman 18/12.
- **Tekrar önleme:** köy 3 -> 2, kayak 2, orman 2 -> 1 (balkonda E1/E2'nin tek eşi F4; daha derinde aday biter).
- **Havuz kontrolü** (`tests/test_pool_lint.py`): (a) büyük/koyu yapı nesnesi, (b) ilk nesne zayıf değil (direk,
  kablo, korkuluk, cam, tabela...), (c) gömülme fiili ana fiil değil. Çığda zorunlu; diğer kategorilerde sadece
  uyarı (14 Eki: 55 madde, değiştirilmedi).
- A5, B2, B5, E2 18 kelimeyi aşıyor; GPT WORD BUDGET ile kısaltıyor. Testte sahte GPT ret gelince kısa hâli yazar.

---

## 📋 DEVİR: ❄️ Çığ köy testi 3 denemede reddedildi, düzeltildi (14 Eki 2026, ikinci tur)

14 Eki 01:30 köy testi (A4+B5, balkon) hikâye kapısından 3 denemede de geçmedi. Üç sebep, üçü de düzeltildi:
- **Uzunluk:** GPT her denemede 40-75 toplamını aştı. Kamera cümlesi kısaldı (Bahadır'ın şablonu: "Handheld footage
  from {kısa yer}, high vantage looking up the slope as the avalanche rushes down onto the buildings just below; ...").
  Kısa yer adları: "a village-edge terrace", "a village-edge chalet balcony", "the lift station terrace". Stil eki en
  fazla 68 kelime; 75 kelimelik hikâye + 3 etiket + stil eki en fazla 146. GPT'ye `WORD BUDGET` satırı gidiyor
  (`es.word_budget_line`): 4-9s ve 9-15s en fazla 18 kelime, 0-4s kalan bütçe.
- **Olay adı kapısı:** köy kilit cümlesinde "village" yoktu. Cümleye eklendi ("...smashes into the village chalets
  right below the railing..."); GPT'deki "village street" ipucu kaldırıldı. Kayak ve orman kilit cümleleri kapıdan
  kendi başına geçiyor.
- **A4 false reject:** "crashes into a sturdy stone barn, sending its dark stones ricocheting" reddediliyordu. A4'e
  temas fiilleri eklendi (`_AVA_IMPACT`). 36 maddenin tamamı aynı kalıpla ("crashes into X, sending Y flying")
  tarandı; A3, A6, D3, E6 da reddediyordu, uçma fiilleri eklendi. GPT'nin 5 gerçek cümlesi ve tarama cümleleri
  `tests/test_avalanche.py` içinde sabit örnek.

---

## 📋 DEVİR: ❄️ Çığ ilk test dersi ve düzeltme (14 Eki 2026)

**Ders (13 Eki çığ köyü testi):** kamera aksiyona yakın olsun, ilk temas 0-2 sn'de olsun, nesneler büyük ve koyu olsun
(beyaz üstüne beyaz görünmez). Testte kamera vadinin karşısındaydı; çığ ve evler küçük kaldı, ilk ev ~5. sn'de
vuruldu, aksiyon beyaz bulutta kayboldu. Volkan bombalarında kamera yakındı, insanlar ve koyu nesneler ön plandaydı,
işe yaradı.

- **Kamera noktaları** köyün/tesisin kenarına taşındı: "Terrace at the edge of the village", "Balcony of a chalet at
  the edge of the village", "Terrace of the lift station" (aynı). Yeni tek şablon (Bahadır'ın metni): "...high vantage
  looking up the slope as the avalanche rushes down toward the buildings just below and beside the camera; the
  nearest buildings fill the middle of the frame, ... never descending, a corner of the railing in the foreground;
  ...". "across the valley" ve "avalanche always visible in the upper part of the frame" çıktı. Çatı/kule ve
  teleferik dışlamaları aynı.
- **Kilit cümleler** ilk teması içeriyor ("...smashes into the chalets right below the railing..."). Bahadır kararı:
  b kuralı (hikâyede "camera" yok) korunur; Bahadır'ın metnindeki "right below the camera" yerine "right below the
  railing".
- **Maddeler:** A4 taş ahır, B5 ve D1 büyük ahşap cephe, C6 koyu kütük yığını, D4 ahşap kiralama kulübesi. Yeni yasak
  çift (C6,D1). İzinli çift: köy 31/18, kayak 32/26/14, orman 26/20. Tekrar önleme aynı (köy 3, kayak ve orman 2).
- **İnsanlar ön planda:** 0-4s insan cümlesi yakın yer söyler (`slice_near_camera`: "near the railing", "in the street
  right below"...). GPT satırı: "...run away from the avalanche, close by: near the railing or in the street right
  below". Köyde "the village street" (yeni kilit cümlede "village" yok, olay adı kapısı için).
- En uzun prompt 175 kelime (köy, balkon, B5 ile).

---

## 📋 DEVİR: ❄️ Çığ kategorisi eklendi (13 Eki 2026, TASLAK, henüz video testi yok)

`avalanche_disasters` "❄️ Çığ", 3 olay yapılandırılmış hatta, volkan yapısı birebir (kod havuzu, sabit yüksek kamera,
araçsız, 175 kelime kapısı, olaya özel yasak kelimeler, danışman preflight):
🏔️ Çığ köyü yutuyor (`AVALANCHE_VILLAGE`, A1-A6 / B1-B6), ⛷️ Çığ kayak merkezine iniyor (`AVALANCHE_SKI`, C1-C6 /
D1-D6), 🌲 Çığ ormandan vadiye iniyor (`AVALANCHE_FOREST`, E1-E6 / F1-F6). Kilit cümleler ve maddeler Bahadır'ın metni
birebir. Lav dersi uygulandı: maddeler "gerçekte bunu yapar mı" kontrolünden geçmiş sayıldı (toz çığı 100+ km/sa,
ahşap yapıları söker).

- **Kamera:** "Hillside terrace", "Balcony of a mountain chalet", "Terrace of the lift station" (istasyon terası sadece
  kayakta). Çatı/kule maddeleri (A3, A6, B3, D3, E6) sadece yamaç terasında; teleferik maddeleri (C1, C5, D6) istasyon
  terasında seçilmez. Kamera cümlesi: "...high vantage looking across the valley toward the avalanche on the mountain
  slope; ... the camera stays fixed on the {terrace/balcony}, tilting down no more than slightly and never
  descending, the avalanche always visible in the upper part of the frame, a corner of the railing in the foreground;
  one continuous shot, no zoom, no cuts." Giyim/ışık: "Bystanders wear winter civilian clothes; raw natural overcast
  daylight, no hazmat suits." + "No readable signs, text or flags." (6 kısıt, stil eki 90 kelime).
- **Yasak çiftler** (aynı yapı sınıfı iki dilimde yok): köy (A2,B6) (A3,B3) (A4,B4) (A6,B1) (A6,B5); kayak (C1,D6)
  (C5,D6) (C2,D1); orman (E1,F1) (E1,F2) (E1,F3) (E1,F5) (E2,F3) (E3,F6) (E4,F1) (E4,F2) (E4,F5) (E5,F3). Yorumlarım:
  B3 çan kulesi A3 çatısıyla aynı sınıf (çatı/kule); B1 ön duvar ve B5 pencereler cephe; E6 kabin çatısı çatı sınıfı.
- **İzinli çift** (yamaç / balkon / istasyon): köy 31/18, kayak 33/27/15, orman 26/20.
- **Tekrar önleme:** köy standart 3; kayak ve orman 2 (talimat: aday kalmazsa 2). Sebep: kayakta istasyon terası
  (4 × 4 madde) ve ormanda balkon (10 yasak çift) 3 derinlikte en kötü durumda adaysız kalıyor (testli).
- **Yasak kelimeler** (GPT dilimleri, `EVENT_BANNED_WORDS`): rescue, helicopter, skier, snowmobile, vehicle, truck,
  car, cargo, tugboat, ship, boat, siren, text, sign, logo; yavaşlatıcılar slowly, gently, calm (+ calmly, gradually,
  softly, peacefully, benim eklemem).
- Testler: `tests/test_avalanche.py` (her madde tek başına + 5 doğal cümle, atmosfer reddi, yasak çift kuralı, kamera
  dışlamaları, 100 üretim simülasyonu, Telegram menüsü). 803 test yeşil.

## 📋 DEVİR: 🌋 Volkan kapandı (13 Eki 2026, dördüncü tur)

**Volkan 3 olay:** patlama şok dalgası, kül bulutu (piroklastik), volkan bombaları. **Lav nehri çıkarıldı.**
Gerekçe: 13 Eki'de lav nehri 4 testte de kabul edilmedi. Gerçek lav yürüme hızından yavaş ilerler ve evi saniyeler
içinde yıkmaz; Seedance lavı hızlandırıyor, ev yıkımı gerçek dışı çıkıyor. **Ders:** olay/madde yazarken "gerçekte
bunu yapar mı" kontrolü. Lav kodu silindi (menü, olay havuzu, kilit görsel, hız/çarpma kapıları, lav stil eki);
son hâli `event_structure.py` EVENT_BEATS üstündeki ARŞİV notunda, kod commit `d58330a`'da. Ortak kazanımlar
kaldı: sabit yüksek kamera (upper third, korkuluk), araçsız olay (`uses_vehicle`), 175 kelime kapısı, kısa giyim/ışık.

- **Havuzlar** (Bahadır'ın metni birebir; yeni maddeler büyük, yüksekten görünen, gerçekçi temas):
  patlama S1-S5 / U1-U6 (S4 ağaç+direk, S5 taş duvar; U4 ev cephesi, U5 çan kulesi, U6 bahçe duvarları + sac kulübe),
  kül bulutu P1-P6 / Q1-Q6 (P4 palmiyeler, P5 bahçe duvarı, P6 sac çatılar; Q4 istinat duvarı, Q5 dükkân binası
  cephesi, Q6 balkon + çatı döşemesi), bombalar R1-R6 / T1-T6 (R5 taş duvar, R6 ağaç; T5 yolda krater, T6 evin üst
  katı).
- **Bahadır kararları:** S6 ("roof tiles off the houses") S3 ile aynı nesne, eklenmedi. P4 P2 ile aynı nesne (ağaç)
  ama aynı dilimde, eklendi (çatı terası/balkonda seçeneği 3'ten 4'e çıkarır). U4 önerisi ("a wave of dust and
  rubble") atmosferikti; temaslı hâli girdi: "a second blast tears the front off a house across the street and the
  rubble spills into the road". Tekrar önleme: patlama ve bombalar standart 3; kül bulutu 2 (çatı maddeleri P3/P6/Q3/Q6
  çatı terası ve balkonda yok, orada 4 × 4 madde ve 8 yasak çift kalıyor, 3 derinlik adayı bitirir).
- **Yasak çiftler** (aynı yapı iki dilimde yok): patlama (S1,U3) (S2,U2) (S5,U6); kül bulutu (P1,Q1) (P1,Q6)
  (P3,Q3) (P3,Q6) (P6,Q3) (P6,Q6) (P5,Q1) (P5,Q4); bombalar (R1,T2) (R2,T2) (R3,T3) (R5,T6) (R6,T4).
- **Sayılar:** dilim başına madde patlama 5/6, kül bulutu 6/6, bombalar 6/6. İzinli çift (yamaç terası / çatı terası /
  balkon): patlama 27/21/21, kül bulutu 28/13/13, bombalar 31/25/25.
- Not: bombalarda R6+T5 kelimesi kelimesine yazılırsa balkon noktasında 178 kelime; GPT kapının geri bildirimiyle
  kısaltır. 791 test yeşil.

**🌋 Volkan düzeltmesi 3 (13 Eki, üçüncü tur):** lav Onay prompt'u 216 kelimeye uzamıştı. Volkan kamera cümlesi
tekrarsız şablona indi (eğilme ve "upper third" birer kez), lav hız cümlesi "The lava is thick, black-crusted and
tar-like, advancing at a slow walking pace." (suya benzetme yok), volkan giyim/ışık satırları kısa ifade (Bahadır
kararı, kısıt silinmedi), volkan prompt'u en fazla 175 kelime (`VOLC_MAX_PROMPT_WORDS`, aşarsa GPT'ye "kısalt";
lavda hikâyeye ~60 kelime kalıyor, uzun maddeler L1/L2/M1/M4 kısaltılarak yazılır), lavda crash/slam/smash/hurl/
blast/ram/plow yasak (`lava_no_impact`) ve insan cümlesinde fade/vanish/disappear gibi süs yasak
(`lava_people_visible`). 794 test yeşil.

## 📋 DEVİR: 🌋 Lav düzeltmesi 2: lav fiziği ve kamera (13 Eki 2026, ikinci tur)

**Gerekçe:** 13 Eki lav testinde lav su gibi hızlı yayıldı, sokağı birkaç saniyede kapladı (gerçek lav kalın kabuklu,
yürüme hızından yavaş). Kamera aşağı eğilip volkanı kadrajdan çıkardı, çekim drone gibi göründü. Ücretli çağrı yok.

- **Lav fiziği:** yavaş, kalın, temas dramı. Kilit görsel: "A thick lava front crawls down the volcano’s flank into a
  village street, setting the houses ahead of it alight." Havuz Bahadır'ın metni birebir: L1 taş duvarı itip üstünden
  geçer, L2 sıcaklık ağaçları tutuşturur, L3 ev köşesi şişip çöker, L4 çit + kulübe / M1 kapı ve pencereler patlar,
  M2 ev duvarı çöker, M3 dükkân, M4 bina katı. Yasak çiftler aynı: (L1,M2) (L1,M4) (L3,M1) (L3,M2) (L3,M4).
- **Hız kelimeleri yasak** (sadece lav, kilit görsel + havuz + GPT dilimleri, `lava_fast_words`): race, rush, surge,
  torrent, gush, flood, rapids, like water, wave, pour, stream (çekimleriyle). Önceki 3 kelimede lav yoksa insanlar
  için "race/rush" ("five people race away") ve alev/kıvılcım/duman için "pour/stream/gush/surge" ("flames and sparks
  pouring out", M4 metni) serbest. "slowly/gradually/steadily" yasağı kaldırıldı.
- **Lav stil eki:** kamera cümlesinden sonra "The lava is thick and crusted and advances slowly at a walking pace,
  never fast or fluid like water." 9. kısıt olurdu; Bahadır kararıyla sadece lavda "emergency responders wear service
  uniforms" çıktı (sahnede ekip yok). Lav eki 8 kısıt, en uzun prompt ~1340 karakter (sınır 1400).
- **Kamera ince ayarı (4 volkan olayı):** kamera cümlesine "the erupting volcano stays in the upper third of the frame,
  the camera tilts down no more than slightly, a corner of the {terrace/rooftop/balcony} railing stays visible in the
  foreground" eklendi (virgülle, kısıt sayısı değişmez). Diğer kategoriler aynı.
- Not: L2 metni 25 kelime (dilim sınırı 24); GPT kısaltıyor. M3 metninde "lava" yok ("the front"), M3 kapısı lav
  grubu aramıyor. Testler: `TestVolcanoCameraLava13Oct` genişledi; 791 test yeşil.

## 📋 DEVİR: 🌋 Volkan düzeltmesi (13 Eki 2026)

**Gerekçe:** 3 videoda stil ekindeki "the camera pans to follow the lava river / pyroclastic cloud" yüzünden Kie
kamerayı terastan sokak seviyesine indirdi; kamera olaydan kaçtı, ikinci yarıda yüksek açı kayboldu, bir videoda gizli
kesme oluştu. Bahadır yüksek kamera istiyor. Hiçbir Kie/GPT çağrısı yapılmadı; Bahadır Telegram'dan onayla deneyecek.

- **Kamera (4 volkan olayı):** pan-follow kaldırıldı. `skeleton_pipeline.volcano_camera`: "... standing {yer}, high
  vantage looking down over the village street toward the erupting volcano; slight hand shake, the camera stays fixed
  in place on the {terrace/rooftop/balcony} and never descends or moves closer to the ground, only tilts slightly, the
  erupting volcano always visible above the rooftops; one continuous shot, no zoom, no cuts." "facing the erupting
  volcano" CAMERA_SPOTS'tan bu cümleye taşındı; volkan artık CAMERA_MOTION_EXTRA'da yok. Kısıt sayısı 8 (aynı).
  Yangın, hortum, heyelan, kıyı dalga kamera satırları değişmedi (testli).
- **Lav nehri araçsız, sadece iki teras** (yamaç terası, çatı terası; köy evi balkonu bu olaydan çıktı, diğer volkan
  olaylarında kalır). Kilit görsel: "A lava river pours down the volcano’s flank and surges through a village street,
  engulfing the houses along it." Havuz: L1 taş duvar devrilir, L2 çit + kulübe ezilir, L3 ev köşesi çöker, L4 ağaçlar
  sökülür / M1 kapı ve pencerelerden girer, M2 ev duvarı çöker, M3 dükkân cephesi, M4 bina birinci katı patlar.
  Yasak çiftler (aynı yapı iki kez yok): (L1,M2) (L1,M4) (L3,M1) (L3,M2) (L3,M4). Kamera dışlaması kalmadı (çatı
  maddesi yok, balkon yok). GPT dilimlerinde araç, balkon ve "slowly/gradually/steadily" reddedilir
  (`EVENT_BANNED_WORDS`). Tekrar önleme derinliği 1 (aynı).
- **Kül bulutu** (kilit görsel aynı): P1 balkonlar sökülür, P2 ağaç + direk devrilir, P3 kiremit / Q1 ev duvarı çöker,
  Q2 blok pencereleri patlar, Q3 baca çatıyı deler. Tente, sandalye, çöp kutusu, araba camı çıktı (teras kamerasında
  seçilmiyordu). Yasak çiftler: (P3,Q3) (P1,Q1). P3 ve Q3 sadece yamaç terasında (çatı terası ve balkonda yok).
- **Araçsız olay (benim kararım):** havuzunda `{vehicle}` olmayan olayda (`uses_vehicle`: lav ve kül bulutu) araç
  seçilmez, GPT mesajında VEHICLE satırı yok, `EVENT_VEHICLES`'tan çıktılar. Kül bulutunda araç kelimesi yasak değil
  (sadece lavda istendi).
- Terimler: yeni `_VOLC_SHED/_DOOR/_FLOOR/_BALCONY/_CHIMNEY/_SLOW`; topple/crush/cave in/uproot/burst/buckle/ignite/
  swallow/sweep/collapse eklendi. `_VOLC_COLLAPSE` daraltıldı (çıplak fall/drop/burst yok, "kül evlerin üstüne yağıyor"
  Q1'den geçmesin). Kullanılmayan `_VOLC_FURN/_MELT/_ROW` silindi. Marina Z6 kelimeleri yine volkanda yok.
- Patlama ve bombalar: sadece kamera cümlesi değişti, havuz ve kilit cümle aynı.
- Testler: `TestVolcano` güncellendi, yeni `TestVolcanoCameraLava13Oct` (kamera, araçsız lav, yasak kelime kapısı,
  her madde tek başına + 5 doğal cümle, yasak çift kuralı, 100 üretim simülasyonu). 790 test yeşil.

## 📋 DEVİR: Panel video yedeği + YouTube token düzeltmesi (12 Eki)

**DURUM (doğrulandı):** Commit'ler `c3c0737`, `60333f8`, `efd7d5f`, `0cf70cf` canlı (Railway `44091d68` SUCCESS). 783 test.
- Panel videoları artık kalıcı: `scripts/video_backup.py` her Notion senkronunda videoları `C:\DeepMyster_videolar\<notion id>.mp4`
  olarak indirir (Telegram File ID, sonra Kie; ffprobe doğrulamalı). Elle kurtarılan 8 video `C:\DeepMyster_videolar_kurtarilan\`
  (dizin.json) de yerel kopya sayılır. 8 herkese açık YouTube videosu yt-dlp ile indi (girişsiz en iyi 480p).
- Panel iki sekme: Videolar 72 (oynatılabilir), Arşiv 44 (11 sadece YouTube gizli/erişilemez, 8 tamamen kayıp, 25 hata/iptal).
- Kie linki ~15 günde ölür; Railway'de volume yok. Gerçekten kayıp 8 video: 20 Eyl 07:21/07:35/07:50/07:54, 21 Eyl 14:24/16:42/23:37, 23 Eyl TEST.
- **YouTube OAuth uygulaması TESTING** ("7 Eki Production" kaydı yanlıştı). Token 7 günde ölür; son yenileme 7 Eki 21:31 ->
  **son geçerlilik 14 Eki 21:31**. Panel kartı geri sayım gösterir. Yayın açılmadan önce `refresh_youtube_token.bat`.

**TUZAKLAR:** `start_dashboard.bat` iki kez açılınca çift sunucu/döngü oluşur, ikinci sunucu port dolu diye kapanır (artık sebep
yazıp `pause` ediyor). Panel kodu değişince eski senkron döngüsü eski modülü hafızada tutar: yeniden başlat. Panel "eski görünüyorsa"
önce port 8771'de sunucu var mı bak.

**AÇIK (kullanıcının kararı):** Google Cloud'da OAuth uygulamasını Production'a almak; `ARBİTİRAJ KAMPI` içinde kalan 5,49 GB zip.

## 📋 DEVİR: Akşam kapanışı (10 Eki)

**Volkan canlı** (commit `d617a70`, deploy `0573b803` SUCCESS, bot TEST modunda).
- Volkan bombaları videosu test edildi, Bahadır beğendi (Bahadır'ın puanı 8,5/10).
- Lav nehri, patlama/şok dalgası ve kül bulutu henüz denenmedi; yarın denenecek.
- Gözlem 1: videoda gizli bir kamera kesmesi vardı (kareler arasında başka sokağa atlıyor), "no cuts" kısıtına
  rağmen. Tekrar ederse stil eki incelensin.
- Gözlem 2: tabela yazısı okunur gibi çıktı ("No readable signs, text or flags." tam tutmadı). Tekrar ederse not
  edilecek.
- Volkan havuzları küçük (dilim başına 3-4, bu yüzden olaya özel tekrar önleme derinliği var); videolar iyi çıkarsa
  6'ya çıkarılacak.

**Kuzey Denizi kategorisi (HENÜZ KODLANMAYACAK, sadece not):**
- Onaylı olaylar: balıkçı trawleri ("Dev dalga trawleri süpürüyor") ve açık deniz platformu ("Dev dalga platformu
  dövüyor"; riskli, denenip olmazsa çıkarılacak).
- Kesin dışlananlar: kargo gemisi, römorkör, feribot (mevcut feribot kategorisiyle çakışıyor).
- Karar bekleyen: üçüncü/dördüncü olay (fener ve araştırma gemisi önerildi).
- Havuz taslağı yarın Bahadır onayından sonra gelecek; talimat o zaman verilecek.
- Dikkat (kod öncesi karar gerekecek): 24 Eyl kargo temizliğinden beri `tests/test_cargo_free.py`, GPT'ye giden
  mesajlarda (kategori açıklaması, örnek öğeler, eski hattın senaryo mesajları) "trawler" kelimesini yasaklıyor ve
  gemi evreni (`VESSEL_UNIVERSE`) balıkçı teknesi içermiyor. Trawler olayı kodlanırken bu kilidin nasıl
  daraltılacağı (ya da teknenin nasıl adlandırılacağı) Bahadır'a sorulmalı.

**Bahadır'ın onayını bekleyen volkan kararları (d617a70):**
1. Tekrar önleme derinliği volkana özel (patlama 1, lav 1, bombalar 1, piroklastik 0; diğer olaylar 3): küçük
   havuzlarda genel 3 derinlik adayı bitirirdi. Alternatif: havuzları 6'ya çıkarmak.
2. Olay 1 düğmesi "🌋 Patlama şok dalgası camları kırıyor" (orijinal 48 karakter, Telegram sınırı 40).
3. Volkan bombalarında tek ve büyük taş kapısı: "barrage", "shower of rocks", "hail of", "pebble", "gravel" vb.
   reddediliyor; T1'deki çoğul büyük taşlar serbest. Yasak kelime listesi benim seçimim.

Railway boşta; bu not dışında kod değişikliği ve push yok.

---

## 📋 DEVİR: 🌋 Volkan kategorisi (10 Eki) + ZAYIF HİKÂYE YOK kuralı

**ZAYIF HİKÂYE YOK (Bahadır, 10 Eki; volkan için ve bundan sonraki her yeni kategori için BAĞLAYICI):** Her madde
(4-9s ve 9-15s) somut bir temas ya da yıkım içerir: bir şey bir şeye çarpar, kırar, devirir, yırtar, yutar ya da
tutuşturur. "Sütun büyüyor", "kül yağıyor", "gökyüzü kararıyor", "ışıklar sönüyor" gibi atmosfer maddeleri havuza
girmez. İki maddenin birlikte kurduğu hikâye de denetlenir: 4-9s ve 9-15s aynı nesneyi tekrar etmez, ikisi farklı
nesnelere temas eder; çakışan çiftler `excluded_pairs`'e girer. (Genel aksiyon/temas ilkesi aşağıda; bu kural onu
yeni kategoriler için bağlayıcı yapar.)

**Durum:** `volcano_disasters` "🌋 Volkan", 4 TASLAK olay yapılandırılmış hatta; yangın mimarisi (kilit cümle kodda,
araç kodda, GPT sadece cümle, 3 deneme, kapalı başarısızlık). Henüz video testi yapılmadı. Sebep ekranda görünür
(patlama, lav, kül bulutu, düşen taşlar) ve ağır kütle hareket eder (ders: süper hücre notu).

| Menü | Olay sabiti (İngilizce ad) | Havuz |
|---|---|---|
| 🌋 Patlama şok dalgası camları kırıyor | ERUPTION (Volcano erupts and a shockwave blows out windows) | S1-S3 / U1-U3 |
| 🌋 Lav nehri sokağı yutuyor | LAVA_RIVER (Lava river pours down into a village street) | L1-L4 / M1-M4 |
| 🌋 Kül bulutu köyü sarıyor | PYROCLASTIC (Pyroclastic cloud races down into a village street) | P1-P3 / Q1-Q3 |
| 🌋 Volkan bombaları çatıları deliyor | VOLCANIC_BOMBS (Volcanic bombs slam into a village street) | R1-R4 / T1-T4 |

- Olay 1 düğmesi ("Yanardağ patlıyor, şok dalgası camları kırıyor", 48 karakter) Telegram 40 karakter sınırı için
  kısaldı. U2 ve Q3 Bahadır'ın metni birebir (eski U2 "kül yağıyor", eski Q3 "kül gömüyor" atmosfer maddeleriydi).
- Kameralar (hepsi yüksek, dağa bakıyor): "Hillside terrace facing the erupting volcano", "Rooftop terrace facing the
  erupting volcano", "Balcony of a village house facing the erupting volcano". Stil ekinde kamera cümlesinin içinde
  ", the erupting volcano always visible above the rooftops" (CAMERA_MOTION_EXTRA, yeni kısıt sayılmaz); kamera
  takip nesnesi olaya göre ash column / lava river / pyroclastic cloud / glowing rocks. Hava "ash-grey sky lit orange
  by a distant eruption plume", kişi 3-6, toplam 40-75, NO_RAIN_EVENTS içinde, preflight danışman.
- 13 Eki: kamera cümlesi, lav ve kül bulutu havuzları değişti (yukarıdaki 13 Eki devri esas). Aşağısı 10 Eki hâli.
- Yasak eşleşmeler (aynı nesne iki kez): (S1,U3) dükkân cephesi, (S2,U2) araç camı; (L1,M1) (L2,M1) (L4,M1) araç,
  (L3,M2) duvar; (P2,Q2) araç, (P3,Q3) çatı; (R1,T2) (R2,T2) araç, (R3,T3) dükkân yangını.
- Kamera dışlamaları: çatı/kiremit maddeleri (S3, P3, Q3, T1) ve ev köşesi/çatı kirişi (M2) çatı terasında ve köy evi
  balkonunda; bahçe duvarı/avlu (L3) köy evi balkonunda seçilmez.
- Tekrar önleme derinliği: havuzlar küçük (dilim başına 3-4, kamera dışlamasıyla bazı noktalarda 2), genel 3 derinlik
  adayı bitirirdi. `RECENT_BEAT_BLOCK_BY_EVENT`: patlama 1, lav 1, bombalar 1, piroklastik 0 (sadece LRU); her
  noktada en kötü durumda aday kalıyor (testli). Diğer olaylar 3. Çeşitlilik için ileride havuzları 6'ya çıkarmak iyi
  olur.
- Volkan bombalarında taşlar tek tek ve büyük: "barrage", "shower of rocks", "hail of", "pebble", "gravel" vb.
  4-9s ve 9-15s'de reddedilir (`VOLC_SINGLE_ROCK_SLICES`, `_VOLC_SMALL_ROCKS`).
- Terim kapısı baştan geniş `_VOLC_*` listeleri; her madde 5 gerçekçi GPT cümlesiyle geçiyor, 8 atmosfer cümlesi
  hiçbir maddeden geçmiyor (`TestVolcano`). Marina Z6'ya özel kırma kelimeleri (obliterate, demolish, wreck...)
  volkan listelerine konmadı, Z6 kilidi aynen. P2 ve L2'ye araç grubu eklendi ("bulut gökyüzünü yutar" geçmesin).
- Not: P2 metni 8 kelime (10 altı); GPT dilimi 10-24'e tamamlıyor.

---

## 📋 DEVİR: ⛈️ Süper hücre fırtınası kategorisi tamamen kaldırıldı + DERS (Ekim 2026)

**Karar (Bahadır):** Süper hücre fırtınası kategorisi komple çıktı (dolu, düz hat rüzgârı/downburst, yıldırım,
otoyol). Gerekçe: bu kategoride yayınlanabilir tek video çıkmadı; dolu görünmeyen tanelerle, otoyol sebepsiz tır
devrilmesiyle zayıf çıktı, diğerleri beğenilmedi.

**DERS:** Seedance görünür sebebi ve ağır/hareketli kütlesi olan olayları iyi çiziyor. Görünmeyen sebepli olaylar
(rüzgâr-only, dolu taneleri) zayıf çıkıyor. Süper hücre kategorisi bu yüzden Ekim 2026'da tamamen kaldırıldı. Yeni
kategori önerirken önce "sebep ekranda görünüyor mu?" sorusu sorulur.

**Nasıl kaldırıldı:** Kod ve testler (`bot.py`, `dashboard.html`, `core/`, `tests/`), süper hücre eklenmeden önceki
commit `f5b7998`'deki haline döndürüldü (o tarihten sonra bu dosyalara sadece süper hücre commit'leri dokunmuştu:
`7e04996`, `80d76f8`, `86e241e`). Böylece menü, olaylar, havuzlar, `_STORM_*` listeleri ve eş anlamlı bloğu,
`STORM_WEATHER`, kamera noktaları, `supercell_storms` domain'i, EVENT_OUTCOMES/REQUIRED girdileri ve süper hücre
testleri gitti; marina Z6 kilit testi ilk haline döndü (storm hariç tutması yok). Aşağıdaki üç süper hücre devir
notu tarihçe olarak duruyor; içlerindeki terim kapısı kuralı ve GENEL İLKE (aksiyon/temas birinci planda) bütün
kategoriler için geçerli olmaya devam ediyor.

Notion'daki eski `supercell_storms` kayıtları evren dışı sayılır (`is_current_universe_combo`), seçim ve tekrar
önlemeye girmez; panel bu kayıtlarda kategori adını ham gösterir.

---

## 📋 DEVİR (ESKİ, KATEGORİ KALDIRILDI) — Süper hücre terim kapısı eş anlamlı genişletmesi + terim kapısı kuralı (10 Eki)

**TERİM KAPISI KURALI (Bahadır, 10 Eki):** Eş anlamlılar için sadece EKLEME yapılır, mevcut terim çıkarılmaz. GPT'nin
doğal anlatımı reddedilmemeli; sadece atmosfer (rüzgâr, gökyüzü, yağmur) anlatan cümleler ret almaya devam eder.
Çok kelimeli terimlerde çekim sadece son kelimeye uygulanır ("keel over" → "keels over" eşleşmez), diğer çekimler
ayrıca yazılır.

**Sebep:** Canlı testte dolu A2+B1 3 denemede reddedildi (para harcanmadı): GPT "obliterating shopfronts", "reducing
shop windows to shards", "obliterating shop windows" yazdı; B1 "9-15s: seçilen olay görünmüyor".

**Yapılan:** `core/event_structure.py` içinde `_STORM_PILEUP` tanımının hemen altındaki `+=` bloğu, süper hücre
`_STORM_*` listelerine eş anlamlı ekledi (obliterate, destroy, demolish, pulverize, annihilate, wreck, ravage,
devastate, rip/tear apart, blow/blast out, shard, rubble, gut, strip; dolu için barrage/onslaught/bombardment/pellet;
araç, ağaç, tabela, tel, devrilme, savrulma, takla, zincirleme kaza vb.). Diğer kategorilerin listelerine dokunulmadı.
- Test: `TestSupercellSynonyms`; 51 maddenin her biri 5 gerçekçi GPT cümlesiyle geçiyor (B1'de 6), canlıdaki üç B1
  cümlesi geçiyor (tam denetim dahil), 8 atmosfer cümlesi 51 maddenin hiçbirinden geçmiyor.
- `test_z6_break_group_only_marina` kilidi (obliterate, demolish, wreck, splinter... sadece marina Z6'da) süper hücre
  olaylarını kapsamıyor artık; diğer bütün olaylarda aynen geçerli. Marina listesi değişmedi.

---

## 📋 DEVİR (ESKİ, KATEGORİ KALDIRILDI) — Süper hücre havuzlarında zayıf maddeler değişti + GENEL İLKE (10 Eki)

**GENEL İLKE (Bahadır, 10 Eki):** Bütün kategorilerde aksiyon/temas birinci planda; atmosferik veya sakin maddeler
istenmiyor. Yeni havuz maddesi yazarken ve mevcutları gözden geçirirken bu esas alınır.

**Değişen 11 madde (Bahadır onaylı, metin birebir; eski metinler kodda yorum olarak duruyor):**
- Dolu: A6 "a hailstone punches through the roof of a parked car and its windows burst outward"; B3 "hail rips a
  shop awning loose and it tumbles down the street over the parked cars"; B4 "hail smashes through a skylight above a
  shop and glass rains onto the sidewalk below"; B6 "hail blasts the windows out of a parked bus and glass sprays
  across the road".
- Downburst: I3 "a heavy branch crashes onto the hood of the {vehicle} as it swerves"; J3 "a sheet of metal roofing
  slices down the street and slams into a parked car"; J4 "the wind rips a garage door off its frame and sends it
  skidding down the street".
- Yıldırım: X1 "a burning wire drops onto a parked car and flames leap across its hood"; X3 "a bolt hits a car roof
  in a burst of sparks and its windows blow out".
- Otoyol: S2 "a gust flips a car onto its roof and it slides along the asphalt"; S3 "a chain of cars slams into each
  other in the blowing rain and dust, one after another".

**Yeni yasak eşleşmeler (aynı nesne/eylem iki kez):** (A6,B5) park halindeki araba çatısı; (A4,B3) dükkân tentesi;
(I5,J3) caddeden uçan yassı parça (tabela / metal levha); (O1,X1) kopan tel aşağı düşer; (H7,S2) araç takla atıp ters
döner. Eski onaylı eşleşmeler duruyor; (H3,S2) yeni S2 ile gerekçesini yitirdi (karar Bahadır'da).

**Yeni kamera dışlamaları:** B4 (çatı penceresi) çatı terasında; J4 (garaj kapısı) tepe evi balkonunda. S2/S3
üstgeçide dokunmuyor, orada seçilebilir.

**Terimler:** yeni `_STORM_*` listeleri (_STORM_ROOF, _STORM_BUS, _STORM_BLAST, _STORM_HOOD, _STORM_METAL,
_STORM_SLICE, _STORM_GARAGE, _STORM_SKID_AWAY, _STORM_ROOF_FLIP, _STORM_PILEUP); artık kullanılmayan 9 fırtına listesi
silindi. Diğer kategorilerin listeleri değişmedi. I3'te araç kapısı geçerli. Yeni maddelerin hepsi 13-17 kelime;
10 kelime altında kalan onaylı maddeler: J2, O6, X6, H6, S5 (GPT dilimi 10-24'e tamamlıyor).

---

## 📋 DEVİR (ESKİ, KATEGORİ KALDIRILDI) — ⛈️ Süper hücre fırtınası kategorisi (10 Eki)

**Durum:** Yeni kategori `supercell_storms` "⛈️ Süper hücre fırtınası", 4 TASLAK olay yapılandırılmış hatta. Havuzlar
ve kameralar Bahadır onaylı, metin birebir. Henüz video testi yapılmadı. Bölge görünümü yok, araç `EVENT_VEHICLES`
(pickup truck, small car, white van, SUV), kaçan kişi 3-6 ("the storm"), toplam kelime 40-75 (olaya özel).
Hava `STORM_WEATHER` (yangından ayrı): a dark greenish-grey supercell sky with dramatic storm light / towering
supercell clouds and violent gusting wind / dramatic green-tinted light under a dark supercell.

| Menü | Olay sabiti (İngilizce ad) | Havuz |
|---|---|---|
| ⛈️ Dev dolu araç ve camları parçalıyor | HAIL (Giant hail pounds a street under a dark supercell) | A1-A6 / B1-B6 |
| ⛈️ Düz hat rüzgârı ağaçları deviriyor | DOWNBURST (Downburst slams into a tree-lined street) | I1-I7 / J1-J6 |
| ⛈️ Yıldırım trafoya çarpıyor | LIGHTNING (Lightning bolt slams into a transformer on a utility pole) | O1-O6 / X1-X6 |
| ⛈️ Fırtına otoyolda tırı deviriyor | STORM_HIGHWAY (Violent gust slams into a highway) | H1-H7 / S1-S6 |

- Menü etiketleri: Telegram butonu en fazla 40 karakter (test kilidi); "Dev dolu araçları ve camları parçalıyor" ve
  "Düz hat rüzgârı (downburst) ağaç ve direkleri devirip..." kısaltıldı.
- Otoyol olayının İngilizce adında ve kategori açıklamasında "truck" yok: kargo temizliği testi (test_cargo_free)
  eski hattın GPT mesajlarında truck/trailer/lorry'yi yasaklıyor. Kilit cümle ve havuzlar onaylı metinle birebir
  ("truck", "trailer" geçiyor; o test onları taramıyor).
- Kameralar (hepsi yüksek): olay 1-3 "Balcony of a high apartment across the street" (on a high balcony across the
  street, overlooking the street), "Rooftop terrace across the street" (on a rooftop terrace across the street),
  "Balcony of a hillside house over the street" (on a balcony of a hillside house overlooking the street); olay 4
  "Overpass above the highway" (on an overpass above the highway), "Balcony of a house above the highway" (on a high
  balcony of a house overlooking the highway). "Balcony of a hillside house" adı yangında başka kamera cümlesiyle
  kayıtlı olduğu için fırtına noktasının adı "... over the street" (kamera cümlesi onaylı metin).
- Kamera dışlamaları: J5 (bir evin çatı kiremitleri uçar) tepe evi balkonunda; H5 (otoyol tabelası kopar) üstgeçitte
  (tabelalar çoğu zaman üstgeçide asılı). Diğer maddeler kameranın durduğu yapıya dokunmuyor.
- Kapılar: yağmur/dolu/fırtına serbest (NO_RAIN_EVENTS dışı), araç havalanabilir (NO_LIFT_SLICE yok; I7, H7). 4-9s
  araç kapısı sadece `{vehicle}` geçen maddelerde. Terim listeleri yeni `_STORM_*`; mevcut listeler değişmedi.
  Preflight danışman.
- Not: bazı onaylı maddeler 10 kelimenin altında (ör. X6 "burning branches fall onto a parked car"); GPT dilimi
  10-24 kelimeye tamamlıyor (dilim kelime kapısı aynı).

---

## 📋 DEVİR: Yangın söndürme helikopteri eklendi (10 Eki)

**Durum:** 🔥 Yangın kategorisinin 4. olayı, TASLAK, yapılandırılmış hatta: `Firefighting helicopter drops water on the
flames racing toward a hillside neighborhood` (menü "🔥 Yangın söndürme helikopteri"). Havuzlar Bahadır onaylı,
birebir. Henüz video testi yapılmadı.
- Kilit cümle: "A firefighting helicopter swoops over a hillside neighborhood and drops a huge load of water onto the
  wall of flames racing toward the houses." (24 kelime). Havuzlar F1-F6 (4-9s), G1-G6 (9-15s); yasak eşleşmeler
  (F1,G3), (F2,G2), (F5,G3).
- Kamera: orman yangınının iki yüksek noktası ("Balcony of a hillside house", "Embankment above the village road"),
  alçak kamera yok. Hava `FIRE_WEATHER`, kaçan kişi 3-6 ("the flames"), toplam kelime 40-75 (olaya özel).
- Kamera evi dışlaması (balkon noktasında seçilmez): F2 (yanan çatılara su), F5 (yanan eve su duvarı), G4 (alev
  ıskalanan çatıya sıçrar). Bunun için `excluded_spots` artık 4-9s maddelerini de kabul ediyor; mevcut olayların
  tüm dışlamaları 9-15s'de olduğu için onlarda değişiklik yok.
- Araç sadece F3 ve F6'da geçiyor: 4-9s araç kapısı artık seçilen maddenin metninde `{vehicle}` varsa zorunlu
  (mevcut tüm olayların 4-9s maddelerinde var, davranış aynı). `NO_LIFT_SLICE` bu olayda da 4-9s'de geçerli.
- Yağmur kapısı: bu olayda ıslaklığın sebebi helikopterin suyu. `WATER_DROP_EVENTS`: wet, soak, drench, damp,
  puddle serbest; "rain" fiili suyla birlikte serbest ("water rains down"); yağış (heavy rain, downpour, rainfall,
  rain-soaked, rainy...) yine reddedilir. Diğer yangın olaylarında kapı değişmedi.
- Terim listeleri yeni `_FIRE_*` (_FIRE_WATER, _FIRE_STEAM, _FIRE_HELI, _FIRE_DROP, _FIRE_DOUSE, _FIRE_DOWNDRAFT
  ...); mevcut listeler değişmedi. Preflight bu olayda da danışman.

**Gözlemler (karar Bahadır'da, kod yok):**
- Orman yangını videosunda alev, yerde yakıt varmış gibi evlerin önünde birden her yeri tutuşturuyor (Bahadır
  gözlemi). Orman testlerinde tekrar ederse havuz/kilit cümle ayarı düşünülecek.
- Karaya vurmanın 3 kamerası hâlâ yer seviyesinde; onaylı, değişmedi.

---

## 📋 DEVİR: Preflight danışman, yeniden yazım kaydı, orman 75 kelime, hortum cadde balkonu (10 Eki)

**Preflight (sadece yapılandırılmış hat: sel, tidal, 3 heyelan, 3 hortum, 3 yangın).** Preflight artık danışman:
riskli dese de senaryo kodun ürettiği haliyle kalır, yeniden yazılmaz, `StructuredRejectError` ile durulmaz
(`infrastructure/kie_client.py`, `create_video` KATMAN 1; meta'da `advisory`/`risky`). Riskliyse (safe=false ve
puan 5+) "⚠️ Preflight riski X/10: <sebep>" satırı ✋ Onay mesajına ve Notion gövdesine (`format_final_prompt`),
Notion "Güvenlik" alanına ("Pre-flight: riskli (danışman, senaryo değişmedi)") ve Telegram sonuç mesajına (YAYIN
dahil, `result["preflight_warning"]`) yazılır. Değişmeyenler: serbest hat (feribot, tersane, marina, kruvaziyer,
plaj) preflight'ın yeniden yazdığı hikâyeyi eskisi gibi kullanır; preflight çökerse (`PreflightError`) üretim durur;
Kie'nin gerçek reddinden sonraki tek yapılandırılmış yeniden yazım aynı. Kaynak: 8 Eki yangında 3 durma (puan
6-8/10, sebepler "people in peril", "children if any are minors" gibi metinde olmayan varsayımlar; preflight sabit
kilit cümledeki "burning" kelimesini de siliyordu).

**Yeniden yazım kaydı.** Kie reddi sonrası yapılandırılmış yeniden yazımın tüm denemeleri (tam dilim metni, kapı
retleri, sebep, sonuç) başarılı da olsa başarısız da olsa Notion gövdesine "🔁 Yapılandırılmış yeniden yazım
denemeleri" bölümü olarak yazılır (`structure["rewrite_log"]`, `format_rewrite_attempts`). Not: ilk yazımın 3
denemede de kaldığı üretimlerde (ör. 8 Eki K4+L2) Notion kaydı açılmıyor, ayrıntı sadece Telegram'da.

**Orman yangını.** `TOTAL_WORDS_BY_EVENT` içinde 40-75 (marina gibi olaya özel); cephe ve ateş hortumu dahil diğer
tüm olaylar 40-70. `_FIRE_FLAME`'e fiery, aflame, smolder, smoulder; `_FIRE_SWERVE`'e maneuver, manoeuvre, evade,
sidestep, careen, zigzag eklendi (sadece ekleme; 8 Eki K4 retleri "fiery", "maneuvers").

**Hortum cadde (Tornado sweeps down a coastal avenue).** Kamera yüksek balkonda: "High balcony over a downtown
avenue" ve "High balcony over a high-rise avenue" (on a high balcony across the street, overlooking the avenue),
"Upper-floor balcony over a residential avenue" (on an upper-floor balcony across the street, overlooking the
avenue). Yer metinleri aynı. Eski üç nokta (Downtown city center, Residential coastal district, High-rise coastal
city) caddenin listesinden çıktı, tablolarda kalıyor (sel ve karaya vurma kullanıyor). Q5 dışlaması kalktı (kamera
artık kaldırımda değil). Karaya vurma, marina ve plaj kameraları değişmedi; karaya vurmanın üç noktası hâlâ yer
seviyesinde (karar Bahadır'da). Stil ekindeki "eye level" yüksek noktalarla çelişiyor, bilerek dokunulmadı.

**Kanıt:** 735 test; sel, tidal, 3 heyelan, karaya vurma, marina, cephe yangını ve ateş hortumu için mesaj, stil eki
ve prompt bayt bayt aynı (cephe ve ateş hortumunda sadece terim genişlemesinin denetim etkisi kontrol edildi).
Ücretli çağrı yapılmadı.

---

## 📋 DEVİR: Yangın devir notu (8 Eki)

**Durum:** Yeni kategori 🔥 Yangın (`fire_disasters`), 3 TASLAK olay yapılandırılmış hatta (commit `338e575`, kamera
düzeltmesi bu notla aynı commit'te). Bölge görünümü yok, araç `EVENT_VEHICLES` (pickup truck, small car, white van,
SUV), kaçan kişi 3-6 (`EVENT_COUNT`). Henüz video testi yapılmadı.

**Olaylar ve kilit cümleler (Bahadır'ın metni birebir):**
- 🔥 Orman yangını mahalleye ulaşır (`Wall of flames sweeps into a hillside neighborhood`): "A towering wall of flames
  sweeps down the forested slope and slams into the edge of the neighborhood, igniting roofs and trees." Havuz K1-K6 /
  L1-L6, kaçış "the flames".
- 🔥 Apartman cephe yangını (`Flames race up a tower facade`): "Flames race up the glass facade of a tower, blowing out
  windows and raining burning debris onto the street." Havuz M1-M6 / N1-N6, kaçış "the flames".
- 🔥 Ateş hortumu (`Fire tornado tears across a burning roadside`): "A violent fire tornado tears across a burning
  roadside, hurling flames, burning branches and embers across the road." Havuz T1-T6 / U1-U6, kaçış "the fire
  tornado".

**Kamera noktaları (hepsi yüksek; nokta = ortam anahtarı, Bahadır'ın ortam tarifi PLACE metninde):**
- Orman yangını: "Balcony of a hillside house" (on a balcony of a hillside house overlooking the street and the
  burning slope), "Embankment above the village road" (on a roadside embankment above the village road). PLACE: a
  hillside village neighborhood. L1 ve L5 balkon noktasında seçilmez (kameranın durduğu ev).
- Cephe yangını: "Balcony across from a downtown tower" ve "Balcony across from a coastal high-rise" (on a high
  balcony across the street from the tower); "Rooftop terrace across from a downtown tower" ve "Rooftop terrace
  across from a coastal high-rise" (on a rooftop terrace across the street from the tower). PLACE: the downtown city
  center / a high-rise coastal city. Kaldırım noktaları 8 Eki'de çıktı.
- Ateş hortumu: "Overlook above the burning valley road" (on a roadside overlook above the burning valley road),
  "Balcony of a roadside house" (on a high balcony of a roadside house overlooking the road). PLACE: a burning
  valley road. U1 balkon noktasında seçilmez.

**Hava havuzu (`FIRE_WEATHER`):** hot dry wind and thick smoke haze / gusty dry wind under an orange smoky sky /
heavy smoke and scorching still air.

**Kapılar (sadece yangın olayları, `core/event_structure.py`):**
- Yağmur/ıslaklık yasağı (`rain_words`): hikâyede (kilit cümle dahil) ve stil ekinde yağış anlamındaki "rain",
  wet, soaked, drenched, rain-soaked, downpour, puddle vb. geçerse ret.
- Kural: "rain" fiili yanan ya da düşen bir nesneyle (±3 kelime: ember, spark, debris, glass, burning, flaming...)
  birlikte geçerse serbesttir ("embers rain onto", "raining burning debris": Bahadır'ın kendi metinleri).
- Uçma yasağı (`NO_LIFT_SLICE`): orman ve cephe yangınında 4-9s'de araç havalanırsa (lift, airborne, off the ground,
  swept up...) ret. Ateş hortumunda araç havalanır (T1, T3).
- Terim listeleri yangına özel (`_FIRE_*`); alev bir şeye değmeli, sadece rüzgâr anlatımı geçmez. "rush" kaçış
  sayılmaz (mevcut `_FLEE`).

**Gözlem:** Genel 40-70 kelime sınırı orman yangınında sık 2.-3. denemeye itiyordu (kilit cümle 22 kelime; ilk kuru
provada 6 hikâyenin 3'ü sınır yüzünden en az bir kez reddedildi, hepsi 3 denemede geçti). 10 Eki: orman 40-75
oldu (yukarıdaki 10 Eki notu); cephe ve ateş hortumu 40-70.

**Bekleyen iş:** ~~4. olay "Yangın söndürme helikopteri alev duvarına su bırakır", ilk yangın testi geçince
eklenecek.~~ 10 Eki: eklendi (yukarıdaki helikopter notu).

---

## 📋 DEVİR — Hortum devir notu (4 Eki)

**KURAL (Bahadır, bağlayıcı):** Olay ya da kategori çıkarılmaz, başka bir şeyle değiştirilmez; karar verilen olay
çalışana kadar iyileştirilir. Tüm düzeltmeler kodda yapılır (havuz, kilit cümle, sınır); GPT'ye yeni kural eklenmez.
Olay bazlı sınırlar diğer olayları etkilememeli.

**Hortum yapılandırılmış hatta (3 olay, görünüm yok, araç `EVENT_VEHICLES`, kaçan kişi N 3-6).** Menüden çıkanlar
(kod silinmedi, `REMOVED_EVENTS`): "Tornado approaching coastline", "Tornado rain bands and flying debris lash the
waterfront". Plajdaki "Tornado approaching an open beach" dokunulmadı.

- **Karaya vurma (Tornado making landfall) — ONAYLI.** Kodda kilit cümle ("A violent tornado makes landfall on the
  waterfront, tearing roofs and signs into the air."), C1–C6 / E1–E6 havuzları.
- **Marina (Tornado crosses a marina quay) — yeniden tasarlandı, commit `efb4115` canlıda.**
  - Kilit cümle: "A violent tornado tears in from the sea onto the marina quay, ripping palms and umbrellas off the
    ground."
  - Kamera noktası "High marina balcony" ("on a high balcony overlooking the marina and quay"); olayın tek noktası.
    "Marina berthing pier" kamera tablosunda ve hortum ortam listesinde duruyor.
  - Havuzlar: Y1–Y6 (araç), Z1–Z6 (hortum temaslı rıhtım/kafe/kiosk/ofis/dükkân sahneleri; yat ve direk sahneleri
    çıkarıldı). Dışlamalar: (Y5,Z5), (Y4,Z5).
  - Toplam kelime: marinaya özel `TOTAL_WORDS_BY_EVENT` 40–75; diğer tüm olaylar genel `TOTAL_WORDS` 40–70.
  - `_CRASH_DOWN`'a "collapse"; hortuma özel `_TORNADO_RIP` listesi ("dislodge" dahil); Z6 kırılma grubu genişletildi
    (annihilate, splinter, obliterate, demolish, wreck, wreak, rupture, pulverize, tear apart, blow apart).
  - Yeni tasarımın ilk üretimi Kie kredisi bittiği için (402 Credits insufficient) video üretemedi, tasarım henüz
    DENENMEDİ. Yarın Kie kredisi yüklendikten sonra aynı Onay metniyle yeniden denenecek. Olay menüde kalıyor,
    çıkarılmayacak.
- **Cadde (Tornado sweeps down a coastal avenue):** P4 düzeltmesi ("a falling palm tree crashes onto the {vehicle},
  crushing its roof") canlıda (`41747ba`). Yeni video henüz üretilmedi, yarın test edilecek.

**Açık gözlemler (karar Bahadır'da, kod yok):**
- Y1 "sideways" şartı fazla katı: GPT "skidding across the quay" yazınca reddediyor.
- Eski iskelet metninde (`skeleton_pipeline.py`) hâlâ "bending masts and ripping covers off the moored yachts" duruyor
  (aktif creative hatta kullanılmıyor, sadece `PROMPT_PIPELINE=skeleton`).
- Y2: "winds tip" gibi sadece-rüzgâr anlatımlarına dikkat.
- 70 kelime toplam sınırı hikâyeleri sık reddediyor (marina için 75 yapıldı).

**Sıradaki:** Önce Kie kredisi yüklenmeli (marina ve cadde testleri için). Marina tekrar test, cadde testi, sonra plaj ("Tornado approaching an open beach" olduğu gibi),
kruvaziyer + marina kategorisi, tersane, feribot. ~~YouTube OAuth token yenileme: 6 Ekim gecesine kadar.~~
(7 Eki: uygulama Production'a geçti, haftalık yenileme yok; bkz. GÜNCEL DURUM "YouTube OAuth Token".) (12 Eki düzeltme: YANLIŞ, uygulama hâlâ Testing, haftalık yenileme gerekli.)

**Not:** Push her zaman `git push origin HEAD:main` (yerel dal `master`). Kuru provalar `scripts/dry_run_full.py`
ile; olay çifti zorlamak için oturumlarda geçici bir sarmalayıcı kullanıldı (repoda yok).

---

## 📋 DEVİR (ESKİ) — Heyelan: yapılandırılmış hat (2026-10-04 kapanışı)

**DURUM — doğrulanan:** commit `5c9ca3d`, Railway deploy `9383ff44` SUCCESS (CI'ı bekledi), bot TEST modunda açıldı.
687 test. Heyelanın 3 olayı (`Mudslide pours down a hillside street`, `Rain-soaked slope collapses onto a roadside`,
`Mud and debris torrent tears through a hillside village`) yapılandırılmış hatta canlı. Yapılandırılmış olaylar artık:
sel, kıyı dev dalga, heyelan (3).
- Kilit cümleler `EVENT_KEY_VISUAL`'da; 4-9s H1–H6 / R1–R6 / K1–K6, 9-15s M1–M6 / S1–S6 / L1–L6. `EVENT_REQUIRED`
  bu üç olayda `[]` (kilit cümleler tetik ve olay adı kurallarından grupsuz geçiyor).
- Kaçan kişi sayısı 3-6 (`EVENT_COUNT`), kod seçer, GPT'ye kelimeyle gider ("... run away from the mud").
- Bölge görünümü yok: araç olaya özel listeden (`EVENT_VEHICLES`); combo_key yer parçası `spot##H3+M1` (görünüm
  boş, "None" yazılmaz); ayrıntıda "Görünüm" satırı yok.
- Kamera noktası dışlamaları: S1 (korkuluk kopar) "Behind the guardrail of a hillside road" spotunda yok; L1 (ev
  köşesi çöker) "Upper-floor balcony of a village house" spotunda yok (kamera o yapının üstünde).
- H6/R6 için heyelana özel `_TOGETHER_LANDSLIDE` ("the car behind it", "trailing", "following"); sel/tidal ortak
  `_TOGETHER` listesi değişmedi.

**Test videoları (Bahadır değerlendirmesi):** çamur seli (H1+M3) iyi, 3 kesme; yamaç çökmesi (R2+S4) çok iyi, tek
çekim; köy (K4+L3) iyi, ağaç yuvarlanmıyor, kesmeler var.

**Açık gözlemler (karar Bahadır'da, kod yok):**
- 70 kelime toplam sınırı çamur selinde sık ret nedeni (kilit cümle 21 kelime; 3. denemeye gidiyor).
- "the car behind it" kalıbı katı ("the sedan behind it", "joined by the car behind" reddedildi).
- S5 fiil grubu dar ("crumbles", "cascades", "spills" yok).
- Araç havalanması: GPT kendi "lifted" yazabiliyor.
- Seedance kesme yapabiliyor.
- L3 (ağaç yuvarlanır) zayıf çiziliyor.

**Fikir (karar yok):** İleride farklı kamera açılarıyla üretim denenebilir; spot listesi veri olduğu için geri dönüş
kolay. Yeni açıda kameranın durduğu yapıyı çökerten maddeler `excluded_spots` ile dışlanmalı.

**Sıradaki:** hortum + plaj, sonra kruvaziyer + marina, tersane, feribot.

**Not:** Push her zaman `git push origin HEAD:main` (yerel dal `master`). `.git/worktrees/yt_head_wt` boş kalıntı
klasörü OneDrive kilidi yüzünden silinemiyor; commit'lerde "Permission denied" uyarısı verir, işleve etkisi yok.

---

## 📋 DEVİR (ESKİ) — Kıyı dev dalga: yapılandırılmış hat (2026-10-04 kapanışı)

**DURUM — doğrulanan:** commit `0592fe6`, Railway deploy `4129f174` SUCCESS (CI'ı bekledi), bot açıldı. 675 test.
Yapılandırılmış hat (kilit cümle + havuzlar + Kie öncesi son denetim) artık sel VE kıyı dev dalgada canlı.
- Kilit cümle: "A towering brown tidal wave thick with debris crashes over the waterfront onto the coastal street."
- 4-9s T1–T8 (araç), 9-15s W1–W8 (yıkım); 5 yasak eşleşme. W6 (alçak duvar) "Coastal avenue behind a seawall"
  spotunda yok: kamera seawall'un üstünde duruyor. T2 "carried down the street by the surge" (araç havalanmaz).
- Kaçan kişi sayısı N (3-6) kodla seçilir, GPT'ye kelimeyle verilir ("PEOPLE RUNNING AWAY: five ..."); slice_1_rest'te
  N'in kelimesi ve kaçış fiili zorunlu (`SLICE_RULES`). "rush" kaçış listesinde YOK (su da "rushes").
- Birikimli geri bildirim (sadece `SLICE_RULES` olan olaylar): önceki tüm ret nedenleri tek listede gider. Sel aynı.
- Kuru prova (GPT, Kie yok): 6/6 geçti, 4'ü ilk denemede.

**Test videoları (Bahadır değerlendirmesi):** 6 video (Körfez, Riviera, Kuzey Afrika, ABD x2, Doğu Asya): 4 çok iyi,
1 iyi, 1 orta (Riviera, otobüs).

**Açık gözlemler (karar Bahadır'da, kod yok):**
- Araç, GPT'nin kendi yazdığı "lifts" ile havalanabiliyor (yasak kelime kapısı bilerek eklenmedi).
- W5 (otobüs) zayıf kalabilir.
- Seedance bazen kesme yapıyor.
- Dalga 3-5 sn'de duman gibi görünebiliyor.

**Silinecek ölü kod (sistem oturunca ayrı tur, onayla; şimdi SİLİNMEZ):**
1. `EVENT_SKELETONS[...]["text"]` (sel ve kıyı dev dalga): creative hatta kullanılmıyor, sadece `PROMPT_PIPELINE=skeleton`.
2. `EVENT_REQUIRED` içindeki "Eski: [...]" yorum satırları (sel, kıyı dev dalga).
3. `write_story` / `_message` / `CREATIVE_SYSTEM`: bu iki olay girmiyor; diğer olaylar kullandığı için sadece bu iki
   olaya özel parçalar.
4. `main.before_submit` içindeki `if not structure and ...` kural kapısı dalı: bu iki olay için çalışmıyor.
5. `core/creative_engine.py` legacy havuzundaki kıyı dev dalga satırı (sadece `PROMPT_PIPELINE=legacy`).
Not: `EVENT_OUTCOMES` ölü değil (yapılandırılmış hattın ayrıntısında "outcome" olarak yazılıyor).

**Sıradaki:** Heyelan yapılandırılmış hatta taşınacak, sonra hortum/plaj, kruvaziyer/marina, tersane, feribot.

**Not:** Yerel dal `master`, GitHub dalı `main`. Push her zaman `git push origin HEAD:main`. GitHub'da yanlışlıkla
açılmış `master` dalı duruyor (silme Bahadır'da).

---

## 📋 DEVİR (ESKİ) — Şehir sel: yapılandırılmış hat (2026-10-04 kapanışı)

**DEĞİŞMEZLER (Bahadır kararı, bağlayıcı):**
- 15 saniyenin altında video yok (`config.py` açılışta kilitler). Üretim `seedance-2-fast`, 480p, 15 sn; Kling
  denendi ve elendi (su duvarı durdu, son saniyeler boş), Kling desteği eklenmeyecek.
- Hedef "bizim sistemimizden sıfır hata": hiçbir yerde sessiz yedek yok, şüphede Kie'ye istek gitmez.
- Onaylı bir değerden/davranıştan sapmadan önce Bahadır'a sorulur (gerekçe + ölçümle).
- Kie çağrısı yalnızca Bahadır'ın açık onayıyla. Ölü kod temizliği ayrı turda, onayla.

**DURUM — doğrulanan:** commit `86d93e5`, CI yeşil, Railway deploy `8afc625a` SUCCESS. 656 test, ağ kapalıyken de
geçiyor. Sel olayı (`Flash flooding in city streets`) yapılandırılmış hatta (`core/event_structure.py`):
- Hikâye `0-4s: … 4-9s: … 9-15s: …`. 0-4s kilit görseli kodda: "A waist-high wall of brown muddy floodwater surges
  into the street." Etiketleri kod ekler.
- 4-9s (V1–V8 araç olayı) ve 9-15s (D1–D8 büyük yıkım) havuzdan: son 3 üretimin olayları elenir, LRU (Notion
  combo_key `spot#görünüm#V6+D2` + süreç hafızası). 5 yasak eşleşme, D7 (tahta çit) körfezde/yüksek binada yok.
  Araç bölge görünümünün listesinden.
- GPT-4o strict JSON şemasıyla sadece 3 dilim yazar (`SLICES_SYSTEM`, olaydan bağımsız, testle kilitli). Kelime
  6-18 / 10-24 / 10-24, toplam 40-70 (genel 40-60 bu olayda yok). Esnek olay terimleri (kök + eşanlamlı).
- Kie öncesi son denetim (`final_prompt_issues`, `main.before_submit` → `submit_issues`): prompt koddan yeniden
  kurulanla birebir aynı olmalı; 1400 karakter (Seedance sınırı 20000).
- Preflight/Kie reddinde serbest yeniden yazıcı KULLANILMAZ: bizim yazar ret nedeniyle yeniden yazar (3 kalite
  denemesi), Kie'ye yeniden gönderim tek, ikinci retta durur (yeni senaryo denenmez).
- Notion: `get_recent_history` hatası üretimi durdurur; üretimde Notion zorunlu (CI'da `ci-dummy`).
- Kie testleri (3-4 Eki): zaman damgalı prompt'la Seedance 15 sn'yi aksiyonla doldurdu; yapılandırılmış prompt
  (task `57713f97`, V6+D2) üç dilimi zamanında çizdi, Bahadır kabul etti. İnsan kuralına gerek yok: Seedance kamera
  cümlesinden insanları uzakta çiziyor.
- Riviera görünümü "cobbled streets" (kıyı dev dalgayı da etkiler). Ölçek küçültücüye "futility" ve "bob".

**DURUM — borç / doğrulanmadı:** Canlıda Telegram'dan yeni hatla sel üretimi henüz yapılmadı (bot üzerinden ilk
gerçek akış, "Ayrıntı" mesajının görünümü teyitsiz). Kuru provada 7 denemenin 3'ü kelime sınırıyla kalmıştı; sınırlar
genişletildi ama yeni sınırlarla kuru prova koşulmadı.

**YAKLAŞIMIM (öneri, bağlayıcı değil):** Diğer olayları tek tek taşımak sadece veri işi (`EVENT_KEY_VISUAL` +
`EVENT_BEATS`); önce test videosuyla kanıtlanmış kilit görsel, havuz listesi Bahadır'a gösterilir. Kıyı dev dalga en
yakın aday (aynı bölge görünümleri ve araç listesi kullanılabilir).

**Nerede yanılmış olabilirim:** Tek bir yapılandırılmış Kie videosu var; havuzdaki 16 olayın çoğu Seedance'te
denenmedi (özellikle V5 yana yatma, D5 otobüs, D1 sıra sıra araçlar). Kelime kapısı anlamı tam yakalamıyor
("The uprooted tree…" sökülme anını göstermeden geçti).

**Sıradaki somut adım:** Bahadır Telegram'dan bir sel üretimi bassın (TEST modu); Ayrıntı mesajı ve video kontrol
edilsin. Sonra: ölü kod listesi (legacy `generate_legacy_prompts` zinciri, skeleton boşluk doldurma,
`get_recent_beat1_verbs` + `recent_verbs`, bot legacy dalı) ayrı turda; ardından sıradaki olayın taşınması.

---

## 📋 DEVİR (ESKİ) — Marina, Şehir bölge görünümü, Heyelan (2026-10-02 kapanışı)

**DEĞİŞMEZLER (Bahadır kararı):** Kie çağrısı ve üretim sadece Bahadır'ın açık isteğiyle (Telegram'dan kendisi
basar). Push öncesi Railway boşta mı bakılır (deploymentLogs: son "başlatılıyor" sonrası "Pipeline tamamlandı" ya da
"İptal"). Kural/liste gevşetmek onay ister; sabit kural bütçesi 6, olay başına en fazla 3 anahtar grup.

**Durum (doğrulandı):** Son commit `862c608`, deploy `759957c7` SUCCESS, bot TEST modunda açık, 575 test yeşil.
- **Marina:** halat (`Mooring line snaps in a storm gust`) ve kontrolsüz yat olayları ÇIKTI (REMOVED_EVENTS=20).
  **Ders: tekne-tekneye çarpma Seedance'te çıkmıyor** (iki videoda da yat çarpmadan düzgün seyretti); su gücü olayları
  (wake, pontoon) iyi çıkıyor. Menüde marina = wake + pontoon. 2. kurala "Show only what is visible, never sounds."
  eklendi (sistem prompt'u sınırı 160 kelime).
- **Şehir bölge görünümü:** sel ve kıyı dalgada 6 görünüm (`REGION_VIEWS`, skeleton_pipeline), olay başına LRU,
  Telegram'da olaydan sonra "Bölge: hangi görünüm?" adımı (`uret:v:...`). Görünüm Combo Key'in yer parçasında
  `spot#görünüm`. Kıyı dalga sonucu "brown churning ... thick with debris".
- **Geçmiş:** `get_used_combos` artık TEST modunda biteni de sayar (olay/gemi/görünüm LRU'su); elle test durumu
  ("Test — YouTube atlandı") bilerek sayılmaz. İptal/bitmemiş üretim için görünüm süreç hafızası (deploy'da silinir).
- **Heyelan (ONAYLI):** `landslide_disasters`, 3 çamur akıntısı olayı (hızlı akıntı, yavaş kayma yok), kişi 2-8,
  stil ekinde "No readable signs, text or flags." Köprü noktası yol çökmesinden çıktı (çamur yola ulaşmadı).

**Açık gözlemler (karar Bahadır'da, kod yok):** kıyı dalga hikâyelerinde "brown" çoğunlukla son cümlede (ilk kare
temiz dalga olabilir); Doğu Asya'nın yeni öğeleri (klima, kablo) hikâyede geçmiyor, sadece stil ekinde; heyelanda
"cars slide", "roars" gibi kelimeleri kapı yakalamıyor.

**Nerede yanılmış olabilirim:** Bölge görünümlerinin videoda tutup tutmadığını yalnızca Bahadır'ın 1 Eki videoları
gösterdi (Doğu Asya tutmamıştı, metni değişti, yeni hali Kie'de denenmedi).

---

## 📋 DEVİR (ESKİ) — Tersane side launch (2026-09-27 kapanışı)

**DEĞİŞMEZLER (kullanıcı kararı):** Ücretli çağrı (GPT/Kie) açık onay olmadan çalıştırılmaz. **Tersane domain'i
düzelene kadar üretimde kullanılmaz** (Telegram'da Tersane'ye basılmaz). Side launch'ta gemi artık feribot DEĞİL:
**büyük yat (superyacht / large luxury motor yacht)**.

**Durum (doğrulandı):** TUR 24-28 main'de, CI yeşil, son deploy `69ec2fc4` (`fbaa0b2`) SUCCESS, 400 test.
- TUR 24 (`2eb3513`): görünür tetik, sahne fiziği, sahneye göre kısa stil eki (63-111 kelime), 45-60 kelimelik
  hikaye, K/L/M kapıları. **Kruvaziyer Kie testinde kabul edildi.**
- TUR 25-26: Tersane haksız retleri, Telegram'a deneme başına tek satır ret özeti, "unexpectedly" serbest.
- TUR 27-28: Tersane side launch (ağırlık ~%70, `EVENT_SHIP_ONLY` şu an Passenger Car Ferry, `REPEATABLE_EVENTS`,
  beat planı, N kapısı, `rank_candidates` ile son seçim olay ağırlığıyla). GPT dry-run'ları geçti (son: 4/5).

**Sorun (Kie'de doğrulandı): TUR 27-28 side launch Kie testleri başarısız, 3 video.** Son testte prompt "long side
faces camera", "about 50 m away", "same size and position throughout" dediği halde Seedance feribotu uzakta, burnu
önde, rıhtım ucundan düşürdü; 9. saniyede sahne kesmesi, ardından devrik gemi. **Sonuç: metinle kompozisyon kontrolü
yetmiyor.** Prompt'a kural eklemek bu sorunu çözmez.

**Sıradaki oturum (sırayla):**
1. `EVENT_SHIP_ONLY[SIDE_LAUNCH_EVENT]` süper yata çevrilsin (superyacht / large luxury motor yacht). Evrende
   "Luxury Motor Yacht" var; ayrı "Superyacht" tipi gerekiyorsa `SHIP_NAME_PATTERNS` ve testler de güncellenir.
   Side launch beat planı, stil eki ve kişi aralığı feribot varsayıyor; hepsi yata göre gözden geçirilir.
2. Görselden videoya akış: önce ilk kare görseli üretilir (süper yat yan indirme raylarında, uzun kenarı kameraya
   dönük), sonra Seedance first-frame ile canlandırılır. **Önce araştırma:** Kie'nin Seedance 2 Mini
   (`bytedance/seedance-2-fast`) için ilk kare / image-to-video desteği var mı, hangi parametreyle? Görsel üretimi
   hangi modelle yapılacak? Ücretli deneme kullanıcı onayıyla.
3. Kullanıcının eski başarılı side launch videosunun prompt'u ve ayarları bulunsun (Notion geçmişi, lokal dosyalar,
   eski scratch çıktıları). Neyin işe yaradığı oradan çıkarılır.

**Nerede yanılmış olabilirim:** 3 başarısız video tek bir modelle (Seedance 2 Mini, 480p) alındı; daha büyük model
kompozisyonu tutabilir, denenmedi. Tersane dışındaki domainlerin TUR 24 sonrası Kie sonucu sadece Kruvaziyer'de görüldü.

---

## 📋 DEVİR (ESKİ) — Telegram tetikleyici (2026-09-26 kapanışı)

**DEĞİŞMEZLER (kullanıcı kararı):** Ücretli çağrı (GPT/Kie) açık onay olmadan çalıştırılmaz. Cron YOK; her üretim
Telegram `/uret` → domain butonu ile. Restart politikası ON_FAILURE kalır, tekrar kontrol edilmez.

**Durum (doğrulandı):** `bot.py` Railway'de (@DeepMysterUretimBot, izinli sohbet tek chat ID; Railway Variables
TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID). Commit `55b1114` + panel `16a7677`, CI yeşil, deploy `ab56e339` SUCCESS, bot açılış
logu var. Gerçek Feribot testi (onaylı): 209 sn, YouTube private https://youtube.com/shorts/LrQwJxLLreo, Notion
`manual` + ferry_operations combo, Hareket 0.58, Kie kredisi 375 (video başı ~175). Kullanıcı Telegram'da 3 mesaj + videoyu
aldı. Panel: Tetikleme kartı, şemada Telegram kutuları, kayıtlarda tetik + domain. 322 test.

**Borç (doğrulanmadı):** `ab56e339` deploy'undan sonra `/uret` butonlarının geldiği kullanıcıdan teyit edilmedi
(bot logu temiz). Railway log API'si Feribot koşusunun senaryo satırlarını eksik döndürdü; 5 senaryonun 5'inin feribot
olduğu bu koşu için logla görülmedi (birim testle güvenceli, görülen 2 ret + seçilen senaryo feribot).

**Nerede yanılmış olabilirim:** Railway'in ALWAYS'u neden ON_FAILURE'a çevirdiği bilinmiyor (plan kısıtı tahmini,
API "Not Authorized"). Telegram token'ı sohbete yapıştırıldı; iş bitince @BotFather `/revoke` + `.env` ve Railway
güncellemesi önerildi, kullanıcı karar vermedi.

**Sıradaki somut adım:** Kullanıcı `/uret` ile butonları görür (basmadan). Sonra normal üretim akışı; YouTube token
haftalık yenileme kuralı aynen geçerli (`refresh_youtube_token.bat`). (7 Eki: geçersiz, Production'a geçildi.) (12 Eki düzeltme: YANLIŞ, uygulama hâlâ Testing; haftalık yenileme kuralı geçerli.)

---

## 📋 DEVİR (ESKİ) — Açık işler (2026-09-25, gece kapanışı)

**Durum (doğrulandı):** TUR 1-23 kodu `main`'de (son `b097590`), 279/279 test. Railway aktif deploy = `b097590`
(GitHub Actions `tests` yeşilse otomatik deploy, "Wait for CI"; tetikleyici 54618a0d). Çalışma imajında ffmpeg var
(railpack.json). Cron 2026-09-26'da kaldırıldı, üretim Telegram /uret ile. TUR 21 Kie doğrulaması: 2 video kullanıcı tarafından kabul edildi
(Video 2 bug'ları — durağan açılış, "the vessel", kargo, zayıf Beat 3 — çözüldü).

**Sıradaki somut adımlar:**
1. **Cuma 25 Eylül 16:30 TR'den ÖNCE:** YouTube token'ını yenile — `refresh_youtube_token.bat` (ilk kez komut satırından:
   `python scripts\refresh_youtube_token.py`, tarayıcıda DeepMyster hesabıyla onay). Sonra masaüstü kısayolu.
2. **Cuma 16:45 TR'den sonra:** ilk production cron koşusunun 10 maddelik kontrolü — Railway çalışma logları (kapılar,
   retry, preflight, Kie, indirme, YouTube), Notion'daki yeni `auto` kaydı (Durum, Hareket ARTIK DOLU olmalı, Beat1 Fiil,
   YouTube URL), Kie kredisi (koşu öncesi 726.0, `scratch/cron_credit_before.json`).
3. Ayrı iş: Google Cloud'da OAuth uygulamasını "In production" + doğrulama (7 günlük token sorunu kalıcı biter).
   (7 Eki: YAPILDI, uygulama Production. 1. maddedeki haftalık yenileme artık gerekmez.)
   (12 Eki düzeltme: YANLIŞ, uygulama hâlâ Testing. Bu iş açık; haftalık yenileme gerekli.)

**Bilerek açık:** P1 stil kilidi uzunluğu (cron hareket verisi bekliyor), U3 yön dönüşü ölçülmüyor, Kie kredi/dolar kuru
doğrulanmadı (video başı ~175 kredi), süreç dışarıdan öldürülürse Notion kaydı takılabilir (süpürücü yok).

**Nerede yanılmış olabilirim:** "Upload Başarısız" kayıtlarının lokal ölü token'dan geldiği çıkarımdır, loglarla
doğrulanmadı. ffmpeg'in Railway'de çalıştığı build logundan görüldü; kesin kanıt ilk cron'da Hareket alanının dolması.

---

## 🚨 KRİTİK REFERANS STANDARDI: DOĞUKAN METODOLOJİSİ & YARATICI SERBESTLİK

**Tarih / Karar:** 2026-09-11 (Dolunay direktifi — Yaratıcı Serbestlik Restorasyonu & Doğukan "Less is More" Mimarisi). **Güncelleme:** 2026-09-12 (kamera arketipleri, sivil/mürettebat kıyafet ayrımı, aksiyon kalite kapısı ve tam gemi çeşitliliği eklendi — aşağıdaki bölümlere bakın).

### 1. Yapılandırılabilir Süreli Tek Kesintisiz Çekim (Single Continuous Take)
Seedance 2 Mini'nin en yüksek fotogerçekçilik ve fiziksel tutarlılık sunduğu format **tek, kesintisiz, kamera kesmesi/kolajı içermeyen** plandır. Süre sabit değildir — `config.DEFAULT_DURATION` / `.env`'deki `DEFAULT_DURATION` ile kontrol edilir (şu an **15 saniye**):
- Çoklu sahne geçişleri ve ara kesmeler KESİNLİKLE YOKTUR.
- Dron akrobasisleri, yapay kamera dönüşleri (orbit) YOKTUR.
- Kamera, 3 arketipten biridir (`fixed_cctv`, `bystander_handheld`, `chase_pov`; bkz. bölüm 7).

---

### 2. Doğukan Metodolojisi ("Less is More" — 45–60 Kelimelik Yüksek Sinyalli Prompt)
Seedance 2 Mini karmaşık, 6 parçalı mekanik checklistleri değil; görsel sinyali yüksek, doğrudan ve net dili anlar:
- **Uzunluk:** **45–60 kelime** (TUR 24, 2026-09-26; önce 25–45). Eski 36 kelimelik hikaye 270-341 kelimelik stil ekinin yanında prompt'un %10'u kalıyor, Beat 3 yarım cümleye sığıyordu. Kapı M 40-65 dışını reddeder.
- **İçerik Formülü (Esnek):**
  `[Adıyla anılan gemi veya çevre olayı + aksiyon + fiziksel etki] + [Fiziksel Eylem & İnsan/Mekanizma Müdahalesi] + [Hâlâ süren Sonuç]`
- **Kamera ve ışık hikayenin içinde YOKTUR:** Simplifier kamera/ışık yazmaz; kamera, çekim yeri, kıyafet ve gerçekçilik kuralları stil kilidiyle (`style_lock_suffix`) arkadan eklenir. Kie retry'larında GPT sadece hikayeyi yeniden yazar, stil eki değişmez.
- **Few-Shot Kuralı:** Asla tek tip cümle kalıbı taklit edilmez; eylem odaklı, perspektif odaklı, mekanik gerilim veya atmosfer odaklı çeşitli sözdizimleri kullanılır.

---

### 3. Tersine Çevrilmiş Kontrol (Inversion of Control) & Geniş Denizcilik Katalizörleri
GPT bir "boşluk doldurucu" (Mad-Libs) değil; sahneyi tasarlayan **yaratıcı yönetmendir**:
- Python kodu gemi, nesne, başlangıç ve bitiş cümlelerini tek tek seçip GPT'ye dikte ETMEZ.
- Python **7 ilham alanından** (Feribot, Tersane/Kuru Havuz, Marina & Yat, Kruvaziyer + çevre odaklı Kıyı Hortumu, Şehir Afeti, Plaj) bir katalizör (alan + atanan gemi/olay/ortam) ve son işlenen konuların negatif listesini iletir. 2026-09-24'te 12 alandan 7'ye inildi (kargo evreni kaldırıldı).
- GPT senaryoyu atanan gemiyle (adıyla anarak, "the vessel" değil) ve bu alan içinde tasarlar.
- **Gemi evreni 9 tiptir, kargo YOKTUR:** kargo/tanker/konteyner/römorkör/balıkçı teknesi yazıcıya hiç önerilmez ve testler bu kelimeleri yasaklar. 71 senaryoluk referans kütüphanesi (8 kategoride) bu evrene göre temizlendi.

---

### 4. Organik ve Rol Odaklı İnsan Varlığı
- Her videoda yapay bir şekilde takoza koşan sarı yelekli adam klişesi YASAKTIR.
- İnsan varlığı sahnenin doğasına göre organik olmalıdır (dümen konsolundaki kaptan, vinç operatörü, rıhtım palamarcısı, korumaya çekilen personel veya sadece devasa gemi ölçeğini veren gözlemci).
- **Sivil/Mürettebat kıyafet ayrımı (2026-09-12 eklendi):** Mürettebat/personel/marina çalışanları turuncu-kırmızı-sarı PPE, tulum veya dalgıç kıyafeti giyer. Yolcular, tekne sahipleri, misafirler ve araç sürücüleri/yolcuları MÜRETTEBAT DEĞİLDİR — sıradan sivil kıyafet giyerler (mayo/resort kıyafeti güverte-havuz sahnelerinde, günlük kıyafet araç güvertesi sahnelerinde). Sivillere asla PPE giydirilmez.
- **Çevre odaklı domainler (2026-09-24):** Şehir/plaj/hortum prompt'larına gemi rolleri (ferry officer, car-deck) gitmez; sadece sivil kıyafet + acil durum personeli üniforması kuralı eklenir (gemi varsa marina/iskele işçisi PPE).

---

### 5. Semantik Negatif Hafıza (Anti-Tekrar)
- Tekrar engelleme sadece string eşleşmesi ile değil; Notion'dan gelen son 15-20 konunun GPT'ye `DO NOT REPEAT` negatif promptu olarak verilmesiyle sağlanır.
- **Durum (2026-09-12):** Notion veritabanı kuruldu ve `NOTION_ENABLED=True` — bu mekanizma artık AKTİF. Kurulumdan önce Notion devre dışıydı ve bu bölümdeki anti-tekrar sağlanamıyordu.

---

### 6. Merak Kuralı & Spoiler Yasağı
- Başlık ve açıklama sonucu baştan ele veremez (Örn: "Saved by Crew" ❌, "⚠️ Heavy Swell Slams Open Ro-Ro Ramp #Shorts" ✅).
- Başlık MAX 55 karakterdir ve doğrudan KRİZE odaklanır.

---

### 7. Kamera Arketip Sistemi (2026-09-12 eklendi)
Her üretimde Python ağırlıklı rastgele 3 kamera arketipinden birini seçer (GPT'ye ve deterministik "stil kilidi"ne aynı seçim aktarılır, çelişki olmaz):
- **`fixed_cctv`** (varsayılan/en sık) — sabit güvenlik/CCTV kamerası; dışarıdan çekimlerde gövde/pruva/üst yapı görünür olmalı, güverte/havuz/araç güvertesi gibi gemi-içi sahnelerde ise güverte mimarisi/korkuluklar yeterlidir.
- **`bystander_handheld`** — yolcu/izleyici elde telefon görüntüsü; çerçeveleme ilk anda sabitlenir ve TÜM SÜRE BOYUNCA değişmez (yavaş zoom/push-in dahil YASAK); korkuluk/pencere/lombar gibi bir sınır öğesi varsa sahne boyunca kadrajda kalmalıdır.
- **`chase_pov`** — yakındaki bir tekneden takip/kovalama POV'u; İKİ AYRI GEMİ zorunludur (gözlemci tekne + krizdeki ikinci gemi), tek gemi fırtına sahnesine düşülemez.

### 8. Aksiyon/Kalite Kapısı: `validate_high_action` (2026-09-12 eklendi)
`validate_silent_visibility` ile aynı retry döngüsünde çalışır. Senaryoda en az bir aktif tehlike/aksiyon kelimesi (collision, snap, flood, list, capsize...) yoksa reddedilir ve farklı bir katalizörle yeniden denenir — "sakin/rutin" sahneler (örn. bir aracın sorunsuzca rampaya girmesi) bu şekilde elenir.

---

## 🛠️ Hızlı Doğrulama Komutları

```bash
# Dry-run testi (Mock pipeline):
python main.py --dry-run

# Birim testleri (API çağrısı yok):
python -m unittest discover -s tests

# Tam dry-run: 5 senaryo, tüm kapılar (GPT ~$0.15, Kie yok):
python scripts/dry_run_full.py

# Canlı GPT-4o tekli üretim testi (eski betik, gerçek GPT):
python scripts/live_prompt_check.py

# 5 farklı alandan çeşitlilik stres testi (eski betik, gerçek GPT):
python scripts/batch_diversity_check.py

# Sistem sağlık kontrolü:
python main.py --check
```
