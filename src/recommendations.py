#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Recommendations Generator
整改建议生成器
"""
from typing import Dict, List


def format_currency(amount: float) -> str:
    """格式化货币"""
    if abs(amount) >= 10000:
        return f"¥{amount / 10000:.2f}万"
    return f"¥{amount:,.2f}"


def generate_overall_recommendations(results: Dict) -> List[Dict]:
    """生成整体整改建议"""
    overall = results.get("overall", {})
    departments = results.get("departments", [])
    drgs = results.get("drgs", [])

    overall_rate = overall.get("dark_matter_rate", 0)
    total_dm = overall.get("total_dark_matter", 0)
    recommendations = []

    # 1. 高暗物质率科室建议
    high_rate_depts = [d for d in departments if d.get("dark_matter_rate", 0) > overall_rate * 1.5]
    if high_rate_depts:
        total_high_risk = sum(d.get("dark_matter_amount", 0) for d in high_rate_depts)
        recommendations.append({
            "priority": "high",
            "title": "重点关注高暗物质率科室",
            "description": f"发现 {len(high_rate_depts)} 个科室暗物质率显著偏高（高于全院平均的1.5倍），"
                          f"合计暗物质金额 {format_currency(total_high_risk)}。"
                          f"建议对这些科室进行专项审计，检查是否存在编码错误、低算等问题。",
            "expected_recovery": total_high_risk * 0.3,  # 假设可挽回30%
            "affected_entities": [d.get("entity_name", "") for d in high_rate_depts[:5]],
        })

    # 2. 高暗物质金额科室建议
    high_amount_depts = departments[:5]
    if high_amount_depts and high_amount_depts[0].get("dark_matter_amount", 0) > total_dm * 0.1:
        top_dept = high_amount_depts[0]
        recommendations.append({
            "priority": "high",
            "title": f"关注 {top_dept.get('entity_name', '')} 科室",
            "description": f"该科室暗物质金额最大（{format_currency(top_dept.get('dark_matter_amount', 0))}），"
                          f"暗物质率 {top_dept.get('dark_matter_rate', 0)*100:.1f}%。"
                          f"建议优先对该科室进行流程优化和编码规范培训。",
            "expected_recovery": top_dept.get("dark_matter_amount", 0) * 0.25,
            "affected_entities": [top_dept.get("entity_name", "")],
        })

    # 3. 高暗物质率 DRG 建议
    high_rate_drgs = [d for d in drgs if d.get("dark_matter_rate", 0) > overall_rate * 1.5]
    if high_rate_drgs:
        recommendations.append({
            "priority": "medium",
            "title": "检查高暗物质率 DRG 病组",
            "description": f"发现 {len(high_rate_drgs)} 个 DRG 病组暗物质率偏高。"
                            f"这些病组可能是编码复杂或审核规则不明确的领域。"
                            f"建议组织相关科室学习 DRG 编码规范。",
            "expected_recovery": sum(d.get("dark_matter_amount", 0) for d in high_rate_drgs[:5]) * 0.2,
            "affected_entities": [f"{d.get('entity_id', '')} {d.get('entity_name', '')[:15]}" for d in high_rate_drgs[:5]],
        })

    # 4. 整体建议
    if overall_rate > 0.15:
        recommendations.append({
            "priority": "medium",
            "title": "建立医保结算审核机制",
            "description": f"全院暗物质率 {overall_rate*100:.1f}%，处于较高水平。"
                          f"建议建立结算前预审机制，在提交医保结算前进行自动检查，"
                          f"减少因编码错误、低算等原因造成的收益损失。",
            "expected_recovery": total_dm * 0.15,
            "affected_entities": ["全院"],
        })

    # 5. 月度趋势建议（如果有恶化趋势）
    monthly = results.get("monthly", [])
    trend_rec = None
    if len(monthly) >= 3:
        recent_avg = sum(m.get("dark_matter_rate", 0) for m in monthly[-3:]) / 3
        older_avg = sum(m.get("dark_matter_rate", 0) for m in monthly[:-3]) / max(len(monthly) - 3, 1) if len(monthly) > 3 else 0
        if recent_avg > older_avg * 1.1:
            trend_rec = {
                "priority": "low",
                "title": "关注暗物质率上升趋势",
                "description": f"最近3个月暗物质率呈上升趋势（从 {older_avg*100:.1f}% 升至 {recent_avg*100:.1f}%）。"
                              f"建议分析原因，是否有新政策、编码规则变化或审核标准调整。",
                "expected_recovery": None,
                "affected_entities": ["全院"],
            }
            recommendations.append(trend_rec)

    # 如果没有低优先级建议，添加一个通用的低优先级建议
    has_low = any(r.get("priority") == "low" for r in recommendations)
    if not has_low and total_dm > 0:
        recommendations.append({
            "priority": "low",
            "title": "持续监控医保结算数据",
            "description": f"全院暗物质率 {overall_rate*100:.1f}%，虽然处于可控范围，"
                          f"但建议建立常态化的医保结算监控机制，"
                          f"定期分析结算数据，及时发现异常情况。",
            "expected_recovery": total_dm * 0.05,
            "affected_entities": ["全院"],
        })

    # 按优先级排序
    priority_order = {"high": 0, "medium": 1, "low": 2}
    recommendations.sort(key=lambda x: priority_order.get(x.get("priority", "low"), 3))

    return recommendations


def generate_dept_recommendations(results: Dict, dept_name: str) -> List[Dict]:
    """生成指定科室的整改建议"""
    departments = results.get("departments", [])
    overall = results.get("overall", {})
    overall_rate = overall.get("dark_matter_rate", 0)

    # 查找指定科室
    dept = None
    for d in departments:
        if d.get("entity_name", "") == dept_name or d.get("entity_id", "") == dept_name:
            dept = d
            break

    if not dept:
        return [{
            "priority": "low",
            "title": f"未找到科室: {dept_name}",
            "description": "在分析结果中未找到该科室的数据。",
            "expected_recovery": 0,
            "affected_entities": [dept_name],
        }]

    recommendations = []
    dept_rate = dept.get("dark_matter_rate", 0)
    dept_amount = dept.get("dark_matter_amount", 0)
    dept_id = dept.get("entity_id", "")

    # 1. 高暗物质率整改建议
    if dept_rate > overall_rate * 1.5:
        recommendations.append({
            "priority": "high",
            "title": "暗物质率显著偏高",
            "description": f"{dept_name} 科室暗物质率 {dept_rate*100:.1f}%，"
                          f"高于全院平均（{overall_rate*100:.1f}%）的1.5倍。"
                          f"主要问题可能是编码错误、低算或过度医疗。",
            "possible_causes": [
                "主要诊断编码与实际诊疗不符",
                "DRG分组时信息填写不完整导致低算",
                "存在过度检查或过度治疗行为",
            ],
            "remediation_steps": [
                {"step": "1. 组织科室人员进行DRG编码规范培训", "priority": "high"},
                {"step": "2. 抽查近3个月病历，重点检查编码准确性", "priority": "high"},
                {"step": "3. 建立结算前预审机制", "priority": "medium"},
            ],
            "expected_recovery": dept_amount * 0.35,
            "affected_entities": [dept_name],
        })

    # 2. 高暗物质金额整改建议
    if dept.get("rank", 0) <= 5:
        recommendations.append({
            "priority": "high",
            "title": "暗物质金额排名靠前",
            "description": f"{dept_name} 科室暗物质金额 {format_currency(dept_amount)}，"
                          f"排名第 {dept.get('rank', '?')} 位，"
                          f"对全院暗物质贡献显著。",
            "possible_causes": [
                "该科室收治患者类型DRG费率偏低",
                "耗材使用超出DRG支付标准",
                "部分项目未及时上传导致漏算",
            ],
            "remediation_steps": [
                {"step": "1. 分析该科室主要病种DRG费率与实际成本差异", "priority": "high"},
                {"step": "2. 优化耗材采购和使用策略", "priority": "medium"},
                {"step": "3. 确保所有诊疗项目及时准确上传", "priority": "high"},
            ],
            "expected_recovery": dept_amount * 0.25,
            "affected_entities": [dept_name],
        })

    # 3. 科室专项整改建议
    recommendations.append({
        "priority": "medium",
        "title": "建立科室层面的审核机制",
        "description": f"{dept_name} 共 {dept.get('patient_count', 0)} 人次患者，"
                      f"涉及 {format_currency(dept.get('theoretical_income', 0))} 理论收入。"
                      f"建议建立科室自审流程，减少因人为因素导致的收益损失。",
        "possible_causes": [
            "缺乏科室层面的结算审核",
            "医护人员对医保政策理解不深",
        ],
        "remediation_steps": [
            {"step": "1. 指定专兼职医保联络员", "priority": "medium"},
            {"step": "2. 每月反馈科室医保结算数据", "priority": "medium"},
            {"step": "3. 建立问题病例讨论机制", "priority": "low"},
        ],
        "expected_recovery": dept_amount * 0.15,
        "affected_entities": [dept_name],
    })

    # 按优先级排序
    priority_order = {"high": 0, "medium": 1, "low": 2}
    recommendations.sort(key=lambda x: priority_order.get(x.get("priority", "low"), 3))

    return recommendations


def generate_drg_recommendations(results: Dict, drg_code: str) -> List[Dict]:
    """生成指定DRG病组的整改建议"""
    drgs = results.get("drgs", [])
    overall = results.get("overall", {})
    overall_rate = overall.get("dark_matter_rate", 0)

    # 查找指定DRG
    drg = None
    for d in drgs:
        if d.get("entity_id", "") == drg_code or d.get("entity_name", "") == drg_code:
            drg = d
            break

    if not drg:
        return [{
            "priority": "low",
            "title": f"未找到DRG病组: {drg_code}",
            "description": "在分析结果中未找到该DRG病组的数据。",
            "expected_recovery": 0,
            "affected_entities": [drg_code],
        }]

    recommendations = []
    drg_rate = drg.get("dark_matter_rate", 0)
    drg_amount = drg.get("dark_matter_amount", 0)
    drg_name = drg.get("entity_name", "")
    drg_id = drg.get("entity_id", "")

    # 1. 高暗物质率DRG整改建议
    if drg_rate > overall_rate * 1.5:
        recommendations.append({
            "priority": "high",
            "title": "DRG暗物质率偏高",
            "description": f"DRG {drg_id}（{drg_name[:20]}）暗物质率 {drg_rate*100:.1f}%，"
                          f"高于全院平均的1.5倍。"
                          f"该病组 {drg.get('patient_count', 0)} 人次，"
                          f"暗物质金额 {format_currency(drg_amount)}。",
            "possible_causes": [
                "该DRG编码规则复杂，容易出错",
                "该病组涉及高值耗材或药品",
                "审核规则对该病组较为严格",
            ],
            "remediation_steps": [
                {"step": "1. 组织学习该DRG的编码规则和审核要点", "priority": "high"},
                {"step": "2. 抽查该DRG病历检查编码准确性", "priority": "high"},
                {"step": "3. 与医保部门沟通确认审核标准", "priority": "medium"},
            ],
            "expected_recovery": drg_amount * 0.4,
            "affected_entities": [f"{drg_id} {drg_name[:15]}"],
        })

    # 2. 高金额DRG整改建议
    if drg.get("rank", 0) <= 10:
        recommendations.append({
            "priority": "high",
            "title": "该DRG病组对总体影响大",
            "description": f"DRG {drg_id} 暗物质金额 {format_currency(drg_amount)}，"
                          f"排名第 {drg.get('rank', '?')} 位。"
                          f"优化该病组结算可显著降低全院暗物质。",
            "possible_causes": [
                "该病组患者数量多，累积效应大",
                "该病组平均每例暗物质较高",
            ],
            "remediation_steps": [
                {"step": "1. 建立该DRG病组的专项分析机制", "priority": "high"},
                {"step": "2. 梳理该病组常见扣款原因", "priority": "high"},
                {"step": "3. 制定该病组的编码规范和审核清单", "priority": "medium"},
            ],
            "expected_recovery": drg_amount * 0.3,
            "affected_entities": [f"{drg_id} {drg_name[:15]}"],
        })

    # 3. DRG编码规范建议
    recommendations.append({
        "priority": "medium",
        "title": "加强DRG编码管理",
        "description": f"DRG {drg_id} 涉及 {drg.get('patient_count', 0)} 人次，"
                      f"理论收入 {format_currency(drg.get('theoretical_income', 0))}，"
                      f"实际收入 {format_currency(drg.get('actual_income', 0))}。"
                      f"建议针对该病组制定专项编码规范。",
        "possible_causes": [
            "临床医生对DRG分组规则理解不足",
            "病案首页填写不规范",
        ],
        "remediation_steps": [
            {"step": "1. 整理该DRG的正确编码示例", "priority": "medium"},
            {"step": "2. 对相关科室进行专项培训", "priority": "medium"},
            {"step": "3. 在电子病历系统中增加编码提示", "priority": "low"},
        ],
        "expected_recovery": drg_amount * 0.2,
        "affected_entities": [f"{drg_id} {drg_name[:15]}"],
    })

    # 按优先级排序
    priority_order = {"high": 0, "medium": 1, "low": 2}
    recommendations.sort(key=lambda x: priority_order.get(x.get("priority", "low"), 3))

    return recommendations
