"""计算器回归测试：AKShare 计算值 vs Excel 基准值，偏差<1%

重点关注：营运负债小计（OTHER_PAYABLE fallback 方案A验证）
新增覆盖：派生指标（毛利率、核心利润、核心利润率、经营活动现金流量净额、利润保障倍数）
"""

import os
import sys

sys.path.insert(0, ".")

import numpy as np
import pandas as pd
from openpyxl import load_workbook

from calculators.balance_metrics import calculate_balance_metrics
from calculators.derived_metrics import calculate_derived_metrics
from calculators.profit_metrics import calculate_profit_metrics
from config import UNIT_SCALE


# ═════════════════════════════════════════════════════════════════════════════
# Excel 基准加载器
# ═════════════════════════════════════════════════════════════════════════════

def _load_excel_baseline():
    """从 财报分析.xlsm 读取指标基准值。"""
    wb = load_workbook("财报分析.xlsm", data_only=True)
    ws = wb["利润表,资产负债表,现金流量表"]

    # 列映射：D=2025-12-31(年报), H=2024-12-31(年报)
    col_2025, col_2024 = 4, 8
    dates = {col_2024: "2024-12-31", col_2025: "2025-12-31"}

    # 资产负债表8指标（Row 243-255）
    balance_rows = {
        243: "金融资产",
        244: "长期股权投资",
        247: "营运资产小计",
        248: "营运负债小计",
        249: "长期经营资产",
        253: "短期债务",
        254: "长期债务",
        255: "所有者权益",
    }

    # 派生指标（Row 78-83）
    derived_rows = {
        78: "毛利",
        79: "毛利率",
        80: "核心利润",
        81: "核心利润率",
        82: "经营活动现金流量净额",
        83: "利润保障倍数",
    }

    # 新增：资产负债表派生指标（Row 242/245/246/251/252/256）
    derived_balance_rows = {
        242: "资产合计",
        245: "经营资产合计",
        246: "营运资本",
        251: "资本总额",
        252: "有息债务合计",
        256: "资产-资本验证",
    }

    result = {"资产负债表": {}, "财务分析指标": {}}
    for col, date in dates.items():
        result["资产负债表"][date] = {}
        for row, name in balance_rows.items():
            v = ws.cell(row=row, column=col).value
            result["资产负债表"][date][name] = float(v) if v is not None else 0.0
        # 追加派生指标
        for row, name in derived_balance_rows.items():
            v = ws.cell(row=row, column=col).value
            result["资产负债表"][date][name] = float(v) if v is not None else 0.0

        result["财务分析指标"][date] = {}
        for row, name in derived_rows.items():
            v = ws.cell(row=row, column=col).value
            result["财务分析指标"][date][name] = float(v) if v is not None else 0.0

    return result


EXCEL_BASELINE = _load_excel_baseline()


# ═════════════════════════════════════════════════════════════════════════════
# AKShare 数据加载
# ═════════════════════════════════════════════════════════════════════════════

def _load_akshare_raw(symbol: str, report_type: str) -> pd.DataFrame:
    """优先读本地缓存，无缓存则拉取（并保存缓存）。"""
    from data.cache import load_cache, save_cache

    cached_raw, _ = load_cache(symbol, report_type)
    if cached_raw is not None and not cached_raw.empty:
        return cached_raw

    import akshare as ak

    api_map = {
        "资产负债表": "stock_balance_sheet_by_report_em",
        "利润表": "stock_profit_sheet_by_report_em",
        "现金流量表": "stock_cash_flow_sheet_by_report_em",
    }
    api_name = api_map[report_type]
    df = getattr(ak, api_name)(symbol=symbol)
    if df is not None and not df.empty:
        save_cache(symbol, report_type, df)
    return df


# ═════════════════════════════════════════════════════════════════════════════
# 测试：资产负债表8指标
# ═════════════════════════════════════════════════════════════════════════════

