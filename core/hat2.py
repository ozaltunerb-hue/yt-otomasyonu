"""HAT 2 (16 Ara 2026, Bahadır, birleşik talimat Aşama 9): test modları. Hikâye koddan birebir, GPT yok, eksen yok.

İlk mod: 🧊 DOLU · YEŞİL SUPERCELL. Hikâye ve kamera cümlesi talimattan AYNEN. Kamera kuralının (yüksek ve sabit)
tek istisnası bu modun kamerasıdır: göğüs hizası, park etmiş arabanın açık arka kapısı (talimatta açıkça izinli).
Stil ekinin geri kalanı Hat 1 ile aynı: gerçek zaman, gündelik kıyafetli siviller, ham doğal ışık, okunur yazı yok,
simge yapı dokunulmaz. Kie yine ✋ Onay'a bağlı.

16 Ara (5) v2: açılışta huni zaten yerde; kamera menüsü K1-K3, coğrafya menüsü G1-G4, orta M1-M3, final F1-F2,
M/F son 2 tekrar etmez, re-roll kamerayı korur. Ayrıntı dosyanın sonundaki "v2" bölümünde; v1 kalıbı MODES_V1.
"""
from __future__ import annotations

import re

import core.event_structure as es

SURUM = "hat2-v1 (16 Ara)"
MENU_LABEL = "🆕 Hat 2"
DOMAIN = "hat2_disasters"
MAX_WORDS = 230
MAX_CHARS = 1400

DOLU_STORY = (
    "In the very first frame giant hailstones are already hammering a riverfront street in St. Louis under a deep "
    "green-tinted supercell sky, the Gateway Arch standing close and large right behind the street. Hailstones the size "
    "of golf balls bounce off the asphalt and pile up white in the bed of a dark red pickup truck parked at the curb "
    "right in front of the camera. Six people sprint across the street into a gas station. The pickup's rear window "
    "shatters, then the windshields of the parked cars along the street burst one after another and the gas station's "
    "front windows smash. In the final seconds a dark funnel drops from the base of the green cloud beyond the last "
    "buildings and touches down.")
DOLU_CAMERA = (
    "Filmed from the open rear door of a car parked right behind the pickup, at chest height, steady; the camera never "
    "pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face close to the camera.")
# Hat 1 stil ekinin geri kalanı (gerçek zaman, siviller, ham ışık, yazı yok, simge dokunulmaz)
HAT1_STIL = (
    "All people are ordinary civilians in everyday clothes, never hi-vis PPE on civilians; no white hazmat suits. "
    "Raw natural light matching the weather, never glossy or CGI. "
    "Real time, never slow motion, people run at full speed. "
    "No readable signs, text or flags. The Gateway Arch stays standing and untouched.")

# 16 Ara 2026 (2) (Bahadır, 🆕 modları düzeltmesi): (6) açılış İLK KAREDE büyük ve yakın bir şeye çarpar ("hammering a
# riverfront street" temas fiili değildi -> "smashing into the parked cars"); açılıştaki "the Gateway Arch standing close
# and large right behind the street" simge satırına taşındı (tekrar). (1) Simge satırı yakın kalıp
# (kamera_simge.LANDMARK_LINE_YAKIN). Hikâyenin geri kalanı ve kamera cümlesi birebir aynı. Eski hâller *_16ARA altında.
DOLU_STORY_16ARA = DOLU_STORY
HAT1_STIL_16ARA = HAT1_STIL
DOLU_STORY = DOLU_STORY_16ARA.replace(
    "In the very first frame giant hailstones are already hammering a riverfront street in St. Louis under a deep "
    "green-tinted supercell sky, the Gateway Arch standing close and large right behind the street.",
    "In the very first frame giant hailstones are already smashing into the parked cars of a riverfront street in St. "
    "Louis under a deep green-tinted supercell sky.")
assert DOLU_STORY != DOLU_STORY_16ARA


def _stil(landmark: str) -> str:
    import core.kamera_simge as ks
    return HAT1_STIL_16ARA.replace(f"The {landmark} stays standing and untouched.",
                                   ks.landmark_line(landmark, mod_key="hat2:dolu_supercell"))


HAT1_STIL = _stil("Gateway Arch")

# 16 Ara 2026 (3) (Bahadır, test turu düzeltmeleri, madde 2): Seedance Gateway Arch'ı çizmiyor (köprü testinde yerine
# dikilitaş çizdi) -> St. Louis bütün modlarda pasif; dolu supercell coğrafyası Dallas. Hikâyede yalnız "riverfront
# street in St. Louis" -> "downtown street in Dallas"; yeşil gökyüzü, pikap, dolu, camlar, final huni ve kamera aynen.
# Coğrafya cümlesi talimattan birebir; Reunion Tower'ı tarif eder. Sınır (230) için yalnız tekrar birleşti: yakın simge
# satırı ("The {landmark} stands close and large right behind the action, clearly recognizable, standing and
# untouched.") coğrafya cümlesiyle aynı şeyi söylüyor; "clearly recognizable ... untouched" kısıtı coğrafya cümlesinin
# sonuna geldi (ikinci "standing" çıktı). Eski hâller *_16ARA2 altında.
DALLAS_GEO = ("a downtown Dallas street, Reunion Tower — a tall concrete tower topped by a lattice ball — standing close "
              "and large right behind the street")
