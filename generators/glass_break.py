"""Poińt Physics #8: "Can 1 ball break 50,000 HP of glass?"

A ring of 24 stained-glass panes. Every hit costs the glass 1 HP; a hit on a GOLD pane
splits the ball in two. Sim: glass_break.c (deterministic). Style: cathedral night,
jewel-tone stained glass + lead lines, cream pearl balls, Gelasio serif.

  gcc -O3 -march=native -ffast-math -o /tmp/glass glass_break.c -lm
  /tmp/glass sim.bin 30000 900 0.13 50000 25.8 5
  python3 glass_break.py sim.bin out.mp4 [stills_dir]
"""
import sys, math, struct
import numpy as np
import cairocffi as cairo
import pointlib as P
from pointlib import hexc, text, clamp, ease_out, ease_back

P.FONT = "Gelasio"
W, H, FPS, SR = P.W, P.H, P.FPS, P.SR
CX, CY = 500, 905
RI, RO = 330, 386           # glass band (sim wall at RI-10 for the ball radius)
NP = 24
HP = 50000
DUR = 25.8

JEWEL = ["#e0263f", "#2167f0", "#16a865"]      # ruby, sapphire, emerald (gold every 4th)
GOLD = "#ffc23a"


def pane_col(k):
    return GOLD if k % 4 == 0 else JEWEL[(k // 4 + k % 4) % 3]


# ---------------------------------------------------------------- load sim
def load(path):
    raw = open(path, "rb").read()
    frames, o = [], 0
    while o < len(raw):
        n, hits, total, broken = struct.unpack_from("4i", raw, o); o += 16
        pane = np.frombuffer(raw, np.int32, NP, o).copy(); o += 4 * NP
        xy = np.frombuffer(raw, np.float32, 2 * n, o).reshape(n, 2); o += 8 * n
        frames.append((n, hits, total, broken, pane, xy))
    return frames


# ---------------------------------------------------------------- precomputed geometry
rng = np.random.RandomState(8)
CRACKS = []   # per pane: list of polylines in (r, angle)
for k in range(NP):
    a0, a1 = k * 2 * math.pi / NP, (k + 1) * 2 * math.pi / NP
    lines = []
    for j in range(7):
        r, a = rng.uniform(RI + 6, RO - 6), rng.uniform(a0 + 0.02, a1 - 0.02)
        pts = [(r, a)]
        d = rng.uniform(0, 2 * math.pi)
        for s in range(rng.randint(3, 6)):
            d += rng.uniform(-0.9, 0.9)
            r = clamp(r + 9 * math.sin(d), RI + 3, RO - 3)
            a = clamp(a + 9 * math.cos(d) / r, a0 + 0.01, a1 - 0.01)
            pts.append((r, a))
        lines.append(pts)
    CRACKS.append(lines)

# shards: each pane -> 3 pieces (inner/mid/outer split with a jagged line)
SHARDS = []
for k in range(NP):
    a0, a1 = k * 2 * math.pi / NP, (k + 1) * 2 * math.pi / NP
    rs = [RI, RI + (RO - RI) * rng.uniform(0.3, 0.45), RI + (RO - RI) * rng.uniform(0.6, 0.75), RO]
    am = (a0 + a1) / 2 + rng.uniform(-0.04, 0.04)
    for j in range(3):
        for half in (0, 1):
            aa, ab = (a0, am) if half == 0 else (am, a1)
            poly = [(rs[j], aa), (rs[j + 1], aa), (rs[j + 1], ab), (rs[j], ab)]
            ca = (aa + ab) / 2; cr_ = (rs[j] + rs[j + 1]) / 2
            cx, cy = cr_ * math.cos(ca), cr_ * math.sin(ca)
            local = [(r * math.cos(a) - cx, r * math.sin(a) - cy) for r, a in poly]
            sp = rng.uniform(500, 1300)
            SHARDS.append(dict(k=k, cx=cx, cy=cy, pts=local,
                               vx=math.cos(ca) * sp + rng.uniform(-150, 150),
                               vy=math.sin(ca) * sp - rng.uniform(200, 700),
                               w=rng.uniform(-9, 9)))


# ---------------------------------------------------------------- drawing helpers
def fmt(n):
    return f"{int(n):,}"


def background(cr, t, glow):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc("#0a0d22"))
    g.add_color_stop_rgba(0.55, *hexc("#160d2c"))
    g.add_color_stop_rgba(1, *hexc("#07070f"))
    cr.set_source(g); cr.paint()
    # light spilling from the window
    rg = cairo.RadialGradient(CX, CY, 100, CX, CY, 900)
    rg.add_color_stop_rgba(0, 1.0, 0.82, 0.45, 0.10 + 0.25 * glow)
    rg.add_color_stop_rgba(0.5, 0.45, 0.25, 0.8, 0.06 + 0.08 * glow)
    rg.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(rg); cr.paint()
    # stone gothic arch around the window
    cr.save()
    cr.set_line_width(14)
    cr.set_source_rgba(*hexc("#2b2440", 0.9))
    x0, x1, yb, ya = CX - 450, CX + 450, 1335, CY - 120
    cr.move_to(x0, yb); cr.line_to(x0, ya)
    cr.curve_to(x0, ya - 330, CX - 140, CY - 520, CX, CY - 560)
    cr.curve_to(CX + 140, CY - 520, x1, ya - 330, x1, ya)
    cr.line_to(x1, yb)
    cr.stroke()
    cr.set_line_width(3)
    cr.set_source_rgba(*hexc("#4a3f66", 0.6))
    for i in range(1, 9):   # stone courses
        y = ya + i * 52
        if y < yb:
            cr.move_to(x0 - 7, y); cr.line_to(x0 + 7, y)
            cr.move_to(x1 - 7, y); cr.line_to(x1 + 7, y)
    cr.stroke()
    cr.restore()


def pane_path(cr, k, ri=RI, ro=RO):
    a0, a1 = k * 2 * math.pi / NP, (k + 1) * 2 * math.pi / NP
    cr.new_path()
    cr.arc(0, 0, ro, a0, a1)
    cr.arc_negative(0, 0, ri, a1, a0)
    cr.close_path()


def draw_ring(cr, t, pane_hits, flash, dmg, shake):
    cr.save()
    cr.translate(CX + shake[0], CY + shake[1])
    # dark interior
    ig = cairo.RadialGradient(0, -60, 20, 0, 0, RI)
    ig.add_color_stop_rgba(0, *hexc("#1d2450"))
    ig.add_color_stop_rgba(1, *hexc("#0c1030"))
    cr.set_source(ig)
    cr.arc(0, 0, RI, 0, 2 * math.pi); cr.fill()
    # faint tracery inside
    cr.set_source_rgba(1, 1, 1, 0.05); cr.set_line_width(2)
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        cr.move_to(0, 0); cr.line_to(RI * math.cos(a), RI * math.sin(a))
    cr.stroke()
    cr.arc(0, 0, RI * 0.45, 0, 2 * math.pi); cr.stroke()
    per = HP / NP
    for k in range(NP):
        col = hexc(pane_col(k))
        d = clamp(pane_hits[k] / per)
        # glass: inner glow -> deeper edge, gets milkier as it cracks
        mid = (k + 0.5) * 2 * math.pi / NP
        gx, gy = math.cos(mid), math.sin(mid)
        lg = cairo.LinearGradient(gx * RI, gy * RI, gx * RO, gy * RO)
        bright = 0.35 * flash[k]
        c1 = [min(1, c * 0.9 + 0.35 + bright) for c in col[:3]]
        c2 = [c * (0.62 - 0.15 * d) + bright for c in col[:3]]
        lg.add_color_stop_rgba(0, *c1, 1)
        lg.add_color_stop_rgba(1, *c2, 1)
        pane_path(cr, k)
        cr.set_source(lg); cr.fill()
        # glint
        pane_path(cr, k, RI + 8, RI + 16)
        cr.set_source_rgba(1, 1, 1, 0.18 + 0.4 * flash[k]); cr.fill()
        # cracks
        nshow = int(round(len(CRACKS[k]) * (d ** 0.6)))
        if nshow:
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            for pts in CRACKS[k][:nshow]:
                cr.new_path()
                for i, (r, a) in enumerate(pts):
                    (cr.move_to if i == 0 else cr.line_to)(r * math.cos(a), r * math.sin(a))
                cr.set_source_rgba(1, 1, 1, 0.95); cr.set_line_width(5); cr.stroke_preserve()
                cr.set_source_rgba(0.08, 0.06, 0.12, 0.8); cr.set_line_width(2); cr.stroke()
        if k % 4 == 0:   # "x2" on gold panes
            cr.save()
            rm = (RI + RO) / 2
            cr.translate(rm * gx, rm * gy)
            cr.rotate(mid + math.pi / 2 if gy > 0.05 or abs(gy) <= 0.05 and gx > 0 else mid - math.pi / 2)
            cr.rotate(math.pi if gy > 0.05 else 0)
            text(cr, "x2", 0, 0, 30, "#5a3300")
            cr.restore()
    # lead lines
    cr.set_source_rgba(*hexc("#141018")); cr.set_line_width(7)
    for k in range(NP):
        a = k * 2 * math.pi / NP
        cr.move_to(RI * math.cos(a), RI * math.sin(a)); cr.line_to(RO * math.cos(a), RO * math.sin(a))
    cr.stroke()
    cr.set_line_width(9)
    cr.arc(0, 0, RI, 0, 2 * math.pi); cr.stroke()
    cr.arc(0, 0, RO, 0, 2 * math.pi); cr.stroke()
    cr.set_source_rgba(*hexc("#8a7a55", 0.9)); cr.set_line_width(3)
    cr.arc(0, 0, RO + 6, 0, 2 * math.pi); cr.stroke()
    # critical red pulse
    if dmg > 0.75:
        pulse = 0.5 + 0.5 * math.sin(t * 18)
        cr.set_source_rgba(1, 0.15, 0.1, 0.25 * pulse * (dmg - 0.75) / 0.25 * 1.6)
        cr.set_line_width(16); cr.arc(0, 0, RO + 14, 0, 2 * math.pi); cr.stroke()
    cr.restore()


def draw_balls(cr, xy, shake, alpha=1.0):
    n = len(xy)
    if n == 0:
        return
    r = 11 if n < 40 else max(4.0, 11 - 1.9 * math.log2(n / 40))
    cr.save()
    cr.translate(CX + shake[0], CY + shake[1])
    pts = xy if n <= 14000 else xy[:14000]
    if n < 300:
        for x, y in pts:   # halo
            g = cairo.RadialGradient(x, y, r * 0.5, x, y, r * 2.6)
            g.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.45 * alpha)
            g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
            cr.set_source(g); cr.arc(x, y, r * 2.6, 0, 2 * math.pi); cr.fill()
    else:
        cr.new_path()
        for x, y in pts:
            cr.new_sub_path(); cr.arc(x, y, r * 1.9, 0, 2 * math.pi)
        cr.set_source_rgba(1, 0.85, 0.5, 0.10 * alpha); cr.fill()
    cr.new_path()
    for x, y in pts:
        cr.new_sub_path(); cr.arc(x, y, r, 0, 2 * math.pi)
    cr.set_source_rgba(*hexc("#fff3d6", alpha)); cr.fill()
    if n < 600:
        cr.new_path()
        for x, y in pts:
            cr.new_sub_path(); cr.arc(x - r * 0.3, y - r * 0.35, r * 0.35, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, alpha); cr.fill()
    cr.restore()


