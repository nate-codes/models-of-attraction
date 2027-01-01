#!/usr/bin/env python3
"""
Evidence-Informed Attraction & Relationship Friction Model (Interactive CLI)
============================================================================
A free, local, zero-dependency Python 3 tool implementing the Multi-Stage
Hypergamous Attraction Model (heuristic calibration) with full parameter
provenance disclosure, continuous status-parity kinks, dual time-decay
blending, compounded annual-hazard scenario projections, post-pairing
qualitative maintenance check-ins, and hardened multi-case benchmarking.

Key Architecture Highlights:
  1. Asymmetric Weighted Euclidean Deficit on Standardized Traits T=(A,S,W,I)
     with Early Standout Halo (t < 1 mo) and Auto-Normalized Weight Rows
  2. Continuous Two-Sided Status Floor & Parity Kink Psi_status (LT only; 0 in ST)
     modulated by traditionalism (tau), pre-commitment reversal (R0), and
     transient vs. persistent crossover dynamics
  3. Dual Time-Decay Blending (--decay-mode step|smooth) + Informational
     Consensus Variance Share lambda(t) (distinct from attraction weight)
  4. Pre-Intimacy Safe Chemistry (E_phys vs. optional E_sex with +/- 1.0 pt flag)
  5. Compounded Annual-Hazard 10-Year Projections (Killewald 2.5% -> 3.3% / ~6.1 pp),
     Scenario C Unemployment Retention Fix, Qualitative Structural Friction Tiers,
     and Wide Heuristic Bands Bounded by <=18% Longitudinal R^2
  6. Central PARAMETERS Provenance Registry (--show-provenance) & Hardened
     --benchmark Mode (Concurrent Halo Bias & Small-Sample Warnings + RMSE)

Compatibility:
  - Pure Python 3.8+ standard library (no pip installs required).
  - Pure ASCII terminal output (safe for Windows double-click / conhost).
  - Press Enter on any question to skip cleanly with zero error messages.
"""

from __future__ import annotations

import csv
import ctypes
from dataclasses import dataclass
from datetime import datetime
import json
import math
import os
import re
import subprocess
import sys
import textwrap
import traceback
from typing import Any, Optional


# ---------------------------------------------------------------------------
# 1. PARAMETER PROVENANCE REGISTRY (SINGLE SOURCE OF TRUTH FOR ALL CONSTANTS)
# ---------------------------------------------------------------------------
PROVENANCE_TIERS = ("published_estimate", "translated_proxy", "heuristic_prior")


@dataclass(frozen=True)
class ParameterSpec:
    """Metadata record for a single model parameter or empirical anchor."""

    value: Any
    tier: str  # "published_estimate" | "translated_proxy" | "heuristic_prior"
    source_label: str
    note: str


PARAMETERS: dict[str, ParameterSpec] = {
    # --- PUBLISHED ESTIMATES ---
    "consensus_var_t0": ParameterSpec(
        value=0.300,
        tier="published_estimate",
        source_label="Eastwick et al. (2025) PNAS",
        note="Market-consensus variance share in desirability at initial acquaintance (t = 0).",
    ),
    "consensus_var_t3": ParameterSpec(
        value=0.130,
        tier="published_estimate",
        source_label="Eastwick et al. (2025) PNAS",
        note="Reported consensus variance share anchor near ~3 months of acquaintance.",
    ),
    "consensus_var_t9": ParameterSpec(
        value=0.052,
        tier="published_estimate",
        source_label="Eastwick et al. (2025) PNAS",
        note="Reported consensus variance share anchor near ~9 months of acquaintance.",
    ),
    "consensus_var_asymptote": ParameterSpec(
        value=0.046,
        tier="published_estimate",
        source_label="Eastwick et al. (2025) PNAS fit",
        note="Asymptotic consensus variance floor in lambda(t) = 0.046 + (0.300 - 0.046)*exp(-0.317*t).",
    ),
    "consensus_var_decay_k": ParameterSpec(
        value=0.317,
        tier="published_estimate",
        source_label="Eastwick et al. (2025) PNAS fit",
        note="Exponential decay rate k = ln(2)/2.19 mo for market-consensus variance share lambda(t).",
    ),
    "consensus_half_life_months": ParameterSpec(
        value=2.19,
        tier="published_estimate",
        source_label="Eastwick et al. (2025) PNAS",
        note="Empirical half-life (2.19 months) of the decaying component of consensus variance.",
    ),
    "killewald_baseline_annual_hazard": ParameterSpec(
        value=0.025,
        tier="published_estimate",
        source_label="Killewald (PSID marital dissolution)",
        note="Baseline annual marital dissolution hazard (2.5%/yr; 10-yr survival (1-0.025)^10 = 77.6%).",
    ),
    "killewald_unemp_annual_hazard": ParameterSpec(
        value=0.033,
        tier="published_estimate",
        source_label="Killewald (PSID marital dissolution)",
        note="Annual dissolution hazard (3.3%/yr, ~+33%) when husband lacks full-time work (<1,500 hrs/yr).",
    ),
    "killewald_unemp_rel_risk": ParameterSpec(
        value=1.33,
        tier="published_estimate",
        source_label="Killewald (PSID marital dissolution)",
        note="Published ~+33% relative annual divorce risk associated with male non-full-time employment.",
    ),
    "baseline_r2_ceiling": ParameterSpec(
        value=0.18,
        tier="published_estimate",
        source_label="Joel et al. (2020) PNAS (43 studies, N=11,196)",
        note="Upper bound (<=18%) of follow-up satisfaction variance explained by baseline individual traits.",
    ),
    "active_rel_r2_ceiling": ParameterSpec(
        value=0.45,
        tier="published_estimate",
        source_label="Joel et al. (2020) PNAS (43 studies, N=11,196)",
        note="Upper bound (<=45%) of relationship quality explained by active post-pairing processes.",
    ),
    "predate_ml_r2_ceiling": ParameterSpec(
        value=0.00,
        tier="published_estimate",
        source_label="Joel, Eastwick, & Finkel (2017)",
        note="Pre-date ML predictability ceiling (~0% variance across >100 pre-interaction variables).",
    ),
    "midlife_gray_divorce_or": ParameterSpec(
        value=2.77,
        tier="published_estimate",
        source_label="Midlife gray-divorce earnings literature",
        note="+177% gray-divorce odds ratio (OR=2.77), gated strictly behind optional midlife_gray_divorce mode.",
    ),
    # --- TRANSLATED PROXIES ---
    "gamma_step_asymptote": ParameterSpec(
        value=0.72,
        tier="translated_proxy",
        source_label="Paper stage-blend mapping",
        note="Asymptotic live-chemistry weight in step mode: gamma(t) = 0.72 - 0.30*exp(-0.22*t) for t > 0.",
    ),
    "gamma_step_amp": ParameterSpec(
        value=0.30,
        tier="translated_proxy",
        source_label="Paper stage-blend mapping",
        note="Exponential ramp amplitude in step mode (gamma(0+) = 0.42 rising toward 0.72).",
    ),
    "gamma_step_rate": ParameterSpec(
        value=0.22,
        tier="translated_proxy",
        source_label="Paper stage-blend mapping",
        note="Monthly rate constant (0.22/mo) for dyadic weight ramp in step decay mode.",
    ),
    "smooth_static_floor": ParameterSpec(
        value=0.28,
        tier="translated_proxy",
        source_label="Half-life continuous blend translation",
        note="Asymptotic static weight floor in smooth mode: w_s(t) = 0.28 + 0.72*0.5^(t/2.19).",
    ),
    "zscore_midpoint": ParameterSpec(
        value=5.5,
        tier="translated_proxy",
        source_label="1-10 subjective UX scale mapping",
        note="Midpoint of 1-10 rating scale mapped to z = 0.0 (subjective proxy for population mean).",
    ),
    "zscore_scale": ParameterSpec(
        value=1.5,
        tier="translated_proxy",
        source_label="1-10 subjective UX scale mapping",
        note="Divisor mapping 1-10 subjective ratings onto [-3, +3] z-score proxy: (x - 5.5)/1.5.",
    ),
    "zscore_clip": ParameterSpec(
        value=3.0,
        tier="translated_proxy",
        source_label="1-10 subjective UX scale mapping",
        note="Symmetric truncation bound [-3, +3] SD for standardized trait coordinates.",
    ),
    "income_zscore_log2_slope": ParameterSpec(
        value=1.25,
        tier="translated_proxy",
        source_label="Local living-wage income proxy",
        note="Slope translating log2(income / local_single_floor) into approximate status z-score when 1-10 status is skipped.",
    ),
    "cohort_hr_1968": ParameterSpec(
        value=1.70,
        tier="translated_proxy",
        source_label="Cohort divorce HR trend (1968-1988)",
        note="Historical cohort hazard-ratio anchor for female-breadwinner divorce risk (receding over cohorts).",
    ),
    "cohort_hr_1990s": ParameterSpec(
        value=1.36,
        tier="translated_proxy",
        source_label="Cohort divorce HR trend (1990s)",
        note="Transitional cohort hazard-ratio anchor for female-breadwinner divorce risk.",
    ),
    "cohort_hr_modern": ParameterSpec(
        value=1.05,
        tier="translated_proxy",
        source_label="Cohort divorce HR trend (modern, 1.04-1.05 ns)",
        note="Recent cohort hazard-ratio anchor showing receding female-breadwinner divorce penalty.",
    ),
    "domestic_inequity_sat_drag": ParameterSpec(
        value=-0.35,
        tier="translated_proxy",
        source_label="Second-shift / leisure-gap synthesis",
        note="Satisfaction drag proxy when domestic equity is absent under >=40% female share or high crossover risk.",
    ),
    "domestic_inequity_hazard_mult": ParameterSpec(
        value=1.12,
        tier="translated_proxy",
        source_label="Second-shift / domestic equity synthesis",
        note="Annual dissolution hazard multiplier when domestic equity guardrail is missing in Scenario B.",
    ),
    "egalitarian_missing_hazard_mult": ParameterSpec(
        value=1.10,
        tier="translated_proxy",
        source_label="Egalitarian norm / status-shift synthesis",
        note="Annual dissolution hazard multiplier when explicit egalitarian alignment is missing in Scenario B.",
    ),
    "trad_mom_clash_hazard_mult": ParameterSpec(
        value=1.06,
        tier="translated_proxy",
        source_label="Role-expectation clash proxy",
        note="Modest hazard multiplier in Scenario B when partner prefers a traditional homemaker role.",
    ),
    "cultural_base_drag": ParameterSpec(
        value=-0.35,
        tier="translated_proxy",
        source_label="Cross-cultural script distance proxy",
        note="Base satisfaction drag when partners have markedly different cultural upbringings.",
    ),
    "cultural_val_slope": ParameterSpec(
        value=-0.10,
        tier="translated_proxy",
        source_label="Cross-cultural script distance proxy",
        note="Additional cross-cultural drag per point shared values fall below 8.0.",
    ),
    "cultural_parental_drag": ParameterSpec(
        value=-0.10,
        tier="translated_proxy",
        source_label="Parental language/distance barrier proxy",
        note="Extra satisfaction drag when a parental language or distance barrier is present.",
    ),
    "cultural_hazard_mult": ParameterSpec(
        value=1.06,
        tier="translated_proxy",
        source_label="Cross-cultural friction hazard proxy",
        note="Annual hazard multiplier for unnegotiated cross-cultural script distance.",
    ),
    "cultural_perm_hazard_mult": ParameterSpec(
        value=0.95,
        tier="translated_proxy",
        source_label="Marital permanence norm protective proxy",
        note="Protective hazard multiplier when cross-cultural permanence norm pairs with high commitment (>=8.0).",
    ),
    "timeline_mismatch_sat_drag": ParameterSpec(
        value=-1.40,
        tier="translated_proxy",
        source_label="Family timeline incompatibility proxy",
        note="Satisfaction drag when marriage/children timelines do not align (LT context).",
    ),
    "timeline_mismatch_hazard_mult": ParameterSpec(
        value=1.55,
        tier="translated_proxy",
        source_label="Family timeline incompatibility proxy",
        note="Annual hazard multiplier when marriage/children timelines do not align.",
    ),
    "age_gap_hazard_mult": ParameterSpec(
        value=1.12,
        tier="translated_proxy",
        source_label="Age-gap demographic proxy",
        note="Modest annual hazard multiplier when partner is >2 years older than evaluator.",
    ),
    "econ_single_floor_drag": ParameterSpec(
        value=-2.20,
        tier="translated_proxy",
        source_label="Local living-wage floor proxy",
        note="Satisfaction penalty multiplier for shortfall below local 1-adult living-wage floor.",
    ),
    "econ_single_floor_exp": ParameterSpec(
        value=1.30,
        tier="translated_proxy",
        source_label="Local living-wage floor proxy",
        note="Convex exponent on local 1-adult living-wage shortfall.",
    ),
    "econ_unemp_sat_drag": ParameterSpec(
        value=-0.85,
        tier="translated_proxy",
        source_label="Male employment viability floor proxy",
        note="Satisfaction drag when male partner lacks steady full-time employment.",
    ),
    "econ_fam_shortfall_hazard_mult": ParameterSpec(
        value=1.35,
        tier="translated_proxy",
        source_label="Local single-earner family floor proxy",
        note="Annual hazard multiplier at 100% shortfall below local 1-earner family floor (Scenario A).",
    ),
    "provider_stress_sat_drag": ParameterSpec(
        value=-0.75,
        tier="translated_proxy",
        source_label="Concealed provider-stress proxy",
        note="Satisfaction drag when male partner feels stressed/uncomfortable with provider expectation.",
    ),
    "scenario_c_guardrail_hazard_mult": ParameterSpec(
        value=0.80,
        tier="translated_proxy",
        source_label="Guardrail / viability protection proxy",
        note="Protective annual hazard multiplier in Scenario C (never overrides male unemployment hazard).",
    ),
    # --- HEURISTIC PRIORS ---
    "ideal_pa_intercept": ParameterSpec(
        value=1.20,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Ideal attractiveness intercept in P_A = 1.2 + 0.25*A_i.",
    ),
    "ideal_pa_slope": ParameterSpec(
        value=0.25,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Self-attractiveness slope in P_A = 1.2 + 0.25*A_i.",
    ),
    "ideal_pw": ParameterSpec(
        value=1.50,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Universal warmth/trustworthiness ideal P_W = 1.5.",
    ),
    "ideal_ps_f_lt_intercept": ParameterSpec(
        value=1.10,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Female long-term status ideal intercept in P_S = 1.1 + 0.30*S_i.",
    ),
    "ideal_ps_f_lt_slope": ParameterSpec(
        value=0.30,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Female long-term status ideal slope in P_S = 1.1 + 0.30*S_i.",
    ),
    "ideal_ps_other_intercept": ParameterSpec(
        value=0.50,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Non-(F, LT) status ideal intercept in P_S = 0.5 + 0.20*S_i.",
    ),
    "ideal_ps_other_slope": ParameterSpec(
        value=0.20,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Non-(F, LT) status ideal slope in P_S = 0.5 + 0.20*S_i.",
    ),
    "weights_st_F": ParameterSpec(
        value=(0.62, 0.12, 0.16, 0.10),
        tier="heuristic_prior",
        source_label="Multi-Stage Model weight table (ST Women)",
        note="Raw (A, S, W, I) weights for Women in short-term context (sum = 1.00; auto-normalized).",
    ),
    "weights_st_M": ParameterSpec(
        value=(0.62, 0.04, 0.16, 0.10),
        tier="heuristic_prior",
        source_label="Multi-Stage Model weight table (ST Men)",
        note="Raw (A, S, W, I) weights for Men in short-term context (raw sum = 0.92; auto-normalized to 1.00).",
    ),
    "weights_lt0_F": ParameterSpec(
        value=(0.34, 0.30, 0.20, 0.16),
        tier="heuristic_prior",
        source_label="Multi-Stage Model weight table (LT t=0 Women)",
        note="Raw (A, S, W, I) weights for Women in long-term initial screening (sum = 1.00; auto-normalized).",
    ),
    "weights_lt0_M": ParameterSpec(
        value=(0.48, 0.11, 0.23, 0.18),
        tier="heuristic_prior",
        source_label="Multi-Stage Model weight table (LT t=0 Men)",
        note="Raw (A, S, W, I) weights for Men in long-term initial screening (sum = 1.00; auto-normalized).",
    ),
    "weights_ltpos_F": ParameterSpec(
        value=(0.28, 0.20, 0.32, 0.20),
        tier="heuristic_prior",
        source_label="Multi-Stage Model weight table (LT t>0 Women)",
        note="Raw (A, S, W, I) weights for Women in ongoing long-term relationships (sum = 1.00; auto-normalized).",
    ),
    "weights_ltpos_M": ParameterSpec(
        value=(0.36, 0.10, 0.34, 0.20),
        tier="heuristic_prior",
        source_label="Multi-Stage Model weight table (LT t>0 Men)",
        note="Raw (A, S, W, I) weights for Men in ongoing long-term relationships (sum = 1.00; auto-normalized).",
    ),
    "euclidean_scale": ParameterSpec(
        value=2.60,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Deficit slope in V_Euclid = max(0, 10 - 2.6*d_E).",
    ),
    "early_halo_scale": ParameterSpec(
        value=0.45,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Early standout halo multiplier in H_halo = 0.45*max(0, max(T_j) - 1.0) for t < 1 mo.",
    ),
    "early_halo_threshold": ParameterSpec(
        value=1.00,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Standardized trait threshold (+1.0 SD) above which early standout halo activates.",
    ),
    "early_halo_cutoff_months": ParameterSpec(
        value=1.00,
        tier="heuristic_prior",
        source_label="Multi-Stage Model specification",
        note="Exposure duration cutoff (t < 1 month) for early standout halo.",
    ),
    "psi_f_floor_mult": ParameterSpec(
        value=1.80,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Female LT unemployment / low-status floor penalty multiplier: 1.80*(0.5 + 0.5*tau).",
    ),
    "psi_f_floor_s_cutoff": ParameterSpec(
        value=-1.00,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Partner status z-score threshold (S_j < -1.0) triggering female LT status floor.",
    ),
    "psi_f_kink_slope": ParameterSpec(
        value=0.95,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Female LT downward status-gap kink slope: 0.95*m_F*max(0, -0.25 - delta_S).",
    ),
    "psi_f_kink_threshold": ParameterSpec(
        value=-0.25,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Female LT relative status threshold (-0.25 SD) where downward status-gap kink begins.",
    ),
    "psi_f_m_r0": ParameterSpec(
        value=0.45,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Female kink moderator m_F when pre-commitment female earnings advantage existed (R0 = 1).",
    ),
    "psi_f_m_base": ParameterSpec(
        value=0.60,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Female kink moderator intercept m_F = 0.60 + 0.80*tau when R0 = 0.",
    ),
    "psi_f_m_tau": ParameterSpec(
        value=0.80,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Female kink moderator traditionalism slope when R0 = 0.",
    ),
    "psi_m_kink_slope": ParameterSpec(
        value=0.85,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Male LT partner-out-earning threat kink slope: 0.85*m_M*max(0, delta_S - 0.20).",
    ),
    "psi_m_kink_threshold": ParameterSpec(
        value=0.20,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Male LT relative status threshold (+0.20 SD) where male status-threat kink begins.",
    ),
    "psi_m_m_r0": ParameterSpec(
        value=0.15,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Male kink moderator m_M when pre-commitment female earnings advantage existed (R0 = 1).",
    ),
    "psi_m_m_base": ParameterSpec(
        value=0.35,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Male kink moderator intercept m_M = 0.35 + 1.15*tau when R0 = 0.",
    ),
    "psi_m_m_tau": ParameterSpec(
        value=1.15,
        tier="heuristic_prior",
        source_label="Multi-Stage Model Psi_status",
        note="Male kink moderator traditionalism slope when R0 = 0.",
    ),
    "psi_transient_kink_dampen": ParameterSpec(
        value=0.15,
        tier="heuristic_prior",
        source_label="Crossover persistence heuristic",
        note="Dampening multiplier (85% reduction toward 0) on Psi_status kink term when crossover is transient (3+ crossings); never dampens floor term.",
    ),
    "d_score_intercept": ParameterSpec(
        value=5.00,
        tier="heuristic_prior",
        source_label="Multi-Stage Model D_score",
        note="Intercept in D_score = clip(5.0 + 2.2*D_ij, 0, 10).",
    ),
    "d_score_slope": ParameterSpec(
        value=2.20,
        tier="heuristic_prior",
        source_label="Multi-Stage Model D_score",
        note="Slope in D_score = clip(5.0 + 2.2*D_ij, 0, 10).",
    ),
    "e_core_phys_weight": ParameterSpec(
        value=0.45,
        tier="heuristic_prior",
        source_label="Chemistry composite prior",
        note="Weight of non-sexual physical chemistry (E_phys) in E_core when E_sex is also observed.",
    ),
    "e_core_sex_weight": ParameterSpec(
        value=0.55,
        tier="heuristic_prior",
        source_label="Chemistry composite prior",
        note="Weight of active sexual satisfaction (E_sex) in E_core when both chemistry items are observed.",
    ),
    "pre_intimacy_uncertainty_pts": ParameterSpec(
        value=1.00,
        tier="heuristic_prior",
        source_label="Pre-intimacy uncertainty flag",
        note="Provisional +/- 1.0 pt uncertainty band flagged when E_sex is skipped and E_phys proxies E_core.",
    ),
    "d_ij_ecore_weight": ParameterSpec(
        value=0.50,
        tier="heuristic_prior",
        source_label="Live dyadic composite prior",
        note="Weight of E_core z-score inside live dyadic interaction score D_ij.",
    ),
    "d_ij_rcore_weight": ParameterSpec(
        value=0.35,
        tier="heuristic_prior",
        source_label="Live dyadic composite prior",
        note="Weight of active responsiveness (R_core) z-score inside D_ij.",
    ),
    "d_ij_fval_weight": ParameterSpec(
        value=0.15,
        tier="heuristic_prior",
        source_label="Live dyadic composite prior",
        note="Weight of shared core values (F_val) z-score inside D_ij.",
    ),
    "s_base_weights": ParameterSpec(
        value=(0.36, 0.24, 0.15, 0.15, 0.10),
        tier="heuristic_prior",
        source_label="Orthogonal satisfaction prior",
        note="Base satisfaction weights across (R_core, E_core, F_other, F_val, C_ij/A_static); re-normalized if E_core skipped.",
    ),
    "sigma_ref": ParameterSpec(
        value=1.60,
        tier="heuristic_prior",
        source_label="10-pt rating SD benchmark prior",
        note="Reference standard deviation (1.6 pts on 1-10 scale) for diagnostic z-residuals (Actual - Pred)/1.6.",
    ),
    "p0_rcore_log_hazard_slope": ParameterSpec(
        value=-0.14,
        tier="heuristic_prior",
        source_label="Compounded hazard anchor prior",
        note="Log-hazard slope per point of equal-weighted R_core above 5.5 (no R_comm double-counting).",
    ),
    "p0_fval_log_hazard_slope": ParameterSpec(
        value=-0.10,
        tier="heuristic_prior",
        source_label="Compounded hazard anchor prior",
        note="Log-hazard slope per point of F_val above 5.5 in baseline 10-year annual hazard P_0.",
    ),
    "q0_sat_logit_anchor": ParameterSpec(
        value=0.00,
        tier="heuristic_prior",
        source_label="High-satisfaction log-odds anchor Q_0",
        note="Neutral log-odds intercept for 10-year high-satisfaction (>=7.5/10) projection at 5.5/10 pillars.",
    ),
    "q0_pillar_weights": ParameterSpec(
        value=(0.38, 0.24, 0.22, 0.14),
        tier="heuristic_prior",
        source_label="Orthogonal Q_0 log-odds prior",
        note="Log-odds slopes per point above 5.5 across orthogonal pillars (R_core, E_core, F_val, C_ij) without A_dyn overlap.",
    ),
    "q0_logit_age_adj": ParameterSpec(
        value=-0.15,
        tier="heuristic_prior",
        source_label="Q_0 demographic log-odds prior",
        note="Log-odds adjustment to Q_0 when partner is >2 years older than evaluator.",
    ),
    "q0_logit_timeline_adj": ParameterSpec(
        value=-1.15,
        tier="heuristic_prior",
        source_label="Q_0 timeline log-odds prior",
        note="Log-odds adjustment to Q_0 when marriage/children timelines are unaligned.",
    ),
    "q0_logit_unemp_adj": ParameterSpec(
        value=-0.55,
        tier="heuristic_prior",
        source_label="Q_0 employment log-odds prior",
        note="Log-odds adjustment to Q_0 when male partner lacks steady full-time work (retained in Scenario C).",
    ),
    "q0_logit_fam_shortfall_slope": ParameterSpec(
        value=-1.20,
        tier="heuristic_prior",
        source_label="Q_0 family-floor log-odds prior",
        note="Log-odds slope on local single-earner family floor shortfall in Scenario A.",
    ),
    "q0_logit_guard_missing_slope": ParameterSpec(
        value=-0.35,
        tier="heuristic_prior",
        source_label="Q_0 guardrail log-odds prior",
        note="Log-odds penalty per missing egalitarian/domestic guardrail in Scenario B.",
    ),
    "q0_logit_trad_mom_adj": ParameterSpec(
        value=-0.20,
        tier="heuristic_prior",
        source_label="Q_0 role-expectation log-odds prior",
        note="Log-odds penalty in Scenario B when partner prefers a traditional homemaker role.",
    ),
    "q0_logit_scen_c_lift": ParameterSpec(
        value=0.55,
        tier="heuristic_prior",
        source_label="Q_0 Scenario C protective prior",
        note="Log-odds lift in Scenario C when family floor or guardrails are active (does not erase unemployment penalty).",
    ),
    "looks_gap_gamma": ParameterSpec(
        value=2.50,
        tier="heuristic_prior",
        source_label="Cold-market selection friction prior",
        note="Symmetric cold-market visual-gap friction penalty per point of |L_p - L_u| in match alignment.",
    ),
    "legacy_half_life_months": ParameterSpec(
        value=2.20,
        tier="heuristic_prior",
        source_label="v1 linear-legacy mode",
        note="Legacy half-life constant preserved only when --scoring linear-legacy is explicitly requested.",
    ),
    "legacy_static_floor": ParameterSpec(
        value=0.25,
        tier="heuristic_prior",
        source_label="v1 linear-legacy mode",
        note="Legacy static floor preserved only when --scoring linear-legacy is explicitly requested.",
    ),
}


