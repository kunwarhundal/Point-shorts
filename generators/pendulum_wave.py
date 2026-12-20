"""Physics #5 — Pendulum Wave. 16 pendulums seen from above; they fall out of step into snakes,
2/3/4 lines and chaos, then line up again after exactly 30 s (sim: pendulum_wave.c).
Look: pastel dawn (peach -> lavender -> sky), glossy pastel bobs, ink-navy ribbon, Poppins.
usage: python3 pendulum_wave.py OUTDIR [still t1 t2 ...]"""
import os, sys, math, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
T_ALIGN, N0, DUR = 30.0, 24, 33.5
HERE = os.path.dirname(os.path.abspath(__file__))
subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", os.path.join(HERE, "pendulum_wave.c"), "-o", "/tmp/pw", "-lm"], check=True)
raw = subprocess.run(["/tmp/pw", str(T_ALIGN), str(N0), str(DUR)], capture_output=True, text=True, check=True).stdout.split("\n")
N, F = map(int, raw[0].split())
POS = np.array([[float(v) for v in raw[1 + f].split()] for f in range(F)])
EVENTS = [(float(l.split()[1]), int(l.split()[2])) for l in raw[1 + F:] if l.startswith("E")]

CX, AMP = 500, 320
Y0, DY = 520, 60
BR = 23
FONT = "Poppins"
INK = "#2b2d5c"
# pastel rainbow per pendulum (long -> short)
COLS = []
for k in range(N):
    h = (0.97 + k / N * 0.8) % 1.0
    import colorsys
    r, g, b = colorsys.hls_to_rgb(h, 0.70, 0.85)
    COLS.append((r, g, b))

LABELS = [(T_ALIGN / 4, "4 LINES"), (T_ALIGN / 3, "3 LINES"), (T_ALIGN / 2, "2 LINES"),
          (2 * T_ALIGN / 3, "3 LINES AGAIN"), (3 * T_ALIGN / 4, "4 LINES AGAIN")]


def text(cr, s, x, y, size, col, a=1.0, weight="Bold", maxw=880, font=None):
    fam = font or FONT
    cr.select_font_face(fam if weight == "Regular" else f"{fam} {weight}" if weight not in ("Bold",) else fam,
                        cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if weight == "Bold" else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    e = cr.text_extents(s)
    if e[2] > maxw:
        size *= maxw / e[2]; cr.set_font_size(size); e = cr.text_extents(s)
    cr.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1])
    cr.set_source_rgba(*P.hexc(col, a)); cr.show_text(s)


def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *P.hexc("#ffe3d3")[:3])
    g.add_color_stop_rgb(0.5, *P.hexc("#ece0fa")[:3])
    g.add_color_stop_rgb(1, *P.hexc("#cfe6f7")[:3])
    cr.set_source(g); cr.paint()
    # soft sun disc
    rg = cairo.RadialGradient(820, 300, 0, 820, 300, 420)
    rg.add_color_stop_rgba(0, 1, 1, 1, 0.65); rg.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.set_source(rg); cr.paint()
    # top rail (pivot bar) and tracks
    for k in range(N):
        y = Y0 + k * DY
        cr.set_source_rgba(*P.hexc(INK, 0.10)); cr.set_line_width(2)
        cr.set_dash([6, 10]); cr.move_to(CX - AMP - 30, y); cr.line_to(CX + AMP + 30, y); cr.stroke()
    cr.set_dash([])
    cr.set_source_rgba(*P.hexc(INK, 0.22)); cr.set_line_width(3)
    cr.move_to(CX, Y0 - 40); cr.line_to(CX, Y0 + (N - 1) * DY + 40); cr.stroke()
    # little length labels (long / short)
    text(cr, "LONGEST", CX - AMP - 20, Y0 - 50, 22, INK, 0.45, maxw=300)
    text(cr, "SHORTEST", CX - AMP - 10, Y0 + (N - 1) * DY + 50, 22, INK, 0.45, maxw=300)
    return s


BG = make_bg()
TRAIL = 7


def bob_xy(f, k):
    return CX + AMP * POS[min(f, F - 1), k], Y0 + k * DY


