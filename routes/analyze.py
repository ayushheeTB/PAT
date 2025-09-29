from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from core import storage, analysis
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

class AnalysisRequest(BaseModel):
    portfolio_id: str = "default"
    analysis_type: str = "summary"  # summary, risk, allocation, performance

@router.post("/analyze")
async def analyze_portfolio(request: AnalysisRequest):
    """Perform specific types of portfolio analysis"""
    try:
        portfolio_id = request.portfolio_id

        if portfolio_id not in storage.portfolio_storage:
            raise HTTPException(status_code=404, detail="Portfolio not found")

        portfolio_data = storage.portfolio_storage[portfolio_id]
        df = portfolio_data.get("dataframe")
        metrics = portfolio_data.get("metrics", {})

        if request.analysis_type == "summary":
            analysis_result = analysis.generate_summary(metrics)
        elif request.analysis_type == "risk":
            analysis_result = analysis.generate_risk_analysis(df, metrics)
        elif request.analysis_type == "allocation":
            analysis_result = analysis.generate_allocation_analysis(df, metrics)
        elif request.analysis_type == "performance":
            analysis_result = {"type": "performance", "note": "Historical data not implemented yet"}
        else:
            raise HTTPException(status_code=400, detail="Invalid analysis type")

        return {"status": "success", "analysis": analysis_result}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")
