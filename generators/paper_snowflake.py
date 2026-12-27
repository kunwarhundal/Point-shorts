"""Poińt character Short: Pebble the penguin cuts a paper snowflake while her 6 little chicks watch,
worried. Five strange cuts, then three unfolds: a heart?.. a penguin?!.. six penguins in a ring:
it's all six chicks. (Make Cut-out Snowflakes Day, Dec 27.)
Look: cosy igloo interior (ice-block wall in powder blue + lavender, warm lantern glow), white paper
with a soft blue back side, Archivo Black headlines + Poppins bubbles.
usage: python3 paper_snowflake.py out.mp4 | python3 paper_snowflake.py stills prefix t1,t2,...
"""
import sys, math
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, text, rrect, clamp, ease_out, ease_back

HEAD, BODY = "Archivo Black", "Poppins"
D = 2400; C = D / 2; R = 1100.0           # design surface: paper disc radius R around (C, C)
DEG = math.pi / 180

# ------------------------------------------------------------------ the design (6-fold dihedral)
def penguin_path(cr, s):
    """penguin silhouette pointing along +x, centred at origin, unit size s"""
    def ell(x, y, rx, ry, rot=0):
        cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(rx, ry)
        cr.new_sub_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    ell(-0.05 * s, 0, 0.62 * s, 0.42 * s)            # body
    ell(0.62 * s, 0, 0.30 * s, 0.30 * s)              # head
    ell(0.05 * s, 0.42 * s, 0.34 * s, 0.11 * s, 0.75)  # flippers (out like holding hands)
    ell(0.05 * s, -0.42 * s, 0.34 * s, 0.11 * s, -0.75)
    ell(-0.66 * s, 0.2 * s, 0.1 * s, 0.16 * s)        # feet
    ell(-0.66 * s, -0.2 * s, 0.1 * s, 0.16 * s)
    cr.new_sub_path()                                 # beak tip
    cr.move_to(0.88 * s, -0.08 * s); cr.line_to(1.06 * s, 0); cr.line_to(0.88 * s, 0.08 * s); cr.close_path()

def heart_path(cr, s):
    """heart pointing outward (+x), centred near origin"""
    cr.new_sub_path()
    cr.move_to(-s, 0)
    cr.curve_to(-0.2 * s, -1.0 * s, 0.9 * s, -1.1 * s, 0.75 * s, -0.4 * s)
    cr.curve_to(0.65 * s, 0.0, 0.85 * s, 0.0, 0.75 * s, 0.4 * s)
    cr.curve_to(0.9 * s, 1.1 * s, -0.2 * s, 1.0 * s, -s, 0)
    cr.close_path()

def at_polar(cr, ang_deg, rad):
    cr.translate(C, C); cr.rotate(ang_deg * DEG); cr.translate(rad, 0)

# cuts, in the order Pebble makes them
def cut_penguins(cr):
    for k in range(6):
        cr.save(); at_polar(cr, 30 + 60 * k, 0.53 * R); penguin_path(cr, 0.24 * R); cr.restore()
def cut_hearts(cr):
    for k in range(6):
        cr.save(); at_polar(cr, 60 * k, 0.62 * R); heart_path(cr, 0.13 * R); cr.restore()
def cut_star(cr):
    cr.save(); cr.translate(C, C); pl.star(cr, 0, 0, 0.2 * R, 6, 0.5, 0); cr.restore()
def cut_scallops(cr):
    for k in range(36):
        a = (5 + 10 * k) * DEG
        cr.new_sub_path(); cr.arc(C + R * math.cos(a), C + R * math.sin(a), 0.055 * R, 0, 2 * math.pi)
def cut_diamonds(cr):
    for k in range(12):
        cr.save(); at_polar(cr, 15 + 30 * k, 0.86 * R)
        cr.new_sub_path(); cr.move_to(-0.07 * R, 0); cr.line_to(0, -0.035 * R); cr.line_to(0.07 * R, 0)
        cr.line_to(0, 0.035 * R); cr.close_path(); cr.restore()
        cr.save(); at_polar(cr, 15 + 30 * k, 0.3 * R)
        cr.new_sub_path(); cr.arc(0, 0, 0.035 * R, 0, 2 * math.pi); cr.restore()

CUTS = [cut_penguins, cut_hearts, cut_star, cut_scallops, cut_diamonds]
# where the scissors travel for each cut (centre angle, radius, loop rx, ry) in design units
CUT_LOOP = [(30, 0.53 * R, 0.36 * R, 0.16 * R), (0, 0.62 * R, 0.14 * R, 0.13 * R), (15, 0.12 * R, 0.1 * R, 0.1 * R),
            (15, 0.98 * R, 0.08 * R, 0.25 * R), (15, 0.86 * R, 0.08 * R, 0.05 * R)]

