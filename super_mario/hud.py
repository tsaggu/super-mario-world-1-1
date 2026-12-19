"""Authentic NES HUD, Title Screen, Stage Intro, Pause, Game Over, and Victory overlays."""

from __future__ import annotations

import pygame

from . import constants as C
from .sprites import SpriteLibrary


def draw_hud(
    surface: pygame.Surface,
    sprites: SpriteLibrary,
    score: int,
    coins: int,
    time_left: int,
    global_time: float,
    show_time: bool = True,
) -> None:
    """Render the iconic top status bar across the 256x240 logical screen."""
    font = sprites.font
    # Column 1: MARIO + 6-digit score
    font.render(surface, "MARIO", 24, 8, C.WHITE)
    font.render(surface, f"{score:06d}", 24, 16, C.WHITE)

    # Column 2: Animated coin + x00
    coin_idx = int(global_time * 6) % len(sprites.hud_coin)
    surface.blit(sprites.hud_coin[coin_idx], (88, 16))
    font.render(surface, f"×{coins:02d}", 96, 16, C.WHITE)

    # Column 3: WORLD 1-1
    font.render(surface, "WORLD", 144, 8, C.WHITE)
    font.render(surface, "1-1", 152, 16, C.WHITE)

    # Column 4: TIME
    font.render(surface, "TIME", 200, 8, C.WHITE)
    if show_time:
        t_color = C.GOLD_BRIGHT if (time_left <= C.HURRY_UP_TIME and int(global_time * 6) % 2 == 0) else C.WHITE
        font.render(surface, f"{max(0, time_left):03d}", 208, 16, t_color)


def draw_title_screen(
    surface: pygame.Surface,
    sprites: SpriteLibrary,
    high_score: int,
    global_time: float,
) -> None:
    """Render the iconic SMB1 title logo box & prompt over the opening scene."""
    font = sprites.font

    # Orange beveled title plaque
    box = pygame.Rect(40, 32, 176, 84)
    pygame.draw.rect(surface, C.BLACK, box.move(3, 3))
    pygame.draw.rect(surface, C.TITLE_BOX_BG, box)
    pygame.draw.line(surface, C.TITLE_BOX_BORDER, (box.left, box.top), (box.right - 1, box.top), 2)
    pygame.draw.line(surface, C.TITLE_BOX_BORDER, (box.left, box.top), (box.left, box.bottom - 1), 2)
    pygame.draw.line(surface, C.BLACK, (box.left, box.bottom - 1), (box.right - 1, box.bottom - 1), 2)
    pygame.draw.line(surface, C.BLACK, (box.right - 1, box.top), (box.right - 1, box.bottom - 1), 2)
    # Corner rivets
    for rx, ry in (
        (box.left + 4, box.top + 4),
        (box.right - 7, box.top + 4),
        (box.left + 4, box.bottom - 7),
        (box.right - 7, box.bottom - 7),
    ):
        pygame.draw.rect(surface, C.TITLE_BOX_BORDER, (rx, ry, 3, 3))
        pygame.draw.rect(surface, C.BLACK, (rx + 1, ry + 1, 2, 2))

    # Big pixel title text
    font.render(surface, "SUPER", 128, 44, C.TITLE_TEXT_COLOR, scale=2, shadow=C.BLACK, align="center")
    font.render(surface, "MARIO", 128, 66, C.TITLE_TEXT_COLOR, scale=2, shadow=C.BLACK, align="center")
    font.render(surface, "BROS.", 128, 88, C.TITLE_TEXT_COLOR, scale=2, shadow=C.BLACK, align="center")

    font.render(surface, "WORLD 1-1 EDITION", 128, 120, C.GOLD_SHINE, shadow=C.BLACK, align="center")

    # Menu cursor + 1 PLAYER GAME
    surface.blit(sprites.mushroom, (62, 132))
    font.render(surface, "1 PLAYER GAME", 84, 136, C.WHITE, shadow=C.BLACK)
    font.render(surface, f"TOP- {high_score:06d}", 84, 148, C.WHITE, shadow=C.BLACK)

    # Blinking Start prompt
    if int(global_time * 3) % 2 == 0:
        font.render(surface, "PRESS ENTER TO START", 128, 166, C.GOLD_SHINE, shadow=C.BLACK, align="center")

    font.render(surface, "MOVE:ARROWS  JUMP:SPACE", 128, 180, C.WHITE, shadow=C.BLACK, align="center")


