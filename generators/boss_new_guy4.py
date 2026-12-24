"""Boss vs New Guy — North Pole edition, Day 4 (FINALE): "New Guy meets SANTA".
Same two elves (imports boss_new_guy.py). NEW set: cranberry-red wooden sleigh hangar on Christmas
Eve, string lights, big open doors onto a midnight sky with a full moon, a crowd of elves (backs of
heads) in the foreground. Opens mid-action: the sleigh is out of Christmas spirit at 11:57 PM.
Try 1 (lever) fails, try 2 (Boss's flat "jingle") fails, try 3 = New Guy hugs the Boss -> spirit
meter 2% -> 100%, liftoff at midnight, crowd erupts, Santa makes New Guy official. Ends on the sleigh
flying out through the doors (1.5 s closing line).
usage: python3 boss_new_guy4.py OUTDIR [still t ...]"""
import os, sys, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
import boss_new_guy as BN
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 27.4
INK = BN.INK
LAB = "Anton"            # labels / meter / TRY stamps (new for the finale)
TITLE = BN.TITLE
text = BN.text
SR = P.SR

LINES = [
    ("S", "Ho... ho... oh no.", 0.25, 1.75),
    ("B", "The sleigh's out of Christmas spirit!", 1.85, 3.85),
    ("N", "I can help!", 3.95, 4.9),
    ("B", "NO. Stand there. Touch NOTHING.", 5.0, 6.7),
    ("B", "Okay. Plan B.", 8.7, 9.8),
    ("B", "...jingle.", 10.0, 10.9),
    ("S", "Ninety seconds, boys...", 12.2, 13.7),
    ("B", "It's hopeless. I ruined Christmas.", 13.8, 15.7),
    ("N", "Boss? You didn't ruin anything.", 16.4, 18.0),
    ("S", "HO HO HO! New Guy, catch!", 21.0, 22.6),
    ("N", "I'm... OFFICIAL?!", 23.2, 24.4),
    ("B", "...Proud of you, kid.", 24.5, 25.9),
]
BN.LINES = LINES

TRY1, TRY2, HUG, LIFT, BADGE, GONE = 6.8, 10.0, 18.0, 20.0, 22.7, 25.9
SX, SY = 510, 1095          # sleigh centre (resting)
ES, BXT, NXT = 0.8, 815, 215   # elves drawn at 80% at the sides so the sleigh + Santa read
BHY, NHY = 1330 - 480 * ES, 1330 - 320 * ES   # head y


def scaled(cr, xt, x0, fn):
    cr.save(); cr.translate(xt, 1330); cr.scale(ES, ES); cr.translate(-x0, -1330); fn(); cr.restore()


def spirit(t):
    if t < TRY1:
        return 12 + 2 * math.sin(t * 9)
    if t < 8.2:
        u = (t - TRY1) / 1.4
        return 12 + 16 * math.sin(min(1, u * 1.6) * math.pi / 2) if u < 0.55 else 28 - 19 * P.ease_out((u - 0.55) / 0.45)
    if t < TRY2 + 0.4:
        return 9 + math.sin(t * 7)
    if t < 11.6:
        u = (t - TRY2 - 0.4) / 1.2
        return 9 + 6 * math.sin(min(1, u * 2) * math.pi / 2) if u < 0.5 else 15 - 11 * P.ease_out((u - 0.5) / 0.5)
    if t < HUG:
        return max(2.0, 4 - 2 * P.clamp((t - 13.8) / 1.8))
    u = P.clamp((t - HUG - 0.2) / 1.8)
    return 2 + 98 * u ** 1.6


def clock_str(t):
    if t >= LIFT:
        return "12:00:00"
    s = 11 * 3600 + 57 * 60 + 20 + int(159 * t / LIFT)
    return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"


def sleigh_pos(t):
    """returns (x, y, scale, rot)"""
    x, y, sc, rot = SX, SY, 1.0, 0.0
    if t < LIFT:
        y += 4 * math.sin(t * 40) * (1 if spirit(t) < 30 else 0.3)       # sputter
        if TRY1 + 0.15 <= t < TRY1 + 0.9:
            u = (t - TRY1 - 0.15) / 0.75
            y -= 70 * math.sin(u * math.pi); rot = 0.06 * math.sin(u * math.pi * 2)
        if TRY2 + 0.4 <= t < 11.4:
            u = (t - TRY2 - 0.4) / 1.0
            y -= 150 * math.sin(u * math.pi) ** 0.7; rot = -0.08 * math.sin(u * math.pi)
        if HUG + 0.2 <= t < LIFT:
            y += 6 * math.sin(t * 60) * P.clamp((t - HUG) / 2)
    else:
        u = P.ease_out(P.clamp((t - LIFT) / 1.0))
        y -= 280 * u
        y += 10 * math.sin(t * 2.6)
        rot = -0.03 * math.sin(t * 1.7)
        if t >= GONE - 0.9:
            k = P.clamp((t - GONE + 0.9) / 2.0)
            k = k * k
            x += (760 - SX) * k; y += (430 - (SY - 280)) * k; sc = 1 - 0.88 * k; rot += -0.25 * k
    return x, y, sc, rot


