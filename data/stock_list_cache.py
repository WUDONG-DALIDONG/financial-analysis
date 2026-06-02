"""全市场股票列表本地缓存模块（JSON 格式）。

初始化时自动检查缓存 TTL（默认 7 天），过期或缺失时联网拉取
AKShare 全市场股票列表并持久化到本地 JSON。

此外提供单例 DataFrame，避免进程内重复转换/读取。
"""

import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Tuple

import akshare as ak
import pandas as pd

from config import CACHE_DIR

logger = logging.getLogger(__name__)

STOCK_LIST_FILE = Path(CACHE_DIR) / "stock_list.json"
DEFAULT_TTL_DAYS = 7


def _ensure_dir() -> Path:
    path = Path(CACHE_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _is_cache_stale(updated_at: datetime) -> bool:
    """检查缓存是否过期（默认 TTL 7 天）。"""
    now = datetime.now(timezone.utc)
    if updated_at.tzinfo is None:
        updated_at = updated_at.replace(tzinfo=timezone.utc)
    delta = now - updated_at
    return delta.days >= DEFAULT_TTL_DAYS


def _fetch_stock_list() -> pd.DataFrame:
    """从 AKShare 拉取全市场 A 股列表并规范化。"""
    logger.info("Fetching stock list from AKShare...")
    df = ak.stock_info_a_code_name()
    df.columns = ["code", "name"]
    df["exchange"] = df["code"].apply(
        lambda c: "SH" if str(c).startswith("6") else "SZ"
    )
    logger.info(f"Stock list fetched: {len(df)} items")
    return df


def save_stock_list(df: pd.DataFrame, updated_at: datetime | None = None) -> None:
    """将股票列表写入 JSON 缓存。"""
    _ensure_dir()
    if updated_at is None:
        updated_at = datetime.now(timezone.utc)

    records = df[["code", "name", "exchange"]].to_dict(orient="records")
    payload = {
        "version": 1,
        "updated_at": updated_at.isoformat(),
        "ttl_days": DEFAULT_TTL_DAYS,
        "count": len(records),
        "stocks": records,
    }
    try:
        with open(STOCK_LIST_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        logger.info(f"Stock list cache saved: {STOCK_LIST_FILE}")
    except Exception as e:
        logger.warning(f"Failed to save stock list cache: {e}")


def load_stock_list() -> Tuple[pd.DataFrame | None, datetime | None]:
    """读取本地 JSON 缓存的股票列表。

    Returns:
        (DataFrame, updated_at) 或 (None, None) 表示缓存不存在。
    """
    if not STOCK_LIST_FILE.exists():
        return None, None
    try:
        with open(STOCK_LIST_FILE, "r", encoding="utf-8") as f:
            payload = json.load(f)

        updated_at_str = payload.get("updated_at")
        if not updated_at_str:
            return None, None

        updated_at = datetime.fromisoformat(updated_at_str.replace("Z", "+00:00"))
        stocks = payload.get("stocks", [])
        df = pd.DataFrame(stocks)
        logger.info(f"Stock list cache loaded: {len(df)} items ({updated_at.date()})")
        return df, updated_at
    except Exception as e:
        logger.warning(f"Failed to load stock list cache: {e}")
        return None, None


def get_or_refresh(
    force: bool = False,
) -> pd.DataFrame:
    """获取股票列表 DataFrame（带缓存机制）。

    优先读本地 JSON；不存在 / 过期 / force=True 时联网拉取并更新缓存。
    返回的 DataFrame 同时保持为进程内单例，避免重复读取/转换。
    """
    # 复用进程内的内存单例
    if hasattr(get_or_refresh, "_cache_df") and not force:
        df = get_or_refresh._cache_df  # type: ignore[attr-defined]
        logger.debug("Returning in-memory cached stock list")
        return df

    df, updated_at = load_stock_list()

    if force or df is None or (updated_at is not None and _is_cache_stale(updated_at)):
        df = _fetch_stock_list()
        save_stock_list(df)
    else:
        # 仅本地文件读取时确认列类型
        df = df[["code", "name", "exchange"]].copy()

    # 保存为进程内单例
    get_or_refresh._cache_df = df  # type: ignore[attr-defined]
    return df
