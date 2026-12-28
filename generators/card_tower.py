"""Poińt character comedy (Zoomy #2): eat ALL the popcorn without touching Grandpa's card tower.

Card Playing Day (Dec 28). Zoomy the robot vacuum (drawn by robot_wrapping.robot) clears popcorn,
try 1 bonks the tower (collapse, rewind "rebuilt"), try 2 SNEAK MODE ends in a robot sneeze,
try 3: the tower is TALLER and the last kernel is UNDER it, so Zoomy pulls it out with suction while
the WOBBLE meter climbs to 96%. Pets on the couch erupt. Top card lands on Zoomy as a hat.
Look: retro daytime den — mustard pinstripe wall, bottle-green wainscot, snowy window, black/white
checker floor, navy rug, red & blue card backs, DM Sans.
  python3 card_tower.py out.mp4 | python3 card_tower.py - stills_dir 0,1,3
"""
import sys, math, os
import numpy as np
import cairocffi as cairo
import pointlib as P
import robot_wrapping as RW
from pointlib import hexc, text, clamp, ease_out, ease_back

P.FONT = "DM Sans"
W, H, FPS, SR = P.W, P.H, P.FPS, P.SR
FLOOR = 1150
BASE = 1372
RW.BASE = BASE
DUR = 21.4
TCX = 650                    # tower centre x
CH, CW, LEAN = 128, 60, math.radians(19)
G = 2600.0


def keys(t, ks):
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            k = (t - t0) / max(1e-6, t1 - t0); k = k * k * (3 - 2 * k)
            return v0 + (v1 - v0) * k
    return ks[-1][1]


def keys_lin(t, ks):
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * (t - t0) / max(1e-6, t1 - t0)
    return ks[-1][1]


# ---------------------------------------------------------------- timeline
T_BUMP, T_COL1 = 3.72, 4.05
T_RW1 = (5.15, 5.85)                 # rewind 1
T_TRY2 = 6.1
T_ACHOO, T_COL2 = 9.0, 9.05
T_RW2 = (10.05, 10.75)              # rewind 2 (+ 5th level)
T_TRY3 = 11.0
T_SUCK0, T_SUCK1 = 12.2, 17.3
T_GULP = 17.45
T_CHEER = 18.05
T_HAT = 19.35                        # top card slides off and floats onto Zoomy

def robot_x(t):
    return keys_lin(t, RX)


def robot_dir(t):
    return 1


# ---------------------------------------------------------------- tower
def build_tower(L):
    cards = []
    pitch = 2 * CH * math.sin(LEAN) + 10
    lv = CH * math.cos(LEAN) + 14
    for k in range(L):
        n = L - k
        yb = BASE - 6 - k * lv
        for i in range(n):
            ax = TCX + (i - (n - 1) / 2) * pitch
            half = CH * math.sin(LEAN)
            for s in (-1, 1):
                bx = ax + s * half
                a = -s * LEAN
                cx = bx + math.sin(a) * CH / 2
                cy = yb - math.cos(a) * CH / 2
                cards.append(dict(x=cx, y=cy, a=a, w=CW, h=CH, lvl=k, flat=False, col=(i + k) % 2))
        if k < L - 1:
            span = (n - 1) * pitch + 40
            cards.append(dict(x=TCX, y=yb - lv + 7, a=0.0, w=span, h=12, lvl=k, flat=True, col=k % 2))
    return cards


T4, T5 = build_tower(4), build_tower(5)
FOOT4 = TCX - (4 - 1) / 2 * (2 * CH * math.sin(LEAN) + 10) - CH * math.sin(LEAN)
FOOT5 = TCX - (5 - 1) / 2 * (2 * CH * math.sin(LEAN) + 10) - CH * math.sin(LEAN)
_B1 = FOOT4 - 118                       # robot x when its bumper touches the 4-level tower
RX = [(0, 185), (2.6, 287), (2.75, 287), (3.15, 200), (3.3, 200), (T_BUMP, _B1), (4.0, _B1 - 70),
      (6.1, _B1 - 70), (8.4, _B1 - 4), (9.0, _B1 - 4), (9.15, _B1 - 30),
      (10.9, _B1 - 30), (11.6, FOOT5 - 140), (21.4, FOOT5 - 140)]


def fall_params(cards, seed, bias):
    rs = np.random.RandomState(seed)
    out = []
    for c in cards:
        delay = 0.04 * c["lvl"] + rs.uniform(0, 0.08)
        vx = bias * rs.uniform(120, 520) + rs.uniform(-200, 200)
        vy = -rs.uniform(50, 420)
        w = rs.uniform(-9, 9)
        yf = BASE + rs.uniform(-40, 70)
        af = rs.uniform(-0.5, 0.5) + (math.pi / 2 if not c["flat"] and rs.rand() < 0.5 else 0)
        # landing time: y + vy t + G t^2/2 = yf
        dy = yf - c["y"]
        tl = (-vy + math.sqrt(vy * vy + 2 * G * max(1, dy))) / G
        out.append(dict(delay=delay, vx=vx, vy=vy, w=w, yf=yf, af=af, tl=tl))
    return out


F1 = fall_params(T4, 3, 1.0)
F2 = fall_params(T4, 9, 2.2)


