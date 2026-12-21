"""Solution dataclasses for maze solvers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from ..grid import Cell


@dataclass(slots=True)
class SolverStats:
    algorithm: str
    nodes_expanded: int
    path_length: int
    path_cost: float
    runtime_ms: float


@dataclass(slots=True)
class MazeSolution:
    path: List[Cell]
    explored: List[Cell]
    found: bool
    stats: SolverStats

    @property
    def steps(self) -> int:
        return self.stats.path_length

    @property
    def cost(self) -> float:
        """Суммарная стоимость пути с учётом весов рёбер."""
        return self.stats.path_cost

