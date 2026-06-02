"""Integration tests: verify the complete data pipeline (full AKShare mode)."""

import os
import sys

os.environ["TQDM_DISABLE"] = "1"
os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"

import numpy as np
import pandas as pd

sys.path.insert(0, ".")

from config import REPORT_CONFIG
from data.fetcher import fetch_financial_report
from utils.symbol_mapper import get_name_by_symbol, get_symbol_by_name
from views.tables import render_tables


def test_symbol_mapping():
    print("=== Test 1: Stock symbol mapping ===")
    symbol = get_symbol_by_name("温氏股份")
    assert symbol == "SZ300498", f"Expected SZ300498, got {symbol}"

    name = get_name_by_symbol("SZ300498")
    assert name == "温氏股份", f"Expected '温氏股份', got '{name}'"
    print("  PASS: symbol mapping")


def test_data_fetch():
    print("=== Test 2: AKShare data fetching (full mode) ===")

    symbol = "SZ300498"
    for report_type in REPORT_CONFIG.keys():
        df, _, _ = fetch_financial_report(symbol, report_type, periods=8)

        assert isinstance(df, pd.DataFrame), f"{report_type} is not a DataFrame"
        assert not df.empty, f"{report_type} is empty"
        assert len(df.columns) >= 4, f"{report_type} has too few periods"

        # Verify column names are dates
        for col in df.columns:
            assert len(col) == 10 and col.count("-") == 2, f"Bad date format: {col}"

        # Verify unit scale (亿元 vs 元)
        numeric_vals = df.select_dtypes(include=["number"]).values.flatten()
        if len(numeric_vals) > 0:
            vmax = np.nanmax(np.abs(numeric_vals))
            assert vmax < 1e6, f"{report_type} values not in 亿元 scale: {vmax}"

        print(f"  PASS: {report_type} - {len(df)} fields x {len(df.columns)} periods")


def test_hide_empty_rows():
    print("=== Test 3: Hide empty rows ===")

    df_show, _, _ = fetch_financial_report("SZ300498", "利润表", periods=4, show_empty_rows=False)
    df_all, _, _ = fetch_financial_report("SZ300498", "利润表", periods=4, show_empty_rows=True)

    assert len(df_all) >= len(df_show), "Empty rows not properly hidden"
    assert not df_show.isna().all(axis=1).any(), "show_empty_rows should filter all-NaN rows"
    print(f"  PASS: 全部={len(df_all)} 行, 隐藏空行后={len(df_show)} 行")


def test_yoy_toggle():
    print("=== Test 4: YoY toggle ===")

    df_base, _, _ = fetch_financial_report("SZ300498", "利润表", periods=8, show_yoy=False)
    df_yoy, _, _ = fetch_financial_report("SZ300498", "利润表", periods=8, show_yoy=True)

    assert len(df_yoy) > len(df_base), "YoY columns should increase row count"
    yoy_cols = [r for r in df_yoy.index if "(YoY)" in r]
    assert len(yoy_cols) > 0, "No YoY columns found"
    print(f"  PASS: base={len(df_base)} rows, with YoY={len(df_yoy)} rows ({len(yoy_cols)} YoY fields)")


def test_views_compat():
    print("=== Test 5: View rendering compatibility ===")

    test_data = {}
    for report_type in REPORT_CONFIG.keys():
        df, _, _ = fetch_financial_report("SZ300498", report_type, periods=4)
        test_data[report_type] = df

    assert callable(render_tables), "render_tables is not callable"
    assert all(isinstance(v, pd.DataFrame) for v in test_data.values())
    print("  PASS: view rendering interface")


if __name__ == "__main__":
    test_symbol_mapping()
    test_data_fetch()
    test_hide_empty_rows()
    test_yoy_toggle()
    test_views_compat()

    print("\n" + "=" * 50)
    print("All integration tests passed!")
    print("=" * 50)
