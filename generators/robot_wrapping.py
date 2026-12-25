"""Poin't character comedy: "Can the tiny robot clean up ALL the wrapping paper?"

Christmas night living room. Zoomy, a little robot vacuum with a face, eats the floor mess
(bow hat gag, ribbon spin), bounces off the paper mountain (try 1), gets trapped in a gift box
(try 2), then Mochi the cat climbs on and TURBO try 3 vacuums the whole mountain. Burp. Spotless.
Style: flat-vector cosy night room — teal damask wallpaper, warm lamp, honey plank floor,
string lights, snowy window, Fira Sans.

  python3 robot_wrapping.py out.mp4            # render
  python3 robot_wrapping.py - stills_dir 0,1,3  # stills
"""
import sys, math
import numpy as np
import cairocffi as cairo
import pointlib as P
from pointlib import hexc, text, clamp, ease_out, ease_back

P.FONT = "Fira Sans"
W, H, FPS, SR = P.W, P.H, P.FPS, P.SR
CX = 500
FLOOR = 1180          # wall/floor seam
BASE = 1385           # robot ground line
DUR = 23.8
rng = np.random.RandomState(25)
PAPER = ["#e63946", "#2a9d8f", "#f4c542", "#3a6fe0", "#ff7eb6", "#8e5bd6", "#3fbf6a", "#ff8f3d"]


def lerp(a, b, k):
    return a + (b - a) * k


def keys(t, ks):
    """piecewise-smooth interpolation over [(t, v), ...]"""
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            k = (t - t0) / max(1e-6, t1 - t0)
            k = k * k * (3 - 2 * k)
            return v0 + (v1 - v0) * k
    return ks[-1][1]


def keys_lin(t, ks):
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * (t - t0) / max(1e-6, t1 - t0)
    return ks[-1][1]


# ---------------------------------------------------------------- robot choreography
RX = [(0, 90), (2.5, 560), (2.9, 560), (3.5, 420), (4.5, 420), (5.15, 130), (5.4, 130), (6.3, 470),
      (6.9, 470), (7.25, 600), (7.6, 390),                    # try 1: ram + bounce
      (8.4, 390), (8.6, 360), (9.3, 690),                      # try 2: rev back, charge in
      (10.3, 690), (11.6, 150),                                # box drives out left, bonks couch
      (12.2, 150), (12.9, 300),                                # shakes box off, rolls out
      (16.0, 300), (16.2, 270), (17.0, 610),                   # try 3 turbo charge
      (20.6, 610), (21.2, 610), (23.8, 140)]                   # victory lap with cat


def robot_x(t):
    return keys_lin(t, RX)


def robot_dir(t):
    d = robot_x(t + 0.02) - robot_x(t - 0.02)
    if abs(d) < 0.01:
        # hold last facing
        for tt in np.arange(t, -0.1, -0.05):
            d = robot_x(tt + 0.02) - robot_x(tt - 0.02)
            if abs(d) > 0.01:
                break
    if 7.25 < t < 7.6 or 8.4 < t < 8.6 or 16.0 < t < 16.2:   # reversing keeps facing forward
        return 1
    return 1 if d >= 0 else -1


def robot_spin(t):        # ribbon spin (radians of yaw, faked as squash)
    return 0 if not (3.5 < t < 4.5) else (t - 3.5) * 4 * math.pi


def robot_scale(t):       # bloats while eating the mountain
    return keys(t, [(17.0, 1.0), (20.3, 1.55), (20.75, 1.62), (20.95, 1.0)])


# ---------------------------------------------------------------- floor pieces (eaten on the first sweep)
PIECES = []
for k in range(20):        # back row: eaten on the way right
    x = 205 + k * 20.5 + rng.uniform(-6, 6)
    PIECES.append(dict(x=x, y=BASE - 14 + rng.uniform(-8, 6), r=rng.uniform(20, 32), col=PAPER[k % 8],
                       rot=rng.uniform(0, 6), seed=k, kind="paper", way=1))
for k in range(14):        # front row: eaten on the way back left
    x = 135 + k * 27 + rng.uniform(-6, 6)
    PIECES.append(dict(x=x, y=BASE + 24 + rng.uniform(-6, 6), r=rng.uniform(18, 28), col=PAPER[(k * 3 + 1) % 8],
                       rot=rng.uniform(0, 6), seed=40 + k, kind="paper", way=-1))
BOW = dict(x=300, y=BASE - 26, r=30, kind="bow")
RIBBON_X = 300


def eat_times():
    ts = []
    for p in PIECES:
        te = None
        for f in range(int(6.3 * FPS)):
            t = f / FPS
            front = robot_x(t) + robot_dir(t) * 95
            if abs(front - p["x"]) < 28 and robot_dir(t) == p["way"] and not (3.4 < t < 4.6):
                te = t; break
        ts.append(te if te is not None else 6.0)
    return ts


ETA = eat_times()
for p, te in zip(PIECES, ETA):
    p["te"] = te
BOW_T = next(f / FPS for f in range(200) if robot_x(f / FPS) + 95 >= BOW["x"])
MESS_FLOOR = 0.45       # share of the mess on the floor

# ---------------------------------------------------------------- paper mountain
MOUNT = []
mx0, mx1, mtop = 640, 930, 1030
for k in range(80):
    u = rng.uniform(0, 1)
    x = lerp(mx0, mx1, u)
    hmax = (BASE + 10 - mtop) * (1 - abs(u - 0.55) * 1.75) ** 0.8
    y = BASE + 10 - rng.uniform(0, max(20, hmax))
    MOUNT.append(dict(x=x, y=y, r=rng.uniform(26, 46), col=PAPER[rng.randint(8)], rot=rng.uniform(0, 6), seed=100 + k))
