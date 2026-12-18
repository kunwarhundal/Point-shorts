"""Snowflake 'glow up': a six-fold snow crystal grows stage by stage (hexagon -> arms -> branches),
then glows up in neon. Facts shown are standard snow-crystal science (hexagonal ice, branching
as the crystal meets changing temperature/humidity). usage: python3 snowflake_glowup.py out.mp4
"""
import sys, math, colorsys, random
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

DUR = 25.0
C0X, C0Y, R = 500, 840, 370
GLOW = 17.2
STAGES = [  # start, label, fact
    (1.6, "STAGE 1", "It starts as a tiny hexagon of ice"),
    (5.2, "STAGE 2", "6 arms, because ice locks into hexagons"),
    (10.0, "STAGE 3", "Branches sprout as it falls through new air"),
]


def build_arm(seed=7):
    rng = random.Random(seed)
    segs = [(0, 0, R, 0, 5.3, 9.6, 20)]
    for i, d in enumerate([0.3, 0.48, 0.64, 0.8]):
        L = (1 - d) * R * 0.62 * rng.uniform(0.85, 1.1)
        bx, by = d * R, 0
        a = math.radians(60)
        ex, ey = bx + L * math.cos(a), by + L * math.sin(a)
        t0 = 10.2 + i * 0.55
        segs.append((bx, by, ex, ey, t0, t0 + 2.0, 13))
        for j, f in enumerate([0.4, 0.72]):
            sx, sy = bx + f * L * math.cos(a), by + f * L * math.sin(a)
            sl = L * 0.32 * (1 - 0.3 * j)
            st = t0 + 2.0 + j * 0.5
            segs.append((sx, sy, sx + sl, sy, st, st + 1.4, 8))
    # tip diamond
    segs.append((R * 0.9, 0, R * 0.96, R * 0.05, 9.4, 10.2, 8))
    return segs


ARM = build_arm()


def hexagon(cr, x, y, r, rot=0):
    cr.new_path()
    for k in range(6):
        a = rot + k * math.pi / 3
        (cr.move_to if k == 0 else cr.line_to)(x + r * math.cos(a), y + r * math.sin(a))
    cr.close_path()


def crystal(cr, t, glow=0.0, spin=0.0):
    cr.save(); cr.translate(C0X, C0Y); cr.rotate(spin)
    passes = [(3.2, 0.10), (2.0, 0.22), (1.0, 1.0)] if glow > 0 else [(1.0, 1.0)]
    for wmul, al in passes:
        for k in range(6):
            cr.save(); cr.rotate(k * math.pi / 3)
            if glow > 0:
                h = (k / 6 + t * 0.15) % 1
                rgb = colorsys.hsv_to_rgb(h, 0.65 * glow, 1)
            else:
                rgb = (0.85, 0.95, 1.0)
            for m in (1, -1):
                for (x0, y0, x1, y1, t0, t1, w) in ARM:
                    p = ease_out((t - t0) / (t1 - t0))
                    if p <= 0:
                        continue
                    cr.move_to(x0, m * y0); cr.line_to(x0 + (x1 - x0) * p, m * (y0 + (y1 - y0) * p))
                    ww = w * wmul * (1 + 0.6 * glow)
                    cr.set_line_width(ww); cr.set_line_cap(cairo.LINE_CAP_ROUND)
                    if wmul == 1.0 and glow > 0:
                        cr.set_source_rgba(min(1, rgb[0] + .3 * glow), min(1, rgb[1] + .3 * glow), min(1, rgb[2] + .3 * glow), al)
                    else:
                        cr.set_source_rgba(rgb[0], rgb[1], rgb[2], al)
                    cr.stroke()
            cr.restore()
        # central plate
        hp = ease_back((t - 1.6) / 2.6)
        if hp > 0:
            hexagon(cr, 0, 0, 70 * hp)
            cr.set_source_rgba(0.75, 0.9, 1, 0.35 * al); cr.fill_preserve()
            cr.set_source_rgba(1, 1, 1, al); cr.set_line_width(8 * wmul); cr.stroke()
            hexagon(cr, 0, 0, 38 * hp, math.pi / 6)
            cr.set_line_width(4 * wmul); cr.stroke()
    cr.restore()


