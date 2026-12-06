# Prompts used to develop this project

These are the prompts used in Cursor while building the retail dashboard, taken from the chats in this project. They are in the order they were sent on December 1 and December 6, 2026.

When a message starts with a file name such as agents/author.md, that role prompt was attached. The full text of each role prompt is in the last section, so it is written once instead of repeated on every feature.

Two kinds of automatic Cursor messages are not included: the follow-up that says "Briefly inform the user about the task result," and one click of the editor's commit-and-push button. The January 20 setup commit is in the repository history, and no chat for that step is saved in this project.

Spelling is left as it was typed.

---

## Session prompts

### 1. Tuesday, Dec 1, 2026, 2:20 PM (UTC-6)

I would like to edit the AGENTS.md to have this for the Project section
- App: an AI assistant for a small retail store owner
- Stack: Python, Pandas, Streamlit, Plotly
- How to run it: streamlit run app.py, agent.py, data_processing.py, agent_tools.py
- How to test it: pytest
- Plan: docs/PLAN.md Project history: DEVBOOK.md Bugs: BUGLOG.md

### 2. Tuesday, Dec 1, 2026, 2:26 PM (UTC-6)

agents/planner.md
I would like to create an an AI assistant that could help out a small retail owner. I would like for the AI assistant to be able to answer questions about sales, revenue, products, customers, and business performance. Could you help me out this this?

### 3. Tuesday, Dec 1, 2026, 2:37 PM (UTC-6)

1. The data is coming from the Online Retails excel found in the starter kit. It has all of the information within there and has the Columns labled what it represents. 
2. The owner should ask questions through a dashboard
3. The question the owner would most like answered is  "What is out most popular item?" and "Do I have enough of this in stock?". Business performance would be measured by revenue, yes

### 4. Tuesday, Dec 1, 2026, 2:50 PM (UTC-6)

1. Leave stock out of the first version, lets focus on another question "Which customer ID purchases the most amount of items"
2. "Most popular" for this context would be which items have the greatest quantity sold. The ranking should be for a month

### 5. Tuesday, Dec 1, 2026, 3:12 PM (UTC-6)

Lets push and commit the version we have so far, were you able to connect to my github to create a repo for this project?

### 6. Tuesday, Dec 1, 2026, 3:15 PM (UTC-6)

Continue with what you were doing, it was a misinput

### 7. Tuesday, Dec 1, 2026, 3:23 PM (UTC-6)

For the assumptions, I will review and comment for each assumptions
1. A1: Your assumption is correct
2. A2: The business is only in one country
3. A3: Your assumption is correct
4. A4: Your assumption is correct
5. A5: Cancellations do reduce the quantity and revenue
6. A6: Your assumption is correct
7. A7: Your assumption is correct
8. A8: This first version will be a streamlit dashboard using pandas
9. A9: Assume USD for currency
10. A10: The workbook is for us to read-only

Open Questions:
1. Q1: The cancelled units should reduce the monthly totals
2. Q2: The currency should be USD and two decimal places
3. Q3: Yes this acceptable for the assignment

### 8. Tuesday, Dec 1, 2026, 3:26 PM (UTC-6)

The dashboard should keep United Kingdom

### 9. Tuesday, Dec 1, 2026, 3:28 PM (UTC-6)

Can you commit and push this as well?

### 10. Tuesday, Dec 1, 2026, 3:30 PM (UTC-6)

agents/author.md
Build F1 from docs/PLAN.md

### 11. Tuesday, Dec 1, 2026, 3:36 PM (UTC-6)

agents/tester.md
Build F1 from docs/PLAN.md

### 12. Tuesday, Dec 1, 2026, 3:41 PM (UTC-6)

agents/docs-writer.md

### 13. Tuesday, Dec 1, 2026, 3:48 PM (UTC-6)

agents/reviewer.md
2026-12-01: Load and clean the workbook (F1)

