"""Physics #7 — Galton board: 600 marbles fall through 10 rows of pegs into 11 bins.
Look: risograph print — cream grain paper, navy ink pegs, coral/teal/mustard marbles that
stack into striped sand-art layers, misregistered pink/navy Caladea titles, Anonymous Pro counter.
usage: ./galton 600 3 > galton.bin ; python3 galton.py galton.bin out.mp4 [still t...]"""
import sys, os, math, struct
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
ROWS, NB, S, CXB, TOP, VS, PR, BR = 10, 11, 76.0, 500.0, 430.0, 64.0, 7.0, 7.0
BIN_TOP, BIN_BOT = 1030.0, 1488.0
T0 = 0.5          # sim starts here
N = 600
PAPER, INK, PINK = (0.957, 0.925, 0.863), (0.17, 0.23, 0.40), (1.0, 0.40, 0.55)
COLS = [(1.0, 0.36, 0.31), (0.12, 0.62, 0.60), (0.95, 0.69, 0.20), (0.17, 0.23, 0.40), (1.0, 0.56, 0.67), (0.30, 0.69, 0.49)]
TF, MF = "Caladea", "Anonymous Pro"

# ---------------------------------------------------------------- load sim
def load(path):
    data = open(path, "rb").read(); o = 0; frames = []
    while o < len(data):
        na = struct.unpack_from("<i", data, o)[0]; o += 4
        arr = np.frombuffer(data, dtype=np.dtype([("x", "<f4"), ("y", "<f4"), ("c", "<i2"), ("s", "<i2")]), count=na, offset=o); o += 12 * na
        counts = np.frombuffer(data, "<i4", NB, o).copy(); o += 4 * NB
        ne = struct.unpack_from("<i", data, o)[0]; o += 4
        ev = np.frombuffer(data, "<i2", 2 * ne, o).reshape(-1, 2).copy() if ne else np.zeros((0, 2), "<i2"); o += 4 * ne
        frames.append((arr.copy(), counts, ev))
    return frames

FR = load(sys.argv[1]) if len(sys.argv) > 1 else []
NSIM = len(FR)
SETTLE = T0 + NSIM / FPS
FINAL = FR[-1][1] if FR else np.zeros(NB, int)
WIN = int(np.argmax(FINAL)) if FR else 5
DUR = SETTLE + 7.0

PEGS = [(CXB + (j - (r + 1) / 2) * S, TOP + r * VS) for r in range(ROWS) for j in range(r + 2)]

