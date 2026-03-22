# 场景二：科室专项暗物质分析

## 适用场景

医院质控办或医保办需要针对某个高暗物质率的科室进行深度分析，找出该科室的主要问题和改进方向。例如：ICU的暗物质率高达23.0%，需要专项分析。

## 输入数据描述

**数据文件**: `data/sample_settlements.csv`

**分析对象**: ICU（科室编号：D001）

**数据规模**:
- ICU 结算记录: 约 400+ 条
- 时间跨度: 2025年1月 - 2025年12月
- ICU 患者人次: 1,897 人次
- ICU 理论收入: ¥2388.07万
- ICU 实际收入: ¥1838.53万
- ICU 暗物质金额: ¥549.54万
- ICU 暗物质率: 23.0%

## 分析命令

### 1. 科室专项分析（控制台）

```bash
python main.py analyze data/sample_settlements.csv --output-dir output/icu_analysis --report-type dept
```

该命令会：
1. 加载结算数据
2. 计算各科室暗物质
3. 生成科室排名报告（Top 15）
4. 重点关注 ICU 的排名和指标

### 2. 获取科室月度趋势

使用 Python 脚本获取特定科室趋势：

```python
from src.data_loader import SettlementDataLoader
from src.dept_analyzer import DepartmentAnalyzer

loader = SettlementDataLoader()
loader.load_csv("data/sample_settlements.csv")
df = loader.get_data()

dept_analyzer = DepartmentAnalyzer(df)
trend = dept_analyzer.get_dept_trend(df, "ICU")

print("ICU 月度暗物质趋势:")
for month_data in trend:
    print(f"  {month_data['month']}: 暗物质率 {month_data['dark_matter_rate']:.1%}")
```

### 3. 获取科室画像

```python
dept_profile = dept_analyzer.get_dept_profile(df, "ICU")

print(f"科室: {dept_profile['dept_name']}")
print(f"暗物质金额: {dept_profile['dark_matter_amount']/10000:.2f}万")
print(f"暗物质率: {dept_profile['dark_matter_rate']:.1%}")
print(f"主要扣款原因: {dept_profile['main_deduction_reasons']}")
print(f"主要问题DRG: {dept_profile['main_problem_drgs']}")
```

### 4. 生成科室 HTML 报告

```bash
python main.py report output/icu_analysis/results.json --type html --output output/icu_analysis/icu_report.html --dept ICU
```

## 预期输出说明

### 科室排名表（部分）

```
┌──────┬──────────┬────────────┬──────────┬────────────┬───────────┬──────────┐
│ 排名 │ 科室     │ 暗物质金额 │ 暗物质率 │   理论收入 │  实际收入 │ 患者人次 │
├──────┼──────────┼────────────┼──────────┼────────────┼───────────┼──────────┤
│    1 │ ICU      │  ¥549.54万 │    23.0% │ ¥2388.07万 │ ¥1838.53… │     1897 │
│    2 │ 心外科   │  ¥539.80万 │    24.0% │ ¥2245.27万 │ ¥1705.47… │     1772 │
│    3 │ 急诊科   │  ¥522.20万 │    21.0% │ ¥2486.70万 │ ¥1964.49… │     2023 │
│    4 │ 骨科     │  ¥484.07万 │    25.0% │ ¥1935.95万 │ ¥1451.88… │     1706 │
...
└──────┴──────────┴────────────┴──────────┴────────────┴───────────┴──────────┘
```

### ICU 月度趋势（示例）

| 月份 | 理论收入 | 实际收入 | 暗物质金额 | 暗物质率 |
|------|----------|----------|------------|----------|
| 2025-01 | ¥198.5万 | ¥152.8万 | ¥45.7万 | 23.0% |
| 2025-02 | ¥15.2万 | ¥11.7万 | ¥3.5万 | 23.0% |
| 2025-03 | ¥180.3万 | ¥138.8万 | ¥41.5万 | 23.0% |
| ... | ... | ... | ... | ... |

### ICU 扣款原因分布（示例）

| 扣款原因 | 金额 | 占比 |
|----------|------|------|
| 材料费超限 | ¥219.8万 | 40.0% |
| 低算 | ¥164.9万 | 30.0% |
| 编码错误 | ¥82.4万 | 15.0% |
| 过度医疗 | ¥54.9万 | 10.0% |
| 其他 | ¥27.5万 | 5.0% |

### ICU 主要问题 DRG（示例）

| DRG编码 | DRG名称 | 暗物质金额 | 暗物质率 |
|---------|---------|------------|----------|
| YJ29 | 多器官功能障碍 | ¥89.5万 | 28.5% |
| RJ39 | 多发伤 | ¥76.2万 | 25.3% |
| CB39 | 冠状动脉搭桥术 | ¥68.4万 | 24.1% |

## 科室画像解读

ICU 科室暗物质分析的关键发现：

1. **高暗物质率**: 23.0%，显著高于全院平均（15.8%）
2. **主要扣款原因**: 材料费超限（40%），说明 ICU 使用的耗材可能存在滥用或计费不规范
3. **主要问题DRG**: 多器官功能障碍、多发伤等重症DRG，暗物质率偏高
4. **改进建议**:
   - 加强耗材使用规范
   - 核对重症DRG编码准确性
   - 优化计费流程

## 使用 Python API 进行深度分析

```python
from src.data_loader import SettlementDataLoader
from src.dept_analyzer import DepartmentAnalyzer
from src.deduction_analyzer import DeductionAnalyzer

# 加载数据
loader = SettlementDataLoader()
loader.load_csv("data/sample_settlements.csv")
df = loader.get_data()

# 筛选 ICU 数据
icu_df = df[df['dept_name'] == 'ICU']

# ICU 扣款原因分析
ded_analyzer = DeductionAnalyzer(icu_df)
reason_dist = ded_analyzer.get_reason_distribution()

print("ICU 扣款原因分布:")
for reason in reason_dist:
    print(f"  {reason.reason_type}: ¥{reason.total_amount/10000:.2f}万 ({reason.percentage:.1%})")
```
