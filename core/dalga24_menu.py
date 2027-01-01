"""⭐ Hit kalıbı · 24 Eylül (dev dalga) coğrafya + kamera seçimi (1 Oca 2027, Bahadır). Menüde yalnız aktif ve sınıra
(230 kelime / 1400 karakter) sığan seçenekler var. Prompt metinleri core/hit_prompts.py'de, burada metin yok.

Seçim, hp.dalga24_v2_apply'ın aday listelerini daraltarak uygulanır: fonksiyonun aynı gövdesi, yalnız iskelet ve
coğrafya listesi daraltılmış bir isim alanıyla çalışır. hit_prompts.py ve modülün kendi listeleri değişmez (başka iş
parçacığı daraltılmış listeyi görmez). Düzen, ışık ve final seçimi ile tekrar önleme aynen."""
from __future__ import annotations

from types import FunctionType

import core.hit_prompts as hp

MOD = "dalga24"
GEO_BUTTONS = {"D7": "🇵🇹 Lizbon", "D10": "🇺🇸 New York", "D11": "🇺🇸 San Francisco", "D12": "🇧🇷 Rio"}


def skeletons(geo: str | None = None, camera: str | None = None) -> list[str]:
    """Kameranın (None = hepsi) iskeletleri; geo verilirse her ışıkta sınıra sığanlar."""
    return [s for s in hp.dalga24_v2_skeletons() if camera in (None, s.split("|")[0])
            and (geo is None or all(hp.dalga24_v2_fits(geo, *s.split("|"), li) for li in hp.DALGA24_V2["lights"]))]


def geos() -> list[str]:
    return [g for g in hp.dalga24_v2_geos() if skeletons(g)]


def cameras(geo: str | None = None) -> list[str]:
    return list(dict.fromkeys(s.split("|")[0] for s in skeletons(geo)))


def geo_button(geo: str) -> str:
    return GEO_BUTTONS.get(geo, hp.DALGA24_V2["geos"][geo]["name"])


def last_camera(records: list | None = None) -> str | None:
    """"✓ son": Notion eksen geçmişi (iptaller sayılmaz); okunamazsa süreç hafızası."""
    live = None if records is None else [r for r in records if ((r or {}).get("status") or "") != "❌ İptal"]
    hist = hp.div_history(live, hp.es.TIDAL, MOD, "v2")
    hist = list(hp._DZ2_MEMORY) if hist is None else hist
    return hist[-1]["iskelet"].split("|")[0] if hist else None


def apply(scene: dict, history: list[str] | None = None, rng=None, records: list | None = None,
          geo: str | None = None, camera: str | None = None) -> dict:
    """Menüden seçilen coğrafya / kamera (None = 🎲) ile v2 prompt'u."""
    if (geo is not None and geo not in geos()) or (camera is not None and camera not in cameras(geo)):
        raise hp.es.StructureError(f"{hp.DALGA24_MODE_LABEL}: menü seçimi geçersiz ({geo} / {camera})")
    f = hp.dalga24_v2_apply
    sks, gs = skeletons(geo, camera), [geo] if geo else hp.dalga24_v2_geos()
    narrowed = FunctionType(f.__code__, {**vars(hp), "dalga24_v2_skeletons": lambda: list(sks),
                                         "dalga24_v2_geos": lambda: list(gs)}, f.__name__, f.__defaults__)
    out = narrowed(scene, history, rng, records)
    dz = out["structure"]["dalga24"]
    if (geo and dz["geo"] != geo) or (camera and dz["camera"] != camera):
        raise hp.es.StructureError(f"{hp.DALGA24_MODE_LABEL}: seçilen {geo} / {camera}, kurulan {dz['geo']} / "
                                   f"{dz['camera']}")
    return out
