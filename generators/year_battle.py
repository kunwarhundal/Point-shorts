"""2026 vs 2027 territory battle (Physics #14). Renders the state dumped by year_battle.c.
Look: midnight rooftop — plum-black sky with twinkling stars and a skyline, sapphire 2026 tiles
vs champagne-gold 2027 tiles inside a gold frame, digital countdown clock to midnight,
tug-of-war % bar, Gillius ADF + DejaVu Sans Mono.
usage: ./yb dump 59 /tmp/yb.bin && python3 year_battle.py /tmp/yb.bin out.mp4 [still t ...]"""
import sys, math, struct
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import pointlib
pointlib.FONT = "Gillius ADF"
from pointlib import *

G, CELL, AX, AY = 22, 40, 60, 590
REC = 8 + G * G + 4 + 8 * 24 + 8 + 4
T_END, TAIL = 26.0, 1.5
DUR = T_END + TAIL
C26, C26b = "#2b3bb0", "#1c2878"
C27, C27b = "#f4c752", "#d9a632"


def load(path):
    d = open(path, "rb").read(); n = len(d) // REC
    a = np.frombuffer(d, np.uint8).reshape(n, REC)
    grids = a[:, 8:8 + G * G].reshape(n, G, G).copy()
    nb = np.frombuffer(a[:, 8 + G * G:12 + G * G].tobytes(), np.int32)
    balls = np.frombuffer(a[:, 12 + G * G:12 + G * G + 192].tobytes(), np.float64).reshape(n, 8, 3)
    flips = np.frombuffer(a[:, -12:-4].tobytes(), np.int32).reshape(n, 2)
    walls = np.frombuffer(a[:, -4:].tobytes(), np.int32)
    return grids, nb, balls, flips, walls


GR, NB, BALLS, FLIPS, WALLS = load(sys.argv[1])
NF = len(GR)
CNT27 = GR.reshape(NF, -1).sum(1).astype(int)
MARGIN = 2 * CNT27 - G * G
# last flip time per cell
FLIPT = np.full((NF, G, G), -9.0)
last = np.full((G, G), -9.0)
for i in range(NF):
    if i:
        ch = GR[i] != GR[i - 1]
        last[ch] = i / FPS
    FLIPT[i] = last
# lead changes (ignore ties)
LEADS = []   # (t, team) team that takes the lead
lead = 0
for i in range(NF):
    nl = 1 if MARGIN[i] > 0 else (-1 if MARGIN[i] < 0 else lead)
    if nl != lead and lead != 0 and i > 15:
        LEADS.append((i / FPS, nl))
    lead = nl
EVENTS = [(4.0, "+1 BALL EACH", "POWER x2: breaks 2 tiles"), (13.0, "+1 BALL EACH", "POWER x3: breaks 3 tiles")]


def fi(t):
    return int(clamp(round(t * FPS), 0, NF - 1))


def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    bg_gradient(cr, "#12061f", "#2a0f3a")
    rng = np.random.RandomState(4)
    # skyline
    x = 0
    while x < W:
        w = 50 + rng.rand() * 90; h = 120 + rng.rand() * 260
        cr.set_source_rgba(0.05, 0.02, 0.09, 1); cr.rectangle(x, 1920 - h - 260, w, h + 260); cr.fill()
        for wy in range(int(1920 - h - 240), 1900, 34):
            for wx in range(int(x + 10), int(x + w - 12), 22):
                if rng.rand() < 0.28:
                    cr.set_source_rgba(1, 0.82, 0.45, 0.35 + 0.4 * rng.rand()); cr.rectangle(wx, wy, 9, 14); cr.fill()
        x += w + 6
    return s


BG = make_bg()
STARS = np.random.RandomState(11).rand(90, 4)


def stars(cr, t):
    for sx, sy, ss, ph in STARS:
        a = 0.25 + 0.55 * (0.5 + 0.5 * math.sin(t * (1.5 + ss * 3) + ph * 6.3))
        cr.set_source_rgba(1, 0.96, 0.85, a); cr.arc(sx * W, sy * 1300, 1.2 + ss * 2.4, 0, 2 * math.pi); cr.fill()


def clock_str(t):
    rem = max(0, T_END - t)
    if rem <= 0:
        return "12:00:00"
    secs = int(math.ceil(rem))
    return f"11:59:{60 - secs:02d}"


