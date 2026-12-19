"""Core constants, NES palette, tile types, and physics parameters for World 1-1."""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Display & Grid (Authentic NES 256x240 logical resolution, 16x16 tiles)
# ---------------------------------------------------------------------------
TILE_SIZE = 16
SCREEN_TILES_W = 16
SCREEN_TILES_H = 15
NES_WIDTH = SCREEN_TILES_W * TILE_SIZE   # 256
NES_HEIGHT = SCREEN_TILES_H * TILE_SIZE  # 240
DEFAULT_SCALE = 3
WINDOW_WIDTH = NES_WIDTH * DEFAULT_SCALE    # 768
WINDOW_HEIGHT = NES_HEIGHT * DEFAULT_SCALE  # 720
FPS = 60
DT = 1.0 / FPS

WINDOW_TITLE = "SUPER MARIO BROS. - WORLD 1-1"

# ---------------------------------------------------------------------------
# NES Palette (RGB)
# ---------------------------------------------------------------------------
SKY_BLUE = (92, 148, 252)
BLACK = (0, 0, 0)
WHITE = (252, 252, 252)
CREAM = (252, 216, 168)

# Mario palettes
MARIO_RED = (216, 40, 0)
MARIO_BROWN = (136, 112, 0)
MARIO_SKIN = (252, 152, 56)

FIRE_WHITE = (252, 252, 252)
FIRE_RED = (216, 40, 0)
FIRE_ORANGE = (252, 152, 56)

# Brick & Ground (Overworld)
BRICK_ORANGE = (200, 76, 12)
BRICK_LIGHT = (252, 188, 176)
BRICK_DARK = (0, 0, 0)

# Brick & Ground (Underground)
UG_BLUE = (0, 112, 236)
UG_LIGHT = (104, 136, 252)
UG_DARK = (0, 0, 0)
UG_TEAL = (0, 128, 136)
UG_TEAL_LIGHT = (148, 224, 224)

# Question Block & Coin
GOLD_BRIGHT = (252, 152, 56)
GOLD_MID = (200, 76, 12)
GOLD_DARK = (136, 20, 0)
GOLD_SHINE = (252, 224, 168)
EMPTY_BLOCK_FILL = (200, 76, 12)
EMPTY_BLOCK_SHADE = (136, 20, 0)

# Pipes & Scenery Greens
PIPE_GREEN = (0, 168, 0)
PIPE_LIGHT = (128, 208, 16)
PIPE_DARK = (0, 80, 0)
HILL_GREEN = (0, 168, 0)
HILL_DARK = (0, 104, 0)
BUSH_GREEN = (128, 208, 16)
BUSH_DARK = (0, 168, 0)
CLOUD_WHITE = (252, 252, 252)
CLOUD_BLUE = (60, 188, 252)

# Enemies
GOOMBA_BROWN = (188, 76, 12)
GOOMBA_TAN = (252, 188, 176)
KOOPA_GREEN = (0, 168, 0)
KOOPA_LIGHT = (128, 208, 16)
KOOPA_YELLOW = (252, 188, 60)

# Castle & Flagpole
CASTLE_BRICK = (200, 76, 12)
CASTLE_LIGHT = (252, 188, 176)
POLE_GREEN = (128, 208, 16)
POLE_DARK = (0, 168, 0)
FLAG_WHITE = (252, 252, 252)
FLAG_GREEN = (0, 168, 0)

# HUD & Title
TITLE_BOX_BG = (200, 76, 12)
TITLE_BOX_BORDER = (252, 188, 176)
TITLE_TEXT_COLOR = (252, 216, 168)

# ---------------------------------------------------------------------------
# Tile Type Identifiers
# ---------------------------------------------------------------------------
TILE_EMPTY = 0
TILE_GROUND = 1
TILE_BRICK = 2
TILE_QUESTION = 3
TILE_USED = 4
TILE_HARD = 5          # Staircase / solid block
TILE_PIPE_TL = 6
TILE_PIPE_TR = 7
TILE_PIPE_BL = 8
TILE_PIPE_BR = 9
TILE_HIDDEN = 10       # Invisible until hit from below (e.g. 1-UP block)
TILE_UG_GROUND = 11
TILE_UG_BRICK = 12
TILE_PIPE_SIDE_TOP = 13     # Underground horizontal exit pipe
TILE_PIPE_SIDE_BOT = 14
TILE_PIPE_SIDE_BODY_T = 15
TILE_PIPE_SIDE_BODY_B = 16
TILE_FLAGPOLE_BASE = 17

