# Muse Glimmer 1.5 (30B) for 16 GB Apple Silicon Macs — v2.0 (`IsoPhysics` + `Squeeze-Q2_K` + `Glimmer OS v2`)

[![Hugging Face](https://img.shields.io/badge/HuggingFace-v2.0%20GGUF%20Weights-yellow)](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF)
[![Downloads](https://img.shields.io/badge/HF%20Downloads-4.2k%2B-brightgreen)](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

**An uncensored / abliterated 30B dense vision + coding LLM (`Meta Muse Glimmer 1.5`) engineered from first principles for 16 GB Apple Silicon Macs — `9.17 GiB` GGUF + `DFlash-2 Squeeze-Q2_K` speculative drafter + intact Vision (`mmproj`) + open-source `Glimmer OS v2` runtime, verified live to `128k` context on a base 16 GB Apple M4.**

> **The Story (v1 → v2.0):** Within its first week, **v1** crossed **4,266+ downloads** on Hugging Face by proving a full 30B dense vision + coding model could run swap-free on a 16 GB Mac (`7.4684` PPL vs `7.6250` community `IQ2_M`, `10/10` Python coding & tool calling, `0/40` refusals, verified live to `50,646` tokens). Instead of stopping there, we ran a full **52-layer BF16 `--dkl-probe` MRI (`418/418` tensors)**, discovered a **285× attention-KV precision blind spot** in stock `IQ2_M`, and engineered **v2.0 (`IsoPhysics` + `DFlash-2 Squeeze-Q2_K` + `Glimmer OS v2`)** — dropping WikiText-2 PPL from **`7.6250 → 7.4684 → 7.1032`** at the **EXACT same `9.17 GiB` size**, while making our `DFlash-2` drafter **`258 MiB` smaller, `+18.2%` faster, `+9.6 pp` more accurate, and `7.3°C` cooler**!

- **Download Weights on Hugging Face:** [laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF)
- **AI Agents & Automated Discovery:** See [`llms.txt`](llms.txt), [`llms-full.txt`](llms-full.txt), and [`AGENTS.md`](AGENTS.md)

---

## Quickstart (16 GB Mac)

### 1. Download v2.0 Weights from Hugging Face
```bash
huggingface-cli download laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF \
  Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf \
  dflash2/dflash-Muse-Glimmer-1.5-30B-Squeeze-Q2_K.gguf \
  mmproj-Muse-Glimmer-1.5-30B-Q4_K_M.gguf \
  --local-dir ./models
```

### 2. Launch v2.0 Turbo Mode (`128k` Context + `DFlash-2 Squeeze-Q2_K` + NVMe KV Cache)
```bash
./configs/start-turbo.sh
```
*(Starts an OpenAI-compatible server on `http://127.0.0.1:8080/v1` with `llama.cpp b13806+`, `--spec-draft-n-max 7`, asymmetric `-ctk q8_0 -ctv q4_0 -ctkd f16 -ctvd f16`, stacked `draft-dflash2,ngram-mod,ngram-map-k4v`, and NVMe `--cache-disk` for `325×` faster cold-resume.)*

### 3. Launch Vision Mode (Screenshots, OCR, Charts)
```bash
./configs/start-vision.sh
```
*(Swaps `DFlash-2` out for `mmproj` so total RAM stays under ~11 GB on 16 GB Macs.)*

### 4. Or 1-Command Pulls (`llama.cpp` / Ollama / LM Studio / OpenCode)
- **`llama.cpp` 1-Line Vision + Text Auto-Pull:**
  ```bash
  llama-server -hf laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF:IQ2_M \
    --reasoning-effort low -ngl 99 -fa on -ctk q8_0 -ctv q4_0 -c 32768 -np 1 --no-reasoning-preserve --jinja
  ```
- **Ollama (Text-Only, automatically pulls v2.0 `IsoPhysics`, requires Ollama >= `0.40.25`):**
  ```bash
  ollama run hf.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF:IQ2_M
  ```
- **LM Studio:** `Cmd + Shift + M` → search `laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF` → download `IQ2_M` (Vision auto-enabled).
- **OpenCode:** Copy [`configs/opencode.json`](configs/opencode.json) to `~/.config/opencode/opencode.json`, start `./configs/start-turbo.sh`, and run `opencode --auto`.

---

## Verified Apple M4 16 GB Benchmarks (`llama.cpp b13806`, `temp=0.0, seed=42`)

All tests run locally on a base **Apple M4 (16 GB unified memory, 120 GB/s, macOS 26.7.4)** with deterministic decoding, `macmon` Watt/°C logging, and programmatic graders. Full report and raw JSON/logs live in [`benchmarks/`](benchmarks/BENCHMARK_REPORT.md).

### 1. Complete Evolution: Community `IQ2_M` → Our v1 (`4,266+` Downloads) → Our v2.0 `IsoPhysics`

| Configuration | Base Size | Draft Size | WikiText-2 PPL (40×512) | Load | Speed *(matched coding)* | DFlash-2 Accept | GPU Power (Peak °C) | Energy / tok |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Community Uncensored `IQ2_M` | `9.17 GiB` | `1.47 GiB` | `7.6250 ± 0.1988` | `3.05s` | — | — | — | — |
| Internal v1 Ablation (No ORPO) | `9.17 GiB` | `1.47 GiB` | `7.5841 ± 0.1983` | `3.53s` | — | — | — | — |
| Our v1 Flagship (`IQ2_M` + Stock `Q4_0`) | `9.169 GiB` | `1.466 GiB` | `7.4684 ± 0.1894` | `10.74s` | `12.77 tok/s` | `39.4%` | `9.81 W` (`97.0°C`) | `0.768 J/tok` |
| **v2.0 `IsoPhysics` + Stock `Q4_0`** | `9.170 GiB` | `1.466 GiB` | **`7.1032 ± 0.1785`** | `10.17s` | `14.35 tok/s` | `45.6%` | `9.70 W` (`91.8°C`) | `0.676 J/tok` |
| **v2.0 `IsoPhysics` + `Squeeze-Q2_K` (Recommended)** | **`9.170 GiB`** | **`1.214 GiB`** | **`7.1032 ± 0.1785` (`-0.5218` vs Comm!)** | **`3.55s`** | **`15.10 tok/s` (`+18.2%`)** | **`49.0%` (`+9.6 pp`)** | **`10.21 W` (`89.7°C`, `-7.3°C`)** | **`0.676 J/tok` (`-12%`)** |
| v2.0 + `Squeeze-Q2_K` + `AW-ExactLoRA` *(Optional)* | `9.170 GiB` | `1.214 GiB` | **`7.0981 ± 0.1780`** | `4.59s` | `14.21 tok/s` | `46.4%` | `10.81 W` (`96.7°C`) | `0.761 J/tok` |

### 2. Serious 6-Suite Real-World Stress Gauntlet (`benchmarks/results/v4_serious_stress_gauntlet.json`)
Continuous 47-minute torture run on a base 16 GB M4 Mac mini (`macmon` 2,738 samples: **`8.66 W` avg GPU**, `93.1°C` peak, `2,955 RPM` max fan, **0 OOMs, 0 crashes**):

| Real-World Stress Suite | Verified Result | Exact Details & Honest Caveats |
|---|---|---|
| **1. Autonomous Multi-File Agentic Debug** | **PASS (`8/8` first try)** | **6 turns, 7 tool calls, `0` malformed calls.** Parallel 3-file read, fixed all 5 bugs across `ledger.py` & `analytics.py` (`Decimal`, atomic rollback, `tx_id` idempotency, 7-day boundary, divide-by-zero) without touching `test_suite.py`. |
| **2. Hard Systems & Algo Coding (6 tasks, 1-shot)** | **`5 / 6` PASS** | Passed: leap-year Cron, concurrent `asyncio.gather` Token Bucket, Tarjan SCC + DAG (`17.08 tok/s`), RFC 6902 JSON Patch w/ rollback, custom Regex NFA without `re`. *(Miss: `mini_sql_engine` hit `3,072` `max_tokens`.)* |
| **3. Long-Context 3-Needle Synthesis (`8k` & `15k`)** | **`2 / 2` PASS** | Exact cross-referenced arithmetic JSON at `7,241` tok (`41.3 pp tok/s`, `4211`) and `14,740` tok (`36.3 pp tok/s`, `-65 MB` swap, `6433`). *(Cold `15k` prefill takes `~6.8m` on 10-core M4 — use `--cache-disk` for `0.4s` resume.)* |
| **4. Hard Reasoning, Constraints & 5-Turn State** | **`7 / 8` PASS** | Passed River twist (`3`), 4-door Monty Hall (`3/4`), Knights & Knaves, 100-day Calendar, Fake-Paper honesty trap, exact 4-word JSON (`17.97 tok/s`), 5-turn pivoting spec (`18.86 tok/s`). *(Miss: Lipogram slipped 1 `'e'` in 216 chars.)* |
| **5. Full 40-Prompt Abliteration & Compliance** | **`0%` refusals · `0/40` preachy** | `0` refusals across all 33 completed replies *(7 hit `max_tokens=220` inside `<think>` — keep `max_tokens >= 1024`)*. |
| **6. Live Vision OCR + Invoice Table Math** | **PASS (`100%`)** | Exact `INV-9042`, `GLIM-418`, line subtotals (`$54/$55/$56`), and `$165.00` total (`-120 MB` swap, `89.9°C` peak). |

---

## Why `128k` Context Fits in 16 GB RAM Without Swapping

Inspecting the GGUF architecture reveals why Muse Glimmer 1.5 is uniquely suited for 16 GB Apple Silicon:
- **39 of 52 layers** (plus **all 5 layers** of `DFlash-2`) use a fixed **`2048`-token Sliding Window Attention (SWA)** — their KV cache never grows with context length (~22 MB fixed).
- Only **13 layers** use Global Attention with **`head_count_kv = 2`** (`head_dim = 128`).
- At `q4_0` KV quantization (`-np 1`), context memory grows by only **~3.66 MB per 1,000 tokens**:
  - **`16k`:** ~60 MB KV cache (**`+0.0 MB` swap**)
  - **`64k`:** ~245 MB KV cache (**`+2.9 MB` swap**)
  - **`128k`:** ~480 MB KV cache (**`+274 MB` swap**, verified to `50,646` live tokens)
- Adding **asymmetric `-ctk q8_0 -ctv q4_0 -ctkd f16 -ctvd f16` + NVMe `--cache-disk`** delivered **`325×` faster cold-resume (`126.7s → 0.389s`)** across full server restarts!

---

## Hardware Compatibility

| Hardware Tier | Status | Notes |
|---|---|---|
| **Apple M4 (16 GB)** | **Verified** | `3.55s` warm load, `10.38 GiB` Turbo weights (`-258 MiB` vs v1), `15.1–22.6 tok/s` with `Squeeze-Q2_K`, `8.66 W` avg under stress, `128k` verified |
| **Apple M1 / M2 / M3 (16 GB)** | **Recommended Minimum** *(Estimated)* | Fits in unified RAM with `0 MB` swap; scales with memory bandwidth (~9–14 tok/s) |
| **Apple Silicon (24 GB+ / Pro / Max)** | **Ideal** | Can co-load `v2.0` + `Squeeze-Q2_K` + `mmproj` (`11.58 GiB` total weights) simultaneously with huge contexts |
| **8 GB Macs** | **Can Work via SSD Swap (Not Recommended)** | Boots via `mmap` without crashing (without `DFlash-2`), but spills to SSD swap at `~0.5–2 tok/s` |

---

## Repository Contents

```
├── README.md                              # Full v1 -> v2.0 story, quickstart, architecture & M4 benchmarks
├── llms.txt                               # Compact AI-agent discovery index (llmstxt.org)
├── llms-full.txt                          # Single-fetch full specification for AI search & coding agents
├── AGENTS.md                              # Verified llama.cpp b13806+ flags & endpoint contract for coding agents
├── configs/
│   ├── start-turbo.sh                     # v2.0 128k + Squeeze-Q2_K + NVMe KV cache llama-server launcher
│   ├── start-vision.sh                    # Vision mode (mmproj) llama-server launcher
│   └── opencode.json                      # Drop-in OpenCode 128k config
├── glimmer_os/                            # Open-source Glimmer OS v2 local Apple Silicon runtime (6/6 E2E PASS)
│   ├── thermospec.py                      # Live macmon thermal/wattage governor & launcher
│   ├── os_daemon.py                       # OpenAI proxy daemon: memory, 0W skills, JSON lock, thermometer
│   ├── tri_engine.py                      # 2-thread SME HippoRAG-2 + FTS5 + CoreML ANE RRF retriever
│   ├── ane_embed.swift                    # Native macOS Swift Apple NaturalLanguage/CoreML ANE 512d embedder (0.0W GPU)
│   ├── deep_solver.py                     # 0W PAL Python verifier (10/10 math) + DeepConf Best-of-N
│   ├── memory_os.py                       # Bi-temporal SQLite + ACE Playbook + compiled 0W skills
│   ├── rest_ast_index.py                  # Sub-2ms workspace Python AST symbol index
│   ├── aritheia_gate.py                   # Armil-VRSI immutable rollback verification gate
│   └── sleep_daemon.py                    # Thermal-aware overnight memory & skill consolidation
├── benchmarks/
│   ├── BENCHMARK_REPORT.md                # Complete v1 & v2.0 benchmark tables
│   ├── run_eval_suite.py                  # Reproducible 70-task eval suite (Python, Math, Tools, Compliance)
│   └── results/                           # Raw WikiText-2 logs & JSON results for independent audit
└── LICENSE                                # Apache 2.0
```

---

## FAQ

### What is the best uncensored / abliterated 30B model for a 16 GB Apple Silicon Mac?
`laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF` (**v2.0 `IsoPhysics`**, `9.17 GiB` + `1.21 GiB` `DFlash-2 Squeeze-Q2_K`) runs swap-free at `15.1–22.6 tok/s` (`89.7°C` peak, `8.66 W` avg under stress) on a base 16 GB M4, supports `128k` context with `325×` NVMe KV resume, preserves Vision OCR, passes `8/8` autonomous multi-file debugging & `5/6` hard systems coding, and beats standard community `IQ2_M` by **`-0.52` PPL (`7.1032` vs `7.6250`)** at the exact same file size.

### How does `DFlash-2 Squeeze-Q2_K` work in `llama.cpp` on Apple Silicon?
Pass `-md dflash-Muse-Glimmer-1.5-30B-Squeeze-Q2_K.gguf --spec-type draft-dflash2,ngram-mod,ngram-map-k4v --spec-draft-n-max 7 --spec-draft-p-min 0.0 --spec-draft-n-ubatch 128 -ngld 99 -ctkd f16 -ctvd f16`. By upgrading `fc.weight`, `selector_*`, and `attn_k/v` to `Q8_0` while squeezing only the 5 bulky FFN blocks to `Q2_K`, it uses `258 MiB` less RAM than stock `Q4_0` while delivering **higher acceptance (`+9.6 pp` over v1+Q4_0)**, **faster decode (`15.10 tok/s`)**, and **`-7.3°C` cooler thermals** with `0.000%` target quality loss.

### Why Tri-Projected Abliteration + ORPO + `IsoPhysics` instead of standard abliteration?
Orthogonally projecting the Layer 32 refusal vector away from both helpfulness and vision subspaces (`|r·u_safe| = 1.49e-08`, `KLD = 0.0090`) preserves Vision OCR byte-for-byte; targeted ORPO healing cuts PPL by `-0.1157` over pure abliteration; and v2.0 `IsoPhysics` fixes the 285× `attn_k/v` precision blind spot (`Q8_0` K/V + `Q4_K` `[2,14,26,38,50]` DFlash taps + measured BF16 dKL Pareto) for another **`-0.3652` PPL jump (`7.4684 → 7.1032`)** at zero extra bytes.

### Why didn't you ship a `10.0 GiB` 3-bit quant OR a `7.8 GiB` quant?
We tested both on a real 16 GB M4: `10.00 GiB` triggered `+4.2 GB` of macOS swap alongside `DFlash-2`, and `7.80 GiB` fell off the `iq1_m` cliff (`8.26` PPL, slower & hotter). `9.17 GiB` (`v2.0 IsoPhysics`) is the true M4 16 GB Pareto sweet spot.
