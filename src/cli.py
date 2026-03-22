#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - CLI
命令行接口
"""
import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.data_loader import SettlementDataLoader
from src.dark_matter_engine import DarkMatterEngine
from src.dept_analyzer import DepartmentAnalyzer
from src.drg_analyzer import DRGAnalyzer
from src.deduction_analyzer import DeductionAnalyzer
from src.report_generator import (
    generate_full_report,
    generate_executive_summary,
    generate_department_report,
    generate_drg_report,
    generate_monthly_trend,
    generate_recommendations,
)
from src.visualizer import DarkMatterCharts
from src.html_report import generate_html_report
from src.markdown_report import generate_markdown_report
from src.exporter import export_to_excel, export_to_json
from src.recommendations import generate_overall_recommendations

console = Console()


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """Medicare Dark Matter Detector - 医保暗物质探测仪"""
    pass


@cli.command()
@click.argument("FILE", type=click.Path(exists=True))
@click.option("--format", "data_format", type=click.Choice(["csv", "excel", "json"]), default="csv", help="输入文件格式")
@click.option("--output-dir", type=click.Path(), default="output", help="输出目录")
@click.option("--report-type", type=click.Choice(["summary", "dept", "drg", "full"]), default="full", help="报告类型")
@click.option("--verbose", is_flag=True, help="显示详细日志")
def analyze(file, data_format, output_dir, report_type, verbose):
    """分析医保结算数据"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        # 1. 加载数据
        task = progress.add_task("加载数据...", total=None)
        loader = SettlementDataLoader()

        try:
            if data_format == "csv":
                loader.load_csv(file)
            elif data_format == "excel":
                loader.load_excel(file)
            elif data_format == "json":
                loader.load_json(file)
        except Exception as e:
            console.print(f"[red]数据加载失败: {e}[/red]")
            sys.exit(1)

        if verbose:
            stats = loader.get_summary_stats()
            console.print(f"[green]数据加载成功: {stats['total_records']} 条记录[/green]")

        progress.update(task, description="加载数据...完成")

        # 2. 计算暗物质
        task = progress.add_task("计算暗物质...", total=None)
        engine = DarkMatterEngine(loader.get_data())
        results = engine.get_all_results()
        progress.update(task, description="计算暗物质...完成")

        # 3. 生成报告
        task = progress.add_task("生成报告...", total=None)

        if report_type in ["summary", "full"]:
            generate_executive_summary(results)
            if report_type == "full":
                console.print("\n")
                generate_department_report(results, top_n=10)
                console.print("\n")
                generate_drg_report(results, top_n=10)
                console.print("\n")
                generate_monthly_trend(results)
        elif report_type == "dept":
            generate_department_report(results, top_n=15)
        elif report_type == "drg":
            generate_drg_report(results, top_n=15)

        # 4. 保存结果
        results_file = output_path / "results.json"
        with open(results_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        progress.update(task, description="生成报告...完成")

        console.print(f"\n[green]分析结果已保存到: {results_file}[/green]")


@cli.command()
@click.argument("DIR", type=click.Path(exists=True))
@click.option("--pattern", default="*.csv", help="文件匹配模式")
@click.option("--output-dir", type=click.Path(), default="output", help="输出目录")
def batch(dir, pattern, output_dir):
    """批量分析目录下所有文件"""
    from glob import glob

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    files = list(Path(dir).glob(pattern))
    if not files:
        console.print(f"[yellow]在 {dir} 中未找到匹配 {pattern} 的文件[/yellow]")
        return

    console.print(f"[cyan]找到 {len(files)} 个文件，开始批量分析...[/cyan]\n")

    for i, file in enumerate(files, 1):
        console.print(f"[bold cyan]--- [{i}/{len(files)}] {file.name} ---[/bold cyan]")
        try:
            # 使用 analyze 命令的逻辑
            loader = SettlementDataLoader()
            loader.load_csv(str(file))

            engine = DarkMatterEngine(loader.get_data())
            results = engine.get_all_results()

            generate_executive_summary(results)

            # 保存到文件
            result_file = output_path / f"{file.stem}_results.json"
            with open(result_file, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            console.print(f"[green]结果已保存: {result_file}[/green]\n")

        except Exception as e:
            console.print(f"[red]分析失败: {e}[/red]\n")


@cli.command()
@click.argument("RESULTS_FILE", type=click.Path(exists=True))
@click.option("--type", "report_format", type=click.Choice(["console", "html", "markdown", "excel"]), default="console", help="报告格式")
@click.option("--output", type=click.Path(), default=None, help="输出文件路径")
@click.option("--dept", type=str, default=None, help="指定科室（仅 HTML/Markdown）")
def report(results_file, report_format, output, dept):
    """基于已有结果文件生成报告"""
    with open(results_file, "r", encoding="utf-8") as f:
        results = json.load(f)

    if report_format == "console":
        generate_full_report(results)
        generate_recommendations(results)

    elif report_format == "html":
        output_path = output or "dark_matter_report.html"
        generate_html_report(results, output_path)
        console.print(f"[green]HTML 报告已生成: {output_path}[/green]")

    elif report_format == "markdown":
        output_path = output or "dark_matter_report.md"
        generate_markdown_report(results, output_path)
        console.print(f"[green]Markdown 报告已生成: {output_path}[/green]")

    elif report_format == "excel":
        output_path = output or "dark_matter_report.xlsx"
        # 计算扣款原因分布和整改建议
        loader = SettlementDataLoader()
        csv_paths = [
            str(Path(results_file).with_suffix(".csv")),
            str(Path(results_file).with_name("sample_settlements.csv")),
            "data/sample_settlements.csv",
        ]
        for csv_path in csv_paths:
            if Path(csv_path).exists():
                try:
                    loader.load_csv(csv_path)
                    break
                except Exception:
                    pass
        else:
            loader = None

        deductions = None
        recommendations_data = generate_overall_recommendations(results)

        if loader is not None:
            ded_analyzer = DeductionAnalyzer(loader.get_data())
            deductions = ded_analyzer.get_reason_distribution()

        export_to_excel(results, output_path, deductions=deductions, recommendations=recommendations_data)
        console.print(f"[green]Excel 报告已生成: {output_path}[/green]")


@cli.command()
@click.argument("DATA_FILE", type=click.Path(exists=True))
@click.option("--output", type=click.Path(), default="dark_matter_charts", help="图表输出目录")
@click.option("--format", "img_format", type=click.Choice(["png", "svg", "pdf"]), default="png", help="图片格式")
def chart(data_file: str, output: str, img_format: str):
    """生成可视化图表"""
    output_dir = Path(output)
    output_dir.mkdir(parents=True, exist_ok=True)

    loader = SettlementDataLoader()
    loader.load_csv(data_file)

    engine = DarkMatterEngine(loader.get_data())
    results = engine.get_all_results()

    charts = DarkMatterCharts(results, df=loader.get_data())

    console.print("[cyan]生成图表中...[/cyan]")

    charts.plot_dark_matter_overview(output_dir / f"overview.{img_format}")
    console.print(f"[green]概览图已保存: {output_dir / f'overview.{img_format}'}[/green]")

    charts.plot_department_comparison(output_dir / f"department.{img_format}")
    console.print(f"[green]科室对比图已保存: {output_dir / f'department.{img_format}'}[/green]")

    charts.plot_monthly_trend(output_dir / f"monthly.{img_format}")
    console.print(f"[green]月度趋势图已保存: {output_dir / f'monthly.{img_format}'}[/green]")

    charts.plot_drg_distribution(output_dir / f"drg.{img_format}")
    console.print(f"[green]DRG分布图已保存: {output_dir / f'drg.{img_format}'}[/green]")

    charts.plot_deduction_reasons(output_dir / f"deduction.{img_format}")
    console.print(f"[green]扣款原因图已保存: {output_dir / f'deduction.{img_format}'}[/green]")


@cli.command()
@click.argument("DATA_FILE", type=click.Path(exists=True))
def recommend(data_file: str):
    """生成整改建议"""
    loader = SettlementDataLoader()
    loader.load_csv(data_file)

    engine = DarkMatterEngine(loader.get_data())
    results = engine.get_all_results()

    recommendations = generate_overall_recommendations(results)

    console.print("\n[bold yellow]=== 整改建议 ===[/bold yellow]\n")
    for rec in recommendations:
        priority_label = {"high": "[red]高[/red]", "medium": "[yellow]中[/yellow]", "low": "[green]低[/green]"}.get(rec.get("priority", "low"), "")
        console.print(f"{priority_label} [bold]{rec['title']}[/bold]")
        console.print(f"  {rec['description']}")
        if rec.get("expected_recovery"):
            console.print(f"  [green]预期可挽回: ¥{rec['expected_recovery']:,.0f}[/green]")
        console.print()


if __name__ == "__main__":
    cli()
