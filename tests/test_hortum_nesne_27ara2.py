"""27 Ara 2026 (2) 🌪️ Hortum karaya vurur · ⭐ Hit kopyası (hortum) h3 (Bahadır). GPT / Kie / Notion çağrısı yok.

C_TEKNE yerine nesne havuzu C_NESNE: nesne Setting satırında da geçer, üst üste gelmez, yelkenli en fazla 3 üretimde
bir; geçmişte yalnız Kie'ye gönderilenler sayılır. Beklenen metinler elle yazılı (koddan bağımsız)."""
import hashlib
import json
import os
import random
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bot   # noqa: E402,F401  (event_structure döngüsünü doğru sırayla yükler)
import core.hat1 as h1   # noqa: E402
import core.kamera_simge as ks   # noqa: E402
from infrastructure.notion_logger import axes_record   # noqa: E402

M = "hortum"
CARS = ", with cars parked along the quay"
NESNE = {   # kod: (orta cümlesi, Setting eki, Setting'de aranacak nesne)
    "N_YELKEN": ("The tornado tears a moored sailboat off the quay and lifts it into the air.",
                 ", and a sailboat moored at the pier", "sailboat"),
    "N_BALIKCI": ("The tornado tears a moored fishing boat off the quay and lifts it into the air.",
                  ", and a fishing boat moored at the pier", "fishing boat"),
    "N_ARABA": ("The tornado tears a parked car off the quay road and lifts it into the air.", "", None),
    "N_KAMYONET": ("The tornado tears a parked delivery van off the quay road and lifts it into the air.",
                   ", and a delivery van parked on the quay road", "delivery van"),
}
GEOS, CAMS = ["T2", "T3", "T10", "T12"], ["K1", "K2", "K4", "K5"]
OK = "✅ Tamamlandı (Test Modu / YouTube Atlandı)"
# Değişiklikten ÖNCEKİ (b9362bd) metinler: hortumun C2'li 32 birleşimi ve diğer modların bütün birleşimleri
C2_SHA = "0cd943d8f8e95c4cc64d0799040d88112a12646fb558220afd60016577db1f89"
DIGER_SHA = {
    "ates": "9170d328cd278e8f1115cbebce71aa150c54d4296a0af0a52ae52003e2cf16bc",   # 1 Oca 2027: ateş hortumu açılışı (Bahadır onayı)
    "orman": "c996f1806fddcdfa0ca39f163c98f5c48060613f5f1c6fb2a10fa68c4466bc05",   # 1 Oca 2027 (11): O11-O15 açılışı, coğrafya, tek simge
    "kul": "1444a5139b19f1c584d17653711ff4a1f74c96bcaf54b806813600671344d3ab",
    "sel": "6ae0dba869b05ec29f84de2e0098c8901b508260847d6561b8e800f6eab0fa47",
    "cadde": "4b1053216e998710bd93258cd8909e98736c16c22459818e5b50a9a69ba6255d",
    "yy": "e17b0964c41e9610d8188ede6d3b6acb7dbd4ed84002348ea73567406c9d92f0",
    "heyelan": "2fae041f5d91b53d2f543ae471991545a057929e673baa36974b870e57ef54b1",   # 1 Oca 2027: L8-L10 açılışı
    "dalga": "84c7fa729715c47d570e862ac41a08628f0e257ee13106bc008ec7db10ba13f1",
    "bomba": "14f4ef78e876adfbd30c813b3571402bf2545128e492c7ff1b99ee57bb468e40",   # 2 Oca 2027 (3): B1-B3 açılışı
    "meteor": "bc6f8b987f543330ca4b021e653c097a11ef6399933106b09eea648c866371c9",
    "dolu": "33f0bb28cfd24c5214d46044e7c55cae659f4540ec65692e91a27329d0bc63b0",
    "ates_yandan": "766a35ab899b9d3299a4ee8a305ca51d14bfc3772a06ced530a72250f8d1d23f",
}


def _nesne(beat):
    kod = beat.split("+")[0]
    return "N_YELKEN" if kod == "C_TEKNE" else (kod if kod in NESNE else None)


def _setting(p):
    return re.search(r"Setting: (.*?)\. All people", p).group(1)


def _sha(rows):
    return hashlib.sha256("\n".join(f"{k!r}|{p}" for k, p in rows).encode("utf-8")).hexdigest()


def _rec(beat, status=OK, surum="h3", geo="T10", cam="K2", **kw):
    axes = {"mod": "hat1_hortum", "surum": surum, "cografya": geo, "beat": beat, "arac": None, "kamera": cam}
    return {"status": status, "eksenler": json.dumps({"event": h1.MODES[M]["event"], "axes": axes}), **kw}


