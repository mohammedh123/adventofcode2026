import enum
import sys
from collections import defaultdict, deque
from itertools import chain


class Direction(enum.Enum):
    UP = (-1, 0)
    DOWN = (1, 0)
    LEFT = (0, -1)
    RIGHT = (0, 1)

    @property
    def offset(self) -> tuple[int, int]:
        return self.value


UP, DOWN, LEFT, RIGHT = Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT

OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}

TILE_DIRECTIONS: dict[str, frozenset[Direction]] = {
    "|": frozenset({UP, DOWN}),
    "-": frozenset({LEFT, RIGHT}),
    "F": frozenset({DOWN, RIGHT}),
    "7": frozenset({DOWN, LEFT}),
    "L": frozenset({UP, RIGHT}),
    "J": frozenset({UP, LEFT}),
}
DIRECTIONS_TILE = {dirs: tile for tile, dirs in TILE_DIRECTIONS.items()}

_ORDERED_TILE_DIRECTIONS = {
    tile: tuple(d for d in Direction if d in dirs) for tile, dirs in TILE_DIRECTIONS.items()
}


base_print_time = {
    ".": 0,
    "#": 0,
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


class Grid:
    def __init__(self, grid_str: str) -> None:
        grid = [list(l.strip()) for l in grid_str.splitlines()]
        self.HEIGHT = len(grid)
        self.WIDTH = len(grid[0])

        self.cells_by_tile = defaultdict(set)
        for r in range(self.HEIGHT):
            for c in range(self.WIDTH):
                self.cells_by_tile[grid[r][c]].add((r, c))

        self._grid = grid

    def __getitem__(self, r: int) -> list[str]:
        return self._grid[r]

    def in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < self.HEIGHT and 0 <= c < self.WIDTH

    def get_neighbors(self, r: int, c: int) -> list[tuple[int, int]]:
        neighbors = []
        for d in Direction:
            nr, nc = r + d.offset[0], c + d.offset[1]
            if self.in_bounds(nr, nc):
                neighbors.append((nr, nc))
        return neighbors

    def get_empty_neighbors(self, r: int, c: int) -> list[tuple[int, int]]:
        return [(n, m) for n, m in self.get_neighbors(r, c) if self[n][m] == "."]

    def get_available_connections(self, r: int, c: int) -> tuple[set[Direction], set[Direction]]:
        available = set()
        traced = set()
        for d in Direction:
            nr, nc = r + d.offset[0], c + d.offset[1]
            if not self.in_bounds(nr, nc):
                continue
            tile = self[nr][nc]
            if tile == ".":
                available.add(d)
            elif OPPOSITE[d] in TILE_DIRECTIONS.get(tile, ()):
                available.add(d)
                traced.add(d)
        return available, traced

    def get_potential_traces(self, r: int, c: int) -> list[str]:
        available, traced = self.get_available_connections(r, c)
        if len(available) <= 1:
            return []
        if len(available) == 2:
            return [DIRECTIONS_TILE[frozenset(available)]]
        # 3 or 4 available
        if len(traced) == 1:
            (t,) = traced
            return [
                DIRECTIONS_TILE[frozenset({t, o})] for o in Direction if o in available and o != t
            ]
        if len(traced) == 2:
            return [DIRECTIONS_TILE[frozenset(traced)]]

        # No traced neighbors, or an invalid state (3+ traced): nothing to try.
        return []

    def get_print_time_of_tile(self, r: int, c: int) -> int:
        return base_print_time[self[r][c]] * (1 + r + 1000 * c)

    def is_stranded(self, r: int, c: int) -> bool:
        available, traced = self.get_available_connections(r, c)
        return len(available) < 2 or len(traced) >= 3

    def update(self, r: int, c: int, new_tile: str) -> None:
        old_tile = self[r][c]
        self.cells_by_tile[old_tile].discard((r, c))
        self[r][c] = new_tile
        self.cells_by_tile[new_tile].add((r, c))

    def score(self) -> int:
        total_time = 0
        for r in range(self.HEIGHT):
            for c in range(self.WIDTH):
                total_time += grid.get_print_time_of_tile(r, c)
        return total_time


def part1(grid: Grid) -> int:
    queue = deque(
        [
            (0, 0),
            (grid.HEIGHT - 1, 0),
            (0, grid.WIDTH - 1),
            (grid.HEIGHT - 1, grid.WIDTH - 1),
        ]
    )
    queue.extend(chain.from_iterable(grid.cells_by_tile.values()))
    visited = set()

    while queue:
        r, c = queue.popleft()

        if (r, c) in visited:
            continue

        if grid[r][c] == ".":
            new_tile = None
            available, traced = grid.get_available_connections(r, c)
            if len(available) == 2:
                new_tile = DIRECTIONS_TILE[frozenset(available)]
            if len(available) in (3, 4) and len(traced) == 2:
                new_tile = DIRECTIONS_TILE[frozenset(traced)]

            if new_tile:
                grid.update(r, c, new_tile)
                queue.extend(grid.get_empty_neighbors(r, c))
                visited.add((r, c))
        else:
            queue.extend(grid.get_empty_neighbors(r, c))
            visited.add((r, c))

    return grid.score()


def part2(grid: Grid) -> int:
    # Please send help
    sys.setrecursionlimit(10_000)

    # Get the start/end of every existing segment on the grid
    # to avoid flood filling the entire chain every iteration
    start_to_end = {}
    seen = set()
    for tile in TILE_DIRECTIONS:
        for r, c in grid.cells_by_tile[tile]:
            if (r, c) in seen:
                continue

            current_segment = []
            ends = []
            queue = [(r, c)]
            seen.add((r, c))
            while queue:
                cr, cc = queue.pop()
                current_segment.append((cr, cc))
                for d in _ORDERED_TILE_DIRECTIONS[grid[cr][cc]]:
                    nr, nc = cr + d.value[0], cc + d.value[1]
                    connects = grid.in_bounds(nr, nc) and OPPOSITE[d] in TILE_DIRECTIONS.get(
                        grid[nr][nc], ()
                    )
                    if not connects:
                        ends.append(((nr, nc), d))
                    elif (nr, nc) not in seen:
                        seen.add((nr, nc))
                        queue.append((nr, nc))

            if len(ends) == 2:
                start_to_end[ends[0]] = ends[1]
                start_to_end[ends[1]] = ends[0]

    start = next(iter(start_to_end.keys()))
    segment_links = defaultdict(list)
    for (a, _), (b, _) in start_to_end.items():
        segment_links[a].append(b)

    def all_damaged_traces_reachable(from_cell):
        seen = {from_cell}
        stack = [from_cell]
        while stack:
            r, c = stack.pop()
            for nr, nc in grid.get_empty_neighbors(r, c) + segment_links[(r, c)]:
                if (nr, nc) not in seen and grid.in_bounds(nr, nc) and grid[nr][nc] == ".":
                    seen.add((nr, nc))
                    stack.append((nr, nc))
        return grid.cells_by_tile["."] <= seen

    def dfs(head):
        (r, c), incoming = head
        traces = grid.get_potential_traces(r, c)
        old_tile = grid[r][c]
        for trace in traces:
            grid.update(r, c, trace)

            # If after placing this new trace, any surrounding damaged traces
            # have < 2 possible connections, then this cannot possibly be the solution
            neighbors = grid.get_empty_neighbors(r, c)
            if any(grid.is_stranded(nr, nc) for nr, nc in neighbors):
                continue

            exit_dir = next(d for d in _ORDERED_TILE_DIRECTIONS[trace] if d != OPPOSITE[incoming])
            dr, dc = exit_dir.offset
            nr, nc = r + dr, c + dc

            if grid[nr][nc] == ".":
                new_head = ((nr, nc), exit_dir)
            else:
                # Reached another segment, 'merge' the segments and treat
                # the merged head as the new head
                new_head = start_to_end[((r, c), OPPOSITE[exit_dir])]

            if new_head == start:
                if len(grid.cells_by_tile["."]) == 0:
                    return True
                else:
                    continue

            # On my input, I ran into "islands" of damaged traces which caused
            # infinite looping; detect these damaged trace islands and exit if found
            if not all_damaged_traces_reachable(new_head[0]):
                continue

            if dfs(new_head):
                return True

        grid.update(r, c, old_tile)

        return False

    dfs(start)

    return grid.score()


if __name__ == "__main__":
    with open("input") as f:
        grid = Grid(f.read())

    print(f"Part 1: {part1(grid)}")
    print(f"Part 2: {part2(grid)}")
