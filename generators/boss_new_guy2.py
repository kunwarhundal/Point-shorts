"""Boss vs New Guy — North Pole edition, Day 2: "New Guy drives the sleigh".
Same two elves as Day 1 (imports their drawing code from boss_new_guy.py) on a new set:
indigo night sky, teal aurora, moonlit snowy rooftops. Gags: rocket "gas" button, upside-down
shortcut, trick-shot present down a chimney, snowbank landing, wholesome THANK YOU window.
usage: python3 boss_new_guy2.py OUTDIR [still t ...]"""
import os, sys, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
import boss_new_guy as BN
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 33.0
INK = BN.INK
TITLE, BUB = BN.TITLE, BN.BUB
text = BN.text

LINES = [
    ("B", "Rule one: GENTLE on the gas.", 2.3, 4.3),
    ("N", "Gentle. Got it!", 4.4, 5.6),
    ("B", "Why are we UPSIDE DOWN?!", 8.0, 10.0),
    ("N", "It's a shortcut!", 10.0, 11.3),
    ("B", "Deliver ONE present. Down that chimney.", 11.4, 13.5),
    ("N", "Easy!", 13.5, 14.3),
    ("B", "...Did you PLAN that?", 17.4, 18.9),
    ("N", "Totally.", 18.9, 19.9),
    ("B", "Now LAND. Slowly.", 20.0, 21.5),
    ("N", "Define slowly?", 21.5, 22.6),
    ("B", "...Not bad, kid.", 26.8, 28.5),
    ("N", "YESSS!", 28.5, 29.5),
]
BN.LINES = LINES   # speaking() in BN reads this