# ---------------------------------------------------------------- background
def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.36, 0.08, 0.13); g.add_color_stop_rgb(0.6, 0.52, 0.13, 0.17); g.add_color_stop_rgb(1, 0.30, 0.07, 0.10)
    cr.set_source(g); cr.paint()
    # vertical planks
    for i in range(0, 20):
        x = i * 60
        cr.set_source_rgba(0, 0, 0, 0.16 if i % 2 else 0.08); cr.rectangle(x, 0, 60, 1330); cr.fill()
        cr.set_source_rgba(0, 0, 0, 0.30); cr.rectangle(x, 0, 3, 1330); cr.fill()
    # big open doors: night sky + moon + stars + snowy hills
    dx0, dx1, dy0, dy1 = 170, 910, 640, 1330
    cr.save(); cr.move_to(dx0, dy1); cr.line_to(dx0, dy0 + 120); cr.curve_to(dx0, dy0 - 40, dx1, dy0 - 40, dx1, dy0 + 120); cr.line_to(dx1, dy1); cr.close_path(); cr.clip()
    g = cairo.LinearGradient(0, dy0, 0, dy1)
    g.add_color_stop_rgb(0, 0.04, 0.06, 0.20); g.add_color_stop_rgb(1, 0.16, 0.20, 0.45)
    cr.set_source(g); cr.paint()
    r = random.Random(4)
    for _ in range(90):
        cr.set_source_rgba(1, 1, 0.9, r.uniform(0.4, 1)); cr.arc(r.uniform(dx0, dx1), r.uniform(dy0, 1150), r.uniform(1.2, 3.2), 0, 2 * math.pi); cr.fill()
    mg = cairo.RadialGradient(760, 760, 20, 760, 760, 190)
    mg.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.5); mg.add_color_stop_rgba(1, 1, 0.97, 0.85, 0)
    cr.set_source(mg); cr.arc(760, 760, 190, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(1.0, 0.97, 0.86); cr.arc(760, 760, 78, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0.85, 0.82, 0.72, 0.6)
    for (x, y, rr) in ((735, 740, 14), (785, 785, 10), (770, 730, 7)):
        cr.arc(x, y, rr, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(0.86, 0.90, 0.98); cr.move_to(dx0, 1200); cr.curve_to(400, 1110, 600, 1200, dx1, 1130); cr.line_to(dx1, dy1); cr.line_to(dx0, dy1); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.72, 0.78, 0.92); cr.move_to(dx0, 1260); cr.curve_to(500, 1200, 700, 1280, dx1, 1230); cr.line_to(dx1, dy1); cr.line_to(dx0, dy1); cr.close_path(); cr.fill()
    cr.restore()
    # door frame
    cr.set_source_rgb(0.26, 0.14, 0.08); cr.set_line_width(26)
    cr.move_to(dx0, dy1); cr.line_to(dx0, dy0 + 120); cr.curve_to(dx0, dy0 - 40, dx1, dy0 - 40, dx1, dy0 + 120); cr.line_to(dx1, dy1); cr.stroke()
    # opened door leaves (left/right)
    for sgn, x in ((-1, dx0 - 13), (1, dx1 + 13)):
        cr.set_source_rgb(0.44, 0.10, 0.13)
        cr.move_to(x, 700); cr.line_to(x + sgn * 150, 760); cr.line_to(x + sgn * 150, 1330); cr.line_to(x, 1330); cr.close_path(); cr.fill()
        cr.set_source_rgb(0.95, 0.92, 0.85); cr.set_line_width(10)
        cr.move_to(x, 760); cr.line_to(x + sgn * 150, 1300); cr.stroke(); cr.move_to(x + sgn * 150, 800); cr.line_to(x, 1300); cr.stroke()
    # floor: dark wood + launch strip with chevrons
    cr.set_source_rgb(0.25, 0.13, 0.08); cr.rectangle(0, 1330, W, H - 1330); cr.fill()
    for k in range(10):
        cr.set_source_rgba(0, 0, 0, 0.18); cr.rectangle(0, 1330 + k * 60, W, 4); cr.fill()
    cr.set_source_rgb(0.98, 0.80, 0.25)
    for k in range(5):
        y = 1360 + k * 46
        cr.move_to(450, y + 26); cr.line_to(500, y); cr.line_to(550, y + 26); cr.line_to(550, y + 40); cr.line_to(500, y + 14); cr.line_to(450, y + 40); cr.close_path(); cr.fill()
    # string-light wire (bulbs drawn per frame so they twinkle)
    cr.set_source_rgb(0.12, 0.10, 0.08); cr.set_line_width(4)
    for (y0, sag) in ((560, 60),):
        cr.move_to(0, y0); cr.curve_to(360, y0 + sag, 720, y0 + sag, W, y0); cr.stroke()
    return s


BG = make_bg()
BULBS = []
for i in range(19):
    u = i / 18
    x = u * W
    y = (1 - u) ** 3 * 560 + 3 * (1 - u) ** 2 * u * 620 + 3 * (1 - u) * u * u * 620 + u ** 3 * 560
    BULBS.append((x, y + 14, [(1, 0.3, 0.3), (0.3, 0.9, 0.5), (1, 0.85, 0.3), (0.4, 0.7, 1)][i % 4]))


def bulbs(cr, t, party):
    for i, (x, y, c) in enumerate(BULBS):
        on = 0.55 + 0.45 * math.sin(t * (3 + 6 * party) + i * 1.7)
        g = cairo.RadialGradient(x, y, 2, x, y, 34)
        g.add_color_stop_rgba(0, *c, 0.55 * on); g.add_color_stop_rgba(1, *c, 0)
        cr.set_source(g); cr.arc(x, y, 34, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(*[0.4 + 0.6 * on * v for v in c]); cr.save(); cr.translate(x, y); cr.scale(1, 1.35); cr.arc(0, 0, 10, 0, 2 * math.pi); cr.restore(); cr.fill()


# ---------------------------------------------------------------- characters
def mouth(who, t):
    for (w, s, a, b) in LINES:
        if w == who and a <= t < b:
            return 0.5 + 0.5 * math.sin(t * 26)
    return 0.0


def draw_santa(cr, t, joy):
    """generic folklore Santa, seated: only the upper body shows above the sleigh rim"""
    m = mouth("S", t)
    # body
    cr.set_source_rgb(0.80, 0.10, 0.14)
    cr.move_to(-150, 40); cr.curve_to(-150, -170, 150, -170, 150, 40); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.98, 0.97, 0.94); cr.rectangle(-18, -150, 36, 190); cr.fill()
    # arms (wave on joy)
    for s_ in (-1, 1):
        ang = s_ * (0.5 + 1.3 * joy * (0.8 + 0.2 * math.sin(t * 9 + s_)))
        cr.save(); cr.translate(s_ * 120, -110); cr.rotate(ang if s_ > 0 else ang)
        cr.set_source_rgb(0.76, 0.08, 0.12); P.rrect(cr, -28, -10, 56, 130, 28); cr.fill()
        cr.set_source_rgb(0.98, 0.97, 0.94); P.rrect(cr, -32, 110, 64, 26, 12); cr.fill()
        cr.set_source_rgb(0.15, 0.12, 0.10); cr.arc(0, 150, 26, 0, 2 * math.pi); cr.fill()
        cr.restore()
    # head
    hy = -230
    cr.set_source_rgb(1.0, 0.84, 0.72); cr.arc(0, hy, 80, 0, 2 * math.pi); cr.fill()
    # beard
    cr.set_source_rgb(0.98, 0.98, 0.98)
    cr.move_to(-88, hy - 5)
    cr.curve_to(-110, hy + 120, -40, hy + 175, 0, hy + 180); cr.curve_to(40, hy + 175, 110, hy + 120, 88, hy - 5)
    cr.curve_to(60, hy + 40, -60, hy + 40, -88, hy - 5); cr.fill()
    # mouth
    cr.set_source_rgb(0.45, 0.08, 0.10)
    cr.save(); cr.translate(0, hy + 52); cr.scale(1, 0.25 + 0.8 * max(m, 0.35 * joy)); cr.arc(0, 0, 20, 0, 2 * math.pi); cr.restore(); cr.fill()
    # mustache
    cr.set_source_rgb(1, 1, 1)
    for s_ in (-1, 1):
        cr.save(); cr.translate(s_ * 30, hy + 32); cr.rotate(s_ * -0.2); cr.scale(1, 0.42); cr.arc(0, 0, 40, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgb(0.92, 0.55, 0.50); cr.arc(0, hy + 14, 15, 0, 2 * math.pi); cr.fill()
    for s_ in (-1, 1):
        cr.set_source_rgba(1, 0.45, 0.45, 0.6); cr.arc(s_ * 46, hy + 14, 15, 0, 2 * math.pi); cr.fill()
        # eyes: worried (slanted brows) -> joyful arcs
        cr.set_source_rgb(*INK)
        if joy > 0.5:
            cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.arc(s_ * 30, hy - 10, 12, math.pi + 0.3, -0.3); cr.stroke()
        else:
            cr.arc(s_ * 30, hy - 12, 9, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(0.98, 0.98, 0.98); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        tilt = 10 * (1 - joy) - 6 * joy
        cr.move_to(s_ * 50, hy - 36 + tilt * 0.3); cr.line_to(s_ * 12, hy - 36 - tilt); cr.stroke()
    # hat
    flop = 0.15 * math.sin(t * 2)
    cr.set_source_rgb(0.80, 0.10, 0.14)
    cr.move_to(-82, hy - 50); cr.curve_to(-50, hy - 190, 70, hy - 210, 150 + 40 * flop, hy - 110); cr.line_to(82, hy - 50); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.98, 0.98, 0.98); P.rrect(cr, -95, hy - 72, 190, 40, 20); cr.fill()
    cr.arc(155 + 40 * flop, hy - 110, 22, 0, 2 * math.pi); cr.fill()


def draw_sleigh(cr, t, party):
    x, y, sc, rot = sleigh_pos(t)
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(sc, sc)
    # thruster glow under runners after liftoff / sputter puffs before
    if t >= HUG + 0.5:
        k = P.clamp((t - HUG - 0.5) / 1.5)
        g = cairo.RadialGradient(0, 150, 10, 0, 150, 260)
        g.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.8 * k); g.add_color_stop_rgba(1, 1, 0.5, 0.2, 0)
        cr.set_source(g); cr.arc(0, 150, 260, 0, 2 * math.pi); cr.fill()
    js = min(1.0, max(0.0, (t - LIFT + 0.2) * 2)) if t >= LIFT - 0.2 else 0.0
    cr.save(); cr.translate(-30, -30); cr.scale(0.8, 0.8); draw_santa(cr, t, js); cr.restore()
    # sleigh body
    cr.set_source_rgb(0.62, 0.05, 0.10)
    cr.move_to(-260, -40); cr.line_to(190, -40); cr.curve_to(260, -40, 300, -140, 330, -150); cr.curve_to(350, -90, 300, 90, 200, 100)
    cr.line_to(-230, 100); cr.curve_to(-280, 100, -290, 0, -260, -40); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.98, 0.78, 0.25); cr.set_line_width(12)
    cr.move_to(-250, -20); cr.line_to(200, -20); cr.curve_to(260, -20, 290, -100, 320, -130); cr.stroke()
    cr.set_line_width(7)
    for k in range(3):
        cr.arc(-150 + k * 140, 40, 30, 0, 2 * math.pi); cr.stroke()
    # runners
    cr.set_source_rgb(0.98, 0.78, 0.25); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(-250, 160); cr.line_to(220, 160); cr.curve_to(300, 160, 320, 110, 300, 80); cr.stroke()
    for xx in (-170, 60):
        cr.move_to(xx, 100); cr.line_to(xx, 160); cr.stroke()
    if t < TRY2 + 1.1:   # the bolt that will fly off on try 2
        cr.move_to(180, 100); cr.line_to(180, 160); cr.stroke()
    # spirit gauge on the sleigh's side
    sp = spirit(t)
    col = (0.95, 0.25, 0.25) if sp < 30 else ((1, 0.8, 0.2) if sp < 80 else (0.3, 0.95, 0.5))
    cr.set_source_rgb(0.15, 0.03, 0.05); P.rrect(cr, -110, 0, 220, 70, 14); cr.fill()
    cr.set_source_rgb(*col); text(cr, f"{int(round(sp))}%", 0, 36, 50, col, fam=LAB)
    cr.restore()
    return x, y, sc