MOUNT.sort(key=lambda m: m["y"])          # draw top-most last? -> draw back (high) first
# vortex order: nearest to the robot mouth first
for m in MOUNT:
    m["d"] = math.hypot(m["x"] - 600, m["y"] - BASE)
order = sorted(range(len(MOUNT)), key=lambda i: MOUNT[i]["d"])
for rank, i in enumerate(order):
    MOUNT[i]["te"] = 17.1 + 3.0 * (rank / len(MOUNT)) ** 0.85
TRY2_LOSS = 0.06      # bits knocked loose in try 2


def mess(t):
    floor = sum(1 for p in PIECES if p["te"] + 0.25 <= t) / len(PIECES)
    mtn = sum(1 for m in MOUNT if m["te"] + 0.35 <= t) / len(MOUNT)
    m = 1 - MESS_FLOOR * floor - TRY2_LOSS * clamp((t - 9.5) / 1.0) - (1 - MESS_FLOOR - TRY2_LOSS) * mtn
    return max(0.0, m)


# ---------------------------------------------------------------- drawing
def paper_blob(cr, x, y, r, col, rot, seed, alpha=1.0, sc=1.0):
    rr = np.random.RandomState(seed)
    n = 9
    pts = [(math.cos(rot + i * 2 * math.pi / n) * r * sc * rr.uniform(0.72, 1.08),
            math.sin(rot + i * 2 * math.pi / n) * r * sc * rr.uniform(0.62, 0.95)) for i in range(n)]
    cr.save(); cr.translate(x, y)
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    cr.close_path()
    cr.set_source_rgba(*hexc(col, alpha)); cr.fill_preserve()
    cr.save(); cr.clip()
    pat = seed % 3
    if pat == 0:      # stripes
        cr.set_source_rgba(1, 1, 1, 0.45 * alpha); cr.set_line_width(r * sc * 0.18)
        for k in range(-3, 4):
            cr.move_to(k * r * sc * 0.5 - r, -r * 1.2); cr.line_to(k * r * sc * 0.5 + r, r * 1.2)
        cr.stroke()
    elif pat == 1:    # dots
        cr.set_source_rgba(1, 1, 1, 0.6 * alpha)
        for k in range(6):
            cr.arc(rr.uniform(-r, r) * sc, rr.uniform(-r, r) * sc * 0.8, r * sc * 0.12, 0, 2 * math.pi); cr.fill()
    else:             # stars
        cr.set_source_rgba(1, 0.95, 0.6, 0.8 * alpha)
        for k in range(3):
            P.star(cr, rr.uniform(-r, r) * sc * 0.7, rr.uniform(-r, r) * sc * 0.5, r * sc * 0.22); cr.fill()
    cr.restore()
    # creases
    cr.set_source_rgba(0, 0, 0, 0.22 * alpha); cr.set_line_width(2.2)
    for k in range(3):
        a = rr.uniform(0, 6)
        cr.move_to(0, 0); cr.line_to(math.cos(a) * r * sc * 0.7, math.sin(a) * r * sc * 0.55)
    cr.stroke()
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    cr.close_path(); cr.set_source_rgba(0, 0, 0, 0.35 * alpha); cr.set_line_width(2.5); cr.stroke()
    cr.restore()


def draw_bow(cr, x, y, s, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgba(*hexc("#e63946", alpha))
    for sgn in (-1, 1):
        cr.move_to(0, 0); cr.curve_to(sgn * 30, -34, sgn * 52, -10, sgn * 44, 12); cr.curve_to(sgn * 30, 18, sgn * 10, 8, 0, 0)
        cr.fill()
        cr.move_to(sgn * 4, 4); cr.line_to(sgn * 22, 34); cr.line_to(sgn * 12, 34); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc("#b51f2c", alpha)); cr.arc(0, 2, 10, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.35 * alpha); cr.arc(-24, -10, 6, 0, 2 * math.pi); cr.fill()
    cr.restore()


