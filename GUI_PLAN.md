# A* desktop app implementation plan

Build and test the full Python desktop app on `codex/astar-desktop-app` for Windows, macOS, and Linux. Keep `main` as the stable Lesson 36 submission. Review the complete app and its validation results on the feature branch before deciding whether to merge.

This plan follows the [scoping worksheet](CS471%20Final%20Project%20Scoping%20Worksheet.docx), the [instructor feedback](feedback%20for%20the%20final%20project%20scoping%20worksheet.md), and the [course milestone plan](PROJECT_PLAN.md).

The desktop branch has a static viewer with playback controls, bundled and custom maps, and a separate **Final routes** view. It draws the A* and Dijkstra routes on clean grids side by side and reports path cost and tiles expanded. The open comparison map demonstrates equal cost of eight moves with different search effort. The deterministic simulation runs through the **Dynamic simulation** tab or `simulation_demo.py`. The [evaluation report](evaluation/README.md) documents the completed static and dynamic experiments. The full map menu, loading saved trial results in the desktop app, and remaining platform checks are still planned.

## Lesson 41 rubric closeout

The [final project rubric](471_Final_Project_Rubric.pdf) allocates 150 points to the technical deliverable and 25 to the presentation and oral defense. The earlier 25-point design worksheet and 50-point functional checkpoint already have evidence in the worksheet, [checkpoint walkthrough](README.md#grading-walkthrough), and regression tests. Keep those demonstrations working. Prioritize the math explanation, independent validation, experimental figures, and failure analysis before adding desktop conveniences.

| Rubric criterion | Evidence already in the project | Work needed before submission |
| --- | --- | --- |
| Algorithm and math integrity (45) | Standard A* with a consistent open-grid estimate, four-way unit-cost moves, and fresh replanning. Known-answer maps test success and exhaustion. | Add the mathematical model and an automated independent shortest-path check. Explain queue priority, stopping, and the limits of snapshot optimality. |
| Proof of learning or optimization (40) | Eleven paired static comparisons and 120 matched moving/stationary runs, with raw data and reproducible commands. | Add baseline figures, paired effect sizes and uncertainty, and a clear explanation of what was optimized. |
| Tactical analysis (35) | The turn trace distinguishes proposed routes, actual movement, waiting, capture, and timeout. Recorded examples include success and failure. | Write an applied analysis of the fictional extraction task with a paired replay, failure modes, measured tradeoffs, and model limits. |
| Code and documentation (30) | Separate map, search, simulation, experiment, and desktop modules. The README has a walkthrough and there are 23 passing tests. | Rehearse the exact submission revision from a clean checkout. Document assumptions, setup, tests, and known limits. Verify the code paths used in the defense. |
| Operational brief (15) | Terminal demo, static route graphs, dynamic desktop playback, and a reproducible results report. | Prepare and time a short walkthrough that links the working agent to the evidence and its implications. |
| Logic defense (10) | Search and simulation logs give concrete decisions to discuss. | Practice explaining the calculations and code independently, including at least one successful search, one stale queue entry or tied priority, one replan, and one failure. |

### First, make the mathematical contract and correctness evidence explicit

- Define the static state as a grid coordinate. Define the dynamic state as the agent coordinate, scripted obstacle positions, and turn number. State what the agent observes before planning, the allowed moves and waits, and when extraction, tile contact, or the turn limit ends a run. Give the update order. One actual move costs one unit, waits consume a turn, and terminal outcomes are reported separately from path cost. Explain the worksheet's proposed game rewards as a scope decision and describe the scoring actually implemented.
- Walk through the detour trace with concrete values. The start has zero moves so far and an estimate of four. The first legal step down has one move so far and an estimate of five. Explain why a legal move changes the estimate by at most one, why walls cannot make the estimate too high, and why selecting the goal from the queue proves the shortest cost on that grid. Show where the code discards outdated entries and reconstructs the route.
- Add a small independent breadth-first search oracle in tests for the unit-cost model. Compare reachability, path length, and returned route legality across a deterministic set of small wall layouts, including a reachable tie and a disconnected goal. A* and Dijkstra currently share search code, so agreement between them alone can miss a shared bug.
- Include the existing dynamic assertions in the final check. The changed snapshot must trigger a new search from the current tile, a stable snapshot can reuse its route, and a failed snapshot search cannot move the agent. Keep A* as the core algorithm and use Dijkstra for the static experimental baseline.

### Then add figures and statistical context to the evaluation

- Generate a static comparison figure directly from `evaluation/static_results.csv`. For each map, show the two expansion counts together, and label the shared optimal cost or unreachable result. Include the 8-versus-30 open grid and the tied dead-end maze. Report the number of wins, ties, and losses and summarize the per-map expansion differences. Treat the maps as a fixed test set.
- Generate a separate figure from `evaluation/dynamic_results.csv` with extraction rates by size and condition. Label denominators and show capture and timeout counts. Report the overall moving-minus-stationary difference and a 95% interval obtained by resampling whole trial pairs within each size with a recorded seed. Keep the pair intact when resampling. Show the four paired outcomes so the reader can see where motion opened a route as well as where it prevented extraction.
- Describe the current result as **search optimization**. The evidence is equal static costs and fewer expansions on some maps. The dynamic experiment uses the same A* policy in both conditions and measures mission outcomes under scripted changes. Show the successful-run sample size beside completed-route cost, and include failed runs when summarizing search effort. Keep the figure generation command, source data, and interpretation together so the figures can be rebuilt.

### Finish the applied analysis and rehearse the defense

- Use `11x11-21` as a paired example. The moving run plans successfully on turns 1 and 2, moves twice, then ends at tile contact on turn 3. The stationary run extracts from the same starting setup. Explain the implications for the fictional task. A valid snapshot plan provides a useful next move, while later changes can invalidate it or terminate the run.
- Discuss a temporary route loss and a timeout alongside the captured run. Explain how waiting consumes time, how repeated searches add computational effort, and why averages over successful runs alone cannot describe all mission outcomes. Bound conclusions to the simplified grid, scripted obstacle movement, tile-contact rule, selected layouts, and turn limits.
- Prepare a short presentation in this order: fictional task and architecture, live six-move detour, a replan and the recorded failure, static comparison figure, dynamic result figure, and limitations. Time the rehearsal against the course allotment. Keep terminal replay commands and figures ready if the desktop window cannot be opened during the defense.
- Re-run the tests and both experiments from a clean copy of the submission revision. Verify the figures against the raw files, record the Python and platform versions actually tested, and confirm that the README commands resolve all inputs. Use the oral rehearsal to verify that the search, simulation, and evaluation code can be explained down to the relevant decisions and calculations.

**Ready for submission when** the mathematical model, independent tests, two reproducible figures, applied analysis, and rehearsed demonstration are all available with the same revision. Keep the branch review and merge decision separate from this rubric check.

### Verification results and next steps

The [technical brief](DEFENSE.md) now contains the math model, a tied-priority walkthrough, the fictional failure analysis, and a five-minute rehearsal sequence. The [evaluation report](evaluation/README.md) includes both figures and the paired extraction interval. A fresh candidate copy passed 25 tests, including the independent check of all 1,024 small wall layouts, and reproduced all six saved evaluation files byte for byte. The terminal replay confirmed the six-move detour, a replan, a recoverable wait, a timeout, and the matched capture/extraction example.

1. **Do a timed spoken rehearsal.** Use the five-minute sequence in the technical brief, adjust for the assigned time, and practice explaining the queue tie, stopping rule, snapshot change, and interpretation of the paired interval. Treat the scripted command check as a technical rehearsal. The spoken defense is still to be rehearsed.
2. **Complete platform checks.** The desktop walkthrough has been exercised on macOS. Run launch, file picker, resizing, playback, and clean-close checks on Windows and Linux and record the versions and outcomes before making a cross-platform support claim.
3. **Freeze the submission revision.** Keep the final figures, raw data, report, and brief together. Confirm the exact revision used for grading with the reproduction commands and keep terminal replays ready as a demo fallback.

## What the checkpoint feedback changes

The instructor confirmed optimal static paths, clean handling of unreachable goals, useful search visualization, and all 14 tests on the submitted checkpoint. The final project priorities are **scripted moving patrols and replanning**, followed by a reproducible **A* versus Dijkstra comparison** and a clear distinction between static optimality and mission success.

| Order | Deliverable | Evidence to review together |
| --- | --- | --- |
| 1 | Build the deterministic simulation and its tests. | One trace shows the grid change and a fresh A* search from the current tile. Recorded scenarios cover extraction, capture, waiting, and timeout. |
| 2 | Run the static baseline comparison and dynamic mission trials. | Both result tables can be regenerated from recorded inputs and commands. |
| 3 | Connect the dynamic model to desktop playback and finish the defense. | A reviewer can play a reroute, inspect the separate final route graphs, and explain the difference between solution quality, search effort, and mission outcome. |

Complete the simulation and experiment runner before optional menu polish or installers. Keep the working terminal checkpoint and the existing **Final routes** view available throughout development.

## What the finished app should demonstrate

| Course goal | What a reviewer can see or reproduce |
| --- | --- |
| Lesson 36 static A* checkpoint | Open the bundled detour, watch each tile selection, and see why the shortest path takes six moves. The terminal fixture still runs without prompting. |
| Lesson 41 changing grid | Run a repeatable fictional scenario where a scripted obstacle changes the legal tiles. See the route recomputed from the current tile and the agent take its next move. |
| Instructor feedback on search | Each replan starts a fresh standard A* search on the current grid. Show when a new search starts and how many tiles it expands. |
| Instructor feedback on evaluation | Compare A* and Dijkstra on the same static inputs. Report dynamic simulation outcomes in a separate experiment using reproducible synthetic scenarios. |

## 1. Build the desktop window and map workflow

- Use Python and Tkinter for the first release. Start the app from a separate `gui.py` entry point. Keep the terminal entry point available for checkpoint grading and regression tests. Start by checking that `python3 -m tkinter` opens a test window on each target system. Document any setup needed by that system.
- Open to the bundled detour map with the grid visible and **Run**, **Step**, **Pause**, and **Reset** easy to find. Put the map selector and speed control above the grid, and the selected tile, scores, and decisions in a details panel beside it. Use the available drawing area to keep cells square and fit both tall and wide maps.
- Reuse `map_loader.py` and `map_choices.py`. Offer the direct, detour, and unreachable fixtures, the size-based menu with its five presets, a new random grid, and the dead-end maze. Add **Open text map** for custom files. Validate dimensions and map contents before replacing the current map. Show a readable error and keep the current map available if loading fails or the file picker is canceled.
- Show a legend for start, goal, walls, open cells, the selected tile, tiles waiting in the queue, tiles already checked, and the final path. Use symbols or outlines alongside color. Keep start and goal identifiable when the final path is drawn.

**Ready when:** A first-time user can launch the app, switch between the bundled maps and a rectangular preset, resize the window, and recover from a bad file.

## 2. Make the existing A* search observable

- Refactor `pathfinding.py` around an iterator that yields one structured update per selected tile. An update should include the position, moves so far, estimated moves remaining, estimated total moves, changes to the queue, and the decision for each legal neighbor. Report the final path, total cost, and expansion count on success, or an explicit no-path result on exhaustion. Keep the terminal adapter on the same search implementation.
- Preserve four-direction movement, the current tie-breaking order, legal-neighbor filtering, and unit movement costs. The remaining-moves estimate counts the horizontal and vertical distance on an open grid. When the goal is removed from the queue, its remaining estimate is zero. An unfinished route that could improve the result would still have a lower estimate in the queue.
- Count a tile as expanded when the search examines its neighbors. Exclude outdated queue entries and the goal when it ends the search before neighbor checks. Count queue entries and expansions separately so the display and experiment tables use the same definitions.
- Make **Step** show exactly one search iteration while paused. **Run** starts or resumes timed playback. **Pause** cancels the next update. **Reset** returns to the loaded map and clears the search. Changing maps cancels pending updates so a previous run cannot modify the new grid. Schedule playback with the window timer, with no waiting inside the search code.
- Show why a legal neighbor was added to the queue or skipped, and display the final cost and the shortest-path explanation beside the highlighted route. For unreachable maps, explain that the queue ran out. A speed change affects playback only. The result must agree with a fast terminal run on the same input.

**Ready when:** The detour returns six moves in both interfaces. On the 9 × 13 maze, the user can pause on a dead end, step once, and resume to the 28-move final route.

## 3. Add a deterministic dynamic simulation

The simulation engine, desktop playback, and four terminal replays are implemented in `simulation.py`, `gui.py`, and `simulation_demo.py`.

Start with repeatable fictional scenarios where scripted moving obstacles change which grid cells are available. This is the proposed interpretation of the instructor’s synthetic patrol feedback. The original worksheet described sightlines, active pursuit, and separate enemy and drone behavior. The first complete app uses scripted grid pieces and tile contact for capture, with no sightline or pursuit model. Record that scope decision in the final presentation so the evaluation claims match what the simulator does.

- Give each scenario a stable name, a base map, initial obstacle positions, a per-turn movement script, and a maximum turn count. Store a seed only if generation uses randomness and record the generator settings. Bundled scenarios should include a detour, temporary loss of a route, and a case that does not reach extraction.
- On each turn, advance the scripted pieces, freeze the resulting grid, and check whether a piece occupies the agent’s tile. End in capture if it does. Otherwise, use the current route if its grid snapshot is still valid. Start a fresh A* search from the agent’s current position when the blocked tiles change or there is no reusable route. Execute only the next move on that snapshot. If no route exists, wait for the next turn. End upon extraction or at the turn limit.
- Give the display separate **Step search** and **Step turn** actions in dynamic mode. Search steps explain a single replan on a frozen grid. A turn advances the simulation once, with automatic playback showing the replan before the agent moves. Show the turn number, why the route changed, planned route, and distance actually traveled. Record a trace entry for each replan, wait, and terminal outcome.
- Use one unit of path cost per actual move. Count waits and turns separately. Track extraction, capture, and timeout as outcomes. The worksheet’s proposed negative move and failure rewards and positive extraction reward can be shown as a separate game score if needed for the defense. Keep rewards out of the A* queue and out of the reported path cost.
- Visualize what happens when the route changes after a move. Explain that A* optimizes the route on the current snapshot. Future obstacle positions can change the best route over the entire run.

### Implement and verify the turn rules

1. Put the simulation rules and state in a Python module that can run without a window. Keep the scenario definitions and expected outcomes separate from the desktop drawing code. Validate the base map, the scripted pieces' positions, and the positive turn limit when a scenario loads.
2. Record the turn number, position before and after the turn, occupied cells for that snapshot, whether a search ran, tiles expanded, and the action taken. Log a distinct reason when the current snapshot has no route. Track the path actually traveled independently from the route currently proposed by A*.
3. Test the order with tiny scenarios. Check fixture expectations by hand before using them as assertions.

| Simulation fixture | Acceptance check |
| --- | --- |
| Grid changes after the first move | The next search begins at the agent's new tile. The action taken is legal on the new snapshot, and completed movement cost counts only moves actually made. |
| Grid stays unchanged | The remaining route is reused and the turn contributes zero new expansions. |
| Route temporarily disappears | The agent waits in place, movement cost stays unchanged, and a later turn can find a route when the grid changes again. |
| Tile contact | The scripted piece reaches the agent's tile at the start of a turn. The simulation records capture before another agent move. |
| Turn limit | A scenario with no completed route stops at the configured limit and reports timeout. A scenario that reaches the goal on the last allowed turn reports extraction. |
| Replay | Two runs with the same input produce the same turn records, final traveled path, and outcome. |

**Ready when:** Replaying the same scenario produces the same positions, reroutes, costs, expansion counts, and outcome. A test confirms that a fresh search starts from the current tile after a change. The screen distinguishes waiting for a route from a finished run.

## 4. Collect and display Lesson 41 evidence

The command-line runner, saved inputs and results, and individual trial replays are implemented. Loading the results for review in the desktop interface remains planned.

Keep the experiment runner independent of the desktop window so the results can be reproduced from the terminal. Use the same simulation and search functions as the app. Save trial records as comma-separated values and let the app load those results for review.

| Experiment | Inputs and controls | Report |
| --- | --- | --- |
| Static shortest paths | Use the same start, goal, walls, movement costs, and tie-breaking for A* and Dijkstra. Run Dijkstra through the same search with the remaining-moves estimate set to zero. Include open maps, detours, a maze, and unreachable maps at several sizes. | Check that both searches agree on reachability and optimal cost. Compare expansions for each paired map. Report cost and expansions separately. Document any cases where the estimate gives little benefit. |
| Dynamic simulation | Run at least 100 dynamic trials across several sizes. Pair each with a stationary-obstacle run using the same base map, initial positions, and turn limit. Record the map, script or seed, and trial identifier. | Report the trial count, extraction rate, capture and timeout counts, completed-route cost, turns waited, replans, and total expansions across all searches. Show the number of successful runs used to summarize cost. |

- Compute extraction rate as successful extractions divided by all trials in the group. Count expansions across failed as well as successful searches. Record actual movement cost in every trial and report completed-route cost with its sample size so early failures do not make one group appear more efficient.
- In the app, show static and dynamic results in separate views. Give the static view a side-by-side cost and expansion comparison. Give the dynamic view outcome counts and per-size summaries, with a way to pick a saved run and replay it.
- Use fixtures with independently known answers to test correctness because A* and Dijkstra share search code. Save the exact command and inputs used to produce the results. For the defense, show the six-move checkpoint, one dynamic reroute, one failure, and one table for each experiment. Explain why equal static costs show agreement and why different expansion counts measure search effort.

### Make the evaluation reproducible

1. Define a fixed list of static fixtures and record the map dimensions and expected reachability. Use the existing open comparison as a smoke test. Both searches should cost eight moves, with eight tiles expanded by A* and thirty by Dijkstra. Include cases where expansion counts tie as well as cases where they differ.
2. Emit one static record per map and algorithm with map identifier, dimensions, reachability, path cost, and tiles expanded. Compare each pair before aggregating. Treat reachability or cost disagreements as errors to investigate. Keep the path cost empty for an unreachable goal. Report the difference in expansion counts alongside the two counts so the result is readable when one search expands zero tiles.
3. Define the dynamic trial set before looking at the outcomes. Run at least 100 moving-piece trials across several sizes and a matched stationary run for each input. Save the trial identifier, condition, base map, script or seed, turn limit, outcome, actual movement cost, turns, waits, replans, and total tiles expanded. Record which inputs produced the showcased success and failure.
4. Present static cost agreement and expansion differences in their own table. In a separate dynamic table, group by size and condition and show the total runs, success rate, capture and timeout counts, and completed-run cost with its sample size. When a group has zero successful runs, mark the completed-run cost unavailable. Keep failed-run expansion counts in the effort summary.
5. State the limits of each result in the defense. Static cost agreement applies to one fixed grid. In the dynamic experiment, each replan solves its snapshot. A mission can still fail after an optimal replan because the next snapshot may differ or the run may reach its turn limit.

**Ready when:** Both reports regenerate, the static costs agree, and the recorded inputs replay a dynamic success and failure.

## 5. Verify before proposing a merge

| Verification | Pass condition |
| --- | --- |
| Terminal regression | The existing checkpoint commands and tests still pass, including four moves, six moves, no path, and option 7 pacing. |
| Search and simulation tests | Structured updates agree with final results. Costs and expansion counts follow their definitions. Seeded or scripted runs reproduce all recorded outcomes. |
| Playback tests | Pause, single-step, speed changes, reset, and map changes behave consistently. A timer from a canceled run cannot advance another run. |
| Cross-platform test | On Windows, macOS, and Linux, record the Python and Tk versions and verify launch, file selection, resizing, timed playback, keyboard navigation, and clean close. Check 40 × 40, 40 × 5, and 5 × 40 grids. |
| Reproducibility | Run the automated checks and both experiments from a clean checkout using the README. Record the commit tested and the platform results. |

The first release runs from source. Package standalone installers after the source release has been tested if the class needs them. Prepare a feature-branch review with screenshots, a short demo recording, the evaluation results, and any platform checks still pending. Merge into `main` only after review and explicit approval.
