#!/usr/bin/env python3
"""
16 Ara 2026 (4), Bahadır: Hat 2 dolu hatası + Onay kapısı + sessiz hata yok + yağmur bombası pasif.

- Hat 2 / 🧊 DOLU · YEŞİL SUPERCELL: "Üretim başladı"dan sonra Onay gelmiyordu (bot.selection_label KeyError, produce()
  try bloğundan önce). Şimdi Onay gelir; Onay'da Dallas ve Reunion Tower geçer.
- ✋ Onay kapısı: Kie'ye istek tek noktadan (KieClient._create_task) gider; ✅ izni olmadan istek atılmaz.
- Akışta hata: Telegram'a "❌ Üretim durdu: <aşama> — <kısa hata>".
- 🌧 Yağmur bombası menüde yok (kod duruyor).

Gerçek Kie / GPT / Notion / Telegram çağrısı YOK: HTTP katmanı (httpx.AsyncClient) sahte, her POST sayılır.
"""
import asyncio
import os
import sys
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bot   # noqa: E402
import core.ates_tahliye as at   # noqa: E402
import core.hat1 as h1   # noqa: E402
import core.hat2 as h2   # noqa: E402
import core.hit_prompts as hp   # noqa: E402
import core.prompt_generator as pg   # noqa: E402
import core.prompt_sanitizer as ps   # noqa: E402
import core.yeni_kategoriler as yk   # noqa: E402
import main   # noqa: E402
from config import settings   # noqa: E402
from infrastructure import kie_client as kc   # noqa: E402

CHAT = 424242
MOTION = {"per_second": [2.0, 3.0], "opening_avg": 2.5, "rest_avg": 3.0, "opening_ratio": 0.8, "peak_second": 1}


class FakeHttp:
    """httpx.AsyncClient yerine: her POST (Kie createTask) kaydedilir; ağ yok."""

    def __init__(self):
        self.posts = []
        outer = self

        class _Resp:
            status_code = 200
            text = "{}"

            @staticmethod
            def json():
                return {"code": 200, "data": {"taskId": f"task-{len(outer.posts)}"}}

        class _Client:
            def __init__(self, *a, **k):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                return False

            async def post(self, url, json=None, headers=None):
                outer.posts.append({"url": url, "prompt": ((json or {}).get("input") or json or {}).get("prompt")})
                return _Resp()

            async def get(self, *a, **k):
                raise AssertionError("testte Kie GET (polling) beklenmiyor")
        self.client = _Client


def _tracker():
    t = MagicMock()
    t.page_id = "p"
    t.get_recent_history.return_value = []
    t.get_recent_beat1_verbs.return_value = []
    t.get_axes_records.return_value = []
    t.get_caption_context.return_value = {}
    return t


async def _no_gpt(*a, **k):
    raise AssertionError("testte GPT çağrısı")


async def _safe_preflight(prompt):
    return prompt, False, {"risk_score": 1, "risk_reasons": [], "preflight_passed": True, "attempts": 1}


def pipeline_patches(http: FakeHttp) -> list:
    """Pipeline gerçek (main.run_pipeline + gerçek KieClient + gerçek _create_task); yalnız dış uçlar sahte."""
    return [
        patch.object(settings, "IS_DRY_RUN", False), patch.object(settings, "YOUTUBE_ENABLED", False),
        patch.object(settings, "POLL_INITIAL_WAIT", 0),
        patch.object(main, "load_used_combos", return_value=[]),
        patch.object(main, "NotionTracker", side_effect=_tracker),
        patch.object(main, "download_video", MagicMock(return_value="v.mp4")),
        patch.object(main, "motion_profile", MagicMock(return_value=MOTION)),
        patch.object(main, "upload_to_youtube", AsyncMock()),
        patch.object(main, "cleanup_video"), patch.object(main, "new_archive_dir", return_value="arsiv-test"),
        patch.object(main, "write_meta"), patch.object(main, "save_video", return_value="arsiv-test/v.mp4"),
        patch.object(pg, "_call_gpt", _no_gpt),
        patch.object(ps, "gpt_preflight_check", _safe_preflight),
        patch.object(kc.httpx, "AsyncClient", http.client),
        patch.object(kc.KieClient, "get_credit", AsyncMock(return_value=100.0)),
        patch.object(kc.KieClient, "_poll_for_result", AsyncMock(return_value="https://cdn/v.mp4")),
    ]


class _Patched:
    def __init__(self, patches):
        self.patches = patches

    def __enter__(self):
        for p in self.patches:
            p.start()
        return self

    def __exit__(self, *a):
        for p in reversed(self.patches):
            p.stop()
        return False


