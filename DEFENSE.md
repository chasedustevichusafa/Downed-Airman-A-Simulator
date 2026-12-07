# Lesson 41 technical brief and demo

## Model and search guarantee

The project models a fictional extraction task on a rectangular grid. A static search state is the current tile, represented by a row and column. A dynamic simulation state adds the turn number and the positions of the scripted pieces. At the start of each turn, the pieces advance and the agent observes the resulting occupied tiles. Static walls and occupied cells are unavailable. Actions are one horizontal or vertical move, or a wait when the current snapshot has no route. Each move adds one unit of path cost. Waiting adds a turn and leaves movement cost unchanged. The simulator records extraction, tile-contact capture, and timeout as terminal outcomes. The worksheet's suggested positive and negative game rewards were simplified to unit movement cost and separate outcome counts. See [the simulation implementation](simulation.py).

For A*, **estimated total moves = moves so far + estimated moves remaining**. Estimated moves remaining is the absolute row difference plus the absolute column difference to the goal. A legal move changes that sum by at most one and costs one. Obstacles can only increase the number of moves required, so the estimate is both a lower bound and consistent across adjacent tiles. The priority queue chooses the lowest estimated total first, then the lower moves-so-far value, then row and column. A cheaper discovered route replaces the recorded cost and predecessor. Outdated queue entries are discarded when popped. When the goal is selected, its estimate remaining is zero. A cheaper route would have a tile in the queue with a lower total estimate, so the returned cost is optimal for that snapshot. The search follows predecessors backward to recover the route. See [the search implementation](pathfinding.py).

On the detour, the start has zero moves so far and four estimated moves remaining. The first step down gives one move so far plus five remaining. Later, tiles `(0, 2)` and `(1, 3)` each have four moves so far plus two remaining. The queue selects `(0, 2)` first because its row is lower. The selected goal has cost six. The [independent tests](tests/test_search_oracle.py) compare A* with a separate breadth-first search on all 1,024 wall layouts of a 3 × 4 grid with fixed endpoints. They cover tied shortest routes and disconnected goals.

Dijkstra uses the same search engine, movement costs, and tie rule with the remaining-moves estimate set to zero. The paired experiment measures search optimization by comparing expansions at equal optimal cost. A tile counts as expanded when its neighbors are examined, so the goal selection and outdated queue entries do not count.

## Evidence and interpretation

| Result | What it supports |
| --- | --- |
| Static comparison | A* and Dijkstra agreed on all 11 maps. Ten reachable maps had equal costs. One map was unreachable. A* expanded fewer tiles on four maps and tied on seven. On the open comparison map, both cost eight, with eight expansions for A* and thirty for Dijkstra. |
| Dynamic experiment | The moving condition extracted in 61 of 120 runs and the matched stationary condition extracted in 85 of 120. The difference was −20.0 percentage points. The 95% paired bootstrap interval was −30.0 to −10.8 points, based on 10,000 resamples within grid sizes and seed 47141. |
| Effort and outcomes | Moving runs averaged 22.31 searches and 1,176.77 expansions. Stationary runs averaged 13.14 searches and 367.22 expansions. These averages include failed runs. Completed-route costs summarize different subsets of successful runs, so interpret them with their sample sizes. |

See the [evaluation report](evaluation/README.md), [static figure](evaluation/static_comparison.png), and [dynamic figure](evaluation/dynamic_extraction.png) for raw data and reproduction commands.

### Failure analysis

- **A new snapshot can undo a valid route.** Moving trial `11x11-21` finds routes on its first two snapshots and takes two legal moves. On turn 3, a scripted piece occupies the agent's current tile before it can move. The stationary match extracts in 16 moves. A snapshot-optimal plan supports the next move on the observed grid, but the mission outcome depends on how that grid changes.
- **Temporary loss of a route costs time.** In the `wait` scenario, the agent waits on turn 1, then extracts after two moves on the third and final allowed turn. In `timeout`, the blockage persists through two waits. Movement cost stays zero in both waiting turns, while the turn budget is still consumed.
- **More motion changes both effort and outcomes.** Changed snapshots trigger more searches in these trials. Motion can also open a previously blocked passage. Only the moving condition extracted in eight matched pairs, while only the stationary condition extracted in 32. These results describe scripted pieces, a turn limit, full knowledge of current blocked cells, and tile contact in a fictional grid. The model makes no claims about performance beyond those assumptions.

## Five-minute rehearsal

Use these times as a practice budget and adapt them to the course allotment. Have both figures open before starting.

| Time | Show | Explain |
| --- | --- | --- |
| 0:00–0:45 | Starting grid and turn model | The goal, legal moves, observed state, and costs. |
| 0:45–1:45 | `python3 main.py --trace maps/detour.txt` | The tied priorities and why the selected goal proves the six-move cost. |
| 1:45–2:45 | `python3 gui.py`, **Dynamic simulation → Reroute**, then **Step Turn** and **Step Search** | The grid changes on turn 2. Point to the new start and the difference between the proposed route and traveled path. Use `python3 simulation_demo.py reroute` for a terminal replay. |
| 2:45–3:30 | `python3 experiments.py replay --trial 11x11-21` | Show the first route and turn 3 contact. Explain why a successful search on one snapshot can lead to a failed mission. |
| 3:30–4:30 | Static and dynamic figures | The static baseline measures search effort at equal cost. The matched dynamic runs measure extraction outcomes under two conditions. |
| 4:30–5:00 | Limits and reproduction commands | State which parts of the model are simplified and how to regenerate the evidence. |

Be ready to locate route reconstruction in `pathfinding.py`, the start-of-turn contact check in `simulation.py`, and the matched-pair resampling in `experiments.py`. Practice answering why the tied priority still yields an optimal cost, why the oracle test adds confidence despite shared A* and Dijkstra code, and which scenarios the paired interval describes.
