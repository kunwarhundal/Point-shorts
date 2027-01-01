"""Poińt Physics #16: every bounce, the ball's path turns to glass (lead line). Each line cuts the rose
window; pockets the ball leaves behind seal and light up in stained-glass colours. Three windows, the
viewer guesses how many bounces until the ball is TRAPPED.
Look: dark cathedral stone wall, carved stone rose-window ring with trefoil studs, lead came lines,
jewel glass with streaky texture, glowing white-gold ball with a light-beam trail. Crimson Text +
Archivo Black.
usage: python3 glass_path.py <simdir1> <simdir2> <simdir3> out.mp4
       python3 glass_path.py <simdir1> <simdir2> <simdir3> stills prefix t1,t2,...
sims:  glass_path <seed> 430 12 90 0 <dir>   seeds 4, 3, 13 (video starts at sim 1.15, 1.3, 1.1 s)
"""
import sys, math
import numpy as np
import cairocffi as cairo
from scipy import ndimage
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, text, rrect, clamp, ease_out, ease_back

SERIF, NUM = "Crimson Text", "Archivo Black"
CX, CY, RR, G, GO = 500.0, 900.0, 430.0, 880, 440.0
BR = 12.0

PALS = [
    ["#d7263d", "#f49d37", "#ffd166", "#ef476f", "#ff7b2e", "#b5179e", "#e85d04"],
    ["#1e6bd6", "#12a05c", "#1fb5ad", "#6c3fc9", "#4cc9f0", "#2a9d8f", "#3a0ca3"],
    ["#d7263d", "#ffd166", "#12a05c", "#1e6bd6", "#b5179e", "#f49d37", "#1fb5ad", "#6c3fc9", "#ef476f", "#4cc9f0"],
]


