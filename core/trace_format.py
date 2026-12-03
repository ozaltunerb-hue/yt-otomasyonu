"""
Üretim ayrıntısı metinleri (TUR 29): Telegram "🔍 Ayrıntı" / "✋ Onay" mesajları ve Notion sayfa gövdesi
aynı metni kullanır. Sadece biçimlendirme; seçim ya da kapı mantığı yok.
"""
from __future__ import annotations

import difflib
import json
import re

TELEGRAM_LIMIT = 4096
_SAFE_LIMIT = 4000   # bölme sınırı: Telegram 4096'nın altında pay

_NEG_RE = re.compile(r"\b(?:no|never|not|nobody|nothing|without)\b", re.IGNORECASE)


def split_message(text: str, limit: int = _SAFE_LIMIT) -> list[str]:
    """Metni satır sınırından bölerek parçalara ayırır; tek satır sınırı aşarsa satır da bölünür.
    Hiçbir karakter kaybolmaz: parçaların birleşimi orijinal metindir."""
    if len(text) <= limit:
        return [text]
    parts, current = [], ""
    for line in text.splitlines(keepends=True):
        while len(line) > limit:
            if current:
                parts.append(current)
                current = ""
            parts.append(line[:limit])
            line = line[limit:]
        if len(current) + len(line) > limit:
            parts.append(current)
            current = ""
        current += line
    if current:
        parts.append(current)
    return parts


def count_constraints(style_suffix: str) -> tuple[int, int]:
    """Stil ekindeki kısıt sayısı (cümle / noktalı virgül parçası) ve bunların kaçı olumsuz."""
    clauses = [c for c in re.split(r"(?<=[.;])\s+", (style_suffix or "").strip()) if c.strip()]
    return len(clauses), sum(1 for c in clauses if _NEG_RE.search(c))


def word_diff(before: str, after: str) -> str:
    """Kelime düzeyinde fark: [-silinen-] {+eklenen+}. Aynıysa boş."""
    a, b = (before or "").split(), (after or "").split()
    if a == b:
        return ""
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if op == "equal":
            out.append(" ".join(a[i1:i2]))
        if op in ("delete", "replace"):
            out.append("[-" + " ".join(a[i1:i2]) + "-]")
        if op in ("insert", "replace"):
            out.append("{+" + " ".join(b[j1:j2]) + "+}")
    return " ".join(out)


def _fmt_candidate(c: dict) -> str:
    head = (f"#{c['n']} {'✅ geçti' if c['passed'] else '❌ reddedildi'}"
            + (f" · skor {c['score']}" if c.get("score") is not None else "")
            + f"\n   ortam: {c.get('environment')} · gemi: {c.get('ship')} · kamera: {c.get('camera')}"
            + f"\n   olay: {c.get('event')}"
            + f"\n   özet: {c.get('summary') or '-'}")
    if c.get("failures"):
        head += "\n   ret nedeni: " + " | ".join(c["failures"])
    return head


def format_generation(trace: dict, labels: dict | None = None) -> list[tuple[str, str]]:
    """(başlık, metin) bölümleri: Seçim, Adaylar, Seçilen, Simplifier sonrası hikaye."""
    labels = labels or {}
    if trace.get("pipeline") == "skeleton":
        return _format_skeleton(trace, labels)
    if trace.get("pipeline") == "creative" and trace.get("structured"):
        return _format_structured(trace, labels)
    if trace.get("pipeline") == "creative":
        return _format_creative(trace, labels)
    cands = trace.get("candidates") or []
    sections = [("🔍 1. Seçim",
                 f"Kategori: {labels.get('domain') or trace.get('domain') or 'rastgele'}\n"
                 f"Olay: {labels.get('event') or trace.get('event') or '🎲 rastgele (motor seçer)'}\n"
                 f"Her aday için ortam, gemi ve kamera ayrı çekilir (aşağıda).")]
    sections.append((f"🔍 2. Adaylar ({sum(c['passed'] for c in cands)}/{len(cands)} kapıdan geçti)",
                     "\n\n".join(_fmt_candidate(c) for c in cands) or "-"))
    chosen = trace.get("chosen") or {}
    if chosen:
        pick = next((c for c in cands if c["n"] == chosen.get("n")), {})
        sections.append(("🔍 3. Seçilen",
                         f"Aday #{chosen.get('n')} · skor {chosen.get('score')}\n"
                         f"Sıralama: {' → '.join('#' + str(n) for n in chosen.get('order', []))}\n"
                         f"Kural: {chosen.get('rule')}\n"
                         f"Ortam: {pick.get('environment')} · gemi: {pick.get('ship')} · kamera: {pick.get('camera')}"))
    simp = trace.get("simplifier") or []
    if simp:
        lines = []
        for a in simp:
            status = "✅ kapıdan geçti" if not a.get("failures") else "❌ " + " | ".join(a["failures"])
            lines.append(f"Aday #{a.get('n')} deneme {a.get('attempt')} · {len((a.get('prompt') or '').split())} kelime · "
                         f"{status}\n{a.get('prompt') or '(boş)'}")
        sections.append(("🔍 4. Simplifier sonrası hikaye", "\n\n".join(lines)))
    return sections


