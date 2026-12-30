"""Read the Eyes #3 — Night Owl edition (New Year's Eve). An owl hides behind a huge knitted scarf
and talks with ONLY its eyes; pick A/B/C before the ring runs out, then the scarf drops AND the
cause appears (firework, clock, cookie thief, midnight sky). No title card: round 1 is live on frame 0.
Look: moonlit teal winter sky, big moon, bare branch with warm fairy lights, red-and-cream striped
scarf, parchment answer cards, Gelasio serif.
usage: python3 read_the_eyes3.py out.mp4 | python3 read_the_eyes3.py prefix still t ..."""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import pointlib
pointlib.FONT = "Gelasio"
from pointlib import *

RLEN, ACT, END = 5.4, 3.6, 1.6
FE, FE_D, FACE = "#8a6a52", "#5e4636", "#e9d6b8"
LINE = "#2a1c14"
ROUNDS = [
    dict(opts=["I'm so bored", "WHAT WAS THAT?!", "I'm hungry"], ans=1, anim="shock", why="A firework went off!"),
    dict(opts=["So... sleepy...", "I'm SO excited", "I'm angry"], ans=0, anim="sleepy", why="Up way past bedtime"),
    dict(opts=["I love you", "Did YOU take my cookie?", "I'm cold"], ans=1, anim="sus", why="Side-eye: the cookie thief!"),
    dict(opts=["I'm scared", "I want to sleep", "This is AMAZING!"], ans=2, anim="stars", why="Star eyes: MIDNIGHT!"),
]
DUR = RLEN * len(ROUNDS) + END
EYE_Y, EX, RX, RY = 770, 175, 132, 136


def blink(t, period=2.6, off=0.0):
    ph = (t + off) % period
    return max(0.0, 1 - abs(ph - 0.12) / 0.09) if ph < 0.25 else 0.0


def state(anim, lt, t):
    s = dict(dx=0, dy=0, size=1.0, up=0.06, low=0.0, raise_=0, tilt=0, star=0, mouth="smile")
    if anim == "neutral":
        s["dx"] = 0.5 * math.sin(t * 1.4); s["up"] = max(s["up"], blink(t))
    elif anim == "shock":
        k = clamp((lt - 0.15) / 0.15)
        pulse = 1 + 0.08 * math.sin(lt * 18) * k
        s.update(up=0.06 * (1 - k), raise_=1.3 * k, tilt=0.5 * k, size=1 - 0.58 * k * pulse,
                 dx=0.06 * math.sin(lt * 40) * k, mouth="O")
    elif anim == "sleepy":
        droop = 0.55 + 0.2 * math.sin(lt * 1.6)
        if (lt % 2.6) > 1.8: droop = min(0.97, droop + 0.4)
        s.update(up=droop, low=0.1, raise_=-0.2, tilt=-0.4, dy=0.35, size=0.95, mouth="yawn")
    elif anim == "sus":
        side = 0.9 if (lt % 2.0) < 1.2 else -0.9
        s.update(up=0.45, low=0.3, raise_=-0.7, tilt=-1.0, dx=side, dy=0.1, size=0.85, mouth="flat")
    elif anim == "stars":
        s.update(star=1, up=0.0, raise_=0.9, tilt=0.6, size=1.0 + 0.12 * math.sin(lt * 9), dy=-0.15, mouth="grin")
    return s


