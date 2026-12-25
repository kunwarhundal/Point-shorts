"""Poin't Physics #9: "12 balls, 1 spinning pocket. Which ball survives?"

Top-down round billiard table; a pocket slides around the rail and widens/speeds up as balls
sink. Last ball on the table wins. Sim: pocket_survivor.c (deterministic).
Style: smoky billiard hall — emerald felt under a hanging lamp, walnut rail with mother-of-pearl
sights, brass trim, classic numbered balls, Montserrat.

  gcc -O3 -march=native -ffast-math -o /tmp/pocket pocket_survivor.c -lm
  /tmp/pocket sim.bin 412 ev.txt 0.05 0.008 1.6
  python3 pocket_survivor.py sim.bin ev.txt out.mp4
"""
import sys, math, struct
import numpy as np
import cairocffi as cairo
import pointlib as P
from pointlib import hexc, text, clamp, ease_out, ease_back

P.FONT = "Montserrat"
W, H, FPS, SR = P.W, P.H, P.FPS, P.SR
CX, CY = 500, 935
R, RAIL = 400, 452
BR = 34
N = 12

SOLID = {1: "#f7c31a", 2: "#1f4fd8", 3: "#e3262b", 4: "#6a2bb8", 5: "#f47a16", 6: "#14915a",
         7: "#8c1c22", 8: "#141414", 9: "#f7c31a", 10: "#1f4fd8", 11: "#e3262b", 12: "#6a2bb8"}


# ---------------------------------------------------------------- sim
def load(path):
    raw = open(path, "rb").read()
    rec = 4 * (2 + 3 * N)
    fr = []
    for o in range(0, len(raw) - rec + 1, rec):
        v = struct.unpack_from(f"{2 + 3 * N}f", raw, o)
        fr.append((v[0], v[1], np.array(v[2:]).reshape(N, 3)))
    return fr


def load_events(path):
    ev = []
    for ln in open(path):
        t, k, i, j, s = ln.split()
        ev.append((float(t), k, int(i), int(j), float(s)))
    return ev


FR = load(sys.argv[1]) if len(sys.argv) > 1 else None
EV = load_events(sys.argv[2]) if len(sys.argv) > 2 else []
SINKS = [(t, i, left) for t, k, i, left, s in EV if k == "S"]
TEND = SINKS[-1][0] if SINKS else 23.0
DUR = round(TEND + 2.6, 1)
WINNER = None
if SINKS:
    gone = {i for _, i, _ in SINKS}
    WINNER = [i for i in range(N) if i not in gone][0]
FINAL2_T = SINKS[-2][0] if len(SINKS) >= 2 else 99
FINALISTS = [i for i in range(N) if i not in {i for _, i, _ in SINKS[:-1]}] if SINKS else []

# rolling phase per ball (distance travelled) + heading
PHASE = np.zeros((len(FR), N)); HEAD = np.zeros((len(FR), N))
for f in range(1, len(FR)):
    d = FR[f][2][:, :2] - FR[f - 1][2][:, :2]
    PHASE[f] = PHASE[f - 1] + np.hypot(d[:, 0], d[:, 1])
    HEAD[f] = np.where(np.hypot(d[:, 0], d[:, 1]) > 0.5, np.arctan2(d[:, 1], d[:, 0]), HEAD[f - 1])

# near misses: rail hits just outside the pocket mouth
NEAR = []
for t, k, i, j, s in EV:
    if k != "W":
        continue
    f = min(len(FR) - 1, int(t * FPS))
    phi, hw, b = FR[f]
    a = math.atan2(b[i, 1], b[i, 0])
    da = abs(math.remainder(a - phi, 2 * math.pi))
    if hw < da < hw + 0.22 and (not NEAR or t - NEAR[-1][0] > 1.6) and t < TEND:
        if all(abs(t - st) > 0.8 for st, _, _ in SINKS):
            NEAR.append((t, i))


def frame_at(t):
    return FR[min(len(FR) - 1, int(round(t * FPS)))], min(len(FR) - 1, int(round(t * FPS)))


