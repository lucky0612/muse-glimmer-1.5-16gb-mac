#!/usr/bin/env bash
# Muse Glimmer 1.5 (30B) — Turbo Mode (128k Context + DFlash-2) for 16 GB Apple Silicon Macs
# Requires: llama.cpp (tested on b13550+) with Metal enabled.
set -euo pipefail

MODEL_DIR="${MODEL_DIR:-./models}"
MODEL="${MODEL:-$MODEL_DIR/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf}"
DRAFT="${DRAFT:-$MODEL_DIR/dflash2/dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8080}"
CTX="${CTX:-131072}"

if [[ ! -f "$MODEL" ]]; then
  echo "Model not found: $MODEL"
  echo "Download via: huggingface-cli download laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf dflash2/dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf --local-dir ./models"
  exit 1
fi

exec llama-server \
  -m "$MODEL" \
  -md "$DRAFT" \
  --spec-type draft-dflash2 \
  --spec-draft-n-max 5 \
  --spec-draft-p-min 0.0 \
  --spec-draft-n-ubatch 128 \
  --reasoning-effort low \
  --no-mmproj \
  -ngl 99 -ngld 99 -fa on \
  -ctk q4_0 -ctv q4_0 -ctkd q4_0 -ctvd q4_0 \
  -c "$CTX" -np 1 --no-reasoning-preserve \
  --jinja \
  --host "$HOST" --port "$PORT" \
  --alias "my-glimmer-1.5"
