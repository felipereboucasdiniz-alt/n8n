"""
Technology Bypass Model - Core Implementation
==============================================

This module implements the game-theoretic framework for technology-driven
resolution of social dilemmas through payoff engineering.

Author: Technology Bypass Research Team
Date: 2025-11-18
License: MIT
"""

import numpy as np
from typing import Tuple, Dict, Optional
from dataclasses import dataclass
from scipy.optimize import minimize_scalar, minimize, fsolve


@dataclass
class BaseParameters:
    """Base payoff parameters for the Prisoner's Dilemma game."""
    T0: float = 5.0  # Temptation
    R0: float = 3.0  # Reward
    P0: float = 1.0  # Punishment
    S0: float = 0.0  # Sucker

    def __post_init__(self):
        """Validate PD ordering: T > R > P > S."""
        assert self.T0 > self.R0 > self.P0 > self.S0, \
            "Parameters must satisfy T > R > P > S (Prisoner's Dilemma)"

    @property
    def delta_TR(self) -> float:
        """Gap between Temptation and Reward."""
        return self.T0 - self.R0

    @property
    def delta_PS(self) -> float:
        """Gap between Punishment and Sucker."""
        return self.P0 - self.S0


@dataclass
class TechnologyParameters:
    """Parameters governing technology mapping functions."""
    # Monitoring (logistic PoD function)
    alpha: float = 8.0      # Steepness of logistic curve
    t0: float = 0.5         # Inflection point

    # Sanctions
    beta: float = 3.5       # Sanction intensity scaling

    # Cost reduction
    c0: float = 0.8         # Base cooperation cost
    eta: float = 0.5        # Learning rate / cost reduction

    # Network externalities
    k_max: float = 1.5      # Maximum network benefit
    gamma: float = 2.0      # Network effect growth rate

    # Free-rider capture fraction
    lambda_: float = 0.7    # Fraction of network benefit captured by defector

    def __post_init__(self):
        """Validate parameter ranges."""
        assert self.alpha > 0, "alpha must be positive"
        assert 0 < self.t0 < 1, "t0 must be in (0,1)"
        assert self.beta > 0, "beta must be positive"
        assert self.eta > 0, "eta must be positive"
        assert self.gamma > 0, "gamma must be positive"
        assert 0 <= self.lambda_ <= 1, "lambda must be in [0,1]"


class TechnologyVector:
    """
    Technology intervention vector t = (t_p, t_s, t_c, t_k).

    Each component ∈ [0,1] represents intensity of technology deployment
    in four channels: monitoring, sanctions, cost-reduction, network effects.
    """

    def __init__(self, t_p: float = 0.0, t_s: float = 0.0,
                 t_c: float = 0.0, t_k: float = 0.0):
        """Initialize technology vector with validation."""
        self.t_p = np.clip(t_p, 0.0, 1.0)  # Monitoring
        self.t_s = np.clip(t_s, 0.0, 1.0)  # Sanctions
        self.t_c = np.clip(t_c, 0.0, 1.0)  # Cost reduction
        self.t_k = np.clip(t_k, 0.0, 1.0)  # Network effects

    def to_array(self) -> np.ndarray:
        """Convert to numpy array."""
        return np.array([self.t_p, self.t_s, self.t_c, self.t_k])

    @classmethod
    def from_array(cls, arr: np.ndarray) -> 'TechnologyVector':
        """Create from numpy array."""
        return cls(arr[0], arr[1], arr[2], arr[3])

    def __repr__(self) -> str:
        return f"TechnologyVector(t_p={self.t_p:.3f}, t_s={self.t_s:.3f}, " \
               f"t_c={self.t_c:.3f}, t_k={self.t_k:.3f})"


