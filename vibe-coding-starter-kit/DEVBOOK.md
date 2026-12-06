# DEVBOOK

The story of this app: what it does **now**, and **why** it was built that way.
Newest entry at the top. The Docs writer adds one entry per feature or fix
(`agents/docs-writer.md`).

Someone new (or you, three weeks from now) should be able to read this and understand
the app without asking you.

---

## How the app works (keep this section current)

- **What it is:** A Streamlit page that reads the store's invoice workbook, shows the load and cleaning counts, and for one chosen month shows the product that sold the most units, the customer who bought the most units, and the month's revenue in USD. Each ranking has a top-10 table. The product section also has a bar chart of that top 10, in the same order as the table. The month control sits in a sidebar. The same answers are drawn as summary figures and three cards so the page is easier to scan. The rankings themselves are unchanged.
- **Main parts:** `app.py` shows the check, both month rankings, the product bar chart, and revenue. `data_processing.py` reads the workbook (`load_retail_workbook`), keeps the sales lines (`clean_retail_lines`), keeps one calendar month (`filter_calendar_month`), ranks stock codes by summed quantity (`rank_products_by_quantity`), charts that ranking's first 10 rows (`top_products_bar`), ranks customers the same way (`rank_customers_by_quantity`), and sums `Quantity * UnitPrice` (`month_revenue`). `format_usd` adds the dollar sign and two decimal places. Stock codes are turned into text before the product ranking because the file stores some as numbers and some as letters. The name shown is the most common description for that code in the selected month. Customer ids are stored as whole numbers so the page does not show a trailing `.0`. Lines with no customer id are left out of the customer ranking only, and the page states how many. Those lines stay in the product total and in revenue.
- **Data:** `Online Retail.xlsx`, sheet `Online Retail`, next to `app.py`. Columns: `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`. There is no currency column. A line is kept when `Country` is `United Kingdom`, the description is not blank after trimming, and `UnitPrice` is above 0. Negative quantities stay in the result so they reduce units and revenue. A missing `CustomerID` stays in the product ranking and in revenue, and is left out of the customer ranking.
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

### 2026-12-01: Dashboard layout
- **What changed:** The same Streamlit page is drawn as a store dashboard: a header, four summary figures, three answer cards, a full-width unit chart, and wrapping top-10 tables. The month control moved to the sidebar. Colors come from `.streamlit/config.toml` and a page style.
- **Why:** The page was a stack of plain lines and was hard to scan. A new calculation was rejected, because the owner asked for the look, not a different answer.
- **Definition of Done and evidence:** Checked in the browser at http://10.180.205.71:8510 on 2026-12-01.
  - [x] January still shows 541,909 rows, 495,478 United Kingdom rows, 492,979 kept, revenue $434,308.30, stock code 85123A at 5,230 units, customer 15749 at 9,014 units, and 13,025 lines with no customer id.
  - [x] Choosing 2011-02 changed the page together: February 2011, stock code 22053 at 3,976 units, customer 16684 at 5,877 units, revenue $408,247.91, and the chart's first code 22053.
  - [x] The revenue figure fits in its card, and the month box text is dark on the light control.
- **Files touched:** `app.py`, `.streamlit/config.toml`, `DEVBOOK.md`
- **Not confirmed / known limits:** `pytest` was not re-run. This change does not import the ranking functions differently, and no test reads `app.py`. The empty-month message was not shown, because every real month has cleaned rows.
- **Reviewer verdict:** Checked in this session

### 2026-12-01: Bar chart of the top 10 products (F5)
- **What changed:** Above the product top-10 table, the page draws a Plotly bar chart of those same stock codes and quantities. The chart uses the month already selected for the rankings.
- **Why:** The owner can see the top 10 instead of only reading the table. Letting Plotly choose the axis was rejected: stock codes that look like numbers are placed on a number line, and a code such as 85123A is dropped. The axis is locked to the ranking order.
- **Definition of Done and evidence:** Tester, 2026-12-01. `pytest tests -v` — 23 passed in 144.57s. Screen at http://localhost:8505. The screenshot tool timed out; the Tester read the chart from the page. Reviewer, 2026-12-01, re-ran `pytest tests -v` — 23 passed in 157.83s. A direct sum of the cleaned January lines is 5,230 for 85123A (175 lines) and 1,579 for 21733 (93 lines). On http://localhost:8505 the rendered chart for 2011-01 was those ten codes and quantities, first bar 85123A at 5,230 and tenth 21733 at 1,579, with the axis type `category`. Choosing 2011-02 redrew the chart as 22053 at 3,976 through 85123A at 1,710, and the product, customer, and revenue changed with it. The screenshot tool timed out again; the chart data was read from the page.
  - [x] January 2011's first bar is 85123A at 5,230. The ten bars match the table, from 85123A (5,230) through 21733 (1,579).
  - [x] Choosing 2011-02 changed the chart with the table. The first bar became 22053 at 3,976, and the tenth was 85123A at 1,710.