def eye(cr, cx, cy, s, side):
    cr.save()
    cr.save(); cr.translate(cx, cy); cr.scale(RX, RY); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.clip_preserve()
    g = cairo.RadialGradient(cx, cy, 10, cx, cy, RX)
    g.add_color_stop_rgba(0, *hexc("#ffd24a")); g.add_color_stop_rgba(1, *hexc("#f08a1c"))
    cr.set_source(g); cr.fill()
    ix, iy = cx + s["dx"] * RX * 0.42, cy + s["dy"] * RY * 0.4
    if s["star"]:
        cr.set_source_rgba(1, 1, 1, 1); star(cr, ix, iy, 78 * s["size"], 5, 0.45); cr.fill()
        cr.set_source_rgba(*hexc(LINE)); cr.set_line_width(5); star(cr, ix, iy, 78 * s["size"], 5, 0.45); cr.stroke()
    else:
        ir = 70 * s["size"]
        cr.set_source_rgba(0.05, 0.03, 0.02, 1); cr.arc(ix, iy, ir, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.95); cr.arc(ix - ir * 0.32, iy - ir * 0.36, max(6, ir * 0.24), 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.6); cr.arc(ix + ir * 0.3, iy + ir * 0.3, max(3, ir * 0.1), 0, 2 * math.pi); cr.fill()
    # lids
    cr.set_source_rgba(*hexc(FE))
    yt = cy - RY + 2 * RY * s["up"]
    cr.move_to(cx - RX - 5, cy - RY - 5); cr.line_to(cx + RX + 5, cy - RY - 5)
    cr.line_to(cx + RX + 5, yt); cr.curve_to(cx + RX * 0.5, yt + 30, cx - RX * 0.5, yt + 30, cx - RX - 5, yt)
    cr.close_path(); cr.fill()
    if s["up"] > 0.05:
        cr.set_source_rgba(*hexc(LINE)); cr.set_line_width(7)
        cr.move_to(cx - RX, yt); cr.curve_to(cx - RX * 0.5, yt + 30, cx + RX * 0.5, yt + 30, cx + RX, yt); cr.stroke()
    cr.set_source_rgba(*hexc(FE))
    yb = cy + RY - 2 * RY * s["low"]
    cr.move_to(cx - RX - 5, cy + RY + 5); cr.line_to(cx + RX + 5, cy + RY + 5)
    cr.line_to(cx + RX + 5, yb); cr.curve_to(cx + RX * 0.5, yb + 15, cx - RX * 0.5, yb + 15, cx - RX - 5, yb)
    cr.close_path(); cr.fill()
    cr.restore()
    cr.save(); cr.translate(cx, cy); cr.scale(RX, RY); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc(LINE)); cr.set_line_width(10); cr.stroke()
    # feather brow
    base = cy - RY - 50 - s["raise_"] * 40
    inner_x, outer_x = cx - side * 105, cx + side * 125
    cr.set_source_rgba(*hexc(FE_D)); cr.set_line_width(30); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(outer_x, base + 18); cr.line_to(inner_x, base - s["tilt"] * 40); cr.stroke()


