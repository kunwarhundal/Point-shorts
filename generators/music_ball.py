"""Music ball Shorts: a ball bounces inside a ring and every bounce plays the next note
of a public-domain song.

Modes:
  grow    - the ball gets bigger with every bounce until it almost fills the ring
  strings - every bounce leaves a string tied to the ball (string-art build-up)

usage: python3 music_ball.py <song> <out.mp4> [still t1 t2 ...]
songs: jingle (Jingle Bells, Pierpont 1857), wish (We Wish You a Merry Christmas, trad.)
"""
import math, sys, colorsys, random
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, CX, SR, hexc, text, Track

pl.FPS = 60
FPS = 60

NOTE = {}
for o in range(2, 7):
    for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        NOTE[f"{n}{o}"] = 440.0 * 2 ** ((o - 4) + (i - 9) / 12)

CH = {  # chord -> bass + pad notes
    "C": ["C3", "E3", "G3"], "F": ["F2", "A3", "C4"], "G": ["G2", "B3", "D4"],
    "D": ["D3", "F#3", "A3"], "A": ["A2", "C#4", "E4"], "B": ["B2", "D#4", "F#4"],
    "Em": ["E3", "G3", "B3"], "Am": ["A2", "C4", "E4"],
}


def seq(notes, chord):
    return [(n, chord) for n in notes.split()]


JINGLE = (seq("E5 E5 E5 E5 E5 E5 E5 G5 C5 D5 E5", "C") +
          seq("F5 F5 F5 F5 F5", "F") + seq("E5 E5 E5 E5 E5", "C") + seq("D5 D5 E5 D5 G5", "G") +
          seq("E5 E5 E5 E5 E5 E5 E5 G5 C5 D5 E5", "C") +
          seq("F5 F5 F5 F5 F5", "F") + seq("E5 E5 E5", "C") + seq("G5 G5 F5 D5", "G") + seq("C5", "C"))

WISH = (seq("D5", "G") + seq("G5 G5 A5 G5 F#5", "G") + seq("E5 E5", "C") +
        seq("E5", "C") + seq("A5 A5 B5 A5 G5", "A") + seq("F#5 D5", "D") +
        seq("D5", "D") + seq("B5 B5 C6 B5 A5", "B") + seq("G5", "Em") + seq("E5", "C") + seq("D5 D5", "D") +
        seq("E5", "C") + seq("A5 F#5", "D") + seq("G5", "G"))

SONGS = {
    "jingle": dict(notes=JINGLE * 2, mode="grow", font="Archivo Black", title=["JINGLE BELLS", "but every bounce", "plays a note"],
                   bg=("#0b1636", "#02040d"), ring="#ffd36b", seed=4, g=1500, r0=18, end_r=0.86,
                   final="C", final_txt="MERRY CHRISTMAS!"),
    "wish": dict(notes=WISH * 2, mode="strings", font="Anton", title=["WE WISH YOU A", "MERRY CHRISTMAS", "...one bounce = one note"],
                 bg=("#2a0610", "#07010a"), ring="#ffffff", seed=11, g=1700, r0=26, end_r=None,
                 final="G", final_txt="HAPPY HOLIDAYS!"),
}

RC = (CX, 900)
RR = 400.0
HOLD = 3.2


def simulate(cfg):
    rnd = random.Random(cfg["seed"])
    n = len(cfg["notes"])
    p = np.array([RC[0] + 70.0, RC[1] - 180.0]); v = np.array([230.0, 0.0])
    r = cfg["r0"]
    dr = (RR * cfg["end_r"] - r) / n if cfg["mode"] == "grow" else 0.0
    sub = 12; dt = 1 / FPS / sub
    frames, hits = [], []
    fi = 0
    while len(hits) < n and fi < FPS * 70:
        for _ in range(sub):
            v[1] += cfg["g"] * dt
            p += v * dt
            d = p - RC; dist = math.hypot(*d)
            if dist + r >= RR:
                nrm = d / dist
                vn = v @ nrm
                if vn > 0:
                    v -= 2 * vn * nrm
                    a = math.radians(rnd.uniform(-4, 4)); c, s = math.cos(a), math.sin(a)
                    v = np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])
                    sp = math.hypot(*v)
                    if sp < 700:
                        v *= 700 / sp
                    hp = RC + nrm * RR
                    hits.append((fi / FPS + _ * dt, hp.copy(), r))
                    r += dr
                    if len(hits) >= n:
                        break
                p = RC + nrm * (RR - r - 0.5)
        frames.append((p.copy(), r))
        fi += 1
    return frames, hits


