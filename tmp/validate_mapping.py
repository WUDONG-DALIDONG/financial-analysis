#!/usr/bin/env python3
"""
Validation script: Compare Excel baseline data with AKShare data for 温氏股份 (300498).
"""

import json
import akshare as ak
import pandas as pd

# ── paths ────────────────────────────────────────────────────────────────────
JSON_PATH = "/home/dalidong/financial_analysis/tmp/excel_baseline.json"
TOLERANCE = 1e-6
SCALE = 1e8  # 元 -> 亿元

# ── 1. Load baseline ─────────────────────────────────────────────────────────
with open(JSON_PATH, "r", encoding="utf-8") as f:
    baseline = json.load(f)

baseline_dates = baseline["metadata"]["dates"]
baseline_dates_set = set(baseline_dates)
print(f"Baseline dates: {len(baseline_dates)} periods from {baseline_dates[0]} to {baseline_dates[-1]}")

# ── 2. Fetch AKShare data ────────────────────────────────────────────────────
print("Fetching profit sheet...")
profit = ak.stock_profit_sheet_by_report_em(symbol="SZ300498")
print("Fetching balance sheet...")
balance = ak.stock_balance_sheet_by_report_em(symbol="SZ300498")
print("Fetching cash flow sheet...")
cashflow = ak.stock_cash_flow_sheet_by_report_em(symbol="SZ300498")

def normalize_date(d):
    if hasattr(d, "strftime"):
        return d.strftime("%Y-%m-%d")
    return str(d)[:10]

for df in (profit, balance, cashflow):
    df["REPORT_DATE"] = df["REPORT_DATE"].apply(normalize_date)

# Filter to 40 dates
profit = profit[profit["REPORT_DATE"].isin(baseline_dates_set)].sort_values("REPORT_DATE", ascending=False).reset_index(drop=True)
balance = balance[balance["REPORT_DATE"].isin(baseline_dates_set)].sort_values("REPORT_DATE", ascending=False).reset_index(drop=True)
cashflow = cashflow[cashflow["REPORT_DATE"].isin(baseline_dates_set)].sort_values("REPORT_DATE", ascending=False).reset_index(drop=True)

print(f"AKShare profit rows: {len(profit)}, balance rows: {len(balance)}, cashflow rows: {len(cashflow)}")

DF_MAP = {"profit": profit, "balance": balance, "cashflow": cashflow}
SECTION_TO_SHEET = {"利润表": "profit", "资产负债表": "balance", "现金流量表": "cashflow"}

