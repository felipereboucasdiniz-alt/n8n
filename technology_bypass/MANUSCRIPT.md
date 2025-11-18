# Technology Bypass: Engineering Payoffs to Resolve Social Dilemmas

**Authors:** [To be completed]
**Affiliation:** [To be completed]
**Date:** November 18, 2025
**Keywords:** social dilemmas; algorithmic enforcement; methane monitoring; e-procurement; network externalities; probability of detection

---

## Abstract

Persistent social dilemmas—methane mitigation, public procurement integrity, digital inclusion—are often modeled as Prisoner's Dilemma games where the non-cooperative equilibrium is inefficient. We propose **Technology Bypass**: a mechanism through which technological interventions **reconfigure** game payoffs via four channels—(i) monitoring, (ii) sanctions, (iii) cost compression, and (iv) network externalities—reducing dependence on slow institutional reforms. We formalize a **technology vector** **t** = (*t*<sub>*p*</sub>, *t*<sub>*s*</sub>, *t*<sub>*c*</sub>, *t*<sub>*k*</sub>) and non-linear functions mapping technology to detection probability *p*(*t*<sub>*p*</sub>), cooperation cost *c*(*t*<sub>*c*</sub>), sanction severity *s*(*t*<sub>*s*</sub>), and network benefit *k*(*t*<sub>*k*</sub>). We derive **necessary and sufficient conditions** for (i) strict dominance of cooperation (C) and (ii) uniqueness of the cooperative equilibrium (*C*, *C*) in symmetric 2×2 games. We prove existence and monotonicity of the technology set inducing dominance, and formulate a **planner's problem** that chooses **t** to maximize social welfare with heterogeneous agents θ ∈ [0,1]. We calibrate two cases: (A) satellite methane monitoring (GHGSat) with **empirical Probability of Detection (PoD) curves** varying by wind speed and viewing geometry; (B) Ukraine's public procurement platform (**ProZorro**), correctly characterized as an **open, blockchain-like system—not proprietary blockchain**—featuring transparency and algorithmic auditing. In both cases, we demonstrate how marginal increases in monitoring (*p*) **elastically reduce** minimum required sanctions. Policy implications prioritize investments in **data openness/sensing** and **procedural automation** (not necessarily on-chain), plus targeted subsidies for cost compression.

---

## 1. Introduction

Classic social dilemmas exhibit misalignment between individual rationality and collective optimum. Traditional institutional responses—treaties, intensive monitoring, repeated-game mechanisms—face high enforcement costs and trust deficits. We propose **Technology Bypass**: **modular technological interventions** that directly alter game **payoffs**, making cooperation **incentive-compatible** even without extensive prior regulatory reform.

### Contributions

1. We formalize **t** = (*t*<sub>*p*</sub>, *t*<sub>*s*</sub>, *t*<sub>*c*</sub>, *t*<sub>*k*</sub>) and realistic non-linear functions (logistic, exponential, saturation) mapping technology to (*p*, *c*, *s*, *k*).

2. We derive **explicit conditions** (in the form of inequalities) for **dominance** of C and **uniqueness** of the cooperative equilibrium, avoiding unwarranted claims of "closed-form" algebraic solutions for *t*\*.

3. We define a **planner problem with heterogeneity** (θ), obtaining an **endogenous cutoff** of cooperating types, population fraction ρ(**t**), and welfare functional *W*(**t**).

4. We propose **reproducible calibration** (parameters, ranges, seed) and correct empirical framings (ProZorro non-blockchain; PoD as curves, not scalars).

**Roadmap.** Section 2 reviews related literature. Section 3 presents the model. Section 4 incorporates heterogeneity and the planner's problem. Section 5 calibrates both empirical cases. Section 6 presents sensitivity analysis. Section 7 discusses policy implications. Section 8 concludes.

---

## 2. Related Literature

Our framework articulates: (i) institutional economics (technology as **partial substitute** for enforcement); (ii) games with monitoring (perfect/imperfect) and sanctions; (iii) **embedded supervision**—compliance incorporated into infrastructure. For (iii), we follow **Auer (BIS Working Paper 811, 2019; revised 2022/SSRN)**, who models how market/technological arrangements internalize regulatory supervision, reducing dependence on traditional intermediaries.

