# 场景一：全院年度暗物质分析

## 适用场景

医院管理层需要在年末或季度末对全院医保结算数据进行全面分析，了解整体"暗物质"（因低算、漏算、拒算而损失的看不见的医保收益）情况，生成高管汇报材料。

## 输入数据描述

**数据文件**: `data/sample_settlements.csv`

**数据规模**:
- 结算记录数: 5,000 条
- 时间跨度: 2025年1月 - 2025年12月（12个月）
- 科室数量: 30 个
- DRG病组数量: 71 种

**数据字段**:
| 字段名 | 类型 | 说明 |
|--------|------|------|
| dept_id | string | 科室编号 |
| dept_name | string | 科室名称 |
| drg_code | string | DRG病组编号 |
| drg_name | string | DRG病组名称 |
| month | string | 结算月份（YYYY-MM格式） |
| patient_count | int | 患者人次 |
| theoretical_income | float | 理论收入（元） |
| actual_income | float | 实际收入（元） |
| deduction_amount | float | 扣款金额（元） |
| deduction_reasons | string | 扣款原因（分号分隔） |

**扣款原因分类**:
- 编码错误（约15%）
- 低算（约25%）
- 过度医疗（约10%）
- 材料费超限（约20%）
- 其他（约30%）

## 分析命令

### 1. 完整分析（推荐）

```bash
python main.py analyze data/sample_settlements.csv --output-dir output/annual_report --report-type full
```

该命令会：
1. 加载结算数据
2. 计算全院暗物质总额
3. 生成高管摘要（控制台）
4. 生成科室排名报告（Top 10）
5. 生成DRG病组报告（Top 10）
6. 生成月度趋势报告
7. 将完整结果保存到 `output/annual_report/results.json`

### 2. 仅生成高管摘要

```bash
python main.py analyze data/sample_settlements.csv --output-dir output/summary --report-type summary
```

### 3. 生成可视化图表

```bash
python main.py chart data/sample_settlements.csv --output output/annual_report/charts --format png
```

### 4. 生成 HTML 报告

```bash
python main.py report output/annual_report/results.json --type html --output output/annual_report/report.html
```

### 5. 生成 Markdown 报告

```bash
python main.py report output/annual_report/results.json --type markdown --output output/annual_report/report.md
```

## 预期输出说明

### 控制台输出（高管摘要）

```
┌───────────────────── 医保暗物质探测报告 - 高管摘要 ─────────────────────┐
│ 总结算人次: 5,000                                                           │
│ 总患者人次: 52,903                                                          │
│ 理论总收入: ¥65309.84万                                                     │
│ 实际总收入: ¥54963.52万                                                     │
│ 总扣款金额: ¥10346.32万                                                     │
│ 暗物质总额: ¥10346.32万（暗物质率: 15.8%）                                  │
│                                                                             │
│ 覆盖科室: 30个                                                              │
│ 覆盖DRG病组: 71个                                                           │
│                                                                             │
│ Top 3 问题科室:                                                             │
│   1. ICU: 23.0% (¥549.54万)                                                │
│   2. 心外科: 24.0% (¥539.80万)                                             │
│   3. 急诊科: 21.0% (¥522.20万)                                              │
│                                                                             │
│ Top 3 问题DRG病组:                                                          │
│   1. CB39 冠状动脉搭桥术: 15.8%                                             │
│   2. RJ39 多发伤: 15.7%                                                    │
│   3. YJ29 多器官功能障碍: 15.2%                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### JSON 结果文件结构

`results.json` 包含以下结构：

```json
{
  "overall": {
    "total_records": 5000,
    "total_patients": 52903,
    "total_theoretical_income": 653098400.0,
    "total_actual_income": 549635200.0,
    "total_dark_matter": 103463200.0,
    "dark_matter_rate": 0.158,
    "total_deduction": 103463200.0,
    "num_departments": 30,
    "num_drgs": 71,
    "num_months": 12
  },
  "departments": [
    {
      "entity_name": "ICU",
      "entity_id": "D001",
      "theoretical_income": 23880700.0,
      "actual_income": 18385300.0,
      "dark_matter_amount": 5495400.0,
      "dark_matter_rate": 0.23,
      "patient_count": 1897,
      "deduction_amount": 5495400.0,
      "rank": 1
    },
    // ... 更多科室
  ],
  "drgs": [
    {
      "entity_name": "冠状动脉搭桥术",
      "entity_id": "CB39",
      "theoretical_income": 30921100.0,
      "actual_income": 26029100.0,
      "dark_matter_amount": 4892200.0,
      "dark_matter_rate": 0.158,
      "patient_count": 881,
      "deduction_amount": 4892200.0,
      "rank": 1
    },
    // ... 更多DRG
  ],
  "monthly": [
    {
      "month": "2025-01",
      "theoretical_income": 98693300.0,
      "actual_income": 82721900.0,
      "dark_matter_amount": 15971500.0,
      "dark_matter_rate": 0.162,
      "patient_count": 8343,
      "num_departments": 30,
      "num_records": 417
    },
    // ... 更多月份
  ]
}
```

### 生成的文件清单

执行完整分析后，`output/annual_report/` 目录应包含：

| 文件 | 说明 |
|------|------|
| `results.json` | 完整分析结果（JSON格式） |
| `report.html` | HTML交互式报告（可选） |
| `report.md` | Markdown格式报告（可选） |
| `charts/overview.png` | 暗物质概览图 |
| `charts/department.png` | 科室对比图 |
| `charts/monthly.png` | 月度趋势图 |
| `charts/drg.png` | DRG分布图 |
| `charts/deduction.png` | 扣款原因图 |

## 关键指标解读

| 指标 | 数值 | 解读 |
|------|------|------|
| 暗物质总额 | ¥10346.32万 | 全院因低算、漏算、拒算损失的潜在收益 |
| 暗物质率 | 15.8% | 每100元理论收入中，有15.8元未能收回 |
| Top问题科室 | ICU (23.0%) | ICU的暗物质率最高，需重点关注 |
| Top问题DRG | CB39 (15.8%) | 冠状动脉搭桥术的暗物质金额最大 |

## 下一步分析建议

1. 使用 `python main.py recommend data/sample_settlements.csv` 生成整改建议
2. 针对高暗物质率科室进行专项分析（见场景二）
3. 针对高暗物质金额DRG病组进行专项分析（见场景三）
