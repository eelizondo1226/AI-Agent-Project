# Project Plan

> First version of a dashboard for a small retail owner. No code has been written yet.
> Numbers below were calculated from `Online Retail.xlsx` on 2026-12-01. The build must reproduce them in tests.

## 1. The problem

The owner of a small retail business needs a direct answer to three questions about a chosen month: which product sold the most units, which customer bought the most units, and how much revenue the business took in. Today the answers are buried in `Online Retail.xlsx` (541,909 invoice lines). The first version is a Streamlit dashboard that reads that file and shows those three answers. It is not a chat assistant.

## 2. Users

| User | What they need to do | How often |
|---|---|---|
| Store owner | Pick a month and read the top product by units sold, the top customer by units bought, and the month's revenue | Whenever they review a month |

## 3. Features (smallest useful version first)

Each feature should be small enough to build and test in one sitting. Build F1 first. F2, F3, and F4 all use the same cleaned rows and the same selected month.

**Shared calculation (used by F2–F4).** A line is kept when `Description` is non-blank after trimming and `UnitPrice` is greater than 0. Quantity sold is the sum of `Quantity` on those lines, so a cancellation (negative `Quantity` on an invoice whose number starts with `C`) reduces the total. Revenue for a line is `Quantity * UnitPrice`. Products are grouped by `StockCode`. Customers with no `CustomerID` are left out of the customer ranking only.

| # | Feature | Must / Nice | Definition of Done (how we'll check it) |
|---|---|---|---|
| F1 | Load and clean the workbook | Must | (a) Reading `Online Retail.xlsx`, sheet `Online Retail`, returns 541,909 rows and these columns: `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`. (b) The earliest invoice is 2010-12-01 08:26 and the latest is 2011-12-09 12:50. (c) The cleaning rule above keeps 539,392 rows and drops 2,517. (d) A test asserts (a), (b), and (c). |
| F2 | Most popular product for a selected month | Must | (a) The screen has a month control covering 2010-12 through 2011-12. (b) "Most popular" is the `StockCode` with the greatest summed `Quantity` on cleaned lines in that calendar month. (c) January 2011 shows stock code **85123A**, description **WHITE HANGING HEART T-LIGHT HOLDER**, quantity **5,522**. (d) The same screen shows a top-10 table, one row per `StockCode`. (e) Stock code **23166** is not first in January 2011. Counting only positive quantities would put it first at 74,215 units, but invoice `541431` (+74,215) was cancelled the same day by `C541433` (−74,215). (f) A test reproduces (c) and (e) from the Excel file. (g) If two codes tie, both are shown. (h) A cleaned month with no rows shows a clear empty message, not an error. |
| F3 | Customer who bought the most units in that month | Must | (a) For the same month and the same cleaned lines, rank customers by summed `Quantity`. (b) January 2011 shows customer **14646** with **20,300** units. The id is shown as an integer, not `14646.0`. (c) Customer **12346** is not first. That customer's only two lines are the +74,215 and −74,215 jar order, which net to 0. (d) A top-10 customer table is shown. (e) Lines with no `CustomerID` are excluded, and the screen says how many. For January 2011 that count is **13,098** cleaned lines. (f) A test reproduces (b), (c), and (e). |
| F4 | Revenue for that month | Must | (a) Revenue is the sum of `Quantity * UnitPrice` on the same cleaned lines as F2. (b) January 2011 revenue is **560,000.26** when rounded to 2 decimal places. (c) Cancellations reduce revenue: January revenue on positive quantities only is 691,364.56, and the screen must show 560,000.26, not that larger figure. (d) The number uses the month selected for F2 and F3. (e) A test reproduces (b) and (c). The file has no currency column, so the screen shows the amount with two decimals and no currency symbol. |
| F5 | Bar chart of the top 10 products by quantity | Nice | A Plotly bar chart of the F2 top 10. January 2011's first bar is 85123A at 5,522. |
| F6 | Product rank by revenue | Nice | A second ranking of `StockCode` by revenue for the same month, so a high-volume cheap item is not confused with the biggest earner. |
| F7 | Country filter | Nice | Restrict F2–F4 to one country. Default remains all countries. |

## 4. Data

Source file: `Online Retail.xlsx`, sheet `Online Retail`. One row is one invoice line.