def P(key: str) -> Any:
    """Lookup registered parameter value from PARAMETERS."""
    return PARAMETERS[key].value


def summarize_provenance() -> dict:
    """Return parameter counts by provenance tier and a compact 3-line summary."""
    counts = {tier: 0 for tier in PROVENANCE_TIERS}
    for spec in PARAMETERS.values():
        if spec.tier not in counts:
            raise ValueError(f"Unknown provenance tier: {spec.tier}")
        counts[spec.tier] += 1
    total = sum(counts.values())
    lines = [
        f"  Parameter Provenance ({total} registered constants):",
        (
            f"    Published Estimates: {counts['published_estimate']}  |  "
            f"Translated Proxies: {counts['translated_proxy']}  |  "
            f"Heuristic Priors: {counts['heuristic_prior']}"
        ),
        "    Run '--show-provenance' for full per-parameter tier & source audit.",
    ]
    return {
        "total": total,
        "counts": counts,
        "summary_lines": lines,
    }


# ---------------------------------------------------------------------------
# 2. CONSOLE ENCODING & ANSI COLOR SETUP (WINDOWS DOUBLE-CLICK SAFE)
# ---------------------------------------------------------------------------
def configure_console_encoding():
    """Safely configure stdout/stderr so Windows double-click never crashes."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def enable_windows_ansi():
    """Attempt to enable ANSI escape sequences on Windows 10/11 consoles."""
    if os.name != "nt":
        return True
    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_ulong()
        if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            return False
        enable_vt = 0x0004
        return bool(kernel32.SetConsoleMode(handle, mode.value | enable_vt))
    except Exception:
        return False


class TerminalUI:
    """Minimal ANSI color wrapper that degrades gracefully to plain ASCII."""

    def __init__(self, use_color=True):
        self.enabled = use_color and sys.stdout.isatty() and enable_windows_ansi()

    def _wrap(self, code, text):
        if not self.enabled:
            return str(text)
        return f"\033[{code}m{text}\033[0m"

    def bold(self, text):
        return self._wrap("1", text)

    def dim(self, text):
        return self._wrap("2", text)

    def cyan(self, text):
        return self._wrap("36", text)

    def green(self, text):
        return self._wrap("32", text)

    def yellow(self, text):
        return self._wrap("33", text)

    def red(self, text):
        return self._wrap("31", text)

    def magenta(self, text):
        return self._wrap("35", text)


# ---------------------------------------------------------------------------
# 3. ZERO-FRICTION INPUT HELPERS (ENTER ALWAYS SKIPS CLEANLY)
# ---------------------------------------------------------------------------
ALL_INPUT_KEYS = (
    # Context & demographics
    "evaluator_sex",
    "mating_context",
    "user_age",
    "partner_age",
    "user_looks",
    "partner_looks",
    "user_status",
    "partner_status",
    "user_ideology",
    "partner_ideology",
    "user_edu",
    "partner_edu",
    "partner_quant_track",
    # Timeline & meeting channel
    "meet_channel",
    "months_pre_dating",
    "months_together",
    "living_together",
    # Income, employment & horizon
    "user_full_time",
    "partner_full_time",
    "user_income",
    "partner_income",
    "partner_student",
    "local_single_floor",
    "local_family_floor",
    "partner_wants_family",
    "timeline_aligned",
    "horizon_mode",
    # Core floors, norms & status-shift moderators
    "floor_kindness",
    "floor_reliability",
    "floor_stability",
    "floor_values",
    "traditionalism",
    "pre_commit_reversal",
    "crossover_persistence",
    "expects_male_higher",
    "comfortable_provider",
    "domestic_split",
    "crossover_likelihood",
    "wants_traditional_mom",
    "explicit_egalitarian",
    # Cross-cultural & family context
    "cross_cultural",
    "esl_friction",
    "parental_barrier",
    "family_permanence_norm",
    # Post-pairing responsiveness, chemistry & actuals
    "rel_commitment",
    "rel_appreciation",
    "rel_conflict",
    "chem_physical",
    "chem_sexual",
    "actual_attraction",
    "actual_satisfaction",
    # Optional post-pairing qualitative sustainability check-in
    "maint_domestic_equity",
    "maint_differentiation",
    "maint_preshift_comm",
)


def clamp(x: float, lo: float, hi: float) -> float:
    """Clamp numeric value into [lo, hi]."""
    return max(lo, min(hi, x))


def parse_number(raw):
    """Extract a float from freeform input like '$50,000', '50k', or '7.5'."""
    cleaned = raw.strip().lower().replace("$", "").replace(",", "").replace("%", "")
    if not cleaned:
        return None
    multiplier = 1.0
    if cleaned.endswith("k"):
        multiplier = 1000.0
        cleaned = cleaned[:-1].strip()
    elif cleaned.endswith("m"):
        multiplier = 1000000.0
        cleaned = cleaned[:-1].strip()
    try:
        return float(cleaned) * multiplier
    except ValueError:
        return None


def ask_float(prompt, min_val=None, max_val=None, hint=None):
    """Prompt for a number; pressing Enter skips cleanly with None."""
    if hint:
        print(f"    ({hint})")
    while True:
        raw = input(f"  > {prompt} [Enter to skip]: ").strip()
        if raw == "":
            return None
        val = parse_number(raw)
        if val is None:
            print("    Please enter a number (or press Enter to skip).")
            continue
        if min_val is not None and val < min_val:
            print(f"    Please enter a value >= {min_val} (or press Enter to skip).")
            continue
        if max_val is not None and val > max_val:
            print(f"    Please enter a value <= {max_val} (or press Enter to skip).")
            continue
        return val


def ask_yes_no(prompt, hint=None):
    """Prompt for Yes/No; pressing Enter skips cleanly with None."""
    if hint:
        print(f"    ({hint})")
    while True:
        raw = input(f"  > {prompt} (y/n) [Enter to skip]: ").strip().lower()
        if raw == "":
            return None
        if raw in ("y", "yes", "1", "true"):
            return True
        if raw in ("n", "no", "0", "false"):
            return False
        print("    Please enter y or n (or press Enter to skip).")


def ask_choice(prompt, options, hint=None):
    """
    Prompt for one numbered choice from `options` (list of (key, label)).
    Pressing Enter skips cleanly with None.
    """
    if hint:
        print(f"    ({hint})")
    for idx, (_, label) in enumerate(options, start=1):
        print(f"      [{idx}] {label}")
    while True:
        raw = input(f"  > {prompt} (1-{len(options)}) [Enter to skip]: ").strip()
        if raw == "":
            return None
        if raw.isdigit():
            choice_idx = int(raw) - 1
            if 0 <= choice_idx < len(options):
                return options[choice_idx][0]
        print(f"    Please enter a number from 1 to {len(options)} (or press Enter to skip).")


def print_section(ui, number, title, subtitle):
    """Print a clean ASCII section divider."""
    line = "-" * 74
    print(f"\n{ui.cyan(line)}")
    print(ui.bold(f"  SECTION {number}: {title}"))
    print(ui.dim(f"  {subtitle}"))
    print(ui.cyan(line))


# ---------------------------------------------------------------------------
# 4. INTERACTIVE QUESTIONNAIRE (ALL DOMAINS; EVERY QUESTION SKIPPABLE)
# ---------------------------------------------------------------------------
def collect_answers(ui):
    """Walk the user through all model inputs; every question is skippable."""
    data = {k: None for k in ALL_INPUT_KEYS}

    print("\n" + "=" * 74)
    print(ui.bold("  EVIDENCE-INFORMED ATTRACTION & RELATIONSHIP FRICTION MODEL (CLI v2)"))
    print("=" * 74)
    print("  Press Enter on ANY question to skip it without errors.")
    print("  Skipped items are tracked in Data Completeness % and safely defaulted.\n")

    # --- SECTION 1: CONTEXT, DEMOGRAPHICS & CORE TRAITS ---
    print_section(
        ui,
        1,
        "CONTEXT, DEMOGRAPHICS & TRAIT PROFILE (A, S, W, I)",
        "Captures evaluator sex, mating context, looks, status/earning capacity, and education.",
    )
    data["evaluator_sex"] = ask_choice(
        "Your sex (evaluator perspective g)",
        [("F", "Female (evaluating a male partner)"), ("M", "Male (evaluating a female partner)")],
        hint="Default if skipped: M (flagged in Data Completeness %)",
    )
    data["mating_context"] = ask_choice(
        "Relationship / mating context (c)",
        [("LT", "Long-term commitment / marriage track (LT)"), ("ST", "Short-term / casual dating (ST)")],
        hint="Default if skipped: LT (status floor/kink Psi_status = 0 in ST)",
    )
    data["user_age"] = ask_float("Your age (years)", 18, 99)
    data["partner_age"] = ask_float("Partner's age (years)", 18, 99)
    data["user_looks"] = ask_float(
        "Your visual attractiveness (1-10; 5.5 = average, mapped to z-score)", 1, 10
    )
    data["partner_looks"] = ask_float(
        "Partner's visual attractiveness (1-10; 5.5 = average, mapped to z-score)", 1, 10
    )
    data["user_status"] = ask_float(
        "Your overall socioeconomic status / earning capacity (1-10; 5.5 = median)",
        1,
        10,
        hint="Optional direct rating; if skipped, derived from income vs. local floor",
    )
    data["partner_status"] = ask_float(
        "Partner's overall socioeconomic status / earning capacity (1-10; 5.5 = median)",
        1,
        10,
        hint="Optional direct rating; if skipped, derived from income vs. local floor",
    )
    data["user_ideology"] = ask_float(
        "Your ideology / lifestyle orientation on a 1-10 spectrum (optional)",
        1,
        10,
        hint="Leave blank to use the Shared Core Values (1-10) alignment item instead",
    )
    data["partner_ideology"] = ask_float(
        "Partner's ideology / lifestyle orientation on the same 1-10 spectrum (optional)",
        1,
        10,
        hint="Only distance |I_i - I_j| matters (assortative similarity)",
    )
    edu_opts = [
        ("hs", "High school / Trade"),
        ("assoc", "Some college / Associate"),
        ("bach", "Bachelor's degree"),
        ("grad", "Master's / Professional / PhD"),
    ]
    data["user_edu"] = ask_choice("Your highest education level", edu_opts)
    data["partner_edu"] = ask_choice("Partner's highest education level", edu_opts)
    data["partner_quant_track"] = ask_yes_no(
        "Is your partner in a high-earning quantitative/professional track (e.g. Math, CS, Finance, Medicine, Law)?"
    )

    # --- SECTION 2: MEETING CHANNEL & EXPOSURE TIMELINE ---
    print_section(
        ui,
        2,
        "MEETING CHANNEL & EXPOSURE TIMELINE",
        "Controls stage weights (t = 0 vs. t > 0), early halo (t < 1 mo), and decay blending.",
    )
    channel_opts = [
        ("app", "Dating app / Online cold profile screen (t = 0)"),
        ("social", "Recurring real-life setting (friends, work, school, hobby)"),
        ("hybrid", "Introduction / Blind date / Short social overlap"),
    ]
    data["meet_channel"] = ask_choice("How did the two of you meet?", channel_opts)
    data["months_pre_dating"] = ask_float(
        "Months you knew each other BEFORE dating (0 if dating app)", 0, 240
    )
    data["months_together"] = ask_float(
        "Months you have been dating / together so far", 0, 600
    )
    data["living_together"] = ask_yes_no("Do you currently live together?")

    # --- SECTION 3: ECONOMIC VIABILITY FLOOR, HORIZON & TIMELINE FIT ---
    print_section(
        ui,
        3,
        "INCOME, EMPLOYMENT FLOOR & FAMILY TIMELINE",
        "Evaluates steady full-time work (>=1,500 hrs/yr), local floors, and horizon mode.",
    )
    data["user_full_time"] = ask_yes_no(
        "Are YOU steadily employed full-time (>=1,500 hrs/yr, W-2 or stable business)?"
    )
    data["partner_full_time"] = ask_yes_no(
        "Is your PARTNER steadily employed full-time (>=1,500 hrs/yr)?"
    )
    data["user_income"] = ask_float(
        "Your annual gross income in USD (e.g. 50000 or 50k)", 0, 10000000
    )
    data["partner_income"] = ask_float(
        "Partner's current annual gross income in USD (0 if student/unemployed)",
        0,
        10000000,
    )
    data["partner_student"] = ask_yes_no(
        "Is your partner currently a student or in career transition?"
    )
    data["local_single_floor"] = ask_float(
        "Local 1-adult living-wage floor in USD (leave blank for US avg $50,000)",
        10000,
        500000,
        hint="Example: Cook County / Schaumburg IL is ~$52,900 for 1 adult",
    )
    data["local_family_floor"] = ask_float(
        "Local 1-earner family floor with 1-2 kids in USD (leave blank for $85,000)",
        20000,
        1000000,
        hint="Example: Cook County / Schaumburg IL is ~$83,000-$88,700",
    )
    data["partner_wants_family"] = ask_yes_no(
        "Does your partner want marriage and children?"
    )
    data["timeline_aligned"] = ask_yes_no(
        "Do YOU also want marriage and children on your partner's timeline?"
    )
    data["horizon_mode"] = ask_choice(
        "Life-stage hazard horizon mode",
        [
            ("early_adult", "Early / prime adulthood (default; no gray-divorce OR)"),
            ("midlife_gray_divorce", "Midlife / gray-divorce cohort (50+; applies +177% OR where relevant)"),
        ],
        hint="Default if skipped: early_adult",
    )

    # --- SECTION 4: CORE TRAIT FLOORS, TRADITIONALISM & STATUS-SHIFT MODERATORS ---
    print_section(
        ui,
        4,
        "WARMTH/VALUES FLOORS, TRADITIONALISM & STATUS-SHIFT MODERATORS",
        "Feeds W_j, I_j, continuous Psi_status (tau, R0, persistence), and domestic guardrails.",
    )
    data["floor_kindness"] = ask_float(
        "Partner Warmth - Kindness / Care (1-10)", 1, 10
    )
    data["floor_reliability"] = ask_float(
        "Partner Warmth - Reliability / Follow-through (1-10)", 1, 10
    )
    data["floor_stability"] = ask_float(
        "Partner Warmth - Emotional Stability (1-10)", 1, 10
    )
    data["floor_values"] = ask_float(
        "Shared Core Values & Lifestyle Alignment (1-10)", 1, 10
    )
    data["traditionalism"] = ask_float(
        "Gender-role traditionalism tau (0.0 = fully egalitarian, 1.0 = strongly traditional)",
        0.0,
        1.0,
        hint="Default if skipped: 0.50 (flagged in Data Completeness %)",
    )
    data["pre_commit_reversal"] = ask_yes_no(
        "Did higher female earnings ALREADY exist before commitment (R0 = 1)?",
        hint="Pre-commitment selection sharply reduces status-reversal friction",
    )
    data["crossover_persistence"] = ask_choice(
        "If female earnings exceed male earnings, is the crossover persistent or transient?",
        [
            ("persistent", "Persistent / structural (<= 2 earnings crossings)"),
            ("transient", "Transient / volatile (3+ crossings back and forth)"),
        ],
        hint="Transient crossovers dampen the Psi_status kink term (not the employment floor)",
    )
    data["expects_male_higher"] = ask_yes_no(
        "Does the female partner expect the male partner to earn more?"
    )
    data["comfortable_provider"] = ask_yes_no(
        "Is the male partner emotionally comfortable with that income expectation (no hidden stress)?"
    )
    chore_opts = [
        ("low", "Minimal / mostly partner handles household tasks (<30% male share)"),
        ("partial", "Partial help (e.g. dishes, trash, occasional errands ~30-44%)"),
        ("equal", "True 50/50 domestic & mental-load equity"),
        ("majority", "Male partner handles the majority (>55%) of domestic tasks"),
    ]
    data["domestic_split"] = ask_choice(
        "How is domestic / household labor currently split?", chore_opts
    )
    crossover_opts = [
        ("low", "Low (<25% chance female partner out-earns male partner)"),
        ("medium", "Moderate (25%-60% chance)"),
        ("high", "High (>60% chance female earnings cross >50% of household income)"),
    ]
    data["crossover_likelihood"] = ask_choice(
        "How likely is the female partner to out-earn the male partner in the next 3-7 years?",
        crossover_opts,
    )
    data["wants_traditional_mom"] = ask_yes_no(
        "Does the female partner prefer a traditional homemaker role once kids arrive?"
    )
    data["explicit_egalitarian"] = ask_yes_no(
        "Have you explicitly aligned on egalitarian roles if earnings ever invert?"
    )

    # --- SECTION 5: CROSS-CULTURAL & PARENTAL CONTEXT ---
    print_section(
        ui,
        5,
        "CROSS-CULTURAL & FAMILY CONTEXT",
        "Accounts for cultural script distance, language friction, and parental norms.",
    )
    data["cross_cultural"] = ask_yes_no(
        "Are you from very different countries / cultural upbringings?"
    )
    data["esl_friction"] = ask_yes_no(
        "Are there occasional second-language / texting tone misunderstandings?"
    )
    data["parental_barrier"] = ask_yes_no(
        "Is there a language or distance barrier with your partner's parents?"
    )
    data["family_permanence_norm"] = ask_yes_no(
        "Does your partner's culture place strong emphasis on lifelong marital permanence?"
    )

    # --- SECTION 6: POST-PAIRING QUALITY, CHEMISTRY & DIAGNOSTIC BENCHMARK ---
    print_section(
        ui,
        6,
        "POST-PAIRING RESPONSIVENESS, CHEMISTRY & OPTIONAL BENCHMARK",
        "Measures responsiveness (R_core), physical/erotic chemistry (E_core), and optional residuals.",
    )
    data["rel_commitment"] = ask_float(
        "Perceived mutual commitment (1-10)", 1, 10
    )
    data["rel_appreciation"] = ask_float(
        "Mutual appreciation & gratitude (1-10)", 1, 10
    )
    data["rel_conflict"] = ask_float(
        "Constructive conflict handling & repair (1-10)", 1, 10
    )
    data["chem_physical"] = ask_float(
        "Physical pull, affectionate warmth, banter & sensual tension (1-10)",
        1,
        10,
        hint="Non-sexual physical chemistry (E_phys); press Enter to skip",
    )
    data["chem_sexual"] = ask_float(
        "Active sexual frequency & satisfaction (1-10)",
        1,
        10,
        hint="Optional (E_sex); leave blank if physical intimacy has not started yet",
    )
    data["actual_attraction"] = ask_float(
        "[Optional Benchmark] Your ACTUAL overall attraction / pull right now (1-10)",
        1,
        10,
        hint="Used ONLY for diagnostic residual check (Actual - Predicted); press Enter to skip",
    )
    data["actual_satisfaction"] = ask_float(
        "[Optional Benchmark] Your ACTUAL overall relationship satisfaction right now (1-10)",
        1,
        10,
        hint="Used ONLY for diagnostic residual check (Actual - Predicted); press Enter to skip",
    )

    # --- SECTION 7: OPTIONAL QUALITATIVE SUSTAINABILITY CHECK-IN ---
    print_section(
        ui,
        7,
        "OPTIONAL POST-PAIRING SUSTAINABILITY CHECK-IN (QUALITATIVE)",
        "Lived-experience maintenance indicators; ZERO effect on initial t = 0 screening.",
    )
    data["maint_domestic_equity"] = ask_float(
        "Domestic & caregiving load equity (1-10; addresses second-shift / leisure gap)",
        1,
        10,
        hint="Post-pairing qualitative check-in; press Enter to skip",
    )
    data["maint_differentiation"] = ask_float(
        "Role differentiation & novelty vs. over-familiarity (1-10; Sims & Meana erotic paradox)",
        1,
        10,
        hint="Post-pairing qualitative check-in; press Enter to skip",
    )
    data["maint_preshift_comm"] = ask_yes_no(
        "Have you had explicit pre-shift communication if income trajectories are diverging?",
        hint="Post-pairing qualitative check-in; press Enter to skip",
    )

    return data


# ---------------------------------------------------------------------------
# 5. CORE MATHEMATICAL ENGINE (MULTI-STAGE EUCLIDEAN + OPTIONAL LEGACY MODE)
# ---------------------------------------------------------------------------
SIGMA_REF = P("sigma_ref")
HALF_LIFE_MONTHS = P("legacy_half_life_months")
STATIC_WEIGHT_FLOOR = P("legacy_static_floor")
LOOKS_GAP_GAMMA = P("looks_gap_gamma")


def to_zscore(x_1_to_10: float) -> float:
    """
    Map an intuitive 1-10 rating onto an approximate standardized z-score in [-3, +3]:
        z = clamp((x - 5.5) / 1.5, -3.0, +3.0)
    Note: User ratings are subjective approximations of population z-scores
    (1.0 -> -3.0, 4.0 -> -1.0, 5.5 -> 0.0, 7.0 -> +1.0, 10.0 -> +3.0).
    """
    return clamp(
        (float(x_1_to_10) - P("zscore_midpoint")) / P("zscore_scale"),
        -P("zscore_clip"),
        P("zscore_clip"),
    )


def income_to_zscore(income_usd: float, local_single_floor: float) -> float:
    """
    Translate gross annual income relative to local 1-adult living-wage floor
    into an approximate status z-score in [-2.5, +3.0] when direct 1-10 status
    ratings are skipped.
    """
    if income_usd <= 0.0 or local_single_floor <= 0.0:
        return -2.0
    ratio = income_usd / local_single_floor
    return clamp(math.log2(ratio) * P("income_zscore_log2_slope"), -2.5, P("zscore_clip"))


def weighted_mean(terms: list[tuple[Optional[float], float]]) -> Optional[float]:
    """Smoothly re-weights skipped (None) inputs without dragging scores down."""
    valid = [(val, w) for val, w in terms if val is not None]
    if not valid:
        return None
    total_w = sum(w for _, w in valid)
    if total_w <= 0.0:
        return None
    return sum(val * w for val, w in valid) / total_w


def get_raw_weight_row(g: str, c: str, t_months: float) -> tuple[float, float, float, float]:
    """Return raw (w_A, w_S, w_W, w_I) tuple from PARAMETERS for sex g, context c, and stage."""
    sex = "F" if str(g).upper() == "F" else "M"
    ctx = "ST" if str(c).upper() == "ST" else "LT"
    if ctx == "ST":
        return P(f"weights_st_{sex}")
    if t_months <= 0.0:
        return P(f"weights_lt0_{sex}")
    return P(f"weights_ltpos_{sex}")


def get_normalized_weights(g: str, c: str, t_months: float) -> tuple[float, float, float, float]:
    """
    Return context- and stage-specific trait weights (w_A, w_S, w_W, w_I),
    ALWAYS normalized so w_A + w_S + w_W + w_I == 1.0 (correcting the ST Men
    raw row sum 0.62 + 0.04 + 0.16 + 0.10 = 0.92).
    """
    raw = get_raw_weight_row(g, c, t_months)
    total = sum(raw)
    if total <= 0.0:
        return (0.25, 0.25, 0.25, 0.25)
    return (raw[0] / total, raw[1] / total, raw[2] / total, raw[3] / total)


def compute_ideals(
    g: str,
    c: str,
    a_i: float,
    s_i: float,
    i_i: float,
) -> tuple[float, float, float, float]:
    """Compute context- and sex-specific ideal vector (P_A, P_S, P_W, P_I)."""
    sex = "F" if str(g).upper() == "F" else "M"
    ctx = "ST" if str(c).upper() == "ST" else "LT"
    p_a = P("ideal_pa_intercept") + P("ideal_pa_slope") * a_i
    p_w = P("ideal_pw")
    p_i = i_i
    if sex == "F" and ctx == "LT":
        p_s = P("ideal_ps_f_lt_intercept") + P("ideal_ps_f_lt_slope") * s_i
    else:
        p_s = P("ideal_ps_other_intercept") + P("ideal_ps_other_slope") * s_i
    return (p_a, p_s, p_w, p_i)


def compute_psi_status(
    g: str,
    c: str,
    s_i: float,
    s_j: float,
    e_j: int,
    tau: float = 0.5,
    r0: int = 0,
    crossover_persistence: str = "persistent",
) -> dict:
    """
    Continuous two-sided status floor & parity kink Psi_status (LT only; 0 in ST).
    Replaces discontinuous 0.40/0.50 step cliffs.
    delta_S = S_j - S_i (partner status z-score minus evaluator status z-score).
    """
    sex = "F" if str(g).upper() == "F" else "M"
    ctx = "ST" if str(c).upper() == "ST" else "LT"
    tau_c = clamp(float(tau), 0.0, 1.0)
    r0_int = 1 if int(r0) else 0
    delta_s = s_j - s_i

    if ctx == "ST":
        return {
            "delta_s": delta_s,
            "floor_term": 0.0,
            "kink_raw": 0.0,
            "kink_term": 0.0,
            "total": 0.0,
            "moderator": 0.0,
            "transient_dampened": False,
        }

    if sex == "F":
        floor_active = 1.0 if (int(e_j) == 0 or s_j < P("psi_f_floor_s_cutoff")) else 0.0
        floor_term = P("psi_f_floor_mult") * (0.5 + 0.5 * tau_c) * floor_active
        m_val = P("psi_f_m_r0") if r0_int == 1 else (P("psi_f_m_base") + P("psi_f_m_tau") * tau_c)
        kink_raw = P("psi_f_kink_slope") * m_val * max(0.0, P("psi_f_kink_threshold") - delta_s)
    else:
        floor_term = 0.0
        m_val = P("psi_m_m_r0") if r0_int == 1 else (P("psi_m_m_base") + P("psi_m_m_tau") * tau_c)
        kink_raw = P("psi_m_kink_slope") * m_val * max(0.0, delta_s - P("psi_m_kink_threshold"))

    is_transient = str(crossover_persistence).lower() == "transient"
    if is_transient and kink_raw > 0.0:
        kink_term = kink_raw * P("psi_transient_kink_dampen")
        transient_dampened = True
    else:
        kink_term = kink_raw
        transient_dampened = is_transient

    return {
        "delta_s": delta_s,
        "floor_term": floor_term,
        "kink_raw": kink_raw,
        "kink_term": kink_term,
        "total": floor_term + kink_term,
        "moderator": m_val,
        "transient_dampened": transient_dampened,
    }


def compute_gamma(t_months: float, decay_mode: str = "step") -> float:
    """
    Live dyadic chemistry blending weight gamma(t) in [0, 1].
      - step (paper default): gamma(0) = 0; for t > 0, gamma(t) = 0.72 - 0.30*exp(-0.22*t).
      - smooth: w_s(t) = 0.28 + 0.72 * 0.5**(t / 2.19), gamma(t) = 1 - w_s(t).
    """
    t = max(0.0, float(t_months))
    if decay_mode == "smooth":
        w_s = P("smooth_static_floor") + (1.0 - P("smooth_static_floor")) * (
            0.5 ** (t / P("consensus_half_life_months"))
        )
        return clamp(1.0 - w_s, 0.0, 1.0)
    if t <= 0.0:
        return 0.0
    return clamp(
        P("gamma_step_asymptote") - P("gamma_step_amp") * math.exp(-P("gamma_step_rate") * t),
        0.0,
        1.0,
    )


def compute_lambda_variance_share(t_months: float) -> float:
    """
    Informational diagnostic: market-consensus variance share lambda(t)
    (variance share, NOT attraction blend weight):
        lambda(t) = 0.046 + (0.300 - 0.046) * exp(-0.317 * t)
    """
    t = max(0.0, float(t_months))
    a_inf = P("consensus_var_asymptote")
    a_0 = P("consensus_var_t0")
    return a_inf + (a_0 - a_inf) * math.exp(-P("consensus_var_decay_k") * t)


def compute_e_core(
    e_phys: Optional[float],
    e_sex: Optional[float],
) -> tuple[Optional[float], str, bool]:
    """
    Compute E_core preserving E_phys / E_sex separation:
      - both observed: 0.45*E_phys + 0.55*E_sex
      - E_sex skipped, E_phys observed: E_phys (flags pre_intimacy_proxy +/- 1.0 pt)
      - only E_sex observed: E_sex
      - both skipped: None (downstream weights smoothly re-normalized)
    """
    intimacy_pending = e_sex is None
    if e_phys is not None and e_sex is not None:
        e_core = P("e_core_phys_weight") * e_phys + P("e_core_sex_weight") * e_sex
        status = "observed"
    elif e_phys is not None:
        e_core = float(e_phys)
        status = "pre_intimacy_proxy"
    elif e_sex is not None:
        e_core = float(e_sex)
        status = "sex_only"
    else:
        e_core = None
        status = "skipped"
    return (e_core, status, intimacy_pending)


@dataclass
class EuclideanCoreOutputs:
    g: str
    c: str
    decay_mode: str
    weights: tuple[float, float, float, float]
    raw_weight_sum: float
    ideals: tuple[float, float, float, float]
    d_e: float
    v_euclid: float
    h_halo: float
    psi_floor: float
    psi_kink_raw: float
    psi_kink: float
    psi_status: float
    psi_transient_dampened: bool
    delta_s: float
    c_ij: float
    d_ij: Optional[float]
    d_score: float
    gamma: float
    w_static: float
    lambda_var_share: float
    a_ij: float
    e_core: Optional[float]
    e_core_status: str
    intimacy_pending: bool
    s_base: float


def compute_euclidean_core(
    g: str,
    c: str,
    t_months: float,
    a_i: float,
    s_i: float,
    w_i: float,
    i_i: float,
    a_j: float,
    s_j: float,
    w_j: float,
    i_j: float,
    e_j: int = 1,
    tau: float = 0.5,
    r0: int = 0,
    crossover_persistence: str = "persistent",
    r_core_answered: Optional[float] = None,
    f_val_answered: Optional[float] = None,
    f_other_eff: float = 5.5,
    f_val_eff: float = 5.5,
    r_core_eff: float = 5.5,
    e_phys: Optional[float] = None,
    e_sex: Optional[float] = None,
    decay_mode: str = "step",
) -> EuclideanCoreOutputs:
    """
    Execute the Multi-Stage Hypergamous Attraction Model core equations.
    """
    sex = "F" if str(g).upper() == "F" else "M"
    ctx = "ST" if str(c).upper() == "ST" else "LT"
    t = max(0.0, float(t_months))

    # 1. Normalized context/stage weights and ideals
    raw_w = get_raw_weight_row(sex, ctx, t)
    w_a, w_s, w_w, w_i_wt = get_normalized_weights(sex, ctx, t)
    p_a, p_s, p_w, p_i = compute_ideals(sex, ctx, a_i, s_i, i_i)

    # 2. Asymmetric weighted Euclidean deficit & early standout halo
    def_a = max(0.0, p_a - a_j)
    def_s = max(0.0, p_s - s_j)
    def_w = max(0.0, p_w - w_j)
    def_i = p_i - i_j  # Symmetric assortative term
    d_e = math.sqrt(
        w_a * (def_a ** 2)
        + w_s * (def_s ** 2)
        + w_w * (def_w ** 2)
        + w_i_wt * (def_i ** 2)
    )
    v_euclid = max(0.0, 10.0 - P("euclidean_scale") * d_e)

    if t < P("early_halo_cutoff_months"):
        h_halo = P("early_halo_scale") * max(
            0.0, max(a_j, s_j, w_j, i_j) - P("early_halo_threshold")
        )
    else:
        h_halo = 0.0

    # 3. Continuous two-sided status floor & parity kink Psi_status
    psi = compute_psi_status(
        g=sex,
        c=ctx,
        s_i=s_i,
        s_j=s_j,
        e_j=e_j,
        tau=tau,
        r0=r0,
        crossover_persistence=crossover_persistence,
    )
    c_ij = clamp(v_euclid + h_halo - psi["total"], 0.0, 10.0)

    # 4. Erotic & physical chemistry composite (pre-intimacy safe)
    e_core, e_core_status, intimacy_pending = compute_e_core(e_phys, e_sex)

    # 5. Live dyadic chemistry composite D_ij & D_score
    z_e = to_zscore(e_core) if e_core is not None else None
    z_r = to_zscore(r_core_answered) if r_core_answered is not None else None
    z_v = to_zscore(f_val_answered) if f_val_answered is not None else None
    d_ij = weighted_mean(
        [
            (z_e, P("d_ij_ecore_weight")),
            (z_r, P("d_ij_rcore_weight")),
            (z_v, P("d_ij_fval_weight")),
        ]
    )
    d_ij_eff = 0.0 if d_ij is None else d_ij
    d_score = clamp(
        P("d_score_intercept") + P("d_score_slope") * d_ij_eff,
        0.0,
        10.0,
    )

    # 6. Time-decay blending & informational consensus variance share
    gamma = compute_gamma(t, decay_mode=decay_mode)
    w_static = 1.0 - gamma
    lambda_var = compute_lambda_variance_share(t)
    a_ij = clamp((1.0 - gamma) * c_ij + gamma * d_score, 0.0, 10.0)

    # 7. Orthogonal base satisfaction (zero R_core double-counting)
    sw_r, sw_e, sw_fo, sw_fv, sw_c = P("s_base_weights")
    s_base = weighted_mean(
        [
            (r_core_eff, sw_r),
            (e_core, sw_e),
            (f_other_eff, sw_fo),
            (f_val_eff, sw_fv),
            (c_ij, sw_c),
        ]
    )
    if s_base is None:
        s_base = c_ij

    return EuclideanCoreOutputs(
        g=sex,
        c=ctx,
        decay_mode=decay_mode,
        weights=(w_a, w_s, w_w, w_i_wt),
        raw_weight_sum=sum(raw_w),
        ideals=(p_a, p_s, p_w, p_i),
        d_e=d_e,
        v_euclid=v_euclid,
        h_halo=h_halo,
        psi_floor=psi["floor_term"],
        psi_kink_raw=psi["kink_raw"],
        psi_kink=psi["kink_term"],
        psi_status=psi["total"],
        psi_transient_dampened=psi["transient_dampened"],
        delta_s=psi["delta_s"],
        c_ij=c_ij,
        d_ij=d_ij,
        d_score=d_score,
        gamma=gamma,
        w_static=w_static,
        lambda_var_share=lambda_var,
        a_ij=a_ij,
        e_core=e_core,
        e_core_status=e_core_status,
        intimacy_pending=intimacy_pending,
        s_base=s_base,
    )


# --- Optional Legacy Linear Scoring Mode (--scoring linear-legacy) ---
def effective_static_weight_legacy(
    t_months: float,
    half_life: float = HALF_LIFE_MONTHS,
    w_min: float = STATIC_WEIGHT_FLOOR,
) -> float:
    """Legacy v1 half-life static weight w_s(t) with asymptotic floor 0.25."""
    return w_min + (1.0 - w_min) * (0.5 ** (max(0.0, t_months) / half_life))


@dataclass
class CoreOutputs:
    """Legacy v1 core output record (used when --scoring linear-legacy is selected)."""

    w_static: float
    a_static: float
    e_core: Optional[float]
    intimacy_pending: bool
    a_dyn: float
    s_base: float
    a_live: Optional[float] = None


def compute_core_scores(
    t_months: float,
    l_partner: float,
    l_user: float,
    r_core: Optional[float],
    f_other: Optional[float],
    f_val: Optional[float],
    e_phys: Optional[float] = None,
    e_sex: Optional[float] = None,
    half_life: float = HALF_LIFE_MONTHS,
    w_min: float = STATIC_WEIGHT_FLOOR,
) -> CoreOutputs:
    """Legacy v1 linear-blend core scorer (kept cleanly separated for --scoring linear-legacy)."""
    w_static = effective_static_weight_legacy(t_months, half_life=half_life, w_min=w_min)
    down_gap = max(0.0, l_user - l_partner)
    up_gap = max(0.0, l_partner - l_user)
    a_static = clamp(l_partner - 0.25 * down_gap + 0.10 * up_gap, 1.5, 9.5)

    e_core, _, intimacy_pending = compute_e_core(e_phys, e_sex)
    a_live = weighted_mean(
        [
            (e_core, P("d_ij_ecore_weight")),
            (r_core, P("d_ij_rcore_weight")),
            (f_val, P("d_ij_fval_weight")),
        ]
    )
    if a_live is None:
        a_dyn = clamp(a_static, 1.5, 9.8)
    else:
        a_dyn = clamp(w_static * a_static + (1.0 - w_static) * a_live, 1.5, 9.8)

    sw_r, sw_e, sw_fo, sw_fv, sw_c = P("s_base_weights")
    s_base = weighted_mean(
        [
            (r_core, sw_r),
            (e_core, sw_e),
            (f_other, sw_fo),
            (f_val, sw_fv),
            (a_static, sw_c),
        ]
    )
    if s_base is None:
        s_base = a_static

    return CoreOutputs(
        w_static=w_static,
        a_static=a_static,
        e_core=e_core,
        intimacy_pending=intimacy_pending,
        a_dyn=a_dyn,
        s_base=s_base,
        a_live=a_live,
    )


# ---------------------------------------------------------------------------
# 6. COMPOUNDED ANNUAL-HAZARD & LOG-ODDS 10-YEAR OUTLOOK HELPERS
# ---------------------------------------------------------------------------
def compounded_survival(annual_hazard: float, years: int = 10) -> float:
    """
    Convert an annual marital dissolution hazard h into compounded multi-year
    survival percentage: 100 * (1 - h)^years.
    Example (Killewald): (1 - 0.025)^10 = 77.63% vs. (1 - 0.033)^10 = 71.50% (~6.1 pp drop).
    """
    h = clamp(float(annual_hazard), 0.001, 0.50)
    return ((1.0 - h) ** years) * 100.0


def apply_odds_ratio_to_hazard(annual_hazard: float, odds_ratio: float) -> float:
    """Transform an annual hazard probability via an exact odds ratio."""
    h = clamp(float(annual_hazard), 0.0005, 0.95)
    odds = (h / (1.0 - h)) * float(odds_ratio)
    return clamp(odds / (1.0 + odds), 0.0005, 0.50)


def logistic_pct(log_odds: float) -> float:
    """Convert log-odds into a bounded probability percentage in (0, 100)."""
    z = clamp(float(log_odds), -12.0, 12.0)
    return 100.0 / (1.0 + math.exp(-z))


def to_wide_band(
    pct: float,
    width: int = 25,
    lo_cap: int = 5,
    hi_cap: int = 95,
) -> tuple[int, int]:
    """
    Convert a point percentage into an honest wide 25-pt heuristic band snapped
    to 5-pt increments (reflecting the <=18% baseline longitudinal R^2 ceiling).
    """
    half = width / 2.0
    lo = int(math.floor((pct - half) / 5.0)) * 5
    hi = lo + width
    if hi > hi_cap:
        hi = hi_cap
        lo = max(lo_cap, hi - width)
    if lo < lo_cap:
        lo = lo_cap
        hi = min(hi_cap, lo + width)
    return (lo, hi)


def format_band(band: tuple[int, int]) -> str:
    """Format a (lo, hi) percentage band in pure ASCII."""
    return f"{band[0]}%-{band[1]}%"


def classify_friction_tier(friction_score: float) -> str:
    """Map structural friction index onto honest qualitative tier."""
    if friction_score < 1.0:
        return "Low"
    if friction_score < 2.25:
        return "Moderate"
    if friction_score < 3.75:
        return "Elevated"
    return "High"


def evaluate_maintenance_checkin(
    maint_domestic_equity: Optional[float],
    maint_differentiation: Optional[float],
    maint_preshift_comm: Optional[bool],
    crossover: str,
    female_share: float,
) -> dict:
    """
    Evaluate the 3 optional post-pairing qualitative sustainability items.
    Completely decoupled from t = 0 screening (zero effect on C_ij).
    """
    items = []

    def _rate_1_10(val: Optional[float]) -> str:
        if val is None:
            return "Skipped"
        if val >= 7.5:
            return "Protective"
        if val >= 5.0:
            return "Watch Item"
        return "Active Drift Risk"

    dom_status = _rate_1_10(maint_domestic_equity)
    items.append(
        {
            "key": "maint_domestic_equity",
            "label": "Domestic & Caregiving Load Equity (2nd-shift / leisure gap)",
            "value": maint_domestic_equity,
            "status": dom_status,
        }
    )

    diff_status = _rate_1_10(maint_differentiation)
    items.append(
        {
            "key": "maint_differentiation",
            "label": "Role Differentiation & Novelty (Sims & Meana erotic paradox)",
            "value": maint_differentiation,
            "status": diff_status,
        }
    )

    if maint_preshift_comm is None:
        comm_status = "Skipped"
    elif maint_preshift_comm:
        comm_status = "Protective"
    else:
        diverging_risk = (crossover in ("medium", "high")) or (female_share >= 0.40)
        comm_status = "Active Drift Risk" if diverging_risk else "Watch Item"

    items.append(
        {
            "key": "maint_preshift_comm",
            "label": "Explicit Pre-Shift Communication on Diverging Income",
            "value": maint_preshift_comm,
            "status": comm_status,
        }
    )

    assessed = [it["status"] for it in items if it["status"] != "Skipped"]
    if not assessed:
        overall = "Not Assessed"
    elif "Active Drift Risk" in assessed:
        overall = "Active Drift Risk"
    elif "Watch Item" in assessed:
        overall = "Watch Item"
    else:
        overall = "Protective"

    return {
        "assessed_count": len(assessed),
        "total_items": len(items),
        "overall_status": overall,
        "items": items,
    }


def diagnose_residual(
    actual: float, predicted: float, sigma_ref: float = SIGMA_REF
) -> dict:
    """Evaluate single-relationship signed residual (Actual - Predicted) scaled by sigma_ref."""
    residual = actual - predicted
    z = residual / sigma_ref
    abs_z = abs(z)
    if abs_z <= 0.5:
        status = "Aligned (within normal rating noise)"
    elif abs_z <= 1.0:
        status = "Notable divergence (check unmodeled factors)"
    else:
        direction = "outperforming model" if residual > 0 else "underperforming model"
        status = f"Strong signal ({direction})"
    return {"residual": round(residual, 2), "z_score": round(z, 2), "status": status}


def evaluate_model(
    raw: dict,
    scoring: str = "euclidean",
    decay_mode: str = "step",
) -> dict:
    """
    Evaluate the complete attraction, chemistry, structural friction, satisfaction,
    diagnostic residual, compounded 10-year outlook, and qualitative maintenance model.
    """
    scoring_mode = "linear-legacy" if scoring == "linear-legacy" else "euclidean"
    decay = "smooth" if decay_mode == "smooth" else "step"

    # Data completeness across all registered questionnaire inputs
    all_keys = list(ALL_INPUT_KEYS)
    for extra_k in raw.keys():
        if extra_k not in all_keys:
            all_keys.append(extra_k)
    total_fields = len(all_keys)
    answered_fields = sum(1 for k in all_keys if raw.get(k) is not None)
    completeness = (answered_fields / total_fields) * 100.0 if total_fields else 0.0

    # Track defaulted moderators/context fields so skipped assumptions stay visible
    defaulted_moderators = []

    raw_g = raw.get("evaluator_sex")
    if raw_g is None:
        g = "M"
        defaulted_moderators.append("evaluator_sex=M")
    else:
        g = "F" if str(raw_g).upper() == "F" else "M"

    raw_c = raw.get("mating_context")
    if raw_c is None:
        c = "LT"
        defaulted_moderators.append("mating_context=LT")
    else:
        c = "ST" if str(raw_c).upper() == "ST" else "LT"

    raw_tau = raw.get("traditionalism")
    if raw_tau is None:
        tau = 0.5
        defaulted_moderators.append("tau=0.50")
    else:
        tau = clamp(float(raw_tau), 0.0, 1.0)

    raw_r0 = raw.get("pre_commit_reversal")
    if raw_r0 is None:
        r0 = 0
        defaulted_moderators.append("R0=0")
    else:
        r0 = 1 if bool(raw_r0) else 0

    raw_pers = raw.get("crossover_persistence")
    if raw_pers is None:
        crossover_persistence = "persistent"
        defaulted_moderators.append("crossover_persistence=persistent")
    else:
        crossover_persistence = (
            "transient" if str(raw_pers).lower() == "transient" else "persistent"
        )

    raw_horizon = raw.get("horizon_mode")
    if raw_horizon is None:
        horizon_mode = "early_adult"
        defaulted_moderators.append("horizon_mode=early_adult")
    else:
        horizon_mode = (
            "midlife_gray_divorce"
            if str(raw_horizon).lower() == "midlife_gray_divorce"
            else "early_adult"
        )

    # Demographics & visual baseline
    u_age = float(raw["user_age"]) if raw.get("user_age") is not None else 30.0
    p_age = float(raw["partner_age"]) if raw.get("partner_age") is not None else 30.0
    p_looks_raw = raw.get("partner_looks")
    u_looks_raw = raw.get("user_looks")
    p_looks = float(p_looks_raw) if p_looks_raw is not None else 5.5
    u_looks = float(u_looks_raw) if u_looks_raw is not None else (
        p_looks if scoring_mode == "linear-legacy" else 5.5
    )

    edu_rank = {"hs": 1, "assoc": 2, "bach": 3, "grad": 4}
    u_edu_r = edu_rank.get(raw.get("user_edu"), 3)
    p_edu_r = edu_rank.get(raw.get("partner_edu"), 3)
    edu_match = (
        raw.get("user_edu") is not None
        and raw.get("partner_edu") is not None
        and u_edu_r == p_edu_r
    )

    # Timeline & exposure duration
    channel = raw.get("meet_channel") or "hybrid"
    t_pre = raw.get("months_pre_dating")
    if t_pre is None:
        t_pre = 0.0 if channel == "app" else (3.0 if channel == "social" else 0.5)
    else:
        t_pre = max(0.0, float(t_pre))
    t_rel = (
        max(0.0, float(raw["months_together"]))
        if raw.get("months_together") is not None
        else (0.0 if channel == "app" and raw.get("months_pre_dating") == 0 else 6.0)
    )
    t_total = t_pre + t_rel

    # Economic inputs, floors & sex-aware male/female employment mapping
    single_floor = (
        float(raw["local_single_floor"])
        if raw.get("local_single_floor") is not None
        else 50000.0
    )
    family_floor = (
        float(raw["local_family_floor"])
        if raw.get("local_family_floor") is not None
        else 85000.0
    )
    u_inc_raw = raw.get("user_income")
    p_inc_raw = raw.get("partner_income")
    u_inc = float(u_inc_raw) if u_inc_raw is not None else 55000.0
    p_inc = float(p_inc_raw) if p_inc_raw is not None else 40000.0

    u_ft_raw = raw.get("user_full_time")
    p_ft_raw = raw.get("partner_full_time")
    u_ft = True if u_ft_raw is None else bool(u_ft_raw)
    if p_ft_raw is not None:
        p_ft = bool(p_ft_raw)
    elif p_inc_raw is not None:
        p_ft = float(p_inc_raw) >= 0.50 * single_floor
    else:
        p_ft = True

    e_j = 1 if p_ft else 0
    if g == "M":
        male_income = u_inc
        female_income = p_inc
        male_full_time = u_ft
    else:
        male_income = p_inc
        female_income = u_inc
        male_full_time = p_ft

    total_inc = u_inc + p_inc
    partner_share = (p_inc / total_inc) if total_inc > 0.0 else 0.0
    female_share = (female_income / total_inc) if total_inc > 0.0 else 0.0
    single_floor_ratio = male_income / single_floor if single_floor > 0.0 else 1.0
    family_floor_ratio = male_income / family_floor if family_floor > 0.0 else 1.0

    # Core Warmth/Values floors (1-10)
    neutral_default = 7.0 if scoring_mode == "linear-legacy" else 5.5
    f_kind_raw = raw.get("floor_kindness")
    f_rel_raw = raw.get("floor_reliability")
    f_stab_raw = raw.get("floor_stability")
    f_val_raw = raw.get("floor_values")

    f_other_answered = weighted_mean(
        [(f_kind_raw, 1.0), (f_rel_raw, 1.0), (f_stab_raw, 1.0)]
    )
    f_other_mean = f_other_answered if f_other_answered is not None else neutral_default

    # Standardized trait vectors T_i = (A_i, S_i, W_i, I_i), T_j = (A_j, S_j, W_j, I_j)
    a_i = to_zscore(u_looks)
    a_j = to_zscore(p_looks)

    u_status_raw = raw.get("user_status")
    p_status_raw = raw.get("partner_status")
    if u_status_raw is not None:
        s_i = to_zscore(float(u_status_raw))
    elif u_inc_raw is not None:
        s_i = income_to_zscore(float(u_inc_raw), single_floor)
    else:
        s_i = 0.0

    if p_status_raw is not None:
        s_j = to_zscore(float(p_status_raw))
    elif p_inc_raw is not None:
        s_j = income_to_zscore(float(p_inc_raw), single_floor)
    else:
        s_j = 0.0

    w_i = 0.0  # Evaluator self-warmth not needed for P_W = 1.5
    w_j = to_zscore(f_other_answered) if f_other_answered is not None else 0.0

    u_ideo_raw = raw.get("user_ideology")
    p_ideo_raw = raw.get("partner_ideology")
    if u_ideo_raw is not None and p_ideo_raw is not None:
        i_i = to_zscore(float(u_ideo_raw))
        i_j = to_zscore(float(p_ideo_raw))
        derived_f_val = clamp(10.0 - 2.0 * abs(i_i - i_j), 1.0, 10.0)
        f_val_answered = float(f_val_raw) if f_val_raw is not None else derived_f_val
        f_val = f_val_answered
    elif f_val_raw is not None:
        f_val_answered = float(f_val_raw)
        f_val = f_val_answered
        i_i = 0.0
        # Map 1-10 shared-values alignment onto symmetric distance |I_i - I_j| in [0, 3]
        i_j = -clamp((10.0 - f_val_answered) / 3.0, 0.0, P("zscore_clip"))
    else:
        f_val_answered = None
        f_val = neutral_default
        i_i = 0.0
        i_j = 0.0

    f_all_mean = weighted_mean(
        [(f_kind_raw, 1.0), (f_rel_raw, 1.0), (f_stab_raw, 1.0), (f_val_raw, 1.0)]
    )
    if f_all_mean is None:
        f_all_mean = neutral_default

    # Active Post-Pairing Responsiveness (equal weights across answered sub-items)
    r_comm_raw = raw.get("rel_commitment")
    r_appr_raw = raw.get("rel_appreciation")
    r_conf_raw = raw.get("rel_conflict")
    r_core_answered = weighted_mean(
        [(r_comm_raw, 1.0), (r_appr_raw, 1.0), (r_conf_raw, 1.0)]
    )
    r_core = r_core_answered if r_core_answered is not None else neutral_default
    r_comm = float(r_comm_raw) if r_comm_raw is not None else r_core

    # Erotic & Physical Chemistry inputs (1-10, optional / skippable)
    e_phys = float(raw["chem_physical"]) if raw.get("chem_physical") is not None else None
    e_sex = float(raw["chem_sexual"]) if raw.get("chem_sexual") is not None else None

    # Norms, domestic split & crossover risk
    expects_more = (
        False if raw.get("expects_male_higher") is None else bool(raw.get("expects_male_higher"))
    )
    comfortable_prov = (
        True if raw.get("comfortable_provider") is None else bool(raw.get("comfortable_provider"))
    )
    dom_split = raw.get("domestic_split") or "partial"
    dom_equity_ok = dom_split in ("equal", "majority")
    egalitarian_ok = (
        bool(raw.get("explicit_egalitarian"))
        if raw.get("explicit_egalitarian") is not None
        else (not expects_more and tau <= 0.5)
    )

    crossover = raw.get("crossover_likelihood")
    if crossover is None:
        if raw.get("partner_quant_track") and g == "M":
            crossover = "high"
        elif female_share >= 0.45:
            crossover = "high"
        else:
            crossover = "medium"
    elif raw.get("partner_quant_track") and g == "M" and crossover == "low":
        crossover = "medium"

    wants_trad_mom = (
        bool(raw.get("wants_traditional_mom"))
        if raw.get("wants_traditional_mom") is not None
        else False
    )
    timeline_aligned = (
        True if raw.get("timeline_aligned") is None else bool(raw.get("timeline_aligned"))
    )
    cross_cult = (
        bool(raw.get("cross_cultural"))
        if raw.get("cross_cultural") is not None
        else False
    )
    parental_bar = (
        bool(raw.get("parental_barrier"))
        if raw.get("parental_barrier") is not None
        else False
    )
    perm_norm = (
        bool(raw.get("family_permanence_norm"))
        if raw.get("family_permanence_norm") is not None
        else cross_cult
    )

    # -----------------------------------------------------------------------
    # A. CORE ATTRACTION ENGINE (EUCLIDEAN DEFAULT OR OPTIONAL LINEAR-LEGACY)
    # -----------------------------------------------------------------------
    euc = compute_euclidean_core(
        g=g,
        c=c,
        t_months=t_total,
        a_i=a_i,
        s_i=s_i,
        w_i=w_i,
        i_i=i_i,
        a_j=a_j,
        s_j=s_j,
        w_j=w_j,
        i_j=i_j,
        e_j=e_j,
        tau=tau,
        r0=r0,
        crossover_persistence=crossover_persistence,
        r_core_answered=r_core_answered,
        f_val_answered=f_val_answered,
        f_other_eff=f_other_mean,
        f_val_eff=f_val,
        r_core_eff=r_core,
        e_phys=e_phys,
        e_sex=e_sex,
        decay_mode=decay,
    )

    gamma_init = compute_gamma(t_pre, decay_mode=decay)
    w_static_init = 1.0 - gamma_init
    w_dyadic_init = gamma_init
    lambda_init = compute_lambda_variance_share(t_pre)

    if scoring_mode == "linear-legacy":
        legacy = compute_core_scores(
            t_months=t_total,
            l_partner=p_looks,
            l_user=u_looks,
            r_core=r_core,
            f_other=f_other_mean,
            f_val=f_val,
            e_phys=e_phys,
            e_sex=e_sex,
        )
        w_static_init = effective_static_weight_legacy(t_pre)
        w_dyadic_init = 1.0 - w_static_init
        w_static_now = legacy.w_static
        w_dyadic_now = 1.0 - legacy.w_static
        static_attraction = legacy.a_static
        dynamic_attraction = legacy.a_dyn
        sat_base = legacy.s_base
        a_live = legacy.a_live
        e_core = legacy.e_core
        intimacy_pending = legacy.intimacy_pending
        e_core_status = euc.e_core_status
    else:
        w_static_now = euc.w_static
        w_dyadic_now = euc.gamma
        static_attraction = euc.c_ij
        dynamic_attraction = euc.a_ij
        sat_base = euc.s_base
        a_live = euc.d_score
        e_core = euc.e_core
        intimacy_pending = euc.intimacy_pending
        e_core_status = euc.e_core_status

    # -----------------------------------------------------------------------
    # B. STRUCTURAL MATCH ALIGNMENT DIAGNOSTIC (0-100%)
    # -----------------------------------------------------------------------
    match_score = 52.0
    match_reasons = []

    if edu_match:
        match_score += 12.0
        match_reasons.append("Educational homogamy (matched degree tier)")
    elif abs(u_edu_r - p_edu_r) >= 2:
        match_score -= 6.0

    if c == "LT":
        if timeline_aligned:
            match_score += 15.0
            match_reasons.append("Aligned marriage & children timeline")
        else:
            match_score -= 22.0
            match_reasons.append("MAJOR FRICTION: Unaligned marriage/children timeline")

        if male_income > female_income and male_full_time:
            match_score += 8.0
            match_reasons.append("Traditional male income floor cleared right now (M > F income)")
        elif not male_full_time:
            match_score -= 14.0
            match_reasons.append("Below male full-time employment viability floor (<1,500 hrs/yr)")
    else:
        match_reasons.append("Short-term context (ST): status floor & parity kink Psi_status = 0")

    if f_all_mean >= 6.5:
        match_score += 7.0
        match_reasons.append("Baseline warmth & values floors cleared")
    elif f_other_answered is not None or f_val_raw is not None:
        if f_all_mean < 5.0:
            match_score -= 10.0

    looks_gap = (
        abs(p_looks - u_looks)
        if (p_looks_raw is not None and u_looks_raw is not None)
        else 0.0
    )
    looks_friction = P("looks_gap_gamma") * looks_gap
    if looks_friction > 0.0:
        match_score -= looks_friction
        if looks_gap >= 1.0:
            match_reasons.append(
                f"Reciprocal cold-market visual gap friction "
                f"(-{looks_friction:.1f} pts for {looks_gap:.1f}-pt looks gap)"
            )

    age_diff = u_age - p_age
    if age_diff < -1.5:
        match_score += 4.0
        match_reasons.append(
            "Compensatory Euclidean trade-off (relaxed rigid age caps for high fit)"
        )
    elif looks_gap >= 0.8 and timeline_aligned and f_all_mean >= 6.5:
        match_reasons.append(
            "Compensatory Euclidean trade-off (strong warmth & timeline fit offsetting visual gap)"
        )

    if euc.psi_transient_dampened and euc.psi_kink_raw > 0.0:
        match_reasons.append(
            "Transient crossover (3+ crossings): Psi_status parity kink dampened 85% toward 0 "
            "(employment floor untouched)"
        )

    if cross_cult and p_age >= 30 and u_edu_r >= 4:
        match_score += 3.0
        match_reasons.append(
            "Cross-market hypergamic arbitrage (escaping rigid home-market age/status cutoffs)"
        )

    match_pct = clamp(match_score, 10.0, 98.0)

    # -----------------------------------------------------------------------
    # C. PREDICTED CURRENT OVERALL SATISFACTION (1-10)
    # -----------------------------------------------------------------------
    single_shortfall = max(0.0, 1.0 - single_floor_ratio)
    if c == "LT":
        econ_drag = P("econ_single_floor_drag") * (single_shortfall ** P("econ_single_floor_exp"))
        if not male_full_time:
            econ_drag += P("econ_unemp_sat_drag")
        provider_drag = P("provider_stress_sat_drag") if (expects_more and not comfortable_prov) else 0.0
        domestic_drag = (
            P("domestic_inequity_sat_drag")
            if (not dom_equity_ok and (female_share >= 0.40 or crossover == "high"))
            else 0.0
        )
        timeline_drag = 0.0 if timeline_aligned else P("timeline_mismatch_sat_drag")
    else:
        econ_drag = 0.0
        provider_drag = 0.0
        domestic_drag = 0.0
        timeline_drag = 0.0

    cult_drag = 0.0
    if cross_cult:
        cult_drag = P("cultural_base_drag") + P("cultural_val_slope") * max(0.0, 8.0 - f_val)
        if parental_bar:
            cult_drag += P("cultural_parental_drag")

    pred_satisfaction = clamp(
        sat_base + econ_drag + provider_drag + domestic_drag + cult_drag + timeline_drag,
        1.0,
        9.8,
    )

    # -----------------------------------------------------------------------
    # D. DIAGNOSTIC RESIDUALS (ACTUAL - PREDICTED, SCALED BY SIGMA_REF = 1.6)
    # -----------------------------------------------------------------------
    abs_residuals = []
    attr_diag = None
    sat_diag = None

    actual_attr = (
        float(raw["actual_attraction"]) if raw.get("actual_attraction") is not None else None
    )
    actual_sat = (
        float(raw["actual_satisfaction"]) if raw.get("actual_satisfaction") is not None else None
    )

    if actual_attr is not None:
        attr_diag = diagnose_residual(actual_attr, dynamic_attraction, sigma_ref=P("sigma_ref"))
        abs_residuals.append(abs(actual_attr - dynamic_attraction))

    if actual_sat is not None:
        sat_diag = diagnose_residual(actual_sat, pred_satisfaction, sigma_ref=P("sigma_ref"))
        abs_residuals.append(abs(actual_sat - pred_satisfaction))

    mae = (sum(abs_residuals) / len(abs_residuals)) if abs_residuals else None

    # -----------------------------------------------------------------------
    # E. COMPOUNDED ANNUAL-HAZARD & LOG-ODDS 5-10 YEAR OUTLOOK + FRICTION TIER
    # -----------------------------------------------------------------------
    guardrails = {
        "full_time_work": male_full_time,
        "egalitarian_alignment": egalitarian_ok,
        "domestic_equity": dom_equity_ok,
    }
    guardrail_count = sum(1 for met in guardrails.values() if met)

    # Baseline annual hazard P_0 (equal-weighted R_core only; NO R_comm double-counting)
    h_ref = P("killewald_baseline_annual_hazard")
    h_0 = clamp(
        h_ref
        * math.exp(
            P("p0_rcore_log_hazard_slope") * (r_core - 5.5)
            + P("p0_fval_log_hazard_slope") * (f_val - 5.5)
        ),
        0.005,
        0.18,
    )

    # Baseline high-satisfaction log-odds Q_0 (orthogonal pillars; NO A_dyn overlap)
    qw_r, qw_e, qw_fv, qw_c = P("q0_pillar_weights")
    q_pillar_sum = qw_r + qw_e + qw_fv + qw_c
    q_centered = weighted_mean(
        [
            (r_core - 5.5, qw_r),
            ((e_core - 5.5) if e_core is not None else None, qw_e),
            (f_val - 5.5, qw_fv),
            (static_attraction - 5.5, qw_c),
        ]
    )
    eta_0 = P("q0_sat_logit_anchor") + q_pillar_sum * (q_centered if q_centered is not None else 0.0)

    # Shared structural hazard multipliers & log-odds adjustments
    mult_age = P("age_gap_hazard_mult") if age_diff < -2.0 else 1.0
    mult_timeline = 1.0 if timeline_aligned else P("timeline_mismatch_hazard_mult")
    if cross_cult and perm_norm and r_comm >= 8.0:
        mult_cult = P("cultural_perm_hazard_mult")
    elif cross_cult:
        mult_cult = P("cultural_hazard_mult")
    else:
        mult_cult = 1.0

    # Killewald +33% male unemployment annual hazard (0.033 / 0.025 = 1.32 -> ~6.1 pp over 10 yrs)
    unemp_hazard_ratio = (
        P("killewald_unemp_annual_hazard") / P("killewald_baseline_annual_hazard")
    )
    mult_unemp = 1.0 if male_full_time else unemp_hazard_ratio

    lo_age = P("q0_logit_age_adj") if age_diff < -2.0 else 0.0
    lo_timeline = 0.0 if timeline_aligned else P("q0_logit_timeline_adj")
    lo_cult = -0.35 if (cross_cult and f_val < 7.5) else (-0.12 if cross_cult else 0.0)
    lo_unemp = 0.0 if male_full_time else P("q0_logit_unemp_adj")

    # Optional midlife gray-divorce (+177% odds, OR = 2.77) strictly gated by horizon_mode
    midlife_active = horizon_mode == "midlife_gray_divorce"
    gray_or = P("midlife_gray_divorce_or")
    lo_gray = -math.log(gray_or)
    midlife_applies_a = midlife_active and (not male_full_time or female_share >= 0.50)
    midlife_applies_b = midlife_active
    midlife_applies_c = midlife_active and (not male_full_time)

    # Scenario A: Traditional single-earner on current male income vs. local family floor
    fam_shortfall = max(0.0, 1.0 - family_floor_ratio)
    mult_fam = 1.0 + (P("econ_fam_shortfall_hazard_mult") - 1.0) * fam_shortfall
    h_a = h_0 * mult_age * mult_timeline * mult_cult * mult_fam * mult_unemp
    if midlife_applies_a:
        h_a = apply_odds_ratio_to_hazard(h_a, gray_or)
    scen_a_surv = compounded_survival(h_a, 10)
    eta_a = (
        eta_0
        + lo_age
        + lo_timeline
        + lo_cult
        + P("q0_logit_fam_shortfall_slope") * fam_shortfall
        + lo_unemp
        + (lo_gray if midlife_applies_a else 0.0)
    )
    scen_a_sat = logistic_pct(eta_a)

    # Scenario B: Female earnings cross >50% WITHOUT resetting norms & domestic split
    missing_b_c = (0 if egalitarian_ok else 1) + (0 if dom_equity_ok else 1)
    mult_b_egal = 1.0 if egalitarian_ok else P("egalitarian_missing_hazard_mult")
    mult_b_dom = 1.0 if dom_equity_ok else P("domestic_inequity_hazard_mult")
    mult_b_trad = P("trad_mom_clash_hazard_mult") if wants_trad_mom else 1.0
    h_b = h_0 * mult_age * mult_timeline * mult_cult * mult_b_egal * mult_b_dom * mult_b_trad * mult_unemp
    if midlife_applies_b:
        h_b = apply_odds_ratio_to_hazard(h_b, gray_or)
    scen_b_surv = compounded_survival(h_b, 10)
    eta_b = (
        eta_0
        + lo_age
        + lo_timeline
        + lo_cult
        + P("q0_logit_guard_missing_slope") * missing_b_c
        + (P("q0_logit_trad_mom_adj") if wants_trad_mom else 0.0)
        + lo_unemp
        + (lo_gray if midlife_applies_b else 0.0)
    )
    scen_b_sat = logistic_pct(eta_b)

    # Scenario C: Clears family floor OR activates egalitarian + domestic guardrails
    # CRITICAL FIX: retains mult_unemp & lo_unemp whenever male_full_time is False!
    h_c = h_0 * mult_age * mult_timeline * P("scenario_c_guardrail_hazard_mult") * mult_unemp
    if midlife_applies_c:
        h_c = apply_odds_ratio_to_hazard(h_c, gray_or)
    scen_c_surv = compounded_survival(h_c, 10)
    eta_c = (
        eta_0
        + lo_age
        + lo_timeline
        + P("q0_logit_scen_c_lift")
        + lo_unemp
        + (lo_gray if midlife_applies_c else 0.0)
    )
    scen_c_sat = logistic_pct(eta_c)

    # Wide approximate 10-year heuristic bands (25-pt span, 5-pt increments)
    scen_a_surv_band = to_wide_band(scen_a_surv)
    scen_a_sat_band = to_wide_band(scen_a_sat)
    scen_b_surv_band = to_wide_band(scen_b_surv)
    scen_b_sat_band = to_wide_band(scen_b_sat)
    scen_c_surv_band = to_wide_band(scen_c_surv)
    scen_c_sat_band = to_wide_band(scen_c_sat)

    # Structural Friction Tier (honest qualitative primary summary)
    friction_score = 0.0
    friction_drivers = []
    if not male_full_time and c == "LT":
        friction_score += 2.0
        friction_drivers.append("Male partner lacks steady full-time employment (<1,500 hrs/yr)")
    if not timeline_aligned and c == "LT":
        friction_score += 2.5
        friction_drivers.append("Unaligned marriage / children timeline")
    if euc.psi_status > 0.0:
        friction_score += min(2.5, euc.psi_status)
        if euc.psi_floor > 0.0:
            friction_drivers.append(f"Status/employment floor active (Psi_floor = {euc.psi_floor:.2f})")
        if euc.psi_kink > 0.0:
            friction_drivers.append(f"Status-parity kink active (Psi_kink = {euc.psi_kink:.2f})")
    if c == "LT" and (crossover in ("medium", "high") or female_share >= 0.40) and missing_b_c > 0:
        friction_score += 0.75 * missing_b_c
        friction_drivers.append(
            f"{missing_b_c} of 2 female-breadwinner cultural/domestic guardrails missing"
        )
    if c == "LT" and (single_shortfall > 0.0 or fam_shortfall >= 0.25):
        friction_score += 1.0 * single_shortfall + 0.75 * fam_shortfall
        friction_drivers.append("Income below local single-adult or single-earner family floor")
    if cross_cult and f_val < 7.5:
        friction_score += 0.6
        friction_drivers.append("Unnegotiated cross-cultural script distance with values < 7.5")
    if midlife_applies_a or (midlife_active and female_share >= 0.50):
        friction_score += 1.2
        friction_drivers.append("Midlife gray-divorce hazard mode active (+177% OR)")

    friction_tier = classify_friction_tier(friction_score)

    # Sensitivity Check: What if Shared Values (f_val) moves up to 8.0?
    val_boost_preview = None
    if f_val < 7.8:
        boosted_raw = dict(raw)
        boosted_raw["floor_values"] = 8.0
        # Compute boosted core/outlook without recursing into val_boost_preview
        b_i_i = i_i
        b_i_j = i_j if (u_ideo_raw is not None and p_ideo_raw is not None) else -clamp((10.0 - 8.0) / 3.0, 0.0, P("zscore_clip"))
        b_euc = compute_euclidean_core(
            g=g,
            c=c,
            t_months=t_total,
            a_i=a_i,
            s_i=s_i,
            w_i=w_i,
            i_i=b_i_i,
            a_j=a_j,
            s_j=s_j,
            w_j=w_j,
            i_j=b_i_j,
            e_j=e_j,
            tau=tau,
            r0=r0,
            crossover_persistence=crossover_persistence,
            r_core_answered=r_core_answered,
            f_val_answered=8.0,
            f_other_eff=f_other_mean,
            f_val_eff=8.0,
            r_core_eff=r_core,
            e_phys=e_phys,
            e_sex=e_sex,
            decay_mode=decay,
        )
        if scoring_mode == "linear-legacy":
            b_leg = compute_core_scores(
                t_months=t_total,
                l_partner=p_looks,
                l_user=u_looks,
                r_core=r_core,
                f_other=f_other_mean,
                f_val=8.0,
                e_phys=e_phys,
                e_sex=e_sex,
            )
            b_attr = b_leg.a_dyn
            b_s_base = b_leg.s_base
            b_static = b_leg.a_static
        else:
            b_attr = b_euc.a_ij
            b_s_base = b_euc.s_base
            b_static = b_euc.c_ij

        b_cult_drag = (
            (P("cultural_base_drag") + (P("cultural_parental_drag") if parental_bar else 0.0))
            if cross_cult
            else 0.0
        )
        b_sat = clamp(
            b_s_base + econ_drag + provider_drag + domestic_drag + b_cult_drag + timeline_drag,
            1.0,
            9.8,
        )
        b_h0 = clamp(
            h_ref
            * math.exp(
                P("p0_rcore_log_hazard_slope") * (r_core - 5.5)
                + P("p0_fval_log_hazard_slope") * (8.0 - 5.5)
            ),
            0.005,
            0.18,
        )
        b_ha = b_h0 * mult_age * mult_timeline * mult_cult * mult_fam * mult_unemp
        if midlife_applies_a:
            b_ha = apply_odds_ratio_to_hazard(b_ha, gray_or)
        b_hc = b_h0 * mult_age * mult_timeline * P("scenario_c_guardrail_hazard_mult") * mult_unemp
        if midlife_applies_c:
            b_hc = apply_odds_ratio_to_hazard(b_hc, gray_or)

        b_q_cent = weighted_mean(
            [
                (r_core - 5.5, qw_r),
                ((e_core - 5.5) if e_core is not None else None, qw_e),
                (8.0 - 5.5, qw_fv),
                (b_static - 5.5, qw_c),
            ]
        )
        b_eta0 = P("q0_sat_logit_anchor") + q_pillar_sum * (b_q_cent if b_q_cent is not None else 0.0)
        b_lo_cult = -0.12 if cross_cult else 0.0
        new_a_surv = compounded_survival(b_ha, 10)
        new_c_surv = compounded_survival(b_hc, 10)
        new_a_sat = logistic_pct(
            b_eta0 + lo_age + lo_timeline + b_lo_cult + P("q0_logit_fam_shortfall_slope") * fam_shortfall + lo_unemp + (lo_gray if midlife_applies_a else 0.0)
        )
        new_c_sat = logistic_pct(
            b_eta0 + lo_age + lo_timeline + P("q0_logit_scen_c_lift") + lo_unemp + (lo_gray if midlife_applies_c else 0.0)
        )
        val_boost_preview = {
            "from_val": f_val,
            "to_val": 8.0,
            "new_attr": b_attr,
            "new_sat": b_sat,
            "new_a_surv": new_a_surv,
            "new_a_sat": new_a_sat,
            "new_c_surv": new_c_surv,
            "new_c_sat": new_c_sat,
            "new_a_surv_band": to_wide_band(new_a_surv),
            "new_a_sat_band": to_wide_band(new_a_sat),
            "new_c_surv_band": to_wide_band(new_c_surv),
            "new_c_sat_band": to_wide_band(new_c_sat),
        }

    # -----------------------------------------------------------------------
    # F. OPTIONAL POST-PAIRING QUALITATIVE SUSTAINABILITY CHECK-IN
    # -----------------------------------------------------------------------
    maintenance = evaluate_maintenance_checkin(
        maint_domestic_equity=(
            float(raw["maint_domestic_equity"])
            if raw.get("maint_domestic_equity") is not None
            else None
        ),
        maint_differentiation=(
            float(raw["maint_differentiation"])
            if raw.get("maint_differentiation") is not None
            else None
        ),
        maint_preshift_comm=(
            bool(raw["maint_preshift_comm"])
            if raw.get("maint_preshift_comm") is not None
            else None
        ),
        crossover=crossover,
        female_share=female_share,
    )

    # -----------------------------------------------------------------------
    # G. FOUR CORE PILLARS & TOP LIFT / TOP DRAG SUMMARY DRIVERS
    # -----------------------------------------------------------------------
    if p_looks_raw is None and e_core is None:
        pillar_attractiveness = None
    elif p_looks_raw is not None and e_core is not None:
        pillar_attractiveness = clamp(w_static_now * p_looks + w_dyadic_now * e_core, 1.0, 10.0)
    elif e_core is not None:
        pillar_attractiveness = clamp(e_core, 1.0, 10.0)
    else:
        pillar_attractiveness = clamp(p_looks, 1.0, 10.0)

    has_status_input = any(
        raw.get(k) is not None
        for k in (
            "partner_status",
            "user_status",
            "partner_income",
            "user_income",
            "user_full_time",
            "partner_full_time",
        )
    )
    if has_status_input:
        status_base_10 = clamp(5.5 + 1.5 * s_j, 1.0, 10.0)
        unemp_vis_pen = 1.5 if (c == "LT" and not male_full_time and euc.psi_floor == 0.0) else 0.0
        pillar_status = clamp(status_base_10 - min(4.0, euc.psi_status) - unemp_vis_pen, 1.0, 10.0)
    else:
        pillar_status = None

    pillar_warmth = clamp(f_other_answered, 1.0, 10.0) if f_other_answered is not None else None
    pillar_values = clamp(f_val_answered, 1.0, 10.0) if f_val_answered is not None else None

    pillars = {
        "attractiveness": pillar_attractiveness,
        "status": pillar_status,
        "warmth": pillar_warmth,
        "values": pillar_values,
    }

    lift_candidates: list[tuple[float, str]] = []
    if e_core is not None and e_core >= 7.0:
        lift_candidates.append((e_core - 5.5, f"Strong chemistry (E_core {e_core:.1f}/10)"))
    if r_core_answered is not None and r_core_answered >= 7.0:
        lift_candidates.append((r_core_answered - 5.5, f"Active responsiveness (R_core {r_core_answered:.1f}/10)"))
    if f_other_answered is not None and f_other_answered >= 7.0:
        lift_candidates.append((f_other_answered - 5.5, f"Warmth & reliability ({f_other_answered:.1f}/10)"))
    if f_val_answered is not None and f_val_answered >= 7.0:
        lift_candidates.append((f_val_answered - 5.5, f"Shared core values ({f_val_answered:.1f}/10)"))
    if euc.h_halo > 0.05:
        lift_candidates.append((euc.h_halo * 2.0, f"Early standout halo (+{euc.h_halo:.2f} pts)"))
    if euc.v_euclid >= 7.5:
        lift_candidates.append((euc.v_euclid - 6.0, f"Euclidean profile fit (V_Euclid {euc.v_euclid:.1f}/10)"))
    if c == "LT" and guardrail_count == 3:
        lift_candidates.append((1.2, "All 3 breadwinner guardrails active"))
    lift_candidates.sort(key=lambda pair: pair[0], reverse=True)
    top_lift = lift_candidates[0][1] if lift_candidates else "None detected"

    drag_candidates: list[tuple[float, str]] = []
    if c == "LT" and not timeline_aligned:
        drag_candidates.append((2.5, "Unaligned marriage / children timeline"))
    if c == "LT" and not male_full_time:
        drag_candidates.append((2.4, "Male non-full-time work (+33% annual hazard)"))
    if euc.psi_floor > 0.0:
        drag_candidates.append((euc.psi_floor + 0.5, f"Status/employment floor (-{euc.psi_floor:.2f} pts)"))
    if euc.psi_kink > 0.1:
        drag_candidates.append((euc.psi_kink + 0.3, f"Status-parity kink (-{euc.psi_kink:.2f} pts)"))
    if c == "LT" and single_shortfall > 0.0:
        drag_candidates.append((abs(econ_drag), f"Below local 1-adult floor ({single_floor_ratio:.0f}%)"))
    if provider_drag < 0.0:
        drag_candidates.append((abs(provider_drag), "Concealed male provider-role stress"))
    if domestic_drag < 0.0:
        drag_candidates.append((abs(domestic_drag) + 0.4, "Unbuffered domestic / 2nd-shift load gap"))
    if cult_drag < -0.35:
        drag_candidates.append((abs(cult_drag), "Cross-cultural script distance (values < 8)"))
    if e_core is not None and e_core < 5.0:
        drag_candidates.append((5.5 - e_core, f"Low physical/erotic chemistry ({e_core:.1f}/10)"))
    if r_core_answered is not None and r_core_answered < 5.0:
        drag_candidates.append((5.5 - r_core_answered, f"Low responsiveness ({r_core_answered:.1f}/10)"))
    if f_val_answered is not None and f_val_answered < 5.0:
        drag_candidates.append((5.5 - f_val_answered, f"Core values mismatch ({f_val_answered:.1f}/10)"))
    if midlife_applies_a or midlife_applies_c:
        drag_candidates.append((1.5, "Midlife gray-divorce hazard mode (+177% OR)"))
    drag_candidates.sort(key=lambda pair: pair[0], reverse=True)
    top_drag = drag_candidates[0][1] if drag_candidates else "None detected"

    # -----------------------------------------------------------------------
    # H. TAILORED BEHAVIORAL PLAYBOOK RECOMMENDATIONS
    # -----------------------------------------------------------------------
    recs = []
    if c == "LT" and not male_full_time:
        recs.append(
            "Restore Steady Full-Time Male Employment (>=1,500 hrs/yr): Killewald's PSID "
            "findings show non-full-time male employment raises annual divorce hazard from ~2.5% "
            "to ~3.3% (~6.1 pp lower 10-yr survival) independent of other guardrails."
        )
    if c == "LT" and family_floor_ratio < 0.90:
        gap_usd = max(0.0, family_floor - male_income)
        recs.append(
            f"Close the local family viability floor: male income is ~${gap_usd:,.0f}/yr "
            f"below the local 1-earner family floor (${family_floor:,.0f}). Build a 3-5 yr "
            f"earnings plan, budget dual-income with guardrails, or consider a lower-COL area."
        )
    if c == "LT" and crossover in ("medium", "high") and (not egalitarian_ok or not dom_equity_ok):
        recs.append(
            "Pre-50% Status-Shift Renegotiation: Because female earnings may cross 50%, "
            "explicitly equalize domestic/caregiving load BEFORE income inverts and check in "
            "openly on unvoiced provider stress."
        )
    if f_val < 7.5:
        recs.append(
            f"Lift Shared Values ({f_val:.1f} -> 8.0+): Prioritize explicit alignment on "
            f"lifestyle, parenting expectations, and family/cultural rituals."
        )
    if cross_cult and parental_bar:
        recs.append(
            "Cross-Cultural & Parental Bridge: Learn warm greetings in your partner's parents' "
            "language and align early on in-law visits, postpartum traditions, and financial norms."
        )
    if (
        dynamic_attraction < 7.8 or (e_core is not None and e_core < 7.5)
    ) and r_core >= 7.5:
        recs.append(
            "Differentiation & Polarity: Warmth and commitment are solid; protect erotic desire "
            "by maintaining novelty, autonomous personal momentum, and playful tension."
        )
    if c == "LT" and not timeline_aligned:
        recs.append(
            "Urgent Timeline Alignment: Unaligned marriage/children goals are one of the steepest "
            "structural breakup drivers; resolve this explicitly before deepening commitment."
        )
    if not recs:
        recs.append(
            "Sustain Active Responsiveness: Keep investing in appreciation, constructive conflict "
            "repair, and equitable domestic habits so initial fit does not drift."
        )

    provenance = summarize_provenance()

    return {
        "scoring_mode": scoring_mode,
        "decay_mode": decay,
        "g": g,
        "c": c,
        "tau": tau,
        "r0": r0,
        "crossover_persistence": crossover_persistence,
        "horizon_mode": horizon_mode,
        "defaulted_moderators": defaulted_moderators,
        "answered_fields": answered_fields,
        "total_fields": total_fields,
        "completeness": completeness,
        "match_pct": match_pct,
        "match_reasons": match_reasons,
        "looks_gap": looks_gap,
        "looks_friction": looks_friction,
        # Standardized traits & Euclidean breakdown
        "traits_i": (a_i, s_i, w_i, i_i),
        "traits_j": (a_j, s_j, w_j, i_j),
        "ideals": euc.ideals,
        "weights": euc.weights,
        "raw_weight_sum": euc.raw_weight_sum,
        "d_e": euc.d_e,
        "v_euclid": euc.v_euclid,
        "h_halo": euc.h_halo,
        "psi_floor": euc.psi_floor,
        "psi_kink_raw": euc.psi_kink_raw,
        "psi_kink": euc.psi_kink,
        "psi_status": euc.psi_status,
        "psi_transient_dampened": euc.psi_transient_dampened,
        "delta_s": euc.delta_s,
        "c_ij": euc.c_ij,
        "d_ij": euc.d_ij,
        "d_score": euc.d_score,
        "gamma": euc.gamma,
        "lambda_var_init": lambda_init * 100.0,
        "lambda_var_now": euc.lambda_var_share * 100.0,
        # Exposure weights & attraction/chemistry
        "w_static_init": w_static_init * 100.0,
        "w_dyadic_init": w_dyadic_init * 100.0,
        "w_static_now": w_static_now * 100.0,
        "w_dyadic_now": w_dyadic_now * 100.0,
        "t_total": t_total,
        "e_phys": e_phys,
        "e_sex": e_sex,
        "e_core": e_core,
        "e_core_status": e_core_status,
        "intimacy_pending": intimacy_pending,
        "a_live": a_live,
        "s_base": sat_base,
        "static_attraction": static_attraction,
        "dynamic_attraction": dynamic_attraction,
        "pred_satisfaction": pred_satisfaction,
        # Diagnostic residuals
        "actual_attraction": actual_attr,
        "actual_satisfaction": actual_sat,
        "sigma_ref": P("sigma_ref"),
        "attr_diag": attr_diag,
        "sat_diag": sat_diag,
        "mae": mae,
        # Economic floors & guardrails
        "user_income": u_inc,
        "partner_income": p_inc,
        "male_income": male_income,
        "female_income": female_income,
        "male_full_time": male_full_time,
        "partner_share": partner_share * 100.0,
        "female_share": female_share * 100.0,
        "single_floor": single_floor,
        "family_floor": family_floor,
        "single_floor_ratio": single_floor_ratio * 100.0,
        "family_floor_ratio": family_floor_ratio * 100.0,
        "guardrails": guardrails,
        "guardrail_count": guardrail_count,
        "crossover": crossover,
        # Compounded hazard outlook & qualitative friction tier
        "h_0": h_0,
        "h_a": h_a,
        "h_b": h_b,
        "h_c": h_c,
        "scen_c_unemp_retained": not male_full_time,
        "midlife_gray_applied": midlife_applies_a or midlife_applies_b or midlife_applies_c,
        "friction_score": round(friction_score, 2),
        "friction_tier": friction_tier,
        "friction_drivers": friction_drivers,
        "scen_a_surv": scen_a_surv,
        "scen_a_sat": scen_a_sat,
        "scen_b_surv": scen_b_surv,
        "scen_b_sat": scen_b_sat,
        "scen_c_surv": scen_c_surv,
        "scen_c_sat": scen_c_sat,
        "scen_a_surv_band": scen_a_surv_band,
        "scen_a_sat_band": scen_a_sat_band,
        "scen_b_surv_band": scen_b_surv_band,
        "scen_b_sat_band": scen_b_sat_band,
        "scen_c_surv_band": scen_c_surv_band,
        "scen_c_sat_band": scen_c_sat_band,
        "val_boost_preview": val_boost_preview,
        # Summary pillars, drivers, maintenance & playbook
        "pillars": pillars,
        "top_lift": top_lift,
        "top_drag": top_drag,
        "maintenance": maintenance,
        "recommendations": recs,
        "provenance": provenance,
    }


# ---------------------------------------------------------------------------
# 7. REPORT & PROVENANCE RENDERERS (PURE ASCII FOR WINDOWS / .TXT EXPORT)
# ---------------------------------------------------------------------------
def _color_diagnostic(ui, diag):
    """Apply semantic terminal color to a diagnostic residual status string."""
    abs_z = abs(diag["z_score"])
    text = diag["status"]
    if abs_z <= 0.5:
        return ui.green(text)
    if abs_z <= 1.0:
        return ui.yellow(text)
    return ui.magenta(text) if diag["residual"] > 0 else ui.red(text)


def _color_tier(ui, tier):
    """Colorize qualitative Structural Friction Tier."""
    if tier == "Low":
        return ui.green(ui.bold(tier))
    if tier == "Moderate":
        return ui.yellow(ui.bold(tier))
    if tier == "Elevated":
        return ui.magenta(ui.bold(tier))
    return ui.red(ui.bold(tier))


def ascii_bar(fraction: float, width: int = 12) -> str:
    """Render a crisp pure-ASCII progress/meter bar such as '[########----]'."""
    f = clamp(float(fraction), 0.0, 1.0)
    filled = int(round(f * width))
    return "[" + ("#" * filled) + ("-" * (width - filled)) + "]"


def _wrap_bullet(text: str, prefix: str = "    * ", width: int = 76) -> list[str]:
    """Wrap a bullet line cleanly to fit within an 80-column terminal."""
    subsequent = " " * len(prefix)
    return textwrap.wrap(
        text,
        width=width,
        initial_indent=prefix,
        subsequent_indent=subsequent,
    ) or [prefix]


def render_provenance_table(ui) -> str:
    """Print and return a full pure-ASCII 80-col audit table of PARAMETERS."""
    lines = []
    bar = "=" * 76

    def emit(colored, plain=None):
        print(colored)
        lines.append(colored if plain is None else plain)

    summary = summarize_provenance()
    emit(f"\n{ui.cyan(bar)}", f"\n{bar}")
    emit(ui.bold("  PARAMETER PROVENANCE REGISTRY"), "  PARAMETER PROVENANCE REGISTRY")
    emit(ui.cyan(bar), bar)
    for ln in summary["summary_lines"][:2]:
        emit(ln)

    tier_titles = {
        "published_estimate": "PUBLISHED ESTIMATES (Peer-Reviewed / Register Anchors)",
        "translated_proxy": "TRANSLATED PROXIES (Mapped from Empirical Trends)",
        "heuristic_prior": "HEURISTIC PRIORS (Model Calibration / Assumptions)",
    }
    for tier in PROVENANCE_TIERS:
        emit(f"\n{ui.cyan('-' * 76)}", f"\n{'-' * 76}")
        emit(
            ui.bold(f"  [{tier.upper()}] {tier_titles[tier]}"),
            f"  [{tier.upper()}] {tier_titles[tier]}",
        )
        emit(f"{ui.cyan('-' * 76)}", "-" * 76)
        for key, spec in PARAMETERS.items():
            if spec.tier != tier:
                continue
            head = f"  * {key} = {spec.value}  [{spec.source_label}]"
            for wrapped in textwrap.wrap(head, width=76, subsequent_indent="      "):
                emit(wrapped)
            for wrapped in textwrap.wrap(spec.note, width=76, initial_indent="      ", subsequent_indent="      "):
                emit(wrapped)

    emit(bar)
    return "\n".join(lines) + "\n"


def render_results(ui, res):
    """Print colorized 80-col pure-ASCII results and return clean plain-text report."""
    plain_lines = []

    def emit(colored_text, plain_text=None):
        print(colored_text)
        plain_lines.append(colored_text if plain_text is None else plain_text)

    def sep(title):
        bar = "=" * 74
        emit(f"\n{ui.cyan(bar)}", f"\n{bar}")
        emit(ui.bold(f"  {title}"), f"  {title}")
        emit(ui.cyan(bar), bar)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sep(f"MODEL REPORT  |  Generated {timestamp}")
    mode_line = (
        f"  Engine: {res['scoring_mode']} | Decay: {res['decay_mode']} | "
        f"g={res['g']} c={res['c']} tau={res['tau']:.2f} R0={res['r0']}"
    )
    emit(ui.dim(mode_line), mode_line)
    comp_line = (
        f"  Completeness: {res['answered_fields']}/{res['total_fields']} "
        f"({res['completeness']:.0f}%) | Horizon: {res['horizon_mode']}"
    )
    emit(ui.dim(comp_line), comp_line)
    if res["defaulted_moderators"]:
        for wrapped in _wrap_bullet(
            "Defaulted: " + ", ".join(res["defaulted_moderators"]),
            prefix="  ",
            width=74,
        ):
            emit(ui.dim(wrapped), wrapped)

    # -----------------------------------------------------------------------
    # COMPACT 3-LINE HERO SUMMARY + 12-CHAR METERS + TOP LIFT / TOP DRAG
    # -----------------------------------------------------------------------
    emit("")
    emit(ui.bold("  SUMMARY (AT A GLANCE)"), "  SUMMARY (AT A GLANCE)")
    emit("  " + "-" * 72)

    # Line 1: Satisfaction & Attraction (mirrors HTML Card 1)
    s_pred = res["pred_satisfaction"]
    if s_pred >= 7.0:
        sat_tag = "Favorable"
        sat_tag_c = ui.green(sat_tag)
    elif s_pred >= 5.0:
        sat_tag = "Watch"
        sat_tag_c = ui.yellow(sat_tag)
    else:
        sat_tag = "Drag"
        sat_tag_c = ui.red(sat_tag)
    pre_note = " (+/-1.0 pre-int)" if res["e_core_status"] == "pre_intimacy_proxy" else ""
    line1_plain = (
        f"  Satisfaction : {s_pred:4.1f} / 10  "
        f"(Dyn {res['dynamic_attraction']:.1f} | Stat {res['static_attraction']:.1f})  "
        f"[{sat_tag}]{pre_note}"
    )
    line1_col = (
        f"  Satisfaction : {ui.bold(f'{s_pred:4.1f} / 10')}  "
        f"(Dyn {res['dynamic_attraction']:.1f} | Stat {res['static_attraction']:.1f})  "
        f"[{sat_tag_c}]{ui.yellow(pre_note)}"
    )
    emit(line1_col, line1_plain)

    # Line 2: Long-Term Friction Tier + Heuristic Band (mirrors HTML Card 2)
    is_scen_b = res["female_share"] >= 50.0
    hero_band = format_band(res["scen_b_surv_band"] if is_scen_b else res["scen_a_surv_band"])
    tier = res["friction_tier"]
    line2_plain = (
        f"  Long-Term    : {tier:<8} Friction  |  "
        f"10-Yr Range: {hero_band}  (<=18% R^2)"
    )
    line2_col = (
        f"  Long-Term    : {_color_tier(ui, f'{tier:<8}')} Friction  |  "
        f"10-Yr Range: {ui.bold(hero_band)}  (<=18% R^2)"
    )
    emit(line2_col, line2_plain)

    # Line 3: Signal Check / Data Completeness (mirrors HTML Card 3)
    signed_resids = []
    abs_zs = []
    if res["actual_attraction"] is not None:
        r_a = res["actual_attraction"] - res["dynamic_attraction"]
        signed_resids.append(r_a)
        abs_zs.append(abs(r_a) / res["sigma_ref"])
    if res["actual_satisfaction"] is not None:
        r_s = res["actual_satisfaction"] - res["pred_satisfaction"]
        signed_resids.append(r_s)
        abs_zs.append(abs(r_s) / res["sigma_ref"])

    if abs_zs:
        mean_r = sum(signed_resids) / len(signed_resids)
        mean_z = sum(abs_zs) / len(abs_zs)
        if mean_z <= 0.5:
            sig_label = "Aligned"
            sig_c = ui.green(sig_label)
        elif mean_z <= 1.0:
            sig_label = "Notable Divergence"
            sig_c = ui.yellow(sig_label)
        else:
            sig_label = "Gut beating inputs" if mean_r > 0 else "Unmodeled friction"
            sig_c = ui.red(sig_label) if mean_r < 0 else ui.magenta(sig_label)
        line3_plain = (
            f"  Signal Check : {mean_r:+.1f} pts (|z|={mean_z:.2f})  ->  {sig_label}"
        )
        line3_col = (
            f"  Signal Check : {ui.bold(f'{mean_r:+.1f} pts')} (|z|={mean_z:.2f})  ->  {sig_c}"
        )
        emit(line3_col, line3_plain)
    else:
        line3_plain = (
            f"  Signal Check : Completeness {res['completeness']:.0f}%  "
            f"(add gut rating to check fit)"
        )
        emit(ui.dim(line3_plain), line3_plain)

    # 12-Character ASCII Bar Meters: Static vs. Live Mix & 4 Core Pillars
    emit("")
    emit(ui.bold("  TIME MIX & CORE PILLARS"), "  TIME MIX & CORE PILLARS")
    emit("  " + "-" * 72)

    mix_bar = ascii_bar(res["w_static_now"] / 100.0, width=12)
    emit(
        f"  Static vs Live ({res['t_total']:4.1f} mo) : {mix_bar}  "
        f"{res['w_static_now']:3.0f}% Static | {res['w_dyadic_now']:3.0f}% Live"
    )
    emit(
        f"    Consensus var share lambda(t) = {res['lambda_var_now']:.1f}% "
        f"(variance share, not weight)"
    )

    pillar_rows = (
        ("Attractiveness / Chem   ", res["pillars"]["attractiveness"]),
        ("Status & Viability Floor", res["pillars"]["status"]),
        ("Warmth & Kindness       ", res["pillars"]["warmth"]),
        ("Intellect & Values      ", res["pillars"]["values"]),
    )
    for label, p_val in pillar_rows:
        if p_val is None:
            emit(f"  {label} : [............]  Skipped")
        else:
            p_bar = ascii_bar(p_val / 10.0, width=12)
            emit(f"  {label} : {p_bar}  {p_val:4.1f} / 10")

    emit("")
    emit(
        f"  Top Lift : {ui.green(res['top_lift'])}",
        f"  Top Lift : {res['top_lift']}",
    )
    drag_c = ui.dim(res["top_drag"]) if res["top_drag"] == "None detected" else ui.yellow(res["top_drag"])
    emit(
        f"  Top Drag : {drag_c}",
        f"  Top Drag : {res['top_drag']}",
    )

    # 1. Context Weights, Exposure Blending & Structural Match
    sep("1. CONTEXT WEIGHTS, TIME DECAY & STRUCTURAL MATCH")
    match_s = f"{res['match_pct']:.1f}%"
    emit(
        f"  Structural Match Alignment Score: {ui.green(ui.bold(match_s))}",
        f"  Structural Match Alignment Score: {match_s}",
    )
    w_a, w_s, w_w, w_i = res["weights"]
    norm_note = (
        f" (norm from {res['raw_weight_sum']:.2f})"
        if abs(res["raw_weight_sum"] - 1.0) > 1e-6
        else " (sum=1.00)"
    )
    emit(
        f"  Weights (A,S,W,I): ({w_a:.3f}, {w_s:.3f}, {w_w:.3f}, {w_i:.3f}){norm_note}"
    )
    emit(
        f"  Initial Blend (t_pre): {res['w_static_init']:.1f}% Profile | "
        f"{res['w_dyadic_init']:.1f}% Live"
    )
    emit(
        f"  Current Blend ({res['t_total']:.1f} mo): {res['w_static_now']:.1f}% Profile | "
        f"{res['w_dyadic_now']:.1f}% Live  (mode={res['decay_mode']})"
    )
    emit(
        f"  Consensus Var Share lambda(t): {res['lambda_var_now']:.1f}% "
        f"(variance share, not attraction wt)"
    )
    emit("  Key Matching Drivers:")
    for reason in res["match_reasons"]:
        for line in _wrap_bullet(reason, prefix="    * ", width=74):
            emit(line)

    # 2. Attraction, Chemistry & Current Satisfaction
    sep("2. EUCLIDEAN PROFILE, CHEMISTRY & CURRENT SATISFACTION")
    stat_attr_s = f"{res['static_attraction']:.2f} / 10"
    dyn_attr_s = f"{res['dynamic_attraction']:.2f} / 10"
    pred_sat_s = f"{res['pred_satisfaction']:.2f} / 10"

    if res["scoring_mode"] == "euclidean":
        emit(
            f"  Euclidean Fit V_Euclid : {res['v_euclid']:.2f} / 10  "
            f"(deficit d_E = {res['d_e']:.3f} SD)"
        )
        emit(f"  Early Standout Halo    : +{res['h_halo']:.2f} pts  (active when t < 1 mo)")
        emit(
            f"  Status Penalty Psi     : -{res['psi_status']:.2f} pts  "
            f"(floor={res['psi_floor']:.2f}, kink={res['psi_kink']:.2f}, dS={res['delta_s']:+.2f})"
        )
        if res["psi_transient_dampened"] and res["psi_kink_raw"] > 0.0:
            emit(
                f"    Note: Transient crossover (3+ crossings) dampened kink "
                f"{res['psi_kink_raw']:.2f} -> {res['psi_kink']:.2f}."
            )
        emit(
            f"  Profile Score C_ij     : {ui.dim(stat_attr_s)}",
            f"  Profile Score C_ij     : {stat_attr_s}",
        )
    else:
        emit(
            f"  Legacy Static (t = 0)  : {ui.dim(stat_attr_s)}",
            f"  Legacy Static (t = 0)  : {stat_attr_s}",
        )

    if res["e_core_status"] == "observed":
        e_core_s = f"{res['e_core']:.2f} / 10"
        emit(
            f"  Chemistry E_core       : {ui.bold(e_core_s)}  (0.45 E_phys + 0.55 E_sex)",
            f"  Chemistry E_core       : {e_core_s}  (0.45 E_phys + 0.55 E_sex)",
        )
    elif res["e_core_status"] == "pre_intimacy_proxy":
        e_core_s = f"{res['e_core']:.2f} / 10"
        emit(
            f"  Chemistry E_core       : {ui.yellow(e_core_s)}  "
            f"(E_phys proxy; +/- 1.0 pt pre-intimacy)",
            f"  Chemistry E_core       : {e_core_s}  "
            f"(E_phys proxy; +/- 1.0 pt pre-intimacy)",
        )
    elif res["e_core_status"] == "sex_only":
        e_core_s = f"{res['e_core']:.2f} / 10"
        emit(
            f"  Chemistry E_core       : {ui.bold(e_core_s)}  (E_sex only; E_phys skipped)",
            f"  Chemistry E_core       : {e_core_s}  (E_sex only; E_phys skipped)",
        )
    else:
        emit(
            f"  Chemistry E_core       : {ui.dim('Skipped')}    (remaining weights re-normalized)",
            "  Chemistry E_core       : Skipped    (remaining weights re-normalized)",
        )

    if res["a_live"] is not None:
        a_live_s = f"{res['a_live']:.2f} / 10"
        emit(
            f"  Live Dyadic D_score    : {ui.dim(a_live_s)}  (5.0 + 2.2*D_ij)",
            f"  Live Dyadic D_score    : {a_live_s}  (5.0 + 2.2*D_ij)",
        )

    pending_flag = (
        "  [+/- 1.0 pt pre-intimacy]"
        if res["e_core_status"] == "pre_intimacy_proxy"
        else ""
    )
    emit(
        f"  Blended Attraction A_ij: {ui.bold(dyn_attr_s)}{ui.yellow(pending_flag)}",
        f"  Blended Attraction A_ij: {dyn_attr_s}{pending_flag}",
    )
    emit(
        f"  Predicted Satisfaction : {ui.bold(pred_sat_s)}{ui.yellow(pending_flag)}",
        f"  Predicted Satisfaction : {pred_sat_s}{pending_flag}",
    )

    # 3. Diagnostic Residuals (Actual - Predicted)
    sep("3. DIAGNOSTIC RESIDUALS (ACTUAL - PREDICTED, N = 1)")
    if res["attr_diag"] is not None or res["sat_diag"] is not None:
        if res["attr_diag"] is not None:
            ad = res["attr_diag"]
            emit(
                f"  Attraction   : {ad['residual']:+.2f} pts (z={ad['z_score']:+.2f}) -> "
                f"{_color_diagnostic(ui, ad)}",
                f"  Attraction   : {ad['residual']:+.2f} pts (z={ad['z_score']:+.2f}) -> "
                f"{ad['status']}",
            )
            emit(
                f"                 Actual {res['actual_attraction']:.2f} vs Pred "
                f"{res['dynamic_attraction']:.2f} (sigma={res['sigma_ref']:.2f})"
            )
        if res["sat_diag"] is not None:
            sd = res["sat_diag"]
            emit(
                f"  Satisfaction : {sd['residual']:+.2f} pts (z={sd['z_score']:+.2f}) -> "
                f"{_color_diagnostic(ui, sd)}",
                f"  Satisfaction : {sd['residual']:+.2f} pts (z={sd['z_score']:+.2f}) -> "
                f"{sd['status']}",
            )
            emit(
                f"                 Actual {res['actual_satisfaction']:.2f} vs Pred "
                f"{res['pred_satisfaction']:.2f} (sigma={res['sigma_ref']:.2f})"
            )
        emit(
            f"  Mean |Resid| : {res['mae']:.2f} pts  "
            f"(<=0.5 SD Aligned | 0.5-1.0 Notable | >1.0 Strong)"
        )
        emit("  Note: N=1 residuals flag divergence; use '--benchmark <file>' for N>=5.")
    else:
        emit("  (Ground-truth actuals skipped; no diagnostic residuals computed.)")

    # 4. Economic Floor & Three-Guardrail Audit
    sep("4. ECONOMIC VIABILITY FLOOR & 3-GUARDRAIL AUDIT")
    emit(
        f"  Male vs 1-Adult Floor : ${res['male_income']:,.0f} / "
        f"${res['single_floor']:,.0f} ({res['single_floor_ratio']:.1f}%)"
    )
    emit(
        f"  Male vs Family Floor  : ${res['male_income']:,.0f} / "
        f"${res['family_floor']:,.0f} ({res['family_floor_ratio']:.1f}%)"
    )
    emit(
        f"  Female Income Share   : {res['female_share']:.1f}%  |  "
        f">50% Crossover Risk: {res['crossover'].upper()}"
    )

    gr = res["guardrails"]
    g1_tag = "MET" if gr["full_time_work"] else "MISSING (+33% annual hazard)"
    g2_tag = "MET" if gr["egalitarian_alignment"] else "MISSING (distress risk)"
    g3_tag = "MET" if gr["domestic_equity"] else "MISSING (2nd-shift risk)"
    emit(f"  Guardrails Active     : {res['guardrail_count']} / 3")
    emit(f"    (a) Full-Time Male Work  : [{g1_tag}]")
    emit(f"    (b) Egalitarian Norms    : [{g2_tag}]")
    emit(f"    (c) 50/50 Domestic Equity: [{g3_tag}]")

    # 5. Structural Friction Tier & Heuristic 10-Year Projections
    sep("5. STRUCTURAL FRICTION TIER & HEURISTIC 10-YEAR PROJECTIONS")
    emit(
        f"  Structural Friction Tier: {_color_tier(ui, res['friction_tier'])}  "
        f"(index = {res['friction_score']:.2f})",
        f"  Structural Friction Tier: {res['friction_tier']}  "
        f"(index = {res['friction_score']:.2f})",
    )
    if res["friction_drivers"]:
        for drv in res["friction_drivers"]:
            for line in _wrap_bullet(drv, prefix="    * ", width=74):
                emit(line)
    else:
        emit("    * No major structural friction flags triggered.")

    emit("")
    emit("  [Note] Heuristic scenario projections bounded by the <=18% baseline")
    emit("         longitudinal R^2 ceiling across 43 longitudinal studies.")
    emit(
        f"         Compounded hazard model: base h0={res['h_0']*100:.2f}%/yr, "
        f"horizon={res['horizon_mode']}."
    )

    a_surv_s = format_band(res["scen_a_surv_band"])
    a_sat_s = format_band(res["scen_a_sat_band"])
    b_surv_s = format_band(res["scen_b_surv_band"])
    b_sat_s = format_band(res["scen_b_sat_band"])
    c_surv_s = format_band(res["scen_c_surv_band"])
    c_sat_s = format_band(res["scen_c_sat_band"])

    emit(f"\n  Scenario A - Single-Earner on Male Income (${res['male_income']:,.0f}):")
    emit(
        f"    10-Yr Survival: {ui.bold(a_surv_s)}  |  High Sat (>=7.5): {ui.bold(a_sat_s)}",
        f"    10-Yr Survival: {a_surv_s}  |  High Sat (>=7.5): {a_sat_s}",
    )

    emit("\n  Scenario B - Female Share >50% Without Resetting Norms/Chores:")
    emit(
        f"    10-Yr Survival: {ui.bold(b_surv_s)}  |  High Sat (>=7.5): {ui.bold(b_sat_s)}",
        f"    10-Yr Survival: {b_surv_s}  |  High Sat (>=7.5): {b_sat_s}",
    )

    emit("\n  Scenario C - Clears Family Floor OR Egalitarian/Domestic Guardrails:")
    if res["scen_c_unemp_retained"]:
        emit("    [Male unemployment hazard RETAINED while employment is unsteady]")
    emit(
        f"    10-Yr Survival: {ui.green(ui.bold(c_surv_s))}  |  High Sat (>=7.5): {ui.green(ui.bold(c_sat_s))}",
        f"    10-Yr Survival: {c_surv_s}  |  High Sat (>=7.5): {c_sat_s}",
    )

    if res["val_boost_preview"] is not None:
        vb = res["val_boost_preview"]
        emit(
            f"\n  Sensitivity (Shared Values {vb['from_val']:.1f} -> {vb['to_val']:.1f}):"
        )
        emit(
            f"    Attraction -> {vb['new_attr']:.2f}/10  |  "
            f"Satisfaction -> {vb['new_sat']:.2f}/10"
        )
        emit(
            f"    Scenario A -> {format_band(vb['new_a_surv_band'])} surv / "
            f"{format_band(vb['new_a_sat_band'])} high sat"
        )
        emit(
            f"    Scenario C -> {format_band(vb['new_c_surv_band'])} surv / "
            f"{format_band(vb['new_c_sat_band'])} high sat"
        )

    # 6. Post-Pairing Qualitative Sustainability Check-In
    sep("6. POST-PAIRING QUALITATIVE SUSTAINABILITY CHECK-IN")
    maint = res["maintenance"]
    emit(
        f"  Overall Status: {maint['overall_status']} "
        f"({maint['assessed_count']}/{maint['total_items']} answered; zero effect at t = 0)"
    )
    for item in maint["items"]:
        if isinstance(item["value"], bool):
            val_disp = "Yes" if item["value"] else "No"
        elif item["value"] is not None:
            val_disp = f"{item['value']:.1f}/10"
        else:
            val_disp = "Skipped"
        for line in _wrap_bullet(
            f"{item['label']}: {val_disp} -> [{item['status']}]",
            prefix="    * ",
            width=74,
        ):
            emit(line)

    # 7. Tailored Action Playbook
    sep("7. TAILORED ACTION PLAYBOOK")
    for idx, rec in enumerate(res["recommendations"], start=1):
        for line in _wrap_bullet(rec, prefix=f"  {idx}. ", width=74):
            emit(line)

    # 8. Empirical Limits & Compact 3-Line Parameter Provenance Summary
    sep("8. EMPIRICAL CEILINGS & PARAMETER PROVENANCE SUMMARY")
    emit("  * Pre-Date Chemistry:   ~0% variance (>100 ML vars); avg beta = 0.04.")
    emit("  * Baseline Trajectory:  <=18% follow-up R^2 across 43 studies (N=11,196).")
    emit("  * Active Relationship:  <=45% quality explained by ongoing repair.")
    emit("  * Cultural Plasticity:  Cohort HR trends (1.70 -> 1.36 -> 1.04-1.05 ns).")
    emit("")
    for p_line in res["provenance"]["summary_lines"]:
        emit(p_line)
    emit("=" * 74)

    return "\n".join(plain_lines) + "\n"


# ---------------------------------------------------------------------------
# 8. CUSTOM .TXT SAVE & FILE OPENER (WINDOWS DOUBLE-CLICK SAFE)
# ---------------------------------------------------------------------------
def get_save_directory():
    """Return the folder where this script lives (fallback: current working dir)."""
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if script_dir and os.path.isdir(script_dir):
            return script_dir
    except Exception:
        pass
    return os.getcwd()


def sanitize_txt_filename(name):
    """Strip forbidden filename characters and ensure a .txt extension."""
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name.strip())
    cleaned = cleaned.rstrip(". ")
    if not cleaned:
        cleaned = "relationship_model_report"
    if not cleaned.lower().endswith(".txt"):
        cleaned += ".txt"
    return cleaned


def open_text_file(filepath):
    """Open a saved .txt file with the operating system's default text viewer."""
    try:
        if os.name == "nt":
            os.startfile(filepath)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", filepath])
        else:
            subprocess.Popen(["xdg-open", filepath])
        return True
    except Exception as exc:
        print(f"  Could not auto-open the file ({exc}), but it is safely saved at:")
        print(f"  {filepath}")
        return False


