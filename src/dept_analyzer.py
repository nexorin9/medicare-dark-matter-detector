#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Department Analyzer
科室专项分析器
"""
from dataclasses import dataclass, field
from typing import Dict, List

import pandas as pd
import numpy as np


@dataclass
class DeptProfile:
    """科室画像"""
    dept_id: str
    dept_name: str
    total_theoretical: float
    total_actual: float
    dark_matter_amount: float
    dark_matter_rate: float
    patient_count: int
    record_count: int
    # 关联DRG
    drgs: List[str] = field(default_factory=list)
    # 扣款原因
    top_deduction_reasons: List[str] = field(default_factory=list)
    rank: int = 0


class DepartmentAnalyzer:
    """科室分析器"""

    def __init__(self, df: pd.DataFrame):
        self.df = df
        self._overall_rate = self._calc_overall_rate()

    def _calc_overall_rate(self) -> float:
        """计算整体暗物质率"""
        total = self.df["theoretical_income"].sum()
        if total == 0:
            return 0
        return (total - self.df["actual_income"].sum()) / total

    def get_dept_summary(self) -> List[DeptProfile]:
        """返回所有科室的汇总（优化版：使用 groupby().agg()）"""
        # 使用 groupby().agg() 批量计算基础统计
        agg_dict = {
            "theoretical_income": "sum",
            "actual_income": "sum",
            "patient_count": "sum",
            "deduction_amount": "sum",
            "drg_name": lambda x: list(x.unique()),  # 获取所有关联DRG
        }
        basic_stats = self.df.groupby("dept_id").agg(agg_dict).reset_index()
        basic_stats.columns = ["dept_id", "total_theoretical", "total_actual", "patient_count", "deduction_amount", "drgs"]

        # 获取科室名称（取第一个）
        name_map = self.df.groupby("dept_id")["dept_name"].first().to_dict()

        # 获取记录数
        record_counts = self.df.groupby("dept_id").size().to_dict()

        # 计算暗物质
        basic_stats["dark_matter_amount"] = basic_stats["total_theoretical"] - basic_stats["total_actual"]
        basic_stats["dark_matter_rate"] = basic_stats["dark_matter_amount"] / basic_stats["total_theoretical"]
        basic_stats["dark_matter_rate"] = basic_stats["dark_matter_rate"].fillna(0)
        basic_stats["record_count"] = basic_stats["dept_id"].map(record_counts)

        # 获取主要扣款原因（使用 explode 向量化）
        top_reasons_map = {}
        mask = (self.df["deduction_reasons"].notna()) & (self.df["deduction_reasons"] != "无扣款")
        if mask.any():
            reason_df = self.df[mask][["dept_id", "deduction_reasons"]].copy()
            reason_df["reason_list"] = reason_df["deduction_reasons"].str.split(";")
            reason_df = reason_df.explode("reason_list")
            reason_df["reason"] = reason_df["reason_list"].str.strip()
            reason_df = reason_df[reason_df["reason"].notna() & (reason_df["reason"] != "")]
            if not reason_df.empty:
                reason_counts = reason_df.groupby(["dept_id", "reason"]).size().reset_index(name="count")
                for dept_id, group in reason_counts.groupby("dept_id"):
                    sorted_reasons = group.sort_values("count", ascending=False)["reason"].head(3).tolist()
                    top_reasons_map[dept_id] = sorted_reasons

        # 按暗物质金额降序排序
        basic_stats = basic_stats.sort_values("dark_matter_amount", ascending=False).reset_index(drop=True)

        profiles = []
        for idx, row in basic_stats.iterrows():
            dept_id = row["dept_id"]
            profiles.append(DeptProfile(
                dept_id=str(dept_id),
                dept_name=str(name_map.get(dept_id, dept_id)),
                total_theoretical=float(row["total_theoretical"]),
                total_actual=float(row["total_actual"]),
                dark_matter_amount=float(row["dark_matter_amount"]),
                dark_matter_rate=float(row["dark_matter_rate"]),
                patient_count=int(row["patient_count"]),
                record_count=int(row["record_count"]),
                drgs=row["drgs"] if isinstance(row["drgs"], list) else [row["drgs"]],
                top_deduction_reasons=top_reasons_map.get(dept_id, []),
                rank=idx + 1,
            ))

        return profiles

    def _extract_top_reasons(self, reasons_text: str, top_n: int = 3) -> List[str]:
        """提取主要扣款原因"""
        if not reasons_text or reasons_text == "无扣款":
            return []

        reason_counts = {}
        for part in reasons_text.split(";"):
            part = part.strip()
            if part:
                reason_counts[part] = reason_counts.get(part, 0) + 1

        sorted_reasons = sorted(reason_counts.items(), key=lambda x: x[1], reverse=True)
        return [r[0] for r in sorted_reasons[:top_n]]

    def rank_departments(self, metric: str = "dark_matter_amount") -> List[Dict]:
        """
        按指定指标对科室排名

        Args:
            metric: 指标类型
              - dark_matter_amount: 暗物质金额
              - dark_matter_rate: 暗物质率
              - patient_count: 患者人次
              - total_theoretical: 理论收入
        """
        profiles = self.get_dept_summary()
        results = []

        for profile in profiles:
            item = {
                "dept_id": profile.dept_id,
                "dept_name": profile.dept_name,
                "rank": profile.rank,
            }
            if metric == "dark_matter_amount":
                item["value"] = profile.dark_matter_amount
            elif metric == "dark_matter_rate":
                item["value"] = profile.dark_matter_rate
            elif metric == "patient_count":
                item["value"] = profile.patient_count
            elif metric == "total_theoretical":
                item["value"] = profile.total_theoretical
            else:
                item["value"] = profile.dark_matter_amount

            item["dark_matter_amount"] = profile.dark_matter_amount
            item["dark_matter_rate"] = profile.dark_matter_rate
            results.append(item)

        results.sort(key=lambda x: x["value"], reverse=True)
        return results

    def get_dept_trend(self, dept_name: str) -> List[Dict]:
        """返回指定科室的月度暗物质趋势"""
        dept_df = self.df[self.df["dept_name"] == dept_name]
        if len(dept_df) == 0:
            return []

        trends = []
        for month, group in dept_df.groupby("month"):
            theoretical = float(group["theoretical_income"].sum())
            actual = float(group["actual_income"].sum())
            dark_matter = theoretical - actual
            dark_matter_rate = dark_matter / theoretical if theoretical > 0 else 0

            trends.append({
                "month": str(month),
                "theoretical_income": theoretical,
                "actual_income": actual,
                "dark_matter_amount": dark_matter,
                "dark_matter_rate": dark_matter_rate,
                "patient_count": int(group["patient_count"].sum()),
                "num_drgs": int(group["drg_code"].nunique()),
            })

        trends.sort(key=lambda x: x["month"])
        return trends

    def detect_dept_anomalies(self) -> List[Dict]:
        """检测暗物质率显著偏高的科室"""
        overall_rate = self._overall_rate
        threshold = overall_rate * 1.5  # 超过整体率1.5倍视为异常

        anomalies = []
        for profile in self.get_dept_summary():
            if profile.dark_matter_rate > threshold:
                anomalies.append({
                    "dept_id": profile.dept_id,
                    "dept_name": profile.dept_name,
                    "dark_matter_rate": profile.dark_matter_rate,
                    "dark_matter_amount": profile.dark_matter_amount,
                    "overall_rate": overall_rate,
                    "deviation": profile.dark_matter_rate - overall_rate,
                    "patient_count": profile.patient_count,
                    "drgs": profile.drgs,
                })

        anomalies.sort(key=lambda x: x["deviation"], reverse=True)
        return anomalies

    def get_dept_profile(self, dept_name: str) -> Dict:
        """生成指定科室的完整画像"""
        profiles = self.get_dept_summary()
        profile = next((p for p in profiles if p.dept_name == dept_name), None)

        if not profile:
            return {}

        trend = self.get_dept_trend(dept_name)

        return {
            "dept_id": profile.dept_id,
            "dept_name": profile.dept_name,
            "total_theoretical": profile.total_theoretical,
            "total_actual": profile.total_actual,
            "dark_matter_amount": profile.dark_matter_amount,
            "dark_matter_rate": profile.dark_matter_rate,
            "patient_count": profile.patient_count,
            "record_count": profile.record_count,
            "rank": profile.rank,
            "drgs": profile.drgs,
            "top_deduction_reasons": profile.top_deduction_reasons,
            "monthly_trend": trend,
        }
