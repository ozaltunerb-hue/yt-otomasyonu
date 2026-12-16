"""
Kie Client — Seedance 2.0 + Veo 3.1 + Wan 2.6 Unified API Client.
Farklı modelleri aynı interface ile yönetir,
farklı endpoint ve payload yapılarını soyutlar.
"""
import hashlib
import json
import asyncio
import threading
import httpx
from config import settings
from logger import get_logger

log = get_logger("KieClient")

# ── İçerik filtresi hata sabitleri ──
_CONTENT_FILTER_KEYWORDS = (
    "sensitive information",
    "content filter",
    "safety filter",
    "content policy",
    "not allowed",
    "inappropriate",
    "violates",
    "nsfw",
)


# Güvenlik rewrite'ı başına en fazla aday sayısı (kalite kapısı geri bildirimiyle, TUR 21)
REWRITE_GATE_ATTEMPTS = 2


class ContentFilterError(Exception):
    """Kie AI içerik güvenliği filtresi tarafından reddedildi."""
    pass


class KieTimeoutError(RuntimeError):
    """Polling bütçesi doldu ama task Kie'de hâlâ sürüyor olabilir (TUR 29). task_id ile devam edilir
    (KieClient.wait_for_task / main.recover_pending_tasks); kayıt hata olarak kapatılmaz."""

    def __init__(self, message: str, task_id: str):
        super().__init__(message)
        self.task_id = task_id


class SubmissionCancelled(Exception):
    """before_submit kancası Kie çağrısını durdurdu (kullanıcı iptali, onay süresi, olay uyuşmazlığı).
    Kie'ye istek gitmez, kredi harcanmaz (TUR 29)."""


# ── ✋ ONAY KAPISI (16 Ara 2026 (4), Bahadır): Kie'ye hiçbir istek, Onay mesajı gösterilip ✅ basılmadan gitmez. Tek
# kontrol noktası ücretli createTask isteğini atan _create_task'tır (bütün modlar, Hat 1 / Hat 2 / 🆕 Yeni / şablon /
# /kayitli, tek veya çok kamera buradan geçer). Bot ✅'ten sonra Onay'da gösterilen prompt için tek kullanımlık bir
# izin verir (grant_approval); _create_task aynı prompt'un iznini tüketir. İzin yoksa istek atılmaz, loglanır ve
# ApprovalMissingError fırlar. Pipeline ayrı thread'de koştuğu için izinler süreç genelinde, kilitle tutulur.

_APPROVALS: dict[str, int] = {}
_APPROVALS_LOCK = threading.Lock()


class ApprovalMissingError(RuntimeError):
    """Onay ✅ olmadan Kie çağrısı denendi; istek atılmadı, kredi harcanmadı."""


def _prompt_key(prompt: str) -> str:
    return hashlib.sha256((prompt or "").encode("utf-8")).hexdigest()


def grant_approval(prompt: str) -> None:
    """Onay mesajında gösterilen ve ✅ ile onaylanan prompt için tek kullanımlık Kie izni."""
    key = _prompt_key(prompt)
    with _APPROVALS_LOCK:
        _APPROVALS[key] = _APPROVALS.get(key, 0) + 1


def consume_approval(prompt: str) -> bool:
    """İzin varsa tüketir (True); yoksa False."""
    key = _prompt_key(prompt)
    with _APPROVALS_LOCK:
        n = _APPROVALS.get(key, 0)
        if n <= 0:
            return False
        if n == 1:
            _APPROVALS.pop(key, None)
        else:
            _APPROVALS[key] = n - 1
        return True


def revoke_all_approvals() -> None:
    """Testler ve güvenlik için: bekleyen bütün izinleri siler."""
    with _APPROVALS_LOCK:
        _APPROVALS.clear()

