---
name: india-fast-ds-2026
description: >-
  End-to-end Zero-PII workflow, verified uv-run CLI, and live Infosys portal
  playbook for preparing, validating, and filing India's FAST-DS 2026 (Form 1
  of FADS 2026 — Foreign Assets of Small Taxpayers Disclosure Scheme, Chapter IV
  of Finance Act 2026, Notification No. 114/2026). Covers Category 1 (60% tax +
  additional amount) & Category 2 (₹1,00,000 flat fee), Rule 3(1)(c)/3(2)/3(3)/3(4)
  valuations, DRIP segregation, RSU/ESPP/Sell-to-Cover reconciliation, exact
  FY-grouped portal entry avoiding Infosys Angular freeze/ghost-row/attachment
  bugs, ≤5 MB unlocked proof ZIP generation, and post-filing Form 2 -> ITNS 289
  -> Form 3 -> Form 4 tracking.
---

# India FAST-DS 2026 (`Form 1 of FADS 2026`) — Filing & Audit Skill

## Overview

A battle-tested, **Zero-PII** workflow and `uv run` Python CLI for resident
Indian taxpayers regularizing past Schedule FA omissions and undisclosed foreign
income/assets (e.g., US employer RSUs, ESPP, DRIP shares, foreign brokerage
dividends, capital gains, or bank/custodial accounts) under the **Foreign Assets
of Small Taxpayers – Disclosure Scheme, 2026 (`FAST-DS 2026`)** before the
**`31-Dec-2026`** statutory deadline.

**Core Philosophy & Guardrails:**
1. **Strict Zero Auto-Submit / Zero Auto-Pay:** Always **HARD STOP** on the
   Form 1 `Preview` screen before `Proceed to e-Verify`. Never enter passwords,
   bypass CAPTCHA/OTP, submit Form 1/Form 3, or execute challan payments.
2. **Never trust cached tax rules blindly (Gate 0):** Always check for any fresh
   CBDT circular/extension and verify `e-Proceedings = 0` (Section 140) before
   filing — Form 1 becomes irreversible once Form 2 is issued (FAQ Q84/Q86), and
   all FAST-DS payments are **non-refundable**.
3. **Never touch encrypted/signed PDFs with raw multimodal readers:** Always
   decrypt password-protected Form 16 / AIS FAI PDFs programmatically via
   `FASTDS_PDF_PASSWORD` environment variable (never log, echo, or pass passwords
   on CLI flags!).
4. **This skill is a compliance workflow tool, not legal or tax advice.** Always
   have a qualified Chartered Accountant (CA) review the final `Preview PDF` and
   `Computation Statement` before clicking `Proceed to e-Verify`.

---

## Dependencies

- **`india-itr-foreign-assets` (Recommended Companion Skill):** Use this first
  whenever the **current Assessment Year (`AY 2026-27`, CY 2025 Schedule FA)**
  return needs a free `u/s 139(5)` revision (e.g., adding CY 2025 DRIP, cash,
  secondary US brokers, or RSU Sell-to-Cover lots) so CY 2025 is cleanly
  excluded from FAST-DS per **CBDT FAQ Q52** before Form 1 is submitted.
- **`uv` Python Runner:** All CLI commands run via `uv run` (never bare `python`
  or global `pip install`).
- **Browser Automation (`browser` subagent / Chrome DevTools):** Used for live
  `eportal.incometax.gov.in` filling using single-call `async` batch scripts
  (use a fast model like `flash` for UI automation and keep `evaluate_script`
  return payloads `< 1.5 KB`!).

---

## Mandatory Pre-Flight Gate (Gate 0 — NEVER SKIP)

Before building any computation pack or opening Form 1 on the portal, complete
ALL five checks:

1. **Live CBDT Circular / Deadline Check (Web Search):** Verify whether CBDT has
   issued any circular/FAQ beyond **Notification No. 114/2026** and
   **Supplementary FAQs Q51–Q93 (`20-Nov-2026`)**, and confirm the `31-Dec-2026`
   filing deadline.
2. **Section 140 Eligibility & `e-Proceedings` Check:**
   - Confirm on `eportal.incometax.gov.in → Pending Actions → e-Proceedings`
     that there are **`0`** pending proceedings/notices, **no completed Black
     Money Act (BMA) assessment/penalty** for covered years, and **no PMLA
     proceeding** (FAQ Q50, Q64–65).
