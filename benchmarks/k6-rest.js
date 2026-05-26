import http from "k6/http";
import { check } from "k6";

export const options = {
  vus: 20,
  duration: "30s",
  thresholds: {
    http_req_duration: ["p(95)<500"],
    http_req_failed: ["rate<0.01"],
  },
};

export default function () {
  const asr = http.post(
    "http://localhost:8001/v1/asr/transcribe",
    JSON.stringify({ language: "vi", audio_base64: "AAAA" }),
    { headers: { "Content-Type": "application/json" } },
  );
  check(asr, { "asr ok": (response) => response.status === 200 });

  const tts = http.post(
    "http://localhost:8001/v1/tts/synthesize",
    JSON.stringify({ text: "xin chao", voice: "vi_female_01" }),
    { headers: { "Content-Type": "application/json" } },
  );
  check(tts, { "tts ok": (response) => response.status === 200 });
}
