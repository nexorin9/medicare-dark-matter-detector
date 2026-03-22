# Medicare Dark Matter Detector（医保暗物质探测仪）

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Mac-orange.svg)

量化医院因低算、漏算、拒算而损失的"看不见"的医保收益。

## 项目简介

Medicare Dark Matter Detector 是一款面向医院医保管理部门的数据分析工具。输入医保结算数据后，系统自动计算每个科室、每个 DRG 病组的"暗物质"（理论收入与实际收入的差值），生成直观的分布图和回收建议，帮助医院发现并挽回隐性收益损失。

**核心价值**：帮助医院发现那些"本该收到但实际没收到"的医保收益——这些损失如同宇宙中的暗物质，看不见但确实存在，且总量可观。

## 核心功能特性

| 功能 | 说明 |
|------|------|
| 暗物质量化 | 计算理论收入与实际收入的差值，以"暗物质率"（=(理论-实际)/理论）衡量损失程度 |
| 科室专项分析 | 按科室排名，识别暗物质率显著偏高的科室，支持月度趋势追踪 |
| DRG 病组分析 | 按 DRG 病组分析，发现高风险病组，支持与同类 DRG 对比 |
| 扣款原因分类 | 将扣款原因归类（编码错误、低算、过度医疗、材料费超限等），量化各原因的贡献 |
| 月度趋势追踪 | 按月展示暗物质变化趋势，支持环比分析 |
| 图表可视化 | 生成暗物质概览图、科室对比图、DRG 分布图、月度趋势图、扣款原因图 |
| 多格式报告 | 支持终端文本报告、Markdown、HTML、Excel 多格式输出 |
| CLI 命令行 | 一条命令即可完成全部分析，支持批量处理 |
| REST API | 提供 FastAPI 接口供其他系统集成调用 |
| 整改建议生成 | 基于分析结果自动生成优先级排序的整改建议 |

## 安装

### 环境要求

- Python 3.10 或更高版本
- Windows / Linux / macOS

### 安装步骤

```bash
# 克隆项目
git clone <repo-url>
cd medicare-dark-matter-detector

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 验证安装

```bash
python main.py --version
```

## 快速开始

### 1. 生成示例数据

项目内置了模拟医保结算数据，可直接使用：

```bash
python data/generate_sample_data.py
```

示例数据包含：
- 30 个科室、71 种 DRG 病组
- 12 个月（2025 年 1-12 月）的结算记录
- 总计约 5,000 条结算记录
- 暗物质率约 15.8%（有意设置的异常科室）

### 2. 运行分析

```bash
# 分析示例数据（完整分析）
python main.py analyze data/sample_settlements.csv --format csv --output-dir output/ --report-type full

# 批量分析（处理目录下所有 CSV 文件）
python main.py batch data/ --pattern *.csv --output-dir output/

# 生成可视化图表
python main.py chart data/sample_settlements.csv --output output/charts/ --format png

# 生成 HTML 交互式报告
python main.py report output/results.json --type html --output report.html

# 生成 Markdown 报告
python main.py report output/results.json --type markdown --output report.md

# 生成整改建议
python main.py recommend data/sample_settlements.csv
```

### 3. API 服务

```bash
# 启动 API 服务（默认端口 8000）
python -m src.api_server

# 或使用 uvicorn
uvicorn src.api_server:app --host 0.0.0.0 --port 8000 --reload
```

API 端点：

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/analyze` | 上传结算数据文件，返回分析结果 |
| GET | `/api/v1/report/{report_id}` | 获取指定报告的详细内容 |
| GET | `/api/v1/departments` | 获取科室排名列表 |
| GET | `/api/v1/drgs` | 获取 DRG 分析列表 |
| GET | `/api/v1/trends` | 获取月度趋势数据 |
| POST | `/api/v1/recommendations` | 获取针对特定科室/DRG的整改建议 |

上传数据示例：

```bash
curl -X POST -F "file=@data/sample_settlements.csv" http://localhost:8000/api/v1/analyze
```

## CLI 命令详解

完整 CLI 使用指南请参阅 [docs/cli_guide.md](docs/cli_guide.md)。

### analyze - 分析结算数据

```bash
python main.py analyze FILE [OPTIONS]

# 参数
FILE          输入文件路径（必需，支持 CSV/Excel/JSON）

# 选项
--format      文件格式：csv（默认）、excel、json
--output-dir  输出目录，默认 output/
--report-type 报告类型：summary（摘要）、dept（科室）、drg（DRG）、full（完整）
--verbose     显示详细日志
```

