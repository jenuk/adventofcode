from collections import Counter

from aoc_helper.utils import ExclusiveTimeIt, load_lines

timeit = ExclusiveTimeIt()

color_order = {
    "r": 0,
    "o": 1,
    "y": 2,
    "g": 3,
    "b": 4,
    "v": 5,
}


@timeit
def prepare_input(lines: list[str]) -> str:
    return lines[0].strip()


@timeit
def task1(instructions: str) -> int:
    # total distance is 6 * multiplied + reminder
    mult = 0
    remd = 0
    for inst in instructions:
        next_pos = color_order[inst]
        if remd >= next_pos:
            mult += 1
        remd = next_pos
    return 6 * mult + remd


@timeit
def task2(instructions: str) -> int:
    counter = Counter(instructions)
    color_stack = "r"
    unused_colors = set(counter.elements())
    unused_colors.discard("r")

    while len(unused_colors) > 0:
        max_distance = 0
        new_color = None
        prev_post = color_order[color_stack[-1]]
        for color in unused_colors:
            new_distance = color_order[color] - prev_post
            new_distance += 6 if new_distance <= 0 else 0
            if new_distance > max_distance:
                max_distance = new_distance
                new_color = color

        assert new_color is not None
        color_stack += new_color
        unused_colors.discard(new_color)

    new_instructions = ""
    for color in color_stack:
        new_instructions += counter[color] * color

    return task1(new_instructions)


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
