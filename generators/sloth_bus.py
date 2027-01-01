"""Poińt character comedy: Mo the sloth's 2027 resolution is to never miss the bus. Three days, three tries.
Day 1: too slow, the doors close 200 px away. Day 2: a skateboard down the porch ramp, far too fast, he
rolls right past the door and off screen. Day 3: he sleeps hanging from the bus-stop sign right above the
door... still asleep as the clock runs out, the driver honks, he drops straight in with 0.2 s to spare.
Passengers (bunny, owl, hedgehog) react in the bus windows.
Look: pastel winter morning street — peach/sky gradient, mint and lilac row houses with snow on the
roofs, teal bus with a cream stripe, red alarm clocks, night scene with a moon for Day 3; Fira Sans
ExtraBold headlines, Bitter numbers.
  python3 sloth_bus.py out.mp4 | python3 sloth_bus.py stills prefix 0,1,3
"""
import sys, math
import numpy as np
import cairocffi as cairo
import pointlib as P
from pointlib import hexc, text, clamp, ease_out, ease_back, rrect

HEAD, NUM = "Fira Sans ExtraBold", "Bitter"
W, H, FPS, SR = P.W, P.H, P.FPS, P.SR
WALK_Y = 1250          # sloth feet on the sidewalk
ROAD_Y = 1150          # bus wheels rest here (road behind the sidewalk)
DOOR_X = 520           # centre of the bus door when the bus is stopped
BUS_X0 = 440           # bus front when stopped
SIGN_X = 520
DUR = 21.8

D1, D2, D3 = 0.0, 6.3, 13.3
CLOSE = [3.7, 11.6, 19.6]          # doors close (countdown hits 0)
OPEN_T = [-2.0, 6.3, 15.4]         # countdown starts
BOARD3 = 19.4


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


def day(t):
    return 0 if t < D2 else (1 if t < D3 else 2)


# ------------------------------------------------------------------ bus position (front x)
def bus_x(t):
    d = day(t)
    if d == 0:
        if t < 3.95: return BUS_X0
        u = t - 3.95; return BUS_X0 - 0.5 * 1400 * u * u
    if d == 1:
        if t < 11.85: return BUS_X0
        u = t - 11.85; return BUS_X0 - 0.5 * 1400 * u * u
    # day 3: arrives from the right 14.5 -> 15.3, stays
    if t < 14.5: return 2400
    if t < 15.3:
        u = (t - 14.5) / 0.8; return BUS_X0 + (1 - ease_out(u)) * 1400
    return BUS_X0


def door_open(t):
    d = day(t)
    if d == 2 and t < 15.3: return 0.0
    o = OPEN_T[d]
    c = CLOSE[d]
    return clamp((t - (o if d else -9)) / 0.35) * (1 - clamp((t - c) / 0.3))


def countdown(t):
    d = day(t)
    return max(0.0, CLOSE[d] - t) if (d < 2 or t >= 15.4) else None


# ------------------------------------------------------------------ sloth state
def sloth(t):
    """-> x, y(feet), pose, phase, extra"""
    if t < D2:
        x = keys_lin(t, [(0, 250), (3.7, 330)])
        if t < 3.7:
            return x, WALK_Y, "walk", t * 2.2, 0
        return 330, WALK_Y, "stare", 0, 0
    if t < D3:
        if t < 9.6:        # pushing the skateboard, barely moving
            x = keys_lin(t, [(D2, 140), (9.6, 250)])
            return x, WALK_Y - 0 + keys(t, [(D2, -70), (9.6, -70)]), "push", (t - D2) * 1.6, 0
        # down the porch ramp: accelerates, whooshes past the door at ~10.9, off screen by 11.5
        u = t - 9.6
        x = 250 + 0.5 * 900 * u * u
        y = WALK_Y - 70 + min(70, u * 140)
        if x < 1300:
            return x, y, "skate", u, 0
        return 1300, WALK_Y, "gone", 0, 0
    # day 3
    if t < BOARD3 - 0.4:
        return SIGN_X, 1069, "hang", t, 1 if t > 19.0 else 0
    if t < BOARD3:
        u = (t - (BOARD3 - 0.4)) / 0.4
        return SIGN_X, 1069 + (WALK_Y - 60 - 1069) * u * u, "fall", u, 0
    return DOOR_X, WALK_Y - 60, "board", t - BOARD3, 0


# ------------------------------------------------------------------ background
def sky_mix(t):
    """0 = day, 1 = night (Day 3 opening)"""
    if t < D3: return 0.0
    return 1 - clamp((t - 14.0) / 0.7)


def lerpc(a, b, u):
    A, B = hexc(a), hexc(b)
    return tuple(A[i] + (B[i] - A[i]) * u for i in range(3))


HOUSES = [(-40, 760, 300, "#b9e4d3"), (270, 700, 260, "#d9c6ef"), (540, 740, 280, "#ffd6b0"),
          (830, 690, 300, "#c5dcf7")]


