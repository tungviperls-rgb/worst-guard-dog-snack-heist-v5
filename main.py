#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist — wordless cartoon PNG.

A proud guard dog balances a silver serving tray on his head while a
delighted raccoon, standing on the kitchen counter, stacks stolen
cookies onto it. Pure stdlib; deterministic 1024x1024 PNG output.
"""
import math
import os
import struct
import zlib

W = H = 1024
S = 2                      # supersample factor for anti-aliasing
CW, CH = W * S, H * S
buf = bytearray(CW * CH * 3)

INK = (58, 36, 24)


def px(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        buf[i:i + 3] = bytes(c)


def fill(c):
    row = bytes(c) * CW
    for y in range(CH):
        buf[y * CW * 3:(y + 1) * CW * 3] = row


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(CH, y1)):
        i = (y * CW + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + 2
    for yy in range(int((cy - R) * S), int((cy + R) * S) + 1):
        for xx in range(int((cx - R) * S), int((cx + R) * S) + 1):
            dx, dy = xx / S - cx, yy / S - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                px(xx, yy, c)


def ell_o(cx, cy, rx, ry, c, rot=0.0, ow=7):
    ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
    ellipse(cx, cy, rx, ry, c, rot)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(pts, c):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        for xx in range(int(min(xs) * S), int(max(xs) * S) + 1):
            x, y = xx / S, yy / S
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                px(xx, yy, c)


def line(x0, y0, x1, y1, w, c):
    R = w / 2 + 2
    for yy in range(int((min(y0, y1) - R) * S), int((max(y0, y1) + R) * S) + 1):
        for xx in range(int((min(x0, x1) - R) * S), int((max(x0, x1) + R) * S) + 1):
            x, y = xx / S, yy / S
            dx, dy = x1 - x0, y1 - y0
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
            if (x - x0 - t * dx) ** 2 + (y - y0 - t * dy) ** 2 <= (w / 2) ** 2:
                px(xx, yy, c)


def curve(pts, w, c):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], w, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / 40),
            cy + ry * math.sin(a0 + (a1 - a0) * i / 40)) for i in range(41)]
    curve(pts, w, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def cookie(cx, cy, r, rot=0.0):
    ell_o(cx, cy, r, r * 0.82, (222, 158, 84), rot, 6)
    for dx, dy in ((-0.4, -0.2), (0.25, -0.35), (0.45, 0.25), (-0.15, 0.35), (0.05, 0.0)):
        cr, sr = math.cos(rot), math.sin(rot)
        circle(cx + (dx * cr - dy * sr) * r, cy + (dx * sr + dy * cr) * r, r * 0.13, (92, 52, 30))


def star(cx, cy, r, c):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, c)


def scene():
    # ---- kitchen ----
    fill((250, 226, 178))
    rect(0, 800, 1024, 1024, (196, 132, 84))                    # floor
    for x in range(0, 1024, 128):
        line(x, 800, x - 60, 1024, 5, (170, 108, 64))
    line(0, 800, 1024, 800, 8, INK)
    # window, moonlit night
    rrect(52, 60, 300, 330, 18, INK)
    rrect(66, 74, 286, 316, 12, (38, 52, 96))
    circle(228, 138, 34, (250, 240, 190))
    circle(214, 128, 30, (38, 52, 96))
    for sx, sy in ((105, 120), (150, 210), (110, 270), (255, 250)):
        star(sx, sy, 11, (255, 244, 190))
    line(176, 74, 176, 316, 10, INK); line(66, 195, 286, 195, 10, INK)
    # hanging pans / shelf hints
    line(360, 60, 700, 60, 10, (150, 96, 58))
    for hx in (420, 540, 660):
        line(hx, 60, hx, 105, 6, INK)
        ell_o(hx, 140, 42, 38, (176, 186, 196), 0, 5)
    # counter (right) + cabinets
    rect(600, 470, 1024, 1024, (112, 150, 140))
    rect(600, 470, 1024, 1024, (112, 150, 140))
    for cx0 in (640, 800):
        rrect(cx0, 560, cx0 + 140, 760, 12, (94, 132, 122))
        circle(cx0 + 118, 660, 10, (240, 200, 90))
    rrect(575, 428, 1024, 482, 14, INK)
    rrect(585, 436, 1024, 474, 10, (244, 214, 160))
    # tipped, empty cookie jar on counter
    ellipse(935, 385, 78, 62, INK, -0.5)
    ellipse(935, 385, 70, 54, (190, 224, 232), -0.5)
    ellipse(878, 420, 40, 30, (150, 198, 214), -0.5)
    ellipse(935, 385, 46, 34, (214, 238, 244), -0.5)
    cookie(845, 445, 30, 0.4); cookie(905, 452, 24, -0.3)
    ellipse(990, 320, 34, 16, INK, 0.7)                          # lid, flung aside
    ellipse(990, 320, 28, 11, (214, 84, 70), 0.7)

    # ---- raccoon on the counter (pleased thief) ----
    # striped tail curling up behind
    curve([(880, 430), (960, 400), (985, 310), (950, 235)], 62, INK)
    curve([(880, 430), (960, 400), (985, 310), (950, 235)], 48, (140, 142, 150))
    for tx, ty in ((955, 372), (978, 300), (962, 248)):
        line(tx - 26, ty + 12, tx + 26, ty - 12, 20, (70, 72, 82))
    ell_o(790, 385, 105, 92, (158, 160, 168), 0, 7)              # body
    ellipse(775, 410, 62, 58, (216, 218, 222))                   # belly
    ell_o(725, 462, 52, 24, (120, 122, 130), 0, 6)               # feet
    ell_o(845, 462, 52, 24, (120, 122, 130), 0, 6)
    # ears + head
    poly([(668, 205), (690, 130), (735, 185)], INK)
    poly([(678, 195), (694, 148), (722, 185)], (158, 160, 168))
    poly([(800, 180), (845, 118), (862, 200)], INK)
    poly([(812, 178), (840, 138), (850, 192)], (158, 160, 168))
    ell_o(765, 255, 102, 88, (170, 172, 180), 0, 7)
    ellipse(765, 300, 66, 48, (232, 233, 236))                   # muzzle area
    ellipse(720, 248, 52, 34, (52, 50, 58), -0.25)               # mask
    ellipse(812, 248, 52, 34, (52, 50, 58), 0.25)
    circle(722, 246, 13, (255, 255, 255)); circle(810, 246, 13, (255, 255, 255))
    circle(718, 250, 7, INK); circle(806, 250, 7, INK)           # glancing at tray
    ell_o(765, 292, 20, 14, (40, 34, 36), 0, 4)                  # nose
    arc(765, 298, 42, 34, 0.25, math.pi - 0.25, 8, INK)          # big grin
    ellipse(765, 330, 20, 12, (238, 130, 140))                   # tongue tip
    circle(682, 300, 17, (244, 170, 160)); circle(848, 300, 17, (244, 170, 160))
    # far arm hugging a cookie to chest
    curve([(845, 360), (880, 410), (845, 445)], 44, INK)
    curve([(845, 360), (880, 410), (845, 445)], 32, (140, 142, 150))
    cookie(838, 428, 34, 0.3)
    # near arm stretched out, placing a cookie on the tray
    curve([(700, 350), (625, 300), (575, 252)], 46, INK)
    curve([(700, 350), (625, 300), (575, 252)], 34, (140, 142, 150))
    cookie(548, 232, 46, -0.2)
    for fx, fy in ((578, 208), (592, 232), (584, 258)):          # fingers over cookie
        circle(fx, fy, 13, (90, 92, 100))

    # ---- guard dog (proud waiter) ----
    # wagging tail
    curve([(205, 830), (105, 800), (70, 705)], 58, INK)
    curve([(205, 830), (105, 800), (70, 705)], 44, (232, 178, 106))
    ellipse(82, 690, 30, 42, (250, 238, 214), 0.5)
    for a in (0.4, 0.9, 1.4):                                   # wag motion arcs
        arc(120, 760, 95, 95, math.pi + a * 0.5, math.pi + a * 0.5 + 0.35, 9, (160, 110, 66))
    ell_o(360, 760, 185, 165, (238, 186, 112), 0, 8)             # seated body
    ellipse(360, 795, 105, 115, (252, 240, 216))                 # chest/belly
    ell_o(215, 905, 88, 42, (238, 186, 112), 0, 7)               # haunch feet
    ell_o(505, 905, 88, 42, (238, 186, 112), 0, 7)
    for fx in (185, 225, 475, 515):
        line(fx, 882, fx, 918, 7, INK)
    # front legs straight, at attention
    rrect(282, 730, 338, 920, 26, INK); rrect(290, 738, 330, 912, 20, (238, 186, 112))
    rrect(382, 730, 438, 920, 26, INK); rrect(390, 738, 430, 912, 20, (238, 186, 112))
    ell_o(310, 922, 52, 30, (252, 240, 216), 0, 6)
    ell_o(410, 922, 52, 30, (252, 240, 216), 0, 6)
    # floppy ears
    ell_o(228, 505, 58, 118, (150, 96, 54), 0.25, 7)
    ell_o(492, 505, 58, 118, (150, 96, 54), -0.25, 7)
    # head, chin up with pride
    ell_o(360, 500, 152, 132, (244, 198, 124), 0, 8)
    ellipse(360, 448, 96, 62, (252, 226, 176))                   # forehead blaze
    ell_o(360, 568, 88, 58, (252, 240, 216), 0, 6)               # muzzle
    ell_o(360, 532, 34, 24, (46, 36, 34), 0, 5)                  # nose
    ellipse(348, 524, 11, 7, (255, 255, 255))
    arc(360, 548, 58, 46, 0.3, math.pi - 0.3, 9, INK)            # dopey grin
    ellipse(392, 600, 26, 36, (244, 128, 142), -0.3)             # tongue lolling
    line(392, 578, 398, 622, 6, (206, 92, 108))
    # eyes looking UP at the tray, delighted
    circle(296, 478, 27, (255, 255, 255)); circle(424, 478, 27, (255, 255, 255))
    circle(296, 462, 14, INK); circle(424, 462, 14, INK)
    circle(301, 456, 5, (255, 255, 255)); circle(429, 456, 5, (255, 255, 255))
    arc(296, 452, 38, 30, math.pi * 1.15, math.pi * 1.85, 10, INK)   # raised brows
    arc(424, 452, 38, 30, math.pi * 1.15, math.pi * 1.85, 10, INK)
    circle(252, 545, 24, (246, 176, 150)); circle(468, 545, 24, (246, 176, 150))
    # guard collar + gold badge
    arc(360, 585, 128, 92, 0.35, math.pi - 0.35, 40, INK)
    arc(360, 585, 128, 92, 0.35, math.pi - 0.35, 28, (52, 92, 168))
    circle(360, 688, 34, INK); circle(360, 688, 28, (250, 204, 72))
    star(360, 688, 19, (214, 150, 32))

    # ---- silver tray balanced on head + cookie stack ----
    ellipse(360, 372, 205, 34, INK)
    ellipse(360, 364, 198, 30, (206, 216, 226))
    ellipse(360, 358, 168, 22, (232, 240, 246))
    cookie(285, 330, 52, 0.15)
    cookie(425, 332, 52, -0.1)
    cookie(355, 302, 54, 0.05)
    cookie(300, 272, 46, -0.2)
    cookie(415, 274, 46, 0.25)
    # crumbs + sparkle of pride
    for cx, cy in ((180, 300), (545, 330), (505, 180), (215, 180)):
        star(cx, cy, 16, (250, 204, 72))
    for cx, cy in ((255, 955), (470, 962), (620, 940)):
        circle(cx, cy, 9, (222, 158, 84))
    # redraw the wagging tail as one clean curve over the floor line
    curve([(215, 845), (120, 825), (78, 735), (92, 668)], 56, INK)
    curve([(215, 845), (120, 825), (78, 735), (92, 668)], 42, (232, 178, 106))
    ellipse(94, 656, 27, 38, (250, 238, 214), 0.35)
    # the emptied cookie jar, tipped over in the foreground — the evidence
    ellipse(838, 912, 96, 74, INK, 1.15)
    ellipse(838, 912, 87, 65, (190, 224, 232), 1.15)
    ellipse(838, 912, 58, 42, (220, 242, 248), 1.15)
    ellipse(770, 852, 44, 30, (150, 198, 214), 1.15)
    ellipse(770, 852, 34, 21, (96, 140, 160), 1.15)
    cookie(712, 918, 30, 0.5)
    cookie(668, 952, 23, -0.4)
    ellipse(952, 968, 38, 17, INK, 0.25)
    ellipse(952, 968, 32, 12, (214, 84, 70), 0.25)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y * S + dy) * CW + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    acc[0] += buf[i]; acc[1] += buf[i + 1]; acc[2] += buf[i + 2]
            n = S * S
            raw += bytes((acc[0] // n, acc[1] // n, acc[2] // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "output.png")
    else:
        path = "output.png"
    write_png(path)
    print(path)


if __name__ == "__main__":
    main()