# ---------------------------------------------------------------- drawing helpers
rng = np.random.RandomState(4)
DUST = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1, 3), rng.uniform(0, 6)) for _ in range(40)]
CONF = [(rng.uniform(-1, 1), rng.uniform(-1.4, -0.3), rng.choice(list(SOLID.values())[:7]), rng.uniform(0, 6),
         rng.uniform(8, 16)) for _ in range(120)]


def background(cr, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc("#1a0f0c")); g.add_color_stop_rgba(1, *hexc("#0b0605"))
    cr.set_source(g); cr.paint()
    # wallpaper pinstripes
    cr.set_source_rgba(1, 0.85, 0.6, 0.035)
    for x in range(0, W, 36):
        cr.rectangle(x, 0, 3, H); cr.fill()
    # lamp light pool
    rg = cairo.RadialGradient(CX, CY - 40, 60, CX, CY, 900)
    rg.add_color_stop_rgba(0, 1, 0.86, 0.55, 0.30); rg.add_color_stop_rgba(0.55, 1, 0.7, 0.35, 0.08)
    rg.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(rg); cr.paint()
    # dust in the lamp light
    for x, y, s, ph in DUST:
        yy = (y - 12 * t) % H
        a = 0.18 * (0.5 + 0.5 * math.sin(t * 1.3 + ph))
        cr.set_source_rgba(1, 0.9, 0.7, a); cr.arc(x + 10 * math.sin(t * 0.4 + ph), yy, s, 0, 2 * math.pi); cr.fill()


