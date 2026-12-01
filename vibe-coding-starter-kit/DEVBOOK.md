# DEVBOOK

The story of this app: what it does **now**, and **why** it was built that way.
Newest entry at the top. The Docs writer adds one entry per feature or fix
(`agents/docs-writer.md`).

Someone new (or you, three weeks from now) should be able to read this and understand
the app without asking you.

---

## How the app works (keep this section current)

- **What it is:** A Streamlit page that reads the store's invoice workbook and shows whether the file loaded and how many United Kingdom sales lines are kept. It does not yet pick a month, rank products or customers, or show revenue.
- **Main parts:** `app.py` shows the check screen. `data_processing.py` reads the workbook (`load_retail_workbook`) and keeps the sales lines (`clean_retail_lines`).
- **Data:** `Online Retail.xlsx`, sheet `Online Retail`, next to `app.py`. Columns: `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`. A line is kept when `Country` is `United Kingdom`, the description is not blank after trimming, and `UnitPrice` is above 0. Negative quantities stay in the result so later totals can count cancellations. Blank customer ids stay in for now; only the customer ranking will leave them out.
- **How to run / test:** from this folder, `pip install -r requirements.txt`, then `streamlit run app.py`. Tests: `pytest`.

---

## Entry template (copy for each change)

### YYYY-MM-DD: <feature or fix name> (F#)
- **What changed:** _plain English, 1–3 sentences_
- **Why:** _the decision and the reason; alternatives we rejected_
- **Definition of Done and evidence:**
  - [x] _check 1_: _how it was shown (command, screenshot, number)_
  - [x] _check 2_: _..._
- **Files touched:** _list_
- **Not confirmed / known limits:** _be honest; "none" is allowed only if true_
- **Reviewer verdict:** _Approved / Approved with notes_

---

## Entries

### 2026-12-01: Load and clean the workbook (F1)
- **What changed:** The app reads `Online Retail.xlsx` and shows the row count, the first and last invoice time, the United Kingdom row count, and how many rows survive cleaning. Tests check those figures.
- **Why:** Later screens need one shared set of cleaned rows, and the plan's counts had to be reproduced before any ranking. The raw read stays separate from cleaning so the full file can be checked first. Dropping cancellations, or keeping other countries, was rejected because the plan says cancellations reduce totals and this store is the United Kingdom only.
- **Definition of Done and evidence:** Tester, 2026-12-01. `pytest tests/test_f1_load.py -v` — 3 passed in 33.53s. The screen at http://localhost:8501 showed the same figures.
  - [x] (a) 541,909 rows and the eight plan columns: `test_load_row_count_and_columns`. Screen: "Rows in file: 541,909".
  - [x] (b) Earliest 2010-12-01 08:26, latest 2011-12-09 12:50: `test_invoice_date_range`, and the same times on the screen.
  - [x] (c) 495,478 United Kingdom rows; 492,979 after cleaning: `test_uk_rows_kept_after_cleaning`, and the same counts on the screen. A separate read also found 0 non-UK rows, 0 blank descriptions, and 0 prices of 0 or less in the cleaned result, with 7,856 negative quantities still there.
  - [x] (d) The three tests above assert (a), (b), and (c).
- **Files touched:** `data_processing.py`, `app.py`, `tests/test_f1_load.py`, `requirements.txt`
- **Not confirmed / known limits:** Reviewer has not reviewed this. The screen does not list the column names (the test does). `@st.cache_data` stops the workbook from being read on every click; the Tester found that this cache is shared by the Streamlit process, so "once per session" is not what the code does. A made-up text `UnitPrice` raises `TypeError`; the real column is numeric, and this was not logged as a bug. Month rankings, revenue, and charts are not built.
- **Reviewer verdict:** not yet reviewed

### 2026-01-20: Project set up
- **What changed:** Created the repo with AGENTS.md, PLAN.md, DEVBOOK.md and BUGLOG.md.
- **Why:** So that every change from here on has a plan, a check and a record.
- **Definition of Done and evidence:**
  - [x] All four files exist in the repo (`ls` shows them)
- **Files touched:** AGENTS.md, docs/PLAN.md, DEVBOOK.md, BUGLOG.md
- **Not confirmed / known limits:** none
- **Reviewer verdict:** Approved
