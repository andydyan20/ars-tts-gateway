import ws from "k6/ws";
import { check } from "k6";

export const options = {
  vus: 20,
  duration: "30s",
};

export default function () {
  const response = ws.connect("ws://localhost:8001/v1/asr/stream", {}, (socket) => {
    socket.on("open", () => {
      socket.send(JSON.stringify({
        type: "start",
        provider: "auto",
        language: "vi",
        audio_format: "pcm16",
        sample_rate: 16000,
      }));
      for (let i = 0; i < 20; i += 1) {
        socket.sendBinary(new Uint8Array(640));
      }
      socket.send("stop");
    });
    socket.on("message", (message) => {
      if (String(message).includes("\"type\":\"final\"")) {
        socket.close();
      }
    });
  });

  check(response, { "ws connected": (r) => r && r.status === 101 });
}