def _clear():
    h1._MEMORY[M].clear()
    h1._LAST_ONAY_BEAT.pop(M, None)
    ks._LAST_ONAY_CAM.pop(f"hat1:{M}", None)


def _onay(records, rng, **kw):
    return h1.build_scene(M, records, rng, **kw)["structure"]["hat1"]


class _Temiz(unittest.TestCase):
    def setUp(self):
        _clear()
        self.addCleanup(_clear)


class TestMetin(_Temiz):
    def test_active_mids(self):
        self.assertEqual(h1.active_beats(M), ["C2", "C2+F_KILPAYI"] + [f"{n}{f}" for n in NESNE
                                                                       for f in ("", "+F_KILPAYI")])

    def test_object_in_mid_and_setting(self):
        """Bütün birleşimler (sığmayanlar dahil): nesne orta cümlesinde ve arabalar ifadesinin hemen ardında."""
        for g in GEOS:
            for k in CAMS:
                for f in ("", "+F_KILPAYI"):
                    self.assertTrue(_setting(h1.prompt(M, g, "C2" + f, None, k)).endswith(CARS))
                    for n, (orta, ek, ad) in NESNE.items():
                        p = h1.prompt(M, g, n + f, None, k)
                        self.assertIn(f" 4-9s: {orta} 9-15s: ", p)
                        self.assertTrue(_setting(p).endswith(CARS + ek), (g, k, n))
                        if ad:
                            self.assertIn(ad, _setting(p))
                        # Orta cümlesi ve Setting eki dışında her şey C2 metniyle aynı
                        c2 = h1.prompt(M, g, "C2" + f, None, k)
                        orta2 = "The tornado slams into the first harbor-front house and its whole front wall bursts apart."
                        self.assertEqual(p.replace(orta, orta2).replace(CARS + ek + ".", CARS + "."), c2)

    def test_no_bus_or_taxi(self):
        rx = re.compile(r"\b(?:bus|buses|taxis?)\b", re.IGNORECASE)
        for key, p in h1.combos(M, active_only=False):
            self.assertIsNone(rx.search(p), key)
        s = h1.build_scene(M, [], random.Random(1))   # Kie öncesi kapı da yakalar
        bad = {"prompt": s["prompt"] + " A taxi.", "story": s["story"], "style_suffix": s["style_suffix"]}
        self.assertTrue(any("yasak kelime: taxi" in x for x in h1.issues(s["structure"], bad)))

    def test_limits_and_overflow_never_selectable(self):
        combos = dict(h1.combos(M))
        for g in GEOS:
            for k in CAMS:
                for b in h1.active_beats(M):
                    p = h1.prompt(M, g, b, None, k)
                    self.assertEqual((g, b, None, k) in combos, len(p.split()) <= 230 and len(p) <= 1400, (g, b, k))
        self.assertEqual(len(combos), 130)   # 160 birleşimin 30'u sınırı aşıyor (rapor; Bahadır kararı bekliyor)

    def test_other_texts_unchanged(self):
        self.assertEqual(_sha([(k, p) for k, p in h1.combos(M) if k[1].startswith("C2")]), C2_SHA)
        self.assertEqual({m: _sha((k, p) for k, p in h1.combos(m, active_only=False)
                                  if (m, k[0]) != ("kul", h1.SEATTLE)) for m in h1.MODES if m != M}, DIGER_SHA)
        self.assertEqual({m for m in h1.MODES if h1.MODES[m].get("nesne_seyrek")}, {M})


