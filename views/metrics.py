"""指标分析展示组件：多期横向对比表（带层级缩进和标红警示）。

数据结构（由 app.py 组装）：
    {
        "资产负债表": {
            "金融资产": {"2025-12-31": 67.16, "2024-12-31": 118.64, ...},
            ...
        },
        "财务分析指标": {
            "毛利": {"2025-12-31": 116.11, "2024-12-31": 184.05, ...},
            ...
        }
    }
"""

import pandas as pd
import streamlit as st

from config import VALUE_FORMAT
from views.colors import get_period_color


# ═════════════════════════════════════════════════════════════════════════════
# 资产负债表层级缩进映射（0=根，1=一级子项，...）
# ═════════════════════════════════════════════════════════════════════════════
_BALANCE_INDENT = {
    "资产合计": 0,
    "金融资产": 1,
    "长期股权投资": 1,
    "经营资产合计": 1,
    "营运资本": 2,
    "营运资产小计": 3,
    "营运负债小计": 3,
    "长期经营资产": 2,
    "资本总额": 0,
    "有息债务合计": 1,
    "短期债务": 2,
    "长期债务": 2,
    "所有者权益": 1,
    "资产-资本验证": 0,
}

# 派生指标显示格式映射（数值统一保留2位小数，单位以字符串后缀呈现）
_DERIVED_DISPLAY_FORMATS = {
    "毛利": ("currency", "{:.2f}"),
    "毛利率": ("percent", "{:.2%}"),
    "核心利润": ("currency", "{:.2f}"),
    "核心利润率": ("percent", "{:.2%}"),
    "利润保障倍数": ("times", "{:.2f}"),
    "经营活动现金流量净额": ("currency", "{:.2f}"),
}


# ═════════════════════════════════════════════════════════════════════════════
# 格式化辅助
# ═════════════════════════════════════════════════════════════════════════════

def _format_derived_value(name: str, value: float) -> str:
    """根据派生指标类型格式化显示值。"""
    if value is None or pd.isna(value):
        return "—"
    fmt_type, fmt_str = _DERIVED_DISPLAY_FORMATS.get(name, ("currency", "{:.2f}"))
    if fmt_type == "percent":
        return fmt_str.format(value)
    elif fmt_type == "times":
        return f"{fmt_str.format(value)} 倍"
    elif fmt_type == "currency":
        return f"{fmt_str.format(value)} 亿"
    return str(value)


def _format_balance_value(value: float | None) -> str:
    """格式化资产负债表指标值。"""
    if value is None or pd.isna(value):
        return "—"
    return f"{value:.2f}" if isinstance(value, (int, float)) else str(value)


# ═════════════════════════════════════════════════════════════════════════════
# HTML 表格渲染（支持缩进 + 标红）
# ═════════════════════════════════════════════════════════════════════════════

