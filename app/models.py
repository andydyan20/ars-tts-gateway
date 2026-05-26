from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ProviderKind(str, Enum):
    asr = "asr"
    tts = "tts"


class ProviderStatus(str, Enum):
    healthy = "healthy"
    degraded = "degraded"
    open = "open"
    half_open = "half_open"


class ProviderInfo(BaseModel):
    name: str
    kind: ProviderKind
    supports_streaming: bool = True
    languages: list[str] = Field(default_factory=list)
    priority: int = 100
    status: ProviderStatus = ProviderStatus.healthy


class ASRRequest(BaseModel):
    provider: str = "auto"
    language: str = "vi"
    audio_format: str = "wav"
    audio_url: str | None = None
    audio_base64: str | None = None
    fallback: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)


class ASRResponse(BaseModel):
    provider: str
    text: str
    language: str
    latency_ms: int


class TTSRequest(BaseModel):
    provider: str = "auto"
    text: str
    voice: str = "vi_female_01"
    audio_format: str = "mp3"
    fallback: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)


class TTSResponse(BaseModel):
    provider: str
    audio_base64: str
    audio_format: str
    latency_ms: int
