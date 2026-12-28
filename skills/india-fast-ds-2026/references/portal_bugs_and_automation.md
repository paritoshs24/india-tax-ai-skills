# Live Infosys `Form 1 of FADS 2026` Portal Bugs, Selectors & 10x Automation Playbook

> **Field-Tested on `eportal.incometax.gov.in` (Dec 2026).**
> Every quirk below was encountered live on Infosys's Angular Material frontend
> for `Form 1 of FADS 2026`. Follow these exact mitigations to save hours and
> prevent silent save failures or corrupted attachments.

---

## 1. The 4 Critical Infosys Portal Bugs & Proven Fixes

### Bug #1 — Exponential `O(2^N)` Angular Freeze Past Row 10 (`A5(a)` Quoted Shares)
- **Symptom:** Adding Rows 1–9 is fast, Row 10 slows noticeably, and Row 11+
  freezes Chrome for 2–4+ minutes per click because Angular keeps every prior
  row's edit form alive in DOM (`[hidden]="o < data.length - 1"`) with cascading
  `formGroup.valueChanges` subscriptions.
- **Proven Fix:**
  1. Run `scripts/fastds_helper.py group-portal-rows` to consolidate lots into
     exact **FY × (`Cost ≥ Val` vs `Val > Cost`)** groups (typically `6–18` rows
     total with **`₹0` tax/valuation diff** vs lot-by-lot, while full individual
     lots go into `01_Computation_Statement.pdf`).
  2. Fill in **batches of 4–5 rows**, then click **`Save`** (or `Cancel → Yes`
     Save Draft) to reset Angular's in-memory edit form array before the next
     batch!

### Bug #2 — Ghost Deleted Row Silent `Save` Failure (`Invalid annex*QtedResStatus`)
- **Symptom:** If you delete a row inside an unsaved annexure, Infosys's
  `updatedDataMultiFromChild*` handler splices the visible table array WITHOUT
  calling `formArray.removeAt()`. Clicking **`Save`** then silently does nothing
  (Angular logs an invalid blank `ResStatus` validation error into a suppressed
  console handler).
- **Proven Fix:**
  1. **NEVER delete a row inside an unsaved annexure!**
  2. If **`Save`** ever silently fails to exit back to the Form 1 hub:
     - Click **`Cancel`** → choose **`"Yes"` (Save Draft)** in the confirmation
       popup → wait for the Form 1 hub → click back into the annexure (rebuilds
       a clean `formArray` from backend JSON) → click **`Save`**! It immediately
       turns green **`Completed`**.

### Bug #3 — Stuck Scroll Lock (`cdk-global-scrollblock`)
- **Symptom:** After opening/closing Angular Material dropdowns or datepickers,
  the page stops scrolling (`scrollY` frozen at `0`).
- **Proven Fix (1-Line JS):**
  ```js
  () => {
    document.documentElement.classList.remove('cdk-global-scrollblock');
    document.documentElement.style.overflow = '';
    document.body.style.overflow = '';
    return { ok: true };
  }
  ```

### Bug #4 — Attachment Persistence / Overwrite & 45-Slot History Quirk
- **Symptom:** Removing and re-uploading attachments across repeated draft saves
  retains prior filenames in the backend attachment history list (and repeated
  edits can silently lose or swap bindings in Preview if not verified).
- **Proven Fix:**
  1. Start a **brand-new Form 1 draft** if an old draft had messy edits.
  2. **Attach ALL ZIPs LAST, in one sitting**, after all numeric rows are saved.
  3. If you ever rebuild a ZIP, **always rename it with a fresh suffix** (e.g.,
     `Asset_Valuation_Report_A5_Final_v2.zip` instead of reusing the old name)
     so you can prove 100% visually & programmatically that the new version bound!
  4. **MANDATORY Pre-Submit Verification:** Navigate **Back to Drafts** → click
     **`Resume`** → open **`Preview`** → click **`Download`** → run
     `scripts/fastds_helper.py audit-preview` to verify EVERY `_Final_<date>.zip`
     filename appears in the exact right section of the freshly resumed Preview
     PDF before handing off for `Proceed to e-Verify`!
  *(Note: Seeing older replaced filenames in the backend ARN attachment history
  table alongside your active `_Final_<date>.zip` files is harmless as long as
  the official 33-page Filed Form 1 PDF links ONLY your `_Final_<date>.zip`
  files!)*

---

## 2. Exact Live Portal Field IDs (`Form 1 of FADS 2026`)

- **Part B Checkboxes:**
  - `#assetOrIncomeCheckbx1PartB` — Category 1(a) Undisclosed foreign assets
  - `#assetOrIncomeCheckbx2PartB` — Category 1(b) Undisclosed foreign income
  - `#assetOrIncomeCheckbx3PartB` — Category 2(a) Acquired while NR/RNOR
  - `#assetOrIncomeCheckbx4PartB` — Category 2(b) Tax-paid assets omitted in Sch FA
- **Annex 2 (`I1` — Any Income):**
  - Previous Year, Residential Status (`Resident` -> `"R"`), `#annex2IncomeType`
    (**AVOID `&`, `<`, `>` characters** — use `"and"` instead!), Country
    (`United States Of America`), Whole-INR Amount.