3. **BMA ₹20 Lakh Threshold Necessity Check (FAQ Q67):**
   - Check each historical Calendar Year's aggregate non-immovable foreign asset
     value. If tax-paid holdings NEVER exceeded `₹20 lakh` in any missed year
     and all dividends/gains were already taxed, Category 2 (`₹1,00,000` fee)
     may be unnecessary!
4. **Current-Year ITR (`AY 2026-27`) Sync First (FAQ Q51–52):**
   - Ensure `AY 2026-27` (`CY 2025` Schedule FA: Table A2 + Table A3 incl. cash,
     DRIP, secondary brokers, and CY 2025 Sell-to-Cover lots) is filed/revised
     *first* (free u/s `139(5)` up to `31-Dec-2026`), so its latest `ITR-V` Ack
     can be enclosed in the Asset ZIP as FAQ Q52 proof.
5. **Complete Broker & Tax Source Reconciliation (Zero-Leakage):**
   - Collect ALL years' official broker year-end statements + **`31-Mar-2026`
     Valuation Date statement**, ALL `Form 1042-S`, AIS `FAI.pdf`, employer
     `Form 16 + Form 12BA` (proving RSU/ESPP perquisite TDS), ALL ESPP/RSU
     confirmations, and pre-FY 2025-26 sale trade confirmations.
   - Verify domestic FIU-IND INR platforms (e.g., Indian INR crypto apps) are
     separated out as domestic (NOT foreign assets).

---

## 5-Phase Filing Workflow

### Phase 1 — Forensic Audit & Rule 3 Master Workbook
Read [references/statutory_rules_and_faqs.md](./references/statutory_rules_and_faqs.md)
for exact statutory formulas.
1. **3-Way Dividend Tie-Out (`0.00` USD diff):** Reconcile broker statements ↔
   US `Form 1042-S` ↔ AIS `FAI.pdf`.
2. **Strict Rule 3(3) DRIP Segregation (FAQ Q70 & Q72):**
   - Put ALL DRIP shares bought from untaxed dividends into **Category 1(a)**
     (`Annex 1 — A5(a)`), NEVER Category 2(b)!
   - Deduct exact USD reinvested into DRIP (`$R`) from Gross Dividends (`$G`)
     **in USD first**; offer only the uninvested residual (`$G − $R`, covering
     US withholding tax + cash dividends + BDP interest) in **Category 1(b)**
     (`Annex 2 — I1`) converted via **Rule 115 SBI TT Buying Rate** (last day of
     preceding month). No Foreign Tax Credit is allowed inside FAST-DS (FAQ Q87).
3. **Capital Gains (`Sec. 49(2AA)` + `Sec. 70`):**
   - Compute pre-FY 2025-26 sales (Market + Sell-to-Cover) in INR via Rule 115
     SBI TTBR. Net same-FY losses against same-FY gains; offer ONLY positive-FY
     net gains in **Category 1(b) `I1`** (negative FYs = `Nil`, no carry-forward).
4. **Quoted Share Valuation (`Rule 3(1)(c)`, `3(2)`, `3(4)`, FAQ Q55/Q73):**
   - **Held on `31-Mar-2026`:** `MAX(Cost, 31-Mar-2026 High/Low Avg)` ×
     **`₹94.6543`** (`30-Mar-2026` RBI rate; none published on `31-Mar-2026`).
     Verify `0.000` share diff against the official `31-Mar-2026` statement!
   - **Sold before `31-Mar-2026` (omitted FYs):** `MAX(Cost, Net Sale Proceeds)`
     × `₹94.6543`, Valuation Date = actual Sale Date.
5. **Run `calc-payable` & `group-portal-rows`:**
   - Verify Cat 1 `≤ ₹1 Crore` (`60% = 30% tax + 30% additional`) and Cat 2
     `≤ ₹5 Crore` (`₹1,00,000` flat fee).
   - Group 100+ lots into exact-to-the-rupee **FY × (`Cost ≥ Val` vs `Val > Cost`)**
     portal rows (`group-portal-rows`) so lot-by-lot `SUM(MAX)` matches the
     portal sum down to `₹1` while avoiding the Infosys Row 11 browser freeze!

