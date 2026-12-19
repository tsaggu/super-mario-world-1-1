"""Comprehensive headless test suite for Super Mario Bros. — World 1-1."""

from __future__ import annotations

import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from super_mario import constants as C
from super_mario.audio import SoundEngine
from super_mario.game import InputState, SuperMarioGame
from super_mario.level_data import build_underground_bonus, build_world_1_1


class TestWorld11Level(unittest.TestCase):
    def test_overworld_dimensions_and_landmarks(self) -> None:
        ow = build_world_1_1()
        self.assertEqual(ow.width, 212)
        self.assertEqual(ow.height, 15)
        self.assertEqual(ow.flagpole_col, 198)
        self.assertEqual(ow.castle_col, 202)
        # First ? coin block, first mushroom block, hidden 1-UP, 10-coin, starman
        self.assertEqual(ow.blocks[(16, 9)].content, C.CONTENT_COIN)
        self.assertEqual(ow.blocks[(21, 9)].content, C.CONTENT_MUSHROOM_OR_FLOWER)
        self.assertEqual(ow.get_tile(64, 8), C.TILE_HIDDEN)
        self.assertEqual(ow.blocks[(64, 8)].content, C.CONTENT_ONE_UP)
        self.assertEqual(ow.blocks[(94, 9)].content, C.CONTENT_MULTI_COIN)
        self.assertEqual(ow.blocks[(94, 9)].remaining_hits, 10)
        self.assertEqual(ow.blocks[(101, 9)].content, C.CONTENT_STAR)
        # Pits exist
        for pit_col in (69, 70, 86, 87, 88, 153, 154):
            self.assertEqual(ow.get_tile(pit_col, 13), C.TILE_EMPTY)
        # Pipe #4 warp to underground
        self.assertEqual(len(ow.warps), 1)
        self.assertEqual(ow.warps[0].entry_col, 57)
        self.assertEqual(ow.warps[0].target_zone, "underground")

    def test_underground_bonus_room(self) -> None:
        ug = build_underground_bonus()
        self.assertEqual(ug.width, 16)
        self.assertEqual(len(ug.floating_coins), 19)
        self.assertEqual(len(ug.warps), 1)
        self.assertEqual(ug.warps[0].target_zone, "overworld")
        self.assertTrue(ug.warps[0].exit_from_pipe)


