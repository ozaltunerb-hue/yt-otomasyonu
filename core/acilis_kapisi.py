"""İlk saniyeden aksiyon: açılış fiili kapısı (16 Ara 2026, Bahadır, Aşama 2a).

Tüm modların 0-4 sn açılış cümlesinde yavaş başlangıç kökleri yasak: rise/rises/rising, build/builds/building up,
approach/approaches/approaching, form/forms/forming, begin/begins, start/starts, gather/gathers, slowly.
Tireli bileşikler ("high-rise", "low-rise", "high-rises") kök sayılmaz.

Seviye: Hat 1 / Hit kopyası modlarında "uyarı" (kapıya takılan hit açılışı DEĞİŞTİRİLMEZ, yalnız listelenir; karar
Bahadır'ın), diğer modlarda "hata". İstisna: ⭐ Hit kopyası (dev dalga) onaylı açılış değişikliğiyle (2b) "hata".
Eski ⭐ Hit kalıbı · Yaklaşma modları (hit'ten türetilmiş, views() dışında) Hat 1 gibi "uyarı" (metinleri bu
talimatın diff listesinde yok).
"""
from __future__ import annotations

import re

OPENING_BAD_RX = re.compile(
    r"(?<![\w-])(?:rise|rises|rising|build|builds|building up|approach|approaches|approaching|form|forms|forming|"
    r"begin|begins|start|starts|gather|gathers|slowly)(?![\w-])", re.IGNORECASE)
UYARI, HATA = "uyari", "hata"
# Hat 1'de kapı "hata" seviyesinde olan modlar (onaylı açılış değişikliği yapılanlar)
HAT1_HATA = {"hat1:dalga", "hat1:meteor", "hat1:ates"}   # 17 Ara: meteor; 17 Ara gece: ateş hortumu şehir kenarı
# views() dışında kalan, hit'ten türetilmiş eski menü modları (uyarı)
ESKI_HIT_KALIBI = ("kul_yaklasma", "orman_yaklasma", "heli_yaklasma", "hortum_yaklasma", "cadde_yaklasma",
                   "hit:forest_edge", "hit:tree_street", "hit:village_woods")


def opening_of(prompt: str) -> str:
    """0-4 sn açılışı: zaman etiketli metinde "0-4s:" ile "4-9s:" arası; etiketsizde ilk cümle."""
    text = prompt or ""
    m = re.match(r"\s*0-4s:\s*(.*?)\s*4-9s:", text, re.S)
    if m:
        return m.group(1)
    return re.split(r"(?<=[.!?])\s+", text.strip(), maxsplit=1)[0]


def opening_issues(text: str) -> list[str]:
    return [f"açılış fiili: {x.group(0)}" for x in OPENING_BAD_RX.finditer(text or "")]


# 16 Ara 2026 (2) (Bahadır, madde 6): 🆕 Yeni ve 🆕 Hat 2 açılışı İLK KAREDE bir şeye çarpıp zarar verir. Açılışta
# en az bir somut temas fiili olmalı (slams into, smashes, tears, shoves, bursts ve çekimleri; crashes into/through,
# rips, punches through). Hedefin kameraya yakın ve büyük olduğu metinle sağlanır (testte değil, rapor/Onay'da).
CONTACT_RX = re.compile(
    r"\b(?:slam(?:s|med|ming)?|smash(?:es|ed|ing)?|tear(?:s|ing)?|tore|shov(?:e|es|ed|ing)|burst(?:s|ing)?|"
    r"crash(?:es|ed|ing)? (?:into|through|onto)|rip(?:s|ped|ping)?|punch(?:es|ed|ing)? through|"
    # 16 Ara (3): yağmur bombası açılışı (Bahadır'ın birebir metni) "where it hits the ground": yağmur duvarı yere çarpar
    r"hit(?:s|ting)? the ground|"
    # 17 Ara toplu (madde 4): falez açılışı (Bahadır'ın birebir metni) "already breaking off": kaya dilimi kopuyor (temas
    # ve hasar ilk karede, build-up değil)
    r"break(?:s|ing)? off)\b", re.IGNORECASE)
# Kapının uygulandığı views() / Hat 2 anahtarları
CONTACT_KEYS_PREFIX = ("yeni:", "hat2:")


def contact_issues(opening: str) -> list[str]:
    return [] if CONTACT_RX.search(opening or "") else ["açılışta temas fiili yok (slams into / smashes / tears / "
                                                        "shoves / bursts)"]


def level(view_key: str) -> str:
    """views() anahtarına göre kapı seviyesi."""
    if view_key in HAT1_HATA:
        return HATA
    if view_key.startswith("hat1:") or view_key in ESKI_HIT_KALIBI:
        return UYARI
    return HATA


