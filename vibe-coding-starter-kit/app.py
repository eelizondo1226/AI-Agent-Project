"""Show the workbook check and the most popular product for one month.

F2 ranks cleaned United Kingdom lines by summed quantity. Cancellations
stay in those lines as negative quantities, so a cancelled bulk order
does not come out as the most popular product.
"""

import streamlit as st

from data_processing import (
    EMPTY_MONTH_MESSAGE,
    MONTH_OPTIONS,
    clean_retail_lines,
    filter_calendar_month,
    load_retail_workbook,
    month_label,
    rank_products_by_quantity,
    winning_products,
)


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

st.header("Most popular product")
# January 2011 is the month the plan uses to check the ranking, so the
# control opens there. Every month from 2010-12 through 2011-12 is listed.
month_labels = [month_label(year, month) for year, month in MONTH_OPTIONS]
selected = st.selectbox("Month", month_labels, index=month_labels.index("2011-01"))
year, month = MONTH_OPTIONS[month_labels.index(selected)]
ranked = rank_products_by_quantity(filter_calendar_month(cleaned, year, month))

if ranked.empty:
    st.write(EMPTY_MONTH_MESSAGE)
else:
    # Every tied winner is written out. A single max() would hide the rest.
    for _, row in winning_products(ranked).iterrows():
        st.write(
            f"Stock code {row['StockCode']}, "
            f"description {row['Description']}, "
            f"quantity {int(row['Quantity']):,}"
        )
    st.subheader("Top 10 by units")
    top10 = ranked.head(10).loc[:, ["StockCode", "Description", "Quantity"]].copy()
    top10["Quantity"] = top10["Quantity"].map(lambda quantity: f"{int(quantity):,}")
    st.dataframe(top10, hide_index=True)