# ── 3. Field mapping: (section, label) -> (sheet, column) ───────────────────
# This avoids duplicate-key issues (e.g. 其他综合收益 appears in both 利润表 and 资产负债表)
FIELD_MAP = {
    # ── 利润表 ──
    ("利润表", "一、营业总收入"):        ("profit", "TOTAL_OPERATE_INCOME"),
    ("利润表", "营业收入"):              ("profit", "OPERATE_INCOME"),
    ("利润表", "利息收入"):              ("profit", "INTEREST_INCOME"),
    ("利润表", "已赚保费"):              ("profit", "EARNED_PREMIUM"),
    ("利润表", "手续费及佣金收入"):      ("profit", "FEE_COMMISSION_INCOME"),
    ("利润表", "其他业务收入"):          ("profit", "OTHER_BUSINESS_INCOME"),
    ("利润表", "营业总收入其他项目"):    ("profit", "TOI_OTHER"),
    ("利润表", "二、营业总成本"):        ("profit", "TOTAL_OPERATE_COST"),
    ("利润表", "营业成本"):              ("profit", "OPERATE_COST"),
    ("利润表", "利息支出"):              ("profit", "INTEREST_EXPENSE"),
    ("利润表", "手续费及佣金支出"):      ("profit", "FEE_COMMISSION_EXPENSE"),
    ("利润表", "研发费用"):              ("profit", "RESEARCH_EXPENSE"),
    ("利润表", "退保金"):                ("profit", "SURRENDER_VALUE"),
    ("利润表", "赔付支出净额"):          ("profit", "NET_COMPENSATE_EXPENSE"),
    ("利润表", "提取保险合同准备金净额"):("profit", "NET_CONTRACT_RESERVE"),
    ("利润表", "保单红利支出"):          ("profit", "POLICY_BONUS_EXPENSE"),
    ("利润表", "分保费用"):              ("profit", "REINSURE_EXPENSE"),
    ("利润表", "其他业务成本"):          ("profit", "OTHER_BUSINESS_COST"),
    ("利润表", "营业税金及附加"):        ("profit", "OPERATE_TAX_ADD"),
    ("利润表", "销售费用"):              ("profit", "SALE_EXPENSE"),
    ("利润表", "管理费用"):              ("profit", "MANAGE_EXPENSE"),
    ("利润表", "财务费用"):              ("profit", "FINANCE_EXPENSE"),
    ("利润表", "利息费用"):              ("profit", "FE_INTEREST_EXPENSE"),
    ("利润表", "资产减值损失"):          ("profit", "ASSET_IMPAIRMENT_LOSS"),
    ("利润表", "信用减值损失"):          ("profit", "CREDIT_IMPAIRMENT_LOSS"),
    ("利润表", "营业总成本其他项目"):    ("profit", "TOC_OTHER"),
    ("利润表", "公允价值变动收益"):      ("profit", "FAIRVALUE_CHANGE_INCOME"),
    ("利润表", "投资收益"):              ("profit", "INVEST_INCOME"),
    ("利润表", "对联营企业和合营企业的投资收益"): ("profit", "INVEST_JOINT_INCOME"),
    ("利润表", "净敞口套期收益"):        ("profit", "NET_EXPOSURE_INCOME"),
    ("利润表", "汇兑收益"):              ("profit", "EXCHANGE_INCOME"),
    ("利润表", "资产处置收益"):          ("profit", "ASSET_DISPOSAL_INCOME"),
    ("利润表", "其他收益"):              ("profit", "OTHER_INCOME"),
    ("利润表", "营业利润其他项目"):      ("profit", "OPERATE_PROFIT_OTHER"),
    ("利润表", "营业利润平衡项目"):      ("profit", "OPERATE_PROFIT_BALANCE"),
    ("利润表", "四、营业利润"):          ("profit", "OPERATE_PROFIT"),
    ("利润表", "营业外收入"):            ("profit", "NONBUSINESS_INCOME"),
    ("利润表", "非流动资产处置利得"):    ("profit", "NONCURRENT_DISPOSAL_INCOME"),
    ("利润表", "营业外支出"):            ("profit", "NONBUSINESS_EXPENSE"),
    ("利润表", "非流动资产处置净损失"):  ("profit", "NONCURRENT_DISPOSAL_LOSS"),
    ("利润表", "影响利润总额的其他项目"):("profit", "EFFECT_TP_OTHER"),
    ("利润表", "利润总额平衡项目"):      ("profit", "TOTAL_PROFIT_BALANCE"),
    ("利润表", "五、利润总额"):          ("profit", "TOTAL_PROFIT"),
    ("利润表", "所得税"):                ("profit", "INCOME_TAX"),
    ("利润表", "影响净利润的其他项目"):  ("profit", "EFFECT_NETPROFIT_OTHER"),
    ("利润表", "净利润差额(合计平衡项目2)"): ("profit", "EFFECT_NETPROFIT_BALANCE"),
    ("利润表", "未确认投资损失"):        ("profit", "UNCONFIRM_INVEST_LOSS"),
    ("利润表", "六、净利润"):            ("profit", "NETPROFIT"),
    ("利润表", "持续经营净利润"):        ("profit", "CONTINUED_NETPROFIT"),
    ("利润表", "终止经营净利润"):        ("profit", "DISCONTINUED_NETPROFIT"),
    ("利润表", "被合并方在合并前实现利润"): ("profit", "PRECOMBINE_PROFIT"),
    ("利润表", "归属于母公司股东的净利润"): ("profit", "PARENT_NETPROFIT"),
    ("利润表", "少数股东损益"):          ("profit", "MINORITY_INTEREST"),
    ("利润表", "净利润其他项目"):        ("profit", "NETPROFIT_OTHER"),
    ("利润表", "净利润差额(合计平衡项目)"): ("profit", "NETPROFIT_BALANCE"),
    ("利润表", "(一) 基本每股收益"):     ("profit", "BASIC_EPS"),
    ("利润表", "(二) 稀释每股收益"):     ("profit", "DILUTED_EPS"),
    ("利润表", "其他综合收益"):          ("profit", "OTHER_COMPRE_INCOME"),
    ("利润表", "归属于母公司股东的其他综合收益"): ("profit", "PARENT_OCI"),
    ("利润表", "归属于少数股东的其他综合收益"):   ("profit", "MINORITY_OCI"),
    ("利润表", "综合收益总额"):          ("profit", "TOTAL_COMPRE_INCOME"),
    ("利润表", "归属于母公司所有者的综合收益总额"): ("profit", "PARENT_TCI"),
    ("利润表", "归属于少数股东的综合收益总额"):   ("profit", "MINORITY_TCI"),
    ("利润表", "以摊余成本计量的金融资产终止确认收益"): ("profit", "ACF_END_INCOME"),

    # ── 资产负债表 ──
    ("资产负债表", "货币资金"):              ("balance", "MONETARYFUNDS"),
    ("资产负债表", "应收票据"):              ("balance", "NOTE_RECE"),
    ("资产负债表", "应收账款"):              ("balance", "ACCOUNTS_RECE"),
    ("资产负债表", "应收票据及应收账款"):    ("balance", "NOTE_ACCOUNTS_RECE"),
    ("资产负债表", "预付款项"):              ("balance", "PREPAYMENT"),
    ("资产负债表", "其他应收款合计"):        ("balance", "TOTAL_OTHER_RECE"),
    ("资产负债表", "其中:应收利息"):         ("balance", "INTEREST_RECE"),
    ("资产负债表", "其中:应收股利"):         ("balance", "DIVIDEND_RECE"),
    ("资产负债表", "其中:其他应收款"):       ("balance", "OTHER_RECE"),
    ("资产负债表", "存货"):                  ("balance", "INVENTORY"),
    ("资产负债表", "合同资产"):              ("balance", "CONTRACT_ASSET"),
    ("资产负债表", "其他流动资产"):          ("balance", "OTHER_CURRENT_ASSET"),
    ("资产负债表", "流动资产合计"):          ("balance", "TOTAL_CURRENT_ASSETS"),
    ("资产负债表", "长期股权投资"):          ("balance", "LONG_EQUITY_INVEST"),
    ("资产负债表", "固定资产"):              ("balance", "FIXED_ASSET"),
    ("资产负债表", "在建工程"):              ("balance", "CIP"),
    ("资产负债表", "生产性生物资产"):        ("balance", "PRODUCTIVE_BIOLOGY_ASSET"),
    ("资产负债表", "使用权资产"):            ("balance", "USERIGHT_ASSET"),
    ("资产负债表", "无形资产"):              ("balance", "INTANGIBLE_ASSET"),
    ("资产负债表", "开发支出"):              ("balance", "DEVELOP_EXPENSE"),
    ("资产负债表", "商誉"):                  ("balance", "GOODWILL"),
    ("资产负债表", "长期待摊费用"):          ("balance", "LONG_PREPAID_EXPENSE"),
    ("资产负债表", "递延所得税资产"):        ("balance", "DEFER_TAX_ASSET"),
    ("资产负债表", "其他非流动资产"):        ("balance", "OTHER_NONCURRENT_ASSET"),
    ("资产负债表", "非流动资产合计"):        ("balance", "TOTAL_NONCURRENT_ASSETS"),
    ("资产负债表", "资产总计"):              ("balance", "TOTAL_ASSETS"),
    ("资产负债表", "资产合计"):              ("balance", "TOTAL_ASSETS"),
    ("资产负债表", "短期借款"):              ("balance", "SHORT_LOAN"),
    ("资产负债表", "应付票据"):              ("balance", "NOTE_PAYABLE"),
    ("资产负债表", "应付账款"):              ("balance", "ACCOUNTS_PAYABLE"),
    ("资产负债表", "应付票据及应付账款"):    ("balance", "NOTE_ACCOUNTS_PAYABLE"),
    ("资产负债表", "预收款项"):              ("balance", "ADVANCE_RECEIVABLES"),
    ("资产负债表", "合同负债"):              ("balance", "CONTRACT_LIAB"),
    ("资产负债表", "应付职工薪酬"):          ("balance", "STAFF_SALARY_PAYABLE"),
    ("资产负债表", "应交税费"):              ("balance", "TAX_PAYABLE"),
    ("资产负债表", "其他应付款合计"):        ("balance", "TOTAL_OTHER_PAYABLE"),
    ("资产负债表", "其中:应付利息"):         ("balance", "INTEREST_PAYABLE"),
    ("资产负债表", "其中:应付股利"):         ("balance", "DIVIDEND_PAYABLE"),
    ("资产负债表", "其中:其他应付款"):       ("balance", "OTHER_PAYABLE"),
    ("资产负债表", "其他流动负债"):          ("balance", "OTHER_CURRENT_LIAB"),
    ("资产负债表", "流动负债合计"):          ("balance", "TOTAL_CURRENT_LIAB"),
    ("资产负债表", "长期借款"):              ("balance", "LONG_LOAN"),
    ("资产负债表", "应付债券"):              ("balance", "BOND_PAYABLE"),
    ("资产负债表", "租赁负债"):              ("balance", "LEASE_LIAB"),
    ("资产负债表", "长期应付款"):            ("balance", "LONG_PAYABLE"),
    ("资产负债表", "长期应付职工薪酬"):      ("balance", "LONG_STAFFSALARY_PAYABLE"),
    ("资产负债表", "专项应付款"):            ("balance", "SPECIAL_PAYABLE"),
    ("资产负债表", "预计负债"):              ("balance", "PREDICT_LIAB"),
    ("资产负债表", "递延收益"):              ("balance", "DEFER_INCOME"),
    ("资产负债表", "递延所得税负债"):        ("balance", "DEFER_TAX_LIAB"),
    ("资产负债表", "其他非流动负债"):        ("balance", "OTHER_NONCURRENT_LIAB"),
    ("资产负债表", "非流动负债合计"):        ("balance", "TOTAL_NONCURRENT_LIAB"),
    ("资产负债表", "负债合计"):              ("balance", "TOTAL_LIABILITIES"),
    ("资产负债表", "实收资本(股本)"):        ("balance", "SHARE_CAPITAL"),
    ("资产负债表", "资本公积金"):            ("balance", "CAPITAL_RESERVE"),
    ("资产负债表", "库存股"):                ("balance", "TREASURY_SHARES"),
    ("资产负债表", "其他综合收益"):          ("balance", "OTHER_COMPRE_INCOME"),
    ("资产负债表", "盈余公积"):              ("balance", "SURPLUS_RESERVE"),
    ("资产负债表", "未分配利润"):            ("balance", "UNASSIGN_RPOFIT"),
    ("资产负债表", "少数股东权益"):          ("balance", "MINORITY_EQUITY"),
    ("资产负债表", "股东权益合计"):          ("balance", "TOTAL_EQUITY"),
    ("资产负债表", "归属于母公司股东权益合计"): ("balance", "TOTAL_PARENT_EQUITY"),
    ("资产负债表", "负债和股东权益合计"):    ("balance", "TOTAL_LIAB_EQUITY"),

    # ── 现金流量表 ──
    ("现金流量表", "销售商品、提供劳务收到的现金"): ("cashflow", "SALES_SERVICES"),
    ("现金流量表", "收到的税费返还"):        ("cashflow", "RECEIVE_TAX_REFUND"),
    ("现金流量表", "收到其他与经营活动有关的现金"): ("cashflow", "RECEIVE_OTHER_OPERATE"),
    ("现金流量表", "经营活动现金流入其他项目"): ("cashflow", "OPERATE_INFLOW_OTHER"),
    ("现金流量表", "经营活动现金流入平衡项目"): ("cashflow", "OPERATE_INFLOW_BALANCE"),
    ("现金流量表", "经营活动现金流入小计"):  ("cashflow", "TOTAL_OPERATE_INFLOW"),
    ("现金流量表", "购买商品、接受劳务支付的现金"): ("cashflow", "BUY_SERVICES"),
    ("现金流量表", "支付给职工以及为职工支付的现金"): ("cashflow", "PAY_STAFF_CASH"),
    ("现金流量表", "支付的各项税费"):        ("cashflow", "PAY_ALL_TAX"),
    ("现金流量表", "支付其他与经营活动有关的现金"): ("cashflow", "PAY_OTHER_OPERATE"),
    ("现金流量表", "经营活动现金流出其他项目"): ("cashflow", "OPERATE_OUTFLOW_OTHER"),
    ("现金流量表", "经营活动现金流出平衡项目"): ("cashflow", "OPERATE_OUTFLOW_BALANCE"),
    ("现金流量表", "经营活动现金流出小计"):  ("cashflow", "TOTAL_OPERATE_OUTFLOW"),
    ("现金流量表", "经营活动产生的现金流量净额其他项目"): ("cashflow", "OPERATE_NETCASH_OTHER"),
    ("现金流量表", "经营活动现金流量净额平衡项目"): ("cashflow", "OPERATE_NETCASH_BALANCE"),
    ("现金流量表", "经营活动产生的现金流量净额"): ("cashflow", "NETCASH_OPERATE"),
    ("现金流量表", "收回投资收到的现金"):    ("cashflow", "WITHDRAW_INVEST"),
    ("现金流量表", "取得投资收益收到的现金"): ("cashflow", "RECEIVE_INVEST_INCOME"),
    ("现金流量表", "处置固定资产、无形资产和其他长期资产收回的现金净额"): ("cashflow", "DISPOSAL_LONG_ASSET"),
    ("现金流量表", "处置子公司及其他营业单位收到的现金净额"): ("cashflow", "DISPOSAL_SUBSIDIARY_OTHER"),
    ("现金流量表", "减少质押和定期存款所收到的现金"): ("cashflow", "REDUCE_PLEDGE_TIMEDEPOSITS"),
    ("现金流量表", "收到其他与投资活动有关的现金"): ("cashflow", "RECEIVE_OTHER_INVEST"),
    ("现金流量表", "投资活动现金流入其他项目"): ("cashflow", "INVEST_INFLOW_OTHER"),
    ("现金流量表", "投资活动现金流入平衡项目"): ("cashflow", "INVEST_INFLOW_BALANCE"),
    ("现金流量表", "投资活动现金流入小计"):  ("cashflow", "TOTAL_INVEST_INFLOW"),
    ("现金流量表", "购建固定资产、无形资产和其他长期资产支付的现金"): ("cashflow", "CONSTRUCT_LONG_ASSET"),
    ("现金流量表", "投资支付的现金"):        ("cashflow", "INVEST_PAY_CASH"),
    ("现金流量表", "质押贷款净增加额"):      ("cashflow", "PLEDGE_LOAN_ADD"),
    ("现金流量表", "取得子公司及其他营业单位支付的现金净额"): ("cashflow", "OBTAIN_SUBSIDIARY_OTHER"),
    ("现金流量表", "增加质押和定期存款所支付的现金"): ("cashflow", "ADD_PLEDGE_TIMEDEPOSITS"),
    ("现金流量表", "支付其他与投资活动有关的现金"): ("cashflow", "PAY_OTHER_INVEST"),
    ("现金流量表", "投资活动现金流出其他项目"): ("cashflow", "INVEST_OUTFLOW_OTHER"),
    ("现金流量表", "投资活动现金流出平衡项目"): ("cashflow", "INVEST_OUTFLOW_BALANCE"),
    ("现金流量表", "投资活动现金流出小计"):  ("cashflow", "TOTAL_INVEST_OUTFLOW"),
    ("现金流量表", "投资活动产生的现金流量净额其他项目"): ("cashflow", "INVEST_NETCASH_OTHER"),
    ("现金流量表", "投资活动产生的现金流量净额平衡项目"): ("cashflow", "INVEST_NETCASH_BALANCE"),
    ("现金流量表", "投资活动产生的现金流量净额"): ("cashflow", "NETCASH_INVEST"),
    ("现金流量表", "吸收投资收到的现金"):    ("cashflow", "ACCEPT_INVEST_CASH"),
    ("现金流量表", "其中:子公司吸收少数股东投资收到的现金"): ("cashflow", "SUBSIDIARY_ACCEPT_INVEST"),
    ("现金流量表", "取得借款收到的现金"):    ("cashflow", "RECEIVE_LOAN_CASH"),
    ("现金流量表", "发行债券收到的现金"):    ("cashflow", "ISSUE_BOND"),
    ("现金流量表", "收到其他与筹资活动有关的现金"): ("cashflow", "RECEIVE_OTHER_FINANCE"),
    ("现金流量表", "筹资活动现金流入其他项目"): ("cashflow", "FINANCE_INFLOW_OTHER"),
    ("现金流量表", "筹资活动现金流入平衡项目"): ("cashflow", "FINANCE_INFLOW_BALANCE"),
    ("现金流量表", "筹资活动现金流入小计"):  ("cashflow", "TOTAL_FINANCE_INFLOW"),
    ("现金流量表", "偿还债务支付的现金"):    ("cashflow", "PAY_DEBT_CASH"),
    ("现金流量表", "分配股利、利润或偿付利息支付的现金"): ("cashflow", "ASSIGN_DIVIDEND_PORFIT"),
    ("现金流量表", "子公司支付给少数股东的股利、利润"): ("cashflow", "SUBSIDIARY_PAY_DIVIDEND"),
    ("现金流量表", "购买子公司少数股权而支付的现金"): ("cashflow", "BUY_SUBSIDIARY_EQUITY"),
    ("现金流量表", "支付其他与筹资活动有关的现金"): ("cashflow", "PAY_OTHER_FINANCE"),
    ("现金流量表", "其中：子公司减资支付给少数股东的现金"): ("cashflow", "SUBSIDIARY_REDUCE_CASH"),
    ("现金流量表", "筹资活动现金流出其他项目"): ("cashflow", "FINANCE_OUTFLOW_OTHER"),
    ("现金流量表", "筹资活动现金流出平衡项目"): ("cashflow", "FINANCE_OUTFLOW_BALANCE"),
    ("现金流量表", "筹资活动现金流出小计"):  ("cashflow", "TOTAL_FINANCE_OUTFLOW"),
    ("现金流量表", "筹资活动产生的现金流量净额其他项目"): ("cashflow", "FINANCE_NETCASH_OTHER"),
    ("现金流量表", "筹资活动产生的现金流量净额平衡项目"): ("cashflow", "FINANCE_NETCASH_BALANCE"),
    ("现金流量表", "筹资活动产生的现金流量净额"): ("cashflow", "NETCASH_FINANCE"),
    ("现金流量表", "汇率变动对现金及现金等价物的影响"): ("cashflow", "RATE_CHANGE_EFFECT"),
    ("现金流量表", "现金及现金等价物净增加额其他项目"): ("cashflow", "CCE_ADD_OTHER"),
    ("现金流量表", "现金及现金等价物净增加额平衡项目"): ("cashflow", "CCE_ADD_BALANCE"),
    ("现金流量表", "现金及现金等价物净增加额"): ("cashflow", "CCE_ADD"),
    ("现金流量表", "期初现金及现金等价物余额"): ("cashflow", "BEGIN_CCE"),
    ("现金流量表", "期末现金及现金等价物余额其他项目"): ("cashflow", "END_CCE_OTHER"),
    ("现金流量表", "期末现金及现金等价物余额平衡项目"): ("cashflow", "END_CCE_BALANCE"),
    ("现金流量表", "期末现金及现金等价物余额"): ("cashflow", "END_CCE"),
    ("现金流量表", "净利润-现金流量表"):     ("cashflow", "NETPROFIT"),
    ("现金流量表", "资产减值准备"):          ("cashflow", "ASSET_IMPAIRMENT"),
    ("现金流量表", "固定资产和投资性房地产折旧"): ("cashflow", "FA_IR_DEPR"),
    ("现金流量表", "固定资产折旧、油气资产折耗、生产性生物资产折旧"): ("cashflow", "IR_DEPR"),
    ("现金流量表", "投资性房地产折旧"):      ("cashflow", "OILGAS_BIOLOGY_DEPR"),
    ("现金流量表", "无形资产摊销"):          ("cashflow", "IA_AMORTIZE"),
    ("现金流量表", "长期待摊费用摊销"):      ("cashflow", "LPE_AMORTIZE"),
    ("现金流量表", "递延收益摊销"):          ("cashflow", "DEFER_INCOME_AMORTIZE"),
    ("现金流量表", "待摊费用的减少"):        ("cashflow", "PREPAID_EXPENSE_REDUCE"),
    ("现金流量表", "预提费用的增加"):        ("cashflow", "ACCRUED_EXPENSE_ADD"),
    ("现金流量表", "处置固定资产、无形资产和其他长期资产的损失"): ("cashflow", "DISPOSAL_LONGASSET_LOSS"),
    ("现金流量表", "固定资产报废损失"):      ("cashflow", "FA_SCRAP_LOSS"),
    ("现金流量表", "公允价值变动损失"):      ("cashflow", "FAIRVALUE_CHANGE_LOSS"),
    ("现金流量表", "财务费用"):              ("cashflow", "FINANCE_EXPENSE"),
    ("现金流量表", "投资损失"):              ("cashflow", "INVEST_LOSS"),
    ("现金流量表", "递延所得税"):            ("cashflow", "DEFER_TAX"),
    ("现金流量表", "递延所得税资产减少"):    ("cashflow", "DT_ASSET_REDUCE"),
    ("现金流量表", "递延所得税负债增加"):    ("cashflow", "DT_LIAB_ADD"),
    ("现金流量表", "预计负债的增加"):        ("cashflow", "PREDICT_LIAB_ADD"),
    ("现金流量表", "存货的减少"):            ("cashflow", "INVENTORY_REDUCE"),
    ("现金流量表", "经营性应收项目的减少"):  ("cashflow", "OPERATE_RECE_REDUCE"),
    ("现金流量表", "经营性应付项目的增加"):  ("cashflow", "OPERATE_PAYABLE_ADD"),
    ("现金流量表", "其他"):                  ("cashflow", "OTHER"),
    ("现金流量表", "经营活动现金流量净额其他项目"): ("cashflow", "OPERATE_NETCASH_OTHERNOTE"),
    ("现金流量表", "间接法-经营活动产生的现金流量净额"): ("cashflow", "NETCASH_OPERATENOTE"),
    ("现金流量表", "债务转为资本"):          ("cashflow", "DEBT_TRANSFER_CAPITAL"),
    ("现金流量表", "一年内到期的可转换公司债券"): ("cashflow", "CONVERT_BOND_1YEAR"),
    ("现金流量表", "融资租入固定资产"):      ("cashflow", "FINLEASE_OBTAIN_FA"),
    ("现金流量表", "不涉及现金收支的投资和筹资活动金额其他项目"): ("cashflow", "UNINVOLVE_INVESTFIN_OTHER"),
    ("现金流量表", "现金的期末余额"):        ("cashflow", "END_CASH"),
    ("现金流量表", "现金的期初余额"):        ("cashflow", "BEGIN_CASH"),
    ("现金流量表", "现金等价物的期末余额"):  ("cashflow", "END_CASH_EQUIVALENTS"),
    ("现金流量表", "现金等价物的期初余额"):  ("cashflow", "BEGIN_CASH_EQUIVALENTS"),
    ("现金流量表", "间接法-现金及现金等价物的净增加额"): ("cashflow", "CCE_ADDNOTE"),
    ("现金流量表", "信用减值损失"):          ("cashflow", "CREDIT_IMPAIRMENT_INCOME"),
}

