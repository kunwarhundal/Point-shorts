"""'Theater going insane' (rising CapCut trend) reimagined as an original animation: a packed
cinema watches Pip the penguin try to ski-jump onto a tiny ice floe. Attempt 1 falls short
(groan), attempt 2 overshoots (laugh), attempt 3 sticks the landing -> the theater erupts.
Look: dark cinema, red velvet curtains + gold trim, glowing screen, back-of-head crowd,
Gillius ADF condensed marquee type. usage: python3 theater_penguin.py out.mp4 [still t ...]"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import pointlib
pointlib.FONT = "Gillius ADF No2 Cond"
from pointlib import *

DUR = 29.0
SX, SY, SW, SH = 90, 400, 820, 520          # screen rect
A = [  # attempt: start, flight start, flight time, target x (screen-local), result
    dict(t0=2.2, T=1.0, tx=470, ty=440, res="short"),
    dict(t0=8.2, T=1.1, tx=760, ty=300, res="long"),
    dict(t0=14.2, T=2.7, tx=640, ty=392, res="stick", spins=3),
]
SLIDE = 1.3
L = (300.0, 300.0)                            # ramp lip (screen-local)
G = 900.0
LAND3 = A[2]["t0"] + SLIDE + A[2]["T"]        # ~18.2 s
CHEER = LAND3 + 0.55                          # wobble... then it sticks

def ramp_pt(u):   # u 0..1 along the ramp
    x = 30 + 270 * u
    y = 60 + 250 * (1 - (1 - u) ** 1.6) - 25 * max(0, u - 0.85) / 0.15 * 1.0
    return x, y

def pip_state(t):
    """returns (x, y, rot, mode) in screen-local coords for the current attempt, or None"""
    for i, a in enumerate(A):
        nxt = A[i + 1]["t0"] if i + 1 < len(A) else DUR
        if a["t0"] <= t < nxt:
            lt = t - a["t0"]
            if lt < SLIDE:
                u = (lt / SLIDE) ** 1.8
                x, y = ramp_pt(u)
                return x, y - 30, 0.55 * (1 - u) + 0.2, "slide", i, lt
            ft = lt - SLIDE
            T = a["T"]; g = G if a["res"] != "stick" else G * (1.0 / 2.7) ** 2 * 1.0 * 2.7 ** 2 / 2.7 ** 2
            g = G if a["res"] != "stick" else 260.0
            vx = (a["tx"] - L[0]) / T
            vy = (L[1] - a["ty"] + 0.5 * g * T * T) / T
            if ft < T:
                x = L[0] + vx * ft; y = L[1] - 30 - vy * ft + 0.5 * g * ft * ft
                rot = -0.3 + 0.7 * ft / T
                if a["res"] == "stick":
                    rot = 2 * math.pi * a["spins"] * P_ease(ft / T)
                return x, y, rot, "fly", i, lt
            at = ft - T
            if a["res"] == "short":
                return a["tx"], a["ty"] + 20 + min(60, at * 200), 0, "splash", i, at
            if a["res"] == "long":
                return a["tx"], a["ty"] - 30, 1.4, "bonk", i, at
            return a["tx"], a["ty"] - 30, 0.12 * math.sin(at * 14) * math.exp(-at * 3), "stick", i, at
    return None

def P_ease(u):
    u = clamp(u); return u * u * (3 - 2 * u)

# ---------------------------------------------------------------- excitement (crowd) curve
def excite(t):
    e = 0.15
    for a in A[:2]:
        f0 = a["t0"] + SLIDE
        if f0 <= t < f0 + a["T"]: e = 0.35 + 0.4 * (t - f0) / a["T"]
    s3 = A[2]["t0"] + SLIDE
    if s3 <= t < LAND3: e = 0.5
    if t >= CHEER: e = 1.4 * math.exp(-max(0, t - CHEER - 4) * 0.4) + 0.4
    return e

def groan(t):
    for a, d in ((A[0], 0), (A[1], 0)):
        tl = a["t0"] + SLIDE + a["T"]
        if tl <= t < tl + 1.6: return 1 - (t - tl) / 1.6
    return 0

rng = np.random.RandomState(12)
HAIR = ["#2b1d14", "#111111", "#c9a227", "#8a3b12", "#9ca3af", "#5b3a29", "#e5d3b3"]
SHIRT = ["#1e3a8a", "#7f1d1d", "#065f46", "#4c1d95", "#9a3412", "#334155", "#be185d"]
CROWD = []
for row, (y, sc, n) in enumerate(((1200, 0.62, 9), (1330, 0.82, 7), (1480, 1.05, 6))):
    for k in range(n):
        x = 60 + k * (880 / (n - 1)) + (rng.rand() - 0.5) * 30 + (30 if row == 1 else 0)
        CROWD.append(dict(x=x, y=y, s=sc, ph=rng.rand() * 6.3, hair=HAIR[rng.randint(len(HAIR))],
                          shirt=SHIRT[rng.randint(len(SHIRT))], hat=rng.randint(6), row=row,
                          card=(row == 2 and k in (1, 4)) or (row == 1 and k == 3)))

def person(cr, v, t):
    ex = excite(t); gr = groan(t)
    s = v["s"]
    jump = abs(math.sin(t * (5 + 3 * min(ex, 1.4)) + v["ph"])) * 30 * max(0, ex - 0.6) * s
    lean = 0
    if A[2]["t0"] + SLIDE <= t < CHEER: lean = -12 * s
    sink = 18 * gr * s
    x, y = v["x"], v["y"] - jump + lean + sink
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    arms = t >= CHEER
    if arms:
        wave = math.sin(t * 13 + v["ph"]) * 0.3
        cr.set_source_rgba(*hexc(v["shirt"])); cr.set_line_width(22); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for sg in (-1, 1):
            hx, hy = sg * (78 + 12 * wave), -95 + 25 * wave * sg
            cr.move_to(sg * 50, 40); cr.line_to(hx, hy); cr.stroke()
            cr.arc(hx, hy - 6, 15, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#e8b98f")); cr.fill(); cr.set_source_rgba(*hexc(v["shirt"]))
        if v["card"] and t >= CHEER + 0.6:
            k = ease_back(clamp((t - CHEER - 0.6) / 0.3))
            cr.save(); cr.translate(0, -150); cr.scale(k, k); cr.rotate(0.06 * math.sin(t * 6 + v["ph"]))
            rrect(cr, -60, -50, 120, 100, 10); cr.set_source_rgb(1, 1, 1); cr.fill()
            text(cr, "10", 0, 2, 74, "#dc2626"); cr.restore()
    cr.set_source_rgba(*hexc(v["shirt"])); rrect(cr, -70, 28, 140, 150, 55); cr.fill()
    cr.set_source_rgba(*hexc(v["hair"])); cr.arc(0, -10, 52, 0, 2 * math.pi); cr.fill()
    h = v["hat"]
    if h == 1:   # beanie
        cr.set_source_rgba(*hexc("#dc2626")); cr.arc(0, -18, 54, math.pi, 2 * math.pi); cr.fill()
        cr.set_source_rgb(1, 1, 1); cr.arc(0, -76, 14, 0, 2 * math.pi); cr.fill(); rrect(cr, -56, -26, 112, 18, 9); cr.fill()
    elif h == 2:  # bun
        cr.arc(0, -66, 22, 0, 2 * math.pi); cr.fill()
    elif h == 3:  # cat-ear headband
        cr.set_source_rgba(*hexc("#f472b6"))
        for sg in (-1, 1):
            cr.move_to(sg * 20, -55); cr.line_to(sg * 46, -92); cr.line_to(sg * 50, -40); cr.close_path(); cr.fill()
    elif h == 4:  # antlers
        cr.set_source_rgba(*hexc("#b45309")); cr.set_line_width(8)
        for sg in (-1, 1):
            cr.move_to(sg * 25, -55); cr.line_to(sg * 45, -105); cr.move_to(sg * 37, -85); cr.line_to(sg * 60, -95); cr.stroke()
    # rim light from the screen
    cr.set_source_rgba(0.75, 0.9, 1.0, 0.22); cr.arc(0, -10, 52, math.pi * 1.1, math.pi * 1.9); cr.set_line_width(8); cr.stroke()
    cr.restore()

# ---------------------------------------------------------------- the film on screen
def penguin(cr, x, y, rot, t, sc=1.35, dizzy=False, pose=False):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(sc, sc)
    # scarf tail
    cr.set_source_rgba(*hexc("#38bdf8"))
    cr.move_to(-8, -40); cr.curve_to(-40, -42 + 6 * math.sin(t * 12), -60, -30, -72, -28 + 8 * math.sin(t * 15)); cr.line_to(-66, -18); cr.curve_to(-50, -26, -30, -30, -6, -30); cr.fill()
    cr.set_source_rgb(0.08, 0.09, 0.12); cr.save(); cr.scale(1, 1.25); cr.arc(0, 0, 40, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgb(0.97, 0.97, 0.95); cr.save(); cr.translate(6, 8); cr.scale(0.8, 1.05); cr.arc(0, 0, 30, 0, 2 * math.pi); cr.restore(); cr.fill()
    # flippers
    cr.set_source_rgb(0.08, 0.09, 0.12)
    fl = -0.9 if pose else 0.3 * math.sin(t * 10)
    for sg in (-1, 1):
        cr.save(); cr.translate(sg * 36, -4); cr.rotate(sg * (0.4 + fl)); cr.scale(0.35, 1); cr.arc(0, 18, 26, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc("#38bdf8")); rrect(cr, -30, -40, 62, 14, 7); cr.fill()
    # eyes + beak
    for ex_ in (-2, 18):
        if dizzy:
            cr.set_source_rgb(1, 1, 1); cr.set_line_width(3)
            cr.move_to(ex_ - 6, -26); cr.line_to(ex_ + 6, -14); cr.move_to(ex_ + 6, -26); cr.line_to(ex_ - 6, -14); cr.stroke()
        else:
            cr.set_source_rgb(1, 1, 1); cr.arc(ex_, -20, 8, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgb(0, 0, 0); cr.arc(ex_ + 2, -19, 4, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#f59e0b")); cr.move_to(26, -10); cr.line_to(50, -4); cr.line_to(26, 2); cr.close_path(); cr.fill()
    for sg in (-1, 1):
        cr.save(); cr.translate(sg * 14, 50); cr.scale(1.4, 0.5); cr.arc(0, 0, 10, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.restore()

def film(cr, t):
    cr.save(); cr.translate(SX, SY)
    rrect(cr, 0, 0, SW, SH, 10); cr.clip()
    g = cairo.LinearGradient(0, 0, 0, SH)
    g.add_color_stop_rgb(0, 0.55, 0.80, 0.98); g.add_color_stop_rgb(1, 0.90, 0.96, 1.0)
    cr.set_source(g); cr.paint()
    cr.set_source_rgba(1, 1, 1, 0.8)   # far mountains
    cr.move_to(300, 330); cr.line_to(430, 180); cr.line_to(520, 260); cr.line_to(640, 150); cr.line_to(820, 330); cr.close_path(); cr.fill()
    # water
    cr.set_source_rgb(0.12, 0.45, 0.70); cr.rectangle(0, 410, SW, SH); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(3)
    for k in range(6):
        y = 430 + k * 16; cr.move_to(320 + (k * 37 + t * 40) % 80, y); cr.line_to(380 + (k * 37 + t * 40) % 80, y); cr.stroke()
    # ramp
    cr.set_source_rgb(0.96, 0.98, 1.0)
    cr.move_to(0, 40)
    for i in range(41):
        x, y = ramp_pt(i / 40); cr.line_to(x, y)
    cr.line_to(305, 520); cr.line_to(0, 520); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.55, 0.75, 0.95); cr.set_line_width(5)
    cr.move_to(*ramp_pt(0))
    for i in range(41):
        cr.line_to(*ramp_pt(i / 40))
    cr.stroke()
    # iceberg (right) + floe with bullseye
    cr.set_source_rgb(0.92, 0.97, 1.0); cr.move_to(720, 415); cr.line_to(760, 250); cr.line_to(800, 280); cr.line_to(830, 415); cr.close_path(); cr.fill()
    st = pip_state(t)
    wob = 0
    if st and st[3] == "stick": wob = 6 * math.sin(st[5] * 14) * math.exp(-st[5] * 3)
    cr.save(); cr.translate(640, 412 + wob * 0.3); cr.rotate(wob * 0.01)
    cr.set_source_rgb(0.95, 0.98, 1.0); cr.save(); cr.scale(1, 0.28); cr.arc(0, 0, 62, 0, 2 * math.pi); cr.restore(); cr.fill()
    for r_, c in ((40, "#ef4444"), (26, "#ffffff"), (12, "#ef4444")):
        cr.set_source_rgba(*hexc(c)); cr.save(); cr.scale(1, 0.28); cr.arc(0, -4, r_, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.restore()
    # attempt label
    if st:
        i = st[4]
        rrect(cr, 20, 20, 210, 50, 10); cr.set_source_rgba(0, 0, 0, 0.45); cr.fill()
        text(cr, f"ATTEMPT {i + 1}", 125, 46, 38, "#ffffff")
        x, y, rot, mode, _, lt = st
        if mode == "splash":
            k = clamp(lt / 0.6)
            for j in range(10):
                a = math.pi * (0.1 + 0.8 * j / 9)
                cr.set_source_rgba(1, 1, 1, 1 - k); cr.arc(x + math.cos(a) * 80 * k, 420 - math.sin(a) * 90 * k + 120 * k * k, 9, 0, 2 * math.pi); cr.fill()
            if lt < 0.25: penguin(cr, x, y, 0.4, t)
            text(cr, "SPLASH!", x, 330, 56, "#ffffff", outline=6, outline_color="#0c4a6e", alpha=1 - clamp((lt - 0.8) / 0.4))
        elif mode == "bonk":
            penguin(cr, x - 10, y + 40, 2.6, t, dizzy=True)
            for j in range(3):
                a = t * 6 + j * 2.1
                cr.set_source_rgba(*hexc("#facc15")); star(cr, x - 10 + 45 * math.cos(a), y + 100 + 15 * math.sin(a), 12); cr.fill()
            text(cr, "BONK!", x - 60, 230, 60, "#facc15", outline=6, outline_color="#78350f", alpha=1 - clamp((lt - 0.8) / 0.4))
        elif mode == "stick":
            penguin(cr, x, y + wob, rot, t, pose=lt > 0.6)
            if lt > 0.55:
                k = ease_back(clamp((lt - 0.55) / 0.3))
                text(cr, "PERFECT!", 420, 120, 96 * max(k, 0.01), "#facc15", outline=8, outline_color="#7c2d12")
        else:
            # slow-mo letterbox on attempt 3
            if i == 2 and mode == "fly":
                text(cr, "SLOW-MO", 700, 46, 34, "#ffffff", alpha=0.8)
            penguin(cr, x, y, rot, t)
    cr.restore()

# ---------------------------------------------------------------- cinema
def make_room():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    bg_gradient(cr, "#1a0b12", "#05030a")
    # curtains
    for side in (-1, 1):
        x0 = 0 if side < 0 else W
        for k in range(7):
            x = (x0 + side * (-10 + k * 16)) if side < 0 else (x0 - (k * 16) - 6)
            g = cairo.LinearGradient(x - 20, 0, x + 20, 0)
            g.add_color_stop_rgb(0, 0.35, 0.03, 0.06); g.add_color_stop_rgb(0.5, 0.72, 0.08, 0.12); g.add_color_stop_rgb(1, 0.35, 0.03, 0.06)
            cr.set_source(g); cr.rectangle(x - 20, 300, 40, 1000); cr.fill()
    # valance
    cr.set_source_rgb(0.62, 0.06, 0.10); cr.rectangle(0, 290, W, 70); cr.fill()
    for k in range(14):
        cr.arc(k * 80 + 40, 360, 40, 0, math.pi); cr.fill()
    cr.set_source_rgb(0.95, 0.75, 0.25); cr.rectangle(0, 286, W, 8); cr.fill()
    for k in range(14):
        cr.set_line_width(5); cr.arc(k * 80 + 40, 360, 40, 0, math.pi); cr.stroke()
    return s

ROOM = make_room()
pop_rng = np.random.RandomState(3)
POPS = [(pop_rng.rand() * W, 1100 + pop_rng.rand() * 400, (pop_rng.rand() - 0.5) * 700, -500 - pop_rng.rand() * 900, pop_rng.rand() * 6) for _ in range(90)]
CONF = [(pop_rng.rand() * W, -pop_rng.rand() * 600, (pop_rng.rand() - 0.5) * 120, 200 + pop_rng.rand() * 300, pop_rng.randint(5)) for _ in range(140)]

def frame(cr, t):
    shake = 0
    if CHEER <= t < CHEER + 1.2: shake = 12 * (CHEER + 1.2 - t)
    cr.save()
    if shake: cr.translate(shake * math.sin(t * 70), shake * math.cos(t * 53))
    cr.set_source_surface(ROOM, 0, 0); cr.paint()
    # screen glow
    g = cairo.RadialGradient(500, 660, 100, 500, 660, 900)
    g.add_color_stop_rgba(0, 0.6, 0.8, 1, 0.22 + (0.15 if t >= CHEER else 0)); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.paint()
    rrect(cr, SX - 10, SY - 10, SW + 20, SH + 20, 14); cr.set_source_rgb(0.05, 0.05, 0.07); cr.fill()
    film(cr, t)
    # projector beam
    cr.set_source_rgba(0.8, 0.9, 1.0, 0.05); cr.move_to(500, 1100); cr.line_to(SX, SY); cr.line_to(SX + SW, SY); cr.close_path(); cr.fill()
    for v in CROWD:
        person(cr, v, t)
    if t >= CHEER:
        u = t - CHEER
        for (x, y, vx, vy, ph) in POPS:
            px, py = x + vx * u, y + vy * u + 700 * u * u
            if py < H:
                cr.set_source_rgba(1, 0.97, 0.85, 1); cr.arc(px, py, 9, 0, 2 * math.pi); cr.fill()
                cr.set_source_rgba(0.95, 0.8, 0.4, 1); cr.arc(px + 4, py + 3, 5, 0, 2 * math.pi); cr.fill()
        cols = ["#facc15", "#ef4444", "#38bdf8", "#4ade80", "#f472b6"]
        for (x, y, vx, vy, c) in CONF:
            px, py = x + vx * u + 30 * math.sin(u * 3 + x), y + vy * u
            if 0 < py < H:
                cr.save(); cr.translate(px, py); cr.rotate(u * 5 + x); cr.set_source_rgba(*hexc(cols[c])); cr.rectangle(-9, -4, 18, 8); cr.fill(); cr.restore()
    cr.restore()
    # header marquee
    rrect(cr, 70, 120, 860, 150, 20); cr.set_source_rgba(0.08, 0.03, 0.05, 0.92); cr.fill()
    cr.set_source_rgba(*hexc("#f5c04a")); cr.set_line_width(5); rrect(cr, 70, 120, 860, 150, 20); cr.stroke()
    for k in range(22):   # marquee bulbs
        on = (int(t * 6) + k) % 3 != 0 or t >= CHEER
        cr.set_source_rgba(1, 0.85, 0.4, 0.95 if on else 0.3)
        cr.arc(95 + k * 38.5, 132, 5, 0, 2 * math.pi); cr.fill(); cr.arc(95 + k * 38.5, 258, 5, 0, 2 * math.pi); cr.fill()
    if t < CHEER:
        text(cr, "THE WHOLE THEATER WENT INSANE", 500, 175, 64, "#ffffff", maxw=820)
        sub = "...wait for attempt 3" if t < A[2]["t0"] else "ATTEMPT 3. Nobody breathe..."
        text(cr, sub, 500, 232, 44, "#f5c04a", maxw=820)
    else:
        k = ease_back(clamp((t - CHEER) / 0.35))
        text(cr, "THE THEATER WENT INSANE!!", 500, 195, 76 * max(k, 0.01), "#f5c04a", maxw=830)
    if t >= DUR - 5.0:
        u = t - (DUR - 5.0); a = clamp(u / 0.3)
        cr.save(); cr.translate(500, 660); sc = 0.9 + 0.1 * ease_back(clamp(u / 0.4)); cr.scale(sc, sc)
        rrect(cr, -400, -130, 800, 260, 26); cr.set_source_rgba(0.08, 0.03, 0.05, 0.93 * a); cr.fill()
        cr.set_source_rgba(*hexc("#f5c04a", a)); cr.set_line_width(5); rrect(cr, -400, -130, 800, 260, 26); cr.stroke()
        text(cr, "Rate Pip's landing 1-10", 0, -60, 62, "#ffffff", alpha=a, maxw=740)
        text(cr, "in the comments!", 0, 5, 52, "#f5c04a", alpha=a)
        text(cr, "Follow to see what Pip tries next", 0, 75, 40, "#38bdf8", alpha=a, maxw=740)
        cr.restore()

# ---------------------------------------------------------------- audio
def voices(dur, n, f0lo, f0hi, form, glide=0.0, amp_mod=0.0, seed=1, vib=5.0):
    """additive 'crowd voices': n voices, harmonics shaped by vowel formants"""
    m = int(dur * SR); tt = np.arange(m) / SR; out = np.zeros(m)
    r = np.random.RandomState(seed)
    for v in range(n):
        f0 = r.uniform(f0lo, f0hi) * (1 + glide * tt / dur) * (1 + 0.02 * np.sin(2 * np.pi * (vib + r.rand() * 2) * tt + r.rand() * 6))
        ph = 2 * np.pi * np.cumsum(f0) / SR
        sig = np.zeros(m)
        for k in range(1, 16):
            fk = k * f0.mean()
            w = sum(a * math.exp(-((fk - F) / bw) ** 2) for F, bw, a in form)
            if w > 0.02: sig += w * np.sin(k * ph)
        st = r.uniform(0, 0.3); env = np.clip((tt - st) / 0.1, 0, 1) * np.clip((dur - tt) / 0.4, 0, 1)
        if amp_mod: env *= 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * amp_mod * (1 + 0.2 * r.rand()) * tt + r.rand() * 6))
        out += sig * env / n
    return out

def build_audio():
    tr = Track(DUR)
    # light cinema score (pizzicato-ish) until attempt 3 slow-mo
    s3 = A[2]["t0"] + SLIDE
    tr.music(bpm=116, vol=0.06, end=A[2]["t0"], drums=False, bells=True,
             chords=[[261.63, 329.63, 392.0], [293.66, 349.23, 440.0], [246.94, 293.66, 392.0], [261.63, 329.63, 392.0]])
    # murmur bed
    mur = voices(DUR, 14, 110, 220, [(500, 250, 1.0), (1000, 300, 0.4)], seed=2, amp_mod=3.0) * 0.12
    env = np.array([0.4 + 0.6 * min(1, excite(x)) for x in np.arange(len(mur)) / SR])
    env[int(s3 * SR):int(CHEER * SR)] *= 0.15
    tr.add(0, mur * env)
    for i, a in enumerate(A):
        tr.add(a["t0"], whoosh(0.3, 0.12))
        n = int(SLIDE * SR); x = np.arange(n) / SR
        tr.add(a["t0"], np.convolve(np.random.RandomState(i).randn(n), np.ones(6) / 6, "same") * (x / SLIDE) * 0.08)   # ski hiss
        tr.add(a["t0"] + SLIDE, whoosh(0.5, 0.2))
        tl = a["t0"] + SLIDE + a["T"]
        if a["res"] == "short":
            tr.add(tl, noise(0.6, 0.3, 0.2, hp=False)); tr.add(tl, kick(0.3))
            tr.add(tl + 0.15, voices(1.8, 18, 150, 260, [(500, 200, 1.0), (850, 250, 0.5)], glide=-0.35, seed=5) * 0.5)   # "ohhh"
        elif a["res"] == "long":
            tr.add(tl, kick(0.6)); tr.add(tl, tone(180, 0.3, 0.2, 0.002, 0.15, "square"))
            for k in range(3): tr.add(tl + 0.2 + k * 0.2, bell(2093, 0.3, 0.06))
            tr.add(tl + 0.2, voices(1.6, 16, 180, 320, [(750, 250, 1.0), (1200, 300, 0.5)], amp_mod=5.5, seed=7) * 0.45)   # laugh "ha ha"
    # drum roll + heartbeat for attempt 3
    tt = A[2]["t0"]
    while tt < LAND3:
        tr.add(tt, noise(0.05, 0.06 + 0.16 * (tt - A[2]["t0"]) / (LAND3 - A[2]["t0"]), 0.03)); tt += 0.05
    for k in range(4):
        tr.add(s3 + k * 0.7, kick(0.35)); tr.add(s3 + k * 0.7 + 0.18, kick(0.25))
    n = int(2.7 * SR); x = np.arange(n) / SR
    tr.add(s3, np.sin(2 * np.pi * np.cumsum(200 + 500 * (x / 2.7) ** 2) / SR) * (x / 2.7) * 0.07)
    tr.add(LAND3, tone(900, 0.2, 0.15, 0.001, 0.08))      # tap on the floe
    tr.add(LAND3 + 0.15, tone(700, 0.15, 0.1, 0.001, 0.06)); tr.add(LAND3 + 0.3, tone(820, 0.12, 0.08, 0.001, 0.05))
    # ERUPTION
    tr.add(CHEER, kick(0.9)); tr.add(CHEER, chime_up(0.35))
    cheer = voices(5.5, 30, 220, 520, [(320, 150, 1.0), (850, 300, 0.7)], glide=0.25, seed=11, vib=7) * 0.9
    cheer += voices(5.5, 20, 260, 600, [(700, 250, 1.0), (1200, 300, 0.6)], glide=-0.1, seed=13, vib=6) * 0.6
    hiss = np.convolve(np.random.RandomState(4).randn(len(cheer)), np.ones(8) / 8, "same") * 0.25
    xx = np.arange(len(cheer)) / SR
    tr.add(CHEER, (cheer + hiss) * np.minimum(1, xx / 0.12) * np.exp(-np.maximum(0, xx - 3.5) * 0.9) * 0.9)
    rc = np.random.RandomState(4)
    for k in range(320):
        tr.add(CHEER + rc.rand() ** 1.5 * 6.5, noise(0.03, 0.10 * rc.rand(), 0.01))
    tr.music(bpm=140, vol=0.075, start=CHEER + 0.3, end=DUR, drums=True, bells=True,
             chords=[[261.63, 329.63, 392.0], [349.23, 440.0, 523.25], [392.0, 493.88, 587.33], [261.63, 329.63, 392.0]])
    tr.add(DUR - 5.0, whoosh(0.4, 0.2)); tr.add(DUR - 4.9, ding(0.25))
    return tr

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        for ts in sys.argv[3:]:
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sf); frame(c, float(ts))
            sf.write_to_png(f"{sys.argv[1]}_{ts}.png")
    else:
        print("LAND3", LAND3, "CHEER", CHEER)
        render(frame, DUR, build_audio(), sys.argv[1])
