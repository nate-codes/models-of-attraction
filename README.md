[readme_attraction_hypergamy_model.md](https://github.com/user-attachments/files/37069211/readme_attraction_hypergamy_model.md)
# Evidence-Based Attraction & Hypergamy Relationship Model (Local CLI)

A free, zero-dependency Python 3 command-line tool that evaluates male-female relationships using reproducible empirical findings from mate-selection research, hypergamy economics, longitudinal marital studies, and cross-cultural dynamics.

* **100% Local & Private:** Runs entirely on your computer with zero network calls or tracking.
* **Zero Dependencies:** Uses only the Python 3 standard library.
* **Frictionless Skipping:** Press **Enter** on any question you prefer not to answer—the model re-weights automatically with zero error messages.
* **Self-Auditing:** Optionally supply your actual Attraction and Satisfaction ratings to compute the model's exact accuracy and Mean Absolute Error ($\text{MAE}$) on your own relationship.

---

## Quick Start

1. Make sure you have **Python 3.8+** installed (`python3 --version`).
2. Download or clone this repository:
   ```bash
   git clone https://github.com/<your-username>/<your-repo-name>.git
   cd <your-repo-name>
   ```
3. Run the script locally:
   ```bash
   python3 hypergamy_attraction_model.py
   ```
   *(Optional: pass `--no-color` if your terminal does not support ANSI colors.)*
4. Answer as many or as few questions as you like (press **Enter** to skip any item). When prompted with **`Ready to crunch the numbers.`**, press **Enter** to display your full statistical report and optionally export it to `.txt` or `.json`.

---

## Empirical Anchors & Predictive Ceilings

An honest attraction model states where quantitative forecasting stops:

| Stage / Mechanism | Empirical Benchmark |
| :--- | :--- |
| Pre-date trait & preference matching ($> 100$ variables) | $\approx 0\%$ of unique dyadic chemistry (mean trait match $\beta = 0.04$) |
| Longitudinal baseline prediction ($43$ studies, $N = 11{,}196$ couples) | $\le 18\%$ of follow-up satisfaction variance |
| Active post-pairing processes (commitment, appreciation, sex, repair) | $\le 45\%$ of relationship quality variance |
| Consensus half-life in recurring social environments | $\approx 2.2$ months |
| Blind-date attraction penalty past stated upper age limit ($N = 4{,}542$) | $0\%$ |
| Male unemployment marital dissolution shock | $+33\%$ relative risk |
| Mid-marriage female income-share status-shift zone | $40\%$ (unvoiced male distress onset) to $50\%$ (parity kink) |
| Husband $> 2$ years younger population hazard multiplier | $\approx 1.28\times$ to $1.30\times$ |

---

## Plain-Language Mathematical Algorithm

All calculations below match `hypergamy_attraction_model.py` exactly. Whenever a user skips a field, the engine substitutes neutral population defaults and reports overall data completeness:

$$C_{\text{data}} = \frac{N_{\text{answered}}}{N_{\text{core}}} \times 100\%$$

Define the bounding helper function:

$$\operatorname{clamp}(x, a, b) = \min\!\big(\max(x, a),\, b\big)$$

---

### 1. Meeting Channel & the $2.2$-Month Consensus Half-Life

At cold online screening ($t = 0$), static rank markers (looks, height, income proxies) carry $100\%$ of screening weight. As two people interact across recurring real-world exposure over $t$ months, static consensus weight decays exponentially with a half-life of $2.2$ months while live dyadic chemistry takes over:

$$W_{\text{static}}(t) = 100 \times (0.5)^{t / 2.2}$$

$$W_{\text{dyadic}}(t) = 100 - W_{\text{static}}(t)$$

The model evaluates this pair twice: at relationship entry ($t = t_{\text{pre}}$) and today ($t = t_{\text{pre}} + t_{\text{together}}$).

---

### 2. Why You Matched (Compensatory Euclidean Market Fit)

Starting from a neutral market baseline of $52.0\%$, the model adds compensatory trade-off terms reflecting assortative mating, relative hypergamy ($I_m > I_f$), local single-adult viability ($I_{\text{single}}$), and timeline alignment:

$$M_{\text{fit}} = \operatorname{clamp}\!\left(52.0 + \Delta_{\text{edu}} + \Delta_{\text{rel}} + \Delta_{\text{floor}} + \Delta_{\text{time}} + \Delta_{\text{age}} + \Delta_{\text{looks}} + \Delta_{\text{arb}},\; 15.0,\; 96.0\right)$$

Where:
* $\Delta_{\text{edu}} \in \{+12.0,\; +6.0,\; -4.0\}$ for exact, $1$-tier, or wider educational match.
* $\Delta_{\text{rel}} \in \{+11.0,\; +5.0,\; -6.0\}$ depending on whether $I_m > I_f$, $I_m = I_f > 0$, or $I_m < I_f$ at pairing.
* $\Delta_{\text{floor}} = +8.0$ if $I_m / I_{\text{single}} \ge 0.90$, else $-10.0\,(0.90 - I_m / I_{\text{single}})$.
* $\Delta_{\text{time}} = +10.0$ if marriage and family timelines align, else $-14.0$.
* $\Delta_{\text{age}} = +5.0$ if female age $a_f \ge 31$ with an aligned marriage timeline (reflecting relaxed proxy filters for reliability).
* $\Delta_{\text{looks}} = +4.0$ when looks sit within the assortative band ($|L_m - L_f| \le 1.5$) or reflect compensatory trading ($L_m - L_f > 1.5$).
* $\Delta_{\text{arb}} = +4.0$ for cross-market educational/age arbitrage (cross-cultural graduate-degree partner aged $\ge 30$).

---

### 3. Cold Static vs. Dynamic Attraction ($1$--$10$ Scale)

First, compute the **cold static filter baseline** using physical attractiveness ratings ($L_{\text{partner}}, L_{\text{user}}$):

$$A_{\text{static}} = \operatorname{clamp}\!\left(0.65\, L_{\text{partner}} + 0.35\, L_{\text{user}} - 0.50,\; 2.0,\; 9.2\right)$$

Next, compute the **active relational mean** ($\bar{R}_{\text{active}}$) and **core baseline floor mean** ($\bar{F}_{\text{core}}$) across all answered ratings (defaulting to $7.0$ if skipped):

$$\bar{R}_{\text{active}} = \frac{R_{\text{commit}} + R_{\text{apprec}} + R_{\text{conflict}}}{3}, \qquad \bar{F}_{\text{core}} = \frac{F_{\text{kind}} + F_{\text{rel}} + F_{\text{stab}} + F_{\text{val}}}{4}$$

Let the post-half-life dyadic weight be bounded between $35\%$ and $72\%$, and apply a small erotic/alignment drag $D_{\text{val}}$ when Shared Values ($F_{\text{val}}$) drop below $7.0$:

$$w_d = \operatorname{clamp}\!\left(\frac{W_{\text{dyadic}}(t_{\text{total}})}{100},\; 0.35,\; 0.72\right)$$

$$D_{\text{val}} = \begin{cases} 0.22\,(7.0 - F_{\text{val}}) & \text{if } F_{\text{val}} < 7.0 \\ 0 & \text{otherwise} \end{cases}$$

The **dynamic attraction score** blends static physical baseline with post-pairing responsiveness:

$$A_{\text{dyn}} = \operatorname{clamp}\!\left((1 - w_d)\, A_{\text{static}} + w_d\,\big(0.65\,\bar{R}_{\text{active}} + 0.35\,\bar{F}_{\text{core}}\big) - D_{\text{val}},\; 1.5,\; 9.8\right)$$

---

### 4. Predicted Current Overall Satisfaction ($1$--$10$ Scale)

Raw satisfaction weights active post-pairing behavior most heavily, reflecting its $\le 45\%$ empirical share of relationship quality:

$$S_{\text{raw}} = 0.52\,\bar{R}_{\text{active}} + 0.23\,\bar{F}_{\text{core}} + 0.25\,A_{\text{dyn}}$$

Structural and cultural script friction penalties are then subtracted:

$$P_{\text{friction}} = P_{\text{val}} + P_{\text{culture}} + P_{\text{timeline}} + P_{\text{ego}}$$

Where:
* **Shared Values Gap:** $P_{\text{val}} = 0.32\,(7.0 - F_{\text{val}})$ if $F_{\text{val}} \le 6.5$, else $0$.
* **Cross-Cultural & Linguistic Script Distance:**
  $$P_{\text{culture}} = 0.40\,\mathbb{I}_{\text{cross-cultural}} + 0.18\,\mathbb{I}_{\text{ESL}} + 0.17\,\mathbb{I}_{\text{parent-barrier}}$$
* **Timeline Misalignment:** $P_{\text{timeline}} = 1.10\,\mathbb{I}_{\text{misaligned}}$.
* **Active Male Provider Ego Stress:** $P_{\text{ego}} = 0.65\,\mathbb{I}_{\text{provider-stress}}$.

$$S_{\text{pred}} = \operatorname{clamp}\!\left(S_{\text{raw}} - P_{\text{friction}},\; 1.0,\; 9.8\right)$$

---

### 5. Self-Audit Accuracy Metrics (Optional Ground Truth)

If the user provides their actual ratings $y_i \in \{A_{\text{actual}},\, S_{\text{actual}}\}$, the model evaluates prediction error and relative accuracy for each provided metric $i = 1, \dots, k$:

$$e_i = \hat{y}_i - y_i, \qquad \text{Acc}_i = \operatorname{clamp}\!\left(\left(1 - \frac{|e_i|}{\max(y_i,\, 1.0)}\right) \times 100\%,\; 0\%,\; 100\%\right)$$

$$\text{MAE} = \frac{1}{k}\sum_{i=1}^{k} |e_i|, \qquad \text{Composite Accuracy} = \frac{1}{k}\sum_{i=1}^{k} \text{Acc}_i$$

---

### 6. Long-Term Conditional Odds ($5$--$10$ Year Scenarios)

Long-term marital survival ($P_{\text{surv}}$) and odds of sustaining high satisfaction ($\ge 7.5 / 10$, denoted $P_{\text{sat}}$) are evaluated across three conditional paths using the following structural components:

* **Active Relational Strength Bonus:**
  $$B_{\text{rel}} = \operatorname{clamp}\!\left(4.5\,(\bar{R}_{\text{active}} - 6.5),\; -15.0,\; 14.0\right)$$
* **Shared Values Alignment Shift** (centered at $F_{\text{val}} = 7.0$):
  $$V_{\text{surv}} = \operatorname{clamp}\!\left(2.0\,(F_{\text{val}} - 7.0),\; -8.0,\; 6.0\right), \qquad V_{\text{sat}} = \operatorname{clamp}\!\left(3.5\,(F_{\text{val}} - 7.0),\; -14.0,\; 10.5\right)$$
* **Single-Earner Local Family Budget Squeeze** (comparing male income $I_m$ against local Cost-of-Living family floor $I_{\text{floor}} \in \{\$62\text{k}, \$74\text{k}, \$86\text{k}, \$108\text{k}\}$):
  $$D_{\text{budget}} = \begin{cases} \operatorname{clamp}\!\left(\dfrac{|I_m - I_{\text{floor}}|}{2200},\; 4.0,\; 22.0\right) & \text{if } I_m < I_{\text{floor}} \\ 0 & \text{otherwise} \end{cases}$$
* **Empirical Risk Multipliers:**
  * $D_{\text{age}} = 5.0$ if $a_f - a_m > 2$ years, else $0$.
  * $D_{\text{unemp}} = 14.0$ if male is not employed full-time, else $0$.
  * $D_{\text{time}} = 16.0$ if marriage/kids timelines are misaligned, else $0$.
  * $D_{\text{cult}} = 7.0$ if cross-cultural with high parental approval pressure, $3.5$ if cross-cultural alone, else $0$.
  * $D_{\text{rev}} = 14.0$ if female expects male to out-earn her (unbuffered reversal shock), else $7.0$.
  * $D_{\text{chore}} = 0.0$ if domestic labor is genuinely $50/50$, else $9.0$ (second-shift resentment).

#### Scenario A: Traditional Single-Earner / Status Quo
$$P_{\text{surv}}^{(A)} = \operatorname{clamp}\!\left(70.0 + B_{\text{rel}} - D_{\text{age}} - D_{\text{unemp}} - D_{\text{time}} - 0.45\,D_{\text{budget}} + V_{\text{surv}},\; 25.0,\; 92.0\right)$$

$$P_{\text{sat}}^{(A)} = \operatorname{clamp}\!\left(56.0 + B_{\text{rel}} - 0.80\,D_{\text{age}} - D_{\text{unemp}} - D_{\text{time}} - D_{\text{budget}} - D_{\text{cult}} + V_{\text{sat}},\; 15.0,\; 88.0\right)$$

#### Scenario B: Unbuffered Female Out-Earning ($> 50\%$ Share Without Resetting Norms/Chores)
$$P_{\text{surv}}^{(B)} = \operatorname{clamp}\!\left(72.0 + B_{\text{rel}} - D_{\text{age}} - D_{\text{unemp}} - D_{\text{time}} - 0.40\,D_{\text{rev}} - 0.35\,D_{\text{chore}} + V_{\text{surv}},\; 28.0,\; 90.0\right)$$

$$P_{\text{sat}}^{(B)} = \operatorname{clamp}\!\left(62.0 + B_{\text{rel}} - 0.60\,D_{\text{age}} - D_{\text{unemp}} - D_{\text{time}} - D_{\text{rev}} - D_{\text{chore}} - 0.50\,D_{\text{cult}} + V_{\text{sat}},\; 20.0,\; 86.0\right)$$

#### Scenario C: Proactive Alignment (Clears Economic Floor *or* Activates All $3$ Guardrails + Cultural Compact)
$$P_{\text{surv}}^{(C)} = \operatorname{clamp}\!\left(80.0 + 0.80\,B_{\text{rel}} - 0.40\,D_{\text{age}} - 0.70\,D_{\text{time}} + 0.50\,V_{\text{surv}},\; 45.0,\; 94.0\right)$$

$$P_{\text{sat}}^{(C)} = \operatorname{clamp}\!\left(74.0 + 0.85\,B_{\text{rel}} - 0.40\,D_{\text{age}} - 0.80\,D_{\text{time}} + 0.60\,V_{\text{sat}},\; 38.0,\; 90.0\right)$$

---

## License & Disclaimer

Released under the **MIT License**—free to fork, modify, and share. This tool is an educational statistical synthesis of population-level relationship research and is not a substitute for professional couples counseling or financial advice.
