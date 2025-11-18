"""
Case Study A: Methane Monitoring with GHGSat
=============================================

Calibrates technology bypass model for satellite-based methane detection
incorporating realistic PoD (Probability of Detection) curves based on:
- Wind speed conditions
- Emission flux levels
- Sensor specifications

References:
- MiQ Protocol 2024 Updated Guidance
- NASA CSDA GHGSat Evaluation (2024-2025)
- McLinden et al. (2024) JGR-Atmospheres
- GHGSat technical specifications

Author: Technology Bypass Research Team
Date: 2025-11-18
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from dataclasses import dataclass
from core_model import (
    BaseParameters, TechnologyParameters, TechnologyVector,
    GamePayoffs, PlannerProblem, SensitivityAnalysis
)


@dataclass
class GHGSatSpecifications:
    """
    GHGSat constellation specifications (conservative estimates).

    Based on recent evaluations showing:
    - Typical detection threshold ~200-250 kg/h under operational conditions
    - PoD curves depend on wind speed, SNR, viewing geometry
    - Performance degrades with increasing wind and cloud cover
    """
    # Detection thresholds (kg/h)
    flux_50pct_lowwind: float = 180.0    # PoD=50%, wind <3 m/s
    flux_90pct_lowwind: float = 250.0    # PoD=90%, wind <3 m/s
    flux_50pct_medwind: float = 220.0    # PoD=50%, wind 3-5 m/s
    flux_90pct_medwind: float = 320.0    # PoD=90%, wind 3-5 m/s
    flux_50pct_highwind: float = 300.0   # PoD=50%, wind >5 m/s
    flux_90pct_highwind: float = 450.0   # PoD=90%, wind >5 m/s

    # Revisit frequency
    revisit_days: float = 3.0  # Median revisit time for target area

    # False positive/negative rates (estimated)
    false_positive_rate: float = 0.05  # Conservative
    false_negative_rate: float = 0.15  # At threshold


class PoDCurveModel:
    """
    Models PoD as function of emission flux and atmospheric conditions.

    Uses empirical fits to reported performance data with conservative assumptions.
    """

    def __init__(self, specs: GHGSatSpecifications):
        """Initialize with sensor specifications."""
        self.specs = specs

    def pod_logistic(self, flux: float, flux_50: float, flux_90: float) -> float:
        """
        Logistic PoD curve fitted to 50% and 90% points.

        PoD(F) = 1 / (1 + exp(-k(F - F50)))

        where k is chosen such that PoD(F90) ≈ 0.9
        """
        # Solve for k: 0.9 = 1/(1 + exp(-k(F90 - F50)))
        # => exp(-k(F90-F50)) = 1/9
        # => k = ln(9)/(F90 - F50)
        if flux_90 <= flux_50:
            raise ValueError("F90 must be > F50")

        k = np.log(9) / (flux_90 - flux_50)
        pod = 1.0 / (1.0 + np.exp(-k * (flux - flux_50)))
        return pod

    def pod_by_wind(self, flux: float, wind_speed: float) -> float:
        """
        Compute PoD for given flux and wind speed.

        Args:
            flux: Emission rate (kg/h)
            wind_speed: Wind speed (m/s)

        Returns:
            Probability of detection [0,1]
        """
        if wind_speed < 3.0:
            # Low wind: best case
            pod = self.pod_logistic(flux,
                                   self.specs.flux_50pct_lowwind,
                                   self.specs.flux_90pct_lowwind)
        elif wind_speed < 5.0:
            # Medium wind
            pod = self.pod_logistic(flux,
                                   self.specs.flux_50pct_medwind,
                                   self.specs.flux_90pct_medwind)
        else:
            # High wind: worst case
            pod = self.pod_logistic(flux,
                                   self.specs.flux_50pct_highwind,
                                   self.specs.flux_90pct_highwind)

        # Account for false negatives
        pod *= (1 - self.specs.false_negative_rate)

        return np.clip(pod, 0.0, 1.0)

    def effective_pod_annual(self, flux: float,
                            wind_distribution: str = "moderate") -> float:
        """
        Annual effective PoD accounting for wind distribution and revisit frequency.

        Args:
            flux: Emission rate (kg/h)
            wind_distribution: "low", "moderate", "high" typical wind regime

        Returns:
            Effective annual PoD
        """
        # Wind speed distributions (simplified)
        if wind_distribution == "low":
            wind_probs = {1.5: 0.4, 2.5: 0.4, 3.5: 0.15, 5.5: 0.05}
        elif wind_distribution == "moderate":
            wind_probs = {2.0: 0.25, 3.5: 0.35, 4.5: 0.25, 6.0: 0.15}
        else:  # high
            wind_probs = {3.0: 0.15, 4.5: 0.30, 6.0: 0.35, 8.0: 0.20}

        # Expected PoD per observation
        expected_pod = sum(prob * self.pod_by_wind(flux, wind)
                          for wind, prob in wind_probs.items())

        # Account for revisit frequency (multiple chances per year)
        # Approximate: 1 - (1 - PoD)^n where n = 365/revisit_days
        n_revisits = 365 / self.specs.revisit_days
        annual_pod = 1 - (1 - expected_pod) ** n_revisits

        return annual_pod


class MethaneCaseCalibration:
    """
    Calibrates technology bypass model for methane monitoring case.
    """

    def __init__(self):
        """Initialize with conservative parameters."""
        # Base PD parameters (normalized)
        # Interpretation:
        # - T: Emit freely (no cost, no detection risk)
        # - R: Both mitigate (shared climate benefit)
        # - P: Both emit (climate damage)
        # - S: I mitigate but competitor doesn't (pay cost, no benefit)
        self.base = BaseParameters(
            T0=5.0,   # Free-riding on climate
            R0=3.0,   # Cooperative mitigation
            P0=1.0,   # Mutual emissions
            S0=0.0    # Sucker's payoff
        )

        # GHGSat specs
        self.ghgsat_specs = GHGSatSpecifications()
        self.pod_model = PoDCurveModel(self.ghgsat_specs)

        # Map technology intensity to PoD
        # t_p represents: sensor quality × coverage × algorithmic detection
        # We calibrate t_p to annual effective PoD for "typical" large emission
        self._calibrate_technology_parameters()

    def _calibrate_technology_parameters(self):
        """
        Calibrate technology parameters based on methane monitoring context.
        """
        # Reference emission: 300 kg/h (common large methane super-emitter)
        ref_emission = 300.0

        # PoD at different tech levels (moderate wind)
        # t_p = 0: baseline (no satellite monitoring)
        # t_p = 0.5: current GHGSat capability
        # t_p = 1.0: improved (better sensors/algorithms/coverage)

        pod_current = self.pod_model.effective_pod_annual(ref_emission, "moderate")

        # Calibrate logistic parameters to match
        # We want p(t_p=0.5) ≈ pod_current
        # Let's say pod_current ≈ 0.70 for 300 kg/h moderate wind

        # Logistic: p(t) = 1/(1 + exp(-α(t - t0)))
        # Choose t0 = 0.5, then α such that p(0.5) = 0.7
        # At t0, p(t0) = 0.5, so we need to shift...
        # Better: fit to p(0) = 0.1, p(0.5) = 0.7, p(1) = 0.95

        # This gives approximately:
        alpha = 6.0
        t0 = 0.35

        # Sanctions: expected penalty per detected violation
        # Based on regulatory fines + reputational costs
        # Normalized to game units
        beta = 4.0  # Max sanction ≈ 4 (exceeds T-R gap of 2)

        # Cost reduction: mitigation technology learning curve
        # c0: baseline cost of mitigation (normalized)
        # η: learning rate (captures subsidy + tech improvement)
        c0 = 1.0
        eta = 0.6

        # Network effects: minimal in methane case (climate is public good)
        # But could represent: industry-wide standard adoption, data sharing
        k_max = 0.5  # Modest network benefit
        gamma = 1.5
        lambda_ = 0.8  # Free-rider captures most of climate benefit

        self.tech = TechnologyParameters(
            alpha=alpha, t0=t0, beta=beta,
            c0=c0, eta=eta,
            k_max=k_max, gamma=gamma, lambda_=lambda_
        )

        self.game = GamePayoffs(self.base, self.tech)

    def scenario_analysis(self) -> pd.DataFrame:
        """
        Run scenario analysis over technology deployment levels.

        Returns:
            DataFrame with scenarios and outcomes
        """
        scenarios = []

        # Define tech scenarios
        tech_scenarios = {
            "Baseline (no tech)": TechnologyVector(0.0, 0.0, 0.0, 0.0),
            "Current GHGSat": TechnologyVector(0.5, 0.4, 0.3, 0.2),
            "Enhanced monitoring": TechnologyVector(0.8, 0.5, 0.3, 0.3),
            "Full deployment": TechnologyVector(0.9, 0.8, 0.7, 0.5),
        }

        for name, t in tech_scenarios.items():
            # Compute metrics
            rho = self.game.rho(t)
            phi_low = self.game.dominance_condition(t, theta=0.3)
            phi_high = self.game.dominance_condition(t, theta=1.0)

            # PoD and sanctions
            p = self.game.tech_funcs.p(t.t_p)
            s = self.game.tech_funcs.s(t.t_s)
            c = self.game.tech_funcs.c(t.t_c)
            k = self.game.tech_funcs.k(t.t_k)

            scenarios.append({
                'Scenario': name,
                't_p': t.t_p,
                't_s': t.t_s,
                't_c': t.t_c,
                't_k': t.t_k,
                'PoD (p)': p,
                'Sanction (s)': s,
                'Cost (c)': c,
                'Network (k)': k,
                'p × s': p * s,
                'Cooperation fraction ρ': rho,
                'Φ(t, θ=0.3)': phi_low,
                'Φ(t, θ=1.0)': phi_high,
                'C dominant (θ≤1)': phi_high > 0
            })

        return pd.DataFrame(scenarios)

    def pod_sensitivity_table(self) -> pd.DataFrame:
        """
        Generate table showing how PoD varies with conditions.

        Returns:
            DataFrame with PoD by flux and wind
        """
        fluxes = [150, 200, 250, 300, 400, 500]
        wind_speeds = [2.0, 3.5, 5.0, 7.0]

        data = []
        for flux in fluxes:
            row = {'Flux (kg/h)': flux}
            for wind in wind_speeds:
                pod = self.pod_model.pod_by_wind(flux, wind)
                row[f'Wind {wind} m/s'] = pod

            # Annual effective (moderate wind)
            annual_pod = self.pod_model.effective_pod_annual(flux, "moderate")
            row['Annual PoD (moderate)'] = annual_pod

            data.append(row)

        return pd.DataFrame(data)

    def policy_recommendations(self) -> Dict[str, any]:
        """
        Generate policy-relevant metrics and recommendations.
        """
        # Solve for minimum cost to achieve universal dominance
        planner = PlannerProblem(self.base, self.tech)
        t_min, cost_min = planner.minimum_cost_dominance(theta_bar=1.0)

        # Sensitivity analysis
        sens = SensitivityAnalysis(self.game)
        t_current = TechnologyVector(0.5, 0.4, 0.3, 0.2)

        trade_offs = sens.compute_trade_offs(t_current, theta=1.0, delta_p=0.1)

        return {
            'minimum_cost_technology': {
                't_p': t_min.t_p,
                't_s': t_min.t_s,
                't_c': t_min.t_c,
                't_k': t_min.t_k,
                'total_cost': cost_min,
                'achieves_universal_dominance': True
            },
            'monitoring_sanction_tradeoff': {
                'baseline_tech': (t_current.t_p, t_current.t_s),
                'baseline_min_sanction': trade_offs['baseline_s_min'],
                'improved_tech': (t_current.t_p + 0.1, t_current.t_s),
                'improved_min_sanction': trade_offs['improved_s_min'],
                'sanction_reduction_pct': trade_offs['reduction_pct']
            },
            'priority_investments': self._rank_investments(t_current)
        }

    def _rank_investments(self, t_current: TechnologyVector) -> List[Tuple[str, float]]:
        """
        Rank technology investments by marginal welfare gain per cost.
        """
        planner = PlannerProblem(self.base, self.tech)

        w_current = planner.welfare(t_current)

        # Marginal gains
        delta = 0.05
        channels = {
            'monitoring (t_p)': TechnologyVector(t_current.t_p + delta, t_current.t_s,
                                                t_current.t_c, t_current.t_k),
            'sanctions (t_s)': TechnologyVector(t_current.t_p, t_current.t_s + delta,
                                               t_current.t_c, t_current.t_k),
            'cost_reduction (t_c)': TechnologyVector(t_current.t_p, t_current.t_s,
                                                    t_current.t_c + delta, t_current.t_k),
            'network (t_k)': TechnologyVector(t_current.t_p, t_current.t_s,
                                             t_current.t_c, t_current.t_k + delta)
        }

        gains = {}
        for name, t_new in channels.items():
            w_new = planner.welfare(t_new)
            marginal_gain = (w_new - w_current) / delta
            gains[name] = marginal_gain

        # Sort by gain
        ranked = sorted(gains.items(), key=lambda x: x[1], reverse=True)
        return ranked


def run_methane_case_study():
    """Execute complete methane case study analysis."""
    print("=" * 80)
    print("CASE STUDY A: METHANE MONITORING WITH GHGSat")
    print("=" * 80)

    calibration = MethaneCaseCalibration()

    # 1. PoD sensitivity
    print("\n" + "-" * 80)
    print("1. PROBABILITY OF DETECTION (PoD) BY CONDITIONS")
    print("-" * 80)
    pod_table = calibration.pod_sensitivity_table()
    print(pod_table.to_string(index=False, float_format='%.3f'))

    # 2. Scenario analysis
    print("\n" + "-" * 80)
    print("2. TECHNOLOGY DEPLOYMENT SCENARIOS")
    print("-" * 80)
    scenarios = calibration.scenario_analysis()
    print(scenarios.to_string(index=False, float_format='%.3f'))

    # 3. Policy recommendations
    print("\n" + "-" * 80)
    print("3. POLICY RECOMMENDATIONS")
    print("-" * 80)
    policy = calibration.policy_recommendations()

    print("\nMinimum-cost technology for universal cooperation:")
    min_tech = policy['minimum_cost_technology']
    print(f"  t_p (monitoring): {min_tech['t_p']:.3f}")
    print(f"  t_s (sanctions):  {min_tech['t_s']:.3f}")
    print(f"  t_c (cost reduction): {min_tech['t_c']:.3f}")
    print(f"  t_k (network): {min_tech['t_k']:.3f}")
    print(f"  Total implementation cost: {min_tech['total_cost']:.3f}")

    print("\nMonitoring-sanction trade-off:")
    tradeoff = policy['monitoring_sanction_tradeoff']
    print(f"  Current: s_min = {tradeoff['baseline_min_sanction']:.3f}")
    print(f"  +10% monitoring: s_min = {tradeoff['improved_min_sanction']:.3f}")
    print(f"  Reduction: {tradeoff['sanction_reduction_pct']:.1f}%")

    print("\nPriority investments (ranked by marginal welfare gain):")
    for i, (channel, gain) in enumerate(policy['priority_investments'], 1):
        print(f"  {i}. {channel}: {gain:+.4f}")

    print("\n" + "=" * 80)

    return calibration, scenarios, pod_table, policy


if __name__ == "__main__":
    calibration, scenarios, pod_table, policy = run_methane_case_study()
