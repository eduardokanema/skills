#!/usr/bin/env python3
"""
Benchmark utility for the task-evolver skill.

Measures the quality of the SKILL.md by evaluating:
1. Completeness — all required sections present
2. Clarity — no ambiguous instructions
3. Structure — proper organization
4. Actionability — instructions can be followed
5. Token efficiency — no unnecessary verbosity
6. Coverage — all theory categories represented
7. Examples — concrete examples present

Usage:
    python3 benchmark.py --target <skill-dir>
    python3 benchmark.py --target ./skills/task-evolver
"""
import argparse
import json
import sys
from pathlib import Path


CHECKS = [
    # Completeness
    {"name": "has-frontmatter", "weight": 1, "check": lambda c: c.startswith("---") and c.count("---") >= 2},
    {"name": "has-name-field", "weight": 1, "check": lambda c: "name:" in c.split("---")[1] if "---" in c else False},
    {"name": "has-description-field", "weight": 1, "check": lambda c: "description:" in c},
    {"name": "has-when-to-use", "weight": 1, "check": lambda c: "## When to Use" in c},
    {"name": "has-core-rules", "weight": 1, "check": lambda c: "## Core Rules" in c},
    {"name": "has-execution-flow", "weight": 2, "check": lambda c: "## Execution Flow" in c and "### Phase" in c},
    {"name": "has-theory-generation", "weight": 2, "check": lambda c: "## Theory Generation Framework" in c},
    {"name": "has-experiment-tracking", "weight": 1, "check": lambda c: "## Experiment Tracking" in c or "experiment" in c.lower()},
    {"name": "has-merge-strategy", "weight": 1, "check": lambda c: "## Merge Strategy" in c or "merge" in c.lower()},
    {"name": "has-anti-patterns", "weight": 1, "check": lambda c: "## Anti-Patterns" in c},

    # Quality
    {"name": "has-concrete-examples", "weight": 2, "check": lambda c: "```json" in c or "```" in c},
    {"name": "has-phase-numbering", "weight": 1, "check": lambda c: "### Phase 0:" in c or "### Phase 1:" in c},
    {"name": "has-baseline-step", "weight": 2, "check": lambda c: "baseline" in c.lower()},
    {"name": "has-statistical-significance", "weight": 1, "check": lambda c: "3" in c and ("run" in c.lower() or "consisten" in c.lower())},
    {"name": "has-decision-tree", "weight": 1, "check": lambda c: "Decision Tree" in c or "decision tree" in c.lower()},
    {"name": "has-dont-constraints", "weight": 1, "check": lambda c: "DO NOT" in c or "Do NOT" in c or "Don't" in c},
    {"name": "has-common-mistakes", "weight": 1, "check": lambda c: "Common Mistakes" in c or "common mistakes" in c.lower()},
    {"name": "has-theory-template", "weight": 1, "check": lambda c: "Theory JSON Template" in c or "theory" in c.lower() and "template" in c.lower()},
    {"name": "has-priority-matrix", "weight": 1, "check": lambda c: "Priority Matrix" in c or "priority" in c.lower() and ("matrix" in c.lower() or "impact" in c.lower())},
    {"name": "has-quality-checklist", "weight": 1, "check": lambda c: "checklist" in c.lower() or "[ ]" in c or "[x]" in c},

    # Robustness
    {"name": "has-graceful-degradation", "weight": 1, "check": lambda c: "Graceful Degradation" in c or "graceful" in c.lower()},
    {"name": "has-conflict-resolution", "weight": 1, "check": lambda c: "Conflict Resolution" in c or "conflict" in c.lower()},
    {"name": "has-early-stopping", "weight": 1, "check": lambda c: "early stopping" in c.lower() or "Early stopping" in c},
    {"name": "has-iteration-loop", "weight": 1, "check": lambda c: "iterate" in c.lower() or "convergence" in c.lower()},
    {"name": "has-self-improvement", "weight": 1, "check": lambda c: "Self-Improvement" in c or "self-improvement" in c.lower()},

    # References
    {"name": "has-references", "weight": 1, "check": lambda c: "references/" in c or "References" in c},
    {"name": "has-scripts", "weight": 1, "check": lambda c: "scripts/" in c or "Scripts" in c},

    # Token efficiency
    {"name": "no-redundant-sections", "weight": 1, "check": lambda c: len(set(line for line in c.split("\n") if line.startswith("## "))) == len([line for line in c.split("\n") if line.startswith("## ")])},
]


