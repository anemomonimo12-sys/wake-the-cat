#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Draws one caption-free cartoon with the standard library only: a huge,
blissfully asleep orange cat using a frantic twin-bell alarm clock as a
pillow. The clock is squashed under the cat's cheek, its bells are
ringing, its legs are kicking and one arm waves a tiny white flag.

Rendered at 2x and box-downsampled to 1024x1024 for anti-aliasing,
then written as a PNG to $MAKEFUN_OUTPUT_DIR/entry.png (or /output).
No text, letters or numerals appear anywhere in the picture.
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor
W = H = 1024
CW = CH = W * S
px = bytearray(CW * CH * 3)

# palette (r, g, b)
INK = (74, 44, 32)
WALL_TOP = (255, 214, 160)
WALL_BOT = (255, 178, 120)
FLOOR = (176, 106, 62)
FLOOR_LINE = (146, 84, 46)
SKY = (168, 220, 245)
SUN = (255, 205, 60)
HILL = (140, 205, 140)
FRAME = (255, 246, 230)
RUG = (64, 160, 160)
RUG_RING = (44, 128, 134)
CAT = (245, 146, 48)
CAT_DARK = (214, 106, 28)
CAT_CREAM = (255, 226, 188)
PINK = (250, 150, 160)
CLOCK_RED = (216, 54, 54)
CLOCK_DARK = (168, 34, 38)
FACE = (255, 248, 226)
GOLD = (250, 190, 60)
WHITE = (255, 255, 255)
SWEAT = (110, 190, 245)
BUBBLE = (210, 238, 252)


def _span(y, x0, x1, color):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * S), int((y1 + 1) * S)):
        _span(y, int(x0 * S), int((x1 + 1) * S) - 1, color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(y, int(cx - dx), int(cx + dx), color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def polygon(points, color):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(xs[i]), int(xs[i + 1]), color)


def line(x1, y1, x2, y2, width, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)


def polyline(points, width, color):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], width, color)


def arc(cx, cy, rx, ry, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 40))
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, color)
        prev = p


def ellipse_outline(cx, cy, rx, ry, width, color):
    arc(cx, cy, rx, ry, 0, 360, width, color)


def rounded_rect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color)


def drop(cx, cy, r, color):
    """Teardrop: circle with a point on top."""
    circle(cx, cy, r, color)
    polygon([(cx - r * 0.75, cy - r * 0.3), (cx + r * 0.75, cy - r * 0.3),
             (cx, cy - r * 2.1)], color)


