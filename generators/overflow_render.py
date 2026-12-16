"""Render 'Will it overflow?' from overflow_sim.py output.
usage: python3 overflow_render.py sim.npz out.mp4 [sim_module]
sim_module: overflow_sim (pour + spinning arm, default) or split_sim (every hit splits a ball).
"""
import sys, math, colorsys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *
import importlib
S = importlib.import_module(sys.argv[3] if len(sys.argv) > 3 else "overflow_sim")
SPLIT = S.__name__ == "split_sim"

d = np.load(sys.argv[1], allow_pickle=True)
POS, IDS = d["pos"], d["ids"]
SPAWNS = d["spawns"]
OF, OC = int(d["overflow"][0]), int(d["overflow"][1])
NF = len(POS)
SIM_T = NF / FPS
END_T = 3.2
DUR = SIM_T + END_T
OT = OF / FPS

_cols = {}


def ball_col(i):
    if i not in _cols:
        r, g, b = colorsys.hsv_to_rgb((i * 0.013) % 1, 0.75, 1.0)
        _cols[i] = (r, g, b)
    return _cols[i]


def draw_ball(cr, x, y, i):
    r, g, b = ball_col(i)
    gr = cairo.RadialGradient(x - S.BR * 0.35, y - S.BR * 0.4, S.BR * 0.1, x, y, S.BR)
    gr.add_color_stop_rgba(0, min(1, r + 0.45), min(1, g + 0.45), min(1, b + 0.45), 1)
    gr.add_color_stop_rgba(0.55, r, g, b, 1)
    gr.add_color_stop_rgba(1, r * 0.55, g * 0.55, b * 0.55, 1)
    cr.set_source(gr)
    cr.arc(x, y, S.BR, 0, 2 * math.pi)
    cr.fill()


def spawned_by(t):
    return int((SPAWNS[:, 0] <= t).sum()) if len(SPAWNS) else 0


def scene(cr, t, f):
    bg_gradient(cr, "#111827", "#030712")
    # soft glow behind circle
    g = cairo.RadialGradient(S.CX, S.CY, 50, S.CX, S.CY, S.R + 120)
    g.add_color_stop_rgba(0, 0.4, 0.5, 1, 0.10); g.add_color_stop_rgba(1, 0.4, 0.5, 1, 0)
    cr.set_source(g); cr.paint()
    # spout
    sx, sy = S.SPOUT
    if SPLIT:
        sy = -999
    rrect(cr, sx - 34, sy - 120, 68, 110, 14)
    cr.set_source_rgba(1, 1, 1, 0.12); cr.fill_preserve()
    cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(4); cr.stroke()
    # wall
    a0 = -math.pi / 2 + S.OPEN
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    near = spawned_by(t) / max(OC, 1)
    wc = (1, 1, 1) if t < OT else (1, 0.3, 0.3)
    if t < OT and near > 0.8:
        k = 0.5 + 0.5 * math.sin(t * 14)
        wc = (1, 1 - 0.5 * k, 1 - 0.5 * k)
    cr.set_source_rgba(*wc, 0.95); cr.set_line_width(2 * S.WALL_R + 2)
    if SPLIT and t < OT:
        cr.arc(S.CX, S.CY, S.R, 0, 2 * math.pi); cr.stroke()
    else:
        cr.arc(S.CX, S.CY, S.R, a0, a0 + 2 * math.pi - 2 * S.OPEN); cr.stroke()
    if SPLIT and t >= OT:   # rim shards flying off
        lt = t - OT
        for k in range(6):
            ang = -math.pi / 2 + (k - 2.5) * S.OPEN / 3
            dist = S.R + 420 * lt
            x = S.CX + dist * math.cos(ang) + (k - 2.5) * 60 * lt
            y = S.CY + dist * math.sin(ang) + 900 * lt * lt
            cr.save(); cr.translate(x, y); cr.rotate(lt * (6 + k))
            cr.set_source_rgba(1, 0.3, 0.3, 0.95); cr.rectangle(-22, -5, 44, 10); cr.fill(); cr.restore()
    # balls
    pos, ids = POS[f], IDS[f]
    for (x, y), i in zip(pos, ids):
        draw_ball(cr, float(x), float(y), int(i))
    # arm
    if not S.ARM_LEN:
        return
    th = t * S.ARM_SPD
    for a in (th, th + S.ARM_BEND):
        ex, ey = S.CX + S.ARM_LEN * math.cos(a), S.CY + S.ARM_LEN * math.sin(a)
        cr.set_line_width(2 * S.ARM_W)
        cr.set_source_rgba(*hexc("#fde68a")); cr.move_to(S.CX, S.CY); cr.line_to(ex, ey); cr.stroke()
        cr.set_line_width(5)
        cr.set_source_rgba(1, 1, 1, 0.6); cr.move_to(S.CX, S.CY - 3); cr.line_to(ex, ey - 3); cr.stroke()
    cr.set_source_rgba(*hexc("#f59e0b")); cr.arc(S.CX, S.CY, 16, 0, 2 * math.pi); cr.fill()


