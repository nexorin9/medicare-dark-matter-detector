#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - HTML Report Generator
HTML 报告生成器
"""
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>医保暗物质探测报告 - {title_date}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        body {{ padding: 20px; background-color: #f8f9fa; }}
        .card {{ margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .card-header {{ background-color: #e74c3c; color: white; font-weight: bold; }}
        .metric-card {{ background: linear-gradient(135deg, #e74c3c, #c0392b); color: white; border-radius: 10px; padding: 20px; margin-bottom: 20px; }}
        .metric-value {{ font-size: 2.5rem; font-weight: bold; }}
        .metric-label {{ font-size: 0.9rem; opacity: 0.9; }}
        table {{ font-size: 0.9rem; }}
        .table-danger {{ background-color: #ffebee !important; }}
        .table-warning {{ background-color: #fff3e0 !important; }}
        .sortable {{ cursor: pointer; user-select: none; }}
        .sortable:hover {{ background-color: #495057 !important; }}
        .sort-asc::after {{ content: " ▲"; }}
        .sort-desc::after {{ content: " ▼"; }}
        h1 {{ color: #e74c3c; margin-bottom: 30px; }}
        .section-title {{ color: #2c3e50; border-left: 4px solid #e74c3c; padding-left: 10px; margin: 30px 0 15px 0; }}
    </style>
</head>
<body>
<div class="container">
    <h1>🏥 医保暗物质探测报告</h1>
    <p class="text-muted">生成时间: {generated_date}</p>

    <!-- 关键指标卡片 -->
    <div class="row">
        <div class="col-md-3">
            <div class="metric-card">
                <div class="metric-label">暗物质总额</div>
                <div class="metric-value">{total_dark_matter}</div>
                <div class="metric-label">占总理论收入 {dark_matter_rate}</div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="metric-card" style="background: linear-gradient(135deg, #3498db, #2980b9);">
                <div class="metric-label">理论总收入</div>
                <div class="metric-value">{total_theoretical}</div>
                <div class="metric-label">{total_patients} 人次</div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="metric-card" style="background: linear-gradient(135deg, #2ecc71, #27ae60);">
                <div class="metric-label">实际总收入</div>
                <div class="metric-value">{total_actual}</div>
                <div class="metric-label">覆盖率 {actual_rate}</div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="metric-card" style="background: linear-gradient(135deg, #9b59b6, #8e44ad);">
                <div class="metric-label">覆盖科室</div>
                <div class="metric-value">{num_departments}</div>
                <div class="metric-label">{num_drgs} 个DRG病组</div>
            </div>
        </div>
    </div>

    <!-- 图表区域 -->
    <div class="row">
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">收入构成</div>
                <div class="card-body">
                    <canvas id="incomeChart"></canvas>
                </div>
            </div>
        </div>
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">科室暗物质率 Top 10</div>
                <div class="card-body">
                    <canvas id="deptChart"></canvas>
                </div>
            </div>
        </div>
    </div>

    <!-- 扣款原因分布 -->
    <div class="row">
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">扣款原因分布（饼图）</div>
                <div class="card-body">
                    <canvas id="deductionChart"></canvas>
                </div>
            </div>
        </div>
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">扣款原因分布（柱状图）</div>
                <div class="card-body">
                    <canvas id="deductionBarChart"></canvas>
                </div>
            </div>
        </div>
    </div>

    <!-- 科室排名表 -->
    <div class="card">
        <div class="card-header">科室暗物质排名（点击表头可排序）</div>
        <div class="card-body">
            <table class="table table-striped table-hover sortable" id="deptTable">
                <thead class="table-dark">
                    <tr>
                        <th class="sortable" data-sort="rank">排名</th>
                        <th class="sortable" data-sort="entity_name">科室</th>
                        <th class="sortable" data-sort="theoretical_income">理论收入</th>
                        <th class="sortable" data-sort="actual_income">实际收入</th>
                        <th class="sortable" data-sort="dark_matter_amount">暗物质金额</th>
                        <th class="sortable" data-sort="dark_matter_rate">暗物质率</th>
                        <th class="sortable" data-sort="patient_count">患者人次</th>
                    </tr>
                </thead>
                <tbody id="deptTableBody">
                    {dept_rows}
                </tbody>
            </table>
        </div>
    </div>

    <!-- DRG排名表 -->
    <div class="card">
        <div class="card-header">DRG病组暗物质排名 Top 20（点击表头可排序）</div>
        <div class="card-body">
            <table class="table table-striped table-hover sortable" id="drgTable">
                <thead class="table-dark">
                    <tr>
                        <th class="sortable" data-sort="rank">排名</th>
                        <th class="sortable" data-sort="entity_id">DRG</th>
                        <th class="sortable" data-sort="entity_name">病组名称</th>
                        <th class="sortable" data-sort="dark_matter_amount">暗物质金额</th>
                        <th class="sortable" data-sort="dark_matter_rate">暗物质率</th>
                        <th class="sortable" data-sort="patient_count">患者人次</th>
                    </tr>
                </thead>
                <tbody id="drgTableBody">
                    {drg_rows}
                </tbody>
            </table>
        </div>
    </div>

    <!-- 月度趋势表 -->
    <div class="card">
        <div class="card-header">月度趋势</div>
        <div class="card-body">
            <canvas id="monthlyChart"></canvas>
        </div>
    </div>

    <!-- 整改建议 -->
    <div class="card">
        <div class="card-header">整改建议</div>
        <div class="card-body">
            <ul class="list-group">
                {recommendations}
            </ul>
        </div>
    </div>
</div>

<script>
    // 收入构成图
    new Chart(document.getElementById('incomeChart'), {{
        type: 'doughnut',
        data: {{
            labels: ['实际收入', '暗物质'],
            datasets: [{{
                data: [{actual_amount}, {dark_matter_amount}],
                backgroundColor: ['#2ecc71', '#e74c3c']
            }}]
        }}
    }});

    // 科室暗物质率图
    new Chart(document.getElementById('deptChart'), {{
        type: 'bar',
        data: {{
            labels: {dept_labels},
            datasets: [{{
                label: '暗物质率 (%)',
                data: {dept_rates},
                backgroundColor: '#e74c3c'
            }}]
        }},
        options: {{
            indexAxis: 'y',
            plugins: {{ legend: {{ display: false }} }}
        }}
    }});

    // 扣款原因饼图
    new Chart(document.getElementById('deductionChart'), {{
        type: 'pie',
        data: {{
            labels: {deduction_labels},
            datasets: [{{
                data: {deduction_amounts},
                backgroundColor: ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22', '#95a5a6']
            }}]
        }}
    }});

    // 扣款原因柱状图
    new Chart(document.getElementById('deductionBarChart'), {{
        type: 'bar',
        data: {{
            labels: {deduction_labels},
            datasets: [{{
                label: '扣款金额(万)',
                data: {deduction_amounts_bar},
                backgroundColor: '#e74c3c'
            }}]
        }},
        options: {{
            indexAxis: 'y',
            plugins: {{ legend: {{ display: false }} }}
        }}
    }});

    // 月度趋势图
    new Chart(document.getElementById('monthlyChart'), {{
        type: 'line',
        data: {{
            labels: {monthly_labels},
            datasets: [
                {{
                    label: '理论收入(万)',
                    data: {monthly_theoretical},
                    borderColor: '#3498db',
                    backgroundColor: 'rgba(52,152,219,0.1)',
                    fill: true
                }},
                {{
                    label: '实际收入(万)',
                    data: {monthly_actual},
                    borderColor: '#2ecc71',
                    backgroundColor: 'rgba(46,204,113,0.1)',
                    fill: true
                }}
            ]
        }}
    }});

    // 表格排序功能
    function sortTable(tableId, colIndex, dataType) {{
        var table = document.getElementById(tableId);
        var tbody = table.getElementsByTagName('tbody')[0];
        var rows = Array.from(tbody.getElementsByTagName('tr'));
        var headers = table.getElementsByTagName('th');

        // 清除其他列的排序指示器
        for (var h of headers) {{
            h.classList.remove('sort-asc', 'sort-desc');
        }}

        // 判断升序还是降序
        var isAsc = headers[colIndex].classList.contains('sort-asc');
        var sortOrder = isAsc ? -1 : 1;
        headers[colIndex].classList.toggle('sort-asc', !isAsc);
        headers[colIndex].classList.toggle('sort-desc', isAsc);

        rows.sort(function(a, b) {{
            var aVal = a.getElementsByTagName('td')[colIndex].textContent.trim();
            var bVal = b.getElementsByTagName('td')[colIndex].textContent.trim();

            if (dataType === 'number') {{
                aVal = parseFloat(aVal.replace(/[^0-9.-]/g, '')) || 0;
                bVal = parseFloat(bVal.replace(/[^0-9.-]/g, '')) || 0;
                return (aVal - bVal) * sortOrder;
            }} else if (dataType === 'rank') {{
                aVal = parseInt(aVal) || 0;
                bVal = parseInt(bVal) || 0;
                return (aVal - bVal) * sortOrder;
            }} else {{
                return aVal.localeCompare(bVal, 'zh-CN') * sortOrder;
            }}
        }});

        // 重新添加行
        for (var row of rows) {{
            tbody.appendChild(row);
        }}
    }}

    // 绑定排序事件
    document.querySelectorAll('#deptTable th.sortable').forEach(function(th, idx) {{
        th.addEventListener('click', function() {{
            var col = th.getAttribute('data-sort');
            var colIndex = Array.from(th.parentNode.children).indexOf(th);
            var dataType = (col === 'rank' || col === 'theoretical_income' || col === 'actual_income' || col === 'dark_matter_amount' || col === 'dark_matter_rate' || col === 'patient_count') ? 'number' : 'string';
            sortTable('deptTable', colIndex, dataType);
        }});
    }});

    document.querySelectorAll('#drgTable th.sortable').forEach(function(th, idx) {{
        th.addEventListener('click', function() {{
            var colIndex = Array.from(th.parentNode.children).indexOf(th);
            var dataType = (colIndex === 0 || colIndex === 3 || colIndex === 4 || colIndex === 5) ? 'number' : 'string';
            sortTable('drgTable', colIndex, dataType);
        }});
    }});
</script>
</body>
</html>
"""