def owl(cr, t, s, scale=1.0, drop=0.0):
    cr.save()
    cr.translate(CX, EYE_Y); cr.scale(scale, scale); cr.translate(-CX, -EYE_Y)
    # body
    g = cairo.LinearGradient(0, 480, 0, 1250)
    g.add_color_stop_rgba(0, *hexc(FE)); g.add_color_stop_rgba(1, *hexc(FE_D))
    cr.save(); cr.translate(CX, 900); cr.scale(1.0, 1.08); cr.arc(0, 0, 400, 0, 2 * math.pi); cr.restore()
    cr.set_source(g); cr.fill()
    # ear tufts
    for sx in (-1, 1):
        cr.move_to(CX + sx * 230, 560); cr.line_to(CX + sx * 360, 400); cr.line_to(CX + sx * 330, 600); cr.close_path()
        cr.set_source_rgba(*hexc(FE_D)); cr.fill()
    # face discs
    for sx in (-1, 1):
        cr.set_source_rgba(*hexc(FACE)); cr.arc(CX + sx * EX, EYE_Y, 175, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc("#cdb592")); cr.set_line_width(6)
        for k in range(10):
            a = k * 2 * math.pi / 10
            cr.move_to(CX + sx * EX + 150 * math.cos(a), EYE_Y + 150 * math.sin(a))
            cr.line_to(CX + sx * EX + 172 * math.cos(a), EYE_Y + 172 * math.sin(a)); cr.stroke()
    # beak + mouth (seen when the scarf drops)
    by = 960
    cr.set_source_rgba(*hexc("#f2a33a"))
    m = s["mouth"]
    if m in ("O", "yawn"):
        op = 60 if m == "O" else 46
        cr.move_to(CX - 48, by - 30); cr.line_to(CX + 48, by - 30); cr.line_to(CX, by + 10); cr.close_path(); cr.fill()
        cr.set_source_rgba(*hexc("#7a1f2b")); cr.save(); cr.translate(CX, by + 10 + op / 2); cr.scale(1.0 if m == "O" else 1.5, 1)
        cr.arc(0, 0, op / 2 + 6, 0, 2 * math.pi); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc("#f2a33a")); cr.move_to(CX - 40, by + 20 + op); cr.line_to(CX + 40, by + 20 + op); cr.line_to(CX, by + 50 + op); cr.close_path(); cr.fill()
    else:
        cr.move_to(CX - 50, by - 30); cr.line_to(CX + 50, by - 30); cr.line_to(CX, by + 50); cr.close_path(); cr.fill()
        cr.set_source_rgba(*hexc(LINE)); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        if m == "grin":
            cr.arc(CX, by + 20, 110, 0.3, math.pi - 0.3); cr.stroke()
        elif m == "flat":
            cr.move_to(CX - 110, by + 90); cr.line_to(CX + 100, by + 80); cr.stroke()
    eye(cr, CX - EX, EYE_Y, s, -1)
    eye(cr, CX + EX, EYE_Y, s, 1)
    # scarf (striped), drops on reveal
    sy = 905 + 300 * ease_out(drop)
    cr.save(); cr.rectangle(0, sy - 20, W, max(0, 1165 - (sy - 20))); cr.clip()
    rrect(cr, CX - 420, sy, 840, 190, 90); cr.clip()
    for k in range(-2, 16):
        x0 = CX - 440 + k * 70
        cr.set_source_rgba(*hexc("#c8283a" if k % 2 else "#f5ecd8"))
        cr.move_to(x0, sy); cr.line_to(x0 + 70, sy); cr.line_to(x0 + 30, sy + 200); cr.line_to(x0 - 40, sy + 200); cr.close_path(); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12)
    for k in range(5):
        cr.rectangle(CX - 420, sy + 20 + k * 36, 840, 6); cr.fill()
    cr.restore()
    # party hat
    cr.save(); cr.translate(CX + 120, 470); cr.rotate(0.25)
    cr.move_to(-70, 40); cr.line_to(70, 40); cr.line_to(0, -170); cr.close_path()
    cr.set_source_rgba(*hexc("#3fb6a8")); cr.fill_preserve(); cr.clip()
    cr.set_source_rgba(*hexc("#ffd24a"))
    for k in range(4):
        cr.rectangle(-80, -150 + k * 50, 160, 16); cr.fill()
    cr.reset_clip()
    cr.set_source_rgba(*hexc("#ff6fb5")); cr.arc(0, -172, 22, 0, 2 * math.pi); cr.fill()
    cr.restore()
    cr.restore()


def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    bg_gradient(cr, "#0b2f3f", "#134e5e")
    gl = cairo.RadialGradient(150, 560, 40, 150, 560, 330)
    gl.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.35); gl.add_color_stop_rgba(1, 1, 0.97, 0.85, 0)
    cr.set_source(gl); cr.paint()
    cr.set_source_rgba(*hexc("#fff4d6")); cr.arc(150, 560, 120, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0.85, 0.8, 0.65, 0.4)
    for x, y, r in ((120, 530, 22), (190, 590, 14), (130, 605, 10)):
        cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    rng = np.random.RandomState(21)
    for _ in range(70):
        cr.set_source_rgba(1, 1, 1, 0.2 + 0.5 * rng.rand()); cr.arc(rng.rand() * W, rng.rand() * 1100, 1 + 2 * rng.rand(), 0, 2 * math.pi); cr.fill()
    # snowy hills
    cr.set_source_rgba(*hexc("#d9eef2")); cr.move_to(0, 1560)
    cr.curve_to(300, 1480, 700, 1620, W, 1500); cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.fill()
    return s