def background(cr, t):
    n = sky_mix(t)
    g = cairo.LinearGradient(0, 0, 0, 1150)
    g.add_color_stop_rgb(0, *lerpc("#8fd3ff", "#141a3d", n))
    g.add_color_stop_rgb(1, *lerpc("#ffe0c2", "#2f2a5c", n))
    cr.set_source(g); cr.rectangle(0, 0, W, 1160); cr.fill()
    if n > 0:
        rng = np.random.RandomState(4)
        for i in range(50):
            cr.set_source_rgba(1, 1, 1, n * (0.4 + 0.6 * rng.rand()))
            cr.arc(rng.rand() * W, rng.rand() * 700, 1.5 + 2 * rng.rand(), 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 0.97, 0.85, n); cr.arc(800, 620, 60, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(*lerpc("#141a3d", "#1f2250", 0.5)); cr.arc(825, 605, 52, 0, 2 * math.pi)
        cr.set_source_rgba(0.12, 0.13, 0.3, n); cr.fill()
    else:
        cr.set_source_rgba(1, 0.93, 0.6, 0.9); cr.arc(820, 640, 55, 0, 2 * math.pi); cr.fill()
    # houses
    for (x, y, w, c) in HOUSES:
        col = lerpc(c, "#2c2f5a", n * 0.7)
        cr.set_source_rgb(*col); cr.rectangle(x, y, w, 1160 - y); cr.fill()
        cr.set_source_rgb(*lerpc("#ffffff", "#c9cbe8", n)); rrect(cr, x - 12, y - 22, w + 24, 34, 14); cr.fill()
        for wx in range(int(x) + 40, int(x + w) - 40, 90):
            for wy in (y + 70, y + 200):
                lit = n > 0.3 and (wx + wy) % 3 == 0
                cr.set_source_rgb(*(lerpc("#fff1b8", "#ffd36b", 0.5) if lit else lerpc("#ffffff", "#3b3f73", n)))
                rrect(cr, wx, wy, 50, 70, 8); cr.fill()
    # road strip (behind the sidewalk)
    cr.set_source_rgb(*lerpc("#8a8fa3", "#3d4060", n)); cr.rectangle(0, 1040, W, 130); cr.fill()
    cr.set_source_rgb(*lerpc("#f4f1e8", "#8b8fb5", n))
    for x in range(-40, W, 160):
        cr.rectangle(x, 1100, 80, 8); cr.fill()


def porch(cr, t):
    n = sky_mix(t)
    # porch + ramp on the left (Day 2 ramp matters)
    cr.set_source_rgb(*lerpc("#c98b5a", "#6b4b43", n))
    cr.move_to(0, WALK_Y - 70); cr.line_to(250, WALK_Y - 70); cr.line_to(390, WALK_Y + 2); cr.line_to(0, WALK_Y + 2)
    cr.close_path(); cr.fill()
    cr.set_source_rgb(*lerpc("#ffffff", "#c9cbe8", n)); cr.rectangle(0, WALK_Y - 76, 250, 10); cr.fill()
    # door
    cr.set_source_rgb(*lerpc("#e34d5a", "#7d3a4f", n)); rrect(cr, 40, WALK_Y - 330, 150, 262, 18); cr.fill()
    cr.set_source_rgba(1, 0.85, 0.4, 1); cr.arc(165, WALK_Y - 200, 9, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*lerpc("#2e7d4f", "#24474a", n))
    cr.arc(115, WALK_Y - 280, 34, 0, 2 * math.pi); cr.set_line_width(12); cr.stroke()   # wreath


def sidewalk(cr, t):
    n = sky_mix(t)
    cr.set_source_rgb(*lerpc("#e9e4da", "#6a6b8c", n)); cr.rectangle(-200, 1170, W + 400, 700); cr.fill()
    cr.set_source_rgb(*lerpc("#cfc8bb", "#56577a", n))
    for x in range(0, W, 180):
        cr.rectangle(x, 1170, 5, 700); cr.fill()
    cr.rectangle(0, 1170, W, 10); cr.fill()
    # snow bank at the front
    cr.set_source_rgb(*lerpc("#ffffff", "#b9bde0", n))
    for i, x in enumerate(range(-40, W + 80, 110)):
        cr.arc(x, 1520 + 10 * math.sin(i * 1.7), 80, math.pi, 2 * math.pi); cr.fill()
    cr.rectangle(-200, 1515, W + 400, 400); cr.fill()


def sign(cr, t, front=False):
    n = sky_mix(t)
    if not front:
        cr.set_source_rgb(*lerpc("#59607a", "#2f334f", n)); cr.rectangle(SIGN_X - 132, 860, 14, WALK_Y - 860); cr.fill()
        cr.rectangle(SIGN_X - 132, 860, 170, 12); cr.fill()
        return
    # round sign plate on top of the pole
    cr.set_source_rgb(*lerpc("#2ec4b6", "#1f6f73", n)); cr.arc(SIGN_X - 125, 820, 48, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.arc(SIGN_X - 125, 820, 48, 0, 2 * math.pi); cr.set_line_width(6); cr.stroke()
    rrect(cr, SIGN_X - 147, 798, 44, 34, 6); cr.fill()
    cr.set_source_rgb(*hexc("#2ec4b6")[:3]); cr.rectangle(SIGN_X - 142, 803, 34, 12); cr.fill()
    cr.set_source_rgb(0.2, 0.2, 0.25)
    for dx in (-139, -111):
        cr.arc(SIGN_X + dx, 834, 5, 0, 2 * math.pi); cr.fill()


# ------------------------------------------------------------------ bus + passengers
PASS = [("bunny", 640), ("owl", 780), ("hog", 920)]


def passenger_mood(t):
    d = day(t)
    if d == 0:
        return "sad" if t > 3.7 else "watch"
    if d == 1:
        if 10.6 < t < 11.4: return "shock"
        return "sad" if t > 11.4 else "watch"
    if t < 17.0: return "watch"
    if t < BOARD3: return "shout"
    return "cheer"


def face(cr, kind, x, y, mood, t, k):
    hop = 0
    if mood == "cheer":
        hop = -abs(math.sin(t * 9 + k)) * 18
    y += hop
    if kind == "bunny":
        body, ear = "#ffffff", "#ffc2d1"
        for s in (-1, 1):
            cr.save(); cr.translate(x + s * 16, y - 52); cr.rotate(s * 0.15)
            cr.set_source_rgb(*hexc(body)[:3]); cr.scale(1, 2.4); cr.arc(0, 0, 11, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgb(*hexc(ear)[:3]); cr.arc(0, 0, 5, 0, 2 * math.pi); cr.fill(); cr.restore()
        cr.set_source_rgb(*hexc(body)[:3]); cr.arc(x, y, 38, 0, 2 * math.pi); cr.fill()
    elif kind == "owl":
        cr.set_source_rgb(*hexc("#a9714b")[:3]); cr.arc(x, y, 42, 0, 2 * math.pi); cr.fill()
        cr.move_to(x - 36, y - 24); cr.line_to(x - 30, y - 58); cr.line_to(x - 12, y - 36); cr.fill()
        cr.move_to(x + 36, y - 24); cr.line_to(x + 30, y - 58); cr.line_to(x + 12, y - 36); cr.fill()
        cr.set_source_rgb(*hexc("#f3dcbf")[:3]); cr.arc(x - 15, y - 6, 17, 0, 2 * math.pi); cr.fill()
        cr.arc(x + 15, y - 6, 17, 0, 2 * math.pi); cr.fill()
    else:
        cr.set_source_rgb(*hexc("#6b4a36")[:3])
        for i in range(11):
            a = math.pi + i * math.pi / 10
            cr.move_to(x + 30 * math.cos(a - 0.15), y + 30 * math.sin(a - 0.15))
            cr.line_to(x + 56 * math.cos(a), y + 56 * math.sin(a))
            cr.line_to(x + 30 * math.cos(a + 0.15), y + 30 * math.sin(a + 0.15)); cr.fill()
        cr.arc(x, y, 38, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(*hexc("#f1d6b8")[:3]); cr.arc(x, y + 8, 27, 0, 2 * math.pi); cr.fill()
    # eyes
    ex = 15 if kind != "owl" else 15
    ey = y - 6
    er = 7 if mood != "shock" else 10
    for s in (-1, 1):
        cr.set_source_rgb(0.1, 0.1, 0.15); cr.arc(x + s * ex, ey, er, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(1, 1, 1); cr.arc(x + s * ex + 2, ey - 2, 2.5, 0, 2 * math.pi); cr.fill()
        if mood == "sad":
            cr.set_source_rgb(0.1, 0.1, 0.15); cr.set_line_width(3)
            cr.move_to(x + s * ex - 9, ey - 14 + (4 if s < 0 else -4) * -1); cr.line_to(x + s * ex + 9, ey - 14 + (4 if s > 0 else -4) * -1)
            cr.stroke()
    # beak / nose + mouth
    if kind == "owl":
        cr.set_source_rgb(*hexc("#f2a33a")[:3]); cr.move_to(x - 6, y + 8); cr.line_to(x + 6, y + 8); cr.line_to(x, y + 20); cr.fill()
    else:
        cr.set_source_rgb(*hexc("#e56b8a" if kind == "bunny" else "#2a1a12")[:3]); cr.arc(x, y + 8, 5, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(0.15, 0.1, 0.1); cr.set_line_width(3)
    my = y + 24
    if mood in ("shout", "cheer", "shock"):
        cr.arc(x, my, 9 if mood != "shock" else 7, 0, 2 * math.pi); cr.fill()
    elif mood == "sad":
        cr.arc(x, my + 8, 9, math.pi * 1.15, math.pi * 1.85); cr.stroke()
    else:
        cr.arc(x, my - 6, 9, math.pi * 0.2, math.pi * 0.8); cr.stroke()
    # paws for cheering / shouting
    if mood in ("cheer", "shout"):
        up = -40 if mood == "cheer" else -5
        cr.set_source_rgb(*hexc({"bunny": "#ffffff", "owl": "#a9714b", "hog": "#f1d6b8"}[kind])[:3])
        w = math.sin(t * 14 + k) * 6
        for s in (-1, 1):
            cr.arc(x + s * 52, y + up + w * s, 13, 0, 2 * math.pi); cr.fill()


def bus(cr, t):
    bx = bus_x(t)
    if bx > 1300 or bx < -900:
        return
    n = sky_mix(t)
    top, bot = 790, ROAD_Y
    L = 760
    # body
    cr.set_source_rgb(*lerpc("#2ec4b6", "#1f6f73", n * 0.6)); rrect(cr, bx, top, L, bot - top, 40); cr.fill()
    cr.set_source_rgb(*lerpc("#fff4d6", "#c9c2a8", n * 0.6)); cr.rectangle(bx, 1045, L, 28); cr.fill()
    cr.set_source_rgb(*lerpc("#249e93", "#175457", n * 0.6)); cr.rectangle(bx, 1075, L, bot - 1075 - 20); cr.fill()
    # windshield + headlight + number
    cr.set_source_rgb(*lerpc("#cdeffd", "#6d86b8", n)); rrect(cr, bx + 12, top + 30, 60, 170, 16); cr.fill()
    cr.set_source_rgba(1, 0.95, 0.6, 1); cr.arc(bx + 22, 1010, 14, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(0.1, 0.12, 0.16); rrect(cr, bx + 90, top + 14, 110, 44, 10); cr.fill()
    P.FONT = NUM
    text(cr, "27", bx + 145, top + 36, 34, "#ffd166")
    # door (two leaves sliding apart)
    dx0 = bx + (DOOR_X - BUS_X0) - 50
    cr.set_source_rgb(0.12, 0.14, 0.2); cr.rectangle(dx0, top + 70, 100, bot - top - 90); cr.fill()
    o = door_open(t)
    cr.set_source_rgb(*lerpc("#bfeaf5", "#5c75a6", n))
    for s in (0, 1):
        w = 50 * (1 - o)
        x = dx0 if s == 0 else dx0 + 100 - w
        if w > 1:
            cr.rectangle(x, top + 70, w, bot - top - 90); cr.fill()
    cr.set_source_rgb(0.9, 0.9, 0.9); cr.set_line_width(4); cr.rectangle(dx0, top + 70, 100, bot - top - 90); cr.stroke()
    # windows + passengers
    mood = passenger_mood(t)
    for k, (kind, wx) in enumerate(PASS):
        x = bx + (wx - BUS_X0)
        cr.set_source_rgb(*lerpc("#cdeffd", "#6d86b8", n)); rrect(cr, x - 65, top + 40, 130, 150, 18); cr.fill()
        cr.save(); rrect(cr, x - 65, top + 40, 130, 150, 18); cr.clip()
        face(cr, kind, x, top + 140, mood, t, k)
        cr.restore()
    # sloth riding in the doorway after boarding (Day 3)
    # wheels
    for wx in (bx + 150, bx + 620):
        cr.set_source_rgb(0.12, 0.12, 0.15); cr.arc(wx, bot, 52, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(0.75, 0.75, 0.8); cr.arc(wx, bot, 22, 0, 2 * math.pi); cr.fill()


# ------------------------------------------------------------------ the sloth
FUR, FACE, MASK = "#8d6e53", "#ecd7b4", "#4a3728"


def draw_sloth(cr, x, y, pose, ph, extra, t, scale=1.0):
    cr.save(); cr.translate(x, y); cr.scale(scale, scale)
    bob = 0
    if pose == "walk":
        bob = -abs(math.sin(ph)) * 6
    cr.translate(0, bob)
    fur = hexc(FUR)[:3]
    if pose in ("hang", "fall"):
        # arms up to the sign arm (hang) or flailing (fall)
        cr.set_source_rgb(*fur); cr.set_line_width(22); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        if pose == "hang":
            for s in (-1, 1):
                cr.move_to(s * 30, -130); cr.line_to(s * 22, -215 + 12); cr.stroke()
            cr.set_source_rgb(*hexc("#f3e6c8")[:3]); cr.set_line_width(5)
            for s in (-1, 1):
                for c in (-6, 0, 6):
                    cr.move_to(s * 22 + c, -205); cr.line_to(s * 22 + c, -222); cr.stroke()
        else:
            for s in (-1, 1):
                a = math.sin(t * 30 + s) * 0.5
                cr.move_to(s * 40, -120); cr.line_to(s * (80 + 20 * a), -190); cr.stroke()
    # body
    cr.set_source_rgb(*fur)
    cr.save(); cr.translate(0, -85); cr.scale(1, 1.2); cr.arc(0, 0, 62, 0, 2 * math.pi); cr.restore(); cr.fill()
    # fur tufts
    cr.set_source_rgb(*hexc("#7a5d45")[:3]); cr.set_line_width(4)
    for i in range(6):
        a = -0.6 + i * 0.25
        cr.move_to(-40 + i * 16, -40); cr.line_to(-44 + i * 16, -28); cr.stroke()
    # legs
    if pose not in ("hang", "fall", "board"):
        sw = math.sin(ph) * 10 if pose == "walk" else 0
        for s in (-1, 1):
            cr.set_source_rgb(*fur); cr.arc(s * 28 + s * sw * (1 if s > 0 else -1), -8, 18, 0, 2 * math.pi); cr.fill()
    else:
        for s in (-1, 1):
            cr.set_source_rgb(*fur); cr.arc(s * 26, -14 + 6 * math.sin(t * 3 + s), 17, 0, 2 * math.pi); cr.fill()
    # arms for non-hanging poses
    if pose not in ("hang", "fall"):
        cr.set_source_rgb(*fur); cr.set_line_width(20); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for s in (-1, 1):
            if pose == "walk":
                a = math.sin(ph + (0 if s > 0 else math.pi)) * 0.35
                ex, ey = s * 62 + 30 * math.sin(a), -40 + 20 * math.cos(a)
            elif pose == "push":
                ex, ey = s * 70, -60 + 10 * math.sin(ph * 2)
            elif pose == "skate":
                ex, ey = s * 95, -150 - 10 * s
            elif pose == "stare":
                ex, ey = s * 58, -30
            else:   # board / cheer
                ex, ey = s * 80, -190 + 10 * math.sin(t * 10 + s)
            cr.move_to(s * 45, -110); cr.line_to(ex, ey); cr.stroke()
            cr.set_source_rgb(*hexc("#f3e6c8")[:3]); cr.set_line_width(4)
            for c in (-5, 0, 5):
                cr.move_to(ex + c, ey); cr.line_to(ex + c * 1.4, ey + 14); cr.stroke()
            cr.set_source_rgb(*fur); cr.set_line_width(20)
    # scarf on day 3
    if t >= D3:
        cr.set_source_rgb(*hexc("#e63946")[:3]); rrect(cr, -50, -128, 100, 22, 10); cr.fill()
        cr.rectangle(18, -112, 20, 46); cr.fill()
    # head
    hy = -170
    cr.set_source_rgb(*fur); cr.arc(0, hy, 60, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*hexc(FACE)[:3])
    cr.save(); cr.translate(0, hy + 6); cr.scale(1.25, 1); cr.arc(0, 0, 40, 0, 2 * math.pi); cr.restore(); cr.fill()
    # eye masks (droopy)
    cr.set_source_rgb(*hexc(MASK)[:3])
    for s in (-1, 1):
        cr.save(); cr.translate(s * 22, hy + 2); cr.rotate(s * 0.45); cr.scale(1.6, 0.8)
        cr.arc(0, 0, 14, 0, 2 * math.pi); cr.restore(); cr.fill()
    asleep = pose == "hang" and not extra
    startled = (pose == "hang" and extra) or pose == "fall" or (pose == "skate" and ph > 0.6) or pose == "stare"
    for s in (-1, 1):
        ex, ey = s * 20, hy - 2
        if asleep:
            cr.set_source_rgb(0.95, 0.9, 0.8); cr.set_line_width(3.5)
            cr.arc(ex, ey - 2, 7, 0.2, math.pi - 0.2); cr.stroke()
        else:
            r = 10 if startled else 6.5
            cr.set_source_rgb(1, 1, 1); cr.arc(ex, ey, r + 2, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgb(0.08, 0.06, 0.05); cr.arc(ex, ey, r * 0.7, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgb(1, 1, 1); cr.arc(ex + 2, ey - 2, 2, 0, 2 * math.pi); cr.fill()
    # nose + mouth
    cr.set_source_rgb(0.2, 0.14, 0.1)
    cr.save(); cr.translate(0, hy + 16); cr.scale(1.4, 1); cr.arc(0, 0, 6, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_line_width(3.5)
    if startled:
        cr.arc(0, hy + 34, 6, 0, 2 * math.pi); cr.fill()
    else:
        cr.arc(0, hy + 24, 12, 0.25 * math.pi, 0.75 * math.pi); cr.stroke()
    cr.restore()


def skateboard(cr, x, y, ang=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.set_source_rgb(*hexc("#ff8c42")[:3]); rrect(cr, -80, -14, 160, 16, 8); cr.fill()
    cr.set_source_rgb(0.15, 0.15, 0.2)
    for s in (-1, 1):
        cr.arc(s * 52, 8, 11, 0, 2 * math.pi); cr.fill()
    cr.restore()


def alarm(cr, x, y, t, ring):
    sh = math.sin(t * 60) * 5 if ring else 0
    cr.save(); cr.translate(x + sh, y)
    cr.set_source_rgb(*hexc("#e63946")[:3])
    for s in (-1, 1):
        cr.arc(s * 22, -50, 12, 0, 2 * math.pi); cr.fill()
    cr.arc(0, -30, 32, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.arc(0, -30, 24, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(0.1, 0.1, 0.1); cr.set_line_width(3)
    cr.move_to(0, -30); cr.line_to(0, -46); cr.move_to(0, -30); cr.line_to(11, -26); cr.stroke()
    if ring:
        cr.set_source_rgba(0.1, 0.1, 0.15, 0.8); cr.set_line_width(4)
        for s in (-1, 1):
            cr.arc(0, -30, 44 + 6 * math.sin(t * 40), -math.pi / 2 + s * 0.6 - 0.3, -math.pi / 2 + s * 0.6 + 0.3); cr.stroke()
    cr.restore()


# ------------------------------------------------------------------ HUD
def pill(cr, x, y, w, h, fill, label, size, col="#ffffff", font=HEAD, alpha=1.0):
    cr.set_source_rgba(*hexc(fill, alpha)); rrect(cr, x - w / 2, y - h / 2, w, h, h / 2); cr.fill()
    P.FONT = font
    text(cr, label, x, y, size, col, alpha=alpha)


def speech(cr, x, y, s, size=44, k=1.0, tail=-1):
    if k <= 0:
        return
    cr.save(); cr.translate(x, y); sc = ease_back(clamp(k)); cr.scale(sc, sc)
    cr.select_font_face(HEAD, 0, 0); cr.set_font_size(size)
    w = cr.text_extents(s)[2]
    rrect(cr, -w / 2 - 24, -size * 0.8, w + 48, size * 1.6, 26)
    cr.set_source_rgba(1, 1, 1, 0.97); cr.fill()
    cr.move_to(tail * 20, size * 0.75); cr.line_to(tail * 40, size * 1.5); cr.line_to(tail * -8, size * 0.75); cr.fill()
    P.FONT = HEAD
    text(cr, s, 0, 0, size, "#1b1f33")
    cr.restore()


def stamp(cr, s, col, age, y=760):
    if age < 0:
        return
    k = ease_back(clamp(age / 0.25))
    a = 1 - clamp((age - 1.1) / 0.3)
    if a <= 0:
        return
    cr.save(); cr.translate(500, y); cr.rotate(-0.12); cr.scale(0.4 + 0.6 * k, 0.4 + 0.6 * k)
    P.FONT = HEAD
    text(cr, s, 0, 0, 120, "#ffffff", outline=16, outline_color=col, alpha=a)
    cr.restore()


def mark(cr, x, y, kind, r=24):
    cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == "x":
        cr.set_source_rgb(*hexc("#ff4d5e")[:3])
        cr.move_to(x - r * 0.6, y - r * 0.6); cr.line_to(x + r * 0.6, y + r * 0.6)
        cr.move_to(x + r * 0.6, y - r * 0.6); cr.line_to(x - r * 0.6, y + r * 0.6); cr.stroke()
    elif kind == "v":
        cr.set_source_rgb(*hexc("#3ddc84")[:3])
        cr.move_to(x - r * 0.6, y); cr.line_to(x - r * 0.1, y + r * 0.5); cr.line_to(x + r * 0.7, y - r * 0.6); cr.stroke()
    else:
        P.FONT = HEAD
        text(cr, "?", x, y, r * 1.6, "#ffd166")


def hud(cr, t):
    P.FONT = HEAD
    text(cr, "MO'S 2027 RESOLUTION: NEVER MISS THE BUS", 500, 150, 34, "#1b1f33", outline=0, maxw=860,
         alpha=1.0) if sky_mix(t) < 0.5 else text(cr, "MO'S 2027 RESOLUTION: NEVER MISS THE BUS", 500, 150, 34, "#ffffff", maxw=860)
    col = "#ffffff"
    text(cr, "CAN A SLOTH CATCH", 500, 230, 74, col, outline=12, outline_color="#1b1f33", maxw=880)
    text(cr, "THE BUS ON TIME?", 500, 310, 74, "#ffd166", outline=12, outline_color="#1b1f33", maxw=880)
    d = day(t)
    pill(cr, 150, 420, 170, 60, "#1b1f33", f"DAY {d + 1}", 38, "#ffffff")
    # streak: results of each day
    P.FONT = HEAD
    cr.set_source_rgba(0.1, 0.12, 0.2, 0.75); rrect(cr, 250, 392, 330, 56, 28); cr.fill()
    text(cr, "ON TIME:", 330, 420, 28, "#ffffff")
    res = []
    for k in range(3):
        if k == 0 and t > CLOSE[0]: res.append("x")
        elif k == 1 and t > CLOSE[1]: res.append("x")
        elif k == 2 and t > BOARD3: res.append("v")
        else: res.append("?")
    for k, r in enumerate(res):
        mark(cr, 445 + k * 48, 420, r, 20)
    # countdown ring
    c = countdown(t)
    if c is not None:
        urgent = c < 1.5 and c > 0
        col = "#ff4d5e" if urgent else "#ffd166"
        cr.set_source_rgba(0.1, 0.12, 0.2, 0.8); rrect(cr, 690, 380, 230, 150, 30); cr.fill()
        text(cr, "BUS LEAVES IN", 805, 405, 26, "#ffffff")
        P.FONT = NUM
        sc = 1 + (0.12 * (1 - (c % 1)) if urgent else 0)
        text(cr, f"{c:0.1f}s", 805, 470, 66 * sc, col)
    # distance meter (days 1 and 2)
    if d < 2:
        sx = sloth(t)[0]
        prog = clamp((sx - 140) / (DOOR_X - 140), 0, 1.15)
        y = 560
        cr.set_source_rgba(0.1, 0.12, 0.2, 0.75); rrect(cr, 80, y - 30, 840, 60, 30); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.25); rrect(cr, 150, y - 8, 620, 16, 8); cr.fill()
        behind = (c is not None and c > 0 and prog < 0.9)
        cr.set_source_rgba(*hexc("#ff4d5e" if behind else "#3ddc84")); rrect(cr, 150, y - 8, max(16, 620 * min(1, prog)), 16, 8); cr.fill()
        # house + bus icons
        cr.set_source_rgb(1, 1, 1); cr.move_to(105, y + 14); cr.line_to(105, y - 4); cr.line_to(120, y - 18)
        cr.line_to(135, y - 4); cr.line_to(135, y + 14); cr.close_path(); cr.fill()
        cr.set_source_rgb(*hexc("#2ec4b6")[:3]); rrect(cr, 790, y - 16, 70, 32, 8); cr.fill()
        cr.set_source_rgb(1, 1, 1); cr.rectangle(798, y - 10, 20, 10); cr.rectangle(824, y - 10, 20, 10); cr.fill()
        # sloth marker
        mx = 150 + 620 * min(1.1, prog)
        cr.set_source_rgb(*hexc(FUR)[:3]); cr.arc(mx, y, 20, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(*hexc(FACE)[:3]); cr.arc(mx, y + 2, 13, 0, 2 * math.pi); cr.fill()
        if behind and int(t * 4) % 2 == 0:
            pill(cr, 500, 615, 170, 40, "#ff4d5e", "BEHIND!", 26)


CONF = []
_r = np.random.RandomState(77)
for k in range(140):
    CONF.append((_r.uniform(0, W), _r.uniform(-500, 0), _r.uniform(-120, 120), _r.uniform(250, 520), _r.uniform(0, 6),
                 ["#e63946", "#2ec4b6", "#ffd166", "#3ddc84", "#ffffff", "#ff7eb6"][k % 6]))


def confetti(cr, t0, t):
    u = t - t0
    if u < 0:
        return
    for (x, y, vx, vy, ph, c) in CONF:
        px = x + vx * u + 30 * math.sin(u * 3 + ph); py = y + vy * u
        if py > 1540:
            continue
        cr.save(); cr.translate(px, py); cr.rotate(u * 4 + ph)
        cr.set_source_rgba(*hexc(c)); cr.rectangle(-9, -5, 18, 10); cr.fill(); cr.restore()


CAMZ = 1.25


def frame(cr, t):
    cr.save(); cr.translate(400, 1440); cr.scale(CAMZ, CAMZ); cr.translate(-400, WALK_Y * -1)
    world(cr, t)
    cr.restore()
    overlay(cr, t)


def world(cr, t):
    background(cr, t)
    d = day(t)
    bus(cr, t)
    sidewalk(cr, t)
    porch(cr, t)
    sign(cr, t)
    if d == 1:
        for k, ax in enumerate((60, 150, 225)):
            alarm(cr, ax, WALK_Y - 70, t + k, t < 7.6)
    x, y, pose, ph, extra = sloth(t)
    if pose == "board":
        # Mo stands in the open doorway, arms up, then the doors close in front of him
        draw_sloth(cr, DOOR_X, WALK_Y - 80 - 20 * ease_out(clamp((t - BOARD3) / 0.3)), "board", 0, 0, t, 0.8)
    elif pose != "gone":
        if pose in ("push", "skate"):
            ang = 0.0 if x < 250 else (0.5 if x < 390 and y < WALK_Y - 5 else 0.0)
            skateboard(cr, x, y + 10, ang)
            draw_sloth(cr, x, y - 4, pose, ph, extra, t)
            if pose == "skate" and ph > 0.4:
                cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(6)
                for k in range(4):
                    cr.move_to(x - 120 - 40 * k, y - 60 - 30 * k); cr.line_to(x - 260 - 40 * k, y - 60 - 30 * k); cr.stroke()
        else:
            draw_sloth(cr, x, y, pose, ph, extra, t)
    sign(cr, t, front=True)
    # Day 3 bus doors close in front of Mo
    if t > CLOSE[2] and d == 2 and t < 20.9:
        pass
    # speech + captions
    if d == 0:
        speech(cr, 360, 880, "...bus?", 44, clamp((t - 4.4) / 0.2) * (1 - clamp((t - 5.9) / 0.2)), tail=-1)

    elif d == 1:
        speech(cr, 340, 900, "5 ALARMS. NO EXCUSES.", 40, clamp((t - 6.5) / 0.2) * (1 - clamp((t - 8.6) / 0.2)))
        speech(cr, 560, 900, "WHEEEE!", 48, clamp((t - 10.0) / 0.15) * (1 - clamp((t - 10.75) / 0.15)))
        speech(cr, 800, 1010, "I'm OK!", 40, clamp((t - 11.8) / 0.2) * (1 - clamp((t - 12.9) / 0.2)), tail=1)

    else:
        if pose == "hang" and not extra:
            P.FONT = HEAD
            for k in range(3):
                u = (t * 0.8 + k / 3) % 1
                text(cr, "z", SIGN_X + 70 + 40 * u, 860 - 90 * u, 34 + 20 * u, "#ffffff", outline=5,
                     outline_color="#1b1f33", alpha=1 - u)
        speech(cr, 700, 720, "WAKE UP!!", 46, clamp((t - 17.0) / 0.2) * (1 - clamp((t - 19.0) / 0.2)), tail=-1)
        if 19.0 < t < 19.5:
            P.FONT = HEAD
            text(cr, "HONK!", 300, 780, 70, "#ffd166", outline=10, outline_color="#1b1f33")


def overlay(cr, t):
    d = day(t)
    if d == 0:
        stamp(cr, "MISSED!", "#c1121f", t - 4.2)
    elif d == 1:
        stamp(cr, "TOO FAST!", "#c1121f", t - 11.9)
    else:
        a = clamp((t - D3) / 0.2) * (1 - clamp((t - 14.7) / 0.3))
        if a > 0:
            pill(cr, 500, 680, 560, 74, "#1b1f33", "NEW PLAN: SLEEP AT THE STOP", 36, "#ffd166", alpha=a)
        stamp(cr, "ON TIME!", "#1a936f", t - BOARD3 - 0.05, 700)
        confetti(cr, BOARD3, t)
        if t > DUR - 1.5:
            a = clamp((t - (DUR - 1.5)) / 0.2)
            pill(cr, 500, 800, 760, 80, "#1b1f33", "DAY 4: he slept past his stop", 38, "#ffffff", alpha=a)
    # day wipes
    for tw, lab in ((D2, "DAY 2"), (D3, "DAY 3")):
        u = (t - (tw - 0.35)) / 0.7
        if 0 < u < 1:
            a = math.sin(math.pi * u)
            cr.set_source_rgba(0.1, 0.12, 0.2, 0.92 * a); cr.rectangle(0, 0, W, H); cr.fill()
            P.FONT = HEAD
            text(cr, lab, 500, 900, 130, "#ffd166", alpha=a)
    hud(cr, t)


# ------------------------------------------------------------------ audio
def pluck(f, dur=0.3, vol=0.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 9) * vol


def hiss(dur, vol):
    n = int(dur * SR); w = np.random.RandomState(9).randn(n)
    w = np.convolve(w, np.ones(3) / 3, "same")
    env = np.minimum(1, np.arange(n) / (0.02 * SR)) * np.exp(-np.arange(n) / SR / (dur * 0.5))
    return w * env * vol


def honk(vol):
    return P.tone(370, 0.45, vol, 0.01, 0.4, "square") + P.tone(466, 0.45, vol * 0.8, 0.01, 0.4, "square")


def engine(dur, vol):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 55 + 25 * tt / dur
    w = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5
    w = np.convolve(w, np.ones(20) / 20, "same")
    return w * np.minimum(1, tt / 0.1) * (1 - tt / dur) * vol


def ring(dur, vol):
    out = np.zeros(int(dur * SR))
    for k in range(int(dur / 0.06)):
        s = P.bell(2200 if k % 2 else 2600, 0.08, vol)
        o = int(k * 0.06 * SR); out[o:o + len(s)] += s[:len(out) - o]
    return out


def sadtrom(vol):
    out = np.zeros(int(1.4 * SR))
    for k, f in enumerate([392, 370, 349, 330]):
        d = 0.32 if k < 3 else 0.7
        s = P.tone(f, d, vol, 0.02, d * 0.8, "tri")
        o = int(k * 0.3 * SR); out[o:o + len(s)] += s[:len(out) - o]
    return out


def cheer(dur, vol):
    n = int(dur * SR); tt = np.arange(n) / SR
    w = np.random.RandomState(12).randn(n)
    w = np.convolve(w, np.ones(6) / 6, "same")
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt) * np.sin(2 * np.pi * 1.3 * tt)
    env = np.minimum(1, tt / 0.15) * np.exp(-tt / (dur * 0.6))
    return w * am * env * vol


def snore(dur, vol):
    n = int(dur * SR); tt = np.arange(n) / SR
    w = np.random.RandomState(3).randn(n)
    w = np.convolve(w, np.ones(40) / 40, "same")
    env = np.clip(np.sin(2 * np.pi * tt / 1.6), 0, 1) ** 2
    return w * env * vol * 3


def build_audio():
    tr = P.Track(DUR)
    tr.music(bpm=112, chords=[[261.63, 329.63, 392.0], [293.66, 349.23, 440.0], [246.94, 293.66, 392.0], [261.63, 329.63, 392.0]],
             vol=0.07, drums=True, bells=False)
    # plucky melody on top
    mel = [523.25, 587.33, 659.25, 783.99, 659.25, 587.33, 523.25, 392.0]
    beat = 60 / 112
    k, tt = 0, 0.0
    while tt < DUR:
        if not (D3 - 0.3 < tt < 14.6):
            tr.add(tt, pluck(mel[k % len(mel)], 0.3, 0.06))
        k += 1; tt += beat
    # countdown ticks
    for d in range(3):
        o = OPEN_T[d] if d else 0
        s = o
        while s < CLOSE[d]:
            rem = CLOSE[d] - s
            if rem < 5.01:
                tr.add(s, P.tick(0.16 if rem > 1.6 else 0.22))
            s += 0.5 if rem > 1.6 else 0.25
        tr.add(CLOSE[d], hiss(0.5, 0.12))
    # day 1
    for s in np.arange(0.2, 3.7, 0.9):
        tr.add(s, pluck(180, 0.15, 0.08))
    tr.add(3.95, engine(1.3, 0.18))
    tr.add(4.2, sadtrom(0.12))
    # day 2
    tr.add(D2, ring(1.3, 0.09))
    for s in np.arange(6.8, 9.6, 0.62):
        tr.add(s, P.noise(0.18, 0.06, 0.08, hp=False))
    tr.add(9.6, P.whoosh(1.4, 0.2))
    tr.add(10.4, pluck(880, 0.4, 0.1)); tr.add(10.55, pluck(1046.5, 0.5, 0.1))
    tr.add(11.55, P.kick(0.35)); tr.add(11.6, P.pop(0.25))
    tr.add(11.85, engine(1.3, 0.18))
    tr.add(12.0, sadtrom(0.1))
    # day 3
    tr.add(D3 - 0.2, P.chime_up(0.08))
    tr.add(D3 + 0.2, snore(1.6, 0.05)); tr.add(15.6, snore(3.2, 0.05))
    tr.add(14.4, engine(1.0, 0.18))
    tr.add(15.3, hiss(0.4, 0.1)); tr.add(15.4, P.ding(0.2))
    tr.add(18.2, P.tone(880, 0.1, 0.05))
    tr.add(19.0, honk(0.16))
    tr.add(19.05, P.whoosh(0.35, 0.15))
    tr.add(BOARD3, P.kick(0.4)); tr.add(BOARD3, P.chime_up(0.22))
    tr.add(BOARD3 + 0.05, cheer(2.2, 0.16))
    for k, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        tr.add(BOARD3 + 0.1 + k * 0.09, P.bell(f, 1.0, 0.12))
    return tr


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in sys.argv[3].split(","):
            t = float(tt)
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            cr = cairo.Context(s); frame(cr, t)
            cr.set_source_rgba(1, 0, 1, 0.12); cr.rectangle(0, 1536, W, H - 1536); cr.fill()
            cr.rectangle(950, 0, W - 950, 1536); cr.fill()
            s.write_to_png(f"{sys.argv[2]}_{t:.1f}.png")
    else:
        P.render(frame, DUR, build_audio(), sys.argv[1])