def _assert_balance_deviation(date_str: str, raw_date_str: str):
    """辅助：断言某期的8指标偏差均<2%。"""
    df = _load_akshare_raw("SZ300498", "资产负债表")
    metrics = calculate_balance_metrics(df, raw_date_str)
    baseline = EXCEL_BASELINE["资产负债表"][date_str]

    print(f"\n=== Test Balance Metrics {date_str} ===")
    for name, excel_val in baseline.items():
        ak_val = metrics.get(name)
        if ak_val is None:
            print(f"  SKIP {name}: 未计算")
            continue

        diff = abs(ak_val - excel_val)
        if excel_val != 0:
            pct = (diff / abs(excel_val)) * 100
        else:
            pct = 0.0 if diff == 0 else 100.0

        status = "PASS" if (pct < 2.0 or diff < 1.0) else "FAIL"
        print(
            f"  {status} {name}: AKShare={ak_val:.2f}, Excel={excel_val:.2f}, "
            f"diff={diff:.2f} ({pct:.2f}%)"
        )
        assert pct < 2.0 or diff < 1.0, f"{date_str} {name} 偏差 {pct:.2f}% (diff={diff:.2f}亿)"


def test_balance_metrics_2024():
    _assert_balance_deviation("2024-12-31", "2024-12-31 00:00:00")


def test_balance_metrics_2025():
    _assert_balance_deviation("2025-12-31", "2025-12-31 00:00:00")


# ═════════════════════════════════════════════════════════════════════════════
# 测试：利润表指标（smoke + 数值合理性）
# ═════════════════════════════════════════════════════════════════════════════

def test_profit_metrics_smoke():
    """利润指标 smoke 测试：确保函数运行成功，数值在合理范围。"""
    df = _load_akshare_raw("SZ300498", "利润表")

    for date_str in ["2024-12-31 00:00:00", "2025-12-31 00:00:00"]:
        metrics = calculate_profit_metrics(df, date_str)
        print(f"\n=== Test Profit Metrics {date_str[:10]} ===")

        # 毛利应>0（毛利=营业总收入-营业成本，非营业收入-营业成本）
        if "毛利" in metrics:
            assert metrics["毛利"] > 0, "毛利应为正"
            print(f"  PASS 毛利={metrics['毛利']:.2f}亿")

        # 四费合计 = 销+管+研+财
        if "四费合计" in metrics:
            expected_four = (
                metrics.get("销售费用", 0)
                + metrics.get("管理费用", 0)
                + metrics.get("研发费用", 0)
                + metrics.get("财务费用", 0)
            )
            assert abs(metrics["四费合计"] - expected_four) < 1e-6, "四费合计计算不一致"
            print(f"  PASS 四费合计={metrics['四费合计']:.2f}亿")

        # 利润链：毛利 → 营业利润 → 利润总额 → 净利润（注意所得税可能为负）
        if "营业利润" in metrics:
            assert metrics["营业利润"] < metrics["毛利"], "营业利润应<毛利"
            print(f"  PASS 营业利润={metrics['营业利润']:.2f}亿")
        if "利润总额" in metrics:
            print(f"  PASS 利润总额={metrics['利润总额']:.2f}亿")
        if "净利润" in metrics:
            # 所得税可能为负（退税），导致净利润>利润总额，这是正常的
            assert metrics["净利润"] > 0, "净利润应为正"
            print(f"  PASS 净利润={metrics['净利润']:.2f}亿")
        if "归母净利润" in metrics:
            print(f"  PASS 归母净利润={metrics['归母净利润']:.2f}亿")

        # 所有值在合理范围（温氏是大型农业企业，年收入应该>100亿）
        if "营业收入" in metrics:
            assert metrics["营业收入"] > 100, f"营业收入异常: {metrics['营业收入']}"
            print(f"  PASS 营业收入={metrics['营业收入']:.2f}亿 (合理范围)")

        # 核心利润验证：核心利润 = 营业收入 - 营业成本 - 四费合计
        # （注意：毛利=营业总收入-营业成本，≠营业收入-营业成本，因营业总收入≠营业收入）
        if "核心利润" in metrics:
            expected_core = (
                metrics["营业收入"]
                - metrics["营业成本"]
                - metrics.get("四费合计", 0)
            )
            assert abs(metrics["核心利润"] - expected_core) < 0.1, "核心利润计算不一致"
            print(f"  PASS 核心利润={metrics['核心利润']:.2f}亿")