def draw_shards(cr, tb):
    cr.save(); cr.translate(CX, CY)
    for s in SHARDS:
        x = s["cx"] + s["vx"] * tb
        y = s["cy"] + s["vy"] * tb + 0.5 * 1500 * tb * tb
        if y > H - CY + 200:
            continue
        cr.save(); cr.translate(x, y); cr.rotate(s["w"] * tb)
        cr.new_path()
        for i, (px, py) in enumerate(s["pts"]):
            (cr.move_to if i == 0 else cr.line_to)(px, py)
        cr.close_path()
        c = hexc(pane_col(s["k"]))
        cr.set_source_rgba(min(1, c[0] + 0.2), min(1, c[1] + 0.2), min(1, c[2] + 0.2), 0.95)
        cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(2); cr.stroke()
        cr.restore()
    cr.restore()


def pill(cr, x, y, w, h, fill, alpha=0.9):
    P.rrect(cr, x - w / 2, y - h / 2, w, h, h / 2)
    cr.set_source_rgba(*hexc(fill, alpha)); cr.fill()


# ---------------------------------------------------------------- timeline
def build(frames):
    nfr = len(frames)
    tbreak = next((i for i, f in enumerate(frames) if f[3]), nfr) / FPS
    # doubling events (crossing 2^k)
    doubles, last = [], 0
    for i, f in enumerate(frames):
        k = int(math.log2(max(1, f[0])))
        while last < k:
            last += 1
            doubles.append((i / FPS, last))
    # per-pane hits per frame (for flashes)
    ph = np.array([f[4] for f in frames], dtype=np.float64)
    dph = np.diff(np.vstack([np.zeros(NP), ph]), axis=0)
    return tbreak, doubles, dph


