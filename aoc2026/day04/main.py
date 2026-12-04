from itertools import cycle

from aoc_helper.utils import ExclusiveTimeIt, load_lines

timeit = ExclusiveTimeIt()


@timeit
def prepare_input(lines: list[str]) -> list[str]:
    return lines


@timeit
def task1(instructions: list[str]) -> int:
    total = 0
    for inst in instructions:
        for min_length in range(1, len(inst) + 1):
            code = list(inst[:min_length])
            for code_idx, target in zip(cycle(range(min_length)), inst):
                if target == "?":
                    continue
                elif code[code_idx] == "?":
                    code[code_idx] = target
                elif code[code_idx] != target:
                    break
            else:
                total += min_length
                break
    return total


@timeit
def task2(instructions: list[str]) -> int:
    return task1(["".join(instructions)])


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