MODEL_CONFIG = {
    "bytedance/seedance-2-fast": {
        "model_id": "bytedance/seedance-2-fast",
        "create_url": "/jobs/createTask",
        "poll_url": "/jobs/recordInfo",
        "uses_input_wrapper": True,
        "payload_style": "seedance",
    },
    "seedance-2-fast": {
        "model_id": "bytedance/seedance-2-fast",
        "create_url": "/jobs/createTask",
        "poll_url": "/jobs/recordInfo",
        "uses_input_wrapper": True,
        "payload_style": "seedance",
    },
    "seedance-2": {
        "model_id": "bytedance/seedance-2",
        "create_url": "/jobs/createTask",
        "poll_url": "/jobs/recordInfo",
        "uses_input_wrapper": True,
        "payload_style": "seedance",
    },
    "bytedance/seedance-2": {
        "model_id": "bytedance/seedance-2",
        "create_url": "/jobs/createTask",
        "poll_url": "/jobs/recordInfo",
        "uses_input_wrapper": True,
        "payload_style": "seedance",
    },
    "veo3.1": {
        "model_id": "veo3_fast",
        "create_url": "/veo/generate",
        "poll_url": "/veo/record-info",
        "uses_input_wrapper": False,  # Flat JSON
        "payload_style": "veo",
    },

    # ── A/B test alias'ları — DEFAULT_MODEL env var'ı bu isimlerle set edilebilir ──
    "seedance-2-mini": {
        "model_id": "bytedance/seedance-2-fast",
        "create_url": "/jobs/createTask",
        "poll_url": "/jobs/recordInfo",
        "uses_input_wrapper": True,
        "payload_style": "seedance",
    },
    "veo-3.1": {
        "model_id": "veo3_fast",
        "create_url": "/veo/generate",
        "poll_url": "/veo/record-info",
        "uses_input_wrapper": False,  # Flat JSON
        "payload_style": "veo",
    },

    # ── Wan 2.6 (Alibaba, via Kie AI) — docs.kie.ai/market/wan/2-6-text-to-video ──
    # Aynı createTask/recordInfo endpoint'lerini ve aynı state/resultJson.resultUrls
    # polling şemasını kullanır (Seedance ile aynı) — SADECE request body alanları
    # farklı: aspect_ratio / generate_audio / web_search YOK, duration STRING
    # ("5"|"10"|"15"), resolution sadece "720p"|"1080p" (480p desteklenmiyor).
    # Ses: API'de ayrı bir "audio" parametresi YOK — Wan 2.6 sesi modelin kendi
    # üretim sürecinin doğal/otomatik bir parçası olarak veriyor (native audio),
    # açıp kapatmak için gönderilecek bir alan dokümante edilmemiş.
    "wan-2.6": {
        "model_id": "wan/2-6-text-to-video",
        "create_url": "/jobs/createTask",
        "poll_url": "/jobs/recordInfo",
        "uses_input_wrapper": True,
        "payload_style": "wan",
    },
}

# Orientation → aspect_ratio mapping
ORIENTATION_MAP = {
    "portrait": "9:16",
    "landscape": "16:9",
}


