#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Sample Data Generator
生成模拟的医院医保结算数据，用于测试和分析演示
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# 科室列表（30个）
DEPARTMENTS = [
    ("D001", "心内科"),
    ("D002", "骨科"),
    ("D003", "神经内科"),
    ("D004", "呼吸内科"),
    ("D005", "消化内科"),
    ("D006", "内分泌科"),
    ("D007", "肾内科"),
    ("D008", "血液科"),
    ("D009", "肿瘤内科"),
    ("D010", "普外科"),
    ("D011", "泌尿外科"),
    ("D012", "神经外科"),
    ("D013", "心外科"),
    ("D014", "胸外科"),
    ("D015", "烧伤科"),
    ("D016", "妇科"),
    ("D017", "产科"),
    ("D018", "儿科"),
    ("D019", "眼科"),
    ("D020", "耳鼻喉科"),
    ("D021", "口腔科"),
    ("D022", "皮肤科"),
    ("D023", "感染科"),
    ("D024", "急诊科"),
    ("D025", "ICU"),
    ("D026", "康复科"),
    ("D027", "中医科"),
    ("D028", "麻醉科"),
    ("D029", "放射科"),
    ("D030", "超声科"),
]

# DRG 病组列表（按类别分组）
DRGS = [
    # 循环系统
    ("CB39", "冠状动脉搭桥术", 35000),
    ("CB49", "心脏瓣膜手术", 28000),
    ("FB29", "急性心肌梗死", 8500),
    ("FB39", "心衰", 6500),
    ("FB49", "心律失常", 5500),
    # 骨骼系统
    ("FJ29", "膝关节置换术", 22000),
    ("FJ39", "髋关节置换术", 25000),
    ("FJ49", "脊柱手术", 18000),
    ("FJ59", "骨折内固定术", 8500),
    ("FJ69", "关节手术", 7500),
    # 神经系统
    ("BB29", "颅脑手术", 25000),
    ("BB39", "脑血管病", 9000),
    ("BB49", "癫痫", 5500),
    # 呼吸系统
    ("EB29", "肺部手术", 20000),
    ("EB39", "肺炎", 6500),
    ("EB49", "慢性阻塞性肺病", 7000),
    ("EB59", "哮喘", 5000),
    # 消化系统
    ("GB29", "胃切除术", 15000),
    ("GB39", "肠切除术", 14000),
    ("GB49", "阑尾炎手术", 8000),
    ("GB59", "胆囊手术", 9000),
    ("GB69", "消化道出血", 7500),
    # 内分泌
    ("KB29", "甲状腺手术", 7000),
    ("KB39", "糖尿病", 5500),
    # 泌尿系统
    ("HB29", "肾脏手术", 16000),
    ("HB39", "肾透析", 12000),
    ("HB49", "尿路结石", 6000),
    # 血液/肿瘤
    ("RB29", "淋巴瘤手术", 18000),
    ("RB39", "白血病", 25000),
    ("RB49", "化疗", 15000),
    # 妇产科
    ("OB29", "剖宫产", 8000),
    ("OB39", "阴道分娩", 5000),
    ("OC29", "子宫手术", 9500),
    # 儿科
    ("PD29", "新生儿疾病", 10000),
    ("PD39", "儿童肺炎", 5500),
    # 眼科
    ("CZ29", "白内障手术", 6500),
    ("CZ39", "视网膜手术", 12000),
    # 耳鼻喉
    ("DZ29", "鼻窦手术", 5500),
    ("DZ39", "扁桃体手术", 4500),
    # 其他
    ("AZ29", "感染性疾病", 7000),
    ("AZ39", "过敏反应", 4000),
    ("AZ49", "中毒", 6000),
    # 追加更多DRG以达到100+
    ("IJ29", "肝胆手术", 17000),
    ("IJ39", "胰腺手术", 22000),
    ("IJ49", "疝气手术", 6500),
    ("MJ29", "皮肤手术", 5000),
    ("MJ39", "皮肤感染", 4000),
    ("NJ29", "乳腺手术", 8500),
    ("NJ39", "乳腺恶性肿瘤", 12000),
    ("PJ29", "新生儿手术", 18000),
    ("PJ39", "先天畸形", 20000),
    ("QJ29", "精神障碍", 5500),
    ("QJ39", "抑郁障碍", 4500),
    ("RJ29", "中毒严重多发伤", 25000),
    ("RJ39", "多发伤", 30000),
    ("SJ29", "脊柱融合术", 20000),
    ("SJ39", "椎间盘手术", 9500),
    ("TJ29", "血管手术", 18000),
    ("TJ39", "静脉手术", 7000),
    ("UJ29", "关节置换翻修", 28000),
    ("UJ39", "关节镜手术", 8500),
    ("VJ29", "男性生殖手术", 7500),
    ("VJ39", "前列腺手术", 10000),
    ("WJ29", "风湿性疾病", 6500),
    ("WJ39", "骨关节病", 5500),
    ("XJ29", "骨髓增殖性疾病", 15000),
    ("XJ39", "贫血", 5000),
    ("YJ29", "多器官功能障碍", 30000),
    ("YJ39", "脓毒症", 15000),
    ("ZJ29", "呼吸衰竭", 18000),
    ("ZJ39", "ARDS", 22000),
]