DOLU_STORY_16ARA2 = DOLU_STORY
HAT1_STIL_16ARA2 = HAT1_STIL
DOLU_STORY = DOLU_STORY_16ARA2.replace("riverfront street in St. Louis", "downtown street in Dallas")
assert DOLU_STORY != DOLU_STORY_16ARA2
HAT1_STIL = HAT1_STIL_16ARA.replace("The Gateway Arch stays standing and untouched.",
                                    f"Setting: {DALLAS_GEO}, clearly recognizable and untouched.")
assert HAT1_STIL != HAT1_STIL_16ARA


# ── v1 (16 Ara (3)-(4)): tek kamera, tek coğrafya (Dallas), sabit hikâye. Kayıt için durur (menüde yok). ──────────────
MODES_V1 = {
    "dolu_supercell": {
        "code": "h2d", "button": "🧊 DOLU · YEŞİL SUPERCELL", "event": "Giant hail under a green supercell in Dallas",
        "event_eski_16ara3": "Giant hail under a green supercell in St. Louis",
        "notion_event": "Dolu · yeşil supercell (Hat 2)", "spot": "open rear door of a car behind the pickup",
        "tag": "H2D", "story": DOLU_STORY, "camera": DOLU_CAMERA, "style": HAT1_STIL,
        "geo": "Dallas", "landmark": "Reunion Tower", "setting": DALLAS_GEO,
        "geo_eski_16ara3": ("St. Louis", "Gateway Arch"),
    },
}
SURUM_V1 = SURUM

# ── v2 (16 Ara 2026 (5), Bahadır: açılış güçlendirme + çeşitlendirme) ─────────────────────────────────────────────
# İlk test (Dallas, arka kapı) 7/10: ilk 3 sn sakin, huni ancak 11. sn'de iniyordu. Hedef: ilk karede dolu camları
# kırarken huni de yerde yıkıma başlamış olsun. Kamera menüsü K1-K3 (K1 arka kapı test edildi, aynen), coğrafya menüsü
# G1-G4 (simge yakın ve büyük, dokunulmaz), orta M1-M3, final F1-F2. Sınır 230 / 1400 aynen; talimattaki metinler
# sığmadığı için Bahadır'ın kısa hâlleri (açılış, stil eki, Willis Tower tarifi; kamera ortak cümlesinden "no person
# or face close to the camera" ve finalden "In the final seconds" çıktı; orta/final kısaldı). 72 birleşimin hepsi sığar.
SURUM = "hat2-v2 (16 Ara 5)"
GEO_BLOCK = 2   # 🎲 Rastgele'de son 2 coğrafya elenir (menü seçimi elenmez)
MF_BLOCK = 2    # son 2 üretimin M'si ve F'si tekrar gelmez (aday kalmazsa kademeli: son 1)
CANCELLED = "❌ İptal"

OPENING = ("In the very first frame giant hailstones are already smashing the windshields of parked cars right in front "
           "of the camera under a deep green supercell sky, while a dark tornado already on the ground beyond the "
           "street tears roofs apart.")
HAIL = "Hailstones the size of golf balls bounce off a dark red pickup truck at the curb."   # dolu boyutu aynen
PEOPLE = "Six people sprint at full speed past the camera across the street toward {shelter}."
TORNADO_BG = "; behind, the tornado keeps tearing roofs apart on the ground."   # her ortada: huni yerde, yıkıyor
MIDS = {
    "M1": "The pickup's rear window shatters, then windshields along the street burst one by one" + TORNADO_BG,
    "M2": "Hail smashes a nearby bus stop's glass roof, scattering shards across the sidewalk" + TORNADO_BG,
    "M3": "The nearest car's sunroof caves in under the hail and its side windows burst" + TORNADO_BG,
}
MID_LABELS = {"M1": "pikap arka camı + sıra sıra ön camlar (test edildi)", "M2": "otobüs durağının cam tavanı",
              "M3": "en yakın arabanın sunroof'u + yan camlar"}
FINALS = {
    "F1": "Then the tornado reaches the buildings at the street's end, ripping off roofs and hurling debris and dust skyward.",
    "F2": "Then the tornado crosses the street's far end, lifting a parked car into the air and flinging it away.",
}
FINAL_LABELS = {"F1": "huni sokağın sonundaki binaların çatılarını söker (test edildi, güçlendirildi)",
                "F2": "huni sokağın ucunda park etmiş arabayı kaldırıp savurur"}
BAN = "No explosions, fire or mushroom clouds; the tornado never reaches the camera or {ref}."
CAMERA_FIX = "the camera never pans, turns or follows; one continuous shot, no zoom, no cuts."
CAMERAS = {
    "K1": "Filmed from the open rear door of a car parked right behind the pickup, at chest height, steady; " + CAMERA_FIX,
    "K2": ("Filmed from under the awning of a shop doorway on the sidewalk, at chest height, steady, looking along the "
           "street; " + CAMERA_FIX),
    "K3": ("Filmed from the driver's seat of a parked car through its windshield, at chest height, steady; hailstones "
           "hit the windshield in front of the lens; " + CAMERA_FIX),
}
CAMERA_LABELS = {"K1": "Arka kapı (göğüs hizası)", "K2": "Dükkân saçağı", "K3": "Araba içi"}
STYLE = ("Ordinary civilians in everyday clothes. Real time, never slow motion, people run at full speed. Raw natural "
         "light, never glossy or CGI. No readable signs, text or flags.")
