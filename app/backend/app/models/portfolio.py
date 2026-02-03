from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class SegmentType(str, Enum):
    PRIME = "Prime"
    NEAR_PRIME = "Near-Prime"  
    SUBPRIME = "Subprime"

class RegionType(str, Enum):
    GAUTENG = "Gauteng"
    WESTERN_CAPE = "Western Cape"
    KZN = "KZN"

class PortfolioRecord(BaseModel):
    policy_id: str
    segment: SegmentType
    exposure: float = Field(gt=0)
    default_flag: int = Field(ge=0, le=1)
    recovery_rate: float = Field(ge=0, le=1)
    interest_rate: float = Field(gt=0)
    origination_date: datetime
    region: RegionType
    months_on_book: int = Field(ge=0)
    lgd: float = Field(ge=0, le=1)
    loss_amount: float = Field(ge=0)
    year: int

class PortfolioSummary(BaseModel):
    total_exposure: float
    total_policies: int
    overall_default_rate: float
    average_lgd: float
    expected_loss: float
    last_updated: datetime

class SegmentSummary(BaseModel):
    segment: SegmentType
    exposure_total: float
    exposure_mean: float
    policy_count: int
    default_rate: float
    avg_lgd: float
    expected_loss: float
    el_percentage: float

class RiskMetrics(BaseModel):
    pd_base: float
    lgd_base: float  
    ead_base: float
    expected_loss: float
    var_99: float
    tvar_99: float
    last_calculated: datetime

class ScenarioRequest(BaseModel):
    name: str
    pd_multiplier: float = Field(gt=0)
    lgd_multiplier: float = Field(gt=0)
    
class ScenarioResult(BaseModel):
    scenario_name: str
    pd_stressed: float
    lgd_stressed: float
    expected_loss: float
    el_change_percent: float
    
class MonteCarloRequest(BaseModel):
    n_simulations: int = Field(default=10000, ge=1000, le=100000)
    confidence_level: float = Field(default=0.99, gt=0, lt=1)

class MonteCarloResult(BaseModel):
    simulations_run: int
    confidence_level: float
    var: float
    tvar: float
    mean_loss: float
    std_loss: float
    simulation_time: float
