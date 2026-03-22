#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Markdown Report Generator
Markdown 报告生成器
"""
from pathlib import Path
from typing import Dict, List
from datetime import datetime


def format_currency(amount: float) -> str:
    """格式化货币"""
    if abs(amount) >= 10000:
        return f"¥{amount / 10000:.2f}万"
    return f"¥{amount:,.2f}"


def format_rate(rate: float) -> str:
    """格式化百分比"""
    return f"{rate * 100:.1f}%"


def format_number(num: float) -> str:
    """格式化数字，添加千分位"""
    return f"{num:,.0f}"


def _get_deduction_section(results: Dict) -> List[str]:
    """生成扣款原因分析章节"""
    lines = []
    deductions = results.get("deductions", [])

    lines.append("## 扣款原因分析\n")

    if not deductions:
        lines.append("*扣款原因详情需在分析时包含扣款数据方可显示。*\n")
        return lines

    lines.append("### 扣款原因分布\n")
    lines.append("| 扣款原因 | 扣款金额 | 占比 | 涉及记录数 |")
    lines.append("|----------|----------|------|------------|")

    for ded in deductions:
        lines.append(
            f"| {ded.get('reason_type', '-')} | "
            f"**{format_currency(ded.get('total_amount', 0))}** | "
            f"{format_rate(ded.get('percentage', 0))} | "
            f"{ded.get('record_count', 0):,} |"
        )
    lines.append("\n")

    # 异常扣款原因
    anomalous = results.get("anomalous_deductions", [])
    if anomalous:
        lines.append("### 异常扣款原因\n")
        lines.append("以下扣款原因占比显著高于平均水平：\n")
        for item in anomalous:
            lines.append(
                f"- **{item.get('reason_type', '')}**: 占比 {format_rate(item.get('percentage', 0))}，"
                f"高于平均 {format_rate(item.get('avg_percentage', 0))}，"
                f"涉及 {len(item.get('affected_entities', []))} 个科室"
            )
        lines.append("")

    return lines


def generate_markdown_report(results: Dict, output_path: str) -> None:
    """生成 Markdown 格式报告

    报告结构：
    1. 高管摘要
    2. 科室暗物质分析
    3. DRG病组分析
    4. 扣款原因分析
    5. 月度趋势
    6. 整改建议
    7. 数据说明与分析方法
    """
    overall = results.get("overall", {})
    departments = results.get("departments", [])
    drgs = results.get("drgs", [])
    monthly = results.get("monthly", [])

    lines = []

    # ========== 标题 ==========
    lines.append("# 医保暗物质探测报告\n")
    lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
    lines.append("---\n")

    # ========== 高管摘要 ==========
    lines.append("## 高管摘要\n")

    total_dm = overall.get("total_dark_matter", 0)
    total_theo = overall.get("total_theoretical_income", 0)
    total_actual = overall.get("total_actual_income", 0)
    dm_rate = total_dm / total_theo if total_theo > 0 else 0

    lines.append("| 指标 | 数值 |")
    lines.append("|------|------|")
    lines.append(f"| 总结算人次 | {overall.get('total_records', 0):,} |")
    lines.append(f"| 总患者人次 | {overall.get('total_patients', 0):,} |")
    lines.append(f"| 理论总收入 | {format_currency(total_theo)} |")
    lines.append(f"| 实际总收入 | {format_currency(total_actual)} |")
    lines.append(f"| **暗物质总额** | **{format_currency(total_dm)}** |")
    lines.append(f"| **暗物质率** | **{format_rate(dm_rate)}** |")
    lines.append(f"| 覆盖科室 | {overall.get('num_departments', 0)} 个 |")
    lines.append(f"| 覆盖DRG | {overall.get('num_drgs', 0)} 个 |")
    lines.append(f"| 覆盖月份 | {overall.get('num_months', 0)} 个月 |")
    lines.append("\n")

    # 关键发现
    lines.append("### 关键发现\n")
    top_dept = departments[0] if departments else {}
    top_drg = drgs[0] if drgs else {}
    if top_dept:
        lines.append(f"- **最高暗物质金额科室**: {top_dept.get('entity_name', '-')}（{format_currency(top_dept.get('dark_matter_amount', 0))}，暗物质率 {format_rate(top_dept.get('dark_matter_rate', 0))}）\n")
    if top_drg:
        lines.append(f"- **最高暗物质金额DRG**: {top_drg.get('entity_id', '-')} {str(top_drg.get('entity_name', ''))[:20]}（{format_currency(top_drg.get('dark_matter_amount', 0))}）\n")
    lines.append("\n")

    # ========== 科室暗物质分析 ==========
    lines.append("## 科室暗物质分析\n")

    lines.append("| 排名 | 科室 | 理论收入 | 实际收入 | 暗物质金额 | 暗物质率 | 患者人次 |")
    lines.append("|------|------|----------|----------|------------|----------|----------|")

    for dept in departments[:15]:
        lines.append(
            f"| {dept.get('rank', '-')} | {dept.get('entity_name', '-')} | "
            f"{format_currency(dept.get('theoretical_income', 0))} | "
            f"{format_currency(dept.get('actual_income', 0))} | "
            f"**{format_currency(dept.get('dark_matter_amount', 0))}** | "
            f"{format_rate(dept.get('dark_matter_rate', 0))} | "
            f"{dept.get('patient_count', 0):,} |"
        )
    lines.append("\n")

    # ========== DRG 病组分析 ==========
    lines.append("## DRG 病组分析\n")

    lines.append("| 排名 | DRG | 病组名称 | 理论收入 | 实际收入 | 暗物质金额 | 暗物质率 | 患者人次 |")
    lines.append("|------|-----|----------|----------|----------|------------|----------|----------|")

    for drg in drgs[:20]:
        lines.append(
            f"| {drg.get('rank', '-')} | `{drg.get('entity_id', '-')}` | "
            f"{str(drg.get('entity_name', '-'))[:20]} | "
            f"{format_currency(drg.get('theoretical_income', 0))} | "
            f"{format_currency(drg.get('actual_income', 0))} | "
            f"**{format_currency(drg.get('dark_matter_amount', 0))}** | "
            f"{format_rate(drg.get('dark_matter_rate', 0))} | "
            f"{drg.get('patient_count', 0):,} |"
        )
    lines.append("\n")

    # ========== 扣款原因分析 ==========
    lines.extend(_get_deduction_section(results))

    # ========== 月度趋势 ==========
    lines.append("## 月度趋势\n")

    lines.append("| 月份 | 理论收入 | 实际收入 | 暗物质金额 | 暗物质率 | 患者人次 |")
    lines.append("|------|----------|----------|------------|----------|----------|")

    for month in monthly:
        lines.append(
            f"| {month.get('month', '-')} | "
            f"{format_currency(month.get('theoretical_income', 0))} | "
            f"{format_currency(month.get('actual_income', 0))} | "
            f"**{format_currency(month.get('dark_matter_amount', 0))}** | "
            f"{format_rate(month.get('dark_matter_rate', 0))} | "
            f"{month.get('patient_count', 0):,} |"
        )
    lines.append("\n")

    # ========== 整改建议 ==========
    lines.append("## 整改建议\n")

    # 优先级说明
    lines.append("**建议优先级说明**：高优先级（预计可挽回 >30% 暗物质）、中优先级（预计可挽回 15-30%）、低优先级（预计可挽回 <15%）\n\n")

    high_rate_depts = [d for d in departments if d.get("dark_matter_rate", 0) > dm_rate * 1.5][:5]
    if high_rate_depts:
        lines.append("### 重点关注科室\n")
        for dept in high_rate_depts:
            lines.append(
                f"- **{dept.get('entity_name', '')}**: 暗物质率 {format_rate(dept.get('dark_matter_rate', 0))}，"
                f"金额 {format_currency(dept.get('dark_matter_amount', 0))}，"
                f"高于全院平均 {format_rate(dm_rate)}"
            )
        lines.append("")

    high_rate_drgs = [d for d in drgs if d.get("dark_matter_rate", 0) > dm_rate * 1.5][:5]
    if high_rate_drgs:
        lines.append("### 重点关注 DRG 病组\n")
        for drg in high_rate_drgs:
            lines.append(
                f"- `{drg.get('entity_id', '')}` {str(drg.get('entity_name', ''))[:30]}: "
                f"暗物质率 {format_rate(drg.get('dark_matter_rate', 0))}，"
                f"暗物质金额 {format_currency(drg.get('dark_matter_amount', 0))}"
            )
        lines.append("")

    # ========== 数据说明与分析方法 ==========
    lines.append("---\n")
    lines.append("## 数据说明与分析方法\n")

    lines.append("### 数据来源\n")
    lines.append(f"- 数据时间范围：{monthly[0].get('month', '未知') if monthly else '未知'} 至 {monthly[-1].get('month', '未知') if monthly else '未知'}\n")
    lines.append(f"- 总结算记录：{overall.get('total_records', 0):,} 条\n")
    lines.append(f"- 涉及科室：{overall.get('num_departments', 0)} 个\n")
    lines.append(f"- 涉及DRG病组：{overall.get('num_drgs', 0)} 个\n")
    lines.append("\n")

    lines.append("### 指标定义\n")
    lines.append("| 指标 | 定义 | 计算公式 |")
    lines.append("|------|------|----------|")
    lines.append("| 理论收入 | 根据DRG标准和患者人次计算的总收入 | DRG基准费率 × 患者人次 |")
    lines.append("| 实际收入 | 扣除各类扣款后的实际到账收入 | 理论收入 - 扣款金额 |")
    lines.append("| 暗物质金额 | 理论收入与实际收入的差值 | 理论收入 - 实际收入 |")
    lines.append("| 暗物质率 | 暗物质金额占理论收入的比例 | 暗物质金额 ÷ 理论收入 |")
    lines.append("\n")

    lines.append("### 分析方法\n")
    lines.append("1. **数据加载与清洗**：支持 CSV、Excel、JSON 格式输入，自动标准化字段名称\n")
    lines.append("2. **暗物质计算**：按科室和DRG病组两个维度分别计算暗物质金额和暗物质率\n")
    lines.append("3. **异常检测**：通过比较各科室/DRG的暗物质率与全院平均水平，识别异常实体\n")
    lines.append("4. **趋势分析**：按月度统计暗物质变化趋势，识别恶化或改善迹象\n")
    lines.append("5. **整改建议**：基于分析结果，按优先级生成针对性的整改建议\n")
    lines.append("\n")

    lines.append("### 扣款原因分类\n")
    lines.append("- **编码错误**：诊断编码、手术编码与实际诊疗不符\n")
    lines.append("- **低算**：DRG分值/费率计算低于标准\n")
    lines.append("- **过度医疗**：存在过度检查、过度用药等行为\n")
    lines.append("- **材料费超限**：耗材使用超出DRG支付标准\n")
    lines.append("- **其他**：包括检查项目不符、药品适应症不符等\n")
    lines.append("\n")

    lines.append("### 注意事项\n")
    lines.append("- 本报告仅供参考，实际整改效果需结合具体情况验证\n")
    lines.append("- 预期可挽回金额为估算值，实际挽回比例可能有所不同\n")
    lines.append("- 建议优先处理高优先级问题，再逐步推进中低优先级整改\n")
    lines.append("\n")

    lines.append("---\n")
    lines.append(f"*本报告由 Medicare Dark Matter Detector 自动生成 | 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