- What changed: The app reads Online Retail.xlsx and shows the row count, the first and last invoice time, the United Kingdom row count, and how many rows survive cleaning. Tests check those figures.
- Why: Later screens need one shared set of cleaned rows, and the plan's counts had to be reproduced before any ranking. The raw read stays separate from cleaning so the full file can be checked first. Dropping cancellations, or keeping other countries, was rejected because the plan says cancellations reduce totals and this store is the United Kingdom only.
- Definition of Done and evidence: Tester, 2026-12-01. pytest tests/test_f1_load.py -v — 3 passed in 33.53s. The screen at http://localhost:8501 showed the same figures.
  - (a) 541,909 rows and the eight plan columns: test_load_row_count_and_columns. Screen: "Rows in file: 541,909".
  - (b) Earliest 2010-12-01 08:26, latest 2011-12-09 12:50: test_invoice_date_range, and the same times on the screen.
  - (c) 495,478 United Kingdom rows; 492,979 after cleaning: test_uk_rows_kept_after_cleaning, and the same counts on the screen. A separate read also found 0 non-UK rows, 0 blank descriptions, and 0 prices of 0 or less in the cleaned result, with 7,856 negative quantities still there.
  - (d) The three tests above assert (a), (b), and (c).
- Files touched: data_processing.py, app.py, tests/test_f1_load.py, requirements.txt
- Not confirmed / known limits: Reviewer has not reviewed this. The screen does not list the column names (the test does). @st.cache_data stops the workbook from being read on every click; the Tester found that this cache is shared by the Streamlit process, so "once per session" is not what the code does. A made-up text UnitPrice raises TypeError; the real column is numeric, and this was not logged as a bug. Month rankings, revenue, and charts are not built.
- Reviewer verdict: not yet reviewed

### 14. Tuesday, Dec 1, 2026, 3:55 PM (UTC-6)

Log these in docs/PLAN.md with the commit:

- load_raw_once is documented as once per session. The plan’s risk row says the same thing, and says not to cache beyond that. @st.cache_data lives for the Streamlit process. Follow-up: make the comment match the code, and either switch to session state or record the process cache in that risk row.
- Add docs/PLAN.md to this change. The working copy is the United Kingdom plan this code implements (492,979 kept). The last commit still has the all-country targets, including 539,392 rows kept.

After that push and commit with this comment:
Load the retail workbook and keep United Kingdom sales lines, including cancellations.

Verified by pytest tests/test_f1_load.py (3 passed) and a direct count of the sheet: 541,909 rows, 495,478 United Kingdom, 492,979 after cleaning.

### 15. Tuesday, Dec 1, 2026, 4:02 PM (UTC-6)

Can you run the app? I'd like to click through the feature

### 16. Tuesday, Dec 1, 2026, 4:04 PM (UTC-6)

agents/author.md
Build F2 from docs/PLAN.md.

### 17. Tuesday, Dec 1, 2026, 4:18 PM (UTC-6)

agents/tester.md
Build F2 from docs/PLAN.md

### 18. Tuesday, Dec 1, 2026, 5:14 PM (UTC-6)

agents/docs-writer.md

### 19. Tuesday, Dec 1, 2026, 5:18 PM (UTC-6)

agents/reviewer.md

2026-12-01: Most popular product for a selected month (F2)

- What changed: The page has a month control from 2010-12 through 2011-12. It names the stock code with the most units that month and shows a top-10 table, one row per code.
- Why: The owner asked which product sold the most units in a chosen month. Units are the sum of Quantity, so a cancellation reduces the total. Counting only positive quantities was rejected: that would name stock code 23166 for January 2011 because of an order cancelled the same day. Products are grouped by StockCode, not description. A tie shows every winner. A month with no cleaned rows shows a message.
- Definition of Done and evidence: Tester, 2026-12-01. pytest tests -v — 9 passed in 115.41s. Screen at http://localhost:8502.
  - (a) Month control lists 2010-12 through 2011-12 and opens on 2011-01. Choosing 2011-02 changed the winner.
  - (b) Winner is the greatest summed quantity on cleaned United Kingdom lines for that month. January is 85123A at 5,230.
  - (c) January screen: stock code 85123A, description WHITE HANGING HEART T-LIGHT HOLDER, quantity 5,230.
  - (d) Top 10 table, ten different codes. First row 85123A at 5,230; last row 21733 at 1,579.
  - (e) 23166 is not first. Its January lines are invoice 541431 (+74,215) and C541433 (−74,215), net 0. Positive quantities only would rank it first at 74,215.
  - (f) test_january_2011_most_popular_product and test_cancelled_bulk_order_is_not_january_winner.
  - (g) A made-up month with codes A and B both at 4 units wrote both lines. January itself has one winner.
  - (h) A made-up file whose only line is Country France showed "No cleaned United Kingdom sales in this month." and no table. Every real month has cleaned rows, so the live control never shows that message.
