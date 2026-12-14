#!/usr/bin/env python3
"""Analyze manual CPU and memory observations."""

import argparse
import json
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def analyze(source, output):
    data = json.loads(source.read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)

    metrics = {
        "system_cpu_pct": "System CPU",
        "worker_cpu_pct": "Physics workers CPU",
        "memory_gb": "Memory used",
        "compressed_gb": "Compressed memory",
        "swap_gb": "Swap used",
    }

    summary = {}

    for key in metrics:
        js = statistics.mean(data["js"][key])
        native = statistics.mean(data["native"][key])

        summary[key] = {
            "js_mean": js,
            "native_mean": native,
            "reduction_pct": (1 - native / js) * 100,
        }

    groups = [
        (
            "cpu.svg",
            ["system_cpu_pct", "worker_cpu_pct"],
            "CPU usage (%)",
            "CPU resource comparison",
        ),
        (
            "memory.svg",
            ["memory_gb", "compressed_gb", "swap_gb"],
            "Memory (GB)",
            "System memory comparison",
        ),
    ]

    for filename, keys, ylabel, title in groups:
        fig, ax = plt.subplots(
            figsize=(9, 4.5),
            layout="constrained"
        )

        for engine, offset, label in [
            ("js", -0.18, "JavaScript"),
            ("native", 0.18, "C++ Native"),
        ]:
            means = [
                statistics.mean(data[engine][key])
                for key in keys
            ]

            deviations = [
                statistics.stdev(data[engine][key])
                for key in keys
            ]

            bars = ax.bar(
                [i + offset for i in range(len(keys))],
                means,
                width=0.36,
                yerr=deviations,
                capsize=4,
                label=label,
            )

            ax.bar_label(bars, fmt="%.2f", padding=4)

        ax.set_xticks(
            range(len(keys)),
            [metrics[key] for key in keys],
        )

        ax.set(
            title=title,
            ylabel=ylabel,
        )

        ax.set_ylim(bottom=0)
        ax.margins(y=0.2)
        ax.grid(axis="y", alpha=0.2)
        ax.legend()

        fig.supxlabel(
            "Three manual snapshots per engine; "
            "error bars: sample SD",
            fontsize=9,
        )

        fig.savefig(output / filename)
        plt.close(fig)

    result = {
        "source": source.name,
        "seed": data["seed"],
        "samples_per_engine": 3,
        "metrics": summary,
        "worker_memory_mb_range": {
            engine: data[engine]["worker_memory_mb_range"]
            for engine in ["js", "native"]
        },
        "limitations": data["limitations"],
    }

    (output / "resource-summary.json").write_text(
        json.dumps(result, indent=2) + "\n",
        encoding="utf-8",
    )

    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    print(json.dumps(
        analyze(args.data, args.output),
        indent=2,
    ))
