#!/usr/bin/env bash
set -euo pipefail

python -m grpc_tools.protoc \
  -I protos \
  --python_out=app/generated \
  --grpc_python_out=app/generated \
  protos/asr_tts_gateway.proto
