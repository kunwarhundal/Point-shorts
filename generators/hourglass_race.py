"""Poińt Physics #17: three hourglasses, the same 240 marbles, the same hole. Only the thing above the
hole differs: A nothing, B a blocker peg, C a slow spinner. The table gets a knock every 2.5 s.
Which empties first? (Result straight from the deterministic sim in hourglass_race.c.)
Look: 70s science-lab poster: cream wall with an orange/mustard/brown sunburst, walnut table and caps,
brass posts, clear glass, candy marbles (tangerine / teal / magenta); Lora Bold headline + Liberation
Sans Narrow numbers.
usage: python3 hourglass_race.py <sim.bin> <events.txt> out.mp4
       python3 hourglass_race.py <sim.bin> <events.txt> stills prefix t1,t2,...
sim:   hourglass_race <bin> <events> 240 1 1500 24.5 17 2.5 250 75 1.8
"""
import sys, math
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, text, rrect, clamp, ease_out, ease_back

HEAD, NUM = "Lora", "Liberation Sans Narrow"
N, NG = 240, 3
CXS = [200, 500, 800]
TOP, NECK, NECKLEN, BOT, HW, NH = 430.0, 930.0, 14.0, 1440.0, 122.0, 17.0
PEG_Y, PEG_R, SPIN_Y, SPIN_L, SPIN_W = NECK - 75, 15.0, NECK - 62, 34.0, 1.8
COL = ["#ff7a1a", "#12b3a6", "#e0338a"]
DARK = ["#a8400a", "#07665e", "#8a1350"]
LET = ["A", "B", "C"]
WHAT = ["NOTHING", "BLOCKER", "SPINNER"]
BROWN, CREAM = "#3a1d0e", "#fff3dc"

A = np.fromfile(sys.argv[1], dtype=np.float32).reshape(-1, NG * N * 3 + 1)
POS = A[:, :NG * N * 3].reshape(-1, NG, N, 3)
ANG = A[:, -1]
NF = len(A)
EV = [l.split() for l in open(sys.argv[2])]
PASS = [[] for _ in range(NG)]
KNOCKS = []
for e in EV:
    if e[2] == "P": PASS[int(e[1])].append(float(e[0]))
    elif e[2] == "K": KNOCKS.append(float(e[0]))
PASS = [np.array(p) for p in PASS]
EMPTY = [p[-1] if len(p) == N else 1e9 for p in PASS]
WIN = int(np.argmin(EMPTY)); ORDER = list(np.argsort(EMPTY))
SECOND = ORDER[1]

# ------------------------------------------------------------------ time map
T0 = 0.3                                  # sim already running on frame 0
SLOW0 = EMPTY[WIN] - 0.35                 # slow-mo around the finish
SLOWK = 0.35
SLOW1 = max(EMPTY[SECOND], EMPTY[WIN]) + 0.08
VS0 = SLOW0 - T0
VS1 = VS0 + (SLOW1 - SLOW0) / SLOWK
CLOSE = 1.6
def sim_t(t):
    if t < VS0: return t + T0
    if t < VS1: return SLOW0 + (t - VS0) * SLOWK
    return SLOW1 + (t - VS1)
def vid_t(s):
    if s < SLOW0: return s - T0
    if s < SLOW1: return VS0 + (s - SLOW0) / SLOWK
    return VS1 + (s - SLOW1)
T_WIN = vid_t(EMPTY[WIN]); T_SEC = vid_t(EMPTY[SECOND])
DUR = round(VS1 + 0.25 + CLOSE, 2)
MARGIN = EMPTY[SECOND] - EMPTY[WIN]

def remaining(g, s): return N - int(np.searchsorted(PASS[g], s, side="right"))
def last_pass(g, s):
    k = int(np.searchsorted(PASS[g], s, side="right"))
    return PASS[g][k - 1] if k > 0 else 0.0

