#!/usr/bin/env python3
"""
27 Ara 2026, Bahadır: 🌉 köprü menüsünde 🗼 Paris · Bir-Hakeim (Hat 2), tek hikâye, prompt talimattan birebir.

TALIMAT metni burada elle yazılıdır (koddan okunmaz): Kie'ye giden metin buna bayt bayt eşit olmalı.
Gerçek Kie / GPT / Notion / Telegram çağrısı YOK (test_hat2_onay_16ara4 düzeneği: HTTP sahte, her POST sayılır).
"""
import asyncio
import hashlib
import json
import os
import sys
import unittest
from unittest.mock import AsyncMock, patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bot   # noqa: E402
import core.acilis_kapisi as ak   # noqa: E402
import core.dolu_sahne as ds   # noqa: E402
import core.hat2 as h2   # noqa: E402
import core.kopru_paris as kp   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
from test_kul_seattle_1oca import kul_washington   # noqa: E402  (1 Oca 2027: kül'de yalnız Washington -> Seattle değişti)
import main   # noqa: E402
import test_hat2_onay_16ara4 as onay   # noqa: E402
from infrastructure import kie_client as kc   # noqa: E402

TALIMAT = (
    '0-4s: The Seine is already over its banks, brown floodwater crashing against the Bir-Hakeim bridge piers '
    'and pouring across the road below the camera. A loose tour boat is already being swept toward the bridge, '
    'a metro train is crossing the upper viaduct, and eight people already run along the flooded quay toward '
    'the camera, away from the river, nobody standing still, nobody on the bridge. 4-9s: The tour '
    'boat slams sideways into a pier and the whole bridge shudders, water bursting up over the lower deck. '
    '9-15s: One span of the bridge breaks and drops into the river, the metro rails above it bending, the '
    'empty train left hanging at the broken edge. Handheld footage filmed from an upper-floor balcony of a '
    'Passy apartment building at the end of the bridge, looking diagonally across the bridge; slight hand '
    'shake, the camera never pans, turns or follows; one continuous shot, no zoom, no cuts, no person or face '
    'close to the camera. Setting: Paris, cars stranded in the floodwater. The floodwater is heavy brown '
    'river water, never ocean waves. Ordinary civilians in everyday clothes, natural light, never CGI, no '
    'readable signs or text. Everything moves in real time, people run at full speed. The Eiffel Tower stands '
    'close and large right behind the bridge, clearly recognizable, standing and untouched. Nonstop action '
    'from the first frame to the last.')
# 31 Ara (Bahadır): yalnız açılış hızlandı. Önceki açılış ve önceki promptun (229 / 1361) özeti: geri konunca aynı çıkar
ACILIS_27ARA = (
    'The Seine is already over its banks, brown floodwater foaming against the stone piers of the Bir-Hakeim bridge and '
    'pouring across the riverside road below the camera. A tour boat torn loose drifts toward the bridge, a metro train '
    'stands on the upper viaduct, and eight people run along the flooded quay toward the camera, away from the river, '
    'nobody standing still, nobody on the bridge.')
PRE_31ARA_SHA = "8500b41d82fb6ccd052c33008bf155db28b56a0cd7098d6678979f9934fcdc84"
KW = {"domain": kp.DOMAIN, "event": kp.EVENT, "hat2": kp.MOD}
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "pre_paris_27ara.json")


def _cb(kb):
    return [(b.text, b.callback_data) for r in kb.inline_keyboard for b in r]


class TestMetin(unittest.TestCase):
    def test_exact_and_limits(self):
        self.assertEqual(kp.PROMPT, TALIMAT)
        self.assertEqual((len(kp.PROMPT.split()), len(kp.PROMPT)), (228, 1360))
        for _ in range(3):   # seçim yok: hep aynı metin; menüden gelen coğrafya/kamera etkisiz
            self.assertEqual(h2.build_scene(kp.MOD, None, geo="G1", camera="K1")["prompt"], TALIMAT)

    def test_fast_opening_31ara(self):
        import core.prompt_generator as pg
        op = ak.opening_of(kp.PROMPT)
        for x in ("crashing against", "already being swept", "is crossing the upper viaduct", "already run",
                  "nobody standing still", "nobody on the bridge", "away from the river"):
            self.assertIn(x, op)
        for x in ("drifts", "stands on", "foaming"):
            self.assertNotIn(x, op)
        self.assertEqual(pg.event_fidelity_issues(kp.EVENT, kp.STORY), [])
        eski = kp.PROMPT.replace(op, ACILIS_27ARA)   # açılış dışında bayt bayt aynı
        self.assertEqual(hashlib.sha256(eski.encode("utf-8")).hexdigest(), PRE_31ARA_SHA)

    def test_gate_rejects_any_change(self):
        sc = h2.build_scene(kp.MOD)
        info = {"prompt": sc["prompt"], "story": sc["story"], "style_suffix": sc["style_suffix"]}
        self.assertEqual(h2.issues(sc["structure"], info), [])
        for a, b in (("eight people", "nine people"), ("cars", "a bus"), ("text.", "text. Extra.")):
            self.assertTrue(h2.issues(sc["structure"], {**info, "prompt": TALIMAT.replace(a, b)}))

    def test_contact_exception_only_here(self):
        op = ak.opening_of(TALIMAT)
        self.assertEqual(ak.contact_issues(op, kp.VIEW_KEY), [])
        for other in (None, "yeni:nehir_kopru", "yeni:falez", "hat2:dolu_supercell"):
            self.assertTrue(ak.contact_issues(op, other), other)
        self.assertTrue(ak.contact_issues("The river is calm.", kp.VIEW_KEY))   # istisna yalnız birebir cümle
        self.assertEqual(list(ak.CONTACT_ISTISNA_MOD), [kp.VIEW_KEY])


