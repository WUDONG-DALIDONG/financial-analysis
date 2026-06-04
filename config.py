"""配置文件：字段映射、报表类型、常量定义。"""

import os

# ── 项目根目录 ───────────────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# ── 数据单位转换 ───────────────────────────────────────────────────────────
UNIT_SCALE = 1e8  # AKShare 返回元，转为亿元

# ── 报表配置：报表类型 -> AKShare 函数名 ────────────────────────────────────
REPORT_CONFIG = {
    "利润表": {
        "api_name": "stock_profit_sheet_by_report_em",
        "description": "合并报表 - 利润表",
    },
    "资产负债表": {
        "api_name": "stock_balance_sheet_by_report_em",
        "description": "合并报表 - 资产负债表",
    },
    "现金流量表": {
        "api_name": "stock_cash_flow_sheet_by_report_em",
        "description": "合并报表 - 现金流量表",
    },
}

# ── 字段映射表：(报表类型, 英文列名) -> 中文字段名 ───────────────────────────
# 仅用于展示友好的中文名称；未在表中列出的字段则保留其原始英文名。
FIELD_MAP = {}
FIELD_ORDER = {}  # 报表类型 -> [英文列名列表]，记录注册顺序


def _register(report_type, en_name, cn_name):
    """注册字段中英文映射（同时记录排列顺序）。"""
    FIELD_MAP[(report_type, en_name)] = cn_name
    FIELD_ORDER.setdefault(report_type, []).append(en_name)


# ══════════════════════════════════════════════════════════════════════════════
# 一、利润表
# ══════════════════════════════════════════════════════════════════════════════
# 营业总收入
_register("利润表", "TOTAL_OPERATE_INCOME", "一、营业总收入")
_register("利润表", "OPERATE_INCOME", "营业收入")
_register("利润表", "INTEREST_INCOME", "利息收入")
_register("利润表", "EARNED_PREMIUM", "已赚保费")
_register("利润表", "FEE_COMMISSION_INCOME", "手续费及佣金收入")
_register("利润表", "OTHER_BUSINESS_INCOME", "其他业务收入")
_register("利润表", "TOI_OTHER", "营业总收入其他项目")

# 营业总成本
_register("利润表", "TOTAL_OPERATE_COST", "二、营业总成本")
_register("利润表", "OPERATE_COST", "营业成本")
_register("利润表", "INTEREST_EXPENSE", "利息支出")
_register("利润表", "FEE_COMMISSION_EXPENSE", "手续费及佣金支出")
_register("利润表", "RESEARCH_EXPENSE", "研发费用")
_register("利润表", "SURRENDER_VALUE", "退保金")
_register("利润表", "NET_COMPENSATE_EXPENSE", "赔付支出净额")
_register("利润表", "NET_CONTRACT_RESERVE", "提取保险合同准备金净额")
_register("利润表", "POLICY_BONUS_EXPENSE", "保单红利支出")
_register("利润表", "REINSURE_EXPENSE", "分保费用")
_register("利润表", "OTHER_BUSINESS_COST", "其他业务成本")
_register("利润表", "OPERATE_TAX_ADD", "营业税金及附加")
_register("利润表", "SALE_EXPENSE", "销售费用")
_register("利润表", "MANAGE_EXPENSE", "管理费用")
_register("利润表", "ME_RESEARCH_EXPENSE", "研发费用(管理费用明细)")
_register("利润表", "FINANCE_EXPENSE", "财务费用")
_register("利润表", "FE_INTEREST_EXPENSE", "利息费用")
_register("利润表", "FE_INTEREST_INCOME", "利息收入(财务费用明细)")
_register("利润表", "ASSET_IMPAIRMENT_LOSS", "资产减值损失")
_register("利润表", "CREDIT_IMPAIRMENT_LOSS", "信用减值损失")
_register("利润表", "ASSET_IMPAIRMENT_INCOME", "资产减值收益")
_register("利润表", "CREDIT_IMPAIRMENT_INCOME", "信用减值收益")
_register("利润表", "TOC_OTHER", "营业总成本其他项目")

# 营业利润调整项目
_register("利润表", "FAIRVALUE_CHANGE_INCOME", "公允价值变动收益")
_register("利润表", "INVEST_INCOME", "投资收益")
_register("利润表", "INVEST_JOINT_INCOME", "对联营企业和合营企业的投资收益")
_register("利润表", "NET_EXPOSURE_INCOME", "净敞口套期收益")
_register("利润表", "EXCHANGE_INCOME", "汇兑收益")
_register("利润表", "ASSET_DISPOSAL_INCOME", "资产处置收益")
_register("利润表", "OTHER_INCOME", "其他收益")
_register("利润表", "ACF_END_INCOME", "以摊余成本计量的金融资产终止确认收益")
_register("利润表", "SETUP_PROFIT_CHANGE", "其他资产减值损失")

# 营业利润
_register("利润表", "OPERATE_PROFIT_OTHER", "营业利润其他项目")
_register("利润表", "OPERATE_PROFIT_BALANCE", "营业利润平衡项目")
_register("利润表", "OPERATE_PROFIT", "四、营业利润")

# 营业外收支
_register("利润表", "NONBUSINESS_INCOME", "营业外收入")
_register("利润表", "NONCURRENT_DISPOSAL_INCOME", "非流动资产处置利得")
_register("利润表", "NONBUSINESS_EXPENSE", "营业外支出")
_register("利润表", "NONCURRENT_DISPOSAL_LOSS", "非流动资产处置净损失")

# 利润总额
_register("利润表", "EFFECT_TP_OTHER", "影响利润总额的其他项目")
_register("利润表", "TOTAL_PROFIT_BALANCE", "利润总额平衡项目")
_register("利润表", "TOTAL_PROFIT", "五、利润总额")

# 所得税与净利润
_register("利润表", "INCOME_TAX", "所得税")
_register("利润表", "EFFECT_NETPROFIT_OTHER", "影响净利润的其他项目")
_register("利润表", "EFFECT_NETPROFIT_BALANCE", "净利润差额(合计平衡项目2)")
_register("利润表", "UNCONFIRM_INVEST_LOSS", "未确认投资损失")
_register("利润表", "NETPROFIT", "六、净利润")
_register("利润表", "CONTINUED_NETPROFIT", "持续经营净利润")
_register("利润表", "DISCONTINUED_NETPROFIT", "终止经营净利润")
_register("利润表", "PRECOMBINE_PROFIT", "被合并方在合并前实现利润")
_register("利润表", "PARENT_NETPROFIT", "归属于母公司股东的净利润")
_register("利润表", "DEDUCT_PARENT_NETPROFIT", "扣除非经常性损益后归属于母公司股东的净利润")
_register("利润表", "MINORITY_INTEREST", "少数股东损益")
_register("利润表", "NETPROFIT_OTHER", "净利润其他项目")
_register("利润表", "NETPROFIT_BALANCE", "净利润差额(合计平衡项目)")

# 每股收益
_register("利润表", "BASIC_EPS", "(一) 基本每股收益")
_register("利润表", "DILUTED_EPS", "(二) 稀释每股收益")

