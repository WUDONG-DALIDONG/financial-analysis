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
./scripts/fa start
then open: http://localhost:8501
```

## 双端口架构

| 端口 | 分支 | 用途 | 自动刷新 |
|------|------|------|---------|
| 8501 | main | **稳定服务**（日常使用） | ❌ 否 |
| 8502 | modify_temp | **开发预览**（修改代码后自动刷新） | ✅ 是 |

两个工作目录通过 Git Worktree 隔离，共享同一个 `.git` 仓库。

## 命令速查

```bash
# 仪表盘
cd /home/dalidong/financial_analysis
./scripts/fa help
./scripts/fa status

# 启动/停止
./scripts/fa start       # 启动全部
./scripts/fa start stable # 仅启动 8501
./scripts/fa start dev    # 仅启动 8502
./scripts/fa stop        # 停止全部

# 查看日志
./scripts/fa logs          # 稳定版日志
./scripts/fa logs dev      # 开发版日志

# 一键发布（合并 modify_temp → main → 重建 dev → 重启双服务）
./scripts/fa release
```

## 开发工作流

```bash
# 1. 在开发目录修改代码
cd /home/dalidong/financial_analysis-dev/
# ... 修改代码，保存后浏览器 localhost:8502 自动刷新 ...
git add . && git commit -m "feat: xxx"

# 2. 一键发布
cd /home/dalidong/financial_analysis/
./scripts/fa release

# 3. 继续在干净的 modify_temp 上开发下一个需求
cd /home/dalidong/financial_analysis-dev/
```

## 目录结构

```
financial_analysis/
├── app.py              # Streamlit 主入口
├── requirements.txt    # 依赖清单
├── scripts/
│   ├── fa              # 统一命令入口
│   └── _lib/           # 内部脚本库
├── calculators/        # 指标计算模块
├── data/               # 数据获取与缓存
├── views/              # UI 渲染模块
├── utils/              # 工具函数
├── tests/              # 测试用例
└── logs/               # 日志目录

financial_analysis-dev/   # Git Worktree（modify_temp 分支）
├── _PORT_MARKER          # 标识：此目录绑定 8502 端口
└── (共享主仓库 .git)
```

## 技术栈

- Python 3.12
- Streamlit 1.58.0
- AKShare 1.18.64
- Pandas / NumPy
- Plotly（预留，后续添加图表）

## License

MIT