def offer_save_txt(ui, plain_report):
    """Ask the user if they want to save a custom-named .txt report."""
    save_dir = get_save_directory()
    print("\n" + "-" * 74)
    print(f"  Save Folder: {save_dir}")
    want_save = ask_yes_no("Would you like to save this report as a .txt file?")
    if not want_save:
        return None

    default_name = "relationship_model_report.txt"
    raw_name = input(
        f"  > Enter your desired filename (or press Enter for '{default_name}'): "
    ).strip()
    filename = sanitize_txt_filename(raw_name if raw_name else default_name)
    full_path = os.path.join(save_dir, filename)

    try:
        with open(full_path, "w", encoding="utf-8") as fh:
            fh.write(plain_report)
        if os.path.isfile(full_path):
            size_bytes = os.path.getsize(full_path)
            print(ui.green("\n  [SAVED SUCCESSFULLY]"))
            print(f"  File Location: {full_path}")
            print(f"  File Size:     {size_bytes:,} bytes")
            if ask_yes_no("Would you like to open the saved .txt file right now?"):
                open_text_file(full_path)
            return full_path
        print(ui.red("\n  [WARNING] Save completed, but file verification failed."))
        return None
    except Exception as exc:
        print(ui.red(f"\n  [ERROR] Could not save report: {exc}"))
        return None


