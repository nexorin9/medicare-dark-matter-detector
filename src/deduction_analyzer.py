#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Deduction Reason Analyzer
扣款原因分析器
"""
import re
from dataclasses import dataclass, field
from typing import Dict, List

import pandas as pd


@dataclass
class DeductionReason:
    """扣款原因统计"""
    reason_type: str
    total_amount: float
    record_count: int
    percentage: float  # 占总暗物质的百分比
    affected_entities: List[str] = field(default_factory=list)


class DeductionAnalyzer:
    """扣款原因分析器"""

    # 扣款原因标准化映射
    REASON_MAPPING = {
        "编码错误": ["编码错误", "代码错误", "诊断编码错误", "手术编码错误", "编码有误"],
        "低算": ["低算", "费率低", "点数低", "分值偏低", "计算错误"],
        "过度医疗": ["过度医疗", "过度检查", "过度用药", "过度治疗", "不必要的检查"],
        "材料费超限": ["材料费超限", "耗材超限", "材料超标", "高值耗材"],
        "检查项目不符": ["检查项目不符", "检查不符", "项目不符"],
        "药品适应症不符": ["药品适应症不符", "适应症不符", "用药不符"],
        "操作时间不符": ["操作时间不符", "时间不符", "操作超时"],
        "其他": [],
    }

    def __init__(self, df: pd.DataFrame):
        self.df = df
        self._total_dark_matter = float(df["theoretical_income"].sum() - df["actual_income"].sum())

    def _normalize_reason(self, reason_text: str) -> str:
        """标准化扣款原因文本"""
        if not reason_text or reason_text == "无扣款" or pd.isna(reason_text):
            return "其他"

        reason_text = str(reason_text).strip()

        for standard_reason, keywords in self.REASON_MAPPING.items():
            for keyword in keywords:
                if keyword in reason_text:
                    return standard_reason

        # 检查是否包含任何已知关键词
        all_keywords = []
        for reason, keywords in self.REASON_MAPPING.items():
            all_keywords.extend(keywords)

        for keyword in all_keywords:
            if keyword in reason_text:
                return "其他"

        return "其他"

    def parse_deduction_reasons(self) -> List[Dict]:
        """解析扣款原因，返回每条记录的原因列表"""
        results = []
        for _, row in self.df.iterrows():
            reason_text = str(row.get("deduction_reasons", ""))
            amount = float(row.get("deduction_amount", 0))

            if reason_text and reason_text != "无扣款" and amount > 0:
                reasons = [r.strip() for r in reason_text.split(";") if r.strip()]
                for reason in reasons:
                    normalized = self._normalize_reason(reason)
                    results.append({
                        "original_reason": reason,
                        "normalized_reason": normalized,
                        "amount": amount / len(reasons),  # 分摊到每个原因
                        "dept_id": row.get("dept_id"),
                        "dept_name": row.get("dept_name"),
                        "drg_code": row.get("drg_code"),
                        "month": row.get("month"),
                    })
        return results

    def get_reason_distribution(self) -> List[DeductionReason]:
        """返回扣款原因的分布"""
        parsed = self.parse_deduction_reasons()

        reason_stats = {}
        for item in parsed:
            reason = item["normalized_reason"]
            if reason not in reason_stats:
                reason_stats[reason] = {
                    "total_amount": 0.0,
                    "record_count": 0,
                    "affected_entities": set(),
                }
            reason_stats[reason]["total_amount"] += item["amount"]
            reason_stats[reason]["record_count"] += 1
            if item["dept_name"]:
                reason_stats[reason]["affected_entities"].add(item["dept_name"])

        results = []
        for reason, stats in reason_stats.items():
            percentage = stats["total_amount"] / self._total_dark_matter if self._total_dark_matter > 0 else 0
            results.append(DeductionReason(
                reason_type=reason,
                total_amount=stats["total_amount"],
                record_count=stats["record_count"],
                percentage=percentage,
                affected_entities=list(stats["affected_entities"]),
            ))

        # 按金额降序排序
        results.sort(key=lambda x: x.total_amount, reverse=True)
        return results

    def get_reason_by_department(self, dept_name: str) -> List[DeductionReason]:
        """返回指定科室的扣款原因分布"""
        dept_df = self.df[self.df["dept_name"] == dept_name]
        if len(dept_df) == 0:
            return []

        dept_total_dark = float(dept_df["theoretical_income"].sum() - dept_df["actual_income"].sum())

        # 复用总体分析方法，但只统计该科室
        parsed = self.parse_deduction_reasons()
        dept_parsed = [p for p in parsed if p.get("dept_name") == dept_name]

        reason_stats = {}
        for item in dept_parsed:
            reason = item["normalized_reason"]
            if reason not in reason_stats:
                reason_stats[reason] = {"total_amount": 0.0, "record_count": 0}
            reason_stats[reason]["total_amount"] += item["amount"]
            reason_stats[reason]["record_count"] += 1

        results = []
        for reason, stats in reason_stats.items():
            percentage = stats["total_amount"] / dept_total_dark if dept_total_dark > 0 else 0
            results.append(DeductionReason(
                reason_type=reason,
                total_amount=stats["total_amount"],
                record_count=stats["record_count"],
                percentage=percentage,
                affected_entities=[dept_name],
            ))

        results.sort(key=lambda x: x.total_amount, reverse=True)
        return results

    def identify_anomalous_reasons(self) -> List[Dict]:
        """识别异常扣款原因（占比显著高于平均）"""
        reasons = self.get_reason_distribution()
        if not reasons:
            return []

        avg_percentage = 1.0 / len(reasons)  # 平均占比
        anomalous = []

        for reason in reasons:
            if reason.percentage > avg_percentage * 2:  # 超过平均2倍视为异常
                anomalous.append({
                    "reason_type": reason.reason_type,
                    "percentage": reason.percentage,
                    "total_amount": reason.total_amount,
                    "avg_percentage": avg_percentage,
                    "deviation": reason.percentage - avg_percentage,
                    "affected_entities": reason.affected_entities,
                })

        return anomalous

    def get_reason_trend_by_month(self) -> List[Dict]:
        """返回各月扣款原因趋势"""
        parsed = self.parse_deduction_reasons()

        monthly_reason = {}
        for item in parsed:
            month = item["month"]
            reason = item["normalized_reason"]
            if month not in monthly_reason:
                monthly_reason[month] = {}
            if reason not in monthly_reason[month]:
                monthly_reason[month][reason] = 0.0
            monthly_reason[month][reason] += item["amount"]

        results = []
        for month in sorted(monthly_reason.keys()):
            month_data = {"month": str(month)}
            for reason, amount in monthly_reason[month].items():
                month_data[reason] = amount
            results.append(month_data)

        return results
