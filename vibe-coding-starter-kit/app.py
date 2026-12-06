"""Show the workbook check, the top product, the top customer, and revenue.

F2, F3, F4, and F6 use the same cleaned United Kingdom lines and the same
selected month. Cancellations stay in those lines as negative quantities,
so they reduce units and revenue. F3 leaves out lines with no customer
id and says how many were left out. Revenue still counts those lines.
The product section also charts that month's top 10 by units, in the same
order as the unit table. A second product table ranks those stock codes
by revenue, so the biggest earner is not assumed to be the top seller.

The page is laid out as a store dashboard. The calculations are unchanged;
color, type, and cards only make the same answers easier to scan.
"""

import html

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
    rank_products_by_revenue,
    top_products_bar,
    winning_customers,
    winning_products,
    winning_products_by_revenue,
)

# Display names only. The select box still uses 2010-12 style labels so the
# month control stays the same list the rankings were checked against.
MONTH_NAMES = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)


@st.cache_data
def load_raw_once():
    """Read the workbook once per session.

    The file has about half a million rows, so reading it again on every
    click would make the page wait a long time.
    """
    return load_retail_workbook()


def apply_page_style():
    """Color, type, and card chrome for the dashboard.

    Streamlit's default page is a bare stack of text. This only changes
    how that stack is drawn. It does not touch the rankings.
    """
    st.html(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,560;9..144,640&family=Source+Sans+3:wght@400;600;700&display=swap');

          .stApp {
            background:
              radial-gradient(900px 420px at -10% -20%, rgba(196, 92, 38, 0.16), transparent 60%),
              radial-gradient(800px 380px at 110% -10%, rgba(30, 90, 74, 0.14), transparent 55%),
              #f6f1e8;
            color: #241c16;
          }
          .block-container {
            max-width: 1180px;
            padding-top: 1.6rem;
            padding-bottom: 3rem;
          }
          html, body, [class*="css"] {
            font-family: "Source Sans 3", "Segoe UI", sans-serif;
          }
          h1, h2, h3, .hero h1, .spot h3 {
            font-family: Fraunces, Palatino, "Palatino Linotype", Georgia, serif;
            letter-spacing: -0.02em;
          }
          [data-testid="stSidebar"] {
            background: #1c3a34;
            border-right: 0;
          }
          [data-testid="stSidebar"] h3,
          [data-testid="stSidebar"] label,
          [data-testid="stSidebar"] p,
          [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
          [data-testid="stSidebar"] [data-testid="stIconMaterial"] {
            color: #f4efe6 !important;
          }
          /* The closed month box is light, so its text has to stay dark.
             The sidebar rule above would paint it cream-on-cream. */
          [data-testid="stSidebar"] [data-testid="stSelectbox"] input {
            color: #241c16 !important;
            -webkit-text-fill-color: #241c16 !important;
            caret-color: #241c16;
          }
          [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div {
            background: #fffdf8;
            border-color: transparent;
          }

          .hero {
            display: flex;
            justify-content: space-between;
            gap: 24px;
            align-items: flex-end;
            padding: 8px 4px 22px;
            border-bottom: 1px solid rgba(36, 28, 22, 0.12);
            margin-bottom: 22px;
          }
          .eyebrow {
            margin: 0 0 8px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.16em;
            text-transform: uppercase;
            color: #c45c26;
          }
          .hero h1 {
            margin: 0;
            font-size: 3rem;
            line-height: 0.95;
            font-weight: 560;
            color: #1c3a34;
          }
          .lede {
            margin: 10px 0 0;
            max-width: 38rem;
            font-size: 1.05rem;
            color: #5c5148;
          }
          .hero-month {
            text-align: right;
            min-width: 11rem;
          }
          .hero-month .label {
            margin: 0;
            font-size: 0.75rem;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: #8a7b6e;
          }
          .hero-month .when {
            margin: 4px 0 0;
            font-family: Fraunces, Palatino, Georgia, serif;
            font-size: 1.7rem;
            color: #1c3a34;
          }

          div[data-testid="stMetric"] {
            background: #fffdf8;
            border: 1px solid #eadfce;
            border-radius: 18px;
            padding: 14px 16px 8px;
            box-shadow: 0 12px 28px rgba(60, 36, 14, 0.05);
          }
          div[data-testid="stMetric"] label {
            color: #6f6258 !important;
            font-weight: 600;
          }
          div[data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: #1c3a34;
            font-family: Fraunces, Palatino, Georgia, serif;
            font-size: 1.55rem !important;
            line-height: 1.15;
          }

          .spot-row {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 16px;
            margin: 8px 0 22px;
          }
          .spot {
            background: #fffdf8;
            border: 1px solid #eadfce;
            border-radius: 20px;
            padding: 18px 18px 14px;
            box-shadow: 0 14px 32px rgba(60, 36, 14, 0.05);
            min-height: 168px;
          }
          .spot.accent {
            background: #1c3a34;
            border-color: #1c3a34;
          }
          .spot-kicker {
            margin: 0;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: #c45c26;
          }
          .spot.accent .spot-kicker { color: #e7b089; }
          .spot h3 {
            margin: 6px 0 12px;
            font-size: 1.35rem;
            color: #241c16;
          }
          .spot.accent h3, .spot.accent .spot-code, .spot.accent .spot-name, .spot.accent .spot-note {
            color: #f6f1e8;
          }
          .spot-code {
            font-weight: 700;
            color: #1c3a34;
            font-size: 0.95rem;
          }
          .spot-name {
            color: #5c5148;
            margin: 2px 0 6px;
            line-height: 1.35;
          }
          .spot-value {
            font-family: Fraunces, Palatino, Georgia, serif;
            font-size: 1.55rem;
            color: #c45c26;
          }
          .spot.accent .spot-value { color: #f3d2b6; }
          .spot-note {
            margin: 10px 0 0;
            color: #6f6258;
            font-size: 0.92rem;
          }
          .section-label {
            margin: 8px 0 0;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: #8a7b6e;
          }
          .callout {
            background: #fff6ea;
            border: 1px solid #efd3b4;
            color: #6a3b16;
            border-radius: 14px;
            padding: 14px 16px;
            margin: 8px 0 16px;
          }
          .table-wrap {
            background: #fffdf8;
            border: 1px solid #eadfce;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 12px 28px rgba(60, 36, 14, 0.04);
          }
          .table-wrap table {
            width: 100%;
            border-collapse: collapse;
          }
          .table-wrap th {
            text-align: left;
            font-size: 0.72rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #8a7b6e;
            padding: 11px 12px;
            border-bottom: 1px solid #eadfce;
            background: #fbf7f1;
          }
          .table-wrap td {
            padding: 8px 12px;
            border-bottom: 1px solid #f3eadf;
            color: #241c16;
            vertical-align: top;
            line-height: 1.35;
          }
          .table-wrap td:first-child {
            font-weight: 700;
            white-space: nowrap;
            color: #1c3a34;
          }
          .table-wrap td:last-child {
            white-space: nowrap;
            text-align: right;
            font-variant-numeric: tabular-nums;
          }
          .table-wrap tr:last-child td { border-bottom: 0; }
          @media (max-width: 900px) {
            .hero { flex-direction: column; align-items: flex-start; }
            .hero h1 { font-size: 2.3rem; }
            .hero-month { text-align: left; }
            .spot-row { grid-template-columns: 1fr; }
          }
        </style>
        """
    )


def pretty_month(year, month):
    """A spoken month name for the header. The data filter still uses numbers."""
    return f"{MONTH_NAMES[month - 1]} {year}"


def dress_bar(figure):
    """Color and spacing for the unit chart.

    The bars, their order, and the category axis stay as ranked. Replacing
    the x-axis dict would drop that lock, so only traces and surrounding
    layout are changed.
    """
    figure.update_traces(
        marker_color="#c45c26",
        marker_line_width=0,
        hovertemplate="%{x}<br>%{y:,} units<extra></extra>",
    )
    figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Source Sans 3, Segoe UI, sans-serif", color="#241c16", size=13),
        margin=dict(l=8, r=8, t=8, b=72),
        height=420,
        bargap=0.32,
    )
    # Angled ticks keep codes such as 85123A from sitting on top of each other.
    figure.update_xaxes(title_text="", showgrid=False, tickangle=-40, tickfont=dict(size=11))
    figure.update_yaxes(
        title_text="Units",
        gridcolor="#eadfce",
        zeroline=False,
    )
    return figure


def _product_bits(rows, value_column, value_text):
    bits = []
    for _, row in rows.iterrows():
        bits.append(
            "<div class='spot-item'>"
            f"<div class='spot-code'>Stock code {html.escape(str(row['StockCode']))}</div>"
            f"<div class='spot-name'>{html.escape(str(row['Description']))}</div>"
            f"<div class='spot-value'>{html.escape(value_text(row[value_column]))}</div>"
            "</div>"
        )
    return "".join(bits)


def html_table(frame, columns):
    """A wrapping table for the top 10 lists.

    Streamlit's data grid clips a long description when the column is
    narrow, which hid the revenue figures. This table keeps every value
    on the row and lets the name wrap.
    """
    head = "".join(f"<th>{html.escape(label)}</th>" for _, label in columns)
    body = []
    for _, row in frame.iterrows():
        cells = "".join(
            f"<td>{html.escape(str(row[key]))}</td>" for key, _ in columns
        )
        body.append(f"<tr>{cells}</tr>")
    return (
        "<div class='table-wrap'><table>"
        f"<thead><tr>{head}</tr></thead>"
        f"<tbody>{''.join(body)}</tbody>"
        "</table></div>"
    )


def render_spotlights(products, by_revenue, customers, left_out, empty_customers_message):
    """Three answer cards for the month: units, revenue, and the buyer.

    Every tied winner is listed. A single headline would hide the rest,
    which is the same rule the plain text page used.
    """
    if products is None:
        product_body = f"<p class='spot-note'>{html.escape(EMPTY_MONTH_MESSAGE)}</p>"
    else:
        product_body = _product_bits(
            products,
            "Quantity",
            lambda quantity: f"{int(quantity):,} units",
        )

    if by_revenue is None:
        revenue_body = f"<p class='spot-note'>{html.escape(EMPTY_MONTH_MESSAGE)}</p>"
    else:
        revenue_body = _product_bits(
            by_revenue,
            "Revenue",
            format_usd,
        )

    if empty_customers_message:
        customer_body = f"<p class='spot-note'>{html.escape(empty_customers_message)}</p>"
    else:
        lines = []
        for _, row in customers.iterrows():
            lines.append(
                "<div class='spot-item'>"
                f"<div class='spot-code'>Customer {int(row['CustomerID'])}</div>"
                f"<div class='spot-value'>{int(row['Quantity']):,} units</div>"
                "</div>"
            )
        customer_body = "".join(lines)

    note = f"<p class='spot-note'>Lines with no customer id left out: {left_out:,}</p>"
    st.html(
        "<div class='spot-row'>"
        "<article class='spot'>"
        "<p class='spot-kicker'>Most units</p>"
        "<h3>Most popular product</h3>"
        f"{product_body}"
        "</article>"
        "<article class='spot accent'>"
        "<p class='spot-kicker'>Most revenue</p>"
        "<h3>Biggest earner</h3>"
        f"{revenue_body}"
        "</article>"
        "<article class='spot'>"
        "<p class='spot-kicker'>Most units bought</p>"
        "<h3>Top customer</h3>"
        f"{customer_body}{note}"
        "</article>"
        "</div>"
    )


st.set_page_config(
    page_title="UK retail month",
    page_icon=":material/storefront:",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_page_style()

raw = load_raw_once()
cleaned = clean_retail_lines(raw)
uk_rows = int((raw["Country"] == "United Kingdom").sum())

with st.sidebar:
    st.markdown("### This month")
    # January 2011 is the month the plan uses to check the ranking, so the
    # control opens there. Every month from 2010-12 through 2011-12 is listed.
    month_labels = [month_label(year, month) for year, month in MONTH_OPTIONS]
    selected = st.selectbox("Month", month_labels, index=month_labels.index("2011-01"))
    st.caption(
        "Cancellations stay in as negative quantities, so they reduce units "
        "and revenue. Lines with no customer id are left out of the customer "
        "ranking only."
    )
    st.caption(
        f"Workbook span: {raw['InvoiceDate'].min().strftime('%Y-%m-%d %H:%M')}"
        f" to {raw['InvoiceDate'].max().strftime('%Y-%m-%d %H:%M')}."
    )

year, month = MONTH_OPTIONS[month_labels.index(selected)]
# One month slice feeds both rankings, so the product and the customer
# answers cannot drift onto different rows.
month_lines = filter_calendar_month(cleaned, year, month)
ranked = rank_products_by_quantity(month_lines)
by_revenue = rank_products_by_revenue(month_lines)
left_out = lines_without_customer_id(month_lines)
customers = rank_customers_by_quantity(month_lines)
revenue_text = (
    format_usd(month_revenue(month_lines)) if not month_lines.empty else "—"
)

st.html(
    "<header class='hero'>"
    "<div>"
    "<p class='eyebrow'>United Kingdom · Online retail</p>"
    "<h1>Retail workbook check</h1>"
    "<p class='lede'>One month of the store: what sold, who bought the most, "
    "and what the invoices added up to.</p>"
    "</div>"
    "<div class='hero-month'>"
    "<p class='label'>Selected month</p>"
    f"<p class='when'>{html.escape(pretty_month(year, month))}</p>"
    "</div>"
    "</header>"
)

stat_cols = st.columns(4)
stat_cols[0].metric("Rows in file", f"{len(raw):,}")
stat_cols[1].metric("United Kingdom rows", f"{uk_rows:,}")
stat_cols[2].metric("Rows kept after cleaning", f"{len(cleaned):,}")
stat_cols[3].metric("Revenue (USD)", revenue_text)

if month_lines.empty:
    st.html(f"<div class='callout'>{html.escape(EMPTY_MONTH_MESSAGE)}</div>")
    render_spotlights(None, None, None, left_out, EMPTY_MONTH_MESSAGE)
else:
    customer_message = None
    winners = None
    if customers.empty:
        customer_message = NO_CUSTOMER_MESSAGE
    else:
        winners = winning_customers(customers)
    render_spotlights(
        winning_products(ranked),
        winning_products_by_revenue(by_revenue),
        winners,
        left_out,
        customer_message,
    )

    st.html("<p class='section-label'>Top 10 by units</p>")
    # Same ten rows as the table below, before quantities are turned into
    # text. The chart needs the numbers, and the first bar is the first row.
    st.plotly_chart(dress_bar(top_products_bar(ranked)), width="stretch")

    unit_col, revenue_col = st.columns(2, gap="large")
    with unit_col:
        st.html("<p class='section-label'>Top 10 products by units</p>")
        top10 = ranked.head(10).loc[:, ["StockCode", "Description", "Quantity"]].copy()
        top10["Quantity"] = top10["Quantity"].map(lambda quantity: f"{int(quantity):,}")
        st.html(
            html_table(
                top10,
                (("StockCode", "Stock code"), ("Description", "Description"), ("Quantity", "Units")),
            )
        )
    with revenue_col:
        st.html("<p class='section-label'>Top 10 by revenue</p>")
        top10_revenue = by_revenue.head(10).loc[:, ["StockCode", "Description", "Revenue"]].copy()
        top10_revenue["Revenue"] = top10_revenue["Revenue"].map(format_usd)
        st.html(
            html_table(
                top10_revenue,
                (
                    ("StockCode", "Stock code"),
                    ("Description", "Description"),
                    ("Revenue", "Revenue"),
                ),
            )
        )

    st.html("<p class='section-label'>Top 10 customers by units</p>")
    if customers.empty:
        st.html(f"<div class='callout'>{html.escape(NO_CUSTOMER_MESSAGE)}</div>")
    else:
        top10_customers = customers.head(10).loc[:, ["CustomerID", "Quantity"]].copy()
        top10_customers["CustomerID"] = top10_customers["CustomerID"].map(
            lambda customer_id: str(int(customer_id))
        )
        top10_customers["Quantity"] = top10_customers["Quantity"].map(
            lambda quantity: f"{int(quantity):,}"
        )
        customer_col, _spacer = st.columns((1, 1), gap="large")
        with customer_col:
            st.html(
                html_table(
                    top10_customers,
                    (("CustomerID", "Customer"), ("Quantity", "Units")),
                )
            )
