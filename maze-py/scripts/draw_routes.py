"""Рисует маршруты BFS, DFS и Дейкстры на одной карте (PNG для отчёта).

python scripts/draw_routes.py --traps 0.15 --out routes.png
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.compare import SOLVERS, build  # noqa: E402


def draw(ax, tree, target, solution, title):
    grid = tree.grid
    w, h = grid.width, grid.height
    for cell in grid:
        if cell.cost > 1:
            ax.add_patch(plt.Rectangle((cell.x, cell.y), 1, 1, color="#bbbbbb", lw=0))
    seen = {c for c in solution.explored}
    for cell in grid:
        if cell in seen and cell.cost <= 1:
            ax.add_patch(plt.Rectangle((cell.x, cell.y), 1, 1, color="#eef3fb", lw=0))
    # стены: рисуем там, где нет прохода к соседу
    for cell in grid:
        x, y = cell.x, cell.y
        east = grid.cell(x + 1, y) if x + 1 < w else None
        south = grid.cell(x, y + 1) if y + 1 < h else None
        if east is None or east not in cell.links:
            ax.plot([x + 1, x + 1], [y, y + 1], color="black", lw=1.4)
        if south is None or south not in cell.links:
            ax.plot([x, x + 1], [y + 1, y + 1], color="black", lw=1.4)
    ax.plot([0, w], [0, 0], color="black", lw=1.4)
    ax.plot([0, 0], [0, h], color="black", lw=1.4)
    xs = [c.x + 0.5 for c in solution.path]
    ys = [c.y + 0.5 for c in solution.path]
    ax.plot(xs, ys, color="#d62728", lw=2.4)
    ax.scatter([xs[0]], [ys[0]], color="#2ca02c", s=50, zorder=5)
    ax.scatter([xs[-1]], [ys[-1]], color="#1f3a93", s=50, zorder=5)
    ax.set_xlim(-0.2, w + 0.2)
    ax.set_ylim(h + 0.2, -0.2)  # y вниз, как в ASCII-выводе
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=11)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--generator", default="spanning-tree")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--width", type=int, default=20)
    p.add_argument("--height", type=int, default=10)
    p.add_argument("--braid", type=float, default=0.25)
    p.add_argument("--traps", type=float, default=0.15)
    p.add_argument("--out", default="routes.png")
    a = p.parse_args()

    fig, axes = plt.subplots(3, 1, figsize=(8, 13))
    for ax, (name, cls) in zip(axes, SOLVERS.items()):
        tree, target = build(a.generator, a.seed, a.width, a.height, a.braid, a.traps)
        sol = cls().solve(tree, target)
        draw(ax, tree, target, sol,
             f"{name}: {sol.steps} шагов, стоимость {sol.cost:g}, "
             f"посещено {sol.stats.nodes_expanded}")
    fig.suptitle(
        f"{a.generator}, {a.width}x{a.height}, braid {a.braid}, traps {a.traps}, seed {a.seed}\n"
        "серые клетки - ловушки, голубые - посещённые, красная линия - путь",
        fontsize=10,
    )
    fig.tight_layout()
    fig.savefig(a.out, dpi=130)
    print(a.out)


if __name__ == "__main__":
    main()
