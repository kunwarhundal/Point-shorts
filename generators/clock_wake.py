"""Poińt Physics #13 (Tick Tock Day): light all 60 minute marks of a clock before the second hand hits
midnight. Hour marks release a new ball. Sim: clock_wake.c (seed 44, speed 720, hand 250, start :38).
Look: art-deco night — black-teal wall with slowly turning gold sunburst, brass bezel, ivory enamel dial
with roman numerals, jewel-coloured glass balls, crimson ticking second hand, Cardo.
usage: python3 clock_wake.py frames.txt events.txt out.mp4 [stills_dir t1,t2,...]
"""
import sys, math, os
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, text, rrect, clamp, ease_out, ease_back

pl.FONT = "Cardo"
CX, CY = 500, 900
RM, RB, HL = 345, 16, 250
S0 = 38
DEAD = 60 - S0                     # second hand reaches XII at t = 22.0

FR = []
for l in open(sys.argv[1]):
    v = l.split(); n = int(v[1])
    FR.append((float(v[0]), [(float(v[2 + 2 * i]), float(v[3 + 2 * i])) for i in range(n)]))
EV = [l.split() for l in open(sys.argv[2])]
LIT = {int(e[2]): float(e[0]) for e in EV if e[0] and e[1] == "L"}
LITT = sorted(LIT.values())
SPAWN = sorted((float(e[0]), int(e[2])) for e in EV if e[1] == "S")
TFULL = next(float(e[0]) for e in EV if e[1] == "F")
SPARE = DEAD - TFULL
DUR = round(DEAD + 1.9, 2)

MA = [-math.pi / 2 + i * 2 * math.pi / 60 for i in range(60)]
MXY = [(RM * math.cos(a), RM * math.sin(a)) for a in MA]
BALLC = ["#e0115f", "#1f6fff", "#10b981", "#9b5cff", "#ff8a00", "#00c2d1", "#ff3b3b", "#f5c400",
         "#ff5fb8", "#3dd68c", "#5b8cff", "#ff6a3d", "#c13bff", "#00a3ff", "#ffb020", "#ff2e88"]


def nlit(t):
    return sum(1 for x in LITT if x <= t)


def fi(t):
    return min(len(FR) - 1, int(t * FPS))


MILES = []
for k in (10, 20, 30, 40, 50, 55):
    if k <= len(LITT):
        MILES.append((LITT[k - 1], {10: "10 LIT", 20: "20!", 30: "HALF WAY!", 40: "40!", 50: "10 LEFT...", 55: "5 LEFT!"}[k]))
MILES.append((LITT[-2], "ONE LEFT..."))


# ---------------------------------------------------------------- drawing
def background(cr, t, glow):
    g = cairo.RadialGradient(CX, CY, 100, CX, CY, 1400)
    g.add_color_stop_rgba(0, *hexc("#12343a")); g.add_color_stop_rgba(1, *hexc("#050d10"))
    cr.set_source(g); cr.paint()
    # turning sunburst
    cr.save(); cr.translate(CX, CY); cr.rotate(t * 0.05)
    for k in range(36):
        a0 = k * 2 * math.pi / 36
        cr.move_to(0, 0); cr.arc(0, 0, 1700, a0, a0 + math.pi / 72); cr.close_path()
    cr.set_source_rgba(*hexc("#d4a84b", 0.07 + 0.08 * glow)); cr.fill()
    cr.restore()
    # deco frame lines
    cr.set_source_rgba(*hexc("#d4a84b", 0.55)); cr.set_line_width(3)
    for inset in (28, 42):
        rrect(cr, inset, inset, W - 2 * inset, H - 2 * inset, 8); cr.stroke()
    # stepped deco corners
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        ox, oy = (60 if sx > 0 else W - 60), (60 if sy > 0 else H - 60)
        for j in range(3):
            cr.move_to(ox, oy + sy * (30 + j * 22)); cr.line_to(ox + sx * (30 + j * 22), oy + sy * (30 + j * 22)); cr.line_to(ox + sx * (30 + j * 22), oy)
        cr.stroke()


