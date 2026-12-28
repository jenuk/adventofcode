import math

from aoc_helper.utils import ExclusiveTimeIt, load_lines

timeit = ExclusiveTimeIt()


@timeit
def prepare_input(lines: list[str]) -> tuple[str, int, int]:
    seed = lines[0].split(" ")[-1]
    start = int(lines[1].split(" ")[-1])
    length = int(lines[2].split(" ")[-1])
    return seed, start, length


def len_after_step(seed_len: int, step: int) -> int:
    return seed_len + (step * (step + 1)) // 2


def required_steps(seed_len, target_length: int) -> int:
    # seed_len + (step * (step + 1)) // 2 >= target_length
    # (step * (step + 1)) // 2 >= target_length - seed_len
    # step² + step - 2*(target_length - seed_len) >= 0
    # step >= -1/2 + sqrt(1/4 + 2*(target_length - seed_len))
    return math.ceil(math.sqrt(0.25 + 2 * (target_length - seed_len)) - 0.5)


def undo_step(seed_len: int, position: int) -> int:
    if position <= seed_len:
        return position
    step_idx = required_steps(seed_len, position)
    step_end = len_after_step(seed_len, step_idx)
    substep = step_end - position
    new_position = step_idx + substep
    return new_position


@timeit
def task1(seed: str, start: int, length: int) -> str:
    key_positions = [start + x for x in range(length)]
    for key_idx in range(length):
        while key_positions[key_idx] > len(seed):
            key_positions[key_idx] = undo_step(len(seed), key_positions[key_idx])
    return "".join(seed[x - 1] for x in key_positions)


@timeit
def task2(seed: str, start: int, length: int) -> str:
    start += 100000000000000
    key_positions = [start + x for x in range(length)]
    for key_idx in range(length):
        while key_positions[key_idx] > len(seed):
            key_positions[key_idx] = undo_step(len(seed), key_positions[key_idx])
    return "".join(seed[x - 1] for x in key_positions)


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
