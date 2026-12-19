"""Main game engine, state machine, renderer, and interactive runner for World 1-1."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import pygame

from . import constants as C
from .audio import SoundEngine
from .camera import Camera
from .entities import (
    BlockCoin,
    BrickShard,
    Enemy,
    Fireball,
    Firework,
    FloatingScore,
    Player,
    PowerUp,
)
from .hud import (
    draw_game_over,
    draw_hud,
    draw_level_clear_banner,
    draw_pause_overlay,
    draw_stage_intro,
    draw_title_screen,
)
from .level_data import LevelZone, WarpPipe, build_underground_bonus, build_world_1_1
from .sprites import SpriteLibrary


@dataclass
class InputState:
    """Snapshot of frame inputs (decouples game simulation from keyboard polling)."""

    left: bool = False
    right: bool = False
    down: bool = False
    run: bool = False
    jump_held: bool = False
    jump_pressed: bool = False
    fire_pressed: bool = False
    start_pressed: bool = False
    pause_pressed: bool = False
    restart_pressed: bool = False


class SuperMarioGame:
    """Complete self-contained Super Mario Bros. World 1-1 game engine."""

    def __init__(self, sound_enabled: bool = True) -> None:
        self.sprites = SpriteLibrary()
        self.sound = SoundEngine(enabled=sound_enabled)
        self.nes_surface = pygame.Surface((C.NES_WIDTH, C.NES_HEIGHT))

        # Persistent session stats
        self.high_score: int = 0
        self.score: int = 0
        self.coins: int = 0
        self.lives: int = 3
        self.global_time: float = 0.0

        # Game state machine
        self.state: str = C.STATE_TITLE
        self.state_timer: float = 0.0

        # Zones
        self.overworld: LevelZone = build_world_1_1()
        self.underground: LevelZone = build_underground_bonus()
        self.zone: LevelZone = self.overworld
        self.camera: Camera = Camera(self.overworld.pixel_width)

        # Checkpoint
        self.reached_checkpoint: bool = False

        # Entities
        self.player: Player = Player(2.5 * C.TILE_SIZE, 12 * C.TILE_SIZE)
        self.enemies: List[Enemy] = []
        self.overworld_enemies: List[Enemy] = []
        self.powerups: List[PowerUp] = []
        self.fireballs: List[Fireball] = []
        self.shards: List[BrickShard] = []
        self.block_coins: List[BlockCoin] = []
        self.scores: List[FloatingScore] = []
        self.fireworks: List[Firework] = []

        # Timer
        self.time_left: int = C.LEVEL_TIME_SECONDS
        self._time_accum: float = 0.0
        self._hurry_played: bool = False

        # Pipe warp state
        self._active_warp: Optional[WarpPipe] = None
        self._warp_progress: float = 0.0
        self._warp_start_x: float = 0.0
        self._warp_start_y: float = 0.0

        # Flagpole & Castle celebration state
        self.flag_y: float = 3 * C.TILE_SIZE
        self.castle_flag_y: float = 9 * C.TILE_SIZE
        self._flag_phase: str = "slide"  # "slide", "hop", "walk", "tally", "fireworks", "done"
        self._fireworks_left: int = 0
        self._firework_timer: float = 0.0
        self._tally_accum: float = 0.0

        self._setup_level(from_checkpoint=False, keep_power=False)

    # -----------------------------------------------------------------------
    # Setup & Reset Helpers
    # -----------------------------------------------------------------------
    def start_new_game(self) -> None:
        self.score = 0
        self.coins = 0
        self.lives = 3
        self.reached_checkpoint = False
        self._setup_level(from_checkpoint=False, keep_power=False)
        self.state = C.STATE_STAGE_INTRO
        self.state_timer = 2.0
        self.sound.stop_bgm()

    def _setup_level(self, from_checkpoint: bool, keep_power: bool) -> None:
        prev_power = self.player.state if keep_power else "small"
        self.overworld = build_world_1_1()
        self.underground = build_underground_bonus()
        self.zone = self.overworld

        spawn_x = self.overworld.checkpoint_x if from_checkpoint else 2.5 * C.TILE_SIZE
        self.player = Player(spawn_x, 0.0)
        self.player.state = prev_power
        self.player.set_bottom(13 * C.TILE_SIZE)
        self.player.on_ground = True

        self.camera = Camera(self.overworld.pixel_width)
        if from_checkpoint:
            self.camera.reset(max(0.0, spawn_x - 3 * C.TILE_SIZE))

        self.overworld_enemies = [
            Enemy(sp.kind, float(sp.tile_x * C.TILE_SIZE + 1), float(sp.tile_y * C.TILE_SIZE + 1))
            for sp in self.overworld.enemy_spawns
            if not from_checkpoint or sp.tile_x * C.TILE_SIZE >= spawn_x + 48
        ]
        self.enemies = self.overworld_enemies
        self.powerups = []
        self.fireballs = []
        self.shards = []
        self.block_coins = []
        self.scores = []
        self.fireworks = []

        self.time_left = C.LEVEL_TIME_SECONDS
        self._time_accum = 0.0
        self._hurry_played = False

        self.flag_y = 3 * C.TILE_SIZE
        self.castle_flag_y = 9 * C.TILE_SIZE
        self._flag_phase = "slide"
        self._fireworks_left = 0

    def _add_score(self, points: int, x: Optional[float] = None, y: Optional[float] = None, label: Optional[str] = None) -> None:
        self.score += points
        if self.score > self.high_score:
            self.high_score = self.score
        if x is not None and y is not None:
            self.scores.append(FloatingScore(label or str(points), x, y))

    def _add_coin(self, x: Optional[float] = None, y: Optional[float] = None) -> None:
        self.coins += 1
        self.sound.play("coin")
        self._add_score(C.SCORE_COIN, x, y)
        if self.coins >= 100:
            self.coins -= 100
            self.lives += 1
            self.sound.play("1up")
            self.scores.append(FloatingScore("1UP", self.player.x, self.player.y - 8, color=C.PIPE_LIGHT))

    # -----------------------------------------------------------------------
    # Main Simulation Step
    # -----------------------------------------------------------------------
    def step(self, dt: float, inp: InputState) -> None:
        """Advance game state by dt seconds."""
        self.global_time += dt

        if inp.restart_pressed and self.state != C.STATE_TITLE:
            self.start_new_game()
            return

        if self.state == C.STATE_TITLE:
            if inp.start_pressed or inp.jump_pressed:
                self.start_new_game()
            return

        if self.state == C.STATE_STAGE_INTRO:
            self.state_timer -= dt
            if self.state_timer <= 0.0:
                self.state = C.STATE_PLAYING
                self.sound.play_bgm(self.zone.bgm_track)
            return

        if self.state == C.STATE_PAUSED:
            if inp.pause_pressed:
                self.state = C.STATE_PLAYING
                self.sound.play("pause")
                self._sync_bgm()
            return

        if self.state == C.STATE_PLAYING and inp.pause_pressed:
            self.state = C.STATE_PAUSED
            self.sound.stop_bgm()
            self.sound.play("pause")
            return

        if self.state == C.STATE_GAME_OVER:
            if inp.start_pressed or inp.jump_pressed:
                self.start_new_game()
            return

        if self.state == C.STATE_DYING:
            self._update_dying(dt)
            return

        if self.state == C.STATE_PIPE_ENTER:
            self._update_pipe_enter(dt)
            return

        if self.state == C.STATE_PIPE_EXIT:
            self._update_pipe_exit(dt)
            return

        if self.state in (C.STATE_FLAGPOLE, C.STATE_CASTLE_WALK, C.STATE_LEVEL_CLEAR):
            self._update_flagpole_sequence(dt, inp)
            return

        # --- STATE_PLAYING ---
        self._update_playing(dt, inp)

    def _sync_bgm(self) -> None:
        if self.player.star_timer > 0.0:
            self.sound.play_bgm("starman")
        else:
            self.sound.play_bgm(self.zone.bgm_track)

    def _update_playing(self, dt: float, inp: InputState) -> None:
        # Pause world momentarily during Mario grow/shrink transform (authentic SMB1!)
        if self.player.transform_timer > 0.0:
            self.player.transform_timer = max(0.0, self.player.transform_timer - dt)
            return

        self._sync_bgm()

        # Countdown NES clock
        self._time_accum += dt
        if self._time_accum >= C.TIME_TICK_SECONDS:
            self._time_accum -= C.TIME_TICK_SECONDS
            self.time_left = max(0, self.time_left - 1)
            if self.time_left == C.HURRY_UP_TIME and not self._hurry_played:
                self._hurry_played = True
                self.sound.play("hurry")
            if self.time_left == 0:
                self._trigger_death()
                return

        # Jump SFX detection
        was_on_ground = self.player.on_ground or self.player.coyote_timer > 0.0
        bumped = self.player.update(
            dt=dt,
            zone=self.zone,
            camera_x=self.camera.x,
            move_left=inp.left,
            move_right=inp.right,
            hold_down=inp.down,
            hold_run=inp.run,
            jump_pressed=inp.jump_pressed,
            hold_jump=inp.jump_held,
        )
        if was_on_ground and not self.player.on_ground and self.player.vy < -100.0:
            self.sound.play("jump_big" if self.player.is_big else "jump")

        # Fireball shooting (Fire Mario, max 2 on screen)
        if inp.fire_pressed and self.player.state == "fire" and not self.player.crouching:
            active_fb = [f for f in self.fireballs if f.alive and not f.exploding]
            if len(active_fb) < 2:
                fx = self.player.x + (self.player.WIDTH if self.player.facing_right else -6)
                fy = self.player.y + 8
                self.fireballs.append(Fireball(fx, fy, self.player.facing_right))
                self.player.throw_anim = 0.12
                self.sound.play("fireball")

        # Handle bumped blocks
        for col, row in bumped:
            self._handle_block_bump(col, row)

        # Midpoint checkpoint check
        if self.zone.name == "overworld" and self.player.x >= self.overworld.checkpoint_x:
            self.reached_checkpoint = True

        # Check pit fall
        if self.player.y > self.zone.pixel_height + 8:
            self._trigger_death()
            return

        # Check warp pipes
        if self._check_warp_entry(inp):
            return

        # Check flagpole contact
        if self.zone.flagpole_col is not None:
            pole_x = self.zone.flagpole_col * C.TILE_SIZE + 6
            if self.player.x + self.player.WIDTH >= pole_x and self.player.x <= pole_x + 8:
                self._begin_flagpole()
                return

        # Update camera
        self.camera.update(self.player.x)

        # Update block bounces
        self.zone.update_bounces(dt)

        # Collect floating coins (underground bonus room)
        if self.zone.floating_coins:
            p_rect = self.player.rect
            remaining_coins = []
            for cx, cy in self.zone.floating_coins:
                c_rect = pygame.Rect(cx * C.TILE_SIZE + 2, cy * C.TILE_SIZE + 1, 12, 14)
                if p_rect.colliderect(c_rect):
                    self._add_coin(cx * C.TILE_SIZE, cy * C.TILE_SIZE)
                else:
                    remaining_coins.append((cx, cy))
            self.zone.floating_coins = remaining_coins

        # Update Enemies & enemy-enemy interactions
        for enemy in self.enemies:
            enemy.update(dt, self.zone, self.camera.x)
        self._resolve_enemy_interactions()
        self.enemies = [e for e in self.enemies if e.alive]

        # Update PowerUps
        p_rect = self.player.rect
        for item in self.powerups:
            item.update(dt, self.zone, self.camera.x)
            if item.alive and not item.emerging and p_rect.colliderect(item.rect):
                self._collect_powerup(item)
        self.powerups = [p for p in self.powerups if p.alive]

        # Update Fireballs
        for fb in self.fireballs:
            fb.update(dt, self.zone, self.camera.x)
            if fb.alive and not fb.exploding:
                fb_rect = fb.rect
                for enemy in self.enemies:
                    if enemy.alive and enemy.active and not enemy.squished and not enemy.flipped:
                        if fb_rect.colliderect(enemy.rect):
                            fb.explode()
                            enemy.flip_kill(1 if fb.vx >= 0 else -1)
                            self.sound.play("kick")
                            self._add_score(C.SCORE_FIREBALL, enemy.x, enemy.y)
                            break
        self.fireballs = [f for f in self.fireballs if f.alive]

        # Player vs Enemy collisions
        self._resolve_player_enemy_collisions()

        # Visual effects
        for shard in self.shards:
            shard.update(dt)
        self.shards = [s for s in self.shards if s.alive]

        for bc in self.block_coins:
            bc.update(dt)
        self.block_coins = [c for c in self.block_coins if c.alive]

        for sc in self.scores:
            sc.update(dt)
        self.scores = [s for s in self.scores if s.alive]

    # -----------------------------------------------------------------------
    # Block Interactions
    # -----------------------------------------------------------------------
    def _handle_block_bump(self, col: int, row: int) -> None:
        tile = self.zone.get_tile(col, row)
        meta = self.zone.blocks.get((col, row))

        # Knock any enemies or mushrooms standing right on top of this block!
        block_top_rect = pygame.Rect(col * C.TILE_SIZE, (row - 1) * C.TILE_SIZE, C.TILE_SIZE, C.TILE_SIZE)
        for enemy in self.enemies:
            if enemy.alive and enemy.active and not enemy.flipped and enemy.rect.colliderect(block_top_rect):
                enemy.flip_kill(1 if enemy.x >= col * C.TILE_SIZE else -1)
                self.sound.play("kick")
                self._add_score(100, enemy.x, enemy.y)
        for item in self.powerups:
            if item.alive and not item.emerging and item.rect.colliderect(block_top_rect):
                item.vy = -170.0
                item.vx = -item.vx

        if tile in (C.TILE_QUESTION, C.TILE_HIDDEN) or (tile == C.TILE_BRICK and meta and meta.content != C.CONTENT_NONE):
            if meta is None:
                self.sound.play("bump")
                return

            meta.bump_timer = 0.16
            if meta.content == C.CONTENT_COIN:
                self._spawn_block_coin(col, row)
                meta.remaining_hits -= 1
            elif meta.content == C.CONTENT_MULTI_COIN:
                self._spawn_block_coin(col, row)
                meta.remaining_hits -= 1
            elif meta.content == C.CONTENT_MUSHROOM_OR_FLOWER:
                kind = "flower" if self.player.is_big else "mushroom"
                self.powerups.append(PowerUp(kind, col, row))
                self.sound.play("powerup_spawn")
                meta.remaining_hits = 0
            elif meta.content == C.CONTENT_STAR:
                self.powerups.append(PowerUp("star", col, row))
                self.sound.play("powerup_spawn")
                meta.remaining_hits = 0
            elif meta.content == C.CONTENT_ONE_UP:
                self.powerups.append(PowerUp("1up", col, row))
                self.sound.play("powerup_spawn")
                meta.remaining_hits = 0

            if meta.remaining_hits <= 0:
                self.zone.set_tile(col, row, C.TILE_USED)
                meta.content = C.CONTENT_NONE
        elif tile == C.TILE_BRICK:
            if self.player.is_big:
                # Super / Fire Mario smashes empty bricks into 4 flying shards!
                self.zone.set_tile(col, row, C.TILE_EMPTY)
                self.zone.blocks.pop((col, row), None)
                bx = col * C.TILE_SIZE + 4
                by = row * C.TILE_SIZE + 4
                self.shards.extend([
                    BrickShard(bx, by, -75, -240),
                    BrickShard(bx + 6, by, 75, -240),
                    BrickShard(bx, by + 6, -55, -170),
                    BrickShard(bx + 6, by + 6, 55, -170),
                ])
                self.sound.play("brick")
                self._add_score(C.SCORE_BRICK)
            else:
                if meta is not None:
                    meta.bump_timer = 0.16
                self.sound.play("bump")
        else:
            self.sound.play("bump")

    def _spawn_block_coin(self, col: int, row: int) -> None:
        self.block_coins.append(BlockCoin(col * C.TILE_SIZE, (row - 1) * C.TILE_SIZE))
        self._add_coin(col * C.TILE_SIZE, (row - 1) * C.TILE_SIZE)

    def _collect_powerup(self, item: PowerUp) -> None:
        item.alive = False
        if item.kind == "1up":
            self.lives += 1
            self.sound.play("1up")
            self.scores.append(FloatingScore("1UP", item.x, item.y - 4, color=C.PIPE_LIGHT))
        elif item.kind == "star":
            self.player.power_up("star")
            self.sound.play("powerup")
            self.sound.play_bgm("starman")
            self._add_score(C.SCORE_POWERUP, item.x, item.y)
        else:
            self.player.power_up(item.kind)
            self.sound.play("powerup")
            self._add_score(C.SCORE_POWERUP, item.x, item.y)

    # -----------------------------------------------------------------------
    # Enemy Collisions & Combos
    # -----------------------------------------------------------------------
    def _resolve_enemy_interactions(self) -> None:
        live = [e for e in self.enemies if e.alive and e.active and not e.squished and not e.flipped]
        for i in range(len(live)):
            a = live[i]
            for j in range(i + 1, len(live)):
                b = live[j]
                if not a.rect.colliderect(b.rect):
                    continue
                if a.shell_moving and not b.shell_moving:
                    b.flip_kill(1 if a.vx >= 0 else -1)
                    pts = C.SCORE_SHELL_CHAIN[min(a.shell_combo, len(C.SCORE_SHELL_CHAIN) - 1)]
                    a.shell_combo += 1
                    self.sound.play("kick")
                    self._add_score(pts, b.x, b.y)
                elif b.shell_moving and not a.shell_moving:
                    a.flip_kill(1 if b.vx >= 0 else -1)
                    pts = C.SCORE_SHELL_CHAIN[min(b.shell_combo, len(C.SCORE_SHELL_CHAIN) - 1)]
                    b.shell_combo += 1
                    self.sound.play("kick")
                    self._add_score(pts, a.x, a.y)
                elif a.shell_moving and b.shell_moving:
                    a.flip_kill(-1)
                    b.flip_kill(1)
                    self.sound.play("kick")
                else:
                    # Two walking enemies bounce off each other
                    if a.x < b.x:
                        a.vx = -abs(a.vx)
                        b.vx = abs(b.vx)
                    else:
                        a.vx = abs(a.vx)
                        b.vx = -abs(b.vx)

    def _resolve_player_enemy_collisions(self) -> None:
        p_rect = self.player.rect
        for enemy in self.enemies:
            if not enemy.alive or not enemy.active or enemy.squished or enemy.flipped:
                continue
            e_rect = enemy.rect
            if not p_rect.colliderect(e_rect):
                continue

            # Starman defeats any enemy on contact!
            if self.player.star_timer > 0.0:
                enemy.flip_kill(1 if enemy.x >= self.player.x else -1)
                self.sound.play("kick")
                self._add_score(200, enemy.x, enemy.y)
                continue

            # Kicking a stationary Koopa shell by walking into it
            if enemy.in_shell and not enemy.shell_moving:
                direction = 1 if (enemy.x + enemy.width * 0.5) >= (self.player.x + self.player.WIDTH * 0.5) else -1
                enemy.kick(direction)
                # Push shell clear so it doesn't hurt Mario on the same frame
                if direction > 0:
                    enemy.x = self.player.x + self.player.WIDTH + 1
                else:
                    enemy.x = self.player.x - enemy.width - 1
                self.sound.play("kick")
                self._add_score(400, enemy.x, enemy.y)
                continue

            # Stomp check: Mario descending and feet in upper half of enemy
            stomping = self.player.vy > 0.0 and (p_rect.bottom - e_rect.top) <= 10
            if stomping:
                result = enemy.stomp(self.player.x + self.player.WIDTH * 0.5)
                self.player.set_bottom(e_rect.top)
                self.player.vy = C.STOMP_HIGH_BOUNCE_VEL if self.player.jump_held else C.STOMP_BOUNCE_VEL
                self.player.on_ground = False
                if result == "kick":
                    self.sound.play("kick")
                    self._add_score(400, enemy.x, enemy.y)
                else:
                    self.sound.play("stomp")
                    idx = min(self.player.stomp_combo, len(C.SCORE_STOMP_CHAIN) - 1)
                    pts = C.SCORE_STOMP_CHAIN[idx]
                    self.player.stomp_combo += 1
                    self._add_score(pts, enemy.x, enemy.y)
                continue

            # Otherwise Mario takes damage!
            outcome = self.player.take_damage()
            if outcome == "shrink":
                self.sound.play("pipe")
            elif outcome == "die":
                self._trigger_death()
                return

    # -----------------------------------------------------------------------
    # Warp Pipe Transitions (Overworld <-> Secret Underground Coin Room)
    # -----------------------------------------------------------------------
    def _check_warp_entry(self, inp: InputState) -> bool:
        for warp in self.zone.warps:
            if warp.direction == "down" and inp.down and self.player.on_ground:
                pipe_left = warp.entry_col * C.TILE_SIZE
                pipe_right = (warp.entry_col + 2) * C.TILE_SIZE
                pipe_top = warp.entry_row * C.TILE_SIZE
                p_center = self.player.x + self.player.WIDTH * 0.5
                if (
                    pipe_left + 4 <= p_center <= pipe_right - 4
                    and abs((self.player.y + self.player.height) - pipe_top) <= 2
                ):
                    self._begin_warp(warp)
                    return True
            elif warp.direction == "right" and inp.right and self.player.on_ground:
                pipe_left = warp.entry_col * C.TILE_SIZE
                pipe_top = warp.entry_row * C.TILE_SIZE
                pipe_bot = (warp.entry_row + 2) * C.TILE_SIZE
                if (
                    abs((self.player.x + self.player.WIDTH) - pipe_left) <= 2
                    and self.player.y >= pipe_top - 2
                    and (self.player.y + self.player.height) <= pipe_bot + 2
                ):
                    self._begin_warp(warp)
                    return True
        return False

    def _begin_warp(self, warp: WarpPipe) -> None:
        self._active_warp = warp
        self._warp_progress = 0.0
        self._warp_start_x = self.player.x
        self._warp_start_y = self.player.y
        self.player.vx = 0.0
        self.player.vy = 0.0
        self.player.crouching = False
        self.state = C.STATE_PIPE_ENTER
        self.sound.stop_bgm()
        self.sound.play("pipe")

    def _update_pipe_enter(self, dt: float) -> None:
        warp = self._active_warp
        if warp is None:
            self.state = C.STATE_PLAYING
            return
        self._warp_progress += dt / 0.72
        if warp.direction == "down":
            self.player.y = self._warp_start_y + min(1.0, self._warp_progress) * (self.player.height + 4)
        else:
            self.player.x = self._warp_start_x + min(1.0, self._warp_progress) * 20

        if self._warp_progress >= 1.0:
            # Switch zones
            if warp.target_zone == "underground":
                self.zone = self.underground
                self.enemies = []
            else:
                self.zone = self.overworld
                self.enemies = self.overworld_enemies
            self.powerups = []
            self.fireballs = []
            self.camera.reset(max(0.0, warp.exit_x - 3 * C.TILE_SIZE), self.zone.pixel_width)

            if warp.exit_from_pipe:
                self.player.x = warp.exit_x - self.player.WIDTH * 0.5
                self.player.y = warp.exit_y + 4
                self._warp_start_y = self.player.y
                self._warp_progress = 0.0
                self.state = C.STATE_PIPE_EXIT
                self.sound.play("pipe")
            else:
                self.player.x = warp.exit_x
                self.player.y = warp.exit_y
                self.player.vy = 0.0
                self.state = C.STATE_PLAYING
                self._sync_bgm()

    def _update_pipe_exit(self, dt: float) -> None:
        warp = self._active_warp
        if warp is None:
            self.state = C.STATE_PLAYING
            return
        self._warp_progress += dt / 0.72
        target_y = warp.exit_y - self.player.height
        self.player.y = self._warp_start_y + (target_y - self._warp_start_y) * min(1.0, self._warp_progress)
        if self._warp_progress >= 1.0:
            self.player.y = target_y
            self.state = C.STATE_PLAYING
            self._sync_bgm()

    # -----------------------------------------------------------------------
    # Death & Respawn
    # -----------------------------------------------------------------------
    def _trigger_death(self) -> None:
        self.player.dead = True
        self.player.vx = 0.0
        self.player.vy = -265.0
        self.player.star_timer = 0.0
        self.state = C.STATE_DYING
        self.state_timer = 2.6
        self.sound.stop_bgm()
        self.sound.play("die")

    def _update_dying(self, dt: float) -> None:
        self.state_timer -= dt
        # Brief freeze before upward death arc (authentic SMB1!)
        if self.state_timer < 2.2:
            self.player.vy = min(C.MAX_FALL_SPEED, self.player.vy + C.GRAVITY * 0.85 * dt)
            self.player.y += self.player.vy * dt

        if self.state_timer <= 0.0:
            self.lives -= 1
            if self.lives <= 0:
                self.state = C.STATE_GAME_OVER
                self.sound.play("game_over")
            else:
                self._setup_level(from_checkpoint=self.reached_checkpoint, keep_power=False)
                self.state = C.STATE_STAGE_INTRO
                self.state_timer = 2.0

    # -----------------------------------------------------------------------
    # Flagpole, Castle Walk, Time Bonus & Fireworks
    # -----------------------------------------------------------------------
    def _begin_flagpole(self) -> None:
        assert self.zone.flagpole_col is not None
        self.state = C.STATE_FLAGPOLE
        self._flag_phase = "slide"
        self.state_timer = 0.0
        self.player.vx = 0.0
        self.player.vy = 0.0
        self.player.crouching = False
        self.player.facing_right = True
        pole_x = self.zone.flagpole_col * C.TILE_SIZE + 8
        self.player.x = pole_x - self.player.WIDTH + 1

        # Calculate height-based flagpole bonus (100 .. 5000)
        top_y = 3 * C.TILE_SIZE
        bot_y = 12 * C.TILE_SIZE
        ratio = max(0.0, min(1.0, (self.player.y - top_y) / max(1, bot_y - top_y)))
        band = min(len(C.FLAGPOLE_SCORES) - 1, int(ratio * len(C.FLAGPOLE_SCORES)))
        pts = C.FLAGPOLE_SCORES[band]
        self._add_score(pts, pole_x + 8, self.player.y)

        # Classic SMB1 fireworks count based on last digit of timer (1, 3, or 6)
        last_digit = self.time_left % 10
        self._fireworks_left = last_digit if last_digit in (1, 3, 6) else 3
        self._firework_timer = 0.35

        self.sound.stop_bgm()
        self.sound.play("flagpole")

    def _update_flagpole_sequence(self, dt: float, inp: InputState) -> None:
        assert self.zone.flagpole_col is not None and self.zone.castle_col is not None
        pole_bot_y = 12 * C.TILE_SIZE
        flag_bot_y = 11 * C.TILE_SIZE
        door_x = (self.zone.castle_col + 2) * C.TILE_SIZE + 2

        for sc in self.scores:
            sc.update(dt)
        self.scores = [s for s in self.scores if s.alive]
        for fw in self.fireworks:
            fw.update(dt)
        self.fireworks = [f for f in self.fireworks if f.alive]

        if self._flag_phase == "slide":
            slide_speed = 115.0
            if self.player.y + self.player.height < pole_bot_y:
                self.player.y = min(pole_bot_y - self.player.height, self.player.y + slide_speed * dt)
            if self.flag_y < flag_bot_y:
                self.flag_y = min(flag_bot_y, self.flag_y + slide_speed * dt)
            if self.player.y + self.player.height >= pole_bot_y and self.flag_y >= flag_bot_y:
                self._flag_phase = "hop"
                self.state_timer = 0.35
                self.player.facing_right = False
                self.player.x = self.zone.flagpole_col * C.TILE_SIZE + 10
                self.sound.play("stage_clear")

        elif self._flag_phase == "hop":
            self.state_timer -= dt
            if self.state_timer <= 0.0:
                self._flag_phase = "walk"
                self.state = C.STATE_CASTLE_WALK
                self.player.facing_right = True
                self.player.on_ground = True
                self.player.set_bottom(13 * C.TILE_SIZE)

        elif self._flag_phase == "walk":
            self.player.vx = 52.0
            self.player.x += self.player.vx * dt
            self.player.walk_anim += self.player.vx * dt * 0.14
            self.camera.update(self.player.x + 24)
            if self.player.x >= door_x:
                self.player.visible = False
                self.player.vx = 0.0
                self._flag_phase = "tally"
                self._tally_accum = 0.0

        elif self._flag_phase == "tally":
            # Rapidly count remaining time into bonus score!
            self._tally_accum += dt
            ticks = int(self._tally_accum / 0.015)
            if ticks > 0 and self.time_left > 0:
                self._tally_accum -= ticks * 0.015
                step = min(self.time_left, ticks * 2)
                self.time_left -= step
                self._add_score(step * C.SCORE_TIME_BONUS_PER_SEC)
                if self.time_left % 10 == 0:
                    self.sound.play("coin")

            # Raise castle flag
            target_flag_y = 7 * C.TILE_SIZE - 4
            if self.castle_flag_y > target_flag_y:
                self.castle_flag_y = max(target_flag_y, self.castle_flag_y - 36.0 * dt)

            if self.time_left <= 0 and self.castle_flag_y <= target_flag_y:
                self._flag_phase = "fireworks"

        elif self._flag_phase == "fireworks":
            self._firework_timer -= dt
            if self._firework_timer <= 0.0 and self._fireworks_left > 0:
                self._fireworks_left -= 1
                self._firework_timer = 0.48
                offsets = [(-24, 52), (32, 40), (8, 62), (-12, 36), (40, 56), (16, 44)]
                ox, oy = offsets[self._fireworks_left % len(offsets)]
                fx = (self.zone.castle_col + 2) * C.TILE_SIZE + ox
                self.fireworks.append(Firework(float(fx), float(oy)))
                self.sound.play("firework")
                self._add_score(500, float(fx), float(oy))
            if self._fireworks_left <= 0 and not self.fireworks:
                self._flag_phase = "done"
                self.state = C.STATE_LEVEL_CLEAR

        elif self._flag_phase == "done":
            if inp.start_pressed or inp.jump_pressed:
                self.start_new_game()

    # -----------------------------------------------------------------------
    # Rendering (256x240 logical NES canvas)
    # -----------------------------------------------------------------------
    def render_to_surface(self) -> pygame.Surface:
        surf = self.nes_surface

        if self.state == C.STATE_STAGE_INTRO:
            draw_stage_intro(surf, self.sprites, self.lives, self.score, self.coins, self.global_time)
            return surf

        if self.state == C.STATE_GAME_OVER:
            draw_game_over(surf, self.sprites, self.score, self.coins, self.global_time)
            return surf

        # Background fill
        surf.fill(self.zone.bg_color)
        cam_x = self.camera.int_x

        # 1. Scenery layer (hills, bushes, clouds)
        self._draw_scenery(surf, cam_x)

        # 2. Flagpole & Castle (behind Mario during castle entry, flag behind pole)
        if self.zone.flagpole_col is not None:
            self._draw_flagpole(surf, cam_x)
        if self.zone.castle_col is not None:
            self._draw_castle(surf, cam_x)

        # 3. Emerging powerups (drawn behind blocks so they smoothly rise out!)
        for item in self.powerups:
            if item.emerging:
                item.draw(surf, self.sprites, cam_x)

        # 4. If Mario is entering/exiting a pipe, draw Mario behind the pipe tiles!
        mario_behind_pipes = self.state in (C.STATE_PIPE_ENTER, C.STATE_PIPE_EXIT)
        if mario_behind_pipes:
            self.player.draw(surf, self.sprites, cam_x, self.global_time)

        # 5. Tilemap layer
        self._draw_tiles(surf, cam_x)

        # 6. Floating underground coins & popping block coins
        coin_frame = self.sprites.coin_spin[int(self.global_time * 8) % len(self.sprites.coin_spin)]
        for cx, cy in self.zone.floating_coins:
            sx = cx * C.TILE_SIZE - cam_x
            if -16 <= sx <= C.NES_WIDTH:
                surf.blit(coin_frame, (sx, cy * C.TILE_SIZE))
        for bc in self.block_coins:
            surf.blit(coin_frame, (int(bc.x) - cam_x, int(bc.y)))

        # 7. Active powerups, enemies, fireballs, brick shards
        for item in self.powerups:
            if not item.emerging:
                item.draw(surf, self.sprites, cam_x)
        for enemy in self.enemies:
            enemy.draw(surf, self.sprites, cam_x)
        for fb in self.fireballs:
            fb.draw(surf, self.sprites, cam_x)
        for shard in self.shards:
            surf.blit(self.sprites.brick_shard, (int(shard.x) - cam_x, int(shard.y)))

        # 8. Mario (in foreground during normal play & flagpole)
        if not mario_behind_pipes:
            pose_override = "climb" if (self.state == C.STATE_FLAGPOLE and self._flag_phase in ("slide", "hop")) else None
            self.player.draw(surf, self.sprites, cam_x, self.global_time, pose_override=pose_override)

        # 9. Fireworks & floating score popups
        for fw in self.fireworks:
            fw.draw(surf, cam_x)
        for sc in self.scores:
            self.sprites.font.render(
                surf, sc.text, int(sc.x) - cam_x, int(sc.y), sc.color, shadow=C.BLACK
            )

        # 10. HUD & state overlays
        draw_hud(
            surf,
            self.sprites,
            self.score,
            self.coins,
            self.time_left,
            self.global_time,
            show_time=(self.state != C.STATE_TITLE),
        )
        if self.state == C.STATE_TITLE:
            draw_title_screen(surf, self.sprites, self.high_score, self.global_time)
        elif self.state == C.STATE_PAUSED:
            draw_pause_overlay(surf, self.sprites, self.sound.muted)
        elif self.state == C.STATE_LEVEL_CLEAR:
            draw_level_clear_banner(surf, self.sprites, self.score, self.coins, self.global_time)

        return surf

    def _draw_scenery(self, surf: pygame.Surface, cam_x: int) -> None:
        sprite_map = {
            "hill_large": self.sprites.hill_large,
            "hill_small": self.sprites.hill_small,
            "bush_1": self.sprites.bush_1,
            "bush_2": self.sprites.bush_2,
            "bush_3": self.sprites.bush_3,
            "cloud_1": self.sprites.cloud_1,
            "cloud_2": self.sprites.cloud_2,
            "cloud_3": self.sprites.cloud_3,
        }
        for item in self.zone.scenery:
            img = sprite_map.get(item.kind)
            if img is None:
                continue
            sx = item.x - cam_x
            if sx + img.get_width() >= 0 and sx <= C.NES_WIDTH:
                surf.blit(img, (sx, item.y))

    def _draw_tiles(self, surf: pygame.Surface, cam_x: int) -> None:
        start_col = max(0, cam_x // C.TILE_SIZE)
        end_col = min(self.zone.width - 1, (cam_x + C.NES_WIDTH) // C.TILE_SIZE + 1)
        q_idx = int(self.global_time * 5.5) % len(self.sprites.question_frames)

        for row in range(self.zone.height):
            y_base = row * C.TILE_SIZE
            for col in range(start_col, end_col + 1):
                tile_id = self.zone.tiles[row][col]
                if tile_id in (C.TILE_EMPTY, C.TILE_HIDDEN):
                    continue
                if tile_id == C.TILE_QUESTION:
                    img = self.sprites.question_frames[q_idx]
                else:
                    img = self.sprites.tiles.get(tile_id)
                if img is None:
                    continue
                bump = self.zone.get_bump_offset(col, row)
                surf.blit(img, (col * C.TILE_SIZE - cam_x, y_base + bump))

    def _draw_flagpole(self, surf: pygame.Surface, cam_x: int) -> None:
        assert self.zone.flagpole_col is not None
        pole_x = self.zone.flagpole_col * C.TILE_SIZE + 7 - cam_x
        if pole_x < -24 or pole_x > C.NES_WIDTH + 24:
            return
        # Vertical pole from row 3 to row 12
        pygame.draw.rect(surf, C.POLE_GREEN, (pole_x, 3 * C.TILE_SIZE, 2, 9 * C.TILE_SIZE))
        pygame.draw.line(surf, C.POLE_DARK, (pole_x + 2, 3 * C.TILE_SIZE), (pole_x + 2, 12 * C.TILE_SIZE))
        # Finial ball at top
        pygame.draw.circle(surf, C.POLE_DARK, (pole_x + 1, 3 * C.TILE_SIZE - 2), 4)
        pygame.draw.circle(surf, C.POLE_GREEN, (pole_x, 3 * C.TILE_SIZE - 3), 3)
        # Pennant flag
        surf.blit(self.sprites.flag, (pole_x - 15, int(self.flag_y)))

    def _draw_castle(self, surf: pygame.Surface, cam_x: int) -> None:
        assert self.zone.castle_col is not None
        cx = self.zone.castle_col * C.TILE_SIZE - cam_x
        if cx + 80 < 0 or cx > C.NES_WIDTH:
            return
        # Victory castle flag rises behind upper parapet
        if self.state in (C.STATE_CASTLE_WALK, C.STATE_LEVEL_CLEAR) and self._flag_phase in ("tally", "fireworks", "done"):
            surf.blit(self.sprites.castle_flag, (cx + 32, int(self.castle_flag_y)))
        surf.blit(self.sprites.castle, (cx, 13 * C.TILE_SIZE - 80))


# ===========================================================================
# Interactive Window Runner
# ===========================================================================
def _blit_scaled_aspect(src: pygame.Surface, dst: pygame.Surface) -> None:
    """Blit 256x240 logical surface to any window size with crisp nearest-neighbor scaling."""
    dw, dh = dst.get_size()
    scale = min(dw / C.NES_WIDTH, dh / C.NES_HEIGHT)
    sw = max(1, int(round(C.NES_WIDTH * scale)))
    sh = max(1, int(round(C.NES_HEIGHT * scale)))
    scaled = pygame.transform.scale(src, (sw, sh))
    dst.fill(C.BLACK)
    dst.blit(scaled, ((dw - sw) // 2, (dh - sh) // 2))


def main() -> None:
    """Launch Super Mario Bros. World 1-1 in an interactive window."""
    pygame.init()
    pygame.display.set_caption(C.WINDOW_TITLE)

    fullscreen = False
    flags = pygame.RESIZABLE
    screen = pygame.display.set_mode((C.WINDOW_WIDTH, C.WINDOW_HEIGHT), flags)
    clock = pygame.time.Clock()

    game = SuperMarioGame(sound_enabled=True)

    # Set crisp Mushroom window icon
    pygame.display.set_icon(pygame.transform.scale(game.sprites.mushroom, (32, 32)))

    running = True
    while running:
        raw_dt = clock.tick(C.FPS) / 1000.0
        dt = min(raw_dt, 0.05)  # Clamp spikes for stable physics

        jump_pressed = False
        fire_pressed = False
        start_pressed = False
        pause_pressed = False
        restart_pressed = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_z, pygame.K_UP, pygame.K_w):
                    jump_pressed = True
                if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_x, pygame.K_j):
                    fire_pressed = True
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    start_pressed = True
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    pause_pressed = True
                if event.key == pygame.K_r:
                    restart_pressed = True
                if event.key == pygame.K_m:
                    game.sound.toggle_mute()
                if event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((C.WINDOW_WIDTH, C.WINDOW_HEIGHT), pygame.RESIZABLE)
            elif event.type == pygame.VIDEORESIZE and not fullscreen:
                screen = pygame.display.set_mode((max(256, event.w), max(240, event.h)), pygame.RESIZABLE)

        keys = pygame.key.get_pressed()
        inp = InputState(
            left=bool(keys[pygame.K_LEFT] or keys[pygame.K_a]),
            right=bool(keys[pygame.K_RIGHT] or keys[pygame.K_d]),
            down=bool(keys[pygame.K_DOWN] or keys[pygame.K_s]),
            run=bool(keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or keys[pygame.K_x] or keys[pygame.K_j]),
            jump_held=bool(keys[pygame.K_SPACE] or keys[pygame.K_z] or keys[pygame.K_UP] or keys[pygame.K_w]),
            jump_pressed=jump_pressed,
            fire_pressed=fire_pressed,
            start_pressed=start_pressed,
            pause_pressed=pause_pressed,
            restart_pressed=restart_pressed,
        )

        game.step(dt, inp)
        nes_frame = game.render_to_surface()
        _blit_scaled_aspect(nes_frame, screen)
        pygame.display.flip()

    pygame.quit()
