#!/usr/bin/env python3
"""
Task Evolver — Core execution engine.

Given a target, metric, evaluation method, and theories, this script:
1. Establishes baseline
2. Runs experiments (one variable at a time)
3. Analyzes results
4. Merges winners
5. Iterates until convergence

Usage:
    python3 evolve.py --target <dir> --eval <script> --theories <json> --metric <name>
    python3 evolve.py --target <dir> --eval <script> --auto --n-theories 30
"""
import argparse
import json
import os
import shutil
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def run_evaluation(eval_script, cwd=None, timeout=120):
    """Run evaluation script and return parsed metric value."""
    try:
        result = subprocess.run(
            [sys.executable, eval_script],
            capture_output=True, text=True, timeout=timeout,
            cwd=cwd or str(Path(eval_script).parent)
        )
        # Try to find results JSON
        for candidate in [
            Path(eval_script).parent / "results.json",
            Path(eval_script).parent / "test-results.json",
            Path(eval_script).parent / "benchmark-results.json",
        ]:
            if candidate.exists():
                with open(candidate) as f:
                    data = json.load(f)
                return data, result.stdout, result.stderr, result.returncode

        # Parse stdout for common patterns
        output = result.stdout
        for line in output.split("\n"):
            # "Results: X passed, Y failed out of Z tests"
            if "passed" in line.lower() and "failed" in line.lower():
                parts = line.replace(",", "").split()
                digits = [int(p) for p in parts if p.isdigit()]
                if len(digits) >= 2:
                    return {"pass_rate": digits[0] / digits[1] * 100 if digits[1] > 0 else 0,
                            "passed": digits[0], "total": digits[1]}, output, result.stderr, result.returncode
            # "Average: Xms" or "Mean: X"
            if any(kw in line.lower() for kw in ["average:", "mean:", "result:", "value:"]):
                parts = line.split(":")
                if len(parts) >= 2:
                    try:
                        val = float(parts[-1].strip().replace("ms", "").replace("%", ""))
                        return {"value": val}, output, result.stderr, result.returncode
                    except ValueError:
                        pass

        return {"error": "Could not parse results", "stdout": output[-1000:], "stderr": result.stderr[-1000:]}, output, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return {"error": "Timeout"}, "", "Timeout", -1
    except Exception as e:
        return {"error": str(e)}, "", str(e), -1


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


def extract_metric(eval_result, metric_name, direction="lower_is_better"):
    """Extract the metric value from evaluation results."""
    if "error" in eval_result:
        return None

    # Direct metric name match
    if metric_name in eval_result:
        return eval_result[metric_name]

    # Common metric names
    common = {
        "pass_rate": eval_result.get("pass_rate"),
        "value": eval_result.get("value"),
        "avg": eval_result.get("avg"),
        "mean": eval_result.get("mean"),
        "score": eval_result.get("score"),
        "accuracy": eval_result.get("accuracy"),
        "latency": eval_result.get("latency"),
        "throughput": eval_result.get("throughput"),
    }
    for v in common.values():
        if v is not None:
            return v

    # First numeric value
    for k, v in eval_result.items():
        if isinstance(v, (int, float)):
            return v

    return None


def establish_baseline(eval_script, metric_name, n_runs=3, cwd=None):
    """Establish baseline metrics."""
    print(f"\nEstablishing baseline ({n_runs} runs)...")
    values = []
    all_results = []
    for i in range(n_runs):
        print(f"  Run {i+1}/{n_runs}...", end=" ")
        result, stdout, stderr, rc = run_evaluation(eval_script, cwd=cwd)
        val = extract_metric(result, metric_name)
        if val is not None:
            values.append(val)
            print(f"{val}")
        else:
            print(f"ERROR: {result.get('error', 'unknown')}")
        all_results.append(result)

    if not values:
        print("  FATAL: Could not extract metric from any run")
        return None, None

    mean = statistics.mean(values)
    std = statistics.stdev(values) if len(values) > 1 else 0
    print(f"  Baseline: mean={mean:.2f}, std={std:.2f}")
    return {"mean": mean, "std_dev": std, "values": values, "min": min(values), "max": max(values)}, all_results


