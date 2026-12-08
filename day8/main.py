from functools import cache
from math import sqrt

seed, pw_start, pw_length = "", 0, 0
with open("input") as f:
    seed = f.readline().split()[1].strip()
    pw_start = int(f.readline().split()[2].strip())
    pw_length = int(f.readline().split()[2].strip())


def algorithm(s: str, step: int) -> str:
    to_copy = s[step - 1 : 2 * step - 1]
    return s + to_copy[::-1]


def part1() -> str:
    step = 1
    pw = seed
    required_length = pw_start + pw_length
    while pw := algorithm(pw, step):
        step += 1
        if len(pw) >= required_length - 1:
            break

    return pw[pw_start - 1 : pw_start + pw_length - 1]


def get_step_from_index(seed: str, i: int) -> int:
    # Step boundaries are N + triangular_number(step) for step > 0
    # e.g. for a seed "abcde", the first x step boundaries would be:
    # n = length of seed
    #     [0, 5 {n}, 6 {n+1}, 8 {n+2}, ...]
    # aka [0, 5 + 0, 5 + 1, 5 + 2, ...]
    # That sequence is, with f(x) = x(x+1)/2,
    # [0, n + f(1), n + f(2), ...]
    # So solving for x in that equation gives us (using i as f(x)):
    # 0 = n^2 +n - 2(i-len(seed))
    # Using the quadratic equation:
    # n = floor((-1 + sqrt(1 + 8(i))/2)
    # Put it all together and you get...
    # (Throw in a +1 because that's how I'm using steps)

    if i < len(seed):
        return 0
    return int((-1 + sqrt(1 + 8 * (i - len(seed)))) / 2) + 1


def get_step_boundary_from_step(seed: str, i: int) -> int:
    if i == 0:
        return 0

    return len(seed) + ((i - 1) * i // 2)


def get_step_copy_start_index(step: int) -> int:
    assert step > 0
    return step - 1


@cache
def get_char_from_index(seed: str, i: int) -> str:
    if i < len(seed):
        return seed[i]
    else:
        step = get_step_from_index(seed, i)
        copy_offset = i - get_step_boundary_from_step(seed, step)
        # Invert the copy offset because of how they're copied
        # Example for my own sanity:
        # 0 1 2 3 4 5 6 7
        #   v v
        # a b c d e a c b
        #             ^ ^
        #   ^ ^       ^-- i step=2, copy_offset=0
        #     |---------- get_step_copy_start_index(2) + step - 1 - copy_offset =
        #                            1                 +   2  - 1 -     0 = 2
        # ...which points to the correct original index
        original_idx = get_step_copy_start_index(step) + step - 1 - copy_offset
        return get_char_from_index(seed, original_idx)


def part2() -> str:
    start = pw_start + 100000000000000
    letters = []
    for i in range(pw_length):
        letters.append(get_char_from_index(seed, start + i - 1))
    return "".join(letters)


assert get_char_from_index("abcde", 4) == "e"
assert get_char_from_index("abcde", 5) == "a"
assert get_char_from_index("abcde", 6) == "c"
assert get_char_from_index("abcde", 7) == "b"
assert get_char_from_index("abcde", 8) == "e"
assert get_char_from_index("abcde", 9) == "d"
assert get_char_from_index("abcde", 10) == "c"
assert get_char_from_index("abcde", 59) == "d"
assert get_char_from_index("abcde", 60) == "c"
print(f"Part 1: {part1()}")
print(f"Part 2: {part2()}")
