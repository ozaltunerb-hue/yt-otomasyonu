# ⛰️ Heyelan · Hit kopyası HAT 1 · Amalfi Kıyısı / Positano (25 Aralık 2026)

Gerçek GPT/Kie çağrısı yapılmadı. Taban: ef1b875.

## 1) Kontrol

**a) Menüdeki coğrafyalar (değişiklikten önce):** L8 Los Angeles · Griffith ve L9 Rio yamaç mahallesi. Amalfi/Positano yoktu. L1-L7 pasif (simge kuralı).

**b) Rio üretimi:** 15 Aralık'ta heyelan üretim kaydı yok. 15 Aralık'ta paylaşılan video 11 Aralık 18:48 UTC'de üretilmiş (Notion 433d048d-625e-8139-9d05-e8d0a32a153a, commit 5ccff3b, K1, okul otobüsü). Bu eşleşme 17 ve 18 Aralık raporlarında da böyle yazılı.

**Bugünkü metin o promptla birebir aynı DEĞİL.** Hikâye cümleleri (sel gibi akan çamur, yedi kişi, evler, araç), kamera ve kıyafet cümleleri aynı. 16-22 Aralık turlarında değişenler:

| yer | 11 Aralık (paylaşılan) | bugün (L9 Rio) |
|---|---|---|
| ev tipi | brick houses | colorful painted concrete houses stacked up the hillside |
| araç (ABD dışı) | school bus | city bus |
| hız cümlesi | yok | Real time, never slow motion, people run at full speed. |
| yakın insan | No person or face close to the camera; all people stay at middle or far distance. | No person or face close to the camera. |
| simge | The Christ the Redeemer statue stays standing and untouched in the background. | The Christ the Redeemer statue stays standing on the mountain peak high above the city, large and clearly recognizable, untouched. |
| son cümle | yok | Nonstop action from the first frame to the last. |

Amalfi bugünkü ortak şablondan kuruldu. Hit metnine dokunulmadı.

## 2) Promptlar

| Paylaşılan Rio (K1, 182 kelime / 1125 karakter) | Yeni Amalfi (K2, 219 kelime / 1367 karakter) |
|---|---|
| A massive brown torrent bursts through a drenched Rio de Janeiro hillside neighborhood of brick houses below the Christ the Redeemer statue, instantly transforming the main street into a churning river. Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked school bus, chaos still unfolding. Handheld footage shot by a person standing on the high steps at the edge of the village square, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera; all people stay at middle or far distance. The Christ the Redeemer statue stays standing and untouched in the background. | A massive brown torrent bursts through drenched Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above the sea, the domed church with its majolica-tiled dome near the beach, narrow winding coastal road with traffic, instantly transforming the main street into a churning river. Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked city bus, chaos still unfolding. Handheld footage shot by a person standing on the balcony of a house on the opposite corner of the village square, at the same height, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. No person or face close to the camera. Positano's pastel cliffside houses and the domed church stay clearly recognizable, the church untouched. Nonstop action from the first frame to the last. |

Aynı kameradaki (K1) bugünkü metinler: Rio 207 kelime / 1281 karakter, Amalfi 212 kelime / 1328 karakter. Aralarındaki tek fark coğrafya ve simge cümlesi (test bunu 20 birleşimin hepsinde bayt bayt doğruluyor).

- Coğrafya: "drenched Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above the sea, the domed church with its majolica-tiled dome near the beach, narrow winding coastal road with traffic"
- Simge: "Positano's pastel cliffside houses and the domed church stay clearly recognizable, the church untouched."

## 3) Menüdeki Amalfi kameraları (kelime / karakter, sınır 230 / 1400)