SETTING = ("Setting: {street}, {landmark}, {desc}, close and large right behind the street, clearly recognizable and "
           "untouched.")
GEOS = {
    "G1": {"name": "Dallas", "button": "🇺🇸 Dallas · Reunion Tower", "street": "a downtown Dallas street",
           "landmark": "Reunion Tower", "desc": "a tall concrete tower topped by a lattice ball",
           "shelter": "a gas station", "ref": "Reunion Tower"},
    "G2": {"name": "Chicago", "button": "🇺🇸 Chicago · Willis Tower", "street": "a downtown Chicago street",
           "landmark": "Willis Tower", "desc": "a very tall black stepped skyscraper with two antennas",
           "shelter": "a building lobby", "ref": "Willis Tower"},
    "G3": {"name": "Washington DC", "button": "🇺🇸 Washington DC · Anıt", "street": "a Washington DC street",
           "landmark": "Washington Monument", "desc": "a tall white stone obelisk", "shelter": "a building lobby",
           "ref": "the Washington Monument"},
    "G4": {"name": "Rio de Janeiro", "button": "🇧🇷 Rio · Kurtarıcı İsa", "street": "a Rio de Janeiro street",
           "landmark": "Christ the Redeemer", "desc": "the giant white statue with open arms on the mountain peak",
           "shelter": "a shop", "ref": "Christ the Redeemer"},
}
# İlk cümlede olmaması gereken yavaş kurulum fiilleri (talimat madde 7; acilis_kapisi.OPENING_BAD_RX + "drops")
BUILDUP_RX = re.compile(r"(?<![\w-])(?:rises?|builds?|approach(?:es)?|forms?|begins?|starts?|gathers?|slowly|drops?)"
                        r"(?![\w-])", re.IGNORECASE)

MODES = {
    "dolu_supercell": {
        "code": "h2d", "button": "🧊 DOLU · YEŞİL SUPERCELL", "event": "Giant hail and a tornado under a green supercell",
        "event_eski_16ara3": "Giant hail under a green supercell in St. Louis",
        "event_eski_16ara5": "Giant hail under a green supercell in Dallas",
        "notion_event": "Dolu · yeşil supercell (Hat 2)", "spot": "chest-height street camera under a green supercell",
        "tag": "H2D",
        "check": ("⚠️ Test: ilk karede dolu ön camları kırıyor mu ve huni sokağın ötesinde YERDE çatıları söküyor mu, "
                  "altı kişi kameranın önünden koşuyor mu, simge büyük ve sağlam mı, huni simgeye ve kameraya "
                  "ulaşmıyor mu?"),
    },
}
MODES_PASIF: dict[str, str] = {}
PARIS_MOD = "paris_birhakeim"   # core.kopru_paris.MOD
_MEMORY: dict[str, list] = {k: [] for k in MODES}
_LAST_ONAY: dict[str, dict] = {}


def by_code(code: str) -> str | None:
    for k, m in MODES.items():
        if m["code"] == code and k not in MODES_PASIF:
            return k
    return None


def mode_of(value: str | None) -> str | None:
    if value == PARIS_MOD:   # 27 Ara: 🗼 Paris · Bir-Hakeim (core/kopru_paris.py); köprü menüsünde, active_modes()'ta yok
        return value
    if value in MODES and value not in MODES_PASIF:
        return value
    return by_code(value or "")


def active_modes() -> list[str]:
    return [k for k in MODES if k not in MODES_PASIF]


def cameras(mod: str) -> list[str]:
    return list(CAMERAS)   # menü sırası; K1 (test edildi) ilk seçenek


def setting(geo: str) -> str:
    g = GEOS[geo]
    if g.get("setting"):   # 17 Ara: coğrafyaya özel birebir cümle (Rio istisnası)
        return g["setting"]
    return SETTING.format(street=g["street"], landmark=g["landmark"], desc=g["desc"])


def story(mod: str, mid: str, final: str, geo: str) -> str:
    g = GEOS[geo]
    return " ".join([OPENING, HAIL, PEOPLE.format(shelter=g["shelter"]), MIDS[mid], FINALS[final],
                     BAN.format(ref=g["ref"])])


def tail(mod: str, camera: str, geo: str) -> str:
    return f"{CAMERAS[camera]} {STYLE} {setting(geo)}"


def prompt(mod: str, camera: str, mid: str, final: str, geo: str) -> str:
    return f"{story(mod, mid, final, geo)} {tail(mod, camera, geo)}"


def skeleton_key(camera: str, mid: str, final: str) -> str:
    return f"{camera}|{mid}|{final}"


def fits(text: str) -> bool:
    return len(text.split()) <= MAX_WORDS and len(text) <= MAX_CHARS


