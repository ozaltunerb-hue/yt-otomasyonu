# ⛰️ Heyelan · Hit kopyası HAT 1 · Amalfi = 11 Aralık Rio promptu birebir (26 Aralık 2026)

Gerçek GPT/Kie çağrısı yapılmadı. Taban: e21d4b3. Değişen seçenek yalnız Amalfi (L10).
Referans: Notion 433d048d-625e-8139-9d05-e8d0a32a153a (commit 5ccff3b, 11 Aralık üretimi, 15 Aralık paylaşımı). Metin Notion kaydından okundu.

## 1) Yan yana tam metin (K1 Hit kamerası)

| 11 Aralık Rio (182 kelime / 1125 karakter) | Yeni Amalfi K1 (193 kelime / 1213 karakter) |
|---|---|
| A massive brown torrent bursts through a drenched Rio de Janeiro hillside neighborhood of brick houses below the Christ the Redeemer statue, instantly transforming the main street into a churning river. Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked school bus, chaos still unfolding. Handheld footage shot by a person standing on the high steps at the edge of the village square, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera; all people stay at middle or far distance. The Christ the Redeemer statue stays standing and untouched in the background. | A massive brown torrent bursts through a drenched hillside neighborhood of Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above the sea, below a church with a majolica-tiled dome, instantly transforming the main street into a churning river. Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked city bus, chaos still unfolding. Handheld footage shot by a person standing on the high steps at the edge of the village square, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera; all people stay at middle or far distance. Positano's majolica-tiled church dome stays standing and untouched in the background. |

Farklar tam olarak 3 parça (test doğruluyor):

| # | Rio | Amalfi |
|---|---|---|
| 1 | a drenched Rio de Janeiro hillside neighborhood of brick houses below the Christ the Redeemer statue | a drenched hillside neighborhood of Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above the sea, below a church with a majolica-tiled dome |
| 2 | a parked school bus | a parked city bus |
| 3 | The Christ the Redeemer statue stays standing and untouched in the background. | Positano's majolica-tiled church dome stays standing and untouched in the background. |

"Real time..." ve "Nonstop action..." cümleleri Amalfi'de yok.

## 2) K2 Karşı köşe (200 kelime / 1252 karakter)

K1'den tek farkı kamera konumu: "on the high steps at the edge of the village square" yerine "on the balcony of a house on the opposite corner of the village square, at the same height".

> A massive brown torrent bursts through a drenched hillside neighborhood of Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above the sea, below a church with a majolica-tiled dome, instantly transforming the main street into a churning river. Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked city bus, chaos still unfolding. Handheld footage shot by a person standing on the balcony of a house on the opposite corner of the village square, at the same height, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera; all people stay at middle or far distance. Positano's majolica-tiled church dome stays standing and untouched in the background.

## 3) Menü ve araç

- Amalfi menüsünde K1, K2 ve 🎲 var. K4, K5 ve G2 menüden ve 🎲'dan çıktı; elle istenirse de üretim reddedilir.
- 🎲 artık K1 ve K2 arasından seçer. 25 Aralık'taki "K1 en sonda" kuralı kaldırıldı.
- Araç hep "city bus", rotasyon kapalı.

## 4) Bilmen gerekenler

1. **Dolu sahne kapısı hit metnini reddediyordu.** Kapı "at full speed" ifadesini şart koşuyor ve "middle or far distance" ifadesini yasaklıyor; hit metninde birincisi yok, ikincisi var. Bu iki şart yalnız bayt bayt doğru Amalfi metninde aranmıyor. Tek harf farkta ve diğer coğrafyalarda (Rio, Los Angeles) kapı aynen çalışıyor (testli).
2. **Kie'den hemen önce ikinci bir kontrol var:** Amalfi metni, 11 Aralık promptu + 3 değişiklikle bayt bayt aynı değilse gönderilmez.
3. **Hit'teki yön aynen kaldı:** insanlar "towards higher ground" koşuyor.

## 5) Testler

- **Tam paket: 2509 test, 0 hata, 0 başarısız.** Ağ denemesi 0.
- **Golden-lock yeşil**, test ve fixture değişmedi.
- Yeni kilit `tests/test_amalfi_birebir_kilidi.py`: K1 ve K2 tam metni koddan bağımsız yazılı, tek harf değişirse kırmızı. K1'in Rio'dan tam 3 parçayla, K2'nin K1'den yalnız kamerayla ayrıldığını da doğruluyor.
- `test_heyelan_amalfi_25ara.py` yeni metne göre güncellendi; L1-L9 kilidi (180 birleşim) aynı özetle duruyor.
- Bütün Hat 1 modları önce/sonra karşılaştırıldı: 5019 kayıttan yalnız L10'a ait olanlar değişti.
- **İlk koşuda 4 genel kural testi kırmızıydı**, çünkü 16-22 Aralık kuralları bu talimatla çelişiyor. Yalnız L10 için istisna eklendi, diğer coğrafya ve modlarda kurallar aynen denetleniyor:
  - `test_buyuk_duzeltme_22ara.py`: "Nonstop action..." cümlesi Amalfi'de aranmıyor.
  - `test_toplu_17ara.py`: "far distance" yasağı yerine Amalfi'de bayt kontrolü.
  - `test_goz_hizasi_17ara_gece.py` (2 test): G2 Amalfi'de kapalı.
- İkinci koşuda 40 parçanın ikisi takıldı ve durduruldu. Aynı modüller tek tek ve aynı gruplar hâlinde yeniden koşuldu, hepsi yeşil; takılma tekrarlanmadı, nedeni bulunamadı.