def bezel(cr, glow):
    # outer brass ring
    g = cairo.LinearGradient(CX - 420, CY - 420, CX + 420, CY + 420)
    for s, c in ((0, "#fff1b8"), (0.25, "#d4a84b"), (0.5, "#8a6420"), (0.75, "#e9c46a"), (1, "#6b4a12")):
        g.add_color_stop_rgba(s, *hexc(c))
    cr.set_source(g); cr.arc(CX, CY, 418, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.35); cr.set_line_width(3); cr.arc(CX, CY, 396, 0, 2 * math.pi); cr.stroke()
    # knurl ticks on the bezel
    cr.set_source_rgba(*hexc("#5a3d0c", 0.6)); cr.set_line_width(3)
    for k in range(120):
        a = k * 2 * math.pi / 120
        cr.move_to(CX + 402 * math.cos(a), CY + 402 * math.sin(a)); cr.line_to(CX + 414 * math.cos(a), CY + 414 * math.sin(a))
    cr.stroke()
    # dial
    d = cairo.RadialGradient(CX - 90, CY - 120, 30, CX, CY, 392)
    d.add_color_stop_rgba(0, *hexc("#fffaf0")); d.add_color_stop_rgba(0.8, *hexc("#f1e6cc")); d.add_color_stop_rgba(1, *hexc("#d9c7a0"))
    cr.set_source(d); cr.arc(CX, CY, 392, 0, 2 * math.pi); cr.fill()
    if glow > 0:
        cr.set_source_rgba(*hexc("#ffcf5a", 0.25 * glow)); cr.arc(CX, CY, 392, 0, 2 * math.pi); cr.fill()
    # guilloche rings + roman numerals
    cr.set_source_rgba(*hexc("#b89a5e", 0.35)); cr.set_line_width(1.5)
    for rr in (120, 150, 180, 210):
        cr.arc(CX, CY, rr, 0, 2 * math.pi); cr.stroke()
    ROM = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for h in range(12):
        a = -math.pi / 2 + h * math.pi / 6
        text(cr, ROM[h], CX + 280 * math.cos(a), CY + 280 * math.sin(a), 52 if h else 60, "#3b2f22", alpha=0.55)
    # deco motto
    text(cr, "POIŃT", CX, CY + 125, 30, "#7a5a22", alpha=0.6)


def marks(cr, t):
    for i, (mx, my) in enumerate(MXY):
        x, y = CX + mx, CY + my
        hour = i % 5 == 0
        r = 19 if hour else 13.5
        lt = LIT.get(i)
        on = lt is not None and lt <= t
        if on:
            k = t - lt
            # glow
            gg = cairo.RadialGradient(x, y, 0, x, y, r * 3)
            gc = "#ffd34d" if hour else "#ffb02e"
            gg.add_color_stop_rgba(0, *hexc(gc, 0.75)); gg.add_color_stop_rgba(1, *hexc(gc, 0))
            cr.set_source(gg); cr.arc(x, y, r * 3, 0, 2 * math.pi); cr.fill()
            sc = 1 + 0.6 * math.exp(-k * 10)
            g = cairo.RadialGradient(x - r * 0.35, y - r * 0.35, 1, x, y, r * sc)
            g.add_color_stop_rgba(0, 1, 1, 0.92, 1); g.add_color_stop_rgba(1, *hexc("#ffb000" if hour else "#ff9a1f"))
            cr.set_source(g); cr.arc(x, y, r * sc, 0, 2 * math.pi); cr.fill()
            if k < 0.45:   # ring burst
                cr.set_source_rgba(*hexc("#ffcf3a", 1 - k / 0.45)); cr.set_line_width(5)
                cr.arc(x, y, r + 60 * ease_out(k / 0.45) * (1.6 if hour else 1), 0, 2 * math.pi); cr.stroke()
        else:
            g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, 1, x, y, r)
            g.add_color_stop_rgba(0, *hexc("#6d6155")); g.add_color_stop_rgba(1, *hexc("#2b241e"))
            cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
            if hour:
                cr.set_source_rgba(*hexc("#e9c46a")); cr.set_line_width(4); cr.arc(x, y, r - 2, 0, 2 * math.pi); cr.stroke()
                # tiny "+" inside: a new ball waits here
                cr.set_line_width(4); cr.move_to(x - 7, y); cr.line_to(x + 7, y); cr.move_to(x, y - 7); cr.line_to(x, y + 7); cr.stroke()