- **Annex 1 & Annex 4 (`A5(a)` — Quoted Shares; replace `X` with `1` or `4`):**
  - `#annexXQtedIssuerName` — e.g. `ACME Corporation`
  - `#annexXQtedShareNum` — Qty (supports up to 2 decimals; exact 3-dec qty can
    be noted inside `ShareType`)
  - `#annexXQtedShareType` — e.g. `Equity Shares-Common Stock (4 lots, var dt)`
  - `#annexXQtedShareEstimt` — Securities Market (e.g. `NASDAQ`, `NYSE`)
  - `#annexXQtedCountry` — `<mat-select>` (`United States Of America`)
  - `#annexXQtedHeldName` — Holder name (e.g. `JOHN DOE`)
  - `#annexXQtedAquisCost` — Cost of Acquisition (whole INR)
  - `#annexXQtedAquisDate` — Acquisition Date (calendar picker; typing blocked!)
  - `#annexXQtedRelPrevYr` — `<mat-select>` Previous Year (e.g. `2022-23`)
  - `#annexXQtedResStatus` — `<mat-select>` (`Resident` -> binds internal `"R"`,
    validates `pattern("(R|NR|RNOR)")` — NEVER assign raw text!)
  - `#annexXQtedDeterVal` — Determined Value (whole INR)
  - `#annexXQtedValueDate` — Valuation Date (`31-Mar-2026` for held; sale date
    for sold)

---

## 3. 10x Speed Browser Automation Rules

1. **Use a Fast Browser Model (`flash`) & Small Payloads:** Keep every
   `evaluate_script` return value **`< 1 KB`** (oversized JSON returns crash
   Chrome DevTools MCP!).
2. **NEVER make 15 separate MCP calls per row!** Run **ONE single `async () => {}`
   `evaluate_script`** per row (or 3–5 row batch) that opens `Add Details`, waits
   for Angular reset (`sleep(500)`), selects dropdowns via real `<mat-option>`
   clicks, picks dates via `<mat-calendar>` `aria-label` clicks, fills all 7
   text/number fields, verifies non-empty values, and clicks **`Add`**!

```js
// Reusable Single-Row / Small-Batch Async Helper Template (Annex X = 1 or 4)
async () => {
  const X = '4'; // '1' for Annex 1, '4' for Annex 4
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const waitFor = async (fn, ms = 12000) => {
    const t0 = Date.now();
    while (Date.now() - t0 < ms) { const v = fn(); if (v) return v; await sleep(50); }
    return null;
  };
  const byId = id => Array.from(document.querySelectorAll('#' + id)).find(e => e.offsetParent !== null);
  const setVal = (id, val) => {
    const el = byId(id);
    el.focus();
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(el, val);
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
    el.dispatchEvent(new Event('blur', { bubbles: true }));
  };
  const pickSel = async (id, label) => {
    const sel = await waitFor(() => byId(id));
    sel.scrollIntoView({ block: 'center' });
    sel.click();
    const opt = await waitFor(() =>
      Array.from(document.querySelectorAll('.cdk-overlay-container mat-option'))
        .find(o => o.textContent.trim() === label));
    opt.scrollIntoView({ block: 'center' });
    opt.click();
    await waitFor(() => document.querySelectorAll('.cdk-overlay-container mat-option').length === 0, 5000);
    await sleep(80);
  };
  const pickDate = async (id, yr, my, full) => {
    const btn = await waitFor(() => byId(id)?.closest('mat-form-field')?.querySelector('button[aria-label="Open calendar"]'));
    btn.scrollIntoView({ block: 'center' });
    btn.click();
    await waitFor(() => document.querySelector('.cdk-overlay-container mat-calendar'));
    let dayBtn = document.querySelector(`.cdk-overlay-container button[aria-label="${full}"]`);
    if (!dayBtn) {
      (await waitFor(() => document.querySelector('.cdk-overlay-container button[aria-label="Choose month and year"]'))).click();
      let yrBtn = await waitFor(() => document.querySelector(`.cdk-overlay-container button[aria-label="${yr}"]`), 3000);
      if (!yrBtn) {
        document.querySelector('.cdk-overlay-container button[aria-label="Previous 24 years"]')?.click();
        yrBtn = await waitFor(() => document.querySelector(`.cdk-overlay-container button[aria-label="${yr}"]`), 3000);
      }
      yrBtn.click();
      (await waitFor(() => document.querySelector(`.cdk-overlay-container button[aria-label="${my}"]`))).click();
      dayBtn = await waitFor(() => document.querySelector(`.cdk-overlay-container button[aria-label="${full}"]`));
    }
    dayBtn.click();
    await waitFor(() => !document.querySelector('.cdk-overlay-container mat-calendar'), 5000);
    await sleep(80);
  };
  // Fill dropdowns & calendars FIRST, then set text/number inputs AFTER sleep(500)
  // so Angular form resets never blank out text fields on Row 14+!
  return { templateReady: true, annex: X };
}
```

3. **Portal Session Timer (~15 Minutes):** Save after every 4–5 rows so zero
   work is ever lost on session expiry.
4. **HARD STOP Rule:** NEVER click `Proceed to e-Verify`, enter passwords, or
   enter Aadhaar OTP — park cleanly on the `Preview` screen with `Proceed to
   e-Verify` centered in view!
