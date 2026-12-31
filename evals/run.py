#!/usr/bin/env python3
"""Build and run the BloodBenchmark held-out evaluator.

Usage: python3 evals/run.py [cases_path]

The evaluator is a native Blood binary. `evals/eval.blood` holds the scoring
logic (`blood_benchmark.eval_main`); `evals/eval_entry.blood` is the tiny
program-root wrapper (`benchmark_evals.main`) the compiler can wire host
services into, because only a `main` may declare `needs`.
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
EVAL_BIN = ROOT / "evals" / "eval_app"
CASES = ROOT / "evals" / "cases.json"
ENTRY = "benchmark_evals.main"


def blood_binary() -> str:
    found = shutil.which("blood")
    if found:
        return found
    fallback = pathlib.Path.home() / ".blood" / "bin" / "blood"
    if fallback.exists():
        return str(fallback)
    raise SystemExit("blood compiler not found on PATH")


def main() -> int:
    cases = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else CASES
    env = os.environ.copy()
    env.setdefault("BLOOD_TOOLCHAIN", "local")
    build = subprocess.run(
        [blood_binary(), "build", ENTRY, "-o", str(EVAL_BIN)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    if build.returncode != 0:
        sys.stderr.write(build.stdout)
        sys.stderr.write(build.stderr)
        print("Eval build failed")
        return build.returncode
    run = subprocess.run(
        [str(EVAL_BIN), str(cases)], cwd=ROOT, capture_output=True, text=True
    )
    if run.stderr.strip():
        sys.stderr.write(run.stderr)
    print(run.stdout.strip())
    try:
        report = json.loads(run.stdout)
    except json.JSONDecodeError:
        print("Eval did not print a JSON report")
        return 1
    if report.get("total", 0) < 12:
        print("Eval suite is smaller than the required 12 cases")
        return 1
    if report.get("pass_rate_bps", 0) < 9000 or run.returncode != 0:
        print("Eval gate failed: pass_rate_bps below 9000")
        return 1
    print(f"Eval passed: {report['passed']}/{report['total']} ({report['pass_rate_bps']} bps)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
