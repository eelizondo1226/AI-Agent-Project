"""Checks for F4: revenue for the month selected on the dashboard."""

import pandas as pd
import pytest

from data_processing import (
    clean_retail_lines,
    filter_calendar_month,
    format_usd,
    load_retail_workbook,
    month_revenue,
)


@pytest.fixture(scope="module")
def raw():
    # One read of the workbook. The January checks all use this file.
    return load_retail_workbook()


def test_january_2011_revenue(raw):
    # DoD (a) and (b): sum of Quantity * UnitPrice on cleaned United
    # Kingdom lines, rounded to cents, is $434,308.30.
    january = filter_calendar_month(clean_retail_lines(raw), 2011, 1)
    revenue = month_revenue(january)

    assert revenue == 434_308.30
    assert format_usd(revenue) == "$434,308.30"


def test_cancellations_reduce_january_revenue(raw):
    # DoD (c): positive quantities alone sum to $561,289.98. Keeping the
    # cancellation lines is what produces $434,308.30.
    january = filter_calendar_month(clean_retail_lines(raw), 2011, 1)
    positive_only = january.loc[january["Quantity"] > 0]

    assert month_revenue(positive_only) == 561_289.98
    assert month_revenue(january) == 434_308.30
    assert month_revenue(january) < month_revenue(positive_only)
    assert format_usd(month_revenue(positive_only)) == "$561,289.98"


def test_empty_month_revenue_is_zero():
    # An empty month must not raise. The screen shows the empty message
    # instead of this zero.
    empty = pd.DataFrame(
        {
            "Quantity": pd.Series(dtype="int64"),
            "UnitPrice": pd.Series(dtype="float64"),
        }
    )
    assert month_revenue(empty) == 0.0