def flying_bolt(cr, t):
    if not (TRY2 + 1.3 <= t < TRY2 + 3.2): return
    u = t - TRY2 - 1.3
    x = SX + 180 + 500 * u; y = SY + 130 - 900 * u + 1100 * u * u
    cr.save(); cr.translate(x, y); cr.rotate(u * 14)
    cr.set_source_rgb(0.98, 0.78, 0.25); P.rrect(cr, -7, -32, 14, 64, 7); cr.fill(); cr.restore()
    if u < 0.9:
        text(cr, "BOING!", x - 40, y - 70, 64, (0.98, 0.78, 0.25), 1 - P.clamp((u - 0.6) / 0.3), fam=LAB, outline=8)


def hug_pose(t):
    """New Guy x position and lean"""
    if t < 15.8: return NXT, 0.0
    u = P.ease_out(P.clamp((t - 15.8) / 0.9))
    x = NXT + (650 - NXT) * u
    return x, 0.0


def hearts(cr, t):
    if t < HUG + 0.1: return
    r = random.Random(9)
    for k in range(14):
        st = HUG + 0.1 + k * 0.16
        if t < st: continue
        u = (t - st) / 2.2
        if u > 1: continue
        x = 730 + r.uniform(-110, 110) + 30 * math.sin(u * 8 + k)
        y = 1000 - 420 * u
        s = 26 * (0.6 + 0.6 * P.ease_back(min(1, u * 5)))
        cr.save(); cr.translate(x, y); cr.scale(s / 20, s / 20)
        cr.move_to(0, 6); cr.curve_to(-22, -10, -10, -26, 0, -14); cr.curve_to(10, -26, 22, -10, 0, 6)
        cr.set_source_rgba(1, 0.35, 0.5, 1 - u); cr.fill(); cr.restore()


