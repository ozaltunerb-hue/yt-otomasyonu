"""🌍 Yer yarılması v9 (9 Ara 2026, Aşama 5e, Bahadır).

v8 (core/hit_prompts.py) kamera, düzen, şehir, ışık, final, iskelet K|S|ORTA|F son 5, orta son 3, final son 2, sığma
koruması AYNEN. Değişen yalnız metin:
- Açılışın insan cümlesi: "a crowd" (sayısız) -> "eight people" (rakamla).
- O_SU (su borusu) ≤12 kelime: "A water main bursts and muddy water shoots high along the fissure."
- Aşama 4: paylaşılmış iskelet + şehir bir daha seçilmez.
v8 config "yer_yarilmasi_surum": "v8" ile bayt bayt aynı (fixture kilidi).
"""
from __future__ import annotations

import core.event_structure as es
import core.hit_prompts as hp

SURUM = "v9"
MODE_LABEL = "Yer yarılması · kod hikâye (v9: rakamlı insanlar, kısa su borusu)"
VERSION_LINE = "Sürüm: yer_yar v9 (v8 + 'eight people' ilk kareden, O_SU 12 kelime; iskelet ve eksenler v8 ile aynı)"
PEOPLE_NEW = "From the first frame eight people sprint away from its edges toward the camera."
O_SU = "A water main bursts and muddy water shoots high along the fissure."
O_SU_MAX_WORDS = 12
CONFIRM_DESC = hp.YER_YARILMASI_V8_CONFIRM_DESC.replace("ilk kareden bir kalabalık", "ilk kareden sekiz kişi")
_MEMORY: list = []


def opening(city: str, layout: str) -> str:
    base = hp.yer_yarilmasi_v8_opening(city, layout)
    assert base.count(hp._YY8_PEOPLE_NEW) == 1
    return base.replace(hp._YY8_PEOPLE_NEW, PEOPLE_NEW)


def mids(city: str) -> dict[str, str]:
    return {**hp.yer_yarilmasi_v8_mids(city), "O_SU": O_SU}


def story(city: str, camera: str, layout: str, mid: str, final: str) -> str:
    a, b, c = es.SLICE_LABELS
    ms = mids(city)
    if mid not in ms:
        raise es.StructureError(f"{MODE_LABEL}: {mid} {city} için yok")
    return f"{a}: {opening(city, layout)} {b}: {ms[mid]} {c}: {hp.yer_yarilmasi_v7_final(camera, final)}"


def prompt(city: str, camera: str, layout: str, mid: str, final: str, light: str) -> str:
    from core.creative_engine import join_story_and_style
    return join_story_and_style(story(city, camera, layout, mid, final), hp.yer_yarilmasi_v7_tail(camera, light))


def fits(*key) -> bool:
    p = prompt(*key)
    return len(p.split()) <= hp.YER_YARILMASI_MAX_WORDS and len(p) <= hp.YER_YARILMASI_MAX_CHARS


def fit_options(sk: str, city: str | None = None) -> list[tuple[str, str]]:
    k, s, m, f = sk.split("|")
    return [(c, li) for c in ([city] if city else hp._YY7["cities"]) if m in mids(c)
            for li in hp._YY7["lights"] if fits(c, k, s, m, f, li)]


def all_combos():
    for sk in hp.yer_yarilmasi_v8_skeletons():
        k, s, m, f = sk.split("|")
        for c in hp._YY7["cities"]:
            if m not in mids(c):
                continue
            for li in hp._YY7["lights"]:
                yield (c, k, s, m, f, li), prompt(c, k, s, m, f, li)


def combos():
    for key, p in all_combos():
        if len(p.split()) <= hp.YER_YARILMASI_MAX_WORDS and len(p) <= hp.YER_YARILMASI_MAX_CHARS:
            yield key, p


def history(records: list | None) -> list[dict] | None:
    """v8 + v9 kayıtları (aynı iskelet anahtarı), eskiden yeniye; okunamadıysa None."""
    if records is None:
        return None
    return [h for rec in records for sv in (hp.YER_YARILMASI_V8_SURUM, SURUM)
            for h in hp.div_history([rec], hp.YER_YARILMASI_EVENT, hp.YER_YARILMASI_MOD, sv)]