def _update(data):
    u = MagicMock()
    u.effective_chat.id = CHAT
    u.callback_query.data = data
    u.callback_query.answer = AsyncMock()
    u.callback_query.edit_message_text = AsyncMock()
    u.callback_query.edit_message_reply_markup = AsyncMock()
    return u


def _context():
    c = MagicMock()
    c.bot_data = {"allowed_chat_id": CHAT, "cfg": bot.default_cfg()}
    c.bot.send_message = AsyncMock()
    c.bot.send_video = AsyncMock()
    return c


def _sent(ctx) -> list[str]:
    return [c.args[1] for c in ctx.bot.send_message.await_args_list]


class _Base(unittest.TestCase):
    def setUp(self):
        kc.revoke_all_approvals()
        self.addCleanup(kc.revoke_all_approvals)


def _last_h2_prompt() -> str:
    """16 Ara (5): Hat 2 v2 rastgele eksenli; son kurulan sahnenin prompt'u (süreç hafızası)."""
    last = h2._MEMORY["dolu_supercell"][-1]
    k, m, f = last["iskelet"].split("|")
    return h2.prompt("dolu_supercell", k, m, f, last["cografya"])


# ── 1) Hat 2 dolu yeşil supercell ──────────────────────────────────────────────────────────────────────────────────
class TestHat2DoluFlow(_Base):
    EVENT = h2.MODES["dolu_supercell"]["event"]

    def _press(self, answer: bool | None):
        """Telegram: ✅ Üret (uret:h2ok:h2d:G1:K1, 16 Ara (5) biçimi) → üretim; Onay mesajı gelince answer."""
        http, ctx = FakeHttp(), _context()
        upd = _update("uret:h2ok:h2d:G1:K1")

        async def go():
            task = asyncio.ensure_future(bot.on_callback(upd, ctx))
            if answer is not None:
                for _ in range(3000):
                    if ctx.bot_data.get("approvals"):
                        break
                    if task.done():
                        break
                    await asyncio.sleep(0.01)
                approvals = ctx.bot_data.get("approvals") or {}
                self.assertTrue(approvals, f"Onay mesajı gelmedi; giden: {_sent(ctx)}")
                tok = next(iter(approvals))
                await bot.on_callback(_update(f"uret:ap:{tok}:{'y' if answer else 'n'}"), ctx)
            await asyncio.wait_for(task, 60)

        with _Patched(pipeline_patches(http) + [patch.object(bot, "_production_lock", asyncio.Lock()),
                                                patch.object(bot, "deliver_video", AsyncMock()),
                                                patch.object(bot, "send_caption", AsyncMock())]):
            asyncio.run(go())
        return http, ctx, upd

    def test_label_no_keyerror(self):
        self.assertEqual(bot.selection_label(self.EVENT), "🆕 Hat 2 / 🧊 DOLU · YEŞİL SUPERCELL")
        self.assertEqual(bot.selection_label(h2.MODES["dolu_supercell"]["event_eski_16ara3"]),
                         "🆕 Hat 2 / 🧊 DOLU · YEŞİL SUPERCELL")
        self.assertEqual(bot.selection_label("Bilinmeyen olay"), "Bilinmeyen olay")   # KeyError yok

    def test_started_then_onay_with_dallas_and_reunion(self):
        http, ctx, upd = self._press(answer=False)
        started = upd.callback_query.edit_message_text.await_args_list[0].args[0]
        self.assertIn("🚀 Üretim başladı", started)
        self.assertIn("🧊 DOLU · YEŞİL SUPERCELL", started)
        onay = [t for t in _sent(ctx) if "Kie'ye gönderilsin mi?" in t]
        self.assertEqual(len(onay), 1, _sent(ctx))
        self.assertIn("Dallas", onay[0])
        self.assertIn("Reunion Tower", onay[0])
        self.assertNotIn("St. Louis", onay[0])
        self.assertNotIn("Gateway Arch", onay[0])
        self.assertIn(_last_h2_prompt(), onay[0])   # kurulan prompt Onay'da aynen
        self.assertEqual(http.posts, [])   # ❌ → Kie'ye istek yok
        self.assertTrue(any("İptal edildi" in t and "kredi harcanmadı" in t for t in _sent(ctx)))

    def test_approved_sends_exact_prompt_once(self):
        http, ctx, _ = self._press(answer=True)
        self.assertEqual(len(http.posts), 1, _sent(ctx))
        self.assertEqual(http.posts[0]["prompt"], _last_h2_prompt())
        self.assertTrue(any("TEST üretimi tamamlandı" in t for t in _sent(ctx)), _sent(ctx))

    def test_k1_camera_place_unchanged_from_4dd616f(self):
        # 16 Ara (5): K1 arka kapı yeri aynen; ortak cümleden yalnız "no person or face close to the camera" çıktı
        p = h2.build_scene("dolu_supercell", geo="G1", camera="K1")["prompt"]
        self.assertIn("downtown Dallas street", p)
        self.assertIn("Reunion Tower, a tall concrete tower topped by a lattice ball", p)
        self.assertIn(h2.DOLU_CAMERA.replace(", no person or face close to the camera", ""), p)
        self.assertIn("open rear door", p)
        self.assertIn("at chest height", p)
        import core.kamera_menu as km
        self.assertEqual(km.cameras("hat2:dolu_supercell"), ["K1", "K2"])   # 22 Ara (Bahadır): K3 araba ön cam kamerası pasif (CAMERAS_PASIF)