def _format_skeleton(trace: dict, labels: dict) -> list[tuple[str, str]]:
    """İskelet hattı (TUR 30): seçim, iskelet + boşluklar, hikaye. Aday/skor/simplifier bu hatta yok."""
    slots = trace.get("slots") or {}
    attempts = trace.get("slot_attempts") or []
    lines = [f"Deneme {a.get('attempt')}: {json.dumps(a.get('raw'), ensure_ascii=False)}"
             + (" · ❌ " + " | ".join(a["errors"]) if a.get("errors") else " · ✅ geçerli") for a in attempts]
    return [
        ("🔍 1. Seçim",
         f"Hat: iskelet (PROMPT_PIPELINE=skeleton)\n"
         f"Kategori: {labels.get('domain') or trace.get('domain')}\n"
         f"Olay: {labels.get('event') or trace.get('event')}\n"
         f"Gemi: {trace.get('ship')} (Python, LRU) · kamera: el kamerası\n"
         f"Ortam: {slots.get('spot', '-')}"),
        ("🔍 2. İskelet ve boşluklar (gpt-4o-mini)",
         f"İskelet: {trace.get('skeleton')}\n\n"
         f"Boşluklar: yer={slots.get('spot')} · hava={slots.get('weather')} · kişi={slots.get('count')} "
         f"{slots.get('people')}\n" + "\n".join(lines)),
        ("🔍 3. Hikaye", f"{trace.get('story_words')} kelime\n{trace.get('story')}"),
    ]


def _empty(value) -> bool:
    """1 Ara 2026: Onay/Ayrıntı satırında değer yok sayılan değerler (None, boş, "-", "?", "None")."""
    return value is None or str(value).strip() in ("", "-", "?", "None")


def _people_part(trace: dict) -> str:
    """" · kişi aralığı: a-b" ya da (değer yoksa / kişi ekseni yoksa) boş. Yalnız gösterim."""
    if trace.get("no_people_axis"):
        return ""
    if not _empty(trace.get("people_label")):   # 3 Ara (4): kül bulutu Hit kopyası v11 "kalabalık" (yalnız gösterim)
        return f" · kişi aralığı: {trace['people_label']}"
    lo, hi = (trace.get("count_range") or [None, None])[:2]
    return "" if _empty(lo) or _empty(hi) else f" · kişi aralığı: {lo}-{hi}"


def _weather_part(trace: dict, suffix: str = "") -> str:
    w = trace.get("weather")
    return "" if _empty(w) else f" · hava: {w}{suffix}"


def _vehicle_line(trace: dict) -> str:
    v = trace.get("vehicle")
    return "" if trace.get("no_vehicle_axis") or _empty(v) else f"Araç: {v}\n"


def _format_creative(trace: dict, labels: dict) -> list[tuple[str, str]]:
    """Creative hattı (TUR 31): seçim, GPT-4o denemeleri (kural kapısı, 30 Eyl), hikâye."""

    def status(a: dict) -> str:
        missing = a.get("missing", a.get("issues"))   # eski kayıtlarda "missing" yok
        return "✅ geçti" if not missing else "❌ eksik: " + "; ".join(missing)
    lines = [f"Deneme {a.get('attempt')} · {status(a)} · {a.get('words')} kelime\n{a.get('story') or '(boş)'}"
             for a in trace.get("attempts") or []]
    return [
        ("🔍 1. Seçim",
         f"Hat: creative (PROMPT_PIPELINE=creative)\n"
         f"Kategori: {labels.get('domain') or trace.get('domain')}\n"
         f"Olay: {labels.get('event') or trace.get('event')}\n"
         f"Gemi: {trace.get('ship')} (Python, LRU) · kamera: el kamerası\n"
         # 1 Ara 2026: değeri olmayan "hava: -" ve "kişi aralığı: ?-?" basılmaz (yalnız gösterim)
         f"Yer: {trace.get('spot')}{_weather_part(trace, ' (Python, rastgele)')}{_people_part(trace)}\n"
         + (f"Görünüm: {trace['view']}" + (f" ({trace['view_source']})" if trace.get("view_source") else "")
            + "\n" if trace.get("view") else "") +
         f"Ulaşılacak sonuç: {trace.get('outcome', '-')}\n"
         f"Tekrar önleme: son {trace.get('recent_count', 0)} hikâye GPT'ye verildi"),
        ("🔍 2. GPT-4o hikâyesi (kural kapısı: 6 sabit kural + olay anahtar grupları, en fazla 3 deneme)", "\n\n".join(lines) or "-"),
        ("🔍 3. Hikâye", f"{trace.get('story_words')} kelime\n{trace.get('story')}"),
    ]


