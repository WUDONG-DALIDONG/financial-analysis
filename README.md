# 财务分析工具 v1.0

基于 Streamlit + AKShare 的 A 股财务报表可视化分析工具。

## 特性

- 📊 三大报表（利润表、资产负债表、现金流量表）多期对比展示
- 📈 资产负债表核心指标自动计算（含基础与派生指标）
- 📉 财务分析指标（毛利、毛利率、核心利润、核心利润率、经营活动现金流量净额、利润保障倍数）
- 📅 季度筛选与快捷开关（一季报/中报/三季报/年报）
- 🎨 统一暗色季度列着色 + 自定义 HTML 表格渲染
- ⚠️ 资产-资本差异自动标红警示
- 💾 本地缓存加速，支持强制刷新

## 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/WUDONG-DALIDONG/financial-analysis.git
cd financial-analysis

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动
cd /home/dalidong/financial_analysis
streamlit run app.py --server.port 8501
# 或
fa start
```

访问 http://localhost:8501

## 命令速查

```bash
cd /home/dalidong/financial_analysis
./scripts/fa help        # 显示帮助
./scripts/fa status      # 查看服务状态
./scripts/fa start       # 启动服务 (8501)
./scripts/fa stop        # 停止服务
./scripts/fa logs        # 查看实时日志
```

## 开发工作流

```bash
cd /home/dalidong/financial_analysis
# 修改代码...
vim app.py

# 提交
git add . && git commit -m "feat: 新功能"
git push origin main

# 重启服务（代码修改后需要重启才能加载）
./scripts/fa stop && ./scripts/fa start
```

## 技术栈

- Python 3.12
- Streamlit 1.58.0
- AKShare 1.18.64
- Pandas / NumPy

## License

MIT