class TestSecim(_Temiz):
    def _simule(self, seed, n, iptal=0.0, **kw):
        """n Onay; iptal olasılığıyla iptal edilir. Dönüş: (gönderilen beat'ler, bütün Onay'lar)."""
        rng, recs, onaylar = random.Random(seed), [], []
        for _ in range(n):
            tb = _onay(recs, rng, **kw)
            onaylar.append(tb)
            recs.append(_rec(tb["beat"], h1.CANCELLED if rng.random() < iptal else OK, geo=tb["geo"], cam=tb["camera"]))
        return [json.loads(r["eksenler"])["axes"]["beat"] for r in recs if r["status"] == OK], onaylar

    def _kurallar(self, sent):
        nesneler = [_nesne(b) for b in sent]
        dolu = [n for n in nesneler if n]
        for a, b in zip(dolu, dolu[1:]):   # araya nesnesiz orta (C2) girse de
            self.assertNotEqual(a, b)
        for i in range(len(nesneler) - 2):
            self.assertLessEqual(nesneler[i:i + 3].count("N_YELKEN"), 1)

    def test_simulation(self):
        """300 seçim (hepsi üretilir), 300 seçim (yarısı iptal), Seattle K2 menüsüyle 200 seçim."""
        for seed, n, iptal, kw in ((1, 300, 0.0, {}), (2, 300, 0.5, {}), (3, 200, 0.3, {"geo": "T10", "camera": "K2"})):
            with self.subTest(seed=seed):
                _clear()
                sent, onay = self._simule(seed, n, iptal, **kw)
                self._kurallar(sent)
                self.assertEqual({_nesne(b) for b in sent}, {None, *NESNE})   # hepsi geliyor
                for a, b in zip(onay, onay[1:]):
                    self.assertNotEqual(a["beat"].endswith("KILPAYI"), b["beat"].endswith("KILPAYI"))
                if kw:
                    self.assertEqual({(t["geo"], t["camera"]) for t in onay}, {("T10", "K2")})

    def test_reroll_is_not_stuck_on_one_mid(self):
        """27 Aralık: üç yeniden üretimin üçü de C_TEKNE. Aynı orta en fazla iki Onay üst üste; nesne de değişir."""
        recs = [_rec("C_TEKNE", surum="h1", geo="T3", cam="K1"), _rec("C2", surum="h1"),
                _rec("C_TEKNE+F_KILPAYI", h1.CANCELLED, "h2"), _rec("C_TEKNE", h1.CANCELLED, "h2"),
                _rec("C_TEKNE+F_KILPAYI", surum="h2")]
        for hist in (recs, recs + [_rec("C2"), _rec("C2+F_KILPAYI")]):
            for s in range(60):
                _clear()
                rng, son = random.Random(s), []
                for _ in range(6):   # hepsi iptal: geçmiş büyümez
                    tb = _onay(hist, rng, geo="T10", camera="K2")
                    self.assertEqual((tb["geo"], tb["camera"]), ("T10", "K2"))
                    son.append(tb["beat"])
                ortalar = [_nesne(b) is not None for b in son]
                for i in range(len(son) - 2):
                    self.assertGreater(len(set(ortalar[i:i + 3])), 1, son)

    def test_only_sent_productions_count(self):
        """İptal, onay bekleyen ve task'sız hata sayılmaz; üretilen, üretiliyor ve task'lı hata sayılır."""
        for status, extra, sayilir in ((OK, {}, True), ("Video Üretiliyor", {}, True), ("❌ Hata", {"task_id": "x"}, True),
                                       ("❌ Hata", {"task_id": ""}, False), (h1.CANCELLED, {}, False),
                                       ("✋ Onay Bekliyor", {}, False), ("Prompt Hazır", {}, False)):
            hist = h1.history([_rec("N_ARABA", **{"status": status}, **extra)], M)
            self.assertEqual(h1.nesne_yasak(M, hist), {"N_ARABA"} if sayilir else set(), (status, extra))

    def test_sailboat_rule_and_old_records(self):
        """Eski C_TEKNE kaydı yelkenli sayılır; yelkenli ancak iki başka nesneden sonra gelebilir."""
        H = lambda *b: h1.history([_rec(x, surum="h2" if x.startswith("C_TEKNE") else "h3") for x in b], M)   # noqa: E731
        self.assertEqual(h1.nesne_yasak(M, H("C_TEKNE+F_KILPAYI")), {"N_YELKEN"})
        self.assertEqual(h1.nesne_yasak(M, H("C_TEKNE", "N_ARABA", "C2")), {"N_YELKEN", "N_ARABA"})
        self.assertEqual(h1.nesne_yasak(M, H("C_TEKNE", "N_ARABA", "N_BALIKCI")), {"N_BALIKCI"})

    def test_record_carries_task_id(self):
        page = {"id": "a-b", "properties": {"Kie Task ID": {"rich_text": [{"plain_text": " t1 "}]}}}
        self.assertEqual(axes_record(page)["task_id"], "t1")
        self.assertEqual(axes_record({"id": "a", "properties": {}})["task_id"], "")

    def test_onay_and_axes_show_object(self):
        for s in range(30):
            _clear()
            sc = h1.build_scene(M, [_rec("C2"), _rec("C2+F_KILPAYI")], random.Random(s))
            tb = sc["structure"]["hat1"]
            self.assertEqual(json.loads(sc["axes_json"])["axes"]["nesne"], _nesne(tb["beat"]))
            if _nesne(tb["beat"]):
                self.assertIn(f"nesne: {_nesne(tb['beat'])}", tb["lines"])
            self.assertNotIn("koruma", tb["lines"])


if __name__ == "__main__":
    unittest.main()
