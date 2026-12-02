"""3 Ara 2026, Bahadır (zayıf beat ve araç temizliği, madde 1): bilerek değişen olay/modların değişiklik ÖNCESİ (b9993ca)
40 tohum kaydı. "Diğerleri aynı" kilitleri (test_kasirga.others_snapshot zinciri, test_donma_firtina) diğer olay/modlar
içindir; bu kayıtlar fixtures/pre_3ara_runs_40.json'dan gelir (marina_pre_1ara / orman_v3 emsali). Canlı hâl:
tests/test_zayif_beat_3ara.py ve ilgili mod testleri.

Olaylar: karaya vurur (C4), dev dalga (T3), heyelan sokak (H1 H5), yamaç (R1 R5), köy (K6), helikopter (F6).
Modlar: Hortum Yaklaşma (O1 pasif); dev dalga 24 Eylül v1 ve helikopter Yaklaşma (metinleri aynı, normal sahnenin
rastgele akışı kaydı)."""
import json
import os

FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "pre_3ara_runs_40.json")


def load() -> dict:
    with open(FIXTURE, encoding="utf-8") as fh:
        return json.load(fh)


def apply(snap: dict) -> dict:
    """others_snapshot sözlüğünde (events / modes) değişen kayıtları değişiklik öncesi kayıtla değiştirir."""
    pre = load()
    for part in ("events", "modes"):
        for k, v in pre[part].items():
            if k in snap.get(part, {}):
                snap[part][k] = v
    return snap