def _beat_block(event) -> int:
    """11 Kas (7): olayın gerçek orta/final tekrar engeli (sadece onay metni; seçim event_structure'da)."""
    import core.event_structure as es
    return es.RECENT_BEAT_BLOCK_BY_EVENT.get(event, es.RECENT_BEAT_BLOCK)


def _format_structured(trace: dict, labels: dict) -> list[tuple[str, str]]:
    """Yapılandırılmış hat (4 Eki, core/event_structure.py): kodun seçtikleri, GPT-4o dilim denemeleri, hikâye."""

    def status(a: dict) -> str:
        return "✅ geçti" if not a.get("missing") else "❌ eksik: " + "; ".join(a["missing"])
    lines = [f"Deneme {a.get('attempt')} · {status(a)} · {a.get('words')} kelime\n{a.get('story') or '(boş)'}"
             for a in trace.get("attempts") or []]
    beats = trace.get("beats") or "-"
    b2, _, b3 = beats.partition("+")
    # 12 Kas (5): Hit kalıbı modlarında gerçek prompt parçaları ve etiketleri (normal yolda anahtar yok, metin aynı)
    kv_l, b2_l, b3_l = trace.get("display_labels") or ("Kilit görsel (0-4s)", "4-9s olayı", "9-15s olayı")
    repeat = (f"Tekrar önleme: {trace['repeat_note']}" if trace.get("repeat_note") else
              f"Tekrar önleme: olay çifti {beats} (son {_beat_block(trace.get('event'))} üretimin olayları elendi, LRU)")
    return [
        ("🔍 1. Seçim (kod)",
         f"Hat: yapılandırılmış (kilit görsel + olay havuzu kodda, GPT sadece cümle yazar)\n"
         f"Kategori: {labels.get('domain') or trace.get('domain')}\n"
         f"Olay: {labels.get('event') or trace.get('event')}\n"
         + (f"Mod: {trace['mode_label']}\n" if trace.get("mode_label") else "")
         + f"Yer: {trace.get('spot')}"
         # 16 Eki: ateş hortumunda ortam Yer satırının yanında
         + (f" · ortam: {trace['fire_env_label_short']}" if trace.get("fire_env_label_short") else "")
         # 27 Kas: kişi ekseni olmayan kategoride (💧 Baraj) boş "kişi aralığı: ?-?" basılmaz; 1 Ara 2026: değeri
         # olmayan "hava: -" ve "kişi aralığı: ?-?" / "-" de basılmaz (yalnız gösterim)
         + _weather_part(trace) + _people_part(trace) + "\n"
         + (f"Görünüm: {trace['view']}" + (f" ({trace['view_source']})" if trace.get("view_source") else "")
            + "\n" if trace.get("view") else "") +
         f"{kv_l}: {trace.get('key_visual')}\n"
         + (f"Kamera: {trace['mode_camera']}\n" if trace.get("mode_camera") else "")
         # 25 Kas: araç ekseni olmayan sürümde (Yer yarılması v5) boş "Araç: None" satırı basılmaz; 1 Ara: değer yoksa da
         + _vehicle_line(trace)
         + f"{b2_l} ({b2 or '-'}): {trace.get('beat_2_text', '-')}\n"
         f"{b3_l} ({b3 or '-'}): {trace.get('beat_3_text', '-')}\n"
         + repeat
         # 11 Kas (5): GPT çağrılmayan olaylarda (kod hikâyesi) "hikâye GPT'ye verildi" yazılmaz (sadece metin)
         + ("" if trace.get("story_source_kind") == "code"
            else f" · son {trace.get('recent_count', 0)} hikâye GPT'ye verildi")),
        # 16 Eki: hibrit hikâye (en fazla 2 GPT denemesi, geçemezse kod yedeği)
        # 11 Kas (3): HEDEF 8'de hikâye tamamen koddan (GPT çağrısı yok): deneme bloğu yok, sadece kaynak satırı
        (("🔍 2. Hikâye kaynağı", trace.get("story_source") or "Hikâye: kod (birebir)")
         if trace.get("story_source_kind") == "code" else
         ("🔍 2. GPT-4o dilimleri (strict şema; kalite kapısı + son denetim, en fazla 2 deneme, sonra kod yedeği)",
          "\n\n".join(lines + ([trace["story_source"]] if trace.get("story_source") else [])) or "-")),
        ("🔍 3. Hikâye", f"{trace.get('story_words')} kelime (etiketsiz)\n{trace.get('story')}"),
    ]


