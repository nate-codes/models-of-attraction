#!/usr/bin/env python3
"""
Exact Python <-> JavaScript Parity Verification (tests/verify_friendship_parity.py)
===================================================================================
Extracts the pure JS calculation engine embedded inside `friendships.html`
(between BEGIN_PURE_MODEL_ENGINE and END_PURE_MODEL_ENGINE), executes >= 14
deterministic synthetic test fixtures through BOTH `male_friendship_model_cli.py`
and Node.js, and asserts every numeric, string, list, and registry output
matches within 1e-6.

Also verifies:
  - 1:1 `PARAMETERS` registry key/value/tier parity between Python and JS
  - 1:1 `ALL_INPUT_KEYS` parity between Python and JS
  - Zero external CDN/network URLs inside `friendships.html` (offline-safe check)

NOTE ON FIXTURES:
All numerical trait ratings, hours, and incomes below are explicitly synthetic
test vectors designed to cover boundary conditions; they are not survey data.
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import male_friendship_model_cli as fm


HTML_PATH = os.path.join(REPO_ROOT, "friendships.html")
TOL = 1e-6

# >= 14 deterministic synthetic test fixtures covering every required scenario
FIXTURES = [
    {
        "name": "01_activity_zero_hours_step",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "ACTIVITY",
            "origin_channel": "gym_sport_club",
            "user_loyalty": 7.0,
            "friend_loyalty": 6.5,
            "user_agency": 7.0,
            "friend_agency": 7.5,
            "friend_humor": 8.0,
            "values_alignment": 6.0,
            "months_known": 0.0,
            "shared_hours_total": 0.0,
            "interaction_mode": "shared_activity",
            "recurring_ritual": True,
        },
    },
    {
        "name": "02_activity_trust_breach_dampened",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "ACTIVITY",
            "user_loyalty": 8.0,
            "friend_loyalty": 3.0,
            "betrayal_flag": True,
            "user_agency": 7.0,
            "friend_agency": 7.5,
            "friend_humor": 8.5,
            "values_alignment": 6.5,
            "shared_hours_total": 25.0,
            "interaction_mode": "shared_activity",
            "group_club_anchor": True,
        },
    },
    {
        "name": "03_core_early_trust_breach_severe",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "CORE",
            "user_loyalty": 8.0,
            "friend_loyalty": 3.0,
            "betrayal_flag": True,
            "user_agency": 7.0,
            "friend_agency": 7.5,
            "friend_humor": 8.5,
            "values_alignment": 6.5,
            "shared_hours_total": 25.0,
            "interaction_mode": "shared_activity",
            "bond_camaraderie": 7.5,
            "bond_vulnerability": 3.0,
        },
    },
    {
        "name": "04_core_t0_smooth_exact_initial_fit",
        "scoring": "euclidean",
        "decay_mode": "smooth",
        "answers": {
            "friendship_context": "CORE",
            "user_loyalty": 7.5,
            "friend_loyalty": 8.0,
            "user_agency": 6.5,
            "friend_agency": 7.5,
            "friend_humor": 7.0,
            "values_alignment": 7.5,
            "shared_hours_total": 0.0,
            "months_known": 0.0,
            "monthly_hours_together": 0.0,
            "bond_camaraderie": 9.0,
            "bond_vulnerability": 9.0,
            "maint_reciprocity": 9.0,
            "maint_support": 9.0,
            "maint_repair": 9.0,
        },
    },
    {
        "name": "05_core_halo_and_shared_ordeal_35h",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "CORE",
            "origin_channel": "military_team_ordeal",
            "user_loyalty": 7.0,
            "friend_loyalty": 8.5,
            "user_agency": 6.5,
            "friend_agency": 9.2,
            "friend_humor": 8.0,
            "values_alignment": 7.5,
            "shared_hours_total": 35.0,
            "shared_ordeal": True,
            "interaction_mode": "shared_activity",
            "recurring_ritual": True,
            "bond_camaraderie": 8.5,
            "bond_vulnerability": 7.0,
            "actual_bond": 8.4,
            "actual_satisfaction": 8.0,
        },
    },
    {
        "name": "06_core_established_260h_offsets_modest_traits",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "CORE",
            "origin_channel": "college_uni",
            "user_age": 31,
            "friend_age": 32,
            "user_loyalty": 8.0,
            "friend_loyalty": 8.5,
            "user_agency": 6.5,
            "friend_agency": 5.5,
            "friend_humor": 7.5,
            "values_alignment": 7.8,
            "months_known": 48.0,
            "monthly_hours_together": 6.0,
            "interaction_mode": "shared_activity",
            "recurring_ritual": True,
            "group_club_anchor": True,
            "geographic_distance": "local",
            "maint_reciprocity": 8.5,
            "maint_support": 8.5,
            "maint_repair": 8.0,
            "bond_camaraderie": 9.0,
            "bond_vulnerability": 8.5,
            "actual_bond": 8.8,
            "actual_satisfaction": 8.6,
            "checkin_shared_doing": 8.5,
            "checkin_crisis_safety": 9.0,
            "checkin_partner_bridge": True,
        },
    },
    {
        "name": "07_rivalry_zero_vs_status_gap",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "CORE",
            "user_status": 5.0,
            "friend_status": 9.0,
            "status_rivalry": 0.0,
            "pre_status_bond": False,
            "user_income": 55000,
            "friend_income": 220000,
            "shared_hours_total": 120.0,
            "friend_loyalty": 8.0,
            "values_alignment": 7.5,
            "bond_camaraderie": 8.0,
            "bond_vulnerability": 7.5,
        },
    },
    {
        "name": "08_rivalry_high_pre_status_false",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "CORE",
            "user_status": 5.0,
            "friend_status": 9.0,
            "status_rivalry": 0.9,
            "pre_status_bond": False,
            "user_income": 55000,
            "friend_income": 220000,
            "money_friction": True,
            "shared_hours_total": 120.0,
            "friend_loyalty": 7.0,
            "values_alignment": 6.5,
            "bond_camaraderie": 7.0,
            "bond_vulnerability": 6.0,
            "actual_satisfaction": 4.8,
        },
    },
    {
        "name": "09_rivalry_high_pre_status_true",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "CORE",
            "user_status": 5.0,
            "friend_status": 9.0,
            "status_rivalry": 0.9,
            "pre_status_bond": True,
            "user_income": 55000,
            "friend_income": 220000,
            "shared_hours_total": 120.0,
            "friend_loyalty": 7.0,
            "values_alignment": 6.5,
            "bond_camaraderie": 7.0,
            "bond_vulnerability": 6.0,
        },
    },
    {
        "name": "10_pre_crisis_b_vuln_skipped",
        "scoring": "euclidean",
        "decay_mode": "smooth",
        "answers": {
            "friendship_context": "CORE",
            "user_loyalty": 7.5,
            "friend_loyalty": 8.0,
            "user_agency": 7.0,
            "friend_agency": 7.0,
            "friend_humor": 7.5,
            "values_alignment": 7.2,
            "shared_hours_total": 75.0,
            "interaction_mode": "mixed",
            "bond_camaraderie": 8.2,
            "bond_vulnerability": None,
            "maint_reciprocity": 7.8,
            "maint_support": 7.5,
            "maint_repair": 7.5,
            "actual_satisfaction": 7.6,
        },
    },
    {
        "name": "11_activity_starved_talk_text_only",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "CORE",
            "shared_hours_total": 150.0,
            "interaction_mode": "talk_text_only",
            "recurring_ritual": False,
            "group_club_anchor": False,
            "initiation_share": 0.85,
            "friend_loyalty": 7.0,
            "values_alignment": 7.0,
            "maint_reciprocity": 5.5,
            "maint_support": 6.0,
            "maint_repair": 6.0,
            "checkin_shared_doing": 3.0,
            "checkin_crisis_safety": 5.5,
            "checkin_partner_bridge": False,
        },
    },
    {
        "name": "12_long_distance_unbuffered_and_kids_hostile_partner",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "CORE",
            "user_age": 34,
            "friend_age": 35,
            "shared_hours_total": 220.0,
            "geographic_distance": "long_distance",
            "annual_inperson_visits": 0,
            "life_stage_gap": True,
            "young_children_crunch": True,
            "partner_support": "hostile",
            "interaction_mode": "talk_text_only",
            "recurring_ritual": False,
            "group_club_anchor": False,
            "friend_loyalty": 7.5,
            "values_alignment": 7.0,
            "maint_reciprocity": 6.0,
            "maint_support": 6.5,
            "maint_repair": 6.5,
        },
    },
    {
        "name": "13_scenario_c_retains_trust_breach_hazard",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "CORE",
            "shared_hours_total": 180.0,
            "betrayal_flag": True,
            "friend_loyalty": 3.5,
            "interaction_mode": "shared_activity",
            "recurring_ritual": True,
            "group_club_anchor": True,
            "initiation_share": 0.5,
            "partner_support": "supportive",
            "maint_reciprocity": 7.0,
            "maint_support": 7.0,
            "maint_repair": 7.0,
            "bond_camaraderie": 7.5,
            "bond_vulnerability": 5.0,
        },
    },
    {
        "name": "14_linear_legacy_scoring_mode",
        "scoring": "linear-legacy",
        "decay_mode": "step",
        "answers": {
            "friendship_context": "CORE",
            "shared_hours_total": 110.0,
            "friend_loyalty": 8.0,
            "friend_agency": 7.5,
            "friend_humor": 7.0,
            "values_alignment": 7.5,
            "maint_reciprocity": 8.0,
            "maint_support": 7.5,
            "maint_repair": 7.5,
            "bond_camaraderie": 8.0,
            "bond_vulnerability": 7.5,
            "initiation_share": 0.55,
            "partner_support": "neutral",
        },
    },
    {
        "name": "15_all_skipped_smooth_neutral",
        "scoring": "euclidean",
        "decay_mode": "smooth",
        "answers": {},
    },
]


def extract_pure_js_engine(html_text: str) -> str:
    start_marker = "// === BEGIN_PURE_MODEL_ENGINE ==="
    end_marker = "// === END_PURE_MODEL_ENGINE ==="
    s_idx = html_text.find(start_marker)
    e_idx = html_text.find(end_marker)
    if s_idx == -1 or e_idx == -1 or e_idx <= s_idx:
        raise RuntimeError(
            "Could not locate BEGIN_PURE_MODEL_ENGINE / END_PURE_MODEL_ENGINE markers in friendships.html"
        )
    return html_text[s_idx:e_idx + len(end_marker)]


def assert_values_equal(py_val, js_val, path: str, diffs: list[str]) -> None:
    if isinstance(py_val, bool):
        if not isinstance(js_val, bool) or py_val != js_val:
            diffs.append(f"{path}: bool mismatch py={py_val!r} js={js_val!r}")
        return
    if py_val is None:
        if js_val is not None:
            diffs.append(f"{path}: expected None, got js={js_val!r}")
        return
    if isinstance(py_val, (int, float)):
        if not isinstance(js_val, (int, float)) or isinstance(js_val, bool):
            diffs.append(f"{path}: numeric type mismatch py={py_val!r} js={js_val!r}")
            return
        if not math.isclose(float(py_val), float(js_val), rel_tol=0.0, abs_tol=TOL):
            diffs.append(f"{path}: float delta={abs(float(py_val) - float(js_val)):.3e} py={py_val!r} js={js_val!r}")
        return
    if isinstance(py_val, str):
        if py_val != js_val:
            diffs.append(f"{path}: str mismatch py={py_val!r} js={js_val!r}")
        return
    if isinstance(py_val, (list, tuple)):
        if not isinstance(js_val, list) or len(py_val) != len(js_val):
            diffs.append(f"{path}: list len mismatch py={py_val!r} js={js_val!r}")
            return
        for idx, (pv, jv) in enumerate(zip(py_val, js_val)):
            assert_values_equal(pv, jv, f"{path}[{idx}]", diffs)
        return
    if isinstance(py_val, dict):
        if not isinstance(js_val, dict):
            diffs.append(f"{path}: expected dict, got js={type(js_val).__name__}")
            return
        py_keys = set(py_val.keys())
        js_keys = set(js_val.keys())
        if py_keys != js_keys:
            diffs.append(f"{path}: key mismatch only_py={sorted(py_keys - js_keys)} only_js={sorted(js_keys - py_keys)}")
            return
        for k in sorted(py_keys):
            assert_values_equal(py_val[k], js_val[k], f"{path}.{k}", diffs)
        return
    diffs.append(f"{path}: unsupported type {type(py_val).__name__}")


def check_zero_external_urls(html_text: str) -> list[str]:
    urls = re.findall(r"https?://[^\s'\"<>]+", html_text)
    disallowed = [u for u in urls if u != "http://www.w3.org/2000/svg"]
    return disallowed


def main() -> int:
    with open(HTML_PATH, "r", encoding="utf-8") as fh:
        html_text = fh.read()

    # 1. Offline-safety check: zero external CDN / network URLs
    bad_urls = check_zero_external_urls(html_text)
    if bad_urls:
        print(f"[FAIL] Found disallowed external URLs in friendships.html: {bad_urls}")
        return 1
    print("[PASS] friendships.html has zero external CDN/network URLs (100% offline-safe).")

    # 2. Check Node availability
    node_bin = shutil.which("node")
    if not node_bin:
        print("[SKIP/ERROR] Node.js (`node`) is not installed on PATH; cannot execute JS parity check.")
        return 2

    js_engine = extract_pure_js_engine(html_text)
    runner_js = (
        js_engine
        + "\n"
        + """