def hue_col(h, s=0.75, l=0.6, a=1.0):
    rr, gg, bb = colorsys.hls_to_rgb(h % 1, l, s)
    return (rr, gg, bb, a)


def build(song):
    cfg = SONGS[song]
    frames, hits = simulate(cfg)
    end_t = hits[-1][0]
    dur = end_t + HOLD
    # ---- audio
    tr = Track(dur)
    for i, (t, hp, r) in enumerate(hits):
        nt, chord = cfg["notes"][i]
        f = NOTE[nt]
        tr.add(t, pl.bell(f, 1.1, 0.22))
        tr.add(t, pl.tone(f, 0.5, 0.10, 0.002, 0.18, "tri"))
        prev = cfg["notes"][i - 1][1] if i else None
        if chord != prev:
            names = CH[chord]
            tr.add(t, pl.tone(NOTE[names[0]], 1.6, 0.16, 0.005, 0.7, "sine"))
            for nm in names[1:]:
                tr.add(t, pl.tone(NOTE[nm], 1.4, 0.035, 0.03, 0.6, "tri"))
    fc = CH[cfg["final"]]
    for k, nm in enumerate([fc[0]] + fc[1:] + [fc[1][:-1] + "5", fc[2][:-1] + "5"]):
        tr.add(end_t + 0.35 + k * 0.06, pl.bell(NOTE[nm] * (2 if k == 0 else 1), 2.4, 0.13))
    tr.add(end_t + 0.35, pl.chime_up(0.18))
    return cfg, frames, hits, end_t, dur, tr