# ---------------------------------------------------------------------------
# 9. HARDENED MULTI-RELATIONSHIP BENCHMARKING (CSV / JSON HISTORY, N >= 5)
# ---------------------------------------------------------------------------
MIN_LONGITUDINAL_GAP_DAYS = 14.0
SMALL_SAMPLE_THRESHOLD = 20


def compute_mae_skill_score(
    actuals: list[float],
    predictions: list[float],
    min_n: int = 5,
) -> Optional[dict]:
    """
    Compute MAE Skill Score vs. naive constant sample-mean baseline for N >= min_n,
    plus baseline MAE, model MAE, baseline RMSE, and model RMSE.
    """
    if len(actuals) != len(predictions):
        raise ValueError("actuals and predictions must have the same length.")
    n = len(actuals)
    if n < min_n:
        return None
    y_bar = sum(actuals) / n
    mae_model = sum(abs(y - yhat) for y, yhat in zip(actuals, predictions)) / n
    mae_baseline = sum(abs(y - y_bar) for y in actuals) / n
    rmse_model = math.sqrt(sum((y - yhat) ** 2 for y, yhat in zip(actuals, predictions)) / n)
    rmse_baseline = math.sqrt(sum((y - y_bar) ** 2 for y in actuals) / n)
    if mae_baseline == 0.0:
        skill = 1.0 if mae_model == 0.0 else float("-inf")
    else:
        skill = 1.0 - (mae_model / mae_baseline)
    return {
        "n": n,
        "baseline_mean": round(y_bar, 2),
        "mae_model": round(mae_model, 3),
        "mae_baseline": round(mae_baseline, 3),
        "rmse_model": round(rmse_model, 3),
        "rmse_baseline": round(rmse_baseline, 3),
        "skill_mae": round(skill, 3) if math.isfinite(skill) else skill,
        "small_sample_warning": (min_n <= n < SMALL_SAMPLE_THRESHOLD),
    }


