"""Travel lock search algorithms and experiment runner.

This module models a three-dial travel lock as an undirected graph and
implements breadth-first search (BFS), depth-limited depth-first search
(DFS), and iterative deepening DFS (IDDFS). It also runs experiments to
estimate the average number of node expansions (search steps) required to
unlock the combination "123" starting from random initial states.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, Iterable, List, Optional, Set, Tuple
import random

State = Tuple[int, int, int]


@dataclass(frozen=True)
class EdgeAction:
    """Represents a single dial rotation action on the lock."""

    dial_index: int
    delta: int

    def apply(self, state: State) -> State:
        digits = list(state)
        digits[self.dial_index] = (digits[self.dial_index] + self.delta) % 10
        return tuple(digits)  # type: ignore[return-value]


class TravelLockGraph:
    """Graph representation of a 3-digit travel lock.

    Each dial value is in the range [0, 9]. States are connected when one
    dial is rotated up (+1) or down (-1) with wrap-around.
    """

    def __init__(self) -> None:
        self._actions: Tuple[EdgeAction, ...] = tuple(
            EdgeAction(dial_index=i, delta=delta)
            for i in range(3)
            for delta in (-1, 1)
        )

    def neighbors(self, state: State) -> Iterable[State]:
        for action in self._actions:
            yield action.apply(state)


@dataclass
class SearchResult:
    path: Optional[List[State]]
    steps: int
    found: bool


def bfs(graph: TravelLockGraph, start: State, goal: State) -> SearchResult:
    """Perform breadth-first search from start to goal."""

    if start == goal:
        return SearchResult(path=[start], steps=0, found=True)

    frontier: Deque[State] = deque([start])
    parents: Dict[State, Optional[State]] = {start: None}
    steps = 0

    while frontier:
        current = frontier.popleft()
        steps += 1

        for neighbor in graph.neighbors(current):
            if neighbor not in parents:
                parents[neighbor] = current
                if neighbor == goal:
                    return SearchResult(
                        path=_reconstruct_path(parents, neighbor),
                        steps=steps,
                        found=True,
                    )
                frontier.append(neighbor)
    return SearchResult(path=None, steps=steps, found=False)


def depth_limited_dfs(
    graph: TravelLockGraph,
    start: State,
    goal: State,
    limit: int,
) -> SearchResult:
    """Run a recursive depth-limited DFS search."""

    steps = 0
    found_path: Optional[List[State]] = None
    found = False

    best_depths: Dict[State, int] = {start: 0}

    def _dls(current: State, depth: int, path: List[State], path_set: Set[State]) -> None:
        nonlocal steps, found_path, found
        if found:
            return
        steps += 1
        if current == goal:
            found = True
            found_path = list(path)
            return
        if depth == limit:
            return
        next_depth = depth + 1
        for neighbor in graph.neighbors(current):
            if neighbor in path_set:
                continue
            if next_depth >= best_depths.get(neighbor, float("inf")):
                continue
            best_depths[neighbor] = next_depth
            path.append(neighbor)
            path_set.add(neighbor)
            _dls(neighbor, next_depth, path, path_set)
            path_set.remove(neighbor)
            path.pop()
            if found:
                return

    _dls(start, 0, [start], {start})
    return SearchResult(path=found_path, steps=steps, found=found)


def iterative_deepening_dfs(
    graph: TravelLockGraph, start: State, goal: State, max_depth: int
) -> SearchResult:
    """Perform iterative deepening DFS up to a maximum depth."""

    total_steps = 0
    for depth in range(max_depth + 1):
        result = depth_limited_dfs(graph, start, goal, depth)
        total_steps += result.steps
        if result.found:
            return SearchResult(path=result.path, steps=total_steps, found=True)
    return SearchResult(path=None, steps=total_steps, found=False)


def run_single_trial(
    graph: TravelLockGraph,
    start: State,
    goal: State,
    depth_limit: int,
    max_depth: int,
) -> Dict[str, SearchResult]:
    return {
        "BFS": bfs(graph, start, goal),
        "DFS": depth_limited_dfs(graph, start, goal, depth_limit),
        "IDDFS": iterative_deepening_dfs(graph, start, goal, max_depth),
    }


def run_experiments(
    goal: State = (1, 2, 3),
    trials: int = 10,
    depth_limit: int = 15,
    max_depth: int = 30,
    seed: Optional[int] = 7,
) -> Dict[str, float]:
    """Run multiple random trials and return average search steps per algorithm."""

    rng = random.Random(seed)
    graph = TravelLockGraph()

    totals = {"BFS": 0, "DFS": 0, "IDDFS": 0}
    successes = {"BFS": 0, "DFS": 0, "IDDFS": 0}

    for trial in range(1, trials + 1):
        start = (
            rng.randrange(0, 10),
            rng.randrange(0, 10),
            rng.randrange(0, 10),
        )

        results = run_single_trial(graph, start, goal, depth_limit, max_depth)
        print(f"Trial {trial}: start={start}")
        for name, result in results.items():
            totals[name] += result.steps
            if result.found:
                successes[name] += 1
            status = "success" if result.found else "failure"
            path_desc = f"path length={len(result.path)}" if result.path else "no path"
            print(f"  {name}: {status}, steps={result.steps}, {path_desc}")
        print()

    averages = {
        name: (totals[name] / successes[name] if successes[name] else float("inf"))
        for name in totals
    }

    print("Average steps over successful trials:")
    for name, avg in averages.items():
        if avg == float("inf"):
            print(f"  {name}: no successful trials")
        else:
            print(f"  {name}: {avg:.2f}")

    return averages


def _reconstruct_path(parents: Dict[State, Optional[State]], end: State) -> List[State]:
    path: List[State] = []
    current: Optional[State] = end
    while current is not None:
        path.append(current)
        current = parents[current]
    path.reverse()
    return path


if __name__ == "__main__":
    run_experiments()
