# Super Mario Bros. — World 1-1 (Python)

A complete, self-contained Python recreation of the original **Super Mario Bros. (1985) — World 1-1**, built with procedural NES pixel art and a pure-Python 8-bit chiptune audio synthesizer (zero external image or audio assets required).

## Quick Start

From the `super_mario_bros/` directory:

```bash
python3 play.py
```

Or run as an installed Python package / CLI command:

```bash
pip install -e .
super-mario-1-1
# or:
python3 -m super_mario
```

## Controls

| Action | Keys |
| --- | --- |
| Move Left / Right | `Left` / `Right` or `A` / `D` |
| Jump (hold longer for higher jump) | `Space`, `Z`, `Up`, or `W` |
| Run / Throw Fireballs (Fire Mario) | `Shift`, `X`, or `J` |
| Crouch / Enter Warp Pipe #4 | `Down` or `S` |
| Start / Confirm | `Enter` or `Space` |
| Pause / Controls Help | `P` or `Esc` |
| Mute / Unmute Audio | `M` |
| Quick Restart | `R` |
| Toggle Fullscreen | `F11` |

## Included World 1-1 Features

- **Authentic 212-tile World 1-1 Layout**: Opening `?` block cluster with Super Mushroom, all 4 escalating pipes, 3 pits, upper brick skywalk, 10-coin brick block, hidden 1-UP Green Mushroom block (col 64), Starman brick block (col 101), `?` pyramid, all 3 staircases, Flagpole, and end-of-level Castle.
- **Secret Underground Bonus Coin Room**: Press `Down` on the 4th green pipe to warp underground, collect 19 floating coins, and exit through the horizontal pipe right back onto the overworld at Pipe #5!
- **All Classic Power-Ups**: Small Mario, Super Mario (smashes bricks), Fire Mario (bouncing fireballs), Starman (rainbow invincibility), and 1-UP Mushroom (+ extra life at 100 coins).
- **Classic Enemies & Combos**: 16 Goombas + the Green Koopa Troopa whose shell can be kicked to bowl down rows of enemies with escalating NES combo scores (`100` → `8000`).
- **Flagpole & Castle Celebration**: Height-based flagpole bonus (`100` to `5000`), castle walk, rapid time-bonus tally, rising castle flag, and celebratory fireworks.
- **Procedural NES Pixel Art & 8-bit Audio**: Authentic 256×240 logical resolution scaled cleanly to 768×720 (resizable + fullscreen) with synthesized square/triangle/noise sound effects and Overworld, Underground, and Starman chiptune tracks.

## Running Automated Tests

```bash
python3 -m unittest discover -s tests -v
```
