"""THE WORLD: an original, deterministic, standard-library newspaper renderer.

Run with Python 3.13. Only MAKEFUN_OUTPUT_DIR is consulted, solely as an
output location; no input files, fonts, packages, clock, or network are used.
"""

import math
import os
from pathlib import Path
import struct
import zlib


WIDTH = HEIGHT = 1024
PAPER, INK, NAVY, RED, RULE, WATER, BLUSH = range(7)
PALETTE = (
    (247, 241, 229),
    (24, 28, 31),
    (30, 61, 79),
    (173, 57, 43),
    (204, 195, 179),
    (221, 230, 228),
    (239, 218, 205),
)

# Hand-authored 5 by 7 bitmap alphabet. A slash separates successive rows.
# Lowercase is retained for the date; editorial copy uses capital letters.
GLYPH_DATA = """
A 01110/10001/10001/11111/10001/10001/10001
B 11110/10001/10001/11110/10001/10001/11110
C 01111/10000/10000/10000/10000/10000/01111
D 11110/10001/10001/10001/10001/10001/11110
E 11111/10000/10000/11110/10000/10000/11111
F 11111/10000/10000/11110/10000/10000/10000
G 01111/10000/10000/10111/10001/10001/01111
H 10001/10001/10001/11111/10001/10001/10001
I 11111/00100/00100/00100/00100/00100/11111
J 00111/00010/00010/00010/10010/10010/01100
K 10001/10010/10100/11000/10100/10010/10001
L 10000/10000/10000/10000/10000/10000/11111
M 10001/11011/10101/10101/10001/10001/10001
N 10001/11001/10101/10011/10001/10001/10001
O 01110/10001/10001/10001/10001/10001/01110
P 11110/10001/10001/11110/10000/10000/10000
Q 01110/10001/10001/10001/10101/10010/01101
R 11110/10001/10001/11110/10100/10010/10001
S 01111/10000/10000/01110/00001/00001/11110
T 11111/00100/00100/00100/00100/00100/00100
U 10001/10001/10001/10001/10001/10001/01110
V 10001/10001/10001/10001/10001/01010/00100
W 10001/10001/10001/10101/10101/10101/01010
X 10001/10001/01010/00100/01010/10001/10001
Y 10001/10001/01010/00100/00100/00100/00100
Z 11111/00001/00010/00100/01000/10000/11111
a 00000/00000/01110/00001/01111/10001/01111
b 10000/10000/10110/11001/10001/10001/11110
c 00000/00000/01111/10000/10000/10000/01111
d 00001/00001/01101/10011/10001/10001/01111
e 00000/00000/01110/10001/11111/10000/01111
f 00110/01001/01000/11100/01000/01000/01000
g 00000/01111/10001/10001/01111/00001/01110
h 10000/10000/10110/11001/10001/10001/10001
i 00100/00000/01100/00100/00100/00100/01110
j 00010/00000/00110/00010/00010/10010/01100
k 10000/10000/10010/10100/11000/10100/10010
l 01100/00100/00100/00100/00100/00100/01110
m 00000/00000/11010/10101/10101/10101/10101
n 00000/00000/10110/11001/10001/10001/10001
o 00000/00000/01110/10001/10001/10001/01110
p 00000/11110/10001/10001/11110/10000/10000
q 00000/01111/10001/10001/01111/00001/00001
r 00000/00000/10110/11001/10000/10000/10000
s 00000/00000/01111/10000/01110/00001/11110
t 01000/01000/11100/01000/01000/01001/00110
u 00000/00000/10001/10001/10001/10011/01101
v 00000/00000/10001/10001/10001/01010/00100
w 00000/00000/10001/10001/10101/10101/01010
x 00000/00000/10001/01010/00100/01010/10001
y 00000/10001/10001/10001/01111/00001/01110
z 00000/00000/11111/00010/00100/01000/11111
0 01110/10001/10011/10101/11001/10001/01110
1 00100/01100/00100/00100/00100/00100/01110
2 01110/10001/00001/00010/00100/01000/11111
3 11110/00001/00001/01110/00001/00001/11110
4 00010/00110/01010/10010/11111/00010/00010
5 11111/10000/10000/11110/00001/00001/11110
6 01110/10000/10000/11110/10001/10001/01110
7 11111/00001/00010/00100/01000/01000/01000
8 01110/10001/10001/01110/10001/10001/01110
9 01110/10001/10001/01111/00001/00001/01110
. 00000/00000/00000/00000/00000/00110/00110
, 00000/00000/00000/00000/00110/00100/01000
: 00000/00110/00110/00000/00110/00110/00000
; 00000/00110/00110/00000/00110/00100/01000
' 00100/00100/01000/00000/00000/00000/00000
- 00000/00000/00000/11111/00000/00000/00000
/ 00001/00010/00010/00100/01000/01000/10000
+ 00000/00100/00100/11111/00100/00100/00000
| 00100/00100/00100/00100/00100/00100/00100
? 01110/10001/00001/00010/00100/00000/00100
( 00010/00100/01000/01000/01000/00100/00010
) 01000/00100/00010/00010/00010/00100/01000
"""
FONT = {row[0]: row[2:].split("/") for row in GLYPH_DATA.strip().splitlines()}
FONT[" "] = ["00000"] * 7