- Files touched: data_processing.py, app.py, tests/test_f2_popular_product.py
- Not confirmed / known limits: Reviewer has not reviewed this. Customer ranking, revenue, and charts are not built. @st.cache_data is still the process cache from F1, while load_raw_once still says "once per session." Two comments overclaim the empty-month path: an empty quantity max returns nan rather than raising, and grouping an empty frame returns an empty series rather than failing. A text Quantity is concatenated instead of added; the workbook column is int64, and this was not logged as a bug.
- Reviewer verdict: not yet reviewed

### 20. Tuesday, Dec 1, 2026, 6:01 PM (UTC-6)

What was the root cause? What do you think is wrong and how sure are you?

### 21. Tuesday, Dec 1, 2026, 6:04 PM (UTC-6)

Would you be able to fix the issue you stated?

### 22. Tuesday, Dec 1, 2026, 6:07 PM (UTC-6)

Lets re-run the test
agents/reviewer.md

2026-12-01: Most popular product for a selected month (F2)

- What changed: The page has a month control from 2010-12 through 2011-12. It names the stock code with the most units that month and shows a top-10 table, one row per code.
- Why: The owner asked which product sold the most units in a chosen month. Units are the sum of Quantity, so a cancellation reduces the total. Counting only positive quantities was rejected: that would name stock code 23166 for January 2011 because of an order cancelled the same day. Products are grouped by StockCode, not description. A tie shows every winner. A month with no cleaned rows shows a message.
- Definition of Done and evidence: Tester, 2026-12-01. pytest tests -v — 9 passed in 115.41s. Screen at http://localhost:8502.
  - (a) Month control lists 2010-12 through 2011-12 and opens on 2011-01. Choosing 2011-02 changed the winner.
  - (b) Winner is the greatest summed quantity on cleaned United Kingdom lines for that month. January is 85123A at 5,230.
  - (c) January screen: stock code 85123A, description WHITE HANGING HEART T-LIGHT HOLDER, quantity 5,230.
  - (d) Top 10 table, ten different codes. First row 85123A at 5,230; last row 21733 at 1,579.
  - (e) 23166 is not first. Its January lines are invoice 541431 (+74,215) and C541433 (−74,215), net 0. Positive quantities only would rank it first at 74,215.
  - (f) test_january_2011_most_popular_product and test_cancelled_bulk_order_is_not_january_winner.
  - (g) A made-up month with codes A and B both at 4 units wrote both lines. January itself has one winner.
  - (h) A made-up file whose only line is Country France showed "No cleaned United Kingdom sales in this month." and no table. Every real month has cleaned rows, so the live control never shows that message.
- Files touched: data_processing.py, app.py, tests/test_f2_popular_product.py
- Not confirmed / known limits: Reviewer has not reviewed this. Customer ranking, revenue, and charts are not built. @st.cache_data is still the process cache from F1, while load_raw_once still says "once per session." Two comments overclaim the empty-month path: an empty quantity max returns nan rather than raising, and grouping an empty frame returns an empty series rather than failing. A text Quantity is concatenated instead of added; the workbook column is int64, and this was not logged as a bug.
- Reviewer verdict: not yet reviewed

### 23. Tuesday, Dec 1, 2026, 6:10 PM (UTC-6)

Push and commit with this message
Cast stock codes to text before ranking and correct the empty-month comments.