def caption_for(t, pct_left, dmg, tbreak):
    if t < 4:
        return "GOLD PANE = x2 BALLS", "#ffd36b"
    if t < 8:
        return "EVERY HIT = -1 HP", "#ffffff"
    if t < 12:
        return "THAT'S 50,000 HITS...", "#ffffff"
    if t < 16:
        return f"STILL {pct_left}% LEFT...", "#bcd0ff"
    if dmg < 0.5:
        return "IT'S STARTING TO CRACK", "#ffffff"
    if t < tbreak:
        return "CRITICAL!", "#ff5a4a"
    return None, None


def make_draw(frames, tbreak, doubles, dph):
    def draw(cr, t):
        i = min(len(frames) - 1, int(round(t * FPS)))
        n, hits, total, broken, pane, xy = frames[i]
        dmg = min(1.0, total / HP)
        hp_left = max(0, HP - total)
        tb = t - tbreak
        # pane flash = recent hits (decayed)
        fl = np.zeros(NP)
        for j in range(max(0, i - 4), i + 1):
            fl += dph[j] * (0.55 ** (i - j))
        flash = np.clip(fl / (1 + 0.004 * n), 0, 1)
        sh = 0.0
        if 0.45 < dmg and not broken:
            sh = 2 + 9 * (dmg - 0.45) / 0.55
        if broken and tb < 0.5:
            sh = 22 * (1 - tb / 0.5)
        shake = (sh * math.sin(t * 91.0), sh * math.cos(t * 77.0))
        background(cr, t, min(1, dmg * 1.2) if not broken else max(0, 1 - tb))

        if not broken:
            draw_ring(cr, t, pane, flash, dmg, shake)
            draw_balls(cr, xy, shake)
        else:
            draw_balls(cr, xy, (0, 0), alpha=max(0.0, 1 - max(0, tb - 1.6) / 1.0))
            draw_shards(cr, tb)
            if tb < 0.25:
                cr.set_source_rgba(1, 0.97, 0.88, 0.9 * (1 - tb / 0.25)); cr.paint()

        # ---------------- hook (always on screen)
        text(cr, "CAN 1 BALL BREAK", CX, 196, 76, "#ffffff", outline=10, outline_color="#0a0718")
        text(cr, "50,000 HP OF GLASS?", CX, 288, 82, "#ffd36b", outline=10, outline_color="#0a0718")
        cap, ccol = caption_for(t, int(round(100 * hp_left / HP)), dmg, tbreak)
        if cap:
            seg = 4.0 if t < 16 else 100
            ph = (t % seg) if t < 16 else (t - 16)
            a = clamp(ph / 0.18)
            sc = 1 + 0.12 * (1 - ease_out(ph / 0.3))
            if cap == "CRITICAL!":
                sc *= 1 + 0.06 * math.sin(t * 18)
            cr.save(); cr.translate(CX, 380); cr.scale(sc, sc)
            pill(cr, 0, 0, 640, 70, "#000000", 0.55 * a)
            text(cr, cap, 0, 0, 44, ccol, alpha=a, maxw=600)
            cr.restore()

        # ---------------- HP bar + ball counter
        if not broken:
            y = 1378
            text(cr, "GLASS HP", 90, y - 42, 36, "#e9dcff", align="left")
            hpcol = "#ffd36b" if dmg < 0.5 else ("#ff9a3c" if dmg < 0.8 else "#ff4a3d")
            text(cr, fmt(hp_left), 910, y - 42, 46, hpcol, align="right")
            P.rrect(cr, 90, y - 8, 820, 34, 17); cr.set_source_rgba(1, 1, 1, 0.14); cr.fill()
            fr_ = hp_left / HP
            if fr_ > 0:
                P.rrect(cr, 90, y - 8, max(34, 820 * fr_), 34, 17)
                cr.set_source_rgba(*hexc(hpcol)); cr.fill()
            # balls counter with x2 pulse
            last_d = max([d for d in doubles if d[0] <= t], default=None, key=lambda d: d[0])
            pulse = 0.0
            if last_d and t - last_d[0] < 0.35:
                pulse = 1 - (t - last_d[0]) / 0.35
            cr.save(); cr.translate(CX, 1476); cr.scale(1 + 0.18 * pulse, 1 + 0.18 * pulse)
            pill(cr, 0, 0, 470, 108, "#fff3d6", 0.12 + 0.2 * pulse)
            text(cr, f"BALLS: {fmt(n)}", 0, 0, 64, "#fff3d6")
            cr.restore()
            if last_d and t - last_d[0] < 0.7:
                u = (t - last_d[0]) / 0.7
                text(cr, "x2!", CX + 310, 1460 - 70 * ease_out(u), 58, GOLD, alpha=1 - u ** 2,
                     outline=6, outline_color="#3a2200")
        else:
            # ---------------- payoff
            u = ease_back(clamp((tb - 0.1) / 0.45))
            cr.save(); cr.translate(CX, 880); cr.scale(max(0.01, u), max(0.01, u))
            text(cr, "SHATTERED!", 0, 0, 132, "#ffffff", outline=14, outline_color="#2a0b3a")
            cr.restore()
            a = clamp((tb - 0.6) / 0.3)
            text(cr, f"in {tbreak:.1f} seconds", CX, 1020, 60, "#ffd36b", alpha=a, outline=8,
                 outline_color="#0a0718")
            a2 = clamp((tb - 1.2) / 0.3)
            text(cr, f"1 ball  >  {fmt(n)} balls", CX, 1130, 52, "#fff3d6", alpha=a2, outline=7,
                 outline_color="#0a0718")
        P.brand(cr, 0.55)
    return draw


