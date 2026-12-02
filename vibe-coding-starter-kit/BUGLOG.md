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

### BUG-001 : Top 10 stock codes mix integers and text
- **Found:** 2026-12-01, by Reviewer
- **What happened:** January 2011's top 10 `StockCode` values are one object column: `85123A` and `85099B` are text, and the other eight are integers. PyArrow's first conversion raises `ArrowTypeError: Expected bytes, got a 'int' object`. Streamlit 1.67 catches that, turns the column into text, and the table still serializes.
- **How to reproduce:** 1) Rank cleaned United Kingdom lines for January 2011 by `StockCode` without casting the code to text. 2) Keep the ten largest quantities. 3) Pass that frame to `streamlit.dataframe_util.convert_pandas_df_to_arrow_bytes`. The log says serialization was unsuccessful, then the call returns bytes.
- **Root cause:** `read_excel` stores numeric-looking stock codes as Python ints and lettered codes as strings in the same column. Arrow has to choose one type for the column.
- **Fix:** `rank_products_by_quantity` in `data_processing.py` casts `StockCode` to text before grouping. The empty-month comments were also corrected: an empty quantity max returns `nan`, and grouping an empty frame returns an empty series.
- **Proof of fix:** On 2026-12-01 the uncast January top 10 logged the Arrow error and Streamlit's converter still returned 1,512 bytes. After the cast, the same helper converts the ranked frame on the first attempt. January has 2,571 stock codes either way, so the totals stay the same. `85123A` remains the winner at 5,230.
- **Test added so it can't come back:** `test_january_2011_most_popular_product` asserts every ranked `StockCode` is a string.
- **Status:** fixed
