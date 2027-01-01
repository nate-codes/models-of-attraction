# Evidence-Based Attraction & Hypergamy Model (CLI)

A free, zero-dependency Python 3 command-line tool that evaluates human male-female relationship matching, cold vs. dynamic attraction, current satisfaction, income-hypergamy guardrails, and 5-10 year conditional odds using empirical relationship science.

## Features

- **100% Local & Private:** Pure Python 3.8+ standard library. No accounts, no API keys, no pip installs, and no data leaves your machine.
- **Zero-Friction Skipping:** Press **Enter** on any question you prefer not to answer or do not know; the model smoothly re-weights skipped fields and prints a `Data Completeness %`.
- **Windows Double-Click Safe:** Pure ASCII console output prevents legacy Windows codepage crashes, and the terminal window stays open after saving so you can scroll and read everything at your own pace.
- **Custom `.txt` Export:** Save your full report under any filename you choose right next to the script.

---

## Quick Start

1. Download `hypergamy_attraction_model.py` (requires Python 3.8 or newer).
2. Double-click `hypergamy_attraction_model.py` on Windows, **or** open a terminal in its folder and run:

```bash
python hypergamy_attraction_model.py
```

*(On macOS/Linux use `python3 hypergamy_attraction_model.py`. Pass `--no-color` if your terminal does not support ANSI colors.)*

3. Answer as many or as few questions as you like (press **Enter** to skip any item). When prompted with **`Ready to crunch the numbers.`**, press **Enter** to view your full report and optionally save it to a custom-named `.txt` file.

---

## Mathematical Specification of the Algorithm

Every calculation in `hypergamy_attraction_model.py` follows the explicit equations below.

### 1. Consensus Half-Life Decay (Cold Filter vs. Recurring Exposure)

At initial cold profile screening ($t = 0$), consensus static status rank carries $100\%$ weight and unique live chemistry carries $0\%$. Over total exposure duration $t = t_{\text{pre}} + t_{\text{rel}}$ (in months), static rank decays with an empirical half-life of $2.2$ months:

$$
W_{\text{static}}(t) = 0.5^{t / 2.2}
$$

$$
W_{\text{dyadic}}(t) = 1 - W_{\text{static}}(t)
$$

### 2. Core Trait Floors & Active Post-Pairing Responsiveness

Let $F_{\text{kind}}, F_{\text{rel}}, F_{\text{stab}}, F_{\text{val}} \in [1, 10]$ denote kindness, reliability, emotional stability, and shared core values, and let $R_{\text{comm}}, R_{\text{appr}}, R_{\text{conf}} \in [1, 10]$ denote perceived commitment, mutual appreciation, and constructive conflict handling:

$$
\bar{F}_{\text{other}} = \frac{F_{\text{kind}} + F_{\text{rel}} + F_{\text{stab}}}{3}
$$

$$
R_{\text{core}} = \frac{R_{\text{comm}} + R_{\text{appr}} + R_{\text{conf}}}{3}
$$

### 3. Cold Static Attraction vs. Full Dynamic Attraction

Using partner visual attractiveness $L_p \in [1, 10]$ and user visual attractiveness $L_u \in [1, 10]$, the cold-market static attraction baseline ($t = 0$) is:

$$
A_{\text{static}} = \mathrm{clamp}(0.65 L_p + 0.35 L_u - 0.50, \ 2.0, \ 9.5)
$$

Incorporating active responsiveness, shared values, and the half-life shift toward live dyadic chemistry gives dynamic attraction:

$$
A_{\text{dyn}} = \mathrm{clamp}(0.32 A_{\text{static}} + 0.48 R_{\text{core}} + 0.20 F_{\text{val}} + 0.15 (W_{\text{dyadic}}(t) - 0.5), \ 1.5, \ 9.8)
$$

### 4. Predicted Current Overall Satisfaction

Base relational satisfaction integrates active responsiveness, dynamic attraction, baseline character floors, and shared values:

$$
S_{\text{base}} = 0.45 R_{\text{core}} + 0.25 A_{\text{dyn}} + 0.15 \bar{F}_{\text{other}} + 0.15 F_{\text{val}}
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
S_{\text{pred}} = \mathrm{clamp}(S_{\text{base}} + \Delta_{\text{econ}} + \Delta_{\text{prov}} + \Delta_{\text{share}} + \Delta_{\text{cult}} + \Delta_{\text{time}}, \ 1.0, \ 9.8)
$$

### 5. Ground-Truth Accuracy & Mean Absolute Error

When optional ground-truth ratings $A_{\text{actual}}$ and/or $S_{\text{actual}}$ are provided, the CLI grades itself using Mean Absolute Error (MAE) on the 10-point scale:

$$
\text{MAE} = \frac{1}{k} \sum_{i=1}^{k} | \hat{y}_i - y_i |
$$

$$
\text{Accuracy} = \max\left(0, \ \left(1 - \frac{\text{MAE}}{10}\right) \times 100\%\right)
$$

### 6. Conditional 5-10 Year Survival & High-Satisfaction Odds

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

---

## Where Quantitative Modeling Ends (Empirical Predictive Ceilings)

This tool explicitly reports its empirical limits alongside every prediction:

1. **Unforecastable Initial Chemistry ($\sim 0\%$):** Across machine-learning benchmarks with over $100$ pre-date trait and preference variables, unique relationship-specific desire before meeting is roughly $0\%$ predictable, and trait-preference matching averages $\beta = 0.04$ across $35$ traits.
2. **Baseline Longitudinal Ceiling ($\le 18\%$):** Across $43$ longitudinal studies ($N = 11{,}196$ couples), all baseline psychological and relational variables combined explain up to $18\%$ of follow-up satisfaction and cannot reliably predict whose trajectory climbs versus declines.
3. **Active Post-Pairing Lever ($\le 45\%$):** Ongoing commitment, appreciation, sexual satisfaction, and constructive conflict repair account for up to $45\%$ of relationship quality.
4. **Moving Cultural Parameters:** Female-breadwinning penalties are not immutable natural laws; cohort trends and experimental data show they recede as household labor and egalitarian norms catch up with women's economic parity.