# 其他综合收益
_register("利润表", "OTHER_COMPRE_INCOME", "其他综合收益")
_register("利润表", "PARENT_OCI", "归属于母公司股东的其他综合收益")
_register("利润表", "PARENT_OCI_OTHER", "归属于母公司股东的其他综合收益其他项目")
_register("利润表", "PARENT_OCI_BALANCE", "归属于母公司股东的其他综合收益平衡项目")
_register("利润表", "MINORITY_OCI", "归属于少数股东的其他综合收益")
_register("利润表", "UNABLE_OCI", "不能重分类进损益的其他综合收益")
_register("利润表", "CREDITRISK_FAIRVALUE_CHANGE", "信用风险公允价值变动")
_register("利润表", "OTHERRIGHT_FAIRVALUE_CHANGE", "其他权益工具投资公允价值变动")
_register("利润表", "RIGHTLAW_UNABLE_OCI", "权益法下不能转损益的其他综合收益")
_register("利润表", "UNABLE_OCI_OTHER", "不能重分类进损益的其他综合收益其他项目")
_register("利润表", "UNABLE_OCI_BALANCE", "不能重分类进损益的其他综合收益平衡项目")
_register("利润表", "ABLE_OCI", "将重分类进损益的其他综合收益")
_register("利润表", "RIGHTLAW_ABLE_OCI", "权益法下可转损益的其他综合收益")
_register("利润表", "AFA_FAIRVALUE_CHANGE", "其他债权投资公允价值变动")
_register("利润表", "HMI_AFA", "其他债权投资减值准备")
_register("利润表", "CASHFLOW_HEDGE_VALID", "现金流量套期储备")
_register("利润表", "CREDITOR_FAIRVALUE_CHANGE", "债权投资公允价值变动")
_register("利润表", "CREDITOR_IMPAIRMENT_RESERVE", "债权投资减值准备")
_register("利润表", "FINANCE_OCI_AMT", "外币财务报表折算差额")
_register("利润表", "CONVERT_DIFF", "转换差异")
_register("利润表", "ABLE_OCI_OTHER", "将重分类进损益的其他综合收益其他项目")
_register("利润表", "ABLE_OCI_BALANCE", "将重分类进损益的其他综合收益平衡项目")
_register("利润表", "OCI_OTHER", "其他综合收益其他项目")
_register("利润表", "OCI_BALANCE", "其他综合收益平衡项目")

# 综合收益
_register("利润表", "TOTAL_COMPRE_INCOME", "综合收益总额")
_register("利润表", "PRECOMBINE_TCI", "被合并方在合并前实现综合收益")
_register("利润表", "EFFECT_TCI_BALANCE", "影响综合收益总额平衡项目")
_register("利润表", "TCI_OTHER", "综合收益总额其他项目")
_register("利润表", "TCI_BALANCE", "综合收益总额平衡项目")
_register("利润表", "PARENT_TCI", "归属于母公司所有者的综合收益总额")
_register("利润表", "MINORITY_TCI", "归属于少数股东的综合收益总额")


# ══════════════════════════════════════════════════════════════════════════════
# 二、资产负债表
# ══════════════════════════════════════════════════════════════════════════════
# 流动资产
_register("资产负债表", "MONETARYFUNDS", "货币资金")
_register("资产负债表", "SETTLE_EXCESS_RESERVE", "结算备付金")
_register("资产负债表", "LEND_FUND", "融出资金")
_register("资产负债表", "LEND_CAPITAL", "拆出资金")
_register("资产负债表", "TRADE_FINASSET", "交易性金融资产")
_register("资产负债表", "DERIVATIVE_FINASSET", "衍生金融资产")
_register("资产负债表", "NOTE_ACCOUNTS_RECE", "应收票据及应收账款")
_register("资产负债表", "NOTE_RECE", "其中：应收票据")
_register("资产负债表", "ACCOUNTS_RECE", "其中：应收账款")
_register("资产负债表", "FINANCE_RECE", "应收款项融资")
_register("资产负债表", "PREPAYMENT", "预付款项")
_register("资产负债表", "PREMIUM_RECE", "应收保费")
_register("资产负债表", "REINSURE_RECE", "应收分保账款")
_register("资产负债表", "REINSURE_CONTRACT_RESERVE", "应收分保合同准备金")
_register("资产负债表", "TOTAL_OTHER_RECE", "其他应收款合计")
_register("资产负债表", "INTEREST_RECE", "其中：应收利息")
_register("资产负债表", "DIVIDEND_RECE", "其中：应收股利")
_register("资产负债表", "OTHER_RECE", "其中：其他应收款")
_register("资产负债表", "EXPORT_REFUND_RECE", "应收出口退税")
_register("资产负债表", "SUBSIDY_RECE", "应收补贴款")
_register("资产负债表", "INTERNAL_RECE", "内部应收款")
_register("资产负债表", "BUYBACK_FINASSET", "买入返售金融资产")
_register("资产负债表", "INVENTORY", "存货")
_register("资产负债表", "CONTRACT_ASSET", "合同资产")
_register("资产负债表", "HOLD_SALE_ASSET", "划分为持有待售的资产")
_register("资产负债表", "NONCURRENT_ASSET_1YEAR", "一年内到期的非流动资产")
_register("资产负债表", "OTHER_CURRENT_ASSET", "其他流动资产")
_register("资产负债表", "TOTAL_OTHER_ASSET", "流动资产其他项目")
_register("资产负债表", "TOTAL_CURRENT_ASSETS_BALANCE", "流动资产平衡项目")
_register("资产负债表", "TOTAL_CURRENT_ASSETS", "流动资产合计")
_register("资产负债表", "CURRENT_ASSET_BALANCE", "流动资产合计平衡项目")
_register("资产负债表", "CURRENT_ASSET_OTHER", "流动资产合计其他项目")

# 非流动资产
_register("资产负债表", "LOAN_ADVANCES", "发放贷款及垫款")
_register("资产负债表", "CARRY_SALE_ASSET", "可供出售金融资产")
_register("资产负债表", "HELD_MATURITY_INVEST", "持有至到期投资")
_register("资产负债表", "LT_EQUITY_INVEST", "长期股权投资")
_register("资产负债表", "LT_RECE", "长期应收款")
_register("资产负债表", "INVEST_REALESTATE", "投资性房地产")
_register("资产负债表", "FIXED_ASSET", "固定资产")
_register("资产负债表", "FIXED_ASSET_DISPOSAL", "固定资产处置")
_register("资产负债表", "CIP_TOTAL", "在建工程合计")
_register("资产负债表", "CIP", "其中：在建工程")
_register("资产负债表", "ENGINE_MATERIAL", "其中：工程物资")
_register("资产负债表", "FINLEASE_ASSET", "固定资产清理")
_register("资产负债表", "PRODUCTIVE_BIOLOGY_ASSET", "生产性生物资产")
_register("资产负债表", "OILGAS_ASSET", "油气资产")
_register("资产负债表", "USERIGHT_ASSET", "使用权资产")
_register("资产负债表", "INTANGIBLE_ASSET", "无形资产")
_register("资产负债表", "DEVELOP_EXPENSE", "开发支出")
_register("资产负债表", "GOODWILL", "商誉")
_register("资产负债表", "LONG_PREPAID_EXPENSE", "长期待摊费用")
_register("资产负债表", "DEFER_TAX_ASSET", "递延所得税资产")
_register("资产负债表", "OTHER_NONCURRENT_ASSET", "其他非流动资产")
_register("资产负债表", "TOTAL_NONCURRENT_ASSET_BALANCE", "非流动资产平衡项目")
_register("资产负债表", "TOTAL_NONCURRENT_ASSETS", "非流动资产合计")
_register("资产负债表", "NONCURRENT_ASSET_BALANCE", "非流动资产合计平衡项目")
_register("资产负债表", "NONCURRENT_ASSET_OTHER", "非流动资产合计其他项目")

# 资产总计
_register("资产负债表", "TOTAL_ASSETS_BALANCE", "资产平衡项目")
_register("资产负债表", "TOTAL_ASSETS", "资产总计")
_register("资产负债表", "ASSET_BALANCE", "资产总计平衡项目")
_register("资产负债表", "ASSET_OTHER", "资产总计其他项目")