---

## 3. Model

### 3.1 Environment and Notation

Consider a symmetric 2×2 game with actions *a*<sub>*i*</sub> ∈ {*C*, *D*}. **Baseline payoffs** (no technology) satisfy the Prisoner's Dilemma ordering: *T*<sub>0</sub> > *R*<sub>0</sub> > *P*<sub>0</sub> > *S*<sub>0</sub>. We introduce a **technology vector** **t** = (*t*<sub>*p*</sub>, *t*<sub>*s*</sub>, *t*<sub>*c*</sub>, *t*<sub>*k*</sub>) ∈ [0,1]<sup>4</sup> operating through four channels:

- **Monitoring:**
  *p*(*t*<sub>*p*</sub>) = 1 / (1 + exp(−*α*(*t*<sub>*p*</sub> − *t*<sub>0</sub>))), *α* > 0, *t*<sub>0</sub> ∈ (0,1).

- **Cooperation cost:**
  *c*(*t*<sub>*c*</sub>) = *c*<sub>0</sub> exp(−*η* *t*<sub>*c*</sub>), *η* > 0.

- **Sanction severity:**
  *s*(*t*<sub>*s*</sub>) = *β* *t*<sub>*s*</sub>, *β* > 0.

- **Network externality:**
  *k*(*t*<sub>*k*</sub>) = *k*<sub>max</sub>(1 − exp(−*γ* *t*<sub>*k*</sub>)), *γ* > 0.

**Fixed parameters:** *α*, *t*<sub>0</sub>, *η*, *β*, *γ*, *c*<sub>0</sub>, *k*<sub>max</sub>, (*T*<sub>0</sub>, *R*<sub>0</sub>, *P*<sub>0</sub>, *S*<sub>0</sub>). Define PD gaps: Δ<sub>*TR*</sub> = *T*<sub>0</sub> − *R*<sub>0</sub> > 0, Δ<sub>*PS*</sub> = *P*<sub>0</sub> − *S*<sub>0</sub> > 0.

### 3.2 Modified Payoff Matrix

Sanctions apply **only** to defectors (no false positives in baseline), and network benefit *k* is captured **fully** when both cooperate and **partially** (fraction λ ∈ [0,1]) by a free-rider interacting with a cooperator. Thus:

**Payoffs:**

- (*C*, *C*): *R*′(**t**, θ) = *R*<sub>0</sub> + *k*(*t*<sub>*k*</sub>) − θ *c*(*t*<sub>*c*</sub>)
- (*D*, *C*): *T*′(**t**) = *T*<sub>0</sub> + λ *k*(*t*<sub>*k*</sub>) − *p*(*t*<sub>*p*</sub>) *s*(*t*<sub>*s*</sub>)
- (*C*, *D*): *S*′(**t**, θ) = *S*<sub>0</sub> − θ *c*(*t*<sub>*c*</sub>)
- (*D*, *D*): *P*′(**t**) = *P*<sub>0</sub> − *p*(*t*<sub>*p*</sub>) *s*(*t*<sub>*s*</sub>)

where θ ∈ [0,1] indexes heterogeneity (cooperation costs increase with θ).

**Extension (optional):** False positives can be modeled via ε(*t*<sub>*p*</sub>) ∈ [0, ε̄), adding −ε(*t*<sub>*p*</sub>) *s*(*t*<sub>*s*</sub>) to the cooperator's payoff in (*C*, *D*).

### 3.3 Dominance and Uniqueness

**Proposition 1 (Dominance condition).**
For a given type θ, C is **strictly dominant** if and only if

1. *R*′(**t**, θ) > *T*′(**t**) ⟺ *p*(*t*<sub>*p*</sub>) *s*(*t*<sub>*s*</sub>) > Δ<sub>*TR*</sub> + θ *c*(*t*<sub>*c*</sub>) − (1 − λ) *k*(*t*<sub>*k*</sub>)
2. *S*′(**t**, θ) > *P*′(**t**) ⟺ *p*(*t*<sub>*p*</sub>) *s*(*t*<sub>*s*</sub>) > Δ<sub>*PS*</sub> + θ *c*(*t*<sub>*c*</sub>)

Hence, a **necessary and sufficient** condition is

