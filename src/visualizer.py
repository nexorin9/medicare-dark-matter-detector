#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Visualizer
可视化模块
"""
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")  # 非交互式后端
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# 设置中文字体
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "WenQuanYi Micro Hei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False


class DarkMatterCharts:
    """暗物质可视化图表生成器"""

    def __init__(self, results: Dict, df=None):
        self.results = results
        self.df = df  # 原始数据DataFrame，用于plot_drg_distribution
        self.overall = results.get("overall", {})
        self.departments = results.get("departments", [])
        self.drgs = results.get("drgs", [])
        self.monthly = results.get("monthly", [])

    def _format_currency(self, amount: float) -> str:
        """格式化货币"""
        if abs(amount) >= 10000:
            return f"¥{amount / 10000:.1f}万"
        return f"¥{amount:,.0f}"

    def plot_dark_matter_overview(self, output_path: Path) -> None:
        """生成总体概览图"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        # 左侧：暗物质占比环形图
        dark_matter = self.overall.get("total_dark_matter", 0)
        actual = self.overall.get("total_actual_income", 0)

        ax1 = axes[0]
        sizes = [actual, dark_matter]
        labels = [f"实际收入\n{self._format_currency(actual)}", f"暗物质\n{self._format_currency(dark_matter)}"]
        colors = ["#2ecc71", "#e74c3c"]
        explode = (0, 0.1)

        wedges, texts, autotexts = ax1.pie(
            sizes,
            explode=explode,
            labels=labels,
            colors=colors,
            autopct="%1.1f%%",
            startangle=90,
            textprops={"fontsize": 11},
        )
        ax1.set_title("医保结算收入构成", fontsize=14, fontweight="bold")

        # 右侧：Top 10 科室暗物质率
        ax2 = axes[1]
        top_depts = self.departments[:10]

        if top_depts:
            names = [d.get("entity_name", "")[:8] for d in top_depts]
            rates = [d.get("dark_matter_rate", 0) * 100 for d in top_depts]
            amounts = [d.get("dark_matter_amount", 0) / 10000 for d in top_depts]

            x = np.arange(len(names))
            width = 0.6

            bars = ax2.barh(x, rates, width, color="#e74c3c", alpha=0.8)
            ax2.set_yticks(x)
            ax2.set_yticklabels(names, fontsize=10)
            ax2.set_xlabel("暗物质率 (%)", fontsize=11)
            ax2.set_title("Top 10 科室暗物质率", fontsize=14, fontweight="bold")
            ax2.invert_yaxis()

            # 在柱上标注金额
            for i, (bar, amt) in enumerate(zip(bars, amounts)):
                ax2.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                        f"¥{amt:.1f}万", va="center", fontsize=9, color="#333")

            ax2.set_xlim(0, max(rates) * 1.3)

        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()

    def plot_department_comparison(self, output_path: Path) -> None:
        """生成科室对比图"""
        if not self.departments:
            return

        fig, ax = plt.subplots(figsize=(12, 8))

        # 按暗物质率排序
        sorted_depts = sorted(self.departments, key=lambda x: x.get("dark_matter_rate", 0), reverse=True)[:20]

        names = [d.get("entity_name", "")[:10] for d in sorted_depts]
        rates = [d.get("dark_matter_rate", 0) * 100 for d in sorted_depts]
        overall_rate = self.overall.get("dark_matter_rate", 0) * 100

        y = np.arange(len(names))
        bars = ax.barh(y, rates, color="#e74c3c", alpha=0.85)

        # 标注平均线
        ax.axvline(x=overall_rate, color="#3498db", linestyle="--", linewidth=2, label=f"全院平均 ({overall_rate:.1f}%)")

        ax.set_yticks(y)
        ax.set_yticklabels(names, fontsize=10)
        ax.set_xlabel("暗物质率 (%)", fontsize=12)
        ax.set_title("科室暗物质率排名", fontsize=14, fontweight="bold")
        ax.legend(loc="lower right")
        ax.invert_yaxis()

        # 标注数值
        for bar in bars:
            width = bar.get_width()
            ax.text(width + 0.3, bar.get_y() + bar.get_height() / 2,
                   f"{width:.1f}%", va="center", fontsize=9)

        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()

    def plot_drg_distribution(self, output_path: Path) -> None:
        """生成DRG暗物质率分布图（散点图/热力图）"""
        if not self.drgs:
            return

        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        # 左图：DRG暗物质率散点图
        ax1 = axes[0]
        drg_names = [d.get("entity_name", "")[:6] for d in self.drgs]
        rates = [d.get("dark_matter_rate", 0) * 100 for d in self.drgs]
        amounts = [d.get("dark_matter_amount", 0) / 10000 for d in self.drgs]

        # 按暗物质率排序
        sorted_data = sorted(zip(rates, drg_names, amounts), key=lambda x: x[0], reverse=True)
        rates_sorted = [x[0] for x in sorted_data]
        drg_names_sorted = [x[1] for x in sorted_data]
        amounts_sorted = [x[2] for x in sorted_data]

        # 散点图 - x轴为DRG排名，y轴为暗物质率，点大小代表金额
        x_pos = np.arange(len(drg_names_sorted))
        scatter = ax1.scatter(x_pos, rates_sorted, s=np.array(amounts_sorted) * 2 + 10,
                              c=rates_sorted, cmap="Reds", alpha=0.7, edgecolors="darkred")
        ax1.set_xlabel("DRG排名", fontsize=11)
        ax1.set_ylabel("暗物质率 (%)", fontsize=11)
        ax1.set_title("DRG暗物质率分布（散点图）", fontsize=14, fontweight="bold")
        ax1.grid(alpha=0.3)
        plt.colorbar(scatter, ax=ax1, label="暗物质率 (%)")

        # 右图：热力图形式的DRG分组统计
        ax2 = axes[1]
        # 将DRG按暗物质率区间分组统计
        rate_bins = [0, 10, 12, 14, 16, 18, 20, 100]
        bin_labels = ["<10%", "10-12%", "12-14%", "14-16%", "16-18%", "18-20%", ">20%"]
        hist, _ = np.histogram(rates, bins=rate_bins)

        colors = plt.cm.Reds(np.linspace(0.3, 1.0, len(hist)))
        bars = ax2.bar(bin_labels, hist, color=colors, edgecolor="darkred")
        ax2.set_xlabel("暗物质率区间", fontsize=11)
        ax2.set_ylabel("DRG数量", fontsize=11)
        ax2.set_title("DRG暗物质率分布（直方图）", fontsize=14, fontweight="bold")
        ax2.tick_params(axis="x", rotation=30)

        # 在柱上标注数量
        for bar, count in zip(bars, hist):
            ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                    str(count), ha="center", fontsize=10, fontweight="bold")

        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()

    def plot_monthly_trend(self, output_path: Path) -> None:
        """生成月度趋势图"""
        if not self.monthly:
            return

        fig, axes = plt.subplots(2, 1, figsize=(12, 10))

        months = [m.get("month", "")[-5:] for m in self.monthly]  # 取 MM 部分
        dark_matter = [m.get("dark_matter_amount", 0) / 10000 for m in self.monthly]
        rates = [m.get("dark_matter_rate", 0) * 100 for m in self.monthly]
        theoretical = [m.get("theoretical_income", 0) / 10000 for m in self.monthly]
        actual = [m.get("actual_income", 0) / 10000 for m in self.monthly]

        x = np.arange(len(months))

        # 上图：金额趋势
        ax1 = axes[0]
        ax1.bar(x, theoretical, label="理论收入", color="#3498db", alpha=0.7)
        ax1.bar(x, actual, label="实际收入", color="#2ecc71", alpha=0.7)
        ax1.set_xticks(x)
        ax1.set_xticklabels(months)
        ax1.set_ylabel("金额 (万元)", fontsize=11)
        ax1.set_title("月度收入趋势", fontsize=14, fontweight="bold")
        ax1.legend()
        ax1.grid(axis="y", alpha=0.3)

        # 下图：暗物质率趋势
        ax2 = axes[1]
        ax2.plot(x, rates, marker="o", linewidth=2, color="#e74c3c", markersize=8)
        ax2.fill_between(x, rates, alpha=0.3, color="#e74c3c")
        ax2.set_xticks(x)
        ax2.set_xticklabels(months)
        ax2.set_ylabel("暗物质率 (%)", fontsize=11)
        ax2.set_title("月度暗物质率趋势", fontsize=14, fontweight="bold")
        ax2.grid(alpha=0.3)

        # 标注数值
        for i, rate in enumerate(rates):
            ax2.text(i, rate + 0.3, f"{rate:.1f}%", ha="center", fontsize=9)

        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()

    def plot_deduction_reasons(self, output_path: Path) -> None:
        """生成扣款原因分布图（堆叠柱状图）"""
        if self.df is None:
            # 如果没有原始DataFrame，使用默认数据生成示意
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, "扣款原因分布图\n(需要原始数据)", ha="center", va="center", fontsize=14)
            ax.axis("off")
            plt.savefig(output_path, dpi=150, bbox_inches="tight")
            plt.close()
            return

        # 从DataFrame中解析扣款原因
        import pandas as pd
        reason_mapping = {
            "编码错误": ["编码错误", "代码错误", "诊断编码错误", "手术编码错误", "编码有误"],
            "低算": ["低算", "费率低", "点数低", "分值偏低", "计算错误"],
            "过度医疗": ["过度医疗", "过度检查", "过度用药", "过度治疗", "不必要的检查"],
            "材料费超限": ["材料费超限", "耗材超限", "材料超标", "高值耗材"],
            "检查项目不符": ["检查项目不符", "检查不符", "项目不符"],
            "操作时间不符": ["操作时间不符", "时间不符", "操作超时"],
            "其他": [],
        }

        # 统计各原因金额
        reason_totals = {k: 0.0 for k in reason_mapping.keys()}
        total_dark_matter = 0.0

        for _, row in self.df.iterrows():
            deduction = float(row.get("deduction_amount", 0))
            if deduction <= 0:
                continue
            total_dark_matter += deduction
            reason_text = str(row.get("deduction_reasons", ""))

            # 标准化原因
            found_reason = "其他"
            for standard_reason, keywords in reason_mapping.items():
                if standard_reason == "其他":
                    continue
                for keyword in keywords:
                    if keyword in reason_text:
                        found_reason = standard_reason
                        break
                if found_reason != "其他":
                    break

            # 分摊金额（如果多个原因用分号分隔）
            reasons = [r.strip() for r in reason_text.split(";") if r.strip()]
            if reasons:
                reason_totals[found_reason] += deduction / len(reasons)

        # 计算百分比
        reason_percentages = {}
        for reason, amount in reason_totals.items():
            if total_dark_matter > 0:
                reason_percentages[reason] = (amount / total_dark_matter) * 100
            else:
                reason_percentages[reason] = 0

        # 过滤掉为0的原因
        reasons_with_data = [(k, v) for k, v in reason_percentages.items() if v > 0]
        reasons_with_data.sort(key=lambda x: x[1], reverse=True)

        if not reasons_with_data:
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, "无扣款数据", ha="center", va="center", fontsize=14)
            ax.axis("off")
            plt.savefig(output_path, dpi=150, bbox_inches="tight")
            plt.close()
            return

        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        # 左图：饼图
        ax1 = axes[0]
        labels = [f"{r[0]}\n({r[1]:.1f}%)" for r in reasons_with_data]
        sizes = [r[1] for r in reasons_with_data]
        colors = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12", "#9b59b6", "#1abc9c", "#95a5a6"]
        explode = [0.05] * len(sizes)

        wedges, texts, autotexts = ax1.pie(
            sizes, explode=explode, labels=labels, colors=colors[:len(sizes)],
            autopct="%1.1f%%", startangle=90, textprops={"fontsize": 10}
        )
        ax1.set_title("扣款原因分布（饼图）", fontsize=14, fontweight="bold")

        # 右图：水平柱状图
        ax2 = axes[1]
        names = [r[0] for r in reasons_with_data]
        percentages = [r[1] for r in reasons_with_data]
        amounts = [reason_totals.get(r[0], 0) / 10000 for r in reasons_with_data]

        y = np.arange(len(names))
        bars = ax2.barh(y, percentages, color=colors[:len(names)], alpha=0.85)
        ax2.set_yticks(y)
        ax2.set_yticklabels(names, fontsize=11)
        ax2.set_xlabel("占比 (%)", fontsize=11)
        ax2.set_title("扣款原因分布（柱状图）", fontsize=14, fontweight="bold")
        ax2.invert_yaxis()

        # 标注金额
        for bar, amt in zip(bars, amounts):
            ax2.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                    f"¥{amt:.1f}万", va="center", fontsize=10)

        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()
