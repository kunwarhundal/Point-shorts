"""Boss vs New Guy — North Pole edition, Day 3: "New Guy bakes the cookies".
Same two elves (imports boss_new_guy.py), NEW set: butter-yellow bakery kitchen with subway
tiles, copper pans, a big retro oven. Gags: whole-sack flour POOF, giant star cutter CLUNK,
oven dial cranked to MAX + alarm, wholesome twist: a giant star cookie iced with the Boss's face.
usage: python3 boss_new_guy3.py OUTDIR [still t ...]"""
import os, sys, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
import boss_new_guy as BN
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 33.5
INK = BN.INK
TITLE = BN.TITLE
text = BN.text
GOLD = (0.86, 0.58, 0.25)

LINES = [
    ("B", "Rule one: just a PINCH of flour.", 2.3, 4.3),
    ("N", "A pinch. Got it!", 4.4, 5.5),
    ("B", "...Cookie cutters. LITTLE stars.", 8.0, 10.0),
    ("N", "Little stars!", 10.0, 11.0),
    ("B", "That's not little.", 12.9, 14.2),
    ("N", "It's a BIG little star!", 14.2, 15.7),
    ("B", "Twelve minutes. Do NOT touch the dial.", 16.2, 18.4),
    ("N", "Okay!", 18.4, 19.1),
    ("B", "OPEN IT! OPEN IT!", 20.3, 21.7),
    ("B", "...Is that... ME?", 23.6, 25.0),
    ("N", "With extra sprinkles!", 25.0, 26.4),
    ("B", "Best. Cookie. Ever.", 26.6, 28.3),
    ("N", "YESSS!", 28.3, 29.3),
]
BN.LINES = LINES

POOF_T, CLUNK_T, TRAY_T, DIAL_T, OPEN_T = 6.0, 12.3, 15.8, 19.2, 21.8
OX, OY, OW, OH = 380, 760, 260, 420     # oven box (behind the table, between the elves)


def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 1.0, 0.93, 0.70); g.add_color_stop_rgb(0.68, 1.0, 0.84, 0.50); g.add_color_stop_rgb(1, 0.95, 0.72, 0.40)
    cr.set_source(g); cr.paint()
    # subway tiles
    cr.set_source_rgba(1, 1, 1, 0.45); cr.set_line_width(3)
    for r in range(0, 30):
        y = 560 + r * 34
        if y > 1330: break
        cr.move_to(0, y); cr.line_to(W, y); cr.stroke()
        for c in range(0, 16):
            x = c * 80 + (40 if r % 2 else 0)
            cr.move_to(x, y); cr.line_to(x, y + 34); cr.stroke()
    # window with falling snow + night sky
    P.rrect(cr, 650, 250, 300, 260, 18); cr.set_source_rgb(0.98, 0.98, 0.95); cr.fill()
    P.rrect(cr, 668, 268, 264, 224, 10); cr.set_source_rgb(0.20, 0.30, 0.55); cr.fill()
    cr.set_source_rgb(0.98, 0.98, 0.95); cr.rectangle(796, 268, 8, 224); cr.fill(); cr.rectangle(668, 376, 264, 8); cr.fill()
    # shelf + jars + copper pans
    cr.set_source_rgb(0.55, 0.33, 0.18); cr.rectangle(40, 520, 520, 18); cr.fill()
    for i, col in enumerate(((0.95, 0.95, 0.92), (0.98, 0.85, 0.55), (0.85, 0.40, 0.30), (0.55, 0.75, 0.55))):
        x = 70 + i * 120
        P.rrect(cr, x, 400, 90, 120, 18); cr.set_source_rgba(*col, 0.95); cr.fill()
        P.rrect(cr, x + 8, 388, 74, 22, 8); cr.set_source_rgb(0.55, 0.33, 0.18); cr.fill()
        P.rrect(cr, x + 15, 440, 60, 34, 6); cr.set_source_rgba(1, 1, 1, 0.8); cr.fill()
    for i, r in enumerate((52, 64)):
        x = 140 + i * 190
        cr.set_source_rgb(0.55, 0.33, 0.18); cr.rectangle(x - 4, 560, 8, 60); cr.fill()
        cr.set_source_rgb(0.80, 0.45, 0.25); cr.arc(x, 640 + r, r, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 0.8, 0.6, 0.5); cr.arc(x - r * 0.3, 640 + r * 0.7, r * 0.35, 0, 2 * math.pi); cr.fill()
    # floor: checkerboard
    for r in range(8):
        for c in range(14):
            y = 1330 + r * 80
            cr.set_source_rgb(*((0.86, 0.28, 0.28) if (r + c) % 2 else (0.98, 0.95, 0.88)))
            cr.rectangle(c * 80, y, 80, 80); cr.fill()
    cr.set_source_rgb(0.60, 0.36, 0.20); cr.rectangle(0, 1318, W, 16); cr.fill()
    return s