# 流动负债
_register("资产负债表", "SHORT_LOAN", "短期借款")
_register("资产负债表", "SHORT_FIN_PAYABLE", "短期应付金融负债")
_register("资产负债表", "BORROW_CENTRAL_BANK", "向中央银行借款")
_register("资产负债表", "DEPOSIT", "吸收存款及同业存放")
_register("资产负债表", "BORROW_FUND", "拆入资金")
_register("资产负债表", "TRADE_FINLIAB", "交易性金融负债")
_register("资产负债表", "DERIVATIVE_FINLIAB", "衍生金融负债")
_register("资产负债表", "NOTE_ACCOUNTS_PAYABLE", "应付票据及应付账款")
_register("资产负债表", "NOTE_PAYABLE", "其中：应付票据")
_register("资产负债表", "ACCOUNTS_PAYABLE", "其中：应付账款")
_register("资产负债表", "ADVANCE_RECEIVABLES", "预收款项")
_register("资产负债表", "CONTRACT_LIAB", "合同负债")
_register("资产负债表", "SALE_BUYBACK", "卖出回购金融资产款")
_register("资产负债表", "ACCEPT_DEPOSIT", "代理买卖证券款")
_register("资产负债表", "UNDERWRITE_SECURITIES", "代理承销证券款")
_register("资产负债表", "STAFF_SALARY_PAYABLE", "应付职工薪酬")
_register("资产负债表", "TAX_PAYABLE", "应交税费")
_register("资产负债表", "TOTAL_OTHER_PAYABLE", "其他应付款合计")
_register("资产负债表", "INTEREST_PAYABLE", "其中：应付利息")
_register("资产负债表", "DIVIDEND_PAYABLE", "其中：应付股利")
_register("资产负债表", "OTHER_PAYABLE", "其中：其他应付款")
_register("资产负债表", "DEFER_1YEAR", "一年内到期的非流动负债")
_register("资产负债表", "OTHER_CURRENT_LIAB", "其他流动负债")
_register("资产负债表", "TOTAL_CURRENT_LIAB_BALANCE", "流动负债平衡项目")
_register("资产负债表", "TOTAL_CURRENT_LIAB", "流动负债合计")
_register("资产负债表", "CURRENT_LIAB_BALANCE", "流动负债合计平衡项目")
_register("资产负债表", "CURRENT_LIAB_OTHER", "流动负债合计其他项目")

# 非流动负债
_register("资产负债表", "LONG_LOAN", "长期借款")
_register("资产负债表", "BOND_PAYABLE", "应付债券")
_register("资产负债表", "PREFER_SHARE_BOND", "其中：优先股(应付债券)")
_register("资产负债表", "PERPE_BOND", "其中：永续债(应付债券)")
_register("资产负债表", "LEASE_LIAB", "租赁负债")
_register("资产负债表", "LONG_PAYABLE", "长期应付款")
_register("资产负债表", "LONG_STAFFSALARY_PAYABLE", "长期应付职工薪酬")
_register("资产负债表", "SPECIAL_PAYABLE", "专项应付款")
_register("资产负债表", "PREDICT_LIAB", "预计负债")
_register("资产负债表", "DEFER_TAX_LIAB", "递延所得税负债")
_register("资产负债表", "DEFER_INCOME_NON", "递延收益")
_register("资产负债表", "DEFER_INCOME", "递延收益(非流动)")
_register("资产负债表", "DEFER_INCOME_1YEAR", "一年内到期的递延收益")
_register("资产负债表", "OTHER_NONCURRENT_LIAB", "其他非流动负债")
_register("资产负债表", "NONCURRENT_LIAB_1YEAR", "一年内到期的非流动负债")
_register("资产负债表", "TOTAL_NONCURRENT_LIAB_BALANCE", "非流动负债平衡项目")
_register("资产负债表", "TOTAL_NONCURRENT_LIAB", "非流动负债合计")
_register("资产负债表", "NONCURRENT_LIAB_BALANCE", "非流动负债合计平衡项目")
_register("资产负债表", "NONCURRENT_LIAB_OTHER", "非流动负债合计其他项目")

# 负债合计
_register("资产负债表", "TOTAL_LIABILITIES_BALANCE", "负债平衡项目")
_register("资产负债表", "TOTAL_LIABILITIES", "负债合计")
_register("资产负债表", "LIAB_BALANCE", "负债合计平衡项目")
_register("资产负债表", "LIAB_OTHER", "负债合计其他项目")

# 所有者权益
_register("资产负债表", "SHARE_CAPITAL", "实收资本(股本)")
_register("资产负债表", "OTHER_EQUITY", "其他权益工具")
_register("资产负债表", "OTHER_EQUITY_TOOL", "其他权益工具-其他")
_register("资产负债表", "PREFER_SHARE", "其中：优先股(其他权益工具)")
_register("资产负债表", "PERPE_SHARE", "其中：永续债(其他权益工具)")
_register("资产负债表", "OTHER_EQUITY_OTHER", "其中：其他(其他权益工具)")
_register("资产负债表", "CAPITAL_RESERVE", "资本公积金")
_register("资产负债表", "TREASURY_SHARES", "库存股")
_register("资产负债表", "OTHER_COMPRE_INCOME", "其他综合收益")
_register("资产负债表", "SPECIAL_RESERVE", "专项储备")
_register("资产负债表", "SURPLUS_RESERVE", "盈余公积")
_register("资产负债表", "GENERAL_RISK_RESERVE", "一般风险准备")
_register("资产负债表", "UNASSIGN_RPOFIT", "未分配利润")
_register("资产负债表", "FOREIGN_EXCHANGE_RESERVE", "外币报表折算差额")
_register("资产负债表", "TOTAL_PARENT_EQUITY_BALANCE", "归属于母公司股东权益平衡项目")
_register("资产负债表", "TOTAL_PARENT_EQUITY", "归属于母公司股东权益合计")
_register("资产负债表", "MINORITY_EQUITY", "少数股东权益")
_register("资产负债表", "TOTAL_EQUITY_OTHER", "股东权益其他项目")
_register("资产负债表", "TOTAL_EQUITY_BALANCE", "股权权益平衡项目")
_register("资产负债表", "TOTAL_EQUITY", "股东权益合计")
_register("资产负债表", "PARENT_EQUITY_BALANCE", "归属于母公司股东权益平衡")
_register("资产负债表", "PARENT_EQUITY_OTHER", "归属于母公司股东权益其他")
_register("资产负债表", "EQUITY_BALANCE", "股东权益合计平衡项目")
_register("资产负债表", "EQUITY_OTHER", "股东权益合计其他项目")

# 负债和股东权益合计
_register("资产负债表", "TOTAL_LIAB_EQUITY_OTHER", "负债和股东权益其他项目")
_register("资产负债表", "TOTAL_LIAB_EQUITY_BALANCE", "负债及股东权益平衡项目")
_register("资产负债表", "TOTAL_LIAB_EQUITY", "负债和股东权益合计")
_register("资产负债表", "LIAB_EQUITY_BALANCE", "负债和股东权益合计平衡")
_register("资产负债表", "LIAB_EQUITY_OTHER", "负债和股东权益合计其他")

