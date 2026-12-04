# A* evaluation results

## Reproduce the evaluation

Run from the repository root. Run the first command to reproduce the seeded input set. Run the second command by itself to replay the exact checked-in inputs.

```sh
python3 experiments.py generate --directory evaluation --seed 471
python3 experiments.py run --directory evaluation
```

The [input manifest](inputs.json) contains each grid, turn limit, and full obstacle script. The raw outputs contain one row per [static search](static_results.csv) and one row per [simulation run](dynamic_results.csv).
Generate the [static figure](static_comparison.png) and [dynamic figure](dynamic_extraction.png) from those files with `python3 evaluation_figures.py --directory evaluation` after installing the optional plotting dependency listed in `requirements-figures.txt`.

## Static shortest-path comparison

| Map | Size | Shortest cost | A* tiles expanded | Dijkstra tiles expanded | Dijkstra minus A* |
| --- | --- | ---: | ---: | ---: | ---: |
| direct | 1 × 5 | 4 | 4 | 4 | 0 |
| detour | 2 × 5 | 6 | 8 | 8 | 0 |
| unreachable | 2 × 3 | Unreachable | 2 | 2 | 0 |
| comparison | 5 × 9 | 8 | 8 | 30 | 22 |
| 7x7-Open grid | 7 × 7 | 6 | 6 | 21 | 15 |
| 7x7-Staggered gates | 7 × 7 | 18 | 31 | 31 | 0 |
| 11x11-Open grid | 11 × 11 | 10 | 10 | 55 | 45 |
| 11x11-Staggered gates | 11 × 11 | 30 | 91 | 91 | 0 |
| 15x15-Open grid | 15 × 15 | 14 | 14 | 105 | 91 |
| 15x15-Staggered gates | 15 × 15 | 42 | 183 | 183 | 0 |
| dead-end-maze | 9 × 13 | 28 | 68 | 68 | 0 |

A* and Dijkstra agreed on all **11 maps**. They found equal shortest costs on 10 reachable maps and agreed that 1 had no route. A* expanded fewer tiles on 4 maps, the same number on 7, and more on 0.

This compares search effort on fixed grids. Each move costs one unit. A tile counts as expanded when its neighbors are examined. Both algorithms use the same queue rules and map. Dijkstra sets the estimated moves remaining to zero. The known-answer fixtures check the shared search code against independently specified costs.

## Dynamic extraction experiment

Each moving run is paired with a stationary run using the same grid, initial obstacle positions, and turn limit. Both conditions use A* and the same replanning policy. Moving pieces follow precomputed scripts independent of the agent.

The input set has 40 pairs per size and balances five layouts at each size. Scripted pieces start on distinct open tiles away from the endpoints. Each turn they may hold or take one legal step. The moving condition advances the pieces before the first search. The stationary condition holds their starting positions throughout.

| Size | Condition | Runs | Extractions | Extraction rate | Captures | Timeouts | Mean cost on extraction (sample size) | Mean waits | Mean searches | Mean tiles expanded |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 × 7 | moving | 40 | 22 | 55.0% | 14 | 4 | 12.36 (22) | 5.53 | 14.30 | 248.38 |
| 7 × 7 | stationary | 40 | 26 | 65.0% | 0 | 14 | 12.62 (26) | 9.80 | 10.45 | 169.43 |
| 11 × 11 | moving | 40 | 18 | 45.0% | 20 | 2 | 19.78 (18) | 5.45 | 20.52 | 823.42 |
| 11 × 11 | stationary | 40 | 30 | 75.0% | 0 | 10 | 22.00 (30) | 11.00 | 11.75 | 430.85 |
| 15 × 15 | moving | 40 | 21 | 52.5% | 13 | 6 | 29.43 (21) | 10.38 | 32.10 | 2458.50 |
| 15 × 15 | stationary | 40 | 29 | 72.5% | 0 | 11 | 30.34 (29) | 16.50 | 17.23 | 501.38 |
| All sizes | moving | 120 | 61 | 50.8% | 47 | 12 | 20.43 (61) | 7.12 | 22.31 | 1176.77 |
| All sizes | stationary | 120 | 85 | 70.8% | 0 | 35 | 21.98 (85) | 12.43 | 13.14 | 367.22 |

Across **120 matched pairs**, both runs extracted in 53 pairs, only the moving run extracted in 8, only the stationary run extracted in 32, and neither extracted in 27.

The moving condition had 50.8% extraction versus 70.8% for stationary, a difference of -20.0 percentage points (moving minus stationary). The paired counts show that movement sometimes opened a route as well as sometimes preventing extraction.

The pooled 95% paired bootstrap interval is **[-30.0, -10.8] percentage points**. The 10,000 resamples (seed 47141) keep moving and stationary results together and sample within each grid size. The interval describes variability under this synthetic sampling design and does not extrapolate to other environments.

Extraction rate uses all runs in each group. Movement cost counts only actual moves. The completed-cost mean includes successful runs only, and its sample size is shown because the two conditions can succeed on different maps. Mean waits, searches, and tiles expanded include failed runs. Searches include the initial plan.

These trials measure mission outcomes under the selected synthetic scripts. A* finds a shortest route for the current snapshot, and later changes can invalidate that route or end the run. The results describe these layouts and scripts.

- Replay a successful run with `python3 experiments.py replay --trial 7x7-01`.
- Replay a capture with `python3 experiments.py replay --trial 7x7-02`.
- Replay a timeout with `python3 experiments.py replay --trial 7x7-09`.
