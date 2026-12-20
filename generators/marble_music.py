"""Marble music: a glossy marble hops down a zigzag staircase of xylophone keys,
landing on the beat so the keys play a public-domain melody.

usage: python3 marble_music.py <song> <out.mp4> [still t1 t2 ...]
songs: twinkle (Twinkle Twinkle Little Star, trad. 1761/1806)
"""
import math, sys, random, colorsys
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
PCOL = {"C": "#ff4757", "D": "#ff8c2e", "E": "#ffd32e", "F": "#4cd964", "G": "#2ed1ff", "A": "#4f7bff", "B": "#b75cff"}


def mel(s, chord):
    out = []
    for tok in s.split():
        n, b = tok.split(":") if ":" in tok else (tok, "1")
        out.append((n, float(b), chord))
    return out


TWINKLE = (mel("C5 C5 G5 G5", "C") + mel("A5 A5", "F") + mel("G5:2", "C") +
           mel("F5 F5", "F") + mel("E5 E5", "C") + mel("D5 D5", "G") + mel("C5:2", "C") +
           mel("G5 G5", "C") + mel("F5 F5", "F") + mel("E5 E5", "C") + mel("D5:2", "G") +
           mel("G5 G5", "C") + mel("F5 F5", "F") + mel("E5 E5", "C") + mel("D5:2", "G") +
           mel("C5 C5 G5 G5", "C") + mel("A5 A5", "F") + mel("G5:2", "C") +
           mel("F5 F5", "F") + mel("E5 E5", "C") + mel("D5 D5", "G") + mel("C5:2", "C"))

CH = {"C": ["C3", "E4", "G4"], "F": ["F2", "A3", "C4"], "G": ["G2", "B3", "D4"]}

SONGS = {"twinkle": dict(notes=TWINKLE, beat=0.40, title=("TWINKLE TWINKLE", "LITTLE STAR"),
                         final="C")}

G = 2600.0
MR = 40          # marble radius
KH = 52          # key thickness
START = 1.2      # first landing time
XL, XR = 300, 700


def layout(cfg):
    notes = cfg["notes"]; beat = cfg["beat"]
    keys = []    # (x, ytop, w, note, t_land, beats)
    t = START; y = 900.0
    for i, (n, b, ch) in enumerate(notes):
        x = XL if i % 2 == 0 else XR
        pitch = "CDEFGAB".index(n[0])
        w = 340 - pitch * 14
        keys.append(dict(x=x, y=y, w=w, note=n, t=t, beats=b, chord=ch))
        t += b * beat
        y += 215 * b + 30 * (b > 1)
    return keys


def marble_pos(keys, t):
    """returns (x, y, key index landed/last, airborne frac)"""
    if t < keys[0]["t"]:
        # drop in from above
        k = keys[0]; dt = keys[0]["t"] - t
        return k["x"], k["y"] - MR - 0.5 * G * dt * dt, -1
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if a["t"] <= t < b["t"]:
            T = b["t"] - a["t"]; u = t - a["t"]
            y0 = a["y"] - MR; y1 = b["y"] - MR
            vy = (y1 - y0 - 0.5 * G * T * T) / T
            # brief roll on the key before hopping (first 8% of the interval)
            x = a["x"] + (b["x"] - a["x"]) * (u / T)
            return x, y0 + vy * u + 0.5 * G * u * u, i
    a = keys[-1]; u = t - a["t"]
    # final: hop off into the star cup below
    T = 0.7; y0 = a["y"] - MR; y1 = a["y"] + 360
    vy = (y1 - y0 - 0.5 * G * T * T) / T
    uu = min(u, T)
    x = a["x"] + (CX - a["x"]) * (uu / T)
    return x, y0 + vy * uu + 0.5 * G * uu * uu, len(keys) - 1


def marimba(f, vol=0.25):
    n = int(1.4 * SR); t = np.arange(n) / SR
    w = (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2)
         + 0.35 * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t * 12)
         + 0.12 * np.sin(2 * np.pi * f * 9.9 * t) * np.exp(-t * 30))
    att = np.minimum(1, t / 0.002)
    return w * att * vol


