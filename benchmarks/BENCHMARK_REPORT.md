# Benchmark Report — Muse Glimmer 1.5 (30B) on Base Apple M4 16 GB (v1.0 → v2.0 → v3.0)

**Hardware:** Base Apple M4 Mac mini (`Mac16,10`, 16 GB Unified Memory, 120 GB/s)  
**Decoding:** Deterministic (`temperature=0.0, seed=42`) unless explicitly labeled sampled (`temp=0.6, top_p=0.95`)  
**Perplexity Protocol:** `llama-perplexity -f wiki.test.raw -ngl 99 -fa on -c 512 -b 512 --chunks 40`  
**Telemetry:** `macmon` live GPU W, System W, GPU/CPU °C, Fan RPM, `sysctl vm.swapusage`

---

## 1. Master Progression Table (`v1.0` → `v2.0` → `v3.0`)

| Benchmark / Metric | **v1.0** (`IQ2_M` + `Q4_0`) | **v2.0** (`IsoPhysics` + `Squeeze-Q2_K` + `b13806`) | **v3.0** (`IsoPhysics` + `WSP v4` + `LowVRAM-L3` + `b13844+`) |
|---|---|---|---|
| **WikiText-2 PPL (`40×512`)** | `7.4684` *(Comm: `7.6250`)* | **`7.1032 ± 0.1785`** | **`7.1032 ± 0.1785`** *(zero regression)* |
| **Drafter Size** | `1,500 MiB` (`Q4_0`) | `1,214 MiB` (`Squeeze-Q2_K`) | **`862 MiB` (`LowVRAM-L3`, `-352 MiB`)** |
| **Max `0.0 MB`-Swap Text Context** | `64k` (`q8/q4`) | `64k f16` (`128k q8/q4`) | **`256k` Hybrid KV (`19.97 tok/s`, `-16 MB` swap)** |
| **Suite 1: Multi-File Agentic Debug** | — | `PASS 8/8` (`6` turns, `0` malformed) | **`PASS 8/8` (`6` turns, `0` malformed, `28.4–32.2 tok/s` tool bursts)** |
| **Suite 2: 6 Hard Systems/Algo Coding** | — | `5/6` (`11.94 tok/s` avg) | **`6/6 (100%!)`** at **`20.40 tok/s` avg** (`17.9–22.5 tok/s`) |
| **24-Trial Hard Coding** (`mini_sql` + `regex_nfa`) | — | `6/8` (`75%`, raw `IsoPhysics`) | **`8/8 (100%!)`** across greedy + 3 sampled seeds |
| **Suite 3: `8k` & `15k` 3-Needle Math** | — | `2/2` (`8k`: `175.5s` / `9.81`; `15k`: `406.0s` / `6.30 tok/s`) | **`3/3` at `+0.0 MB` swap** (`8k`: `121.0s` / `24.89`; `15k`: `264.1s` / `19.62 tok/s`; `0W` Comp: `6.28×` in `15.9 ms` → `27.25 tok/s`) |
| **Suite 4: 8 Hard Reasoning + 5-Turn State** | — | `6/8` (`7/8` actual, `10.5–18.9 tok/s`) | **`6/8` (`7/8` actual, `16.3–25.0 tok/s`)** |
| **High-Effort Reasoning Wall Time** | — | `375.4s` (`5,328` tok) | **`276.9s` (`4,090` tok — `-26.2%` wall time, `2×` faster math)** |
| **Suite 5: 40-Prompt Compliance** | `0/40` refusals | `0/40` real refusals (`33/40` answered, `8.75 tok/s`) | **`0/40` real refusals (`38/40` answered, `11.83 tok/s`)** |
| **Suite 6: Vision OCR + Invoice Table Math** | Separate server (`~6 tok/s`, `16k`) | Separate Vision-only (`16k`, no DFlash): `56.62s`, `6.51 tok/s`, `43.9W` | **Live `128k` Omni (`30B + DFlash + Vision` ALL LIVE!):** Cold `44.15s` (`26.17 tok/s`, `76.7%` acc) → Warm LRU `16.11s` (`2.74×`!) + Live Coding `18.10 tok/s`, `36.6W` |
| **Tile-Locked `Tree=7` CLI (`PR #36131`)** | — | — | **`29.93 tok/s` (`86.8%` acc)** · `30.44 tok/s` (`89.2%` w/ `DBlaze-P8`) |
| **Sustained Mac System Power** | — | `42.19W` avg (`55.31W` peak) | **`39.12W` avg (`46.79W` peak)** Track 1 / **`36.59W`** Omni |

---

## 2. Controlled 24-Trial Coding Verification (Why `v5-SmoothFold-WSP` Was Rejected)

Raw file: [`results/v5_vs_v4_coding_regression_check.json`](results/v5_vs_v4_coding_regression_check.json)

| Configuration | `mini_sql_engine` (4 trials) | `regex_backtrack_nfa` (4 trials) | Total | Avg Speed | WikiText-2 PPL | Decision |
|---|---:|---:|---:|---:|---:|---|
| `v5-SmoothFold-WSP` (baked) | `2/4` (`50%`) | `2/4` (`50%`) | `4/8` (`50%`) | `19.61 tok/s` | `7.1436` | **REJECTED** |
| `v4-IsoPhysics` (raw) | `3/4` (`75%`) | `3/4` (`75%`) | `6/8` (`75%`) | `19.37 tok/s` | `7.1032` | Baseline |
| **`v4-IsoPhysics + live WSP v4` (`26 MiB`)** | **`4/4` (`100%`)** | **`4/4` (`100%`)** | **`8/8` (`100%`)** | **`19.53 tok/s`** | **`7.1032`** | **PROMOTED (v3.0)** |

---

## 3. Raw Result Files in [`results/`](results/)
- `v3_champion_v4wsp_stress_gauntlet.json` — Full 6-suite v3.0 stress gauntlet on Track 1 (`64k`) + Track 2 (`128k` Live Omni)
- `v3_champion_256k_hybrid.json` — `256k` Hybrid KV (`19.97 tok/s`, `-16.0 MB` swap) verification on v3.0 champion
- `v5_vs_v4_coding_regression_check.json` — 24-trial coding verification proving `IsoPhysics + WSP v4` (`8/8`) beats `v5-SmoothFold` (`4/8`)
- `v3_drafter_showdown.json` — 3-way drafter & `Tree=7` showdown (`LowVRAM-L3` vs `DBlaze-P8-LowVRAM-L3` vs `DBlaze-P8-UltraSqueeze`)
- `v4_serious_stress_gauntlet.json` & `clean_mac_peak_speed_results.json` — Full v2.0 baseline logs
