from __future__ import annotations

import argparse
import random
from typing import Tuple

from src.maze_py import (
    AnimationRecorder,
    AsciiRenderer,
    BinaryTreeGenerator,
    BreadthFirstSolver,
    DepthFirstSolver,
    DijkstraSolver,
    MazeGrid,
    RandomGrowthGenerator,
    SidewinderGenerator,
    SpanningTreeGenerator,
)
from src.maze_py.exporters import write_animation_package


GENERATORS = {
    "spanning-tree": SpanningTreeGenerator,
    "binary-tree": BinaryTreeGenerator,
    "random-growth": RandomGrowthGenerator,
    "sidewinder": SidewinderGenerator,
}

SOLVERS = {
    "bfs": BreadthFirstSolver,
    "dfs": DepthFirstSolver,
    "dijkstra": DijkstraSolver,
}


def probability(value: str) -> float:
    try:
        result = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("ожидалось число от 0 до 1") from exc
    if not 0.0 <= result <= 1.0:
        raise argparse.ArgumentTypeError("значение должно быть от 0 до 1")
    return result


def positive_float(value: str) -> float:
    try:
        result = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("ожидалось положительное число") from exc
    if result <= 0:
        raise argparse.ArgumentTypeError("значение должно быть больше нуля")
    return result


def trap_cost(value: str) -> float:
    result = positive_float(value)
    if result <= 1.0:
        raise argparse.ArgumentTypeError("стоимость ловушки должна быть больше 1")
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate and solve mazes.")
    parser.add_argument("--width", type=int, default=20, help="Maze width in cells.")
    parser.add_argument("--height", type=int, default=10, help="Maze height in cells.")
    parser.add_argument(
        "--start",
        type=int,
        nargs=2,
        metavar=("X", "Y"),
        default=(0, 0),
        help="Start cell coordinates.",
    )
    parser.add_argument(
        "--target",
        type=int,
        nargs=2,
        metavar=("X", "Y"),
        default=None,
        help="Target cell coordinates (defaults to bottom-right corner).",
    )
    parser.add_argument("--seed", type=int, default=None, help="Random seed.")
    parser.add_argument(
        "--braid",
        type=probability,
        default=0.0,
        metavar="P",
        help="Доля тупиков, у которых открыть петлю (0..1); 0 - без петель.",
    )
    parser.add_argument(
        "--traps",
        type=probability,
        default=0.0,
        metavar="P",
        help="Доля клеток с ловушками (0..1); 0 - обычный лабиринт.",
    )
    parser.add_argument(
        "--trap-cost",
        type=trap_cost,
        default=5.0,
        metavar="C",
        help="Во сколько раз дороже вход в клетку-ловушку (по умолчанию 5).",
    )
    parser.add_argument(
        "--generator",
        choices=GENERATORS.keys(),
        default="spanning-tree",
        help="Maze generation algorithm.",
    )
    parser.add_argument(
        "--solver",
        choices=[*SOLVERS, "all"],
        default="bfs",
        help="Solver to run (bfs is ready; dfs and dijkstra are stubs).",
    )
    parser.add_argument(
        "--show-paths",
        action="store_true",
        help="Print full paths (useful with --solver all).",
    )
    parser.add_argument(
        "--export-json",
        type=str,
        default=None,
        metavar="PATH",
        help="Optional path to save a canvas-friendly animation JSON stream "
             "(only with one solver).",
    )
    return parser.parse_args()


def print_path(name: str, path) -> None:
    if not path:
        print(f"{name.upper()}: no path")
        return
    coords = " -> ".join(f"({cell.x},{cell.y})" for cell in path)
    print(f"{name.upper()}: {coords}")


def run_all(tree, target, show_paths: bool) -> None:
    print("\nalgorithm  found  steps   cost  visited    time")
    for name, solver_cls in SOLVERS.items():
        solver = solver_cls()
        try:
            solution = solver.solve(tree, target)
        except NotImplementedError:
            print(f"{name.upper():<10} -      не реализован")
            continue
        stats = solution.stats
        status = "Y" if solution.found else "N"
        print(
            f"{name.upper():<10} {status}    {stats.path_length:5d} "
            f"{stats.path_cost:6.2f} {stats.nodes_expanded:8d} "
            f"{stats.runtime_ms:7.2f}ms"
        )
        if show_paths:
            print_path(name, solution.path)


def main() -> None:
    args = parse_args()
    if args.export_json and args.solver == "all":
        raise SystemExit("--export-json не поддерживается с --solver all")

    grid = MazeGrid(args.width, args.height)
    generator_cls = GENERATORS[args.generator]
    generator = generator_cls(seed=args.seed)
    recorder = AnimationRecorder() if args.export_json else None
    tree = generator.generate(grid, tuple(args.start), recorder=recorder)

    if args.braid > 0:
        braid_rng = random.Random(None if args.seed is None else args.seed + 2)
        added = grid.braid(braid_rng, args.braid)
        if recorder:
            for a, b in added:
                recorder.record(
                    "generate",
                    "link",
                    parent=list(a.coords),
                    child=list(b.coords),
                    weight=a.links[b],
                )

    target: Tuple[int, int]
    if args.target:
        target = tuple(args.target)
    else:
        target = (grid.width - 1, grid.height - 1)

    start_cell = grid.cell(*args.start)
    target_cell = grid.cell(*target)
    traps = []
    if args.traps > 0:
        trap_rng = random.Random(None if args.seed is None else args.seed + 3)
        traps = grid.place_traps(
            trap_rng,
            args.traps,
            args.trap_cost,
            exclude={start_cell, target_cell},
        )
        if recorder:
            for cell in traps:
                recorder.record(
                    "generate", "trap", cell=list(cell.coords), cost=cell.cost
                )

    if traps:
        print(f"traps: {len(traps)} x {args.trap_cost:g}")

    if args.solver == "all":
        run_all(tree, target, args.show_paths)
        return

    solver = SOLVERS[args.solver]()
    try:
        solution = solver.solve(tree, target, recorder=recorder)
    except NotImplementedError as exc:
        print(f"{args.solver}: {exc}")
        return

    renderer = AsciiRenderer()
    print(renderer.render(tree, solution))

    if solution.found:
        print(
            f"\n{args.solver.upper()} path: {solution.steps} steps, "
            f"cost {solution.cost:g}"
        )
    else:
        print(f"\n{args.solver.upper()} solver could not reach the target.")

    stats = solution.stats
    status = "Y" if solution.found else "N"
    print(
        f"  {args.solver.upper():>8} {status}  "
        f"path={stats.path_length:3d}  "
        f"cost={stats.path_cost:8.2f}  "
        f"visited={stats.nodes_expanded:4d}  "
        f"time={stats.runtime_ms:7.2f}ms"
    )
    if args.show_paths:
        print_path(args.solver, solution.path)

    if args.export_json and recorder:
        output_path = write_animation_package(
            args.export_json,
            grid,
            tree,
            solution,
            recorder,
            start=tuple(args.start),
            target=target,
        )
        print(f"Animation log saved to {output_path}")


if __name__ == "__main__":
    main()
