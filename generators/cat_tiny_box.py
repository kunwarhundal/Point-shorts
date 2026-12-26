"""Poińt character comedy + crowd: Dumpling the cat vs the TINY box. Third try works.
Try 1: box ends up on her head, bonk. Try 2: half in, the box skis off across the floor, crash.
Try 3: butt wiggle, slow-mo leap, cat = liquid, stuck at 99% (tail), pop, 100% FIT, the pets on the
couch erupt. Last line: the brand new bed is untouched.
Look: sunny lilac living room, oak floor, sunbeam, plum couch-back with the family pets (backs of heads)
in the foreground, Lora + Roboto. usage: python3 cat_tiny_box.py out.mp4
"""
import sys, math
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, rrect, clamp, ease_out, ease_back, Track, tone, noise, kick, whoosh, bell, chime_up, pop, tick

FL = 1160                      # floor line (world)
DUR = 20.1
T_ERUPT = 16.0
T_END = 18.6

def text(cr, s, x, y, size, color="#ffffff", font="Lora", **kw):
    pl.FONT = font
    return pl.text(cr, s, x, y, size, color, **kw)

def keys(t, ks):
    if t <= ks[0][0]: return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            k = (t - t0) / max(1e-6, t1 - t0); k = k * k * (3 - 2 * k)
            return v0 + (v1 - v0) * k
    return ks[-1][1]

def lin(t, t0, t1): return clamp((t - t0) / (t1 - t0))

def arc(t, t0, t1, x0, x1, y0, y1, peak):
    u = lin(t, t0, t1)
    return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - peak * 4 * u * (1 - u)

# ---------------------------------------------------------------- choreography
def box_pos(t):
    """returns (x, y_bottom, rot, mode) mode: floor | head"""
    if t < 2.4: return 620, FL, 0, "floor"
    if t < 4.15: return None, None, 0, "head"
    if t < 4.6:
        x, y = arc(t, 4.15, 4.6, 810, 760, FL - 150, FL, 60); return x, y, (1 - lin(t, 4.15, 4.6)) * math.pi, "floor"
    if t < 7.4: return 760, FL, 0, "floor"
    if t < 8.6:
        u = lin(t, 7.4, 8.6); return 760 - 380 * u ** 1.7, FL, -0.05 * math.sin(t * 30), "floor"
    if t < 9.4:
        x, y = arc(t, 8.6, 9.4, 380, 560, FL, FL, 120); return x, y, lin(t, 8.6, 9.4) * 2 * math.pi, "floor"
    return 560, FL, 0, "floor"

BOX_X3 = 560

def cat_state(t):
    """x, y (bottom), sx, sy, rot, mood, extras dict"""
    ex = {}
    if t < 1.6:
        x = 210 + (440 - 210) * t / 1.6; hop = abs(math.sin(t * 9)) * 22
        return x, FL - hop, 1.0, 1.0 - 0.05 * (1 - hop / 22), 0, "wide", ex
    if t < 2.4:
        x, y = arc(t, 1.6, 2.4, 440, 620, FL, FL - 85, 140)
        return x, y, 0.92, 1.1, 0.15 * math.sin(lin(t, 1.6, 2.4) * math.pi), "wide", ex
    if t < 4.15:
        # box on head, wobbly blind walk to the lamp, bonk at 3.75
        if t < 2.6: x, y = 620, FL - 85 * (1 - lin(t, 2.4, 2.6))
        elif t < 3.75: x, y = 620 + (840 - 620) * lin(t, 2.6, 3.75), FL - abs(math.sin(t * 11)) * 10
        else: x, y = arc(t, 3.75, 4.15, 840, 800, FL, FL, 50)
        ex["boxhead"] = True; ex["rot"] = 0.12 * math.sin(t * 10)
        if t > 3.75: ex["stars"] = True
        return x, y, 1, 1, ex["rot"], "wide", ex
    if t < 5.0:
        x = 800; ex["stars"] = t < 4.6
        return x, FL, 1, 1, 0, "dizzy" if t < 4.6 else "wide", ex
    if t < 7.4:
        # backs into the box at 760, sinks halfway, squirms
        x = keys(t, [(5.0, 800), (5.5, 760)]); sink = keys(t, [(5.5, 0), (6.4, 55)])
        sq = 0.06 * math.sin(t * 14) if t > 6.4 else 0
        ex["inbox"] = (760, sink)
        return x, FL + sink, 1.05 + sq, 0.98 - sq, 0, "strain" if t > 6.4 else "wide", ex
    if t < 8.6:
        bx, _, r, _ = box_pos(t); ex["inbox"] = (bx, 55)
        return bx, FL + 55, 1.05, 0.98, r - 0.12, "yikes", ex
    if t < 9.4:
        x, y = arc(t, 8.6, 9.4, 380, 430, FL, FL, 170)
        return x, y, 0.95, 1.08, lin(t, 8.6, 9.4) * -2 * math.pi, "yikes", ex
    if t < 11.0:
        ex["stars"] = t < 10.2
        return 430, FL, 1, 1, 0.05 * math.sin(t * 8) if t < 10.2 else 0, "dizzy" if t < 10.2 else "focus", ex
    if t < 13.2:
        # crouch + butt wiggle, faster and faster
        c = keys(t, [(11.0, 0), (11.4, 1)])
        w = math.sin((t - 11) ** 1.6 * 9) * c
        ex["wiggle"] = w
        return 430, FL, 1.08, 1 - 0.18 * c, 0, "focus", ex
    if t < 14.0:
        x, y = arc(t, 13.2, 14.0, 430, BOX_X3, FL, FL - 85, 120)
        u = lin(t, 13.2, 14.0)
        return x, y, 1 - 0.35 * u, 1 + 0.35 * u, 0.25 * (1 - u), "wide", ex
    if t < T_ERUPT:
        # liquid pour into the box: shrink width, sink in; tail stays out until 16.0
        u = keys(t, [(14.0, 0), (15.0, 1)])
        ex["pour"] = u; ex["inbox"] = (BOX_X3, 0); ex["tailout"] = True
        return BOX_X3, FL - 85 + 85 * u + 140 * u, 0.65 - 0.1 * u, 1.35, 0, "wide", ex
    ex["peek"] = True
    return BOX_X3, FL, 1, 1, 0, "smug", ex