def make_draw(cfg, frames, hits, end_t):
    pl.FONT = cfg["font"]
    hit_t = [h[0] for h in hits]
    rnd = random.Random(1)
    snow = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 4.5), rnd.uniform(25, 70)) for _ in range(70)]
    bgs = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(round(W * pl.SCALE / 2) * 2), int(round(H * pl.SCALE / 2) * 2))
    bc = cairo.Context(bgs); bc.scale(pl.SCALE, pl.SCALE)
    pl.bg_gradient(bc, *cfg["bg"])
    g = cairo.RadialGradient(RC[0], RC[1], 50, RC[0], RC[1], 700)
    g.add_color_stop_rgba(0, *hexc(cfg["ring"], 0.10)); g.add_color_stop_rgba(1, *hexc(cfg["ring"], 0))
    bc.set_source(g); bc.paint()
    nh = len(hits)

    def draw(cr, t):
        cr.save(); cr.identity_matrix(); cr.set_source_surface(bgs); cr.paint(); cr.restore()
        fi = min(int(t * FPS), len(frames) - 1)
        k = int(np.searchsorted(hit_t, t, side="right"))  # hits so far
        since = t - hit_t[k - 1] if k else 9
        done = t >= end_t
        tend = t - end_t
        # snow
        for (x, y, s, sp) in snow:
            yy = (y + sp * t) % H
            cr.arc(x + 12 * math.sin(t * 0.7 + y), yy, s, 0, 2 * math.pi)
            cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()
        hue = (k * 0.037) % 1
        # strings
        p, r = frames[fi]
        if cfg["mode"] == "strings":
            cr.set_line_width(2.2)
            for i in range(k):
                hp = hits[i][1]
                cr.move_to(*hp); cr.line_to(*p)
                cr.set_source_rgba(*hue_col(i * 0.037, 0.85, 0.62, 0.55)); cr.stroke()
            for i in range(k):
                hp = hits[i][1]
                cr.arc(hp[0], hp[1], 5, 0, 2 * math.pi)
                cr.set_source_rgba(*hue_col(i * 0.037, 0.9, 0.7, 1)); cr.fill()
        # ring
        flash = max(0.0, 1 - since / 0.25)
        if done:
            flash = max(flash, 0.6 + 0.4 * math.sin(tend * 8))
        rc = hue_col(hue, 0.9, 0.62) if cfg["mode"] == "strings" else hexc(cfg["ring"])
        for wdt, a in ((34, 0.10 + 0.25 * flash), (20, 0.18 + 0.3 * flash), (9, 1.0)):
            cr.arc(RC[0], RC[1], RR + 4, 0, 2 * math.pi)
            cr.set_line_width(wdt + 10 * flash)
            cr.set_source_rgba(rc[0], rc[1], rc[2], a); cr.stroke()
        # impact ripple
        if k and since < 0.45:
            hp = hits[k - 1][1]
            u = since / 0.45
            cr.arc(hp[0], hp[1], 18 + 90 * u, 0, 2 * math.pi)
            cr.set_line_width(6 * (1 - u)); cr.set_source_rgba(1, 1, 1, 0.8 * (1 - u)); cr.stroke()
        # trail
        for j in range(14, 0, -1):
            q, rq = frames[max(0, fi - j * 2)]
            a = 0.22 * (1 - j / 15)
            cr.arc(q[0], q[1], rq * (1 - j / 30), 0, 2 * math.pi)
            cr.set_source_rgba(*hue_col(hue, 0.85, 0.6, a)); cr.fill()
        # ball
        pulse = 1 + 0.12 * max(0.0, 1 - since / 0.15)
        rb = r * pulse
        gl = cairo.RadialGradient(p[0], p[1], rb * 0.6, p[0], p[1], rb * 2.2)
        gl.add_color_stop_rgba(0, *hue_col(hue, 0.9, 0.6, 0.45)); gl.add_color_stop_rgba(1, *hue_col(hue, 0.9, 0.6, 0))
        cr.arc(p[0], p[1], rb * 2.2, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
        bg = cairo.RadialGradient(p[0] - rb * 0.35, p[1] - rb * 0.4, rb * 0.05, p[0], p[1], rb)
        bg.add_color_stop_rgba(0, 1, 1, 1, 1)
        bg.add_color_stop_rgba(0.35, *hue_col(hue, 0.9, 0.62))
        bg.add_color_stop_rgba(1, *hue_col(hue, 0.9, 0.35))
        cr.arc(p[0], p[1], rb, 0, 2 * math.pi); cr.set_source(bg); cr.fill()
        # title
        t1, t2, t3 = cfg["title"]
        text(cr, t1, CX, 215, 92, "#ffffff", outline=10, outline_color="#000000", maxw=880)
        text(cr, t2, CX, 318 if cfg["mode"] == "grow" else 322, 62 if cfg["mode"] == "grow" else 92, cfg["ring"] if cfg["mode"] == "grow" else "#ff4d6d",
             outline=8, maxw=880)
        text(cr, t3, CX, 405 if cfg["mode"] == "grow" else 412, 56 if cfg["mode"] == "grow" else 50, "#ffffff",
             outline=7, maxw=880, alpha=0.95)
        # counter
        text(cr, f"NOTE {k}/{nh}", CX, 1365, 54, "#ffffff", outline=7, alpha=0.9)
        pl.progress_bar(cr, k / nh, cfg["ring"] if cfg["mode"] == "grow" else "#ff4d6d")
        # end card
        if done:
            a = pl.clamp(tend / 0.4)
            s = pl.ease_back(pl.clamp(tend / 0.5))
            text(cr, cfg["final_txt"], CX, RC[1], 84 * max(0.2, s), "#ffffff", outline=12, alpha=a, maxw=860)
            a2 = pl.clamp((tend - 0.9) / 0.4)
            text(cr, "Comment the next song!", CX, 1450, 58, "#ffd36b", outline=8, alpha=a2, maxw=860)
        pl.brand(cr, 0.7)
    return draw


if __name__ == "__main__":
    song, out = sys.argv[1], sys.argv[2]
    cfg, frames, hits, end_t, dur, tr = build(song)
    gaps = np.diff([h[0] for h in hits])
    print(f"notes={len(hits)} end_t={end_t:.1f}s dur={dur:.1f}s gap min={gaps.min():.3f} med={np.median(gaps):.3f} max={gaps.max():.3f}")
    draw = make_draw(cfg, frames, hits, end_t)
    if len(sys.argv) > 3 and sys.argv[3] == "still":
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        for ts in sys.argv[4:]:
            cr = cairo.Context(surf); draw(cr, float(ts)); surf.write_to_png(out.replace(".mp4", f"_{ts}.png"))
        if not sys.argv[4:]:
            pass
    elif len(sys.argv) > 3 and sys.argv[3] == "sim":
        pass
    else:
        pl.render(draw, dur, tr, out)