class TechnologyFunctions:
    """
    Maps technology vector to game parameters: p(t_p), s(t_s), c(t_c), k(t_k).
    """

    def __init__(self, params: TechnologyParameters):
        """Initialize with technology parameters."""
        self.params = params

    def p(self, t_p: float) -> float:
        """
        Probability of detection (PoD) as logistic function.

        p(t_p) = 1 / (1 + exp(-α(t_p - t0)))

        Args:
            t_p: Monitoring technology intensity [0,1]

        Returns:
            Probability of detection [0,1]
        """
        exponent = -self.params.alpha * (t_p - self.params.t0)
        return 1.0 / (1.0 + np.exp(exponent))

    def s(self, t_s: float) -> float:
        """
        Expected sanction as linear scaling.

        s(t_s) = β * t_s

        Args:
            t_s: Sanction technology intensity [0,1]

        Returns:
            Expected sanction magnitude
        """
        return self.params.beta * t_s

    def c(self, t_c: float) -> float:
        """
        Cost of cooperation with exponential decay.

        c(t_c) = c0 * exp(-η * t_c)

        Args:
            t_c: Cost-reduction technology intensity [0,1]

        Returns:
            Marginal cost of cooperation
        """
        return self.params.c0 * np.exp(-self.params.eta * t_c)

    def k(self, t_k: float) -> float:
        """
        Network benefit with saturation.

        k(t_k) = k_max * (1 - exp(-γ * t_k))

        Args:
            t_k: Network technology intensity [0,1]

        Returns:
            Network externality benefit
        """
        return self.params.k_max * (1.0 - np.exp(-self.params.gamma * t_k))

    def dp_dt(self, t_p: float) -> float:
        """Derivative of PoD w.r.t. t_p."""
        p_val = self.p(t_p)
        return self.params.alpha * p_val * (1 - p_val)

    def ds_dt(self, t_s: float) -> float:
        """Derivative of sanction w.r.t. t_s."""
        return self.params.beta

    def dc_dt(self, t_c: float) -> float:
        """Derivative of cost w.r.t. t_c (negative)."""
        return -self.params.eta * self.c(t_c)

    def dk_dt(self, t_k: float) -> float:
        """Derivative of network benefit w.r.t. t_k."""
        return self.params.gamma * (self.params.k_max - self.k(t_k))


class GamePayoffs:
    """
    Computes modified payoff matrix incorporating technology bypass.
    """

    def __init__(self, base: BaseParameters, tech: TechnologyParameters):
        """Initialize with base and technology parameters."""
        self.base = base
        self.tech_params = tech
        self.tech_funcs = TechnologyFunctions(tech)

    def payoffs(self, t: TechnologyVector, theta: float) -> Dict[str, float]:
        """
        Compute all four payoffs for a given technology vector and agent type.

        Args:
            t: Technology vector
            theta: Agent type (cooperation cost sensitivity) ∈ [0,1]

        Returns:
            Dictionary with keys 'CC', 'DC', 'CD', 'DD' for each outcome
        """
        # Evaluate technology functions
        p = self.tech_funcs.p(t.t_p)
        s = self.tech_funcs.s(t.t_s)
        c = self.tech_funcs.c(t.t_c)
        k = self.tech_funcs.k(t.t_k)

        # Compute modified payoffs
        R_prime = self.base.R0 + k - theta * c  # (C, C)
        T_prime = self.base.T0 + self.tech_params.lambda_ * k - p * s  # (D, C)
        S_prime = self.base.S0 - theta * c  # (C, D)
        P_prime = self.base.P0 - p * s  # (D, D)

        return {
            'CC': R_prime,  # Both cooperate
            'DC': T_prime,  # Defect vs Cooperate
            'CD': S_prime,  # Cooperate vs Defect
            'DD': P_prime   # Both defect
        }

    def dominance_condition(self, t: TechnologyVector, theta: float) -> float:
        """
        Φ(t, θ) = p*s - θ*c - max{Δ_TR - (1-λ)k, Δ_PS}

        C is strictly dominant iff Φ ≥ 0.

        Args:
            t: Technology vector
            theta: Agent type

        Returns:
            Value of Φ (positive if dominance holds)
        """
        p = self.tech_funcs.p(t.t_p)
        s = self.tech_funcs.s(t.t_s)
        c = self.tech_funcs.c(t.t_c)
        k = self.tech_funcs.k(t.t_k)

        term1 = self.base.delta_TR - (1 - self.tech_params.lambda_) * k
        term2 = self.base.delta_PS
        threshold = max(term1, term2)

        phi = p * s - theta * c - threshold
        return phi

    def is_dominant(self, t: TechnologyVector, theta: float) -> bool:
        """Check if C is strictly dominant for given type."""
        return self.dominance_condition(t, theta) > 0

    def theta_star(self, t: TechnologyVector) -> float:
        """
        Compute cut-off type θ* such that all θ ≤ θ* have C dominant.

        θ* = min{1, max{0, (p*s - max{Δ_TR - (1-λ)k, Δ_PS}) / c}}

        Returns:
            Cut-off type ∈ [0,1]
        """
        p = self.tech_funcs.p(t.t_p)
        s = self.tech_funcs.s(t.t_s)
        c = self.tech_funcs.c(t.t_c)
        k = self.tech_funcs.k(t.t_k)

        term1 = self.base.delta_TR - (1 - self.tech_params.lambda_) * k
        term2 = self.base.delta_PS
        threshold = max(term1, term2)

        if c < 1e-10:  # Avoid division by zero
            return 1.0 if (p * s >= threshold) else 0.0

        theta_star = (p * s - threshold) / c
        return np.clip(theta_star, 0.0, 1.0)

    def rho(self, t: TechnologyVector) -> float:
        """
        Fraction of population that cooperates (assuming uniform θ ~ U[0,1]).

        ρ(t) = θ*(t)
        """
        return self.theta_star(t)


