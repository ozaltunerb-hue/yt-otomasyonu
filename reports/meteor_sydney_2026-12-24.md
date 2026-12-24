# ☄️ Meteor Hat 1 · Sydney düzeltmesi (24 Aralık 2026)

Gerçek GPT/Kie çağrısı yapılmadı. Notion yalnız okundu. Değişen tek coğrafya Sydney (M2). Santa Monica, Lizbon ve New York bayt bayt aynı.

## 1) Bulgular

| | kaynak | açılış | insan | orta (4-9 sn) | deniz cümlesi | uzunluk |
|---|---|---|---|---|---|---|
| Hit | Notion 408d048d, 29 Eki, 0720c52 | meteor gökten iz bırakarak gelir, denize çarpar | 4 | şok dalgası: palmiyeler, kiremitler | yok | 203 kelime / 1187 karakter |
| 1. İlk Sydney | Notion 439d048d…48c5, 17 Ara 01:15 UTC, 90353ff | ilk karede çarpma | 4 | dalga yolu süpürür, **park halindeki arabaları götürür** | yok | 209 kelime / 1229 karakter |
| 2. İkinci deneme | Notion 439d048d…3d92, 17 Ara 03:21 UTC, 1fa6fd8 | 1 ile aynı | 4 | dalga yolu basar, **araba yok** | "The sea is empty open water, no cars, boats or objects floating in it." | 217 kelime / 1262 karakter |
| 3. Bu değişiklikten önceki kod | 72dedd1 | 1 ile aynı | **6** | 2 ile aynı | 2 ile aynı | 217 kelime / 1261 karakter |

- 2 ile 3 arasındaki tek fark "Four people" yerine "Six people" (17 Ara dolu sahne kuralı).
- Hit tabanı doğrulandı: koddaki `HIT_METEOR`, Notion kaydındaki prompt ile bayt bayt aynı. İzlenme sayısı (441.905) 17 Aralık raporundan alındı, YouTube'dan yeniden ölçülmedi.
- **Harbour Bridge** hit'te de Sydney prompt'larında da hiç geçmiyor. Yalnız Opera Binası var. Yeni simge eklemedim.

### Hit
```
0-4s: A blazing meteor tears across the sky trailing fire and smoke and slams into the sea just off the coast, erupting in a blinding flash and a towering column of water and steam. Four people run off right below. 4-9s: The shockwave hits the shore, snapping palm trees and ripping roof tiles off the villas. 9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks. Handheld footage from the high terrace of a seafront villa, looking out over the promenade and the open sea; the impact point is visible offshore from the first second; slight hand shake, the camera stays fixed on the bay, never tilting down or descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: modern glass houses stepped down a green hillside, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage.
```

### İlk Sydney (taban)
```
0-4s: In the very first frame a blazing meteor strikes the sea just off the coast, a huge column of water bursting into the sky. Four people run off right below. 4-9s: A giant wave slams onto the shore and sweeps across the coastal road, carrying the parked cars away. 9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks. Handheld footage from the high terrace of a seafront villa, looking out over the promenade and the open sea; the impact point is visible offshore from the first second; slight hand shake, the camera stays fixed on the bay, never tilting down or descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: Sydney Harbour, the Sydney Opera House close and large right behind, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage. The Sydney Opera House stays clearly recognizable and untouched.
```

### İkinci deneme
```
0-4s: In the very first frame a blazing meteor strikes the sea just off the coast, a huge column of water bursting into the sky. Four people run off right below. 4-9s: A giant wave slams onto the shore and floods the coastal road. 9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks. Handheld footage from the high terrace of a seafront villa, looking out over the promenade and the open sea; the impact point is visible offshore from the first second; slight hand shake, the camera stays fixed on the bay, never tilting down or descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: Sydney Harbour, the Sydney Opera House close and large right behind, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage. The sea is empty open water, no cars, boats or objects floating in it. The Sydney Opera House stays clearly recognizable and untouched.
```

## 2) Eski ve yeni Sydney prompt'u (K1, hit kamerası)

**Eski** (217 kelime / 1261 karakter)
```
0-4s: In the very first frame a blazing meteor strikes the sea just off the coast, a huge column of water bursting into the sky. Six people run off right below. 4-9s: A giant wave slams onto the shore and floods the coastal road. 9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks. Handheld footage from the high terrace of a seafront villa, looking out over the promenade and the open sea; the impact point is visible offshore from the first second; slight hand shake, the camera stays fixed on the bay, never tilting down or descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: Sydney Harbour, the Sydney Opera House close and large right behind, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage. The sea is empty open water, no cars, boats or objects floating in it. The Sydney Opera House stays clearly recognizable and untouched.
```

