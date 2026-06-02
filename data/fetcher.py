"""AKShare 数据抓取、清洗、格式化（含本地缓存版本）。"""

import logging
from typing import Optional, Set

import akshare as ak
import pandas as pd

from config import (
    FIELD_MAP,
    FIELD_ORDER,
    REPORT_CONFIG,
    UNIT_SCALE,
)
from data.cache import delete_cache, load_cache, save_cache

logger = logging.getLogger(__name__)

# ── 元数据列：永远排除 ─────────────────────────────────────────────────────
_META_COLS: Set[str] = {
    "REPORT_DATE",
    "SECUCODE",
    "SECURITY_CODE",
    "SECURITY_NAME_ABBR",
    "ORG_CODE",
    "ORG_TYPE",
    "REPORT_TYPE",
    "REPORT_DATE_NAME",
    "SECURITY_TYPE_CODE",
    "NOTICE_DATE",
    "UPDATE_DATE",
    "CURRENCY",
    "OPINION_TYPE",
    "OSOPINION_TYPE",
    "LISTING_STATE",
}


# ══════════════════════════════════════════════════════════════════════════════
# 1. 原始数据拉取（纯网络层）
# ══════════════════════════════════════════════════════════════════════════════

def _fetch_raw(symbol: str, report_type: str) -> pd.DataFrame:
    """
    从 AKShare 获取原始宽表（全历史，未转置）。

    Returns:
        DataFrame: 行=报告期，列=字段（含元数据列）
    """
    api_name = REPORT_CONFIG[report_type]["api_name"]
    api_func = getattr(ak, api_name)
    logger.info(f"Fetching from AKShare: {report_type} for {symbol}")
    df = api_func(symbol=symbol)
    if df is None or df.empty:
        raise ValueError(f"AKShare 返回空数据：{report_type} {symbol}")
    return df


# ══════════════════════════════════════════════════════════════════════════════
# 2. 后处理（内存裁剪）
# ══════════════════════════════════════════════════════════════════════════════

def _process(
    raw_df: pd.DataFrame,
    report_type: str,
    periods: Optional[int] = None,
    show_empty_rows: bool = False,
    show_yoy: bool = False,
) -> pd.DataFrame:
    """
    对原始宽表进行后处理：日期过滤、重命名、转置、排序、单位转换等。

    Args:
        raw_df: AKShare 原始宽表（行=报告期，列=字段）
        report_type: 报表类型
        periods: 最近 N 期
        show_empty_rows: False 时删除全 NaN 的行
        show_yoy: True 时保留 _YOY 列

    Returns:
        DataFrame: 行=字段名，列=报告期日期
    """
    df = raw_df.copy()

    # ── 日期列标准化 ──────────────────────────────────────────────────
    df["REPORT_DATE"] = pd.to_datetime(df["REPORT_DATE"])
    df = df.sort_values("REPORT_DATE", ascending=False).reset_index(drop=True)

    # ── 日期过滤：仅支持最近N期 ──────────────────────────────────────
    if periods is not None:
        df = df.head(periods).reset_index(drop=True)

    if df.empty:
        raise ValueError("过滤后无数据，请调整报告期范围")

    # ── 列分类 ─────────────────────────────────────────────────────────
    yoy_cols = [c for c in df.columns if c.endswith("_YOY")]
    biz_cols = [
        c
        for c in df.columns
        if c not in _META_COLS and c != "REPORT_DATE" and not c.endswith("_YOY")
    ]

    # ── 构建重命名映射 ────────────────────────────────────────────────
    rename_map: dict = {}
    for col in biz_cols:
        key = (report_type, col)
        rename_map[col] = FIELD_MAP[key] if key in FIELD_MAP else col
        if key not in FIELD_MAP:
            logger.debug(f"Unmapped field: {report_type}.{col}")

    for col in yoy_cols:
        base = col[:-4]
        key = (report_type, base)
        if key in FIELD_MAP:
            rename_map[col] = f"{FIELD_MAP[key]} (YoY)"
        else:
            rename_map[col] = f"{base} (YoY)"

    # ── 选择保留列 ────────────────────────────────────────────────────
    keep_cols = ["REPORT_DATE"] + biz_cols
    if show_yoy:
        keep_cols += yoy_cols
    df = df[keep_cols].copy()

    # ── 单位转换：元 → 亿元 ───────────────────────────────────────────
    numeric_cols = df.select_dtypes(include=["number"]).columns
    for col in numeric_cols:
        if col != "REPORT_DATE" and not col.endswith("_YOY"):
            df[col] = df[col] / UNIT_SCALE

    # ── 重命名并转置 ──────────────────────────────────────────────────
    df = df.rename(columns=rename_map)
    df = df.set_index("REPORT_DATE")
    df_t = df.T

    # 格式化日期列名
    df_t.columns = [d.strftime("%Y-%m-%d") for d in df_t.columns]

    # ── 按 config 注册顺序排列行 ──────────────────────────────────────
    order = FIELD_ORDER.get(report_type, [])
    ordered_rows = []
    for en_name in order:
        cn_name = rename_map.get(en_name)
        if cn_name and cn_name in df_t.index:
            ordered_rows.append(cn_name)

    remaining = [r for r in df_t.index if r not in ordered_rows]
    all_rows = ordered_rows + remaining
    df_t = df_t.loc[all_rows]

    # ── 隐藏空行 ──────────────────────────────────────────────────────
    if not show_empty_rows:
        df_t = df_t.dropna(how="all")

    logger.info(
        f"Processed {report_type}: {len(df_t)} fields x {len(df_t.columns)} periods"
    )
    return df_t


