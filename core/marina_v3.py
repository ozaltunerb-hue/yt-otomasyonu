"""
🌪️ Hortum marina rıhtımını geçer v3 (2 Oca 2027, Bahadır): ilk saniye + kamera menüsü + nesne havuzu + ışık + kıyafet.

- Hikâye tamamen koddan, GPT yok. Tek açılış (A ve B pasif): hortum zaten karada, kameranın karşısındaki yola geliyor;
  altı kişi zaten kameraya koşuyor. İki cümle birebir (ACILIS + INSAN).
- Kamera: K1 (aynen) ve K3 (yeni yön: rıhtım ve arkasındaki yol). K2 pasif.
- Menü: coğrafya (G1-G4 + 🎲) → kamera (K1, K3 + 🎲) → onay. Seçilen hiçbir adımda değişmez; rotasyon yalnız 🎲'de.
- Orta: Y8, Y9 ve nesne havuzu (eski Y10 = yelkenli + balıkçı teknesi + park halindeki araba + kargo vanı). Havuz iskelette
  tek orta sayılır; son kullanılan nesne (iptaller dahil) bir sonraki nesne olarak gelmez. Final: Z1, Z8, Z9.
- Işık cümlesi hikâyeden sonra, kamera metninden önce gider (v2'de seçiliyor ama prompt'a yazılmıyordu).
- Kıyafet cümlesi yalnız bu modda farklı (KIYAFET): stil eki ortak koddan alınır, tek cümlesi burada değişir.

Y8, Y9, Z1, Z8, Z9 ve Setting metinleri ortak havuzdan okunur, değişmez. v2 (core/marina_axes.py + normal hat) kodda
duruyor: MARINA_V3 = False ile bayt bayt geri gelir.
"""
from __future__ import annotations

import json
import logging
import random

import core.event_structure as es
import core.marina_axes as ma

log = logging.getLogger("MarinaV3")

MARINA = ma.MARINA
MARINA_V3 = True   # False = v2 (GPT'li normal hat, core/marina_axes.py)
DOMAIN = "coastal_tornado_landfall"
KEY = "marina"   # kamera menüsü ve dolu sahne kapısı anahtarı
SURUM = "v3"
MODE_LABEL = "🌪️ Hortum marina rıhtımını geçer"

ACILIS = ("The tornado is already ashore, crossing the marina quay toward the road across from the camera, big in frame, "
          "tearing up spray and debris.")
INSAN = "Six people already sprint toward the camera, nobody standing still."
PEOPLE = 6
ACILIS_KODU = "E"   # iskelet anahtarındaki açılış türü (v2: A / tekne)
ACILIS_ONAY = "hortum zaten karada, kameranın karşısında; altı kişi kameraya koşuyor"

CAMERAS = {
    "K1": ma.CAMERA_POINTS["K1"],
    "K3": "the top floor of a waterfront building, facing the marina quay and the road behind it",
}
CAMERAS_PASIF = {"K2": ma.CAMERA_POINTS["K2"]}
CAMERA_LABELS = {"K1": "yüksek balkon", "K3": "sahil binasının üst katı, rıhtıma ve arkasındaki yola bakar"}
GEOS = ma.GEOS

MIDS = ("Y8", "Y9")
HAVUZ = "nesne"   # iskelette nesne havuzunun türü
FINALS = ("Z1", "Z8", "Z9")
NESNELER = {
    "yelkenli": "The tornado lifts a moored sailboat out of the water and smashes it down onto the quay.",   # eski Y10
    "balikci": "The tornado lifts a moored fishing boat out of the water and smashes it down onto the quay.",
    "araba": "The tornado lifts a parked car off the quay and smashes it down onto the road.",
    "van": "The tornado lifts a parked cargo van off the quay and smashes it down onto the road.",
}
NESNE_LABELS = {"yelkenli": "yelkenli", "balikci": "balıkçı teknesi", "araba": "park halindeki araba", "van": "kargo vanı"}

KIYAFET_ESKI = "All people are ordinary civilians in everyday clothes"
KIYAFET = ("All people are ordinary civilians, each person dressed differently, in varied everyday clothes and colors")

