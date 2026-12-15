"""Aşama 4 (9 Ara 2026, Bahadır): Notion'da paylaşılmış üretimin iskelet + coğrafya birleşimi o modda bir daha
seçilmez. Paylaşımlar okunamazsa mevcut davranış (hata loglanır, üretim durmaz)."""
import json
import os
import random
import unittest
from unittest.mock import patch

for _k, _v in {"KIE_API_KEY": "ci-dummy", "OPENAI_API_KEY": "sk-ci-dummy", "NOTION_SOCIAL_TOKEN": "ci-dummy",
               "NOTION_DB_YOUTUBE_OTOMASYON": "ci-dummy"}.items():
    os.environ.setdefault(_k, _v)

import core.event_structure as es   # noqa: E402,F401
import core.hat1 as h1   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
import infrastructure.notion_logger as nl   # noqa: E402

PID = "420d048d625e814bba76c1c41b4d0de9"


def _rec(event, axes, **kw):
    return {"eksenler": json.dumps({"event": event, "axes": axes}), "status": "✅ Tamamlandı", **kw}


class TestNotionMarking(unittest.TestCase):
    def setUp(self):
        nl._SHARED_RECORD_CACHE.clear()

    def test_ids_from_note(self):
        rows = [{"Not": f"sistem üretimi · https://www.notion.so/{PID}"},
                {"Not": "https://www.notion.so/Baslik-3ecd048d625e81c691a0d7e7d290fd93"}, {"Not": None}]
        self.assertEqual(nl.shared_production_ids(rows), {PID, "3ecd048d625e81c691a0d7e7d290fd93"})

    def test_mark_and_permanent(self):
        recs = [{"page_id": "a" * 32, "combo_key": "fire_disasters|x"}, {"page_id": PID, "combo_key": "fire_disasters|y"}]
        old = {"page_id": "b" * 32, "combo_key": "fire_disasters|z", "date": "2026-10-01"}
        other = {"page_id": "c" * 32, "combo_key": "volcano_disasters|z"}
        fetched = {"b" * 32: old, "c" * 32: other}
        out = nl.mark_shared(recs, "fire_disasters", fetch=fetched.__getitem__, ids={PID, "b" * 32, "c" * 32})
        self.assertEqual([r["page_id"] for r in out], ["b" * 32, "a" * 32, PID])
        self.assertEqual([r.get("shared") for r in out], [True, False, True])
        self.assertEqual([r.get("kalici", False) for r in out], [True, False, False])

    def test_unreadable_falls_back(self):
        tracker = nl.NotionTracker.__new__(nl.NotionTracker)
        tracker.enabled = True
        page = {"id": PID, "properties": {}}
        with patch.object(nl.settings, "IS_DRY_RUN", False), \
                patch.object(nl, "_notion_request", return_value={"results": [page]}), \
                patch.object(nl, "shared_rows", side_effect=RuntimeError("down")), \
                self.assertLogs("NotionLogger", "WARNING") as cm:
            out = tracker.get_axes_records("fire_disasters")
        self.assertEqual(len(out), 1)
        self.assertNotIn("shared", out[0])
        self.assertIn("Paylaşımlar okunamadı", "".join(cm.output))


class TestHat1(unittest.TestCase):
    def _hist(self, shared=True, kalici=False):
        m = h1.MODES["ates"]
        return [_rec(m["event"], {"mod": "hat1_ates", "surum": h1.SURUM, "cografya": "A1", "beat": "M_AGAC",
                                  "arac": None}, shared=shared, kalici=kalici)]

    def test_shared_combo_never_again(self):
        hist = h1.history(self._hist(kalici=True), "ates")
        self.assertEqual(h1.shared_combos(hist), {("A1", "M_AGAC", None)})
        for s in range(40):   # menüden A1 seçilse bile tek aktif beat paylaşılmış -> aday yok, log; rastgelede A1 yok
            ax = h1.pick("ates", hist, random.Random(s))
            self.assertNotEqual((ax["geo"], ax["beat"]), ("A1", "M_AGAC"))

    def test_kalici_not_in_lru(self):
        hist = h1.history(self._hist(kalici=True), "ates")
        self.assertEqual(hp.div_live(hist), [])

    def test_unshared_same_as_before(self):
        hist = h1.history(self._hist(shared=False), "ates")
        for s in range(20):
            a = h1.pick("ates", hist, random.Random(s))
            b = h1.pick("ates", [{"cografya": "A1", "beat": "M_AGAC", "arac": None, "kamera": "K1"}], random.Random(s))
            self.assertEqual(a, b)

    def test_heyelan_vehicle_axis(self):
        m = h1.MODES["heyelan"]
        recs = [_rec(m["event"], {"mod": "hat1_heyelan", "surum": h1.SURUM, "cografya": "L5", "beat": "F_HIT",
                                  "arac": v}, shared=True) for v in h1.vehicles("heyelan")[:3]]
        hist = h1.history(recs, "heyelan")
        for s in range(30):
            ax = h1.pick("heyelan", hist, random.Random(s), geo="L5")
            # 16 Ara (3d): ABD dışında "school bus" yerine "city bus"
            self.assertEqual((ax["geo"], ax["vehicle"]), ("L5", "city bus"))


class TestYeni(unittest.TestCase):
    def test_shared_pair_never_again(self):
        mod = "dolu"
        m = yk.MODES[mod]
        sks = yk.skeletons(mod)
        recs = [_rec(m["event"], {"mod": mod, "surum": yk.SURUM, "iskelet": sk, "cografya": "G5", "isik": "L1"},
                     shared=True, kalici=True) for sk in sks[:-1]]
        hist = yk.history(recs, mod)
        for s in range(30):
            ax = yk.pick(mod, hist, random.Random(s), geo="G5")
            self.assertEqual(ax["iskelet"], sks[-1])
        recs = [_rec(m["event"], {"mod": mod, "surum": yk.SURUM, "iskelet": sk, "cografya": "G5", "isik": "L1"},
                     shared=True, kalici=True) for sk in sks]
        hist = yk.history(recs, mod)
        for s in range(30):   # rastgele: G5 in tüm iskeletleri paylaşılmış -> başka coğrafya
            self.assertNotEqual(yk.pick(mod, hist, random.Random(s))["geo"], "G5")


class TestDivChoose(unittest.TestCase):
    def test_banned_pair(self):
        hist = [{"iskelet": "A", "cografya": "G1", "shared": True, "kalici": True}]
        for s in range(30):
            sk, g, _ = hp.div_choose(["A", "B"], ["G1", "G2"], ["L"], hist, random.Random(s), geo="G1")
            self.assertEqual((sk, g), ("B", "G1"))

    def test_no_shared_unchanged(self):
        for s in range(10):
            a = hp.div_choose(["A", "B", "C"], ["G1", "G2"], ["L1", "L2"], [], random.Random(s))
            b = hp.div_choose(["A", "B", "C"], ["G1", "G2"], ["L1", "L2"],
                              [{"iskelet": "Z", "cografya": "G9", "shared": True, "kalici": True}], random.Random(s))
            self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
