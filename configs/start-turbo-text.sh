#!/usr/bin/env bash
# Muse Glimmer 1.5 (30B) v3.0 — TRACK 1: TEXT-ONLY SPRINT (Apple Silicon, 0.0 MB Swap on 16 GB M4)
# Brain:   Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf (9.17 GiB IsoPhysics, 7.1032 PPL)
# LoRA:    wsp_v4_multisurface_optimal.gguf (26 MiB, 6/6 100% hard coding, -26% high-effort reasoning time)
# Drafter: dflash-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf (862 MiB, -352 MiB RAM vs v2.0)
# Usage:
#   ./configs/start-turbo-text.sh                 # Default: 64k pure f16 KV (20.4-32.2 tok/s, 0.0 MB swap)
#   CTX_MODE=256k ./configs/start-turbo-text.sh   # 256k Hybrid KV (requires PR #35154 build; 19.97 tok/s, 0.0 MB swap)
#   CTX_MODE=128k ./configs/start-turbo-text.sh   # 128k stock b13844 (q8_0/q4_0 KV)
#   CTX_MODE=1m   ./configs/start-turbo-text.sh   # 1M YaRN Hybrid KV (24 GB+ Macs, ~14.7 GiB total)

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SERVER="${LLAMA_SERVER_BIN:-llama-server}"
MODEL="${MODEL_PATH:-$ROOT/models/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf}"
DRAFT="${DRAFT_PATH:-$ROOT/models/dflash2/dflash-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf}"
WSP_LORA="${WSP_LORA_PATH:-$ROOT/models/loras/wsp_v4_multisurface_optimal.gguf}"
PORT="${PORT:-8080}"

[[ -f "$DRAFT" ]] || DRAFT="$ROOT/models/dflash-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf"
[[ -f "$DRAFT" ]] || DRAFT="$ROOT/models/dflash2/dflash-Muse-Glimmer-1.5-30B-Squeeze-Q2_K.gguf"
mkdir -p "$ROOT/kv_cache"

LORA_ARGS=()
[[ -f "$WSP_LORA" ]] && LORA_ARGS=(--lora-scaled "$WSP_LORA:1.0")

case "${CTX_MODE:-64k}" in
  1m|1M)
    KV_ARGS=(-ctk q4_1 -ctv q4_1 --cache-type-k-swa f16 --cache-type-v-swa f16 -c 1048576 --rope-scaling yarn --rope-scale 4)
    BANNER="1M YaRN Hybrid KV (f16 SWA / q4_1 Global — 24 GB+ Macs)"
    ;;
  256k)
    KV_ARGS=(-ctk q4_1 -ctv q4_1 --cache-type-k-swa f16 --cache-type-v-swa f16 -c 262144)
    BANNER="256k Hybrid KV (f16 SWA / q4_1 Global — 0.0 MB Swap on 16 GB M4!)"
    ;;
  128k)
    KV_ARGS=(-ctk q8_0 -ctv q4_0 -c 131072)
    BANNER="128k Stock KV (q8_0/q4_0 — works on stock llama.cpp b13844+)"
    ;;
  *)
    KV_ARGS=(-ctk f16 -ctv f16 -c 65536)
    BANNER="64k Pure f16 KV (Peak M4 Metal Speed — 0.0 MB Swap!)"
    ;;
esac

echo "========================================================================"
echo "  Muse Glimmer 1.5 (30B) v3.0 — TRACK 1: TEXT-ONLY SPRINT"
echo "  $BANNER"
echo "  OpenAI API & Web UI: http://127.0.0.1:${PORT}   (Ctrl+C to stop)"
echo "========================================================================"

exec "$SERVER" \
  -m "$MODEL" \
  -md "$DRAFT" \
  "${LORA_ARGS[@]}" \
  --spec-type draft-dflash2 \
  --spec-draft-n-max 7 \
  --spec-draft-sampling probabilistic \
  --spec-draft-p-min 0.0 \
  --spec-draft-n-ubatch 64 \
  --reasoning-effort low \
  --no-mmproj \
  -ngl 99 -ngld 99 -fa on \
  "${KV_ARGS[@]}" -ctkd f16 -ctvd f16 \
  -np 1 --no-reasoning-preserve \
  --cache-ram 512 --cache-disk "$ROOT/kv_cache" --cache-disk-max-size 4096 --cache-disk-min-tokens 512 \
  --checkpoint-min-step 2048 -b 2048 -ub 256 \
  --jinja \
  --host 127.0.0.1 --port "$PORT" \
  --alias "my-glimmer-1.5-text"
