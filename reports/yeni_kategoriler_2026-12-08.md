# 🆕 Yeni menüsü: 6 yeni kategori (8 Ara 2026)

## Sonuç
- Commit: `7ed02ff` (push `master:main`, fd6949d..7ed02ff)
- CI: run 48016954791 yeşil (ffmpeg adımı sorunsuz, boş commit gerekmedi)
- Railway: deploy `265430df` SUCCESS (önceki 2534ce8a kaldırıldı). Push öncesi Railway boştaydı: son log 01:10 UTC'de
  tek bir Telegram "Bad Gateway" polling hatası, üretim yoktu.
- Kie, ücretli ya da gerçek GPT çağrısı yapılmadı. GPT sistem prompt'una kural eklenmedi. Hiçbir şey silinmedi.

## Testler
- Yeni dosya `tests/test_yeni_kategoriler.py`: 24 test.
- 9 parti sırayla, .venv, ön planda: [1abc] 404, [de] 263, fi 22, [ghijk] 325, [lmnopqr] 302, s 204 (araç sınırı 10 dk
  olduğu için s[c-e] 84 + s[f-z] 120 olarak iki alt partide), t 308 (PYTHONPATH=tests), [uvwxyz] 204, frame_axis 24.
- Toplam 2056 test, hepsi yeşil (önceki 2032 + 24 yeni).

## Kilit: 40 tohumluk snapshot
- Değişiklikten önce ve sonra aynı araçla 64 anahtar (tüm aktif olaylar + tüm modlar + pasif sürümler config ile).
- Mevcut 58 olay/mod diff 0. Yalnız 6 yeni mod farklı (öncesinde yoktu), 40 tohumda hata 0.
- Volkan bombaları dahil mevcut hiçbir moda dokunulmadı.

## En uzun kombinasyonlar (Python ile hesaplandı)
- 🏜 Kum fırtınası: 180 kelime / 1047 karakter (K3 M1 F1 L1 G3), 96 kombinasyon
- 🌉 Nehir taşkını ve köprü: 179 / 1018 (K3 M1 F2 L1 G1), 96 kombinasyon
- 🧊 Dev dolu fırtınası: 170 / 984 (K2 M2 F1 L1 G1), 64 kombinasyon
- 🪨 Falez çöküşü: 170 / 970 (K1 M2 F2 L2 G3), 48 kombinasyon
- 🌧 Yağmur bombası: 168 / 977 (K3 M1 F1 L2 G2), 72 kombinasyon
- 🌋 Lav patlaması: 215 / 1275 (K1 M1 F2 L1 G1), 64 kombinasyon

## Ne yapıldı
- `core/yeni_kategoriler.py`: 6 mod, metinler talimattan birebir. Prompt sırası:
  `0-4s: AÇILIŞ 4-9s: M 9-15s: F IŞIK KAMERA ORTAK_EK [MOD_EK] SETTING`. Hikâye koddan, GPT yok.
- Tekrar önleme: iskelet K|M|F son 5, K dönüşümlü (son len(K)-1 elenir; art arda aynı K gelmez), coğrafya son 2
  (yalnız 🎲 Rastgele, menü seçimi takılmaz), ışık son 1. Geçmiş Notion "Eksenler", ❌ İptal kayıtları sayılmaz;
  Notion okunamazsa süreç hafızası.
- Telegram: kategori menüsünde "🆕 Yeni" → 6 mod → coğrafya (menü + 🎲 Rastgele) → onay metni → ✅ Üret.
- Onay mesajı: mod, sürüm v1, kamera/orta/final/coğrafya/ışık, iskelet, "Önceki üretim iskeleti / Bu üretim iskeleti",
  kelime ve karakter. Yeni açılar "(yeni açı)" diye işaretli.
- Kie öncesi son denetim: prompt koddan yeniden kurulanla birebir, ortak ek ve mod eki var, yasak kökler yok.
- Notion üretim kaydı "Olay" Türkçe ad; caption (başlık/hashtag) 6 olay için kayıtlı, Paylaşımlar kategori seçenekleri
  ilk paylaşımda oluşur.

## Test kapsamı (istenen maddeler)
- Tüm kombinasyonlar ≤230 kelime ve ≤1400 karakter.
- Yasaklı fiil lint'i (shoved/pushed/slides/skids/spins/flips/tips over/rolls/tossed/crashes into/swerves into): 0.
- "a crowd" hiçbir cümlede yok; açılışlardaki kişi sayıları sayı kelimesiyle.
- Hiçbir setting'de Asya ülkesi/şehri yok.
- Lav modunda "rain" kökü 0.
- Dashcam ve güvenlik kamerası cümlelerinde "hand shake" yok, ";" ile bitiyor; diğerleri "; slight hand shake," ile.
- HAT 2 istisnası: yalnız kum K3, nehir K3, dolu K2 "yüksek" değil; diğer tüm K'ler yüksek.
- Sahte geçmişle iskelet son 5 tekrar yok, K art arda aynı değil, iptaller sayılmıyor.

## Notlar / açık konular
- Dolu G1 setting'inde "an American flag on a pole" var, ORTAK_EK ise "No readable signs, text or flags." diyor. Metin
  talimattan birebir bırakıldı; Kie çelişkili yorumlarsa G1'e bakılmalı.
- Yağmur bombası açılışında kişi yok (talimat böyle); kişi sayısı M1'de ("eight people").
- Yeni deploy açılışında "Conflict: terminated by other getUpdates" görüldü: eski ve yeni sürümün kısa çakışması.
- Telegram üretim testleri yapılmadı.
