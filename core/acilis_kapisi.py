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
