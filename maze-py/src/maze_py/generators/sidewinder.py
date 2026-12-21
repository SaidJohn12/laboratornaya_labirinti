"""Генератор лабиринта алгоритмом Sidewinder ("боковой ветер")."""

from __future__ import annotations

import random
from collections import deque
from typing import Deque, List, Tuple

from ..animation import AnimationRecorder
from ..grid import Cell, MazeGrid, MazeTree
from .base import MazeGenerator


class SidewinderGenerator(MazeGenerator):
    """Строит совершенный лабиринт, открывая проходы вправо или вверх.

    Верхний ряд всегда открыт вправо. В каждом следующем ряду подряд идущие
    клетки образуют "комнату": с вероятностью 1/2 открывается проход вправо,
    иначе из комнаты выбирается случайная клетка и открывается проход вверх,
    после чего начинается новая комната. Получается дерево без циклов.

    Сетка заполняется целиком; ``start`` задаёт только корень дерева (как и у
    остальных генераторов), а не левый верхний угол построения.
    """

    def __init__(self, *, seed: int | None = None):
        self._random = random.Random(seed)

    def generate(
        self,
        grid: MazeGrid,
        start: Tuple[int, int],
        *,
        recorder: AnimationRecorder | None = None,
    ) -> MazeTree:
        grid.reset()
        visit_order: List[Cell] = []
        step = 0

        def activate(cell: Cell) -> None:
            nonlocal step
            visit_order.append(cell)
            if recorder:
                recorder.record(
                    "generate", "activate", cell=list(cell.coords), step=step
                )
            step += 1

        def link(a: Cell, b: Cell) -> None:
            grid.link(a, b)
            if recorder:
                recorder.record(
                    "generate",
                    "link",
                    parent=list(a.coords),
                    child=list(b.coords),
                    weight=a.links[b],
                )

        # Верхний ряд: одна длинная комната слева направо.
        for x in range(grid.width):
            cell = grid.cell(x, 0)
            activate(cell)
            if x + 1 < grid.width:
                link(cell, grid.cell(x + 1, 0))

        # Остальные ряды: комнаты, из каждой - один проход вверх.
        for y in range(1, grid.height):
            run_start = 0
            for x in range(grid.width):
                cell = grid.cell(x, y)
                activate(cell)
                if x + 1 < grid.width and self._random.randrange(2) == 0:
                    link(cell, grid.cell(x + 1, y))
                else:
                    chosen = self._random.randrange(run_start, x + 1)
                    link(grid.cell(chosen, y - 1), grid.cell(chosen, y))
                    run_start = x + 1 if x + 1 < grid.width else 0

        root = grid.cell(*start)
        self._root_tree(grid, root)
        return MazeTree(grid=grid, root=root, visit_order=visit_order)

    @staticmethod
    def _root_tree(grid: MazeGrid, root: Cell) -> None:
        """Расставить parent/children так, чтобы дерево было от root."""
        for cell in grid:
            cell.parent = None
            cell.children.clear()
            cell._depth_cache = None

        queue: Deque[Cell] = deque([root])
        seen = {root}
        while queue:
            cell = queue.popleft()
            for neighbor in cell.links:
                if neighbor in seen:
                    continue
                seen.add(neighbor)
                neighbor.parent = cell
                cell.children.append(neighbor)
                queue.append(neighbor)
