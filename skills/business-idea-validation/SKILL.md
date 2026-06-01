---
name: business-idea-validation
description: Run investor-grade venture validation before recommending research, landing pages, specialist diligence, MVPs, capital spend, or no-go decisions. Use for startup ideas, business concepts, product validation, regulated ventures, market research, go/no-go memos, and founder/company feasibility checks.
---

# Business Idea Validation

Use this portable skill with Codex, Claude, or any agent runtime when a user wants to validate a business idea realistically. This is not Codex-specific; it must avoid generic coaching advice and decide whether the next step is cheap validation, specialist diligence, a concierge test, a capital plan, or no-go.

## Non-Negotiables

1. **Run the founder/company reality gate first** unless the user already supplied all required context.
2. **Do not recommend a landing page by default.** Landing pages are only valid for low-risk, reachable, testable offers.
3. **Hard-gate specialist-heavy ideas early.** Regulation, insurance, safety, professional advice, trust, or capital intensity can block or reshape validation.
4. **Separate market desirability from ability to execute.** "People might want it" is not enough.
5. **Prefer primary sources for current facts.** Use official, regulator, vendor, and direct customer evidence where possible.
6. **State uncertainty and no-go triggers explicitly.** Do not hide missing evidence behind vague conditional optimism.
7. **Treat software as cheap, but trust, expertise, compliance, distribution, and operations as costly until proven otherwise.**

## Decision Tree

```
Idea received
  -> Run Founder/Company Reality Gate
    -> Missing critical context? Ask targeted questions before research.
    -> Specialist/regulatory/capital/trust block? Route to specialist-led diligence or pause/no-go.
    -> Low-risk reachable customer + clear offer? Route to lean validation.
    -> Trust-heavy but manually fulfillable? Route to concierge validation.
    -> Marketplace/capital-heavy? Route to liquidity or financing diligence first.
  -> Research only the path that can change the decision
  -> Run adversarial gates
  -> Produce go/no-go memo and next action
```

## Track Classification

Classify the idea before external research:

| Track | Use When | Next Step |
| --- | --- | --- |
| `landing-page-test` | Low regulation, low trust burden, clear buyer, simple fulfillment. | Interviews, landing page, deposits, concierge demo. |
| `concierge-validation` | Value needs trust or customization but can be manually delivered. | Sell manually first; productize repeated workflow later. |
| `specialist-led-diligence` | Legal, medical, financial, construction, safety, insurance, certification, or licensed professionals matter. | Confirm specialist path, risk, budget, and legal boundaries before GTM. |
| `capital-intensive-diligence` | Hardware, property, infrastructure, inventory, or operational setup dominates cost. | Validate financing path and staged proof before demand research depth. |
| `marketplace-liquidity-diligence` | Two-sided supply/demand or trust marketplace. | Test wedge, cold start, supply quality, demand frequency, and referral economics. |
| `pause-or-no-go` | Founder lacks budget, access, credibility, legal path, or reachable customers. | Stop, narrow, or find missing partner/capital before research. |

## Core Workflow

1. **Intake**
   - Load `references/00-founder-reality-gate.md`.
   - Ask only questions that change the route or gate result.
   - Output the selected track, assumptions, and missing blockers.

2. **Method Selection**
   - Load `references/01-method-stack.md`.
   - Choose the minimum useful research stack: YC-style user validation, customer discovery, MIT beachhead discipline, HBS/JTBD, Strategyzer hypotheses, and VC memo gates.

3. **Research Protocol**
   - Load `references/02-research-protocol.md`.
   - Browse for current facts when facts can drift: market size, pricing, law, regulation, competitors, incentives, funding, active products, and customer channels.
   - Keep sources in a register with dates checked.

4. **Risk Gates**
   - Load `references/03-gates-and-kill-criteria.md`.
   - Apply gates after each phase: founder fit, customer pain, legal/specialist feasibility, distribution, economics, and evidence quality.

5. **Specialist Branch**
   - Load `references/05-regulated-specialist-ventures.md` when the idea touches regulated or high-trust domains.
   - Require specialist plan, cost, and liability boundaries before recommending build or launch.

6. **Output**
   - Load `references/04-output-templates.md`.
   - Produce a concise Markdown dossier or memo with verdict: `Go`, `Conditional Go`, `Pause`, or `No-Go`.
   - If file output is requested, use `scripts/scaffold_dossier.py` to create the dossier structure.

## Skill-Evolver Use

This skill is designed to be created and improved through `skill-evolver`.

- Start from this skill plus its eval suite.
- Generate theories for intake wording, gate strictness, research flow, regulated-venture branch, memo structure, and single-skill vs multi-skill layout.
- Test each theory independently with `eval/business_idea_validation_eval.py`.
- Keep only variants that improve or preserve pass rate.
- Use field failures as future theories: missed specialist dependency, premature landing-page advice, vague no-go, over-researching obvious blockers, or weak investment realism.

## Single Skill vs Multiple Skills

Start as one modular skill. Split only if evaluation or field usage shows better quality, lower token load, fewer missed risks, or clearer execution.

Potential split candidates:

- `venture-reality-gate`
- `venture-diligence-research`
- `regulated-venture-diligence`
- `venture-investment-memo`

The decision to split must be evidence-based, not aesthetic.

## Common Mistakes

- Starting with competitor research before checking founder/company feasibility.
- Treating "build a landing page" as universally cheap validation.
- Counting market size as evidence that this founder can win.
- Assuming AI makes non-software work cheap.
- Ignoring professional liability, trust, credentialing, or insurance.
- Calling something conditional-go without naming the exact missing evidence.
