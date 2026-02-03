from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any
from ..models.portfolio import MonteCarloRequest, MonteCarloResult
from ..services.portfolio_service import PortfolioService

router = APIRouter()
portfolio_service = PortfolioService()

@router.post("/monte-carlo", response_model=MonteCarloResult)
async def run_monte_carlo_simulation(request: MonteCarloRequest):
    """Run Monte Carlo loss simulation for VaR/TVaR calculation"""
    try:
        return portfolio_service.run_monte_carlo_simulation(
            n_sims=request.n_simulations,
            confidence=request.confidence_level
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running Monte Carlo simulation: {str(e)}")

@router.get("/loss-distribution")
async def get_loss_distribution(
    n_sims: int = Query(10000, ge=1000, le=100000, description="Number of simulations")
):
    """Get loss distribution data for visualization"""
    try:
        return portfolio_service.get_loss_distribution_data(n_sims=n_sims)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating loss distribution: {str(e)}")

@router.get("/quick-metrics")
async def get_quick_risk_metrics():
    """Get quick risk metrics for dashboard (cached)"""
    try:
        # Get portfolio summary and risk metrics
        portfolio_summary = portfolio_service.get_portfolio_summary()
        risk_metrics = portfolio_service.get_risk_metrics()
        
        # Run quick Monte Carlo (reduced simulations for speed)
        mc_result = portfolio_service.run_monte_carlo_simulation(n_sims=5000, confidence=0.99)
        
        return {
            "portfolio": {
                "total_exposure": portfolio_summary.total_exposure,
                "total_policies": portfolio_summary.total_policies,
                "default_rate": portfolio_summary.overall_default_rate,
                "expected_loss": portfolio_summary.expected_loss
            },
            "risk": {
                "pd_base": risk_metrics.pd_base,
                "lgd_base": risk_metrics.lgd_base,
                "var_99": mc_result.var,
                "tvar_99": mc_result.tvar
            },
            "timestamp": portfolio_summary.last_updated
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving quick metrics: {str(e)}")

@router.get("/dashboard-data")
async def get_dashboard_data():
    """Get comprehensive dashboard data"""
    try:
        # Get all key metrics for dashboard
        portfolio_summary = portfolio_service.get_portfolio_summary()
        segments = portfolio_service.get_segment_analysis()
        risk_metrics = portfolio_service.get_risk_metrics()
        
        # Run default scenarios
        from .scenarios import DEFAULT_SCENARIOS
        scenario_results = portfolio_service.run_scenario_analysis(DEFAULT_SCENARIOS)
        
        return {
            "portfolio_summary": portfolio_summary,
            "segment_analysis": segments,
            "risk_metrics": risk_metrics,
            "scenario_results": scenario_results,
            "last_updated": portfolio_summary.last_updated
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving dashboard data: {str(e)}")
