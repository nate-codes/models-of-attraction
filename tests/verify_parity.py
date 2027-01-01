#!/usr/bin/env python3
"""
Exact Python <-> JavaScript Parity Verification (tests/verify_parity.py)
========================================================================
Extracts the pure JS calculation engine embedded inside `index.html`
(between BEGIN_PURE_MODEL_ENGINE and END_PURE_MODEL_ENGINE), executes >= 12
deterministic synthetic test fixtures through BOTH `evidence_based_attraction_hypergamy_model_cli.py`
and Node.js, and asserts every numeric, string, list, and registry output
matches within 1e-6.

Also verifies:
  - 1:1 `PARAMETERS` registry key/value/tier parity between Python and JS
  - Zero external CDN/network URLs inside `index.html` (offline-safe check)

NOTE ON FIXTURES:
All numerical trait ratings and incomes below are explicitly synthetic test
vectors designed to cover boundary conditions; they are not survey data.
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

import evidence_based_attraction_hypergamy_model_cli as m


INDEX_HTML_PATH = os.path.join(REPO_ROOT, "index.html")
TOL = 1e-6

# >= 12 deterministic synthetic test fixtures covering every required scenario
FIXTURES = [
    {
        "name": "01_st_men_weight_normalization",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "M",
            "mating_context": "ST",
            "user_looks": 7.0,
            "partner_looks": 8.5,
            "user_status": 6.5,
            "partner_status": 5.0,
            "months_pre_dating": 0.0,
            "months_together": 0.0,
            "floor_kindness": 7.5,
            "floor_values": 7.0,
            "chem_physical": 8.5,
            "chem_sexual": 9.0,
        },
    },
    {
        "name": "02_st_women_unemployed_handsome",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "F",
            "mating_context": "ST",
            "user_looks": 7.0,
            "partner_looks": 9.0,
            "user_status": 7.5,
            "partner_status": 3.5,
            "partner_full_time": False,
            "months_pre_dating": 0.0,
            "months_together": 0.0,
            "floor_kindness": 7.0,
            "floor_values": 7.0,
        },
    },
    {
        "name": "03_lt_t0_cold_screen_women_unemployed",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "F",
            "mating_context": "LT",
            "user_looks": 7.0,
            "partner_looks": 9.0,
            "user_status": 7.5,
            "partner_status": 3.5,
            "partner_full_time": False,
            "traditionalism": 0.7,
            "pre_commit_reversal": False,
            "months_pre_dating": 0.0,
            "months_together": 0.0,
            "floor_kindness": 7.0,
            "floor_values": 7.0,
            "chem_physical": 9.5,
            "chem_sexual": 9.5,
            "rel_commitment": 9.0,
        },
    },
    {
        "name": "04_lt_t05_early_standout_halo",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_looks": 6.5,
            "partner_looks": 9.5,
            "user_status": 7.0,
            "partner_status": 6.5,
            "months_pre_dating": 0.0,
            "months_together": 0.5,
            "floor_kindness": 8.0,
            "floor_reliability": 7.5,
            "floor_stability": 7.5,
            "floor_values": 7.5,
            "chem_physical": 8.5,
            "chem_sexual": 8.0,
            "actual_attraction": 8.8,
            "actual_satisfaction": 8.0,
        },
    },
    {
        "name": "05_lt_t12_live_chemistry_offsets_modest_status",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "F",
            "mating_context": "LT",
            "user_looks": 7.0,
            "partner_looks": 6.5,
            "user_status": 6.5,
            "partner_status": 5.0,
            "partner_full_time": True,
            "user_income": 75000,
            "partner_income": 55000,
            "months_pre_dating": 2.0,
            "months_together": 10.0,
            "traditionalism": 0.3,
            "floor_kindness": 8.5,
            "floor_reliability": 8.5,
            "floor_stability": 8.0,
            "floor_values": 8.5,
            "rel_commitment": 9.0,
            "rel_appreciation": 8.8,
            "rel_conflict": 8.5,
            "chem_physical": 9.0,
            "chem_sexual": 9.0,
            "actual_attraction": 8.7,
            "actual_satisfaction": 8.9,
            "maint_domestic_equity": 8.5,
            "maint_differentiation": 8.0,
            "maint_preshift_comm": True,
        },
    },
    {
        "name": "06_pre_intimacy_e_sex_skipped",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_looks": 7.0,
            "partner_looks": 7.5,
            "user_income": 88000,
            "partner_income": 52000,
            "user_full_time": True,
            "partner_full_time": True,
            "months_pre_dating": 1.0,
            "months_together": 2.5,
            "floor_kindness": 8.0,
            "floor_reliability": 8.0,
            "floor_stability": 7.5,
            "floor_values": 7.2,
            "rel_commitment": 8.0,
            "rel_appreciation": 8.0,
            "rel_conflict": 7.5,
            "chem_physical": 8.5,
            "chem_sexual": None,
            "actual_satisfaction": 7.9,
        },
    },
    {
        "name": "07_male_status_threat_r0_zero_high_tau",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_looks": 6.5,
            "partner_looks": 7.5,
            "user_status": 5.5,
            "partner_status": 8.5,
            "user_income": 55000,
            "partner_income": 125000,
            "user_full_time": True,
            "partner_full_time": True,
            "traditionalism": 0.9,
            "pre_commit_reversal": False,
            "crossover_persistence": "persistent",
            "months_pre_dating": 0.5,
            "months_together": 6.0,
            "domestic_split": "low",
            "explicit_egalitarian": False,
            "expects_male_higher": True,
            "comfortable_provider": False,
            "floor_kindness": 7.5,
            "floor_values": 7.0,
            "rel_commitment": 7.0,
            "rel_appreciation": 6.5,
            "rel_conflict": 6.5,
            "maint_domestic_equity": 3.5,
            "maint_differentiation": 5.5,
            "maint_preshift_comm": False,
        },
    },
    {
        "name": "08_male_status_threat_r0_one_precommit_selection",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_looks": 6.5,
            "partner_looks": 7.5,
            "user_status": 5.5,
            "partner_status": 8.5,
            "user_income": 55000,
            "partner_income": 125000,
            "user_full_time": True,
            "partner_full_time": True,
            "traditionalism": 0.9,
            "pre_commit_reversal": True,
            "crossover_persistence": "persistent",
            "months_pre_dating": 0.5,
            "months_together": 6.0,
            "domestic_split": "equal",
            "explicit_egalitarian": True,
            "floor_kindness": 7.5,
            "floor_values": 7.0,
            "rel_commitment": 7.0,
            "rel_appreciation": 6.5,
            "rel_conflict": 6.5,
        },
    },
    {
        "name": "09_transient_crossover_dampens_kink_not_floor",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "F",
            "mating_context": "LT",
            "user_status": 8.0,
            "partner_status": 3.5,
            "partner_full_time": False,
            "traditionalism": 0.75,
            "pre_commit_reversal": False,
            "crossover_persistence": "transient",
            "months_pre_dating": 0.0,
            "months_together": 4.0,
            "floor_kindness": 7.5,
            "floor_values": 7.0,
        },
    },
    {
        "name": "10_unemployed_scenario_c_retains_hazard",
        "scoring": "euclidean",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "F",
            "mating_context": "LT",
            "user_income": 95000,
            "partner_income": 90000,
            "partner_full_time": False,
            "local_family_floor": 85000,
            "explicit_egalitarian": True,
            "domestic_split": "equal",
            "timeline_aligned": True,
            "rel_commitment": 7.5,
            "rel_appreciation": 7.5,
            "rel_conflict": 7.5,
            "floor_values": 7.5,
            "months_pre_dating": 1.0,
            "months_together": 12.0,
        },
    },
    {
        "name": "11_midlife_gray_divorce_toggle",
        "scoring": "euclidean",
        "decay_mode": "smooth",
        "answers": {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_age": 54,
            "partner_age": 57,
            "user_income": 60000,
            "partner_income": 105000,
            "user_full_time": True,
            "partner_full_time": True,
            "horizon_mode": "midlife_gray_divorce",
            "cross_cultural": True,
            "parental_barrier": True,
            "family_permanence_norm": False,
            "user_ideology": 7.0,
            "partner_ideology": 5.5,
            "months_pre_dating": 2.0,
            "months_together": 18.0,
            "rel_commitment": 7.0,
            "rel_appreciation": 7.0,
            "rel_conflict": 7.0,
            "chem_physical": 7.5,
            "chem_sexual": 7.0,
            "actual_attraction": 5.2,
            "actual_satisfaction": 5.0,
        },
    },
    {
        "name": "12_smooth_decay_all_skipped_neutral",
        "scoring": "euclidean",
        "decay_mode": "smooth",
        "answers": {},
    },
    {
        "name": "13_linear_legacy_scoring_toggle",
        "scoring": "linear-legacy",
        "decay_mode": "step",
        "answers": {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_looks": 6.5,
            "partner_looks": 8.0,
            "months_pre_dating": 1.0,
            "months_together": 5.0,
            "floor_kindness": 8.0,
            "floor_values": 7.5,
            "rel_commitment": 8.0,
            "chem_physical": 8.0,
            "chem_sexual": 8.5,
        },
    },
]


def extract_pure_js_engine(html_text: str) -> str:
    start_marker = "// === BEGIN_PURE_MODEL_ENGINE ==="
    end_marker = "// === END_PURE_MODEL_ENGINE ==="
    s_idx = html_text.find(start_marker)
    e_idx = html_text.find(end_marker)
    if s_idx == -1 or e_idx == -1 or e_idx <= s_idx:
        raise RuntimeError("Could not locate BEGIN_PURE_MODEL_ENGINE / END_PURE_MODEL_ENGINE markers in index.html")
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
    with open(INDEX_HTML_PATH, "r", encoding="utf-8") as fh:
        html_text = fh.read()

    # 1. Offline-safety check: zero external CDN / network URLs
    bad_urls = check_zero_external_urls(html_text)
    if bad_urls:
        print(f"[FAIL] Found disallowed external URLs in index.html: {bad_urls}")
        return 1
    print("[PASS] index.html has zero external CDN/network URLs (100% offline-safe).")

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
            "actual_attraction": 6.0 + (i % 3),
            "pred_attraction": 6.1 + (i % 3) * 0.9,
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
        for k, v in m.PARAMETERS.items()
    }
    assert_values_equal(py_params, js_payload["parameters"], "PARAMETERS", diffs)
    assert_values_equal(list(m.ALL_INPUT_KEYS), js_payload["all_input_keys"], "ALL_INPUT_KEYS", diffs)

    # 4. Verify every fixture output matches Python within 1e-6
    for fx, js_entry in zip(FIXTURES, js_payload["fixtures"]):
        py_res = m.evaluate_model(
            fx["answers"],
            scoring=fx["scoring"],
            decay_mode=fx["decay_mode"],
        )
        assert_values_equal(py_res, js_entry["result"], f"fixture[{fx['name']}]", diffs)

    # 5. Verify benchmark parity
    py_bench = m.evaluate_benchmark_history(bench_records, min_n=5)
    assert_values_equal(py_bench, js_payload["benchmark"], "benchmark", diffs)

    if diffs:
        print(f"[FAIL] Found {len(diffs)} Python <-> JS parity mismatch(es):")
        for d in diffs[:40]:
            print(f"  - {d}")
        return 1

    print(
        f"[PASS] Exact Python <-> JS parity verified across {len(FIXTURES)} deterministic fixtures, "
        f"{len(m.PARAMETERS)} PARAMETERS entries, {len(m.ALL_INPUT_KEYS)} input keys, "
        f"and benchmark engine (tolerance <= {TOL:.0e})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
