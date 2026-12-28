# Schedule FA Rules — Calendar Year, Multi-Broker & Valuation Reference

## 1. Mandatory Reporting Period: Calendar Year (`01 Jan – 31 Dec`)
- Per **CBDT Notifications No. 21/2022 and 23/2022** and the explicit wording on
  ITR-2 / ITR-3 Schedule FA headers:
  > *"at any time during the **calendar year ending as on 31st December, YYYY**"*
- **For AY `YYYY-(YY+1)`:**
  - **Schedule FA period:** `01 Jan (YYYY-1)` to `31 Dec (YYYY-1)` (Calendar Year).
  - **Schedule CG / OS / S period:** `01 Apr (YYYY-1)` to `31 Mar YYYY` (Financial Year).
- **Common CA Myth to Reject:** Schedule FA is **NOT** optionally fillable on a
  Financial Year basis. Including `Jan–Mar` next-year lots in the current AY's
  Schedule FA violates the form instructions and causes cross-year inflation.
  Lots acquired on or after `01 Jan` of the filing calendar year belong in the
  **next Assessment Year's** Schedule FA.

---

## 2. Which Table Holds What?

| Asset / Account Type | Schedule FA Table | What to Include |
| :--- | :--- | :--- |
| Standalone Foreign Bank Account (Savings / Checking) | **Table A1** (Depository Account) | Only standalone foreign bank accounts. **DO NOT** put US brokerage sweep cash here (avoids double-reporting with Table A2). |
| Foreign Brokerage / Demat Account (e.g., Morgan Stanley / E*TRADE, Alpaca / INDmoney, DriveWealth, IBKR, Vested) | **Table A2** (Custodial Account) | **1 row per foreign custodial account.** Peak Balance = highest single-day total account value in CY (shares + cash). Closing Balance = `31 Dec` **Shares + Uninvested Cash/BDP** in INR. Gross Paid/Credited = total gross sale proceeds (`S`) or dividends/interest credited during CY. |
| Individual Foreign Equity Lots (RSU, ESPP, DRIP, Manual US Stock Buys) | **Table A3** (Foreign Equity & Debt Interest) | **1 row per acquisition lot** held at ANY time during the CY (including lots bought & sold within the CY, which show `Closing = 0` and `TotGrossProceeds > 0`). Cash is NOT included in Table A3. |

---

## 3. Exact Reconciliation Check (`Table A2` vs `Table A3`)
- **Closing Balance Tie-Out:**
  `Table A2 Closing Balance (INR)` = `Sum(Table A3 Closing Balance for that broker)` + `31 Dec Cash/BDP Balance (USD) × 31 Dec FX Rate`
- **CSV Rounding Tolerance:**
  ITD Portal requires whole integers (no paise) per Table A3 row. Summing 50–100
  rounded rows vs summing exact Excel decimals typically differs by `₹5–₹30` —
  this is completely normal.
- **Peak Balance Difference (`Table A2` vs Sum of `Table A3` Peaks):**
  - `Table A2 Peak` = highest **single-day portfolio value** across the entire CY.
  - `Sum(Table A3 Peaks)` can legitimately be **higher** than `Table A2 Peak` if
    a lot was sold earlier in the year and new lots vested later (those two lots
    were never held on the same day, yet each lot has its own individual peak in
    Table A3). Never copy `SUM(Table A3 Peaks)` blindly into Table A2!

---

## 4. FX Conversion & Valuation Conventions
- **Prescribed Rate (Rule 115 / Schedule FA Instructions):** **SBI Telegraphic
  Transfer Buying Rate (TTBR)** on the relevant date (acquisition date, peak
  date, `31 Dec` closing date, sale/dividend date; for Income u/r 115: SBI TTBR
  on the *last day of the month immediately preceding the month* in which income
  accrued/arose).
- **RBI / FBIL Reference Rate Note:** FBIL/RBI rates are typically `~0.5%`
  higher than SBI TTBR. If an existing company/CA workbook uses RBI/FBIL rates
  consistently across Schedule FA, it is conservatively higher (zero
  under-reporting risk), **but** never mislabel RBI rates as "SBI TTBR" in
  working notes — document the exact FX source transparently.
