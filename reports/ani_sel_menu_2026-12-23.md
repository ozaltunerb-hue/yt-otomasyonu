# 🌊 Ani sel: kamera menüsü temizliği (23 Aralık, 3. tur)

Yalnız "⭐ Hit kopyası (ani sel) · HAT 1" modunun kamera menüsü değişti. Prompt metinlerine dokunulmadı. Gerçek GPT/Kie
denemesi yapılmadı.

## Menüde kalan kameralar

Parantez içindeki sayı, o coğrafyanın en uzun aracıyla kelime sayısı (sınır 230).

| Coğrafya | Menüde görünen kameralar | Menüden kalkan yüksek kameralar |
|---|---|---|
| Chicago | Hit kamerası (225), Balkon (230) | Karşı köşe, Köşe çatı |
| New York | Hit kamerası (227) | Karşı köşe, Balkon, Köşe çatı |
| Seattle | Hit kamerası (220), Balkon (225), Köşe çatı (228) | Karşı köşe |
| Dallas | Hit kamerası (220), Balkon (225), Köşe çatı (228) | Karşı köşe |
| Rio | Hit kamerası (221), Balkon (226), Köşe çatı (229) | Karşı köşe |
| Toronto | Hit kamerası (223), Balkon (228) | Karşı köşe, Köşe çatı |
| Köln | Hit kamerası (223), Balkon (228) | Karşı köşe, Köşe çatı |
| Hamburg | Hit kamerası (219), Karşı köşe (230), Balkon (224), Köşe çatı (227) | yok |
| Londra | Hit kamerası (222), Balkon (227), Köşe çatı (230) | Karşı köşe |

- Dükkân vitrini (göz hizası) bütün coğrafyalardan kalktı. Bu modda açık olan tek göz hizası kamera oydu.
- En uzun seçilebilir prompt: 230 kelime / 1.398 karakter (Hamburg + Karşı köşe).

## Kural

- Kamera, coğrafyanın bütün araçlarıyla sınıra sığıyorsa görünür. Seattle ve Dallas'ta Karşı köşe yalnız gümüş minibüsle
  sığıyordu, talimattaki tabloya uygun olarak kalktı.
- Gizlenen çift menüde yok, 🎲 seçmez, eski Telegram mesajındaki düğmeye basılırsa "Geçersiz seçim" döner.
- Kamera kodları ve metinleri silinmedi.

## Bilinmesi gereken

- New York'ta tek kamera kaldı: art arda New York üretilirse kamera hep aynı olur.
- Coğrafya 🎲 Rastgele iken Karşı köşe seçilirse sonuç hep Hamburg olur (sığan tek coğrafya).
- Kamera seçim özetindeki "🎲 Rastgele, iki gruptan" yazısı bu modda "🎲 Rastgele" oldu (artık tek grup var).

## Değişmeyenler (değişiklikten önce alınan kayıtla karşılaştırıldı)

- Ani selin bütün prompt metinleri bayt bayt aynı (pasif coğrafya, pasif final ve gizlenen kameralar dahil).
- Diğer bütün modların promptları, coğrafya menüleri ve kamera menüleri aynı. Diğer HAT 1 modlarında 40'ar tohumlu üretim de
  aynı.
- 🔥 Ateş hortumu: `HIT_ATES` ve bütün coğrafyalardaki promptu aynı.

## Testler

8 parça: 232 + 321 + 239 + 395 + 422 + 289 + 256 + 317 = **2.471 test, 0 hata, 0 başarısız** (38 atlanan). 11 yeni test
(`tests/test_sel_menu_23ara.py`). Dükkân vitrinini ve eski sığma sayısını bekleyen 4 eski test yeni karara göre güncellendi.

## Commit ve deploy

- Push öncesi Railway kontrolü: canlı `db6f73e8` (2016001) SUCCESS, devam eden deploy yok.
- Kod commit'i **`340c295`**, push `master:main` (bekleyen `e750816` rapor commit'i de gitti). CI (GitHub Actions, run
  51316238499): **success**.
- Railway deploy **`6568216f`: SUCCESS**.
