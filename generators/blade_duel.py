"""Poińt Physics #11: SAW vs LANCE. Every hit the saw gains a tooth, the lance grows longer. Who wins?
Sim: blade_duel.c (args: dmgSaw 6, dmgLance 14, grow 30, speed 1200, seed 39 -> lance wins on 4 HP at ~23 s).
Look: neon fight-night stage: deep violet haze, brushed-steel arena disc with orange/cyan rim lights,
scorch marks left where hits land, Anton headlines + Inter numbers. The last half-second before the KO
plays in slow motion, then the loser shatters.
usage: python3 blade_duel.py sim.bin events.txt out.mp4
"""
import sys, math, struct
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, text, rrect, clamp, ease_out, ease_back

AX, AY = 500, 990          # arena centre on screen
R, BR, TOOTH = 430, 62, 46
ORANGE, CYAN = "#ff8a1f", "#2ee6ff"
HEAD, NUM = "Anton", "Inter"

def load(path):
    a = np.fromfile(path, dtype=np.float32).reshape(-1, 11)
    return a

FR = load(sys.argv[1])
EV = [l.split() for l in open(sys.argv[2])]
EV = [(float(e[0]), e[1], int(e[2]), float(e[3])) for e in EV]
TKO = next(e[0] for e in EV if e[1] == "K")
WINNER = next(e[2] for e in EV if e[1] == "K")
# slow motion: sim time [TKO-SL, TKO] is played at speed SP
SL, SP = 0.6, 0.3
SLOW_V = SL / SP
POST = 2.1
DUR = round(TKO - SL + SLOW_V + POST, 2)

def sim_t(v):
    a = TKO - SL
    if v <= a: return v
    if v <= a + SLOW_V: return a + (v - a) * SP
    return TKO + (v - a - SLOW_V)

def vid_t(s):
    a = TKO - SL
    if s <= a: return s
    if s <= TKO: return a + (s - a) / SP
    return a + SLOW_V + (s - TKO)

def state(s):
    f = s * FPS
    i = int(math.floor(f)); u = f - i
    i = max(0, min(len(FR) - 1, i)); j = min(len(FR) - 1, i + 1)
    A, B = FR[i], FR[j]
    out = A.copy()
    for k in (0, 1, 5, 6, 2, 7):
        out[k] = A[k] + (B[k] - A[k]) * u
    return out

HITS = [e for e in EV if e[1] == "H"]
CLASH = [e for e in EV if e[1] == "C"]
WALLS = [e for e in EV if e[1] == "W"]
# hp before/after for each fighter
def hp_at(s, who):  # who 0 saw, 1 lance -> current hp
    h = 100.0
    for e in HITS:
        if e[0] > s: break
        if e[2] != who: h = e[3]
    return h

def bg(cr, t, shake):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc("#1a0b2e")); g.add_color_stop_rgba(0.5, *hexc("#2d0f4a"))
    g.add_color_stop_rgba(1, *hexc("#12061f"))
    cr.set_source(g); cr.paint()
    # stage spotlights sweeping
    for k, c in ((0, ORANGE), (1, CYAN)):
        ang = (-0.35 if k == 0 else 0.35) + 0.12 * math.sin(t * 0.9 + k * 2)
        sx = 120 if k == 0 else 880
        cr.save(); cr.translate(sx, -40); cr.rotate(ang)
        lg = cairo.LinearGradient(0, 0, 0, 1700)
        lg.add_color_stop_rgba(0, *hexc(c, 0.22)); lg.add_color_stop_rgba(1, *hexc(c, 0))
        cr.move_to(-30, 0); cr.line_to(30, 0); cr.line_to(260, 1700); cr.line_to(-260, 1700); cr.close_path()
        cr.set_source(lg); cr.fill(); cr.restore()
    # haze particles
    rng = np.random.RandomState(5)
    for i in range(46):
        x = (rng.rand() * W + 18 * t * (rng.rand() - 0.5)) % W
        y = (rng.rand() * H - 25 * t * (0.3 + rng.rand())) % H
        cr.set_source_rgba(1, 0.8, 1, 0.05 + 0.08 * rng.rand())
        cr.arc(x, y, 2 + 4 * rng.rand(), 0, 2 * math.pi); cr.fill()

