"""Сравнение BFS, DFS и Дейкстры для отчёта.

Запуск из корня репозитория:  python scripts/compare.py
Печатает таблицы в формате Markdown.
"""

from __future__ import annotations

import random
import statistics
import sys
import tracemalloc
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.setrecursionlimit(10000)

from src.maze_py import (  # noqa: E402
    BinaryTreeGenerator,
    BreadthFirstSolver,
    DepthFirstSolver,
    DijkstraSolver,
    MazeGrid,
    RandomGrowthGenerator,
    SidewinderGenerator,
    SpanningTreeGenerator,
)

GENERATORS = {
    "spanning-tree": SpanningTreeGenerator,
    "binary-tree": BinaryTreeGenerator,
    "random-growth": RandomGrowthGenerator,
    "sidewinder": SidewinderGenerator,
}
SOLVERS = {
    "BFS": BreadthFirstSolver,
    "DFS": DepthFirstSolver,
    "Дейкстра": DijkstraSolver,
}


def build(gen, seed, w=20, h=10, braid=0.25, traps=0.0, trap_cost=5.0):
    """Строит карту так же, как main.py (те же сиды для braid и ловушек)."""
    grid = MazeGrid(w, h)
    tree = GENERATORS[gen](seed=seed).generate(grid, (0, 0))
    if braid > 0:
        grid.braid(random.Random(seed + 2), braid)
    target = (w - 1, h - 1)
    if traps > 0:
        grid.place_traps(
            random.Random(seed + 3), traps, trap_cost,
            exclude={grid.cell(0, 0), grid.cell(*target)},
        )
    return tree, target


def table_one_seed(traps):
    print(f"\n### Все генераторы, 20x10, braid 0.25, traps {traps}, seed 42\n")
    print("| Генератор | Алгоритм | Шаги | Стоимость | Посещено клеток | Время, мс |")
    print("|---|---|---:|---:|---:|---:|")
    for gen in GENERATORS:
        tree, target = build(gen, 42, traps=traps)
        for name, cls in SOLVERS.items():
            # время берём как медиану 50 запусков, один замер слишком шумный
            times, sol = [], None
            for _ in range(50):
                sol = cls().solve(tree, target)
                times.append(sol.stats.runtime_ms)
            print(
                f"| {gen} | {name} | {sol.steps} | {sol.cost:.2f} | "
                f"{sol.stats.nodes_expanded} | {statistics.median(times):.3f} |"
            )


def table_many_seeds(traps, n=200):
    print(f"\n### Средние по {n} картам (seed 0..{n-1}), 20x10, braid 0.25, traps {traps}\n")
    print("| Генератор | Алгоритм | Шаги (ср.) | Стоимость (ср.) | Посещено (ср.) |")
    print("|---|---|---:|---:|---:|")
    diff = {}
    for gen in GENERATORS:
        acc = {name: [[], [], []] for name in SOLVERS}
        differ = 0
        for seed in range(n):
            tree, target = build(gen, seed, traps=traps)
            paths = {}
            for name, cls in SOLVERS.items():
                sol = cls().solve(tree, target)
                acc[name][0].append(sol.steps)
                acc[name][1].append(sol.cost)
                acc[name][2].append(sol.stats.nodes_expanded)
                paths[name] = [c.coords for c in sol.path]
            differ += paths["BFS"] != paths["Дейкстра"]
        diff[gen] = differ
        for name, (st, co, vi) in acc.items():
            print(
                f"| {gen} | {name} | {statistics.mean(st):.1f} | "
                f"{statistics.mean(co):.1f} | {statistics.mean(vi):.1f} |"
            )
    print("\nДоля карт, где маршрут BFS не совпал с маршрутом Дейкстры:\n")
    for gen, d in diff.items():
        print(f"- {gen}: {d} из {n} ({100 * d / n:.0f}%)")


def table_scaling():
    print("\n### Рост времени и памяти с размером (spanning-tree, braid 0.25, traps 0.15, цель в противоположном углу)\n")
    print("| Размер | Клеток | Алгоритм | Посещено | Время, мс | Пик памяти, КБ |")
    print("|---|---:|---|---:|---:|---:|")
    for size in (20, 50, 100, 200):
        tree, target = build("spanning-tree", 1, w=size, h=size, traps=0.15)
        for name, cls in SOLVERS.items():
            solver = cls()
            times = []
            for _ in range(5):
                sol = solver.solve(tree, target)
                times.append(sol.stats.runtime_ms)
            tracemalloc.start()
            solver.solve(tree, target)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            print(
                f"| {size}x{size} | {size * size} | {name} | {sol.stats.nodes_expanded} | "
                f"{statistics.median(times):.2f} | {peak / 1024:.0f} |"
            )


if __name__ == "__main__":
    table_one_seed(0.0)
    table_one_seed(0.15)
    table_many_seeds(0.0)
    table_many_seeds(0.15)
    table_scaling()
