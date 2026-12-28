---
name: india-itr-foreign-assets
description: >-
  End-to-end workflow and verified helper CLI for preparing, validating, and
  filing Indian Income Tax Returns (ITR-2 and ITR-3, Original u/s 139(1) or
  Revised u/s 139(5)) with Foreign Assets (Schedule FA — US RSU, ESPP, DRIP,
  multi-broker US custodial accounts), Capital Gains, and optional Intraday /
  F&O business trading (ITR-3). Enforces mandatory live portal schema/template
  and current-AY tax-rule pre-checks before running any helper script.
---

# Indian ITR (ITR-2 & ITR-3) + Foreign Assets Filing Skill

## Overview

A repeatable annual runbook and `uv run` Python CLI helper for salaried Indian
residents holding foreign equity / brokerage accounts (e.g., E*TRADE / Morgan
Stanley RSUs, ESPP, DRIP; INDmoney / Alpaca / DriveWealth / IBKR / Vested US
stocks) — with or without **Intraday equity** and **Futures & Options (F&O)**
trading.

**Core Philosophy:**
1. **Never trust last year's format or slabs blindly.** Every Assessment Year,
   the Income Tax Department (ITD) changes CSV templates, JSON keys, and tax
   rates. Gate 0 enforces live verification BEFORE any script runs.
2. **Never auto-submit, auto-pay, or auto-e-verify.** Always stop at
   `Validation successful (0 errors)` / `Pay Now` so the taxpayer reviews,
   pays challans, and completes Aadhaar OTP / EVC verification themselves.
3. **Never pass encrypted or digitally signed PDFs directly to multimodal file
   readers** (`HTTP 400 INVALID_MEDIA` risk). Always inspect and extract PDF
   text via `uv run --with pypdf`.

---

## Dependencies

- **`uv`** (Python package/runner): Required to execute `scripts/itr_helper.py`
  without polluting global Python (`uv run --with openpyxl --with pypdf ...`).
- **Browser automation (`browser` subagent / Chrome DevTools):** Used for live
  IT Portal (`eportal.incometax.gov.in`) inspection, downloading fresh templates
  / Pre-filled JSON, and filling schedules step-by-step while pausing before
  payment or submission.

---

## Mandatory Pre-Flight Gate (Gate 0 — NEVER SKIP)

> **CRITICAL RULE:** Do **NOT** execute `scripts/itr_helper.py` to generate any
> portal upload CSV or rely on prior-year JSON schema mappings until ALL four
> checks below pass for the **current Assessment Year (AY)**:

1. **Check Current-AY Tax Law Updates (Web Search):**
   - Verify current Finance Act slabs (New vs Old Regime), Standard Deduction,
     Surcharge & Marginal Relief thresholds (e.g., above ₹50L / ₹1Cr), `80CCD(2)`
     employer NPS cap, Capital Gains rates (`111A` STCG, `112A` LTCG, foreign
     unlisted/non-STT equity holding period & rates), Section `44AB` Tax Audit
     limits for F&O/Intraday, and Schedule FA disclosure/penalty rules.
2. **Check Live Portal CSV Template (`check-template`):**
   - Download the **fresh** `Download CSV Template` directly from the live IT
     Portal's `Schedule FA -> Table A3` screen for the current AY.
   - Run `check-template --template <fresh_template.csv> --output <out.json>`
     and inspect column count, header labels, trailing commas, and test a 1-row
     or live parser check if headers changed from prior AY.
   - If the portal changed headers or parsing rules, **update the script/mapping
     first** — never blindly upload last year's CSV layout.
3. **Check Live Portal JSON Schema:**
   - Download the current AY's **Pre-filled JSON** (or filed Original JSON when
     revising u/s `139(5)`) before inspecting or diffing keys.
4. **Encrypted PDF Safety Check (`check-pdf-safe`):**
   - Before reading any Form 16, AIS, FAI, or broker PDF, run `check-pdf-safe`
     via `uv run`. Never send encrypted/signed PDFs to raw binary file readers.

---

## Step-by-Step Filing Workflow

### Step 1 — Form Selection Gate (`ITR-2` vs `ITR-3`)
Inspect ALL Indian and foreign broker P&L / tax reports (`01 Apr` to `31 Mar` of
the Financial Year) BEFORE selecting an ITR form:

- **Choose `ITR-3`** if the taxpayer has **ANY** of:
  - **Intraday Equity Trading** (Speculative Business Income u/s 43(5))
  - **Futures & Options (F&O / Derivatives)** (Non-Speculative Business Income)
  - Any other business/profession or partnership income
  - *Read [references/itr2_vs_itr3_intraday_fno.md](./references/itr2_vs_itr3_intraday_fno.md)
    for turnover calculation, Section `44AB` tax audit gate, `Part A-BS` /
    `Part A-P&L` / `Schedule BP`, loss carry-forward (`Schedule CFL`), and
    `Schedule FA` continuity inside ITR-3.*
