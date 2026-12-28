# Live ITD Portal Quirks & Annual Re-Verification Checklist

> **Gate 0 Rule:** Every quirk below was verified live on `eportal.incometax.gov.in`
> during AY 2026-27 filing. Because ITD updates its Angular frontend and JSON
> schemas every year, **ALWAYS re-verify each item on the live portal** for any
> new Assessment Year before assuming it still behaves identically.

---

## 1. Schedule FA — Table A3 CSV Upload Parser Quirk (CRITICAL!)
During AY 2026-27 online filing, the portal's `Download CSV Template` and
`uploadCsvFile()` JS handler exhibited an unusual parser quirk:
- **Header Line (Line 1):** Must match the portal's exact freshly downloaded
  `Download CSV Template` header string verbatim (including quotes/casing).
- **Data Lines (Lines 2..N):** The portal's client-side JS used naive
  `line.split(",")` without a full RFC-4180 CSV parser:
  - **DO NOT wrap data cells in double quotes (`"..."`)** — naive split leaves
    literal `"` inside values and skips all rows (`common.errors.csv_row_skip`).
  - **NO commas inside any field** (strip commas from `Address of entity` and
    `Name of entity`!).
  - **EXACT column count (`12` columns, NO trailing comma on data lines)** —
    even if the portal's own downloaded template header ends with a trailing
    comma!
  - **Country Code:** ITD internal numeric code (`2` for USA, NOT `USA` or
    `840`), `Country/Region name` = `UNITED STATES OF AMERICA`.
  - **Date Format:** ISO zero-padded `YYYY-MM-DD` (e.g., `2019-02-19`).
  - **Amounts:** Pure whole integers (no decimals, no commas, no currency signs).
- **Annual Re-Check Protocol:**
  1. Download fresh `Download CSV Template` on the live portal.
  2. Run `scripts/itr_helper.py check-template --template <file>`.
  3. After uploading CSV, ALWAYS open **Row 1** and a **Sold Row** in **Edit
     mode** on the portal UI to verify that both the Country dropdown and the
     Date picker bound cleanly (not blank or `Invalid Date`)!
  4. Verify the portal UI shows exact expected row count and `0` skipped rows.

---

## 2. Draft JSON Upload vs Online Mode (`Digest` Checksum Trap)
- Programmatically edited ITR JSONs with a blank `"Digest": ""` **cannot** be
  directly uploaded to the portal's *"Upload Final JSON"* screen (checksum
  validation fails).
- **Two Clean Paths:**
  1. **Online Mode (Recommended when Pre-fill works cleanly):** Start Online
     ITR, confirm pre-filled Salary/OS/VI-A/TDS/Challans, enter Schedule CG
     (and P&L/BP for ITR-3), upload verified Table A3 CSV, validate live, and
     let the portal generate its own signed JSON & Digest.
  2. **ITD Official Offline Utility:** Import Pre-filled or Draft JSON into the
     official current-AY ITD Offline Utility -> validate inside utility ->
     export signed JSON (with fresh `Digest` and `Verification.Date`) -> upload.

---

## 3. Schedule Selection & Field Gotchas (ITR-2 / ITR-3 Online)
1. **`Tax deferred on ESOP` (`Schedule ESOP`) Trap:**
   - The portal often pre-checks `Tax deferred on ESOP` by default even for
     non-startup employees. Inside, it forces mandatory fields (`Startup PAN`,
     `DPIIT Registration Number`) with no Yes/No bypass!
   - **Fix:** For normal listed MNC employers (not Sec `80-IAC` eligible
     startups), go to **Add More Schedules -> Tax tab -> UNCHECK `Tax deferred
     on ESOP`**.
2. **`Part A - General` Mandatory Contact Fields:**
   - Online pre-fill occasionally leaves `Town/City/District` or `Is secondary
     address same as primary address?` blank. Check Contact Edit before
     confirming Part A.