# ---------------------------------------------------------------- audio
def glass_kernel(f, dur=0.09):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.41 * t)) * np.exp(-t * 55)


def build_audio(frames, tbreak, doubles):
    tr = P.Track(DUR)
    N = len(tr.buf)
    rs = np.random.RandomState(5)
    # ---- music: dark choir/organ pad (Dm Bb F C), pulse that speeds up
    chords = [[146.83, 174.61, 220.0], [116.54, 146.83, 174.61], [174.61, 220.0, 261.63], [130.81, 164.81, 196.0]]
    bar = 2.0
    t = 0.0; ci = 0
    while t < tbreak:
        for f in chords[ci % 4]:
            for det in (0.997, 1.003):
                n = int(bar * SR); tt = np.arange(n) / SR
                w = np.sin(2 * np.pi * f * det * tt + 0.3 * np.sin(2 * np.pi * 5 * tt)) \
                    + 0.35 * np.sin(4 * np.pi * f * det * tt) + 0.15 * np.sin(6 * np.pi * f * tt)
                env = np.minimum(1, tt / 0.25) * np.minimum(1, (bar - tt) / 0.3)
                tr.add(t, w * env * 0.028)
        tr.add(t, P.tone(chords[ci % 4][0] / 2, bar, 0.09, 0.02, 1.2))
        t += bar; ci += 1
    # heartbeat pulse, faster as the glass weakens
    t = 0.0
    while t < tbreak - 0.05:
        i = min(len(frames) - 1, int(t * FPS))
        dmg = min(1, frames[i][2] / HP)
        prog = t / tbreak
        tr.add(t, P.kick(0.30 + 0.25 * prog))
        tr.add(t + 0.11, P.kick(0.16 + 0.12 * prog))
        bpm = 70 + 60 * prog + 60 * dmg
        t += 60 / bpm
    # ---- hit sounds: individual tinks + granular crackle
    penta = [1174.7, 1318.5, 1568.0, 1760.0, 2349.3, 2637.0, 3136.0]
    imp = np.zeros(N)
    for i, f in enumerate(frames):
        if f[3]:
            break
        hits = f[1]
        if hits <= 0:
            continue
        t0 = i / FPS
        for j in range(min(hits, 3)):
            tr.add(t0 + j * 0.011, glass_kernel(penta[rs.randint(len(penta))]) * (0.16 if hits < 4 else 0.07))
        if hits > 3:
            m = min(hits, 160)
            pos = (t0 * SR + rs.rand(m) * SR / FPS).astype(int)
            np.add.at(imp, pos[pos < N], rs.uniform(0.3, 1.0, m) * (0.05 + 0.05 / math.sqrt(m)))
    kern = glass_kernel(3400, 0.03)
    k2 = glass_kernel(5200, 0.03)
    tr.buf[:N] += np.convolve(imp, (kern + 0.7 * k2) * 0.5, mode="full")[:N]
    # ---- doubling chimes: next note of a rising scale each time the ball count doubles
    scale = [587.3, 659.3, 698.5, 784.0, 880.0, 987.8, 1046.5, 1174.7, 1318.5, 1396.9, 1568.0, 1760.0, 1975.5, 2093.0, 2349.3]
    for td, k in doubles:
        if td >= tbreak:
            continue
        f = scale[min(k - 1, len(scale) - 1)]
        tr.add(td, P.bell(f, 0.9, 0.17))
        tr.add(td, P.pop(0.12))
    # ---- crack stages
    stages = [0.25, 0.5, 0.75]
    si = 0
    for i, f in enumerate(frames):
        d = f[2] / HP
        while si < 3 and d >= stages[si]:
            t0 = i / FPS
            tr.add(t0, P.noise(0.35, 0.35, 0.09))
            tr.add(t0, P.kick(0.45))
            si += 1
    # ---- riser into the break
    rlen = 3.5
    n = int(rlen * SR); tt = np.arange(n) / SR
    f = 180 * (1 + 5 * (tt / rlen) ** 2)
    riser = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / rlen) ** 2 * 0.10
    riser += np.convolve(rs.randn(n), np.ones(6) / 6, mode="same") * (tt / rlen) ** 3 * 0.12
    tr.add(tbreak - rlen, riser)
    # ---- the shatter
    tr.add(tbreak, P.kick(1.0))
    n = int(1.6 * SR); tt = np.arange(n) / SR
    burst = rs.randn(n)
    burst = np.diff(np.concatenate([[0], burst])) * np.exp(-tt * 3.2) * 0.55
    tr.add(tbreak, burst)
    n2 = int(1.5 * SR); tt2 = np.arange(n2) / SR
    tr.add(tbreak, np.sin(2 * np.pi * (55 - 20 * tt2) * tt2) * np.exp(-tt2 * 2) * 0.5)
    for j in range(70):   # falling shards tinkling
        tr.add(tbreak + 0.02 + rs.exponential(0.5), glass_kernel(rs.uniform(1800, 6000), 0.12) * rs.uniform(0.04, 0.12))
    tr.add(tbreak + 0.35, P.chime_up(0.25))
    for j, f in enumerate([293.66, 369.99, 440.0, 587.33]):   # D major resolve
        tr.add(tbreak + 0.4, P.tone(f, 2.6, 0.07, 0.05, 1.5, "tri"))
    return tr


if __name__ == "__main__":
    frames = load(sys.argv[1])
    tbreak, doubles, dph = build(frames)
    print(f"frames {len(frames)}, break {tbreak:.2f}s, final n {frames[-1][0]}, doubles {doubles}")
    draw = make_draw(frames, tbreak, doubles, dph)
    if len(sys.argv) > 3:
        import os
        os.makedirs(sys.argv[3], exist_ok=True)
        for ts in [float(x) for x in sys.argv[4].split(",")]:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
            cr = cairo.Context(surf); cr.scale(0.5, 0.5)
            draw(cr, ts)
            surf.write_to_png(f"{sys.argv[3]}/s_{ts:05.2f}.png")
        sys.exit(0)
    tr = build_audio(frames, tbreak, doubles)
    P.render(draw, DUR, tr, sys.argv[2])