def build(song):
    cfg = SONGS[song]
    keys = layout(cfg)
    end_t = keys[-1]["t"] + 0.7
    dur = end_t + 3.0
    tr = Track(dur)
    prev = None
    for k in keys:
        f = NOTE[k["note"]]
        tr.add(k["t"], marimba(f, 0.30))
        tr.add(k["t"], pl.bell(f * 2, 0.7, 0.05))
        tr.add(k["t"], pl.noise(0.03, 0.05, 0.008))
        if k["chord"] != prev:
            nm = CH[k["chord"]]
            tr.add(k["t"], pl.tone(NOTE[nm[0]], 1.8, 0.15, 0.005, 0.8))
            for x in nm[1:]:
                tr.add(k["t"], pl.tone(NOTE[x], 1.6, 0.03, 0.04, 0.7, "tri"))
            prev = k["chord"]
    for j, nm in enumerate(["C4", "E5", "G5", "C6", "E6"]):
        tr.add(end_t + j * 0.07, pl.bell(NOTE[nm], 2.4, 0.12))
    tr.add(end_t, pl.chime_up(0.18))
    return cfg, keys, end_t, dur, tr


def lighten(c, k):
    return tuple(min(1, x + (1 - x) * k) for x in c[:3])


def darken(c, k):
    return tuple(x * (1 - k) for x in c[:3])