def frame(cr, t):
    f = min(NF - 1, int(t * FPS))
    scene(cr, min(t, SIM_T - 1 / FPS), f)
    brand(cr)
    n = spawned_by(min(t, SIM_T))
    if t < OT:
        p = ease_back(t / 0.4)
        text(cr, "WILL IT OVERFLOW?", CX, 190, 92 * clamp(p), "#ffffff", outline=10, maxw=860)
        near = n / max(OC, 1)
        col = "#ffd23f" if near < 0.8 else ("#f87171" if int(t * 6) % 2 else "#ffffff")
        text(cr, f"{n} BALL" + ("" if n == 1 else "S"), CX, 300, 76, col, outline=8)
        if t < 4.0:
            a = clamp(t / 0.3) * clamp((4.0 - t) / 0.3)
            text(cr, "Every hit splits a ball" if SPLIT else "Guess how many it takes", CX, 1450, 54,
                 "#ffffff", outline=7, alpha=a)
        elif near > 0.8:
            text(cr, "ALMOST...", CX, 1450, 70, "#f87171", outline=8)
        else:
            text(cr, "Comment your guess!", CX, 1450, 54, "#ffffff", outline=7, alpha=0.9)
    elif t < SIM_T:
        lt = t - OT
        if lt < 0.25:
            cr.set_source_rgba(1, 1, 1, 0.6 * (1 - lt / 0.25)); cr.paint()
        p = ease_back(lt / 0.4)
        text(cr, "IT OVERFLOWED!", CX, 190, 96 * clamp(p, 0, 1.1), "#f87171", outline=10, maxw=860)
        text(cr, f"at {OC} balls", CX, 300, 76, "#ffd23f", outline=8)
        text(cr, "Was your guess close?", CX, 1450, 56, "#ffffff", outline=7, alpha=clamp(lt / 0.5))
    else:
        et = t - SIM_T
        cr.set_source_rgba(0, 0, 0, 0.7 * clamp(et / 0.3)); cr.paint()
        p = ease_back(et / 0.45)
        text(cr, "IT TOOK", CX, 620, 80 * clamp(p), "#ffffff", outline=8)
        text(cr, str(OC), CX, 800, 240 * clamp(p), "#ffd23f", outline=14)
        text(cr, "BALLS", CX, 990, 90 * clamp(p), "#ffffff", outline=8)
        text(cr, "How close was your guess?", CX, 1170, 58, "#ffffff", outline=7, alpha=clamp(et / 0.5), maxw=860)
        text(cr, "Follow for more satisfying tests", CX, 1290, 46, "#a5b4fc", alpha=clamp((et - 0.4) / 0.5))


def build_audio():
    tr = Track(DUR)
    # music builds: calm -> faster as it fills
    tr.music(bpm=100, start=0, end=OT * 0.5, vol=0.08, drums=False)
    tr.music(bpm=120, start=OT * 0.5, end=OT * 0.8, vol=0.09)
    tr.music(bpm=150, start=OT * 0.8, end=OT, vol=0.10)
    tr.music(bpm=120, start=OT, end=DUR, vol=0.08, chords=[[261.63, 329.63, 392.0], [349.23, 440.0, 523.25],
                                                             [392.0, 493.88, 587.33], [261.63, 329.63, 392.0]])
    for k, (st, i) in enumerate(SPAWNS):
        if st > SIM_T:
            break
        f = 500 + 900 * min(1, k / max(OC, 1)) + 60 * ((int(i) * 7) % 5)
        n = int(0.06 * SR); tt = np.arange(n) / SR
        sig = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 60) * 0.10
        tr.add(st, sig)
    tr.add(OT, chime_up(0.4)); tr.add(OT, whoosh(0.6, 0.4)); tr.add(OT, kick(0.6))
    tr.add(SIM_T, ding(0.4))
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[2])
