"""Read-the-eyes challenge (original take on TikTok's 'eye trend acting challenge'): a cartoon
monster says something with ONLY its eyes; viewer picks A/B/C before the countdown ends.
usage: python3 read_the_eyes.py out.mp4
"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

HOOK, RLEN, ACT, END = 2.2, 6.4, 4.6, 3.6
SKIN, SKIN_D = "#8b5cf6", "#6d28d9"
ROUNDS = [
    dict(opts=["I'm hungry", "HELP ME!", "I'm sleepy"], ans=1, anim="help", why="Darting eyes + worried brows"),
    dict(opts=["I love it!", "I'm scared", "Ugh, SO annoying"], ans=2, anim="roll", why="The classic eye roll"),
    dict(opts=["That's SO cute!", "I'm angry", "Where am I?"], ans=0, anim="cute", why="Happy closed-eye smile"),
    dict(opts=["I'm watching you...", "I'm so happy", "I'm crying"], ans=0, anim="sus", why="Narrow eyes + low brows"),
]
DUR = HOOK + RLEN * len(ROUNDS) + END
EYE_Y, EX, RX, RY = 820, 175, 135, 155


def lerp(a, b, k):
    return a + (b - a) * k


def blink(t, period=2.7, off=0.0):
    ph = (t + off) % period
    return max(0.0, 1 - abs(ph - 0.12) / 0.09) if ph < 0.25 else 0.0


def state(anim, lt, t):
    s = dict(dx=0, dy=0, size=1.0, up=0.08, low=0.0, happy=0, raise_=0, tilt=0)
    if anim == "neutral":
        s["dx"] = 0.6 * math.sin(t * 1.4)
        s["up"] = max(s["up"], blink(t))
    elif anim == "help":
        k = math.sin(lt * 9)
        s.update(dx=0.85 * (1 if k > 0 else -1) * min(1, abs(k) * 3), raise_=1, tilt=1, up=0.0, size=0.85)
    elif anim == "roll":
        p = clamp((lt % 2.3) / 1.3)
        a = math.pi + p * math.pi  # left -> up -> right
        s.update(dx=0.8 * math.cos(a), dy=0.8 * math.sin(a), up=0.38, raise_=-0.3, tilt=-0.2)
        if p >= 1:
            s.update(dx=0.8, dy=0)
    elif anim == "cute":
        s.update(happy=1, low=0.5, up=0.05, raise_=0.6, tilt=0.4, size=1.25,
                 dx=0.15 * math.sin(lt * 2), dy=-0.2)
        s["up"] = max(s["up"], blink(lt, 1.9) * 0.9)
    elif anim == "sus":
        s.update(up=0.42, low=0.3, raise_=-0.6, tilt=-1, dx=math.sin(lt * 1.3), dy=0.05, size=0.9)
    return s


def eye(cr, cx, cy, s, side):
    if s["happy"]:
        # closed happy eyes: thick upside-down U arches + blush + sparkle
        cr.set_source_rgba(*hexc("#1e1b4b")); cr.set_line_width(30); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.save(); cr.translate(cx, cy + 40); cr.scale(1, 1.1)
        cr.arc(0, 0, 95, math.pi * 1.08, math.pi * 1.92); cr.restore(); cr.stroke()
        cr.set_source_rgba(*hexc("#f472b6", 0.75))
        cr.save(); cr.translate(cx + side * 30, cy + 95); cr.scale(80, 36); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc("#fde047")); star(cr, cx + side * 120, cy - 120, 26, 4, 0.35); cr.fill()
        base = cy - RY - 40
        cr.set_source_rgba(*hexc("#1e1b4b")); cr.set_line_width(30)
        cr.move_to(cx + side * 110, base + 15); cr.line_to(cx - side * 100, base - 25); cr.stroke()
        return
    cr.save()
    cr.save(); cr.translate(cx, cy); cr.scale(RX, RY); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.clip_preserve()
    cr.set_source_rgba(*hexc("#fdfdfd")); cr.fill()
    ix, iy = cx + s["dx"] * RX * 0.45, cy + s["dy"] * RY * 0.42
    ir = 66 * s["size"]
    g = cairo.RadialGradient(ix, iy, ir * 0.2, ix, iy, ir)
    g.add_color_stop_rgba(0, *hexc("#7dd3fc")); g.add_color_stop_rgba(1, *hexc("#0369a1"))
    cr.set_source(g); cr.arc(ix, iy, ir, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0.05, 0.05, 0.1, 1); cr.arc(ix, iy, ir * 0.48, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.95); cr.arc(ix - ir * 0.3, iy - ir * 0.35, ir * 0.2, 0, 2 * math.pi); cr.fill()
    cr.arc(ix + ir * 0.25, iy + ir * 0.2, ir * 0.08, 0, 2 * math.pi); cr.fill()
    # upper lid
    cr.set_source_rgba(*hexc(SKIN))
    yt = cy - RY + 2 * RY * s["up"]
    cr.move_to(cx - RX - 5, cy - RY - 5); cr.line_to(cx + RX + 5, cy - RY - 5)
    cr.line_to(cx + RX + 5, yt); cr.curve_to(cx + RX * 0.5, yt + 30, cx - RX * 0.5, yt + 30, cx - RX - 5, yt)
    cr.close_path(); cr.fill()
    if s["up"] > 0.05:
        cr.set_source_rgba(*hexc("#1e1b4b")); cr.set_line_width(7)
        cr.move_to(cx - RX, yt); cr.curve_to(cx - RX * 0.5, yt + 30, cx + RX * 0.5, yt + 30, cx + RX, yt); cr.stroke()
    # lower lid (curves up into a crescent when happy)
    cr.set_source_rgba(*hexc(SKIN))
    yb = cy + RY - 2 * RY * s["low"]
    bulge = -60 * s["happy"] + 15 * (1 - s["happy"])
    cr.move_to(cx - RX - 5, cy + RY + 5); cr.line_to(cx + RX + 5, cy + RY + 5)
    cr.line_to(cx + RX + 5, yb + 40 * s["happy"])
    cr.curve_to(cx + RX * 0.5, yb + bulge, cx - RX * 0.5, yb + bulge, cx - RX - 5, yb + 40 * s["happy"])
    cr.close_path(); cr.fill()
    if s["low"] > 0.05:
        cr.set_source_rgba(*hexc("#1e1b4b")); cr.set_line_width(8)
        cr.move_to(cx + RX + 5, yb + 40 * s["happy"])
        cr.curve_to(cx + RX * 0.5, yb + bulge, cx - RX * 0.5, yb + bulge, cx - RX - 5, yb + 40 * s["happy"]); cr.stroke()
    cr.restore()
    if s["happy"]:
        cr.set_source_rgba(*hexc("#f472b6", 0.7))
        cr.save(); cr.translate(cx + side * 40, cy + RY + 25); cr.scale(70, 32); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.save(); cr.translate(cx, cy); cr.scale(RX, RY); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc("#1e1b4b")); cr.set_line_width(9); cr.stroke()
    # brow
    base = cy - RY - 55 - s["raise_"] * 45
    inner_x, outer_x = cx - side * 105, cx + side * 115
    cr.set_line_width(30); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(outer_x, base + 10); cr.line_to(inner_x, base - s["tilt"] * 40); cr.stroke()


def monster(cr, t, s, scale=1.0):
    cr.save()
    cr.translate(CX, EYE_Y); cr.scale(scale, scale); cr.translate(-CX, -EYE_Y)
    # head: big rounded panel with fuzzy edge and little horns
    for hx in (-1, 1):
        cr.set_source_rgba(*hexc("#fbbf24"))
        cr.move_to(CX + hx * 300, 520); cr.line_to(CX + hx * 380, 400); cr.line_to(CX + hx * 220, 500); cr.close_path(); cr.fill()
    g = cairo.LinearGradient(0, 480, 0, 1180)
    g.add_color_stop_rgba(0, *hexc(SKIN)); g.add_color_stop_rgba(1, *hexc(SKIN_D))
    rrect(cr, CX - 410, 490, 820, 640, 200); cr.set_source(g); cr.fill()
    eye(cr, CX - EX, EYE_Y, s, -1)
    eye(cr, CX + EX, EYE_Y, s, 1)
    cr.restore()


OPT_C = ["#f472b6", "#60a5fa", "#fbbf24"]


def draw_round(cr, t, i, R):
    lt = t - (HOOK + i * RLEN)
    s = state(R["anim"], lt, t)
    monster(cr, t, s, 0.95 + 0.03 * ease_back(clamp(lt / 0.3)))
    rrect(cr, CX - 260, 150, 520, 84, 42); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    text(cr, f"ROUND {i + 1}/4", CX, 192, 50, "#ffffff")
    revealed = lt >= ACT
    text(cr, "What are the eyes saying?" if not revealed else R["why"], CX, 300, 54,
         "#ffd23f" if not revealed else "#ffffff", outline=7, maxw=860)
    rp = clamp((lt - ACT) / 0.35)
    for k, o in enumerate(R["opts"]):
        ap = ease_back((lt - 0.2 - k * 0.12) / 0.35)
        if ap <= 0:
            continue
        y = 1210 + k * 108
        right = k == R["ans"]
        a = 1.0 if (not revealed or right) else 1 - 0.65 * rp
        w = 760 * ap
        rrect(cr, CX - w / 2, y - 44, w, 88, 44)
        col = "#22c55e" if (revealed and right) else "#ffffff"
        cr.set_source_rgba(*hexc(col, 0.95 * a)); cr.fill()
        cr.set_source_rgba(*hexc(OPT_C[k], a)); cr.arc(CX - w / 2 + 44, y, 34, 0, 2 * math.pi); cr.fill()
        text(cr, "ABC"[k], CX - w / 2 + 44, y, 40, "#111111", alpha=a)
        text(cr, o, CX + 30, y, 46, "#111111", alpha=a * clamp(ap), maxw=560)
        if revealed and right:
            cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(9)
            cr.move_to(CX + w / 2 - 70, y); cr.line_to(CX + w / 2 - 52, y + 18); cr.line_to(CX + w / 2 - 22, y - 20); cr.stroke()
    if not revealed and lt > 0.6:
        ct = (lt - 0.6) / (ACT - 0.6)
        countdown_ring(cr, 870, 420, 42, 1 - ct, max(1, 4 - int(ct * 4)))


def frame(cr, t):
    bg_gradient(cr, "#1e1b4b", "#0f172a")
    # soft spotlight
    g = cairo.RadialGradient(CX, 820, 50, CX, 820, 800)
    g.add_color_stop_rgba(0, 0.6, 0.4, 1, 0.25); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.paint()
    brand(cr)
    progress_bar(cr, t / DUR)
    if t < HOOK:
        p = ease_back(t / 0.45)
        s = state("neutral", t, t)
        s["up"] = max(s["up"], blink(t, 1.1, 0.3))
        monster(cr, t, s, 0.9 * p)
        text(cr, "READ THE EYES", CX, 300, 96 * clamp(p), "#ffd23f", outline=10, maxw=880)
        text(cr, "No words. Only eyes.", CX, 1260, 60, "#ffffff", outline=7, alpha=clamp(t / 0.5))
        text(cr, "Can you get 4/4?", CX, 1360, 60, "#4ade80", outline=7, alpha=clamp((t - 0.6) / 0.4))
        return
    i = int((t - HOOK) // RLEN)
    if i < len(ROUNDS):
        draw_round(cr, t, i, ROUNDS[i]); return
    et = t - HOOK - RLEN * len(ROUNDS)
    s = state("cute", et, t)
    monster(cr, t, s, 0.75)
    text(cr, "How many did you read?", CX, 300, 64, "#ffffff", outline=8, maxw=880)
    for k in range(5):
        bx = CX - 340 + k * 170
        rrect(cr, bx - 70, 1200, 140, 120, 28)
        cr.set_source_rgba(*hexc(["#f87171", "#fb923c", "#fbbf24", "#60a5fa", "#4ade80"][k])); cr.fill()
        text(cr, f"{k}/4", bx, 1260, 46, "#111111")
    text(cr, "Comment your score!", CX, 1400, 60, "#ffd23f", outline=7)
    text(cr, "Try it on a friend with YOUR eyes", CX, 1490, 40, "#ffffff", alpha=clamp(et / 0.8), maxw=860)


def build_audio():
    tr = Track(DUR)
    tr.music(bpm=112, vol=0.085, chords=[[220.0, 261.63, 329.63], [174.61, 220.0, 261.63],
                                         [261.63, 329.63, 392.0], [196.0, 246.94, 293.66]])
    tr.add(0, chime_up(0.3))
    for i, R in enumerate(ROUNDS):
        s = HOOK + i * RLEN
        tr.add(s, whoosh(0.4, 0.3))
        for k in range(3):
            tr.add(s + 0.2 + k * 0.12, pop(0.18))
        for k in range(4):
            tr.add(s + 0.6 + k * (ACT - 0.6) / 4, tick(0.28))
        if R["anim"] == "help":
            for k in range(8):
                tr.add(s + 0.17 + k * math.pi / 9, tone(700 + 200 * (k % 2), 0.08, 0.08, 0.002, 0.04))
        if R["anim"] == "roll":
            tr.add(s + 0.1, tone(300, 1.2, 0.0))
            for k in range(2):
                n = int(1.2 * SR); tt = np.arange(n) / SR
                tr.add(s + k * 2.3, np.sin(2 * np.pi * np.cumsum(250 + 400 * tt / 1.2) / SR) * np.exp(-tt * 2) * 0.08)
        tr.add(s + ACT, ding(0.4))
    tr.add(HOOK + RLEN * len(ROUNDS), chime_up(0.3))
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[1])
