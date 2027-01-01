#!/usr/bin/env python3
"""
===============================================================================
Evidence-Based Attraction & Hypergamy Relationship Model (Local CLI)
===============================================================================
A free, open-source, zero-dependency local Python tool that evaluates male-female
relationships using reproducible empirical findings from mate-selection research,
hypergamy economics, longitudinal marital studies, and cross-cultural dynamics.

Empirical Anchors & Predictive Ceilings Built Into This Model:
  - Pre-date chemistry variance (>100 traits): ~0% (trait match avg beta = 0.04)
  - Baseline longitudinal satisfaction ceiling: <=18% (43 studies, N = 11,196)
  - Active post-pairing relationship quality ceiling: <=45%
  - Consensus half-life in recurring social settings: ~2.2 months
  - Blind-date stated upper-age-limit attraction penalty: 0% (N = 4,542 dates)
  - Male unemployment divorce hazard shock: +33%
  - Female earnings share status-shift zone: 40% (distress onset) to 50% (kink)
  - Husband >2 years younger population hazard multiplier: ~1.28x - 1.30x

Usage:
    python3 hypergamy_attraction_model.py
    python3 hypergamy_attraction_model.py --no-color

License: MIT (Free to share, modify, and upload to GitHub)
Privacy: Runs 100% locally. No data is transmitted or stored unless you choose
         to export your own summary report at the end.
===============================================================================
"""

import json
import os
import re
import sys
import time
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple


# =============================================================================
# 1. TERMINAL STYLING & SAFE INPUT UTILITIES
# =============================================================================

