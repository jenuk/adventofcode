import itertools
from collections.abc import Hashable, Iterator
from enum import Enum
from typing import Self, TypeVar

from aoc_helper import term_colors
from aoc_helper.graph import BaseNode, bfs
from aoc_helper.graph.base import BaseNode, Weight
from aoc_helper.graph.traversal import a_star
from aoc_helper.grid import ExplicitNode, Grid
from aoc_helper.utils import ExclusiveTimeIt, load_lines

W = TypeVar("W", bound=Weight)  # weight for a weighted graph
Node = TypeVar("Node", bound=BaseNode)
timeit = ExclusiveTimeIt()


class Cell(Enum):
    empty = "."
    crystal = "#"
    robot = "@"
    shelter = "S"

    def __str__(self) -> str:
        if self is Cell.empty:
            return "░"
        elif self is Cell.crystal:
            return "█"
        elif self is Cell.shelter:
            return "╳"
        else:
            return "@"


class RobotState(BaseNode):
    has_unique = True

    def __init__(
        self,
        region: Grid[Cell],
        graph: list[ExplicitNode],
        robot_positions: frozenset[tuple[int, int]],
    ):
        self.region = region
        self.graph = graph
        self.robot_positions = robot_positions

    def unique(self) -> Hashable:
        return self.robot_positions

    def get_neighbors(self, reverse: bool = False) -> Iterator[Self]:
        for robot_idx, robot_pos in enumerate(self.robot_positions):
            for next_node in self.graph[
                robot_pos[0] * self.region.m + robot_pos[1]
            ].get_neighbors():
                if next_node.info in self.robot_positions:
                    continue
                new_positions = (self.robot_positions - {robot_pos}) | {next_node.info}
                yield type(self)(self.region, self.graph, new_positions)

    def all_sheltered(self) -> bool:
        for robot_pos in self.robot_positions:
            if self.region[robot_pos] is not Cell.shelter:
                return False
        return True


class BroadcastRobotState(BaseNode[int]):
    has_unique = True

    def __init__(
        self,
        region: Grid[Cell],
        graph: list[ExplicitNode],
        robot_positions: tuple[tuple[int, int], ...],
        targets: tuple[tuple[int, int], ...],
        starts: tuple[tuple[int, int], ...],
        distances: Grid[int] | None = None,
    ):
        self.region = region
        self.graph = graph
        self.robot_positions = robot_positions
        self.targets = targets
        self.starts = starts
        self.distances = distances

    def unique(self) -> Hashable:
        return self.robot_positions

    def get_weighted_neighbors(
        self, reverse: bool = False
    ) -> Iterator[tuple[Self, int]]:
        all_new = set()
        for dx, dy in [[1, 0], [-1, 0], [0, 1], [0, -1]]:
            if reverse:
                options = []
                for x, y in self.robot_positions:
                    options.append([])
                    if (
                        self.region.get(x - dx, y - dy, Cell.crystal)
                        is not Cell.crystal
                    ):
                        options[-1].append((x - dx, y - dy))
                    if self.region.get(x + dx, y + dy, Cell.crystal) is Cell.crystal:
                        options[-1].append((x, y))

                all_new = itertools.product(*options)
            else:
                all_new = [
                    tuple(
                        (x, y)
                        if self.region.get(x + dx, y + dy, Cell.crystal) is Cell.crystal
                        else (x + dx, y + dy)
                        for x, y in self.robot_positions
                    )
                ]
            for new_positions in all_new:
                if self.robot_positions != new_positions:
                    yield (
                        type(self)(
                            self.region,
                            self.graph,
                            new_positions,
                            self.targets,
                            self.starts,
                            self.distances,
                        ),
                        1,
                    )

    def all_sheltered(self) -> bool:
        return all(
            ri == ti and rj == tj
            for (ri, rj), (ti, tj) in zip(self.robot_positions, self.targets)
        )

    def heuristic(self, reverse: bool = False) -> int:
        if reverse:
            return max(
                abs(ti - ri) + abs(tj - rj)
                for (ri, rj), (ti, tj) in zip(self.robot_positions, self.starts)
            )
        elif self.distances is not None:
            return max(self.distances[*r] for r in self.robot_positions)
        else:
            return max(
                abs(ti - ri) + abs(tj - rj)
                for (ri, rj), (ti, tj) in zip(self.robot_positions, self.targets)
            )