def make_paper(ncuts, back=False):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, D, D)
    cr = cairo.Context(surf)
    g = cairo.RadialGradient(C - 300, C - 300, 100, C, C, R)
    if back:
        g.add_color_stop_rgba(0, *hexc("#e4f1ff")); g.add_color_stop_rgba(1, *hexc("#b9d6f5"))
    else:
        g.add_color_stop_rgba(0, *hexc("#ffffff")); g.add_color_stop_rgba(1, *hexc("#eef4fb"))
    cr.arc(C, C, R, 0, 2 * math.pi); cr.set_source(g); cr.fill()
    # faint paper grain
    rng = np.random.RandomState(1)
    cr.set_source_rgba(0.6, 0.7, 0.85, 0.08); cr.set_line_width(2)
    for i in range(160):
        a = rng.rand() * 6.283; rr = rng.rand() * R
        x, y = C + rr * math.cos(a), C + rr * math.sin(a)
        cr.move_to(x, y); cr.line_to(x + 30 * rng.randn(), y + 30 * rng.randn()); cr.stroke()
    cr.set_operator(cairo.OPERATOR_CLEAR)
    for k in range(ncuts):
        CUTS[k](cr); cr.fill()
    surf.flush()
    return surf

print("building paper surfaces...", flush=True)
PAPER = [make_paper(k) for k in range(6)]
BACK = make_paper(5, back=True)

# ------------------------------------------------------------------ timeline
T_CUT = [0.0, 1.7, 3.4, 5.1, 6.8]; CUT_LEN = 1.35
T_LOCK = 8.25
T_U1, T_U2, T_U3 = 9.7, 11.9, 14.1
U_LEN = 0.8
T_COUNT = 15.3; COUNT_STEP = 0.36
T_US = T_COUNT + 6 * COUNT_STEP + 0.15        # "IT'S ALL OF US!"
T_END = T_US + 2.2
DUR = round(T_END + 1.5, 2)

def ncuts_at(t):
    return sum(1 for tc in T_CUT if t >= tc + CUT_LEN * 0.92)

# view: (sector a0, a1 in degrees, scale, pivot x, pivot y)
V0 = (0, 30, 0.74, 500, 1235)
V1 = (-30, 30, 0.66, 500, 1170)
V2 = (-30, 90, 0.5, 500, 1040)
V3 = (-150, 210, 0.36, 500, 830)

def lerp(a, b, u): return a + (b - a) * u
def lerpv(A, B, u): return tuple(lerp(a, b, u) for a, b in zip(A, B))

def view_at(t):
    """returns (view, flip) where flip = (fold_angle, old_a0, old_a1, p) or None"""
    if t < T_U1: return V0, None
    if t < T_U1 + U_LEN:
        p = ease_out((t - T_U1) / U_LEN)
        v = lerpv(V0, V1, p); return (v[0] * 0 + 0, 30, v[2], v[3], v[4]), (0, 0, 30, p, v)
    if t < T_U2: return V1, None
    if t < T_U2 + U_LEN:
        p = ease_out((t - T_U2) / U_LEN)
        v = lerpv(V1, V2, p); return (-30, 30, v[2], v[3], v[4]), (30, -30, 30, p, v)
    if t < T_U3: return V2, None
    if t < T_U3 + 1.0:
        p = ease_out((t - T_U3) / 1.0)
        v = lerpv(V2, V3, p); return v, None
    return V3, None

def sector_path(cr, a0, a1, rad):
    cr.move_to(0, 0); cr.arc(0, 0, rad, a0 * DEG, a1 * DEG); cr.close_path()

def draw_paper(cr, t, view, flip, ncuts, spin=0.0):
    a0, a1, sc, px, py = view
    if flip: sc, px, py = flip[4][2], flip[4][3], flip[4][4]
    # rotate so the sector centre points up
    if flip: centre = lerp((flip[1] + flip[2]) / 2, (flip[1] + flip[2]) / 2 + (flip[0] - (flip[1] + flip[2]) / 2), flip[3])
    else: centre = (a0 + a1) / 2
    cr.save(); cr.translate(px, py); cr.rotate((-90 - centre) * DEG + spin); cr.scale(sc, sc)
    src = PAPER[ncuts]
    # drop shadow
    cr.save(); cr.translate(14 / sc, 22 / sc)
    if a1 - a0 < 359: sector_path(cr, a0 * 1, a1, R)
    else: cr.arc(0, 0, R, 0, 2 * math.pi)
    cr.set_source_rgba(0.1, 0.1, 0.35, 0.22); cr.fill(); cr.restore()
    cr.save()
    if a1 - a0 < 359:
        sector_path(cr, a0, a1, R + 2); cr.clip()
    cr.set_source_surface(src, -C, -C); cr.paint()
    cr.restore()
    if flip:
        fa, oa0, oa1, p, _ = flip
        cr.save(); cr.rotate(fa * DEG); cr.scale(1, math.cos(math.pi * p)); cr.rotate(-fa * DEG)
        sector_path(cr, oa0, oa1, R + 2); cr.clip()
        cr.set_source_surface(BACK if p < 0.5 else src, -C, -C); cr.paint()
        if p >= 0.5:
            cr.set_source_rgba(0.5, 0.6, 0.9, 0.25 * (1 - p) * 2); cr.paint()
        cr.restore()
    cr.restore()
    return centre, sc, px, py

