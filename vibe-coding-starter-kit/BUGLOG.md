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

## Example entry (delete when you add your first real one)

### BUG-001 : Daily sales total counts refunds as sales
- **Found:** 2026-01-24, by Tester
- **What happened:** The dashboard showed $1,310.00 for Jan 22. The CSV adds up to $1,240.50.
- **How to reproduce:** 1) Load `sample_data/sales_jan.csv` 2) Open the Dashboard 3) Pick Jan 22
- **Root cause:** Refund rows have a negative `amount` and `type = "refund"`, but
  `daily_total()` used `abs(amount)`, so refunds were *added* to the total.
- **Fix:** `reports.py` `daily_total()` now sums the signed `amount`. The `abs()` is removed.
- **Proof of fix:** `pytest tests/test_reports.py::test_daily_total_with_refund` failed
  before (1310.00 ≠ 1240.50) and passes now.
- **Test added so it can't come back:** `test_daily_total_with_refund`
- **Status:** fixed
