#!/usr/bin/env python3
"""
Integration tests for Medicare Dark Matter Detector
医保暗物质探测仪 - 端到端集成测试
"""
import json
import os
import tempfile
from pathlib import Path

import pytest
import pandas as pd

from src.data_loader import SettlementDataLoader
from src.dark_matter_engine import DarkMatterEngine
from src.dept_analyzer import DepartmentAnalyzer
from src.drg_analyzer import DRGAnalyzer
from src.deduction_analyzer import DeductionAnalyzer
from src.recommendations import generate_overall_recommendations
from src.exporter import export_to_json, export_to_csv
from src.markdown_report import generate_markdown_report
from src.html_report import generate_html_report


# Test data path
DATA_PATH = Path(__file__).parent.parent / "data" / "sample_settlements.csv"
PROJECT_ROOT = Path(__file__).parent.parent


def _result_to_dict(result):
    """将 DarkMatterResult dataclass 转换为 dict"""
    return {
        'entity_name': result.entity_name,
        'entity_id': result.entity_id,
        'theoretical_income': result.theoretical_income,
        'actual_income': result.actual_income,
        'dark_matter_amount': result.dark_matter_amount,
        'dark_matter_rate': result.dark_matter_rate,
        'patient_count': result.patient_count,
        'deduction_amount': result.deduction_amount,
        'rank': result.rank,
        'deduction_by_reason': result.deduction_by_reason,
        'monthly_distribution': result.monthly_distribution,
    }


def _overall_to_dict(overall):
    """将 OverallDarkMatter dataclass 转换为 dict"""
    return {
        'total_records': overall.total_records,
        'total_patients': overall.total_patients,
        'total_theoretical_income': overall.total_theoretical_income,
        'total_actual_income': overall.total_actual_income,
        'total_dark_matter': overall.total_dark_matter,
        'dark_matter_rate': overall.dark_matter_rate,
        'total_deduction': overall.total_deduction,
        'num_departments': overall.num_departments,
        'num_drgs': overall.num_drgs,
        'num_months': overall.num_months,
    }