BG = make_bg()
LIGHTS = [(x, 1205 + 30 * math.sin(x / 120)) for x in range(-20, 1100, 70)]


def branch(cr, t):
    cr.set_source_rgba(*hexc("#3b2618")); cr.set_line_width(46); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(-40, 1190); cr.curve_to(300, 1160, 700, 1230, 1120, 1170); cr.stroke()
    cr.set_source_rgba(*hexc("#eef8fa")); cr.set_line_width(14)
    cr.move_to(-40, 1170); cr.curve_to(300, 1140, 700, 1210, 1120, 1150); cr.stroke()
    for k, (x, y) in enumerate(LIGHTS):
        on = 0.6 + 0.4 * math.sin(t * 3 + k)
        col = ["#ffd24a", "#ff6fb5", "#7fe3ff", "#9cff8a"][k % 4]
        gl = cairo.RadialGradient(x, y + 22, 2, x, y + 22, 34)
        gl.add_color_stop_rgba(0, *hexc(col, 0.6 * on)); gl.add_color_stop_rgba(1, *hexc(col, 0))
        cr.set_source(gl); cr.arc(x, y + 22, 34, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc(col)); cr.arc(x, y + 22, 10, 0, 2 * math.pi); cr.fill()


def firework(cr, x, y, p, col, n=22, r=230):
    if p <= 0 or p > 1:
        return
    rr = r * ease_out(p)
    for k in range(n):
        a = k * 2 * math.pi / n
        px, py = x + rr * math.cos(a), y + rr * math.sin(a) + 50 * p * p
        cr.set_source_rgba(*hexc(col, (1 - p) ** 1.1)); cr.arc(px, py, 10 * (1 - p) + 3, 0, 2 * math.pi); cr.fill()


