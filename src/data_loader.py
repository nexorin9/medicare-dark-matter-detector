#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Data Loader Module
支持从 CSV、Excel、JSON 加载医保结算数据
"""
import json
from pathlib import Path
from typing import Optional

import pandas as pd

# 字段名标准化映射
FIELD_MAPPING = {
    # 科室
    "科室编号": "dept_id",
    "科室ID": "dept_id",
    "科室 Id": "dept_id",
    # 科室名称
    "科室名称": "dept_name",
    "科室": "dept_name",
    # DRG
    "DRG编号": "drg_code",
    "DRG代码": "drg_code",
    "病组编号": "drg_code",
    "病组代码": "drg_code",
    # DRG名称
    "DRG名称": "drg_name",
    "病组名称": "drg_name",
    "病组": "drg_name",
    # 月份
    "月份": "month",
    "结算月份": "month",
    "月份(YYYY-MM)": "month",
    # 患者人次
    "患者人次": "patient_count",
    "人次": "patient_count",
    "患者数": "patient_count",
    # 理论收入
    "理论收入": "theoretical_income",
    "理论总收入": "theoretical_income",
    "标准收入": "theoretical_income",
    # 实际收入
    "实际收入": "actual_income",
    "实际总收入": "actual_income",
    "结算收入": "actual_income",
    # 扣款金额
    "扣款金额": "deduction_amount",
    "扣款": "deduction_amount",
    "扣款总额": "deduction_amount",
    # 扣款原因
    "扣款原因": "deduction_reasons",
    "扣款原因说明": "deduction_reasons",
    "原因": "deduction_reasons",
}

# 必需字段
REQUIRED_FIELDS = [
    "dept_id",
    "dept_name",
    "drg_code",
    "month",
    "theoretical_income",
    "actual_income",
]


class DataValidationError(Exception):
    """数据验证错误"""
    pass


class SettlementDataLoader:
    """医保结算数据加载器"""

    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        self.file_path: Optional[Path] = None

    def load_csv(self, path: str) -> pd.DataFrame:
        """从 CSV 文件加载数据"""
        self.file_path = Path(path)
        self.df = pd.read_csv(self.file_path, encoding="utf-8")
        self._normalize_and_validate()
        return self.df

    def load_excel(self, path: str, sheet_name: str = 0) -> pd.DataFrame:
        """从 Excel 文件加载数据"""
        self.file_path = Path(path)
        self.df = pd.read_excel(self.file_path, sheet_name=sheet_name)
        self._normalize_and_validate()
        return self.df

    def load_json(self, path: str) -> pd.DataFrame:
        """从 JSON 文件加载数据"""
        self.file_path = Path(path)
        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # JSON 可能是列表或字典
        if isinstance(data, dict):
            if "records" in data:
                self.df = pd.DataFrame(data["records"])
            elif "data" in data:
                self.df = pd.DataFrame(data["data"])
            else:
                self.df = pd.DataFrame([data])
        else:
            self.df = pd.DataFrame(data)
        self._normalize_and_validate()
        return self.df

    def load_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """直接加载 DataFrame"""
        self.df = df.copy()
        self._normalize_and_validate()
        return self.df

    def _normalize_and_validate(self):
        """标准化字段名并验证数据"""
        # 标准化字段名
        self.df.columns = [col.strip() for col in self.df.columns]
        renamed_cols = {}
        for col in self.df.columns:
            if col in FIELD_MAPPING:
                renamed_cols[col] = FIELD_MAPPING[col]
        self.df.rename(columns=renamed_cols, inplace=True)

        # 验证必需字段
        self._validate_fields()

        # 填充默认值
        if "deduction_reasons" not in self.df.columns:
            self.df["deduction_reasons"] = "无扣款"
        if "patient_count" not in self.df.columns:
            self.df["patient_count"] = 1
        if "drg_name" not in self.df.columns:
            self.df["drg_name"] = self.df["drg_code"]

        # 确保数值字段是数值类型
        numeric_fields = ["theoretical_income", "actual_income", "deduction_amount", "patient_count"]
        for field in numeric_fields:
            if field in self.df.columns:
                self.df[field] = pd.to_numeric(self.df[field], errors="coerce").fillna(0)

    def _validate_fields(self):
        """验证必需字段是否存在"""
        missing_fields = [f for f in REQUIRED_FIELDS if f not in self.df.columns]
        if missing_fields:
            raise DataValidationError(
                f"缺少必需字段: {', '.join(missing_fields)}。"
                f"实际字段: {', '.join(self.df.columns.tolist())}"
            )

    def get_summary_stats(self) -> dict:
        """返回数据基本统计"""
        if self.df is None:
            return {}

        return {
            "total_records": len(self.df),
            "total_patients": int(self.df["patient_count"].sum()),
            "total_theoretical_income": float(self.df["theoretical_income"].sum()),
            "total_actual_income": float(self.df["actual_income"].sum()),
            "total_deduction": float(self.df["deduction_amount"].sum()),
            "total_dark_matter": float(self.df["theoretical_income"].sum() - self.df["actual_income"].sum()),
            "dark_matter_rate": float(
                (self.df["theoretical_income"].sum() - self.df["actual_income"].sum())
                / self.df["theoretical_income"].sum()
                if self.df["theoretical_income"].sum() > 0
                else 0
            ),
            "num_departments": int(self.df["dept_id"].nunique()),
            "num_drgs": int(self.df["drg_code"].nunique()),
            "num_months": int(self.df["month"].nunique()),
        }

    def get_data(self) -> pd.DataFrame:
        """返回数据 DataFrame"""
        if self.df is None:
            raise DataValidationError("数据未加载，请先调用 load_csv/load_excel/load_json")
        return self.df