- **Files touched:** `data_processing.py`, `app.py`, `tests/test_f5_top_products_chart.py`, `requirements.txt`, `DEVBOOK.md`, `README.md`
- **Not confirmed / known limits:** No screenshot was saved. The live month list has no empty month, so the empty message was not shown on the page. `top_products_bar` returns nothing for an empty ranking; the page checks for an empty ranking before it draws, and that return is not what the page uses. A made-up month with 3 products drew 3 bars. A made-up tie for 10th place kept 10 bars and dropped the 11th, the same cut the table makes. A fractional quantity is cut to a whole number, matching the table. Text quantities still follow BUG-003.
- **Reviewer verdict:** Approved

### 2026-12-01: Revenue for that month (F4)
- **What changed:** The same month control now shows revenue for the cleaned United Kingdom lines, labeled USD with a dollar sign and two decimal places. A month with no cleaned rows shows the empty-month message.
- **Why:** The owner asked how much the business took in. Revenue is `Quantity * UnitPrice` only. Counting positive quantities alone was rejected: that would show $561,289.98 for January 2011 and hide the cancellations. Lines with no customer id stay in the sum, because leaving them out would understate the month.
- **Definition of Done and evidence:** Tester, 2026-12-01. `pytest tests -v` — 20 passed in 120.79s. Screen at http://localhost:8504. An independent `Decimal` sum of the January lines matched the function. Reviewer, 2026-12-01, re-ran `pytest tests -v` — 20 passed in 121.83s, summed all 13 months with `Decimal`, and on http://localhost:8504 saw January `Revenue (USD): $434,308.30`. Choosing 2011-02 then showed stock code 22053, customer 16684, and `Revenue (USD): $408,247.91`.
  - [x] (a) January cleaned United Kingdom lines sum to 434,308.30. The 13,025 lines with no customer id contribute $82,327.02 of that.
  - [x] (b) January screen: `Revenue (USD): $434,308.30`.
  - [x] (c) Positive quantities alone are $561,289.98. The 596 negative January lines, all on invoices starting with `C`, sum to −$126,981.68. The screen shows $434,308.30.
  - [x] (d) Choosing 2011-02 changed the product to stock code 22053, the customer to 16684, and revenue to $408,247.91 together.
  - [x] (e) `test_january_2011_revenue` and `test_cancellations_reduce_january_revenue`. All 13 months matched a cent-rounded `Decimal` sum.