# ── 2) Onay kapısı (tek nokta: KieClient._create_task) ────────────────────────────────────────────────────────────
class TestApprovalGateUnit(_Base):
    CFG = kc.MODEL_CONFIG["bytedance/seedance-2-fast"]

    def _create(self, prompt, http):
        with patch.object(kc.httpx, "AsyncClient", http.client):
            return asyncio.run(kc.KieClient()._create_task(self.CFG, prompt, "9:16", 15, True, "480p"))

    def test_no_approval_rejected_and_logged(self):
        http = FakeHttp()
        with self.assertLogs("KieClient", level="ERROR") as logs:
            with self.assertRaises(kc.ApprovalMissingError):
                self._create("P1", http)
        self.assertEqual(http.posts, [])
        self.assertTrue(any("ONAY KAPISI" in m for m in logs.output))

    def test_approval_is_single_use_and_prompt_bound(self):
        http = FakeHttp()
        kc.grant_approval("P1")
        with self.assertRaises(kc.ApprovalMissingError):
            self._create("P2", http)   # başka prompt
        self.assertEqual(self._create("P1", http), "task-1")
        with self.assertRaises(kc.ApprovalMissingError):
            self._create("P1", http)   # tek kullanımlık
        self.assertEqual([p["prompt"] for p in http.posts], ["P1"])

    def test_create_video_without_before_submit_blocked(self):
        """Eski betik yolu (onay kancası yok) da kapıya takılır."""
        http = FakeHttp()
        with _Patched([patch.object(settings, "IS_DRY_RUN", False),
                       patch.object(ps, "gpt_preflight_check", _safe_preflight),
                       patch.object(kc.httpx, "AsyncClient", http.client)]):
            with self.assertRaises(kc.ApprovalMissingError):
                asyncio.run(kc.KieClient().create_video(model=settings.DEFAULT_MODEL, prompt="STORY",
                                                        style_suffix="STYLE"))
        self.assertEqual(http.posts, [])


def mode_cases() -> list[tuple[str, dict]]:
    """Menüdeki kod hikâyeli bütün aktif modlar (bot.produce çağrılarıyla aynı argümanlar)."""
    cases = [("hat2:dolu_supercell", {"domain": h2.DOMAIN, "event": h2.MODES["dolu_supercell"]["event"],
                                      "hat2": "dolu_supercell"})]
    cases += [(f"hat1:{m}", {"domain": h1.MODES[m]["domain"], "event": h1.MODES[m]["event"], "hat1": m})
              for m in h1.active_modes()]
    cases += [(f"yeni:{m}", {"domain": yk.DOMAIN, "event": yk.MODES[m]["event"], "yeni_kategori": m})
              for m in yk.active_modes()]
    cases += [(f"ates_tahliye:{k}", {"domain": at.DOMAIN, "event": at.MODES[k]["event"], "ates_tahliye": k})
              for k in at.MODES]
    cases += [("kasirga", {"domain": hp.KASIRGA_DOMAIN, "event": hp.KASIRGA_EVENT, "kasirga": True}),
              ("yer_yarilmasi", {"domain": hp.YER_YARILMASI_DOMAIN, "event": hp.YER_YARILMASI_EVENT,
                                 "yer_yarilmasi": True}),
              ("baraj", {"domain": hp.BARAJ_DOMAIN, "event": hp.BARAJ_EVENT, "baraj": True})]
    return cases


