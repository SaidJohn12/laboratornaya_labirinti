"""Поиск в глубину (DFS).

Итеративная версия на стеке (обычный list: append/pop). Рекурсию не
использую: на лабиринте 100x100 глубина может перевалить за лимит
рекурсии Python (1000 по умолчанию).
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from ..animation import AnimationRecorder
from ..grid import Cell, MazeTree
from .base import MazeSolver


class DepthFirstSolver(MazeSolver):
    """Находит какой-нибудь путь от ``tree.root`` до цели.

    Клетка считается посещённой в момент, когда её сняли со стека, а не
    когда положили. Так порядок обхода совпадает с "настоящим" DFS:
    идём в последнего добавленного соседа, пока не упрёмся в тупик.
    Веса и ловушки при поиске не учитываются, стоимость найденного пути
    считает базовый класс.
    """

    name = "dfs"

    def _traverse(
        self,
        tree: MazeTree,
        target: Tuple[int, int],
        *,
        recorder: AnimationRecorder | None = None,
    ) -> Tuple[List[Cell], List[Cell]]:
        target_cell = tree.grid.cell(*target)

        # В стеке лежат пары (клетка, родитель): родителя фиксируем только
        # при снятии, иначе одна клетка могла бы получить чужого родителя.
        stack: List[Tuple[Cell, Cell | None]] = [(tree.root, None)]
        parents: Dict[Cell, Cell | None] = {}
        depth: Dict[Cell, int] = {}
        explored: List[Cell] = []

        while stack:
            cell, parent = stack.pop()
            if cell in parents:
                continue  # уже были здесь другим путём (в лабиринте с петлями)

            parents[cell] = parent
            depth[cell] = 0 if parent is None else depth[parent] + 1
            explored.append(cell)

            if recorder:
                recorder.record(
                    "solve",
                    "explore",
                    cell=list(cell.coords),
                    parent=list(parent.coords) if parent else None,
                    distance=depth[cell],
                )

            if cell is target_cell:
                break

            for neighbor in cell.links:
                if neighbor not in parents:
                    stack.append((neighbor, cell))

        path = self._build_path(parents, target_cell)

        if path and recorder:
            recorder.record(
                "solve",
                "path",
                cells=[list(step.coords) for step in path],
            )

        return path, explored