BG = make_bg()
rng0 = random.Random(5)
WSNOW = [(rng0.uniform(670, 930), rng0.uniform(0, 224), rng0.uniform(2, 5)) for _ in range(40)]


def oven(cr, t):
    shake = 0
    if DIAL_T + 0.3 <= t < OPEN_T:
        shake = 5 * math.sin(t * 70)
    hot = P.clamp((t - DIAL_T - 0.3) / 1.2) * (1 - P.clamp((t - OPEN_T) / 0.6))
    cr.save(); cr.translate(shake, 0)
    P.rrect(cr, OX, OY, OW, OH, 26); cr.set_source_rgb(0.30, 0.62, 0.66); cr.fill()
    P.rrect(cr, OX, OY, OW, 110, 26); cr.set_source_rgb(0.22, 0.50, 0.55); cr.fill()
    # timer display
    P.rrect(cr, OX + 70, OY + 22, 120, 60, 10); cr.set_source_rgb(0.08, 0.10, 0.12); cr.fill()
    if t < DIAL_T + 0.2:
        disp = "12:00" if t >= TRAY_T + 0.3 else "--:--"
    elif t < OPEN_T:
        disp = "MAX!!" if int(t * 6) % 2 == 0 else ""
    else:
        disp = "DONE"
    text(cr, disp, OX + 130, OY + 52, 34, (1, 0.35, 0.3) if t >= DIAL_T + 0.2 else (0.4, 1, 0.6), fam="DejaVu Sans Mono", maxw=104)
    # dials
    for i, dx in enumerate((35, 225)):
        cx, cy = OX + dx, OY + 52
        cr.set_source_rgb(0.95, 0.95, 0.92); cr.arc(cx, cy, 24, 0, 2 * math.pi); cr.fill()
        ang = -2.2
        if i == 1 and t >= DIAL_T:
            ang = -2.2 + 4.4 * P.ease_out(P.clamp((t - DIAL_T) / 0.35))
        cr.set_source_rgb(*INK); cr.set_line_width(6); cr.move_to(cx, cy); cr.line_to(cx + 18 * math.sin(ang), cy - 18 * math.cos(ang)); cr.stroke()
    # door
    op = P.ease_back(P.clamp((t - OPEN_T) / 0.35)) if t >= OPEN_T else 0
    dy = OY + 130
    P.rrect(cr, OX + 20, dy, OW - 40, OH - 150, 18)
    cr.set_source_rgb(0.12, 0.10, 0.10) if op < 0.05 else cr.set_source_rgb(1.0, 0.85, 0.45)
    cr.fill()
    if hot > 0:
        P.rrect(cr, OX + 20, dy, OW - 40, OH - 150, 18); cr.set_source_rgba(1, 0.35, 0.1, 0.75 * hot); cr.fill()
    if op < 0.05:
        P.rrect(cr, OX + 45, dy + 30, OW - 90, OH - 230, 12); cr.set_source_rgba(1, 0.6, 0.25, 0.25 + 0.6 * hot); cr.fill()
        cr.set_source_rgb(0.85, 0.85, 0.82); P.rrect(cr, OX + 50, dy + 8, OW - 100, 14, 7); cr.fill()
    else:
        # door swung down
        cr.save(); cr.translate(OX + 20, OY + OH - 20); cr.scale(1, -0.2 * op)
        P.rrect(cr, 0, 0, OW - 40, OH - 150, 18); cr.set_source_rgb(0.25, 0.55, 0.60); cr.fill(); cr.restore()
    cr.restore()
    return hot, op


def table(cr):
    cr.set_source_rgb(0.62, 0.38, 0.22); cr.rectangle(370, 1200, 280, 130); cr.fill()
    cr.set_source_rgb(0.74, 0.48, 0.28); P.rrect(cr, 340, 1170, 340, 40, 12); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12); cr.rectangle(370, 1210, 280, 12); cr.fill()


