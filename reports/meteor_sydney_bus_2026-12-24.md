# ☄️ Meteor Sydney · "bus" çıkarıldı (24 Aralık 2026)

Gerçek GPT/Kie çağrısı yapılmadı. Taban: 3f53521.

## 1) Değişiklik

Sebep: 12:00 Sydney K1 testinde yaklaşık 8. saniyede bir araba otobüse dönüştü. Otobüs yalnız 4-9 sn cümlesinde geçiyordu.

- Eski: "A giant wave slams ashore; cars, taxis and a bus jam the coastal road."
- Yeni: "A giant wave slams ashore onto the coastal road packed with cars and taxis."

Final cümlesi, Opera Binası, kamera ve diğer bütün cümleler aynı. Sydney promptlarının hiçbirinde "bus" yok (gizli kameralar dahil).

Prompt dışında bir satır daha değişti: Onay ekranındaki Sydney kontrol notu "arabalar, taksiler ve otobüs yalnız sahil yolunda mı" diye soruyordu, "ve otobüs" çıkarıldı.

Not: cümle ilk kareye ait değil. Arabalar ve taksiler 0-4 sn metninde hâlâ geçmiyor.

## 2) Yeni Sydney promptu (K1, 230 kelime / 1366 karakter)

```
0-4s: In the very first frame a huge blazing meteor is already streaking low over the harbour, trailing fire and smoke; twelve people on the promenade already run. It strikes the sea; a towering water column erupts. 4-9s: A giant wave slams ashore onto the coastal road packed with cars and taxis. 9-15s: The falling water column crashes onto the promenade as a white, foaming flood, smashing the beach kiosks; the people and traffic flee away from the water, toward the camera. Handheld footage from the high terrace of a seafront villa, looking out over the promenade and the open sea; the impact point is visible offshore from the first second; slight hand shake, the camera stays fixed on the bay, never tilting down or descending; no zoom, no cuts, no person, face or tall building close to the camera. Setting: Sydney Harbour, the Sydney Opera House close and large right behind, overcast grey sky. All people are ordinary civilians in everyday clothes, no hazmat suits, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. Only one meteor and nothing else falls; the water stays white, foaming and steaming, never a brown tsunami wall; every hit leaves lasting damage. The harbour water stays open and empty. The Sydney Opera House stays clearly recognizable and untouched.
```

## 3) Menüdeki Sydney kameraları

| kamera | kelime / karakter | menüde |
|---|---|---|
| K1 Hit kamerası | 230 / 1366 | ✅ |
| K2 Karşı köşe | 230 / 1385 | ✅ |
| K4 Balkon | 231 / 1380 | ❌ gizli, 🎲 de seçmez |
| K5 Köşe çatı | 228 / 1368 | ✅ |
| G6 Yamaç yolundaki araba | 232 / 1377 | ❌ gizli, 🎲 de seçmez |
| G7 Tepe kafesi | 228 / 1352 | ✅ |

Balkon K4 geri gelmedi: eski ve yeni cümle ikisi de 14 kelime, toplam azalmadı. K4 sınırı (230) 1, G6 2 kelime aşıyor.

## 4) Testler

- **Tam paket: 2498 test, 0 hata, 0 başarısız** (önceki 2497 + yeni 1). 8 parça, aynı anda 3. Ağ denemesi 0.
- **Golden-lock yeşil.** Test ve fixture değişmedi.
- `test_meteor_sydney_24ara.py`: bayt kontrolü yeni cümleye göre güncellendi, `test_no_bus_anywhere` eklendi.
- 640 Hat 1 birleşiminin öncesi ve sonrası karşılaştırıldı: yalnız Sydney'nin 6 birleşimi değişti, onlarda da yalnız bu cümle.

## 5) Meteor muafiyeti

4 test dosyasında bu turda **değişiklik yok, diff boş**. Muafiyet meteoru anahtar adıyla çıkardığı için yeni metni zaten kapsıyor. Diğer karşılaştırmalar aktif. 3f53521'de eklenen, hâlâ geçerli satırlar:

```diff
diff --git a/tests/test_ates_hit_birebir_22ara4.py b/tests/test_ates_hit_birebir_22ara4.py
index b532fca..afae6a6 100644
--- a/tests/test_ates_hit_birebir_22ara4.py
+++ b/tests/test_ates_hit_birebir_22ara4.py
@@ -236,6 +236,8 @@ class TestDigerleriDegismedi(unittest.TestCase):
         for key in ("hat1:sel", "hat1_full:sel"):   # 23 Ara: ani sel bilerek değişti (test_sel_birebir_23ara kilitli)
             want.pop(key)
         want.pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
+        for key in ("hat1:meteor", "hat1_full:meteor"):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
+            want.pop(key)
         now = {}
         for v in ds.all_views():
             ps = v["prompts"]()
@@ -243,11 +245,11 @@ class TestDigerleriDegismedi(unittest.TestCase):
         for mod in h1.MODES:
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
@@ -245,6 +245,10 @@ class TestAyni(unittest.TestCase):
         now = json.loads(json.dumps(snapshot()))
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
@@ -171,6 +171,8 @@ class TestDigerleriDegismedi(unittest.TestCase):
                 now["hat1_full:" + mod] = {"n": len(rows), "sha": _sha_rows(rows)}
         self.assertEqual(len(want), 30)
         want.pop("yeni:nehir_kopru"), now.pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
+        for key in ("hat1:meteor", "hat1_full:meteor"):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
+            want.pop(key), now.pop(key)
         self.assertEqual(now, want)
 
     def test_fire_tornado_locked(self):
diff --git a/tests/test_sel_menu_23ara.py b/tests/test_sel_menu_23ara.py
index b771293..f5c3f86 100644
--- a/tests/test_sel_menu_23ara.py
+++ b/tests/test_sel_menu_23ara.py
@@ -171,6 +171,10 @@ class TestAyni(unittest.TestCase):
         self.assertIn("hat1_full:sel", want["prompts"])
         want["prompts"].pop("yeni:nehir_kopru"), now["prompts"].pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
         want["menus"].pop("mod:yeni:nehir_kopru"), now["menus"].pop("mod:yeni:nehir_kopru")   # 23 Ara (5. tur): köprüde göz hizası çıktı
+        for d in (want, now):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
+            for part, key in (("prompts", "hat1:meteor"), ("prompts", "hat1_full:meteor"), ("menus", "kamera:meteor"),
+                              ("runs", "meteor")):
+                d[part].pop(key)
         for part in want:
             self.assertEqual(now[part], want[part], part)
```
