"""Streamlit 主入口：财务报表分析工具（全量展示 + 本地缓存）。"""

import logging

import streamlit as st

from calculators.balance_metrics import calculate_balance_metrics
from calculators.derived_metrics import calculate_derived_metrics
from calculators.profit_metrics import calculate_profit_metrics
from config import (
    DEFAULT_PERIODS,
    DERIVED_METRIC_ORDER,
    MAX_PERIODS,
    MIN_PERIODS,
    REPORT_CONFIG,
    STREAMLIT_CONFIG,
)
from data.fetcher import fetch_financial_report, fetch_raw_report
from data.stock_list_cache import get_or_refresh
from utils.symbol_mapper import get_name_by_symbol, get_symbol_by_name
from views.tables import render_tables

logging.basicConfig(level=logging.INFO)

st.set_page_config(**STREAMLIT_CONFIG)

# ════════════════════════════════════════════════════════════════════════════
# 顶部：server 启动时预加载股票列表（JSON 缓存，7 天 TTL）
# ════════════════════════════════════════════════════════════════════════════


@st.cache_resource(show_spinner=False)
def _init_stock_list():
    """Server 启动时自动检查股票列表缓存，过期则联网拉取。"""
    return get_or_refresh(force=False)


# 进程启动时执行一次（首次 session 共享）
_init_stock_list()

# ════════════════════════════════════════════════════════════════════════════
# 侧边栏
# ════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.header("查询设置")

    stock_input = st.text_input(
        "股票代码或名称",
        value="",
        placeholder="例如：300498 或 温氏股份",
    )

    # ── 并排双按钮 ────────────────────────────────────────────────────
    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        search_btn = st.button("查询", type="primary", use_container_width=True)
    with btn_col2:
        refresh_btn = st.button("🔄 刷新", type="secondary", use_container_width=True)

    st.markdown("---")
    st.subheader("报告期设置")
    periods = st.slider(
        "最近期数",
        min_value=MIN_PERIODS,
        max_value=MAX_PERIODS,
        value=DEFAULT_PERIODS,
    )

    st.markdown("---")
    st.subheader("季度显示控制")

    # 读取上一轮开启状态，判断是否需要禁用最后一个开关
    prev_states = {
        "Q1": st.session_state.get("show_q1", True),
        "Q2": st.session_state.get("show_q2", True),
        "Q3": st.session_state.get("show_q3", True),
        "Q4": st.session_state.get("show_q4", True),
    }
    enabled_count = sum(1 for v in prev_states.values() if v)
    only_one = None
    if enabled_count == 1:
        only_one = [q for q, v in prev_states.items() if v][0]

    q_col1, q_col2 = st.columns(2)
    with q_col1:
        show_q1 = st.toggle(
            "一季报 (Q1)", value=True, key="show_q1", disabled=(only_one == "Q1")
        )
        show_q3 = st.toggle(
            "三季报 (Q3)", value=True, key="show_q3", disabled=(only_one == "Q3")
        )
    with q_col2:
        show_q2 = st.toggle(
            "中报 (Q2)", value=True, key="show_q2", disabled=(only_one == "Q2")
        )
        show_q4 = st.toggle(
            "年报 (Q4)", value=True, key="show_q4", disabled=(only_one == "Q4")
        )

    quarter_filters = {"Q1": show_q1, "Q2": show_q2, "Q3": show_q3, "Q4": show_q4}

    st.markdown("---")
    st.subheader("显示选项")
    show_empty_rows = st.toggle("隐藏全空行", value=False,
                                help="开启后，所有报告期均无数据的字段会被隐藏")
    show_yoy = st.toggle("显示同比(YoY)", value=False,
                         help="开启后，每个字段旁会显示其同比增长率列")

# ════════════════════════════════════════════════════════════════════════════
# 主区域
# ════════════════════════════════════════════════════════════════════════════

# 自动触发逻辑：检测输入框内容变化
current_query = stock_input.strip()
last_query = st.session_state.get("last_query", "")
auto_search = current_query and (current_query != last_query)

if auto_search:
    st.session_state.last_query = current_query

# 只要有查询内容且不是空字符串（即使没点查询），也应显示结果
# 这样才能在季度开关等侧边栏控件变化后保持显示状态
should_show = search_btn or refresh_btn or auto_search or (
    current_query and current_query == last_query
)

