"""Show that the workbook loaded and which rows the dashboard will use.

This screen is the F1 check. It does not rank products or customers.
"""

import streamlit as st

from data_processing import clean_retail_lines, load_retail_workbook


@st.cache_data
def load_raw_once():
    """Read the workbook once per session.

    The file has about half a million rows, so reading it again on every
    click would make the page wait a long time.
    """
    return load_retail_workbook()


raw = load_raw_once()
cleaned = clean_retail_lines(raw)
uk_rows = int((raw["Country"] == "United Kingdom").sum())

st.title("Retail workbook check")
st.write(f"Rows in file: {len(raw):,}")
st.write(
    "Earliest invoice: "
    f"{raw['InvoiceDate'].min().strftime('%Y-%m-%d %H:%M')}"
)
st.write(
    "Latest invoice: "
    f"{raw['InvoiceDate'].max().strftime('%Y-%m-%d %H:%M')}"
)
st.write(f"United Kingdom rows: {uk_rows:,}")
st.write(f"Rows kept after cleaning: {len(cleaned):,}")