class TestSoundSynthesis(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()

    def test_sound_engine_builds_all_sfx_and_bgm(self) -> None:
        se = SoundEngine(enabled=True)
        # Even under dummy audio driver, pygame mixer should build all sounds
        if se.enabled:
            for key in (
                "jump", "jump_big", "coin", "stomp", "bump", "brick",
                "powerup_spawn", "powerup", "1up", "pipe", "fireball",
                "kick", "flagpole", "stage_clear", "die", "game_over",
            ):
                self.assertIn(key, se.sfx)
            for track in ("overworld", "underground", "starman"):
                self.assertIn(track, se.bgm)
            self.assertTrue(se.toggle_mute())
            self.assertFalse(se.toggle_mute())


class TestSuperMarioGameplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()

    def _start_playing(self) -> SuperMarioGame:
        game = SuperMarioGame(sound_enabled=False)
        game.start_new_game()
        # Advance past stage intro
        for _ in range(130):
            game.step(C.DT, InputState())
        self.assertEqual(game.state, C.STATE_PLAYING)
        return game

    def test_title_to_playing_and_render(self) -> None:
        game = SuperMarioGame(sound_enabled=False)
        self.assertEqual(game.state, C.STATE_TITLE)
        surf = game.render_to_surface()
        self.assertEqual(surf.get_size(), (C.NES_WIDTH, C.NES_HEIGHT))

        game.step(C.DT, InputState(start_pressed=True))
        self.assertEqual(game.state, C.STATE_STAGE_INTRO)
        intro_surf = game.render_to_surface()
        self.assertEqual(intro_surf.get_size(), (C.NES_WIDTH, C.NES_HEIGHT))

    def test_movement_jump_and_camera_scroll(self) -> None:
        game = self._start_playing()
        start_x = game.player.x
        for _ in range(60):
            game.step(C.DT, InputState(right=True, run=True))
        self.assertGreater(game.player.x, start_x + 60)

        # Jump upward
        y_ground = game.player.y
        game.step(C.DT, InputState(jump_pressed=True, jump_held=True))
        for _ in range(15):
            game.step(C.DT, InputState(jump_held=True))
        self.assertLess(game.player.y, y_ground - 20)

    def test_question_block_coin_and_mushroom_powerup(self) -> None:
        game = self._start_playing()
        game.enemies.clear()
        # Position Mario under first ? block (col 16, row 9) and jump
        game.player.x = 16 * C.TILE_SIZE + 2
        game.player.set_bottom(13 * C.TILE_SIZE)
        game.step(C.DT, InputState(jump_pressed=True, jump_held=True))
        for _ in range(30):
            game.step(C.DT, InputState(jump_held=True))
        self.assertEqual(game.coins, 1)
        self.assertEqual(game.zone.get_tile(16, 9), C.TILE_USED)

        # Position Mario under Mushroom ? block (col 21, row 9) and jump
        game.player.x = 21 * C.TILE_SIZE + 2
        game.player.set_bottom(13 * C.TILE_SIZE)
        game.player.on_ground = True
        game.step(C.DT, InputState(jump_pressed=True, jump_held=True))
        for _ in range(30):
            game.step(C.DT, InputState(jump_held=True))
        self.assertTrue(any(p.kind == "mushroom" for p in game.powerups))

        # Let mushroom finish emerging naturally, then collect -> become Super Mario
        for _ in range(25):
            game.step(C.DT, InputState())
        mush = next(p for p in game.powerups if p.kind == "mushroom")
        self.assertFalse(mush.emerging)
        game.player.x = mush.x
        game.player.y = mush.y
        game.step(C.DT, InputState())
        self.assertEqual(game.player.state, "super")

    def test_starman_invincibility_defeats_enemy(self) -> None:
        game = self._start_playing()
        game.player.power_up("star")
        goomba = game.enemies[0]
        goomba.active = True
        game.player.x = goomba.x
        game.player.y = goomba.y
        game.step(C.DT, InputState())
        self.assertTrue(goomba.flipped)
        self.assertFalse(game.player.dead)

    def test_super_mario_smashes_brick_and_fire_mario_shoots(self) -> None:
        game = self._start_playing()
        game.player.power_up("mushroom")
        game.player.transform_timer = 0.0
        # Position under empty brick (col 20, row 9)
        game.player.x = 20 * C.TILE_SIZE + 2
        game.player.set_bottom(13 * C.TILE_SIZE)
        game.player.on_ground = True
        game.step(C.DT, InputState(jump_pressed=True, jump_held=True))
        for _ in range(30):
            game.step(C.DT, InputState(jump_held=True))
        self.assertEqual(game.zone.get_tile(20, 9), C.TILE_EMPTY)

        # Upgrade to Fire Mario and shoot a fireball
        game.player.power_up("flower")
        game.player.transform_timer = 0.0
        self.assertEqual(game.player.state, "fire")
        game.step(C.DT, InputState(fire_pressed=True))
        self.assertEqual(len(game.fireballs), 1)

    def test_hidden_1up_block(self) -> None:
        game = self._start_playing()
        game.player.x = 64 * C.TILE_SIZE + 2
        game.player.set_bottom(12 * C.TILE_SIZE)
        game.player.on_ground = True
        game.camera.reset(58 * C.TILE_SIZE)
        game.step(C.DT, InputState(jump_pressed=True, jump_held=True))
        for _ in range(30):
            game.step(C.DT, InputState(jump_held=True))
        self.assertEqual(game.zone.get_tile(64, 8), C.TILE_USED)
        self.assertTrue(any(p.kind == "1up" for p in game.powerups))

    def test_goomba_stomp_and_koopa_shell_kick(self) -> None:
        game = self._start_playing()
        goomba = game.enemies[0]
        goomba.active = True
        # Drop Mario onto Goomba from above
        game.player.x = goomba.x
        game.player.y = goomba.y - game.player.height - 2
        game.player.vy = 140.0
        game.step(C.DT, InputState())
        self.assertTrue(goomba.squished)
        self.assertGreater(game.score, 0)

        # Find Koopa and stomp -> shell -> kick
        koopa = next(e for e in game.enemies if e.kind == "koopa")
        koopa.active = True
        game.camera.reset(koopa.x - 100)
        game.player.x = koopa.x
        game.player.y = koopa.y - game.player.height - 2
        game.player.vy = 140.0
        game.step(C.DT, InputState())
        self.assertTrue(koopa.in_shell)
        self.assertFalse(koopa.shell_moving)

        # Walk into stationary shell to kick it
        game.player.x = koopa.x - game.player.WIDTH + 3
        game.player.y = koopa.y
        game.player.vy = 0.0
        game.step(C.DT, InputState(right=True))
        self.assertTrue(koopa.shell_moving)
        self.assertGreater(koopa.vx, 0)

    def test_warp_pipe_to_underground_and_back(self) -> None:
        game = self._start_playing()
        # Stand on top of Pipe #4 (col 57, row 9) and press Down
        game.player.x = 57 * C.TILE_SIZE + 10
        game.player.set_bottom(9 * C.TILE_SIZE)
        game.player.on_ground = True
        game.camera.reset(52 * C.TILE_SIZE)

        game.step(C.DT, InputState(down=True))
        self.assertEqual(game.state, C.STATE_PIPE_ENTER)
        for _ in range(60):
            game.step(C.DT, InputState())
        self.assertEqual(game.state, C.STATE_PLAYING)
        self.assertEqual(game.zone.name, "underground")

        # Now walk right into the horizontal exit pipe (col 13, row 11)
        game.player.x = 13 * C.TILE_SIZE - game.player.WIDTH
        game.player.set_bottom(13 * C.TILE_SIZE)
        game.player.on_ground = True
        game.step(C.DT, InputState(right=True))
        self.assertEqual(game.state, C.STATE_PIPE_ENTER)
        for _ in range(120):
            game.step(C.DT, InputState())
        self.assertEqual(game.state, C.STATE_PLAYING)
        self.assertEqual(game.zone.name, "overworld")
        self.assertAlmostEqual(game.player.x, 163 * C.TILE_SIZE + 8 - game.player.WIDTH * 0.5, delta=4)

    def test_flagpole_and_course_clear(self) -> None:
        game = self._start_playing()
        # Move Mario right onto the Flagpole (col 198)
        game.camera.reset(190 * C.TILE_SIZE)
        game.player.x = 198 * C.TILE_SIZE + 4
        game.player.y = 5 * C.TILE_SIZE
        game.step(C.DT, InputState(right=True))
        self.assertEqual(game.state, C.STATE_FLAGPOLE)

        # Simulate entire slide -> castle walk -> time tally -> fireworks -> clear
        for _ in range(900):
            game.step(C.DT, InputState())
            if game.state == C.STATE_LEVEL_CLEAR:
                break
        self.assertEqual(game.state, C.STATE_LEVEL_CLEAR)
        self.assertEqual(game.time_left, 0)
        self.assertGreater(game.score, 5000)

    def test_pit_death_and_game_over(self) -> None:
        game = self._start_playing()
        game.lives = 1
        game.player.y = game.zone.pixel_height + 20
        game.step(C.DT, InputState())
        self.assertEqual(game.state, C.STATE_DYING)
        for _ in range(180):
            game.step(C.DT, InputState())
        self.assertEqual(game.state, C.STATE_GAME_OVER)


if __name__ == "__main__":
    unittest.main()