def star_path(cr, x, y, r, rot=0.0, inner=0.5):
    P.star(cr, x, y, r, 5, inner, -math.pi / 2 + rot)


def cookie(cr, x, y, r, rot, t, face=True):
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    # glow
    g = cairo.RadialGradient(0, 0, r * 0.4, 0, 0, r * 1.7)
    g.add_color_stop_rgba(0, 1, 0.92, 0.55, 0.6); g.add_color_stop_rgba(1, 1, 0.92, 0.55, 0)
    cr.set_source(g); cr.arc(0, 0, r * 1.7, 0, 2 * math.pi); cr.fill()
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    star_path(cr, 0, 0, r, 0, 0.52); cr.set_source_rgb(0.80, 0.52, 0.22); cr.set_line_width(r * 0.12); cr.stroke_preserve()
    cr.set_source_rgb(*GOLD); cr.fill()
    star_path(cr, 0, 0, r * 0.88, 0, 0.52); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(r * 0.035); cr.set_dash([r * 0.06, r * 0.05]); cr.stroke(); cr.set_dash([])
    if face:
        s = r / 230
        cr.scale(s, s)
        # icing face of the Boss: brows, eyes, big mustache, green hat
        cr.set_source_rgb(0.10, 0.42, 0.30)
        cr.move_to(-80, -60); cr.curve_to(-40, -170, 40, -190, 120, -150); cr.line_to(80, -60); cr.close_path(); cr.fill()
        cr.set_source_rgb(1, 1, 1); P.rrect(cr, -92, -78, 184, 30, 15); cr.fill(); cr.arc(122, -150, 16, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(*INK)
        for s_ in (-1, 1):
            cr.arc(s_ * 34, -10, 12, 0, 2 * math.pi); cr.fill()
        cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for s_ in (-1, 1):
            cr.move_to(s_ * 58, -40); cr.line_to(s_ * 14, -32); cr.stroke()
        cr.set_source_rgb(1, 1, 1)
        for s_ in (-1, 1):
            cr.save(); cr.translate(s_ * 34, 40); cr.rotate(s_ * 0.25); cr.scale(1, 0.45); cr.arc(0, 0, 42, 0, 2 * math.pi); cr.restore(); cr.fill()
        cr.set_source_rgb(0.95, 0.35, 0.40); cr.arc(0, 18, 14, 0, 2 * math.pi); cr.fill()
        # sprinkles
        rr = random.Random(8)
        for _ in range(38):
            a = rr.uniform(0, 2 * math.pi); d = rr.uniform(60, 190)
            px, py = d * math.cos(a), d * math.sin(a) + 10
            if abs(px) < 100 and -170 < py < 70: continue
            cr.save(); cr.translate(px, py); cr.rotate(rr.uniform(0, 3))
            cr.set_source_rgb(*rr.choice([(0.95, 0.3, 0.35), (0.3, 0.7, 0.95), (1, 1, 1), (0.4, 0.85, 0.5), (1, 0.85, 0.3)]))
            P.rrect(cr, -9, -3, 18, 6, 3); cr.fill(); cr.restore()
    cr.restore()


def sack(cr, t):
    tilt = 0.0
    if 5.3 <= t < POOF_T + 0.8:
        tilt = 1.2 * P.ease_out(P.clamp((t - 5.3) / 0.5))
    elif t >= POOF_T + 0.8:
        tilt = 1.2 * (1 - P.clamp((t - POOF_T - 0.8) / 0.5))
    if t >= 8.0:
        return
    cr.save(); cr.translate(160, 1330); cr.rotate(tilt)
    cr.set_source_rgb(0.92, 0.86, 0.72)
    cr.move_to(-90, 0); cr.curve_to(-110, -150, -80, -270, -60, -300); cr.line_to(60, -300); cr.curve_to(80, -270, 110, -150, 90, 0); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.75, 0.62, 0.45); cr.set_line_width(8); cr.move_to(-62, -290); cr.line_to(62, -290); cr.stroke()
    text(cr, "FLOUR", 0, -150, 44, (0.55, 0.33, 0.18), fam=TITLE, maxw=150)
    cr.restore()


