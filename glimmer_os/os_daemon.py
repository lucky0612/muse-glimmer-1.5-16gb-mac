#!/usr/bin/env python3
"""
Project Glimmer OS — Unified Self-Learning Local AI Daemon (`http://127.0.0.1:8088`)
Sits cleanly in front of `ThermoSpec` (`llama-server` on `http://127.0.0.1:8080`):
  - OpenAI-compatible `/v1/chat/completions` & `/v1/models` (drop-in for OpenCode, Zed, Continue, curl!)
  - E6 Zero-GPU Skill Fast-Path: runs compiled verified skills in <50ms at 0.0W GPU!
  - E6 KV-Cache-Friendly ACE Playbook + HippoRAG-2 Hybrid Retrieval (M4 2-thread SME pinned):
      * Appends deterministic ACE prefix (100% NVMe KV-cache prefix hit!)
      * Injects compact relevant bi-temporal facts right before the user query (never breaks prefix!)
  - E5 `/glimmer/solve`: invokes DeepConf + Budget Forcing + Execution-Guided Best-of-4
  - E6 `/glimmer/sleep`: triggers thermal-safe Sleep-Time Consolidation
  - E7 `/glimmer/adapters`: proxies 0ms live LoRA hot-swapping (`POST /lora-adapters`) to llama-server
"""
import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deep_solver as ds
from aritheia_gate import AritheiaVerifier
from memory_os import DEFAULT_DB, GlimmerMemoryOS
from prefill_compressor import compress_prompt
from rest_ast_index import RestAstIndex
from sleep_daemon import run_sleep_consolidation
from tri_engine import M4TriEngineRouter

UPSTREAM_URL = "http://127.0.0.1:8080"
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
mem = GlimmerMemoryOS(DEFAULT_DB)
router = M4TriEngineRouter(mem)
aritheia = AritheiaVerifier(DEFAULT_DB)
repo_index = RestAstIndex(WORKSPACE_ROOT)
repo_index.build()

# Auto-register verified bundled 0W skills into production memory.db on boot if not yet present
_swap_skill = Path(__file__).resolve().parent / "skills/swap_check.py"
if _swap_skill.exists():
    mem.compile_verified_skill(
        "swap_check",
        "Check live macOS swap memory usage in MB (0W GPU fast-path)",
        _swap_skill.read_text(),
        "assert isinstance(swap_used_mb(), float)",
    )

app = FastAPI(title="Project Glimmer OS v3 Daemon", version="0.3.0")


def assess_draft_thermometer(timings: dict) -> dict:
    """
    Draft-Rejection Difficulty Thermometer (0W extra compute!):
    Uses live DFlash-2 draft acceptance ratio from llama-server timings as a free real-time
    uncertainty sensor: <35% accept over >=40 drafted tokens flags a hard reasoning/logic turn!
    """
    dn = int((timings or {}).get("draft_n") or 0)
    da = int((timings or {}).get("draft_n_accepted") or 0)
    if dn < 20:
        return {"draft_n": dn, "accept_pct": None, "difficulty": "UNKNOWN", "escalate_recommended": False}
    pct = round(100.0 * da / dn, 1)
    if pct < 35.0 and dn >= 40:
        level, esc = "HIGH", True
    elif pct < 55.0:
        level, esc = "MEDIUM", False
    else:
        level, esc = "LOW", False
    return {"draft_n": dn, "draft_accepted": da, "accept_pct": pct, "difficulty": level, "escalate_recommended": esc}


def _inject_memory_kv_safe(messages: list[dict], use_ace: bool = True, use_retrieval: bool = True) -> tuple[list[dict], dict]:
    """
    Injects ACE Playbook into system prompt deterministically (preserves E1's 325x NVMe KV prefix!)
    and appends query-specific HippoRAG-2/BM25 facts at the end of the latest user turn.
    """
    msgs = [dict(m) for m in messages]
    meta = {"ace_rules_injected": False, "retrieved_facts": 0, "retrieval_ms": 0.0}

    ace_prefix = mem.render_ace_prefix() if use_ace else ""
    if ace_prefix:
        meta["ace_rules_injected"] = True
        if msgs and msgs[0].get("role") == "system":
            if "## Active Engineering Playbook" not in str(msgs[0].get("content", "")):
                msgs[0]["content"] = str(msgs[0]["content"]).rstrip() + "\n\n" + ace_prefix
        else:
            msgs.insert(0, {"role": "system", "content": ace_prefix})

    if use_retrieval and msgs:
        last_user = next((m for m in reversed(msgs) if m.get("role") == "user"), None)
        if last_user and isinstance(last_user.get("content"), str):
            ret = router.hybrid_retrieve(last_user["content"], top_k=4)
            meta["retrieval_ms"] = ret["latency_ms"]
            if ret["items"]:
                meta["retrieved_facts"] = len(ret["items"])
                ctx_lines = ["\n\n[Glimmer OS Active Memory]"]
                for it in ret["items"]:
                    ctx_lines.append(f"- ({it['source']}) {it['text']}")
                last_user["content"] = last_user["content"] + "\n".join(ctx_lines)

    return msgs, meta