def frame(cr, fi):
    t = fi / FPS
    cr.set_source_surface(BG, 0, 0); cr.paint()
    # ghost trails
    for j in range(TRAIL, 0, -1):
        ff = max(0, fi - j * 2)
        a = 0.10 * (1 - j / (TRAIL + 1))
        for k in range(N):
            x, y = bob_xy(ff, k)
            cr.set_source_rgba(*COLS[k], a * 2.2); cr.arc(x, y, BR * (1 - j * 0.07), 0, 2 * math.pi); cr.fill()
    # ribbon through all bobs (Catmull-Rom)
    pts = [bob_xy(fi, k) for k in range(N)]
    cr.set_line_width(5); cr.set_source_rgba(*P.hexc(INK, 0.55))
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(*pts[0])
    for i in range(N - 1):
        p0 = pts[max(0, i - 1)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(N - 1, i + 2)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        cr.curve_to(*c1, *c2, *p2)
    cr.stroke()
    # align flash
    dt_al = t - T_ALIGN
    if -0.05 < dt_al < 0.9:
        a = P.clamp(1 - dt_al / 0.9)
        cr.set_source_rgba(1, 1, 1, 0.55 * a); cr.paint()
    # bobs
    for k, (x, y) in enumerate(pts):
        cr.set_source_rgba(*P.hexc(INK, 0.16)); cr.arc(x + 6, y + 9, BR, 0, 2 * math.pi); cr.fill()
        g = cairo.RadialGradient(x - 8, y - 9, 2, x, y, BR)
        g.add_color_stop_rgb(0, 1, 1, 1)
        g.add_color_stop_rgb(0.35, *COLS[k])
        g.add_color_stop_rgb(1, *(c * 0.78 for c in COLS[k]))
        cr.set_source(g); cr.arc(x, y, BR, 0, 2 * math.pi); cr.fill()
    # ---- text
    text(cr, "PHYSICS #5  ·  PENDULUM WAVE", 500, 150, 34, "#7a5fc4", weight="Bold")
    if t < T_ALIGN:
        a = 1.0
        text(cr, "16 pendulums. 16 lengths.", 500, 245, 62, INK)
        text(cr, "Watch them line up again", 500, 330, 70, "#e2557d")
        rem = max(0, T_ALIGN - t)
        # countdown pill
        P.rrect(cr, 330, 1440, 340, 74, 37); cr.set_source_rgba(1, 1, 1, 0.75); cr.fill()
        text(cr, f"back in line in 0:{int(math.ceil(rem)):02d}", 500, 1477, 34, INK)
        # pattern labels
        for (lt, lab) in LABELS:
            u = t - lt
            if -0.35 < u < 1.4:
                a = P.clamp((u + 0.35) / 0.25) * P.clamp((1.4 - u) / 0.3)
                sc = 0.85 + 0.15 * P.ease_back(P.clamp((u + 0.35) / 0.35))
                cr.save(); cr.translate(500, 420); cr.scale(sc, sc)
                P.rrect(cr, -230, -42, 460, 84, 42); cr.set_source_rgba(*P.hexc(INK, 0.9 * a)); cr.fill()
                text(cr, lab, 0, 0, 44, "#ffffff", a)
                cr.restore()
    else:
        u = t - T_ALIGN
        sc = P.ease_back(P.clamp(u / 0.4))
        cr.save(); cr.translate(500, 270); cr.scale(max(0.01, sc), max(0.01, sc))
        text(cr, "BACK IN LINE!", 0, 0, 110, "#e2557d")
        cr.restore()
        text(cr, "after exactly 30 seconds", 500, 370, 48, INK, P.clamp(u / 0.5))
        if u > 0.8:
            a = P.clamp((u - 0.8) / 0.4)
            P.rrect(cr, 110, 1400, 780, 130, 34); cr.set_source_rgba(*P.hexc(INK, 0.92 * a)); cr.fill()
            text(cr, "Physics #6 tomorrow · subscribe", 500, 1448, 44, "#ffffff", a)
            text(cr, "Which pattern was your favourite?", 500, 1497, 30, "#ffd3e0", a, weight="Regular")


def audio(path):
    tr = P.Track(DUR)
    # soft pad bed (no drums): Cmaj9-ish wash
    chords = [[261.63, 329.63, 392.0, 493.88], [220.0, 261.63, 329.63, 392.0], [174.61, 220.0, 261.63, 329.63], [196.0, 246.94, 293.66, 392.0]]
    bar = 4.0
    tt, ci = 0.0, 0
    while tt < DUR:
        for fq in chords[ci % 4]:
            tr.add(tt, P.tone(fq / 2, bar + 1.0, 0.035, 0.8, 2.5, "tri"))
        tt += bar; ci += 1
    # pentatonic note per pendulum (long = low)
    pent = [0, 2, 4, 7, 9]
    notes = [261.63 * 2 ** ((pent[k % 5] + 12 * (k // 5)) / 12) for k in range(N)]

    def pluck(fq, vol):
        n = int(0.6 * P.SR); tt_ = np.arange(n) / P.SR
        w = np.sin(2 * np.pi * fq * tt_) + 0.35 * np.sin(4 * np.pi * fq * tt_) * np.exp(-tt_ * 12)
        return w * np.minimum(1, tt_ / 0.002) * np.exp(-tt_ * 7) * vol
    for k in range(N):  # t=0 release chord
        tr.add(0.0, pluck(notes[k], 0.05))
    for (et, k) in EVENTS:
        if et < DUR - 0.1:
            tr.add(et, pluck(notes[k], 0.045))
    # riser into the realignment
    n = int(3.0 * P.SR); tt_ = np.arange(n) / P.SR
    rs = np.random.RandomState(3).randn(n); rs = np.convolve(rs, np.ones(30) / 30, mode="same")
    tr.add(T_ALIGN - 3.0, rs * (tt_ / 3.0) ** 2 * 0.25)
    for fq in (523.25, 659.25, 783.99, 1046.5, 1318.5):
        tr.add(T_ALIGN, P.bell(fq, 2.8, 0.09))
    tr.add(T_ALIGN, P.kick(0.35))
    tr.add(T_ALIGN + 0.05, P.chime_up(0.22))
    tr.add(0.0, P.whoosh(0.5, 0.18))
    tr.write(path)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        for tt in sys.argv[3:]:
            cr = cairo.Context(surf); frame(cr, int(float(tt) * FPS)); surf.write_to_png(os.path.join(out, f"pw_{tt}.png"))
    else:
        P.render(lambda cr, t: frame(cr, int(round(t * FPS))), DUR, type("Tr", (), {"write": staticmethod(audio)}), os.path.join(out, "pendulum-wave.mp4"))
