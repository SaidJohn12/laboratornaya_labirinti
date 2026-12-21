from __future__ import annotations

from maze_py import BreadthFirstSolver, MazeGrid, SidewinderGenerator
from maze_py.grid import Cell


def _generate(width: int = 12, height: int = 8, seed: int = 3,
              start: tuple[int, int] = (0, 0)):
    grid = MazeGrid(width, height)
    tree = SidewinderGenerator(seed=seed).generate(grid, start)
    return grid, tree


def _reachable_from(root: Cell) -> set[Cell]:
    seen = {root}
    stack = [root]
    while stack:
        cell = stack.pop()
        for neighbor in cell.links:
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)
    return seen


def test_sidewinder_is_a_spanning_tree() -> None:
    width, height = 12, 8
    grid, tree = _generate(width, height)

    edges = sum(len(cell.links) for cell in grid) // 2
    assert edges == width * height - 1
    assert len(_reachable_from(tree.root)) == width * height

    # Верхний ряд открыт вправо.
    for x in range(width - 1):
        assert grid.cell(x + 1, 0) in grid.cell(x, 0).links

    # Все проходы единичные.
    for cell in grid:
        for neighbor, weight in cell.links.items():
            assert weight == 1.0
            assert neighbor.links[cell] == weight


def test_sidewinder_paths_come_from_root() -> None:
    grid, tree = _generate(10, 7, start=(5, 3))
    target = grid.cell(9, 6)

    path = tree.path_to(target)

    assert path[0] is tree.root
    assert path[-1] is target
    assert BreadthFirstSolver().solve(tree, (9, 6)).found


def test_sidewinder_is_reproducible() -> None:
    def edge_set(seed: int) -> set[tuple[tuple[int, int], tuple[int, int]]]:
        grid, _ = _generate(8, 6, seed=seed)
        return {
            tuple(sorted((cell.coords, neighbor.coords)))
            for cell in grid
            for neighbor in cell.links
        }

    assert edge_set(42) == edge_set(42)


def test_sidewinder_one_column_and_one_row() -> None:
    column, column_tree = _generate(1, 6)
    assert sum(len(cell.links) for cell in column) // 2 == 5
    assert len(_reachable_from(column_tree.root)) == 6

    row, row_tree = _generate(6, 1)
    assert sum(len(cell.links) for cell in row) // 2 == 5
    assert len(_reachable_from(row_tree.root)) == 6
