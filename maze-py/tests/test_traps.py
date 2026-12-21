from __future__ import annotations

import random

from maze_py import BreadthFirstSolver, MazeGrid, SpanningTreeGenerator
from maze_py.grid import MazeTree


def test_move_cost_multiplies_trap_cost() -> None:
    grid = MazeGrid(3, 1)
    a, b = grid.cell(0, 0), grid.cell(1, 0)
    grid.link(a, b, weight=2.0)
    b.cost = 5.0

    assert grid.move_cost(a, b) == 10.0


def test_place_traps_excludes_start_and_target() -> None:
    grid = MazeGrid(10, 10)
    start, target = grid.cell(0, 0), grid.cell(9, 9)

    traps = grid.place_traps(
        random.Random(1), probability=1.0, cost=5.0, exclude={start, target}
    )

    assert len(traps) == 98
    assert all(cell.cost == 5.0 for cell in traps)
    assert start.cost == target.cost == 1.0
    assert start not in traps and target not in traps


def test_path_cost_counts_traps() -> None:
    grid = MazeGrid(3, 1)
    a, b, c = grid.cell(0, 0), grid.cell(1, 0), grid.cell(2, 0)
    grid.link(a, b, 1.0)
    grid.link(b, c, 1.0)
    b.cost = 5.0

    solution = BreadthFirstSolver().solve(MazeTree(grid, a, []), (2, 0))

    assert solution.found
    assert solution.steps == 2
    assert solution.cost == 6.0  # a -> b: 1 * 5, b -> c: 1 * 1


def test_traps_are_reproducible() -> None:
    def trap_coords(seed: int) -> list[tuple[int, int]]:
        grid = MazeGrid(10, 10)
        traps = grid.place_traps(
            random.Random(seed), probability=0.3, cost=5.0,
            exclude={grid.cell(0, 0)},
        )
        return [cell.coords for cell in traps]

    assert trap_coords(42) == trap_coords(42)


def test_generation_resets_traps() -> None:
    grid = MazeGrid(6, 6)
    grid.place_traps(random.Random(1), probability=1.0, cost=5.0)

    SpanningTreeGenerator(seed=1).generate(grid, (0, 0))

    assert all(cell.cost == 1.0 for cell in grid)
