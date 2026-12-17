"""Wild card: an animated theater crowd watches a Christmas tree build itself block by block,
then goes insane when the star lands. Original take on the "theater going insane" reaction trend.
usage: python3 crowd_tree.py out.mp4
"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

DUR = 24.0
CELL = 40
SX0, SY0, SX1, SY1 = 80, 250, 920, 1080   # screen
COLS = 17
GX0 = CX - COLS * CELL / 2
WIDTHS = [3, 3, 5, 5, 7, 7, 9, 9, 11, 11, 13, 13, 15, 15]   # tree rows, top to bottom (star row above)
STAR_ROW_Y = SY0 + 70
T0, D = 0.9, 14.0
STAR_HOVER, STAR_DROP = T0 + D + 0.1, T0 + D + 2.3
LAND = STAR_DROP + 0.4

rng = np.random.RandomState(21)
cells = []   # (gx, gy, colour, row_index)
nrows = len(WIDTHS) + 2
row_y = lambda r: STAR_ROW_Y + CELL + r * CELL   # r=0 first tree row
# trunk (2 rows of 3) then tree rows bottom -> top, snake order
for r in (len(WIDTHS) + 1, len(WIDTHS)):
    for c in range(-1, 2):
        cells.append((CX + c * CELL, row_y(r), "#92400e", r))
GREENS = ["#15803d", "#16a34a", "#22c55e", "#166534"]
ORN = ["#ef4444", "#facc15", "#3b82f6", "#f472b6", "#f8fafc"]
for k, r in enumerate(range(len(WIDTHS) - 1, -1, -1)):
    w = WIDTHS[r]
    cs = list(range(-(w // 2), w // 2 + 1))
    if k % 2:
        cs = cs[::-1]
    for c in cs:
        col = ORN[rng.randint(len(ORN))] if rng.rand() < 0.14 else GREENS[rng.randint(4)]
        cells.append((CX + c * CELL, row_y(r), col, r))
N = len(cells)
LAND_T = [T0 + D * (i / (N - 1)) ** 0.62 for i in range(N)]
ROW_DONE = {}
for i, cdat in enumerate(cells):
    ROW_DONE[cdat[3]] = LAND_T[i]
FALL = 0.28

# crowd: 3 rows of viewers seen from behind
crowd = []
for row, (y, n, sc) in enumerate([(1180, 7, 1.0), (1300, 6, 1.18), (1430, 5, 1.4)]):
    for j in range(n):
        x = 60 + (j + (0.5 if row % 2 else 0.0)) * (960 / (n - 0.5 if row % 2 else n - 1)) if n > 1 else CX
        x = 70 + j * (940 / (n - 1)) + (40 if row == 1 else 0)
        crowd.append(dict(x=x, y=y, s=sc, ph=rng.rand() * 6.28,
                          hair=["#1f2937", "#78350f", "#a16207", "#111827", "#7c2d12", "#d6d3d1"][rng.randint(6)],
                          shirt=["#7c3aed", "#0891b2", "#db2777", "#ea580c", "#059669", "#2563eb", "#dc2626"][rng.randint(7)]))


def excitement(t):
    base = 0.15 + 0.45 * clamp((t - T0) / D)
    for r, rt in ROW_DONE.items():
        if 0 <= t - rt < 0.5:
            base += 0.25 * (1 - (t - rt) / 0.5)
    if STAR_HOVER <= t < LAND:
        base = 0.25   # everyone freezes... wait for it
    if t >= LAND:
        base = 1.6
    return base


def block(cr, x, y, col, s=CELL, a=1.0):
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, x - s / 2 + 1.5, y - s / 2 + 1.5, s - 3, s - 3, 6); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.28 * a); rrect(cr, x - s / 2 + 5, y - s / 2 + 5, s - 10, s * 0.28, 4); cr.fill()


def viewer(cr, v, t, ex):
    s = v["s"]
    bounce = abs(math.sin(t * (5 + 4 * min(ex, 1.2)) + v["ph"])) * 26 * min(ex, 1.6) * s
    x, y = v["x"], v["y"] - bounce
    if t >= LAND:
        x += 6 * math.sin(t * 13 + v["ph"]) * s
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    arms_up = t >= LAND or ex > 0.75
    if arms_up:
        wave = math.sin(t * 14 + v["ph"]) * 0.25
        cr.set_source_rgba(*hexc(v["shirt"])); cr.set_line_width(16); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for sg in (-1, 1):
            cr.move_to(sg * 36, 30); cr.line_to(sg * (62 + 10 * wave), -60 + 20 * wave * sg); cr.stroke()
            cr.arc(sg * (62 + 10 * wave), -66 + 20 * wave * sg, 11, 0, 2 * math.pi)
            cr.set_source_rgba(*hexc("#f5c6a0")); cr.fill(); cr.set_source_rgba(*hexc(v["shirt"]))
    # shoulders + head (back view)
    cr.set_source_rgba(*hexc(v["shirt"])); rrect(cr, -52, 22, 104, 110, 40); cr.fill()
    cr.arc(0, -6, 38, 0, 2 * math.pi); cr.set_source_rgba(*hexc(v["hair"])); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.12); cr.arc(-12, -20, 12, 0, 2 * math.pi); cr.fill()
    cr.restore()


def confetti(cr, t):
    ct = t - LAND
    if ct < 0:
        return
    r = np.random.RandomState(5)
    for i in range(160):
        x0 = r.rand() * W; vy = 300 + r.rand() * 500; vx = (r.rand() - 0.5) * 300
        y = -40 + vy * ct - 600 * math.exp(-ct * 3) * r.rand() * 0
        x = x0 + vx * ct + 30 * math.sin(ct * 5 + i)
        if y > H:
            continue
        cr.save(); cr.translate(x, y); cr.rotate(ct * 6 + i)
        cr.set_source_rgba(*hexc(ORN[i % 5] if i % 6 else "#22c55e"))
        cr.rectangle(-9, -5, 18, 10); cr.fill(); cr.restore()


def frame(cr, t):
    ex = excitement(t)
    # theater walls
    bg_gradient(cr, "#1a0b2e", "#07030f")
    glow = 0.25 + (0.5 if t >= LAND and int(t * 8) % 2 == 0 else 0)
    cr.set_source_rgba(0.55, 0.3, 1.0, glow * 0.25); cr.rectangle(0, 0, W, H); cr.fill()
    # curtains
    for sg in (-1, 1):
        x = 0 if sg < 0 else W
        for k in range(4):
            cr.set_source_rgba(*hexc("#9f1239" if k % 2 else "#be123c"))
            cr.rectangle(x + sg * (k * 18) - (18 if sg > 0 else 0), 150, 18, 1100); cr.fill()
    # screen
    cr.set_source_rgba(0, 0, 0, 0.5); rrect(cr, SX0 - 12, SY0 - 12, SX1 - SX0 + 24, SY1 - SY0 + 24, 26); cr.fill()
    g = cairo.LinearGradient(0, SY0, 0, SY1)
    g.add_color_stop_rgba(0, *hexc("#0f172a")); g.add_color_stop_rgba(1, *hexc("#1e293b"))
    cr.set_source(g); rrect(cr, SX0, SY0, SX1 - SX0, SY1 - SY0, 18); cr.fill()
    cr.save(); rrect(cr, SX0, SY0, SX1 - SX0, SY1 - SY0, 18); cr.clip()
    snowfall(cr, t, 25, seed=9, alpha=0.18)
    # ghost outline of the tree
    for (x, y, col, r) in cells:
        cr.set_source_rgba(1, 1, 1, 0.06); rrect(cr, x - CELL / 2 + 3, y - CELL / 2 + 3, CELL - 6, CELL - 6, 6); cr.fill()
    placed = 0
    for i, (x, y, col, r) in enumerate(cells):
        lt = LAND_T[i]
        if t < lt - FALL:
            continue
        if t < lt:
            q = (t - (lt - FALL)) / FALL
            yy = SY0 - CELL + (y - SY0 + CELL) * q * q
            block(cr, x, yy, col)
        else:
            placed += 1
            sq = max(0, 1 - (t - lt) / 0.15)
            block(cr, x, y, col, s=CELL * (1 + 0.15 * sq))
    # row flash
    for r, rt in ROW_DONE.items():
        if 0 <= t - rt < 0.3:
            cr.set_source_rgba(1, 1, 1, 0.35 * (1 - (t - rt) / 0.3))
            cr.rectangle(SX0, row_y(r) - CELL / 2, SX1 - SX0, CELL); cr.fill()
    # star
    if t >= STAR_HOVER:
        if t < STAR_DROP:
            sy = SY0 + 20 + 8 * math.sin(t * 6)
            sx = CX + 6 * math.sin(t * 17)
        else:
            q = clamp((t - STAR_DROP) / 0.4)
            sx, sy = CX, SY0 + 20 + (STAR_ROW_Y + 4 - SY0 - 20) * q * q
        if t >= LAND:
            for k in range(12):
                a = k * math.pi / 6 + t
                rr = 60 + 30 * math.sin(t * 8)
                cr.set_source_rgba(1, 0.85, 0.2, 0.5); cr.set_line_width(6)
                cr.move_to(sx + 40 * math.cos(a), sy + 40 * math.sin(a)); cr.line_to(sx + rr * 1.6 * math.cos(a), sy + rr * 1.6 * math.sin(a)); cr.stroke()
        star(cr, sx, sy, 34); cr.set_source_rgba(*hexc("#facc15")); cr.fill_preserve()
        cr.set_source_rgba(*hexc("#f59e0b")); cr.set_line_width(4); cr.stroke()
    if t >= LAND and t - LAND < 0.25:
        cr.set_source_rgba(1, 1, 1, 0.7 * (1 - (t - LAND) / 0.25)); cr.paint()
    cr.restore()
    # counter on screen
    text(cr, f"{min(placed, N)}/{N}", SX1 - 30, SY0 + 40, 32, "#94a3b8", align="right")
    # top caption
    if t < STAR_HOVER:
        cap = "Wait for the LAST block..." if t > 1.6 else "This crowd went INSANE"
        text(cr, cap, CX, 190, 58, "#ffd23f", outline=8, maxw=860)
    elif t < LAND:
        text(cr, "WAIT FOR IT...", CX, 190, 78, "#ffffff", outline=8)
    else:
        pp = ease_back((t - LAND) / 0.35)
        text(cr, "PERFECT!!", CX, 190, 96 * clamp(pp, 0, 1.2), "#4ade80", outline=10)
    # crowd
    for v in crowd:
        viewer(cr, v, t, ex)
    confetti(cr, t)
    if t > LAND + 2.4:
        a = clamp((t - LAND - 2.4) / 0.4)
        rrect(cr, 110, 540, 780, 300, 40); cr.set_source_rgba(0, 0, 0, 0.6 * a); cr.fill()
        text(cr, "Rate it 1-10", CX, 630, 80, "#ffd23f", outline=8, alpha=a)
        text(cr, "in the comments!", CX, 730, 58, "#ffffff", outline=6, alpha=a)
    brand(cr)
    progress_bar(cr, t / DUR)


def crowd_noise(dur, seed):
    n = int(dur * SR)
    w = np.random.RandomState(seed).randn(n)
    for k in (40, 25):
        w = np.convolve(w, np.ones(k) / k, mode="same")
    return w / (np.abs(w).max() + 1e-9)


def build_audio():
    tr = Track(DUR)
    tr.music(bpm=120, vol=0.06, end=STAR_HOVER, drums=True, bells=False,
             chords=[[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]])
    # crowd murmur following excitement
    murmur = crowd_noise(DUR, 3)
    t_axis = np.arange(len(murmur)) / SR
    env = np.array([min(excitement(x), 1.0) for x in np.arange(0, DUR, 0.05)])
    env = np.interp(t_axis, np.arange(0, DUR, 0.05), env)
    env[t_axis >= LAND] = 0
    tr.add(0, murmur * env * 0.18)
    scale = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.5]
    for i, (x, y, col, r) in enumerate(cells):
        f = scale[(nrows - 1 - r) % len(scale)] * (2 if r < 4 else 1)
        tr.add(LAND_T[i], tone(f, 0.09, 0.07, 0.001, 0.04, "tri"))
    for r, rt in ROW_DONE.items():
        tr.add(rt, bell(1568, 0.4, 0.08))
    # drum roll during hover
    t = STAR_HOVER
    while t < STAR_DROP:
        tr.add(t, noise(0.05, 0.12 + 0.2 * (t - STAR_HOVER) / (STAR_DROP - STAR_HOVER), 0.03))
        t += 0.05
    tr.add(STAR_DROP, whoosh(0.4, 0.35))
    # landing: boom + big cheer + claps
    tr.add(LAND, kick(0.8)); tr.add(LAND, chime_up(0.35))
    cheer = crowd_noise(DUR - LAND, 11)
    tt = np.arange(len(cheer)) / SR
    tr.add(LAND, cheer * np.minimum(1, tt / 0.15) * np.exp(-np.maximum(0, tt - 3.0) * 0.8) * 0.55)
    rc = np.random.RandomState(4)
    for k in range(260):
        tr.add(LAND + rc.rand() * 5.5, noise(0.03, 0.12 * rc.rand(), 0.01))
    tr.music(bpm=140, vol=0.08, start=LAND, end=DUR, drums=True, bells=True,
             chords=[[261.63, 329.63, 392.0], [349.23, 440.0, 523.25], [392.0, 493.88, 587.33], [261.63, 329.63, 392.0]])
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[1])
