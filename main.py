#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Pure-stdlib vector-style illustration rendered into a 1024x1024 PNG.
The scene is drawn at 2x and box-downsampled for anti-aliased edges.
No third-party packages: PNG encoding is done with zlib + struct.
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor
W = H = 1024
CW = W * S                 # canvas width in device pixels
buf = bytearray(CW * CW * 3)


def put_span(y, x0, x1, rgb):
    if y < 0 or y >= CW:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    row = y * CW * 3
    seg = bytes(rgb) * (x1 - x0 + 1)
    buf[row + x0 * 3: row + (x1 + 1) * 3] = seg


def blend_span(y, x0, x1, rgb, alpha):
    """Alpha-blend a span (used for soft shadows / light)."""
    if y < 0 or y >= CW:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    ia = 1.0 - alpha
    r, g, b = rgb
    row = y * CW * 3
    for x in range(x0, x1 + 1):
        i = row + x * 3
        buf[i] = int(buf[i] * ia + r * alpha)
        buf[i + 1] = int(buf[i + 1] * ia + g * alpha)
        buf[i + 2] = int(buf[i + 2] * ia + b * alpha)


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        if alpha >= 1.0:
            put_span(y, int(cx - dx), int(cx + dx), rgb)
        else:
            blend_span(y, int(cx - dx), int(cx + dx), rgb, alpha)


def polygon(points, rgb, alpha=1.0):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, yy1 = pts[i]
            x2, yy2 = pts[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) / (yy2 - yy1) * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            if alpha >= 1.0:
                put_span(y, int(xs[i]), int(xs[i + 1]), rgb)
            else:
                blend_span(y, int(xs[i]), int(xs[i + 1]), rgb, alpha)


def circle(cx, cy, r, rgb, alpha=1.0):
    ellipse(cx, cy, r, r, rgb, alpha)


def thick_line(p1, p2, width, rgb, alpha=1.0):
    x1, y1 = p1
    x2, y2 = p2
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist * 2))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, rgb, alpha)


def bezier(p0, p1, p2, p3, width, rgb, alpha=1.0):
    steps = 90
    prev = p0
    for i in range(1, steps + 1):
        t = i / steps
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
        thick_line(prev, (x, y), width, rgb, alpha)
        prev = (x, y)


def arc(cx, cy, rx, ry, a0, a1, width, rgb, alpha=1.0):
    steps = 110
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev, p, width, rgb, alpha)
        prev = p


def rrect(x, y, w, h, r, rgb, alpha=1.0):
    polygon([(x + r, y), (x + w - r, y), (x + w, y + r), (x + w, y + h - r),
             (x + w - r, y + h), (x + r, y + h), (x, y + h - r), (x, y + r)], rgb, alpha)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)]:
        circle(cx, cy, r, rgb, alpha)


def blob(cx, cy, rx, ry, wobbles, rgb, alpha=1.0):
    """Irregular puddle shape from a wobbled radial outline."""
    pts = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        k = 1.0
        for freq, amp, phase in wobbles:
            k += amp * math.sin(freq * a + phase)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    polygon(pts, rgb, alpha)


# ---------------------------------------------------------------- palette
CREAM = (246, 231, 205)
WALL_TOP = (250, 238, 214)
WALL_BOT = (238, 210, 170)
TABLE = (166, 106, 62)
TABLE_D = (138, 84, 46)
WOOD_LINE = (146, 90, 50)
ORANGE = (238, 140, 52)
ORANGE_D = (205, 105, 32)
ORANGE_L = (250, 176, 92)
CAT_CREAM = (255, 240, 218)
PINK = (244, 150, 150)
INK = (46, 32, 26)
GREEN = (64, 160, 96)
COFFEE = (74, 42, 24)
COFFEE_L = (122, 76, 42)
MUG_RED = (206, 52, 48)
MUG_D = (158, 34, 34)
GOLD = (250, 196, 64)
WHITE = (255, 252, 246)


def background():
    for y in range(CW):
        t = y / CW
        if y < 640 * S:
            k = y / (640 * S)
            rgb = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * k) for i in range(3))
        else:
            k = (y - 640 * S) / (384 * S)
            rgb = tuple(int(TABLE[i] + (TABLE_D[i] - TABLE[i]) * k) for i in range(3))
        put_span(y, 0, CW - 1, rgb)
    # window light, upper left
    polygon([(60, 40), (430, 40), (560, 640), (60, 640)], (255, 246, 214), 0.35)
    rrect(70, 60, 300, 360, 18, (255, 250, 228), 0.55)
    rrect(70, 60, 300, 360, 18, (214, 176, 128), 0.0)
    thick_line((220, 62), (220, 418), 10, (222, 186, 138))
    thick_line((72, 240), (368, 240), 10, (222, 186, 138))
    # crooked picture frame, upper right -- something else got bumped too
    polygon([(700, 92), (930, 70), (944, 262), (714, 286)], (120, 78, 44))
    polygon([(722, 112), (910, 94), (920, 244), (734, 264)], (250, 240, 218))
    circle(820, 168, 44, (250, 205, 92))                    # little sun in the picture
    polygon([(734, 264), (800, 196), (856, 240), (920, 244)], (140, 186, 130))
    # table edge + wood grain
    put_span(640 * S, 0, CW - 1, (120, 70, 36))
    for yy in (700, 790, 890, 970):
        bezier((0, yy), (300, yy - 8), (700, yy + 8), (1024, yy - 4), 3, WOOD_LINE, 0.5)
    # soft pool of light on the table
    ellipse(512, 845, 430, 140, (255, 226, 170), 0.10)


