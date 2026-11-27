"""
Kheang - A* algorithm and performance comparison
==================================================

Owner: Kheang

Responsibilities
----------------
* ``astar``                - A* search guided by a straight-line heuristic.
* ``timed``                - decorator that measures how long a call takes.
* ``compare_algorithms``   - benchmark Dijkstra vs A* on the same routes.
* ``generate_grid_graph``  - a bigger random map so the comparison is meaningful.

A* is only guaranteed to find the shortest path when the heuristic never
overestimates, i.e. every road is at least as long as the straight line
between its two ends. The sample map and the grid generator respect this.

Tests live in ``test_case/test_member3_astar.py``.

CHALLENGE
---------
A* needs Menghour's Dijkstra working first (the tests compare against it).
You are done when this passes:

    python -m unittest test_case.test_member3_astar -v
"""

from __future__ import annotations

import functools
import heapq
import math
import random
import time
from dataclasses import dataclass
from typing import Callable, Iterable, TypeVar

from study_case.member1_graph import Graph
from study_case.member2_dijkstra import (
    PathResult,
    check_endpoints,
    dijkstra,
    reconstruct_path,
)

Heuristic = Callable[[Graph, str, str], float]
T = TypeVar("T")


def euclidean_heuristic(graph: Graph, a: str, b: str) -> float:
    # TODO: get both Locations with graph.location(...) and return the
    #       straight-line distance between them (hint: math.hypot(dx, dy))
    location_a = graph.location(a)
    location_b = graph.location(b)

    return math.hypot(
        location_a.x - location_b.x,
        location_a.y - location_b.y,
    )


def zero_heuristic(graph: Graph, a: str, b: str) -> float:
    """With this heuristic A* behaves exactly like Dijkstra."""
    return 0.0


def astar(
    graph: Graph,
    start: str,
    goal: str,
    heuristic: Heuristic = euclidean_heuristic,
) -> PathResult:
    check_endpoints(graph, start, goal)

    # A* = Dijkstra, but the heap is sorted by f = g + h:
    #   g = real distance from start so far
    #   h = heuristic(graph, node, goal) = guess of the distance left

    # TODO 1: g_score = {start: 0.0}, previous = {}, closed = set()
    #         heap = [(heuristic(graph, start, goal), 0.0, start)]
    #         Heap entries are (f, g, node).
    g_score = {start: 0.0}
    previous: dict[str, str] = {}
    closed: set[str] = set()
    heap = [(heuristic(graph, start, goal), 0.0, start)]

    # TODO 2: while heap: f, g, node = heapq.heappop(heap)
    while heap:
        f, g, node = heapq.heappop(heap)

        # Ignore an old entry if a shorter route has already been found.
        if g > g_score.get(node, math.inf):
            continue

        # TODO 3: skip nodes already in closed, otherwise add node to closed
        if node in closed:
            continue

        closed.add(node)

        # TODO 4: if node == goal: return PathResult(reconstruct_path(...), g,
        #                                            len(closed), "A*")
        if node == goal:
            return PathResult(
                reconstruct_path(previous, start, goal),
                g,
                len(closed),
                "A*",
            )

        # TODO 5: for each neighbor: new_g = g + weight
        #         if new_g < g_score.get(nbr, math.inf):
        #             update g_score and previous, then push
        #             (new_g + heuristic(graph, nbr, goal), new_g, nbr)
        for nbr, weight in graph.neighbors(node).items():
            new_g = g + weight

            if new_g < g_score.get(nbr, math.inf):
                g_score[nbr] = new_g
                previous[nbr] = node

                # Reopen the neighbor if we discover a better route.
                # This supports admissible but inconsistent heuristics.
                closed.discard(nbr)

                heapq.heappush(
                    heap,
                    (
                        new_g + heuristic(graph, nbr, goal),
                        new_g,
                        nbr,
                    ),
                )

    # TODO 6: heap is empty -> no route:
    #         PathResult([], math.inf, len(closed), "A*")
    return PathResult([], math.inf, len(closed), "A*")