- **Files touched:** `data_processing.py`, `app.py`, `tests/test_f4_revenue.py`, `DEVBOOK.md`, `BUGLOG.md`, `README.md`
- **Not confirmed / known limits:** The live month control never shows an empty month, because every real month has cleaned rows. The empty message was shown by forcing the month filter to return no rows. A text quantity or text price crashes `month_revenue` (BUG-004, won't fix for this file). Charts are not built.
- **Reviewer verdict:** Approved

### 2026-12-01: Customer who bought the most units (F3)
- **What changed:** For the same month as the product ranking, the page names the customer with the most units and shows a top-10 customer table. It also says how many cleaned lines had no customer id.
- **Why:** The owner asked who bought the most units, using the same quantity total as the product ranking. Leaving cancellations in the sum was required: dropping them would name customer 12346 for January 2011 because of a jar order cancelled the same morning. Ranking every country was rejected because this store is the United Kingdom only. Missing customer ids are left out, because adding them would invent a buyer.
- **Definition of Done and evidence:** Tester, 2026-12-01. `pytest tests -v` — 17 passed in 83.97s. Screen at http://localhost:8503. Reviewer, 2026-12-01, re-ran `pytest tests -v` — 17 passed in 83.00s, and summed the January lines separately: customer 15749 has 9,014 units.
  - [x] (a) Same month control and the same cleaned United Kingdom lines. Choosing 2011-02 changed the customer from 15749 to 16684 (5,877 units) and the product to stock code 22053.
  - [x] (b) January screen: `Customer 15749, quantity 9,014`. The table cell is `15749`, not `15749.0`. An independent sum of those lines matches.
  - [x] (c) 12346 is not first. January lines are invoice 541431 (+74,215 at 10:01) and C541433 (−74,215 at 10:17), net 0. Customer 14646's all-country January total is 20,300, and that id is absent from the United Kingdom ranking.
  - [x] (d) Top 10 customer table. January runs from 15749 (9,014) through 13081 (2,562), ten different ids.
  - [x] (e) January screen: `Lines with no customer id left out: 13,025`. Those lines stay in the product total.
  - [x] (f) `test_january_2011_top_customer`, `test_cancelled_jar_order_is_not_the_january_winner`, `test_all_country_bulk_buyer_is_not_the_uk_winner`, and `test_january_lines_without_customer_id`.
- **Files touched:** `data_processing.py`, `app.py`, `tests/test_f3_top_customer.py`, `DEVBOOK.md`, `BUGLOG.md`, `README.md`
- **Not confirmed / known limits:** A tie, a month with no cleaned rows, and a month whose lines all lack a customer id were checked on made-up frames only. Every real month has identified customers, so the live page never showed those messages. The reviewer did not re-open http://localhost:8503. `@st.cache_data` is still the process cache from F1. A blank-string customer id crashes the ranking (BUG-002, open). A text `Quantity` is concatenated (BUG-003, won't fix for this file). Revenue and charts are not built.
- **Reviewer verdict:** Approved

### 2026-12-01: Most popular product for a selected month (F2)
- **What changed:** The page has a month control from 2010-12 through 2011-12. It names the stock code with the most units that month and shows a top-10 table, one row per code.
- **Why:** The owner asked which product sold the most units in a chosen month. Units are the sum of `Quantity`, so a cancellation reduces the total. Counting only positive quantities was rejected: that would name stock code 23166 for January 2011 because of an order cancelled the same day. Products are grouped by `StockCode`, not description. A tie shows every winner. A month with no cleaned rows shows a message.
- **Definition of Done and evidence:** Tester, 2026-12-01. `pytest tests -v` — 9 passed in 115.41s. Screen at http://localhost:8502. Reviewer, 2026-12-01, re-ran `pytest tests -v` — 9 passed in 62.28s.
  - [x] (a) Month control lists 2010-12 through 2011-12 and opens on 2011-01. Choosing 2011-02 changed the winner.
  - [x] (b) Winner is the greatest summed quantity on cleaned United Kingdom lines for that month. January is 85123A at 5,230.
  - [x] (c) January screen: stock code 85123A, description WHITE HANGING HEART T-LIGHT HOLDER, quantity 5,230.
  - [x] (d) Top 10 table, ten different codes. First row 85123A at 5,230; last row 21733 at 1,579.
  - [x] (e) 23166 is not first. Its January lines are invoice 541431 (+74,215) and C541433 (−74,215), net 0. Positive quantities only would rank it first at 74,215.
  - [x] (f) `test_january_2011_most_popular_product` and `test_cancelled_bulk_order_is_not_january_winner`.
  - [x] (g) A made-up month with codes A and B both at 4 units wrote both lines. January itself has one winner.
  - [x] (h) A made-up file whose only line is Country France showed "No cleaned United Kingdom sales in this month." and no table. Every real month has cleaned rows, so the live control never shows that message.
- **Files touched:** `data_processing.py`, `app.py`, `tests/test_f2_popular_product.py`, `BUGLOG.md`
- **Not confirmed / known limits:** Customer ranking, revenue, and charts are not built. `@st.cache_data` is still the process cache from F1, while `load_raw_once` still says "once per session." A text `Quantity` is concatenated instead of added; the workbook column is `int64`, and this was not logged as a bug. The reviewer did not re-open http://localhost:8502.
- **Reviewer verdict:** Approved with notes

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