$$
p(t_p) s(t_s) > \max\{\Delta_{TR} - (1-\lambda)k(t_k), \Delta_{PS}\} + \theta c(t_c). \tag{1}
$$

**Proposition 2 (Uniqueness of (*C*, *C*) equilibrium in symmetric 2×2 game).**
In the above setting, (*C*, *C*) is the **unique** Nash equilibrium if and only if C is strictly dominant for both players; i.e., inequality (1) holds **for all relevant types**. *Sketch:* In symmetric 2×2 games, uniqueness of (*C*, *C*) excludes (*D*, *D*) and mixed equilibria, requiring C to be the best response to both C and D for any player. □

**Remarks.**

1. *k*(*t*<sub>*k*</sub>) **reduces** the threshold if the free-rider captures less than 100% of the benefit (λ < 1); when λ = 1, *k* cancels in condition (i) and remains irrelevant for dominance (but not for welfare).
2. Condition (1) reveals **technical trade-offs**: increasing *p* or *s* "substitutes" for reducing *c*.

### 3.4 Existence, Monotonicity, and Threshold Surface

Define

$$
\Phi(\mathbf{t}, \theta) \equiv p(t_p) s(t_s) - \theta c(t_c) - \max\{\Delta_{TR} - (1-\lambda)k(t_k), \Delta_{PS}\}.
$$

Under the functional forms above, *p* and *s* are **increasing-concave** in *t*<sub>*p*</sub>, *t*<sub>*s*</sub>; *c* is **decreasing-convex** in *t*<sub>*c*</sub>; *k* is **increasing-concave** in *t*<sub>*k*</sub>. Hence Φ is **strictly increasing** in *t*<sub>*p*</sub>, *t*<sub>*s*</sub>, *t*<sub>*k*</sub> (if λ < 1) and strictly **decreasing** in *t*<sub>*c*</sub>. The set {**t**: Φ(**t**, θ) ≥ 0} is **non-empty** (by *t*<sub>*p*</sub> = *t*<sub>*s*</sub> = *t*<sub>*k*</sub> = 1, *t*<sub>*c*</sub> = 1 sufficiently large) and **upper-closed**. This induces a **threshold surface** in [0,1]<sup>4</sup> for each θ. (Proof in Appendix A.)

### 3.5 Numerical Solution (Instead of "Closed Form")

Given the transcendence of Φ = 0 (logistic × linear vs. exponential), we solve Φ(**t**, θ̄) = 0 **numerically** for the target type θ̄ (e.g., θ̄ = 1 for dominance across the entire population) via **bisection** or **Newton's method** along a minimum-cost trajectory (Section 4.3). Convergence is guaranteed by monotonicity (Appendix A).

---

## 4. Heterogeneity and Planner's Problem

### 4.1 Types and Individual Decision

With θ ∼ U[0,1], an agent will cooperate **regardless of beliefs** (dominance) if Φ(**t**, θ) ≥ 0. Define the **cutoff**:

$$
\theta^*(\mathbf{t}) \equiv \max\left\{0, \min\left\{1, \frac{p(t_p) s(t_s) - \max\{\Delta_{TR} - (1-\lambda)k(t_k), \Delta_{PS}\}}{c(t_c)}\right\}\right\}. \tag{2}
$$

The fraction of cooperators by dominance is ρ(**t**) = θ\*(**t**). The expected θ among cooperators is 𝔼[θ | θ ≤ ρ] = ρ/2.

### 4.2 Expected Welfare (Random Matching)

Under random matching, social utility per pair is

$$
\begin{aligned}
\mathcal{W}_{\text{pair}}(\mathbf{t})
&= \rho^2 \Big(2(R_0 + k) - \rho c\Big) \\
&\quad + 2\rho(1-\rho)\Big(S_0 + T_0 + \lambda k - p s - \tfrac{\rho}{2}c\Big) \\
&\quad + (1-\rho)^2 \, 2(P_0 - p s),
\end{aligned}
\tag{3}
$$

where *k* = *k*(*t*<sub>*k*</sub>), *c* = *c*(*t*<sub>*c*</sub>), *p* = *p*(*t*<sub>*p*</sub>), *s* = *s*(*t*<sub>*s*</sub>). (The expectation uses 𝔼[θ | θ ≤ ρ] = ρ/2.)