def fit_meter(t):
    return keys(t, [(0, 0), (1.6, 5), (2.4, 25), (3.75, 25), (4.0, 0), (5.5, 0), (6.4, 60), (7.3, 85), (8.6, 85), (8.9, 0),
                    (13.2, 0), (14.0, 40), (15.0, 99), (16.0, 99), (16.08, 100)])

def try_no(t): return 1 if t < 4.7 else (2 if t < 9.8 else 3)

def zoom(t):
    z = keys(t, [(0, 1.6), (10.5, 1.6), (12.9, 1.85), (14.6, 1.85), (16.4, 1.6)])
    cx = keys(t, [(0, 350), (2.4, 600), (7.4, 620), (8.6, 470), (10.5, 490), (12.9, 495), (16.0, 520), (T_END - 0.4, 520), (T_END + 0.2, 360)])
    cy = FL - 330 / z          # floor sits at screen y 1330
    return z, cx, cy

# ---------------------------------------------------------------- drawing: room
def room(cr, t):
    cr.set_source_rgba(*hexc("#c9b8e8")); cr.rectangle(-400, -200, 1900, FL + 200); cr.fill()
    # wall stripes
    cr.set_source_rgba(1, 1, 1, 0.12)
    for x in range(-400, 1500, 90): cr.rectangle(x, -200, 36, FL + 200); cr.fill()
    # window with sun
    cr.set_source_rgba(*hexc("#fff4d6")); rrect(cr, 600, 500, 300, 360, 16); cr.fill()
    g = cairo.LinearGradient(0, 520, 0, 840); g.add_color_stop_rgba(0, *hexc("#9fd8ff")); g.add_color_stop_rgba(1, *hexc("#e3f5ff"))
    cr.set_source(g); rrect(cr, 618, 518, 264, 324, 10); cr.fill()
    cr.set_source_rgba(*hexc("#ffe066")); cr.arc(800, 600, 46, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#fff4d6")); cr.rectangle(744, 518, 12, 324); cr.fill(); cr.rectangle(618, 674, 264, 12); cr.fill()
    # curtains
    for xx in (570, 880):
        cr.set_source_rgba(*hexc("#ff8fa3")); rrect(cr, xx, 470, 50, 420, 20); cr.fill()
    # wainscot + skirting
    cr.set_source_rgba(*hexc("#f3ecff")); cr.rectangle(-400, FL - 190, 1900, 190); cr.fill()
    cr.set_source_rgba(*hexc("#b4a2d6")); cr.rectangle(-400, FL - 196, 1900, 8); cr.fill()
    cr.set_source_rgba(*hexc("#8e7bb8")); cr.rectangle(-400, FL - 22, 1900, 22); cr.fill()
    # floor
    cr.set_source_rgba(*hexc("#e2b57e")); cr.rectangle(-400, FL, 1900, 900); cr.fill()
    cr.set_source_rgba(*hexc("#c99559"))
    for k, y in enumerate(range(FL + 40, FL + 900, 56)):
        cr.rectangle(-400, y, 1900, 4); cr.fill()
        for x in range(-400 + (k % 2) * 120, 1500, 240): cr.rectangle(x, y - 52, 4, 52); cr.fill()
    # sunbeam on floor
    cr.set_source_rgba(1, 0.97, 0.8, 0.28)
    cr.move_to(600, FL); cr.line_to(900, FL); cr.line_to(800, FL + 400); cr.line_to(420, FL + 400); cr.close_path(); cr.fill()
    # brand new cat bed (left), with NEW tag
    bed(cr, 150, FL, t)
    plant(cr, 330, FL, t)
    lamp(cr, 900, FL, t)

def bed(cr, x, y, t):
    hl = clamp((t - T_END) / 0.25)
    if hl > 0:
        g = cairo.RadialGradient(x, y - 40, 10, x, y - 40, 190)
        g.add_color_stop_rgba(0, 1, 1, 0.8, 0.55 * hl); g.add_color_stop_rgba(1, 1, 1, 0.8, 0)
        cr.set_source(g); cr.arc(x, y - 40, 190, 0, 2 * math.pi); cr.fill()
    cr.save(); cr.translate(x, y)
    cr.set_source_rgba(0, 0, 0, 0.15); cr.save(); cr.scale(1, 0.2); cr.arc(0, 0, 110, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc("#ff7aa8")); cr.save(); cr.translate(0, -38); cr.scale(1, 0.42); cr.arc(0, 0, 100, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc("#ffd1e1")); cr.save(); cr.translate(0, -44); cr.scale(1, 0.3); cr.arc(0, 0, 70, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc("#e9568e")); cr.save(); cr.translate(0, -20); cr.scale(1, 0.3); cr.arc(0, 0, 100, 0, math.pi); cr.restore(); cr.set_line_width(4); cr.stroke()
    # tag
    cr.set_source_rgba(*hexc("#ffffff")); cr.move_to(60, -60); cr.line_to(92, -100); cr.set_line_width(2); cr.stroke()
    cr.save(); cr.translate(98, -112); cr.rotate(0.25)
    cr.set_source_rgba(*hexc("#fff3b0")); rrect(cr, -30, -16, 60, 32, 6); cr.fill()
    text(cr, "NEW", 0, 0, 20, "#c0392b", font="Roboto")
    cr.restore(); cr.restore()

def plant(cr, x, y, t):
    wob = 0
    if 8.6 <= t < 10.0: wob = math.sin((t - 8.6) * 18) * 0.25 * math.exp(-(t - 8.6) * 2.5)
    cr.save(); cr.translate(x, y); cr.rotate(wob)
    cr.set_source_rgba(*hexc("#2f9e6e"))
    for a in (-0.9, -0.45, 0, 0.45, 0.9):
        cr.save(); cr.translate(0, -90); cr.rotate(a); cr.scale(0.35, 1); cr.arc(0, -70, 70, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc("#e07a3f")); cr.move_to(-42, -95); cr.line_to(42, -95); cr.line_to(32, 0); cr.line_to(-32, 0); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc("#c4612a")); cr.rectangle(-46, -100, 92, 16); cr.fill()
    cr.restore()

