from collections import defaultdict

map = []
tree_locs = set()
tree_locs_by_row = defaultdict(list[tuple])
with open("input") as f:
    map = [l.strip() for l in f]

assert map
WIDTH = len(map[0])
HEIGHT = len(map)
for y in range(HEIGHT):
    for x in range(WIDTH):
        if map[y][x] == "#":
            tree_locs.add((x, y))
            tree_locs_by_row[y].append((x, y))


def count_axis_aligned_squares() -> int:
    res = 0
    for x, y in tree_locs:
        for nx, _ in tree_locs_by_row[y]:
            if nx <= x:
                continue

            dist = nx - x
            if (x, y + dist) in tree_locs and (x + dist, y + dist) in tree_locs:
                res += 1

    return res


def count_diagonal_squares() -> int:
    seen_squares = set()
    for x, y in tree_locs:
        for nx, ny in tree_locs:
            if (nx, ny) == (x, y):
                continue

            dy, dx = ny - y, nx - x
            # 2 possibilities:
            # - a perfect 45 degree rotation (dx == dy), so this point is the top
            # - this point is the top coordinate of the square (dx > 0 and dy > 0)
            if dx == dy:
                expected_coordinates = [
                    (x - dx, y + dx),
                    (x + dx, y + dx),
                    (x, y + dy + dy),
                ]
                if all(c in tree_locs for c in expected_coordinates):
                    seen_squares.add(tuple(sorted(((x, y), *expected_coordinates))))
            elif dx > 0 and dy > 0:
                expected_coordinates = [
                    (x + dx, y + dy),
                    (x - dy, y + dx),
                    (x + dx - dy, y + dy + dx),
                ]
                if all(c in tree_locs for c in expected_coordinates):
                    seen_squares.add(tuple(sorted(((x, y), *expected_coordinates))))

    return len(seen_squares)


def part1() -> int:
    return count_axis_aligned_squares()


def part2() -> int:
    return count_axis_aligned_squares() + count_diagonal_squares()


print(f"Part 1: {part1()}")
print(f"Part 2: {part2()}")
