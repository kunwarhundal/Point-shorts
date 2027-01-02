"""Poińt character reveal: Chip the beaver chews a log into a sculpture, lap by lap. The rough shape
shows up first, the viewer locks in A/B/C, then the last layer reveals the details.
Round 1 duck (boot / teapot decoys), round 2 rocket (pencil / lighthouse), round 3 ... himself.
Forest-animal crowd (from behind) reacts.
Look: golden-hour forest clearing (peach -> amber sky, layered teal pine silhouettes, god rays), tree
stump stage with sawdust, maple log with end-grain rings, flying wood chips, cream option cards with
green tick; TeX Gyre Adventor Bold headlines + Open Sans Bold cards.
usage: python3 beaver_carve.py out.mp4 | python3 beaver_carve.py stills prefix t1,t2,...
"""
import sys, math
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, text, rrect, clamp, ease_out, ease_back
from scipy import ndimage

HEAD, BODY = "TeX Gyre Adventor", "Open Sans"
BX, BY, BW, BH = 330, 470, 420, 640           # log block on screen
CELL = 6
GW, GH = BW // CELL, BH // CELL
RL = 6.6
BASES = [-0.6, 6.0, 12.6]
T_LOCK0, T_LOCK1 = 2.5, 3.6                    # local lock-in window
L_TIMES = [(0.0, 1.0), (1.0, 2.0), (2.0, 3.0), (3.0, 4.6), (4.6, 5.15)]   # layer chew windows (local)
BANDS = [1e9, 105, 58, 30, 13, 0]              # distance bands (px) for the layers
T_REVEAL = 5.2
END0 = BASES[2] + T_REVEAL + 1.9
DUR = round(END0 + 1.5, 2)
WOOD, WOODD, WOODL = "#d9a066", "#9c6233", "#f2c896"

# ------------------------------------------------------------------ sculpture shapes (block-local px)
def pedestal(cr):
    cr.rectangle(30, 590, 360, 50)

def duck(cr):
    cr.save(); cr.translate(205, 465); cr.scale(170, 112); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.close_path()
    cr.new_sub_path(); cr.arc(275, 270, 92, 0, 2 * math.pi); cr.close_path()
    cr.move_to(350, 252); cr.line_to(412, 282); cr.line_to(350, 312); cr.close_path()
    cr.move_to(62, 440); cr.line_to(24, 330); cr.line_to(130, 402); cr.close_path()
    cr.rectangle(120, 540, 180, 52)
    pedestal(cr)

def rocket(cr):
    cr.move_to(150, 180); cr.curve_to(150, 110, 185, 60, 210, 30); cr.curve_to(235, 60, 270, 110, 270, 180)
    cr.line_to(270, 500); cr.line_to(150, 500); cr.close_path()
    cr.move_to(152, 360); cr.line_to(72, 500); cr.line_to(72, 530); cr.line_to(152, 490); cr.close_path()
    cr.move_to(268, 360); cr.line_to(348, 500); cr.line_to(348, 530); cr.line_to(268, 490); cr.close_path()
    cr.rectangle(172, 500, 76, 40)
    cr.rectangle(196, 538, 28, 54)
    pedestal(cr)

def rocket_hole(cr):
    cr.arc(210, 265, 34, 0, 2 * math.pi)

def beaver_statue(cr):
    cr.save(); cr.translate(235, 405); cr.scale(108, 150); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.close_path()
    cr.new_sub_path(); cr.arc(250, 205, 84, 0, 2 * math.pi); cr.close_path()
    cr.new_sub_path(); cr.arc(192, 135, 24, 0, 2 * math.pi); cr.close_path()
    cr.new_sub_path(); cr.arc(308, 135, 24, 0, 2 * math.pi); cr.close_path()
    cr.rectangle(232, 270, 36, 40)
    cr.save(); cr.translate(95, 520); cr.rotate(-0.45); cr.scale(92, 38); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.close_path()
    cr.save(); cr.translate(185, 568); cr.scale(46, 24); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.close_path()
    cr.save(); cr.translate(285, 568); cr.scale(46, 24); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.close_path()
    pedestal(cr)