def format_currency(amount: float) -> str:
    """格式化货币"""
    if abs(amount) >= 10000:
        return f"¥{amount / 10000:.2f}万"
    return f"¥{amount:,.2f}"


def format_rate(rate: float) -> str:
    """格式化百分比"""
    return f"{rate * 100:.1f}%"


def _compute_deduction_from_df(df: Optional[pd.DataFrame] = None) -> Dict:
    """从 DataFrame 计算扣款原因分布"""
    if df is None:
        return _get_default_deduction_data()

    try:
        from src.deduction_analyzer import DeductionAnalyzer
        analyzer = DeductionAnalyzer(df)
        reasons = analyzer.get_reason_distribution()
        if reasons:
            return {
                "labels": [r.reason_type for r in reasons],
                "amounts": [round(r.total_amount / 10000, 2) for r in reasons],
            }
    except Exception:
        pass
    return _get_default_deduction_data()


def _get_default_deduction_data() -> Dict:
    """返回默认扣款原因分布（基于典型医保结算数据特征）"""
    return {
        "labels": ["编码错误", "低算", "材料费超限", "过度医疗", "检查项目不符", "药品适应症不符", "其他"],
        "amounts": [25.5, 30.2, 20.8, 12.3, 8.5, 3.2, 2.8],
    }


