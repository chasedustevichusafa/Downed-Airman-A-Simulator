"""Replay a bundled changing-grid scenario and print each turn."""

import argparse

from map_loader import parse_map
from simulation import Action, Scenario, Simulation


SCENARIOS = {
    "reroute": Scenario(
        "reroute", parse_map("S...E\n....."),
        (((1, 3), (1, 3), (0, 3)),), turn_limit=8,
    ),
    "wait": Scenario(
        "wait", parse_map("S.E\n#.#"),
        (((1, 1), (0, 1), (1, 1)),), turn_limit=3,
    ),
    "capture": Scenario(
        "capture", parse_map("S.E"),
        (((0, 1), (0, 0)),), turn_limit=3,
    ),
    "timeout": Scenario(
        "timeout", parse_map("S.E\n#.#"),
        (((0, 1),),), turn_limit=2,
    ),
}


def print_replay(scenario: Scenario) -> None:
    """Print the turn-by-turn trace for a bundled or recorded scenario."""
    result = Simulation(scenario).run()

    print(f"Scenario: {scenario.name}")
    for row in scenario.grid.rows:
        print(" ".join(row))
    for record in result.turns:
        print(f"Turn {record.turn}. Blocked by obstacles: {sorted(record.blocked_tiles)}")
        if record.replan_reason is not None:
            print(
                f"  Search from {record.position_before} ({record.replan_reason.value}), "
                f"tiles expanded: {record.tiles_expanded}"
            )
        if record.planned_route:
            print(f"  Route for this snapshot: {record.planned_route}")
        if record.action == Action.MOVE:
            print(f"  Move from {record.position_before} to {record.position_after}.")
        elif record.action == Action.WAIT:
            print(f"  Wait at {record.position_before}. No route on this snapshot.")
        else:
            print(f"  Contact at {record.position_before}.")
    print(f"Outcome: {result.outcome.value}")
    print(f"Traveled path: {result.traveled_path}")
    print(
        f"Movement cost: {result.movement_cost} | Waits: {result.waits} | "
        f"Searches: {result.replans} | Total tiles expanded: {result.tiles_expanded}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=SCENARIOS, nargs="?", default="reroute")
    print_replay(SCENARIOS[parser.parse_args().scenario])


if __name__ == "__main__":
    main()
