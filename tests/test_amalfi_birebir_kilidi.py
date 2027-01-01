"""🔒 KİLİT (26 Ara 2026, Bahadır): heyelan Amalfi (L10) = 11 Ara'da üretilip 15 Ara'da paylaşılan Rio promptu birebir.
Metinler burada koddan bağımsız, elle yazılı: tek harf değişirse kırmızı. Kırmızıysa kod düzeltilir; bu dosya yalnız
Bahadır açıkça isterse değişir. 1 Oca 2027 (Bahadır onayı): ilk cümle ve ikinci cümlenin başı yeni ("already churns down
the main street right below the camera", "already sprint toward the camera"). Kaynak: Notion 433d048d-625e-8139-9d05-e8d0a32a153a (commit 5ccff3b)."""
import unittest

import core.hat1 as h1

RIO_11ARA = (
    "A massive brown torrent bursts through a drenched Rio de Janeiro hillside neighborhood of brick houses below the Christ the Redeemer statue, instantly transforming the main street into a churning river. "
    "Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked school bus, chaos still unfolding. "
    "Handheld footage shot by a person standing on the high steps at the edge of the village square, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. "
    "Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. "
    "Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags. "
    "The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. "
    "No person or face close to the camera; all people stay at middle or far distance. "
    "The Christ the Redeemer statue stays standing and untouched in the background.")
AMALFI_K1 = (
    "A massive brown torrent already churns down the main street right below the camera in a drenched hillside neighborhood of Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above the sea, below a church with a majolica-tiled dome. "
    "Seven villagers already sprint toward the camera as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked city bus, chaos still unfolding. "
    "Handheld footage shot by a person standing on the high steps at the edge of the village square, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. "
    "Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. "
    "Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags. "
    "The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. "
    "No person or face close to the camera; all people stay at middle or far distance. "
    "Positano's majolica-tiled church dome stays standing and untouched in the background.")
AMALFI_K2 = (
    "A massive brown torrent already churns down the main street right below the camera in a drenched hillside neighborhood of Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above the sea, below a church with a majolica-tiled dome. "
    "Seven villagers already sprint toward the camera as the wall of mud, logs, and rocks slams into houses, ripping through fences and sweeping away a parked city bus, chaos still unfolding. "
    "Handheld footage shot by a person standing on the balcony of a house on the opposite corner of the village square, at the same height, high vantage, normal lens; slight hand shake, the camera never pans, turns or follows; no zoom, no cuts. "
    "Bystanders wear civilian clothes, never hi-vis PPE on civilians; emergency responders wear service uniforms. "
    "Raw natural light matching the weather, never glossy or CGI; no white hazmat suits. No readable signs, text or flags. "
    "The mudflow is thick, dark brown mud with rocks and logs, heavy and slow-rolling, never ocean-like waves or white foam. "
    "No person or face close to the camera; all people stay at middle or far distance. "
    "Positano's majolica-tiled church dome stays standing and untouched in the background.")
# 26 Ara'daki 3 değişiklik + 1 Oca 2027 açılışı (eski, yeni), metindeki sırayla
DEGISIKLIKLER = [
    ("A massive brown torrent bursts through a drenched Rio de Janeiro hillside neighborhood of brick houses below the "
     "Christ the Redeemer statue, instantly transforming the main street into a churning river.",
     "A massive brown torrent already churns down the main street right below the camera in a drenched hillside "
     "neighborhood of Positano on the Amalfi Coast, Italy, pastel-coloured houses stacked up the steep cliffside above "
     "the sea, below a church with a majolica-tiled dome."),
    ("Seven villagers, caught unaware, sprint desperately towards higher ground as the wall of mud",
     "Seven villagers already sprint toward the camera as the wall of mud"),
    ("a parked school bus", "a parked city bus"),
    ("The Christ the Redeemer statue stays standing and untouched in the background.",
     "Positano's majolica-tiled church dome stays standing and untouched in the background."),
]
KAMERA_K1 = "on the high steps at the edge of the village square"
KAMERA_K2 = "on the balcony of a house on the opposite corner of the village square, at the same height"


def farklar(eski: str, yeni: str, parcalar: list) -> list:
    """İki metni parçaların arasındaki ortak bölümlerden hizalar; ortak bölümlerin bayt bayt aynı olması şart."""
    out, i, j = [], 0, 0
    for a, b in parcalar:
        x, y = eski.index(a, i), yeni.index(b, j)
        if eski[i:x] != yeni[j:y]:
            raise AssertionError(f"fazladan fark: {eski[i:x]!r} != {yeni[j:y]!r}")
        out.append((a, b))
        i, j = x + len(a), y + len(b)
    if eski[i:] != yeni[j:]:
        raise AssertionError(f"fazladan fark (son): {eski[i:]!r} != {yeni[j:]!r}")
    return out


class TestAmalfiKilidi(unittest.TestCase):
    maxDiff = None

    def test_reference_is_the_shared_prompt(self):
        self.assertEqual((len(RIO_11ARA.split()), len(RIO_11ARA)), (182, 1125))   # Notion kaydındaki sayılar
        self.assertEqual(h1.HIT_RIO_11ARA, RIO_11ARA)

    def test_full_prompts_locked(self):
        for cam, want in (("K1", AMALFI_K1), ("K2", AMALFI_K2)):
            self.assertEqual(h1.prompt("heyelan", "L10", "F_HIT", "city bus", cam), want)
            sc = h1.build_scene("heyelan", [], geo="L10", camera=cam)   # Kie'ye giden metin
            self.assertEqual(sc["prompt"], want)
            self.assertEqual(h1.issues(sc["structure"], sc), [])

    def test_k1_differs_from_rio_only_in_listed_parts(self):
        p = h1.prompt("heyelan", "L10", "F_HIT", "city bus", "K1")
        self.assertEqual(farklar(RIO_11ARA, p, DEGISIKLIKLER), DEGISIKLIKLER)
        for a, b in DEGISIKLIKLER:
            self.assertEqual((RIO_11ARA.count(a), p.count(b), p.count(a)), (1, 1, 0))

    def test_k2_differs_from_k1_only_in_camera(self):
        self.assertEqual(farklar(AMALFI_K1, h1.prompt("heyelan", "L10", "F_HIT", "city bus", "K2"),
                                 [(KAMERA_K1, KAMERA_K2)]), [(KAMERA_K1, KAMERA_K2)])

    def test_later_additions_absent(self):
        for cam in ("K1", "K2"):
            p = h1.prompt("heyelan", "L10", "F_HIT", "city bus", cam)
            for x in ("Real time", "Nonstop action", "full speed", "clearly recognizable", "Rio", "Redeemer", "school"):
                self.assertNotIn(x, p)


if __name__ == "__main__":
    unittest.main()
