# Downed Airman: A* Simulator

## Quick demo and tests

Open a terminal in the project folder from `main` or an extracted source release. You should see `main.py`, `gui.py`, and `evaluation/`.

| Test | What to run or click | What to look for |
| --- | --- | --- |
| **1. Static A*** | `python3 main.py --trace maps/detour.txt` | The trace ends with **Shortest-path check** and **6 moves**. |
| **2. A* versus Dijkstra** | `python3 gui.py`, then select **Open grid comparison** and click **Run**. | **Final routes** shows both paths at cost **8**. A* expands **8 tiles** and Dijkstra expands **30**. |
| **3. Dynamic replan** | In the app, choose **Dynamic simulation → Reroute**. Click **Step Turn**, then **Step Search**. | On turn 2, A* restarts from **(0, 1)**. Keep clicking **Step Search** to see the proposed route in dashed amber. The solid green line shows the path already traveled. |
| **4. Failed mission** | `python3 experiments.py replay --trial 11x11-21` | The agent finds routes on the first two turns, but an obstacle occupies its tile on turn 3. The run ends in capture. |
| **5. Results and tests** | `python3 experiments.py run`, then `python3 -m unittest discover -s tests`. | **11 static comparisons**, **120 matched dynamic pairs**, and **25 passing tests**. |