def beaver_holes(cr):
    # gap between the teeth
    cr.rectangle(248, 282, 4, 28)

SHAPES = [(duck, None), (rocket, rocket_hole), (beaver_statue, beaver_holes)]
OPTIONS = [["BOOT", "DUCK", "TEAPOT"], ["PENCIL", "LIGHTHOUSE", "ROCKET"], ["BEAVER", "BEAR", "SQUIRREL"]]
ANSWER = [1, 2, 0]
REVEAL = ["A DUCK!", "A ROCKET!", "HIMSELF!"]

def shape_path(cr, k, fresh=True):
    f, hole = SHAPES[k]
    if fresh: cr.new_path()
    f(cr)
    if hole: hole(cr)

def shape_mask(k):
    s = cairo.ImageSurface(cairo.FORMAT_A8, BW, BH)
    cr = cairo.Context(s); cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    f, hole = SHAPES[k]
    # union of the parts (winding), then holes cut out
    cr.set_fill_rule(cairo.FILL_RULE_WINDING); f(cr); cr.set_source_rgba(0, 0, 0, 1); cr.fill()
    if hole:
        cr.set_operator(cairo.OPERATOR_CLEAR); hole(cr); cr.fill()
    s.flush()
    a = np.frombuffer(s.get_data(), dtype=np.uint8).reshape(BH, s.get_stride())[:, :BW]
    return a > 127

def removal_times(k):
    m = shape_mask(k)
    d = ndimage.distance_transform_edt(~m)             # px distance to the sculpture
    rng = np.random.RandomState(10 + k)
    times = np.full((GH, GW), np.inf)
    for gy in range(GH):
        for gx in range(GW):
            sub = d[gy * CELL:(gy + 1) * CELL, gx * CELL:(gx + 1) * CELL]
            dc = sub.min()
            if dc <= 0.5 and sub.max() <= 0.5: continue    # fully inside: never removed
            dd = sub.mean()
            for L in range(5):
                if BANDS[L + 1] <= dd < BANDS[L] or (L == 4 and dd < BANDS[4]):
                    break
            a0, a1 = L_TIMES[L]
            cx, cy = gx * CELL + CELL / 2 - BW / 2, gy * CELL + CELL / 2 - BH * 0.55
            ang = (math.atan2(cy, cx) + math.pi / 2) % (2 * math.pi) / (2 * math.pi)   # clockwise from top
            u = clamp(ang + rng.rand() * 0.04, 0, 0.999)
            times[gy, gx] = a0 + (a1 - a0) * u
    return times

TIMES = [removal_times(k) for k in range(3)]