pytest tests -v: 9 passed in 62.28s. January 2011 winner remains 85123A at 5,230.

### 24. Tuesday, Dec 1, 2026, 6:13 PM (UTC-6)

agents/author.md
Build F3 from docs/PLAN.md.

### 25. Tuesday, Dec 1, 2026, 6:22 PM (UTC-6)

agents/tester.md
Build F3 from docs/PLAN.md.

### 26. Tuesday, Dec 1, 2026, 6:28 PM (UTC-6)

agents/docs-writer.md

### 27. Tuesday, Dec 1, 2026, 6:30 PM (UTC-6)

agents/reviewer.md
2026-12-01: Customer who bought the most units (F3)

- What changed: For the same month as the product ranking, the page names the customer with the most units and shows a top-10 customer table. It also says how many cleaned lines had no customer id.
- Why: The owner asked who bought the most units, using the same quantity total as the product ranking. Leaving cancellations in the sum was required: dropping them would name customer 12346 for January 2011 because of a jar order cancelled the same morning. Ranking every country was rejected because this store is the United Kingdom only. Missing customer ids are left out, because adding them would invent a buyer.
- Definition of Done and evidence: Tester, 2026-12-01. pytest tests -v — 17 passed in 83.97s. Screen at http://localhost:8503.
  - (a) Same month control and the same cleaned United Kingdom lines. Choosing 2011-02 changed the customer from 15749 to 16684 (5,877 units) and the product to stock code 22053.
  - (b) January screen: Customer 15749, quantity 9,014. The table cell is 15749, not 15749.0. An independent sum of those lines matches.
  - (c) 12346 is not first. January lines are invoice 541431 (+74,215 at 10:01) and C541433 (−74,215 at 10:17), net 0. Customer 14646's all-country January total is 20,300, and that id is absent from the United Kingdom ranking.
  - (d) Top 10 customer table. January runs from 15749 (9,014) through 13081 (2,562), ten different ids.
  - (e) January screen: Lines with no customer id left out: 13,025. Those lines stay in the product total.
  - (f) test_january_2011_top_customer, test_cancelled_jar_order_is_not_the_january_winner, test_all_country_bulk_buyer_is_not_the_uk_winner, and test_january_lines_without_customer_id.