def combos(mod: str = "dolu_supercell"):
    for g in GEOS:
        for k in CAMERAS:
            for a in MIDS:
                for b in FINALS:
                    yield g, k, a, b, prompt(mod, k, a, b, g)


def history(records: list | None, mod: str) -> list[dict] | None:
    """Notion "Eksenler" ham kayıtlarından bu modun v2 eksenleri (❌ İptal sayılmaz); okunamadıysa None."""
    import core.hit_prompts as hp
    if records is None:
        return None
    live = [r for r in records if ((r or {}).get("status") or "") != CANCELLED]
    return hp.div_history(live, MODES[mod]["event"], mod, SURUM)


def pick(mod: str, hist: list[dict], rng=None, geo: str | None = None, camera: str | None = None) -> dict:
    """Kamera: menü seçimi korunur (re-roll dahil); 🎲'de son 2 üretimin + re-roll'un kamerası elenir. Coğrafya:
    menü seçimi ya da 🎲'de son 2 elenir. M ve F: son 2 üretimde kullanılanlar gelmez (kademeli). Re-roll: önceki
    Onay geçmişe girmediyse (iptal) onun coğrafyası, M'si ve F'si de görülmüş sayılır."""
    import random
    import core.hit_prompts as hp
    import core.kamera_simge as ks
    r = rng or random
    live = hp.div_live(hist)
    sks = [h.get("iskelet") for h in live if h.get("iskelet")]
    geos_seen = [h.get("cografya") for h in live if h.get("cografya")]
    prev = _LAST_ONAY.get(mod)
    reroll = bool(prev) and (not sks or sks[-1] != prev["iskelet"])
    if reroll:
        sks, geos_seen = sks + [prev["iskelet"]], geos_seen + [prev["geo"]]
    if camera is None:
        cam_seen = [{"kamera": s.split("|")[0]} for s in sks]
        camera = r.choice(ks.camera_pool(cameras(mod), cam_seen, None, set(), mod_key=f"hat2:{mod}"))
    if geo is None:
        geo = hp._div_pick(list(GEOS), geos_seen, GEO_BLOCK, r)
    mid = hp._div_pick(list(MIDS), [s.split("|")[1] for s in sks], MF_BLOCK, r)
    final = hp._div_pick(list(FINALS), [s.split("|")[2] for s in sks], MF_BLOCK, r)
    return {"camera": camera, "mid": mid, "final": final, "geo": geo, "iskelet": skeleton_key(camera, mid, final),
            "reroll": reroll}


def last_camera(mod: str, records: list | None = None) -> str | None:
    hist = history(records, mod)
    if hist is None:
        hist = _MEMORY[mod]
    cams = [h["iskelet"].split("|")[0] for h in hist if h.get("iskelet")]
    return cams[-1] if cams else None


def lines(tb: dict) -> str:
    m = MODES[tb["mod"]]
    g = GEOS[tb["geo"]]
    text = tb["prompt"]
    out = [
        f"Mod: {m['button']} · kod hikâye ({MENU_LABEL}, test)",
        f"Sürüm: {tb.get('surum') or SURUM}",
        f"Kamera: {tb['camera']} {CAMERA_LABELS[tb['camera']]}"
        + (" (menüden, re-roll'da korunur)" if tb.get("camera_menu") else " (🎲 rastgele)")
        + f" «{CAMERAS[tb['camera']]}» (Hat 2 istisnası: göğüs hizası, sabit)",
        f"Açılış (0-4s): {ACILIS_ONAY}",
        f"Orta (4-9s): {tb['mid']} {MID_LABELS[tb['mid']]} «{MIDS[tb['mid']]}»",
        f"Final (9-15s): {tb['final']} {FINAL_LABELS[tb['final']]} «{FINALS[tb['final']]}»",
        f"Coğrafya: {tb['geo']} {g['name']}" + (" (menüden)" if tb.get("geo_menu") else " (🎲 rastgele)")
        + f" · simge yapı: {g['landmark']} (yakın ve büyük, dokunulmaz)",
        f"İskelet: {tb['iskelet']} (son {MF_BLOCK} üretimin M'si ve F'si tekrar gelmez; coğrafya son {GEO_BLOCK} "
        f"(yalnız rastgele)" + (", re-roll: önceki Onay elendi" if tb.get("reroll") else "") + ")",
        f"Kelime: {len(text.split())} (en fazla {MAX_WORDS}) · karakter: {len(text)} (en fazla {MAX_CHARS})",
        m["check"],
    ]
    return "\n".join(x for x in out if x)