class KieClient:
    """Seedance 2.0 + Veo 3.1 unified API client."""

    def __init__(self):
        self._base_url = settings.KIE_BASE_URL
        self._api_key = settings.KIE_API_KEY

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

    async def create_video(
        self,
        model: str,
        prompt: str,
        orientation: str = "portrait",
        duration: int = 10,
        audio: bool = True,
        resolution: str | None = None,
        progress_callback: callable = None,
        style_suffix: str = "",
        story_validator: callable = None,
        before_submit: callable = None,
        on_task_created: callable = None,
        story_rewriter: callable = None,
    ) -> str:
        """
        Tek bir video üretir — içerik güvenliği katmanlarıyla.

        Akış:
          1. GPT Pre-flight (~2s) — hikaye Kie'ye gitmeden değerlendirilir; başarısızsa PreflightError
          2. Kie içerik filtresi reddederse (ContentFilterError) GPT hikayeyi yeniden yazar (en fazla 2 kez)
          3. Hâlâ reddediliyorsa ya da rewrite başarısızsa ContentFilterError fırlar;
             main.py farklı senaryoyla tekrar dener. Model fallback yok.

        Args:
            model: MODEL_CONFIG anahtarı (örn. "bytedance/seedance-2-fast", "veo3.1")
            prompt: Video prompt'u
            orientation: "portrait" veya "landscape"
            duration: Saniye (4-15 arası, Seedance)
            audio: Ses üretimi
            resolution: None ise settings.DEFAULT_RESOLUTION (tek kaynak: config.py)
            style_suffix: Verilirse prompt = sadece hikaye; preflight/rewrite hikayeye uygulanır ve
                bu sabit stil eki (kamera + gerçekçilik) her denemede değişmeden eklenir (TUR 12).
                Boşsa eski davranış: prompt tam metin olarak işlenir.
            story_validator: Verilirse (prompt_generator.make_story_validator) preflight veya Kie retry
                rewrite'ından dönen hikaye aynı simplifier kapılarından geçer (C hariç); kalırsa geri
                bildirimle bir kez daha yazılır, yine kalırsa preflight'ta PreflightError(content),
                Kie retry'ında ContentFilterError (TUR 21). None ise kapı yok (eski davranış).
            before_submit: async (info) -> None. Her ücretli createTask'tan hemen önce çağrılır; info =
                {"story_before_preflight", "story", "style_suffix", "prompt", "preflight", "attempt"}.
                SubmissionCancelled / başka hata fırlatırsa Kie'ye istek gitmez (TUR 29: onay, olay denetimi).
            on_task_created: async (task_id, info) -> None. Task oluşunca, polling başlamadan önce çağrılır
                (TUR 29: task ID Notion'a ve meta.json'a restart'tan önce yazılsın).
            story_rewriter: async (reason) -> yeni hikâye. Yapılandırılmış olaylar (4 Eki): Kie içerik filtresi
                reddederse serbest metin yeniden yazıcı HİÇ kullanılmaz; bu kanca tek kez çağrılır, ikinci retta
                StructuredRejectError (akış durur, yeni senaryo denenmez). Preflight bu olaylarda danışmandır
                (10 Eki, Bahadır): riskli dese de hikâye değişmez ve akış durmaz; puan + sebep preflight
                meta'sında ("advisory", "risky") onay mesajına, Notion'a ve sonuç mesajına gider.

        Returns:
            str: Üretilen videonun CDN URL'si
        """
        if settings.IS_DRY_RUN:
            log.info(f"🧪 DRY-RUN: Mock video ({model}) üretiliyor...")
            await asyncio.sleep(2)
            return f"https://cdn.example.com/dry-run-{model}-mock.mp4"

        cfg = MODEL_CONFIG.get(model)
        if not cfg:
            raise ValueError(f"Bilinmeyen model: {model}. Geçerli: {list(MODEL_CONFIG.keys())}")
        resolution = resolution or settings.DEFAULT_RESOLUTION

        aspect_ratio = ORIENTATION_MAP.get(orientation, "9:16")

        # ════════════════════════════════════════════
        # KATMAN 1: GPT Pre-flight Check (~2s)
        # ════════════════════════════════════════════
        from core.prompt_sanitizer import gpt_preflight_check
        from core.creative_engine import join_story_and_style
        current_story, was_rewritten, preflight_meta = await gpt_preflight_check(prompt)
        rewrites_left = 1 if story_rewriter else 0

        if story_rewriter:
            # 10 Eki, Bahadır: yapılandırılmış hatta preflight danışmandır. Senaryo kodun ürettiği haliyle kalır
            # (preflight'ın yazdığı metin de bizim yeniden yazımımız da kullanılmaz), akış durmaz; karar ✋ Onay'da.
            # Preflight'ın kendisi çökerse (PreflightError) yukarıda zaten durulmuştur.
            current_story = prompt
            preflight_meta = {**preflight_meta, "advisory": True, "risky": was_rewritten, "rewritten": False}
            if was_rewritten:
                log.warning(f"⚠️ GPT Pre-flight riskli buldu (danışman, senaryo değişmedi): "
                            f"{preflight_meta.get('risk_score', '?')}/10 {preflight_meta.get('risk_reasons', [])}")
        elif was_rewritten:
            log.info(f"🛡️ GPT Pre-flight prompt'u yeniden yazdı (risk: {preflight_meta.get('risk_score', '?')}/10)")
            if story_validator:
                from core.prompt_sanitizer import PreflightError, PromptRewriteError
                reason = f"preflight risk {preflight_meta.get('risk_score', '?')}/10: {preflight_meta.get('risk_reasons', [])}"
                try:
                    current_story = await self._rewrite_with_gates(prompt, reason, story_validator,
                                                                   first_candidate=current_story)
                except PromptRewriteError as rwe:
                    raise PreflightError(f"Preflight rewrite kalite kapılarından geçmedi: {rwe}", "content") from rwe

        # Güvenlik telemetrisi kayıt
        self._last_preflight_meta = preflight_meta

        # ════════════════════════════════════════════
        # KATMAN 2+3: Content Filter Retry (GPT-Powered)
        # ════════════════════════════════════════════
        max_content_retries = 2
        last_rejection_reason = ""

        for content_attempt in range(max_content_retries + 1):
            current_prompt = join_story_and_style(current_story, style_suffix) if style_suffix else current_story
            info = {"story_before_preflight": prompt, "story": current_story, "style_suffix": style_suffix,
                    "prompt": current_prompt, "preflight": dict(preflight_meta or {}), "attempt": content_attempt + 1}
            try:
                # ── Ücretli çağrıdan önce son kanca: olay denetimi + kullanıcı onayı (TUR 29) ──
                if before_submit:
                    await before_submit(info)

                # ── Doğrulama: Seedance'a giden nihai prompt (stil kilidi dahil, sanitizer sonrası) ──
                log.info(f"📤 Kie'ye gönderilen nihai prompt ({len(current_prompt.split())} kelime): {current_prompt}")

                # ── Task oluştur ──
                task_id = await self._create_task(cfg, current_prompt, aspect_ratio, duration, audio, resolution)
                log.info(f"📋 Task oluşturuldu ({cfg['model_id']}): {task_id}")
                if on_task_created:
                    await on_task_created(task_id, info)

                # ── İlk bekleme ──
                initial_wait = settings.POLL_INITIAL_WAIT
                log.info(f"⏳ İlk bekleme: {initial_wait} saniye...")
                await asyncio.sleep(initial_wait)

                # ── Polling ──
                video_url = await self._poll_for_result(cfg, task_id, progress_callback)
                return video_url

            except ContentFilterError as cfe:
                last_rejection_reason = str(cfe)
                if story_rewriter:
                    from core.event_structure import StructuredRejectError
                    if not rewrites_left:
                        raise StructuredRejectError(f"Kie içerik filtresi yeniden yazımdan sonra da reddetti: {cfe}") from cfe
                    log.warning(f"⚠️ Kie içerik filtresi reddetti, yapılandırılmış yeniden yazım: {cfe}")
                    current_story = await story_rewriter(last_rejection_reason)
                    rewrites_left = 0
                    continue
                if content_attempt < max_content_retries:
                    log.warning(
                        f"⚠️ İçerik filtresi reddetti (deneme {content_attempt + 1}/{max_content_retries + 1}). "
                        f"GPT ile yeniden yazılacak..."
                    )
                    # ── GPT-Powered Retry Rewrite ──
                    from core.prompt_sanitizer import PromptRewriteError
                    try:
                        current_story = await self._rewrite_with_gates(current_story, last_rejection_reason,
                                                                       story_validator)
                    except PromptRewriteError as rwe:
                        # Sessiz yumuşatma yok: orijinal ret fırlar, main.py farklı senaryo dener
                        log.error(f"❌ Rewrite başarısız, retry iptal: {rwe}")
                        raise cfe from rwe
                    log.info(f"   ✏️ GPT rewrite sonucu: {current_story[:100]}...")
                else:
                    log.error(f"❌ İçerik filtresi {max_content_retries + 1} denemede de reddetti ({model}).")

                    # Başarısız olursa ContentFilterError fırlat → main.py yeni DeepMyster konusu seçer
                    raise cfe

    async def _rewrite_with_gates(self, story: str, reason: str, validator=None,
                                  first_candidate: str | None = None) -> str:
        """Güvenlik rewrite'ı + kalite kapıları (TUR 21). En fazla REWRITE_GATE_ATTEMPTS aday; kapıdan kalan
        adayın sebepleri bir sonraki rewrite'a geri bildirim olarak gider. Hiçbiri geçmezse PromptRewriteError.
        first_candidate: zaten üretilmiş ilk aday (preflight'ın kendi rewrite'ı) — ilk deneme sayılır."""
        from core.prompt_sanitizer import gpt_rewrite_rejected_prompt, PromptRewriteError
        candidate, feedback, failures = first_candidate, None, []
        for attempt in range(REWRITE_GATE_ATTEMPTS):
            if candidate is None:
                candidate = await gpt_rewrite_rejected_prompt(
                    original_prompt=story, rejection_reason=reason, feedback=feedback)
            issues = validator(candidate) if validator else []
            if not issues:
                return candidate
            failures = [m for m, _ in issues]
            log.warning(f"⚠️ Rewrite kalite kapısından geçmedi (deneme {attempt + 1}/{REWRITE_GATE_ATTEMPTS}): {failures}")
            feedback = [h for _, h in issues]
            candidate = None
        raise PromptRewriteError(f"Rewrite {REWRITE_GATE_ATTEMPTS} denemede kalite kapılarından geçmedi: {failures}")

    async def create_videos_batch(
        self,
        model: str,
        scenes: list[dict],
        orientation: str = "portrait",
        audio: bool = True,
        resolution: str | None = None,
        progress_callback: callable = None,
    ) -> list[str]:
        """
        Çoklu sahne üretimi — sıralı olarak üretir (paralel değil, rate limit'e uyar).

        Args:
            scenes: [{"prompt": "...", "duration": 10}, ...]

        Returns:
            list[str]: Video URL'leri listesi
        """
        video_urls = []
        total = len(scenes)

        for i, scene in enumerate(scenes, 1):
            log.info(f"🎬 Sahne {i}/{total} üretiliyor...")
            url = await self.create_video(
                model=model,
                prompt=scene["prompt"],
                orientation=orientation,
                duration=scene.get("duration", settings.DEFAULT_DURATION),
                audio=audio,
                resolution=resolution,
                progress_callback=progress_callback,
            )
            video_urls.append(url)
            log.info(f"✅ Sahne {i}/{total} tamamlandı: {url[:60]}...")

            # Sahneler arasında kısa bekleme (rate limit)
            if i < total:
                log.info("⏳ Sahneler arası 5s bekleme...")
                await asyncio.sleep(5)

        return video_urls

    async def _create_task(
        self,
        cfg: dict,
        prompt: str,
        aspect_ratio: str,
        duration: int,
        audio: bool,
        resolution: str,
    ) -> str:
        """Model'e göre doğru endpoint ve payload ile task oluşturur.
        16 Ara (4): ✋ Onay kapısı; bu prompt için ✅ izni yoksa istek atılmaz (ApprovalMissingError)."""
        if not consume_approval(prompt):
            log.error(f"⛔ ONAY KAPISI: Onay ✅ olmadan Kie çağrısı reddedildi, istek atılmadı, kredi harcanmadı "
                      f"({len((prompt or '').split())} kelime): {(prompt or '')[:120]}")
            raise ApprovalMissingError("Onay ✅ olmadan Kie çağrısı reddedildi (istek atılmadı)")
        url = f"{self._base_url}{cfg['create_url']}"
        payload_style = cfg.get("payload_style", "seedance" if cfg["uses_input_wrapper"] else "veo")

        if payload_style == "wan":
            # ── Wan 2.6 (docs.kie.ai/market/wan/2-6-text-to-video): input wrapper,
            # ama alan adları Seedance'tan farklı — aspect_ratio/generate_audio/
            # web_search yok, duration STRING, resolution sadece 720p/1080p.
            payload = {
                "model": cfg["model_id"],
                "input": {
                    "prompt": prompt,
                    "duration": str(duration),
                    "resolution": resolution,
                },
            }
        elif cfg["uses_input_wrapper"]:
            # ── Seedance 2.0: input wrapper ──
            payload = {
                "model": cfg["model_id"],
                "input": {
                    "prompt": prompt,
                    "aspect_ratio": aspect_ratio,
                    "resolution": resolution,
                    "duration": duration,
                    "generate_audio": audio,
                    "web_search": False,
                },
            }
        else:
            # ── Veo 3.1: flat JSON ──
            payload = {
                "model": cfg["model_id"],
                "prompt": prompt,
                "aspect_ratio": aspect_ratio,
                "mode": "TEXT_2_VIDEO",
            }

        log.info(f"🎬 {cfg['model_id']} task oluşturuluyor...")
        log.info(f"   Aspect: {aspect_ratio} | Duration: {duration}s | Audio: {audio}")

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(url, json=payload, headers=self._headers())

        if response.status_code != 200:
            log.error(f"❌ Task oluşturma başarısız: HTTP {response.status_code}")
            log.error(f"   Yanıt: {response.text[:300]}")
            raise RuntimeError(f"Kie AI createTask başarısız: {response.status_code} — {response.text[:300]}")

        data = response.json()

        # Hata kodu kontrolü
        code = data.get("code", 200)
        if code != 200:
            error_msg = data.get("msg", "Bilinmeyen hata")
            log.error(f"❌ Kie AI hata kodu: {code} — {error_msg}")
            raise RuntimeError(f"Kie AI hata: {code} — {error_msg}")

        task_id = data.get("data", {}).get("taskId")
        if not task_id:
            raise RuntimeError(f"Task ID alınamadı. Yanıt: {data}")

        return task_id

    async def _poll_for_result(self, cfg: dict, task_id: str, progress_callback: callable = None,
                               max_attempts: int | None = None) -> str:
        """Task durumunu sorgular ve video URL'sini döndürür.

        5xx ve JSON olmayan yanıt koşuyu düşürmez, deneme sayılıp tekrar sorulur (TUR 29): Kie task'ı
        sürerken istemcinin vazgeçmesi ücretli videoyu kaybettiriyordu. Bütçe dolunca KieTimeoutError
        (task_id taşır); task Kie'de sürüyor olabilir, wait_for_task ile devam edilir.
        """
        url = f"{self._base_url}{cfg['poll_url']}"
        interval = settings.POLL_INTERVAL
        max_attempts = max_attempts or settings.POLL_MAX_ATTEMPTS
        consecutive_429 = 0  # Exponential backoff sayacı

        async with httpx.AsyncClient(timeout=30) as client:
            for attempt in range(1, max_attempts + 1):
                try:
                    response = await client.get(
                        url,
                        params={"taskId": task_id},
                        headers=self._headers(),
                    )

                    if response.status_code == 429:
                        consecutive_429 += 1
                        wait_time = min(interval * (2 ** consecutive_429), 120)  # Max 120s
                        log.warning(f"⚠️ Rate limit! Exponential backoff: {wait_time}s (#{consecutive_429})...")
                        await asyncio.sleep(wait_time)
                        continue

                    # 429 olmayan başarılı yanıt → sayacı sıfırla
                    consecutive_429 = 0

                    if response.status_code >= 500:
                        log.warning(f"⚠️ Polling sunucu hatası HTTP {response.status_code} (deneme {attempt}/{max_attempts}), "
                                    f"task {task_id} sürüyor olabilir; tekrar sorulacak")
                        await asyncio.sleep(interval)
                        continue
                    try:
                        resp_data = response.json()
                    except ValueError:
                        log.warning(f"⚠️ Polling JSON olmayan yanıt HTTP {response.status_code} (deneme {attempt}/{max_attempts}): "
                                    f"{response.text[:120]!r}; tekrar sorulacak")
                        await asyncio.sleep(interval)
                        continue
                    data = resp_data.get("data") or {}
                    state = data.get("state", "unknown")

                    if state in ("success", "completed"):
                        video_url = self._extract_video_url(data)
                        if not video_url:
                            raise RuntimeError(f"Video URL bulunamadı. data: {data}")

                        log.info(f"✅ Video hazır! ({attempt} deneme)")
                        log.info(f"   URL: {video_url[:80]}...")
                        return video_url

                    elif state in ("failed", "fail"):
                        fail_msg = data.get("failMsg", "Bilinmeyen hata")
                        fail_lower = fail_msg.lower()

                        # İçerik filtresi mi yoksa başka bir hata mı?
                        if any(kw in fail_lower for kw in _CONTENT_FILTER_KEYWORDS):
                            log.warning(f"🛡️ İçerik filtresi reddetti: {fail_msg}")
                            raise ContentFilterError(f"İçerik filtresi: {fail_msg}")
                        else:
                            log.error(f"❌ Video üretimi başarısız: {fail_msg}")
                            raise RuntimeError(f"Video üretimi başarısız: {fail_msg}")

                    else:
                        msg_str = f"Durum: {state} ({attempt}/{max_attempts})"
                        log.info(f"   [{attempt}/{max_attempts}] Durum: {state}... ({interval}s sonra tekrar)")
                        if progress_callback:
                            try:
                                await progress_callback(msg_str)
                            except Exception as e:
                                log.debug(f"Progress callback hatası: {e}")
                        await asyncio.sleep(interval)

                except httpx.RequestError as e:
                    log.warning(f"⚠️ Polling ağ hatası (deneme {attempt}): {e}")
                    await asyncio.sleep(interval)

        raise KieTimeoutError(
            f"Video üretimi zaman aşımı! {max_attempts} deneme sonunda tamamlanmadı. Task ID: {task_id} "
            f"(Kie'de sürüyor olabilir, task ID ile devam edilecek)", task_id)

    async def wait_for_task(self, task_id: str, max_attempts: int | None = None, model: str | None = None) -> str:
        """Var olan bir task'ı beklemeye devam eder (zaman aşımı sonrası / restart kurtarma, TUR 29).
        Yeni ücretli çağrı yapmaz; sadece recordInfo sorar."""
        cfg = MODEL_CONFIG.get(model or settings.DEFAULT_MODEL) or MODEL_CONFIG["bytedance/seedance-2-fast"]
        return await self._poll_for_result(cfg, task_id, max_attempts=max_attempts)

    async def get_task(self, task_id: str, model: str | None = None) -> dict:
        """Tek recordInfo sorgusu (ücretsiz): {"state", "video_url", "fail_msg", "prompt"}. Hata fırlatabilir."""
        cfg = MODEL_CONFIG.get(model or settings.DEFAULT_MODEL) or MODEL_CONFIG["bytedance/seedance-2-fast"]
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(f"{self._base_url}{cfg['poll_url']}", params={"taskId": task_id},
                                        headers=self._headers())
        response.raise_for_status()
        data = response.json().get("data") or {}
        prompt = ""
        try:
            prompt = json.loads(json.loads(data.get("param") or "{}").get("input") or "{}").get("prompt", "")
        except (ValueError, TypeError, AttributeError):
            pass
        state = data.get("state", "unknown")
        return {"state": state, "fail_msg": data.get("failMsg", ""), "prompt": prompt,
                "video_url": self._extract_video_url(data) if state in ("success", "completed") else None}

    async def get_credit(self) -> float | None:
        """Kalan Kie kredisi (ücretsiz sorgu). Okunamazsa None: meta.json'da 'doğrulanamadı' olarak kalır."""
        if settings.IS_DRY_RUN:
            return None
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.get(f"{self._base_url}/chat/credit", headers=self._headers())
            response.raise_for_status()
            return response.json().get("data")
        except Exception as e:
            log.warning(f"⚠️ Kie kredisi okunamadı: {e}")
            return None

    def _extract_video_url(self, data: dict) -> str | None:
        """Farklı response formatlarından video URL'sini çıkarır."""
        # Veo formatı: doğrudan video_url
        if data.get("video_url"):
            return data["video_url"]

        # Seedance formatı: resultJson içinde
        result_json_str = data.get("resultJson", "{}")
        try:
            result_obj = json.loads(result_json_str) if isinstance(result_json_str, str) else result_json_str
        except json.JSONDecodeError:
            result_obj = {}

        if isinstance(result_obj, dict):
            urls = result_obj.get("resultUrls", [])
            if urls:
                return urls[0]
            if result_obj.get("resultUrl"):
                return result_obj["resultUrl"]
            if result_obj.get("url"):
                return result_obj["url"]

        # Genel fallback
        if data.get("resultUrls"):
            return data["resultUrls"][0]

        return None
