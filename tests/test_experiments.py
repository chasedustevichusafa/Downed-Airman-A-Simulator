"""Verify that the evaluation isolates the intended comparison."""

import unittest

from experiments import paired_extraction_intervals, run_dynamic, run_static, scenario_for_condition


class ExperimentTests(unittest.TestCase):
    def test_bootstrap_keeps_each_pair_and_size_population_intact(self):
        records = [
            {"rows": size, "columns": size, "trial_id": f"{size}-{index}",
             "condition": condition, "outcome": outcome}
            for size, count, outcomes in (
                (7, 1, ("extraction", "timeout")),
                (11, 3, ("timeout", "extraction")),
            )
            for index in range(count)
            for condition, outcome in zip(("moving", "stationary"), outcomes)
        ]
        intervals = paired_extraction_intervals(records, draws=40)
        self.assertEqual(intervals[(7, 7)], (1, 1, 1))
        self.assertEqual(intervals[(11, 11)], (-1, -1, -1))
        self.assertEqual(intervals["All sizes"], (-0.5, -0.5, -0.5))
        self.assertEqual(intervals, paired_extraction_intervals(reversed(records), draws=40))

    def test_static_runner_rejects_wrong_known_answer(self):
        fixture = {"map_id": "wrong-answer", "grid": ["S.E"], "expected_cost": 1}
        with self.assertRaisesRegex(ValueError, "Unexpected static cost"):
            run_static([fixture])

    def test_matched_runs_share_initial_state_and_differ_only_in_motion(self):
        item = {
            "trial_id": "temporary-block",
            "layout": "single passage",
            "grid": ["S.E", "#.#"],
            "turn_limit": 3,
            "obstacle_scripts": [[[0, 1], [1, 1]]],
        }
        moving = scenario_for_condition(item, "moving")
        stationary = scenario_for_condition(item, "stationary")
        self.assertEqual(moving.grid, stationary.grid)
        self.assertEqual(moving.turn_limit, stationary.turn_limit)
        self.assertEqual(moving.blocked_tiles(0), stationary.blocked_tiles(0))
        self.assertNotEqual(moving.blocked_tiles(1), stationary.blocked_tiles(1))

        moving_result, stationary_result = run_dynamic([item])
        self.assertEqual(moving_result["trial_id"], stationary_result["trial_id"])
        self.assertEqual(moving_result["outcome"], "extraction")
        self.assertEqual(moving_result["movement_cost"], 2)
        self.assertEqual(stationary_result["outcome"], "timeout")
        self.assertEqual(stationary_result["movement_cost"], 0)