@timeit
def prepare_input(lines: list[str]) -> list[Grid[Cell]]:
    result = []
    start_idx = 0
    while start_idx < len(lines):
        end_idx = start_idx
        while end_idx < len(lines) and lines[end_idx] != "":
            end_idx += 1
        region = Grid(
            end_idx - start_idx,
            len(lines[start_idx]),
            fn=lambda i, j: Cell(lines[i + start_idx][j]),
        )
        result.append(region)
        start_idx = end_idx + 1
    return result


def print_map(region: Grid[Cell], graph: list[ExplicitNode], distances: Grid[int] | None = None):
    colors = [
        term_colors.RED,
        term_colors.GREEN,
        term_colors.YELLOW,
        term_colors.BLUE,
        term_colors.MAGENTA,
        term_colors.CYAN,
    ]
    result = ""
    if distances is None:
        width = 1
    else:
        width = max(len(str(x)) for _, _, x in distances) + 1
    for i in range(region.n):
        for j in range(region.m):
            c = region[i, j]
            node = graph[i * region.m + j]
            if hasattr(node, "region_idx"):
                result += colors[node.region_idx % len(colors)]
            else:
                result += term_colors.RESET
            if c is Cell.empty and distances is not None:
                result += f"{distances[i, j]:>{width-1}} "
            else:
                result += str(c) * width
        result += "\n"
    print(result + term_colors.RESET)


@timeit
def task1(regions: list[Grid[Cell]]) -> int:
    result = 1
    for region_idx, region in enumerate(regions):
        robots_start = {}
        for i, j, cell in region:
            if cell is Cell.robot:
                robots_start[(i, j)] = None

        region_graph = region.to_graph(
            diagonal=False,
            is_connected=lambda i1, j1, i2, j2: (
                (region[i1, j1] is not Cell.crystal)
                and (region[i2, j2] is not Cell.crystal)
            ),
        )

        sub_robots = []
        for i, j in robots_start:
            if robots_start[i, j] is not None:
                continue
            region_idx = len(sub_robots)
            sub_robots.append([])
            for node, _, _ in bfs(region_graph[i * region.m + j]):
                node.region_idx = region_idx
                if region[node.info] is Cell.robot:
                    robots_start[node.info] = region_idx
                    sub_robots[-1].append(node.info)
        print_map(region, region_graph)

        total_steps = 0
        for sub_robots_part in sub_robots:
            for node, _, dist in bfs(
                RobotState(region, region_graph, frozenset(sub_robots_part))
            ):
                if node.all_sheltered():
                    total_steps += dist
                    break
            else:
                raise RuntimeError("Did not find a path")

        result *= total_steps

    return result


@timeit
def task2(regions: list[Grid[Cell]]) -> int:
    result = 1
    for region_idx, region in enumerate(regions):
        import time
        t0 = time.perf_counter()
        robots_start = {}
        for i, j, cell in region:
            if cell is Cell.robot:
                robots_start[(i, j)] = None

        region_graph = region.to_graph(
            diagonal=False,
            is_connected=lambda i1, j1, i2, j2: (
                (region[i1, j1] is not Cell.crystal)
                and (region[i2, j2] is not Cell.crystal)
            ),
        )

        subregion_idx = 0
        targets = tuple()
        for i, j in robots_start:
            if robots_start[i, j] is not None:
                continue

            for node, _, _ in bfs(region_graph[i * region.m + j]):
                node.region_idx = subregion_idx
                if region[node.info] is Cell.shelter:
                    targets += (node.info,)
            subregion_idx += 1

        distances = Grid(region.n, region.m, fn=lambda *_: 0)
        for target in targets:
            for node, _, dist in bfs(
                RobotState(region, region_graph, frozenset((target,)))
            ):
                distances[*next(iter(node.robot_positions))] = dist

        total_steps = 0
        for node, _, dist in a_star(
            start=BroadcastRobotState(
                region,
                region_graph,
                tuple(robots_start),
                targets,
                tuple(robots_start),
                distances=distances,
            ),
            heuristic=lambda n: n.heuristic(),
        ):
            if node.all_sheltered():
                total_steps += dist
                break
        else:
            raise RuntimeError("Did not find a path")
        print(f"Total steps for {region_idx}: {total_steps} in {time.perf_counter() - t0}")

        result *= total_steps

    return result


def main(fn: str):
    lines = load_lines(fn)
    inp = prepare_input(lines)

    total_p1 = task1(inp)
    total_p2 = task2(inp)

    print(f"Task 1: {total_p1}")
    print(f"Task 2: {total_p2}")


if __name__ == "__main__":
    from fire import Fire

    Fire(main)