The [grading walkthrough](#grading-walkthrough) below explains each result and what to say during the demo.

Downed Airman is a CS471 Python project that uses A* (pronounced “A-star”) to find the shortest path through a fictional grid.

## Grading walkthrough

Run this sequence from the same project folder. The source targets Python 3.7 or later. For the desktop steps, run `python3 -m tkinter` and close the test window. The terminal demo, automated tests, and experiments use the standard library and can run without a desktop window.

### 1. Verify the Lesson 36 terminal checkpoint

```sh
python3 main.py --trace maps/detour.txt
python3 main.py maps/direct.txt
python3 main.py --trace maps/unreachable.txt
```

These commands load predefined text maps without prompting. On the detour map, point out `S` for start, `E` for extraction, `#` for a wall, and `.` for an open tile. The search shows the selected tile (`@`), tiles waiting in the queue (`o`), and tiles whose neighbors have been checked (`x`).

- **Forced detour.** The initial estimate is four moves, but the wall forces the first step down. The trace ends with **Shortest-path check**, `Steps: 6`, and `Path cost: 6 (one unit per move)`. Explain that A* selects the lowest estimated total, which adds moves so far to estimated moves remaining. At the goal, the estimate remaining is zero. Any shorter route would still have a tile in the queue with a lower estimate.
- **Direct route.** Expect four moves and cost four. Each horizontal or vertical move costs one unit.
- **Unreachable goal.** Expect `Frontier exhausted before reaching the goal.` and `No path to extraction.` The program exits cleanly.

### 2. Compare the two final routes on the same fixed grid

```sh
python3 gui.py
```

Select **Open grid comparison** and click **Run**. The **Final routes** tab opens when A* finishes. Check that both green paths start and end at the same labeled cells and both cost **8**. A* expands **8 tiles** and Dijkstra expands **30** on this map. A tile counts as expanded when the algorithm checks its neighbors. Explain that Dijkstra uses the same movement rules and costs with the remaining-moves estimate set to zero. The equal costs check solution agreement. The expansion counts compare search effort.

### 3. Demonstrate a fresh A* search after the grid changes

1. In the same window, open **Dynamic simulation** and select **Reroute**.
2. Click **Step Turn** once. The agent moves from `(0, 0)` to `(0, 1)`.
3. Click **Step Search** once. Turn 2 shows that `(0, 3)` became blocked and `(1, 3)` cleared. Check that A* starts a new search from `(0, 1)`.
4. Continue using **Step Search** until the dashed amber proposed route appears. The agent should still be at `(0, 1)`. The solid green line marks the route already traveled.
5. Click **Run** to finish. Try **Pause** during playback and **Reset** afterward. The expected outcome is extraction in **six moves**. The terminal replay, `python3 simulation_demo.py reroute`, also reports **two searches**.

Say what changed and why the search starts over. Standard A* computes an optimal route for the current grid snapshot. The next turn can change which tiles are available.

### 4. Show why a shortest path can still end in mission failure

```sh
python3 experiments.py replay --trial 11x11-21
python3 experiments.py replay --trial 11x11-21 --condition stationary
```

The moving run finds a route on each of the first two snapshots and moves twice. On turn 3, a scripted obstacle occupies the agent’s tile before it can move again, and the run ends in capture. The matched stationary run uses the same starting setup and turn limit and reaches extraction. Explain that finding a shortest route answers a question about one fixed snapshot. Extraction is an outcome measured over the entire run.

### 5. Reproduce the evaluation and run the test suite

```sh
python3 experiments.py run --directory evaluation
python3 -m unittest discover -s tests -v
```

The experiment command reads the saved map layouts and obstacle scripts in `evaluation/inputs.json`. It regenerates both raw result files and the [evaluation report](evaluation/README.md). Check for these results:

| Evaluation | Expected result | What it demonstrates |
| --- | --- | --- |
| Static A* versus Dijkstra | Agreement on all 11 maps. Equal costs on 10 reachable maps, one unreachable map, and fewer tiles expanded by A* on four maps with seven ties. | Shortest-path agreement and search effort on identical fixed grids. |
| Moving versus stationary obstacles | 120 matched pairs. Moving: **61/120 extracted (50.8%)**. Stationary: **85/120 extracted (70.8%)**. Both conditions use A*. | Mission success in the specified synthetic scenarios. Extraction rate counts every run, including captures and timeouts. |
| Automated checks | **25 tests pass** and the runner prints `OK`. | Map validation, known path costs, unreachable cases, terminal behavior, turn rules, and experiment pairing. |

For the defense, show the static and dynamic tables separately. Path cost counts actual moves at one unit per move. Waiting adds no movement cost. Report completed-run cost with its sample size, since each condition can succeed on different trials. Scripted obstacles model changing grid cells and tile contact in this simulation.

## Project Status

`main` contains the Lesson 36 terminal checkpoint, the turn-based desktop and terminal simulation, and the reproducible Lesson 41 experiments. The source distribution includes the saved inputs, reports, and figures. Desktop verification was performed on macOS with Python 3.14.7 and Tk 9.0.4. Windows and Linux desktop checks are pending.

- [Project scoping worksheet](CS471%20Final%20Project%20Scoping%20Worksheet.docx)
- [Milestone plan and exit criteria](PROJECT_PLAN.md)
- [Lesson 36 checkpoint build plan](PROJECT_PLAN.md#lesson-36--terminal-checkpoint)
- [Contributor guidelines](AGENTS.md)
- [Desktop app implementation plan](GUI_PLAN.md)
- [Scoping worksheet feedback](feedback%20for%20the%20final%20project%20scoping%20worksheet.md)
- [Checkpoint feedback](feedback%20for%20the%20final%20project%20checkpoint.md)

## Replay a changing grid

Run `python3 gui.py`, open **Dynamic simulation**, and select **Reroute**. Click **Step Turn** once, then **Step Search**. On turn 2, the display shows that `(0, 3)` became blocked, `(1, 3)` cleared, and A* restarted from `(0, 1)`. Continue stepping through the search to see the dashed amber proposed route appear before the agent moves. The solid green line shows the path already traveled.

- **Run** plays the snapshot, search steps, and resulting action. **Pause** stops playback at the current display.
- **Step Turn** completes the current turn, including any search. **Step Search** advances one search update at a time. Once the search reports its result, the next step applies the action. A turn that needs no search advances directly to its action.
- **Reset** returns to the selected scenario's initial grid. Use **Wait**, **Capture**, or **Timeout** in the selector to see the other outcomes.

For a terminal replay, run these commands from the repository folder:

```sh
python3 simulation_demo.py reroute
python3 simulation_demo.py wait
python3 simulation_demo.py capture
python3 simulation_demo.py timeout
```

| Scenario | Expected result |
| --- | --- |
| `reroute` | The grid changes on turn 2 and A* starts over from `(0, 1)`. Extraction takes six moves and two searches. |
| `wait` | The first snapshot has no route. The agent waits once, then reaches extraction in two moves on the last allowed turn. |
| `capture` | A scripted piece reaches the agent’s tile. The simulation ends before the agent searches or moves. |
| `timeout` | The route stays blocked. The agent waits twice and the simulation ends with zero movement cost. |

Each turn logs the occupied tiles, any new search and its expansion count, and the action taken. The proposed route applies to the current snapshot. The traveled path records only actual moves. Each move costs one unit and waits add no movement cost. Obstacle scripts list their initial tile and subsequent turn positions. Each piece stays on its last tile once its script ends.

## Lesson 41 evaluation

Read the [evaluation report](evaluation/README.md) for the reproduction commands, saved inputs, raw results, and individual trial replays. The report links to both figures. Rebuilding the figures requires Python 3.11 or later and the optional dependency in `requirements-figures.txt`. Install it in a virtual environment with `python3 -m pip install -r requirements-figures.txt`, then run `python3 evaluation_figures.py`. The app, simulations, experiments, and test suite run without that dependency.

Use the [technical brief and rehearsal guide](DEFENSE.md) for the mathematical explanation, failure analysis, and five-minute demo sequence. A* and Dijkstra agreed on all 11 static maps. In the separate mission experiment, 61 of 120 moving runs extracted compared with 85 of 120 matched stationary runs. Both dynamic conditions used A*.

## Try the interactive map menu

Run `python3 main.py` from the repository root in a terminal. Enter the number of rows and columns, each from 5 to 40, then choose a layout. Choices 1 through 5 are fixed for each size.

1. Open grid
2. Middle gate
3. Bottom gate
4. Staggered gates
5. Wide barrier
6. New random grid
7. Dead-end maze

Choice 7 turns on the search trace automatically and pauses for one second after each displayed search iteration. Try 5 rows and 5 columns for a shorter demo, or 9 rows and 13 columns to see A* investigate four branches that end near the goal. On the larger example, the shortest route goes around the branches along the bottom edge and takes 28 moves.

Choice 6 guarantees a walkable route and records the layout in the local `.random-map-history.sqlite3` file. It avoids the five presets and every random layout recorded for that size. Keep the history file to preserve that guarantee across runs. If the available layouts ever run out, the script asks you to choose another size. Git ignores the history file.

Run `python3 main.py --trace` to see the search for any menu layout. With redirected input and no map file, the script loads the bundled detour map unless you pass `--choose-map`.

## Map file format

Maps are rectangular UTF-8 text grids. Use exactly one `S` for the start and one `E` for extraction. A `.` is open and a `#` is a wall. Coordinates are zero-based `(row, column)`, starting at the upper left. Each horizontal or vertical move costs one.

## How A* works

The terminal leaves one space between tiles so equal row and column counts look closer to square in a typical terminal font. It colors the start green, the goal magenta, and walls red. During the search, the selected tile is yellow, queued tiles are cyan, and checked tiles are blue. Open tiles use the terminal’s default text color. Redirected output uses plain text by default. Use `--color never` to turn colors off or `--color always` to force them.

1. **Score routes.** Moves so far counts the moves in the best route found to a tile. Estimated moves remaining counts the horizontal and vertical moves needed to reach the goal on an open grid. Estimated total moves adds the two values. Walls can only add moves, so the estimate never exceeds the moves actually needed.
2. **Check neighbors.** Select the tile with the lowest estimated total moves from the frontier, the queue of tiles waiting to be checked. The map supplies only legal one-step destinations. When a route improves the number of moves needed to reach a neighbor, remember the previous tile and add the neighbor to the queue.
3. **Confirm the shortest path.** Once the goal is selected, the remaining estimate is zero. Any shorter route would still have a tile in the queue with a lower estimate. Follow the remembered tiles from the goal back to the start, then reverse their order. If the queue empties before the goal is selected, there is no path.

Follow the numbered comments in [pathfinding.py](pathfinding.py) to see each step in code.

## How each commit improved the project

This list follows the project from setup through the desktop merge into `main`.

| Commit | Improvement |
| --- | --- |
| `c3253b9` | Established the project scope and repository guidelines by adding the scoping worksheet and `AGENTS.md`. |
| `3db14b2` | Added the first Git ignore rule to control which local feedback files were tracked. |
| `3fb49f6` | Turned the worksheet into a milestone plan and set up the README contribution log. |
| `da2af34` | Renamed the README to identify A* as the simulator’s core algorithm. |
| `c4f1dad` | Made Checkpoint 1 runnable with a Python map loader, A* search, three known-answer maps, and automated tests. |
| `dcf195f` | Brought the updated README title and the runnable checkpoint into the same history. |
| `e5665fc` | Made the search observable with a starting grid, per-tile trace, and explanation of why A* stops. |
| `c75f631` | Made tile states easier to distinguish with color and focused the trace on legal moves and spelled-out scores. |
| `57dfe7e` | Added selectable dimensions, repeatable layouts, and random layouts with saved no-repeat history. |
| `40d63d6` | Added consistent space between columns so square and rectangular grids are easier to read. |
| `8bab2d9` | Added a dead-end maze that shows A* exploring branches outside the final path. |
| `dd1555e` | Paced each maze iteration with a one-second pause so viewers can follow the exploration. |
| `1bfab19` | Fixed a test hang by piping input explicitly so subprocesses cannot wait at the interactive map menu. |
| `bb1d664` | Made the checkpoint repeatable for a first-time reviewer with exact commands and expected outputs. |
| `edfb356` | Added the scoping feedback to version control so the instructor’s guidance was available in the repository. |
| `1bb15dd` | Established the cross-platform desktop plan while keeping the terminal checkpoint available. |
| `138a9a9` | Added the desktop search viewer and side-by-side final paths for A* and Dijkstra, with cost and expansion counts. |
| `8b89548` | Added and formatted the checkpoint write-up so the submitted prototype and evaluation approach were documented alongside the code. |
| `aa0f4c3` | Restored the original wording of the checkpoint paragraph for an accurate record of the submission. |
| `13956cb` | Added the original checkpoint write-up to `main` so the terminal submission could stand on its own. |
| `804b193` | Recorded the checkpoint feedback and turned its technical recommendations into simulation, evaluation, and defense checks. |
| `3273a96` | Implemented scripted grid changes, replanning from the current tile, turn records, and deterministic outcome tests. |
| `a322923` | Made the final evaluation reproducible by saving all inputs, per-run results, summaries, and replay commands. |
| `2f2a6ff` | Added dynamic desktop playback with step controls and separate proposed and traveled paths while preserving the static comparison. |
| `4c232b8` | Added the grading walkthrough and documented how the earlier commits built up the project. |
| `4c4b1db` | Added the grading rubric so the final evidence can be checked against the course criteria. |
| `ccc3c82` | Added independent correctness checks, paired statistics, reproducible figures, and the technical defense guide. |
| `69cf3a8` | Put the five-step quick demo and expected outputs at the top of the README. |
| `544fe97` | Reconciled the checkpoint and desktop README histories before merging. |
| `c3ed97e` | Merged the desktop app and final evaluation into `main`. |

## Contribution Log

### 2026-12-06 21:11 MST — Prepare the merged source for release

- Updated `README.md` so release and `main` users can run the demo from the project folder. Documented the platform actually tested and updated the commit history through the merge.
- Updated `GUI_PLAN.md` to record the completed merge and remaining platform checks. Verified all twenty-five tests, the key terminal demos, and regeneration of all six evaluation files from a clean copy of the source.

### 2026-12-06 21:02 MST — Prepare the desktop branch for review

- Resolved the README merge conflict with `main` by retaining the desktop grading walkthrough and the checkpoint contribution entry from `main`. The checkpoint paragraph and feedback files were preserved.
- Verified the merged content with the twenty-five-test suite and regenerated both experiment summaries.

### 2026-12-04 11:01 MST — Put the quick demo first

- Added a five-step checklist directly under the README title with the exact commands, desktop controls, and expected results. Kept the detailed grading walkthrough below it and added the rubric evidence commit to the history summary.
- Verified the detour and failed-mission commands, both experiment counts, and all twenty-five tests.

### 2026-12-04 10:17 MST — Complete the technical rubric evidence

- Added an independent shortest-path oracle, paired extraction intervals, reproducible evaluation figures, and `DEFENSE.md` with the model, failure analysis, and rehearsal guide. Updated `GUI_PLAN.md` with verification results and remaining presentation and platform checks.
- All twenty-five tests passed. A fresh candidate copy reproduced all six evaluation files byte for byte and passed the terminal defense replays. The spoken rehearsal and Windows and Linux desktop checks remain open.

### 2026-12-04 10:13 MST — Audit the plan against the final project rubric

- Reviewed the rubric added in `4c4b1db` and added a Lesson 41 closeout checklist to `GUI_PLAN.md`. Prioritized the math model, independent correctness checks, reproducible figures, statistical context, applied failure analysis, and oral rehearsal.
- All twenty-three existing tests passed. The added evidence and rehearsal steps are planned work.

### 2026-12-04 09:15 MST — Document the final grading walkthrough and commit history

- Expanded the top of `README.md` into an ordered demo with expected outputs for the checkpoint, final-route comparison, replanning, a failed mission, and the two experiments. Added a commit-by-commit summary through the dynamic desktop playback.
- Verified the terminal commands, experiment summaries, test suite, documented desktop steps on macOS, and coverage of the desktop branch’s commit history.

### 2026-12-04 09:11 MST — Focus the plans on technical deliverables

- Revised `GUI_PLAN.md` and `PROJECT_PLAN.md` to focus on the implementation, evaluation, and demo checks. Verified the planning text and checked the original feedback files against Git.

### 2026-12-04 09:10 MST — Add changing-grid desktop playback

- Added a **Dynamic simulation** tab in `gui.py` with Run, Pause, Step Turn, Step Search, and Reset. It shows which cells changed, why A* replans, the proposed route, and the traveled path. Static searches still open the side-by-side **Final routes** view.
- Updated `simulation.py` so desktop playback and batch runs consume the same turn events. All twenty-three tests passed. A macOS window check covered all four scenarios, playback controls, route overlays, and the static comparison. The saved evaluation outputs reproduced byte for byte.

### 2026-12-04 09:06 MST — Run and save the Lesson 41 experiments

- Added `experiments.py` to compare A* with Dijkstra on 11 static maps and run 120 matched moving and stationary pairs across three sizes. Saved exact inputs, per-run results, interpretation, and replay commands in `evaluation/`.
- All twenty-two tests passed. Regenerated the four evaluation files byte for byte in a temporary directory, checked the paired counts, and replayed the documented extraction, capture, and timeout examples.

### 2026-12-04 09:01 MST — Implement deterministic changing-grid simulation

- Added `simulation.py` for turn rules, fresh A* searches on changed grids, route reuse, and structured move, wait, contact, and outcome records. Added `simulation_demo.py` with four reproducible scenarios and documented the replay commands.
- Added five tests in `tests/test_simulation.py`. All twenty tests passed. Verified all four replay commands and the existing terminal detour and unreachable demonstrations.

### 2026-12-04 08:53 MST — Turn checkpoint feedback into a final project plan

- Reviewed the instructor's checkpoint feedback and expanded `GUI_PLAN.md` on the desktop branch. Added a delivery order, dynamic scenario acceptance tests, and reproducible static and dynamic evaluation steps.
- All fifteen existing tests passed. Implementing dynamic simulation and collecting final evaluation results remained open at this point.

### 2026-11-22 22:36 MST — Add the Lesson 36 checkpoint paragraph

- Added the team's original wording in `checkpoint paragraph.md`. Verified that the file matches the restored paragraph on the desktop branch.

### 2026-11-22 22:33 MST — Restore the checkpoint paragraph

- Restored the team's original wording in `checkpoint paragraph.md`. Verified the text and ran `git diff --check`.

### 2026-11-22 22:32 MST — Polish the Lesson 36 checkpoint write-up

- Rewrote `checkpoint paragraph.md` as a structured Markdown summary of the static prototype, fixed-map results, and planned dynamic simulation.
- All 15 tests passed. Terminal runs confirmed costs of 4 and 6 for the direct and detour maps and reported no path for the unreachable map.

### 2026-11-22 21:51 MST — Preserve the final-route comparison

- Added a standing requirement in `AGENTS.md` for future desktop iterations to keep side-by-side final route drawings, comparable search metrics, and a clear unreachable result. Verified the open comparison and unreachable cases with the checkpoint test suite.

### 2026-11-22 21:46 MST — Draw the final routes and compare with Dijkstra

- Added `gui.py` on the desktop app branch with step-by-step A* playback and a separate final view that draws both routes. Shared the search in `pathfinding.py` and added `maps/comparison.txt` to demonstrate equal optimal costs with different expansion counts.
- All fifteen tests passed. A macOS window check verified playback controls, the comparison view, and the unreachable case. On the open comparison map, both algorithms returned cost 8, with 8 tiles expanded by A* and 30 by Dijkstra.

### 2026-11-20 13:01 MST — Expand the desktop app plan for the final project

- Updated `GUI_PLAN.md` on the desktop app branch after reviewing the original worksheet and instructor feedback. The plan now covers static playback, scripted dynamic simulation, cost and outcome definitions, separate Lesson 41 experiments, platform verification, and the conditions for a feature-branch review.
- Verified the plan links and ran the existing fourteen checkpoint tests. The desktop implementation and experiments are still planned work.

### 2026-11-20 12:53 MST — Plan the cross-platform desktop app

- Created the `codex/astar-desktop-app` branch and wrote `GUI_PLAN.md`. The plan covers shared A* iterations, map selection, playback controls, Windows, macOS, and Linux testing, and the conditions for merging into `main`.
- Verified the README plan link and ran the existing checkpoint suite. Desktop implementation and platform testing are future work on the feature branch.

### 2026-11-19 09:44 MST — Put the checkpoint testing procedure first

- Added a first-run checklist to `README.md` with setup requirements, fixed-map commands, expected results, and a walkthrough of the detour trace. Moved interactive map selection below the checkpoint procedure.
- Verified the documented commands and results. The detour takes six moves, the direct route takes four, the unreachable trace exhausts its queue, and all fourteen tests pass.

### 2026-11-19 09:41 MST — Prevent the checkpoint tests from waiting for menu input

- Updated the terminal test helper in `tests/test_checkpoint.py` to pipe empty input by default and use scripted answers for menu tests. All fourteen tests passed with both redirected input and interactive terminal input.

### 2026-11-18 14:16 MST — Pace each dead-end maze iteration

- Updated `main.py` and `pathfinding.py` so option 7 prints each search iteration and waits one second before continuing. The final path prints immediately after the goal iteration’s pause.
- All fourteen tests passed. The maze test confirms one one-second pause per displayed iteration and checks that pauses occur after the iteration details are printed.

### 2026-11-18 14:13 MST — Add a dead-end maze for the search demo

- Added option 7 in `main.py` and a repeatable maze in `map_choices.py`. The maze gives A* several promising branches to explore before it reaches the goal by the bottom row. The menu choice turns on the trace automatically.
- All fourteen tests passed. The new terminal test verifies that A* explores four dead ends outside the final 28-move path on a 9 × 13 grid.

### 2026-11-18 14:07 MST — Space terminal map columns

- Added one space between columns in the starting map and search snapshots. Updated terminal output assertions in `tests/test_checkpoint.py`.
- All thirteen tests passed. Verified the row counts and column spacing for 5 × 5, 40 × 5, and 5 × 40 grids in both views.

### 2026-11-18 14:04 MST — Add map size and layout selection

- Added the startup menu in `main.py` and layout generation in `map_choices.py`. Rows and columns can each range from 5 to 40. Each size has five fixed layouts and a random layout that excludes presets and prior random selections through local history.
- Updated the checkpoint instructions to show both the menu and the direct fixture commands. All thirteen tests passed, covering menu input validation, distinct and solvable presets, and twenty nonrepeating random maps.

### 2026-11-18 14:00 MST — Trace only legal moves

- Added walkable neighbor generation to `map_loader.py` and updated `pathfinding.py` to score and display only those destinations. The map still shows walls as part of the grid.
- All ten tests passed. The trace test confirms that the first detour step lists the single legal move and omits the wall and off-grid coordinates.

### 2026-11-18 13:56 MST — Color the terminal map

- Added distinct colors to the starting map, search snapshots, and their legends in `main.py` and `pathfinding.py`. The map symbols remain visible in plain text. Added a color option for forcing or disabling terminal colors.
- All nine tests passed. The new terminal test verifies six distinct tile styles, plain redirected output, and identical trace text with or without color.

### 2026-11-18 13:55 MST — Spell out search terms in the terminal

- Replaced the one-letter score names with full labels in `pathfinding.py`, the README walkthrough, and `PROJECT_PLAN.md`. The trace defines the three scores, the queue, and the search markers before showing any decisions. The starting map explains its coordinates and symbols.
- Updated `AGENTS.md` to keep terminal wording and teaching comments explicit. Updated the terminal test to check the new wording and verified all eight tests.

### 2026-11-18 13:49 MST — Align the checkpoint docs with the terminal demo

- Updated `AGENTS.md`, `PROJECT_PLAN.md`, and the README command list to cover the starting grid and `--trace` walkthrough. The demo steps now show how to explain both optimality and an exhausted frontier.
- Reran all eight tests and checked the traced detour and unreachable runs before committing the terminal UI changes.

### 2026-11-18 13:49 MST — Use h in the A* explanation

- Updated the helper name and trace in `pathfinding.py` and the explanations in `README.md` and `PROJECT_PLAN.md` to use `h` for the estimated moves remaining. Verified the traced demo and all eight tests.

### 2026-11-18 13:47 MST — Show the starting map

- Updated `main.py` to display the loaded map and its tile legend before A* starts, in both the standard output and trace modes.
- Updated the terminal tests to check that the unmarked map appears first for the default, unreachable, and traced runs. All eight tests passed.

### 2026-11-18 13:46 MST — Show A* exploration in the terminal

- Added `--trace` in `main.py` and connected it to the search in `pathfinding.py`. The trace shows grid snapshots, scores, neighbor decisions, and the reason A* can stop at the goal or report no route.
- Added a terminal regression test for the case where A* proves the result optimal while other tiles are still queued. All eight tests passed, and both the detour and unreachable traces were checked manually.

### 2026-11-18 13:39 MST — Implement the Python terminal checkpoint

- Added `map_loader.py` for grid validation, `pathfinding.py` for A* with detailed comments, and `main.py` for the terminal demo. Added three static map fixtures, Python tests, and a Git ignore rule for Python bytecode caches.
- Documented the map format, exact run and test commands, and an A* walkthrough using the detour map.
- All seven tests passed. The terminal demos returned six moves, four moves, and no path as expected. A* also agreed with breadth-first search on all 1,024 wall layouts for a 3 × 4 grid with fixed endpoints.

### 2026-11-18 13:37 MST — Detail the Lesson 36 build plan

- Expanded `PROJECT_PLAN.md` with a proposed Python file layout, map and CLI contracts, the A* implementation sequence, and a demo checklist. Added three static fixture designs with expected costs and step counts.
- Verified the planned fixture results independently with breadth-first search. The planned Python modules, fixtures, and tests are the next implementation work.

### 2026-11-18 09:01 MST — Add the README and logging rule

- Created `README.md` with the project overview, checkpoint status, reference links, and a record of work to date.
- Updated `AGENTS.md` to require a detailed, timestamped README entry with each contribution, including the affected work and verification results.
- Checked the README links against the workspace and reviewed Git history to confirm the setup and ignore-rule entries below.

### 2026-11-18 08:58 MST — Turn instructor feedback into a milestone plan

- Reviewed the instructor’s feedback and created `PROJECT_PLAN.md` with tasks and exit criteria for the scope refinement, Lesson 36 terminal checkpoint, dynamic simulation, and Lesson 41 defense.
- Planned fresh A* searches when the grid changes, a consistent movement-cost model, and a Dijkstra comparison on static maps. Planned at least 100 reproducible dynamic trials across multiple map sizes.

### 2026-11-18 08:56 MST — Add the worksheet feedback ignore rule

- Added `.gitignore` so the local worksheet feedback Markdown stays out of version control. Commit `3db14b2`.

### 2026-11-17 21:40 MST — Set up the repository and contributor guide

- Added the CS471 scoping worksheet and `AGENTS.md` in the initial commit, `c3253b9`.
- Used the worksheet to document the project scope, Python conventions, terminal checkpoint, and final evaluation metrics in the contributor guide.