**Yeni** (230 kelime / 1361 karakter)
```
0-4s: In the very first frame a huge blazing meteor is already streaking low over the harbour, trailing fire and smoke; twelve people on the promenade already run. It strikes the sea; a towering water column erupts. 4-9s: A giant wave slams ashore; cars, taxis and a bus jam the coastal road. 9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks; the people and traffic flee away from the water, toward the camera. Handheld footage from the high terrace of a seafront villa, looking out over the promenade and the open sea; the impact point is visible offshore from the first second; slight hand shake, the camera stays fixed on the bay, never tilting down or descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: Sydney Harbour, the Sydney Opera House close and large right behind, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage. The harbour water stays open and empty. The Sydney Opera House stays clearly recognizable and untouched.
```

| istek | yeni cümle |
|---|---|
| 0. saniye aksiyon | "In the very first frame a huge blazing meteor is already streaking low over the harbour, trailing fire and smoke; twelve people on the promenade already run." |
| çarpma (final su sütunundan söz ettiği için gerekli) | "It strikes the sea; a towering water column erupts." |
| yol trafiği | "A giant wave slams ashore; cars, taxis and a bus jam the coastal road." |
| insanlar ve araçlar sona kadar | "…smashing the beach kiosks; the people and traffic flee away from the water, toward the camera." |
| boş su | "The harbour water stays open and empty." |

Kamera, simge, gerçekçilik ve "tek meteor" cümleleri taban ile aynı. İkinci denemenin nesne adı sayan deniz cümlesi Sydney'de yok.

**Bilmen gerekenler**
- 17 Aralık'ta meteorun gökte iz bırakarak gelmesini kaldırmıştık. Yeni açılış bu kuralı yalnız Sydney'de geri aldı.
- "at least a dozen" yerine "twelve people" yazıldı: kalabalık kuralı sayıyı rakamla istiyor.
- Trafik cümlesi 4-9 sn'de geliyor. İlk 4 saniyede araçlar metinde geçmiyor.
- "slams onto the shore" sığma için "slams ashore" oldu.

## 3) Menüde Sydney kameraları

| kamera | kelime / karakter | menüde |
|---|---|---|
| K1 Hit kamerası | 230 / 1361 | ✅ |
| K2 Karşı köşe | 230 / 1380 | ✅ |
| K4 Balkon | 231 / 1375 | ❌ gizli, 🎲 de seçmez |
| K5 Köşe çatı | 228 / 1363 | ✅ |
| G6 Yamaç yolundaki araba | 232 / 1372 | ❌ gizli, 🎲 de seçmez |
| G7 Tepe kafesi | 228 / 1347 | ✅ |

Hit cümlesi silinmeden 4 kamera sığıyor. K4 ve G6 da istenirse öneri: açılıştaki "huge" (1 kelime) çıkarsa K4, ayrıca trafik cümlesindeki "taxis" çıkarsa G6 da sığar. Uygulamadım, karar senin.

## 4) Rio

Dokunulmadı. M1 Rio pasif: kamera denize bakıyor, Christ the Redeemer kameranın arkasında kalıyor (yön sorunu çözülmedi).

## 5) Testler

- Yeni dosya: `tests/test_meteor_sydney_24ara.py` (7 test). K1 tam metni ve beş yeni cümle her kamerada birebir kontrol ediliyor. Menü, 🎲 ve diğer coğrafyaların değişmediği de testte.
- Eski Sydney metnini bekleyen 4 test dosyası güncellendi: `test_hat1`, `test_goz_hizasi_17ara_gece`, `test_meteor_ates_su_17ara_sabah`, `test_simge_17ara`.
- Senin onayınla 4 dosyaya yalnız meteor muafiyeti eklendi: `test_ates_hit_birebir_22ara4`, `test_sel_birebir_23ara`, `test_sel_menu_23ara`, `test_kopru_v4_23ara`. Fixture'lar değişmedi.
- 640 Hat 1 birleşiminin değişiklik öncesi ve sonrası karşılaştırıldı: yalnız Sydney değişti.
- **Tam paket: 2497 test, 0 hata, 0 başarısız** (önceki 2490 + yeni 7). 8 parça, boş bellek az olduğu için aynı anda 3 parça; donan parça olmadı. Ağ denemesi 0.
- **Golden-lock yeşil** (tek başına da 4/4): ateş hortumu 5, ani sel 9 coğrafya. Test ve fixture değişmedi.

## 6) Muafiyet satırlarının diff'i

