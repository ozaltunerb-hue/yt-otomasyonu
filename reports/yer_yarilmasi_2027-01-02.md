# 🌍 Cadde yarılır: yarık kameranın önünde, tek simge, yeni orta ve final (2 Oca 2027)

Kie ve GPT çağrısı yapılmadı. Yalnız Cadde yarılır (v9) değişti; eski v7/v8 kalıpları ve diğer bütün modlar aynı.

## Ne değişti
- Açılış (Bahadır'ın metni birebir): yarık kameranın hemen önünde ve büyük, araba yarığa devriliyor, altı kişi zaten kameraya koşuyor.
- Simge yalnız simge cümlesinde; Setting cümlesinden çıktı. Lizbon'da "tram tracks" yok, düğme "Lizbon".
- Stil: "the fissure keeps widening" yerine "the asphalt keeps breaking". Yarık genişliği cümlesi aynen.
- Orta: O_COKUS pasif, O_CATLAK yeni, O_SU aynen. Final: F5 yeni, F2-F4 aynen.
- Onay metni yalnız aktif kodları gösterir. Onay, başlık ve kayıttaki kişi sayısı 8 yerine 6 (açılıştaki sayı).
- Kamera metinleri, seçim ekranı ve seçim koruması aynen.

## En uzun kelime / karakter (sınır 230 / 1400; 1760 birleşimin hepsi sığıyor)
| | K1 | K2 | K4 | G2 |
|---|---|---|---|---|
| Lizbon | 227 / 1357 | 227 / 1356 | 225 / 1344 | 201 / 1213 |
| New York | 230 / 1381 | 230 / 1380 | 228 / 1368 | 204 / 1237 |
| San Francisco | 227 / 1365 | 227 / 1364 | 225 / 1352 | 201 / 1221 |
| Seattle | 225 / 1356 | 225 / 1355 | 223 / 1343 | 199 / 1212 |
| Los Angeles | 226 / 1361 | 226 / 1360 | 224 / 1348 | 200 / 1217 |

## Testler
Yeni: tests/test_yer_yarilmasi_2oca.py (1760 metin birebir, tek simge, pasifler yok, kapılar, seçim koruması, Onay).

Önce 2617, sonra 2626 test, kırmızı yok. Diğer modların özetleri aynı.