# ------------------------------------------------------------------ story beats from the sim
JAM_T = 0.8
def beats():
    out = []
    lead, jam = None, [False] * NG
    s = 0.2
    while s < EMPTY[WIN]:
        rem = [remaining(g, s) for g in range(NG)]
        best = min(rem)
        leaders = [g for g in range(NG) if rem[g] == best]
        if lead is None: lead = leaders[0]
        elif lead not in leaders and len(leaders) == 1:
            lead = leaders[0]; out.append((s, f"{LET[lead]} TAKES THE LEAD!", COL[lead], "lead"))
        for g in range(NG):
            j = (s - last_pass(g, s) > JAM_T) and rem[g] > 0
            if j and not jam[g]: out.append((s, f"{LET[g]} IS JAMMED!", "#d62828", "jam"))
            if not j and jam[g] and g != WIN and rem[g] < 235: out.append((s, f"{LET[g]} IS FLOWING AGAIN", COL[g], "free"))
            jam[g] = j
        s += 1 / 30
    return out
BEATS = beats()
# thin out: keep at most one beat per 1.2 s (priority: lead > jam > free)
KEEP = []
for b in BEATS:
    if KEEP and b[0] - KEEP[-1][0] < 1.2:
        pr = {"lead": 0, "jam": 1, "free": 2}
        if pr[b[3]] < pr[KEEP[-1][3]]: KEEP[-1] = b
        continue
    KEEP.append(b)
BEATS = KEEP
PHOTO_S = None
for s in np.arange(10, EMPTY[WIN], 1 / 30):
    r = sorted(remaining(g, s) for g in range(NG))
    if r[1] <= 12 and r[1] - r[0] <= 6: PHOTO_S = s; break

def glass_state(s):
    f = s * FPS; i0 = int(min(NF - 2, max(0, math.floor(f)))); u = min(1, max(0, f - i0))
    return POS[i0] * (1 - u) + POS[i0 + 1] * u, ANG[i0] * (1 - u) + ANG[i0 + 1] * u

# ------------------------------------------------------------------ static art
def make_bg():
    sc = pl.SCALE
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * sc), int(H * sc))
    cr = cairo.Context(s); cr.scale(sc, sc)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc("#fff0d2")); g.add_color_stop_rgba(1, *hexc("#f3cf9a"))
    cr.set_source(g); cr.paint()
    # sunburst
    ox, oy = 500, 1500
    cols = ["#f08a3c", "#f2bd4b", "#c8673a"]
    n = 28
    for i in range(n):
        a0 = math.pi + i * math.pi / n; a1 = a0 + math.pi / n * 0.55
        cr.move_to(ox, oy); cr.arc(ox, oy, 2400, a0, a1); cr.close_path()
        cr.set_source_rgba(*hexc(cols[i % 3], 0.22)); cr.fill()
    # soft centre glow
    rg = cairo.RadialGradient(500, 900, 50, 500, 900, 900)
    rg.add_color_stop_rgba(0, 1, 0.97, 0.88, 0.55); rg.add_color_stop_rgba(1, 1, 0.97, 0.88, 0)
    cr.set_source(rg); cr.paint()
    # halftone dots at the top
    for y in range(0, 300, 22):
        for x in range(0, W, 22):
            r = 3.2 * (1 - y / 300)
            if r > 0.3:
                cr.set_source_rgba(*hexc("#c8673a", 0.18)); cr.arc(x + (y // 22 % 2) * 11, y, r, 0, 2 * math.pi); cr.fill()
    return s

def wood(cr, x, y, w, h, base="#6b3a1c", seed=1):
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *hexc("#8d5129")); g.add_color_stop_rgba(0.5, *hexc(base)); g.add_color_stop_rgba(1, *hexc("#3f200c"))
    cr.set_source(g); cr.rectangle(x, y, w, h); cr.fill()
    rng = np.random.RandomState(seed)
    cr.set_line_width(1.6)
    for k in range(int(h / 7)):
        yy = y + 4 + k * 7 + rng.rand() * 3
        cr.set_source_rgba(0.2, 0.08, 0.02, 0.25)
        cr.move_to(x, yy)
        for xx in np.linspace(x, x + w, 12)[1:]:
            cr.line_to(xx, yy + math.sin(xx * 0.02 + k) * 2.5)
        cr.stroke()

def make_table():
    sc = pl.SCALE
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * sc), int(560 * sc))
    cr = cairo.Context(s); cr.scale(sc, sc)
    wood(cr, 0, 14, W, 546, seed=4)
    g = cairo.LinearGradient(0, 0, 0, 20)
    g.add_color_stop_rgba(0, *hexc("#b8743f")); g.add_color_stop_rgba(1, *hexc("#7a4220"))
    cr.set_source(g); cr.rectangle(0, 0, W, 20); cr.fill()
    return s

