# BUGLOG

Every bug we find goes here, even small ones, and even ones the AI caused.
Newest at the top. A bug isn't closed until the **Proof of fix** is filled in.

---

## Template

### BUG-### : <short name>
- **Found:** YYYY-MM-DD, by _(me / Tester / Reviewer / user)_
- **What happened:** _what you saw vs. what you expected; paste the exact error_
- **How to reproduce:** _numbered steps, with the data used_
- **Root cause:** _why it happened (not just where)_
- **Fix:** _what changed, which file(s)_
- **Proof of fix:** _the test or check that failed before and passes now_
- **Test added so it can't come back:** _test name, or "none, because ..."_
- **Status:** open / fixed / won't fix (why)

---

### BUG-004 : A text quantity or text price crashes the revenue sum
- **Found:** 2026-12-01, by Tester
- **What happened:** `month_revenue` on quantities `"10"` and `"5"` with prices `1.5` and `2.0` raises `TypeError: Can only string multiply by an integer.` Text prices `["1.50", "2"]` with numeric quantities raise `ValueError: could not convert string to float: '1.501.50...'`. January 2011 revenue was unaffected.
- **How to reproduce:** 1) Build a frame with `Quantity` `["10", "5"]` and `UnitPrice` `[1.5, 2.0]`. 2) Call `month_revenue`. 3) Repeat with numeric quantities and `UnitPrice` `["1.50", "2"]`.
- **Root cause:** The function multiplies the two columns. Pandas repeats a string when it is multiplied by a number, and a string can only be multiplied by an integer.
- **Fix:** none
- **Proof of fix:** none
- **Test added so it can't come back:** none, because the plan says to log a non-numeric quantity as won't-fix unless one shows up in the file
- **Status:** won't fix (the workbook `Quantity` column is `int64` and `UnitPrice` is `float64`)

### BUG-003 : A text quantity is summed by concatenation
- **Found:** 2026-12-01, by Tester
- **What happened:** Customer 1 with quantities `"10"` and `"5"` ranks at `"105"`, not 15. Quantity `"ten"` stays `"ten"`. The page then calls `int()` on that value, so `"105"` would display as 105 and `"ten"` would raise `ValueError: invalid literal for int() with base 10: 'ten'`.
- **How to reproduce:** 1) Build two lines for customer 1 dated 2011-01-01 and 2011-01-02 with `Quantity` `"10"` and `"5"`. 2) Call `rank_customers_by_quantity`. The quantity is the string `"105"`.
- **Root cause:** Pandas `sum` on text concatenates. The screen assumes the ranked quantity is a number.
- **Fix:** none
- **Proof of fix:** none
- **Test added so it can't come back:** none, because the plan says to log this as won't-fix unless a non-numeric quantity shows up
- **Status:** won't fix (the workbook `Quantity` column is `int64`; `docs/PLAN.md` says not to change this unless a non-numeric quantity appears)

### BUG-002 : A blank-string customer id crashes the ranking
- **Found:** 2026-12-01, by Tester
- **What happened:** A customer id of `""` was expected to be left out of the ranking, the same way a missing id is. Instead `rank_customers_by_quantity` raises `ValueError: invalid literal for int() with base 10: ''`. The same error happens for `"  "`, `"ABC"`, and `"15749.0"`. A frame with no `CustomerID` column raises `KeyError: 'CustomerID'`.
- **How to reproduce:** 1) Build two lines dated 2011-01-01: `CustomerID` `""` with quantity 10, and `CustomerID` 5 with quantity 1. 2) Call `rank_customers_by_quantity` on that frame.
- **Root cause:** The ranking drops missing values with `notna()` only, then casts the remaining ids to `int`. A blank string is not missing, so it is passed to the cast. The comment that says blank ids were removed first describes missing values, not a blank string.
- **Fix:** none
- **Proof of fix:** none
- **Test added so it can't come back:** none
- **Status:** open

### BUG-001 : Top 10 stock codes mix integers and text
- **Found:** 2026-12-01, by Reviewer
- **What happened:** January 2011's top 10 `StockCode` values are one object column: `85123A` and `85099B` are text, and the other eight are integers. PyArrow's first conversion raises `ArrowTypeError: Expected bytes, got a 'int' object`. Streamlit 1.67 catches that, turns the column into text, and the table still serializes.
- **How to reproduce:** 1) Rank cleaned United Kingdom lines for January 2011 by `StockCode` without casting the code to text. 2) Keep the ten largest quantities. 3) Pass that frame to `streamlit.dataframe_util.convert_pandas_df_to_arrow_bytes`. The log says serialization was unsuccessful, then the call returns bytes.
- **Root cause:** `read_excel` stores numeric-looking stock codes as Python ints and lettered codes as strings in the same column. Arrow has to choose one type for the column.
- **Fix:** `rank_products_by_quantity` in `data_processing.py` casts `StockCode` to text before grouping. The empty-month comments were also corrected: an empty quantity max returns `nan`, and grouping an empty frame returns an empty series.
- **Proof of fix:** On 2026-12-01 the uncast January top 10 logged the Arrow error and Streamlit's converter still returned 1,512 bytes. After the cast, the same helper converts the ranked frame on the first attempt. January has 2,571 stock codes either way, so the totals stay the same. `85123A` remains the winner at 5,230.
- **Test added so it can't come back:** `test_january_2011_most_popular_product` asserts every ranked `StockCode` is a string.
- **Status:** fixed