def choose(full: list[dict], geo: str | None, rng) -> tuple[str, str, str]:
    """v8 seçimi (final son 2, orta son 3, iskelet son 5, şehir son 2, ışık son 1) + Aşama 4 kalıcı eleme."""
    hist = hp.div_live(full)
    seen = {k: [h.get(k) for h in hist if h.get(k)] for k in ("iskelet", "cografya", "isik", "orta")}
    banned = hp.shared_pairs(full)
    past_finals = [x.split("|")[3] for x in seen["iskelet"]]
    fitting = [s for s in hp.yer_yarilmasi_v8_skeletons() if fit_options(s, geo)]
    if geo is not None:
        fitting = [s for s in fitting if (s, geo) not in banned] or fitting
    if not fitting:
        raise es.StructureError(f"{MODE_LABEL}: {geo} için 230 kelimeye sığan kombinasyon yok")
    sks = fitting
    for depth in (hp.YER_YARILMASI_V7_FINAL_BLOCK, 1):
        left = [s for s in sks if s.split("|")[3] not in past_finals[-depth:]]
        if left:
            sks = left
            break
    for depth in (hp.YER_YARILMASI_V8_MID_BLOCK, 2, 1):
        left = [s for s in sks if s.split("|")[2] not in seen["orta"][-depth:]]
        if left:
            sks = left
            break
    sk = hp._block_pick(sks, seen["iskelet"], hp.DIV_SKELETON_BLOCK, rng)
    opts = fit_options(sk, geo)
    cities = sorted({o[0] for o in opts})
    if geo is None and banned:
        cities = [c for c in cities if (sk, c) not in banned] or cities
    city = geo if geo is not None else hp._block_pick(cities, seen["cografya"], hp.DIV_GEO_BLOCK, rng)
    light = hp._block_pick(sorted({o[1] for o in opts if o[0] == city}), seen["isik"], hp.DIV_LIGHT_BLOCK, rng)
    return sk, city, light


def lines(tb: dict) -> str:
    text = tb["prompt"]
    c = hp._YY7["cities"][tb["geo"]]
    names = {**hp.YER_YARILMASI_V8_MID_NAMES, "O_SU": "su borusu patlar, çamurlu su fışkırır (12 kelime)"}
    out = [
        f"Mod: {MODE_LABEL}",
        VERSION_LINE,
        f"Şehir: {tb['geo']} {c['name']} «{c['city']}, lined with {c['character']}» ({tb['geo_source']})",
        f"Kamera tarafı: {tb['camera']} ({hp._YY7['cameras'][tb['camera']]['side']}), sabit",
        f"Düzen: {tb['layout']} ({hp._YY7['layouts'][tb['layout']]['desc']})",
        f"Işık: {tb['light']} ({hp._YY7['lights'][tb['light']]})",
        f"Orta (4-9s): {tb['mid']} ({names[tb['mid']]}) «{mids(tb['geo'])[tb['mid']]}»",
        f"Final (9-15s): {tb['final']} «{hp.yer_yarilmasi_v7_final(tb['camera'], tb['final'])}»",
        f"İskelet: {tb['iskelet']} (son {hp.DIV_SKELETON_BLOCK} üretimde tekrar etmez; orta son "
        f"{hp.YER_YARILMASI_V8_MID_BLOCK}; final son {hp.YER_YARILMASI_V7_FINAL_BLOCK}; paylaşılan iskelet+şehir "
        "kalıcı elenir)",
        hp.YER_YARILMASI_CAMERA_LINE,
        f"Kelime: {len(text.split())} (en fazla {hp.YER_YARILMASI_MAX_WORDS}) · karakter: {len(text)} "
        f"(en fazla {hp.YER_YARILMASI_MAX_CHARS})",
    ]
    if tb.get("axes_line"):
        out.append(tb["axes_line"])
    out.append(hp.YER_YARILMASI_WARNING)
    return "\n".join(out)


