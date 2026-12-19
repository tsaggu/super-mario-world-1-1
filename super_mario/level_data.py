"""Authentic tile-by-tile World 1-1 overworld and secret underground bonus room.

Grid coordinates:
- Width: 212 tiles (overworld), 16 tiles (underground bonus room)
- Height: 15 tiles (rows 0..14; ground sits at rows 13 and 14)
- Tile size: 16x16 logical NES pixels
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from . import constants as C


@dataclass
class BlockMeta:
    """Interactive metadata for ?, brick, and hidden blocks."""

    content: str = C.CONTENT_NONE
    remaining_hits: int = 1
    bump_timer: float = 0.0  # > 0 while animating upward bounce


@dataclass
class EnemySpawn:
    kind: str  # "goomba" or "koopa"
    tile_x: int
    tile_y: int


@dataclass
class SceneryItem:
    kind: str  # "hill_large", "hill_small", "bush_1", "bush_2", "bush_3", "cloud_1", "cloud_2", "cloud_3"
    x: int     # pixel x
    y: int     # pixel y (top-left)


@dataclass
class WarpPipe:
    entry_col: int        # Left column of pipe top (or horizontal pipe entry col)
    entry_row: int        # Row of pipe top / entry
    direction: str        # "down" (vertical pipe) or "right" (horizontal pipe)
    target_zone: str      # "underground" or "overworld"
    exit_x: float         # Destination pixel x
    exit_y: float         # Destination pixel y
    exit_from_pipe: bool  # True if Mario rises up out of an exit pipe


@dataclass
class LevelZone:
    """Represents a playable map zone (Overworld 1-1 or Underground Bonus Room)."""

    name: str
    width: int
    height: int
    bg_color: Tuple[int, int, int]
    bgm_track: str
    tiles: List[List[int]]
    blocks: Dict[Tuple[int, int], BlockMeta] = field(default_factory=dict)
    floating_coins: List[Tuple[int, int]] = field(default_factory=list)
    enemy_spawns: List[EnemySpawn] = field(default_factory=list)
    scenery: List[SceneryItem] = field(default_factory=list)
    warps: List[WarpPipe] = field(default_factory=list)
    flagpole_col: Optional[int] = None
    castle_col: Optional[int] = None
    checkpoint_x: float = 81 * C.TILE_SIZE  # Classic midpoint respawn (~col 81)

    @property
    def pixel_width(self) -> int:
        return self.width * C.TILE_SIZE

    @property
    def pixel_height(self) -> int:
        return self.height * C.TILE_SIZE

    def get_tile(self, col: int, row: int) -> int:
        if 0 <= row < self.height and 0 <= col < self.width:
            return self.tiles[row][col]
        return C.TILE_EMPTY

    def set_tile(self, col: int, row: int, tile_id: int) -> None:
        if 0 <= row < self.height and 0 <= col < self.width:
            self.tiles[row][col] = tile_id

    def is_solid(self, col: int, row: int) -> bool:
        if col < 0:
            return True
        if row < 0:
            return False
        if row >= self.height or col >= self.width:
            return False
        return self.tiles[row][col] in C.SOLID_TILES

    def get_bump_offset(self, col: int, row: int) -> int:
        meta = self.blocks.get((col, row))
        if meta is None or meta.bump_timer <= 0.0:
            return 0
        # Parabolic bounce up 6px over 0.16s
        t = meta.bump_timer / 0.16
        return -int(round(6.0 * 4.0 * t * (1.0 - t)))

    def update_bounces(self, dt: float) -> None:
        for meta in self.blocks.values():
            if meta.bump_timer > 0.0:
                meta.bump_timer = max(0.0, meta.bump_timer - dt)


def _add_pipe(grid: List[List[int]], col: int, top_row: int, ground_row: int = 13) -> None:
    """Place a 2-tile-wide vertical pipe from top_row down to ground_row - 1."""
    grid[top_row][col] = C.TILE_PIPE_TL
    grid[top_row][col + 1] = C.TILE_PIPE_TR
    for r in range(top_row + 1, ground_row):
        grid[r][col] = C.TILE_PIPE_BL
        grid[r][col + 1] = C.TILE_PIPE_BR


def _set_block(
    grid: List[List[int]],
    blocks: Dict[Tuple[int, int], BlockMeta],
    col: int,
    row: int,
    tile_id: int,
    content: str = C.CONTENT_NONE,
    hits: int = 1,
) -> None:
    grid[row][col] = tile_id
    if tile_id in (C.TILE_QUESTION, C.TILE_BRICK, C.TILE_HIDDEN):
        blocks[(col, row)] = BlockMeta(content=content, remaining_hits=hits)


def build_world_1_1() -> LevelZone:
    """Construct the authentic Super Mario Bros. World 1-1 overworld."""
    width = 212
    height = C.SCREEN_TILES_H  # 15
    grid = [[C.TILE_EMPTY for _ in range(width)] for _ in range(height)]
    blocks: Dict[Tuple[int, int], BlockMeta] = {}

    # 1. Ground rows (13 and 14) with the 3 authentic pits
    pits = {69, 70, 86, 87, 88, 153, 154}
    for col in range(width):
        if col not in pits:
            grid[13][col] = C.TILE_GROUND
            grid[14][col] = C.TILE_GROUND

    # 2. Opening block clusters (cols 16..24)
    _set_block(grid, blocks, 16, 9, C.TILE_QUESTION, C.CONTENT_COIN)
    _set_block(grid, blocks, 20, 9, C.TILE_BRICK)
    _set_block(grid, blocks, 21, 9, C.TILE_QUESTION, C.CONTENT_MUSHROOM_OR_FLOWER)
    _set_block(grid, blocks, 22, 9, C.TILE_BRICK)
    _set_block(grid, blocks, 23, 9, C.TILE_QUESTION, C.CONTENT_COIN)
    _set_block(grid, blocks, 24, 9, C.TILE_BRICK)
    _set_block(grid, blocks, 22, 5, C.TILE_QUESTION, C.CONTENT_COIN)

    # 3. Four iconic escalating pipes (Pipe #4 at col 57 leads to underground room!)
    _add_pipe(grid, 28, 11)  # 2 tiles tall
    _add_pipe(grid, 38, 10)  # 3 tiles tall
    _add_pipe(grid, 46, 9)   # 4 tiles tall
    _add_pipe(grid, 57, 9)   # 4 tiles tall (ENTERABLE WARP PIPE)

    # 4. Hidden 1-UP Green Mushroom block (col 64, row 8)
    _set_block(grid, blocks, 64, 8, C.TILE_HIDDEN, C.CONTENT_ONE_UP)

    # 5. Post-pit-1 brick & powerup cluster + high brick skywalk (cols 77..87)
    _set_block(grid, blocks, 77, 9, C.TILE_BRICK)
    _set_block(grid, blocks, 78, 9, C.TILE_QUESTION, C.CONTENT_MUSHROOM_OR_FLOWER)
    _set_block(grid, blocks, 79, 9, C.TILE_BRICK)
    for c in range(80, 88):
        _set_block(grid, blocks, c, 5, C.TILE_BRICK)

    # 6. Post-pit-2 bricks, 10-coin block & Starman block (cols 91..101)
    for c in range(91, 94):
        _set_block(grid, blocks, c, 5, C.TILE_BRICK)
    _set_block(grid, blocks, 94, 5, C.TILE_QUESTION, C.CONTENT_COIN)
    _set_block(grid, blocks, 94, 9, C.TILE_BRICK, C.CONTENT_MULTI_COIN, hits=10)

    _set_block(grid, blocks, 100, 9, C.TILE_BRICK)
    _set_block(grid, blocks, 101, 9, C.TILE_BRICK, C.CONTENT_STAR)

    # 7. Question block triangle & Koopa area (cols 106..112)
    _set_block(grid, blocks, 106, 9, C.TILE_QUESTION, C.CONTENT_COIN)
    _set_block(grid, blocks, 109, 9, C.TILE_QUESTION, C.CONTENT_COIN)
    _set_block(grid, blocks, 109, 5, C.TILE_QUESTION, C.CONTENT_MUSHROOM_OR_FLOWER)
    _set_block(grid, blocks, 112, 9, C.TILE_QUESTION, C.CONTENT_COIN)

    # 8. Mid-level brick formations (cols 118..131)
    _set_block(grid, blocks, 118, 9, C.TILE_BRICK)
    for c in range(121, 124):
        _set_block(grid, blocks, c, 5, C.TILE_BRICK)

    _set_block(grid, blocks, 128, 5, C.TILE_BRICK)
    _set_block(grid, blocks, 129, 5, C.TILE_QUESTION, C.CONTENT_COIN)
    _set_block(grid, blocks, 130, 5, C.TILE_QUESTION, C.CONTENT_COIN)
    _set_block(grid, blocks, 131, 5, C.TILE_BRICK)
    _set_block(grid, blocks, 129, 9, C.TILE_BRICK)
    _set_block(grid, blocks, 130, 9, C.TILE_BRICK)

    # 9. First symmetrical staircase (cols 134..143)
    for step in range(4):
        for r in range(12 - step, 13):
            grid[r][134 + step] = C.TILE_HARD
    for step in range(4):
        for r in range(12 - (3 - step), 13):
            grid[r][140 + step] = C.TILE_HARD

    # 10. Second staircase over Pit #3 (cols 148..158)
    for step in range(4):
        for r in range(12 - step, 13):
            grid[r][148 + step] = C.TILE_HARD
    for r in range(9, 13):
        grid[r][152] = C.TILE_HARD  # 2-wide top before the pit
    for step in range(4):
        for r in range(12 - (3 - step), 13):
            grid[r][155 + step] = C.TILE_HARD

    # 11. Exit pipe from underground room (col 163), brick row, and final pipe (col 179)
    _add_pipe(grid, 163, 11)
    _set_block(grid, blocks, 168, 9, C.TILE_BRICK)
    _set_block(grid, blocks, 169, 9, C.TILE_BRICK)
    _set_block(grid, blocks, 170, 9, C.TILE_QUESTION, C.CONTENT_COIN)
    _set_block(grid, blocks, 171, 9, C.TILE_BRICK)
    _add_pipe(grid, 179, 11)

    # 12. Iconic 8-step grand finale staircase (cols 181..189)
    for step in range(8):
        for r in range(12 - step, 13):
            grid[r][181 + step] = C.TILE_HARD
    for r in range(5, 13):
        grid[r][189] = C.TILE_HARD  # 2-wide top platform for the big flagpole leap!

    # 13. Flagpole base block at col 198, row 12
    grid[12][198] = C.TILE_FLAGPOLE_BASE

    # 14. Classic World 1-1 Enemy Placements
    enemies = [
        EnemySpawn("goomba", 22, 12),
        EnemySpawn("goomba", 40, 12),
        EnemySpawn("goomba", 51, 12),
        EnemySpawn("goomba", 53, 12),
        EnemySpawn("goomba", 80, 4),   # On high brick platform
        EnemySpawn("goomba", 82, 4),
        EnemySpawn("goomba", 97, 12),
        EnemySpawn("goomba", 99, 12),
        EnemySpawn("koopa", 107, 12),  # Iconic green Koopa Troopa
        EnemySpawn("goomba", 114, 12),
        EnemySpawn("goomba", 116, 12),
        EnemySpawn("goomba", 124, 12),
        EnemySpawn("goomba", 126, 12),
        EnemySpawn("goomba", 128, 12),
        EnemySpawn("goomba", 130, 12),
        EnemySpawn("goomba", 174, 12),
        EnemySpawn("goomba", 176, 12),
    ]

    # 15. Repeating NES Background Scenery (48-tile pattern cycle)
    scenery: List[SceneryItem] = []
    ground_y = 13 * C.TILE_SIZE
    for cycle in range(5):
        base = cycle * 48
        if base < width - 14:
            scenery.append(SceneryItem("hill_large", (base + 0) * 16, ground_y - 32))
            scenery.append(SceneryItem("bush_3", (base + 11) * 16, ground_y - 16))
            scenery.append(SceneryItem("hill_small", (base + 16) * 16, ground_y - 16))
            scenery.append(SceneryItem("bush_1", (base + 23) * 16, ground_y - 16))
            scenery.append(SceneryItem("bush_2", (base + 41) * 16, ground_y - 16))

            scenery.append(SceneryItem("cloud_1", (base + 8) * 16, 3 * 16))
            scenery.append(SceneryItem("cloud_1", (base + 19) * 16, 2 * 16))
            scenery.append(SceneryItem("cloud_3", (base + 27) * 16, 3 * 16))
            scenery.append(SceneryItem("cloud_2", (base + 36) * 16, 2 * 16))

    # 16. Pipe Warp #4 (col 57 -> underground coin room)
    warps = [
        WarpPipe(
            entry_col=57,
            entry_row=9,
            direction="down",
            target_zone="underground",
            exit_x=2 * C.TILE_SIZE,
            exit_y=2 * C.TILE_SIZE,
            exit_from_pipe=False,
        )
    ]

    return LevelZone(
        name="overworld",
        width=width,
        height=height,
        bg_color=C.SKY_BLUE,
        bgm_track="overworld",
        tiles=grid,
        blocks=blocks,
        enemy_spawns=enemies,
        scenery=scenery,
        warps=warps,
        flagpole_col=198,
        castle_col=202,
    )


def build_underground_bonus() -> LevelZone:
    """Construct the iconic World 1-1 secret underground bonus coin room."""
    width = C.SCREEN_TILES_W   # 16
    height = C.SCREEN_TILES_H  # 15
    grid = [[C.TILE_EMPTY for _ in range(width)] for _ in range(height)]

    # Floor (rows 13..14)
    for c in range(width):
        grid[13][c] = C.TILE_UG_GROUND
        grid[14][c] = C.TILE_UG_GROUND

    # Left brick wall (col 0)
    for r in range(2, 13):
        grid[r][0] = C.TILE_UG_BRICK

    # Ceiling bricks (cols 4..10, row 2)
    for c in range(4, 11):
        grid[2][c] = C.TILE_UG_BRICK

    # Central coin platform (cols 4..10, rows 10..12)
    for r in range(10, 13):
        for c in range(4, 11):
            grid[r][c] = C.TILE_UG_BRICK

    # Right vertical pipe column (cols 14..15, rows 2..12) + horizontal exit pipe (cols 13..14, rows 11..12)
    for r in range(2, 11):
        grid[r][15] = C.TILE_PIPE_BR
        grid[r][14] = C.TILE_PIPE_BL
    grid[11][13] = C.TILE_PIPE_SIDE_TOP
    grid[12][13] = C.TILE_PIPE_SIDE_BOT
    grid[11][14] = C.TILE_PIPE_SIDE_BODY_T
    grid[12][14] = C.TILE_PIPE_SIDE_BODY_B
    grid[11][15] = C.TILE_PIPE_BR
    grid[12][15] = C.TILE_PIPE_BR

    # 19 iconic floating coins (5 on row 5, 7 on row 7, 7 on row 9)
    coins: List[Tuple[int, int]] = []
    for c in range(5, 10):
        coins.append((c, 5))
    for c in range(4, 11):
        coins.append((c, 7))
    for c in range(4, 11):
        coins.append((c, 9))

    # Horizontal pipe warps back up out of Pipe #5 (col 163) in the Overworld!
    warps = [
        WarpPipe(
            entry_col=13,
            entry_row=11,
            direction="right",
            target_zone="overworld",
            exit_x=163 * C.TILE_SIZE + 8,
            exit_y=11 * C.TILE_SIZE,
            exit_from_pipe=True,
        )
    ]

    return LevelZone(
        name="underground",
        width=width,
        height=height,
        bg_color=C.BLACK,
        bgm_track="underground",
        tiles=grid,
        floating_coins=coins,
        warps=warps,
    )