def make_marble(col, dark):
    R = 24
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2 * R + 4, 2 * R + 4)
    cr = cairo.Context(s); cr.translate(R + 2, R + 2)
    g = cairo.RadialGradient(-R * 0.35, -R * 0.4, R * 0.1, 0, 0, R)
    g.add_color_stop_rgba(0, *hexc("#ffffff")); g.add_color_stop_rgba(0.25, *hexc(col)); g.add_color_stop_rgba(1, *hexc(dark))
    cr.arc(0, 0, R, 0, 2 * math.pi); cr.set_source(g); cr.fill()
    cr.arc(-R * 0.35, -R * 0.42, R * 0.22, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.85); cr.fill()
    cr.arc(0, 0, R - 1, 0, 2 * math.pi); cr.set_line_width(2); cr.set_source_rgba(0, 0, 0, 0.25); cr.stroke()
    return s

BG = make_bg(); TABLE = make_table()
MARB = [make_marble(COL[g], DARK[g]) for g in range(NG)]
GREY = make_marble("#9a8f86", "#4c4540")

def glass_path(cr, cx):
    yA, yB, yC, yD = TOP + 250, NECK, NECK + NECKLEN, NECK + NECKLEN + 230
    cr.move_to(cx - HW, TOP); cr.line_to(cx - HW, yA); cr.line_to(cx - NH, yB); cr.line_to(cx - NH, yC)
    cr.line_to(cx - HW, yD); cr.line_to(cx - HW, BOT); cr.line_to(cx + HW, BOT); cr.line_to(cx + HW, yD)
    cr.line_to(cx + NH, yC); cr.line_to(cx + NH, yB); cr.line_to(cx + HW, yA); cr.line_to(cx + HW, TOP)
    cr.close_path()

def draw_glass_back(cr, g):
    cx = CXS[g]
    glass_path(cr, cx)
    gr = cairo.LinearGradient(cx - HW, 0, cx + HW, 0)
    gr.add_color_stop_rgba(0, 0.75, 0.93, 1, 0.30); gr.add_color_stop_rgba(0.5, 1, 1, 1, 0.10); gr.add_color_stop_rgba(1, 0.75, 0.93, 1, 0.30)
    cr.set_source(gr); cr.fill()

def draw_glass_front(cr, g):
    cx = CXS[g]
    glass_path(cr, cx)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_line_width(7); cr.set_source_rgba(0.25, 0.35, 0.4, 0.55); cr.stroke_preserve()
    cr.set_line_width(3); cr.set_source_rgba(1, 1, 1, 0.9); cr.stroke()
    # highlights
    cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgba(1, 1, 1, 0.45)
    cr.move_to(cx - HW + 14, TOP + 30); cr.line_to(cx - HW + 14, TOP + 220); cr.stroke()
    cr.move_to(cx - HW + 14, NECK + 280); cr.line_to(cx - HW + 14, BOT - 30); cr.stroke()
    # brass posts + walnut caps
    for sx in (-1, 1):
        px = cx + sx * (HW + 16)
        gg = cairo.LinearGradient(px - 7, 0, px + 7, 0)
        gg.add_color_stop_rgba(0, *hexc("#8a5a12")); gg.add_color_stop_rgba(0.45, *hexc("#ffe08a")); gg.add_color_stop_rgba(1, *hexc("#7a4a0a"))
        cr.set_source(gg); cr.rectangle(px - 7, TOP - 4, 14, BOT - TOP + 8); cr.fill()
    for y in (TOP - 30, BOT):
        rrect(cr, cx - HW - 24, y, 2 * HW + 48, 30, 10)
        cr.save(); cr.clip(); wood(cr, cx - HW - 24, y, 2 * HW + 48, 30, seed=int(y) + g); cr.restore()
        rrect(cr, cx - HW - 24, y, 2 * HW + 48, 30, 10); cr.set_source_rgba(0.15, 0.06, 0, 0.6); cr.set_line_width(2); cr.stroke()