# 补充字段
_register("资产负债表", "OTHER_EQUITY_INVEST", "其他权益工具投资")
_register("资产负债表", "OTHER_NONCURRENT_FINASSET", "其他非流动金融资产")
_register("资产负债表", "SHORT_BOND_PAYABLE", "应付短期债券")
_register("资产负债表", "REINSURE_PAYABLE", "应付分保账款")
_register("资产负债表", "INSURANCE_CONTRACT_RESERVE", "保险合同准备金")
_register("资产负债表", "INTERNAL_PAYABLE", "内部应付款")
_register("资产负债表", "PREDICT_CURRENT_LIAB", "预计流动负债")
_register("资产负债表", "HOLD_SALE_LIAB", "划分为持有待售的负债")
_register("资产负债表", "DIV_HOLDSALE_ASSET", "持有待售资产处置")
_register("资产负债表", "DIV_HOLDSALE_LIAB", "持有待售负债处置")
_register("资产负债表", "OIL_GAS_ASSET", "油气资产")
_register("资产负债表", "LONG_RECE", "长期应收款")
_register("资产负债表", "CONSUMPTIVE_BIOLOGICAL_ASSET", "消耗性生物资产")
_register("资产负债表", "PROJECT_MATERIAL", "工程物资")
_register("资产负债表", "AVAILABLE_SALE_FINASSET", "可供出售金融资产(新口)")
_register("资产负债表", "HOLD_MATURITY_INVEST", "持有至到期投资(新口)")
_register("资产负债表", "AMORTIZE_COST_FINASSET", "以摊余成本计量的金融资产")
_register("资产负债表", "AMORTIZE_COST_FINLIAB", "以摊余成本计量的金融负债")
_register("资产负债表", "AMORTIZE_COST_NCFINASSET", "以摊余成本计量的非流动金融资产")
_register("资产负债表", "AMORTIZE_COST_NCFINLIAB", "以摊余成本计量的非流动金融负债")
_register("资产负债表", "APPOINT_FVTPL_FINASSET", "指定为以公允价值计量且其变动计入当期损益的金融资产")
_register("资产负债表", "APPOINT_FVTPL_FINLIAB", "指定为以公允价值计量且其变动计入当期损益的金融负债")
_register("资产负债表", "FVTOCI_FINASSET", "以公允价值计量且其变动计入其他综合收益的金融资产")
_register("资产负债表", "FVTOCI_NCFINASSET", "以公允价值计量且其变动计入其他综合收益的非流动金融资产")
_register("资产负债表", "FVTPL_FINASSET", "以公允价值计量且其变动计入当期损益的金融资产")
_register("资产负债表", "FVTPL_FINLIAB", "以公允价值计量且其变动计入当期损益的金融负债")
_register("资产负债表", "TRADE_FINASSET_NOTFVTPL", "非交易性权益工具投资")
_register("资产负债表", "TRADE_FINLIAB_NOTFVTPL", "非交易性金融负债")
_register("资产负债表", "CREDITOR_INVEST", "债权投资")
_register("资产负债表", "OTHER_CREDITOR_INVEST", "其他债权投资")
_register("资产负债表", "ACCRUED_EXPENSE", "预提费用")
_register("资产负债表", "ASSIGN_CASH_DIVIDEND", "已宣告尚未发放的现金股利")
_register("资产负债表", "BUY_RESALE_FINASSET", "买入返售金融资产")
_register("资产负债表", "SELL_REPO_FINASSET", "卖出回购金融资产")
_register("资产负债表", "RC_RESERVE_RECE", "应收风险准备金")
_register("资产负债表", "EXPORT_REFUND_RECE", "应收出口退税")
_register("资产负债表", "FIN_FUND", "金融资金")
_register("资产负债表", "LOAN_PBC", "向人民银行借款")
_register("资产负债表", "ACCEPT_DEPOSIT_INTERBANK", "同业存放款项")
_register("资产负债表", "AGENT_TRADE_SECURITY", "代理交易证券")
_register("资产负债表", "AGENT_UNDERWRITE_SECURITY", "代理承销证券")
_register("资产负债表", "FEE_COMMISSION_PAYABLE", "应付手续费及佣金")
_register("资产负债表", "CONVERT_DIFF", "汇兑差额")
_register("资产负债表", "PERPETUAL_BOND", "永续债")
_register("资产负债表", "PERPETUAL_BOND_PAYBALE", "应付永续债")
_register("资产负债表", "PREFERRED_SHARES", "优先股")
_register("资产负债表", "PREFERRED_SHARES_PAYBALE", "应付优先股")
_register("资产负债表", "UNCONFIRM_INVEST_LOSS", "未确认投资损失")


# ══════════════════════════════════════════════════════════════════════════════
# 三、现金流量表
# ══════════════════════════════════════════════════════════════════════════════
# 经营活动流入
_register("现金流量表", "SALES_SERVICES", "销售商品、提供劳务收到的现金")
_register("现金流量表", "DEPOSIT_INTERBANK_ADD", "客户存款和同业存放款项净增加额")
_register("现金流量表", "BORROW_CENTRAL_BANK_ADD", "向中央银行借款净增加额")
_register("现金流量表", "FINANCIAL_ORG_ADD", "向其他金融机构拆入资金净增加额")
_register("现金流量表", "ORIGIC_PREMIUM", "收到原保险合同保费取得的现金")
_register("现金流量表", "RECEIVE_ORIGIC_PREMIUM", "收到原保险合同保费")
_register("现金流量表", "RECEIVE_REINSURE_NET", "收到再保险业务现金净额")
_register("现金流量表", "INSURE_INVEST", "保户储金及投资款净增加额")
_register("现金流量表", "INSURED_INVEST_ADD", "保户储金及投资款净增加额")
_register("现金流量表", "DISPOSAL_TFA", "处置交易性金融资产净增加额")
_register("现金流量表", "DISPOSAL_TFA_ADD", "处置交易性金融资产净增加额")
_register("现金流量表", "BORROW_FUND_ADD", "拆入资金净增加额")
_register("现金流量表", "LOAN_ADVANCE_REDUCE", "发放贷款及垫款的净减少额")
_register("现金流量表", "RECEIVE_TAX_REFUND", "收到的税费返还")
_register("现金流量表", "RECEIVE_OTHER_OPERATE", "收到其他与经营活动有关的现金")
_register("现金流量表", "RECEIVE_INTEREST_COMMISSION", "收到的利息及手续费")
_register("现金流量表", "OPERATE_INFLOW_OTHER", "经营活动现金流入其他项目")
_register("现金流量表", "OPERATE_INFLOW_BALANCE", "经营活动现金流入平衡项目")
_register("现金流量表", "TOTAL_OPERATE_INFLOW", "经营活动现金流入小计")

# 经营活动流出
_register("现金流量表", "BUY_SERVICES", "购买商品、接受劳务支付的现金")
_register("现金流量表", "LOAN_ADVANCE_ADD", "客户贷款及垫款净增加额")
_register("现金流量表", "DEPOSIT_INTERBANK_REDUCE", "存放中央银行和同业款项净增加额")
_register("现金流量表", "PAY_ORIGIC_PREMIUM", "支付原保险合同赔付款项的现金")
_register("现金流量表", "PAY_INTEREST_COMMISSION", "支付利息、手续费及佣金的现金")
_register("现金流量表", "PAY_POLICY_BONUS", "支付保单红利的现金")
_register("现金流量表", "PAY_ORIGIC_COMPENSATE", "支付原保险合同赔付")
_register("现金流量表", "PAY_STAFF_CASH", "支付给职工以及为职工支付的现金")
_register("现金流量表", "PAY_ALL_TAX", "支付的各项税费")
_register("现金流量表", "PAY_OTHER_OPERATE", "支付其他与经营活动有关的现金")
_register("现金流量表", "OPERATE_OUTFLOW_OTHER", "经营活动现金流出其他项目")
_register("现金流量表", "OPERATE_OUTFLOW_BALANCE", "经营活动现金流出平衡项目")
_register("现金流量表", "TOTAL_OPERATE_OUTFLOW", "经营活动现金流出小计")

# 经营活动净额
_register("现金流量表", "OPERATE_NETCASH_OTHER", "经营活动产生的现金流量净额其他项目")
_register("现金流量表", "OPERATE_NETCASH_BALANCE", "经营活动现金流量净额平衡项目")
_register("现金流量表", "NETCASH_OPERATE", "经营活动产生的现金流量净额")
_register("现金流量表", "OPERATE_NETCASH_OTHERNOTE", "经营活动现金流量净额其他项目(间接法)")
_register("现金流量表", "OPERATE_NETCASH_BALANCENOTE", "经营活动现金流量净额平衡项目(间接法)")
_register("现金流量表", "NETCASH_OPERATENOTE", "间接法-经营活动产生的现金流量净额")

