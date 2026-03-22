# 场景三：DRG病组专项暗物质分析

## 适用场景

医保办或医务处需要针对某个高暗物质金额或高暗物质率的DRG病组进行深度分析，了解该病组的费用分布、异常情况，并制定针对性的改进措施。例如：CB39（冠状动脉搭桥术）暗物质金额最高，达¥489.22万。

## 输入数据描述

**数据文件**: `data/sample_settlements.csv`

**分析对象**: CB39（冠状动脉搭桥术）

**数据规模**:
- CB39 结算记录: 约 73 条
- 时间跨度: 2025年1月 - 2025年12月
- CB39 患者人次: 881 人次
- CB39 理论收入: ¥3092.11万
- CB39 实际收入: ¥2602.91万
- CB39 暗物质金额: ¥489.22万
- CB39 暗物质率: 15.8%

## 分析命令

### 1. DRG 病组专项分析（控制台）

```bash
python main.py analyze data/sample_settlements.csv --output-dir output/cb39_analysis --report-type drg
```

该命令会：
1. 加载结算数据
2. 计算各DRG病组暗物质
3. 生成DRG排名报告（Top 15）
4. 重点关注 CB39 的排名和指标

### 2. 获取 DRG 费用分布

使用 Python 脚本获取 DRG 费用分布统计：

```python
from src.data_loader import SettlementDataLoader
from src.drg_analyzer import DRGAnalyzer

loader = SettlementDataLoader()
loader.load_csv("data/sample_settlements.csv")
df = loader.get_data()

drg_analyzer = DRGAnalyzer(df)
distribution = drg_analyzer.get_drg_distribution(df, "CB39")

print("CB39 费用分布统计:")
print(f"  均值: ¥{distribution['mean']/10000:.2f}万")
print(f"  中位数: ¥{distribution['median']/10000:.2f}万")
print(f"  标准差: ¥{distribution['std']/10000:.2f}万")
print(f"  异常值数量: {distribution['outliers_count']}")
```

### 3. 与同类 DRG 对比

```python
comparison = drg_analyzer.compare_drg_with_peers(df, "CB39")

print("CB39 与同类DRG对比:")
for metric, values in comparison.items():
    print(f"  {metric}: CB39={values['cb39_value']:.2f}, 同类平均={values['peer_avg']:.2f}")
```

### 4. 获取高风险 DRG 列表

```python
high_risk_drgs = drg_analyzer.get_high_risk_drgs(df, threshold=0.15)

print(f"暗物质率超过15%的DRG病组 ({len(high_risk_drgs)}个):")
for drg in high_risk_drgs[:10]:
    print(f"  {drg['drg_code']} {drg['drg_name']}: {drg['dark_matter_rate']:.1%}")
```

## 预期输出说明

### DRG 排名表（部分）

```
┌──────┬──────┬───────────────┬────────────┬──────────┬────────────┬──────────┐
│ 排名 │ DRG  │ 病组名称      │ 暗物质金额 │ 暗物质率 │   理论收入 │ 患者人次 │
├──────┼──────┼───────────────┼────────────┼──────────┼────────────┼──────────┤
│    1 │ CB39 │ 冠状动脉搭桥… │  ¥489.22万 │    15.8% │ ¥3092.11万 │      881 │
│    2 │ RJ39 │ 多发伤        │  ¥369.87万 │    15.7% │ ¥2351.38万 │      796 │
│    3 │ YJ29 │ 多器官功能障… │  ¥329.95万 │    15.2% │ ¥2164.13万 │      733 │
│    4 │ RJ29 │ 中毒严重多发… │  ¥314.36万 │    15.6% │ ¥2016.10万 │      793 │
│    5 │ CB49 │ 心脏瓣膜手术  │  ¥297.65万 │    15.9% │ ¥1876.45万 │      678 │
...
└──────┴──────┴───────────────┴────────────┴──────────┴────────────┴──────────┘
```

