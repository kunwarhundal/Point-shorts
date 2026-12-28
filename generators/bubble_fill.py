"""Poińt Physics #12: every bounce makes the gum bubble bigger. Can it fill the whole gumball globe
before the clock hits 0.0?  Sim: bubble_fill.c (seed 8, grow 195, pct 0, vmin 1450, grav 1800).
Look: mint candy-shop stripes, cherry-red gumball machine with chrome cap, glass globe, glossy pink
bubble with a face, TeX Gyre Adventor.
usage: python3 bubble_fill.py frames.txt events.txt out.mp4 [stills_dir t1,t2,...]
"""
import sys, math, os
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, text, rrect, clamp, ease_out, ease_back

pl.FONT = "TeX Gyre Adventor"
GX, GY, R = 500, 905, 372
FR = np.loadtxt(sys.argv[1])
EV = [l.split() for l in open(sys.argv[2])]
HITS = [(float(e[0]), float(e[2])) for e in EV]
TFULL = next(float(e[0]) for e in EV if e[1] == "F")
RFULL = R - 4
TIMER0 = round(TFULL + 0.6, 1)           # clock starts so it fills with ~0.6 s to spare
SPARE = TIMER0 - TFULL
TPOP = TFULL + 0.55
DUR = round(TPOP + 1.95, 2)
MILES = [(5, "5%"), (10, "10%!"), (15, "15%"), (20, "20%!"), (25, "QUARTER!"), (40, "40%!"), (50, "HALF FULL!"), (75, "75%!"), (90, "ALMOST..."), ]


def pct_at_r(r):
    return clamp((r * r) / (RFULL * RFULL)) * 100


def state(t):
    i = min(len(FR) - 1, int(t * FPS))
    i = min(i, int(TFULL * FPS) + 1) if t >= TFULL else i
    return FR[i]


MT = {}
for th, rr in HITS:
    p = pct_at_r(rr)
    for m, _ in MILES:
        if p >= m and m not in MT:
            MT[m] = th


def last_hit(t):
    lo = None
    for th, rr in HITS:
        if th <= t:
            lo = th
        else:
            break
    return lo


def nhits(t):
    return sum(1 for th, _ in HITS if th <= t)


# ---------------------------------------------------------------- drawing
def background(cr, t):
    cr.set_source_rgb(*hexc("#bff3df")[:3]); cr.paint()
    cr.save()
    cr.set_source_rgba(*hexc("#8fe6c6", 0.75))
    off = (t * 40) % 120
    for k in range(-20, 30):
        x0 = k * 120 + off
        cr.move_to(x0, 0); cr.line_to(x0 + 50, 0); cr.line_to(x0 + 50 - 900, H); cr.line_to(x0 - 900, H); cr.close_path()
    cr.fill()
    cr.restore()
    # soft vignette + light from top
    g = cairo.RadialGradient(GX, GY - 200, 200, GX, GY, 1300)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.35); g.add_color_stop_rgba(1, 0.05, 0.3, 0.25, 0.35)
    cr.set_source(g); cr.paint()
    # sprinkles
    rs = np.random.RandomState(4)
    cols = ["#ff5fa2", "#ffd23f", "#5b8cff", "#ffffff", "#ff8a3d"]
    for k in range(46):
        x, y, a = rs.uniform(0, W), rs.uniform(0, H), rs.uniform(0, 3.14)
        if math.hypot(x - GX, y - GY) < R + 60:
            continue
        cr.save(); cr.translate(x, y); cr.rotate(a + 0.3 * math.sin(t + k))
        cr.set_source_rgba(*hexc(cols[k % 5], 0.85)); rrect(cr, -14, -4, 28, 8, 4); cr.fill(); cr.restore()