def _pick_float(row: dict, keys: tuple[str, ...]) -> Optional[float]:
    """Extract the first non-empty numeric value matching any key in `keys`."""
    lowered = {str(k).strip().lower(): v for k, v in row.items() if k is not None}
    for key in keys:
        if key not in lowered:
            continue
        val = lowered[key]
        if val is None or val == "":
            continue
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            return float(val)
        parsed = parse_number(str(val))
        if parsed is not None:
            return parsed
    return None


def _pick_str(row: dict, keys: tuple[str, ...]) -> Optional[str]:
    """Extract the first non-empty string value matching any key in `keys`."""
    lowered = {str(k).strip().lower(): v for k, v in row.items() if k is not None}
    for key in keys:
        if key not in lowered:
            continue
        val = lowered[key]
        if val is None:
            continue
        s = str(val).strip()
        if s:
            return s
    return None


def _parse_timestamp(raw: Optional[str]) -> Optional[datetime]:
    """Parse common ISO-8601 date or datetime strings into a naive datetime."""
    if not raw:
        return None
    s = raw.strip()
    if s.endswith("Z"):
        s = s[:-1]
    try:
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is not None:
            dt = dt.replace(tzinfo=None)
        return dt
    except ValueError:
        pass
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def load_benchmark_history(filepath: str) -> list[dict]:
    """
    Load logged relationship records from a .csv or .json history file.
    Optional longitudinal columns: baseline_timestamp, outcome_timestamp.
    """
    ext = os.path.splitext(filepath)[1].lower()
    with open(filepath, "r", encoding="utf-8") as fh:
        if ext == ".json":
            payload = json.load(fh)
            if isinstance(payload, list):
                return [r for r in payload if isinstance(r, dict)]
            if isinstance(payload, dict):
                for list_key in ("entries", "relationships", "records", "rows"):
                    if isinstance(payload.get(list_key), list):
                        return [r for r in payload[list_key] if isinstance(r, dict)]
            raise ValueError(
                "JSON benchmark file must be a list of objects or contain an 'entries' list."
            )
        if ext == ".csv":
            return list(csv.DictReader(fh))
        raise ValueError(f"Unsupported benchmark file format '{ext}' (use .csv or .json).")


