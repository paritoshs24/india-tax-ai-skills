# ITR-2 vs ITR-3 Decision Guide (Salary + Foreign Assets + Intraday / F&O)

> **Annual Pre-Check Reminder (Gate 0):** Always verify current Assessment Year
> Finance Act updates to Section `44AB` audit limits, STT rates, loss carry-forward
> rules, and New Tax Regime (`115BAC`) restrictions before filing `ITR-3`.

---

## 1. Which Form Applies?

| Income Sources Present During the Financial Year (`01 Apr – 31 Mar`) | Required ITR Form |
| :--- | :--- |
| Salary + House Property + Indian/US Capital Gains (Delivery Equity, US RSU/ESPP/Stocks, MFs) + Other Sources (Interest/Dividends) + Foreign Assets (`Schedule FA`) — **NO Intraday, NO F&O, NO Business** | **`ITR-2`** |
| **ANY** of the above **PLUS** **Intraday Equity Trading** (same-day buy & sell of Indian shares) **OR** **Futures & Options (F&O / Derivatives)** (Index/Stock Futures & Options, Currency/Commodity Derivatives) | **`ITR-3`** *(Mandatory — `ITR-2` is defective/invalid if business trading exists)* |

---

## 2. Tax Classification of Trading Income

| Trading Activity | Tax Head | Business Type | Loss Set-Off Rule | Loss Carry-Forward |
| :--- | :--- | :--- | :--- | :--- |
| **Intraday Equity** (delivery not taken) | PGBP (`Schedule BP`) | **Speculative Business** (Sec 43(5)) | Only against **Speculative Business profit** | **4 AYs** *(must file Original Return on or before `139(1)` due date!)* |
| **Futures & Options (F&O)** on recognized exchange | PGBP (`Schedule BP`) | **Non-Speculative Business** (Sec 43(5)(d)) | Against **any head EXCEPT Salary** (e.g., against STCG/LTCG/OS/HP/Speculative profit) | **8 AYs** *(must file Original Return on or before `139(1)` due date!)* |
| **Delivery Equity / US Stocks / MFs** | Capital Gains (`Schedule CG`) | Capital Asset | STCL vs STCG/LTCG; LTCL vs LTCG only | **8 AYs** *(must file on or before `139(1)` due date!)* |

> **Important Salary Trap:** Neither Intraday losses nor F&O losses can be set off
> against **Salary income** in the same year. However, reporting them on time
> (by `139(1)` due date) preserves carry-forward in `Schedule CFL` to offset
> future trading/capital gains!

---

## 3. F&O & Intraday Turnover Calculation (ICAI Guidance Note — For Audit Check Only)

Turnover is **NOT** total contract value and **NOT** taxable profit. It is used
strictly to check **Section `44AB` Tax Audit** applicability:

1. **Intraday Equity Turnover:** Sum of **absolute values** of scrip-wise or
   trade-wise profits and losses (`|Profit| + |Loss|`).
2. **Futures Turnover:** Sum of **absolute values** of favorable (profit) and
   unfavorable (loss) differences (`|Profit| + |Loss|`).
3. **Options Turnover:** Sum of **absolute values** of favorable and unfavorable
   differences (`|Profit| + |Loss|`). *(Post-2022 ICAI Guidance Note removed
   adding premium received on option sales unless separate reverse-trade/delivery
   rules apply — verify latest ICAI Guidance Note in Gate 0.)*

### Section `44AB` Tax Audit Gate (Verify Thresholds Each AY in Gate 0!)
- **Digital Transactions (`≥ 95%` digital receipts & payments — always true for
  online stock brokers):** Tax Audit threshold is **`₹10 Crore`** turnover.
- **Section `44AD` Presumptive Caution:** If turnover is `≤ ₹2 Cr` (or `≤ ₹3 Cr`
  digital) and you report **actual F&O/Intraday loss** or profit `< 6%` of
  turnover:
  - Audit u/s `44AB(e)` triggers **ONLY IF** you previously opted into `44AD`
    presumptive taxation in any of the last 5 AYs and are now opting out while
    total income exceeds basic exemption limit.
  - If you have **never** opted for `44AD` (regular P&L maintenance from Year 1),
    normal `₹10 Crore` digital threshold applies *(verify latest CBDT circulars
    and CA view each AY if reporting substantial F&O losses!).*

---

## 4. Extra Schedules Required in `ITR-3` (Beyond `ITR-2`)

When switching from `ITR-2` to `ITR-3`, keep ALL `ITR-2` schedules (`Part A-Gen`,
`Schedule S`, `CG`, `OS`, `VI-A`, **`Schedule FA`**, `Tax Paid`, `Part B-TI`,
`Part B-TTI`) AND carefully fill these `ITR-3` business schedules:

1. **Nature of Business (`Part A-Gen`):**
   - Select appropriate trading/share-dealing business code (e.g., `13010` /
     `09028` — verify exact current-AY dropdown code on live portal!).
2. **`Part A-BS` (Balance Sheet — "No Account Case" if books not required u/s 44AA):**
   - If turnover `< ₹25L` and profit `< ₹2.5L` (Sec `44AA` threshold for
     individuals), fill simplified "No Account Case" (`Sundry Debtors`,
     `Sundry Creditors`, `Stock-in-trade`, `Cash/Broker Margin Balance`).
   - If above `44AA` limits, maintain clean books (`Trading Ledger + Broker
     Ledger + Bank Ledger`) and fill full Balance Sheet.
3. **`Part A-P&L` (Profit & Loss Account):**
   - **Intraday Equity** goes into the **Speculative Activity** sub-section
     (Turnover, Gross Profit/Loss, direct expenses like brokerage/STT/exchange
     charges/GST/SEBI fees, Net Speculative Profit/Loss).
   - **F&O** goes into the **Trading Account / Non-Speculative P&L**
     (Turnover, Profit/Loss, allowable trading expenses: brokerage, exchange
     txn charges, SEBI fees, stamp duty, STT — *note: STT IS an allowable
     business expense for PGBP Intraday/F&O, unlike Capital Gains!*, internet,
     advisory/data subscriptions proportionate to trading).
4. **`Schedule BP` (Computation of Income from Business or Profession):**
   - Auto-pulls Net Speculative & Non-Speculative profit/loss from `Part A-P&L`.
   - Ensure Salary, Capital Gains, and Other Sources are NOT double-counted in
     P&L.
5. **`Schedule CYLA` / `BFLA` / `CFL`:**
   - Verify Speculative vs Non-Speculative losses are properly segregated and
     carried forward if filing on or before the `139(1)` due date.
6. **New Tax Regime (`115BAC`) Restriction for Business Income (`ITR-3`) — HUGE TRAP!**
   - Under `ITR-2` (no business income), you can freely switch between New and
     Old Tax Regime every year.
   - Under **`ITR-3` (with business/F&O/Intraday income)**, if you **opt OUT**
     of the default New Tax Regime (`Form 10-IEA` before due date), you only get
     **ONE lifetime chance** to switch back to New Tax Regime (unless you cease
     having business income)!
   - Staying in the **default New Tax Regime (`115BAC`)** does NOT require
     `Form 10-IEA` and still allows Employer NPS `80CCD(2)` deduction — verify
     regime choice carefully before filing!
7. **`Schedule FA` inside `ITR-3`:**
   - Identical structure to `ITR-2` (`Table A2` Custodial Accounts + `Table A3`
     Equity/Debt Interest on **Calendar Year Jan 1–Dec 31** basis). Still run
     Gate 0 (`check-template`) on ITR-3's live Table A3 CSV template!