# 投资活动流入
_register("现金流量表", "WITHDRAW_INVEST", "收回投资收到的现金")
_register("现金流量表", "RECEIVE_INVEST_INCOME", "取得投资收益收到的现金")
_register("现金流量表", "DISPOSAL_LONG_ASSET", "处置固定资产、无形资产和其他长期资产收回的现金净额")
_register("现金流量表", "DISPOSAL_SUBSIDIARY_OTHER", "处置子公司及其他营业单位收到的现金净额")
_register("现金流量表", "REDUCE_PLEDGE_TIMEDEPOSITS", "减少质押和定期存款所收到的现金")
_register("现金流量表", "RECEIVE_OTHER_INVEST", "收到其他与投资活动有关的现金")
_register("现金流量表", "INVEST_INFLOW_OTHER", "投资活动现金流入其他项目")
_register("现金流量表", "INVEST_INFLOW_BALANCE", "投资活动现金流入平衡项目")
_register("现金流量表", "TOTAL_INVEST_INFLOW", "投资活动现金流入小计")

# 投资活动流出
_register("现金流量表", "CONSTRUCT_LONG_ASSET", "购建固定资产、无形资产和其他长期资产支付的现金")
_register("现金流量表", "INVEST_PAY_CASH", "投资支付的现金")
_register("现金流量表", "PLEDGE_LOAN_ADD", "质押贷款净增加额")
_register("现金流量表", "OBTAIN_SUBSIDIARY_OTHER", "取得子公司及其他营业单位支付的现金净额")
_register("现金流量表", "ADD_PLEDGE_TIMEDEPOSITS", "增加质押和定期存款所支付的现金")
_register("现金流量表", "PAY_OTHER_INVEST", "支付其他与投资活动有关的现金")
_register("现金流量表", "INVEST_OUTFLOW_OTHER", "投资活动现金流出其他项目")
_register("现金流量表", "INVEST_OUTFLOW_BALANCE", "投资活动现金流出平衡项目")
_register("现金流量表", "TOTAL_INVEST_OUTFLOW", "投资活动现金流出小计")

# 投资活动净额
_register("现金流量表", "INVEST_NETCASH_OTHER", "投资活动产生的现金流量净额其他项目")
_register("现金流量表", "INVEST_NETCASH_BALANCE", "投资活动产生的现金流量净额平衡项目")
_register("现金流量表", "NETCASH_INVEST", "投资活动产生的现金流量净额")

# 筹资活动流入
_register("现金流量表", "ACCEPT_INVEST_CASH", "吸收投资收到的现金")
_register("现金流量表", "SUBSIDIARY_ACCEPT_INVEST", "其中：子公司吸收少数股东投资收到的现金")
_register("现金流量表", "RECEIVE_LOAN_CASH", "取得借款收到的现金")
_register("现金流量表", "ISSUE_BOND", "发行债券收到的现金")
_register("现金流量表", "RECEIVE_OTHER_FINANCE", "收到其他与筹资活动有关的现金")
_register("现金流量表", "REPO_BUSINESS_ADD", "回购业务资金净增加额")
_register("现金流量表", "PBC_INTERBANK_ADD", "央行及同业拆入资金净增加额")
_register("现金流量表", "OFI_BF_ADD", "其他金融机构拆入资金净增加额")
_register("现金流量表", "FINANCE_INFLOW_OTHER", "筹资活动现金流入其他项目")
_register("现金流量表", "FINANCE_INFLOW_BALANCE", "筹资活动现金流入平衡项目")
_register("现金流量表", "TOTAL_FINANCE_INFLOW", "筹资活动现金流入小计")

# 筹资活动流出
_register("现金流量表", "PAY_DEBT_CASH", "偿还债务支付的现金")
_register("现金流量表", "ASSIGN_DIVIDEND_PORFIT", "分配股利、利润或偿付利息支付的现金")
_register("现金流量表", "SUBSIDIARY_PAY_DIVIDEND", "其中：子公司支付给少数股东的股利、利润")
_register("现金流量表", "BUY_SUBSIDIARY_EQUITY", "购买子公司少数股权而支付的现金")
_register("现金流量表", "PAY_OTHER_FINANCE", "支付其他与筹资活动有关的现金")
_register("现金流量表", "SUBSIDIARY_REDUCE_CASH", "其中：子公司减资支付给少数股东的现金")
_register("现金流量表", "FINANCE_OUTFLOW_OTHER", "筹资活动现金流出其他项目")
_register("现金流量表", "FINANCE_OUTFLOW_BALANCE", "筹资活动现金流出平衡项目")
_register("现金流量表", "TOTAL_FINANCE_OUTFLOW", "筹资活动现金流出小计")

# 筹资活动净额
_register("现金流量表", "FINANCE_NETCASH_OTHER", "筹资活动产生的现金流量净额其他项目")
_register("现金流量表", "FINANCE_NETCASH_BALANCE", "筹资活动产生的现金流量净额平衡项目")
_register("现金流量表", "NETCASH_FINANCE", "筹资活动产生的现金流量净额")

# 汇率+现金净增加额
_register("现金流量表", "RATE_CHANGE_EFFECT", "汇率变动对现金及现金等价物的影响")
_register("现金流量表", "CCE_ADD_OTHER", "现金及现金等价物净增加额其他项目")
_register("现金流量表", "CCE_ADD_BALANCE", "现金及现金等价物净增加额平衡项目")
_register("现金流量表", "CCE_ADD", "现金及现金等价物净增加额")
_register("现金流量表", "BEGIN_CCE", "期初现金及现金等价物余额")
_register("现金流量表", "END_CCE_OTHER", "期末现金及现金等价物余额其他项目")
_register("现金流量表", "END_CCE_BALANCE", "期末现金及现金等价物余额平衡项目")
_register("现金流量表", "END_CCE", "期末现金及现金等价物余额")

# 间接法补充资料
_register("现金流量表", "NETPROFIT_CF", "净利润-现金流量表")
_register("现金流量表", "ASSET_IMPAIRMENT", "资产减值准备")
_register("现金流量表", "FA_IR_DEPR", "固定资产和投资性房地产折旧")
_register("现金流量表", "IR_DEPR", "固定资产折旧、油气资产折耗、生产性生物资产折旧")
_register("现金流量表", "OILGAS_BIOLOGY_DEPR", "投资性房地产折旧")
_register("现金流量表", "IA_AMORTIZE", "无形资产摊销")
_register("现金流量表", "LPE_AMORTIZE", "长期待摊费用摊销")
_register("现金流量表", "USERIGHT_ASSET_AMORTIZE", "使用权资产摊销")
_register("现金流量表", "DEFER_INCOME_AMORTIZE", "递延收益摊销")
_register("现金流量表", "PREPAID_EXPENSE_REDUCE", "待摊费用的减少")
_register("现金流量表", "ACCRUED_EXPENSE_ADD", "预提费用的增加")
_register("现金流量表", "DISPOSAL_LONGASSET_LOSS", "处置固定资产、无形资产和其他长期资产的损失")
_register("现金流量表", "FA_SCRAP_LOSS", "固定资产报废损失")
_register("现金流量表", "FAIRVALUE_CHANGE_LOSS", "公允价值变动损失")
_register("现金流量表", "FINANCE_EXPENSE_CF", "财务费用-现金流量表")
_register("现金流量表", "FINANCE_EXPENSE", "财务费用")
_register("现金流量表", "INVEST_LOSS", "投资损失")
_register("现金流量表", "DEFER_TAX", "递延所得税")
_register("现金流量表", "DT_ASSET_REDUCE", "递延所得税资产减少")
_register("现金流量表", "DT_LIAB_ADD", "递延所得税负债增加")
_register("现金流量表", "PREDICT_LIAB_ADD", "预计负债的增加")
_register("现金流量表", "INVENTORY_REDUCE", "存货的减少")
_register("现金流量表", "OPERATE_RECE_REDUCE", "经营性应收项目的减少")
_register("现金流量表", "OPERATE_PAYABLE_ADD", "经营性应付项目的增加")
_register("现金流量表", "OTHER_CF", "其他-现金流量表")
_register("现金流量表", "OTHER", "其他")

# 不涉及现金收支的投资和筹资活动
_register("现金流量表", "DEBT_TRANSFER_CAPITAL", "债务转为资本")
_register("现金流量表", "CONVERT_BOND_1YEAR", "一年内到期的可转换公司债券")
_register("现金流量表", "FINLEASE_OBTAIN_FA", "融资租入固定资产")
_register("现金流量表", "UNINVOLVE_INVESTFIN_OTHER", "不涉及现金收支的投资和筹资活动金额其他项目")

