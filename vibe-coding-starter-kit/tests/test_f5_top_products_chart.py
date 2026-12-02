"""Checks for F5: bar chart of the F2 top 10 products by quantity."""

import pandas as pd
import pytest

from data_processing import (
    clean_retail_lines,
    filter_calendar_month,
    load_retail_workbook,
    rank_products_by_quantity,
    top_products_bar,
)


@pytest.fixture(scope="module")
def raw():
    # One read of the workbook. The January check uses this file.
    return load_retail_workbook()


def _lines(rows):
    frame = pd.DataFrame(rows)
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"])
    return frame


def _bar(figure):
    # One trace, in the locked category order, so "first bar" is index 0.
    assert len(figure.data) == 1
    return figure.data[0]


def test_chart_uses_the_f2_top_10_in_rank_order():
    # The bars are the ranking's first 10 rows, not an alphabetical axis.
    lines = _lines(
        {
            "InvoiceNo": [str(i) for i in range(12)],
            "StockCode": [f"P{i:02d}" for i in range(12)],
            "Description": [f"Item {i}" for i in range(12)],
            "Quantity": [i + 1 for i in range(12)],
            "InvoiceDate": ["2011-04-01"] * 12,
            "UnitPrice": [1.0] * 12,
            "CustomerID": [1] * 12,
            "Country": ["United Kingdom"] * 12,
        }
    )
    ranked = rank_products_by_quantity(filter_calendar_month(lines, 2011, 4))
    figure = top_products_bar(ranked)
    bar = _bar(figure)
    top10 = ranked.head(10)

    assert list(bar.x) == top10["StockCode"].astype(str).tolist()
    assert [int(quantity) for quantity in bar.y] == [
        int(quantity) for quantity in top10["Quantity"]
    ]
    # Numeric-looking codes must stay categories, or the first bar moves.
    assert figure.layout.xaxis.type == "category"
    assert list(figure.layout.xaxis.categoryarray) == list(bar.x)
    assert bar.x[0] == "P11"
    assert int(bar.y[0]) == 12
    assert len(bar.x) == 10


def test_january_2011_first_bar_is_85123a_at_5230(raw):
    # DoD: January 2011's first bar is stock code 85123A at 5,230 units.
    cleaned = clean_retail_lines(raw)
    january = filter_calendar_month(cleaned, 2011, 1)
    ranked = rank_products_by_quantity(january)
    figure = top_products_bar(ranked)
    bar = _bar(figure)
    top10 = ranked.head(10)

    assert bar.x[0] == "85123A"
    assert int(bar.y[0]) == 5_230
    assert figure.layout.xaxis.type == "category"
    assert list(figure.layout.xaxis.categoryarray)[0] == "85123A"
    assert list(bar.x) == top10["StockCode"].astype(str).tolist()
    assert [int(quantity) for quantity in bar.y] == [
        int(quantity) for quantity in top10["Quantity"]
    ]
    assert len(bar.x) == 10


def test_empty_ranking_has_no_chart():
    # An empty month already shows a message. There is no bar chart to draw.
    lines = _lines(
        {
            "InvoiceNo": ["1"],
            "StockCode": ["A"],
            "Description": ["Alpha"],
            "Quantity": [2],
            "InvoiceDate": ["2011-01-15"],
            "UnitPrice": [1.0],
            "CustomerID": [1],
            "Country": ["United Kingdom"],
        }
    )
    february = filter_calendar_month(lines, 2011, 2)
    ranked = rank_products_by_quantity(february)
    assert ranked.empty
    assert top_products_bar(ranked) is None