def evaluate_benchmark_history(records: list[dict], min_n: int = 5) -> dict:
    """
    Compute MAE Skill Scores, RMSE, longitudinal timestamp audit, and small-sample
    warnings across logged relationship records.
    """
    attr_actuals: list[float] = []
    attr_preds: list[float] = []
    sat_actuals: list[float] = []
    sat_preds: list[float] = []

    paired_rows = 0
    missing_ts_rows = 0
    short_gap_rows = 0
    valid_longitudinal_rows = 0

    for row in records:
        a_act = _pick_float(row, ("actual_attraction", "a_actual"))
        a_pred = _pick_float(row, ("pred_attraction", "dynamic_attraction", "a_dyn", "a_pred", "a_ij"))
        s_act = _pick_float(row, ("actual_satisfaction", "s_actual"))
        s_pred = _pick_float(row, ("pred_satisfaction", "s_pred"))

        has_pair = (a_act is not None and a_pred is not None) or (
            s_act is not None and s_pred is not None
        )
        if a_act is not None and a_pred is not None:
            attr_actuals.append(a_act)
            attr_preds.append(a_pred)
        if s_act is not None and s_pred is not None:
            sat_actuals.append(s_act)
            sat_preds.append(s_pred)

        if has_pair:
            paired_rows += 1
            base_ts = _parse_timestamp(_pick_str(row, ("baseline_timestamp", "baseline_date")))
            out_ts = _parse_timestamp(_pick_str(row, ("outcome_timestamp", "outcome_date")))
            if base_ts is None or out_ts is None:
                missing_ts_rows += 1
            else:
                gap_days = (out_ts - base_ts).total_seconds() / 86400.0
                if gap_days < MIN_LONGITUDINAL_GAP_DAYS:
                    short_gap_rows += 1
                else:
                    valid_longitudinal_rows += 1

    concurrent_halo_warning = (
        paired_rows > 0 and (missing_ts_rows > 0 or short_gap_rows > 0)
    )
    attr_skill = compute_mae_skill_score(attr_actuals, attr_preds, min_n=min_n)
    sat_skill = compute_mae_skill_score(sat_actuals, sat_preds, min_n=min_n)
    small_sample_warning = bool(
        (attr_skill is not None and attr_skill["small_sample_warning"])
        or (sat_skill is not None and sat_skill["small_sample_warning"])
    )

    return {
        "total_rows": len(records),
        "paired_rows": paired_rows,
        "min_n": min_n,
        "missing_ts_rows": missing_ts_rows,
        "short_gap_rows": short_gap_rows,
        "valid_longitudinal_rows": valid_longitudinal_rows,
        "concurrent_halo_warning": concurrent_halo_warning,
        "small_sample_warning": small_sample_warning,
        "attraction_n": len(attr_actuals),
        "satisfaction_n": len(sat_actuals),
        "attraction_skill": attr_skill,
        "satisfaction_skill": sat_skill,
    }


