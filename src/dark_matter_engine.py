#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Dark Matter Calculation Engine
核心暗物质计算引擎
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional

import pandas as pd


@dataclass
class DarkMatterResult:
    """暗物质计算结果"""
    entity_name: str
    entity_id: str
    theoretical_income: float
    actual_income: float
    dark_matter_amount: float  # 暗物质金额（= 理论 - 实际）
    dark_matter_rate: float     # 暗物质率（= 暗物质 / 理论）
    patient_count: int
    deduction_amount: float
    rank: int = 0
    # 按类别细分
    deduction_by_reason: Dict[str, float] = field(default_factory=dict)
    # 月度分布
    monthly_distribution: Dict[str, float] = field(default_factory=dict)


@dataclass
class OverallDarkMatter:
    """总体暗物质统计"""
    total_records: int
    total_patients: int
    total_theoretical_income: float
    total_actual_income: float
    total_dark_matter: float
    dark_matter_rate: float
    total_deduction: float
    num_departments: int
    num_drgs: int
    num_months: int


class DarkMatterEngine:
    """暗物质计算引擎"""

    def __init__(self, df: pd.DataFrame):
        self.df = df

    def calculate_overall_dark_matter(self) -> OverallDarkMatter:
        """计算总体暗物质统计"""
        total_records = len(self.df)
        total_patients = int(self.df["patient_count"].sum())
        total_theoretical = float(self.df["theoretical_income"].sum())
        total_actual = float(self.df["actual_income"].sum())
        total_deduction = float(self.df["deduction_amount"].sum())
        total_dark_matter = total_theoretical - total_actual
        dark_matter_rate = total_dark_matter / total_theoretical if total_theoretical > 0 else 0

        return OverallDarkMatter(
            total_records=total_records,
            total_patients=total_patients,
            total_theoretical_income=total_theoretical,
            total_actual_income=total_actual,
            total_dark_matter=total_dark_matter,
            dark_matter_rate=dark_matter_rate,
            total_deduction=total_deduction,
            num_departments=int(self.df["dept_id"].nunique()),
            num_drgs=int(self.df["drg_code"].nunique()),
            num_months=int(self.df["month"].nunique()),
        )

    def calculate_entity_dark_matter(
        self,
        entity_field: str,
        name_field: str = "dept_name"
    ) -> List[DarkMatterResult]:
        """
        计算指定维度的暗物质（优化版：使用向量化和 groupby.agg）

        Args:
            entity_field: 维度字段（如 'dept_id' 或 'drg_code'）
            name_field: 名称字段（如 'dept_name' 或 'drg_name'）

        Returns:
            暗物质结果列表
        """
        # Step 1: 使用 groupby().agg() 批量计算基础指标（向量化操作）
        agg_dict = {
            "theoretical_income": "sum",
            "actual_income": "sum",
            "patient_count": "sum",
            "deduction_amount": "sum",
        }
        basic_stats = self.df.groupby(entity_field).agg(agg_dict).reset_index()
        basic_stats.columns = [entity_field, "theoretical_income", "actual_income", "patient_count", "deduction_amount"]

        # 获取每个 entity 的名称（取第一个）
        name_map = self.df.groupby(entity_field)[name_field].first().to_dict()

        # 计算暗物质金额和暗物质率（向量化）
        basic_stats["dark_matter_amount"] = basic_stats["theoretical_income"] - basic_stats["actual_income"]
        basic_stats["dark_matter_rate"] = basic_stats["dark_matter_amount"] / basic_stats["theoretical_income"]
        basic_stats["dark_matter_rate"] = basic_stats["dark_matter_rate"].fillna(0)

        # Step 2: 计算按扣款原因细分（使用 explode 向量化）
        deduction_by_reason_map = {}
        if "deduction_reasons" in self.df.columns:
            # 只处理有扣款且原因不是"无扣款"的记录
            mask = (self.df["deduction_reasons"].notna()) & (self.df["deduction_reasons"] != "无扣款") & (self.df["deduction_amount"] > 0)
            if mask.any():
                reason_df = self.df[mask][[entity_field, "deduction_reasons", "deduction_amount"]].copy()
                # 将原因拆分为多行
                reason_df["reason_list"] = reason_df["deduction_reasons"].str.split(";")
                reason_df = reason_df.explode("reason_list")
                reason_df["reason"] = reason_df["reason_list"].str.strip()
                reason_df = reason_df[reason_df["reason"].notna() & (reason_df["reason"] != "")]

                # 计算每个 entity 每个原因的扣款金额
                if not reason_df.empty:
                    # 将扣款金额平均分配到每个原因
                    reason_df["reason_count"] = reason_df.groupby([entity_field, reason_df.index])["reason_list"].transform("count")
                    reason_df["split_amount"] = reason_df["deduction_amount"] / reason_df["reason_count"].fillna(1)

                    reason_agg = reason_df.groupby([entity_field, "reason"])["split_amount"].sum().reset_index()
                    # 转换为 {entity_id: {reason: amount}} 格式
                    for entity_id, group in reason_agg.groupby(entity_field):
                        deduction_by_reason_map[str(entity_id)] = dict(zip(group["reason"], group["split_amount"]))

        # Step 3: 计算月度分布（使用 groupby().agg() 而非嵌套循环）
        monthly_stats = self.df.groupby([entity_field, "month"]).agg(
            theoretical=("theoretical_income", "sum"),
            actual=("actual_income", "sum")
        ).reset_index()
        monthly_stats["dark_matter"] = monthly_stats["theoretical"] - monthly_stats["actual"]
        monthly_stats["month"] = monthly_stats["month"].astype(str)

        # 转换为 {entity_id: {month: dark_matter}} 格式
        monthly_distribution_map = {}
        for entity_id, group in monthly_stats.groupby(entity_field):
            monthly_distribution_map[str(entity_id)] = dict(zip(group["month"], group["dark_matter"]))

        # Step 4: 组装结果
        results = []
        # 按暗物质金额降序排序
        basic_stats = basic_stats.sort_values("dark_matter_amount", ascending=False).reset_index(drop=True)

        for idx, row in basic_stats.iterrows():
            entity_id = str(row[entity_field])
            results.append(DarkMatterResult(
                entity_name=str(name_map.get(row[entity_field], entity_id)),
                entity_id=entity_id,
                theoretical_income=float(row["theoretical_income"]),
                actual_income=float(row["actual_income"]),
                dark_matter_amount=float(row["dark_matter_amount"]),
                dark_matter_rate=float(row["dark_matter_rate"]),
                patient_count=int(row["patient_count"]),
                deduction_amount=float(row["deduction_amount"]),
                deduction_by_reason=deduction_by_reason_map.get(entity_id, {}),
                monthly_distribution=monthly_distribution_map.get(entity_id, {}),
                rank=idx + 1,
            ))

        return results

    def get_department_dark_matter(self) -> List[DarkMatterResult]:
        """计算科室维度的暗物质"""
        return self.calculate_entity_dark_matter("dept_id", "dept_name")

    def get_drg_dark_matter(self) -> List[DarkMatterResult]:
        """计算 DRG 病组维度的暗物质"""
        return self.calculate_entity_dark_matter("drg_code", "drg_name")

    def get_dark_matter_distribution(self) -> Dict[str, List[DarkMatterResult]]:
        """返回各维度的暗物质分布"""
        return {
            "department": self.get_department_dark_matter(),
            "drg": self.get_drg_dark_matter(),
        }

    def get_dark_matter_by_month(self) -> List[Dict]:
        """返回按月分布的暗物质"""
        monthly_results = []

        for month, group in self.df.groupby("month"):
            theoretical = float(group["theoretical_income"].sum())
            actual = float(group["actual_income"].sum())
            dark_matter = theoretical - actual
            dark_matter_rate = dark_matter / theoretical if theoretical > 0 else 0

            monthly_results.append({
                "month": str(month),
                "theoretical_income": theoretical,
                "actual_income": actual,
                "dark_matter_amount": dark_matter,
                "dark_matter_rate": dark_matter_rate,
                "patient_count": int(group["patient_count"].sum()),
                "num_departments": int(group["dept_id"].nunique()),
                "num_records": len(group),
            })

        # 按月份排序
        monthly_results.sort(key=lambda x: x["month"])
        return monthly_results

    def get_top_contributors(
        self,
        entity_field: str = "dept_id",
        name_field: str = "dept_name",
        n: int = 10
    ) -> List[DarkMatterResult]:
        """返回暗物质贡献最大的 N 个实体"""
        results = self.calculate_entity_dark_matter(entity_field, name_field)
        return results[:n]

    def get_all_results(self) -> Dict:
        """返回完整的分析结果"""
        overall = self.calculate_overall_dark_matter()
        distribution = self.get_dark_matter_distribution()
        monthly = self.get_dark_matter_by_month()

        return {
            "overall": {
                "total_records": overall.total_records,
                "total_patients": overall.total_patients,
                "total_theoretical_income": overall.total_theoretical_income,
                "total_actual_income": overall.total_actual_income,
                "total_dark_matter": overall.total_dark_matter,
                "dark_matter_rate": overall.dark_matter_rate,
                "total_deduction": overall.total_deduction,
                "num_departments": overall.num_departments,
                "num_drgs": overall.num_drgs,
                "num_months": overall.num_months,
            },
            "departments": [
                {
                    "entity_name": r.entity_name,
                    "entity_id": r.entity_id,
                    "theoretical_income": r.theoretical_income,
                    "actual_income": r.actual_income,
                    "dark_matter_amount": r.dark_matter_amount,
                    "dark_matter_rate": r.dark_matter_rate,
                    "patient_count": r.patient_count,
                    "deduction_amount": r.deduction_amount,
                    "rank": r.rank,
                }
                for r in distribution["department"]
            ],
            "drgs": [
                {
                    "entity_name": r.entity_name,
                    "entity_id": r.entity_id,
                    "theoretical_income": r.theoretical_income,
                    "actual_income": r.actual_income,
                    "dark_matter_amount": r.dark_matter_amount,
                    "dark_matter_rate": r.dark_matter_rate,
                    "patient_count": r.patient_count,
                    "deduction_amount": r.deduction_amount,
                    "rank": r.rank,
                }
                for r in distribution["drg"]
            ],
            "monthly": monthly,
        }
