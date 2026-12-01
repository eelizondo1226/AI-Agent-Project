"""Load and clean the retail workbook for the dashboard.

F1 only. Later features should total the rows from clean_retail_lines,
because cancellations are still in that result as negative quantities.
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
