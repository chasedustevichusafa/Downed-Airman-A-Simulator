"""Generate, run, and report reproducible static and changing-grid experiments."""

import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from random import Random
from statistics import mean

from map_choices import PRESET_NAMES, dead_end_grid, preset_grids
from map_loader import load_map, parse_map
from pathfinding import SearchResult, dijkstra_result, search_steps
from simulation import Outcome, Scenario, Simulation
from simulation_demo import print_replay


MAP_DIRECTORY = Path(__file__).resolve().parent / "maps"
SIZES = (7, 11, 15)
TRIALS_PER_SIZE = 40
DEFAULT_SEED = 471
BOOTSTRAP_SEED = 47141
BOOTSTRAP_DRAWS = 10_000


def generate_inputs(seed):
    """Save complete grids and obstacle scripts, so replay needs no randomness."""
    static_maps = []
    for name, expected_cost in (
        ("direct", 4), ("detour", 6), ("unreachable", None), ("comparison", 8),
    ):
        grid = load_map(MAP_DIRECTORY / f"{name}.txt")
        static_maps.append({"map_id": name, "grid": grid.rows, "expected_cost": expected_cost})

    dynamic_pairs = []
    generator = Random(seed)
    for size in SIZES:
        presets = preset_grids(size, size)
        for index in (0, 3):
            grid = presets[index]
            static_maps.append({"map_id": f"{size}x{size}-{PRESET_NAMES[index]}", "grid": grid.rows})

        for trial_number in range(TRIALS_PER_SIZE):
            # Cycle through all five layouts evenly and draw one repeatable
            # set of scripts for the two conditions in each pair.
            layout_index = trial_number % len(presets)
            grid = presets[layout_index]
            turn_limit = 4 * size
            walkable_tiles = [
                (row, column)
                for row, line in enumerate(grid.rows)
                for column, _ in enumerate(line)
                if grid.is_walkable((row, column)) and (row, column) not in (grid.start, grid.goal)
            ]
            scripts = []
            for initial in generator.sample(walkable_tiles, max(2, size // 2)):
                script = [initial]
                for _ in range(turn_limit):
                    current = script[-1]
                    # The scripted piece can stay or move to any adjacent
                    # walkable cell. Its script is independent of the agent.
                    script.append(generator.choice([current, *grid.walkable_neighbors(current)]))
                scripts.append(script)
            dynamic_pairs.append({
                "trial_id": f"{size}x{size}-{trial_number + 1:02d}",
                "layout": PRESET_NAMES[layout_index],
                "grid": grid.rows,
                "turn_limit": turn_limit,
                "obstacle_scripts": scripts,
            })

    maze = dead_end_grid(9, 13)
    static_maps.append({"map_id": "dead-end-maze", "grid": maze.rows, "expected_cost": 28})
    return {"seed": seed, "static_maps": static_maps, "dynamic_pairs": dynamic_pairs}


def run_static(static_maps):
    """Run the two algorithms on each identical grid and check paired costs."""
    records = []
    for item in static_maps:
        grid = parse_map("\n".join(item["grid"]))
        astar = next(event for event in search_steps(grid) if isinstance(event, SearchResult))
        dijkstra = dijkstra_result(grid)
        if astar.cost != dijkstra.cost:
            raise ValueError(f"Static costs disagree for {item['map_id']}: {astar.cost}, {dijkstra.cost}")
        if "expected_cost" in item and astar.cost != item["expected_cost"]:
            raise ValueError(f"Unexpected static cost for {item['map_id']}: {astar.cost}")
        for algorithm, result in (("A*", astar), ("Dijkstra", dijkstra)):
            records.append({
                "map_id": item["map_id"],
                "rows": len(grid.rows),
                "columns": len(grid.rows[0]),
                "algorithm": algorithm,
                "reachable": result.path is not None,
                "path_cost": result.cost,
                "tiles_expanded": result.tiles_expanded,
            })
    return records


def scenario_for_condition(item, condition):
    grid = parse_map("\n".join(item["grid"]))
    scripts = tuple(tuple(tuple(tile) for tile in script) for script in item["obstacle_scripts"])
    if condition == "stationary":
        scripts = tuple(script[:1] for script in scripts)
    return Scenario(item["trial_id"], grid, scripts, item["turn_limit"])


def run_dynamic(pairs):
    """Run each script twice, with movement enabled and with positions frozen."""
    records = []
    for item in pairs:
        for condition in ("moving", "stationary"):
            scenario = scenario_for_condition(item, condition)
            result = Simulation(scenario).run()
            records.append({
                "trial_id": item["trial_id"],
                "layout": item["layout"],
                "rows": len(scenario.grid.rows),
                "columns": len(scenario.grid.rows[0]),
                "condition": condition,
                "turn_limit": scenario.turn_limit,
                "outcome": result.outcome.value,
                "movement_cost": result.movement_cost,
                "turns": len(result.turns),
                "waits": result.waits,
                "searches": result.replans,
                "tiles_expanded": result.tiles_expanded,
            })
    return records


def write_records(path, records):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def write_manifest(path, manifest):
    """Keep each complete map or trial on one line for easier review."""
    lines = [f'{{\n  "seed": {manifest["seed"]},']
    collections = ("static_maps", "dynamic_pairs")
    for index, name in enumerate(collections):
        entries = ",\n".join(f"    {json.dumps(item, separators=(',', ':'))}" for item in manifest[name])
        trailing_comma = "," if index < len(collections) - 1 else ""
        lines.append(f'  "{name}": [\n{entries}\n  ]{trailing_comma}')
    lines.append("}\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def paired_extraction_intervals(records, *, seed=BOOTSTRAP_SEED, draws=BOOTSTRAP_DRAWS):
    """Return moving-minus-stationary effects and percentile intervals by size."""
    pairs_by_size = defaultdict(dict)
    for record in records:
        size = (int(record["rows"]), int(record["columns"]))
        pair = pairs_by_size[size].setdefault(record["trial_id"], {})
        pair[record["condition"]] = int(record["outcome"] == Outcome.EXTRACTION)

    differences = {
        size: [pair["moving"] - pair["stationary"] for _, pair in sorted(pairs.items())]
        for size, pairs in sorted(pairs_by_size.items())
    }
    combined = [value for values in differences.values() for value in values]
    generator = Random(seed)
    samples = {size: [] for size in differences}
    pooled_samples = []
    for _ in range(draws):
        total = 0
        for size, values in differences.items():
            # A value is the outcome difference for one complete trial pair.
            # Resampling within sizes preserves the original size weights.
            sampled_sum = sum(generator.choices(values, k=len(values)))
            samples[size].append(sampled_sum / len(values))
            total += sampled_sum
        pooled_samples.append(total / len(combined))

    def summarize(values, replicates):
        ordered = sorted(replicates)
        lower = ordered[int(0.025 * (len(ordered) - 1))]
        upper = ordered[int(0.975 * (len(ordered) - 1))]
        return mean(values), lower, upper

    intervals = {
        size: summarize(values, samples[size]) for size, values in differences.items()
    }
    intervals["All sizes"] = summarize(combined, pooled_samples)
    return intervals


def build_report(static_records, dynamic_records, seed):
    """Summarize static search results and changing-grid outcomes separately."""
    lines = [
        "# A* evaluation results",
        "",
        "## Reproduce the evaluation",
        "",
        "Run from the repository root. Run the first command to reproduce the seeded input set. "
        "Run the second command by itself to replay the exact checked-in inputs.",
        "",
        "```sh",
        f"python3 experiments.py generate --directory evaluation --seed {seed}",
        "python3 experiments.py run --directory evaluation",
        "```",
        "",
        "The [input manifest](inputs.json) contains each grid, turn limit, and full obstacle script. "
        "The raw outputs contain one row per [static search](static_results.csv) and "
        "one row per [simulation run](dynamic_results.csv).",
        "Generate the [static figure](static_comparison.png) and [dynamic figure](dynamic_extraction.png) "
        "from those files with `python3 evaluation_figures.py --directory evaluation` after installing "
        "the optional plotting dependency listed in `requirements-figures.txt`.",
        "",
        "## Static shortest-path comparison",
        "",
        "| Map | Size | Shortest cost | A* tiles expanded | Dijkstra tiles expanded | "
        "Dijkstra minus A* |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    pairs = zip(static_records[::2], static_records[1::2])
    differences = []
    for astar, dijkstra in pairs:
        cost = "Unreachable" if astar["path_cost"] is None else astar["path_cost"]
        difference = dijkstra["tiles_expanded"] - astar["tiles_expanded"]
        differences.append(difference)
        lines.append(
            f"| {astar['map_id']} | {astar['rows']} × {astar['columns']} | {cost} | "
            f"{astar['tiles_expanded']} | {dijkstra['tiles_expanded']} | {difference} |"
        )
    reachable = sum(record["reachable"] for record in static_records[::2])
    lines.extend((
        "",
        f"A* and Dijkstra agreed on all **{len(differences)} maps**. "
        f"They found equal shortest costs on {reachable} reachable maps and agreed that "
        f"{len(differences) - reachable} had no route. A* expanded fewer tiles on "
        f"{sum(delta > 0 for delta in differences)} maps, the same number on "
        f"{differences.count(0)}, and more on {sum(delta < 0 for delta in differences)}.",
        "",
        "This compares search effort on fixed grids. Each move costs one unit. A tile counts "
        "as expanded when its neighbors are examined. Both algorithms use the same queue "
        "rules and map. Dijkstra sets the estimated moves remaining to zero. The known-answer "
        "fixtures check the shared search code against independently specified costs.",
        "",
        "## Dynamic extraction experiment",
        "",
        "Each moving run is paired with a stationary run using the same grid, initial obstacle "
        "positions, and turn limit. Both conditions use A* and the same replanning policy. "
        "Moving pieces follow precomputed scripts independent of the agent.",
        "",
        "The input set has 40 pairs per size and balances five layouts at each size. "
        "Scripted pieces start on distinct open tiles away from the endpoints. Each turn they "
        "may hold or take one legal step. The moving condition advances the pieces before "
        "the first search. The stationary condition holds their starting positions throughout.",
        "",
        "| Size | Condition | Runs | Extractions | Extraction rate | Captures | Timeouts | "
        "Mean cost on extraction (sample size) | Mean waits | Mean searches | Mean tiles expanded |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ))

    groups = defaultdict(list)
    matched = defaultdict(dict)
    for record in dynamic_records:
        size = f"{record['rows']} × {record['columns']}"
        condition = record["condition"]
        groups[(size, condition)].append(record)
        groups[("All sizes", condition)].append(record)
        matched[record["trial_id"]][condition] = record["outcome"]

    ordered = sorted(
        groups, key=lambda key: (int(key[0].split()[0]) if key[0] != "All sizes" else float("inf"), key)
    )
    for size, condition in ordered:
        group = groups[(size, condition)]
        outcomes = Counter(record["outcome"] for record in group)
        successful_costs = [
            record["movement_cost"] for record in group if record["outcome"] == Outcome.EXTRACTION
        ]
        completed_cost = (
            f"{mean(successful_costs):.2f} ({len(successful_costs)})"
            if successful_costs else "Unavailable (0)"
        )
        lines.append(
            f"| {size} | {condition} | {len(group)} | {len(successful_costs)} | "
            f"{len(successful_costs) / len(group):.1%} | {outcomes[Outcome.CAPTURE]} | "
            f"{outcomes[Outcome.TIMEOUT]} | {completed_cost} | "
            f"{mean(record['waits'] for record in group):.2f} | "
            f"{mean(record['searches'] for record in group):.2f} | "
            f"{mean(record['tiles_expanded'] for record in group):.2f} |"
        )

    paired_outcomes = Counter(
        (pair["moving"] == Outcome.EXTRACTION, pair["stationary"] == Outcome.EXTRACTION)
        for pair in matched.values()
    )
    moving = groups[("All sizes", "moving")]
    stationary = groups[("All sizes", "stationary")]
    moving_rate = mean(record["outcome"] == Outcome.EXTRACTION for record in moving)
    stationary_rate = mean(record["outcome"] == Outcome.EXTRACTION for record in stationary)
    _, lower, upper = paired_extraction_intervals(dynamic_records)["All sizes"]
    lines.extend((
        "",
        f"Across **{len(matched)} matched pairs**, both runs extracted in "
        f"{paired_outcomes[(True, True)]} pairs, only the moving run extracted in "
        f"{paired_outcomes[(True, False)]}, only the stationary run extracted in "
        f"{paired_outcomes[(False, True)]}, and neither extracted in "
        f"{paired_outcomes[(False, False)]}.",
        "",
        f"The moving condition had {moving_rate:.1%} extraction versus {stationary_rate:.1%} "
        f"for stationary, a difference of {(moving_rate - stationary_rate) * 100:+.1f} percentage "
        "points (moving minus stationary). The paired counts show that movement sometimes "
        "opened a route as well as sometimes preventing extraction.",
        "",
        f"The pooled 95% paired bootstrap interval is **[{lower * 100:+.1f}, "
        f"{upper * 100:+.1f}] percentage points**. The {BOOTSTRAP_DRAWS:,} resamples "
        f"(seed {BOOTSTRAP_SEED}) keep moving and stationary results together and sample "
        "within each grid size. The interval describes variability under this synthetic "
        "sampling design and does not extrapolate to other environments.",
        "",
        "Extraction rate uses all runs in each group. Movement cost counts only actual moves. "
        "The completed-cost mean includes successful runs only, and its sample size is shown "
        "because the two conditions can succeed on different maps. Mean waits, searches, and "
        "tiles expanded include failed runs. Searches include the initial plan.",
        "",
        "These trials measure mission outcomes under the selected synthetic scripts. A* finds a "
        "shortest route for the current snapshot, and later changes can invalidate that route or "
        "end the run. The results describe these layouts and scripts.",
        "",
    ))
    example_outcomes = (
        (Outcome.EXTRACTION, "a successful run"),
        (Outcome.CAPTURE, "a capture"),
        (Outcome.TIMEOUT, "a timeout"),
    )
    for outcome, label in example_outcomes:
        record = next((record for record in moving if record["outcome"] == outcome), None)
        if record is not None:
            lines.append(
                f"- Replay {label} with `python3 experiments.py replay --trial {record['trial_id']}`."
            )
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "run", "replay"))
    parser.add_argument("--directory", type=Path, default=Path("evaluation"))
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="seed for generate")
    parser.add_argument("--trial", help="trial identifier for replay")
    parser.add_argument("--condition", choices=("moving", "stationary"), default="moving")
    options = parser.parse_args()
    directory = options.directory
    manifest_file = directory / "inputs.json"
    if options.command == "generate":
        directory.mkdir(parents=True, exist_ok=True)
        manifest = generate_inputs(options.seed)
        write_manifest(manifest_file, manifest)
        print(f"Saved inputs to {manifest_file}")
        return

    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    if options.command == "replay":
        item = next((item for item in manifest["dynamic_pairs"] if item["trial_id"] == options.trial), None)
        if item is None:
            parser.error("Replay requires a trial identifier from the input manifest.")
        print_replay(scenario_for_condition(item, options.condition))
        return

    static_records = run_static(manifest["static_maps"])
    dynamic_records = run_dynamic(manifest["dynamic_pairs"])
    write_records(directory / "static_results.csv", static_records)
    write_records(directory / "dynamic_results.csv", dynamic_records)
    (directory / "README.md").write_text(
        build_report(static_records, dynamic_records, manifest["seed"]), encoding="utf-8"
    )
    print(f"Compared {len(static_records) // 2} static maps and ran {len(dynamic_records) // 2} matched pairs.")


if __name__ == "__main__":
    main()
