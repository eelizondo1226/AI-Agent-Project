"""Checks for F6: product rank by revenue for the selected month."""

import pandas as pd
import pytest

from data_processing import (
    EMPTY_MONTH_MESSAGE,
    clean_retail_lines,
    filter_calendar_month,
    format_usd,
    load_retail_workbook,
    rank_products_by_quantity,
    rank_products_by_revenue,
    winning_products_by_revenue,
)


@pytest.fixture(scope="module")
def raw():
    # One read of the workbook. The January checks all use this file.
    return load_retail_workbook()


def _lines(rows):
    frame = pd.DataFrame(rows)
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"])
    return frame


def test_january_2011_top_product_by_revenue(raw):
    # Same cleaned United Kingdom lines as the unit ranking. January's
    # biggest earner is 85123A at $14,432.96.
    january = filter_calendar_month(clean_retail_lines(raw), 2011, 1)
    ranked = rank_products_by_revenue(january)
    winners = winning_products_by_revenue(ranked)

    assert len(winners) == 1
    assert winners.iloc[0]["StockCode"] == "85123A"
    assert winners.iloc[0]["Description"] == "WHITE HANGING HEART T-LIGHT HOLDER"
    assert winners.iloc[0]["Revenue"] == 14_432.96
    assert format_usd(winners.iloc[0]["Revenue"]) == "$14,432.96"
    assert all(isinstance(code, str) for code in ranked["StockCode"])
    assert ranked["StockCode"].astype(str).is_unique
    assert len(ranked.head(10)) == 10


def test_revenue_order_is_not_the_quantity_order(raw):
    # A high unit count is not the biggest earner. DOT is second by
    # revenue on 60 units. 17003 is third by units and outside the
    # revenue top 10.
    january = filter_calendar_month(clean_retail_lines(raw), 2011, 1)
    by_revenue = rank_products_by_revenue(january)
    by_quantity = rank_products_by_quantity(january)

    assert list(by_revenue["StockCode"].head(3)) == ["85123A", "DOT", "22423"]
    assert list(by_revenue["Revenue"].head(3)) == [14_432.96, 13_918.53, 7_524.80]
    assert by_revenue.iloc[1]["Description"] == "DOTCOM POSTAGE"
    assert list(by_quantity["StockCode"].head(3)) == ["85123A", "21108", "17003"]
    assert "17003" not in set(by_revenue["StockCode"].head(10))

    dot_units = january.loc[january["StockCode"].astype(str) == "DOT", "Quantity"].sum()
    assert int(dot_units) == 60

    # 17003 sold 3,181 units for $525.50, so it is not the revenue leader.
    purse = by_revenue.loc[by_revenue["StockCode"] == "17003"]
    purse_units = by_quantity.loc[by_quantity["StockCode"] == "17003"]
    assert len(purse) == 1
    assert purse.iloc[0]["Description"] == "BROCADE RING PURSE"
    assert purse.iloc[0]["Revenue"] == 525.50
    assert format_usd(purse.iloc[0]["Revenue"]) == "$525.50"
    assert int(purse_units.iloc[0]["Quantity"]) == 3_181
    assert by_revenue.iloc[0]["StockCode"] != "17003"


def test_february_2011_revenue_leader_is_not_the_quantity_leader(raw):
    # February's unit leader is 22053. Its revenue leader is postage,
    # which stays in the ranking: DOT, DOTCOM POSTAGE, $10,060.57.
    february = filter_calendar_month(clean_retail_lines(raw), 2011, 2)
    by_revenue = rank_products_by_revenue(february)
    by_quantity = rank_products_by_quantity(february)
    winner = winning_products_by_revenue(by_revenue)

    assert len(winner) == 1
    assert by_quantity.iloc[0]["StockCode"] == "22053"
    assert winner.iloc[0]["StockCode"] == "DOT"
    assert winner.iloc[0]["Description"] == "DOTCOM POSTAGE"
    assert winner.iloc[0]["Revenue"] == 10_060.57
    assert format_usd(winner.iloc[0]["Revenue"]) == "$10,060.57"
    assert winner.iloc[0]["StockCode"] != by_quantity.iloc[0]["StockCode"]


def test_cancelled_bulk_order_is_not_the_revenue_winner(raw):
    # Invoice 541431 and its cancellation net stock code 23166 to $0.
    # Positive quantities alone would rank that code first at $77,183.60.
    january = filter_calendar_month(clean_retail_lines(raw), 2011, 1)
    ranked = rank_products_by_revenue(january)
    cancelled = ranked.loc[ranked["StockCode"] == "23166"]
    positive_only = rank_products_by_revenue(january.loc[january["Quantity"] > 0])

    assert ranked.iloc[0]["StockCode"] != "23166"
    assert len(cancelled) == 1
    assert cancelled.iloc[0]["Revenue"] == 0.0
    assert positive_only.iloc[0]["StockCode"] == "23166"
    assert positive_only.iloc[0]["Revenue"] == 77_183.60


def test_tied_revenue_shows_both_winners():
    # A shared top revenue is not reduced to one code.
    lines = _lines(
        {
            "InvoiceNo": ["1", "2", "3"],
            "StockCode": ["B", "A", "C"],
            "Description": ["Beta", "Alpha", "Cee"],
            "Quantity": [2, 1, 1],
            "InvoiceDate": ["2011-03-01", "2011-03-02", "2011-03-03"],
            "UnitPrice": [5.0, 10.0, 3.0],
            "CustomerID": [1, 2, 3],
            "Country": ["United Kingdom", "United Kingdom", "United Kingdom"],
        }
    )
    ranked = rank_products_by_revenue(filter_calendar_month(lines, 2011, 3))
    winners = winning_products_by_revenue(ranked)

    assert set(winners["StockCode"]) == {"A", "B"}
    assert list(winners["Revenue"]) == [10.0, 10.0]
    assert list(ranked["StockCode"]) == ["A", "B", "C"]


def test_empty_month_returns_no_rows_and_a_message():
    # A month with no cleaned lines does not raise.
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
    ranked = rank_products_by_revenue(february)

    assert february.empty
    assert ranked.empty
    assert list(ranked.columns) == ["StockCode", "Description", "Revenue"]
    assert winning_products_by_revenue(ranked).empty
    assert EMPTY_MONTH_MESSAGE == "No cleaned United Kingdom sales in this month."