SCORCH = []   # (x, y, ang, col, t)
for e in HITS:
    pass

def arena(cr, s, t):
    # outer glow ring split orange/cyan
    cr.save(); cr.translate(AX, AY)
    for k, c in ((0, ORANGE), (1, CYAN)):
        a0 = math.pi / 2 if k == 0 else -math.pi / 2
        for w, al in ((46, 0.10), (26, 0.2), (12, 0.9)):
            cr.set_line_width(w); cr.set_source_rgba(*hexc(c, al))
            cr.arc(0, 0, R + 14, a0, a0 + math.pi); cr.stroke()
    # steel disc
    rg = cairo.RadialGradient(-120, -160, 40, 0, 0, R + 10)
    rg.add_color_stop_rgba(0, *hexc("#5b5f73")); rg.add_color_stop_rgba(0.6, *hexc("#34364a"))
    rg.add_color_stop_rgba(1, *hexc("#1d1e2c"))
    cr.arc(0, 0, R + 6, 0, 2 * math.pi); cr.set_source(rg); cr.fill()
    # brushed rings
    for rr in range(40, R, 26):
        cr.set_source_rgba(1, 1, 1, 0.035 + 0.02 * ((rr // 26) % 2))
        cr.set_line_width(1.5); cr.arc(0, 0, rr, 0, 2 * math.pi); cr.stroke()
    # centre emblem: crossed blades + "VS"
    cr.set_source_rgba(1, 1, 1, 0.06); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(-110, -110); cr.line_to(110, 110); cr.move_to(110, -110); cr.line_to(-110, 110); cr.stroke()
    cr.arc(0, 0, 150, 0, 2 * math.pi); cr.set_line_width(6); cr.stroke()
    # bolts
    for i in range(16):
        a = i * math.pi / 8
        cr.set_source_rgba(0.75, 0.78, 0.9, 0.5)
        cr.arc((R - 18) * math.cos(a), (R - 18) * math.sin(a), 5, 0, 2 * math.pi); cr.fill()
    # scorch marks where hits landed
    for (hs, hx, hy, ha, col) in SCARS:
        if hs > s: break
        cr.save(); cr.translate(hx, hy); cr.rotate(ha)
        cr.set_source_rgba(*hexc(col, 0.22)); cr.set_line_width(5)
        cr.move_to(-26, 0); cr.line_to(26, 0); cr.stroke()
        cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(2)
        cr.move_to(-18, 5); cr.line_to(18, 5); cr.stroke()
        cr.restore()
    cr.restore()

def precompute_scars():
    out = []
    rng = np.random.RandomState(11)
    for e in HITS:
        st = state(e[0])
        vx, vy = (st[5], st[6]) if e[2] == 0 else (st[0], st[1])
        out.append((e[0], vx + rng.randn() * 30, vy + rng.randn() * 30, rng.rand() * 3.14,
                    ORANGE if e[2] == 0 else CYAN))
    return out
SCARS = precompute_scars()

def ball(cr, x, y, col, dark, label, flash):
    cr.save(); cr.translate(x, y)
    cr.set_source_rgba(*hexc(col, 0.25)); cr.arc(0, 0, BR + 16, 0, 2 * math.pi); cr.fill()
    g = cairo.RadialGradient(-20, -24, 6, 0, 0, BR)
    g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(0.25, *hexc(col)); g.add_color_stop_rgba(1, *hexc(dark))
    cr.arc(0, 0, BR, 0, 2 * math.pi); cr.set_source(g); cr.fill_preserve()
    cr.set_source_rgba(0, 0, 0, 0.55); cr.set_line_width(4); cr.stroke()
    if flash > 0:
        cr.set_source_rgba(1, 1, 1, 0.8 * flash); cr.arc(0, 0, BR, 0, 2 * math.pi); cr.fill()
    cr.restore()

def saw_blades(cr, x, y, ang, n):
    for k in range(int(n)):
        a = ang + k * 2 * math.pi / n
        cr.save(); cr.translate(x, y); cr.rotate(a)
        # tooth: triangular steel blade with orange edge
        cr.move_to(BR * 0.7, -15); cr.line_to(BR + TOOTH, 0); cr.line_to(BR * 0.7, 15); cr.close_path()
        lg = cairo.LinearGradient(0, -15, 0, 15)
        lg.add_color_stop_rgba(0, *hexc("#f1f3ff")); lg.add_color_stop_rgba(1, *hexc("#8a8fa8"))
        cr.set_source(lg); cr.fill_preserve()
        cr.set_source_rgba(*hexc(ORANGE)); cr.set_line_width(3.5); cr.stroke()
        cr.restore()

def lance(cr, x, y, ang, L):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    x0, x1 = BR * 0.6, BR + L
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(*hexc(CYAN, 0.35)); cr.set_line_width(26)
    cr.move_to(x0, 0); cr.line_to(x1 - 30, 0); cr.stroke()
    lg = cairo.LinearGradient(0, -9, 0, 9)
    lg.add_color_stop_rgba(0, *hexc("#ffffff")); lg.add_color_stop_rgba(1, *hexc("#7d8fb0"))
    cr.set_source(lg); cr.set_line_width(15); cr.move_to(x0, 0); cr.line_to(x1 - 30, 0); cr.stroke()
    # tip
    cr.move_to(x1 - 40, -17); cr.line_to(x1, 0); cr.line_to(x1 - 40, 17); cr.close_path()
    cr.set_source_rgba(*hexc(CYAN)); cr.fill_preserve(); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(2.5); cr.stroke()
    # guard
    rrect(cr, BR + 2, -20, 12, 40, 4); cr.set_source_rgba(*hexc("#0b6c80")); cr.fill()
    cr.restore()

def hp_bar(cr, x, y, w, hp, col, name, sub, align, flash, s):
    pl.FONT = HEAD
    text(cr, name, x if align == "left" else x + w, y - 40, 56, col, align=align, outline=6, outline_color="#12061f")
    pl.FONT = NUM
    rrect(cr, x, y, w, 46, 23); cr.set_source_rgba(0, 0, 0, 0.55); cr.fill()
    fw = max(0, (w - 8) * hp / 100)
    if fw > 0:
        if align == "left": rrect(cr, x + 4, y + 4, max(38, fw), 38, 19)
        else: rrect(cr, x + w - 4 - max(38, fw), y + 4, max(38, fw), 38, 19)
        low = hp <= 25
        c = col if not low or int(s * 6) % 2 == 0 else "#ff3355"
        cr.set_source_rgba(*hexc(c)); cr.fill()
    if flash > 0:
        rrect(cr, x, y, w, 46, 23); cr.set_source_rgba(1, 1, 1, 0.6 * flash); cr.fill()
    text(cr, f"{int(round(hp))} HP", x + w / 2, y + 23, 30, "#ffffff", outline=4, outline_color="#000000")
    text(cr, sub, x if align == "left" else x + w, y + 80, 30, "#ffffff", align=align, alpha=0.92,
         outline=4, outline_color="#12061f")

def spark(cr, x, y, age, col, n=10, size=1.0, seed=0):
    rng = np.random.RandomState(seed)
    for i in range(n):
        a = rng.rand() * 2 * math.pi; sp = (220 + 380 * rng.rand()) * size
        d = sp * age; al = clamp(1 - age / 0.45)
        if al <= 0: continue
        cr.set_source_rgba(*hexc(col if i % 3 else "#ffffff", al))
        cr.set_line_width(5 * size); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(x + math.cos(a) * d * 0.6, y + math.sin(a) * d * 0.6)
        cr.line_to(x + math.cos(a) * d, y + math.sin(a) * d); cr.stroke()

def shards(cr, x, y, age, col, dark):
    rng = np.random.RandomState(3)
    n = 14
    for i in range(n):
        a0 = i * 2 * math.pi / n; a1 = (i + 1) * 2 * math.pi / n; am = (a0 + a1) / 2
        sp = 520 + 300 * rng.rand(); rot = (rng.rand() - 0.5) * 10
        dx = math.cos(am) * sp * age; dy = math.sin(am) * sp * age + 900 * age * age
        al = clamp(1.4 - age / 1.6)
        cr.save(); cr.translate(x + dx, y + dy); cr.rotate(rot * age)
        cr.move_to(0, 0); cr.line_to(BR * math.cos(a0 - am), BR * math.sin(a0 - am))
        cr.line_to(BR * math.cos(a1 - am), BR * math.sin(a1 - am)); cr.close_path()
        cr.set_source_rgba(*hexc(col if i % 2 else dark, al)); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, al * 0.6); cr.set_line_width(2); cr.stroke()
        cr.restore()

def recent(lst, s, win):
    out = []
    for e in lst:
        if e[0] > s: break
        if s - e[0] < win: out.append(e)
    return out

def frame(cr, v):
    s = sim_t(v)
    st = state(s)
    ax, ay, aang, _, ateeth, bx, by, bang, _, blen, win = st
    ateeth = FR[min(len(FR) - 1, int(s * FPS))][4]; blen = FR[min(len(FR) - 1, int(s * FPS))][9]
    hpS, hpL = hp_at(s, 0), hp_at(s, 1)
    # shake on hits
    shake = 0
    for e in recent(HITS, s, 0.18): shake = max(shake, 9 * (1 - (s - e[0]) / 0.18))
    if s >= TKO: shake = max(shake, 26 * clamp(1 - (s - TKO) / 0.5))
    bg(cr, v, shake)
    cr.save()
    if shake:
        cr.translate(shake * math.sin(v * 90), shake * math.cos(v * 77))
    arena(cr, s, v)
    ko = s >= TKO
    SX, SY, LX, LY = AX + ax, AY + ay, AX + bx, AY + by
    fl_s = max([1 - (s - e[0]) / 0.15 for e in recent(HITS, s, 0.15) if e[2] == 1] + [0])
    fl_l = max([1 - (s - e[0]) / 0.15 for e in recent(HITS, s, 0.15) if e[2] == 0] + [0])
    if not (ko and WINNER == 1):
        saw_blades(cr, SX, SY, aang, ateeth); ball(cr, SX, SY, ORANGE, "#8a3a00", "SAW", fl_s)
        # face mark: saw symbol (gear-like ring)
        cr.set_source_rgba(1, 1, 1, 0.85); cr.set_line_width(6)
        cr.arc(SX, SY, 22, 0, 2 * math.pi); cr.stroke()
    if not (ko and WINNER == 0):
        lance(cr, LX, LY, bang, blen); ball(cr, LX, LY, CYAN, "#005a73", "LANCE", fl_l)
        cr.set_source_rgba(1, 1, 1, 0.85)
        cr.move_to(LX - 16, LY + 18); cr.line_to(LX, LY - 22); cr.line_to(LX + 16, LY + 18); cr.close_path(); cr.fill()
    if ko:
        age = s - TKO
        if WINNER == 1: shards(cr, SX, SY, age, ORANGE, "#8a3a00"); spark(cr, SX, SY, age, ORANGE, 24, 1.8, 9)
        else: shards(cr, LX, LY, age, CYAN, "#005a73"); spark(cr, LX, LY, age, CYAN, 24, 1.8, 9)
    # hit sparks + damage pop-ups
    for e in recent(HITS, s, 0.9):
        age = s - e[0]
        vx, vy = (LX, LY) if e[2] == 0 else (SX, SY)
        col = ORANGE if e[2] == 0 else CYAN
        spark(cr, vx, vy, age, col, 12, 1.0, int(e[0] * 1000) % 1000)
        dmg = "-6" if e[2] == 0 else "-14"
        pl.FONT = HEAD
        sc = ease_back(clamp(age / 0.18))
        text(cr, dmg, vx + 70, vy - 90 - 120 * age, 66 * sc, "#ffffff", outline=8, outline_color=col,
             alpha=clamp(1.6 - age * 2))
    for e in recent(CLASH, s, 0.5):
        age = s - e[0]
        mx, my = (SX + LX) / 2, (SY + LY) / 2
        spark(cr, mx, my, age, "#fff6a0", 9, 0.8, 77 + int(e[0] * 100) % 100)
        al = clamp(1 - age / 0.5)
        cr.set_source_rgba(1, 1, 0.8, al * 0.8)
        pl.star(cr, mx, my, 40 * (1 + age * 2), 8, 0.35, v); cr.fill()
    cr.restore()
    # ---------- HUD (no shake)
    pl.FONT = HEAD
    nS = sum(1 for e in HITS if e[0] <= s and e[2] == 0)
    nL = sum(1 for e in HITS if e[0] <= s and e[2] == 1)
    fS = max([1 - (s - e[0]) / 0.25 for e in recent(HITS, s, 0.25) if e[2] == 1] + [0])
    fL = max([1 - (s - e[0]) / 0.25 for e in recent(HITS, s, 0.25) if e[2] == 0] + [0])
    hp_bar(cr, 70, 360, 400, hpS, ORANGE, "SAW", (f"{int(ateeth)} TEETH" if int(ateeth) != 1 else "1 TOOTH"), "left", fS, s)
    hp_bar(cr, 530, 360, 400, hpL, CYAN, "LANCE", f"LENGTH {int(blen)}", "right", fL, s)
    # hook (top)
    if not ko:
        pl.FONT = HEAD
        text(cr, "EVERY HIT:", 500, 150, 52, "#ffffff", outline=7, outline_color="#12061f")
        pl.FONT = NUM
        text(cr, "SAW +1 TOOTH  ·  LANCE GROWS", 500, 212, 44, "#ffe27a", outline=6, outline_color="#12061f")
        # pulse "WHO WINS?" until 6 s, then live status
        if v < 6.0:
            pl.FONT = HEAD
            sc = 1 + 0.05 * math.sin(v * 8)
            text(cr, "WHO WINS?", 500, 1475, 96 * sc, "#ffffff", outline=10, outline_color="#e0218a")
    # escalation banners
    pl.FONT = HEAD
    banners = []
    t_half = next((e[0] for e in HITS if e[3] <= 50), None)
    t_final = next((e[0] for i, e in enumerate(HITS) if hp_at(e[0], 0) <= 40 and hp_at(e[0], 1) <= 40), None)
    if t_half and t_half <= s < t_half + 1.6 and not ko:
        banners.append(("HALF HP!", "#ffd23f", s - t_half))
    if t_final and t_final <= s and not ko:
        banners.append(("FINAL HITS", "#ff3355", s - t_final))
    if TKO - SL <= s: banners = []
    for (msg, col, age) in banners[-1:]:
        sc = ease_back(clamp(age / 0.25))
        pulse = 1 + (0.04 * math.sin(v * 10) if msg == "FINAL HITS" else 0)
        text(cr, msg, 500, 1475, 92 * sc * pulse, "#ffffff", outline=10, outline_color=col)
    if TKO - SL <= s < TKO:
        text(cr, "SLOW-MO", 500, 1475, 70, "#ffffff", outline=9, outline_color="#7b2cff", alpha=0.9)
    if ko:
        age = s - TKO
        name, col = ("LANCE", CYAN) if WINNER == 1 else ("SAW", ORANGE)
        left = int(round(hpL if WINNER == 1 else hpS))
        sc = ease_back(clamp(age / 0.3))
        cr.set_source_rgba(0, 0, 0, 0.35 * clamp(age / 0.3)); cr.rectangle(0, 100, W, 210); cr.fill()
        text(cr, f"{name} WINS!", 500, 170, 110 * sc, "#ffffff", outline=12, outline_color=col)
        pl.FONT = NUM
        text(cr, f"with just {left} HP left", 500, 262, 46 * sc, "#ffe27a", outline=6, outline_color="#12061f")
        if age > 0.5:
            pl.FONT = HEAD
            text(cr, "Did you call it?", 500, 1475, 74 * ease_back(clamp((age - 0.5) / 0.25)), "#ffffff",
                 outline=9, outline_color="#e0218a")
    pl.FONT = NUM
    text(cr, "POIŃT", 70, 1540, 30, "#ffffff", align="left", alpha=0.6)

# ---------------------------------------------------------------- audio
def metal(f, dur, vol, decay):
    n = int(dur * SR); t = np.arange(n) / SR
    w = sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * decay * (1 + i * 0.6)) / (1 + i)
            for i, r in enumerate([1, 2.76, 5.4, 8.93]))
    return w * vol