### 4.3 Planner's Problem

The planner chooses **t** to maximize

$$
W(\mathbf{t}) \equiv \mathcal{W}_{\text{pair}}(\mathbf{t}) - \phi(\mathbf{t}), \quad \phi(\mathbf{t}) = \kappa_p t_p^2 + \kappa_s t_s^2 + \kappa_c t_c^2 + \kappa_k t_k^2, \tag{4}
$$

subject to 0 ≤ *t*<sub>*j*</sub> ≤ 1. This program is **globally** well-posed (compact domain). The **KKT first-order conditions** imply that, when the planner enforces ρ = 1 (universal dominance), the minimum-cost solution solves min *ϕ*(**t**) s.t. Φ(**t**,1) ≥ 0, obtainable via **approximate convex programming** in variables (*p*, *s*, *c*, *k*) monotonically linked to **t**. (Details in Appendix B.)

---

## 5. Empirical Calibration (Design and Factual Corrections)

### 5.1 Case A: Methane (GHGSat) and Realistic PoD

**Context.**
GHGSat reports a typical threshold of **~100 kg/h** in promotional materials; recent independent evaluations indicate that **atmospheric conditions and geometry** elevate the **operational threshold** to **≈200–250 kg/h** or more, and that **PoD** (Probability of Detection) must be treated as a **curve** (50%/90%) rather than a scalar. We incorporate this heterogeneity by calibrating *p*(*t*<sub>*p*</sub>) from PoD curves by wind speed.

**Mapping.**

- We define *t*<sub>*p*</sub> as an **operational index** synthesizing sensor + conditions (resolution, wind). We assign *p*(*t*<sub>*p*</sub>) to the **PoD at 90%** for the operative wind quantile (e.g., 3–4 m/s).
- For illustration, we take PoD<sub>90</sub> ≈ 0.8 for >200 kg/h (varies by scene), consistent with 2024–2025 evaluations reporting **typical performance** around 200 kg/h and reviews indicating effective threshold near 250 kg/h in some scenarios.

**Sanctions (*s*(*t*<sub>*s*</sub>)).**
We model *s* as **expected economic penalty** (fines × enforcement probability + reputational cost), scaled by *t*<sub>*s*</sub> (audit trail quality, SLA response time, integration with regulatory agencies).

**Costs (*c*(*t*<sub>*c*</sub>)).**
*c*<sub>0</sub> is the marginal mitigation cost (capture/sealing); *η* captures learning-by-doing and modularity. Subsidies/credit lines "pull" *t*<sub>*c*</sub> down via *η*.

**Numerical Example (Normalized).**
*T*<sub>0</sub> = 5, *R*<sub>0</sub> = 3, *P*<sub>0</sub> = 1, *S*<sub>0</sub> = 0 ⇒ Δ<sub>*TR*</sub> = 2, Δ<sub>*PS*</sub> = 1. Consider λ = 1 (symmetric network benefit) and *c*(*t*<sub>*c*</sub>) = 0.4. For θ̄ = 1, (1) requires *p* *s* > max{2,1} + 0.4 = 2.4.

- If *p* = 0.8, we need *s* > 3.0.
- Increasing *p* to 0.9 (improved PoD) reduces the minimum to *s* > 2.67.

**Implication.**
Rather than claiming "closed-form" for *t*\*, policy should target **combinations of (*p* ↑) and (*s* ↑)** (and (*c* ↓)) satisfying (1) at minimum cost *ϕ*(**t**), recognizing the **curvature** of empirical PoD functions.

### 5.2 Case B: Public Procurement (ProZorro), Without Blockchain

**Factual Correction.**
ProZorro is an **open e-procurement system** with hybrid architecture (**state platform + certified private marketplaces + watchdogs**), often described as "**blockchain-like**" for its immutability/openness properties, but **does not use proprietary blockchain**. Sanctions (e.g., disqualification/debarment) are not smart-contract auto-executing; they arise from **procedural rules and auditing** (DoZorro, algorithmic analyses) with **response times** shorter than *status quo ante*.

**Mapping.**