class PlannerProblem:
    """
    Social planner's problem: choose technology vector to maximize welfare.
    """

    def __init__(self, base: BaseParameters, tech: TechnologyParameters,
                 cost_weights: Optional[Dict[str, float]] = None):
        """
        Initialize planner problem.

        Args:
            base: Base game parameters
            tech: Technology parameters
            cost_weights: Quadratic cost weights {kappa_p, kappa_s, kappa_c, kappa_k}
        """
        self.game = GamePayoffs(base, tech)
        self.base = base
        self.tech = tech

        # Default cost weights
        if cost_weights is None:
            cost_weights = {
                'kappa_p': 1.0,  # Monitoring infrastructure
                'kappa_s': 0.8,  # Sanction system
                'kappa_c': 1.2,  # Subsidy/support
                'kappa_k': 0.6   # Network platform
            }
        self.cost_weights = cost_weights

    def implementation_cost(self, t: TechnologyVector) -> float:
        """
        Quadratic implementation cost: φ(t) = Σ κ_j * t_j²
        """
        return (self.cost_weights['kappa_p'] * t.t_p**2 +
                self.cost_weights['kappa_s'] * t.t_s**2 +
                self.cost_weights['kappa_c'] * t.t_c**2 +
                self.cost_weights['kappa_k'] * t.t_k**2)

    def expected_welfare_per_pair(self, t: TechnologyVector) -> float:
        """
        Expected social welfare per matched pair under random matching.

        W_pair(t) = ρ² * [2R' - ρc]
                  + 2ρ(1-ρ) * [S' + T' + λk - ps - (ρ/2)c]
                  + (1-ρ)² * 2[P' - ps]

        where ρ = ρ(t), and we integrate over θ ~ U[0, ρ].
        """
        rho = self.game.rho(t)

        # Evaluate technology functions at population level
        p = self.game.tech_funcs.p(t.t_p)
        s = self.game.tech_funcs.s(t.t_s)
        c = self.game.tech_funcs.c(t.t_c)
        k = self.game.tech_funcs.k(t.t_k)

        # Expected θ among cooperators: E[θ | θ ≤ ρ] = ρ/2

        # Both cooperate (prob ρ²)
        R_prime_avg = self.base.R0 + k - (rho / 2) * c
        term_CC = rho**2 * 2 * R_prime_avg

        # Mixed (prob 2ρ(1-ρ))
        T_prime = self.base.T0 + self.tech.lambda_ * k - p * s
        S_prime_avg = self.base.S0 - (rho / 2) * c
        term_mixed = 2 * rho * (1 - rho) * (S_prime_avg + T_prime)

        # Both defect (prob (1-ρ)²)
        P_prime = self.base.P0 - p * s
        term_DD = (1 - rho)**2 * 2 * P_prime

        return term_CC + term_mixed + term_DD

    def welfare(self, t: TechnologyVector) -> float:
        """
        Net social welfare: W(t) = W_pair(t) - φ(t)
        """
        return self.expected_welfare_per_pair(t) - self.implementation_cost(t)

    def optimal_technology(self, method: str = 'L-BFGS-B',
                          x0: Optional[np.ndarray] = None) -> Tuple[TechnologyVector, float]:
        """
        Solve: max_t W(t) s.t. t ∈ [0,1]⁴

        Args:
            method: Optimization method
            x0: Initial guess (default: [0.5, 0.5, 0.5, 0.5])

        Returns:
            (optimal_vector, optimal_welfare)
        """
        if x0 is None:
            x0 = np.array([0.5, 0.5, 0.5, 0.5])

        def objective(x):
            """Negative welfare for minimization."""
            t = TechnologyVector.from_array(x)
            return -self.welfare(t)

        bounds = [(0.0, 1.0)] * 4

        result = minimize(objective, x0, method=method, bounds=bounds,
                         options={'maxiter': 1000, 'ftol': 1e-9})

        t_opt = TechnologyVector.from_array(result.x)
        welfare_opt = -result.fun

        return t_opt, welfare_opt

    def minimum_cost_dominance(self, theta_bar: float = 1.0,
                              method: str = 'trust-constr') -> Tuple[TechnologyVector, float]:
        """
        Solve: min_t φ(t) s.t. Φ(t, θ̄) ≥ 0 (dominance for all θ ≤ θ̄)

        Args:
            theta_bar: Highest type to ensure dominance (default 1.0 = full coverage)
            method: Constraint optimization method

        Returns:
            (min_cost_vector, cost)
        """
        from scipy.optimize import NonlinearConstraint

        def objective(x):
            t = TechnologyVector.from_array(x)
            return self.implementation_cost(t)

        def constraint_func(x):
            t = TechnologyVector.from_array(x)
            return self.game.dominance_condition(t, theta_bar)

        # Φ(t, θ̄) ≥ 0 constraint
        constraint = NonlinearConstraint(constraint_func, 0.0, np.inf)

        bounds = [(0.0, 1.0)] * 4
        x0 = np.array([0.8, 0.8, 0.5, 0.5])  # Start with high enforcement

        result = minimize(objective, x0, method=method, bounds=bounds,
                         constraints=constraint, options={'maxiter': 1000})

        if not result.success:
            print(f"Warning: optimization did not converge. Status: {result.message}")

        t_min = TechnologyVector.from_array(result.x)
        cost_min = result.fun

        return t_min, cost_min