def badge(cr, t, nx):
    if t < BADGE - 0.6: return
    sx, sy, sc, _ = sleigh_pos(BADGE - 0.6)
    u = P.clamp((t - BADGE + 0.6) / 0.6)
    x = sx + (nx - sx) * u
    y = sy + (1330 - 140 - sy) * u - 220 * math.sin(u * math.pi)
    rot = (1 - u) * 9
    glow = 0.5 + 0.5 * math.sin(t * 6)
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    g = cairo.RadialGradient(0, 0, 10, 0, 0, 120); g.add_color_stop_rgba(0, 1, 0.9, 0.4, 0.55 * glow); g.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
    cr.set_source(g); cr.arc(0, 0, 120, 0, 2 * math.pi); cr.fill()
    P.star(cr, 0, 0, 62, 5, 0.55); cr.set_source_rgb(0.98, 0.78, 0.25); cr.fill_preserve()
    cr.set_source_rgb(0.70, 0.45, 0.10); cr.set_line_width(5); cr.stroke()
    text(cr, "OFFICIAL", 0, -2, 18, (0.45, 0.08, 0.10), fam=LAB, maxw=70)
    text(cr, "ELF", 0, 20, 18, (0.45, 0.08, 0.10), fam=LAB)
    cr.restore()


CROWD = []
cr_rng = random.Random(21)
for i in range(9):
    CROWD.append((60 + i * 120 + cr_rng.uniform(-20, 20), 1700 + cr_rng.uniform(-30, 40), cr_rng.uniform(0.85, 1.1),
                  cr_rng.choice([(0.10, 0.42, 0.30), (0.85, 0.20, 0.22), (0.18, 0.55, 0.40), (0.95, 0.75, 0.25)]), cr_rng.uniform(0, 6)))


