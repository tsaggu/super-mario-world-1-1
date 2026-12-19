"""Procedural NES-style pixel art sprite library and 8x8 bitmap font.

Every sprite is built directly from pixel matrices and palettes onto pygame
Surfaces so the game requires zero external image assets and renders crisp
pixel art at any integer scale.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple
import pygame

from . import constants as C

Color = Tuple[int, int, int]
Palette = Dict[str, Optional[Color]]


def _draw_pattern(pattern: List[str], palette: Palette) -> pygame.Surface:
    """Create an RGBA Surface from an ASCII art pixel matrix and color map."""
    height = len(pattern)
    width = max(len(row) for row in pattern)
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    surf.fill((0, 0, 0, 0))
    for y, row in enumerate(pattern):
        for x, ch in enumerate(row):
            col = palette.get(ch)
            if col is not None:
                surf.set_at((x, y), (*col, 255))
    return surf


def _flip_x(surf: pygame.Surface) -> pygame.Surface:
    return pygame.transform.flip(surf, True, False)


# ===========================================================================
# 8x8 NES-style Pixel Bitmap Font
# ===========================================================================
_FONT_GLYPHS: Dict[str, List[str]] = {
    "A": [
        "..XXXX..",
        ".XX..XX.",
        "XX....XX",
        "XXXXXXXX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "........",
    ],
    "B": [
        "XXXXXXX.",
        "XX....XX",
        "XX....XX",
        "XXXXXXX.",
        "XX....XX",
        "XX....XX",
        "XXXXXXX.",
        "........",
    ],
    "C": [
        "..XXXXX.",
        ".XX...XX",
        "XX......",
        "XX......",
        "XX......",
        ".XX...XX",
        "..XXXXX.",
        "........",
    ],
    "D": [
        "XXXXXX..",
        "XX...XX.",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XX...XX.",
        "XXXXXX..",
        "........",
    ],
    "E": [
        "XXXXXXXX",
        "XX......",
        "XX......",
        "XXXXXX..",
        "XX......",
        "XX......",
        "XXXXXXXX",
        "........",
    ],
    "F": [
        "XXXXXXXX",
        "XX......",
        "XX......",
        "XXXXXX..",
        "XX......",
        "XX......",
        "XX......",
        "........",
    ],
    "G": [
        "..XXXXX.",
        ".XX...XX",
        "XX......",
        "XX..XXXX",
        "XX....XX",
        ".XX...XX",
        "..XXXXX.",
        "........",
    ],
    "H": [
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XXXXXXXX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "........",
    ],
    "I": [
        ".XXXXXX.",
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        ".XXXXXX.",
        "........",
    ],
    "J": [
        "..XXXXXX",
        ".....XX.",
        ".....XX.",
        ".....XX.",
        "XX...XX.",
        "XX...XX.",
        ".XXXXX..",
        "........",
    ],
    "K": [
        "XX...XX.",
        "XX..XX..",
        "XX.XX...",
        "XXXX....",
        "XX.XX...",
        "XX..XX..",
        "XX...XX.",
        "........",
    ],
    "L": [
        "XX......",
        "XX......",
        "XX......",
        "XX......",
        "XX......",
        "XX......",
        "XXXXXXXX",
        "........",
    ],
    "M": [
        "XX....XX",
        "XXX..XXX",
        "XXXXXXXX",
        "XX.XX.XX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "........",
    ],
    "N": [
        "XX....XX",
        "XXX...XX",
        "XXXX..XX",
        "XX.XX.XX",
        "XX..XXXX",
        "XX...XXX",
        "XX....XX",
        "........",
    ],
    "O": [
        ".XXXXXX.",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        ".XXXXXX.",
        "........",
    ],
    "P": [
        "XXXXXXX.",
        "XX....XX",
        "XX....XX",
        "XXXXXXX.",
        "XX......",
        "XX......",
        "XX......",
        "........",
    ],
    "Q": [
        ".XXXXXX.",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XX.XX.XX",
        "XX..XXX.",
        ".XXXXX.X",
        "........",
    ],
    "R": [
        "XXXXXXX.",
        "XX....XX",
        "XX....XX",
        "XXXXXXX.",
        "XX..XX..",
        "XX...XX.",
        "XX....XX",
        "........",
    ],
    "S": [
        ".XXXXXX.",
        "XX....XX",
        "XX......",
        ".XXXXXX.",
        "......XX",
        "XX....XX",
        ".XXXXXX.",
        "........",
    ],
    "T": [
        "XXXXXXXX",
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        "........",
    ],
    "U": [
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        ".XXXXXX.",
        "........",
    ],
    "V": [
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XX....XX",
        ".XX..XX.",
        "..XXXX..",
        "...XX...",
        "........",
    ],
    "W": [
        "XX....XX",
        "XX....XX",
        "XX....XX",
        "XX.XX.XX",
        "XXXXXXXX",
        "XXX..XXX",
        "XX....XX",
        "........",
    ],
    "X": [
        "XX....XX",
        ".XX..XX.",
        "..XXXX..",
        "...XX...",
        "..XXXX..",
        ".XX..XX.",
        "XX....XX",
        "........",
    ],
    "Y": [
        "XX....XX",
        ".XX..XX.",
        "..XXXX..",
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        "........",
    ],
    "Z": [
        "XXXXXXXX",
        ".....XX.",
        "....XX..",
        "...XX...",
        "..XX....",
        ".XX.....",
        "XXXXXXXX",
        "........",
    ],
    "0": [
        ".XXXXXX.",
        "XX...XXX",
        "XX..XXXX",
        "XX.XX.XX",
        "XXXX..XX",
        "XXX...XX",
        ".XXXXXX.",
        "........",
    ],
    "1": [
        "...XX...",
        "..XXX...",
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        ".XXXXXX.",
        "........",
    ],
    "2": [
        ".XXXXXX.",
        "XX....XX",
        "......XX",
        "..XXXXX.",
        ".XX.....",
        "XX......",
        "XXXXXXXX",
        "........",
    ],
    "3": [
        ".XXXXXX.",
        "XX....XX",
        "......XX",
        "..XXXXX.",
        "......XX",
        "XX....XX",
        ".XXXXXX.",
        "........",
    ],
    "4": [
        "....XXX.",
        "...XXXX.",
        "..XX.XX.",
        ".XX..XX.",
        "XXXXXXXX",
        ".....XX.",
        ".....XX.",
        "........",
    ],
    "5": [
        "XXXXXXXX",
        "XX......",
        "XXXXXXX.",
        "......XX",
        "......XX",
        "XX....XX",
        ".XXXXXX.",
        "........",
    ],
    "6": [
        "..XXXXX.",
        ".XX.....",
        "XX......",
        "XXXXXXX.",
        "XX....XX",
        "XX....XX",
        ".XXXXXX.",
        "........",
    ],
    "7": [
        "XXXXXXXX",
        "XX....XX",
        ".....XX.",
        "....XX..",
        "...XX...",
        "...XX...",
        "...XX...",
        "........",
    ],
    "8": [
        ".XXXXXX.",
        "XX....XX",
        "XX....XX",
        ".XXXXXX.",
        "XX....XX",
        "XX....XX",
        ".XXXXXX.",
        "........",
    ],
    "9": [
        ".XXXXXX.",
        "XX....XX",
        "XX....XX",
        ".XXXXXXX",
        "......XX",
        ".....XX.",
        ".XXXXX..",
        "........",
    ],
    "-": [
        "........",
        "........",
        "........",
        ".XXXXXX.",
        "........",
        "........",
        "........",
        "........",
    ],
    ".": [
        "........",
        "........",
        "........",
        "........",
        "........",
        "..XX....",
        "..XX....",
        "........",
    ],
    "!": [
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        "...XX...",
        "........",
        "...XX...",
        "........",
    ],
    ":": [
        "........",
        "...XX...",
        "...XX...",
        "........",
        "...XX...",
        "...XX...",
        "........",
        "........",
    ],
    "/": [
        "......XX",
        ".....XX.",
        "....XX..",
        "...XX...",
        "..XX....",
        ".XX.....",
        "XX......",
        "........",
    ],
    "×": [
        "........",
        ".XX..XX.",
        "..XXXX..",
        "...XX...",
        "..XXXX..",
        ".XX..XX.",
        "........",
        "........",
    ],
    "*": [
        "...XX...",
        "XX.XX.XX",
        ".XXXXXX.",
        "..XXXX..",
        ".XXXXXX.",
        "XX.XX.XX",
        "...XX...",
        "........",
    ],
    "+": [
        "........",
        "...XX...",
        "...XX...",
        ".XXXXXX.",
        "...XX...",
        "...XX...",
        "........",
        "........",
    ],
    "(": [
        "....XX..",
        "...XX...",
        "..XX....",
        "..XX....",
        "..XX....",
        "...XX...",
        "....XX..",
        "........",
    ],
    ")": [
        "..XX....",
        "...XX...",
        "....XX..",
        "....XX..",
        "....XX..",
        "...XX...",
        "..XX....",
        "........",
    ],
    ",": [
        "........",
        "........",
        "........",
        "........",
        "........",
        "...XX...",
        "...XX...",
        "..XX....",
    ],
    " ": [
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
    ],
}


class PixelFont:
    """Crisp 8x8 NES-style bitmap font renderer with caching."""

    def __init__(self) -> None:
        self._cache: Dict[Tuple[str, Color, int], pygame.Surface] = {}

    def _get_glyph(self, ch: str, color: Color, scale: int) -> pygame.Surface:
        key = (ch, color, scale)
        if key not in self._cache:
            pattern = _FONT_GLYPHS.get(ch.upper(), _FONT_GLYPHS[" "])
            surf = _draw_pattern(pattern, {"X": color})
            if scale != 1:
                surf = pygame.transform.scale(surf, (8 * scale, 8 * scale))
            self._cache[key] = surf
        return self._cache[key]

    def render(
        self,
        surface: pygame.Surface,
        text: str,
        x: int,
        y: int,
        color: Color = C.WHITE,
        scale: int = 1,
        shadow: Optional[Color] = None,
        align: str = "left",
    ) -> None:
        step = 8 * scale
        total_w = len(text) * step
        if align == "center":
            x -= total_w // 2
        elif align == "right":
            x -= total_w

        if shadow is not None:
            for i, ch in enumerate(text):
                if ch != " ":
                    g = self._get_glyph(ch, shadow, scale)
                    surface.blit(g, (x + i * step + scale, y + scale))

        for i, ch in enumerate(text):
            if ch != " ":
                g = self._get_glyph(ch, color, scale)
                surface.blit(g, (x + i * step, y))


# ===========================================================================
# Mario Pixel Art Matrices (16x16 Small, 16x32 Super/Fire)
# Legend: R = primary/red, B = brown/overalls, S = skin, K = black/eyes
# ===========================================================================
_SMALL_MARIO_IDLE = [
    "....RRRRR.......",
    "...RRRRRRRRR....",
    "...BBBSSSKS.....",
    "..BSBSSSSKSS....",
    "..BSBBSSSSKSSS..",
    "..BBSSSSSKKKK...",
    "....SSSSSSSS....",
    "...BBRBBB.......",
    "..BBBRBBRBBB....",
    ".BBBBRRRRBBBB...",
    ".SSBRSRRRSBSS...",
    ".SSSRRRRRRSSS...",
    ".SSRRRRRRRRSS...",
    "...RRR..RRR.....",
    "..BBB....BBB....",
    ".BBBB....BBBB...",
]

_SMALL_MARIO_WALK1 = [
    ".....RRRRR......",
    "....RRRRRRRRR...",
    "....BBBSSSKS....",
    "...BSBSSSSKSS...",
    "...BSBBSSSSKSSS.",
    "...BBSSSSSKKKK..",
    ".....SSSSSSSS...",
    "....BBRBBBB.....",
    "...BBBRBBRBB....",
    "..SSBBBBRRRBB...",
    "..SSSRRRRRRBB...",
    "...SSRRRRRR.....",
    "....RRRRRRR.....",
    "...RRR...RRR....",
    "..BBB.....BBB...",
    "..BBBB..........",
]

_SMALL_MARIO_WALK2 = [
    "....RRRRR.......",
    "...RRRRRRRRR....",
    "...BBBSSSKS.....",
    "..BSBSSSSKSS....",
    "..BSBBSSSSKSSS..",
    "..BBSSSSSKKKK...",
    "....SSSSSSSS....",
    "....BBRBB.......",
    "...BBBRRBB......",
    "...BBBRRRBB.....",
    "...SSRSRSSB.....",
    "....SRRRRS......",
    "....RRRRRR......",
    "....RRR.RRR.....",
    "....BBB..BBB....",
    "....BBBB.BBBB...",
]

_SMALL_MARIO_WALK3 = [
    ".....RRRRR......",
    "....RRRRRRRRR...",
    "....BBBSSSKS....",
    "...BSBSSSSKSS...",
    "...BSBBSSSSKSSS.",
    "...BBSSSSSKKKK..",
    ".....SSSSSSSS...",
    "...BBBBRBBB.....",
    "..BBBBBRRBBBB...",
    ".SSBBBRRRRBBSS..",
    ".SSSRRRRRRRRSS..",
    "...RRRRRRRR.....",
    "..RRR....RRR....",
    ".BBB......BBB...",
    ".BBB......BBBB..",
    "................",
]

_SMALL_MARIO_JUMP = [
    "............SSS.",
    "....RRRRR...SSS.",
    "...RRRRRRRRRBBB.",
    "...BBBSSSKS.BBB.",
    "..BSBSSSSKSSBB..",
    "..BSBBSSSSKSSB..",
    "..BBSSSSSKKKKB..",
    "....SSSSSSSSB...",
    "..BBBRBBRBBBB...",
    ".BBBBRRRRBBB....",
    "SSBBBRSRRRSB....",
    "SSSRRRRRRRRB....",
    "..RRRRRRRRRRBB..",
    ".RRRR....RRRBBB.",
    ".BBB........BBB.",
    "................",
]

_SMALL_MARIO_SKID = [
    ".....RRRRR......",
    "....RRRRRRRRR...",
    "....SSKSSSBBB...",
    "...SSKSSSSBSB...",
    "..SSSKSSSSBBSB..",
    "...KKKKSSSSBB...",
    "....SSSSSSSS....",
    "....BBBRBBB.....",
    "...BBBRRBBBB....",
    "..SSBRRRRBBSS...",
    "..SSRRRRRRRSS...",
    "....RRRRRRRR....",
    "...RRR...RRR....",
    "..BBBB....BBB...",
    ".BBBB.....BBB...",
    "................",
]

_SMALL_MARIO_CLIMB = [
    "....RRRRR.......",
    "...RRRRRRRRR....",
    "...BBBSSSKS.....",
    "..BSBSSSSKSS....",
    "..BSBBSSSSKSSS..",
    "..BBSSSSSKKKK...",
    "....SSSSSSSS....",
    "...BBBRBBB.SS...",
    "..BBBRRBBB.SS...",
    "..BBRRRRRBBB....",
    "..BBRRRRRBB.....",
    "...RRRRRRR......",
    "...RRR..RR......",
    "...BBB..BBB.....",
    "..BBBB...BBB....",
    "................",
]

_SMALL_MARIO_DEAD = [
    ".....RRRRR......",
    "....RRRRRRR.....",
    "...BBBBBBBBB....",
    "..BSBKSKSKBSB...",
    "..BSSSSSSSSSB...",
    "..BBSSKKKSSBB...",
    "...SSSSSSSSS....",
    ".SS.BBRRBB..SS..",
    "SS.BBBRRBBB..SS.",
    "SS.BBRRRRBB..SS.",
    "...BBRRRRBB.....",
    "...RRRRRRRR.....",
    "..RRRR..RRRR....",
    "..BBB....BBB....",
    ".BBBB....BBBB...",
    "................",
]

_SUPER_MARIO_IDLE = [
    ".....RRRRRR.....",
    "....RRRRRRRRRR..",
    "....BBBBSSSK....",
    "...BSBSSSSSKSS..",
    "...BSBBSSSSKSSS.",
    "...BBSSSSSSKKKK.",
    ".....SSSSSSSSS..",
    ".....SSSSSSSS...",
    "....BBBRBBBB....",
    "...BBBBRBBBBB...",
    "..BBBBBRRBBBBB..",
    "..BBBBBRRBBBBB..",
    ".BBBBRRRRRRBBBB.",
    ".SSBBBRRRRBBBSS.",
    ".SSSBBRSRRBBSSS.",
    ".SSSRRRRRRRRSSS.",
    ".SS.RRRRRRRR.SS.",
    "....RRRRRRRR....",
    "....RRRRRRRR....",
    "...RRRRRRRRRR...",
    "...RRRR..RRRR...",
    "...RRRR..RRRR...",
    "..RRRR....RRRR..",
    "..RRRR....RRRR..",
    "..RRR......RRR..",
    "..BBB......BBB..",
    ".BBBB......BBBB.",
    ".BBBB......BBBB.",
    "................",
    "................",
    "................",
    "................",
]

# Align super mario feet to bottom of 32px sprite
def _pad_bottom_32(rows: List[str]) -> List[str]:
    trimmed = [r for r in rows if any(c != "." for c in r)]
    pad = 32 - len(trimmed)
    return ["." * 16] * max(0, pad) + trimmed[:32]


_SUPER_MARIO_IDLE_32 = _pad_bottom_32(_SUPER_MARIO_IDLE)

_SUPER_MARIO_WALK1_32 = _pad_bottom_32([
    ".....RRRRRR.....",
    "....RRRRRRRRRR..",
    "....BBBBSSSK....",
    "...BSBSSSSSKSS..",
    "...BSBBSSSSKSSS.",
    "...BBSSSSSSKKKK.",
    ".....SSSSSSSSS..",
    ".....SSSSSSSS...",
    "....BBBRBBBB....",
    "...BBBBRBBBB....",
    "..SSBBBRRBBBB...",
    "..SSSBBRRRBBB...",
    "...SSRRRRRRBB...",
    "....RRRRRRRR....",
    "....RRRRRRRR....",
    "....RRRRRRRR....",
    "...RRRRRRRRRR...",
    "...RRRR..RRRR...",
    "..RRRR....RRRR..",
    "..RRR......RRR..",
    ".BBBB......BBB..",
    ".BBBB......BBBB.",
    "............BBB.",
])

_SUPER_MARIO_WALK2_32 = _pad_bottom_32([
    ".....RRRRRR.....",
    "....RRRRRRRRRR..",
    "....BBBBSSSK....",
    "...BSBSSSSSKSS..",
    "...BSBBSSSSKSSS.",
    "...BBSSSSSSKKKK.",
    ".....SSSSSSSSS..",
    ".....SSSSSSSS...",
    ".....BBRBBB.....",
    "....BBBRBBBB....",
    "....BBBRRBBB....",
    "...SSBRRRRBB....",
    "...SSSRSRSSB....",
    "....SRRRRRRS....",
    "....RRRRRRRR....",
    "....RRRRRRRR....",
    "....RRRRRRRR....",
    "....RRR..RRR....",
    "....RRR..RRR....",
    "....BBB..BBB....",
    "....BBBB.BBBB...",
    "....BBBB.BBBB...",
])

_SUPER_MARIO_JUMP_32 = _pad_bottom_32([
    "............SSS.",
    ".....RRRRRR.SSS.",
    "....RRRRRRRRRBB.",
    "....BBBBSSSKBBB.",
    "...BSBSSSSSKSSB.",
    "...BSBBSSSSKSSB.",
    "...BBSSSSSSKKKB.",
    ".....SSSSSSSSSB.",
    "....BBBRBBBBBB..",
    "...BBBBRRBBBB...",
    "..BBBBBRRRBBB...",
    ".SSBBBRRRRBB....",
    ".SSSRRRRRRRBB...",
    "..SSRRRRRRRRBB..",
    "....RRRRRRRRRR..",
    "...RRRRRRRRRRR..",
    "..RRRRR...RRRRR.",
    ".RRRRR.....RRRR.",
    ".BBBB......BBBB.",
    ".BBBB.......BBB.",
    "................",
])

_SUPER_MARIO_CROUCH_32 = _pad_bottom_32([
    ".....RRRRRR.....",
    "....RRRRRRRRRR..",
    "....BBBBSSSK....",
    "...BSBSSSSSKSS..",
    "...BSBBSSSSKSSS.",
    "...BBSSSSSSKKKK.",
    ".....SSSSSSSSS..",
    "...BBBBBRBBBB...",
    "..BBBBRRRRBBBB..",
    ".SSBBBRRRRBBBSS.",
    ".SSSRRRRRRRRSSS.",
    "..RRRRRRRRRRRR..",
    "..RRRR....RRRR..",
    ".BBBB......BBBB.",
    ".BBBB......BBBB.",
])

_SUPER_MARIO_SKID_32 = _pad_bottom_32([
    ".....RRRRRR.....",
    "....RRRRRRRRRR..",
    "....KSSSBBBB....",
    "..SSKSSSSSBSB...",
    ".SSSKSSSSBBSB...",
    ".KKKKSSSSSSBB...",
    "..SSSSSSSSS.....",
    "...SSSSSSSS.....",
    "....BBBBRBBB....",
    "...BBBBBRBBBB...",
    "..SSBBBRRBBBB...",
    "..SSSRRRRRBBSS..",
    "....RRRRRRRRSS..",
    "....RRRRRRRR....",
    "...RRRRRRRRRR...",
    "..RRRR....RRRR..",
    "..RRR......RRR..",
    ".BBBB......BBB..",
    ".BBBB......BBBB.",
])

# ===========================================================================
# Enemies: Goomba & Koopa Troopa
# ===========================================================================
_GOOMBA_WALK1 = [
    "......BBBB......",
    ".....BBBBBB.....",
    "....BBBBBBBB....",
    "...BBBBBBBBBB...",
    "..BBKBBBBBBKBB..",
    "..BBKKBBBBKKBB..",
    "..BKKWBBBBWKKB..",
    ".BBKKWBBBBWKKBB.",
    ".BBBBBBBBBBBBBB.",
    ".BBBBBBBBBBBBBB.",
    "....TTTTTTTT....",
    "...TTTTTTTTTT...",
    "...TTTTTTTTTT...",
    "..KKKK..TTTT....",
    ".KKKKKK..KKKK...",
    ".KKKKKK..KKKK...",
]

_GOOMBA_WALK2 = [
    "......BBBB......",
    ".....BBBBBB.....",
    "....BBBBBBBB....",
    "...BBBBBBBBBB...",
    "..BBKBBBBBBKBB..",
    "..BBKKBBBBKKBB..",
    "..BKKWBBBBWKKB..",
    ".BBKKWBBBBWKKBB.",
    ".BBBBBBBBBBBBBB.",
    ".BBBBBBBBBBBBBB.",
    "....TTTTTTTT....",
    "...TTTTTTTTTT...",
    "...TTTTTTTTTT...",
    "....TTTT..KKKK..",
    "...KKKK..KKKKKK.",
    "...KKKK..KKKKKK.",
]

_GOOMBA_SQUISHED = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "..BBBBBBBBBBBB..",
    ".BBKKBBBBBBKKBB.",
    "BBBBBBBBBBBBBBBB",
    "BBBBBBBBBBBBBBBB",
    ".TTTTTTTTTTTTTT.",
    "..KKKK....KKKK..",
]

_KOOPA_WALK1 = [
    "..........YYYY..",
    ".........YYYYYY.",
    "........YYWKWYY.",
    "........YYWKWYY.",
    "........YYYYYYYY",
    ".........YYYYYY.",
    "....GGGG..YYYY..",
    "...GLLGGG.YYY...",
    "..GGLLGGGGYY....",
    ".GGLGLLGGGGY....",
    ".GGLGLLGGGGY....",
    ".GGLLGGGGGG.....",
    "..GGWWGGGG......",
    "...WWWWWW.......",
    "..YYYY.YYYY.....",
    ".YYYY...YYYY....",
]

_KOOPA_WALK2 = [
    "..........YYYY..",
    ".........YYYYYY.",
    "........YYWKWYY.",
    "........YYWKWYY.",
    "........YYYYYYYY",
    ".........YYYYYY.",
    "....GGGG..YYYY..",
    "...GLLGGG.YYY...",
    "..GGLLGGGGYY....",
    ".GGLGLLGGGGY....",
    ".GGLGLLGGGGY....",
    ".GGLLGGGGGG.....",
    "..GGWWGGGG......",
    "...WWWWWW.......",
    "....YYYYYYYY....",
    "...YYYY..YYYY...",
]

_KOOPA_SHELL = [
    "................",
    "................",
    "................",
    ".....GGGGGG.....",
    "...GGLLGGLLGG...",
    "..GGLLGLLGLLGG..",
    ".GGGLGLLLLGLGGG.",
    ".GGGGLLLLLLGGGG.",
    ".GGLGLLLLLLGLGG.",
    ".GGGGGGGGGGGGGG.",
    ".GGWWWWWWWWWWGG.",
    "..WWWWWWWWWWWW..",
    "..WWWWWWWWWWWW..",
    "...GGGGGGGGGG...",
    "................",
    "................",
]

_KOOPA_SHELL_WAKE = [
    "................",
    "................",
    "................",
    ".....GGGGGG.....",
    "...GGLLGGLLGG...",
    "..GGLLGLLGLLGG..",
    ".GGGLGLLLLGLGGG.",
    ".GGGGLLLLLLGGGG.",
    ".GGLGLLLLLLGLGG.",
    ".GGGGGGGGGGGGGG.",
    ".GGWWWWWWWWWWGG.",
    "..WWWWWWWWWWWW..",
    ".YYWWWWWWWWWWYY.",
    "YYYGGGGGGGGGGYYY",
    "................",
    "................",
]

# ===========================================================================
# Power-ups & Collectibles
# ===========================================================================
_MUSHROOM = [
    ".....RRRRRR.....",
    "...RRRRRRRRRR...",
    "..RRWWRRRRWWWR..",
    ".RRWWWWRRWWWWWR.",
    ".RWWWWWRRWWWWWR.",
    "RRWWWWWRRWWWWWRR",
    "RRRWWWRRRRWWWRRR",
    "RRRRRRRRRRRRRRRR",
    "RRRRRRRRRRRRRRRR",
    ".RRRRRRRRRRRRRR.",
    "...TTTTTTTTTT...",
    "...TTKT..TKTT...",
    "...TTKT..TKTT...",
    "...TTTTTTTTTT...",
    "....TTTTTTTT....",
    "................",
]

_FIRE_FLOWER_1 = [
    "....OOOOOOOO....",
    "..OORRRRRRRROO..",
    ".OORWWWWWWWWROO.",
    ".ORWWKWWWWKWWRO.",
    ".ORWWKWWWWKWWRO.",
    ".OORWWWWWWWWROO.",
    "..OORRRRRRRROO..",
    "....OOOOOOOO....",
    ".......GG.......",
    "..GGG..GG..GGG..",
    "..GGGG.GG.GGGG..",
    "...GGGGGGGGGG...",
    "....GGGGGGGG....",
    ".....GGGGGG.....",
    ".......GG.......",
    "................",
]

_FIRE_FLOWER_2 = [
    "....YYYYYYYY....",
    "..YYOOOOOOOOYY..",
    ".YYOWWWWWWWWOYY.",
    ".YOWWKWWWWKWWOY.",
    ".YOWWKWWWWKWWOY.",
    ".YYOWWWWWWWWOYY.",
    "..YYOOOOOOOOYY..",
    "....YYYYYYYY....",
    ".......GG.......",
    "..GGG..GG..GGG..",
    "..GGGG.GG.GGGG..",
    "...GGGGGGGGGG...",
    "....GGGGGGGG....",
    ".....GGGGGG.....",
    ".......GG.......",
    "................",
]

_STAR_1 = [
    ".......YY.......",
    ".......YY.......",
    "......YYYY......",
    "......YYYY......",
    ".....YYYYYY.....",
    ".YYYYYYYYYYYYYY.",
    "..YYYYYYYYYYYY..",
    "...YYYKYYKYYY...",
    "....YYKYYKYY....",
    "....YYYYYYYY....",
    "...YYYYYYYYYY...",
    "...YYYY..YYYY...",
    "..YYYY....YYYY..",
    "..YYY......YYY..",
    ".YY..........YY.",
    "................",
]

_COIN_FRAMES = [
    [
        ".....GGGGGG.....",
        "....GGYYYYGG....",
        "...GGYSSSSYGG...",
        "...GYSSGGSSYG...",
        "...GYSS..SSYG...",
        "...GYSS..SSYG...",
        "...GYSS..SSYG...",
        "...GYSS..SSYG...",
        "...GYSS..SSYG...",
        "...GYSS..SSYG...",
        "...GYSS..SSYG...",
        "...GYSSGGSSYG...",
        "...GGYSSSSYGG...",
        "....GGYYYYGG....",
        ".....GGGGGG.....",
        "................",
    ],
    [
        "......GGGG......",
        ".....GYYYYG.....",
        ".....GYSSYG.....",
        ".....GYSSYG.....",
        ".....GYSSYG.....",
        ".....GYSSYG.....",
        ".....GYSSYG.....",
        ".....GYSSYG.....",
        ".....GYSSYG.....",
        ".....GYSSYG.....",
        ".....GYSSYG.....",
        ".....GYSSYG.....",
        ".....GYSSYG.....",
        ".....GYYYYG.....",
        "......GGGG......",
        "................",
    ],
    [
        ".......GG.......",
        "......GYYG......",
        "......GYSG......",
        "......GYSG......",
        "......GYSG......",
        "......GYSG......",
        "......GYSG......",
        "......GYSG......",
        "......GYSG......",
        "......GYSG......",
        "......GYSG......",
        "......GYSG......",
        "......GYSG......",
        "......GYYG......",
        ".......GG.......",
        "................",
    ],
]

_HUD_COIN = [
    "..YYYY..",
    ".YYSSYY.",
    ".YSS.SY.",
    ".YSS.SY.",
    ".YSS.SY.",
    ".YSS.SY.",
    ".YYSSYY.",
    "..YYYY..",
]

_FIREBALL_1 = [
    "..OOOO..",
    ".ORWWRO.",
    "ORWWWWRO",
    "OWWWWWWO",
    "OWWWWWWO",
    "ORWWWWRO",
    ".ORWWRO.",
    "..OOOO..",
]

_FIREBALL_2 = [
    "..RRRR..",
    ".ROYYOR.",
    "ROYYYYOR",
    "OYYWWYYO",
    "OYYWWYYO",
    "ROYYYYOR",
    ".ROYYOR.",
    "..RRRR..",
]


# ===========================================================================
# Tile Generators
# ===========================================================================
def _make_ground_tile(primary: Color, light: Color, dark: Color) -> pygame.Surface:
    surf = pygame.Surface((16, 16), pygame.SRCALPHA)
    surf.fill(primary)
    # Authentic SMB cracked cobblestone ground block
    pygame.draw.line(surf, light, (0, 0), (14, 0))
    pygame.draw.line(surf, light, (0, 0), (0, 14))
    pygame.draw.line(surf, dark, (0, 15), (15, 15))
    pygame.draw.line(surf, dark, (15, 0), (15, 15))
    # Internal cobblestone grooves
    pygame.draw.line(surf, dark, (9, 0), (9, 10))
    pygame.draw.line(surf, dark, (0, 10), (9, 10))
    pygame.draw.line(surf, dark, (9, 6), (15, 6))
    pygame.draw.line(surf, dark, (5, 10), (5, 15))
    pygame.draw.line(surf, light, (10, 1), (10, 5))
    pygame.draw.line(surf, light, (10, 7), (14, 7))
    pygame.draw.line(surf, light, (1, 11), (4, 11))
    pygame.draw.line(surf, light, (6, 11), (14, 11))
    return surf


def _make_brick_tile(primary: Color, light: Color, dark: Color) -> pygame.Surface:
    surf = pygame.Surface((16, 16), pygame.SRCALPHA)
    surf.fill(primary)
    for row_y in (0, 4, 8, 12):
        pygame.draw.line(surf, dark, (0, row_y + 3), (15, row_y + 3))
        pygame.draw.line(surf, light, (0, row_y), (15, row_y))
    # Staggered vertical mortar lines
    for x in (7, 15):
        pygame.draw.line(surf, dark, (x, 0), (x, 3))
        pygame.draw.line(surf, dark, (x, 8), (x, 11))
    for x in (3, 11):
        pygame.draw.line(surf, dark, (x, 4), (x, 7))
        pygame.draw.line(surf, dark, (x, 12), (x, 15))
    return surf


def _make_question_tile(bg: Color, highlight: Color, shadow: Color) -> pygame.Surface:
    surf = pygame.Surface((16, 16), pygame.SRCALPHA)
    surf.fill(bg)
    # Border bevel
    pygame.draw.line(surf, highlight, (1, 0), (14, 0))
    pygame.draw.line(surf, highlight, (0, 1), (0, 14))
    pygame.draw.line(surf, C.BLACK, (1, 15), (14, 15))
    pygame.draw.line(surf, C.BLACK, (15, 1), (15, 14))
    # Corner rivets
    for rx, ry in ((2, 2), (13, 2), (2, 13), (13, 13)):
        surf.set_at((rx, ry), C.BLACK)
    # Question mark with drop shadow
    q_pixels = [
        (5, 3), (6, 3), (7, 3), (8, 3), (9, 3),
        (4, 4), (5, 4), (9, 4), (10, 4),
        (4, 5), (5, 5), (9, 5), (10, 5),
        (8, 6), (9, 6),
        (7, 7), (8, 7),
        (7, 8), (8, 8),
        (7, 11), (8, 11),
        (7, 12), (8, 12),
    ]
    for px, py in q_pixels:
        surf.set_at((px + 1, py + 1), C.BLACK)
    for px, py in q_pixels:
        surf.set_at((px, py), shadow)
    return surf


def _make_used_tile() -> pygame.Surface:
    surf = pygame.Surface((16, 16), pygame.SRCALPHA)
    surf.fill(C.EMPTY_BLOCK_FILL)
    pygame.draw.rect(surf, C.BLACK, (0, 0, 16, 16), 1)
    pygame.draw.line(surf, C.EMPTY_BLOCK_SHADE, (1, 14), (14, 14))
    pygame.draw.line(surf, C.EMPTY_BLOCK_SHADE, (14, 1), (14, 14))
    for rx, ry in ((2, 2), (13, 2), (2, 13), (13, 13)):
        surf.set_at((rx, ry), C.BLACK)
    return surf


def _make_hard_block_tile() -> pygame.Surface:
    surf = pygame.Surface((16, 16), pygame.SRCALPHA)
    surf.fill(C.BRICK_ORANGE)
    # Beveled staircase block
    pygame.draw.line(surf, C.BRICK_LIGHT, (0, 0), (15, 0))
    pygame.draw.line(surf, C.BRICK_LIGHT, (0, 0), (0, 15))
    pygame.draw.line(surf, C.BRICK_LIGHT, (1, 1), (14, 1))
    pygame.draw.line(surf, C.BRICK_LIGHT, (1, 1), (1, 14))
    pygame.draw.line(surf, C.BLACK, (0, 15), (15, 15))
    pygame.draw.line(surf, C.BLACK, (15, 0), (15, 15))
    pygame.draw.line(surf, C.BLACK, (1, 14), (14, 14))
    pygame.draw.line(surf, C.BLACK, (14, 1), (14, 14))
    pygame.draw.rect(surf, C.BLACK, (4, 4, 8, 8), 1)
    return surf


def _make_pipe_tiles() -> Dict[int, pygame.Surface]:
    """Build 4 vertical pipe tiles + 4 horizontal underground exit pipe tiles."""
    def _v_lip(is_left: bool) -> pygame.Surface:
        s = pygame.Surface((16, 16), pygame.SRCALPHA)
        s.fill(C.PIPE_GREEN)
        # Black outline
        pygame.draw.line(s, C.BLACK, (0, 0), (15, 0))
        pygame.draw.line(s, C.BLACK, (0, 15), (15, 15))
        if is_left:
            pygame.draw.line(s, C.BLACK, (0, 0), (0, 15))
            pygame.draw.rect(s, C.PIPE_LIGHT, (2, 1, 5, 14))
            pygame.draw.rect(s, C.PIPE_GREEN, (5, 1, 1, 14))
            pygame.draw.rect(s, C.PIPE_LIGHT, (9, 1, 2, 14))
        else:
            pygame.draw.line(s, C.BLACK, (15, 0), (15, 15))
            pygame.draw.rect(s, C.PIPE_DARK, (9, 1, 5, 14))
            pygame.draw.rect(s, C.PIPE_GREEN, (11, 1, 1, 14))
            pygame.draw.rect(s, C.PIPE_DARK, (5, 1, 2, 14))
        return s

    def _v_body(is_left: bool) -> pygame.Surface:
        s = pygame.Surface((16, 16), pygame.SRCALPHA)
        if is_left:
            pygame.draw.rect(s, C.PIPE_GREEN, (2, 0, 14, 16))
            pygame.draw.line(s, C.BLACK, (2, 0), (2, 15))
            pygame.draw.rect(s, C.PIPE_LIGHT, (4, 0, 4, 16))
            pygame.draw.rect(s, C.PIPE_LIGHT, (10, 0, 2, 16))
        else:
            pygame.draw.rect(s, C.PIPE_GREEN, (0, 0, 14, 16))
            pygame.draw.line(s, C.BLACK, (13, 0), (13, 15))
            pygame.draw.rect(s, C.PIPE_DARK, (8, 0, 5, 16))
            pygame.draw.rect(s, C.PIPE_GREEN, (10, 0, 1, 16))
        return s

    # Rotate vertical pipe tiles for the underground horizontal exit pipe
    tl = _v_lip(True)
    tr = _v_lip(False)
    bl = _v_body(True)
    br = _v_body(False)

    return {
        C.TILE_PIPE_TL: tl,
        C.TILE_PIPE_TR: tr,
        C.TILE_PIPE_BL: bl,
        C.TILE_PIPE_BR: br,
        C.TILE_PIPE_SIDE_TOP: pygame.transform.rotate(tl, 90),
        C.TILE_PIPE_SIDE_BOT: pygame.transform.rotate(tr, 90),
        C.TILE_PIPE_SIDE_BODY_T: pygame.transform.rotate(bl, 90),
        C.TILE_PIPE_SIDE_BODY_B: pygame.transform.rotate(br, 90),
    }


def _make_brick_shard() -> pygame.Surface:
    s = pygame.Surface((8, 8), pygame.SRCALPHA)
    pygame.draw.rect(s, C.BRICK_ORANGE, (1, 1, 6, 6))
    pygame.draw.rect(s, C.BRICK_LIGHT, (1, 1, 5, 2))
    pygame.draw.rect(s, C.BLACK, (0, 0, 8, 8), 1)
    return s


# ===========================================================================
# Scenery: Hills, Bushes, Clouds, Castle, Flagpole
# ===========================================================================
def _make_hill(width_tiles: int, height_tiles: int) -> pygame.Surface:
    w = width_tiles * 16
    h = height_tiles * 16
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pts = [(0, h), (w // 2 - 6, 4), (w // 2, 0), (w // 2 + 6, 4), (w, h)]
    pygame.draw.polygon(surf, C.HILL_GREEN, pts)
    pygame.draw.lines(surf, C.BLACK, False, pts, 1)
    # Iconic dark diagonal spots on the hill
    spots = [(w // 2, h // 2 - 2)]
    if width_tiles >= 5:
        spots.extend([(w // 2 - 14, h - 12), (w // 2 + 12, h - 10), (w // 2 + 2, h // 3)])
    for sx, sy in spots:
        pygame.draw.rect(surf, C.HILL_DARK, (sx - 2, sy, 4, 6))
        pygame.draw.rect(surf, C.BLACK, (sx - 3, sy + 1, 1, 4))
    return surf


def _make_bush(width_tiles: int) -> pygame.Surface:
    w = width_tiles * 16
    h = 16
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    # Rounded bumpy bush silhouette
    pygame.draw.ellipse(surf, C.BUSH_GREEN, (0, 4, 16, 16))
    pygame.draw.ellipse(surf, C.BUSH_GREEN, (w - 16, 4, 16, 16))
    for i in range(width_tiles):
        cx = i * 16 + 8
        pygame.draw.circle(surf, C.BUSH_GREEN, (cx, 8), 8)
    pygame.draw.rect(surf, C.BUSH_GREEN, (8, 8, max(1, w - 16), 8))
    # Dark foliage accents
    for i in range(width_tiles):
        cx = i * 16 + 7
        pygame.draw.rect(surf, C.BUSH_DARK, (cx, 8, 3, 4))
        pygame.draw.rect(surf, C.BUSH_DARK, (cx + 4, 11, 3, 3))
    return surf


def _make_cloud(width_tiles: int) -> pygame.Surface:
    w = width_tiles * 16
    h = 24
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for i in range(width_tiles):
        cx = i * 16 + 8
        pygame.draw.circle(surf, C.CLOUD_WHITE, (cx, 10), 8)
        pygame.draw.circle(surf, C.CLOUD_WHITE, (cx, 15), 7)
    pygame.draw.circle(surf, C.CLOUD_WHITE, (6, 15), 6)
    pygame.draw.circle(surf, C.CLOUD_WHITE, (w - 6, 15), 6)
    pygame.draw.rect(surf, C.CLOUD_WHITE, (6, 11, max(1, w - 12), 10))
    # Subtle NES cyan-blue cloud underside shadow
    pygame.draw.line(surf, C.CLOUD_BLUE, (4, 21), (w - 5, 21), 2)
    # Little NES cloud eyes!
    eye_x = w // 2 - 4
    pygame.draw.rect(surf, C.BLACK, (eye_x, 11, 2, 3))
    pygame.draw.rect(surf, C.BLACK, (eye_x + 6, 11, 2, 3))
    return surf


def _make_castle() -> pygame.Surface:
    """Create the classic 5x5 tile end-of-level fortress."""
    w, h = 80, 80
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    brick = _make_brick_tile(C.CASTLE_BRICK, C.CASTLE_LIGHT, C.BLACK)

    # Lower 5x3 body (y = 32..80)
    for row in range(2, 5):
        for col in range(5):
            surf.blit(brick, (col * 16, row * 16))
    # Upper 3x2 tower (x = 16..64, y = 0..32)
    for row in range(0, 2):
        for col in range(1, 4):
            surf.blit(brick, (col * 16, row * 16))

    # Battlement crenellations on lower wall & upper tower
    for col in range(5):
        if col in (0, 4):
            pygame.draw.rect(surf, (0, 0, 0, 0), (col * 16 + 4, 32, 8, 6))
    for x in (16, 32, 48):
        pygame.draw.rect(surf, (0, 0, 0, 0), (x + 4, 0, 8, 6))

    # Black doorway arch in center bottom
    pygame.draw.rect(surf, C.BLACK, (32, 54, 16, 26))
    pygame.draw.circle(surf, C.BLACK, (40, 54), 8)

    # Two upper tower windows
    pygame.draw.rect(surf, C.BLACK, (22, 16, 8, 12))
    pygame.draw.rect(surf, C.BLACK, (50, 16, 8, 12))
    # Lower rim line
    pygame.draw.line(surf, C.BLACK, (0, 32), (80, 32), 2)
    return surf


def _make_flag() -> pygame.Surface:
    """16x16 pennant flag that slides down the flagpole."""
    surf = pygame.Surface((16, 16), pygame.SRCALPHA)
    pygame.draw.polygon(surf, C.FLAG_WHITE, [(15, 0), (0, 7), (15, 15)])
    pygame.draw.polygon(surf, C.FLAG_GREEN, [(14, 2), (3, 7), (14, 13)], 1)
    # Little green emblem in the middle
    pygame.draw.circle(surf, C.FLAG_GREEN, (10, 7), 3)
    return surf


def _make_castle_flag() -> pygame.Surface:
    """Small red star flag raised atop the castle when World 1-1 is cleared."""
    surf = pygame.Surface((16, 16), pygame.SRCALPHA)
    pygame.draw.line(surf, C.WHITE, (7, 0), (7, 15), 2)
    pygame.draw.rect(surf, C.MARIO_RED, (0, 1, 14, 10))
    pygame.draw.rect(surf, C.WHITE, (4, 3, 6, 6))
    pygame.draw.rect(surf, C.MARIO_RED, (6, 5, 2, 2))
    return surf


# ===========================================================================
# SpriteSheet Container
# ===========================================================================
class SpriteLibrary:
    """Builds and stores all procedural sprites for the game."""

    def __init__(self) -> None:
        self.font = PixelFont()

        # Mario palettes
        self._pal_normal: Palette = {
            "R": C.MARIO_RED,
            "B": C.MARIO_BROWN,
            "S": C.MARIO_SKIN,
            "K": C.BLACK,
        }
        self._pal_fire: Palette = {
            "R": C.FIRE_WHITE,
            "B": C.FIRE_RED,
            "S": C.FIRE_ORANGE,
            "K": C.BLACK,
        }
        self._star_palettes: List[Palette] = [
            {"R": C.GOLD_BRIGHT, "B": C.PIPE_GREEN, "S": C.WHITE, "K": C.BLACK},
            {"R": C.MARIO_RED, "B": C.GOLD_SHINE, "S": C.MARIO_SKIN, "K": C.BLACK},
            {"R": C.CLOUD_BLUE, "B": C.MARIO_RED, "S": C.WHITE, "K": C.BLACK},
            {"R": C.PIPE_LIGHT, "B": C.GOLD_MID, "S": C.CREAM, "K": C.BLACK},
        ]

        self.mario: Dict[str, Dict[str, Dict[str, pygame.Surface]]] = {}
        self._build_mario_sprites()

        # Tiles
        self.tiles: Dict[int, pygame.Surface] = {}
        self.question_frames: List[pygame.Surface] = []
        self._build_tiles()

        # Enemies
        self._build_enemies()

        # Power-ups & items
        self._build_items()

        # Scenery
        self.hill_large = _make_hill(5, 2)
        self.hill_small = _make_hill(3, 1)
        self.bush_1 = _make_bush(1)
        self.bush_2 = _make_bush(2)
        self.bush_3 = _make_bush(3)
        self.cloud_1 = _make_cloud(2)
        self.cloud_2 = _make_cloud(3)
        self.cloud_3 = _make_cloud(4)
        self.castle = _make_castle()
        self.flag = _make_flag()
        self.castle_flag = _make_castle_flag()
        self.brick_shard = _make_brick_shard()

    def _build_mario_variant(
        self, key: str, pal: Palette
    ) -> None:
        small_poses = {
            "idle": _SMALL_MARIO_IDLE,
            "walk1": _SMALL_MARIO_WALK1,
            "walk2": _SMALL_MARIO_WALK2,
            "walk3": _SMALL_MARIO_WALK3,
            "jump": _SMALL_MARIO_JUMP,
            "skid": _SMALL_MARIO_SKID,
            "climb": _SMALL_MARIO_CLIMB,
            "dead": _SMALL_MARIO_DEAD,
            "crouch": _SMALL_MARIO_IDLE,
        }
        super_poses = {
            "idle": _SUPER_MARIO_IDLE_32,
            "walk1": _SUPER_MARIO_WALK1_32,
            "walk2": _SUPER_MARIO_WALK2_32,
            "walk3": _SUPER_MARIO_WALK1_32,
            "jump": _SUPER_MARIO_JUMP_32,
            "skid": _SUPER_MARIO_SKID_32,
            "climb": _SUPER_MARIO_WALK2_32,
            "crouch": _SUPER_MARIO_CROUCH_32,
            "dead": _SUPER_MARIO_IDLE_32,
        }
        self.mario[f"small_{key}"] = {"right": {}, "left": {}}
        for pose, mat in small_poses.items():
            r = _draw_pattern(mat, pal)
            self.mario[f"small_{key}"]["right"][pose] = r
            self.mario[f"small_{key}"]["left"][pose] = _flip_x(r)

        self.mario[f"super_{key}"] = {"right": {}, "left": {}}
        for pose, mat in super_poses.items():
            r = _draw_pattern(mat, pal)
            self.mario[f"super_{key}"]["right"][pose] = r
            self.mario[f"super_{key}"]["left"][pose] = _flip_x(r)

    def _build_mario_sprites(self) -> None:
        self._build_mario_variant("normal", self._pal_normal)
        self._build_mario_variant("fire", self._pal_fire)
        for idx, pal in enumerate(self._star_palettes):
            self._build_mario_variant(f"star{idx}", pal)

    def _build_tiles(self) -> None:
        self.tiles[C.TILE_GROUND] = _make_ground_tile(
            C.BRICK_ORANGE, C.BRICK_LIGHT, C.BRICK_DARK
        )
        self.tiles[C.TILE_BRICK] = _make_brick_tile(
            C.BRICK_ORANGE, C.BRICK_LIGHT, C.BRICK_DARK
        )
        self.tiles[C.TILE_UG_GROUND] = _make_ground_tile(
            C.UG_TEAL, C.UG_TEAL_LIGHT, C.UG_DARK
        )
        self.tiles[C.TILE_UG_BRICK] = _make_brick_tile(
            C.UG_TEAL, C.UG_TEAL_LIGHT, C.UG_DARK
        )
        self.tiles[C.TILE_USED] = _make_used_tile()
        self.tiles[C.TILE_HARD] = _make_hard_block_tile()
        self.tiles[C.TILE_FLAGPOLE_BASE] = _make_hard_block_tile()
        self.tiles.update(_make_pipe_tiles())

        # Animated 3-frame question block shimmer
        self.question_frames = [
            _make_question_tile(C.GOLD_BRIGHT, C.GOLD_SHINE, C.GOLD_DARK),
            _make_question_tile(C.GOLD_MID, C.GOLD_BRIGHT, C.GOLD_DARK),
            _make_question_tile(C.GOLD_DARK, C.GOLD_MID, C.BLACK),
            _make_question_tile(C.GOLD_MID, C.GOLD_BRIGHT, C.GOLD_DARK),
        ]
        self.tiles[C.TILE_QUESTION] = self.question_frames[0]

    def _build_enemies(self) -> None:
        goomba_pal: Palette = {
            "B": C.GOOMBA_BROWN,
            "T": C.GOOMBA_TAN,
            "K": C.BLACK,
            "W": C.WHITE,
        }
        self.goomba_walk = [
            _draw_pattern(_GOOMBA_WALK1, goomba_pal),
            _draw_pattern(_GOOMBA_WALK2, goomba_pal),
        ]
        self.goomba_squished = _draw_pattern(_GOOMBA_SQUISHED, goomba_pal)
        self.goomba_flipped = pygame.transform.flip(self.goomba_walk[0], False, True)

        koopa_pal: Palette = {
            "G": C.KOOPA_GREEN,
            "L": C.KOOPA_LIGHT,
            "Y": C.KOOPA_YELLOW,
            "W": C.WHITE,
            "K": C.BLACK,
        }
        k1 = _draw_pattern(_KOOPA_WALK1, koopa_pal)
        k2 = _draw_pattern(_KOOPA_WALK2, koopa_pal)
        self.koopa_right = [k1, k2]
        self.koopa_left = [_flip_x(k1), _flip_x(k2)]
        self.koopa_shell = _draw_pattern(_KOOPA_SHELL, koopa_pal)
        self.koopa_shell_wake = _draw_pattern(_KOOPA_SHELL_WAKE, koopa_pal)
        self.koopa_flipped = pygame.transform.flip(self.koopa_shell, False, True)

    def _build_items(self) -> None:
        self.mushroom = _draw_pattern(
            _MUSHROOM,
            {"R": C.MARIO_RED, "W": C.WHITE, "T": C.CREAM, "K": C.BLACK},
        )
        self.one_up = _draw_pattern(
            _MUSHROOM,
            {"R": C.PIPE_GREEN, "W": C.WHITE, "T": C.CREAM, "K": C.BLACK},
        )
        self.fire_flower = [
            _draw_pattern(
                _FIRE_FLOWER_1,
                {"O": C.GOLD_BRIGHT, "R": C.MARIO_RED, "W": C.WHITE, "K": C.BLACK, "G": C.PIPE_GREEN},
            ),
            _draw_pattern(
                _FIRE_FLOWER_2,
                {"Y": C.GOLD_SHINE, "O": C.GOLD_BRIGHT, "W": C.WHITE, "K": C.BLACK, "G": C.PIPE_LIGHT},
            ),
        ]
        self.star = [
            _draw_pattern(_STAR_1, {"Y": C.GOLD_BRIGHT, "K": C.BLACK}),
            _draw_pattern(_STAR_1, {"Y": C.GOLD_SHINE, "K": C.BLACK}),
            _draw_pattern(_STAR_1, {"Y": C.MARIO_RED, "K": C.BLACK}),
            _draw_pattern(_STAR_1, {"Y": C.PIPE_LIGHT, "K": C.BLACK}),
        ]
        coin_pal: Palette = {"G": C.GOLD_MID, "Y": C.GOLD_BRIGHT, "S": C.GOLD_SHINE}
        self.coin_spin = [_draw_pattern(f, coin_pal) for f in _COIN_FRAMES] + [
            _draw_pattern(_COIN_FRAMES[1], coin_pal)
        ]
        self.hud_coin = [
            _draw_pattern(_HUD_COIN, {"Y": C.GOLD_BRIGHT, "S": C.GOLD_SHINE}),
            _draw_pattern(_HUD_COIN, {"Y": C.GOLD_MID, "S": C.GOLD_BRIGHT}),
            _draw_pattern(_HUD_COIN, {"Y": C.GOLD_DARK, "S": C.GOLD_MID}),
            _draw_pattern(_HUD_COIN, {"Y": C.GOLD_MID, "S": C.GOLD_BRIGHT}),
        ]
        self.fireball = [
            _draw_pattern(_FIREBALL_1, {"O": C.GOLD_BRIGHT, "R": C.MARIO_RED, "W": C.WHITE}),
            _draw_pattern(_FIREBALL_2, {"R": C.MARIO_RED, "O": C.GOLD_BRIGHT, "Y": C.GOLD_SHINE, "W": C.WHITE}),
        ]

    def get_mario(
        self,
        size: str,
        power: str,
        facing_right: bool,
        pose: str,
        star_frame: int = -1,
    ) -> pygame.Surface:
        if star_frame >= 0:
            variant = f"{size}_star{star_frame % 4}"
        elif power == "fire" and size == "super":
            variant = "super_fire"
        else:
            variant = f"{size}_normal"
        direction = "right" if facing_right else "left"
        return self.mario[variant][direction].get(pose, self.mario[variant][direction]["idle"])