def issues(structure: dict, info: dict) -> list[str]:
    """Kie'den hemen önce: metin koddan kurulanla birebir aynı mı + limitler + kamera hareket yasağı + açılış kapısı."""
    tb = structure.get("hat2") or {}
    mod = tb.get("mod")
    if mod == PARIS_MOD:
        import core.kopru_paris as kp
        return kp.issues(structure, info)
    if mod not in MODES or mod in MODES_PASIF:
        return [f"Hat 2 modu geçersiz ({mod})"]
    if (tb.get("surum") or SURUM) != SURUM:
        return [f"Hat 2 sürümü yok ({tb.get('surum')})"]
    try:
        want = prompt(mod, tb["camera"], tb["mid"], tb["final"], tb["geo"])
        want_story = story(mod, tb["mid"], tb["final"], tb["geo"])
        want_tail = tail(mod, tb["camera"], tb["geo"])
    except (KeyError, TypeError) as e:
        return [f"Hat 2 eksenleri geçersiz ({e})"]
    out = []
    if tb.get("iskelet") != skeleton_key(tb["camera"], tb["mid"], tb["final"]):
        out.append("iskelet anahtarı eksenlerle aynı değil")
    if info.get("prompt") != want:
        out.append("prompt kalıpla birebir aynı değil")
    if info.get("story") != want_story:
        out.append("hikâye kalıpla birebir aynı değil")
    if info.get("style_suffix") != want_tail:
        out.append("stil eki kalıp değil")
    text = info.get("prompt") or ""
    if not fits(text):
        out.append(f"limit aşıldı ({len(text.split())} kelime / {len(text)} karakter)")
    if "never pans, turns or follows" not in text:
        out.append("kamera sabitlik cümlesi eksik")
    import core.acilis_kapisi as ak
    first = ak.opening_of(want_story)
    out += [f"açılış kapısı: {x}" for x in ak.opening_issues(first)]
    out += [f"açılış kapısı: {x}" for x in ak.contact_issues(first)]
    out += [f"açılış kapısı: build-up fiili {x.group(0)}" for x in BUILDUP_RX.finditer(first)]
    for need in OPENING_NEEDS:
        if need not in first:
            out.append(f"açılışta «{need}» yok")
    out += metin_issues(text, tb["geo"])   # 2 Oca 2027: sürekli hortum hasarı + sürekli dolu + tek simge
    import core.dolu_sahne as ds   # 17 Ara toplu (madde 1): Onay'dan önce dolu sahne kapısı
    out += ds.issues(text, f"hat2:{mod}")
    return out


def build_scene(mod: str, records: list | None = None, rng=None, history_source: str = "bellek",
                geo: str | None = None, camera: str | None = None) -> dict:
    """Sahne (GPT yok). records = Notion "Eksenler" ham kayıtları (None = okunamadı: süreç hafızası).
    geo / camera: menüden seçilen G / K (None = 🎲 Rastgele)."""
    import core.axes_history as ah
    import core.hit_prompts as hp
    import core.kamera_simge as ks
    from core.skeleton_pipeline import SKELETON_CAMERA
    mod = mode_of(mod)
    if mod is None:
        raise es.StructureError("Hat 2 modu yok veya pasif")
    if mod == PARIS_MOD:   # tek hikâye: geçmiş, coğrafya ve kamera kullanılmaz
        import core.kopru_paris as kp
        return kp.build_scene()
    m = MODES[mod]
    if geo is not None and geo not in GEOS:
        raise es.StructureError(f"{m['button']}: coğrafya yok ({geo})")
    if camera is not None and camera not in CAMERAS:
        raise es.StructureError(f"{m['button']}: kamera yok ({camera})")
    event = m["event"]
    hist = history(records, mod)
    if hist is None:
        hist, history_source = list(_MEMORY[mod]), "bellek"
    geo_menu, camera_menu = geo is not None, camera is not None
    ax = pick(mod, hist, rng, geo, camera)
    camera, mid, final, geo, sk = ax["camera"], ax["mid"], ax["final"], ax["geo"], ax["iskelet"]
    hp.div_remember(_MEMORY[mod], {"iskelet": sk, "cografya": geo})
    _LAST_ONAY[mod] = {"iskelet": sk, "geo": geo}
    ks.remember_onay(f"hat2:{mod}", camera)   # re-roll'da 🎲 bu kamerayı eler
    g = GEOS[geo]
    st_text = story(mod, mid, final, geo)
    tl = tail(mod, camera, geo)
    text = prompt(mod, camera, mid, final, geo)
    label = f"{m['button']} · Hat 2"
    base_trace = {"pipeline": "creative", "structured": True, "domain": DOMAIN, "event": event, "ship": "None",
                  "camera": SKELETON_CAMERA, "view": None, "view_source": None, "place": g["street"],
                  "outcome": "-", "recent_count": 0}
    repeat = (f"M/F son {MF_BLOCK} · coğrafya son {GEO_BLOCK}" + (" (menü seçimi, elenmedi)" if geo_menu else "")
              + f" · kamera {'menüden (korunur)' if camera_menu else 'son 2 + re-roll elenir'} "
              f"(geçmiş: {history_source}, iptaller sayılmaz)" + (" · re-roll: önceki Onay elendi" if ax["reroll"]
                                                                   else ""))
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=label,
        camera=f"{camera} {CAMERA_LABELS[camera]}, göğüs hizası, sabit (Hat 2 istisnası)",
        opening=OPENING, mid=(mid, MIDS[mid]), final=(final, FINALS[final]), plain=st_text,
        spot=CAMERA_LABELS[camera], weather="yeşil supercell",
        axes={"sürüm": SURUM, "kamera": camera, "orta": mid, "final": final,
              "coğrafya": f"{geo} {g['name']}" + (" (menü)" if geo_menu else ""), "kamera modu": "sabit"},
        repeat=repeat)
    trace = {**trace, "mode": mod, "surum": SURUM, "cografya": geo, "axes_source": history_source,
             "no_vehicle_axis": True, "no_people_axis": True}
    tb = {"mod": mod, "event": event, "surum": SURUM, "camera": camera, "camera_menu": camera_menu, "mid": mid,
          "final": final, "geo": geo, "geo_menu": geo_menu, "iskelet": sk, "reroll": ax["reroll"], "story": st_text,
          "suffix": tl, "prompt": text, "axes_line": axes_line}
    tb["lines"] = lines(tb)
    axes = {"spot": None, "view": None, "light": None, "vehicle": None, "people": None, "beats": f"{m['tag']}:{sk}",
            "mod": mod, "surum": SURUM, "kategori": m["notion_event"], "kamera": camera, "orta": mid, "final": final,
            "cografya": geo, "cografya_menu": geo_menu, "iskelet": sk, "simge": g["landmark"]}
    axes_json = ah.axes_json(event, axes, {"cografya": []})
    structure = {"hat2": tb, "axes_json": axes_json, "axes_line": None,
                 "environment": f"Coğrafya: {geo} {g['name']} · kamera = {camera} {CAMERA_LABELS[camera]} ({label})",
                 "story_source": f"Hikâye: kod (birebir) · {label}", "story_source_kind": "code",
                 "caption_info": {"opening": OPENING, "people": None, "kadraj": None},
                 "caption_candidates": None}
    problems = issues(structure, {"prompt": text, "story": st_text, "style_suffix": tl})
    if problems:
        raise es.StructureError(f"{m['button']} son denetimden geçmedi: " + "; ".join(problems))
    combo = f"{DOMAIN}|none|{event.lower()}|{m['spot']}##{m['tag']}:{geo}:{sk}|{SKELETON_CAMERA}"
    return {"domain": DOMAIN, "event": event, "ship": None, "spot": m["spot"], "story": st_text, "plain_story": st_text,
            "style_suffix": tl, "prompt": text, "combo_key": combo, "trace": trace, "structure": structure,
            "axes_json": axes_json, "notion_event": m["notion_event"]}


