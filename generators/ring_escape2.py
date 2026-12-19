"""Ring Escape LEVEL 2 (follow-up to #001 "Can the ball escape all 10 rings?").
15 rings, smaller gaps. Look: synthwave sunset (plum sky, sun stripes, hot gradient rings,
cyan comet ball), Anton type. usage: SEED=5 python3 ring_escape2.py OUTDIR [still t1 t2..]"""
import os, sys, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ring_escape2_sim as S
import pointlib as P
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
HOLD = 1.6
frames, events, end_t = S.simulate()
NF = len(frames) + int(HOLD * FPS)
DUR = NF / FPS
pops = {}
for (t, k, i) in events:
    if k == "pop":
        pops.setdefault(int(t * FPS), []).append(i)
bounce_frames = set(int(t * FPS) for (t, k, i) in events if k == "bounce")
end_f = int(end_t * FPS)

RING_COLS = ["#fff35c", "#ffd23f", "#ffb03a", "#ff8f3f", "#ff6f4f", "#ff5a6e", "#ff4f8b",
             "#f74aa6", "#e84cc0", "#d150d6", "#b356e6", "#935cf0", "#7463f2", "#5a6bf0", "#4f7cf0"]
FONT_H = "Anton"


def text(cr, s, x, y, size, col, a=1.0, font=FONT_H, outline=0, ocol="#1a0630"):
    cr.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    e = cr.text_extents(s)
    if e[2] > 880:
        size *= 880 / e[2]; cr.set_font_size(size); e = cr.text_extents(s)
    cr.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1])
    cr.text_path(s)
    if outline:
        cr.set_source_rgba(*P.hexc(ocol, a)); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.stroke_preserve()
    cr.set_source_rgba(*P.hexc(col, a)); cr.fill()


def background(cr):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.08, 0.02, 0.16)
    g.add_color_stop_rgb(0.55, 0.22, 0.04, 0.32)
    g.add_color_stop_rgb(1, 0.55, 0.10, 0.38)
    cr.set_source(g); cr.paint()
    # striped sun behind the rings
    cx, cy, r = S.CX, S.CY + 40, 520
    sg = cairo.LinearGradient(0, cy - r, 0, cy + r)
    sg.add_color_stop_rgba(0, 1, 0.62, 0.30, 0.30)
    sg.add_color_stop_rgba(1, 1, 0.22, 0.62, 0.20)
    cr.save(); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.clip()
    cr.set_source(sg)
    y = cy - r
    k = 0
    while y < cy + r:
        h = 46 - k * 1.2
        cr.rectangle(cx - r, y, 2 * r, max(8, h)); cr.fill()
        y += max(8, h) + 6 + k * 1.3; k += 1
    cr.restore()
    # horizon grid
    cr.set_line_width(2)
    hy = 1560
    for i in range(12):
        y = hy + (i ** 1.7) * 6
        cr.set_source_rgba(1, 0.4, 0.8, 0.25); cr.move_to(0, y); cr.line_to(W, y); cr.stroke()
    for i in range(-10, 11):
        cr.set_source_rgba(1, 0.4, 0.8, 0.2); cr.move_to(S.CX + i * 30, hy); cr.line_to(S.CX + i * 160, H); cr.stroke()
    # stars
    rng = random.Random(4)
    for _ in range(70):
        cr.set_source_rgba(1, 1, 1, rng.uniform(0.2, 0.7)); cr.arc(rng.uniform(0, W), rng.uniform(0, 1250), rng.uniform(1, 2.6), 0, 2 * math.pi); cr.fill()


bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
background(cairo.Context(bg))

particles = []
trail = []
shake = 0.0
prng = random.Random(9)


