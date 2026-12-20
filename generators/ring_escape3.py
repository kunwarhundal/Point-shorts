"""Ring Escape LEVEL 3 (promised in #021; series from #001). 20 rings, tighter spacing.
Look: volcano night (basalt black -> magma red, rising embers, molten rings white-hot inside
-> deep red outside, an ICE ball with frost trail), Inter Display Black + live timer.
usage: SEED=22 python3 ring_escape3.py OUTDIR [still t1 t2..]"""
import os, sys, math, random, subprocess, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ring_escape3_sim as S
import pointlib as P
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
HOLD = 0.6
frames, events, end_t = S.simulate()
NF = len(frames) + int(HOLD * FPS)
DUR = NF / FPS
pops = {}
for (t, k, i) in events:
    if k == "pop":
        pops.setdefault(int(t * FPS), []).append(i)
pop_frames = sorted(pops)
end_f = int(end_t * FPS)
N = S.N_RINGS


def ring_col(i):
    # inner white-hot -> yellow -> orange -> deep red outside
    stops = [(0, (1, 0.98, 0.85)), (0.25, (1, 0.85, 0.25)), (0.55, (1, 0.45, 0.08)), (1, (0.75, 0.06, 0.05))]
    u = i / (N - 1)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if u <= b:
            f = (u - a) / (b - a)
            return tuple(ca[j] + (cb[j] - ca[j]) * f for j in range(3))
    return stops[-1][1]


COLS = [ring_col(i) for i in range(N)]
FONT = "Inter Display"


def text(cr, s, x, y, size, col, a=1.0, weight=cairo.FONT_WEIGHT_BOLD, outline=0, ocol=(0.08, 0.02, 0.02), fam="Inter Display Black"):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, weight)
    cr.set_font_size(size)
    e = cr.text_extents(s)
    if e[2] > 880:
        size *= 880 / e[2]; cr.set_font_size(size); e = cr.text_extents(s)
    cr.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1])
    cr.text_path(s)
    if outline:
        cr.set_source_rgba(*ocol, a); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    c = P.hexc(col) if isinstance(col, str) else col
    cr.set_source_rgba(*c[:3], a); cr.fill()


def background(cr):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.05, 0.03, 0.04)
    g.add_color_stop_rgb(0.6, 0.16, 0.04, 0.03)
    g.add_color_stop_rgb(1, 0.42, 0.07, 0.02)
    cr.set_source(g); cr.paint()
    # magma glow under the arena
    rg = cairo.RadialGradient(S.CX, S.CY, 100, S.CX, S.CY, 700)
    rg.add_color_stop_rgba(0, 1, 0.35, 0.05, 0.22); rg.add_color_stop_rgba(1, 1, 0.2, 0.0, 0)
    cr.set_source(rg); cr.paint()
    # basalt cracks at the bottom
    rng = random.Random(11)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(14):
        x, y = rng.uniform(-50, W), rng.uniform(1520, H)
        cr.move_to(x, y)
        for _ in range(6):
            x += rng.uniform(30, 110); y += rng.uniform(-40, 40); cr.line_to(x, y)
        cr.set_source_rgba(1, 0.45, 0.05, 0.55); cr.set_line_width(rng.uniform(2, 5)); cr.stroke()


bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
background(cairo.Context(bg))

erng = random.Random(5)
EMBERS = [(erng.uniform(0, W), erng.uniform(0, H), erng.uniform(40, 120), erng.uniform(1.5, 4), erng.uniform(0, 6)) for _ in range(70)]
particles, trail = [], []
shake = 0.0
prng = random.Random(9)
state = {"last_pop": -99, "double": -99}


