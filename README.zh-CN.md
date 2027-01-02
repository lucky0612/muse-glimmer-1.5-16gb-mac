# Muse-Glimmer-1.5-30B 苹果芯片双轨与多量化套件（无审查 / 保留视觉 / 自动 `DFlash-2` / 0 交换内存）

**[English (README.md)](README.md)** | **简体中文** · **[Ollama 官方仓库](https://ollama.com/laravi/muse-glimmer-1.5-uncensored)** · **[合集 Collection](https://huggingface.co/collections/laravi/abliterated-uncensored-muse-glimmer-6b2aaf05b432f49de27af4af)**

![Project Glimmer v3.0](assets/glimmer_v3_card.png)

本系列提供 **Meta Muse Glimmer 1.5 (30B)** 的无审查（三向正交投影去拒绝，`KLD = 0.0090`，视觉编码器 100% 原始无损）+ ORPO 修复 + **`IsoPhysics` 418 张量实测 dKL 精度分配** 完整套件，覆盖 **16 GB – 192 GB Apple Silicon Mac** 与 **12 GB – 32 GB+ 独立显卡**：

- **全量 6 档 GGUF 旗舰仓库（`IQ2_M` → `Q8_0` + 根目录自动发现 `DFlash-2` + 视觉 + `WSP v4`）：** [laravi/Muse-Glimmer-1.5-30B-Uncensored-IsoPhysics-GGUF](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Uncensored-IsoPhysics-GGUF)
- **Apple Silicon 原生 `MLX` 4-Bit 伴侣仓库（`5.243 bpw`，BF16 视觉）：** [laravi/Muse-Glimmer-1.5-30B-Uncensored-MLX](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Uncensored-MLX)
- **Ollama 官方 Registry（一键运行）：** [ollama.com/laravi/muse-glimmer-1.5-uncensored](https://ollama.com/laravi/muse-glimmer-1.5-uncensored)
- **16 GB Mac `IQ2_M` 历史存档仓库（`v1.0` / `v2.0` / `v3.0`）：** [laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF](https://huggingface.co/laravi/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M-GGUF)
- **GitHub 完整脚本、OpenCode 配置、Glimmer OS v3 与原始评测日志：** [github.com/lucky0612/muse-glimmer-1.5-16gb-mac](https://github.com/lucky0612/muse-glimmer-1.5-16gb-mac)

### 一键快速运行（自动加载 `DFlash-2` 与视觉）
```bash
# Ollama 官方一键运行（默认 Q4_K_M 15.88 GiB；16 GB Mac 使用 :iq2_m）：
ollama run laravi/muse-glimmer-1.5-uncensored
ollama run laravi/muse-glimmer-1.5-uncensored:iq2_m

# llama.cpp 一键自动拉取（根目录自动发现 LowVRAM-L3 DFlash-2 + mmproj，16 GB M4 达 20–32 tok/s）：
llama-server -hf laravi/Muse-Glimmer-1.5-30B-Uncensored-IsoPhysics-GGUF:IQ2_M \
  --spec-type draft-dflash2 --spec-draft-n-max 7 --spec-draft-sampling probabilistic --spec-draft-p-min 0.0 \
  --no-mmproj-offload -t 8 --image-max-tokens 1024 \
  --reasoning-effort low -ngl 99 -ngld 99 -fa on -ctk f16 -ctv f16 -c 32768 -np 1 --no-reasoning-preserve --jinja

# LM Studio 一键拉取：
lms get laravi/Muse-Glimmer-1.5-30B-Uncensored-IsoPhysics-GGUF
```

### 全部 6 档 `IsoPhysics` 实测文件大小（全部锁定 52 层 `attn_k/v Q8_0` + 5 层 `DFlash-2` 采样层保护）
| 量化档位 | 实测大小 | 推荐硬件 |
|---|---:|---|
| `IQ2_M` | **`9.17 GiB`** | 16 GB Mac (M1–M4) / 12 GB 显卡（实测 `7.1032` PPL，`256k` 0 交换，`128k` 实时全模态） |
| `IQ3_M` | **`11.90 GiB`** | 16–24 GB Mac / 16 GB 显卡 |
| `IQ4_XS` | **`14.28 GiB`** | 24 GB Mac / 16–24 GB 显卡 |
| `Q4_K_M` | **`15.88 GiB`** | **主力 4-Bit 旗舰**：24–32 GB Mac / RTX 3090 / 4090 / 5090 |
| `Q6_K` | **`21.67 GiB`** | 32–48 GB Mac / 24 GB 显卡 |
| `Q8_0` | **`27.58 GiB`** | 36–192 GB Mac / 32 GB RTX 5090 |

### 核心实测结果（Base 16 GB Apple M4 实测零回归）
- **精度突破：** `9.17 GiB IQ2_M` 的 WikiText-2 困惑度达到 **`7.1032`**（比社区同尺寸 `IQ2_M` 低 `-0.522`）。
- **双轨架构：** 纯文本 `256k` 混合 KV **0.0 MB 交换内存**，硬核编程 **`6/6 (100%)`**（`20.4 tok/s`），多文件 Agent 调试 **`8/8`**（峰值 **`32.2 tok/s`**），`Tree=7` 达 **`29.93–30.44 tok/s`**；128k 实时全模态 **`26.17 tok/s`** 视觉解码（提速 **`4.02×`**）+ **`2.74×`** 重复截图 LRU 缓存加速。
- **`1M` 超长上下文：** `24 GB` Mac 即可零交换开启 **`1M (1,048,576)`** 上下文（Hybrid `q4_1` + YaRN）；`48 GB+` Mac 可运行 `1M` 纯 `f16` 全模态。
- **基础模型：** [meta-models/Muse-Glimmer-1.5-30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B) (Apache 2.0)