def frame(cr, t):
    g = max(0.0, min(1.0, (t - GLOW) / 0.8))
    bg_gradient(cr, "#0b1d3a" if g == 0 else "#1a0b3a", "#020617")
    # glow bloom
    if g > 0:
        rg = cairo.RadialGradient(C0X, C0Y, 40, C0X, C0Y, 700)
        h = (t * 0.15) % 1
        r_, g_, b_ = colorsys.hsv_to_rgb(h, 0.6, 1)
        rg.add_color_stop_rgba(0, r_, g_, b_, 0.35 * g); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(rg); cr.paint()
    snowfall(cr, t, 50, seed=5, alpha=0.25 + 0.3 * g)
    brand(cr)
    progress_bar(cr, t / DUR, "#7dd3fc")
    spin = 0.04 * math.sin(t * 0.7) + (0.5 * (t - GLOW) if g > 0 else 0)
    scale = 1 + 0.05 * g + 0.04 * math.sin(t * 6) * g
    cr.save(); cr.translate(C0X, C0Y); cr.scale(scale, scale); cr.translate(-C0X, -C0Y)
    crystal(cr, t, g, spin)
    cr.restore()
    # flash at glow-up
    if GLOW <= t < GLOW + 0.5:
        cr.set_source_rgba(1, 1, 1, 0.8 * (1 - (t - GLOW) / 0.5)); cr.paint()
    # burst of mini flakes after glow
    if t > GLOW:
        rng = np.random.RandomState(2)
        for i in range(36):
            a = rng.rand() * 2 * math.pi; sp = 300 + rng.rand() * 500
            d = sp * (t - GLOW)
            x, y = C0X + d * math.cos(a), C0Y + d * math.sin(a)
            if -50 < x < W + 50 and -50 < y < H + 50:
                h = (i / 36 + t * 0.2) % 1
                rr, gg, bb = colorsys.hsv_to_rgb(h, 0.5, 1)
                snowflake(cr, x, y, 18 + 14 * rng.rand(), "#%02x%02x%02x" % (int(rr * 255), int(gg * 255), int(bb * 255)), 0.9)
    # captions
    if t < 1.6:
        p = ease_back(t / 0.45)
        text(cr, "SNOWFLAKE", CX, 260, 104 * clamp(p), "#ffffff", outline=10)
        text(cr, "GLOW UP", CX, 380, 120 * clamp(p), "#7dd3fc", outline=11)
        text(cr, "Wait for the end...", CX, 1380, 60, "#ffffff", outline=7, alpha=clamp(t / 0.5))
        rp = 0.5 + 0.5 * math.sin(t * 8)
        hexagon(cr, C0X, C0Y, 18 + 6 * rp); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()
    elif t < GLOW - 1.4:
        st = [s for s in STAGES if s[0] <= t][-1]
        lt = t - st[0]
        p = ease_back(lt / 0.4)
        rrect(cr, CX - 170, 200 - 40 * (1 - clamp(p)), 340, 80, 40); cr.set_source_rgba(*hexc("#7dd3fc")); cr.fill()
        text(cr, st[1], CX, 240 - 40 * (1 - clamp(p)), 48, "#0b1d3a")
        text_block(cr, st[2], CX, 1360, 56, "#ffffff", maxw=820, outline=7, alpha=clamp(lt / 0.4))
    elif t < GLOW:
        k = int((t - (GLOW - 1.4)) / 0.4667)
        n = ["3", "2", "1"][min(2, k)]
        lt = (t - (GLOW - 1.4)) % 0.4667
        text(cr, "GLOW UP IN", CX, 240, 64, "#ffd23f", outline=8)
        text(cr, n, CX, 1380, 170 * ease_back(lt / 0.25), "#ffffff", outline=12)
    elif t < 22.0:
        p = ease_back((t - GLOW - 0.3) / 0.5)
        if p > 0:
            text(cr, "GLOWED UP", CX, 250, 110 * clamp(p, 0, 1.1), "#ffffff", outline=12,
                 outline_color="#7c3aed")
            text(cr, "No two snowflakes look exactly alike", CX, 1380, 48, "#ffffff", outline=6, maxw=860,
                 alpha=clamp((t - GLOW - 1.0) / 0.5))
    else:
        et = t - 22.0
        text(cr, "Rate the glow up", CX, 240, 80, "#ffffff", outline=9)
        for i in range(5):
            bx = CX - 340 + i * 170
            p = ease_back((et - i * 0.08) / 0.3)
            rrect(cr, bx - 65, 1310, 130, 120, 28)
            cr.set_source_rgba(*hexc(["#60a5fa", "#a78bfa", "#f472b6", "#fbbf24", "#4ade80"][i], clamp(p))); cr.fill()
            text(cr, str(2 * i + 2), bx, 1370, 54 * clamp(p), "#111111")
        text(cr, "out of 10 in the comments!", CX, 1490, 46, "#ffd23f", outline=6)


def build_audio():
    tr = Track(DUR)
    tr.music(bpm=96, vol=0.07, drums=False, end=GLOW,
             chords=[[261.63, 329.63, 392.0], [220.0, 277.18, 329.63], [246.94, 293.66, 369.99], [196.0, 246.94, 293.66]])
    tr.add(0, chime_up(0.25))
    rng = random.Random(3)
    scale = [1046.5, 1174.7, 1318.5, 1568, 1760, 2093, 2349]
    seen = sorted(set(round(s[4], 2) for s in ARM))
    for t0 in seen:
        tr.add(t0, bell(rng.choice(scale), 0.6, 0.12))
    for st, _, _ in STAGES:
        tr.add(st, whoosh(0.35, 0.2))
    tr.add(1.6, bell(784, 1.2, 0.2))
    # riser + countdown
    n = int(1.4 * SR); tt = np.arange(n) / SR
    riser = np.random.RandomState(1).randn(n) * (tt / 1.4) ** 2 * 0.12
    tr.add(GLOW - 1.4, np.convolve(riser, np.ones(6) / 6, mode="same"))
    for k in range(3):
        tr.add(GLOW - 1.4 + k * 0.4667, tick(0.35))
    tr.add(GLOW, kick(0.7)); tr.add(GLOW, chime_up(0.4)); tr.add(GLOW, whoosh(0.6, 0.35))
    tr.music(bpm=124, vol=0.09, start=GLOW, chords=[[261.63, 329.63, 392.0], [293.66, 369.99, 440.0],
                                                    [220.0, 277.18, 329.63], [246.94, 311.13, 369.99]])
    for k in range(14):
        tr.add(GLOW + 0.3 + k * 0.28, bell(rng.choice(scale) * 1.0, 0.5, 0.08))
    tr.add(22.0, ding(0.35))
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[1])