# ── 4. Validate mapping: check which columns exist ───────────────────────────
columns_by_df = {
    "profit": set(profit.columns),
    "balance": set(balance.columns),
    "cashflow": set(cashflow.columns),
}

valid_mapped = {}
missing_columns = {}
for key, (sheet, col) in FIELD_MAP.items():
    if col in columns_by_df[sheet]:
        valid_mapped[key] = (sheet, col)
    else:
        missing_columns[key] = (sheet, col)

print(f"\n{'='*70}")
print(f"Mapped fields with existing AKShare columns: {len(valid_mapped)} / {len(FIELD_MAP)}")
print(f"Mapped fields with MISSING columns: {len(missing_columns)}")
if missing_columns:
    print("  Missing columns (will be treated as unmapped):")
    for (section, label), (sheet, col) in missing_columns.items():
        print(f"    [{section}] {label} -> {sheet}.{col}")

# ── 5. Compare values ────────────────────────────────────────────────────────
results = []

for (section, label), (sheet, col) in valid_mapped.items():
    df = DF_MAP[sheet]
    excel_vals = baseline["sections"][section].get(label, {}).get("values", [])
    if len(excel_vals) != len(baseline_dates):
        continue  # skip if unexpected length

    ak_vals = []
    for date in baseline_dates:
        row = df[df["REPORT_DATE"] == date]
        if row.empty:
            ak_vals.append(None)
        else:
            val = row.iloc[0][col]
            try:
                if pd.isna(val):
                    ak_vals.append(None)
                else:
                    ak_vals.append(float(val) / SCALE)
            except (ValueError, TypeError):
                ak_vals.append(None)

    matched = 0
    compared = 0
    mismatches = []
    mismatch_dates = []
    for idx, (ev, av) in enumerate(zip(excel_vals, ak_vals)):
        if av is None:
            continue
        compared += 1
        if ev == 0.0 and av == 0.0:
            matched += 1
        elif abs(ev - av) <= TOLERANCE:
            matched += 1
        else:
            if len(mismatches) < 3:
                mismatches.append((baseline_dates[idx], ev, av, abs(ev - av)))
            mismatch_dates.append(baseline_dates[idx])

    results.append({
        "section": section,
        "label": label,
        "sheet": sheet,
        "col": col,
        "compared": compared,
        "matched": matched,
        "mismatches": mismatches,
        "mismatch_dates": mismatch_dates,
    })

