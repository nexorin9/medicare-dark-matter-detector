#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Report Generator
终端文本报告生成器
"""
from typing import Dict, List, Any, Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

console = Console()


def format_currency(amount: float) -> str:
    """格式化货币金额"""
    if abs(amount) >= 10000:
        return f"¥{amount / 10000:.2f}万"
    return f"¥{amount:,.2f}"


def format_rate(rate: float) -> str:
    """格式化百分比"""
    return f"{rate * 100:.1f}%"


def generate_executive_summary(results: Dict, top_n: int = 3) -> None:
    """生成高管摘要"""
    overall = results.get("overall", {})

    dark_matter = overall.get("total_dark_matter", 0)
    dark_matter_rate = overall.get("dark_matter_rate", 0)
    theoretical = overall.get("total_theoretical_income", 0)
    actual = overall.get("total_actual_income", 0)
    deduction = overall.get("total_deduction", 0)
    patients = overall.get("total_patients", 0)
    records = overall.get("total_records", 0)
    num_depts = overall.get("num_departments", 0)
    num_drgs = overall.get("num_drgs", 0)

    departments = results.get("departments", [])
    drgs = results.get("drgs", [])

    # Top N 问题科室
    top_depts = departments[:top_n] if departments else []
    dept_lines = []
    for i, dept in enumerate(top_depts, 1):
        dept_lines.append(f"  {i}. {dept.get('entity_name', '-')}: {format_rate(dept.get('dark_matter_rate', 0))} ({format_currency(dept.get('dark_matter_amount', 0))})")

    # Top N 问题DRG
    top_drgs = drgs[:top_n] if drgs else []
    drg_lines = []
    for i, drg in enumerate(top_drgs, 1):
        drg_lines.append(f"  {i}. {drg.get('entity_id', '-')} {drg.get('entity_name', '-')[:15]}: {format_rate(drg.get('dark_matter_rate', 0))}")

    # 高管摘要面板
    summary_text = f"""
[bold]总结算人次:[/bold] {records:,}
[bold]总患者人次:[/bold] {patients:,}
[bold]理论总收入:[/bold] {format_currency(theoretical)}
[bold]实际总收入:[/bold] {format_currency(actual)}
[bold]总扣款金额:[/bold] {format_currency(deduction)}
[bold]暗物质总额:[/bold] {format_currency(dark_matter)}（暗物质率: {format_rate(dark_matter_rate)}）

[bold]覆盖科室:[/bold] {num_depts}个
[bold]覆盖DRG病组:[/bold] {num_drgs}个

[bold yellow]Top {top_n} 问题科室:[/bold yellow]
{"".join(dept_lines) if dept_lines else "  无数据"}