# ══════════════════════════════════════════════════════════════════════════════
# 3. 对外接口：含缓存逻辑
# ══════════════════════════════════════════════════════════════════════════════

def fetch_financial_report(
    symbol: str,
    report_type: str,
    periods: Optional[int] = None,
    show_empty_rows: bool = False,
    show_yoy: bool = False,
    use_cache: bool = True,
    force_refresh: bool = False,
) -> tuple[pd.DataFrame, str]:
    """
    获取财务报表（含本地缓存逻辑）。

    参数:
        use_cache: True 时优先读取本地缓存，无缓存/失败则重新拉取
        force_refresh: True 时强制从 AKShare 拉取并覆盖本地缓存

    Returns:
        (processed_df, age_desc) : processed_df 为处理后的 DataFrame,
                                     age_desc 为 "距今 X 天" / "刚刚更新" / "" 等描述
    """
    age_desc = ""

    # ── 强制刷新：网络 → 覆盖缓存 ──────────────────────────────────────
    if force_refresh:
        delete_cache(symbol, report_type)
        raw_df = _fetch_raw(symbol, report_type)
        save_cache(symbol, report_type, raw_df)
        age_desc = "刚刚更新"
    # ── 优先缓存：读缓存 → 失败则网络 ───────────────────────────────────
    elif use_cache:
        cached_raw, cached_at = load_cache(symbol, report_type)
        if cached_raw is not None:
            raw_df = cached_raw
            # 计算距今天数（不过期，仅信息展示）
            from data.cache import get_age_description
            age_desc = get_age_description(cached_at)
        else:
            # 无缓存，走网络
            raw_df = _fetch_raw(symbol, report_type)
            save_cache(symbol, report_type, raw_df)
            age_desc = "刚刚更新"
    # ── 不走缓存：直接网络 ──────────────────────────────────────────────
    else:
        raw_df = _fetch_raw(symbol, report_type)

    # ── 统一后处理 ─────────────────────────────────────────────────────
    processed = _process(
        raw_df,
        report_type=report_type,
        periods=periods,
        show_empty_rows=show_empty_rows,
        show_yoy=show_yoy,
    )
    return processed, age_desc, raw_df


def fetch_raw_report(symbol: str, report_type: str) -> pd.DataFrame:
    """直接返回 AKShare 原始宽表（不处理），用于指标计算。"""
    return _fetch_raw(symbol, report_type)


def get_report_dates(symbol: str, report_type: str) -> list:
    """获取某股票某报表的所有可用报告期日期列表（升序）。"""
    api_name = REPORT_CONFIG[report_type]["api_name"]
    api_func = getattr(ak, api_name)
    df = api_func(symbol=symbol)
    if df is None or df.empty or "REPORT_DATE" not in df.columns:
        return []
    df["REPORT_DATE"] = pd.to_datetime(df["REPORT_DATE"])
    dates = sorted(df["REPORT_DATE"].dt.strftime("%Y-%m-%d").tolist())
    return dates