def design_to_screen(ang_deg, rad, centre, sc, px, py, spin=0.0):
    a = (ang_deg - 90 - centre) * DEG + spin
    return px + rad * sc * math.cos(a), py + rad * sc * math.sin(a)

# ------------------------------------------------------------------ scenery + characters
def make_bg():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc("#2c3f91")); g.add_color_stop_rgba(0.6, *hexc("#4a3797"))
    g.add_color_stop_rgba(1, *hexc("#2a2266"))
    cr.set_source(g); cr.paint()
    # ice blocks (curved rows of an igloo wall)
    rng = np.random.RandomState(4)
    for row in range(0, 24):
        y = row * 92 - 40
        off = (row % 2) * 90
        for col in range(-1, 8):
            x = col * 180 + off
            rrect(cr, x + 6, y + 6, 168, 80, 22)
            cr.set_source_rgba(1, 1, 1, 0.10 + 0.08 * rng.rand()); cr.fill_preserve()
            cr.set_source_rgba(0.35, 0.4, 0.75, 0.18); cr.set_line_width(3); cr.stroke()
            cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(3)
            cr.move_to(x + 26, y + 18); cr.line_to(x + 90, y + 18); cr.stroke()
    # warm lantern glow, upper left
    rg = cairo.RadialGradient(150, 520, 10, 150, 520, 700)
    rg.add_color_stop_rgba(0, 1, 0.82, 0.5, 0.55); rg.add_color_stop_rgba(1, 1, 0.82, 0.5, 0)
    cr.set_source(rg); cr.paint()
    # floor (snow) at the bottom
    cr.move_to(0, 1380); cr.curve_to(300, 1340, 700, 1340, W, 1380); cr.line_to(W, H); cr.line_to(0, H); cr.close_path()
    fg = cairo.LinearGradient(0, 1340, 0, H)
    fg.add_color_stop_rgba(0, *hexc("#f4f8ff")); fg.add_color_stop_rgba(1, *hexc("#cfdcf5"))
    cr.set_source(fg); cr.fill()
    # paper scraps table shadow
    surf.flush(); return surf
BG = make_bg()

def lantern(cr, t):
    x, y = 150, 520
    cr.set_source_rgba(*hexc("#5a3b2a")); cr.set_line_width(4); cr.move_to(x, 300); cr.line_to(x, y - 60); cr.stroke()
    rrect(cr, x - 40, y - 60, 80, 110, 18); cr.set_source_rgba(*hexc("#ffcf6b")); cr.fill()
    fl = 0.8 + 0.2 * math.sin(t * 13) * math.sin(t * 7.3)
    cr.set_source_rgba(1, 0.97, 0.8, fl); cr.arc(x, y, 22, 0, 2 * math.pi); cr.fill()
    rrect(cr, x - 48, y - 72, 96, 18, 6); cr.set_source_rgba(*hexc("#5a3b2a")); cr.fill()
    rrect(cr, x - 48, y + 46, 96, 14, 6); cr.fill()

CHICKS = [(95, 1450), (205, 1478), (318, 1452), (682, 1452), (795, 1478), (905, 1450)]
CHICK_TINT = ["#ff6f9f", "#4cb8ff", "#ffcf3d", "#5ed47a", "#a77bff", "#ff9a4d"]   # little scarves

