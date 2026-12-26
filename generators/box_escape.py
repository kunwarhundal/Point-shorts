"""Poińt Physics #10: every ball that escapes the spinning box = 2 new balls; the flaps are closing.
Can it reach 500 first?  Sim: box_escape.c (args: speed 1200, gap 200, close 26 s, goal 500, seed 8).
Look: ink-navy night with a warm spotlight, kraft cardboard box with packing tape, candy-coloured balls,
Open Sans. usage: python3 box_escape.py sim.bin events.txt out.mp4
"""
import sys, math, struct
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, hexc, text, rrect, clamp, ease_out, ease_back

pl.FONT = "Open Sans"
BX, BY = 500, 950          # box centre on screen
HS = 300
COLS = ["#ff4d6d", "#ffb703", "#3ddc97", "#4cc9f0", "#b388ff", "#ff8fab"]
CRGB = [hexc(c) for c in COLS]

def load(path):
    raw = open(path, "rb").read(); off = 0; frames = []
    while off < len(raw):
        th, gap, nin, esc, burst, cnt = struct.unpack_from("6f", raw, off); off += 24
        cnt = int(cnt)
        arr = np.frombuffer(raw, dtype=np.float32, count=cnt * 4, offset=off).reshape(cnt, 4); off += cnt * 16
        frames.append((th, gap, int(nin), int(esc), burst, arr))
    return frames

FR = load(sys.argv[1]) if len(sys.argv) > 1 else None
EV = [l.split() for l in open(sys.argv[2])] if len(sys.argv) > 2 else []
TGOAL = next((float(e[0]) for e in EV if e[1] == "G"), 22.77)
DUR = round(TGOAL + 2.6, 2)
MILESTONES = [10, 50, 100, 200, 300, 400, 450, 490]
# time each milestone is first reached
MT = {}
for e in EV:
    if e[1] == "E":
        c = int(e[2])
        for m in MILESTONES:
            if c >= m and m not in MT:
                MT[m] = float(e[0])

