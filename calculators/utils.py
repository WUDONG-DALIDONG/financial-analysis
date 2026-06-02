"""计算器工具函数：带 fallback 的字段取值"""

import logging
import re
from typing import Optional

import pandas as pd

from config import FIELD_PRIORITY_FALLBACKS

logger = logging.getLogger(__name__)

_FIELD_NAME_RE = re.compile(r"\b[A-Z][A-Z0-9_]*\b")


def _extract_field_names(expr: str) -> list[str]:
    """从表达式字符串中提取所有AKShare字段名（ALL_CAPS + 数字/下划线）"""
    return _FIELD_NAME_RE.findall(expr)


def _read_raw_value(df: pd.DataFrame, report_date: str, field: str) -> Optional[float]:
    """从原始宽表中读取指定字段在指定报告期的值。"""
    if field not in df.columns:
        return None
    mask = df["REPORT_DATE"] == report_date
    if not mask.any():
        return None
    v = df.loc[mask, field].values[0]
    if pd.isna(v):
        return None
    return float(v)


def safe_get(
    df: pd.DataFrame,
    report_date: str,
    report_type: str,
    target_field: str,
    default: Optional[float] = None,
) -> float:
    """
    安全读取 AKShare 字段，支持 priority fallback 链（方案A）。

    逻辑：
    1. 先尝试直接读取 target_field；
    2. 若缺失，查 FIELD_PRIORITY_FALLBACKS 配置；
    3. 按 priority 顺序尝试：直接字段或公式计算；
    4. 全部失败则返回 default（组件级或全局默认）。

    Args:
        df: AKShare 原始宽表（行=报告期，列=字段，单位：元）
        report_date: 报告期字符串，如 "2024-12-31 00:00:00"
        report_type: 报表类型，如 "资产负债表"
        target_field: 目标英文字段名，如 "OTHER_PAYABLE"
        default: 全局默认值（组件未传时用 0.0）

    Returns:
        float: 字段值（元，未转亿元）
    """
    if default is None:
        default = 0.0

    # 1. 直接读取目标字段
    v = _read_raw_value(df, report_date, target_field)
    if v is not None:
        return v

    # 2. 检查是否有 FALLBACK 配置
    cfg = FIELD_PRIORITY_FALLBACKS.get(report_type, {}).get(target_field)
    if cfg is None:
        logger.info(
            f"[{report_type}] {target_field} 无 fallback 配置，返回默认值 {default}"
        )
        return float(default)

    # 3. 按优先级链尝试
    for src_field, is_formula, desc in cfg.get("priority", []):
        if is_formula:
            # 公式型 fallback：解析字段名 -> 读取值 -> 传入 expression 计算
            field_names = _extract_field_names(src_field)
            vals: dict[str, float] = {}
            for fn in field_names:
                fv = _read_raw_value(df, report_date, fn)
                if fv is None:
                    # 嵌套兜底：递归尝试为该缺失字段找默认值
                    sub_cfg = FIELD_PRIORITY_FALLBACKS.get(report_type, {}).get(fn, {})
                    fv = sub_cfg.get("default", 0.0)
                vals[fn] = fv

            if "expression" in cfg:
                try:
                    result = cfg["expression"](vals)
                    logger.info(
                        f"[{report_type}] {target_field} 使用 fallback 公式 ({desc}): "
                        f"{result / 1e8:.2f}亿"
                    )
                    return float(result)
                except Exception as e:
                    logger.warning(
                        f"[{report_type}] {target_field} fallback 公式执行失败: {e}"
                    )
                    continue
        else:
            # 直接字段 fallback
            v = _read_raw_value(df, report_date, src_field)
            if v is not None:
                logger.info(
                    f"[{report_type}] {target_field} 从 fallback {src_field} 读取: "
                    f"{v / 1e8:.2f}亿"
                )
                return v

    # 4. 全部失败，使用字段级 default
    final_default = cfg.get("default", default)
    logger.warning(
        f"[{report_type}] {target_field} 所有 fallback 均不可用，返回默认值 {final_default}"
    )
    return float(final_default)
