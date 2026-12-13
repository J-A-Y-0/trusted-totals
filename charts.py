"""Render the BTS figures from checked-in study aggregates (Matplotlib, no API calls)."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyArrowPatch, Rectangle
from matplotlib.path import Path as PlotPath

from facts import (
    HERE, RESULTS, HAIKU, LUNA, MODEL_NAMES, RELATIVE_TIERS,
    agreed_wrong_gate, agreement_outcomes, load, mutation_counts, opening,
)

WIDTH = 700
DPI = 144
OUTPUT = HERE / "figures"
INK = "#182438"
BLUE = "#304f68"
WRONG = "#b44620"
SLATE = "#55677a"
LINE = "#c8d1db"
PALE = "#f0f3f6"
WHITE = "#ffffff"

plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "savefig.facecolor": WHITE})


def canvas(height):
    fig = plt.figure(figsize=(WIDTH / 72, height / 72), dpi=DPI, facecolor=WHITE)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, WIDTH), ylim=(height, 0), xticks=[], yticks=[])
    ax.set_axis_off()
    return fig, ax


def label(ax, x, y, value, *, size=17, color=INK, weight="normal", align="left"):
    ax.text(x, y, value, fontsize=size, color=color, weight=weight, ha=align, va="center",
            linespacing=1.25)


def block(ax, x, y, width, height, fill, edge="none"):
    ax.add_patch(Rectangle((x, y), width, height, facecolor=fill, edgecolor=edge, linewidth=1))


def save(fig, name):
    fig.savefig(OUTPUT / f"03-fig{name}.png", dpi=DPI, metadata={"Software": "Matplotlib"})
    plt.close(fig)


def august(summary, controls):
    fig, ax = canvas(282)
    scheduled, _, _, on_time, operated, official, models = opening(summary, controls)
    ax.plot([28, 672], [76, 76], color=LINE, lw=1)
    ax.plot([350, 350], [96, 254], color=LINE, lw=1)
    label(ax, 350, 39, f"{on_time:,} on-time arrivals", size=22, weight="bold", align="center")
    for x, who, value, denominator, description, color in (
        (188, f"{MODEL_NAMES[HAIKU]} · {MODEL_NAMES[LUNA]}", models[HAIKU], operated, "completed flights", WRONG),
        (512, "DOT Table 7A", official, scheduled, "scheduled flights", BLUE),
    ):
        label(ax, x, 111, who, size=17, color=SLATE, align="center")
        label(ax, x, 148, f"÷ {denominator:,}", size=25, weight="bold", align="center")
        label(ax, x, 178, description, size=17, color=SLATE, align="center")
        label(ax, x, 226, f"{value:.2f}%", size=44, color=color, weight="bold", align="center")
    save(fig, "1-august")


def agreement(summary):
    fig, ax = canvas(248)
    outcomes = agreement_outcomes(summary)
    left, available = 241, 374
    scale = available / max(outcomes.values())
    for y, ((name, count), color) in enumerate(zip(outcomes.items(), (BLUE, WRONG, "#8d9aa8", LINE), strict=True)):
        center = 43 + 54 * y
        label(ax, 25, center, name, size=19)
        width = count * scale
        block(ax, left, center - 13, width, 26, color)
        label(ax, left + width + 13, center, count, size=21, weight="bold")
    ax.plot([left, left], [21, 226], color=LINE, linewidth=0.8, zorder=0)
    save(fig, "2-agreement")


def held(summary):
    fig, ax = canvas(252)
    by_rule = agreed_wrong_gate(summary)["by_rule"]
    rows = (
        ("On-time denominator", by_rule["R2"]),
        ("Delay-cause split", by_rule["R4"]),
        ("Ambiguous (two rules)", by_rule["unknown/multiple"]),
    )
    left, scale = 235, 15
    block(ax, left, 22, 12, 12, BLUE)
    label(ax, left + 20, 28, "Held by exact check", size=15)
    block(ax, left + 199, 22, 12, 12, WRONG)
    label(ax, left + 219, 28, "Released unchecked", size=15)
    for index, (name, outcomes) in enumerate(rows):
        center = 84 + 61 * index
        label(ax, 25, center, name, size=18)
        start = left
        for action, color in (("hold", BLUE), ("unchecked", WRONG)):
            count = outcomes.get(action, 0)
            if not count:
                continue
            width = count * scale
            block(ax, start, center - 16, width, 32, color)
            inside = width >= 28
            label(ax, start + width / 2 if inside else start + width + 9, center, count,
                  size=18, weight="bold", color=WHITE if inside else INK,
                  align="center" if inside else "left")
            start += width
    ax.plot([left, left], [60, 230], color=LINE, linewidth=0.8, zorder=0)
    save(fig, "3-held")


def tolerance(mutation):
    fig, ax = canvas(508)
    query_labels = {
        "M1": "Operated-flight denominator",
        "M2": "Late only above 15 min",
        "M3": "Missing arrival flag → on time",
        "M4": "Diverted <15 min → on time",
        "M5": "Whole flight per delay cause",
        "M6": "Delay share of late flights",
        "M7": "Unweighted carrier rates",
        "M8": "Origin instead of destination",
        "M9": "Exclude cancelled arrivals",
    }
    highlighted = {"M1", "M4", "M8"}
    # The grid starts well clear of the longest bold label.
    left, step, top = 314, 74, 95
    label(ax, 25, 75, "Change to reference query", size=16, weight="bold")
    label(ax, left + step * 2.5, 21, "Share flagged", size=16, weight="bold", align="center")
    label(ax, left + step * 3, 47, "Relative tolerance", size=14, color=SLATE, align="center")
    ax.plot([left + step, left + step * 5 - 3], [60, 60], color=LINE, linewidth=1)
    headers = ["Exact", *(f"{float(tier) * 100:g}%" for tier in RELATIVE_TIERS)]
    for col, header in enumerate(headers):
        label(ax, left + step * (col + 0.5), 75, header, size=16, align="center")
    low, high = to_rgb(PALE), to_rgb(BLUE)
    for row, mutant in enumerate(mutation["mutants"]):
        query = mutant["mutant"].split()[0]
        y = top + 44 * row
        focus = query in highlighted
        if focus:
            block(ax, 17, y + 6, 3, 27, WRONG)
        label(ax, 29, y + 19, query_labels[query], size=16, weight="bold" if focus else "normal")
        for col, flagged in enumerate(mutation_counts(mutant)):
            share = flagged / mutant["affected"]
            tint = tuple(a + share * (b - a) for a, b in zip(low, high, strict=True))
            x = left + col * step
            block(ax, x, y, step - 3, 38, tint)
            # Keep near-total detection distinct from catching every changed cell.
            percent = f"{share:.1%}" if 0 < share < 1 and round(100 * share) in (0, 100) else f"{share:.0%}"
            label(ax, x + (step - 3) / 2, y + 19, percent, size=16,
                  align="center", color=WHITE if share >= 0.68 else INK,
                  weight="bold" if focus else "normal")
    save(fig, "4-tolerance")


def architecture():
    fig, ax = canvas(442)

    def box(x, y, width, height, text, *, accent=False):
        fill = "#fcf0eb" if accent else PALE
        block(ax, x, y, width, height, fill, WRONG if accent else LINE)
        label(ax, x + width / 2, y + height / 2, text, size=17, weight="bold",
              color=WRONG if accent else INK, align="center")

    def arrow(*points, dashed=False):
        ax.add_patch(FancyArrowPatch(path=PlotPath(points), arrowstyle="-|>", mutation_scale=13,
                                     color=SLATE, linewidth=1.4,
                                     linestyle="--" if dashed else "-"))

    # Top row moves the published values into the serving path.
    box(25, 33, 175, 63, "Published totals")
    box(235, 33, 140, 63, "Registry")
    box(410, 33, 265, 63, "Lookup and check\nat answer time")
    arrow((200, 64), (235, 64))
    arrow((375, 64), (410, 64))

    box(25, 147, 242, 90, "Nightly reconciliation\nand altered-query tests")
    arrow((251, 96), (251, 147), dashed=True)

    # A resolved control serves the published value and supplies the shadow comparison.
    box(284, 147, 170, 90, "Published value\nreturned, with\nmatched slice")
    control_branch = (369, 125)
    arrow((435, 96), (435, 125), control_branch, (369, 147))
    label(ax, 419, 110, "Control resolves", size=13, color=SLATE, align="right")

    box(471, 147, 204, 90, "Generated SQL,\nreleased on\nagreement,\nmarked unchecked")
    arrow((573, 96), (573, 147))
    label(ax, 584, 121, "No control", size=13, color=SLATE)

    box(25, 257, 180, 48, "Mismatches", accent=True)
    arrow((115, 237), (115, 257))
    arrow(control_branch, (275, 125), (275, 281), (205, 281), dashed=True)
    label(ax, 285, 258, "shadow SQL compared", size=13, color=SLATE)

    arrow((115, 305), (115, 326))
    box(25, 326, 180, 91, "Proposed rule")
    box(255, 326, 180, 91, "Data owner")
    box(485, 326, 190, 91, "View, metric\ndefinition,\nor prompt")
    arrow((205, 371.5), (255, 371.5))
    arrow((435, 371.5), (485, 371.5))
    save(fig, "5-architecture")


def main():
    global OUTPUT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "figures")
    OUTPUT = parser.parse_args().out
    OUTPUT.mkdir(parents=True, exist_ok=True)
    summary = load(RESULTS / "summary.json")
    controls = load(HERE / "controls.json")["controls"]
    august(summary, controls)
    agreement(summary)
    held(summary)
    tolerance(load(RESULTS / "mutation.json"))
    architecture()


if __name__ == "__main__":
    main()