def lamp(cr, x, y, t):
    wob = 0
    if 3.75 <= t < 5.2: wob = math.sin((t - 3.75) * 16) * 0.2 * math.exp(-(t - 3.75) * 2.5)
    cr.save(); cr.translate(x, y); cr.rotate(wob)
    cr.set_source_rgba(*hexc("#4a3b6b")); cr.save(); cr.scale(1, 0.25); cr.arc(0, 0, 50, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.rectangle(-5, -420, 10, 420); cr.fill()
    cr.set_source_rgba(*hexc("#ffd166")); cr.move_to(-70, -400); cr.line_to(70, -400); cr.line_to(45, -500); cr.line_to(-45, -500); cr.close_path(); cr.fill()
    cr.restore()

# ---------------------------------------------------------------- the box
BW, BH = 130, 85
def box_back(cr, x, y):
    # inner back of an open box (seen slightly from above)
    cr.set_source_rgba(*hexc("#8a5a2b")); cr.move_to(x - BW / 2, y - BH); cr.line_to(x - BW / 2 + 14, y - BH - 22)
    cr.line_to(x + BW / 2 - 14, y - BH - 22); cr.line_to(x + BW / 2, y - BH); cr.close_path(); cr.fill()
    # back flaps
    cr.set_source_rgba(*hexc("#c89058"))
    cr.move_to(x - BW / 2 + 14, y - BH - 22); cr.line_to(x - BW / 2 + 4, y - BH - 64); cr.line_to(x + BW / 2 - 4, y - BH - 64); cr.line_to(x + BW / 2 - 14, y - BH - 22); cr.close_path(); cr.fill()

def box_front(cr, x, y):
    cr.set_source_rgba(0, 0, 0, 0.18); cr.save(); cr.translate(x, y); cr.scale(1, 0.18); cr.arc(0, 0, BW * 0.65, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc("#d9a066")); cr.rectangle(x - BW / 2, y - BH, BW, BH); cr.fill()
    cr.set_source_rgba(*hexc("#b47a42")); cr.set_line_width(3); cr.rectangle(x - BW / 2, y - BH, BW, BH); cr.stroke()
    # front flaps folded out
    for s in (-1, 1):
        cr.set_source_rgba(*hexc("#e8b47a"))
        cr.move_to(x + s * BW / 2, y - BH); cr.line_to(x + s * (BW / 2 + 40), y - BH - 26); cr.line_to(x + s * (BW / 2 + 28), y - BH + 6); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc("#f2e2b8", 0.9)); cr.rectangle(x - 14, y - BH, 28, BH); cr.fill()
    # little "fragile" style arrows (no text)
    cr.set_source_rgba(*hexc("#8a5a2b")); cr.set_line_width(3)
    for dx in (-40, 34):
        cr.move_to(x + dx, y - 22); cr.line_to(x + dx, y - 50); cr.move_to(x + dx - 7, y - 42); cr.line_to(x + dx, y - 50); cr.line_to(x + dx + 7, y - 42); cr.stroke()

def whole_box(cr, x, y, rot):
    cr.save(); cr.translate(x, y - BH / 2); cr.rotate(rot); cr.translate(-x, -(y - BH / 2))
    box_back(cr, x, y); box_front(cr, x, y); cr.restore()

# ---------------------------------------------------------------- the cat
FUR, FUR_D, CREAM = hexc("#8fa3b8"), hexc("#5f7489"), hexc("#f7f3ea")

