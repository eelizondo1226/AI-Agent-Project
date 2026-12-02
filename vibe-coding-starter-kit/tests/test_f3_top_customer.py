"""Checks for F3: the customer who bought the most units in a selected month."""

import pandas as pd
import pytest

from data_processing import (
    EMPTY_MONTH_MESSAGE,
    NO_CUSTOMER_MESSAGE,
    clean_retail_lines,
    filter_calendar_month,
    lines_without_customer_id,
    load_retail_workbook,
    rank_customers_by_quantity,
    winning_customers,
)


@pytest.fixture(scope="module")
def raw():
    # One read of the workbook. The January checks all use this file.
    return load_retail_workbook()


def _lines(rows):
    frame = pd.DataFrame(rows)
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"])
    return frame


def test_january_2011_top_customer(raw):
    # DoD (b): United Kingdom, cleaned, January 2011, net quantity.
    # The id is an integer, not a float such as 15749.0.
    cleaned = clean_retail_lines(raw)
    january = filter_calendar_month(cleaned, 2011, 1)
    ranked = rank_customers_by_quantity(january)
    winners = winning_customers(ranked)

    assert len(winners) == 1
    customer_id = winners.iloc[0]["CustomerID"]
    assert int(customer_id) == 15_749
    assert not isinstance(customer_id, float)
    assert str(int(customer_id)) == "15749"
    assert int(winners.iloc[0]["Quantity"]) == 9_014
    assert ranked["CustomerID"].is_unique
    assert len(ranked.head(10)) == 10


def test_cancelled_jar_order_is_not_the_january_winner(raw):
    # DoD (c): customer 12346's United Kingdom January lines are the
    # +74,215 jar order and the matching cancellation, which net to 0.
    cleaned = clean_retail_lines(raw)
    january = filter_calendar_month(cleaned, 2011, 1)
    ranked = rank_customers_by_quantity(january)
    customer = ranked.loc[ranked["CustomerID"] == 12_346]

    assert int(ranked.iloc[0]["CustomerID"]) != 12_346
    assert len(customer) == 1
    assert int(customer.iloc[0]["Quantity"]) == 0

    identified = january.loc[january["CustomerID"].notna()].copy()
    identified["CustomerID"] = identified["CustomerID"].astype(int)
    jar = identified.loc[identified["CustomerID"] == 12_346, "Quantity"]
    assert int(jar[jar > 0].sum()) == 74_215
    assert int(jar[jar < 0].sum()) == -74_215


def test_all_country_bulk_buyer_is_not_the_uk_winner(raw):
    # DoD (c): 20,300 is customer 14646's all-country January total.
    # This dashboard keeps United Kingdom lines only, so that customer
    # is not first.
    description = raw["Description"].fillna("").astype(str).str.strip()
    priced = raw.loc[(description != "") & (raw["UnitPrice"] > 0)]
    january_all = filter_calendar_month(priced, 2011, 1)
    identified = january_all.loc[january_all["CustomerID"].notna()].copy()
    identified["CustomerID"] = identified["CustomerID"].astype(int)
    all_country = int(
        identified.loc[identified["CustomerID"] == 14_646, "Quantity"].sum()
    )
    assert all_country == 20_300

    january_uk = filter_calendar_month(clean_retail_lines(raw), 2011, 1)
    uk_identified = january_uk.loc[january_uk["CustomerID"].notna()].copy()
    uk_identified["CustomerID"] = uk_identified["CustomerID"].astype(int)
    uk_quantity = int(
        uk_identified.loc[uk_identified["CustomerID"] == 14_646, "Quantity"].sum()
    )
    # No cleaned United Kingdom lines, so this customer is absent from the ranking.
    assert uk_quantity == 0

    ranked = rank_customers_by_quantity(january_uk)
    assert int(ranked.iloc[0]["CustomerID"]) != 14_646
    assert 14_646 not in set(ranked["CustomerID"])


def test_january_lines_without_customer_id(raw):
    # DoD (e): blank customer ids are excluded, and January's count is 13,025.
    cleaned = clean_retail_lines(raw)
    january = filter_calendar_month(cleaned, 2011, 1)
    assert lines_without_customer_id(january) == 13_025
    assert january["CustomerID"].isna().sum() == 13_025


def test_blank_customer_id_is_left_out_of_the_ranking():
    # A line with no customer must not add units to anyone.
    lines = _lines(
        {
            "InvoiceNo": ["1", "2"],
            "StockCode": ["A", "B"],
            "Description": ["Alpha", "Beta"],
            "Quantity": [3, 100],
            "InvoiceDate": ["2011-01-01", "2011-01-02"],
            "UnitPrice": [1.0, 1.0],
            "CustomerID": [5, None],
            "Country": ["United Kingdom", "United Kingdom"],
        }
    )
    ranked = rank_customers_by_quantity(lines)
    assert list(ranked["CustomerID"]) == [5]
    assert int(ranked.iloc[0]["Quantity"]) == 3
    assert not isinstance(ranked.iloc[0]["CustomerID"], float)
    assert lines_without_customer_id(lines) == 1


def test_month_with_only_blank_customer_ids_ranks_nobody():
    # Cleaned lines can exist while every customer id is blank.
    lines = _lines(
        {
            "InvoiceNo": ["1"],
            "StockCode": ["A"],
            "Description": ["Alpha"],
            "Quantity": [8],
            "InvoiceDate": ["2011-04-01"],
            "UnitPrice": [1.0],
            "CustomerID": [None],
            "Country": ["United Kingdom"],
        }
    )
    april = filter_calendar_month(lines, 2011, 4)
    assert not april.empty
    assert rank_customers_by_quantity(april).empty
    assert lines_without_customer_id(april) == 1


def test_tied_customers_are_both_winners():
    # A shared top quantity is not reduced to one customer.
    lines = _lines(
        {
            "InvoiceNo": ["1", "2", "3"],
            "StockCode": ["A", "B", "C"],
            "Description": ["Alpha", "Beta", "Cee"],
            "Quantity": [4, 4, 1],
            "InvoiceDate": ["2011-03-01", "2011-03-02", "2011-03-03"],
            "UnitPrice": [2.0, 2.0, 2.0],
            "CustomerID": [20, 10, 30],
            "Country": ["United Kingdom", "United Kingdom", "United Kingdom"],
        }
    )
    ranked = rank_customers_by_quantity(filter_calendar_month(lines, 2011, 3))
    winners = winning_customers(ranked)
    assert set(winners["CustomerID"]) == {10, 20}
    assert list(winners["Quantity"]) == [4, 4]


def test_empty_month_has_no_customers_and_a_message():
    # A month with no cleaned lines does not raise, and the left-out count is 0.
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
    ranked = rank_customers_by_quantity(february)
    assert february.empty
    assert ranked.empty
    assert winning_customers(ranked).empty
    assert lines_without_customer_id(february) == 0
    assert EMPTY_MONTH_MESSAGE == "No cleaned United Kingdom sales in this month."
    assert NO_CUSTOMER_MESSAGE == "No identified customers in this month."