# ── 6. Report summary ────────────────────────────────────────────────────────
total_compared = sum(r["compared"] for r in results)
total_matched = sum(r["matched"] for r in results)

print(f"\n{'='*70}")
print("VALUE COMPARISON SUMMARY")
print(f"{'='*70}")
print(f"Total mapped fields validated:       {len(results)}")
print(f"Total values compared (cells):       {total_compared}")
print(f"Total values matched (<=1e-6):       {total_matched}")
if total_compared > 0:
    print(f"Match rate:                          {total_matched / total_compared * 100:.2f}%")

fully_matched = [r for r in results if r["compared"] > 0 and r["matched"] == r["compared"]]
partially_matched = [r for r in results if r["compared"] > 0 and 0 < r["matched"] < r["compared"]]
zero_matched = [r for r in results if r["compared"] > 0 and r["matched"] == 0]
not_compared = [r for r in results if r["compared"] == 0]

print(f"\nBreakdown:")
print(f"  Fully matched fields:     {len(fully_matched)}")
print(f"  Partially matched fields: {len(partially_matched)}")
print(f"  Zero-matched fields:      {len(zero_matched)}")
print(f"  No comparable data:       {len(not_compared)}")

if fully_matched:
    print(f"\n--- Fully matched fields ({len(fully_matched)}) ---")
    for r in fully_matched:
        print(f"  [{r['section']}] {r['label']} -> {r['col']}")

