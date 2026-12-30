#!/usr/bin/env bash
# Muse Glimmer 1.5 (30B) v2.0 — Vision Mode (mmproj OCR / Charts / Screenshots) for 16 GB Apple Silicon Macs
# Verified live on Apple M4 16 GB (llama.cpp b13806+): exact invoice OCR + table math, 89.9C peak, 0 swap growth.
set -euo pipefail

MODEL_DIR="${MODEL_DIR:-./models}"
MODEL="${MODEL:-$MODEL_DIR/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf}"
MMPROJ="${MMPROJ:-$MODEL_DIR/mmproj-Muse-Glimmer-1.5-30B-Q4_K_M.gguf}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8080}"
CTX="${CTX:-32768}"

if [[ ! -f "$MODEL" ]] || [[ ! -f "$MMPROJ" ]]; then
  echo "Model or mmproj not found in $MODEL_DIR"
  echo "Download via: huggingface-cli download laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf mmproj-Muse-Glimmer-1.5-30B-Q4_K_M.gguf --local-dir ./models"
  exit 1
fi

exec llama-server \
  -m "$MODEL" \
  --mmproj "$MMPROJ" \
  --reasoning-effort low \
  -ngl 99 -fa on \
  -ctk q8_0 -ctv q4_0 \
  -c "$CTX" -np 1 --no-reasoning-preserve \
  -b 1024 -ub 256 \
  --jinja \
  --host "$HOST" --port "$PORT" \
  --alias "my-glimmer-1.5"