# ── 22 Ara 2026 (Bahadır, madde 4): açılış "gelen çarpma" değil "zaten var olan durum" ─────────────────────────────
# Seedance açılışta bir çarpma anı (dalga çarpar, yer yarılır, kaya kopar, su caddeye girer) yazılınca ilk 2-4 saniyeyi
# sakin kareyle başlatıyor; ilk karede zaten var olan durum yazılınca video ilk kareden aksiyonlu başlıyor.
# 4.2: bütün aktif modlarda ilk cümlede bu fiiller "already" yapısı olmadan geçerse UYARI (Onay'da satır + rapor).
# Kapı değil: hit açılışı (dev dalga, orman, hortum Hat 1) değiştirilmez, yalnız listelenir.
IMPACT_WARN_RX = re.compile(
    r"\b(?:surg(?:e|es|ing) into|slam(?:s|med|ming)? into|crash(?:es|ed|ing)? into|ris(?:e|es|ing)|"
    r"approach(?:es|ing)?|begin(?:s|ning)?|form(?:s|ing)?|break(?:s|ing)? off|split(?:s|ting)? open|"
    r"open(?:s|ing)? up|emerg(?:e|es|ing))\b", re.IGNORECASE)
STATE_RX = re.compile(r"\balready\b", re.IGNORECASE)
WARN_LINE = "⚠️ Açılış uyarısı (madde 4.2): ilk cümlede çarpma fiili, 'already' yok: {verbs}"


def first_sentence(prompt: str) -> str:
    """Açılışın ilk cümlesi (zaman etiketi atlanır)."""
    op = opening_of(prompt or "")
    return re.split(r"(?<=[.!?])\s+", op.strip(), maxsplit=1)[0]


def opening_kind(prompt: str) -> str:
    """4.3: "durum" (ilk cümlede "already" yapısı) ya da "çarpma"."""
    return "durum" if STATE_RX.search(first_sentence(prompt)) else "çarpma"


def opening_warnings(prompt: str) -> list[str]:
    """4.2: ilk cümlede çarpma/kurulum fiilleri "already" olmadan geçiyorsa fiil listesi (boş = sorun yok)."""
    s = first_sentence(prompt)
    if STATE_RX.search(s):
        return []
    return [m.group(0) for m in IMPACT_WARN_RX.finditer(s)]


def opening_warning_line(prompt: str) -> str | None:
    w = opening_warnings(prompt)
    return WARN_LINE.format(verbs=", ".join(dict.fromkeys(x.lower() for x in w))) if w else None


def onay_warning_line(prompt: str, structure: dict | None) -> str | None:
    """Onay'daki 4.2 satırı. 23 Ara (2. tur): ani sel Hat 1'de (hit birebir) gösterilmez, diğer modlarda aynen."""
    mod = ((structure or {}).get("hat1") or {}).get("mod")
    if mod:
        import core.hat1 as h1
        if (h1.MODES.get(mod) or {}).get("acilis_uyarisi_kapali"):
            return None
    ymod = ((structure or {}).get("yeni_kategori") or {}).get("mod")
    if ymod:   # 23 Ara (4. tur): köprü, açılış talimattan birebir ("crashes into the bridge")
        import core.yeni_kategoriler as yk
        if (yk.MODES.get(ymod) or {}).get("acilis_uyarisi_kapali"):
            return None
    return opening_warning_line(prompt)