def crowd(cr, t):
    """foreground elves, seen from behind; slump on fails, jump on liftoff"""
    for i, (x, y, s, hc, ph) in enumerate(CROWD):
        jump = 0.0; arms = 0.0; slump = 0.0
        if t >= LIFT:
            k = t - LIFT - i * 0.03
            if k > 0:
                jump = abs(math.sin(k * 7 + ph)) * 70 * math.exp(-max(0, k - 3) * 0.6); arms = 1.0
        for ft in (TRY1 + 0.9, TRY2 + 1.4):
            if ft <= t < ft + 1.3:
                slump = max(slump, math.sin((t - ft) / 1.3 * math.pi))
        if HUG <= t < LIFT:   # leaning in, hopeful
            arms = max(arms, 0.35 * P.clamp((t - HUG - 0.8) / 0.6))
        yy = y - jump + 25 * slump + 4 * math.sin(t * 2 + ph)
        cr.save(); cr.translate(x, yy); cr.scale(s, s)
        # body
        cr.set_source_rgb(hc[0] * 0.7, hc[1] * 0.7, hc[2] * 0.7); P.rrect(cr, -80, 40, 160, 300, 70); cr.fill()
        # arms up
        if arms > 0:
            for s_ in (-1, 1):
                cr.save(); cr.translate(s_ * 70, 70); cr.rotate(s_ * (2.6 - 2.0 * arms) + 0.15 * math.sin(t * 10 + i))
                cr.set_source_rgb(hc[0] * 0.65, hc[1] * 0.65, hc[2] * 0.65); P.rrect(cr, -18, -150, 36, 150, 18); cr.fill()
                cr.set_source_rgb(1, 0.82, 0.68); cr.arc(0, -158, 20, 0, 2 * math.pi); cr.fill()
                cr.restore()
        # head (back)
        cr.set_source_rgb(1, 0.82, 0.68)
        for s_ in (-1, 1):
            cr.move_to(s_ * 58, -10); cr.line_to(s_ * 100, -40); cr.line_to(s_ * 62, 20); cr.close_path(); cr.fill()
        cr.arc(0, 0, 66, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(0.45, 0.28, 0.16); cr.arc(0, 4, 62, math.pi * 0.05, math.pi * 0.95); cr.fill()
        # hat
        cr.set_source_rgb(*hc)
        cr.move_to(-70, -30); cr.curve_to(-40, -150, 30, -170, 70 + 20 * math.sin(t * 2 + ph), -120); cr.line_to(70, -30); cr.close_path(); cr.fill()
        cr.set_source_rgb(0.98, 0.98, 0.98); P.rrect(cr, -76, -46, 152, 30, 15); cr.fill()
        cr.restore()


def confetti(cr, t):
    if t < LIFT: return
    r = random.Random(5)
    cols = [(0.95, 0.3, 0.35), (0.3, 0.7, 0.95), (1, 1, 1), (0.4, 0.85, 0.5), (1, 0.85, 0.3)]
    for k in range(170):
        st = LIFT + r.uniform(0, 0.4); a = r.uniform(-math.pi * 0.95, -math.pi * 0.05); sp = r.uniform(600, 1500)
        x0 = r.choice((140, 940)); c = r.choice(cols); spin = r.uniform(3, 9)
        u = t - st
        if u < 0: continue
        vx = math.cos(a) * sp * (1 if x0 < 500 else -1) * 0.6; vy = math.sin(a) * sp
        drag = (1 - math.exp(-1.6 * u)) / 1.6
        x = x0 + vx * drag + 30 * math.sin(u * 3 + k)
        y = 1500 + vy * drag + 260 * u * u
        if y > H + 40: continue
        cr.save(); cr.translate(x, y); cr.rotate(u * spin); cr.scale(1, abs(math.cos(u * spin * 1.3)) + 0.15)
        cr.set_source_rgb(*c); P.rrect(cr, -11, -5, 22, 10, 4); cr.fill(); cr.restore()


def stamp(cr, t, t0, label, col):
    if not (t0 <= t < t0 + 1.6): return
    u = t - t0
    a = 1 - P.clamp((u - 1.2) / 0.4)
    sc = 1.6 - 0.6 * P.ease_out(P.clamp(u / 0.18))
    cr.save(); cr.translate(500, 905); cr.rotate(-0.12); cr.scale(sc, sc)
    P.rrect(cr, -230, -78, 460, 156, 22); cr.set_source_rgba(1, 1, 1, 0.92 * a); cr.fill_preserve()
    cr.set_source_rgba(*col, a); cr.set_line_width(12); cr.stroke()
    text(cr, label, 0, 0, 104, col, a, fam=LAB, maxw=420)
    cr.restore()


def bubble(cr, who, s, t, t0, t1, tip):
    a = P.clamp((t - t0) / 0.15) * P.clamp((t1 - t) / 0.15)
    if a <= 0: return
    sc = 0.85 + 0.15 * P.ease_back(P.clamp((t - t0) / 0.25))
    cy = 472
    cr.save(); cr.translate(500, cy); cr.scale(sc, sc); cr.translate(-500, -cy)
    cr.select_font_face(BN.BUB, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    lines = BN._wrap(cr, s, 60, 700)
    hh = 82 * len(lines) + 56
    col = {"N": (1, 1, 1), "B": (1, 0.96, 0.82), "S": (1, 0.90, 0.90)}[who]
    P.rrect(cr, 100, cy - hh / 2, 800, hh, 48)
    cr.set_source_rgba(*col, a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.set_line_width(6); cr.stroke()
    tx = min(820, max(180, tip[0])); ty = max(cy + hh / 2 + 40, min(tip[1], cy + hh / 2 + 170))
    cr.move_to(tx - 36, cy + hh / 2 - 4); cr.line_to(tx, ty); cr.line_to(tx + 36, cy + hh / 2 - 4)
    cr.set_source_rgba(*col, a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.stroke()
    cr.set_source_rgba(*col, a); cr.rectangle(tx - 32, cy + hh / 2 - 12, 64, 10); cr.fill()
    for i, ln in enumerate(lines):
        text(cr, ln, 500, cy + (i - (len(lines) - 1) / 2) * 82, 60, INK, a, maxw=700)
    tag, tc = {"B": ("BOSS", (0.10, 0.42, 0.30)), "N": ("NEW GUY", (0.90, 0.30, 0.30)), "S": ("SANTA", (0.70, 0.08, 0.12))}[who]
    P.rrect(cr, 130, cy - hh / 2 - 26, 180, 50, 25); cr.set_source_rgba(*tc, a); cr.fill()
    text(cr, tag, 220, cy - hh / 2 - 1, 28, (1, 1, 1), a, fam=TITLE, maxw=160)
    cr.restore()


def header(cr, t):
    big = 1 - P.clamp((t - 5.6) / 0.4)
    clk = clock_str(t)
    near = t >= 11.6 and t < LIFT
    if big > 0:
        cr.save(); cr.translate(500, 205); s = 0.6 + 0.4 * big; cr.scale(s, s - 0.0)
        cr.translate(0, -60 * (1 - big))
        P.rrect(cr, -420, -120, 840, 240, 34); cr.set_source_rgba(0.99, 0.97, 0.90, 0.97 * big); cr.fill()
        cr.set_source_rgba(*INK, big); cr.set_line_width(7); P.rrect(cr, -420, -120, 840, 240, 34); cr.stroke()
        text(cr, "Santa's sleigh won't start...", 0, -72, 56, INK, big, fam=TITLE, maxw=780)
        text(cr, "Can they fix it by MIDNIGHT?", 0, 2, 64, (0.80, 0.10, 0.14), big, fam=TITLE, maxw=780)
        cr.restore()
    if big < 1:
        a = 1 - big
        P.rrect(cr, 120, 118, 380, 58, 29); cr.set_source_rgba(0.99, 0.97, 0.90, 0.92 * a); cr.fill()
        text(cr, "BOSS vs NEW GUY · FINALE", 310, 147, 27, INK, a, fam=TITLE, maxw=350)
    # clock pill (always)
    pulse = (0.5 + 0.5 * math.sin(t * 12)) if near else 0
    cy = 285 if big > 0.5 else 147
    cx = 500 if big > 0.5 else 700
    w = 300 if t < LIFT else 360
    P.rrect(cr, cx - w / 2, cy - 32, w, 64, 32)
    cr.set_source_rgb(0.08 + 0.5 * pulse, 0.06, 0.10); cr.fill()
    if t < LIFT:
        text(cr, clk + " PM", cx, cy, 40, (1, 0.45 + 0.4 * (1 - pulse), 0.35), fam="DejaVu Sans Mono", maxw=w - 30)
    else:
        text(cr, "MIDNIGHT!", cx, cy, 42, (1, 0.85, 0.3), fam=LAB, maxw=w - 30)


# ---------------------------------------------------------------- frame
def frame(cr, fi):
    t = fi / FPS
    party = 1.0 if t >= LIFT else 0.0
    shake = 0
    if TRY1 + 0.85 <= t < TRY1 + 1.2: shake = 12
    if 11.3 <= t < 11.7: shake = 18
    if LIFT <= t < LIFT + 0.6: shake = 14 * (LIFT + 0.6 - t) / 0.6
    cr.save()
    if shake: cr.translate(shake * math.sin(fi * 2.3), shake * math.cos(fi * 3.1))
    cr.set_source_surface(BG, 0, 0); cr.paint()
    bulbs(cr, t, party)
    # door light flare at liftoff
    if t >= LIFT:
        k = math.exp(-(t - LIFT) * 1.5)
        cr.set_source_rgba(1, 0.95, 0.75, 0.55 * k); cr.paint()
    sx, sy, ssc = draw_sleigh(cr, t, party)
    # sputter smoke before the fix
    if t < HUG:
        for k in range(4):
            ph = (t * 0.9 + k / 4) % 1
            cr.set_source_rgba(0.25, 0.22, 0.25, 0.35 * (1 - ph))
            cr.arc(sx - 290 - 40 * ph, sy + 60 - 260 * ph, 30 + 50 * ph, 0, 2 * math.pi); cr.fill()
    flying_bolt(cr, t)
    # lever (try 1) next to the Boss
    lev = 0.0
    if TRY1 <= t < TRY1 + 1.2: lev = math.sin(P.clamp((t - TRY1) / 1.2) * math.pi)
    cr.save(); cr.translate(880, 1330)
    cr.set_source_rgb(0.35, 0.35, 0.40); P.rrect(cr, -40, -60, 80, 60, 10); cr.fill()
    cr.rotate(-0.5 + 1.0 * lev)
    cr.set_source_rgb(0.75, 0.75, 0.80); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(0, -40); cr.line_to(0, -230); cr.stroke()
    cr.set_source_rgb(0.85, 0.15, 0.18); cr.arc(0, -240, 26, 0, 2 * math.pi); cr.fill()
    cr.restore()
    # Boss
    sad = P.clamp((t - 13.8) / 0.6) * (1 - P.clamp((t - HUG) / 0.5))
    soft = max(0.6 * sad, P.clamp((t - HUG) / 0.6))
    cr.save()
    if sad > 0: cr.translate(0, 18 * sad)
    scaled(cr, BXT, BN.BX, lambda: BN.draw_boss(cr, t, 0.0, soft))
    cr.restore()
    # tiny bell for try 2
    if TRY2 - 0.3 <= t < TRY2 + 1.3:
        sw = 0.4 * math.sin((t - TRY2) * 20) if t >= TRY2 else 0
        cr.save(); cr.translate(BXT - 150, 1330 - 270); cr.rotate(sw)
        cr.set_source_rgb(0.98, 0.78, 0.25); cr.move_to(-22, 30); cr.curve_to(-22, -20, 22, -20, 22, 30); cr.close_path(); cr.fill()
        cr.arc(0, 34, 7, 0, 2 * math.pi); cr.fill(); cr.restore()
    nx, _ = hug_pose(t)
    scaled(cr, nx, nx, lambda: BN.draw_new(cr, t, nx, nervous=1.0 if t < 15.8 else 0.0))
    if t >= HUG - 0.1:   # New Guy's arms around the Boss
        k = P.clamp((t - HUG + 0.1) / 0.3)
        cr.set_source_rgb(0.90, 0.30, 0.30); cr.set_line_width(36 * k); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(nx + 50, 1330 - 150); cr.curve_to(nx + 110, 1330 - 200, BXT - 10, 1330 - 210, BXT + 40, 1330 - 180); cr.stroke()
    hearts(cr, t)
    badge(cr, t, nx)
    # TRY stamps
    stamp(cr, t, TRY1 + 0.9, "TRY 1  FAIL", (0.85, 0.15, 0.18))
    stamp(cr, t, TRY2 + 1.35, "TRY 2  FAIL", (0.85, 0.15, 0.18))
    if HUG <= t < LIFT:
        a = P.clamp((t - HUG) / 0.2)
        text(cr, "TRY 3...", 500, 760, 78, (1, 0.85, 0.3), a * (0.75 + 0.25 * math.sin(t * 10)), fam=LAB, outline=8)
    if LIFT <= t < LIFT + 1.4:
        u = t - LIFT
        text(cr, "IT WORKED!!", 500, 900 - 30 * u, 150 * P.ease_back(P.clamp(u / 0.3)), (1, 0.88, 0.30), 1 - P.clamp((u - 1.0) / 0.4), fam=LAB, outline=12)
    # happy tear on boss after hug
    if t >= HUG + 0.4:
        cr.set_source_rgba(0.5, 0.8, 1, 0.9); ty = BHY + 10 + 50 * ((t * 0.8) % 1)
        cr.arc(BXT - 32, ty, 8, 0, 2 * math.pi); cr.fill()
    crowd(cr, t)
    confetti(cr, t)
    cr.restore()
    # speech bubbles
    for (w_, s, a, b) in LINES:
        if a - 0.05 <= t < b + 0.05:
            if w_ == "B": tip = (BXT, BHY - 100)
            elif w_ == "N": tip = (nx, NHY - 100)
            else:
                xx, yy, _, _ = sleigh_pos(t); tip = (xx - 30, yy - 300)
            bubble(cr, w_, s, t, a, b, tip)
    header(cr, t)
    # big spirit meter (fades after liftoff)
    ma = 1 - P.clamp((t - LIFT - 0.6) / 0.4)
    if ma > 0:
        sp = spirit(t)
        col = (0.95, 0.25, 0.25) if sp < 30 else ((1, 0.8, 0.2) if sp < 80 else (0.3, 0.95, 0.5))
        P.rrect(cr, 130, 600, 740, 76, 38); cr.set_source_rgba(0.08, 0.04, 0.06, 0.88 * ma); cr.fill()
        fillw = max(0, (730 - 10) * sp / 100)
        if fillw > 20:
            P.rrect(cr, 136, 606, fillw, 64, 32); cr.set_source_rgba(*col, ma); cr.fill()
        text(cr, f"CHRISTMAS SPIRIT  {int(round(sp))}%", 500, 638, 40, (1, 1, 1), ma, fam=LAB, outline=6, ocol=(0.1, 0.05, 0.05))
    # closing line
    if t >= GONE:
        u = t - GONE; a = P.clamp(u / 0.25)
        cr.save(); cr.translate(500, 560); s = 0.9 + 0.1 * P.ease_back(P.clamp(u / 0.35)); cr.scale(s, s)
        P.rrect(cr, -400, -95, 800, 190, 36); cr.set_source_rgba(0.99, 0.97, 0.90, 0.95 * a); cr.fill()
        cr.set_source_rgba(*INK, a); cr.set_line_width(6); P.rrect(cr, -400, -95, 800, 190, 36); cr.stroke()
        text(cr, "THE END", 0, -36, 64, (0.80, 0.10, 0.14), a, fam=LAB)
        text(cr, "Merry Christmas from the North Pole crew!", 0, 42, 40, INK, a, maxw=740)
        cr.restore()


# ---------------------------------------------------------------- audio
def voices(dur, n, f0lo, f0hi, form, glide=0.0, amp_mod=0.0, seed=1, vib=5.0):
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


def audio(path):
    tr = P.Track(DUR)
    rng = random.Random(7)
    # tense ticking pulse (A minor, 132 bpm) until the hug; it speeds up near midnight
    tt = 0.0; k = 0
    roots = [110.0, 110.0, 87.31, 98.0]
    while tt < HUG:
        bpm = 132 if tt < 11.6 else 150
        beat = 60 / bpm
        quiet = (TRY1 + 0.85 < tt < TRY1 + 1.6) or (11.25 < tt < 12.0) or (13.8 < tt < 15.8)
        if not quiet:
            tr.add(tt, P.tick(0.16 if k % 2 == 0 else 0.10))
            if k % 2 == 0:
                tr.add(tt, P.tone(roots[(k // 8) % 4], 0.35, 0.16, 0.004, 0.2, "sine"))
            if k % 4 == 2:
                tr.add(tt, P.tone(roots[(k // 8) % 4] * 4, 0.2, 0.03, 0.003, 0.15, "square"))
        tt += beat; k += 1
    # sad celesta under "I ruined Christmas"
    for i, f in enumerate((659.25, 587.33, 523.25, 493.88)):
        tr.add(13.9 + i * 0.45, P.bell(f, 1.2, 0.07))
    # sleigh sputter bed
    n = int(HUG * SR); x = np.arange(n) / SR
    sput = np.random.RandomState(3).randn(n) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * x)))
    sput = np.convolve(sput, np.ones(30) / 30, "same") * 0.10
    tr.add(0, sput)
    tr.add(0, P.whoosh(0.4, 0.2))
    # dialogue blips
    for (w_, s, a, b) in LINES:
        BN.blips(tr, a, b, {"B": 150, "N": 520, "S": 110}[w_], rng)
    # try 1: lever clunk, engine rev up, cough, crowd "aww"
    tr.add(TRY1, P.tick(0.4)); tr.add(TRY1 + 0.05, P.kick(0.5))
    n = int(0.8 * P.SR); x = np.arange(n) / P.SR
    tr.add(TRY1 + 0.1, np.sign(np.sin(2 * np.pi * np.cumsum(60 + 160 * x / 0.8) / P.SR)) * 0.06 * np.minimum(1, x / 0.1))
    tr.add(TRY1 + 0.85, P.kick(0.8)); tr.add(TRY1 + 0.85, P.noise(0.5, 0.25, 0.25, hp=False)); tr.add(TRY1 + 0.9, P.bell(196, 0.8, 0.12))
    tr.add(TRY1 + 0.9, P.buzz(0.2))
    tr.add(TRY1 + 1.0, voices(1.6, 16, 150, 260, [(500, 200, 1.0), (850, 250, 0.5)], glide=-0.35, seed=5) * 0.45)
    # try 2: flat little "jingle" bell, rise, SLAM, boing, aww
    for i in range(3):
        tr.add(TRY2 + i * 0.12, P.bell(1568, 0.3, 0.06))
    n = int(1.0 * P.SR); x = np.arange(n) / P.SR
    tr.add(TRY2 + 0.4, np.sin(2 * np.pi * np.cumsum(200 + 300 * x) / P.SR) * 0.07)
    tr.add(11.3, P.kick(1.0)); tr.add(11.3, P.noise(0.6, 0.35, 0.3, hp=False))
    n = int(0.6 * P.SR); x = np.arange(n) / P.SR
    tr.add(TRY2 + 1.3, np.sin(2 * np.pi * (300 * x + 40 * np.sin(2 * np.pi * 14 * x) / (2 * np.pi * 14) * 50)) * np.exp(-x * 5) * 0.15)
    tr.add(TRY2 + 1.45, P.buzz(0.2))
    tr.add(TRY2 + 1.5, voices(1.6, 16, 140, 240, [(500, 200, 1.0), (850, 250, 0.5)], glide=-0.4, seed=8) * 0.45)
    # hug: warm swell + riser + meter ticks
    for f in (261.63, 329.63, 392.0, 523.25):
        tr.add(HUG, P.tone(f, 2.2, 0.05, 0.6, 1.5, "tri"))
    n = int((LIFT - HUG) * P.SR); x = np.arange(n) / P.SR; Lr = LIFT - HUG
    tr.add(HUG, np.sin(2 * np.pi * np.cumsum(180 + 700 * (x / Lr) ** 2) / P.SR) * (x / Lr) * 0.09)
    tr.add(HUG, np.convolve(np.random.RandomState(6).randn(n), np.ones(4) / 4, "same") * (x / Lr) ** 2 * 0.12)
    last = -1
    for i in range(int((LIFT - HUG) * FPS)):
        tt_ = HUG + i / FPS; v = int(spirit(tt_) // 5)
        if v != last:
            tr.add(tt_, P.tone(600 + 14 * v * 5, 0.06, 0.07, 0.002, 0.04, "square")); last = v
    tr.add(HUG + 0.2, voices(1.4, 14, 200, 320, [(650, 200, 1.0), (1000, 250, 0.4)], glide=0.05, seed=12) * 0.25)  # "awww" (sweet)
    # LIFTOFF: boom, chime, crowd eruption, festive music
    tr.add(LIFT, P.kick(1.0)); tr.add(LIFT, P.chime_up(0.35)); tr.add(LIFT, P.whoosh(1.0, 0.3))
    for i, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0, 1568.0, 2093.0)):
        tr.add(LIFT + 0.05 + i * 0.08, P.bell(f, 0.9, 0.08))
    cheer = voices(5.0, 30, 220, 520, [(320, 150, 1.0), (850, 300, 0.7)], glide=0.25, seed=11, vib=7) * 0.9
    cheer += voices(5.0, 20, 260, 600, [(700, 250, 1.0), (1200, 300, 0.6)], glide=-0.1, seed=13, vib=6) * 0.6
    hiss = np.convolve(np.random.RandomState(4).randn(len(cheer)), np.ones(8) / 8, "same") * 0.25
    xx = np.arange(len(cheer)) / SR
    tr.add(LIFT + 0.05, (cheer + hiss) * np.minimum(1, xx / 0.12) * np.exp(-np.maximum(0, xx - 2.6) * 1.1) * 0.85)
    rc = np.random.RandomState(4)
    for k in range(260):
        tr.add(LIFT + rc.rand() ** 1.5 * 5.0, P.noise(0.03, 0.09 * rc.rand(), 0.01))
    # sleigh bells shaking through the finale
    for i in range(int((DUR - LIFT) / 0.11)):
        tr.add(LIFT + 0.3 + i * 0.11, P.noise(0.05, 0.035, 0.02))
    tr.music(bpm=140, vol=0.07, start=LIFT + 0.2, end=DUR, drums=True, bells=True,
             chords=[[261.63, 329.63, 392.0], [349.23, 440.0, 523.25], [392.0, 493.88, 587.33], [261.63, 329.63, 392.0]])
    tr.add(BADGE - 0.6, P.whoosh(0.5, 0.18)); tr.add(BADGE, P.ding(0.35)); tr.add(BADGE + 0.05, P.chime_up(0.25))
    tr.add(GONE - 0.9, P.whoosh(1.2, 0.2))
    tr.add(GONE, P.ding(0.3))
    for f in (523.25, 659.25, 783.99, 1046.5):
        tr.add(GONE + 0.05, P.tone(f, 1.5, 0.045, 0.02, 1.2, "tri"))
    tr.write(path)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        ts = [int(round(float(a) * FPS)) for a in sys.argv[3:]]
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
        for fi in ts:
            cr = cairo.Context(surf); cr.scale(0.5, 0.5); frame(cr, fi)
            surf.write_to_png(os.path.join(out, f"bn4_{fi / FPS:.1f}.png"))
    else:
        P.render(lambda cr, t: frame(cr, int(round(t * FPS))), DUR, type("Tr", (), {"write": staticmethod(audio)}), os.path.join(out, "boss-vs-new-guy-day-4.mp4"))
