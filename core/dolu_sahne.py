"""DOLU SAHNE kapısı (17 Ara 2026, Bahadır, büyük toplu düzeltme madde 1).

Kie'ye gidecek her kod hikâyeli prompt ✋ Onay'dan ÖNCE bu şartlardan geçer (views() anahtarı + Hat 2):
  a) İnsan: rakamla en az 6 kişi ve "run/sprint/flee ... at full speed". Küçültücü ifade yasak ("barely visible",
     "far distance", "middle or far distance", "tiny figures" ve benzerleri).
  b) Araç: kara sahnelerinde kamera cümlesi dışındaki sahne tarifinde en az bir araç ifadesi (cars, traffic, taxis,
     pickup, bus ...). Deniz/göl yüzeyinde yüzen kara aracı yasak (bütün modlarda). Deniz sahneleri (falez, meteor)
     araç şartından muaf: sahne suyun üstünde, araç arayınca Seedance denize araba koyuyordu (17 Ara sabah meteor).
  c) İlk cümlede temas, build-up fiili yok (core/acilis_kapisi; mevcut kural, burada tüm modlarda hata seviyesinde).
  d) Kamera-sahne çelişkisi yok: göz hizası kamera, üstünde durduğu kaldırımı/zemini çökerten beat ile eşleşmez;
     benzinlik kamerası (G1) yalnız yol tipi sahnede (yol, sokak, cadde, bulvar, kavşak, benzinlik), meydanda asla
     (ateş hortumunda sahne ekseni açık: yalnız S3 benzinlikli kavşak, core/hat1.CAMERA_SCENE_EXCLUDE).

Geçmeyen kombinasyon seçilmez: Hat 1 ve yer yarılması seçimde eler (fits), diğer modlarda prompt_generator aynı modu
en fazla MAX_TRIES kez yeniden kurar; bulamazsa DoluSahneError -> Telegram "❌ Dolu sahne şartı sağlanamadı: <mod>".
"""
from __future__ import annotations

import functools
import re

MAX_TRIES = 20
MIN_PEOPLE = 6
FAIL_MESSAGE = "❌ Dolu sahne şartı sağlanamadı: {mod}"

_NUM = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        "eleven": 11, "twelve": 12}
PEOPLE_NOUNS = (r"people|villagers|neighbors|residents|tourists|others|pedestrians|men|women|children|bystanders|"
                r"onlookers|commuters|drivers|passengers|hikers|workers|persons|skiers|shoppers|locals|students|"
                r"surfers|beachgoers|families|guests|spectators|fishermen|sailors|civilians|firefighters")
PEOPLE_RX = re.compile(r"\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\b((?:\s+[\w-]+){0,3}?)\s+"
                       rf"(?:{PEOPLE_NOUNS})\b", re.IGNORECASE)
SPEED_RX = re.compile(r"\b(?:run|runs|running|sprint|sprints|sprinting|flee|flees|fleeing)\b[^.;]{0,40}?\bat full "
                      r"speed", re.IGNORECASE)
SMALL_RX = re.compile(r"barely visible|far distance|middle or far|tiny figures?|tiny people|small figures|"
                      r"distant figures|specks?\b", re.IGNORECASE)
VEHICLE_RX = re.compile(r"\b(?:cars?|traffic|taxis?|cabs?|pickups?|trucks?|bus|buses|vans?|SUVs?|sedans?|vehicles?|"
                        r"scooters?|trams?|motorbikes?|motorcycles?|jeepneys?|hatchbacks?)\b", re.IGNORECASE)
# Olumsuz kalıp ("no cars, boats or objects floating") araç sayılmaz
NEGATED_RX = re.compile(r"\b(?:no|never|without)\b[^.;:]*", re.IGNORECASE)
FLOATING_RX = re.compile(r"\b(?:cars?|vehicles?|trucks?|buses|bus|vans?|taxis?|pickups?|SUVs?)\b[^.;]{0,30}?"
                         r"\b(?:float\w*|bob\w*|adrift)\b", re.IGNORECASE)
WATER_SURFACE_RX = re.compile(r"\b(?:sea|ocean|lake|bay|harbou?r water|open water)\b", re.IGNORECASE)
# (d) göz hizası kameranın zemini: yakın taraftaki yol/kaldırım çöker
GROUND_COLLAPSE_RX = re.compile(r"near[- ]side (?:road |sidewalk )?drops|taking the sidewalk|sidewalk (?:collapses|caves in|drops)",
                                re.IGNORECASE)
