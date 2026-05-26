from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from app.models import ASRRequest, ASRResponse, ProviderInfo, TTSRequest, TTSResponse


class ProviderError(Exception):
    retryable = False


class RetryableProviderError(ProviderError):
    retryable = True


class ASRProvider(ABC):
    info: ProviderInfo

    @abstractmethod
    async def transcribe(self, request: ASRRequest) -> ASRResponse:
        raise NotImplementedError

    @abstractmethod
    def stream_transcribe(self, audio_stream: AsyncIterator[bytes]) -> AsyncIterator[dict[str, object]]:
        raise NotImplementedError

    async def health_check(self) -> bool:
        return True


class TTSProvider(ABC):
    info: ProviderInfo

    @abstractmethod
    async def synthesize(self, request: TTSRequest) -> TTSResponse:
        raise NotImplementedError

    @abstractmethod
    def stream_synthesize(self, text_stream: AsyncIterator[str]) -> AsyncIterator[bytes]:
        raise NotImplementedError

    async def health_check(self) -> bool:
        return True
