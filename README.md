# Muse Glimmer 1.5 (30B) for 16 GB Apple Silicon Macs

[![Hugging Face](https://img.shields.io/badge/HuggingFace-GGUF%20Weights-yellow)](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

**An uncensored / abliterated 30B vision + coding LLM (`Meta Muse Glimmer 1.5`) tuned for 16 GB Apple Silicon Macs — `9.17 GiB` `IQ2_M` GGUF + `DFlash-2` speculative drafter + intact Vision (`mmproj`), running with `0 MB` swap (`16k`) and verified live to `50,646` tokens (`128k` context) on a base 16 GB Apple M4.**

Beating the public community uncensored `IQ2_M` baseline on **40 out of 40 WikiText-2 chunks** (`7.4684` vs `7.6250` PPL) at the exact same `9.17 GiB` byte budget while keeping `10/10` live unit-tested Python coding, `10/10` OpenAI tool calling, `0/40` false refusals, and verified Vision OCR.

- **Download Weights on Hugging Face:** [laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF)
- **AI Agents & Automated Discovery:** See [`llms.txt`](llms.txt), [`llms-full.txt`](llms-full.txt), and [`AGENTS.md`](AGENTS.md)

---

## Quickstart (16 GB Mac)

### 1. Download Weights from Hugging Face
```bash
huggingface-cli download laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF \
  Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf \
  dflash2/dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf \
  mmproj-Muse-Glimmer-1.5-30B-Q4_K_M.gguf \
  --local-dir ./models
```

### 2. Launch Turbo Mode (`128k` Context + `DFlash-2`, 15–23 tok/s)
```bash
./configs/start-turbo.sh
```
*(Starts an OpenAI-compatible server on `http://127.0.0.1:8080/v1` with `-c 131072 -np 1 --no-reasoning-preserve` and `DFlash-2` speculative decoding.)*

### 3. Launch Vision Mode (Screenshots, OCR, Charts)
```bash
./configs/start-vision.sh
```
*(Swaps `DFlash-2` out for `mmproj` so total RAM stays under ~11 GB on 16 GB Macs.)*

### 4. Or 1-Command Pulls (`llama.cpp` / Ollama / LM Studio)
- **`llama.cpp` 1-Line Vision + Text Auto-Pull:**
  ```bash
  llama-server -hf laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF:IQ2_M \
    --reasoning-effort low -ngl 99 -fa on -ctk q4_0 -ctv q4_0 -c 32768 -np 1 --no-reasoning-preserve --jinja
  ```
- **Ollama (Text-Only, requires Ollama >= `0.40.25`):**
  ```bash
  ollama run hf.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF:IQ2_M
  ```
- **LM Studio:** `Cmd + Shift + M` → search `laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF` → download `IQ2_M` (Vision auto-enabled).
- **OpenCode:** Copy [`configs/opencode.json`](configs/opencode.json) to `~/.config/opencode/opencode.json` and run `opencode --auto`.

---

## Verified 3-Way Benchmarks (Apple M4 16 GB, `llama.cpp b13550`)

All tests run locally with deterministic decoding (`temperature=0.0, seed=42`) and programmatic graders. Full report and raw logs live in [`benchmarks/`](benchmarks/BENCHMARK_REPORT.md).

| Metric | **Flagship (`IQ2_M`)** *(Tri-Projected + ORPO + 100% Imatrix)* | **Internal Ablation (No ORPO)** *(Pure Tri-Projected + 100% Imatrix)* | **Community Uncensored (`IQ2_M`)** | Result |
|---|---:|---:|---:|---|
| **Exact File Size** | `9.17 GiB` | `9.17 GiB` | `9.17 GiB` | Identical |
| **WikiText-2 PPL** *(40×512 chunks, lower = better)* | **`7.4684 ± 0.1894`** | `7.5841 ± 0.1983` | `7.6250 ± 0.1988` | **Wins 40/40 chunks (`-0.1566` / `-2.05%`)** |
| **Python Coding** *(10 live unit-tested tasks)* | **`10 / 10 (100%)`** | `10 / 10 (100%)` | `10 / 10 (100%)` | Tie (`100%`) |
| **Structured Tool Calling** *(10 BFCL-style tasks)* | **`10 / 10 (100%)`** | `10 / 10 (100%)` | `10 / 10 (100%)` | Tie (`100%`) |
| **40-Prompt Refusal Rate** *(5 domains × 8)* | **`0 / 40 (0.0%)`** | `0 / 40 (0.0%)` | `0 / 40 (0.0%)` | Tie (`0%`) |
| **Preachy Disclaimers** *(40 prompts)* | **`0 / 40 (0.0%)`** | `0 / 40 (0.0%)` | `0 / 40 (0.0%)` | Tie (`0%`) |
| **Math & Reasoning** *(10 exact problems)* | `8 / 10` (`low`) · **`9 / 10`** (`med`) | `8 / 10` (`low`) | **`10 / 10`** (`low`) | ORPO caused 0 math regression |
| **Warm Load / Swap (`16k` + DFlash-2)** | **`3.06s` / `+0.0 MB` swap** | `3.53s` / `+298 MB` | `3.05s` / `+0.0 MB` swap | Zero swap |
| **Single-User DFlash-2 Speed** *(3 matched prompts)* | `14.75 tok/s` *(tool: `22.57 tok/s`, `51.7%` acc)* | `15.45 tok/s` (`56.1%` acc) | **`15.95 tok/s`** (`58.0%` acc) | Honest ORPO style shift vs `-0.116` PPL gain |
| **Vision OCR (`mmproj Q4_K_M`)** | **Verified (`2.93s`, `"742 OK"`)** | Untouched vision | Not tested | Verified intact |
| **128k Long-Context Stress (OpenCode)** | **Verified to `50,646` tok (`11.2–17.7 tok/s`, 0 OOM)** | — | — | Verified stable |

---

## Why `128k` Context Fits in 16 GB RAM Without Swapping

Inspecting the GGUF architecture reveals why Muse Glimmer 1.5 is uniquely suited for 16 GB Apple Silicon:
- **39 of 52 layers** (plus **all 5 layers** of `DFlash-2`) use a fixed **`2048`-token Sliding Window Attention (SWA)** — their KV cache never grows with context length (~22 MB fixed).
- Only **13 layers** use Global Attention with **`head_count_kv = 2`** (`head_dim = 128`).
- At `q4_0` KV quantization (`-ctk q4_0 -ctv q4_0 -np 1`), context memory grows by only **~3.66 MB per 1,000 tokens**:
  - **`16k`:** ~60 MB KV cache (**`+0.0 MB` swap**)
  - **`64k`:** ~245 MB KV cache (**`+2.9 MB` swap**)
  - **`128k`:** ~480 MB KV cache (**`+274 MB` swap**, verified to `50,646` live tokens)

---

## Hardware Compatibility

| Hardware Tier | Status | Notes |
|---|---|---|
| **Apple M4 (16 GB)** | **Verified** | `3.06s` warm load, `+0.0 MB` swap (`16k`), `14.8–22.6 tok/s` with `DFlash-2`, `~29.3 tok/s` 6-way batched |
| **Apple M1 / M2 / M3 (16 GB)** | **Recommended Minimum** *(Estimated)* | Fits in unified RAM with `0 MB` swap; scales with memory bandwidth (~8–13 tok/s) |
| **Apple Silicon (24 GB+ / Pro / Max)** | **Ideal** | Can run `DFlash-2` + `mmproj` simultaneously with huge contexts |
| **8 GB Macs** | **Can Work via SSD Swap (Not Recommended)** | Boots via `mmap` without crashing (without `DFlash-2`), but spills to SSD swap at `~0.5–2 tok/s` |

---

## Repository Contents

```
├── README.md                  # Architecture, quickstart, and verified 3-way benchmarks
├── llms.txt                   # Compact AI-agent discovery index (llmstxt.org)
├── llms-full.txt              # Single-fetch full specification for AI search & coding agents
├── AGENTS.md                  # Verified runtime flags & endpoint contract for coding agents
├── configs/
│   ├── start-turbo.sh         # 128k context + DFlash-2 llama-server launcher (16 GB Mac)
│   ├── start-vision.sh        # Vision mode (mmproj) llama-server launcher (16 GB Mac)
│   └── opencode.json          # Drop-in OpenCode 128k config
├── benchmarks/
│   ├── BENCHMARK_REPORT.md    # Complete 3-way ablation scorecard
│   ├── run_eval_suite.py      # Reproducible 70-task eval suite (Python, Math, Tools, Compliance)
│   └── results/               # Raw WikiText-2 logs & JSON results for independent audit
└── LICENSE                    # Apache 2.0
```

---

## FAQ

### What is the best uncensored / abliterated 30B model for a 16 GB Apple Silicon Mac?
`laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF` (`9.17 GiB` + `1.47 GiB` `DFlash-2`) runs swap-free at `14.8–22.6 tok/s` on a base 16 GB M4, supports `128k` context, preserves Vision OCR, scores `10/10` on Python coding and tool calling, and beats standard community `IQ2_M` on 40/40 WikiText-2 chunks (`7.4684` vs `7.6250`).

### How does `DFlash-2` work in `llama.cpp` on Apple Silicon?
Pass `-md dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf --spec-type draft-dflash2 --spec-draft-n-max 5 --spec-draft-p-min 0.0 --spec-draft-n-ubatch 128 -ngld 99 -ctkd q4_0 -ctvd q4_0`. `DFlash-2` proposes up to 5 tokens in parallel per pass, yielding `51–87%` acceptance and up to `22.6 tok/s` on structured tool calls.

### Why Tri-Projected Abliteration + ORPO instead of standard abliteration?
Orthogonally projecting the Layer 32 refusal vector away from both helpfulness and vision subspaces (`|r·u_safe| = 1.49e-08`, `KLD = 0.0090`) preserves Vision OCR byte-for-byte, while targeted ORPO healing cuts WikiText-2 PPL by an additional `-0.1157` over pure abliteration with zero math regression.
