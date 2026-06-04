"""图表可视化模块：支持从三大报表和指标分析中选择任意指标绘图。"""

import streamlit as st
import plotly.graph_objects as go

from views.colors import get_quarter, get_period_color


def _extract_value(data_dict, metrics, metric_key, date_str):
    """从 DataFrame 或 metrics 字典中提取指定日期值。"""
    # metric_key 格式: "报表类型 - 指标名"
    parts = metric_key.split(" - ", 1)
    if len(parts) != 2:
        return None
    report_type, metric_name = parts

    if report_type in data_dict:
        # 三大报表：从 DataFrame 提取
        df = data_dict[report_type]
        if metric_name in df.index and date_str in df.columns:
            import pandas as pd
            val = df.loc[metric_name, date_str]
            return None if pd.isna(val) else val
        return None
    elif metrics and report_type in metrics:
        # 资产负债表指标 / 财务分析指标
        val = metrics[report_type].get(metric_name, {}).get(date_str)
        if val is not None:
            import pandas as pd
            return None if pd.isna(val) else val
        return None
    return None


def _is_ratio_metric(metric_key):
    """判断是否为比率/倍数指标（用于 Y 轴标签）。"""
    ratio_keywords = ["毛利率", "核心利润率", "率", "倍数"]
    return any(kw in metric_key for kw in ratio_keywords)


def render_charts(data_dict, metrics, report_dates, quarter_filters=None):
    """渲染图表分析区：多指标选择 + 多指标叠加 + 类型切换。"""
    if not report_dates:
        return

    # ── 1. 构建可选指标列表 ──
    options = []

    # 三大报表指标（DataFrame 的行索引）
    for report_type, df in data_dict.items():
        for field_name in df.index:
            options.append(f"{report_type} - {field_name}")

    # 财务分析指标 / 资产负债表指标
    if metrics:
        for report_type, metric_dict in metrics.items():
            for metric_name in metric_dict.keys():
                options.append(f"{report_type} - {metric_name}")

    if not options:
        return

    # ── 2. UI 控件 ──
    with st.expander("📊 图表分析", expanded=False):
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            selected = st.multiselect(
                "选择指标（可多选对比）",
                options=options,
                default=[options[0]] if options else [],
                placeholder="例如：财务分析指标 - 毛利",
            )
        with col2:
            chart_type = st.radio(
                "图表类型",
                ["折线图", "柱状图"],
                index=0,
                horizontal=True,
            )
        with col3:
            sort_asc = st.toggle("升序排列", value=True)

        if not selected:
            st.info("请选择至少一个指标")
            return

        # ── 3. 日期过滤 & 排序 ──
        dates = list(report_dates)
        if quarter_filters:
            dates = [
                d for d in dates
                if quarter_filters.get(get_quarter(d), True)
            ]

        if sort_asc:
            dates = sorted(dates, key=lambda x: x.replace(" 00:00:00", ""))

        # ── 4. Plotly 绘图 ──
        fig = go.Figure()
        colors = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#ec4899"]

        has_ratio = False
        has_currency = False

        for idx, metric_key in enumerate(selected):
            values = []
            for d in dates:
                val = _extract_value(data_dict, metrics, metric_key, d)
                values.append(val)

            if _is_ratio_metric(metric_key):
                has_ratio = True
            else:
                has_currency = True

            color = colors[idx % len(colors)]
            name = metric_key.split(" - ", 1)[1]  # 只显示指标名

            if chart_type == "折线图":
                fig.add_trace(go.Scatter(
                    x=dates,
                    y=values,
                    mode="lines+markers",
                    name=name,
                    line=dict(color=color, width=2.5),
                    marker=dict(size=8, color=color),
                    connectgaps=True,
                ))
            else:
                fig.add_trace(go.Bar(
                    x=dates,
                    y=values,
                    name=name,
                    marker_color=color,
                ))

        # ── 5. 季度列背景色 ──
        shapes = []
        for d in dates:
            try:
                bg, _ = get_period_color(d)
                shapes.append(dict(
                    type="rect",
                    xref="x",
                    yref="paper",
                    x0=d, x1=d,
                    y0=0, y1=1,
                    fillcolor=bg,
                    opacity=0.08,
                    layer="below",
                    line_width=0,
                ))
            except (ValueError, IndexError):
                pass

        # Y 轴标签
        yaxis_title = "数值"
        if has_ratio and not has_currency:
            yaxis_title = "比率"
        elif has_currency and not has_ratio:
            yaxis_title = "亿元"

        fig.update_layout(
            title="多期趋势对比",
            xaxis_title="报告期",
            yaxis_title=yaxis_title,
            template="plotly_white",
            height=480,
            hovermode="x unified",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
            ),
            shapes=shapes,
            margin=dict(l=60, r=40, t=80, b=60),
        )

        st.plotly_chart(fig, use_container_width=True)
