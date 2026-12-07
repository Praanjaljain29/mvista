from app.providers.base import (
    AgentProvider,
    AudioUnderstandingProvider,
    CaptionProvider,
    FrameAnalysisProvider,
    LanguageModelProvider,
    MemoryExtractionProvider,
    ProviderStatus,
    RetrievalProvider,
    TemporalUnderstandingProvider,
    VideoUnderstandingProvider,
)

# NOTE: concrete implementation imports are done inside register_ai_providers()
# to keep them lazy — they are never imported at module load time.


# ── Minimal concrete stubs (no-op implementations) ──────────────────────────


class _StubVideoUnderstanding(VideoUnderstandingProvider):
    def analyze_video(self, video_path: str) -> dict:
        return {}


class _StubFrameAnalysis(FrameAnalysisProvider):
    def analyze_frame(self, frame_path: str) -> dict:
        return {}


class _StubTemporalUnderstanding(TemporalUnderstandingProvider):
    def analyze_temporal(self, video_path: str, start: float, end: float) -> dict:
        return {}


class _StubMemoryExtraction(MemoryExtractionProvider):
    def extract_memory(self, video_path: str) -> dict:
        return {}


class _StubCaption(CaptionProvider):
    def generate_caption(self, frame_path: str) -> str:
        return ""


class _StubAudioUnderstanding(AudioUnderstandingProvider):
    def analyze_audio(self, audio_path: str) -> dict:
        return {}


class _StubRetrieval(RetrievalProvider):
    def retrieve(self, query: str, context: dict) -> list:
        return []


class _StubAgent(AgentProvider):
    def run_agent(self, query: str, context: dict) -> dict:
        return {}


class _StubLanguageModel(LanguageModelProvider):
    def generate(self, prompt: str, context: dict) -> str:
        return ""


# ── Registry ────────────────────────────────────────────────────────────────


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, object] = {}

    def register(self, name: str, provider: object) -> None:
        self._providers[name] = provider

    def get(self, name: str) -> object | None:
        return self._providers.get(name)

    def get_all_statuses(self) -> list[dict]:
        result = []
        for name, provider in self._providers.items():
            status: ProviderStatus = provider.get_status()  # type: ignore[attr-defined]
            result.append(
                {
                    "name": name,
                    "status": status.value,
                    "description": f"{name} provider",
                }
            )
        return result


# ── Module-level singleton with all 9 stubs registered ───────────────────────

registry = ProviderRegistry()
registry.register("video_understanding", _StubVideoUnderstanding())
registry.register("frame_analysis", _StubFrameAnalysis())
registry.register("temporal_understanding", _StubTemporalUnderstanding())
registry.register("memory_extraction", _StubMemoryExtraction())
registry.register("caption", _StubCaption())
registry.register("audio_understanding", _StubAudioUnderstanding())
registry.register("retrieval", _StubRetrieval())
registry.register("agent", _StubAgent())
registry.register("language_model", _StubLanguageModel())


# ── Concrete provider registration ───────────────────────────────────────────


def register_ai_providers(settings) -> None:
    """Replace stub registrations with concrete ML-backed providers.

    Called once at application startup (via FastAPI lifespan).  Each concrete
    provider is lazy — it does not load any model weights here; it only
    captures the settings it needs and loads on first use.

    If a checkpoint file is absent the provider's get_status() returns
    NOT_CONFIGURED and the application continues normally.
    """
    from app.providers.implementations.caption_provider import BLIPCaptionProvider
    from app.providers.implementations.language_provider import QwenLanguageProvider
    from app.providers.implementations.memory_extraction_provider import (
        VistaMemoryExtractionProvider,
    )
    from app.providers.implementations.retrieval_provider import HybridRetrievalProvider
    from app.providers.implementations.temporal_provider import (
        VistaTemporalEncoderProvider,
    )
    from app.providers.implementations.visual_provider import VistaVisualEncoderProvider

    registry.register("frame_analysis", VistaVisualEncoderProvider(settings))
    registry.register("temporal_understanding", VistaTemporalEncoderProvider(settings))
    registry.register("caption", BLIPCaptionProvider(settings))
    registry.register("language_model", QwenLanguageProvider(settings))
    registry.register("retrieval", HybridRetrievalProvider(settings))
    registry.register("memory_extraction", VistaMemoryExtractionProvider(settings))
    # 'video_understanding' intentionally stays as the no-op stub: the
    # experimental SmolVLM2 provider must never be the default video
    # query model. It is registered separately (only when enabled) under
    # 'smolvlm2_experimental'.
    from app.providers.smolvlm2_registration import register_smolvlm2

    register_smolvlm2(registry, settings)
