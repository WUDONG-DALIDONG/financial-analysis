"""利润表核心指标计算器"""

import pandas as pd

from calculators.utils import safe_get
from config import PROFIT_METRIC_FORMULAS, UNIT_SCALE


def calculate_profit_metrics(
    raw_df: pd.DataFrame,
    report_date: str,
    report_type: str = "利润表",
) -> dict[str, float]:
    """
    计算利润表核心指标（毛利、营业利润、归母净利润等），返回 {指标名: 亿元}。

    Args:
        raw_df: AKShare 原始宽表（元为单位）
        report_date: 如 "2024-12-31 00:00:00"
        report_type: 固定为 "利润表"

    Returns:
        dict: 指标名 -> 亿元值
    """
    results: dict[str, float] = {}
    for metric_name, formula in PROFIT_METRIC_FORMULAS.items():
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

    return results