def hand(cr, ang):
    cr.save(); cr.translate(CX, CY); cr.rotate(ang)
    cr.set_source_rgba(0, 0, 0, 0.25); cr.save(); cr.translate(5, 7)
    rrect(cr, -44, -7, HL + 44, 14, 7); cr.fill(); cr.restore()
    cr.set_source_rgba(*hexc("#c1121f")); rrect(cr, -44, -7, HL + 44, 14, 7); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.3); rrect(cr, -40, -5, HL + 38, 4, 2); cr.fill()
    cr.set_source_rgba(*hexc("#c1121f")); cr.arc(-36, 0, 16, 0, 2 * math.pi); cr.fill()
    cr.restore()
    g = cairo.RadialGradient(CX - 8, CY - 8, 2, CX, CY, 27)
    g.add_color_stop_rgba(0, *hexc("#fff1b8")); g.add_color_stop_rgba(1, *hexc("#8a6420"))
    cr.set_source(g); cr.arc(CX, CY, 26, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#c1121f")); cr.arc(CX, CY, 9, 0, 2 * math.pi); cr.fill()


def balls(cr, t):
    i = fi(t)
    _, cur = FR[i]
    for b, (x, y) in enumerate(cur):
        col = BALLC[b % len(BALLC)]
        # trail
        for k in range(1, 6):
            j = i - k
            if j < 0:
                break
            pv = FR[j][1]
            if b >= len(pv):
                break
            px, py = pv[b]
            cr.set_source_rgba(*hexc(col, 0.22 * (1 - k / 6))); cr.arc(CX + px, CY + py, RB * (1 - k * 0.1), 0, 2 * math.pi); cr.fill()
        X, Y = CX + x, CY + y
        cr.set_source_rgba(0, 0, 0, 0.22); cr.arc(X + 4, Y + 6, RB, 0, 2 * math.pi); cr.fill()
        g = cairo.RadialGradient(X - 5, Y - 6, 1, X, Y, RB)
        g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(0.35, *hexc(col)); g.add_color_stop_rgba(1, *[c * 0.55 for c in hexc(col)[:3]], 1)
        cr.set_source(g); cr.arc(X, Y, RB, 0, 2 * math.pi); cr.fill()


def pill(cr, s, x, y, size, fill, ink, al=1.0, sc=1.0):
    cr.save(); cr.translate(x, y); cr.scale(sc, sc)
    cr.select_font_face(pl.FONT, 0, 1); cr.set_font_size(size)
    w = cr.text_extents(s)[2]
    rrect(cr, -w / 2 - 30, -size * 0.7, w + 60, size * 1.4, 14)
    cr.set_source_rgba(*hexc(fill, al)); cr.fill_preserve()
    cr.set_source_rgba(*hexc("#d4a84b", al)); cr.set_line_width(4); cr.stroke()
    text(cr, s, 0, 0, size, ink, alpha=al)
    cr.restore()


FW = []
rs = np.random.RandomState(5)
for k in range(9):
    FW.append((DEAD + 0.05 + k * 0.17, rs.uniform(110, 890), rs.uniform(250, 1450), ["#ffd34d", "#ff3b6b", "#4dd2ff", "#7cff8a", "#ffffff", "#c77dff"][k % 6]))


def fireworks(cr, t):
    for t0, x, y, col in FW:
        k = t - t0
        if k < 0 or k > 1.3:
            continue
        rr = np.random.RandomState(int(x))
        al = clamp(1 - k / 1.3)
        for j in range(34):
            a = j * 2 * math.pi / 34 + rr.uniform(-0.05, 0.05)
            sp = rr.uniform(220, 300)
            d = sp * (1 - math.exp(-k * 3)) / 1.0
            px, py = x + d * math.cos(a), y + d * math.sin(a) + 60 * k * k
            cr.set_source_rgba(*hexc(col, al)); cr.arc(px, py, 6 * (1 - k / 1.6), 0, 2 * math.pi); cr.fill()


def frame(cr, t):
    i = fi(t)
    ang = FR[i][0]
    if t >= DEAD:
        ang = -math.pi / 2 + 2 * math.pi   # XII
    n = nlit(t)
    full = t >= TFULL
    glow = clamp((t - TFULL) / 0.3) if full else n / 60 * 0.4
    shake = 0
    if DEAD <= t < DEAD + 0.5:
        shake = 10 * math.sin(t * 80) * (1 - (t - DEAD) / 0.5)
    cr.save(); cr.translate(shake, 0)
    background(cr, t, glow)
    bezel(cr, glow)
    marks(cr, t)
    balls(cr, t)
    hand(cr, ang)
    # +1 BALL pops from hour marks
    for ts, m in SPAWN:
        k = t - ts
        if 0 <= k < 0.9:
            mx, my = MXY[m]
            ux, uy = -mx / RM, -my / RM
            x, y = CX + mx + ux * 95, CY + my + uy * 95 - 40 * k
            pill(cr, "+1 BALL", x, y, 34, "#1a1206", "#ffd34d", al=clamp((0.9 - k) / 0.3), sc=ease_back(clamp(k * 5)))
    cr.restore()

    # top: hook
    hook_y = 225
    text(cr, "Light all 60 minutes", CX, hook_y, 74, "#fff3d1", outline=8, outline_color="#0b1a1d")
    text(cr, "before MIDNIGHT?", CX, hook_y + 88, 82, "#ffd34d", outline=8, outline_color="#0b1a1d")
    text(cr, "gold marks = +1 ball", CX, hook_y + 162, 36, "#e9d6a8", bold=False, alpha=0.9)

    # bottom HUD
    left = 60 - n
    y0 = 1405
    rrect(cr, 95, y0 - 62, 380, 124, 18); cr.set_source_rgba(*hexc("#0b1a1d", 0.85)); cr.fill_preserve()
    cr.set_source_rgba(*hexc("#d4a84b")); cr.set_line_width(4); cr.stroke()
    text(cr, "LEFT", 150, y0 - 2, 30, "#e9d6a8", align="left")
    pulse = 1.0
    if LITT and i > 0:
        last = max([x for x in LITT if x <= t], default=-9)
        pulse = 1 + 0.18 * math.exp(-(t - last) * 12)
    cr.save(); cr.translate(395, y0); cr.scale(pulse, pulse)
    text(cr, str(left) if not full else "0", 0, 0, 92, "#ffd34d" if left > 5 else "#ff5a5a")
    cr.restore()
    rem = max(0.0, DEAD - t)
    rrect(cr, 525, y0 - 62, 380, 124, 18); cr.set_source_rgba(*hexc("#0b1a1d", 0.85)); cr.fill_preserve()
    cr.set_source_rgba(*hexc("#c1121f" if rem < 5 and not full else "#d4a84b")); cr.set_line_width(4); cr.stroke()
    text(cr, "TO 12", 545, y0 - 2, 30, "#e9d6a8", align="left")
    tc = "#ffffff" if (rem > 5 or full) else ("#ff5a5a" if int(t * 4) % 2 == 0 else "#ffffff")
    text(cr, f"{rem:4.1f}s" if t < DEAD else "0.0s", 815, y0, 72, tc)
    nb = len(FR[i][1])
    text(cr, f"{nb} ball{'s' if nb > 1 else ''} in play", CX, 1500, 34, "#e9d6a8", bold=False, alpha=0.85)

    # milestone badges
    for ts, s in MILES:
        k = t - ts
        if 0 <= k < 1.3 and not full:
            pill(cr, s, CX, 1215 if "LEFT" not in s else 1215, 58, "#c1121f" if "LEFT" in s else "#1a1206", "#fff3d1" if "LEFT" in s else "#ffd34d",
                 al=clamp((1.3 - k) / 0.3), sc=ease_back(clamp(k * 4)))
    # payoff
    if full:
        k = t - TFULL
        if t < DEAD:
            pill(cr, "ALL 60 LIT!", CX, 1215, 70, "#ffd34d", "#1a1206", sc=ease_back(clamp(k * 4)))
        else:
            fireworks(cr, t)
            kk = t - DEAD
            pill(cr, f"MIDNIGHT! with {SPARE:.1f}s to spare", CX, 1215, 52, "#ffd34d", "#1a1206", sc=ease_back(clamp(kk * 4)))
    if t >= DEAD:
        cr.set_source_rgba(1, 0.95, 0.8, 0.6 * clamp(1 - (t - DEAD) / 0.25)); cr.paint()


# ---------------------------------------------------------------- audio
def marimba(f, vol, d=0.35):
    n = int(d * SR); tt = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 30)
    return w * np.exp(-tt * 9) * np.minimum(1, tt / 0.002) * vol


