# FAST-DS 2026 — Statutory Rules, Valuation Formulas & CBDT FAQs (Q1–Q93)

> **Statutory Basis:** Chapter IV of the Finance Act, 2026 (`Sections 130–145`),
> **Notification No. 114/2026** (FAST-DS Rules, 2026), CBDT FAQs Q1–Q50, and
> **Supplementary FAQs Q51–Q93 (`20-Nov-2026`)**.
> **Scheme Window:** `16-Aug-2026` to **`31-Dec-2026`** | **Valuation Date:** **`31-Mar-2026`**.

---

## 1. Categories, Statutory Caps & Payable Rates (Section 133 Table)

| Category | Form 1 Part B / Annexure | Scope | Statutory Ceiling | Payable Amount |
| :--- | :--- | :--- | :---: | :--- |
| **Cat 1(a)** | Checkbox 1 / **Annex 1** | Undisclosed foreign **assets** acquired from untaxed income (e.g., DRIP shares from unreported dividends, untaxed brokerage buys) | Combined `1(a) + 1(b)` **≤ ₹1,00,00,000** (`₹1 Crore`) | **30% Tax + 30% Additional Amount = 60%** of `4(iii)` *(no FTC / DTAA relief — FAQ Q87)* |
| **Cat 1(b)** | Checkbox 2 / **Annex 2 (`I1`)** | Undisclosed foreign **income** (dividends, interest, net positive capital gains not offered to tax) | Combined `1(a) + 1(b)` **≤ ₹1,00,00,000** | Included in **60%** above |
| **Cat 2(a)** | Checkbox 3 / **Annex 3** | Foreign assets acquired while **NR / RNOR**, not declared in Schedule FA after becoming ROR | Combined `2(a) + 2(b)` **≤ ₹5,00,00,000** (`₹5 Crore`) | **Flat ₹1,00,000** *(one-time fee covering all assets & all years!)* |
| **Cat 2(b)** | Checkbox 4 / **Annex 4** | Foreign assets acquired from **tax-paid income** (e.g., RSU/ESPP taxed as perquisite in Form 16/12BA, LRS-remitted post-tax funds) omitted from Schedule FA | Combined `2(a) + 2(b)` **≤ ₹5,00,00,000** | Included in same **Flat ₹1,00,000** fee above |

- **Combined Declaration (FAQ Q71):** Both Category 1 and Category 2 are filed
  together in **one single consolidated Form 1**.
- **Exclusion of Already-Reported Years (FAQ Q51–Q52):** Income already offered
  to tax and assets already reported in Schedule FA (including the current
  `AY 2026-27` / `CY 2025` return if revised before filing Form 1) are
  **excluded** from FAST-DS.

---

## 2. Rule 3 Asset Valuation & Exchange Rate Rules

### 2.1 Quoted Foreign Shares & Securities — Held on `31-Mar-2026` (`Rule 3(1)(c)`)
- **Formula:** `MAX(Cost of Acquisition, Fair Market Value on 31-Mar-2026)`
- **FMV on `31-Mar-2026`:** **Average of the lowest and highest traded prices**
  on the recognized foreign stock exchange (e.g., NASDAQ/NYSE) on `31-Mar-2026`
  *(NOT simply the closing price!)*.
- **Cost of Acquisition (`Sec. 49(2AA)`):**
  - **RSU:** Vest/Release date FMV taxed as salary perquisite (`Form 12BA`).
  - **ESPP:** `100%` of Purchase Date FMV (`85%` paid from post-tax salary +
    `15%` discount taxed as perquisite in `Form 12BA`).
  - **DRIP:** Exact dollar reinvestment cost from broker lot records/statements.
- **Fractional Shares (FAQ Q73):** Allowed directly in `Annex A5(a)` — value the
  exact fractional quantity (note: portal UI rounds displayed Qty to 2 decimals,
  so compute exact 3-decimal value in INR and note exact 3-decimal qty inside
  the security description!).

### 2.2 Assets Transferred / Sold Prior to `31-Mar-2026` (`Rule 3(2)`)
- **Formula:** `MAX(Cost of Acquisition, Net Sale Consideration)`
- **Valuation Date on Form 1:** Actual **Date of Sale / Transfer** (not `31-Mar-2026`).
- Covers both manual market sales AND automatic RSU **Sell-to-Cover** lots in
  omitted prior Financial Years (where the underlying tax-paid shares were held
  and sold in the foreign brokerage account without Schedule FA disclosure).