def build_scene(domain: str | None, event: str | None, records: list | None = None, rng=None,
                history_source: str = "bellek", geo: str | None = None) -> dict:
    import random
    import core.axes_history as ah
    from core.skeleton_pipeline import SKELETON_CAMERA
    if domain not in (None, hp.YER_YARILMASI_DOMAIN) or not hp.yer_yarilmasi_is_active(event):
        raise es.StructureError(f"{MODE_LABEL} kurulamadı: {domain} / {event}")
    if geo is not None and geo not in hp._YY7["cities"]:
        raise es.StructureError(f"{MODE_LABEL}: {geo} bu kategoride yok (şehir C1-C6)")
    r = rng or random
    full = history(records)
    if full is None:
        full = list(_MEMORY)
    full = [dict(x) for x in hp.YER_YARILMASI_V8_SEED] + full
    sk, city, light = choose(full, geo, r)
    camera, layout, mid, final = sk.split("|")
    geo_source = "menü" if geo is not None else "rastgele"
    tag = es.beat_tag(mid, final)
    es.remember_beats(hp.YER_YARILMASI_EVENT, tag)
    hp.div_remember(_MEMORY, {"iskelet": sk, "cografya": city, "isik": light, "orta": mid})
    st = story(city, camera, layout, mid, final)
    tl = hp.yer_yarilmasi_v7_tail(camera, light)
    text = prompt(city, camera, layout, mid, final, light)
    c = hp._YY7["cities"][city]
    op = opening(city, layout)
    mid_text, final_text = mids(city)[mid], hp.yer_yarilmasi_v7_final(camera, final)
    plain = " ".join([op, mid_text, final_text])
    repeat = (f"iskelet (K|S|ORTA|F) son {hp.DIV_SKELETON_BLOCK} · orta son {hp.YER_YARILMASI_V8_MID_BLOCK} · final "
              f"son {hp.YER_YARILMASI_V7_FINAL_BLOCK} · şehir son {hp.DIV_GEO_BLOCK} (yalnız rastgele) · ışık son "
              f"{hp.DIV_LIGHT_BLOCK} · paylaşılan iskelet+şehir kalıcı (geçmiş: {history_source} + v8 tohumu)")
    base_trace = {"pipeline": "creative", "structured": True, "domain": hp.YER_YARILMASI_DOMAIN,
                  "event": hp.YER_YARILMASI_EVENT, "ship": "None", "camera": SKELETON_CAMERA, "view": None,
                  "view_source": None, "place": f"{c['city']}, {c['character']}", "count_range": [8, 8],
                  "people_running": 8, "outcome": "-", "recent_count": 0}
    trace, axes_line = hp.mode_display(
        {"trace": base_trace}, {}, mode=MODE_LABEL,
        camera=(f"hit kamerası (the camera stays fixed on the fissure); köşe çatı terası, "
                f"{hp._YY7['cameras'][camera]['side']}"),
        opening=op, mid=(mid, mid_text), final=(final, final_text), plain=plain, vehicle=None,
        spot=f"Rooftop terrace of a corner building, {hp._YY7['cameras'][camera]['side']}",
        weather=hp._YY7["lights"][light],
        axes={"sürüm": SURUM, "şehir": f"{city} {c['name']} ({geo_source})", "kamera tarafı": camera,
              "düzen": layout, "ışık": light, "orta": mid, "final": final, "kamera modu": "elde, sabit"},
        repeat=repeat)
    trace = {**trace, "mode": hp.YER_YARILMASI_MOD, "surum": SURUM, "cografya": city,
             "axes_source": history_source, "no_vehicle_axis": True}
    tb = {"event": hp.YER_YARILMASI_EVENT, "surum": SURUM, "geo": city, "geo_source": geo_source,
          "camera": camera, "layout": layout, "light": light, "mid": mid, "final": final, "iskelet": sk,
          "story": st, "suffix": tl, "prompt": text, "axes_line": axes_line}
    tb["lines"] = lines(tb)
    tb["lines"] = hp.div_append_compare(tb["lines"], records, hp.YER_YARILMASI_EVENT, hp.YER_YARILMASI_MOD, sk)
    axes = {"spot": hp.YER_YARILMASI_SPOT, "view": None, "light": None, "vehicle": None, "people": 8, "beats": tag,
            "mod": hp.YER_YARILMASI_MOD, "kategori": hp.YER_YARILMASI_NOTION_CATEGORY, "cografya": city,
            "cografya_kaynak": geo_source, "surum": SURUM, "kamera": camera, "duzen": layout,
            "final": final, "orta": mid, "isik": light, "iskelet": sk}
    axes_json = ah.axes_json(hp.YER_YARILMASI_EVENT, axes, {"cografya": []})
    structure = {hp.YER_YARILMASI_MOD: tb, "axes_json": axes_json, "axes_line": None, "environment": None,
                 "story_source": f"Hikâye: kod (birebir) · {MODE_LABEL}", "story_source_kind": "code",
                 "caption_info": {"opening": op, "people": 8, "kadraj": "teras",
                                  "beat_2": hp.donma_caption_beat(mid_text),
                                  "beat_3": hp.donma_caption_beat(final_text)},
                 "caption_candidates": None}
    problems = issues(structure, {"prompt": text, "story": st, "style_suffix": tl})
    if problems:
        raise es.StructureError(f"{MODE_LABEL} son denetimden geçmedi: " + "; ".join(problems))
    combo = (f"{hp.YER_YARILMASI_DOMAIN}|none|{hp.YER_YARILMASI_EVENT.lower()}|{hp.YER_YARILMASI_SPOT}##{tag}|"
             f"{SKELETON_CAMERA}")
    return {"domain": hp.YER_YARILMASI_DOMAIN, "event": hp.YER_YARILMASI_EVENT, "ship": None,
            "spot": hp.YER_YARILMASI_SPOT, "story": st, "plain_story": plain, "style_suffix": tl, "prompt": text,
            "combo_key": combo, "trace": trace, "structure": structure, "axes_json": axes_json}