def draw():
    # ---- room: dawn wall gradient + floor ----
    for y in range(0, 770):
        t = y / 770
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        rect(0, y, W, y, c)
    rect(0, 770, W, H, FLOOR)
    for x in range(-200, 1200, 170):
        line(x, H, x + 90, 770, 5, FLOOR_LINE)

    # ---- window with morning sun ----
    rounded_rect(56, 52, 344, 352, 26, FRAME)
    rounded_rect(78, 74, 322, 330, 18, SKY)
    for ang in range(0, 360, 45):                     # sun rays
        a = math.radians(ang)
        line(150 + 52 * math.cos(a), 150 + 52 * math.sin(a),
             150 + 74 * math.cos(a), 150 + 74 * math.sin(a), 9, SUN)
    circle(150, 150, 46, SUN)
    # hills clipped to the window opening (sampled arcs, clamped)
    for cx, cy, rx, ry, col in ((130, 392, 170, 105, HILL),
                                (305, 398, 150, 118, (116, 190, 122))):
        pts = []
        for i in range(25):
            a = math.radians(180 + 180 * i / 24)
            pts.append((min(322, max(78, cx + rx * math.cos(a))),
                        min(330, cy + ry * math.sin(a))))
        polygon(pts + [(322, 330), (78, 330)], col)
    line(200, 74, 200, 330, 10, FRAME)
    line(78, 202, 322, 202, 10, FRAME)
    # pale sun rays slanting in toward the cat
    for x0, y0, x1, y1 in ((352, 110, 545, 202), (352, 205, 575, 315)):
        line(x0, y0, x1, y1, 20, (255, 230, 172))

    # ---- rug ----
    ellipse(545, 862, 485, 128, RUG)
    ellipse_outline(545, 862, 420, 104, 10, RUG_RING)
    ellipse_outline(545, 862, 330, 78, 8, RUG_RING)

    # ---- cat body (big loaf) ----
    ellipse(705, 655, 335, 218, CAT)
    ellipse_outline(705, 655, 335, 218, 8, INK)
    # tail curling up the right side, in front of the body
    tail = [(930, 835), (992, 730), (995, 612), (968, 522)]
    polyline(tail, 72, INK)
    polyline(tail, 58, CAT)
    for x, y in ((982, 672), (990, 582)):
        line(x - 20, y - 8, x + 16, y + 8, 15, CAT_DARK)
    circle(968, 522, 30, CAT_CREAM)
    ellipse_outline(968, 522, 30, 30, 6, INK)
    ellipse(720, 712, 225, 140, CAT_CREAM)            # belly
    for x, y in ((520, 520), (640, 492), (770, 500), (880, 545)):
        arc(x, y, 46, 30, 15, 165, 16, CAT_DARK)      # back stripes
    # hind paw sticking out at the bottom right, toe beans up
    ellipse(895, 822, 92, 52, CAT)
    ellipse_outline(895, 822, 92, 52, 7, INK)
    ellipse(898, 830, 34, 24, PINK)
    for dx in (-52, -18, 18, 52):
        circle(895 + dx, 792, 13, PINK)

    # ---- the alarm clock, squashed as a pillow ----
    # kicking legs + shoes first (behind body)
    line(225, 700, 168, 782, 20, INK)
    line(360, 705, 428, 768, 20, INK)
    ellipse(152, 792, 42, 20, CLOCK_DARK)             # shoes
    ellipse(448, 776, 42, 20, CLOCK_DARK)
    # left arm waving a white flag of surrender, held high and clear
    line(168, 600, 74, 478, 18, INK)
    circle(72, 474, 15, FACE)
    line(72, 474, 64, 322, 8, INK)
    polygon([(64, 322), (148, 344), (66, 384)], WHITE)
    polyline([(64, 322), (148, 344), (66, 384), (64, 322)], 6, INK)
    # bells (left one ringing free, right one about to be pawed)
    line(215, 478, 168, 420, 16, INK)
    line(380, 478, 428, 420, 16, INK)
    ellipse(158, 402, 62, 44, GOLD)
    ellipse_outline(158, 402, 62, 44, 7, INK)
    ellipse(432, 394, 58, 42, GOLD)
    ellipse_outline(432, 394, 58, 42, 7, INK)
    circle(300, 448, 17, GOLD)                        # hammer
    line(300, 448, 300, 486, 10, INK)
    # squashed round body + face
    ellipse(300, 592, 162, 140, CLOCK_RED)
    ellipse_outline(300, 592, 162, 140, 8, INK)
    ellipse(300, 592, 130, 110, FACE)
    for ang in range(0, 360, 30):                     # dot hour marks
        a = math.radians(ang)
        circle(300 + 108 * math.cos(a), 592 + 90 * math.sin(a),
               7 if ang % 90 else 10, INK)
    # hands: just past seven, spinning blur arcs
    line(300, 592, 300, 512, 13, INK)
    line(300, 592, 356, 646, 13, INK)
    arc(300, 592, 84, 70, -120, -30, 7, (190, 190, 190))
    circle(300, 592, 14, CLOCK_RED)
    # strained squeezed-shut eyes + screaming mouth on the face
    arc(252, 548, 20, 13, 180, 360, 8, INK)
    arc(348, 548, 20, 13, 180, 360, 8, INK)
    ellipse(300, 662, 30, 36, (120, 30, 30))
    ellipse(300, 682, 20, 15, PINK)
    # ringing motion arcs + sweat (right bell is smothered: only a
    # feeble little arc escapes from under the paw)
    # short ringing arcs above the free bell (kept clear of the flag)
    arc(196, 386, 72, 52, 235, 322, 9, INK)
    arc(212, 378, 98, 70, 240, 318, 9, INK)
    arc(432, 394, 76, 56, -60, 30, 8, INK)
    # vibration ticks around the kicking feet
    for x, y in ((88, 742), (82, 802)):
        line(x, y, x + 26, y - 14, 8, INK)
    drop(96, 602, 15, SWEAT)
    drop(486, 528, 13, SWEAT)
    drop(150, 640, 12, SWEAT)
    # popped spring + gear on the floor: it has tried everything
    polyline([(520, 852), (548, 822), (576, 852), (604, 822), (632, 852)],
             8, (150, 150, 160))
    circle(478, 862, 26, GOLD)
    circle(478, 862, 11, FLOOR)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        line(478 + 22 * math.cos(a), 862 + 22 * math.sin(a),
             478 + 34 * math.cos(a), 862 + 34 * math.sin(a), 11, GOLD)

    # ---- cat head, cheek squashing the clock ----
    # ears
    polygon([(452, 330), (478, 168), (592, 262)], CAT)
    polygon([(478, 306), (494, 208), (560, 262)], PINK)
    polygon([(742, 262), (858, 176), (876, 344)], CAT)
    polygon([(772, 262), (840, 216), (848, 318)], PINK)
    polyline([(452, 330), (478, 168), (592, 262)], 8, INK)
    polyline([(742, 262), (858, 176), (876, 344)], 8, INK)
    ellipse(665, 432, 268, 222, CAT)
    ellipse_outline(665, 432, 268, 222, 8, INK)
    # forehead stripes
    for x in (590, 665, 740):
        line(x, 238, x + (x - 665) // 4, 300, 17, CAT_DARK)
    # cheek stripes (right only; the left cheek is squashing the clock)
    for dy in (0, 42):
        line(900, 470 + dy, 828, 486 + dy, 14, CAT_DARK)
    # muzzle
    ellipse(628, 540, 118, 82, CAT_CREAM)
    ellipse(742, 540, 104, 78, CAT_CREAM)
    # blissfully closed eyes (happy downward arcs)
    arc(548, 448, 52, 34, 15, 165, 13, INK)
    arc(792, 448, 52, 34, 15, 165, 13, INK)
    # nose + tiny contented mouth + drool bubble
    polygon([(656, 512), (700, 512), (678, 540)], PINK)
    arc(652, 540, 27, 20, 0, 150, 8, INK)
    arc(706, 540, 27, 20, 30, 180, 8, INK)
    circle(716, 592, 20, BUBBLE)
    circle(709, 585, 6, WHITE)
    # whiskers (right side; the left ones are buried in the clock)
    for dy, tilt in ((-16, -14), (8, 2), (32, 18)):
        line(820, 528 + dy, 940, 528 + dy + tilt, 6, INK)
    # blush
    ellipse(492, 522, 34, 18, PINK)
    ellipse(872, 522, 34, 18, PINK)

    # ---- front paw draped over the clock's right bell ----
    line(560, 612, 440, 492, 86, CAT)
    ellipse(432, 478, 74, 56, CAT)
    ellipse_outline(432, 478, 74, 56, 7, INK)
    for dx in (-38, 0, 38):                           # toe separations
        line(432 + dx, 528, 432 + dx, 494, 7, INK)
    ellipse(432, 494, 26, 18, PINK)                   # paw pad

    # ---- sleep bubbles drifting up (no letters!) ----
    for cx, cy, r in ((905, 300, 26), (950, 222, 38), (905, 128, 54)):
        circle(cx, cy, r, BUBBLE)
        ellipse_outline(cx, cy, r, r, 6, (140, 195, 225))
        circle(cx - r // 3, cy - r // 3, max(5, r // 4), WHITE)


def downsample():
    out = bytearray(W * H * 3)
    src = px
    stride = CW * 3
    for y in range(H):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            out[o] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
            out[o + 1] = (src[i0 + 1] + src[i0 + 4] +
                          src[i1 + 1] + src[i1 + 4]) >> 2
            out[o + 2] = (src[i0 + 2] + src[i0 + 5] +
                          src[i1 + 2] + src[i1 + 5]) >> 2
            o += 3
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    rgb = downsample()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        size = write_png(path, rgb)
    except OSError:
        path = os.path.join(os.getcwd(), "entry.png")
        size = write_png(path, rgb)
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