# ── 17 Ara 2026 (Bahadır, madde 3): 17 Ara Rio testi (heykel yerde, huni yerine duman, cam ilk karede zaten kırık).
# (a) Açılış talimattan BİREBİR: ilk karede kameranın hemen önündeki arabanın ön camı dev dolu altında KIRILIR, yeşil
#     buluttan sokağın ötesinde yere uzanan koyu, dönen huni çatıları söker.
# (b) Huninin geçtiği her cümlede "tornado" yerine "the funnel" (orta arka planı, finaller, yasak cümlesi). Stil ekine:
#     "The tornado is a clearly visible rotating funnel, never a smoke cloud."
# (c) Rio simge cümlesi istisna kalıbıyla ("standing on the mountain peak high above the city, large and clearly
#     recognizable, untouched"); "close and large right behind the street" denince Seedance heykeli yere indiriyordu.
# Eski hâller *_16ARA5 altında. Sürüm anahtarı aynı (eksen geçmişi kesintisiz), metin sürümü METIN_SURUM.
METIN_SURUM = "v3 (17 Ara)"
OPENING_16ARA5, MIDS_16ARA5, FINALS_16ARA5, BAN_16ARA5, STYLE_16ARA5 = OPENING, dict(MIDS), dict(FINALS), BAN, STYLE
OPENING = ("In the very first frame the windshield of the car right in front of the camera shatters under giant "
           "hailstones beneath a deep green supercell sky, while a dark rotating funnel reaches down from the green "
           "cloud to the ground beyond the street, tearing roofs apart.")
OPENING_NEEDS = ("windshield of the car right in front of the camera shatters", "rotating funnel")
FUNNEL_LINE = "The tornado is a clearly visible rotating funnel, never a smoke cloud."
TORNADO_BG_16ARA5 = TORNADO_BG
# Sınır (230/1400, hiçbir birleşim çıkarılmaz): talimattaki açılış (+13 kelime) ve huni satırı (+11) birebir; yer
# açmak için YALNIZ orta/final kısaldı ve tekrarlar birleşti (kısıt kalkmadı): arka plan cümlesinden "on the ground"
# (açılış huniyi yere indiriyor), M1 "along the street", M2 "nearby", F1 "ripping off roofs and hurling debris and dust" -> "hurling their roofs skyward" (toz duman görüntüsünü besliyordu),
# M3 "under the hail", F2 "lifting ... and", insan cümlesinden "at full speed" (stil ekinde "people run at full speed" aynen), Rio cümlesinden heykel tarifi.
TORNADO_BG = "; behind, the funnel keeps tearing roofs apart."
MIDS = {k: v.replace(TORNADO_BG_16ARA5, TORNADO_BG) for k, v in MIDS_16ARA5.items()}
MIDS["M1"] = MIDS["M1"].replace("then windshields along the street burst", "then windshields burst")
MIDS["M2"] = MIDS["M2"].replace("Hail smashes a nearby bus stop's", "Hail smashes a bus stop's")
FINALS = {k: v.replace("Then the tornado ", "Then the funnel ") for k, v in FINALS_16ARA5.items()}
FINALS["F1"] = FINALS["F1"].replace("reaches the buildings at the street's end, ripping off roofs and hurling debris and "
                                    "dust skyward", "reaches the buildings at the street's end, hurling their roofs skyward")