def make_paper():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    cr.set_source_rgb(*PAPER); cr.paint()
    rng = np.random.RandomState(4)
    for _ in range(9000):
        x, y = rng.rand() * W, rng.rand() * H
        cr.set_source_rgba(0.45, 0.35, 0.25, rng.rand() * 0.10); cr.rectangle(x, y, 1.6, 1.6); cr.fill()
    # halftone corner dots
    for yy in range(0, 260, 22):
        for xx in range(0, W, 22):
            r = max(0, 6 - yy / 40) * (0.6 + 0.4 * math.sin(xx / 90))
            if r > 0.4:
                cr.set_source_rgba(*PINK, 0.25); cr.arc(xx + (yy // 22 % 2) * 11, H - yy, r, 0, 2 * math.pi); cr.fill()
    return s

PAPERS = make_paper()

def rtext(cr, s, x, y, size, col=INK, fam=TF, a=1.0, maxw=880, off=5, shadow=PINK):
    """riso misregistration: pink plate offset under the ink plate."""
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    e = cr.text_extents(s)
    if e[2] > maxw:
        size *= maxw / e[2]; cr.set_font_size(size); e = cr.text_extents(s)
    tx, ty = x - e[2] / 2 - e[0], y - e[3] / 2 - e[1]
    if off:
        cr.move_to(tx + off, ty + off); cr.text_path(s); cr.set_source_rgba(*shadow, 0.85 * a); cr.fill()
    cr.move_to(tx, ty); cr.text_path(s); cr.set_source_rgba(*col, a); cr.fill()

def frame(cr, t):
    cr.set_source_surface(PAPERS, 0, 0); cr.paint()
    fi = int((t - T0) * FPS)
    fi = max(-1, min(NSIM - 1, fi))
    arr, counts, _ = FR[fi] if fi >= 0 else (np.zeros(0, dtype=FR[0][0].dtype), np.zeros(NB, int), None)
    # funnel
    cr.set_source_rgb(*INK); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(410, 300); cr.line_to(486, 352); cr.move_to(590, 300); cr.line_to(514, 352); cr.stroke()
    # bins
    x0 = CXB - NB * S / 2
    cr.set_line_width(5)
    for i in range(NB + 1):
        x = x0 + i * S
        cr.move_to(x, BIN_TOP if 0 < i < NB else 1000); cr.line_to(x, BIN_BOT + 4)
    cr.stroke()
    cr.set_line_width(8); cr.move_to(x0 - 4, BIN_BOT + 6); cr.line_to(x0 + NB * S + 4, BIN_BOT + 6); cr.stroke()
    # side rails
    cr.set_line_width(5); cr.move_to(x0, 1000); cr.line_to(x0, 420); cr.move_to(x0 + NB * S, 1000); cr.line_to(x0 + NB * S, 420); cr.stroke()
    # bin numbers (+ winner highlight)
    showwin = t >= SETTLE + 0.6
    for i in range(NB):
        bx = x0 + i * S + S / 2
        if showwin and i == WIN:
            k = P.ease_back(P.clamp((t - SETTLE - 0.6) / 0.4))
            cr.set_source_rgba(*PINK, 0.9); P.rrect(cr, bx - 30 * k, 1500, 60 * k, 44, 12); cr.fill()
        rtext(cr, str(i + 1), bx, 1522, 32, INK, MF, off=0, maxw=60)
    # pegs (flash when a falling marble touches)
    act = arr[arr["s"] == 1] if len(arr) else arr
    hot = set()
    if len(act):
        for k, (px, py) in enumerate(PEGS):
            d2 = (act["x"] - px) ** 2 + (act["y"] - py) ** 2
            if np.any(d2 < (PR + BR + 3) ** 2):
                hot.add(k)
    for k, (px, py) in enumerate(PEGS):
        if k in hot:
            cr.set_source_rgba(*PINK, 0.55); cr.arc(px, py, PR + 9, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(*INK); cr.arc(px, py, PR, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.5); cr.arc(px - 2, py - 2, 2.2, 0, 2 * math.pi); cr.fill()
    # marbles
    for m in arr:
        c = COLS[(int(m["c"]) // 100) % len(COLS)]
        cr.set_source_rgb(*c); cr.arc(float(m["x"]), float(m["y"]), BR, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.45); cr.arc(float(m["x"]) - 2.5, float(m["y"]) - 2.5, 2.6, 0, 2 * math.pi); cr.fill()
    # payoff curve: normal fit drawn with a pen
    if t >= SETTLE + 0.3:
        k = P.clamp((t - SETTLE - 0.3) / 1.4)
        idx = np.arange(NB); n = FINAL.sum(); mu = (idx * FINAL).sum() / n; sd = math.sqrt(((idx - mu) ** 2 * FINAL).sum() / n)
        cr.set_line_width(11); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        for pass_, col in ((0, PINK), (1, INK)):
            off = 5 if pass_ == 0 else 0
            first = True
            for st in range(int(260 * k) + 1):
                u = st / 260 * NB - 0.5
                xx = x0 + (u + 0.5) * S
                pdf = n * math.exp(-0.5 * ((u - mu) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))
                yy = BIN_BOT - pdf * 13.1 / 5 - 10
                (cr.move_to if first else cr.line_to)(xx + off, yy + off); first = False
            cr.set_source_rgba(*col, 0.95); cr.stroke()
    # ---- header
    hook = P.clamp(t / 0.3)
    rtext(cr, "600 MARBLES · 10 ROWS OF PEGS", 500, 150, 46, INK, a=hook, off=3)
    if t < SETTLE + 0.3:
        rtext(cr, "Will they draw a", 500, 214, 58, INK, a=hook)
        rtext(cr, "BELL CURVE?", 500, 284, 84 * (0.8 + 0.2 * P.ease_back(P.clamp(t / 0.4))), (0.93, 0.27, 0.27), off=6)
    else:
        k = P.ease_back(P.clamp((t - SETTLE - 0.3) / 0.4))
        rtext(cr, "YES! A BELL CURVE", 500, 240, 84 * max(k, 0.01), (0.93, 0.27, 0.27), off=6)
    # chips
    P.rrect(cr, 60, 330, 210, 52, 26); cr.set_source_rgb(*INK); cr.fill()
    rtext(cr, "PHYSICS #7", 165, 356, 28, PAPER, MF, off=0)
    done = int((arr["s"] == 3).sum()) if len(arr) else 0
    P.rrect(cr, 730, 330, 210, 52, 26); cr.set_source_rgba(*INK, 0.12); cr.fill()
    rtext(cr, f"{done:3d}/600", 835, 356, 32, INK, MF, off=0)
    for tt_, lab in ((3.0 + T0, "FASTER"), (6.0 + T0, "FASTER!"), (9.0 + T0, "FULL STREAM!!")):
        if 0 <= t - tt_ < 1.4:
            u = t - tt_; a = P.clamp((1.4 - u) / 0.3)
            cr.save(); cr.translate(790, 470); cr.rotate(-0.12); s_ = P.ease_back(P.clamp(u / 0.3)); cr.scale(s_, s_)
            P.rrect(cr, -130, -36, 260, 72, 14); cr.set_source_rgba(*PINK, a); cr.fill()
            rtext(cr, lab, 0, 0, 40, (1, 1, 1), a=a, off=0, maxw=240); cr.restore()
    # pick-a-bin prompt (left of the funnel, above the board)
    if 0.4 < t < 5.0:
        a = P.clamp((t - 0.4) / 0.3) * P.clamp((5.0 - t) / 0.4)
        cr.save(); cr.translate(185, 455); cr.rotate(-0.06)
        P.rrect(cr, -125, -48, 250, 96, 16); cr.set_source_rgba(1, 1, 1, 0.9 * a); cr.fill()
        cr.set_source_rgba(*INK, a); cr.set_line_width(4); P.rrect(cr, -125, -48, 250, 96, 16); cr.stroke()
        rtext(cr, "Pick a bin", 0, -16, 34, INK, a=a, off=0); rtext(cr, "1 to 11!", 0, 22, 34, (0.93, 0.27, 0.27), a=a, off=0)
        cr.restore()
    # winner + end card
    if showwin:
        cr.save(); cr.translate(500, 680); s_ = P.ease_back(P.clamp((t - SETTLE - 0.6) / 0.4)); cr.scale(s_, s_)
        P.rrect(cr, -330, -62, 660, 124, 24); cr.set_source_rgba(1, 1, 1, 0.94); cr.fill()
        cr.set_source_rgb(*INK); cr.set_line_width(5); P.rrect(cr, -330, -62, 660, 124, 24); cr.stroke()
        rtext(cr, f"BIN {WIN + 1} WINS", 0, -18, 56, (0.93, 0.27, 0.27), off=3)
        rtext(cr, f"{FINAL[WIN]} of 600 marbles", 0, 34, 34, INK, MF, off=0)
        cr.restore()
    if t >= SETTLE + 2.6:
        u = t - SETTLE - 2.6; a = P.clamp(u / 0.3)
        cr.save(); cr.translate(500, 860); s_ = 0.9 + 0.1 * P.ease_back(P.clamp(u / 0.4)); cr.scale(s_, s_)
        P.rrect(cr, -380, -90, 760, 180, 28); cr.set_source_rgba(*INK, 0.95 * a); cr.fill()
        rtext(cr, "Did YOUR bin win? Comment it!", 0, -38, 44, PAPER, a=a, off=0, maxw=700)
        rtext(cr, "Physics #8 tomorrow · Follow", 0, 30, 46, (1.0, 0.75, 0.3), a=a, off=0, maxw=700)
        cr.restore()

# ---------------------------------------------------------------- audio
SR = P.SR
PENTA = [1567.98, 1318.51, 1174.66, 987.77, 880.0, 783.99, 659.25, 587.33, 493.88, 440.0]  # high->low per row

def marimba(f, vol):
    n = int(0.35 * SR); x = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * f * 3.9 * x) * np.exp(-x * 40)) * np.exp(-x * 14) * np.minimum(1, x / 0.002) * vol

def wood(f, vol):
    n = int(0.12 * SR); x = np.arange(n) / SR
    return np.sin(2 * np.pi * f * x) * np.exp(-x * 45) * vol

def audio(path):
    tr = P.Track(DUR)
    rng = np.random.RandomState(2)
    # bed: soft pad + gentle pulse, gets fuller with the stream
    chords = [[261.63, 329.63, 392.0, 493.88], [220.0, 261.63, 329.63, 392.0], [174.61, 220.0, 261.63, 329.63], [196.0, 246.94, 293.66, 392.0]]
    bar = 60 / 96 * 4; tt = 0; k = 0
    while tt < SETTLE:
        ch = chords[k % 4]
        for f in ch:
            tr.add(tt, P.tone(f, bar, 0.035, 0.3, bar * 0.9, "tri"))
        tr.add(tt, P.tone(ch[0] / 2, bar, 0.08, 0.02, bar * 0.6))
        if tt > 3.5:
            for b in range(4):
                tr.add(tt + b * bar / 4, P.kick(0.18 + 0.12 * min(1, tt / 15)))
                tr.add(tt + b * bar / 4 + bar / 8, P.noise(0.05, 0.05, 0.02))
        tt += bar; k += 1
    tr.add(0, P.whoosh(0.4, 0.22)); tr.add(0.15, P.pop(0.25))
    for fi, (_, counts, ev) in enumerate(FR):
        t = T0 + fi / FPS
        pegs = ev[ev[:, 0] == 0] if len(ev) else ev
        lands = ev[ev[:, 0] == 1] if len(ev) else ev
        if len(pegs):
            sel = pegs[rng.permutation(len(pegs))[:4]]
            v = 0.16 / math.sqrt(max(1, len(pegs) / 2))
            for j, (_, r) in enumerate(sel):
                tr.add(t + j * 0.006, marimba(PENTA[int(r)], v))
        if len(lands):
            sel = lands[rng.permutation(len(lands))[:3]]
            v = 0.14 / math.sqrt(max(1, len(lands)))
            for j, (_, b) in enumerate(sel):
                tr.add(t + j * 0.01, wood(180 + 22 * int(b), v * 1.5))
        # marble "rain" texture
        nf = len(pegs)
        if nf > 6:
            tr.add(t, P.noise(1 / FPS + 0.02, min(0.05, 0.004 * nf), 0.03))
    # riser into payoff
    n = int(1.6 * SR); x = np.arange(n) / SR
    tr.add(SETTLE - 1.6, np.sin(2 * np.pi * np.cumsum(300 + 900 * (x / 1.6) ** 2) / SR) * (x / 1.6) * 0.06)
    for f in (523.25, 659.25, 783.99, 1046.5, 1318.5):
        tr.add(SETTLE + 0.3, P.bell(f, 3.0, 0.09))
    tr.add(SETTLE + 0.3, P.chime_up(0.25))
    tr.add(SETTLE + 0.6, P.ding(0.3))
    tr.add(SETTLE + 2.6, P.whoosh(0.4, 0.2)); tr.add(SETTLE + 2.7, P.pop(0.25))
    # gentle outro pad
    for f in (261.63, 329.63, 392.0):
        tr.add(SETTLE + 0.3, P.tone(f, DUR - SETTLE, 0.05, 0.4, 4.0, "tri"))
    tr.write(path)

if __name__ == "__main__":
    out = sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3] == "still":
        for ts in sys.argv[4:]:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); frame(cr, float(ts))
            cr.set_source_rgba(1, 0, 1, 0.12); cr.rectangle(0, 1536, W, H - 1536); cr.fill(); cr.rectangle(950, 0, W - 950, 1536); cr.fill()
            s.write_to_png(f"{out}_{ts}.png")
    else:
        print("DUR", DUR, "winner", WIN + 1, FINAL)
        P.render(frame, DUR, type("Tr", (), {"write": staticmethod(audio)}), out)