class Canvas:
    """A palette-indexed integer raster with checked text placement."""

    def __init__(self):
        self.pixels = bytearray([PAPER]) * (WIDTH * HEIGHT)
        self.text_bounds = []

    def rect(self, x, y, w, h, color):
        assert w >= 0 and h >= 0
        assert 0 <= x <= x + w <= WIDTH and 0 <= y <= y + h <= HEIGHT
        row = bytes([color]) * w
        for yy in range(y, y + h):
            start = yy * WIDTH + x
            self.pixels[start:start + w] = row

    def circle(self, cx, cy, radius, color):
        for dy in range(-radius, radius + 1):
            dx = math.isqrt(radius * radius - dy * dy)
            self.rect(cx - dx, cy + dy, dx * 2 + 1, 1, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        error = dx + dy
        while True:
            self.rect(x0 - width // 2, y0 - width // 2, width, width, color)
            if (x0, y0) == (x1, y1):
                break
            e2 = error * 2
            if e2 >= dy:
                error += dy
                x0 += sx
            if e2 <= dx:
                error += dx
                y0 += sy

    def polygon(self, vertices, color):
        edges = list(zip(vertices, vertices[1:] + vertices[:1]))
        for y in range(min(p[1] for p in vertices), max(p[1] for p in vertices)):
            crossings = []
            for (x1, y1), (x2, y2) in edges:
                if y1 > y2:
                    x1, y1, x2, y2 = x2, y2, x1, y1
                if y1 <= y < y2:
                    crossings.append(x1 + (y - y1) * (x2 - x1) // (y2 - y1))
            crossings.sort()
            for left, right in zip(crossings[::2], crossings[1::2]):
                self.rect(left, y, right - left + 1, 1, color)

    @staticmethod
    def text_width(content, size):
        return max(0, len(content) * 6 * size - size)

    def text(self, x, y, content, size=2, color=INK, max_width=None):
        w = self.text_width(content, size)
        assert size in (2, 3, 10), "Only three type sizes are used."
        assert max_width is None or w <= max_width, (content, w, max_width)
        assert 0 <= x and x + w <= WIDTH and 0 <= y and y + size * 7 <= HEIGHT
        bounds = (x, y, x + w, y + size * 7, content)
        for a, b, c, d, previous in self.text_bounds:
            assert not (x < c and x + w > a and y < d and y + 7 * size > b), (
                "Overlapping text", previous, content
            )
        self.text_bounds.append(bounds)
        for index, character in enumerate(content):
            assert character in FONT, ("Missing glyph", character)
            for yy, row in enumerate(FONT[character]):
                for xx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + index * 6 * size + xx * size,
                                  y + yy * size, size, size, color)

    def centered(self, y, content, size=2, color=INK):
        self.text((WIDTH - self.text_width(content, size)) // 2, y, content, size, color)

    def png(self):
        def chunk(kind, data):
            checksum = zlib.crc32(kind + data) & 0xFFFFFFFF
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", checksum)

        # PNG filter zero per scanline; indexed colour, 8-bit, no interlacing.
        scanlines = bytearray()
        for y in range(HEIGHT):
            scanlines.append(0)
            scanlines.extend(self.pixels[y * WIDTH:(y + 1) * WIDTH])
        header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 3, 0, 0, 0)
        palette = bytes(component for rgb in PALETTE for component in rgb)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                + chunk(b"PLTE", palette) + chunk(b"IDAT", zlib.compress(scanlines, 9))
                + chunk(b"IEND", b""))


def ship(c, x, y):
    """One generic tanker; the scene illustrates an attributed report."""
    c.polygon([(x, y), (x + 61, y), (x + 50, y + 16), (x + 10, y + 16)], NAVY)
    c.rect(x + 8, y - 13, 13, 13, NAVY)
    c.rect(x + 10, y - 10, 4, 4, PAPER)
    c.rect(x + 24, y - 5, 28, 5, INK)
    c.polygon([(x + 28, y - 4), (x + 25, y - 14), (x + 32, y - 29),
               (x + 36, y - 18), (x + 42, y - 35), (x + 48, y - 16),
               (x + 43, y - 4)], RED)
    c.line(x + 8, y + 22, x + 52, y + 22, NAVY)


def hormuz(c):
    x, y, w, h = 620, 252, 372, 274
    c.rect(x, y, w, h, WATER)
    c.polygon([(620, 252), (991, 252), (991, 288), (938, 283),
               (892, 307), (851, 290), (800, 315), (748, 305),
               (691, 323), (620, 308)], RULE)
    c.polygon([(620, 468), (652, 474), (698, 456), (743, 477),
               (795, 475), (841, 500), (892, 489), (938, 510),
               (991, 485), (991, 525), (620, 525)], RULE)
    c.text(643, 274, "IRAN", 2, NAVY)
    c.text(641, 493, "OMAN", 2, NAVY)
    for position in ((642, 368), (752, 374), (864, 357), (694, 438), (827, 447)):
        ship(c, *position)
    c.line(x, y, x + w - 1, y, NAVY)
    c.line(x, y + h - 1, x + w - 1, y + h - 1, NAVY)
    c.text(620, 540, "STRAIT OF HORMUZ / SCHEMATIC", 2, NAVY, 372)


def mine(c, x, y):
    c.polygon([(x, y + 61), (x + 35, y), (x + 77, y + 61)], RULE)
    c.rect(x + 19, y + 31, 42, 34, NAVY)
    c.rect(x + 24, y + 37, 32, 28, PAPER)
    c.line(x + 18, y + 32, x + 62, y + 32, RED, 5)
    c.line(x + 22, y + 32, x + 22, y + 65, RED, 4)
    c.line(x + 58, y + 32, x + 58, y + 65, RED, 4)
    c.line(x + 8, y + 69, x + 73, y + 69, INK, 2)


def sydney(c, x, y):
    c.circle(x + 62, y + 13, 11, RED)
    c.polygon([(x + 3, y + 53), (x + 21, y + 20), (x + 31, y + 53)], NAVY)
    c.polygon([(x + 20, y + 53), (x + 34, y + 5), (x + 50, y + 53)], NAVY)
    c.polygon([(x + 40, y + 53), (x + 58, y + 25), (x + 73, y + 53)], NAVY)
    c.line(x, y + 56, x + 78, y + 56, NAVY, 3)
    c.line(x + 5, y + 65, x + 35, y + 65, NAVY, 2)
    c.line(x + 43, y + 65, x + 74, y + 65, NAVY, 2)


def satellite(c, x, y):
    c.circle(x + 39, y + 37, 35, WATER)
    c.line(x + 15, y + 25, x + 65, y + 52, NAVY, 3)
    c.polygon([(x + 34, y + 23), (x + 54, y + 36),
               (x + 43, y + 52), (x + 23, y + 39)], RED)
    c.rect(x + 1, y + 14, 23, 22, NAVY)
    c.rect(x + 55, y + 44, 23, 22, NAVY)
    for dx, dy in ((1, 14), (55, 44)):
        c.line(x + dx + 11, y + dy + 2, x + dx + 11, y + dy + 19, PAPER)
        c.line(x + dx + 2, y + dy + 11, x + dx + 20, y + dy + 11, PAPER)
    c.line(x + 46, y + 29, x + 60, y + 12, NAVY, 2)
    c.circle(x + 61, y + 10, 3, RED)


def football(c, x, y):
    c.circle(x + 39, y + 35, 33, NAVY)
    c.circle(x + 39, y + 35, 29, PAPER)
    c.polygon([(x + 39, y + 21), (x + 52, y + 30), (x + 47, y + 45),
               (x + 31, y + 45), (x + 26, y + 30)], NAVY)
    for a, b, d, e in ((39, 21, 39, 7), (52, 30, 65, 23),
                        (47, 45, 56, 58), (31, 45, 22, 58), (26, 30, 13, 23)):
        c.line(x + a, y + b, x + d, y + e, NAVY, 2)
    c.rect(x + 1, y + 69, 37, 5, RED)
    c.rect(x + 40, y + 69, 37, 5, NAVY)


def panel(c, x, y, kicker, headlines, body, icon):
    width = 462
    c.text(x, y, kicker, 2, RED, width)
    for index, headline in enumerate(headlines):
        c.text(x, y + 28 + index * 30, headline, 3, INK, width)
    icon(c, x + 1, y + 84)
    for index, sentence in enumerate(body):
        c.text(x + 96, y + 95 + index * 23, sentence, 2, INK, width - 96)


def front_page():
    c = Canvas()
    c.rect(32, 24, 960, 3, INK)
    c.text(32, 36, "THE SUNDAY PAPER", 2, NAVY)
    c.text(696, 36, "EARLY EDITION | 06.12.26", 2, NAVY, 296)
    c.centered(67, "THE WORLD", 10)
    c.text(36, 77, "ONE DAY.", 2, RED)
    c.text(36, 101, "A WORLD", 2, NAVY)
    c.text(36, 125, "OF NEWS.", 2, NAVY)
    c.text(834, 77, "INDEPENDENT", 2, NAVY, 158)
    c.text(834, 101, "GLOBAL", 2, NAVY, 158)
    c.text(834, 125, "BRIEFING", 2, RED, 158)
    c.centered(158, "Sunday 6 December 2026", 3, NAVY)
    c.rect(32, 193, 960, 4, INK)
    c.rect(32, 202, 960, 1, INK)

    c.rect(32, 217, 16, 16, RED)
    c.text(60, 219, "LEAD / MIDDLE EAST / AP", 2, RED, 932)
    for y, line in zip((252, 331, 410), ("IRAN SAYS", "5 TANKERS", "ABLAZE")):
        c.text(32, y, line, 10, INK, 560)
    c.text(32, 503, "GUARDS SAY FIVE SHIPS BURNED IN HORMUZ.", 2, INK, 560)
    c.text(32, 522, "NO INDEPENDENT CONFIRMATION.", 2, RED, 560)
    c.text(32, 541, "OVERNIGHT REPORT / CASUALTIES NOT GIVEN", 2, NAVY, 560)
    c.text(32, 560, "THE STRAIT CARRIES A FIFTH OF THE WORLD'S OIL", 2, INK, 560)
    hormuz(c)
    c.rect(32, 576, 960, 3, INK)

    panel(c, 32, 590, "ASIA / PAKISTAN / AP",
          ("8 HOSTAGES KILLED", "AT REKO DIQ MINE"),
          ("GOVT SAYS SIEGE ENDS;", "7 ATTACKERS ALSO KILLED."), mine)
    panel(c, 530, 590, "AUSTRALIA / AFP / SUNDAY",
          ("ALBANESE: DO MORE", "ON ANTISEMITISM"),
          ("AUSTRALIAN PM TELLS ABC", "MORE ACTION IS NEEDED."), sydney)
    c.rect(512, 590, 1, 333, RULE)
    c.rect(32, 752, 960, 1, RULE)
    panel(c, 32, 765, "SPACE / US-CHINA / REUTERS",
          ("PAPARO REBUKES", "CHINA'S SPACE TEST"),
          ("ADMIRAL CALLS ORBITAL TEST", "'BRAZEN' AT CALIFORNIA FORUM."), satellite)
    panel(c, 530, 765, "SPORT / SPAIN / REUTERS",
          ("RAPHINHA REACHES", "100 BARCA GOALS"),
          ("TWO IN BARCELONA'S 4-1", "WIN OVER CELTA VIGO."), football)

    c.rect(32, 956, 960, 56, NAVY)
    c.text(44, 965, "VENEZUELA / MACHADO CONVOY STONED IN GUANARE; NO ONE HURT, UNION SAYS. AFP", 2, PAPER, 936)
    c.text(44, 989, "AGENDA / NASDAQ'S 23-HOUR SESSION: SCHEDULED FOR 21:00 ET TONIGHT.", 2, PAPER, 936)
    return c


def main():
    canvas = front_page()
    data = canvas.png()
    assert len(data) <= 1048576, "PNG exceeds the contest's one-MiB limit."
    destination = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "entry.png").write_bytes(data)
    print(f"entry.png: {WIDTH}x{HEIGHT}, {len(data)} bytes; "
          f"{len(canvas.text_bounds)} checked text placements")


if __name__ == "__main__":
    main()
