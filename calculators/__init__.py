"""财务指标计算器包。

提供资产负债表和利润表核心指标的计算，支持 AKShare 字段缺失时的兜底(fallback)机制。
"""

from calculators.balance_metrics import calculate_balance_metrics
from calculators.derived_metrics import calculate_derived_metrics
from calculators.profit_metrics import calculate_profit_metrics
from calculators.utils import safe_get

__all__ = [
    "calculate_balance_metrics",
    "calculate_profit_metrics",
    "calculate_derived_metrics",
    "safe_get",
]
