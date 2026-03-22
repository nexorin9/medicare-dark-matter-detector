#!/usr/bin/env python3
"""
Tests for Data Loader Module
"""
import csv
import tempfile
from pathlib import Path

import pandas as pd
import pytest

from src.data_loader import SettlementDataLoader, DataValidationError


@pytest.fixture
def sample_data():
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
            "deduction_reasons": "编码错误;低算",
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
def temp_csv_file(sample_data):
    """创建临时 CSV 文件"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=sample_data.columns.tolist())
        writer.writeheader()
        writer.writerows(sample_data.to_dict("records"))
        temp_path = f.name
    yield temp_path
    Path(temp_path).unlink(missing_ok=True)


class TestSettlementDataLoader:
    """数据加载器测试"""

    def test_load_dataframe(self, sample_data):
        """测试直接加载 DataFrame"""
        loader = SettlementDataLoader()
        df = loader.load_dataframe(sample_data)

        assert len(df) == 3
        assert loader.df is not None
        assert "dept_id" in df.columns
        assert "theoretical_income" in df.columns

    def test_load_csv(self, temp_csv_file, sample_data):
        """测试加载 CSV 文件"""
        loader = SettlementDataLoader()
        df = loader.load_csv(temp_csv_file)

        assert len(df) == 3
        assert "dept_id" in df.columns

    def test_field_normalization(self, temp_csv_file):
        """测试字段名标准化"""
        # 使用中文列名创建测试文件
        chinese_data = pd.DataFrame([
            {
                "科室编号": "D001",
                "科室名称": "心内科",
                "DRG编号": "FB29",
                "月份": "2025-01",
                "理论收入": 85000,
                "实际收入": 70000,
                "扣款金额": 15000,
            }
        ])
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, newline="", encoding="utf-8") as f:
            chinese_data.to_csv(f, index=False)
            temp_path = f.name

        loader = SettlementDataLoader()
        df = loader.load_csv(temp_path)

        assert "dept_id" in df.columns
        assert "dept_name" in df.columns
        assert "drg_code" in df.columns
        Path(temp_path).unlink(missing_ok=True)

    def test_validation_error_missing_fields(self):
        """测试缺少必需字段时的错误"""
        incomplete_data = pd.DataFrame([
            {"dept_id": "D001", "dept_name": "心内科"}  # 缺少必需字段
        ])

        loader = SettlementDataLoader()
        with pytest.raises(DataValidationError) as exc_info:
            loader.load_dataframe(incomplete_data)

        assert "缺少必需字段" in str(exc_info.value)

    def test_get_summary_stats(self, sample_data):
        """测试统计摘要"""
        loader = SettlementDataLoader()
        loader.load_dataframe(sample_data)

        stats = loader.get_summary_stats()

        assert stats["total_records"] == 3
        assert stats["total_patients"] == 23
        assert stats["total_theoretical_income"] == 247000
        assert stats["total_actual_income"] == 200000
        assert stats["total_deduction"] == 47000
        assert abs(stats["dark_matter_rate"] - 0.190) < 0.01
        assert stats["num_departments"] == 2
        assert stats["num_drgs"] == 3

    def test_numeric_conversion(self, sample_data):
        """测试数值字段类型转换"""
        # 确保所有数值字段都能正确转换
        loader = SettlementDataLoader()
        df = loader.load_dataframe(sample_data)

        assert pd.api.types.is_numeric_dtype(df["theoretical_income"])
        assert pd.api.types.is_numeric_dtype(df["actual_income"])
        assert pd.api.types.is_numeric_dtype(df["deduction_amount"])

    def test_default_values(self, temp_csv_file):
        """测试默认值填充"""
        # 创建没有 deduction_reasons 和 patient_count 的数据
        minimal_data = pd.DataFrame([
            {
                "dept_id": "D001",
                "dept_name": "心内科",
                "drg_code": "FB29",
                "month": "2025-01",
                "theoretical_income": 85000,
                "actual_income": 70000,
            }
        ])
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, newline="", encoding="utf-8") as f:
            minimal_data.to_csv(f, index=False)
            temp_path = f.name

        loader = SettlementDataLoader()
        df = loader.load_csv(temp_path)

        assert "deduction_reasons" in df.columns
        assert "patient_count" in df.columns
        Path(temp_path).unlink(missing_ok=True)