# ------------------------------------------------------------------ static art
def make_bg():
    sc = pl.SCALE
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * sc), int(H * sc)); cr = cairo.Context(s); cr.scale(sc, sc)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc("#ffcf9e")); g.add_color_stop_rgba(0.35, *hexc("#ffb36b"))
    g.add_color_stop_rgba(0.62, *hexc("#f08a4b")); g.add_color_stop_rgba(1, *hexc("#a94f3a"))
    cr.set_source(g); cr.paint()
    rg = cairo.RadialGradient(760, 700, 30, 760, 700, 600)
    rg.add_color_stop_rgba(0, 1, 0.98, 0.85, 0.95); rg.add_color_stop_rgba(0.15, 1, 0.93, 0.7, 0.5); rg.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    cr.set_source(rg); cr.paint()
    # god rays
    for i in range(9):
        a = math.radians(95 + i * 14)
        cr.move_to(760, 700); cr.line_to(760 + 2400 * math.cos(a - 0.03), 700 + 2400 * math.sin(a - 0.03))
        cr.line_to(760 + 2400 * math.cos(a + 0.03), 700 + 2400 * math.sin(a + 0.03)); cr.close_path()
        cr.set_source_rgba(1, 0.95, 0.8, 0.08); cr.fill()
    # pine layers
    rng = np.random.RandomState(3)
    for layer, (col, base, hmin, hmax, step) in enumerate([("#2f6b6a", 1000, 160, 300, 70), ("#1f4f55", 1110, 220, 380, 90), ("#143640", 1230, 280, 460, 120)]):
        x = -60
        while x < W + 60:
            h = hmin + rng.rand() * (hmax - hmin); w = h * 0.42
            cr.move_to(x, base - h)
            for tier in range(5):
                yy = base - h + h * (tier + 1) / 5
                ww = w * (tier + 1) / 5
                cr.line_to(x + ww / 2, yy); cr.line_to(x + ww * 0.25, yy)
            for tier in range(4, -1, -1):
                yy = base - h + h * (tier + 1) / 5
                ww = w * (tier + 1) / 5
                cr.line_to(x - ww * 0.25, yy); cr.line_to(x - ww / 2, yy)
            cr.close_path(); cr.set_source_rgba(*hexc(col, 0.9)); cr.fill()
            cr.rectangle(x - 6, base - 4, 12, 60); cr.fill()
            x += step * (0.7 + rng.rand() * 0.6)
        cr.rectangle(0, base, W, H - base); cr.set_source_rgba(*hexc(col, 0.9)); cr.fill()
    # meadow + stump stage
    g = cairo.LinearGradient(0, 1180, 0, H)
    g.add_color_stop_rgba(0, *hexc("#5d8a3a")); g.add_color_stop_rgba(1, *hexc("#2f4d22"))
    cr.set_source(g); cr.rectangle(0, 1180, W, H - 1180); cr.fill()
    cr.save(); cr.translate(540, 1150); cr.scale(330, 56)
    cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc("#7a4a26")); cr.fill()
    cr.rectangle(210, 1150, 660, 80); cr.fill()
    cr.save(); cr.translate(540, 1150); cr.scale(330, 56); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc("#e3b27a")); cr.fill()
    for r in range(1, 9):
        cr.save(); cr.translate(540, 1150); cr.scale(330 * r / 9, 56 * r / 9); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*hexc("#a8733f", 0.45)); cr.set_line_width(2.5); cr.stroke()
    return s

