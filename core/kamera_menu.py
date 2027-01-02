"""Telegram kamera menüsü (16 Ara 2026 (2), Bahadır): Hat 1'deki menünün aynısı, 🆕 Yeni modları, 🆕 Hat 2, kasırga ve
yer yarılması için. Coğrafya seçiminden sonra modun AKTİF kameraları kısa Türkçe adla + 🎲 Rastgele + 🔙 Geri; son
kullanılan kamerada "✓ son". Seçilen kamera re-roll'da korunur (✅ Üret düğmesi kamerayı taşır, diğer eksenler
değişir); 🎲 Rastgele'de 4a kuralı (son 2 üretim + re-roll kamerası elenir, core.kamera_simge.camera_pool).

Anahtarlar views() ile aynı: "yeni:<mod>", "hat2:<mod>", "kasirga", "yer_yarilmasi".
"""
from __future__ import annotations

# Kısa Türkçe düğme adları (yalnız aktif kameralar menüde görünür; pasifler burada yok)
BUTTONS: dict[str, dict[str, str]] = {
    "yeni:nehir_kopru": {"K1": "Nehir kenarı üst kat", "K4": "Karşı kıyı", "K5": "Köprü yanı çatı"},
    "yeni:dolu": {"K1": "Yüksek balkon", "K3": "Karşı köşe üst kat", "K5": "Köşe çatı"},
    "yeni:falez": {"K1": "Karşı falez", "K2": "Tekne üst güverte", "K4": "Dilim yanı falez"},
    "yeni:yagmur_bombasi": {"K1": "Otel balkonu", "K3": "Güvenlik kamerası", "K4": "Karşı yaka üst kat"},
    "hat2:dolu_supercell": {"K1": "Arka kapı (göğüs hizası)", "K2": "Dükkân saçağı", "K3": "Araba içi"},
    "kasirga": {"K1": "Karşı balkon", "K2": "Karşı köşe balkon", "K4": "Yan balkon"},
    "yer_yarilmasi": {"K1": "Köşe çatı (sağa)", "K2": "Köşe çatı (sola)", "K4": "Yarık yanı çatı"},
    "dalga24": {"K1": "Hit kamerası", "K2": "Karşı köşe teras", "K3": "Cadde çatısı"},   # 1 Oca: keys() dışında, olay menüsünde
    "ates_tahliye:mahalle": {"K1": "Karşı balkon", "K2": "Karşı çatı terası", "K3": "Karşı üst kat penceresi",
                             "K4": "Karşı köşe üst kat"},   # 2 Oca 2027: keys() dışında, olay menüsünde
    "baraj": {"K1": "Çatı terası", "K3": "Nehir kenarı üst kat", "K4": "Karşı köşe üst kat"},   # 2 Oca 2027 (4): keys() dışında
    "marina": {"K1": "Yüksek balkon", "K3": "Sahil binası üst katı"},   # 2 Oca 2027: keys() dışında, olay menüsünde
}
LAST = "✓ son"
MAHALLE = "ates_tahliye:mahalle"


def keys() -> list[str]:
    """Menüsü olan aktif mod anahtarları."""
    import core.hat2 as h2
    import core.yeni_kategoriler as yk
    return ([f"yeni:{m}" for m in yk.active_modes()] + [f"hat2:{m}" for m in h2.active_modes()]
            + (["kasirga"] if _kasirga_aktif() else []) + ["yer_yarilmasi"])


def _kasirga_aktif() -> bool:
    import core.hit_prompts as hp
    return hp.KASIRGA_MENU_AKTIF   # 17 Ara: kasırga pasif (simge kuralı)


def cameras(key: str, geo: str | None = None) -> list[str]:
    """Modun aktif kameraları (menü sırası). geo: yalnız köprüde etkili (23 Ara 6. tur: sınıra sığmayan çift gizli)."""
    if key.startswith("yeni:"):
        import core.yeni_kategoriler as yk
        return yk.menu_cameras(key[5:], geo)
    if key.startswith("hat2:"):   # 16 Ara (5): K1-K3 (göğüs hizası istisnası); K1 (test edildi) ilk seçenek
        import core.hat2 as h2
        return h2.cameras(key[5:])
    if key == "kasirga":
        import core.hit_prompts as hp
        return [k for k in hp.KASIRGA_CAMERAS if k not in hp.KASIRGA_CAMERAS_PASIF]
    if key == "yer_yarilmasi":
        import core.yy_v9 as y9
        return [k for k in y9.CAMERAS if k not in y9.CAMERAS_PASIF]
    if key == "dalga24":   # 1 Oca 2027: ⭐ Hit kalıbı · 24 Eylül
        import core.dalga24_menu as dm
        return dm.cameras(geo)
    if key == MAHALLE:   # 2 Oca 2027: 🔥 Mahalle tahliyesi
        import core.ates_tahliye as at
        return at.menu_cameras("mahalle")
    if key == "baraj":   # 2 Oca 2027 (4): 💧 Baraj v5
        import core.baraj_v5 as b5
        return b5.menu_cameras()
    if key == "marina":   # 2 Oca 2027: 🌪️ Hortum marina v3
        import core.marina_v3 as mv
        return list(mv.CAMERAS)
    raise KeyError(key)