class Round:
    def __init__(self, d, idx, s0):
        self.idx = idx
        self.xy = np.fromfile(d + "/frames.bin", dtype=np.float32).reshape(-1, 2)
        self.pieces = [tuple(map(float, l.split()[:6])) + (int(l.split()[6]),) for l in open(d + "/pieces.txt")]
        self.bounces = [(float(l.split()[0]), float(l.split()[1]), float(l.split()[2]), int(l.split()[3]))
                        for l in open(d + "/bounces.txt")]
        acts = [l.split() for l in open(d + "/acts.txt")]
        self.act_t = np.array([float(a[1]) for a in acts])
        self.act_frac = np.array([float(a[2]) for a in acts])
        self.tend = float(self.act_t[-1])
        self.s0 = s0
        self.nb = len(self.bounces)
        seal = np.fromfile(d + "/seal.bin", dtype=np.int16).reshape(G, G)
        # seal time per cell
        st = np.full((G, G), np.inf, np.float32)
        m = seal >= 0
        st[m] = self.act_t[seal[m]]
        final = seal == -1                       # the ball's last pocket: turns gold at the trap
        st[final] = self.tend
        self.st = st
        # colours per pocket (connected components of each activation's sealed cells)
        pal = [np.array(hexc(c)[:3]) for c in PALS[idx]]
        col = np.zeros((G, G, 3), np.float32)
        rng = np.random.RandomState(11 + idx)
        for k in range(len(self.act_t)):
            mk = seal == k
            if not mk.any():
                continue
            lab, n = ndimage.label(mk)
            for j in range(1, n + 1):
                c = pal[rng.randint(len(pal))] * (0.85 + 0.3 * rng.rand())
                col[lab == j] = np.clip(c, 0, 1)
        col[final] = np.array(hexc("#fff1a8")[:3])
        # streaky glass texture + light from the top left
        nz = ndimage.gaussian_filter(rng.randn(G // 8, G // 8), 1.2)
        nz = np.kron(nz, np.ones((8, 8)))[:G, :G]
        nz = ndimage.gaussian_filter(nz, 3)
        nz = nz / (np.abs(nz).max() + 1e-6)
        yy, xx = np.mgrid[0:G, 0:G]
        streak = 0.5 + 0.5 * np.sin((xx * 0.7 + yy * 1.2) / 9.0 + nz * 3)
        light = 1.05 - 0.35 * ((xx + yy) / (2 * G))
        shade = (0.78 + 0.16 * nz + 0.10 * streak) * light
        self.col = np.clip(col * shade[..., None], 0, 1)
        self.open_mask = (seal != -2)

    def state(self, ts):
        f = clamp(ts * FPS, 0, len(self.xy) - 1.001)
        i = int(f); u = f - i
        return self.xy[i] * (1 - u) + self.xy[min(i + 1, len(self.xy) - 1)] * u

    def nbounce(self, ts):
        return sum(1 for b in self.bounces if b[0] <= ts)

    def frac(self, ts):
        k = np.searchsorted(self.act_t, ts, side="right")
        return 1.0 if k == 0 else float(self.act_frac[k - 1])


D = sys.argv[1:4]
R = [Round(D[0], 0, 1.15), Round(D[1], 1, 1.3), Round(D[2], 2, 1.1)]
HOLD = [0.95, 0.95, 0.0]
TRANS = 0.4
END = 1.7
# video timeline
starts = []
t = 0.0
for i, r in enumerate(R):
    starts.append(t)
    t += (r.tend - r.s0) + HOLD[i] + (TRANS if i < 2 else 0)
DUR = t + END
T_TRAP = [starts[i] + R[i].tend - R[i].s0 for i in range(3)]
CAM = None


def _cam_table():
    nf = int(DUR * FPS) + 2
    tab = []
    z, fx, fy = 1.0, CX, CY
    cur = -1
    for f in range(nf):
        t = f / FPS
        i, ts, ta = where(t)
        if i != cur:
            z, fx, fy = 1.0, CX, CY; cur = i
        r = R[i]
        bx, by = r.state(ts)
        if ta < 0:
            fr = max(r.frac(ts), 1e-4)
            zt = clamp(math.sqrt(0.05 / fr), 1.0, 3.2)
        else:
            zt = 3.2 if ta < 0.35 else 1.0
        k = 0.12 if zt >= z else 0.10
        z += (zt - z) * k
        fx += (bx - fx) * 0.2; fy += (by - fy) * 0.2
        # keep the view inside the window
        lim = RR - RR / z
        dx, dy = fx - CX, fy - CY; d = math.hypot(dx, dy)
        vx, vy = (CX + dx / d * lim, CY + dy / d * lim) if d > lim and d > 0 else (fx, fy)
        tab.append((z, vx, vy))
    return tab


def where(t):
    """-> round index, sim time, seconds since that round's trap (or -1)"""
    for i in range(2, -1, -1):
        if t >= starts[i]:
            r = R[i]
            ts = r.s0 + (t - starts[i])
            return i, min(ts, r.tend), (t - T_TRAP[i]) if ts >= r.tend else -1.0
    return 0, R[0].s0, -1.0


# ------------------------------------------------------------------ static art
def make_wall():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#1b1d2a")[:3]); g.add_color_stop_rgb(1, *hexc("#0d0e16")[:3])
    cr.set_source(g); cr.paint()
    rng = np.random.RandomState(5)
    bh = 92
    for row in range(H // bh + 1):
        off = (row % 2) * 80
        x = -off
        while x < W:
            bw = 150 + rng.randint(40)
            v = 0.10 + 0.05 * rng.rand()
            cr.set_source_rgb(v * 0.95, v * 0.97, v * 1.15)
            rrect(cr, x + 4, row * bh + 4, bw - 8, bh - 8, 6); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.035)
            cr.rectangle(x + 8, row * bh + 6, bw - 16, 4); cr.fill()
            x += bw
    # candle-warm glow behind the window
    g = cairo.RadialGradient(CX, CY, 200, CX, CY, 760)
    g.add_color_stop_rgba(0, 1, 0.75, 0.4, 0.22); g.add_color_stop_rgba(1, 1, 0.6, 0.3, 0)
    cr.set_source(g); cr.paint()
    # carved stone ring
    for rad, lw, c in ((RR + 44, 30, "#5d5a66"), (RR + 22, 20, "#8a8694"), (RR + 8, 10, "#3a3844")):
        cr.set_source_rgba(*hexc(c)); cr.set_line_width(lw)
        cr.arc(CX, CY, rad, 0, 2 * math.pi); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.18); cr.set_line_width(3)
    cr.arc(CX, CY, RR + 58, math.pi * 1.0, math.pi * 1.75); cr.stroke()
    # trefoil studs
    for i in range(16):
        a = i * math.pi / 8
        x, y = CX + (RR + 44) * math.cos(a), CY + (RR + 44) * math.sin(a)
        for j in range(3):
            b = a + j * 2 * math.pi / 3
            cr.set_source_rgba(*hexc("#a9a4b3"))
            cr.arc(x + 6 * math.cos(b), y + 6 * math.sin(b), 6.5, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc("#4a4755")); cr.arc(x, y, 3, 0, 2 * math.pi); cr.fill()
    return s


WALL = make_wall()


def open_glass():
    """the ball's still-open pocket: deep night glass"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(2 * RR), int(2 * RR))
    cr = cairo.Context(s)
    g = cairo.RadialGradient(RR * 0.7, RR * 0.6, 40, RR, RR, RR * 1.1)
    g.add_color_stop_rgb(0, *hexc("#24305e")[:3]); g.add_color_stop_rgb(1, *hexc("#0b1030")[:3])
    cr.set_source(g); cr.paint()
    rng = np.random.RandomState(3)
    for i in range(60):
        cr.set_source_rgba(1, 1, 1, 0.05 + 0.1 * rng.rand())
        cr.arc(rng.rand() * 2 * RR, rng.rand() * 2 * RR, 1 + 1.5 * rng.rand(), 0, 2 * math.pi); cr.fill()
    return s


OPEN = open_glass()
_buf = np.zeros((G, G, 4), np.uint8)


def glass_surface(r, ts, trap_age):
    vis = (r.st <= ts)
    age = np.where(vis, ts - r.st, 9.0)
    flash = np.clip(1 - age / 0.35, 0, 1)
    c = r.col * vis[..., None]
    c = c + (1 - c) * (flash[..., None] * 0.75)
    if trap_age >= 0:   # sunlight sweep after the trap
        glow = clamp(trap_age / 0.6) * 0.18
        c = c + (1 - c) * glow * vis[..., None]
    a = vis.astype(np.float32)
    _buf[..., 0] = (c[..., 2] * 255).astype(np.uint8)
    _buf[..., 1] = (c[..., 1] * 255).astype(np.uint8)
    _buf[..., 2] = (c[..., 0] * 255).astype(np.uint8)
    _buf[..., 3] = (a * 255).astype(np.uint8)
    return cairo.ImageSurface.create_for_data(bytearray(_buf.tobytes()), cairo.FORMAT_ARGB32, G, G, G * 4)


def lead(cr, x1, y1, x2, y2, fresh):
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(*hexc("#15141a")); cr.set_line_width(6.5)
    cr.move_to(x1, y1); cr.line_to(x2, y2); cr.stroke()
    cr.set_source_rgba(*hexc("#8d8a99", 0.9)); cr.set_line_width(1.6)
    cr.move_to(x1 - 1, y1 - 1); cr.line_to(x2 - 1, y2 - 1); cr.stroke()
    if fresh > 0:
        cr.set_source_rgba(1, 0.95, 0.75, fresh); cr.set_line_width(10 * fresh + 3)
        cr.move_to(x1, y1); cr.line_to(x2, y2); cr.stroke()


def beam(cr, x1, y1, x2, y2):
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, a in ((16, 0.10), (8, 0.25), (3, 0.9)):
        cr.set_source_rgba(1, 0.93, 0.7, a); cr.set_line_width(lw)
        cr.move_to(x1, y1); cr.line_to(x2, y2); cr.stroke()


def ball(cr, x, y, pulse=0.0):
    g = cairo.RadialGradient(x, y, 2, x, y, BR * 4.2)
    g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.65 + 0.3 * pulse); g.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
    cr.set_source(g); cr.arc(x, y, BR * 4.2, 0, 2 * math.pi); cr.fill()
    g = cairo.RadialGradient(x - 4, y - 4, 1, x, y, BR)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.6, 1, 0.93, 0.6); g.add_color_stop_rgb(1, 0.95, 0.7, 0.25)
    cr.set_source(g); cr.arc(x, y, BR, 0, 2 * math.pi); cr.fill()


def pill(cr, x, y, w, h, fill, label, size, col="#ffffff", font=SERIF, alpha=1.0):
    cr.set_source_rgba(*hexc(fill, alpha)); rrect(cr, x - w / 2, y - h / 2, w, h, h / 2); cr.fill()
    pl.FONT = font
    text(cr, label, x, y, size, col, alpha=alpha)


def draw_window(cr, i, ts, trap_age, alpha=1.0, cam=(1.0, CX, CY)):
    r = R[i]
    z, fx, fy = cam
    cr.save()
    cr.push_group()
    cr.arc(CX, CY, RR, 0, 2 * math.pi); cr.clip()
    cr.set_source_surface(OPEN, CX - RR, CY - RR); cr.paint()
    cr.translate(CX, CY); cr.scale(z, z); cr.translate(-fx, -fy)
    surf = glass_surface(r, ts, trap_age)
    cr.set_source_surface(surf, CX - GO, CY - GO); cr.paint()
    # lead lines
    for (x1, y1, x2, y2, tm, ta, kind) in r.pieces:
        if 0 <= ta <= ts:
            lead(cr, x1, y1, x2, y2, clamp(1 - (ts - ta) / 0.25))
    # current beam: from the last vertex to the ball + pieces not solid yet
    bx, by = r.state(ts)
    lastv = None
    for (x1, y1, x2, y2, tm, ta, kind) in r.pieces:
        if tm <= ts and (ta < 0 or ta > ts):
            beam(cr, x1, y1, x2, y2)
        if kind == 0 and tm <= ts:
            lastv = (x2, y2)
    if lastv is None:
        lastv = (r.pieces[0][0], r.pieces[0][1])
    if trap_age < 0:
        beam(cr, lastv[0], lastv[1], bx, by)
    # sunlight rays after the trap
    if trap_age >= 0:
        a = clamp(trap_age / 0.5) * 0.35
        g = cairo.LinearGradient(CX - RR, CY - RR, CX + RR, CY + RR)
        g.add_color_stop_rgba(0, 1, 0.97, 0.85, a); g.add_color_stop_rgba(0.5, 1, 0.97, 0.85, 0)
        g.add_color_stop_rgba(1, 1, 0.97, 0.85, a * 0.4)
        cr.set_source(g); cr.paint()
    # ball (slight jitter when trapped)
    if trap_age >= 0:
        j = 1.5 * math.sin(trap_age * 70)
        bx += j; by += 1.2 * math.cos(trap_age * 53)
    recent = [b for b in r.bounces if 0 <= ts - b[0] < 0.12]
    ball(cr, bx, by, 1.0 if recent else 0.0)
    cr.pop_group_to_source(); cr.paint_with_alpha(alpha)
    cr.restore()
    if z > 1.15:
        pill(cr, 830, 500, 130, 44, "#2b2838", f"ZOOM {z:.1f}x", 26, "#e9e4f5", alpha=clamp((z - 1.15) * 3))


def space_ring(cr, frac, t):
    """gauge on the stone ring: space left for the ball"""
    f = clamp(frac)
    danger = f < 0.12
    c = "#ff3b3b" if danger else ("#ffd166" if f < 0.4 else "#5fe07a")
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(0, 0, 0, 0.45); cr.set_line_width(12)
    cr.arc(CX, CY, RR + 72, 0, 2 * math.pi); cr.stroke()
    if f > 0.002:
        cr.set_source_rgba(*hexc(c)); cr.set_line_width(8 + (3 * math.sin(t * 18) if danger else 0))
        cr.arc(CX, CY, RR + 72, -math.pi / 2, -math.pi / 2 + 2 * math.pi * max(0.004, f)); cr.stroke()


def frame(cr, t):
    global CAM
    if CAM is None:
        CAM = _cam_table()
    cam = CAM[min(len(CAM) - 1, int(round(t * FPS)))]
    cr.set_source_surface(WALL, 0, 0); cr.paint()
    i, ts, trap_age = where(t)
    r = R[i]
    # transition between windows: old window flashes white and the new one fades in
    if i > 0 and t - starts[i] < TRANS:
        u = (t - starts[i]) / TRANS
        draw_window(cr, i, R[i].s0, -1, alpha=ease_out(u))
    else:
        tr_out = 0
        if i < 2:
            out0 = T_TRAP[i] + HOLD[i]
            if t > out0:
                tr_out = clamp((t - out0) / TRANS)
        draw_window(cr, i, ts, trap_age, alpha=1 - tr_out, cam=cam)
        if tr_out > 0:
            cr.set_source_rgba(1, 1, 1, 0.5 * math.sin(math.pi * tr_out))
            cr.arc(CX, CY, RR, 0, 2 * math.pi); cr.fill()
    frac = r.frac(ts) if trap_age < 0 else 0.0
    space_ring(cr, frac, t)

    # ---------------- HUD top
    pl.FONT = SERIF
    text(cr, "EVERY BOUNCE, ITS PATH TURNS TO GLASS", CX, 170, 40, "#ffd166", outline=6, outline_color="#0d0e16", maxw=860)
    if i == 2 and t - starts[2] < 2.2 and t >= starts[2]:
        a = clamp((t - starts[2]) / 0.2)
        pl.FONT = NUM
        text(cr, "LAST WINDOW: LOCK IN", CX, 250, 60, "#ffffff", outline=8, outline_color="#0d0e16", alpha=a, maxw=860)
        text(cr, "YOUR GUESS NOW", CX, 322, 60, "#ff6b8b", outline=8, outline_color="#0d0e16", alpha=a, maxw=860)
    else:
        pl.FONT = NUM
        text(cr, "HOW MANY BOUNCES", CX, 250, 66, "#ffffff", outline=8, outline_color="#0d0e16", maxw=860)
        text(cr, "UNTIL IT'S TRAPPED?", CX, 326, 66, "#ffffff", outline=8, outline_color="#0d0e16", maxw=860)
    # window pill
    pill(cr, CX, 400, 250, 46, "#2b2838", f"WINDOW {i + 1} OF 3", 30, "#e9e4f5")

    # ---------------- HUD bottom: counter + past results
    nb = r.nbounce(ts)
    since = [ts - b[0] for b in r.bounces if b[0] <= ts]
    kick = ease_out(clamp(1 - min(since) / 0.15)) if since else 0
    pl.FONT = NUM
    trapped = trap_age >= 0
    col = "#ffd166" if trapped else "#ffffff"
    text(cr, str(nb), CX, 1420, 118 * (1 + 0.12 * kick), col, outline=10, outline_color="#0d0e16")
    pl.FONT = SERIF
    text(cr, "BOUNCES", CX, 1495, 38, "#cfc8e0", outline=5, outline_color="#0d0e16")
    # past windows (left) and danger / trapped tag (right of the counter, inside the safe area)
    for j in range(3):
        x = 150 + j * 0
        y = 1380 + j * 56
        if j < i or (j == i and trapped):
            lab = f"W{j + 1}: {R[j].nb}"
            c = "#ffd166" if j == i else "#8f89a3"
        elif j == 2:
            lab = "W3: ?"; c = "#ff6b8b"
        else:
            continue
        pl.FONT = NUM
        text(cr, lab, 80, y, 38, c, align="left", outline=5, outline_color="#0d0e16")
    if not trapped and frac < 0.12 and frac > 0:
        a = 0.6 + 0.4 * math.sin(t * 16)
        pl.FONT = NUM
        text(cr, "ALMOST", 830, 1400, 40, "#ff3b3b", outline=6, outline_color="#0d0e16", alpha=a)
        text(cr, "TRAPPED", 830, 1448, 40, "#ff3b3b", outline=6, outline_color="#0d0e16", alpha=a)
    elif not trapped:
        pl.FONT = SERIF
        text(cr, f"{int(round(frac * 100))}% SPACE", 830, 1420, 38, "#9fe0b0" if frac >= 0.4 else "#ffd166",
             outline=5, outline_color="#0d0e16")
    if trapped:
        s = ease_back(clamp(trap_age / 0.3))
        cr.save(); cr.translate(CX, CY - 150); cr.rotate(-0.08); cr.scale(max(0.01, s), max(0.01, s))
        pl.FONT = NUM
        text(cr, "TRAPPED!", 0, 0, 112, "#ffffff", outline=14, outline_color="#b3122e")
        cr.restore()
    # end line
    if t > DUR - END + 0.1:
        a = clamp((t - (DUR - END + 0.1)) / 0.25)
        cr.set_source_rgba(0.05, 0.05, 0.09, 0.55 * a)
        rrect(cr, 90, CY + 140, 820, 170, 30); cr.fill()
        pl.FONT = NUM
        text(cr, f"{R[2].nb} BOUNCES!", CX, CY + 195, 76, "#ffd166", alpha=a)
        pl.FONT = SERIF
        text(cr, "How close was your guess?", CX, CY + 265, 48, "#ffffff", alpha=a)


# ------------------------------------------------------------------ audio
PENTA = [0, 2, 4, 7, 9]


def note(n):
    o, k = divmod(n, 5)
    return 392.0 * 2 ** (o + PENTA[k] / 12)


def tink(f, vol):
    n = int(0.9 * SR); t = np.arange(n) / SR
    w = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)
         + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12))
    return w * np.minimum(1, t / 0.001) * np.exp(-t * 4.5) * vol


def shimmer(vol, seed):
    rng = np.random.RandomState(seed)
    out = np.zeros(int(0.7 * SR))
    for j in range(4):
        s = tink(1800 + 1800 * rng.rand(), vol * 0.35)
        o = int(j * 0.035 * SR); out[o:] += s[:len(out) - o]
    out[:int(0.2 * SR)] += pl.noise(0.2, vol * 0.25, 0.05)
    return out


def organ(f, dur, vol):
    n = int(dur * SR); t = np.arange(n) / SR
    w = sum(a * np.sin(2 * np.pi * f * m * t) for m, a in ((1, 1), (2, 0.5), (3, 0.25), (4, 0.18), (6, 0.08)))
    env = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.3).clip(0)
    return w * env * vol


def riser(dur, vol):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 300 * 2 ** (t / dur * 2)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + np.random.RandomState(2).randn(n) * 0.25) * (t / dur) ** 2 * vol


def audio():
    tr = pl.Track(DUR)
    # cathedral pad, Am - F - C - G, with a soft pulse
    chords = [[220, 261.63, 329.63], [174.61, 220, 261.63], [196 * 2 / 1.5 * 0.75 * 2, 329.63, 392], [196, 246.94, 293.66]]
    chords[2] = [261.63, 329.63, 392.0]
    bar = 2.4
    tt, ci = 0.0, 0
    while tt < DUR:
        ch = chords[ci % 4]
        for f in ch:
            tr.add(tt, organ(f / 2, bar + 0.2, 0.028))
        tr.add(tt, organ(ch[0] / 4, bar + 0.2, 0.035))
        for b in range(4):
            tr.add(tt + b * bar / 4, pl.kick(0.10))
            tr.add(tt + b * bar / 4 + bar / 8, pl.noise(0.05, 0.03, 0.02))
        tt += bar; ci += 1
    for i, r in enumerate(R):
        def vt(ts):
            return starts[i] + ts - r.s0
        last = -1
        for n, b in enumerate(r.bounces):
            if b[0] < r.s0:
                continue
            tv = vt(b[0])
            if tv - last < 0.03:
                continue
            last = tv
            tr.add(tv, tink(note(min(14, 3 + n * 14 // max(1, r.nb))), 0.16))
            tr.add(tv, pl.noise(0.03, 0.05, 0.008))
        prev = 1.0
        lastsh = -1
        for k, (ta, fr) in enumerate(zip(r.act_t, r.act_frac)):
            if ta < r.s0:
                prev = fr; continue
            cut = prev - fr; prev = fr
            tv = vt(ta)
            if cut > 0.004 and tv - lastsh > 0.06:
                tr.add(tv, shimmer(0.10 + 0.35 * math.sqrt(cut), k + 7 * i)); lastsh = tv
        # trap: boom + chord
        tv = T_TRAP[i]
        tr.add(tv, pl.kick(0.55))
        for j, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
            tr.add(tv + j * 0.05, pl.bell(f, 1.4, 0.13 if i < 2 else 0.18))
        tr.add(tv - 0.35, pl.whoosh(0.4, 0.12))
        if i == 2:
            tr.add(tv - 2.4, riser(2.4, 0.08))
            tr.add(tv + 0.1, pl.chime_up(0.18))
    return tr


if __name__ == "__main__":
    print(f"DUR {DUR:.2f}  starts {[round(s, 2) for s in starts]}  traps {[round(x, 2) for x in T_TRAP]}  counts {[r.nb for r in R]}")
    if sys.argv[4] == "stills":
        for tt in sys.argv[6].split(","):
            tt = float(tt) if tt not in ("mid", "end") else (DUR / 2 if tt == "mid" else DUR - 0.05)
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            cr = cairo.Context(s); frame(cr, tt)
            cr.set_source_rgba(1, 0, 1, 0.12); cr.rectangle(0, 1536, W, H - 1536); cr.fill()
            cr.rectangle(950, 0, W - 950, 1536); cr.fill()
            s.write_to_png(f"{sys.argv[5]}_{tt:.1f}.png")
    else:
        pl.render(frame, DUR, audio(), sys.argv[4])
