# Technology Bypass: Engineering Payoffs to Resolve Social Dilemmas

**Complete Reproducible Research Package**

This repository contains all code, data, analyses, and publication-ready materials for the manuscript:

> **Technology Bypass: Engineering Payoffs to Resolve Social Dilemmas**
> Authors: [To be completed]
> Date: November 18, 2025

---

## Overview

This research develops a game-theoretic framework showing how technological interventions can resolve social dilemmas by reconfiguring payoff structures, reducing dependence on slow institutional reforms. We apply the framework to two cases:

1. **Methane monitoring** with satellite detection (GHGSat) incorporating realistic PoD curves
2. **Public procurement** platform (Ukraine's ProZorro) with network effects and algorithmic enforcement

---

## Repository Structure

```
technology_bypass/
├── README.md                    # This file
├── MANUSCRIPT.md                # Camera-ready manuscript (English)
├── requirements.txt             # Python dependencies
│
├── src/                         # Source code
│   ├── core_model.py           # Game-theoretic framework
│   ├── case_methane.py         # Methane case study
│   ├── case_prozorro.py        # ProZorro case study
│   ├── monte_carlo.py          # Sensitivity analysis
│   ├── generate_figures.py     # Publication figures
│   └── run_all_analyses.py     # Master script
│
├── data/                        # Database and metadata
│   ├── DATABASE_INDEX.json     # Complete file index
│   └── README.md               # Database documentation
│
├── output/                      # Analysis results
│   ├── methane_*.csv           # Methane case tables
│   ├── prozorro_*.csv          # ProZorro case tables
│   ├── monte_carlo_results.csv # Monte Carlo results
│   ├── sobol_indices.csv       # Sobol sensitivity indices
│   └── EXECUTIVE_SUMMARY.txt   # Summary report
│
└── figures/                     # Publication-quality figures
    ├── figure_1_pod_curves.*   # PoD by wind conditions
    ├── figure_2_dominance_frontier.*
    ├── figure_3_welfare_landscape.*
    ├── figure_4_methane_scenarios.*
    ├── figure_5_prozorro_network.*
    ├── figure_6_monte_carlo_distributions.*
    └── figure_7_sobol_sensitivity.*
```

---

## Quick Start

### Installation

```bash
# Clone or download this repository
cd technology_bypass

# Install dependencies
pip install -r requirements.txt
```

### Run All Analyses

```bash
cd src
python run_all_analyses.py
```

This will:
1. Validate the core model
2. Run both case studies (methane & ProZorro)
3. Perform Monte Carlo and Sobol sensitivity analyses
4. Generate all 7 publication figures
5. Create comprehensive database and summary report

**Estimated runtime:** 10-30 minutes depending on sample sizes (configurable in `monte_carlo.py`)

### Run Individual Components

```bash
# Core model validation
python core_model.py

# Methane case study only
python case_methane.py

# ProZorro case study only
python case_prozorro.py

# Sensitivity analysis only
python monte_carlo.py

# Generate figures only (requires prior analyses)
python generate_figures.py
```

---

## Key Results

### Theoretical Contributions

1. **Explicit dominance conditions** for cooperation in symmetric 2×2 games with technology interventions
2. **Technology vector** formalization: **t** = (*t*<sub>*p*</sub>, *t*<sub>*s*</sub>, *t*<sub>*c*</sub>, *t*<sub>*k*</sub>) mapping to (*p*, *s*, *c*, *k*)
3. **Planner's problem** with heterogeneous agents and implementation costs
4. **Numerical characterization** (not closed-form) with existence and monotonicity proofs

### Empirical Findings

#### Methane Case (GHGSat)
- **Realistic PoD curves** by wind speed: 200-250 kg/h operational threshold
- **Trade-off elasticity**: 10% improvement in monitoring reduces sanction requirements by ~20%
- **Priority:** Enhance PoD (monitoring) over sanctions (enforcement)

#### ProZorro Case (Ukraine)
- **Correction:** NOT blockchain-based (open API + procedural enforcement)
- **Network effects critical:** Platform expansion > enforcement intensity
- **Lower λ** (free-rider capture) amplifies cooperation through network externalities

### Policy Implications

1. **Sharpen monitoring (*p*)** — invest in open data, calibrated PoD, independent validation
2. **Automate enforcement (*s*)** — accelerate procedural execution (not necessarily blockchain)
3. **Compress costs (*c*)** — subsidize modular mitigation technologies
4. **Leverage networks (*k*)** — prioritize adoption and interoperability

---

## Reproducibility

### Seed and Parameters

All analyses use **seed = 42** for reproducibility.

Key parameter ranges (Monte Carlo):
- *α* (monitoring steepness): [6, 12]
- *β* (sanction intensity): [2, 5]
- *η* (cost learning rate): [0.3, 0.7]
- *k*<sub>max</sub> (max network benefit): [0.5, 2.5]
- λ (free-rider capture): [0.5, 1.0]

### Sample Sizes

Default (testing):
- Monte Carlo: 500 samples
- Sobol: 200 base samples (3,600 total evaluations)

For publication-quality results, increase to:
- Monte Carlo: 2,000+ samples
- Sobol: 1,000+ base samples (18,000+ total evaluations)

Edit `monte_carlo.py` line ~370 to adjust.

---

## Core Model API

### Basic Usage

```python
from core_model import (
    BaseParameters, TechnologyParameters, TechnologyVector,
    GamePayoffs, PlannerProblem, SensitivityAnalysis
)

# Define base Prisoner's Dilemma
base = BaseParameters(T0=5.0, R0=3.0, P0=1.0, S0=0.0)

# Define technology parameters
tech = TechnologyParameters(
    alpha=8.0,      # Monitoring steepness
    t0=0.5,         # Detection inflection
    beta=3.5,       # Sanction intensity
    c0=0.8,         # Base cooperation cost
    eta=0.5,        # Learning rate
    k_max=1.5,      # Max network benefit
    gamma=2.0,      # Network growth
    lambda_=0.7     # Free-rider capture
)

# Create game instance
game = GamePayoffs(base, tech)

# Define technology vector
t = TechnologyVector(t_p=0.7, t_s=0.6, t_c=0.5, t_k=0.4)

# Check dominance
is_dominant = game.is_dominant(t, theta=1.0)  # For all types
rho = game.rho(t)  # Cooperation fraction

# Solve planner's problem
planner = PlannerProblem(base, tech)
t_opt, welfare_opt = planner.optimal_technology()
```

---

## Figures

All figures available in PDF (vector) and PNG (raster) formats:

1. **PoD Curves** — Detection probability by wind conditions and flux levels
2. **Dominance Frontier** — Monitoring-sanction combinations inducing cooperation
3. **Welfare Landscape** — 3D surfaces of welfare and cooperation rates
4. **Methane Scenarios** — Technology deployment impacts on cooperation
5. **ProZorro Network Effects** — How network benefits reduce enforcement needs
6. **Monte Carlo Distributions** — Parameter uncertainty quantification
7. **Sobol Sensitivity** — Global sensitivity indices

---

## Citation

If you use this code or data, please cite:

```
[Citation to be added upon publication]
```

---

## License

MIT License

Copyright (c) 2025 Technology Bypass Research Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## Contact

For questions, issues, or collaboration inquiries:

[Contact information to be added]

---

## Acknowledgments

This research incorporates:
- GHGSat technical specifications and independent PoD evaluations
- ProZorro institutional documentation (EBRD, Transparency International)
- BIS Working Papers on embedded supervision (Auer, 2019/2022)
- NASA CSDA methane monitoring validation studies

All references cited in MANUSCRIPT.md.

---

**Last updated:** November 18, 2025
**Version:** 1.0.0
**Status:** Camera-ready for publication
