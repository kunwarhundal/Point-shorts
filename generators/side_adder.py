"""Physics #6 — "Every bounce adds a side": a ball in a slowly rotating polygon; each wall hit
adds one side (triangle -> 50-gon), leaves an amber string-art chord and plays a marimba note.
Look: cobalt blueprint paper + grid, white technical-drawing polygon, dashed goal circle,
amber->pink chords; TeX Gyre Heros Cn headlines + Latin Modern Mono labels.
usage: python3 side_adder.py SIMFILE OUT.mp4 [still t ...]"""
import sys, os, math, colorsys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
import cairocffi as cairo

W, H = 1080, 1920
CX, CY, R, BR = 520, 920, 400, 20
HEAD, MONO = "TeX Gyre Heros Cn", "Latin Modern Mono"
NAMES = {3: "TRIANGLE", 4: "SQUARE", 5: "PENTAGON", 6: "HEXAGON", 7: "HEPTAGON", 8: "OCTAGON",
         9: "NONAGON", 10: "DECAGON", 11: "HENDECAGON", 12: "DODECAGON", 13: "TRIDECAGON",
         14: "TETRADECAGON", 15: "PENTADECAGON", 16: "HEXADECAGON", 17: "HEPTADECAGON",
         18: "OCTADECAGON", 19: "ENNEADECAGON", 20: "ICOSAGON"}

frames, events, T = [], [], None
for ln in open(sys.argv[1]):
    p = ln.split()
    if p[0] == "F": frames.append((float(p[1]), float(p[2]), int(p[3]), float(p[4])))
    elif p[0] == "E": events.append((float(p[1]), float(p[2]), float(p[3]), int(p[4])))
    elif p[0] == "T": T = float(p[1])
DUR = round(T + 5.2, 2)
NMAX = 50


def txt(cr, s, x, y, size, col=(1, 1, 1), a=1.0, fam=HEAD, bold=True, maxw=860, outline=0, ocol=(0.03, 0.12, 0.33)):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    e = cr.text_extents(s)
    if e[2] > maxw:
        size *= maxw / e[2]; cr.set_font_size(size); e = cr.text_extents(s)
    cr.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1]); cr.text_path(s)
    if outline:
        cr.set_source_rgba(*ocol, a); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*col, a); cr.fill()


BG = None
def bg(cr):
    global BG
    if BG is None:
        sc = P.SCALE
        BG = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * sc), int(H * sc))
        c = cairo.Context(BG); c.scale(sc, sc)
        g = cairo.RadialGradient(CX, CY, 100, CX, CY, 1300)
        g.add_color_stop_rgb(0, 0.09, 0.32, 0.72); g.add_color_stop_rgb(1, 0.03, 0.14, 0.40)
        c.set_source(g); c.paint()
        for step, a, lw in ((40, 0.07, 1), (200, 0.16, 2)):
            c.set_source_rgba(0.75, 0.88, 1, a); c.set_line_width(lw)
            for x in range(0, W + 1, step): c.move_to(x, 0); c.line_to(x, H)
            for y in range(0, H + 1, step): c.move_to(0, y); c.line_to(W, y)
            c.stroke()
        # title block corner, technical-drawing style
        c.set_source_rgba(0.8, 0.9, 1, 0.35); c.set_line_width(2)
        c.rectangle(40, 40, W - 80, H - 80); c.stroke()
        # dashed goal circle + centre cross
        c.set_dash([14, 12]); c.set_line_width(3); c.set_source_rgba(0.8, 0.92, 1, 0.45)
        c.arc(CX, CY, R, 0, 2 * math.pi); c.stroke(); c.set_dash([])
        c.set_line_width(2); c.set_source_rgba(0.8, 0.92, 1, 0.4)
        c.move_to(CX - 18, CY); c.line_to(CX + 18, CY); c.move_to(CX, CY - 18); c.line_to(CX, CY + 18); c.stroke()
        txt(c, "GOAL: CIRCLE", CX, CY - R - 26, 24, (0.8, 0.92, 1), 0.7, MONO)
    cr.save(); cr.identity_matrix(); cr.set_source_surface(BG, 0, 0); cr.paint(); cr.restore()


def chord_col(i):
    h = (0.13 - 0.24 * i / NMAX) % 1.0
    return colorsys.hsv_to_rgb(h, 0.78, 1.0)


