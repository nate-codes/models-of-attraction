#!/usr/bin/env python3
"""
Evidence-Informed Male-Male Friendship Longevity & Satisfaction Model (CLI)
===========================================================================
A free, local, zero-dependency Python 3 tool modeling adult male-male
friendship satisfaction, closeness depth, structural drift friction, and
heuristic 7-year / 10-year retention projections using peer-reviewed
friendship science (Hall, Dunbar, Roberts, Mollenhorst, Oswald, Wrzus,
Krems & Conroy-Beam, David-Barrett, Burton-Chellew, Cox).

Key Architecture Highlights:
  1. Asymmetric Weighted Euclidean Friend Value on Standardized Traits
     T = (L, A, H, V): Loyalty/Trust, Activity/Agency, Humor/Low-Ego Ease,
     and Values Alignment (auto-normalized weight rows)
  2. Continuous Friction Penalties Psi_friction: Trust/Discretion Breach Floor,
     One-Way Initiation Asymmetry Kink, and Zero-Sum Status Rivalry Kink
     (zero penalty when rho_comp = 0; pre-status bond dampens rivalry 55%)
  3. Cumulative Hall-Hours Blending (--decay-mode step|smooth) + Separate
     Informational Context-Dependency Share lambda_ctx(H)
  4. Pre-Crisis Safe Brotherhood Depth B_core (B_cam vs. optional B_vuln with
     +/- 0.9 pt uncertainty flag and zero score penalty when untested)
  5. Compounded Annual-Hazard 7-Yr & 10-Yr Projections (Mollenhorst 48% 7-yr
     retention, Roberts-Dunbar activity starvation, David-Barrett club buffer,
     Scenario C trust-breach retention fix) + Qualitative Drift Tiers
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
    "hall_casual_friend_hours": ParameterSpec(
        value=50.0,
        tier="published_estimate",
        source_label="Hall (2018) JSPR",
        note="Approx. cumulative shared hours to move from acquaintance to casual friend.",
    ),
    "hall_friend_hours": ParameterSpec(
        value=90.0,
        tier="published_estimate",
        source_label="Hall (2018) JSPR",
        note="Approx. cumulative shared hours to reach friend status.",
    ),
    "hall_close_friend_hours": ParameterSpec(
        value=200.0,
        tier="published_estimate",
        source_label="Hall (2018) JSPR",
        note="Approx. cumulative shared hours to form a close/best friendship.",
    ),
    "dunbar_support_clique_size": ParameterSpec(
        value=5.0,
        tier="published_estimate",
        source_label="Dunbar (2018) Trends Cogn. Sci.",
        note="Innermost crisis-support clique size (~5 alters including family/partner).",
    ),
    "dunbar_sympathy_group_size": ParameterSpec(
        value=15.0,
        tier="published_estimate",
        source_label="Sutcliffe et al. (2012) / Dunbar (2018)",
        note="Close sympathy group circle size (~15 alters).",
    ),
    "mollenhorst_7yr_network_retention": ParameterSpec(
        value=0.48,
        tier="published_estimate",
        source_label="Mollenhorst, Volker, & Flap (2014) Social Networks",
        note="Share of personal network members remaining in the network over 7 years (~52% turnover).",
    ),
    "mollenhorst_7yr_same_role_retention": ParameterSpec(
        value=0.30,
        tier="published_estimate",
        source_label="Mollenhorst, Volker, & Flap (2014) Social Networks",
        note="Share of confidants/practical helpers holding the same role after 7 years.",
    ),
    "mollenhorst_implied_annual_hazard": ParameterSpec(
        value=0.100,
        tier="published_estimate",
        source_label="Mollenhorst et al. (2014) implied rate",
        note="Implied annual tie-discontinuation hazard from 48% 7-yr retention: 1 - 0.48^(1/7) ~= 0.100/yr.",
    ),
    "hall_2011_male_agency_d": ParameterSpec(
        value=-0.34,
        tier="published_estimate",
        source_label="Hall (2011) JSPR meta-analysis (N=8,825)",
        note="Medium effect favoring males on agency/activity/status friendship expectations.",
    ),
    "hall_2011_communion_d": ParameterSpec(
        value=0.39,
        tier="published_estimate",
        source_label="Hall (2011) JSPR meta-analysis (N=8,825)",
        note="Medium effect favoring females on verbal communion/self-disclosure expectations.",
    ),
    "hall_2011_solidarity_d": ParameterSpec(
        value=0.03,
        tier="published_estimate",
        source_label="Hall (2011) JSPR meta-analysis (N=8,825)",
        note="Near-zero sex difference in solidarity/mutual activities expectations.",
    ),
    "hall_2011_reciprocity_d": ParameterSpec(
        value=0.17,
        tier="published_estimate",
        source_label="Hall (2011) JSPR meta-analysis (N=8,825)",
        note="Small effect favoring females on symmetrical reciprocity/loyalty expectations.",
    ),
    "burton_chellew_romance_slot_loss": ParameterSpec(
        value=1.60,
        tier="published_estimate",
        source_label="Burton-Chellew & Dunbar (2015) Evol. Behav. Sci.",
        note="Under age 36, entering romance displaces ~1.6 non-partner alters (~1 relative + ~0.6 friend).",
    ),
    "cox_2021_men_zero_close_friends": ParameterSpec(
        value=0.15,
        tier="published_estimate",
        source_label="Cox / Survey Center on American Life (2021)",
        note="15% of U.S. men report zero close friends (up from 3% in 1990).",
    ),
    # --- TRANSLATED PROXIES ---
    "zscore_midpoint": ParameterSpec(
        value=5.5,
        tier="translated_proxy",
        source_label="1-10 subjective UX scale mapping",
        note="Midpoint of 1-10 rating scale mapped to z = 0.0 (subjective proxy for peer mean).",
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
    "status_income_log2_slope": ParameterSpec(
        value=1.15,
        tier="translated_proxy",
        source_label="Income-ratio status proxy",
        note="Slope mapping log2(income / 50000) into approximate status z-score when 1-10 status is skipped.",
    ),
    "gamma_smooth_floor": ParameterSpec(
        value=0.25,
        tier="translated_proxy",
        source_label="Continuous Hall-hours blend translation",
        note="Asymptotic initial-fit floor in smooth mode: w_init(H) = 0.25 + 0.75 * 0.5^(H/90).",
    ),
    "gamma_step_acq_base": ParameterSpec(
        value=0.25,
        tier="translated_proxy",
        source_label="Hall (2018) stage-blend mapping",
        note="Starting tested-history weight immediately above H = 0 hrs in step mode.",
    ),
    "gamma_step_acq_span": ParameterSpec(
        value=0.15,
        tier="translated_proxy",
        source_label="Hall (2018) stage-blend mapping",
        note="Linear ramp span from 0.25 to 0.40 across the acquaintance stage (0 < H < 50 hrs).",
    ),
    "gamma_step_casual": ParameterSpec(
        value=0.45,
        tier="translated_proxy",
        source_label="Hall (2018) stage-blend mapping",
        note="Tested-history blend weight in step mode for casual friends (50 <= H < 90 hrs).",
    ),
    "gamma_step_friend": ParameterSpec(
        value=0.60,
        tier="translated_proxy",
        source_label="Hall (2018) stage-blend mapping",
        note="Tested-history blend weight in step mode for friends (90 <= H < 200 hrs).",
    ),
    "gamma_step_close_asymp": ParameterSpec(
        value=0.75,
        tier="translated_proxy",
        source_label="Hall (2018) stage-blend mapping",
        note="Asymptotic tested-history weight for close friendships (H >= 200 hrs).",
    ),
    "gamma_step_close_amp": ParameterSpec(
        value=0.10,
        tier="translated_proxy",
        source_label="Hall (2018) stage-blend mapping",
        note="Exponential ramp amplitude from 0.65 at H = 200 hrs toward 0.75.",
    ),
    "gamma_step_close_scale": ParameterSpec(
        value=200.0,
        tier="translated_proxy",
        source_label="Hall (2018) stage-blend mapping",
        note="Hours scale constant for the close-friend blend ramp above H = 200 hrs.",
    ),
    "context_dep_t0": ParameterSpec(
        value=0.62,
        tier="translated_proxy",
        source_label="Mollenhorst et al. (2014) context proxy",
        note="Initial meeting-context dependency share lambda_ctx(0) = 62% (not attraction/blend weight).",
    ),
    "context_dep_asymptote": ParameterSpec(
        value=0.08,
        tier="translated_proxy",
        source_label="Mollenhorst et al. (2014) context proxy",
        note="Asymptotic context-dependency share floor once a tie transcends its original venue.",
    ),
    "context_dep_scale_hours": ParameterSpec(
        value=110.0,
        tier="translated_proxy",
        source_label="Mollenhorst et al. (2014) context proxy",
        note="Hours decay scale for lambda_ctx(H) = 0.08 + (0.62 - 0.08)*exp(-H/110).",
    ),
    "base_annual_drift_hazard": ParameterSpec(
        value=0.065,
        tier="translated_proxy",
        source_label="Mollenhorst (2014) & Wrzus (2013) anchor",
        note="Baseline annual drift hazard (6.5%/yr) at neutral 5.5/10 pillars, below 10%/yr general network churn.",
    ),
    "close_tier_hazard_log_bonus": ParameterSpec(
        value=-0.22,
        tier="translated_proxy",
        source_label="Wrzus et al. (2013) Psychol. Bull.",
        note="Log-hazard inertia bonus once cumulative hours clear >= 200 hrs (close ties resist churn).",
    ),
    "activity_starvation_hazard_mult": ParameterSpec(
        value=1.38,
        tier="translated_proxy",
        source_label="Roberts & Dunbar (2011, 2015)",
        note="Annual drift multiplier when male ties drop to text/talk-only with no recurring ritual.",
    ),
    "activity_starvation_sat_drag": ParameterSpec(
        value=-0.65,
        tier="translated_proxy",
        source_label="Roberts & Dunbar (2011, 2015)",
        note="Satisfaction drag when male friendships lack recurring shared shoulder-to-shoulder activity.",
    ),
    "club_group_buffer_hazard_mult": ParameterSpec(
        value=0.78,
        tier="translated_proxy",
        source_label="David-Barrett et al. (2015) PLOS ONE",
        note="Protective drift multiplier when friendship sits inside a >=3-person crew, club, or team.",
    ),
    "geo_distance_hazard_mult": ParameterSpec(
        value=1.30,
        tier="translated_proxy",
        source_label="Mollenhorst et al. (2014) Social Networks",
        note="Annual drift multiplier when >50 mi apart without scheduled in-person/online anchors.",
    ),
    "geo_distance_sat_drag": ParameterSpec(
        value=-0.45,
        tier="translated_proxy",
        source_label="Mollenhorst et al. (2014) Social Networks",
        note="Satisfaction drag for long-distance (>50 mi) ties lacking reliable visit/co-play schedules.",
    ),
    "dyadic_withdrawal_hazard_mult": ParameterSpec(
        value=1.20,
        tier="translated_proxy",
        source_label="Burton-Chellew & Dunbar (2015) / Wrzus (2013)",
        note="Annual drift multiplier in Scenario B when new romance/marriage squeezes hangout bandwidth.",
    ),
    "young_kids_crunch_hazard_mult": ParameterSpec(
        value=1.18,
        tier="translated_proxy",
        source_label="Wrzus et al. (2013) Psychol. Bull.",
        note="Annual drift multiplier in Scenario B during early-parenthood bandwidth squeeze (kids < 6).",
    ),
    "partner_veto_hazard_mult": ParameterSpec(
        value=1.45,
        tier="translated_proxy",
        source_label="Romantic-network interference proxy",
        note="Annual drift multiplier when a spouse or romantic partner actively resents/blocks the friendship.",
    ),
    "partner_veto_sat_drag": ParameterSpec(
        value=-0.90,
        tier="translated_proxy",
        source_label="Romantic-network interference proxy",
        note="Satisfaction drag when a spouse or romantic partner is hostile toward the friendship.",
    ),
    "partner_crunch_sat_drag": ParameterSpec(
        value=-0.30,
        tier="translated_proxy",
        source_label="Wrzus et al. (2013) bandwidth proxy",
        note="Modest satisfaction drag when life-stage divergence or young kids compress time without ritual.",
    ),
    "money_friction_sat_drag": ParameterSpec(
        value=-0.55,
        tier="translated_proxy",
        source_label="Reciprocity norm tension proxy",
        note="Satisfaction drag from unpaid loans, freeloading, or awkward spending-bracket mismatches.",
    ),
    "scenario_c_ritual_hazard_mult": ParameterSpec(
        value=0.72,
        tier="translated_proxy",
        source_label="Ritual + group buffer protective proxy",
        note="Scenario C annual hazard multiplier with ritual/balance/club guardrails (never erases trust breach).",
    ),
    # --- HEURISTIC PRIORS ---
    "weights_activity": ParameterSpec(
        value=(0.20, 0.42, 0.28, 0.10),
        tier="heuristic_prior",
        source_label="Male friendship weight matrix (ACTIVITY)",
        note="Raw (L, A, H, V) weights for situational/hobby buddy ties (auto-normalized to 1.00).",
    ),
    "weights_core_early": ParameterSpec(
        value=(0.28, 0.30, 0.24, 0.18),
        tier="heuristic_prior",
        source_label="Male friendship weight matrix (CORE < 50h)",
        note="Raw (L, A, H, V) weights for early inner-circle ties under 50 hrs (auto-normalized).",
    ),
    "weights_core_established": ParameterSpec(
        value=(0.38, 0.24, 0.20, 0.18),
        tier="heuristic_prior",
        source_label="Male friendship weight matrix (CORE >= 50h)",
        note="Raw (L, A, H, V) weights for established inner-circle ties >= 50 hrs (auto-normalized).",
    ),
    "ideal_pl_intercept": ParameterSpec(
        value=1.40,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Loyalty/trustworthiness ideal intercept in P_L = 1.40 + 0.20*L_i.",
    ),
    "ideal_pl_slope": ParameterSpec(
        value=0.20,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Self-loyalty slope in P_L = 1.40 + 0.20*L_i.",
    ),
    "ideal_pa_core_intercept": ParameterSpec(
        value=0.90,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Core-context agency/activity ideal intercept in P_A = 0.90 + 0.35*A_i.",
    ),
    "ideal_pa_core_slope": ParameterSpec(
        value=0.35,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Core-context self-agency slope in P_A = 0.90 + 0.35*A_i.",
    ),
    "ideal_pa_act_intercept": ParameterSpec(
        value=1.20,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Activity-context agency ideal intercept in P_A = 1.20 + 0.30*A_i.",
    ),
    "ideal_pa_act_slope": ParameterSpec(
        value=0.30,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Activity-context self-agency slope in P_A = 1.20 + 0.30*A_i.",
    ),
    "ideal_ph": ParameterSpec(
        value=1.25,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Humor/banter/low-ego ease ideal P_H = 1.25.",
    ),
    "euclidean_scale": ParameterSpec(
        value=2.50,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Deficit slope in V_Euclid = max(0, 10 - 2.50*d_E).",
    ),
    "early_halo_scale": ParameterSpec(
        value=0.40,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Early standout halo slope for H_eff < 50 hrs above +1.0 SD.",
    ),
    "early_halo_threshold": ParameterSpec(
        value=1.00,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Standardized trait threshold (+1.0 SD) activating early standout halo.",
    ),
    "early_halo_cutoff_hours": ParameterSpec(
        value=50.0,
        tier="heuristic_prior",
        source_label="Euclidean friendship specification",
        note="Cumulative hours cutoff (< 50 hrs) for standout trait halo.",
    ),
    "shared_ordeal_halo_bonus": ParameterSpec(
        value=0.35,
        tier="heuristic_prior",
        source_label="Crucible bonding heuristic",
        note="Bonus pts in H_halo for shared ordeal/crucible when H_eff < 90 hrs.",
    ),
    "psi_trust_floor_mult": ParameterSpec(
        value=2.10,
        tier="heuristic_prior",
        source_label="Alliance friction Psi_friction",
        note="Core trust/discretion breach floor penalty when betrayal_flag=True or L_j < -1.0.",
    ),
    "psi_trust_l_cutoff": ParameterSpec(
        value=-1.00,
        tier="heuristic_prior",
        source_label="Alliance friction Psi_friction",
        note="Friend loyalty z-score threshold (L_j < -1.0) activating trust floor penalty.",
    ),
    "psi_trust_activity_dampen": ParameterSpec(
        value=0.50,
        tier="heuristic_prior",
        source_label="Alliance friction Psi_friction",
        note="Context multiplier dampening trust breach penalty in casual ACTIVITY buddy ties.",
    ),
    "psi_asym_slope": ParameterSpec(
        value=3.20,
        tier="heuristic_prior",
        source_label="Alliance friction Psi_friction",
        note="One-way initiation kink slope: 3.20 * max(0, b_init - b_0).",
    ),
    "psi_asym_core_deadzone": ParameterSpec(
        value=0.65,
        tier="heuristic_prior",
        source_label="Alliance friction Psi_friction",
        note="Initiation-share deadzone (65%) in CORE friendships before asymmetry kink activates.",
    ),
    "psi_asym_act_deadzone": ParameterSpec(
        value=0.75,
        tier="heuristic_prior",
        source_label="Alliance friction Psi_friction",
        note="Initiation-share deadzone (75%) in ACTIVITY buddy ties before asymmetry kink activates.",
    ),
    "init_fatigue_sat_slope": ParameterSpec(
        value=-1.80,
        tier="heuristic_prior",
        source_label="One-way effort fatigue prior",
        note="Satisfaction drag per unit of initiation share above 0.65.",
    ),
    "init_asym_hazard_slope": ParameterSpec(
        value=1.20,
        tier="heuristic_prior",
        source_label="One-way effort drift hazard prior",
        note="Annual hazard slope in 1 + 1.20 * max(0, b_init - 0.70).",
    ),
    "init_asym_hazard_deadzone": ParameterSpec(
        value=0.70,
        tier="heuristic_prior",
        source_label="One-way effort drift hazard prior",
        note="Initiation share (70%) above which annual drift hazard rises continuously.",
    ),
    "psi_envy_slope": ParameterSpec(
        value=0.90,
        tier="heuristic_prior",
        source_label="Alliance friction Psi_friction",
        note="Zero-sum rivalry kink slope: 0.90*rho_comp*m_bond*(0.60 + max(0, |dS| - 0.50)).",
    ),
    "psi_envy_base": ParameterSpec(
        value=0.60,
        tier="heuristic_prior",
        source_label="Alliance friction Psi_friction",
        note="Baseline rivalry cost even at small status gaps when rho_comp > 0.",
    ),
    "psi_envy_gap_deadzone": ParameterSpec(
        value=0.50,
        tier="heuristic_prior",
        source_label="Alliance friction Psi_friction",
        note="Status z-score gap (0.50 SD) above which rivalry tension amplifies linearly.",
    ),
    "psi_pre_status_bond_mult": ParameterSpec(
        value=0.45,
        tier="heuristic_prior",
        source_label="Alliance friction Psi_friction",
        note="Dampening multiplier (55% reduction) on rivalry kink when bond predates status gap (B0=1).",
    ),
    "trust_breach_hazard_mult": ParameterSpec(
        value=1.65,
        tier="heuristic_prior",
        source_label="Trust-breach hazard prior",
        note="Annual dissolution hazard multiplier for unresolved betrayal / L_j < -1.0 (retained in Scen C).",
    ),
    "rivalry_high_hazard_mult": ParameterSpec(
        value=1.25,
        tier="heuristic_prior",
        source_label="Status-rivalry hazard prior",
        note="Annual drift hazard multiplier when psi_envy >= 0.60.",
    ),
    "b_core_cam_weight": ParameterSpec(
        value=0.50,
        tier="heuristic_prior",
        source_label="Brotherhood chemistry composite prior",
        note="Weight of everyday camaraderie (B_cam) inside B_core when crisis depth is observed.",
    ),
    "b_core_vuln_weight": ParameterSpec(
        value=0.50,
        tier="heuristic_prior",
        source_label="Brotherhood chemistry composite prior",
        note="Weight of crisis-tested vulnerability (B_vuln) inside B_core when observed.",
    ),
    "pre_crisis_uncertainty_pts": ParameterSpec(
        value=0.90,
        tier="heuristic_prior",
        source_label="Pre-crisis uncertainty flag",
        note="Provisional +/- 0.9 pt uncertainty band flagged when B_vuln is skipped.",
    ),
    "d_ij_weights": ParameterSpec(
        value=(0.45, 0.40, 0.15),
        tier="heuristic_prior",
        source_label="Tested-history composite prior",
        note="Weights of (z(B_core), z(M_core), z(V_align)) inside live dyadic score D_ij.",
    ),
    "d_score_intercept": ParameterSpec(
        value=5.00,
        tier="heuristic_prior",
        source_label="Tested-history D_score prior",
        note="Intercept in D_score = clamp(5.0 + 2.2*D_ij, 0, 10).",
    ),
    "d_score_slope": ParameterSpec(
        value=2.20,
        tier="heuristic_prior",
        source_label="Tested-history D_score prior",
        note="Slope in D_score = clamp(5.0 + 2.2*D_ij, 0, 10).",
    ),
    "s_base_weights": ParameterSpec(
        value=(0.35, 0.25, 0.15, 0.15, 0.10),
        tier="heuristic_prior",
        source_label="Orthogonal satisfaction prior",
        note="Base satisfaction weights across (M_core, B_core, H_ease, V_align, C_ij); re-normalized if skipped.",
    ),
    "sigma_ref": ParameterSpec(
        value=1.60,
        tier="heuristic_prior",
        source_label="10-pt rating SD benchmark prior",
        note="Reference SD (1.6 pts on 1-10 scale) for N=1 diagnostic residuals (Actual - Pred)/1.6.",
    ),
    "p0_mcore_log_hazard_slope": ParameterSpec(
        value=-0.16,
        tier="heuristic_prior",
        source_label="Compounded drift anchor prior",
        note="Log-hazard slope per point of equal-weighted M_core above 5.5 (no sub-item double-counting).",
    ),
    "p0_valign_log_hazard_slope": ParameterSpec(
        value=-0.09,
        tier="heuristic_prior",
        source_label="Compounded drift anchor prior",
        note="Log-hazard slope per point of V_align above 5.5 in baseline annual drift hazard h_0.",
    ),
    "q0_sat_logit_anchor": ParameterSpec(
        value=0.00,
        tier="heuristic_prior",
        source_label="High-satisfaction log-odds anchor Q_0",
        note="Neutral log-odds intercept for 10-yr high-satisfaction (>=7.5/10) projection at 5.5/10 pillars.",
    ),
    "q0_pillar_weights": ParameterSpec(
        value=(0.38, 0.24, 0.22, 0.14),
        tier="heuristic_prior",
        source_label="Orthogonal Q_0 log-odds prior",
        note="Log-odds slopes per point above 5.5 across orthogonal (M_core, B_core, V_align, C_ij).",
    ),
    "q0_logit_act_starve": ParameterSpec(
        value=-0.45,
        tier="heuristic_prior",
        source_label="Q_0 activity-starvation prior",
        note="Log-odds adjustment when male friendship lacks recurring shared activity.",
    ),
    "q0_logit_geo_dist": ParameterSpec(
        value=-0.30,
        tier="heuristic_prior",
        source_label="Q_0 geographic distance prior",
        note="Log-odds adjustment for >50 mi distance without visit/co-play schedule.",
    ),
    "q0_logit_partner_veto": ParameterSpec(
        value=-0.75,
        tier="heuristic_prior",
        source_label="Q_0 partner-interference prior",
        note="Log-odds adjustment when a spouse/partner resents or blocks the friendship.",
    ),
    "q0_logit_trust_breach": ParameterSpec(
        value=-0.95,
        tier="heuristic_prior",
        source_label="Q_0 trust-breach prior",
        note="Log-odds adjustment for betrayal / L_j < -1.0 (strictly retained in Scenario C).",
    ),
    "q0_logit_guard_missing": ParameterSpec(
        value=-0.35,
        tier="heuristic_prior",
        source_label="Q_0 guardrail prior",
        note="Log-odds penalty per missing maintenance anchor (ritual, balanced effort, club/partner).",
    ),
    "q0_logit_scen_b_squeeze": ParameterSpec(
        value=-0.40,
        tier="heuristic_prior",
        source_label="Q_0 Scenario B bandwidth-squeeze prior",
        note="Log-odds adjustment in Scenario B under unbuffered romance/kids transition squeeze.",
    ),
    "q0_logit_scen_c_lift": ParameterSpec(
        value=0.60,
        tier="heuristic_prior",
        source_label="Q_0 Scenario C protective prior",
        note="Log-odds lift when recurring ritual + balanced effort + club/partner guardrails hold.",
    ),
    "legacy_half_life_hours": ParameterSpec(
        value=90.0,
        tier="heuristic_prior",
        source_label="Linear-legacy comparison mode",
        note="Legacy half-life hours preserved only when --scoring linear-legacy is requested.",
    ),
    "legacy_static_floor": ParameterSpec(
        value=0.25,
        tier="heuristic_prior",
        source_label="Linear-legacy comparison mode",
        note="Legacy initial-fit floor preserved only when --scoring linear-legacy is requested.",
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
    return {"total": total, "counts": counts, "summary_lines": lines}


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
        return bool(kernel32.SetConsoleMode(handle, mode.value | 0x0004))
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
# 3. INPUT SCHEMA & ZERO-FRICTION HELPERS
# ---------------------------------------------------------------------------
ALL_INPUT_KEYS = (
    # Section 1: Context, demographics & core trait profile (L, A, H, V)
    "friendship_context",
    "origin_channel",
    "user_age",
    "friend_age",
    "user_loyalty",
    "friend_loyalty",
    "user_agency",
    "friend_agency",
    "friend_humor",
    "values_alignment",
    # Section 2: Cumulative hours, cadence & structural anchors
    "months_known",
    "shared_hours_total",
    "monthly_hours_together",
    "interaction_mode",
    "recurring_ritual",
    "group_club_anchor",
    "shared_ordeal",
    # Section 3: Geography, life transitions & alliance friction moderators
    "geographic_distance",
    "annual_inperson_visits",
    "life_stage_gap",
    "young_children_crunch",
    "partner_support",
    "initiation_share",
    "status_rivalry",
    "user_status",
    "friend_status",
    "user_income",
    "friend_income",
    "pre_status_bond",
    "money_friction",
    "betrayal_flag",
    # Section 4: Active maintenance, brotherhood depth & optional actuals
    "maint_reciprocity",
    "maint_support",
    "maint_repair",
    "bond_camaraderie",
    "bond_vulnerability",
    "actual_bond",
    "actual_satisfaction",
    # Optional post-formation qualitative sustainability check-in
    "checkin_shared_doing",
    "checkin_crisis_safety",
    "checkin_partner_bridge",
)


def clamp(x: float, lo: float, hi: float) -> float:
    """Clamp numeric value into [lo, hi]."""
    return max(lo, min(hi, x))


def parse_number(raw):
    """Extract a float from freeform input like '$80,000', '80k', or '7.5'."""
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
    """Prompt for one numbered choice; pressing Enter skips cleanly with None."""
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
# 4. INTERACTIVE QUESTIONNAIRE (ALL QUESTIONS SKIPPABLE)
# ---------------------------------------------------------------------------
def collect_answers(ui):
    """Walk the user through all male-friendship inputs; every item is skippable."""
    data = {k: None for k in ALL_INPUT_KEYS}

    print("\n" + "=" * 74)
    print(ui.bold("  MALE-MALE FRIENDSHIP LONGEVITY & SATISFACTION MODEL (CLI)"))
    print("=" * 74)
    print("  Press Enter on ANY question to skip it without errors.")
    print("  Skipped items are tracked in Data Completeness % and safely defaulted.\n")

    # --- SECTION 1 ---
    print_section(
        ui,
        1,
        "CONTEXT, DEMOGRAPHICS & TRAIT PROFILE (L, A, H, V)",
        "Captures friendship tier, origin venue, loyalty, agency, humor, and values.",
    )
    data["friendship_context"] = ask_choice(
        "Friendship type",
        [
            ("CORE", "Inner-circle / close friend candidate (CORE)"),
            ("ACTIVITY", "Situational / hobby / sports buddy (ACTIVITY)"),
        ],
        hint="Default if skipped: CORE (flagged in Data Completeness %)",
    )
    data["origin_channel"] = ask_choice(
        "How did you originally meet?",
        [
            ("school_college", "School / college / university"),
            ("work_career", "Work / career / business"),
            ("hobby_sport_club", "Hobby, gym, sport, or club"),
            ("childhood_neighborhood", "Childhood / neighborhood / hometown"),
            ("mutual_friends", "Introduced through mutual friends"),
            ("online_gaming", "Online / gaming / community"),
        ],
    )
    data["user_age"] = ask_float("Your age (years)", 18, 99)
    data["friend_age"] = ask_float("Friend's age (years)", 18, 99)
    data["user_loyalty"] = ask_float("Your loyalty / follow-through (1-10; 5.5 = average)", 1, 10)
    data["friend_loyalty"] = ask_float("Friend's loyalty, discretion & keeping word (1-10)", 1, 10)
    data["user_agency"] = ask_float("Your drive / activity energy / competence (1-10)", 1, 10)
    data["friend_agency"] = ask_float("Friend's drive / activity energy / competence (1-10)", 1, 10)
    data["friend_humor"] = ask_float("Humor, banter & low-ego ease together (1-10)", 1, 10)
    data["values_alignment"] = ask_float("Shared values, ethics & worldview alignment (1-10)", 1, 10)

    # --- SECTION 2 ---
    print_section(
        ui,
        2,
        "CUMULATIVE HOURS, CADENCE & STRUCTURAL ANCHORS",
        "Maps Hall (2018) hour milestones (50h / 90h / 200h) and club/ritual buffers.",
    )
    data["months_known"] = ask_float("Months you have known each other", 0, 840)
    data["shared_hours_total"] = ask_float(
        "Estimated total cumulative shared hours together (0-10000)",
        0,
        10000,
        hint="Optional; derived from months * monthly hours if skipped",
    )
    data["monthly_hours_together"] = ask_float(
        "Current average hours/month in active interaction (0-200)",
        0,
        200,
    )
    data["interaction_mode"] = ask_choice(
        "Primary way you interact right now",
        [
            ("shared_activity", "Shoulder-to-shoulder doing (sports, projects, gym, gaming)"),
            ("mixed", "Mix of shared activities and direct conversation"),
            ("talk_text_only", "Mostly texts, memes, or sporadic phone calls"),
        ],
    )
    data["recurring_ritual"] = ask_yes_no(
        "Do you have a scheduled recurring anchor (weekly gym/game, monthly meal, annual trip)?"
    )
    data["group_club_anchor"] = ask_yes_no(
        "Are you part of a shared crew, club, team, or group chat of >=3 regulars?"
    )
    data["shared_ordeal"] = ask_yes_no(
        "Did you go through a formative crucible together (roommates, team, deployment, startup, crisis)?"
    )

    # --- SECTION 3 ---
    print_section(
        ui,
        3,
        "GEOGRAPHY, LIFE TRANSITIONS & FRICTION MODERATORS",
        "Evaluates distance, romance/kids squeezes, initiation balance, and status rivalry.",
    )
    data["geographic_distance"] = ask_choice(
        "How far apart do you live?",
        [
            ("local", "Local (<15 mi; easy weeknight meetup)"),
            ("metro", "Same metro area (15-50 mi)"),
            ("long_distance", "Long distance (>50 mi / flight)"),
        ],
    )
    data["annual_inperson_visits"] = ask_yes_no(
        "If long-distance, do you keep scheduled annual visits or regular online co-play?"
    )
    data["life_stage_gap"] = ask_choice(
        "Life-stage schedule alignment",
        [
            ("aligned", "Aligned (similar partner/family schedule)"),
            ("moderate", "Moderate gap (one partnered or busier career)"),
            ("divergent", "Divergent (e.g. single nightlife vs. newborn parent)"),
        ],
    )
    data["young_children_crunch"] = ask_yes_no(
        "Is either of you currently parenting young children (under age 6)?"
    )
    data["partner_support"] = ask_choice(
        "How do spouses / romantic partners treat this friendship?",
        [
            ("supportive", "Supportive (actively welcome & encourage time together)"),
            ("neutral", "Neutral / single / independent"),
            ("hostile", "Hostile / resentful (discourages or blocks hangouts)"),
        ],
    )
    data["initiation_share"] = ask_float(
        "Share of plans/texts YOU initiate (0.0-1.0; 0.50 = balanced)",
        0.0,
        1.0,
        hint="Default if skipped: 0.50 (balanced reciprocity)",
    )
    data["status_rivalry"] = ask_float(
        "Zero-sum status rivalry / one-upmanship rho_comp (0.0 = none, 1.0 = constant envy)",
        0.0,
        1.0,
        hint="Default if skipped: 0.15; 0.0 yields exactly zero rivalry penalty",
    )
    data["user_status"] = ask_float("Your career/financial standing (1-10, optional)", 1, 10)
    data["friend_status"] = ask_float("Friend's career/financial standing (1-10, optional)", 1, 10)
    data["user_income"] = ask_float("Your annual gross income USD (optional)", 0, 10000000)
    data["friend_income"] = ask_float("Friend's annual gross income USD (optional)", 0, 10000000)
    data["pre_status_bond"] = ask_yes_no(
        "Were you already close friends BEFORE any major career/income gap emerged (B0 = 1)?"
    )
    data["money_friction"] = ask_yes_no(
        "Is there unpaid debt, freeloading, or awkward spending-bracket tension?"
    )
    data["betrayal_flag"] = ask_yes_no(
        "Has there been an unresolved breach of trust, betrayal, or broken confidence?"
    )

    # --- SECTION 4 ---
    print_section(
        ui,
        4,
        "ACTIVE MAINTENANCE, BROTHERHOOD DEPTH & CHECK-IN",
        "Measures Oswald (2004) upkeep, B_core (optional crisis depth), and gut checks.",
    )
    data["maint_reciprocity"] = ask_float("Plan follow-through & reliability (1-10)", 1, 10)
    data["maint_support"] = ask_float("Genuine support & celebrating wins without envy (1-10)", 1, 10)
    data["maint_repair"] = ask_float("Low-drama conflict repair & picking right back up (1-10)", 1, 10)
    data["bond_camaraderie"] = ask_float(
        "Everyday camaraderie, banter & energy lift B_cam (1-10)", 1, 10
    )
    data["bond_vulnerability"] = ask_float(
        "Emotional honesty & crisis-testedness B_vuln (1-10, optional)",
        1,
        10,
        hint="Leave blank if not crisis-tested yet (flags +/- 0.9 pt uncertainty, zero penalty)",
    )
    data["actual_bond"] = ask_float(
        "[Optional Gut Check] Your ACTUAL overall closeness / bond right now (1-10)", 1, 10
    )
    data["actual_satisfaction"] = ask_float(
        "[Optional Gut Check] Your ACTUAL friendship satisfaction right now (1-10)", 1, 10
    )
    data["checkin_shared_doing"] = ask_float(
        "[Optional Check-In] Active shared experiences vs. passive memes (1-10)", 1, 10
    )
    data["checkin_crisis_safety"] = ask_float(
        "[Optional Check-In] Safety to drop the 'all good' mask under stress (1-10)", 1, 10
    )
    data["checkin_partner_bridge"] = ask_yes_no(
        "[Optional Check-In] Mutual goodwill with spouses/partners or core friend crew?"
    )

    return data


# ---------------------------------------------------------------------------
# 5. CORE MATHEMATICAL ENGINE (EUCLIDEAN + OPTIONAL LINEAR-LEGACY MODE)
# ---------------------------------------------------------------------------
SIGMA_REF = P("sigma_ref")


def to_zscore(x_1_to_10: float) -> float:
    """
    Map an intuitive 1-10 subjective rating onto [-3, +3]:
        z = clamp((x - 5.5) / 1.5, -3.0, +3.0)
    """
    return clamp(
        (float(x_1_to_10) - P("zscore_midpoint")) / P("zscore_scale"),
        -P("zscore_clip"),
        P("zscore_clip"),
    )


def income_to_zscore(income_usd: float, baseline_usd: float = 50000.0) -> float:
    """Map gross annual income relative to $50k median into approximate status z-score."""
    if income_usd <= 0.0 or baseline_usd <= 0.0:
        return -2.0
    return clamp(
        math.log2(income_usd / baseline_usd) * P("status_income_log2_slope"),
        -2.5,
        P("zscore_clip"),
    )


def weighted_mean(terms: list[tuple[Optional[float], float]]) -> Optional[float]:
    """Smoothly re-weights skipped (None) inputs without dragging scores down."""
    valid = [(val, w) for val, w in terms if val is not None]
    if not valid:
        return None
    total_w = sum(w for _, w in valid)
    if total_w <= 0.0:
        return None
    return sum(val * w for val, w in valid) / total_w


def normalize_weight_tuple(raw: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    """Normalize any 4-element raw weight tuple so its entries sum to exactly 1.0."""
    total = sum(raw)
    if total <= 0.0:
        return (0.25, 0.25, 0.25, 0.25)
    return (raw[0] / total, raw[1] / total, raw[2] / total, raw[3] / total)


def get_raw_weight_row(ctx: str, h_eff: float) -> tuple[float, float, float, float]:
    """Return raw (w_L, w_A, w_H, w_V) tuple from PARAMETERS."""
    c_norm = "ACTIVITY" if str(ctx).upper() == "ACTIVITY" else "CORE"
    if c_norm == "ACTIVITY":
        return P("weights_activity")
    if h_eff < P("hall_casual_friend_hours"):
        return P("weights_core_early")
    return P("weights_core_established")


def get_normalized_weights(ctx: str, h_eff: float) -> tuple[float, float, float, float]:
    """Return normalized (w_L, w_A, w_H, w_V) guaranteed to sum to 1.0."""
    return normalize_weight_tuple(get_raw_weight_row(ctx, h_eff))


def classify_hall_tier(h_eff: float) -> str:
    """Classify cumulative shared hours into Hall (2018) friendship tiers."""
    h = max(0.0, float(h_eff))
    if h < P("hall_casual_friend_hours"):
        return "Acquaintance (<50h)"
    if h < P("hall_friend_hours"):
        return "Casual (50-89h)"
    if h < P("hall_close_friend_hours"):
        return "Friend (90-199h)"
    return "Close Friend (200h+)"


def compute_ideals(
    ctx: str,
    l_i: float,
    a_i: float,
    v_i: float,
) -> tuple[float, float, float, float]:
    """Compute context-specific ideal vector (P_L, P_A, P_H, P_V)."""
    c_norm = "ACTIVITY" if str(ctx).upper() == "ACTIVITY" else "CORE"
    p_l = P("ideal_pl_intercept") + P("ideal_pl_slope") * l_i
    if c_norm == "ACTIVITY":
        p_a = P("ideal_pa_act_intercept") + P("ideal_pa_act_slope") * a_i
    else:
        p_a = P("ideal_pa_core_intercept") + P("ideal_pa_core_slope") * a_i
    p_h = P("ideal_ph")
    p_v = v_i
    return (p_l, p_a, p_h, p_v)


def compute_psi_friction(
    ctx: str,
    l_j: float,
    betrayal_flag: bool,
    initiation_share: float,
    status_rivalry: float,
    s_i: float,
    s_j: float,
    pre_status_bond: int = 0,
) -> dict:
    """
    Continuous friendship friction penalties Psi_friction:
      1. Trust/discretion breach floor (halved in casual ACTIVITY ties)
      2. One-way initiation asymmetry kink (deadzone 0.65 CORE / 0.75 ACTIVITY)
      3. Zero-sum status rivalry kink (strictly 0 when status_rivalry == 0;
         dampened 55% when bond predates the status gap, B0 = 1)
    """
    c_norm = "ACTIVITY" if str(ctx).upper() == "ACTIVITY" else "CORE"
    b_init = clamp(float(initiation_share), 0.0, 1.0)
    rho_comp = clamp(float(status_rivalry), 0.0, 1.0)
    b0 = 1 if int(pre_status_bond) else 0
    delta_s = s_j - s_i

    trust_breach = bool(betrayal_flag) or (l_j < P("psi_trust_l_cutoff"))
    if trust_breach:
        damp = P("psi_trust_activity_dampen") if c_norm == "ACTIVITY" else 1.0
        psi_trust = P("psi_trust_floor_mult") * damp
    else:
        psi_trust = 0.0

    deadzone = P("psi_asym_act_deadzone") if c_norm == "ACTIVITY" else P("psi_asym_core_deadzone")
    psi_asym = P("psi_asym_slope") * max(0.0, b_init - deadzone)

    m_bond = P("psi_pre_status_bond_mult") if b0 == 1 else 1.0
    if rho_comp <= 0.0:
        psi_envy = 0.0
    else:
        psi_envy = (
            P("psi_envy_slope")
            * rho_comp
            * m_bond
            * (P("psi_envy_base") + max(0.0, abs(delta_s) - P("psi_envy_gap_deadzone")))
        )

    return {
        "trust_breach": trust_breach,
        "psi_trust": psi_trust,
        "psi_asym": psi_asym,
        "psi_envy": psi_envy,
        "delta_s": delta_s,
        "m_bond": m_bond,
        "total": psi_trust + psi_asym + psi_envy,
    }


def compute_gamma(h_eff: float, decay_mode: str = "step") -> float:
    """
    Tested-history blending weight gamma(H_eff) in [0, 1].
      - step: 0 at H=0; ramps across Hall's 50h/90h/200h milestones.
      - smooth: w_init(H) = 0.25 + 0.75 * 0.5**(H / 90.0), gamma = 1 - w_init.
    """
    h = max(0.0, float(h_eff))
    if decay_mode == "smooth":
        w_init = P("gamma_smooth_floor") + (1.0 - P("gamma_smooth_floor")) * (
            0.5 ** (h / P("hall_friend_hours"))
        )
        return clamp(1.0 - w_init, 0.0, 1.0)
    if h <= 0.0:
        return 0.0
    if h < P("hall_casual_friend_hours"):
        return clamp(
            P("gamma_step_acq_base")
            + P("gamma_step_acq_span") * (h / P("hall_casual_friend_hours")),
            0.0,
            1.0,
        )
    if h < P("hall_friend_hours"):
        return P("gamma_step_casual")
    if h < P("hall_close_friend_hours"):
        return P("gamma_step_friend")
    return clamp(
        P("gamma_step_close_asymp")
        - P("gamma_step_close_amp")
        * math.exp(-(h - P("hall_close_friend_hours")) / P("gamma_step_close_scale")),
        0.0,
        1.0,
    )


def compute_lambda_context_dep(h_eff: float) -> float:
    """
    Informational diagnostic: venue/context-dependency share lambda_ctx(H)
    (Mollenhorst context dependence, NOT blend weight).
    """
    h = max(0.0, float(h_eff))
    a_inf = P("context_dep_asymptote")
    a_0 = P("context_dep_t0")
    return a_inf + (a_0 - a_inf) * math.exp(-h / P("context_dep_scale_hours"))


def compute_b_core(
    b_cam: Optional[float],
    b_vuln: Optional[float],
) -> tuple[Optional[float], str, bool]:
    """
    Compute brotherhood chemistry B_core with pre-crisis safe handling:
      - both observed: 0.50*B_cam + 0.50*B_vuln
      - B_vuln skipped, B_cam observed: B_cam (flags pre_crisis_proxy +/- 0.9 pt)
      - only B_vuln observed: B_vuln
      - both skipped: None (downstream weights smoothly re-normalized)
    """
    crisis_untested = b_vuln is None
    if b_cam is not None and b_vuln is not None:
        b_core = P("b_core_cam_weight") * b_cam + P("b_core_vuln_weight") * b_vuln
        status = "observed"
    elif b_cam is not None:
        b_core = float(b_cam)
        status = "pre_crisis_proxy"
    elif b_vuln is not None:
        b_core = float(b_vuln)
        status = "crisis_only"
    else:
        b_core = None
        status = "skipped"
    return (b_core, status, crisis_untested)


@dataclass
class FriendshipCoreOutputs:
    ctx: str
    decay_mode: str
    weights: tuple[float, float, float, float]
    raw_weight_sum: float
    ideals: tuple[float, float, float, float]
    d_e: float
    v_euclid: float
    h_halo: float
    trust_breach: bool
    psi_trust: float
    psi_asym: float
    psi_envy: float
    psi_total: float
    delta_s: float
    c_ij: float
    d_ij: Optional[float]
    d_score: float
    gamma: float
    w_init: float
    lambda_ctx: float
    b_ij: float
    b_core: Optional[float]
    b_core_status: str
    crisis_untested: bool
    s_base: float


def compute_friendship_core(
    ctx: str,
    h_eff: float,
    l_i: float,
    a_i: float,
    v_i: float,
    l_j: float,
    a_j: float,
    h_j: float,
    v_j: float,
    s_i: float,
    s_j: float,
    shared_ordeal: bool = False,
    betrayal_flag: bool = False,
    initiation_share: float = 0.5,
    status_rivalry: float = 0.15,
    pre_status_bond: int = 0,
    m_core_answered: Optional[float] = None,
    v_align_answered: Optional[float] = None,
    m_core_eff: float = 5.5,
    h_ease_eff: float = 5.5,
    v_align_eff: float = 5.5,
    b_cam: Optional[float] = None,
    b_vuln: Optional[float] = None,
    decay_mode: str = "step",
) -> FriendshipCoreOutputs:
    """Execute Multi-Stage Male-Male Friendship core equations."""
    c_norm = "ACTIVITY" if str(ctx).upper() == "ACTIVITY" else "CORE"
    h = max(0.0, float(h_eff))

    raw_w = get_raw_weight_row(c_norm, h)
    w_l, w_a, w_h, w_v = get_normalized_weights(c_norm, h)
    p_l, p_a, p_h, p_v = compute_ideals(c_norm, l_i, a_i, v_i)

    def_l = max(0.0, p_l - l_j)
    def_a = max(0.0, p_a - a_j)
    def_h = max(0.0, p_h - h_j)
    def_v = p_v - v_j  # Symmetric assortative values distance
    d_e = math.sqrt(
        w_l * (def_l ** 2)
        + w_a * (def_a ** 2)
        + w_h * (def_h ** 2)
        + w_v * (def_v ** 2)
    )
    v_euclid = max(0.0, 10.0 - P("euclidean_scale") * d_e)

    halo_trait = 0.0
    if h < P("early_halo_cutoff_hours"):
        halo_trait = P("early_halo_scale") * max(
            0.0, max(l_j, a_j, h_j, v_j) - P("early_halo_threshold")
        )
    halo_ordeal = (
        P("shared_ordeal_halo_bonus")
        if (shared_ordeal and h < P("hall_friend_hours"))
        else 0.0
    )
    h_halo = halo_trait + halo_ordeal

    psi = compute_psi_friction(
        ctx=c_norm,
        l_j=l_j,
        betrayal_flag=betrayal_flag,
        initiation_share=initiation_share,
        status_rivalry=status_rivalry,
        s_i=s_i,
        s_j=s_j,
        pre_status_bond=pre_status_bond,
    )
    c_ij = clamp(v_euclid + h_halo - psi["total"], 0.0, 10.0)

    b_core, b_core_status, crisis_untested = compute_b_core(b_cam, b_vuln)
    z_b = to_zscore(b_core) if b_core is not None else None
    z_m = to_zscore(m_core_answered) if m_core_answered is not None else None
    z_v = to_zscore(v_align_answered) if v_align_answered is not None else None
    dw_b, dw_m, dw_v = P("d_ij_weights")
    d_ij = weighted_mean([(z_b, dw_b), (z_m, dw_m), (z_v, dw_v)])
    d_ij_eff = 0.0 if d_ij is None else d_ij
    d_score = clamp(P("d_score_intercept") + P("d_score_slope") * d_ij_eff, 0.0, 10.0)

    gamma = compute_gamma(h, decay_mode=decay_mode)
    w_init = 1.0 - gamma
    lambda_ctx = compute_lambda_context_dep(h)
    b_ij = clamp((1.0 - gamma) * c_ij + gamma * d_score, 0.0, 10.0)

    sw_m, sw_b, sw_h, sw_v, sw_c = P("s_base_weights")
    s_base = weighted_mean(
        [
            (m_core_eff, sw_m),
            (b_core, sw_b),
            (h_ease_eff, sw_h),
            (v_align_eff, sw_v),
            (c_ij, sw_c),
        ]
    )
    if s_base is None:
        s_base = c_ij

    return FriendshipCoreOutputs(
        ctx=c_norm,
        decay_mode=decay_mode,
        weights=(w_l, w_a, w_h, w_v),
        raw_weight_sum=sum(raw_w),
        ideals=(p_l, p_a, p_h, p_v),
        d_e=d_e,
        v_euclid=v_euclid,
        h_halo=h_halo,
        trust_breach=psi["trust_breach"],
        psi_trust=psi["psi_trust"],
        psi_asym=psi["psi_asym"],
        psi_envy=psi["psi_envy"],
        psi_total=psi["total"],
        delta_s=psi["delta_s"],
        c_ij=c_ij,
        d_ij=d_ij,
        d_score=d_score,
        gamma=gamma,
        w_init=w_init,
        lambda_ctx=lambda_ctx,
        b_ij=b_ij,
        b_core=b_core,
        b_core_status=b_core_status,
        crisis_untested=crisis_untested,
        s_base=s_base,
    )


def compute_legacy_linear(
    h_eff: float,
    l_score: float,
    a_score: float,
    h_score: float,
    m_core: float,
    v_align: float,
    b_cam: Optional[float],
    b_vuln: Optional[float],
) -> dict:
    """Cleanly separated linear-legacy comparison baseline."""
    w_min = P("legacy_static_floor")
    hl = P("legacy_half_life_hours")
    w_init = w_min + (1.0 - w_min) * (0.5 ** (max(0.0, h_eff) / hl))
    init_fit = clamp(0.35 * l_score + 0.30 * a_score + 0.20 * h_score + 0.15 * v_align, 1.5, 9.5)
    b_core, _, crisis_untested = compute_b_core(b_cam, b_vuln)
    dw_b, dw_m, dw_v = P("d_ij_weights")
    live = weighted_mean([(b_core, dw_b), (m_core, dw_m), (v_align, dw_v)])
    bond_dyn = clamp(init_fit if live is None else w_init * init_fit + (1.0 - w_init) * live, 1.5, 9.8)
    sw_m, sw_b, sw_h, sw_v, sw_c = P("s_base_weights")
    s_base = weighted_mean([(m_core, sw_m), (b_core, sw_b), (h_score, sw_h), (v_align, sw_v), (init_fit, sw_c)])
    if s_base is None:
        s_base = init_fit
    return {
        "w_init": w_init,
        "init_fit": init_fit,
        "b_core": b_core,
        "crisis_untested": crisis_untested,
        "live": live,
        "bond_dyn": bond_dyn,
        "s_base": s_base,
    }


# ---------------------------------------------------------------------------
# 6. COMPOUNDED ANNUAL-HAZARD OUTLOOK, CHECK-IN & DIAGNOSTIC RESIDUALS
# ---------------------------------------------------------------------------
def compounded_survival(annual_hazard: float, years: int = 10) -> float:
    """Convert annual drift hazard h into compounded retention %: 100 * (1 - h)^years."""
    h = clamp(float(annual_hazard), 0.001, 0.50)
    return ((1.0 - h) ** years) * 100.0


def logistic_pct(log_odds: float) -> float:
    """Convert log-odds into a bounded probability percentage in (0, 100)."""
    z = clamp(float(log_odds), -12.0, 12.0)
    return 100.0 / (1.0 + math.exp(-z))


def to_wide_band(pct: float, width: int = 25, lo_cap: int = 5, hi_cap: int = 95) -> tuple[int, int]:
    """Convert point estimate into wide 25-pt heuristic band snapped to 5-pt increments."""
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


def classify_drift_tier(drift_score: float) -> str:
    """Map structural drift index onto qualitative tier."""
    if drift_score < 1.0:
        return "Low"
    if drift_score < 2.25:
        return "Moderate"
    if drift_score < 3.75:
        return "Elevated"
    return "High"


def evaluate_sustainability_checkin(
    checkin_shared_doing: Optional[float],
    checkin_crisis_safety: Optional[float],
    checkin_partner_bridge: Optional[bool],
) -> dict:
    """
    Evaluate 3 optional post-formation qualitative check-in items.
    Completely decoupled from H_eff = 0 initial screening.
    """
    def _rate(val: Optional[float]) -> str:
        if val is None:
            return "Skipped"
        if val >= 7.5:
            return "Protective"
        if val >= 5.0:
            return "Watch Item"
        return "Active Drift Risk"

    items = [
        {
            "key": "checkin_shared_doing",
            "label": "Active Shared Experiences vs. Passive Meme Drift",
            "value": checkin_shared_doing,
            "status": _rate(checkin_shared_doing),
        },
        {
            "key": "checkin_crisis_safety",
            "label": "Psychological Safety to Drop 'All Good' Mask",
            "value": checkin_crisis_safety,
            "status": _rate(checkin_crisis_safety),
        },
        {
            "key": "checkin_partner_bridge",
            "label": "Mutual Goodwill with Partners / Core Friend Crew",
            "value": checkin_partner_bridge,
            "status": (
                "Skipped"
                if checkin_partner_bridge is None
                else ("Protective" if checkin_partner_bridge else "Watch Item")
            ),
        },
    ]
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


def diagnose_residual(actual: float, predicted: float, sigma_ref: float = SIGMA_REF) -> dict:
    """Evaluate single-friendship signed residual (Actual - Predicted) / sigma_ref."""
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
    """Evaluate complete male-male friendship longevity & satisfaction model."""
    scoring_mode = "linear-legacy" if scoring == "linear-legacy" else "euclidean"
    decay = "smooth" if decay_mode == "smooth" else "step"

    all_keys = list(ALL_INPUT_KEYS)
    for extra_k in raw.keys():
        if extra_k not in all_keys:
            all_keys.append(extra_k)
    total_fields = len(all_keys)
    answered_fields = sum(1 for k in all_keys if raw.get(k) is not None)
    completeness = (answered_fields / total_fields) * 100.0 if total_fields else 0.0

    defaulted_moderators = []
    raw_ctx = raw.get("friendship_context")
    if raw_ctx is None:
        ctx = "CORE"
        defaulted_moderators.append("friendship_context=CORE")
    else:
        ctx = "ACTIVITY" if str(raw_ctx).upper() == "ACTIVITY" else "CORE"

    raw_init = raw.get("initiation_share")
    if raw_init is None:
        initiation_share = 0.50
        defaulted_moderators.append("initiation_share=0.50")
    else:
        initiation_share = clamp(float(raw_init), 0.0, 1.0)

    raw_riv = raw.get("status_rivalry")
    if raw_riv is None:
        status_rivalry = 0.15
        defaulted_moderators.append("status_rivalry=0.15")
    else:
        status_rivalry = clamp(float(raw_riv), 0.0, 1.0)

    raw_b0 = raw.get("pre_status_bond")
    if raw_b0 is None:
        pre_status_bond = 0
        defaulted_moderators.append("pre_status_bond=0")
    else:
        pre_status_bond = 1 if bool(raw_b0) else 0

    raw_imode = raw.get("interaction_mode")
    if raw_imode is None:
        interaction_mode = "mixed"
        defaulted_moderators.append("interaction_mode=mixed")
    else:
        im = str(raw_imode).lower()
        interaction_mode = im if im in ("shared_activity", "mixed", "talk_text_only") else "mixed"

    raw_dist = raw.get("geographic_distance")
    if raw_dist is None:
        geo_dist = "local"
        defaulted_moderators.append("geographic_distance=local")
    else:
        gd = str(raw_dist).lower()
        geo_dist = gd if gd in ("local", "metro", "long_distance") else "local"

    raw_psup = raw.get("partner_support")
    if raw_psup is None:
        partner_support = "neutral"
        defaulted_moderators.append("partner_support=neutral")
    else:
        ps = str(raw_psup).lower()
        partner_support = ps if ps in ("supportive", "neutral", "hostile") else "neutral"

    # Demographics & cumulative hours
    u_age = float(raw["user_age"]) if raw.get("user_age") is not None else 30.0
    f_age = float(raw["friend_age"]) if raw.get("friend_age") is not None else 30.0
    months_known = max(0.0, float(raw["months_known"])) if raw.get("months_known") is not None else 6.0
    monthly_hrs = (
        max(0.0, float(raw["monthly_hours_together"]))
        if raw.get("monthly_hours_together") is not None
        else 4.0
    )
    if raw.get("shared_hours_total") is not None:
        h_eff = clamp(float(raw["shared_hours_total"]), 0.0, 10000.0)
        hours_derived = False
    else:
        h_eff = clamp(months_known * monthly_hrs, 0.0, 2400.0)
        hours_derived = True
    hall_tier = classify_hall_tier(h_eff)

    # Structural anchors
    recurring_ritual = bool(raw["recurring_ritual"]) if raw.get("recurring_ritual") is not None else False
    group_club_anchor = bool(raw["group_club_anchor"]) if raw.get("group_club_anchor") is not None else False
    shared_ordeal = bool(raw["shared_ordeal"]) if raw.get("shared_ordeal") is not None else False
    annual_visits = bool(raw["annual_inperson_visits"]) if raw.get("annual_inperson_visits") is not None else False
    young_kids = bool(raw["young_children_crunch"]) if raw.get("young_children_crunch") is not None else False
    life_stage_gap = str(raw.get("life_stage_gap") or "aligned").lower()
    if life_stage_gap not in ("aligned", "moderate", "divergent"):
        life_stage_gap = "aligned"
    money_friction = bool(raw["money_friction"]) if raw.get("money_friction") is not None else False
    betrayal_flag = bool(raw["betrayal_flag"]) if raw.get("betrayal_flag") is not None else False

    # Trait profile T = (L, A, H, V)
    neutral_default = 7.0 if scoring_mode == "linear-legacy" else 5.5
    u_loy_raw = raw.get("user_loyalty")
    f_loy_raw = raw.get("friend_loyalty")
    u_ag_raw = raw.get("user_agency")
    f_ag_raw = raw.get("friend_agency")
    f_hum_raw = raw.get("friend_humor")
    val_raw = raw.get("values_alignment")

    u_loy = float(u_loy_raw) if u_loy_raw is not None else neutral_default
    f_loy = float(f_loy_raw) if f_loy_raw is not None else neutral_default
    u_ag = float(u_ag_raw) if u_ag_raw is not None else neutral_default
    f_ag = float(f_ag_raw) if f_ag_raw is not None else neutral_default
    f_hum = float(f_hum_raw) if f_hum_raw is not None else neutral_default
    val_answered = float(val_raw) if val_raw is not None else None
    val_eff = val_answered if val_answered is not None else neutral_default

    l_i = to_zscore(u_loy)
    l_j = to_zscore(f_loy)
    a_i = to_zscore(u_ag)
    a_j = to_zscore(f_ag)
    h_j = to_zscore(f_hum)
    v_i = 0.0
    v_j = -clamp((10.0 - val_eff) / 3.0, 0.0, P("zscore_clip")) if val_answered is not None else 0.0

    # Status z-scores for rivalry gap |delta_S|
    u_st_raw = raw.get("user_status")
    f_st_raw = raw.get("friend_status")
    u_inc_raw = raw.get("user_income")
    f_inc_raw = raw.get("friend_income")
    if u_st_raw is not None:
        s_i = to_zscore(float(u_st_raw))
    elif u_inc_raw is not None:
        s_i = income_to_zscore(float(u_inc_raw))
    else:
        s_i = 0.0

    if f_st_raw is not None:
        s_j = to_zscore(float(f_st_raw))
    elif f_inc_raw is not None:
        s_j = income_to_zscore(float(f_inc_raw))
    else:
        s_j = 0.0

    # Equal-weighted active maintenance M_core (Oswald et al., 2004; no double-counting)
    m_rec_raw = raw.get("maint_reciprocity")
    m_sup_raw = raw.get("maint_support")
    m_rep_raw = raw.get("maint_repair")
    m_core_answered = weighted_mean([(m_rec_raw, 1.0), (m_sup_raw, 1.0), (m_rep_raw, 1.0)])
    m_core_eff = m_core_answered if m_core_answered is not None else neutral_default

    b_cam = float(raw["bond_camaraderie"]) if raw.get("bond_camaraderie") is not None else None
    b_vuln = float(raw["bond_vulnerability"]) if raw.get("bond_vulnerability") is not None else None

    # A. Core Engine
    core = compute_friendship_core(
        ctx=ctx,
        h_eff=h_eff,
        l_i=l_i,
        a_i=a_i,
        v_i=v_i,
        l_j=l_j,
        a_j=a_j,
        h_j=h_j,
        v_j=v_j,
        s_i=s_i,
        s_j=s_j,
        shared_ordeal=shared_ordeal,
        betrayal_flag=betrayal_flag,
        initiation_share=initiation_share,
        status_rivalry=status_rivalry,
        pre_status_bond=pre_status_bond,
        m_core_answered=m_core_answered,
        v_align_answered=val_answered,
        m_core_eff=m_core_eff,
        h_ease_eff=f_hum,
        v_align_eff=val_eff,
        b_cam=b_cam,
        b_vuln=b_vuln,
        decay_mode=decay,
    )

    if scoring_mode == "linear-legacy":
        leg = compute_legacy_linear(
            h_eff=h_eff,
            l_score=f_loy,
            a_score=f_ag,
            h_score=f_hum,
            m_core=m_core_eff,
            v_align=val_eff,
            b_cam=b_cam,
            b_vuln=b_vuln,
        )
        w_init_now = leg["w_init"]
        w_live_now = 1.0 - leg["w_init"]
        initial_fit = leg["init_fit"]
        dynamic_bond = leg["bond_dyn"]
        sat_base = leg["s_base"]
        d_score_eff = leg["live"] if leg["live"] is not None else leg["init_fit"]
    else:
        w_init_now = core.w_init
        w_live_now = core.gamma
        initial_fit = core.c_ij
        dynamic_bond = core.b_ij
        sat_base = core.s_base
        d_score_eff = core.d_score

    # B. Predicted Current Satisfaction (1-10)
    activity_starved = (interaction_mode == "talk_text_only") and (not recurring_ritual)
    unbuffered_distance = (geo_dist == "long_distance") and (not annual_visits)

    act_drag = P("activity_starvation_sat_drag") if activity_starved else 0.0
    geo_drag = P("geo_distance_sat_drag") if unbuffered_distance else 0.0
    partner_drag = P("partner_veto_sat_drag") if partner_support == "hostile" else 0.0
    crunch_drag = (
        P("partner_crunch_sat_drag")
        if ((young_kids or life_stage_gap == "divergent") and not recurring_ritual)
        else 0.0
    )
    init_drag = P("init_fatigue_sat_slope") * max(0.0, initiation_share - P("psi_asym_core_deadzone"))
    money_drag = P("money_friction_sat_drag") if money_friction else 0.0

    pred_satisfaction = clamp(
        sat_base + act_drag + geo_drag + partner_drag + crunch_drag + init_drag + money_drag,
        1.0,
        9.8,
    )

    # C. Diagnostic Residuals (Actual - Predicted)
    abs_residuals = []
    bond_diag = None
    sat_diag = None
    actual_bond = float(raw["actual_bond"]) if raw.get("actual_bond") is not None else None
    actual_sat = float(raw["actual_satisfaction"]) if raw.get("actual_satisfaction") is not None else None
    if actual_bond is not None:
        bond_diag = diagnose_residual(actual_bond, dynamic_bond, P("sigma_ref"))
        abs_residuals.append(abs(actual_bond - dynamic_bond))
    if actual_sat is not None:
        sat_diag = diagnose_residual(actual_sat, pred_satisfaction, P("sigma_ref"))
        abs_residuals.append(abs(actual_sat - pred_satisfaction))
    mae = (sum(abs_residuals) / len(abs_residuals)) if abs_residuals else None

    # D. Compounded Annual-Hazard 7-Yr & 10-Yr Outlook + Drift Tier
    balanced_effort = 0.25 <= initiation_share <= 0.70
    guardrails = {
        "recurring_ritual": recurring_ritual,
        "balanced_effort": balanced_effort,
        "group_or_partner_support": group_club_anchor or (partner_support == "supportive"),
    }
    guardrail_count = sum(1 for met in guardrails.values() if met)

    # Equal-weighted M_core only (no sub-item double-counting)
    h_ref = P("base_annual_drift_hazard")
    close_bonus = P("close_tier_hazard_log_bonus") if h_eff >= P("hall_close_friend_hours") else 0.0
    h_0 = clamp(
        h_ref
        * math.exp(
            P("p0_mcore_log_hazard_slope") * (m_core_eff - 5.5)
            + P("p0_valign_log_hazard_slope") * (val_eff - 5.5)
            + close_bonus
        ),
        0.008,
        0.35,
    )

    mult_act = P("activity_starvation_hazard_mult") if activity_starved else 1.0
    mult_club = P("club_group_buffer_hazard_mult") if group_club_anchor else 1.0
    mult_geo = P("geo_distance_hazard_mult") if unbuffered_distance else 1.0
    mult_partner = P("partner_veto_hazard_mult") if partner_support == "hostile" else 1.0
    mult_init = 1.0 + P("init_asym_hazard_slope") * max(
        0.0, initiation_share - P("init_asym_hazard_deadzone")
    )
    mult_trust = P("trust_breach_hazard_mult") if core.trust_breach else 1.0
    mult_rivalry = P("rivalry_high_hazard_mult") if core.psi_envy >= 0.60 else 1.0

    # Scenario A: Current Trajectory
    h_a = h_0 * mult_act * mult_club * mult_geo * mult_partner * mult_init * mult_trust * mult_rivalry
    scen_a_surv = compounded_survival(h_a, 10)
    scen_a_7yr = compounded_survival(h_a, 7)

    # Scenario B: Life-Stage Squeeze (new romance / young kids) WITHOUT ritual/group buffers
    missing_b = (0 if recurring_ritual else 1) + (0 if balanced_effort else 1)
    mult_b_squeeze = P("dyadic_withdrawal_hazard_mult") * (
        P("young_kids_crunch_hazard_mult") if young_kids else 1.0
    )
    h_b = (
        h_0
        * mult_b_squeeze
        * (1.0 + 0.14 * missing_b)
        * mult_geo
        * mult_partner
        * mult_init
        * mult_trust
        * mult_rivalry
    )
    scen_b_surv = compounded_survival(h_b, 10)
    scen_b_7yr = compounded_survival(h_b, 7)

    # Scenario C: Anchored Ritual + Balanced Effort + Group/Partner Guardrails
    # CRITICAL FIX: retains mult_trust whenever trust_breach is True!
    h_c = h_0 * P("scenario_c_ritual_hazard_mult") * mult_club * mult_geo * mult_trust
    scen_c_surv = compounded_survival(h_c, 10)
    scen_c_7yr = compounded_survival(h_c, 7)

    # Orthogonal Q_0 high-satisfaction (>=7.5/10) log-odds
    qw_m, qw_b, qw_v, qw_c = P("q0_pillar_weights")
    q_sum = qw_m + qw_b + qw_v + qw_c
    q_centered = weighted_mean(
        [
            (m_core_eff - 5.5, qw_m),
            ((core.b_core - 5.5) if core.b_core is not None else None, qw_b),
            (val_eff - 5.5, qw_v),
            (initial_fit - 5.5, qw_c),
        ]
    )
    eta_0 = P("q0_sat_logit_anchor") + q_sum * (q_centered if q_centered is not None else 0.0)
    lo_act = P("q0_logit_act_starve") if activity_starved else 0.0
    lo_geo = P("q0_logit_geo_dist") if unbuffered_distance else 0.0
    lo_veto = P("q0_logit_partner_veto") if partner_support == "hostile" else 0.0
    lo_trust = P("q0_logit_trust_breach") if core.trust_breach else 0.0

    scen_a_sat = logistic_pct(eta_0 + lo_act + lo_geo + lo_veto + lo_trust)
    scen_b_sat = logistic_pct(
        eta_0
        + P("q0_logit_scen_b_squeeze")
        + P("q0_logit_guard_missing") * missing_b
        + lo_geo
        + lo_veto
        + lo_trust
    )
    scen_c_sat = logistic_pct(eta_0 + P("q0_logit_scen_c_lift") + lo_geo + lo_trust)

    scen_a_surv_band = to_wide_band(scen_a_surv)
    scen_a_sat_band = to_wide_band(scen_a_sat)
    scen_a_7yr_band = to_wide_band(scen_a_7yr)
    scen_b_surv_band = to_wide_band(scen_b_surv)
    scen_b_sat_band = to_wide_band(scen_b_sat)
    scen_b_7yr_band = to_wide_band(scen_b_7yr)
    scen_c_surv_band = to_wide_band(scen_c_surv)
    scen_c_sat_band = to_wide_band(scen_c_sat)
    scen_c_7yr_band = to_wide_band(scen_c_7yr)

    # Qualitative Structural Drift Tier
    drift_score = 0.0
    drift_drivers = []
    if core.trust_breach:
        drift_score += 2.6
        drift_drivers.append("Unresolved trust / discretion breach (retained in Scenario C)")
    if activity_starved:
        drift_score += 1.4
        drift_drivers.append("Activity starvation (text/talk-only with no recurring ritual)")
    if unbuffered_distance:
        drift_score += 1.1
        drift_drivers.append("Long distance (>50 mi) without scheduled visits or co-play")
    if partner_support == "hostile":
        drift_score += 1.8
        drift_drivers.append("Spouse / romantic partner hostile toward friendship")
    if core.psi_asym > 0.1:
        drift_score += min(1.5, core.psi_asym)
        drift_drivers.append(f"One-way initiation imbalance ({initiation_share * 100:.0f}% you)")
    if core.psi_envy > 0.1:
        drift_score += min(1.5, core.psi_envy)
        drift_drivers.append(f"Zero-sum status rivalry (Psi_envy = {core.psi_envy:.2f})")
    if young_kids and not recurring_ritual:
        drift_score += 0.7
        drift_drivers.append("Young-children bandwidth crunch without ritual anchor")
    if money_friction:
        drift_score += 0.6
        drift_drivers.append("Unresolved money / spending-bracket tension")
    drift_tier = classify_drift_tier(drift_score)

    # E. Post-Formation Qualitative Check-In (zero effect at H_eff = 0)
    checkin = evaluate_sustainability_checkin(
        checkin_shared_doing=(
            float(raw["checkin_shared_doing"])
            if raw.get("checkin_shared_doing") is not None
            else None
        ),
        checkin_crisis_safety=(
            float(raw["checkin_crisis_safety"])
            if raw.get("checkin_crisis_safety") is not None
            else None
        ),
        checkin_partner_bridge=(
            bool(raw["checkin_partner_bridge"])
            if raw.get("checkin_partner_bridge") is not None
            else None
        ),
    )

    # F. Four Core Pillars & Top Anchor / Top Drift Risk
    pillars = {
        "loyalty": clamp(f_loy, 1.0, 10.0) if f_loy_raw is not None else None,
        "activity": clamp(f_ag, 1.0, 10.0) if f_ag_raw is not None else None,
        "humor": clamp(f_hum, 1.0, 10.0) if f_hum_raw is not None else None,
        "values": clamp(val_answered, 1.0, 10.0) if val_answered is not None else None,
    }

    anchors = []
    if f_loy_raw is not None and f_loy >= 7.5:
        anchors.append((f_loy - 5.5, f"High loyalty & discretion ({f_loy:.1f}/10)"))
    if core.b_core is not None and core.b_core >= 7.0:
        anchors.append((core.b_core - 5.5, f"Strong camaraderie (B_core {core.b_core:.1f}/10)"))
    if m_core_answered is not None and m_core_answered >= 7.0:
        anchors.append((m_core_answered - 5.5, f"Reliable upkeep (M_core {m_core_answered:.1f}/10)"))
    if h_eff >= P("hall_close_friend_hours"):
        anchors.append((2.1, f"Deep history ({h_eff:.0f} hrs; Close Friend tier)"))
    if recurring_ritual and interaction_mode == "shared_activity":
        anchors.append((1.8, "Recurring shoulder-to-shoulder ritual"))
    if group_club_anchor:
        anchors.append((1.5, "Shared friend crew / club buffer"))
    if pre_status_bond == 1 and abs(core.delta_s) >= 0.5:
        anchors.append((1.3, "Pre-status bond insulating career gap"))
    if shared_ordeal:
        anchors.append((1.2, "Formative shared ordeal / crucible"))
    anchors.sort(key=lambda pair: pair[0], reverse=True)
    top_anchor = anchors[0][1] if anchors else "None detected"

    risks = []
    if core.trust_breach:
        risks.append((3.0, "Unresolved trust / discretion breach"))
    if partner_support == "hostile":
        risks.append((2.2, "Hostile spouse / romantic partner"))
    if activity_starved:
        risks.append((1.8, "Activity starvation (text/meme-only drift)"))
    if core.psi_asym > 0.15:
        risks.append((core.psi_asym + 0.6, f"One-way initiation ({initiation_share * 100:.0f}% you)"))
    if core.psi_envy > 0.15:
        risks.append((core.psi_envy + 0.5, f"Zero-sum status rivalry (-{core.psi_envy:.2f} pts)"))
    if unbuffered_distance:
        risks.append((1.4, "Long distance (>50 mi) without visit plan"))
    if money_friction:
        risks.append((1.0, "Debt / spending-bracket friction"))
    if young_kids and not recurring_ritual:
        risks.append((0.9, "Young-kids squeeze without ritual"))
    risks.sort(key=lambda pair: pair[0], reverse=True)
    top_drift_risk = risks[0][1] if risks else "None detected"

    # G. Tailored Action Playbook
    recs = []
    if core.trust_breach:
        recs.append(
            "Address Trust Directly Before Investing Further: An unresolved betrayal or "
            "low loyalty score lowers retention even when rituals and group buffers exist."
        )
    if activity_starved:
        recs.append(
            "Replace Text-Only Drift with Shoulder-to-Shoulder Activity: Roberts & Dunbar "
            "show male ties fade fast on sporadic texting alone; anchor a recurring game, "
            "lift, hobby, or meal."
        )
    if initiation_share > 0.65:
        recs.append(
            "Reset Initiation Balance: You are carrying over 65% of planning. Pull back to "
            "one concrete invite and let reciprocal follow-through reveal mutual priority."
        )
    if core.psi_envy >= 0.45:
        recs.append(
            "Defuse Zero-Sum Status Comparison: Shift hangouts toward cooperative projects "
            "or neutral games where neither man's career rank sits on the scoreboard."
        )
    if unbuffered_distance:
        recs.append(
            "Anchor Long-Distance Cadence: Lock in one annual in-person trip or a monthly "
            "scheduled co-activity/call so lack of meeting venue does not erode the tie."
        )
    if partner_support == "hostile":
        recs.append(
            "Build Partner Goodwill or Set Clear Boundaries: Hostile romantic interference "
            "sharply accelerates male friend loss; invite spouses to a low-pressure dinner."
        )
    if not group_club_anchor:
        recs.append(
            "Embed in a 3+ Person Crew or Club: David-Barrett et al. (2015) highlight how "
            "shared male groups buffer friendships when one member gets busy."
        )
    if not recs:
        recs.append(
            "Keep the Ritual on the Calendar: Protect your recurring shared activity and "
            "check in directly during major transitions (marriage, kids, relocation)."
        )

    return {
        "scoring_mode": scoring_mode,
        "decay_mode": decay,
        "ctx": ctx,
        "defaulted_moderators": defaulted_moderators,
        "answered_fields": answered_fields,
        "total_fields": total_fields,
        "completeness": completeness,
        # Hall hours & blend
        "months_known": months_known,
        "monthly_hours_together": monthly_hrs,
        "h_eff": h_eff,
        "hours_derived": hours_derived,
        "hall_tier": hall_tier,
        "interaction_mode": interaction_mode,
        "recurring_ritual": recurring_ritual,
        "group_club_anchor": group_club_anchor,
        "shared_ordeal": shared_ordeal,
        "geo_distance": geo_dist,
        "life_stage_gap": life_stage_gap,
        "young_children_crunch": young_kids,
        "partner_support": partner_support,
        "initiation_share": initiation_share,
        "status_rivalry": status_rivalry,
        "pre_status_bond": pre_status_bond,
        "age_gap": abs(u_age - f_age),
        # Standardized traits & Euclidean breakdown
        "traits_i": (l_i, a_i, 0.0, v_i),
        "traits_j": (l_j, a_j, h_j, v_j),
        "ideals": core.ideals,
        "weights": core.weights,
        "raw_weight_sum": core.raw_weight_sum,
        "d_e": core.d_e,
        "v_euclid": core.v_euclid,
        "h_halo": core.h_halo,
        "trust_breach": core.trust_breach,
        "psi_trust": core.psi_trust,
        "psi_asym": core.psi_asym,
        "psi_envy": core.psi_envy,
        "psi_total": core.psi_total,
        "delta_s": core.delta_s,
        "c_ij": core.c_ij,
        "d_ij": core.d_ij,
        "d_score": d_score_eff,
        "gamma": core.gamma,
        "w_init_now": w_init_now * 100.0,
        "w_live_now": w_live_now * 100.0,
        "lambda_ctx_now": core.lambda_ctx * 100.0,
        # Camaraderie & satisfaction
        "b_cam": b_cam,
        "b_vuln": b_vuln,
        "b_core": core.b_core,
        "b_core_status": core.b_core_status,
        "crisis_untested": core.crisis_untested,
        "s_base": sat_base,
        "initial_fit": initial_fit,
        "dynamic_bond": dynamic_bond,
        "pred_satisfaction": pred_satisfaction,
        # Diagnostic residuals
        "actual_bond": actual_bond,
        "actual_satisfaction": actual_sat,
        "sigma_ref": P("sigma_ref"),
        "bond_diag": bond_diag,
        "sat_diag": sat_diag,
        "mae": mae,
        # Guardrails & compounded hazard outlook
        "guardrails": guardrails,
        "guardrail_count": guardrail_count,
        "activity_starved": activity_starved,
        "unbuffered_distance": unbuffered_distance,
        "h_0": h_0,
        "h_a": h_a,
        "h_b": h_b,
        "h_c": h_c,
        "scen_c_trust_retained": core.trust_breach,
        "drift_score": round(drift_score, 2),
        "drift_tier": drift_tier,
        "drift_drivers": drift_drivers,
        "scen_a_surv": scen_a_surv,
        "scen_a_sat": scen_a_sat,
        "scen_a_7yr": scen_a_7yr,
        "scen_b_surv": scen_b_surv,
        "scen_b_sat": scen_b_sat,
        "scen_b_7yr": scen_b_7yr,
        "scen_c_surv": scen_c_surv,
        "scen_c_sat": scen_c_sat,
        "scen_c_7yr": scen_c_7yr,
        "scen_a_surv_band": scen_a_surv_band,
        "scen_a_sat_band": scen_a_sat_band,
        "scen_a_7yr_band": scen_a_7yr_band,
        "scen_b_surv_band": scen_b_surv_band,
        "scen_b_sat_band": scen_b_sat_band,
        "scen_b_7yr_band": scen_b_7yr_band,
        "scen_c_surv_band": scen_c_surv_band,
        "scen_c_sat_band": scen_c_sat_band,
        "scen_c_7yr_band": scen_c_7yr_band,
        # Summary pillars, drivers, qualitative check-in & playbook
        "pillars": pillars,
        "top_anchor": top_anchor,
        "top_drift_risk": top_drift_risk,
        "checkin": checkin,
        "recommendations": recs,
        "provenance": summarize_provenance(),
    }


# ---------------------------------------------------------------------------
# 7. REPORT & PROVENANCE RENDERERS (PURE ASCII, <= 80 COLUMNS)
# ---------------------------------------------------------------------------
def _color_diagnostic(ui, diag):
    abs_z = abs(diag["z_score"])
    text = diag["status"]
    if abs_z <= 0.5:
        return ui.green(text)
    if abs_z <= 1.0:
        return ui.yellow(text)
    return ui.magenta(text) if diag["residual"] > 0 else ui.red(text)


def _color_tier(ui, tier):
    if tier == "Low":
        return ui.green(ui.bold(tier))
    if tier == "Moderate":
        return ui.yellow(ui.bold(tier))
    if tier == "Elevated":
        return ui.magenta(ui.bold(tier))
    return ui.red(ui.bold(tier))


def ascii_bar(fraction: float, width: int = 12) -> str:
    """Render a pure-ASCII bar meter such as '[########----]'."""
    f = clamp(float(fraction), 0.0, 1.0)
    filled = int(round(f * width))
    return "[" + ("#" * filled) + ("-" * (width - filled)) + "]"


def _wrap_bullet(text: str, prefix: str = "    * ", width: int = 74) -> list[str]:
    subsequent = " " * len(prefix)
    return textwrap.wrap(text, width=width, initial_indent=prefix, subsequent_indent=subsequent) or [prefix]


def render_provenance_table(ui) -> str:
    """Print and return a pure-ASCII 80-col audit table of PARAMETERS."""
    lines = []
    bar = "=" * 76

    def emit(colored, plain=None):
        print(colored)
        lines.append(colored if plain is None else plain)

    summary = summarize_provenance()
    emit(f"\n{ui.cyan(bar)}", f"\n{bar}")
    emit(ui.bold("  FRIENDSHIP PARAMETER PROVENANCE REGISTRY"), "  FRIENDSHIP PARAMETER PROVENANCE REGISTRY")
    emit(ui.cyan(bar), bar)
    for ln in summary["summary_lines"][:2]:
        emit(ln)

    tier_titles = {
        "published_estimate": "PUBLISHED ESTIMATES (Peer-Reviewed / Survey Anchors)",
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


def render_results(ui, res) -> str:
    """Print colorized 80-col pure-ASCII results and return plain-text report."""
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
    sep(f"MALE FRIENDSHIP REPORT  |  Generated {timestamp}")
    mode_line = (
        f"  Engine: {res['scoring_mode']} | Decay: {res['decay_mode']} | "
        f"ctx={res['ctx']} | Hours={res['h_eff']:.0f}h"
    )
    emit(ui.dim(mode_line), mode_line)
    comp_line = (
        f"  Completeness: {res['answered_fields']}/{res['total_fields']} "
        f"({res['completeness']:.0f}%) | Tier: {res['hall_tier']}"
    )
    emit(ui.dim(comp_line), comp_line)
    if res["defaulted_moderators"]:
        for wrapped in _wrap_bullet(
            "Defaulted: " + ", ".join(res["defaulted_moderators"]),
            prefix="  ",
            width=74,
        ):
            emit(ui.dim(wrapped), wrapped)

    # Compact 3-line summary mirroring HTML hero cards
    emit("")
    emit(ui.bold("  SUMMARY (AT A GLANCE)"), "  SUMMARY (AT A GLANCE)")
    emit("  " + "-" * 72)

    s_pred = res["pred_satisfaction"]
    if s_pred >= 7.0:
        sat_tag, sat_c = "Strong", ui.green("Strong")
    elif s_pred >= 5.0:
        sat_tag, sat_c = "Watch", ui.yellow("Watch")
    else:
        sat_tag, sat_c = "Drift Risk", ui.red("Drift Risk")
    crisis_note = " (+/-0.9 pre-crisis)" if res["b_core_status"] == "pre_crisis_proxy" else ""
    emit(
        f"  Satisfaction : {ui.bold(f'{s_pred:4.1f} / 10')}  "
        f"(Bond {res['dynamic_bond']:.1f} | Init {res['initial_fit']:.1f})  "
        f"[{sat_c}]{ui.yellow(crisis_note)}",
        f"  Satisfaction : {s_pred:4.1f} / 10  "
        f"(Bond {res['dynamic_bond']:.1f} | Init {res['initial_fit']:.1f})  "
        f"[{sat_tag}]{crisis_note}",
    )

    hero_band = format_band(res["scen_a_surv_band"])
    tier = res["drift_tier"]
    emit(
        f"  Longevity    : {_color_tier(ui, f'{tier:<8}')} Drift  |  "
        f"10-Yr Range: {ui.bold(hero_band)}",
        f"  Longevity    : {tier:<8} Drift  |  10-Yr Range: {hero_band}",
    )

    signed_resids = []
    abs_zs = []
    if res["actual_bond"] is not None:
        rb = res["actual_bond"] - res["dynamic_bond"]
        signed_resids.append(rb)
        abs_zs.append(abs(rb) / res["sigma_ref"])
    if res["actual_satisfaction"] is not None:
        rs = res["actual_satisfaction"] - res["pred_satisfaction"]
        signed_resids.append(rs)
        abs_zs.append(abs(rs) / res["sigma_ref"])
    if abs_zs:
        mr = sum(signed_resids) / len(signed_resids)
        mz = sum(abs_zs) / len(abs_zs)
        if mz <= 0.5:
            sl, sc = "Aligned", ui.green("Aligned")
        elif mz <= 1.0:
            sl, sc = "Notable Divergence", ui.yellow("Notable Divergence")
        else:
            sl = "Gut beating inputs" if mr > 0 else "Unmodeled friction"
            sc = ui.magenta(sl) if mr > 0 else ui.red(sl)
        emit(
            f"  Signal Check : {ui.bold(f'{mr:+.1f} pts')} (|z|={mz:.2f})  ->  {sc}",
            f"  Signal Check : {mr:+.1f} pts (|z|={mz:.2f})  ->  {sl}",
        )
    else:
        plain_sc = f"  Signal Check : Completeness {res['completeness']:.0f}% (add gut rating to check)"
        emit(ui.dim(plain_sc), plain_sc)

    # 12-char ASCII meters
    emit("")
    emit(ui.bold("  HOURS-DEPTH MIX & CORE PILLARS"), "  HOURS-DEPTH MIX & CORE PILLARS")
    emit("  " + "-" * 72)
    mix_bar = ascii_bar(res["w_init_now"] / 100.0, width=12)
    emit(
        f"  Init vs History ({res['h_eff']:4.0f}h)  : {mix_bar}  "
        f"{res['w_init_now']:3.0f}% Init | {res['w_live_now']:3.0f}% Live"
    )
    emit(
        f"    Context-dep share lambda_ctx(H) = {res['lambda_ctx_now']:.1f}% "
        f"(venue dep, not blend wt)"
    )

    for label, val in (
        ("Loyalty & Trust         ", res["pillars"]["loyalty"]),
        ("Shared Activity / Agency", res["pillars"]["activity"]),
        ("Humor & Low-Ego Ease    ", res["pillars"]["humor"]),
        ("Values & Life-Stage Fit ", res["pillars"]["values"]),
    ):
        if val is None:
            emit(f"  {label} : [............]  Skipped")
        else:
            emit(f"  {label} : {ascii_bar(val / 10.0, 12)}  {val:4.1f} / 10")

    emit("")
    emit(f"  Top Anchor     : {ui.green(res['top_anchor'])}", f"  Top Anchor     : {res['top_anchor']}")
    risk_c = ui.dim(res["top_drift_risk"]) if res["top_drift_risk"] == "None detected" else ui.yellow(res["top_drift_risk"])
    emit(f"  Top Drift Risk : {risk_c}", f"  Top Drift Risk : {res['top_drift_risk']}")

    # 1. Context Weights & Hours
    sep("1. CONTEXT WEIGHTS, HALL HOURS & BLENDING")
    wl, wa, wh, wv = res["weights"]
    norm_note = (
        f" (norm from {res['raw_weight_sum']:.2f})"
        if abs(res["raw_weight_sum"] - 1.0) > 1e-6
        else " (sum=1.00)"
    )
    emit(f"  Weights (L,A,H,V): ({wl:.3f}, {wa:.3f}, {wh:.3f}, {wv:.3f}){norm_note}")
    h_src = "months*hrs/mo" if res["hours_derived"] else "direct"
    emit(f"  Hours H_eff: {res['h_eff']:.1f}h ({h_src}) -> {res['hall_tier']}")
    emit(f"  Blend ({res['decay_mode']}): {res['w_init_now']:.1f}% Initial C_ij | {res['w_live_now']:.1f}% Tested History")
    emit(f"  Context-Dep Share lambda_ctx(H): {res['lambda_ctx_now']:.1f}% (not blend wt)")

    # 2. Euclidean Profile & Friction
    sep("2. EUCLIDEAN FIT, FRICTION PENALTIES & SATISFACTION")
    emit(f"  Euclidean Fit V_Euclid : {res['v_euclid']:.2f} / 10  (deficit d_E = {res['d_e']:.3f} SD)")
    emit(f"  Early / Ordeal Halo    : +{res['h_halo']:.2f} pts")
    emit(
        f"  Friction Psi_friction  : -{res['psi_total']:.2f} pts "
        f"(trust={res['psi_trust']:.2f}, asym={res['psi_asym']:.2f}, envy={res['psi_envy']:.2f})"
    )
    emit(f"  Initial Profile C_ij   : {res['initial_fit']:.2f} / 10")
    if res["b_core_status"] == "observed":
        emit(f"  Brotherhood B_core     : {res['b_core']:.2f} / 10  (0.50 B_cam + 0.50 B_vuln)")
    elif res["b_core_status"] == "pre_crisis_proxy":
        emit(f"  Brotherhood B_core     : {res['b_core']:.2f} / 10  (B_cam proxy; +/- 0.9 pt)")
    elif res["b_core_status"] == "crisis_only":
        emit(f"  Brotherhood B_core     : {res['b_core']:.2f} / 10  (B_vuln only)")
    else:
        emit("  Brotherhood B_core     : Skipped    (remaining weights re-normalized)")
    emit(f"  Live Dyadic D_score    : {res['d_score']:.2f} / 10")
    emit(f"  Blended Bond B_ij(H)   : {res['dynamic_bond']:.2f} / 10")
    emit(f"  Predicted Satisfaction : {res['pred_satisfaction']:.2f} / 10")

    # 3. Diagnostic Residuals
    sep("3. DIAGNOSTIC RESIDUALS (ACTUAL - PREDICTED, N = 1)")
    if res["bond_diag"] is not None or res["sat_diag"] is not None:
        if res["bond_diag"] is not None:
            bd = res["bond_diag"]
            emit(
                f"  Bond Depth   : {bd['residual']:+.2f} pts (z={bd['z_score']:+.2f})",
                f"  Bond Depth   : {bd['residual']:+.2f} pts (z={bd['z_score']:+.2f})",
            )
            emit(f"                 -> {_color_diagnostic(ui, bd)}", f"                 -> {bd['status']}")
        if res["sat_diag"] is not None:
            sd = res["sat_diag"]
            emit(
                f"  Satisfaction : {sd['residual']:+.2f} pts (z={sd['z_score']:+.2f})",
                f"  Satisfaction : {sd['residual']:+.2f} pts (z={sd['z_score']:+.2f})",
            )
            emit(f"                 -> {_color_diagnostic(ui, sd)}", f"                 -> {sd['status']}")
        emit(f"  Mean |Resid| : {res['mae']:.2f} pts  (<=0.5 Aligned | 0.5-1.0 Notable | >1.0 Strong)")
        emit("  Note: N=1 residuals flag divergence; use '--benchmark <file>' for N>=5.")
    else:
        emit("  (Ground-truth actuals skipped; no diagnostic residuals computed.)")

    # 4. Longevity Tiers & Scenarios
    sep("4. STRUCTURAL DRIFT TIER & HEURISTIC 7-YR / 10-YR PROJECTIONS")
    emit(
        f"  Structural Drift Tier: {_color_tier(ui, res['drift_tier'])}  (index = {res['drift_score']:.2f})",
        f"  Structural Drift Tier: {res['drift_tier']}  (index = {res['drift_score']:.2f})",
    )
    if res["drift_drivers"]:
        for drv in res["drift_drivers"]:
            for ln in _wrap_bullet(drv, prefix="    * ", width=74):
                emit(ln)
    else:
        emit("    * No major structural drift flags triggered.")

    emit("")
    emit("  [Note] Heuristic scenario ranges grounded in Mollenhorst (48% 7-yr")
    emit("         network retention) & Dunbar/Hall anchors, not fitted odds.")
    emit(f"         Base annual drift hazard h0 = {res['h_0']*100:.2f}%/yr.")

    emit("\n  Scenario A - Current Trajectory:")
    emit(f"    10-Yr: {format_band(res['scen_a_surv_band'])}  |  7-Yr: {format_band(res['scen_a_7yr_band'])}  |  High Sat (>=7.5): {format_band(res['scen_a_sat_band'])}")
    emit("\n  Scenario B - Romance / Kids Squeeze Without Rituals:")
    emit(f"    10-Yr: {format_band(res['scen_b_surv_band'])}  |  7-Yr: {format_band(res['scen_b_7yr_band'])}  |  High Sat (>=7.5): {format_band(res['scen_b_sat_band'])}")
    emit("\n  Scenario C - Recurring Ritual + Balanced Effort + Group/Partner Buffer:")
    if res["scen_c_trust_retained"]:
        emit("    [Trust-breach hazard RETAINED until betrayal/loyalty issue resolves]")
    emit(f"    10-Yr: {format_band(res['scen_c_surv_band'])}  |  7-Yr: {format_band(res['scen_c_7yr_band'])}  |  High Sat (>=7.5): {format_band(res['scen_c_sat_band'])}")

    # 5. Post-Formation Check-In
    sep("5. POST-FORMATION QUALITATIVE SUSTAINABILITY CHECK-IN")
    ci = res["checkin"]
    emit(f"  Status: {ci['overall_status']} ({ci['assessed_count']}/{ci['total_items']} answered; 0 effect at H=0)")
    for it in ci["items"]:
        vd = "Yes" if it["value"] is True else ("No" if it["value"] is False else (f"{it['value']:.1f}/10" if it["value"] is not None else "Skipped"))
        for ln in _wrap_bullet(f"{it['label']}: {vd} -> [{it['status']}]", prefix="    * ", width=74):
            emit(ln)

    # 6. Action Playbook
    sep("6. TAILORED ACTION PLAYBOOK")
    for idx, rec in enumerate(res["recommendations"], start=1):
        for ln in _wrap_bullet(rec, prefix=f"  {idx}. ", width=74):
            emit(ln)

    # 7. Empirical Context & Provenance
    sep("7. EMPIRICAL ANCHORS & PARAMETER PROVENANCE SUMMARY")
    emit("  * Hall Hours:       ~50h casual | ~90h friend | ~200h+ close friend.")
    emit("  * 7-Yr Turnover:    ~52% network churn (48% kept; 30% same role).")
    emit("  * Romance Squeeze:  ~1.6 non-partner clique seats displaced under 36.")
    emit("  * U.S. Men (2021):  15% report zero close friends (up from 3% in 1990).")
    emit("")
    for p_line in res["provenance"]["summary_lines"]:
        emit(p_line)
    emit("=" * 74)

    return "\n".join(plain_lines) + "\n"


# ---------------------------------------------------------------------------
# 8. CUSTOM .TXT SAVE & FILE OPENER
# ---------------------------------------------------------------------------
def get_save_directory():
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if script_dir and os.path.isdir(script_dir):
            return script_dir
    except Exception:
        pass
    return os.getcwd()


def sanitize_txt_filename(name):
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name.strip()).rstrip(". ")
    if not cleaned:
        cleaned = "male_friendship_report"
    if not cleaned.lower().endswith(".txt"):
        cleaned += ".txt"
    return cleaned


def open_text_file(filepath):
    try:
        if os.name == "nt":
            os.startfile(filepath)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", filepath])
        else:
            subprocess.Popen(["xdg-open", filepath])
        return True
    except Exception as exc:
        print(f"  Could not auto-open file ({exc}); saved at: {filepath}")
        return False


def offer_save_txt(ui, plain_report):
    save_dir = get_save_directory()
    print("\n" + "-" * 74)
    print(f"  Save Folder: {save_dir}")
    if not ask_yes_no("Would you like to save this report as a .txt file?"):
        return None
    default_name = "male_friendship_report.txt"
    raw_name = input(f"  > Enter desired filename (Enter for '{default_name}'): ").strip()
    full_path = os.path.join(save_dir, sanitize_txt_filename(raw_name or default_name))
    try:
        with open(full_path, "w", encoding="utf-8") as fh:
            fh.write(plain_report)
        print(ui.green(f"\n  [SAVED] {full_path} ({os.path.getsize(full_path):,} bytes)"))
        if ask_yes_no("Open the saved .txt file now?"):
            open_text_file(full_path)
        return full_path
    except Exception as exc:
        print(ui.red(f"\n  [ERROR] Could not save report: {exc}"))
        return None


# ---------------------------------------------------------------------------
# 9. HARDENED MULTI-FRIENDSHIP BENCHMARKING (CSV / JSON, N >= 5)
# ---------------------------------------------------------------------------
MIN_LONGITUDINAL_GAP_DAYS = 14.0
SMALL_SAMPLE_THRESHOLD = 20


def compute_mae_skill_score(actuals: list[float], predictions: list[float], min_n: int = 5) -> Optional[dict]:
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
    if not raw:
        return None
    s = raw.strip()
    if s.endswith("Z"):
        s = s[:-1]
    try:
        dt = datetime.fromisoformat(s)
        return dt.replace(tzinfo=None) if dt.tzinfo is not None else dt
    except ValueError:
        pass
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def load_benchmark_history(filepath: str) -> list[dict]:
    ext = os.path.splitext(filepath)[1].lower()
    with open(filepath, "r", encoding="utf-8") as fh:
        if ext == ".json":
            payload = json.load(fh)
            if isinstance(payload, list):
                return [r for r in payload if isinstance(r, dict)]
            if isinstance(payload, dict):
                for list_key in ("entries", "friendships", "records", "rows"):
                    if isinstance(payload.get(list_key), list):
                        return [r for r in payload[list_key] if isinstance(r, dict)]
            raise ValueError("JSON benchmark file must be a list of objects or contain an 'entries' list.")
        if ext == ".csv":
            return list(csv.DictReader(fh))
        raise ValueError(f"Unsupported benchmark file format '{ext}' (use .csv or .json).")


def evaluate_benchmark_history(records: list[dict], min_n: int = 5) -> dict:
    bond_actuals: list[float] = []
    bond_preds: list[float] = []
    sat_actuals: list[float] = []
    sat_preds: list[float] = []
    paired_rows = 0
    missing_ts_rows = 0
    short_gap_rows = 0
    valid_longitudinal_rows = 0

    for row in records:
        b_act = _pick_float(row, ("actual_bond", "b_actual"))
        b_pred = _pick_float(row, ("pred_bond", "dynamic_bond", "b_ij", "b_pred"))
        s_act = _pick_float(row, ("actual_satisfaction", "s_actual"))
        s_pred = _pick_float(row, ("pred_satisfaction", "s_pred"))

        has_pair = (b_act is not None and b_pred is not None) or (s_act is not None and s_pred is not None)
        if b_act is not None and b_pred is not None:
            bond_actuals.append(b_act)
            bond_preds.append(b_pred)
        if s_act is not None and s_pred is not None:
            sat_actuals.append(s_act)
            sat_preds.append(s_pred)

        if has_pair:
            paired_rows += 1
            base_ts = _parse_timestamp(_pick_str(row, ("baseline_timestamp", "baseline_date")))
            out_ts = _parse_timestamp(_pick_str(row, ("outcome_timestamp", "outcome_date")))
            if base_ts is None or out_ts is None:
                missing_ts_rows += 1
            elif (out_ts - base_ts).total_seconds() / 86400.0 < MIN_LONGITUDINAL_GAP_DAYS:
                short_gap_rows += 1
            else:
                valid_longitudinal_rows += 1

    bond_skill = compute_mae_skill_score(bond_actuals, bond_preds, min_n=min_n)
    sat_skill = compute_mae_skill_score(sat_actuals, sat_preds, min_n=min_n)
    return {
        "total_rows": len(records),
        "paired_rows": paired_rows,
        "min_n": min_n,
        "missing_ts_rows": missing_ts_rows,
        "short_gap_rows": short_gap_rows,
        "valid_longitudinal_rows": valid_longitudinal_rows,
        "concurrent_halo_warning": (paired_rows > 0 and (missing_ts_rows > 0 or short_gap_rows > 0)),
        "small_sample_warning": bool(
            (bond_skill is not None and bond_skill["small_sample_warning"])
            or (sat_skill is not None and sat_skill["small_sample_warning"])
        ),
        "bond_n": len(bond_actuals),
        "satisfaction_n": len(sat_actuals),
        "bond_skill": bond_skill,
        "satisfaction_skill": sat_skill,
    }


def run_benchmark_mode(ui, filepath: str) -> int:
    bar = "=" * 74
    print(f"\n{ui.cyan(bar)}")
    print(ui.bold("  MULTI-FRIENDSHIP BENCHMARK (MAE SKILL SCORE & RMSE, N >= 5)"))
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
            f"  {summary['missing_ts_rows']} paired row(s) missing timestamps and "
            f"{summary['short_gap_rows']} row(s) < {int(MIN_LONGITUDINAL_GAP_DAYS)} days apart."
        )
        print("  Concurrent rating tests mood consistency, NOT predictive validity.")
    if summary["small_sample_warning"]:
        print(ui.yellow(ui.bold("\n  [SMALL-SAMPLE WARNING: 5 <= N < 20]")))
        print("  Wide sampling error applies below N = 20; treat as exploratory logging.")

    print("\n  Formula: Skill_MAE = 1 - (MAE_model / MAE_baseline)  [baseline = sample mean]")
    for label, ckey, skey in (
        ("Bond Depth (B_ij)", "bond_n", "bond_skill"),
        ("Satisfaction (S_pred)", "satisfaction_n", "satisfaction_skill"),
    ):
        stats = summary[skey]
        if stats is None:
            print(f"  {label}: N = {summary[ckey]} paired cases (need >= {summary['min_n']})")
        else:
            sv = stats["skill_mae"]
            ss = f"{sv:+.3f}" if math.isfinite(sv) else str(sv)
            print(f"  {label} (N = {stats['n']}, sample mean = {stats['baseline_mean']:.2f}):")
            print(f"    MAE_model  = {stats['mae_model']:.3f}  |  MAE_baseline  = {stats['mae_baseline']:.3f}  |  Skill_MAE = {ss}")
            print(f"    RMSE_model = {stats['rmse_model']:.3f}  |  RMSE_baseline = {stats['rmse_baseline']:.3f}")
    print(bar)
    return 0


# ---------------------------------------------------------------------------
# 10. MAIN ENTRY POINT
# ---------------------------------------------------------------------------
def _parse_cli_args(argv: list[str]) -> dict:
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
    configure_console_encoding()
    opts = _parse_cli_args(sys.argv[1:])
    ui = TerminalUI(use_color=opts["use_color"])

    if opts["show_help"]:
        print("Evidence-Informed Male-Male Friendship Longevity & Satisfaction Model (CLI)")
        print("Usage:")
        print("  python3 male_friendship_model_cli.py [OPTIONS]")
        print("")
        print("Options:")
        print("  --scoring euclidean|linear-legacy   Scoring engine (default: euclidean)")
        print("  --decay-mode step|smooth            Hall-hours blend mode (default: step)")
        print("  --show-provenance                   Print full parameter provenance registry and exit")
        print("  --benchmark <history.csv|json>      Evaluate MAE Skill Score & RMSE on N >= 5 cases")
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

    results = evaluate_model(answers, scoring=opts["scoring"], decay_mode=opts["decay_mode"])
    plain_report = render_results(ui, results)
    saved_path = offer_save_txt(ui, plain_report)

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
