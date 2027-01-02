# Evidence-Informed Attraction & Relationship Friction Model (Heuristic Calibration)

A free, zero-dependency, 100% local relationship assessment tool implementing the **Multi-Stage Hypergamous Attraction Model** with full parameter provenance disclosure, continuous status-parity kinks, dual time-decay blending, compounded annual-hazard scenario projections, post-pairing qualitative maintenance check-ins, and hardened multi-case benchmarking.

> **Epistemic Scope:** This tool is an **evidence-informed heuristic calibration**, not an empirically fitted individual forecasting engine. Across 43 longitudinal studies ($N = 11{,}196$ couples), baseline individual traits explain at most $\le 18\%$ of follow-up satisfaction, and pre-date machine-learning models explain $\sim 0\%$ of unique dyadic desire before interaction. Every constant in the model is explicitly audited in the [Parameter Provenance Table](#parameter-provenance-table) below as a `published_estimate`, `translated_proxy`, or `heuristic_prior`.

## 1-Click Launch & Offline Download (No CLI or Python Required)

**Romantic Attraction & Relationship Friction Model**
- **Run Instantly (GitHub Pages — 100% Local in Browser):** [https://nate-codes.github.io/models-of-attraction/](https://nate-codes.github.io/models-of-attraction/)
- **1-Click Offline Download (Windows / Mac / Linux):** [Download AttractionModel.html](https://github.com/nate-codes/models-of-attraction/releases/latest/download/AttractionModel.html) — Double-clicking the downloaded file opens the full app completely offline with zero OS security warnings, zero CDN calls, and exact numerical parity with the Python CLI.

**Companion App: Male-Male Friendship Longevity & Satisfaction Model**
- **Run Instantly (GitHub Pages — 100% Local in Browser):** [https://nate-codes.github.io/models-of-attraction/friendships.html](https://nate-codes.github.io/models-of-attraction/friendships.html)
- **1-Click Offline Download (Windows / Mac / Linux):** [Download MaleFriendshipModel.html](https://github.com/nate-codes/models-of-attraction/releases/latest/download/MaleFriendshipModel.html) *(published on the next version release tag, or click **Save Offline HTML** directly inside the live app)* — Both web apps include a subtle topbar switcher link (`index.html` ↔ `friendships.html`) for seamless local and GitHub Pages navigation.

---

## Contents

- [Features and Minimalist 3-Dial Results View](#features-and-minimalist-3-dial-results-view)
- [Quick Start and CLI Flags](#quick-start-and-cli-flags)
- [Mathematical Specification (v2 Multi-Stage Model)](#mathematical-specification-v2-multi-stage-model)
- [Parameter Provenance Table](#parameter-provenance-table)
- [Where Quantitative Modeling Ends (Empirical Predictive Ceilings)](#where-quantitative-modeling-ends-empirical-predictive-ceilings)
- [References and Citation Audit](#references-and-citation-audit)
- [What Changed from v1](#what-changed-from-v1)
- [Companion Model: Male-Male Friendship Longevity and Satisfaction Model](#companion-model-male-male-friendship-longevity-and-satisfaction-model)

---

## Features and Minimalist 3-Dial Results View

- **100% Local & Private:** Single-file offline web app (`index.html`) + pure Python 3.8+ standard-library CLI (`evidence_based_attraction_hypergamy_model_cli.py`). Zero external packages, zero CDNs, zero telemetry.
- **Progressive-Disclosure Inputs & Zero-Friction Skipping:** Core traits (`A`, `S`, `W`, `I`), acquaintance duration, employment, and pre-intimacy-safe chemistry (`E_phys` vs. optional `E_sex`) appear up front; advanced moderators (`tau`, `R0`, crossover persistence, `--decay-mode`, `midlife_gray_divorce`, cultural norms, and post-pairing maintenance check-ins) sit cleanly inside a collapsible **Model Settings & Relationship Context** panel. Every skipped field is transparently flagged in `Data Completeness %`.
- **Minimalist 3-Arc Summary Screen (`index.html` & Companion CLI Summary):**
  1. **Card 1 — Satisfaction & Attraction:** Clean semi-circular SVG arc showing predicted satisfaction ($S_{\text{pred}}/10$), an optional contrasting hollow dot marker at actual satisfaction ($S_{\text{actual}}$), muted semantic status pill, dynamic vs. static attraction footer, and a `Pre-intimacy ±1.0 pt` chip whenever `E_sex` is skipped.
  2. **Card 2 — Long-Term Outlook:** Leads with an honest qualitative **Structural Friction Tier** (`Low`, `Moderate`, `Elevated`, `High`) paired with a translucent shaded arc band spanning the wide approximate 10-year heuristic range (bounded by the $\le 18\%$ baseline longitudinal $R^2$ ceiling) rather than a false-precision single needle.
  3. **Card 3 — Signal Check:** Automatically adapts across three modes: (a) **N = 1 Divergence Arc** (`Actual - Predicted` scaled by $\sigma_{\text{ref}} = 1.6$), (b) **Data Completeness Ring** when actual ratings are skipped, or (c) **Benchmark Skill Score** when $N \ge 5$ longitudinal cases are loaded via CSV/JSON (with automatic small-sample $N < 20$ and concurrent halo bias warning chips).
- **At-a-Glance Card & Collapsed Accordions:** Below the three hero dials sit a slim stacked **Time-Mix Bar** (explicitly separating blend weight from consensus variance share $\lambda(t)$), four horizontal **Core Pillar** bars, side-by-side **Strongest Lift / Biggest Drag** indicators, and three closed-by-default `<details>` drawers (*Compare Scenarios A/B/C*, *Post-Pairing Maintenance Check*, and *Model Math, Provenance & Empirical Limits*). Supports automatic dark mode (`prefers-color-scheme: dark`), monochrome `@media print` PDF export with accordions expanded automatically, `.txt` report download, and clean offline `.html` snapshot export.
- **Windows Double-Click Safe CLI:** Pure ASCII output fitting cleanly within an 80-column narrow terminal, opening with a compact 3-line summary block, 12-character ASCII bar meters (`[########----]`), and `Top Lift` / `Top Drag` before detailed sections.

---

## Quick Start and CLI Flags

### Browser (No Install)
Open [https://nate-codes.github.io/models-of-attraction/](https://nate-codes.github.io/models-of-attraction/) or double-click the downloaded `AttractionModel.html` offline copy.

### Python CLI (Python 3.8+, Zero Dependencies)
```bash
python3 evidence_based_attraction_hypergamy_model_cli.py
```

### Supported CLI Flags

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--decay-mode step\|smooth` | `step` | Selects the time-decay blend $\gamma(t)$: `step` follows the paper's stage shift at $t > 0$; `smooth` uses a continuous 2.19-month half-life with no discontinuity at $t = 0^+$. |
| `--scoring euclidean\|linear-legacy` | `euclidean` | Runs the v2 Multi-Stage Euclidean engine (`euclidean`) or the cleanly separated v1 additive baseline (`linear-legacy`) for comparison. |
| `--show-provenance` | off | Prints the complete `PARAMETERS` provenance registry grouped by tier (`published_estimate`, `translated_proxy`, `heuristic_prior`) and exits. |
| `--benchmark <history.csv\|json>` | off | Computes multi-case `Skill_MAE`, `MAE_model`, `MAE_baseline`, `RMSE_model`, and `RMSE_baseline` on $N \ge 5$ logged cases. Supports optional `baseline_timestamp` and `outcome_timestamp` columns to audit longitudinal separation ($\ge 14$ days). |
| `--no-color` | off | Disables ANSI terminal escape codes for plain-text logs or legacy consoles. |
| `-h`, `--help` | off | Prints CLI usage and flag summary. |

### Multi-Case Benchmarking CSV/JSON Columns
When using `--benchmark <file>` (or the browser's **Load Benchmark CSV/JSON** button), supply rows containing paired actual and predicted values plus longitudinal timestamps:

```csv
baseline_timestamp,outcome_timestamp,pred_attraction,actual_attraction,pred_satisfaction,actual_satisfaction
2026-01-01,2026-02-15,7.4,7.8,7.1,7.5
```

- **Concurrent Halo Bias Guard:** If `baseline_timestamp` or `outcome_timestamp` is missing, or if the separation is `< 14` days, the tool emits a `CONCURRENT HALO BIAS WARNING` because rating predictors and outcomes in the same sitting tests mood consistency, not predictive validity.
- **Small-Sample Warning:** When $5 \le N < 20$, the tool flags wide sampling error (exploratory logging only, not statistical validation).

---

## Mathematical Specification (v2 Multi-Stage Model)

Every equation below matches both `evidence_based_attraction_hypergamy_model_cli.py` and `index.html` 1:1 (verified to within $10^{-6}$ by `tests/verify_parity.py`).

### 1. Standardized Trait Mapping ($1\text{--}10 \to z \in [-3, +3]$)

To preserve intuitive 1–10 questionnaire prompts while operating on standardized trait coordinates $T = (A, S, W, I) \in [-3, +3]^4$, user ratings are mapped via `to_zscore(x)`:

$$
z(x) = \mathrm{clamp}\!\left(\frac{x - 5.5}{1.5}, \ -3.0, \ +3.0\right)
$$

*(Note: 1–10 user ratings are subjective approximations of population $z$-scores: $1.0 \mapsto -3.0$, $4.0 \mapsto -1.0$, $5.5 \mapsto 0.0$, $7.0 \mapsto +1.0$, $10.0 \mapsto +3.0$.)*

- **Attractiveness ($A_i, A_j$):** Mapped directly from `user_looks` and `partner_looks`.
- **Status / Earning Capacity ($S_i, S_j$):** Mapped from direct 1–10 `user_status` / `partner_status` if entered; otherwise approximated from annual gross income relative to the local 1-adult living-wage floor $F_{\text{single}}$ via $\mathrm{clamp}(1.25 \log_2(I / F_{\text{single}}), -2.5, +3.0)$ (or $-2.0$ if $I \le 0$).
- **Warmth & Trustworthiness ($W_j$):** Mapped from the answered mean of partner kindness, reliability, and emotional stability ($\bar{F}_{\text{other}}$).
- **Ideology / Values ($I_i, I_j$):** Assortative similarity dimension (only distance $|I_i - I_j|$ enters the deficit). Uses explicit `user_ideology` and `partner_ideology` when both are provided; otherwise translates 1–10 `floor_values` alignment into distance $|I_i - I_j| = \mathrm{clamp}((10 - F_{\text{val}})/3, 0, 3)$.

### 2. Context- & Stage-Specific Ideals and Normalized Weight Matrix

For evaluator sex $g \in \{\text{F}, \text{M}\}$ and mating context $c \in \{\text{LT}, \text{ST}\}$:

$$
P_A = 1.2 + 0.25 A_i, \qquad P_W = 1.5, \qquad P_I = I_i
$$

$$
P_S = \begin{cases} 1.1 + 0.30 S_i, & \text{if } g = \text{F} \text{ and } c = \text{LT} \\ 0.5 + 0.20 S_i, & \text{otherwise} \end{cases}
$$

Raw $(w_A, w_S, w_W, w_I)$ rows from the research synthesis are **always auto-normalized** by their row sum so $\sum w_k = 1.00$ unconditionally. In particular, the raw **Short-Term Men** row $(0.62, 0.04, 0.16, 0.10)$ sums to $0.92$ in the source table and is normalized by dividing by $0.92$:

| Stage & Context | Evaluator Sex | Raw $(A, S, W, I)$ | Raw Sum | Normalized $(w_A, w_S, w_W, w_I)$ |
| :--- | :--- | :--- | :---: | :--- |
| Short-Term (`ST`) | Women (`F`) | $(0.62, 0.12, 0.16, 0.10)$ | $1.00$ | $(0.620, 0.120, 0.160, 0.100)$ |
| Short-Term (`ST`) | Men (`M`) | $(0.62, 0.04, 0.16, 0.10)$ | $0.92$ | $(0.674, 0.043, 0.174, 0.109)$ |
| Long-Term Screening (`LT`, $t = 0$) | Women (`F`) | $(0.34, 0.30, 0.20, 0.16)$ | $1.00$ | $(0.340, 0.300, 0.200, 0.160)$ |
| Long-Term Screening (`LT`, $t = 0$) | Men (`M`) | $(0.48, 0.11, 0.23, 0.18)$ | $1.00$ | $(0.480, 0.110, 0.230, 0.180)$ |
| Long-Term Ongoing (`LT`, $t > 0$) | Women (`F`) | $(0.28, 0.20, 0.32, 0.20)$ | $1.00$ | $(0.280, 0.200, 0.320, 0.200)$ |
| Long-Term Ongoing (`LT`, $t > 0$) | Men (`M`) | $(0.36, 0.10, 0.34, 0.20)$ | $1.00$ | $(0.360, 0.100, 0.340, 0.200)$ |

### 3. Asymmetric Weighted Euclidean Deficit, Early Halo & Continuous $\Psi_{\text{status}}$

Directional shortfalls apply to $A, S, W$, while ideology/values $I$ applies symmetrically:

$$
d_E = \sqrt{w_A \max(0, P_A - A_j)^2 + w_S \max(0, P_S - S_j)^2 + w_W \max(0, P_W - W_j)^2 + w_I (P_I - I_j)^2}
$$

$$
V_{\text{Euclid}} = \max(0, \ 10 - 2.6 \, d_E)
$$

$$
H_{\text{halo}} = \begin{cases} 0.45 \max\!\big(0, \ \max(A_j, S_j, W_j, I_j) - 1.0\big), & \text{if } t < 1\text{ month} \\ 0, & \text{if } t \ge 1\text{ month} \end{cases}
$$

Let $\delta_S = S_j - S_i$, traditionalism $\tau \in [0, 1]$ (default $0.50$), pre-commitment status reversal $R_0 \in \{0, 1\}$ (whether higher female earnings existed before commitment), and partner steady full-time employment $E_j \in \{0, 1\}$ ($\ge 1{,}500\text{ hrs/yr}$). In short-term contexts ($c = \text{ST}$), $\Psi_{\text{status}} = 0$. In long-term contexts ($c = \text{LT}$), continuous two-sided floor and kink penalties replace discontinuous $40\%/50\%$ step cliffs:

- **Female evaluator ($g = \text{F}$):**

$$
\Psi_{\text{floor}} = 1.80 (0.5 + 0.5 \tau) \cdot \mathbb{I}(E_j = 0 \text{ or } S_j < -1.0)
$$

$$
m_F = \begin{cases} 0.45, & R_0 = 1 \\ 0.60 + 0.80 \tau, & R_0 = 0 \end{cases}, \qquad \Psi_{\text{kink, raw}} = 0.95 \, m_F \max(0, \ -0.25 - \delta_S)
$$

- **Male evaluator ($g = \text{M}$):**

$$
\Psi_{\text{floor}} = 0, \qquad m_M = \begin{cases} 0.15, & R_0 = 1 \\ 0.35 + 1.15 \tau, & R_0 = 0 \end{cases}, \qquad \Psi_{\text{kink, raw}} = 0.85 \, m_M \max(0, \ \delta_S - 0.20)
$$

- **Transient Crossover Dampening:** If earnings crossover is flagged as transient ($3+$ crossings back and forth), only the kink term is dampened by $85\%$ toward zero ($\Psi_{\text{kink}} = 0.15 \Psi_{\text{kink, raw}}$); the employment/status floor $\Psi_{\text{floor}}$ is never dampened.

The profile consensus screening score is:

$$
C_{ij} = \mathrm{clamp}\big(V_{\text{Euclid}} + H_{\text{halo}} - (\Psi_{\text{floor}} + \Psi_{\text{kink}}), \ 0, \ 10\big)
$$

### 4. Pre-Intimacy Safe Chemistry ($E_{\text{core}}$), Live Dyadic Score ($D_{\text{score}}$) & Dual Time-Decay ($\gamma(t)$ vs. $\lambda(t)$)

Non-sexual physical pull ($E_{\text{phys}}$) is kept separate from optional sexual satisfaction ($E_{\text{sex}}$):

$$
E_{\text{core}} = \begin{cases} 0.45 E_{\text{phys}} + 0.55 E_{\text{sex}}, & \text{if both observed} \\ E_{\text{phys}}, & \text{if } E_{\text{sex}} \text{ skipped (flags } \pm 1.0\text{ pt pre-intimacy uncertainty)} \\ E_{\text{sex}}, & \text{if only } E_{\text{sex}} \text{ observed} \end{cases}
$$

When both are skipped, remaining weights re-normalize cleanly without dragging scores downward. Live dyadic chemistry $D_{ij}$ combines answered $z$-scores $(z(E_{\text{core}}), z(R_{\text{core}}), z(F_{\text{val}}))$ with weights $(0.50, 0.35, 0.15)$, mapped via:

$$
D_{\text{score}} = \mathrm{clamp}(5.0 + 2.2 \, D_{ij}, \ 0, \ 10)
$$

Two time-decay modes govern the blend weight $\gamma(t)$ over total acquaintance duration $t = t_{\text{pre}} + t_{\text{rel}}$ (months):

- **`step` mode (default, matching the paper):** $\gamma(0) = 0$; for $t > 0$, $\gamma(t) = 0.72 - 0.30 e^{-0.22 t}$.
- **`smooth` mode (`--decay-mode smooth`):** $w_s(t) = 0.28 + 0.72 \cdot 0.5^{t / 2.19}$ and $\gamma(t) = 1 - w_s(t)$ (continuous at $t = 0^+$, matching the $2.19$-month consensus half-life and converging to the same $0.72$ live asymptote).

$$
A_{ij}(t) = \mathrm{clamp}\Big((1 - \gamma(t)) \, C_{ij} + \gamma(t) \, D_{\text{score}}, \ 0, \ 10\Big)
$$

Separately, the model reports the empirical **market-consensus variance share** $\lambda(t)$ as an informational diagnostic:

$$
\lambda(t) = 0.046 + (0.300 - 0.046) \, e^{-0.317 t}
$$

> **Why $\lambda(t) \ne 1 - \gamma(t)$:** $\lambda(t)$ measures the proportion of *between-target desirability variance shared across different raters* (consensus variance share across a dating market, decaying from $30\%$ at $t=0$ toward $\sim 4.6\%$ with a $2.19$-month half-life), whereas $1 - \gamma(t)$ is the heuristic weight placed on an evaluator's initial trait profile $C_{ij}$ relative to ongoing dyadic interaction $D_{\text{score}}$. Conflating a variance-decomposition share with a linear score blend weight is a category error; both are displayed side-by-side and explicitly distinguished.

### 5. Orthogonal Base Satisfaction ($S_{\text{pred}}$) & Diagnostic Residuals

Base satisfaction combines five orthogonal pillars (re-normalized if $E_{\text{core}}$ is skipped, with zero double-counting of $R_{\text{core}}$):

$$
S_{\text{base}} = 0.36 R_{\text{core}} + 0.24 E_{\text{core}} + 0.15 \bar{F}_{\text{other}} + 0.15 F_{\text{val}} + 0.10 C_{ij}
$$

Long-term structural and cultural drags ($\Delta_{\text{econ}}, \Delta_{\text{prov}}, \Delta_{\text{dom}}, \Delta_{\text{cult}}, \Delta_{\text{time}}$) are then applied and clamped to $[1.0, 9.8]$. For $N = 1$ ground-truth ratings $y_i$, signed residuals $e_i = y_i - \hat{y}_i$ are scaled by $\sigma_{\text{ref}} = 1.6$ ($z_i = e_i / 1.6$): **Aligned** ($|z| \le 0.5$), **Notable Divergence** ($0.5 < |z| \le 1.0$), or **Strong Signal** ($|z| > 1.0$).

### 6. Compounded Annual-Hazard 10-Year Outlook & Structural Friction Tiers

To remove flat percentage-point stacking and eliminate two v1 math bugs:

1. **Equal-Weighted Responsiveness in $P_0$ (No $R_{\text{comm}}$ Double-Counting):** Baseline annual dissolution hazard $h_0$ uses equal-weighted $R_{\text{core}} = (R_{\text{comm}} + R_{\text{appr}} + R_{\text{conf}})/3$ and $F_{\text{val}}$ anchored at Killewald's $2.5\%/\text{yr}$ baseline:

$$
h_0 = \mathrm{clamp}\!\Big(0.025 \cdot \exp\big(-0.14(R_{\text{core}} - 5.5) - 0.10(F_{\text{val}} - 5.5)\big), \ 0.005, \ 0.18\Big)
$$

2. **Compounded Killewald Unemployment Hazard ($\sim 6.1$ pp, Not $-22\%$ Flat):** Male non-full-time employment ($< 1{,}500\text{ hrs/yr}$) multiplies annual hazard by $0.033 / 0.025 = 1.32$. Compounded over 10 years at baseline:

$$
(1 - 0.025)^{10} = 77.63\% \quad \text{vs.} \quad (1 - 0.033)^{10} = 71.49\% \quad (\approx 6.1\text{ pp drop})
$$

3. **Scenario C Unemployment-Hazard Retention Fix:** Scenario C applies a protective guardrail multiplier ($0.80$) for egalitarian norms, domestic equity, and cultural alignment, **but retains the male unemployment hazard multiplier whenever steady full-time male employment is absent ($E_j = 0$)**.
4. **Midlife Gray-Divorce Gating:** The $+177\%$ gray-divorce odds ratio ($\text{OR} = 2.77$) is applied via exact odds-ratio transformation strictly when `horizon_mode = midlife_gray_divorce` is explicitly enabled—never silently applied to 20s–30s couples.
5. **Orthogonal Log-Odds High-Satisfaction Projection ($Q_0$):** Removes $A_{\text{dyn}}$ / $R_{\text{core}}$ / $F_{\text{val}}$ overlap by modeling log-odds $\eta_0$ from orthogonal pillars $(R_{\text{core}}, E_{\text{core}}, F_{\text{val}}, C_{ij})$ via $\text{logistic}(\eta) = 100 / (1 + e^{-\eta})$.
6. **Honest Presentation:** Primary output is a qualitative **Structural Friction Tier** (`Low`, `Moderate`, `Elevated`, `High`), paired with wide 25-point heuristic scenario bands explicitly labeled as bounded by the $\le 18\%$ longitudinal $R^2$ ceiling.
7. **Post-Pairing Qualitative Sustainability Check-In:** Three skippable lived-experience indicators (domestic/caregiving load equity, role differentiation/novelty, explicit pre-shift income communication) are displayed purely qualitatively (`Protective`, `Watch Item`, `Active Drift Risk`) with **zero effect on $t = 0$ screening**.

---

## Parameter Provenance Table

Generated directly from the central `PARAMETERS` registry in `evidence_based_attraction_hypergamy_model_cli.py` (mirrored 1:1 in `index.html` and inspectable anytime via `--show-provenance`).

**Total Registered Constants:** 96 (`published_estimate`: 13, `translated_proxy`: 29, `heuristic_prior`: 54)

### Published Estimates (`published_estimate` — 13 constants)

| Parameter | Value | Tier | Empirical Basis / Rationale |
| :--- | :--- | :--- | :--- |
| `consensus_var_t0` | `0.3` | `published_estimate` | Eastwick et al. (2025) PNAS — Market-consensus variance share in desirability at initial acquaintance (t = 0). |
| `consensus_var_t3` | `0.13` | `published_estimate` | Eastwick et al. (2025) PNAS — Reported consensus variance share anchor near ~3 months of acquaintance. |
| `consensus_var_t9` | `0.052` | `published_estimate` | Eastwick et al. (2025) PNAS — Reported consensus variance share anchor near ~9 months of acquaintance. |
| `consensus_var_asymptote` | `0.046` | `published_estimate` | Eastwick et al. (2025) PNAS fit — Asymptotic consensus variance floor in lambda(t) = 0.046 + (0.300 - 0.046)*exp(-0.317*t). |
| `consensus_var_decay_k` | `0.317` | `published_estimate` | Eastwick et al. (2025) PNAS fit — Exponential decay rate k = ln(2)/2.19 mo for market-consensus variance share lambda(t). |
| `consensus_half_life_months` | `2.19` | `published_estimate` | Eastwick et al. (2025) PNAS — Empirical half-life (2.19 months) of the decaying component of consensus variance. |
| `killewald_baseline_annual_hazard` | `0.025` | `published_estimate` | Killewald (PSID marital dissolution) — Baseline annual marital dissolution hazard (2.5%/yr; 10-yr survival (1-0.025)^10 = 77.6%). |
| `killewald_unemp_annual_hazard` | `0.033` | `published_estimate` | Killewald (PSID marital dissolution) — Annual dissolution hazard (3.3%/yr, ~+33%) when husband lacks full-time work (<1,500 hrs/yr). |
| `killewald_unemp_rel_risk` | `1.33` | `published_estimate` | Killewald (PSID marital dissolution) — Published ~+33% relative annual divorce risk associated with male non-full-time employment. |
| `baseline_r2_ceiling` | `0.18` | `published_estimate` | Joel et al. (2020) PNAS (43 studies, N=11,196) — Upper bound (<=18%) of follow-up satisfaction variance explained by baseline individual traits. |
| `active_rel_r2_ceiling` | `0.45` | `published_estimate` | Joel et al. (2020) PNAS (43 studies, N=11,196) — Upper bound (<=45%) of relationship quality explained by active post-pairing processes. |
| `predate_ml_r2_ceiling` | `0.0` | `published_estimate` | Joel, Eastwick, & Finkel (2017) — Pre-date ML predictability ceiling (~0% variance across >100 pre-interaction variables). |
| `midlife_gray_divorce_or` | `2.77` | `published_estimate` | Midlife gray-divorce earnings literature — +177% gray-divorce odds ratio (OR=2.77), gated strictly behind optional midlife_gray_divorce mode. |

### Translated Proxies (`translated_proxy` — 29 constants)

| Parameter | Value | Tier | Empirical Basis / Rationale |
| :--- | :--- | :--- | :--- |
| `gamma_step_asymptote` | `0.72` | `translated_proxy` | Paper stage-blend mapping — Asymptotic live-chemistry weight in step mode: gamma(t) = 0.72 - 0.30*exp(-0.22*t) for t > 0. |
| `gamma_step_amp` | `0.3` | `translated_proxy` | Paper stage-blend mapping — Exponential ramp amplitude in step mode (gamma(0+) = 0.42 rising toward 0.72). |
| `gamma_step_rate` | `0.22` | `translated_proxy` | Paper stage-blend mapping — Monthly rate constant (0.22/mo) for dyadic weight ramp in step decay mode. |
| `smooth_static_floor` | `0.28` | `translated_proxy` | Half-life continuous blend translation — Asymptotic static weight floor in smooth mode: w_s(t) = 0.28 + 0.72*0.5^(t/2.19). |
| `zscore_midpoint` | `5.5` | `translated_proxy` | 1-10 subjective UX scale mapping — Midpoint of 1-10 rating scale mapped to z = 0.0 (subjective proxy for population mean). |
| `zscore_scale` | `1.5` | `translated_proxy` | 1-10 subjective UX scale mapping — Divisor mapping 1-10 subjective ratings onto [-3, +3] z-score proxy: (x - 5.5)/1.5. |
| `zscore_clip` | `3.0` | `translated_proxy` | 1-10 subjective UX scale mapping — Symmetric truncation bound [-3, +3] SD for standardized trait coordinates. |
| `income_zscore_log2_slope` | `1.25` | `translated_proxy` | Local living-wage income proxy — Slope translating log2(income / local_single_floor) into approximate status z-score when 1-10 status is skipped. |
| `cohort_hr_1968` | `1.7` | `translated_proxy` | Cohort divorce HR trend (1968-1988) — Historical cohort hazard-ratio anchor for female-breadwinner divorce risk (receding over cohorts). |
| `cohort_hr_1990s` | `1.36` | `translated_proxy` | Cohort divorce HR trend (1990s) — Transitional cohort hazard-ratio anchor for female-breadwinner divorce risk. |
| `cohort_hr_modern` | `1.05` | `translated_proxy` | Cohort divorce HR trend (modern, 1.04-1.05 ns) — Recent cohort hazard-ratio anchor showing receding female-breadwinner divorce penalty. |
| `domestic_inequity_sat_drag` | `-0.35` | `translated_proxy` | Second-shift / leisure-gap synthesis — Satisfaction drag proxy when domestic equity is absent under >=40% female share or high crossover risk. |
| `domestic_inequity_hazard_mult` | `1.12` | `translated_proxy` | Second-shift / domestic equity synthesis — Annual dissolution hazard multiplier when domestic equity guardrail is missing in Scenario B. |
| `egalitarian_missing_hazard_mult` | `1.1` | `translated_proxy` | Egalitarian norm / status-shift synthesis — Annual dissolution hazard multiplier when explicit egalitarian alignment is missing in Scenario B. |
| `trad_mom_clash_hazard_mult` | `1.06` | `translated_proxy` | Role-expectation clash proxy — Modest hazard multiplier in Scenario B when partner prefers a traditional homemaker role. |
| `cultural_base_drag` | `-0.35` | `translated_proxy` | Cross-cultural script distance proxy — Base satisfaction drag when partners have markedly different cultural upbringings. |
| `cultural_val_slope` | `-0.1` | `translated_proxy` | Cross-cultural script distance proxy — Additional cross-cultural drag per point shared values fall below 8.0. |
| `cultural_parental_drag` | `-0.1` | `translated_proxy` | Parental language/distance barrier proxy — Extra satisfaction drag when a parental language or distance barrier is present. |
| `cultural_hazard_mult` | `1.06` | `translated_proxy` | Cross-cultural friction hazard proxy — Annual hazard multiplier for unnegotiated cross-cultural script distance. |
| `cultural_perm_hazard_mult` | `0.95` | `translated_proxy` | Marital permanence norm protective proxy — Protective hazard multiplier when cross-cultural permanence norm pairs with high commitment (>=8.0). |
| `timeline_mismatch_sat_drag` | `-1.4` | `translated_proxy` | Family timeline incompatibility proxy — Satisfaction drag when marriage/children timelines do not align (LT context). |
| `timeline_mismatch_hazard_mult` | `1.55` | `translated_proxy` | Family timeline incompatibility proxy — Annual hazard multiplier when marriage/children timelines do not align. |
| `age_gap_hazard_mult` | `1.12` | `translated_proxy` | Age-gap demographic proxy — Modest annual hazard multiplier when partner is >2 years older than evaluator. |
| `econ_single_floor_drag` | `-2.2` | `translated_proxy` | Local living-wage floor proxy — Satisfaction penalty multiplier for shortfall below local 1-adult living-wage floor. |
| `econ_single_floor_exp` | `1.3` | `translated_proxy` | Local living-wage floor proxy — Convex exponent on local 1-adult living-wage shortfall. |
| `econ_unemp_sat_drag` | `-0.85` | `translated_proxy` | Male employment viability floor proxy — Satisfaction drag when male partner lacks steady full-time employment. |
| `econ_fam_shortfall_hazard_mult` | `1.35` | `translated_proxy` | Local single-earner family floor proxy — Annual hazard multiplier at 100% shortfall below local 1-earner family floor (Scenario A). |
| `provider_stress_sat_drag` | `-0.75` | `translated_proxy` | Concealed provider-stress proxy — Satisfaction drag when male partner feels stressed/uncomfortable with provider expectation. |
| `scenario_c_guardrail_hazard_mult` | `0.8` | `translated_proxy` | Guardrail / viability protection proxy — Protective annual hazard multiplier in Scenario C (never overrides male unemployment hazard). |

### Heuristic Priors (`heuristic_prior` — 54 constants)

| Parameter | Value | Tier | Empirical Basis / Rationale |
| :--- | :--- | :--- | :--- |
| `ideal_pa_intercept` | `1.2` | `heuristic_prior` | Multi-Stage Model specification — Ideal attractiveness intercept in P_A = 1.2 + 0.25*A_i. |
| `ideal_pa_slope` | `0.25` | `heuristic_prior` | Multi-Stage Model specification — Self-attractiveness slope in P_A = 1.2 + 0.25*A_i. |
| `ideal_pw` | `1.5` | `heuristic_prior` | Multi-Stage Model specification — Universal warmth/trustworthiness ideal P_W = 1.5. |
| `ideal_ps_f_lt_intercept` | `1.1` | `heuristic_prior` | Multi-Stage Model specification — Female long-term status ideal intercept in P_S = 1.1 + 0.30*S_i. |
| `ideal_ps_f_lt_slope` | `0.3` | `heuristic_prior` | Multi-Stage Model specification — Female long-term status ideal slope in P_S = 1.1 + 0.30*S_i. |
| `ideal_ps_other_intercept` | `0.5` | `heuristic_prior` | Multi-Stage Model specification — Non-(F, LT) status ideal intercept in P_S = 0.5 + 0.20*S_i. |
| `ideal_ps_other_slope` | `0.2` | `heuristic_prior` | Multi-Stage Model specification — Non-(F, LT) status ideal slope in P_S = 0.5 + 0.20*S_i. |
| `weights_st_F` | `(0.62, 0.12, 0.16, 0.1)` | `heuristic_prior` | Multi-Stage Model weight table (ST Women) — Raw (A, S, W, I) weights for Women in short-term context (sum = 1.00; auto-normalized). |
| `weights_st_M` | `(0.62, 0.04, 0.16, 0.1)` | `heuristic_prior` | Multi-Stage Model weight table (ST Men) — Raw (A, S, W, I) weights for Men in short-term context (raw sum = 0.92; auto-normalized to 1.00). |
| `weights_lt0_F` | `(0.34, 0.3, 0.2, 0.16)` | `heuristic_prior` | Multi-Stage Model weight table (LT t=0 Women) — Raw (A, S, W, I) weights for Women in long-term initial screening (sum = 1.00; auto-normalized). |
| `weights_lt0_M` | `(0.48, 0.11, 0.23, 0.18)` | `heuristic_prior` | Multi-Stage Model weight table (LT t=0 Men) — Raw (A, S, W, I) weights for Men in long-term initial screening (sum = 1.00; auto-normalized). |
| `weights_ltpos_F` | `(0.28, 0.2, 0.32, 0.2)` | `heuristic_prior` | Multi-Stage Model weight table (LT t>0 Women) — Raw (A, S, W, I) weights for Women in ongoing long-term relationships (sum = 1.00; auto-normalized). |
| `weights_ltpos_M` | `(0.36, 0.1, 0.34, 0.2)` | `heuristic_prior` | Multi-Stage Model weight table (LT t>0 Men) — Raw (A, S, W, I) weights for Men in ongoing long-term relationships (sum = 1.00; auto-normalized). |
| `euclidean_scale` | `2.6` | `heuristic_prior` | Multi-Stage Model specification — Deficit slope in V_Euclid = max(0, 10 - 2.6*d_E). |
| `early_halo_scale` | `0.45` | `heuristic_prior` | Multi-Stage Model specification — Early standout halo multiplier in H_halo = 0.45*max(0, max(T_j) - 1.0) for t < 1 mo. |
| `early_halo_threshold` | `1.0` | `heuristic_prior` | Multi-Stage Model specification — Standardized trait threshold (+1.0 SD) above which early standout halo activates. |
| `early_halo_cutoff_months` | `1.0` | `heuristic_prior` | Multi-Stage Model specification — Exposure duration cutoff (t < 1 month) for early standout halo. |
| `psi_f_floor_mult` | `1.8` | `heuristic_prior` | Multi-Stage Model Psi_status — Female LT unemployment / low-status floor penalty multiplier: 1.80*(0.5 + 0.5*tau). |
| `psi_f_floor_s_cutoff` | `-1.0` | `heuristic_prior` | Multi-Stage Model Psi_status — Partner status z-score threshold (S_j < -1.0) triggering female LT status floor. |
| `psi_f_kink_slope` | `0.95` | `heuristic_prior` | Multi-Stage Model Psi_status — Female LT downward status-gap kink slope: 0.95*m_F*max(0, -0.25 - delta_S). |
| `psi_f_kink_threshold` | `-0.25` | `heuristic_prior` | Multi-Stage Model Psi_status — Female LT relative status threshold (-0.25 SD) where downward status-gap kink begins. |
| `psi_f_m_r0` | `0.45` | `heuristic_prior` | Multi-Stage Model Psi_status — Female kink moderator m_F when pre-commitment female earnings advantage existed (R0 = 1). |
| `psi_f_m_base` | `0.6` | `heuristic_prior` | Multi-Stage Model Psi_status — Female kink moderator intercept m_F = 0.60 + 0.80*tau when R0 = 0. |
| `psi_f_m_tau` | `0.8` | `heuristic_prior` | Multi-Stage Model Psi_status — Female kink moderator traditionalism slope when R0 = 0. |
| `psi_m_kink_slope` | `0.85` | `heuristic_prior` | Multi-Stage Model Psi_status — Male LT partner-out-earning threat kink slope: 0.85*m_M*max(0, delta_S - 0.20). |
| `psi_m_kink_threshold` | `0.2` | `heuristic_prior` | Multi-Stage Model Psi_status — Male LT relative status threshold (+0.20 SD) where male status-threat kink begins. |
| `psi_m_m_r0` | `0.15` | `heuristic_prior` | Multi-Stage Model Psi_status — Male kink moderator m_M when pre-commitment female earnings advantage existed (R0 = 1). |
| `psi_m_m_base` | `0.35` | `heuristic_prior` | Multi-Stage Model Psi_status — Male kink moderator intercept m_M = 0.35 + 1.15*tau when R0 = 0. |
| `psi_m_m_tau` | `1.15` | `heuristic_prior` | Multi-Stage Model Psi_status — Male kink moderator traditionalism slope when R0 = 0. |
| `psi_transient_kink_dampen` | `0.15` | `heuristic_prior` | Crossover persistence heuristic — Dampening multiplier (85% reduction toward 0) on Psi_status kink term when crossover is transient (3+ crossings); never dampens floor term. |
| `d_score_intercept` | `5.0` | `heuristic_prior` | Multi-Stage Model D_score — Intercept in D_score = clip(5.0 + 2.2*D_ij, 0, 10). |
| `d_score_slope` | `2.2` | `heuristic_prior` | Multi-Stage Model D_score — Slope in D_score = clip(5.0 + 2.2*D_ij, 0, 10). |
| `e_core_phys_weight` | `0.45` | `heuristic_prior` | Chemistry composite prior — Weight of non-sexual physical chemistry (E_phys) in E_core when E_sex is also observed. |
| `e_core_sex_weight` | `0.55` | `heuristic_prior` | Chemistry composite prior — Weight of active sexual satisfaction (E_sex) in E_core when both chemistry items are observed. |
| `pre_intimacy_uncertainty_pts` | `1.0` | `heuristic_prior` | Pre-intimacy uncertainty flag — Provisional +/- 1.0 pt uncertainty band flagged when E_sex is skipped and E_phys proxies E_core. |
| `d_ij_ecore_weight` | `0.5` | `heuristic_prior` | Live dyadic composite prior — Weight of E_core z-score inside live dyadic interaction score D_ij. |
| `d_ij_rcore_weight` | `0.35` | `heuristic_prior` | Live dyadic composite prior — Weight of active responsiveness (R_core) z-score inside D_ij. |
| `d_ij_fval_weight` | `0.15` | `heuristic_prior` | Live dyadic composite prior — Weight of shared core values (F_val) z-score inside D_ij. |
| `s_base_weights` | `(0.36, 0.24, 0.15, 0.15, 0.1)` | `heuristic_prior` | Orthogonal satisfaction prior — Base satisfaction weights across (R_core, E_core, F_other, F_val, C_ij/A_static); re-normalized if E_core skipped. |
| `sigma_ref` | `1.6` | `heuristic_prior` | 10-pt rating SD benchmark prior — Reference standard deviation (1.6 pts on 1-10 scale) for diagnostic z-residuals (Actual - Pred)/1.6. |
| `p0_rcore_log_hazard_slope` | `-0.14` | `heuristic_prior` | Compounded hazard anchor prior — Log-hazard slope per point of equal-weighted R_core above 5.5 (no R_comm double-counting). |
| `p0_fval_log_hazard_slope` | `-0.1` | `heuristic_prior` | Compounded hazard anchor prior — Log-hazard slope per point of F_val above 5.5 in baseline 10-year annual hazard P_0. |
| `q0_sat_logit_anchor` | `0.0` | `heuristic_prior` | High-satisfaction log-odds anchor Q_0 — Neutral log-odds intercept for 10-year high-satisfaction (>=7.5/10) projection at 5.5/10 pillars. |
| `q0_pillar_weights` | `(0.38, 0.24, 0.22, 0.14)` | `heuristic_prior` | Orthogonal Q_0 log-odds prior — Log-odds slopes per point above 5.5 across orthogonal pillars (R_core, E_core, F_val, C_ij) without A_dyn overlap. |
| `q0_logit_age_adj` | `-0.15` | `heuristic_prior` | Q_0 demographic log-odds prior — Log-odds adjustment to Q_0 when partner is >2 years older than evaluator. |
| `q0_logit_timeline_adj` | `-1.15` | `heuristic_prior` | Q_0 timeline log-odds prior — Log-odds adjustment to Q_0 when marriage/children timelines are unaligned. |
| `q0_logit_unemp_adj` | `-0.55` | `heuristic_prior` | Q_0 employment log-odds prior — Log-odds adjustment to Q_0 when male partner lacks steady full-time work (retained in Scenario C). |
| `q0_logit_fam_shortfall_slope` | `-1.2` | `heuristic_prior` | Q_0 family-floor log-odds prior — Log-odds slope on local single-earner family floor shortfall in Scenario A. |
| `q0_logit_guard_missing_slope` | `-0.35` | `heuristic_prior` | Q_0 guardrail log-odds prior — Log-odds penalty per missing egalitarian/domestic guardrail in Scenario B. |
| `q0_logit_trad_mom_adj` | `-0.2` | `heuristic_prior` | Q_0 role-expectation log-odds prior — Log-odds penalty in Scenario B when partner prefers a traditional homemaker role. |
| `q0_logit_scen_c_lift` | `0.55` | `heuristic_prior` | Q_0 Scenario C protective prior — Log-odds lift in Scenario C when family floor or guardrails are active (does not erase unemployment penalty). |
| `looks_gap_gamma` | `2.5` | `heuristic_prior` | Cold-market selection friction prior — Symmetric cold-market visual-gap friction penalty per point of \|L_p - L_u\| in match alignment. |
| `legacy_half_life_months` | `2.2` | `heuristic_prior` | v1 linear-legacy mode — Legacy half-life constant preserved only when --scoring linear-legacy is explicitly requested. |
| `legacy_static_floor` | `0.25` | `heuristic_prior` | v1 linear-legacy mode — Legacy static floor preserved only when --scoring linear-legacy is explicitly requested. |

---

## Where Quantitative Modeling Ends (Empirical Predictive Ceilings)

1. **Pre-Date Chemistry Ceiling ($\sim 0\%$):** Across machine-learning benchmarks with $>100$ pre-interaction variables (Joel, Eastwick, & Finkel, 2017), unique relationship-specific desire before meeting is approximately $0\%$ predictable; trait-preference matching averages $\beta = 0.04$.
2. **Baseline Longitudinal Ceiling ($\le 18\%$):** Across 43 longitudinal dyadic studies ($N = 11{,}196$ couples; Joel et al., 2020 *PNAS*), all baseline individual variables combined explain at most $18\%$ of follow-up satisfaction and do not reliably distinguish improving from declining trajectories.
3. **Active Post-Pairing Lever ($\le 45\%$):** Ongoing commitment, appreciation, sexual satisfaction, and constructive conflict repair explain up to $45\%$ of concurrent relationship quality.
4. **Shifting Cultural Parameters:** Register and cohort analyses show female-breadwinner divorce hazard ratios receding over time ($1.70 \to 1.36 \to 1.04\text{--}1.05\text{ ns}$) as egalitarian norms and domestic labor sharing catch up with women's earnings parity.

---

## References and Citation Audit

To preserve scientific integrity, verified peer-reviewed studies and institutional research reports are separated cleanly from secondary/incomplete references that require primary-DOI verification. Press articles, blogs, and aggregators (e.g., *Time*, *PsyPost*, *TechExplorist*, *IFS blog*, *Scribd*, *Consensus AI*, *eMoneyAdvisor*) are deliberately **not** cited as peer-reviewed evidence.

### Primary Peer-Reviewed Studies & Institutional Reports

- **Conroy-Beam, D., et al. (2019).** Contrasting computational models of mate preference integration across 45 countries (Euclidean mate-preference integration).
- **Walter, K. V., et al. (2020).** Sex differences in mate preferences across 45 countries: A large-scale replication. *Psychological Science*.
- **Joel, S., Eastwick, P. W., & Finkel, E. J. (2017).** Is romantic desire predictable? Machine learning applied to initial romantic attraction. *Psychological Science*.
- **Joel, S., Eastwick, P. W., Allison, C. J., et al. (2020).** Machine learning uncovers the most robust self-report predictors of relationship quality across 43 longitudinal couples studies ($N = 11{,}196$). *Proceedings of the National Academy of Sciences (PNAS)*.
- **Eastwick, P. W., Luchies, L. B., Finkel, E. J., & Hunt, L. L. (2014).** The predictive validity of ideal partner preferences: A review and meta-analysis. *Psychological Bulletin*.
- **Eastwick, P. W., et al. (2025).** Consensus vs. unique variance decay in mate desirability across acquaintance duration ($\lambda(0)=0.30 \to 0.13 \to 0.052$; $2.19$-month half-life). *Proceedings of the National Academy of Sciences (PNAS)*.
- **Horwitz, T. B., Balbona, J. V., Paulich, K. N., & Keller, M. C. (2023).** Evidence of correlations between human partners based on systematic reviews and meta-analyses of 22 traits and UK Biobank analysis. *Nature Human Behaviour*.
- **Fales, M. R., Frederick, D. A., Garcia, J. R., Gildersleeve, K. A., Haselton, M. G., & Fisher, H. E. (2016).** Mating markets and bargaining hands: Mate preferences for attractiveness and resources in two national U.S. studies. *Personality and Individual Differences*.
- **Jonason, P. K., & Thomas, A. G. (2022).** Short-term vs. long-term mate-selection priorities and sex-differentiated trait trade-offs.
- **Hitsch, G. J., Hortaçsu, A., & Ariely, D. (2010).** Matching and sorting in online dating. *American Economic Review* / *Quantitative Marketing and Economics*.
- **Ong, D., & Wang, J. (2015).** Income attraction: An online dating field experiment. *Journal of Economic Behavior & Organization*.
- **Egebark, J., Ekström, M., Plug, E., & van Praag, M. (2021).** Brains or beauty? Causal evidence on returns to education and attractiveness in online dating.
- **Li, N. P., Yong, J. C., Tov, W., Sng, O., Fletcher, G. J. O., Valentine, K. A., Jiang, Y. F., & Balliet, D. (2013).** Mate preferences do predict attraction and choices in the early stages of mate selection. *Journal of Personality and Social Psychology*.
- **Syrda, J. (2020).** Spousal relative income and male psychological distress. *Personality and Social Psychology Bulletin*.
- **Pierce, L., Dahl, M. S., & Nielsen, J. (2013).** In sickness and in wealth: Psychological and sexual costs of income comparison in marriage (Danish population register analysis). *Personality and Social Psychology Bulletin*.
- **Pew Research Center (2023).** *In a Growing Share of U.S. Marriages, Husbands and Wives Earn About the Same* (time-use, caregiving, and leisure-gap audit).
- **Virtual-Ecology Mate-Selection Study (March 2026, *PNAS*).** Dynamic multi-trait choice behavior in virtual mating ecologies.
- **Sims, K. E., & Meana, M. (2010).** Why did passion wane? A qualitative study of married women's attributions for declines in sexual desire. *Journal of Sex & Marital Therapy*.
- **Meisenbach, R. J. (2010).** The female breadwinner: Phenomenological experience and gendered identity in work/family spaces. *Sex Roles*.
- **Chesley, N. (2011, 2017).** Stay-at-home fathers and breadwinning mothers: Gender, couple dynamics, and social change. *Gender & Society*.
- **Tichenor, V. J. (2005).** *Earning More and Getting Less: Why Successful Wives Can't Buy Equality*. Rutgers University Press.
- **European & Australian Register / Panel Studies:** Swedish population register, Danish population register, German Socio-Economic Panel (SOEP), and Household, Income and Labour Dynamics in Australia (HILDA) longitudinal analyses examining cohort trends, domestic-labor moderators, and relative-income divorce hazards.

### Secondary / Incomplete References Flagged for Primary-DOI Replacement

- **Killewald (PSID male full-time employment & marital dissolution hazard: $2.5\% \to 3.3\%/\text{yr}$, $+33\%$ annual risk; cohort HR trend $1.70 \to 1.36 \to 1.04\text{--}1.05\text{ ns}$):** `[TODO: link primary journal DOI — Killewald, A. (2016), "Money, Work, and Marital Stability: Assessing Change in the Gendered Determinants of Divorce," American Sociological Review]`
- **Midlife / Gray-Divorce Earnings-Reversal Odds Ratio ($+177\%$, $\text{OR} = 2.77$):** `[TODO: link primary journal DOI for midlife 50+ cohort specification]`
- **Source Synthesis Weight Table (ST / LT $t=0$ / LT $t>0$):** Heuristic synthesis priors compiled from cross-cultural preference literature (with raw ST Men sum $0.92$ explicitly auto-normalized to $1.00$ in code); `[TODO: link empirical calibration dataset if ever fitted to primary longitudinal ratings]`.

---

## What Changed from v1

1. **Multi-Stage Euclidean Core (Replacing Linear Additive Blend):** Switched default scoring to standardized $(A, S, W, I)$ asymmetric weighted Euclidean deficits ($V_{\text{Euclid}}$) with an early standout halo ($H_{\text{halo}}$ for $t < 1$ mo) and auto-normalized weight rows (fixing the ST Men raw row summing to $0.92$). Preserved v1 linear scoring behind `--scoring linear-legacy`.
2. **Continuous Two-Sided $\Psi_{\text{status}}$:** Replaced discontinuous $40\%/50\%$ earnings-share cliffs with continuous female floor/kink and male threat-kink penalties modulated by sex $g$, context $c$ ($\Psi = 0$ in `ST`), traditionalism $\tau$, pre-commitment reversal $R_0$, and transient ($3+$ crossings) crossover dampening.
3. **Dual Time Decay & Variance-Share Separation:** Added `--decay-mode step|smooth` and separated informational market-consensus variance share $\lambda(t)$ from the attraction blend weight $\gamma(t)$.
4. **Compounded Annual-Hazard Outlook & Bug Fixes:** Removed $R_{\text{comm}}$ double-counting in $P_0$ and $A_{\text{dyn}}$ overlap in $Q_0$; replaced flat $-22\%$ stacking with compounded Killewald annual hazards ($2.5\% \to 3.3\%/\text{yr} \implies \approx 6.1\text{ pp}$ over 10 years); gated $+177\%$ gray-divorce odds strictly behind `midlife_gray_divorce`; fixed Scenario C so it never silently drops the unemployment hazard when $E_j = 0$; replaced tight 15-pt bands with qualitative **Structural Friction Tiers** + wide 25-pt heuristic bands.
5. **Parameter Provenance, Maintenance Check-In & Hardened Benchmarking:** Added central `PARAMETERS` registry (`--show-provenance` + 3-line report disclosure), 3 qualitative post-pairing sustainability check-ins (zero effect at $t = 0$), and `--benchmark` concurrent halo bias (`< 14` days) + small-sample ($5 \le N < 20$) warnings alongside `RMSE`.
6. **Minimalist 3-Dial Results UI & Exact Parity Tests:** Redesigned `index.html` into a calm light/dark/monochrome-print summary interface with 3 rounded-cap SVG arc dials, At-a-Glance time-mix/pillar bars, collapsed `<details>` drawers, browser CSV/JSON benchmark loader, and automated Python $\leftrightarrow$ JS parity verification (`tests/verify_parity.py`) + `tests/test_model.py`.

---

## Companion Model: Male-Male Friendship Longevity and Satisfaction Model

A companion **100% local, zero-dependency** assessment tool modeling **male-male friendship** durability, alliance friction, and satisfaction using the exact same architecture as the romantic attraction app: single-file offline web UI ([`friendships.html`](friendships.html)), matching pure Python 3.8+ standard-library CLI ([`male_friendship_model_cli.py`](male_friendship_model_cli.py)), central 3-tier `PARAMETERS` provenance registry (`94` constants), minimalist 3-dial SVG results screen, dark/print modes, and automated Python ↔ JS parity tests (`tests/test_friendship_model.py`, `tests/verify_friendship_parity.py`).

> **Epistemic Scope:** Like the romantic model, this is an **evidence-informed heuristic calibration**, not a fitted individual forecasting engine. It combines published male-friendship and social-network anchors (Hall's cumulative hours, Mollenhorst's 7-year churn, Dunbar's clique constraints, Burton-Chellew & Dunbar's romance displacement) with transparent `translated_proxy` and `heuristic_prior` parameters audited below.

### Quick Start and Friendship CLI Flags

- **Browser (No Install):** Launch [https://nate-codes.github.io/models-of-attraction/friendships.html](https://nate-codes.github.io/models-of-attraction/friendships.html), open `friendships.html` directly from disk, or use the topbar `Male Friendship Model →` pill inside `index.html`.
- **Offline Release Download:** [Download MaleFriendshipModel.html](https://github.com/nate-codes/models-of-attraction/releases/latest/download/MaleFriendshipModel.html) *(published on the next version release tag, or click **Save Offline HTML** inside the live app)*
- **Python CLI (Python 3.8+, Zero Dependencies, Pure ASCII ≤ 80 Columns):**

```bash
python3 male_friendship_model_cli.py
```

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--decay-mode step\|smooth` | `step` | Selects the Hall cumulative-hours blend $\gamma(H)$: `step` follows milestone transitions at $0, 50, 90, 200\text{ hrs}$; `smooth` uses a continuous 90-hour half-life with no jump at $H = 0^+$. |
| `--scoring euclidean\|linear-legacy` | `euclidean` | Runs the v2 Multi-Stage Euclidean friendship engine (`euclidean`) or the legacy additive baseline (`linear-legacy`) for comparison. |
| `--show-provenance` | off | Prints the complete 94-constant `PARAMETERS` provenance registry grouped by tier (`published_estimate`, `translated_proxy`, `heuristic_prior`) and exits. |
| `--benchmark <history.csv\|json>` | off | Computes multi-case `Skill_MAE`, `MAE`, and `RMSE` vs. constant mean on $N \ge 5$ logged rows (`baseline_timestamp`, `outcome_timestamp`, `pred_bond`, `actual_bond`, `pred_satisfaction`, `actual_satisfaction`), flagging concurrent halo bias (`< 14` days or missing timestamps) and small-sample error ($5 \le N < 20$). |
| `--no-color` | off | Disables ANSI terminal escape codes for plain-text logs or legacy consoles. |
| `-h`, `--help` | off | Prints CLI usage and flag summary. |

### Mathematical Specification (Male-Male Friendship v2 Engine)

Every equation below matches both `male_friendship_model_cli.py` and `friendships.html` 1:1 (verified to within $10^{-6}$ across 15 synthetic fixtures by `tests/verify_friendship_parity.py`).

#### 1. Standardized Trait Mapping ($T = (L, A, H, V)$)

Intuitive 1–10 subjective prompts map onto standardized coordinates in $[-3, +3]$ via:

$$
z(x) = \mathrm{clamp}\!\left(\frac{x - 5.5}{1.5}, \ -3.0, \ +3.0\right)
$$

- **Loyalty & Discretion ($L_i, L_j$):** Mapped from `user_loyalty` and `friend_loyalty`.
- **Shared Agency / Activity Fit ($A_i, A_j$):** Mapped from `user_agency` and `friend_agency` (competence, reliability, shared-activity follow-through).
- **Humor & Low-Ego Ease ($H_j$):** Mapped from `friend_humor` (banter, warmth, easy company).
- **Values & Life-Stage Alignment ($V_i, V_j$):** Symmetric assortative coordinate with $V_i = 0$ and $V_j = -\mathrm{clamp}((10 - V_{\text{align}})/3, 0, 3)$ when `values_alignment` is answered (else $0$).
- **Status Proxy ($S_i, S_j$, for rivalry gap only):** Mapped from 1–10 `user_status` / `friend_status` when entered; otherwise approximated from annual income via $\mathrm{clamp}(1.15 \log_2(I / 50{,}000), -2.5, +3.0)$.

#### 2. Context-Specific Ideals and Auto-Normalized Weight Rows

For context $c \in \{\text{CORE}, \text{ACTIVITY}\}$, ideals are:

$$
P_L = 1.40 + 0.20 L_i, \qquad P_H = 1.25, \qquad P_V = V_i, \qquad P_A = \begin{cases} 0.90 + 0.35 A_i, & c = \text{CORE} \\ 1.20 + 0.30 A_i, & c = \text{ACTIVITY} \end{cases}
$$

Every raw $(w_L, w_A, w_H, w_V)$ row is auto-normalized to sum to $1.00$:

| Context & Stage | Raw $(L, A, H, V)$ | Raw Sum | Normalized $(w_L, w_A, w_H, w_V)$ |
| :--- | :--- | :---: | :--- |
| Situational / Hobby (`ACTIVITY`) | $(0.20, 0.42, 0.28, 0.10)$ | $1.00$ | $(0.200, 0.420, 0.280, 0.100)$ |
| Inner Circle Early (`CORE`, $H_{\text{eff}} < 50\text{ h}$) | $(0.28, 0.30, 0.24, 0.18)$ | $1.00$ | $(0.280, 0.300, 0.240, 0.180)$ |
| Inner Circle Established (`CORE`, $H_{\text{eff}} \ge 50\text{ h}$) | $(0.38, 0.24, 0.20, 0.18)$ | $1.00$ | $(0.380, 0.240, 0.200, 0.180)$ |

#### 3. Euclidean Fit, Crucible Halo, and Continuous Alliance Friction ($\Psi_{\text{friction}}$)

Directional shortfalls apply to $L, A, H$, while values $V$ applies symmetrically:

$$
d_E = \sqrt{w_L \max(0, P_L - L_j)^2 + w_A \max(0, P_A - A_j)^2 + w_H \max(0, P_H - H_j)^2 + w_V (P_V - V_j)^2}
$$

$$
V_{\text{Euclid}} = \max(0, \ 10 - 2.50 \, d_E)
$$

$$
H_{\text{halo}} = 0.40 \max\!\big(0, \max(L_j, A_j, H_j, V_j) - 1.0\big) \cdot \mathbb{I}(H_{\text{eff}} < 50) + 0.35 \cdot \mathbb{I}(\text{shared\_ordeal} \land H_{\text{eff}} < 90)
$$

Three continuous alliance-friction terms sum into $\Psi_{\text{friction}} = \Psi_{\text{trust}} + \Psi_{\text{asym}} + \Psi_{\text{envy}}$:

- **Trust / Discretion Breach Floor:** $\Psi_{\text{trust}} = 2.10 \cdot (0.50\text{ if ACTIVITY else }1.0) \cdot \mathbb{I}(\text{betrayal\_flag} \lor L_j < -1.0)$.
- **One-Way Initiation Asymmetry Kink:** $\Psi_{\text{asym}} = 3.20 \max(0, b_{\text{init}} - b_0)$, with $b_0 = 0.65$ in `CORE` and $b_0 = 0.75$ in `ACTIVITY`.
- **Zero-Sum Status Rivalry Kink:** $0$ whenever $\rho_{\text{comp}} = 0$; otherwise $\Psi_{\text{envy}} = 0.90 \, \rho_{\text{comp}} \, m_{\text{bond}} \big(0.60 + \max(0, |S_j - S_i| - 0.50)\big)$, where $m_{\text{bond}} = 0.45$ if the bond predated the status gap ($B_0 = 1$) else $1.0$.

$$
C_{ij} = \mathrm{clamp}(V_{\text{Euclid}} + H_{\text{halo}} - \Psi_{\text{friction}}, \ 0, \ 10)
$$

#### 4. Pre-Crisis Safe Brotherhood ($B_{\text{core}}$), Hall Hours Blend ($\gamma(H)$), and Venue Dependency ($\lambda_{\text{ctx}}(H)$)

Everyday camaraderie ($B_{\text{cam}}$) is separated from optional crisis-tested vulnerability ($B_{\text{vuln}}$):

$$
B_{\text{core}} = \begin{cases} 0.50 B_{\text{cam}} + 0.50 B_{\text{vuln}}, & \text{if both observed} \\ B_{\text{cam}}, & \text{if } B_{\text{vuln}} \text{ skipped (flags } \pm 0.9\text{ pt pre-crisis uncertainty)} \\ B_{\text{vuln}}, & \text{if only } B_{\text{vuln}} \text{ observed} \end{cases}
$$

Skipping both omits $B_{\text{core}}$ and smoothly re-normalizes remaining weights without penalizing scores downward. Live tested history $D_{ij}$ averages answered $(z(B_{\text{core}}), z(M_{\text{core}}), z(V_{\text{align}}))$ with weights $(0.45, 0.40, 0.15)$, mapped via $D_{\text{score}} = \mathrm{clamp}(5.0 + 2.2 \, D_{ij}, 0, 10)$.

Over cumulative shared hours $H_{\text{eff}}$ (`shared_hours_total` directly, or `months_known * monthly_hours_together` capped at $2{,}400\text{ h}$):

- **`step` mode (default):** $\gamma(0) = 0$; $0.25 + 0.15(H/50)$ for $0 < H < 50$; $0.45$ for $50 \le H < 90$; $0.60$ for $90 \le H < 200$; and $0.75 - 0.10 e^{-(H - 200)/200}$ for $H \ge 200$.
- **`smooth` mode (`--decay-mode smooth`):** $w_{\text{init}}(H) = 0.25 + 0.75 \cdot 0.5^{H / 90}$ and $\gamma(H) = 1 - w_{\text{init}}(H)$.

$$
B_{ij}(H) = \mathrm{clamp}\big((1 - \gamma(H)) C_{ij} + \gamma(H) D_{\text{score}}, \ 0, \ 10\big)
$$

Separately, **venue/context dependency share** $\lambda_{\text{ctx}}(H) = 0.08 + (0.62 - 0.08) e^{-H/110}$ is displayed strictly as an informational diagnostic (reflecting how strongly the tie still relies on a shared workplace, school, or venue), not as the blend weight.

#### 5. Orthogonal Base Satisfaction, Residuals, and Compounded Drift Hazards

Orthogonal base satisfaction combines $(M_{\text{core}}, B_{\text{core}}, H_{\text{ease}}, V_{\text{align}}, C_{ij})$ with weights $(0.35, 0.25, 0.15, 0.15, 0.10)$ (re-normalized if $B_{\text{core}}$ is skipped), then applies structural drags for activity starvation (`talk_text_only` without ritual: $-0.65$), unbuffered long distance (`>50 mi` without visit/co-play cadence: $-0.45$), hostile romantic partner ($-0.90$), unbuffered young-kids/life-stage crunch ($-0.30$), one-way initiation fatigue ($-1.80 \max(0, b_{\text{init}} - 0.65)$), and money friction ($-0.55$), clamped to $[1.0, 9.8]$. Single-case residuals use $e_i = y_i - \hat{y}_i$ scaled by $\sigma_{\text{ref}} = 1.6$.

7-year and 10-year survival projections compound annual drift hazards via $S(T) = (1 - h)^T$ anchored to Mollenhorst's 7-year churn context (`48%` kept $\approx 10.0\%/\text{yr}$ general network turnover; friend baseline $h_{\text{ref}} = 6.5\%/\text{yr}$ at neutral $5.5/10$ pillars):

$$
h_0 = \mathrm{clamp}\!\Big(0.065 \cdot \exp\big(-0.16(M_{\text{core}} - 5.5) - 0.09(V_{\text{align}} - 5.5) - 0.22 \cdot \mathbb{I}(H_{\text{eff}} \ge 200)\big), \ 0.008, \ 0.35\Big)
$$

- **Zero Double-Counting:** $M_{\text{core}}$ is the equal-weighted mean of `maint_reciprocity`, `maint_support`, and `maint_repair`.
- **Scenario A (Current Trajectory):** Multiplies $h_0$ by active risk/buffer multipliers (activity starvation $1.38$, club/crew buffer $0.78$, unbuffered distance $1.30$, hostile partner $1.45$, initiation asymmetry $1 + 1.20 \max(0, b_{\text{init}} - 0.70)$, trust breach $1.65$, high rivalry $1.25$).
- **Scenario B (Romance / Kids Squeeze Without Rituals):** Multiplies $h_0$ by dyadic-withdrawal ($1.20$), young-kids crunch ($1.18$ if active), missing-buffer load ($1 + 0.14 \times \text{missing}$), plus distance/partner/initiation/trust/rivalry multipliers.
- **Scenario C (Ritual + Balanced Effort + Group/Partner Buffer):** Applies protective guardrail multiplier ($0.72$) and club buffer ($0.78$) **while strictly retaining `mult_trust = 1.65` and log-odds trust penalty `q0_logit_trust_breach = -0.95` whenever `trust_breach` is true.**
- **Qualitative Output:** Leads with **Structural Drift Tier** (`Low`, `Moderate`, `Elevated`, `High`) alongside wide 25-point heuristic scenario bands and orthogonal high-satisfaction (`>=7.5/10`) log-odds projections ($Q_0$). Three optional post-formation check-ins (active shared doing vs. passive meme drift, psychological safety to drop the "all good" mask, mutual partner/crew goodwill) render purely qualitatively with **zero effect at $H = 0$**.

### Friendship Parameter Provenance Table

Generated directly from `male_friendship_model_cli.PARAMETERS` (mirrored 1:1 in `friendships.html` and inspectable via `python3 male_friendship_model_cli.py --show-provenance`).

**Total Registered Constants:** 94 (`published_estimate`: 14, `translated_proxy`: 29, `heuristic_prior`: 51)

#### Published Estimates (`published_estimate` — 14 constants)

| Parameter | Value | Tier | Empirical Basis / Rationale |
| :--- | :--- | :--- | :--- |
| `hall_casual_friend_hours` | `50.0` | `published_estimate` | Hall (2018) JSPR — Approx. cumulative shared hours to move from acquaintance to casual friend. |
| `hall_friend_hours` | `90.0` | `published_estimate` | Hall (2018) JSPR — Approx. cumulative shared hours to reach friend status. |
| `hall_close_friend_hours` | `200.0` | `published_estimate` | Hall (2018) JSPR — Approx. cumulative shared hours to form a close/best friendship. |
| `dunbar_support_clique_size` | `5.0` | `published_estimate` | Dunbar (2018) Trends Cogn. Sci. — Innermost crisis-support clique size (~5 alters including family/partner). |
| `dunbar_sympathy_group_size` | `15.0` | `published_estimate` | Sutcliffe et al. (2012) / Dunbar (2018) — Close sympathy group circle size (~15 alters). |
| `mollenhorst_7yr_network_retention` | `0.48` | `published_estimate` | Mollenhorst, Volker, & Flap (2014) Social Networks — Share of personal network members remaining in the network over 7 years (~52% turnover). |
| `mollenhorst_7yr_same_role_retention` | `0.3` | `published_estimate` | Mollenhorst, Volker, & Flap (2014) Social Networks — Share of confidants/practical helpers holding the same role after 7 years. |
| `mollenhorst_implied_annual_hazard` | `0.1` | `published_estimate` | Mollenhorst et al. (2014) implied rate — Implied annual tie-discontinuation hazard from 48% 7-yr retention: 1 - 0.48^(1/7) ~= 0.100/yr. |
| `hall_2011_male_agency_d` | `-0.34` | `published_estimate` | Hall (2011) JSPR meta-analysis (N=8,825) — Medium effect favoring males on agency/activity/status friendship expectations. |
| `hall_2011_communion_d` | `0.39` | `published_estimate` | Hall (2011) JSPR meta-analysis (N=8,825) — Medium effect favoring females on verbal communion/self-disclosure expectations. |
| `hall_2011_solidarity_d` | `0.03` | `published_estimate` | Hall (2011) JSPR meta-analysis (N=8,825) — Near-zero sex difference in solidarity/mutual activities expectations. |
| `hall_2011_reciprocity_d` | `0.17` | `published_estimate` | Hall (2011) JSPR meta-analysis (N=8,825) — Small effect favoring females on symmetrical reciprocity/loyalty expectations. |
| `burton_chellew_romance_slot_loss` | `1.6` | `published_estimate` | Burton-Chellew & Dunbar (2015) Evol. Behav. Sci. — Under age 36, entering romance displaces ~1.6 non-partner alters (~1 relative + ~0.6 friend). |
| `cox_2021_men_zero_close_friends` | `0.15` | `published_estimate` | Cox / Survey Center on American Life (2021) — 15% of U.S. men report zero close friends (up from 3% in 1990). |

#### Translated Proxies (`translated_proxy` — 29 constants)

| Parameter | Value | Tier | Empirical Basis / Rationale |
| :--- | :--- | :--- | :--- |
| `zscore_midpoint` | `5.5` | `translated_proxy` | 1-10 subjective UX scale mapping — Midpoint of 1-10 rating scale mapped to z = 0.0 (subjective proxy for peer mean). |
| `zscore_scale` | `1.5` | `translated_proxy` | 1-10 subjective UX scale mapping — Divisor mapping 1-10 subjective ratings onto [-3, +3] z-score proxy: (x - 5.5)/1.5. |
| `zscore_clip` | `3.0` | `translated_proxy` | 1-10 subjective UX scale mapping — Symmetric truncation bound [-3, +3] SD for standardized trait coordinates. |
| `status_income_log2_slope` | `1.15` | `translated_proxy` | Income-ratio status proxy — Slope mapping log2(income / 50000) into approximate status z-score when 1-10 status is skipped. |
| `gamma_smooth_floor` | `0.25` | `translated_proxy` | Continuous Hall-hours blend translation — Asymptotic initial-fit floor in smooth mode: w_init(H) = 0.25 + 0.75 * 0.5^(H/90). |
| `gamma_step_acq_base` | `0.25` | `translated_proxy` | Hall (2018) stage-blend mapping — Starting tested-history weight immediately above H = 0 hrs in step mode. |
| `gamma_step_acq_span` | `0.15` | `translated_proxy` | Hall (2018) stage-blend mapping — Linear ramp span from 0.25 to 0.40 across the acquaintance stage (0 < H < 50 hrs). |
| `gamma_step_casual` | `0.45` | `translated_proxy` | Hall (2018) stage-blend mapping — Tested-history blend weight in step mode for casual friends (50 <= H < 90 hrs). |
| `gamma_step_friend` | `0.6` | `translated_proxy` | Hall (2018) stage-blend mapping — Tested-history blend weight in step mode for friends (90 <= H < 200 hrs). |
| `gamma_step_close_asymp` | `0.75` | `translated_proxy` | Hall (2018) stage-blend mapping — Asymptotic tested-history weight for close friendships (H >= 200 hrs). |
| `gamma_step_close_amp` | `0.1` | `translated_proxy` | Hall (2018) stage-blend mapping — Exponential ramp amplitude from 0.65 at H = 200 hrs toward 0.75. |
| `gamma_step_close_scale` | `200.0` | `translated_proxy` | Hall (2018) stage-blend mapping — Hours scale constant for the close-friend blend ramp above H = 200 hrs. |
| `context_dep_t0` | `0.62` | `translated_proxy` | Mollenhorst et al. (2014) context proxy — Initial meeting-context dependency share lambda_ctx(0) = 62% (not attraction/blend weight). |
| `context_dep_asymptote` | `0.08` | `translated_proxy` | Mollenhorst et al. (2014) context proxy — Asymptotic context-dependency share floor once a tie transcends its original venue. |
| `context_dep_scale_hours` | `110.0` | `translated_proxy` | Mollenhorst et al. (2014) context proxy — Hours decay scale for lambda_ctx(H) = 0.08 + (0.62 - 0.08)*exp(-H/110). |
| `base_annual_drift_hazard` | `0.065` | `translated_proxy` | Mollenhorst (2014) & Wrzus (2013) anchor — Baseline annual drift hazard (6.5%/yr) at neutral 5.5/10 pillars, below 10%/yr general network churn. |
| `close_tier_hazard_log_bonus` | `-0.22` | `translated_proxy` | Wrzus et al. (2013) Psychol. Bull. — Log-hazard inertia bonus once cumulative hours clear >= 200 hrs (close ties resist churn). |
| `activity_starvation_hazard_mult` | `1.38` | `translated_proxy` | Roberts & Dunbar (2011, 2015) — Annual drift multiplier when male ties drop to text/talk-only with no recurring ritual. |
| `activity_starvation_sat_drag` | `-0.65` | `translated_proxy` | Roberts & Dunbar (2011, 2015) — Satisfaction drag when male friendships lack recurring shared shoulder-to-shoulder activity. |
| `club_group_buffer_hazard_mult` | `0.78` | `translated_proxy` | David-Barrett et al. (2015) PLOS ONE — Protective drift multiplier when friendship sits inside a >=3-person crew, club, or team. |
| `geo_distance_hazard_mult` | `1.3` | `translated_proxy` | Mollenhorst et al. (2014) Social Networks — Annual drift multiplier when >50 mi apart without scheduled in-person/online anchors. |
| `geo_distance_sat_drag` | `-0.45` | `translated_proxy` | Mollenhorst et al. (2014) Social Networks — Satisfaction drag for long-distance (>50 mi) ties lacking reliable visit/co-play schedules. |
| `dyadic_withdrawal_hazard_mult` | `1.2` | `translated_proxy` | Burton-Chellew & Dunbar (2015) / Wrzus (2013) — Annual drift multiplier in Scenario B when new romance/marriage squeezes hangout bandwidth. |
| `young_kids_crunch_hazard_mult` | `1.18` | `translated_proxy` | Wrzus et al. (2013) Psychol. Bull. — Annual drift multiplier in Scenario B during early-parenthood bandwidth squeeze (kids < 6). |
| `partner_veto_hazard_mult` | `1.45` | `translated_proxy` | Romantic-network interference proxy — Annual drift multiplier when a spouse or romantic partner actively resents/blocks the friendship. |
| `partner_veto_sat_drag` | `-0.9` | `translated_proxy` | Romantic-network interference proxy — Satisfaction drag when a spouse or romantic partner is hostile toward the friendship. |
| `partner_crunch_sat_drag` | `-0.3` | `translated_proxy` | Wrzus et al. (2013) bandwidth proxy — Modest satisfaction drag when life-stage divergence or young kids compress time without ritual. |
| `money_friction_sat_drag` | `-0.55` | `translated_proxy` | Reciprocity norm tension proxy — Satisfaction drag from unpaid loans, freeloading, or awkward spending-bracket mismatches. |
| `scenario_c_ritual_hazard_mult` | `0.72` | `translated_proxy` | Ritual + group buffer protective proxy — Scenario C annual hazard multiplier with ritual/balance/club guardrails (never erases trust breach). |

#### Heuristic Priors (`heuristic_prior` — 51 constants)

| Parameter | Value | Tier | Empirical Basis / Rationale |
| :--- | :--- | :--- | :--- |
| `weights_activity` | `(0.2, 0.42, 0.28, 0.1)` | `heuristic_prior` | Male friendship weight matrix (ACTIVITY) — Raw (L, A, H, V) weights for situational/hobby buddy ties (auto-normalized to 1.00). |
| `weights_core_early` | `(0.28, 0.3, 0.24, 0.18)` | `heuristic_prior` | Male friendship weight matrix (CORE < 50h) — Raw (L, A, H, V) weights for early inner-circle ties under 50 hrs (auto-normalized). |
| `weights_core_established` | `(0.38, 0.24, 0.2, 0.18)` | `heuristic_prior` | Male friendship weight matrix (CORE >= 50h) — Raw (L, A, H, V) weights for established inner-circle ties >= 50 hrs (auto-normalized). |
| `ideal_pl_intercept` | `1.4` | `heuristic_prior` | Euclidean friendship specification — Loyalty/trustworthiness ideal intercept in P_L = 1.40 + 0.20*L_i. |
| `ideal_pl_slope` | `0.2` | `heuristic_prior` | Euclidean friendship specification — Self-loyalty slope in P_L = 1.40 + 0.20*L_i. |
| `ideal_pa_core_intercept` | `0.9` | `heuristic_prior` | Euclidean friendship specification — Core-context agency/activity ideal intercept in P_A = 0.90 + 0.35*A_i. |
| `ideal_pa_core_slope` | `0.35` | `heuristic_prior` | Euclidean friendship specification — Core-context self-agency slope in P_A = 0.90 + 0.35*A_i. |
| `ideal_pa_act_intercept` | `1.2` | `heuristic_prior` | Euclidean friendship specification — Activity-context agency ideal intercept in P_A = 1.20 + 0.30*A_i. |
| `ideal_pa_act_slope` | `0.3` | `heuristic_prior` | Euclidean friendship specification — Activity-context self-agency slope in P_A = 1.20 + 0.30*A_i. |
| `ideal_ph` | `1.25` | `heuristic_prior` | Euclidean friendship specification — Humor/banter/low-ego ease ideal P_H = 1.25. |
| `euclidean_scale` | `2.5` | `heuristic_prior` | Euclidean friendship specification — Deficit slope in V_Euclid = max(0, 10 - 2.50*d_E). |
| `early_halo_scale` | `0.4` | `heuristic_prior` | Euclidean friendship specification — Early standout halo slope for H_eff < 50 hrs above +1.0 SD. |
| `early_halo_threshold` | `1.0` | `heuristic_prior` | Euclidean friendship specification — Standardized trait threshold (+1.0 SD) activating early standout halo. |
| `early_halo_cutoff_hours` | `50.0` | `heuristic_prior` | Euclidean friendship specification — Cumulative hours cutoff (< 50 hrs) for standout trait halo. |
| `shared_ordeal_halo_bonus` | `0.35` | `heuristic_prior` | Crucible bonding heuristic — Bonus pts in H_halo for shared ordeal/crucible when H_eff < 90 hrs. |
| `psi_trust_floor_mult` | `2.1` | `heuristic_prior` | Alliance friction Psi_friction — Core trust/discretion breach floor penalty when betrayal_flag=True or L_j < -1.0. |
| `psi_trust_l_cutoff` | `-1.0` | `heuristic_prior` | Alliance friction Psi_friction — Friend loyalty z-score threshold (L_j < -1.0) activating trust floor penalty. |
| `psi_trust_activity_dampen` | `0.5` | `heuristic_prior` | Alliance friction Psi_friction — Context multiplier dampening trust breach penalty in casual ACTIVITY buddy ties. |
| `psi_asym_slope` | `3.2` | `heuristic_prior` | Alliance friction Psi_friction — One-way initiation kink slope: 3.20 * max(0, b_init - b_0). |
| `psi_asym_core_deadzone` | `0.65` | `heuristic_prior` | Alliance friction Psi_friction — Initiation-share deadzone (65%) in CORE friendships before asymmetry kink activates. |
| `psi_asym_act_deadzone` | `0.75` | `heuristic_prior` | Alliance friction Psi_friction — Initiation-share deadzone (75%) in ACTIVITY buddy ties before asymmetry kink activates. |
| `init_fatigue_sat_slope` | `-1.8` | `heuristic_prior` | One-way effort fatigue prior — Satisfaction drag per unit of initiation share above 0.65. |
| `init_asym_hazard_slope` | `1.2` | `heuristic_prior` | One-way effort drift hazard prior — Annual hazard slope in 1 + 1.20 * max(0, b_init - 0.70). |
| `init_asym_hazard_deadzone` | `0.7` | `heuristic_prior` | One-way effort drift hazard prior — Initiation share (70%) above which annual drift hazard rises continuously. |
| `psi_envy_slope` | `0.9` | `heuristic_prior` | Alliance friction Psi_friction — Zero-sum rivalry kink slope: 0.90*rho_comp*m_bond*(0.60 + max(0, \|dS\| - 0.50)). |
| `psi_envy_base` | `0.6` | `heuristic_prior` | Alliance friction Psi_friction — Baseline rivalry cost even at small status gaps when rho_comp > 0. |
| `psi_envy_gap_deadzone` | `0.5` | `heuristic_prior` | Alliance friction Psi_friction — Status z-score gap (0.50 SD) above which rivalry tension amplifies linearly. |
| `psi_pre_status_bond_mult` | `0.45` | `heuristic_prior` | Alliance friction Psi_friction — Dampening multiplier (55% reduction) on rivalry kink when bond predates status gap (B0=1). |
| `trust_breach_hazard_mult` | `1.65` | `heuristic_prior` | Trust-breach hazard prior — Annual dissolution hazard multiplier for unresolved betrayal / L_j < -1.0 (retained in Scen C). |
| `rivalry_high_hazard_mult` | `1.25` | `heuristic_prior` | Status-rivalry hazard prior — Annual drift hazard multiplier when psi_envy >= 0.60. |
| `b_core_cam_weight` | `0.5` | `heuristic_prior` | Brotherhood chemistry composite prior — Weight of everyday camaraderie (B_cam) inside B_core when crisis depth is observed. |
| `b_core_vuln_weight` | `0.5` | `heuristic_prior` | Brotherhood chemistry composite prior — Weight of crisis-tested vulnerability (B_vuln) inside B_core when observed. |
| `pre_crisis_uncertainty_pts` | `0.9` | `heuristic_prior` | Pre-crisis uncertainty flag — Provisional +/- 0.9 pt uncertainty band flagged when B_vuln is skipped. |
| `d_ij_weights` | `(0.45, 0.4, 0.15)` | `heuristic_prior` | Tested-history composite prior — Weights of (z(B_core), z(M_core), z(V_align)) inside live dyadic score D_ij. |
| `d_score_intercept` | `5.0` | `heuristic_prior` | Tested-history D_score prior — Intercept in D_score = clamp(5.0 + 2.2*D_ij, 0, 10). |
| `d_score_slope` | `2.2` | `heuristic_prior` | Tested-history D_score prior — Slope in D_score = clamp(5.0 + 2.2*D_ij, 0, 10). |
| `s_base_weights` | `(0.35, 0.25, 0.15, 0.15, 0.1)` | `heuristic_prior` | Orthogonal satisfaction prior — Base satisfaction weights across (M_core, B_core, H_ease, V_align, C_ij); re-normalized if skipped. |
| `sigma_ref` | `1.6` | `heuristic_prior` | 10-pt rating SD benchmark prior — Reference SD (1.6 pts on 1-10 scale) for N=1 diagnostic residuals (Actual - Pred)/1.6. |
| `p0_mcore_log_hazard_slope` | `-0.16` | `heuristic_prior` | Compounded drift anchor prior — Log-hazard slope per point of equal-weighted M_core above 5.5 (no sub-item double-counting). |
| `p0_valign_log_hazard_slope` | `-0.09` | `heuristic_prior` | Compounded drift anchor prior — Log-hazard slope per point of V_align above 5.5 in baseline annual drift hazard h_0. |
| `q0_sat_logit_anchor` | `0.0` | `heuristic_prior` | High-satisfaction log-odds anchor Q_0 — Neutral log-odds intercept for 10-yr high-satisfaction (>=7.5/10) projection at 5.5/10 pillars. |
| `q0_pillar_weights` | `(0.38, 0.24, 0.22, 0.14)` | `heuristic_prior` | Orthogonal Q_0 log-odds prior — Log-odds slopes per point above 5.5 across orthogonal (M_core, B_core, V_align, C_ij). |
| `q0_logit_act_starve` | `-0.45` | `heuristic_prior` | Q_0 activity-starvation prior — Log-odds adjustment when male friendship lacks recurring shared activity. |
| `q0_logit_geo_dist` | `-0.3` | `heuristic_prior` | Q_0 geographic distance prior — Log-odds adjustment for >50 mi distance without visit/co-play schedule. |
| `q0_logit_partner_veto` | `-0.75` | `heuristic_prior` | Q_0 partner-interference prior — Log-odds adjustment when a spouse/partner resents or blocks the friendship. |
| `q0_logit_trust_breach` | `-0.95` | `heuristic_prior` | Q_0 trust-breach prior — Log-odds adjustment for betrayal / L_j < -1.0 (strictly retained in Scenario C). |
| `q0_logit_guard_missing` | `-0.35` | `heuristic_prior` | Q_0 guardrail prior — Log-odds penalty per missing maintenance anchor (ritual, balanced effort, club/partner). |
| `q0_logit_scen_b_squeeze` | `-0.4` | `heuristic_prior` | Q_0 Scenario B bandwidth-squeeze prior — Log-odds adjustment in Scenario B under unbuffered romance/kids transition squeeze. |
| `q0_logit_scen_c_lift` | `0.6` | `heuristic_prior` | Q_0 Scenario C protective prior — Log-odds lift when recurring ritual + balanced effort + club/partner guardrails hold. |
| `legacy_half_life_hours` | `90.0` | `heuristic_prior` | Linear-legacy comparison mode — Legacy half-life hours preserved only when --scoring linear-legacy is requested. |
| `legacy_static_floor` | `0.25` | `heuristic_prior` | Linear-legacy comparison mode — Legacy initial-fit floor preserved only when --scoring linear-legacy is requested. |

### Male-Male Friendship References and Citation Audit

Only primary peer-reviewed studies and institutional research surveys are cited below. Blogs, aggregators, and secondary calculator pages are excluded.

#### Primary Peer-Reviewed Studies and Institutional Reports

- **Hall, J. A. (2011).** Sex differences in friendship expectations: A meta-analysis. *Journal of Social and Personal Relationships*, 28(6), 723–747. (37 manuscripts, 36 samples, $N = 8{,}825$; agency $d = -0.34$, communion $d = 0.39$, solidarity $d = 0.03$, symmetrical reciprocity $d = 0.17$.)
- **Hall, J. A. (2018 online / 2019 print).** How many hours does it take to make a friend? *Journal of Social and Personal Relationships*. (~50 hrs casual friend, ~90 hrs friend, >200 hrs close friend.) `[TODO: link primary journal vol/pp and DOI]`
- **Krems, J. A., & Conroy-Beam, D. (2020).** First tests of Euclidean preference integration in friendship: Euclidean friend value and power asymmetries in friendships. *Evolution and Human Behavior*, 41(3), 188–198.
- **Mollenhorst, G., Völker, B., & Flap, H. (2014).** Changes in personal relationships: How social contexts affect the emergence and discontinuation of relationships. *Social Networks*, 37, 65–80. (48% of personal network members retained over 7 years; 30% in the same role; meeting-opportunity loss drives discontinuation.)
- **Burton-Chellew, M. N., & Dunbar, R. I. M. (2015).** Romance and reproduction are socially costly. *Evolutionary Behavioral Sciences*, 9, 229–241. (Under age 36, entering romance displaces ~1.6 non-partner alters from the ~5-person support clique.)
- **David-Barrett, T., Rotkirch, A., Carney, J., Behncke Izquierdo, I., Krems, J. A., Townley, D., McDaniell, E., Byrne-Smith, A., & Dunbar, R. I. M. (2015).** Women favour dyadic relationships, but men prefer clubs: Cross-cultural evidence from social networking. *PLOS ONE*, 10(3), e0118329.
- **Roberts, S. G. B., & Dunbar, R. I. M. (2011).** Communication in social networks: Effects of kinship, network size, and emotional closeness. *Personal Relationships*, 18(3), 439–452.
- **Roberts, S. G. B., & Dunbar, R. I. M. (2015).** Managing relationship decay: Network, gender, and contextual effects. *Human Nature*, 26, 426–450.
- **Oswald, D. L., Clark, E. M., & Kelly, C. M. (2004).** Friendship maintenance: An analysis of individual and dyad behaviors. *Journal of Social and Personal Relationships*. `[TODO: link primary journal vol/pp and DOI]`
- **Wrzus, C., Hänel, M., Wagner, J., & Neyer, F. J. (2013).** Social network changes and life events across the life span: A meta-analysis. *Psychological Bulletin*, 139(1), 53–80.
- **Dunbar, R. I. M. (2018).** The anatomy of friendship. *Trends in Cognitive Sciences*. `[TODO: link primary journal vol/pp and DOI]`
- **Sutcliffe, A., Dunbar, R., Binder, J., & Arrow, H. (2012).** Relationships and the social brain: Integrating psychological and evolutionary perspectives. *British Journal of Psychology*. `[TODO: link primary journal vol/pp and DOI]`
- **Cox, D. A. (2021).** *The State of American Friendship: Change, Challenges, and Loss* (*American Perspectives Survey*, Survey Center on American Life). (Men reporting zero close friends rose from 3% in 1990 to 15% in 2021; 6+ close friends fell from 55% to 27%.)

#### Heuristic Calibration Priors Flagged for Future Longitudinal Fitting

- The `(L, A, H, V)` weight matrix, `Psi_friction` slopes (`2.10`, `3.20`, `0.90`), `B_core` split (`0.50 / 0.50`), `gamma(H)` milestone blend, `lambda_ctx(H)` venue-dependency curve, and compounded hazard/log-odds multipliers are **translated proxies and heuristic priors**, not regression coefficients estimated from a single longitudinal male-friendship dataset. Users can log longitudinal follow-ups (`>= 14` days apart) and benchmark them with `--benchmark <file>`.
