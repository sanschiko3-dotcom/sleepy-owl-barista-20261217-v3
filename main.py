"""Brewed to Perfection: a sleepy owl barista's first latte art.

Draws one picture with the Python standard library only: a tiny
sleepy owl in a cafe apron, one eye half-shut and feathers ruffled,
pouring steamed milk into a mug to reveal a hilariously crooked
heart. Writes entry.png (1024x1024) into MAKEFUN_OUTPUT_DIR.
Standard library only, deterministic, no fonts or image assets.
The owl has been awake since dusk, the cafe opens at dawn, and
the heart leans exactly as far as its eyelid does.
"""

import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024
SS = 2  # supersampling factor, downscaled for smooth edges
# The owl is sleepy; the pixels are not allowed to be.
SW, SH = W * SS, H * SS
px = bytearray(SW * SH * 3)


def put(x, y, color):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * SS), int(y1 * SS)):
        for x in range(int(x0 * SS), int(x1 * SS)):
            put(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        for x in range(int((cx - rx) * SS), int((cx + rx) * SS) + 1):
            if ((x / SS - cx) / rx) ** 2 + ((y / SS - cy) / ry) ** 2 <= 1:
                put(x, y, color)


def polygon(points, color):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        fy = y / SS
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= fy < y2) or (y2 <= fy < y1):
                nodes.append(x1 + (fy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i] * SS), int(nodes[i + 1] * SS) + 1):
                put(x, y, color)


def line(x1, y1, x2, y2, width, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                width / 2, width / 2, color)


def heart(cx, cy, size, tilt, color):
    # A heart drawn from its parametric curve, tilted for comedy.
    pts = []
    for i in range(80):
        t = 2 * math.pi * i / 80
        hx = 16 * math.sin(t) ** 3
        hy = (13 * math.cos(t) - 5 * math.cos(2 * t)
              - 2 * math.cos(3 * t) - math.cos(4 * t))
        rx = hx * math.cos(tilt) + hy * math.sin(tilt)
        ry = -hx * math.sin(tilt) + hy * math.cos(tilt)
        pts.append((cx + rx * size / 16, cy - ry * size / 16))
    polygon(pts, color)


INK = (74, 48, 38)
CREAM = (255, 243, 222)


