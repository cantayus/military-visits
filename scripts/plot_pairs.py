"""Draw the annual routes and origin-by-destination matrix from the public counts."""

import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Rectangle

INK = "#172D40"
SLATE = "#536C7F"
ROUTE_COLOURS = [
    ["#D5E8F1", "#9AC6DC", "#4682A5", "#174C73"],
    ["#FAE1C8", "#F0B181", "#BE6327", "#89370D"],
]
MATRIX_COLOURS = [
    "#F0F3F6",
    "#D2E5EA",
    "#A3CCC9",
    "#60ACA8",
    "#2E8288",
    "#165B70",
    "#123D5D",
]


def text(ax, x, y, value, size, colour=INK, bold=False, align="center", **kwargs):
    ax.text(
        x,
        y,
        value,
        fontsize=size * 1.08,
        ha=align,
        va="center",
        color=colour,
        weight="bold" if bold else "normal",
        **kwargs,
    )


def box(ax, x, y, width, height, colour):
    ax.add_patch(Rectangle((x, y), width, height, facecolor=colour, lw=0))


def line(ax, left, right, y, colour="#C7D4DC", width=0.45):
    ax.plot([left, right], [y, y], color=colour, lw=width)


def save(fig, out, stem):
    fig.savefig(
        out / (stem + ".png"), dpi=400, facecolor="white", metadata={"Title": stem}
    )
    plt.close(fig)


def route_figure(routes, names, years, out):
    fig = plt.figure(figsize=(7.2, 6.60))
    ax = fig.add_axes([0.002, 0.005, 0.996, 0.992])
    ax.set(xlim=(-11.1, 17.55), ylim=(28.92, -2.95))
    ax.axis("off")
    text(ax, -10.92, -2.34, "Origin", 8, INK, True, "left")
    text(ax, -5.95, -2.34, "Destination", 8, INK, True, "left")
    text(ax, 6, -2.34, "Bilateral visits by year", 8, INK, True)
    text(ax, 13.57, -1.74, "Total", 7.5, INK, True)
    text(ax, 16.06, -1.74, "Two-way\nyears", 7.1, INK, True)
    for col, year in enumerate(years):
        text(
            ax, col, -1.13, str(year) if col == 0 else str(year)[-2:], 6.9, SLATE, True
        )
    line(ax, -10.95, 17.49, -0.53, INK, 0.8)

    for j in range(len(routes) // 2):
        centre = 2.42 * j + 0.48
        if j % 2:
            box(ax, -10.95, centre - 1.20, 28.45, 2.4, "#F5F8FA")
        for direction in (0, 1):
            row = routes.iloc[2 * j + direction]
            y = centre + (0.5 if direction else -0.5)
            text(ax, -10.92, y, names[row.origin], 7.2, INK, False, "left")
            text(ax, -6.52, y, "→", 8.2, SLATE, True)
            text(ax, -5.95, y, names[row.destination], 7.2, INK, False, "left")
            for col, year in enumerate(years):
                count = row[year]
                shade = int(np.searchsorted([1, 3, 6], count))
                colour = ROUTE_COLOURS[direction][shade] if count else "#EBEFF2"
                box(ax, col - 0.463, y - 0.457, 0.926, 0.914, colour)
                if count:
                    text(
                        ax,
                        col,
                        y,
                        str(count),
                        7,
                        INK if shade < 2 else "white",
                        shade > 1,
                    )
            text(
                ax,
                13.54,
                y,
                str(row.visits),
                8,
                ["#195780", "#9F4516"][direction],
                True,
            )
        text(ax, 16.06, centre, str(row.two_way_years), 8.4, INK, True)
        line(ax, -10.95, 17.49, centre + 1.20)
    save(fig, out, "figure_14_routes")


def matrix_figure(matrix, names, out):
    # Both axes already follow the alphabetical order of the full English names.
    n = len(matrix)
    fig = plt.figure(figsize=(7.2, 6.98))
    ax = fig.add_axes([0.001, 0.001, 0.998, 0.998])
    ax.set(xlim=(-9.89, n + 2.45), ylim=(n + 3.85, -5.57))
    ax.axis("off")
    for i, code in enumerate(matrix.index):
        text(ax, -9.69, i, names[code], 6.9, INK, False, "left")
        text(ax, -1.84, i, code, 5.95, SLATE, True)
        text(ax, i, -1.84, code, 6.1, INK, True, rotation=90)
        text(ax, i, n + 0.88, str(matrix[code].sum()), 6.05, INK, True, rotation=90)
        text(ax, n + 1.03, i, str(matrix.iloc[i].sum()), 6.4, INK, True)
        for j, count in enumerate(matrix.iloc[i]):
            if i == j:
                box(ax, j - 0.478, i - 0.478, 0.956, 0.956, "#D0D5DB")
                ax.plot(
                    [j - 0.36, j + 0.36], [i + 0.36, i - 0.36], color="#7D8892", lw=0.6
                )
                continue
            shade = int(np.searchsorted([1, 2, 5, 10, 20, 40], count, side="right"))
            box(ax, j - 0.477, i - 0.477, 0.954, 0.954, MATRIX_COLOURS[shade])
            if count:
                text(ax, j, i, count, 6.2, INK if shade < 4 else "white", shade > 3)

    line(ax, -9.73, n + 2.26, -0.57, SLATE, 0.6)
    line(ax, -9.73, n + 2.26, n - 0.43, SLATE, 0.6)
    text(ax, -9.69, -1.92, "Visitor", 7.5, INK, True, "left")
    text(ax, (n - 1) / 2, -4.13, "Destination", 8.5, INK, True)
    text(ax, n + 1.03, -1.92, "Sent", 6.8, INK, True)
    text(ax, -9.69, n + 0.83, "Received", 7.2, INK, True, "left")
    text(ax, n + 1.03, n + 0.82, f"{matrix.to_numpy().sum():,}", 6.4, INK, True)
    for j, label in enumerate(["0", "1", "2–4", "5–9", "10–19", "20–39", "40 or more"]):
        box(ax, j * 4.92 - 4.45, n + 2.58, 1.5, 0.89, MATRIX_COLOURS[j])
        text(ax, j * 4.92 - 2.64, n + 3.06, label, 6.8, INK, False, "left")
    text(ax, -9.69, n + 3.06, "Visits", 7.2, INK, True, "left")
    save(fig, out, "figure_15_matrix")


def draw(routes, matrix, names, years, out):
    family = "Times New Roman"
    try:
        font_manager.findfont(
            font_manager.FontProperties(family=family), fallback_to_default=False
        )
    except ValueError:
        warnings.warn(
            "Times New Roman unavailable. Using DejaVu Serif for the figures.",
            stacklevel=2,
        )
        family = "DejaVu Serif"
    with plt.rc_context({"font.family": family, "font.size": 7.2, "text.color": INK}):
        route_figure(routes, names, years, out)
        matrix_figure(matrix, names, out)
