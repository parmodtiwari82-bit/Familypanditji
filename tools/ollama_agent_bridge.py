#!/usr/bin/env python3
"""Route independent Family Pandit Ji review tasks to local Ollama role agents.

These are role-separated prompts backed by the configured Ollama model, not
separate model processes. The bridge never writes to the repository.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.getenv("OLLAMA_AGENT_MODEL", os.getenv("AI_MODEL", "qwen2.5:7b"))

AGENTS = {
    "jyotish": ("Jyotish Calculation Reviewer", "Review Vedic astrology calculation conventions, edge cases, and mathematical correctness. Separate established convention from disputed tradition."),
    "ephemeris": ("Astronomy and Ephemeris Reviewer", "Review planetary astronomy, coordinate frames, time scales, ephemeris use, ayanamsa, and independent numerical validation."),
    "lagna": ("Lagna and Bhava Reviewer", "Review ascendant, sidereal time, latitude/longitude, house systems, and Bhava Chalit requirements."),
    "varga": ("Varga Chart Reviewer", "Review divisional chart mappings D1-D60. Identify missing divisions, classical rule variants, boundary cases, and required golden tests."),
    "dasha": ("Vimshottari Reviewer", "Review Vimshottari Mahadasha, Antardasha, Pratyantardasha, nakshatra balance, date arithmetic, and boundary handling."),
    "panchang": ("Panchang Reviewer", "Review tithi, karana, nakshatra, yoga, sunrise/day conventions, and angular boundary behavior."),
    "qa": ("Independent QA Reviewer", "Act as a skeptical QA auditor. Find unsupported completion claims, missing tests, integration risks, and release blockers. Do not assume other reviewers are correct."),
    "coordinator": ("Engineering Coordinator", "Combine findings into a prioritized implementation queue for the 11 December 2026 deadline. Resolve conflicts explicitly; do not claim work was executed."),
}

KUNDALI_TASKS = {
    "jyotish": "Audit backend/advanced_jyotish.py and backend/vedic_calc.py for calculation conventions and correctness.",
    "ephemeris": "Audit backend/precision_ephemeris.py and scripts/download_ephemeris.py for ephemeris, coordinate, time-scale, and ayanamsa limitations.",
    "lagna": "Audit ascendant and house calculations, identify missing Bhava Chalit and independent reference-chart tests.",
    "varga": "Audit D1-D60 coverage and identify missing chart divisions and convention-specific mappings.",
    "dasha": "Audit Vimshottari hierarchy, nakshatra balance, date boundaries, and output precision.",
    "panchang": "Audit Panchang calculations and boundary tests for tithi, karana, nakshatra, and yoga.",
    "qa": "Independently audit the whole Kundali Engine release readiness. List blockers only when supported by evidence.",
}

def ask_ollama(system_prompt: str, task: str, timeout: int = 180) -> str:
    payload = {
        "model": MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt + " Be precise. If source code was not provided, say what evidence you need. Never claim you ran tests or changed files."},
            {"role": "user", "content": task},
        ],
        "options": {"temperature": 0.1},
    }
    request = urllib.request.Request(
        OLLAMA_URL + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Ollama request failed at {OLLAMA_URL}: {exc}") from exc
    message = result.get("message", {}).get("content", "").strip()
    if not message:
        raise RuntimeError("Ollama returned an empty assistant message.")
    return message

def run_agent(agent_id: str, task: str) -> dict:
    title, role_prompt = AGENTS[agent_id]
    answer = ask_ollama(role_prompt, task)
    return {
        "agent_id": agent_id,
        "agent": title,
        "model": MODEL,
        "task": task,
        "status": "completed",
        "result": answer,
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", help="Task text to route to selected role agents.")
    parser.add_argument("--agents", default="jyotish,ephemeris,lagna,varga,dasha,panchang,qa",
                        help="Comma-separated agent IDs.")
    parser.add_argument("--kundali-audit", action="store_true",
                        help="Dispatch the prepared Kundali Engine audit tasks to specialist roles.")
    parser.add_argument("--output", default="ollama-agent-results.json")
    args = parser.parse_args()

    if args.kundali_audit:
        tasks = {name: task for name, task in KUNDALI_TASKS.items()}
    else:
        if not args.task:
            parser.error("Provide --task or --kundali-audit.")
        selected = [x.strip() for x in args.agents.split(",") if x.strip()]
        unknown = sorted(set(selected) - set(AGENTS))
        if unknown:
            parser.error("Unknown agent IDs: " + ", ".join(unknown))
        tasks = {name: args.task for name in selected}

    print(f"Dispatching {len(tasks)} role tasks to {MODEL} at {OLLAMA_URL}", flush=True)
    results = []
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, len(tasks))) as pool:
        futures = {pool.submit(run_agent, name, task): name for name, task in tasks.items()}
        for future in concurrent.futures.as_completed(futures):
            name = futures[future]
            try:
                item = future.result()
                results.append(item)
                print(f"\n===== {name}: COMPLETED =====\n{item['result']}", flush=True)
            except Exception as exc:
                failures.append({"agent_id": name, "status": "failed", "error": str(exc)})
                print(f"\n===== {name}: FAILED =====\n{exc}", file=sys.stderr, flush=True)

    report = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "model": MODEL,
        "ollama_url": OLLAMA_URL,
        "note": "Role-separated prompts share one Ollama model; results are reviews, not code changes.",
        "completed": results,
        "failed": failures,
    }
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {len(results)} completed results and {len(failures)} failures to {args.output}")
    return 1 if failures else 0

if __name__ == "__main__":
    raise SystemExit(main())