def frame(cr, fi):
    global particles, trail, shake
    t = fi / FPS
    st = frames[min(fi, len(frames) - 1)]
    x, y, rs, cur = st
    cr.set_source_surface(bg, 0, 0); cr.paint()
    for (ex, ey, sp, sz, ph) in EMBERS:
        yy = (ey - sp * t) % H
        xx = ex + 18 * math.sin(t * 1.3 + ph)
        cr.set_source_rgba(1, 0.55 + 0.3 * math.sin(ph), 0.1, 0.55); cr.arc(xx, yy, sz, 0, 2 * math.pi); cr.fill()
    if fi in pops:
        state["last_pop"] = fi
        if len(pops[fi]) >= 2 or (fi - 1) in pops:
            state["double"] = fi
        for i in pops[fi]:
            R = S.rings[i]["r"]
            for _ in range(70):
                a = prng.uniform(0, 2 * math.pi); sp = prng.uniform(200, 800)
                particles.append([S.CX + R * math.cos(a), S.CY + R * math.sin(a), math.cos(a) * sp, math.sin(a) * sp, 1.0, COLS[i], prng.uniform(3, 7)])
        shake = 1.0
    sx = (prng.random() - 0.5) * 16 * shake; sy = (prng.random() - 0.5) * 16 * shake
    shake *= 0.82
    cr.save(); cr.translate(sx, sy)
    gap = math.radians(S.GAP_DEG)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (ang, alive) in enumerate(rs):
        if not alive:
            continue
        R = S.rings[i]["r"]
        active = (i == cur)
        flick = 0.85 + 0.15 * math.sin(t * 9 + i)
        for lw, al in ((14, (0.30 if active else 0.10) * flick), (5.5 if active else 4, 1.0 if active else 0.8)):
            cr.set_line_width(lw); cr.set_source_rgba(*COLS[i], al)
            cr.new_path(); cr.arc(S.CX, S.CY, R, ang + gap, ang + 2 * math.pi); cr.stroke()
    for p in particles:
        p[0] += p[2] / FPS; p[1] += p[3] / FPS; p[2] *= 0.95; p[3] = p[3] * 0.95 + 700 / FPS; p[4] -= 1.1 / FPS
    particles = [p for p in particles if p[4] > 0]
    for p in particles:
        cr.set_source_rgba(*p[5], max(0, p[4])); cr.arc(p[0], p[1], p[6] * p[4], 0, 2 * math.pi); cr.fill()
    trail.append((x, y)); trail = trail[-14:]
    for j, (tx, ty) in enumerate(trail):
        a = (j + 1) / len(trail)
        cr.set_source_rgba(0.75, 0.95, 1, 0.35 * a); cr.arc(tx, ty, S.BALL_R * (0.3 + 0.7 * a), 0, 2 * math.pi); cr.fill()
    gl = cairo.RadialGradient(x, y, 0, x, y, S.BALL_R * 3.2)
    gl.add_color_stop_rgba(0, 0.6, 0.9, 1, 0.7); gl.add_color_stop_rgba(1, 0.6, 0.9, 1, 0)
    cr.set_source(gl); cr.arc(x, y, S.BALL_R * 3.2, 0, 2 * math.pi); cr.fill()
    ig = cairo.RadialGradient(x - 4, y - 4, 1, x, y, S.BALL_R)
    ig.add_color_stop_rgb(0, 1, 1, 1); ig.add_color_stop_rgb(1, 0.45, 0.8, 1)
    cr.set_source(ig); cr.arc(x, y, S.BALL_R, 0, 2 * math.pi); cr.fill()
    cr.restore()
    # ---- header
    tshow = min(t, end_t)
    if cur < N:
        text(cr, "RING ESCAPE  ·  LEVEL 3", 500, 140, 40, (1, 0.6, 0.2), fam="Inter Display", weight=cairo.FONT_WEIGHT_BOLD)
        text(cr, "20 LAVA RINGS", 500, 222, 100, "#ffffff", outline=10)
        text(cr, "Can the ice ball escape?", 500, 300, 46, (0.7, 0.92, 1), fam="Inter Display", weight=cairo.FONT_WEIGHT_BOLD)
        left = N - cur
        pul = 1 + 0.25 * max(0, 1 - (fi - state["last_pop"]) / 8)
        cr.save(); cr.translate(500, 1440); cr.scale(pul, pul)
        text(cr, f"{left} LEFT" if left > 1 else "LAST RING!", 0, 0, 92, COLS[min(cur, N - 1)], outline=10)
        cr.restore()
        if fi - state["double"] < 22:
            a = P.clamp(1 - (fi - state["double"]) / 22)
            text(cr, "DOUBLE!", 500, 1530 - 200, 70, (0.7, 0.95, 1), a, outline=8)
    else:
        u = t - end_t
        sc = P.ease_back(P.clamp(u / 0.35))
        cr.save(); cr.translate(500, 200); cr.scale(max(0.01, sc), max(0.01, sc))
        text(cr, "IT ESCAPED!", 0, 0, 130, (0.75, 0.95, 1), outline=14)
        cr.restore()
        for k in range(3):
            rr = 60 + (u * 520 - k * 90)
            if rr > 0:
                cr.set_line_width(6); cr.set_source_rgba(0.7, 0.95, 1, P.clamp(0.8 - rr / 700))
                cr.arc(S.CX, S.CY, rr, 0, 2 * math.pi); cr.stroke()
        sc2 = P.ease_back(P.clamp((u - 0.2) / 0.4))
        if sc2 > 0.01:
            cr.save(); cr.translate(S.CX, S.CY); cr.rotate(-0.12); cr.scale(sc2, sc2)
            P.rrect(cr, -250, -95, 500, 190, 30); cr.set_source_rgba(0.7, 0.95, 1, 0.95); cr.fill()
            text(cr, "LEVEL 3", 0, -38, 64, (0.1, 0.05, 0.08))
            text(cr, "CLEARED", 0, 40, 84, (0.75, 0.1, 0.05))
            cr.restore()
        text(cr, "20 / 20 LAVA RINGS", 500, 300, 54, (1, 0.7, 0.25), P.clamp(u / 0.4))
        if u > 0.5:
            a = P.clamp((u - 0.5) / 0.3)
            P.rrect(cr, 100, 1300, 800, 220, 34); cr.set_source_rgba(0.08, 0.02, 0.02, 0.88 * a); cr.fill()
            text(cr, "Want LEVEL 4? Comment 4", 500, 1365, 56, (1, 0.75, 0.3), a)
            text(cr, "Subscribe for daily physics", 500, 1450, 44, "#ffffff", a, fam="Inter Display", weight=cairo.FONT_WEIGHT_BOLD)
    # timer
    P.rrect(cr, 385, 352, 230, 60, 30); cr.set_source_rgba(0, 0, 0, 0.45); cr.fill()
    text(cr, f"{int(tshow // 60)}:{tshow % 60:04.1f}", 500, 382, 38, "#ffffff", fam="DejaVu Sans Mono", weight=cairo.FONT_WEIGHT_BOLD)