class Style:
    """Lightweight ANSI color helper with safe fallback for non-ANSI terminals."""

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled and sys.stdout.isatty()
        if self.enabled and os.name == "nt":
            try:
                os.system("")
            except Exception:
                self.enabled = False

    def _wrap(self, code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return self._wrap("1", text)

    def dim(self, text: str) -> str:
        return self._wrap("2", text)

    def cyan(self, text: str) -> str:
        return self._wrap("36", text)

    def green(self, text: str) -> str:
        return self._wrap("32", text)

    def yellow(self, text: str) -> str:
        return self._wrap("33", text)

    def red(self, text: str) -> str:
        return self._wrap("31", text)


def clear_line_sep(ui: Style, title: str = "") -> None:
    """Prints a clean visual section divider."""
    width = 74
    if title:
        pad = max(2, width - len(title) - 4)
        print(f"\n{ui.cyan('== ' + title + ' ' + '=' * pad)}")
    else:
        print(ui.dim("-" * width))


def ask_yes_no(ui: Style, prompt: str, hint: str = "") -> Optional[bool]:
    """Prompts for a Yes/No answer. Pressing Enter skips cleanly with zero errors."""
    hint_str = f" {ui.dim(hint)}" if hint else ""
    while True:
        try:
            raw = input(f"  {prompt} {ui.dim('(y/n)')}{hint_str} {ui.dim('[Enter to skip]')}: ").strip().lower()
        except EOFError:
            return None
        if raw == "":
            return None
        if raw in ("y", "yes", "true", "1"):
            return True
        if raw in ("n", "no", "false", "0"):
            return False
        print(ui.dim("    Tip: Type 'y' for yes, 'n' for no, or press Enter to skip."))


def ask_choice(
    ui: Style,
    prompt: str,
    options: List[Tuple[str, str]],
) -> Optional[str]:
    """Prompts the user to choose from numbered options. Pressing Enter skips silently."""
    print(f"\n  {ui.bold(prompt)} {ui.dim('[Enter to skip]')}")
    for idx, (_, label) in enumerate(options, start=1):
        print(f"    {ui.cyan(str(idx))}. {label}")

    valid_keys = {str(i): key for i, (key, _) in enumerate(options, start=1)}
    while True:
        try:
            raw = input(f"  Your choice {ui.dim(f'(1-{len(options)} or Enter to skip)')}: ").strip().lower()
        except EOFError:
            return None
        if raw == "":
            return None
        if raw in valid_keys:
            return valid_keys[raw]
        for key, label in options:
            if raw == key.lower() or raw == label.lower():
                return key
        print(ui.dim(f"    Tip: Enter 1-{len(options)}, or press Enter to skip."))


def ask_float(
    ui: Style,
    prompt: str,
    min_val: Optional[float] = None,
    max_val: Optional[float] = None,
    allow_currency: bool = False,
    hint: str = "",
) -> Optional[float]:
    """Prompts for a numeric value (supports '$50,000' or '50k'). Enter skips cleanly."""
    hint_str = f" {ui.dim(hint)}" if hint else ""
    while True:
        try:
            raw = input(f"  {prompt}{hint_str} {ui.dim('[Enter to skip]')}: ").strip()
        except EOFError:
            return None
        if raw == "":
            return None

        cleaned = raw.lower().replace(",", "").replace("$", "").replace("%", "").strip()
        multiplier = 1.0
        if allow_currency and cleaned.endswith("k"):
            multiplier = 1000.0
            cleaned = cleaned[:-1].strip()
        elif allow_currency and cleaned.endswith("m"):
            multiplier = 1_000_000.0
            cleaned = cleaned[:-1].strip()

        match = re.match(r"^[-+]?\d*\.?\d+", cleaned)
        if not match:
            print(ui.dim("    Tip: Enter a number (e.g. 7 or 50k), or press Enter to skip."))
            continue

        try:
            val = float(match.group(0)) * multiplier
        except ValueError:
            print(ui.dim("    Tip: Enter a valid number, or press Enter to skip."))
            continue

        if min_val is not None and val < min_val:
            print(ui.dim(f"    Tip: Please enter at least {min_val}, or press Enter to skip."))
            continue
        if max_val is not None and val > max_val:
            print(ui.dim(f"    Tip: Please enter at most {max_val}, or press Enter to skip."))
            continue
        return val


def ask_scale_1_10(ui: Style, prompt: str, hint: str = "") -> Optional[float]:
    """Shortcut for 1-to-10 subjective rating prompts (skippable via Enter)."""
    return ask_float(ui, prompt, min_val=1.0, max_val=10.0, hint=hint or "(1-10)")


# =============================================================================
# 2. DATA MODEL FOR USER INPUTS
# =============================================================================

@dataclass
class RelationshipProfile:
    """Stores all survey responses. Any field may be None if skipped by the user."""

    # Section 1: Demographics & Baseline Market Markers
    user_gender: Optional[str] = None
    user_age: Optional[float] = None
    partner_age: Optional[float] = None
    user_looks: Optional[float] = None
    partner_looks: Optional[float] = None
    user_education: Optional[str] = None
    partner_education: Optional[str] = None
    partner_high_earning_field: Optional[bool] = None

    # Section 2: Meeting Context & Acquaintanceship Timeline
    meeting_channel: Optional[str] = None
    months_known_before_dating: Optional[float] = None
    months_together: Optional[float] = None
    living_together: Optional[bool] = None

    # Section 3: Economic Floor, Income & Local Cost of Living
    user_income: Optional[float] = None
    user_full_time: Optional[bool] = None
    user_upward_trajectory: Optional[bool] = None
    partner_income: Optional[float] = None
    partner_work_status: Optional[str] = None
    col_tier: Optional[str] = None
    custom_family_floor: Optional[float] = None

    # Section 4: Core Floors, Family Timeline & Role Norms
    core_kindness: Optional[float] = None
    core_reliability: Optional[float] = None
    core_stability: Optional[float] = None
    core_shared_values: Optional[float] = None
    timeline_aligned: Optional[bool] = None
    female_expects_male_higher_earn: Optional[bool] = None
    male_comfortable_with_provider_norm: Optional[bool] = None
    domestic_split: Optional[str] = None
    female_likely_to_out_earn: Optional[str] = None
    desired_future_role: Optional[str] = None

    # Section 5: Cross-Cultural, Linguistic & Parental Integration
    cross_cultural_upbringing: Optional[bool] = None
    esl_language_gap: Optional[bool] = None
    parents_language_or_distance_barrier: Optional[bool] = None
    strong_parental_approval_pressure: Optional[bool] = None

    # Section 6: Post-Pairing Quality & Optional Ground Truth
    perceived_commitment: Optional[float] = None
    mutual_appreciation: Optional[float] = None
    constructive_conflict: Optional[float] = None
    actual_attraction: Optional[float] = None
    actual_satisfaction: Optional[float] = None


# =============================================================================
# 3. INTERACTIVE QUESTIONNAIRE
# =============================================================================

def collect_user_inputs(ui: Style) -> RelationshipProfile:
    """Walks the user through all model domains. Every question is skippable."""
    p = RelationshipProfile()

    clear_line_sep(ui, "SECTION 1 OF 6: DEMOGRAPHICS & MARKET BASELINE")
    p.user_gender = ask_choice(
        ui,
        "Which role do you hold in this male-female relationship?",
        [
            ("male", "Male partner (evaluating relationship with a female partner)"),
            ("female", "Female partner (evaluating relationship with a male partner)"),
        ],
    )
    p.user_age = ask_float(ui, "Your age", min_val=18, max_val=99, hint="(years)")
    p.partner_age = ask_float(ui, "Partner's age", min_val=18, max_val=99, hint="(years)")
    p.user_looks = ask_scale_1_10(ui, "Your honest self-rated physical attractiveness", "(1-10, 5 = average)")
    p.partner_looks = ask_scale_1_10(ui, "Your partner's physical attractiveness (objective market estimate)", "(1-10, 5 = average)")
    edu_opts = [
        ("hs", "High school / Trade"),
        ("assoc", "Some college / Associate's"),
        ("bachelors", "Bachelor's degree"),
        ("masters", "Master's degree"),
        ("phd", "Doctorate / MD / JD"),
    ]
    p.user_education = ask_choice(ui, "Your highest education level:", edu_opts)
    p.partner_education = ask_choice(ui, "Partner's highest education level (or currently pursuing):", edu_opts)
    p.partner_high_earning_field = ask_yes_no(
        ui,
        "Is your partner in a high-earning quantitative/STEM/finance/medical/law track?",
        "(e.g., Math, CS, Engineering, Quant, Medicine)",
    )

    clear_line_sep(ui, "SECTION 2 OF 6: HOW YOU MET & TIMELINE (2.2-MONTH HALF-LIFE)")
    p.meeting_channel = ask_choice(
        ui,
        "How did you first meet?",
        [
            ("app", "Dating app / Cold online profile screen (t = 0 cold filter)"),
            ("recurring_social", "Recurring real-life environment (work, school, church, club, hobby)"),
            ("friends", "Mutual friends / Warm social network introduction"),
            ("hybrid", "Brief encounter or mixed online/offline context"),
        ],
    )
    p.months_known_before_dating = ask_float(
        ui,
        "How many months did you know each other BEFORE dating?",
        min_val=0.0,
        max_val=240.0,
        hint="(enter 0 for a dating app match)",
    )
    p.months_together = ask_float(
        ui,
        "How many months have you been dating / together so far?",
        min_val=0.0,
        max_val=600.0,
    )
    p.living_together = ask_yes_no(ui, "Do you currently live together?")

    clear_line_sep(ui, "SECTION 3 OF 6: ECONOMIC FLOOR & LOCAL COST OF LIVING")
    p.user_income = ask_float(ui, "Your current annual pre-tax income (USD)", min_val=0.0, allow_currency=True, hint="(e.g., 50000 or 50k)")
    p.user_full_time = ask_yes_no(ui, "Do you hold steady full-time W-2 / salaried employment?")
    p.user_upward_trajectory = ask_yes_no(ui, "Do you have a clear upward career/income trajectory over the next 3-5 years?")
    p.partner_income = ask_float(ui, "Partner's current annual pre-tax income (USD)", min_val=0.0, allow_currency=True, hint="(enter 0 if student/unemployed)")
    p.partner_work_status = ask_choice(
        ui,
        "Partner's current work/school status:",
        [
            ("full_time", "Employed full-time"),
            ("part_time", "Employed part-time"),
            ("student", "Full-time student (completing degree)"),
            ("unemployed", "Unemployed / Homemaker / Between roles"),
        ],
    )
    p.col_tier = ask_choice(
        ui,
        "Local Cost of Living where you plan to raise a family:",
        [
            ("low", "Low COL (Rural / Smaller Midwest or South — ~$62k family floor)"),
            ("medium", "Medium COL (Mid-sized U.S. metros — ~$74k family floor)"),
            ("med_high", "Medium-High COL (Major suburbs like Chicago/Schaumburg, Denver, Austin — ~$86k family floor)"),
            ("high", "Very High COL (NYC, SF Bay, Boston, Seattle, DC — ~$108k+ family floor)"),
        ],
    )

    clear_line_sep(ui, "SECTION 4 OF 6: CORE FLOORS, TIMELINE & ROLE NORMS")
    p.core_kindness = ask_scale_1_10(ui, "Baseline Core Floor — Mutual Kindness & Warmth")
    p.core_reliability = ask_scale_1_10(ui, "Baseline Core Floor — Reliability & Follow-Through")
    p.core_stability = ask_scale_1_10(ui, "Baseline Core Floor — Emotional Stability")
    p.core_shared_values = ask_scale_1_10(ui, "Baseline Core Floor — Shared Core Values & Lifestyle Fit")
    p.timeline_aligned = ask_yes_no(ui, "Are you both genuinely aligned on marriage and children (including timeline)?")
    p.female_expects_male_higher_earn = ask_yes_no(ui, "Does the female partner expect the male partner to earn more than her?")
    p.male_comfortable_with_provider_norm = ask_yes_no(
        ui,
        "Is the male partner genuinely comfortable with current income/provider expectations (low ego stress)?",
    )
    p.domestic_split = ask_choice(
        ui,
        "How is domestic labor / chores currently split?",
        [
            ("balanced", "Genuine 50/50 egalitarian split"),
            ("traditional", "Mostly female partner (male helps with select chores like dishes/trash)"),
            ("male_heavy", "Mostly male partner"),
            ("separate", "Not applicable yet / Living separately with minimal overlap"),
        ],
    )
    p.female_likely_to_out_earn = ask_choice(
        ui,
        "How likely is the female partner to out-earn the male partner in the next 3-7 years?",
        [
            ("low", "Low likelihood (male stays primary earner)"),
            ("moderate", "Moderate / Somewhat likely (near 40%-50% earnings parity)"),
            ("high", "High likelihood (she is likely to cross >50% of household income)"),
        ],
    )
    p.desired_future_role = ask_choice(
        ui,
        "What long-term family role does the female partner lean toward after having kids?",
        [
            ("traditional_mom", "Traditional stay-at-home / primary caregiver mother role"),
            ("dual_egalitarian", "Dual-income career with explicit 50/50 parenting & domestic split"),
            ("flexible", "Flexible / Undecided / Hybrid"),
        ],
    )

    clear_line_sep(ui, "SECTION 5 OF 6: CROSS-CULTURAL & FAMILY CONTEXT")
    p.cross_cultural_upbringing = ask_yes_no(
        ui,
        "Were you raised in substantially different national/cultural traditions?",
        "(e.g., international / immigrant vs. native upbringing)",
    )
    p.esl_language_gap = ask_yes_no(
        ui,
        "Does either partner speak the relationship's primary language as a second language (ESL)?",
    )
    p.parents_language_or_distance_barrier = ask_yes_no(
        ui,
        "Is there a major language or geographic barrier with her/his parents?",
        "(e.g., parents live abroad and do not speak your language)",
    )
    p.strong_parental_approval_pressure = ask_yes_no(
        ui,
        "Do traditional family/parental expectations (finances, housing, customs) weigh heavily on marriage?",
    )

    clear_line_sep(ui, "SECTION 6 OF 6: POST-PAIRING QUALITY & OPTIONAL BENCHMARK")
    p.perceived_commitment = ask_scale_1_10(ui, "Perceived Mutual Commitment & Loyalty")
    p.mutual_appreciation = ask_scale_1_10(ui, "Mutual Appreciation & Gratitude")
    p.constructive_conflict = ask_scale_1_10(ui, "Constructive Conflict Handling & Repair")

    print(f"\n  {ui.dim('Optional Ground-Truth Check (only used to grade how accurate the model is for you):')}")
    p.actual_attraction = ask_scale_1_10(ui, "Your ACTUAL Sexual Satisfaction / Attraction right now", "(1-10, optional)")
    p.actual_satisfaction = ask_scale_1_10(ui, "Your ACTUAL Overall Relationship Satisfaction right now", "(1-10, optional)")

    return p


# =============================================================================
# 4. STATISTICAL ENGINE (MATCHES README.md LATEX EQUATIONS EXACTLY)
# =============================================================================

EDU_RANK = {"hs": 1, "assoc": 2, "bachelors": 3, "masters": 4, "phd": 5}
COL_FAMILY_FLOOR = {"low": 62000.0, "medium": 74000.0, "med_high": 86000.0, "high": 108000.0}
COL_SINGLE_FLOOR = {"low": 36000.0, "medium": 44000.0, "med_high": 53000.0, "high": 68000.0}


def clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def safe_mean(values: List[Optional[float]], default: float) -> float:
    valid = [v for v in values if v is not None]
    return sum(valid) / len(valid) if valid else default


def evaluate_relationship(p: RelationshipProfile) -> Dict[str, Any]:
    """Runs the evidence-based hypergamy and attraction model on the provided profile."""
    input_dict = asdict(p)
    core_keys = [k for k in input_dict.keys() if k not in ("actual_attraction", "actual_satisfaction", "custom_family_floor")]
    answered_core = sum(1 for k in core_keys if input_dict[k] is not None)
    completeness_pct = (answered_core / len(core_keys)) * 100.0

    user_is_male = (p.user_gender != "female")
    male_age = p.user_age if user_is_male else p.partner_age
    female_age = p.partner_age if user_is_male else p.user_age
    male_looks = p.user_looks if user_is_male else p.partner_looks
    female_looks = p.partner_looks if user_is_male else p.user_looks
    male_income = p.user_income if user_is_male else p.partner_income
    female_income = p.partner_income if user_is_male else p.user_income
    male_full_time = (
        p.user_full_time if user_is_male else (p.partner_work_status == "full_time" if p.partner_work_status else None)
    )
    male_edu = p.user_education if user_is_male else p.partner_education
    female_edu = p.partner_education if user_is_male else p.user_education

    col_key = p.col_tier or "medium"
    single_floor = COL_SINGLE_FLOOR[col_key]
    family_floor = p.custom_family_floor or COL_FAMILY_FLOOR[col_key]

    # A. 2.2-Month Consensus Half-Life
    if p.months_known_before_dating is not None:
        t_pre = p.months_known_before_dating
    elif p.meeting_channel == "app":
        t_pre = 0.0
    elif p.meeting_channel == "recurring_social":
        t_pre = 3.0
    elif p.meeting_channel == "friends":
        t_pre = 1.5
    else:
        t_pre = 0.5

    consensus_weight_entry = 100.0 * (0.5 ** (t_pre / 2.2))
    dyadic_weight_entry = 100.0 - consensus_weight_entry

    t_total = t_pre + (p.months_together if p.months_together is not None else 6.0)
    consensus_weight_now = 100.0 * (0.5 ** (t_total / 2.2))
    dyadic_weight_now = 100.0 - consensus_weight_now

    # B. Why You Matched (Compensatory Euclidean Fit)
    match_drivers: List[str] = []
    match_score = 52.0

    if male_edu and female_edu:
        edu_diff = abs(EDU_RANK[male_edu] - EDU_RANK[female_edu])
        if edu_diff == 0:
            match_score += 12.0
            match_drivers.append("Exact educational homogamy (strongest modern assortative mating anchor).")
        elif edu_diff == 1:
            match_score += 6.0
            match_drivers.append("Close educational alignment (within 1 degree tier).")
        else:
            match_score -= 4.0
            match_drivers.append("Noticeable educational credential gap.")

    if male_income is not None and female_income is not None:
        if male_income > female_income:
            match_score += 11.0
            match_drivers.append(f"Relative income hypergamy cleared at pairing (${male_income:,.0f} vs ${female_income:,.0f}).")
        elif male_income == female_income and male_income > 0:
            match_score += 5.0
            match_drivers.append("Income parity at pairing.")
        else:
            match_score -= 6.0
            match_drivers.append("Income-hypogamous entry (female partner earns more currently).")

    if male_income is not None:
        floor_ratio = male_income / single_floor
        if floor_ratio >= 0.90:
            match_score += 8.0
            match_drivers.append(f"Male income (${male_income:,.0f}) clears/hugs local single-adult viability floor (~${single_floor:,.0f}).")
        else:
            match_score -= 10.0 * (0.90 - floor_ratio)
            match_drivers.append(f"Male income (${male_income:,.0f}) falls below local single-adult floor (~${single_floor:,.0f}).")

    if p.timeline_aligned is True:
        match_score += 10.0
        match_drivers.append("Aligned marriage & family timeline (high-weight compensatory anchor).")
    elif p.timeline_aligned is False:
        match_score -= 14.0
        match_drivers.append("Misaligned marriage/children timeline (major structural friction).")

    if female_age is not None and male_age is not None:
        age_gap_m_minus_f = male_age - female_age
        if female_age >= 31 and p.timeline_aligned is True:
            match_score += 5.0
            match_drivers.append(
                f"Age-{int(female_age)} marriage-focused market relaxation boosts weight on reliability & commitment."
            )
        if age_gap_m_minus_f < -2:
            match_drivers.append(
                f"Husband is {abs(int(age_gap_m_minus_f))} yrs younger: reflects continuous Euclidean trade-off (4,542 blind dates: 0% age-cap penalty)."
            )

    if male_looks is not None and female_looks is not None:
        looks_gap = male_looks - female_looks
        if abs(looks_gap) <= 1.5:
            match_score += 4.0
            match_drivers.append("Physical attractiveness within normal assortative matching band.")
        elif looks_gap > 1.5:
            match_score += 4.0
            match_drivers.append("Compensatory trade-off: male visual/age edge traded for commitment, education, or appreciation.")
        else:
            match_drivers.append("Compensatory trade-off: female visual edge typically balanced by male status, warmth, or reliability.")

    if p.cross_cultural_upbringing is True and female_edu in ("masters", "phd") and (female_age or 0) >= 30:
        match_score += 4.0
        match_drivers.append("Cross-market arbitrage: stepping outside rigid home-country age/status screens rewards high-commitment matching.")

    match_fit_pct = clamp(match_score, 15.0, 96.0)

    # C. Static vs Dynamic Attraction
    base_partner_looks = p.partner_looks if p.partner_looks is not None else 5.5
    base_user_looks = p.user_looks if p.user_looks is not None else 5.5
    static_attraction = clamp(0.65 * base_partner_looks + 0.35 * base_user_looks - 0.50, 2.0, 9.2)

    active_rel_mean = safe_mean([p.perceived_commitment, p.mutual_appreciation, p.constructive_conflict], default=7.0)
    core_floor_mean = safe_mean([p.core_kindness, p.core_reliability, p.core_stability, p.core_shared_values], default=7.0)

    values_drag = (7.0 - p.core_shared_values) * 0.22 if (p.core_shared_values is not None and p.core_shared_values < 7.0) else 0.0
    dyadic_share = clamp(dyadic_weight_now / 100.0, 0.35, 0.72)
    dynamic_attraction = clamp(
        (1.0 - dyadic_share) * static_attraction
        + dyadic_share * (0.65 * active_rel_mean + 0.35 * core_floor_mean)
        - values_drag,
        1.5,
        9.8,
    )

    # D. Predicted Current Overall Satisfaction
    raw_satisfaction = 0.52 * active_rel_mean + 0.23 * core_floor_mean + 0.25 * dynamic_attraction
    friction_penalty = 0.0
    friction_notes: List[str] = []

    if p.core_shared_values is not None and p.core_shared_values <= 6.5:
        gap_pen = (7.0 - p.core_shared_values) * 0.32
        friction_penalty += gap_pen
        friction_notes.append(f"Shared values gap ({p.core_shared_values:.1f}/10): -{gap_pen:.2f} pts")

    cultural_pen = 0.0
    if p.cross_cultural_upbringing is True:
        cultural_pen += 0.40
    if p.esl_language_gap is True:
        cultural_pen += 0.18
    if p.parents_language_or_distance_barrier is True:
        cultural_pen += 0.17
    if cultural_pen > 0:
        friction_penalty += cultural_pen
        friction_notes.append(f"Cross-cultural / linguistic / family script distance: -{cultural_pen:.2f} pts")

    if p.timeline_aligned is False:
        friction_penalty += 1.10
        friction_notes.append("Unaligned marriage/kids timeline: -1.10 pts")

    if p.male_comfortable_with_provider_norm is False:
        friction_penalty += 0.65
        friction_notes.append("Active male provider/status stress: -0.65 pts")

    predicted_satisfaction = clamp(raw_satisfaction - friction_penalty, 1.0, 9.8)

    # E. Self-Audit Accuracy Metrics
    accuracy_metrics: Dict[str, Any] = {}
    errors: List[float] = []
    acc_components: List[float] = []

    if p.actual_attraction is not None:
        attr_err = dynamic_attraction - p.actual_attraction
        attr_acc = clamp((1.0 - abs(attr_err) / max(p.actual_attraction, 1.0)) * 100.0, 0.0, 100.0)
        accuracy_metrics["attraction_error"] = attr_err
        accuracy_metrics["attraction_accuracy_pct"] = attr_acc
        errors.append(abs(attr_err))
        acc_components.append(attr_acc)

    if p.actual_satisfaction is not None:
        sat_err = predicted_satisfaction - p.actual_satisfaction
        sat_acc = clamp((1.0 - abs(sat_err) / max(p.actual_satisfaction, 1.0)) * 100.0, 0.0, 100.0)
        accuracy_metrics["satisfaction_error"] = sat_err
        accuracy_metrics["satisfaction_accuracy_pct"] = sat_acc
        errors.append(abs(sat_err))
        acc_components.append(sat_acc)

    if acc_components:
        accuracy_metrics["mae"] = sum(errors) / len(errors)
        accuracy_metrics["composite_accuracy_pct"] = sum(acc_components) / len(acc_components)

    # F. Guardrails & 5-10 Year Conditional Scenarios (Including Shared Values Shift)
    guardrail_a_employment = (male_full_time is not False)
    guardrail_b_egalitarian = (p.male_comfortable_with_provider_norm is not False and p.desired_future_role == "dual_egalitarian")
    guardrail_c_domestic = (p.domestic_split == "balanced")

    female_share_pct = None
    if male_income is not None and female_income is not None and (male_income + female_income) > 0:
        female_share_pct = (female_income / (male_income + female_income)) * 100.0

    single_earner_gap = (male_income - family_floor) if male_income is not None else None

    crossover_risk = "Low"
    if (
        p.female_likely_to_out_earn == "high"
        or (p.partner_high_earning_field is True and (male_income or 0) < 90000 and user_is_male)
        or (female_share_pct is not None and female_share_pct >= 40.0)
    ):
        crossover_risk = "High (40%-50%+ earnings shift very likely)"
    elif p.female_likely_to_out_earn == "moderate":
        crossover_risk = "Moderate (approaching 40%-50% parity zone)"

    rel_strength_bonus = clamp((active_rel_mean - 6.5) * 4.5, -15.0, 14.0)
    sv_val = p.core_shared_values if p.core_shared_values is not None else 7.0
    values_surv_shift = clamp((sv_val - 7.0) * 2.0, -8.0, 6.0)
    values_sat_shift = clamp((sv_val - 7.0) * 3.5, -14.0, 10.5)

    age_hazard_drag = 5.0 if (male_age is not None and female_age is not None and (female_age - male_age) > 2) else 0.0
    unemployment_drag = 14.0 if male_full_time is False else 0.0
    timeline_drag = 16.0 if p.timeline_aligned is False else 0.0
    cultural_unmanaged_drag = (
        7.0 if (p.cross_cultural_upbringing and p.strong_parental_approval_pressure)
        else (3.5 if p.cross_cultural_upbringing else 0.0)
    )
    budget_squeeze_drag = clamp(abs(single_earner_gap) / 2200.0, 4.0, 22.0) if (single_earner_gap is not None and single_earner_gap < 0) else 0.0
    unbuffered_reversal_drag = 14.0 if p.female_expects_male_higher_earn else 7.0
    second_shift_drag = 0.0 if guardrail_c_domestic else 9.0

    scen_a_surv = clamp(70.0 + rel_strength_bonus - age_hazard_drag - unemployment_drag - timeline_drag - 0.45 * budget_squeeze_drag + values_surv_shift, 25.0, 92.0)
    scen_a_sat = clamp(56.0 + rel_strength_bonus - 0.80 * age_hazard_drag - unemployment_drag - timeline_drag - budget_squeeze_drag - cultural_unmanaged_drag + values_sat_shift, 15.0, 88.0)

    scen_b_surv = clamp(72.0 + rel_strength_bonus - age_hazard_drag - unemployment_drag - timeline_drag - 0.40 * unbuffered_reversal_drag - 0.35 * second_shift_drag + values_surv_shift, 28.0, 90.0)
    scen_b_sat = clamp(62.0 + rel_strength_bonus - 0.60 * age_hazard_drag - unemployment_drag - timeline_drag - unbuffered_reversal_drag - second_shift_drag - 0.50 * cultural_unmanaged_drag + values_sat_shift, 20.0, 86.0)

    scen_c_surv = clamp(80.0 + 0.80 * rel_strength_bonus - 0.40 * age_hazard_drag - 0.70 * timeline_drag + 0.50 * values_surv_shift, 45.0, 94.0)
    scen_c_sat = clamp(74.0 + 0.85 * rel_strength_bonus - 0.40 * age_hazard_drag - 0.80 * timeline_drag + 0.60 * values_sat_shift, 38.0, 90.0)

    # G. Actionable Playbook
    recommendations: List[str] = []
    if single_earner_gap is not None and single_earner_gap < -5000 and p.desired_future_role == "traditional_mom":
        recommendations.append(
            f"[Floor Priority] Single-earner gap is ~${abs(single_earner_gap):,.0f}/yr vs. local family floor (~${family_floor:,.0f}). "
            "Prioritize a 3-5 yr income trajectory lift, lower-COL relocation, or dual-income transition before kids."
        )
    if male_full_time is False:
        recommendations.append("[Guardrail A Critical] Secure steady full-time male employment first to block the +33% unemployment divorce shock.")
    if crossover_risk.startswith("High") or crossover_risk.startswith("Moderate"):
        recommendations.append(
            "[Pre-50% Renegotiation] Crossing the 40%-50% earnings threshold is realistic. "
            "Renegotiate provider scripts, parental leave, and 50/50 domestic labor BEFORE earnings invert."
        )
    if not guardrail_c_domestic:
        recommendations.append("[Eliminate Second Shift] Move beyond selective chores into explicit domestic & caregiving equity.")
    if p.cross_cultural_upbringing or p.parents_language_or_distance_barrier:
        recommendations.append(
            "[Cross-Cultural Compact] Align early on city vs. suburbs, in-law boundaries, parental expectations, and cultural/postpartum traditions."
        )
    if p.core_shared_values is not None and p.core_shared_values <= 6.5:
        recommendations.append(
            "[Close Values Gap & Boost Polarity] Pair warm emotional safety with cultural curiosity and playful differentiation (Prediction 5)."
        )
    if not recommendations:
        recommendations.append("[Sustain Longevity] Protect ongoing responsiveness, appreciation, sexual priority, and personal autonomy.")

    return {
        "completeness_pct": completeness_pct,
        "answered_core": answered_core,
        "total_core": len(core_keys),
        "consensus_weight_entry": consensus_weight_entry,
        "dyadic_weight_entry": dyadic_weight_entry,
        "consensus_weight_now": consensus_weight_now,
        "dyadic_weight_now": dyadic_weight_now,
        "match_fit_pct": match_fit_pct,
        "match_drivers": match_drivers,
        "static_attraction": static_attraction,
        "dynamic_attraction": dynamic_attraction,
        "predicted_satisfaction": predicted_satisfaction,
        "friction_notes": friction_notes,
        "accuracy_metrics": accuracy_metrics,
        "single_floor": single_floor,
        "family_floor": family_floor,
        "single_earner_gap": single_earner_gap,
        "female_share_pct": female_share_pct,
        "crossover_risk": crossover_risk,
        "guardrails": {
            "a_employment": guardrail_a_employment,
            "b_egalitarian": guardrail_b_egalitarian,
            "c_domestic": guardrail_c_domestic,
        },
        "scenarios": {
            "A": {"survival": scen_a_surv, "high_sat": scen_a_sat},
            "B": {"survival": scen_b_surv, "high_sat": scen_b_sat},
            "C": {"survival": scen_c_surv, "high_sat": scen_c_sat},
        },
        "recommendations": recommendations,
    }


# =============================================================================
# 5. REPORT RENDERER & OPTIONAL LOCAL EXPORT
# =============================================================================

def format_bar(pct: float, width: int = 24) -> str:
    filled = int(round(clamp(pct, 0.0, 100.0) / 100.0 * width))
    return "[" + ("#" * filled) + ("-" * (width - filled)) + f"] {pct:5.1f}%"


def print_results(ui: Style, p: RelationshipProfile, res: Dict[str, Any]) -> str:
    lines: List[str] = []

    def out(styled: str, plain: Optional[str] = None) -> None:
        print(styled)
        lines.append(plain if plain is not None else re.sub(r"\033\[[0-9;]*m", "", styled))

    clear_line_sep(ui, "STATISTICAL MODEL RESULTS & PREDICTION SUMMARY")
    comp_str = f"{res['completeness_pct']:.1f}%"
    out(
        f"  Data Completeness: {ui.bold(comp_str)} "
        f"({res['answered_core']}/{res['total_core']} inputs provided; skipped fields auto-adjusted)"
    )
    if res["answered_core"] == 0:
        out(ui.yellow("  Note: All questions were skipped, so results reflect neutral population baselines."))

    clear_line_sep(ui, "1. HEADLINE PREDICTIONS")
    static_attr_str = f"{res['static_attraction']:.2f} / 10"
    dyn_attr_str = f"Dynamic Model: {res['dynamic_attraction']:.2f} / 10"
    pred_sat_str = f"{res['predicted_satisfaction']:.2f} / 10"
    pred_sat_pct_str = f"({res['predicted_satisfaction'] * 10:.1f}%)"

    out(f"  Why You Matched (Market & Euclidean Fit):  {ui.cyan(format_bar(res['match_fit_pct']))}")
    out(
        f"  Attraction (Cold Static Filter t = 0):     {ui.dim(static_attr_str)}  "
        f"->  {ui.green(ui.bold(dyn_attr_str))}"
    )
    out(
        f"  Predicted Current Overall Satisfaction:    {ui.green(ui.bold(pred_sat_str))}  "
        f"{ui.dim(pred_sat_pct_str)}"
    )

    acc = res["accuracy_metrics"]
    if acc:
        clear_line_sep(ui, "2. MODEL ACCURACY AUDIT (VS. YOUR GROUND TRUTH)")
        if "attraction_accuracy_pct" in acc:
            attr_acc_str = f"{acc['attraction_accuracy_pct']:.1f}%"
            out(
                f"  Attraction Prediction Accuracy:    {ui.bold(attr_acc_str)} "
                f"(Predicted {res['dynamic_attraction']:.2f} vs Actual {p.actual_attraction:.2f}, Error {acc['attraction_error']:+.2f} pts)"
            )
        if "satisfaction_accuracy_pct" in acc:
            sat_acc_str = f"{acc['satisfaction_accuracy_pct']:.1f}%"
            out(
                f"  Satisfaction Prediction Accuracy:  {ui.bold(sat_acc_str)} "
                f"(Predicted {res['predicted_satisfaction']:.2f} vs Actual {p.actual_satisfaction:.2f}, Error {acc['satisfaction_error']:+.2f} pts)"
            )
        comp_acc_str = f"OVERALL VERIFIABLE MODEL ACCURACY: {acc['composite_accuracy_pct']:.1f}%"
        out(
            f"  {ui.green(ui.bold(comp_acc_str))} "
            f"(Mean Absolute Error: {acc['mae']:.2f} pts on a 10-point scale)"
        )
    else:
        clear_line_sep(ui, "2. MODEL ACCURACY AUDIT")
        out(ui.dim("  Skipped ground-truth ratings — enter your actual Attraction/Satisfaction next time to grade model accuracy."))

    clear_line_sep(ui, "3. WHY YOU MATCHED & 2.2-MONTH HALF-LIFE WEIGHTS")
    c_entry = f"{res['consensus_weight_entry']:.1f}%"
    d_entry = f"{res['dyadic_weight_entry']:.1f}%"
    c_now = f"{res['consensus_weight_now']:.1f}%"
    d_now = f"{res['dyadic_weight_now']:.1f}%"
    out(f"  At Entry: Static Rank Weight {ui.bold(c_entry)} | Live Dyadic Chemistry {ui.bold(d_entry)}")
    out(f"  Today:    Static Rank Weight {ui.bold(c_now)} | Live Dyadic Chemistry {ui.bold(d_now)}")
    if res["match_drivers"]:
        out("  Key Matching Drivers:")
        for d in res["match_drivers"]:
            out(f"    - {d}")
    if res["friction_notes"]:
        out("  Active Satisfaction Drag Factors Detected:")
        for fn in res["friction_notes"]:
            out(f"    - {ui.yellow(fn)}")

    clear_line_sep(ui, "4. ECONOMIC FLOOR & INCOME-SHIFT GUARDRAIL AUDIT")
    if res["single_earner_gap"] is not None:
        gap = res["single_earner_gap"]
        status_txt = (
            ui.green(f"Clears local family floor by +${gap:,.0f}/yr")
            if gap >= 0
            else ui.yellow(f"Short of local 1-earner family floor (~${res['family_floor']:,.0f}) by -${abs(gap):,.0f}/yr")
        )
        out(f"  Local Family Viability Floor Check:  {status_txt}")
    if res["female_share_pct"] is not None:
        f_share_str = f"{res['female_share_pct']:.1f}%"
        out(f"  Current Female Share of Household:   {ui.bold(f_share_str)} (40%-50% = status-shift zone)")
    out(f"  Future 40%-50% Crossover Risk:       {ui.bold(res['crossover_risk'])}")

    g = res["guardrails"]
    g_count_str = f"{sum(1 for v in g.values() if v)} / 3"
    out(f"  Empirical Hypogamy Guardrails Active: {ui.bold(g_count_str)}")
    out(f"    (a) Full-Time Male Employment (blocks +33% shock):  {ui.green('PASS') if g['a_employment'] else ui.red('AT RISK')}")
    out(f"    (b) Explicit Egalitarian Alignment:                 {ui.green('PASS') if g['b_egalitarian'] else ui.yellow('PARTIAL / TRADITIONAL')}")
    out(f"    (c) Genuine 50/50 Domestic & Caregiving Equity:     {ui.green('PASS') if g['c_domestic'] else ui.yellow('UNBALANCED / TRADITIONAL')}")

    clear_line_sep(ui, "5. LONG-TERM ODDS (5-10 YEAR CONDITIONAL SCENARIOS)")
    sc = res["scenarios"]
    a_surv = f"{sc['A']['survival']:.1f}%"
    a_sat = f"{sc['A']['high_sat']:.1f}%"
    b_surv = f"{sc['B']['survival']:.1f}%"
    b_sat = f"{sc['B']['high_sat']:.1f}%"
    c_surv = f"{sc['C']['survival']:.1f}%"
    c_sat = f"{sc['C']['high_sat']:.1f}%"

    out(
        f"  Scenario A (Traditional Single-Earner / Status Quo):\n"
        f"    10-Yr Marital Survival: {ui.bold(a_surv)}  |  High Satisfaction (>=7.5/10): {ui.bold(a_sat)}"
    )
    out(
        f"  Scenario B (Female Out-Earns >50% Without Resetting Norms/Chores):\n"
        f"    10-Yr Marital Survival: {ui.bold(b_surv)}  |  High Satisfaction (>=7.5/10): {ui.bold(b_sat)}"
    )
    out(
        f"  Scenario C (Clears Floor OR Activates 3 Guardrails + Cultural Compact):\n"
        f"    10-Yr Marital Survival: {ui.green(ui.bold(c_surv))}  |  High Satisfaction (>=7.5/10): {ui.green(ui.bold(c_sat))}"
    )

    clear_line_sep(ui, "6. PRACTICAL BEHAVIORAL PLAYBOOK")
    for idx, rec in enumerate(res["recommendations"], start=1):
        out(f"  {idx}. {rec}")

    clear_line_sep(ui, "WHERE QUANTITATIVE MODELING ENDS (EMPIRICAL CEILINGS)")
    out(ui.dim("  - Pre-date chemistry (>100 static traits): ~0% explained (avg trait match beta = 0.04)."))
    out(ui.dim("  - Longitudinal baseline ceiling (43 studies, N = 11,196): <=18% of follow-up satisfaction."))
    out(ui.dim("  - Active post-pairing responsiveness & conflict repair: up to 45% of relationship quality."))
    out(ui.dim("  - Cultural & breadwinning penalties are moving targets, not immutable laws."))
    clear_line_sep(ui)

    return "\n".join(lines)


def offer_local_export(ui: Style, report_text: str, profile: RelationshipProfile, results: Dict[str, Any]) -> None:
    choice = ask_choice(
        ui,
        "Would you like to save your results locally?",
        [
            ("txt", "Save readable report to 'relationship_model_report.txt'"),
            ("json", "Save raw inputs & metrics to 'relationship_model_report.json'"),
        ],
    )
    if not choice:
        return
    try:
        if choice == "txt":
            filename = "relationship_model_report.txt"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(report_text + "\n")
            print(ui.green(f"  Saved report locally to: {os.path.abspath(filename)}"))
        elif choice == "json":
            filename = "relationship_model_report.json"
            with open(filename, "w", encoding="utf-8") as f:
                json.dump({"inputs": asdict(profile), "results": results}, f, indent=2)
            print(ui.green(f"  Saved JSON data locally to: {os.path.abspath(filename)}"))
    except OSError as exc:
        print(ui.red(f"  Could not write file locally: {exc}"))


# =============================================================================
# 6. MAIN ENTRY POINT
# =============================================================================

def main() -> None:
    no_color = "--no-color" in sys.argv
    ui = Style(enabled=not no_color)

    print("\n" + ui.bold(ui.cyan("=" * 74)))
    print(ui.bold("   EVIDENCE-BASED ATTRACTION & HYPERGAMY MODEL — LOCAL CLI (FREE / MIT)"))
    print(ui.bold(ui.cyan("=" * 74)))
    print(
        "  Answer as many or as few questions as you like.\n"
        f"  {ui.green('Tip:')} Press {ui.bold('Enter')} on ANY question to skip it cleanly with no errors.\n"
        "  Everything runs 100% locally on your machine."
    )

    try:
        profile = collect_user_inputs(ui)

        print("\n" + ui.cyan("-" * 74))
        print(ui.bold(ui.green("  Ready to crunch the numbers.")))
        print(ui.cyan("-" * 74))
        try:
            input(f"  Press {ui.bold('Enter')} to calculate predictions and display your full model report...")
        except EOFError:
            pass

        print(ui.dim("\n  Crunching empirical weights, Euclidean trade-offs, and conditional odds..."))
        time.sleep(0.35)

        results = evaluate_relationship(profile)
        report_text = print_results(ui, profile, results)
        offer_local_export(ui, report_text, profile, results)
        print(ui.dim("\n  Done. Thank you for running the local attraction model.\n"))

    except KeyboardInterrupt:
        print(f"\n\n  {ui.yellow('Session exited cleanly. No data was saved.')}\n")
        sys.exit(0)


if __name__ == "__main__":
    main()