GAS_CAM = "gas station convenience store"
ROAD_SCENE_RX = re.compile(r"gas station|\broads?\b|\bstreets?\b|avenue|boulevard|intersection|highway", re.IGNORECASE)
SQUARE_RX = re.compile(r"\bsquare\b", re.IGNORECASE)
# Deniz sahneleri: araç şartı yok (yüzen araç yasağı geçerli)
# 2 Oca 2027: marina (Setting satırı değişmez, rıhtımda araç yazmıyor; araç yalnız nesne havuzunda gelir)
SEA_MODES = frozenset({"yeni:falez", "hat1:meteor", "marina"})
# Rakamlı kişi şartından muaf modlar. 18 Ara (Bahadır): falez muafiyeti kalktı, tekne cümlesi rakamlı ("with about
# eight people on each deck"), kapıdan normal geçer. Eski kayıt PEOPLE_EXEMPT_ESKI_18ARA.
PEOPLE_EXEMPT_ESKI_18ARA = {"yeni:falez": "talimattaki birebir tekne cümlesi: beş teknenin güvertesinde insanlar (rakamsız)"}
PEOPLE_EXEMPT: dict[str, str] = {
    # 22 Ara (4. tur): HIT_ATES birebir ("Neighbors flee down the street below", rakamsız); kelime eklenmez
    "hat1:ates": "22 Ara (4. tur): ateş hortumu HIT_ATES birebir, insanlar hit'teki gibi rakamsız",
    # 23 Ara: ani sel 0-15 sn HIT_SEL birebir ("Five people"); yerine bayt kontrolü (hat1.sel_birebir_issues)
    "hat1:sel": "23 Ara: ani sel 0-15 sn hit metni birebir, hit'teki gibi beş kişi",
    # 23 Ara (5. tur): köprü v3 "a dozen people" diyor (12 kişi, sayaç "dozen"ı saymaz); yerine bayt kontrolü
    "yeni:nehir_kopru": "23 Ara: köprü v3 0-15 sn metni talimattan, 'a dozen people'",
}
# 23 Ara (Bahadır): köprünün 0-15 sn metni talimattan, "at full speed" yok; kelime eklenmez. Bu modda yalnız bu şart
# aranmaz, yerine bayt kontrolü (yeni_kategoriler.issues). Araç şartı 5. turdan beri normal aranır (köprüde trafik var)
HIZ_MUAF: dict[str, str] = {
    "yeni:nehir_kopru": "23 Ara: köprü 0-15 sn metni talimattan (sprint, 'at full speed' yok)",
}


class DoluSahneError(RuntimeError):
    """20 denemede dolu sahne şartını sağlayan kombinasyon bulunamadı."""

    def __init__(self, mod: str, problems: list[str] | None = None):
        self.mod = mod
        self.problems = list(problems or [])
        super().__init__(FAIL_MESSAGE.format(mod=mod))


def _cam_sentence_span(text: str) -> tuple[int, int] | None:
    import core.kamera_simge as ks
    m = ks.CAM_SENTENCE_RX.search(text)
    if m:
        return m.start(), m.end()
    for t in ks.eye_texts():
        i = text.find(t)
        if i >= 0:
            return i, i + len(t)
    for t in _hat2_cameras():
        i = text.find(t)
        if i >= 0:
            return i, i + len(t)
    return None


def _hat2_cameras() -> list[str]:
    try:
        import core.hat2 as h2
        return list(h2.CAMERAS.values())
    except Exception:   # noqa: BLE001 - Hat 2 yoksa kamera listesi boş
        return []


def scene_text(text: str) -> str:
    """Kamera cümlesi çıkarılmış sahne metni (kameranın kendi aracı/benzinliği sahne sayılmaz)."""
    span = _cam_sentence_span(text or "")
    if span:
        text = text[:span[0]] + " " + text[span[1]:]
    return text


def people_count(text: str) -> int:
    return sum(_NUM[m.group(1).lower()] for m in PEOPLE_RX.finditer(text or ""))


def is_eye_prompt(text: str) -> bool:
    return "at chest height" in (text or "")


def _birebir_metin(text: str, view_key: str) -> bool:
    """26 Ara (Bahadır): heyelan Amalfi = 11 Ara Rio hit promptu birebir. Hit'te "at full speed" yok, "middle or far
    distance" var; bu iki şart yalnız bayt bayt o metinde aranmaz. Heyelanın diğer coğrafyalarında kapı aynen."""
    if view_key != "hat1:heyelan":
        return False
    import core.hat1 as h1
    return h1.amalfi_birebir(text)


def _dozen_istisna(text: str, view_key: str) -> int:
    """1 Oca 2027 (Bahadır): kül bulutu Seattle açılışı birebir "a dozen people" (12 kişi; sayaç "dozen"ı saymaz).
    Yalnız o açılış cümlesi 12 sayılır; kül'ün diğer metinlerinde ve diğer modlarda sayaç aynen."""
    if view_key != "hat1:kul":
        return 0
    import core.hat1 as h1
    return 12 if h1.SEATTLE_INSAN in text else 0