def _render_html_balance_table(
    metrics_by_name: dict[str, dict[str, float]],
    dates: list[str],
    indent_map: dict[str, int] = _BALANCE_INDENT,
    date_colors: dict[str, tuple[str, str]] | None = None,
) -> str:
    """
    将资产负债表指标渲染为 HTML table（支持层级缩进、警示标红、季度列着色）。

    标红规则：资产-资本验证项，绝对值 > 1即标红（正常应≈0）。
    季度颜色优先级：警示标红 > 季度 pastel 色 > 默认无底色。
    """
    # 按 indent_map 中定义的顺序排列，确保父子关系视觉上连续
    ordered_names = [n for n in indent_map if n in metrics_by_name]
    # 补上不在映射中的指标
    for n in metrics_by_name:
        if n not in ordered_names:
            ordered_names.append(n)

    # 构建表头——日期列使用季度 pastel 色（非日期表头保持深蓝灰）
    date_headers = ""
    for d in dates:
        if date_colors and d in date_colors:
            bg, text = date_colors[d]
            date_headers += f'<th style="text-align:right; padding:6px 12px; background:{bg}; color:{text}; font-weight:500; white-space:nowrap; border-bottom:2px solid #cbd5e1;">{d}</th>'
        else:
            date_headers += f'<th style="text-align:right; padding:6px 12px; background:#0f172a; color:#ffffff; font-weight:500; white-space:nowrap; border-bottom:2px solid #cbd5e1;">{d}</th>'

    header = f"""
    <tr>
      <th style="text-align:left; padding:6px 12px; background:#0f172a; color:#ffffff; font-weight:500; white-space:nowrap; border-bottom:2px solid #cbd5e1; min-width:180px;">指标</th>
      {date_headers}
    </tr>
    """

    # 构建行
    rows = ""
    for name in ordered_names:
        indent = indent_map.get(name, 0)
        if indent > 0:
            indent_px = indent * 24  # 每层级缩进 24px
            label = f'<span style="padding-left:{indent_px}px;">  {name}</span>'
        else:
            label = f"<strong>{name}</strong>"

        # 标红规则：资产-资本验证项，如果任一日期绝对值 > 1 亿，整行标红
        alert = False
        if name == "资产-资本验证":
            for d in dates:
                v = metrics_by_name.get(name, {}).get(d)
                if v is not None and isinstance(v, (int, float)) and abs(v) > 1:
                    alert = True
                    break

        row_style = ""
        if alert:
            row_style = 'style="background-color:#fee2e2; color:#991b1b; font-weight:600;"'
            label = "⚠️ " + label

        cell_html = ""
        for d in dates:
            v = metrics_by_name.get(name, {}).get(d)
            cell_style = 'text-align:right; padding:6px 12px; font-variant-numeric:tabular-nums;'
            # 非 alert 行且有色板时才叠加季度颜色
            if not alert and date_colors and d in date_colors:
                bg, text = date_colors[d]
                cell_style += f' background-color:{bg}; color:{text};'
            cell_html += f'<td style="{cell_style}">{_format_balance_value(v)}</td>'

        rows += f"""<tr {row_style}>
      <td style="padding:6px 12px; white-space:nowrap;">{label}</td>
      {cell_html}
    </tr>"""

    html = f"""
    <style>
      .balance-table {{
          border-collapse: collapse;
          width: 100%;
          font-family: inherit;
          font-size: 14px; /* 与 st.dataframe 默认字体大小一致 */
      }}
      .balance-table td, .balance-table th {{
          border: 1px solid #e2e8f0;
      }}
      /* hover 行：使用较深的中灰色背景，与浅色/深色字体均有高对比度 */
      .balance-table tr:hover td {{
          background-color: #94a3b8;
      }}
      /* alert 行 hover 时保持红色背景 */
      .balance-table tr[style*="background-color:#fee2e2"]:hover td {{
          background-color: #fee2e2;
      }}
    </style>
    <table class="balance-table">
      <thead>{header}</thead>
      <tbody>{rows}</tbody>
    </table>
    """
    return html


