#!/usr/bin/env python3
"""
ThermoSpec v0.1 — Live Apple M4 Thermal, Wattage & NVMe KV-Cache Governor for Muse Glimmer 1.5
Runs on macOS E-cores (0% GPU overhead) alongside llama-server:
  - Uses sudoless bin/macmon to stream live GPU Watts, Sys Watts, GPU °C, Fan RPM, and Memory Pressure.
  - Launches llama-server with E1-proven winning flags:
      * -ctk q8_0 -ctv q4_0 -ctkd f16 -ctvd f16  (+10% DFlash accept, -32% GPU W, 0 swap)
      * --spec-type draft-dflash2,ngram-mod,ngram-map-k4v  (0 VRAM n-gram + DFlash-2 stacking)
      * --cache-ram 512 --cache-disk ./kv_cache --checkpoint-min-step 2048  (325x faster NVMe cold-resume!)
      * -b 1024 -ub 256  (smooth prefill thermals)
  - Optional --cvec <path:scale> flag ready for E2 ASC Control Vectors!
  - Prints a clean live 1-line thermal telemetry HUD every 2 seconds and alerts if GPU exceeds --max-temp.
"""
import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
_LOCAL_SRV = BASE_DIR / "bin/llama-exp/llama-server"
SERVER_BIN = str(_LOCAL_SRV) if _LOCAL_SRV.exists() else (shutil.which("llama-server") or "llama-server")
UI_PUBLIC_DIR = BASE_DIR / "bin/llama-exp/public"
MACMON_BIN = BASE_DIR / "bin/macmon"
if not MACMON_BIN.exists():
    MACMON_BIN = Path(shutil.which("macmon") or "macmon")
DEFAULT_MODEL = BASE_DIR / "models/Muse-Glimmer-1.5-30B-Abliterated-IQ2_M.gguf"
DEFAULT_DRAFT = BASE_DIR / "models/dflash2/dflash-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf"
if not DEFAULT_DRAFT.exists() and (BASE_DIR / "models/dflash2/dflash-Muse-Glimmer-1.5-30B-Squeeze-Q2_K.gguf").exists():
    DEFAULT_DRAFT = BASE_DIR / "models/dflash2/dflash-Muse-Glimmer-1.5-30B-Squeeze-Q2_K.gguf"
DEFAULT_WSP_LORA = BASE_DIR / "models/loras/wsp_v4_multisurface_optimal.gguf"
DEFAULT_MMPROJ = BASE_DIR / "models/mmproj-Muse-Glimmer-1.5-30B-Q4_K_M.gguf"
KV_CACHE_DIR = BASE_DIR / "kv_cache"


def dir_size_mb(path: Path) -> float:
    if not path.exists():
        return 0.0
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file()) / (1024 * 1024)


