# AGENTS.md — Coding Agent Integration Contract (v2.0)

This file provides verified runtime flags and API contracts for coding agents (Claude Code, OpenCode, Cursor, Windsurf, Cline) connecting to **`laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF`** (v2.0 `IsoPhysics` + `DFlash-2 Squeeze-Q2_K`) locally on 16 GB Apple Silicon Macs.

## 1. Local OpenAI-Compatible Server Contract
- **Base URL:** `http://127.0.0.1:8080/v1` (or `http://127.0.0.1:8088/v1` via `glimmer_os/os_daemon.py`)
- **API Key:** any non-empty string (e.g., `local-glimmer`)
- **Model Alias:** `my-glimmer-1.5`
- **Verified Capabilities (v2.0 `IsoPhysics`):**
  - `tool_call: true` (verified 8/8 first-try autonomous multi-file debug loop with parallel 3-file reads & `0` malformed tool calls; requires `--jinja`)
  - `reasoning: true` (default `--reasoning-effort low`; set `max_tokens >= 1024` for chat and `>= 4096` for large files so `<think>` never truncates visible code)
  - `context: 131072` (128k tokens fits cleanly via 39 SWA + 13 Global 2-KV-head layers with `-np 1`)
  - `output: 16384`

## 2. Critical `llama-server` (`b13806+`) Flags for 16 GB Macs
Always include these exact flags when launching `llama-server` on 16 GB unified memory:
- `-np 1`: Single slot avoids allocating 4x redundant KV caches and maximizes LCP prefix cache reuse (`85–99.8%` reuse across multi-turn agent loops).
- `--no-reasoning-preserve`: Prevents old turns' reasoning chains from bloating context or busting KV prefix cache.
- `-fa on -ctk f16 -ctv f16 -ctkd f16 -ctvd f16`: **Peak Turbo KV (`+42.3%` faster native Metal FlashAttention)** up to `64k` (`~960 MB` KV, `+0.0 MB` swap!). Use `-ctk q8_0 -ctv q4_0` if you need full `128k` on 16 GB RAM.
- `--spec-type draft-dflash2 --spec-draft-n-max 7 --spec-draft-p-min 0.0 --spec-draft-n-ubatch 128`: Pure `DFlash-2 Squeeze-Q2_K` at the exact M4 `8×8` Metal SIMD tile boundary (`1 + 7 = 8` tokens → **`18.7 tok/s` coding, `24.9` peak, `25.6–28.8 tok/s` JSON/tools**, `+0.0 MB` swap; avoid `n_max >= 8` which drops `-39%`!).
- `--cache-ram 512 --cache-disk ./kv_cache --cache-disk-max-size 4096 --cache-disk-min-tokens 512 --checkpoint-min-step 2048`: Caps RAM cache at 512 MiB and persists KV states to NVMe for `325×` cold-resume (`0.389s`).
- `-b 2048 -ub 512 --jinja`: Fast prompt prefill + mandatory OpenAI tool calling.
- `--no-mmproj` in Turbo Mode: Swap between `configs/start-turbo.sh` and `configs/start-vision.sh` on 16 GB Macs (`24 GB+` Macs can load both simultaneously).

## 3. Drop-In OpenCode Setup
Copy `configs/opencode.json` to `~/.config/opencode/opencode.json`, start `./configs/start-turbo.sh`, and run:
```bash
opencode --auto
```