def firework(cr, x, y, t0, t, col, n=26, r=260):
    p = (t - t0) / 1.3
    if p <= 0 or p > 1:
        return
    rr = r * ease_out(p)
    for k in range(n):
        a = k * 2 * math.pi / n
        px, py = x + rr * math.cos(a), y + rr * math.sin(a) + 60 * p * p
        cr.set_source_rgba(*hexc(col, (1 - p) ** 1.2))
        cr.arc(px, py, 9 * (1 - p) + 3, 0, 2 * math.pi); cr.fill()
        cr.set_line_width(4 * (1 - p)); cr.move_to(px, py)
        cr.line_to(x + rr * 0.8 * math.cos(a), y + rr * 0.8 * math.sin(a) + 40 * p * p); cr.stroke()


def frame(cr, t):
    cr.set_source_surface(BG, 0, 0); cr.paint()
    stars(cr, t)
    i = fi(min(t, T_END))
    g, m = GR[i], MARGIN[i]
    p27 = CNT27[i] / (G * G) * 100
    p26 = 100 - p27
    over = t >= T_END
    # fireworks behind everything at midnight
    if over:
        for k, (fx, fy, col) in enumerate([(250, 420, "#f4c752"), (780, 360, "#ff6fb5"), (520, 250, "#7fe3ff"),
                                            (150, 700, "#ffffff"), (860, 760, "#f4c752")]):
            firework(cr, fx, fy, T_END + k * 0.18, t, col)
    # ---- board
    shake = 0
    for lt, _ in LEADS:
        if 0 <= t - lt < 0.25:
            shake = 6 * (1 - (t - lt) / 0.25)
    ox = AX + shake * math.sin(t * 90); oy = AY
    cr.set_source_rgba(*hexc("#f4c752")); rrect(cr, ox - 14, oy - 14, G * CELL + 28, G * CELL + 28, 18); cr.fill()
    cr.set_source_rgba(*hexc("#12061f")); rrect(cr, ox - 6, oy - 6, G * CELL + 12, G * CELL + 12, 12); cr.fill()
    ft = FLIPT[i]
    tt = min(t, T_END)
    for y in range(G):
        for x in range(G):
            team = g[y, x]
            age = tt - ft[y, x]
            pop_ = clamp(age / 0.18) if age < 0.18 else 1.0
            sz = (CELL - 4) * (0.55 + 0.45 * ease_back(pop_))
            cx, cy = ox + x * CELL + CELL / 2, oy + y * CELL + CELL / 2
            chk = (x + y) % 2
            col = (C27 if chk else C27b) if team else (C26 if chk else C26b)
            cr.set_source_rgba(*hexc(col)); rrect(cr, cx - sz / 2, cy - sz / 2, sz, sz, 7); cr.fill()
            if age < 0.35:
                cr.set_source_rgba(1, 1, 1, 0.7 * (1 - age / 0.35)); rrect(cr, cx - sz / 2, cy - sz / 2, sz, sz, 7); cr.fill()
    # balls with trails
    for k in range(NB[i]):
        for back in range(6, 0, -1):
            j = max(0, i - back)
            if k >= NB[j]:
                continue
            bx, by, team = BALLS[j, k]
            cr.set_source_rgba(*(hexc("#ffffff", 0.12 * (7 - back) / 7) if team < 0.5 else hexc("#14143c", 0.16 * (7 - back) / 7)))
            cr.arc(ox + bx, oy + by, 19 * (1 - back / 9), 0, 2 * math.pi); cr.fill()
        bx, by, team = BALLS[i, k]
        X, Y = ox + bx, oy + by
        if team < 0.5:
            gr = cairo.RadialGradient(X - 5, Y - 5, 2, X, Y, 21)
            gr.add_color_stop_rgba(0, 1, 1, 1, 1); gr.add_color_stop_rgba(1, 0.72, 0.78, 0.9, 1)
            cr.set_source(gr); cr.arc(X, Y, 21, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(*hexc('#12061f')); cr.set_line_width(3); cr.arc(X, Y, 21, 0, 2 * math.pi); cr.stroke()
            text(cr, "26", X, Y + 1, 19, "#1c2878")
        else:
            gr = cairo.RadialGradient(X - 5, Y - 5, 2, X, Y, 21)
            gr.add_color_stop_rgba(0, 0.3, 0.3, 0.6, 1); gr.add_color_stop_rgba(1, 0.06, 0.06, 0.2, 1)
            cr.set_source(gr); cr.arc(X, Y, 21, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(3); cr.arc(X, Y, 21, 0, 2 * math.pi); cr.stroke()
            text(cr, "27", X, Y + 1, 19, "#f4c752")
    # ---- hook
    text(cr, "2026 vs 2027", CX, 175, 92, "#ffffff", outline=8, outline_color="#12061f")
    text(cr, "Who owns the board at MIDNIGHT?", CX, 262, 52, "#f4c752", outline=6, outline_color="#12061f", maxw=860)
    # ---- clock
    rem = T_END - t
    cs = clock_str(t)
    urgent = 0 < rem <= 10
    pulse = 1 + (0.08 * max(0, 1 - (math.ceil(rem) - rem) / 0.25) if urgent else 0)
    rrect(cr, CX - 230, 318, 460, 110, 22); cr.set_source_rgba(0, 0, 0, 0.55); cr.fill()
    pointlib.FONT = "DejaVu Sans Mono"
    text(cr, cs, CX, 373, 84 * pulse, "#ff4d6d" if urgent else ("#f4c752" if over else "#7fe3ff"))
    pointlib.FONT = "Gillius ADF"
    # ---- tug bar
    by0 = 462
    split = 60 + 880 * p26 / 100
    cr.set_source_rgba(*hexc(C26)); rrect(cr, 60, by0, 880, 70, 35); cr.fill()
    cr.save(); rrect(cr, 60, by0, 880, 70, 35); cr.clip()
    cr.set_source_rgba(*hexc(C27)); cr.rectangle(split, by0, 940 - split, 70); cr.fill(); cr.restore()
    cr.set_source_rgba(1, 1, 1, 1); cr.rectangle(split - 3, by0 - 8, 6, 86); cr.fill()
    text(cr, f"2026  {p26:.1f}%", 90, by0 + 36, 40, "#ffffff", align="left")
    text(cr, f"{p27:.1f}%  2027", 910, by0 + 36, 40, "#1c1030", align="right")
    # ---- behind tag / lead banners / events (over the board, upper area)
    if not over:
        if m <= -10:
            a = 0.75 + 0.25 * math.sin(t * 10)
            rrect(cr, 560, 543, 380, 44, 22); cr.set_source_rgba(*hexc("#e11d48", a)); cr.fill()
            text(cr, f"2027 BEHIND by {-m}", 750, 565, 32, "#ffffff")
        elif m >= 10:
            rrect(cr, 60, 543, 380, 44, 22); cr.set_source_rgba(*hexc("#e11d48", 0.75 + 0.25 * math.sin(t * 10))); cr.fill()
            text(cr, f"2026 BEHIND by {m}", 250, 565, 32, "#ffffff")
    banner = None
    for et, a, b in EVENTS:
        if 0 <= t - et < 1.6:
            banner = (t - et, a, b, "#7fe3ff")
    for lt, team in LEADS:
        if 0 <= t - lt < 1.1 and lt < T_END - 0.5 and (banner is None or t - lt < banner[0]):
            banner = (t - lt, "2027 TAKES THE LEAD!" if team > 0 else "2026 TAKES IT BACK!", None,
                      "#f4c752" if team > 0 else "#9fb0ff")
    if 15.6 <= t < 17.0 and banner is None:
        banner = (t - 15.6, "10 SECONDS LEFT", None, "#ff4d6d")
    if banner and not over:
        bt, a, b, col = banner
        sc = ease_back(clamp(bt / 0.25))
        al = clamp((1.6 - bt) / 0.3) if b else clamp((1.1 - bt) / 0.25)
        cr.save(); cr.translate(CX, 980); cr.scale(sc, sc)
        rrect(cr, -420, -70, 840, 140 if b else 110, 28); cr.set_source_rgba(0.07, 0.02, 0.12, 0.82 * al); cr.fill()
        text(cr, a, 0, -18 if b else -15, 64, col, alpha=al, maxw=800)
        if b:
            text(cr, b, 0, 40, 36, "#ffffff", alpha=al, maxw=800)
        cr.restore()
    if over:
        et = t - T_END
        sc = ease_back(clamp(et / 0.3))
        win27 = MARGIN[-1] > 0
        cr.save(); cr.translate(CX, 990); cr.scale(sc, sc)
        rrect(cr, -430, -130, 860, 300, 34); cr.set_source_rgba(0.07, 0.02, 0.12, 0.88); cr.fill()
        text(cr, "MIDNIGHT!", 0, -55, 72, "#ffffff")
        text(cr, ("2027 WINS by %d tiles" if win27 else "2026 WINS by %d tiles") % abs(MARGIN[-1]), 0, 35, 58,
             "#f4c752" if win27 else "#9fb0ff", maxw=820)
        text(cr, "Did you call it?", 0, 115, 46, "#ffffff", alpha=clamp(et / 0.4))
        cr.restore()


def build_audio():
    tr = Track(DUR)
    bpm = 120; beat = 60 / bpm
    roots = [110.0, 87.31, 130.81, 98.0]   # A minor-ish: Am F C G
    tb = 0.0; k = 0
    while tb < T_END:
        bar = int(tb / (beat * 4))
        r = roots[bar % 4]
        stage = 0 if tb < 4 else (1 if tb < 13 else 2)
        tr.add(tb, tone(r, beat * 0.9, 0.16, 0.005, 0.25, "tri"))           # pulse bass
        tr.add(tb, kick(0.22 + 0.06 * stage))
        if stage >= 1:
            tr.add(tb + beat / 2, noise(0.05, 0.07, 0.02))                 # hats
            tr.add(tb + beat / 2, tone(r * 2, beat * 0.4, 0.06, 0.005, 0.1, "square"))
        if stage == 2:
            tr.add(tb + beat / 4, noise(0.03, 0.05, 0.01)); tr.add(tb + 3 * beat / 4, noise(0.03, 0.05, 0.01))
            if k % 2 == 1:
                tr.add(tb, noise(0.15, 0.12, 0.06, hp=False))              # snare-ish
        if k % 4 == 0:
            for f in (r * 2, r * 2 * 1.189, r * 3):
                tr.add(tb, tone(f, beat * 4, 0.035, 0.2, beat * 3, "tri"))  # pad
        tb += beat; k += 1
    # riser into midnight
    n = int(4.0 * SR); x = np.arange(n) / SR
    f = 200 + 1400 * (x / 4.0) ** 2
    rise = np.sin(2 * np.pi * np.cumsum(f) / SR) * (x / 4.0) ** 2 * 0.08
    rise += np.random.RandomState(3).randn(n) * (x / 4.0) ** 3 * 0.05
    tr.add(T_END - 4.0, rise)
    # tile flips: one pluck per team per frame
    p26 = [220.0, 261.63, 293.66, 329.63, 392.0]
    p27 = [880.0, 1046.5, 1174.7, 1318.5, 1568.0]
    c = [0, 0]
    for i in range(NF):
        t = i / FPS
        if FLIPS[i, 0] > 0:
            tr.add(t, tone(p26[c[0] % 5], 0.16, 0.10, 0.002, 0.07, "sine")); c[0] += 1
        if FLIPS[i, 1] > 0:
            tr.add(t + 0.008, bell(p27[c[1] % 5], 0.25, 0.06)); c[1] += 1
        if WALLS[i] > 0 and i % 2 == 0:
            tr.add(t, tick(0.05))
    # clock seconds
    for s in range(1, int(T_END) + 1):
        ts = T_END - s
        if ts <= 0.05:
            continue
        if s <= 10:
            tr.add(ts, tone(1760, 0.09, 0.14, 0.002, 0.05, "square"))
        else:
            tr.add(ts, tick(0.08))
    for et, *_ in EVENTS:
        tr.add(et, whoosh(0.5, 0.3)); tr.add(et + 0.05, chime_up(0.22)); tr.add(et, kick(0.4))
    for lt, team in LEADS:
        if lt < T_END - 0.5:
            tr.add(lt, whoosh(0.3, 0.22)); tr.add(lt, bell(1318.5 if team > 0 else 659.25, 0.5, 0.15))
    # midnight payoff: boom + crackle + chord
    tr.add(T_END, kick(0.9)); tr.add(T_END, noise(0.6, 0.3, 0.25, hp=False))
    for f in (523.25, 659.25, 783.99, 1046.5):
        tr.add(T_END + 0.02, bell(f, 1.4, 0.13))
    rng = np.random.RandomState(8)
    for k in range(40):
        tr.add(T_END + 0.15 + rng.rand() * 1.3, noise(0.02, 0.12 * rng.rand(), 0.008))
    return tr


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "still":
        for ts in sys.argv[4:]:
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sf); frame(c, float(ts))
            sf.write_to_png(f"/tmp/yb_still_{ts}.png")
    else:
        render(frame, DUR, build_audio(), sys.argv[2])