3. **`Schedule S` (Salary) Pre-fill Cleanup:**
   - Verify employer `Nature of Employment` (e.g., `Others` for private MNC —
     sometimes pre-filled blank).
   - Check Employer PIN code (TRACES Form 16 master sometimes carries legacy
     PINs; update to current official address/PIN if needed).
   - Change pre-filled `17(2)` perquisite dropdown from generic *"Other benefits
     or amenities"* to code `17` (*"Stock options (non-qualified options) other
     than ESOP..."*).
   - Delete any empty zero-amount `17(3)` (`NA`) pre-filled row that blocks
     saving.
3b. **`Schedule VI-A` (`80CCD(2)`) Pre-fill Recalculation Trap:**
   - On Online Revised ITR-2 (`139(5)`), pre-fill can display Employer NPS
     `80CCD(2)` in the input box while leaving `TotalChapVIADeductions = ₹0`
     until `Schedule S` (`NatureOfEmployment`) is saved AND you explicitly open
     `Schedule VI-A`, re-save `80CCD(2)`, and confirm `Part B-TI` reflects the
     deduction!
3c. **Pre-Submit Verification Gate (ALWAYS Run Before `Proceed To Verification`):**
   - Check `Pending Actions → e-Proceedings` (`0` notices) and `View Filed Returns`.
   - On `Upload Level Validation` (`0 errors`), click **`Download JSON`** and
     **`Preview → Download Form ITR`**, run `audit-fa-tieout` + `diff-itr-json`
     against your master workbook & prior return, and ONLY THEN hand off to the
     user for manual Aadhaar OTP e-Verify!
4. **`Schedule CG` (Foreign Stocks STCG / LTCG):**
   - US stocks are **non-STT** assets:
     - **STCG** goes under **`SaleOnOtherAssets`** (*From sale of assets other
       than A1/A2/A3/A4* — taxed at applicable slab rates, NOT `111A`!).
     - **LTCG** (verify current-AY holding period threshold for foreign listed
       shares in Gate 0 — e.g., `> 24 months` post-Finance Act 2024, taxed u/s
       `112` without indexation) goes under appropriate non-112A LTCG row.
   - **ALWAYS fill Section F (Accrual/Receipt Quarterly Breakup)** so `234C`
     interest calculates accurately (sum of quarters MUST equal total gain!).
5. **Marginal Relief Band (`Total Income > ₹50 Lakh`):**
   - Just above `₹50,00,000`, Marginal Relief caps surcharge so incremental
     income faces ~`100% + 4% cess` effective tax until full `10%` surcharge
     catches up. Even a small `₹1,000` added gain (e.g., forgotten secondary
     broker STCG) can add `~₹1,200–₹1,500` tax + `234B/234C` interest — always
     re-check `Part B-TTI` after every income edit!
6. **Challan Linking (`Schedule IT`):**
   - After user pays Self-Assessment Tax via `e-Pay Tax` (Minor Head `300`),
     verify BSR Code, Date of Deposit, Challan Serial Number *(note: ITD JSON
     schema stores `SrlNoOfChaln` as integer, stripping leading zeroes like
     `03215` -> `3215` — completely normal)*, and Amount so `Balance Payable = ₹0`.
7. **Session Timeout (~15 Minutes):**
   - ITD Portal logs out after ~15 minutes of inactivity. Save/Confirm each
     schedule immediately after editing; saved Online drafts persist safely
     across re-login under **Resume Filing**.

---

## 4. Encrypted / Signed PDF Crash Prevention (`HTTP 400 INVALID_MEDIA`)
- Indian Form 16 PDFs, AIS/FAI PDFs, and `143(1)` Intimation Orders are often
  password-protected (`/Encrypt`) or digitally signed (`/Sig` with incremental
  updates).
- **NEVER** pass them to raw visual/binary file readers.
- Always run `scripts/itr_helper.py check-pdf-safe` first and extract text via
  `uv run --with pypdf` (calling `reader.decrypt(password)` BEFORE accessing
  `len(reader.pages)`).