def cat(cr, x, y, sx, sy, rot, mood, t, ex):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(sx, sy)
    wig = ex.get("wiggle", 0)
    # tail
    sw = math.sin(t * 3.2) * 0.5 + wig * 1.5
    cr.set_source_rgba(*FUR); cr.set_line_width(22); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(55, -25); cr.curve_to(120, -20, 130 + 30 * sw, -110, 95 + 30 * sw, -150); cr.stroke()
    cr.set_source_rgba(*FUR_D); cr.set_line_width(22); cr.move_to(97 + 30 * sw, -146); cr.line_to(95 + 30 * sw, -150); cr.stroke()
    # body (butt shifts with wiggle)
    cr.save(); cr.translate(wig * 14, 0)
    cr.set_source_rgba(*FUR); cr.save(); cr.translate(0, -58); cr.scale(1, 0.82); cr.arc(0, 0, 78, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*FUR_D); cr.set_line_width(9)
    for k in range(3):
        cr.move_to(-62 + k * 6, -96 + k * 22); cr.line_to(-36 + k * 6, -92 + k * 22); cr.stroke()
        cr.move_to(62 - k * 6, -96 + k * 22); cr.line_to(36 - k * 6, -92 + k * 22); cr.stroke()
    cr.restore()
    cr.set_source_rgba(*CREAM); cr.save(); cr.translate(0, -50); cr.scale(0.6, 0.85); cr.arc(0, 0, 40, 0, 2 * math.pi); cr.restore(); cr.fill()
    for px in (-28, 28):   # white socks
        cr.save(); cr.translate(px, -8); cr.scale(1, 0.6); cr.arc(0, 0, 18, 0, 2 * math.pi); cr.restore(); cr.fill()
    # head
    if not ex.get("boxhead"):
        head(cr, 0, -158, mood, t)
    else:
        cr.save(); cr.translate(0, -150); cr.rotate(math.pi)
        box_back(cr, 0, BH / 2 + 8); box_front(cr, 0, BH / 2 + 8); cr.restore()
    cr.restore()

