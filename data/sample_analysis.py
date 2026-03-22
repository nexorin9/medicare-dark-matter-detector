#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Sample Analysis Script
演示如何调用各模块进行自定义分析
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_loader import SettlementDataLoader
from src.dark_matter_engine import DarkMatterEngine
from src.dept_analyzer import DepartmentAnalyzer
from src.drg_analyzer import DRGAnalyzer
from src.deduction_analyzer import DeductionAnalyzer
from src.recommendations import generate_overall_recommendations


def main():
    """主函数：演示完整分析流程"""
    # 1. 加载数据
    loader = SettlementDataLoader()
    loader.load_csv("data/sample_settlements.csv")
    df = loader.get_data()

    # 2. 打印数据摘要
    stats = loader.get_summary_stats()
    print("=== 数据摘要 ===")
    for key, value in stats.items():
        print(f"  {key}: {value}")

    # 3. 计算暗物质
    engine = DarkMatterEngine(df)
    results = engine.get_all_results()

    # 4. 科室分析
    dept_analyzer = DepartmentAnalyzer(df)
    dept_summary = dept_analyzer.get_dept_summary()
    dept_anomalies = dept_analyzer.detect_dept_anomalies()

    print("\n=== 科室分析 ===")
    print(f"发现 {len(dept_anomalies)} 个异常科室（暗物质率显著偏高）")
    for anomaly in dept_anomalies[:3]:
        print(f"  - {anomaly['dept_name']}: {anomaly['dark_matter_rate']:.1%}")

    # 5. DRG分析
    drg_analyzer = DRGAnalyzer(df)
    drg_summary = drg_analyzer.get_drg_summary()
    drg_anomalies = drg_analyzer.detect_drg_anomalies()

    print("\n=== DRG分析 ===")
    print(f"发现 {len(drg_anomalies)} 个高风险DRG病组")
    for anomaly in drg_anomalies[:3]:
        print(f"  - {anomaly['drg_code']} {anomaly['drg_name'][:15]}: {anomaly['dark_matter_rate']:.1%}")

    # 6. 扣款原因分析
    ded_analyzer = DeductionAnalyzer(df)
    reason_dist = ded_analyzer.get_reason_distribution()

    print("\n=== 扣款原因分布 ===")
    for reason in reason_dist[:5]:
        print(f"  - {reason.reason_type}: {reason.total_amount/10000:.1f}万 ({reason.percentage:.1%})")

    # 7. 生成整改建议
    recommendations = generate_overall_recommendations(results)

    print("\n=== 整改建议 ===")
    for rec in recommendations:
        print(f"  [{rec['priority'].upper()}] {rec['title']}")
        print(f"    {rec['description'][:80]}...")

    print("\n分析完成！")


if __name__ == "__main__":
    main()
