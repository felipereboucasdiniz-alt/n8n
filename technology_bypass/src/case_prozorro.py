"""
Case Study B: Public Procurement with ProZorro (Ukraine)
=========================================================

Calibrates technology bypass model for e-procurement platform.

IMPORTANT FACTUAL CORRECTION:
ProZorro is NOT a blockchain-based system. It is an open e-procurement
platform with:
- Hybrid architecture (state platform + certified private marketplaces)
- Open API and data transparency
- Algorithmic auditing (DoZorro watchdog integration)
- "Blockchain-like" properties (immutability, openness) WITHOUT actual blockchain

References:
- EBRD Law in Transition (2025) - ProZorro Impact Assessment
- Transparency International (2017) - ProZorro case study
- OECD/OPSI - Government Innovation Observatory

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
class ProZorroSpecifications:
    """
    ProZorro system characteristics (evidence-based).

    Based on EBRD evaluations and operational data:
    - Near-perfect transparency (all records publicly accessible)
    - Algorithmic red-flag detection
    - Multi-stakeholder monitoring (government + civil society)
    - Procedural sanctions (debarment, not smart-contract automatic)
    """
    # Transparency and monitoring
    record_completeness: float = 0.98  # ~98% of transactions logged
    api_uptime: float = 0.99           # High availability

    # Detection capabilities
    algorithmic_detection_rate: float = 0.85  # Red-flag algorithms
    manual_audit_detection_rate: float = 0.60 # DoZorro investigations

    # Sanction mechanisms
    debarment_enforcement_rate: float = 0.70  # Procedural enforcement
    average_debarment_duration_months: float = 12.0
    reputational_cost_multiplier: float = 1.5  # Beyond formal sanction

    # Network effects (empirically observed)
    pre_prozorro_avg_suppliers_per_tender: float = 2.3
    post_prozorro_avg_suppliers_per_tender: float = 4.8
    competition_value_gain_pct: float = 12.0  # Avg price reduction


class ProZorroArchitecture:
    """
    Models ProZorro's multi-layer transparency and enforcement.
    """

    def __init__(self, specs: ProZorroSpecifications):
        """Initialize with system specifications."""
        self.specs = specs

    def effective_monitoring_probability(self, algorithmic_coverage: float = 1.0,
                                        watchdog_activity: float = 0.5) -> float:
        """
        Probability that a violation is detected and documented.

        Combines:
        - Algorithmic red-flag detection (automated)
        - Civil society monitoring (DoZorro)
        - Data completeness

        Args:
            algorithmic_coverage: Fraction of tenders algorithmically screened
            watchdog_activity: Civil society monitoring intensity

        Returns:
            Effective detection probability
        """
        # Probability neither catches it
        p_miss_algo = 1 - (algorithmic_coverage * self.specs.algorithmic_detection_rate)
        p_miss_manual = 1 - (watchdog_activity * self.specs.manual_audit_detection_rate)

        # At least one detects
        p_detect = 1 - (p_miss_algo * p_miss_manual)

        # Adjust for record completeness
        p_effective = p_detect * self.specs.record_completeness

        return min(p_effective, 1.0)

    def expected_sanction_magnitude(self, enforcement_quality: float = 1.0) -> float:
        """
        Expected sanction severity (normalized units).

        Combines:
        - Formal debarment (probability × duration)
        - Reputational costs
        - Lost future business

        Args:
            enforcement_quality: Legal/administrative capacity to enforce

        Returns:
            Expected sanction (normalized to game payoffs)
        """
        # Formal debarment cost (proportional to duration)
        debarment_prob = enforcement_quality * self.specs.debarment_enforcement_rate
        debarment_cost = debarment_prob * (
            self.specs.average_debarment_duration_months / 12.0
        )

        # Reputational multiplier
        total_sanction = debarment_cost * self.specs.reputational_cost_multiplier

        return total_sanction

    def network_benefit_from_competition(self, platform_adoption: float) -> float:
        """
        Value gain from increased supplier participation.

        Args:
            platform_adoption: Fraction of procurement on platform [0,1]

        Returns:
            Normalized benefit from competition
        """
        # Interpolate supplier participation
        supplier_increase = (
            self.specs.post_prozorro_avg_suppliers_per_tender -
            self.specs.pre_prozorro_avg_suppliers_per_tender
        ) * platform_adoption

        # Value gain (normalized): assume 12% price reduction worth ~2 game units
        value_gain = (self.specs.competition_value_gain_pct / 100.0) * 2.0 * platform_adoption

        return value_gain


class ProZorroCaseCalibration:
    """
    Calibrates technology bypass model for ProZorro procurement case.
    """

    def __init__(self):
        """Initialize with procurement game parameters."""
        # Base PD parameters (procurement context)
        # Interpretation:
        # - T: Accept kickback/favor preferred supplier (no detection)
        # - R: Both conduct fair procurement (market efficiency)
        # - P: Both corrupt (market distortion)
        # - S: I'm honest but competitor is corrupt (disadvantage)

        self.base = BaseParameters(
            T0=5.0,   # Corruption payoff
            R0=3.5,   # Fair procurement
            P0=1.5,   # Mutual corruption
            S0=0.5    # Honest while others corrupt
        )

        # ProZorro specs
        self.prozorro_specs = ProZorroSpecifications()
        self.architecture = ProZorroArchitecture(self.prozorro_specs)

        # Calibrate technology parameters
        self._calibrate_technology_parameters()

    def _calibrate_technology_parameters(self):
        """
        Map ProZorro features to technology parameters.
        """
        # Monitoring: ProZorro has very high intrinsic monitoring (p ≈ 0.9)
        # t_p represents: data quality × algorithmic coverage × watchdog capacity
        # We set parameters so high t_p → high p

        # At full deployment (t_p = 0.8), we want p ≈ 0.90
        # At baseline (t_p = 0.2), p ≈ 0.50

        alpha = 5.0
        t0 = 0.45

        # Sanctions: debarment is procedural, not instant
        # But faster than traditional corruption prosecution
        # Max sanction β represents full debarment + reputation loss
        beta = 3.0

        # Cost reduction: minimal in procurement case
        # (cost is opportunity cost of foregone corruption)
        # Subsidy interpretation: compliance training, software tools
        c0 = 0.6
        eta = 0.3

        # Network effects: STRONG in procurement
        # More suppliers → more competition → higher value
        # λ < 1: corrupt official doesn't fully capture competitive gains
        k_max = 2.5  # Significant network benefit
        gamma = 2.5
        lambda_ = 0.5  # Free-rider captures only 50% of network value

        self.tech = TechnologyParameters(
            alpha=alpha, t0=t0, beta=beta,
            c0=c0, eta=eta,
            k_max=k_max, gamma=gamma, lambda_=lambda_
        )

        self.game = GamePayoffs(self.base, self.tech)

    def scenario_analysis(self) -> pd.DataFrame:
        """
        Run scenario analysis for ProZorro deployment stages.

        Returns:
            DataFrame with scenarios and outcomes
        """
        scenarios = []

        # Define realistic deployment scenarios
        tech_scenarios = {
            "Pre-ProZorro (opaque)": TechnologyVector(0.1, 0.1, 0.0, 0.0),
            "ProZorro launch (2015)": TechnologyVector(0.6, 0.4, 0.2, 0.5),
            "ProZorro mature (2020)": TechnologyVector(0.8, 0.6, 0.3, 0.8),
            "Full integration + enforcement": TechnologyVector(0.9, 0.8, 0.4, 0.9),
        }

        for name, t in tech_scenarios.items():
            # Compute metrics
            rho = self.game.rho(t)
            phi_low = self.game.dominance_condition(t, theta=0.3)
            phi_high = self.game.dominance_condition(t, theta=1.0)

            # Component functions
            p = self.game.tech_funcs.p(t.t_p)
            s = self.game.tech_funcs.s(t.t_s)
            c = self.game.tech_funcs.c(t.t_c)
            k = self.game.tech_funcs.k(t.t_k)

            # Welfare
            planner = PlannerProblem(self.base, self.tech)
            welfare = planner.expected_welfare_per_pair(t)

            scenarios.append({
                'Scenario': name,
                't_p': t.t_p,
                't_s': t.t_s,
                't_c': t.t_c,
                't_k': t.t_k,
                'Detection prob (p)': p,
                'Sanction (s)': s,
                'Cost (c)': c,
                'Network value (k)': k,
                'Enforcement (p×s)': p * s,
                'Network discount ((1-λ)k)': (1 - self.tech.lambda_) * k,
                'Cooperation rate ρ': rho,
                'Welfare per pair': welfare,
                'Φ(t, θ=0.5)': self.game.dominance_condition(t, 0.5),
                'C dominant (θ≤1)': phi_high > 0
            })

        return pd.DataFrame(scenarios)

    def network_effect_analysis(self) -> pd.DataFrame:
        """
        Isolate the role of network effects in reducing enforcement burden.

        Shows how increasing k reduces required p×s for dominance.
        """
        results = []

        # Fix monitoring and sanctions at moderate level
        t_p_fixed = 0.6
        t_s_fixed = 0.5
        p = self.game.tech_funcs.p(t_p_fixed)
        s = self.game.tech_funcs.s(t_s_fixed)
        ps_product = p * s

        # Vary network deployment
        t_k_values = np.linspace(0.0, 1.0, 11)

        for t_k in t_k_values:
            t = TechnologyVector(t_p_fixed, t_s_fixed, 0.3, t_k)
            k = self.game.tech_funcs.k(t_k)

            # Threshold reduction from network
            network_reduction = (1 - self.tech.lambda_) * k

            # Required (p×s) for dominance at θ=1
            sens = SensitivityAnalysis(self.game)
            s_min = sens.s_min(t, theta=1.0)
            ps_required = p * s_min

            results.append({
                't_k': t_k,
                'Network value k': k,
                'Threshold reduction (1-λ)k': network_reduction,
                'Actual p×s': ps_product,
                'Required p×s (θ=1)': ps_required,
                'Surplus (actual - required)': ps_product - ps_required,
                'Dominance achieved': ps_product >= ps_required
            })

        return pd.DataFrame(results)

    def comparative_statics_lambda(self) -> pd.DataFrame:
        """
        Show how free-rider capture fraction λ affects outcomes.

        Key insight: lower λ (less value captured by defector)
        amplifies network effects in promoting cooperation.
        """
        results = []

        # Fix technology levels
        t = TechnologyVector(0.7, 0.6, 0.3, 0.8)

        lambda_values = np.linspace(0.3, 1.0, 8)

        for lam in lambda_values:
            # Temporarily modify lambda
            tech_temp = TechnologyParameters(
                alpha=self.tech.alpha, t0=self.tech.t0, beta=self.tech.beta,
                c0=self.tech.c0, eta=self.tech.eta,
                k_max=self.tech.k_max, gamma=self.tech.gamma,
                lambda_=lam
            )
            game_temp = GamePayoffs(self.base, tech_temp)

            rho = game_temp.rho(t)
            phi = game_temp.dominance_condition(t, theta=1.0)

            results.append({
                'λ (free-rider capture)': lam,
                '1 - λ (network discount)': 1 - lam,
                'Cooperation rate ρ': rho,
                'Φ(t, θ=1)': phi,
                'Universal dominance': phi > 0
            })

        return pd.DataFrame(results)

    def policy_recommendations(self) -> Dict[str, any]:
        """
        Generate policy-relevant insights for e-procurement.
        """
        # Current "mature ProZorro" state
        t_current = TechnologyVector(0.8, 0.6, 0.3, 0.8)

        # Planner problem
        planner = PlannerProblem(self.base, self.tech)

        # Optimal with cost constraints
        t_opt, w_opt = planner.optimal_technology()

        # Marginal investment priorities
        sens = SensitivityAnalysis(self.game)

        # How much would enhanced enforcement help?
        t_enhanced_enforcement = TechnologyVector(0.9, 0.8, 0.3, 0.8)
        w_enhanced = planner.welfare(t_enhanced_enforcement)

        # How much would network expansion help?
        t_enhanced_network = TechnologyVector(0.8, 0.6, 0.3, 0.95)
        w_network = planner.welfare(t_enhanced_network)

        return {
            'current_state': {
                'technology': (t_current.t_p, t_current.t_s, t_current.t_c, t_current.t_k),
                'cooperation_rate': self.game.rho(t_current),
                'welfare': planner.welfare(t_current)
            },
            'optimal_technology': {
                'technology': (t_opt.t_p, t_opt.t_s, t_opt.t_c, t_opt.t_k),
                'cooperation_rate': self.game.rho(t_opt),
                'welfare': w_opt
            },
            'marginal_interventions': {
                'enhanced_enforcement': {
                    'welfare_gain': w_enhanced - planner.welfare(t_current),
                    'description': 'Faster debarment + stronger sanctions'
                },
                'network_expansion': {
                    'welfare_gain': w_network - planner.welfare(t_current),
                    'description': 'Expand platform to more agencies/municipalities'
                }
            },
            'key_insight': (
                "ProZorro's strength lies in TRANSPARENCY (high p) and "
                "NETWORK EFFECTS (high k, low λ), NOT in blockchain. "
                "Priority: expand adoption and accelerate procedural enforcement, "
                "not technological complexity."
            )
        }


def run_prozorro_case_study():
    """Execute complete ProZorro case study analysis."""
    print("=" * 80)
    print("CASE STUDY B: PUBLIC PROCUREMENT WITH ProZorro (UKRAINE)")
    print("=" * 80)

    calibration = ProZorroCaseCalibration()

    print("\nIMPORTANT NOTE:")
    print("ProZorro is NOT blockchain-based. It uses open APIs, data transparency,")
    print("and procedural enforcement—'blockchain-like' properties without blockchain.")

    # 1. Deployment scenarios
    print("\n" + "-" * 80)
    print("1. DEPLOYMENT SCENARIOS (2015-2025)")
    print("-" * 80)
    scenarios = calibration.scenario_analysis()
    print(scenarios.to_string(index=False, float_format='%.3f'))

    # 2. Network effect analysis
    print("\n" + "-" * 80)
    print("2. NETWORK EFFECTS: How k reduces enforcement burden")
    print("-" * 80)
    network_analysis = calibration.network_effect_analysis()
    print(network_analysis.to_string(index=False, float_format='%.3f'))

    # 3. Lambda sensitivity
    print("\n" + "-" * 80)
    print("3. FREE-RIDER CAPTURE (λ): Impact on cooperation")
    print("-" * 80)
    lambda_analysis = calibration.comparative_statics_lambda()
    print(lambda_analysis.to_string(index=False, float_format='%.3f'))

    # 4. Policy recommendations
    print("\n" + "-" * 80)
    print("4. POLICY RECOMMENDATIONS")
    print("-" * 80)
    policy = calibration.policy_recommendations()

    print("\nCurrent state (mature ProZorro):")
    current = policy['current_state']
    print(f"  Technology: t_p={current['technology'][0]:.2f}, t_s={current['technology'][1]:.2f}, "
          f"t_c={current['technology'][2]:.2f}, t_k={current['technology'][3]:.2f}")
    print(f"  Cooperation rate: {current['cooperation_rate']:.1%}")
    print(f"  Welfare: {current['welfare']:.3f}")

    print("\nOptimal technology configuration:")
    optimal = policy['optimal_technology']
    print(f"  Technology: t_p={optimal['technology'][0]:.2f}, t_s={optimal['technology'][1]:.2f}, "
          f"t_c={optimal['technology'][2]:.2f}, t_k={optimal['technology'][3]:.2f}")
    print(f"  Cooperation rate: {optimal['cooperation_rate']:.1%}")
    print(f"  Welfare: {optimal['welfare']:.3f}")

    print("\nMarginal intervention analysis:")
    for intervention, details in policy['marginal_interventions'].items():
        print(f"  {intervention}: Δ Welfare = {details['welfare_gain']:+.3f}")
        print(f"    → {details['description']}")

    print(f"\nKey insight: {policy['key_insight']}")

    print("\n" + "=" * 80)

    return calibration, scenarios, network_analysis, lambda_analysis, policy


if __name__ == "__main__":
    calibration, scenarios, network_analysis, lambda_analysis, policy = run_prozorro_case_study()