def chick(cr, x, y, i, t, mood, jump=0.0, glow=0.0):
    bob = 4 * math.sin(t * 5 + i * 1.3)
    y = y - jump + bob
    s = 1.0
    cr.save(); cr.translate(x, y)
    if glow > 0:
        rg = cairo.RadialGradient(0, -20, 10, 0, -20, 110)
        rg.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.7 * glow); rg.add_color_stop_rgba(1, 1, 0.95, 0.5, 0)
        cr.set_source(rg); cr.arc(0, -20, 110, 0, 2 * math.pi); cr.fill()
    # fluffy grey body
    cr.save(); cr.scale(1, 1.08)
    cr.arc(0, 0, 56, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#7d8597")); cr.fill(); cr.restore()
    # fluff tuft
    for k in (-1, 0, 1):
        cr.arc(k * 9, -62, 9, 0, 2 * math.pi); cr.fill()
    # face mask
    cr.save(); cr.translate(0, -6); cr.scale(1, 0.85); cr.arc(0, 0, 38, 0, 2 * math.pi)
    cr.set_source_rgba(1, 1, 1, 1); cr.fill(); cr.restore()
    # flippers
    flap = 0.0
    if mood in ("cheer",): flap = 0.9 + 0.4 * math.sin(t * 22 + i)
    if mood in ("worried",): flap = -0.2
    for sgn in (-1, 1):
        cr.save(); cr.translate(sgn * 50, 4); cr.rotate(sgn * (0.3 + flap)); cr.scale(0.35, 1)
        cr.arc(0, 18, 22, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#5d6476")); cr.fill(); cr.restore()
    # scarf
    rrect(cr, -40, 26, 80, 16, 8); cr.set_source_rgba(*hexc(CHICK_TINT[i])); cr.fill()
    # eyes
    ey = -14
    if mood == "worried":
        for sgn in (-1, 1):
            cr.set_source_rgba(0.1, 0.1, 0.15, 1); cr.arc(sgn * 14, ey, 6.5, 0, 2 * math.pi); cr.fill()
            cr.set_line_width(3); cr.move_to(sgn * 6, ey - 16); cr.line_to(sgn * 22, ey - 11 - 0 * sgn); cr.stroke()
    elif mood == "shock":
        for sgn in (-1, 1):
            cr.set_source_rgba(0.1, 0.1, 0.15, 1); cr.arc(sgn * 14, ey, 10, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sgn * 14 - 3, ey - 3, 3.5, 0, 2 * math.pi); cr.fill()
    elif mood in ("cheer", "aww"):
        cr.set_source_rgba(0.1, 0.1, 0.15, 1); cr.set_line_width(4); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for sgn in (-1, 1):
            cr.arc(sgn * 14, ey + 3, 7, math.pi * 1.1, math.pi * 1.9); cr.stroke()
        cr.set_source_rgba(1, 0.55, 0.65, 0.6)
        for sgn in (-1, 1): cr.arc(sgn * 27, ey + 12, 6, 0, 2 * math.pi); cr.fill()
    else:
        look = 3 * math.sin(t * 1.7 + i)
        for sgn in (-1, 1):
            cr.set_source_rgba(0.1, 0.1, 0.15, 1); cr.arc(sgn * 14 + look, ey - 3, 7, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sgn * 14 + look - 2, ey - 5, 2.4, 0, 2 * math.pi); cr.fill()
    # beak
    cr.set_source_rgba(*hexc("#ff9f1c"))
    if mood in ("shock", "cheer"):
        cr.save(); cr.translate(0, 6); cr.scale(1, 0.8); cr.arc(0, 0, 9, 0, 2 * math.pi); cr.restore(); cr.fill()
    else:
        cr.move_to(-8, 0); cr.line_to(8, 0); cr.line_to(0, 9); cr.close_path(); cr.fill()
    cr.restore()

def pebble(cr, t, px, py, mood):
    """Pebble (big penguin) behind the paper, flippers up holding its bottom tip"""
    x, y = 500, 1390
    cr.save(); cr.translate(x, y)
    cr.save(); cr.scale(1, 1.1); cr.arc(0, 0, 118, math.pi, 2 * math.pi); cr.line_to(118, 140); cr.line_to(-118, 140)
    cr.close_path(); cr.set_source_rgba(*hexc("#2f3446")); cr.fill(); cr.restore()
    cr.save(); cr.translate(0, 10); cr.scale(1, 1.05); cr.arc(0, 0, 84, math.pi, 2 * math.pi); cr.line_to(84, 140)
    cr.line_to(-84, 140); cr.close_path(); cr.set_source_rgba(*hexc("#fbfbff")); cr.fill(); cr.restore()
    # eyes looking up at the paper
    for sgn in (-1, 1):
        cr.set_source_rgba(0.1, 0.1, 0.15, 1); cr.arc(sgn * 30, -56, 11, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, 1); cr.arc(sgn * 30 - 3, -61, 4, 0, 2 * math.pi); cr.fill()
    if mood == "proud":
        cr.set_source_rgba(1, 0.55, 0.65, 0.6)
        for sgn in (-1, 1): cr.arc(sgn * 52, -34, 10, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#ff9f1c")); cr.move_to(-14, -38); cr.line_to(14, -38); cr.line_to(0, -20); cr.close_path(); cr.fill()
    # red knitted hat
    cr.move_to(-100, -78); cr.curve_to(-80, -170, 80, -170, 100, -78); cr.close_path()
    cr.set_source_rgba(*hexc("#e63950")); cr.fill()
    rrect(cr, -108, -92, 216, 30, 15); cr.set_source_rgba(*hexc("#fff4f4")); cr.fill()
    cr.arc(0, -158, 20, 0, 2 * math.pi); cr.fill()
    cr.restore()
    # flippers reaching to the paper tip (until the last unfold, then waving)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgba(*hexc("#2f3446"))
    if mood == "proud":
        for sgn in (-1, 1):
            sx, sy = x + sgn * 100, y - 40
            wv = 0.25 * math.sin(t * 9 + sgn)
            cr.set_line_width(40); cr.move_to(sx, sy)
            cr.line_to(sx + sgn * 70 * math.cos(0.9 + wv), sy - 90 * math.sin(0.9 + wv)); cr.stroke()
        return
    for sgn in (-1, 1):
        sx, sy = x + sgn * 100, y - 40
        cr.set_line_width(40); cr.move_to(sx, sy)
        cr.curve_to(sx + sgn * 40, sy - 80, px + sgn * 70, py + 40, px + sgn * 24, py + 6); cr.stroke()

def scissors(cr, x, y, ang, open_):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    for sgn in (-1, 1):
        cr.save(); cr.rotate(sgn * open_ * 0.35)
        # blade
        cr.move_to(0, -6 * sgn); cr.line_to(92, -2 * sgn); cr.line_to(0, 8 * sgn); cr.close_path()
        cr.set_source_rgba(*hexc("#d9e2ef")); cr.fill_preserve(); cr.set_source_rgba(0.25, 0.3, 0.4, 1)
        cr.set_line_width(3); cr.stroke()
        # handle loop
        cr.new_sub_path(); cr.arc(-46, 22 * sgn, 22, 0, 2 * math.pi)
        cr.set_line_width(13); cr.set_source_rgba(*hexc("#ff5d8f" if sgn > 0 else "#ff7aa5")); cr.stroke()
        cr.restore()
    cr.set_source_rgba(0.3, 0.3, 0.4, 1); cr.arc(0, 0, 7, 0, 2 * math.pi); cr.fill()
    cr.restore()

def bubble(cr, x, y, msg, age, col="#ffffff", size=40, tail_x=None):
    if age < 0: return
    sc = ease_back(clamp(age / 0.22))
    pl.FONT = BODY
    cr.select_font_face(BODY, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    w = cr.text_extents(msg)[2] + 50; h = size + 34
    cr.save(); cr.translate(x, y); cr.scale(sc, sc)
    rrect(cr, -w / 2, -h / 2, w, h, h / 2); cr.set_source_rgba(*hexc(col)); cr.fill_preserve()
    cr.set_source_rgba(0.2, 0.2, 0.4, 1); cr.set_line_width(4); cr.stroke()
    tx = 0 if tail_x is None else tail_x
    cr.move_to(tx - 14, h / 2 - 2); cr.line_to(tx, h / 2 + 26); cr.line_to(tx + 14, h / 2 - 2); cr.close_path()
    cr.set_source_rgba(*hexc(col)); cr.fill()
    cr.move_to(tx - 14, h / 2); cr.line_to(tx, h / 2 + 26); cr.line_to(tx + 14, h / 2)
    cr.set_source_rgba(0.2, 0.2, 0.4, 1); cr.stroke()
    text(cr, msg, 0, 0, size, "#2a2350")
    cr.restore()

ORDER = [0, 1, 2, 3, 4, 5]
# chick reactions: (time, chick index, message)
REACT = [(1.1, 1, "?"), (2.75, 4, "a bean??"), (4.45, 0, "uh oh..."), (6.1, 5, "it's RUINED"),
         (7.8, 2, "...why?")]
REACT_AFTER = [(T_U1 + U_LEN + 0.05, 3, "aww, a heart!"), (T_U2 + U_LEN + 0.05, 2, "wait... a PENGUIN?!")]

def chick_mood(i, t):
    if t >= T_U3 + 0.9: return "cheer"
    if t >= T_U2 + U_LEN: return "shock"
    if t >= T_U1 + U_LEN: return "aww"
    if t >= 2.6: return "worried"
    return "neutral"

def confetti(cr, t0, t):
    if t < t0: return
    rng = np.random.RandomState(12)
    age = t - t0
    for i in range(80):
        x0 = rng.rand() * W; vy = 260 + 300 * rng.rand(); vx = (rng.rand() - 0.5) * 300
        x = x0 + vx * age + 30 * math.sin(age * 3 + i); y = -40 - rng.rand() * 600 + vy * age
        if y > H: continue
        col = ["#ffffff", "#ffd6e7", "#bfe3ff", "#fff2a8", "#d6c8ff"][i % 5]
        if i % 3 == 0: pl.snowflake(cr, x, y, 12 + 6 * rng.rand(), col, 0.95)
        else:
            cr.save(); cr.translate(x, y); cr.rotate(age * 4 + i)
            cr.set_source_rgba(*hexc(col)); cr.rectangle(-7, -4, 14, 8); cr.fill(); cr.restore()

# ------------------------------------------------------------------ frame
def frame(cr, t):
    cr.set_source_surface(BG, 0, 0); cr.paint()
    lantern(cr, t)
    view, flip = view_at(t)
    n = ncuts_at(t)
    spin = 0.0
    if t >= T_U3: spin = (1 - ease_out(clamp((t - T_U3) / 1.2))) * 1.4
    if t >= T_US: spin += 0.04 * math.sin((t - T_US) * 2.0)
    # glow behind the finished snowflake
    if t >= T_U3 + 0.6:
        g = clamp((t - T_U3 - 0.6) / 0.5)
        rg = cairo.RadialGradient(V3[3], V3[4], 50, V3[3], V3[4], 620)
        rg.add_color_stop_rgba(0, 1, 0.97, 0.75, 0.75 * g); rg.add_color_stop_rgba(1, 1, 0.97, 0.75, 0)
        cr.set_source(rg); cr.paint()
        for k in range(12):
            a = k * math.pi / 6 + t * 0.25
            cr.save(); cr.translate(V3[3], V3[4]); cr.rotate(a)
            cr.move_to(0, 0); cr.line_to(700, -40); cr.line_to(700, 40); cr.close_path()
            cr.set_source_rgba(1, 1, 0.9, 0.08 * g); cr.fill(); cr.restore()
    centre, sc, px, py = draw_paper(cr, t, view, flip, n, spin)
    pebble(cr, t, px, py, "proud" if t >= T_U3 + 0.9 else "focus")
    # scissors + flying scraps during cuts
    for k, tc in enumerate(T_CUT):
        u = (t - tc) / CUT_LEN
        if 0 <= u < 1:
            ca, cr_, rx, ry = CUT_LOOP[k]
            # loop around the cut centre (in design coords), clipped to the 0..30 deg wedge
            ph = 2 * math.pi * u
            lx = cr_ + rx * math.cos(ph) * 0.9; ly = ry * math.sin(ph)
            # design polar -> treat (lx along radial dir of angle ca, ly tangential)
            ang = ca * DEG; dx = lx * math.cos(ang) - ly * math.sin(ang); dy = lx * math.sin(ang) + ly * math.cos(ang)
            ra = math.hypot(dx, dy); aa = math.degrees(math.atan2(dy, dx))
            aa = min(30, max(0, aa)); ra = min(R * 1.02, ra)
            sx, sy = design_to_screen(aa, ra, centre, sc, px, py)
            scissors(cr, sx, sy, -0.9 + 0.3 * math.sin(ph), abs(math.sin(t * 22)))
        # scrap flies away after the cut
        a = t - (tc + CUT_LEN * 0.92)
        if 0 <= a < 0.9:
            ca, cr_, rx, ry = CUT_LOOP[k]
            sx, sy = design_to_screen(min(30, max(0, ca if ca != 0 else 6)), cr_, centre, sc, px, py)
            cr.save()
            cr.translate(sx + (180 if k % 2 else -180) * a, sy - 300 * a + 900 * a * a)
            cr.rotate(a * (6 if k % 2 else -6)); cr.scale(sc * 0.9, sc * 0.9)
            cr.translate(-C - cr_ * math.cos(ca * DEG), -C - cr_ * math.sin(ca * DEG))
            cr.save(); cr.translate(C, C); cr.rotate(0); sector_path(cr, 0, 30, R); cr.restore(); cr.clip()
            CUTS[k](cr); cr.set_source_rgba(1, 1, 1, clamp(1.3 - a * 1.4)); cr.fill_preserve()
            cr.set_source_rgba(0.5, 0.6, 0.85, clamp(1.3 - a * 1.4)); cr.set_line_width(4 / sc); cr.stroke()
            cr.restore()
    # penguin counting badges on the finished snowflake
    if t >= T_COUNT:
        for k in range(6):
            tk = T_COUNT + k * COUNT_STEP
            if t < tk: continue
            bx, by = design_to_screen(30 + 60 * k, 0.53 * R, centre, sc, px, py, spin)
            age = t - tk
            s2 = ease_back(clamp(age / 0.2))
            ring = clamp(1 - age / 0.5)
            cr.set_source_rgba(1, 0.85, 0.2, 0.9 * ring); cr.set_line_width(8)
            cr.arc(bx, by, 70 + 60 * (1 - ring), 0, 2 * math.pi); cr.stroke()
            cr.save(); cr.translate(px, py); cr.rotate((-90 - centre) * DEG + spin); cr.scale(sc, sc)
            cr.translate(-C, -C); at_polar(cr, 30 + 60 * k, 0.53 * R)
            cr.scale(0.6 + 0.4 * s2, 0.6 + 0.4 * s2); penguin_path(cr, 0.24 * R)
            cr.set_source_rgba(*hexc(CHICK_TINT[ORDER[k]])); cr.fill(); cr.restore()
            cr.set_source_rgba(1, 1, 1, 0.95); cr.arc(bx, by, 24 * s2, 0, 2 * math.pi); cr.fill()
            pl.FONT = HEAD; text(cr, str(k + 1), bx, by, 28 * s2, "#2a2350")
    # chicks
    for i, (cx, cy) in enumerate(CHICKS):
        jump = 0
        if t >= T_U3 + 0.9:
            jump = abs(math.sin((t - T_U3) * 7 + i * 0.9)) * 40
        glow = 0
        if t >= T_COUNT + i * COUNT_STEP and t < T_END + 2:
            glow = clamp(1 - (t - T_COUNT - i * COUNT_STEP) / 0.6) + (0.6 if t >= T_US else 0)
        chick(cr, cx, cy, i, t, chick_mood(i, t), jump, clamp(glow))
    for (tr, i, msg) in REACT + REACT_AFTER:
        age = t - tr
        if 0 <= age < 1.45:
            cx, cy = CHICKS[i]
            bx = min(max(cx, 170), 830)
            bubble(cr, bx, cy - 150, msg, age, size=38, tail_x=cx - bx)
    # ---------------------------------------------------------- HUD
    if t < T_U3 + 0.8:
        pl.FONT = HEAD
        text(cr, "WHAT WILL IT LOOK LIKE", 500, 150, 60, "#ffffff", outline=9, outline_color="#3b2f8f")
        text(cr, "WHEN SHE UNFOLDS IT?", 500, 226, 60, "#ffe45c", outline=9, outline_color="#3b2f8f")
    if t < T_LOCK:
        k = min(5, int(sum(1 for tc in T_CUT if t >= tc)))
        rrect(cr, 330, 288, 340, 64, 32); cr.set_source_rgba(0.23, 0.18, 0.55, 0.85); cr.fill()
        pl.FONT = BODY; text(cr, f"CUT {k} / 5", 500, 320, 38, "#ffffff")
    elif t < T_U1:
        age = t - T_LOCK
        pl.FONT = HEAD
        sc2 = ease_back(clamp(age / 0.25))
        rrect(cr, 190, 280, 620, 84, 42); cr.set_source_rgba(*hexc("#ff4f7b", 0.95)); cr.fill()
        text(cr, "LOCK IN YOUR GUESS!", 500, 322, 44 * sc2, "#ffffff")
        # 3-2-1 ticks
        cnt = 3 - int(age / ((T_U1 - T_LOCK) / 3))
        text(cr, str(max(1, cnt)), 500, 420, 70, "#ffffff", outline=8, outline_color="#3b2f8f")
    elif t < T_U3:
        k = 1 if t < T_U2 else 2
        rrect(cr, 330, 288, 340, 64, 32); cr.set_source_rgba(0.23, 0.18, 0.55, 0.85); cr.fill()
        pl.FONT = BODY; text(cr, f"UNFOLD {k} / 3", 500, 320, 38, "#ffffff")
    if t >= T_U3 + 0.8:
        pl.FONT = HEAD
        nshow = 0 if t < T_COUNT else min(6, 1 + int((t - T_COUNT) / COUNT_STEP))
        if t < T_US:
            if nshow:
                text(cr, f"{nshow} PENGUIN{'S' if nshow > 1 else ''}...", 500, 190, 82, "#ffffff",
                     outline=10, outline_color="#3b2f8f")
            else:
                text(cr, "UNFOLD 3 / 3", 500, 190, 70, "#ffffff", outline=10, outline_color="#3b2f8f")
        else:
            age = t - T_US
            s3 = ease_back(clamp(age / 0.3))
            text(cr, "IT'S ALL 6 OF US!", 500, 175, 84 * s3, "#ffe45c", outline=11, outline_color="#e0218a")
            if t >= T_END:
                pl.FONT = BODY
                a2 = ease_back(clamp((t - T_END) / 0.25))
                rrect(cr, 210, 250, 580, 80, 40); cr.set_source_rgba(0.23, 0.18, 0.55, 0.88); cr.fill()
                text(cr, "Did you guess it?", 500, 290, 46 * a2, "#ffffff")
    confetti(cr, T_U3 + 0.9, t)
    pl.FONT = BODY
    text(cr, "POIŃT", 70, 1250, 28, "#ffffff", align="left", alpha=0.55)

# ------------------------------------------------------------------ audio
def snip(vol):
    n = int(0.06 * SR); t = np.arange(n) / SR
    w = np.random.RandomState(5).randn(n)
    w = np.diff(np.concatenate([[0], w]))
    return (w * np.exp(-t * 90) + 0.4 * np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 120)) * vol

def peep(f0, f1, dur, vol):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * t / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) * vol

def rustle(dur, vol):
    n = int(dur * SR); t = np.arange(n) / SR
    w = np.random.RandomState(9).randn(n)
    w = np.convolve(w, np.ones(4) / 4, mode="same")
    return w * np.sin(np.pi * t / dur) ** 1.5 * (0.6 + 0.4 * np.sin(t * 60)) * vol

def marimba(f, vol):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)) * np.exp(-t * 7) * vol

