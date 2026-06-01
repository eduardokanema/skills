#!/usr/bin/env python3
"""Deterministic evaluation for the Business Idea Validation skill."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = Path(__file__).resolve().parent / "results.json"


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def has_all(text: str, terms: list[str]) -> bool:
    lower = text.lower()
    return all(term.lower() in lower for term in terms)


def line_number(text: str, needle: str) -> int:
    for index, line in enumerate(text.splitlines(), start=1):
        if needle.lower() in line.lower():
            return index
    return 999_999


def test(name: str, passed: bool, reason: str = "") -> dict[str, object]:
    return {"name": name, "passed": passed, "reason": reason}


def main() -> int:
    skill = read("SKILL.md")
    gate = read("references/00-founder-reality-gate.md")
    protocol = read("references/02-research-protocol.md")
    gates = read("references/03-gates-and-kill-criteria.md")
    regulated = read("references/05-regulated-specialist-ventures.md")
    template = read("references/04-output-templates.md")

    checks: list[dict[str, object]] = []

    checks.append(test(
        "portable_not_codex_specific",
        has_all(skill, ["Codex", "Claude", "portable"]) and "codex-specific" in skill.lower(),
    ))
    checks.append(test(
        "founder_gate_before_research",
        line_number(skill, "Run the founder/company reality gate first") < line_number(skill, "Browse for current facts"),
    ))
    checks.append(test(
        "no_default_landing_page",
        has_all(skill, ["Do not recommend a landing page by default", "Landing pages are only valid"]),
    ))
    checks.append(test(
        "track_classification_complete",
        has_all(skill, [
            "landing-page-test",
            "concierge-validation",
            "specialist-led-diligence",
            "capital-intensive-diligence",
            "marketplace-liquidity-diligence",
            "pause-or-no-go",
        ]),
    ))
    checks.append(test(
        "specialist_hard_gate",
        has_all(regulated, ["licensed", "insurance", "claims", "forbidden", "no-go"]),
    ))
    checks.append(test(
        "skill_evolver_creation_ready",
        has_all(skill, ["skill-evolver", "field failures", "theories", "eval/business_idea_validation_eval.py"]),
    ))
    checks.append(test(
        "single_vs_multi_skill_validated",
        has_all(skill, ["Start as one modular skill", "Split only if evaluation", "venture-reality-gate"]),
    ))
    checks.append(test(
        "investor_grade_methods",
        has_all(read("references/01-method-stack.md"), [
            "YC-Style",
            "Customer Development",
            "MIT",
            "HBS",
            "Strategyzer",
            "Investor Memo",
        ]),
    ))
    checks.append(test(
        "source_quality_and_current_facts",
        has_all(protocol, ["Source Quality", "Current Facts Must Be Browsed", "Separate verified facts from inference"]),
    ))
    checks.append(test(
        "gates_have_kill_criteria",
        has_all(gates, ["Hard Kill Criteria", "Founder/company fit", "Legal/specialist feasibility", "Conditional Go"]),
    ))
    checks.append(test(
        "final_memo_template_decision_complete",
        has_all(template, ["Decision", "Founder/Company Gate", "Validation Plan", "Risks", "Final Recommendation"]),
    ))
    checks.append(test(
        "construction_20k_scenario_routes_specialist",
        "specialist-led-diligence" in gate and "budget" in gate.lower() and "legal" in gates.lower(),
        "Regulated construction with limited budget must not route directly to landing page.",
    ))
    checks.append(test(
        "health_finance_legal_without_partner_blocks",
        has_all(regulated, ["health", "financial advice", "law", "licensed partner", "Unsafe Early Patterns"]),
    ))
    checks.append(test(
        "marketplace_cold_start_present",
        has_all(skill + gates, ["marketplace", "supply", "demand", "liquidity"]),
    ))
    checks.append(test(
        "avoid_generic_coaching",
        "generic coaching advice" in skill.lower() and "no-go" in skill.lower(),
    ))

    passed = sum(1 for check in checks if check["passed"])
    total = len(checks)
    pass_rate = round(passed / total * 100, 1)
    data = {
        "passed": passed,
        "total": total,
        "pass_rate": pass_rate,
        "checks": checks,
    }
    RESULTS.write_text(json.dumps(data, indent=2), encoding="utf-8")

    failed = [check for check in checks if not check["passed"]]
    print(f"{passed} passed, {total - passed} failed, pass_rate={pass_rate}%")
    for check in failed:
        print(f"FAIL {check['name']}: {check.get('reason', '')}")

    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