def machine(cr, t, shake):
    cr.save(); cr.translate(shake, 0)
    # base body
    by = GY + R - 40
    g = cairo.LinearGradient(GX - 300, 0, GX + 300, 0)
    g.add_color_stop_rgba(0, *hexc("#b3122b")); g.add_color_stop_rgba(0.35, *hexc("#ef2f45"))
    g.add_color_stop_rgba(0.6, *hexc("#e01f37")); g.add_color_stop_rgba(1, *hexc("#8e0c20"))
    cr.set_source(g)
    cr.move_to(GX - 240, by); cr.line_to(GX + 240, by); cr.line_to(GX + 320, H + 20); cr.line_to(GX - 320, H + 20); cr.close_path(); cr.fill()
    # collar
    cg = cairo.LinearGradient(GX - 280, 0, GX + 280, 0)
    for s, c in ((0, "#9aa3ad"), (0.3, "#f4f7fa"), (0.55, "#c2c9d1"), (1, "#6f7882")):
        cg.add_color_stop_rgba(s, *hexc(c))
    cr.set_source(cg); rrect(cr, GX - 280, by - 20, 560, 46, 16); cr.fill()
    # label panel
    rrect(cr, GX - 220, by + 60, 440, 190, 28); cr.set_source_rgba(*hexc("#fff6e8")); cr.fill_preserve()
    cr.set_line_width(8); cr.set_source_rgba(*hexc("#ffd23f")); cr.stroke()
    # coin knob (decor, below safe area)
    cr.set_source(cg); cr.arc(GX, by + 360, 62, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#5d6670")); rrect(cr, GX - 10, by + 312, 20, 96, 8); cr.fill()
    cr.restore()


def cap(cr, shake):
    cr.save(); cr.translate(shake, 0)
    cg = cairo.LinearGradient(GX - 120, 0, GX + 120, 0)
    for s, c in ((0, "#8a0a1d"), (0.35, "#f2364b"), (1, "#7a0818")):
        cg.add_color_stop_rgba(s, *hexc(c))
    cr.set_source(cg)
    top = GY - R - 34
    rrect(cr, GX - 130, top, 260, 58, 22); cr.fill()
    cr.arc(GX, top + 4, 34, math.pi, 0); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.35); rrect(cr, GX - 100, top + 10, 70, 12, 6); cr.fill()
    cr.restore()


def glass_back(cr, shake):
    cr.save(); cr.translate(shake, 0)
    g = cairo.RadialGradient(GX - 120, GY - 140, 40, GX, GY, R)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.55); g.add_color_stop_rgba(1, 0.75, 0.93, 1, 0.38)
    cr.set_source(g); cr.arc(GX, GY, R + 14, 0, 2 * math.pi); cr.fill()
    cr.restore()


def glass_front(cr, shake, flash=0.0):
    cr.save(); cr.translate(shake, 0)
    cr.set_line_width(14); cr.set_source_rgba(1, 1, 1, 0.75); cr.arc(GX, GY, R + 8, 0, 2 * math.pi); cr.stroke()
    cr.set_line_width(4); cr.set_source_rgba(0.25, 0.55, 0.7, 0.55); cr.arc(GX, GY, R + 16, 0, 2 * math.pi); cr.stroke()
    # highlights
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(22); cr.arc(GX, GY, R - 34, math.pi * 1.08, math.pi * 1.38); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(12); cr.arc(GX, GY, R - 34, math.pi * 1.44, math.pi * 1.52); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.3); cr.set_line_width(10); cr.arc(GX, GY, R - 30, math.pi * 0.12, math.pi * 0.3); cr.stroke()
    if flash > 0:
        cr.set_source_rgba(1, 1, 1, 0.8 * flash); cr.arc(GX, GY, R + 10, 0, 2 * math.pi); cr.fill()
    cr.restore()


