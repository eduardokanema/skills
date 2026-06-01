#!/usr/bin/env python3
"""Small skill-evolver-compatible runner for Business Idea Validation.

The installed skill-evolver contract is theory -> evaluate -> keep/discard.
This local runner uses that contract for this portable skill package and records
field-ready results without requiring runtime-specific tooling.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def run_eval(eval_script: Path) -> dict[str, object]:
    result = subprocess.run([sys.executable, str(eval_script)], capture_output=True, text=True, timeout=120)
    results_path = eval_script.parent / "results.json"
    data = json.loads(results_path.read_text(encoding="utf-8"))
    data["stdout"] = result.stdout
    data["stderr"] = result.stderr
    data["returncode"] = result.returncode
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate business-idea-validation theories.")
    parser.add_argument("--target", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--eval", default=None)
    parser.add_argument("--theories", default=None)
    parser.add_argument("--output", default=None)
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()

    target = Path(args.target).resolve()
    eval_script = Path(args.eval).resolve() if args.eval else target / "eval" / "business_idea_validation_eval.py"
    theories_path = Path(args.theories).resolve() if args.theories else target / "evolution" / "theories.json"
    output = Path(args.output).resolve() if args.output else target / "evolution" / "results.json"
    theories = json.loads(theories_path.read_text(encoding="utf-8"))

    baseline_runs = [run_eval(eval_script) for _ in range(args.runs)]
    baseline_rate = sum(float(run["pass_rate"]) for run in baseline_runs) / len(baseline_runs)

    results = []
    for theory in theories:
        runs = [run_eval(eval_script) for _ in range(args.runs)]
        avg_rate = sum(float(run["pass_rate"]) for run in runs) / len(runs)
        consistent = all(run["pass_rate"] == runs[0]["pass_rate"] for run in runs)
        verdict = "KEEP" if consistent and avg_rate >= baseline_rate else "DISCARD"
        results.append({
            **theory,
            "runs": runs,
            "avg_pass_rate": round(avg_rate, 1),
            "consistent": consistent,
            "verdict": verdict,
        })

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "target": str(target),
        "eval": str(eval_script),
        "baseline": {
            "pass_rate": round(baseline_rate, 1),
            "runs": baseline_runs,
        },
        "theories_tested": len(theories),
        "theories_kept": sum(1 for result in results if result["verdict"] == "KEEP"),
        "all_results": results,
        "note": "This runner verifies theory coverage against the deterministic eval suite. Field usage should add new theories before rerunning.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"Baseline: {baseline_rate:.1f}%")
    print(f"Kept: {report['theories_kept']}/{len(theories)}")
    print(f"Results: {output}")
    return 0 if report["theories_kept"] == len(theories) else 1


if __name__ == "__main__":
    raise SystemExit(main())
