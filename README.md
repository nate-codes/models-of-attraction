# Evidence-Based Attraction & Hypergamy Model (CLI)

A free, zero-dependency Python 3 command-line tool that evaluates human male-female relationship matching, cold vs. dynamic attraction, erotic & physical chemistry, current satisfaction, income-hypergamy guardrails, diagnostic residuals, and 5-10 year conditional odds using empirical relationship science.

## 1-Click Launch & Offline Download (No CLI or Python Required)

- **Run Instantly (GitHub Pages — 100% Local in Browser):** [https://nate-codes.github.io/models-of-attraction/](https://nate-codes.github.io/models-of-attraction/)
- **1-Click Offline Download (Windows / Mac / Linux):** [Download AttractionModel.html](https://github.com/nate-codes/models-of-attraction/releases/latest/download/AttractionModel.html) — Double-clicking the downloaded file opens the full app completely offline with zero OS security warnings.

## Features

- **100% Local & Private:** Pure Python 3.8+ standard library. No accounts, no API keys, no pip installs, and no data leaves your machine.
- **Zero-Friction Skipping:** Press **Enter** on any question you prefer not to answer or do not know; the model smoothly re-weights skipped fields and prints a `Data Completeness %`.
- **Pre-Intimacy Safe:** Separates non-sexual physical chemistry ($E_{\text{phys}}$) from optional sexual satisfaction ($E_{\text{sex}}$) so pre-intimacy relationships are neither penalized as zero nor silently treated as fully observed.
- **Windows Double-Click Safe:** Pure ASCII console output prevents legacy Windows codepage crashes, and the terminal window stays open after saving so you can scroll and read everything at your own pace.
- **Custom `.txt` Export & Multi-Case Benchmarking:** Save your full report under any filename you choose right next to the script, and optionally benchmark $N \ge 5$ logged relationships via `--benchmark <history.csv|history.json>`.

---

## Quick Start

1. Download `evidence_based_attraction_hypergamy_model_cli.py` (requires Python 3.8 or newer).
2. Double-click `evidence_based_attraction_hypergamy_model_cli.py` on Windows, **or** open a terminal in its folder and run:

```bash
python evidence_based_attraction_hypergamy_model_cli.py
```

*(On macOS/Linux use `python3 evidence_based_attraction_hypergamy_model_cli.py`. Pass `--no-color` if your terminal does not support ANSI colors.)*

3. Answer as many or as few questions as you like (press **Enter** to skip any item). When prompted with **`Ready to crunch the numbers.`**, press **Enter** to view your full report and optionally save it to a custom-named `.txt` file.
4. *(Optional, once you have $N \ge 5$ logged cases)* Compute the model's MAE Skill Score against a naive constant-mean baseline from a local CSV or JSON history file:

```bash
python3 evidence_based_attraction_hypergamy_model_cli.py --benchmark history.csv
```

---

## Mathematical Specification of the Algorithm

Every calculation in `evidence_based_attraction_hypergamy_model_cli.py` follows the explicit equations below.

### 1. Effective Static Weight & Consensus Half-Life Decay

At initial cold profile screening ($t = 0$), consensus static rank carries $100\%$ weight and live dyadic chemistry carries $0\%$. Over total exposure duration $t = t_{\text{pre}} + t_{\text{rel}}$ (in months), static rank decays with an empirical half-life of $2.2$ months toward an asymptotic floor $\omega_{\min} = 0.25$ so visual baseline never vanishes completely:

$$
w_s(t) = \omega_{\min} + (1 - \omega_{\min}) \cdot 0.5^{t / 2.2}, \qquad \omega_{\min} = 0.25
$$

$$
w_d(t) = 1 - w_s(t)
$$

Boundary behavior: $w_s(0) = 1.00$ ($100\%$ static / $0\%$ live), $w_s(2.0) \approx 0.65$ ($65\%$ / $35\%$), $w_s(6.0) \approx 0.36$ ($36\%$ / $64\%$), and $w_s(t) \to 0.25$ as $t \to \infty$.

### 2. Core Trait Floors, Responsiveness, & Erotic/Physical Chemistry ($E_{\text{core}}$)

Let $F_{\text{kind}}, F_{\text{rel}}, F_{\text{stab}}, F_{\text{val}} \in [1, 10]$ denote kindness, reliability, emotional stability, and shared core values, and let $R_{\text{comm}}, R_{\text{appr}}, R_{\text{conf}} \in [1, 10]$ denote perceived commitment, mutual appreciation, and constructive conflict handling (averaged over answered items within each group):

$$
\bar{F}_{\text{other}} = \frac{F_{\text{kind}} + F_{\text{rel}} + F_{\text{stab}}}{3}
$$

$$
R_{\text{core}} = \frac{R_{\text{comm}} + R_{\text{appr}} + R_{\text{conf}}}{3}
$$

Two optional chemistry inputs on $[1, 10]$ capture physical desire separately from warmth/reliability:
- $E_{\text{phys}}$: Non-sexual physical pull, affectionate warmth, banter, and sensual tension.
- $E_{\text{sex}}$ (optional / skippable): Active sexual frequency and satisfaction (left blank if physical intimacy has not started yet).

$E_{\text{core}}$ is defined conditionally so pre-intimacy relationships are neither penalized as zero nor silently treated as fully observed:

$$
E_{\text{core}} = \begin{cases} 0.45 E_{\text{phys}} + 0.55 E_{\text{sex}}, & \text{if } E_{\text{phys}} \text{ and } E_{\text{sex}} \text{ are observed} \\ E_{\text{phys}}, & \text{if } E_{\text{sex}} \text{ is pending (flag } \pm 1.0 \text{ pt uncertainty)} \\ E_{\text{sex}}, & \text{if only } E_{\text{sex}} \text{ is observed} \end{cases}
$$

If both $E_{\text{phys}}$ and $E_{\text{sex}}$ are skipped, $E_{\text{core}}$ is omitted and the remaining weights in $A_{\text{live}}$ and $S_{\text{base}}$ are re-normalized smoothly so skipped fields never drag scores downward.

### 3. Assortative Static Attraction ($A_{\text{static}}$) & True Convex Dynamic Attraction ($A_{\text{dyn}}(t)$)

Using partner visual attractiveness $L_p \in [1, 10]$ and user visual attractiveness $L_u \in [1, 10]$, subjective static attraction enforces reference-point consistency (raising $L_u$ never artificially inflates attraction to a fixed partner $L_p$):

$$
A_{\text{static}} = \mathrm{clamp}\Big(L_p - 0.25 \max(0, \ L_u - L_p) + 0.10 \max(0, \ L_p - L_u), \ 1.5, \ 9.5\Big)
$$

When $L_p = L_u$, $A_{\text{static}} = L_p$ cleanly; dating visually downward ($L_p < L_u$) applies a $-0.25$ per-point reference penalty, while dating visually upward ($L_p > L_u$) adds a modest $+0.10$ per-point lift. Reciprocal cold-market selection friction ($-\gamma |L_p - L_u|$, with $\gamma = 2.5$ points per visual gap point on the $0\text{--}100\%$ scale) is modeled separately in Section 1's Structural Match Alignment Score rather than folded into $A_{\text{static}}$.

Live dyadic attraction $A_{\text{live}}$ places half its weight on erotic/physical chemistry alongside active responsiveness and shared values, and $A_{\text{dyn}}(t)$ forms a true convex half-life mixture governed by $w_s(t)$:

$$
A_{\text{live}} = 0.50 E_{\text{core}} + 0.35 R_{\text{core}} + 0.15 F_{\text{val}}
$$

$$
A_{\text{dyn}}(t) = \mathrm{clamp}\Big(w_s(t) \, A_{\text{static}} + \big(1 - w_s(t)\big) A_{\text{live}}, \ 1.5, \ 9.8\Big)
$$

At $t = 0$ (cold app match), $w_s(0) = 1.0$, so $A_{\text{dyn}}(0) = A_{\text{static}}$ with no artificial jump.

### 4. Predicted Current Overall Satisfaction ($S_{\text{pred}}$)

To avoid double-counting $R_{\text{core}}$, base satisfaction is built directly from the five orthogonal pillars (weights summing to $1.00$, smoothly re-normalized if $E_{\text{core}}$ is skipped):

$$
S_{\text{base}} = 0.36 R_{\text{core}} + 0.24 E_{\text{core}} + 0.15 \bar{F}_{\text{other}} + 0.15 F_{\text{val}} + 0.10 A_{\text{static}}
$$

Structural and cultural drag terms are then applied:

- **Single-Adult Economic Viability Floor Drag** ($\rho_{\text{single}} = I_u / F_{\text{single}}$):

$$
\Delta_{\text{econ}} = -2.2 \cdot (\max(0, \ 1 - \rho_{\text{single}}))^{1.3} - 0.85 \cdot \mathbb{I}_{\text{not full-time}}
$$

- **Uncomfortable Provider-Norm Drag:** $\Delta_{\text{prov}} = -0.75$ if the female partner expects higher male income *and* the male partner feels stressed/uncomfortable with that expectation; $0$ otherwise.
- **Active $40\%\text{--}50\%$ Unbuffered Earnings-Share Drag:** For non-egalitarian unions where partner income share $s_p = I_p / (I_u + I_p)$ already meets or exceeds $0.40$, $\Delta_{\text{share}} = -0.45$ for $0.40 \le s_p < 0.50$ and $-0.90$ for $s_p \ge 0.50$.
- **Cross-Cultural & Parental Script Drag:** When partners come from markedly different national/cultural upbringings, script friction scales with the gap below $F_{\text{val}} = 8$:

$$
\Delta_{\text{cult}} = -0.35 - 0.10 \cdot \max(0, \ 8 - F_{\text{val}}) - 0.10 \cdot \mathbb{I}_{\text{parental barrier}}
$$

- **Timeline Mismatch Drag:** $\Delta_{\text{time}} = -1.40$ if marriage/children timelines do not align; $0$ otherwise.

Combining all terms:

$$
S_{\text{pred}} = \mathrm{clamp}\Big(S_{\text{base}} + \Delta_{\text{econ}} + \Delta_{\text{prov}} + \Delta_{\text{share}} + \Delta_{\text{cult}} + \Delta_{\text{time}}, \ 1.0, \ 9.8\Big)
$$

### 5. Diagnostic Residuals ($N = 1$) & Multi-Relationship MAE Skill Score ($N \ge 5$)

For a single relationship ($N = 1$), raw percentage "accuracy" like $(1 - \text{MAE}/10) \times 100\%$ is misleading because even a constant guess of $7.0$ scores $80\text{--}90\%$. Instead, when optional ground-truth ratings $y_i$ ($A_{\text{actual}}$ and/or $S_{\text{actual}}$) are provided, the CLI computes signed residuals ($\text{Actual} - \text{Predicted}$) scaled against a realistic 10-point relationship rating standard deviation ($\sigma_{\text{ref}} = 1.6$):

$$
e_i = y_i - \hat{y}_i, \qquad z_i = \frac{e_i}{\sigma_{\text{ref}}}
$$

| Residual Band | Magnitude | Diagnostic Interpretation |
| :--- | :--- | :--- |
| **Aligned** | $\|z_i\| \le 0.5$ ($\le 0.8$ pts) | Gut matches the structural + dyadic inputs within normal rating noise |
| **Notable Divergence** | $0.5 < \|z_i\| \le 1.0$ ($0.8\text{--}1.6$ pts) | Unmodeled factor active (e.g., pending intimacy, banter, or hidden stress) |
| **Strong Signal** | $\|z_i\| > 1.0$ ($> 1.6$ pts) | Positive $e_i$: chemistry outperforming the spreadsheet; Negative $e_i$: unmodeled friction |

When $N \ge 5$ relationships are logged in a CSV or JSON history file (`actual_attraction`, `pred_attraction`, `actual_satisfaction`, `pred_satisfaction`) and evaluated with `--benchmark <file>`, the tool computes the **MAE Skill Score** against a naive constant baseline (sample mean $\bar{y}$):

$$
\text{Skill}_{\text{MAE}} = 1 - \frac{\text{MAE}_{\text{model}}}{\text{MAE}_{\text{baseline}}}
$$

A score of $0.00$ means no better than guessing the sample average, negative means worse than the naive baseline, and $+0.30$ represents a $30\%$ reduction in error.

### 6. Conditional 5-10 Year Survival & High-Satisfaction Odds (Coarse 5-Point Bands)

Baseline 10-year survival ($P_0$) and high-satisfaction ($\ge 7.5/10$, $Q_0$) anchors are initialized from active responsiveness, shared values, commitment, and dynamic attraction:

$$
P_0 = \mathrm{clamp}(56 + 2.8 (R_{\text{core}} - 5) + 1.8 (F_{\text{val}} - 5) + 1.2 (R_{\text{comm}} - 5), \ 25, \ 90)
$$

$$
Q_0 = \mathrm{clamp}(48 + 4.2 (R_{\text{core}} - 5) + 3.2 (F_{\text{val}} - 5) + 1.5 (A_{\text{dyn}} - 5), \ 18, \ 88)
$$

Let $\delta_{\text{fam}} = \max(0, \ 1 - I_u / F_{\text{family}})$ be the local single-earner family floor shortfall, $m_{\text{guard}} \in \{0, 1, 2\}$ be the count of missing egalitarian/domestic-equity guardrails, and $U_{\text{surv}}, U_{\text{sat}}$ be the unemployment divorce-shock penalties ($-22\% / -24\%$ if not steadily employed full-time). After adding demographic, timeline, and cultural modifiers ($\alpha_{\text{surv}}, \alpha_{\text{sat}}$), the three conditional pathways are:

- **Scenario A (Traditional Single-Earner on Current Income):**

$$
P_A = \mathrm{clamp}(P_0 + \alpha_{\text{surv}} - 18 \delta_{\text{fam}} + U_{\text{surv}}, \ 15, \ 92)
$$

$$
Q_A = \mathrm{clamp}(Q_0 + \alpha_{\text{sat}} - 52 \delta_{\text{fam}} + U_{\text{sat}}, \ 10, \ 90)
$$

- **Scenario B (Partner Out-Earns $> 50\%$ Without Resetting Norms & Chores):**

$$
P_B = \mathrm{clamp}(P_0 + \alpha_{\text{surv}} - 4.5 m_{\text{guard}} + U_{\text{surv}}, \ 15, \ 92)
$$

$$
Q_B = \mathrm{clamp}(Q_0 + \alpha_{\text{sat}} - 11.0 m_{\text{guard}} - 4.0 \mathbb{I}_{\text{trad mom}} + U_{\text{sat}}, \ 10, \ 90)
$$

- **Scenario C (Clears Local Family Floor OR Activates All 3 Guardrails + Cultural Compact):**

$$
P_C = \mathrm{clamp}(P_0 + \alpha_{\text{age+time, surv}} + 13, \ 25, \ 94)
$$

$$
Q_C = \mathrm{clamp}(Q_0 + \alpha_{\text{age+time, sat}} + 15, \ 20, \ 92)
$$

To prevent false precision against the $\le 18\%$ longitudinal variance ceiling in Section 7, every Section 5 odds estimate $p$ is reported as a **coarse 15-point band snapped to 5-point increments** (e.g., $69.3\%$ displays as `60%-75%`), computed via $[5\lfloor p/5 \rfloor - 5, \ 5\lfloor p/5 \rfloor + 10]$ bounded to $[5\%, 95\%]$.

---

## Where Quantitative Modeling Ends (Empirical Predictive Ceilings)

This tool explicitly reports its empirical limits alongside every prediction:

1. **Unforecastable Initial Chemistry ($\sim 0\%$):** Across machine-learning benchmarks with over $100$ pre-date trait and preference variables, unique relationship-specific desire before meeting is roughly $0\%$ predictable, and trait-preference matching averages $\beta = 0.04$ across $35$ traits.
2. **Baseline Longitudinal Ceiling ($\le 18\%$):** Across $43$ longitudinal studies ($N = 11{,}196$ couples), all baseline psychological and relational variables combined explain up to $18\%$ of follow-up satisfaction and cannot reliably predict whose trajectory climbs versus declines.
3. **Active Post-Pairing Lever ($\le 45\%$):** Ongoing commitment, appreciation, sexual satisfaction, and constructive conflict repair account for up to $45\%$ of relationship quality.
4. **Moving Cultural Parameters:** Female-breadwinning penalties are not immutable natural laws; cohort trends and experimental data show they recede as household labor and egalitarian norms catch up with women's economic parity.