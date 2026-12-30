#!/usr/bin/env bash
# Muse Glimmer 1.5 (30B) v2.0 — Peak Turbo Mode (DFlash-2 Squeeze-Q2_K + Native F16 KV + NVMe Cache)
# Verified on Apple M4 16 GB (llama.cpp b13806+): 7.1032 PPL, 18.7 tok/s coding (24.9 peak), 25.6-28.8 tok/s JSON/tools, +0.0 MB swap!
# Note: Auto-selects native f16/f16 KV up to 64k (+42% faster Metal FA, ~960 MB KV); set CTX=131072 to auto-switch to q8_0/q4_0 KV!
set -euo pipefail

MODEL_DIR="${MODEL_DIR:-./models}"
MODEL="${MODEL:-$MODEL_DIR/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf}"
DRAFT="${DRAFT:-$MODEL_DIR/dflash2/dflash-Muse-Glimmer-1.5-30B-Squeeze-Q2_K.gguf}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8080}"
CTX="${CTX:-65536}"

if [[ ! -f "$MODEL" ]]; then
  echo "Model not found: $MODEL"
  echo "Download via: huggingface-cli download laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf dflash2/dflash-Muse-Glimmer-1.5-30B-Squeeze-Q2_K.gguf --local-dir ./models"
  exit 1
fi

if (( CTX <= 65536 )); then
  CTK="f16"; CTV="f16"
else
  CTK="q8_0"; CTV="q4_0"
fi

KV_CACHE_DIR="${KV_CACHE_DIR:-./kv_cache}"
mkdir -p "$KV_CACHE_DIR"

exec llama-server \
  -m "$MODEL" \
  -md "$DRAFT" \
  --spec-type draft-dflash2 \
  --spec-draft-n-max 7 \
  --spec-draft-p-min 0.0 \
  --spec-draft-n-ubatch 128 \
  --reasoning-effort low \
  --no-mmproj \
  -ngl 99 -ngld 99 -fa on \
  -ctk "$CTK" -ctv "$CTV" -ctkd f16 -ctvd f16 \
  -c "$CTX" -np 1 --no-reasoning-preserve \
  --cache-ram 512 --cache-disk "$KV_CACHE_DIR" --cache-disk-max-size 4096 --cache-disk-min-tokens 512 \
  --checkpoint-min-step 2048 -b 2048 -ub 512 \
  --jinja \
  --host "$HOST" --port "$PORT" \
  --alias "my-glimmer-1.5"