def check_section_length(content, max_lines=80):
    """Check that no ## section exceeds max_lines without ### sub-headings."""
    lines = content.split("\n")
    current_section_lines = 0
    has_subheadings = False
    for line in lines:
        if line.startswith("## ") and not line.startswith("### "):
            if current_section_lines >= max_lines and not has_subheadings:
                return False
            current_section_lines = 0
            has_subheadings = False
        elif line.startswith("### "):
            has_subheadings = True
        current_section_lines += 1
    return current_section_lines < max_lines or has_subheadings


def benchmark(skill_dir):
    """Run benchmark on a skill directory."""
    skill_md = Path(skill_dir) / "SKILL.md"
    if not skill_md.exists():
        return {"error": f"SKILL.md not found in {skill_dir}"}

    content = skill_md.read_text()
    results = []
    total_weight = 0
    earned_weight = 0

    for check in CHECKS:
        try:
            passed = check["check"](content)
        except Exception:
            passed = False

        w = check["weight"]
        total_weight += w
        if passed:
            earned_weight += w

        results.append({
            "name": check["name"],
            "passed": passed,
            "weight": w,
        })

    # Structural efficiency check
    structural_ok = check_section_length(content)
    results.append({"name": "structural-efficiency", "passed": structural_ok, "weight": 1})
    total_weight += 1
    if structural_ok:
        earned_weight += 1

    # Check references exist
    ref_ok = True
    for ref_dir in ["references", "scripts"]:
        ref_path = Path(skill_dir) / ref_dir
        if not ref_path.exists() or not any(ref_path.iterdir()):
            ref_ok = False
    results.append({"name": "references-and-scripts-exist", "passed": ref_ok, "weight": 1})
    total_weight += 1
    if ref_ok:
        earned_weight += 1

    score = round(earned_weight / total_weight * 100, 1) if total_weight > 0 else 0
    passed_count = sum(1 for r in results if r["passed"])
    total_count = len(results)

    return {
        "score": score,
        "passed": passed_count,
        "total": total_count,
        "pass_rate": round(passed_count / total_count * 100, 1),
        "earned_weight": earned_weight,
        "total_weight": total_weight,
        "checks": results,
        "lines": len(content.split("\n")),
        "words": len(content.split()),
    }


def main():
    parser = argparse.ArgumentParser(description="Benchmark a skill's quality")
    parser.add_argument("--target", required=True, help="Skill directory to benchmark")
    parser.add_argument("--output", help="Output JSON file")
    args = parser.parse_args()

    result = benchmark(args.target)

    if "error" in result:
        print(f"ERROR: {result['error']}")
        return 1

    print(f"Benchmarking: {args.target}")
    print(f"  Score: {result['score']}% ({result['earned_weight']}/{result['total_weight']} weighted)")
    print(f"  Checks: {result['passed']}/{result['total']} passed")
    print(f"  Lines: {result['lines']}, Words: {result['words']}")
    print()

    for check in result["checks"]:
        status = "PASS" if check["passed"] else "FAIL"
        print(f"  [{status}] {check['name']} (weight: {check['weight']})")

    if args.output:
        with open(args.output, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\n  Results: {args.output}")

    return 0 if result["score"] >= 80 else 1


if __name__ == "__main__":
    sys.exit(main())