# K3 (araç içi, en uzun kamera) ile G1/G2'de hâlâ 231-236: M3 "under the hail" (açılış dolu altında), F2 "lifting ...
# and" (tek fiil: savurur)
MIDS["M3"] = MIDS["M3"].replace("caves in under the hail and", "caves in and")
FINALS["F2"] = FINALS["F2"].replace("lifting a parked car into the air and flinging it away",
                                    "flinging a parked car into the air")
assert MIDS["M3"] != MIDS_16ARA5["M3"] and FINALS["F2"] != FINALS_16ARA5["F2"].replace("tornado", "funnel")
assert MIDS["M1"] != MIDS_16ARA5["M1"] and MIDS["M2"] != MIDS_16ARA5["M2"] and "dust" not in FINALS["F1"] and FINALS["F1"].endswith("roofs skyward.")
PEOPLE_16ARA5 = PEOPLE
PEOPLE = PEOPLE_16ARA5.replace(" at full speed", "")
assert PEOPLE != PEOPLE_16ARA5
BAN = BAN_16ARA5.replace("the tornado never reaches", "the funnel never reaches")
STYLE = f"{STYLE_16ARA5} {FUNNEL_LINE}"
assert all(TORNADO_BG in v for v in MIDS.values()) and all("the funnel" in v for v in FINALS.values())
assert BAN != BAN_16ARA5
RIO_SETTING = ("Setting: a Rio de Janeiro street, Christ the Redeemer standing on the mountain peak high above the "
               "city, large and clearly recognizable, untouched.")
GEOS["G4"]["setting_eski_16ara5"] = SETTING.format(street=GEOS["G4"]["street"], landmark=GEOS["G4"]["landmark"],
                                                   desc=GEOS["G4"]["desc"])
GEOS["G4"]["setting"] = RIO_SETTING
MODES["dolu_supercell"]["check_eski_16ara5"] = MODES["dolu_supercell"]["check"]
MODES["dolu_supercell"]["check"] = (
    "⚠️ Test: ilk karede kameranın önündeki arabanın ön camı dolu altında kırılıyor mu (önceden kırık değil), sokağın "
    "ötesinde yeşil buluttan yere uzanan DÖNEN huni çatıları söküyor mu (duman bulutu değil), altı kişi koşuyor mu, simge "
    "büyük ve sağlam mı (Rio'da heykel dağın tepesinde), huni simgeye ve kameraya ulaşmıyor mu?")

# Yükleme anında: 72 birleşimin hepsi sınır içinde (talimat: hiçbir birleşim seçimden çıkarılmaz)
assert all(fits(p) for *_, p in combos()), "Hat 2 dolu: sığmayan birleşim var"

# ── 17 Ara 2026 TOPLU DÜZELTME (Bahadır, madde 5): yüksek gelirli kitle coğrafyası. Calgary, Kanada'nın gerçek dolu
# koridoru ("hail alley"); Alberta'da süper hücre hortumu da görülür (1987 Edmonton). Simge Calgary Tower.
GEOS["G5"] = {"name": "Calgary", "button": "🇨🇦 Calgary · Calgary Tower", "street": "a downtown Calgary street",
              "landmark": "Calgary Tower", "desc": "a tall tower with a red observation deck",
              "shelter": "a building lobby", "ref": "the Calgary Tower"}
assert all(fits(p) for *_, p in combos()), "Hat 2 dolu: Calgary ile sığmayan birleşim var"


# 22 Ara 2026 (madde 3, Bahadır onayı): K3 "park etmiş arabanın sürücü koltuğundan ön camdan" G4 (park etmiş araba ön
# cam) ile aynı açı; G4 gibi pasif. Metni CAMERAS_PASIF'te durur (eski kayıtlar okunabilsin), menüde ve seçimde yok.
CAMERAS_PASIF = {"K3": {"text": CAMERAS.pop("K3"),
                        "neden": "22 Ara (madde 3): park etmiş araba ön cam açısı (G4 ile aynı), bütün modlarda pasif"}}

# 22 Ara 2026 MADDE 13.4: stil ekinin sonunda aksiyon cümlesi (core.acilis_kapisi.AKSIYON_134)
_tail_134_eski = tail


def tail(mod: str, camera: str, geo: str) -> str:
    import core.acilis_kapisi as ak
    return ak.aksiyon_ekle(f"hat2:{mod}", _tail_134_eski(mod, camera, geo))


