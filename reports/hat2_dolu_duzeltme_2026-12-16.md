# Hat 2 dolu hatası + Onay kapısı düzeltmesi (16 Ara 2026)

## 1) Kök neden

Railway logu, 16 Ara 16:58:28 TR (13:58:28 UTC), deploy 82239e57:

```
DeepMysterBot | ERROR | Telegram handler hatası: 'Giant hail under a green supercell in Dallas'
  File "/app/bot.py", line 1185, in _on_hat2       -> await produce(...)
  File "/app/bot.py", line 2854, in produce         -> "event": selection_label(event)
  File "/app/bot.py", line 1807, in selection_label -> return EVENT_LABELS[event]
KeyError: 'Giant hail under a green supercell in Dallas'
```

- Bot "🚀 Üretim başladı" mesajını attıktan sonra `produce()` Telegram rapor nesnesini kurarken olayın Türkçe etiketini
  arıyor. Hat 2 olayı ne `EVENT_LABELS`'ta ne `CODE_EVENT_LABELS`'ta vardı, `selection_label` KeyError attı.
- Hata `produce()`'un `try` bloğundan ÖNCE oluştu. Bu yüzden pipeline hiç başlamadı (senaryo yok, Onay yok, Kie
  yok, kredi harcanmadı). Hatayı yalnız Telegram'ın genel hata yakalayıcısı loga yazdı, sohbete mesaj gitmedi.
- 4dd616f'deki St. Louis → Dallas değişikliği sebep değil. Hat 2 olayı ilk günden etiket sözlüğünde yoktu
  (`git log -S "green supercell" -- bot.py` boş). Önceki St. Louis adıyla da aynı hata çıkardı. Testler `produce`'u
  hep sahte `run_pipeline` ile ya da `_on_hat2`'yi yalnız menü adımında sınadığı için yakalanmadı.
- Hat 2'nin pipeline tarafı sağlam: mock ile çalıştırınca prompt kuruluyor, Onay'a kadar geliyor.

Tek kameralı modlarda Onay atlanmıyor. Onay pipeline'ın içinde (`main.before_submit`), menü yolundan bağımsız. Hat 2'de
kamera menüsü de atlanmıyor (K1 + 🎲 gösteriliyor). Akışın kırıldığı tek yer yukarıdaki etiket hatasıydı.

## 2) Yapılanlar

### Hat 2 dolu yeşil supercell onarımı
- `bot._register_hat2_labels()`: Hat 2 modlarının olayları (eski St. Louis adı dahil) `CODE_EVENT_LABELS`'a
  "🆕 Hat 2 / 🧊 DOLU · YEŞİL SUPERCELL" olarak giriyor.
- `selection_label` artık bilinmeyen olayda KeyError atmıyor, olay adını döndürüyor.
- Prompt metnine dokunulmadı (`core/hat2.py` değişmedi): Dallas, Reunion Tower tarifi, tek kamera (arka kapı, göğüs
  hizası) aynen.

### ✋ Onay kapısı (bütün modlar)
- Tek kontrol noktası `infrastructure/kie_client.py` → `KieClient._create_task` (Kie'ye ücretli createTask isteğini atan
  tek yer). Bütün modlar (Hat 1, Hat 2, 🆕 Yeni, şablon, /kayitli, tek veya çok kamera) buradan geçiyor.
- ✅ basılınca bot, Onay mesajında gösterilen prompt için tek kullanımlık izin veriyor (`grant_approval`).
  `_create_task` aynı prompt'un iznini tüketiyor. İzin yoksa istek atılmıyor, `⛔ ONAY KAPISI` diye loglanıyor ve
  `ApprovalMissingError` fırlıyor. İzin prompt'a bağlı: Onay'da gösterilenden farklı bir metin gidemez. Aynı izin iki
  kez kullanılamaz.
- Bottaki ✋ Onay artık her modda zorunlu, YAYIN modu dahil. Menüdeki "✋ Onay" düğmesi Onay'ı kapatamıyor, basınca
  "✋ Onay zorunlu" notu çıkıyor. /yayin metinleri buna göre güncellendi.
