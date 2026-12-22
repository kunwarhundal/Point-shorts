"""Read the Eyes #2 — Reindeer edition (original take on the rising 'eye trend acting challenge').
A cartoon reindeer says something with ONLY its eyes; pick A/B/C before the countdown ends,
then its muzzle pops up to confirm. Look: pine-green night forest with snow bokeh, kraft-paper
gift-tag answers, TeX Gyre Schola storybook serif (different from #1's purple monster).
usage: python3 read_the_eyes2.py out.mp4 [still t ...]"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import pointlib
pointlib.FONT = "TeX Gyre Schola"
from pointlib import *

HOOK, RLEN, ACT, END = 2.2, 6.6, 4.6, 3.8
FUR, FUR_D, MUZ = "#a0673a", "#7a4a26", "#e8c9a0"
LINE = "#2b1a10"
ROUNDS = [
    dict(opts=["I'm bored", "WAIT... WHAT?!", "I'm sleepy"], ans=1, anim="shock", why="Huge eyes + tiny pupils"),
    dict(opts=["So... sleepy...", "I'm SO excited!", "I'm angry"], ans=0, anim="sleepy", why="Heavy, drooping lids"),
    dict(opts=["Ew, gross", "I'm lost", "I LOVE it!"], ans=2, anim="love", why="Heart eyes, obviously"),
    dict(opts=["Did YOU eat my carrot?", "I'm so happy", "I'm crying"], ans=0, anim="sus", why="Side-eye + low brows"),
]
DUR = HOOK + RLEN * len(ROUNDS) + END
EYE_Y, EX, RX, RY = 800, 170, 125, 145


def blink(t, period=2.7, off=0.0):
    ph = (t + off) % period
    return max(0.0, 1 - abs(ph - 0.12) / 0.09) if ph < 0.25 else 0.0


def state(anim, lt, t):
    s = dict(dx=0, dy=0, size=1.0, up=0.08, low=0.0, raise_=0, tilt=0, heart=0, mouth="smile")
    if anim == "neutral":
        s["dx"] = 0.6 * math.sin(t * 1.4); s["up"] = max(s["up"], blink(t))
    elif anim == "shock":
        pulse = 1 + 0.08 * math.sin(lt * 18) * clamp((lt - 0.2) / 0.2)
        s.update(up=0.0, low=0.0, raise_=1.3, tilt=0.5, size=0.42 * pulse, dx=0.05 * math.sin(lt * 40), mouth="O")
    elif anim == "sleepy":
        droop = 0.55 + 0.2 * math.sin(lt * 1.6)
        if (lt % 3.0) > 2.2: droop = min(0.98, droop + 0.4)   # slow nod-off
        s.update(up=droop, low=0.1, raise_=-0.2, tilt=-0.4, dy=0.35, size=0.95, mouth="yawn")
    elif anim == "love":
        s.update(heart=1, up=0.0, raise_=0.7, tilt=0.6, size=1.0 + 0.12 * math.sin(lt * 8), dy=-0.1, mouth="grin")
    elif anim == "sus":
        side = 0.9 if (lt % 2.4) < 1.5 else -0.9
        s.update(up=0.45, low=0.3, raise_=-0.7, tilt=-1.0, dx=side, dy=0.1, size=0.85, mouth="flat")
    return s


def heart(cr, x, y, s):
    cr.move_to(x, y + s); cr.curve_to(x - 2 * s, y - 0.2 * s, x - s, y - 1.6 * s, x, y - 0.6 * s)
    cr.curve_to(x + s, y - 1.6 * s, x + 2 * s, y - 0.2 * s, x, y + s); cr.close_path()


def eye(cr, cx, cy, s, side):
    cr.save()
    cr.save(); cr.translate(cx, cy); cr.scale(RX, RY); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.clip_preserve()
    cr.set_source_rgba(*hexc("#fffdf6")); cr.fill()
    ix, iy = cx + s["dx"] * RX * 0.45, cy + s["dy"] * RY * 0.42
    if s["heart"]:
        cr.set_source_rgba(*hexc("#e11d48")); heart(cr, ix, iy + 10, 62 * s["size"]); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.85); cr.arc(ix - 40, iy - 30, 14, 0, 2 * math.pi); cr.fill()
    else:
        ir = 64 * s["size"]
        g = cairo.RadialGradient(ix, iy, ir * 0.2, ix, iy, ir)
        g.add_color_stop_rgba(0, *hexc("#c08a4a")); g.add_color_stop_rgba(1, *hexc("#5a3414"))
        cr.set_source(g); cr.arc(ix, iy, ir, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(0.06, 0.04, 0.03, 1); cr.arc(ix, iy, ir * 0.5, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.95); cr.arc(ix - ir * 0.3, iy - ir * 0.35, max(5, ir * 0.22), 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc(FUR))
    yt = cy - RY + 2 * RY * s["up"]
    cr.move_to(cx - RX - 5, cy - RY - 5); cr.line_to(cx + RX + 5, cy - RY - 5)
    cr.line_to(cx + RX + 5, yt); cr.curve_to(cx + RX * 0.5, yt + 30, cx - RX * 0.5, yt + 30, cx - RX - 5, yt)
    cr.close_path(); cr.fill()
    if s["up"] > 0.05:
        cr.set_source_rgba(*hexc(LINE)); cr.set_line_width(7)
        cr.move_to(cx - RX, yt); cr.curve_to(cx - RX * 0.5, yt + 30, cx + RX * 0.5, yt + 30, cx + RX, yt); cr.stroke()
        # lashes
        for k in (-1, 0, 1):
            lx = cx + k * RX * 0.45; ly = yt + 22 - abs(k) * 6
            cr.move_to(lx, ly); cr.line_to(lx + k * 12, ly + 22); cr.stroke()
    cr.set_source_rgba(*hexc(FUR))
    yb = cy + RY - 2 * RY * s["low"]
    cr.move_to(cx - RX - 5, cy + RY + 5); cr.line_to(cx + RX + 5, cy + RY + 5)
    cr.line_to(cx + RX + 5, yb); cr.curve_to(cx + RX * 0.5, yb + 15, cx - RX * 0.5, yb + 15, cx - RX - 5, yb)
    cr.close_path(); cr.fill()
    cr.restore()
    cr.save(); cr.translate(cx, cy); cr.scale(RX, RY); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc(LINE)); cr.set_line_width(9); cr.stroke()
    base = cy - RY - 55 - s["raise_"] * 40
    inner_x, outer_x = cx - side * 100, cx + side * 110
    cr.set_line_width(28); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(outer_x, base + 10); cr.line_to(inner_x, base - s["tilt"] * 40); cr.stroke()


def antler(cr, x, y, side):
    cr.save(); cr.translate(x, y); cr.scale(side * 0.72, 0.72)
    cr.set_source_rgba(*hexc("#e9d3a8")); cr.set_line_width(34); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(0, 0); cr.curve_to(30, -80, 90, -150, 120, -260); cr.stroke()
    cr.move_to(40, -90); cr.line_to(130, -120); cr.stroke()
    cr.move_to(85, -170); cr.line_to(190, -200); cr.stroke()
    cr.move_to(105, -225); cr.line_to(60, -300); cr.stroke()
    cr.restore()


def reindeer(cr, t, s, scale=1.0, muzzle=0.0):
    cr.save()
    cr.translate(CX, EYE_Y); cr.scale(scale, scale); cr.translate(-CX, -EYE_Y + 30)
    antler(cr, CX - 190, 520, -1); antler(cr, CX + 190, 520, 1)
    for hx in (-1, 1):   # ears
        cr.save(); cr.translate(CX + hx * 380, 600); cr.rotate(hx * 0.5); cr.scale(1, 0.5)
        cr.set_source_rgba(*hexc(FUR_D)); cr.arc(0, 0, 95, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc("#f2a9a0")); cr.arc(0, 0, 55, 0, 2 * math.pi); cr.fill(); cr.restore()
    g = cairo.LinearGradient(0, 470, 0, 1130)
    g.add_color_stop_rgba(0, *hexc(FUR)); g.add_color_stop_rgba(1, *hexc(FUR_D))
    rrect(cr, CX - 390, 480, 780, 620, 230); cr.set_source(g); cr.fill()
    # forehead tuft
    cr.set_source_rgba(*hexc("#c48a55"))
    for k in range(-2, 3):
        cr.move_to(CX + k * 34 - 22, 500); cr.curve_to(CX + k * 34, 560, CX + k * 34, 560, CX + k * 34 + 22, 500); cr.fill()
    eye(cr, CX - EX, EYE_Y, s, -1)
    eye(cr, CX + EX, EYE_Y, s, 1)
    if muzzle > 0:
        my = 1260 - 240 * ease_back(muzzle)
        cr.set_source_rgba(*hexc(MUZ))
        cr.save(); cr.translate(CX, my); cr.scale(1.45, 1.0); cr.arc(0, 0, 150, 0, 2 * math.pi); cr.restore(); cr.fill()
        # glowing red nose
        gl = cairo.RadialGradient(CX, my - 90, 10, CX, my - 90, 140)
        gl.add_color_stop_rgba(0, 1, 0.3, 0.3, 0.6); gl.add_color_stop_rgba(1, 1, 0.3, 0.3, 0)
        cr.set_source(gl); cr.arc(CX, my - 90, 140, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc("#e11d2a")); cr.save(); cr.translate(CX, my - 90); cr.scale(1.3, 1); cr.arc(0, 0, 52, 0, 2 * math.pi); cr.restore(); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.7); cr.arc(CX - 22, my - 108, 12, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc(LINE)); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        m = s["mouth"]
        if m == "O":
            cr.save(); cr.translate(CX, my + 30); cr.scale(1, 1.3); cr.arc(0, 0, 32, 0, 2 * math.pi); cr.restore(); cr.fill()
        elif m == "yawn":
            cr.save(); cr.translate(CX, my + 25); cr.scale(1.5, 1.0); cr.arc(0, 0, 30, 0, 2 * math.pi); cr.restore(); cr.fill()
            text(cr, "z", CX + 260, my - 160, 60, "#ffffff"); text(cr, "Z", CX + 320, my - 240, 80, "#ffffff")
        elif m == "grin":
            cr.arc(CX, my - 10, 70, 0.25, math.pi - 0.25); cr.stroke()
            cr.set_source_rgba(*hexc("#f472b6", 0.6))
            for sx in (-1, 1):
                cr.arc(CX + sx * 170, my - 40, 34, 0, 2 * math.pi); cr.fill()
        elif m == "flat":
            cr.move_to(CX - 50, my + 30); cr.line_to(CX + 40, my + 20); cr.stroke()
        else:
            cr.arc(CX, my - 10, 50, 0.3, math.pi - 0.3); cr.stroke()
    cr.restore()


# ---------------------------------------------------------------- background
def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    bg_gradient(cr, "#0f3b2e", "#06201a")
    rng = np.random.RandomState(9)
    for k in range(9):   # pine silhouettes
        x = rng.rand() * W; h = 300 + rng.rand() * 300; y0 = 1520 + rng.rand() * 120
        cr.set_source_rgba(0.02, 0.12, 0.09, 0.9)
        for j in range(4):
            w = 160 - j * 30; yy = y0 - j * h / 5
            cr.move_to(x - w, yy); cr.line_to(x, yy - h / 3); cr.line_to(x + w, yy); cr.close_path(); cr.fill()
    cr.set_source_rgba(0.93, 0.97, 1, 1); cr.rectangle(0, 1640, W, 300); cr.fill()
    for _ in range(40):  # bokeh
        x, y, r = rng.rand() * W, rng.rand() * 1500, 10 + rng.rand() * 40
        cr.set_source_rgba(1, 0.95, 0.75, 0.05 + rng.rand() * 0.07); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    return s

BG = make_bg()
TAG_C = ["#d97706", "#15803d", "#b91c1c"]


def tag(cr, x, y, w, h, a, col):
    cr.new_path()
    cr.move_to(x + 40, y); cr.line_to(x + w, y); cr.line_to(x + w, y + h); cr.line_to(x + 40, y + h); cr.line_to(x, y + h / 2); cr.close_path()
    cr.set_source_rgba(*hexc(col, a)); cr.fill()
    cr.set_source_rgba(*hexc("#06201a", a)); cr.arc(x + 32, y + h / 2, 9, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#7a4a26", 0.5 * a)); cr.set_line_width(3)
    cr.move_to(x + 46, y + 8); cr.line_to(x + w - 8, y + 8); cr.line_to(x + w - 8, y + h - 8); cr.line_to(x + 46, y + h - 8); cr.stroke()


def draw_round(cr, t, i, R):
    lt = t - (HOOK + i * RLEN)
    s = state(R["anim"], lt, t)
    revealed = lt >= ACT
    rp = clamp((lt - ACT) / 0.35)
    reindeer(cr, t, s, 0.95 + 0.03 * ease_back(clamp(lt / 0.3)), muzzle=rp if revealed else 0)
    rrect(cr, CX - 230, 150, 460, 80, 40); cr.set_source_rgba(*hexc("#b91c1c")); cr.fill()
    text(cr, f"ROUND {i + 1} of 4", CX, 190, 46, "#fff7e6")
    text(cr, "What are the eyes saying?" if not revealed else R["why"], CX, 300, 56,
         "#fde68a" if not revealed else "#ffffff", outline=7, outline_color="#06201a", maxw=860)
    for k, o in enumerate(R["opts"]):
        ap = ease_back((lt - 0.2 - k * 0.12) / 0.35)
        if ap <= 0:
            continue
        y = 1230 + k * 102
        right = k == R["ans"]
        a = 1.0 if (not revealed or right) else 1 - 0.65 * rp
        w = 780 * clamp(ap, 0, 1.1)
        col = "#22c55e" if (revealed and right) else "#f3dcb2"
        tag(cr, CX - 390, y - 42, w, 84, 0.97 * a, col)
        text(cr, "ABC"[k], CX - 300, y, 44, TAG_C[k], alpha=a)
        text(cr, o, CX + 40, y, 44, "#2b1a10", alpha=a * clamp(ap), maxw=560)
        if revealed and right:
            cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(9)
            cr.move_to(CX + 300, y); cr.line_to(CX + 318, y + 18); cr.line_to(CX + 348, y - 20); cr.stroke()
    if not revealed and lt > 0.6:
        ct = (lt - 0.6) / (ACT - 0.6)
        countdown_ring(cr, 870, 420, 42, 1 - ct, max(1, 4 - int(ct * 4)), "#fde68a")


def frame(cr, t):
    cr.set_source_surface(BG, 0, 0); cr.paint()
    snowfall(cr, t, 50, 5, 0.55)
    progress_bar(cr, t / DUR, "#ef4444")
    text(cr, "POIŃT", 60, 130, 32, "#fff7e6", align="left", alpha=0.8)
    if t < HOOK:
        p = ease_back(t / 0.45)
        s = state("neutral", t, t); s["up"] = max(s["up"], blink(t, 1.1, 0.3))
        reindeer(cr, t, s, 0.9 * max(p, 0.01))
        text(cr, "READ THE EYES #2", CX, 300, 92 * clamp(p), "#fde68a", outline=10, outline_color="#06201a", maxw=880)
        text(cr, "Reindeer edition", CX, 1250, 64, "#ffffff", outline=7, outline_color="#06201a", alpha=clamp(t / 0.5))
        text(cr, "No words. Only eyes. 4/4?", CX, 1350, 56, "#4ade80", outline=7, outline_color="#06201a", alpha=clamp((t - 0.6) / 0.4), maxw=860)
        return
    i = int((t - HOOK) // RLEN)
    if i < len(ROUNDS):
        draw_round(cr, t, i, ROUNDS[i]); return
    et = t - HOOK - RLEN * len(ROUNDS)
    s = state("love", et, t)
    reindeer(cr, t, s, 0.72, muzzle=clamp(et / 0.3))
    text(cr, "How many did you read?", CX, 300, 64, "#ffffff", outline=8, outline_color="#06201a", maxw=880)
    for k in range(5):
        bx = CX - 340 + k * 170
        rrect(cr, bx - 70, 1220, 140, 110, 26)
        cr.set_source_rgba(*hexc(["#b91c1c", "#d97706", "#f3dcb2", "#4ade80", "#22c55e"][k])); cr.fill()
        text(cr, f"{k}/4", bx, 1275, 46, "#2b1a10")
    text(cr, "Comment your score!", CX, 1400, 60, "#fde68a", outline=7, outline_color="#06201a")
    text(cr, "Follow for more eye tests", CX, 1490, 44, "#ffffff", alpha=clamp(et / 0.8), maxw=860)


def build_audio():
    tr = Track(DUR)
    # sleigh-bell waltz-ish bed in D minor -> F
    tr.music(bpm=104, vol=0.08, drums=False, chords=[[293.66, 349.23, 440.0], [233.08, 293.66, 349.23],
                                                       [261.63, 329.63, 392.0], [220.0, 277.18, 329.63]])
    beat = 60 / 104
    tt = 0
    while tt < DUR:
        b = noise(0.08, 0.05, 0.04) * (1 + np.sin(np.arange(int(0.08 * SR)) / SR * 2 * np.pi * 5600))
        tr.add(tt, b); tr.add(tt + beat / 2, b * 0.5); tt += beat
    tr.add(0, chime_up(0.3))
    for i, R in enumerate(ROUNDS):
        s = HOOK + i * RLEN
        tr.add(s, whoosh(0.4, 0.3))
        for k in range(3):
            tr.add(s + 0.2 + k * 0.12, pop(0.18))
        for k in range(4):
            tr.add(s + 0.6 + k * (ACT - 0.6) / 4, tick(0.28))
        if R["anim"] == "shock":
            tr.add(s + 0.2, tone(1400, 0.5, 0.08, 0.002, 0.3, "tri"))
        if R["anim"] == "sleepy":
            n = int(1.5 * SR); x = np.arange(n) / SR
            tr.add(s + 0.5, np.sin(2 * np.pi * np.cumsum(500 - 250 * x / 1.5) / SR) * np.sin(np.pi * x / 1.5) * 0.06)
        if R["anim"] == "love":
            for k in range(4):
                tr.add(s + 0.3 + k * 0.75, kick(0.25)); tr.add(s + 0.48 + k * 0.75, kick(0.18))
        tr.add(s + ACT, ding(0.4)); tr.add(s + ACT + 0.05, pop(0.25))
    tr.add(HOOK + RLEN * len(ROUNDS), chime_up(0.3))
    return tr


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        for ts in sys.argv[3:]:
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sf); frame(c, float(ts))
            sf.write_to_png(f"{sys.argv[1]}_{ts}.png")
    else:
        render(frame, DUR, build_audio(), sys.argv[1])