def poly(cr, n, th, scale=1.0):
    cr.new_path()
    for k in range(n):
        a = th + 2 * math.pi * k / n - math.pi / 2 - math.pi / n + math.pi / n  # vertex angles
        a = th + 2 * math.pi * k / n - math.pi / 2
        x, y = CX + R * scale * math.cos(a), CY + R * scale * math.sin(a)
        (cr.move_to if k == 0 else cr.line_to)(x, y)
    cr.close_path()


def draw(cr, t):
    fi = min(len(frames) - 1, int(round(t * 30)))
    bx, by, n, th = frames[fi]
    bg(cr)
    past = [e for e in events if e[0] <= t]
    end = t >= T
    te = t - T
    # string-art chords
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    pts = [(CX, CY - 120)] + [(e[1], e[2]) for e in past]
    glow = P.clamp(te / 1.2) if end else 0
    for i in range(1, len(pts)):
        c = chord_col(i)
        age = t - past[i - 1][0]
        fresh = max(0, 1 - age / 0.35)
        cr.set_source_rgba(*c, 0.25 + 0.15 * glow); cr.set_line_width(9 + 6 * fresh)
        cr.move_to(*pts[i - 1]); cr.line_to(*pts[i]); cr.stroke()
        cr.set_source_rgba(*(c[j] * (1 - fresh) + fresh for j in range(3)), 0.95); cr.set_line_width(3.2 + 2 * fresh)
        cr.move_to(*pts[i - 1]); cr.line_to(*pts[i]); cr.stroke()
    # wall
    last_hit = past[-1][0] if past else -9
    pulse = max(0, 1 - (t - last_hit) / 0.18)
    if not end:
        poly(cr, n, th, 1 + 0.012 * pulse)
        cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(16 + 10 * pulse); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(6); cr.stroke()
        if n <= 30:
            for k in range(n):
                a = th + 2 * math.pi * k / n - math.pi / 2
                cr.arc(CX + R * math.cos(a), CY + R * math.sin(a), 7 if n < 16 else 5, 0, 2 * math.pi)
                cr.set_source_rgb(1, 1, 1); cr.fill()
    else:
        f = P.clamp(te / 0.5)
        cr.set_source_rgba(1, 0.95, 0.75, 0.35 * (1 - f) + 0.15); cr.set_line_width(40 - 20 * f)
        cr.arc(CX, CY, R, 0, 2 * math.pi); cr.stroke()
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(7); cr.arc(CX, CY, R, 0, 2 * math.pi); cr.stroke()
    # bounce spark
    if past and t - last_hit < 0.3:
        e = past[-1]; k = (t - last_hit) / 0.3
        cr.set_source_rgba(1, 0.9, 0.5, 1 - k); cr.set_line_width(4)
        cr.arc(e[1], e[2], 10 + 50 * k, 0, 2 * math.pi); cr.stroke()
    # ball + motion trail
    ba = 1 - P.clamp((te - 0.8) / 1.2) if end else 1
    if ba > 0:
        for j in range(6, 0, -1):
            pf = frames[max(0, fi - j)]
            cr.set_source_rgba(1, 0.55, 0.12, 0.12 * ba * (7 - j) / 6)
            cr.arc(pf[0], pf[1], BR * (1 - j * 0.08), 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, ba); cr.arc(bx, by, BR + 4, 0, 2 * math.pi); cr.fill()
        g = cairo.RadialGradient(bx - 6, by - 6, 2, bx, by, BR)
        g.add_color_stop_rgba(0, 1, 0.85, 0.5, ba); g.add_color_stop_rgba(1, 1, 0.42, 0.05, ba)
        cr.set_source(g); cr.arc(bx, by, BR, 0, 2 * math.pi); cr.fill()
    # header
    if t < T + 2.2:
        txt(cr, "PHYSICS #6", CX, 165, 30, (0.8, 0.92, 1), 0.9, MONO)
        hs = 1 + 0.08 * max(0, 1 - t / 0.35)
        txt(cr, "EVERY BOUNCE ADDS A SIDE", CX, 255, 92 * hs, (1, 1, 1), outline=10)
        txt(cr, "Can a triangle become a circle?", CX, 345, 54, (1, 0.83, 0.3), outline=8)
    else:
        k = P.ease_back((t - T - 2.2) / 0.5)
        txt(cr, "PHYSICS #7 TOMORROW", CX, 230, 96 * k, (1, 1, 1), outline=10)
        txt(cr, "Subscribe so you don't miss it", CX, 330, 56 * k, (1, 0.83, 0.3), outline=8)
    # milestone popups
    for m in (10, 20, 30, 40):
        hit = [e for e in events if e[3] == m - 1]
        if hit and 0 <= t - hit[0][0] < 1.0:
            k = t - hit[0][0]
            txt(cr, f"{m} SIDES!", CX, 450 - 20 * k, 70 * P.ease_back(k / 0.25), (1, 0.62, 0.2), 1 - P.clamp((k - 0.7) / 0.3), outline=9)
    # label block
    if not end:
        name = NAMES.get(n, f"{n}-GON")
        ns = 1 + 0.12 * pulse
        txt(cr, name, CX, 1410, 86 * ns, (1, 1, 1), outline=10, maxw=800)
        txt(cr, f"sides = {n:02d}", CX, 1488, 38, (0.8, 0.92, 1), 0.95, MONO)
    else:
        k = P.ease_back(te / 0.4)
        txt(cr, "50 SIDES...", CX, 1395, 80 * k, (1, 1, 1), outline=10)
        txt(cr, "IT LOOKS LIKE A CIRCLE!", CX, 1475, 64 * k, (1, 0.83, 0.3), outline=9)