def draw_cat():
    # ground shadow
    ellipse(405, 905, 265, 52, (90, 50, 26), 0.35)
    # tail curled low around the right side, tip reaching toward the mug
    bezier((545, 875), (675, 920), (715, 845), (660, 795), 54, ORANGE)
    arc(640, 855, 82, 58, -0.2, 1.4, 17, ORANGE_D, 0.5)      # tail stripes hint
    circle(660, 795, 28, ORANGE_L)                            # tail tip
    # haunches + body (sitting pear)
    ellipse(290, 820, 118, 105, ORANGE)
    ellipse(520, 820, 118, 105, ORANGE)
    ellipse(405, 690, 205, 235, ORANGE)
    ellipse(405, 715, 150, 195, ORANGE_L, 0.55)
    # cream chest
    ellipse(405, 730, 105, 165, CAT_CREAM)
    # body tabby stripes
    for x, y, a in [(255, 640, 0.5), (248, 715, 0.35), (555, 640, -0.5), (562, 715, -0.35)]:
        thick_line((x, y), (x + 46 * math.sin(a), y + 30), 15, ORANGE_D, 0.7)
    # front legs, primly together
    rrect(338, 720, 56, 175, 26, ORANGE)
    rrect(416, 720, 56, 175, 26, ORANGE)
    thick_line((405, 745), (405, 885), 6, ORANGE_D, 0.6)
    # paws side by side, toes
    ellipse(366, 900, 52, 30, CAT_CREAM)
    ellipse(444, 900, 52, 30, CAT_CREAM)
    for px in (366, 444):
        for dx in (-18, 0, 18):
            thick_line((px + dx, 882), (px + dx, 900), 5, (214, 170, 140))
    # ears
    polygon([(262, 330), (238, 168), (392, 248)], ORANGE)
    polygon([(548, 330), (572, 168), (418, 248)], ORANGE)
    polygon([(282, 302), (268, 212), (356, 256)], PINK)
    polygon([(528, 302), (542, 212), (454, 256)], PINK)
    # head
    ellipse(405, 385, 190, 168, ORANGE)
    ellipse(405, 352, 168, 140, ORANGE_L, 0.45)
    # forehead stripes
    for dx, ln in [(-58, 44), (0, 56), (58, 44)]:
        thick_line((405 + dx, 238), (405 + dx, 238 + ln), 15, ORANGE_D, 0.8)
    for sx in (-1, 1):                                        # cheek stripes
        thick_line((405 + sx * 168, 400), (405 + sx * 128, 412), 13, ORANGE_D, 0.7)
        thick_line((405 + sx * 162, 448), (405 + sx * 126, 452), 13, ORANGE_D, 0.7)
    # muzzle
    ellipse(405, 478, 104, 68, CAT_CREAM)
    # HUGE innocent eyes, pointedly looking up and away from the mug
    for ex in (325, 485):
        ellipse(ex, 382, 57, 68, WHITE)
        ellipse(ex, 382, 57, 68, WHITE)
        circle(ex - 16, 356, 34, GREEN)                       # iris up-left
        circle(ex - 16, 356, 19, INK)                         # pupil
        circle(ex - 28, 342, 11, WHITE)                       # sparkle
        circle(ex - 4, 368, 5, WHITE)
        arc(ex, 382, 57, 68, math.pi * 1.05, math.pi * 1.95, 9, INK)  # upper lid
    # raised innocent brows
    arc(325, 300, 52, 30, math.pi * 1.15, math.pi * 1.85, 10, ORANGE_D)
    arc(485, 300, 52, 30, math.pi * 1.15, math.pi * 1.85, 10, ORANGE_D)
    # nose + tiny flat mouth (the deadpan)
    polygon([(386, 452), (424, 452), (405, 474)], (232, 110, 120))
    thick_line((405, 474), (405, 490), 6, INK)
    arc(386, 488, 20, 13, 0.15 * math.pi, 0.95 * math.pi, 6, INK)
    arc(424, 488, 20, 13, 0.05 * math.pi, 0.85 * math.pi, 6, INK)
    # blush
    ellipse(262, 462, 34, 18, PINK, 0.45)
    ellipse(548, 462, 34, 18, PINK, 0.45)
    # whiskers
    for sx in (-1, 1):
        for dy, tilt in [(-16, -26), (2, 0), (20, 26)]:
            thick_line((405 + sx * 78, 468 + dy),
                       (405 + sx * 215, 468 + dy + tilt), 5, (255, 250, 238), 0.9)
    # tilted halo -- innocence, allegedly
    arc(405, 150, 105, 30, 0, 2 * math.pi, 17, (214, 150, 30))
    arc(398, 144, 105, 30, 0, 2 * math.pi, 13, GOLD)


