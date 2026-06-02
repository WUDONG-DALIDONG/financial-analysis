"""本地缓存模块：读写 AKShare 原始全历史数据（pkl 格式）。"""

import hashlib
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd

from config import CACHE_DIR

logger = logging.getLogger(__name__)


def _ensure_dir() -> Path:
    """确保缓存目录存在。"""
    path = Path(CACHE_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _cache_path(symbol: str, report_type: str) -> Path:
    """返回缓存文件路径：cache_files/{symbol}_{report_type}.pkl"""
    return _ensure_dir() / f"{symbol}_{report_type}.pkl"


def save_cache(
    symbol: str,
    report_type: str,
    raw_df: pd.DataFrame,
) -> None:
    """
    将 AKShare 原始宽表（全历史）写入缓存。

    Args:
        symbol: 股票代码，如 SZ300498
        report_type: 报表类型名
        raw_df: AKShare 返回的原始 DataFrame（未转置、未过滤）
    """
    cache_path = _cache_path(symbol, report_type)
    payload = {
        "raw_df": raw_df,
        "cached_at": datetime.now(timezone.utc).isoformat(),
        "symbol": symbol,
        "report_type": report_type,
        "rows": len(raw_df),
    }
    try:
        pd.to_pickle(payload, cache_path)
        logger.info(f"Cache saved: {cache_path}")
    except Exception as e:
        logger.warning(f"Cache save failed ({cache_path}): {e}")


def load_cache(
    symbol: str,
    report_type: str,
) -> Tuple[Optional[pd.DataFrame], Optional[datetime]]:
    """
    读取缓存。

    Returns:
        (raw_df, cached_at) 或 (None, None)
    """
    cache_path = _cache_path(symbol, report_type)
    if not cache_path.exists():
        return None, None
    try:
        payload = pd.read_pickle(cache_path)
        raw_df = payload.get("raw_df")
        cached_at_str = payload.get("cached_at")
        cached_at = None
        if cached_at_str:
            # 兼容带和不带时区信息
            cached_at = datetime.fromisoformat(cached_at_str.replace("Z", "+00:00"))
        logger.info(f"Cache loaded: {cache_path} ({cached_at})")
        return raw_df, cached_at
    except Exception as e:
        logger.warning(f"Cache load failed ({cache_path}): {e}")
        return None, None


def delete_cache(symbol: str, report_type: str) -> bool:
    """删除指定缓存文件。"""
    cache_path = _cache_path(symbol, report_type)
    if cache_path.exists():
        cache_path.unlink()
        logger.info(f"Cache deleted: {cache_path}")
        return True
    return False


def get_age_description(cached_at: Optional[datetime]) -> str:
    """返回距今天数描述。"""
    if cached_at is None:
        return "无缓存"
    now = datetime.now(timezone.utc)
    if cached_at.tzinfo is None:
        cached_at = cached_at.replace(tzinfo=timezone.utc)
    delta = now - cached_at
    days = delta.days
    hours = delta.seconds // 3600
    if days > 0:
        return f"距今 {days} 天"
    elif hours > 0:
        return f"距今 {hours} 小时"
    else:
        return "刚刚更新"