def issues(structure: dict, info: dict) -> list[str]:
    import core.hat1 as h1
    tb = structure[hp.YER_YARILMASI_MOD]
    for part, key in (("cities", "geo"), ("cameras", "camera"), ("layouts", "layout"), ("lights", "light"),
                      ("finals", "final")):
        if tb.get(key) not in hp._YY7[part]:
            return [f"{key} geçersiz ({tb.get(key)})"]
    if tb.get("mid") not in mids(tb["geo"]):
        return [f"orta aktif seçenek değil ({tb.get('mid')})"]
    if tb["layout"] not in hp._YY7["final_layouts"].get(tb["final"], tuple(hp._YY7["layouts"])):
        return [f"final {tb['final']} düzen {tb['layout']} ile uyumsuz"]
    key = (tb["geo"], tb["camera"], tb["layout"], tb["mid"], tb["final"])
    out = []
    want_story = story(*key)
    if info.get("style_suffix") != hp.yer_yarilmasi_v7_tail(tb["camera"], tb["light"]):
        out.append("stil eki v9 kalıbı değil")
    if info.get("story") != want_story:
        out.append("hikâye v9 kalıbıyla yeniden kurulanla birebir aynı değil")
    if info.get("prompt") != prompt(*key, tb["light"]):
        out.append("prompt v9 kalıbıyla yeniden kurulanla birebir aynı değil")
    text = info.get("prompt", "") or ""
    low = text.lower()
    req = hp.YER_YARILMASI_V8_MID_REQUIRED[tb["mid"]]
    for need in hp.YER_YARILMASI_V7_REQUIRED + (req, hp.YER_YARILMASI_V7_FINAL_REQUIRED[tb["final"]], PEOPLE_NEW):
        if need.lower() not in low:
            out.append(f'"{need}" eksik')
    for bad in hp.YER_YARILMASI_V6_FORBIDDEN + (hp._YY8_PEOPLE_OLD, hp._YY8_PEOPLE_NEW):
        if bad.lower() in low:
            out.append(f"bu kategoride olmayan ifade var: {bad}")
    if tb["mid"] == "O_SU" and len(O_SU.split()) > O_SU_MAX_WORDS:
        out.append(f"su borusu cümlesi {len(O_SU.split())} kelime (en fazla {O_SU_MAX_WORDS})")
    out += h1.crowd_issues(want_story)
    out += [f"yasak fiil: {x.group(0)}" for x in h1.YASAK_FIIL_RX.finditer(want_story)]
    if "the camera stays fixed" not in text:
        out.append("kamera sabit değil")
    for lab in es.SLICE_LABELS:
        if f"{lab}: " not in text:
            out.append(f"zaman etiketi eksik: {lab}")
    if len(text.split()) > hp.YER_YARILMASI_MAX_WORDS:
        out.append(f"prompt {len(text.split())} kelime (en fazla {hp.YER_YARILMASI_MAX_WORDS})")
    if len(text) > hp.YER_YARILMASI_MAX_CHARS:
        out.append(f"prompt {len(text)} karakter (en fazla {hp.YER_YARILMASI_MAX_CHARS})")
    return out
