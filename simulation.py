"""Run A* on successive snapshots of a fictional grid."""

from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet, List, Optional, Tuple

from map_loader import GridMap, Position, parse_map
from pathfinding import SearchResult, search_steps


class Action(str, Enum):
    MOVE = "move"
    WAIT = "wait"
    CONTACT = "contact"


class Outcome(str, Enum):
    EXTRACTION = "extraction"
    CAPTURE = "capture"
    TIMEOUT = "timeout"


class ReplanReason(str, Enum):
    INITIAL_PLAN = "initial plan"
    GRID_CHANGED = "blocked tiles changed"
    NO_REUSABLE_ROUTE = "no reusable route"


@dataclass(frozen=True)
class Scenario:
    """Each obstacle script lists its starting tile and subsequent turn positions.

    Repeating a position makes the obstacle wait. It stays on the last tile
    after the script ends, so short scripts need no extra padding.
    """

    name: str
    grid: GridMap
    obstacle_scripts: Tuple[Tuple[Position, ...], ...]
    turn_limit: int

    def __post_init__(self) -> None:
        if parse_map("\n".join(self.grid.rows)) != self.grid:
            raise ValueError("The base grid must match its start and goal markers.")
        if self.turn_limit <= 0:
            raise ValueError("The turn limit must be positive.")
        for script in self.obstacle_scripts:
            if not script or any(not self.grid.is_walkable(tile) for tile in script):
                raise ValueError("Every obstacle script must contain only walkable tiles.")
            for previous, following in zip(script, script[1:]):
                row_change = abs(previous[0] - following[0])
                column_change = abs(previous[1] - following[1])
                if row_change + column_change > 1:
                    raise ValueError("A scripted obstacle can move at most one tile per turn.")

    def blocked_tiles(self, turn: int) -> FrozenSet[Position]:
        """Return the cells occupied by obstacles on the specified turn."""
        return frozenset(script[min(turn, len(script) - 1)] for script in self.obstacle_scripts)


@dataclass(frozen=True)
class TurnRecord:
    turn: int
    position_before: Position
    position_after: Position
    blocked_tiles: FrozenSet[Position]
    action: Action
    replan_reason: Optional[ReplanReason]
    planned_route: Tuple[Position, ...]
    tiles_expanded: int
    outcome: Optional[Outcome]


@dataclass(frozen=True)
class SimulationResult:
    turns: Tuple[TurnRecord, ...]
    traveled_path: Tuple[Position, ...]
    outcome: Outcome

    @property
    def movement_cost(self) -> int:
        return len(self.traveled_path) - 1

    @property
    def waits(self) -> int:
        return sum(record.action == Action.WAIT for record in self.turns)

    @property
    def replans(self) -> int:
        """Count all search calls, including the initial plan and failed searches."""
        return sum(record.replan_reason is not None for record in self.turns)

    @property
    def tiles_expanded(self) -> int:
        return sum(record.tiles_expanded for record in self.turns)


class Simulation:
    """Advance one simulation turn at a time, with no interface or timing."""

    def __init__(self, scenario: Scenario) -> None:
        self.scenario = scenario
        self.position = scenario.grid.start
        self.outcome: Optional[Outcome] = None
        self._turns: List[TurnRecord] = []
        self._traveled = [self.position]
        self._remaining_route: Tuple[Position, ...] = ()
        self._last_blocked_tiles: Optional[FrozenSet[Position]] = None

    def _search_snapshot(self, occupied: FrozenSet[Position]) -> SearchResult:
        base_grid = self.scenario.grid
        rows = [list(row) for row in base_grid.rows]
        for row, column in occupied:
            rows[row][column] = "#"

        # The current position becomes the search start, even after the
        # agent has left the original start marker on the base map.
        snapshot = GridMap(tuple("".join(row) for row in rows), self.position, base_grid.goal)
        for event in search_steps(snapshot):
            if isinstance(event, SearchResult):
                return event
        raise RuntimeError("A* ended without reporting a result.")

    def step(self) -> TurnRecord:
        """Move obstacles first, then resolve one agent action on that snapshot."""
        if self.outcome is not None:
            raise ValueError("This simulation has already finished.")

        turn = len(self._turns) + 1
        occupied = self.scenario.blocked_tiles(turn)
        previous = self.position
        replan_reason = None
        planned_route: Tuple[Position, ...] = ()
        tiles_expanded = 0

        if previous in occupied:
            # Contact ends the turn before the agent can plan or move.
            action = Action.CONTACT
            self.outcome = Outcome.CAPTURE
        else:
            if self._last_blocked_tiles is None:
                replan_reason = ReplanReason.INITIAL_PLAN
            elif occupied != self._last_blocked_tiles:
                replan_reason = ReplanReason.GRID_CHANGED
            elif not self._remaining_route:
                replan_reason = ReplanReason.NO_REUSABLE_ROUTE

            if replan_reason is not None:
                result = self._search_snapshot(occupied)
                self._remaining_route = result.path or ()
                tiles_expanded = result.tiles_expanded

            planned_route = self._remaining_route
            if planned_route:
                # Take one step and keep the suffix for the next turn. A
                # changed obstacle snapshot will invalidate that suffix.
                action = Action.MOVE
                self.position = planned_route[1]
                self._traveled.append(self.position)
                self._remaining_route = planned_route[1:]
            else:
                action = Action.WAIT

            if self.position == self.scenario.grid.goal:
                self.outcome = Outcome.EXTRACTION
            elif turn == self.scenario.turn_limit:
                self.outcome = Outcome.TIMEOUT

        self._last_blocked_tiles = occupied
        record = TurnRecord(
            turn, previous, self.position, occupied, action,
            replan_reason, planned_route, tiles_expanded, self.outcome,
        )
        self._turns.append(record)
        return record

    def run(self) -> SimulationResult:
        """Finish the scenario and return all records, including manual steps."""
        while self.outcome is None:
            self.step()
        return SimulationResult(tuple(self._turns), tuple(self._traveled), self.outcome)
