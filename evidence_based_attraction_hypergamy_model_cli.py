#!/usr/bin/env python3
"""
Evidence-Based Attraction & Hypergamy Model (Interactive CLI)
=============================================================
A free, local, zero-dependency Python 3 tool that evaluates human male-female
relationship matching, attraction, current satisfaction, and 5-10 year
conditional odds using empirical mate-selection and hypergamy research.

Key Empirical Pillars:
  1. Economic Viability Floor & ~2.2-Month Consensus Half-Life
  2. Three Guardrails for Female-Breadwinner (Income-Hypogamous) Unions
  3. Continuous Euclidean Trade-Offs vs. Hard Binary Filters (N = 4,542 dates)
  4. The 40%-50% Mid-Marriage Status-Shift & Concealed Distress Zone
  5. Active Post-Pairing Responsiveness & Differentiation (up to 45% variance)
  6. Explicit Predictive Ceilings (~0% pre-date ML, beta = 0.04, <=18% baseline)

Compatibility:
  - Pure Python 3.8+ standard library (no pip installs required).
  - Pure ASCII terminal output (safe for Windows double-click / conhost).
  - Press Enter on any question to skip cleanly with zero error messages.
"""

import ctypes
import math
import os
import re
import subprocess
import sys
import traceback
from datetime import datetime


