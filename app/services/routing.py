import asyncio
from collections.abc import Awaitable, Callable, Sequence
from typing import TypeVar

from tenacity import retry_if_exception, stop_after_attempt, wait_exponential
from tenacity import AsyncRetrying

from app.config import get_settings
from app.providers.base import ProviderError

T = TypeVar("T")
P = TypeVar("P")


def _is_retryable(exc: BaseException) -> bool:
    return isinstance(exc, ProviderError) and exc.retryable


class ProviderRouter:
    async def call_with_fallback(
        self,
        providers: Sequence[P],
        operation: Callable[[P], Awaitable[T]],
        allow_fallback: bool,
    ) -> T:
        if not providers:
            raise ValueError("No provider candidates available")

        attempts = get_settings().retry_attempts
        candidates = providers if allow_fallback else providers[:1]
        last_error: Exception | None = None

        for provider in candidates:
            try:
                async for attempt in AsyncRetrying(
                    stop=stop_after_attempt(attempts),
                    wait=wait_exponential(multiplier=0.1, min=0.1, max=1.0),
                    retry=retry_if_exception(_is_retryable),
                    reraise=True,
                ):
                    with attempt:
                        return await asyncio.wait_for(
                            operation(provider),
                            timeout=get_settings().provider_timeout_seconds,
                        )
            except Exception as exc:
                last_error = exc

        if last_error:
            raise last_error
        raise RuntimeError("Provider routing failed unexpectedly")


router = ProviderRouter()