def run_benchmark_mode(ui, filepath: str) -> int:
    """Load a CSV/JSON history file and print multi-relationship benchmark diagnostics."""
    bar = "=" * 74
    print(f"\n{ui.cyan(bar)}")
    print(ui.bold("  MULTI-RELATIONSHIP BENCHMARK (MAE SKILL SCORE & RMSE, N >= 5)"))
    print(ui.cyan(bar))
    print(f"  History File: {filepath}")

    try:
        records = load_benchmark_history(filepath)
        summary = evaluate_benchmark_history(records, min_n=5)
    except Exception as exc:
        print(ui.red(f"  [ERROR] Could not read benchmark file: {exc}"))
        return 1

    print(
        f"  Records Loaded: {summary['total_rows']}  |  "
        f"Valid >=14d Longitudinal Pairs: {summary['valid_longitudinal_rows']}/{summary['paired_rows']}"
    )

    if summary["concurrent_halo_warning"]:
        print(ui.red(ui.bold("\n  [CONCURRENT HALO BIAS WARNING]")))
        print(
            f"  {summary['missing_ts_rows']} paired row(s) missing baseline_timestamp/outcome_timestamp "
            f"and {summary['short_gap_rows']} row(s) separated by < {int(MIN_LONGITUDINAL_GAP_DAYS)} days."
        )
        print(
            "  Rating predictors and outcomes in the same sitting tests mood consistency, "
            "NOT predictive validity."
        )

    if summary["small_sample_warning"]:
        print(ui.yellow(ui.bold("\n  [SMALL-SAMPLE WARNING: 5 <= N < 20]")))
        print(
            "  Wide sampling error applies below N = 20; treat these metrics as exploratory "
            "logging rather than statistical validation."
        )

    print("\n  Formula: Skill_MAE = 1 - (MAE_model / MAE_baseline)  [baseline = sample mean]")
    print("  Guide:   0.00 = same as guessing average | <0 = worse | +0.30 = 30% error cut\n")

    for label, count_key, skill_key in (
        ("Attraction (A_ij)", "attraction_n", "attraction_skill"),
        ("Satisfaction (S_pred)", "satisfaction_n", "satisfaction_skill"),
    ):
        n_obs = summary[count_key]
        stats = summary[skill_key]
        if stats is None:
            print(
                f"  {label}: N = {n_obs} paired cases "
                f"(need at least {summary['min_n']} to compute MAE Skill Score)"
            )
        else:
            skill_val = stats["skill_mae"]
            skill_str = f"{skill_val:+.3f}" if math.isfinite(skill_val) else str(skill_val)
            colored_skill = (
                ui.green(ui.bold(skill_str))
                if math.isfinite(skill_val) and skill_val > 0.0
                else (ui.yellow(skill_str) if skill_val == 0.0 else ui.red(skill_str))
            )
            print(f"  {label} (N = {stats['n']}, sample mean = {stats['baseline_mean']:.2f}):")
            print(
                f"    MAE_model  = {stats['mae_model']:.3f} pts  |  "
                f"MAE_baseline  = {stats['mae_baseline']:.3f} pts  |  "
                f"Skill_MAE = {colored_skill}"
            )
            print(
                f"    RMSE_model = {stats['rmse_model']:.3f} pts  |  "
                f"RMSE_baseline = {stats['rmse_baseline']:.3f} pts"
            )

    print(bar)
    return 0