MAX_WORDS = ma.MAX_WORDS   # modun tavanı (genel sınır 230)
MAX_CHARS = 1400
GEO_BLOCK, LIGHT_BLOCK, SKELETON_BLOCK, FG_BLOCK = ma.GEO_BLOCK, 2, ma.SKELETON_BLOCK, ma.FG_BLOCK
ON_PLAN = ("korkuluk", "boş")
CHECK = ("Kontrol: hortum ilk karede karada ve büyük mü, altı kişi kameraya mı koşuyor, kıyafetler farklı mı, kamera sabit "
         "mi?")
_MEMORY: list[dict] = []   # Onay'a giden son seçimler (Notion okunamazsa geçmiş)


def active(event: str | None) -> bool:
    return MARINA_V3 and event == MARINA


# ── Metin ────────────────────────────────────────────────────────────────────────────────────────────────────────
def _cumle(text: str) -> str:
    text = text.strip().rstrip(".")
    return text[:1].upper() + text[1:] + "."


def mid_text(mid: str) -> str:
    """mid: Y8 / Y9 ya da nesne kodu."""
    return NESNELER[mid] if mid in NESNELER else _cumle(es.beat_text(MARINA, "slice_2", mid, None))


def final_text(final: str) -> str:
    return _cumle(es.beat_text(MARINA, "slice_3", final, None))


def lights() -> list[str]:
    """v2'nin rotasyondaki ışıkları (aynı kural)."""
    import core.proven_axes as pa
    import core.scene_env as sv
    from core.skeleton_pipeline import EVENT_SKELETONS
    base = list(EVENT_SKELETONS[MARINA]["weather"])
    return pa.lights(MARINA, base + [x for x in sv.LIGHT_ADD[MARINA] if x not in base], base)


def light_text(light: str) -> str:
    """"a dark green storm light" → "Dark green storm light." """
    return _cumle(light.removeprefix("a ").removeprefix("an "))


def story(mid: str, final: str) -> str:
    a, b, c = es.SLICE_LABELS
    return f"{a}: {ACILIS} {INSAN} {b}: {mid_text(mid)} {c}: {final_text(final)}"


def style(camera: str, geo: str, fg: str) -> str:
    """Kamera + Setting + kıyafet: ortak stil eki, yalnız kamera yeri (K3) ve kıyafet cümlesi bu modda değişir."""
    from core.skeleton_pipeline import style_suffix
    base = style_suffix(MARINA, None, ma.MARINA_SPOT, scene_env=geo,
                        frame={"type": "balkon", "pos_spot": ma.MARINA_SPOT, "fg": fg, "mode": "B", "marina_k": "K1"})
    for old, new in ((ma.camera_pos("K1"), f"on {CAMERAS[camera]}"), (KIYAFET_ESKI, KIYAFET)):
        if base.count(old) != 1:
            raise es.StructureError(f"marina v3: stil ekinde '{old}' {base.count(old)} kez")
        base = base.replace(old, new)
    return base


def tail(camera: str, geo: str, light: str, fg: str) -> str:
    return f"{light_text(light)} {style(camera, geo, fg)}"


def prompt(camera: str, geo: str, mid: str, final: str, light: str, fg: str) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(story(mid, final), tail(camera, geo, light, fg))


# ── Birleşimler ──────────────────────────────────────────────────────────────────────────────────────────────────
def skeleton_key(camera: str, mid: str, final: str) -> str:
    return "|".join((camera, ACILIS_KODU, HAVUZ if mid in NESNELER else ma.type_of(mid), ma.type_of(final)))


def skeletons(camera: str) -> list[tuple[str, str]]:
    """(orta ya da HAVUZ, final). K1 + tekne çarpışması + marina ofisi yasağı (22 Kas) ve havuzun çift yasakları aynen."""
    # Nesne havuzu çift yasaklarında Y10 sayılır
    ok = set(es.allowed_pairs(MARINA, None, ma.MARINA_SPOT))
    return [(m, f) for m in (*MIDS, HAVUZ) for f in FINALS if (("Y10" if m == HAVUZ else m), f) in ok
            and not ma.forbidden(skeleton_key(camera, "yelkenli" if m == HAVUZ else m, f))]


