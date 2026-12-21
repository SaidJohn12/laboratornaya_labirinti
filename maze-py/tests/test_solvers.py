"""Проверки DFS и Дейкстры на случайных лабиринтах.

Дейкстру сверяю с Беллманом-Фордом (медленный, но простой и независимый
способ посчитать минимальную стоимость), BFS - с числом шагов.
"""

from __future__ import annotations

import random

import pytest

from src.maze_py import (
    BinaryTreeGenerator,
    BreadthFirstSolver,
    DepthFirstSolver,
    DijkstraSolver,
    MazeGrid,
    RandomGrowthGenerator,
    SidewinderGenerator,
    SpanningTreeGenerator,
)

GENERATORS = [
    SpanningTreeGenerator,
    BinaryTreeGenerator,
    RandomGrowthGenerator,
    SidewinderGenerator,
]


def build(gen_cls, seed, w=9, h=7, braid=0.5, traps=0.2):
    grid = MazeGrid(w, h)
    tree = gen_cls(seed=seed).generate(grid, (0, 0))
    if braid:
        grid.braid(random.Random(seed + 2), braid)
    target = (w - 1, h - 1)
    if traps:
        grid.place_traps(
            random.Random(seed + 3), traps, 5.0,
            exclude={grid.cell(0, 0), grid.cell(*target)},
        )
    return grid, tree, target


def bellman_ford(grid, source):
    dist = {cell: float("inf") for cell in grid}
    dist[source] = 0.0
    for _ in range(grid.width * grid.height):
        changed = False
        for a in grid:
            if dist[a] == float("inf"):
                continue
            for b in a.links:
                c = dist[a] + grid.move_cost(a, b)
                if c < dist[b] - 1e-12:
                    dist[b] = c
                    changed = True
        if not changed:
            break
    return dist


def is_valid_path(path, start, target):
    if not path or path[0] is not start or path[-1] is not target:
        return False
    if len(set(path)) != len(path):  # без повторов клеток
        return False
    return all(b in a.links for a, b in zip(path, path[1:]))


CASES = [(g, s) for g in GENERATORS for s in range(15)]


@pytest.mark.parametrize("gen_cls,seed", CASES)
def test_dijkstra_matches_bellman_ford(gen_cls, seed):
    grid, tree, target = build(gen_cls, seed)
    sol = DijkstraSolver().solve(tree, target)
    expected = bellman_ford(grid, tree.root)[grid.cell(*target)]
    assert is_valid_path(sol.path, tree.root, grid.cell(*target))
    assert sol.cost == pytest.approx(expected)


@pytest.mark.parametrize("gen_cls,seed", CASES)
def test_dfs_finds_valid_path(gen_cls, seed):
    grid, tree, target = build(gen_cls, seed)
    sol = DepthFirstSolver().solve(tree, target)
    assert sol.found
    assert is_valid_path(sol.path, tree.root, grid.cell(*target))


@pytest.mark.parametrize("gen_cls,seed", CASES)
def test_relations_between_solvers(gen_cls, seed):
    _, tree, target = build(gen_cls, seed)
    bfs = BreadthFirstSolver().solve(tree, target)
    dfs = DepthFirstSolver().solve(tree, target)
    dij = DijkstraSolver().solve(tree, target)
    # BFS - минимум шагов, Дейкстра - минимум стоимости.
    assert bfs.steps <= dfs.steps and bfs.steps <= dij.steps
    assert dij.cost <= bfs.cost + 1e-9 and dij.cost <= dfs.cost + 1e-9


@pytest.mark.parametrize("gen_cls", GENERATORS)
def test_tree_without_loops_gives_same_route(gen_cls):
    # Без петель путь единственный - все три алгоритма обязаны его найти.
    _, tree, target = build(gen_cls, 7, braid=0, traps=0.3)
    paths = [
        [c.coords for c in s().solve(tree, target).path]
        for s in (BreadthFirstSolver, DepthFirstSolver, DijkstraSolver)
    ]
    assert paths[0] == paths[1] == paths[2]


def test_start_equals_target():
    grid = MazeGrid(3, 3)
    tree = SpanningTreeGenerator(seed=1).generate(grid, (0, 0))
    for solver in (DepthFirstSolver(), DijkstraSolver()):
        sol = solver.solve(tree, (0, 0))
        assert sol.found and sol.steps == 0 and sol.cost == 0