# ---------------------------------------------------------------- set pieces
def make_sky():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.05, 0.04, 0.20); g.add_color_stop_rgb(0.55, 0.16, 0.10, 0.38); g.add_color_stop_rgb(1, 0.33, 0.20, 0.48)
    cr.set_source(g); cr.paint()
    for k, (yc, col) in enumerate(((520, (0.2, 0.95, 0.75)), (640, (0.35, 0.8, 1.0)), (430, (0.6, 1.0, 0.6)))):
        for j in range(26):
            cr.set_source_rgba(*col, 0.05)
            cr.move_to(0, yc + j * 6)
            for x in range(0, W + 40, 40):
                cr.line_to(x, yc + j * 6 + 70 * math.sin(x / 210 + k * 2) + 30 * math.sin(x / 90 + k))
            cr.line_to(W, yc + 220); cr.line_to(0, yc + 220); cr.close_path(); cr.fill()
    rng = random.Random(5)
    for _ in range(170):
        x, y, r = rng.uniform(0, W), rng.uniform(0, 1250), rng.uniform(1, 3.2)
        cr.set_source_rgba(1, 1, 0.9, rng.uniform(0.4, 1)); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    # moon
    g = cairo.RadialGradient(800, 760, 60, 800, 760, 260)
    g.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.35); g.add_color_stop_rgba(1, 1, 0.97, 0.8, 0)
    cr.set_source(g); cr.arc(800, 760, 260, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(1, 0.96, 0.82); cr.arc(800, 760, 95, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0.85, 0.8, 0.65, 0.5)
    for (dx, dy, r) in ((-30, -20, 18), (25, 30, 12), (35, -35, 9)):
        cr.arc(800 + dx, 760 + dy, r, 0, 2 * math.pi); cr.fill()
    return s


SKY = make_sky()
HOUSES = [(-40, 260, 300, 0), (250, 240, 360, 1), (520, 300, 280, 0), (840, 260, 330, 1), (1130, 280, 300, 0), (1420, 250, 360, 1)]
CHIMNEY_HOUSE = 2   # house index with the delivery chimney


def house(cr, x, w, h, kind, base, lit=1.0, chimney=False):
    top = base - h
    cr.set_source_rgb(0.12, 0.09, 0.22); cr.rectangle(x, top + 90, w, h - 90); cr.fill()
    cr.move_to(x - 25, top + 95); cr.line_to(x + w / 2, top - 10 if kind else top + 20); cr.line_to(x + w + 25, top + 95); cr.close_path()
    cr.set_source_rgb(0.18, 0.12, 0.30); cr.fill()
    # snow on roof
    cr.set_source_rgb(0.93, 0.95, 1.0)
    cr.move_to(x - 30, top + 98); cr.line_to(x + w / 2, (top - 10 if kind else top + 20) - 14); cr.line_to(x + w + 30, top + 98)
    cr.curve_to(x + w * 0.7, top + 80, x + w * 0.3, top + 110, x - 30, top + 98); cr.fill()
    if chimney:
        cx = x + w * 0.72
        cr.set_source_rgb(0.62, 0.25, 0.22); cr.rectangle(cx - 34, top - 20, 68, 90); cr.fill()
        cr.set_source_rgb(0.93, 0.95, 1.0); P.rrect(cr, cx - 44, top - 34, 88, 22, 10); cr.fill()
    for i in range(2):
        wx = x + w * (0.22 + 0.4 * i)
        cr.set_source_rgba(1, 0.82, 0.4, 0.9 * lit); P.rrect(cr, wx, top + 150, 64, 76, 6); cr.fill()
        cr.set_source_rgba(0.12, 0.09, 0.22, 1); cr.rectangle(wx + 29, top + 150, 6, 76); cr.fill()


def rooftops(cr, off, base=1560, chim=True):
    for i, (x, w, h, kind) in enumerate(HOUSES):
        xx = (x - off) % 1700 - 200
        house(cr, xx, w, h, kind, base, chimney=chim and i == CHIMNEY_HOUSE)
    cr.set_source_rgb(0.9, 0.93, 1.0); cr.rectangle(0, base, W, H - base); cr.fill()


def chimney_pos(off, base=1560):
    x, w, h, kind = HOUSES[CHIMNEY_HOUSE]
    xx = (x - off) % 1700 - 200
    return xx + w * 0.72, base - h - 34


def sleigh(cr, sx, sy, rot, t, boost=0.0, hat_off=0.0, soft=0.0, button=False, press=0.0, show_chars=True):
    cr.save(); cr.translate(sx, sy); cr.rotate(rot); cr.scale(1.2, 1.2)
    # rocket booster at the back (right side, sleigh faces left)
    cr.set_source_rgb(0.55, 0.58, 0.65); P.rrect(cr, 210, -150, 120, 60, 26); cr.fill()
    cr.set_source_rgb(0.35, 0.37, 0.45); cr.rectangle(320, -142, 18, 44); cr.fill()
    if boost > 0:
        for k in range(5):
            L = (120 + 90 * k) * boost * (0.8 + 0.2 * math.sin(t * 60 + k))
            col = [(1, 0.95, 0.6), (1, 0.75, 0.25), (1, 0.45, 0.2), (0.95, 0.3, 0.3), (0.6, 0.3, 0.5)][k]
            cr.set_source_rgba(*col, 0.85 - 0.12 * k)
            cr.move_to(338, -150 - 6 * k); cr.line_to(338 + L, -120); cr.line_to(338, -90 + 6 * k); cr.close_path(); cr.fill()
    if show_chars:
        cr.save(); cr.translate(150, -120); cr.scale(0.5, 0.5); cr.translate(-BN.BX, -BN.FLOOR)
        BN.draw_boss(cr, t, hat_off, soft); cr.restore()
        cr.save(); cr.translate(-120, -110); cr.scale(0.5, 0.5); cr.translate(-BN.NX, -BN.FLOOR)
        BN.draw_new(cr, t, BN.NX, nervous=1.0 - soft); cr.restore()
    # body
    cr.set_source_rgb(0.86, 0.18, 0.22)
    cr.move_to(-300, -40); cr.curve_to(-330, -150, -250, -230, -190, -200); cr.line_to(-170, -150)
    cr.line_to(260, -150); cr.curve_to(300, -150, 300, -40, 250, -40); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.98, 0.78, 0.25); cr.set_line_width(12)
    cr.move_to(-170, -150); cr.line_to(260, -150); cr.stroke()
    cr.set_line_width(8); cr.move_to(-280, -70); cr.curve_to(-100, -90, 100, -90, 250, -70); cr.stroke()
    # runners
    cr.set_source_rgb(0.98, 0.78, 0.25); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for x in (-180, 160):
        cr.move_to(x, -40); cr.line_to(x, 0); cr.stroke()
    cr.move_to(-330, -20); cr.curve_to(-370, 0, -350, 20, -300, 10); cr.line_to(280, 10); cr.stroke()
    # gas button on a stick in front of New Guy
    if button:
        cr.set_source_rgb(0.3, 0.3, 0.35); cr.set_line_width(10); cr.move_to(-230, -150); cr.line_to(-250, -235); cr.stroke()
        cr.set_source_rgb(0.95, 0.15, 0.15); cr.save(); cr.translate(-252, -250 + 8 * press); cr.scale(1, 0.6 - 0.25 * press)
        cr.arc(0, 0, 34, 0, 2 * math.pi); cr.restore(); cr.fill()
        cr.set_source_rgb(1, 1, 1); cr.rectangle(-286, -238, 68, 12); cr.fill()
    cr.restore()