def head(cr, hx, hy, mood, t, ears_only=False):
    cr.set_source_rgba(*FUR)
    for s in (-1, 1):
        cr.move_to(hx + s * 16, hy - 40); cr.line_to(hx + s * 44, hy - 76); cr.line_to(hx + s * 54, hy - 18); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc("#ffb6c8"))
    for s in (-1, 1):
        cr.move_to(hx + s * 26, hy - 40); cr.line_to(hx + s * 42, hy - 62); cr.line_to(hx + s * 46, hy - 30); cr.close_path(); cr.fill()
    cr.set_source_rgba(*FUR); cr.save(); cr.translate(hx, hy); cr.scale(1.12, 1); cr.arc(0, 0, 54, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*FUR_D); cr.set_line_width(7)
    for k in (-1, 0, 1): cr.move_to(hx + k * 14, hy - 52); cr.line_to(hx + k * 12, hy - 34); cr.stroke()
    cr.set_source_rgba(*CREAM); cr.save(); cr.translate(hx, hy + 22); cr.scale(1.3, 0.8); cr.arc(0, 0, 26, 0, 2 * math.pi); cr.restore(); cr.fill()
    blink = ((t + 1.3) % 3.1) < 0.12
    for s in (-1, 1):
        ex, ey = hx + s * 24, hy - 4
        if mood == "smug" or blink:
            cr.set_source_rgba(0.12, 0.12, 0.15, 1); cr.set_line_width(5)
            cr.arc(ex, ey + 4, 11, math.pi * 1.15, math.pi * 1.85); cr.stroke()
        elif mood == "dizzy":
            cr.set_source_rgba(0.12, 0.12, 0.15, 1); cr.set_line_width(4)
            for a in range(3): cr.arc(ex, ey, 4 + a * 4, t * 8 + a, t * 8 + a + 4); cr.stroke()
        else:
            big = {"wide": 17, "yikes": 19, "focus": 15, "strain": 13}.get(mood, 16)
            cr.set_source_rgba(*hexc("#fffbe0")); cr.arc(ex, ey, big, 0, 2 * math.pi); cr.fill()
            pr = {"yikes": 5, "focus": 11, "strain": 6}.get(mood, 10)
            cr.set_source_rgba(0.1, 0.1, 0.12, 1)
            if mood == "focus": cr.save(); cr.translate(ex, ey); cr.scale(0.55, 1); cr.arc(0, 0, pr, 0, 2 * math.pi); cr.restore(); cr.fill()
            else: cr.arc(ex, ey + 1, pr, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(ex - 4, ey - 5, 4, 0, 2 * math.pi); cr.fill()
            if mood == "strain":
                cr.set_source_rgba(0.12, 0.12, 0.15, 1); cr.set_line_width(4)
                cr.move_to(ex - 14, ey - 20 - s * 4); cr.line_to(ex + 14, ey - 20 + s * 4); cr.stroke()
    cr.set_source_rgba(*hexc("#ff8fa3")); cr.move_to(hx - 7, hy + 12); cr.line_to(hx + 7, hy + 12); cr.line_to(hx, hy + 20); cr.close_path(); cr.fill()
    cr.set_source_rgba(0.15, 0.15, 0.18, 0.85); cr.set_line_width(3)
    if mood in ("yikes", "strain"):
        cr.arc(hx, hy + 32, 8, 0, 2 * math.pi); cr.stroke()
    else:
        cr.arc(hx - 7, hy + 22, 7, 0, math.pi); cr.stroke(); cr.arc(hx + 7, hy + 22, 7, 0, math.pi); cr.stroke()
    cr.set_line_width(2.5)
    for s in (-1, 1):
        for k in (-1, 1):
            cr.move_to(hx + s * 30, hy + 16 + k * 4); cr.line_to(hx + s * 70, hy + 10 + k * 10); cr.stroke()

def stars(cr, x, y, t):
    for i in range(3):
        a = t * 5 + i * 2.09
        sx, sy = x + 70 * math.cos(a), y + 18 * math.sin(a)
        cr.set_source_rgba(*hexc("#ffd166")); pl.star(cr, sx, sy, 16); cr.fill()

# ---------------------------------------------------------------- crowd of pets on the couch (foreground, backs)
PETS = [("cat", 95, "#2d2a32"), ("dog", 265, "#b0703c"), ("bunny", 440, "#f4f1ec"), ("hamster", 605, "#f2a65a"),
        ("dog", 770, "#e9d2a6"), ("cat", 925, "#f08a3c")]

def excite(t):
    e = 0.2
    if 10.0 <= t < 12.6: e = 0.5 + 0.3 * lin(t, 10.0, 12.6)
    if 12.6 <= t < T_ERUPT: e = 0.1
    if t >= T_ERUPT: e = 1.5
    return e

def groan(t):
    for tl in (3.85, 8.7):
        if tl <= t < tl + 1.3: return 1 - (t - tl) / 1.3
    return 0

def couch_and_pets(cr, t):
    for i, (kind, x, col) in enumerate(PETS):
        ex = excite(t); ph = i * 1.3
        jump = 0
        if t >= T_ERUPT: jump = abs(math.sin((t - T_ERUPT) * 9 + ph)) * 55
        elif 10.0 <= t < 12.6: jump = abs(math.sin(t * 2 * math.pi * keys(t, [(10, 1.6), (12.6, 2.6)]) + 0)) * 12
        lean = -14 if 12.6 <= t < T_ERUPT else 0
        y = 1490 - jump + lean + 26 * groan(t)
        cr.save(); cr.translate(x, y); cr.scale(1.15, 1.15)
        c = hexc(col)
        # raised paws when cheering
        if t >= T_ERUPT:
            w = math.sin(t * 14 + ph) * 0.3
            cr.set_source_rgba(*c)
            for s in (-1, 1):
                cr.save(); cr.translate(s * 46, 10); cr.rotate(s * (0.5 + w)); rrect(cr, -13, -110, 26, 110, 13); cr.fill(); cr.restore()
        cr.set_source_rgba(*c)
        cr.save(); cr.scale(1, 1.05); cr.arc(0, 20, 64, 0, 2 * math.pi); cr.restore(); cr.fill()
        if kind == "cat":
            for s in (-1, 1): cr.move_to(s * 14, -36); cr.line_to(s * 44, -78); cr.line_to(s * 58, -16); cr.close_path(); cr.fill()
        elif kind == "dog":
            for s in (-1, 1):
                cr.save(); cr.translate(s * 56, 10); cr.rotate(s * 0.25 + (0.3 * math.sin(t * 12 + ph) if t >= T_ERUPT else 0) * s); cr.scale(0.45, 1)
                cr.set_source_rgba(c[0] * 0.75, c[1] * 0.75, c[2] * 0.75, 1); cr.arc(0, 0, 50, 0, 2 * math.pi); cr.fill(); cr.restore()
        elif kind == "bunny":
            for s in (-1, 1):
                cr.save(); cr.translate(s * 22, -70); cr.rotate(s * 0.15 + (0.5 * groan(t)) * s); cr.scale(0.3, 1)
                cr.arc(0, -30, 60, 0, 2 * math.pi); cr.fill(); cr.restore()
        elif kind == "hamster":
            for s in (-1, 1): cr.arc(s * 42, -32, 18, 0, 2 * math.pi); cr.fill()
        # rim light from the sunny room
        cr.set_source_rgba(1, 0.95, 0.8, 0.35); cr.set_line_width(6); cr.arc(0, 20, 64, math.pi * 1.15, math.pi * 1.85); cr.stroke()
        cr.restore()
    # couch back
    cr.set_source_rgba(*hexc("#5b2a6e")); rrect(cr, -40, 1560, W + 80, 600, 60); cr.fill()
    cr.set_source_rgba(*hexc("#7a3b91")); rrect(cr, -40, 1560, W + 80, 26, 13); cr.fill()
    cr.set_source_rgba(*hexc("#4a2059"))
    for x in (270, 540, 810): cr.rectangle(x, 1590, 6, 400); cr.fill()

def bubble(cr, x, y, s, a=1.0, size=40, col="#ffffff", tc="#3b2a55"):
    pl.FONT = "Roboto"; cr.select_font_face("Roboto", 0, 1); cr.set_font_size(size)
    w = cr.text_extents(s)[2] + 40
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, x - w / 2, y - size * 0.85, w, size * 1.7, size * 0.6); cr.fill()
    cr.move_to(x - 12, y + size * 0.8); cr.line_to(x + 12, y + size * 0.8); cr.line_to(x, y + size * 1.3); cr.close_path(); cr.fill()
    text(cr, s, x, y, size, tc, font="Roboto", alpha=a)

CONF = np.random.RandomState(9).rand(170, 5)
CCOL = ["#ff5d8f", "#ffd166", "#3ddc97", "#4cc9f0", "#9b5de5", "#ff8c42"]

