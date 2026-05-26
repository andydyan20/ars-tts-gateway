from fastapi.testclient import TestClient

from app.main import app


def test_healthz() -> None:
    client = TestClient(app)
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_asr_transcribe() -> None:
    client = TestClient(app)
    response = client.post("/v1/asr/transcribe", json={"language": "vi"})
    assert response.status_code == 200
    assert response.json()["provider"] == "mock-asr"


def test_tts_synthesize() -> None:
    client = TestClient(app)
    response = client.post("/v1/tts/synthesize", json={"text": "xin chao"})
    assert response.status_code == 200
    assert response.json()["provider"] == "mock-tts"
