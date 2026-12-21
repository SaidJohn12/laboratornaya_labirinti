from __future__ import annotations

import random

from maze_py import BreadthFirstSolver, MazeGrid, SpanningTreeGenerator


def _tree(width: int = 12, height: int = 10, seed: int = 3):
    grid = MazeGrid(width, height)
    tree = SpanningTreeGenerator(seed=seed).generate(grid, (0, 0))
    return grid, tree


def _edges(grid: MazeGrid) -> int:
    return sum(len(cell.links) for cell in grid) // 2


def test_braid_adds_loops_and_preserves_reachability() -> None:
    grid, tree = _tree()
    edges_before = _edges(grid)
    dead_ends_before = len(grid.dead_ends())

    added = grid.braid(random.Random(5), probability=1.0)

    assert len(added) > 0
    assert _edges(grid) == edges_before + len(added)
    assert len(grid.dead_ends()) < dead_ends_before
    assert BreadthFirstSolver().solve(tree, (11, 9)).found

    for a, b in added:
        assert a.links[b] == b.links[a] == 1.0
        assert b in a.links


def test_braid_zero_does_nothing() -> None:
    grid, _ = _tree()
    edges_before = _edges(grid)
    added = grid.braid(random.Random(1), probability=0.0)
    assert added == []
    assert _edges(grid) == edges_before


def test_braid_is_reproducible() -> None:
    def added_edges(seed: int) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        grid, _ = _tree(seed=7)
        added = grid.braid(random.Random(seed), probability=0.5)
        return [(a.coords, b.coords) for a, b in added]

    assert added_edges(42) == added_edges(42)


def test_all_links_are_positive_and_symmetric() -> None:
    grid, _ = _tree()
    grid.braid(random.Random(9), probability=0.5)
    for cell in grid:
        for neighbor, weight in cell.links.items():
            assert weight > 0
            assert neighbor.links[cell] == weight
