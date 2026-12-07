"""Run A* on successive snapshots of a fictional grid."""

from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet, Iterator, List, Optional, Tuple, Union

from map_loader import GridMap, Position, parse_map
from pathfinding import SearchIteration, SearchResult, search_steps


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
class TurnPreview:
    """The new obstacle snapshot and planning decision before the agent acts."""

    turn: int
    position: Position
    blocked_tiles: FrozenSet[Position]
    newly_blocked: FrozenSet[Position]
    newly_cleared: FrozenSet[Position]
    replan_reason: Optional[ReplanReason]
    reusable_route: Tuple[Position, ...]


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


PlaybackEvent = Union[TurnPreview, SearchIteration, SearchResult, TurnRecord]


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
        self._active_turn: Optional[Iterator[PlaybackEvent]] = None

    def _snapshot_grid(self, occupied: FrozenSet[Position]) -> GridMap:
        base_grid = self.scenario.grid
        rows = [list(row) for row in base_grid.rows]
        for row, column in occupied:
            rows[row][column] = "#"

        # The current position becomes the search start, even after the
        # agent has left the original start marker on the base map.
        return GridMap(tuple("".join(row) for row in rows), self.position, base_grid.goal)

    @property
    def traveled_path(self) -> Tuple[Position, ...]:
        return tuple(self._traveled)

    def advance(self) -> PlaybackEvent:
        """Show the next snapshot, search step, proposed route, or resolved turn."""
        if self.outcome is not None:
            raise ValueError("This simulation has already finished.")
        if self._active_turn is None:
            self._active_turn = self._turn_events()
        event = next(self._active_turn)
        if isinstance(event, TurnRecord):
            self._active_turn = None
        return event

    def step(self) -> TurnRecord:
        """Finish one turn, including any search already started by playback."""
        while True:
            event = self.advance()
            if isinstance(event, TurnRecord):
                return event

    def _turn_events(self) -> Iterator[PlaybackEvent]:
        turn = len(self._turns) + 1
        occupied = self.scenario.blocked_tiles(turn)
        previous = self.position
        replan_reason = None
        planned_route: Tuple[Position, ...] = ()
        tiles_expanded = 0
        contact = previous in occupied
        if not contact:
            if self._last_blocked_tiles is None:
                replan_reason = ReplanReason.INITIAL_PLAN
            elif occupied != self._last_blocked_tiles:
                replan_reason = ReplanReason.GRID_CHANGED
            elif not self._remaining_route:
                replan_reason = ReplanReason.NO_REUSABLE_ROUTE

        old_occupied = (
            self.scenario.blocked_tiles(0) if self._last_blocked_tiles is None
            else self._last_blocked_tiles
        )
        yield TurnPreview(
            turn, previous, occupied, occupied - old_occupied, old_occupied - occupied,
            replan_reason, self._remaining_route if replan_reason is None and not contact else (),
        )

        if contact:
            # Contact ends the turn before the agent can plan or move.
            action = Action.CONTACT
            self.outcome = Outcome.CAPTURE
        else:
            if replan_reason is not None:
                # Yield the real search steps and the proposed route before
                # applying the move. Batch runs consume the same events.
                for event in search_steps(self._snapshot_grid(occupied)):
                    if isinstance(event, SearchResult):
                        self._remaining_route = event.path or ()
                        tiles_expanded = event.tiles_expanded
                    yield event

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
        yield record

    def run(self) -> SimulationResult:
        """Finish the scenario and return all records, including manual steps."""
        while self.outcome is None:
            self.step()
        return SimulationResult(tuple(self._turns), tuple(self._traveled), self.outcome)
