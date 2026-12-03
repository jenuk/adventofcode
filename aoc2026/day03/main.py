from aoc_helper.grid import Grid
from aoc_helper.utils import ExclusiveTimeIt, load_lines

timeit = ExclusiveTimeIt()


@timeit
def prepare_input(lines: list[str]) -> tuple[Grid[bool], list[tuple[int, int]]]:
    n = len(lines)
    m = len(lines[0])
    grid = Grid(n, m, fn=lambda i, j: lines[i][j] == "#")
    trees = [(i, j) for i, j, val in grid if val]
    return grid, trees


@timeit
def task1(grid: Grid[bool], trees: list[tuple[int, int]]) -> int:
    count = 0
    for tree_idx, (i, j) in enumerate(trees):
        for i2, j2 in trees[tree_idx + 1 :]:
            if i2 != i:
                break
            d = j2 - j
            if i + d < grid.n and grid[i + d, j] and grid[i + d, j + d]:
                count += 1
    return count


@timeit
def task2(grid: Grid[bool], trees: list[tuple[int, int]]) -> int:
    count = 0
    for tree_idx, (i, j) in enumerate(trees):
        for i2, j2 in trees[tree_idx + 1 :]:
            if j2 <= j:
                continue

            da, db = (i2 - i, j2 - j)
            i3, j3 = i + db, j - da
            i4, j4 = i2 + db, j2 - da
            if grid.get(i4, j4, False) and grid.get(i3, j3, False):
                count += 1
    return count


def main(fn: str):
    lines = load_lines(fn)
    inp = prepare_input(lines)

    total_p1 = task1(*inp)
    total_p2 = task2(*inp)

    print(f"Task 1: {total_p1}")
    print(f"Task 2: {total_p2}")


if __name__ == "__main__":
    from fire import Fire

    Fire(main)