def issues(text: str, view_key: str) -> list[str]:
    """Boş = geçer. view_key: views() anahtarı ("hat1:kul", "yer_yarilmasi", "hat2:dolu_supercell" ...)."""
    import core.acilis_kapisi as ak
    text = text or ""
    out = []
    n = people_count(text) + _dozen_istisna(text, view_key)
    if n < MIN_PEOPLE and view_key not in PEOPLE_EXEMPT:
        out.append(f"dolu sahne (a): {n} kişi (en az {MIN_PEOPLE}, rakamla)")
    birebir = _birebir_metin(text, view_key)
    if view_key not in HIZ_MUAF and not birebir and not SPEED_RX.search(text):
        out.append("dolu sahne (a): 'run/sprint/flee at full speed' yok")
    for m in () if birebir else SMALL_RX.finditer(text):
        out.append(f"dolu sahne (a): küçültücü ifade: {m.group(0)}")
    scene = scene_text(text)
    if view_key not in SEA_MODES and not VEHICLE_RX.search(NEGATED_RX.sub(" ", scene)):
        out.append("dolu sahne (b): kara sahnesinde araç ifadesi yok")
    for sent in re.split(r"(?<=[.;])\s+", NEGATED_RX.sub(" ", scene)):   # deniz/göl yüzeyinde yüzen kara aracı
        if WATER_SURFACE_RX.search(sent):
            out += [f"dolu sahne (b): denizde/gölde yüzen araç: {m.group(0)}" for m in FLOATING_RX.finditer(sent)]
    out += [f"dolu sahne (c): {x}" for x in ak.opening_issues(ak.opening_of(text))]
    if is_eye_prompt(text) and GROUND_COLLAPSE_RX.search(scene):
        out.append("dolu sahne (d): göz hizası kamera, zemini (yakın kaldırım) çöken beat ile")
    if GAS_CAM in text and (SQUARE_RX.search(scene) or not ROAD_SCENE_RX.search(scene)):
        out.append("dolu sahne (d): benzinlik kamerası yol tipi olmayan sahnede")
    return out


@functools.lru_cache(maxsize=50000)
def ok(text: str, view_key: str) -> bool:
    """Seçim döngüleri aynı metni çok kez sorar (yer yarılması bir kurulumda ~1460); sonuç metne bağlı, önbellekli."""
    return not issues(text, view_key)


def view_key_of(config: dict) -> str | None:
    """prompt_generator config'inden kapı anahtarı (kod hikâyeli modlar). Kapı dışı (GPT normal hat, /kayitli ile
    birebir yeniden gönderilen eski prompt: yeniden seçim yok) None."""
    if config.get("kayitli"):
        return None
    if config.get("hat1"):
        import core.hat1 as h1
        m = h1.mode_of(config.get("hat1"))
        return f"hat1:{m}" if m else None
    if config.get("hat2"):
        import core.hat2 as h2
        m = h2.mode_of(config.get("hat2"))
        return f"hat2:{m}" if m else None
    if config.get("yeni_kategori"):
        import core.yeni_kategoriler as yk
        m = yk.mod_of(config.get("yeni_kategori"))
        return f"yeni:{m}" if m else None
    if config.get("ates_tahliye"):
        import core.ates_tahliye as at
        k = at.kind_of(config.get("ates_tahliye"))
        if not k or at.surum_of(k, config.get(at.SURUM_KEYS[k])) != at.AKTIF_SURUM[k]:
            return None   # eski sürüm (config) kapı dışı
        return f"ates_tahliye:{k}"
    import core.hit_prompts as hp
    # Yalnız AKTİF sürüm kapıda (eski sürümler config ile kayıt/test için çalışır, menüde yok)
    if config.get("dalga24"):
        return "dalga24" if hp.dalga24_surum(config.get(hp.DALGA24_SURUM_KEY)) == "v2" else None
    ev = config.get("event") or ""
    if ev and getattr(hp, "YER_YARILMASI_EVENT", None) == ev:
        return ("yer_yarilmasi" if hp.yer_yarilmasi_surum(config.get(hp.YER_YARILMASI_SURUM_KEY)) == "v9"
                and config.get(hp.YER_YARILMASI_SURUM_KEY) not in ("v4", "v5") else None)
    if ev and getattr(hp, "BARAJ_EVENT", None) == ev:
        return "baraj" if hp.baraj_surum(config.get(hp.BARAJ_SURUM_KEY)) == "v5" else None
    return None


def stats() -> dict[str, dict]:
    """Rapor/test: her aktif modun bütün sığan kombinasyonlarında kapıya takılan sayısı (şartlara göre)."""
    import collections
    import core.kamera_simge as ks
    out = {}
    for v in all_views():
        c = collections.Counter()
        n = 0
        for _, p in v["prompts"]():
            n += 1
            probs = issues(p, v["key"])
            for x in {x.split(":")[0] for x in probs}:
                c[x] += 1
            if probs:
                c["toplam"] += 1
        out[v["key"]] = {"kombinasyon": n, **dict(c)}
    return out


def all_views() -> list[dict]:
    """views() + Hat 2 (Hat 2 views() dışında; kapı onu da kapsar)."""
    import core.kamera_simge as ks
    import core.hat2 as h2
    out = list(ks.views())
    for mod in h2.active_modes():
        out.append({"key": f"hat2:{mod}",
                    "prompts": (lambda mod=mod: [((g, k, a, b), p) for g, k, a, b, p in h2.combos(mod)])})
    return out
