#!/usr/bin/env python3
"""
Tests for Dark Matter Engine
"""
import pandas as pd
import pytest

from src.dark_matter_engine import DarkMatterEngine, DarkMatterResult, OverallDarkMatter


@pytest.fixture
def sample_df():
    """创建测试数据"""
    return pd.DataFrame([
        {
            "dept_id": "D001",
            "dept_name": "心内科",
            "drg_code": "FB29",
            "drg_name": "急性心肌梗死",
            "month": "2025-01",
            "patient_count": 10,
            "theoretical_income": 85000,
            "actual_income": 70000,
            "deduction_amount": 15000,
            "deduction_reasons": "编码错误",
        },
        {
            "dept_id": "D002",
            "dept_name": "骨科",
            "drg_code": "FJ29",
            "drg_name": "膝关节置换术",
            "month": "2025-01",
            "patient_count": 5,
            "theoretical_income": 110000,
            "actual_income": 85000,
            "deduction_amount": 25000,
            "deduction_reasons": "材料费超限",
        },
        {
            "dept_id": "D001",
            "dept_name": "心内科",
            "drg_code": "FB39",
            "drg_name": "心衰",
            "month": "2025-02",
            "patient_count": 8,
            "theoretical_income": 52000,
            "actual_income": 45000,
            "deduction_amount": 7000,
            "deduction_reasons": "低算",
        },
    ])


@pytest.fixture
def engine(sample_df):
    """创建引擎实例"""
    return DarkMatterEngine(sample_df)


class TestDarkMatterEngine:
    """暗物质引擎测试"""

    def test_calculate_overall_dark_matter(self, engine):
        """测试总体暗物质计算"""
        result = engine.calculate_overall_dark_matter()

        assert result.total_records == 3
        assert result.total_patients == 23
        assert result.total_theoretical_income == 247000
        assert result.total_actual_income == 200000
        assert result.total_dark_matter == 47000
        assert abs(result.dark_matter_rate - 0.190) < 0.01
        assert result.num_departments == 2
        assert result.num_drgs == 3

    def test_get_department_dark_matter(self, engine):
        """测试科室维度暗物质"""
        results = engine.get_department_dark_matter()

        assert len(results) == 2

        # 心内科
        cardio = next(r for r in results if r.entity_name == "心内科")
        assert cardio.theoretical_income == 137000  # 85000 + 52000
        assert cardio.actual_income == 115000  # 70000 + 45000
        assert cardio.dark_matter_amount == 22000
        assert abs(cardio.dark_matter_rate - 0.160) < 0.01
        assert cardio.patient_count == 18
        assert cardio.rank == 2  # 骨科金额更大，排第一

        # 骨科
        ortho = next(r for r in results if r.entity_name == "骨科")
        assert ortho.theoretical_income == 110000
        assert ortho.actual_income == 85000
        assert ortho.dark_matter_amount == 25000
        assert abs(ortho.dark_matter_rate - 0.227) < 0.01
        assert ortho.rank == 1

    def test_get_drg_dark_matter(self, engine):
        """测试DRG维度暗物质"""
        results = engine.get_drg_dark_matter()

        assert len(results) == 3

        # FB29（急性心肌梗死）- 心内科
        fb29 = next(r for r in results if r.entity_id == "FB29")
        assert fb29.theoretical_income == 85000
        assert fb29.actual_income == 70000
        assert fb29.dark_matter_amount == 15000

    def test_get_dark_matter_by_month(self, engine):
        """测试月度暗物质分布"""
        results = engine.get_dark_matter_by_month()

        assert len(results) == 2  # 2025-01 和 2025-02

        jan = next(r for r in results if r["month"] == "2025-01")
        assert jan["theoretical_income"] == 195000
        assert jan["actual_income"] == 155000
        assert jan["dark_matter_amount"] == 40000
        assert abs(jan["dark_matter_rate"] - 0.205) < 0.01

        feb = next(r for r in results if r["month"] == "2025-02")
        assert feb["dark_matter_amount"] == 7000

    def test_get_top_contributors(self, engine):
        """测试Top N贡献者"""
        top = engine.get_top_contributors(n=1)

        assert len(top) == 1
        assert top[0].entity_name == "骨科"  # 骨科金额最大
        assert top[0].rank == 1

    def test_get_all_results(self, engine):
        """测试完整结果"""
        all_results = engine.get_all_results()

        assert "overall" in all_results
        assert "departments" in all_results
        assert "drgs" in all_results
        assert "monthly" in all_results

        assert all_results["overall"]["total_dark_matter"] == 47000
        assert len(all_results["departments"]) == 2
        assert len(all_results["drgs"]) == 3

    def test_results_sorted_by_dark_matter_amount(self, engine):
        """测试结果按暗物质金额降序排序"""
        results = engine.get_department_dark_matter()

        for i in range(len(results) - 1):
            assert results[i].dark_matter_amount >= results[i + 1].dark_matter_amount

    def test_monthly_results_sorted(self, engine):
        """测试月度结果按月份排序"""
        monthly = engine.get_dark_matter_by_month()

        for i in range(len(monthly) - 1):
            assert monthly[i]["month"] <= monthly[i + 1]["month"]