def audio():
    tr = pl.Track(DUR)
    bpm = 104; beat = 60 / bpm
    prog = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
    t = 0; i = 0
    end_music = T_LOCK
    while t < DUR - 0.3:
        ch = prog[(i // 8) % 4]
        quiet = T_LOCK <= t < T_U3          # hush during the unfolds
        vol = 0.05 if quiet else 0.11
        if t >= T_U3: vol = 0.13
        tr.add(t, marimba(ch[i % 3] * 2, vol))
        if i % 2 == 0: tr.add(t, marimba(ch[0] / 2, vol * 1.1))
        if i % 4 == 2 and not quiet: tr.add(t, pl.noise(0.05, 0.05, 0.02))
        t += beat / 2; i += 1
    for tc in T_CUT:
        k = 0; tt = tc
        while tt < tc + CUT_LEN * 0.95:
            tr.add(tt, snip(0.35)); tt += 0.17
        tr.add(tc + CUT_LEN * 0.92, pl.pop(0.25))
    for (tr_t, i_, msg) in REACT:
        tr.add(tr_t, peep(900, 1300 if "?" in msg else 700, 0.18, 0.14))
        tr.add(tr_t + 0.2, peep(1100, 800, 0.16, 0.1))
    # lock-in ticks
    for k in range(3):
        tr.add(T_LOCK + k * (T_U1 - T_LOCK) / 3, pl.tick(0.3))
    for tu in (T_U1, T_U2):
        tr.add(tu, rustle(U_LEN, 0.25))
    tr.add(T_U1 + U_LEN + 0.05, peep(1200, 900, 0.4, 0.12))
    for f in (523.25, 659.25, 783.99): tr.add(T_U1 + U_LEN, pl.tone(f, 1.2, 0.05, 0.05, 0.8, "sine"))
    tr.add(T_U2 + U_LEN, peep(700, 1700, 0.3, 0.16)); tr.add(T_U2 + U_LEN + 0.1, pl.whoosh(0.4, 0.12))
    # riser into the final unfold
    n = int(1.2 * SR); tt = np.arange(n) / SR
    rs = np.sin(2 * np.pi * np.cumsum(300 + 1200 * (tt / 1.2) ** 2) / SR) * (tt / 1.2) ** 2 * 0.12
    tr.add(T_U3 - 1.2, rs)
    tr.add(T_U3, rustle(1.0, 0.3)); tr.add(T_U3 + 0.9, pl.chime_up(0.3)); tr.add(T_U3 + 0.9, pl.kick(0.5))
    # cheering chicks
    rng = np.random.RandomState(3)
    for k in range(26):
        st = T_U3 + 1.0 + rng.rand() * 2.2
        f0 = 900 + 600 * rng.rand(); tr.add(st, peep(f0, f0 * 1.4, 0.12 + 0.1 * rng.rand(), 0.07))
    for k in range(6):
        tr.add(T_COUNT + k * COUNT_STEP, pl.bell(783.99 * 2 ** (k * 2 / 12), 0.8, 0.2))
    tr.add(T_US, pl.chime_up(0.25))
    for f in (523.25, 659.25, 783.99, 1046.5): tr.add(T_US, pl.tone(f, 2.0, 0.06, 0.03, 1.2, "tri"))
    for k in range(18):
        st = T_US + rng.rand() * 1.6
        f0 = 1000 + 700 * rng.rand(); tr.add(st, peep(f0, f0 * 1.3, 0.12, 0.06))
    return tr

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
        for tt in [float(x) for x in sys.argv[3].split(",")]:
            cr = cairo.Context(surf); cr.scale(0.5, 0.5); frame(cr, tt)
            surf.write_to_png(f"{sys.argv[2]}_{tt:05.2f}.png")
        print("DUR", DUR)
    else:
        print("DUR", DUR)
        pl.render(frame, DUR, audio(), sys.argv[1])
