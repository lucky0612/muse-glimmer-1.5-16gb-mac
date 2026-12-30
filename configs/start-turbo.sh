#!/usr/bin/env bash
# Muse Glimmer 1.5 (30B) v2.0 — Turbo Mode (128k Context + DFlash-2 Squeeze-Q2_K + NVMe KV Cache)
# Verified on Apple M4 16 GB with llama.cpp b13806+ (Metal arm64): 7.1032 PPL, 15.10 tok/s, 89.7C peak, 0.676 J/tok.
set -euo pipefail

MODEL_DIR="${MODEL_DIR:-./models}"
MODEL="${MODEL:-$MODEL_DIR/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf}"
DRAFT="${DRAFT:-$MODEL_DIR/dflash2/dflash-Muse-Glimmer-1.5-30B-Squeeze-Q2_K.gguf}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8080}"
CTX="${CTX:-131072}"

if [[ ! -f "$MODEL" ]]; then
  echo "Model not found: $MODEL"
  echo "Download via: huggingface-cli download laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf dflash2/dflash-Muse-Glimmer-1.5-30B-Squeeze-Q2_K.gguf --local-dir ./models"
  exit 1
fi

KV_CACHE_DIR="${KV_CACHE_DIR:-./kv_cache}"
mkdir -p "$KV_CACHE_DIR"

exec llama-server \
  -m "$MODEL" \
  -md "$DRAFT" \
  --spec-type draft-dflash2,ngram-mod,ngram-map-k4v \
  --spec-draft-n-max 7 \
  --spec-draft-p-min 0.0 \
  --spec-draft-n-ubatch 128 \
  --reasoning-effort low \
  --no-mmproj \
  -ngl 99 -ngld 99 -fa on \
  -ctk q8_0 -ctv q4_0 -ctkd f16 -ctvd f16 \
  -c "$CTX" -np 1 --no-reasoning-preserve \
  --cache-ram 512 --cache-disk "$KV_CACHE_DIR" --cache-disk-max-size 4096 --cache-disk-min-tokens 512 \
  --checkpoint-min-step 2048 -b 1024 -ub 256 \
  --jinja \
  --host "$HOST" --port "$PORT" \
  --alias "my-glimmer-1.5"
