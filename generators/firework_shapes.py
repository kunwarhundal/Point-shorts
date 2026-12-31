"""Poińt character reveal: Biscuit the polar-bear cub packs firework shells on a snowy rooftop on New
Year's Eve. Shaped fireworks burst in the same pattern the stars are packed in the shell, so the viewer
sees the pattern being packed, locks in a guess (A/B/C), then the shell launches and bursts.
Round 1 heart, round 2 smiley, round 3 penguin face. Four snow bunnies react.
Look: indigo -> violet night sky, distant teal town skyline with warm windows, snowy rooftop with a
brick chimney, kraft-paper shell with charcoal lift powder, glowing particle bursts with trails,
Inter Display Black headlines.
usage: python3 firework_shapes.py out.mp4 | python3 firework_shapes.py stills prefix t1,t2,...
"""
import sys, math
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, text, rrect, clamp, ease_out, ease_back

HEAD = "Inter Display Black"; BODY = "Inter Display"
RL = 6.8                     # round length
T0 = 0.7                     # round 1 packing started 0.7 s before frame 0 (action already moving)
END_LINE = 1.4
DUR = 2 * RL - T0 + 5.0 + 2.9          # ends 2.9 s after the final burst
INSET = (500, 660, 245)      # shell cross-section centre + radius
BURST = (500, 640, 270)
MORTAR = (420, 1468)

# ------------------------------------------------------------------ shapes
def heart_pts():
    P = []
    for k in range(34):
        t = 2 * math.pi * k / 34
        P.append((math.sin(t) ** 3, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 - 0.1,
                  "#ff3d6e" if k % 2 else "#ff8fb1"))
    return P

def smiley_pts():
    P = [(math.cos(2 * math.pi * k / 30), math.sin(2 * math.pi * k / 30), "#ffd23f") for k in range(30)]
    for sx in (-0.36, 0.36):
        for dx, dy in ((0, 0), (0.07, 0.05), (-0.07, 0.05), (0, 0.11)):
            P.append((sx + dx, -0.36 + dy, "#5ff2ff"))
    for k in range(12):
        a = math.radians(25 + 130 * k / 11)
        P.append((0.56 * math.cos(a), 0.04 + 0.5 * math.sin(a), "#9dff6b"))
    return P

def penguin_pts():
    P = []
    for k in range(30):                                     # head outline (blue)
        a = 2 * math.pi * k / 30
        P.append((0.82 * math.cos(a), 0.95 * math.sin(a), "#4aa3ff"))
    for k in range(22):                                     # heart-shaped face mask (white)
        t = 2 * math.pi * k / 22
        x = 0.58 * math.sin(t) ** 3; y = -0.62 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16
        P.append((x, y + 0.12, "#ffffff"))
    for sx in (-0.26, 0.26):                                # eyes
        for dx, dy in ((0, 0), (0.05, 0.04), (-0.05, 0.04)):
            P.append((sx + dx, -0.22 + dy, "#c86bff"))
    for dx, dy in ((0, 0.08), (-0.08, 0.02), (0.08, 0.02), (-0.04, 0.05), (0.04, 0.05), (0, 0.15)):   # beak
        P.append((dx, 0.05 + dy, "#ff9d1c"))
    return P

SHAPES = [heart_pts(), smiley_pts(), penguin_pts()]
ANSWER = [0, 1, 1]
OPTIONS = [["HEART", "CIRCLE", "STAR"], ["SUN", "SMILEY", "CLOCK"], ["OWL", "PENGUIN", "SNOWMAN"]]

def round_base(k):
    return k * RL - T0

