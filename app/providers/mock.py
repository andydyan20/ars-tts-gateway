import asyncio
import base64
import time
from collections.abc import AsyncIterator

from app.models import ASRRequest, ASRResponse, ProviderInfo, ProviderKind, TTSRequest, TTSResponse
from app.providers.base import ASRProvider, TTSProvider


class MockASRProvider(ASRProvider):
    def __init__(self, name: str = "mock-asr", priority: int = 10) -> None:
        self.info = ProviderInfo(
            name=name,
            kind=ProviderKind.asr,
            supports_streaming=True,
            languages=["vi", "en"],
            priority=priority,
        )

    async def transcribe(self, request: ASRRequest) -> ASRResponse:
        started = time.perf_counter()
        await asyncio.sleep(0.05)
        text = f"mock transcript for {request.language}"
        return ASRResponse(
            provider=self.info.name,
            text=text,
            language=request.language,
            latency_ms=int((time.perf_counter() - started) * 1000),
        )

    async def stream_transcribe(self, audio_stream: AsyncIterator[bytes]) -> AsyncIterator[dict[str, object]]:
        total_bytes = 0
        chunk_count = 0
        async for chunk in audio_stream:
            total_bytes += len(chunk)
            chunk_count += 1
            if chunk_count % 5 == 0:
                yield {
                    "type": "partial",
                    "provider": self.info.name,
                    "text": f"received {total_bytes} bytes",
                }
        yield {
            "type": "final",
            "provider": self.info.name,
            "text": f"final transcript from {total_bytes} bytes",
        }


class MockTTSProvider(TTSProvider):
    def __init__(self, name: str = "mock-tts", priority: int = 10) -> None:
        self.info = ProviderInfo(
            name=name,
            kind=ProviderKind.tts,
            supports_streaming=True,
            languages=["vi", "en"],
            priority=priority,
        )

    async def synthesize(self, request: TTSRequest) -> TTSResponse:
        started = time.perf_counter()
        await asyncio.sleep(0.05)
        fake_audio = f"AUDIO:{request.voice}:{request.text}".encode()
        return TTSResponse(
            provider=self.info.name,
            audio_base64=base64.b64encode(fake_audio).decode(),
            audio_format=request.audio_format,
            latency_ms=int((time.perf_counter() - started) * 1000),
        )

    async def stream_synthesize(self, text_stream: AsyncIterator[str]) -> AsyncIterator[bytes]:
        async for text in text_stream:
            for word in text.split():
                await asyncio.sleep(0.02)
                yield f"AUDIO_CHUNK:{word}".encode()