# 扣款原因及其分布
DEDUCTION_REASONS = {
    "编码错误": 0.15,
    "低算": 0.25,
    "过度医疗": 0.10,
    "材料费超限": 0.20,
    "检查项目不符": 0.08,
    "药品适应症不符": 0.07,
    "操作时间不符": 0.05,
    "其他": 0.10,
}

# 各科室的基础暗物质率（有些科室更高）
DEPT_BASE_DARK_MATTER_RATES = {
    "D001": 0.22,  # 心内科 - 高
    "D002": 0.25,  # 骨科 - 高
    "D003": 0.20,  # 神经内科 - 较高
    "D004": 0.15,  # 呼吸内科 - 正常
    "D005": 0.14,  # 消化内科 - 正常
    "D006": 0.12,  # 内分泌科 - 较低
    "D007": 0.16,  # 肾内科 - 正常
    "D008": 0.18,  # 血液科 - 较高
    "D009": 0.22,  # 肿瘤内科 - 高
    "D010": 0.15,  # 普外科 - 正常
    "D011": 0.14,  # 泌尿外科 - 正常
    "D012": 0.19,  # 神经外科 - 较高
    "D013": 0.24,  # 心外科 - 高
    "D014": 0.17,  # 胸外科 - 较高
    "D015": 0.18,  # 烧伤科 - 较高
    "D016": 0.11,  # 妇科 - 较低
    "D017": 0.09,  # 产科 - 低
    "D018": 0.13,  # 儿科 - 正常
    "D019": 0.10,  # 眼科 - 低
    "D020": 0.11,  # 耳鼻喉科 - 较低
    "D021": 0.12,  # 口腔科 - 较低
    "D022": 0.13,  # 皮肤科 - 正常
    "D023": 0.16,  # 感染科 - 正常
    "D024": 0.21,  # 急诊科 - 高
    "D025": 0.23,  # ICU - 高
    "D026": 0.10,  # 康复科 - 低
    "D027": 0.12,  # 中医科 - 较低
    "D028": 0.14,  # 麻醉科 - 正常
    "D029": 0.15,  # 放射科 - 正常
    "D030": 0.13,  # 超声科 - 正常
}


def generate_deduction_reason():
    """根据概率分布生成扣款原因"""
    reasons = []
    r = random.random()
    cumulative = 0
    for reason, prob in DEDUCTION_REASONS.items():
        cumulative += prob
        if r < cumulative:
            reasons.append(reason)
            break
    # 有30%概率有多个原因
    if random.random() < 0.30:
        for reason, prob in DEDUCTION_REASONS.items():
            if random.random() < 0.3 and reason not in reasons:
                reasons.append(reason)
                break
    return "; ".join(reasons) if reasons else "无扣款"


