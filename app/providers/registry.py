from typing import TypeVar

from app.models import ProviderInfo, ProviderKind
from app.providers.base import ASRProvider, TTSProvider
from app.providers.mock import MockASRProvider, MockTTSProvider

ProviderT = TypeVar("ProviderT", ASRProvider, TTSProvider)


class ProviderRegistry:
    def __init__(self) -> None:
        self._asr: dict[str, ASRProvider] = {}
        self._tts: dict[str, TTSProvider] = {}

    def register_asr(self, provider: ASRProvider) -> None:
        self._asr[provider.info.name] = provider

    def register_tts(self, provider: TTSProvider) -> None:
        self._tts[provider.info.name] = provider

    def list_providers(self) -> list[ProviderInfo]:
        infos = [provider.info for provider in self._asr.values()]
        infos.extend(provider.info for provider in self._tts.values())
        return sorted(infos, key=lambda item: (item.kind, item.priority, item.name))

    def asr_candidates(self, requested: str) -> list[ASRProvider]:
        return self._candidates(requested, self._asr)

    def tts_candidates(self, requested: str) -> list[TTSProvider]:
        return self._candidates(requested, self._tts)

    @staticmethod
    def _candidates(requested: str, providers: dict[str, ProviderT]) -> list[ProviderT]:
        if requested != "auto":
            provider = providers.get(requested)
            return [provider] if provider else []
        return sorted(providers.values(), key=lambda provider: provider.info.priority)


registry = ProviderRegistry()
registry.register_asr(MockASRProvider())
registry.register_tts(MockTTSProvider())
