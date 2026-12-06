"""Checks for F1: the workbook loads, and cleaning matches the plan."""

import pandas as pd
import pytest

from data_processing import (
    EXPECTED_COLUMNS,
    clean_retail_lines,
    load_retail_workbook,
)


@pytest.fixture(scope="module")
def raw():
    # One read of the workbook. The file is large, and each DoD check uses it.
    return load_retail_workbook()


def test_load_row_count_and_columns(raw):
    # DoD (a): the sheet is intact before any filtering.
    assert len(raw) == 541_909
    assert list(raw.columns) == EXPECTED_COLUMNS


def test_invoice_date_range(raw):
    # DoD (b): the first and last invoice timestamps in the whole file.
    assert raw["InvoiceDate"].min() == pd.Timestamp("2010-12-01 08:26:00")
    assert raw["InvoiceDate"].max() == pd.Timestamp("2011-12-09 12:50:00")


def test_uk_rows_kept_after_cleaning(raw):
    # DoD (c): United Kingdom count, then drop blank names and non-positive prices.
    uk_rows = int((raw["Country"] == "United Kingdom").sum())
    assert uk_rows == 495_478
    assert len(clean_retail_lines(raw)) == 492_979