- *p*(*t*<sub>*p*</sub>) ≈ 1 for records and logs (near-perfect detection of simple fraud/documented collusion), but with **false positive/negative rates** dependent on algorithm scope.
- *s*(*t*<sub>*s*</sub>) represents severity × speed of exclusion/penalty (procedural, not on-chain).
- *k*(*t*<sub>*k*</sub>) captures **network externality** (more participants → higher competition → greater value), with λ < 1 expected (free-rider benefits less than cooperative legitimate bidding).

**Consequence for (1).**
Since (1 − λ)*k*(*t*<sub>*k*</sub>) > 0, the term −(1 − λ)*k* **reduces** the required threshold of *p* *s*; moreover, very high *p* and moderate *s* may already generate dominance for a wide range of θ. Institutional evidence and independent evaluations reinforce the role of transparency and modular design for welfare gains.

---

## 6. Sensitivity and Reproducible Quantitative Analysis

### 6.1 Causal Linkages and Local Elasticities

The critical condition is *s*<sub>min</sub>(**t**, θ) = (max{Δ<sub>*TR*</sub> − (1 − λ)*k*, Δ<sub>*PS*</sub>} + θ *c*) / *p*. Hence ∂*s*<sub>min</sub>/∂*p* < 0, ∂*s*<sub>min</sub>/∂*c* > 0, ∂*s*<sub>min</sub>/∂*k* < 0 if λ < 1. For the logistic,

$$
\frac{\partial p}{\partial \alpha} = (t_p - t_0) p(1 - p) \quad \Rightarrow \quad \underbrace{\frac{\partial \ln s_{\min}}{\partial \ln \alpha}}_{E_{s,\alpha}} = -\alpha (t_p - t_0)(1 - p). \tag{5}
$$

**Example (illustrative):** *α* = 8, *t*<sub>*p*</sub> − *t*<sub>0</sub> = 0.1, *p* ≈ 0.69 ⇒ *E*<sub>*s*,*α*</sub> ≈ −0.25. Thus **10%** increase in *α* reduces *s*<sub>min</sub> by **≈2.5%** at this point—the effect can be larger when *p* is lower (steepest region of the logistic).

### 6.2 Monte Carlo Design

- **Distributions:** *α* ∼ U[6,12], *t*<sub>0</sub> ∼ U[0.4,0.6], *η* ∼ U[0.3,0.7], *β* ∼ U[2,5], λ ∼ U[0.5,1], *k*<sub>max</sub> ∼ U[0.5,2], *c*<sub>0</sub> ∼ U[0.5,1.5].
- **Steps:** (i) Sample parameters; (ii) fix **t** on grids from 0.0 to 1.0; (iii) compute ρ(**t**) via (2); (iv) evaluate *W*(**t**) in (4); (v) retain **t**<sup>\*</sup> = arg max *W*.
- **Reproducibility:** Publish seed, notebook, and employed PoD curves (MiQ; NASA/PI evaluations; 2024–2025 field studies).

---

## 7. Policy Implications

1. **Sharpen (*p*)** — prioritize **open data/calibrated PoD** (validation protocols, uncertainty disclosure, independent benchmarking). In methane, incorporate PoD curves by wind and geometry into MRV rules and certification; this raises effective *p* and reduces *s*<sub>min</sub>.

2. **Automate (*s*) without blockchain fetishization** — accelerate **procedural tracking and execution** (exclusion lists, algorithmic audits with due process, SLA response), which raises *t*<sub>*s*</sub> and the product *p* *s*. For ProZorro, the gain does not depend on smart contracts, but on **open and verifiable architecture**.

3. **Cost compression (*c*)** — subsidies/credit lines for modular mitigation technologies reduce *c*(*t*<sub>*c*</sub>) **exponentially** (via *η*), relaxing (1).

4. **Leverage (*k*)** — mass-adoption and interoperability policies (*t*<sub>*k*</sub>) expand network value and, if λ < 1, reduce the required threshold of *p* *s*.

---

## 8. Conclusion

The **Technology Bypass** framework articulates, in a **rigorous and verifiable** manner, how technology **reconfigures payoffs** in social dilemmas. By replacing the claim of "closed-form" solution with **implicit characterization + numerical solution**, and by calibrating with **realistic PoD** and **correct institutional architectures**, we show clear conditions for (i) dominance of C and (ii) uniqueness of (*C*, *C*), plus a planner problem that internalizes heterogeneity and implementation costs. Policy recommendations are concrete: **open and sharpen monitoring**, **automate procedural enforcement**, **reduce marginal costs**, and **scale networks**. These investments move the economy into the region Φ(**t**, θ) ≥ 0 faster than isolated legal reforms, and with **greater quantitative predictability**.

