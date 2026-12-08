from collections import defaultdict
from dataclasses import dataclass
from functools import cache
import enum
import re
from z3 import Int, Solver, sat, Real

REG_LOCATION = re.compile(r"(\w+) is at (\d+),(\d+)")
REG_LOCATION_DELTA = re.compile(r"(\w+) is ([\-\+]\d+),([\-\+]\d+) from (\w+)")
REG_LOCATION_BETWEEN = re.compile(r"(\w+) is between (\w+) and (\w+)")


class LocDefinitionType(enum.IntEnum):
    COORDS = 1
    DELTA = 2
    BETWEEN = 3


@dataclass(frozen=True)
class LocationByCoordinates:
    name: str
    x: int
    y: int


@dataclass(frozen=True)
class LocationByDelta:
    name: str
    dx: int
    dy: int
    source: str


@dataclass(frozen=True)
class LocationByBetween:
    name: str
    a: str
    b: str


location_definitions = defaultdict(set)
with open("input") as f:
    for l in f:
        l = l.strip()

        if match := REG_LOCATION.match(l):
            loc, x, y = match.groups()
            location_definitions[loc].add(LocationByCoordinates(loc, int(x), int(y)))
        elif match := REG_LOCATION_DELTA.match(l):
            loc, dx, dy, src = match.groups()
            location_definitions[loc].add(LocationByDelta(loc, int(dx), int(dy), src))
        elif match := REG_LOCATION_BETWEEN.match(l):
            loc, a, b = match.groups()
            location_definitions[loc].add(LocationByBetween(loc, a, b))


@cache
def resolve_location(loc: str) -> tuple[int, int]:
    for definition in location_definitions[loc]:
        match definition:
            case LocationByCoordinates(_, x, y):
                return (x, y)
            case LocationByDelta(_, dx, dy, src):
                sx, sy = resolve_location(src)
                return (sx + dx, sy + dy)
            case LocationByBetween(_, a, b):
                (ax, ay), (bx, by) = resolve_location(a), resolve_location(b)
                return ax + (bx - ax) // 2, ay + (by - ay) // 2

    return (-1, -1)


def part1() -> tuple[int, int]:
    return resolve_location("SHOVEL")


def part2() -> tuple[int, int]:
    variable_names = {}

    def get_variable_names(s: str):
        if s not in variable_names:
            variable_names[s] = (Real(f"{s}__x"), Real(f"{s}__y"))
        return variable_names[s]

    s = Solver()
    for loc, definitions in location_definitions.items():
        for definition in definitions:
            lx, ly = get_variable_names(loc)
            match definition:
                case LocationByCoordinates(_, x, y):
                    s.add(lx == x)
                    s.add(ly == y)
                case LocationByDelta(_, dx, dy, src):
                    sx, sy = get_variable_names(src)
                    s.add(lx == sx + dx)
                    s.add(ly == sy + dy)
                case LocationByBetween(_, a, b):
                    (ax, ay), (bx, by) = get_variable_names(a), get_variable_names(b)
                    s.add(2 * lx == ax + bx)
                    s.add(2 * ly == ay + by)

    if s.check() == sat:
        model = s.model()
        xx, xy = get_variable_names("X")
        return model[xx].as_long(), model[xy].as_long()
    return (-1, -1)


print(f"Part 1: {part1()}")
print(f"Part 2: {part2()}")