def preflight_warning(meta: dict | None) -> str:
    """Yapılandırılmış hatta danışman preflight riskli dediyse tek satır (10 Eki, Bahadır), yoksa boş."""
    meta = meta or {}
    if not (meta.get("advisory") and meta.get("risky")):
        return ""
    reasons = "; ".join(str(r) for r in meta.get("risk_reasons") or []) or "sebep belirtilmedi"
    return f"⚠️ Preflight riski {meta.get('risk_score', '?')}/10: {reasons}"


def format_rewrite_attempts(entry: dict) -> tuple[str, str]:
    """(başlık, metin): yapılandırılmış yeniden yazımın (Kie reddi sonrası) tüm denemeleri tam metin (10 Eki)."""
    def status(a: dict) -> str:
        return "✅ geçti" if not a.get("missing") else "❌ eksik: " + "; ".join(a["missing"])
    lines = [f"Deneme {a.get('attempt')} · {status(a)} · {a.get('words')} kelime\n{a.get('story') or '(boş)'}"
             for a in entry.get("attempts") or []]
    text = f"Sebep: {entry.get('reason', '-')}\nSonuç: {entry.get('result', '-')}\n\n" + ("\n\n".join(lines) or "-")
    return "🔁 Yapılandırılmış yeniden yazım denemeleri", text


def format_final_prompt(info: dict) -> tuple[str, str]:
    """(başlık, metin): Kie'ye giden TAM prompt, kelime ve kısıt sayısı, preflight farkı."""
    prompt = info.get("prompt", "")
    total, negative = count_constraints(info.get("style_suffix", ""))
    text = (f"{len(prompt.split())} kelime (hikaye {len((info.get('story') or '').split())} + stil eki "
            f"{len((info.get('style_suffix') or '').split())}) · stil ekinde {total} kısıt, {negative} olumsuz\n"
            f"Kie denemesi: {info.get('attempt', 1)}\n"
            + (f"{info['hit_lines']}\n" if info.get("hit_lines") else "")   # 12 Kas: ⭐ Hit kalıbı
            + (f"{info['environment']}\n" if info.get("environment") else "")   # 14 Eki (4): çığ ortam satırı (16 Eki: ateş hortumu da)
            + (f"{info['story_source']}\n" if info.get("story_source") else "")   # 16 Eki: GPT ya da kod yedeği
            + (f"{info['axes_line']}\n" if info.get("axes_line") else "")   # 21 Eki: eksenler + tekrar önleme
            + f"\n{prompt}")
    warning = preflight_warning(info.get("preflight"))
    if warning:
        text += f"\n\n{warning}"
    diff = word_diff(info.get("story_before_preflight", ""), info.get("story", ""))
    if diff:
        risk = (info.get("preflight") or {}).get("risk_score", "?")
        text += f"\n\n⚠️ Preflight / güvenlik yeniden yazımı hikayeyi değiştirdi (risk {risk}/10):\n{diff}"
        if (info.get("preflight") or {}).get("structured_rewrite"):
            text += ("\n(Yapılandırılmış yeniden yazım: dilimleri bizim yazar yeniden yazdı; kilit görsel, etiketler, "
                     "olaylar ve stil eki koddan yeniden kuruldu, son denetimden geçti.)")
    return "🔍 5. Kie'ye giden son prompt", text


def sections_to_text(sections: list[tuple[str, str]]) -> str:
    return "\n\n".join(f"{title}\n{body}" for title, body in sections)