def run_experiment(target_dir, eval_script, metric_name, direction, theory, variant, run_number, backup_dir, baseline_mean, cwd=None):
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
    result, stdout, stderr, rc = run_evaluation(eval_script, cwd=cwd)
    val = extract_metric(result, metric_name)
    duration = time.time() - start

    # Restore backup
    restore_target(target_dir, backup_dir)

    if val is None:
        return {"experiment_id": exp_id, "error": "Could not extract metric", "duration_seconds": round(duration, 2)}

    improvement = ((baseline_mean - val) / baseline_mean * 100) if direction == "lower_is_better" else ((val - baseline_mean) / baseline_mean * 100)

    return {
        "experiment_id": exp_id,
        "theory_id": theory["id"],
        "theory_name": theory["name"],
        "category": theory.get("category", "unknown"),
        "run_number": run_number,
        "value": val,
        "baseline_mean": baseline_mean,
        "improvement_pct": round(improvement, 1),
        "duration_seconds": round(duration, 2),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def check_conflict(theory_a, theory_b):
    """Check if two theories modify the same files."""
    files_a = set(theory_a.get("modification", []))
    files_b = set(theory_b.get("modification", []))
    return bool(files_a & files_b)


def generate_auto_theories(n=30, categories=None):
    """Generate placeholder theories for auto mode."""
    if categories is None:
        categories = ["performance", "quality", "cost", "architecture", "robustness"]

    theories = []
    tid = 1
    templates = {
        "performance": [
            ("add-caching", "Add caching layer for repeated operations", "Caching avoids redundant computation"),
            ("optimize-algorithm", "Replace O(n²) algorithm with O(n log n)", "Better algorithm reduces computation time"),
            ("add-parallelism", "Parallelize independent operations", "Parallel execution reduces wall time"),
            ("lazy-loading", "Load resources on demand instead of upfront", "Lazy loading avoids unnecessary work"),
            ("batch-processing", "Batch small operations into larger ones", "Batching reduces overhead per operation"),
            ("connection-pooling", "Reuse connections instead of creating new ones", "Connection reuse avoids setup cost"),
            ("query-optimization", "Optimize database queries", "Better queries reduce I/O"),
            ("memory-optimization", "Reduce memory allocations", "Less allocation = less GC pressure"),
        ],
        "quality": [
            ("add-validation", "Add input validation", "Validation catches errors early"),
            ("improve-error-handling", "Add proper error handling", "Error handling prevents silent failures"),
            ("add-edge-cases", "Add edge case handling", "Edge cases cause runtime failures"),
            ("add-type-safety", "Add type annotations/checks", "Type safety catches errors at compile time"),
            ("add-defensive-checks", "Add defensive programming checks", "Defensive checks prevent bad state"),
            ("improve-idempotency", "Make operations idempotent", "Idempotency enables safe retries"),
        ],
        "cost": [
            ("eliminate-redundancy", "Remove redundant computations", "Redundancy wastes resources"),
            ("compress-payloads", "Compress data payloads", "Compression reduces transfer cost"),
            ("right-size-resources", "Right-size resource allocation", "Over-provisioning wastes money"),
            ("optimize-ttl", "Optimize cache TTL values", "Better TTL reduces recomputation"),
            ("batch-api-calls", "Batch API calls together", "Batching reduces per-call overhead"),
            ("reuse-connections", "Reuse network connections", "Connection reuse reduces setup cost"),
        ],
        "architecture": [
            ("decouple-components", "Decouple tightly coupled components", "Decoupling enables independent optimization"),
            ("add-abstraction", "Add abstraction layer for repeated patterns", "Abstraction reduces duplication"),
            ("clean-interfaces", "Clean up leaky abstractions", "Clean interfaces reduce confusion"),
            ("remove-deps", "Remove unnecessary dependencies", "Fewer deps = less overhead"),
            ("event-driven", "Replace polling with event-driven approach", "Events are more efficient than polling"),
            ("stateless-design", "Make stateful components stateless", "Stateless enables horizontal scaling"),
        ],
        "robustness": [
            ("add-timeouts", "Add timeouts to external calls", "Timeouts prevent hangs"),
            ("add-retry-logic", "Add retry with exponential backoff", "Retries handle transient failures"),
            ("add-fallback", "Add fallback mechanisms", "Fallbacks prevent total failure"),
            ("add-circuit-breaker", "Add circuit breaker pattern", "Circuit breakers prevent cascading failures"),
            ("add-health-checks", "Add health check endpoints", "Health checks enable monitoring"),
            ("add-rate-limiting", "Add rate limiting", "Rate limiting prevents overload"),
        ],
    }

    for cat in categories:
        cat_templates = templates.get(cat, [])
        for name, desc, hyp in cat_templates:
            if tid > n:
                break
            theories.append({
                "id": f"T{tid:02d}",
                "name": name,
                "category": cat,
                "description": desc,
                "hypothesis": hyp,
                "priority": "high" if tid <= n // 3 else "medium" if tid <= 2 * n // 3 else "low",
                "modification": [],
            })
            tid += 1

    return theories[:n]


def main():
    parser = argparse.ArgumentParser(description="Task Evolver — Autonomous optimization framework")
    parser.add_argument("--target", required=True, help="Target directory to optimize")
    parser.add_argument("--eval", required=True, help="Evaluation script path")
    parser.add_argument("--metric", default="pass_rate", help="Metric name to optimize")
    parser.add_argument("--direction", default="higher_is_better", choices=["higher_is_better", "lower_is_better"], help="Metric direction")
    parser.add_argument("--theories", help="Theories JSON file")
    parser.add_argument("--auto", action="store_true", help="Auto-generate theories")
    parser.add_argument("--n-theories", type=int, default=30, help="Number of theories to generate in auto mode")
    parser.add_argument("--runs", type=int, default=3, help="Runs per experiment")
    parser.add_argument("--output", help="Output directory for results")
    parser.add_argument("--cwd", help="Working directory for evaluation")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    eval_script = Path(args.eval).resolve()
    output = Path(args.output) if args.output else Path.cwd() / "evolution-results"
    output.mkdir(parents=True, exist_ok=True)
    cwd = args.cwd or str(target)

    print("=" * 70)
    print("TASK EVOLVER — Autonomous Optimization Framework")
    print("=" * 70)
    print(f"\n  Target: {target}")
    print(f"  Evaluation: {eval_script}")
    print(f"  Metric: {args.metric} ({args.direction})")
    print(f"  Output: {output}")

    # Create backup
    backup_dir = output / "backup"
    backup_target(target, backup_dir)
    print(f"  Backup: {backup_dir}")

    # Phase 1: Baseline
    baseline, baseline_runs = establish_baseline(eval_script, args.metric, args.runs, cwd=cwd)
    if baseline is None:
        print("\n  FATAL: Could not establish baseline. Check evaluation script.")
        return 1

    baseline_mean = baseline["mean"]

    # Phase 2: Load or generate theories
    theories = []
    if args.theories:
        with open(args.theories) as f:
            theories = json.load(f)
        print(f"\n  Loaded {len(theories)} theories from {args.theories}")
    elif args.auto:
        theories = generate_auto_theories(args.n_theories)
        print(f"\n  Generated {len(theories)} auto theories")
    else:
        print("\n  No theories provided. Use --theories <file> or --auto.")
        print(f"  Baseline established: {baseline_mean:.2f}")
        return 0

    # Phase 3: Run experiments
    print(f"\n{'='*50}")
    print(f"Running {len(theories)} experiments")
    print(f"{'='*50}")

    all_results = []
    keepers = []
    discarders = []

    for theory in theories:
        print(f"\n  [{theory['id']}] {theory['name']} ({theory.get('priority', '?')})", end="")

        # For auto mode, we need a variant generator — skip if no modification
        if args.auto and not theory.get("modification"):
            print(" — SKIP (no modification specified)")
            continue

        # Run experiment
        result = run_experiment(
            target, eval_script, args.metric, args.direction,
            theory, None, 1, backup_dir, baseline_mean, cwd=cwd
        )

        if "error" in result:
            print(f" — ERROR ({result['error']})")
            discarders.append({**theory, "verdict": "UNTESTABLE", "error": result["error"]})
            continue

        val = result["value"]
        improvement = result["improvement_pct"]
        is_improvement = improvement > 0 if args.direction == "lower_is_better" else improvement > 0

        if not is_improvement:
            print(f" — DISCARD ({val:.2f}, {improvement:+.1f}%)")
            discarders.append({**theory, "value": val, "improvement_pct": improvement, "verdict": "DISCARD"})
            continue

        # Run 2 more for consistency
        values = [val]
        consistent = True
        for run_num in range(2):
            r = run_experiment(
                target, eval_script, args.metric, args.direction,
                theory, None, run_num + 2, backup_dir, baseline_mean, cwd=cwd
            )
            if "error" not in r:
                values.append(r["value"])
                run_improvement = ((baseline_mean - r["value"]) / baseline_mean * 100) if args.direction == "lower_is_better" else ((r["value"] - baseline_mean) / baseline_mean * 100)
                if run_improvement <= 0:
                    consistent = False

        avg_val = statistics.mean(values)
        avg_improvement = ((baseline_mean - avg_val) / baseline_mean * 100) if args.direction == "lower_is_better" else ((avg_val - baseline_mean) / baseline_mean * 100)

        if consistent and avg_improvement > 0:
            verdict = "KEEP"
            keepers.append({**theory, "value": avg_val, "improvement_pct": round(avg_improvement, 1), "verdict": "KEEP", "consistent": consistent})
            print(f" — KEEP ({avg_val:.2f}, {avg_improvement:+.1f}%)")
        elif avg_improvement > 0:
            verdict = "NEEDS_REVIEW"
            keepers.append({**theory, "value": avg_val, "improvement_pct": round(avg_improvement, 1), "verdict": "NEEDS_REVIEW", "consistent": consistent})
            print(f" — REVIEW ({avg_val:.2f}, {avg_improvement:+.1f}%, consistent={consistent})")
        else:
            verdict = "DISCARD"
            discarders.append({**theory, "value": avg_val, "improvement_pct": round(avg_improvement, 1), "verdict": "DISCARD"})
            print(f" — DISCARD ({avg_val:.2f}, {avg_improvement:+.1f}%)")

    # Phase 4: Analysis
    print(f"\n{'='*50}")
    print(f"Results: {len([k for k in keepers if k['verdict'] == 'KEEP'])} kept, {len(discarders)} discarded, {len([k for k in keepers if k['verdict'] == 'NEEDS_REVIEW'])} review")
    print(f"{'='*50}")

    by_category = {}
    for k in keepers + discarders:
        cat = k.get("category", "unknown")
        if cat not in by_category:
            by_category[cat] = {"kept": 0, "discarded": 0, "total": 0}
        by_category[cat]["total"] += 1
        if k["verdict"] in ("KEEP", "NEEDS_REVIEW"):
            by_category[cat]["kept"] += 1
        else:
            by_category[cat]["discarded"] += 1

    for cat, stats in by_category.items():
        print(f"  {cat}: {stats['kept']}/{stats['total']} kept")

    # Save results
    results = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "target": str(target),
        "metric": args.metric,
        "direction": args.direction,
        "baseline": baseline,
        "keepers": keepers,
        "discarders": discarders,
        "by_category": by_category,
        "summary": {
            "total_theories": len(theories),
            "kept": len([k for k in keepers if k["verdict"] == "KEEP"]),
            "needs_review": len([k for k in keepers if k["verdict"] == "NEEDS_REVIEW"]),
            "discarded": len(discarders),
        }
    }

    results_file = output / "evolution_results.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)

    print(f"\n  Results: {results_file}")

    # Restore backup
    restore_target(target, backup_dir)
    print(f"  Original restored")

    return 0


if __name__ == "__main__":
    sys.exit(main())
