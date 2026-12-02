from collections import defaultdict

from aoc_helper.select import quickselect_full
from aoc_helper.utils import ExclusiveTimeIt, load_lines

timeit = ExclusiveTimeIt()


@timeit
def prepare_input(lines: list[str]) -> list[int]:
    return list(map(int, lines))


@timeit
def task1(ids) -> int:
    counter: dict[int, int] = defaultdict(int)
    for key in ids:
        counter[key] += 1
    sortable = [(c, k) for k, c in counter.items()]
    (_, a), (_, b), (_, c) = quickselect_full(sortable, len(counter) - 3)[-3:]
    return a * b * c


@timeit
def task2(ids) -> int:
    counter = defaultdict(int)
    for key in ids:
        counter[key] += 1
    sortable = [(c, k) for k, c in counter.items()]
    (_, a), (_, b), (_, c) = quickselect_full(sortable, 3)[:3]
    return a * b * c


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
