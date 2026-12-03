from collections import Counter

waypoints = ""
with open("input") as f:
    waypoints = f.readline().strip()

assert waypoints


def part1() -> int:
    cycle = "roygbv"
    idx = 0
    distance_travelled = 0

    for c in waypoints:
        idx = (idx + 1) % len(cycle)
        distance_travelled += 1
        while cycle[idx] != c:
            idx = (idx + 1) % len(cycle)
            distance_travelled += 1

    return distance_travelled


def part2() -> int:
    character_to_distance = [6, 1, 2, 3, 4, 5]
    cycle = "roygbv"
    cycle_idx = 0
    distance_travelled = 0

    remaining_chars = Counter(waypoints)
    while remaining_chars:
        # Offset the cycle to start at the current index, then zip it with the
        # character_to_distance list to create a mapping of characters to their distances
        letter_to_distance = dict(
            zip(
                cycle[cycle_idx:] + cycle[:cycle_idx],
                character_to_distance,
            )
        )
        best_candidate = max(remaining_chars, key=lambda c: letter_to_distance[c])
        num_best_remaining = remaining_chars[best_candidate]

        # The first instance of the best candidate takes the value from letter_to_distance,
        # the rest take the value of 6 (full circle)
        distance_travelled += (
            letter_to_distance[best_candidate] + (num_best_remaining - 1) * 6
        )

        del remaining_chars[best_candidate]

        # Shift the cycle index to the candidate that was just processed
        while cycle[cycle_idx] != best_candidate:
            cycle_idx = (cycle_idx + 1) % len(cycle)

    return distance_travelled


print(f"Part 1: {part1()}")
print(f"Part 2: {part2()}")
