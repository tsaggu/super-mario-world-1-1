"""Game entities: Mario, Goomba, Koopa Troopa, Power-ups, Fireballs, and VFX."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple
import math
import pygame

from . import constants as C
from .level_data import LevelZone
from .sprites import SpriteLibrary


def _tiles_in_rect(rect: pygame.Rect) -> Tuple[int, int, int, int]:
    left = rect.left // C.TILE_SIZE
    right = (rect.right - 1) // C.TILE_SIZE
    top = rect.top // C.TILE_SIZE
    bottom = (rect.bottom - 1) // C.TILE_SIZE
    return left, right, top, bottom


class Player:
    """Mario with Small, Super, Fire, and Starman states and NES physics."""

    WIDTH = 12
    SMALL_HEIGHT = 15
    SUPER_HEIGHT = 28
    CROUCH_HEIGHT = 16

    def __init__(self, x: float, y: float) -> None:
        self.x: float = x
        self.y: float = y
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.facing_right: bool = True
        self.on_ground: bool = False
        self.crouching: bool = False
        self.skidding: bool = False

        # Power state: "small", "super", "fire"
        self.state: str = "small"
        self.invincible_timer: float = 0.0
        self.star_timer: float = 0.0
        self.transform_timer: float = 0.0
        self.transform_from: str = "small"

        # Responsive jump polish
        self.coyote_timer: float = 0.0
        self.jump_buffer: float = 0.0
        self.jump_held: bool = False
        self.stomp_combo: int = 0

        # Animation
        self.walk_anim: float = 0.0
        self.throw_anim: float = 0.0

        # Death / Flagpole / Pipe flags
        self.dead: bool = False
        self.visible: bool = True

    @property
    def is_big(self) -> bool:
        return self.state in ("super", "fire")

    @property
    def height(self) -> int:
        if not self.is_big:
            return self.SMALL_HEIGHT
        if self.crouching:
            return self.CROUCH_HEIGHT
        return self.SUPER_HEIGHT

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), self.WIDTH, self.height)

    def set_bottom(self, bottom_y: float) -> None:
        self.y = bottom_y - self.height

    def power_up(self, kind: str) -> bool:
        """Apply mushroom/flower/star. Returns True if Mario changed size/power."""
        if kind == "star":
            self.star_timer = C.STARMAN_DURATION
            return False
        if kind == "mushroom":
            if self.state == "small":
                bottom = self.y + self.height
                self.transform_from = "small"
                self.state = "super"
                self.crouching = False
                self.y = bottom - self.height
                self.transform_timer = C.TRANSFORM_DURATION
                return True
            return False
        if kind == "flower":
            if self.state == "small":
                bottom = self.y + self.height
                self.transform_from = "small"
                self.state = "super"
                self.crouching = False
                self.y = bottom - self.height
                self.transform_timer = C.TRANSFORM_DURATION
                return True
            if self.state == "super":
                self.transform_from = "super"
                self.state = "fire"
                self.transform_timer = C.TRANSFORM_DURATION * 0.7
                return True
            return False
        return False

    def take_damage(self) -> str:
        """Handle enemy collision. Returns 'none', 'shrink', or 'die'."""
        if self.invincible_timer > 0.0 or self.star_timer > 0.0 or self.dead:
            return "none"
        if self.is_big:
            bottom = self.y + self.height
            self.transform_from = self.state
            self.state = "small"
            self.crouching = False
            self.y = bottom - self.height
            self.invincible_timer = C.INVINCIBLE_DURATION
            self.transform_timer = C.TRANSFORM_DURATION * 0.65
            return "shrink"
        self.dead = True
        self.vx = 0.0
        self.vy = -265.0
        return "die"

    def update(
        self,
        dt: float,
        zone: LevelZone,
        camera_x: float,
        move_left: bool,
        move_right: bool,
        hold_down: bool,
        hold_run: bool,
        jump_pressed: bool,
        hold_jump: bool,
    ) -> List[Tuple[int, int]]:
        """Advance Mario physics by one tick. Returns list of bumped block coords."""
        bumped_blocks: List[Tuple[int, int]] = []

        if self.invincible_timer > 0.0:
            self.invincible_timer = max(0.0, self.invincible_timer - dt)
        if self.star_timer > 0.0:
            self.star_timer = max(0.0, self.star_timer - dt)
        if self.throw_anim > 0.0:
            self.throw_anim = max(0.0, self.throw_anim - dt)

        # Crouch toggling (keeps feet grounded when standing up/crouching)
        want_crouch = self.is_big and self.on_ground and hold_down
        if want_crouch != self.crouching:
            bottom = self.y + self.height
            if not want_crouch:
                # Check headroom before standing up
                test_rect = pygame.Rect(
                    int(round(self.x)), int(round(bottom - self.SUPER_HEIGHT)), self.WIDTH, self.SUPER_HEIGHT
                )
                l, r, t, b = _tiles_in_rect(test_rect)
                blocked = any(
                    zone.is_solid(col, row)
                    for row in range(t, b + 1)
                    for col in range(l, r + 1)
                )
                if not blocked:
                    self.crouching = False
                    self.y = bottom - self.height
            else:
                self.crouching = True
                self.y = bottom - self.height

        # Horizontal input
        move_dir = 0
        if not self.crouching:
            if move_left and not move_right:
                move_dir = -1
            elif move_right and not move_left:
                move_dir = 1

        max_speed = C.RUN_MAX_SPEED if hold_run else C.WALK_MAX_SPEED
        accel = (C.RUN_ACCEL if hold_run else C.WALK_ACCEL) if self.on_ground else C.AIR_ACCEL

        self.skidding = False
        if move_dir != 0:
            if self.on_ground:
                self.facing_right = move_dir > 0
            # Reversing direction while moving fast on ground triggers skid
            if self.on_ground and self.vx * move_dir < -22.0:
                self.skidding = True
                self.vx += move_dir * C.SKID_DECEL * dt
            else:
                self.vx += move_dir * accel * dt
                if abs(self.vx) > max_speed:
                    # Smoothly decay if releasing sprint
                    if abs(self.vx) - max_speed > 250 * dt:
                        self.vx -= math.copysign(250 * dt, self.vx)
                    else:
                        self.vx = math.copysign(max_speed, self.vx)
        else:
            if self.on_ground:
                if abs(self.vx) <= C.FRICTION * dt:
                    self.vx = 0.0
                else:
                    self.vx -= math.copysign(C.FRICTION * dt, self.vx)

        # Jump buffering + coyote time
        if self.on_ground:
            self.coyote_timer = 0.075
            self.stomp_combo = 0
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)

        if jump_pressed:
            self.jump_buffer = 0.09
        else:
            self.jump_buffer = max(0.0, self.jump_buffer - dt)

        self.jump_held = hold_jump
        if self.jump_buffer > 0.0 and self.coyote_timer > 0.0:
            speed_ratio = min(1.0, abs(self.vx) / C.RUN_MAX_SPEED)
            self.vy = C.JUMP_VELOCITY_WALK + (C.JUMP_VELOCITY_RUN - C.JUMP_VELOCITY_WALK) * speed_ratio
            self.on_ground = False
            self.coyote_timer = 0.0
            self.jump_buffer = 0.0

        # Gravity (lighter while ascending and holding jump for variable jump height)
        grav = C.GRAVITY_HOLD_JUMP if (self.vy < 0.0 and hold_jump) else C.GRAVITY
        self.vy = min(C.MAX_FALL_SPEED, self.vy + grav * dt)

        # --- Horizontal Move & Collision ---
        self.x += self.vx * dt
        # Clamp to left edge of camera (authentic SMB1)
        if self.x < camera_x:
            self.x = camera_x
            if self.vx < 0:
                self.vx = 0.0
        # Clamp to right boundary of zone
        max_x = zone.pixel_width - self.WIDTH
        if self.x > max_x:
            self.x = max_x
            if self.vx > 0:
                self.vx = 0.0

        rect = self.rect
        l, r, t, b = _tiles_in_rect(rect)
        if self.vx > 0:
            for row in range(t, b + 1):
                if zone.is_solid(r, row):
                    self.x = r * C.TILE_SIZE - self.WIDTH
                    self.vx = 0.0
                    break
        elif self.vx < 0:
            for row in range(t, b + 1):
                if zone.is_solid(l, row):
                    self.x = (l + 1) * C.TILE_SIZE
                    self.vx = 0.0
                    break

        # --- Vertical Move & Collision ---
        prev_top = self.y
        self.y += self.vy * dt
        self.on_ground = False

        rect = self.rect
        l, r, t, b = _tiles_in_rect(rect)
        if self.vy >= 0:
            for col in range(l, r + 1):
                if zone.is_solid(col, b):
                    self.y = b * C.TILE_SIZE - self.height
                    self.vy = 0.0
                    self.on_ground = True
                    break
        elif self.vy < 0:
            # Check solid tiles AND hidden blocks hit from below!
            hit_cols: List[int] = []
            for col in range(l, r + 1):
                tile = zone.get_tile(col, t)
                if tile in C.SOLID_TILES:
                    hit_cols.append(col)
                elif tile == C.TILE_HIDDEN and prev_top >= (t + 1) * C.TILE_SIZE - 2:
                    hit_cols.append(col)

            if hit_cols:
                self.y = (t + 1) * C.TILE_SIZE
                self.vy = 20.0
                # Pick the single tile closest to Mario's horizontal center (authentic SMB1!)
                center_x = self.x + self.WIDTH * 0.5
                best_col = min(hit_cols, key=lambda c: abs((c + 0.5) * C.TILE_SIZE - center_x))
                bumped_blocks.append((best_col, t))

        # Walk animation advance
        if self.on_ground and abs(self.vx) > 4.0:
            self.walk_anim += abs(self.vx) * dt * 0.14
        elif self.on_ground:
            self.walk_anim = 0.0

        return bumped_blocks

    def draw(
        self,
        surface: pygame.Surface,
        sprites: SpriteLibrary,
        cam_x: int,
        global_time: float,
        pose_override: Optional[str] = None,
    ) -> None:
        if not self.visible:
            return
        # Damage invincibility blink
        if self.invincible_timer > 0.0 and self.transform_timer <= 0.0 and int(global_time * 18) % 2 == 0:
            return

        # Size/power transformation flash
        draw_size = "super" if self.is_big else "small"
        draw_power = self.state
        if self.transform_timer > 0.0:
            if int(global_time * 16) % 2 == 0:
                draw_size = "super" if self.transform_from in ("super", "fire") else "small"
                draw_power = self.transform_from

        if pose_override is not None:
            pose = pose_override
        elif self.dead:
            pose = "dead"
        elif self.crouching:
            pose = "crouch"
        elif not self.on_ground:
            pose = "jump"
        elif self.skidding:
            pose = "skid"
        elif abs(self.vx) > 4.0:
            frame = int(self.walk_anim) % 3
            pose = ("walk1", "walk2", "walk3")[frame]
        else:
            pose = "idle"

        star_frame = -1
        if self.star_timer > 0.0:
            speed = 18 if self.star_timer > 2.5 else 9
            star_frame = int(global_time * speed) % 4

        sprite = sprites.get_mario(draw_size, draw_power, self.facing_right, pose, star_frame)
        # Center 16px sprite over 12px hitbox, align bottoms
        draw_x = int(round(self.x)) - cam_x - 2
        draw_y = int(round(self.y + self.height)) - sprite.get_height()
        surface.blit(sprite, (draw_x, draw_y))


class Enemy:
    """Base physics & behavior for Goomba and Koopa Troopa."""

    def __init__(self, kind: str, x: float, y: float) -> None:
        self.kind = kind  # "goomba" or "koopa"
        self.x = x
        self.y = y
        self.width = 14
        self.height = 15
        self.vx = -C.GOOMBA_SPEED if kind == "goomba" else -C.KOOPA_SPEED
        self.vy = 0.0
        self.active = False
        self.alive = True
        self.squished = False
        self.squish_timer = 0.0
        self.flipped = False
        self.anim_timer = 0.0

        # Koopa shell state
        self.in_shell = False
        self.shell_moving = False
        self.shell_timer = 0.0
        self.shell_combo = 0

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), self.width, self.height)

    def flip_kill(self, direction: int = 1) -> None:
        self.flipped = True
        self.squished = False
        self.vx = 55.0 * direction
        self.vy = -190.0

    def stomp(self, player_center_x: float) -> str:
        """Handle Mario stomping this enemy. Returns 'squish', 'shell', or 'kick'."""
        if self.kind == "goomba":
            self.squished = True
            self.squish_timer = C.STOMP_SQUISH_DURATION
            self.vx = 0.0
            return "squish"

        # Koopa Troopa
        if not self.in_shell:
            self.in_shell = True
            self.shell_moving = False
            self.shell_timer = C.SHELL_WAKE_DURATION
            self.vx = 0.0
            self.shell_combo = 0
            return "shell"
        if self.shell_moving:
            # Stomping a moving shell stops it
            self.shell_moving = False
            self.shell_timer = C.SHELL_WAKE_DURATION
            self.vx = 0.0
            self.shell_combo = 0
            return "shell"
        # Stomping a stationary shell kicks it away from Mario
        self.kick(1 if (self.x + self.width * 0.5) >= player_center_x else -1)
        return "kick"

    def kick(self, direction: int) -> None:
        self.in_shell = True
        self.shell_moving = True
        self.shell_combo = 0
        self.vx = C.SHELL_SPEED * (1 if direction >= 0 else -1)

    def update(self, dt: float, zone: LevelZone, cam_x: float) -> None:
        if not self.alive:
            return

        # Wake up as the camera approaches (authentic SMB1)
        if not self.active:
            if self.x <= cam_x + C.NES_WIDTH + 24:
                self.active = True
            else:
                return

        if self.squished:
            self.squish_timer -= dt
            if self.squish_timer <= 0.0:
                self.alive = False
            return

        if self.flipped:
            self.vy = min(C.MAX_FALL_SPEED, self.vy + C.GRAVITY * dt)
            self.x += self.vx * dt
            self.y += self.vy * dt
            if self.y > zone.pixel_height + 32:
                self.alive = False
            return

        # Shell wake-up countdown if stationary
        if self.in_shell and not self.shell_moving:
            self.shell_timer -= dt
            if self.shell_timer <= 0.0:
                self.in_shell = False
                self.vx = -C.KOOPA_SPEED

        self.anim_timer += dt
        self.vy = min(C.MAX_FALL_SPEED, self.vy + C.GRAVITY * dt)

        # Horizontal movement & wall bounce
        self.x += self.vx * dt
        rect = self.rect
        l, r, t, b = _tiles_in_rect(rect)
        if self.vx > 0:
            for row in range(t, b + 1):
                if zone.is_solid(r, row):
                    self.x = r * C.TILE_SIZE - self.width
                    self.vx = -abs(self.vx)
                    break
        elif self.vx < 0:
            for row in range(t, b + 1):
                if zone.is_solid(l, row):
                    self.x = (l + 1) * C.TILE_SIZE
                    self.vx = abs(self.vx)
                    break

        # Vertical movement & floor
        self.y += self.vy * dt
        rect = self.rect
        l, r, t, b = _tiles_in_rect(rect)
        if self.vy >= 0:
            for col in range(l, r + 1):
                if zone.is_solid(col, b):
                    self.y = b * C.TILE_SIZE - self.height
                    self.vy = 0.0
                    break

        # Despawn if fallen into pit or scrolled far behind camera
        if self.y > zone.pixel_height + 24 or self.x < cam_x - 80:
            self.alive = False

    def draw(self, surface: pygame.Surface, sprites: SpriteLibrary, cam_x: int) -> None:
        if not self.alive or not self.active:
            return
        draw_x = int(round(self.x)) - cam_x - 1
        draw_y = int(round(self.y)) - 1

        if self.kind == "goomba":
            if self.flipped:
                img = sprites.goomba_flipped
            elif self.squished:
                img = sprites.goomba_squished
            else:
                img = sprites.goomba_walk[int(self.anim_timer * 6) % 2]
        else:
            if self.flipped:
                img = sprites.koopa_flipped
            elif self.in_shell:
                if not self.shell_moving and self.shell_timer < 1.8 and int(self.anim_timer * 10) % 2 == 0:
                    img = sprites.koopa_shell_wake
                else:
                    img = sprites.koopa_shell
            else:
                frames = sprites.koopa_right if self.vx > 0 else sprites.koopa_left
                img = frames[int(self.anim_timer * 6) % 2]

        surface.blit(img, (draw_x, draw_y))


class PowerUp:
    """Super Mushroom, Fire Flower, 1-UP Mushroom, or Starman."""

    def __init__(self, kind: str, block_col: int, block_row: int) -> None:
        self.kind = kind  # "mushroom", "flower", "1up", "star"
        self.x = float(block_col * C.TILE_SIZE + 1)
        self.start_y = float(block_row * C.TILE_SIZE)
        self.target_y = float((block_row - 1) * C.TILE_SIZE + 1)
        self.y = self.start_y
        self.width = 14
        self.height = 15
        self.vx = C.STAR_SPEED if kind == "star" else (0.0 if kind == "flower" else C.MUSHROOM_SPEED)
        self.vy = 0.0
        self.emerging = True
        self.alive = True
        self.anim_timer = 0.0

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), self.width, self.height)

    def update(self, dt: float, zone: LevelZone, cam_x: float) -> None:
        if not self.alive:
            return
        self.anim_timer += dt

        if self.emerging:
            self.y -= 34.0 * dt
            if self.y <= self.target_y:
                self.y = self.target_y
                self.emerging = False
                if self.kind == "star":
                    self.vy = C.STAR_BOUNCE_VEL
            return

        if self.kind == "flower":
            return

        self.vy = min(C.MAX_FALL_SPEED, self.vy + C.GRAVITY * 0.85 * dt)

        # Horizontal move & wall bounce
        self.x += self.vx * dt
        rect = self.rect
        l, r, t, b = _tiles_in_rect(rect)
        if self.vx > 0:
            for row in range(t, b + 1):
                if zone.is_solid(r, row):
                    self.x = r * C.TILE_SIZE - self.width
                    self.vx = -abs(self.vx)
                    break
        elif self.vx < 0:
            for row in range(t, b + 1):
                if zone.is_solid(l, row):
                    self.x = (l + 1) * C.TILE_SIZE
                    self.vx = abs(self.vx)
                    break

        # Vertical move & floor
        self.y += self.vy * dt
        rect = self.rect
        l, r, t, b = _tiles_in_rect(rect)
        if self.vy >= 0:
            for col in range(l, r + 1):
                if zone.is_solid(col, b):
                    self.y = b * C.TILE_SIZE - self.height
                    self.vy = C.STAR_BOUNCE_VEL if self.kind == "star" else 0.0
                    break
        elif self.vy < 0:
            for col in range(l, r + 1):
                if zone.is_solid(col, t):
                    self.y = (t + 1) * C.TILE_SIZE
                    self.vy = 0.0
                    break

        if self.y > zone.pixel_height + 24 or self.x < cam_x - 48:
            self.alive = False

    def draw(self, surface: pygame.Surface, sprites: SpriteLibrary, cam_x: int) -> None:
        if not self.alive:
            return
        draw_x = int(round(self.x)) - cam_x - 1
        draw_y = int(round(self.y)) - 1
        if self.kind == "mushroom":
            img = sprites.mushroom
        elif self.kind == "1up":
            img = sprites.one_up
        elif self.kind == "flower":
            img = sprites.fire_flower[int(self.anim_timer * 10) % len(sprites.fire_flower)]
        else:
            img = sprites.star[int(self.anim_timer * 14) % len(sprites.star)]

        if self.emerging:
            visible_h = max(0, int(self.start_y - self.y))
            if visible_h > 0:
                surface.blit(img, (draw_x, draw_y), area=pygame.Rect(0, 0, 16, min(16, visible_h)))
        else:
            surface.blit(img, (draw_x, draw_y))


class Fireball:
    """Bouncing fireball thrown by Fire Mario."""

    def __init__(self, x: float, y: float, facing_right: bool) -> None:
        self.x = x
        self.y = y
        self.vx = C.FIREBALL_SPEED if facing_right else -C.FIREBALL_SPEED
        self.vy = 40.0
        self.alive = True
        self.exploding = False
        self.explode_timer = 0.0
        self.anim_timer = 0.0

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), 8, 8)

    def explode(self) -> None:
        if not self.exploding:
            self.exploding = True
            self.explode_timer = 0.14
            self.vx = 0.0
            self.vy = 0.0

    def update(self, dt: float, zone: LevelZone, cam_x: float) -> None:
        if not self.alive:
            return
        self.anim_timer += dt
        if self.exploding:
            self.explode_timer -= dt
            if self.explode_timer <= 0.0:
                self.alive = False
            return

        self.vy = min(C.MAX_FALL_SPEED, self.vy + C.GRAVITY * 0.9 * dt)
        self.x += self.vx * dt

        rect = self.rect
        l, r, t, b = _tiles_in_rect(rect)
        check_col = r if self.vx > 0 else l
        for row in range(t, b + 1):
            if zone.is_solid(check_col, row):
                self.explode()
                return

        self.y += self.vy * dt
        rect = self.rect
        l, r, t, b = _tiles_in_rect(rect)
        if self.vy >= 0:
            for col in range(l, r + 1):
                if zone.is_solid(col, b):
                    self.y = b * C.TILE_SIZE - 8
                    self.vy = C.FIREBALL_BOUNCE_VEL
                    break
        elif self.vy < 0:
            for col in range(l, r + 1):
                if zone.is_solid(col, t):
                    self.y = (t + 1) * C.TILE_SIZE
                    self.vy = 0.0
                    break

        if self.x < cam_x - 16 or self.x > cam_x + C.NES_WIDTH + 16 or self.y > zone.pixel_height + 16:
            self.alive = False

    def draw(self, surface: pygame.Surface, sprites: SpriteLibrary, cam_x: int) -> None:
        if not self.alive:
            return
        dx = int(round(self.x)) - cam_x
        dy = int(round(self.y))
        if self.exploding:
            rad = 6 if self.explode_timer > 0.07 else 3
            pygame.draw.circle(surface, C.GOLD_BRIGHT, (dx + 4, dy + 4), rad)
            pygame.draw.circle(surface, C.WHITE, (dx + 4, dy + 4), max(1, rad - 2))
        else:
            img = sprites.fireball[int(self.anim_timer * 18) % len(sprites.fireball)]
            surface.blit(img, (dx, dy))


@dataclass
class BrickShard:
    x: float
    y: float
    vx: float
    vy: float
    alive: bool = True

    def update(self, dt: float) -> None:
        self.vy += C.GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.y > C.NES_HEIGHT + 24:
            self.alive = False


@dataclass
class BlockCoin:
    """Spinning coin popping upward out of a ? or multi-coin block."""

    x: float
    y: float
    vy: float = -230.0
    timer: float = 0.42
    alive: bool = True

    def update(self, dt: float) -> None:
        self.timer -= dt
        self.vy += C.GRAVITY * 0.9 * dt
        self.y += self.vy * dt
        if self.timer <= 0.0:
            self.alive = False


@dataclass
class FloatingScore:
    text: str
    x: float
    y: float
    timer: float = 0.75
    color: Tuple[int, int, int] = C.WHITE

    @property
    def alive(self) -> bool:
        return self.timer > 0.0

    def update(self, dt: float) -> None:
        self.timer -= dt
        self.y -= 28.0 * dt


@dataclass
class Firework:
    x: float
    y: float
    timer: float = 0.45

    @property
    def alive(self) -> bool:
        return self.timer > 0.0

    def update(self, dt: float) -> None:
        self.timer -= dt

    def draw(self, surface: pygame.Surface, cam_x: int) -> None:
        if not self.alive:
            return
        cx = int(self.x) - cam_x
        cy = int(self.y)
        progress = 1.0 - (self.timer / 0.45)
        radius = int(4 + progress * 14)
        color = C.GOLD_SHINE if progress < 0.4 else (C.MARIO_RED if progress < 0.75 else C.WHITE)
        for angle_deg in range(0, 360, 45):
            ang = math.radians(angle_deg)
            px = cx + int(math.cos(ang) * radius)
            py = cy + int(math.sin(ang) * radius)
            pygame.draw.rect(surface, color, (px - 1, py - 1, 3, 3))