# 现金及现金等价物净增加额（间接法）
_register("现金流量表", "END_CASH", "现金的期末余额")
_register("现金流量表", "BEGIN_CASH", "现金的期初余额")
_register("现金流量表", "END_CASH_EQUIVALENTS", "现金等价物的期末余额")
_register("现金流量表", "BEGIN_CASH_EQUIVALENTS", "现金等价物的期初余额")
_register("现金流量表", "CCE_ADDNOTE", "间接法-现金及现金等价物的净增加额")
_register("现金流量表", "CCE_ADD_OTHERNOTE", "间接法-现金及现金等价物净增加额其他项目")
_register("现金流量表", "CCE_ADD_BALANCENOTE", "间接法-现金及现金等价物净增加额平衡项目")
_register("现金流量表", "MINORITY_INTEREST", "少数股东损益")
_register("现金流量表", "NETPROFIT", "净利润")

# ── 报告期类型映射（季度标识）────────────────────────────────────────────────
REPORT_TYPE_MAP = {
    "03-31": "一季报",
    "06-30": "中报",
    "09-30": "三季报",
    "12-31": "年报",
}

# ── Streamlit UI 配置─────────────────────────────────────────────────────────
STREAMLIT_CONFIG = {
    "page_title": "财务报表分析工具",
    "page_icon": "📊",
    "layout": "wide",
}

# ── 缓存配置─────────────────────────────────────────────────────────────────
CACHE_DIR = os.path.join(PROJECT_ROOT, "data", "cache_files")
CACHE_TTL_HOURS = 24

# ── 数值显示格式──────────────────────────────────────────────────────────────
VALUE_FORMAT = "{:.4f}"

# ── 默认报告期数量────────────────────────────────────────────────────────────
DEFAULT_PERIODS = 40
MIN_PERIODS = 4
MAX_PERIODS = 100


# ══════════════════════════════════════════════════════════════════════════════
# 四、字段兜底映射（方案A）与核心指标公式定义
# ══════════════════════════════════════════════════════════════════════════════

# ── AKShare 字段兜底映射 ────────────────────────────────────────────────────
# 当目标字段在AKShare中缺失/全NaN时，按以下 fallback 顺序尝试
FIELD_PRIORITY_FALLBACKS = {
    "资产负债表": {
        "OTHER_PAYABLE": {
            "priority": [
                ("OTHER_PAYABLE", False, "直接读取子字段"),
                ("TOTAL_OTHER_PAYABLE - INTEREST_PAYABLE - DIVIDEND_PAYABLE", True,
                 "总计 - 应付利息 - 应付股利"),
            ],
            "expression": lambda vals: vals.get("TOTAL_OTHER_PAYABLE", 0.0)
            - vals.get("INTEREST_PAYABLE", 0.0)
            - vals.get("DIVIDEND_PAYABLE", 0.0),
        },
        "OTHER_RECE": {
            "priority": [
                ("OTHER_RECE", False, "直接读取子字段"),
                ("TOTAL_OTHER_RECE - INTEREST_RECE - DIVIDEND_RECE", True,
                 "总计 - 应收利息 - 应收股利"),
            ],
            "expression": lambda vals: vals.get("TOTAL_OTHER_RECE", 0.0)
            - vals.get("INTEREST_RECE", 0.0)
            - vals.get("DIVIDEND_RECE", 0.0),
        },
        "INTEREST_PAYABLE": {
            "priority": [("INTEREST_PAYABLE", False, "直接读取")],
            "default": 0.0,
        },
        "DIVIDEND_PAYABLE": {
            "priority": [("DIVIDEND_PAYABLE", False, "直接读取")],
            "default": 0.0,
        },
        "LT_RECE": {
            "priority": [("LT_RECE", False, "直接读取")],
            "default": 0.0,
        },
        "DEFER_INCOME_NON": {
            "priority": [
                ("DEFER_INCOME", False, "新准则递延收益"),
                ("DEFER_INCOME_NON", False, "旧准则递延收益"),
            ],
            "default": 0.0,
        },
        "FINLEASE_ASSET": {
            "priority": [("FINLEASE_ASSET", False, "直接读取")],
            "default": 0.0,
        },
        "OILGAS_ASSET": {
            "priority": [("OILGAS_ASSET", False, "直接读取")],
            "default": 0.0,
        },
        "BUYBACK_FINASSET": {
            "priority": [("BUYBACK_FINASSET", False, "直接读取")],
            "default": 0.0,
        },
        "HOLD_SALE_ASSET": {
            "priority": [("HOLD_SALE_ASSET", False, "直接读取")],
            "default": 0.0,
        },
        "LOAN_ADVANCES": {
            "priority": [("LOAN_ADVANCES", False, "直接读取")],
            "default": 0.0,
        },
        "CARRY_SALE_ASSET": {
            "priority": [("CARRY_SALE_ASSET", False, "直接读取")],
            "default": 0.0,
        },
        "HELD_MATURITY_INVEST": {
            "priority": [("HELD_MATURITY_INVEST", False, "直接读取")],
            "default": 0.0,
        },
        "HOLD_SALE_LIAB": {
            "priority": [("HOLD_SALE_LIAB", False, "直接读取")],
            "default": 0.0,
        },
        "SHORT_BOND_PAYABLE": {
            "priority": [("SHORT_BOND_PAYABLE", False, "直接读取")],
            "default": 0.0,
        },
        "FEE_COMMISSION_PAYABLE": {
            "priority": [("FEE_COMMISSION_PAYABLE", False, "直接读取")],
            "default": 0.0,
        },
        "DEFER_INCOME_1YEAR": {
            "priority": [("DEFER_INCOME_1YEAR", False, "直接读取")],
            "default": 0.0,
        },
        "LONG_STAFFSALARY_PAYABLE": {
            "priority": [("LONG_STAFFSALARY_PAYABLE", False, "直接读取")],
            "default": 0.0,
        },
        "SPECIAL_PAYABLE": {
            "priority": [("SPECIAL_PAYABLE", False, "直接读取")],
            "default": 0.0,
        },
        "OTHER_NONCURRENT_LIAB": {
            "priority": [("OTHER_NONCURRENT_LIAB", False, "直接读取")],
            "default": 0.0,
        },
        "PROJECT_MATERIAL": {
            "priority": [("PROJECT_MATERIAL", False, "直接读取")],
            "default": 0.0,
        },
        "DEVELOP_EXPENSE": {
            "priority": [("DEVELOP_EXPENSE", False, "直接读取")],
            "default": 0.0,
        },
        "NONCURRENT_ASSET_1YEAR": {
            "priority": [("NONCURRENT_ASSET_1YEAR", False, "直接读取")],
            "default": 0.0,
        },
    },
}


# ── 派生指标公式定义（支持除法比率和跨报表引用）─────────────────────────────────
DERIVED_METRIC_FORMULAS = {
    "毛利率": {
        "type": "same_report_ratio",
        "report_type": "利润表",
        "numerator_metric": "毛利",
        "denominator_metric": "营业收入",
        "format": "percent",
    },
    "核心利润率": {
        "type": "same_report_ratio",
        "report_type": "利润表",
        "numerator_metric": "核心利润",
        "denominator_metric": "营业收入",
        "format": "percent",
    },
    "经营活动现金流量净额": {
        "type": "direct_field",
        "report_type": "现金流量表",
        "field": "NETCASH_OPERATE",
        "desc": "经营活动产生的现金流量净额",
    },
    "利润保障倍数": {
        "type": "cross_report_ratio",
        "numerator": {"report_type": "现金流量表", "metric": "经营活动现金流量净额"},
        "denominator": {"report_type": "利润表", "metric": "核心利润"},
        "format": "times",
    },
}