### Phase 2 — Blind Cross-Check (Independent Audit)
- Before building PDFs/ZIPs, independently verify `0` Excel formula errors (via
  real Excel recalculation), `0.000` share tie-out vs `31-Mar-2026` statement,
  `$0.00` dividend tie-out vs `1042-S`, and exact Form 12BA perquisite coverage.

### Phase 3 — Formal Computation Statement & `≤ 5 MB` Unlocked Proof ZIPs
1. Generate a clean, formal `01_Computation_Statement.pdf` (zero internal notes
   or draft labels) containing ALL lot-by-lot Annexures (`A` Dividends/Int,
   `B` Held DRIP + RSU/ESPP lots, `C` Sold lots & FY CG, `D` Form 16/12BA, FX/
   price sources, portal FY-grouping note per CBDT FAQ Q93, and Documents Index).
2. Build **two** ZIPs using **unique dated filenames** (e.g.,
   `Income_Supporting_Docs_I1_Final_v2.zip` and
   `Asset_Valuation_Report_A5_Final_v2.zip`) via `fastds_helper.py build-zips`:
   - **Income ZIP (`Annex 2 — I1`):** Computation Statement + all full untrimmed
     `Form 1042-S` + unlocked AIS `FAI.pdf` + Dividend/CG summary.
   - **Asset ZIP (`Annex 1 — A5(a)` & `Annex 4 — A5(a)`):** Computation Statement
     + all full untrimmed Year-End & `31-Mar-2026` Broker Statements + unlocked
     `Form 16 / 12BA` + Sale Trade Confirmations & Valuation Proof + ESPP/RSU
     confirmations + latest `AY 2026-27` `ITR-V` Ack.
3. Run `fastds_helper.py audit-zips` to confirm BOTH ZIPs are **`≤ 5.00 MB`**,
   have **`0` encrypted PDFs**, zero blank unexpected pages, and identical
   SHA-256 for `01_Computation_Statement.pdf`.

### Phase 4 — Live Portal Filling (`Form 1 of FADS 2026`) & Pre-e-Verify Audit
Read [references/portal_bugs_and_automation.md](./references/portal_bugs_and_automation.md)
before touching Chrome!
1. Start a **fresh** Online `Form 1 of FADS 2026` draft (`e-File → Income Tax
   Forms → File Income Tax Forms → Forms as per other Acts`).
2. Complete **Part A** (verify pre-filled PAN/address) and **Part B** (tick ONLY
   applicable categories: e.g., `1`, `2`, `4`; leave `3` unchecked unless NR/RNOR).
3. Fill **Annex 2 (`I1`)**, **Annex 1 (`A5(a)`)**, and **Annex 4 (`A5(a)`)**
   using **single-call `async` JS batches of 4–5 rows**, saving after EVERY batch.
   - **NEVER delete a row inside an unsaved annexure** (Infosys ghost-row bug!).
   - If `Save` ever silently no-ops, use the proven recovery:
     **`Cancel → "Yes" (Save Draft) → Resume → Save`**.
4. **Attach ALL ZIPs LAST in one sitting** (Annex 1, Annex 2, Annex 4), then
   verify & save **Part C & D** (confirm exact rupee match!) and **Verification**
   (Place + Date).
5. **MANDATORY Attachment-Bug Proof:** Exit back to Drafts list → click
   **`Resume`** → open **`Preview`** → click **`Download`** to save the live
   Preview PDF.
6. Run `fastds_helper.py audit-preview` on the downloaded Preview PDF to verify:
   - **`0` cell mismatches** across all rows & totals (`Part C & D`),
   - **Zero stray `"Yes"` toggles** on empty sections (`A1–A4, A6`),
   - **Exact `_Final_<date>.zip` filenames** visible in Annex 1, Annex 2, and
     Annex 4!
7. **HARD STOP right at `Proceed to e-Verify`!** Let the user manually complete
   **Aadhaar OTP e-Verify**, then download BOTH **Acknowledgement Receipt
   (`ARN.pdf`)** and **Watermark-Free Filed Form 1 (`Download Form`)** from
   `View Filed Forms`.

### Phase 5 — Post-Filing Calendar & Clean Archive
Follow [references/post_filing_roadmap.md](./references/post_filing_roadmap.md):
- Archive `ARN.pdf`, watermark-free `Filed Form 1 PDF`, `Computation Statement`,
  Excel workbook, and both uploaded ZIPs together.
