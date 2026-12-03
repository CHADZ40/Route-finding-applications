import heapq
import math
from collections import deque
from dataclasses import dataclass
from typing import Iterable

RoadMap = dict[str, dict[str, float]]


@dataclass
class RoadRecord:
    id: int
    start: str
    end: str
    distance: float
    closed: bool = False

    def __post_init__(self) -> None:
        if type(self.id) is not int or self.id < 1:
            raise ValueError("Road ID must be a positive integer.")
        if not isinstance(self.start, str) or not isinstance(self.end, str):
            raise ValueError("Enter a name for each endpoint.")
        self.start = self.start.strip()
        self.end = self.end.strip()
        if not self.start or not self.end:
            raise ValueError("Enter a name for each endpoint.")
        if self.start.casefold() == self.end.casefold():
            raise ValueError("A road must connect two different places.")
        if type(self.distance) not in (int, float) or not math.isfinite(self.distance) or self.distance <= 0:
            raise ValueError("Distance must be a positive, finite number.")
        if type(self.closed) is not bool:
            raise ValueError("Road status must be open or closed.")

    @property
    def endpoints(self) -> set[str]:
        return {self.start.casefold(), self.end.casefold()}


@dataclass
class PathResult:
    path: list[str]
    distance: float


class RoadManager:
    def __init__(self, roads: Iterable[RoadRecord] = (), next_id: int = 1) -> None:
        self._roads: dict[int, RoadRecord] = {}
        for road in roads:
            if road.id in self._roads:
                raise ValueError(f"Duplicate road ID {road.id}.")
            self._store(road)
        if type(next_id) is not int or next_id <= max(self._roads, default=0):
            raise ValueError("The next ID must be larger than every saved road ID.")
        self.next_id = next_id

    @property
    def roads(self) -> list[RoadRecord]:
        return list(self._roads.values())

    def get(self, road_id: int) -> RoadRecord:
        if road_id not in self._roads:
            raise ValueError(f"Unknown road ID {road_id}.")
        return self._roads[road_id]

    def _store(self, road: RoadRecord) -> None:
        for other in self._roads.values():
            if other.id != road.id and other.endpoints == road.endpoints:
                raise ValueError("A road already connects those places.")
        self._roads[road.id] = road

    def add(self, start: str, end: str, distance: float, closed: bool = False) -> None:
        self._store(RoadRecord(self.next_id, start, end, distance, closed))
        self.next_id += 1

    def update(self, road_id: int, start: str, end: str, distance: float, closed: bool) -> None:
        self.get(road_id)
        self._store(RoadRecord(road_id, start, end, distance, closed))

    def delete(self, road_id: int) -> None:
        self.get(road_id)
        del self._roads[road_id]

    def search(self, query: str) -> list[RoadRecord]:
        query = query.strip().casefold()
        return [road for road in self._roads.values()
                if query in road.start.casefold() or query in road.end.casefold()]

    def summary(self) -> tuple[int, int, float]:
        open_roads = [road for road in self._roads.values() if not road.closed]
        closed_count = len(self._roads) - len(open_roads)
        return len(open_roads), closed_count, sum(road.distance for road in open_roads)

    def shortest_route(self, start: str, end: str, use_astar: bool = False) -> PathResult:
        names = {}
        for road in self._roads.values():
            for place in (road.start, road.end):
                names.setdefault(place.casefold(), place)

        start = start.strip().casefold()
        end = end.strip().casefold()
        if start not in names or end not in names:
            raise ValueError("Both places must appear in the road list.")

        neighbors: RoadMap = {place: {} for place in names.values()}
        for road in self._roads.values():
            if not road.closed:
                a = names[road.start.casefold()]
                b = names[road.end.casefold()]
                neighbors[a][b] = neighbors[b][a] = road.distance
        return find_path(neighbors, names[start], names[end], use_astar)


def astar_estimates(neighbors: RoadMap, destination: str) -> dict[str, float]:
    shortest_road = min((km for roads in neighbors.values() for km in roads.values()), default=0)
    hops = {destination: 0}
    queue = deque([destination])
    while queue:
        place = queue.popleft()
        for nearby in neighbors[place]:
            if nearby not in hops:
                hops[nearby] = hops[place] + 1
                queue.append(nearby)
    return {place: count * shortest_road for place, count in hops.items()}


def find_path(neighbors: RoadMap, start: str, end: str, use_astar: bool) -> PathResult:
    estimate = astar_estimates(neighbors, end) if use_astar else {}
    distance = {start: 0.0}
    previous: dict[str, str] = {}
    queue = [(estimate.get(start, 0.0), 0.0, start)]

    while queue:
        _, traveled, place = heapq.heappop(queue)
        if traveled > distance[place]:
            continue
        if place == end:
            path = [end]
            while path[-1] != start:
                path.append(previous[path[-1]])
            path.reverse()
            return PathResult(path, traveled)
        for nearby, length in neighbors[place].items():
            candidate = traveled + length
            if candidate < distance.get(nearby, math.inf):
                distance[nearby] = candidate
                previous[nearby] = place
                priority = candidate + estimate.get(nearby, 0.0)
                heapq.heappush(queue, (priority, candidate, nearby))
    return PathResult([], math.inf)
