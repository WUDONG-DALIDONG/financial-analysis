"""派生指标计算器：支持除法比率和跨报表引用"""

import pandas as pd

from calculators.utils import safe_get
from config import DERIVED_METRIC_FORMULAS, UNIT_SCALE


def _get_metric_value(
    src: dict,
    base_metrics: dict[str, dict[str, float]],
    results: dict[str, float],
) -> float:
    """从 base_metrics 或已计算的 results 中获取指标值。"""
    rt = src["report_type"]
    metric = src["metric"]
    if rt in base_metrics and metric in base_metrics[rt]:
        return base_metrics[rt][metric]
    if metric in results:
        return results[metric]
    return 0.0


def calculate_derived_metrics(
    base_metrics: dict[str, dict[str, float]],
    raw_data: dict[str, pd.DataFrame],
    report_date: str,
) -> dict[str, float]:
    """
    计算派生指标（毛利率、核心利润率、利润保障倍数等）。

    Args:
        base_metrics: {报表类型: {指标名: 亿元值}}，来自基础指标计算结果
        raw_data: {报表类型: AKShare原始宽表}
        report_date: 报告期字符串，如 "2024-12-31 00:00:00"

    Returns:
        dict: 派生指标名 -> 值（比率返回原始小数，如 0.1743）
    """
    results: dict[str, float] = {}

    for metric_name, formula in DERIVED_METRIC_FORMULAS.items():
        mtype = formula["type"]

        if mtype == "direct_field":
            # 直接从原始宽表读取字段值
            rt = formula["report_type"]
            field = formula["field"]
            df = raw_data.get(rt)
            if df is not None:
                val = safe_get(
                    df,
                    report_date=report_date,
                    report_type=rt,
                    target_field=field,
                    default=0.0,
                )
                results[metric_name] = val / UNIT_SCALE
            else:
                results[metric_name] = 0.0

        elif mtype == "same_report_ratio":
            # 同报表比率：从 base_metrics 中取分子/分母
            rt = formula["report_type"]
            num_name = formula["numerator_metric"]
            den_name = formula["denominator_metric"]

            rt_metrics = base_metrics.get(rt, {})
            num = rt_metrics.get(num_name, 0.0)
            den = rt_metrics.get(den_name, 0.0)

            results[metric_name] = num / den if den != 0 else 0.0

        elif mtype == "cross_report_ratio":
            # 跨报表比率：分子分母可来自不同报表或已计算的派生指标
            numerator_src = formula["numerator"]
            denominator_src = formula["denominator"]

            num = _get_metric_value(numerator_src, base_metrics, results)
            den = _get_metric_value(denominator_src, base_metrics, results)

            results[metric_name] = num / den if den != 0 else 0.0

    return results
