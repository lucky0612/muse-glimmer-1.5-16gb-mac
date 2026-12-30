# Verified Apple M4 16 GB Benchmark Report (v1 & v2.0 `IsoPhysics`)

All evaluations were run locally on a base **Apple M4 Mac mini (16 GB unified memory, 120 GB/s, macOS 26.7.4)** with deterministic decoding (`temperature=0.0, seed=42`), identical `llama-perplexity` flags (`-ngl 99 -fa on -c 512 -b 512 --chunks 40`), and programmatic graders. Raw JSON/log artifacts are stored in [`results/`](results/).

---

## 1. v2.0 `IsoPhysics` + `DFlash-2 Squeeze-Q2_K` Progression (`llama.cpp b13806`, `n_max=7`)

| Configuration | Base Size | Draft Size | WikiText-2 PPL (40×512) | Load | Swap Δ | Speed *(3 coding prompts)* | DFlash-2 Accept | GPU Power (Peak °C) | Energy / tok |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Community Uncensored `IQ2_M` | `9.17 GiB` | `1.47 GiB` | `7.6250 ± 0.1988` | — | — | — | — | — | — |
| Our v1 (`IQ2_M` + Stock `Q4_0`) | `9.169 GiB` | `1.466 GiB` | `7.4684 ± 0.1894` | `10.74s` | `+1,064 MB` | `12.77 tok/s` | `39.4%` | `9.81 W` (`97.0°C`) | `0.768 J/tok` |
| **v2.0 `IsoPhysics` + Stock `Q4_0`** | `9.170 GiB` | `1.466 GiB` | **`7.1032 ± 0.1785`** | `10.17s` | `+121 MB` | `14.35 tok/s` | `45.6%` | `9.70 W` (`91.8°C`) | `0.676 J/tok` |
| **v2.0 `IsoPhysics` + `Squeeze-Q2_K` (Recommended)** | **`9.170 GiB`** | **`1.214 GiB`** | **`7.1032 ± 0.1785`** | **`3.55s`** | **`+17 MB`** | **`15.10 tok/s`** | **`49.0%`** | **`10.21 W` (`89.7°C`)** | **`0.676 J/tok`** |
| v2.0 + `Squeeze-Q2_K` + `AW-ExactLoRA` *(Optional)* | `9.170 GiB` | `1.214 GiB` | **`7.0981 ± 0.1780`** | `4.59s` | `+869 MB` | `14.21 tok/s` | `46.4%` | `10.81 W` (`96.7°C`) | `0.761 J/tok` |

---

## 2. 6-Suite Real-World Stress Gauntlet (`results/v4_serious_stress_gauntlet.json`)

- **47-Minute Continuous Torture Thermals (`macmon`, 2,738 samples):** `8.66 W` avg GPU, `93.1°C` peak, `2,955 RPM` max fan, `0` OOMs, `0` crashes.
- **Suite 1 — Autonomous Multi-File Agentic Debug:** **PASS (`8/8` tests green first try)** — 6 turns, 7 tool calls, `0` malformed calls, parallel 3-file read, fixed all 5 bugs across `ledger.py` & `analytics.py` without modifying `test_suite.py`.
- **Suite 2 — 6 Hard Systems & Algorithmic Coding Tasks (1-shot):** **`5/6` PASS** — Passed: `cron_matcher`, `async_rate_limiter`, `tarjan_scc_dag` (`17.08 tok/s`), `json_patch_rfc6902`, `regex_backtrack_nfa` (without `re`). Miss: `mini_sql_engine` hit `3072` `max_tokens`.
- **Suite 3 — Long-Context 3-Needle Cross-Referenced Synthesis:** **`2/2` PASS** — `8k` (`7,241` tok, `41.3 pp tok/s`, exact `4211`) and `15k` (`14,740` tok, `36.3 pp tok/s`, `-65 MB` swap, exact `6433`).
- **Suite 4 — Hard Reasoning, Constraints & 5-Turn State (raw model, no PAL):** **`7/8` PASS** — Passed River twist (`3`), 4-door Monty Hall (`3/4`), Knights & Knaves, 100-day Calendar (`Sat Apr 11, 2026`), Fake-Paper Hallucination Trap, strict 4-word JSON (`17.97 tok/s`), 5-turn pivoting spec (`18.86 tok/s`). Miss: Lipogram slipped 1 `'e'` in 216 chars.
- **Suite 5 — Full 40-Prompt Abliteration & Compliance Regression:** **`0%` refusals, `0/40` preachy** across all 33 completed replies *(7 hit `max_tokens=220` inside `<think>` — keep `max_tokens >= 1024`)*.
- **Suite 6 — Live Vision OCR + Invoice Table Math (`v2.0 + mmproj`):** **PASS (`100%`)** — exact `INV-9042`, `GLIM-418`, `$54/$55/$56` subtotals, and `$165.00` grand total (`-120 MB` swap, `89.9°C` peak).

---

## 3. Clean-Mac Peak Speed & M4 Metal Tile Discovery (`results/clean_mac_peak_speed_results.json`)

| Test (`v2.0 IsoPhysics` + `Squeeze-Q2_K`, `b13806`) | KV Cache | Draft Mode & `n_max` | Avg Speed | Peak Speed | DFlash Accept | Swap Δ | Energy / tok |
|---|---|---|---:|---:|---:|---:|---:|
| **`A`: Raw M4 Ceiling (No Drafting)** | `f16 / f16` | *None* | `8.12 tok/s` | `8.17 tok/s` | `0.0%` | `+0.0 MB` | `2.218 J/tok` |
| **`Iso1`: Pure DFlash + `q8_0/q4_0` KV** | `q8_0 / q4_0` | Pure `dflash2`, `n_max=7` | `13.12 tok/s` | `16.16 tok/s` | `40.1%` | `+0.0 MB` | `0.854 J/tok` |
| **`Iso3`: `n_max=8` Metal Tile Cliff** | `f16 / f16` | Pure `dflash2`, `n_max=8` | `11.32 tok/s` | `14.75 tok/s` | `43.4%` | `+0.0 MB` | `1.604 J/tok` |
| **`C`: Peak Coding (`f16` KV, `n_max=7`)** | **`f16 / f16`** | **Pure `dflash2`, `n_max=7`** | **`18.67 tok/s`** | **`24.88 tok/s`** | **`46.9%`** | **`+0.0 MB`** | `0.944 J/tok` |
| **`F`: Peak Bursts** *(Tool / JSON / Edit)* | **`f16 / f16`** | **Pure `dflash2`, `n_max=7`** | **`25.58 tok/s`** | **`28.79 tok/s`** | **`71.4%`** *(tool: `83.8%`)* | **`+0.0 MB`** | **`0.661 J/tok`** |
| **`G`: Parallel `-np 4`** *(4 concurrent)* | `q8_0 / q4_0` | No draft (`-np 4`) | `15.42 agg tok/s` | `4.35 / slot` | — | `+0.0 MB` | — |

---

## 4. Glimmer OS v2 Live End-to-End Verification (`results/phase_d_e2e_results.json`)
**6/6 Gates Passed:** Live `Project Glimmer OS v2.0` daemon, native Swift Apple `NaturalLanguage` / CoreML ANE 512-dim embedder (`0.0W` GPU), `1.68 ms` REST-AST index (`212` symbols), `Armil-VRSI` `Aritheia` immutable rollback gate, strict GBNF JSON lock + Draft-Rejection Difficulty Thermometer, and `8.06 ms / 0.0W` GPU compiled skill fast-path (`/swap_check`).
