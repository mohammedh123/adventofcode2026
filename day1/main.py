import math
from collections import Counter
from operator import itemgetter

ids = []
with open("input") as f:
    ids = [int(x) for x in f]


def part1() -> None:
    return math.prod(map(itemgetter(0), Counter(ids).most_common(3)))


def part2() -> None:
    return math.prod(map(itemgetter(0), Counter(ids).most_common()[:-4:-1]))


print(f"Part 1: {part1()}")
print(f"Part 2: {part2()}")