if should_show:
    query = stock_input.strip()

    if not query:
        st.error("请先输入一只股票代码或名称")
        st.stop()

    # ── 解析股票代码 ─────────────────────────────────────────────────────
    if query.isdigit() and len(query) == 6:
        symbol = f"SZ{query}" if query.startswith(("0", "3")) else f"SH{query}"
        name = get_name_by_symbol(symbol)
        if not name:
            st.error(f"未找到股票代码：{query}")
            st.stop()
    else:
        # 传入的可能是完整 symbol（如 SZ300498）
        if len(query) == 8 and query.startswith(("SZ", "SH")):
            symbol = query
            name = get_name_by_symbol(symbol)
        else:
            symbol = get_symbol_by_name(query)
            name = get_name_by_symbol(symbol) if symbol else ""
        if not symbol or not name:
            st.error(f"未找到匹配的股票：{query}")
            st.stop()

    # ── 加载数据 ──────────────────────────────────────────────────────────
    force_refresh = bool(refresh_btn)
    action_label = "正在从 AKShare 加载数据..." if force_refresh else "正在加载数据..."

    data_dict = {}
    raw_data = {}  # 原始宽表，用于指标计算
    age_info = {}

    with st.spinner(action_label):
        for report_type in REPORT_CONFIG.keys():
            try:
                df, age_desc, raw_df = fetch_financial_report(
                    symbol=symbol,
                    report_type=report_type,
                    periods=periods,
                    show_empty_rows=show_empty_rows,
                    show_yoy=show_yoy,
                    use_cache=True,
                    force_refresh=force_refresh,
                )
                data_dict[report_type] = df
                raw_data[report_type] = raw_df
                age_info[report_type] = age_desc
            except Exception as e:
                st.error(f"{report_type} 数据获取失败：{e}")
                st.stop()

    # ── 标题 + 缓存信息（合并为一行，标题缩小）────────────────────────────
    cache_text = ""
    if not force_refresh:
        age_labels = []
        for rt in ["利润表", "资产负债表", "现金流量表"]:
            desc = age_info.get(rt, "")
            if desc:
                age_labels.append(f"{rt}：{desc}")
        if age_labels:
            cache_text = " · ".join(age_labels)

    title_html = f'<span style="font-size: 1.25rem; font-weight: 600;">{name} ({symbol})</span>'
    if cache_text:
        title_html += f'<span style="color: #888; font-size: 0.85rem; white-space: nowrap;">{cache_text}</span>'

    st.markdown(
        f'<div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 1rem;">{title_html}</div>',
        unsafe_allow_html=True,
    )

    # ── 计算核心指标（多期）───────────────────────────────────────────────
    metrics_result = {
        "资产负债表": {},
        "财务分析指标": {},
    }
    report_dates = []
    for df in data_dict.values():
        report_dates = list(df.columns)
        break

    if report_dates and raw_data:
        for date_str in report_dates:
            raw_date_str = f"{date_str} 00:00:00"
            period_metrics = {}

            # 计算资产负债表指标
            if "资产负债表" in raw_data:
                period_metrics["资产负债表"] = calculate_balance_metrics(
                    raw_data["资产负债表"], raw_date_str
                )

            # 计算利润表指标
            if "利润表" in raw_data:
                period_metrics["利润表"] = calculate_profit_metrics(
                    raw_data["利润表"], raw_date_str
                )

            # 计算派生指标并组装6指标
            derived = calculate_derived_metrics(
                base_metrics=period_metrics,
                raw_data=raw_data,
                report_date=raw_date_str,
            )
            if derived:
                full_derived = {}
                profit_metrics = period_metrics.get("利润表", {})
                for name in DERIVED_METRIC_ORDER:
                    if name in derived:
                        full_derived[name] = derived[name]
                    elif name in profit_metrics:
                        full_derived[name] = profit_metrics[name]
                period_metrics["财务分析指标"] = full_derived

            # 组装多期结构
            for report_type in ["资产负债表", "财务分析指标"]:
                if report_type not in period_metrics:
                    continue
                for metric_name, value in period_metrics[report_type].items():
                    metrics_result[report_type].setdefault(metric_name, {})[
                        date_str
                    ] = value

    # ── 渲染报表 ──────────────────────────────────────────────────────────
    render_tables(
        data_dict,
        metrics=metrics_result if any(metrics_result.values()) else None,
        report_dates=report_dates,
        quarter_filters=quarter_filters,
    )

    # 强制刷新成功后提示
    if force_refresh:
        st.success("数据已刷新！")

else:
    st.info("👈 请在侧边栏输入股票代码/名称并点击「查询」")