def draw_stage_intro(
    surface: pygame.Surface,
    sprites: SpriteLibrary,
    lives: int,
    score: int,
    coins: int,
    global_time: float,
) -> None:
    """Classic black intermission card: WORLD 1-1, Mario x Lives."""
    surface.fill(C.BLACK)
    draw_hud(surface, sprites, score, coins, C.LEVEL_TIME_SECONDS, global_time, show_time=False)
    font = sprites.font
    font.render(surface, "WORLD 1-1", 128, 88, C.WHITE, align="center")
    mario_icon = sprites.get_mario("small", "normal", True, "idle")
    surface.blit(mario_icon, (96, 110))
    font.render(surface, f"×  {lives}", 120, 114, C.WHITE)


def draw_pause_overlay(surface: pygame.Surface, sprites: SpriteLibrary, muted: bool) -> None:
    overlay = pygame.Surface((C.NES_WIDTH, C.NES_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    surface.blit(overlay, (0, 0))
    font = sprites.font
    font.render(surface, "PAUSED", 128, 72, C.GOLD_SHINE, scale=2, shadow=C.BLACK, align="center")
    font.render(surface, "ARROWS / WASD : MOVE", 128, 108, C.WHITE, align="center")
    font.render(surface, "SPACE / Z / W : JUMP", 128, 120, C.WHITE, align="center")
    font.render(surface, "SHIFT / X : RUN & FIRE", 128, 132, C.WHITE, align="center")
    font.render(surface, "DOWN ON PIPE 4: SECRET", 128, 144, C.GOLD_SHINE, align="center")
    mute_label = "M : SOUND OFF" if muted else "M : SOUND ON"
    font.render(surface, mute_label, 128, 160, C.WHITE, align="center")
    font.render(surface, "R : RESTART  P : RESUME", 128, 176, C.CREAM, align="center")


def draw_game_over(
    surface: pygame.Surface,
    sprites: SpriteLibrary,
    score: int,
    coins: int,
    global_time: float,
) -> None:
    surface.fill(C.BLACK)
    draw_hud(surface, sprites, score, coins, 0, global_time, show_time=False)
    font = sprites.font
    font.render(surface, "GAME OVER", 128, 104, C.WHITE, scale=2, align="center")
    font.render(surface, f"FINAL SCORE {score:06d}", 128, 136, C.GOLD_SHINE, align="center")
    if int(global_time * 3) % 2 == 0:
        font.render(surface, "PRESS ENTER TO RETRY", 128, 160, C.WHITE, align="center")


def draw_level_clear_banner(
    surface: pygame.Surface,
    sprites: SpriteLibrary,
    score: int,
    coins: int,
    global_time: float,
) -> None:
    box = pygame.Rect(32, 48, 192, 92)
    pygame.draw.rect(surface, C.BLACK, box.move(2, 2))
    pygame.draw.rect(surface, (16, 24, 64), box)
    pygame.draw.rect(surface, C.GOLD_SHINE, box, 2)
    font = sprites.font
    font.render(surface, "COURSE CLEAR!", 128, 60, C.GOLD_SHINE, shadow=C.BLACK, align="center")
    font.render(surface, "WORLD 1-1 COMPLETE", 128, 76, C.WHITE, align="center")
    font.render(surface, f"SCORE: {score:06d}", 128, 96, C.CREAM, align="center")
    font.render(surface, f"COINS: {coins:02d}", 128, 108, C.CREAM, align="center")
    if int(global_time * 3) % 2 == 0:
        font.render(surface, "ENTER: PLAY AGAIN", 128, 124, C.GOLD_BRIGHT, align="center")