def table(cr, phi, hw, glow, heat):
    # shadow
    rg = cairo.RadialGradient(CX, CY + 30, RAIL - 20, CX, CY + 30, RAIL + 60)
    rg.add_color_stop_rgba(0, 0, 0, 0, 0.7); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(rg); cr.arc(CX, CY + 30, RAIL + 60, 0, 2 * math.pi); cr.fill()
    # brass outer trim
    cr.set_source_rgba(*hexc("#c9a24a")); cr.arc(CX, CY, RAIL + 10, 0, 2 * math.pi); cr.fill()
    # walnut rail
    lg = cairo.LinearGradient(CX - RAIL, CY - RAIL, CX + RAIL, CY + RAIL)
    lg.add_color_stop_rgba(0, *hexc("#7a3f1d")); lg.add_color_stop_rgba(0.5, *hexc("#4a2210"))
    lg.add_color_stop_rgba(1, *hexc("#2e1408"))
    cr.set_source(lg); cr.arc(CX, CY, RAIL, 0, 2 * math.pi); cr.fill()
    # wood grain rings
    cr.set_line_width(1.5)
    for k in range(6):
        cr.set_source_rgba(0, 0, 0, 0.12 + 0.03 * (k % 2))
        cr.arc(CX, CY, R + 8 + k * 7.5, 0, 2 * math.pi); cr.stroke()
    # heat glow on rail as things speed up
    if heat > 0:
        cr.set_source_rgba(1, 0.35, 0.1, 0.18 * heat); cr.set_line_width(RAIL - R)
        cr.arc(CX, CY, (R + RAIL) / 2, 0, 2 * math.pi); cr.stroke()
    # sights (mother of pearl diamonds)
    for k in range(18):
        a = k * 2 * math.pi / 18
        x, y = CX + (R + 26) * math.cos(a), CY + (R + 26) * math.sin(a)
        cr.save(); cr.translate(x, y); cr.rotate(a)
        cr.move_to(-7, 0); cr.line_to(0, -4); cr.line_to(7, 0); cr.line_to(0, 4); cr.close_path()
        cr.set_source_rgba(*hexc("#f3ead6")); cr.fill(); cr.restore()
    # cushion (dark green lip)
    cr.set_source_rgba(*hexc("#0b4a2c")); cr.arc(CX, CY, R + 6, 0, 2 * math.pi); cr.fill()
    # felt
    fg = cairo.RadialGradient(CX - 60, CY - 90, 30, CX, CY, R)
    fg.add_color_stop_rgba(0, *hexc("#1fa863")); fg.add_color_stop_rgba(0.7, *hexc("#11814a"))
    fg.add_color_stop_rgba(1, *hexc("#0a5c34"))
    cr.set_source(fg); cr.arc(CX, CY, R, 0, 2 * math.pi); cr.fill()
    # felt nap texture
    cr.set_source_rgba(1, 1, 1, 0.025)
    for k in range(0, 2 * R, 9):
        cr.rectangle(CX - R, CY - R + k, 2 * R, 2); cr.fill()
    # centre spot + logo-free ring
    cr.set_source_rgba(1, 1, 1, 0.22); cr.arc(CX, CY, 5, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(2); cr.set_source_rgba(1, 1, 1, 0.07); cr.arc(CX, CY, 150, 0, 2 * math.pi); cr.stroke()
    # pocket: dark mouth cut through cushion + rail
    a0, a1 = phi - hw, phi + hw
    cr.save()
    cr.new_path(); cr.arc(CX, CY, R + 44, a0, a1); cr.arc_negative(CX, CY, R - 6, a1, a0); cr.close_path()
    cr.set_source_rgba(*hexc("#050505")); cr.fill_preserve()
    cr.set_source_rgba(*hexc("#c9a24a")); cr.set_line_width(5); cr.stroke()
    # leather jaws
    for a in (a0, a1):
        cr.set_source_rgba(*hexc("#2a160b")); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(CX + (R - 4) * math.cos(a), CY + (R - 4) * math.sin(a))
        cr.line_to(CX + (R + 40) * math.cos(a), CY + (R + 40) * math.sin(a)); cr.stroke()
    # glow inside mouth
    if glow > 0:
        mx, my = CX + (R + 16) * math.cos(phi), CY + (R + 16) * math.sin(phi)
        rg = cairo.RadialGradient(mx, my, 0, mx, my, 120)
        rg.add_color_stop_rgba(0, 1, 0.8, 0.3, 0.75 * glow); rg.add_color_stop_rgba(1, 1, 0.5, 0.1, 0)
        cr.set_source(rg); cr.arc(mx, my, 120, 0, 2 * math.pi); cr.fill()
    cr.restore()
    # direction chevrons on the rail ahead of the pocket
    for k in range(3):
        a = phi + hw + 0.12 + k * 0.07
        x, y = CX + (R + 26) * math.cos(a), CY + (R + 26) * math.sin(a)
        cr.save(); cr.translate(x, y); cr.rotate(a + math.pi / 2)
        cr.move_to(-6, -8); cr.line_to(4, 0); cr.line_to(-6, 8)
        cr.set_source_rgba(1, 0.85, 0.4, 0.75 - 0.2 * k); cr.set_line_width(4); cr.stroke(); cr.restore()


def ball(cr, x, y, num, r=BR, phase=0.0, head=0.0, alpha=1.0, scale=1.0):
    r = r * scale
    cr.save(); cr.translate(x, y)
    # shadow
    cr.set_source_rgba(0, 0, 0, 0.35 * alpha); cr.arc(r * 0.18, r * 0.25, r, 0, 2 * math.pi); cr.fill()
    cr.new_path(); cr.arc(0, 0, r, 0, 2 * math.pi); cr.clip()
    col = SOLID[num]
    stripe = num >= 9
    cr.set_source_rgba(*hexc("#f6f1e4" if stripe else col, alpha)); cr.paint()
    # rolling: number disk slides along heading
    off = math.sin(phase / r) * r * 0.55
    ox, oy = off * math.cos(head), off * math.sin(head)
    if stripe:
        cr.save(); cr.translate(ox * 0.6, oy * 0.6); cr.rotate(head + math.pi / 2)
        cr.set_source_rgba(*hexc(col, alpha)); cr.rectangle(-r * 2, -r * 0.55, r * 4, r * 1.1); cr.fill()
        cr.restore()
    vis = 0.55 + 0.45 * math.cos(phase / r)
    cr.set_source_rgba(*hexc("#fbf8ef", alpha)); cr.arc(ox, oy, r * 0.48 * (0.75 + 0.25 * vis), 0, 2 * math.pi); cr.fill()
    cr.reset_clip()
    s = str(num)
    text(cr, s, ox, oy + 1, r * (0.52 if len(s) == 1 else 0.44) * (0.8 + 0.2 * vis), "#151515", alpha=alpha)
    # gloss
    rg = cairo.RadialGradient(-r * 0.35, -r * 0.45, 0, -r * 0.2, -r * 0.2, r * 1.15)
    rg.add_color_stop_rgba(0, 1, 1, 1, 0.75 * alpha); rg.add_color_stop_rgba(0.25, 1, 1, 1, 0.12 * alpha)
    rg.add_color_stop_rgba(0.7, 0, 0, 0, 0); rg.add_color_stop_rgba(1, 0, 0, 0, 0.4 * alpha)
    cr.set_source(rg); cr.arc(0, 0, r, 0, 2 * math.pi); cr.fill()
    cr.restore()


def pill(cr, x, y, w, h, fill, alpha=0.92):
    P.rrect(cr, x - w / 2, y - h / 2, w, h, h / 2)
    cr.set_source_rgba(*hexc(fill, alpha)); cr.fill()


def crown(cr, x, y, s, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-40, 20); cr.line_to(-46, -22); cr.line_to(-22, 2); cr.line_to(0, -32); cr.line_to(22, 2)
    cr.line_to(46, -22); cr.line_to(40, 20); cr.close_path()
    cr.set_source_rgba(*hexc("#ffd24a", alpha)); cr.fill_preserve()
    cr.set_source_rgba(*hexc("#a8701a", alpha)); cr.set_line_width(4); cr.stroke()
    for px, py in ((-46, -22), (0, -32), (46, -22)):
        cr.set_source_rgba(*hexc("#e3262b", alpha)); cr.arc(px, py, 6, 0, 2 * math.pi); cr.fill()
    cr.restore()


# ---------------------------------------------------------------- frame
def frame(cr, t):
    (phi, hw, b), fi = frame_at(t)
    gone_n = sum(1 for st, _, _ in SINKS if st <= t)
    left = N - gone_n
    last_sink = max([st for st, _, _ in SINKS if st <= t], default=-9)
    background(cr, t)
    # shake on sink
    sh = max(0, 1 - (t - last_sink) / 0.25) * 7
    cr.save(); cr.translate(sh * math.sin(t * 90), sh * math.cos(t * 77))
    glow = max(0, 1 - (t - last_sink) / 0.6)
    heat = clamp((gone_n - 4) / 7)
    table(cr, phi, hw, glow, heat)
    win = t >= TEND
    # balls
    for i in range(N):
        x, y, s = b[i]
        if s > 1.0 or (win and i == WINNER):
            continue
        a = 1.0 if s == 0 else max(0, 1 - s)
        sc = 1.0 if s == 0 else 1 - 0.35 * s
        ball(cr, CX + x, CY + y, i + 1, phase=PHASE[fi, i], head=HEAD[fi, i], alpha=a, scale=sc)
    # final-2 spotlight rings
    if FINAL2_T <= t < TEND:
        for i in FINALISTS:
            x, y, s = b[i]
            if s == 0:
                pul = 0.5 + 0.5 * math.sin(t * 10)
                cr.set_source_rgba(1, 0.85, 0.3, 0.5 + 0.4 * pul); cr.set_line_width(5)
                cr.arc(CX + x, CY + y, BR + 10 + 4 * pul, 0, 2 * math.pi); cr.stroke()
    # winner celebration
    if win and WINNER is not None:
        k = clamp((t - TEND) / 0.5)
        x, y, _ = b[WINNER]
        wx, wy = CX + x, CY + y
        tx, ty = CX, CY
        bx, by = wx + (tx - wx) * ease_out(k), wy + (ty - wy) * ease_out(k)
        # burst rays
        cr.save(); cr.translate(bx, by); cr.rotate(t * 0.8)
        for r_ in range(16):
            cr.rotate(2 * math.pi / 16)
            cr.move_to(0, 0); cr.line_to(500, -40); cr.line_to(500, 40); cr.close_path()
            cr.set_source_rgba(1, 0.85, 0.35, 0.10 * k); cr.fill()
        cr.restore()
        ball(cr, bx, by, WINNER + 1, phase=PHASE[fi, WINNER], head=HEAD[fi, WINNER], scale=1 + 1.6 * ease_back(k))
        crown(cr, bx, by - BR * (1 + 1.6 * ease_back(k)) - 30 * k, 1.2 * ease_back(clamp((t - TEND - 0.25) / 0.4)))
    cr.restore()
    # confetti
    if win:
        tt = t - TEND
        for dx, dy, col, ph, sz in CONF:
            x = CX + dx * 900 * tt
            y = CY - 200 + dy * 1300 * tt + 900 * tt * tt
            cr.save(); cr.translate(x, y); cr.rotate(ph + tt * 8)
            cr.set_source_rgba(*hexc(col)); cr.rectangle(-sz / 2, -sz / 4, sz, sz / 2); cr.fill(); cr.restore()

    # ---------------- HUD
    if not win:
        if t < FINAL2_T:
            text(cr, "WHICH BALL SURVIVES?", CX, 205, 70, "#fff6df", outline=10, outline_color="#1a0f0c", maxw=880)
            text(cr, "Pick a number before it sinks", CX, 285, 40, "#ffd24a", bold=False, outline=6, outline_color="#1a0f0c")
        else:
            k = ease_back(clamp((t - FINAL2_T) / 0.35))
            a, c = FINALISTS[0] + 1, FINALISTS[1] + 1
            text(cr, "FINAL 2", CX, 195, 86 * k + 1, "#ffd24a", outline=10, outline_color="#1a0f0c")
            text(cr, f"#{a}  vs  #{c}", CX, 288, 58 * k + 1, "#fff6df", outline=8, outline_color="#1a0f0c")
    else:
        k = ease_back(clamp((t - TEND - 0.2) / 0.4))
        text(cr, f"#{WINNER + 1} WINS!", CX, 230, 120 * k + 1, "#ffd24a", outline=12, outline_color="#1a0f0c")
        if t > TEND + 1.0:
            a = clamp((t - TEND - 1.0) / 0.3)
            text(cr, f"Did you pick #{WINNER + 1}?", CX, 1560 - 130, 54, "#fff6df", outline=8,
                 outline_color="#1a0f0c", alpha=a)
    # counter pill
    if not win:
        pop = max(0, 1 - (t - last_sink) / 0.3)
        pill(cr, CX, 400, 300 + 30 * pop, 78 + 8 * pop, "#e3262b" if pop > 0 else "#2b1810")
        text(cr, f"{left} LEFT", CX, 401, 48 + 6 * pop, "#ffffff")
    # "#N OUT" toast + near-miss toast
    for st, i, l in SINKS:
        if st <= t < st + 0.9 and st < TEND:
            k = clamp((t - st) / 0.15); a = clamp((st + 0.9 - t) / 0.25)
            ang = math.atan2(FR[min(len(FR) - 1, int(st * FPS))][2][i][1], FR[min(len(FR) - 1, int(st * FPS))][2][i][0])
            x = clamp(CX + (R + 10) * math.cos(ang) * 0.72, 220, 780)
            y = CY + (R + 10) * math.sin(ang) * 0.72
            text(cr, f"#{i + 1} OUT", x, y, 58 * ease_back(k) + 1, "#ffffff", outline=9, outline_color="#e3262b", alpha=a)
    for nt, i in NEAR:
        if nt <= t < nt + 0.7 and t < TEND:
            a = clamp((nt + 0.7 - t) / 0.25); k = clamp((t - nt) / 0.12)
            fb = FR[min(len(FR) - 1, int(nt * FPS))]
            ang = math.atan2(fb[2][i][1], fb[2][i][0])
            x = clamp(CX + R * math.cos(ang) * 0.68, 230, 770); y = CY + R * math.sin(ang) * 0.68
            text(cr, "SO CLOSE!", x, y, 50 * ease_back(k) + 1, "#ffd24a", outline=8, outline_color="#1a0f0c", alpha=a)
    # speed-up flags
    for st, i, l in SINKS:
        if l in (8, 5, 3) and st <= t < st + 1.1 and st < TEND:
            a = clamp((st + 1.1 - t) / 0.3)
            text(cr, "POCKET SPEEDS UP", CX, 1440, 38, "#ff8a3d", outline=6, outline_color="#1a0f0c", alpha=a)
    # sunk tray
    tray_y = 1478 if not win else 1478 + 300 * ease_out(clamp((t - TEND - 1.0) / 0.4))
    if tray_y < 1700:
        for k, (st, i, l) in enumerate(SINKS):
            if st + 0.35 <= t:
                pk = ease_back(clamp((t - st - 0.35) / 0.25))
                ball(cr, 120 + k * 76, tray_y, i + 1, r=26, scale=pk, alpha=0.95)


# ---------------------------------------------------------------- audio
def clack(vol, pitch=1.0):
    n = int(0.06 * SR); tt = np.arange(n) / SR
    w = (np.sin(2 * np.pi * 2600 * pitch * tt) * 0.6 + np.sin(2 * np.pi * 4100 * pitch * tt) * 0.3) * np.exp(-tt * 90)
    w += np.random.RandomState(int(pitch * 1000)).randn(n) * np.exp(-tt * 200) * 0.25
    return w * vol


def thud(vol):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 170 * tt) * np.exp(-tt * 40) + P.noise(0.12, 0.3, 0.015)[:n]) * vol


