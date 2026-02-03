from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from ..models.portfolio import ScenarioRequest, ScenarioResult
from ..services.portfolio_service import PortfolioService

router = APIRouter()
portfolio_service = PortfolioService()

# Predefined stress scenarios from notebooks
DEFAULT_SCENARIOS = {
    "Base": {"pd_mult": 1.0, "lgd_mult": 1.0},
    "Mild_Stress_PD": {"pd_mult": 1.2, "lgd_mult": 1.0},
    "Mild_Stress_LGD": {"pd_mult": 1.0, "lgd_mult": 1.1},
    "Severe_Stress": {"pd_mult": 1.3, "lgd_mult": 1.2}
}

@router.get("/default", response_model=List[ScenarioResult])
async def run_default_scenarios():
    """Run predefined stress test scenarios"""
    try:
        return portfolio_service.run_scenario_analysis(DEFAULT_SCENARIOS)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running scenarios: {str(e)}")

@router.post("/custom", response_model=List[ScenarioResult])
async def run_custom_scenarios(scenarios: Dict[str, Dict[str, float]]):
    """Run custom stress test scenarios
    
    Expected format:
    {
        "Custom_Scenario_1": {"pd_mult": 1.5, "lgd_mult": 1.3},
        "Custom_Scenario_2": {"pd_mult": 1.1, "lgd_mult": 1.0}
    }
    """
    try:
        # Validate scenario parameters
        for name, params in scenarios.items():
            if "pd_mult" not in params or "lgd_mult" not in params:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Scenario '{name}' missing required parameters: pd_mult, lgd_mult"
                )
            if params["pd_mult"] <= 0 or params["lgd_mult"] <= 0:
                raise HTTPException(
                    status_code=400,
                    detail=f"Scenario '{name}' multipliers must be positive"
                )
        
        return portfolio_service.run_scenario_analysis(scenarios)
    except HTTPException:
        raise
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running custom scenarios: {str(e)}")

@router.post("/single", response_model=ScenarioResult)
async def run_single_scenario(scenario: ScenarioRequest):
    """Run a single stress test scenario"""
    try:
        scenarios = {scenario.name: {"pd_mult": scenario.pd_multiplier, "lgd_mult": scenario.lgd_multiplier}}
        results = portfolio_service.run_scenario_analysis(scenarios)
        return results[0] if results else None
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running scenario: {str(e)}")

@router.get("/templates")
async def get_scenario_templates():
    """Get predefined scenario templates for the frontend"""
    return {
        "templates": DEFAULT_SCENARIOS,
        "descriptions": {
            "Base": "Normal economic conditions with no stress",
            "Mild_Stress_PD": "20% increase in default probability - mild economic downturn",
            "Mild_Stress_LGD": "10% increase in loss given default - declining collateral values",
            "Severe_Stress": "30% PD increase + 20% LGD increase - severe economic crisis"
        }
    }