class TestMenu(unittest.TestCase):
    def test_button_under_bridge_modes(self):
        eski, yeni = _cb(bot.yeni_geo_keyboard("nehir_kopru")), _cb(bot.yeni_geo_menu("nehir_kopru"))
        self.assertEqual(yeni, eski[:-1] + [("🗼 Paris · Bir-Hakeim (Hat 2)", "uret:pb")] + eski[-1:])
        for mod in yk.active_modes():
            if mod != "nehir_kopru":
                self.assertEqual(_cb(bot.yeni_geo_menu(mod)), _cb(bot.yeni_geo_keyboard(mod)))
        self.assertNotIn(kp.MOD, h2.active_modes())   # 🆕 Hat 2 menüsü aynen
        self.assertEqual(bot.selection_label(kp.EVENT), kp.BUTTON)

    def test_flow_no_geo_or_camera_question(self):
        upd = onay._update("uret:ykm:" + yk.MODES["nehir_kopru"]["code"])
        asyncio.run(bot.on_callback(upd, onay._context()))
        kb = upd.callback_query.edit_message_text.await_args.kwargs["reply_markup"]
        self.assertIn("uret:pb", [c for _, c in _cb(kb)])
        upd = onay._update("uret:pb")
        asyncio.run(bot.on_callback(upd, onay._context()))
        call = upd.callback_query.edit_message_text.await_args
        self.assertEqual([c for _, c in _cb(call.kwargs["reply_markup"])], ["uret:pbok", "uret:x"])
        self.assertIn("228", call.args[0])


class TestOnayVeKie(onay._Base):
    def _press(self, answer):
        """Telegram: ✅ Üret (uret:pbok) → Onay mesajı → ✅ / ❌. Onay kapalı ayarla bile Onay sorulur."""
        http, ctx = onay.FakeHttp(), onay._context()
        ctx.bot_data["cfg"] = {**bot.default_cfg(), "approval": False}
        before = []

        async def go():
            task = asyncio.ensure_future(bot.on_callback(onay._update("uret:pbok"), ctx))
            for _ in range(3000):
                if ctx.bot_data.get("approvals") or task.done():
                    break
                await asyncio.sleep(0.01)
            tok = next(iter(ctx.bot_data["approvals"]))
            await asyncio.sleep(0.05)
            before.extend(http.posts)
            await bot.on_callback(onay._update(f"uret:ap:{tok}:{'y' if answer else 'n'}"), ctx)
            await asyncio.wait_for(task, 60)

        with onay._Patched(onay.pipeline_patches(http) + [patch.object(bot, "_production_lock", asyncio.Lock()),
                                                          patch.object(bot, "deliver_video", AsyncMock()),
                                                          patch.object(bot, "send_caption", AsyncMock())]):
            asyncio.run(go())
        self.assertEqual(before, [])   # Onay beklerken Kie'ye istek yok
        return http, onay._sent(ctx)

    def test_cancel_sends_nothing_and_onay_content(self):
        http, sent = self._press(False)
        self.assertEqual(http.posts, [])
        msg = [t for t in sent if "Kie'ye gönderilsin mi?" in t]
        self.assertEqual(len(msg), 1, sent)
        self.assertIn(TALIMAT, msg[0])
        self.assertIn("Kelime: 228 (en fazla 230) · karakter: 1360 (en fazla 1400)", msg[0])
        self.assertIn(bot.credit_line(100.0), msg[0])
        self.assertNotIn("Açılış uyarısı", msg[0])

    def test_approved_sends_exact_text_once(self):
        http, sent = self._press(True)
        self.assertEqual([p["prompt"] for p in http.posts], [TALIMAT], sent)

    def test_no_approval_no_request(self):
        for needs in (False, True):
            http = onay.FakeHttp()
            with onay._Patched(onay.pipeline_patches(http)):
                r = asyncio.run(main.run_pipeline(skip_upload=True, trigger="manual", mode="TEST",
                                                  reporter=onay._Rep(needs, False), **KW))
            self.assertEqual(http.posts, [])
            self.assertFalse(r["success"])
            self.assertFalse(r.get("credit_spent"))

    def test_kie_reject_never_rewrites(self):
        import core.creative_pipeline as cp
        st = h2.build_scene(kp.MOD)["structure"]
        self.assertEqual(st["hat2"]["story"], kp.STORY)
        self.assertEqual(cp.submit_issues(st, {"prompt": TALIMAT, "story": kp.STORY, "style_suffix": kp.TAIL}), [])


class TestDigerModlar(unittest.TestCase):
    @kul_washington()
    def test_all_other_modes_byte_identical(self):
        """1626295'teki (bu moddan önceki) bütün aktif modların bütün birleşimleri: sayı + özet aynı (köprü, altın
        kilitler, Amalfi, hortum dahil)."""
        with open(FIXTURE, encoding="utf-8") as f:
            want = json.load(f)
        got = {}
        for v in ds.all_views():
            h, n = hashlib.sha256(), 0
            for k, p in v["prompts"]():
                h.update((repr(k) + p).encode())
                n += 1
            got[v["key"]] = [n, h.hexdigest()]
        self.assertEqual(got, want)
        for key in ("yeni:nehir_kopru", "hat1:ates", "hat1:sel", "hat1:heyelan", "hat1:hortum"):
            self.assertIn(key, want)


if __name__ == "__main__":
    unittest.main()