def grind(vol):
    n = int(0.16 * SR); t = np.arange(n) / SR
    saw = 2 * ((t * 190) % 1) - 1
    nz = np.random.RandomState(4).randn(n) * 0.6
    return (saw * 0.6 + nz) * np.exp(-t * 22) * vol

def boom(vol):
    n = int(1.6 * SR); t = np.arange(n) / SR
    f = 35 + 140 * np.exp(-t * 12)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3) + np.random.RandomState(2).randn(n) * np.exp(-t * 8) * 0.4) * vol

def riser(dur, vol):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 200 + 1600 * (t / dur) ** 2
    nz = np.convolve(np.random.RandomState(8).randn(n), np.ones(6) / 6, mode="same")
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + nz * 0.5) * (t / dur) ** 1.5 * vol

def audio():
    tr = pl.Track(DUR)
    # dark driving bed, A minor -> F -> C -> G, 128 bpm, stops at KO
    ch = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [261.63, 329.63, 392.0], [196.0, 246.94, 293.66]]
    tko_v = vid_t(TKO)
    tr.music(bpm=128, chords=ch, start=0, end=TKO - SL, vol=0.085, bells=False)
    # pulsing bass 8ths for tension during the final section
    beat = 60 / 128
    t = 0
    while t < TKO - SL:
        tr.add(t, pl.tone(55, beat / 2, 0.09, 0.005, 0.12, "square"))
        t += beat / 2
    for e in EV:
        vt = vid_t(e[0])
        if e[1] == "H":
            if e[2] == 0:
                tr.add(vt, grind(0.32)); tr.add(vt, pl.kick(0.4))
                tr.add(vt, metal(880 + 30 * min(20, sum(1 for h in HITS if h[2] == 0 and h[0] <= e[0])), 0.35, 0.12, 14))
            else:
                n = sum(1 for h in HITS if h[2] == 1 and h[0] <= e[0])
                tr.add(vt, pl.kick(0.55)); tr.add(vt, pl.noise(0.08, 0.35, 0.03))
                tr.add(vt, metal(330 * 2 ** (n / 12), 0.5, 0.14, 9))
        elif e[1] == "C":
            tr.add(vt, metal(1760, 0.7, 0.13, 6)); tr.add(vt, metal(2350, 0.5, 0.06, 8))
        elif e[1] == "W":
            tr.add(vt, pl.tone(140, 0.08, 0.06, 0.002, 0.03, "sine"))
    # risers: into FINAL HITS and into slow-mo
    t_final = next((e[0] for e in HITS if hp_at(e[0], 0) <= 40 and hp_at(e[0], 1) <= 40), None)
    if t_final: tr.add(max(0, vid_t(t_final) - 1.0), riser(1.0, 0.18))
    tr.add(vid_t(TKO - SL), riser(SLOW_V, 0.22))
    tr.add(tko_v, boom(0.6)); tr.add(tko_v, pl.noise(0.6, 0.4, 0.2))
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        tr.add(tko_v + 0.15 + i * 0.07, pl.bell(f, 1.4, 0.18))
    for f in (261.63, 329.63, 392.0):
        tr.add(tko_v + 0.15, pl.tone(f, 1.9, 0.08, 0.02, 1.2, "tri"))
    return tr

if __name__ == "__main__":
    if len(sys.argv) > 4 and sys.argv[4] == "stills":
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
        for tt in [float(x) for x in sys.argv[5].split(",")]:
            cr = cairo.Context(surf); cr.scale(0.5, 0.5); frame(cr, tt)
            surf.write_to_png(f"{sys.argv[3]}_{tt:05.2f}.png")
        print("DUR", DUR, "TKO", TKO)
    else:
        print("DUR", DUR, "TKO", TKO, "KO video t", vid_t(TKO))
        pl.render(frame, DUR, audio(), sys.argv[3])
