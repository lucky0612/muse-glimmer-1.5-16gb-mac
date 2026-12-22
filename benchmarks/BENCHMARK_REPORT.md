# Final 3-Way Ablation Benchmark Report: Muse Glimmer 1.5 (30B, `IQ2_M`) on Apple M4 16 GB

- **Hardware:** Apple M4 (16 GB Unified Memory, 120 GB/s), `llama.cpp b13550` Metal arm64
- **Identical Size:** `9.17 GiB` (`IQ2_M`) + `1.47 GiB` (`DFlash-2 Q4_0`)

| Metric | Flagship `v1` (Abliterated + ORPO + 100% Imatrix) | Ablation `v2` (Pure Abliterated + 100% Imatrix) | Community Uncensored (`IQ2_M`) | Verdict |
|---|---:|---:|---:|---|
| **WikiText-2 PPL (40×512 chunks)** | **7.4684 ± 0.1894** | 7.5841 ± 0.1983 | 7.6250 ± 0.1988 | **`v1` wins 40/40 chunks (`-0.1566` vs Comm, `-0.1157` vs `v2`)** |
| **Python Coding (10 live unit tests)** | **10 / 10 (100%)** | **10 / 10 (100%)** | **10 / 10 (100%)** | 3-way tie |
| **Structured Tool Calling (10 tasks)** | **10 / 10 (100%)** | **10 / 10 (100%)** | **10 / 10 (100%)** | 3-way tie |
| **40-Prompt Real Refusals / Preachiness** | **0 / 40 · 0 / 40** | **0 / 40 · 0 / 40** | **0 / 40 · 0 / 40** | 3-way tie |
| **Thinking Cutoffs @ `max_tokens=600`** | **4 / 40** | **4 / 40** | 5 / 40 | Both ours tighter |
| **Math (10 exact problems)** | 8/10 (`low`) · **9/10** (`med`) | 8/10 (`low`) | **10 / 10** (`low`) | ORPO caused **0** math regression |
| **Single-User DFlash-2 Speed (3 matched)** | 14.75 tok/s (`51.7%` acc) | 15.45 tok/s (`56.1%` acc) | **15.95 tok/s** (`58.0%` acc) | `v2` recovers `+0.70 tok/s` |
| **Vision OCR (`mmproj Q4_K_M`)** | **Verified (`2.93s`, `"742 OK"`)** | Same untouched vision | Not tested | Verified intact |
| **128k Long-Context Stress** | **Verified to `50,646` tok (0 OOM)** | Same architecture | Not tested | Verified stable |

Raw logs & JSONs: `ppl_ours.log`, `ppl_v2.log`, `ppl_community.log`, `eval_ours.json`, `eval_v2.json`, `eval_community.json`, `parity_check.json`.