if partially_matched:
    print(f"\n--- Partially matched fields ({len(partially_matched)}) ---")
    for r in partially_matched:
        date_info = ", ".join(sorted(set(r["mismatch_dates"]))[:5])
        print(f"  [{r['section']}] {r['label']} -> {r['col']}  ({r['matched']}/{r['compared']} matched)")
        if date_info:
            print(f"      mismatch dates: {date_info}{'...' if len(r['mismatch_dates']) > 5 else ''}")
        for date, ev, av, diff in r["mismatches"]:
            print(f"      {date}: Excel={ev:+.8f}  AKShare={av:+.8f}  diff={diff:.8f}")

if zero_matched:
    print(f"\n--- Zero-matched fields ({len(zero_matched)}) ---")
    for r in zero_matched:
        print(f"  [{r['section']}] {r['label']} -> {r['col']}  (0/{r['compared']} matched)")
        for date, ev, av, diff in r["mismatches"]:
            print(f"      {date}: Excel={ev:+.8f}  AKShare={av:+.8f}  diff={diff:.8f}")

if not_compared:
    print(f"\n--- Fields with no comparable data ({len(not_compared)}) ---")
    for r in not_compared:
        print(f"  [{r['section']}] {r['label']} -> {r['col']}")

# ── 7. Unmapped Excel fields (whether intentionally or because column missing) ─
mapped_labels_per_section = {}
for (section, label) in valid_mapped:
    mapped_labels_per_section.setdefault(section, set()).add(label)

all_excel_fields = []
for section, fields in baseline["sections"].items():
    for label in fields:
        all_excel_fields.append((section, label))

unmapped = [(s, l) for s, l in all_excel_fields if l not in mapped_labels_per_section.get(s, set())]

print(f"\n{'='*70}")
print(f"Unmapped Excel fields: {len(unmapped)} / {len(all_excel_fields)}")
print(f"{'='*70}")
for section, label in unmapped:
    print(f"  [{section}] {label}")
