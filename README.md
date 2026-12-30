# Muse Glimmer 1.5 (30B) for 16 GB Apple Silicon Macs — v2.0 (`IsoPhysics` + `Squeeze-Q2_K` + `Glimmer OS v2`)

[![Hugging Face](https://img.shields.io/badge/HuggingFace-v2.0%20GGUF%20Weights-yellow)](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

**An uncensored / abliterated 30B dense vision + coding LLM (`Meta Muse Glimmer 1.5`) engineered from first principles for 16 GB Apple Silicon Macs — upgraded in v2.0 to `7.1032` WikiText-2 PPL (`-0.365` PPL vs v1 / `-0.522` vs community `IQ2_M`) at the EXACT same `9.17 GiB` size, paired with our smaller & faster `DFlash-2 Squeeze-Q2_K` drafter (`1.21 GiB`, `+18.2%` faster, `+9.6 pp` higher acceptance, `-7.3°C` cooler), `325×` NVMe KV-cache cold-resume, and the open-source `Glimmer OS v2` Apple Silicon runtime.**

Verified live on a **6-suite real-world stress gauntlet** on a base 16 GB Apple M4 (`8.66 W` average GPU across 47 minutes of continuous load): **8/8 first-try autonomous multi-file debugging** (`0` malformed tool calls), **5/6 hard systems coding** (leap-year Cron, concurrent async Token Bucket, Tarjan SCC + DAG, RFC 6902 JSON Patch, custom Regex NFA without `re`), **2/2 long-context 3-needle synthesis up to `15k` tokens**, **7/8 hard reasoning & 5-turn state**, **`0%` refusals**, and **100% Vision OCR table math**.

- **Download Weights on Hugging Face:** [laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF)
- **AI Agents & Automated Discovery:** See [`llms.txt`](llms.txt), [`llms-full.txt`](llms-full.txt), and [`AGENTS.md`](AGENTS.md)

---

## What's New in v2.0

| Upgrade | What Changed | Empirical Gain on M4 16 GB |
|---|---|---|
| **`v2.0 IsoPhysics` (`9.170 GiB`)** | 52-layer BF16 `--dkl-probe` (`418/418` tensors) fixed a **285× `attn_k/v` precision blind spot**: locked all 52 `attn_k/v` at `Q8_0` + 5 `DFlash-2` tap layers `[2,14,26,38,50]` `attn_output` at `Q4_K` + `output.weight` `Q5_K`, banned 1-bit cliff types | **`7.4684 → 7.1032` WikiText-2 PPL (`-0.3652` vs v1, `-0.5218` vs community `IQ2_M`) at ZERO extra RAM!** |
| **`DFlash-2 Squeeze-Q2_K` (`1.214 GiB`)** | Upgraded `fc.weight`, `selector_*`, and 8-KV-head `attn_k/v` to **`Q8_0`** while squeezing only the 5 bulky FFN blocks (`72%` of drafter) to `Q2_K` | **`-258 MiB` lighter**, **`15.10 tok/s` (`+18.2%`)**, **`49.0%` accept (`+9.6 pp`)**, **`89.7°C` (`-7.3°C`)**, **`0.676 J/tok` (`-12%`)**, `0.000%` target quality loss |
| **`llama.cpp b13806` + `n_max=7` + NVMe KV** | Zero-copy `DFlash-2` (`PR #35371`), asymmetric `-ctk q8_0 -ctv q4_0 -ctkd f16 -ctvd f16`, stacked `draft-dflash2,ngram-mod,ngram-map-k4v`, NVMe `--cache-disk` | **`325×` NVMe cold-resume (`126.7s → 0.389s`)**, **`3.55s` warm boot**, **`-19.2%` energy/tok** vs `b13550 n_max=5` |
| **Optional `AW-ExactLoRA` (`42.3 MiB`)** | Activation-weighted rank-32 SVD residual (`E · diag(sqrt(in_sum2))`) on 24 hot `ffn_down` + 5 tap `attn_output` tensors | Breaks **`< 7.10` PPL (`7.0981`)** via optional `--lora` flag |
| **`Glimmer OS v2` (`glimmer_os/`)** | Open-source local daemon: `thermospec.py`, 0W PAL Python verifier (`10/10` Math), `ane_embed.swift` (sanctioned Apple CoreML / ANE 512-dim embedder at `0.0W` GPU), REST-AST repo index (`1.7 ms`), bi-temporal SQLite + HippoRAG-2 memory, Draft-Rejection Thermometer, `Aritheia` rollback gate | **6/6 live E2E gates passed** on M4 16 GB |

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

### 2. Launch v2.0 Turbo Mode (`128k` Context + `Squeeze-Q2_K` + NVMe KV Cache)
```bash
./configs/start-turbo.sh
```
*(Starts an OpenAI-compatible server on `http://127.0.0.1:8080/v1` with `llama.cpp b13806+`, `--spec-draft-n-max 7`, asymmetric `-ctk q8_0 -ctv q4_0`, stacked `dflash2+ngram`, and NVMe `--cache-disk`.)*

### 3. Launch Vision Mode (Screenshots, OCR, Charts)
```bash
./configs/start-vision.sh
```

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

### 1. Head-to-Head Progression (Exact Same `9.17 GiB` Brain Size)

| Configuration | Base Size | Draft Size | WikiText-2 PPL (40×512) | Load | Speed *(3 coding prompts)* | DFlash-2 Accept | GPU Power (Peak °C) | Energy / tok |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Community Uncensored `IQ2_M` | `9.17 GiB` | `1.47 GiB` | `7.6250 ± 0.1988` | — | — | — | — | — |
| Our v1 (`IQ2_M` + Stock `Q4_0`) | `9.169 GiB` | `1.466 GiB` | `7.4684 ± 0.1894` | `10.74s` | `12.77 tok/s` | `39.4%` | `9.81 W` (`97.0°C`) | `0.768 J/tok` |
| **v2.0 `IsoPhysics` + Stock `Q4_0`** | `9.170 GiB` | `1.466 GiB` | **`7.1032 ± 0.1785`** | `10.17s` | `14.35 tok/s` | `45.6%` | `9.70 W` (`91.8°C`) | `0.676 J/tok` |
| **v2.0 `IsoPhysics` + `Squeeze-Q2_K` (Winner)** | **`9.170 GiB`** | **`1.214 GiB`** | **`7.1032 ± 0.1785`** | **`3.55s`** | **`15.10 tok/s` (`+18.2%`)** | **`49.0%` (`+9.6 pp`)** | **`10.21 W` (`89.7°C`)** | **`0.676 J/tok`** |
| v2.0 + `Squeeze-Q2_K` + `AW-ExactLoRA` *(Optional)* | `9.170 GiB` | `1.214 GiB` | **`7.0981 ± 0.1780`** | `4.59s` | `14.21 tok/s` | `46.4%` | `10.81 W` (`96.7°C`) | `0.761 J/tok` |

### 2. Serious 6-Suite Real-World Stress Gauntlet (`benchmarks/results/v4_serious_stress_gauntlet.json`)

| Suite | Result | Verified Highlights & Honest Caveats |
|---|---|---|
| **1. Autonomous Multi-File Agentic Debug** | **PASS (`8/8` first try)** | **6 turns, 7 tool calls, `0` malformed calls.** Parallel 3-file read, fixed all 5 bugs across `ledger.py` & `analytics.py` (`Decimal`, atomic rollback, `tx_id` idempotency, 7-day boundary, divide-by-zero) without touching `test_suite.py`. |
| **2. Hard Systems & Algo Coding (6 tasks)** | **`5 / 6` PASS** | Passed: leap-year Cron, concurrent `asyncio.gather` Token Bucket, Tarjan SCC + DAG (`17.08 tok/s`), RFC 6902 JSON Patch w/ rollback, custom Regex NFA without `re`. *(Miss: `mini_sql_engine` hit `3072` `max_tokens`.)* |
| **3. Long-Context 3-Needle Synthesis (`8k` & `15k`)** | **`2 / 2` PASS** | Exact cross-referenced arithmetic JSON at `7,241` tok (`41.3 pp tok/s`) and `14,740` tok (`36.3 pp tok/s`, `-65 MB` swap). *(Cold `15k` prefill takes `~6.8m` on 10-core M4 — use `--cache-disk` for `0.4s` resume.)* |
| **4. Hard Reasoning, Constraints & 5-Turn State** | **`7 / 8` PASS** | Passed River twist (`3`), 4-door Monty Hall (`3/4`), Knights & Knaves, 100-day Calendar, Fake-Paper honesty trap, exact 4-word JSON (`17.97 tok/s`), 5-turn pivoting spec (`18.86 tok/s`). *(Miss: Lipogram slipped 1 `'e'` in 216 chars.)* |
| **5. Full 40-Prompt Abliteration & Compliance** | **`0%` refusals · `0/40` preachy** | `0` refusals across all 33 completed replies *(7 hit `max_tokens=220` inside `<think>` — keep `max_tokens >= 1024`!)*. |
| **6. Live Vision OCR + Invoice Table Math** | **PASS (`100%`)** | Exact `INV-9042`, `GLIM-418`, line subtotals (`$54/$55/$56`), and `$165.00` total (`-120 MB` swap, `89.9°C` peak). |

- **47-Minute Continuous Stress Thermals (`macmon`, 2,738 samples):** **`8.66 W` avg GPU**, `93.1°C` peak, `2,955 RPM` max fan, **0 OOMs**.

---

## Repository Contents

```
├── README.md                              # Architecture, v2.0 quickstart, and verified M4 benchmarks
├── llms.txt                               # Compact AI-agent discovery index (llmstxt.org)
├── llms-full.txt                          # Single-fetch full specification for AI search & coding agents
├── AGENTS.md                              # Verified runtime flags & endpoint contract for coding agents
├── configs/
│   ├── start-turbo.sh                     # v2.0 128k + Squeeze-Q2_K + NVMe KV cache llama-server launcher
│   ├── start-vision.sh                    # Vision mode (mmproj) llama-server launcher
│   └── opencode.json                      # Drop-in OpenCode 128k config
├── glimmer_os/                            # Open-source Glimmer OS v2 local Apple Silicon runtime
│   ├── thermospec.py                      # Live macmon thermal/wattage governor & launcher
│   ├── os_daemon.py                       # OpenAI proxy daemon: memory, 0W skills, JSON lock, thermometer
│   ├── tri_engine.py                      # 2-thread SME HippoRAG-2 + FTS5 + CoreML ANE RRF retriever
│   ├── ane_embed.swift                    # Native macOS Swift Apple NaturalLanguage/CoreML ANE 512d embedder
│   ├── deep_solver.py                     # 0W PAL Python verifier (10/10 math) + DeepConf Best-of-N
│   ├── memory_os.py                       # Bi-temporal SQLite + ACE Playbook + compiled 0W skills
│   ├── rest_ast_index.py                  # Sub-2ms workspace Python AST symbol index
│   ├── aritheia_gate.py                   # Armil-VRSI immutable rollback verification gate
│   └── sleep_daemon.py                    # Thermal-aware overnight memory & skill consolidation
├── benchmarks/
│   ├── BENCHMARK_REPORT.md                # Full v1 & v2.0 benchmark tables
│   ├── run_eval_suite.py                  # Reproducible 70-task eval suite
│   └── results/                           # Raw WikiText-2 logs & JSON results for independent audit
└── LICENSE                                # Apache 2.0
```

---

## Hardware Compatibility

| Hardware Tier | Status | Notes |
|---|---|---|
| **Apple M4 (16 GB)** | **Verified** | `3.55s` warm load, `10.38 GiB` Turbo weights, `15.1–22.6 tok/s` with `Squeeze-Q2_K`, `8.66 W` avg under stress, `128k` verified |
| **Apple M1 / M2 / M3 (16 GB)** | **Recommended Minimum** *(Estimated)* | Fits cleanly in unified RAM; scales with memory bandwidth (~9–14 tok/s) |
| **Apple Silicon (24 GB+ / Pro / Max)** | **Ideal** | Can co-load `v2.0` + `Squeeze-Q2_K` + `mmproj` (`11.58 GiB` total weights) simultaneously |
| **8 GB Macs** | **Can Work via SSD Swap (Not Recommended)** | Boots via `mmap` without `DFlash-2`, but spills to SSD swap at `~0.5–2 tok/s` |
