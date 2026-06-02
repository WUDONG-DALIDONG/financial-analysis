"""季度颜色方案：跨报表统一列底色，按季度类型一致。

所有报表（利润表、资产负债表、现金流量表、指标分析）中同季度列使用相同暗色调色，
方便在切换 Tab 时快速对齐同一报告期。
"""

_PERIOD_COLORS = {
    "Q1": ("#78716c", "#ffffff"),  # 暗褐灰底, 白字
    "Q2": ("#64748b", "#ffffff"),  # 暗蓝灰底, 白字
    "Q3": ("#57534e", "#ffffff"),  # 暗暖灰底, 白字
    "Q4": ("#475569", "#ffffff"),  # 暗青灰底, 白字
}


def get_quarter(date_str: str) -> str:
    """从日期字符串提取季度类型 ('Q1'~'Q4')。

    兼容格式：
        '2024-12-31 00:00:00' -> Q4
        '2024-12-31'          -> Q4
        '2024-03-31'          -> Q1

    Args:
        date_str: 日期字符串，仅月份决定季度。

    Returns:
        'Q1' | 'Q2' | 'Q3' | 'Q4'
    """
    # 提取月份部分，兼容带空格和不带空格的情况
    try:
        month = int(date_str.split()[0].split("-")[1])
    except (IndexError, ValueError):
        # 兜底：直接找 mm 模式
        import re
        m = re.search(r"-(\d{2})-", date_str)
        if m:
            month = int(m.group(1))
        else:
            # 最后再尝试直接从数字解析
            parts = date_str.split("-")
            if len(parts) >= 2:
                month = int(parts[1])
            else:
                raise ValueError(f"无法从日期字符串解析季度: {date_str}")

    if month <= 3:
        return "Q1"
    elif month <= 6:
        return "Q2"
    elif month <= 9:
        return "Q3"
    else:
        return "Q4"


def get_period_color(date_str: str) -> tuple[str, str]:
    """返回 (background_color, text_color) 对应季度的 pastel 配色。

    Args:
        date_str: 日期字符串（如 '2024-12-31 00:00:00'）

    Returns:
        (bg_color_hex, text_color_hex)
    """
    q = get_quarter(date_str)
    return _PERIOD_COLORS[q]