def draw_device(cr, g, ang):
    cx = CXS[g]
    if g == 1:
        gg = cairo.RadialGradient(cx - 5, PEG_Y - 6, 2, cx, PEG_Y, PEG_R)
        gg.add_color_stop_rgba(0, *hexc("#fff2b0")); gg.add_color_stop_rgba(0.5, *hexc("#e0a52a")); gg.add_color_stop_rgba(1, *hexc("#7a4a0a"))
        cr.arc(cx, PEG_Y, PEG_R, 0, 2 * math.pi); cr.set_source(gg); cr.fill()
        cr.arc(cx, PEG_Y, PEG_R, 0, 2 * math.pi); cr.set_source_rgba(0.2, 0.1, 0, 0.7); cr.set_line_width(2); cr.stroke()
    if g == 2:
        ca, sa = math.cos(ang), math.sin(ang)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_width(9); cr.set_source_rgba(*hexc("#2b1a10"))
        cr.move_to(cx - SPIN_L * ca, SPIN_Y - SPIN_L * sa); cr.line_to(cx + SPIN_L * ca, SPIN_Y + SPIN_L * sa); cr.stroke()
        cr.set_line_width(4); cr.set_source_rgba(*hexc("#ffd34d"))
        cr.move_to(cx - SPIN_L * ca, SPIN_Y - SPIN_L * sa); cr.line_to(cx + SPIN_L * ca, SPIN_Y + SPIN_L * sa); cr.stroke()
        cr.arc(cx, SPIN_Y, 7, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#2b1a10")); cr.fill()
        cr.arc(cx, SPIN_Y, 3.5, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#ffd34d")); cr.fill()

def draw_marbles(cr, g, P, grey=False):
    spr = GREY if grey else MARB[g]
    for i in range(N):
        x, y, r = P[i]
        if y > BOT + 20: continue
        k = r / 24.0
        cr.save(); cr.translate(x, y); cr.scale(k, k)
        cr.set_source_surface(spr, -26, -26); cr.paint(); cr.restore()

def pill(cr, x, y, w, h, fill, label, size, col="#ffffff", font=HEAD, alpha=1.0):
    rrect(cr, x - w / 2, y - h / 2, w, h, h / 2); cr.set_source_rgba(*hexc(fill, alpha)); cr.fill()
    pl.FONT = font; text(cr, label, x, y, size, col, alpha=alpha)

def crown(cr, x, y, s, col="#ffc21a"):
    cr.move_to(x - s, y + s * 0.5); cr.line_to(x - s, y - s * 0.3); cr.line_to(x - s * 0.5, y + s * 0.1)
    cr.line_to(x, y - s * 0.6); cr.line_to(x + s * 0.5, y + s * 0.1); cr.line_to(x + s, y - s * 0.3)
    cr.line_to(x + s, y + s * 0.5); cr.close_path()
    cr.set_source_rgba(*hexc(col)); cr.fill_preserve(); cr.set_source_rgba(*hexc(BROWN)); cr.set_line_width(3); cr.stroke()

def mallet(cr, t):
    """Rubber mallet at the lower left: drops onto the table edge at each knock."""
    lift = 1.0
    for kt in KNOCKS:
        vk = vid_t(kt)
        d = t - vk
        if -0.22 < d < 0: lift = min(lift, (-d / 0.22) ** 2)
        elif 0 <= d < 0.35: lift = min(lift, 0.35 * math.sin(d / 0.35 * math.pi))
    hy = BOT - 4 - 120 * lift
    cr.save()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(*hexc("#c98b4a")); cr.set_line_width(14)
    cr.move_to(30, hy); cr.line_to(-40, hy - 140); cr.stroke()
    gg = cairo.LinearGradient(0, 0, 60, 0)
    gg.add_color_stop_rgba(0, *hexc("#1f1f24")); gg.add_color_stop_rgba(0.4, *hexc("#60606a")); gg.add_color_stop_rgba(1, *hexc("#18181c"))
    rrect(cr, 2, hy - 22, 54, 48, 12); cr.set_source(gg); cr.fill()
    cr.restore()

def confetti(cr, t0, t, x0, col):
    if t < t0: return
    rng = np.random.RandomState(11)
    a = t - t0
    for k in range(90):
        vx, vy = (rng.rand() - 0.5) * 900, -400 - rng.rand() * 900
        x = x0 + vx * a; y = 820 + vy * a + 900 * a * a
        if y > 1500: continue
        c = [col, "#ffc21a", "#ffffff", BROWN][k % 4]
        cr.save(); cr.translate(x, y); cr.rotate(a * 8 + k)
        cr.set_source_rgba(*hexc(c)); cr.rectangle(-9, -5, 18, 10); cr.fill(); cr.restore()

# ------------------------------------------------------------------ frame
def frame(cr, t):
    s = sim_t(t)
    cr.set_source_surface(BG, 0, 0)
    cr.save(); cr.scale(1 / pl.SCALE, 1 / pl.SCALE); cr.set_source_surface(BG, 0, 0); cr.paint(); cr.restore()
    # knock jolt
    dy = 0.0
    for kt in KNOCKS:
        d = s - kt
        if 0 <= d < 0.3: dy += -9 * math.exp(-d * 14) * math.cos(d * 60)
    P, ang = glass_state(s)
    cr.save(); cr.translate(0, dy)
    # table
    cr.save(); cr.translate(0, BOT + 28); cr.scale(1 / pl.SCALE, 1 / pl.SCALE); cr.set_source_surface(TABLE, 0, 0); cr.paint(); cr.restore()
    for g in range(NG):
        # shadow on table
        cr.save(); cr.translate(CXS[g], BOT + 40); cr.scale(1, 0.16)
        rg = cairo.RadialGradient(0, 0, 10, 0, 0, 190); rg.add_color_stop_rgba(0, 0, 0, 0, 0.35); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(rg); cr.arc(0, 0, 190, 0, 2 * math.pi); cr.fill(); cr.restore()
        draw_glass_back(cr, g)
        rem = remaining(g, s)
        jam = (s - last_pass(g, s) > JAM_T) and rem > 0 and s > 1.0
        # jammed glow at the neck
        if jam:
            pulse = 0.5 + 0.5 * math.sin(t * 10)
            rg = cairo.RadialGradient(CXS[g], NECK, 5, CXS[g], NECK, 90)
            rg.add_color_stop_rgba(0, 0.9, 0.1, 0.1, 0.45 * pulse + 0.2); rg.add_color_stop_rgba(1, 0.9, 0.1, 0.1, 0)
            cr.set_source(rg); cr.arc(CXS[g], NECK, 90, 0, 2 * math.pi); cr.fill()
        draw_marbles(cr, g, P[g])
        draw_device(cr, g, ang)
        draw_glass_front(cr, g)
        if jam:
            pill(cr, CXS[g], NECK + 70, 150, 46, "#d62828", "JAMMED", 28, "#ffffff", NUM)
    mallet(cr, t)
    cr.restore()

    # ---------------- HUD
    pl.FONT = HEAD
    text(cr, "WHICH ONE EMPTIES FIRST?", 500, 160, 66, BROWN, maxw=870)
    # ticker
    msg, mcol = "SAME 240 MARBLES · SAME HOLE", BROWN
    if t > 2.2: msg, mcol = "ONLY THE THING ABOVE THE HOLE IS DIFFERENT", BROWN
    if t > 4.0: msg, mcol = "PICK ONE: A, B OR C", BROWN
    for (bs, m, c, k) in BEATS:
        if bs <= s and bs > 4.3: msg, mcol = m, c
    if PHOTO_S and s >= PHOTO_S: msg, mcol = "PHOTO FINISH?!", "#d62828"
    if SLOW0 <= s < SLOW1: msg, mcol = "SLOW-MO", "#d62828"
    if t >= T_WIN:
        msg, mcol = f"{LET[WIN]} WINS BY {MARGIN:.2f} s!", COL[WIN]
    if t >= VS1 + 0.25:
        msg, mcol = "", BROWN
    if msg:
        pl.FONT = NUM
        cr.select_font_face(NUM, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(40)
        tw = min(880, cr.text_extents(msg)[2] + 60)
        pill(cr, 500, 238, tw, 62, mcol if mcol != BROWN else BROWN, msg, 40, CREAM, NUM)
    rems = [remaining(g, s) for g in range(NG)]
    best = min(rems)
    for g in range(NG):
        cx = CXS[g]; rem = rems[g]
        done = rem == 0
        fill = COL[g]
        rrect(cr, cx - 122, 276, 244, 84, 24); cr.set_source_rgba(*hexc(CREAM, 0.95)); cr.fill()
        rrect(cr, cx - 122, 276, 244, 84, 24); cr.set_source_rgba(*hexc(fill)); cr.set_line_width(6); cr.stroke()
        pl.FONT = NUM
        lab = "EMPTY" if done else str(rem)
        text(cr, lab, cx + 22, 318, 64 if not done else 46, DARK[g], maxw=150)
        pl.FONT = HEAD; text(cr, LET[g], cx - 88, 318, 52, fill)
        pl.FONT = NUM; text(cr, WHAT[g], cx, 380, 30, BROWN)
        if rem == best and s > 0.9 and t < VS1 + 0.25:
            crown(cr, cx + 100, 274, 24)
    # finish
    if t >= T_WIN:
        confetti(cr, T_WIN, t, CXS[WIN], COL[WIN])
        a = ease_back(clamp((t - T_WIN) / 0.35))
        cr.save(); cr.translate(CXS[WIN], 620); cr.scale(a, a)
        rrect(cr, -118, -48, 236, 96, 28); cr.set_source_rgba(*hexc(COL[WIN])); cr.fill()
        pl.FONT = HEAD; text(cr, "1ST", 0, 0, 62, "#ffffff")
        cr.restore()
    if t >= T_SEC:
        a = ease_back(clamp((t - T_SEC) / 0.35))
        cr.save(); cr.translate(CXS[SECOND], 620); cr.scale(a, a)
        rrect(cr, -100, -40, 200, 80, 24); cr.set_source_rgba(*hexc("#8d7f73")); cr.fill()
        pl.FONT = HEAD; text(cr, "2ND", 0, 0, 50, "#ffffff")
        cr.restore()
    if t >= VS1 + 0.25:
        a = ease_out(clamp((t - VS1 - 0.25) / 0.3))
        rrect(cr, 70, 180, 860, 120, 30); cr.set_source_rgba(*hexc(BROWN, 0.93 * a)); cr.fill()
        pl.FONT = HEAD
        text(cr, f"The {WHAT[WIN].lower()} won. Did you pick {LET[WIN]}?", 500, 240, 50, CREAM, alpha=a, maxw=800)

# ------------------------------------------------------------------ audio
def plink(f, vol):
    n = int(0.16 * SR); tt = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.9 * tt) * np.exp(-tt * 40)
    return w * np.exp(-tt * 30) * np.minimum(1, tt / 0.001) * vol

def thump(vol):
    n = int(0.3 * SR); tt = np.arange(n) / SR
    f = 70 + 160 * np.exp(-tt * 35)
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 16)
    wn = np.random.RandomState(3).randn(n) * np.exp(-tt * 60) * 0.5
    wn = np.convolve(wn, np.ones(6) / 6, mode="same")
    return (w + wn) * vol

def jamtone(vol):
    n = int(0.45 * SR); tt = np.arange(n) / SR
    f = 330 - 160 * tt / 0.45
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 * np.exp(-tt * 5) * np.minimum(1, tt / 0.01) * vol

def riser(dur, vol):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 200 + 900 * (tt / dur) ** 2
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.random.RandomState(5).randn(n) * 0.15
    return w * (tt / dur) ** 2 * vol

def audio():
    tr = pl.Track(DUR)
    chords = [[220.0, 277.18, 329.63], [246.94, 311.13, 369.99], [196.0, 246.94, 293.66], [207.65, 261.63, 311.13]]
    tr.music(bpm=104, chords=chords, start=0, end=T_WIN, vol=0.07, drums=True, bells=False)
    base = [659.25, 880.0, 1174.66]
    rng = np.random.RandomState(2)
    for g in range(NG):
        for k, ps in enumerate(PASS[g]):
            vt = vid_t(ps)
            if vt < 0 or vt > DUR: continue
            rem = N - k - 1
            f = base[g] * (1 + 0.35 * (1 - rem / N)) * (1 + 0.02 * rng.randn())
            tr.add(vt, plink(f, 0.07 if rem > 10 else 0.16))
            if rem in (200, 150, 100, 50): tr.add(vt, pl.bell(base[g] * 2, 0.5, 0.12))
            if rem == 0: tr.add(vt, pl.chime_up(0.3 if g == WIN else 0.15))
    for kt in KNOCKS:
        vt = vid_t(kt)
        if 0 <= vt < DUR: tr.add(vt, thump(0.55))
    for (bs, m, c, k) in BEATS:
        vt = vid_t(bs)
        if vt < 4.3: continue
        if k == "jam": tr.add(vt, jamtone(0.12))
        if k == "lead": tr.add(vt, pl.whoosh(0.35, 0.18)); tr.add(vt + 0.1, pl.ding(0.22))
        if k == "free": tr.add(vt, pl.pop(0.2))
    if PHOTO_S:
        vp = vid_t(PHOTO_S)
        tr.add(max(0, vp - 0.2), riser(T_WIN - vp + 0.2, 0.22))
    # heartbeat in slow-mo
    t = VS0
    while t < T_WIN:
        tr.add(t, pl.kick(0.45)); tr.add(t + 0.18, pl.kick(0.3)); t += 0.6
    tr.add(T_WIN, pl.noise(0.5, 0.25, 0.15))
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        tr.add(T_WIN + 0.02 + i * 0.09, pl.bell(f, 1.2, 0.2))
    tr.music(bpm=104, chords=chords[:1] * 2, start=T_WIN + 0.4, end=DUR, vol=0.06, drums=False, bells=True)
    return tr

if __name__ == "__main__":
    print(f"DUR {DUR:.2f} win {LET[WIN]} at video {T_WIN:.2f} (sim {EMPTY[WIN]:.3f}), second {LET[SECOND]} at {T_SEC:.2f}, margin {MARGIN:.3f}; photo {PHOTO_S}")
    for b in BEATS: print(f"  beat v{vid_t(b[0]):.2f} {b[1]}")
    if sys.argv[3] == "stills":
        for ts in sys.argv[5].split(","):
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            cr = cairo.Context(s); frame(cr, float(ts))
            s.write_to_png(f"{sys.argv[4]}_{ts}.png")
    else:
        pl.render(frame, DUR, audio(), sys.argv[3])
