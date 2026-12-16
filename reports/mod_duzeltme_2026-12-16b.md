# 16 Aralık (2): 🆕 modları düzeltmesi

Kapsam: 🆕 Yeni (nehir, dolu, falez, yağmur), 🆕 Hat 2 dolu, kasırga, yer yarılması. 3b kalıbını kullanmayan baraj ve helikopter tahliyesi de dahil edildi.
Değişmeyenler: Hat 1, mahalle tahliyesi ve dev dalga 24 Eylül. 40 tohumda bu modların farkı 0.

## 1. Simge yakın ve büyük
Bütün kapsam modlarında simge cümlesi şu oldu:
"The {landmark} stands close and large right behind the action, clearly recognizable, standing and untouched."
Setting cümlelerinde "behind", "in the background" ve "in the distance" kalmadı. Örnekler: "with a steel road bridge and the Gateway Arch", " beside X", " below X".

Kelime tavanı için yalnız tekrarlar birleştirildi. Hiçbir kısıt kalkmadı.
- 🆕 Yeni ortak ek: "the camera stays fixed, never pans, turns or follows" ile "the camera keeps the same height and position from the first to the last frame" birleşti. Yeni hâli: "the camera stays fixed at the same height and position throughout, never pans, turns or follows". Patlama satırı da "No explosions, no fireballs, no giant splashes." olarak kısaldı.
- Kasırga:
  - "a balcony railing stays fixed at the bottom of the frame the whole time" yerine "a balcony railing fixed at the bottom of the frame" geldi (sabitlik zaten aynı cümlede söyleniyor).
  - "in pouring rain" çıktı, çünkü açılışta "torrential sideways rain" var.
  - San Juan yeri "an Old San Juan colonial street beside El Morro fortress" oldu, böylece 3 kamera da sığıyor.
- Yer yarılması:
  - (a) Kamera ve korkuluk cümleleri birleşti: "...never moves forward or tilts down into it; the terrace railing stays at the bottom of the frame; no zoom, no cuts."
  - (b) "The ground keeps shaking and the fissure keeps widening, never a calm moment."
- Baraj:
  - "the dam always visible in the upper half of the frame" yerine "the dam always in the upper half" geldi.
  - "one continuous shot" çıktı ("no zoom, no cuts" zaten var).
  - "churning muddy brown floodwater" yerine "churning floodwater" geldi (renk başka cümlede var).
- Helikopter tahliyesi: açılıştaki "where the water hits, the flames go out" çıktı, çünkü bu bilgi orta beat'te var. Kameradaki "one continuous shot" da çıktı.

Sığan birleşim sayıları:

| Mod | Önce | Sonra |
|---|---|---|
| Nehir | 94 | 72 (F2 ortaya geçti) |
| Dolu | 96 | 96 |
| Falez | 64 | 72 |
| Yağmur | 72 | 72 |
| Yer yarılması | 776 | 876 |
| Baraj | 353 | 357 |
| Helikopter tahliyesi | 145 | 176 |

En uzun prompt'lar: nehir 230/1380, kasırga 230, yer yarılması 230, helikopter 230.

## 2. Nehir taşkını ve köprü
- Köprüde insan yok. "Sprint off the bridge" kalktı. Açılış, aşağıdaki 6. bölümde.
- Final her zaman F1 (köprü çöker).
- F2 (ev temeli) ortaya M3 olarak geçti ve pasif listede duruyor. Orta beat'ler M1, M2 ve M3.
- K4 (karşı kıyı, aynı yükseklik): nehrin karşısından bakıyor. Köprü ve simge diğer iki kameraya göre biraz küçük görünebilir. Pasife alınmadı, menüde seçilebilir.
- Not 1: Nehirde ayrıca "köprüde kimse yok" cümlesine yer kalmadı (230 kelime). Açılış insanları zaten caddeye koyuyor.
- Not 2: M2 yeni açılışla kısmen örtüşüyor.

## 3. Telegram kamera menüsü
Akış: coğrafya → kamera düğmeleri → 🎲 Rastgele → 🔙 Geri. Son kullanılan kamerada "✓ son" yazar.
Re-roll'da seçilen kamera kalır. Rastgele seçilirse son 2 kamera elenir (4a kuralı).

| Mod | Düğmeler |
|---|---|
| Nehir | Nehir kenarı üst kat · Karşı kıyı · Köprü yanı çatı |
| Dolu | Yüksek balkon · Karşı köşe üst kat · Köşe çatı |
| Falez | Karşı falez · Tekne üst güverte · Dilim yanı falez |
| Yağmur | Otel balkonu · Güvenlik kamerası · Karşı yaka üst kat |
| Hat 2 dolu | Arka kapı (göğüs hizası), tek kamera |
| Kasırga | Karşı balkon · Karşı köşe balkon · Yan balkon |
| Yer yarılması | Köşe çatı (sağa) · Köşe çatı (sola) · Yarık yanı çatı |

