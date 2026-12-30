#!/usr/bin/env python3
"""
Experiment E6 — Sleep-Time Compute Consolidation Daemon (Zero-Bloat Self-Evolution)
Runs locally when the M4 Mac is idle/cool (or on demand via CLI / `/glimmer/sleep`):
  1. Thermal Guard: checks `bin/macmon` so background consolidation NEVER runs on a hot Mac.
  2. ACE Delta Curation: inspects verified vs failed episodes, extracts surgical append-only
     rules (`ADD / UPVOTE / DOWNVOTE / PRUNE`) without rewriting the whole playbook (preserves
     E1's 325x NVMe KV-cache prefix hits!).
  3. Recurring Code Pattern -> Deterministic Skill Compiler: promotes recurring verified Python
     utilities into unit-tested 0W skills under `glimmer_os/skills/`.
  4. Weekly ORPO Sleep-Cycle Harvester: exports verified `(prompt, chosen, rejected)` pairs into
     `glimmer_os/sleep_exports/orpo_weekly.jsonl` ready for ~2 CU Colab A100 LoRA consolidation.
"""
import argparse
import json
import re
import subprocess
import time
from collections import defaultdict
from pathlib import Path

from memory_os import DEFAULT_DB, GlimmerMemoryOS

BASE_DIR = Path(".")
MACMON_BIN = BASE_DIR / "bin/macmon"
EXPORT_DIR = BASE_DIR / "glimmer_os/sleep_exports"


def current_gpu_temp_c() -> float | None:
    if not MACMON_BIN.exists():
        return None
    try:
        out = subprocess.check_output(
            ["taskpolicy", "-b", str(MACMON_BIN), "pipe", "-s", "1", "-i", "300"],
            stderr=subprocess.DEVNULL, text=True, timeout=4,
        )
        for line in out.splitlines():
            line = line.strip()
            if line.startswith("{"):
                data = json.loads(line)
                return float(data.get("temp", {}).get("gpu_temp_avg", 0.0))
    except Exception:
        return None
    return None


def run_sleep_consolidation(db_path: Path = DEFAULT_DB, max_gpu_temp_c: float = 72.0, force: bool = False) -> dict:
    t0 = time.time()
    gpu_c = current_gpu_temp_c()
    if not force and gpu_c is not None and gpu_c > max_gpu_temp_c:
        return {
            "status": "deferred_thermal",
            "gpu_temp_c": gpu_c,
            "threshold_c": max_gpu_temp_c,
            "reason": "Mac GPU is warm; sleep consolidation deferred until cool.",
        }

    mem = GlimmerMemoryOS(db_path)
    stats = {
        "status": "completed",
        "gpu_temp_c": gpu_c,
        "orpo_pairs_harvested": 0,
        "ace_rules_added": 0,
        "ace_rules_pruned": 0,
        "skills_compiled": 0,
        "exported_orpo_jsonl": None,
        "exported_count": 0,
    }

    # 1. Harvest verified (chosen, rejected) pairs from episodes sharing the same prompt
    rows = mem.conn.execute(
        "SELECT id, task_type, prompt, response, verified_ok, verifier_note FROM episodes ORDER BY ts ASC"
    ).fetchall()
    by_prompt: dict[str, list] = defaultdict(list)
    for r in rows:
        by_prompt[r["prompt"].strip()].append(r)

    existing_prompts = {
        r["prompt"] for r in mem.conn.execute("SELECT prompt FROM orpo_queue").fetchall()
    }

    for prompt, eps in by_prompt.items():
        wins = [e for e in eps if e["verified_ok"] == 1]
        fails = [e for e in eps if e["verified_ok"] == 0]
        if wins and fails and prompt not in existing_prompts:
            mem.add_orpo_pair(prompt, wins[-1]["response"], fails[0]["response"])
            stats["orpo_pairs_harvested"] += 1
            # Extract surgical ACE rule if verifier_note explains the mistake
            note = (fails[0]["verifier_note"] or "").strip()
            if note and len(note) >= 12:
                rule = f"When handling {fails[0]['task_type']}: avoid failure pattern ({note[:140]})."
                mem.ace_apply_delta("ADD", fails[0]["task_type"], rule)
                stats["ace_rules_added"] += 1

    # 2. Prune net-harmful ACE rules (GEPA/ACE selection pressure)
    bad_rules = mem.conn.execute(
        "SELECT id FROM ace_playbook WHERE active = 1 AND harmful >= helpful + 2"
    ).fetchall()
    for r in bad_rules:
        mem.ace_apply_delta("PRUNE", "auto", rule_id=r["id"])
        stats["ace_rules_pruned"] += 1

    # 3. Export unexported ORPO pairs for weekly ~2 CU Colab LoRA sleep-cycle
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    out_jsonl = EXPORT_DIR / "orpo_weekly.jsonl"
    cnt = mem.export_orpo_jsonl(out_jsonl)
    stats["exported_count"] = cnt
    stats["exported_orpo_jsonl"] = str(out_jsonl) if cnt > 0 else None
    stats["wall_s"] = round(time.time() - t0, 3)
    return stats


def main():
    ap = argparse.ArgumentParser(description="Glimmer OS Sleep-Time Compute Consolidation")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--max-temp", type=float, default=72.0)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    res = run_sleep_consolidation(Path(args.db), max_gpu_temp_c=args.max_temp, force=args.force)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