### CB39 费用分布（示例）

| 统计指标 | 理论收入 | 实际收入 | 单次差额 |
|----------|----------|----------|----------|
| 均值 | ¥3.51万 | ¥2.95万 | ¥0.56万 |
| 中位数 | ¥3.42万 | ¥2.88万 | ¥0.54万 |
| 标准差 | ¥0.82万 | ¥0.69万 | ¥0.13万 |
| 最小值 | ¥1.85万 | ¥1.55万 | ¥0.30万 |
| 最大值 | ¥6.12万 | ¥5.15万 | ¥0.97万 |

### CB39 月度趋势（示例）

| 月份 | 结算人次 | 暗物质金额 | 暗物质率 |
|------|----------|------------|----------|
| 2025-01 | 78 | ¥42.5万 | 15.5% |
| 2025-02 | 5 | ¥2.8万 | 16.2% |
| 2025-03 | 72 | ¥39.8万 | 15.9% |
| ... | ... | ... | ... |

### CB39 与同类 DRG 对比（示例）

| 指标 | CB39 | 同类平均 | 差异 |
|------|------|----------|------|
| 暗物质率 | 15.8% | 15.2% | +0.6% |
| 平均住院日 | 14.2天 | 13.8天 | +0.4天 |
| 材料费占比 | 68.5% | 62.3% | +6.2% |

## DRG 画像解读

CB39（冠状动脉搭桥术）暗物质分析的关键发现：

1. **高暗物质金额**: ¥489.22万，全院最高，但暗物质率（15.8%）略高于平均（15.8%）
2. **高材料费占比**: 68.5%的收入来自材料费，远超同类DRG平均（62.3%）
3. **费用分布较分散**: 标准差较大，说明存在异常高费用病例
4. **改进建议**:
   - 重点监控高值耗材使用
   - 核对手术编码准确性
   - 分析异常高费用病例原因

## 使用 Python API 进行深度分析

```python
from src.data_loader import SettlementDataLoader
from src.drg_analyzer import DRGAnalyzer
from src.deduction_analyzer import DeductionAnalyzer

# 加载数据
loader = SettlementDataLoader()
loader.load_csv("data/sample_settlements.csv")
df = loader.get_data()

# 筛选 CB39 数据
cb39_df = df[df['drg_code'] == 'CB39']

# CB39 扣款原因分析
ded_analyzer = DeductionAnalyzer(cb39_df)
reason_dist = ded_analyzer.get_reason_distribution()

print("CB39 扣款原因分布:")
for reason in reason_dist:
    print(f"  {reason.reason_type}: ¥{reason.total_amount/10000:.2f}万 ({reason.percentage:.1%})")

# CB39 高风险科室
drg_analyzer = DRGAnalyzer(cb39_df)
drg_summary = drg_analyzer.get_drg_summary()
print(f"\nCB39 覆盖科室数: {len(drg_summary)}")
```

## 批量 DRG 分析脚本

```python
#!/usr/bin/env python3
"""批量分析所有高风险DRG病组"""
from src.data_loader import SettlementDataLoader
from src.drg_analyzer import DRGAnalyzer

loader = SettlementDataLoader()
loader.load_csv("data/sample_settlements.csv")
df = loader.get_data()

drg_analyzer = DRGAnalyzer(df)

# 获取暗物质率超过15%的DRG
high_risk_drgs = drg_analyzer.get_high_risk_drgs(df, threshold=0.15)

print(f"发现 {len(high_risk_drgs)} 个高风险DRG病组:\n")
for drg in high_risk_drgs:
    print(f"  [{drg['dark_matter_rate']:.1%}] {drg['drg_code']} {drg['drg_name']}")
    print(f"      暗物质金额: ¥{drg['dark_matter_amount']/10000:.2f}万")
    print(f"      患者人次: {drg['patient_count']}\n")
```