- **Cost of Acquisition (`Initial Value`):**
  - **RSU:** Net shares released × Vest/Release FMV (already taxed as perquisite
    u/s `17(2)` in Form 16 / Form 12BA).
  - **ESPP:** Purchased qty × Purchase Date FMV (discount taxed as perquisite
    u/s `17(2)`; keeps Schedule FA Initial Value aligned with Schedule CG Cost).
  - **DRIP (Dividend Reinvestment):** Fractional shares acquired × reinvestment
    price per share (from broker `Other Holdings` / monthly statements — **NOT**
    dividend-adjusted historical charts like MacroTrends!).
  - **Manual US Stock Buys (e.g., INDmoney / Alpaca):** Actual purchase price ×
    qty × acquisition-date SBI TTBR (per broker's official consolidated tax
    report).
- **Multi-Year Partial Sale Trap:** If a lot bought in a prior year had a
  partial sale *before* `01 Jan` of the reporting CY, report **only the
  remaining shares held during the CY** (initial cost, peak, and closing on
  remaining qty; `TotGrossProceeds = 0` for prior-year sales!).
- **RSU "Sell-to-Cover" (`STC`) Rule (CRITICAL — Learned in AY 2026-27!):**
  - When a broker's release confirmation states `Tax Payment Method: Sell-to-cover`
    (as opposed to employer-level *Net Share Settlement*), the gross RSU shares
    vest into the taxpayer's US brokerage account and the broker immediately
    sells the tax-withholding shares on the market to remit TDS cash.
  - **Table A3:** Include **every CY Sell-to-Cover lot** from the broker's
    `Gains & Losses` / `Release Confirmation` records with `Closing Balance = 0`,
    `Initial Value = Vest FMV × Qty × Acq FX`, `Gross Proceeds = Net Sale Proceeds × Sale FX`,
    and `Peak Value = MAX(Initial Value, Gross Proceeds)`.
  - **Table A2:** Include the CY Sell-to-Cover gross proceeds inside
    `GrossAmtPaidCredited` (alongside manual sales) so Table A2 matches
    `SUM(Table A3 Gross Proceeds)` and broker/FATCA gross activity.
  - **Schedule CG:** Technically each STC execution is an STCG/STCL event
    (`Proceeds − Vest FMV`). If FY STC produces a **net gain**, ALWAYS offer it
    in Schedule CG. If it produces a negligible **net loss** (e.g., `-₹1,500`
    on a zero-demand return), weigh claiming the tiny refund vs keeping clean
    zero-demand/zero-refund CPC processing (confirm with CA).
- **FX Source Verification Trap:** Never assume a spreadsheet tab named
  `ttbr_historical` contains SBI TT Buying Rates — inspect timestamps (`13:30`
  indicates **FBIL/RBI Reference Rates**, not SBI TTBR!). Always pull true
  **SBI TT Buying Rates** for Rule 115 / Schedule FA compliance and label the
  source accurately.

---

## 5. Multi-Broker Completeness Checklist
Before closing Schedule FA, verify **every single platform**:
- [ ] Employer equity portal (E*TRADE / Morgan Stanley / Fidelity / Schwab):
  RSU + ESPP + **CY RSU Sell-to-Cover lots** + **DRIP fractional shares** + `31 Dec` cash balance
- [ ] Retail US investing apps (INDmoney / Alpaca / DriveWealth / Vested / IBKR):
  Even a `₹0` closing account opened or traded during the CY MUST appear in
  Table A2 + its bought/sold lots in Table A3!
- [ ] Foreign bank accounts / RSUs from former employers / crypto on **foreign**
  exchanges (note: FIU-IND registered domestic INR crypto exchanges like Delta
  Exchange India are domestic Indian platforms, NOT Schedule FA foreign assets).
- [ ] Check whether any US dividend or interest was received during the FY:
  - If `$0` dividend & `$0` US tax withheld -> `Schedule FSI`, `Schedule TR`, and
    `Form 67` are NOT needed.
  - If US dividend received with `25%` US withholding (`Form 1042-S`) -> report
    gross dividend in `Schedule OS`, claim DTAA relief in `Schedule FSI` +
    `Schedule TR`, and file **`Form 67`** BEFORE submitting the ITR!