# ------------------------------------------------------------------ scenery (prerendered)
def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc("#0b0a2e")); g.add_color_stop_rgba(0.5, *hexc("#2a1660"))
    g.add_color_stop_rgba(0.78, *hexc("#5a2a7a")); g.add_color_stop_rgba(1, *hexc("#7a3a6e"))
    cr.set_source(g); cr.paint()
    rng = np.random.RandomState(4)
    for _ in range(140):
        x, y, r = rng.rand() * W, rng.rand() * 1150, 0.8 + rng.rand() * 2.2
        cr.set_source_rgba(1, 1, 1, 0.3 + 0.6 * rng.rand()); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    # moon
    rg = cairo.RadialGradient(130, 470, 20, 130, 470, 180)
    rg.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.3); rg.add_color_stop_rgba(1, 1, 0.97, 0.85, 0)
    cr.set_source(rg); cr.arc(130, 470, 180, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#fff3d1")); cr.arc(130, 470, 48, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#1d1250")); cr.arc(152, 460, 43, 0, 2 * math.pi); cr.fill()
    # skyline (two layers)
    for layer, (col, base, hmin, hmax, wmin) in enumerate([("#24305e", 1360, 120, 330, 60), ("#162047", 1420, 80, 240, 80)]):
        x = -20
        while x < W:
            bw = wmin + rng.rand() * 90; bh = hmin + rng.rand() * (hmax - hmin)
            cr.set_source_rgba(*hexc(col)); cr.rectangle(x, base - bh, bw, bh + 200); cr.fill()
            if layer == 1 or rng.rand() < 0.6:
                for wy in np.arange(base - bh + 18, base - 10, 30):
                    for wx in np.arange(x + 10, x + bw - 14, 24):
                        if rng.rand() < 0.35:
                            cr.set_source_rgba(1, 0.82, 0.45, 0.55 + 0.3 * rng.rand()); cr.rectangle(wx, wy, 10, 14); cr.fill()
            x += bw + 6
    # roof: snowy slab + chimney
    cr.set_source_rgba(*hexc("#3b2a4f")); cr.rectangle(0, 1470, W, H - 1470); cr.fill()
    for yy in range(1490, H, 36):
        for xx in range(-40 + (yy // 36 % 2) * 40, W, 80):
            rrect(cr, xx, yy, 74, 30, 6); cr.set_source_rgba(*hexc("#4a3460")); cr.fill()
    g = cairo.LinearGradient(0, 1430, 0, 1500)
    g.add_color_stop_rgba(0, *hexc("#ffffff")); g.add_color_stop_rgba(1, *hexc("#cfd8f2"))
    cr.move_to(0, 1470)
    for xx in range(0, W + 40, 40):
        cr.line_to(xx, 1452 + 8 * math.sin(xx * 0.05))
    cr.line_to(W, 1500); cr.line_to(0, 1500); cr.close_path(); cr.set_source(g); cr.fill()
    # chimney at the right edge (behind the bunnies)
    for yy in range(1240, 1470, 30):
        for xx in range(905 + (yy // 30 % 2) * 22, 1080, 44):
            rrect(cr, xx, yy, 40, 26, 3); cr.set_source_rgba(*hexc("#b3473d")); cr.fill()
    rrect(cr, 890, 1222, 200, 34, 10); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
    return s
BG = make_bg()

def twinkle(cr, t):
    rng = np.random.RandomState(9)
    for k in range(18):
        x, y, ph = rng.rand() * W, rng.rand() * 1100, rng.rand() * 6
        a = 0.5 + 0.5 * math.sin(t * 3 + ph)
        cr.set_source_rgba(1, 1, 1, 0.6 * a); pl.star(cr, x, y, 7 * a + 2, 4, 0.3); cr.fill()

def snow(cr, t):
    rng = np.random.RandomState(13)
    for k in range(36):
        x0, sp, sz, ph = rng.rand() * W, 30 + rng.rand() * 50, 2 + rng.rand() * 4, rng.rand() * 6
        y = (rng.rand() * H + sp * t) % H
        x = (x0 + 20 * math.sin(t * 0.7 + ph)) % W
        cr.set_source_rgba(1, 1, 1, 0.55); cr.arc(x, y, sz, 0, 2 * math.pi); cr.fill()

# ------------------------------------------------------------------ characters
def ell(cr, x, y, rx, ry, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(rx, ry); cr.new_sub_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()

def biscuit(cr, t, mood, arm):
    """polar-bear cub at bottom-left, goggles up, red scarf. arm: 0 rest .. 1 reaching up/right"""
    x, y = 205, 1585
    bob = 5 * math.sin(t * 4)
    jump = 0
    if mood == "cheer": jump = abs(math.sin(t * 9)) * 26
    cr.save(); cr.translate(x, y - jump + bob)
    # body
    cr.set_source_rgba(0, 0, 0, 0.18); ell(cr, 6, 210, 150, 26); cr.fill()
    g = cairo.RadialGradient(-40, 40, 20, 0, 80, 190)
    g.add_color_stop_rgba(0, *hexc("#ffffff")); g.add_color_stop_rgba(1, *hexc("#d8e2f2"))
    ell(cr, 0, 95, 140, 135); cr.set_source(g); cr.fill()
    # legs
    for s in (-1, 1):
        ell(cr, s * 70, 205, 52, 32); cr.set_source_rgba(*hexc("#eef3fb")); cr.fill()
        cr.set_source_rgba(*hexc("#9aa7c0")); ell(cr, s * 70, 212, 22, 12); cr.fill()
    # left arm resting / right arm reaching toward the shell
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgba(*hexc("#e7eef9")); cr.set_line_width(58)
    cr.move_to(-100, 60); cr.line_to(-128, 150 - (60 if mood == "cheer" else 0) - (math.sin(t * 18) * 40 if mood == "cheer" else 0)); cr.stroke()
    ax = 110 + 80 * arm; ay = 50 - 150 * arm
    if mood == "cheer": ax, ay = 140, -90 + 30 * math.sin(t * 18 + 1)
    cr.move_to(95, 60); cr.line_to(ax, ay); cr.stroke()
    # head
    ell(cr, 0, -55, 108, 96); cr.set_source(g); cr.fill()
    for s in (-1, 1):
        ell(cr, s * 76, -128, 32, 30); cr.set_source_rgba(*hexc("#f3f7fd")); cr.fill()
        ell(cr, s * 76, -126, 16, 15); cr.set_source_rgba(*hexc("#ffc2d1")); cr.fill()
    # goggles on the forehead
    cr.set_source_rgba(*hexc("#2b2f45")); rrect(cr, -100, -118, 200, 20, 10); cr.fill()
    for s in (-1, 1):
        ell(cr, s * 38, -108, 34, 26); cr.set_source_rgba(*hexc("#ffb000")); cr.fill()
        ell(cr, s * 38, -108, 24, 17); cr.set_source_rgba(*hexc("#7fe7ff")); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.8); ell(cr, s * 38 - 8, -113, 7, 4); cr.fill()
    # muzzle + face
    ell(cr, 0, -25, 50, 38); cr.set_source_rgba(*hexc("#f8f2ea")); cr.fill()
    ell(cr, 0, -40, 15, 11); cr.set_source_rgba(*hexc("#1b1d2b")); cr.fill()
    if mood in ("cheer", "proud"):
        cr.set_source_rgba(*hexc("#1b1d2b")); cr.set_line_width(6)
        for s in (-1, 1): cr.arc(s * 40, -60, 11, math.pi * 1.15, math.pi * 1.85); cr.stroke()
        cr.arc(0, -22, 18, 0.15 * math.pi, 0.85 * math.pi); cr.stroke()
        cr.set_source_rgba(1, 0.5, 0.6, 0.5)
        for s in (-1, 1): ell(cr, s * 64, -36, 13, 9); cr.fill()
    else:
        look = 1 if mood == "look" else 0
        for s in (-1, 1):
            cr.set_source_rgba(*hexc("#1b1d2b")); ell(cr, s * 40 + 6 * look, -64 - 6 * look, 10, 12); cr.fill()
            cr.set_source_rgba(1, 1, 1, 1); ell(cr, s * 40 + 6 * look - 3, -69 - 6 * look, 3.5, 3.5); cr.fill()
        cr.set_source_rgba(*hexc("#1b1d2b")); cr.set_line_width(5)
        cr.move_to(-10, -20); cr.curve_to(-4, -14, 4, -14, 10, -20); cr.stroke()
    # scarf
    rrect(cr, -92, 18, 184, 34, 17); cr.set_source_rgba(*hexc("#e8323f")); cr.fill()
    rrect(cr, 40, 30, 34, 90, 14); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.9)
    for k in range(5): cr.rectangle(-80 + k * 36, 18, 10, 34); cr.fill()
    cr.restore()

def mortar(cr, t, loaded):
    x, y = MORTAR
    cr.save(); cr.translate(x, y)
    cr.set_source_rgba(0, 0, 0, 0.25); ell(cr, 0, 64, 70, 14); cr.fill()
    g = cairo.LinearGradient(-48, 0, 48, 0)
    g.add_color_stop_rgba(0, *hexc("#1f5f52")); g.add_color_stop_rgba(0.5, *hexc("#39a58c")); g.add_color_stop_rgba(1, *hexc("#1a4a40"))
    cr.move_to(-46, -70); cr.line_to(46, -70); cr.line_to(52, 62); cr.line_to(-52, 62); cr.close_path(); cr.set_source(g); cr.fill()
    ell(cr, 0, -70, 46, 12); cr.set_source_rgba(*hexc("#0f2a25")); cr.fill()
    for yy in (-30, 20):
        rrect(cr, -52, yy, 104, 12, 5); cr.set_source_rgba(*hexc("#ffd23f")); cr.fill()
    cr.restore()

BUN_COLS = ["#ffffff", "#e9dccb", "#d5d9e6", "#f2d4dc"]
SCARF = ["#3ec1ff", "#ffb020", "#7dff6a", "#c26bff"]
def bunny(cr, x, y, i, t, mood, jump=0.0):
    bob = 3 * math.sin(t * 5 + i * 1.7)
    cr.save(); cr.translate(x, y - jump + bob)
    col = BUN_COLS[i]
    cr.set_source_rgba(0, 0, 0, 0.18); ell(cr, 0, 92, 62, 12); cr.fill()
    ell(cr, 0, 40, 58, 58); cr.set_source_rgba(*hexc(col)); cr.fill()
    # ears
    tilt = 0.12 * math.sin(t * 3 + i)
    if mood == "cheer": tilt = 0.3 * math.sin(t * 16 + i)
    for s in (-1, 1):
        ell(cr, s * 22, -78, 14, 46, s * (0.18 + tilt)); cr.set_source_rgba(*hexc(col)); cr.fill()
        ell(cr, s * 22, -76, 7, 34, s * (0.18 + tilt)); cr.set_source_rgba(*hexc("#ffb8c8")); cr.fill()
    ell(cr, 0, -20, 50, 44); cr.set_source_rgba(*hexc(col)); cr.fill()
    # face
    cr.set_source_rgba(*hexc("#20202c"))
    if mood == "cheer":
        cr.set_line_width(4)
        for s in (-1, 1): cr.arc(s * 18, -26, 7, math.pi * 1.1, math.pi * 1.9); cr.stroke()
        ell(cr, 0, -2, 10, 9); cr.fill()
    elif mood == "shock":
        for s in (-1, 1): ell(cr, s * 18, -28, 8, 10); cr.fill()
        ell(cr, 0, -2, 7, 9); cr.fill()
    else:
        for s in (-1, 1): ell(cr, s * 18 - 3, -30, 6, 7); cr.fill()
        cr.set_source_rgba(*hexc("#ff8fa8")); ell(cr, 0, -14, 6, 4); cr.fill()
    rrect(cr, -40, 16, 80, 16, 8); cr.set_source_rgba(*hexc(SCARF[i])); cr.fill()
    if mood == "cheer":
        cr.set_source_rgba(*hexc(col)); cr.set_line_width(20); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for s in (-1, 1):
            cr.move_to(s * 44, 30); cr.line_to(s * 70, -20 + 10 * math.sin(t * 20 + i + s)); cr.stroke()
    cr.restore()

def bubble(cr, x, y, msg, age, col="#ffffff", size=36, dur=1.4):
    if age < 0 or age > dur: return
    sc = ease_back(clamp(age / 0.2)) * (1 if age < dur - 0.2 else clamp((dur - age) / 0.2))
    if sc < 0.02: return
    cr.select_font_face(HEAD, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)
    w = cr.text_extents(msg)[2] + 44; h = size + 30
    cr.save(); cr.translate(x, y); cr.scale(sc, sc)
    rrect(cr, -w / 2, -h / 2, w, h, h / 2); cr.set_source_rgba(*hexc(col)); cr.fill()
    cr.move_to(-10, h / 2 - 2); cr.line_to(10, h / 2 - 2); cr.line_to(0, h / 2 + 18); cr.close_path(); cr.fill()
    pl.FONT = HEAD; text(cr, msg, 0, 0, size, "#1b1440")
    cr.restore()

# ------------------------------------------------------------------ icons for option cards
def icon(cr, name, x, y, s, col="#2a1660"):
    cr.save(); cr.translate(x, y); cr.set_source_rgba(*hexc(col)); cr.set_line_width(s * 0.12)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if name == "HEART":
        cr.move_to(0, s * 0.45); cr.curve_to(-s * 0.9, -s * 0.1, -s * 0.45, -s * 0.75, 0, -s * 0.3)
        cr.curve_to(s * 0.45, -s * 0.75, s * 0.9, -s * 0.1, 0, s * 0.45); cr.fill()
    elif name == "CIRCLE":
        cr.arc(0, 0, s * 0.45, 0, 2 * math.pi); cr.stroke()
    elif name == "STAR":
        pl.star(cr, 0, 0, s * 0.55, 5, 0.45); cr.fill()
    elif name == "SUN":
        cr.arc(0, 0, s * 0.28, 0, 2 * math.pi); cr.fill()
        for k in range(8):
            a = k * math.pi / 4
            cr.move_to(s * 0.38 * math.cos(a), s * 0.38 * math.sin(a)); cr.line_to(s * 0.55 * math.cos(a), s * 0.55 * math.sin(a)); cr.stroke()
    elif name == "SMILEY":
        cr.arc(0, 0, s * 0.48, 0, 2 * math.pi); cr.stroke()
        for sx in (-0.17, 0.17): cr.arc(sx * s, -s * 0.12, s * 0.06, 0, 2 * math.pi); cr.fill()
        cr.arc(0, 0, s * 0.27, 0.2 * math.pi, 0.8 * math.pi); cr.stroke()
    elif name == "CLOCK":
        cr.arc(0, 0, s * 0.48, 0, 2 * math.pi); cr.stroke()
        cr.move_to(0, 0); cr.line_to(0, -s * 0.32); cr.move_to(0, 0); cr.line_to(s * 0.22, s * 0.08); cr.stroke()
    elif name == "OWL":
        ell(cr, 0, s * 0.05, s * 0.42, s * 0.48); cr.stroke()
        for sx in (-1, 1):
            cr.arc(sx * s * 0.17, -s * 0.05, s * 0.13, 0, 2 * math.pi); cr.stroke()
            cr.move_to(sx * s * 0.2, -s * 0.36); cr.line_to(sx * s * 0.36, -s * 0.6); cr.line_to(sx * s * 0.38, -s * 0.3); cr.fill()
        cr.move_to(-s * 0.06, s * 0.12); cr.line_to(s * 0.06, s * 0.12); cr.line_to(0, s * 0.24); cr.close_path(); cr.fill()
    elif name == "PENGUIN":
        ell(cr, 0, 0, s * 0.42, s * 0.5); cr.fill()
        cr.set_source_rgba(1, 1, 1, 1)
        cr.move_to(0, s * 0.35); cr.curve_to(-s * 0.55, 0, -s * 0.2, -s * 0.45, 0, -s * 0.2)
        cr.curve_to(s * 0.2, -s * 0.45, s * 0.55, 0, 0, s * 0.35); cr.fill()
        cr.set_source_rgba(*hexc(col))
        for sx in (-1, 1): cr.arc(sx * s * 0.12, -s * 0.1, s * 0.05, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc("#ff9d1c")); cr.move_to(-s * 0.07, s * 0.02); cr.line_to(s * 0.07, s * 0.02); cr.line_to(0, s * 0.14); cr.close_path(); cr.fill()
    elif name == "SNOWMAN":
        cr.arc(0, s * 0.22, s * 0.3, 0, 2 * math.pi); cr.stroke()
        cr.arc(0, -s * 0.28, s * 0.2, 0, 2 * math.pi); cr.stroke()
        cr.rectangle(-s * 0.2, -s * 0.62, s * 0.4, s * 0.12); cr.fill()
    cr.restore()

# ------------------------------------------------------------------ fireworks
def placed_count(k, lt):
    """stars packed so far in round k at local time lt (packing runs 0.1 .. 2.9 s)"""
    n = len(SHAPES[k])
    return int(clamp((lt - 0.1) / 2.8) * n + 0.0001)

def draw_inset(cr, k, lt, scale=1.0, cx=None, cy=None):
    x0, y0, r = INSET
    cx = x0 if cx is None else cx; cy = y0 if cy is None else cy; r *= scale
    if r < 4: return
    cr.save()
    # glow + kraft shell
    rg = cairo.RadialGradient(cx, cy, r * 0.8, cx, cy, r * 1.35)
    rg.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.35); rg.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
    cr.set_source(rg); cr.arc(cx, cy, r * 1.35, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#c98d4f")); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#8a5a2b")); cr.set_line_width(r * 0.05); cr.arc(cx, cy, r * 0.96, 0, 2 * math.pi); cr.stroke()
    cr.set_source_rgba(*hexc("#2b2433")); cr.arc(cx, cy, r * 0.9, 0, 2 * math.pi); cr.fill()
    rng = np.random.RandomState(3)
    for _ in range(160):
        a, d = rng.rand() * 2 * math.pi, math.sqrt(rng.rand()) * r * 0.86
        cr.set_source_rgba(0.45, 0.42, 0.5, 0.6); cr.arc(cx + d * math.cos(a), cy + d * math.sin(a), r * 0.012 + 1, 0, 2 * math.pi); cr.fill()
    n = placed_count(k, lt)
    P = SHAPES[k]
    for j in range(n):
        px, py, col = P[j]
        tp = 0.1 + 2.8 * j / len(P)
        pop = ease_back(clamp((lt - tp) / 0.18))
        rr = r * 0.055 * pop
        sx, sy = cx + px * r * 0.72, cy + py * r * 0.72
        g = cairo.RadialGradient(sx - rr * 0.3, sy - rr * 0.3, 1, sx, sy, rr)
        g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(0.5, *hexc(col)); g.add_color_stop_rgba(1, *[c * 0.6 for c in hexc(col)[:3]], 1)
        cr.set_source(g); cr.arc(sx, sy, rr, 0, 2 * math.pi); cr.fill()
    cr.restore()

def burst(cr, k, age, big=1.0, life=2.6):
    """firework burst of shape k, age seconds after the explosion"""
    if age < 0 or age > life: return
    bx, by, S = BURST; S *= big
    P = SHAPES[k]
    fl = clamp(1 - age / 0.25)
    if fl > 0:
        rg = cairo.RadialGradient(bx, by, 10, bx, by, 420)
        rg.add_color_stop_rgba(0, 1, 1, 0.9, 0.85 * fl); rg.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        cr.set_source(rg); cr.arc(bx, by, 420, 0, 2 * math.pi); cr.fill()
    out = ease_out(clamp(age / 0.45))
    droop = (25 if life > 3 else 70) * max(0, age - 0.9) ** 2
    fade = clamp((life - age) / 1.0)
    for j, (px, py, col) in enumerate(P):
        tx, ty = bx + px * S, by + py * S
        x = bx + (tx - bx) * out; y = by + (ty - by) * out + droop
        # trail
        o2 = ease_out(clamp((age - 0.09) / 0.45))
        x2 = bx + (tx - bx) * o2; y2 = by + (ty - by) * o2 + 70 * max(0, age - 0.99) ** 2
        c = hexc(col)
        if age < 0.7:
            cr.set_source_rgba(c[0], c[1], c[2], 0.55 * fade); cr.set_line_width(6)
            cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(x2 + (x2 - x) * 2.5, y2 + (y2 - y) * 2.5); cr.line_to(x, y); cr.stroke()
        tw = 0.75 + 0.25 * math.sin(age * 30 + j * 2.1)
        rr = 13 * tw
        g = cairo.RadialGradient(x, y, 1, x, y, rr * 2.6)
        g.add_color_stop_rgba(0, 1, 1, 1, fade); g.add_color_stop_rgba(0.25, c[0], c[1], c[2], 0.9 * fade); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
        cr.set_source(g); cr.arc(x, y, rr * 2.6, 0, 2 * math.pi); cr.fill()
        # falling glitter
        if age > 0.6:
            for q in range(2):
                ga = age - 0.6 - q * 0.25
                if ga > 0:
                    cr.set_source_rgba(c[0], c[1], c[2], 0.5 * fade * clamp(1 - ga / 1.2))
                    cr.arc(x + 6 * math.sin(j + q), y + 60 * ga + 20 * ga * ga, 3, 0, 2 * math.pi); cr.fill()

def small_burst(cr, x, y, col, age, n=26, R=150):
    if age < 0 or age > 1.8: return
    out = ease_out(clamp(age / 0.4)); fade = clamp((1.8 - age) / 0.8); c = hexc(col)
    for j in range(n):
        a = 2 * math.pi * j / n
        px = x + math.cos(a) * R * out; py = y + math.sin(a) * R * out + 60 * max(0, age - 0.6) ** 2
        g = cairo.RadialGradient(px, py, 1, px, py, 22)
        g.add_color_stop_rgba(0, 1, 1, 1, fade); g.add_color_stop_rgba(0.3, c[0], c[1], c[2], 0.85 * fade); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
        cr.set_source(g); cr.arc(px, py, 22, 0, 2 * math.pi); cr.fill()

# ------------------------------------------------------------------ frame
def phase(t):
    k = int(clamp((t + T0) // RL, 0, 2))
    return k, t - round_base(k)

LOCK0, LOCK1, LAUNCH1 = 3.0, 4.3, 5.0     # local times: lock-in 3-2-1, shell flight, burst

def card(cr, x, y, w, h, letter, name, state, pop):
    if pop <= 0.02: return
    cr.save(); cr.translate(x, y); s = ease_back(pop); cr.scale(s, s)
    fill = {"idle": "#fff6e6", "right": "#3ddc84", "wrong": "#8b7fa8", "lock": "#fff6e6"}[state]
    cr.set_source_rgba(0, 0, 0, 0.3); rrect(cr, -w / 2 + 6, -h / 2 + 10, w, h, 26); cr.fill()
    cr.set_source_rgba(*hexc(fill)); rrect(cr, -w / 2, -h / 2, w, h, 26); cr.fill()
    if state == "lock":
        cr.set_source_rgba(*hexc("#ffd23f")); cr.set_line_width(6); rrect(cr, -w / 2, -h / 2, w, h, 26); cr.stroke()
    ic = "#ffffff" if state == "right" else ("#5a4f78" if state == "wrong" else "#2a1660")
    rrect(cr, -w / 2 + 12, -h / 2 + 12, 52, 52, 14); cr.set_source_rgba(*hexc("#2a1660" if state != "right" else "#ffffff")); cr.fill()
    pl.FONT = HEAD; text(cr, letter, -w / 2 + 38, -h / 2 + 38, 34, "#ffffff" if state != "right" else "#1f8a4f")
    icon(cr, name, 18, -12, 86, ic)
    text(cr, name, 0, h / 2 - 30, 30, ic, maxw=w - 20)
    if state == "right":
        cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(w / 2 - 62, -h / 2 + 40); cr.line_to(w / 2 - 46, -h / 2 + 56); cr.line_to(w / 2 - 20, -h / 2 + 22); cr.stroke()
    cr.restore()

BUN_X = [600, 715, 830, 935]
BUN_Y = [1620, 1660, 1615, 1655]
REACT = [["I KNEW IT!", "AWW!"], ["HE'S SMILING!", "YES!!"], ["A PENGUIN!!", "HAPPY NEW YEAR!"]]

def frame(cr, t):
    k, lt = phase(t)
    cr.set_source_surface(BG, 0, 0); cr.paint()
    twinkle(cr, t)
    # previous round's burst fading
    if k > 0: burst(cr, k - 1, t - (round_base(k - 1) + LAUNCH1))
    # side fireworks for the finale
    fin = t - (round_base(2) + LAUNCH1)
    if fin > 0.3:
        small_burst(cr, 200, 380, "#ffd23f", fin - 0.3); small_burst(cr, 820, 450, "#5ff2ff", fin - 0.55)
        small_burst(cr, 260, 900, "#ff3d6e", fin - 0.9, R=120); small_burst(cr, 780, 860, "#9dff6b", fin - 1.1, R=120)
    burst(cr, k, lt - LAUNCH1, big=1.12 if k == 2 else 1.0, life=4.0 if k == 2 else 2.6)
    # shell inset / flight
    if lt < LOCK1:
        pop = 1.0 if k == 0 else ease_back(clamp(lt / 0.25))
        draw_inset(cr, k, lt, scale=pop)
    elif lt < LAUNCH1:
        u = (lt - LOCK1) / (LAUNCH1 - LOCK1)
        if u < 0.3:                                    # inset shrinks into a ball and drops into the mortar
            v = ease_out(u / 0.3)
            x = INSET[0] + (MORTAR[0] - INSET[0]) * v; y = INSET[1] + (MORTAR[1] - 80 - INSET[1]) * v
            draw_inset(cr, k, lt, scale=1 - 0.88 * v, cx=x, cy=y)
        else:                                          # launch: glowing shell rises with sparks
            v = (u - 0.3) / 0.7
            x = MORTAR[0] + (BURST[0] - MORTAR[0]) * ease_out(v); y = MORTAR[1] - 80 + (BURST[1] - MORTAR[1] + 80) * ease_out(v)
            for q in range(10):
                vq = max(0, v - q * 0.035)
                qx = MORTAR[0] + (BURST[0] - MORTAR[0]) * ease_out(vq); qy = MORTAR[1] - 80 + (BURST[1] - MORTAR[1] + 80) * ease_out(vq)
                cr.set_source_rgba(1, 0.8, 0.4, 0.6 * (1 - q / 10)); cr.arc(qx + 4 * math.sin(q * 3 + t * 40), qy, 9 - q * 0.6, 0, 2 * math.pi); cr.fill()
            rg = cairo.RadialGradient(x, y, 2, x, y, 40)
            rg.add_color_stop_rgba(0, 1, 1, 0.9, 1); rg.add_color_stop_rgba(1, 1, 0.7, 0.3, 0)
            cr.set_source(rg); cr.arc(x, y, 40, 0, 2 * math.pi); cr.fill()
    snow(cr, t)
    # option cards
    for j in range(3):
        st = "idle"
        if LOCK0 <= lt < LAUNCH1 + 0.25: st = "lock"
        if lt >= LAUNCH1 + 0.25: st = "right" if j == ANSWER[k] else "wrong"
        pop = clamp((lt - 0.15 - 0.08 * j) / 0.25) if k > 0 else 1.0
        if lt > RL - 0.25 and k < 2: pop = clamp((RL - lt) / 0.25)
        letter = "ABC"[j]
        card(cr, 205 + 290 * j, 1150, 260, 196, letter, OPTIONS[k][j], st, pop)
    # characters
    mood = "look"
    if lt >= LAUNCH1 + 0.2: mood = "cheer" if lt < LAUNCH1 + 1.6 else "proud"
    if LOCK0 <= lt < LOCK1: mood = "proud"
    arm = 0.0
    if 0.05 < lt < 2.95: arm = 0.5 + 0.5 * math.sin(lt * 14)
    mortar(cr, t, True)
    biscuit(cr, t, mood, arm)
    for i in range(4):
        bm = "idle"
        if LAUNCH1 <= lt < LAUNCH1 + 0.35: bm = "shock"
        elif lt >= LAUNCH1 + 0.35: bm = "cheer" if lt < LAUNCH1 + 1.7 or k == 2 else "idle"
        jump = abs(math.sin(t * 9 + i)) * 24 if bm == "cheer" else 0
        bunny(cr, BUN_X[i], BUN_Y[i], i, t, bm, jump)
    # reactions
    ra = lt - (LAUNCH1 + 0.35)
    bubble(cr, 700, 1440, REACT[k][0], ra, size=32 if k < 2 else 28)
    bubble(cr, 230, 1330, REACT[k][1], ra - 0.35, col="#ffd23f", size=34)
    # HUD
    cr.save()
    g = cairo.LinearGradient(0, 0, 0, 380)
    g.add_color_stop_rgba(0, 0.03, 0.02, 0.12, 0.75); g.add_color_stop_rgba(1, 0.03, 0.02, 0.12, 0)
    cr.rectangle(0, 0, W, 380); cr.set_source(g); cr.fill(); cr.restore()
    pl.FONT = HEAD
    text(cr, "WHAT SHAPE WILL", 495, 148, 76, "#ffffff", maxw=860)
    text(cr, "IT EXPLODE INTO?", 495, 228, 76, "#ffd23f", maxw=860)
    rrect(cr, 330, 280, 330, 56, 28); cr.set_source_rgba(1, 1, 1, 0.16); cr.fill()
    pl.FONT = BODY; text(cr, f"ROUND {k + 1} / 3", 495, 308, 34, "#ffffff")
    # status line under the inset
    if lt < LOCK0:
        msg = "Watch how the stars are packed..." if lt < 1.8 else "Pick A, B or C!"
        pl.FONT = BODY; text(cr, msg, 495, 960, 40, "#ffffff", outline=5, outline_color="#1a1040")
    elif lt < LOCK1:
        n = 3 - int((lt - LOCK0) / ((LOCK1 - LOCK0) / 3))
        n = max(1, n)
        pl.FONT = HEAD; text(cr, "LOCK IN!", 495, 960, 50, "#ffd23f", outline=6, outline_color="#1a1040")
        frac = ((lt - LOCK0) % ((LOCK1 - LOCK0) / 3)) / ((LOCK1 - LOCK0) / 3)
        cr.set_source_rgba(0.05, 0.03, 0.15, 0.65); cr.arc(INSET[0], INSET[1], 120, 0, 2 * math.pi); cr.fill()
        cr.set_line_width(14); cr.set_source_rgba(*hexc("#ffd23f")); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.arc(INSET[0], INSET[1], 104, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - frac)); cr.stroke()
        pl.FONT = HEAD; text(cr, str(n), INSET[0], INSET[1], 130, "#ffffff")
    elif lt < LAUNCH1:
        pl.FONT = HEAD; text(cr, "LAUNCH!", 495, 960, 50, "#ff8fb1", outline=6, outline_color="#1a1040")
    elif lt < LAUNCH1 + 1.6 or k == 2:
        nm = OPTIONS[k][ANSWER[k]]
        if lt > LAUNCH1 + 0.3:
            pl.FONT = HEAD; text(cr, f"IT'S A {nm}!", 495, 960, 58, "#3ddc84", outline=6, outline_color="#1a1040")
    # closing line
    endt = DUR - END_LINE
    if t >= endt:
        a = clamp((t - endt) / 0.25)
        cr.set_source_rgba(0.03, 0.02, 0.12, 0.6 * a); rrect(cr, 110, 380, 780, 120, 40); cr.fill()
        pl.FONT = HEAD; text(cr, "Your score: 0, 1, 2 or 3?", 495, 440, 54, "#ffffff", alpha=a, maxw=740)

# ------------------------------------------------------------------ audio
def plink(f, vol):
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 18) * vol
def whistle(dur, vol):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 900 + 1600 * (tt / dur) ** 1.3
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt))
    return w * np.minimum(1, tt / 0.05) * vol + np.random.RandomState(1).randn(n) * 0.04 * vol
def boom(vol):
    n = int(1.6 * SR); tt = np.arange(n) / SR
    f = 45 + 70 * np.exp(-tt * 12)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4)
    nz = np.convolve(np.random.RandomState(5).randn(n), np.ones(8) / 8, mode="same") * np.exp(-tt * 3.5)
    return (body * 0.9 + nz * 0.8) * vol
def crackle(dur, vol, seed=2):
    n = int(dur * SR); out = np.zeros(n); rng = np.random.RandomState(seed)
    for _ in range(int(dur * 45)):
        o = rng.randint(0, n - 800); a = rng.rand()
        out[o:o + 800] += np.random.RandomState(o).randn(800) * np.exp(-np.arange(800) / 90) * a
    tt = np.arange(n) / SR
    return out * np.clip(1.2 - tt / dur, 0, 1) * vol
def squeak(f0, f1, dur, vol):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * tt / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / dur) * vol