def combos():
    """Bütün birleşimler: (kamera, coğrafya, orta, final, ışık, ön plan)."""
    for k in CAMERAS:
        for g in GEOS:
            for m, f in skeletons(k):
                for mid in (NESNELER if m == HAVUZ else (m,)):
                    for li in lights():
                        for fg in ON_PLAN:
                            yield k, g, mid, f, li, fg


def fits(*combo) -> bool:
    text = prompt(*combo)
    return len(text.split()) <= MAX_WORDS and len(text) <= MAX_CHARS


# ── Geçmiş ve seçim ──────────────────────────────────────────────────────────────────────────────────────────────
def history(records: list | None) -> list[dict]:
    """Ham Notion kayıtları (None = okunamadı: süreç hafızası) → eskiden yeniye seçimler. v2 kayıtları da sayılır."""
    import core.axes_history as ah
    if records is None:
        return list(_MEMORY)
    out = []
    for rec in records:
        p = ah.parse_record(rec or {})
        if not p or p["event"] != MARINA:
            continue
        ax, beats = p["axes"], p["axes"].get("beats") or ""
        nesne = None
        try:
            nesne = (json.loads(rec.get("eksenler") or "{}").get("axes") or {}).get("nesne")
        except ValueError:
            pass
        out.append({"iskelet": ma._record_key(ax), "ortam": ax.get("ortam") if ax.get("ortam") in GEOS else None,
                    "kamera": ax.get("kamera") or ("K1" if ax.get("kamera_noktasi") == ma.MARINA_SPOT else None),
                    "isik": ax.get("light"), "on_plan": ax.get("on_plan"),
                    "nesne": nesne or ("yelkenli" if beats.startswith("Y10+") else None),
                    "status": rec.get("status") or "", "date": rec.get("date") or "", "shared": bool(rec.get("shared")),
                    "kalici": bool(rec.get("kalici"))})
    return out


def last_camera(records: list | None = None) -> str | None:
    cams = [h["kamera"] for h in history(records) if h.get("kamera") and h.get("status") != ma.CANCELLED]
    return cams[-1] if cams else None


def _pick(options: list, used: list, depth: int, rng) -> object:
    return rng.choice(ma._lru(list(options), used, depth)[0])


def choose(hist: list[dict], geo: str | None, camera: str | None, rng) -> dict:
    """Menüden gelen coğrafya / kamera hiçbir adımda değişmez; diğer eksenler döner."""
    import core.kamera_simge as ks
    son = [h for h in hist if not h.get("kalici")]                         # iptaller dahil (Onay'a gelen)
    live = [h for h in son if h.get("status") != ma.CANCELLED]
    banned = {(h["iskelet"], h["ortam"]) for h in hist if h.get("shared") and h.get("status") != ma.CANCELLED
              and h.get("iskelet") and h.get("ortam")}
    seen = lambda src, k: [h[k] for h in src if h.get(k)]   # noqa: E731
    cams = [camera] if camera else list(CAMERAS)
    open_ = lambda g, ks_: [(k, m, f) for k in ks_ for m, f in skeletons(k)   # noqa: E731
                            if (skeleton_key(k, "yelkenli" if m == HAVUZ else m, f), g) not in banned]
    g = geo or _pick([x for x in GEOS if open_(x, cams)] or list(GEOS), seen(live, "ortam"), GEO_BLOCK, rng)
    if camera:
        k = camera
    else:
        uygun = [c for c in cams if open_(g, [c])] or cams
        k = rng.choice(ks.camera_pool(uygun, live, g, set(), mod_key=KEY))
    pairs = [(m, f) for _, m, f in open_(g, [k])]
    if not pairs:   # bu seçimin bütün iskeletleri paylaşılmış: seçim korunur, yalnız eleme yapılmaz
        log.warning(f"⚠️ Marina v3: paylaşılmış iskelet elenemedi (aday yok): {k} {g}")
        pairs = skeletons(k)
    anahtar = lambda p: skeleton_key(k, "yelkenli" if p[0] == HAVUZ else p[0], p[1])   # noqa: E731
    son_iki = set(seen(son, "iskelet")[-1:])   # iptal edilen son iskelet de (re-roll aynı videoyu vermesin)
    for blocked in (set(seen(live, "iskelet")[-SKELETON_BLOCK:]) | son_iki, son_iki, set()):
        left = [p for p in pairs if anahtar(p) not in blocked]
        if left:
            break
    mid, final = rng.choice(left)
    if mid == HAVUZ:
        mid = _pick(list(NESNELER), seen(son, "nesne"), 1, rng)
    fg = _pick(list(ON_PLAN), seen(son, "on_plan"), FG_BLOCK, rng)
    isiklar = [li for li in lights() if fits(k, g, mid, final, li, fg)]   # sınırı aşan birleşim seçilmez, kısaltılmaz
    if not isiklar:
        raise es.StructureError(f"{MODE_LABEL}: {k} {g} {mid}+{final} {MAX_WORDS} kelimeye sığmıyor")
    return {"geo": g, "camera": k, "mid": mid, "final": final, "fg": fg,
            "light": _pick(isiklar, seen(son, "isik"), LIGHT_BLOCK, rng)}