def frame(cr, fi):
    global particles, trail, shake
    t = fi / FPS
    st = frames[min(fi, len(frames) - 1)]
    x, y, rs, cur = st
    cr.set_source_surface(bg, 0, 0); cr.paint()
    for i in pops.get(fi, []):
        col = P.hexc(RING_COLS[i])[:3]
        R = S.rings[i]["r"]
        for _ in range(90):
            a = prng.uniform(0, 2 * math.pi); sp = prng.uniform(200, 900)
            particles.append([S.CX + R * math.cos(a), S.CY + R * math.sin(a), math.cos(a) * sp, math.sin(a) * sp, 1.0, col, prng.uniform(3, 8)])
        shake = 1.0
    sx = (prng.random() - 0.5) * 18 * shake; sy = (prng.random() - 0.5) * 18 * shake
    shake *= 0.82
    cr.save(); cr.translate(sx, sy)
    gap = math.radians(S.GAP_DEG)
    for i, (ang, alive) in enumerate(rs):
        if not alive:
            continue
        col = P.hexc(RING_COLS[i])[:3]
        R = S.rings[i]["r"]
        active = (i == cur)
        for lw, al in ((16, 0.18 if active else 0.08), (6 if active else 4.5, 1.0 if active else 0.75)):
            cr.set_line_width(lw); cr.set_source_rgba(*col, al)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.new_path(); cr.arc(S.CX, S.CY, R, ang + gap, ang + 2 * math.pi); cr.stroke()
    # particles
    for p in particles:
        p[0] += p[2] / FPS; p[1] += p[3] / FPS; p[2] *= 0.96; p[3] = p[3] * 0.96 + 900 / FPS; p[4] -= 1.0 / FPS
    particles = [p for p in particles if p[4] > 0]
    for p in particles:
        cr.set_source_rgba(*p[5], max(0, p[4])); cr.arc(p[0], p[1], p[6] * p[4], 0, 2 * math.pi); cr.fill()
    # comet trail
    trail.append((x, y)); trail = trail[-18:]
    for j, (tx, ty) in enumerate(trail):
        a = (j + 1) / len(trail)
        cr.set_source_rgba(0.3, 1, 1, 0.35 * a); cr.arc(tx, ty, S.BALL_R * (0.3 + 0.7 * a), 0, 2 * math.pi); cr.fill()
    gl = cairo.RadialGradient(x, y, 0, x, y, S.BALL_R * 3)
    gl.add_color_stop_rgba(0, 0.4, 1, 1, 0.6); gl.add_color_stop_rgba(1, 0.4, 1, 1, 0)
    cr.set_source(gl); cr.arc(x, y, S.BALL_R * 3, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(0.85, 1, 1); cr.arc(x, y, S.BALL_R, 0, 2 * math.pi); cr.fill()
    cr.restore()
    # header
    if cur < S.N_RINGS:
        text(cr, "RING ESCAPE  ·  LEVEL 2", 500, 175, 44, "#5ff6ff")
        text(cr, "15 RINGS. SMALLER GAPS.", 500, 262, 86, "#ffffff", outline=10)
        text(cr, "Level 1 had 10. Can it escape?", 500, 345, 40, "#ffd6f2", font="DM Sans")
        left = S.N_RINGS - cur
        c = RING_COLS[min(cur, S.N_RINGS - 1)]
        pul = 1 + 0.25 * max(0, 1 - (fi - max([f for f in pops if f <= fi] or [-99])) / 8)
        cr.save(); cr.translate(500, 1440); cr.scale(pul, pul)
        text(cr, f"{left} LEFT" if left > 1 else "LAST RING!", 0, 0, 96, c, outline=10)
        cr.restore()
    else:
        u = t - end_t
        sc = P.ease_back(u / 0.35)
        cr.save(); cr.translate(500, 270); cr.scale(sc, sc)
        text(cr, "IT ESCAPED!", 0, 0, 140, "#fff35c", outline=14)
        cr.restore()
        text(cr, "15 / 15 RINGS CLEARED", 500, 410, 54, "#ff8fd0", P.clamp(u / 0.4))
        if u > 0.6:
            a = P.clamp((u - 0.6) / 0.3)
            P.rrect(cr, 110, 1300, 780, 220, 34); cr.set_source_rgba(0.08, 0.02, 0.16, 0.85 * a); cr.fill()
            text(cr, "LEVEL 3 TOMORROW: 20 RINGS", 500, 1365, 56, "#5ff6ff", a)
            text(cr, "Subscribe so you don't miss it", 500, 1450, 44, "#ffffff", a, font="DM Sans")
    P.text  # keep import used
    return cr


def render(out):
    import subprocess, tempfile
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


def audio(path):
    tr = P.Track(DUR)
    # dark synthwave bed: slow arpeggio + bass, kicks on beats
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [261.63, 329.63, 392.0], [196.0, 246.94, 293.66]]
    tr.music(bpm=96, chords=chords, start=0, end=end_t, vol=0.07, drums=True, bells=False)
    tr.add(0, P.whoosh(0.5, 0.25))
    scale = [0, 2, 4, 7, 9]
    bi = 0; lastb = -1
    for (t, k, i) in events:
        if k == "bounce":
            if t - lastb < 0.06:
                continue
            lastb = t
            ring = min(i, 14)
            st = scale[bi % 5] + 12 * ((bi // 5) % 2) + (ring // 5) * 2
            bi += 1
            tr.add(t, P.tone(392 * 2 ** (st / 12), 0.35, 0.16, 0.002, 0.12, "saw"))
        else:
            base = 220 * 2 ** (i * 2 / 12)
            for m in (1, 1.25, 1.5, 2):
                tr.add(t, P.bell(base * m, 1.0, 0.07))
            tr.add(t, P.noise(0.25, 0.18, 0.08)); tr.add(t, P.kick(0.4))
    # tension: heartbeat while on the last ring
    last_start = [t for (t, k, i) in events if k == "pop"][-2]
    tt = last_start + 0.3
    while tt < end_t - 0.1:
        tr.add(tt, P.kick(0.45)); tr.add(tt + 0.22, P.kick(0.3)); tt += 0.8
    for f in (523.25, 659.25, 783.99, 1046.5):
        tr.add(end_t, P.bell(f, 2.5, 0.16))
    tr.add(end_t + 0.05, P.chime_up(0.3))
    tr.music(bpm=96, chords=[[261.63, 329.63, 392.0], [293.66, 349.23, 440.0]], start=end_t + 0.6, end=DUR, vol=0.06, drums=False, bells=True)
    tr.write(path)


if __name__ == "__main__":
    out = sys.argv[1]
    print("seed", S.SEED, "escape at", round(end_t, 2), "dur", round(DUR, 2))
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        ts = [float(a) for a in sys.argv[3:]]
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        for fi in range(NF):
            cr = cairo.Context(surf); frame(cr, fi)
            for tt in ts:
                if int(tt * FPS) == fi:
                    surf.write_to_png(os.path.join(out, f"re_{tt}.png"))
    else:
        render(os.path.join(out, "ring-escape-level-2.mp4"))