def frame(cr, t):
    z, cx, cy = zoom(t)
    shake = 0
    if 3.75 <= t < 4.0 or 8.6 <= t < 8.85: shake = 8 * math.sin(t * 90)
    cr.save(); cr.translate(500 + shake, 1000); cr.scale(z, z); cr.translate(-cx, -cy)
    room(cr, t)
    bx, by, brot, bmode = box_pos(t)
    x, y, sx, sy, rot, mood, ex = cat_state(t)
    inbox = ex.get("inbox")
    if bmode == "floor" and inbox is None:
        whole_box(cr, bx, by, brot)
        cat(cr, x, y, sx, sy, rot, mood, t, ex)
    elif inbox is not None:
        bxx = inbox[0]
        cr.save()
        if brot: cr.translate(bxx, FL - BH / 2); cr.rotate(brot); cr.translate(-bxx, -(FL - BH / 2))
        box_back(cr, bxx, FL)
        if ex.get("pour") is not None:
            # clip the cat to above the box rim; it pours down in
            cr.save(); cr.rectangle(bxx - 300, -500, 600, FL - BH + 500); cr.clip()
            cat(cr, x, y, sx, sy, rot, mood, t, ex); cr.restore()
            if ex.get("tailout"):
                sway = math.sin(t * 7) * 0.35
                u = ex["pour"]
                if u >= 1:
                    cr.set_source_rgba(*FUR); cr.set_line_width(20); cr.set_line_cap(cairo.LINE_CAP_ROUND)
                    cr.move_to(bxx + 20, FL - BH + 10); cr.curve_to(bxx + 30, FL - BH - 60, bxx + 30 + 40 * sway, FL - BH - 100, bxx + 10 + 50 * sway, FL - BH - 140); cr.stroke()
                    cr.set_source_rgba(*FUR_D); cr.move_to(bxx + 10 + 50 * sway, FL - BH - 136); cr.line_to(bxx + 10 + 50 * sway, FL - BH - 140); cr.stroke()
        else:
            cat(cr, x, y, sx, sy, rot, mood, t, ex)
        box_front(cr, bxx, FL)
        cr.restore()
    else:
        cat(cr, x, y, sx, sy, rot, mood, t, ex)
    if ex.get("peek"):
        box_back(cr, BOX_X3, FL)
        k = ease_back(clamp((t - T_ERUPT) / 0.35))
        cr.save(); cr.rectangle(BOX_X3 - 300, -500, 600, FL - BH + 500); cr.clip()
        head(cr, BOX_X3, FL - BH - 20 * k + 40 * (1 - k), "smug" if (t - T_ERUPT) % 2.2 < 1.4 else "wide", t)
        cr.restore()
        box_front(cr, BOX_X3, FL)
    if ex.get("stars"): stars(cr, x, y - 230, t)
    # impact words
    for (t0, s, px, py) in ((3.75, "BONK", 880, 820), (8.6, "CRASH", 380, 880), (16.0, "POP!", 640, 900)):
        if t0 <= t < t0 + 0.7:
            k = ease_back(lin(t, t0, t0 + 0.18)); a = 1 - lin(t, t0 + 0.45, t0 + 0.7)
            cr.save(); cr.translate(px, py); cr.rotate(-0.15); cr.scale(k, k)
            text(cr, s, 0, 0, 72, "#ffd166", font="Roboto", outline=12, outline_color="#3b2a55", alpha=a); cr.restore()
    if 6.6 <= t < 7.4:
        a = lin(t, 6.6, 6.75); bubble(cr, 760, FL - 300, "nngh...", a, 34)
    if 15.0 <= t < 16.0:
        bubble(cr, BOX_X3 + 120, FL - 330, "the tail...", lin(t, 15.0, 15.15), 34)
    cr.restore()
    # foreground pets + couch
    couch_and_pets(cr, t)
    if 10.0 <= t < 12.6:
        a = lin(t, 10.1, 10.3)
        bubble(cr, 265, 1395, "you got this!", a, 32, "#fff3b0")
        if t > 11.0: bubble(cr, 770, 1385, "GO GO GO", lin(t, 11.0, 11.2), 32, "#fff3b0")
    if 12.6 <= t < T_ERUPT and t < 13.4:
        bubble(cr, 605, 1395, "shhh!", 1 - lin(t, 13.1, 13.4), 30)
    # confetti
    if t >= T_ERUPT:
        dt = t - T_ERUPT
        for i in range(len(CONF)):
            a, b, c, d, e = CONF[i]
            px = a * W + 50 * math.sin(dt * 2.5 + e * 6)
            py = -40 + (b * 0.4 + 0.1) * 300 + dt * (240 + 260 * c)
            cr.save(); cr.translate(px, py % 1700); cr.rotate(dt * (d - 0.5) * 10)
            cr.set_source_rgba(*hexc(CCOL[i % 6])); cr.rectangle(-10, -5, 20, 10); cr.fill(); cr.restore()
    hud(cr, t)

