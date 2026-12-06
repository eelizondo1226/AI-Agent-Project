"""Load, clean, and rank retail invoice lines for the dashboard.

F2, F3, F4, and F6 all use the rows from clean_retail_lines. Cancellations
stay in that result as negative quantities, so they reduce a month's unit
totals and its revenue. F3 leaves out lines with no CustomerID; F2, F4,
and F6 still count them. F6 ranks the same stock codes as F2, by revenue
instead of units, so a high unit count is not treated as the biggest earner.
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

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

# Shown when the selected month has no cleaned lines. The page writes this
# instead of a ranking. An empty quantity max returns nan, and grouping an
# empty frame returns an empty series, so the ranking functions return a
# zero-row table before either call.
EMPTY_MONTH_MESSAGE = "No cleaned United Kingdom sales in this month."

# Shown when the month has cleaned lines but none of them name a customer.
# Those lines are counted and left out of the customer ranking.
NO_CUSTOMER_MESSAGE = "No identified customers in this month."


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
    not a stable product id. An empty month returns a zero-row table with
    the ranking columns, so the screen can show a message.
    """
    columns = ["StockCode", "Description", "Quantity"]
    if len(month_lines) == 0:
        return pd.DataFrame(columns=columns)

    # The workbook stores some codes as numbers (23166) and some as text
    # (85123A). PyArrow rejects that mix on the first conversion. Streamlit
    # 1.67 then turns the column into text and the table still appears.
    # Casting first skips that retry, and the code on screen is the code
    # that was ranked.
    codes = month_lines["StockCode"].astype(str)
    grouped = month_lines.assign(StockCode=codes)
    totals = grouped.groupby("StockCode", sort=False)["Quantity"].sum()
    names = grouped.groupby("StockCode", sort=False)["Description"].agg(
        most_common_description
    )
    ranked = pd.DataFrame({"Description": names, "Quantity": totals}).reset_index()
    ranked = ranked.sort_values(
        ["Quantity", "StockCode"],
        ascending=[False, True],
        kind="mergesort",
    )
    return ranked.loc[:, columns].reset_index(drop=True)


def top_products_bar(ranked):
    """Bar chart of the same top 10 stock codes the table lists.

    The ranking is already sorted with the most units first. Many stock
    codes look like numbers, and Plotly then draws a linear axis, which
    drops codes such as 85123A and does not put the top code first. The
    axis is forced to categories in this table's order. Units are whole
    numbers, matching the table. An empty ranking returns None so the
    screen can keep its empty-month message instead of drawing no bars.
    """
    top10 = ranked.head(10)
    if top10.empty:
        return None

    codes = top10["StockCode"].astype(str).tolist()
    quantities = [int(quantity) for quantity in top10["Quantity"]]
    figure = go.Figure(data=[go.Bar(x=codes, y=quantities)])
    figure.update_layout(
        xaxis_title="Stock code",
        yaxis_title="Quantity",
        xaxis={
            "type": "category",
            "categoryorder": "array",
            "categoryarray": codes,
        },
    )
    return figure


def rank_products_by_revenue(month_lines):
    """Rank stock codes by revenue in one already chosen month.

    Revenue is the sum of Quantity * UnitPrice on the same cleaned lines
    as the unit ranking. A cancellation reduces that sum. Postage codes
    such as DOT stay in, because every stock code on those lines is ranked.
    The order can differ from the unit ranking: a cheap item can sell many
    units and still earn less than a lower-volume code. Grouped by
    StockCode, because the description is not a stable product id. Each
    total is rounded to cents. An empty month returns a zero-row table so
    the screen can show a message.
    """
    columns = ["StockCode", "Description", "Revenue"]
    if len(month_lines) == 0:
        return pd.DataFrame(columns=columns)

    # Same text cast as the unit ranking. The file mixes numeric codes
    # such as 22423 with lettered codes such as 85123A.
    codes = month_lines["StockCode"].astype(str)
    grouped = month_lines.assign(StockCode=codes)
    line_revenue = grouped["Quantity"] * grouped["UnitPrice"]
    totals = line_revenue.groupby(grouped["StockCode"], sort=False).sum()
    names = grouped.groupby("StockCode", sort=False)["Description"].agg(
        most_common_description
    )
    ranked = pd.DataFrame(
        {
            "Description": names,
            "Revenue": totals.map(lambda value: round(float(value), 2)),
        }
    ).reset_index()
    ranked = ranked.sort_values(
        ["Revenue", "StockCode"],
        ascending=[False, True],
        kind="mergesort",
    )
    return ranked.loc[:, columns].reset_index(drop=True)