| Column | Role |
|---|---|
| `InvoiceNo` | Invoice id. Values starting with `C` are cancellations (9,288 rows). All of those have negative `Quantity`. |
| `StockCode` | Product id. Rankings group on this, not on `Description`, because the wording can vary. |
| `Description` | Product name. 1,454 raw rows are blank. The name shown is the most common non-blank description for that `StockCode` in the selected month. |
| `Quantity` | Units on the line. Negative means a cancellation or a non-sale adjustment. 10,624 rows are negative. 1,336 of those are not `C` invoices; all 1,336 have `UnitPrice` of 0 or less (descriptions such as `damages`, `check`, `thrown away`) and the cleaning rule drops them. |
| `InvoiceDate` | Used to assign the calendar month. Range: 2010-12-01 through 2011-12-09. December 2011 contains only 1–9 December. |
| `UnitPrice` | Price per unit as stored. Two rows are negative (`Adjust bad debt`). 2,515 rows are 0. Both are dropped. |
| `CustomerID` | Customer id. 135,080 raw rows are blank and cannot be ranked. |
| `Country` | Kept on the row. The first version does not filter on it. |

There is no column for units in stock. Stock is out of scope.

## 5. Out of scope

- Units in stock, and the question "do I have enough of this in stock?"
- A chat box or a language model that answers free-text questions. `agent.py` and `agent_tools.py` are not part of this version.
- Profit, product cost, or tax. Revenue is `Quantity * UnitPrice` only.
- Forecasts, targets, or alerts.
- Logging in, editing invoices, or connecting to a live till.
- Ranking by number of orders rather than units.
- A view of the whole year on one screen. The owner picks one month.

## 6. Assumptions

| # | Assumption | How we'll check it | Status |
|---|---|---|---|
| A1 | The only user is the store owner. | You said this is for a small retail owner. | confirmed by you |
| A2 | `Online Retail.xlsx` is the store's sales history, and every country in it counts. | You pointed at this file. Say so if the business is one country only. | confirmed file; country scope unchecked |
| A3 | "Most popular" means greatest summed `Quantity` for a calendar month, not revenue and not number of orders. | You said quantity sold, for a month. | confirmed by you |
| A4 | "Purchases the most amount of items" uses that same quantity total, for the same month. It is not the customer's revenue and not their number of invoices. | You replaced the stock question with this one. Correct this row if you meant something else. | inferred from your wording |
| A5 | Cancellations reduce quantity and revenue. The alternative is to add up positive `Quantity` only. That would name stock code 23166 and customer 12346 as January 2011's winners because of an order that was cancelled 16 minutes later. | See Q1. The January figures in F2–F4 were computed with cancellations included as negative quantities. | proposed; waiting on Q1 |
| A6 | Lines with a blank description or `UnitPrice` of 0 or less are not sales. This drops the January row for stock code 37413 (quantity 5,568, blank description, price 0), which would otherwise outrank 85123A. | Already checked against the file. | checked in the file |
| A7 | Customer ids are displayed as whole numbers. | `CustomerID` is stored as a number only because some rows are blank. | checked in the file |
| A8 | The first version is a Streamlit dashboard using Pandas. Plotly waits for F5. Tests use pytest. | Matches `AGENTS.md`, except that this version does not add a chat agent. | proposed |
| A9 | Money is shown with two decimal places and no currency symbol, because the file does not name a currency. | See Q2. | proposed |
| A10 | The workbook is read-only. The app does not write back to it. | No one has asked to edit the file. | unchecked |

## 7. Open questions

| # | Question | Who decides | Answer |
|---|---|---|---|
| Q1 | Should cancelled units reduce the monthly totals? Recommendation: yes. January 2011 then shows product 85123A (5,522 units), customer 14646 (20,300 units), and revenue 560,000.26. Counting only positive quantities would show product 23166 (74,215) and customer 12346 (74,215) for an order that was fully cancelled. | You | |
| Q2 | What should the revenue label say? The file has no currency. Recommendation: two decimal places and no symbol until you name one. | You | |
| Q3 | `AGENTS.md` mentions `agent.py` and `agent_tools.py`. This plan leaves them out because you chose a dashboard. Is that acceptable for the assignment? | You | |

## 8. Risks

| Risk | What we'll do |
|---|---|
| A ranking that ignores cancellations names a cancelled bulk order as the winner, with no error message. | F2 and F3 tests use January 2011 and must reject stock code 23166 and customer 12346 as the winners. |
| 135,080 lines have no customer, so the customer ranking is only the identified customers. | F3 states how many lines were left out. January 2011's check number is 13,098 cleaned lines. |
| December 2011 has only nine days, so it will look weaker than November if someone compares months without noticing. | The month control is a single month. The data section records the partial month so we do not treat it as a full December. |
| The Excel file is large. Reloading it on every click will make the dashboard slow. | Load it once per session when F1 is built. Do not add caching beyond that unless it is actually slow. |
| The same `StockCode` can have more than one description. | Show the most common description in the selected month, and keep the code visible. |
| Revenue is a floating-point sum. | Compare January 2011 after rounding to 2 decimal places (560,000.26). |
