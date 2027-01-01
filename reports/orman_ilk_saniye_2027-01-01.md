# 🔥 Orman yangını Hit kopyası: ilk saniye, göz hizasında coğrafya, tek simge (1 Oca 2027)

Kie ve GPT çağrısı yapılmadı. Yalnız aktif O11-O15 değişti. Diğer bütün modların prompt, menü ve Onay özetleri aynı.

## Ne değişti
- Açılış (Bahadır'ın metni birebir): "A towering wall of flames already sweeps down the forested slope into the neighborhood, roofs and trees burning right in front of the camera, big in frame. Six people already sprint desperately toward the camera."
- G3 ve G5 kamera cümlesi coğrafyayı da söyler ("... the street in a pine-covered Athens neighborhood.").
- Simge yalnız son cümlede. Kamera cümlesindeki "the ... right behind" çıktı.
- Orta, finaller, kamera metinlerinin kalanı ve stil eki aynı. Onay yazıları yeni açılışa uyduruldu.

## Kelime / karakter (sınır 230 / 1400)

| F_CATI | K1 | K2 | K4 | K5 | G3 | G5 |
|---|---|---|---|---|---|---|
| Los Angeles · Griffith | 202 / 1221 | 214 / 1280 | 209 / 1270 | 209 / 1268 | 195 / 1181 | 195 / 1183 |
| Atina · Akropolis | 198 / 1202 | 210 / 1261 | 205 / 1251 | 205 / 1249 | 191 / 1162 | 191 / 1164 |
| Lizbon · Monsanto | 200 / 1201 | 212 / 1260 | 207 / 1250 | 207 / 1248 | 193 / 1161 | 193 / 1163 |
| Vancouver · BC | 203 / 1231 | 215 / 1290 | 210 / 1280 | 210 / 1278 | 196 / 1191 | 196 / 1193 |
| Avustralya çalılık kasabası | 182 / 1080 | 194 / 1139 | 189 / 1129 | 189 / 1127 | 175 / 1040 | 175 / 1042 |

| F_HIT | K1 | K2 | K4 | K5 | G3 | G5 |
|---|---|---|---|---|---|---|
| Los Angeles · Griffith | 199 / 1218 | 211 / 1277 | 206 / 1267 | 206 / 1265 | 192 / 1178 | 192 / 1180 |
| Atina · Akropolis | 195 / 1199 | 207 / 1258 | 202 / 1248 | 202 / 1246 | 188 / 1159 | 188 / 1161 |
| Lizbon · Monsanto | 197 / 1198 | 209 / 1257 | 204 / 1247 | 204 / 1245 | 190 / 1158 | 190 / 1160 |
| Vancouver · BC | 200 / 1228 | 212 / 1287 | 207 / 1277 | 207 / 1275 | 193 / 1188 | 193 / 1190 |
| Avustralya çalılık kasabası | 179 / 1077 | 191 / 1136 | 186 / 1126 | 186 / 1124 | 172 / 1037 | 172 / 1039 |

## Örnek promptlar
### Los Angeles · Griffith · K1 · F_CATI
```
0-4s: A towering wall of flames already sweeps down the forested slope into the neighborhood, roofs and trees burning right in front of the camera, big in frame. Six people already sprint desperately toward the camera. 4-9s: The white van accelerates, executing a sharp U-turn and leaves the scene, just as the flames close in behind. 9-15s: The flames reach the house right below the balcony and its roof caves in, a fountain of sparks bursting up toward the camera. Handheld footage shot by a person standing on a balcony of a hillside house in a Los Angeles neighborhood among dry brush overlooking the street and the burning slope, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. No person or face close to the camera. The Griffith Observatory stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched.
```
### Atina · Akropolis · G3 · F_HIT
```
0-4s: A towering wall of flames already sweeps down the forested slope into the neighborhood, roofs and trees burning right in front of the camera, big in frame. Six people already sprint desperately toward the camera. 4-9s: The white van accelerates, executing a sharp U-turn and leaves the scene, just as the flames close in behind. 9-15s: The advancing fire consumes an entire line of trees, their tops exploding into fiery embers, rising into the swirling sky. Filmed from inside a glass bus shelter on the sidewalk, at chest height, looking along the street in a pine-covered Athens neighborhood. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. No person or face close to the camera. The Acropolis stands close and large right behind the action, filling a large part of the background, clearly recognizable, standing and untouched.
```
### Avustralya çalılık kasabası · G5 · F_CATI
```
0-4s: A towering wall of flames already sweeps down the forested slope into the neighborhood, roofs and trees burning right in front of the camera, big in frame. Six people already sprint desperately toward the camera. 4-9s: The white van accelerates, executing a sharp U-turn and leaves the scene, just as the flames close in behind. 9-15s: The flames reach the house right across the street and its roof caves in, a fountain of sparks bursting up toward the camera. Filmed from a building's front doorway under its awning, at chest height, looking out at the street in an Australian bush town of tin-roofed houses among gum trees. Steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts. Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. Real time, never slow motion, people run at full speed. No readable signs, text or flags. No person or face close to the camera.
```

## Testler
Yeni: tests/test_orman_ilk_saniye_1oca.py (60 metin birebir, tek simge, G3/G5 coğrafyası, kapılar, Onay).
Tam paket: önce 2593, sonra 2600 test (38 atlanan), kırmızı yok. Pasif O1-O10 dahil diğer her metin aynı; yalnız 60 aktif birleşim değişti.
