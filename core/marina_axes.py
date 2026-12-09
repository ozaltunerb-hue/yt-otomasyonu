"""
🌪️ Hortum marina rıhtımını geçer: çeşitlilik (2 Ara 2026, Bahadır, toplu düzeltme madde 2).

- Kamera noktası K1-K3: kamera cümlesindeki yer ("filmed on {K}, high vantage; ...") değişir, kamera kilidi (sabit,
  yüksek, dönmez, ön plan, tek çekim) aynen. K1 = 1 Ara'ya kadarki balkon (birebir). Kütüphane kadrajı (marina oteli
  çatısı) bu sürümde seçilmez.
- Coğrafya G1-G4: "Setting: ..." satırının tamamı (Bahadır'ın metni birebir). Eski ortam A (Setting satırı yok) ve B
  (lüks marina) PASİF. Coğrafya son 2 üretimde tekrar etmez.
- İskelet anahtarı = (kamera noktası, açılış TÜRÜ, orta TÜRÜ, final TÜRÜ). Tür: "tekne" = açılış B ve Y9 (tekne
  çarpışması), "ofis" = Z4 ve Z9 (marina ofisi), diğer her öğe kendi türü. Anahtar son 5 üretimde tekrar etmez; ayrıca
  K1 + tekne çarpışması + marina ofisi aynı üretimde gelmez (22 Kasım iskeleti).
- Geçmiş: Notion kayıtlarından İPTAL olmayanlar (1 Ara'daki iki iptal üretim sayılmaz) + 22 Kasım tohumu (Notion
  420d048d625e814bba76c1c41b4d0de9: K1, açılış B, Y1, Z4) en başta. Notion yoksa süreç hafızası.
- 9 Ara (Aşama 4 kuralı): paylaşılmış üretimin (iskelet anahtarı, coğrafya) birleşimi bir daha seçilmez. Önce aynı
  coğrafyada başka iskelet, yoksa başka coğrafya; hiç aday yoksa seçim aynen kalır (log). Son sayfada olmayan eski
  paylaşımlar ("kalici") yalnız bu kalıcı elemeye girer, son-N tekrar önlemesine girmez. Paylaşım yoksa davranış aynen.
- Ana rastgele akış tüketilmez (ayrı akışlar): beat seçimi (es.choose_beats) ve diğer olaylar aynen.

MARINA_SURUM = "v1" ile 1 Ara davranışı bayt bayt geri gelir (kilit testi: tests/test_marina_2ara.py).
"""
from __future__ import annotations

import logging
import random

log = logging.getLogger("MarinaAxes")

MARINA = "Tornado crosses a marina quay"
MARINA_SURUM = "v2"            # "v1" = 1 Ara 2026 davranışı (pasif, birebir)
MARINA_SPOT = "High marina balcony"

CAMERA_POINTS = {
    "K1": "a high balcony overlooking the marina",   # mevcut (1 Ara'ya kadarki kamera noktası, birebir)
    "K2": ("a rooftop terrace on the opposite corner of the marina, looking across the moored boats toward the "
           "quay"),
    # 9 Ara 2026 (Aşama 5f): K3 tehdidin geldiği yöne (denize, marinanın üzerinden) bakar. Eski K3 (dalgakıran ucundan
    # kasabaya geri bakıyordu: denizden gelen hortum kameranın arkasında kalıyordu) CAMERA_K3_PASIF'te durur.
    "K3": "the top floor of a waterfront building, facing the open sea across the marina where the tornado comes in",
}
CAMERA_K3_PASIF = ("the top floor of a building at the end of the breakwater, looking back across the marina toward the "
                   "town")
CAMERA_LABELS = {"K1": "yüksek balkon (mevcut)", "K2": "karşı köşedeki çatı terası",
                 "K3": "sahil binasının üst katı, marinanın üzerinden hortumun geldiği denize"}