def sink_sound(vol=0.6):
    n = int(0.7 * SR); tt = np.arange(n) / SR
    f = 260 * np.exp(-tt * 3)
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5)
    rattle = np.zeros(n)
    for k in range(6):
        o = int((0.08 + 0.06 * k + 0.01 * k * k) * SR)
        c = clack(0.5 * 0.7 ** k, 0.55)
        rattle[o:o + len(c)] += c[:n - o]
    return (w * 0.8 + rattle) * vol


def build_audio():
    tr = P.Track(DUR)
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]]
    tr.music(bpm=116, chords=chords, start=0, end=FINAL2_T, vol=0.085, bells=False)
    # final duel: heartbeat + riser
    t = FINAL2_T
    while t < TEND:
        tr.add(t, P.kick(0.45)); tr.add(t + 0.22, P.kick(0.3))
        t += max(0.42, 0.8 - 0.12 * (t - FINAL2_T))
    n = int((TEND - FINAL2_T) * SR); tt = np.arange(n) / SR
    f = 200 + 600 * (tt / max(tt[-1], 1e-3)) ** 2
    riser = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / max(tt[-1], 1e-3)) * 0.07
    riser += np.convolve(np.random.RandomState(3).randn(n), np.ones(20) / 20, "same") * (tt / tt[-1]) ** 2 * 0.25
    tr.add(FINAL2_T, riser)
    # collisions (thin out bursts)
    last = {}
    for t, k, i, j, s in EV:
        if t > TEND:
            break
        if k == "B":
            if t - last.get("B", -1) < 0.03:
                continue
            last["B"] = t
            tr.add(t, clack(clamp(s / 1400, 0.08, 0.5), 0.9 + 0.03 * ((i + j) % 7)))
        elif k == "W":
            if t - last.get("W", -1) < 0.04:
                continue
            last["W"] = t
            tr.add(t, thud(clamp(s / 1600, 0.06, 0.35)))
        elif k == "S":
            tr.add(t, sink_sound(0.55 if t < TEND else 0.7))
            tr.add(t + 0.35, P.pop(0.25))
    for nt, i in NEAR:
        tr.add(nt, P.whoosh(0.35, 0.22))
    # payoff
    tr.add(TEND + 0.15, P.chime_up(0.35))
    tr.add(TEND + 0.15, P.kick(0.7))
    for k, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        tr.add(TEND + 0.2 + 0.11 * k, P.tone(f, 0.9, 0.16, 0.005, 0.5, "tri"))
    tr.add(TEND + 0.65, P.tone(1046.5, 1.4, 0.12, 0.01, 0.9, "tri"))
    tr.add(TEND + 0.65, P.tone(783.99, 1.4, 0.10, 0.01, 0.9, "tri"))
    for k in range(10):
        tr.add(TEND + 0.15 + 0.05 * k, P.noise(0.05, 0.12, 0.02))
    return tr


if __name__ == "__main__":
    if len(sys.argv) > 4:
        import os
        os.makedirs(sys.argv[4], exist_ok=True)
        for t in [float(v) for v in sys.argv[5].split(",")]:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); frame(cr, t)
            cr.set_source_rgba(1, 0, 1, 0.12); cr.rectangle(0, 1536, W, H - 1536); cr.fill()
            cr.rectangle(950, 0, W - 950, 1536); cr.fill()
            s.write_to_png(f"{sys.argv[4]}/s_{t:05.2f}.png")
        sys.exit()
    print("DUR", DUR, "winner", WINNER + 1, "final2", FINALISTS, "near", NEAR)
    P.render(frame, DUR, build_audio(), sys.argv[3])