def card_pose(c, f, tau):
    tau = tau - f["delay"]
    if tau <= 0:
        return c["x"], c["y"], c["a"]
    if tau < f["tl"]:
        return (c["x"] + f["vx"] * tau, c["y"] + f["vy"] * tau + G * tau * tau / 2, c["a"] + f["w"] * tau)
    k = clamp((tau - f["tl"]) / 0.12)
    a_l = c["a"] + f["w"] * f["tl"]
    return c["x"] + f["vx"] * f["tl"] + 6 * k, f["yf"], a_l + (f["af"] - a_l) * ease_out(k)


def draw_card(cr, x, y, a, w, h, col, flat=False, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(a)
    base = ["#c8323c", "#2f5fd0"][col]
    dark = ["#8e1f27", "#1f3f94"][col]
    if flat:
        P.rrect(cr, -w / 2, -h / 2, w, h, 4)
        cr.set_source_rgba(*hexc("#fbf6ec", alpha)); cr.fill_preserve()
        cr.set_source_rgba(0, 0, 0, 0.35 * alpha); cr.set_line_width(2); cr.stroke()
        cr.set_source_rgba(*hexc(base, alpha)); cr.rectangle(-w / 2 + 6, -1.5, w - 12, 3); cr.fill()
        cr.restore(); return
    P.rrect(cr, -w / 2, -h / 2, w, h, 7)
    cr.set_source_rgba(*hexc("#fbf6ec", alpha)); cr.fill_preserve()
    cr.set_source_rgba(0, 0, 0, 0.4 * alpha); cr.set_line_width(2.2); cr.stroke()
    P.rrect(cr, -w / 2 + 6, -h / 2 + 6, w - 12, h - 12, 4)
    cr.set_source_rgba(*hexc(base, alpha)); cr.fill_preserve()
    cr.save(); cr.clip()
    cr.set_source_rgba(1, 1, 1, 0.28 * alpha); cr.set_line_width(2.4)
    for k in range(-8, 9):
        cr.move_to(k * 12 - 40, -h / 2); cr.line_to(k * 12 + 40, h / 2)
        cr.move_to(k * 12 + 40, -h / 2); cr.line_to(k * 12 - 40, h / 2)
    cr.stroke()
    cr.set_source_rgba(*hexc(dark, alpha)); cr.save(); cr.scale(1, 1.6); cr.arc(0, 0, 11, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.8 * alpha); P.star(cr, 0, 0, 8); cr.fill()
    cr.restore()
    cr.restore()


def tower_wobble(t):
    """rotation (rad) of the standing tower about its base centre"""
    a = 0.0
    if T_BUMP <= t < T_COL1:
        a += 0.07 * math.sin((t - T_BUMP) * 38) * (0.6 + (t - T_BUMP) * 2)
    if T_TRY2 + 0.4 < t < T_ACHOO:
        a += 0.006 * math.sin(t * 21)
    if T_SUCK0 <= t < T_GULP + 0.6:
        s = suction(t)
        a += (0.004 + 0.035 * s ** 1.6) * math.sin(t * (18 + 14 * s))
    if T_GULP <= t < T_CHEER:
        a += 0.03 * math.sin((t - T_GULP) * 30) * max(0, 1 - (t - T_GULP) / 0.6)
    return a


def suction(t):
    if t < T_SUCK0 or t > T_GULP:
        return 0.0
    k = clamp((t - T_SUCK0) / (T_SUCK1 - T_SUCK0))
    return math.floor(k * 10 + 1e-6) / 10 * 0.9 + 0.1 * k


def wobble_meter(t):
    if t < T_BUMP:
        return 0.04 + 0.02 * math.sin(t * 5)
    if t < T_COL1:
        return min(1, 0.5 + (t - T_BUMP) * 2)
    if t < T_RW1[1]:
        return 1.0
    if t < T_ACHOO:
        return 0.12 + 0.06 * math.sin(t * 7) if t > T_TRY2 else 0.05
    if t < T_RW2[1]:
        return 1.0
    if t < T_SUCK0:
        return 0.05
    if t < T_GULP:
        return min(0.96, 0.08 + 0.88 * suction(t) ** 1.3 + 0.03 * math.sin(t * 23))
    return max(0.03, 0.96 * (1 - (t - T_GULP) / 0.7))


def draw_tower(cr, t):
    hide_top = t >= T_HAT
    if t < T_COL1:
        cards, fall, tau = T4, None, 0
    elif t < T_RW1[0]:
        cards, fall, tau = T4, F1, t - T_COL1
    elif t < T_RW1[1]:
        k = (t - T_RW1[0]) / (T_RW1[1] - T_RW1[0])
        cards, fall, tau = T4, F1, (T_RW1[0] - T_COL1) * (1 - ease_out(k))
    elif t < T_COL2:
        cards, fall, tau = T4, None, 0
    elif t < T_RW2[0]:
        cards, fall, tau = T4, F2, t - T_COL2
    elif t < T_RW2[1]:
        k = (t - T_RW2[0]) / (T_RW2[1] - T_RW2[0])
        cards, fall, tau = T4, F2, (T_RW2[0] - T_COL2) * (1 - ease_out(k))
        if k > 0.7:
            cards, fall = T5, None
    else:
        cards, fall, tau = T5, None, 0
    a = tower_wobble(t)
    cr.save()
    if fall is None:
        cr.translate(TCX, BASE); cr.rotate(a); cr.translate(-TCX, -BASE)
    topk = max(c["lvl"] for c in cards)
    for c, i in zip(cards, range(len(cards))):
        if fall is None:
            if hide_top and cards is T5 and c["lvl"] == topk:
                continue
            flutter = 0
            if T_SUCK0 < t < T_GULP and not c["flat"]:
                flutter = 0.015 * suction(t) * math.sin(t * 40 + i)
            draw_card(cr, c["x"], c["y"], c["a"] + flutter, c["w"], c["h"], c["col"], c["flat"])
        else:
            x, y, aa = card_pose(c, fall[i], tau)
            draw_card(cr, x, y, aa, c["w"], c["h"], c["col"], c["flat"])
    cr.restore()


# ---------------------------------------------------------------- popcorn
rng = np.random.RandomState(31)
POP = []
for k in range(25):
    x = 272 + k * 5.3 + rng.uniform(-5, 5)
    POP.append(dict(x=x, y=BASE + rng.uniform(-22, 34), r=rng.uniform(15, 21), seed=k, win=(0, 2.75)))
for k in range(4):
    POP.append(dict(x=FOOT4 - 34 + k * 10, y=BASE + 30 + rng.uniform(-4, 8), r=rng.uniform(15, 19), seed=50 + k, win=(T_TRY2, 8.6)))
LAST = dict(x=TCX, y=BASE - 4, r=25, seed=99)


def front(t):
    return robot_x(t) + 118


for p in POP:
    p["te"] = None
    for f in range(int(p["win"][0] * FPS), int(p["win"][1] * FPS) + 1):
        tt = f / FPS
        if front(tt) >= p["x"] - 10:
            p["te"] = tt; break
    if p["te"] is None:
        p["te"] = p["win"][1]


def last_x(t):
    if t < T_SUCK0:
        return LAST["x"]
    k = clamp((t - T_SUCK0) / (T_GULP - T_SUCK0))
    # creeps in steps with the suction, then rushes in
    return LAST["x"] + (front(t) - 8 - LAST["x"]) * (0.75 * (math.floor(k * 10) / 10 + 0.1 * (k * 10 % 1) ** 3) + 0.25 * k ** 6)


def left(t):
    n = sum(1 for p in POP if p["te"] > t) + (1 if t < T_GULP else 0)
    return n


def popcorn(cr, x, y, r, seed, alpha=1.0, wig=0.0):
    rr = np.random.RandomState(seed)
    cr.save(); cr.translate(x, y); cr.rotate(wig)
    for i in range(5):
        a = rr.uniform(0, 2 * math.pi); d = r * rr.uniform(0.2, 0.55)
        px, py = d * math.cos(a), d * math.sin(a) * 0.8
        g = cairo.RadialGradient(px - r * 0.15, py - r * 0.2, 1, px, py, r * 0.55)
        g.add_color_stop_rgba(0, *hexc("#fffdf3", alpha)); g.add_color_stop_rgba(1, *hexc("#f3dc9a", alpha))
        cr.set_source(g); cr.arc(px, py, r * rr.uniform(0.38, 0.55), 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#e0a83a", alpha)); cr.arc(r * 0.1, r * 0.25, r * 0.17, 0, 2 * math.pi); cr.fill()
    cr.restore()


# ---------------------------------------------------------------- set
def background(cr, t):
    g = cairo.LinearGradient(0, 0, 0, FLOOR)
    g.add_color_stop_rgba(0, *hexc("#e9b44c")); g.add_color_stop_rgba(1, *hexc("#d99a32"))
    cr.set_source(g); cr.rectangle(0, 0, W, FLOOR); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.12)
    for x in range(0, W, 46):
        cr.rectangle(x, 0, 6, FLOOR); cr.fill()
    # window with snowy daylight
    wx, wy, ww, wh = 640, 560, 300, 330
    cr.set_source_rgba(*hexc("#fff4dc")); P.rrect(cr, wx - 18, wy - 18, ww + 36, wh + 36, 12); cr.fill()
    sg = cairo.LinearGradient(0, wy, 0, wy + wh)
    sg.add_color_stop_rgba(0, *hexc("#a9d6f5")); sg.add_color_stop_rgba(1, *hexc("#e6f4ff"))
    cr.set_source(sg); cr.rectangle(wx, wy, ww, wh); cr.fill()
    cr.save(); cr.rectangle(wx, wy, ww, wh); cr.clip()
    cr.set_source_rgba(*hexc("#7fb08a"));
    for k in range(4):
        x0 = wx + 30 + k * 80; cr.move_to(x0, wy + wh - 40); cr.line_to(x0 + 30, wy + wh - 170); cr.line_to(x0 + 60, wy + wh - 40); cr.fill()
    cr.set_source_rgba(1, 1, 1, 1); cr.rectangle(wx, wy + wh - 50, ww, 50); cr.fill()
    rs = np.random.RandomState(5)
    for k in range(26):
        sx = wx + rs.uniform(0, ww); sy = wy + (rs.uniform(0, wh) + t * rs.uniform(25, 55)) % wh
        cr.arc(sx, sy, rs.uniform(2, 4), 0, 2 * math.pi); cr.fill()
    cr.restore()
    cr.set_source_rgba(*hexc("#fff4dc")); cr.rectangle(wx + ww / 2 - 7, wy, 14, wh); cr.fill(); cr.rectangle(wx, wy + wh / 2 - 7, ww, 14); cr.fill()
    # framed picture (a card!) on the left wall
    cr.set_source_rgba(*hexc("#6b3f1f")); P.rrect(cr, 210, 620, 150, 180, 8); cr.fill()
    cr.set_source_rgba(*hexc("#fbf6ec")); cr.rectangle(224, 634, 122, 152); cr.fill()
    cr.set_source_rgba(*hexc("#c8323c")); P.star(cr, 285, 710, 40, 4, 0.42); cr.fill()
    # wainscot
    cr.set_source_rgba(*hexc("#1f5b45")); cr.rectangle(0, 900, W, FLOOR - 900); cr.fill()
    cr.set_source_rgba(*hexc("#2c7a5d")); cr.rectangle(0, 900, W, 16); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.15); cr.set_line_width(4)
    for x in range(40, W, 160):
        P.rrect(cr, x, 945, 120, 170, 8); cr.stroke()
    # floor: checker in perspective
    cr.save(); cr.rectangle(0, FLOOR, W, H - FLOOR); cr.clip()
    cr.set_source_rgba(*hexc("#f3efe6")); cr.paint()
    rows = [FLOOR, 1205, 1272, 1355, 1460, 1590, 1760, 1960]
    vx = 540
    for r_ in range(len(rows) - 1):
        y0, y1 = rows[r_], rows[r_ + 1]
        for c in range(-16, 17):
            if (c + r_) % 2:
                continue
            def X(y, cc):
                s = (y - 700) / (FLOOR - 700)
                return vx + (cc * 70) * s
            cr.move_to(X(y0, c), y0); cr.line_to(X(y0, c + 1), y0); cr.line_to(X(y1, c + 1), y1); cr.line_to(X(y1, c), y1); cr.close_path()
        cr.set_source_rgba(*hexc("#22252e")); cr.fill()
    cr.restore()
    cr.set_source_rgba(*hexc("#f6ead2")); cr.rectangle(0, FLOOR - 14, W, 18); cr.fill()
    # rug under the tower
    cr.save(); cr.translate(TCX, BASE + 10); cr.scale(1, 0.2)
    cr.set_source_rgba(*hexc("#243b7a", 0.95)); cr.arc(0, 0, 400, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#f2c14e", 0.8)); cr.set_line_width(16); cr.arc(0, 0, 350, 0, 2 * math.pi); cr.stroke()
    cr.restore()


def couch(cr):
    cr.set_source_rgba(*hexc("#7a4fb0")); P.rrect(cr, 125, 830, 330, 230, 40); cr.fill()
    cr.set_source_rgba(*hexc("#8d62c4")); P.rrect(cr, 115, 990, 350, 140, 30); cr.fill()
    cr.set_source_rgba(*hexc("#653d97")); P.rrect(cr, 85, 930, 80, 210, 34); cr.fill()
    P.rrect(cr, 425, 930, 80, 210, 34); cr.fill()
    cr.set_source_rgba(*hexc("#3a2a20")); cr.rectangle(160, 1128, 20, 24); cr.rectangle(420, 1128, 20, 24); cr.fill()


def dog(cr, x, y, t, mood, hop=0.0):
    cr.save(); cr.translate(x, y - hop)
    brown, cream = hexc("#b9763c"), hexc("#f6e3c4")
    cr.set_source_rgba(*brown); cr.save(); cr.translate(0, -55); cr.scale(1, 0.9); cr.arc(0, 0, 55, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*cream); cr.save(); cr.translate(0, -45); cr.scale(0.6, 0.85); cr.arc(0, 0, 32, 0, 2 * math.pi); cr.restore(); cr.fill()
    hy = -135
    cr.set_source_rgba(*brown); cr.arc(0, hy, 48, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#7a4a22"))
    flap = 0.25 * math.sin(t * 9) if mood == "cheer" else 0
    for s in (-1, 1):
        cr.save(); cr.translate(s * 42, hy - 22); cr.rotate(s * (0.25 + flap)); cr.scale(0.5, 1)
        cr.arc(0, 30, 30, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*cream); cr.save(); cr.translate(0, hy + 18); cr.scale(1, 0.7); cr.arc(0, 0, 26, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(0.1, 0.1, 0.1, 1); cr.save(); cr.translate(0, hy + 8); cr.scale(1.3, 1); cr.arc(0, 0, 8, 0, 2 * math.pi); cr.restore(); cr.fill()
    _eyes(cr, 0, hy - 8, 17, mood)
    if mood == "cheer":
        cr.set_source_rgba(*hexc("#e0566a")); cr.save(); cr.translate(0, hy + 30); cr.scale(1, 1.3); cr.arc(0, 0, 9, 0, math.pi); cr.restore(); cr.fill()
    _paws(cr, 0, hy - 8, 17, mood, brown)
    cr.restore()


def bunny(cr, x, y, t, mood, hop=0.0):
    cr.save(); cr.translate(x, y - hop)
    wht, pink = hexc("#f2f0f5"), hexc("#ffb6c8")
    cr.set_source_rgba(*wht); cr.save(); cr.translate(0, -45); cr.scale(1, 0.95); cr.arc(0, 0, 44, 0, 2 * math.pi); cr.restore(); cr.fill()
    hy = -112
    for s in (-1, 1):
        tw = 0.15 * math.sin(t * 8 + s) if mood == "cheer" else 0
        cr.save(); cr.translate(s * 16, hy - 30); cr.rotate(s * (0.12 + tw)); cr.scale(0.35, 1)
        cr.set_source_rgba(*wht); cr.arc(0, -40, 34, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*pink); cr.arc(0, -40, 20, 0, 2 * math.pi); cr.fill(); cr.restore()
    cr.set_source_rgba(*wht); cr.arc(0, hy, 38, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*pink); cr.arc(0, hy + 10, 5, 0, 2 * math.pi); cr.fill()
    _eyes(cr, 0, hy - 4, 14, mood)
    _paws(cr, 0, hy - 4, 14, mood, wht)
    cr.restore()


def _eyes(cr, x, y, sp, mood):
    for s in (-1, 1):
        ex = x + s * sp
        if mood in ("cheer",):
            cr.set_source_rgba(0.1, 0.1, 0.1, 1); cr.set_line_width(4); cr.arc(ex, y + 3, 7, math.pi * 1.1, math.pi * 1.9); cr.stroke()
        elif mood == "shock":
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(ex, y, 10, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(0.1, 0.1, 0.1, 1); cr.arc(ex, y, 4, 0, 2 * math.pi); cr.fill()
        else:
            cr.set_source_rgba(0.1, 0.1, 0.1, 1); cr.arc(ex, y, 6.5, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.9); cr.arc(ex - 2, y - 2, 2, 0, 2 * math.pi); cr.fill()


def _paws(cr, x, y, sp, mood, col):
    if mood != "cover":
        return
    cr.set_source_rgba(*col)
    for s in (-1, 1):
        cr.arc(x + s * sp, y + 2, 15, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.2); cr.set_line_width(2)
    for s in (-1, 1):
        cr.arc(x + s * sp, y + 2, 15, 0, 2 * math.pi); cr.stroke()


def pet_mood(t):
    if T_COL1 <= t < T_COL1 + 1.0 or T_COL2 <= t < T_COL2 + 1.0:
        return "shock"
    if 15.0 <= t < T_GULP + 0.5:
        return "cover"
    if t >= T_CHEER:
        return "cheer"
    return "watch"


def cat_mood(t):
    m = pet_mood(t)
    return {"shock": "startled", "cover": "wide", "cheer": "calm", "watch": "calm"}[m]


# ---------------------------------------------------------------- HUD bits
def pill(cr, x, y, s, size, fill, ink, k=1.0, rot=0.0):
    if k <= 0:
        return
    sc = ease_back(clamp(k))
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(sc, sc)
    cr.select_font_face(P.FONT, 0, 1); cr.set_font_size(size)
    w = cr.text_extents(s)[2]
    P.rrect(cr, -w / 2 - 30, -size * 0.75, w + 60, size * 1.5, size * 0.4)
    cr.set_source_rgba(*hexc(fill)); cr.fill_preserve(); cr.set_source_rgba(*hexc(ink)); cr.set_line_width(6); cr.stroke()
    text(cr, s, 0, 0, size, ink)
    cr.restore()


def speech(cr, x, y, s, size=46, k=1.0):
    if k <= 0:
        return
    cr.save(); cr.translate(x, y); sc = ease_back(clamp(k)); cr.scale(sc, sc)
    cr.select_font_face(P.FONT, 0, 1); cr.set_font_size(size)
    w = cr.text_extents(s)[2]
    P.rrect(cr, -w / 2 - 24, -size * 0.8, w + 48, size * 1.6, 26)
    cr.set_source_rgba(1, 1, 1, 0.97); cr.fill()
    cr.move_to(-20, size * 0.75); cr.line_to(-40, size * 1.5); cr.line_to(8, size * 0.75); cr.fill()
    text(cr, s, 0, 0, size, "#1b1f33")
    cr.restore()


CONF = []
_r = np.random.RandomState(77)
for k in range(140):
    CONF.append((_r.uniform(0, W), _r.uniform(-500, 0), _r.uniform(-120, 120), _r.uniform(250, 520), _r.uniform(0, 6),
                 ["#c8323c", "#2f5fd0", "#f2c14e", "#3fbf6a", "#ffffff", "#ff7eb6"][k % 6]))


CAM = [380, 1150, 1.25]


def cam(x, y):
    fx, fy, z = CAM
    return fx + (x - fx) * z, fy + (y - fy) * z


def frame(cr, t):
    sh = 0.0
    for tb, amp in ((T_BUMP, 12), (T_ACHOO, 14), (T_CHEER, 8)):
        if tb <= t < tb + 0.3:
            sh = amp * (1 - (t - tb) / 0.3)
    # camera: slow push-in during try 3
    z = keys(t, [(0, 1.25), (T_TRY3, 1.25), (T_SUCK1, 1.5), (T_GULP + 0.3, 1.5), (T_CHEER + 0.6, 1.25)])
    cr.save()
    cr.translate(sh * math.sin(t * 80), sh * math.cos(t * 67))
    fx, fy = keys(t, [(T_TRY3, 380), (T_SUCK1, 420), (T_GULP + 0.3, 420), (T_CHEER + 0.6, 380)]), 1150
    cr.translate(fx, fy); cr.scale(z, z); cr.translate(-fx, -fy)
    CAM[:] = [fx, fy, z]
    background(cr, t)
    couch(cr)
    hop = lambda ph: (abs(math.sin((t - T_CHEER) * 9 + ph)) * 40 if t >= T_CHEER else 0)
    pm = pet_mood(t)
    RW.cat(cr, 205, 1005 - hop(0), t, cat_mood(t), 1, 0.82)
    dog(cr, 318, 1010, t, pm, hop(1.1))
    bunny(cr, 420, 1012, t, pm, hop(2.2))
    if pm == "cover":
        RW_paw = None
    # popcorn on the floor (behind the robot line)
    for p in POP:
        if t < p["te"]:
            popcorn(cr, p["x"], p["y"], p["r"], p["seed"])
        elif t < p["te"] + 0.12:
            k = (t - p["te"]) / 0.12
            popcorn(cr, p["x"] + 30 * k, p["y"] - 10 * k, p["r"] * (1 - k), p["seed"], 1 - k)
    draw_tower(cr, t)
    if t < T_GULP:
        lx = last_x(t)
        wig = 0.4 * math.sin(t * 50) * suction(t)
        if t >= T_RW2[1]:
            gl = cairo.RadialGradient(lx, LAST["y"], 2, lx, LAST["y"], 60)
            gl.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.7); gl.add_color_stop_rgba(1, 1, 0.95, 0.5, 0)
            cr.set_source(gl); cr.arc(lx, LAST["y"], 60, 0, 2 * math.pi); cr.fill()
        popcorn(cr, lx, LAST["y"], LAST["r"], LAST["seed"], wig=wig)
        if T_RW2[1] <= t < T_SUCK0 + 0.5:
            k = clamp((t - T_RW2[1]) / 0.3)
            bob = 8 * math.sin(t * 8)
            cr.set_source_rgba(*hexc("#ff3b5c", k))
            ay = LAST["y"] - 60 + bob
            cr.move_to(lx, ay + 22); cr.line_to(lx - 18, ay); cr.line_to(lx - 7, ay); cr.line_to(lx - 7, ay - 26)
            cr.line_to(lx + 7, ay - 26); cr.line_to(lx + 7, ay); cr.line_to(lx + 18, ay); cr.close_path(); cr.fill()
    # suction stream
    s = suction(t)
    if s > 0:
        fxm = front(t)
        cr.set_source_rgba(0.45, 0.95, 1, 0.35 + 0.5 * s); cr.set_line_width(5)
        for k in range(7):
            ph = ((t * (2 + 4 * s) + k / 7) % 1)
            xx = fxm + (last_x(t) - fxm) * (1 - ph) + 10
            yy = BASE - 20 + 14 * math.sin(k * 2.1)
            cr.move_to(xx, yy); cr.line_to(xx + 26, yy); cr.stroke()
    # robot
    x = robot_x(t)
    eyes = "happy"
    if T_BUMP <= t < T_RW1[1]:
        eyes = "dizzy" if t < T_COL1 + 0.5 else "x"
    elif T_TRY2 <= t < 8.6:
        eyes = "full"
    elif 8.6 <= t < T_ACHOO:
        eyes = "angry"
    elif T_ACHOO <= t < T_RW2[1]:
        eyes = "x"
    elif T_TRY3 + 0.6 <= t < T_GULP:
        eyes = "angry"
    elif t >= T_GULP:
        eyes = "joy"
    glow = s
    squash = 1.0
    if T_BUMP <= t < T_BUMP + 0.2:
        squash = 1 - 0.12 * math.sin((t - T_BUMP) / 0.2 * math.pi)
    if T_GULP <= t < T_GULP + 0.25:
        squash = 1 + 0.15 * math.sin((t - T_GULP) / 0.25 * math.pi)
    if 8.6 <= t < T_ACHOO:
        squash = 1 + 0.05 * (t - 8.6) / 0.4
    RW.robot(cr, x, t + 0.5, 1, 1.0, eyes, glow, False, False, squash)
    # card hat
    if t >= T_HAT:
        top = [c for c in T5 if c["lvl"] == 4]
        k = clamp((t - T_HAT) / 1.1)
        tx, ty = x + 10, BASE - 78
        for i, c in enumerate(top):
            cx = c["x"] + (tx + (i - 0.5) * 40 - c["x"]) * ease_out(k) + 40 * math.sin(k * 7) * (1 - k)
            cy = c["y"] + (ty - c["y"]) * (k ** 1.6)
            aa = c["a"] * (1 - k) + (-(i - 0.5) * 1.1) * k
            draw_card(cr, cx, cy, aa, c["w"], c["h"], c["col"])
    # achoo wind
    if T_ACHOO <= t < T_ACHOO + 0.6:
        k = (t - T_ACHOO) / 0.6
        cr.set_source_rgba(1, 1, 1, 0.8 * (1 - k)); cr.set_line_width(6); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(6):
            yy = BASE - 140 + j * 28
            x0 = x + 120 + k * 500
            cr.move_to(x0, yy); cr.line_to(x0 + 160, yy - 10 * math.sin(j)); cr.stroke()
    # confetti
    if t >= T_CHEER:
        tt = t - T_CHEER
        for cx, cy, vx, vy, rot, col in CONF:
            yy = cy + vy * tt * 1.6 + 300 * tt * tt
            if yy > H:
                continue
            cr.save(); cr.translate(cx + vx * tt + 20 * math.sin(tt * 4 + rot), yy); cr.rotate(rot + tt * 6)
            cr.set_source_rgba(*hexc(col)); cr.rectangle(-9, -5, 18, 10); cr.fill(); cr.restore()
    cr.restore()

    # ---------------- HUD (not zoomed)
    text(cr, "Eat ALL the popcorn...", 500, 150, 64, "#ffffff", outline=14, outline_color="#1b1f33", maxw=880)
    text(cr, "...without touching the tower?", 500, 232, 56, "#ffffff", outline=13, outline_color="#1b1f33", maxw=880)
    n = left(t)
    P.rrect(cr, 60, 300, 400, 96, 48); cr.set_source_rgba(*hexc("#1b1f33", 0.9)); cr.fill()
    popcorn(cr, 118, 348, 26, 7)
    text(cr, f"LEFT: {n}", 290, 349, 52, "#ffffff" if n else "#7dff7a")
    # wobble meter
    wv = wobble_meter(t)
    P.rrect(cr, 500, 300, 420, 96, 48); cr.set_source_rgba(*hexc("#1b1f33", 0.9)); cr.fill()
    text(cr, "WOBBLE", 590, 349, 34, "#ffffff")
    P.rrect(cr, 668, 330, 226, 36, 18); cr.set_source_rgba(1, 1, 1, 0.18); cr.fill()
    col = "#3fbf6a" if wv < 0.45 else ("#f2c14e" if wv < 0.75 else "#ff3b3b")
    jit = 3 * math.sin(t * 60) if wv > 0.75 else 0
    P.rrect(cr, 668 + jit, 330, max(36, 226 * wv), 36, 18); cr.set_source_rgba(*hexc(col)); cr.fill()
    # try labels
    for t0, s_, fill in ((2.8, "TRY 1", "#ffffff"), (T_TRY2, "TRY 2: SNEAK MODE", "#ffffff"), (T_TRY3, "TRY 3", "#f2c14e")):
        if t0 <= t < t0 + 1.4:
            pill(cr, 500, 470, s_, 56, fill, "#1b1f33", (t - t0) / 0.25)
    # fail marks
    for t0 in (T_COL1 + 0.15, T_COL2 + 0.3):
        if t0 <= t < t0 + 1.0:
            pill(cr, 500, 470, "FAIL", 70, "#ff3b3b", "#ffffff", (t - t0) / 0.2, -0.06)
    # rewind stamps
    for (r0, r1), s_ in ((T_RW1, "Grandpa rebuilt it"), (T_RW2, "Rebuilt... TALLER?!")):
        if r0 <= t < r1 + 0.35:
            cr.set_source_rgba(1, 1, 1, 0.12)
            for k in range(8):
                yy = (k * 260 + t * 2200) % H
                cr.rectangle(0, yy, W, 10); cr.fill()
            text(cr, "<<", 120, 560, 70, "#ffffff", outline=10, outline_color="#1b1f33")
            pill(cr, 520, 560, s_, 50, "#ffffff", "#1b1f33", (t - r0) / 0.2)
    # captions / speech
    if 1.1 <= t < 2.6:
        speech(cr, *cam(robot_x(t) + 40, BASE - 150), "nom nom nom", 42, (t - 1.1) / 0.2)
    if 8.55 <= t < T_ACHOO:
        speech(cr, *cam(robot_x(t) + 30, BASE - 160), "ah... ah...", 46, (t - 8.55) / 0.15)
    if T_ACHOO <= t < T_ACHOO + 0.9:
        pill(cr, *cam(robot_x(t) + 150, BASE - 200), "ACHOO!", 72, "#ffffff", "#1b1f33", (t - T_ACHOO) / 0.12, -0.08)
    if T_RW2[1] + 0.05 <= t < T_SUCK0 + 0.4:
        pill(cr, 560, 650, "LAST ONE is UNDER it", 48, "#ff3b5c", "#ffffff", (t - T_RW2[1]) / 0.25)
    if T_SUCK0 <= t < T_GULP:
        pill(cr, 300, 570, f"SUCTION {int(round(s * 100))}%", 46, "#1b1f33", "#6ff3ff", 1.0)
    if T_GULP <= t < T_CHEER:
        speech(cr, *cam(robot_x(t) + 40, BASE - 150), "*gulp*", 46, (t - T_GULP) / 0.12)
    if t >= T_CHEER:
        pill(cr, 500, 560, "SPOTLESS!", 92, "#7dff7a", "#1b1f33", (t - T_CHEER) / 0.25, -0.04)
    if t >= T_HAT + 0.9:
        text(cr, "(new hat)", *cam(robot_x(t) + 10, BASE - 200), 44, "#ffffff", outline=10, outline_color="#1b1f33")


# ---------------------------------------------------------------- audio
def pluck(f, dur=0.3, vol=0.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 14) * vol


def build_audio():
    tr = P.Track(DUR)
    # sneaky pizzicato bass line through the whole thing (stops at the gulp, returns for the cheer)
    bpm = 132; beat = 60 / bpm
    line = [110, 0, 130.8, 0, 146.8, 0, 130.8, 123.5, 110, 0, 164.8, 0, 146.8, 130.8, 123.5, 0]
    k = 0; tt = 0.0
    while tt < T_GULP:
        f = line[k % 16]
        if f and not (T_BUMP < tt < T_RW1[1]) and not (T_ACHOO < tt < T_RW2[1]):
            tr.add(tt, pluck(f * 2, 0.25, 0.16))
            if k % 4 == 0:
                tr.add(tt, P.kick(0.18))
        tt += beat / 2; k += 1
    # munches
    for p in POP:
        if p["te"] < 9:
            tr.add(p["te"], P.pop(0.18) * 1.0)
            tr.add(p["te"] + 0.02, P.noise(0.05, 0.08, 0.015))
    # bump + collapse
    tr.add(T_BUMP, P.kick(0.6)); tr.add(T_BUMP, P.tone(220, 0.25, 0.2, 0.002, 0.08, "square"))
    for col, F in ((T_COL1, F1), (T_COL2, F2)):
        for i, f in enumerate(F):
            tr.add(col + f["delay"] + f["tl"], P.noise(0.04, 0.12, 0.012))
        tr.add(col, P.whoosh(0.5, 0.25))
        tr.add(col + 0.2, P.buzz(0.18))
    # rewinds: rising warble
    for r0, r1 in (T_RW1, T_RW2):
        n = int((r1 - r0) * SR); tt_ = np.arange(n) / SR
        f = 300 + 1500 * tt_ / (r1 - r0)
        w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(tt_ * 60) * 0.12
        tr.add(r0, w)
        tr.add(r1, P.ding(0.2))
    # sneak tiptoe
    for j in range(8):
        tr.add(T_TRY2 + 0.3 + j * 0.28, pluck(880 if j % 2 else 660, 0.12, 0.12))
    # ah... ah... CHOO
    for j, tt_ in enumerate((8.6, 8.82)):
        n = int(0.18 * SR); x = np.arange(n) / SR
        tr.add(tt_, np.sin(2 * np.pi * (500 + 200 * j + 300 * x) * x) * np.sin(np.pi * x / 0.18) * 0.12)
    tr.add(T_ACHOO, P.noise(0.45, 0.6, 0.12, hp=False)); tr.add(T_ACHOO, P.kick(0.5))
    # suction: rising hum
    n = int((T_GULP - T_SUCK0) * SR); x = np.arange(n) / SR
    sv = np.array([suction(T_SUCK0 + v) for v in x[::441]]); sv = np.repeat(sv, 441)[:n]
    f = 90 + 260 * sv
    hum = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.05 + 0.12 * sv)
    nz = np.convolve(np.random.RandomState(2).randn(n), np.ones(5) / 5, "same") * 0.06 * sv
    tr.add(T_SUCK0, hum + nz)
    for j in range(10):
        tr.add(T_SUCK0 + j * (T_SUCK1 - T_SUCK0) / 10, P.tick(0.18))
    # heartbeat under the suction
    hb = T_SUCK0 + 0.5
    while hb < T_GULP:
        tr.add(hb, P.kick(0.3)); tr.add(hb + 0.18, P.kick(0.2))
        hb += max(0.42, 0.85 - (hb - T_SUCK0) * 0.08)
    # gulp, silence, cheer
    n = int(0.25 * SR); x = np.arange(n) / SR
    tr.add(T_GULP, np.sin(2 * np.pi * np.cumsum(500 - 1200 * x) / SR) * np.exp(-x * 10) * 0.3)
    tr.add(T_CHEER, P.chime_up(0.3)); tr.add(T_CHEER, P.kick(0.7))
    cheer_n = int(2.6 * SR); x = np.arange(cheer_n) / SR
    crowd = np.convolve(np.random.RandomState(4).randn(cheer_n), np.ones(9) / 9, "same")
    crowd *= np.minimum(1, x / 0.08) * np.exp(-x * 0.9) * 0.22 * (1 + 0.3 * np.sin(x * 23))
    tr.add(T_CHEER, crowd)
    tr.music(bpm=132, chords=[[261.63, 329.63, 392.0], [349.23, 440.0, 523.25], [392.0, 493.88, 587.33], [261.63, 329.63, 392.0]],
             start=T_CHEER, end=DUR, vol=0.1, drums=True)
    # hat: slide whistle down + bonk
    n = int(1.0 * SR); x = np.arange(n) / SR
    tr.add(T_HAT, np.sin(2 * np.pi * np.cumsum(1400 - 900 * x) / SR) * 0.08 * np.minimum(1, x / 0.05))
    tr.add(T_HAT + 1.05, P.tone(520, 0.2, 0.2, 0.002, 0.06, "tri"))
    return tr


if __name__ == "__main__":
    if sys.argv[1] == "-":
        out = sys.argv[2]; os.makedirs(out, exist_ok=True)
        for tv in [float(v) for v in sys.argv[3].split(",")]:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
            frame(cr, tv); s.write_to_png(f"{out}/t{tv:05.2f}.png")
    else:
        P.render(frame, DUR, build_audio(), sys.argv[1])
