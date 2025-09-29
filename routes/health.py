from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from core import storage, analysis
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

class AnalysisRequest(BaseModel):
    portfolio_id: str = "default"
    analysis_type: str = "summary"  # summary, risk, allocation, performance

@router.post("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok", "message": "API is running"}