def timed(func: Callable[..., T]) -> Callable[..., tuple[T, float]]:
    """Decorator: the wrapped function returns ``(result, elapsed_seconds)``."""

    # TODO 1: define wrapper(*args, **kwargs) and put @functools.wraps(func) on it
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> tuple[T, float]:
        # TODO 2: inside: start = time.perf_counter(), call func, measure the time
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_seconds = time.perf_counter() - start

        # TODO 3: wrapper returns (result, elapsed_seconds)
        return result, elapsed_seconds

    # TODO 4: timed returns wrapper
    return wrapper


@dataclass
class ComparisonRow:
    start: str
    goal: str
    algorithm: str
    distance: float
    nodes_visited: int
    avg_ms: float


ALGORITHMS: dict[str, Callable[[Graph, str, str], PathResult]] = {
    "Dijkstra": dijkstra,
    "A*": astar,
}


def compare_algorithms(
    graph: Graph,
    pairs: Iterable[tuple[str, str]],
    repeats: int = 5,
) -> list[ComparisonRow]:
    """Run every algorithm on every ``(start, goal)`` pair and average the time."""
    # At least one run is needed to obtain a result and calculate an average.
    if repeats < 1:
        raise ValueError("repeats must be at least 1")

    # TODO 1: rows = []
    rows: list[ComparisonRow] = []

    # TODO 2: for each (start, goal) in pairs, for each (name, algorithm) in ALGORITHMS:
    #         run = timed(algorithm)
    #         call run(graph, start, goal) `repeats` times and add up the seconds
    for start, goal in pairs:
        for name, algorithm in ALGORITHMS.items():
            run = timed(algorithm)
            total_seconds = 0.0

            for _ in range(repeats):
                result, elapsed_seconds = run(graph, start, goal)
                total_seconds += elapsed_seconds

            # TODO 3: append ComparisonRow(start, goal, name, result.distance,
            #         result.nodes_visited, average time in MILLISECONDS)
            rows.append(
                ComparisonRow(
                    start=start,
                    goal=goal,
                    algorithm=name,
                    distance=result.distance,
                    nodes_visited=result.nodes_visited,
                    avg_ms=(total_seconds / repeats) * 1000,
                )
            )

    # TODO 4: return rows (order: Dijkstra row, then A* row, for each pair)
    return rows


def generate_grid_graph(
    rows: int,
    cols: int,
    seed: int | None = None,
    max_detour: float = 1.5,
) -> Graph:
    """A ``rows x cols`` grid city. Node ``"r,c"`` sits at ``(x=c, y=r)``.

    Each road is 1-``max_detour`` times its straight-line length, so the
    Euclidean heuristic stays admissible.
    """
    # Check that the grid dimensions and road-weight limit are valid.
    if rows < 1 or cols < 1:
        raise ValueError("rows and cols must be at least 1")

    if not math.isfinite(max_detour) or max_detour < 1.0:
        raise ValueError("max_detour must be finite and at least 1.0")

    # TODO 1: rng = random.Random(seed) (same seed -> same map every time)
    rng = random.Random(seed)
    graph = Graph()

    # TODO 2: add a location named f"{r},{c}" at x=c, y=r for every cell
    for r in range(rows):
        for c in range(cols):
            graph.add_location(f"{r},{c}", x=c, y=r)

    # TODO 3: connect each cell to its right neighbor (c + 1) and the one
    #         below (r + 1) when they exist, with weight
    #         round(rng.uniform(1, max_detour), 3)
    for r in range(rows):
        for c in range(cols):
            current = f"{r},{c}"

            # Connect to the location on the right.
            if c + 1 < cols:
                graph.add_road(
                    current,
                    f"{r},{c + 1}",
                    round(rng.uniform(1, max_detour), 3),
                )

            # Connect to the location below.
            if r + 1 < rows:
                graph.add_road(
                    current,
                    f"{r + 1},{c}",
                    round(rng.uniform(1, max_detour), 3),
                )

    # TODO 4: return the graph
    return graph