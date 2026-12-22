import heapq
from abc import abstractmethod
from collections import deque
from collections.abc import Callable, Iterator
from itertools import count
from math import inf
from typing import Protocol, TypeVar

from .base import BaseNode, Weight

__all__ = [
    "a_star",
    "bfs",
    "dfs",
    "dijkstra",
    "double_sided_dijkstra",
]
W = TypeVar("W", bound=Weight)  # weight for a weighted graph
Node = TypeVar("Node", bound=BaseNode)


def bfs(
    start: Node | list[Node], reversed: bool = False
) -> Iterator[tuple[Node, Node, int]]:
    """
    Breadth-first search.

    Yields node, parent node, distance from start
    """
    if not isinstance(start, list):
        start = [start]

    # pyright assumes second argument is of type Literal[0] if not
    # specified, should be obvious ...
    queue: deque[tuple[Node, Node, int]] = deque((s, s, 0) for s in start)
    if start[0].has_unique:
        uniq = lambda n: n.unique()
    else:
        uniq = lambda n: n
    waiting = set(uniq(s) for s in start)

    while len(queue) > 0:
        node, parent, d = queue.popleft()
        yield node, parent, d
        for neighbor in node.get_neighbors(reverse=reversed):
            if uniq(neighbor) in waiting:
                continue

            queue.append((neighbor, node, d + 1))
            waiting.add(uniq(neighbor))


def dfs(
    start: Node | list[Node], reversed: bool = False
) -> Iterator[tuple[Node, Node]]:
    """Depth-first search"""
    if not isinstance(start, list):
        start = [start]

    stack = [(n, n) for n in start]
    visited = set()
    while len(stack) > 0:
        node, parent = stack.pop()
        if node in visited:
            continue
        yield node, parent
        visited.add(node)

        for neighbor in node.get_neighbors(reverse=reversed):
            if neighbor in visited:
                continue
            stack.append((neighbor, node))


def dijkstra(
    start: Node | list[Node],
    reversed: bool = False,
    start_weight: W = 0,  # pyright: ignore
) -> Iterator[tuple[Node, Node, W]]:
    """Dijkstra search algorithm for shortest path"""
    if not isinstance(start, list):
        start = [start]

    __counter = count()
    tiebreaker = lambda n: next(__counter)

    heap: list[tuple[W, int, Node, Node]] = [
        (start_weight, tiebreaker(s), s, s) for s in start
    ]
    heapq.heapify(heap)
    visited = set()
    while len(heap) > 0:
        d, _, node, parent = heapq.heappop(heap)
        if node in visited:
            continue
        yield node, parent, d
        visited.add(node)
        for neighbor, w in node.get_weighted_neighbors(reverse=reversed):
            if neighbor not in visited:
                heapq.heappush(heap, (d + w, tiebreaker(neighbor), neighbor, node))


def a_star(
    start: Node | list[Node],
    heuristic: Callable[[Node], W],
    reversed: bool = False,
    start_weight: W = 0,  # pyright: ignore
) -> Iterator[tuple[Node, Node, W]]:
    """A start search algorithm for shortest path"""
    if not isinstance(start, list):
        start = [start]

    __counter = count()
    tiebreaker = lambda n: next(__counter)

    heap: list[tuple[W, W, int, Node, Node]] = [
        (start_weight + heuristic(s), start_weight, tiebreaker(s), s, s) for s in start
    ]
    heapq.heapify(heap)
    visited = set()
    while len(heap) > 0:
        _, d, _, node, parent = heapq.heappop(heap)
        if node in visited:
            continue
        yield node, parent, d
        visited.add(node)
        for neighbor, w in node.get_weighted_neighbors(reverse=reversed):
            if neighbor in visited:
                continue
            tpl = (
                d + w + heuristic(neighbor),
                d + w,
                tiebreaker(neighbor),
                neighbor,
                node,
            )
            heapq.heappush(heap, tpl)


class WeightedTraversal(Protocol):
    @abstractmethod
    def __call__(
        self, start: Node | list[Node], reversed: bool, start_weight: W
    ) -> Iterator[tuple[Node, W]]:
        pass


def double_sided_dijkstra(start: Node, end: Node):
    visited_forward = dict()
    visited_backward = dict()

    if start.has_unique:
        uniq = lambda n: n.unique()
    else:
        uniq = lambda n: n
    visited_forward[uniq(start)] = 0
    visited_backward[uniq(end)] = 0

    if uniq(start) == uniq(end):
        return 0

    __counter = count()
    tiebreaker = lambda: next(__counter)
    heap_forward = [(0, tiebreaker(), start)]
    # heapq.heapify(heap_forward) # one-element
    heap_backward = [(0, tiebreaker(), end)]
    # heapq.heapify(heap_backward) # one-element

    visited = [visited_forward, visited_backward]
    heaps = [heap_forward, heap_backward]
    total_distance = inf

    while (len(heap_forward) > 0 and len(heap_backward) > 0) and heap_forward[0][
        0
    ] + heap_backward[0][0] < total_distance:
        side = 0 if heap_forward[0][0] < heap_backward[0][0] else 1
        d, _, node = heapq.heappop(heaps[side])
        if d > visited[side].get(uniq(node), inf):
            continue

        for neighbor, weight in node.get_weighted_neighbors(reverse=bool(side)):
            key_n = uniq(neighbor)
            if visited[side].get(key_n, inf) > d + weight:
                visited[side][key_n] = d + weight
                heapq.heappush(heaps[side], (d + weight, tiebreaker(), neighbor))
                if key_n in visited[1 - side]:
                    total_distance = min(
                        total_distance, visited[side][key_n] + visited[1 - side][key_n]
                    )

    return total_distance


def double_sided_astar(start: Node, end: Node, heuristic: Callable[[Node, bool], W]):
    visited_forward = dict()
    visited_backward = dict()

    if start.has_unique:
        uniq = lambda n: n.unique()
    else:
        uniq = lambda n: n
    visited_forward[uniq(start)] = 0
    visited_backward[uniq(end)] = 0

    if uniq(start) == uniq(end):
        return 0

    __counter = count()
    tiebreaker = lambda: next(__counter)
    heap_forward = [(heuristic(start, False), 0, tiebreaker(), start)]
    # heapq.heapify(heap_forward) # one-element
    heap_backward = [(heuristic(end, True), 0, tiebreaker(), end)]
    # heapq.heapify(heap_backward) # one-element

    visited = [visited_forward, visited_backward]
    heaps = [heap_forward, heap_backward]
    total_distance = inf

    while (len(heap_forward) > 0 and len(heap_backward) > 0) and max(
        heap_forward[0][0], heap_backward[0][0]
    ) < total_distance:
        side = 0 if heap_forward[0][0] < heap_backward[0][0] else 1
        _, d, _, node = heapq.heappop(heaps[side])
        if d > visited[side].get(uniq(node), inf):
            continue

        for neighbor, weight in node.get_weighted_neighbors(reverse=bool(side)):
            key_n = uniq(neighbor)
            if visited[side].get(key_n, inf) > d + weight:
                visited[side][key_n] = d + weight
                heapq.heappush(
                    heaps[side],
                    (
                        d + weight + heuristic(neighbor, bool(side)),
                        d + weight,
                        tiebreaker(),
                        neighbor,
                    ),
                )
                total_distance = min(
                    total_distance,
                    visited[side][key_n] + visited[1 - side].get(key_n, inf),
                )

    return total_distance
