"""Shared helpers for Poińt Shorts generators: cairo drawing, numpy audio, ffmpeg render.

Safe area for text: x in [60, 940], y in [110, 1500] (keeps clear of the bottom 20%
and right 12% that YouTube's UI covers). Content is centred on CX = 500.
"""
import math, subprocess, wave, os, tempfile
import numpy as np
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
CX = 500
SR = 44100
FONT = "DejaVu Sans"


# ---------------------------------------------------------------- easing / util
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_back(t):
    t = clamp(t)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


# ---------------------------------------------------------------- drawing
def bg_gradient(cr, top, bottom):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc(top))
    g.add_color_stop_rgba(1, *hexc(bottom))
    cr.set_source(g)
    cr.paint()


def rrect(cr, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


from collections import namedtuple
_Ext = namedtuple("_Ext", "x_bearing y_bearing width height x_advance y_advance")


def _ext(cr, s):
    return _Ext(*cr.text_extents(s))


def text(cr, s, x, y, size, color="#ffffff", bold=True, align="center", outline=0,
         outline_color="#000000", alpha=1.0, maxw=None):
    """Draw text with its visual centre-line at y. Returns width."""
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    ext = _ext(cr, s)
    if maxw and ext.width > maxw:
        size = size * maxw / ext.width
        cr.set_font_size(size)
        ext = _ext(cr, s)
    if align == "center":
        tx = x - ext.width / 2 - ext.x_bearing
    elif align == "left":
        tx = x - ext.x_bearing
    else:
        tx = x - ext.width - ext.x_bearing
    ty = y - ext.height / 2 - ext.y_bearing
    cr.move_to(tx, ty)
    cr.text_path(s)
    if outline:
        cr.set_source_rgba(*hexc(outline_color, alpha))
        cr.set_line_width(outline)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.stroke_preserve()
    cr.set_source_rgba(*hexc(color, alpha))
    cr.fill()
    return ext.width


def wrap(cr, s, size, maxw, bold=True):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if _ext(cr, t).width <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(cr, s, x, y, size, color="#ffffff", maxw=820, lh=1.22, **kw):
    lines = wrap(cr, s, size, maxw, kw.get("bold", True))
    n = len(lines)
    for i, ln in enumerate(lines):
        text(cr, ln, x, y + (i - (n - 1) / 2) * size * lh, size, color, **kw)
    return n


def star(cr, x, y, r, points=5, inner=0.45, rot=-math.pi / 2):
    cr.new_path()
    for i in range(points * 2):
        rr = r if i % 2 == 0 else r * inner
        a = rot + i * math.pi / points
        (cr.move_to if i == 0 else cr.line_to)(x + rr * math.cos(a), y + rr * math.sin(a))
    cr.close_path()


def snowflake(cr, x, y, r, color="#ffffff", alpha=1.0, lw=None):
    cr.save()
    cr.set_source_rgba(*hexc(color, alpha))
    cr.set_line_width(lw or max(1.5, r * 0.14))
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(6):
        a = i * math.pi / 3
        ex, ey = x + r * math.cos(a), y + r * math.sin(a)
        cr.move_to(x, y); cr.line_to(ex, ey)
        for s in (-1, 1):
            mx, my = x + 0.6 * r * math.cos(a), y + 0.6 * r * math.sin(a)
            b = a + s * 0.7
            cr.move_to(mx, my); cr.line_to(mx + 0.3 * r * math.cos(b), my + 0.3 * r * math.sin(b))
    cr.stroke()
    cr.restore()


def snowfall(cr, t, n=40, seed=3, alpha=0.5):
    rng = np.random.RandomState(seed)
    xs, sp, sz, ph = rng.rand(n) * W, 40 + rng.rand(n) * 80, 3 + rng.rand(n) * 7, rng.rand(n) * 6
    for i in range(n):
        y = (rng.rand() * H + sp[i] * t) % (H + 40) - 20
        x = (xs[i] + 25 * math.sin(t * 0.8 + ph[i])) % W
        cr.set_source_rgba(1, 1, 1, alpha)
        cr.arc(x, y, sz[i], 0, 2 * math.pi)
        cr.fill()


def progress_bar(cr, frac, color="#ffd23f"):
    cr.set_source_rgba(1, 1, 1, 0.18)
    rrect(cr, 60, 70, 880, 14, 7); cr.fill()
    cr.set_source_rgba(*hexc(color))
    rrect(cr, 60, 70, max(14, 880 * clamp(frac)), 14, 7); cr.fill()


def countdown_ring(cr, x, y, r, frac, num, color="#ffd23f"):
    cr.set_source_rgba(0, 0, 0, 0.45)
    cr.arc(x, y, r + 10, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(12)
    cr.set_source_rgba(1, 1, 1, 0.2)
    cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
    cr.set_source_rgba(*hexc(color))
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(frac))
    cr.stroke()
    text(cr, str(num), x, y, r * 1.05, "#ffffff")


def brand(cr, alpha=0.8):
    text(cr, "POIŃT", 60, 130, 34, "#ffffff", align="left", alpha=alpha)


# ---------------------------------------------------------------- audio
def _env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def tone(f, dur, vol=0.3, a=0.005, d=0.25, kind="sine"):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if kind == "sine":
        w = np.sin(2 * np.pi * f * t)
    elif kind == "tri":
        w = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f * t))
    elif kind == "square":
        w = np.sign(np.sin(2 * np.pi * f * t)) * 0.5
    else:
        w = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)
    return w * _env(n, a, d) * vol