| kamera | pickup truck | delivery van | sedan | city bus | menüde |
|---|---|---|---|---|---|
| K2 Karşı köşe | 219 / 1371 | 219 / 1371 | 218 / 1364 | 219 / 1367 | ✅ |
| K4 Balkon | 216 / 1376 | 216 / 1376 | 215 / 1369 | 216 / 1372 | ✅ |
| K5 Köşe çatı | 219 / 1386 | 219 / 1386 | 218 / 1379 | 219 / 1382 | ✅ |
| G2 Dükkân vitrini (göz hizası) | 210 / 1332 | 210 / 1332 | 209 / 1325 | 210 / 1328 | ✅ |
| K1 Hit kamerası | 212 / 1332 | 212 / 1332 | 211 / 1325 | 212 / 1328 | ✅ |

Beş kamera da sığıyor, gizlenen yok, kısaltma gerekmedi. İleride sığmayan olursa menüden ve 🎲'dan kendiliğinden düşer (testli). Rio'da kullanılan K1, yüksek kameraların sonunda; 🎲 onu yalnız başka aday kalmazsa seçer, elle seçilebilir.

## 4) Bilmen gerekenler

1. **"Yamaçtan uzağa, kameraya doğru kaçma" cümlesi hit metninde yok.** Hit "sprint desperately towards higher ground" diyor. Talimat gereği eklemedim. Amalfi'de insanlar bu yüzden yukarı doğru koşabilir.
2. **"Untouched" yalnız kilise için.** Hit cümlesinde çamur evlere çarpıyor; evlere de "untouched" demek bununla çelişirdi. Evler için "clearly recognizable" yazıyor.
3. **Trafik yalnız coğrafya cümlesinde.** Sahil yolundaki araçların kaçtığını söyleyen bir cümle yok.

## 5) Testler

- **Tam paket: 2504 test, 0 hata, 0 başarısız** (önceki 2498 + yeni 6). 20 parça, aynı anda 4. Ağ denemesi 0.
- İlk koşuda 2 kilit testi kırmızıydı (köprü v4 ve ani sel menüsü dosyalarındaki genel karşılaştırma): heyelan menüsündeki yeni Amalfi düğmesini gördüler. Yalnız bu düğme ve kamera menüsü muaf tutuldu, paket baştan koşuldu.
- **Golden-lock yeşil.** Test ve fixture değişmedi.
- Yeni `test_heyelan_amalfi_25ara.py`: coğrafya ve simge cümlesi birebir, geri kalan metin Rio ile aynı, menü, 🎲, L1-L9 kilidi.
- Bütün Hat 1 modları (pasifler dahil) önce/sonra karşılaştırıldı: eski 5059 prompt ve menü kaydından değişen yok, yalnız Amalfi eklendi.

## 6) Heyelan muafiyeti (test diff'i)

Kilit testlerinde yalnız heyelanın prompt ve tohumlu üretim kayıtları çıkarıldı, diğer karşılaştırmalar aktif. Heyelan menüsü de kilitli kaldı: muaf olan yalnız yeni Amalfi düğmesi ve onun kamera menüsü. Heyelanın eski coğrafyaları (L1-L9, 180 birleşim) yeni testte değişiklik öncesi özetle bayt bayt kilitli. İki sayım testinde heyelan coğrafya sayısı 2'den 3'e çıktı.