class SensitivityAnalysis:
    """
    Tools for elasticity computation and sensitivity analysis.
    """

    def __init__(self, game: GamePayoffs):
        """Initialize with game instance."""
        self.game = game

    def s_min(self, t: TechnologyVector, theta: float) -> float:
        """
        Minimum sanction required for dominance given other tech components.

        s_min = [max{Δ_TR - (1-λ)k, Δ_PS} + θc] / p
        """
        p = self.game.tech_funcs.p(t.t_p)
        c = self.game.tech_funcs.c(t.t_c)
        k = self.game.tech_funcs.k(t.t_k)

        term1 = self.game.base.delta_TR - (1 - self.game.tech_params.lambda_) * k
        term2 = self.game.base.delta_PS
        threshold = max(term1, term2)

        if p < 1e-10:
            return np.inf

        return (threshold + theta * c) / p

    def elasticity_s_alpha(self, t: TechnologyVector, theta: float) -> float:
        """
        Elasticity of minimum sanction w.r.t. monitoring steepness α.

        E_{s,α} = ∂ln(s_min)/∂ln(α) = -α(t_p - t0)(1 - p)
        """
        alpha = self.game.tech_params.alpha
        t0 = self.game.tech_params.t0
        p = self.game.tech_funcs.p(t.t_p)

        return -alpha * (t.t_p - t0) * (1 - p)

    def compute_trade_offs(self, t: TechnologyVector, theta: float,
                          delta_p: float = 0.01) -> Dict[str, float]:
        """
        Compute marginal trade-offs: how much can s decrease if p increases?

        Returns dict with 'baseline_s_min', 'improved_s_min', 'reduction_pct'
        """
        s_baseline = self.s_min(t, theta)

        # Increase monitoring
        t_improved = TechnologyVector(t.t_p + delta_p, t.t_s, t.t_c, t.t_k)
        s_improved = self.s_min(t_improved, theta)

        reduction_pct = 100 * (s_baseline - s_improved) / s_baseline if s_baseline > 0 else 0

        return {
            'baseline_s_min': s_baseline,
            'improved_s_min': s_improved,
            'reduction_pct': reduction_pct,
            'delta_p': delta_p
        }