def audio(path):
    tr = P.Track(DUR)
    # brooding bed: low drone + slow toms that speed up near the end
    n = int(DUR * P.SR); tt = np.arange(n) / P.SR
    drone = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt) + 0.25 * np.sin(2 * np.pi * 110.3 * tt)) * 0.05
    drone *= np.minimum(1, tt / 1.0) * (tt < end_t + 0.2)
    tr.add(0, drone)
    beat = 0.75
    b = 0.0
    while b < end_t:
        tr.add(b, P.kick(0.30))
        b += beat if b < end_t * 0.7 else beat / 2
    tr.add(0, P.whoosh(0.5, 0.25))
    scale = [0, 3, 5, 7, 10]  # minor pentatonic for the lava mood
    bi = 0; lastb = -1
    for (t, k, i) in events:
        if t > end_t + 0.1:
            break
        if k == "bounce":
            if t - lastb < 0.06:
                continue
            lastb = t
            st = scale[bi % 5] + 12 * ((bi // 5) % 2) + (min(i, 19) // 5) * 2
            bi += 1
            tr.add(t, P.tone(330 * 2 ** (st / 12), 0.4, 0.14, 0.002, 0.14, "tri"))
            tr.add(t, P.tone(660 * 2 ** (st / 12), 0.2, 0.04, 0.001, 0.05, "sine"))
        else:
            base = 196 * 2 ** (i * 1.5 / 12)
            for m in (1, 1.2, 1.5, 2):
                tr.add(t, P.bell(base * m, 1.0, 0.06))
            tr.add(t, P.noise(0.3, 0.2, 0.09)); tr.add(t, P.kick(0.4))
    for fq in (523.25, 659.25, 783.99, 1046.5):
        tr.add(end_t, P.bell(fq, 2.2, 0.15))
    tr.add(end_t + 0.05, P.chime_up(0.3))
    tr.add(end_t, P.noise(0.5, 0.25, 0.2))
    tr.write(path)


def render(out):
    d = tempfile.mkdtemp(); wav = os.path.join(d, "a.wav")
    audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for fi in range(NF):
        cr = cairo.Context(surf); frame(cr, fi); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()


if __name__ == "__main__":
    out = sys.argv[1]
    print("seed", S.SEED, "escape at", round(end_t, 2), "dur", round(DUR, 2))
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        ts = [int(float(a) * FPS) for a in sys.argv[3:]]
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        for fi in range(max(ts) + 1):
            cr = cairo.Context(surf); frame(cr, fi)
            if fi in ts:
                surf.write_to_png(os.path.join(out, f"re3_{fi / FPS:.1f}.png"))
    else:
        render(os.path.join(out, "ring-escape-level-3.mp4"))