def hud(cr, t):
    # hook (frame 0)
    text(cr, "Can Dumpling fit in", 500, 190, 70, "#3b2a55", outline=10, outline_color="#ffffff")
    text(cr, "the TINY box?", 500, 272, 70, "#3b2a55", outline=10, outline_color="#ffffff")
    n = try_no(t)
    if t < T_ERUPT:
        tc = [None, "#4cc9f0", "#ff9f1c", "#ff3d68"][n]
        ts = [None, 0, 4.7, 9.8][n]
        k = ease_back(lin(t, ts, ts + 0.3)) if n > 1 else 1
        cr.save(); cr.translate(500, 372); cr.scale(k, k)
        label = f"TRY {n}" if n < 3 else "TRY 3 · LAST ONE"
        pl.FONT = "Roboto"; cr.select_font_face("Roboto", 0, 1); cr.set_font_size(46)
        w = cr.text_extents(label)[2] + 56
        cr.set_source_rgba(*hexc(tc)); rrect(cr, -w / 2, -36, w, 72, 36); cr.fill()
        text(cr, label, 0, 0, 46, "#ffffff", font="Roboto")
        cr.restore()
    # FIT meter
    f = fit_meter(t)
    y = 462
    cr.set_source_rgba(1, 1, 1, 0.85); rrect(cr, 140, y - 24, 720, 48, 24); cr.fill()
    col = "#3ddc97" if f >= 100 else ("#ffd166" if f > 50 else "#ff8fa3")
    if f > 0.5:
        cr.set_source_rgba(*hexc(col)); rrect(cr, 146, y - 18, max(36, 708 * f / 100), 36, 18); cr.fill()
    text(cr, f"FIT {int(round(f))}%", 500, y, 34, "#3b2a55", font="Roboto")
    # FAIL stamps
    for t0 in (3.85, 8.75):
        if t0 <= t < t0 + 0.85:
            k = 1 + 1.2 * (1 - ease_out(lin(t, t0, t0 + 0.15))); a = 1 - lin(t, t0 + 0.6, t0 + 0.85)
            cr.save(); cr.translate(500, 640); cr.rotate(-0.12); cr.scale(k, k)
            cr.set_source_rgba(*hexc("#e63946", a)); cr.set_line_width(10); rrect(cr, -150, -62, 300, 124, 18); cr.stroke()
            text(cr, "FAIL", 0, 0, 96, "#e63946", font="Roboto", alpha=a); cr.restore()
    if t >= T_ERUPT and t < T_END:
        k = ease_back(lin(t, T_ERUPT + 0.1, T_ERUPT + 0.4))
        cr.save(); cr.translate(500, 640); cr.rotate(-0.06); cr.scale(k, k)
        cr.set_source_rgba(*hexc("#3ddc97")); rrect(cr, -250, -70, 500, 140, 28); cr.fill()
        text(cr, "100% FIT!", 0, 0, 92, "#ffffff", font="Roboto", outline=0); cr.restore()
    if t >= T_END:
        a = lin(t, T_END, T_END + 0.2)
        cr.set_source_rgba(*hexc("#3b2a55", 0.88 * a)); rrect(cr, 90, 560, 820, 150, 30); cr.fill()
        text(cr, "Meanwhile, the brand new bed:", 500, 605, 46, "#ffffff", alpha=a)
        text(cr, "untouched.", 500, 665, 50, "#ffd166", alpha=a)

# ---------------------------------------------------------------- audio
def meow(vol=0.3, up=1.0, dur=0.45):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = (560 + 380 * np.sin(np.pi * tt / dur)) * up
    ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
    return w * np.sin(np.pi * tt / dur) ** 1.5 * vol

def voices(dur, n, f0lo, f0hi, form, glide=0.0, amp_mod=0.0, seed=1, vib=5.0):
    m = int(dur * SR); tt = np.arange(m) / SR; out = np.zeros(m)
    r = np.random.RandomState(seed)
    for v in range(n):
        f0 = r.uniform(f0lo, f0hi) * (1 + glide * tt / dur) * (1 + 0.02 * np.sin(2 * np.pi * (vib + r.rand() * 2) * tt + r.rand() * 6))
        ph = 2 * np.pi * np.cumsum(f0) / SR
        sig = np.zeros(m)
        for k in range(1, 14):
            fk = k * f0.mean()
            w = sum(a * math.exp(-((fk - F) / bw) ** 2) for F, bw, a in form)
            if w > 0.02: sig += w * np.sin(k * ph)
        st = r.uniform(0, 0.25); env = np.clip((tt - st) / 0.1, 0, 1) * np.clip((dur - tt) / 0.4, 0, 1)
        if amp_mod: env *= 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * amp_mod * (1 + 0.2 * r.rand()) * tt + r.rand() * 6))
        out += sig * env / n
    return out

def slide_whistle(dur, f0, f1, vol=0.15):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (tt / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.03) * np.minimum(1, (dur - tt) / 0.05) * vol

def bonk(vol=0.5):
    n = int(0.35 * SR); tt = np.arange(n) / SR
    f = 320 * np.exp(-tt * 6) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 10) * vol