GEOS = {   # "Setting: " + metin + "." = Bahadır'ın satırı birebir
    "G1": ("a Mediterranean marina below white stone houses with terracotta roofs, sailing yachts and small fishing "
           "boats"),
    "G2": "a Caribbean marina lined with colorful wooden houses, palm trees and catamarans",
    "G3": "an Australian marina below glass apartment towers, motor yachts and speedboats",
    "G4": "a Norwegian harbor marina with red wooden boathouses, white houses and small sailboats",
}
GEO_LABELS = {"G1": "Akdeniz", "G2": "Karayipler", "G3": "Avustralya", "G4": "Norveç"}
# Kelime tavanı (v2): en uzun stil eki 112 kelime (K3 + G1 + korkuluk) + GPT toplamı en fazla 75 + 3 etiket = 190.
# Kod yedeği tüm kombinasyonlarda en fazla 170 kelime / 1022 karakter (3 Ara, Y10 ile 174). v1 175 aynen. (230 / 1400
# sınırının altında)
MAX_WORDS = 190
GEO_BLOCK = 2
SKELETON_BLOCK = 5
FG_BLOCK = 1
# 2 Ara (6): açılış A ("ripping palms off the ground") Norveç limanıyla (G4, palmiye yok) birlikte seçilmez.
GEO_OPENING_FORBIDDEN = {("G4", "A")}
TYPES = {"B": "tekne", "Y9": "tekne", "Z4": "ofis", "Z9": "ofis",
         # 3 Ara 2026, Bahadır (madde 2): Y10 bir tekne öğesi ama iskelet anahtarında Y9 (tekne çarpışması) ile aynı tür
         # sayılmaz: kendi türü "tekne-rihtim" (tekne sudan kalkar, rıhtıma çarpar)
         "Y10": "tekne-rihtim"}
TYPE_LABELS = {"tekne": "tekne çarpışması", "ofis": "marina ofisi", "tekne-rihtim": "tekne rıhtıma çarpar"}
# 3 Ara (madde 2): Y10 ile tekneli final (türü "tekne" ya da "tekne-rihtim" olan final) aynı üretimde gelmez. Bugün aktif
# finallerde (Z1 Z8 Z9) tekne yok; kural ileride eklenecek tekneli finale karşı koruma.
BOAT_TYPES = {"tekne", "tekne-rihtim"}
BOAT_MID_NO_BOAT_FINAL = {"Y10"}
# 22 Kasım üretimi (Notion 420d048d625e814bba76c1c41b4d0de9): K1, açılış B, Y1, Z4
SEED = [{"kamera": "K1", "acilis": "B", "orta": "Y1", "final": "Z4", "date": "2026-11-22T17:25:00.000+00:00"}]
# 9 Ara 2026 (Hat 1 kararı, Bahadır): marina için yeni Hit kopyası modu açılmaz. 22 Kas hit üretiminin (302.351, puan
# 8,5) eksen seçimleri havuzda KANITLANMIŞ olarak işaretli. Seçim mantığı değişmez (yalnız kayıt; Onay/rapor/test).
# Y2 ("tips over onto its side") pasif kararı geçerli.
KANITLANMIS_22KAS = {"kamera": "K1", "kamera_noktasi": "High marina balcony", "acilis": "B", "orta": "Y1",
                     "final": "Z4", "isik": "heavy rain under black clouds", "ortam": "A", "on_plan": "boş",
                     "arac": "SUV", "kisi": 6, "notion": "420d048d625e814bba76c1c41b4d0de9"}


def kanitlanmis(axis: str, value) -> bool:
    """22 Kas marina hit üretiminde kullanılmış eksen değeri mi (kanıtlanmış işareti)."""
    return KANITLANMIS_22KAS.get(axis) == value


CANCELLED = "❌ İptal"
COMPLETED_PREFIX = "✅ Tamamlandı"
_MEMORY: list[dict] = []   # Notion okunamazsa (süreç hafızası): {"iskelet", "kamera", "ortam"}


def active(event: str | None) -> bool:
    return event == MARINA and MARINA_SURUM == "v2"


def type_of(item: str | None) -> str:
    return TYPES.get(item or "", item or "-")


def skeleton_key(camera: str, opening: str | None, mid: str, final: str) -> str:
    return "|".join((camera, type_of(opening or "A"), type_of(mid), type_of(final)))


def forbidden(key: str) -> bool:
    """K1 + tekne çarpışması + marina ofisi (22 Kasım iskeleti) aynı üretimde gelmez. 3 Ara: Y10 (tekne rıhtıma çarpar)
    + tekneli final aynı üretimde gelmez."""
    k, o, m, f = key.split("|")
    types = {o, m, f}
    if m in {TYPES[x] for x in BOAT_MID_NO_BOAT_FINAL} and f in BOAT_TYPES:
        return True
    return k == "K1" and "tekne" in types and "ofis" in types


def key_label(key: str) -> str:
    k, o, m, f = key.split("|")
    return " · ".join([k] + [TYPE_LABELS.get(x, x) for x in (o, m, f)])


