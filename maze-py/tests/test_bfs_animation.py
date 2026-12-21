from __future__ import annotations

from maze_py import (
    AnimationRecorder,
    BreadthFirstSolver,
    MazeGrid,
    SidewinderGenerator,
)


def test_bfs_explore_events_carry_step_distance() -> None:
    grid = MazeGrid(8, 6)
    tree = SidewinderGenerator(seed=7).generate(grid, (0, 0))
    target = (7, 5)
    recorder = AnimationRecorder()

    solution = BreadthFirstSolver().solve(tree, target, recorder=recorder)

    explore = [
        event.to_dict()
        for event in recorder.events
        if event.phase == "solve" and event.event == "explore"
    ]

    assert explore
    assert explore[0]["cell"] == [0, 0]
    assert explore[0]["distance"] == 0
    assert all(isinstance(event["distance"], int) for event in explore)

    target_event = next(event for event in explore if event["cell"] == list(target))
    assert target_event["distance"] == solution.steps