### batch - 批量分析

```bash
python main.py batch DIR [OPTIONS]

# 参数
DIR           目录路径（必需）

# 选项
--pattern     文件匹配模式，默认 *.csv
--output-dir  输出目录，默认 output/
```

### report - 生成报告

```bash
python main.py report RESULTS_FILE [OPTIONS]

# 参数
RESULTS_FILE  分析结果 JSON 文件路径（必需）

# 选项
--type        报告格式：console、html、markdown、excel
--output      输出文件路径
```

### chart - 生成图表

```bash
python main.py chart DATA_FILE [OPTIONS]

# 参数
DATA_FILE     结算数据文件路径（必需）

# 选项
--output      图表输出目录，默认 dark_matter_charts/
--format      图片格式：png（默认）、svg、pdf
```

### recommend - 生成整改建议

```bash
python main.py recommend DATA_FILE

# 参数
DATA_FILE     结算数据文件路径（必需）
```

## 数据格式要求

输入文件（CSV/Excel/JSON）需包含以下字段：

| 字段名 | 类型 | 说明 | 示例 |
|--------|------|------|------|
| dept_id | string | 科室编号 | D001 |
| dept_name | string | 科室名称 | 心内科 |
| drg_code | string | DRG 病组编号 | CB39 |
| drg_name | string | DRG 病组名称 | 冠状动脉搭桥术 |
| month | string | 结算月份（YYYY-MM） | 2025-01 |
| patient_count | int | 患者人次 | 50 |
| theoretical_income | float | 理论收入（元） | 175000.00 |
| actual_income | float | 实际收入（元） | 147000.00 |
| deduction_amount | float | 扣款金额（元） | 28000.00 |
| deduction_reasons | string | 扣款原因（分号分隔） | 低算；编码错误 |

**扣款原因支持以下类型**（可混合，以分号分隔）：

- 编码错误
- 低算
- 过度医疗
- 材料费超限
- 其他

## 分析示例

项目提供了 3 个典型分析场景的详细示例，详见 [docs/examples/](docs/examples/) 目录：

| 场景 | 文件 | 说明 |
|------|------|------|
| 全院年度暗物质分析 | [full_hospital_analysis.md](docs/examples/full_hospital_analysis.md) | 医院管理层季度/年度全面分析 |
| 科室专项分析 | [department_analysis.md](docs/examples/department_analysis.md) | 针对高暗物质率科室的深度分析 |
| DRG 病组专项分析 | [drg_analysis.md](docs/examples/drg_analysis.md) | 针对高风险 DRG 病组的专项分析 |

### 典型分析流程示例

```python
# data/sample_analysis.py - 演示如何调用各模块进行自定义分析
from src.data_loader import SettlementDataLoader
from src.dark_matter_engine import DarkMatterEngine
from src.dept_analyzer import DepartmentAnalyzer
from src.drg_analyzer import DRGAnalyzer
from src.deduction_analyzer import DeductionAnalyzer
from src.recommendations import generate_overall_recommendations

# 1. 加载数据
loader = SettlementDataLoader()
loader.load_csv("data/sample_settlements.csv")
df = loader.get_data()

# 2. 计算暗物质
engine = DarkMatterEngine(df)
results = engine.get_all_results()

# 3. 科室分析
dept_analyzer = DepartmentAnalyzer(df)
dept_anomalies = dept_analyzer.detect_dept_anomalies()

# 4. DRG分析
drg_analyzer = DRGAnalyzer(df)
drg_anomalies = drg_analyzer.detect_drg_anomalies()

# 5. 扣款原因分析
ded_analyzer = DeductionAnalyzer(df)
reason_dist = ded_analyzer.get_reason_distribution()

# 6. 生成整改建议
recommendations = generate_overall_recommendations(results)
```

## 输出说明

### 终端报告（console）

```
═══════════════════════════════════════════════════
        医保暗物质探测报告 - 高管摘要
═══════════════════════════════════════════════════
总结算人次：12,345
理论总收入：¥12,345,678
实际总收入：¥10,234,567
暗物质总额：¥2,111,111（暗物质率：17.1%）

Top 3 问题科室：
  1. 心内科 - 暗物质率 28.5%（¥345,678）
  2. 骨科 - 暗物质率 25.2%（¥298,234）
  3. 神经内科 - 暗物质率 22.1%（¥256,789）

Top 3 问题 DRG 病组：
  1. FJ29（膝关节置换术）- 暗物质率 32.5%
  2. CB39（冠状动脉搭桥术）- 暗物质率 29.8%
  3. IJ23（脊柱手术）- 暗物质率 26.1%
═══════════════════════════════════════════════════
```