def _record_key(axes: dict) -> str | None:
    """Notion kaydının iskelet anahtarı: yeni kayıtta "iskelet"; eski kayıtta kamera noktası + açılış + beat'ler."""
    if axes.get("iskelet"):
        return axes["iskelet"]
    beats = axes.get("beats") or ""
    if "+" not in beats:
        return None
    cam = "K1" if axes.get("kamera_noktasi") == MARINA_SPOT else "K-otel"   # eski kütüphane kadrajı (marina oteli)
    b2, b3 = beats.split("+", 1)
    return skeleton_key(cam, axes.get("acilis") or "A", b2, b3)


def history(hist: dict | None) -> dict:
    """{"keys": [...], "kamera": [...], "ortam": [...], "last_done": (anahtar, tarih) | None, "source": str}.
    Kaynak: Notion (iptaller hariç) ya da süreç hafızası; 22 Kasım tohumu en başta."""
    seed_keys = [skeleton_key(s["kamera"], s["acilis"], s["orta"], s["final"]) for s in SEED]
    full = (hist or {}).get("event_full")
    out = {"keys": list(seed_keys), "kamera": [s["kamera"] for s in SEED], "ortam": [], "last_done": None,
           "banned": shared_pairs((hist or {}).get("event_shared") or [])}
    if full is None:   # Notion yok: süreç hafızası
        out["keys"] += [m["iskelet"] for m in _MEMORY]
        out["kamera"] += [m["kamera"] for m in _MEMORY]
        out["ortam"] += [m["ortam"] for m in _MEMORY]
        out["source"] = "bellek"
        out["last_done"] = (seed_keys[-1], SEED[-1]["date"])   # tamamlanma bilgisi yok: bilinen son tamamlanan
        return out
    out["source"] = "notion"
    out["banned"] |= shared_pairs([r for r in full if r.get("shared")])
    for rec in full:
        if rec.get("status") == CANCELLED or rec.get("kalici"):   # 9 Ara: eski paylaşım yalnız kalıcı elemede
            continue
        axes = rec.get("axes") or {}
        key = _record_key(axes)
        if key:
            out["keys"].append(key)
            if (rec.get("status") or "").startswith(COMPLETED_PREFIX):
                out["last_done"] = (key, rec.get("date") or "")
        cam = axes.get("kamera") or ("K1" if axes.get("kamera_noktasi") == MARINA_SPOT else None)
        if cam:
            out["kamera"].append(cam)
        if axes.get("ortam") in GEOS:
            out["ortam"].append(axes["ortam"])
    if out["last_done"] is None:
        out["last_done"] = (seed_keys[-1], SEED[-1]["date"])
    return out


def shared_pairs(records: list[dict]) -> set[tuple[str, str]]:
    """9 Ara (Aşama 4 kuralı): paylaşılmış kayıtların (iskelet anahtarı, coğrafya) çiftleri; iptaller sayılmaz."""
    out = set()
    for rec in records:
        if rec.get("status") == CANCELLED:
            continue
        axes = rec.get("axes") or {}
        key = _record_key(axes)
        if key and axes.get("ortam") in GEOS:
            out.add((key, axes["ortam"]))
    return out


def open_candidates(event: str, view, spot: str, env: str, banned: set) -> list[tuple[str, str, str, str]]:
    return [c for c in candidates(event, view, spot, env) if (skeleton_key(*c), env) not in banned]


def avoid_banned_geo(event: str, view, spot: str, geo: str, seen: list[str], banned: set,
                     rng: random.Random) -> str:
    """Seçilen coğrafyada paylaşılmamış iskelet kalmadıysa paylaşılmamış adayı olan başka coğrafya (son 2 kuralıyla);
    hiç yoksa aynen (log)."""
    if not banned or open_candidates(event, view, spot, geo, banned):
        return geo
    pool = [g for g in GEOS if g != geo and open_candidates(event, view, spot, g, banned)]
    if not pool:
        log.warning(f"⚠️ Marina: paylaşılmış iskelet+coğrafya elenemedi (aday yok): {geo}")
        return geo
    cands, _ = _lru(pool, seen, GEO_BLOCK)
    return rng.choice(cands)


def remember(entry: dict) -> None:
    _MEMORY.append(entry)
    del _MEMORY[:-20]


