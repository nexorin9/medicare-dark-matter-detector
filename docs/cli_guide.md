# CLI 使用指南

## 安装

```bash
pip install -r requirements.txt
```

## 命令

### analyze - 分析结算数据

分析单个医保结算数据文件：

```bash
python main.py analyze data/sample_settlements.csv --format csv --output-dir output/ --report-type full
```

参数：
- `FILE`: 输入文件路径（必需）
- `--format`: 文件格式，可选 `csv`（默认）、`excel`、`json`
- `--output-dir`: 输出目录，默认 `output/`
- `--report-type`: 报告类型，可选 `summary`（摘要）、`dept`（科室）、`drg`（DRG）、`full`（完整）
- `--verbose`: 显示详细日志

### batch - 批量分析

批量分析目录下所有匹配的文件：

```bash
python main.py batch data/ --pattern *.csv --output-dir output/
```

参数：
- `DIR`: 目录路径（必需）
- `--pattern`: 文件匹配模式，默认 `*.csv`
- `--output-dir`: 输出目录，默认 `output/`

### report - 生成报告

从已有分析结果生成指定格式的报告：

```bash
# 终端报告
python main.py report output/results.json --type console

# HTML 报告
python main.py report output/results.json --type html --output report.html

# Markdown 报告
python main.py report output/results.json --type markdown --output report.md

# Excel 报告
python main.py report output/results.json --type excel --output report.xlsx
```

参数：
- `RESULTS_FILE`: 分析结果 JSON 文件路径（必需）
- `--type`: 报告格式，可选 `console`、`html`、`markdown`、`excel`
- `--output`: 输出文件路径

### chart - 生成图表

从结算数据直接生成可视化图表：

```bash
python main.py chart data/sample_settlements.csv --output charts/ --format png
```

参数：
- `DATA_FILE`: 结算数据文件路径（必需）
- `--output`: 图表输出目录，默认 `dark_matter_charts/`
- `--format`: 图片格式，可选 `png`（默认）、`svg`、`pdf`

### recommend - 生成整改建议

基于结算数据生成整改建议：

```bash
python main.py recommend data/sample_settlements.csv
```

参数：
- `DATA_FILE`: 结算数据文件路径（必需）
