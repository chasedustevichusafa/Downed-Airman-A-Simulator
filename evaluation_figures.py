"""Plot saved static comparisons and paired dynamic outcomes for the defense."""

import argparse
from collections import defaultdict
import csv
from pathlib import Path

from experiments import paired_extraction_intervals


BLUE = "#216788"
ORANGE = "#a75517"
INK = "#172b3a"
GRID = "#dbe4ea"


def read_records(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def decorate(axis, grid_axis):
    axis.set_axisbelow(True)
    axis.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    for spine in axis.spines.values():
        spine.set_visible(False)
    axis.tick_params(length=0, labelcolor=INK)
    axis.xaxis.label.set_color(INK)


def plot_static(pyplot, records, destination):
    by_map = defaultdict(dict)
    for record in records:
        by_map[record["map_id"]][record["algorithm"]] = record
    positions = list(range(len(by_map)))
    labels = []
    for name, pair in by_map.items():
        cost = pair["A*"]["path_cost"]
        labels.append(f"{name}  ·  cost {cost}" if cost else f"{name}  ·  no route")

    figure, axis = pyplot.subplots(figsize=(9.2, 6.1), layout="constrained")
    largest_count = max(int(record["tiles_expanded"]) for record in records)
    for algorithm, offset, color in (("A*", -0.19, BLUE), ("Dijkstra", 0.19, ORANGE)):
        counts = [int(pair[algorithm]["tiles_expanded"]) for pair in by_map.values()]
        bars = axis.barh([index + offset for index in positions], counts,
                         height=0.32, color=color, label=algorithm)
        axis.bar_label(bars, padding=3, fontsize=8, color=INK)
    axis.set_yticks(positions, labels)
    axis.invert_yaxis()
    axis.set_xlim(0, largest_count * 1.16)
    axis.set_xlabel("Tiles expanded")
    axis.set_title(f"Search effort on {len(by_map)} identical fixed maps", loc="left", color=INK, pad=14)
    axis.legend(frameon=False, loc="upper right")
    decorate(axis, "x")
    figure.savefig(destination, dpi=150)
    pyplot.close(figure)


def plot_dynamic(pyplot, records, destination):
    groups = defaultdict(list)
    for record in records:
        size = int(record["rows"]), int(record["columns"])
        groups[(size, record["condition"])].append(record)
        groups[("All sizes", record["condition"])].append(record)
    intervals = paired_extraction_intervals(records)
    sizes = list(intervals)
    positions = list(range(len(sizes)))
    labels = [f"{size[0]} × {size[1]}" if isinstance(size, tuple) else size for size in sizes]

    figure, (rates, effects) = pyplot.subplots(1, 2, figsize=(11.8, 4.9), layout="constrained")
    figure.suptitle("Extraction under matched moving and stationary obstacles", color=INK)
    for condition, offset, color in (("moving", -0.18, BLUE), ("stationary", 0.18, ORANGE)):
        runs = [groups[(size, condition)] for size in sizes]
        extractions = [sum(row["outcome"] == "extraction" for row in group) for group in runs]
        bars = rates.bar(
            [index + offset for index in positions],
            [count / len(group) * 100 for count, group in zip(extractions, runs)],
            width=0.32, color=color, label=condition.title(),
        )
        rates.bar_label(
            bars, labels=[f"{count}/{len(group)}" for count, group in zip(extractions, runs)],
            padding=3, fontsize=8, color=INK,
        )
    rates.set_xticks(positions, labels)
    rates.set_ylim(0, 104)
    rates.set_ylabel("Extraction rate (%)", color=INK)
    rates.legend(frameon=False, loc="upper left")
    decorate(rates, "y")

    effects.axvline(0, color=INK, linewidth=1, linestyle="--")
    for position, (effect, lower, upper) in enumerate(intervals.values()):
        effects.hlines(position, lower * 100, upper * 100, color=BLUE, linewidth=2)
        effects.plot(effect * 100, position, "o", color=BLUE)
    effects.set_yticks(positions, labels)
    effects.invert_yaxis()
    effects.set_title("Paired effect with 95% bootstrap intervals", loc="left", color=INK, fontsize=10)
    effects.set_xlabel("Moving minus stationary (percentage points)")
    decorate(effects, "x")
    figure.savefig(destination, dpi=150)
    pyplot.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path("evaluation"))
    directory = parser.parse_args().directory
    try:
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib import pyplot
    except ImportError:
        parser.exit(1, "Install the optional figure dependency from requirements-figures.txt.\n")

    plot_static(pyplot, read_records(directory / "static_results.csv"),
                directory / "static_comparison.png")
    plot_dynamic(pyplot, read_records(directory / "dynamic_results.csv"),
                 directory / "dynamic_extraction.png")


if __name__ == "__main__":
    main()
