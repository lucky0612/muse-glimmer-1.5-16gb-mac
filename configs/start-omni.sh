#!/usr/bin/env bash
# Muse Glimmer 1.5 (30B) v3.0 — TRACK 2: LIVE OMNI EVERYTHING (30B + DFlash-2 + Vision ALL LIVE!)
# Usage:
#   ./configs/start-omni.sh                                # 16 GB Mac default: 32k f16 + CPU-SME Vision (0 OOMs!)
#   CTX_MODE=128k ./configs/start-omni.sh                  # 16 GB Mac: 128k Hybrid KV Omni (PR #35154 build)
#   OFFLOAD_VISION=1 CTX_MODE=128k ./configs/start-omni.sh # 24 GB+ Mac: 100% GPU-offloaded Vision + DFlash-2!
#   OFFLOAD_VISION=1 CTX_MODE=1m ./configs/start-omni.sh   # 48 GB+ Mac: 1M Pure f16 Full Omni (~24.7 GiB)!

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SERVER="${LLAMA_SERVER_BIN:-llama-server}"
MODEL="${MODEL_PATH:-$ROOT/models/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf}"
DRAFT="${DRAFT_PATH:-$ROOT/models/dflash2/dflash-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf}"
MMPROJ="${MMPROJ_PATH:-$ROOT/models/mmproj-Muse-Glimmer-1.5-30B-Q4_K_M.gguf}"
WSP_LORA="${WSP_LORA_PATH:-$ROOT/models/loras/wsp_v4_multisurface_optimal.gguf}"
PORT="${PORT:-8080}"

[[ -f "$DRAFT" ]] || DRAFT="$ROOT/models/dflash-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf"
[[ -f "$DRAFT" ]] || DRAFT="$ROOT/models/dflash2/dflash-Muse-Glimmer-1.5-30B-Squeeze-Q2_K.gguf"
mkdir -p "$ROOT/kv_cache"

LORA_ARGS=()
[[ -f "$WSP_LORA" ]] && LORA_ARGS=(--lora-scaled "$WSP_LORA:1.0")

VISION_ARGS=(--mmproj "$MMPROJ" --image-max-tokens 1024)
if [[ "${OFFLOAD_VISION:-0}" != "1" ]]; then
  VISION_ARGS+=(--no-mmproj-offload)
fi
if [[ "${LRU_CACHE_MIB:-0}" != "0" ]]; then
  VISION_ARGS+=(--mtmd-embd-cache-mib "$LRU_CACHE_MIB")
fi

case "${CTX_MODE:-32k}" in
  1m|1M)
    KV_ARGS=(-ctk f16 -ctv f16 -c 1048576 --rope-scaling yarn --rope-scale 4)
    BANNER="1M Pure f16 Full Omni (48 GB+ Macs, ~24.7 GiB)"
    ;;
  128k)
    KV_ARGS=(-ctk q4_1 -ctv q4_1 --cache-type-k-swa f16 --cache-type-v-swa f16 -c 131072)
    BANNER="128k Hybrid KV Live Omni (f16 SWA / q4_1 Global)"
    ;;
  *)
    KV_ARGS=(-ctk f16 -ctv f16 -c 32768)
    BANNER="32k Pure f16 Live Omni (30B + LowVRAM-L3 + Vision)"
    ;;
esac

echo "========================================================================"
echo "  Muse Glimmer 1.5 (30B) v3.0 — TRACK 2: LIVE OMNI EVERYTHING"
echo "  $BANNER"
echo "  OpenAI API & Web UI: http://127.0.0.1:${PORT}   (Ctrl+C to stop)"
echo "========================================================================"

exec "$SERVER" \
  -m "$MODEL" \
  -md "$DRAFT" \
  "${VISION_ARGS[@]}" \
  "${LORA_ARGS[@]}" \
  --spec-type draft-dflash2 \
  --spec-draft-n-max 7 \
  --spec-draft-sampling probabilistic \
  --spec-draft-p-min 0.0 \
  --spec-draft-n-ubatch 64 \
  --reasoning-effort low \
  -ngl 99 -ngld 99 -fa on -t 8 \
  "${KV_ARGS[@]}" -ctkd f16 -ctvd f16 \
  -np 1 --no-reasoning-preserve \
  --cache-ram 512 --cache-disk "$ROOT/kv_cache" --cache-disk-max-size 4096 --cache-disk-min-tokens 512 \
  --checkpoint-min-step 2048 -b 2048 -ub 256 \
  --jinja \
  --host 127.0.0.1 --port "$PORT" \
  --alias "my-glimmer-1.5-omni"