def make_wood():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, BW, BH); cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, BW, 0)
    g.add_color_stop_rgba(0, *hexc(WOODD)); g.add_color_stop_rgba(0.18, *hexc(WOOD)); g.add_color_stop_rgba(0.55, *hexc(WOODL))
    g.add_color_stop_rgba(0.85, *hexc(WOOD)); g.add_color_stop_rgba(1, *hexc(WOODD))
    cr.set_source(g); cr.paint()
    rng = np.random.RandomState(8)
    for k in range(34):
        x0 = rng.rand() * BW; amp = 4 + rng.rand() * 10; ph = rng.rand() * 6
        cr.set_source_rgba(0.45, 0.24, 0.08, 0.18 + 0.15 * rng.rand()); cr.set_line_width(1.2 + rng.rand() * 2)
        cr.move_to(x0, 0)
        for y in range(0, BH + 20, 20): cr.line_to(x0 + amp * math.sin(y * 0.013 + ph), y)
        cr.stroke()
    for k in range(5):
        x, y = 60 + rng.rand() * 300, 60 + rng.rand() * 520
        for r in range(4):
            cr.save(); cr.translate(x, y); cr.scale(1, 2.2); cr.arc(0, 0, 4 + r * 4, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(0.4, 0.2, 0.05, 0.35); cr.set_line_width(1.5); cr.stroke()
    return s

BG = make_bg(); WOODS = make_wood()

# ------------------------------------------------------------------ beaver
def beaver(cr, x, y, face, t, chewing, mood=0.0, scale=1.0):
    """face = +1 looks right. mood>0 cheering (arms up)."""
    cr.save(); cr.translate(x, y); cr.scale(face * scale, scale)
    bob = math.sin(t * 28) * 3 if chewing else math.sin(t * 4) * 2
    # tail
    cr.save(); cr.translate(-62, 60); cr.rotate(0.5 + 0.1 * math.sin(t * 6)); cr.scale(52, 20)
    cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(*hexc("#5b3a29")); cr.fill()
    cr.save(); cr.translate(-62, 60); cr.rotate(0.5 + 0.1 * math.sin(t * 6))
    cr.set_source_rgba(0.2, 0.1, 0.05, 0.5); cr.set_line_width(2)
    for i in range(-3, 4):
        cr.move_to(i * 12 - 8, -16); cr.line_to(i * 12 + 8, 16)
    cr.stroke(); cr.restore()
    # body
    cr.save(); cr.translate(0, 30); cr.scale(50, 62); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc("#8b5a3c")); cr.fill()
    cr.save(); cr.translate(12, 38); cr.scale(30, 44); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc("#d8a77d")); cr.fill()
    # feet
    for fx in (-18, 22):
        cr.save(); cr.translate(fx, 92); cr.scale(20, 9); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*hexc("#3b2418")); cr.fill()
    # arms
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(14); cr.set_source_rgba(*hexc("#7a4c31"))
    if mood > 0:
        cr.move_to(20, 10); cr.line_to(40, -40 - 10 * math.sin(t * 12)); cr.stroke()
        cr.move_to(-14, 10); cr.line_to(-34, -42 - 10 * math.cos(t * 12)); cr.stroke()
    else:
        cr.move_to(22, 14); cr.line_to(50, -6 + bob); cr.stroke()
    # head
    hy = -38 + bob
    cr.arc(14, hy, 40, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#8b5a3c")); cr.fill()
    for ex in (-10, 30):
        cr.arc(ex - 4, hy - 34, 11, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#6b4330")); cr.fill()
    # snout
    cr.save(); cr.translate(40, hy + 10); cr.scale(24, 18); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc("#c9936a")); cr.fill()
    cr.arc(56, hy + 2, 7, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#2a1810")); cr.fill()
    # teeth
    open_ = 4 + 4 * math.sin(t * 28) if chewing else 0
    rrect(cr, 38, hy + 22 + open_ * 0.3, 18, 20, 4); cr.set_source_rgba(*hexc("#fff6e0")); cr.fill()
    cr.set_source_rgba(0.5, 0.35, 0.2, 0.8); cr.set_line_width(1.5); cr.move_to(47, hy + 23 + open_ * 0.3); cr.line_to(47, hy + 41); cr.stroke()
    # eye
    cr.arc(26, hy - 10, 8, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
    cr.arc(28, hy - 10, 5, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#1a0f08")); cr.fill()
    cr.arc(30, hy - 12, 1.8, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
    if mood > 0:   # happy closed-eye arc
        cr.arc(26, hy - 10, 9, math.pi * 1.1, math.pi * 1.9); cr.set_source_rgba(*hexc("#8b5a3c")); cr.set_line_width(5); cr.stroke()
    cr.restore()

# ------------------------------------------------------------------ crowd (from behind)
CROWD = [(110, "rabbit"), (290, "raccoon"), (480, "fox"), (660, "rabbit2"), (850, "hedgehog")]
def crowd(cr, t, cheer):
    for i, (x, kind) in enumerate(CROWD):
        jump = cheer * abs(math.sin(t * 9 + i)) * 38
        y = 1470 - jump
        col = {"rabbit": "#d9d2c8", "raccoon": "#7d7d86", "fox": "#e0702e", "rabbit2": "#b59a83", "hedgehog": "#6a4b35"}[kind]
        cr.save(); cr.translate(x, y)
        if kind.startswith("rabbit"):
            for ex in (-22, 22):
                cr.save(); cr.translate(ex, -95); cr.rotate(ex * 0.006); cr.scale(16, 50); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
                cr.set_source_rgba(*hexc(col)); cr.fill()
        elif kind == "fox" or kind == "raccoon":
            for ex in (-1, 1):
                cr.move_to(ex * 20, -70); cr.line_to(ex * 52, -128); cr.line_to(ex * 58, -60); cr.close_path()
                cr.set_source_rgba(*hexc(col)); cr.fill()
        cr.arc(0, -40, 66, 0, 2 * math.pi); cr.set_source_rgba(*hexc(col)); cr.fill()
        if kind == "hedgehog":
            for k in range(14):
                a = math.pi + k * math.pi / 13
                cr.move_to(66 * math.cos(a - 0.12), -40 + 66 * math.sin(a - 0.12)); cr.line_to(92 * math.cos(a), -40 + 92 * math.sin(a))
                cr.line_to(66 * math.cos(a + 0.12), -40 + 66 * math.sin(a + 0.12)); cr.close_path()
            cr.set_source_rgba(*hexc("#4a3222")); cr.fill()
        if kind == "raccoon":
            for k in range(3):
                cr.arc(0, -40, 66 - 10 - k * 0, math.pi * (1.15 + k * 0.25), math.pi * (1.25 + k * 0.25))
            cr.set_source_rgba(0.2, 0.2, 0.22, 0.0); cr.stroke()
        # rim light
        cr.arc(0, -40, 66, math.pi * 1.15, math.pi * 1.6); cr.set_source_rgba(1, 0.85, 0.6, 0.55); cr.set_line_width(5); cr.stroke()
        cr.arc(0, 40, 80, math.pi, 2 * math.pi); cr.set_source_rgba(*hexc(col)); cr.fill()
        if cheer > 0.3:   # paws up
            for ex in (-1, 1):
                cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(20); cr.set_source_rgba(*hexc(col))
                cr.move_to(ex * 60, 10); cr.line_to(ex * 86, -60 - 20 * abs(math.sin(t * 9 + i))); cr.stroke()
        cr.restore()

# ------------------------------------------------------------------ chips
def chips(cr, k, lt):
    T = TIMES[k]
    rng = np.random.RandomState(k)
    ys, xs = np.where((T < lt) & (T > lt - 0.9))
    for gy, gx in zip(ys, xs):
        if (gy * 7 + gx * 3) % 7: continue
        age = lt - T[gy, gx]
        x0, y0 = BX + gx * CELL + CELL / 2, BY + gy * CELL + CELL / 2
        h = (gy * 92821 + gx * 68917) % 1000 / 1000.0
        ox = x0 - (BX + BW / 2)
        vx = (1 if ox > 0 else -1) * (120 + 260 * h); vy = -260 - 300 * ((h * 7) % 1)
        x = x0 + vx * age; y = y0 + vy * age + 1400 * age * age
        if y > 1180: continue
        cr.save(); cr.translate(x, y); cr.rotate(age * 12 + h * 6)
        cr.set_source_rgba(*hexc(WOODL if h > 0.5 else WOOD)); rrect(cr, -7, -3.5, 14, 7, 3); cr.fill(); cr.restore()

def chew_point(k, lt):
    T = TIMES[k]
    ys, xs = np.where(np.abs(T - lt) < 0.12)
    if len(xs) == 0: return None
    return BX + xs.mean() * CELL + CELL / 2, BY + ys.mean() * CELL + CELL / 2

# ------------------------------------------------------------------ frame
def round_of(t):
    k = 0
    for i, b in enumerate(BASES):
        if t >= b: k = i
    return k, t - BASES[k]

def draw_log(cr, k, lt, drop):
    T = TIMES[k]
    cr.save(); cr.translate(0, drop)
    # shadow on stump
    cr.save(); cr.translate(BX + BW / 2, BY + BH + 8); cr.scale(230, 20); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(0.25, 0.12, 0.04, 0.4); cr.fill()
    cr.save(); cr.translate(BX, BY)
    # remaining cells
    cr.new_path()
    rem = T > lt
    for gy in range(GH):
        row = rem[gy]; gx = 0
        while gx < GW:
            if row[gx]:
                g0 = gx
                while gx < GW and row[gx]: gx += 1
                cr.rectangle(g0 * CELL, gy * CELL, (gx - g0) * CELL, CELL)
            else: gx += 1
    SHAPES[k][0](cr)
    cr.set_fill_rule(cairo.FILL_RULE_WINDING)
    cr.clip()
    cr.set_source_surface(WOODS, 0, 0); cr.paint()
    # holes of the sculpture (only once carved)
    cr.restore(); cr.restore()
    if SHAPES[k][1] and lt > L_TIMES[4][0] + 0.3:
        cr.save(); cr.translate(BX, BY + drop); SHAPES[k][1](cr)
        cr.set_source_rgba(*hexc("#ffc58a", clamp((lt - L_TIMES[4][0] - 0.3) / 0.2))); cr.fill(); cr.restore()
    # outline once finished
    if lt >= T_REVEAL - 0.05:
        a = clamp((lt - T_REVEAL + 0.05) / 0.2)
        cr.save(); cr.translate(BX, BY + drop); shape_path(cr, k)
        cr.set_source_rgba(0.35, 0.17, 0.05, 0.55 * a); cr.set_line_width(4); cr.stroke(); cr.restore()
        # shine sweep
        sw = (lt - T_REVEAL) / 0.6
        if 0 <= sw <= 1:
            cr.save(); cr.translate(BX, BY + drop); shape_path(cr, k); cr.clip()
            x = -150 + sw * (BW + 300)
            g = cairo.LinearGradient(x - 80, 0, x + 80, 0)
            g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 0.9, 0.6); g.add_color_stop_rgba(1, 1, 1, 1, 0)
            cr.set_source(g); cr.paint(); cr.restore()

def sparkle(cr, x, y, r, a):
    cr.save(); cr.translate(x, y)
    cr.move_to(0, -r); cr.curve_to(0, 0, 0, 0, r, 0); cr.curve_to(0, 0, 0, 0, 0, r); cr.curve_to(0, 0, 0, 0, -r, 0); cr.curve_to(0, 0, 0, 0, 0, -r)
    cr.set_source_rgba(1, 1, 0.85, a); cr.fill(); cr.restore()

def frame(cr, t):
    cr.save(); cr.scale(1 / pl.SCALE, 1 / pl.SCALE); cr.set_source_surface(BG, 0, 0); cr.paint(); cr.restore()
    k, lt = round_of(t)
    drop = 0.0
    if k > 0 and lt < 0.35: drop = -900 * (1 - ease_out(lt / 0.35))
    # previous sculpture leaving (slides off right)
    if k > 0 and lt < 0.35:
        cr.save(); cr.translate(900 * ease_out(lt / 0.35), 0); draw_log(cr, k - 1, 99, 0); cr.restore()
    draw_log(cr, k, lt, drop)
    chips(cr, k, lt)
    # beaver
    chewing = 0 <= lt < L_TIMES[4][1] and drop == 0
    cp = chew_point(k, lt) if chewing else None
    if cp:
        cx, cy = cp
        face = 1 if cx < BX + BW / 2 else -1
        bx = cx - face * 82; by = cy + 25
        bx = min(max(bx, 90), 930); by = min(max(by, 540), 1060)
    else:
        face, bx, by = 1, 210, 1050
    beaver(cr, bx, by, face, t, chewing, mood=1.0 if lt >= T_REVEAL else 0.0)
    if L_TIMES[4][0] <= lt < L_TIMES[4][1]:   # speed lines
        for i in range(6):
            a = t * 20 + i
            cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(4)
            cr.arc(BX + BW / 2, BY + BH / 2, 360 + 20 * (i % 3), a, a + 0.5); cr.stroke()
    # sparkles after reveal
    if lt >= T_REVEAL:
        for i in range(7):
            ph = (lt - T_REVEAL) * 2 + i * 0.37
            a = max(0, math.sin(ph * math.pi)) if ph < 1.5 + i * 0.37 else 0
            sparkle(cr, BX + 40 + (i * 61) % 340, BY + 60 + (i * 137) % 520, 26, a)
    cheer = clamp((lt - T_REVEAL) / 0.2) * (1 if lt < T_REVEAL + 1.5 else clamp(1 - (lt - T_REVEAL - 1.5) / 0.4))
    if k == 2 and lt >= T_REVEAL: cheer = clamp((lt - T_REVEAL) / 0.2)
    crowd(cr, t, cheer)

    # ---------------- HUD
    pl.FONT = HEAD
    text(cr, "WHAT IS HE CHEWING", 500, 150, 64, "#ffffff", outline=10, outline_color="#5a2a14")
    text(cr, "THE LOG INTO?", 500, 222, 64, "#ffffff", outline=10, outline_color="#5a2a14")
    for i in range(3):
        col = "#ffffff" if i == k else "#ffffff"
        cr.arc(430 + i * 70, 290, 16 if i == k else 11, 0, 2 * math.pi)
        cr.set_source_rgba(*hexc("#5a2a14" if i != k else "#ffd23f")); cr.fill()
    pl.FONT = BODY; text(cr, f"ROUND {k + 1}/3", 500, 335, 30, "#5a2a14")
    # option cards
    opts = OPTIONS[k]
    show = clamp((lt - 0.15) / 0.3) if k > 0 else 1.0
    for i in range(3):
        x = 80 + i * 285 + 135 - 135 + 135
        cx = 80 + i * 290 + 125
        y = 1300
        a = ease_back(clamp(show * 1.5 - i * 0.25)) if show < 1 else 1
        if a <= 0: continue
        correct = lt >= T_REVEAL and i == ANSWER[k]
        wrong = lt >= T_REVEAL and i != ANSWER[k]
        cr.save(); cr.translate(cx, y); cr.scale(a * (1.08 if correct else 1), a * (1.08 if correct else 1))
        fill = "#2fbf5b" if correct else ("#fff3dc" if not wrong else "#e8dccb")
        rrect(cr, -125, -50, 250, 100, 26); cr.set_source_rgba(*hexc(fill, 0.55 if wrong else 0.97)); cr.fill()
        rrect(cr, -125, -50, 250, 100, 26); cr.set_source_rgba(*hexc("#5a2a14", 0.6 if wrong else 1)); cr.set_line_width(5); cr.stroke()
        cr.arc(-88, 0, 26, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#5a2a14" if not correct else "#ffffff")); cr.fill()
        pl.FONT = HEAD; text(cr, "ABC"[i], -88, 0, 32, "#fff3dc" if not correct else "#2fbf5b")
        pl.FONT = BODY; text(cr, opts[i], 22, 0, 34, "#ffffff" if correct else "#3a1d0e", maxw=150, alpha=0.6 if wrong else 1)
        cr.restore()
    # lock-in
    if T_LOCK0 <= lt < T_LOCK1 + 0.6:
        a = clamp((lt - T_LOCK0) / 0.2)
        n = 3 - int((lt - T_LOCK0) / ((T_LOCK1 - T_LOCK0) / 3))
        lab = f"LOCK IN YOUR GUESS · {max(n, 1)}" if lt < T_LOCK1 else "LOCKED!"
        rrect(cr, 150, 1380, 700, 70, 35); cr.set_source_rgba(*hexc("#d62828" if lt < T_LOCK1 else "#5a2a14", 0.95 * a)); cr.fill()
        pl.FONT = HEAD; text(cr, lab, 500, 1415, 38, "#ffffff", alpha=a)
    if lt >= T_REVEAL and t < END0:
        a = ease_back(clamp((lt - T_REVEAL) / 0.3))
        cr.save(); cr.translate(500, 420); cr.scale(a, a)
        rrect(cr, -260, -52, 520, 104, 52); cr.set_source_rgba(*hexc("#2fbf5b")); cr.fill()
        rrect(cr, -260, -52, 520, 104, 52); cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(5); cr.stroke()
        pl.FONT = HEAD; text(cr, REVEAL[k], 0, 2, 62, "#ffffff", maxw=480)
        cr.restore()
    if t >= END0:
        a = ease_out(clamp((t - END0) / 0.3))
        rrect(cr, 90, 385, 820, 110, 40); cr.set_source_rgba(*hexc("#5a2a14", 0.93 * a)); cr.fill()
        pl.FONT = HEAD; text(cr, "How many did you get? 0, 1, 2 or 3?", 500, 440, 42, "#ffffff", alpha=a, maxw=770)

# ------------------------------------------------------------------ audio
def gnaw(dur, vol):
    n = int(dur * SR); tt = np.arange(n) / SR
    w = np.random.RandomState(int(dur * 100)).randn(n)
    w = np.convolve(w, np.ones(4) / 4, mode="same")
    am = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * tt))) * (0.6 + 0.4 * np.random.RandomState(2).rand(n) ** 4)
    return w * am * vol

def cheer(dur, vol):
    n = int(dur * SR); tt = np.arange(n) / SR
    rng = np.random.RandomState(9)
    w = rng.randn(n); w = np.convolve(w, np.ones(18) / 18, mode="same")
    env = np.minimum(1, tt / 0.15) * np.exp(-tt / (dur * 0.6))
    out = w * env * vol * 3
    for k in range(int(dur * 14)):
        o = int(rng.rand() * (n - 2000)); c = pl.noise(0.03, vol * 0.8, 0.008)
        out[o:o + len(c)] += c * env[o]
    return out

def audio():
    tr = pl.Track(DUR)
    chords = [[293.66, 369.99, 440.0], [246.94, 293.66, 369.99], [196.0, 246.94, 293.66], [220.0, 277.18, 329.63]]
    tr.music(bpm=112, chords=chords, start=0, end=DUR - 1.2, vol=0.065, drums=True, bells=True)
    for k in range(3):
        b = BASES[k]
        for L in range(5):
            a0, a1 = L_TIMES[L]
            s0 = max(0, b + a0)
            if b + a1 > 0:
                tr.add(s0, gnaw(b + a1 - s0, 0.07 if L < 4 else 0.11))
        if k > 0: tr.add(b, pl.whoosh(0.35, 0.25)); tr.add(b + 0.33, pl.kick(0.5))
        for j in range(3):
            tr.add(b + T_LOCK0 + j * (T_LOCK1 - T_LOCK0) / 3, pl.tick(0.25))
        tr.add(b + T_LOCK1, pl.pop(0.3))
        tr.add(b + L_TIMES[4][0], pl.whoosh(0.5, 0.2))
        tr.add(b + T_REVEAL, pl.ding(0.3)); tr.add(b + T_REVEAL + 0.05, pl.chime_up(0.22))
        tr.add(b + T_REVEAL + 0.05, cheer(1.8 if k < 2 else 2.6, 0.12 if k < 2 else 0.18))
    return tr

if __name__ == "__main__":
    print("DUR", DUR)
    if sys.argv[1] == "stills":
        for ts in sys.argv[3].split(","):
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            cr = cairo.Context(s); frame(cr, float(ts))
            s.write_to_png(f"{sys.argv[2]}_{ts}.png")
    else:
        pl.render(frame, DUR, audio(), sys.argv[1])