[bold yellow]Top {top_n} 问题DRG病组:[/bold yellow]
{"".join(drg_lines) if drg_lines else "  无数据"}
"""
    console.print(Panel(summary_text.strip(), title="[bold red]医保暗物质探测报告 - 高管摘要[/bold red]", border_style="red"))


def generate_department_report(results: Dict, top_n: int = 10) -> None:
    """生成科室排名报告"""
    departments = results.get("departments", [])

    if not departments:
        console.print("[yellow]无科室数据[/yellow]")
        return

    table = Table(title="[bold]科室暗物质排名（Top 10）[/bold]")
    table.add_column("排名", justify="right", style="cyan")
    table.add_column("科室", style="green")
    table.add_column("暗物质金额", justify="right", style="red")
    table.add_column("暗物质率", justify="right", style="yellow")
    table.add_column("理论收入", justify="right")
    table.add_column("实际收入", justify="right")
    table.add_column("患者人次", justify="right")

    for dept in departments[:top_n]:
        table.add_row(
            str(dept.get("rank", "-")),
            dept.get("entity_name", "-"),
            format_currency(dept.get("dark_matter_amount", 0)),
            format_rate(dept.get("dark_matter_rate", 0)),
            format_currency(dept.get("theoretical_income", 0)),
            format_currency(dept.get("actual_income", 0)),
            str(dept.get("patient_count", 0)),
        )

    console.print(table)


def generate_drg_report(results: Dict, top_n: int = 10) -> None:
    """生成DRG病组报告"""
    drgs = results.get("drgs", [])

    if not drgs:
        console.print("[yellow]无DRG数据[/yellow]")
        return

    table = Table(title="[bold]DRG病组暗物质排名（Top 10）[/bold]")
    table.add_column("排名", justify="right", style="cyan")
    table.add_column("DRG", style="blue")
    table.add_column("病组名称", style="green")
    table.add_column("暗物质金额", justify="right", style="red")
    table.add_column("暗物质率", justify="right", style="yellow")
    table.add_column("理论收入", justify="right")
    table.add_column("患者人次", justify="right")

    for drg in drgs[:top_n]:
        table.add_row(
            str(drg.get("rank", "-")),
            drg.get("entity_id", "-"),
            drg.get("entity_name", "-")[:20],
            format_currency(drg.get("dark_matter_amount", 0)),
            format_rate(drg.get("dark_matter_rate", 0)),
            format_currency(drg.get("theoretical_income", 0)),
            str(drg.get("patient_count", 0)),
        )

    console.print(table)


def generate_monthly_trend(results: Dict) -> None:
    """生成月度趋势报告"""
    monthly = results.get("monthly", [])

    if not monthly:
        console.print("[yellow]无月度数据[/yellow]")
        return

    table = Table(title="[bold]月度暗物质趋势[/bold]")
    table.add_column("月份", style="cyan")
    table.add_column("理论收入", justify="right")
    table.add_column("实际收入", justify="right")
    table.add_column("暗物质金额", justify="right", style="red")
    table.add_column("暗物质率", justify="right", style="yellow")
    table.add_column("患者人次", justify="right")

    for month in monthly:
        table.add_row(
            month.get("month", "-"),
            format_currency(month.get("theoretical_income", 0)),
            format_currency(month.get("actual_income", 0)),
            format_currency(month.get("dark_matter_amount", 0)),
            format_rate(month.get("dark_matter_rate", 0)),
            str(month.get("patient_count", 0)),
        )

    console.print(table)


def generate_deduction_report(results: Dict, top_n: int = 5) -> None:
    """生成扣款原因分析报告（文字版柱状图）"""
    deduction_reasons = results.get("deduction_reasons", [])

    if not deduction_reasons:
        console.print("[yellow]无扣款原因数据[/yellow]")
        return

    console.print(Panel(f"[bold]扣款原因分析（Top {top_n}）[/bold]", title="[bold]扣款原因分布[/bold]", border_style="magenta"))

    # 原因分布表格
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("排名", justify="right", style="cyan")
    table.add_column("扣款原因", style="green")
    table.add_column("扣款金额", justify="right", style="red")
    table.add_column("占比", justify="right", style="yellow")
    table.add_column("影响科室数", justify="right")

    for i, reason in enumerate(deduction_reasons[:top_n], 1):
        reason_type = reason.get("reason_type", "-")
        amount = reason.get("total_amount", 0)
        percentage = reason.get("percentage", 0)
        entities = reason.get("affected_entities", [])

        # 文字版柱状图
        bar_length = int(percentage * 30)
        bar = "█" * bar_length + "░" * (30 - bar_length)

        table.add_row(
            str(i),
            f"{reason_type} {bar}",
            format_currency(amount),
            format_rate(percentage),
            str(len(entities)) if entities else "-",
        )

    console.print(table)

    # 异常原因提示
    anomalous = results.get("anomalous_reasons", [])
    if anomalous:
        console.print("\n[bold red]异常扣款原因（占比显著偏高）:[/bold red]")
        for reason in anomalous[:3]:
            console.print(f"  • {reason.get('reason_type', '-')}: 占比 {format_rate(reason.get('percentage', 0))}，高于平均 {format_rate(reason.get('avg_percentage', 0))}")


def generate_recommendations(results: Dict, top_n: int = 5) -> None:
    """生成整改建议报告"""
    departments = results.get("departments", [])
    drgs = results.get("drgs", [])
    overall = results.get("overall", {})

    overall_rate = overall.get("dark_matter_rate", 0)

    console.print(Panel("[bold yellow]整改建议[/bold yellow]", title="[bold]整改建议[/bold]", border_style="yellow"))

    if departments:
        console.print("\n[bold red]重点关注科室（暗物质率高于整体）:[/bold red]")
        count = 0
        for dept in departments:
            if count >= top_n:
                break
            if dept.get("dark_matter_rate", 0) > overall_rate:
                console.print(f"  • {dept.get('entity_name', '-')}: 暗物质率 {format_rate(dept.get('dark_matter_rate', 0))}, 金额 {format_currency(dept.get('dark_matter_amount', 0))}")
                count += 1

    if drgs:
        console.print("\n[bold red]重点关注DRG病组（暗物质率高于整体）:[/bold red]")
        count = 0
        for drg in drgs:
            if count >= top_n:
                break
            if drg.get("dark_matter_rate", 0) > overall_rate:
                console.print(f"  • {drg.get('entity_id', '-')} {drg.get('entity_name', '-')[:20]}: 暗物质率 {format_rate(drg.get('dark_matter_rate', 0))}")
                count += 1


def generate_full_report(results: Dict) -> None:
    """生成完整报告"""
    console.print("\n")
    generate_executive_summary(results)
    console.print("\n")
    generate_department_report(results, top_n=10)
    console.print("\n")
    generate_drg_report(results, top_n=10)
    console.print("\n")
    generate_monthly_trend(results)
    console.print("\n")