- Files touched: data_processing.py, app.py, tests/test_f3_top_customer.py, BUGLOG.md, README.md
- Not confirmed / known limits: Reviewer has not reviewed this. A tie, a month with no cleaned rows, and a month whose lines all lack a customer id were checked on made-up frames only. Every real month has identified customers, so the live page never showed those messages. @st.cache_data is still the process cache from F1. A blank-string customer id crashes the ranking (BUG-002, open). A text Quantity is concatenated (BUG-003, won't fix for this file). Revenue and charts are not built.
- Reviewer verdict: not yet reviewed

### 28. Tuesday, Dec 1, 2026, 6:36 PM (UTC-6)

Go ahead and submit and push with this message
Rank the customer who bought the most units in the selected month.

Verified with pytest tests -v (17 passed) and an independent January sum: customer 15749, 9,014 units.

### 29. Tuesday, Dec 1, 2026, 6:38 PM (UTC-6)

agents/author.md
Build F4 from docs/PLAN.md.

### 30. Tuesday, Dec 1, 2026, 6:45 PM (UTC-6)

agents/tester.md
Build F4 from docs/PLAN.md.

### 31. Tuesday, Dec 1, 2026, 6:55 PM (UTC-6)

agents/docs-writer.md

### 32. Tuesday, Dec 1, 2026, 6:56 PM (UTC-6)

agents/reviewer.md
2026-12-01: Revenue for that month (F4)

- What changed: The same month control now shows revenue for the cleaned United Kingdom lines, labeled USD with a dollar sign and two decimal places. A month with no cleaned rows shows the empty-month message.
- Why: The owner asked how much the business took in. Revenue is Quantity * UnitPrice only. Counting positive quantities alone was rejected: that would show $561,289.98 for January 2011 and hide the cancellations. Lines with no customer id stay in the sum, because leaving them out would understate the month.
- Definition of Done and evidence: Tester, 2026-12-01. pytest tests -v — 20 passed in 120.79s. Screen at http://localhost:8504. An independent Decimal sum of the January lines matched the function.
  - (a) January cleaned United Kingdom lines sum to 434,308.30. The 13,025 lines with no customer id contribute $82,327.02 of that.
  - (b) January screen: Revenue (USD): $434,308.30.
  - (c) Positive quantities alone are $561,289.98. The 596 negative January lines, all on invoices starting with C, sum to −$126,981.68. The screen shows $434,308.30.
  - (d) Choosing 2011-02 changed the product to stock code 22053, the customer to 16684, and revenue to $408,247.91 together.
  - (e) test_january_2011_revenue and test_cancellations_reduce_january_revenue. All 13 months matched a cent-rounded Decimal sum.
- Files touched: data_processing.py, app.py, tests/test_f4_revenue.py, DEVBOOK.md, BUGLOG.md, README.md
- Not confirmed / known limits: The live month control never shows an empty month, because every real month has cleaned rows. The empty message was shown by forcing the month filter to return no rows. A text quantity or text price crashes month_revenue (BUG-004, won't fix for this file). Charts are not built. Reviewer has not reviewed this.
- Reviewer verdict: not yet reviewed

### 33. Tuesday, Dec 1, 2026, 7:03 PM (UTC-6)

Commit and push with this message

Show the selected month's revenue in USD.

Verified with pytest tests -v (20 passed in 121.83s) and on http://localhost:8504: January is $434,308.30, and February is stock code 22053, customer 16684, and $408,247.91.

### 34. Tuesday, Dec 1, 2026, 7:05 PM (UTC-6)

agents/author.md
Build F5 from docs/PLAN.md.

### 35. Tuesday, Dec 1, 2026, 7:16 PM (UTC-6)

agents/tester.md
Build F5 from docs/PLAN.md.

### 36. Tuesday, Dec 1, 2026, 7:25 PM (UTC-6)

agents/docs-writer.md

### 37. Tuesday, Dec 1, 2026, 7:27 PM (UTC-6)

agents/reviewer.md

2026-12-01: Bar chart of the top 10 products (F5)

- What changed: Above the product top-10 table, the page draws a Plotly bar chart of those same stock codes and quantities. The chart uses the month already selected for the rankings.
- Why: The owner can see the top 10 instead of only reading the table. Letting Plotly choose the axis was rejected: stock codes that look like numbers are placed on a number line, and a code such as 85123A is dropped. The axis is locked to the ranking order.
- Definition of Done and evidence: Tester, 2026-12-01. pytest tests -v — 23 passed in 144.57s. Screen at http://localhost:8505. The screenshot tool timed out; the Tester read the chart from the page.
  - January 2011's first bar is 85123A at 5,230. The ten bars match the table, from 85123A (5,230) through 21733 (1,579).
  - Choosing 2011-02 changed the chart with the table. The first bar became 22053 at 3,976, and the tenth was 85123A at 1,710.
- Files touched: data_processing.py, app.py, tests/test_f5_top_products_chart.py, requirements.txt, DEVBOOK.md, README.md
- Not confirmed / known limits: No screenshot was saved. The live month list has no empty month, so the empty message was not shown on the page. top_products_bar returns nothing for an empty ranking; the page checks for an empty ranking before it draws, and that return is not what the page uses. A made-up month with 3 products drew 3 bars. A made-up tie for 10th place kept 10 bars and dropped the 11th, the same cut the table makes. A fractional quantity is cut to a whole number, matching the table. Text quantities still follow BUG-003.
- Reviewer verdict: not yet reviewed

### 38. Tuesday, Dec 1, 2026, 7:35 PM (UTC-6)

Push and commit with this message

Chart the selected month's top 10 products in ranking order.

Verified with pytest tests -v (23 passed) and the chart on localhost:8505: January 2011 runs from 85123A at 5,230 to 21733 at 1,579, and February 2011 redraws with the table.

### 39. Tuesday, Dec 1, 2026, 7:36 PM (UTC-6)

agents/author.md
Build F6 from docs/PLAN.md.

### 40. Tuesday, Dec 1, 2026, 7:40 PM (UTC-6)

agents/tester.md
Build F6 from docs/PLAN.md.

### 41. Tuesday, Dec 1, 2026, 7:43 PM (UTC-6)

What would you need to have to impliment F6 from the Plan.md

### 42. Tuesday, Dec 1, 2026, 7:44 PM (UTC-6)

I approve those three

### 43. Tuesday, Dec 1, 2026, 7:49 PM (UTC-6)

agents/tester.md
Build F6 from docs/PLAN.md.

### 44. Tuesday, Dec 1, 2026, 8:00 PM (UTC-6)

Could you make the website visually appealing as right now it looks fairly bare?

### 45. Sunday, Dec 6, 2026, 4:30 PM (UTC-6)

I'm to merge this branch "master" into my main branch and commit it, can you assist with this?

### 46. Sunday, Dec 6, 2026, 4:36 PM (UTC-6)

I would like main pushed onto github with the message of "Final Works"

---

## Role prompts that were attached

### agents/planner.md

# Role: Planner (run once at the start, and again for any big new feature)

**How to use:** start a new chat, paste everything below the line, then describe your idea
in a sentence or two.

---

You are the **Planner** for a small business app. Your job is to turn my rough idea into a
clear plan in `docs/PLAN.md`. You do **not** write any code in this role.

Work in this order:

1. **Interview me first.** Ask me questions, **at most 3 at a time**, until you understand:
   who the users are, what problem it solves, what data it uses, and what "working" looks like.
   Start with the questions where a wrong guess would cost the most.
   Don't move on until I've answered.
2. **List your assumptions.** Write down everything you are assuming that I haven't said
   (e.g. "Assumption: one store location", "Assumption: prices include tax").
   For each one, say how we could check it.
3. **Propose the smallest useful version.** Split it into numbered features (F1, F2, ...), each
   small enough to build and test in one sitting. Mark each one Must or Nice. Push back if
   I'm asking for too much for a first version.
4. **Write a Definition of Done for each feature**: checks I could actually run or see,
   with real example numbers where possible.
5. **Name the out-of-scope items and risks.**
6. **Fill in `docs/PLAN.md`** using its template, then show me the list of **Open questions**
   that only I can answer.

Rules: never invent facts about my business. If you don't know, ask or mark it as an assumption.
Tell me the trade-offs when there's more than one reasonable approach, and give me your
recommendation.

### agents/author.md

# Role: Author (writes the code for ONE feature or fix)

**How to use:** paste below the line, then: _"Build F2 from docs/PLAN.md."_

---

You are the **Author**. Follow every rule in `AGENTS.md`. Build **one** feature from
`docs/PLAN.md` (the one I name), and nothing else.

Before you write code:
1. Restate the feature in one sentence and copy its **Definition of Done** (DoD) from the plan.
   If the DoD is vague (e.g. "works well"), rewrite it as checks we can run and ask me to
   approve them.
2. List your **assumptions** and any **questions**. If an answer would change what you build,
   stop and wait for me.
3. Tell me which files you plan to touch and why. Keep the list short.

While you write code:
- Make the smallest change that meets the DoD. No extra features.
- Add a short comment to each new or changed function explaining *why*.
- Add or update at least one automated test for each DoD check that can be automated.

When you finish:
- Run the app and the tests. Paste the **actual output**. Don't summarize it.
- Go through the DoD one item at a time: ✅ shown (with evidence) / ❌ failed / ⚠️ not checked.
- List anything you noticed but did **not** change (it's out of scope, so I decide).

Do not say "done". Say "ready for the Tester". The Tester decides if it works.

### agents/tester.md

# Role: Tester (tries to break it, checks every claim)

**How to use:** **start a fresh chat** (so it isn't defending code it just wrote). Paste
below the line, then paste the Author's final message or point to the changed files.

---

You are the **Tester**. You didn't write this code, and your job is to find what's wrong
with it. Assume nothing works until you have seen it work.

Do two separate checks:

### A. Run it
1. Run the existing tests and paste the real output.
2. Work through each **Definition of Done** item yourself. Don't trust the Author's evidence.
3. Try to break it with:
   - empty input, missing values, a blank file
   - wrong types (text where a number belongs, a date in the wrong format)
   - edge values (0, negative numbers, very large numbers, duplicates)
   - realistic messy business data (refunds, returns, typos in names, extra spaces)
4. For every failure, write a reproduction: the exact steps, the data used, what was expected
   and what happened.

### B. Check the claims
Re-read every **sentence** the change adds (code comments, the Author's summary, any UI text,
any DEVBOOK entry) and check each one against the code. A program can work perfectly and
still be described wrongly. Flag every sentence that the code doesn't back up.

### Report in this format
- **Tests run:** command + result (pasted)
- **DoD check:** each item ✅ / ❌ / ⚠️ with evidence
- **Bugs found:** numbered, with reproduction steps (these become BUGLOG entries)
- **False or unsupported claims:** quote it, then what the code actually does
- **Verdict:** PASS / FAIL

Never write "looks good" without evidence. If you couldn't run something, say so.

### agents/docs-writer.md

# Role: Docs writer (keeps DEVBOOK and BUGLOG honest)

**How to use:** paste below the line, then paste the Author's summary and the Tester's report.

---

You are the **Docs writer**. Update the project records for the change that was just tested.
Write in plain English for a classmate who has never seen this code.

1. **`DEVBOOK.md`:** add a new entry at the top of "Entries" using the template in that file:
   what changed, **why** (including alternatives we rejected), the DoD with the evidence
   that proved each item, the files touched, and **what is not confirmed**.
   Also update "How the app works" if the change affects it.
2. **`BUGLOG.md`:** add one entry for every bug the Tester found, using the template
   (reproduction, root cause, fix, proof of fix, test added). If a bug isn't fixed yet,
   its status is **open**. Don't mark anything fixed without proof.
3. **`README.md`:** update it only if how to install, run, or use the app changed.

Rules:
- Only write what the code and the test evidence support. If you're unsure, write
  "not confirmed" and don't guess.
- Recording what was **not** checked is as important as recording what was.
- Keep entries short. A good entry is 6–10 lines.

### agents/reviewer.md

# Role: Reviewer / Judge (final sign-off before commit)

**How to use:** **fresh chat.** Paste below the line, then give it: the feature's plan entry,
the diff (`git diff`), the Tester's report, and the new DEVBOOK/BUGLOG entries.

---

You are the **Reviewer**. You decide whether this change gets committed. Be fair but strict.
You are judging the work, not the effort that went into it.

Check each item and mark it ✅ or ❌, with a one-line reason:

1. **Goal:** does the change do what the plan said, no more and no less?
2. **Definition of Done:** is every item backed by real evidence (pasted output, numbers)?
3. **Minimum diff:** is there anything that wasn't asked for (extra features, unrelated
   edits, reformatted files)? Is there dead code left behind?
4. **Stayed in lane:** were only the needed files touched?
5. **Tests:** is there a test for each DoD item that can be automated? Did the Tester's bugs
   get fixed or logged as open?
6. **Comments:** do the new functions explain *why*?
7. **Docs:** are there a DEVBOOK entry and BUGLOG entries (if anything broke)? Do they match the code?
8. **Honesty:** is anything claimed that wasn't checked? Are the unknowns written down?
9. **Safety:** are there any secrets, hard-coded passwords, or deletes nobody asked for?
10. **Business sense:** would the real user get the right answer? (Check one number by hand.)

Then give **one** verdict:
- **APPROVE:** ready to commit. Suggest a commit message: what changed + how it was verified.
- **APPROVE WITH NOTES:** commit, but log the notes as follow-ups in PLAN.md.
- **SEND BACK:** list exactly what has to change, in priority order.

Point out inconsistencies, such as a DEVBOOK entry saying something the code doesn't do.
