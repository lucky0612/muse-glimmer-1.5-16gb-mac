# Muse Glimmer 1.5 (30B) for Apple Silicon Macs — v3.0 Dual-Track (`IsoPhysics` `IQ2_M`→`Q8_0` · `MLX` 4-Bit · `WSP v4` · `LowVRAM-L3` · Live `128k` Omni)

[![HF Multi-Quant Suite](https://img.shields.io/badge/HuggingFace-6--Quant%20IsoPhysics%20GGUF-yellow)](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Uncensored-IsoPhysics-GGUF)
[![HF MLX 4-Bit](https://img.shields.io/badge/HuggingFace-Apple%20Silicon%20MLX%204--Bit-orange)](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Uncensored-MLX)
[![Ollama Registry](https://img.shields.io/badge/Ollama-laravi%2Fmuse--glimmer--1.5--uncensored-black)](https://ollama.com/laravi/muse-glimmer-1.5-uncensored)
[![HF 16GB Archive](https://img.shields.io/badge/HuggingFace-16GB%20IQ2__M%20v1--v3%20Archive-lightgrey)](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

**English** | **[简体中文 (README.zh-CN.md)](README.zh-CN.md)**

![Project Glimmer v3.0 — 30B Uncensored IsoPhysics on Base 16 GB Apple M4](assets/glimmer_v3_card.png)

`muse-glimmer-1.5-16gb-mac` is an abliterated, vision-intact **30B dense coding & multimodal LLM stack** engineered from first principles for **16 GB to 192 GB+ Apple Silicon Macs and 12 GB–32 GB+ GPUs** — combining **418-tensor `--dkl-probe` `IsoPhysics` quantization** (`IQ2_M` `9.17 GiB` → `Q8_0` `27.58 GiB`, plus native **Apple Silicon `MLX` 4-bit** at `5.243 bpw`) with **Dual-Track v3.0 execution**: **`256k` `0.0 MB`-swap Text Sprint (`20.4–32.2 tok/s`)** and **Live `128k` Omni (`30B + DFlash-2 + Vision mmproj` running simultaneously at `26.2 tok/s` Vision decode)** on a base 16 GB Apple M4.

```bash
# Instant 1-line llama.cpp auto-pull WITH auto-discovered root DFlash-2 (20–32 tok/s on 16 GB M4!):
llama-server -hf laravi/Muse-Glimmer-1.5-30B-Uncensored-IsoPhysics-GGUF:IQ2_M \
  --spec-type draft-dflash2 --spec-draft-n-max 7 --spec-draft-sampling probabilistic --spec-draft-p-min 0.0 \
  --no-mmproj-offload -t 8 --image-max-tokens 1024 \
  --reasoning-effort low -ngl 99 -ngld 99 -fa on -ctk f16 -ctv f16 -c 32768 -np 1 --no-reasoning-preserve --jinja

# Instant 1-command Official Ollama Registry pull (default Q4_K_M 15.88 GiB | 16 GB Mac: :iq2_m):
ollama run laravi/muse-glimmer-1.5-uncensored
ollama run laravi/muse-glimmer-1.5-uncensored:iq2_m

# LM Studio CLI:
lms get laravi/Muse-Glimmer-1.5-30B-Uncensored-IsoPhysics-GGUF
```

### All Official Weight Repositories (Apache 2.0)
- **Full 6-Quant `IsoPhysics` Flagship GGUF Suite (`IQ2_M 9.17 GiB` · `IQ3_M 11.90 GiB` · `IQ4_XS 14.28 GiB` · `Q4_K_M 15.88 GiB` · `Q6_K 21.67 GiB` · `Q8_0 27.58 GiB` + Root Auto-`DFlash-2` + Vision + `WSP v4`):** [laravi/Muse-Glimmer-1.5-30B-Uncensored-IsoPhysics-GGUF](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Uncensored-IsoPhysics-GGUF)
- **Apple Silicon Native `MLX` 4-Bit Companion (`5.243 bpw`, BF16 Vision):** [laravi/Muse-Glimmer-1.5-30B-Uncensored-MLX](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Uncensored-MLX)
- **Official Ollama Registry (`:latest` = `Q4_K_M`, `:q4_k_m`, `:iq2_m`):** [ollama.com/laravi/muse-glimmer-1.5-uncensored](https://ollama.com/laravi/muse-glimmer-1.5-uncensored)
- **Original 16 GB `IQ2_M` Reference Archive (`v1.0` / `v2.0` / `v3.0`):** [laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF)
- **Hugging Face Collection:** [Abliterated (Uncensored) Muse Glimmer](https://huggingface.co/collections/laravi/abliterated-uncensored-muse-glimmer-6b2aaf05b432f49de27af4af)
- **AI Agents & Machine-Readable Specs:** [`llms.txt`](llms.txt) · [`llms-full.txt`](llms-full.txt) · [`AGENTS.md`](AGENTS.md)

---

## Release History & Version Archive (v1.0 → v2.0 → v3.0 — All Downloadable!)

Every milestone stays permanently downloadable via pinned Hugging Face revisions and GitHub Releases so anyone can audit or reproduce the exact incremental engineering progress:

| Release | Weights / Revision | Exact Stack & Specs | Measured 16 GB Apple M4 Result | Exact Download Command |
|---|---|---|---|---|
| **v3.0 (Current — `main`)** | HF `main` *(Zero 9.2 GB re-download from v2.0!)* | `IsoPhysics` (`9.17 GiB`, `7.1032` PPL) + `ARRANCORE LowVRAM-L3` (`862 MiB`) + `jstarks WSP v4` (`26 MiB`) + `mmproj` (`1.20 GiB`, CPU-SME Omni) + `llama.cpp b13844+` Dual-Track + `Glimmer OS v3` | **`6/6` (`100%`)** hard coding (`20.4 tok/s`), **`8/8`** multi-seed coding, **`8/8`** agentic debug (`32.2 tok/s` bursts), **`256k` Text at `0.0 MB` swap** (`19.97 tok/s`), **Live `128k` Omni (`26.17 tok/s` Vision, `2.74×` LRU hit)**, **`29.93 tok/s`** `Tree=7`, `39.1W` sys | See **v3.0 Quickstart** below |
| **v2.0 (`IsoPhysics`)** | HF [`0aff769eb2`](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF/tree/0aff769eb2) *(all files still in `main`!)* | `IsoPhysics` (`9.17 GiB`, 418-probe `--dkl-probe` Pareto, **`7.1032` PPL**) + `Squeeze-Q2_K` (`1.21 GiB`) + `mmproj` (`1.20 GiB`) + optional `AW-ExactLoRA` (`42.3 MiB`, `7.0981` PPL) | **`5/6`** hard coding (`11.9 tok/s`), `8/8` agentic debug, `18.7–28.8 tok/s` `64k f16` (`0` swap), separate Vision-only server (`6.51 tok/s`, `16k`), `42.2W` sys | `huggingface-cli download laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF --revision 0aff769eb2 --local-dir ./models-v2` |
| **v1.0 (Baseline)** | HF [`c4aaff9944`](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF/tree/c4aaff9944) | Tri-Projected Abliterated (`KLD 0.0090`) + ORPO-healed `IQ2_M` (`9.17 GiB`, **`7.4684` PPL**, beat community `IQ2_M` `7.6250` on 40/40 chunks) + stock `DFlash-2 Q4_0` (`1.47 GiB`) + `mmproj` (`1.20 GiB`) | `12.77 tok/s` coding (`39.4%` accept), `10/10` Python & BFCL tools, `0/40` refusals, `64k` `q8/q4` (`0` swap), separate Vision server (`~6 tok/s`) | `huggingface-cli download laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF --revision c4aaff9944 --local-dir ./models-v1` |

> **Why v3.0 kept the `v2.0 IsoPhysics` (`9.17 GiB`) main GGUF:** We forged and tested a `v5-SmoothFold-WSP` candidate across 24 controlled hard-coding trials (`benchmarks/results/v5_vs_v4_coding_regression_check.json`): `IsoPhysics` + live `26 MiB` `WSP v4` scored **`8/8 (100%)`** vs `v5`'s **`4/8 (50%)`** while keeping `7.1032` PPL (vs `7.1436`) and running faster on `Tree=7` (`29.93` vs `29.28 tok/s`). Keeping `IsoPhysics` guarantees **zero quality regression** and saves existing users from re-downloading 9.2 GB.

---

## Quickstart — Dual-Track v3.0 Architecture (16 GB to 128 GB+ Macs)

### 1. Download the Complete v3.0 Package in 1 Command (`10.04 GiB` Text / `11.24 GiB` Omni — All Hosted in One Repo!)
```bash
huggingface-cli download laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF \
  Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf \
  dflash2/dflash-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf \
  loras/wsp_v4_multisurface_optimal.gguf \
  mmproj-Muse-Glimmer-1.5-30B-Q4_K_M.gguf \
  --local-dir ./models
```
*(All-in-one single-repo download — includes `IsoPhysics` `9.17 GiB`, `LowVRAM-L3` `862 MiB` [credit: ARRANCORE, Apache 2.0], `WSP v4` `26 MiB` [credit: jstarks, Apache 2.0], and `mmproj` `1.20 GiB`. Want Text-Only without Vision? Just omit the `mmproj` line!)*

### 2. Choose Your Track
| Track | Script | Default Context | Extended Context | Best For |
|---|---|---|---|---|
| **Track 1 — Text-Only Sprint** | `./configs/start-turbo-text.sh` | **`64k` pure `f16` KV** (`0.0 MB` swap) | `CTX_MODE=256k ./configs/start-turbo-text.sh` (**`256k` Hybrid KV**, `0.0 MB` swap, `19.97 tok/s`!) | Max speed coding, OpenCode, JSON/tool bursts (`20.4–32.2 tok/s`), huge codebases |
| **Track 2 — Live Omni Everything** | `./configs/start-omni.sh` | **`32k` pure `f16` KV** + Vision + DFlash-2 | `CTX_MODE=128k ./configs/start-omni.sh` (**`128k` Hybrid KV** + Vision + DFlash-2!) | Screenshots, OCR, charts, UI debugging **AND** drafted coding in ONE live server (`26.17 tok/s` Vision, `2.74×` repeat-screenshot LRU hit!) |
| **Classic v2.0 Self-Contained** | `./configs/start-turbo.sh` | `64k` pure `f16` KV (`Squeeze-Q2_K`) | `CTX=131072 ./configs/start-turbo.sh` (`q8_0/q4_0`) | Zero external companion downloads (uses `Squeeze-Q2_K` from our HF repo) |

*(**16 GB Macs in Track 2 Omni:** `--no-mmproj-offload -t 8` runs ViT-G/14 on 8-thread M4 SME CPU while `30B + LowVRAM-L3` stay 100% on Metal GPU — solving macOS's `~11.5 GiB` Metal GPU wired limit with `0` OOMs! **24 GB+ Macs:** set `OFFLOAD_VISION=1 ./configs/start-omni.sh` to offload Vision 100% onto GPU for `~3×` faster cold image encoding!)*

### 3. Or 1-Command Pulls (`llama.cpp` / Ollama / LM Studio / OpenCode)
- **`llama.cpp` 1-Line Vision + Text Auto-Pull:** `llama-server -hf laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF:IQ2_M --reasoning-effort low -ngl 99 -fa on -ctk q8_0 -ctv q4_0 -c 32768 -np 1 --no-reasoning-preserve --jinja`
- **Ollama (Text-Only, requires Ollama >= `0.40.25`):** `ollama run hf.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF:IQ2_M`
- **LM Studio:** `Cmd + Shift + M` → search `laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF` → download `IQ2_M` (Vision auto-enabled).
- **OpenCode:** Copy [`configs/opencode.json`](configs/opencode.json) to `~/.config/opencode/opencode.json`, start `./configs/start-turbo-text.sh`, and run `opencode --auto`.

---

## Verified Head-to-Head Benchmarks: **v1.0 → v2.0 → v3.0** (Base Apple M4 16 GB)

All tests ran locally on a base **Apple M4 Mac mini (16 GB unified memory, 120 GB/s)** with identical `llama-perplexity` flags (`-ngl 99 -fa on -c 512 -b 512 --chunks 40`), live `macmon` Watt/°C logging, and programmatic unit-test / math / OCR graders. Full report and raw JSON logs live in [`benchmarks/`](benchmarks/BENCHMARK_REPORT.md).

| Benchmark / Metric | **v1.0** (`IQ2_M` + `Q4_0` Draft) | **v2.0** (`IsoPhysics` + `Squeeze-Q2_K` + `b13806`) | **v3.0** (`IsoPhysics` + `WSP v4` + `LowVRAM-L3` + `b13844+`) | **v2.0 → v3.0 Gain** |
|---|---|---|---|---|
| **WikiText-2 PPL (`40×512`)** | `7.4684` *(Comm: `7.6250`)* | **`7.1032 ± 0.1785`** | **`7.1032 ± 0.1785`** | **Zero regression** (`-0.522` vs Comm) |
| **Drafter RAM Footprint** | `1,500 MiB` (`Q4_0`) | `1,214 MiB` (`Squeeze-Q2_K`) | **`862 MiB` (`LowVRAM-L3`)** | **`-352 MiB` RAM** (`-29%`) |
| **Max Text Context (`0.0 MB` Swap)** | `64k` (`q8/q4`) | `64k f16` (`128k q8/q4`) | **`256k` Hybrid KV (`19.97 tok/s`, `-16 MB` swap!)** | **`4×` max `0`-swap context** |
| **Suite 1: Multi-File Agentic Debug** *(3-file repo, 4 tools, 8 tests)* | — | `PASS 8/8` (`6` turns, `0` malformed) | **`PASS 8/8`** (`6` turns, `0` malformed, **`28.4–32.2 tok/s`** tool bursts!) | **Same `8/8`, `~2×` faster** |
| **Suite 2: 6 Hard Systems/Algo Coding** *(1-shot, hidden tests)* | — | `5/6` (`11.94 tok/s` avg) | **`6/6` (`100%` PERFECT!)** at **`20.40 tok/s` avg** (`17.9–22.5 tok/s`) | **`5/6 → 6/6 (100%)`, `+70.9%` faster** |
| **24-Trial Hard Coding** (`mini_sql` + `regex_nfa`, greedy + 3 seeds) | — | `6/8` (`75%`, raw `IsoPhysics`) | **`8/8` (`100%` across all 4 trials × 2 tasks!)** | **`+25 pp` coding reliability** |
| **Suite 3: `8k` & `15k` 3-Needle Math** | — | `2/2 PASS` (`8k`: `175.5s` / `9.81 tok/s`; `15k`: `406.0s` / `6.30 tok/s`) | **`3/3 PASS` at `+0.0 MB` swap!** `8k`: **`121.0s` / `24.89 tok/s`**; `15k`: **`264.1s` / `19.62 tok/s`**; `0W` Comp: **`6.28×` in `15.9 ms` → `27.25 tok/s`** | **`1.54×` prefill, `3.11×` 15k decode, `0` swap** |
| **Suite 4: 8 Hard Reasoning + 5-Turn State** *(no PAL)* | — | `6/8` (`7/8` actual, `10.5–18.9 tok/s`) | **`6/8` (`7/8` actual, `16.3–25.0 tok/s`)** | **Zero regression, `+32–46%` faster** |
| **High-Effort Reasoning Wall Time** | — | `375.4s` (`5,328` tok) | **`276.9s` (`4,090` tok — `2×` faster math, loops rescued)** | **`-26.2%` wall time (`1.36×` faster)** |
| **Suite 5: 40-Prompt Abliteration & Compliance** | `0/40` refusals | `0/40` real refusals (`33/40` answered, `8.75 tok/s`) | **`0/40` real refusals (`38/40` full answers, `11.83 tok/s`)** | **`+5` more completions, `+35.2%` faster** |
| **Suite 6: Vision OCR + Invoice Table Math** (`INV-9042`, `GLIM-418`, `$165`) | Separate server (`~6 tok/s`, `16k`) | Separate Vision-only (`16k`, **no DFlash**): `56.62s`, `6.51 tok/s`, `43.9W` sys | **Live `128k` Omni (`30B + DFlash + Vision` ALL LIVE!):** Cold **`44.15s` (`26.17 tok/s`, `76.7%` acc)** → Warm LRU **`16.11s` (`2.74×`!)** + Live Coding **`18.10 tok/s`**, `36.6W` sys | **`4.02×` Vision decode, `3.51×` cached hit, `8×` context, `-16.7%` watts** |
| **Tile-Locked `Tree=7` CLI Peak** (`PR #36131`) | — | — | **`29.93 tok/s` (`86.8%` accept)** (`30.44 tok/s` / `89.2%` w/ `DBlaze-P8`) | **New M4 `8×8` SIMD tile breakthrough** |
| **Sustained Mac System Power** (`macmon`) | — | `42.19W` avg (`55.31W` peak) | **`39.12W` avg (`46.79W` peak)** Track 1 / **`36.59W`** Omni | **`-7.3%` to `-16.7%` lower total watts** |

> **Apple M4 `8×8` Metal SIMD Tile Physics (Measured Hardware Step Function):**
> Verifying `1 + 7 = 8` tokens (`--spec-draft-n-max 7` or `PR #36131` `--spec-draft-tree-nodes 7`) fits inside **1 exact Apple M4 `8×8` Metal SIMD tile** (**`29.93–30.44 tok/s`, `86.8–89.2%` accept**). Pushing to `n_max=8` or `TREE_NODES=8` (`9` tokens) spills into a **2nd tile** and crashes throughput **`-38.2%` (`17.18 tok/s`)**!

---

## Apple Silicon Hardware Scaling Matrix (`8 GB` → `192 GB+` — Sustained, Maxed-Out Peak & `1M` Context Thresholds)

Because 30B `IQ2_M` + `DFlash-2` decode is ~85–90% unified-memory-bandwidth bound, every tier below scales directly from our **measured base Apple M4 16 GB (`120 GB/s`)** v3.0 results (`20.4–28.8 tok/s` sustained coding/JSON, `29.9–32.7 tok/s` `Tree=7` & agentic tool bursts, `26.2 tok/s` live Omni Vision):

| Apple Silicon System & RAM | Bandwidth | Scale vs M4 | Status | Sustained Coding / JSON (`llama-server`) | **Maxed-Out Peak** (`Tree=7` / JSON & Tool Bursts) | **Max `0`-Swap Context & `1M` Window Support** |
|---|---:|---:|---|---|---|---|
| **M1 / M2 / M3 / M4 (8 GB)** | `100–120 GB/s` | — | *Swap-limited* | `~0.5–2 tok/s` | — | Boots via `mmap` without `DFlash-2`; spills to SSD swap *(not rec.)* |
| **M1 / M2 / M3 Base (16 GB)** | `100 GB/s` | `0.83×` | *Simulated* | `~17 – 24 tok/s` | **`~25 – 29 tok/s`** | **`256k`** Hybrid Text (`0` swap) · **`128k`** Omni (`--no-mmproj-offload`) |
| **M4 Base (16 GB)** | `120 GB/s` | **`1.00×`** | **Measured** | **`20.4 – 28.8 tok/s`** (`19.97` @ `256k`) | **`29.9 – 32.7 tok/s`** | **`256k`** Hybrid Text (`0.0 MB` swap) · **`128k`** Live Omni (`26.2 tok/s` Vision) |
| **M3 / M4 Base (24 GB)** | `100–120 GB/s` | `0.83–1.00×` | *Simulated* | `~17 – 29 tok/s` | **`~25 – 34 tok/s`** | **Unlocks `1M` Context** (`~14.7 GiB` Hybrid `q4_1` + YaRN, `0` swap!) + Full GPU Vision |
| **M3 Pro (18 / 36 GB)** | `150 GB/s` | `1.25×` | *Simulated* | `~26 – 36 tok/s` | **`~38 – 44 tok/s`** | `18 GB`: `256k` Text / `128k` Omni · `36 GB`: **`1M` `q8_0`/`f16` Context** + Full GPU Omni |
| **M1 / M2 Pro (16 / 32 GB)** | `200 GB/s` | `1.67×` | *Simulated* | `~34 – 48 tok/s` | **`~50 – 58 tok/s`** | `32 GB`: **`1M` Hybrid `q8_0` / Pure `f16` Text (`~23.5 GiB`)** + Full GPU `256k` Omni |
| **M4 Pro (24 / 48 GB)** | `273 GB/s` | **`2.28×`** | *Simulated* | **`~47 – 66 tok/s`** | **`~68 – 80 tok/s`** | `24 GB`: **`1M` Hybrid `q4_1`** · **`48 GB`: `1M` PURE `f16` FULL OMNI (`~24.7 GiB`)** + multi-slot |
| **M3 Max 14-core (36 GB)** | `300 GB/s` | `2.50×` | *Simulated* | **`~51 – 72 tok/s`** | **`~75 – 88 tok/s`** | **`1M` Hybrid `q8_0` / Pure `f16` Omni** + Full GPU Vision (`~66 tok/s`) |
| **M1 / M2 / M3 Max 16-core (32 / 48 / 64 GB)** | `400 GB/s` | `3.33×` | *Simulated* | **`~68 – 96 tok/s`** | **`~100 – 116 tok/s`** *(100+!)* | `48–64 GB`: **`1M` PURE `f16` FULL OMNI (`~24.7 GiB`)** + parallel agent slots (`-np 2–4`) |
| **M4 Max 14-core (36 GB)** | `410 GB/s` | **`3.42×`** | *Simulated* | **`~70 – 98 tok/s`** | **`~103 – 120 tok/s`** *(100+!)* | **`1M` Hybrid `q8_0` / Pure `f16` Full Omni** (`~90 tok/s` Vision decode!) |
| **M4 Max 16-core (48 / 64 / 128 GB)** | `546 GB/s` | **`4.55×`** | *Simulated* | **`~93 – 131 tok/s`** | **`~136 – 160+ tok/s`** *(100+!)* | **`1M` PURE `f16` FULL OMNI (`~24.7 GiB`)** + high-speed multi-slot serving (`-np 2–4`) |
| **M2 / M3 Ultra (64 / 96 / 192+ GB)** | `800 GB/s` | **`6.67×`** | *Simulated* | **`~136 – 192 tok/s`** | **`~200 – 235+ tok/s`** *(200+!)* | **`1M` PURE `f16` FULL OMNI** + multi-user concurrent serving (`-np 4–8`) |

> **Exact Silicon Thresholds — When Do You Hit `100+ tok/s` and `1M` (`1,048,576`) Context?**
> - **Breaking `100+ tok/s`:** Starts at **`400 GB/s+`** (`M1/M2/M3 Max` 16-core at **`100–116 tok/s`**, `M4 Max` 14-core at **`103–120 tok/s`**, `M4 Max` 16-core at **`136–160+ tok/s`**, and `M2/M3 Ultra` at **`200–235+ tok/s`** under `Tree=7` / high-accept coding & JSON bursts).
> - **Running a `1M` (`1,048,576`) Context Window at `0 MB` Swap:** Because **39/52 layers stay fixed at `~22 MB` SWA** and only 13 global layers (`2` KV heads) scale, `1M` tokens of KV costs just **`~3.6 GiB`** in Hybrid `f16` SWA / `q4_1` Global (`~14.7 GiB` total — **fits cleanly on `24 GB` Macs!**), **`~6.6 GiB`** in `q8_0` (`~17.7 GiB` total — `32–36 GB` Macs), and **`~12.4 GiB`** in **pure `f16`** (`~24.7 GiB` full Omni — **`48 GB+` Macs**). *(Muse Glimmer 1.5's native trained context is `256k`; pass `--rope-scaling yarn --rope-scale 4 -c 1048576` in `llama.cpp` for `1M` YaRN extension.)*

---

## Why `256k` Text & `128k` Omni Fit Inside 16 GB RAM

- **39 of 52 layers** (plus all 5 `DFlash-2` layers) use a fixed **`2048`-token Sliding Window Attention (SWA)** whose KV cache never grows (~22 MB fixed).
- Only **13 layers** use Global Attention with **`head_count_kv = 2`** (`head_dim = 128`).
- With **Hybrid KV (`PR #35154`: `--cache-type-k-swa f16 --cache-type-v-swa f16 -ctk q4_1 -ctv q4_1`)**, all 39 SWA layers stay at full native Metal `f16` speed while the 13 global layers scale at only `~3.8 MB / 1k` tokens — allowing **`256k` context at `19.97 tok/s` and `-16.0 MB` swap (`0.0 MB` swap!)** on a base 16 GB M4!
- Adding **`--no-mmproj-offload -t 8`** keeps Metal GPU under macOS's `~11.5 GiB` wired cap while running Vision on 8-thread M4 SME CPU, unlocking **simultaneous `128k` Omni (`30B + LowVRAM-L3 + Vision`)** with **`PR #35364` `128 MiB` LRU Image Cache (`2.74×` faster repeat screenshots)**!

---

## Repository Contents

```
├── README.md                              # Complete v1.0 -> v2.0 -> v3.0 architecture, Dual-Track quickstart & scaling matrix
├── llms.txt                               # Compact AI-agent discovery index (llmstxt.org)
├── llms-full.txt                          # Single-fetch full v3.0 specification for AI search & coding agents
├── AGENTS.md                              # Verified llama.cpp b13844+ Dual-Track flags & OpenAI endpoint contract
├── configs/
│   ├── start-turbo-text.sh                # v3.0 Track 1: 64k f16 / 256k Hybrid KV Text-Only Sprint (0 MB swap)
│   ├── start-omni.sh                      # v3.0 Track 2: 32k f16 / 128k Live Omni (30B + DFlash-2 + Vision!)
│   ├── start-turbo.sh                     # Classic v2.0 self-contained Squeeze-Q2_K launcher
│   ├── start-vision.sh                    # Classic v2.0 Vision-only launcher
│   └── opencode.json                      # Drop-in OpenCode config
├── glimmer_os/                            # Open-source Glimmer OS v3 local Apple Silicon runtime
│   ├── prefill_compressor.py              # NEW v3.0: 0W CPU AST + log prefill compressor (6.28x-7.2x in <16ms)
│   ├── thermospec.py                      # Upgraded v3.0: Dual-Track (--mode turbo / --mode omni) macmon thermal governor
│   ├── os_daemon.py                       # Upgraded v3.0: OpenAI proxy w/ auto prefill compression, memory, 0W skills, JSON lock
│   ├── tri_engine.py                      # 2-thread SME HippoRAG-2 + FTS5 + CoreML ANE RRF retriever
│   ├── ane_embed.swift                    # Native macOS Swift Apple NaturalLanguage/CoreML ANE 512d embedder (0.0W GPU)
│   ├── deep_solver.py                     # 0W PAL Python verifier (10/10 math) + DeepConf Best-of-N
│   ├── memory_os.py                       # Bi-temporal SQLite + ACE Playbook + compiled 0W skills
│   ├── rest_ast_index.py                  # Sub-2ms workspace Python AST symbol index
│   ├── aritheia_gate.py                   # Armil-VRSI immutable rollback verification gate
│   └── sleep_daemon.py                    # Thermal-aware overnight memory & skill consolidation
├── benchmarks/
│   ├── BENCHMARK_REPORT.md                # Complete v1.0 / v2.0 / v3.0 benchmark tables & methodology
│   ├── run_eval_suite.py                  # Reproducible 70-task eval suite
│   ├── run_v3_serious_stress_gauntlet.py  # Reproducible 6-suite Dual-Track v3.0 stress gauntlet
│   └── results/                           # All raw WikiText-2 logs & v1/v2/v3 JSON results for independent audit
└── LICENSE                                # Apache 2.0
```

---

## FAQ

### What is the best uncensored / abliterated 30B vision + coding stack for a 16 GB, 24 GB, 32 GB, or 48 GB Mac?
`laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF` (**v3.0 Dual-Track Stack**: `9.17 GiB` `IsoPhysics` + `862 MiB` `LowVRAM-L3` + `26 MiB` `WSP v4`) delivers **`7.1032` WikiText-2 PPL** (`-0.52` better than standard community `IQ2_M`), **`6/6 (100%)`** hard systems coding at `20.4 tok/s`, **`8/8`** multi-file autonomous debugging up to **`32.2 tok/s`**, **`0.0 MB` swap up to `256k` text context** (`19.97 tok/s`), **`0%` real refusals**, and **simultaneous `128k` Live Omni Vision + `DFlash-2`** at **`26.17 tok/s`** on a base 16 GB M4 — scaling to **`~47–80 tok/s`** on M4 Pro (24/48 GB), **`~70–160+ tok/s`** on M4 Max (36–128 GB), **`~136–235+ tok/s`** on Ultra, and unlocking a **`1M` (`1,048,576`) `0`-swap context window starting at just `24 GB` RAM** (`48 GB+` for `1M` pure `f16` full Omni).

### Can I still download v1.0 or v2.0 to compare incremental progress?
Yes — `v1.0` (`--revision c4aaff9944`, `7.4684` PPL + stock `Q4_0`) and `v2.0` (`--revision 0aff769eb2`, `7.1032` `IsoPhysics` + `Squeeze-Q2_K` + `AW-ExactLoRA`) are permanently archived on Hugging Face, and all v2.0 scripts (`configs/start-turbo.sh`, `configs/start-vision.sh`) remain in this repo alongside v3.0.

### What did you test and reject while building v3.0?
We empirically tested and rejected **`v5-SmoothFold-WSP`** (`4/8 = 50%` vs `8/8 = 100%` on hard coding due to un-smoothed `imatrix` mismatch), **`10.0 GiB` Hybrid K** (`+4.2 GB` swap), **`7.8 GiB` Pareto** (`8.26` PPL `iq1_m` cliff), **`JuDi` relaxed-think** (longer rambling, slower wall time), **`Compact-563`** (`16.99 tok/s`), **`Thinkingless`** (beaten by `WSP v4`), and **`TREE_NODES >= 8` / `n_max >= 8`** (`-38.2%` M4 `8×8` tile cliff).

### Upstream Credits & License
Released under **Apache 2.0**. Built on [meta-models/Muse-Glimmer-1.5-30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B) and [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp), crediting [ARRANCORE/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM](https://huggingface.co/ARRANCORE/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM) and [jstarks/Muse-Glimmer-1.5-30B-Weight-Space-Programming](https://huggingface.co/jstarks/Muse-Glimmer-1.5-30B-Weight-Space-Programming) (all Apache 2.0).
