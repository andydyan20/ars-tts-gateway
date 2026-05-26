import asyncio
from collections.abc import AsyncIterator

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from starlette.responses import Response

from app.models import ASRRequest, TTSRequest
from app.providers.registry import registry
from app.services.connection_manager import connection_manager
from app.services.routing import router

REQUEST_LATENCY = Histogram(
    "gateway_request_latency_seconds",
    "Gateway request latency by operation and provider",
    ["operation", "provider"],
)
REQUEST_ERRORS = Counter(
    "gateway_request_errors_total",
    "Gateway request errors by operation",
    ["operation"],
)
ACTIVE_STREAMS = Gauge("gateway_active_streams", "Active websocket streams")

app = FastAPI(title="ASR & TTS Gateway", version="0.1.0")


@app.get("/healthz")
async def healthz() -> dict:
    return {"status": "ok"}


@app.get("/readyz")
async def readyz() -> dict:
    return {"status": "ready", "providers": len(registry.list_providers())}


@app.get("/metrics")
async def metrics() -> Response:
    ACTIVE_STREAMS.set(connection_manager.active_count)
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/v1/providers")
async def providers() -> list[dict]:
    return [provider.model_dump() for provider in registry.list_providers()]


@app.get("/v1/connections")
async def connections() -> dict:
    return {"active_streams": connection_manager.active_count}


@app.post("/v1/asr/transcribe")
async def transcribe(request: ASRRequest):
    candidates = registry.asr_candidates(request.provider)
    try:
        response = await router.call_with_fallback(
            candidates,
            lambda provider: provider.transcribe(request),
            allow_fallback=request.fallback,
        )
        REQUEST_LATENCY.labels("asr.transcribe", response.provider).observe(response.latency_ms / 1000)
        return response
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        REQUEST_ERRORS.labels("asr.transcribe").inc()
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/v1/tts/synthesize")
async def synthesize(request: TTSRequest):
    candidates = registry.tts_candidates(request.provider)
    try:
        response = await router.call_with_fallback(
            candidates,
            lambda provider: provider.synthesize(request),
            allow_fallback=request.fallback,
        )
        REQUEST_LATENCY.labels("tts.synthesize", response.provider).observe(response.latency_ms / 1000)
        return response
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        REQUEST_ERRORS.labels("tts.synthesize").inc()
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.websocket("/v1/asr/stream")
async def asr_stream(websocket: WebSocket) -> None:
    session = await connection_manager.accept(websocket)
    try:
        start_message = await websocket.receive_json()
        provider_name = start_message.get("provider", "auto")
        candidates = registry.asr_candidates(provider_name)
        if not candidates:
            await websocket.send_json({"type": "error", "message": "No ASR provider candidates available"})
            return
        provider = candidates[0]
        session.provider = provider.info.name
        await websocket.send_json({"type": "started", "session_id": session.session_id, "provider": provider.info.name})

        async def audio_stream() -> AsyncIterator[bytes]:
            while True:
                message = await websocket.receive()
                if message["type"] == "websocket.disconnect":
                    break
                if "bytes" in message and message["bytes"] is not None:
                    yield message["bytes"]
                elif "text" in message and message["text"] == "stop":
                    break

        async for event in provider.stream_transcribe(audio_stream()):
            await websocket.send_json(event)
    except WebSocketDisconnect:
        pass
    finally:
        connection_manager.remove(session.session_id)


@app.websocket("/v1/tts/stream")
async def tts_stream(websocket: WebSocket) -> None:
    session = await connection_manager.accept(websocket)
    try:
        start_message = await websocket.receive_json()
        provider_name = start_message.get("provider", "auto")
        candidates = registry.tts_candidates(provider_name)
        if not candidates:
            await websocket.send_json({"type": "error", "message": "No TTS provider candidates available"})
            return
        provider = candidates[0]
        session.provider = provider.info.name
        await websocket.send_json({"type": "started", "session_id": session.session_id, "provider": provider.info.name})

        async def text_stream() -> AsyncIterator[str]:
            while True:
                message = await websocket.receive_json()
                if message.get("type") == "stop":
                    break
                if text := message.get("text"):
                    yield text

        async for chunk in provider.stream_synthesize(text_stream()):
            await websocket.send_bytes(chunk)
            await asyncio.sleep(0)
    except WebSocketDisconnect:
        pass
    finally:
        connection_manager.remove(session.session_id)