def bubble(cr, who, s, t, t0, t1, tip):
    a = P.clamp((t - t0) / 0.15) * P.clamp((t1 - t) / 0.15)
    if a <= 0:
        return
    sc = 0.85 + 0.15 * P.ease_back(P.clamp((t - t0) / 0.25))
    cy = 400 if who == "B" else 470
    cr.save(); cr.translate(500, cy); cr.scale(sc, sc); cr.translate(-500, -cy)
    cr.select_font_face(BUB, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    lines = BN._wrap(cr, s, 62, 720)
    hh = 86 * len(lines) + 60
    col = (1, 1, 1) if who == "N" else (1, 0.96, 0.82)
    P.rrect(cr, 100, cy - hh / 2, 800, hh, 50)
    cr.set_source_rgba(*col, a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.set_line_width(6); cr.stroke()
    tx = min(820, max(180, tip[0])); ty = max(cy + hh / 2 + 40, min(tip[1], cy + hh / 2 + 260))
    cr.move_to(tx - 40, cy + hh / 2 - 4); cr.line_to(tx, ty); cr.line_to(tx + 40, cy + hh / 2 - 4)
    cr.set_source_rgba(*col, a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.stroke()
    cr.set_source_rgba(*col, a); cr.rectangle(tx - 36, cy + hh / 2 - 12, 72, 10); cr.fill()
    for i, ln in enumerate(lines):
        text(cr, ln, 500, cy + (i - (len(lines) - 1) / 2) * 86, 62, INK, a, maxw=720)
    tag = "BOSS" if who == "B" else "NEW GUY"
    P.rrect(cr, 130, cy - hh / 2 - 26, 180, 50, 25)
    cr.set_source_rgba(*((0.10, 0.42, 0.30) if who == "B" else (0.90, 0.30, 0.30)), a); cr.fill()
    text(cr, tag, 220, cy - hh / 2 - 1, 28, (1, 1, 1), a, fam=TITLE, maxw=160)
    cr.restore()


def gift(cr, x, y, rot, s=0.55):
    cr.save(); cr.translate(x, y); cr.rotate(rot); BN.draw_gift(cr, 0, 0, s); cr.restore()


# ---------------------------------------------------------------- choreography
def sleigh_state(t):
    """returns sx, sy, rot, boost, background scroll offset"""
    if t < 5.6:
        return 520, 1150, 0.0, 0.0, 0.0
    if t < 6.6:   # blast off up-left
        u = (t - 5.6) / 1.0
        return 520 - 900 * u ** 2, 1150 - 1100 * u ** 2, -0.35 * u, 1.0, 0.0
    off = (t - 6.6) * 520
    if t < 8.0:   # swoop in from right, start loop
        u = (t - 6.6) / 1.4
        return 1400 - 900 * P.ease_out(u), 900 - 120 * math.sin(u * math.pi), -0.1, 0.8, off
    if t < 11.3:  # upside down cruising, then flip back
        flip = math.pi if t < 10.6 else math.pi * (1 - P.ease_out((t - 10.6) / 0.7))
        return 500, 960 + 20 * math.sin(t * 3), flip, 0.5, off
    if t < 20.0:
        return 470, 900 + 20 * math.sin(t * 3), 0.05 * math.sin(t * 2), 0.4, off
    if t < 22.6:
        return 470 + (t - 20) * 30, 900 + 20 * math.sin(t * 3), 0.0, 0.4, off
    if t < 23.4:   # nosedive into snowbank
        u = (t - 22.6) / 0.8
        return 548 - 40 * u, 900 + 470 * u ** 2, 0.55 * u, 1.0, off
    return 508, 1370, 0.55, 0.0, (23.4 - 6.6) * 520


GIFT_T0, GIFT_T1 = 14.3, 17.2


def gift_path(t, off_fn):
    """trick shot: misses, boings off two roofs, drops into the chimney."""
    u = t - GIFT_T0
    cx, cy = chimney_pos(off_fn(GIFT_T1))
    keys = [(0.0, 400, 840), (0.9, 980, 1180), (1.6, 760, 1230), (2.3, cx, cy - 30), (2.9, cx, cy + 60)]
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if a[0] <= u < b[0]:
            k = (u - a[0]) / (b[0] - a[0])
            x = a[1] + (b[1] - a[1]) * k
            arc = 260 if i < 3 else 0
            y = a[2] + (b[2] - a[2]) * k - arc * math.sin(math.pi * k)
            return x, y, u * 9
    return None


confetti = []
crng = random.Random(11)
snow = []


def frame(cr, fi):
    global confetti, snow
    t = fi / FPS
    sx, sy, rot, boost, off = sleigh_state(t)
    shake = 0
    if 5.6 <= t < 6.0: shake = 14 * (6.0 - t) / 0.4
    if 23.4 <= t < 24.0: shake = 22 * (24.0 - t) / 0.6
    cr.save()
    if shake:
        cr.translate(shake * math.sin(fi * 2.3), shake * math.cos(fi * 3.1))
    cr.save(); cr.translate(0, -((off * 0.05) % 30)); cr.set_source_surface(SKY, 0, 0); cr.paint(); cr.restore()
    rooftops(cr, off)
    # snowbank (landing) at the end
    landed = t >= 23.4
    hat_off = P.clamp((t - 5.75) / 0.9)
    soft = P.clamp((t - 25.4) / 0.8)
    if not landed:
        sleigh(cr, sx, sy, rot, t, boost, hat_off, soft, button=t < 6.6, press=P.clamp((t - 5.45) / 0.15),
               show_chars=not landed)
    if landed:
        # little house with the lit window (THANK YOU sign appears there)
        cr.set_source_rgb(0.12, 0.09, 0.22); cr.rectangle(660, 980, 280, 600); cr.fill()
        cr.move_to(630, 990); cr.line_to(800, 860); cr.line_to(970, 990); cr.close_path(); cr.set_source_rgb(0.18, 0.12, 0.30); cr.fill()
        cr.set_source_rgb(0.93, 0.95, 1.0); cr.move_to(624, 994); cr.line_to(800, 850); cr.line_to(976, 994); cr.curve_to(880, 975, 720, 1005, 624, 994); cr.fill()
        P.rrect(cr, 662, 1062, 276, 176, 16); cr.set_source_rgb(1, 0.82, 0.4); cr.fill()
        # heads popping out of the snowbank
        pop_ = P.ease_back(P.clamp((t - 24.0) / 0.4))
        for who, x in (("N", 300), ("B", 520)):
            cr.save(); cr.translate(x, 1600 - 140 * pop_); cr.scale(0.5, 0.5)
            if who == "B":
                cr.translate(-BN.BX, -BN.FLOOR); BN.draw_boss(cr, t, 1.0, soft)
            else:
                cr.translate(-BN.NX, -BN.FLOOR); BN.draw_new(cr, t, BN.NX, nervous=1 - soft)
            cr.restore()
        # snow lump on boss's head
        if pop_ > 0.1:
            cr.set_source_rgb(0.97, 0.98, 1.0)
            hy = 1600 - 140 * pop_ - 0.5 * 525
            cr.save(); cr.translate(520, hy); cr.scale(1, 0.6); cr.arc(0, 0, 58, math.pi, 2 * math.pi); cr.restore(); cr.fill()
            cr.arc(520 - 20, hy - 22, 20, 0, 2 * math.pi); cr.fill()
        # bank
        cr.set_source_rgb(0.95, 0.97, 1.0)
        cr.move_to(60, 1560); cr.curve_to(100, 1320, 330, 1330, 420, 1360); cr.curve_to(540, 1300, 760, 1330, 800, 1560); cr.close_path(); cr.fill()
        cr.set_source_rgba(0.7, 0.75, 0.95, 0.5); cr.set_line_width(5)
        cr.move_to(200, 1440); cr.curve_to(300, 1400, 400, 1420, 460, 1400); cr.stroke()
        # sleigh tail sticking out
        cr.save(); cr.translate(700, 1420); cr.rotate(0.6)
        cr.set_source_rgb(0.86, 0.18, 0.22); P.rrect(cr, -40, -120, 120, 120, 30); cr.fill()
        cr.set_source_rgb(0.55, 0.58, 0.65); P.rrect(cr, 20, -130, 110, 50, 22); cr.fill()
        cr.restore()
        if fi == int(23.4 * FPS):
            for _ in range(120):
                a = crng.uniform(math.pi * 1.05, math.pi * 1.95); sp = crng.uniform(300, 1200)
                snow.append([520, 1380, math.cos(a) * sp, math.sin(a) * sp, crng.uniform(6, 16)])
    for c in snow:
        c[0] += c[2] / FPS; c[1] += c[3] / FPS; c[2] *= 0.96; c[3] += 1400 / FPS
    snow = [c for c in snow if c[1] < H]
    for c in snow:
        cr.set_source_rgba(1, 1, 1, 0.95); cr.arc(c[0], c[1], c[4], 0, 2 * math.pi); cr.fill()
    # present trick shot
    gp = gift_path(t, lambda tt: sleigh_state(tt)[4]) if GIFT_T0 <= t < GIFT_T1 else None
    if gp:
        gift(cr, *gp)
    for tb, x, y in ((GIFT_T0 + 0.9, 980, 1180), (GIFT_T0 + 1.6, 760, 1230)):
        if 0 <= t - tb < 0.6:
            k = (t - tb) / 0.6
            text(cr, "BOING!", min(x, 860), y - 120 - 60 * k, 64, (1, 0.85, 0.3), 1 - k, fam=TITLE, outline=8)
    if 17.15 <= t < 18.4:
        cx, cy = chimney_pos(sleigh_state(GIFT_T1)[4])
        k = P.clamp((t - 17.15) / 1.2)
        text(cr, "SWISH!", cx, cy - 120 - 40 * k, 90 * P.ease_back(min(1, k * 4)), (0.4, 1, 0.75), 1 - P.clamp((k - 0.7) / 0.3), fam=TITLE, outline=9)
    # THANK YOU window sign (landing set: chimney house is right of the bank)
    if t >= 25.0:
        k = P.ease_back(P.clamp((t - 25.0) / 0.4))
        wx, wy = 800, 1150
        cr.save(); cr.translate(wx, wy); cr.scale(k, k)
        P.rrect(cr, -130, -70, 260, 140, 14); cr.set_source_rgb(1, 0.85, 0.45); cr.fill()
        P.rrect(cr, -112, -54, 224, 108, 8); cr.set_source_rgb(1, 1, 1); cr.fill()
        text(cr, "THANK", 0, -22, 42, (0.86, 0.18, 0.22), fam=TITLE)
        text(cr, "YOU!", -18, 26, 42, (0.86, 0.18, 0.22), fam=TITLE)
        hx, hy, s_ = 62, 26, 14
        cr.set_source_rgb(0.95, 0.3, 0.4)
        cr.move_to(hx, hy + s_); cr.curve_to(hx - 2 * s_, hy - 0.2 * s_, hx - s_, hy - 1.6 * s_, hx, hy - 0.6 * s_)
        cr.curve_to(hx + s_, hy - 1.6 * s_, hx + 2 * s_, hy - 0.2 * s_, hx, hy + s_); cr.fill()
        cr.restore()
    if fi == int(28.5 * FPS):
        for _ in range(120):
            a = crng.uniform(0, 2 * math.pi); sp = crng.uniform(300, 1000)
            confetti.append([380, 1200, math.cos(a) * sp, math.sin(a) * sp - 400,
                             crng.choice([(0.95, 0.35, 0.35), (0.98, 0.8, 0.3), (0.4, 0.95, 0.75), (1, 1, 1)]), crng.uniform(0, 6)])
    for c in confetti:
        c[0] += c[2] / FPS; c[1] += c[3] / FPS; c[2] *= 0.97; c[3] += 1500 / FPS; c[5] += 0.3
    confetti = [c for c in confetti if c[1] < H + 50]
    for c in confetti:
        cr.save(); cr.translate(c[0], c[1]); cr.rotate(c[5]); cr.set_source_rgb(*c[4]); cr.rectangle(-8, -4, 16, 8); cr.fill(); cr.restore()
    if 5.6 <= t < 6.6:
        text(cr, "WHOOOSH!", 500, 1000, 100, (1, 0.75, 0.25), 1 - P.clamp((t - 6.2) / 0.4), fam=TITLE, outline=10)
    if 23.4 <= t < 24.4:
        text(cr, "FWUMP.", 520, 1150, 100, (1, 1, 1), 1 - P.clamp((t - 24.0) / 0.4), fam=TITLE, outline=10, ocol=INK)
    cr.restore()
    # bubbles: tail points at the speaker's head
    for (w_, s, a, b) in LINES:
        if a - 0.05 <= t < b + 0.05:
            if landed:
                tip = (520, 1150) if w_ == "B" else (300, 1170)
            else:
                c, si = math.cos(rot), math.sin(rot)
                lx, ly = (150, -380) if w_ == "B" else (-120, -330)
                tip = (sx + lx * c - ly * si, sy + lx * si + ly * c)
            bubble(cr, w_, s, t, a, b, tip)
    # header
    if t < 2.3:
        sc = P.ease_back(P.clamp(t / 0.35))
        cr.save(); cr.translate(500, 380); cr.rotate(0.03); cr.scale(max(sc, 0.01), max(sc, 0.01))
        P.rrect(cr, -410, -160, 820, 320, 40); cr.set_source_rgb(0.98, 0.96, 0.88); cr.fill()
        cr.set_source_rgb(*INK); cr.set_line_width(8); P.rrect(cr, -410, -160, 820, 320, 40); cr.stroke()
        text(cr, "BOSS vs NEW GUY", 0, -75, 92, (0.10, 0.42, 0.30), fam=TITLE, maxw=740)
        text(cr, "DAY 2", 0, 15, 84, (0.86, 0.18, 0.22), fam=TITLE)
        text(cr, "New Guy drives the sleigh", 0, 100, 50, INK, maxw=740)
        cr.restore()
    else:
        P.rrect(cr, 290, 118, 420, 56, 28); cr.set_source_rgba(0.98, 0.96, 0.88, 0.92); cr.fill()
        text(cr, "BOSS vs NEW GUY · DAY 2", 500, 146, 28, INK, fam=TITLE, maxw=390)
    if t >= 29.6:
        u = t - 29.6
        a = P.clamp(u / 0.3)
        sc = 0.9 + 0.1 * P.ease_back(P.clamp(u / 0.4))
        cr.save(); cr.translate(500, 450); cr.scale(sc, sc)
        P.rrect(cr, -420, -180, 840, 360, 40); cr.set_source_rgba(0.98, 0.96, 0.88, 0.96 * a); cr.fill()
        cr.set_source_rgba(*INK, a); cr.set_line_width(7); P.rrect(cr, -420, -180, 840, 360, 40); cr.stroke()
        text(cr, "DAY 3 TOMORROW:", 0, -100, 60, (0.86, 0.18, 0.22), a, fam=TITLE)
        text(cr, "New Guy bakes the cookies", 0, -20, 58, INK, a, maxw=760)
        text(cr, "Follow so you don't miss it", 0, 65, 46, (0.10, 0.42, 0.30), a)
        text(cr, "What should he mess up after that?", 0, 132, 34, (0.45, 0.3, 0.5), a, bold=False, maxw=760)
        cr.restore()


def audio(path):
    tr = P.Track(DUR)
    rng = random.Random(4)
    # jaunty sleigh-ride bed (G major, 132 bpm) with sleigh-bell shakes; drops out for punchlines
    beat = 60 / 132
    prog = [(98.0, [293.66, 392.0, 493.88]), (130.81, [329.63, 392.0, 523.25]), (146.83, [293.66, 369.99, 440.0]), (98.0, [293.66, 392.0, 493.88])]
    tt, k = 0.0, 0
    while tt < DUR - 0.5:
        quiet = (5.5 < tt < 6.3) or (17.1 < tt < 17.8) or (23.3 < tt < 25.2)
        root, ch = prog[(k // 4) % 4]
        if not quiet:
            tr.add(tt, P.tone(root if k % 2 == 0 else root * 1.5, 0.28, 0.12, 0.003, 0.11, "tri"))
            tr.add(tt + beat / 2, P.tone(ch[k % 3] * 2, 0.12, 0.045, 0.002, 0.05, "sine"))
            bells = P.noise(0.09, 0.05, 0.04) * (1 + np.sin(np.arange(int(0.09 * P.SR)) / P.SR * 2 * np.pi * 5200))
            tr.add(tt, bells); tr.add(tt + beat / 2, bells * 0.6)
        tt += beat; k += 1
    tr.add(0, P.whoosh(0.4, 0.25)); tr.add(0.1, P.pop(0.3))
    for (w_, s, a, b) in LINES:
        BN.blips(tr, a, b, 150 if w_ == "B" else 520, rng)
    # button click + rocket roar
    tr.add(5.5, P.tick(0.3))
    n = int(1.6 * P.SR); x = np.arange(n) / P.SR
    roar = np.convolve(np.random.RandomState(9).randn(n), np.ones(20) / 20, "same") * np.minimum(1, x / 0.05) * np.exp(-x * 1.5)
    tr.add(5.6, roar * 0.9); tr.add(5.6, P.kick(0.6))
    tr.add(6.6, P.whoosh(1.2, 0.2))
    tr.add(10.6, P.whoosh(0.6, 0.2))
    # gift: toss, two boings, swish + ding
    tr.add(GIFT_T0, P.whoosh(0.3, 0.15))
    for tb in (GIFT_T0 + 0.9, GIFT_T0 + 1.6):
        n = int(0.35 * P.SR); x = np.arange(n) / P.SR
        f = 180 + 500 * x / 0.35 + 60 * np.sin(2 * np.pi * 18 * x)
        tr.add(tb, np.sin(2 * np.pi * np.cumsum(f) / P.SR) * np.exp(-x * 7) * 0.3)
    tr.add(GIFT_T1 - 0.05, P.whoosh(0.3, 0.2)); tr.add(GIFT_T1, P.ding(0.3))
    # nosedive: falling whistle + crash
    n = int(0.8 * P.SR); x = np.arange(n) / P.SR
    tr.add(22.6, np.sin(2 * np.pi * np.cumsum(1400 - 900 * x / 0.8) / P.SR) * 0.12)
    tr.add(23.4, P.kick(0.8)); tr.add(23.4, P.noise(0.5, 0.35, 0.15, hp=False))
    tr.add(24.0, P.pop(0.3)); tr.add(24.15, P.pop(0.25))
    tr.add(25.0, P.chime_up(0.25))
    for f in (587.33, 739.99, 880.0):
        tr.add(26.8, P.bell(f, 2.0, 0.07))
    tr.add(28.5, P.noise(0.3, 0.2, 0.1)); tr.add(28.5, P.chime_up(0.3))
    tr.add(29.6, P.whoosh(0.4, 0.2)); tr.add(29.7, P.ding(0.25))
    tr.write(path)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        ts = [int(float(a) * FPS) for a in sys.argv[3:]]
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
        for fi in range(max(ts) + 1):
            cr = cairo.Context(surf); cr.scale(0.5, 0.5); frame(cr, fi)
            if fi in ts:
                surf.write_to_png(os.path.join(out, f"bn2_{fi / FPS:.1f}.png"))
    else:
        P.render(lambda cr, t: frame(cr, int(round(t * FPS))), DUR, type("Tr", (), {"write": staticmethod(audio)}), os.path.join(out, "boss-vs-new-guy-day-2.mp4"))