- Not: ✅ olmadan Kie'yi çağıran eski elle betikler (`scripts/run_kie_batch.py`, `scripts/real_generation_check.py`)
  artık kapıya takılır. Bilerek böyle bırakıldı (kural: Onay'sız istek yok).

### Sessiz hata yok
- `bot.produce` artık bir güvenlik ağı: etiket, ayar, rapor kurulumu dahil her hata Telegram'a gidiyor.
- Mesaj biçimi: `❌ Üretim durdu: <aşama> — <kısa hata>`. Kie task açılmadıysa alt satırda `Kredi harcanmadı.`
- Aşamalar `main.py`'de izleniyor: `hazırlık` (bot), `senaryo`, `prompt kurma`, `Onay`, `Kie`, `indirme / teslim`.
  Kie task açılınca `credit_spent` işaretleniyor.
- Kullanıcı iptali (❌) ve Onay süresinin dolması hata sayılmıyor, eski mesajlar aynen kalıyor.

### 🌧 Yağmur bombası menüden çıktı
- `core/yeni_kategoriler.MODES_PASIF`'e eklendi (kum fırtınası gibi). Menüde yok, üretilmez. Kod, metinler ve v5
  duruyor.

## 3) Değişen dosyalar

| Dosya | Değişiklik |
|---|---|
| `bot.py` | Hat 2 etiketleri, KeyError'suz `selection_label`, `produce` güvenlik ağı + `stop_text`, Onay zorunlu, ✅ → `grant_approval` |
| `infrastructure/kie_client.py` | Onay kapısı: `grant_approval` / `consume_approval` / `ApprovalMissingError`, kontrol `_create_task`'ta |
| `main.py` | Aşama takibi (`STAGE_*`), hata sonuçlarına `stage` + `credit_spent` |
| `core/yeni_kategoriler.py` | `yagmur_bombasi` → `MODES_PASIF` |
| `tests/test_hat2_onay_16ara4.py` | Yeni, 19 test |
| `tests/test_asama6_yeni.py`, `test_birlesik_16ara.py`, `test_test_turu_16ara3.py` | Yağmur metin testleri pasifi test süresince kaldırarak sürüyor |
| `tests/test_kamera_simge.py`, `test_mod_duzeltme_16ara2.py`, `test_yeni_kategoriler.py` | Menü / kapsam / en uzun prompt beklentilerinden yağmur çıktı (`LONGEST_16ARA4`) |
| `tests/test_donma_firtina.py` | Etiket sözlüğüne Hat 2 olayları |
| `tests/test_telegram_bot.py` | Hata mesajı yeni biçim |
| `tests/test_tur29_infra.py` | YAYIN'da ve düğmeyle Onay kapanmıyor |

## 4) Testler (gerçek Kie / GPT / Notion / Telegram çağrısı yok)

Yeni `tests/test_hat2_onay_16ara4.py`:
- Hat 2: Telegram `✅ Üret` → "🚀 Üretim başladı" → Onay mesajı gelir; Onay'da Dallas ve Reunion Tower var, St. Louis /
  Gateway Arch yok, prompt 4dd616f ile birebir. ❌ → Kie'ye POST 0. ✅ → Onay'daki prompt birebir, tek POST.
- Her mod (Hat 2, Hat 1'in 9 aktif modu, 🆕 Yeni'nin 3 aktif modu, 🔥 Mahalle / 🚁 Helikopter tahliyesi, kasırga, yer
  yarılması, baraj; ayrıca GPT'li normal hat): Onay hiç gösterilmezse POST 0 ve aşama "Onay"; ❌'de POST 0; ✅'de tam bir
  POST, Onay'daki prompt'la aynı. Gerçek `main.run_pipeline` + gerçek `_create_task`, yalnız HTTP katmanı sahte.
- Kapı birim testleri: izinsiz istek reddedilir ve loglanır; izin prompt'a bağlı ve tek kullanımlık; onay kancası
  olmayan eski yol da takılır; ✅'den önce izin yok.
- Sessiz hata: pipeline öncesi hata (16:58'deki durum), pipeline çökmesi, her aşamanın hatası → "❌ Üretim durdu: ...",
  kredi notu doğru. İptal hata sayılmaz.
- Yağmur bombası menüde yok, kodla da üretilemez.

Sonuç: **2262 test, hepsi yeşil** (önceki 2243 + yeni 19). Bellek yetmediği için tam paket
`scripts/run_tests_offline.py --modules` ile 4 gruba bölünüp sırayla koşuldu: 754 + 485 + 391 + 632 = 2262; hata 0,
başarısız 0, engellenen ağ denemesi 0, gerçek dosyalarda değişiklik yok.

## 5) Commit / deploy

- Commit: **c2ff2b4** (`git push origin master:main`, 4dd616f..c2ff2b4). Push öncesi Railway boştaydı (son kayıt
  13:58 UTC Hat 2 hatası, devam eden deploy yok).
- GitHub Actions CI 49829368051: **success**.
- Railway deploy **ae587d81: SUCCESS** (16 Ara 18:11 TR); 82239e57 REMOVED.
- Test sayısı: **2262, hepsi yeşil**.
