from itertools import cycle

from aoc_helper.utils import ExclusiveTimeIt, load_lines
from aoc_helper.graph.base import BaseNode

timeit = ExclusiveTimeIt()

class Button:
    def __init__(self, button: str):
        self.orig = button
        self.val = 0
        self.val2 = 0
        if button == "oct":
            self.act = self.oct
        elif button == "bksp":
            self.act = self.bksp
        elif button[0] == "*":
            self.act = self.mult
            self.val = int(button[1:])
        elif button[0] == "/":
            self.act = self.div
            self.val = int(button[1:])
        elif "->" in button:
            self.act = self.replace
            a, b = button.split("->")
            self.val = int(a)
            self.val2 = int(b)
        else:
            self.act = self.append
            self.val = int(button)

    def __call__(self, num: int) -> int:
        res = self.act(num)
        if res > 9999:
            return num
        return res

    def oct(self, num: int) -> int:
        res = 0
        mult = 1
        while num > 0:
            num, rem = num // 8, num % 8
            res += rem * mult
            mult *= 10
        return res

    def bksp(self, num: int) -> int:
        return num // 10

    def mult(self, num: int) -> int:
        return num * self.val

    def div(self, num: int) -> int:
        return num // self.val

    def replace(self, num: int) -> int:
        res = 0
        mult = 1
        while num > 0 or mult == 1:
            num, rem = num // 10, num % 10
            rem = self.val2 if rem == self.val else rem
            res += mult * rem
            mult *= 10
        return res

    def append(self, num: int) -> int:
        return num * 10 + self.val


@timeit
def prepare_input(lines: list[str]) -> list[Button]:
    buttons = [Button(b.strip("[]")) for b in lines[0].split(" ")]
    return buttons


@timeit
def task1(buttons: list[Button]) -> int:
    total = 0
    all_numbers = [{0}]
    for k in range(1, 4):
        all_numbers.append(set())
        for num in all_numbers[k-1]:
            for button in buttons:
                all_numbers[-1].add(button(num))
    flattened = set()
    for subset in all_numbers:
        flattened |= subset
    return sum(flattened)


@timeit
def task2(buttons: list[Button]) -> int:
    increasing = True
    all_numbers = {0}
    queue = [0]
    while len(queue) > 0:
        num = queue.pop()
        for button in buttons:
            new = button(num)
            if new not in all_numbers:
                all_numbers.add(new)
                queue.append(new)
    return sum(all_numbers)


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
