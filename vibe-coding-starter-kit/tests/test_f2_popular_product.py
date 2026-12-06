"""Checks for F2: most popular product in a selected month."""

import pandas as pd
import pytest

from data_processing import (
    EMPTY_MONTH_MESSAGE,
    MONTH_OPTIONS,
    clean_retail_lines,
    filter_calendar_month,
    load_retail_workbook,
    month_label,
    most_common_description,
    rank_products_by_quantity,
    winning_products,
)


@pytest.fixture(scope="module")
def raw():
    # One read of the workbook. The January checks all use this file.
    return load_retail_workbook()


def _lines(rows):
    frame = pd.DataFrame(rows)
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"])
    return frame


def test_month_control_covers_december_2010_through_december_2011():
    # DoD (a): the choices are the calendar months in the file's span.
    labels = [month_label(year, month) for year, month in MONTH_OPTIONS]
    assert labels[0] == "2010-12"
    assert labels[-1] == "2011-12"
    assert labels[1] == "2011-01"
    assert len(labels) == 13
    assert len(labels) == len(set(labels))


def test_january_2011_most_popular_product(raw):
    # DoD (c): United Kingdom, cleaned, January 2011, net quantity.
    cleaned = clean_retail_lines(raw)
    january = filter_calendar_month(cleaned, 2011, 1)
    ranked = rank_products_by_quantity(january)
    winners = winning_products(ranked)

    assert len(winners) == 1
    assert winners.iloc[0]["StockCode"] == "85123A"
    assert all(isinstance(code, str) for code in ranked["StockCode"])
    assert winners.iloc[0]["Description"] == "WHITE HANGING HEART T-LIGHT HOLDER"
    assert int(winners.iloc[0]["Quantity"]) == 5_230
    assert ranked["StockCode"].astype(str).is_unique
    assert len(ranked.head(10)) == 10


def test_cancelled_bulk_order_is_not_january_winner(raw):
    # DoD (e): invoice 541431 and its cancellation net stock code 23166 to 0.
    # Positive quantities alone would rank that code first at 74,215 units.
    cleaned = clean_retail_lines(raw)
    january = filter_calendar_month(cleaned, 2011, 1)
    ranked = rank_products_by_quantity(january)
    cancelled = ranked.loc[ranked["StockCode"].astype(str) == "23166"]

    assert str(ranked.iloc[0]["StockCode"]) != "23166"
    assert len(cancelled) == 1
    assert int(cancelled.iloc[0]["Quantity"]) == 0

    positive_only = rank_products_by_quantity(january.loc[january["Quantity"] > 0])
    assert str(positive_only.iloc[0]["StockCode"]) == "23166"
    assert int(positive_only.iloc[0]["Quantity"]) == 74_215


def test_tied_stock_codes_are_both_winners():
    # DoD (g): a shared top quantity is not reduced to one code.
    lines = _lines(
        {
            "InvoiceNo": ["1", "2", "3"],
            "StockCode": ["B", "A", "C"],
            "Description": ["Beta", "Alpha", "Cee"],
            "Quantity": [4, 4, 1],
            "InvoiceDate": ["2011-03-01", "2011-03-02", "2011-03-03"],
            "UnitPrice": [2.0, 2.0, 2.0],
            "CustomerID": [1, 2, 3],
            "Country": ["United Kingdom", "United Kingdom", "United Kingdom"],
        }
    )
    ranked = rank_products_by_quantity(filter_calendar_month(lines, 2011, 3))
    winners = winning_products(ranked)
    assert set(winners["StockCode"]) == {"A", "B"}
    assert list(winners["Quantity"]) == [4, 4]


def test_empty_month_returns_no_rows_and_a_message():
    # DoD (h): a month with no cleaned lines does not raise.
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
    assert february.empty
    assert ranked.empty
    assert winning_products(ranked).empty
    assert EMPTY_MONTH_MESSAGE == "No cleaned United Kingdom sales in this month."


def test_description_is_the_most_common_name_in_the_month():
    # The name shown is the most common description, not the first row.
    lines = _lines(
        {
            "InvoiceNo": ["1", "2", "3"],
            "StockCode": ["A", "A", "A"],
            "Description": ["OLD NAME", "WHITE LAMP", "WHITE LAMP"],
            "Quantity": [1, 1, 1],
            "InvoiceDate": ["2011-01-01", "2011-01-02", "2011-01-03"],
            "UnitPrice": [1.0, 1.0, 1.0],
            "CustomerID": [1, 1, 1],
            "Country": ["United Kingdom", "United Kingdom", "United Kingdom"],
        }
    )
    ranked = rank_products_by_quantity(lines)
    assert ranked.iloc[0]["Description"] == "WHITE LAMP"
    assert most_common_description(pd.Series(["B", "A", "A", "B"])) == "A"