---

## References

- **Embedded supervision.** Auer, R. (2019). *BIS Working Paper 811*; revised 2022/SSRN.
- **PoD/Methane.** MiQ (2024) *Updated Guidance*; NASA CSDA (2024–2025) *Evaluation/PI Report*; McLinden et al. (2024) *JGR-Atmospheres*.
- **GHGSat (technical specs).** Corporate pages.
- **ProZorro.** EBRD *Law in Transition* (2025); Transparency International (2017); OPSI/OECD.

---

## Appendix A: Mathematical Properties

### A.1 Monotonicity and Existence

Since *p*′<sub>*t*<sub>*p*</sub></sub> = *α* *p*(1 − *p*) > 0, *s*′<sub>*t*<sub>*s*</sub></sub> = *β* > 0, *c*′<sub>*t*<sub>*c*</sub></sub> = −*η* *c* < 0, *k*′<sub>*t*<sub>*k*</sub></sub> = *γ*(*k*<sub>max</sub> − *k*) > 0, it follows that Φ increases in *t*<sub>*p*</sub>, *t*<sub>*s*</sub>, *t*<sub>*k*</sub> (if λ < 1) and decreases in *t*<sub>*c*</sub>. For **t** = (1,1,1,1), Φ is sufficiently large; for (0,0,0,0), it is negative. By continuity, there exists **t** such that Φ = 0.

### A.2 Uniqueness of (*C*, *C*)

In a symmetric 2×2 game, the best response to C is C if *R*′ > *T*′ and the best response to D is C if *S*′ > *P*′. Uniqueness of (*C*, *C*) requires both strict; otherwise, there exists (*D*, *D*) or a mixed equilibrium. This is equivalent to **strict dominance** (Proposition 2).

### A.3 Algorithm for Φ(**t**, θ̄) = 0 with Minimum Cost

Solve min<sub>**t**</sub> *ϕ*(**t**) s.t. Φ(**t**, θ̄) ≥ 0. Since Φ increases in *t*<sub>*p*</sub>, *t*<sub>*s*</sub>, *t*<sub>*k*</sub> and decreases in *t*<sub>*c*</sub>, a **projection method** finds the lowest-cost **t** on the frontier: (i) search maximum admissible *t*<sub>*c*</sub> minimizing *c*; (ii) adjust *t*<sub>*p*</sub>, *t*<sub>*s*</sub>, *t*<sub>*k*</sub> by joint bisection until Φ = 0; (iii) verify KKT.

---

## Appendix B: Planner, FOCs, and Trade-Offs

The FOCs (with multipliers μ ≥ 0 for Φ ≥ 0) imply:

$$
2\kappa_j t_j = \mu \, \partial_{t_j}\Phi \quad (j \in \{p, s, c, k\}).
$$

Since ∂<sub>*t*<sub>*p*</sub></sub>Φ = *α* *p*(1 − *p*) *s* > 0, ∂<sub>*t*<sub>*s*</sub></sub>Φ = *p* *β* > 0, ∂<sub>*t*<sub>*c*</sub></sub>Φ = −θ *c*′ = *η* θ *c* > 0 (affects Φ negatively), ∂<sub>*t*<sub>*k*</sub></sub>Φ = (1 − λ)*k*′ > 0; the allocation rule invests relatively more in the channel with **highest marginal gain per cost** (∂<sub>*t*<sub>*j*</sub></sub>Φ / (2*κ*<sub>*j*</sub> *t*<sub>*j*</sub>)).

---

## Appendix C: Calibration (Practical Details)

**Methane.**
PoD curves: use MiQ tables (50%/90%) and NASA/PI reports to map *t*<sub>*p*</sub> ↦ *p* by wind bins and SNR; normalize *s* by prevailing fines + reputational damage; *c* by marginal mitigation cost per tCO<sub>2</sub>e.

**ProZorro.**
Open architecture, auditable logs, DoZorro; *p* high; *s* via disqualification rules with defined timelines; *k* increases with supplier participation.

