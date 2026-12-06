from collections import defaultdict
import itertools
import math

adj_list = defaultdict(set)
with open("input") as f:
    for l in f.readlines():
        src, dst_str = l.strip().split("-")
        dst_list = list(map(int, dst_str.split(",")))

        for dst in dst_list:
            adj_list[int(src)].add(int(dst))
            adj_list[int(dst)].add(int(src))

WIDTH = HEIGHT = math.isqrt(len(adj_list))


def get_filled_neighbors(
    r: int, c: int, grid: list[list[int]]
) -> list[tuple[int, int]]:
    neighbors = []
    if r > 0 and grid[r - 1][c] != 0:
        neighbors.append((r - 1, c))
    if r < HEIGHT - 1 and grid[r + 1][c] != 0:
        neighbors.append((r + 1, c))
    if c > 0 and grid[r][c - 1] != 0:
        neighbors.append((r, c - 1))
    if c < WIDTH - 1 and grid[r][c + 1] != 0:
        neighbors.append((r, c + 1))
    return neighbors


def populate_grid() -> tuple[list[list[int]], dict[int, tuple[int, int]]]:
    grid = [[0] * WIDTH for _ in range(HEIGHT)]
    corner_ids = [k for k, v in adj_list.items() if len(v) == 2]
    grid_edge_ids = [k for k, v in adj_list.items() if len(v) == 3]
    inner_ids = [k for k, v in adj_list.items() if len(v) == 4]
    specific_tile_positions = {}

    # Fill out the grid, outer edges first, then inner tiles
    for r in range(HEIGHT):
        for c in range(WIDTH):
            if (r == 0 or r == HEIGHT - 1) and (c == 0 or c == WIDTH - 1):
                # Corner tile
                if r == 0 and c == 0:
                    grid[r][c] = corner_ids.pop()
                else:
                    neighbors = get_filled_neighbors(r, c, grid)
                    corners_adjacent_to_neighbors = set(
                        itertools.chain.from_iterable(
                            adj_list[grid[nr][nc]].intersection(corner_ids)
                            for nr, nc in neighbors
                        )
                    )

                    # For all but the first corner, get the corner tile that is adjacent
                    # to any filled neighbor tiles
                    grid[r][c] = corners_adjacent_to_neighbors.pop()
                    corner_ids.remove(grid[r][c])
            elif r == 0 or r == HEIGHT - 1 or c == 0 or c == WIDTH - 1:
                # Edge tile
                # Get the edge tiles that are adjacent to the left and top (if possible) tiles placed
                neighbors = get_filled_neighbors(r, c, grid)
                edge_tiles_adjacent_to_neighbors = set(
                    itertools.chain.from_iterable(
                        adj_list[grid[nr][nc]].intersection(grid_edge_ids)
                        for nr, nc in neighbors
                    )
                )

                grid[r][c] = edge_tiles_adjacent_to_neighbors.pop()
                grid_edge_ids.remove(grid[r][c])
            else:
                # Inner tile
                # There should only be one inner tile that is adjacent to both left and top tiles placed
                grid[r][c] = (
                    adj_list[grid[r - 1][c]]
                    .intersection(adj_list[grid[r][c - 1]])
                    .intersection(inner_ids)
                    .pop()
                )

                inner_ids.remove(grid[r][c])

            if grid[r][c] in (1, 2, 3, 2026):
                specific_tile_positions[grid[r][c]] = (r, c)

    return grid, specific_tile_positions


def part1() -> int:
    grid, _ = populate_grid()

    return grid[HEIGHT // 2][WIDTH // 2]


def part2() -> tuple[int, int]:
    grid, specific_tile_positions = populate_grid()

    # These are in (x, y), as opposed to (r, c) used everywhere else
    # ID 1: 47,30
    # ID 2: 29,59
    # ID 3: 56,35
    # Take the position delta between 1 and 2, compare that with the "ideal" delta we have above

    def get_direction_vector(
        src: tuple[int, int], dst: tuple[int, int]
    ) -> tuple[int, int]:
        return (max(-1, min(1, dst[0] - src[0])), max(-1, min(1, dst[1] - src[1])))

    def flip_grid_vertically_inplace(grid: list[list[int]]) -> list[list[int]]:
        grid[:] = grid[::-1]
        # Flip the specific tile positions vertically as well
        for tile_id in specific_tile_positions:
            r, c = specific_tile_positions[tile_id]
            specific_tile_positions[tile_id] = (HEIGHT - 1 - r, c)
        return grid

    def flip_grid_horizontally_inplace(grid: list[list[int]]) -> list[list[int]]:
        for row in grid:
            row[:] = row[::-1]
        # Flip the specific tile positions horizontally as well
        for tile_id in specific_tile_positions:
            r, c = specific_tile_positions[tile_id]
            specific_tile_positions[tile_id] = (r, WIDTH - 1 - c)
        return grid

    one_to_two_dir = get_direction_vector(
        specific_tile_positions[1], specific_tile_positions[2]
    )
    ideal_one_to_two_dir = get_direction_vector((30, 47), (59, 29))
    if one_to_two_dir != ideal_one_to_two_dir:
        if one_to_two_dir[0] != ideal_one_to_two_dir[0]:
            flip_grid_horizontally_inplace(grid)
        if one_to_two_dir[1] != ideal_one_to_two_dir[1]:
            flip_grid_vertically_inplace(grid)

    one_to_three_dir = get_direction_vector(
        specific_tile_positions[1], specific_tile_positions[3]
    )
    ideal_one_to_three_dir = get_direction_vector((30, 47), (35, 56))
    if one_to_three_dir != ideal_one_to_three_dir:
        if one_to_three_dir[0] != ideal_one_to_three_dir[0]:
            flip_grid_horizontally_inplace(grid)
        if one_to_three_dir[1] != ideal_one_to_three_dir[1]:
            flip_grid_vertically_inplace(grid)

    delta = (
        specific_tile_positions[2026][0] - specific_tile_positions[1][0],
        specific_tile_positions[2026][1] - specific_tile_positions[1][1],
    )

    # Add the coordinate-delta to 1s position and convert from (r, c) to (x, y)
    return (47 + delta[1], 30 + delta[0])


print(f"Part 1: {part1()}")
print(f"Part 2: {part2()}")
