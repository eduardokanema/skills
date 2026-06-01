#!/usr/bin/env python3
"""Create a Business Idea Validation research dossier skeleton."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path


FILES = {
    "00-founder-company-gate.md": "# Founder/Company Gate\n\n",
    "01-hypotheses.md": "# Hypotheses\n\n",
    "02-source-register.md": "# Source Register\n\n| Source | Grade | Date Checked | Use |\n| --- | --- | --- | --- |\n",
    "03-market-customer.md": "# Market And Customer\n\n",
    "04-specialist-legal-risk.md": "# Specialist, Legal, And Operational Risk\n\n",
    "05-competition-distribution.md": "# Competition And Distribution\n\n",
    "06-economics-investment.md": "# Economics And Investment\n\n",
    "final-go-no-go-memo.md": "# Go/No-Go Memo\n\nCurrent as of {today}.\n\n## Decision\n\n",
}

GATES = [
    "gate-0-founder-company-fit.md",
    "gate-1-customer-pain.md",
    "gate-2-market-wedge.md",
    "gate-3-competitive-edge.md",
    "gate-4-specialist-legal-feasibility.md",
    "gate-5-distribution-economics.md",
    "gate-6-adversarial-review.md",
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold a business idea validation dossier.")
    parser.add_argument("output_dir", help="Directory to create.")
    parser.add_argument("--landing-page", action="store_true", help="Include landing-page brief.")
    args = parser.parse_args()

    root = Path(args.output_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    (root / "gates").mkdir(exist_ok=True)

    today = date.today().isoformat()
    for name, content in FILES.items():
        path = root / name
        if not path.exists():
            path.write_text(content.format(today=today), encoding="utf-8")

    for name in GATES:
        path = root / "gates" / name
        if not path.exists():
            title = name.removesuffix(".md").replace("-", " ").title()
            path.write_text(f"# {title}\n\nDecision:\n\nRationale:\n\n", encoding="utf-8")

    if args.landing_page:
        path = root / "landing-page-brief.md"
        if not path.exists():
            path.write_text("# Landing Page Brief\n\n", encoding="utf-8")

    print(f"Created dossier skeleton: {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
