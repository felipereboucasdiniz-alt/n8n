"""
Publication-Quality Figure Generation
======================================

Generates all figures for manuscript:
1. Technology channels flow diagram
2. PoD curves by wind conditions (GHGSat)
3. Dominance frontier surfaces
4. Welfare landscapes
5. Sensitivity tornado diagrams
6. ProZorro network effect analysis
7. Monte Carlo distributions

Author: Technology Bypass Research Team
Date: 2025-11-18
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib import cm
import seaborn as sns
from typing import List, Tuple, Optional
import warnings

# Import our models
from core_model import (
    BaseParameters, TechnologyParameters, TechnologyVector,
    GamePayoffs, PlannerProblem, SensitivityAnalysis
)
from case_methane import MethaneCaseCalibration, PoDCurveModel, GHGSatSpecifications
from case_prozorro import ProZorroCaseCalibration

# Set publication style
plt.style.use('seaborn-v0_8-paper')
sns.set_palette("colorblind")
plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 9,
    'figure.titlesize': 13,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.1
})


class FigureGenerator:
    """Generates all publication figures."""

    def __init__(self, output_dir: str = '../figures'):
        """Initialize with output directory."""
        self.output_dir = output_dir

    def figure_1_pod_curves(self, save: bool = True):
        """
        Figure 1: PoD curves by wind conditions and flux levels.

        Shows realistic detection probabilities for GHGSat based on
        atmospheric conditions and emission rates.
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

        # Initialize PoD model
        specs = GHGSatSpecifications()
        pod_model = PoDCurveModel(specs)

        # Panel A: PoD vs Flux for different wind speeds
        flux_range = np.linspace(50, 600, 200)
        wind_speeds = [2.0, 3.5, 5.0, 7.0]
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

        for wind, color in zip(wind_speeds, colors):
            pods = [pod_model.pod_by_wind(flux, wind) for flux in flux_range]
            ax1.plot(flux_range, pods, label=f'Wind {wind} m/s',
                    linewidth=2, color=color)

        # Mark thresholds
        ax1.axhline(0.5, linestyle='--', color='gray', alpha=0.5, linewidth=1)
        ax1.axhline(0.9, linestyle='--', color='gray', alpha=0.5, linewidth=1)
        ax1.text(550, 0.52, 'PoD = 50%', fontsize=8, color='gray')
        ax1.text(550, 0.92, 'PoD = 90%', fontsize=8, color='gray')

        # Mark typical detection threshold
        ax1.axvline(250, linestyle=':', color='black', alpha=0.3, linewidth=1.5)
        ax1.text(260, 0.1, 'Typical\nthreshold\n~250 kg/h',
                fontsize=8, color='black', ha='left')

        ax1.set_xlabel('Emission flux (kg/h)', fontweight='bold')
        ax1.set_ylabel('Probability of Detection', fontweight='bold')
        ax1.set_title('(A) PoD Curves by Wind Speed', fontweight='bold', pad=10)
        ax1.legend(loc='lower right', frameon=True, shadow=True)
        ax1.grid(alpha=0.3, linestyle=':')
        ax1.set_xlim(50, 600)
        ax1.set_ylim(0, 1)

        # Panel B: Annual effective PoD accounting for revisit frequency
        wind_regimes = ['Low wind\n(<3 m/s)', 'Moderate\n(3-5 m/s)', 'High wind\n(>5 m/s)']
        flux_levels = [200, 300, 400]
        flux_labels = ['200 kg/h', '300 kg/h', '400 kg/h']

        x = np.arange(len(wind_regimes))
        width = 0.25

        for i, (flux, label) in enumerate(zip(flux_levels, flux_labels)):
            annual_pods = []
            for regime in ['low', 'moderate', 'high']:
                annual_pod = pod_model.effective_pod_annual(flux, regime)
                annual_pods.append(annual_pod)

            ax2.bar(x + i * width, annual_pods, width, label=label, alpha=0.8)

        ax2.set_xlabel('Wind Regime', fontweight='bold')
        ax2.set_ylabel('Annual Effective PoD', fontweight='bold')
        ax2.set_title('(B) Annual PoD by Emission Rate and Wind', fontweight='bold', pad=10)
        ax2.set_xticks(x + width)
        ax2.set_xticklabels(wind_regimes)
        ax2.legend(title='Emission flux', loc='upper right', frameon=True, shadow=True)
        ax2.grid(axis='y', alpha=0.3, linestyle=':')
        ax2.set_ylim(0, 1)

        plt.tight_layout()

        if save:
            plt.savefig(f'{self.output_dir}/figure_1_pod_curves.pdf', dpi=300)
            plt.savefig(f'{self.output_dir}/figure_1_pod_curves.png', dpi=300)

        return fig

    def figure_2_dominance_frontier(self, save: bool = True):
        """
        Figure 2: Dominance frontier in (p, s) space.

        Shows combinations of monitoring and sanctions that induce
        cooperation dominance for different cost levels.
        """
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))

        # Initialize model with baseline parameters
        base = BaseParameters(T0=5.0, R0=3.0, P0=1.0, S0=0.0)
        tech = TechnologyParameters(alpha=8.0, t0=0.5, beta=3.5, c0=0.8,
                                   eta=0.5, k_max=1.5, gamma=2.0, lambda_=0.7)
        game = GamePayoffs(base, tech)

        # Panel A: Frontier for θ = 1 (universal dominance)
        ax = axes[0]

        # Vary t_p and t_s, compute required p and s
        t_p_range = np.linspace(0, 1, 100)
        t_s_range = np.linspace(0, 1, 100)

        # Different cost levels
        t_c_values = [0.0, 0.3, 0.6, 0.9]
        colors_c = ['#d62728', '#ff7f0e', '#2ca02c', '#1f77b4']

        for t_c, color in zip(t_c_values, colors_c):
            # For each t_p, find minimum t_s that satisfies dominance
            t_s_min = []
            p_values = []

            for t_p in t_p_range:
                t = TechnologyVector(t_p, 0.0, t_c, 0.5)  # Start with t_s=0
                phi = game.dominance_condition(t, theta=1.0)

                # Binary search for minimum t_s
                if phi >= 0:
                    t_s_min.append(0.0)
                else:
                    # Find t_s such that Φ = 0
                    low, high = 0.0, 1.0
                    while high - low > 0.001:
                        mid = (low + high) / 2
                        t_test = TechnologyVector(t_p, mid, t_c, 0.5)
                        phi_test = game.dominance_condition(t_test, theta=1.0)
                        if phi_test >= 0:
                            high = mid
                        else:
                            low = mid
                    t_s_min.append(high)

                p_values.append(game.tech_funcs.p(t_p))

            s_values = [game.tech_funcs.s(ts) for ts in t_s_min]

            c_val = game.tech_funcs.c(t_c)
            ax.plot(p_values, s_values, label=f'c = {c_val:.2f}',
                   linewidth=2.5, color=color)

        ax.fill_between([0, 1], [0, 0], [10, 10], alpha=0.1, color='green',
                        label='Cooperation dominant')
        ax.text(0.7, 5, 'Cooperation\ndominant', fontsize=10, ha='center',
               color='darkgreen', weight='bold', alpha=0.7)

        ax.set_xlabel('Detection probability (p)', fontweight='bold')
        ax.set_ylabel('Expected sanction (s)', fontweight='bold')
        ax.set_title('(A) Dominance Frontier (θ = 1, varying cost)',
                    fontweight='bold', pad=10)
        ax.legend(loc='upper right', frameon=True, shadow=True)
        ax.grid(alpha=0.3, linestyle=':')
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 6)

        # Panel B: Impact of network effects
        ax = axes[1]

        # Fix cost, vary network
        t_c_fixed = 0.4
        t_k_values = [0.0, 0.3, 0.6, 0.9]
        colors_k = ['#8c564b', '#e377c2', '#7f7f7f', '#bcbd22']

        for t_k, color in zip(t_k_values, colors_k):
            t_s_min = []
            p_values = []

            for t_p in t_p_range:
                t = TechnologyVector(t_p, 0.0, t_c_fixed, t_k)
                phi = game.dominance_condition(t, theta=1.0)

                if phi >= 0:
                    t_s_min.append(0.0)
                else:
                    low, high = 0.0, 1.0
                    while high - low > 0.001:
                        mid = (low + high) / 2
                        t_test = TechnologyVector(t_p, mid, t_c_fixed, t_k)
                        phi_test = game.dominance_condition(t_test, theta=1.0)
                        if phi_test >= 0:
                            high = mid
                        else:
                            low = mid
                    t_s_min.append(high)

                p_values.append(game.tech_funcs.p(t_p))

            s_values = [game.tech_funcs.s(ts) for ts in t_s_min]

            k_val = game.tech_funcs.k(t_k)
            ax.plot(p_values, s_values, label=f'k = {k_val:.2f}',
                   linewidth=2.5, color=color)

        ax.set_xlabel('Detection probability (p)', fontweight='bold')
        ax.set_ylabel('Expected sanction (s)', fontweight='bold')
        ax.set_title('(B) Network Effects Lower Frontier (c fixed)',
                    fontweight='bold', pad=10)
        ax.legend(loc='upper right', frameon=True, shadow=True)
        ax.grid(alpha=0.3, linestyle=':')
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 6)

        plt.tight_layout()

        if save:
            plt.savefig(f'{self.output_dir}/figure_2_dominance_frontier.pdf', dpi=300)
            plt.savefig(f'{self.output_dir}/figure_2_dominance_frontier.png', dpi=300)

        return fig

    def figure_3_welfare_landscape(self, save: bool = True):
        """
        Figure 3: Welfare landscape over technology space.

        Shows how welfare varies with monitoring and sanctions for
        fixed cost-reduction and network levels.
        """
        fig, axes = plt.subplots(1, 2, figsize=(12, 5.5), subplot_kw={'projection': '3d'})

        base = BaseParameters(T0=5.0, R0=3.0, P0=1.0, S0=0.0)
        tech = TechnologyParameters(alpha=8.0, t0=0.5, beta=3.5, c0=0.8,
                                   eta=0.5, k_max=1.5, gamma=2.0, lambda_=0.7)
        planner = PlannerProblem(base, tech)
        game = GamePayoffs(base, tech)

        # Create grid
        t_p_vals = np.linspace(0, 1, 30)
        t_s_vals = np.linspace(0, 1, 30)
        T_P, T_S = np.meshgrid(t_p_vals, t_s_vals)

        # Panel A: Welfare surface
        ax = axes[0]
        welfare_grid = np.zeros_like(T_P)

        for i in range(T_P.shape[0]):
            for j in range(T_P.shape[1]):
                t = TechnologyVector(T_P[i, j], T_S[i, j], 0.5, 0.5)
                welfare_grid[i, j] = planner.welfare(t)

        surf = ax.plot_surface(T_P, T_S, welfare_grid, cmap='viridis',
                              edgecolor='none', alpha=0.9, antialiased=True)

        ax.set_xlabel('Monitoring (t_p)', fontweight='bold', labelpad=8)
        ax.set_ylabel('Sanctions (t_s)', fontweight='bold', labelpad=8)
        ax.set_zlabel('Welfare W(t)', fontweight='bold', labelpad=8)
        ax.set_title('(A) Welfare Surface', fontweight='bold', pad=15)
        fig.colorbar(surf, ax=ax, shrink=0.5, aspect=10)

        # Panel B: Cooperation rate surface
        ax = axes[1]
        rho_grid = np.zeros_like(T_P)

        for i in range(T_P.shape[0]):
            for j in range(T_P.shape[1]):
                t = TechnologyVector(T_P[i, j], T_S[i, j], 0.5, 0.5)
                rho_grid[i, j] = game.rho(t)

        surf = ax.plot_surface(T_P, T_S, rho_grid, cmap='plasma',
                              edgecolor='none', alpha=0.9, antialiased=True)

        ax.set_xlabel('Monitoring (t_p)', fontweight='bold', labelpad=8)
        ax.set_ylabel('Sanctions (t_s)', fontweight='bold', labelpad=8)
        ax.set_zlabel('Cooperation rate ρ', fontweight='bold', labelpad=8)
        ax.set_title('(B) Cooperation Rate', fontweight='bold', pad=15)
        fig.colorbar(surf, ax=ax, shrink=0.5, aspect=10)

        plt.tight_layout()

        if save:
            plt.savefig(f'{self.output_dir}/figure_3_welfare_landscape.pdf', dpi=300)
            plt.savefig(f'{self.output_dir}/figure_3_welfare_landscape.png', dpi=300)

        return fig

    def figure_4_methane_scenarios(self, save: bool = True):
        """
        Figure 4: Methane case study scenarios.
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

        # Initialize calibration
        calibration = MethaneCaseCalibration()

        # Panel A: Scenario comparison
        scenarios = calibration.scenario_analysis()

        x_pos = np.arange(len(scenarios))
        width = 0.35

        ax1.bar(x_pos - width/2, scenarios['Cooperation fraction ρ'],
               width, label='Cooperation rate ρ', alpha=0.8, color='#2ca02c')
        ax1.bar(x_pos + width/2, scenarios['PoD (p)'],
               width, label='Detection prob. p', alpha=0.8, color='#1f77b4')

        ax1.set_xlabel('Scenario', fontweight='bold')
        ax1.set_ylabel('Value', fontweight='bold')
        ax1.set_title('(A) Technology Scenarios: Cooperation & Detection',
                     fontweight='bold', pad=10)
        ax1.set_xticks(x_pos)
        ax1.set_xticklabels(scenarios['Scenario'], rotation=15, ha='right')
        ax1.legend(loc='upper left', frameon=True, shadow=True)
        ax1.grid(axis='y', alpha=0.3, linestyle=':')
        ax1.set_ylim(0, 1.1)

        # Panel B: Trade-off analysis
        # Show how increasing monitoring reduces required sanctions
        t_p_range = np.linspace(0.3, 0.9, 20)
        sens = SensitivityAnalysis(calibration.game)

        s_min_values = []
        for t_p in t_p_range:
            t = TechnologyVector(t_p, 0.5, 0.4, 0.3)
            s_min = sens.s_min(t, theta=1.0)
            s_min_values.append(s_min)

        p_values = [calibration.game.tech_funcs.p(tp) for tp in t_p_range]

        ax2.plot(p_values, s_min_values, linewidth=3, color='#d62728',
                label='Required sanction s_min')
        ax2.fill_between(p_values, 0, s_min_values, alpha=0.2, color='#d62728')

        # Mark current capability
        t_current = TechnologyVector(0.5, 0.4, 0.3, 0.2)
        p_current = calibration.game.tech_funcs.p(t_current.t_p)
        s_current = sens.s_min(t_current, theta=1.0)
        ax2.scatter([p_current], [s_current], s=200, color='black',
                   marker='*', zorder=5, label='Current GHGSat')

        ax2.set_xlabel('Detection probability (p)', fontweight='bold')
        ax2.set_ylabel('Minimum sanction (s)', fontweight='bold')
        ax2.set_title('(B) Monitoring-Sanction Trade-off (θ=1)',
                     fontweight='bold', pad=10)
        ax2.legend(loc='upper right', frameon=True, shadow=True)
        ax2.grid(alpha=0.3, linestyle=':')
        ax2.set_xlim(0.4, 1.0)
        ax2.set_ylim(0, max(s_min_values) * 1.1)

        # Add annotation
        ax2.annotate('Improving monitoring\nreduces enforcement\nrequirements',
                    xy=(0.75, 2.5), xytext=(0.6, 4.0),
                    arrowprops=dict(arrowstyle='->', lw=1.5, color='black'),
                    fontsize=9, ha='center', weight='bold')

        plt.tight_layout()

        if save:
            plt.savefig(f'{self.output_dir}/figure_4_methane_scenarios.pdf', dpi=300)
            plt.savefig(f'{self.output_dir}/figure_4_methane_scenarios.png', dpi=300)

        return fig

    def figure_5_prozorro_network_effects(self, save: bool = True):
        """
        Figure 5: ProZorro network effects analysis.
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

        # Initialize calibration
        calibration = ProZorroCaseCalibration()

        # Panel A: Network effect analysis
        network_df = calibration.network_effect_analysis()

        ax1.plot(network_df['t_k'], network_df['Network value k'],
                linewidth=2.5, color='#2ca02c', label='Network value k(t_k)',
                marker='o', markersize=4)
        ax1.plot(network_df['t_k'], network_df['Threshold reduction (1-λ)k'],
                linewidth=2.5, color='#ff7f0e', label='Threshold reduction (1-λ)k',
                linestyle='--', marker='s', markersize=4)

        ax1_twin = ax1.twinx()
        ax1_twin.plot(network_df['t_k'], network_df['Required p×s (θ=1)'],
                     linewidth=2.5, color='#d62728', label='Required enforcement (p×s)',
                     linestyle=':', marker='^', markersize=4)

        ax1.set_xlabel('Network technology (t_k)', fontweight='bold')
        ax1.set_ylabel('Network value / Threshold reduction', fontweight='bold', color='black')
        ax1_twin.set_ylabel('Required p×s', fontweight='bold', color='#d62728')
        ax1.set_title('(A) Network Effects Reduce Enforcement Requirements',
                     fontweight='bold', pad=10)

        # Combine legends
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax1_twin.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2,
                  loc='center right', frameon=True, shadow=True)

        ax1.grid(alpha=0.3, linestyle=':')
        ax1_twin.tick_params(axis='y', labelcolor='#d62728')

        # Panel B: Lambda sensitivity
        lambda_df = calibration.comparative_statics_lambda()

        ax2.plot(lambda_df['λ (free-rider capture)'], lambda_df['Cooperation rate ρ'],
                linewidth=3, color='#1f77b4', marker='o', markersize=6,
                label='Cooperation rate ρ')

        # Mark dominance threshold
        universal_dom = lambda_df[lambda_df['Universal dominance'] == True]
        if len(universal_dom) > 0:
            threshold_lambda = universal_dom['λ (free-rider capture)'].max()
            ax2.axvline(threshold_lambda, linestyle='--', color='red', linewidth=2,
                       alpha=0.7, label=f'Dominance threshold (λ ≤ {threshold_lambda:.2f})')
            ax2.fill_betweenx([0, 1], 0, threshold_lambda, alpha=0.1, color='green')

        ax2.set_xlabel('Free-rider capture fraction (λ)', fontweight='bold')
        ax2.set_ylabel('Cooperation rate (ρ)', fontweight='bold')
        ax2.set_title('(B) Lower λ Amplifies Network Effects',
                     fontweight='bold', pad=10)
        ax2.legend(loc='upper left', frameon=True, shadow=True)
        ax2.grid(alpha=0.3, linestyle=':')
        ax2.set_xlim(0.3, 1.0)
        ax2.set_ylim(0, 1.1)

        plt.tight_layout()

        if save:
            plt.savefig(f'{self.output_dir}/figure_5_prozorro_network.pdf', dpi=300)
            plt.savefig(f'{self.output_dir}/figure_5_prozorro_network.png', dpi=300)

        return fig

    def figure_6_monte_carlo_distributions(self, mc_results: pd.DataFrame, save: bool = True):
        """
        Figure 6: Monte Carlo distributions of optimal technologies.
        """
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))

        tech_vars = ['t_p_opt', 't_s_opt', 't_c_opt', 't_k_opt']
        titles = ['(A) Monitoring (t_p)', '(B) Sanctions (t_s)',
                 '(C) Cost Reduction (t_c)', '(D) Network (t_k)']
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

        for ax, var, title, color in zip(axes.flat, tech_vars, titles, colors):
            data = mc_results[var].dropna()

            # Histogram with KDE
            ax.hist(data, bins=30, density=True, alpha=0.6, color=color,
                   edgecolor='black', linewidth=0.5)

            # KDE overlay
            from scipy.stats import gaussian_kde
            if len(data) > 10:
                kde = gaussian_kde(data)
                x_range = np.linspace(data.min(), data.max(), 200)
                ax.plot(x_range, kde(x_range), linewidth=2.5, color='darkred',
                       label='KDE')

            # Statistics
            mean_val = data.mean()
            median_val = data.median()
            ax.axvline(mean_val, linestyle='--', color='blue', linewidth=2,
                      label=f'Mean: {mean_val:.3f}')
            ax.axvline(median_val, linestyle=':', color='green', linewidth=2,
                      label=f'Median: {median_val:.3f}')

            ax.set_xlabel('Technology intensity', fontweight='bold')
            ax.set_ylabel('Density', fontweight='bold')
            ax.set_title(title, fontweight='bold', pad=10)
            ax.legend(loc='upper right', frameon=True, shadow=True, fontsize=8)
            ax.grid(alpha=0.3, linestyle=':')

        plt.tight_layout()

        if save:
            plt.savefig(f'{self.output_dir}/figure_6_monte_carlo_distributions.pdf', dpi=300)
            plt.savefig(f'{self.output_dir}/figure_6_monte_carlo_distributions.png', dpi=300)

        return fig

    def figure_7_sobol_sensitivity(self, sobol_df: pd.DataFrame, save: bool = True):
        """
        Figure 7: Sobol sensitivity indices (tornado diagram).
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

        # Sort by total-order index
        sobol_sorted = sobol_df.sort_values('ST (total-order)', ascending=True)

        y_pos = np.arange(len(sobol_sorted))

        # Panel A: First-order vs Total-order
        ax1.barh(y_pos, sobol_sorted['S1 (first-order)'],
                height=0.4, alpha=0.8, color='#1f77b4', label='First-order (S1)')
        ax1.barh(y_pos, sobol_sorted['ST (total-order)'],
                height=0.4, alpha=0.8, color='#ff7f0e', label='Total-order (ST)',
                left=sobol_sorted['S1 (first-order)'])

        ax1.set_yticks(y_pos)
        ax1.set_yticklabels(sobol_sorted['Parameter'])
        ax1.set_xlabel('Sensitivity Index', fontweight='bold')
        ax1.set_title('(A) Sobol Indices: First-Order vs Total', fontweight='bold', pad=10)
        ax1.legend(loc='lower right', frameon=True, shadow=True)
        ax1.grid(axis='x', alpha=0.3, linestyle=':')

        # Panel B: Interaction effects
        sobol_sorted_interact = sobol_df.sort_values('Interaction (ST - S1)', ascending=True)
        y_pos2 = np.arange(len(sobol_sorted_interact))

        colors_interact = ['#2ca02c' if val > 0 else '#d62728'
                          for val in sobol_sorted_interact['Interaction (ST - S1)']]

        ax2.barh(y_pos2, sobol_sorted_interact['Interaction (ST - S1)'],
                height=0.6, alpha=0.8, color=colors_interact)

        ax2.set_yticks(y_pos2)
        ax2.set_yticklabels(sobol_sorted_interact['Parameter'])
        ax2.set_xlabel('Interaction Effect (ST - S1)', fontweight='bold')
        ax2.set_title('(B) Parameter Interaction Effects', fontweight='bold', pad=10)
        ax2.axvline(0, color='black', linewidth=1)
        ax2.grid(axis='x', alpha=0.3, linestyle=':')

        plt.tight_layout()

        if save:
            plt.savefig(f'{self.output_dir}/figure_7_sobol_sensitivity.pdf', dpi=300)
            plt.savefig(f'{self.output_dir}/figure_7_sobol_sensitivity.png', dpi=300)

        return fig

    def generate_all_figures(self, mc_results: Optional[pd.DataFrame] = None,
                           sobol_df: Optional[pd.DataFrame] = None):
        """Generate all figures for manuscript."""
        print("Generating publication-quality figures...")

        print("  Figure 1: PoD curves...")
        self.figure_1_pod_curves(save=True)

        print("  Figure 2: Dominance frontier...")
        self.figure_2_dominance_frontier(save=True)

        print("  Figure 3: Welfare landscape...")
        self.figure_3_welfare_landscape(save=True)

        print("  Figure 4: Methane scenarios...")
        self.figure_4_methane_scenarios(save=True)

        print("  Figure 5: ProZorro network effects...")
        self.figure_5_prozorro_network_effects(save=True)

        if mc_results is not None:
            print("  Figure 6: Monte Carlo distributions...")
            self.figure_6_monte_carlo_distributions(mc_results, save=True)

        if sobol_df is not None:
            print("  Figure 7: Sobol sensitivity...")
            self.figure_7_sobol_sensitivity(sobol_df, save=True)

        print("All figures generated successfully!")


if __name__ == "__main__":
    import os
    os.makedirs('../figures', exist_ok=True)

    generator = FigureGenerator(output_dir='../figures')

    # Generate core figures (1-5)
    generator.figure_1_pod_curves()
    generator.figure_2_dominance_frontier()
    generator.figure_3_welfare_landscape()
    generator.figure_4_methane_scenarios()
    generator.figure_5_prozorro_network_effects()

    # For figures 6-7, need to run Monte Carlo first (see monte_carlo.py)
    print("\nTo generate Figures 6-7, run monte_carlo.py first to generate data.")
    print("Then load the results and call:")
    print("  generator.figure_6_monte_carlo_distributions(mc_results)")
    print("  generator.figure_7_sobol_sensitivity(sobol_df)")

    plt.show()