- **Choose `ITR-2`** if income is strictly **Salary + House Property + Capital
  Gains (Indian/US stocks, MFs) + Other Sources (Interest/Dividends) + Foreign
  Assets** with **zero** Intraday/F&O/business trades.

### Step 2 — Collect & Verify All Sources (Zero-Leakage Checklist)
1. **India Income:** Form 16 (Part A, Part B, Form 12BA perquisites), AIS & TIS,
   Form 26AS, Bank Savings/FD interest across all active accounts, Indian
   broker tax P&L reports (stocks, MFs, Intraday, F&O, dividends).
2. **Foreign Equity & Accounts (ALL Brokers — e.g., E*TRADE + INDmoney/Alpaca/IBKR/Vested):**
   - Strictly **Calendar Year (`01 Jan` to `31 Dec`)** for **Schedule FA**!
     *(Never use Apr–Mar Financial Year for Schedule FA. See
     [references/schedule_fa_rules.md](./references/schedule_fa_rules.md).)*
   - Strictly **Financial Year (`01 Apr` to `31 Mar`)** for **Schedule CG**
     (sales), **Schedule OS** (foreign dividends/interest), **Schedule FSI / TR
     / Form 67** (if foreign tax was withheld and FTC is claimed).
   - Verify every broker's account opening date, peak balance (incl. cash if
     significant), `31 Dec` closing balance (shares + uninvested cash/BDP),
     every vested RSU/ESPP/DRIP lot, and every buy/sell trade.

### Step 3 — Build & Reconcile Master Workbook + Portal CSV
1. Update the master Excel workbook with all lots (`RSU`, `ESPP`, `DRIP`, plus
   any secondary US brokers like INDmoney/Alpaca) and Table A2 custodial rows.
2. Verify exact reconciliation:
   - `Table A2 Closing` = `Table A3 Closing (Shares)` + `31 Dec Account Cash (INR)`
   - `Table A3 Closing CSV Sum` vs `Excel Exact Sum` differs ONLY by integer
     per-row rounding (typically `₹1–₹30`).
   - Confirm peak INR/share date across all trading days of the Calendar Year.
3. Generate the Table A3 CSV using `scripts/itr_helper.py build-fa-csv` passing
   the **freshly downloaded current-AY `--template`** from Gate 0.

### Step 4 — Live Portal Filling (Checkpoint-by-Checkpoint)
Delegate live browser entry to the `browser` subagent in crisp checkpoints,
reporting each stage to the user:
1. **Checkpoint 1:** User logs in (`eportal.incometax.gov.in`) -> open current
   AY Online `ITR-2` or `ITR-3` (`139(1)` Original or `139(5)` Revised with
   Original Ack No. & Date).
2. **Checkpoint 2:** Select ONLY applicable schedules (for `ITR-2`: `Part A-Gen`,
   `S`, `HP`, `CG`, `OS`, `CYLA`, `BFLA`, `CFL`, `SI`, `VI-A`, `FA`, `AMTC`,
   `TP`; uncheck `Tax deferred on ESOP` unless DPIIT startup! For `ITR-3`: also
   enable `Part A-BS`, `Part A-P&L`, `Schedule BP`, `Nature of Business`, etc.).
3. **Checkpoint 3:** Verify & confirm Salary (`17(1)`, `17(2)` ESOP/RSU code
   `17`, `16(ia)`), Capital Gains (`SaleOnOtherAssets` for US stocks + exact
   Section F quarterly breakup), Business/P&L (if ITR-3), OS, VI-A (`80CCD(2)`),
   and Tax Paid (`TDS1`, `Schedule IT` challans).
4. **Checkpoint 4:** Fill `Schedule FA`:
   - **Table A2:** 1 row per foreign custodial account (exact opening date,
     peak balance, closing balance incl. cash, gross sale proceeds/dividends).
   - **Table A3:** Upload the verified CSV; spot-check Row 1, sold lots, and
     last row in Edit mode to verify dropdown country code & date binding.
5. **Checkpoint 5:** Confirm `Part B-TI` & `Part B-TTI`.
   - If extra Self-Assessment Tax is payable -> **STOP** and show exact
     breakup (`Tax + Surcharge + Cess + 234B/234C`); let the user pay via
     `e-Pay Tax` (Minor Head `300`), then link challan in `Tax Paid` so
     `Balance Payable = ₹0`.
   - Run **Internal Validation** & **Upload Level Validation** -> confirm **`0`
     errors** -> **HARD STOP before `Proceed To Verification` / Submit**.