Çıkarılan anahtarlar yalnız `hat1:meteor`, `hat1_full:meteor`, `kamera:meteor` ve `runs` içindeki `meteor`. Ateş hortumu, ani sel ve köprü için hiçbir satır eklenmedi, silinmedi ya da gevşetilmedi. `test_ates_hit_birebir_22ara4` içindeki `26 → 24` iki meteor anahtarının sayısıdır. Aynı dosyada ani sel ve köprünün, `test_sel_birebir_23ara` ile `test_sel_menu_23ara` içinde köprünün karşılaştırma dışı olması 23 Aralık'tan kalmadır.

Muafiyetin açıkta bıraktığı diğer meteor şehirleri `test_meteor_sydney_24ara.py` içinde değişiklik öncesi bayt özetiyle kilitlendi (48 birleşim).

```diff
diff --git a/tests/test_ates_hit_birebir_22ara4.py b/tests/test_ates_hit_birebir_22ara4.py
index b532fca..afae6a6 100644
--- a/tests/test_ates_hit_birebir_22ara4.py
+++ b/tests/test_ates_hit_birebir_22ara4.py
@@ -237,4 +237,6 @@ class TestDigerleriDegismedi(unittest.TestCase):
             want.pop(key)
         want.pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
+        for key in ("hat1:meteor", "hat1_full:meteor"):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
+            want.pop(key)
         now = {}
         for v in ds.all_views():
@@ -244,9 +246,9 @@ class TestDigerleriDegismedi(unittest.TestCase):
             rows = [f"{key!r}|{p}" for key, p in h1.combos(mod, active_only=False)]
             now["hat1_full:" + mod] = {"n": len(rows), "sha": _sha_rows(rows)}
-        self.assertEqual(len(want), 26)
+        self.assertEqual(len(want), 24)   # 24 Ara: meteor çıktı (26)
         for key, val in want.items():
             self.assertEqual(now.get(key), val, key)
         fire = {"hat1:ates", "hat1_full:ates", "hat1_full:ates_yandan", "hat1:sel", "hat1_full:sel",
-                "yeni:nehir_kopru"}
+                "yeni:nehir_kopru", "hat1:meteor", "hat1_full:meteor"}
         self.assertEqual(set(now) - set(want), fire)
 
diff --git a/tests/test_kopru_v4_23ara.py b/tests/test_kopru_v4_23ara.py
index b5496ad..89b9e20 100644
--- a/tests/test_kopru_v4_23ara.py
+++ b/tests/test_kopru_v4_23ara.py
@@ -246,4 +246,8 @@ class TestAyni(unittest.TestCase):
         self.assertIn("hat1:ates", want["prompts"])
         self.assertIn("hat1_full:sel", want["prompts"])
+        for d in (want, now):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
+            for part, key in (("prompts", "hat1:meteor"), ("prompts", "hat1_full:meteor"), ("menus", "kamera:meteor"),
+                              ("runs", "meteor")):
+                d[part].pop(key)
         for part in want:
             self.assertEqual(now[part], want[part], part)
diff --git a/tests/test_sel_birebir_23ara.py b/tests/test_sel_birebir_23ara.py
index bfcff61..3c8cebc 100644
--- a/tests/test_sel_birebir_23ara.py
+++ b/tests/test_sel_birebir_23ara.py
@@ -172,4 +172,6 @@ class TestDigerleriDegismedi(unittest.TestCase):
         self.assertEqual(len(want), 30)
         want.pop("yeni:nehir_kopru"), now.pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
+        for key in ("hat1:meteor", "hat1_full:meteor"):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
+            want.pop(key), now.pop(key)
         self.assertEqual(now, want)
 
diff --git a/tests/test_sel_menu_23ara.py b/tests/test_sel_menu_23ara.py
index b771293..f5c3f86 100644
--- a/tests/test_sel_menu_23ara.py
+++ b/tests/test_sel_menu_23ara.py
@@ -172,4 +172,8 @@ class TestAyni(unittest.TestCase):
         want["prompts"].pop("yeni:nehir_kopru"), now["prompts"].pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
         want["menus"].pop("mod:yeni:nehir_kopru"), now["menus"].pop("mod:yeni:nehir_kopru")   # 23 Ara (5. tur): köprüde göz hizası çıktı
+        for d in (want, now):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
+            for part, key in (("prompts", "hat1:meteor"), ("prompts", "hat1_full:meteor"), ("menus", "kamera:meteor"),
+                              ("runs", "meteor")):
+                d[part].pop(key)
         for part in want:
             self.assertEqual(now[part], want[part], part)
```