# ── 派生指标展示顺序（统一7个财务分析指标）─────────────────────────────────
DERIVED_METRIC_ORDER = [
    "毛利",
    "毛利率",
    "核心利润",
    "核心利润率",
    "净利润",
    "经营活动现金流量净额",
    "利润保障倍数",
]


# ── 资产负债表核心8指标公式定义 ──────────────────────────────────────────────
METRIC_FORMULAS = {
    "金融资产": {
        "report_type": "资产负债表",
        "components": [
            {"field": "MONETARYFUNDS", "sign": +1, "desc": "货币资金"},
            {"field": "TRADE_FINASSET", "sign": +1, "desc": "交易性金融资产"},
            {"field": "TRADE_FINASSET_NOTFVTPL", "sign": +1, "desc": "非交易性权益工具投资"},
            {"field": "INTEREST_RECE", "sign": +1, "desc": "应收利息"},
            {"field": "DIVIDEND_RECE", "sign": +1, "desc": "应收股利"},
            {"field": "BUYBACK_FINASSET", "sign": +1, "desc": "买入返售金融资产", "default": 0},
            {"field": "HOLD_SALE_ASSET", "sign": +1, "desc": "划分为持有待售的资产", "default": 0},
            {"field": "NONCURRENT_ASSET_1YEAR", "sign": +1, "desc": "一年内到期的非流动资产", "default": 0},
            {"field": "LOAN_ADVANCES", "sign": +1, "desc": "发放贷款及垫款", "default": 0},
            {"field": "CREDITOR_INVEST", "sign": +1, "desc": "债权投资"},
            {"field": "CARRY_SALE_ASSET", "sign": +1, "desc": "可供出售金融资产", "default": 0},
            {"field": "HELD_MATURITY_INVEST", "sign": +1, "desc": "持有至到期投资", "default": 0},
            {"field": "INVEST_REALESTATE", "sign": +1, "desc": "投资性房地产"},
            {"field": "OTHER_EQUITY_INVEST", "sign": +1, "desc": "其他权益工具投资"},
            {"field": "OTHER_NONCURRENT_FINASSET", "sign": +1, "desc": "其他非流动金融资产"},
        ],
    },
    "长期股权投资": {
        "report_type": "资产负债表",
        "components": [
            {"field": "LONG_EQUITY_INVEST", "sign": +1, "desc": "长期股权投资"},
        ],
    },
    "营运资产小计": {
        "report_type": "资产负债表",
        "components": [
            {"field": "NOTE_RECE",               "sign": +1, "desc": "应收票据"},
            {"field": "ACCOUNTS_RECE",           "sign": +1, "desc": "应收账款"},
            {"field": "FINANCE_RECE",            "sign": +1, "desc": "应收款项融资"},
            {"field": "PREPAYMENT",              "sign": +1, "desc": "预付款项"},
            {"field": "OTHER_RECE",              "sign": +1, "desc": "其他应收款"},
            {"field": "INVENTORY",               "sign": +1, "desc": "存货"},
            {"field": "CONTRACT_ASSET",          "sign": +1, "desc": "合同资产"},
            {"field": "OTHER_CURRENT_ASSET",     "sign": +1, "desc": "其他流动资产"},
            {"field": "LT_RECE",                 "sign": +1, "desc": "长期应收款", "default": 0},
        ],
    },
    "营运负债小计": {
        "report_type": "资产负债表",
        "components": [
            {"field": "NOTE_PAYABLE", "sign": +1, "desc": "应付票据"},
            {"field": "ACCOUNTS_PAYABLE", "sign": +1, "desc": "应付账款"},
            {"field": "ADVANCE_RECEIVABLES", "sign": +1, "desc": "预收款项"},
            {"field": "CONTRACT_LIAB", "sign": +1, "desc": "合同负债"},
            {"field": "FEE_COMMISSION_PAYABLE", "sign": +1, "desc": "应付手续费及佣金", "default": 0},
            {"field": "STAFF_SALARY_PAYABLE", "sign": +1, "desc": "应付职工薪酬"},
            {"field": "TAX_PAYABLE", "sign": +1, "desc": "应交税费"},
            {"field": "OTHER_PAYABLE", "sign": +1, "desc": "其中：其他应付款"},
            {"field": "DEFER_INCOME_1YEAR", "sign": +1, "desc": "一年内的递延收益", "default": 0},
            {"field": "OTHER_CURRENT_LIAB", "sign": +1, "desc": "其他流动负债"},
            {"field": "LONG_STAFFSALARY_PAYABLE", "sign": +1, "desc": "长期应付职工薪酬", "default": 0},
            {"field": "SPECIAL_PAYABLE", "sign": +1, "desc": "专项应付款", "default": 0},
            {"field": "PREDICT_LIAB", "sign": +1, "desc": "预计负债"},
            {"field": "DEFER_INCOME_NON", "sign": +1, "desc": "递延收益"},
            {"field": "OTHER_NONCURRENT_LIAB", "sign": +1, "desc": "其他非流动负债", "default": 0},
        ],
    },
    "长期经营资产": {
        "report_type": "资产负债表",
        "components": [
            {"field": "FIXED_ASSET", "sign": +1, "desc": "固定资产"},
            {"field": "CIP", "sign": +1, "desc": "在建工程"},
            {"field": "PROJECT_MATERIAL", "sign": +1, "desc": "工程物资", "default": 0},
            {"field": "FINLEASE_ASSET", "sign": +1, "desc": "固定资产清理", "default": 0},
            {"field": "PRODUCTIVE_BIOLOGY_ASSET", "sign": +1, "desc": "生产性生物资产"},
            {"field": "OILGAS_ASSET", "sign": +1, "desc": "油气资产", "default": 0},
            {"field": "USERIGHT_ASSET", "sign": +1, "desc": "使用权资产"},
            {"field": "INTANGIBLE_ASSET", "sign": +1, "desc": "无形资产"},
            {"field": "DEVELOP_EXPENSE", "sign": +1, "desc": "开发支出", "default": 0},
            {"field": "GOODWILL", "sign": +1, "desc": "商誉"},
            {"field": "LONG_PREPAID_EXPENSE", "sign": +1, "desc": "长期待摊费用"},
            {"field": "DEFER_TAX_ASSET", "sign": +1, "desc": "递延所得税资产"},
            {"field": "OTHER_NONCURRENT_ASSET", "sign": +1, "desc": "其他非流动资产"},
            {"field": "DEFER_TAX_LIAB", "sign": -1, "desc": "递延所得税负债"},
        ],
    },
    "短期债务": {
        "report_type": "资产负债表",
        "components": [
            {"field": "SHORT_LOAN", "sign": +1, "desc": "短期借款"},
            {"field": "TRADE_FINLIAB", "sign": +1, "desc": "交易性金融负债"},
            {"field": "INTEREST_PAYABLE", "sign": +1, "desc": "应付利息", "default": 0},
            {"field": "SHORT_BOND_PAYABLE", "sign": +1, "desc": "应付短期债券", "default": 0},
            {"field": "HOLD_SALE_LIAB", "sign": +1, "desc": "划分为持有待售的负债", "default": 0},
            {"field": "NONCURRENT_LIAB_1YEAR", "sign": +1, "desc": "一年内到期的非流动负债"},
            {"field": "DIVIDEND_PAYABLE", "sign": +1, "desc": "应付股利", "default": 0},
        ],
    },
    "长期债务": {
        "report_type": "资产负债表",
        "components": [
            {"field": "LONG_LOAN", "sign": +1, "desc": "长期借款"},
            {"field": "BOND_PAYABLE", "sign": +1, "desc": "应付债券"},
            {"field": "LEASE_LIAB", "sign": +1, "desc": "租赁负债"},
            {"field": "LONG_PAYABLE", "sign": +1, "desc": "长期应付款"},
        ],
    },
    "所有者权益": {
        "report_type": "资产负债表",
        "components": [
            {"field": "TOTAL_EQUITY", "sign": +1, "desc": "股东权益合计"},
        ],
    },
}