```diff
diff --git a/tests/test_ates_hit_birebir_22ara4.py b/tests/test_ates_hit_birebir_22ara4.py
index afae6a6..fe37e73 100644
--- a/tests/test_ates_hit_birebir_22ara4.py
+++ b/tests/test_ates_hit_birebir_22ara4.py
@@ -238,6 +238,8 @@ class TestDigerleriDegismedi(unittest.TestCase):
         want.pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
         for key in ("hat1:meteor", "hat1_full:meteor"):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
             want.pop(key)
+        for key in ("hat1:heyelan", "hat1_full:heyelan"):   # 25 Ara: heyelana Amalfi (L10) eklendi (Bahadır onayı), kilidi test_heyelan_amalfi_25ara.py
+            want.pop(key)
         now = {}
         for v in ds.all_views():
             ps = v["prompts"]()
@@ -245,11 +247,11 @@ class TestDigerleriDegismedi(unittest.TestCase):
         for mod in h1.MODES:
             rows = [f"{key!r}|{p}" for key, p in h1.combos(mod, active_only=False)]
             now["hat1_full:" + mod] = {"n": len(rows), "sha": _sha_rows(rows)}
-        self.assertEqual(len(want), 24)   # 24 Ara: meteor çıktı (26)
+        self.assertEqual(len(want), 22)   # 24 Ara: meteor çıktı (26); 25 Ara: heyelan çıktı (24)
         for key, val in want.items():
             self.assertEqual(now.get(key), val, key)
         fire = {"hat1:ates", "hat1_full:ates", "hat1_full:ates_yandan", "hat1:sel", "hat1_full:sel",
-                "yeni:nehir_kopru", "hat1:meteor", "hat1_full:meteor"}
+                "yeni:nehir_kopru", "hat1:meteor", "hat1_full:meteor", "hat1:heyelan", "hat1_full:heyelan"}
         self.assertEqual(set(now) - set(want), fire)
 
 
diff --git a/tests/test_hat1.py b/tests/test_hat1.py
index ccde3c3..28eb9e4 100644
--- a/tests/test_hat1.py
+++ b/tests/test_hat1.py
@@ -116,7 +116,7 @@ TEMPLATE_SHA = {
 }
 # 17 Ara simge kuralı (Bahadır): ateş hortumu LA/Atina/Lizbon (ABD yarıdan az), heyelan LA + Rio (2), meteor Rio/Sidney/
 # LA/Lizbon (Okyanusya). Bu modlarda "en az 3 coğrafya, yarısı ABD" kuralı yerine talimattaki liste geçer.
-SIMGE_17ARA_ISTISNA = {"ates": 5, "ates_yandan": 5, "orman": 5, "cadde": 3, "heyelan": 2, "meteor": 4}   # 17 Ara toplu: ates/orman + Vancouver + bush
+SIMGE_17ARA_ISTISNA = {"ates": 5, "ates_yandan": 5, "orman": 5, "cadde": 3, "heyelan": 3, "meteor": 4}   # 17 Ara toplu: ates/orman + Vancouver + bush
 FOLLOW_PHRASES = ("always in frame", "pans to follow", "eye level", "turns slightly to follow", "camera follows")
 ASIA = ("Japan", "Japanese", "Indonesia", "Javanese", "Vietnam", "China", "Chinese", "Korea", "India", "Philippin",
         "Thai", "East Asian")
diff --git a/tests/test_kamera_simge.py b/tests/test_kamera_simge.py
index 6f0ab4a..91d2ada 100644
--- a/tests/test_kamera_simge.py
+++ b/tests/test_kamera_simge.py
@@ -36,7 +36,7 @@ EXPECTED_KEYS = ({f"hat1:{m}" for m in ("ates", "orman", "kul", "sel", "hortum",
 # 17 Ara toplu (madde 5): ates/orman + Vancouver + bush, sel + Toronto/Köln/Hamburg/Londra, dalga + Sidney,
 # nehir + Köln, falez + Twelve Apostles/Lake Powell
 SIMGE_17ARA_SAYI = {"hat1:ates": (5, 1), "hat1:ates_yandan": (5, 1), "hat1:orman": (5, 1), "hat1:kul": (3, 2), "hat1:sel": (9, 4), "hat1:hortum": (4, 3),
-                    "hat1:cadde": (3, 1), "hat1:heyelan": (2, 1), "hat1:dalga": (6, 3), "hat1:bomba": (3, 2),
+                    "hat1:cadde": (3, 1), "hat1:heyelan": (3, 1), "hat1:dalga": (6, 3), "hat1:bomba": (3, 2),
                     "hat1:meteor": (4, 2), "yeni:nehir_kopru": (6, 3), "yeni:falez": (4, 2), "yer_yarilmasi": (5, 4),
                     "baraj": (1, 1), "ates_tahliye:mahalle": (3, 1), "ates_tahliye:heli": (3, 1), "dalga24": (4, 2),
                     "hat1:dolu": (4, 3)}   # 22 Ara (10): Dallas, Calgary, Chicago, Oklahoma City
diff --git a/tests/test_kopru_v4_23ara.py b/tests/test_kopru_v4_23ara.py
index 89b9e20..2ec3cba 100644
--- a/tests/test_kopru_v4_23ara.py
+++ b/tests/test_kopru_v4_23ara.py
@@ -249,6 +249,11 @@ class TestAyni(unittest.TestCase):
             for part, key in (("prompts", "hat1:meteor"), ("prompts", "hat1_full:meteor"), ("menus", "kamera:meteor"),
                               ("runs", "meteor")):
                 d[part].pop(key)
+        for d in (want, now):   # 25 Ara: heyelana Amalfi (L10) eklendi (Bahadır onayı), kilidi test_heyelan_amalfi_25ara.py
+            for part, key in (("prompts", "hat1:heyelan"), ("prompts", "hat1_full:heyelan"), ("runs", "heyelan")):
+                d[part].pop(key)
+        now["menus"]["geo:heyelan"].remove("🇮🇹 Amalfi (Positano)|uret:h1g:h1l:L10")   # 25 Ara: yalnız yeni düğme; menünün kalanı kilitli
+        now["menus"]["kamera:heyelan"].pop("L10")
         for part in want:
             self.assertEqual(now[part], want[part], part)
 
diff --git a/tests/test_sel_birebir_23ara.py b/tests/test_sel_birebir_23ara.py
index 3c8cebc..0c4a020 100644
--- a/tests/test_sel_birebir_23ara.py
+++ b/tests/test_sel_birebir_23ara.py
@@ -173,6 +173,8 @@ class TestDigerleriDegismedi(unittest.TestCase):
         want.pop("yeni:nehir_kopru"), now.pop("yeni:nehir_kopru")   # 23 Ara (4. tur): köprü bilerek değişti, kilidi test_kopru_v4_23ara.py
         for key in ("hat1:meteor", "hat1_full:meteor"):   # 24 Ara: meteor Sydney bilerek değişti (Bahadır onayı), kilidi test_meteor_sydney_24ara.py
             want.pop(key), now.pop(key)
+        for key in ("hat1:heyelan", "hat1_full:heyelan"):   # 25 Ara: heyelana Amalfi (L10) eklendi (Bahadır onayı), kilidi test_heyelan_amalfi_25ara.py
+            want.pop(key), now.pop(key)
         self.assertEqual(now, want)
 
     def test_fire_tornado_locked(self):
diff --git a/tests/test_sel_menu_23ara.py b/tests/test_sel_menu_23ara.py
index f5c3f86..c341a14 100644
--- a/tests/test_sel_menu_23ara.py
+++ b/tests/test_sel_menu_23ara.py
@@ -175,6 +175,11 @@ class TestAyni(unittest.TestCase):
             for part, key in (("prompts", "hat1:meteor"), ("prompts", "hat1_full:meteor"), ("menus", "kamera:meteor"),
                               ("runs", "meteor")):
                 d[part].pop(key)
+        for d in (want, now):   # 25 Ara: heyelana Amalfi (L10) eklendi (Bahadır onayı), kilidi test_heyelan_amalfi_25ara.py
+            for part, key in (("prompts", "hat1:heyelan"), ("prompts", "hat1_full:heyelan"), ("runs", "heyelan")):
+                d[part].pop(key)
+        now["menus"]["geo:heyelan"].remove("🇮🇹 Amalfi (Positano)|uret:h1g:h1l:L10")   # 25 Ara: yalnız yeni düğme; menünün kalanı kilitli
+        now["menus"]["kamera:heyelan"].pop("L10")
         for part in want:
             self.assertEqual(now[part], want[part], part)
 
```
