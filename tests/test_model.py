"""
Unit tests for evidence_based_attraction_hypergamy_model_cli.py (v2 Multi-Stage Model).

NOTE ON TEST FIXTURES:
All numerical trait ratings (1-10) and incomes used in this file are explicitly
constructed SYNTHETIC TEST VECTORS designed to exercise mathematical boundaries,
monotonicity invariants, provenance classification, and benchmark edge cases.
They are NOT empirical survey scores.
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import evidence_based_attraction_hypergamy_model_cli as m


CLI_PATH = os.path.join(REPO_ROOT, "evidence_based_attraction_hypergamy_model_cli.py")


class TestWeightsAndNormalization(unittest.TestCase):
    """Verify every context/stage weight row auto-normalizes to sum == 1.0."""

    def test_all_six_weight_rows_sum_to_one(self):
        cases = [
            ("F", "ST", 0.0),
            ("M", "ST", 0.0),
            ("F", "ST", 12.0),
            ("M", "ST", 12.0),
            ("F", "LT", 0.0),
            ("M", "LT", 0.0),
            ("F", "LT", 0.5),
            ("M", "LT", 6.0),
        ]
        for g, c, t in cases:
            w = m.get_normalized_weights(g, c, t)
            self.assertEqual(len(w), 4)
            self.assertAlmostEqual(sum(w), 1.0, places=12, msg=f"Failed for {(g, c, t)}")
            for wi in w:
                self.assertGreater(wi, 0.0)

    def test_st_men_raw_092_normalizes_cleanly(self):
        raw = m.get_raw_weight_row("M", "ST", 0.0)
        self.assertAlmostEqual(sum(raw), 0.92, places=12)
        norm = m.get_normalized_weights("M", "ST", 0.0)
        self.assertAlmostEqual(sum(norm), 1.0, places=12)
        self.assertAlmostEqual(norm[0], 0.62 / 0.92, places=12)
        self.assertAlmostEqual(norm[1], 0.04 / 0.92, places=12)
        self.assertAlmostEqual(norm[2], 0.16 / 0.92, places=12)
        self.assertAlmostEqual(norm[3], 0.10 / 0.92, places=12)

    def test_zscore_mapping_bounds(self):
        self.assertAlmostEqual(m.to_zscore(1.0), -3.0, places=12)
        self.assertAlmostEqual(m.to_zscore(4.0), -1.0, places=12)
        self.assertAlmostEqual(m.to_zscore(5.5), 0.0, places=12)
        self.assertAlmostEqual(m.to_zscore(7.0), 1.0, places=12)
        self.assertAlmostEqual(m.to_zscore(10.0), 3.0, places=12)
        self.assertAlmostEqual(m.to_zscore(15.0), 3.0, places=12)
        self.assertAlmostEqual(m.to_zscore(-5.0), -3.0, places=12)


class TestArchetypeInvariants(unittest.TestCase):
    """
    Monotonicity and boundary invariants across the model's 6 archetypes.
    All trait profiles below are explicitly synthetic test vectors.
    """

    def test_a_unemployed_handsome_man_lt_vs_st(self):
        # Synthetic test vector: Woman evaluating unemployed handsome man
        base = {
            "evaluator_sex": "F",
            "user_looks": 7.0,
            "partner_looks": 9.0,  # A_j = +2.33 SD
            "user_status": 7.0,    # S_i = +1.00 SD
            "partner_status": 3.5, # S_j = -1.33 SD (below -1.0 floor)
            "partner_full_time": False,  # E_j = 0
            "floor_kindness": 7.5,
            "floor_reliability": 7.0,
            "floor_stability": 7.0,
            "floor_values": 7.5,
            "traditionalism": 0.6,
            "pre_commit_reversal": False,
            "months_pre_dating": 0.0,
            "months_together": 0.0,
        }
        res_st = m.evaluate_model({**base, "mating_context": "ST"})
        res_lt = m.evaluate_model({**base, "mating_context": "LT"})

        self.assertEqual(res_st["psi_status"], 0.0)
        self.assertEqual(res_st["psi_floor"], 0.0)
        self.assertEqual(res_st["psi_kink"], 0.0)
        self.assertGreater(res_lt["psi_floor"], 1.0)
        self.assertGreater(res_lt["psi_status"], 2.0)
        self.assertGreater(res_st["c_ij"] - res_lt["c_ij"], 2.5)
        self.assertGreater(res_st["dynamic_attraction"], res_lt["dynamic_attraction"] + 2.5)

    def test_b_12mo_live_chemistry_offsets_modest_status_above_floor(self):
        # Synthetic test vector: Steady full-time man with modest status above -1.0 floor
        # paired with high 12-month live chemistry (E_phys, E_sex, R_core, F_val)
        vec_base = {
            "evaluator_sex": "F",
            "mating_context": "LT",
            "user_looks": 7.0,
            "partner_looks": 6.5,
            "user_status": 6.5,     # S_i = +0.67
            "partner_status": 5.0,  # S_j = -0.33 (above -1.0 floor)
            "partner_full_time": True,
            "floor_kindness": 8.0,
            "floor_reliability": 8.0,
            "floor_stability": 8.0,
            "floor_values": 8.5,
            "traditionalism": 0.3,
            "rel_commitment": 8.8,
            "rel_appreciation": 8.8,
            "rel_conflict": 8.5,
            "chem_physical": 9.0,
            "chem_sexual": 9.0,
        }
        res_t0 = m.evaluate_model({**vec_base, "months_pre_dating": 0.0, "months_together": 0.0})
        res_t12 = m.evaluate_model({**vec_base, "months_pre_dating": 0.0, "months_together": 12.0})

        self.assertEqual(res_t12["psi_floor"], 0.0)
        self.assertGreater(res_t12["gamma"], 0.65)
        self.assertGreater(res_t12["d_score"], res_t12["c_ij"] + 1.5)
        self.assertGreater(res_t12["dynamic_attraction"], res_t0["dynamic_attraction"] + 1.0)
        self.assertGreater(res_t12["dynamic_attraction"], res_t12["c_ij"] + 1.0)

    def test_c_r0_cuts_male_status_threat_kink_sharply(self):
        # Synthetic test vector: Man in LT whose female partner has higher status
        vec = {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_looks": 6.5,
            "partner_looks": 7.5,
            "user_status": 5.5,     # S_i = 0.00
            "partner_status": 8.5,  # S_j = +2.00 -> delta_S = +2.00 (> 0.20)
            "user_full_time": True,
            "partner_full_time": True,
            "traditionalism": 0.9,
            "months_pre_dating": 0.0,
            "months_together": 0.0,
            "floor_kindness": 7.5,
            "floor_reliability": 7.5,
            "floor_stability": 7.5,
            "floor_values": 7.5,
        }
        res_r0_0 = m.evaluate_model({**vec, "pre_commit_reversal": False})
        res_r0_1 = m.evaluate_model({**vec, "pre_commit_reversal": True})

        # Expected moderator ratio: 0.15 / (0.35 + 1.15 * 0.9) = 0.15 / 1.385 ~= 0.1083
        expected_ratio = 0.15 / (0.35 + 1.15 * 0.9)
        self.assertGreater(res_r0_0["psi_kink"], 1.5)
        self.assertAlmostEqual(
            res_r0_1["psi_kink"] / res_r0_0["psi_kink"],
            expected_ratio,
            places=6,
        )
        self.assertGreater(res_r0_1["c_ij"], res_r0_0["c_ij"] + 1.5)

    def test_d_t0_returns_exact_c_ij_and_decay_modes(self):
        # Synthetic test vector at t = 0 with extreme live chemistry scores
        vec = {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_looks": 6.0,
            "partner_looks": 7.0,
            "user_status": 6.5,
            "partner_status": 6.0,
            "months_pre_dating": 0.0,
            "months_together": 0.0,
            "floor_kindness": 7.0,
            "floor_reliability": 7.0,
            "floor_stability": 7.0,
            "floor_values": 7.0,
            "chem_physical": 10.0,
            "chem_sexual": 10.0,
            "rel_commitment": 10.0,
        }
        for mode in ("step", "smooth"):
            res = m.evaluate_model(vec, decay_mode=mode)
            self.assertEqual(res["gamma"], 0.0)
            self.assertAlmostEqual(res["w_static_now"], 100.0, places=9)
            self.assertAlmostEqual(res["dynamic_attraction"], res["c_ij"], places=12)
            self.assertAlmostEqual(res["lambda_var_now"], 30.0, places=6)

        # Verify early standout halo active for t < 1 and 0 for t >= 1
        vec_halo = {**vec, "partner_looks": 9.5}  # A_j = +2.67 SD -> standout > 1.0
        r_05 = m.evaluate_model({**vec_halo, "months_together": 0.5}, decay_mode="step")
        r_10 = m.evaluate_model({**vec_halo, "months_together": 1.0}, decay_mode="step")
        self.assertGreater(r_05["h_halo"], 0.5)
        self.assertEqual(r_10["h_halo"], 0.0)

        # Verify smooth decay avoids the step jump at tiny t = 0.01
        g_step = m.compute_gamma(0.01, decay_mode="step")
        g_smooth = m.compute_gamma(0.01, decay_mode="smooth")
        self.assertGreater(g_step, 0.40)
        self.assertLess(g_smooth, 0.01)

    def test_e_pre_intimacy_skip_never_drops_score_to_zero(self):
        # Synthetic test vector with E_sex skipped (intimacy pending)
        vec_phys_only = {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_looks": 7.0,
            "partner_looks": 7.5,
            "months_pre_dating": 1.0,
            "months_together": 3.0,
            "floor_kindness": 8.0,
            "floor_reliability": 8.0,
            "floor_stability": 8.0,
            "floor_values": 8.0,
            "rel_commitment": 8.0,
            "rel_appreciation": 8.0,
            "rel_conflict": 8.0,
            "chem_physical": 8.5,
            "chem_sexual": None,
        }
        res_proxy = m.evaluate_model(vec_phys_only)
        self.assertEqual(res_proxy["e_core_status"], "pre_intimacy_proxy")
        self.assertTrue(res_proxy["intimacy_pending"])
        self.assertAlmostEqual(res_proxy["e_core"], 8.5, places=6)
        self.assertGreater(res_proxy["dynamic_attraction"], 7.5)
        self.assertGreater(res_proxy["pred_satisfaction"], 7.5)

        # Both E_phys and E_sex skipped -> weights smoothly re-normalize
        res_both_skipped = m.evaluate_model({**vec_phys_only, "chem_physical": None})
        self.assertEqual(res_both_skipped["e_core_status"], "skipped")
        self.assertIsNone(res_both_skipped["e_core"])
        self.assertGreater(res_both_skipped["dynamic_attraction"], 7.0)
        self.assertGreater(res_both_skipped["pred_satisfaction"], 7.0)

    def test_f_compounded_10yr_unemployment_penalty_approx_6_1_pp(self):
        # Direct Killewald 2.5% vs 3.3% compounded 10-year survival check
        s_emp = m.compounded_survival(0.025, 10)
        s_unemp = m.compounded_survival(0.033, 10)
        delta_pp = s_emp - s_unemp
        expected_emp = ((1.0 - 0.025) ** 10) * 100.0
        expected_unemp = ((1.0 - 0.033) ** 10) * 100.0
        self.assertAlmostEqual(s_emp, expected_emp, places=6)
        self.assertAlmostEqual(s_unemp, expected_unemp, places=6)
        self.assertAlmostEqual(delta_pp, expected_emp - expected_unemp, places=6)
        self.assertAlmostEqual(delta_pp, 6.14, places=1)
        self.assertGreater(delta_pp, 5.5)
        self.assertLess(delta_pp, 7.0)  # Definitely NOT -22 pp flat

        # End-to-end model check at neutral responsiveness (5.5) & family floor met
        neutral = {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_income": 90000.0,
            "partner_income": 40000.0,
            "local_single_floor": 50000.0,
            "local_family_floor": 85000.0,
            "rel_commitment": 5.5,
            "rel_appreciation": 5.5,
            "rel_conflict": 5.5,
            "floor_values": 5.5,
            "timeline_aligned": True,
        }
        r_emp = m.evaluate_model({**neutral, "user_full_time": True})
        r_unemp = m.evaluate_model({**neutral, "user_full_time": False})
        end_to_end_delta = r_emp["scen_a_surv"] - r_unemp["scen_a_surv"]
        self.assertAlmostEqual(end_to_end_delta, delta_pp, places=3)

    def test_g_scenario_c_retains_unemployment_penalty_when_ej_zero(self):
        # Synthetic test vector: Woman evaluating unemployed man (E_j = 0)
        vec_f = {
            "evaluator_sex": "F",
            "mating_context": "LT",
            "user_income": 95000.0,
            "partner_income": 90000.0,  # Even if savings/income is high, employment is unsteady
            "local_family_floor": 85000.0,
            "explicit_egalitarian": True,
            "domestic_split": "equal",
            "rel_commitment": 7.5,
            "rel_appreciation": 7.5,
            "rel_conflict": 7.5,
            "floor_values": 7.5,
        }
        res_emp = m.evaluate_model({**vec_f, "partner_full_time": True})
        res_unemp = m.evaluate_model({**vec_f, "partner_full_time": False})
        self.assertFalse(res_emp["scen_c_unemp_retained"])
        self.assertTrue(res_unemp["scen_c_unemp_retained"])
        self.assertLess(res_unemp["scen_c_surv"], res_emp["scen_c_surv"] - 3.0)
        self.assertLess(res_unemp["scen_c_sat"], res_emp["scen_c_sat"] - 3.0)

    def test_transient_crossover_dampens_kink_not_floor(self):
        # Synthetic test vector: Female LT evaluating low-status unemployed man
        # so BOTH floor and kink are active
        vec = {
            "evaluator_sex": "F",
            "mating_context": "LT",
            "user_status": 8.0,      # S_i = +1.67
            "partner_status": 3.5,   # S_j = -1.33 -> delta_S = -3.00
            "partner_full_time": False,
            "traditionalism": 0.7,
            "pre_commit_reversal": False,
        }
        res_pers = m.evaluate_model({**vec, "crossover_persistence": "persistent"})
        res_tran = m.evaluate_model({**vec, "crossover_persistence": "transient"})

        # Floor term must be identical; kink term must be dampened by 85% toward 0
        self.assertAlmostEqual(res_pers["psi_floor"], res_tran["psi_floor"], places=12)
        self.assertGreater(res_pers["psi_floor"], 1.0)
        self.assertGreater(res_pers["psi_kink"], 1.0)
        self.assertAlmostEqual(
            res_tran["psi_kink"],
            res_pers["psi_kink"] * m.P("psi_transient_kink_dampen"),
            places=12,
        )

    def test_midlife_gray_divorce_gated_strictly(self):
        vec = {
            "evaluator_sex": "M",
            "mating_context": "LT",
            "user_income": 55000.0,
            "partner_income": 95000.0,  # Female share > 50%
            "user_full_time": True,
            "rel_commitment": 7.0,
            "rel_appreciation": 7.0,
            "rel_conflict": 7.0,
            "floor_values": 7.0,
        }
        res_early = m.evaluate_model({**vec, "horizon_mode": "early_adult"})
        res_mid = m.evaluate_model({**vec, "horizon_mode": "midlife_gray_divorce"})
        self.assertFalse(res_early["midlife_gray_applied"])
        self.assertTrue(res_mid["midlife_gray_applied"])
        self.assertLess(res_mid["scen_a_surv"], res_early["scen_a_surv"] - 10.0)
        self.assertLess(res_mid["scen_b_surv"], res_early["scen_b_surv"] - 10.0)

    def test_no_r_comm_double_counting_in_p0(self):
        # Permuting (rel_commitment, rel_appreciation, rel_conflict) with equal mean
        # must produce identical baseline annual hazard h_0
        base = {"evaluator_sex": "M", "mating_context": "LT", "floor_values": 7.0}
        r1 = m.evaluate_model({**base, "rel_commitment": 9.0, "rel_appreciation": 6.0, "rel_conflict": 6.0})
        r2 = m.evaluate_model({**base, "rel_commitment": 6.0, "rel_appreciation": 9.0, "rel_conflict": 6.0})
        r3 = m.evaluate_model({**base, "rel_commitment": 6.0, "rel_appreciation": 6.0, "rel_conflict": 9.0})
        self.assertAlmostEqual(r1["h_0"], r2["h_0"], places=12)
        self.assertAlmostEqual(r2["h_0"], r3["h_0"], places=12)


class TestProvenanceAndMaintenance(unittest.TestCase):
    """Test PARAMETERS registry, --show-provenance flag, and post-pairing check-in."""

    def test_provenance_registry_tiers_honest_and_complete(self):
        summary = m.summarize_provenance()
        self.assertGreater(summary["counts"]["published_estimate"], 5)
        self.assertGreater(summary["counts"]["translated_proxy"], 10)
        self.assertGreater(summary["counts"]["heuristic_prior"], 20)
        self.assertEqual(summary["total"], len(m.PARAMETERS))
        self.assertEqual(len(summary["summary_lines"]), 3)

        # Spot-check honest tier assignments
        self.assertEqual(m.PARAMETERS["consensus_half_life_months"].tier, "published_estimate")
        self.assertEqual(m.PARAMETERS["killewald_baseline_annual_hazard"].tier, "published_estimate")
        self.assertEqual(m.PARAMETERS["killewald_unemp_annual_hazard"].tier, "published_estimate")
        self.assertEqual(m.PARAMETERS["baseline_r2_ceiling"].tier, "published_estimate")
        self.assertEqual(m.PARAMETERS["active_rel_r2_ceiling"].tier, "published_estimate")
        self.assertEqual(m.PARAMETERS["predate_ml_r2_ceiling"].tier, "published_estimate")

        self.assertEqual(m.PARAMETERS["gamma_step_asymptote"].tier, "translated_proxy")
        self.assertEqual(m.PARAMETERS["zscore_scale"].tier, "translated_proxy")
        self.assertEqual(m.PARAMETERS["cohort_hr_1968"].tier, "translated_proxy")

        self.assertEqual(m.PARAMETERS["euclidean_scale"].tier, "heuristic_prior")
        self.assertEqual(m.PARAMETERS["early_halo_scale"].tier, "heuristic_prior")
        self.assertEqual(m.PARAMETERS["psi_f_floor_mult"].tier, "heuristic_prior")
        self.assertEqual(m.PARAMETERS["sigma_ref"].tier, "heuristic_prior")

        for key, spec in m.PARAMETERS.items():
            self.assertIn(spec.tier, m.PROVENANCE_TIERS, msg=key)
            self.assertTrue(spec.source_label.strip(), msg=key)
            self.assertTrue(spec.note.strip(), msg=key)

    def test_cli_show_provenance_flag(self):
        proc = subprocess.run(
            [sys.executable, "-B", CLI_PATH, "--show-provenance", "--no-color"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("PARAMETER PROVENANCE REGISTRY", proc.stdout)
        self.assertIn("[PUBLISHED_ESTIMATE]", proc.stdout)
        self.assertIn("[TRANSLATED_PROXY]", proc.stdout)
        self.assertIn("[HEURISTIC_PRIOR]", proc.stdout)
        self.assertIn("killewald_baseline_annual_hazard", proc.stdout)
        self.assertIn("euclidean_scale", proc.stdout)

    def test_qualitative_maintenance_has_zero_effect_on_t0_screening(self):
        base = {
            "evaluator_sex": "F",
            "mating_context": "LT",
            "user_looks": 7.0,
            "partner_looks": 7.5,
            "user_status": 6.5,
            "partner_status": 7.0,
            "months_pre_dating": 0.0,
            "months_together": 0.0,
        }
        r_skipped = m.evaluate_model(base)
        r_protective = m.evaluate_model(
            {
                **base,
                "maint_domestic_equity": 9.0,
                "maint_differentiation": 8.5,
                "maint_preshift_comm": True,
            }
        )
        r_drift = m.evaluate_model(
            {
                **base,
                "maint_domestic_equity": 3.0,
                "maint_differentiation": 4.0,
                "maint_preshift_comm": False,
            }
        )

        # Zero effect on initial t=0 screening scores
        for key in ("c_ij", "v_euclid", "h_halo", "psi_status", "dynamic_attraction"):
            self.assertEqual(r_skipped[key], r_protective[key])
            self.assertEqual(r_skipped[key], r_drift[key])

        self.assertEqual(r_skipped["maintenance"]["overall_status"], "Not Assessed")
        self.assertEqual(r_protective["maintenance"]["overall_status"], "Protective")
        self.assertEqual(r_drift["maintenance"]["overall_status"], "Active Drift Risk")


class TestHardenedBenchmark(unittest.TestCase):
    """Test --benchmark concurrent halo bias warnings, N=5 vs N=20 warnings, and RMSE."""

    def _run_benchmark_cli(self, rows, ext=".csv"):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, f"history{ext}")
            if ext == ".csv":
                fieldnames = list(rows[0].keys())
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    writer = csv.DictWriter(fh, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(rows)
            else:
                with open(path, "w", encoding="utf-8") as fh:
                    json.dump(rows, fh)

            proc = subprocess.run(
                [sys.executable, "-B", CLI_PATH, "--benchmark", path, "--no-color"],
                capture_output=True,
                text=True,
                check=False,
            )
            return proc

    def test_missing_timestamps_triggers_concurrent_halo_warning(self):
        rows = [
            {"actual_satisfaction": 6.0 + (i % 4), "pred_satisfaction": 6.1 + (i % 4)}
            for i in range(6)
        ]
        summary = m.evaluate_benchmark_history(rows, min_n=5)
        self.assertTrue(summary["concurrent_halo_warning"])
        self.assertEqual(summary["missing_ts_rows"], 6)
        self.assertTrue(summary["small_sample_warning"])
        self.assertIn("rmse_model", summary["satisfaction_skill"])
        self.assertIn("rmse_baseline", summary["satisfaction_skill"])

        proc = self._run_benchmark_cli(rows, ext=".csv")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("CONCURRENT HALO BIAS WARNING", proc.stdout)
        self.assertIn("SMALL-SAMPLE WARNING", proc.stdout)
        self.assertIn("RMSE_model", proc.stdout)

    def test_same_day_timestamps_trigger_concurrent_halo_warning(self):
        rows = [
            {
                "baseline_timestamp": "2026-01-10",
                "outcome_timestamp": "2026-01-15",  # Only 5 days (< 14 days)
                "actual_satisfaction": 5.0 + (i % 5),
                "pred_satisfaction": 5.2 + (i % 5),
            }
            for i in range(5)
        ]
        summary = m.evaluate_benchmark_history(rows, min_n=5)
        self.assertTrue(summary["concurrent_halo_warning"])
        self.assertEqual(summary["short_gap_rows"], 5)
        self.assertTrue(summary["small_sample_warning"])

        proc = self._run_benchmark_cli(rows, ext=".json")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("CONCURRENT HALO BIAS WARNING", proc.stdout)

    def test_n5_vs_n20_small_sample_warning_with_valid_timestamps(self):
        def make_rows(n):
            return [
                {
                    "baseline_timestamp": "2026-01-01",
                    "outcome_timestamp": "2026-02-15",  # 45 days (>= 14 days)
                    "actual_satisfaction": 4.5 + (i % 5),
                    "pred_satisfaction": 4.8 + (i % 5) * 0.9,
                }
                for i in range(n)
            ]

        rows_5 = make_rows(5)
        sum_5 = m.evaluate_benchmark_history(rows_5, min_n=5)
        self.assertFalse(sum_5["concurrent_halo_warning"])
        self.assertTrue(sum_5["small_sample_warning"])
        proc_5 = self._run_benchmark_cli(rows_5, ext=".csv")
        self.assertEqual(proc_5.returncode, 0)
        self.assertNotIn("CONCURRENT HALO BIAS WARNING", proc_5.stdout)
        self.assertIn("SMALL-SAMPLE WARNING", proc_5.stdout)

        rows_20 = make_rows(20)
        sum_20 = m.evaluate_benchmark_history(rows_20, min_n=5)
        self.assertFalse(sum_20["concurrent_halo_warning"])
        self.assertFalse(sum_20["small_sample_warning"])
        proc_20 = self._run_benchmark_cli(rows_20, ext=".csv")
        self.assertEqual(proc_20.returncode, 0)
        self.assertNotIn("CONCURRENT HALO BIAS WARNING", proc_20.stdout)
        self.assertNotIn("SMALL-SAMPLE WARNING", proc_20.stdout)
        self.assertIn("Skill_MAE", proc_20.stdout)
        self.assertIn("RMSE_baseline", proc_20.stdout)


class TestAsciiAndNarrowTerminalOutput(unittest.TestCase):
    """Ensure pure ASCII safety (Windows cp1252) and clean 80-column formatting."""

    def test_cli_source_is_pure_ascii(self):
        with open(CLI_PATH, "r", encoding="utf-8") as fh:
            src = fh.read()
        non_ascii = [ch for ch in src if ord(ch) >= 128]
        self.assertEqual(non_ascii, [], "CLI source must remain pure ASCII for Windows safety")

    def test_rendered_report_is_pure_ascii_and_fits_80_columns(self):
        ui = m.TerminalUI(use_color=False)
        res = m.evaluate_model(
            {
                "evaluator_sex": "F",
                "mating_context": "LT",
                "user_looks": 7.5,
                "partner_looks": 8.0,
                "user_income": 85000.0,
                "partner_income": 75000.0,
                "user_full_time": True,
                "partner_full_time": True,
                "months_pre_dating": 1.0,
                "months_together": 8.0,
                "floor_kindness": 8.5,
                "floor_reliability": 8.0,
                "floor_stability": 8.0,
                "floor_values": 7.0,
                "rel_commitment": 8.5,
                "rel_appreciation": 8.0,
                "rel_conflict": 8.0,
                "chem_physical": 8.5,
                "chem_sexual": None,
                "actual_satisfaction": 8.3,
                "maint_domestic_equity": 8.0,
                "maint_differentiation": 7.0,
                "maint_preshift_comm": True,
            }
        )
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            plain = m.render_results(ui, res)

        self.assertEqual([c for c in plain if ord(c) >= 128], [])
        self.assertIn("SUMMARY (AT A GLANCE)", plain)
        self.assertIn("Top Lift :", plain)
        self.assertIn("Top Drag :", plain)
        self.assertIn("Parameter Provenance", plain)
        self.assertIn("Published Estimates:", plain)
        self.assertIn("[", plain)

        for idx, line in enumerate(plain.splitlines(), start=1):
            self.assertLessEqual(
                len(line),
                80,
                msg=f"Line {idx} exceeds 80 columns ({len(line)} chars): {line!r}",
            )


if __name__ == "__main__":
    unittest.main()
