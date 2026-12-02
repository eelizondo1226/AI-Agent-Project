"""Show the workbook check, the top product, the top customer, and revenue.

F2, F3, and F4 use the same cleaned United Kingdom lines and the same
selected month. Cancellations stay in those lines as negative quantities,
so they reduce units and revenue. F3 leaves out lines with no customer
id and says how many were left out. Revenue still counts those lines.
The product section also charts that month's top 10, in the same order
as the table, so the first bar is the most popular stock code.
"""

import streamlit as st

from data_processing import (
    EMPTY_MONTH_MESSAGE,
    MONTH_OPTIONS,
    NO_CUSTOMER_MESSAGE,
    clean_retail_lines,
    filter_calendar_month,
    format_usd,
    lines_without_customer_id,
    load_retail_workbook,
    month_label,
    month_revenue,
    rank_customers_by_quantity,
    rank_products_by_quantity,
    top_products_bar,
    winning_customers,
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
# One month slice feeds both rankings, so the product and the customer
# answers cannot drift onto different rows.
month_lines = filter_calendar_month(cleaned, year, month)
ranked = rank_products_by_quantity(month_lines)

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
    # Same ten rows as the table below, before quantities are turned into
    # text. The chart needs the numbers, and the first bar is the first row.
    st.plotly_chart(top_products_bar(ranked), width="stretch")
    top10 = ranked.head(10).loc[:, ["StockCode", "Description", "Quantity"]].copy()
    top10["Quantity"] = top10["Quantity"].map(lambda quantity: f"{int(quantity):,}")
    st.dataframe(top10, hide_index=True)

st.header("Customer who bought the most units")
# Same cleaned lines and the same month as the product section above.
left_out = lines_without_customer_id(month_lines)
st.write(f"Lines with no customer id left out: {left_out:,}")
customers = rank_customers_by_quantity(month_lines)

if month_lines.empty:
    st.write(EMPTY_MONTH_MESSAGE)
elif customers.empty:
    st.write(NO_CUSTOMER_MESSAGE)
else:
    # Every tied winner is written out. A single max() would hide the rest.
    # int() keeps the id as a whole number; the column is numeric only
    # because blank customer ids exist elsewhere in the file.
    for _, row in winning_customers(customers).iterrows():
        st.write(
            f"Customer {int(row['CustomerID'])}, "
            f"quantity {int(row['Quantity']):,}"
        )
    st.subheader("Top 10 customers by units")
    top10_customers = customers.head(10).loc[:, ["CustomerID", "Quantity"]].copy()
    top10_customers["CustomerID"] = top10_customers["CustomerID"].map(
        lambda customer_id: str(int(customer_id))
    )
    top10_customers["Quantity"] = top10_customers["Quantity"].map(
        lambda quantity: f"{int(quantity):,}"
    )
    st.dataframe(top10_customers, hide_index=True)

st.header("Revenue")
# Same cleaned lines and the same month as the sections above. Negative
# quantities stay in the sum. Filtering to Quantity > 0 would show the
# larger figure the plan rejects ($561,289.98 for January 2011).
if month_lines.empty:
    st.write(EMPTY_MONTH_MESSAGE)
else:
    st.write(f"Revenue (USD): {format_usd(month_revenue(month_lines))}")