SOLID_TILES = {
    TILE_GROUND,
    TILE_BRICK,
    TILE_QUESTION,
    TILE_USED,
    TILE_HARD,
    TILE_PIPE_TL,
    TILE_PIPE_TR,
    TILE_PIPE_BL,
    TILE_PIPE_BR,
    TILE_UG_GROUND,
    TILE_UG_BRICK,
    TILE_PIPE_SIDE_TOP,
    TILE_PIPE_SIDE_BOT,
    TILE_PIPE_SIDE_BODY_T,
    TILE_PIPE_SIDE_BODY_B,
    TILE_FLAGPOLE_BASE,
}

# Block Content Types (what pops out when hit from below)
CONTENT_NONE = "none"
CONTENT_COIN = "coin"
CONTENT_MULTI_COIN = "multi_coin"
CONTENT_MUSHROOM_OR_FLOWER = "powerup"
CONTENT_STAR = "star"
CONTENT_ONE_UP = "1up"

# ---------------------------------------------------------------------------
# Physics Parameters (in pixels per second / pixels per second^2 at NES 256x240)
# Tuned for crisp, authentic Super Mario Bros. feel
# ---------------------------------------------------------------------------
GRAVITY = 1080.0
GRAVITY_HOLD_JUMP = 500.0      # Lower gravity while jump key held & ascending
MAX_FALL_SPEED = 290.0

WALK_ACCEL = 380.0
RUN_ACCEL = 540.0
WALK_MAX_SPEED = 96.0
RUN_MAX_SPEED = 156.0
FRICTION = 420.0
SKID_DECEL = 780.0
AIR_ACCEL = 320.0

JUMP_VELOCITY_WALK = -268.0
JUMP_VELOCITY_RUN = -292.0
STOMP_BOUNCE_VEL = -185.0
STOMP_HIGH_BOUNCE_VEL = -250.0

GOOMBA_SPEED = 36.0
KOOPA_SPEED = 36.0
SHELL_SPEED = 185.0
MUSHROOM_SPEED = 56.0
STAR_SPEED = 78.0
STAR_BOUNCE_VEL = -195.0
FIREBALL_SPEED = 215.0
FIREBALL_BOUNCE_VEL = -145.0

# Gameplay timers
LEVEL_TIME_SECONDS = 400
TIME_TICK_SECONDS = 0.4        # NES Mario timer ticks ~2.5x per real second
HURRY_UP_TIME = 100
INVINCIBLE_DURATION = 2.0      # Post-damage iframes
STARMAN_DURATION = 11.0
TRANSFORM_DURATION = 0.65
STOMP_SQUISH_DURATION = 0.45
SHELL_WAKE_DURATION = 5.5

# Scoring
SCORE_COIN = 200
SCORE_BRICK = 50
SCORE_POWERUP = 1000
SCORE_STOMP_CHAIN = [100, 200, 400, 500, 800, 1000, 2000, 4000, 5000, 8000]
SCORE_SHELL_CHAIN = [500, 800, 1000, 2000, 4000, 5000, 8000]
SCORE_FIREBALL = 200
SCORE_TIME_BONUS_PER_SEC = 50

# Flagpole scoring bands (based on Mario's height on the pole)
FLAGPOLE_SCORES = [5000, 2000, 800, 400, 100]

# Game states
STATE_TITLE = "title"
STATE_STAGE_INTRO = "stage_intro"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_PIPE_ENTER = "pipe_enter"
STATE_PIPE_EXIT = "pipe_exit"
STATE_FLAGPOLE = "flagpole"
STATE_CASTLE_WALK = "castle_walk"
STATE_LEVEL_CLEAR = "level_clear"
STATE_DYING = "dying"
STATE_GAME_OVER = "game_over"