def button(key: str, cam: str) -> str:
    import core.kamera_simge as ks
    return BUTTONS.get(key, {}).get(cam) or ks.EYE_BUTTONS.get(cam, cam)   # 17 Ara gece: göz hizası adları


def groups(key: str) -> list[tuple[str, list[str]]]:
    """17 Ara gece: menü iki grup, "⬆️ Yüksek" ve "👁 Göz hizası" (boş grup gösterilmez)."""
    import core.kamera_simge as ks
    cams = cameras(key)
    out = [(g, [k for k in cams if ks.camera_group(key, k) == g]) for g in (ks.GROUP_HIGH, ks.GROUP_EYE)]
    return [(g, ks_) for g, ks_ in out if ks_]


def parse(key: str, kid: str, random_id: str = "r", geo: str | None = None) -> tuple[bool, str | None]:
    """Kısa kod → (geçerli mi, kamera). random_id = 🎲 Rastgele (None)."""
    if kid == random_id:
        return True, None
    if kid in cameras(key, geo):
        return True, kid
    return False, None


def last_camera(key: str, records: list | None = None) -> str | None:
    """"✓ son": Notion eksen geçmişindeki son kamera (iptaller sayılmaz); okunamazsa süreç hafızası."""
    if key.startswith("yeni:"):
        import core.yeni_kategoriler as yk
        mod = key[5:]
        hist = yk.history(records, mod)
        if hist is None:
            hist = yk._MEMORY[mod]
        cams = [h["iskelet"].split("|")[0] for h in hist if h.get("iskelet")]
    elif key.startswith("hat2:"):   # 16 Ara (5)
        import core.hat2 as h2
        return h2.last_camera(key[5:], records)
    elif key == "kasirga":
        import core.hit_prompts as hp
        live = None if records is None else [r for r in records if ((r or {}).get("status") or "") != "❌ İptal"]
        hist = hp.kasirga_camera_history(live)
        cams = [h["kamera"] for h in hist] if hist is not None else list(hp._KASIRGA_CAMERA_MEMORY)
    elif key == "yer_yarilmasi":
        import core.yy_v9 as y9
        live = None if records is None else [r for r in records if ((r or {}).get("status") or "") != "❌ İptal"]
        hist = y9.history(live)
        if hist is None:
            hist = y9._MEMORY
        cams = [h["iskelet"].split("|")[0] for h in hist if h.get("iskelet")]
    elif key == "dalga24":
        import core.dalga24_menu as dm
        return dm.last_camera(records)
    elif key == MAHALLE:
        import core.ates_tahliye as at
        return at.last_camera("mahalle", records)
    elif key == "baraj":
        import core.baraj_v5 as b5
        return b5.last_camera(records)
    elif key == "marina":
        import core.marina_v3 as mv
        return mv.last_camera(records)
    else:
        return None
    return cams[-1] if cams else None


def domain_of(key: str) -> str:
    """Notion eksen geçmişinin okunacağı alan."""
    if key.startswith("yeni:"):
        import core.yeni_kategoriler as yk
        return yk.DOMAIN
    if key.startswith("hat2:"):
        import core.hat2 as h2
        return h2.DOMAIN
    if key == "dalga24":
        return "urban_city_disasters"
    if key == MAHALLE:
        import core.ates_tahliye as at
        return at.DOMAIN
    if key == "baraj":
        import core.hit_prompts as hp
        return hp.BARAJ_DOMAIN
    if key == "marina":
        import core.marina_v3 as mv
        return mv.DOMAIN
    import core.hit_prompts as hp
    return hp.KASIRGA_DOMAIN if key == "kasirga" else hp.YER_YARILMASI_DOMAIN