- Track: **Form 2** (by `31-Jan-2027`) → **`ITNS 289` (Minor Head `116`)**
  payment (interest-free within 2 months of end of Form 2 month; follow exact
  date printed on Form 2) → **Form 3** (file **ONCE**!) → **Form 4** (permanent
  BMA Immunity Certificate!).

---

## Quick Start & Utility Scripts (`scripts/fastds_helper.py`)

Run all commands via `uv run` (never bare `python`):

```powershell
# 1. Calculate FAST-DS 2026 payable amount, caps & statutory deadlines
uv run python scripts/fastds_helper.py calc-payable `
  --cat1-asset 100000 `
  --cat1-income 25000 `
  --cat2-asset 2500000 `
  --form1-date 2026-12-20 `
  --form2-date 2027-01-31 `
  --output payable_report.json

# 2. Group 100+ raw share lots into exact-to-the-rupee FY portal rows (zero Rs 1 diff!)
uv run python scripts/fastds_helper.py group-portal-rows `
  --input raw_lots.csv `
  --mode held `
  --security-prefix "Equity Shares-Common Stock" `
  --output grouped_annex4_held.json

# 3. Build <= 4.8 MB unlocked, untrimmed proof ZIP from a JSON manifest
#    (Set $env:FASTDS_PDF_PASSWORD only in memory if unlocking encrypted Form 16/FAI)
uv run --with pymupdf python scripts/fastds_helper.py build-zips `
  --manifest zip_manifest.json `
  --max-mb 4.8 `
  --output zip_build_report.json

# 4. Audit one or two upload ZIPs (size <= 5 MB, 0 encrypted PDFs, page counts, SHA-256)
uv run --with pymupdf python scripts/fastds_helper.py audit-zips `
  --zips Income_Supporting_Docs_I1_Final.zip Asset_Valuation_Report_A5_Final.zip `
  --output zip_audit.json

# 5. Cell-by-cell audit of downloaded Form 1 Preview or Filed PDF (auto-strips watermark!)
uv run --with pymupdf python scripts/fastds_helper.py audit-preview `
  --pdf Form1_FADS26_Preview.pdf `
  --expected expected_portal_rows.json `
  --output preview_audit.json
```

---

## Reference Guides

- [Statutory Rules, Valuation Formulas & CBDT FAQs Q1–93](./references/statutory_rules_and_faqs.md)
- [Live Infosys Portal Bugs, Selectors & 10x Batch Automation](./references/portal_bugs_and_automation.md)
- [Post-Filing Roadmap: Form 2, ITNS 289 (Minor Head 116), Form 3 & Form 4](./references/post_filing_roadmap.md)

---

## Common Mistakes

1. **Putting DRIP shares in Category 2(b) (`₹1L` flat fee):** Violates CBDT FAQ
   Q70 — shares acquired from untaxed dividends MUST be segregated into
   **Category 1(a) (60%)** with Rule 3(3) USD-first deduction in Category 1(b).
2. **Trying to enter 80–100+ individual share rows in Annex 1 or Annex 4:**
   Triggers Infosys Angular's `O(2^N)` freeze past Row 10. Use
   `group-portal-rows` (splitting each FY into `Cost ≥ Val` and `Val > Cost`)
   to preserve the exact statutory total while keeping rows compact, and attach
   the full lot-by-lot schedule in `01_Computation_Statement.pdf`.
3. **Deleting a row inside an unsaved Form 1 annexure:** Leaves an orphaned
   blank entry in Angular's hidden `formArray`, causing `Save` to silently fail.
   If triggered, recover via `Cancel → Yes (Save Draft) → Resume → Save`.
4. **Uploading password-protected Form 16 / AIS FAI PDFs or skipping the
   `Close & Resume → Preview` attachment check:** Password-locked proofs can be
   unreadable by the AO, and repeated draft saves can trigger portal attachment
   slot quirks. Always unlock proofs cleanly, use distinct `_Final_<date>.zip`
   filenames, and verify every attachment name in the **resumed** Preview PDF
   before clicking `Proceed to e-Verify`.
5. **Paying `ITNS 289` before Form 2 is issued, or filing Form 3 twice:** Wait
   for Form 2 first, pay under **Minor Head `116`** (`Tax` vs `Fee` split
   matching Form 2), and submit **Form 3** once cleanly.