class TestEndToEndFlow:
    """端到端分析流程测试"""

    @pytest.fixture(scope="class")
    def sample_df(self):
        """加载示例数据"""
        loader = SettlementDataLoader()
        df = loader.load_csv(str(DATA_PATH))
        return df

    @pytest.fixture(scope="class")
    def analysis_results(self, sample_df):
        """执行完整分析流程，返回结果字典"""
        # 1. 计算暗物质
        engine = DarkMatterEngine(sample_df)
        overall = engine.calculate_overall_dark_matter()
        dept_results = engine.get_department_dark_matter()
        drg_results = engine.get_drg_dark_matter()
        monthly = engine.get_dark_matter_by_month()

        # 2. 科室分析
        dept_analyzer = DepartmentAnalyzer(sample_df)
        dept_summary = dept_analyzer.get_dept_summary()

        # 3. DRG分析
        drg_analyzer = DRGAnalyzer(sample_df)
        drg_summary = drg_analyzer.get_drg_summary()

        # 4. 扣款原因分析
        deduction_analyzer = DeductionAnalyzer(sample_df)
        deduction_reasons = deduction_analyzer.get_reason_distribution()

        # 5. 整改建议
        results_for_recommend = {
            'overall': _overall_to_dict(overall),
            'department_results': [_result_to_dict(d) for d in dept_results],
            'drg_results': [_result_to_dict(d) for d in drg_results],
        }
        recommendations = generate_overall_recommendations(results_for_recommend)

        return {
            'overall': overall,
            'overall_dict': _overall_to_dict(overall),
            'dept_results': dept_results,
            'dept_results_dicts': [_result_to_dict(d) for d in dept_results],
            'drg_results': drg_results,
            'drg_results_dicts': [_result_to_dict(d) for d in drg_results],
            'monthly': monthly,
            'dept_summary': dept_summary,
            'drg_summary': drg_summary,
            'deduction_reasons': deduction_reasons,
            'recommendations': recommendations,
        }

    def test_data_loading(self, sample_df):
        """测试1: 数据加载成功"""
        assert sample_df is not None
        assert len(sample_df) > 0
        assert 'dept_name' in sample_df.columns
        assert 'drg_name' in sample_df.columns
        assert 'theoretical_income' in sample_df.columns
        assert 'actual_income' in sample_df.columns

    def test_data_has_dark_matter_phenomenon(self, sample_df):
        """测试2: 示例数据包含暗物质现象（理论收入 > 实际收入）"""
        total_theoretical = sample_df['theoretical_income'].sum()
        total_actual = sample_df['actual_income'].sum()
        assert total_theoretical > total_actual, "理论收入应大于实际收入（暗物质现象）"
        dark_matter = total_theoretical - total_actual
        dark_matter_rate = dark_matter / total_theoretical
        assert dark_matter_rate > 0.10, f"暗物质率应 > 10%，实际为 {dark_matter_rate:.1%}"

    def test_dark_matter_engine_overall(self, analysis_results):
        """测试3: 暗物质引擎计算总体暗物质"""
        overall = analysis_results['overall']
        assert overall.total_records > 0
        assert overall.total_patients > 0
        assert overall.total_theoretical_income > overall.total_actual_income
        assert overall.total_dark_matter > 0
        assert 0 < overall.dark_matter_rate < 1
        assert overall.num_departments >= 30
        assert overall.num_drgs >= 70

    def test_department_analysis(self, analysis_results):
        """测试4: 科室分析结果"""
        dept_results = analysis_results['dept_results']
        assert len(dept_results) >= 30
        # 检查排序（按暗物质金额降序）
        for i in range(len(dept_results) - 1):
            assert dept_results[i].dark_matter_amount >= dept_results[i + 1].dark_matter_amount

    def test_drg_analysis(self, analysis_results):
        """测试5: DRG病组分析结果"""
        drg_results = analysis_results['drg_results']
        assert len(drg_results) >= 70
        # 检查排序
        for i in range(len(drg_results) - 1):
            assert drg_results[i].dark_matter_amount >= drg_results[i + 1].dark_matter_amount

    def test_monthly_trend(self, analysis_results):
        """测试6: 月度趋势分析"""
        monthly = analysis_results['monthly']
        assert len(monthly) == 12
        for m in monthly:
            assert m["theoretical_income"] > m["actual_income"]

    def test_top_contributors_present(self, analysis_results):
        """测试7: Top贡献者存在于结果中"""
        dept_results = analysis_results['dept_results']
        drg_results = analysis_results['drg_results']

        # Top 3 科室应该包含 ICU, 心外科, 急诊科 等高暗物质科室
        top3_dept_names = [d.entity_name for d in dept_results[:3]]
        assert any('ICU' in name or '重症' in name for name in top3_dept_names), f"Top3科室应包含ICU/重症，实际: {top3_dept_names}"

        # Top 3 DRG
        assert len(drg_results) >= 3

    def test_deduction_reasons(self, analysis_results):
        """测试8: 扣款原因分析"""
        deduction_reasons = analysis_results['deduction_reasons']
        assert deduction_reasons is not None
        assert len(deduction_reasons) > 0

    def test_recommendations_generation(self, analysis_results):
        """测试9: 整改建议生成"""
        recommendations = analysis_results['recommendations']
        assert recommendations is not None
        assert len(recommendations) >= 2  # 至少2条建议

        # 验证建议结构
        for r in recommendations:
            assert 'priority' in r
            assert 'title' in r
            assert 'description' in r
            assert 'expected_recovery' in r
            assert 'affected_entities' in r

    def test_results_json_export(self, analysis_results):
        """测试10: JSON导出"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "results.json")

            results_dict = {
                'overall': analysis_results['overall_dict'],
                'departments': analysis_results['dept_results_dicts'],
                'drgs': analysis_results['drg_results_dicts'],
                'monthly': analysis_results['monthly'],
            }

            export_to_json(results_dict, output_path)

            # 验证文件存在且可读取
            assert os.path.exists(output_path)
            with open(output_path, encoding='utf-8') as f:
                loaded = json.load(f)
            assert 'overall' in loaded
            assert 'departments' in loaded
            assert 'drgs' in loaded

    def test_markdown_report_generation(self, analysis_results):
        """测试11: Markdown报告生成"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "report.md")

            results_dict = {
                'overall': analysis_results['overall_dict'],
                'departments': analysis_results['dept_results_dicts'],
                'drgs': analysis_results['drg_results_dicts'],
                'monthly': analysis_results['monthly'],
            }

            generate_markdown_report(results_dict, output_path)

            assert os.path.exists(output_path)
            with open(output_path, encoding='utf-8') as f:
                content = f.read()
            assert '医保暗物质探测报告' in content
            assert '高管摘要' in content
            assert len(content) > 1000

    def test_html_report_generation(self, analysis_results, sample_df):
        """测试12: HTML报告生成"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "report.html")

            results_dict = {
                'overall': analysis_results['overall_dict'],
                'departments': analysis_results['dept_results_dicts'],
                'drgs': analysis_results['drg_results_dicts'],
                'monthly': analysis_results['monthly'],
            }

            generate_html_report(results_dict, output_path, sample_df)

            assert os.path.exists(output_path)
            assert os.path.getsize(output_path) > 5000  # HTML应大于5KB

    def test_key_metrics_present(self, analysis_results):
        """测试13: 验证关键指标存在于分析结果中"""
        overall = analysis_results['overall']

        # 总暗物质金额
        assert overall.total_dark_matter > 0
        # 暗物质率
        assert 0 < overall.dark_matter_rate < 1
        # Top科室暗物质率 > 平均
        avg_rate = overall.dark_matter_rate
        top_dept_rate = analysis_results['dept_results'][0].dark_matter_rate
        assert top_dept_rate > avg_rate

    def test_high_dark_matter_departments(self, sample_df):
        """测试14: 验证高暗物质科室（骨科、心外科、ICU等）"""
        engine = DarkMatterEngine(sample_df)
        dept_results = engine.get_department_dark_matter()

        high_dm_depts = ['ICU', '心外科', '骨科', '急诊科', '肿瘤内科']
        found = [d.entity_name for d in dept_results[:10]]

        # 至少有一些高暗物质科室在Top 10中
        assert any(hd in found for hd in high_dm_depts)

    def test_dark_matter_rate_threshold(self, analysis_results):
        """测试15: 验证暗物质率阈值识别"""
        overall = analysis_results['overall']
        dept_results = analysis_results['dept_results']

        # 平均暗物质率约 15%
        assert 0.14 < overall.dark_matter_rate < 0.20

        # 高暗物质科室（Top 3）暗物质率应 > 20%
        assert dept_results[0].dark_matter_rate > 0.20

    def test_integration_cli_flow(self):
        """测试16: CLI完整流程验证（analyze → report）"""
        with tempfile.TemporaryDirectory() as tmpdir:
            import subprocess
            result = subprocess.run(
                ['python', 'main.py', 'analyze', str(DATA_PATH),
                 '--format', 'csv', '--output-dir', tmpdir, '--report-type', 'full'],
                cwd=str(PROJECT_ROOT),
                capture_output=True,
                text=True,
                encoding='utf-8'
            )
            assert result.returncode == 0, f"CLI analyze failed: {result.stderr}"

            # 验证results.json存在
            results_json = os.path.join(tmpdir, "results.json")
            assert os.path.exists(results_json)

            # 验证结果包含关键指标
            with open(results_json, encoding='utf-8') as f:
                data = json.load(f)
            assert 'overall' in data
            assert data['overall']['total_dark_matter'] > 0

    def test_full_pipeline_consistency(self, analysis_results):
        """测试17: 全流程数据一致性验证"""
        overall = analysis_results['overall']
        dept_results = analysis_results['dept_results']
        drg_results = analysis_results['drg_results']

        # 各科室暗物质总和 ≈ 总暗物质
        dept_total = sum(d.dark_matter_amount for d in dept_results)
        assert abs(dept_total - overall.total_dark_matter) / overall.total_dark_matter < 0.01

        # 各DRG暗物质总和 ≈ 总暗物质
        drg_total = sum(d.dark_matter_amount for d in drg_results)
        assert abs(drg_total - overall.total_dark_matter) / overall.total_dark_matter < 0.01

        # 理论收入 = 实际收入 + 暗物质
        assert abs(overall.total_theoretical_income - overall.total_actual_income - overall.total_dark_matter) < 1
