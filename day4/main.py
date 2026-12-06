from collections import defaultdict
from itertools import batched

barcodes = []
with open("input") as f:
    barcodes = [l.strip() for l in f]


def get_minimum_required_instructions(barcode: str) -> int:
    # Try every possible length (1 to len(barcode)) substring
    # to catch it without evaluating said substring
    for sub_len in range(1, len(barcode) + 1):
        portions = list(batched(barcode, sub_len))

        # Gather all the chars required at each index, with early abort cases
        required_chars_by_idx = defaultdict(set)
        invalid_sub_len = False
        for portion in portions:
            for i in range(len(portion)):
                required_chars = required_chars_by_idx[i]
                required_chars.add(portion[i])

                if len(required_chars) > 2 or (
                    len(required_chars) == 2 and "?" not in required_chars
                ):
                    invalid_sub_len = True
                    break

            if invalid_sub_len:
                break

        if not invalid_sub_len:
            return sub_len

    return len(barcode)


def part1() -> int:
    return sum(map(get_minimum_required_instructions, barcodes))


def part2() -> int:
    return get_minimum_required_instructions("".join(barcodes))


print(f"Part 1: {part1()}")
print(f"Part 2: {part2()}")
