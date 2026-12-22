# AGENTS.md — Coding Agent Integration Contract

This file provides verified runtime flags and API contracts for coding agents (Claude Code, OpenCode, Cursor, Windsurf, Cline) connecting to **`laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF`** locally on Apple Silicon Macs.

## 1. Local OpenAI-Compatible Server Contract
- **Base URL:** `http://127.0.0.1:8080/v1`
- **API Key:** any non-empty string (e.g., `local-glimmer`)
- **Model Alias:** `my-glimmer-1.5`
- **Verified Capabilities:**
  - `tool_call: true` (10/10 verified on single, nested, parallel 2-tool, and abstention cases; requires `--jinja`)
  - `reasoning: true` (default `--reasoning-effort low`; set `medium` for harder math/proofs)
  - `context: 131072` (128k tokens fits in ~480 MB `q4_0` KV cache with `-np 1`)
  - `output: 16384`

## 2. Critical `llama-server` Flags for 16 GB Macs
Always include these exact flags when launching `llama-server` on 16 GB unified memory:
- `-np 1`: Single slot avoids allocating 4x redundant KV caches and maximizes LCP prefix cache reuse (`85–99.8%` reuse across multi-turn agent loops).
- `--no-reasoning-preserve`: Prevents old turns' reasoning chains from bloating context or busting KV prefix cache.
- `-fa on -ctk q4_0 -ctv q4_0 -ctkd q4_0 -ctvd q4_0`: Required for `128k` context at ~480 MB KV cache.
- `--spec-type draft-dflash2 --spec-draft-n-max 5 --spec-draft-p-min 0.0 --spec-draft-n-ubatch 128`: Enables `DFlash-2` block-diffusion drafting (`14.8–22.6 tok/s`).
- `--jinja`: Mandatory for OpenAI `tools` / parallel tool-calling support.
- `--no-mmproj` in Turbo Mode: Do not load `DFlash-2` (`1.47 GiB`) and `mmproj` (`1.20 GiB`) simultaneously on 16 GB Macs; swap between `configs/start-turbo.sh` and `configs/start-vision.sh`.

## 3. Drop-In OpenCode Setup
Copy `configs/opencode.json` to `~/.config/opencode/opencode.json`, start `./configs/start-turbo.sh`, and run:
```bash
opencode --auto
```
