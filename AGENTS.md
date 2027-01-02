# AGENTS.md — Coding Agent Integration Contract (v3.0 Dual-Track & Multi-Quant Suite)

This file provides verified runtime flags and API contracts for coding agents (Claude Code, OpenCode, Cursor, Windsurf, Cline) connecting to our **Muse Glimmer 1.5 (30B) Uncensored `IsoPhysics`** suite on Apple Silicon Macs (`16 GB` to `192 GB+`) and GPUs (`12 GB` to `32 GB+`):
- **6-Quant GGUF Flagship (`IQ2_M 9.17 GiB` · `IQ3_M 11.90 GiB` · `IQ4_XS 14.28 GiB` · `Q4_K_M 15.88 GiB` · `Q6_K 21.67 GiB` · `Q8_0 27.58 GiB` + root auto-`DFlash-2`):** `https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Uncensored-IsoPhysics-GGUF`
- **Apple Silicon Native `MLX` 4-Bit (`5.243 bpw`, BF16 Vision):** `https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Uncensored-MLX`
- **Official Ollama Registry:** `ollama run laravi/muse-glimmer-1.5-uncensored` (`Q4_K_M`) / `ollama run laravi/muse-glimmer-1.5-uncensored:iq2_m` (`16 GB Mac`)
- **16 GB `IQ2_M` Archive (`v1.0` / `v2.0` / `v3.0`):** `https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF`

## 1. Local OpenAI-Compatible Server Contract
- **Base URL:** `http://127.0.0.1:8080/v1` (or `http://127.0.0.1:8088/v1` via `glimmer_os/os_daemon.py` with automatic 0W CPU prefill compression)
- **API Key:** any non-empty string (e.g., `local-glimmer`)
- **Model Alias:** `my-glimmer-1.5` (unified across Track 1 Text-Only Sprint, Track 2 Live Omni, `thermospec.py`, and `configs/opencode.json` — switch tracks with zero client config edits!)
- **Verified Capabilities (v3.0 Champion on 16 GB Apple M4):**
  - `tool_call: true` — verified **`8/8` first-try** autonomous multi-file debug loop (6 turns, parallel 3-file reads, `0` malformed tool calls, **`28.4–32.2 tok/s`** tool bursts; requires `--jinja`)
  - `hard_coding: 6/6 (100%)` at `20.4 tok/s` avg (`8/8 = 100%` across greedy + 3 sampled seeds on `mini_sql_engine` & `regex_backtrack_nfa`)
  - `reasoning: true` — default `--reasoning-effort low`; set `max_tokens >= 1024` for chat and `>= 4096` for large files so `<think>` never truncates visible code
  - `context`: **`64k` pure `f16` / `256k` Hybrid KV (`0.0 MB` swap, `19.97 tok/s`)** on 16 GB Track 1; **`32k` / `128k` Live Omni** on 16 GB Track 2; **`1M` (`1,048,576`) `0`-swap** starting on `24 GB` Macs (`--rope-scaling yarn --rope-scale 4`)
  - `vision: true` — simultaneous with `DFlash-2` in Track 2 Omni (`26.17 tok/s` Vision decode, `2.74×` LRU repeat-screenshot hit)

## 2. Critical `llama-server` (`b13844+`) Flags for 16 GB Macs
- `-np 1 --no-reasoning-preserve`: Single slot avoids redundant KV caches, maximizes LCP prefix cache reuse (`85–99.8%`), and keeps old reasoning chains out of context.
- `--lora-scaled ./models/loras/wsp_v4_multisurface_optimal.gguf:1.0`: `26 MiB` (14 tensors) zero-training nullspace LoRA; raises hard coding `75% → 100%` and cuts high-effort reasoning time `-26.2%` (`2×` faster math).
- `--spec-type draft-dflash2 --spec-draft-n-max 7 --spec-draft-sampling probabilistic --spec-draft-p-min 0.0 --spec-draft-n-ubatch 64`: Locks verification to Apple M4's exact `8×8` Metal SIMD tile (`1 + 7 = 8` tokens → `20.4–32.2 tok/s` server, `29.93–30.44 tok/s` `Tree=7`; never use `n_max >= 8` which drops `-38.2%`!).
- **Track 1 KV (`64k` / `256k`):** Default `-ctk f16 -ctv f16 -c 65536` (`0.0 MB` swap). For `256k` (`0.0 MB` swap, `19.97 tok/s`) on `PR #35154` builds: `-ctk q4_1 -ctv q4_1 --cache-type-k-swa f16 --cache-type-v-swa f16 -c 262144`.
- **Track 2 Live Omni (`32k` / `128k`):** Add `--mmproj ./models/mmproj-Muse-Glimmer-1.5-30B-Q4_K_M.gguf --no-mmproj-offload --image-max-tokens 1024 -t 8` (plus `--mtmd-embd-cache-mib 128` on `PR #35364` builds). On `24 GB+` Macs, omit `--no-mmproj-offload` to offload Vision 100% onto GPU!
- `--cache-ram 512 --cache-disk ./kv_cache --cache-disk-max-size 4096 --cache-disk-min-tokens 512 --checkpoint-min-step 2048 -b 2048 -ub 256 --jinja`: `325×` NVMe cold-resume (`0.389s`) + `-341 MiB` RAM savings via `-ub 256`.

## 3. Drop-In Launchers
- **Track 1 Text-Only Sprint:** `./configs/start-turbo-text.sh` (or `CTX_MODE=256k ./configs/start-turbo-text.sh`)
- **Track 2 Live Omni Everything:** `./configs/start-omni.sh` (or `CTX_MODE=128k ./configs/start-omni.sh`; `OFFLOAD_VISION=1` on `24 GB+` Macs)
- **OpenCode:** Copy `configs/opencode.json` to `~/.config/opencode/opencode.json`, start `./configs/start-turbo-text.sh`, and run `opencode --auto`.