# 4.1: 🆕 Yeni temas kuralı (16 Ara (2) madde 6) talimattaki iki BİREBİR durum açılışında aranmaz (köprü "already over
# its banks", falez "already breaking away": temasın kendisini değil süren durumu anlatıyorlar, talimat bunları açıkça
# istedi). Genel "already" muafiyeti YOK: "already hammering" gibi temassız eski açılışlar kapıya aynen takılır.
CONTACT_ISTISNA_22ARA = (
    "In the very first frame the river is already over its banks, brown floodwater foaming against the bridge piers "
    "and pouring across the riverside street, six people sprinting at full speed right below the camera.",
    "In the very first frame a huge slab of the cliff is already breaking away and falling toward the water.",
    # köprü G2 (göz hizası) uyarlaması, core/kamera_simge.py fixes
    "In the very first frame the river is already over its banks, brown floodwater foaming against the bridge piers "
    "and pouring across the riverside street, six people sprinting at full speed along the riverside street.",
    # 23 Ara (5. tur) köprü v3: çarpma ortada (4-9 sn), açılışta su soldan geliyor ve cadde zaten su altında (Bahadır)
    "A towering wall of brown floodwater, higher than the bridge deck, sweeps along the river's whole width from the left "
    "toward the bridge, while cars and a bus still cross it.",
    # 23 Ara (6. tur) köprü v4 (talimattan birebir): nehir zaten güverte seviyesinde, dalga köprünün üstünden aşıyor
    "The swollen brown river already reaches the bridge deck, and a towering surge rolls in from the left and crashes over "
    "the bridge, where only cars and a bus are crossing, no pedestrians.",
    # 31 Ara (Bahadır onayı) falez: dilim ilk karede yakın ve büyük; ikincisi K4 (dilimin hemen yanındaki kamera)
    "In the very first frame a huge cliff slab directly across from the camera, big in frame, is already breaking away "
    "and falling.",
    "In the very first frame a huge cliff slab, big in frame, is already breaking away and falling.",
    # 31 Ara (Bahadır onayı) köprü: dalga ilk karede zaten köprünün üstünden aşıyor, büyük
    "In the very first frame a towering surge is already crashing over the bridge, big in frame, where only cars and a "
    "bus are crossing, no pedestrians.",
)
# 27 Ara (Bahadır onayı): yalnız anahtarı verilen modda geçerli istisna; aynı cümle başka modda kapıya takılır
CONTACT_ISTISNA_MOD = {
    "hat2:paris_birhakeim": (
        "The Seine is already over its banks, brown floodwater crashing against the Bir-Hakeim bridge piers and pouring "
        "across the road below the camera."),   # 31 Ara (Bahadır): 27 Ara cümlesinin yerine
}
_contact_issues_16ara2 = contact_issues


def contact_issues(opening: str, view_key: str | None = None) -> list[str]:
    if view_key in CONTACT_ISTISNA_MOD and first_sentence(opening or "") == CONTACT_ISTISNA_MOD[view_key]:
        return []
    if first_sentence(opening or "") in CONTACT_ISTISNA_22ARA:
        return []
    return _contact_issues_16ara2(opening)


# ── 22 Ara 2026 MADDE 13.4: stil ekinin sonunda aksiyon cümlesi ───────────────────────────────────────────────────
# Talimattaki uzun cümle (AKSIYON_134_UZUN, 18 kelime) birçok modu 230 kelimenin üstüne çıkarıyordu; Bahadır kararı
# (22 Ara): kısa hâli (8 kelime) kullanılır ve YALNIZ hiçbir birleşimi kaybettirmeyen modlara eklenir (o modda bugün
# sığan her birleşim cümleyle de sığar). Sığmayan modda cümle yok, kamera/beat/coğrafya elenmez; raporda "13.4
# sığmadı". Muaf (talimatın kendi öncelikleri): AKSIYON_MUAF. Liste testle doğrulanır (tests/test_buyuk_duzeltme_22ara).
AKSIYON_134_UZUN = ("The action is already under way in the very first frame and never pauses until the last second.")
AKSIYON_134 = "Nonstop action from the first frame to the last."
AKSIYON_MUAF = {
    "hat1:dalga": "Madde 12: dev dalga HAT 1 değişmez (yalnız Madde 13 otomatik kontrolü)",
    "hat1:orman": "Madde 12: orman HAT 1 değişmez (yalnız Madde 13 otomatik kontrolü)",
    "hat1:meteor": "Madde 12: meteor rafta, değişiklik yok",
    "hat1:dolu": "Madde 10: dolu hit kopyasında değişen yalnız coğrafya + simge (hit 230 kelime)",
}
# 22 Ara ölçümü: bu beş modda bugün sığan bütün birleşimler cümleyle de sığar (kayıp 0). Diğer aktif modlarda kayıp
# vardı (ani sel 69/266, köprü 41/144, yer yarılması 704/1120, baraj 36/120, mahalle 94/339, heli 100/140, dalga24
# 147/576, Hat 2 dolu 31/60, kül 10/13, bomba 14/18): cümle yok, "13.4 sığmadı" (rapor).
AKSIYON_MODLAR_ESKI_22ARA3 = frozenset({"hat1:ates", "hat1:hortum", "hat1:cadde", "hat1:heyelan", "yeni:falez"})
# 22 Ara (4. tur): ateş hortumu HIT_ATES birebir, 13.4 cümlesi girmez
AKSIYON_MUAF["hat1:ates"] = "22 Ara (4. tur): ateş hortumu HIT_ATES birebir, tek değişiklik şehir adı"
AKSIYON_MODLAR = frozenset(AKSIYON_MODLAR_ESKI_22ARA3 - {"hat1:ates"})


def aksiyon_ekle(view_key: str, tail_text: str) -> str:
    """Stil ekine 13.4 cümlesi (yalnız AKSIYON_MODLAR; zaten varsa aynen)."""
    if view_key not in AKSIYON_MODLAR or AKSIYON_134 in (tail_text or ""):
        return tail_text
    return f"{tail_text} {AKSIYON_134}"
