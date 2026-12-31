"""Poińt Physics #15: 8 numbered glass marbles race down a wooden marble run. A red laser CUT line
waits in each section: the last marble past it is OUT. 8 -> 2, then a photo finish.
Look: toy maple-wood marble run on a deep navy pegboard, brass studs, red-lacquer spinners, mushroom
bumpers, glossy glass marbles with swirls; TeX Gyre Heros Cn headlines + Bitter numbers.
usage: python3 marble_cut.py <sim.bin> <course.txt> <events.txt> out.mp4
       python3 marble_cut.py <sim.bin> <course.txt> <events.txt> stills prefix t1,t2,...
sim:   marble_cut <bin> 35 <course> <events> 2.2,4.6,7.0,9.4,11.8,14.2 17.6
"""
import sys, math
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, text, rrect, clamp, ease_out, ease_back

HEAD, NUM = "TeX Gyre Heros Cn", "Bitter"
OX = 40            # world x 0 -> screen x 40 (course 900 wide)
VIEW_TOP = 360     # screen y where the world view starts being unobstructed (HUD above)
RAD = 25

COLS = ["#ff3b3b", "#ff8a1f", "#ffd21f", "#5fe02a", "#18d6c4", "#2f7bff", "#a259ff", "#ff4fae"]
NAMES = ["RED", "ORANGE", "YELLOW", "LIME", "TEAL", "BLUE", "PURPLE", "PINK"]

SIM, COURSE, EVF = sys.argv[1], sys.argv[2], sys.argv[3]
A = np.fromfile(SIM, dtype=np.float32).reshape(-1, 8, 4)
NF = len(A)
segs, cirs, rots, lines, FIN = [], [], [], [], None
for ln in open(COURSE):
    p = ln.split()
    if p[0] == "S": segs.append(tuple(map(float, p[1:6])) + (int(p[6]),))
    elif p[0] == "C": cirs.append(tuple(map(float, p[1:4])) + (int(p[4]),))
    elif p[0] == "R": rots.append(tuple(map(float, p[1:6])))
    elif p[0] == "L": lines.append(float(p[1]))
    elif p[0] == "F": FIN = float(p[1])
EV = []
for ln in open(EVF):
    p = ln.split()
    EV.append((float(p[0]), p[1], int(p[2]), float(p[3]) if len(p) > 3 else 0))
CUTS = [(t, i, int(v)) for t, k, i, v in EV if k == "X"]          # (time, marble, alive after)
FINEV = [(t, i, int(v)) for t, k, i, v in EV if k == "F"][0]       # (time, winner, loser)
TF, WIN, LOSE = FINEV

# ------------------------------------------------------------------ time map (slow-mo at the finish)
SLOW0, SLOWK, SLOWLEN = TF - 0.45, 0.25, 1.9      # sim seconds before finish where slow-mo starts
HOLD = 2.2
DUR = SLOW0 + SLOWLEN + HOLD
def sim_t(t):
    if t < SLOW0: return t
    if t < SLOW0 + SLOWLEN: return SLOW0 + (t - SLOW0) * SLOWK
    return SLOW0 + SLOWLEN * SLOWK
T_WIN_VIDEO = SLOW0 + (TF - SLOW0) / SLOWK          # video time when the winner crosses

def state(ts):
    f = ts * FPS; i0 = int(min(NF - 2, max(0, math.floor(f)))); u = f - i0
    st = A[i0] * (1 - u) + A[i0 + 1] * u
    st[:, 3] = np.maximum(A[i0, :, 3], A[i0 + 1, :, 3])
    return st, A[i0]

def alive_at(ts, i, st):
    o = float(st[i, 3])
    return o == 0 or o > ts

# ------------------------------------------------------------------ camera (precomputed per sim frame)
CAM = np.zeros(NF)
cy = None
for f in range(NF):
    ts = f / FPS
    al = [i for i in range(8) if A[f, i, 3] == 0 or A[f, i, 3] > ts]
    ys = [A[f, i, 1] for i in al]
    lo, hi = min(ys), max(ys)
    tgt = lo - 500                        # keep the back of the pack (where the cut happens) in view
    if hi - tgt > 1760: tgt = hi - 1760   # ...but never lose the leader
    if ts > TF - 1.2: tgt = (lo + hi) / 2 - 800
    cy = tgt if cy is None else cy + (tgt - cy) * 0.12
    CAM[f] = cy