# ---------------------------------------------------------------------------
# 1. CONSOLE ENCODING & ANSI COLOR SETUP (WINDOWS DOUBLE-CLICK SAFE)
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
# 2. ZERO-FRICTION INPUT HELPERS (ENTER ALWAYS SKIPS CLEANLY)
# ---------------------------------------------------------------------------
def clamp(val, low, high):
    """Clamp numeric value into [low, high]."""
    return max(low, min(high, val))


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
# 3. INTERACTIVE QUESTIONNAIRE (ALL 6 EMPIRICAL DOMAINS)
# ---------------------------------------------------------------------------
def collect_answers(ui):
    """Walk the user through all model inputs; every question is skippable."""
    data = {}

    print("\n" + "=" * 74)
    print(ui.bold("  EVIDENCE-BASED ATTRACTION & HYPERGAMY MODEL (CLI v2.1)"))
    print("=" * 74)
    print("  Press Enter on ANY question to skip it without errors.")
    print("  Skipped items are automatically re-weighted in the model.\n")

    # --- SECTION 1: DEMOGRAPHICS & MARKET POSITION ---
    print_section(
        ui,
        1,
        "DEMOGRAPHICS, LOOKS & EDUCATION",
        "Captures cold-market baseline traits, age gap, and educational homogamy.",
    )
    data["user_age"] = ask_float("Your age (years)", 18, 99)
    data["partner_age"] = ask_float("Partner's age (years)", 18, 99)
    data["user_looks"] = ask_float(
        "Your visual attractiveness (1-10; 5.5 = average)", 1, 10
    )
    data["partner_looks"] = ask_float(
        "Partner's visual attractiveness (1-10; 5.5 = average)", 1, 10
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

    # --- SECTION 2: MEETING CHANNEL & 2.2-MONTH HALF-LIFE ---
    print_section(
        ui,
        2,
        "MEETING CHANNEL & EXPOSURE TIMELINE",
        "Measures cold-filter (t = 0) vs. recurring social chemistry (~2.2-mo half-life).",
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

    # --- SECTION 3: ECONOMIC VIABILITY FLOOR & TIMELINE FIT ---
    print_section(
        ui,
        3,
        "INCOME, VIABILITY FLOOR & FAMILY TIMELINE",
        "Compares earnings against local living costs and marriage/children alignment.",
    )
    data["user_full_time"] = ask_yes_no(
        "Are you steadily employed full-time (W-2 or stable business)?"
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
        "Do YOU also want marriage and children on her/his timeline?"
    )

    # --- SECTION 4: CORE FLOORS, PROVIDER NORMS & GUARDRAILS ---
    print_section(
        ui,
        4,
        "CORE TRAIT FLOORS, PROVIDER NORMS & DOMESTIC EQUITY",
        "Evaluates Euclidean baseline floors and the 3 female-breadwinner guardrails.",
    )
    data["floor_kindness"] = ask_float(
        "Core Floor - Kindness / Warmth (1-10)", 1, 10
    )
    data["floor_reliability"] = ask_float(
        "Core Floor - Reliability / Follow-through (1-10)", 1, 10
    )
    data["floor_stability"] = ask_float(
        "Core Floor - Emotional Stability (1-10)", 1, 10
    )
    data["floor_values"] = ask_float(
        "Core Floor - Shared Core Values & Lifestyle Fit (1-10)", 1, 10
    )
    data["expects_male_higher"] = ask_yes_no(
        "Does the female partner expect the male partner to earn more?"
    )
    data["comfortable_provider"] = ask_yes_no(
        "Are you emotionally comfortable with that income expectation (no hidden stress)?"
    )
    chore_opts = [
        ("low", "Minimal / mostly partner handles household tasks (<30% yours)"),
        ("partial", "Partial help (e.g. dishes, trash, occasional errands ~30-44%)"),
        ("equal", "True 50/50 domestic & mental-load equity"),
        ("majority", "You handle the majority (>55%) of domestic tasks"),
    ]
    data["domestic_split"] = ask_choice(
        "How is domestic / household labor currently split?", chore_opts
    )
    crossover_opts = [
        ("low", "Low (<25% chance partner out-earns you)"),
        ("medium", "Moderate (25%-60% chance)"),
        ("high", "High (>60% chance partner crosses >50% of household income)"),
    ]
    data["crossover_likelihood"] = ask_choice(
        "How likely is your partner to out-earn you in the next 3-7 years?",
        crossover_opts,
    )
    data["wants_traditional_mom"] = ask_yes_no(
        "Does your partner prefer a traditional mother / homemaker role once kids arrive?"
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

    # --- SECTION 6: POST-PAIRING QUALITY & OPTIONAL GROUND TRUTH ---
    print_section(
        ui,
        6,
        "POST-PAIRING RESPONSIVENESS & OPTIONAL ACCURACY BENCHMARK",
        "Measures active relational drivers (<=45% variance) and optional ground truth.",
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
    data["actual_attraction"] = ask_float(
        "[Optional Benchmark] Your ACTUAL sexual satisfaction / attraction right now (1-10)",
        1,
        10,
        hint="Used ONLY to grade model accuracy; skipped cleanly if left blank",
    )
    data["actual_satisfaction"] = ask_float(
        "[Optional Benchmark] Your ACTUAL overall relationship satisfaction right now (1-10)",
        1,
        10,
        hint="Used ONLY to grade model accuracy; skipped cleanly if left blank",
    )

    return data


# ---------------------------------------------------------------------------
# 4. CORE STATISTICAL MODEL ENGINE (MATCHES README LATEX EQUATIONS 1-TO-1)
# ---------------------------------------------------------------------------
def evaluate_model(raw):
    """
    Compute matching fit, static vs. dynamic attraction, predicted satisfaction,
    guardrail status, 5-10 year conditional odds, and accuracy against ground truth.
    """
    total_fields = len(raw)
    answered_fields = sum(1 for v in raw.values() if v is not None)
    completeness = (answered_fields / total_fields) * 100.0 if total_fields else 0.0

    # Safe defaults for skipped fields (keeps model neutral when unknown)
    u_age = raw["user_age"] if raw["user_age"] is not None else 30.0
    p_age = raw["partner_age"] if raw["partner_age"] is not None else 30.0
    u_looks = raw["user_looks"] if raw["user_looks"] is not None else 5.5
    p_looks = raw["partner_looks"] if raw["partner_looks"] is not None else 5.5

    edu_rank = {"hs": 1, "assoc": 2, "bach": 3, "grad": 4}
    u_edu_r = edu_rank.get(raw["user_edu"], 3)
    p_edu_r = edu_rank.get(raw["partner_edu"], 3)
    edu_match = (raw["user_edu"] is not None and raw["partner_edu"] is not None and u_edu_r == p_edu_r)

    channel = raw["meet_channel"] or "hybrid"
    t_pre = raw["months_pre_dating"]
    if t_pre is None:
        t_pre = 0.0 if channel == "app" else (3.0 if channel == "social" else 0.5)
    t_rel = raw["months_together"] if raw["months_together"] is not None else 6.0
    t_total = t_pre + t_rel

    # Half-life decay weights: W_static(t) = 0.5^(t / 2.2)
    w_static_init = 0.5 ** (t_pre / 2.2)
    w_dyadic_init = 1.0 - w_static_init
    w_static_now = 0.5 ** (t_total / 2.2)
    w_dyadic_now = 1.0 - w_static_now

    # Economic inputs & local viability floors
    ft_employed = True if raw["user_full_time"] is None else raw["user_full_time"]
    u_inc = raw["user_income"] if raw["user_income"] is not None else 55000.0
    p_inc = raw["partner_income"] if raw["partner_income"] is not None else 40000.0
    single_floor = raw["local_single_floor"] if raw["local_single_floor"] is not None else 50000.0
    family_floor = raw["local_family_floor"] if raw["local_family_floor"] is not None else 85000.0

    total_inc = u_inc + p_inc
    partner_share = (p_inc / total_inc) if total_inc > 0 else 0.0
    single_floor_ratio = u_inc / single_floor if single_floor > 0 else 1.0
    family_floor_ratio = u_inc / family_floor if family_floor > 0 else 1.0

    # Core Floors (1-10)
    f_kind = raw["floor_kindness"] if raw["floor_kindness"] is not None else 7.0
    f_rel = raw["floor_reliability"] if raw["floor_reliability"] is not None else 7.0
    f_stab = raw["floor_stability"] if raw["floor_stability"] is not None else 7.0
    f_val = raw["floor_values"] if raw["floor_values"] is not None else 7.0
    f_other_mean = (f_kind + f_rel + f_stab) / 3.0
    f_all_mean = (f_kind + f_rel + f_stab + f_val) / 4.0

    # Active Post-Pairing Responsiveness (1-10)
    r_comm = raw["rel_commitment"] if raw["rel_commitment"] is not None else 7.0
    r_appr = raw["rel_appreciation"] if raw["rel_appreciation"] is not None else 7.0
    r_conf = raw["rel_conflict"] if raw["rel_conflict"] is not None else 7.0
    r_core = (r_comm + r_appr + r_conf) / 3.0

    # Norms, domestic split & crossover risk
    expects_more = False if raw["expects_male_higher"] is None else raw["expects_male_higher"]
    comfortable_prov = True if raw["comfortable_provider"] is None else raw["comfortable_provider"]
    dom_split = raw["domestic_split"] or "partial"
    dom_equity_ok = dom_split in ("equal", "majority")
    egalitarian_ok = bool(raw["explicit_egalitarian"]) if raw["explicit_egalitarian"] is not None else (not expects_more)

    crossover = raw["crossover_likelihood"]
    if crossover is None:
        if raw["partner_quant_track"]:
            crossover = "high"
        elif partner_share >= 0.45:
            crossover = "high"
        else:
            crossover = "medium"
    elif raw["partner_quant_track"] and crossover == "low":
        crossover = "medium"

    wants_trad_mom = bool(raw["wants_traditional_mom"]) if raw["wants_traditional_mom"] is not None else False
    timeline_aligned = True if raw["timeline_aligned"] is None else raw["timeline_aligned"]
    cross_cult = bool(raw["cross_cultural"]) if raw["cross_cultural"] is not None else False
    parental_bar = bool(raw["parental_barrier"]) if raw["parental_barrier"] is not None else False
    perm_norm = bool(raw["family_permanence_norm"]) if raw["family_permanence_norm"] is not None else cross_cult

    # -----------------------------------------------------------------------
    # A. WHY YOU MATCHED (EUCLIDEAN COMPENSATORY FIT SCORE, 0-100%)
    # -----------------------------------------------------------------------
    match_score = 52.0
    match_reasons = []

    if edu_match:
        match_score += 12.0
        match_reasons.append("Educational homogamy (matched degree tier)")
    elif abs(u_edu_r - p_edu_r) >= 2:
        match_score -= 6.0

    if timeline_aligned:
        match_score += 15.0
        match_reasons.append("Aligned marriage & children timeline")
    else:
        match_score -= 22.0
        match_reasons.append("MAJOR FRICTION: Unaligned marriage/children timeline")

    if u_inc > p_inc and ft_employed:
        match_score += 8.0
        match_reasons.append("Relative male hypergamy cleared right now (M > F income)")
    elif not ft_employed:
        match_score -= 14.0
        match_reasons.append("Below full-time employment viability floor")

    if f_all_mean >= 6.5:
        match_score += 7.0
        match_reasons.append("Baseline character floors cleared (kindness, reliability, stability)")
    else:
        match_score -= 10.0

    # Compensatory Euclidean trade-off (Prediction 3)
    age_diff = u_age - p_age  # negative means partner is older
    if abs(u_looks - p_looks) >= 0.8 or age_diff < -1.5:
        match_score += 4.0
        match_reasons.append(
            "Compensatory Euclidean trade-off (relaxed rigid proxy caps for high commitment/fit)"
        )
    if cross_cult and p_age >= 30 and u_edu_r >= 4:
        match_score += 3.0
        match_reasons.append(
            "Cross-market hypergamic arbitrage (escaping rigid home-market age/status cutoffs)"
        )

    match_pct = clamp(match_score, 10.0, 98.0)

    # -----------------------------------------------------------------------
    # B. STATIC COLD ATTRACTION vs. DYNAMIC POST-HALF-LIFE ATTRACTION (1-10)
    # -----------------------------------------------------------------------
    # Static t=0 filter relies heavily on visible profile traits
    static_attraction = clamp(0.65 * p_looks + 0.35 * u_looks - 0.50, 2.0, 9.5)

    # Dynamic attraction integrates active responsiveness, shared values, & half-life
    dynamic_attraction = clamp(
        0.32 * static_attraction
        + 0.48 * r_core
        + 0.20 * f_val
        + 0.15 * (w_dyadic_now - 0.5),
        1.5,
        9.8,
    )

    # -----------------------------------------------------------------------
    # C. PREDICTED CURRENT OVERALL SATISFACTION (1-10)
    # -----------------------------------------------------------------------
    sat_base = (
        0.45 * r_core
        + 0.25 * dynamic_attraction
        + 0.15 * f_other_mean
        + 0.15 * f_val
    )

    # Economic floor drag (steep penalty below single-adult self-sufficiency floor)
    single_shortfall = max(0.0, 1.0 - single_floor_ratio)
    econ_drag = -2.2 * (single_shortfall ** 1.3)
    if not ft_employed:
        econ_drag -= 0.85

    # Provider stress drag (only if uncomfortable with provider expectation)
    provider_drag = -0.75 if (expects_more and not comfortable_prov) else 0.0

    # Active 40%-50% unbuffered share drag right now (if partner already earns >=40%)
    share_drag = 0.0
    if partner_share >= 0.40 and not egalitarian_ok:
        share_drag = -0.45 if partner_share < 0.50 else -0.90

    # Cross-cultural & parental script distance drag (shrinks as Shared Values -> 8+)
    cult_drag = 0.0
    if cross_cult:
        cult_drag = -0.35 - 0.10 * max(0.0, 8.0 - f_val)
        if parental_bar:
            cult_drag -= 0.10

    timeline_drag = 0.0 if timeline_aligned else -1.40

    pred_satisfaction = clamp(
        sat_base + econ_drag + provider_drag + share_drag + cult_drag + timeline_drag,
        1.0,
        9.8,
    )

    # -----------------------------------------------------------------------
    # D. MODEL ACCURACY BENCHMARK (WHEN GROUND TRUTH IS PROVIDED)
    # -----------------------------------------------------------------------
    errors = []
    attr_err = None
    attr_acc = None
    sat_err = None
    sat_acc = None

    if raw["actual_attraction"] is not None:
        attr_err = dynamic_attraction - raw["actual_attraction"]
        attr_acc = max(0.0, (1.0 - abs(attr_err) / 10.0) * 100.0)
        errors.append(abs(attr_err))

    if raw["actual_satisfaction"] is not None:
        sat_err = pred_satisfaction - raw["actual_satisfaction"]
        sat_acc = max(0.0, (1.0 - abs(sat_err) / 10.0) * 100.0)
        errors.append(abs(sat_err))

    mae = (sum(errors) / len(errors)) if errors else None
    overall_acc = (
        max(0.0, (1.0 - mae / 10.0) * 100.0) if mae is not None else None
    )

    # -----------------------------------------------------------------------
    # E. THREE GUARDRAILS & 5-10 YEAR CONDITIONAL ODDS (SCENARIOS A, B, C)
    # -----------------------------------------------------------------------
    guardrails = {
        "full_time_work": ft_employed,
        "egalitarian_alignment": egalitarian_ok,
        "domestic_equity": dom_equity_ok,
    }
    guardrail_count = sum(1 for met in guardrails.values() if met)

    # Baseline 10-year survival & high-satisfaction anchor from active processes
    base_surv = clamp(
        56.0 + 2.8 * (r_core - 5.0) + 1.8 * (f_val - 5.0) + 1.2 * (r_comm - 5.0),
        25.0,
        90.0,
    )
    base_high_sat = clamp(
        48.0 + 4.2 * (r_core - 5.0) + 3.2 * (f_val - 5.0) + 1.5 * (dynamic_attraction - 5.0),
        18.0,
        88.0,
    )

    # Demographic & structural modifiers
    age_surv_adj = -3.5 if age_diff < -2.0 else 0.0
    age_sat_adj = -2.5 if age_diff < -2.0 else 0.0
    timeline_surv_adj = 0.0 if timeline_aligned else -22.0
    timeline_sat_adj = 0.0 if timeline_aligned else -28.0

    # Cross-cultural stability vs. unnegotiated friction
    cult_surv_adj = 1.5 if (cross_cult and perm_norm and r_comm >= 8.0) else (-2.5 if cross_cult else 0.0)
    cult_sat_adj = -5.5 if (cross_cult and f_val < 7.5) else (-2.0 if cross_cult else 0.0)

    # Scenario A: Traditional single-earner on current male income vs. local family floor
    fam_shortfall = max(0.0, 1.0 - family_floor_ratio)
    unemp_surv_pen = 0.0 if ft_employed else -22.0  # Reflects +33% divorce hazard
    unemp_sat_pen = 0.0 if ft_employed else -24.0

    scen_a_surv = clamp(
        base_surv + age_surv_adj + timeline_surv_adj + cult_surv_adj
        - 18.0 * fam_shortfall + unemp_surv_pen,
        15.0,
        92.0,
    )
    scen_a_sat = clamp(
        base_high_sat + age_sat_adj + timeline_sat_adj + cult_sat_adj
        - 52.0 * fam_shortfall + unemp_sat_pen,
        10.0,
        90.0,
    )

    # Scenario B: Partner out-earns >50% WITHOUT resetting norms & chores
    missing_b_c = (0 if egalitarian_ok else 1) + (0 if dom_equity_ok else 1)
    trad_mom_clash = -4.0 if wants_trad_mom else 0.0
    scen_b_surv = clamp(
        base_surv + age_surv_adj + timeline_surv_adj + cult_surv_adj
        - 4.5 * missing_b_c + unemp_surv_pen,
        15.0,
        92.0,
    )
    scen_b_sat = clamp(
        base_high_sat + age_sat_adj + timeline_sat_adj + cult_sat_adj
        - 11.0 * missing_b_c + trad_mom_clash + unemp_sat_pen,
        10.0,
        90.0,
    )

    # Scenario C: Clears local family floor OR activates all 3 guardrails + cultural compact
    scen_c_surv = clamp(
        base_surv + age_surv_adj + timeline_surv_adj + 13.0,
        25.0,
        94.0,
    )
    scen_c_sat = clamp(
        base_high_sat + age_sat_adj + timeline_sat_adj + 15.0,
        20.0,
        92.0,
    )

    # Sensitivity Check: What if Shared Values (f_val) moves up to 8.0?
    val_boost_preview = None
    if f_val < 7.8:
        delta_v = 8.0 - f_val
        boosted_attr = clamp(dynamic_attraction + 0.20 * delta_v, 1.5, 9.8)
        boosted_cult_gain = (0.10 * delta_v) if cross_cult else 0.0
        boosted_sat = clamp(
            pred_satisfaction + 0.15 * delta_v + 0.25 * (boosted_attr - dynamic_attraction) + boosted_cult_gain,
            1.0,
            9.8,
        )
        val_boost_preview = {
            "from_val": f_val,
            "to_val": 8.0,
            "new_attr": boosted_attr,
            "new_sat": boosted_sat,
            "new_a_surv": clamp(scen_a_surv + 1.8 * delta_v, 15.0, 92.0),
            "new_a_sat": clamp(scen_a_sat + 3.2 * delta_v + (3.5 if cross_cult else 0.0), 10.0, 90.0),
            "new_c_surv": clamp(scen_c_surv + 1.5 * delta_v, 25.0, 94.0),
            "new_c_sat": clamp(scen_c_sat + 2.8 * delta_v, 20.0, 92.0),
        }

    # -----------------------------------------------------------------------
    # F. TAILORED BEHAVIORAL PLAYBOOK RECOMMENDATIONS
    # -----------------------------------------------------------------------
    recs = []
    if family_floor_ratio < 0.90:
        gap_usd = max(0.0, family_floor - u_inc)
        recs.append(
            f"Close the local family viability floor: current income is ~${gap_usd:,.0f}/yr "
            f"below the local 1-earner family floor (${family_floor:,.0f}). Build a 3-5 yr "
            f"income growth plan, budget dual-income, or consider a lower-COL area."
        )
    if crossover in ("medium", "high") and (not egalitarian_ok or not dom_equity_ok):
        recs.append(
            "Pre-50% Status-Shift Renegotiation (Prediction 4): Because partner earnings may "
            "cross 50%, explicitly equalize household labor & parental leave BEFORE income inverts "
            "and check in openly on unvoiced provider stress past the 40% share mark."
        )
    if f_val < 7.5:
        recs.append(
            f"Lift Shared Values ({f_val:.1f} -> 8.0+): Prioritize open alignment on city vs. "
            f"suburban lifestyle, parenting expectations, and family/cultural rituals."
        )
    if cross_cult and parental_bar:
        recs.append(
            "Cross-Cultural & Parental Bridge: Learn key warm greetings in your partner's parents' "
            "language and align early on in-law visits, postpartum traditions, and financial norms."
        )
    if dynamic_attraction < 7.8 and r_core >= 8.0:
        recs.append(
            "Differentiation & Polarity (Prediction 5): Your warmth and commitment are strong; "
            "avoid defaulting to passive agreement. Mix curiosity with playful confidence and "
            "independent personal momentum to protect erotic desire."
        )
    if not timeline_aligned:
        recs.append(
            "Urgent Timeline Alignment: Unaligned marriage/children goals are the single steepest "
            "structural predictor of breakup; resolve this explicitly before deepening commitment."
        )
    if not recs:
        recs.append(
            "Sustain Active Responsiveness (Prediction 5): Keep investing in appreciation, "
            "constructive conflict repair, and personal autonomy so initial fit does not decay."
        )

    return {
        "answered_fields": answered_fields,
        "total_fields": total_fields,
        "completeness": completeness,
        "match_pct": match_pct,
        "match_reasons": match_reasons,
        "w_static_init": w_static_init * 100.0,
        "w_dyadic_init": w_dyadic_init * 100.0,
        "w_static_now": w_static_now * 100.0,
        "w_dyadic_now": w_dyadic_now * 100.0,
        "t_total": t_total,
        "static_attraction": static_attraction,
        "dynamic_attraction": dynamic_attraction,
        "pred_satisfaction": pred_satisfaction,
        "actual_attraction": raw["actual_attraction"],
        "actual_satisfaction": raw["actual_satisfaction"],
        "attr_err": attr_err,
        "attr_acc": attr_acc,
        "sat_err": sat_err,
        "sat_acc": sat_acc,
        "mae": mae,
        "overall_acc": overall_acc,
        "user_income": u_inc,
        "partner_income": p_inc,
        "partner_share": partner_share * 100.0,
        "single_floor": single_floor,
        "family_floor": family_floor,
        "single_floor_ratio": single_floor_ratio * 100.0,
        "family_floor_ratio": family_floor_ratio * 100.0,
        "guardrails": guardrails,
        "guardrail_count": guardrail_count,
        "crossover": crossover,
        "scen_a_surv": scen_a_surv,
        "scen_a_sat": scen_a_sat,
        "scen_b_surv": scen_b_surv,
        "scen_b_sat": scen_b_sat,
        "scen_c_surv": scen_c_surv,
        "scen_c_sat": scen_c_sat,
        "val_boost_preview": val_boost_preview,
        "recommendations": recs,
    }


# ---------------------------------------------------------------------------
# 5. REPORT RENDERER (RETURNS PLAIN ASCII COPY FOR .TXT EXPORT)
# ---------------------------------------------------------------------------
def render_results(ui, res):
    """Print colorized results to terminal and return clean plain-text report."""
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
    comp_line = (
        f"  Data Completeness: {res['answered_fields']}/{res['total_fields']} "
        f"questions answered ({res['completeness']:.0f}%)"
    )
    emit(ui.dim(comp_line), comp_line)

    # 1. Why You Matched
    sep("1. WHY YOU MATCHED & CONSENSUS HALF-LIFE")
    match_s = f"{res['match_pct']:.1f}%"
    emit(
        f"  Structural Match Alignment Score:  {ui.green(ui.bold(match_s))}",
        f"  Structural Match Alignment Score:  {match_s}",
    )
    emit(
        f"  Initial Channel Weight (at meet):  "
        f"{res['w_static_init']:.1f}% Static Rank  |  {res['w_dyadic_init']:.1f}% Live Chemistry"
    )
    emit(
        f"  Current Weight ({res['t_total']:.1f} mos total):   "
        f"{res['w_static_now']:.1f}% Static Rank  |  {res['w_dyadic_now']:.1f}% Live Chemistry"
    )
    emit("  Key Matching Drivers:")
    for reason in res["match_reasons"]:
        emit(f"    * {reason}")

    # 2. Attraction & Current Satisfaction
    sep("2. ATTRACTION & CURRENT SATISFACTION PREDICTIONS")
    stat_attr_s = f"{res['static_attraction']:.2f} / 10"
    dyn_attr_s = f"{res['dynamic_attraction']:.2f} / 10"
    pred_sat_s = f"{res['pred_satisfaction']:.2f} / 10"

    emit(
        f"  Attraction (Cold Static Filter t = 0):     {ui.dim(stat_attr_s)}  (naive static baseline)",
        f"  Attraction (Cold Static Filter t = 0):     {stat_attr_s}  (naive static baseline)",
    )
    emit(
        f"  Attraction (Full Dynamic Model):           {ui.bold(dyn_attr_s)}",
        f"  Attraction (Full Dynamic Model):           {dyn_attr_s}",
    )
    emit(
        f"  Predicted Current Overall Satisfaction:    {ui.bold(pred_sat_s)}",
        f"  Predicted Current Overall Satisfaction:    {pred_sat_s}",
    )

    # 3. Ground Truth Accuracy Scorecard
    sep("3. MODEL ACCURACY SCORECARD (VS. YOUR GROUND TRUTH)")
    if res["overall_acc"] is not None:
        if res["actual_attraction"] is not None:
            a_acc_s = f"{res['attr_acc']:.1f}%"
            emit(
                f"  Attraction Accuracy:    {ui.green(a_acc_s)}  "
                f"(Predicted {res['dynamic_attraction']:.2f} vs. Actual {res['actual_attraction']:.2f}, "
                f"Error {res['attr_err']:+.2f})",
                f"  Attraction Accuracy:    {a_acc_s}  "
                f"(Predicted {res['dynamic_attraction']:.2f} vs. Actual {res['actual_attraction']:.2f}, "
                f"Error {res['attr_err']:+.2f})",
            )
        if res["actual_satisfaction"] is not None:
            s_acc_s = f"{res['sat_acc']:.1f}%"
            emit(
                f"  Satisfaction Accuracy:  {ui.green(s_acc_s)}  "
                f"(Predicted {res['pred_satisfaction']:.2f} vs. Actual {res['actual_satisfaction']:.2f}, "
                f"Error {res['sat_err']:+.2f})",
                f"  Satisfaction Accuracy:  {s_acc_s}  "
                f"(Predicted {res['pred_satisfaction']:.2f} vs. Actual {res['actual_satisfaction']:.2f}, "
                f"Error {res['sat_err']:+.2f})",
            )
        ov_acc_s = f"{res['overall_acc']:.1f}%"
        emit(
            f"  Overall Model Accuracy: {ui.bold(ui.green(ov_acc_s))}  "
            f"(Mean Absolute Error: {res['mae']:.2f} pts on a 10-pt scale)",
            f"  Overall Model Accuracy: {ov_acc_s}  "
            f"(Mean Absolute Error: {res['mae']:.2f} pts on a 10-pt scale)",
        )
    else:
        emit("  (Ground-truth benchmark questions were skipped; no error score calculated.)")

    # 4. Economic Floor & Three-Guardrail Audit
    sep("4. ECONOMIC VIABILITY FLOOR & 3-GUARDRAIL AUDIT")
    emit(
        f"  Your Income vs. Local 1-Adult Floor:  "
        f"${res['user_income']:,.0f} / ${res['single_floor']:,.0f} ({res['single_floor_ratio']:.1f}%)"
    )
    emit(
        f"  Your Income vs. Local Family Floor:   "
        f"${res['user_income']:,.0f} / ${res['family_floor']:,.0f} ({res['family_floor_ratio']:.1f}%)"
    )
    emit(
        f"  Partner Current Share of Income:      "
        f"{res['partner_share']:.1f}%  |  Future >50% Crossover Risk: {res['crossover'].upper()}"
    )

    g = res["guardrails"]
    g1_tag = "MET" if g["full_time_work"] else "MISSING (+33% divorce risk)"
    g2_tag = "MET" if g["egalitarian_alignment"] else "MISSING (distress risk)"
    g3_tag = "MET" if g["domestic_equity"] else "MISSING (2nd-shift risk)"
    emit(f"  Female-Breadwinner Guardrails Active: {res['guardrail_count']} / 3")
    emit(f"    (a) Full-Time Male Employment:      [{g1_tag}]")
    emit(f"    (b) Explicit Egalitarian Norms:     [{g2_tag}]")
    emit(f"    (c) True 50/50 Domestic Equity:     [{g3_tag}]")

    # 5. Conditional 5-10 Year Odds
    sep("5. CONDITIONAL 5-10 YEAR ODDS (BOUNDED BY EMPIRICAL CEILINGS)")
    a_surv_s = f"{res['scen_a_surv']:.1f}%"
    a_sat_s = f"{res['scen_a_sat']:.1f}%"
    b_surv_s = f"{res['scen_b_surv']:.1f}%"
    b_sat_s = f"{res['scen_b_sat']:.1f}%"
    c_surv_s = f"{res['scen_c_surv']:.1f}%"
    c_sat_s = f"{res['scen_c_sat']:.1f}%"

    emit(f"  Scenario A - Traditional Single-Earner on Current Income (${res['user_income']:,.0f}):")
    emit(
        f"    Est. 10-Yr Survival: {ui.bold(a_surv_s)}  |  Est. High Satisfaction (>=7.5/10): {ui.bold(a_sat_s)}",
        f"    Est. 10-Yr Survival: {a_surv_s}  |  Est. High Satisfaction (>=7.5/10): {a_sat_s}",
    )

    emit("\n  Scenario B - Partner Out-Earns >50% WITHOUT Resetting Norms & Chores:")
    emit(
        f"    Est. 10-Yr Survival: {ui.bold(b_surv_s)}  |  Est. High Satisfaction (>=7.5/10): {ui.bold(b_sat_s)}",
        f"    Est. 10-Yr Survival: {b_surv_s}  |  Est. High Satisfaction (>=7.5/10): {b_sat_s}",
    )

    emit("\n  Scenario C - Clears Local Family Floor OR Activates All 3 Guardrails:")
    emit(
        f"    Est. 10-Yr Survival: {ui.green(ui.bold(c_surv_s))}  |  Est. High Satisfaction (>=7.5/10): {ui.green(ui.bold(c_sat_s))}",
        f"    Est. 10-Yr Survival: {c_surv_s}  |  Est. High Satisfaction (>=7.5/10): {c_sat_s}",
    )

    if res["val_boost_preview"] is not None:
        vb = res["val_boost_preview"]
        emit(
            f"\n  Sensitivity Check (If Shared Values lifts from {vb['from_val']:.1f} -> {vb['to_val']:.1f}):"
        )
        emit(
            f"    Dynamic Attraction -> {vb['new_attr']:.2f}/10  |  Current Satisfaction -> {vb['new_sat']:.2f}/10"
        )
        emit(
            f"    Scenario A Odds -> {vb['new_a_surv']:.1f}% surv / {vb['new_a_sat']:.1f}% high sat"
        )
        emit(
            f"    Scenario C Odds -> {vb['new_c_surv']:.1f}% surv / {vb['new_c_sat']:.1f}% high sat"
        )

    # 6. Actionable Playbook
    sep("6. TAILORED ACTION PLAYBOOK")
    for idx, rec in enumerate(res["recommendations"], start=1):
        emit(f"  {idx}. {rec}")

    # 7. Where Quantitative Modeling Ends
    sep("7. WHERE QUANTITATIVE MODELING ENDS (EMPIRICAL CEILINGS)")
    emit("  * Pre-Date Chemistry Ceiling:  ~0% variance (>100 ML vars); trait-match avg beta = 0.04.")
    emit("  * Baseline Trajectory Ceiling: <=18% follow-up variance across 43 studies (N = 11,196).")
    emit("  * Active Relationship Lever:   <=45% quality explained by ongoing responsiveness & repair.")
    emit("  * Cultural Plasticity:         Female-breadwinner penalties are shifting, not fixed laws.")
    emit("=" * 74)

    return "\n".join(plain_lines) + "\n"


# ---------------------------------------------------------------------------
# 6. CUSTOM .TXT SAVE & FILE OPENER (NO JSON OPTION)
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
# 7. MAIN ENTRY POINT (KEEPS WINDOW OPEN AFTER ENTER)
# ---------------------------------------------------------------------------
def main():
    """Run questionnaire, crunch numbers on Enter, display/save, stay open."""
    configure_console_encoding()
    use_color = "--no-color" not in sys.argv
    ui = TerminalUI(use_color=use_color)

    answers = collect_answers(ui)

    print("\n" + "=" * 74)
    print(ui.bold(ui.green("  Ready to crunch the numbers.")))
    print("=" * 74)
    input("  Press Enter to compute your results...")

    results = evaluate_model(answers)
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
    except Exception:
        print("\n" + "=" * 74)
        print("  UNEXPECTED ERROR - Details below:")
        print("=" * 74)
        traceback.print_exc()
        try:
            input("\n  Press Enter to close this window...")
        except Exception:
            pass