def wood(vol, f=900):
    n = int(0.06 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 70) * vol


def build_audio():
    tr = pl.Track(DUR)
    # swing-ish deco bed in A minor -> brighter, builds
    ch = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]]
    tr.music(bpm=120, chords=ch, start=0, end=8.0, vol=0.06, drums=True, bells=False)
    tr.music(bpm=120, chords=ch, start=8.0, end=TFULL, vol=0.075, drums=True, bells=True)
    # tick-tock every second; louder in the last 5 s
    for k in range(DEAD + 1):
        if k >= DEAD:
            break
        v = 0.16 if DEAD - k > 5 else 0.3
        tr.add(k, wood(v, 1500 if k % 2 == 0 else 1100))
    # lit notes climb a pentatonic scale
    scale = [0, 2, 4, 7, 9]
    for j, tl in enumerate(LITT):
        step = int(j / 60 * 15)
        semi = scale[step % 5] + 12 * (step // 5)
        tr.add(tl, marimba(330 * 2 ** (semi / 12), 0.26))
    for ts, m in SPAWN:
        tr.add(ts, pl.bell(1318.5, 0.6, 0.12)); tr.add(ts, pl.pop(0.18))
    last = -1
    for e in EV:
        tt = float(e[0])
        if e[1] in ("W", "B", "H") and tt - last > 0.045 and tt < TFULL:
            last = tt
            tr.add(tt, wood(0.05 if e[1] == "W" else 0.08, 700 if e[1] == "W" else (520 if e[1] == "B" else 300)))
    # riser through the last stretch
    r0 = 17.0; n = int((TFULL - r0) * SR); tt = np.arange(n) / SR; L = TFULL - r0
    f = 180 * 2 ** (tt / L * 2)
    tr.add(r0, np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / L) ** 2 * 0.1)
    tr.add(TFULL, pl.chime_up(0.3))
    # midnight bong + fireworks
    tr.add(DEAD, pl.kick(0.7)); tr.add(DEAD, pl.bell(196, 1.9, 0.45)); tr.add(DEAD, pl.bell(392, 1.6, 0.2))
    for t0, x, y, col in FW:
        tr.add(t0, pl.noise(0.25, 0.18, 0.06))
        rsn = np.random.RandomState(int(x))
        for q in range(8):
            tr.add(t0 + 0.15 + rsn.uniform(0, 0.5), pl.noise(0.02, 0.07, 0.008))
    tr.music(bpm=120, chords=[[261.63, 329.63, 392.0], [349.23, 440.0, 523.25]], start=DEAD + 0.1, end=DUR, vol=0.07, drums=True)
    return tr


if __name__ == "__main__":
    if len(sys.argv) > 4:
        out = sys.argv[4]; os.makedirs(out, exist_ok=True)
        for tv in [float(v) for v in sys.argv[5].split(",")]:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
            frame(cr, tv); s.write_to_png(f"{out}/t{tv:05.2f}.png")
        print("DUR", DUR, "TFULL", TFULL, "SPARE", SPARE, "MILES", MILES)
    else:
        pl.render(frame, DUR, build_audio(), sys.argv[3])
        print("DUR", DUR)
