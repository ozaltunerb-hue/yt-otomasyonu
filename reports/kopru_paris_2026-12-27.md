# 🗼 Paris · Bir-Hakeim (Hat 2) (27 Aralık 2026)

Gerçek GPT/Kie çağrısı yapılmadı. 🌉 Nehir taşkını ve köprü menüsünde, mevcut seçeneklerin altında. Tek hikâye: coğrafya ve kamera sorulmaz.

## Kie'ye gidecek prompt (229 kelime / 1361 karakter)

0-4s: The Seine is already over its banks, brown floodwater foaming against the stone piers of the Bir-Hakeim bridge and pouring across the riverside road below the camera. A tour boat torn loose drifts toward the bridge, a metro train stands on the upper viaduct, and eight people run along the flooded quay toward the camera, away from the river, nobody standing still, nobody on the bridge. 4-9s: The tour boat slams sideways into a pier and the whole bridge shudders, water bursting up over the lower deck. 9-15s: One span of the bridge breaks and drops into the river, the metro rails above it bending, the empty train left hanging at the broken edge. Handheld footage filmed from an upper-floor balcony of a Passy apartment building at the end of the bridge, looking diagonally across the bridge; slight hand shake, the camera never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face close to the camera. Setting: Paris, cars stranded in the floodwater. The floodwater is heavy brown river water, never ocean waves. Ordinary civilians in everyday clothes, natural light, never CGI, no readable signs or text. Everything moves in real time, people run at full speed. The Eiffel Tower stands close and large right behind the bridge, clearly recognizable, standing and untouched. Nonstop action from the first frame to the last.

## Kapılar

- Açılışta temas kapısı: ilk cümle yalnız bu mod için istisna (acilis_kapisi.CONTACT_ISTISNA_MOD). Diğer modlarda kapı aynı.
- Dolu sahne, bus/taxi, yasak kök, kamera ve sınır kapıları bu modda da çalışır, metin hepsinden geçer.
- Onay her zaman istenir; ✅ olmadan Kie'ye istek gitmez.

## Değişmeyenler

Önceki sürümdeki (1626295) 19 aktif modun 2835 birleşimi bayt bayt aynı (tests/fixtures/pre_paris_27ara.json).

## Not

Diğer Hat 2 modu gibi bu modda da otomatik başlık/açıklama (caption) üretilmez.

## Testler

135 modül, 2541 test, modül başına 5 dakika sınırıyla. İki eski test yeni düğme/etiket yüzünden kırmızıydı; Bahadır'ın onayıyla beklenti listelerine yalnız Paris eklendi: tests/test_donma_firtina.py (etiket listesi), tests/test_yeni_kategoriler.py (köprü menüsü). Altın kilit testlerine dokunulmadı.
İlk koşuda dört paralel modül aynı anda dondu (hit_kopya_kul, hit_kopya_orman, kasirga, kasirga_cografya_menu); yeniden koşuda takılmadı, kesin sebep bulunamadı.