def cause(cr, i, rp, lt):
    """What made the owl feel that way, shown on reveal."""
    if i == 0:
        firework(cr, 230, 420, (lt - ACT) / 1.4, "#ff6fb5"); firework(cr, 760, 520, (lt - ACT - 0.2) / 1.4, "#ffd24a")
        pass
    elif i == 1:
        a = ease_back(rp)
        cr.save(); cr.translate(160, 470); cr.scale(0.8 * a, 0.8 * a)
        cr.set_source_rgba(*hexc("#fff4d6")); cr.arc(0, 0, 95, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc(LINE)); cr.set_line_width(8); cr.arc(0, 0, 95, 0, 2 * math.pi); cr.stroke()
        for k in range(12):
            an = k * math.pi / 6
            cr.move_to(78 * math.cos(an), 78 * math.sin(an)); cr.line_to(88 * math.cos(an), 88 * math.sin(an)); cr.stroke()
        cr.set_line_width(10); cr.move_to(0, 0); cr.line_to(0, -70); cr.stroke()
        cr.move_to(0, 0); cr.line_to(-14, -46); cr.stroke()
        cr.restore()
        text(cr, "11:58 pm", 160, 570, 44, "#ffffff", outline=6, outline_color="#0b2f3f", alpha=rp)
    elif i == 2:
        x = 1000 - 620 * clamp((lt - ACT) / 1.6)
        y = 1135
        cr.set_source_rgba(*hexc("#9aa3ad")); cr.save(); cr.translate(x, y); cr.scale(1.5, 1); cr.arc(0, 0, 34, 0, 2 * math.pi); cr.restore(); cr.fill()
        cr.arc(x - 44, y - 8, 22, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc("#f2b8c6")); cr.arc(x - 44, y - 32, 12, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(0, 0, 0, 1); cr.arc(x - 56, y - 10, 4, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc("#9aa3ad")); cr.set_line_width(5); cr.move_to(x + 50, y); cr.curve_to(x + 90, y - 30, x + 110, y + 20, x + 130, y - 10); cr.stroke()
        cr.set_source_rgba(*hexc("#c98a4b")); cr.arc(x - 78, y - 6, 26, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc("#4a2a14"))
        for dx, dy in ((-8, -10), (6, 4), (-4, 10)):
            cr.arc(x - 78 + dx, y - 6 + dy, 4, 0, 2 * math.pi); cr.fill()
    else:
        for k, (fx, fy, col) in enumerate(((200, 380, "#ffd24a"), (800, 450, "#7fe3ff"), (500, 260, "#ff6fb5"), (330, 600, "#9cff8a"))):
            firework(cr, fx, fy, (lt - ACT - k * 0.15) / 1.3, col, 26, 200)


def card(cr, x, y, w, h, a, col):
    rrect(cr, x, y, w, h, 24); cr.set_source_rgba(*hexc(col, a)); cr.fill()
    rrect(cr, x, y, w, h, 24); cr.set_source_rgba(*hexc(LINE, 0.35 * a)); cr.set_line_width(4); cr.stroke()


def frame(cr, t):
    cr.set_source_surface(BG, 0, 0); cr.paint()
    snowfall(cr, t, 40, 9, 0.45)
    progress_bar(cr, t / DUR, "#ffd24a")
    text(cr, "POIŃT", 60, 130, 32, "#ffffff", align="left", alpha=0.8)
    i = int(t // RLEN)
    if i >= len(ROUNDS):
        et = t - RLEN * len(ROUNDS)
        s = state("stars", et + 2, t)
        firework(cr, 250, 420, (et + 0.7) / 1.4, "#ffd24a"); firework(cr, 780, 380, (et + 0.4) / 1.4, "#ff6fb5")
        branch(cr, t)
        owl(cr, t, s, 0.78, drop=1)
        text(cr, "How many did you read?", CX, 300, 64, "#ffffff", outline=8, outline_color="#0b2f3f", maxw=880)
        for k in range(5):
            bx = CX - 340 + k * 170
            rrect(cr, bx - 70, 1250, 140, 110, 26)
            cr.set_source_rgba(*hexc(["#c8283a", "#f08a1c", "#f5ecd8", "#9cff8a", "#3fb6a8"][k])); cr.fill()
            text(cr, f"{k}/4", bx, 1305, 46, LINE)
        text(cr, "Comment your score!", CX, 1440, 58, "#ffd24a", outline=7, outline_color="#0b2f3f")
        return
    R = ROUNDS[i]
    lt = t - i * RLEN
    s = state(R["anim"], lt, t)
    revealed = lt >= ACT
    rp = clamp((lt - ACT) / 0.35)
    if revealed and i in (0, 3):
        cause(cr, i, rp, lt)
    branch(cr, t)
    bob = 0 if i == 0 and lt < 0.01 else 0.03 * ease_back(clamp(lt / 0.3))
    owl(cr, t, s, 0.92 + bob, drop=rp if revealed else 0)
    if revealed and i in (1, 2):
        cause(cr, i, rp, lt)
    if revealed and i == 0:
        text(cr, "BOOM!", 790, 470, 96 * ease_back(rp), "#ffffff", outline=9, outline_color="#c8283a")
    # header
    rrect(cr, CX - 210, 150, 420, 76, 38); cr.set_source_rgba(*hexc("#c8283a")); cr.fill()
    text(cr, f"ROUND {i + 1} of 4", CX, 188, 44, "#fff4d6")
    for k in range(4):
        cr.set_source_rgba(*hexc("#ffd24a" if k <= i else "#ffffff", 1 if k <= i else 0.3))
        cr.arc(CX - 60 + k * 40, 252, 10, 0, 2 * math.pi); cr.fill()
    q = "Only the eyes. What's he saying?" if not revealed else R["why"]
    text(cr, q, CX, 320, 54, "#ffd24a" if not revealed else "#ffffff", outline=7, outline_color="#0b2f3f", maxw=860)
    for k, o in enumerate(R["opts"]):
        ap = 1.0 if i == 0 else ease_back((lt - 0.1 - k * 0.1) / 0.3)
        if ap <= 0:
            continue
        y = 1290 + k * 100
        right = k == R["ans"]
        a = 1.0 if (not revealed or right) else 1 - 0.65 * rp
        w = 800 * clamp(ap, 0, 1.1)
        col = "#4ade80" if (revealed and right) else "#f5ecd8"
        card(cr, CX - 400, y - 42, w, 84, 0.97 * a, col)
        text(cr, "ABC"[k], CX - 345, y, 44, ["#c8283a", "#f08a1c", "#3fb6a8"][k], alpha=a)
        text(cr, o, CX + 30, y, 44, LINE, alpha=a * clamp(ap), maxw=600)
        if revealed and right:
            cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(9)
            cr.move_to(CX + 320, y); cr.line_to(CX + 338, y + 18); cr.line_to(CX + 368, y - 20); cr.stroke()
    if not revealed:
        ct = lt / ACT
        countdown_ring(cr, 860, 450, 44, 1 - ct, max(1, 3 - int(ct * 3)), "#ffd24a")


def hoot(vol=0.12):
    n = int(0.45 * SR); x = np.arange(n) / SR
    f = 420 - 80 * x / 0.45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / 0.45) ** 2 * vol


def build_audio():
    tr = Track(DUR)
    tr.music(bpm=100, vol=0.075, drums=True, chords=[[220.0, 277.18, 329.63], [185.0, 220.0, 277.18],
                                                      [146.83, 185.0, 220.0], [164.81, 207.65, 246.94]])
    for i, R in enumerate(ROUNDS):
        s = i * RLEN
        tr.add(s + 0.05, hoot(0.14)); tr.add(s + 0.55, hoot(0.1))
        if i:
            tr.add(s, whoosh(0.35, 0.25))
            for k in range(3):
                tr.add(s + 0.1 + k * 0.1, pop(0.16))
        for k in range(3):
            tr.add(s + k * ACT / 3, tick(0.26))
        if R["anim"] == "shock":
            tr.add(s + 0.15, tone(1500, 0.4, 0.07, 0.002, 0.25, "tri"))
        if R["anim"] == "sleepy":
            n = int(1.4 * SR); x = np.arange(n) / SR
            tr.add(s + 0.4, np.sin(2 * np.pi * np.cumsum(480 - 230 * x / 1.4) / SR) * np.sin(np.pi * x / 1.4) * 0.06)
        if R["anim"] == "stars":
            tr.add(s + 0.1, chime_up(0.15))
        r = s + ACT
        tr.add(r, ding(0.35)); tr.add(r, whoosh(0.3, 0.2))
        if i == 0:
            tr.add(r, kick(0.8)); tr.add(r, noise(0.5, 0.3, 0.2, hp=False))
        if i == 1:
            for k in range(3):
                tr.add(r + 0.2 + k * 0.33, tick(0.2))
        if i == 2:
            for k in range(8):
                tr.add(r + 0.1 + k * 0.12, tone(2400 + 200 * (k % 2), 0.05, 0.05, 0.002, 0.03, "sine"))
        if i == 3:
            rng = np.random.RandomState(5)
            for k in range(4):
                tr.add(r + k * 0.15, kick(0.5)); tr.add(r + k * 0.15, noise(0.3, 0.15, 0.15, hp=False))
            for k in range(30):
                tr.add(r + 0.2 + rng.rand() * 1.5, noise(0.02, 0.1 * rng.rand(), 0.008))
    tr.add(RLEN * len(ROUNDS), chime_up(0.28))
    return tr


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        for ts in sys.argv[3:]:
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sf); frame(c, float(ts))
            sf.write_to_png(f"{sys.argv[1]}_{ts}.png")
    else:
        render(frame, DUR, build_audio(), sys.argv[1])
