#!/usr/bin/env python3
"""
Medicare Dark Matter Detector - API Server
FastAPI 服务器
"""
from typing import Optional
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from src.data_loader import SettlementDataLoader
from src.dark_matter_engine import DarkMatterEngine
from src.dept_analyzer import DepartmentAnalyzer
from src.drg_analyzer import DRGAnalyzer
from src.recommendations import generate_overall_recommendations, generate_dept_recommendations, generate_drg_recommendations
from src.config import load_config, get_default_config

app = FastAPI(
    title="Medicare Dark Matter Detector API",
    description="医保暗物质探测仪 API",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局状态
_config = get_default_config()
_analysis_results = {}


@app.get("/")
def root():
    """API 根路径"""
    return {
        "name": "Medicare Dark Matter Detector API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/api/v1/health")
def health():
    """健康检查"""
    return {"status": "ok"}


@app.post("/api/v1/analyze")
async def analyze(file: UploadFile = File(...)):
    """上传结算数据并分析"""
    try:
        contents = await file.read()

        # 保存到临时文件
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        # 加载数据
        loader = SettlementDataLoader()
        loader.load_csv(tmp_path)

        # 分析
        engine = DarkMatterEngine(loader.get_data())
        results = engine.get_all_results()

        # 存储结果（简化版，实际应该用Redis或数据库）
        import uuid
        report_id = str(uuid.uuid4())[:8]
        _analysis_results[report_id] = results

        return {
            "report_id": report_id,
            "summary": {
                "total_records": results["overall"]["total_records"],
                "total_dark_matter": results["overall"]["total_dark_matter"],
                "dark_matter_rate": results["overall"]["dark_matter_rate"],
                "num_departments": results["overall"]["num_departments"],
            }
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/v1/report/{report_id}")
def get_report(report_id: str):
    """获取指定报告的详细内容"""
    if report_id not in _analysis_results:
        raise HTTPException(status_code=404, detail="报告不存在")

    return _analysis_results[report_id]


@app.get("/api/v1/departments")
def get_departments():
    """获取科室排名列表"""
    if not _analysis_results:
        raise HTTPException(status_code=404, detail="请先调用 /api/v1/analyze 上传数据")

    results = list(_analysis_results.values())[-1]  # 取最新结果
    return {
        "departments": results.get("departments", [])[:15],
        "total_count": len(results.get("departments", [])),
    }


@app.get("/api/v1/drgs")
def get_drgs():
    """获取 DRG 分析列表"""
    if not _analysis_results:
        raise HTTPException(status_code=404, detail="请先调用 /api/v1/analyze 上传数据")

    results = list(_analysis_results.values())[-1]
    return {
        "drgs": results.get("drgs", [])[:20],
        "total_count": len(results.get("drgs", [])),
    }


@app.get("/api/v1/trends")
def get_trends():
    """获取月度趋势数据"""
    if not _analysis_results:
        raise HTTPException(status_code=404, detail="请先调用 /api/v1/analyze 上传数据")

    results = list(_analysis_results.values())[-1]
    return {"monthly": results.get("monthly", [])}


from pydantic import BaseModel


class RecommendationsRequest(BaseModel):
    """整改建议请求参数"""
    report_id: Optional[str] = None
    dept_name: Optional[str] = None
    drg_code: Optional[str] = None


@app.post("/api/v1/recommendations")
def get_recommendations(request: RecommendationsRequest):
    """获取整改建议（可针对特定科室或DRG）"""
    if not _analysis_results:
        raise HTTPException(status_code=404, detail="请先调用 /api/v1/analyze 上传数据")

    # 获取指定报告或最新报告
    if request.report_id:
        if request.report_id not in _analysis_results:
            raise HTTPException(status_code=404, detail="报告不存在")
        results = _analysis_results[request.report_id]
    else:
        results = list(_analysis_results.values())[-1]

    # 根据参数返回对应级别的建议
    if request.dept_name:
        recommendations = generate_dept_recommendations(results, request.dept_name)
        return {"type": "department", "dept_name": request.dept_name, "recommendations": recommendations}
    elif request.drg_code:
        recommendations = generate_drg_recommendations(results, request.drg_code)
        return {"type": "drg", "drg_code": request.drg_code, "recommendations": recommendations}
    else:
        recommendations = generate_overall_recommendations(results)
        return {"type": "overall", "recommendations": recommendations}


def run_server(host: str = "0.0.0.0", port: int = 8000):
    """运行 API 服务器"""
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run_server()