def run_basic_example():
    """Run a basic example to demonstrate the model."""
    print("=" * 70)
    print("TECHNOLOGY BYPASS MODEL - BASIC EXAMPLE")
    print("=" * 70)

    # Initialize parameters
    base = BaseParameters(T0=5.0, R0=3.0, P0=1.0, S0=0.0)
    tech = TechnologyParameters(alpha=8.0, t0=0.5, beta=3.5, c0=0.8,
                               eta=0.5, k_max=1.5, gamma=2.0, lambda_=0.7)

    print(f"\nBase PD payoffs: T={base.T0}, R={base.R0}, P={base.P0}, S={base.S0}")
    print(f"Gaps: Δ_TR={base.delta_TR}, Δ_PS={base.delta_PS}")

    # Create game
    game = GamePayoffs(base, tech)

    # Test different technology levels
    print("\n" + "-" * 70)
    print("SCENARIO 1: No technology (baseline PD)")
    print("-" * 70)
    t0 = TechnologyVector(0.0, 0.0, 0.0, 0.0)
    theta_test = 0.5
    payoffs = game.payoffs(t0, theta_test)
    print(f"Payoffs for θ={theta_test}: {payoffs}")
    print(f"C dominant? {game.is_dominant(t0, theta_test)}")
    print(f"Cooperation fraction ρ: {game.rho(t0):.3f}")

    print("\n" + "-" * 70)
    print("SCENARIO 2: High monitoring + moderate sanctions")
    print("-" * 70)
    t1 = TechnologyVector(t_p=0.8, t_s=0.6, t_c=0.3, t_k=0.4)
    payoffs = game.payoffs(t1, theta_test)
    print(f"Technology: {t1}")
    print(f"PoD p={game.tech_funcs.p(t1.t_p):.3f}, s={game.tech_funcs.s(t1.t_s):.3f}")
    print(f"Payoffs for θ={theta_test}: {payoffs}")
    print(f"C dominant? {game.is_dominant(t1, theta_test)}")
    print(f"Cooperation fraction ρ: {game.rho(t1):.3f}")

    # Solve planner problem
    print("\n" + "-" * 70)
    print("PLANNER OPTIMIZATION")
    print("-" * 70)
    planner = PlannerProblem(base, tech)
    t_opt, w_opt = planner.optimal_technology()
    print(f"Optimal technology: {t_opt}")
    print(f"Optimal welfare: {w_opt:.4f}")
    print(f"Cooperation fraction: {game.rho(t_opt):.3f}")
    print(f"Implementation cost: {planner.implementation_cost(t_opt):.4f}")

    # Minimum cost for full dominance
    print("\n" + "-" * 70)
    print("MINIMUM COST FOR UNIVERSAL DOMINANCE (θ̄=1)")
    print("-" * 70)
    t_min, cost_min = planner.minimum_cost_dominance(theta_bar=1.0)
    print(f"Min-cost technology: {t_min}")
    print(f"Implementation cost: {cost_min:.4f}")
    print(f"Verification: Φ(t,1) = {game.dominance_condition(t_min, 1.0):.6f} (should be ≥ 0)")
    print(f"Cooperation fraction: {game.rho(t_min):.3f}")

    # Sensitivity
    print("\n" + "-" * 70)
    print("SENSITIVITY: Monitoring improvements reduce sanction requirements")
    print("-" * 70)
    sens = SensitivityAnalysis(game)
    t_test = TechnologyVector(0.7, 0.5, 0.4, 0.3)
    trade_offs = sens.compute_trade_offs(t_test, theta=1.0, delta_p=0.1)
    print(f"Technology: {t_test}")
    print(f"Baseline min sanction s: {trade_offs['baseline_s_min']:.3f}")
    print(f"After +10% monitoring: {trade_offs['improved_s_min']:.3f}")
    print(f"Reduction: {trade_offs['reduction_pct']:.1f}%")

    print("\n" + "=" * 70)
    print("EXAMPLE COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    run_basic_example()