def generate_records(num_records=5000):
    """生成模拟结算记录"""
    records = []
    base_date = datetime(2025, 1, 1)

    # 确保每个月份至少有一定数量的记录（约10%均匀分配）
    guaranteed_per_month = 50  # 每个月份至少50条记录，确保12个月都有
    for month_offset in range(12):
        for _ in range(guaranteed_per_month):
            # 随机选择科室和DRG
            dept_id, dept_name = random.choice(DEPARTMENTS)
            drg_code, drg_name, base_rate = random.choice(DRGS)

            # 指定月份（使用 relativedelta 确保正确月份计算）
            from dateutil.relativedelta import relativedelta
            month_date = base_date + relativedelta(months=month_offset)
            month_str = month_date.strftime("%Y-%m")

            # 患者人次（1-20）
            patient_count = random.randint(1, 20)

            # 理论收入（人次 × 基准费率 × 随机系数）
            rate_variation = random.uniform(0.8, 1.2)
            theoretical_income = round(patient_count * base_rate * rate_variation, 2)

            # 暗物质率（科室基础 + 月份随机波动）
            month_factor = 1 + (random.random() - 0.5) * 0.1
            dark_matter_rate = DEPT_BASE_DARK_MATTER_RATES.get(dept_id, 0.15) * month_factor

            # 实际收入
            actual_income = round(theoretical_income * (1 - dark_matter_rate), 2)

            # 扣款金额
            deduction_amount = round(theoretical_income - actual_income, 2)

            # 扣款原因（如果扣款金额>0）
            deduction_reasons_str = generate_deduction_reason() if deduction_amount > 0 else "无扣款"

            records.append({
                "dept_id": dept_id,
                "dept_name": dept_name,
                "drg_code": drg_code,
                "drg_name": drg_name,
                "month": month_str,
                "patient_count": patient_count,
                "theoretical_income": theoretical_income,
                "actual_income": actual_income,
                "deduction_amount": deduction_amount,
                "deduction_reasons": deduction_reasons_str,
            })

    # 剩余记录随机分配
    remaining_records = num_records - len(records)
    for _ in range(remaining_records):
        # 随机选择科室和DRG
        dept_id, dept_name = random.choice(DEPARTMENTS)
        drg_code, drg_name, base_rate = random.choice(DRGS)

        # 随机月份（2025年1-12月）
        month_offset = random.randint(0, 11)
        month_date = base_date + timedelta(days=30 * month_offset)
        month_str = month_date.strftime("%Y-%m")

        # 患者人次（1-20）
        patient_count = random.randint(1, 20)

        # 理论收入（人次 × 基准费率 × 随机系数）
        rate_variation = random.uniform(0.8, 1.2)
        theoretical_income = round(patient_count * base_rate * rate_variation, 2)

        # 暗物质率（科室基础 + 月份随机波动）
        month_factor = 1 + (random.random() - 0.5) * 0.1
        dark_matter_rate = DEPT_BASE_DARK_MATTER_RATES.get(dept_id, 0.15) * month_factor

        # 实际收入
        actual_income = round(theoretical_income * (1 - dark_matter_rate), 2)

        # 扣款金额
        deduction_amount = round(theoretical_income - actual_income, 2)

        # 扣款原因（如果扣款金额>0）
        deduction_reasons_str = generate_deduction_reason() if deduction_amount > 0 else "无扣款"

        records.append({
            "dept_id": dept_id,
            "dept_name": dept_name,
            "drg_code": drg_code,
            "drg_name": drg_name,
            "month": month_str,
            "patient_count": patient_count,
            "theoretical_income": theoretical_income,
            "actual_income": actual_income,
            "deduction_amount": deduction_amount,
            "deduction_reasons": deduction_reasons_str,
        })

    return records


def save_to_csv(records, output_path):
    """保存到CSV文件"""
    fieldnames = [
        "dept_id", "dept_name", "drg_code", "drg_name", "month",
        "patient_count", "theoretical_income", "actual_income",
        "deduction_amount", "deduction_reasons"
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)
    print(f"数据已保存到: {output_path}")
    print(f"共生成 {len(records)} 条结算记录")


def main():
    """主函数"""
    random.seed(42)  # 固定随机种子以便复现

    # 生成5000条记录（12个月 × 30科室 × 约14条/科室/月）
    records = generate_records(num_records=5000)

    # 保存到CSV
    output_path = Path(__file__).parent / "sample_settlements.csv"
    save_to_csv(records, output_path)

    # 打印统计摘要
    total_theoretical = sum(r["theoretical_income"] for r in records)
    total_actual = sum(r["actual_income"] for r in records)
    total_deduction = sum(r["deduction_amount"] for r in records)
    dark_matter_rate = total_deduction / total_theoretical if total_theoretical > 0 else 0

    print(f"\n=== 数据统计摘要 ===")
    print(f"总理论收入: ¥{total_theoretical:,.2f}")
    print(f"总实际收入: ¥{total_actual:,.2f}")
    print(f"总扣款金额: ¥{total_deduction:,.2f}")
    print(f"整体暗物质率: {dark_matter_rate:.1%}")
    print(f"覆盖科室数: {len(set(r['dept_id'] for r in records))}")
    print(f"覆盖DRG数: {len(set(r['drg_code'] for r in records))}")
    print(f"覆盖月份: {sorted(set(r['month'] for r in records))}")


if __name__ == "__main__":
    main()
