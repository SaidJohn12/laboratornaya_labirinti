"""Алгоритм Дейкстры: путь минимальной суммарной стоимости.

Стоимость хода берётся из ``grid.move_cost``: вес прохода, умноженный на
стоимость клетки, в которую входим (ловушка дороже обычной клетки).
Все веса положительные, так что Дейкстра здесь корректна.
"""

from __future__ import annotations

import heapq
from itertools import count
from typing import Dict, List, Tuple

from ..animation import AnimationRecorder
from ..grid import Cell, MazeTree
from .base import MazeSolver


class DijkstraSolver(MazeSolver):
    """Ищет путь минимальной стоимости во взвешенном лабиринте.

    Приоритетная очередь - ``heapq``. Вместо операции decrease-key
    в кучу просто кладётся новая запись с меньшей стоимостью, а устаревшие
    записи пропускаются при извлечении ("ленивое удаление").
    """

    name = "dijkstra"

    def _traverse(
        self,
        tree: MazeTree,
        target: Tuple[int, int],
        *,
        recorder: AnimationRecorder | None = None,
    ) -> Tuple[List[Cell], List[Cell]]:
        grid = tree.grid
        target_cell = grid.cell(*target)

        # Счётчик разрывает ничьи по стоимости: клетки между собой не
        # сравниваются, и при равной стоимости раньше выходит та, что
        # раньше попала в очередь.
        tie = count()
        heap: List[Tuple[float, int, Cell]] = [(0.0, next(tie), tree.root)]
        dist: Dict[Cell, float] = {tree.root: 0.0}
        parents: Dict[Cell, Cell | None] = {tree.root: None}
        done: set[Cell] = set()
        explored: List[Cell] = []

        while heap:
            cost, _, cell = heapq.heappop(heap)
            if cell in done:
                continue  # устаревшая запись: клетку уже закрыли дешевле
            done.add(cell)
            explored.append(cell)

            if recorder:
                parent = parents[cell]
                recorder.record(
                    "solve",
                    "explore",
                    cell=list(cell.coords),
                    parent=list(parent.coords) if parent else None,
                    distance=cost,
                )

            # Когда цель снята с кучи, её стоимость окончательная.
            if cell is target_cell:
                break

            for neighbor in cell.links:
                if neighbor in done:
                    continue
                new_cost = cost + grid.move_cost(cell, neighbor)
                # Нашли более дешёвый путь к клетке - обновляем
                # (в том числе если клетка уже лежит в куче).
                if new_cost < dist.get(neighbor, float("inf")):
                    dist[neighbor] = new_cost
                    parents[neighbor] = cell
                    heapq.heappush(heap, (new_cost, next(tie), neighbor))

        path = self._build_path(parents, target_cell)

        if path and recorder:
            recorder.record(
                "solve",
                "path",
                cells=[list(step.coords) for step in path],
            )

        return path, explored