const fixtures = JSON.parse(process.argv[1]);
const benchRecords = JSON.parse(process.argv[2]);
const out = {
  parameters: PARAMETERS,
  all_input_keys: ALL_INPUT_KEYS,
  fixtures: fixtures.map((fx) => ({
    name: fx.name,
    result: evaluateModel(fx.answers, fx.scoring, fx.decay_mode)
  })),
  benchmark: evaluateBenchmarkHistory(benchRecords, 5)
};
process.stdout.write(JSON.stringify(out));
"""
    )

    bench_records = [
        {
            "baseline_timestamp": "2026-01-01",
            "outcome_timestamp": "2026-02-01",
            "actual_satisfaction": 5.0 + (i % 4),
            "pred_satisfaction": 5.2 + (i % 4) * 0.85,
            "actual_bond": 5.8 + (i % 3),
            "pred_bond": 5.9 + (i % 3) * 0.9,
        }
        for i in range(7)
    ]

    proc = subprocess.run(
        [node_bin, "-e", runner_js, json.dumps(FIXTURES), json.dumps(bench_records)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        print("[FAIL] Node.js execution failed:")
        print(proc.stderr)
        return 1

    js_payload = json.loads(proc.stdout)
    diffs: list[str] = []

    # 3. Verify PARAMETERS registry 1:1 parity
    py_params = {
        k: {
            "value": list(v.value) if isinstance(v.value, tuple) else v.value,
            "tier": v.tier,
            "source_label": v.source_label,
            "note": v.note,
        }
        for k, v in fm.PARAMETERS.items()
    }
    assert_values_equal(py_params, js_payload["parameters"], "PARAMETERS", diffs)
    assert_values_equal(list(fm.ALL_INPUT_KEYS), js_payload["all_input_keys"], "ALL_INPUT_KEYS", diffs)

    # 4. Verify every fixture output matches Python within 1e-6
    for fx, js_entry in zip(FIXTURES, js_payload["fixtures"]):
        py_res = fm.evaluate_model(
            fx["answers"],
            scoring=fx["scoring"],
            decay_mode=fx["decay_mode"],
        )
        assert_values_equal(py_res, js_entry["result"], f"fixture[{fx['name']}]", diffs)

    # 5. Verify benchmark parity
    py_bench = fm.evaluate_benchmark_history(bench_records, min_n=5)
    assert_values_equal(py_bench, js_payload["benchmark"], "benchmark", diffs)

    if diffs:
        print(f"[FAIL] Found {len(diffs)} Python <-> JS parity mismatch(es):")
        for d in diffs[:40]:
            print(f"  - {d}")
        return 1

    print(
        f"[PASS] Exact Python <-> JS parity verified across {len(FIXTURES)} deterministic fixtures, "
        f"{len(fm.PARAMETERS)} PARAMETERS entries, {len(fm.ALL_INPUT_KEYS)} input keys, "
        f"and benchmark engine (tolerance <= {TOL:.0e})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
