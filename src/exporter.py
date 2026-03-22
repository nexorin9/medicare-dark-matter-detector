#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Data Exporter
数据导出模块
"""
import json
from pathlib import Path
from typing import Dict

import pandas as pd


def format_currency(amount: float) -> str:
    """格式化货币"""
    return f"¥{amount:,.2f}"


def format_rate(rate: float) -> str:
    """格式化百分比"""
    return f"{rate * 100:.2f}%"


def export_to_excel(
    results: Dict,
    output_path: str,
    deductions: list = None,
    recommendations: list = None,
) -> None:
    """导出分析结果到 Excel 文件（多 sheet）

    Args:
        results: 分析结果字典，包含 overall, departments, drgs, monthly
        output_path: 输出文件路径
        deductions: 扣款原因列表（可选），每项包含 reason_type, total_amount, percentage, record_count
        recommendations: 整改建议列表（可选），每项包含 priority, title, description, expected_recovery
    """
    overall = results.get("overall", {})
    departments = results.get("departments", [])
    drgs = results.get("drgs", [])
    monthly = results.get("monthly", [])

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        # Sheet 1: 摘要
        summary_data = [
            ["指标", "数值"],
            ["总结算人次", overall.get("total_records", 0)],
            ["总患者人次", overall.get("total_patients", 0)],
            ["理论总收入", overall.get("total_theoretical_income", 0)],
            ["实际总收入", overall.get("total_actual_income", 0)],
            ["暗物质总额", overall.get("total_dark_matter", 0)],
            ["暗物质率", f"{overall.get('dark_matter_rate', 0)*100:.2f}%"],
            ["总扣款金额", overall.get("total_deduction", 0)],
            ["覆盖科室数", overall.get("num_departments", 0)],
            ["覆盖DRG数", overall.get("num_drgs", 0)],
        ]
        pd.DataFrame(summary_data[1:], columns=summary_data[0]).to_excel(writer, sheet_name="摘要", index=False)

        # Sheet 2: 科室明细
        if departments:
            dept_df = pd.DataFrame(departments)
            dept_df["暗物质率"] = dept_df["dark_matter_rate"].apply(lambda x: f"{x*100:.2f}%")
            dept_df["理论收入"] = dept_df["theoretical_income"].apply(lambda x: f"¥{x:,.2f}")
            dept_df["实际收入"] = dept_df["actual_income"].apply(lambda x: f"¥{x:,.2f}")
            dept_df["暗物质金额"] = dept_df["dark_matter_amount"].apply(lambda x: f"¥{x:,.2f}")
            dept_df = dept_df[["rank", "entity_name", "theoretical_income", "actual_income", "dark_matter_amount", "dark_matter_rate", "patient_count"]]
            dept_df.columns = ["排名", "科室", "理论收入", "实际收入", "暗物质金额", "暗物质率", "患者人次"]
            dept_df.to_excel(writer, sheet_name="科室明细", index=False)

        # Sheet 3: DRG明细
        if drgs:
            drg_df = pd.DataFrame(drgs)
            drg_df["暗物质率"] = drg_df["dark_matter_rate"].apply(lambda x: f"{x*100:.2f}%")
            drg_df["理论收入"] = drg_df["theoretical_income"].apply(lambda x: f"¥{x:,.2f}")
            drg_df["实际收入"] = drg_df["actual_income"].apply(lambda x: f"¥{x:,.2f}")
            drg_df["暗物质金额"] = drg_df["dark_matter_amount"].apply(lambda x: f"¥{x:,.2f}")
            drg_df = drg_df[["rank", "entity_id", "entity_name", "theoretical_income", "actual_income", "dark_matter_amount", "dark_matter_rate", "patient_count"]]
            drg_df.columns = ["排名", "DRG代码", "病组名称", "理论收入", "实际收入", "暗物质金额", "暗物质率", "患者人次"]
            drg_df.to_excel(writer, sheet_name="DRG明细", index=False)

        # Sheet 4: 月度趋势
        if monthly:
            monthly_df = pd.DataFrame(monthly)
            monthly_df["暗物质率"] = monthly_df["dark_matter_rate"].apply(lambda x: f"{x*100:.2f}%")
            monthly_df["理论收入"] = monthly_df["theoretical_income"].apply(lambda x: f"¥{x:,.2f}")
            monthly_df["实际收入"] = monthly_df["actual_income"].apply(lambda x: f"¥{x:,.2f}")
            monthly_df["暗物质金额"] = monthly_df["dark_matter_amount"].apply(lambda x: f"¥{x:,.2f}")
            monthly_df = monthly_df[["month", "theoretical_income", "actual_income", "dark_matter_amount", "dark_matter_rate", "patient_count"]]
            monthly_df.columns = ["月份", "理论收入", "实际收入", "暗物质金额", "暗物质率", "患者人次"]
            monthly_df.to_excel(writer, sheet_name="月度趋势", index=False)

        # Sheet 5: 扣款原因
        if deductions:
            deduction_data = []
            for d in deductions:
                if hasattr(d, "reason_type"):
                    # DeductionReason dataclass
                    deduction_data.append({
                        "原因类型": d.reason_type,
                        "扣款金额": f"¥{d.total_amount:,.2f}",
                        "占比": f"{d.percentage*100:.2f}%",
                        "记录数": d.record_count,
                        "涉及科室数": len(d.affected_entities) if d.affected_entities else 0,
                    })
                else:
                    # dict format
                    deduction_data.append({
                        "原因类型": d.get("reason_type", ""),
                        "扣款金额": f"¥{d.get('total_amount', 0):,.2f}",
                        "占比": f"{d.get('percentage', 0)*100:.2f}%",
                        "记录数": d.get("record_count", 0),
                        "涉及科室数": len(d.get("affected_entities", [])) if d.get("affected_entities") else 0,
                    })
            pd.DataFrame(deduction_data).to_excel(writer, sheet_name="扣款原因", index=False)

        # Sheet 6: 整改建议
        if recommendations:
            rec_data = []
            for r in recommendations:
                expected = r.get("expected_recovery")
                if expected is not None:
                    expected_str = f"¥{expected:,.2f}"
                else:
                    expected_str = "-"
                priority = r.get("priority", "low")
                priority_zh = {"high": "高", "medium": "中", "low": "低"}.get(priority, "低")
                rec_data.append({
                    "优先级": priority_zh,
                    "建议标题": r.get("title", ""),
                    "建议描述": r.get("description", ""),
                    "预期可挽回金额": expected_str,
                })
            pd.DataFrame(rec_data).to_excel(writer, sheet_name="整改建议", index=False)


def export_to_json(results: Dict, output_path: str) -> None:
    """导出分析结果到 JSON 文件"""
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


def export_to_csv(results: Dict, output_dir: str) -> None:
    """导出分析结果到 CSV 文件（多个文件）"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    departments = results.get("departments", [])
    drgs = results.get("drgs", [])
    monthly = results.get("monthly", [])

    if departments:
        dept_df = pd.DataFrame(departments)
        dept_df.to_csv(output_path / "departments.csv", index=False, encoding="utf-8-sig")

    if drgs:
        drg_df = pd.DataFrame(drgs)
        drg_df.to_csv(output_path / "drgs.csv", index=False, encoding="utf-8-sig")

    if monthly:
        monthly_df = pd.DataFrame(monthly)
        monthly_df.to_csv(output_path / "monthly.csv", index=False, encoding="utf-8-sig")