def _render_dataframe_metrics(
    metrics_by_name: dict[str, dict[str, float]],
    dates: list[str],
    is_derived: bool = False,
    date_colors: dict[str, tuple[str, str]] | None = None,
):
    """
    财务分析指标（无缩进需求），使用 HTML table 渲染，与资产负债表指标样式完全一致。
    支持季度列着色。
    """
    # 构建表头——日期列使用季度 pastel 色
    date_headers = ""
    for d in dates:
        if date_colors and d in date_colors:
            bg, text = date_colors[d]
            date_headers += f'<th style="text-align:right; padding:6px 12px; background:{bg}; color:{text}; font-weight:500; white-space:nowrap; border-bottom:2px solid #cbd5e1;">{d}</th>'
        else:
            date_headers += f'<th style="text-align:right; padding:6px 12px; background:#0f172a; color:#ffffff; font-weight:500; white-space:nowrap; border-bottom:2px solid #cbd5e1;">{d}</th>'

    header = f"""
    <tr>
      <th style="text-align:left; padding:6px 12px; background:#0f172a; color:#ffffff; font-weight:500; white-space:nowrap; border-bottom:2px solid #cbd5e1; min-width:180px;">指标</th>
      {date_headers}
    </tr>
    """

    # 构建行
    rows = ""
    for metric_name, period_values in metrics_by_name.items():
        cell_html = ""
        for date_str in dates:
            value = period_values.get(date_str)
            if isinstance(value, dict):
                value = None
            if value is None or pd.isna(value):
                display_val = "—"
            elif is_derived:
                display_val = _format_derived_value(metric_name, value)
            else:
                display_val = f"{value:.2f}"

            cell_style = 'text-align:right; padding:6px 12px; font-variant-numeric:tabular-nums;'
            if date_colors and date_str in date_colors:
                bg, text = date_colors[date_str]
                cell_style += f' background-color:{bg}; color:{text};'
            cell_html += f'<td style="{cell_style}">{display_val}</td>'

        rows += f"""<tr>
      <td style="padding:6px 12px; white-space:nowrap;">{metric_name}</td>
      {cell_html}
    </tr>"""

    html = f"""
    <style>
      .finance-table {{
          border-collapse: collapse;
          width: 100%;
          font-family: inherit;
          font-size: 14px;
      }}
      .finance-table td, .finance-table th {{
          border: 1px solid #e2e8f0;
      }}
      .finance-table tr:hover td {{
          background-color: #94a3b8;
      }}
    </style>
    <table class="finance-table">
      <thead>{header}</thead>
      <tbody>{rows}</tbody>
    </table>
    """
    st.markdown(html, unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# 主入口
# ═════════════════════════════════════════════════════════════════════════════

def render_metrics_table(
    metrics: dict[str, dict[str, dict[str, float]]],
    report_dates: list[str] | None = None,
    quarter_filters: dict | None = None,
):
    """
    渲染多期指标对比表格。

    Args:
        metrics: {报表类型: {指标名: {日期: 值}}}
        report_dates: 报告期列表，用于确定列顺序
        quarter_filters: 可选，季度显示开关 {"Q1": bool, "Q2": bool, "Q3": bool, "Q4": bool}
    """
    for report_type, metrics_by_name in metrics.items():
        if report_type == "利润表":
            continue  # 利润表指标已整合至财务分析指标，不单独展示

        # 确定所有日期（按 report_dates 顺序）
        if report_dates:
            dates = [
                d
                for d in report_dates
                if any(d in period_values for period_values in metrics_by_name.values())
            ]
        else:
            date_set = set()
            for period_values in metrics_by_name.values():
                date_set.update(period_values.keys())
            dates = sorted(date_set, reverse=True)

        # 按季度开关过滤日期列
        if quarter_filters and dates:
            from views.colors import get_quarter
            filtered_dates = [
                d for d in dates
                if quarter_filters.get(get_quarter(d), True)
            ]
            dates = filtered_dates

        if not dates:
            continue

        is_derived = report_type == "财务分析指标"

        # 构建日期→季度颜色的映射
        date_colors = {}
        for d in dates:
            try:
                date_colors[d] = get_period_color(d)
            except (ValueError, IndexError):
                pass  # 非日期列跳过

        if report_type == "资产负债表":
            st.subheader("📊 资产负债表指标")
            # 资产负债表用 HTML table（层级缩进 + 标红警示 + 季度列着色）
            html = _render_html_balance_table(metrics_by_name, dates, date_colors=date_colors)
            st.markdown(html, unsafe_allow_html=True)
        elif is_derived:
            st.subheader("📊 财务分析指标")
            _render_dataframe_metrics(metrics_by_name, dates, is_derived=True, date_colors=date_colors)
        else:
            st.subheader(f"📊 {report_type} 核心指标")
            _render_dataframe_metrics(metrics_by_name, dates, is_derived=False, date_colors=date_colors)
