import numpy as np
import re

from aoc_helper.graph.base import ExplicitKeyNode
from aoc_helper.graph.traversal import bfs
from aoc_helper.graph.utils import topological_sort_subgraph
from aoc_helper.utils import ExclusiveTimeIt, load_lines

timeit = ExclusiveTimeIt()


@timeit
def prepare_input(lines: list[str]) -> list[str]:
    return lines


@timeit
def task1(lines: list[str]) -> str:
    graph = dict()
    p1 = re.compile(r"([A-Z]+) is at ([0-9]+),([0-9]+)")
    p2 = re.compile(r"([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)")
    p3 = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")
    connections = []
    for line in lines:
        if re_match := re.match(p1, line):
            new_node = ExplicitKeyNode(
                re_match.group(1),
                graph,
                (int(re_match.group(2)), int(re_match.group(3))),
            )
            graph[re_match.group(1)] = new_node
        elif re_match := re.match(p2, line):
            new_node = ExplicitKeyNode(
                re_match.group(1),
                graph,
                (int(re_match.group(2)), int(re_match.group(3))),
            )
            graph[re_match.group(1)] = new_node
            connections.append(re_match.group(4, 1))
        elif re_match := re.match(p3, line):
            new_node = ExplicitKeyNode(
                re_match.group(1),
                graph,
                None,
            )
            graph[re_match.group(1)] = new_node
            connections.append(re_match.group(2, 1))
            connections.append(re_match.group(3, 1))
        else:
            raise RuntimeError(f"Failed to parse '{line}'")
    for node_a, node_b in connections:
        if node_a not in graph:
            graph[node_a] = ExplicitKeyNode(node_a, graph, None)
        graph[node_a].add_arrow(node_b)

    relevant_nodes: list[ExplicitKeyNode] = []
    for node, _, _ in bfs(graph["SHOVEL"], reversed=True):
        relevant_nodes.append(node)
    node_positions = {}
    for node in topological_sort_subgraph(relevant_nodes):
        if len(node.incoming) == 0:
            node_positions[node.idx] = node.info
        elif len(node.incoming) == 1:
            parent = node.incoming[0][0]
            node_positions[node.idx] = (
                node_positions[parent][0] + node.info[0],
                node_positions[parent][1] + node.info[1],
            )
        elif len(node.incoming) == 2:
            parent1 = node.incoming[0][0]
            parent2 = node.incoming[1][0]
            node_positions[node.idx] = (
                (node_positions[parent1][0] + node_positions[parent2][0]) // 2,
                (node_positions[parent1][1] + node_positions[parent2][1]) // 2,
            )
        else:
            raise RuntimeError(f"Invalid node {node.idx}")
    return f"{node_positions['SHOVEL'][0]},{node_positions['SHOVEL'][1]}"


def get_full_graph(lines: list[str], target_node: str) -> set[str]:
    full_graph = dict()
    p1 = re.compile(r"([A-Z]+) is at ([0-9]+),([0-9]+)")
    p2 = re.compile(r"([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)")
    p3 = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")
    for line in lines:
        if re_match := re.match(p1, line):
            if re_match.group(1) not in full_graph:
                full_graph[re_match.group(1)] = ExplicitKeyNode(re_match.group(1), full_graph)
        elif re_match := re.match(p2, line):
            for sym in re_match.group(1, 4):
                if sym not in full_graph:
                    full_graph[sym] = ExplicitKeyNode(sym, full_graph)
            full_graph[re_match.group(1)].add_arrow(re_match.group(4))
            full_graph[re_match.group(4)].add_arrow(re_match.group(1))
        elif re_match := re.match(p3, line):
            for sym in re_match.group(1, 2, 3):
                if sym not in full_graph:
                    full_graph[sym] = ExplicitKeyNode(sym, full_graph)
            full_graph[re_match.group(1)].add_arrow(re_match.group(2))
            full_graph[re_match.group(1)].add_arrow(re_match.group(3))
            full_graph[re_match.group(2)].add_arrow(re_match.group(1))
            full_graph[re_match.group(3)].add_arrow(re_match.group(1))
        else:
            raise RuntimeError(f"Failed to parse '{line}'")

    actual_symbols = set()
    for node, _, _ in bfs(full_graph[target_node]):
        actual_symbols.add(node.idx)
    return actual_symbols



@timeit
def task2(lines: list[str]) -> str:
    target_symbols = get_full_graph(lines, "X")
    p1 = re.compile(r"([A-Z]+) is at ([0-9]+),([0-9]+)")
    p2 = re.compile(r"([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)")
    p3 = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")
    symbols = {}
    equations_x = []
    equations_y = []
    bias_x = []
    bias_y = []
    for line in lines:
        if line.split(" ", 1)[0] not in target_symbols:
            continue

        if re_match := re.match(p1, line):
            if re_match.group(1) not in symbols:
                symbols[re_match.group(1)] = len(symbols)
            symbol_idx = symbols[re_match.group(1)]
            equations_x.append(((symbol_idx, 1),))
            equations_y.append(((symbol_idx, 1),))
            bias_x.append(int(re_match.group(2)))
            bias_y.append(int(re_match.group(3)))
        elif re_match := re.match(p2, line):
            for sym in re_match.group(1, 4):
                if sym not in symbols:
                    symbols[sym] = len(symbols)
            symbol_idx = symbols[re_match.group(1)]
            parent_idx = symbols[re_match.group(4)]
            equations_x.append(((symbol_idx, 1), (parent_idx, -1)))
            equations_y.append(((symbol_idx, 1), (parent_idx, -1)))
            bias_x.append(int(re_match.group(2)))
            bias_y.append(int(re_match.group(3)))
        elif re_match := re.match(p3, line):
            for sym in re_match.group(1, 2, 3):
                if sym not in symbols:
                    symbols[sym] = len(symbols)
            symbol_idx = symbols[re_match.group(1)]
            parent_idx1 = symbols[re_match.group(2)]
            parent_idx2 = symbols[re_match.group(3)]
            equations_x.append(((symbol_idx, -2), (parent_idx1, 1), (parent_idx2, 1)))
            equations_y.append(((symbol_idx, -2), (parent_idx1, 1), (parent_idx2, 1)))
            bias_x.append(0)
            bias_y.append(0)
        else:
            raise RuntimeError(f"Failed to parse '{line}'")

    mat_x = np.zeros((len(equations_x), len(symbols)))
    bias_x_vec = np.array(bias_x)
    for eq_idx, eq in enumerate(equations_x):
        for symb, val in eq:
            mat_x[eq_idx, symb] = val

    B = np.linalg.pinv(mat_x)
    x_x = B[symbols["X"], :] @ bias_x

    mat_y = np.zeros((len(equations_y), len(symbols)))
    bias_y_vec = np.array(bias_y)
    for eq_idx, eq in enumerate(equations_y):
        for symb, val in eq:
            mat_y[eq_idx, symb] = val

    B = np.linalg.pinv(mat_y)
    x_y = B[symbols["X"], :] @ bias_y

    return f"{round(x_x.item())},{round(x_y.item())}"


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