def draw():
    # Cozy morning cafe: warm wall, window light, counter.
    rect(0, 0, W, H, (246, 220, 183))
    rect(0, 760, W, H, (150, 102, 66))
    rect(0, 740, W, 768, (116, 76, 46))
    rect(70, 70, 400, 430, (255, 236, 190))
    rect(70, 70, 400, 92, INK)
    rect(70, 408, 400, 430, INK)
    rect(70, 70, 92, 430, INK)
    rect(378, 70, 400, 430, INK)
    rect(224, 70, 246, 430, INK)
    ellipse(150, 150, 42, 42, (255, 205, 92))          # morning sun
    for i, x in enumerate((700, 800, 900)):             # hanging lamps
        line(x, 0, x, 110, 8, INK)
        polygon([(x - 52, 168), (x + 52, 168), (x + 22, 108),
                 (x - 22, 108)], (198, 96, 62))
        ellipse(x, 182, 16, 16, (255, 214, 110))
    rect(640, 300, 960, 322, INK)                       # shelf + cups
    for x in (680, 760, 840):
        rect(x, 262, x + 44, 300, (240, 248, 248))
        ellipse(x + 52, 281, 12, 14, (240, 248, 248))

    # Owl body and ruffled head.
    ellipse(430, 640, 215, 235, (146, 102, 70))
    ellipse(430, 470, 205, 190, (164, 118, 82))
    for dx, dy in ((-150, -150), (-70, -185), (30, -195),
                   (120, -165), (175, -110)):           # ruffled tufts
        polygon([(430 + dx - 34, 470 + dy + 60),
                 (430 + dx + 34, 470 + dy + 60),
                 (430 + dx + (18 if dx > 0 else -18), 470 + dy)],
                (146, 102, 70))
    ellipse(430, 520, 150, 128, (238, 214, 178))        # face disc
    ellipse(360, 492, 58, 62, (255, 252, 244))          # eyes
    ellipse(502, 492, 58, 62, (255, 252, 244))
    ellipse(368, 500, 24, 28, INK)                      # open eye
    ellipse(376, 490, 8, 9, (255, 255, 255))
    # Half-shut sleepy eye: heavy lid sweeping down.
    polygon([(446, 448), (558, 448), (558, 512), (446, 488)],
            (164, 118, 82))
    line(448, 490, 556, 514, 10, INK)
    ellipse(502, 520, 15, 10, INK)                      # peeking pupil
    polygon([(404, 548), (458, 548), (431, 592)],
            (240, 156, 58))                             # beak
    ellipse(308, 566, 34, 20, (244, 164, 140))          # cheeks
    ellipse(554, 566, 34, 20, (244, 164, 140))
    for x, y in ((300, 380), (560, 372), (430, 330)):   # stray feathers
        line(x, y, x + 26, y - 44, 9, (120, 82, 54))

    # Cafe apron with a pocket and a heart badge.
    polygon([(318, 640), (542, 640), (576, 880), (284, 880)],
            (94, 138, 120))
    rect(318, 626, 542, 652, (72, 110, 94))
    rect(392, 770, 468, 842, (72, 110, 94))
    heart(430, 716, 30, 0.12, (255, 214, 110))

    # Wing holding a milk pitcher, tilted mid-pour.
    ellipse(648, 640, 118, 62, (146, 102, 70))
    polygon([(700, 560), (812, 592), (788, 716), (684, 700)],
            (196, 206, 214))
    polygon([(700, 560), (660, 600), (700, 628)], (196, 206, 214))
    ellipse(756, 576, 58, 20, (255, 252, 244))
    line(788, 716, 760, 742, 10, (160, 172, 182))

    # The mug, with a hilariously crooked heart in the foam.
    ellipse(760, 872, 150, 34, (116, 76, 46))           # saucer shadow
    polygon([(628, 756), (892, 756), (862, 920), (658, 920)],
            (214, 84, 72))
    ellipse(760, 756, 132, 40, (122, 74, 44))           # coffee
    ellipse(760, 752, 112, 32, (150, 96, 58))
    heart(748, 750, 56, 0.42, CREAM)                    # crooked heart
    ellipse(700, 736, 20, 10, CREAM)
    ellipse(806, 762, 14, 7, CREAM)                     # stray foam blob
    line(892, 800, 946, 828, 22, (214, 84, 72))         # handle
    line(946, 828, 888, 876, 22, (214, 84, 72))

    # Milk stream from pitcher lip to mug, plus sleepy steam.
    line(676, 612, 724, 736, 13, (255, 252, 244))
    ellipse(724, 740, 16, 8, (255, 252, 244))
    for x in (700, 770, 836):
        for i in range(26):
            t = i / 25
            ellipse(x + 22 * math.sin(t * 5.2), 700 - t * 120,
                    7, 7, (255, 248, 232))
    # Sleepy Zzz drifting from the half-shut eye.
    for x, y, s in ((600, 430, 22), (648, 382, 30), (706, 322, 40)):
        line(x, y, x + s, y, 9, (110, 128, 168))
        line(x + s, y, x, y + s, 9, (110, 128, 168))
        line(x, y + s, x + s, y + s, 9, (110, 128, 168))


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += px[i]
                    acc[1] += px[i + 1]
                    acc[2] += px[i + 2]
            n = SS * SS
            raw += bytes((acc[0] // n, acc[1] // n, acc[2] // n))

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.png"
    data = png_bytes()
    assert len(data) <= 1024 * 1024
    target.write_bytes(data)
    print(f"wrote {len(data)} bytes to {target}")


if __name__ == "__main__":
    main()