def build_audio():
    tr = Track(DUR)
    ch = [[293.66, 369.99, 440.0], [329.63, 392.0, 493.88], [246.94, 293.66, 369.99], [220.0, 277.18, 329.63]]
    tr.music(bpm=128, chords=ch, start=0, end=10.0, vol=0.065, drums=True, bells=True)
    # footsteps / hops
    for k in range(5): tr.add(k * 0.35, tone(180, 0.06, 0.12, 0.001, 0.02))
    tr.add(1.6, slide_whistle(0.8, 400, 1100, 0.10))
    tr.add(2.4, pop(0.4)); tr.add(2.42, tone(150, 0.2, 0.2, 0.001, 0.08, "square"))
    for k in range(6): tr.add(2.7 + k * 0.18, tone(220, 0.05, 0.10, 0.001, 0.02))
    tr.add(3.75, bonk(0.6)); tr.add(3.75, noise(0.3, 0.2, 0.1, hp=False))
    for k in range(3): tr.add(3.85 + k * 0.12, bell(2349, 0.4, 0.05))
    tr.add(3.9, voices(1.5, 14, 170, 280, [(500, 200, 1.0), (850, 250, 0.5)], glide=-0.35, seed=5) * 0.45)   # "ohhh"
    tr.add(4.6, tone(330, 0.1, 0.12, 0.001, 0.05))
    tr.add(5.6, slide_whistle(0.8, 900, 350, 0.08))
    tr.add(6.6, meow(0.22, 0.8, 0.6)); tr.add(7.0, meow(0.2, 0.75, 0.4))
    n = int(1.2 * SR); x = np.arange(n) / SR
    tr.add(7.4, np.convolve(np.random.RandomState(2).randn(n), np.ones(6) / 6, "same") * (x / 1.2) * 0.12)  # skid
    tr.add(7.4, slide_whistle(1.2, 300, 1300, 0.08)); tr.add(7.6, meow(0.25, 1.4, 0.7))
    tr.add(8.6, kick(0.7)); tr.add(8.6, noise(0.5, 0.35, 0.15, hp=False)); tr.add(8.62, bonk(0.4))
    tr.add(8.8, voices(1.6, 16, 180, 320, [(750, 250, 1.0), (1200, 300, 0.5)], amp_mod=5.5, seed=7) * 0.4)   # laugh
    tr.add(9.4, tone(200, 0.08, 0.15, 0.001, 0.03))
    tr.add(9.8, chime_up(0.18))
    # chant: claps on the beat, accelerating 10.0 -> 12.6
    tc = 10.0
    while tc < 12.6:
        rate = keys(tc, [(10, 1.6), (12.6, 2.8)])
        tr.add(tc, noise(0.07, 0.35, 0.025)); tr.add(tc, kick(0.25))
        tr.add(tc + 0.02, voices(0.28, 8, 160, 300, [(650, 250, 1.0), (1100, 300, 0.4)], seed=int(tc * 10)) * 0.25)
        tc += 1 / rate
    # hush + heartbeat + drumroll through the wiggle and leap
    for k in range(3): tr.add(12.7 + k * 0.5, kick(0.4)); tr.add(12.7 + k * 0.5 + 0.16, kick(0.28))
    tt = 11.2
    while tt < 13.2:
        tr.add(tt, noise(0.04, 0.04 + 0.12 * (tt - 11.2) / 2, 0.02)); tt += 0.05
    tr.add(13.2, whoosh(0.8, 0.25))
    n = int(1.8 * SR); x = np.arange(n) / SR
    tr.add(13.2, np.sin(2 * np.pi * np.cumsum(200 + 700 * (x / 1.8) ** 2) / SR) * (x / 1.8) * 0.06)
    tr.add(14.0, slide_whistle(1.0, 1100, 250, 0.12))   # pouring in
    for k in range(5): tr.add(15.0 + k * 0.2, tick(0.18))     # stuck at 99%
    # POP + ERUPTION
    tr.add(T_ERUPT, pop(0.6)); tr.add(T_ERUPT, kick(0.9)); tr.add(T_ERUPT + 0.02, chime_up(0.32))
    cheer = voices(3.6, 26, 230, 520, [(320, 150, 1.0), (850, 300, 0.7)], glide=0.25, seed=11, vib=7) * 0.9
    cheer += voices(3.6, 18, 260, 600, [(700, 250, 1.0), (1200, 300, 0.6)], glide=-0.1, seed=13, vib=6) * 0.6
    xx = np.arange(len(cheer)) / SR
    tr.add(T_ERUPT + 0.05, cheer * np.minimum(1, xx / 0.12) * np.exp(-np.maximum(0, xx - 2.2) * 1.0) * 0.85)
    rc = np.random.RandomState(4)
    for k in range(200): tr.add(T_ERUPT + rc.rand() ** 1.5 * 3.5, noise(0.03, 0.10 * rc.rand(), 0.01))
    for k, (dt, up) in enumerate(((0.3, 1.2), (0.9, 1.5), (1.6, 1.1))): tr.add(T_ERUPT + dt, meow(0.16, up, 0.35))
    tr.add(T_ERUPT + 0.6, tone(160, 0.18, 0.14, 0.005, 0.08, "square")); tr.add(T_ERUPT + 0.8, tone(160, 0.18, 0.14, 0.005, 0.08, "square"))  # woof woof
    tr.music(bpm=140, chords=[[293.66, 369.99, 440.0], [392.0, 493.88, 587.33], [440.0, 554.37, 659.25], [293.66, 369.99, 440.0]],
             start=T_ERUPT + 0.3, end=DUR, vol=0.07)
    tr.add(T_END, tone(220, 0.6, 0.15, 0.01, 0.3, "tri")); tr.add(T_END + 0.15, tone(196, 0.8, 0.15, 0.01, 0.4, "tri"))  # deadpan "womp"
    return tr

if __name__ == "__main__" and len(sys.argv) > 1:
    pl.render(frame, DUR, build_audio(), sys.argv[1])