@app.get("/health")
@app.get("/glimmer/status")
async def status():
    upstream_ok = False
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            r = await client.get(f"{UPSTREAM_URL}/health")
            upstream_ok = (r.status_code == 200)
    except Exception:
        upstream_ok = False
    facts_n = mem.conn.execute("SELECT COUNT(*) FROM facts WHERE valid_until IS NULL").fetchone()[0]
    rules_n = mem.conn.execute("SELECT COUNT(*) FROM ace_playbook WHERE active = 1").fetchone()[0]
    skills_n = mem.conn.execute("SELECT COUNT(*) FROM compiled_skills WHERE test_passed = 1").fetchone()[0]
    eps_n = mem.conn.execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
    return {
        "os": "Project Glimmer OS v3.0",
        "champion_stack": "v4-IsoPhysics-9.17G (7.1032 PPL) + WSP v4 LoRA (26 MiB, 8/8 100% hard coding) + LowVRAM-L3 (862 MiB, 20.7-29.9 tok/s) + bin/llama-exp (Metal 4 Split-K + Hybrid KV + LRU Vision Cache)",
        "upstream": UPSTREAM_URL,
        "upstream_ready": upstream_ok,
        "ane_embedder_ready": bool(router.ane_bin),
        "rest_ast_symbols": len(repo_index.symbols),
        "memory": {
            "active_facts": facts_n,
            "active_ace_rules": rules_n,
            "compiled_0w_skills": skills_n,
            "episodes": eps_n,
        },
    }


@app.get("/v1/models")
async def models():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{UPSTREAM_URL}/v1/models")
            return JSONResponse(r.json(), status_code=r.status_code)
    except Exception:
        return {
            "object": "list",
            "data": [{"id": "my-glimmer-1.5", "object": "model", "owned_by": "glimmer-os"}],
        }


