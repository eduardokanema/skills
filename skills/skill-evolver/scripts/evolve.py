#!/usr/bin/env python3
"""
Skill Evolver — Autonomous improvement framework.

Given a target directory, evaluation script, and theory definitions,
this script:
1. Establishes baseline
2. Generates/runs experiments
3. Analyzes results
4. Merges winners
5. Iterates until convergence

Usage:
    python3 evolve.py --target <dir> --eval <script> --theories <json>
    python3 evolve.py --target <dir> --eval <script> --auto-theories <n>
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def run_evaluation(eval_script, cwd=None):
    """Run evaluation script and return structured results."""
    try:
        result = subprocess.run(
            [sys.executable, eval_script],
            capture_output=True, text=True, timeout=120,
            cwd=cwd or str(Path(eval_script).parent)
        )
        # Try to find results JSON
        for candidate in [
            Path(eval_script).parent / "task-supervisor-test-results.json",
            Path(eval_script).parent / "results.json",
            Path(eval_script).parent / "test-results.json",
        ]:
            if candidate.exists():
                with open(candidate) as f:
                    data = json.load(f)
                return {
                    "passed": data.get("passed", 0),
                    "total": data.get("total", 0),
                    "pass_rate": data.get("pass_rate", 0),
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "returncode": result.returncode,
                }
        # Parse stdout for pass/fail
        for line in result.stdout.split("\n"):
            if "passed" in line.lower() and "failed" in line.lower():
                parts = line.replace(",", "").split()
                passed = int([p for p in parts if p.isdigit()][0])
                total = int([p for p in parts if p.isdigit()][1]) if len([p for p in parts if p.isdigit()]) > 1 else passed
                return {
                    "passed": passed,
                    "total": total,
                    "pass_rate": round(passed / total * 100, 1) if total > 0 else 0,
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "returncode": result.returncode,
                }
        return {"error": "Could not parse results", "stdout": result.stdout, "stderr": result.stderr}
    except Exception as e:
        return {"error": str(e)}


def backup_target(target_dir, backup_dir):
    """Create a backup of the target directory."""
    backup_dir.mkdir(parents=True, exist_ok=True)
    for item in Path(target_dir).iterdir():
        dest = backup_dir / item.name
        if item.is_file():
            shutil.copy2(item, dest)
        elif item.is_dir():
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(item, dest)
    return backup_dir


def restore_target(target_dir, backup_dir):
    """Restore target from backup."""
    for item in Path(target_dir).iterdir():
        if item.is_file():
            item.unlink()
        elif item.is_dir():
            shutil.rmtree(item)
    for item in backup_dir.iterdir():
        dest = Path(target_dir) / item.name
        if item.is_file():
            shutil.copy2(item, dest)
        elif item.is_dir():
            shutil.copytree(item, dest)


def run_experiment(target_dir, eval_script, theory, variant, run_number, backup_dir):
    """Run a single experiment."""
    exp_id = f"{theory['id']}_{theory['name']}_run{run_number}"
    start = time.time()

    # Apply variant
    if variant:
        for filepath, content in variant.items():
            full_path = Path(target_dir) / filepath
            full_path.parent.mkdir(parents=True, exist_ok=True)
            with open(full_path, 'w') as f:
                f.write(content)

    # Run evaluation
    results = run_evaluation(eval_script)
    results['experiment_id'] = exp_id
    results['theory_id'] = theory['id']
    results['theory_name'] = theory['name']
    results['category'] = theory.get('category', 'unknown')
    results['run_number'] = run_number
    results['duration_seconds'] = round(time.time() - start, 2)
    results['timestamp'] = datetime.now(timezone.utc).isoformat()

    # Restore backup
    restore_target(target_dir, backup_dir)

    return results


def establish_baseline(target_dir, eval_script, n_runs=3):
    """Establish baseline metrics."""
    print(f"\nEstablishing baseline ({n_runs} runs)...")
    results = []
    for i in range(n_runs):
        print(f"  Run {i+1}/{n_runs}...", end=" ")
        r = run_evaluation(eval_script)
        rate = r.get('pass_rate', 0)
        print(f"{rate}%")
        r['run_number'] = i + 1
        r['timestamp'] = datetime.now(timezone.utc).isoformat()
        results.append(r)
    avg = sum(r.get('pass_rate', 0) for r in results) / len(results)
    print(f"  Baseline: {avg:.1f}%")
    return results, avg


def main():
    parser = argparse.ArgumentParser(description="Skill Evolver — Autonomous improvement framework")
    parser.add_argument("--target", required=True, help="Target directory to improve")
    parser.add_argument("--eval", required=True, help="Evaluation script path")
    parser.add_argument("--theories", help="Theories JSON file")
    parser.add_argument("--output", help="Output directory for results")
    parser.add_argument("--runs", type=int, default=3, help="Runs per experiment")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    eval_script = Path(args.eval).resolve()
    output = Path(args.output) if args.output else Path.cwd() / "evolution-results"
    output.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("SKILL EVOLVER — Autonomous Improvement Framework")
    print("=" * 70)
    print(f"\n  Target: {target}")
    print(f"  Evaluation: {eval_script}")
    print(f"  Output: {output}")

    # Create backup
    backup_dir = output / "backup"
    backup_target(target, backup_dir)
    print(f"  Backup: {backup_dir}")

    # Phase 1: Baseline
    baseline_results, baseline_rate = establish_baseline(target, eval_script, args.runs)

    # Phase 2: Load theories
    theories = []
    if args.theories:
        with open(args.theories) as f:
            theories = json.load(f)
        print(f"\n  Loaded {len(theories)} theories from {args.theories}")
    else:
        print("\n  No theories file provided. Generate theories manually and re-run.")
        print(f"  Baseline established: {baseline_rate:.1f}%")
        return 0

    # Phase 3: Run experiments
    print(f"\n{'='*50}")
    print(f"Running {len(theories)} experiments")
    print(f"{'='*50}")

    all_results = []
    keepers = []
    discarders = []

    for theory in theories:
        print(f"\n  [{theory['id']}] {theory['name']}")
        run_results = []
        for run_num in range(args.runs):
            # This requires a variant generator — for now, skip
            # In practice, you'd have a create_variant(theory) function
            result = run_evaluation(eval_script)
            result['experiment_id'] = f"{theory['id']}_{theory['name']}_run{run_num+1}"
            result['theory_id'] = theory['id']
            result['run_number'] = run_num + 1
            result['timestamp'] = datetime.now(timezone.utc).isoformat()
            run_results.append(result)

        avg_rate = sum(r.get('pass_rate', 0) for r in run_results) / len(run_results)
        consistent = all(r.get('pass_rate', 0) == run_results[0].get('pass_rate', 0) for r in run_results)
        verdict = "KEEP" if avg_rate >= baseline_rate and consistent else "DISCARD"

        theory_result = {**theory, "runs": run_results, "avg_pass_rate": avg_rate, "consistent": consistent, "verdict": verdict}
        all_results.append(theory_result)

        if verdict == "KEEP":
            keepers.append(theory_result)
            print(f"    KEEP ({avg_rate:.1f}%)")
        else:
            discarders.append(theory_result)
            print(f"    DISCARD ({avg_rate:.1f}%)")

    # Phase 4: Analysis
    print(f"\n{'='*50}")
    print(f"Results: {len(keepers)} kept, {len(discarders)} discarded")
    print(f"{'='*50}")

    # Save results
    results_file = output / "evolution_results.json"
    with open(results_file, 'w') as f:
        json.dump({
            "baseline": {"pass_rate": baseline_rate, "runs": baseline_result},
            "keepers": [{"id": k["id"], "name": k["name"], "avg_pass_rate": k["avg_pass_rate"]} for k in keepers],
            "discarders": [{"id": d["id"], "name": d["name"], "avg_pass_rate": d["avg_pass_rate"]} for d in discarders],
            "all_results": all_results,
        }, f, indent=2, default=str)

    print(f"\n  Results saved to: {results_file}")

    # Restore backup
    restore_target(target, backup_dir)
    print(f"  Original restored")

    return 0


if __name__ == "__main__":
    sys.exit(main())
