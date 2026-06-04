"""表格渲染模块：带柔和高亮的三大报表展示 + 指标分析Tab。"""

import streamlit as st
import pandas as pd

from config import VALUE_FORMAT
from views.metrics import render_metrics_table as _render_metrics
from views.colors import get_period_color
from views.charts import render_charts as _render_charts


_HIGHLIGHT_FIELDS = (
    # 利润表
    "一、营业总收入",
    "二、营业总成本",
    "四、营业利润",
    "五、利润总额",
    "六、净利润",
    # 资产负债表
    "流动资产合计",
    "非流动资产合计",
    "资产总计",
    "流动负债合计",
    "非流动负债合计",
    "负债合计",
    "股东权益合计",
    "负债和股东权益合计",
    # 现金流量表
    "经营活动产生的现金流量净额",
    "投资活动产生的现金流量净额",
    "筹资活动产生的现金流量净额",
    "期末现金及现金等价物余额",
)


def _is_total(idx) -> bool:
    """判断是否为核心合计行字段名。"""
    return str(idx) in _HIGHLIGHT_FIELDS


def _highlight_row(row: pd.Series, date_colors: dict | None = None) -> list[str]:
    """Styler 回调：为数据单元格设置样式。"""
    if _is_total(row.name):
        return ["background-color: #0f172a; color: #ffffff; font-weight: 500;"] * len(row)

    styles = []
    for col in row.index:
        if date_colors and col in date_colors:
            bg, text = date_colors[col]
            styles.append(f"background-color: {bg}; color: {text};")
        else:
            styles.append("")
    return styles


def _highlight_index(s: pd.Series) -> list[str]:
    """Styler 回调：为行索引（字段名列）设置样式。"""
    return [
        "background-color: #0f172a; color: #ffffff; font-weight: 500;"
        if _is_total(idx) else ""
        for idx in s
    ]


def _highlight_columns(s: pd.Series, date_colors: dict) -> list[str]:
    """Styler 回调：为列索引（日期表头）设置季度 pastel 色。"""
    return [
        f"background-color: {date_colors[idx][0]}; color: {date_colors[idx][1]}; font-weight: 500;"
        if idx in date_colors else ""
        for idx in s
    ]


def render_tables(
    data_dict: dict,
    metrics: dict | None = None,
    excel_baseline: dict | None = None,
    report_dates: list | None = None,
    quarter_filters: dict | None = None,
):
    """
    渲染三大报表表格 + 指标分析 Tab。

    Args:
        data_dict: {报表类型: DataFrame}
        metrics: 可选，指标计算结果 {报表类型: {指标名: 值}}
        excel_baseline: 可选，Excel基准值，用于对比
        report_dates: 可选，当前报告期列表
        quarter_filters: 可选，季度显示开关 {"Q1": bool, "Q2": bool, "Q3": bool, "Q4": bool}
    """
    tab_names = ["利润表", "资产负债表", "现金流量表"]
    if metrics:
        tab_names.append("指标分析")

    # 注入全局CSS，尝试强化 st.dataframe 边框（与指标分析HTML table一致）
    st.html("""
    <style>
    [data-testid="stDataFrame"] td,
    [data-testid="stDataFrame"] th {
        border: 1px solid #e2e8f0 !important;
    }
    [data-testid="stDataFrame"] th {
        border-bottom: 2px solid #cbd5e1 !important;
    }
    </style>
    """)

    tabs = st.tabs(tab_names)

    # 三大报表 Tab
    for tab, name in zip(tabs[:3], ["利润表", "资产负债表", "现金流量表"]):
        with tab:
            df = data_dict.get(name)
            if df is None or not isinstance(df, pd.DataFrame):
                st.warning(f"{name} 暂无数据")
                continue

            # 按季度开关过滤列
            if quarter_filters:
                from views.colors import get_quarter
                filtered_cols = [
                    col for col in df.columns
                    if quarter_filters.get(get_quarter(col), True)
                ]
                if filtered_cols:
                    df = df[filtered_cols]
                else:
                    st.warning("当前季度筛选无数据，请至少开启一个季度")
                    continue

            # 构建日期→季度颜色的映射（整列着色）
            date_colors = {}
            for col in df.columns:
                if isinstance(col, str):
                    try:
                        date_colors[col] = get_period_color(col)
                    except (ValueError, IndexError):
                        pass  # 非日期列跳过

            styled = (
                df.style
                .format(VALUE_FORMAT, na_rep="")
                .set_table_styles(
                    [
                        {
                            "selector": "td",
                            "props": [("border", "1px solid #e2e8f0")],
                        },
                        {
                            "selector": "th",
                            "props": [
                                ("border", "1px solid #e2e8f0"),
                                ("border-bottom", "2px solid #cbd5e1"),
                            ],
                        },
                    ],
                    overwrite=False,
                )
                .apply(_highlight_row, axis=1, date_colors=date_colors)
                .apply_index(_highlight_index, axis=1)
                .apply_index(_highlight_columns, axis=0, date_colors=date_colors)
            )

            st.dataframe(
                styled,
                use_container_width=True,
                height=800,
            )
            st.caption(
                f"{name}: {len(df)} 个字段 × {len(df.columns)} 期数据"
            )

    # 指标分析 Tab
    if metrics:
        with tabs[-1]:
            _render_metrics(
                metrics,
                report_dates=report_dates,
                quarter_filters=quarter_filters,
            )
            _render_charts(data_dict, metrics, report_dates, quarter_filters)