## 6. İlk karede temas
Yeni kapı: açılışta temas fiili yoksa (slams, smashes, tears, shoves, bursts, crashes into, rips, punches through) üretim durur.

| Mod | Eski açılış | Yeni açılış |
|---|---|---|
| Nehir | From the first frame a swollen brown river full of tree trunks races under the town's road bridge, already over its banks and pouring into the riverside street; eight people sprint off the bridge toward the camera. | From the first frame the swollen brown river is already slamming into the riverside street, shoving parked cars against the storefronts, while eight people sprint along the riverside street toward the camera, away from the water. |
| Dolu | From the first frame a dense curtain of golf-ball-sized hail hammers the street, bouncing high off the asphalt and car roofs; six people sprint for cover holding bags over their heads. | From the first frame a dense curtain of golf-ball-sized hail is already slamming into the roofs and hoods of the parked cars right below the camera, bouncing high off the asphalt; six people sprint for cover holding bags over their heads. |
| Falez | From the first frame a huge slab of the canyon wall above a lake cracks loose and is already leaning out over the water; twelve tourist boats, each carrying eight people, float right below it. | From the first frame a huge slab of the canyon wall above a lake cracks loose and is already leaning out over the water, falling rocks smashing onto the canopy of the nearest of twelve tourist boats, each carrying eight people, floating right below it. |
| Hat 2 dolu | In the very first frame giant hailstones are already hammering a riverfront street in St. Louis under a deep green-tinted supercell sky, the Gateway Arch standing close and large right behind the street. | In the very first frame giant hailstones are already smashing into the parked cars of a riverfront street in St. Louis under a deep green-tinted supercell sky. |

Yağmur bombasının açılışında zaten "slams straight down" vardı. Kapıdan geçtiği için aynen kaldı.

## Örnek prompt'lar
Köprü, St. Louis (K4, 229 kelime / 1370 karakter):

0-4s: From the first frame the swollen brown river is already slamming into the riverside street, shoving parked cars against the storefronts, while eight people sprint along the riverside street toward the camera, away from the water. 4-9s: A huge floating tree trunk smashes into the bridge railing and tears a whole section of it into the river. 9-15s: The middle span of the bridge sags, twists and breaks away into the river, and the brown current pours over the broken bridge. Heavy rain streaks clearly across the frame under grey low clouds. Handheld footage filmed from the top floor of a building on the opposite bank, same height, looking diagonally at the bridge; slight hand shake, the camera stays fixed at the same height and position throughout, never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, natural light, never CGI. Everything moves in real time, never in slow motion, people run at full speed. No readable signs, text or flags. The water spills sideways, never shooting up in a tall column. No explosions, no fireballs, no giant splashes. The Gateway Arch stands close and large right behind the action, clearly recognizable, standing and untouched. Setting: a St. Louis riverside street with a steel road bridge and the Gateway Arch.

Hat 2 dolu (217 kelime / 1241 karakter):

In the very first frame giant hailstones are already smashing into the parked cars of a riverfront street in St. Louis under a deep green-tinted supercell sky. Hailstones the size of golf balls bounce off the asphalt and pile up white in the bed of a dark red pickup truck parked at the curb right in front of the camera. Six people sprint across the street into a gas station. The pickup's rear window shatters, then the windshields of the parked cars along the street burst one after another and the gas station's front windows smash. In the final seconds a dark funnel drops from the base of the green cloud beyond the last buildings and touches down. Filmed from the open rear door of a car parked right behind the pickup, at chest height, steady; the camera never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face close to the camera. All people are ordinary civilians in everyday clothes, never hi-vis PPE on civilians; no white hazmat suits. Raw natural light matching the weather, never glossy or CGI. Real time, never slow motion, people run at full speed. No readable signs, text or flags. The Gateway Arch stands close and large right behind the action, clearly recognizable, standing and untouched.

## Testler
- 2231 test, gruplar sırayla, frame_axis en sonda ve ayrı: hepsi yeşil, ağ denemesi 0.
- Yeni test dosyası tests/test_mod_duzeltme_16ara2.py (17 test). Kasırga için yeni fixture kasirga_ks_runs_40_16ara2.json eklendi, eski fixture'lar duruyor.
- 40 tohum snapshot farkı yalnız bu talimatın modlarında var. Hat 1, mahalle ve dalga24'te fark 0.
- Normal hattaki prompt_snapshot farkı (marina) eski kodla birebir aynı. Bu değişiklikten gelmiyor.