### Step 5 — Post-Filing 3-Way Audit & Clean Archive
After the user e-Verifies (Aadhaar OTP) and downloads all official files:
1. Archive all **6 official documents** into a numbered folder (`ITR-V`,
   `Filed Form PDF`, `Filed JSON`, `143(1) Intimation Order`, `Challan Receipt`,
   `Original JSON` if revised).
2. Run `diff-itr-json` (Original/Pre-filled vs Filed JSON) to verify zero
   unintended changes.
3. Run `audit-fa-tieout` (Filed JSON ↔ CSV ↔ Excel) to verify `0` row
   mismatches.
4. Run `clean-downloads --dry-run` first, review the report, then clean
   SHA-256 verified redundant duplicates from `Downloads` without touching any
   unrelated personal files.

---

## Utility Scripts (`scripts/itr_helper.py`)

Run all commands via `uv run` (never bare `python`):

```powershell
# 1. Inspect fresh downloaded IT Portal Table A3 CSV template (Gate 0 mandatory)
uv run --with openpyxl --with pypdf python scripts/itr_helper.py check-template `
  --template "path/to/portal_template.csv" `
  --output "template_check.json"

# 2. Build portal-ready Table A3 CSV (REQUIRES fresh --template + --cy-year)
uv run --with openpyxl --with pypdf python scripts/itr_helper.py build-fa-csv `
  --input "path/to/table_a3_source.csv" `
  --template "path/to/portal_template.csv" `
  --cy-year 2026 `
  --output "ScheduleFA_TableA3_PORTAL.csv"

# 3. Recursive key-by-key diff between Original/Pre-filled and Revised/Filed JSON
uv run --with openpyxl --with pypdf python scripts/itr_helper.py diff-itr-json `
  --orig "path/to/original.json" `
  --rev "path/to/filed.json" `
  --output "itr_diff_report.json"

# 4. Row-by-row 3-way audit: Filed JSON Schedule FA vs uploaded CSV
uv run --with openpyxl --with pypdf python scripts/itr_helper.py audit-fa-tieout `
  --json "path/to/filed.json" `
  --csv "path/to/ScheduleFA_TableA3_PORTAL.csv" `
  --output "fa_tieout_report.json"

# 5. Check PDFs for encryption/digital signatures before reading (prevents HTTP 400)
uv run --with openpyxl --with pypdf python scripts/itr_helper.py check-pdf-safe `
  --path "path/to/folder_or_file.pdf" `
  --output "pdf_safety_report.json"

# 6. SHA-256 verified Downloads cleanup (defaults to --dry-run; pass --apply to delete verified dups)
uv run --with openpyxl --with pypdf python scripts/itr_helper.py clean-downloads `
  --downloads "%USERPROFILE%\Downloads" `
  --archive "path/to/tax_archive" `
  --since "2027-07-01" `
  --output "cleanup_plan.json"
```

---

## Reference Guides

- [ITR-2 vs ITR-3 (Intraday & F&O Guide)](./references/itr2_vs_itr3_intraday_fno.md)
- [Schedule FA Calendar Year & Multi-Broker Rules](./references/schedule_fa_rules.md)
- [Live ITD Portal Quirks & Annual Verification Checklist](./references/portal_quirks_and_checks.md)

---

## Common Mistakes

1. **Filing ITR-2 when Intraday or F&O trades exist:** Even a `₹100` intraday or
   F&O loss/profit disqualifies `ITR-2` and mandates `ITR-3`. Always check every
   Indian broker's Intraday & F&O sheets first.
2. **Filing Schedule FA on Apr–Mar Financial Year instead of Jan–Dec Calendar
   Year:** CBDT Notifications `21/2022` & `23/2022` mandate Calendar Year
   (`01 Jan–31 Dec`). Including Jan–Mar next-year lots inflates balances and
   causes cross-year duplication.
3. **Blindly reusing last year's CSV or JSON scripts without Gate 0 checks:**
   ITD's online `uploadCsvFile()` has brittle parser quirks (e.g., naive
   `line.split(",")`, unquoted rows, exact header matching) that can change
   between AY releases. Always run `check-template` on a fresh portal download.
4. **Forgetting secondary US apps (INDmoney/Alpaca/Vested) or DRIP lots:**
   Schedule FA has **zero minimum threshold** once aggregate foreign assets
   exceed the statutory threshold; omitting a small ₹5,000 US broker account or
   fractional DRIP shares leaves an avoidable disclosure gap.
5. **Directly reading encrypted/signed Form 16 or AIS/FAI PDFs with raw media
   tools:** Causes unrecoverable `HTTP 400 INVALID_MEDIA` errors in chat
   sessions. Always run `check-pdf-safe` and extract text with `pypdf`.
