from functools import partial

ids = []
with open("input") as f:
    buttons = [s[1:-1] for s in f.readline().strip().split()]


def append_button(current_value: int, val: int) -> int:
    return current_value * 10 + val


def multiply_button(current_value: int, val: int) -> int:
    return current_value * val


def divide_button(current_value: int, val: int) -> int:
    return current_value // val


def replace_button(current_value: int, from_val: int, to_val: int) -> int:
    return int(str(current_value).replace(str(from_val), str(to_val)))


def octal_button(current_value: int) -> int:
    return int(oct(current_value)[2:])


def backspace_button(current_value: int) -> int:
    return current_value // 10


button_funcs = []
for button_str in buttons:
    if len(button_str) == 1:
        button_funcs.append(partial(append_button, val=int(button_str)))
    elif button_str.startswith("*"):
        button_funcs.append(partial(multiply_button, val=int(button_str[1:])))
    elif button_str.startswith("/"):
        button_funcs.append(partial(divide_button, val=int(button_str[1:])))
    elif "->" in button_str:
        from_val, to_val = map(int, button_str.split("->"))
        button_funcs.append(partial(replace_button, from_val=from_val, to_val=to_val))
    elif button_str == "oct":
        button_funcs.append(octal_button)
    elif button_str == "bksp":
        button_funcs.append(backspace_button)
    else:
        raise ValueError(f"Unknown button: {button_str}")


def part1() -> int:
    dp = [set() for _ in range(4)]
    dp[0].add(0)

    for i in range(3):
        for current_value in dp[i]:
            for button_func in button_funcs:
                new_value = button_func(current_value)
                dp[i + 1].add(new_value)

    return sum(dp[3])


def part2() -> int:
    processed_numbers = set()

    numbers_to_process = [0]
    while numbers_to_process:
        current_value = numbers_to_process.pop()
        if current_value in processed_numbers:
            continue

        for button_func in button_funcs:
            new_value = button_func(current_value)
            if new_value <= 9999 and new_value not in processed_numbers:
                numbers_to_process.append(new_value)

        processed_numbers.add(current_value)

    return sum(processed_numbers)


assert append_button(0, 3) == 3
assert append_button(3, 3) == 33
assert multiply_button(0, 11) == 0
assert multiply_button(123, 11) == 1353
assert divide_button(118, 7) == 16
assert divide_button(16, 7) == 2
assert replace_button(101, 1, 8) == 808
assert replace_button(0, 0, 8) == 8
assert octal_button(123) == 173
assert octal_button(173) == 255
assert backspace_button(26) == 2
assert backspace_button(2) == 0
assert backspace_button(0) == 0

print(f"Part 1: {part1()}")
print(f"Part 2: {part2()}")