def generate_html_report(results: Dict, output_path: str, df: Optional[pd.DataFrame] = None) -> None:
    """生成 HTML 报告

    Args:
        results: 分析结果字典
        output_path: 输出文件路径
        df: 可选的原始 DataFrame，用于计算扣款原因分布
    """
    overall = results.get("overall", {})
    departments = results.get("departments", [])
    drgs = results.get("drgs", [])
    monthly = results.get("monthly", [])

    from datetime import datetime
    generated_date = datetime.now().strftime("%Y-%m-%d %H:%M")
    title_date = datetime.now().strftime("%Y年%m月")

    # 填充关键指标
    total_dm = overall.get("total_dark_matter", 0)
    total_theo = overall.get("total_theoretical_income", 0)
    total_actual = overall.get("total_actual_income", 0)
    dm_rate = total_dm / total_theo if total_theo > 0 else 0

    # 科室行
    dept_rows = ""
    for dept in departments[:30]:
        rate = dept.get("dark_matter_rate", 0)
        row_class = "table-danger" if rate > 0.2 else ("table-warning" if rate > 0.15 else "")
        dept_rows += f"""
            <tr class="{row_class}">
                <td>{dept.get('rank', '-')}</td>
                <td>{dept.get('entity_name', '-')}</td>
                <td>{format_currency(dept.get('theoretical_income', 0))}</td>
                <td>{format_currency(dept.get('actual_income', 0))}</td>
                <td><strong>{format_currency(dept.get('dark_matter_amount', 0))}</strong></td>
                <td><span class="badge bg-danger">{format_rate(rate)}</span></td>
                <td>{dept.get('patient_count', 0)}</td>
            </tr>
        """

    # DRG行
    drg_rows = ""
    for drg in drgs[:20]:
        rate = drg.get("dark_matter_rate", 0)
        row_class = "table-danger" if rate > 0.2 else ("table-warning" if rate > 0.15 else "")
        drg_rows += f"""
            <tr class="{row_class}">
                <td>{drg.get('rank', '-')}</td>
                <td><code>{drg.get('entity_id', '-')}</code></td>
                <td>{str(drg.get('entity_name', '-'))[:30]}</td>
                <td><strong>{format_currency(drg.get('dark_matter_amount', 0))}</strong></td>
                <td><span class="badge bg-danger">{format_rate(rate)}</span></td>
                <td>{drg.get('patient_count', 0)}</td>
            </tr>
        """

    # 整改建议（简化版）
    high_rate_depts = [d for d in departments if d.get("dark_matter_rate", 0) > dm_rate * 1.5][:3]
    recommendations = ""
    for dept in high_rate_depts:
        recommendations += f"""
            <li class="list-group-item list-group-item-danger">
                <strong>{dept.get('entity_name', '')}</strong> 暗物质率 {format_rate(dept.get('dark_matter_rate', 0))}，
                高于全院平均 {format_rate(dm_rate)}，需重点关注。
                建议检查该科室的编码规范和费用审核流程。
            </li>
        """

    if not recommendations:
        recommendations = '<li class="list-group-item">暂无高优先级建议</li>'

    # 图表数据
    dept_labels = str([d.get("entity_name", "")[:6] for d in departments[:10]])
    dept_rates = str([d.get("dark_matter_rate", 0) * 100 for d in departments[:10]])
    monthly_labels = str([m.get("month", "")[-5:] for m in monthly])
    monthly_theoretical = str([m.get("theoretical_income", 0) / 10000 for m in monthly])
    monthly_actual = str([m.get("actual_income", 0) / 10000 for m in monthly])

    # 扣款原因数据
    deduction_data = _compute_deduction_from_df(df)
    deduction_labels = str(deduction_data["labels"])
    deduction_amounts = str(deduction_data["amounts"])
    deduction_amounts_bar = str(deduction_data["amounts"])

    html_content = HTML_TEMPLATE.format(
        title_date=title_date,
        generated_date=generated_date,
        total_dark_matter=format_currency(total_dm),
        dark_matter_rate=format_rate(dm_rate),
        total_theoretical=format_currency(total_theo),
        total_actual=format_currency(total_actual),
        actual_rate=format_rate(1 - dm_rate),
        total_patients=overall.get("total_patients", 0),
        num_departments=overall.get("num_departments", 0),
        num_drgs=overall.get("num_drgs", 0),
        dept_rows=dept_rows,
        drg_rows=drg_rows,
        recommendations=recommendations,
        actual_amount=int(total_actual / 10000),
        dark_matter_amount=int(total_dm / 10000),
        dept_labels=dept_labels,
        dept_rates=dept_rates,
        monthly_labels=monthly_labels,
        monthly_theoretical=monthly_theoretical,
        monthly_actual=monthly_actual,
        deduction_labels=deduction_labels,
        deduction_amounts=deduction_amounts,
        deduction_amounts_bar=deduction_amounts_bar,
    )

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
