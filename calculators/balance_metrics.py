"""资产负债表核心8指标计算器 + 衍生5指标"""

import pandas as pd

from calculators.utils import safe_get
from config import METRIC_FORMULAS, DERIVED_BALANCE_METRIC_FORMULAS, UNIT_SCALE


def calculate_balance_metrics(
    raw_df: pd.DataFrame,
    report_date: str,
    report_type: str = "资产负债表",
) -> dict[str, float]:
    """
    计算资产负债表8个核心指标 + 5个派生指标，返回 {指标名: 亿元}。

    Args:
        raw_df: AKShare 原始宽表（元为单位）
        report_date: 如 "2024-12-31 00:00:00"
        report_type: 固定为 "资产负债表"

    Returns:
        dict: 指标名 -> 亿元值
    """
    # ── Step 1: 计算8个基础指标 ──────────────────────────────────────
    results: dict[str, float] = {}
    for metric_name, formula in METRIC_FORMULAS.items():
        if formula["report_type"] != report_type:
            continue

        total = 0.0
        for comp in formula["components"]:
            field = comp["field"]
            sign = comp["sign"]
            default = comp.get("default", None)

            val = safe_get(
                raw_df,
                report_date=report_date,
                report_type=report_type,
                target_field=field,
                default=default,
            )
            total += sign * val

        results[metric_name] = total / UNIT_SCALE

    # ── Step 2: 计算派生指标 ─────────────────────────────────────────
    _compute_derived_balance_metrics(results)

    return results


def _compute_derived_balance_metrics(results: dict[str, float]) -> dict[str, float]:
    """
    基于已计算的8个基础指标，追加5个派生指标。
    修改并返回传入的 dict（就地修改）。
    """
    for metric_name, formula in DERIVED_BALANCE_METRIC_FORMULAS.items():
        total = 0.0
        for comp in formula["components"]:
            src_metric = comp["metric"]
            sign = comp["sign"]
            total += sign * results.get(src_metric, 0.0)
        results[metric_name] = total
    return results

