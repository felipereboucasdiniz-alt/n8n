"""
Monte Carlo Sensitivity Analysis
=================================

Reproducible uncertainty quantification and robustness checks
for technology bypass model across parameter space.

Implements:
- Global sensitivity analysis via Monte Carlo
- Sobol indices (first-order, total-order)
- Robustness of policy recommendations
- Publication-ready summary statistics

Author: Technology Bypass Research Team
Date: 2025-11-18
Seed: 42 (for reproducibility)
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import warnings
from tqdm import tqdm

from core_model import (
    BaseParameters, TechnologyParameters, TechnologyVector,
    GamePayoffs, PlannerProblem
)


@dataclass
class ParameterRanges:
    """
    Conservative ranges for technology parameters based on literature.
    """
    # Monitoring (logistic PoD)
    alpha_min: float = 6.0
    alpha_max: float = 12.0

    t0_min: float = 0.4
    t0_max: float = 0.6

    # Sanctions
    beta_min: float = 2.0
    beta_max: float = 5.0

    # Cost reduction
    c0_min: float = 0.5
    c0_max: float = 1.5

    eta_min: float = 0.3
    eta_max: float = 0.7

    # Network effects
    k_max_min: float = 0.5
    k_max_max: float = 2.5

    gamma_min: float = 1.0
    gamma_max: float = 3.0

    # Free-rider capture
    lambda_min: float = 0.5
    lambda_max: float = 1.0


class MonteCarloAnalysis:
    """
    Conducts Monte Carlo analysis over parameter uncertainty.
    """

    def __init__(self, base: BaseParameters, ranges: ParameterRanges,
                 n_samples: int = 1000, seed: int = 42):
        """
        Initialize Monte Carlo experiment.

        Args:
            base: Fixed base game parameters (T, R, P, S)
            ranges: Parameter ranges for sampling
            n_samples: Number of Monte Carlo draws
            seed: Random seed for reproducibility
        """
        self.base = base
        self.ranges = ranges
        self.n_samples = n_samples
        self.seed = seed

        # Set seed
        np.random.seed(seed)

        # Storage
        self.parameter_samples = None
        self.results = None

    def sample_parameters(self) -> np.ndarray:
        """
        Draw parameter samples from uniform distributions.

        Returns:
            Array of shape (n_samples, 8) with columns:
            [alpha, t0, beta, c0, eta, k_max, gamma, lambda]
        """
        np.random.seed(self.seed)  # Ensure reproducibility

        samples = np.column_stack([
            np.random.uniform(self.ranges.alpha_min, self.ranges.alpha_max, self.n_samples),
            np.random.uniform(self.ranges.t0_min, self.ranges.t0_max, self.n_samples),
            np.random.uniform(self.ranges.beta_min, self.ranges.beta_max, self.n_samples),
            np.random.uniform(self.ranges.c0_min, self.ranges.c0_max, self.n_samples),
            np.random.uniform(self.ranges.eta_min, self.ranges.eta_max, self.n_samples),
            np.random.uniform(self.ranges.k_max_min, self.ranges.k_max_max, self.n_samples),
            np.random.uniform(self.ranges.gamma_min, self.ranges.gamma_max, self.n_samples),
            np.random.uniform(self.ranges.lambda_min, self.ranges.lambda_max, self.n_samples),
        ])

        self.parameter_samples = samples
        return samples

    def evaluate_technology_grid(self, tech_params: TechnologyParameters,
                                 grid_points: int = 5) -> Dict[str, any]:
        """
        Evaluate welfare and cooperation over technology grid for given parameters.

        Args:
            tech_params: Technology parameters instance
            grid_points: Number of grid points per dimension (total = grid_points^4)

        Returns:
            Dictionary with optimal technology and statistics
        """
        game = GamePayoffs(self.base, tech_params)
        planner = PlannerProblem(self.base, tech_params)

        # Create sparse grid (full 4D grid would be huge)
        # Instead, evaluate at corners and center
        grid_values = np.linspace(0.0, 1.0, grid_points)

        best_welfare = -np.inf
        best_tech = None
        best_rho = 0.0

        # Evaluate at grid points (using Latin hypercube for efficiency)
        from scipy.stats import qmc
        sampler = qmc.LatinHypercube(d=4, seed=self.seed)
        tech_samples = sampler.random(n=100) * 1.0  # Scale to [0,1]

        for t_array in tech_samples:
            t = TechnologyVector.from_array(t_array)
            welfare = planner.welfare(t)
            rho = game.rho(t)

            if welfare > best_welfare:
                best_welfare = welfare
                best_tech = t
                best_rho = rho

        # Also check analytical optimum
        try:
            t_opt, w_opt = planner.optimal_technology()
            if w_opt > best_welfare:
                best_welfare = w_opt
                best_tech = t_opt
                best_rho = game.rho(t_opt)
        except Exception:
            pass  # Optimization may fail for some parameter combinations

        return {
            'optimal_tech': best_tech,
            'optimal_welfare': best_welfare,
            'optimal_rho': best_rho,
            'implementation_cost': planner.implementation_cost(best_tech) if best_tech else 0
        }

    def run_monte_carlo(self, grid_points: int = 5,
                       show_progress: bool = True) -> pd.DataFrame:
        """
        Execute full Monte Carlo analysis.

        Args:
            grid_points: Grid resolution for technology search
            show_progress: Show progress bar

        Returns:
            DataFrame with results for each sample
        """
        if self.parameter_samples is None:
            self.sample_parameters()

        results = []

        iterator = range(self.n_samples)
        if show_progress:
            iterator = tqdm(iterator, desc="Monte Carlo simulation")

        for i in iterator:
            # Extract parameters for this sample
            alpha, t0, beta, c0, eta, k_max, gamma, lambda_ = self.parameter_samples[i]

            # Create technology parameters instance
            tech = TechnologyParameters(
                alpha=alpha, t0=t0, beta=beta,
                c0=c0, eta=eta,
                k_max=k_max, gamma=gamma, lambda_=lambda_
            )

            # Evaluate
            result = self.evaluate_technology_grid(tech, grid_points)

            # Store
            t_opt = result['optimal_tech']
            results.append({
                'sample': i,
                'alpha': alpha,
                't0': t0,
                'beta': beta,
                'c0': c0,
                'eta': eta,
                'k_max': k_max,
                'gamma': gamma,
                'lambda': lambda_,
                't_p_opt': t_opt.t_p if t_opt else np.nan,
                't_s_opt': t_opt.t_s if t_opt else np.nan,
                't_c_opt': t_opt.t_c if t_opt else np.nan,
                't_k_opt': t_opt.t_k if t_opt else np.nan,
                'welfare_opt': result['optimal_welfare'],
                'rho_opt': result['optimal_rho'],
                'cost_opt': result['implementation_cost']
            })

        self.results = pd.DataFrame(results)
        return self.results

    def summary_statistics(self) -> pd.DataFrame:
        """
        Compute summary statistics for optimal technologies.

        Returns:
            DataFrame with mean, std, quantiles of optimal t_j
        """
        if self.results is None:
            raise ValueError("Run Monte Carlo first")

        cols = ['t_p_opt', 't_s_opt', 't_c_opt', 't_k_opt', 'welfare_opt', 'rho_opt']

        summary = self.results[cols].describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95])

        return summary

    def correlation_analysis(self) -> pd.DataFrame:
        """
        Compute correlations between parameters and outcomes.

        Returns:
            Correlation matrix
        """
        if self.results is None:
            raise ValueError("Run Monte Carlo first")

        param_cols = ['alpha', 't0', 'beta', 'c0', 'eta', 'k_max', 'gamma', 'lambda']
        outcome_cols = ['t_p_opt', 't_s_opt', 't_c_opt', 't_k_opt', 'rho_opt', 'welfare_opt']

        # Compute correlation of parameters with outcomes
        correlations = {}
        for param in param_cols:
            correlations[param] = {}
            for outcome in outcome_cols:
                corr = self.results[param].corr(self.results[outcome])
                correlations[param][outcome] = corr

        return pd.DataFrame(correlations).T

    def robustness_check(self, benchmark_tech: TechnologyVector,
                        tolerance: float = 0.1) -> Dict[str, any]:
        """
        Check robustness of benchmark technology recommendation.

        Computes fraction of parameter draws for which benchmark is near-optimal.

        Args:
            benchmark_tech: Recommended technology vector
            tolerance: Welfare tolerance (within tolerance of optimum)

        Returns:
            Dictionary with robustness metrics
        """
        if self.results is None:
            raise ValueError("Run Monte Carlo first")

        robust_count = 0
        welfare_losses = []

        for i, row in self.results.iterrows():
            # Reconstruct parameters
            tech = TechnologyParameters(
                alpha=row['alpha'], t0=row['t0'], beta=row['beta'],
                c0=row['c0'], eta=row['eta'],
                k_max=row['k_max'], gamma=row['gamma'], lambda_=row['lambda']
            )

            planner = PlannerProblem(self.base, tech)
            welfare_benchmark = planner.welfare(benchmark_tech)
            welfare_optimal = row['welfare_opt']

            loss = welfare_optimal - welfare_benchmark
            welfare_losses.append(loss)

            if loss <= tolerance:
                robust_count += 1

        robustness_rate = robust_count / self.n_samples

        return {
            'robustness_rate': robustness_rate,
            'mean_welfare_loss': np.mean(welfare_losses),
            'median_welfare_loss': np.median(welfare_losses),
            'max_welfare_loss': np.max(welfare_losses),
            'welfare_losses': welfare_losses
        }


class SobolSensitivity:
    """
    Computes Sobol sensitivity indices (variance-based global sensitivity).

    Uses Saltelli sampling scheme for efficient estimation.
    """

    def __init__(self, base: BaseParameters, ranges: ParameterRanges,
                 n_samples: int = 1000, seed: int = 42):
        """
        Initialize Sobol analysis.

        Args:
            base: Base game parameters
            ranges: Parameter ranges
            n_samples: Base sample size (total evals = n*(2*d+2))
            seed: Random seed
        """
        self.base = base
        self.ranges = ranges
        self.n_samples = n_samples
        self.seed = seed

        self.n_params = 8  # Number of uncertain parameters
        self.param_names = ['alpha', 't0', 'beta', 'c0', 'eta', 'k_max', 'gamma', 'lambda']

    def saltelli_sample(self) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Generate Saltelli sample matrices (A, B, AB_i).

        Returns:
            (A, B, list of AB_i matrices)
        """
        from scipy.stats import qmc

        np.random.seed(self.seed)

        # Generate two independent samples
        sampler = qmc.Sobol(d=self.n_params, scramble=True, seed=self.seed)
        samples = sampler.random(n=2*self.n_samples)

        # Split into A and B
        A_unit = samples[:self.n_samples]
        B_unit = samples[self.n_samples:]

        # Scale to parameter ranges
        A = self._scale_to_ranges(A_unit)
        B = self._scale_to_ranges(B_unit)

        # Generate AB matrices (A with column i from B)
        AB_list = []
        for i in range(self.n_params):
            AB = A.copy()
            AB[:, i] = B[:, i]
            AB_list.append(AB)

        return A, B, AB_list

    def _scale_to_ranges(self, unit_samples: np.ndarray) -> np.ndarray:
        """Scale [0,1] samples to parameter ranges."""
        scaled = np.zeros_like(unit_samples)

        ranges_array = np.array([
            [self.ranges.alpha_min, self.ranges.alpha_max],
            [self.ranges.t0_min, self.ranges.t0_max],
            [self.ranges.beta_min, self.ranges.beta_max],
            [self.ranges.c0_min, self.ranges.c0_max],
            [self.ranges.eta_min, self.ranges.eta_max],
            [self.ranges.k_max_min, self.ranges.k_max_max],
            [self.ranges.gamma_min, self.ranges.gamma_max],
            [self.ranges.lambda_min, self.ranges.lambda_max],
        ])

        for i in range(self.n_params):
            scaled[:, i] = (ranges_array[i, 0] +
                           unit_samples[:, i] * (ranges_array[i, 1] - ranges_array[i, 0]))

        return scaled

    def evaluate_model(self, params: np.ndarray) -> float:
        """
        Evaluate model (welfare) for given parameter vector.

        Args:
            params: [alpha, t0, beta, c0, eta, k_max, gamma, lambda]

        Returns:
            Optimal welfare
        """
        alpha, t0, beta, c0, eta, k_max, gamma, lambda_ = params

        tech = TechnologyParameters(
            alpha=alpha, t0=t0, beta=beta,
            c0=c0, eta=eta,
            k_max=k_max, gamma=gamma, lambda_=lambda_
        )

        planner = PlannerProblem(self.base, tech)

        try:
            t_opt, w_opt = planner.optimal_technology()
            return w_opt
        except Exception:
            # Fallback: evaluate at default
            t_default = TechnologyVector(0.7, 0.6, 0.5, 0.5)
            return planner.welfare(t_default)

    def compute_indices(self, show_progress: bool = True) -> pd.DataFrame:
        """
        Compute first-order and total Sobol indices.

        Returns:
            DataFrame with S1 (first-order) and ST (total-order) indices
        """
        # Generate samples
        A, B, AB_list = self.saltelli_sample()

        # Evaluate model at A, B, and all AB_i
        iterator = range(self.n_samples)
        if show_progress:
            iterator = tqdm(iterator, desc="Sobol sampling (A, B)")

        f_A = np.array([self.evaluate_model(A[i]) for i in iterator])

        iterator = range(self.n_samples)
        if show_progress:
            iterator = tqdm(iterator, desc="Sobol sampling (B)")
        f_B = np.array([self.evaluate_model(B[i]) for i in iterator])

        f_AB = []
        for j in range(self.n_params):
            if show_progress:
                print(f"Sobol sampling (AB_{self.param_names[j]})")
            iterator = range(self.n_samples)
            if show_progress:
                iterator = tqdm(iterator)

            f_AB_j = np.array([self.evaluate_model(AB_list[j][i]) for i in iterator])
            f_AB.append(f_AB_j)

        # Compute variance
        f_all = np.concatenate([f_A, f_B] + f_AB)
        V = np.var(f_all)

        if V < 1e-10:
            warnings.warn("Output variance near zero; indices may be unreliable")

        # First-order indices
        S1 = np.zeros(self.n_params)
        for j in range(self.n_params):
            V_j = np.mean(f_B * (f_AB[j] - f_A))
            S1[j] = V_j / V if V > 0 else 0.0

        # Total-order indices
        ST = np.zeros(self.n_params)
        for j in range(self.n_params):
            E_Vj = np.mean((f_A - f_AB[j])**2) / 2.0
            ST[j] = E_Vj / V if V > 0 else 0.0

        # Create results DataFrame
        results = pd.DataFrame({
            'Parameter': self.param_names,
            'S1 (first-order)': S1,
            'ST (total-order)': ST,
            'Interaction (ST - S1)': ST - S1
        })

        return results