def cam(ts):
    f = ts * FPS; i0 = int(min(NF - 2, max(0, math.floor(f)))); u = f - i0
    return CAM[i0] * (1 - u) + CAM[i0 + 1] * u

# ------------------------------------------------------------------ static art
rng = np.random.RandomState(5)
GRAIN = [(rng.rand(), rng.rand() * 0.6 + 0.2) for _ in range(5)]

def wood(cr, x1, y1, x2, y2, th):
    """a maple plank from (x1,y1) to (x2,y2), thickness 2*th (screen coords)"""
    L = math.hypot(x2 - x1, y2 - y1); a = math.atan2(y2 - y1, x2 - x1)
    cr.save(); cr.translate(x1, y1); cr.rotate(a)
    t2 = th + 7
    cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, -6, -t2 + 9, L + 12, 2 * t2, t2); cr.fill()
    g = cairo.LinearGradient(0, -t2, 0, t2)
    g.add_color_stop_rgba(0, *hexc("#f6cf8e")); g.add_color_stop_rgba(0.45, *hexc("#e3a65a"))
    g.add_color_stop_rgba(1, *hexc("#a8672c"))
    rrect(cr, -6, -t2, L + 12, 2 * t2, t2); cr.set_source(g); cr.fill()
    cr.set_line_width(1.6); cr.set_source_rgba(0.55, 0.3, 0.1, 0.35)
    for gx, gy in GRAIN:
        cr.move_to(-2, (gy - 0.5) * 2 * t2 * 0.8)
        cr.curve_to(L * 0.3, (gy - 0.5) * t2 + 3, L * 0.6, (gy - 0.45) * t2 * 1.4, L + 4, (gy - 0.5) * t2 * 1.4)
        cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(2)
    cr.move_to(t2 * 0.6, -t2 + 3); cr.line_to(L - t2 * 0.6, -t2 + 3); cr.stroke()
    cr.restore()