### 2.3 Foreign Currency Conversion (`Rule 3(4)` & CBDT FAQ Q55)
- **Valuation Date Asset Conversion (`Rule 3(4)`):** Convert permitted currency
  (USD, GBP, EUR, JPY) into INR using the **RBI Reference Rate on the valuation
  date (`31-Mar-2026`)**.
- **FAQ Q55 Clarification:** Because RBI/FBIL did not publish a reference rate on
  `31-Mar-2026`, the immediately preceding published RBI Reference Rate dated
  `30-Mar-2026` — **`₹94.6543 per USD`** — applies uniformly.
- Applying `₹94.6543` to both Cost and FMV/Proceeds is the conservative, literal
  reading of Rule 3(4) and guarantees zero under-valuation challenge.

### 2.4 Income & Capital Gains Conversion (`s.131(1)(k)` & IT Rule 115)
- Undisclosed foreign **income** (dividends, interest, capital gains in Category
  1(b)) is converted using the **SBI Telegraphic Transfer Buying Rate (TTBR)** on
  the **last day of the month immediately preceding the month** in which the
  income accrued/arose (nearest prior working day if holiday/weekend).
- **Important FX Hygiene:** Verify your rate table is actually **SBI TT Buying
  Rate** and NOT `13:30` FBIL/RBI reference rates (only use FBIL/RBI as a
  documented proxy if historical SBI archives do not cover an older year like
  2019).

---

## 3. Rule 3(3) Double-Taxation Avoidance for DRIP Shares (FAQ Q70 & Q72)

When undisclosed foreign dividends were automatically reinvested into DRIP
shares:
1. **Strict Segregation (FAQ Q70):** Because DRIP shares were funded from
   untaxed foreign dividends, they **CANNOT** go into Category 2(b) (`₹1L` flat
   fee). They MUST be declared in **Category 1(a) (`Annex 1 — A5(a)`)**.
2. **USD-First Deduction (Rule 3(3) Illustration 2 & FAQ Q72):**
   - To avoid taxing the same dividend twice (once as income and again as asset),
     deduct the **exact USD reinvested into DRIP (`$R`)** from **Gross Dividends
     (`$G`)** *in USD first*:
     `Uninvested Residual Income (Cat 1(b)) = $G − $R`
   - Typically `$G − $R` equals the **25% US withholding tax** deducted at source
     (Form `1042-S`) plus any non-DRIP cash dividends and sweep/BDP interest.
   - Convert each event's uninvested USD residual using Rule 115 SBI TTBR and
     declare year-wise in **Annex 2 (`I1`)**.
   - **Result:** `100%` of Gross Dividends reported on US Form `1042-S` and AIS
     `FAI.pdf` are covered across Cat 1(a) + Cat 1(b), leaving zero gap in
     **Form 4** immunity!

---

## 4. Key Eligibility & Practical Rules (CBDT FAQs Q50–Q93)

- **Section 140 Exclusions (FAQ Q50, Q64–65):** Barred if a **completed** BMA
  assessment or penalty order exists for that asset/AY (even if under appeal), or
  if PMLA proceedings have been initiated. Pending proceedings/notices do not
  bar filing (FAQ Q49/Q64), but always verify `e-Proceedings = 0` first.
- **BMA ₹20 Lakh Threshold Test (FAQ Q67):** Non-immovable foreign assets whose
  aggregate value did NOT exceed `₹20 lakh` at any time during a year are exempt
  from the `₹10 lakh` s.42/43 BMA penalty. Run a CY-by-CY `31-Dec` & Peak INR
  check across all missed years before deciding whether Category 2 (`₹1L` fee)
  is needed.
- **Capital Gains Losses (`Sec. 70`):** Same-FY short-term capital losses can
  offset same-FY gains. Net loss Financial Years are taken as **`Nil`** (no
  carry-forward and no set-off against foreign dividends inside FAST-DS).
- **Multi-Year Assets & FY Grouping (FAQ Q93):** An asset held across multiple
  years is reported **once** (in its earliest acquisition year) at `31-Mar-2026`
  FMV — never repeated for each missed year. When consolidating many lots per FY
  for portal entry, split each FY into **`Cost ≥ Val`** and **`Val > Cost`**
  groups so `SUM(MAX(Cost, Val))` equals the **exact lot-by-lot statutory sum**
  to the rupee, and attach the complete lot-by-lot schedule in
  `01_Computation_Statement.pdf`.
- **Refiling Before Form 2 (FAQ Q84–Q86):** A revised Form 1 can be filed ONLY
  *before* Form 2 is issued (latest filing supersedes). **Once Form 2 is issued,
  ZERO edits or refiling are allowed.**