def audio():
    tr = pl.Track(DUR)
    chords = [[261.63, 329.63, 392.0], [293.66, 369.99, 440.0], [246.94, 311.13, 369.99], [220.0, 277.18, 329.63]]
    tr.music(bpm=112, chords=[[c * 1.0 for c in ch] for ch in [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]],
             start=0, end=DUR - 0.3, vol=0.07, drums=True, bells=True)
    scale = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.5, 1568.0]
    for k in range(3):
        b = round_base(k)
        n = len(SHAPES[k])
        for j in range(n):
            tp = b + 0.1 + 2.8 * j / n
            if tp >= 0: tr.add(tp, plink(scale[(j * 3 + k) % len(scale)], 0.07))
        for q in range(3):
            tr.add(b + LOCK0 + q * (LOCK1 - LOCK0) / 3, pl.tick(0.28)); tr.add(b + LOCK0 + q * (LOCK1 - LOCK0) / 3, pl.tone(880, 0.12, 0.1, 0.002, 0.08))
        tr.add(b + LOCK1, pl.whoosh(0.3, 0.2)); tr.add(b + LOCK1 + 0.2, pl.kick(0.5))
        tr.add(b + LOCK1 + 0.22, whistle(LAUNCH1 - LOCK1 - 0.22, 0.12))
        tr.add(b + LAUNCH1, boom(0.55 if k < 2 else 0.7)); tr.add(b + LAUNCH1 + 0.15, crackle(1.8, 0.14, k + 3))
        tr.add(b + LAUNCH1 + 0.25, pl.ding(0.22))
        for i in range(4):
            tr.add(b + LAUNCH1 + 0.4 + i * 0.09, squeak(900 + i * 120, 1500 + i * 150, 0.16, 0.07))
    fb = round_base(2) + LAUNCH1
    for d, v in ((0.3, 0.35), (0.55, 0.3), (0.9, 0.3), (1.1, 0.28)):
        tr.add(fb + d, boom(v)); tr.add(fb + d + 0.1, crackle(1.0, 0.08, int(d * 10)))
    tr.add(fb + 0.3, pl.chime_up(0.18))
    return tr

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in sys.argv[3].split(","):
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); frame(cr, float(tt))
            cr.set_source_rgba(1, 0, 1, 0.12); cr.rectangle(0, 1536, W, H - 1536); cr.fill(); cr.rectangle(950, 0, W - 950, 1536); cr.fill()
            s.write_to_png(f"{sys.argv[2]}_{tt}.png")
        print("dur", DUR)
    else:
        pl.render(frame, DUR, audio(), sys.argv[1])