def winning_products_by_revenue(ranked):
    """Return every stock code tied for the most revenue.

    One winner is the usual case. When the top revenue is shared, every
    tied code is returned so the screen can show all of them.
    """
    if ranked.empty:
        return ranked.copy()
    top_revenue = ranked["Revenue"].max()
    return ranked.loc[ranked["Revenue"] == top_revenue].reset_index(drop=True)


def winning_products(ranked):
    """Return every stock code tied for the most units.

    One winner is the usual case. When the top quantity is shared, every
    tied code is returned so the screen can show all of them.
    """
    if ranked.empty:
        return ranked.copy()
    top_quantity = ranked["Quantity"].max()
    return ranked.loc[ranked["Quantity"] == top_quantity].reset_index(drop=True)


def lines_without_customer_id(month_lines):
    """Count cleaned lines that cannot be assigned to a customer.

    CustomerID is blank on those lines. The product ranking still uses
    them, but adding them to a customer total would invent a buyer. The
    screen states this count for the selected month.
    """
    if len(month_lines) == 0:
        return 0
    return int(month_lines["CustomerID"].isna().sum())


def rank_customers_by_quantity(month_lines):
    """Rank identified customers by units bought in one already chosen month.

    Quantity is summed, so a cancellation (a negative quantity) reduces
    that customer's total. Lines with no CustomerID are left out. The id
    is stored as an integer: the workbook column is numeric only because
    some rows are blank, and the screen must not show a trailing .0.
    An empty set of identified customers returns a zero-row table.
    """
    columns = ["CustomerID", "Quantity"]
    if len(month_lines) == 0:
        return pd.DataFrame(columns=columns)

    identified = month_lines.loc[month_lines["CustomerID"].notna()].copy()
    if identified.empty:
        return pd.DataFrame(columns=columns)

    # astype(int) drops the .0 that a float column would show. Blank ids
    # were removed first; a blank cannot be cast to an integer.
    identified["CustomerID"] = identified["CustomerID"].astype(int)
    totals = identified.groupby("CustomerID", sort=False)["Quantity"].sum()
    ranked = totals.reset_index()
    ranked = ranked.sort_values(
        ["Quantity", "CustomerID"],
        ascending=[False, True],
        kind="mergesort",
    )
    return ranked.loc[:, columns].reset_index(drop=True)


def month_revenue(month_lines):
    """Sum Quantity * UnitPrice for one already chosen month.

    The lines are the same cleaned United Kingdom rows the product ranking
    uses. A cancellation is a negative quantity, so it reduces the total.
    Dropping those lines would report a larger business than the store
    took in. An empty month sums to 0. Prices are floats, so the result
    is rounded to cents before anyone compares or displays it.
    """
    if len(month_lines) == 0:
        return 0.0
    total = (month_lines["Quantity"] * month_lines["UnitPrice"]).sum()
    return round(float(total), 2)


def format_usd(amount):
    """Show a revenue figure as USD with a dollar sign and two decimals.

    The workbook has no currency column. USD is the label chosen for this
    dashboard, and the screen must show cents, such as $434,308.30.
    """
    return f"${float(amount):,.2f}"


def winning_customers(ranked):
    """Return every customer tied for the most units.

    One winner is the usual case. When the top quantity is shared, every
    tied customer is returned so the screen can show all of them.
    """
    if ranked.empty:
        return ranked.copy()
    top_quantity = ranked["Quantity"].max()
    return ranked.loc[ranked["Quantity"] == top_quantity].reset_index(drop=True)