def background(cr, t, flash=0.0):
    # wall
    g = cairo.LinearGradient(0, 0, 0, FLOOR)
    g.add_color_stop_rgba(0, *hexc("#123c47")); g.add_color_stop_rgba(1, *hexc("#1d5a63"))
    cr.set_source(g); cr.rectangle(0, 0, W, FLOOR); cr.fill()
    # damask-ish diamonds
    cr.set_source_rgba(1, 1, 1, 0.045)
    for yy in range(40, FLOOR, 110):
        for xx in range(0 if (yy // 110) % 2 else 55, W, 110):
            cr.move_to(xx, yy - 26); cr.line_to(xx + 16, yy); cr.line_to(xx, yy + 26); cr.line_to(xx - 16, yy)
            cr.close_path(); cr.fill()
    # lamp glow
    rg = cairo.RadialGradient(150, 640, 20, 150, 640, 700)
    rg.add_color_stop_rgba(0, 1, 0.82, 0.5, 0.35); rg.add_color_stop_rgba(1, 1, 0.7, 0.3, 0)
    cr.set_source(rg); cr.paint()
    # window (snowy night)
    wx, wy, ww, wh = 650, 610, 240, 290
    cr.set_source_rgba(*hexc("#f1e3c6")); P.rrect(cr, wx - 14, wy - 14, ww + 28, wh + 28, 10); cr.fill()
    sg = cairo.LinearGradient(0, wy, 0, wy + wh)
    sg.add_color_stop_rgba(0, *hexc("#0c1a3a")); sg.add_color_stop_rgba(1, *hexc("#28457a"))
    cr.set_source(sg); cr.rectangle(wx, wy, ww, wh); cr.fill()
    cr.save(); cr.rectangle(wx, wy, ww, wh); cr.clip()
    cr.set_source_rgba(1, 1, 0.9, 0.9); cr.arc(wx + 190, wy + 70, 30, 0, 2 * math.pi); cr.fill()
    rs = np.random.RandomState(9)
    for k in range(30):
        sx = wx + rs.uniform(0, ww); sy = wy + (rs.uniform(0, wh) + t * rs.uniform(30, 70)) % wh
        cr.set_source_rgba(1, 1, 1, 0.8); cr.arc(sx, sy, rs.uniform(2, 4.5), 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.95); cr.rectangle(wx, wy + wh - 40, ww, 40); cr.fill()
    cr.restore()
    cr.set_source_rgba(*hexc("#f1e3c6")); cr.rectangle(wx + ww / 2 - 6, wy, 12, wh); cr.fill()
    cr.rectangle(wx, wy + wh / 2 - 6, ww, 12); cr.fill()
    # string lights along the top of the wall area (below the HUD)
    cr.set_source_rgba(0.1, 0.1, 0.1, 0.8); cr.set_line_width(3)
    cr.move_to(0, 500)
    for k in range(13):
        cr.curve_to(k * 90 + 30, 530, k * 90 + 60, 530, (k + 1) * 90, 500)
    cr.stroke()
    for k in range(25):
        x = k * 45 + 20; y = 500 + 26 * math.sin(math.pi * ((x % 90) / 90))
        on = (k + int(t * 3)) % 3 != 0
        col = ["#ff4d5e", "#ffd34d", "#4dd2ff", "#7dff7a"][k % 4]
        cr.set_source_rgba(*hexc(col, 0.95 if on else 0.4)); cr.arc(x, y + 9, 8, 0, 2 * math.pi); cr.fill()
        if on:
            rg = cairo.RadialGradient(x, y + 9, 0, x, y + 9, 30); rg.add_color_stop_rgba(0, *hexc(col, 0.35))
            rg.add_color_stop_rgba(1, *hexc(col, 0)); cr.set_source(rg); cr.arc(x, y + 9, 30, 0, 2 * math.pi); cr.fill()
    # couch
    cr.set_source_rgba(*hexc("#c4553a")); P.rrect(cr, 40, 860, 540, 230, 40); cr.fill()      # back
    cr.set_source_rgba(*hexc("#d9674a")); P.rrect(cr, 30, 1010, 560, 150, 30); cr.fill()     # seat
    cr.set_source_rgba(*hexc("#b04630")); P.rrect(cr, 10, 950, 90, 220, 36); cr.fill()       # arms
    P.rrect(cr, 520, 950, 90, 220, 36); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12); cr.rectangle(30, 1080, 560, 8); cr.fill()
    cr.set_source_rgba(*hexc("#f4c542")); P.rrect(cr, 150, 930, 120, 100, 24); cr.fill()      # cushion
    cr.set_source_rgba(*hexc("#3a2a20")); cr.rectangle(60, 1160, 22, 30); cr.rectangle(540, 1160, 22, 30); cr.fill()
    # floor
    fg = cairo.LinearGradient(0, FLOOR, 0, H)
    fg.add_color_stop_rgba(0, *hexc("#b9793f")); fg.add_color_stop_rgba(1, *hexc("#8a5228"))
    cr.set_source(fg); cr.rectangle(0, FLOOR, W, H - FLOOR); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.13); cr.set_line_width(3)
    for k in range(-8, 14):
        cr.move_to(CX + k * 60, FLOOR); cr.line_to(CX + k * 180, H); cr.stroke()
    for k, yy in enumerate([1230, 1300, 1400, 1530, 1700]):
        cr.move_to(0, yy); cr.line_to(W, yy); cr.stroke()
    cr.set_source_rgba(*hexc("#e9d7b8")); cr.rectangle(0, FLOOR - 16, W, 20); cr.fill()    # skirting
    # rug
    cr.save(); cr.translate(CX, 1420); cr.scale(1, 0.22)
    cr.set_source_rgba(*hexc("#7d2e46", 0.8)); cr.arc(0, 0, 470, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#f2d58a", 0.5)); cr.set_line_width(14); cr.arc(0, 0, 420, 0, 2 * math.pi); cr.stroke()
    cr.restore()
    if flash > 0:
        cr.set_source_rgba(1, 1, 0.85, 0.35 * flash); cr.paint()


def robot(cr, x, t, d, sc=1.0, eyes="happy", glow=0.0, hidden_body=False, bow=False, squash=1.0):
    y = BASE
    w, hgt = 115 * sc, 58 * sc
    cr.save(); cr.translate(x, y)
    # shadow
    cr.save(); cr.scale(1, 0.18); cr.set_source_rgba(0, 0, 0, 0.35); cr.arc(0, 0, w * 1.05, 0, 2 * math.pi); cr.fill(); cr.restore()
    if glow > 0:
        rg = cairo.RadialGradient(0, -hgt / 2, 10, 0, -hgt / 2, 260)
        rg.add_color_stop_rgba(0, 0.4, 0.9, 1, 0.55 * glow); rg.add_color_stop_rgba(1, 0.4, 0.9, 1, 0)
        cr.set_source(rg); cr.arc(0, -hgt / 2, 260, 0, 2 * math.pi); cr.fill()
    if hidden_body:
        cr.restore(); return
    cr.scale(squash, 1)
    # wheels
    for wx in (-w * 0.55, w * 0.55):
        cr.set_source_rgba(*hexc("#222222")); cr.arc(wx, -8, 14 * sc, 0, 2 * math.pi); cr.fill()
    # side band
    cr.set_source_rgba(*hexc("#e8eef2"))
    cr.save(); cr.translate(0, -hgt * 0.55); cr.scale(1, 0.32); cr.arc(0, 0, w, 0, math.pi); cr.restore()
    cr.line_to(-w, -hgt);
    cr.save(); cr.translate(0, -hgt); cr.scale(1, 0.32); cr.arc_negative(0, 0, w, math.pi, 0); cr.restore()
    cr.close_path(); cr.fill()
    # top
    cr.save(); cr.translate(0, -hgt); cr.scale(1, 0.32)
    tg = cairo.LinearGradient(-w, 0, w, 0)
    tg.add_color_stop_rgba(0, *hexc("#ff6b4a")); tg.add_color_stop_rgba(1, *hexc("#ff9a3d"))
    cr.set_source(tg); cr.arc(0, 0, w, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.35); cr.arc(-w * 0.3, -w * 0.25, w * 0.35, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#c94a2c")); cr.set_line_width(6); cr.arc(0, 0, w * 0.55, 0, 2 * math.pi); cr.stroke()
    cr.restore()
    # bumper stripe
    cr.set_source_rgba(*hexc("#2b2d42")); cr.save(); cr.translate(0, -hgt * 0.5); cr.scale(1, 0.32)
    cr.set_line_width(14 / 0.32 * 0.32 * 2); cr.arc(0, 0, w * 0.99, 0.15, math.pi - 0.15); cr.restore(); cr.stroke()
    # face screen
    fx = d * w * 0.38
    cr.set_source_rgba(*hexc("#1b1f33")); P.rrect(cr, fx - 52 * sc, -hgt * 0.95, 104 * sc, 44 * sc, 14 * sc); cr.fill()
    ey = -hgt * 0.95 + 22 * sc
    for k, ex in enumerate((fx - 22 * sc, fx + 22 * sc)):
        cr.set_source_rgba(*hexc("#6ff3ff"))
        if eyes == "happy":
            blink = (t % 2.7) < 0.12
            if blink:
                cr.rectangle(ex - 10 * sc, ey - 2, 20 * sc, 4); cr.fill()
            else:
                P.rrect(cr, ex - 9 * sc, ey - 13 * sc, 18 * sc, 26 * sc, 8 * sc); cr.fill()
        elif eyes == "dizzy":
            cr.set_line_width(3.5); cr.new_path()
            for s in range(30):
                a = s * 0.6 + t * 12 * (1 if k else -1); rr = s * 0.45 * sc
                (cr.move_to if s == 0 else cr.line_to)(ex + rr * math.cos(a), ey + rr * math.sin(a))
            cr.stroke()
        elif eyes == "x":
            cr.set_line_width(5); cr.move_to(ex - 9, ey - 9); cr.line_to(ex + 9, ey + 9)
            cr.move_to(ex + 9, ey - 9); cr.line_to(ex - 9, ey + 9); cr.stroke()
        elif eyes == "angry":
            P.rrect(cr, ex - 9 * sc, ey - 8 * sc, 18 * sc, 20 * sc, 7 * sc); cr.fill()
            cr.set_source_rgba(*hexc("#1b1f33")); s_ = -1 if k == 0 else 1
            cr.move_to(ex - 14 * sc, ey - 14 * sc + (6 * sc if s_ > 0 else -4 * sc))
            cr.line_to(ex + 14 * sc, ey - 14 * sc + (-4 * sc if s_ > 0 else 6 * sc))
            cr.line_to(ex + 14 * sc, ey - 20 * sc); cr.line_to(ex - 14 * sc, ey - 20 * sc); cr.fill()
        elif eyes == "joy":
            cr.set_line_width(5); cr.arc(ex, ey + 4, 9 * sc, math.pi * 1.1, math.pi * 1.9); cr.stroke()
        elif eyes == "full":
            cr.set_line_width(4.5); cr.move_to(ex - 9, ey); cr.line_to(ex + 9, ey); cr.stroke()
    # antenna
    ax = -d * w * 0.3
    cr.set_source_rgba(*hexc("#2b2d42")); cr.set_line_width(4)
    cr.move_to(ax, -hgt - 6); cr.line_to(ax - d * 8, -hgt - 46 * sc); cr.stroke()
    on = (t * 2) % 1 < 0.5
    cr.set_source_rgba(*hexc("#7dff7a" if on else "#2f7a35")); cr.arc(ax - d * 8, -hgt - 50 * sc, 8, 0, 2 * math.pi); cr.fill()
    # spinning side brush at the front
    bx = d * (w + 4)
    cr.save(); cr.translate(bx, -10); cr.scale(1, 0.4); cr.rotate(t * 25 * d)
    cr.set_source_rgba(*hexc("#4a4e69")); cr.set_line_width(3)
    for k in range(5):
        a = k * 2 * math.pi / 5; cr.move_to(0, 0); cr.line_to(28 * math.cos(a), 28 * math.sin(a))
    cr.stroke(); cr.restore()
    if bow:
        draw_bow(cr, d * w * 0.1, -hgt - 18 * sc, 0.8 * sc)
    cr.restore()


def cat(cr, x, y, t, mood="calm", d=1, scale=1.0):
    """y = bottom of the cat. mood: calm, wide, startled, smug"""
    cr.save(); cr.translate(x, y); cr.scale(d * scale, scale)
    orange, dark = hexc("#f29b48"), hexc("#c46d25")
    # tail
    sw = math.sin(t * 3) * 0.4
    cr.set_source_rgba(*orange); cr.set_line_width(16); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(-40, -20); cr.curve_to(-90, -20, -90 + 30 * sw, -90, -60 + 30 * sw, -110); cr.stroke()
    # body
    cr.set_source_rgba(*orange); cr.save(); cr.translate(0, -50); cr.scale(1, 0.85); cr.arc(0, 0, 58, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc("#fff1df")); cr.save(); cr.translate(14, -40); cr.scale(0.7, 0.9); cr.arc(0, 0, 30, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*dark); cr.set_line_width(7)
    for k in range(3):
        cr.move_to(-40 + k * 14, -96 + k * 2); cr.line_to(-34 + k * 14, -78 + k * 2); cr.stroke()
    # paws
    cr.set_source_rgba(*hexc("#fff1df"))
    for px in (-10, 30):
        cr.save(); cr.translate(px, -6); cr.scale(1, 0.6); cr.arc(0, 0, 14, 0, 2 * math.pi); cr.restore(); cr.fill()
    # head
    hy = -128
    cr.set_source_rgba(*orange)
    for s in (-1, 1):
        cr.move_to(s * 14 + 10, hy - 34); cr.line_to(s * 40 + 10, hy - 62); cr.line_to(s * 44 + 10, hy - 18); cr.close_path(); cr.fill()
    cr.arc(10, hy, 46, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#ffb3b3"))
    for s in (-1, 1):
        cr.move_to(s * 20 + 10, hy - 36); cr.line_to(s * 36 + 10, hy - 52); cr.line_to(s * 38 + 10, hy - 26); cr.close_path(); cr.fill()
    # face
    for s in (-1, 1):
        ex, ey = 10 + s * 18, hy - 6
        if mood == "calm":
            cr.set_source_rgba(0.1, 0.1, 0.1, 1); cr.set_line_width(4)
            cr.arc(ex, ey, 8, math.pi * 1.1, math.pi * 1.9); cr.stroke()
        elif mood == "smug":
            cr.set_source_rgba(0.1, 0.1, 0.1, 1); cr.set_line_width(4)
            cr.move_to(ex - 9, ey); cr.line_to(ex + 9, ey); cr.stroke()
        else:
            big = 13 if mood == "startled" else 11
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(ex, ey, big, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(0.08, 0.08, 0.08, 1); cr.arc(ex + 2, ey + 1, 5 if mood == "startled" else 7, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#e06a7a")); cr.move_to(4, hy + 10); cr.line_to(16, hy + 10); cr.line_to(10, hy + 17); cr.close_path(); cr.fill()
    cr.set_source_rgba(0.1, 0.1, 0.1, 0.8); cr.set_line_width(2.5)
    if mood == "startled":
        cr.arc(10, hy + 26, 7, 0, 2 * math.pi); cr.stroke()
    else:
        cr.arc(4, hy + 18, 6, 0, math.pi); cr.stroke(); cr.arc(16, hy + 18, 6, 0, math.pi); cr.stroke()
    for s in (-1, 1):
        for k in (-1, 1):
            cr.move_to(10 + s * 24, hy + 12 + k * 4); cr.line_to(10 + s * 58, hy + 8 + k * 10); cr.stroke()
    cr.restore()


def gift_box(cr, x, y, s=1.0, rot=0.0, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.set_source_rgba(*hexc("#3a6fe0", alpha)); cr.rectangle(-135, -150, 270, 150); cr.fill()
    cr.set_source_rgba(*hexc("#2e58b8", alpha)); cr.rectangle(-150, -175, 300, 40); cr.fill()
    cr.set_source_rgba(*hexc("#f4c542", alpha)); cr.rectangle(-18, -175, 36, 175); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.5 * alpha)
    for k in range(5):
        P.star(cr, -100 + k * 50, -70 + 30 * (k % 2), 10); cr.fill()
    cr.restore()


def pill(cr, x, y, w, h, fill, alpha=0.92):
    P.rrect(cr, x - w / 2, y - h / 2, w, h, h / 2); cr.set_source_rgba(*hexc(fill, alpha)); cr.fill()


def xmark(cr, x, y, s, alpha):
    cr.set_source_rgba(*hexc("#ff3b3b", alpha)); cr.set_line_width(12 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - 22 * s, y - 22 * s); cr.line_to(x + 22 * s, y + 22 * s)
    cr.move_to(x + 22 * s, y - 22 * s); cr.line_to(x - 22 * s, y + 22 * s); cr.stroke()


# ---------------------------------------------------------------- frame
CAPS = [(0.0, 2.6, None), (1.1, 2.5, "fancy hat unlocked"), (3.5, 4.8, "ribbon trap!"),
        (6.2, 7.0, "now... THE MOUNTAIN"), (13.4, 15.9, "Mochi has an idea..."), (20.95, 21.9, "*burp*")]
TRIES = [(6.95, "TRY 1"), (8.45, "TRY 2"), (16.0, "TRY 3")]
FAILS = [(7.6, 6.95), (12.3, 8.45)]


def frame(cr, t):
    sh = 0.0
    for tb in (7.25, 11.6, 17.0):
        if tb <= t < tb + 0.3:
            sh = 10 * (1 - (t - tb) / 0.3)
    flash = max(0, 1 - abs(t - 20.95) / 0.3) if t > 20.6 else 0
    cr.save(); cr.translate(sh * math.sin(t * 80), sh * math.cos(t * 67))
    cr.translate(500, 1068); cr.scale(1.3, 1.3); cr.translate(-500, -1068)   # camera zoom
    background(cr, t, flash)
    x = robot_x(t); d = robot_dir(t); sc = robot_scale(t)
    # mountain (back layer)
    shiver = 6 * math.sin(t * 50) if 9.3 < t < 10.3 else 0
    wob = 1 + (0.04 * math.sin(t * 30) if 7.2 < t < 7.6 else 0)
    for m in MOUNT:
        if t < m["te"]:
            paper_blob(cr, m["x"] + shiver * (BASE - m["y"]) / 300, BASE - (BASE - m["y"]) * wob, m["r"], m["col"], m["rot"], m["seed"])
        elif t < m["te"] + 0.4:
            k = (t - m["te"]) / 0.4
            tx, ty = x + 90, BASE - 40
            ang = k * 5
            px = lerp(m["x"], tx, k * k) + 60 * (1 - k) * math.sin(ang)
            py = lerp(m["y"], ty, k * k) + 40 * (1 - k) * math.cos(ang)
            paper_blob(cr, px, py, m["r"], m["col"], m["rot"] + ang, m["seed"], sc=1 - 0.8 * k)
    # floor pieces
    for p in PIECES:
        if t < p["te"]:
            paper_blob(cr, p["x"], p["y"], p["r"], p["col"], p["rot"], p["seed"])
        elif t < p["te"] + 0.25:
            k = (t - p["te"]) / 0.25
            fx = x + d * 80
            paper_blob(cr, lerp(p["x"], fx, k), lerp(p["y"], BASE - 30, k), p["r"], p["col"], p["rot"] + k * 4, p["seed"], sc=1 - 0.85 * k)
    if t < BOW_T:
        draw_bow(cr, BOW["x"], BOW["y"], 1.0)
    elif t < BOW_T + 0.3:
        k = (t - BOW_T) / 0.3
        draw_bow(cr, lerp(BOW["x"], x, k), lerp(BOW["y"], BASE - 80, k) - 60 * math.sin(math.pi * k), 1 - 0.2 * k)
    # ribbon on floor
    if t < 3.45:
        cr.set_source_rgba(*hexc("#f4c542")); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(RIBBON_X - 70, BASE + 30)
        for k in range(8):
            cr.line_to(RIBBON_X - 70 + k * 20, BASE + 30 + 12 * math.sin(k * 1.3))
        cr.stroke()
    # robot state
    eyes = "happy"
    if 3.5 < t < 5.0: eyes = "dizzy"
    if 7.25 < t < 8.4: eyes = "x"
    if 8.4 <= t < 9.3 or 15.4 < t < 17.0: eyes = "angry"
    if 12.3 < t < 13.4: eyes = "dizzy"
    if 17.0 <= t < 20.6: eyes = "angry"
    if 20.3 <= t < 20.95: eyes = "full"
    if t >= 20.95: eyes = "joy"
    glow = clamp((t - 15.9) / 0.6) * (1 if t < 20.4 else max(0, 1 - (t - 20.4) / 0.4))
    squash = abs(math.cos(robot_spin(t))) * 0.75 + 0.25 if robot_spin(t) else 1.0
    in_box = 9.3 <= t < 12.3
    in_mtn = 9.3 <= t < 10.3
    has_bow = t >= BOW_T + 0.3
    # cat placement
    cat_mood = "calm"; cat_x, cat_y, cat_d, rider = 545, 960, -1, False
    if 6.2 < t < 13.4: cat_mood = "wide"
    if 11.6 < t < 12.4:
        cat_mood = "startled"; cat_y = 960 - 120 * math.sin(math.pi * (t - 11.6) / 0.8)
    if 13.4 <= t < 14.2:
        k = (t - 13.4) / 0.8; cat_x = lerp(545, 200, k); cat_y = lerp(960, BASE + 30, k) - 220 * math.sin(math.pi * k); cat_mood = "smug"
    elif 14.2 <= t < 15.2:
        cat_x = keys(t, [(14.2, 200), (14.9, 220)]); cat_y = BASE + 30; cat_d = 1; cat_mood = "smug"
    elif 15.2 <= t < 15.7:
        k = (t - 15.2) / 0.5; cat_x = lerp(220, x, k); cat_y = lerp(BASE + 30, BASE - 70, k) - 120 * math.sin(math.pi * k); cat_d = 1; cat_mood = "smug"
    elif t >= 15.7:
        rider = True; cat_x = x - d * 10; cat_y = BASE - 58 * sc - 10; cat_d = d; cat_mood = "smug" if t < 20.9 else "calm"
        if 20.3 < t < 20.95: cat_y -= 30 * (sc - 1)
    if not rider and t < 13.4:
        cat(cr, cat_x, cat_y, t, cat_mood, cat_d, 0.9)
    if not in_box:
        robot(cr, x, t, d, sc, eyes, glow, bow=has_bow, squash=squash)
    elif t >= 10.3:
        robot(cr, x, t, d, 1.0, eyes, 0, hidden_body=True)
        zig = 10 * math.sin(t * 18)
        gift_box(cr, x, BASE + 4 + abs(zig) * 0.3, 0.95, 0.06 * math.sin(t * 14))
        for wx in (-80, 80):
            cr.set_source_rgba(*hexc("#222222")); cr.arc(x + wx, BASE - 6, 14, 0, 2 * math.pi); cr.fill()
    if 3.45 <= t < 4.6:       # ribbon wrapped around the spinning robot
        u = (t - 3.45) / 1.15
        cr.set_source_rgba(*hexc("#f4c542", 1 - clamp((u - 0.85) / 0.15))); cr.set_line_width(8)
        for k in range(3):
            cr.save(); cr.translate(x, BASE - 30 - k * 12); cr.scale(1, 0.28)
            cr.arc(0, 0, 125 + 8 * math.sin(t * 20 + k), 0, 2 * math.pi); cr.restore(); cr.stroke()
        if u > 0.85:
            for k in range(6):
                a_ = k * 1.05 + t
                cr.move_to(x + 120 * math.cos(a_), BASE - 40); cr.line_to(x + (120 + 200 * (u - 0.85)) * math.cos(a_) * 1.6, BASE - 40 - 300 * (u - 0.85) * math.sin(a_)); cr.stroke()
    if 12.3 <= t < 13.1:      # box flies off
        k = (t - 12.3) / 0.8
        gift_box(cr, 150 + 380 * k, BASE - 900 * k + 1300 * k * k, 0.95, k * 5, alpha=1 - k * 0.3)
    if t >= 13.4 and rider:
        cat(cr, cat_x, cat_y, t, cat_mood, cat_d, 0.75)
    elif 13.4 <= t < 15.7:
        cat(cr, cat_x, cat_y, t, cat_mood, cat_d, 0.85)
    # turbo speed lines
    if 16.3 < t < 17.2:
        cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(5)
        for k in range(6):
            yy = BASE - 20 - k * 18; ln = 120 + 40 * (k % 3)
            cr.move_to(x - 140 - (t * 900 + k * 50) % 80, yy); cr.line_to(x - 140 - ln, yy); cr.stroke()
    # vortex swirl
    if 17.0 < t < 20.4:
        cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(4)
        for k in range(3):
            cr.new_path()
            for s in range(40):
                a = s * 0.25 + t * 9 + k * 2.1; rr = 260 - s * 6
                px, py = 770 + rr * math.cos(a), BASE - 150 + rr * 0.55 * math.sin(a)
                (cr.move_to if s == 0 else cr.line_to)(px, py)
            cr.stroke()
    # burp confetti
    if 20.95 <= t < 21.9:
        k = (t - 20.95) / 0.95
        paper_blob(cr, x + 60 + 160 * k, BASE - 120 - 220 * k + 300 * k * k, 12, "#ff7eb6", 0, 7, sc=1)
    # sparkles on clean floor
    if t > 20.95:
        rs = np.random.RandomState(5)
        for k in range(16):
            sx, sy, ph = rs.uniform(80, 920), rs.uniform(1250, 1480), rs.uniform(0, 6)
            a = max(0, math.sin(t * 5 + ph))
            cr.set_source_rgba(1, 1, 0.85, a); P.star(cr, sx, sy, 14 * a + 2, 4, 0.3); cr.fill()
    cr.restore()

    # ---------------- HUD (not shaken)
    m = mess(t)
    if t < 20.95:
        text(cr, "Can the tiny robot clean up", CX, 175, 58, "#ffffff", outline=9, outline_color="#0b2228", maxw=880)
        text(cr, "ALL the wrapping paper?", CX, 245, 66, "#ffd34d", outline=9, outline_color="#0b2228", maxw=880)
    else:
        k = ease_back(clamp((t - 20.95) / 0.4))
        text(cr, "SPOTLESS!", CX, 215, 120 * k + 1, "#7dff7a", outline=12, outline_color="#0b2228")
    # mess meter
    bx, by, bw, bh = 110, 335, 780, 56
    pill(cr, CX, by + bh / 2, bw + 16, bh + 16, "#0b2228", 0.85)
    col = (1, 0.25 + 0.75 * (1 - m), 0.25)
    fillw = max(bh, bw * m)
    if m <= 0.001:
        col = hexc("#7dff7a")[:3]; fillw = bw * ease_out(clamp((t - 20.3) / 0.6))
    cr.set_source_rgba(*col, 1); P.rrect(cr, bx, by, max(bh, fillw), bh, bh / 2); cr.fill()
    text(cr, f"MESS {int(round(m * 100))}%", CX, by + bh / 2 + 1, 40, "#ffffff", outline=6, outline_color="#0b2228")
    # captions (centre band, above the action)
    for t0, t1, s in CAPS:
        if s and t0 <= t < t1:
            a = clamp((t - t0) / 0.15) * clamp((t1 - t) / 0.2)
            text(cr, s, CX, 1000 if s != "*burp*" else 1150, 54, "#ffffff", outline=9, outline_color="#0b2228", alpha=a, maxw=860)
    # try labels
    for t0, s in TRIES:
        t1 = min([t0 + 1.4] + [tf for tf, _ in FAILS if tf > t0])
        if t0 <= t < t1:
            k = ease_back(clamp((t - t0) / 0.25)); a = clamp((t1 - t) / 0.15)
            pill(cr, CX, 1060, 300 * k + 1, 96 * k + 1, "#ff6b4a" if s != "TRY 3" else "#2bb3ff", a * 0.95)
            text(cr, s, CX, 1061, 64 * k + 1, "#ffffff", alpha=a)
    for tf, tt in FAILS:
        if tf <= t < tf + 1.0:
            a = clamp((tf + 1.0 - t) / 0.3); k = ease_back(clamp((t - tf) / 0.2))
            pill(cr, CX, 1060, 300, 96, "#5a1f1f", a * 0.95)
            text(cr, "NOPE", CX - 30, 1061, 60, "#ffffff", alpha=a)
            xmark(cr, CX + 90, 1060, 0.9 * k, a)
    if t > 22.3:
        a = clamp((t - 22.3) / 0.25)
        text(cr, "Rate Zoomy's cleaning 1-10", CX, 1000, 54, "#ffffff", outline=9, outline_color="#0b2228", alpha=a)


# ---------------------------------------------------------------- audio
def vac_hum(dur, base=1.0, rise=0.0, vol=0.08):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 118 * (base + rise * tt / dur)
    w = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    nz = np.convolve(np.random.RandomState(2).randn(n), np.ones(6) / 6, "same")
    env = np.minimum(1, tt / 0.1) * np.minimum(1, (dur - tt) / 0.1)
    return (w * 0.5 + nz * 0.6) * env * vol


def boing(vol=0.4):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    f = 180 + 220 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 5) + 80 * tt
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4) * vol


def meow(vol=0.3, up=1.0):
    n = int(0.45 * SR); tt = np.arange(n) / SR
    f = (520 + 380 * np.sin(np.pi * tt / 0.45)) * up
    ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
    return w * np.sin(np.pi * tt / 0.45) ** 1.5 * vol


def burp(vol=0.5):
    n = int(0.55 * SR); tt = np.arange(n) / SR
    f = 110 - 40 * tt
    ph = 2 * np.pi * np.cumsum(f) / SR
    w = (np.sign(np.sin(ph)) * 0.4 + np.sin(ph)) * (1 + 0.5 * np.sin(2 * np.pi * 28 * tt))
    return w * np.sin(np.pi * tt / 0.55) * vol


def build_audio():
    tr = P.Track(DUR)
    ch = [[261.63, 329.63, 392.0], [293.66, 349.23, 440.0], [220.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
    tr.music(bpm=124, chords=ch, start=0, end=16.0, vol=0.075)
    tr.music(bpm=124, chords=ch, start=21.0, end=DUR, vol=0.085)
    # vacuum hum segments
    tr.add(0, vac_hum(6.3)); tr.add(6.9, vac_hum(1.0, 1.1)); tr.add(8.4, vac_hum(4.0, 1.0, 0.1))
    tr.add(12.9, vac_hum(0.6, 0.9)); tr.add(16.0, vac_hum(4.4, 1.2, 1.4, 0.11)); tr.add(21.2, vac_hum(2.6, 1.0))
    rs = np.random.RandomState(1)
    for p in PIECES:
        tr.add(p["te"] + 0.2, P.pop(0.18) * 1.0)
    tr.add(BOW_T + 0.25, P.bell(1568, 0.6, 0.18)); tr.add(BOW_T + 0.3, P.bell(2093, 0.5, 0.12))
    # ribbon spin
    tr.add(3.5, P.whoosh(1.0, 0.25))
    for k in range(4):
        tr.add(3.55 + k * 0.25, P.tone(700 + 120 * k, 0.12, 0.08, 0.005, 0.08, "tri"))
    # mountain intro sting
    tr.add(6.2, P.tone(98, 0.9, 0.25, 0.01, 0.6, "saw")); tr.add(6.2, P.tone(146.8, 0.9, 0.12, 0.01, 0.6, "saw"))
    # try 1
    tr.add(7.25, boing(0.45)); tr.add(7.35, P.buzz(0.18)); tr.add(7.4, meow(0.12, 1.2))
    # try 2: rev, charge, rustle, bonk
    tr.add(8.4, vac_hum(0.5, 1.0, 1.0, 0.12)); tr.add(9.3, P.whoosh(0.5, 0.3))
    for k in range(10):
        tr.add(9.3 + k * 0.1, P.noise(0.08, 0.12, 0.03))
    tr.add(11.6, P.kick(0.8)); tr.add(11.62, P.noise(0.15, 0.25, 0.05)); tr.add(11.65, meow(0.28, 1.4))
    tr.add(12.3, P.whoosh(0.5, 0.25)); tr.add(12.35, P.buzz(0.15))
    # cat idea
    tr.add(13.5, meow(0.22, 1.0)); tr.add(15.0, P.tone(880, 0.08, 0.12, 0.002, 0.05, "sine"))
    tr.add(15.6, P.pop(0.25))
    # try 3: riser + turbo + vortex
    n = int(1.4 * SR); tt = np.arange(n) / SR
    tr.add(15.6, np.sin(2 * np.pi * np.cumsum(200 + 900 * (tt / 1.4) ** 2) / SR) * (tt / 1.4) * 0.12)
    tr.add(17.0, P.kick(0.7)); tr.add(17.0, P.whoosh(3.3, 0.35))
    for m in MOUNT:
        tr.add(m["te"] + 0.3, P.pop(0.12) * 1.0)
    for k in range(8):
        tr.add(17.0 + k * 0.42, P.tone(392 * 2 ** (k / 6), 0.3, 0.07, 0.005, 0.2, "tri"))
    tr.add(20.95, burp(0.5))
    tr.add(21.0, P.chime_up(0.35)); tr.add(21.05, P.kick(0.6))
    for k, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        tr.add(21.1 + 0.1 * k, P.tone(f, 0.8, 0.14, 0.005, 0.5, "tri"))
    tr.add(21.6, meow(0.2, 0.9))
    return tr


if __name__ == "__main__":
    if sys.argv[1] == "-":
        import os
        os.makedirs(sys.argv[2], exist_ok=True)
        for t in [float(v) for v in sys.argv[3].split(",")]:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); frame(cr, t)
            cr.set_source_rgba(1, 0, 1, 0.12); cr.rectangle(0, 1536, W, H - 1536); cr.fill()
            cr.rectangle(950, 0, W - 950, 1536); cr.fill()
            s.write_to_png(f"{sys.argv[2]}/r_{t:05.2f}.png")
        sys.exit()
    P.render(frame, DUR, build_audio(), sys.argv[1])
