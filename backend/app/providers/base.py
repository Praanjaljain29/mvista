import enum
from abc import ABC, abstractmethod


class ProviderStatus(enum.Enum):
    NOT_CONFIGURED = "NOT_CONFIGURED"
    CONFIGURED = "CONFIGURED"
    ERROR = "ERROR"


class VideoUnderstandingProvider(ABC):
    @abstractmethod
    def analyze_video(self, video_path: str) -> dict:
        ...

    def get_status(self) -> ProviderStatus:
        return ProviderStatus.NOT_CONFIGURED


class FrameAnalysisProvider(ABC):
    @abstractmethod
    def analyze_frame(self, frame_path: str) -> dict:
        ...

    def get_status(self) -> ProviderStatus:
        return ProviderStatus.NOT_CONFIGURED


class TemporalUnderstandingProvider(ABC):
    @abstractmethod
    def analyze_temporal(self, video_path: str, start: float, end: float) -> dict:
        ...

    def get_status(self) -> ProviderStatus:
        return ProviderStatus.NOT_CONFIGURED


class MemoryExtractionProvider(ABC):
    @abstractmethod
    def extract_memory(self, video_path: str) -> dict:
        ...

    def get_status(self) -> ProviderStatus:
        return ProviderStatus.NOT_CONFIGURED


class CaptionProvider(ABC):
    @abstractmethod
    def generate_caption(self, frame_path: str) -> str:
        ...

    def get_status(self) -> ProviderStatus:
        return ProviderStatus.NOT_CONFIGURED


class AudioUnderstandingProvider(ABC):
    @abstractmethod
    def analyze_audio(self, audio_path: str) -> dict:
        ...

    def get_status(self) -> ProviderStatus:
        return ProviderStatus.NOT_CONFIGURED


class RetrievalProvider(ABC):
    @abstractmethod
    def retrieve(self, query: str, context: dict) -> list:
        ...

    def get_status(self) -> ProviderStatus:
        return ProviderStatus.NOT_CONFIGURED


class AgentProvider(ABC):
    @abstractmethod
    def run_agent(self, query: str, context: dict) -> dict:
        ...

    def get_status(self) -> ProviderStatus:
        return ProviderStatus.NOT_CONFIGURED


class LanguageModelProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, context: dict) -> str:
        ...

    def get_status(self) -> ProviderStatus:
        return ProviderStatus.NOT_CONFIGURED
