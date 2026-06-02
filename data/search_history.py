"""搜索历史记录模块。

持久化最近 N 条（默认 20）查询过的股票记录，
每条记录包含名称、代码、查询时间。
采用 LRU（Least Recently Used）淘汰策略：
- 同一只股票再次查询 → 提到队首
- 超限时删除最后一条

展示格式：温氏股份(300498) —— 简洁，纯 6 位代码。
"""

import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from config import CACHE_DIR

logger = logging.getLogger(__name__)

HISTORY_FILE = Path(CACHE_DIR) / "search_history.json"
DEFAULT_MAX_ITEMS = 20


def _ensure_dir() -> Path:
    path = Path(CACHE_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _load() -> dict:
    """加载搜索历史 JSON，不存在则返回空模板。"""
    if not HISTORY_FILE.exists():
        return {"version": 1, "max_items": DEFAULT_MAX_ITEMS, "items": []}
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.warning(f"Failed to load search history: {e}")
        return {"version": 1, "max_items": DEFAULT_MAX_ITEMS, "items": []}


def _save(payload: dict) -> None:
    """保存搜索历史 JSON。"""
    _ensure_dir()
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.warning(f"Failed to save search history: {e}")


def add_history(name: str, symbol: str) -> None:
    """添加一条查询记录到历史（去重 + 提到前面）。"""
    payload = _load()
    items: List[dict] = payload.get("items", [])
    max_items = payload.get("max_items", DEFAULT_MAX_ITEMS)

    # 去除已存在的同一只股票
    items = [i for i in items if not (i.get("symbol") == symbol)]

    # 插入队首
    items.insert(
        0,
        {
            "name": name,
            "symbol": symbol,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )

    # 超出限制时淘汰最后的
    if len(items) > max_items:
        items = items[:max_items]

    payload["items"] = items
    _save(payload)
    logger.info(f"Search history updated: {name} ({symbol}), total={len(items)}")


def get_history() -> List[dict]:
    """获取当前搜索历史列表。"""
    payload = _load()
    return payload.get("items", [])


def clear_history() -> None:
    """清空搜索历史。"""
    _save({"version": 1, "max_items": DEFAULT_MAX_ITEMS, "items": []})
    logger.info("Search history cleared")


def to_options() -> List[str]:
    """将历史记录转换为选项列表，简洁格式：名称(6位代码)。

    示例：温氏股份(300498)
    """
    items = get_history()
    return [
        f"{i['name']}({i['symbol'][2:]})" for i in items
    ]


def parse_option(label: str) -> tuple:
    """解析历史选项标签为 (name, symbol)。

    格式必须是：名称(6位代码)
    例如：温氏股份(300498)
    解析失败返回 ('', '')
    """
    if "(" not in label or not label.endswith(")"):
        return "", ""

    # 从右找括号，避免名称里也有括号
    bracket_idx = label.rfind("(")
    if bracket_idx < 0:
        return "", ""

    name = label[:bracket_idx].strip()
    code = label[bracket_idx + 1 : -1].strip()

    if len(code) == 6 and code.isdigit():
        # 自动补全交易所前缀
        exchange = "SZ" if code.startswith(("0", "3")) else "SH"
        symbol = f"{exchange}{code}"
    elif len(code) == 8 and code.startswith(("SZ", "SH")):
        symbol = code
    else:
        # 无法识别，返回原始
        return name, code

    return name, symbol