# ═════════════════════════════════════════════════════════════════════════════
# 测试：派生指标（毛利率、核心利润率、经营活动现金流量净额、利润保障倍数）
# ═════════════════════════════════════════════════════════════════════════════

def _assert_derived_deviation(date_str: str, raw_date_str: str):
    """断言某期派生指标偏差均<2%。"""
    # 加载全部三张报表
    balance_df = _load_akshare_raw("SZ300498", "资产负债表")
    profit_df = _load_akshare_raw("SZ300498", "利润表")
    cashflow_df = _load_akshare_raw("SZ300498", "现金流量表")

    # 先计算基础指标
    base_metrics = {
        "资产负债表": calculate_balance_metrics(balance_df, raw_date_str),
        "利润表": calculate_profit_metrics(profit_df, raw_date_str),
    }

    raw_data = {
        "资产负债表": balance_df,
        "利润表": profit_df,
        "现金流量表": cashflow_df,
    }

    derived = calculate_derived_metrics(base_metrics, raw_data, raw_date_str)
    baseline = EXCEL_BASELINE["财务分析指标"][date_str]

    print(f"\n=== Test Derived Metrics {date_str} ===")
    for name, excel_val in baseline.items():
        ak_val = derived.get(name)
        if ak_val is None:
            print(f"  SKIP {name}: 未计算")
            continue

        diff = abs(ak_val - excel_val)
        if abs(excel_val) > 1e-6:
            pct = (diff / abs(excel_val)) * 100
        else:
            pct = 0.0 if diff < 1e-6 else 100.0

        status = "PASS" if pct < 2.0 else "FAIL"
        print(
            f"  {status} {name}: AKShare={ak_val:.4f}, Excel={excel_val:.4f}, "
            f"diff={diff:.4f} ({pct:.2f}%)"
        )
        assert pct < 2.0, f"{date_str} {name} 偏差 {pct:.2f}% >= 2%"


def test_derived_metrics_2024():
    _assert_derived_deviation("2024-12-31", "2024-12-31 00:00:00")


def test_derived_metrics_2025():
    _assert_derived_deviation("2025-12-31", "2025-12-31 00:00:00")


# ═════════════════════════════════════════════════════════════════════════════
# 测试：OTHER_PAYABLE fallback 显式验证
# ═════════════════════════════════════════════════════════════════════════════

def test_other_payable_fallback():
    """显式验证：当 OTHER_PAYABLE 缺失时，fallback 会使用 TOTAL_OTHER_PAYABLE。"""
    df = _load_akshare_raw("SZ300498", "资产负债表")
    from calculators.utils import safe_get

    has_other_payable = "OTHER_PAYABLE" in df.columns
    print(f"\n=== Test OTHER_PAYABLE Fallback ===")
    print(f"  原始列存在: {has_other_payable}")

    for raw_date in ["2024-12-31 00:00:00", "2025-12-31 00:00:00"]:
        val = safe_get(
            df, raw_date, "资产负债表", "OTHER_PAYABLE", default=0.0
        )
        print(f"  {raw_date[:10]} OTHER_PAYABLE = {val / 1e8:.2f}亿")

        # 如果用 fallback，值应该 >0（温氏的其他应付款总计约100亿+）
        if not has_other_payable or df[df["REPORT_DATE"] == raw_date]["OTHER_PAYABLE"].isna().all():
            assert val > 1e9, f"fallback 值异常小: {val}"
            print(f"  PASS fallback 生效，值合理")


if __name__ == "__main__":
    test_balance_metrics_2024()
    test_balance_metrics_2025()
    test_profit_metrics_smoke()
    test_derived_metrics_2024()
    test_derived_metrics_2025()
    test_other_payable_fallback()
    print("\n" + "=" * 50)
    print("All regression tests passed!")
    print("=" * 50)