def run_full_sensitivity_analysis(n_mc: int = 500, n_sobol: int = 200,
                                  seed: int = 42) -> Tuple[MonteCarloAnalysis, pd.DataFrame]:
    """
    Run complete sensitivity analysis suite.

    Args:
        n_mc: Number of Monte Carlo samples
        n_sobol: Number of Sobol base samples (total = n*(2*8+2) = 18n)
        seed: Random seed

    Returns:
        (MonteCarloAnalysis instance, Sobol indices DataFrame)
    """
    print("=" * 80)
    print("MONTE CARLO & SOBOL SENSITIVITY ANALYSIS")
    print("=" * 80)
    print(f"Seed: {seed} (for reproducibility)")
    print(f"Monte Carlo samples: {n_mc}")
    print(f"Sobol base samples: {n_sobol} (total evaluations: {n_sobol * 18})")

    # Base PD parameters (fixed)
    base = BaseParameters(T0=5.0, R0=3.0, P0=1.0, S0=0.0)

    # Parameter ranges (conservative)
    ranges = ParameterRanges()

    # 1. Monte Carlo analysis
    print("\n" + "-" * 80)
    print("1. MONTE CARLO ANALYSIS")
    print("-" * 80)
    mc = MonteCarloAnalysis(base, ranges, n_samples=n_mc, seed=seed)
    results_mc = mc.run_monte_carlo(grid_points=5, show_progress=True)

    print("\nSummary statistics (optimal technologies):")
    summary = mc.summary_statistics()
    print(summary)

    print("\nParameter-outcome correlations:")
    correlations = mc.correlation_analysis()
    print(correlations)

    # Robustness check for benchmark
    benchmark = TechnologyVector(0.7, 0.6, 0.5, 0.5)
    robustness = mc.robustness_check(benchmark, tolerance=0.1)
    print(f"\nRobustness check (benchmark t=[0.7, 0.6, 0.5, 0.5], tolerance=0.1):")
    print(f"  Fraction near-optimal: {robustness['robustness_rate']:.1%}")
    print(f"  Mean welfare loss: {robustness['mean_welfare_loss']:.4f}")
    print(f"  Max welfare loss: {robustness['max_welfare_loss']:.4f}")

    # 2. Sobol sensitivity
    print("\n" + "-" * 80)
    print("2. SOBOL SENSITIVITY INDICES")
    print("-" * 80)
    sobol = SobolSensitivity(base, ranges, n_samples=n_sobol, seed=seed)
    sobol_indices = sobol.compute_indices(show_progress=True)

    print("\nSobol indices (welfare as output):")
    print(sobol_indices.to_string(index=False, float_format='%.4f'))

    print("\n" + "=" * 80)

    return mc, sobol_indices


if __name__ == "__main__":
    # Run with reduced samples for testing; increase for publication
    mc_analysis, sobol_df = run_full_sensitivity_analysis(n_mc=500, n_sobol=200, seed=42)

    # Save results
    mc_analysis.results.to_csv('../output/monte_carlo_results.csv', index=False)
    sobol_df.to_csv('../output/sobol_indices.csv', index=False)
    print("\nResults saved to output/ directory")