def make_draw(cfg, keys, end_t):
    pl.FONT = "Poppins"
    rnd = random.Random(5)
    stars = [(rnd.uniform(0, W), rnd.uniform(0, H * 1.6), rnd.uniform(1, 3.2), rnd.uniform(0, 6.28)) for _ in range(140)]
    bgs = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(round(W * pl.SCALE / 2) * 2), int(round(H * pl.SCALE / 2) * 2))
    bc = cairo.Context(bgs); bc.scale(pl.SCALE, pl.SCALE)
    pl.bg_gradient(bc, "#1a1446", "#050414")
    land_t = [k["t"] for k in keys]
    nk = len(keys)
    cup_y = keys[-1]["y"] + 360 + MR

    def cam(t):
        x, y, _ = marble_pos(keys, t)
        # smooth camera: average over a short window
        ys = [marble_pos(keys, t + d)[1] for d in (-0.3, -0.15, 0, 0.15, 0.3)]
        return np.mean(ys) - 860

    def draw(cr, t):
        cr.save(); cr.identity_matrix(); cr.set_source_surface(bgs); cr.paint(); cr.restore()
        cy = cam(t)
        # parallax stars
        for (x, y, s, ph) in stars:
            yy = (y - cy * 0.15) % (H * 1.6)
            if yy > H: continue
            a = 0.35 + 0.35 * math.sin(t * 2.2 + ph)
            cr.arc(x, yy, s, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 0.9, a); cr.fill()
        k_hit = int(np.searchsorted(land_t, t, side="right")) - 1
        cr.save(); cr.translate(0, -cy)
        # star cup at the end
        if cup_y - cy < H + 200:
            glow = 0.5 + 0.5 * max(0, 1 - abs(t - end_t) / 1.0) if t > end_t - 1 else 0.4
            g = cairo.RadialGradient(CX, cup_y, 10, CX, cup_y, 260)
            g.add_color_stop_rgba(0, 1, 0.85, 0.3, 0.55 * glow + (0.4 if t > end_t else 0))
            g.add_color_stop_rgba(1, 1, 0.85, 0.3, 0)
            cr.arc(CX, cup_y, 260, 0, 2 * math.pi); cr.set_source(g); cr.fill()
            s = 1 + (0.25 * pl.ease_back(pl.clamp((t - end_t) / 0.5)) if t > end_t else 0)
            pl.star(cr, CX, cup_y + 40, 150 * s, 5, 0.45)
            sg = cairo.LinearGradient(0, cup_y - 110, 0, cup_y + 190)
            sg.add_color_stop_rgba(0, 1, 0.95, 0.55, 1); sg.add_color_stop_rgba(1, 1, 0.65, 0.1, 1)
            cr.set_source(sg); cr.fill_preserve()
            cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(5); cr.stroke()
        # keys
        for i, k in enumerate(keys):
            ky = k["y"]
            if ky - cy < -100 or ky - cy > H + 100: continue
            col = hexc(PCOL[k["note"][0]])
            since = t - k["t"]
            hit = 0 <= since < 0.5
            dip = 10 * math.exp(-since * 14) * math.sin(since * 40) if 0 <= since < 0.6 else 0
            fl = max(0.0, 1 - since / 0.35) if since >= 0 else 0
            x0 = k["x"] - k["w"] / 2; yk = ky + dip
            # shadow
            cr.set_source_rgba(0, 0, 0, 0.35); pl.rrect(cr, x0 + 8, yk + 14, k["w"], KH, 14); cr.fill()
            # side (pseudo 3D)
            cr.set_source_rgba(*darken(col, 0.45), 1); pl.rrect(cr, x0, yk + 10, k["w"], KH, 14); cr.fill()
            # top
            gtop = cairo.LinearGradient(0, yk, 0, yk + KH)
            gtop.add_color_stop_rgba(0, *lighten(col, 0.45 + 0.4 * fl), 1)
            gtop.add_color_stop_rgba(1, *lighten(col, 0.0 + 0.4 * fl), 1)
            pl.rrect(cr, x0, yk, k["w"], KH, 14); cr.set_source(gtop); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.55); pl.rrect(cr, x0 + 18, yk + 6, k["w"] - 36, 7, 3.5); cr.fill()
            # screws
            for sx in (x0 + 22, x0 + k["w"] - 22):
                cr.arc(sx, yk + KH / 2 + 4, 5, 0, 2 * math.pi); cr.set_source_rgba(0.9, 0.9, 0.95, 0.9); cr.fill()
            text(cr, k["note"][0], k["x"], yk + KH / 2 + 1, 34, "#ffffff", outline=4,
                 outline_color="#00000066"[:7], alpha=0.95)
            if fl > 0:
                g = cairo.RadialGradient(k["x"], yk, 10, k["x"], yk, 220)
                g.add_color_stop_rgba(0, *lighten(col, 0.3), 0.55 * fl); g.add_color_stop_rgba(1, *col[:3], 0)
                cr.arc(k["x"], yk, 220, 0, 2 * math.pi); cr.set_source(g); cr.fill()
            if hit:
                u = since / 0.5
                for j in range(8):
                    ang = j * math.pi / 4 + i
                    rr = 40 + 120 * pl.ease_out(u)
                    cr.arc(k["x"] + math.cos(ang) * rr, yk - 20 + math.sin(ang) * rr * 0.6, 6 * (1 - u), 0, 2 * math.pi)
                    cr.set_source_rgba(*lighten(col, 0.5), 1 - u); cr.fill()
                    pass
        # marble
        mx, my, _ = marble_pos(keys, t)
        mg = cairo.RadialGradient(mx - MR * 0.4, my - MR * 0.45, 2, mx, my, MR)
        mg.add_color_stop_rgba(0, 1, 1, 1, 1)
        mg.add_color_stop_rgba(0.25, 0.75, 0.9, 1, 1)
        mg.add_color_stop_rgba(0.8, 0.25, 0.45, 0.95, 1)
        mg.add_color_stop_rgba(1, 0.1, 0.15, 0.5, 1)
        gl = cairo.RadialGradient(mx, my, MR, mx, my, MR * 2.4)
        gl.add_color_stop_rgba(0, 0.6, 0.8, 1, 0.35); gl.add_color_stop_rgba(1, 0.6, 0.8, 1, 0)
        cr.arc(mx, my, MR * 2.4, 0, 2 * math.pi); cr.set_source(gl); cr.fill()
        cr.arc(mx, my, MR, 0, 2 * math.pi); cr.set_source(mg); cr.fill()
        cr.restore()
        # HUD
        band = cairo.LinearGradient(0, 0, 0, 520)
        band.add_color_stop_rgba(0, 0.03, 0.02, 0.1, 0.95); band.add_color_stop_rgba(0.75, 0.03, 0.02, 0.1, 0.8)
        band.add_color_stop_rgba(1, 0.03, 0.02, 0.1, 0)
        cr.rectangle(0, 0, W, 520); cr.set_source(band); cr.fill()
        a = pl.clamp(1 - (t - 4.0) / 0.6) if t < end_t else 0
        t1, t2 = cfg["title"]
        text(cr, t1, CX, 220, 86, "#ffffff", outline=10, maxw=880)
        text(cr, t2, CX, 318, 86, "#ffd36b", outline=10, maxw=880)
        text(cr, "...played by a marble", CX, 405, 50, "#ffffff", outline=7, maxw=880, bold=True)
        pl.progress_bar(cr, (k_hit + 1) / nk, "#ffd36b")
        if t > end_t:
            te = t - end_t
            text(cr, "Comment the next song!", CX, 1430, 60, "#ffd36b", outline=8,
                 alpha=pl.clamp((te - 0.6) / 0.4), maxw=860)
        pl.brand(cr, 0.7)
    return draw


if __name__ == "__main__":
    song, out = sys.argv[1], sys.argv[2]
    cfg, keys, end_t, dur, tr = build(song)
    print(f"keys={len(keys)} end_t={end_t:.1f} dur={dur:.1f}")
    draw = make_draw(cfg, keys, end_t)
    if len(sys.argv) > 3 and sys.argv[3] == "still":
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        for ts in sys.argv[4:]:
            cr = cairo.Context(surf); draw(cr, float(ts)); surf.write_to_png(out.replace(".mp4", f"_{ts}.png"))
    else:
        pl.render(draw, dur, tr, out)