# ── Son denetim ──────────────────────────────────────────────────────────────────────────────────────────────────
def camera_word_issues(text: str) -> list[str]:
    """Hikâyede "camera" yasağı: yalnız onaylı iki cümle (ACILIS, INSAN; birebir, birer kez) muaf, kalan metin denetlenir."""
    from core.creative_pipeline import CAMERA_WORDS, find_terms
    for allowed in (ACILIS, INSAN):
        text = text.replace(allowed, " ", 1)
    hits = find_terms(CAMERA_WORDS, text)
    return [f"hikâyede kamera kelimesi: {', '.join(map(str, hits))}"] if hits else []


def text_issues(story_text: str, tail_text: str, text: str) -> list[str]:
    """Açılış, olay, yasak fiil, dolu sahne ve hikâye kuralları (metin üzerinden)."""
    import core.acilis_kapisi as ak
    import core.dolu_sahne as ds
    import core.pool_word_gate as pwg
    from core.creative_pipeline import STORY_RULES, story_rule_issues
    from core.prompt_generator import event_fidelity_issues
    out = camera_word_issues(story_text)
    plain = story_text
    for lab in es.SLICE_LABELS:
        plain = plain.replace(f"{lab}: ", "")
        if text.count(f"{lab}:") != 1:
            out.append(f"zaman etiketi {lab} bir kez değil")
    opening = ak.opening_of(text)
    if opening != f"{ACILIS} {INSAN}":
        out.append("açılış onaylı iki cümleyle birebir aynı değil")
    out += ak.opening_issues(opening) + ak.contact_issues(opening)
    temiz = text
    for cumle in NESNELER.values():   # "lifts": yalnız onaylı nesne cümlelerinde, birebir
        temiz = temiz.replace(cumle, " ")
    out += [f"yasak kök: {t}" for t in pwg.term_hits(temiz, MARINA)]
    out += ds.issues(text, KEY)
    out += event_fidelity_issues(MARINA, story_text)
    out += [i["missing"] for i in story_rule_issues(MARINA, None, plain, tail_text)
            if i["rule"] in STORY_RULES and i["rule"] != "b_no_camera_words"]   # kamera kuralı yukarıda
    if KIYAFET not in text or KIYAFET_ESKI + "," in text:
        out.append("kıyafet cümlesi yok")
    if len(text.split()) > MAX_WORDS or len(text) > MAX_CHARS:
        out.append(f"{len(text.split())} kelime / {len(text)} karakter (en fazla {MAX_WORDS} / {MAX_CHARS})")
    return out


def issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: metin koddan yeniden kurulanla birebir aynı mı + metin kapıları. Boş = gönder."""
    tb = structure.get("marina") or {}
    combo = tuple(tb.get(k) for k in ("camera", "geo", "mid", "final", "light", "fg"))
    if combo not in set(combos()):
        return [f"marina v3: geçersiz birleşim {combo}"]
    camera, geo, mid, final, light, fg = combo
    out = []
    for key, want, name in (("prompt", prompt(*combo), "prompt"), ("story", story(mid, final), "hikâye"),
                            ("style_suffix", tail(camera, geo, light, fg), "stil eki")):
        if info.get(key) != want:
            out.append(f"{name} kalıpla yeniden kurulanla birebir aynı değil")
    return out + text_issues(info.get("story") or "", info.get("style_suffix") or "", info.get("prompt") or "")


# ── Onay ve sahne ────────────────────────────────────────────────────────────────────────────────────────────────
def orta_satiri(mid: str) -> str:
    return (f"Orta (4-9s): nesne havuzu · nesne: {NESNE_LABELS[mid]} «{mid_text(mid)}»" if mid in NESNELER
            else f"Orta (4-9s): {mid} «{mid_text(mid)}»")


def lines(tb: dict) -> str:
    text = tb["prompt"]
    menu = " · menüden seçildi, re-roll'da korunur"
    out = [
        f"Mod: {MODE_LABEL}",
        f"Sürüm: {SURUM}",
        f"Kamera noktası: {tb['camera']} ({CAMERA_LABELS[tb['camera']]}), sabit" + (menu if tb["camera_menu"] else ""),
        f"Açılış (0-4s): {ACILIS_ONAY}",
        orta_satiri(tb["mid"]),
        f"Final (9-15s): {tb['final']} «{final_text(tb['final'])}»",
        f"Işık: «{light_text(tb['light'])}»",
        f"Coğrafya: {tb['geo']} {ma.GEO_LABELS[tb['geo']]} «{GEOS[tb['geo']]}»" + (menu if tb["geo_menu"] else ""),
        "Kıyafet: herkes farklı giyimli (deneme, yalnız bu mod)",
        f"Kelime: {len(text.split())} (en fazla {MAX_WORDS}) · karakter: {len(text)} (en fazla {MAX_CHARS})",
        tb["axes_line"], *tb["compare_lines"], CHECK,
    ]
    return "\n".join(x for x in out if x)


async def scene_from_config(config: dict) -> dict:
    """prompt_generator girişi: eksen geçmişi Notion'dan (okunamazsa süreç hafızası, üretim durmaz), seçimler menüden."""
    import asyncio
    records, source, loader = None, "bellek", config.get("axes_loader")
    if loader:
        try:
            records = await asyncio.to_thread(loader, DOMAIN)
            if records is not None and not isinstance(records, list):
                raise TypeError(f"eksen geçmişi liste değil: {type(records).__name__}")
            source = "notion" if records is not None else "bellek"
        except Exception as e:   # noqa: BLE001 - okuma hatası üretimi durdurmaz
            log.warning(f"⚠️ Marina eksen geçmişi okunamadı, süreç hafızasıyla devam: {e}")
            records = None
    return build_scene(records, history_source=source, geo=config.get("marina_geo") or None,
                       camera=config.get("mod_cam") or None)