# ── 资产负债表派生指标公式定义（基于基础指标计算）───────────────────────────
DERIVED_BALANCE_METRIC_FORMULAS = {
    "营运资本": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标差值",
        "desc": "营运资产小计 - 营运负债小计",
        "components": [
            {"metric": "营运资产小计", "sign": +1},
            {"metric": "营运负债小计", "sign": -1},
        ],
    },
    "经营资产合计": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标求和",
        "desc": "营运资本 + 长期经营资产",
        "components": [
            {"metric": "营运资本", "sign": +1},
            {"metric": "长期经营资产", "sign": +1},
        ],
    },
    "资产合计": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标求和",
        "desc": "金融资产 + 长期股权投资 + 经营资产合计",
        "components": [
            {"metric": "金融资产", "sign": +1},
            {"metric": "长期股权投资", "sign": +1},
            {"metric": "经营资产合计", "sign": +1},
        ],
    },
    "有息债务合计": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标求和",
        "desc": "短期债务 + 长期债务",
        "components": [
            {"metric": "短期债务", "sign": +1},
            {"metric": "长期债务", "sign": +1},
        ],
    },
    "资本总额": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标求和",
        "desc": "有息债务合计 + 所有者权益",
        "components": [
            {"metric": "有息债务合计", "sign": +1},
            {"metric": "所有者权益", "sign": +1},
        ],
    },
    "资产-资本验证": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标差值",
        "desc": "资产合计 - 资本总额 (应≈0)",
        "components": [
            {"metric": "资产合计", "sign": +1},
            {"metric": "资本总额", "sign": -1},
        ],
    },
}


# ── 利润表核心指标公式 ───────────────────────────────────────────────────────
PROFIT_METRIC_FORMULAS = {
    "营业收入": {
        "report_type": "利润表",
        "components": [
            {"field": "OPERATE_INCOME", "sign": +1, "desc": "营业收入"},
        ],
    },
    "营业成本": {
        "report_type": "利润表",
        "components": [
            {"field": "OPERATE_COST", "sign": +1, "desc": "营业成本"},
        ],
    },
    "毛利": {
        "report_type": "利润表",
        "components": [
            {"field": "TOTAL_OPERATE_INCOME", "sign": +1, "desc": "营业总收入"},
            {"field": "OPERATE_COST", "sign": -1, "desc": "营业成本"},
        ],
    },
    "四费合计": {
        "report_type": "利润表",
        "components": [
            {"field": "SALE_EXPENSE", "sign": +1, "desc": "销售费用"},
            {"field": "MANAGE_EXPENSE", "sign": +1, "desc": "管理费用"},
            {"field": "RESEARCH_EXPENSE", "sign": +1, "desc": "研发费用"},
            {"field": "FINANCE_EXPENSE", "sign": +1, "desc": "财务费用"},
        ],
    },
    "销售费用": {
        "report_type": "利润表",
        "components": [
            {"field": "SALE_EXPENSE", "sign": +1, "desc": "销售费用"},
        ],
    },
    "管理费用": {
        "report_type": "利润表",
        "components": [
            {"field": "MANAGE_EXPENSE", "sign": +1, "desc": "管理费用"},
        ],
    },
    "研发费用": {
        "report_type": "利润表",
        "components": [
            {"field": "RESEARCH_EXPENSE", "sign": +1, "desc": "研发费用"},
        ],
    },
    "财务费用": {
        "report_type": "利润表",
        "components": [
            {"field": "FINANCE_EXPENSE", "sign": +1, "desc": "财务费用"},
        ],
    },
    "营业利润": {
        "report_type": "利润表",
        "components": [
            {"field": "OPERATE_PROFIT", "sign": +1, "desc": "四、营业利润"},
        ],
    },
    "利润总额": {
        "report_type": "利润表",
        "components": [
            {"field": "TOTAL_PROFIT", "sign": +1, "desc": "五、利润总额"},
        ],
    },
    "所得税": {
        "report_type": "利润表",
        "components": [
            {"field": "INCOME_TAX", "sign": +1, "desc": "所得税"},
        ],
    },
    "净利润": {
        "report_type": "利润表",
        "components": [
            {"field": "NETPROFIT", "sign": +1, "desc": "六、净利润"},
        ],
    },
    "归母净利润": {
        "report_type": "利润表",
        "components": [
            {"field": "PARENT_NETPROFIT", "sign": +1, "desc": "归属于母公司股东的净利润"},
        ],
    },
    "扣非净利润": {
        "report_type": "利润表",
        "components": [
            {"field": "DEDUCT_PARENT_NETPROFIT", "sign": +1, "desc": "扣非净利润"},
        ],
    },
    "核心利润": {
        "report_type": "利润表",
        "components": [
            {"field": "OPERATE_INCOME", "sign": +1, "desc": "营业收入"},
            {"field": "OPERATE_COST", "sign": -1, "desc": "营业成本"},
            {"field": "SALE_EXPENSE", "sign": -1, "desc": "销售费用"},
            {"field": "MANAGE_EXPENSE", "sign": -1, "desc": "管理费用"},
            {"field": "RESEARCH_EXPENSE", "sign": -1, "desc": "研发费用"},
            {"field": "FINANCE_EXPENSE", "sign": -1, "desc": "财务费用"},
        ],
    },
}


# ── 资产负债表派生指标公式定义（基于基础指标计算）───────────────────────────
DERIVED_BALANCE_METRIC_FORMULAS = {
    "营运资本": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标差值",
        "desc": "营运资产小计 - 营运负债小计",
        "components": [
            {"metric": "营运资产小计", "sign": +1},
            {"metric": "营运负债小计", "sign": -1},
        ],
    },
    "经营资产合计": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标求和",
        "desc": "营运资本 + 长期经营资产",
        "components": [
            {"metric": "营运资本", "sign": +1},
            {"metric": "长期经营资产", "sign": +1},
        ],
    },
    "资产合计": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标求和",
        "desc": "金融资产 + 长期股权投资 + 经营资产合计",
        "components": [
            {"metric": "金融资产", "sign": +1},
            {"metric": "长期股权投资", "sign": +1},
            {"metric": "经营资产合计", "sign": +1},
        ],
    },
    "有息债务合计": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标求和",
        "desc": "短期债务 + 长期债务",
        "components": [
            {"metric": "短期债务", "sign": +1},
            {"metric": "长期债务", "sign": +1},
        ],
    },
    "资本总额": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标求和",
        "desc": "有息债务合计 + 所有者权益",
        "components": [
            {"metric": "有息债务合计", "sign": +1},
            {"metric": "所有者权益", "sign": +1},
        ],
    },
    "资产-资本验证": {
        "report_type": "资产负债表",
        "type": "衍生的基础指标差值",
        "desc": "资产合计 - 资本总额 (应≈0)",
        "components": [
            {"metric": "资产合计", "sign": +1},
            {"metric": "资本总额", "sign": -1},
        ],
    },
}


# ── 利润表核心指标公式
# ── 派生指标公式定义（支持除法比率和跨报表引用）─────────────────────────────────
DERIVED_METRIC_FORMULAS = {
    "毛利率": {
        "type": "same_report_ratio",
        "report_type": "利润表",
        "numerator_metric": "毛利",
        "denominator_metric": "营业收入",
        "format": "percent",
    },
    "核心利润率": {
        "type": "same_report_ratio",
        "report_type": "利润表",
        "numerator_metric": "核心利润",
        "denominator_metric": "营业收入",
        "format": "percent",
    },
    "经营活动现金流量净额": {
        "type": "direct_field",
        "report_type": "现金流量表",
        "field": "NETCASH_OPERATE",
        "desc": "经营活动产生的现金流量净额",
    },
    "利润保障倍数": {
        "type": "cross_report_ratio",
        "numerator": {"report_type": "现金流量表", "metric": "经营活动现金流量净额"},
        "denominator": {"report_type": "利润表", "metric": "核心利润"},
        "format": "times",
    },
}