def bell(f, dur=1.2, vol=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    w = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3)
         + 0.3 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6))
    return w * _env(n, 0.002, 0.5) * vol


def noise(dur, vol=0.2, d=0.05, hp=True):
    n = int(dur * SR)
    w = np.random.RandomState(int(dur * 1000)).randn(n)
    if hp:
        w = np.diff(np.concatenate([[0], w]))
    return w * _env(n, 0.001, d) * vol


def whoosh(dur=0.4, vol=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    w = np.random.RandomState(7).randn(n)
    # simple moving-average lowpass with sweeping width
    out = np.convolve(w, np.ones(12) / 12, mode="same")
    env = np.sin(np.pi * t / dur) ** 2
    return out * env * vol * 2


def kick(vol=0.5):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = 50 + 120 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * vol


def tick(vol=0.25):
    return tone(1800, 0.05, vol, 0.001, 0.015, "square")


def ding(vol=0.35):
    a = bell(1318.5, 1.0, vol); a[:int(0.8 * SR)] += bell(1975.5, 0.8, vol * 0.5); return a


def buzz(vol=0.25):
    return tone(140, 0.35, vol, 0.005, 0.2, "square")


def pop(vol=0.3):
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 900 - 600 * t / 0.12
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * vol


def chime_up(vol=0.25):
    out = np.zeros(int(1.0 * SR))
    for i, f in enumerate([1046.5, 1318.5, 1568, 2093]):
        s = bell(f, 0.8, vol)
        o = int(i * 0.07 * SR)
        out[o:o + len(s)] += s[:len(out) - o]
    return out


class Track:
    def __init__(self, dur):
        self.buf = np.zeros(int(dur * SR) + SR)
        self.dur = dur

    def add(self, t, sig):
        o = int(t * SR)
        if o >= len(self.buf):
            return
        e = min(len(self.buf), o + len(sig))
        self.buf[o:e] += sig[:e - o]

    def music(self, bpm=118, chords=None, start=0.0, end=None, vol=0.12, drums=True, bells=True):
        """Cheerful synth loop: pad chords + bass + optional kick/hat + bell arpeggio."""
        end = end or self.dur
        chords = chords or [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63],
                            [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
        beat = 60 / bpm
        bar = beat * 4
        t = start; ci = 0
        while t < end:
            ch = chords[ci % len(chords)]
            for f in ch:
                self.add(t, tone(f, bar, vol * 0.5, 0.05, bar * 0.8, "tri"))
            self.add(t, tone(ch[0] / 2, bar, vol * 0.9, 0.01, bar * 0.5, "sine"))
            for b in range(4):
                bt = t + b * beat
                if bt >= end:
                    break
                if drums:
                    self.add(bt, kick(vol * 2.8))
                    self.add(bt + beat / 2, noise(0.06, vol * 0.9, 0.02))
                if bells:
                    f = ch[(b + ci) % 3] * 4
                    self.add(bt, bell(f, 0.4, vol * 0.45))
                    self.add(bt + beat / 2, bell(ch[(b + 1) % 3] * 4, 0.3, vol * 0.3))
            t += bar; ci += 1

    def write(self, path):
        b = self.buf[:int(self.dur * SR)]
        # fade in/out a touch, soft limit
        b = np.tanh(b * 1.2) * 0.85
        fade = int(0.05 * SR)
        b[:fade] *= np.linspace(0, 1, fade)
        b[-fade:] *= np.linspace(1, 0, fade)
        st = np.stack([b, b], axis=1)
        data = (st * 32767).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(data.tobytes())


# ---------------------------------------------------------------- render
SCALE = 4 / 3   # render 1080x1920 layouts at 1440x2560: sharper, and YouTube serves Shorts >=1440p in its higher-quality codec


def render(draw_frame, dur, track, out, scale=None):
    """draw_frame(cr, t) for every frame (in 1080x1920 coordinates) -> H.264/AAC mp4."""
    sc = SCALE if scale is None else scale
    ow, oh = int(round(W * sc / 2) * 2), int(round(H * sc / 2) * 2)
    tmpd = tempfile.mkdtemp()
    wav = os.path.join(tmpd, "a.wav")
    track.write(wav)
    nf = int(round(dur * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
           "-s", f"{ow}x{oh}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
           "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, ow, oh)
    for f in range(nf):
        cr = cairo.Context(surf)
        cr.scale(sc, sc)
        draw_frame(cr, f / FPS)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()