def audio():
    tr = P.Track(DUR)
    pent = [261.63, 293.66, 329.63, 392.0, 440.0]
    notes = [f * (2 ** o) for o in range(3) for f in pent]
    def marimba(f, vol):
        n = int(0.7 * P.SR); tt = np.arange(n) / P.SR
        w = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7) + 0.35 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 30) \
            + 0.15 * np.sin(2 * np.pi * f * 10 * tt) * np.exp(-tt * 60)
        return w * np.minimum(1, tt / 0.002) * vol
    for i, e in enumerate(events):
        k = i % 28; idx = 14 - abs(14 - k)
        tr.add(e[0], marimba(notes[idx], 0.30 + 0.12 * i / len(events)))
        tr.add(e[0], P.noise(0.03, 0.05, 0.01))
    # pad bed
    chords = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
    bar = 60 / 96 * 4
    t = 0; ci = 0
    while t < T:
        for f in chords[ci % 4]:
            tr.add(t, P.tone(f / 2, bar + 0.3, 0.045, 0.3, bar * 0.9, "tri"))
        tr.add(t, P.tone(chords[ci % 4][0] / 4, bar, 0.09, 0.02, bar * 0.6))
        if t > T * 0.45:
            for b in range(4):
                if t + b * bar / 4 < T: tr.add(t + b * bar / 4, P.kick(0.22))
        t += bar; ci += 1
    for m in (10, 20, 30, 40):
        hit = [e for e in events if e[3] == m - 1]
        if hit: tr.add(hit[0][0] + 0.02, P.chime_up(0.13))
    # riser
    n = int(2.5 * P.SR); tt = np.arange(n) / P.SR
    rs = np.random.RandomState(4).randn(n); rs = np.convolve(rs, np.ones(6) / 6, "same")
    tr.add(T - 2.5, rs * (tt / 2.5) ** 2 * 0.18 + np.sin(2 * np.pi * (200 * tt + 160 * tt ** 2)) * (tt / 2.5) ** 2 * 0.05)
    # payoff
    tr.add(T, P.kick(0.7))
    for f in (130.81, 261.63, 329.63, 392.0, 523.25, 659.25, 783.99):
        tr.add(T, P.bell(f, 3.5, 0.11))
        tr.add(T, P.tone(f / 2, 4.5, 0.05, 0.05, 2.5, "tri"))
    for i, f in enumerate([1046.5, 1318.5, 1568, 2093, 2637, 3136]):
        tr.add(T + 0.25 + i * 0.09, P.bell(f, 1.0, 0.06))
    tr.add(T + 2.2, P.whoosh(0.4, 0.15)); tr.add(T + 2.45, P.pop(0.25))
    return tr


if __name__ == "__main__":
    out = sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3] == "still":
        for s in sys.argv[4:]:
            sc = 0.5; surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * sc), int(H * sc))
            cr = cairo.Context(surf); cr.scale(sc, sc)
            P_SC = P.SCALE; P.SCALE = sc; BG = None; globals()['BG'] = None
            draw(cr, float(s)); P.SCALE = P_SC; globals()['BG'] = None
            surf.write_to_png(f"{out}_{s}.png")
    else:
        print("DUR", DUR, "events", len(events))
        P.render(draw, DUR, audio(), out)