def _lru(options: list, used: list, depth: int) -> tuple[list, list]:
    recent = set([u for u in used if u][-depth:]) if depth else set()
    left = [o for o in options if o not in recent]
    return (left, [o for o in options if o in recent]) if left else (list(options), [])


def choose_geo(seen: list[str], rng: random.Random) -> tuple[str, list]:
    cands, gone = _lru(list(GEOS), seen, GEO_BLOCK)
    return rng.choice(cands), gone


def candidates(event: str, view, spot: str, env: str) -> list[tuple[str, str, str, str]]:
    """(kamera, açılış, orta, final) adayları: izinli beat çiftleri × rotasyondaki uyumlu açılışlar × K1-K3, yasak
    iskelet hariç."""
    import core.event_structure as es
    import core.opening_axis as ox
    import core.proven_axes as pa
    out = []
    for b2, b3 in es.allowed_pairs(event, view, spot):
        for o in pa.openings(event, ox.allowed(event, env, b2, b3)):
            for k in CAMERA_POINTS:
                if (env, o or "A") in GEO_OPENING_FORBIDDEN:
                    continue
                if not forbidden(skeleton_key(k, o, b2, b3)):
                    out.append((k, o, b2, b3))
    return out


def resolve(event: str, view, spot: str, env: str, camera: str, opening: str, b2: str, b3: str,
            recent_keys: list[str], rng: random.Random,
            banned: set | None = None) -> tuple[tuple[str, str, str, str], list[str]]:
    """İlk seçim (kamera, açılış, beat çifti) iskelet kuralına uyuyorsa aynen; uymuyorsa en az değişiklikle uyan aday
    (önce kamera, sonra beat çifti, en son açılış değişir). Dönüş: (seçim, elenen anahtarlar). banned (9 Ara): bu
    coğrafyada paylaşılmış iskeletler aday değildir (hiç aday kalmazsa eleme yapılmaz, log)."""
    blocked = set([k for k in recent_keys if k][-SKELETON_BLOCK:])
    first = (camera, opening, b2, b3)
    cands = candidates(event, view, spot, env)
    if banned:
        open_ = [c for c in cands if (skeleton_key(*c), env) not in banned]
        if open_:
            cands = open_
        else:
            log.warning(f"⚠️ Marina: paylaşılmış iskelet+coğrafya elenemedi (aday yok): {env}")
    ok = [c for c in cands if skeleton_key(*c) not in blocked]
    if not ok:   # kademeli: son 1 (aday kalmazsa yalnız yasak iskelet elenir)
        blocked = set([k for k in recent_keys if k][-1:])
        ok = [c for c in cands if skeleton_key(*c) not in blocked] or cands
    gone = sorted({skeleton_key(*c) for c in cands} & blocked)
    if first in ok:
        return first, gone

    def cost(c):
        return (c[1] != opening) * 4 + (c[2:] != (b2, b3)) * 2 + (c[0] != camera)
    best = min(cost(c) for c in ok)
    return rng.choice(sorted(c for c in ok if cost(c) == best)), gone


def camera_pos(camera: str) -> str:
    """Kamera cümlesindeki yer ifadesi (frame_axis generic_camera 'pos')."""
    return f"on {CAMERA_POINTS[camera]}"


def compare_lines(prev: tuple[str, str] | None, key: str) -> list[str]:
    """Onay iskelet karşılaştırması (2 Ara madde 5; yalnız gösterim)."""
    return skeleton_compare_lines(prev, key, key_label)


def skeleton_compare_lines(prev: tuple[str, str] | None, key: str, label=None) -> list[str]:
    """Ortak Onay satırları: "Önceki üretim iskeleti: <anahtar> (<tarih>)" + "Bu üretim iskeleti: <anahtar>"; ikisi
    aynıysa ya da 2'den fazla öğe ortaksa başına "⚠️ BENZER İSKELET"."""
    label = label or (lambda k: k)
    if prev:
        pk, date = prev
        prev_line = f"Önceki üretim iskeleti: {label(pk)} ({date[:16].replace('T', ' ') or 'tarih yok'})"
    else:
        pk, prev_line = None, "Önceki üretim iskeleti: yok (bu modda tamamlanan üretim yok)"
    now = f"Bu üretim iskeleti: {label(key)}"
    if pk:
        a, b = pk.split("|"), key.split("|")
        common = sum(1 for x, y in zip(a, b) if x == y)
        if pk == key or common > 2:
            now = "⚠️ BENZER İSKELET " + now
    return [prev_line, now]