class _Rep(main.PipelineReporter):
    def __init__(self, needs: bool, answer: bool):
        self.needs_approval, self.answer, self.shown = needs, answer, []

    async def approve(self, info):
        self.shown.append(info["prompt"])
        if self.answer:   # bot.TelegramReporter gibi: ✅ → tek kullanımlık izin
            kc.grant_approval(info["prompt"])
        return self.answer


class TestEveryModeNeedsApproval(_Base):
    """Her mod: Onay ✅ olmadan Kie'ye (HTTP POST) istek gitmez; ✅ ile Onay'daki prompt birebir bir kez gider."""

    def _run(self, kw, rep):
        http = FakeHttp()
        with _Patched(pipeline_patches(http)):
            r = asyncio.run(main.run_pipeline(skip_upload=True, trigger="manual", mode="TEST", reporter=rep, **kw))
        return r, http

    def test_modes(self):
        cases = mode_cases()
        self.assertGreaterEqual(len(cases), 15)
        for name, kw in cases:
            with self.subTest(mod=name, durum="Onay hiç gösterilmedi"):
                kc.revoke_all_approvals()
                r, http = self._run(kw, _Rep(needs=False, answer=False))
                self.assertEqual(http.posts, [], name)
                self.assertFalse(r["success"])
                self.assertEqual(r.get("stage"), "Onay", r)
                self.assertFalse(r.get("credit_spent"))
                self.assertIn("Onay", r["error"])
            with self.subTest(mod=name, durum="❌"):
                kc.revoke_all_approvals()
                rep = _Rep(needs=True, answer=False)
                r, http = self._run(kw, rep)
                self.assertEqual(len(rep.shown), 1, r)
                self.assertEqual(http.posts, [], name)
                self.assertEqual(r.get("reason"), "cancelled")
            with self.subTest(mod=name, durum="✅"):
                kc.revoke_all_approvals()
                rep = _Rep(needs=True, answer=True)
                r, http = self._run(kw, rep)
                self.assertEqual([p["prompt"] for p in http.posts], rep.shown, r)
                self.assertEqual(len(http.posts), 1)

    def test_gpt_line_blocked_without_approval(self):
        """GPT'li normal hat (yapılandırılmış sel, test_zero_leak düzeneği): onay kancası yoksa Kie'ye istek yok."""
        import test_zero_leak as zl
        http = FakeHttp()

        async def real_create(*a):
            return await kc.KieClient._create_task(kc.KieClient(), *a)
        h = zl.Harness(create=AsyncMock(side_effect=real_create))
        with patch.object(kc.httpx, "AsyncClient", http.client):
            zl.setUpModule()
            try:
                h.run()
            finally:
                zl.tearDownModule()
        self.assertEqual(http.posts, [])
        self.assertFalse(h.result["success"])
        self.assertEqual(h.result.get("stage"), "Onay")


class TestTelegramApprovalForced(_Base):
    def test_reporter_always_asks(self):
        rep = bot.TelegramReporter(MagicMock(), CHAT, MagicMock(), {}, False, False)
        self.assertTrue(rep.needs_approval)
        self.assertTrue(bot.default_cfg("YAYIN")["approval"])
        self.assertTrue(bot.default_cfg("TEST")["approval"])

    def test_toggle_cannot_disable(self):
        ctx, upd = _context(), _update("uret:t:o")
        asyncio.run(bot.on_callback(upd, ctx))
        self.assertTrue(ctx.bot_data["cfg"]["approval"])
        self.assertIn("Onay zorunlu", upd.callback_query.edit_message_text.await_args.args[0])

    def test_approve_grants_only_after_yes(self):
        info = {"prompt": "PROMPT-X", "story": "s", "style_suffix": "y", "story_before_preflight": "s", "attempt": 1}
        for answer in (False, True):
            kc.revoke_all_approvals()

            async def go():
                approvals = {}
                b = MagicMock()
                b.send_message = AsyncMock()
                rep = bot.TelegramReporter(b, CHAT, asyncio.get_running_loop(), approvals, True, True, timeout=5)
                task = asyncio.ensure_future(asyncio.to_thread(asyncio.run, rep.approve(info)))
                while not approvals:
                    await asyncio.sleep(0.01)
                self.assertFalse(kc.consume_approval("PROMPT-X"))   # Onay mesajı gitti ama ✅ yok: izin yok
                next(iter(approvals.values())).set_result(answer)
                return await task
            self.assertEqual(asyncio.run(go()), answer)
            self.assertEqual(kc.consume_approval("PROMPT-X"), answer)