def bubble(cr, t, x, y, r, vx, vy, squash, nx, ny, pct, mood):
    cx, cy = GX + x, GY + y
    cr.save(); cr.translate(cx, cy)
    # squash along the last hit normal
    a = math.atan2(ny, nx)
    cr.rotate(a); cr.scale(1 - 0.09 * squash, 1 + 0.045 * squash); cr.rotate(-a)
    thin = clamp((pct - 55) / 45)          # gets thinner / lighter as it stretches
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, r * 0.05, 0, 0, r)
    g.add_color_stop_rgba(0, *hexc("#ffd1e6")); g.add_color_stop_rgba(0.55, *hexc("#ff6fae", 1 - 0.18 * thin))
    g.add_color_stop_rgba(1, *hexc("#e0337f", 1 - 0.1 * thin))
    cr.set_source(g); cr.arc(0, 0, r, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#b81d64", 0.6)); cr.set_line_width(max(2, r * 0.03)); cr.arc(0, 0, r, 0, 2 * math.pi); cr.stroke()
    # stretch streaks when big
    if thin > 0:
        cr.set_source_rgba(1, 1, 1, 0.25 * thin); cr.set_line_width(max(2, r * 0.012))
        for k in range(7):
            aa = k * 0.9 + 0.3
            cr.arc(0, 0, r * (0.62 + 0.05 * (k % 3)), aa, aa + 0.5); cr.stroke()
    # gloss
    cr.set_source_rgba(1, 1, 1, 0.75); cr.save(); cr.translate(-r * 0.42, -r * 0.45); cr.rotate(-0.6); cr.scale(1, 0.55)
    cr.arc(0, 0, r * 0.22, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.85); cr.arc(-r * 0.15, -r * 0.62, r * 0.06, 0, 2 * math.pi); cr.fill()
    # face
    sp = math.hypot(vx, vy) + 1e-6
    lx, ly = vx / sp, vy / sp
    es = r * 0.16
    for s in (-1, 1):
        ex, ey = s * r * 0.27, -r * 0.08
        if mood == "squeeze":
            cr.set_source_rgba(*hexc("#3a0a22")); cr.set_line_width(max(3, es * 0.32)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.move_to(ex - es * 0.7, ey - es * 0.6 * s * -1 * 0 - es * 0.5); cr.line_to(ex + es * 0.5 * s, ey)
            cr.line_to(ex - es * 0.7, ey + es * 0.5); cr.stroke()
            continue
        big = 1.0 + (0.25 if mood == "worried" else 0)
        cr.set_source_rgba(1, 1, 1, 1); cr.save(); cr.translate(ex, ey); cr.scale(1, 1.15)
        cr.arc(0, 0, es * big, 0, 2 * math.pi); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc("#2a0a1c")); cr.arc(ex + lx * es * 0.45, ey + ly * es * 0.5, es * 0.55, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.9); cr.arc(ex + lx * es * 0.45 - es * 0.18, ey + ly * es * 0.5 - es * 0.2, es * 0.17, 0, 2 * math.pi); cr.fill()
        if mood == "worried":
            cr.set_source_rgba(*hexc("#7a1240")); cr.set_line_width(max(2.5, es * 0.22)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.move_to(ex - es * 0.9, ey - es * 1.55 + (s * es * 0.35)); cr.line_to(ex + es * 0.9, ey - es * 1.55 - (s * es * 0.35)); cr.stroke()
    # cheeks
    cr.set_source_rgba(1, 0.35, 0.55, 0.45)
    for s in (-1, 1):
        cr.arc(s * r * 0.45, r * 0.14, r * 0.09, 0, 2 * math.pi); cr.fill()
    # mouth
    cr.set_source_rgba(*hexc("#5a0f33"))
    if mood in ("happy", "worried"):
        if mood == "worried":
            cr.save(); cr.translate(0, r * 0.25); cr.scale(1, 0.75); cr.arc(0, 0, r * 0.08, 0, 2 * math.pi); cr.restore(); cr.fill()
        else:
            cr.set_line_width(max(3, r * 0.04)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.arc(0, r * 0.12, r * 0.14, 0.25, math.pi - 0.25); cr.stroke()
    else:
        cr.save(); cr.translate(0, r * 0.24); cr.scale(1.3, 0.5); cr.arc(0, 0, r * 0.1, 0, 2 * math.pi); cr.restore(); cr.fill()
    if mood == "worried":
        # sweat drop
        cr.set_source_rgba(0.6, 0.85, 1, 0.9)
        dx, dy = r * 0.55, -r * 0.38 + (t * 60 % (r * 0.2))
        cr.move_to(dx, dy - r * 0.08); cr.curve_to(dx + r * 0.06, dy, dx + r * 0.05, dy + r * 0.06, dx, dy + r * 0.06)
        cr.curve_to(dx - r * 0.05, dy + r * 0.06, dx - r * 0.06, dy, dx, dy - r * 0.08); cr.fill()
    cr.restore()


def badge(cr, s, y, k, fill="#ffd23f", ink="#7a0f3b", size=70):
    if k <= 0:
        return
    sc = ease_back(clamp(k * 3)) if k < 0.85 else 1 - (k - 0.85) / 0.15 * 0.0
    al = 1.0 if k < 0.8 else clamp((1 - k) / 0.2)
    cr.save(); cr.translate(GX, y); cr.scale(sc, sc); cr.rotate(-0.05)
    cr.select_font_face(pl.FONT, 0, 1); cr.set_font_size(size)
    w = cr.text_extents(s)[2]
    rrect(cr, -w / 2 - 34, -size * 0.72, w + 68, size * 1.44, size * 0.5)
    cr.set_source_rgba(*hexc(fill, al)); cr.fill_preserve(); cr.set_line_width(7); cr.set_source_rgba(*hexc(ink, al)); cr.stroke()
    text(cr, s, 0, 0, size, ink, alpha=al)
    cr.restore()


SPL = []
rs = np.random.RandomState(11)
for k in range(26):
    a = rs.uniform(0, 2 * math.pi); d = rs.uniform(0.55, 0.98)
    SPL.append((a, d, rs.uniform(30, 90), rs.randint(0, 1000)))
CONF = []
for k in range(160):
    a = rs.uniform(-math.pi, 0); sp = rs.uniform(500, 1500)
    CONF.append((math.cos(a) * sp, math.sin(a) * sp - 300, rs.uniform(0, 6), ["#ff5fa2", "#ffd23f", "#5b8cff", "#3ddc97", "#ffffff", "#ff8a3d"][k % 6], rs.uniform(10, 20)))


def splat(cr, k):
    for a, d, sz, sd in SPL:
        x = GX + math.cos(a) * R * d * (0.6 + 0.4 * ease_out(k)); y = GY + math.sin(a) * R * d * (0.6 + 0.4 * ease_out(k))
        rr = np.random.RandomState(sd)
        cr.set_source_rgba(*hexc("#ff5fa2", 0.95))
        kk = ease_out(clamp(k * 2))
        for i in range(6):
            ang = rr.uniform(0, 2 * math.pi); off = sz * rr.uniform(0.0, 0.7) * kk
            cr.arc(x + off * math.cos(ang), y + off * math.sin(ang), sz * rr.uniform(0.35, 0.7) * kk, 0, 2 * math.pi); cr.fill()
        for i in range(3):
            ang = rr.uniform(0, 2 * math.pi); off = sz * 1.3 * kk
            cr.arc(x + off * math.cos(ang), y + off * math.sin(ang), sz * 0.14 * kk, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.5); cr.arc(x - sz * 0.25, y - sz * 0.25, sz * 0.15 * ease_out(clamp(k * 2)), 0, 2 * math.pi); cr.fill()


def frame(cr, t):
    x, y, r, vx, vy = state(t)
    if t >= TFULL:
        x, y, r = 0, 0, RFULL
        vx, vy = 0, 1
    pct = pct_at_r(r) if t < TFULL else 100
    lh = last_hit(t)
    squash = 0.0; nx, ny = 0, 1
    if lh is not None and t - lh < 0.09 and t < TFULL:
        squash = 1 - (t - lh) / 0.09
        d = math.hypot(x, y) + 1e-6; nx, ny = x / d, y / d
    shake = 0
    if TPOP <= t < TPOP + 0.4:
        shake = 14 * math.sin(t * 90) * (1 - (t - TPOP) / 0.4)
    background(cr, t)
    machine(cr, t, shake)
    glass_back(cr, shake)
    popped = t >= TPOP
    # trail
    if not popped and t < TFULL:
        for k in range(1, 5):
            xs, ys, rr_, _, _ = state(max(0, t - k * 0.04))
            cr.set_source_rgba(1, 0.4, 0.7, 0.10 * (5 - k) / 4)
            cr.arc(GX + xs, GY + ys, rr_, 0, 2 * math.pi); cr.fill()
    if not popped:
        mood = "happy"
        if pct > 86:
            mood = "worried"
        if t >= TFULL:
            mood = "squeeze"
        wob = 0
        if TFULL <= t < TPOP:
            wob = math.sin((t - TFULL) * 40) * 0.5
        bubble(cr, t, x, y, r, vx, vy, max(squash, abs(wob)), nx, ny, pct, mood)
    else:
        splat(cr, (t - TPOP) / 0.6)
    # contact ripple
    if lh is not None and t - lh < 0.25 and t < TFULL:
        xs, ys, rr_, _, _ = state(lh)
        d = math.hypot(xs, ys) + 1e-6
        px, py = GX + xs / d * R, GY + ys / d * R
        k = (t - lh) / 0.25
        cr.set_source_rgba(1, 1, 1, 0.8 * (1 - k)); cr.set_line_width(6)
        cr.arc(px, py, 14 + 60 * k, 0, 2 * math.pi); cr.stroke()
    glass_front(cr, shake, flash=clamp(1 - (t - TPOP) / 0.25) if popped else 0)
    cap(cr, shake)
    # confetti
    if popped:
        tt = t - TPOP
        for vx0, vy0, rot, col, sz in CONF:
            cx = GX + vx0 * tt; cy = GY - R - 20 + vy0 * tt + 1400 * tt * tt
            cr.save(); cr.translate(cx, cy); cr.rotate(rot + tt * 8)
            cr.set_source_rgba(*hexc(col)); cr.rectangle(-sz / 2, -sz / 4, sz, sz / 2); cr.fill(); cr.restore()
    # ---------- HUD
    text(cr, "EVERY BOUNCE = BIGGER", GX, 170, 76, "#ffffff", outline=16, outline_color="#b0125a", maxw=900)
    text(cr, "Can it fill the globe before 0.0?", GX, 258, 46, "#7a0f3b", outline=0, maxw=880)
    # timer
    left = max(0.0, TIMER0 - min(t, TFULL))
    hot = left < 5 and t < TFULL
    pulse = 1 + (0.08 * max(0, math.sin(t * 2 * math.pi * 2)) if hot else 0)
    cr.save(); cr.translate(GX, 372); cr.scale(pulse, pulse)
    rrect(cr, -150, -54, 300, 108, 54)
    cr.set_source_rgba(*hexc("#e0243c" if hot else "#2b1030")); cr.fill_preserve()
    cr.set_line_width(6); cr.set_source_rgba(1, 1, 1, 0.9); cr.stroke()
    text(cr, f"{left:4.1f}", 0, 2, 78, "#ffffff")
    cr.restore()
    # filled counter on the machine label
    by = GY + R - 40
    shown = pct if t < TFULL else 100
    text(cr, "FILLED", GX, by + 104, 40, "#b0125a")
    text(cr, f"{int(shown)}%", GX, by + 168, 86, "#2b1030")
    bw = 340
    rrect(cr, GX - bw / 2, by + 214, bw, 22, 11); cr.set_source_rgba(0, 0, 0, 0.12); cr.fill()
    rrect(cr, GX - bw / 2, by + 214, max(22, bw * shown / 100), 22, 11); cr.set_source_rgba(*hexc("#ff5fa2")); cr.fill()
    # bounce counter (top left of globe)
    text(cr, f"{nhits(min(t, TFULL))} bounces", 120, 480, 34, "#2b1030", align="left", bold=False)
    # milestones
    for m, lab in MILES:
        if m in MT and t < TFULL:
            k = (t - MT[m]) / 1.3
            if 0 <= k <= 1:
                badge(cr, lab, GY - R + 95, k, size=60)
    if t >= TFULL:
        k = clamp((t - TFULL) / 0.35)
        if t < TPOP:
            badge(cr, "100% FULL!", GY - R + 95, 0.5, size=70)
        else:
            badge(cr, "IT MADE IT!", GY - 60, 0.4, fill="#ffffff", size=82)
            if t > TPOP + 0.3:
                text(cr, f"with {SPARE:.1f} s to spare", GX, GY + 60, 54, "#ffffff", outline=12, outline_color="#b0125a")


# ---------------------------------------------------------------- audio
def boing(f, vol):
    n = int(0.16 * SR); tt = np.arange(n) / SR
    fr = f * (1 + 0.5 * np.exp(-tt * 40))
    w = np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(fr) / SR)
    return w * np.exp(-tt * 22) * np.minimum(1, tt / 0.002) * vol


def build_audio():
    tr = pl.Track(DUR)
    chords = [[261.63, 329.63, 392.0], [293.66, 349.23, 440.0], [220.0, 277.18, 329.63], [246.94, 311.13, 369.99]]
    chords = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
    tr.music(bpm=124, chords=chords, start=0, end=4.6, vol=0.07, drums=False)
    tr.music(bpm=124, chords=chords, start=0, end=TFULL, vol=0.085, drums=True)
    # riser into the finish
    rs_ = TFULL - 4.0
    n = int(4.0 * SR); tt = np.arange(n) / SR
    f = 200 * 2 ** (tt / 4.0 * 2)
    riser = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / 4.0) ** 2 * 0.12
    nz = np.random.RandomState(3).randn(n); nz = np.convolve(nz, np.ones(6) / 6, "same") * (tt / 4.0) ** 2 * 0.08
    tr.add(rs_, riser + nz)
    # bounces: pentatonic, climbing with size
    scale = [0, 2, 4, 7, 9]
    last = -1
    for th, rr in HITS:
        if th - last < 0.055:
            continue
        last = th
        p = pct_at_r(rr) / 100
        step = int(p * 14)
        semi = scale[step % 5] + 12 * (step // 5)
        f = 392 * 2 ** (semi / 12)
        tr.add(th, boing(f, 0.22))
    for m in MT:
        tr.add(MT[m], pl.ding(0.22))
    # tick of the clock in the last 5 s
    for k in range(5):
        ts = TIMER0 - 5 + k
        if ts < TFULL:
            tr.add(ts, pl.tick(0.25))
    # squeeze + pop
    n = int(0.5 * SR); tt = np.arange(n) / SR
    tr.add(TFULL, np.sin(2 * np.pi * (300 + 600 * tt) * tt) * np.exp(-tt * 3) * 0.12 * np.sin(tt * 80) ** 2)
    tr.add(TPOP, pl.kick(0.8))
    tr.add(TPOP, pl.noise(0.35, 0.5, 0.08))
    tr.add(TPOP, pl.pop(0.5))
    tr.add(TPOP + 0.05, pl.chime_up(0.3))
    rsn = np.random.RandomState(8)
    for k in range(40):
        tr.add(TPOP + 0.1 + rsn.uniform(0, 1.2), pl.noise(0.03, 0.06, 0.01))
    tr.music(bpm=124, chords=[[261.63, 329.63, 392.0], [349.23, 440.0, 523.25]], start=TPOP + 0.1, end=DUR, vol=0.08, drums=True)
    return tr


if __name__ == "__main__":
    if len(sys.argv) > 4:
        out = sys.argv[4]; os.makedirs(out, exist_ok=True)
        ts = [float(v) for v in sys.argv[5].split(",")]
        for tv in ts:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
            frame(cr, tv); s.write_to_png(f"{out}/t{tv:05.2f}.png")
        print("DUR", DUR, "TFULL", TFULL, "TIMER0", TIMER0, "MT", MT)
    else:
        pl.render(frame, DUR, build_audio(), sys.argv[3])
        print("DUR", DUR)