### HTML 报告

生成的 HTML 报告包含：
- 高管摘要卡片（关键数字一目了然）
- 科室排名表格（可交互排序）
- DRG 病组分析图表
- 月度趋势折线图
- 扣款原因分布图
- 整改建议清单

### Markdown 报告

生成 Markdown 格式报告，结构如下：
- 高管摘要
- 科室分析
- DRG 病组分析
- 扣款原因分析
- 月度趋势
- 整改建议
- 数据说明与分析方法

### Excel 报告

导出包含多个 Sheet 的 Excel 工作簿：
- Summary（摘要）
- Department（科室明细）
- DRG（DRG 病组明细）
- Deduction（扣款原因）
- Monthly（月度趋势）
- Recommendations（建议）

### JSON 结果文件

完整分析结果以 JSON 格式保存，包含 overall、departments、drgs、monthly 等完整结构，可供其他系统二次处理。

## 配置说明

复制 `config.example.yaml` 为 `config.yaml` 并修改：

```yaml
analysis:
  threshold_dark_matter_rate: 0.15  # 暗物质率阈值（超过则标记为高风险）
  threshold_high_risk_deduction: 50000  # 高风险扣款阈值（元）

output:
  formats:
    - console
    - markdown
    - html
    - excel
  chart_style: seaborn

api:
  host: 0.0.0.0
  port: 8000
```

## 项目结构

```
medicare-dark-matter-detector/
├── src/
│   ├── __init__.py
│   ├── api_server.py       # FastAPI 服务器（REST API）
│   ├── cli.py              # CLI 命令行接口
│   ├── config.py           # 配置管理模块
│   ├── data_loader.py      # 数据加载模块（CSV/Excel/JSON）
│   ├── dark_matter_engine.py # 暗物质计算引擎
│   ├── dept_analyzer.py    # 科室专项分析器
│   ├── drg_analyzer.py     # DRG 病组专项分析器
│   ├── deduction_analyzer.py # 扣款原因分析器
│   ├── exporter.py         # 数据导出模块（Excel/JSON/CSV）
│   ├── html_report.py      # HTML 报告生成器
│   ├── markdown_report.py  # Markdown 报告生成器
│   ├── recommendations.py  # 整改建议生成器
│   ├── report_generator.py # 终端文本报告生成器（rich 库）
│   └── visualizer.py       # 可视化模块（matplotlib/seaborn）
├── data/
│   ├── sample_settlements.csv   # 示例结算数据
│   ├── generate_sample_data.py  # 示例数据生成器
│   ├── sample_analysis.py       # 分析示例脚本
│   └── demo_results/            # 预生成的分析结果示例
├── docs/
│   ├── cli_guide.md         # CLI 使用指南
│   └── examples/            # 典型分析场景示例
│       ├── full_hospital_analysis.md
│       ├── department_analysis.md
│       └── drg_analysis.md
├── tests/
│   ├── test_*.py            # 单元测试
│   └── test_integration.py  # 集成测试
├── api/
│   └── __init__.py
├── main.py                  # 程序入口
├── requirements.txt         # Python 依赖
├── config.example.yaml      # 配置文件示例
├── README.md
├── buymeacoffee.png
├── CHANGELOG.md
├── LICENSE
└── .gitignore
```

## 运行测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行测试并查看覆盖率
pytest tests/ -v --cov=src --cov-report=html

# 运行特定测试文件
pytest tests/test_data_loader.py -v
pytest tests/test_dark_matter_engine.py -v
```

## 贡献指南

欢迎提交 Issue 和 Pull Request！

### 提交 Issue

- Bug 报告：请描述问题现象、环境信息、复现步骤
- 功能建议：请描述需求背景、预期功能、适用场景
- 数据问题：请说明数据格式、异常情况、期望行为

### 提交 Pull Request

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/your-feature-name`
3. 编写代码并添加测试
4. 确保所有测试通过：`pytest tests/ -v`
5. 提交代码：`git commit -m "Add: your feature description"`
6. 推送到分支：`git push origin feature/your-feature-name`
7. 创建 Pull Request

### 开发规范

- Python 代码遵循 PEP 8 规范
- 使用 type hint 标注函数参数和返回值类型
- 所有新增模块需包含单元测试
- CLI 命令需在 `docs/cli_guide.md` 中更新文档

## 变更日志

详见 [CHANGELOG.md](CHANGELOG.md)。

## License

MIT License - 详见 [LICENSE](LICENSE) 文件。

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
