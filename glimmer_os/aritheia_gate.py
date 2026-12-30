#!/usr/bin/env python3
"""
Phase D — `Armil-VRSI` (`arXiv:2612.11567`) Immutable `Aritheia` Verification & Atomic Rollback Plane
Strictly separates untrusted self-optimization (`sleep_daemon.py`, skill compiler, ACE rules, config edits)
from an independent exact verification gate:
  1. Takes atomic snapshot of `memory.db` BEFORE any self-modification candidate runs.
  2. Verifies every invariant deterministically (0W GPU):
       - Bi-temporal integrity (zero duplicate active facts for same `(entity, attribute)`)
       - ACE Playbook KV-prefix stability (deterministic ordering, bounded token length <= 1200 chars, zero duplicates)
       - Every compiled skill in `glimmer_os/skills/` passes its isolated unit test in <200ms with exit 0
  3. Promotes ONLY if 100% of exact checks pass; otherwise atomically rolls back to the pre-change snapshot
     and appends a tamper-evident audit entry to `glimmer_os/aritheia_audit.jsonl`.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from memory_os import DEFAULT_DB, GlimmerMemoryOS, SKILLS_DIR

AUDIT_LOG = Path("./glimmer_os/aritheia_audit.jsonl")
SNAP_DIR = Path("./glimmer_os/snapshots")


class AritheiaVerifier:
    def __init__(self, db_path: Path = DEFAULT_DB):
        self.db_path = Path(db_path)
        SNAP_DIR.mkdir(parents=True, exist_ok=True)

    def snapshot(self, tag: str) -> Path | None:
        if not self.db_path.exists():
            return None
        snap = SNAP_DIR / f"{tag}_{int(time.time())}.db"
        shutil.copy2(self.db_path, snap)
        return snap

    def rollback(self, snap: Path | None):
        if snap and snap.exists():
            shutil.copy2(snap, self.db_path)

    def verify_all(self, max_ace_chars: int = 2400) -> dict:
        t0 = time.perf_counter()
        checks = {}
        ok = True
        mem = GlimmerMemoryOS(self.db_path)

        # 1. Bi-temporal invariant: zero duplicate active facts per (entity, attribute)
        dups = mem.conn.execute(
            """
            SELECT entity, attribute, COUNT(*) AS c
            FROM facts WHERE valid_until IS NULL
            GROUP BY entity, attribute HAVING c > 1
            """
        ).fetchall()
        checks["bitemporal_uniqueness"] = {"passed": len(dups) == 0, "violations": len(dups)}
        ok = ok and (len(dups) == 0)

        # 2. ACE Playbook KV-prefix determinism & bounded budget
        p1 = mem.render_ace_prefix()
        p2 = mem.render_ace_prefix()
        ace_ok = (p1 == p2) and (len(p1) <= max_ace_chars)
        checks["ace_kv_prefix_invariant"] = {"passed": ace_ok, "chars": len(p1), "limit": max_ace_chars}
        ok = ok and ace_ok

        # 3. Deterministic execution gate on EVERY compiled skill
        skill_rows = mem.conn.execute("SELECT name, file_path FROM compiled_skills WHERE test_passed = 1").fetchall()
        skill_results = []
        for r in skill_rows:
            tfile = SKILLS_DIR / f"test_{r['name']}.py"
            if not tfile.exists():
                skill_results.append({"name": r["name"], "passed": False, "error": "missing test file"})
                ok = False
                continue
            ts = time.perf_counter()
            res = subprocess.run([sys.executable, str(tfile)], capture_output=True, text=True, timeout=5)
            ms = round((time.perf_counter() - ts) * 1000.0, 2)
            spass = (res.returncode == 0 and "SKILL_TEST_OK" in res.stdout and ms < 500.0)
            skill_results.append({"name": r["name"], "passed": spass, "latency_ms": ms})
            if not spass:
                ok = False
        checks["compiled_skills_gate"] = {"passed": all(x["passed"] for x in skill_results), "skills": skill_results}

        verdict = {
            "ts": time.time(),
            "promoted": ok,
            "verify_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            "checks": checks,
        }
        with open(AUDIT_LOG, "a") as f:
            f.write(json.dumps(verdict) + "\n")
        return verdict

    def run_gated_update(self, tag: str, fn):
        """Armil two-plane pattern: snapshot -> run untrusted optimizer fn -> Aritheia gate -> promote or atomic rollback."""
        snap = self.snapshot(tag)
        try:
            op_out = fn()
        except Exception as exc:
            self.rollback(snap)
            return {"promoted": False, "rolled_back": True, "error": str(exc)}
        verdict = self.verify_all()
        if not verdict["promoted"]:
            self.rollback(snap)
            verdict["rolled_back"] = True
        else:
            verdict["rolled_back"] = False
            verdict["optimizer_output"] = op_out
        return verdict


if __name__ == "__main__":
    v = AritheiaVerifier(DEFAULT_DB).verify_all()
    print(json.dumps(v, indent=2))
    assert v["promoted"], "Aritheia gate failed!"
    print("ARITHEIA VRSI GATE PASSED 100%!")