# ---------------------------------------------------------------------------
# 10. MAIN ENTRY POINT (KEEPS WINDOW OPEN AFTER ENTER)
# ---------------------------------------------------------------------------
def _parse_cli_args(argv: list[str]) -> dict:
    """Minimal zero-dependency CLI flag parser."""
    opts = {
        "use_color": True,
        "benchmark_path": None,
        "show_help": False,
        "show_provenance": False,
        "scoring": "euclidean",
        "decay_mode": "step",
    }
    idx = 0
    while idx < len(argv):
        arg = argv[idx]
        if arg == "--no-color":
            opts["use_color"] = False
        elif arg in ("-h", "--help"):
            opts["show_help"] = True
        elif arg == "--show-provenance":
            opts["show_provenance"] = True
        elif arg == "--benchmark" and idx + 1 < len(argv):
            opts["benchmark_path"] = argv[idx + 1]
            idx += 1
        elif arg.startswith("--benchmark="):
            opts["benchmark_path"] = arg.split("=", 1)[1]
        elif arg == "--scoring" and idx + 1 < len(argv):
            opts["scoring"] = argv[idx + 1].strip().lower()
            idx += 1
        elif arg.startswith("--scoring="):
            opts["scoring"] = arg.split("=", 1)[1].strip().lower()
        elif arg == "--decay-mode" and idx + 1 < len(argv):
            opts["decay_mode"] = argv[idx + 1].strip().lower()
            idx += 1
        elif arg.startswith("--decay-mode="):
            opts["decay_mode"] = arg.split("=", 1)[1].strip().lower()
        idx += 1
    return opts


def main():
    """Run questionnaire, --show-provenance, or --benchmark mode."""
    configure_console_encoding()
    opts = _parse_cli_args(sys.argv[1:])
    ui = TerminalUI(use_color=opts["use_color"])

    if opts["show_help"]:
        print("Evidence-Informed Attraction & Relationship Friction Model (CLI v2)")
        print("Usage:")
        print("  python3 evidence_based_attraction_hypergamy_model_cli.py [OPTIONS]")
        print("")
        print("Options:")
        print("  --scoring euclidean|linear-legacy   Scoring engine (default: euclidean)")
        print("  --decay-mode step|smooth            Time-decay blending mode (default: step)")
        print("  --show-provenance                   Print full parameter provenance registry and exit")
        print("  --benchmark <history.csv|json>      Evaluate MAE Skill Score & RMSE on N >= 5 cases")
        print("                                      (supports baseline_timestamp & outcome_timestamp)")
        print("  --no-color                          Disable ANSI terminal colors")
        print("  -h, --help                          Show this help message")
        return

    if opts["show_provenance"]:
        render_provenance_table(ui)
        return

    if opts["benchmark_path"] is not None:
        sys.exit(run_benchmark_mode(ui, opts["benchmark_path"]))

    answers = collect_answers(ui)

    print("\n" + "=" * 74)
    print(ui.bold(ui.green("  Ready to crunch the numbers.")))
    print("=" * 74)
    input("  Press Enter to compute your results...")

    results = evaluate_model(
        answers,
        scoring=opts["scoring"],
        decay_mode=opts["decay_mode"],
    )
    plain_report = render_results(ui, results)
    saved_path = offer_save_txt(ui, plain_report)

    # Keep the terminal window open even when the user presses Enter
    print("\n" + "=" * 74)
    print("  DONE - This window will STAY OPEN so you can scroll up and read.")
    if saved_path:
        print("  Type 'open' + Enter to open your saved .txt file.")
    print("  Type 'q' + Enter (or click the window X) whenever you are ready to exit.")
    print("=" * 74)

    while True:
        try:
            cmd = input("  [Window open - press Enter to stay, or type 'q' to quit]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
        if cmd in ("q", "quit", "exit"):
            break
        if cmd == "open" and saved_path:
            open_text_file(saved_path)
        else:
            print("  Still open! Scroll up to read your report, or type 'q' + Enter to close.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n  Session cancelled by user.")
    except BrokenPipeError:
        try:
            sys.stdout.close()
        except Exception:
            pass
        sys.exit(0)
    except Exception:
        print("\n" + "=" * 74)
        print("  UNEXPECTED ERROR - Details below:")
        print("=" * 74)
        traceback.print_exc()
        try:
            input("\n  Press Enter to close this window...")
        except Exception:
            pass