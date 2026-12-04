"""Check turn order, deterministic replay, and simulation outcomes."""

import unittest

from map_loader import parse_map
from pathfinding import SearchIteration, SearchResult
from simulation import Action, Outcome, ReplanReason, Scenario, Simulation, TurnPreview
from simulation_demo import SCENARIOS


class SimulationTests(unittest.TestCase):
    def test_playback_exposes_replan_and_proposed_route_before_moving(self):
        scenario = SCENARIOS["reroute"]
        simulation = Simulation(scenario)
        first_turn = simulation.step()

        preview = simulation.advance()
        self.assertIsInstance(preview, TurnPreview)
        self.assertEqual(preview.newly_blocked, {(0, 3)})
        self.assertEqual(preview.newly_cleared, {(1, 3)})
        self.assertEqual(preview.replan_reason, ReplanReason.GRID_CHANGED)
        self.assertEqual(preview.position, first_turn.position_after)
        self.assertFalse(preview.reusable_route)

        event = simulation.advance()
        self.assertIsInstance(event, SearchIteration)
        self.assertEqual(event.selected, preview.position)
        while isinstance(event, SearchIteration):
            self.assertEqual(simulation.position, preview.position)
            event = simulation.advance()
        self.assertIsInstance(event, SearchResult)
        self.assertEqual(event.path[0], preview.position)
        self.assertEqual(simulation.traveled_path, ((0, 0), (0, 1)))

        resolved = simulation.step()
        self.assertEqual(resolved.turn, 2)
        self.assertEqual(resolved.planned_route, event.path)
        self.assertEqual(simulation.traveled_path[-1], event.path[1])
        self.assertEqual(simulation.run(), Simulation(scenario).run())

    def test_changed_grid_replans_from_current_tile_then_reuses_route(self):
        scenario = SCENARIOS["reroute"]
        simulation = Simulation(scenario)
        first_turn = simulation.step()
        self.assertEqual(first_turn.position_after, (0, 1))
        self.assertIn((0, 3), first_turn.planned_route)
        self.assertEqual(first_turn.replan_reason, ReplanReason.INITIAL_PLAN)

        result = simulation.run()
        changed_turn = result.turns[1]
        self.assertEqual(changed_turn.replan_reason, ReplanReason.GRID_CHANGED)
        self.assertEqual(changed_turn.position_before, first_turn.position_after)
        self.assertEqual(changed_turn.planned_route[0], (0, 1))
        self.assertNotIn((0, 3), changed_turn.planned_route)
        self.assertGreater(changed_turn.tiles_expanded, 0)
        for turn in result.turns[2:]:
            self.assertIsNone(turn.replan_reason)
            self.assertEqual(turn.tiles_expanded, 0)
        for turn in result.turns:
            self.assertTrue(scenario.grid.is_walkable(turn.position_after))
            self.assertNotIn(turn.position_after, turn.blocked_tiles)
        self.assertEqual(result.outcome, Outcome.EXTRACTION)
        self.assertEqual(result.movement_cost, 6)
        self.assertEqual(result.replans, 2)
        self.assertEqual(result.tiles_expanded, sum(turn.tiles_expanded for turn in result.turns[:2]))
        self.assertEqual(result, Simulation(scenario).run())

    def test_temporary_route_loss_waits_then_extracts_on_last_turn(self):
        result = Simulation(SCENARIOS["wait"]).run()
        wait, resumed, final = result.turns
        self.assertEqual(wait.action, Action.WAIT)
        self.assertEqual(wait.position_before, wait.position_after)
        self.assertFalse(wait.planned_route)
        self.assertGreater(wait.tiles_expanded, 0)
        self.assertIsNone(wait.outcome)
        self.assertEqual(resumed.replan_reason, ReplanReason.GRID_CHANGED)
        self.assertEqual(final.turn, 3)
        self.assertEqual(final.outcome, Outcome.EXTRACTION)
        self.assertEqual(result.traveled_path, ((0, 0), (0, 1), (0, 2)))
        self.assertEqual(result.movement_cost, 2)
        self.assertEqual(result.waits, 1)

    def test_contact_ends_turn_before_search_or_move(self):
        simulation = Simulation(SCENARIOS["capture"])
        result = simulation.run()
        contact, = result.turns
        self.assertEqual(contact.action, Action.CONTACT)
        self.assertEqual(contact.outcome, Outcome.CAPTURE)
        self.assertEqual(contact.position_before, contact.position_after)
        self.assertEqual(result.movement_cost, 0)
        self.assertEqual(result.replans, 0)
        self.assertEqual(result.tiles_expanded, 0)
        with self.assertRaises(ValueError):
            simulation.step()

    def test_unreachable_snapshot_times_out_at_turn_limit(self):
        result = Simulation(SCENARIOS["timeout"]).run()
        self.assertEqual(result.outcome, Outcome.TIMEOUT)
        self.assertEqual(result.turns[-1].turn, 2)
        self.assertEqual(result.turns[-1].replan_reason, ReplanReason.NO_REUSABLE_ROUTE)
        self.assertEqual(result.movement_cost, 0)
        self.assertEqual(result.waits, 2)
        self.assertEqual(result.replans, 2)

    def test_scenario_rejects_invalid_scripts_and_turn_limit(self):
        grid = parse_map("S.E\n#.#")
        for script in ((), ((1, 0),), ((2, 1),), ((0, 0), (0, 2))):
            with self.subTest(script=script), self.assertRaises(ValueError):
                Scenario("invalid", grid, (script,), turn_limit=3)
        with self.assertRaises(ValueError):
            Scenario("invalid limit", grid, (), turn_limit=0)