# 22 Ara 2026 MADDE 13.3: üç ortanın sonundaki "behind, the funnel keeps tearing roofs apart" açılıştaki "tearing roofs
# apart"ı tekrar ediyor (tekrar eden ifade). Eski ortalar MIDS_ESKI_22ARA'da (pasif); tekrar eden kısım yerine yeni bir
# yıkım anı ("behind, the funnel topples a row of power poles"). Ortaların ön planı (cam, otobüs durağı, tavan) aynen.
TORNADO_BG_ESKI_22ARA = "behind, the funnel keeps tearing roofs apart."
TORNADO_BG_22ARA = "behind, the funnel topples a row of power poles."
MIDS_ESKI_22ARA = dict(MIDS)
for _k in MIDS:
    assert MIDS[_k].count(TORNADO_BG_ESKI_22ARA) == 1, _k
MIDS = {k: v.replace(TORNADO_BG_ESKI_22ARA, TORNADO_BG_22ARA) for k, v in MIDS.items()}


# ── 2 Oca 2027 (6) (Bahadır, kararlar birebir): ilk saniye + tek simge + sürekli hortum hasarı + sürekli dolu ──────────
# 19 Ara Dallas paylaşımı (v1, geçme %23,4): dolu ve buz dolu kasa ilk karede işe yaradı, 2-5. saniyeler durgundu.
# - Açılış: dolu zaten kamyonete ve arabalara çarpıyor, kameranın hemen önünde ve büyük; huni zaten yerde. Altı kişi zaten
#   kameraya koşuyor (sığınak ifadeleri çıktı; GEOS'taki "shelter" yalnız eski metin içindir).
# - Ortaların arka planı: huni araba ve ağaç savurur. Stil eki: dolu baştan sona cam kırar.
# - Simge yalnız Setting'de (yasak cümlesinden çıktı; "ref" yalnız eski metin içindir).
# Finaller, kameralar, Setting ve stil ekinin kalanı aynı. Eski hâller *_ESKI_2OCA altında. SURUM aynı (geçmiş kesintisiz).
METIN_SURUM = "v4 (2 Oca 2027)"
OPENING_ESKI_2OCA, HAIL_ESKI_2OCA, PEOPLE_ESKI_2OCA = OPENING, HAIL, PEOPLE
MIDS_ESKI_2OCA, BAN_ESKI_2OCA, STYLE_ESKI_2OCA = dict(MIDS), BAN, STYLE
OPENING = ("Giant hailstones are already smashing into a dark red pickup truck and the parked cars right in front of the "
           "camera, big in frame, under a deep green supercell sky, while a huge dark rotating funnel already reaches from "
           "the green cloud to the ground just behind the buildings, tearing roofs apart.")
PEOPLE = "Six people already sprint toward the camera, nobody standing still."
HAIL = "Golf-ball hail piles up white in the pickup's bed."
OPENING_NEEDS = ("already smashing into a dark red pickup truck", "right in front of the camera, big in frame",
                 "rotating funnel already reaches from the green cloud to the ground")
TORNADO_BG_2OCA = "behind, the funnel flings cars and uprooted trees through the air"
MIDS = {k: v.replace(TORNADO_BG_22ARA, TORNADO_BG_2OCA + ".") for k, v in MIDS_ESKI_2OCA.items()}
assert all(v.count(TORNADO_BG_2OCA) == 1 for v in MIDS.values())
BAN = "No explosions, fire or mushroom clouds; the funnel never reaches the camera."
DOLU_SUREKLI = "Hail keeps shattering glass the whole time."
_GERCEK_ZAMAN = "Real time, never slow motion, people run at full speed."
assert STYLE_ESKI_2OCA.count(_GERCEK_ZAMAN) == 1
STYLE = STYLE_ESKI_2OCA.replace(_GERCEK_ZAMAN, f"{DOLU_SUREKLI} {_GERCEK_ZAMAN}")
ACILIS_ONAY = ("dolu zaten kamyonete ve arabalara çarpıyor, hortum ilk karede binaların arkasında yerde; altı kişi kameraya "
               "koşuyor, kasada buz; hortum ortada araba ve ağaç savuruyor, dolu sürekli")
MODES["dolu_supercell"]["check_eski_2oca"] = MODES["dolu_supercell"]["check"]
MODES["dolu_supercell"]["check"] = (
    "⚠️ Test: ilk karede dolu kameranın önündeki kamyonete ve arabalara çarpıyor mu, binaların arkasında buluttan yere uzanan "
    "DÖNEN huni çatıları söküyor mu (duman bulutu değil), altı kişi kameraya koşuyor mu, dolu ve hortum hasarı sona kadar "
    "sürüyor mu, simge tek, büyük ve sağlam mı (Rio'da heykel dağın tepesinde)?")


def story(mod: str, mid: str, final: str, geo: str) -> str:
    """Açılış + insan + dolu + orta + final + yasak; coğrafyaya göre değişen parça yok (simge yalnız Setting'de)."""
    return " ".join([OPENING, PEOPLE, HAIL, MIDS[mid], FINALS[final], BAN])


def metin_issues(text: str, geo: str) -> list[str]:
    """Kie öncesi son denetimin metin şartları: süren hasar cümleleri yerinde, simge tek yerde."""
    out = [f"«{need}» yok" for need in (PEOPLE, TORNADO_BG_2OCA, DOLU_SUREKLI) if need not in text]
    n = text.count(GEOS[geo]["landmark"])
    return out + ([f"simge {n} kez geçiyor (tek olmalı)"] if n != 1 else [])