# ── 3) Sessiz hata yok ─────────────────────────────────────────────────────────────────────────────────────────────
class TestNoSilentError(_Base):
    def _produce(self, runner=None, extra=()):
        ctx = _context()
        patches = [patch.object(bot.pipeline, "run_pipeline", runner or AsyncMock())] + list(extra)
        with _Patched(patches):
            asyncio.run(bot.produce(ctx.bot, CHAT, h2.DOMAIN, h2.MODES["dolu_supercell"]["event"],
                                    cfg=bot.default_cfg(), bot_data={}, hat2="dolu_supercell"))
        return _sent(ctx)

    def test_prep_error_before_pipeline(self):
        """16 Ara 16:58'deki durum: pipeline'dan önceki hata da Telegram'a gider."""
        runner = AsyncMock()
        sent = self._produce(runner, [patch.object(bot, "selection_label", side_effect=KeyError("olay"))])
        runner.assert_not_awaited()
        self.assertEqual(len(sent), 1)
        self.assertTrue(sent[0].startswith("❌ Üretim durdu: hazırlık — KeyError"), sent)
        self.assertIn("Kredi harcanmadı.", sent[0])

    def test_pipeline_raises(self):
        sent = self._produce(AsyncMock(side_effect=RuntimeError("bozuk")))
        self.assertTrue(any(t.startswith("❌ Üretim durdu: ") and "RuntimeError: bozuk" in t
                            and "Kredi harcanmadı." in t for t in sent), sent)

    def test_stage_errors(self):
        for result, stage, credit in (
                ({"success": False, "error": "Hat 2 modu geçersiz", "stage": "senaryo"}, "senaryo", False),
                ({"success": False, "reason": "structure_check", "error": "kapı", "stage": "prompt kurma"},
                 "prompt kurma", False),
                ({"success": False, "error": "Onay ✅ olmadan Kie çağrısı reddedildi", "stage": "Onay"}, "Onay", False),
                ({"success": False, "error": "Kie AI createTask başarısız: 500", "stage": "Kie"}, "Kie", False),
                ({"success": False, "error": "indirilemedi", "stage": "indirme / teslim", "credit_spent": True},
                 "indirme / teslim", True),
                ({"success": False, "reason": "content_filter", "error": "ret"}, "Kie", False)):
            with self.subTest(stage=stage):
                sent = self._produce(AsyncMock(return_value=result))
                self.assertEqual(len(sent), 1, sent)
                self.assertTrue(sent[0].startswith(f"❌ Üretim durdu: {stage} — "), sent)
                self.assertEqual("Kredi harcanmadı." in sent[0], not credit)

    def test_pipeline_stage_from_real_flow(self):
        """Gerçek pipeline: senaryo aşamasında hata (Hat 2 modu geçersiz) → aşama 'senaryo', Kie'ye istek yok."""
        http = FakeHttp()
        with _Patched(pipeline_patches(http)):
            r = asyncio.run(main.run_pipeline(skip_upload=True, trigger="manual", mode="TEST",
                                              reporter=_Rep(True, False), domain=h2.DOMAIN, event="x", hat2="yok"))
        self.assertFalse(r["success"])
        self.assertEqual(r.get("stage"), "senaryo")
        self.assertFalse(r.get("credit_spent"))
        self.assertEqual(http.posts, [])

    def test_cancel_is_not_error(self):
        sent = self._produce(AsyncMock(return_value={"success": False, "reason": "cancelled", "stage": "Onay"}))
        self.assertEqual(sent, ["❌ İptal edildi. Kie'ye gönderilmedi, kredi harcanmadı."])


# ── 4) Yağmur bombası menüde yok ───────────────────────────────────────────────────────────────────────────────────
class TestYagmurPasif(unittest.TestCase):
    def test_not_in_menu(self):
        self.assertIn("yagmur_bombasi", yk.MODES_PASIF)
        self.assertIn("yagmur_bombasi", yk.MODES)   # kod duruyor
        self.assertNotIn("yagmur_bombasi", yk.active_modes())
        texts = [b.text for row in bot.yeni_mode_keyboard().inline_keyboard for b in row]
        self.assertFalse(any("Yağmur" in t or "🌧" in t for t in texts), texts)
        self.assertIsNone(yk.by_code(yk.MODES["yagmur_bombasi"]["code"]))   # menü kodu seçilemez

    def test_not_producible(self):
        import core.event_structure as es
        with self.assertRaises(es.StructureError):
            yk.build_scene("yagmur_bombasi")


if __name__ == "__main__":
    unittest.main()