def make_board_tile():
    """navy pegboard tile, 900 x 400 world px, tiles vertically"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 400)
    cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 1080, 0)
    g.add_color_stop_rgba(0, *hexc("#0d1838")); g.add_color_stop_rgba(0.5, *hexc("#16265a"))
    g.add_color_stop_rgba(1, *hexc("#0d1838"))
    cr.set_source(g); cr.paint()
    for yy in range(25, 400, 50):
        for xx in range(15 + (yy // 50 % 2) * 25, 1080, 50):
            cr.set_source_rgba(0.02, 0.04, 0.12, 0.85); cr.arc(xx, yy, 5.5, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.05); cr.arc(xx + 1, yy + 1.5, 5.5, 0, math.pi); cr.stroke()
    return s
BOARD = make_board_tile()

def make_peg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 48, 48); cr = cairo.Context(s)
    cr.set_source_rgba(0, 0, 0, 0.4); cr.arc(26, 29, 13, 0, 2 * math.pi); cr.fill()
    g = cairo.RadialGradient(19, 18, 2, 24, 24, 14)
    g.add_color_stop_rgba(0, *hexc("#fff4c4")); g.add_color_stop_rgba(0.4, *hexc("#e8b64a"))
    g.add_color_stop_rgba(1, *hexc("#8a5a14"))
    cr.arc(24, 24, 12, 0, 2 * math.pi); cr.set_source(g); cr.fill()
    return s
PEG = make_peg()

# bumper flash times per bumper (from U events: find nearest bumper to marble at that time)
BUMPERS = [c for c in cirs if c[3] == 1]
BUMP_T = {k: [] for k in range(len(BUMPERS))}
for t, k, i, v in EV:
    if k == "U":
        st = A[min(NF - 1, int(t * FPS))]
        x, y = st[i, 0], st[i, 1]
        j = min(range(len(BUMPERS)), key=lambda q: (BUMPERS[q][0] - x) ** 2 + (BUMPERS[q][1] - y) ** 2)
        BUMP_T[j].append(t)

def draw_course(cr, ts, c0):
    top, bot = c0 - 60, c0 + H + 60
    # board
    off = round((-c0) % 400)
    y = off - 400
    while y < H:
        cr.set_source_surface(BOARD, 0, y); cr.paint(); y += 400
    # pegs
    for x, yw, r, k in cirs:
        if k == 0 and top < yw < bot:
            cr.set_source_surface(PEG, OX + x - 24, yw - c0 - 24); cr.paint()
    # bumpers
    for j, (x, yw, r, k) in enumerate(BUMPERS):
        if not (top - 100 < yw < bot + 100): continue
        sx, sy = OX + x, yw - c0
        fl = 0.0
        for tb in BUMP_T[j]:
            if 0 <= ts - tb < 0.35: fl = max(fl, 1 - (ts - tb) / 0.35)
        rr = r * (1 + 0.12 * fl)
        cr.set_source_rgba(0, 0, 0, 0.4); cr.arc(sx + 4, sy + 8, rr + 4, 0, 2 * math.pi); cr.fill()
        g = cairo.RadialGradient(sx - rr * 0.3, sy - rr * 0.3, 2, sx, sy, rr)
        g.add_color_stop_rgba(0, *hexc("#fff0f6")); g.add_color_stop_rgba(0.35, *hexc("#ff5fa8"))
        g.add_color_stop_rgba(1, *hexc("#9b1050"))
        cr.arc(sx, sy, rr, 0, 2 * math.pi); cr.set_source(g); cr.fill()
        cr.set_line_width(6); cr.set_source_rgba(1, 0.95, 0.6, 0.6 + 0.4 * fl)
        cr.arc(sx, sy, rr * 0.62, 0, 2 * math.pi); cr.stroke()
        if fl > 0:
            cr.set_source_rgba(1, 0.9, 0.5, 0.5 * fl); cr.set_line_width(5)
            cr.arc(sx, sy, rr + 18 * (1 - fl) + 6, 0, 2 * math.pi); cr.stroke()
    # planks
    for x1, y1, x2, y2, th, k in segs:
        if max(y1, y2) < top or min(y1, y2) > bot: continue
        wood(cr, OX + x1, y1 - c0, OX + x2, y2 - c0, th)
    # spinners
    for cx, cyw, hl, om, ph in rots:
        if not (top - 200 < cyw < bot + 200): continue
        a = ph + om * ts
        sx, sy = OX + cx, cyw - c0
        cr.save(); cr.translate(sx, sy); cr.rotate(a)
        cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, -hl - 12, -12 + 8, 2 * hl + 24, 24, 12); cr.fill()
        g = cairo.LinearGradient(0, -12, 0, 12)
        g.add_color_stop_rgba(0, *hexc("#ff7a6b")); g.add_color_stop_rgba(0.5, *hexc("#e0261b"))
        g.add_color_stop_rgba(1, *hexc("#8a0f0a"))
        rrect(cr, -hl - 12, -12, 2 * hl + 24, 24, 12); cr.set_source(g); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(2.5); cr.move_to(-hl, -7); cr.line_to(hl, -7); cr.stroke()
        cr.restore()
        g = cairo.RadialGradient(sx - 5, sy - 5, 1, sx, sy, 17)
        g.add_color_stop_rgba(0, *hexc("#fff4c4")); g.add_color_stop_rgba(1, *hexc("#9a6a1c"))
        cr.arc(sx, sy, 17, 0, 2 * math.pi); cr.set_source(g); cr.fill()
    # side rails
    for x in (OX - 14, OX + 900 + 14):
        g = cairo.LinearGradient(x - 14, 0, x + 14, 0)
        g.add_color_stop_rgba(0, *hexc("#a8672c")); g.add_color_stop_rgba(0.5, *hexc("#f0c27e"))
        g.add_color_stop_rgba(1, *hexc("#8a5220"))
        cr.rectangle(x - 14, 0, 28, H); cr.set_source(g); cr.fill()

def draw_lines(cr, ts, c0):
    for k, yw in enumerate(lines):
        sy = yw - c0
        if not (-40 < sy < H + 40): continue
        tc = CUTS[k][0]
        done = ts >= tc
        flash = clamp(1 - (ts - tc) / 0.5) if done else 0
        if done and flash <= 0:
            cr.set_source_rgba(1, 1, 1, 0.22); cr.set_line_width(4); cr.set_dash([14, 14])
            cr.move_to(OX, sy); cr.line_to(OX + 900, sy); cr.stroke(); cr.set_dash([])
            continue
        puls = 0.6 + 0.4 * math.sin(ts * 14)
        cr.set_source_rgba(1, 0.1, 0.15, 0.25 * puls + 0.5 * flash); cr.set_line_width(26 + 40 * flash)
        cr.move_to(OX, sy); cr.line_to(OX + 900, sy); cr.stroke()
        cr.set_source_rgba(1, 0.35 + 0.6 * flash, 0.35 + 0.6 * flash, 1); cr.set_line_width(6)
        cr.move_to(OX, sy); cr.line_to(OX + 900, sy); cr.stroke()
        # tag
        tw = 150
        rrect(cr, OX + 12, sy - 52, tw, 40, 10); cr.set_source_rgba(*hexc("#e0161f")); cr.fill()
        pl.FONT = HEAD; text(cr, f"CUT {k + 1}", OX + 12 + tw / 2, sy - 32, 30, "#ffffff")
    if FIN is not None:
        sy = FIN - c0
        if -40 < sy < H + 40:
            sq = 30
            for r in range(2):
                for c in range(int(900 / sq)):
                    cr.set_source_rgba(*(hexc("#ffffff") if (r + c) % 2 == 0 else hexc("#141414")))
                    cr.rectangle(OX + c * sq, sy - sq + r * sq, sq, sq); cr.fill()
            rrect(cr, OX + 900 - 190, sy - 92, 178, 46, 10); cr.set_source_rgba(*hexc("#ffc828")); cr.fill()
            pl.FONT = HEAD; text(cr, "FINISH", OX + 900 - 101, sy - 69, 34, "#1b1300")

def marble(cr, sx, sy, i, ang, r=RAD, grey=0.0, alpha=1.0, num=True):
    col = hexc(COLS[i])
    if grey > 0:
        gl = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]
        col = tuple(col[k] * (1 - grey) + (gl * 0.6) * grey for k in range(3)) + (1,)
    cr.save()
    cr.set_source_rgba(0, 0, 0, 0.35 * alpha); cr.arc(sx + 4, sy + 7, r, 0, 2 * math.pi); cr.fill()
    g = cairo.RadialGradient(sx - r * 0.35, sy - r * 0.4, r * 0.1, sx, sy, r * 1.05)
    lt = tuple(min(1, c * 0.5 + 0.55) for c in col[:3])
    dk = tuple(c * 0.45 for c in col[:3])
    g.add_color_stop_rgba(0, *lt, alpha); g.add_color_stop_rgba(0.55, *col[:3], alpha); g.add_color_stop_rgba(1, *dk, alpha)
    cr.arc(sx, sy, r, 0, 2 * math.pi); cr.set_source(g); cr.fill_preserve()
    cr.clip()
    # swirl (rotates with rolling)
    cr.translate(sx, sy); cr.rotate(ang)
    cr.set_source_rgba(1, 1, 1, 0.33 * alpha); cr.set_line_width(r * 0.28)
    cr.move_to(-r, -r * 0.2); cr.curve_to(-r * 0.3, -r * 0.9, r * 0.2, r * 0.6, r, -r * 0.1); cr.stroke()
    cr.set_source_rgba(*dk, 0.45 * alpha); cr.set_line_width(r * 0.18)
    cr.move_to(-r, r * 0.45); cr.curve_to(-r * 0.2, -r * 0.1, r * 0.3, r * 1.0, r, r * 0.35); cr.stroke()
    cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.75 * alpha)
    cr.save(); cr.translate(sx - r * 0.38, sy - r * 0.42); cr.scale(r * 0.3, r * 0.18)
    cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    if num:
        pl.FONT = NUM
        text(cr, str(i + 1), sx, sy + 1, r * 1.05, "#ffffff", outline=4, outline_color="#1a1020", alpha=alpha)

# ------------------------------------------------------------------ fx
def shards(cr, sx, sy, i, age):
    rr = np.random.RandomState(i * 7 + 1)
    for k in range(12):
        a = rr.rand() * 2 * math.pi; sp = 220 + rr.rand() * 380
        x = sx + math.cos(a) * sp * age; y = sy + math.sin(a) * sp * age + 900 * age * age
        s = 6 + rr.rand() * 9
        cr.save(); cr.translate(x, y); cr.rotate(a + age * 9)
        cr.set_source_rgba(*hexc(COLS[i], clamp(1 - age / 0.9))); cr.move_to(-s, -s * 0.5); cr.line_to(s, 0); cr.line_to(-s * 0.3, s * 0.7)
        cr.close_path(); cr.fill(); cr.restore()

def confetti(cr, t0, t):
    age = t - t0
    if age < 0: return
    rr = np.random.RandomState(11)
    for k in range(140):
        x0 = 500 + (rr.rand() - 0.5) * 300; vx = (rr.rand() - 0.5) * 1500; vy = -900 - rr.rand() * 900
        x = x0 + vx * age; y = 1100 + vy * age + 1300 * age * age
        a = rr.rand() * 6 + age * (4 + rr.rand() * 8)
        col = COLS[k % 8] if k % 3 else "#ffd75e"
        cr.save(); cr.translate(x, y); cr.rotate(a)
        cr.set_source_rgba(*hexc(col)); cr.rectangle(-9, -5, 18, 10); cr.fill(); cr.restore()

def pill(cr, x, y, w, h, fill, label, size, col="#ffffff", font=HEAD):
    rrect(cr, x - w / 2, y - h / 2, w, h, h / 2); cr.set_source_rgba(*hexc(fill)); cr.fill()
    pl.FONT = font; text(cr, label, x, y, size, col)

def ranks(st, ts):
    al = [i for i in range(8) if alive_at(ts, i, st)]
    al.sort(key=lambda i: -st[i, 1])
    outs = sorted([i for i in range(8) if not alive_at(ts, i, st)], key=lambda i: -st[i, 3])
    return al, outs

# lead changes in the final duel (for banners)
LEADS = []
prev = None
for f in range(NF):
    ts = f / FPS
    if ts > TF: break
    al = [i for i in range(8) if A[f, i, 3] == 0 or A[f, i, 3] > ts]
    if len(al) != 2: prev = None; continue
    ld = max(al, key=lambda i: A[f, i, 1])
    if prev is not None and ld != prev and (not LEADS or ts - LEADS[-1][0] > 0.6): LEADS.append((ts, ld))
    prev = ld

# ------------------------------------------------------------------ frame
def frame(cr, t):
    ts = sim_t(t)
    st, st0 = state(ts)
    c0 = cam(ts) - 0      # world y at screen y 0
    # shake on cuts
    shake = 0
    for tc, i, n in CUTS:
        if 0 <= ts - tc < 0.25: shake = 10 * (1 - (ts - tc) / 0.25)
    cr.save()
    if shake: cr.translate(math.sin(t * 90) * shake, math.cos(t * 77) * shake * 0.6)
    draw_course(cr, ts, c0)
    draw_lines(cr, ts, c0)
    al, outs = ranks(st, ts)
    last = al[-1] if len(al) > 2 else None
    # marbles
    for i in range(8):
        sx, sy = OX + st[i, 0], st[i, 1] - c0
        if alive_at(ts, i, st):
            if i == last and ts < TF:
                pu = 0.5 + 0.5 * math.sin(ts * 16)
                cr.set_source_rgba(1, 0.15, 0.15, 0.35 + 0.4 * pu); cr.set_line_width(7)
                cr.arc(sx, sy, RAD + 10 + 4 * pu, 0, 2 * math.pi); cr.stroke()
            marble(cr, sx, sy, i, float(st[i, 2]))
        else:
            to = float(st[i, 3]); age = ts - to
            if i == LOSE and to >= TF - 0.01:
                marble(cr, sx, sy, i, float(st[i, 2]), grey=clamp(age / 0.6))   # the runner-up stays
                continue
            if age < 0.9:
                if age < 0.12:
                    marble(cr, sx, sy, i, float(st[i, 2]), r=RAD * (1 + age * 3), grey=age / 0.12)
                shards(cr, sx, sy, i, age)
                if age < 0.3:
                    cr.set_source_rgba(1, 1, 1, 0.7 * (1 - age / 0.3)); cr.arc(sx, sy, RAD + 120 * age, 0, 2 * math.pi)
                    cr.set_line_width(6); cr.stroke()
    # "LAST" tag over the marble in danger
    if last is not None and ts < TF:
        sx, sy = OX + st[last, 0], st[last, 1] - c0
        if sy - 62 > 420:
            pill(cr, clamp(sx, 110, 860), sy - 62, 104, 38, "#e0161f", "LAST", 26)
    # leader arrow if off-screen bottom
    if al:
        ld = al[0]; sy = st[ld, 1] - c0
        if sy > 1500:
            sx = clamp(OX + st[ld, 0], 120, 860)
            marble(cr, sx, 1460, ld, 0, r=22)
            cr.set_source_rgba(1, 1, 1, 0.9); cr.move_to(sx - 16, 1494); cr.line_to(sx + 16, 1494); cr.line_to(sx, 1514); cr.close_path(); cr.fill()
            pl.FONT = HEAD; text(cr, "1ST", sx, 1420, 26, "#ffffff", outline=4, outline_color="#000000")
    cr.restore()

    # ------------------------------------------------------------ HUD
    g = cairo.LinearGradient(0, 0, 0, 400)
    g.add_color_stop_rgba(0, 0.03, 0.05, 0.14, 0.96); g.add_color_stop_rgba(0.78, 0.03, 0.05, 0.14, 0.86)
    g.add_color_stop_rgba(1, 0.03, 0.05, 0.14, 0)
    cr.rectangle(0, 0, W, 400); cr.set_source(g); cr.fill()
    n_alive = len(al)
    pl.FONT = HEAD
    if ts < TF:
        if n_alive > 2:
            text(cr, "WHICH MARBLE SURVIVES?", 495, 160, 76, "#ffffff", maxw=860)
            text(cr, "Last one past each red line is OUT", 495, 226, 40, "#ffb3b3", bold=False, maxw=860)
        else:
            text(cr, "FINAL 2: FIRST TO THE FINISH", 495, 160, 72, "#ffd75e", maxw=860)
            a_, b_ = al
            text(cr, f"#{a_ + 1} {NAMES[a_]}  vs  #{b_ + 1} {NAMES[b_]}", 495, 226, 40, "#ffffff", bold=False, maxw=860)
    else:
        text(cr, "PHOTO FINISH!", 495, 170, 84, "#ffd75e", maxw=860)
    # counter pill + standings
    cnt = n_alive if ts < TF else 1
    bump = 0
    for tc, i, n in CUTS:
        if 0 <= ts - tc < 0.4: bump = 1 - (ts - tc) / 0.4
    pw = 196 * (1 + 0.15 * bump)
    pill(cr, 160, 310, pw, 72 * (1 + 0.15 * bump), "#e0161f" if bump > 0 else "#ffffff", f"{cnt} LEFT", 46 * (1 + 0.15 * bump),
         "#ffffff" if bump > 0 else "#101830")
    order = al + outs
    for k, i in enumerate(order):
        x = 330 + k * 76; y = 310
        isout = i in outs or (ts >= TF and i == LOSE)
        marble(cr, x, y, i, 0, r=27, grey=0.85 if isout else 0, alpha=0.6 if isout else 1)
        if isout:
            cr.set_source_rgba(1, 0.2, 0.25, 0.95); cr.set_line_width(6)
            cr.move_to(x - 18, y - 18); cr.line_to(x + 18, y + 18); cr.move_to(x + 18, y - 18); cr.line_to(x - 18, y + 18); cr.stroke()
    # OUT callout
    for tc, i, n in CUTS:
        age = ts - tc
        if 0 <= age < 1.1:
            s = ease_back(clamp(age / 0.22)) * (1 - 0.15 * clamp((age - 0.8) / 0.3))
            al_ = clamp((1.1 - age) / 0.25)
            oy = clamp(float(st[i, 1]) - c0 + 260, 640, 1300)
            cr.save(); cr.translate(495, oy); cr.scale(s * 0.85, s * 0.85)
            rrect(cr, -300, -78, 600, 156, 30); cr.set_source_rgba(0.08, 0.02, 0.05, 0.82 * al_); cr.fill()
            marble(cr, -205, 0, i, 0, r=52, alpha=al_)
            pl.FONT = HEAD
            text(cr, f"#{i + 1} OUT!", 60, -6, 104, "#ff4040", alpha=al_)
            cr.restore()
    # lead change banners in the duel
    for tl, ld in LEADS:
        age = ts - tl
        if 0 <= age < 0.7 and ts < TF:
            al_ = clamp((0.7 - age) / 0.2)
            pill(cr, 495, 420, 560, 64, "#ffd75e", f"#{ld + 1} {NAMES[ld]} TAKES THE LEAD", 38, "#1b1300")
    # winner card
    if t >= T_WIN_VIDEO:
        age = t - T_WIN_VIDEO
        confetti(cr, T_WIN_VIDEO, t)
        s = ease_back(clamp(age / 0.35))
        cr.save(); cr.translate(495, 860); cr.scale(s, s)
        rrect(cr, -340, -230, 680, 460, 44); cr.set_source_rgba(0.05, 0.06, 0.16, 0.9); cr.fill()
        cr.set_line_width(6); cr.set_source_rgba(*hexc("#ffd75e")); rrect(cr, -340, -230, 680, 460, 44); cr.stroke()
        # crown
        cr.set_source_rgba(*hexc("#ffd75e"))
        cr.move_to(-70, -120); cr.line_to(-80, -185); cr.line_to(-38, -150); cr.line_to(0, -200); cr.line_to(38, -150)
        cr.line_to(80, -185); cr.line_to(70, -120); cr.close_path(); cr.fill()
        marble(cr, 0, -30, WIN, 0, r=86)
        pl.FONT = HEAD
        text(cr, f"#{WIN + 1} {NAMES[WIN]} WINS", 0, 115, 82, "#ffffff", maxw=620)
        cr.restore()
        if age > 0.6:
            a2 = clamp((age - 0.6) / 0.3)
            pl.FONT = HEAD
            text(cr, "Did your pick make it?", 495, 1200, 56, "#ffd75e", alpha=a2, outline=6, outline_color="#0a0f25")

# ------------------------------------------------------------------ audio
def ping(f, vol, d=0.12):
    n = int(0.3 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 40)) * np.exp(-tt / d) * vol
def knock(vol, f=220):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    body = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 45)
    clk = np.random.RandomState(3).randn(n) * np.exp(-tt * 300) * 0.5
    return (body + clk) * vol
def glass(vol):
    n = int(0.15 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 3100 * tt) + 0.6 * np.sin(2 * np.pi * 4700 * tt)) * np.exp(-tt * 60) * vol
def boing(vol):
    n = int(0.35 * SR); tt = np.arange(n) / SR
    f = 180 + 260 * np.exp(-tt * 9) + 25 * np.sin(2 * np.pi * 14 * tt)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 8) * vol
def shatter(vol):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    w = np.random.RandomState(9).randn(n); w = np.diff(np.concatenate([[0], w]))
    out = w * np.exp(-tt * 9) * vol
    for k, f in enumerate([2900, 3700, 4400, 5200, 6100]):
        o = int(k * 0.035 * SR)
        s = np.sin(2 * np.pi * f * tt[:n - o]) * np.exp(-tt[:n - o] * 25) * vol * 0.5
        out[o:] += s
    return out
def downbuzz(vol):
    n = int(0.45 * SR); tt = np.arange(n) / SR
    f = 330 - 180 * tt / 0.45
    w = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    return w * np.minimum(1, tt / 0.01) * np.exp(-tt * 3) * vol
def riser(dur, vol):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 200 * (4 ** (tt / dur))
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.random.RandomState(4).randn(n) * 0.25 * (tt / dur)
    return w * (tt / dur) ** 2 * vol

def audio():
    tr = pl.Track(DUR)
    beatT = 60 / 132
    # music bed: driving minor groove up to the finish, then a major hit
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]]
    tr.music(bpm=132, chords=chords, start=0.0, end=SLOW0, vol=0.075, drums=True, bells=False)
    # hats get busier from 8 s
    t = 8.0
    while t < SLOW0:
        tr.add(t, pl.noise(0.03, 0.05, 0.012)); t += beatT / 4
    # heartbeat in slow-mo
    t = SLOW0
    while t < T_WIN_VIDEO:
        tr.add(t, pl.kick(0.5)); tr.add(t + 0.22, pl.kick(0.32)); t += 0.75
    tr.add(SLOW0 - 3.2, riser(3.2 + (T_WIN_VIDEO - SLOW0) * 0.6, 0.18))
    # collisions (in video time)
    def vt(ts):
        if ts < SLOW0: return ts
        return SLOW0 + (ts - SLOW0) / SLOWK
    lastp = -1
    pent = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.5]
    for ts, k, i, v in EV:
        if ts > TF + 0.5: break
        tv = vt(ts)
        if tv > DUR: break
        if k == "G":
            if ts - lastp < 0.018: continue
            lastp = ts
            tr.add(tv, ping(pent[i] * (1 + 0.0 * (v > 400)), min(0.14, 0.03 + v / 6000)))
        elif k in "WP": tr.add(tv, knock(min(0.22, 0.04 + v / 4000), 180 if k == "W" else 240))
        elif k == "R": tr.add(tv, knock(min(0.24, 0.06 + v / 4000), 320))
        elif k == "B": tr.add(tv, glass(min(0.16, 0.04 + v / 5000)))
        elif k == "U": tr.add(tv, boing(0.22))
        elif k == "X":
            tr.add(tv, shatter(0.32)); tr.add(tv + 0.02, downbuzz(0.2)); tr.add(tv, pl.kick(0.7))
        elif k == "F": pass
    # finish: crowd-ish roar + fanfare
    tw = T_WIN_VIDEO
    tr.add(tw, pl.kick(0.9)); tr.add(tw, shatter(0.12))
    for k2, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        tr.add(tw + 0.08 * k2, pl.tone(f, 1.6, 0.13, 0.01, 0.9, "tri"))
    tr.add(tw + 0.35, pl.tone(261.63, 1.8, 0.12, 0.02, 1.2, "tri")); tr.add(tw + 0.35, pl.tone(329.63, 1.8, 0.1, 0.02, 1.2, "tri"))
    n = int(2.2 * SR); tt = np.arange(n) / SR
    roar = np.convolve(np.random.RandomState(2).randn(n), np.ones(30) / 30, mode="same") * np.minimum(1, tt / 0.15) * np.exp(-tt / 1.4) * 0.5
    tr.add(tw, roar)
    for k2 in range(18):
        tr.add(tw + 0.1 + k2 * 0.09 + 0.03 * math.sin(k2), pl.noise(0.04, 0.09, 0.015))
    tr.add(tw + 0.5, pl.chime_up(0.16))
    return tr

if __name__ == "__main__":
    if sys.argv[4] == "stills":
        pre = sys.argv[5]
        for tt in sys.argv[6].split(","):
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); frame(cr, float(tt))
            cr.set_source_rgba(1, 0, 1, 0.12); cr.rectangle(0, 1536, W, H - 1536); cr.fill(); cr.rectangle(950, 0, W - 950, 1536); cr.fill()
            s.write_to_png(f"{pre}_{tt}.png")
        print("dur", DUR, "win video t", T_WIN_VIDEO, "cuts", [round(c[0], 2) for c in CUTS], "winner", WIN + 1)
    else:
        pl.render(frame, DUR, audio(), sys.argv[4])