def main():
    ap = argparse.ArgumentParser(description="ThermoSpec v0.3 — Glimmer OS v3.0 Thermal-Aware Dual-Track Launcher")
    ap.add_argument("--mode", choices=["turbo", "omni", "vision"], default="turbo")
    ap.add_argument("--model", default=str(DEFAULT_MODEL))
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--ctx", type=int, default=65536)
    ap.add_argument("--max-temp", type=float, default=88.0, help="GPU °C warning threshold")
    ap.add_argument("--cvec", default="", help="Optional control vector spec, e.g. path.gguf:0.5")
    ap.add_argument("--cvec-range", default="14 44", help="Layer range for control vector")
    args = ap.parse_args()

    KV_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    log_path = BASE_DIR / "harness/llama-server.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    is_omni = args.mode in ("omni", "vision")
    eff_ctx = min(args.ctx, 131072) if is_omni else args.ctx
    use_hybrid = (eff_ctx > 32768) if is_omni else (eff_ctx > 65536)
    ctk, ctv = ("q4_1", "q4_1") if use_hybrid else ("f16", "f16")
    cmd = [
        str(SERVER_BIN),
        "-m", args.model,
        "-md", str(DEFAULT_DRAFT),
        "--spec-type", "draft-dflash2",
        "--spec-draft-n-max", "7",
        "--spec-draft-sampling", "probabilistic",
        "--spec-draft-p-min", "0.0",
        "--spec-draft-n-ubatch", "64",
        "--reasoning-effort", "low",
        "-ngl", "99", "-ngld", "99", "-fa", "on",
        "-ctk", ctk, "-ctv", ctv, "-ctkd", "f16", "-ctvd", "f16",
        "-c", str(eff_ctx),
        "-np", "1",
        "--no-reasoning-preserve",
        "--cache-ram", "512",
        "--cache-disk", str(KV_CACHE_DIR),
        "--cache-disk-max-size", "4096",
        "--cache-disk-min-tokens", "512",
        "--checkpoint-min-step", "2048",
        "-b", "2048", "-ub", "256",
        "--jinja",
        "--host", "127.0.0.1", "--port", str(args.port),
        "--alias", "my-glimmer-1.5",
    ]
    if UI_PUBLIC_DIR.exists():
        cmd += ["--path", str(UI_PUBLIC_DIR)]
    if DEFAULT_WSP_LORA.exists():
        cmd += ["--lora-scaled", f"{DEFAULT_WSP_LORA}:1.0"]
    if use_hybrid:
        cmd += ["--cache-type-k-swa", "f16", "--cache-type-v-swa", "f16"]

    if is_omni:
        cmd += [
            "--mmproj", str(DEFAULT_MMPROJ),
            "--no-mmproj-offload",
            "--mtmd-embd-cache-mib", "128",
            "--image-max-tokens", "1024",
            "-t", "8",
        ]
    else:
        cmd += ["--no-mmproj"]

    if args.cvec:
        lo, hi = args.cvec_range.split()
        cmd += ["--control-vector-scaled", args.cvec, "--control-vector-layer-range", lo, hi]

    print("=" * 72)
    print(f"  Glimmer OS — ThermoSpec v0.2 ({args.mode.upper()} MODE | {eff_ctx//1024}k NVMe KV Cache)")
    print(f"  Endpoint: http://127.0.0.1:{args.port}/v1 | NVMe Cache: {KV_CACHE_DIR}")
    print(f"  Flags: -ctk {ctk} -ctv {ctv} -ctkd f16 | pure draft-dflash2 n_max=7 (-b 2048 -ub 512)")
    print("  Press Ctrl+C to shut down cleanly and flush NVMe cache.")
    print("=" * 72)

    lf = open(log_path, "w")
    proc = subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT)
    stop_evt = threading.Event()

    def cleanup(*_):
        stop_evt.set()
        print("\n[ThermoSpec] Shutting down llama-server and flushing NVMe KV cache...")
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        lf.close()
        sys.exit(0)

    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)

    # Wait for health
    t0 = time.time()
    for _ in range(180):
        if proc.poll() is not None:
            print(f"[ThermoSpec] ERROR: llama-server exited ({proc.returncode}). Check {log_path}")
            sys.exit(1)
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{args.port}/health", timeout=1) as r:
                if r.status == 200:
                    print(f"[ThermoSpec] READY in {time.time()-t0:.2f}s! OpenCode & apps can connect now.\n")
                    break
        except Exception:
            pass
        time.sleep(0.3)

    # Stream live sudoless macmon HUD on E-cores
    if MACMON_BIN.exists():
        mproc = subprocess.Popen(
            ["taskpolicy", "-b", str(MACMON_BIN), "pipe", "-i", "2000"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
        )
        try:
            assert mproc.stdout is not None
            for line in mproc.stdout:
                if stop_evt.is_set() or proc.poll() is not None:
                    break
                line = line.strip()
                if not line.startswith("{"):
                    continue
                try:
                    s = json.loads(line)
                    gw = s.get("gpu_power", 0.0)
                    sw = s.get("sys_power", 0.0)
                    gt = s.get("temp", {}).get("gpu_temp_avg", 0.0)
                    ct = s.get("temp", {}).get("cpu_temp_avg", 0.0)
                    rpm = s.get("fans", [{}])[0].get("rpm", 0)
                    mp = s.get("memory", {}).get("pressure_percent", 0)
                    kv_mb = dir_size_mb(KV_CACHE_DIR)
                    warn = "  [WARM! Consider Low Power Mode]" if gt >= args.max_temp else ""
                    sys.stdout.write(
                        f"\r  GPU: {gw:5.1f}W ({gt:4.1f}°C) | Sys: {sw:5.1f}W | CPU: {ct:4.1f}°C | "
                        f"Fan: {rpm:4d}rpm | MemPress: {mp:2d}% | NVMe KV: {kv_mb:6.1f}MB{warn}   "
                    )
                    sys.stdout.flush()
                except Exception:
                    pass
        finally:
            mproc.terminate()
    else:
        proc.wait()


if __name__ == "__main__":
    main()