def background(cr, t):
    cr.set_source_rgb(*hexc("#0d1b2a")[:3]); cr.paint()
    g = cairo.RadialGradient(BX, BY - 80, 60, BX, BY - 80, 900)
    g.add_color_stop_rgba(0, *hexc("#2b4a6f", 0.95)); g.add_color_stop_rgba(0.55, *hexc("#16283d", 0.7))
    g.add_color_stop_rgba(1, *hexc("#0d1b2a", 0))
    cr.set_source(g); cr.paint()
    # faint dotted floor grid
    cr.set_source_rgba(1, 1, 1, 0.06)
    for yy in range(80, H, 60):
        for xx in range(30, W, 60):
            cr.arc(xx + (yy // 60 % 2) * 30, yy, 2.2, 0, 2 * math.pi); cr.fill()

def seg(cr, x1, y1, x2, y2, w, fill, edge):
    cr.set_line_cap(cairo.LINE_CAP_BUTT)
    cr.move_to(x1, y1); cr.line_to(x2, y2)
    cr.set_line_width(w + 6); cr.set_source_rgba(*hexc(edge)); cr.stroke()
    cr.move_to(x1, y1); cr.line_to(x2, y2)
    cr.set_line_width(w); cr.set_source_rgba(*hexc(fill)); cr.stroke()

def draw_box(cr, th, gap, burst):
    cr.save(); cr.translate(BX, BY); cr.rotate(th)
    k = 0 if burst < 0 else ease_out(burst / 0.7)
    o = HS + 14       # wall centre line
    # soft shadow
    cr.set_source_rgba(0, 0, 0, 0.35 * (1 - k)); rrect(cr, -o - 6, -o + 14, 2 * o + 12, 2 * o + 12, 18); cr.set_line_width(30); cr.stroke()
    walls = [((-o, o), (o, o)), ((o, -o), (o, o)), ((-o, -o), (-o, o))]
    for i, ((x1, y1), (x2, y2)) in enumerate(walls):
        cr.save()
        if k > 0:
            d = [(0, 1), (1, 0), (-1, 0)][i]
            cr.translate(d[0] * 700 * k, d[1] * 700 * k); cr.rotate((i - 1) * 1.2 * k)
        seg(cr, x1, y1, x2, y2, 26, "#c8955c", "#6b4423")
        # corrugation lines
        cr.set_source_rgba(0.42, 0.27, 0.14, 0.35); cr.set_line_width(2)
        n = 18
        for j in range(n):
            f = (j + 0.5) / n
            px, py = x1 + (x2 - x1) * f, y1 + (y2 - y1) * f
            if x1 == x2: cr.move_to(px - 11, py); cr.line_to(px + 11, py)
            else: cr.move_to(px, py - 11); cr.line_to(px, py + 11)
        cr.stroke()
        # packing tape across the bottom wall
        if i == 0:
            cr.set_source_rgba(*hexc("#e9d8a6", 0.85)); cr.rectangle(-60, o - 15, 120, 30); cr.fill()
        cr.restore()
    # top flaps: from corners to +-gap (box frame), slightly lighter cardboard
    for s in (-1, 1):
        cr.save()
        if k > 0:
            cr.translate(s * 500 * k, -800 * k); cr.rotate(s * 2.5 * k)
        x_in = s * max(gap, 0)
        seg(cr, s * (o + 13), -o, x_in, -o, 26, "#ddb27a", "#6b4423")
        # flap edge stripe
        cr.set_source_rgba(*hexc("#ff6b35")); cr.arc(x_in, -o, 8, 0, 2 * math.pi); cr.fill()
        cr.restore()
    cr.restore()

def draw_balls(cr, arr, th):
    if len(arr) == 0: return
    r = 11
    for ci in range(6):
        sel = arr[arr[:, 2] == ci]
        if len(sel) == 0: continue
        cr.set_source_rgba(*CRGB[ci])
        for x, y, c, s in sel:
            cr.arc(BX + x, BY + y, r, 0, 2 * math.pi); cr.new_sub_path()
        cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.7)
    for x, y, c, s in arr:
        cr.arc(BX + x - 3.5, BY + y - 3.5, 3.4, 0, 2 * math.pi); cr.new_sub_path()
    cr.fill()

def counter(cr, nin, t):
    goal = TGOAL <= t
    # pulse at milestones
    pulse = 0
    for m, mt in MT.items():
        if 0 <= t - mt < 0.35: pulse = max(pulse, 1 - (t - mt) / 0.35)
    if goal: pulse = max(pulse, clamp(1 - (t - TGOAL) / 0.5))
    size = 150 * (1 + 0.18 * pulse)
    col = "#ffd166" if not goal else "#3ddc97"
    if not goal and nin >= 450: col = "#ff5d73" if int(t * 6) % 2 == 0 else "#ffd166"
    s = f"{min(nin, 500)}"
    pl.FONT = "Open Sans"
    w = text(cr, s, 470, 430, size, col, align="right", outline=10, outline_color="#0d1b2a")
    text(cr, "/ 500", 490, 448, 78, "#ffffff", align="left", outline=8, outline_color="#0d1b2a", alpha=0.9)

def gap_meter(cr, gap, t):
    y = 1480
    frac = clamp(gap / 200) if t < TGOAL else 0
    text(cr, "THE FLAPS ARE CLOSING", 500, y - 50, 34, "#e9d8a6", alpha=0.95)
    cr.set_source_rgba(1, 1, 1, 0.12); rrect(cr, 120, y - 14, 760, 28, 14); cr.fill()
    col = "#3ddc97" if frac > 0.45 else ("#ffd166" if frac > 0.2 else "#ff5d73")
    if t >= TGOAL: return
    w = 760 * frac
    cr.set_source_rgba(*hexc(col)); rrect(cr, 500 - w / 2, y - 14, max(w, 6), 28, 14); cr.fill()

CONF = np.random.RandomState(5).rand(160, 5)

def frame(cr, t):
    fi = min(int(round(t * FPS)), len(FR) - 1) if FR else 0
    th, gap, nin, esc, burst, arr = FR[fi] if FR else (0.3, 200, 1, 0, -1, np.zeros((0, 4)))
    background(cr, t)
    # balls behind box walls look fine; draw box after inside balls, falling balls on top
    inside = arr[arr[:, 3] == 0]; outside = arr[arr[:, 3] == 1]
    draw_balls(cr, inside, th)
    draw_box(cr, th, gap, burst)
    draw_balls(cr, outside, th)
    # header
    text(cr, "1 ESCAPE = 2 NEW BALLS", 500, 175, 46, "#ffd166", outline=8, outline_color="#0d1b2a")
    text(cr, "Can it reach 500 before", 500, 250, 64, "#ffffff", outline=9, outline_color="#0d1b2a")
    text(cr, "the box closes?", 500, 322, 64, "#ffffff", outline=9, outline_color="#0d1b2a")
    counter(cr, nin, t)
    gap_meter(cr, gap, t)
    # milestone badge
    for m in MILESTONES:
        if m in MT and 0 <= t - MT[m] < 1.1 and t < TGOAL:
            a = clamp(1 - (t - MT[m] - 0.7) / 0.4); sc = ease_back((t - MT[m]) / 0.25)
            label = {450: "50 TO GO!", 490: "10 MORE!"}.get(m, f"{m}!")
            cr.save(); cr.translate(800, 560); cr.rotate(0.12); cr.scale(sc, sc)
            cr.set_source_rgba(*hexc("#ff6b35", a)); rrect(cr, -110, -42, 220, 84, 20); cr.fill()
            text(cr, label, 0, 0, 44, "#ffffff", alpha=a, maxw=200)
            cr.restore()
    if t >= TGOAL:
        dt = t - TGOAL
        for i in range(len(CONF)):
            a, b, c, d, e = CONF[i]
            x = 60 + a * 880 + 60 * math.sin(dt * 3 + e * 6)
            y = 380 + (b - 0.5) * 300 - 900 * dt * (0.6 + c) * math.exp(-dt * 1.2) + 500 * dt * dt
            cr.save(); cr.translate(x, y); cr.rotate(dt * 6 * (d - 0.5) * 4)
            cr.set_source_rgba(*CRGB[i % 6]); cr.rectangle(-9, -5, 18, 10); cr.fill(); cr.restore()
        sc = ease_back(dt / 0.35)
        cr.save(); cr.translate(500, 900); cr.scale(sc, sc)
        text(cr, "500!", 0, 0, 260, "#3ddc97", outline=16, outline_color="#0d1b2a")
        cr.restore()
        if dt > 0.9:
            a = clamp((dt - 0.9) / 0.25)
            text(cr, "Made it with a 2-ball gap left", 500, 1110, 52, "#ffffff", alpha=a, outline=8, outline_color="#0d1b2a")

def audio():
    tr = pl.Track(DUR)
    # music bed that speeds up
    ch = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [261.63, 329.63, 392.0], [196.0, 246.94, 293.66]]
    tr.music(bpm=112, chords=ch, start=0, end=8.57, vol=0.07, bells=False)
    tr.music(bpm=126, chords=ch, start=8.57, end=16.2, vol=0.08, bells=False)
    tr.music(bpm=140, chords=ch, start=16.2, end=TGOAL, vol=0.09, bells=False)
    penta = [523.25, 587.33, 659.25, 783.99, 880.0]
    last = -1; k = 0
    for e in EV:
        t, kind = float(e[0]), e[1]
        if kind == "E":
            if t - last < 0.028: continue
            last = t; c = int(e[2])
            f = penta[k % 5] * (2 ** ((k // 5) % 3)); k += 1
            v = 0.16 if c < 100 else 0.11
            tr.add(t, pl.tone(f, 0.25, v, 0.002, 0.08, "tri") + pl.tone(f * 2, 0.25, v * 0.3, 0.002, 0.05))
        elif kind == "W":
            tr.add(t, pl.tone(240, 0.08, 0.10, 0.001, 0.03, "sine")); tr.add(t, pl.noise(0.04, 0.05, 0.01))
    # riser into the finish
    n = int((TGOAL - 17.5) * pl.SR); tt = np.arange(n) / pl.SR
    f = 200 + 900 * (tt / tt[-1]) ** 2
    rise = np.sin(2 * np.pi * np.cumsum(f) / pl.SR) * (tt / tt[-1]) ** 2 * 0.08
    rise += np.convolve(np.random.RandomState(3).randn(n), np.ones(8) / 8, "same") * (tt / tt[-1]) ** 3 * 0.12
    tr.add(17.5, rise)
    # heartbeat in the last stretch
    hb = 19.5
    while hb < TGOAL - 0.2:
        tr.add(hb, pl.kick(0.35)); tr.add(hb + 0.16, pl.kick(0.25)); hb += 0.6
    # payoff
    tr.add(TGOAL, pl.kick(0.8)); tr.add(TGOAL, pl.noise(1.2, 0.35, 0.4, hp=False))
    tr.add(TGOAL + 0.02, pl.chime_up(0.3))
    for i, fq in enumerate([523.25, 659.25, 783.99, 1046.5]):
        tr.add(TGOAL + 0.1, pl.bell(fq, 2.2, 0.16))
    tr.music(bpm=140, chords=[[261.63, 329.63, 392.0]], start=TGOAL + 0.15, end=DUR, vol=0.06, drums=False)
    return tr

if __name__ == "__main__" and len(sys.argv) > 3:
    print("dur", DUR, "goal", TGOAL, "milestones", MT)
    pl.render(frame, DUR, audio(), sys.argv[3])