---

## Tables and Figures

### Table 1: Parameter Calibration Summary

| Parameter      | Methane Case      | ProZorro Case     | Interpretation                                       |
| -------------- | ----------------- | ----------------- | ---------------------------------------------------- |
| *α*            | 6.0               | 5.0               | Steepness of PoD/detection logistic                  |
| *t*<sub>0</sub> | 0.35              | 0.45              | Inflection point of detection curve                  |
| *β*            | 4.0               | 3.0               | Maximum sanction severity                            |
| *c*<sub>0</sub> | 1.0               | 0.6               | Baseline cooperation cost                            |
| *η*            | 0.6               | 0.3               | Learning/subsidy effect on cost                      |
| *k*<sub>max</sub> | 0.5               | 2.5               | Maximum network benefit                              |
| *γ*            | 1.5               | 2.5               | Network effect growth rate                           |
| λ              | 0.8               | 0.5               | Free-rider network benefit capture                   |

### Figure 1: PoD Curves by Wind Conditions (GHGSat)

*See `figures/figure_1_pod_curves.pdf`*

**Description:** Panel (A) shows PoD as a function of emission flux for different wind speeds (2.0, 3.5, 5.0, 7.0 m/s), illustrating how atmospheric conditions affect detection capability. Panel (B) displays annual effective PoD for different flux levels (200, 300, 400 kg/h) across wind regimes, accounting for satellite revisit frequency.

### Figure 2: Dominance Frontier in (*p*, *s*) Space

*See `figures/figure_2_dominance_frontier.pdf`*

**Description:** Panel (A) depicts the minimum required sanction *s* for universal dominance (θ = 1) as a function of detection probability *p*, for different cooperation cost levels. Lower costs shift the frontier down. Panel (B) shows how network effects *k* reduce enforcement requirements.

### Figure 3: Welfare Landscape

*See `figures/figure_3_welfare_landscape.pdf`*

**Description:** 3D surface plots showing (A) welfare *W*(**t**) and (B) cooperation rate ρ(**t**) as functions of monitoring and sanction intensities.

### Figure 4: Methane Case Scenarios

*See `figures/figure_4_methane_scenarios.pdf`*

**Description:** Panel (A) compares cooperation rates and detection probabilities across deployment scenarios (baseline, current GHGSat, enhanced monitoring, full deployment). Panel (B) illustrates the monitoring-sanction trade-off: improving *p* elastically reduces required *s*.

### Figure 5: ProZorro Network Effects

*See `figures/figure_5_prozorro_network.pdf`*

**Description:** Panel (A) demonstrates how increasing network technology *t*<sub>*k*</sub> raises network value *k* and reduces required enforcement *p* × *s*. Panel (B) shows sensitivity to free-rider capture fraction λ: lower λ amplifies cooperation through network effects.

### Figure 6: Monte Carlo Distributions

*See `figures/figure_6_monte_carlo_distributions.pdf`*

**Description:** Histograms with kernel density estimates for optimal technology intensities (*t*<sub>*p*</sub>, *t*<sub>*s*</sub>, *t*<sub>*c*</sub>, *t*<sub>*k*</sub>) across parameter uncertainty. Mean and median values indicated.

### Figure 7: Sobol Sensitivity Indices

*See `figures/figure_7_sobol_sensitivity.pdf`*

**Description:** Panel (A) tornado diagram showing first-order (S1) and total-order (ST) Sobol indices, ranking parameters by influence on welfare. Panel (B) displays interaction effects (ST − S1).

---

## Data Availability

All code, data, and analyses are available in the supplementary materials:

- **Source code:** `src/` directory (core_model.py, case_methane.py, case_prozorro.py, monte_carlo.py, generate_figures.py)
- **Results:** `output/` directory (CSV tables, JSON policy files)
- **Figures:** `figures/` directory (PDF and PNG formats)
- **Database index:** `data/DATABASE_INDEX.json`
- **Reproducibility seed:** 42

To replicate all results:

```bash
cd technology_bypass/src
python run_all_analyses.py
```

---

## Acknowledgments

[To be completed]

---

## Author Contributions

[To be completed]

---

## Competing Interests

The authors declare no competing interests.

---

**END OF MANUSCRIPT**
