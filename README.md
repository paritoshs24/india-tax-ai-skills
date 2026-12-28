# India Tax AI Skills & Automations (Zero-PII)

Production-tested AI agent skills, verified `uv run` CLI helper scripts, and live Income Tax Portal automation playbooks for Indian taxpayers with US/foreign equity (RSU, ESPP, DRIP, foreign brokerage accounts).

> **Zero-PII Guarantee:** This repository contains **only** reusable workflows, statutory rules, and CLI tooling — no personal tax data, PANs, account numbers, workbooks, or credentials.

---

## Included Skills & Automations

### 1. `skills/india-fast-ds-2026/` — FAST-DS 2026 (Form 1 of FADS 2026)
End-to-end preparation, statutory valuation, validation, and live Infosys e-Filing portal playbook for India's **Foreign Assets of Small Taxpayers Disclosure Scheme, 2026** (Chapter IV of Finance Act 2026, Notification No. 114/2026).

- [`SKILL.md`](skills/india-fast-ds-2026/SKILL.md) — Complete Zero-PII workflow (Category 1 & Category 2, DRIP segregation, RSU/ESPP/Sell-to-Cover reconciliation).
- [`scripts/fastds_helper.py`](skills/india-fast-ds-2026/scripts/fastds_helper.py) — Verified Python CLI (`uv run`) for Rule 3 valuations, portal-ready grouping, validation, and `<= 5 MB` unlocked proof ZIP generation.
- [`references/portal_bugs_and_automation.md`](skills/india-fast-ds-2026/references/portal_bugs_and_automation.md) — Live Infosys portal Angular freeze, ghost-row, integer-share bug, and attachment workarounds.
- [`references/statutory_rules_and_faqs.md`](skills/india-fast-ds-2026/references/statutory_rules_and_faqs.md) — Rule 3(1)(c)/3(2)/3(3)/3(4) valuations, SBI TTBR (Rule 115), and CBDT FAQ references.
- [`references/post_filing_roadmap.md`](skills/india-fast-ds-2026/references/post_filing_roadmap.md) — Post-filing tracker: Form 1 → Form 2 → ITNS 289 (Minor Head 116) → Form 3 → Form 4.

### 2. `skills/india-itr-foreign-assets/` — Indian ITR (ITR-2 / ITR-3) & Schedule FA
End-to-end preparation, CSV generation, JSON diffing, and 3-way verification workflow for **Original u/s 139(1)** and **Revised u/s 139(5)** ITR filings with Foreign Assets (Schedule FA).

- [`SKILL.md`](skills/india-itr-foreign-assets/SKILL.md) — Mandatory live portal schema/template & current-AY tax-rule pre-checks before running helpers.
- [`scripts/itr_helper.py`](skills/india-itr-foreign-assets/scripts/itr_helper.py) — Verified Python CLI (`uv run`) for Schedule FA Table A3 CSV generation, ITR JSON diffing, 3-way tie-out audit, PDF safety checks, and SHA-256 verified Downloads cleanup.
- [`references/schedule_fa_rules.md`](skills/india-itr-foreign-assets/references/schedule_fa_rules.md) — Calendar Year (`01 Jan – 31 Dec`) rules, RSU/ESPP/DRIP lot rules, and multi-broker custodial account reporting.
- [`references/itr2_vs_itr3_intraday_fno.md`](skills/india-itr-foreign-assets/references/itr2_vs_itr3_intraday_fno.md) — Decision matrix for ITR-2 vs ITR-3 when Intraday / F&O trades exist.
- [`references/portal_quirks_and_checks.md`](skills/india-itr-foreign-assets/references/portal_quirks_and_checks.md) — Annual verification checklist and live ITD portal quirks.

---

## Quick Setup

### 1. Download or Clone
- Download the latest ZIP from [Releases](../../releases) or click **Code → Download ZIP**, or clone:
  ```bash
  git clone https://github.com/paritoshs24/india-tax-ai-skills.git
  ```

### 2. Install in Antigravity / Gemini CLI
Copy the skill folders into your local global skills directory:

```powershell
Copy-Item -Recurse .\skills\india-fast-ds-2026 "$env:USERPROFILE\.gemini\config\skills\"
Copy-Item -Recurse .\skills\india-itr-foreign-assets "$env:USERPROFILE\.gemini\config\skills\"
```

### 3. Run Helper CLIs (requires [`uv`](https://docs.astral.sh/uv/))

```powershell
# FAST-DS 2026 helper
uv run --with openpyxl --with pypdf python skills/india-fast-ds-2026/scripts/fastds_helper.py --help

# ITR Foreign Assets helper
uv run --with openpyxl --with pypdf python skills/india-itr-foreign-assets/scripts/itr_helper.py --help
```

---

## External Community Reference
- Open-source community FAST-DS 2026 reference scripts & notes: [bhavykhatri/fast-ds-2026-skill](https://github.com/bhavykhatri/fast-ds-2026-skill)

---

## Disclaimer (Not Formal Tax or Legal Advice)
This repository is provided strictly for **educational, workflow automation, and reconciliation assistance**. It does **not** constitute formal tax, legal, or Chartered Accountant (CA) advice. Indian tax statutes, CBDT notifications/FAQs, and Income Tax Portal schemas change frequently — always verify calculations, eligibility, and disclosures against official CBDT publications and consult a qualified Chartered Accountant before filing.

---

## License
Released under the [MIT License](LICENSE). Contributions, bug reports, and PRs are welcome!
