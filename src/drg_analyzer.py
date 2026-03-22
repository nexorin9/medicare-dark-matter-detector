#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - DRG Analyzer
DRG病组专项分析
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import pandas as pd
import numpy as np


@dataclass
class DRGProfile:
    """DRG病组画像"""
    drg_code: str
    drg_name: str
    total_theoretical: float
    total_actual: float
    dark_matter_amount: float
    dark_matter_rate: float
    patient_count: int
    record_count: int
    avg_income_per_case: float
    # 费用分布
    income_mean: float
    income_median: float
    income_std: float
    # 关联科室
    departments: List[str] = field(default_factory=list)
    # 扣款原因
    top_deduction_reasons: List[str] = field(default_factory=list)


class DRGAnalyzer:
    """DRG病组分析器"""

    def __init__(self, df: pd.DataFrame):
        self.df = df
        self._overall_dark_matter_rate = self._calc_overall_rate()

    def _calc_overall_rate(self) -> float:
        """计算整体暗物质率"""
        total = self.df["theoretical_income"].sum()
        if total == 0:
            return 0
        return (total - self.df["actual_income"].sum()) / total

    def get_drg_summary(self) -> List[DRGProfile]:
        """返回所有DRG病组的汇总（优化版：使用 groupby().agg()）"""
        # 使用 groupby().agg() 批量计算基础统计
        agg_dict = {
            "theoretical_income": "sum",
            "actual_income": "sum",
            "patient_count": "sum",
            "deduction_amount": "sum",
            "dept_name": lambda x: list(x.unique()),  # 获取所有关联科室
        }
        basic_stats = self.df.groupby("drg_code").agg(agg_dict).reset_index()
        basic_stats.columns = ["drg_code", "total_theoretical", "total_actual", "patient_count", "deduction_amount", "departments"]

        # 获取 DRG 名称（取第一个）
        name_map = self.df.groupby("drg_code")["drg_name"].first().to_dict()

        # 获取记录数
        record_counts = self.df.groupby("drg_code").size().to_dict()

        # 获取费用分布统计（向量化）
        income_stats = self.df.groupby("drg_code")["theoretical_income"].agg(["mean", "median", "std", "count"]).reset_index()
        income_stats.columns = ["drg_code", "income_mean", "income_median", "income_std", "income_count"]
        income_stats_dict = income_stats.set_index("drg_code").to_dict("index")

        # 计算暗物质
        basic_stats["dark_matter_amount"] = basic_stats["total_theoretical"] - basic_stats["total_actual"]
        basic_stats["dark_matter_rate"] = basic_stats["dark_matter_amount"] / basic_stats["total_theoretical"]
        basic_stats["dark_matter_rate"] = basic_stats["dark_matter_rate"].fillna(0)
        basic_stats["record_count"] = basic_stats["drg_code"].map(record_counts)
        basic_stats["avg_income_per_case"] = basic_stats["total_theoretical"] / basic_stats["patient_count"].replace(0, 1)

        # 获取主要扣款原因（使用 explode 向量化）
        top_reasons_map = {}
        mask = (self.df["deduction_reasons"].notna()) & (self.df["deduction_reasons"] != "无扣款")
        if mask.any():
            reason_df = self.df[mask][["drg_code", "deduction_reasons"]].copy()
            reason_df["reason_list"] = reason_df["deduction_reasons"].str.split(";")
            reason_df = reason_df.explode("reason_list")
            reason_df["reason"] = reason_df["reason_list"].str.strip()
            reason_df = reason_df[reason_df["reason"].notna() & (reason_df["reason"] != "")]
            if not reason_df.empty:
                reason_counts = reason_df.groupby(["drg_code", "reason"]).size().reset_index(name="count")
                for drg_code, group in reason_counts.groupby("drg_code"):
                    sorted_reasons = group.sort_values("count", ascending=False)["reason"].head(3).tolist()
                    top_reasons_map[drg_code] = sorted_reasons

        # 按暗物质金额降序排序
        basic_stats = basic_stats.sort_values("dark_matter_amount", ascending=False).reset_index(drop=True)

        profiles = []
        for _, row in basic_stats.iterrows():
            drg_code = row["drg_code"]
            income_info = income_stats_dict.get(drg_code, {})
            profiles.append(DRGProfile(
                drg_code=str(drg_code),
                drg_name=str(name_map.get(drg_code, drg_code)),
                total_theoretical=float(row["total_theoretical"]),
                total_actual=float(row["total_actual"]),
                dark_matter_amount=float(row["dark_matter_amount"]),
                dark_matter_rate=float(row["dark_matter_rate"]),
                patient_count=int(row["patient_count"]),
                record_count=int(row["record_count"]),
                avg_income_per_case=float(row["avg_income_per_case"]),
                income_mean=float(income_info.get("income_mean", 0)),
                income_median=float(income_info.get("income_median", 0)),
                income_std=float(income_info.get("income_std", 0)) if income_info.get("income_count", 0) > 1 else 0,
                departments=row["departments"] if isinstance(row["departments"], list) else [row["departments"]],
                top_deduction_reasons=top_reasons_map.get(drg_code, []),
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

    def get_drg_distribution(self, drg_code: str) -> Dict:
        """返回指定DRG的费用分布"""
        group = self.df[self.df["drg_code"] == drg_code]
        if len(group) == 0:
            return {}

        incomes = group["theoretical_income"]
        actuals = group["actual_income"]

        return {
            "drg_code": str(drg_code),
            "drg_name": str(group["drg_name"].iloc[0]) if "drg_name" in group.columns else str(drg_code),
            "count": len(group),
            "income_stats": {
                "mean": float(incomes.mean()),
                "median": float(incomes.median()),
                "std": float(incomes.std()) if len(incomes) > 1 else 0,
                "min": float(incomes.min()),
                "max": float(incomes.max()),
                "q25": float(incomes.quantile(0.25)),
                "q75": float(incomes.quantile(0.75)),
            },
            "actual_stats": {
                "mean": float(actuals.mean()),
                "median": float(actuals.median()),
            },
        }

    def detect_drg_anomalies(self) -> List[Dict]:
        """检测暗物质率显著偏高的DRG病组（优化版：单次调用 get_drg_summary）"""
        overall_rate = self._overall_dark_matter_rate
        threshold = overall_rate * 1.5  # 超过整体率1.5倍视为异常

        # 一次性获取所有 DRG 汇总，避免多次调用
        all_profiles = self.get_drg_summary()

        anomalies = []
        for profile in all_profiles:
            if profile.dark_matter_rate > threshold and profile.record_count >= 3:
                anomalies.append({
                    "drg_code": profile.drg_code,
                    "drg_name": profile.drg_name,
                    "dark_matter_rate": profile.dark_matter_rate,
                    "dark_matter_amount": profile.dark_matter_amount,
                    "overall_rate": overall_rate,
                    "deviation": profile.dark_matter_rate - overall_rate,
                    "patient_count": profile.patient_count,
                    "departments": profile.departments,
                })

        # 按偏离度降序排序
        anomalies.sort(key=lambda x: x["deviation"], reverse=True)
        return anomalies

    def compare_drg_with_peers(self, drg_code: str) -> Dict:
        """将指定DRG与同类DRG对比（同类型疾病，优化版：单次调用 get_drg_summary）"""
        # 一次性获取所有 DRG 汇总
        all_profiles = self.get_drg_summary()

        target_profile = None
        for profile in all_profiles:
            if profile.drg_code == drg_code:
                target_profile = profile
                break

        if not target_profile:
            return {}

        # 直接使用 all_profiles 计算平均值，避免重复调用
        avg_rate = np.mean([p.dark_matter_rate for p in all_profiles])
        avg_amount = np.mean([p.dark_matter_amount for p in all_profiles])

        return {
            "target": {
                "drg_code": target_profile.drg_code,
                "drg_name": target_profile.drg_name,
                "dark_matter_rate": target_profile.dark_matter_rate,
                "dark_matter_amount": target_profile.dark_matter_amount,
            },
            "peer_average": {
                "dark_matter_rate": float(avg_rate),
                "dark_matter_amount": float(avg_amount),
            },
            "comparison": {
                "rate_vs_peer": target_profile.dark_matter_rate - float(avg_rate),
                "amount_vs_peer": target_profile.dark_matter_amount - float(avg_amount),
            },
        }

    def get_high_risk_drgs(self, threshold_rate: float = 0.20) -> List[Dict]:
        """返回暗物质率超过阈值的DRG列表（优化版：单次调用 get_drg_summary）"""
        # 一次性获取所有 DRG 汇总
        all_profiles = self.get_drg_summary()

        high_risk = []
        for profile in all_profiles:
            if profile.dark_matter_rate >= threshold_rate:
                high_risk.append({
                    "drg_code": profile.drg_code,
                    "drg_name": profile.drg_name,
                    "dark_matter_rate": profile.dark_matter_rate,
                    "dark_matter_amount": profile.dark_matter_amount,
                    "patient_count": profile.patient_count,
                    "departments": profile.departments,
                    "top_reasons": profile.top_deduction_reasons,
                })

        high_risk.sort(key=lambda x: x["dark_matter_rate"], reverse=True)
        return high_risk