def flour_dust(cr, x, y, a):
    if a <= 0: return
    rr = random.Random(int(x))
    cr.set_source_rgba(1, 1, 1, 0.55 * a)
    cr.arc(x, y, 95, 0, 2 * math.pi); cr.fill()
    for _ in range(30):
        cr.set_source_rgba(1, 1, 1, 0.8 * a); cr.arc(x + rr.uniform(-120, 120), y + rr.uniform(-140, 260), rr.uniform(4, 14), 0, 2 * math.pi); cr.fill()


bubble = None
confetti = []
crng = random.Random(11)


def frame(cr, fi):
    global confetti
    t = fi / FPS
    shake = 0
    if CLUNK_T <= t < CLUNK_T + 0.4: shake = 16 * (CLUNK_T + 0.4 - t) / 0.4
    if POOF_T <= t < POOF_T + 0.3: shake = 10
    cr.save()
    if shake: cr.translate(shake * math.sin(fi * 2.3), shake * math.cos(fi * 3.1))
    cr.set_source_surface(BG, 0, 0); cr.paint()
    for (x, y, r) in WSNOW:
        yy = 268 + (y + t * 40) % 224
        cr.set_source_rgba(1, 1, 1, 0.9); cr.arc(x, yy, r, 0, 2 * math.pi); cr.fill()
    hot, op = oven(cr, t)
    # oven light beams once open
    if op > 0:
        cr.save()
        for k in range(7):
            a = -math.pi / 2 + (k - 3) * 0.28 + 0.05 * math.sin(t * 2 + k)
            cr.move_to(OX + OW / 2, OY + 260)
            cr.line_to(OX + OW / 2 + 1400 * math.cos(a - 0.06), OY + 260 + 1400 * math.sin(a - 0.06))
            cr.line_to(OX + OW / 2 + 1400 * math.cos(a + 0.06), OY + 260 + 1400 * math.sin(a + 0.06)); cr.close_path()
            cr.set_source_rgba(1, 0.95, 0.6, 0.20 * min(1, op)); cr.fill()
        cr.restore()
    soft = P.clamp((t - 25.2) / 0.9)
    worried = 1.0 if t < 25 else 1 - soft
    BN.draw_boss(cr, t, 0.0, soft)
    BN.draw_new(cr, t, BN.NX, nervous=worried if t < 22 or t > 25 else 0.0)
    # flour on faces after the POOF (fades slowly)
    fa = P.clamp((t - POOF_T) / 0.2) * (1 - P.clamp((t - 9.0) / 4.0)) if t >= POOF_T else 0
    flour_dust(cr, BN.BX, BN.FLOOR - 480, fa)
    flour_dust(cr, BN.NX, BN.FLOOR - 320, fa)
    sack(cr, t)
    table(cr)
    # mixing bowl, then dough slab
    if t < 10.5:
        cr.set_source_rgb(0.85, 0.90, 0.95); cr.move_to(420, 1150); cr.curve_to(430, 1210, 590, 1210, 600, 1150); cr.close_path(); cr.fill()
        cr.set_source_rgb(0.6, 0.7, 0.8); cr.set_line_width(5); cr.move_to(410, 1150); cr.line_to(610, 1150); cr.stroke()
        if t >= POOF_T:
            cr.set_source_rgb(1, 1, 1); cr.save(); cr.translate(510, 1150); cr.scale(1, 0.6); cr.arc(0, 0, 140, math.pi, 2 * math.pi); cr.restore(); cr.fill()
    elif t < TRAY_T:
        cr.set_source_rgb(0.96, 0.82, 0.58); P.rrect(cr, 360, 1120, 300, 54, 24); cr.fill()
        if t >= CLUNK_T:
            cr.set_source_rgb(0.90, 0.72, 0.45); P.star(cr, 510, 1146, 120, 5, 0.5); cr.save(); cr.translate(510, 1146); cr.restore()
            cr.save(); cr.translate(510, 1146); cr.scale(1, 0.22); P.star(cr, 0, 0, 150, 5, 0.5); cr.restore(); cr.set_source_rgb(0.86, 0.66, 0.38); cr.fill()
    # giant cutter falls
    if 11.1 <= t < 13.6:
        u = P.clamp((t - 11.1) / (CLUNK_T - 11.1))
        y = -200 + (1020 + 200) * u ** 2
        lift = P.clamp((t - 13.0) / 0.6)
        y -= 1400 * lift ** 2
        cr.save(); cr.translate(510, y); cr.scale(1, 0.9)
        P.star(cr, 0, 0, 160, 5, 0.5); cr.set_source_rgb(0.75, 0.78, 0.84); cr.set_line_width(26); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
        cr.set_source_rgb(0.90, 0.92, 0.96); cr.set_line_width(10); cr.stroke()
        cr.restore()
    # tray slides into oven
    if TRAY_T <= t < TRAY_T + 0.5:
        u = (t - TRAY_T) / 0.5
        cr.save(); cr.translate(510, 1146 - 230 * u); cr.scale(1 - 0.6 * u, 0.22 * (1 - 0.6 * u))
        P.star(cr, 0, 0, 150, 5, 0.5); cr.set_source_rgb(0.86, 0.66, 0.38); cr.fill(); cr.restore()
    # smoke puffs while MAX
    if hot > 0:
        rr = random.Random(fi // 3)
        for k in range(5):
            ph = (t * 0.8 + k / 5) % 1
            cr.set_source_rgba(0.35, 0.33, 0.35, 0.35 * hot * (1 - ph))
            cr.arc(OX + OW / 2 + 60 * math.sin(k * 2 + t), OY - 30 - 300 * ph, 40 + 60 * ph, 0, 2 * math.pi); cr.fill()
    # cookie rises out of the oven
    if t >= OPEN_T + 0.1:
        u = P.ease_out(P.clamp((t - OPEN_T - 0.1) / 1.1))
        x = OX + OW / 2 + (500 - OX - OW / 2) * u
        y = OY + 300 + (720 - OY - 300) * u + 10 * math.sin(t * 2.4)
        r = 60 + 145 * u
        rot = (1 - u) * 6.3 + 0.04 * math.sin(t * 1.8)
        cookie(cr, x, y, r, rot, t, face=True)
    # POOF cloud
    if POOF_T <= t < POOF_T + 2.0:
        u = (t - POOF_T) / 2.0
        a = 1 - P.clamp((u - 0.25) / 0.75)
        rr = random.Random(3)
        for k in range(26):
            x = rr.uniform(0, W); y = rr.uniform(500, 1500)
            r = rr.uniform(120, 300) * (0.4 + 0.8 * P.ease_out(min(1, u * 4)))
            cr.set_source_rgba(1, 1, 1, 0.85 * a); cr.arc(x, y - 80 * u, r, 0, 2 * math.pi); cr.fill()
        text(cr, "POOF!", 500, 1000, 150 * P.ease_back(P.clamp(u * 6)), (0.86, 0.58, 0.25), a, fam=TITLE, outline=12)
    if CLUNK_T <= t < CLUNK_T + 1.0:
        k = (t - CLUNK_T)
        text(cr, "CLUNK!", 500, 980 - 40 * k, 120 * P.ease_back(min(1, k * 5)), (0.75, 0.78, 0.84), 1 - P.clamp((k - 0.6) / 0.4), fam=TITLE, outline=11)
    if DIAL_T <= t < DIAL_T + 0.9:
        k = t - DIAL_T
        text(cr, "click... click... CLICK", 520, 700, 52, INK, 1 - P.clamp((k - 0.6) / 0.3), fam=TITLE, maxw=560, outline=0)
    if DIAL_T + 0.9 <= t < OPEN_T:
        if int(t * 5) % 2 == 0:
            text(cr, "BEEP! BEEP!", 510, 690, 82, (0.95, 0.2, 0.2), 1, fam=TITLE, outline=10, ocol=(1, 1, 1))
    if OPEN_T <= t < OPEN_T + 1.0:
        k = t - OPEN_T
        text(cr, "DING!", 780, 640 - 30 * k, 96 * P.ease_back(min(1, k * 5)), (1, 0.85, 0.3), 1 - P.clamp((k - 0.6) / 0.4), fam=TITLE, outline=10)
    # confetti sprinkles on YESSS
    if fi == int(28.3 * FPS):
        for _ in range(140):
            a = crng.uniform(0, 2 * math.pi); sp = crng.uniform(300, 1100)
            confetti.append([500, 720, math.cos(a) * sp, math.sin(a) * sp - 400,
                             crng.choice([(0.95, 0.3, 0.35), (0.3, 0.7, 0.95), (1, 1, 1), (0.4, 0.85, 0.5), (1, 0.85, 0.3)]), crng.uniform(0, 6)])
    for c in confetti:
        c[0] += c[2] / FPS; c[1] += c[3] / FPS; c[2] *= 0.97; c[3] += 1500 / FPS; c[5] += 0.3
    confetti = [c for c in confetti if c[1] < H + 50]
    for c in confetti:
        cr.save(); cr.translate(c[0], c[1]); cr.rotate(c[5]); cr.set_source_rgb(*c[4]); P.rrect(cr, -10, -4, 20, 8, 4); cr.fill(); cr.restore()
    # happy tear on boss
    if soft > 0.3:
        cr.set_source_rgba(0.5, 0.8, 1, 0.9); ty = BN.FLOOR - 470 + 60 * ((t * 0.8) % 1)
        cr.arc(BN.BX - 40, ty, 9, 0, 2 * math.pi); cr.fill()
    cr.restore()
    # bubbles (tails point at the speaker's head)
    for (w_, s, a, b) in LINES:
        if a - 0.05 <= t < b + 0.05:
            tip = (BN.BX, BN.FLOOR - 600) if w_ == "B" else (BN.NX, BN.FLOOR - 440)
            bubble2(cr, w_, s, t, a, b, tip)
    # header
    if t < 2.3:
        sc = P.ease_back(P.clamp(t / 0.35))
        cr.save(); cr.translate(500, 380); cr.rotate(-0.03); cr.scale(max(sc, 0.01), max(sc, 0.01))
        P.rrect(cr, -410, -160, 820, 320, 40); cr.set_source_rgb(0.98, 0.96, 0.88); cr.fill()
        cr.set_source_rgb(*INK); cr.set_line_width(8); P.rrect(cr, -410, -160, 820, 320, 40); cr.stroke()
        text(cr, "BOSS vs NEW GUY", 0, -75, 92, (0.10, 0.42, 0.30), fam=TITLE, maxw=740)
        text(cr, "DAY 3", 0, 15, 84, (0.86, 0.18, 0.22), fam=TITLE)
        text(cr, "New Guy bakes the cookies", 0, 100, 50, INK, maxw=740)
        cr.restore()
    else:
        P.rrect(cr, 290, 118, 420, 56, 28); cr.set_source_rgba(0.98, 0.96, 0.88, 0.92); cr.fill()
        text(cr, "BOSS vs NEW GUY · DAY 3", 500, 146, 28, INK, fam=TITLE, maxw=390)
    if t >= 29.6:
        u = t - 29.6; a = P.clamp(u / 0.3)
        sc = 0.9 + 0.1 * P.ease_back(P.clamp(u / 0.4))
        cr.save(); cr.translate(500, 420); cr.scale(sc, sc)
        P.rrect(cr, -420, -180, 840, 360, 40); cr.set_source_rgba(0.98, 0.96, 0.88, 0.96 * a); cr.fill()
        cr.set_source_rgba(*INK, a); cr.set_line_width(7); P.rrect(cr, -420, -180, 840, 360, 40); cr.stroke()
        text(cr, "DAY 4 TOMORROW (FINALE):", 0, -100, 56, (0.86, 0.18, 0.22), a, fam=TITLE, maxw=760)
        text(cr, "New Guy meets SANTA", 0, -20, 64, INK, a, maxw=760)
        text(cr, "Follow so you don't miss it", 0, 65, 46, (0.10, 0.42, 0.30), a)
        text(cr, "What should Santa give him?", 0, 132, 36, (0.45, 0.3, 0.5), a, bold=False, maxw=760)
        cr.restore()


def bubble2(cr, who, s, t, t0, t1, tip):
    a = P.clamp((t - t0) / 0.15) * P.clamp((t1 - t) / 0.15)
    if a <= 0: return
    sc = 0.85 + 0.15 * P.ease_back(P.clamp((t - t0) / 0.25))
    cy = 380 if who == "B" else 460
    cr.save(); cr.translate(500, cy); cr.scale(sc, sc); cr.translate(-500, -cy)
    cr.select_font_face(BN.BUB, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    lines = BN._wrap(cr, s, 62, 720)
    hh = 86 * len(lines) + 60
    col = (1, 1, 1) if who == "N" else (1, 0.96, 0.82)
    P.rrect(cr, 100, cy - hh / 2, 800, hh, 50)
    cr.set_source_rgba(*col, a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.set_line_width(6); cr.stroke()
    tx = min(820, max(180, tip[0])); ty = max(cy + hh / 2 + 40, min(tip[1], cy + hh / 2 + 200))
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


def audio(path):
    tr = P.Track(DUR)
    rng = random.Random(4)
    # bouncy bakery swing (F major, 126 bpm): walking bass + vibes + brushes; drops out for punchlines
    beat = 60 / 126
    prog = [(87.31, [349.23, 440.0, 523.25]), (116.54, [349.23, 466.16, 587.33]), (98.0, [349.23, 440.0, 587.33]), (130.81, [329.63, 392.0, 523.25])]
    walk = [0, 4, 7, 9]
    tt, k = 0.0, 0
    while tt < DUR - 0.5:
        quiet = (POOF_T - 0.1 < tt < POOF_T + 1.0) or (CLUNK_T - 0.1 < tt < CLUNK_T + 0.6) or (DIAL_T + 0.3 < tt < OPEN_T + 0.2) or (23.4 < tt < 25.2)
        root, ch = prog[(k // 4) % 4]
        if not quiet:
            tr.add(tt, P.tone(root * 2 ** (walk[k % 4] / 12), 0.4, 0.13, 0.004, 0.18, "sine"))
            if k % 2 == 1:
                for f in ch:
                    tr.add(tt + beat * 0.66, P.bell(f, 0.5, 0.035))
            tr.add(tt + beat * 0.66, P.noise(0.08, 0.04, 0.05))
            tr.add(tt, P.noise(0.12, 0.03, 0.08, hp=False))
        tt += beat; k += 1
    tr.add(0, P.whoosh(0.4, 0.25)); tr.add(0.1, P.pop(0.3))
    for (w_, s, a, b) in LINES:
        BN.blips(tr, a, b, 150 if w_ == "B" else 520, rng)
    # sack slide + POOF
    tr.add(5.3, P.whoosh(0.6, 0.18))
    n = int(1.4 * P.SR); x = np.arange(n) / P.SR
    poof = np.convolve(np.random.RandomState(5).randn(n), np.ones(40) / 40, "same") * np.minimum(1, x / 0.01) * np.exp(-x * 2.5)
    tr.add(POOF_T, poof * 1.6); tr.add(POOF_T, P.kick(0.5))
    # cutter whistle + CLUNK
    n = int(1.1 * P.SR); x = np.arange(n) / P.SR
    tr.add(11.1, np.sin(2 * np.pi * np.cumsum(1500 - 900 * x / 1.1) / P.SR) * 0.08)
    tr.add(CLUNK_T, P.kick(0.9)); tr.add(CLUNK_T, P.bell(220, 1.2, 0.18)); tr.add(CLUNK_T, P.noise(0.2, 0.3, 0.06))
    tr.add(13.0, P.whoosh(0.5, 0.15))
    tr.add(TRAY_T, P.whoosh(0.4, 0.2)); tr.add(TRAY_T + 0.45, P.tick(0.25))
    # dial clicks, alarm, rumble
    for i in range(6):
        tr.add(DIAL_T + i * 0.06, P.tick(0.22))
    tt = DIAL_T + 0.4
    while tt < OPEN_T - 0.1:
        tr.add(tt, P.tone(1046, 0.12, 0.10, 0.002, 0.1, "square")); tt += 0.2
    n = int((OPEN_T - DIAL_T) * P.SR); x = np.arange(n) / P.SR
    rum = np.convolve(np.random.RandomState(2).randn(n), np.ones(60) / 60, "same") * np.minimum(1, x / 0.8)
    tr.add(DIAL_T + 0.2, rum * 0.9)
    tr.add(OPEN_T, P.ding(0.35)); tr.add(OPEN_T + 0.05, P.chime_up(0.3))
    for f in (523.25, 659.25, 783.99, 1046.5):
        tr.add(OPEN_T + 0.2, P.tone(f, 2.6, 0.05, 0.3, 1.8, "tri"))
    for f in (587.33, 739.99, 880.0):
        tr.add(26.6, P.bell(f, 2.0, 0.07))
    tr.add(28.3, P.noise(0.3, 0.2, 0.1)); tr.add(28.3, P.chime_up(0.3))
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
                surf.write_to_png(os.path.join(out, f"bn3_{fi / FPS:.1f}.png"))
    else:
        P.render(lambda cr, t: frame(cr, int(round(t * FPS))), DUR, type("Tr", (), {"write": staticmethod(audio)}), os.path.join(out, "boss-vs-new-guy-day-3.mp4"))