def draw_mug_and_spill():
    # glossy spill spreading toward the viewer, in front of everything
    ellipse(790, 928, 270, 52, (90, 50, 26), 0.30)           # shadow
    blob(785, 915, 255, 58, [(3, 0.10, 0.7), (5, 0.07, 2.1), (8, 0.04, 4.0)], COFFEE)
    blob(765, 907, 205, 42, [(3, 0.08, 1.9), (6, 0.05, 0.3)], COFFEE_L, 0.75)
    ellipse(700, 895, 90, 18, (190, 140, 96), 0.55)          # glossy highlight
    ellipse(880, 928, 58, 12, (190, 140, 96), 0.45)
    # droplets flung clear of the puddle
    for x, y, r in [(520, 905, 11), (965, 862, 12), (945, 952, 9),
                    (600, 862, 8), (990, 915, 8)]:
        circle(x, y, r, COFFEE)
        circle(x - r * 0.3, y - r * 0.3, r * 0.35, COFFEE_L)
    # handle first, sticking up at the mug's far (right) end
    arc(918, 772, 52, 84, -1.30, 1.30, 36, MUG_D)
    arc(918, 772, 52, 84, -1.30, 1.30, 25, MUG_RED)
    # body: big tapered barrel lying on its side, mouth toward the cat
    polygon([(700, 728), (902, 672), (942, 852), (742, 902)], MUG_RED)
    polygon([(700, 728), (902, 672), (918, 736), (718, 788)], (228, 88, 80))  # top light
    polygon([(742, 902), (942, 852), (928, 884), (760, 924)], MUG_D)          # base shade
    # cream band + paw print on the mug (the culprit signed it)
    polygon([(790, 700), (834, 688), (866, 862), (820, 876)], CAT_CREAM)
    ellipse(828, 798, 19, 15, MUG_RED)
    for dx, dy in [(-27, -22), (-9, -31), (10, -31), (27, -21)]:
        ellipse(828 + dx, 798 + dy, 8, 10, MUG_RED)
    # mouth rim + dark coffee inside, fully visible
    ellipse(720, 815, 47, 88, CAT_CREAM)
    ellipse(720, 815, 36, 74, COFFEE)
    ellipse(710, 782, 15, 30, COFFEE_L, 0.85)
    arc(720, 815, 47, 88, 0, 2 * math.pi, 8, MUG_D)
    # base ring at the far end
    arc(922, 762, 24, 90, -1.35, 1.35, 13, MUG_D)
    # coffee still pouring from the mouth into the puddle
    bezier((702, 862), (678, 892), (672, 902), (668, 920), 28, COFFEE)
    bezier((702, 862), (678, 892), (672, 902), (668, 920), 12, COFFEE_L)
    # soft steam curls -- freshly knocked, still hot
    for x0, ph in [(712, 0.0), (792, 1.7)]:
        pts = []
        for i in range(41):
            t = i / 40
            pts.append((x0 + 24 * math.sin(t * 5.0 + ph), 700 - t * 135))
        for a, b in zip(pts, pts[1:]):
            thick_line(a, b, 10, WHITE, 0.38)


def draw_pawprints():
    """Coffee paw-prints trailing from the spill straight to the cat."""
    prints = [(512, 952, -0.4), (578, 928, -0.15), (640, 958, -0.5)]
    for x, y, rot in prints:
        ellipse(x, y, 16, 12, COFFEE, 0.9)
        for dx, dy in [(-19, -13), (-7, -19), (6, -19), (18, -12)]:
            rx = dx * math.cos(rot) - dy * math.sin(rot)
            ry = dx * math.sin(rot) + dy * math.cos(rot)
            ellipse(x + rx, y + ry, 6, 8, COFFEE, 0.9)
    # one coffee-smeared paw on the cat itself
    ellipse(444, 900, 52, 30, COFFEE, 0.28)


def render():
    background()
    draw_cat()
    draw_mug_and_spill()   # foreground: the evidence sits in front of the tail
    draw_pawprints()
    # downsample 2x -> 1024
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        orow = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            o = orow + 3 * x
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2
    return out


def write_png(path, pixels):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, render())
    print(f"wrote {path}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
