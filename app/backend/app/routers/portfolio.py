from fastapi import APIRouter, HTTPException, Query
from typing import List
from ..models.portfolio import PortfolioSummary, SegmentSummary, RiskMetrics
from ..services.portfolio_service import PortfolioService

router = APIRouter()
portfolio_service = PortfolioService()

@router.get("/summary", response_model=PortfolioSummary)
async def get_portfolio_summary(refresh: bool = Query(False, description="Force data refresh")):
    """Get overall portfolio summary metrics"""
    try:
        return portfolio_service.get_portfolio_summary(refresh=refresh)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving portfolio summary: {str(e)}")

@router.get("/segments", response_model=List[SegmentSummary])
async def get_segment_analysis(refresh: bool = Query(False, description="Force data refresh")):
    """Get detailed analysis by segment"""
    try:
        return portfolio_service.get_segment_analysis(refresh=refresh)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving segment analysis: {str(e)}")

@router.get("/risk-metrics", response_model=RiskMetrics) 
async def get_risk_metrics(refresh: bool = Query(False, description="Force data refresh")):
    """Get base risk metrics (PD, LGD, EAD)"""
    try:
        return portfolio_service.get_risk_metrics(refresh=refresh)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving risk metrics: {str(e)}")

@router.post("/refresh")
async def refresh_data():
    """Force refresh of portfolio data"""
    try:
        summary = portfolio_service.get_portfolio_summary(refresh=True)
        return {"message": "Data refreshed successfully", "timestamp": summary.last_updated}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error refreshing data: {str(e)}")
