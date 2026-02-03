import pandas as pd
import numpy as np
from typing import List, Dict, Any
from datetime import datetime
import os
from ..core.config import settings
from ..models.portfolio import (
    PortfolioSummary, SegmentSummary, RiskMetrics, 
    ScenarioResult, MonteCarloResult
)

class PortfolioService:
    def __init__(self):
        self.data_path = os.path.join(settings.DATA_PATH, settings.PORTFOLIO_FILE)
        self._df = None
        self._last_loaded = None
        
    def _load_data(self, force_reload=False):
        """Load portfolio data with caching"""
        if self._df is None or force_reload or self._needs_refresh():
            try:
                self._df = pd.read_csv(self.data_path, parse_dates=["origination_date"])
                self._last_loaded = datetime.now()
            except FileNotFoundError:
                raise FileNotFoundError(f"Portfolio data not found at {self.data_path}")
        return self._df
    
    def _needs_refresh(self) -> bool:
        """Check if data needs refresh (every 5 minutes)"""
        if self._last_loaded is None:
            return True
        return (datetime.now() - self._last_loaded).seconds > 300
    
    def get_portfolio_summary(self, refresh=False) -> PortfolioSummary:
        """Get overall portfolio summary metrics"""
        df = self._load_data(refresh)
        
        return PortfolioSummary(
            total_exposure=float(df.exposure.sum()),
            total_policies=len(df),
            overall_default_rate=float(df.default_flag.mean()),
            average_lgd=float(df[df.default_flag == 1].lgd.mean()) if df.default_flag.sum() > 0 else 0.0,
            expected_loss=float(df.loss_amount.sum()),
            last_updated=self._last_loaded or datetime.now()
        )
    
    def get_segment_analysis(self, refresh=False) -> List[SegmentSummary]:
        """Get detailed analysis by segment"""
        df = self._load_data(refresh)
        
        segment_stats = df.groupby("segment").agg({
            "exposure": ["sum", "mean"],
            "policy_id": "count",
            "default_flag": "mean",
            "lgd": "mean",
            "loss_amount": "sum"
        }).round(4)
        
        total_el = df.loss_amount.sum()
        
        results = []
        for segment in segment_stats.index:
            stats = segment_stats.loc[segment]
            results.append(SegmentSummary(
                segment=segment,
                exposure_total=float(stats[("exposure", "sum")]),
                exposure_mean=float(stats[("exposure", "mean")]),
                policy_count=int(stats[("policy_id", "count")]),
                default_rate=float(stats[("default_flag", "mean")]),
                avg_lgd=float(stats[("lgd", "mean")]),
                expected_loss=float(stats[("loss_amount", "sum")]),
                el_percentage=float(stats[("loss_amount", "sum")] / total_el * 100)
            ))
        
        return results
    
    def get_risk_metrics(self, refresh=False) -> RiskMetrics:
        """Calculate base risk metrics (PD, LGD, EAD)"""
        df = self._load_data(refresh)
        
        pd_base = df.default_flag.mean()
        lgd_base = df[df.default_flag == 1].lgd.mean() if df.default_flag.sum() > 0 else 0.0
        ead_base = df.exposure.mean()
        expected_loss = pd_base * lgd_base * ead_base
        
        return RiskMetrics(
            pd_base=float(pd_base),
            lgd_base=float(lgd_base),
            ead_base=float(ead_base),
            expected_loss=float(expected_loss),
            var_99=0.0,  # Will be calculated by Monte Carlo
            tvar_99=0.0,
            last_calculated=datetime.now()
        )
    
    def run_scenario_analysis(self, scenarios: Dict[str, Dict[str, float]]) -> List[ScenarioResult]:
        """Run stress testing scenarios"""
        df = self._load_data()
        
        # Base metrics
        pd_base = df.default_flag.mean()
        lgd_base = df[df.default_flag == 1].lgd.mean() if df.default_flag.sum() > 0 else 0.0
        ead_base = df.exposure.mean()
        base_el = pd_base * lgd_base * ead_base
        
        results = []
        for name, params in scenarios.items():
            pd_stressed = pd_base * params["pd_mult"]
            lgd_stressed = lgd_base * params["lgd_mult"]
            el_stressed = pd_stressed * lgd_stressed * ead_base
            
            results.append(ScenarioResult(
                scenario_name=name,
                pd_stressed=float(pd_stressed),
                lgd_stressed=float(lgd_stressed), 
                expected_loss=float(el_stressed),
                el_change_percent=float((el_stressed / base_el - 1) * 100) if base_el > 0 else 0.0
            ))
        
        return results
    
    def run_monte_carlo_simulation(self, n_sims=10000, confidence=0.99) -> MonteCarloResult:
        """Run Monte Carlo loss simulation"""
        start_time = datetime.now()
        df = self._load_data()
        
        pd_rate = df.default_flag.mean()
        lgd = df[df.default_flag == 1].lgd.mean() if df.default_flag.sum() > 0 else 0.0
        ead = df.exposure.values
        
        losses = []
        for _ in range(n_sims):
            defaults = np.random.binomial(1, pd_rate, size=len(ead))
            losses.append(np.sum(defaults * lgd * ead))
        
        losses = np.array(losses)
        var = np.quantile(losses, confidence)
        tvar = losses[losses >= var].mean()
        
        simulation_time = (datetime.now() - start_time).total_seconds()
        
        return MonteCarloResult(
            simulations_run=n_sims,
            confidence_level=confidence,
            var=float(var),
            tvar=float(tvar),
            mean_loss=float(losses.mean()),
            std_loss=float(losses.std()),
            simulation_time=simulation_time
        )
    
    def get_loss_distribution_data(self, n_sims=10000) -> Dict[str, Any]:
        """Generate loss distribution for visualization"""
        df = self._load_data()
        
        pd_rate = df.default_flag.mean()
        lgd = df[df.default_flag == 1].lgd.mean() if df.default_flag.sum() > 0 else 0.0
        ead = df.exposure.values
        
        losses = []
        for _ in range(n_sims):
            defaults = np.random.binomial(1, pd_rate, size=len(ead))
            losses.append(np.sum(defaults * lgd * ead))
        
        losses = np.array(losses)
        
        # Create histogram data
        hist, bins = np.histogram(losses, bins=50)
        
        return {
            "losses": losses.tolist(),
            "histogram": {
                "counts": hist.tolist(),
                "bins": bins.tolist()
            },
            "var_99": float(np.quantile(losses, 0.99)),
            "tvar_99": float(losses[losses >= np.quantile(losses, 0.99)].mean()),
            "mean": float(losses.mean()),
            "std": float(losses.std())
        }
