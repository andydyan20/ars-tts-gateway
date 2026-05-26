# ASR & TTS Gateway

FastAPI gateway for routing ASR/TTS requests to multiple providers, including REST and WebSocket streaming flows.

## Run

```bash
cd asr-tts-gateway
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8001
```

If you see `ModuleNotFoundError: No module named 'prometheus_client'`, the active Python environment has not installed `requirements.txt` yet. Run:

```bash
cd asr-tts-gateway
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8001
```

Generate Python gRPC stubs when needed:

```bash
mkdir -p app/generated
bash scripts/generate_grpc.sh
```

## Endpoints

- `GET /healthz`
- `GET /readyz`
- `GET /v1/providers`
- `POST /v1/asr/transcribe`
- `POST /v1/tts/synthesize`
- `WS /v1/asr/stream`
- `WS /v1/tts/stream`

## Benchmark

```bash
k6 run benchmarks/k6-rest.js
k6 run benchmarks/k6-websocket-asr.js
```

## Notes

This scaffold ships with deterministic mock providers so the service can run locally without external credentials. Add real providers by implementing `ASRProvider` or `TTSProvider` in `app/providers/base.py` and registering them in `app/providers/registry.py`.