def build_scene(records: list | None = None, rng=None, history_source: str = "bellek", geo: str | None = None,
                camera: str | None = None) -> dict:
    """Sahne (GPT yok). records: Notion "Eksenler" ham kayıtları; geo / camera: menü seçimi (None = 🎲)."""
    import core.axes_history as ah
    import core.hit_prompts as hp
    import core.kamera_simge as ks
    from core.skeleton_pipeline import SKELETON_CAMERA
    if (geo is not None and geo not in GEOS) or (camera is not None and camera not in CAMERAS):
        raise es.StructureError(f"{MODE_LABEL}: menü seçimi geçersiz ({geo} / {camera})")
    hist = history(records)
    c = choose(hist, geo, camera, rng or random)
    g, k, mid, final, light, fg = (c[x] for x in ("geo", "camera", "mid", "final", "light", "fg"))
    key = skeleton_key(k, mid, final)
    nesne = mid if mid in NESNELER else None
    _MEMORY.append({"iskelet": key, "kamera": k, "ortam": g, "isik": light, "on_plan": fg, "nesne": nesne})
    del _MEMORY[:-20]
    ks.remember_onay(KEY, k)
    st, tl, text = story(mid, final), tail(k, g, light, fg), prompt(k, g, mid, final, light, fg)
    opening = f"{ACILIS} {INSAN}"
    plain = f"{opening} {mid_text(mid)} {final_text(final)}"
    done = [(h["iskelet"], h["date"]) for h in hist if (h.get("status") or "").startswith(ma.COMPLETED_PREFIX)
            and h.get("iskelet") and not h.get("kalici")]
    repeat = (f"iskelet son {SKELETON_BLOCK} · coğrafya son {GEO_BLOCK} · ışık son {LIGHT_BLOCK} · nesne üst üste gelmez "
              f"(geçmiş: {history_source})")
    if geo or camera:
        repeat += " · menüden (korunur): " + ", ".join(x for x in (geo, camera) if x)
    beat = f"nesne: {NESNE_LABELS[nesne]}" if nesne else mid
    trace, axes_line = hp.mode_display(
        {"trace": {"pipeline": "creative", "structured": True, "domain": DOMAIN, "event": MARINA, "ship": "None",
                   "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": GEOS[g], "outcome": "-",
                   "recent_count": 0}}, {}, mode=MODE_LABEL,
        camera=f"{k} {CAMERA_LABELS[k]}, sabit (never pans, turns or follows)", opening=opening,
        mid=(beat, mid_text(mid)), final=(final, final_text(final)), plain=plain, spot=CAMERA_LABELS[k],
        weather=light_text(light),
        axes={"sürüm": SURUM, "kamera noktası": k, "orta": beat, "final": final, "ışık": light_text(light),
              "coğrafya": f"{g} {ma.GEO_LABELS[g]}", "ön plan": fg, "kişi": PEOPLE, "kamera modu": "elde, sabit"},
        repeat=repeat)
    trace = {**trace, "surum": SURUM, "cografya": g, "axes_source": history_source, "no_vehicle_axis": True,
             "no_people_axis": True}
    tb = {"surum": SURUM, "event": MARINA, **c, "iskelet": key, "nesne": nesne, "story": st, "suffix": tl,
          "prompt": text, "geo_menu": bool(geo), "camera_menu": bool(camera), "axes_line": axes_line,
          "compare_lines": ma.compare_lines(done[-1] if done else None, key) if records is not None else
          ["Önceki üretim iskeleti: bilinmiyor (Notion geçmişi okunamadı)", f"Bu üretim iskeleti: {ma.key_label(key)}"]}
    tb["lines"] = lines(tb)
    beats = f"{'Y10' if nesne else mid}+{final}"
    axes_json = ah.axes_json(MARINA, {
        "spot": ma.MARINA_SPOT, "view": None, "light": light, "vehicle": None, "people": PEOPLE, "beats": beats,
        "surum": SURUM, "kamera": k, "kamera_noktasi": ma.MARINA_SPOT, "on_plan": fg, "ortam": g, "acilis": ACILIS_KODU,
        "iskelet": key, "nesne": nesne})
    structure = {"marina": tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {g} {ma.GEO_LABELS[g]} · kamera = {k} ({MODE_LABEL})",
                 "story_source": f"Hikâye: kod (birebir) · {MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": opening, "people": PEOPLE, "kadraj": None,
                                  "beat_2": hp.donma_caption_beat(mid_text(mid)),
                                  "beat_3": hp.donma_caption_beat(final_text(final))},
                 "caption_candidates": None}
    problems = issues(structure, {"prompt": text, "story": st, "style_suffix": tl})
    if problems:
        raise es.StructureError(f"{MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{DOMAIN}|none|{MARINA.lower()}|{ma.MARINA_SPOT.lower()}##{beats}|{SKELETON_CAMERA}"
    return {"domain": DOMAIN, "event": MARINA, "ship": None, "spot": ma.MARINA_SPOT, "story": st, "plain_story": plain,
            "style_suffix": tl, "prompt": text, "combo_key": combo, "trace": trace, "structure": structure,
            "axes_json": axes_json}
