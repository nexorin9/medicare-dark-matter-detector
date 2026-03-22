#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - Configuration Management
配置管理模块
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

import yaml


@dataclass
class AnalysisConfig:
    """分析配置"""
    threshold_dark_matter_rate: float = 0.15
    threshold_high_risk_deduction: float = 50000


@dataclass
class OutputConfig:
    """输出配置"""
    formats: List[str] = field(default_factory=lambda: ["console", "html", "markdown", "excel"])
    chart_style: str = "seaborn"


@dataclass
class APIConfig:
    """API配置"""
    host: str = "0.0.0.0"
    port: int = 8000


@dataclass
class AppConfig:
    """应用配置"""
    analysis: AnalysisConfig = field(default_factory=AnalysisConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    api: APIConfig = field(default_factory=APIConfig)


def load_config(path: str) -> AppConfig:
    """从 YAML 文件加载配置"""
    config_path = Path(path)
    if not config_path.exists():
        return get_default_config()

    with open(config_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not data:
        return get_default_config()

    analysis_data = data.get("analysis", {})
    output_data = data.get("output", {})
    api_data = data.get("api", {})

    analysis = AnalysisConfig(
        threshold_dark_matter_rate=analysis_data.get("threshold_dark_matter_rate", 0.15),
        threshold_high_risk_deduction=analysis_data.get("threshold_high_risk_deduction", 50000),
    )

    output = OutputConfig(
        formats=output_data.get("formats", ["console", "html", "markdown", "excel"]),
        chart_style=output_data.get("chart_style", "seaborn"),
    )

    api = APIConfig(
        host=api_data.get("host", "0.0.0.0"),
        port=api_data.get("port", 8000),
    )

    return AppConfig(analysis=analysis, output=output, api=api)


def save_config(config: AppConfig, path: str) -> None:
    """保存配置到 YAML 文件"""
    data = {
        "analysis": {
            "threshold_dark_matter_rate": config.analysis.threshold_dark_matter_rate,
            "threshold_high_risk_deduction": config.analysis.threshold_high_risk_deduction,
        },
        "output": {
            "formats": config.output.formats,
            "chart_style": config.output.chart_style,
        },
        "api": {
            "host": config.api.host,
            "port": config.api.port,
        },
    }

    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, default_flow_style=False)


def get_default_config() -> AppConfig:
    """返回默认配置"""
    return AppConfig()
