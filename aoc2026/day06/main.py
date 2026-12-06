from collections import deque

from aoc_helper.graph import ExplicitKeyNode
from aoc_helper.utils import ExclusiveTimeIt, load_lines
from aoc_helper import term_colors as tc

timeit = ExclusiveTimeIt()


@timeit
def prepare_input(lines: list[str]) -> list[tuple[int, int]]:
    connections = []
    for line in lines:
        start, ends = line.split("-")
        for end in ends.split(","):
            connections.append((int(start), int(end)))
    return connections


def viz(graph: dict[int, ExplicitKeyNode], midpoint: tuple[int, int] | None = None):
    max_x = max(n.info[0] for n in graph.values() if n.info is not None)
    max_y = max(n.info[1] for n in graph.values() if n.info is not None)
    full_graph = [[None for _ in range(max_y + 1)] for _ in range(max_x + 1)]
    unfound = []
    for node in graph.values():
        if node.info is None:
            unfound.append(f"{node.idx}: {node.outgoing_set}")
        else:
            full_graph[node.info[0]][node.info[1]] = node.idx

    num_digits = max(len(str(i)) for i in graph)
    print()
    for line in full_graph:
        row = ""
        for element in line:
            if element is None:
                row += " " * (num_digits - 1) + "x "
            else:
                colored = False
                if element in {1, 2, 3, 2026}:
                    colored = True
                    row += tc.RED
                elif graph[element].info == midpoint:
                    colored = True
                    row += tc.YELLOW
                row += f"{element:>{num_digits}} "
                if colored:
                    row += tc.RESET
        print(row)
    print()
    # print("\n".join(unfound))


def convert_to_graph(
    lines: list[tuple[int, int]],
    stop_at_midpoint: bool = False,
    stop_by_idx: set[int] | None = None,
) -> tuple[dict[int, ExplicitKeyNode[int, int]], tuple[int, int]]:
    graph: dict[int, ExplicitKeyNode[int, int]] = {}
    for a, b in lines:
        if a not in graph:
            graph[a] = ExplicitKeyNode(a, graph, None)
        if b not in graph:
            graph[b] = ExplicitKeyNode(b, graph, None)
        graph[a].add_arrow(b)
        graph[b].add_arrow(a)

    corners = [n for n in graph.values() if len(n.outgoing) == 2]
    bottom_left = corners[0]
    bottom_left.info = (0, 0)
    right, top = tuple(bottom_left.get_neighbors())
    stack = [(bottom_left, right, (1, 0))]
    while len(stack) > 0:
        parent, node, dir = stack.pop()
        node.info = (parent.info[0] + dir[0], parent.info[1] + dir[1])

        for n in node.get_neighbors():
            if n.info is not None:
                continue
            if len(n.outgoing_set) == 2:
                n.info = (node.info[0] + dir[0], node.info[1] + dir[1])
                nn = next(nn for nn in n.get_neighbors() if nn != node)
                stack.append((n, nn, (-dir[1], dir[0])))
            elif len(n.outgoing_set) == 3 and n.info is None:
                stack.append((node, n, dir))

    max_x = max(n.info[0] for n in corners)
    max_y = max(n.info[1] for n in corners)
    mid_point = ((max_x + 1) // 2, (max_y + 1) // 2)

    start_idx = next(iter(top.outgoing_set & right.outgoing_set - {bottom_left.idx}))
    queue = deque([(graph[start_idx], [top, right])])
    while len(queue) > 0:
        node, fixed_neighbors = queue.popleft()
        if node.info is not None:
            continue

        a, b, *_ = fixed_neighbors
        if a.info[0] != b.info[0] and a.info[1] != b.info[1]:
            # a--n
            # |  |
            # c--b
            # find c and assign n
            # c is always available and assigned based on our choice of traversal
            d = (a.info[0] - b.info[0], a.info[1] - b.info[1])
            opt1 = (b.info[0] + d[0], b.info[1])
            opt2 = (b.info[0], b.info[1] + d[1])
            c_idx = next(iter((a.outgoing_set & b.outgoing_set) - {node.idx}))
            c = graph[c_idx]
            if c.info == opt1:
                node.info = opt2
            elif c.info == opt2:
                node.info = opt1
            else:
                print(
                    f"Found unexpected layout of nodes {a.idx}, {b.idx}, "
                    f"{c.idx}, and {node.idx}"
                )
        else:
            # a--n--b
            node.info = ((a.info[0] + b.info[0]) // 2, (a.info[1] + b.info[1]) // 2)

        if stop_at_midpoint and node.info == mid_point:
            return graph, mid_point
        if stop_by_idx is not None and node.idx in stop_by_idx:
            stop_by_idx.remove(node.idx)
            if len(stop_by_idx) == 0:
                return graph, mid_point

        for n in node.get_neighbors():
            if n.info is not None:
                continue
            fix_n = [nn for nn in n.get_neighbors() if nn.info is not None]
            if len(fix_n) >= 2:
                queue.append((n, fix_n))

    return graph, mid_point


@timeit
def task1(lines: list[tuple[int, int]]) -> int:
    graph, mid_point = convert_to_graph(lines, stop_at_midpoint=True)
    mid = next(n for n in graph.values() if n.info == mid_point)

    return mid.idx


def coordinate_transform(
    mirror: bool, rotations: int, translate_x: int = 0, translate_y: int = 0
):
    def apply_transform(x: int, y: int) -> tuple[int, int]:
        if mirror:
            x, y = y, x
        for _ in range(rotations):
            x, y = y, -x
        return x + translate_x, y + translate_y

    return apply_transform


@timeit
def task2(lines: list[tuple[int, int]]) -> str:
    fixed_coordinates = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35),
    }
    graph, midpoint = convert_to_graph(lines, stop_by_idx={1, 2, 3, 2026})
    viz(graph, midpoint)

    for mirror in [True, False]:
        for rotations in [0, 1, 2, 3]:
            cx, cy = coordinate_transform(mirror, rotations)(*graph[1].info)
            dx, dy = fixed_coordinates[1][0] - cx, fixed_coordinates[1][1] - cy
            transform = coordinate_transform(mirror, rotations, dx, dy)
            for idx, coord in fixed_coordinates.items():
                if coord != transform(*graph[idx].info):
                    break
            else:
                return ",".join(map(str, transform(*graph[2026].info)))

    raise RuntimeError("Did not find a solution to rotate properly")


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