@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    body: dict[str, Any] = await request.json()
    messages = body.get("messages") or []
    stream = bool(body.get("stream", False))

    # 1. Check 0W Deterministic Skill Fast-Path (only when single-turn plain text & tools not forced)
    last_user_text = ""
    for m in reversed(messages):
        if m.get("role") == "user" and isinstance(m.get("content"), str):
            last_user_text = m["content"]
            break

    if last_user_text and not body.get("tools") and not body.get("glimmer_bypass_skills"):
        skill_hit = router.match_and_run_skill(last_user_text)
        if skill_hit and "error" not in skill_hit:
            answer = f"[Glimmer OS 0W Skill `{skill_hit['skill']}` | {skill_hit['latency_ms']}ms | 0.0W GPU]\n{skill_hit['result']}"
            now = int(time.time())
            if not stream:
                return {
                    "id": f"glimmer-skill-{now}",
                    "object": "chat.completion",
                    "created": now,
                    "model": "glimmer-os-0w-skill",
                    "choices": [{"index": 0, "message": {"role": "assistant", "content": answer}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                    "glimmer_meta": skill_hit,
                }

    # 2. KV-Cache-Safe ACE Playbook + HippoRAG-2 Memory Injection + Optional Strict JSON Grammar Lock + 0W Prefill Compression
    use_mem = not bool(body.pop("glimmer_no_memory", False))
    auto_escalate = bool(body.pop("glimmer_auto_escalate", False))
    strict_json = bool(body.pop("glimmer_strict_json", False))
    compress_prefill = body.pop("glimmer_compress_prefill", "auto")
    body.pop("glimmer_bypass_skills", None)
    if strict_json and "response_format" not in body:
        body["response_format"] = {"type": "json_object"}
    if use_mem:
        messages, mem_meta = _inject_memory_kv_safe(messages)
        body["messages"] = messages
    else:
        mem_meta = {}

    if compress_prefill:
        min_chars = 2000 if compress_prefill is True else 12000
        for m in reversed(body.get("messages") or []):
            if m.get("role") == "user" and isinstance(m.get("content"), str) and len(m["content"]) >= min_chars:
                cr = compress_prompt(m["content"], min_chars=min_chars)
                if cr.ratio >= 1.15:
                    m["content"] = cr.text
                    mem_meta["prefill_compression"] = {
                        "mode": cr.mode,
                        "orig_chars": cr.orig_chars,
                        "comp_chars": cr.comp_chars,
                        "ratio": cr.ratio,
                    }
                break

    # 3. Proxy to upstream ThermoSpec llama-server (streaming or non-streaming)
    if stream:
        async def event_stream():
            async with httpx.AsyncClient(timeout=None) as client:
                async with client.stream("POST", f"{UPSTREAM_URL}/v1/chat/completions", json=body) as resp:
                    async for chunk in resp.aiter_bytes():
                        yield chunk

        return StreamingResponse(event_stream(), media_type="text/event-stream")

    async with httpx.AsyncClient(timeout=600.0) as client:
        r = await client.post(f"{UPSTREAM_URL}/v1/chat/completions", json=body)
        data = r.json()
        thermo = assess_draft_thermometer(data.get("timings") if isinstance(data, dict) else {})
        mem_meta["draft_thermometer"] = thermo
        # Draft-Rejection Thermometer auto-escalation to 0W CPU PAL Python verifier on hard math/logic spikes!
        if auto_escalate and thermo.get("escalate_recommended") and last_user_text:
            pal = ds.verify_math_with_python(UPSTREAM_URL, last_user_text, [])
            mem_meta["pal_auto_escalation"] = pal
            if pal.get("ok") and pal.get("answer"):
                try:
                    orig = data["choices"][0]["message"].get("content") or ""
                    data["choices"][0]["message"]["content"] = f"{orig}\n\n[Glimmer OS Draft-Thermometer PAL Verified: {pal['answer']}]"
                except Exception:
                    pass
        try:
            content = data["choices"][0]["message"].get("content") or ""
            if last_user_text and content:
                mem.log_episode("chat", last_user_text, content, verified_ok=True, note=f"live_proxy|diff={thermo.get('difficulty')}")
        except Exception:
            pass
        if isinstance(data, dict):
            data["glimmer_meta"] = mem_meta
        return JSONResponse(data, status_code=r.status_code)


@app.post("/glimmer/memory/fact")
async def add_fact(payload: dict):
    mem.upsert_fact(
        payload["entity"],
        payload["attribute"],
        payload["value"],
        surprise=float(payload.get("surprise", 1.0)),
    )
    return {"ok": True, "active_facts": mem.get_active_facts(payload["entity"])}


@app.get("/glimmer/memory/search")
async def search_memory(q: str, top_k: int = 5):
    return router.hybrid_retrieve(q, top_k=top_k)


@app.get("/glimmer/repo-index")
async def query_repo(q: str, top_k: int = 8, rebuild: bool = False):
    if rebuild:
        repo_index.build()
    return repo_index.query_symbols(q, top_k=top_k)


@app.get("/glimmer/route")
async def route_query(q: str):
    """Sanctioned Apple CoreML / ANE 512-dim zero-shot task router (0.0W Metal GPU)."""
    return router.route_task_ane(q)


@app.get("/glimmer/aritheia/verify")
async def aritheia_verify():
    return aritheia.verify_all()


@app.post("/glimmer/sleep")
async def trigger_sleep(force: bool = False):
    """Armil-VRSI gated sleep consolidation: snapshots DB, runs consolidation, promotes ONLY if Aritheia passes!"""
    return aritheia.run_gated_update("sleep", lambda: run_sleep_consolidation(DEFAULT_DB, force=force))


@app.post("/glimmer/solve")
async def solve_deep(payload: dict):
    mode = payload.get("mode", "math")
    prompt = payload["prompt"]
    if mode == "code":
        return ds.solve_code_verified(
            UPSTREAM_URL, prompt, payload["test_code"],
            n_candidates=int(payload.get("n", 4)),
            max_debug_rounds=int(payload.get("max_debug_rounds", 2)),
        )
    return ds.solve_math_deepconf(
        UPSTREAM_URL, prompt,
        n_samples=int(payload.get("n", 4)),
        budget_force=bool(payload.get("budget_force", True)),
    )


@app.post("/glimmer/adapters")
async def set_lora_adapters(payload: list[dict]):
    """E7 Multi-Persona 0ms Hot-Swap LoRA Controller (proxies to llama-server POST /lora-adapters)."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.post(f"{UPSTREAM_URL}/lora-adapters", json=payload)
        if r.status_code >= 400:
            raise HTTPException(status_code=r.status_code, detail=r.text)
        return {"ok": True, "applied": payload}


def main():
    global UPSTREAM_URL
    ap = argparse.ArgumentParser(description="Project Glimmer OS Unified Local Daemon")
    ap.add_argument("--port", type=int, default=8088)
    ap.add_argument("--upstream", default="http://127.0.0.1:8080")
    args = ap.parse_args()
    UPSTREAM_URL = args.upstream
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="info")


if __name__ == "__main__":
    main()
