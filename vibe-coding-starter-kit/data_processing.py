"""Load, clean, and rank retail invoice lines for the dashboard.

F2 ranks the rows from clean_retail_lines. Cancellations stay in that
result as negative quantities, so they reduce a month's unit totals.
"""

from pathlib import Path

import pandas as pd

# The workbook ships next to this file. A fixed location keeps the tests
# pointed at the same file the plan's check numbers came from.
WORKBOOK_PATH = Path(__file__).resolve().parent / "Online Retail.xlsx"
SHEET_NAME = "Online Retail"
EXPECTED_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]


def load_retail_workbook(path=WORKBOOK_PATH):
    """Read every invoice line, including cancellations and other countries.

    Cleaning is separate so the raw row count and date range can be checked
    against the file before any rows are dropped.
    """
    return pd.read_excel(path, sheet_name=SHEET_NAME)


def clean_retail_lines(raw):
    """Keep United Kingdom lines that can be treated as sales.

    A blank description or a price of zero or less is not a product sale.
    Rows for other countries are left out because this store is the United
    Kingdom only. Negative quantities stay: those are cancellations and must
    reduce later totals.
    """
    description = raw["Description"].fillna("").astype(str).str.strip()
    keep = (
        (raw["Country"] == "United Kingdom")
        & (description != "")
        & (raw["UnitPrice"] > 0)
    )
    return raw.loc[keep].copy()


# The owner picks one calendar month. The file runs from December 2010
# through 9 December 2011, so the control lists every month in that span,
# including a month that might have no cleaned rows.
MONTH_OPTIONS = [(2010, 12)] + [(2011, month) for month in range(1, 13)]

# Shown instead of a ranking when the selected month has no cleaned lines.
# An empty max() would raise, and a blank page would look like a failure.
EMPTY_MONTH_MESSAGE = "No cleaned United Kingdom sales in this month."


def month_label(year, month):
    """Format a month the same way the plan names it, such as 2011-01."""
    return f"{year:04d}-{month:02d}"


def filter_calendar_month(lines, year, month):
    """Keep invoice lines from one calendar month.

    InvoiceDate includes a time of day. The month is the year and month of
    that timestamp, so a sale late on the last day stays in that month.
    """
    dates = lines["InvoiceDate"]
    keep = (dates.dt.year == int(year)) & (dates.dt.month == int(month))
    return lines.loc[keep].copy()


def most_common_description(descriptions):
    """Choose the product name to show for one stock code.

    Description wording can vary for the same StockCode. The most common
    non-blank name in the selected month is the one shown. If two names
    are equally common, the alphabetically first is used so row order
    cannot change the name.
    """
    text = descriptions.fillna("").astype(str).str.strip()
    text = text[text != ""]
    if text.empty:
        return ""
    counts = text.value_counts()
    best = counts.max()
    names = sorted(counts[counts == best].index)
    return names[0]


def rank_products_by_quantity(month_lines):
    """Rank stock codes by units sold in one already chosen month.

    Quantity is summed, so a cancellation (a negative quantity) reduces
    the total. Rows are grouped by StockCode because the description is
    not a stable product id. An empty month returns no rows, so the screen
    can show a message instead of failing on an empty total.
    """
    columns = ["StockCode", "Description", "Quantity"]
    if len(month_lines) == 0:
        return pd.DataFrame(columns=columns)

    totals = month_lines.groupby("StockCode", sort=False)["Quantity"].sum()
    names = month_lines.groupby("StockCode", sort=False)["Description"].agg(
        most_common_description
    )
    ranked = pd.DataFrame({"Description": names, "Quantity": totals}).reset_index()
    # Stock codes can be text or numbers. Sort on text so a tie has a
    # stable order without changing the code that is displayed.
    ranked["_sort_code"] = ranked["StockCode"].astype(str)
    ranked = ranked.sort_values(
        ["Quantity", "_sort_code"],
        ascending=[False, True],
        kind="mergesort",
    ).drop(columns="_sort_code")
    return ranked.loc[:, columns].reset_index(drop=True)


def winning_products(ranked):
    """Return every stock code tied for the most units.

    One winner is the usual case. When the top quantity is shared, every
    tied code is returned so the screen can show all of them.
    """
    if ranked.empty:
        return ranked.copy()
    top_quantity = ranked["Quantity"].max()
    return ranked.loc[ranked["Quantity"] == top_quantity].reset_index(drop=True)
