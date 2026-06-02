"""股票代码/名称映射工具。

通过 stock_list_cache 模块获取全市场股票列表（本地 JSON 缓存，7 天 TTL）。
"""

import pandas as pd

from data.stock_list_cache import get_or_refresh


def _get_stock_list() -> pd.DataFrame:
    """获取全市场股票列表（带本地缓存）。"""
    return get_or_refresh(force=False)


def search_symbol(query: str) -> pd.DataFrame:
    df = _get_stock_list()
    mask = (
        df["code"].astype(str).str.startswith(query)
        | df["name"].astype(str).str.contains(query, na=False)
    )
    return df[mask].copy()


def get_symbol_by_name(name: str) -> str:
    df = _get_stock_list()
    mask = df["name"].astype(str).str.contains(name, na=False)
    matched = df[mask]
    if matched.empty:
        return ""
    row = matched.iloc[0]
    return f"{row['exchange']}{row['code']}"


def get_name_by_symbol(symbol: str) -> str:
    df = _get_stock_list()
    if len(symbol) <= 6:
        code = symbol
    else:
        code = symbol[2:]
    mask = df["code"] == code
    matched = df[mask]
    if matched.empty:
        return ""
    return str(matched.iloc[0]["name"])
