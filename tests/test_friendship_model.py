#!/usr/bin/env python3
"""
Unit tests for male_friendship_model_cli.py (tests/test_friendship_model.py).

NOTE ON FIXTURES:
All numerical trait ratings, hours, incomes, and benchmark rows below are
explicitly synthetic test vectors constructed to verify mathematical
invariants, boundary behavior, warning logic, and ASCII/width constraints.
They are not empirical survey records.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import male_friendship_model_cli as fm


class TestFriendshipModel(unittest.TestCase):
    def test_weight_rows_normalize_to_one(self) -> None:
        for ctx, h_eff in [("ACTIVITY", 0.0), ("ACTIVITY", 150.0), ("CORE", 0.0), ("CORE", 49.9), ("CORE", 50.0), ("CORE", 250.0)]:
            w = fm.get_normalized_weights(ctx, h_eff)
            self.assertEqual(len(w), 4)
            self.assertAlmostEqual(sum(w), 1.0, places=10, msg=f"Weights failed sum=1.0 for {ctx}, H={h_eff}")
            self.assertTrue(all(x > 0.0 for x in w))
        norm_custom = fm.normalize_weight_tuple((0.5, 0.2, 0.1, 0.1))
        self.assertAlmostEqual(sum(norm_custom), 1.0, places=10)
        self.assertAlmostEqual(norm_custom[0], 0.5 / 0.9, places=10)

    def test_to_zscore_and_hall_tier_boundaries(self) -> None:
        self.assertAlmostEqual(fm.to_zscore(1.0), -3.0, places=10)
        self.assertAlmostEqual(fm.to_zscore(5.5), 0.0, places=10)
        self.assertAlmostEqual(fm.to_zscore(10.0), 3.0, places=10)
        # Out-of-range inputs are clipped to [-3, +3]
        self.assertAlmostEqual(fm.to_zscore(-5.0), -3.0, places=10)
        self.assertAlmostEqual(fm.to_zscore(25.0), 3.0, places=10)

        self.assertEqual(fm.classify_hall_tier(0.0), "Acquaintance (<50h)")
        self.assertEqual(fm.classify_hall_tier(49.9), "Acquaintance (<50h)")
        self.assertEqual(fm.classify_hall_tier(50.0), "Casual (50-89h)")
        self.assertEqual(fm.classify_hall_tier(89.9), "Casual (50-89h)")
        self.assertEqual(fm.classify_hall_tier(90.0), "Friend (90-199h)")
        self.assertEqual(fm.classify_hall_tier(199.9), "Friend (90-199h)")
        self.assertEqual(fm.classify_hall_tier(200.0), "Close Friend (200h+)")

    def test_archetype_1_trust_breach_hits_core_harder_than_activity(self) -> None:
        # Synthetic test vector: low loyalty + betrayal flag
        base = {
            "user_loyalty": 8.0,
            "friend_loyalty": 3.0,
            "betrayal_flag": True,
            "user_agency": 7.0,
            "friend_agency": 7.5,
            "friend_humor": 8.5,
            "values_alignment": 6.5,
            "shared_hours_total": 25.0,
            "interaction_mode": "shared_activity",
        }
        res_core = fm.evaluate_model({**base, "friendship_context": "CORE"})
        res_act = fm.evaluate_model({**base, "friendship_context": "ACTIVITY"})
        self.assertGreater(res_core["psi_trust"], res_act["psi_trust"])
        self.assertGreater(res_core["psi_total"], res_act["psi_total"])
        self.assertLess(res_core["c_ij"], res_act["c_ij"])

    def test_archetype_2_rivalry_and_pre_status_bond_scaling(self) -> None:
        # Synthetic test vector: large status gap with varying rivalry & pre-status bond
        base = {
            "friendship_context": "CORE",
            "user_status": 5.0,
            "friend_status": 9.0,
            "shared_hours_total": 120.0,
            "friend_loyalty": 8.0,
            "values_alignment": 7.5,
        }
        res_zero = fm.evaluate_model({**base, "status_rivalry": 0.0, "pre_status_bond": False})
        res_high_new = fm.evaluate_model({**base, "status_rivalry": 0.9, "pre_status_bond": False})
        res_high_pre = fm.evaluate_model({**base, "status_rivalry": 0.9, "pre_status_bond": True})

        self.assertAlmostEqual(res_zero["psi_envy"], 0.0, places=10)
        self.assertGreater(res_high_new["psi_envy"], 1.0)
        self.assertAlmostEqual(
            res_high_pre["psi_envy"],
            res_high_new["psi_envy"] * 0.45,
            places=10,
        )

    def test_archetype_3_high_hours_and_maintenance_offset_modest_traits(self) -> None:
        # Synthetic test vector: modest initial traits evaluated at 0h vs 260h with strong camaraderie/maint
        base = {
            "friendship_context": "CORE",
            "user_loyalty": 7.0,
            "friend_loyalty": 6.0,
            "user_agency": 6.5,
            "friend_agency": 4.8,
            "friend_humor": 6.0,
            "values_alignment": 6.5,
            "bond_camaraderie": 9.0,
            "bond_vulnerability": 8.8,
            "maint_reciprocity": 9.0,
            "maint_support": 9.0,
            "maint_repair": 8.8,
        }
        res_0 = fm.evaluate_model({**base, "shared_hours_total": 0.0})
        res_260 = fm.evaluate_model({**base, "shared_hours_total": 260.0})
        self.assertGreater(res_260["gamma"], 0.5)
        self.assertGreater(res_260["dynamic_bond"], res_0["dynamic_bond"])
        self.assertGreater(res_260["pred_satisfaction"], res_0["pred_satisfaction"])

    def test_archetype_4_zero_hours_exact_c_ij_and_halo_cutoffs(self) -> None:
        # Synthetic test vector with standout trait (friend_agency=9.2) and shared ordeal
        base = {
            "friendship_context": "CORE",
            "user_loyalty": 7.0,
            "friend_loyalty": 7.5,
            "user_agency": 6.5,
            "friend_agency": 9.2,
            "friend_humor": 8.0,
            "values_alignment": 7.0,
            "bond_camaraderie": 2.0,
            "bond_vulnerability": 2.0,
            "shared_ordeal": True,
        }
        for mode in ("step", "smooth"):
            res_0 = fm.evaluate_model({**base, "shared_hours_total": 0.0}, decay_mode=mode)
            self.assertAlmostEqual(res_0["gamma"], 0.0, places=10)
            self.assertAlmostEqual(res_0["dynamic_bond"], res_0["c_ij"], places=10)

        res_30 = fm.evaluate_model({**base, "shared_hours_total": 30.0})
        res_60 = fm.evaluate_model({**base, "shared_hours_total": 60.0})
        res_90 = fm.evaluate_model({**base, "shared_hours_total": 90.0})
        self.assertGreater(res_30["h_halo"], res_60["h_halo"])
        self.assertGreater(res_60["h_halo"], 0.0)  # shared ordeal halo active under 90h
        self.assertAlmostEqual(res_90["h_halo"], 0.0, places=10)

    def test_archetype_5_pre_crisis_b_vuln_skip_and_both_skip(self) -> None:
        # Synthetic test vector
        base = {
            "friendship_context": "CORE",
            "shared_hours_total": 80.0,
            "friend_loyalty": 8.0,
            "values_alignment": 7.5,
            "bond_camaraderie": 8.2,
        }
        res_skip_vuln = fm.evaluate_model({**base, "bond_vulnerability": None})
        self.assertEqual(res_skip_vuln["b_core_status"], "pre_crisis_proxy")
        self.assertTrue(res_skip_vuln["crisis_untested"])
        self.assertAlmostEqual(res_skip_vuln["b_core"], 8.2, places=10)

        res_skip_both = fm.evaluate_model({**base, "bond_camaraderie": None, "bond_vulnerability": None})
        self.assertEqual(res_skip_both["b_core_status"], "skipped")
        self.assertTrue(res_skip_both["crisis_untested"])
        self.assertIsNone(res_skip_both["b_core"])
        # Re-normalization keeps score healthy instead of dragging to zero
        self.assertGreater(res_skip_both["pred_satisfaction"], 5.0)

    def test_archetype_6_mollenhorst_activity_starvation_and_club_buffer(self) -> None:
        # Mollenhorst 7-yr retention anchor check: (1 - 0.10)**7 ~= 0.4783
        self.assertAlmostEqual(fm.compounded_survival(0.10, years=7) / 100.0, 0.4782969, places=5)

        base = {
            "friendship_context": "CORE",
            "shared_hours_total": 140.0,
            "friend_loyalty": 7.5,
            "values_alignment": 7.0,
            "maint_reciprocity": 7.0,
            "maint_support": 7.0,
            "maint_repair": 7.0,
        }
        res_starved = fm.evaluate_model({
            **base,
            "interaction_mode": "talk_text_only",
            "recurring_ritual": False,
            "group_club_anchor": False,
        })
        res_active = fm.evaluate_model({
            **base,
            "interaction_mode": "shared_activity",
            "recurring_ritual": True,
            "group_club_anchor": False,
        })
        res_club = fm.evaluate_model({
            **base,
            "interaction_mode": "shared_activity",
            "recurring_ritual": True,
            "group_club_anchor": True,
        })
        self.assertTrue(res_starved["activity_starved"])
        self.assertFalse(res_active["activity_starved"])
        self.assertLess(res_starved["scen_a_surv"], res_active["scen_a_surv"])
        self.assertGreater(res_club["scen_a_surv"], res_active["scen_a_surv"])

    def test_archetype_7_scenario_c_retains_trust_hazard_and_no_double_counting(self) -> None:
        # Scenario C must retain trust breach hazard when betrayal_flag=True
        base = {
            "friendship_context": "CORE",
            "shared_hours_total": 180.0,
            "interaction_mode": "shared_activity",
            "recurring_ritual": True,
            "group_club_anchor": True,
            "initiation_share": 0.5,
            "partner_support": "supportive",
            "maint_reciprocity": 7.0,
            "maint_support": 7.0,
            "maint_repair": 7.0,
        }
        res_clean = fm.evaluate_model({**base, "betrayal_flag": False, "friend_loyalty": 7.5})
        res_betray = fm.evaluate_model({**base, "betrayal_flag": True, "friend_loyalty": 3.5})
        self.assertFalse(res_clean["scen_c_trust_retained"])
        self.assertTrue(res_betray["scen_c_trust_retained"])
        self.assertLess(res_betray["scen_c_surv"], res_clean["scen_c_surv"])

        # Equal-mean permutation of (maint_reciprocity, maint_support, maint_repair) produces identical h_0
        p1 = fm.evaluate_model({**base, "maint_reciprocity": 9.0, "maint_support": 6.0, "maint_repair": 6.0})
        p2 = fm.evaluate_model({**base, "maint_reciprocity": 6.0, "maint_support": 9.0, "maint_repair": 6.0})
        p3 = fm.evaluate_model({**base, "maint_reciprocity": 6.0, "maint_support": 6.0, "maint_repair": 9.0})
        self.assertAlmostEqual(p1["h_0"], p2["h_0"], places=10)
        self.assertAlmostEqual(p2["h_0"], p3["h_0"], places=10)

    def test_qualitative_checkin_does_not_alter_t0_scores(self) -> None:
        base = {
            "friendship_context": "CORE",
            "shared_hours_total": 0.0,
            "friend_loyalty": 7.5,
            "friend_agency": 7.5,
            "friend_humor": 7.0,
            "values_alignment": 7.0,
        }
        res_none = fm.evaluate_model(base)
        res_checked = fm.evaluate_model({
            **base,
            "checkin_shared_doing": 2.0,
            "checkin_crisis_safety": 2.0,
            "checkin_partner_bridge": False,
        })
        self.assertAlmostEqual(res_none["c_ij"], res_checked["c_ij"], places=10)
        self.assertAlmostEqual(res_none["dynamic_bond"], res_checked["dynamic_bond"], places=10)
        self.assertAlmostEqual(res_none["pred_satisfaction"], res_checked["pred_satisfaction"], places=10)

    def test_provenance_table_and_cli_flag(self) -> None:
        parsed = fm._parse_cli_args(["--show-provenance", "--no-color", "--decay-mode", "smooth"])
        self.assertTrue(parsed["show_provenance"])
        self.assertFalse(parsed["use_color"])
        self.assertEqual(parsed["decay_mode"], "smooth")

        ui = fm.TerminalUI(use_color=False)
        table = fm.render_provenance_table(ui)
        self.assertIn("PUBLISHED_ESTIMATE", table)
        self.assertIn("TRANSLATED_PROXY", table)
        self.assertIn("HEURISTIC_PRIOR", table)
        self.assertIn("hall_close_friend_hours", table)

    def test_benchmark_concurrent_halo_and_sample_size_warnings(self) -> None:
        # Case 1: missing timestamps -> concurrent halo warning + small sample warning (N=5)
        rows_missing = [
            {
                "actual_satisfaction": 5.0 + (i % 4),
                "pred_satisfaction": 5.2 + (i % 4) * 0.85,
            }
            for i in range(5)
        ]
        b_missing = fm.evaluate_benchmark_history(rows_missing, min_n=5)
        self.assertTrue(b_missing["concurrent_halo_warning"])
        self.assertEqual(b_missing["missing_ts_rows"], 5)
        self.assertTrue(b_missing["small_sample_warning"])
        self.assertIn("rmse_model", b_missing["satisfaction_skill"])

        # Case 2: same-week timestamps (<14d) -> concurrent halo warning
        rows_short = [
            {
                "baseline_timestamp": "2026-01-01",
                "outcome_timestamp": "2026-01-05",
                "actual_satisfaction": 5.0 + (i % 4),
                "pred_satisfaction": 5.2 + (i % 4) * 0.85,
            }
            for i in range(5)
        ]
        b_short = fm.evaluate_benchmark_history(rows_short, min_n=5)
        self.assertTrue(b_short["concurrent_halo_warning"])
        self.assertEqual(b_short["short_gap_rows"], 5)
        self.assertTrue(b_short["small_sample_warning"])

        # Case 3: N=20 with >=14d gap -> neither warning triggered
        rows_20 = [
            {
                "baseline_timestamp": "2026-01-01",
                "outcome_timestamp": "2026-02-15",
                "actual_satisfaction": 5.0 + (i % 5),
                "pred_satisfaction": 5.1 + (i % 5) * 0.9,
            }
            for i in range(20)
        ]
        b_20 = fm.evaluate_benchmark_history(rows_20, min_n=5)
        self.assertFalse(b_20["concurrent_halo_warning"])
        self.assertFalse(b_20["small_sample_warning"])
        self.assertEqual(b_20["valid_longitudinal_rows"], 20)

        # Verify CLI benchmark output prints expected warnings & RMSE
        ui = fm.TerminalUI(use_color=False)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
            json.dump(rows_short, tmp)
            tmp_path = tmp.name
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = fm.run_benchmark_mode(ui, tmp_path)
            out = buf.getvalue()
            self.assertEqual(rc, 0)
            self.assertIn("CONCURRENT HALO BIAS WARNING", out)
            self.assertIn("RMSE", out)
            self.assertIn("EXPLORATORY SAMPLE", out.upper()) if "EXPLORATORY SAMPLE" in out.upper() else self.assertIn("N < 20", out)
        finally:
            os.unlink(tmp_path)

    def test_cli_source_is_pure_ascii_and_report_within_80_cols(self) -> None:
        cli_path = os.path.join(REPO_ROOT, "male_friendship_model_cli.py")
        with open(cli_path, "r", encoding="utf-8") as fh:
            src = fh.read()
        non_ascii = [(i, ch) for i, ch in enumerate(src) if ord(ch) >= 128]
        self.assertEqual(non_ascii, [], f"Non-ASCII chars found in CLI source: {non_ascii[:5]}")

        ui = fm.TerminalUI(use_color=False)
        res = fm.evaluate_model({
            "friendship_context": "CORE",
            "shared_hours_total": 130.0,
            "friend_loyalty": 8.0,
            "friend_agency": 7.5,
            "friend_humor": 7.0,
            "values_alignment": 7.5,
            "bond_camaraderie": 8.5,
            "bond_vulnerability": None,
            "interaction_mode": "shared_activity",
            "recurring_ritual": True,
            "actual_satisfaction": 6.4,
            "actual_bond": 8.2,
            "checkin_shared_doing": 7.0,
            "checkin_crisis_safety": 6.0,
            "checkin_partner_bridge": True,
        })
        report = fm.render_results(ui, res)
        over_80 = [(idx + 1, len(line), line) for idx, line in enumerate(report.splitlines()) if len(line) > 80]
        self.assertEqual(over_80, [], f"Lines exceeding 80 cols: {over_80}")


if __name__ == "__main__":
    unittest.main()
