"""Boss vs New Guy — North Pole edition, Day 1 (trend: "Boss vs New Guy" skit format).
Flat-vector cartoon skit: grumpy Boss Elf tests the nervous New Guy; tape-ball wrap, upside-down
list, toy-car test, wholesome twist (the tape ball hides a BEST BOSS mug -> "You're hired").
Look: mint workshop wall, mustard floor, coral accents; Comic Relief bubbles, TeX Gyre Adventor titles.
usage: python3 boss_new_guy.py OUTDIR [still t1 t2 ...]"""
import os, sys, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 31.0
FLOOR = 1330
BX, NX = 720, 290          # boss / new guy x
TITLE = "TeX Gyre Adventor"
BUB = "Comic Relief"
INK = (0.13, 0.12, 0.18)
SKIN_B = (0.78, 0.55, 0.40)
SKIN_N = (1.0, 0.82, 0.68)

# (who, text, t0, t1)
LINES = [
    ("B", "New guy! Wrap this gift.", 2.2, 4.0),
    ("B", "...That's a ball of tape.", 6.4, 8.3),
    ("N", "It's EXTRA secure!", 8.3, 10.0),
    ("B", "Check the Nice List. Twice.", 10.2, 12.0),
    ("N", "Checked it twice!", 13.2, 14.4),
    ("B", "It's UPSIDE DOWN.", 14.4, 15.9),
    ("B", "Test the toys.", 16.0, 17.0),
    ("N", "Toy works!", 20.0, 21.0),
    ("B", "Give me ONE reason not to fire you.", 21.1, 23.0),
    ("N", "I made you this!", 23.0, 24.2),
    ("B", "...You're hired.", 25.6, 27.4),
]


def text(cr, s, x, y, size, col, a=1.0, fam=BUB, bold=True, maxw=860, outline=0, ocol=INK):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    e = cr.text_extents(s)
    if e[2] > maxw:
        size *= maxw / e[2]; cr.set_font_size(size); e = cr.text_extents(s)
    cr.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1])
    cr.text_path(s)
    if outline:
        cr.set_source_rgba(*ocol, a); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    c = P.hexc(col) if isinstance(col, str) else col
    cr.set_source_rgba(*c[:3], a); cr.fill()


def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(s)
    cr.set_source_rgb(0.62, 0.86, 0.80); cr.paint()
    for i in range(0, W, 120):  # wall planks
        cr.set_source_rgba(0, 0, 0, 0.05 if (i // 120) % 2 else 0.0); cr.rectangle(i, 0, 120, FLOOR); cr.fill()
        cr.set_source_rgba(0, 0, 0, 0.08); cr.rectangle(i, 0, 3, FLOOR); cr.fill()
    # window with snow
    P.rrect(cr, 620, 230 + 380, 280, 240, 20); cr.set_source_rgb(0.95, 0.55, 0.45); cr.fill()
    P.rrect(cr, 638, 248 + 380, 244, 204, 12); cr.set_source_rgb(0.20, 0.28, 0.48); cr.fill()
    cr.set_source_rgb(0.95, 0.55, 0.45); cr.rectangle(756, 628, 8, 204); cr.fill(); cr.rectangle(638, 726, 244, 8); cr.fill()
    # shelf with toys (left)
    cr.set_source_rgb(0.62, 0.40, 0.24); cr.rectangle(70, 760, 360, 18); cr.fill()
    for (x, col) in ((110, (0.95, 0.4, 0.4)), (190, (0.98, 0.78, 0.3)), (270, (0.4, 0.6, 0.95)), (350, (0.95, 0.5, 0.75))):
        P.rrect(cr, x - 30, 700, 60, 60, 8); cr.set_source_rgb(*col); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.8); cr.rectangle(x - 4, 700, 8, 60); cr.fill()
    # bunting
    for k in range(10):
        x = 60 + k * 90
        cr.set_source_rgb(*((0.96, 0.45, 0.40) if k % 2 else (0.98, 0.80, 0.35)))
        cr.move_to(x, 560); cr.line_to(x + 80, 560); cr.line_to(x + 40, 620); cr.close_path(); cr.fill()
    cr.set_source_rgba(*INK, 0.5); cr.set_line_width(3); cr.move_to(40, 560); cr.line_to(1040, 560); cr.stroke()
    # floor
    cr.set_source_rgb(0.93, 0.74, 0.35); cr.rectangle(0, FLOOR, W, H - FLOOR); cr.fill()
    for k in range(12):
        cr.set_source_rgba(0.6, 0.4, 0.1, 0.2); cr.rectangle(0, FLOOR + k * 50, W, 3); cr.fill()
    return s


BG = make_bg()


def speaking(who, t):
    for (w, s, a, b) in LINES:
        if w == who and a <= t < b:
            return 0.5 + 0.5 * math.sin(t * 28)
    return 0.0


def draw_boss(cr, t, hat_off=0.0, soft=0.0):
    bob = 4 * math.sin(t * 2.2)
    cr.save(); cr.translate(BX, FLOOR + bob * 0.3)
    # shadow
    cr.set_source_rgba(0, 0, 0, 0.18); cr.save(); cr.scale(1, 0.18); cr.arc(0, 0, 130, 0, 2 * math.pi); cr.restore(); cr.fill()
    # legs/boots
    cr.set_source_rgb(0.25, 0.15, 0.1)
    for s_ in (-1, 1):
        P.rrect(cr, s_ * 45 - 30, -60, 60, 60, 16); cr.fill()
    # body coat
    P.rrect(cr, -110, -400 + bob, 220, 350, 60); cr.set_source_rgb(0.10, 0.42, 0.30); cr.fill()
    cr.set_source_rgb(0.2, 0.12, 0.08); cr.rectangle(-110, -170 + bob, 220, 34); cr.fill()
    cr.set_source_rgb(0.98, 0.8, 0.3); P.rrect(cr, -26, -176 + bob, 52, 46, 8); cr.fill()
    # arm + clipboard
    cr.set_source_rgb(0.08, 0.36, 0.26); P.rrect(cr, -150, -360 + bob, 60, 200, 30); cr.fill()
    cr.save(); cr.translate(-150, -190 + bob); cr.rotate(-0.15)
    P.rrect(cr, -55, -80, 110, 150, 10); cr.set_source_rgb(0.75, 0.55, 0.32); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.rectangle(-42, -60, 84, 120); cr.fill()
    cr.set_source_rgba(*INK, 0.5); cr.set_line_width(4)
    for k in range(4):
        cr.move_to(-30, -40 + k * 26); cr.line_to(30, -40 + k * 26); cr.stroke()
    cr.restore()
    # head
    hy = -480 + bob
    for s_ in (-1, 1):  # ears
        cr.set_source_rgb(*SKIN_B); cr.move_to(s_ * 80, hy - 10); cr.line_to(s_ * 140, hy - 50); cr.line_to(s_ * 85, hy + 25); cr.close_path(); cr.fill()
    cr.set_source_rgb(*SKIN_B); cr.arc(0, hy, 95, 0, 2 * math.pi); cr.fill()
    # brows (grumpy -> soft)
    cr.set_source_rgb(0.85, 0.85, 0.85); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    tilt = 18 * (1 - soft) - 10 * soft
    for s_ in (-1, 1):
        cr.move_to(s_ * 62, hy - 40 - tilt * 0.2); cr.line_to(s_ * 14, hy - 40 + tilt); cr.stroke()
    # eyes
    er = 10 + 8 * soft
    for s_ in (-1, 1):
        cr.set_source_rgb(*INK); cr.arc(s_ * 36, hy - 12, er, 0, 2 * math.pi); cr.fill()
        if soft > 0.3:
            cr.set_source_rgb(1, 1, 1); cr.arc(s_ * 36 - 4, hy - 17, er * 0.35, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(0.5, 0.8, 1, soft * 0.8); cr.arc(s_ * 36, hy + 6, 6, 0, math.pi); cr.fill()
    if soft > 0.3:
        for s_ in (-1, 1):
            cr.set_source_rgba(1, 0.4, 0.45, 0.5 * soft); cr.arc(s_ * 60, hy + 18, 16, 0, 2 * math.pi); cr.fill()
    # nose
    cr.set_source_rgb(0.68, 0.42, 0.30); cr.arc(0, hy + 10, 18, 0, 2 * math.pi); cr.fill()
    # mouth (under mustache)
    m = speaking("B", t)
    cr.set_source_rgb(0.35, 0.08, 0.1); cr.save(); cr.translate(0, hy + 52); cr.scale(1, 0.25 + 0.75 * m)
    cr.arc(0, 0, 22, 0, 2 * math.pi); cr.restore(); cr.fill()
    # mustache
    tremble = 3 * math.sin(t * 40) * soft
    cr.set_source_rgb(0.9, 0.9, 0.9)
    for s_ in (-1, 1):
        cr.save(); cr.translate(s_ * 34, hy + 36 + tremble); cr.rotate(s_ * (0.25 - 0.4 * soft)); cr.scale(1, 0.45)
        cr.arc(0, 0, 42, 0, 2 * math.pi); cr.restore(); cr.fill()
    # hat (can be blown off)
    if hat_off < 1.0:
        hx = 0 + hat_off * 300; hyy = hy - 70 - hat_off * 500 * math.sin(hat_off * math.pi) - hat_off * 30
        cr.save(); cr.translate(hx, hyy); cr.rotate(hat_off * 4)
        cr.set_source_rgb(0.10, 0.42, 0.30); cr.move_to(-95, 20); cr.curve_to(-40, -120, 40, -170, 150, -120); cr.line_to(95, 20); cr.close_path(); cr.fill()
        cr.set_source_rgb(0.95, 0.95, 0.95); P.rrect(cr, -105, 0, 210, 36, 18); cr.fill()
        cr.arc(150, -120, 18, 0, 2 * math.pi); cr.fill()
        cr.restore()
    else:
        cr.set_source_rgb(0.85, 0.85, 0.85); cr.arc(0, hy - 92, 14, 0, 2 * math.pi); cr.fill()  # single tuft
    cr.restore()


def draw_new(cr, t, x=NX, spin=0.0, holding=None, nervous=1.0):
    bob = 6 * math.sin(t * 3.1)
    cr.save(); cr.translate(x, FLOOR)
    cr.set_source_rgba(0, 0, 0, 0.18); cr.save(); cr.scale(1, 0.18); cr.arc(0, 0, 100, 0, 2 * math.pi); cr.restore(); cr.fill()
    if spin:
        cr.scale(max(0.15, abs(math.cos(spin))), 1)
    cr.set_source_rgb(0.3, 0.18, 0.12)
    for s_ in (-1, 1):
        P.rrect(cr, s_ * 34 - 24, -46, 48, 46, 14); cr.fill()
    cr.set_source_rgb(0.90, 0.30, 0.30); cr.arc(0, -150 + bob, 100, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(0.98, 0.8, 0.3); cr.rectangle(-100, -150 + bob, 200, 22); cr.fill()
    hy = -320 + bob
    for s_ in (-1, 1):
        cr.set_source_rgb(*SKIN_N); cr.move_to(s_ * 85, hy); cr.line_to(s_ * 145, hy - 40); cr.line_to(s_ * 92, hy + 32); cr.close_path(); cr.fill()
    cr.set_source_rgb(*SKIN_N); cr.arc(0, hy, 100, 0, 2 * math.pi); cr.fill()
    # big eyes
    look = 8
    for s_ in (-1, 1):
        cr.set_source_rgb(1, 1, 1); cr.arc(s_ * 38, hy - 5, 30, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(*INK); cr.arc(s_ * 38 + look, hy - 2, 17, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(1, 1, 1); cr.arc(s_ * 38 + look - 6, hy - 9, 6, 0, 2 * math.pi); cr.fill()
    for s_ in (-1, 1):
        cr.set_source_rgba(1, 0.45, 0.5, 0.55); cr.arc(s_ * 62, hy + 35, 15, 0, 2 * math.pi); cr.fill()
    m = speaking("N", t)
    cr.set_source_rgb(0.4, 0.08, 0.12)
    if m > 0:
        cr.save(); cr.translate(0, hy + 48); cr.scale(1, 0.4 + 0.8 * m); cr.arc(0, 0, 20, 0, 2 * math.pi); cr.restore(); cr.fill()
    else:
        cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.arc(0, hy + 38, 22, 0.3, math.pi - 0.3); cr.stroke()
    if nervous > 0:
        cr.set_source_rgba(0.5, 0.8, 1, 0.9 * nervous)
        sy = hy - 60 + 10 * ((t * 1.5) % 1)
        cr.move_to(95, sy - 22); cr.curve_to(80, sy, 85, sy + 15, 95, sy + 15); cr.curve_to(105, sy + 15, 110, sy, 95, sy - 22); cr.fill()
    # floppy oversized hat
    flop = 0.2 * math.sin(t * 2.5)
    cr.set_source_rgb(0.90, 0.30, 0.30)
    cr.move_to(-110, hy - 60); cr.curve_to(-60, hy - 230, 60, hy - 260, 140 + 30 * flop, hy - 150); cr.line_to(110, hy - 60); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.98, 0.98, 0.98); P.rrect(cr, -118, hy - 80, 236, 40, 20); cr.fill()
    cr.arc(145 + 30 * flop, hy - 150, 20, 0, 2 * math.pi); cr.fill()
    cr.restore()


def draw_gift(cr, x, y, s=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgb(0.40, 0.55, 0.95); P.rrect(cr, -60, -60, 120, 110, 10); cr.fill()
    cr.set_source_rgb(0.98, 0.8, 0.3); cr.rectangle(-10, -60, 20, 110); cr.fill(); cr.rectangle(-60, -15, 120, 20); cr.fill()
    for s_ in (-1, 1):
        cr.save(); cr.translate(s_ * 22, -70); cr.rotate(s_ * 0.4); cr.scale(1, 0.55); cr.arc(0, 0, 24, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.restore()


def draw_tapeball(cr, x, y, r):
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, 5, x, y, r)
    g.add_color_stop_rgb(0, 0.97, 0.97, 0.97); g.add_color_stop_rgb(1, 0.62, 0.65, 0.70)
    cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    rng = random.Random(3)
    cr.set_line_width(r * 0.16)
    for _ in range(9):
        a = rng.uniform(0, math.pi)
        cr.set_source_rgba(0.85, 0.87, 0.9, 0.9)
        cr.save(); cr.translate(x, y); cr.rotate(a); cr.scale(1, rng.uniform(0.25, 0.9)); cr.arc(0, 0, r * 0.92, 0, 2 * math.pi); cr.restore(); cr.stroke()
    cr.set_source_rgba(*INK, 0.35); cr.set_line_width(3); cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()


def draw_mug(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgb(1, 1, 1); P.rrect(cr, -80, -90, 160, 180, 20); cr.fill()
    cr.set_line_width(22); cr.arc(90, 0, 40, -math.pi / 2, math.pi / 2); cr.stroke()
    cr.set_source_rgba(*INK, 0.25); cr.set_line_width(3); P.rrect(cr, -80, -90, 160, 180, 20); cr.stroke()
    text(cr, "BEST", 0, -30, 46, (0.9, 0.3, 0.3), fam=TITLE)
    text(cr, "BOSS", 0, 30, 46, (0.9, 0.3, 0.3), fam=TITLE)
    cr.restore()


def draw_list(cr, x, y, t):
    cr.save(); cr.translate(x, y); cr.rotate(0.05 * math.sin(t * 3))
    P.rrect(cr, -95, -130, 190, 260, 10); cr.set_source_rgb(1, 0.98, 0.92); cr.fill()
    cr.set_source_rgba(*INK, 0.3); cr.set_line_width(3); P.rrect(cr, -95, -130, 190, 260, 10); cr.stroke()
    cr.save(); cr.rotate(math.pi)  # upside down!
    text(cr, "NICE", 0, -85, 40, (0.1, 0.5, 0.3), fam=TITLE)
    text(cr, "LIST", 0, -42, 40, (0.1, 0.5, 0.3), fam=TITLE)
    cr.set_source_rgba(*INK, 0.5); cr.set_line_width(4)
    for k in range(4):
        cr.move_to(-60, 0 + k * 28); cr.line_to(60, 0 + k * 28); cr.stroke()
    cr.restore(); cr.restore()


def draw_car(cr, x, y, dirn, t):
    cr.save(); cr.translate(x, y); cr.scale(dirn, 1)
    # speed lines
    cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):
        cr.move_to(-260 - k * 30, -60 + k * 40); cr.line_to(-160 - k * 30, -60 + k * 40); cr.stroke()
    cr.set_source_rgb(0.95, 0.35, 0.35); P.rrect(cr, -150, -90, 300, 80, 30); cr.fill()
    cr.move_to(-60, -90); cr.line_to(-20, -150); cr.line_to(60, -150); cr.line_to(90, -90); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.7, 0.9, 1); cr.move_to(-35, -95); cr.line_to(-10, -138); cr.line_to(50, -138); cr.line_to(72, -95); cr.close_path(); cr.fill()
    for wx in (-90, 90):
        cr.set_source_rgb(*INK); cr.arc(wx, -10, 34, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(0.8, 0.8, 0.8); cr.arc(wx, -10, 12, 0, 2 * math.pi); cr.fill()
    cr.restore()


def bubble(cr, who, s, t, t0, t1):
    a = P.clamp((t - t0) / 0.15) * P.clamp((t1 - t) / 0.15)
    if a <= 0:
        return
    sc = 0.85 + 0.15 * P.ease_back(P.clamp((t - t0) / 0.25))
    cy = 380 if who == "B" else 470
    tail_x = 740 if who == "B" else 290
    tip_y = 690 if who == "B" else 770
    cr.save(); cr.translate(500, cy); cr.scale(sc, sc); cr.translate(-500, -cy)
    cr.select_font_face(BUB, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    lines = P.wrap(cr, s, 64, 720) if False else _wrap(cr, s, 64, 720)
    hh = 90 * len(lines) + 60
    col = (1, 1, 1) if who == "N" else (1, 0.96, 0.82)
    P.rrect(cr, 100, cy - hh / 2, 800, hh, 50)
    cr.set_source_rgba(*col, a); cr.fill_preserve()
    cr.set_source_rgba(*INK, a); cr.set_line_width(6); cr.stroke()
    cr.move_to(tail_x - 40, cy + hh / 2 - 4); cr.line_to(tail_x, tip_y); cr.line_to(tail_x + 40, cy + hh / 2 - 4)
    cr.set_source_rgba(*col, a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.stroke()
    cr.set_source_rgba(*col, a); cr.rectangle(tail_x - 36, cy + hh / 2 - 12, 72, 10); cr.fill()
    for i, ln in enumerate(lines):
        text(cr, ln, 500, cy + (i - (len(lines) - 1) / 2) * 90, 64, INK, a, maxw=720)
    tag = "BOSS" if who == "B" else "NEW GUY"
    P.rrect(cr, 130, cy - hh / 2 - 26, 180, 50, 25); cr.set_source_rgba(*((0.10, 0.42, 0.30) if who == "B" else (0.90, 0.30, 0.30)), a); cr.fill()
    text(cr, tag, 220, cy - hh / 2 - 1, 28, (1, 1, 1), a, fam=TITLE, maxw=160)
    cr.restore()


def _wrap(cr, s, size, maxw):
    cr.set_font_size(size)
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        tt = (cur + " " + w_).strip()
        if cr.text_extents(tt)[2] <= maxw:
            cur = tt
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    return lines


confetti = []
crng = random.Random(7)


def frame(cr, fi):
    global confetti
    t = fi / FPS
    cr.save(); cr.translate(500, 1450); cr.scale(1.15, 1.15); cr.translate(-500, -FLOOR)
    cr.set_source_surface(BG, 0, 0); cr.paint()
    # --- props state
    hat_off = P.clamp((t - 17.25) / 0.9)
    soft = P.clamp((t - 24.6) / 0.8)
    nx = NX
    spin = 0.0
    car = None
    if 17.1 < t < 18.3:
        car = (-300 + (t - 17.1) / 1.2 * 1700, 1)
    elif 18.6 < t < 19.8:
        car = (1400 - (t - 18.6) / 1.2 * 1700, -1)
    hide_new = car is not None
    if 4.0 <= t < 5.8:
        spin = (t - 4.0) * 30
    draw_boss(cr, t, hat_off, soft)
    if not hide_new:
        draw_new(cr, t, nx, spin, nervous=1.0 - soft)
    if car:
        draw_car(cr, car[0], FLOOR, car[1], t)
        # new guy riding: just his head peeking
        cr.save(); cr.translate(car[0], FLOOR - 140); cr.scale(0.5, 0.5); cr.translate(-NX, -FLOOR)
        draw_new(cr, t, NX, nervous=0); cr.restore()
        text(cr, "WHEEE!", car[0], FLOOR - 330, 70, (0.95, 0.35, 0.35), outline=8, ocol=(1, 1, 1), fam=TITLE)
    # gift / tape ball / mug
    if 2.2 <= t < 4.0:
        draw_gift(cr, NX + 150, FLOOR - 120, P.ease_back(P.clamp((t - 2.4) / 0.3)))
    if 4.0 <= t < 5.8:
        cr.set_source_rgba(0.9, 0.9, 0.95, 0.7); cr.set_line_width(6)
        for k in range(5):
            r = 140 + k * 18
            a0 = t * 20 + k
            cr.arc(NX, FLOOR - 220, r, a0, a0 + 1.6); cr.stroke()
    ball_r = 0
    if 5.8 <= t < 24.2:
        ball_r = 115 * P.ease_back(P.clamp((t - 5.8) / 0.3))
        bx, by = NX + 210, FLOOR - ball_r
        if 23.0 <= t:
            bx, by = NX + 200 + (t - 23.0) * 150, FLOOR - 260 - (t - 23.0) * 120
        if not (10.2 <= t < 16.0) and not hide_new:
            draw_tapeball(cr, bx, by, ball_r)
    if 24.2 <= t < 24.4 or (fi == int(24.2 * FPS)):
        pass
    if fi == int(24.2 * FPS):
        for _ in range(140):
            a = crng.uniform(0, 2 * math.pi); sp = crng.uniform(300, 1100)
            confetti.append([500, 1020, math.cos(a) * sp, math.sin(a) * sp - 400, crng.choice([(0.95, 0.35, 0.35), (0.98, 0.8, 0.3), (0.4, 0.6, 0.95), (1, 1, 1)]), crng.uniform(0, 6)])
    if t >= 24.2:
        draw_mug(cr, 500, 1020 - 20 * math.sin((t - 24.2) * 3), 0.9 + 0.1 * P.ease_back(P.clamp((t - 24.2) / 0.4)))
    for c in confetti:
        c[0] += c[2] / FPS; c[1] += c[3] / FPS; c[2] *= 0.97; c[3] += 1500 / FPS; c[5] += 0.3
    confetti = [c for c in confetti if c[1] < H + 50]
    for c in confetti:
        cr.save(); cr.translate(c[0], c[1]); cr.rotate(c[5]); cr.set_source_rgb(*c[4]); cr.rectangle(-8, -4, 16, 8); cr.fill(); cr.restore()
    if 10.6 <= t < 16.0 and not hide_new:
        u = t - 10.6
        lx = NX + 150
        # "checks twice": exaggerated head shakes via list wiggle
        draw_list(cr, lx, FLOOR - 260 + 8 * math.sin(u * 10 if 12.0 < t < 13.2 else 0), t)
        if 14.4 <= t:
            text(cr, "?!", lx, FLOOR - 450, 80, (0.95, 0.35, 0.35), outline=8, ocol=(1, 1, 1), fam=TITLE)
    if soft > 0:
        for k in range(6):
            ph = (t - 24.6) * 0.6 + k / 6
            y = 760 - (ph % 1) * 300
            x = BX + 60 * math.sin(k * 2.1 + t * 2)
            cr.set_source_rgba(1, 0.35, 0.45, 0.8 * (1 - ph % 1))
            s_ = 22
            cr.move_to(x, y + s_); cr.curve_to(x - 2 * s_, y - 0.2 * s_, x - s_, y - 1.6 * s_, x, y - 0.6 * s_)
            cr.curve_to(x + s_, y - 1.6 * s_, x + 2 * s_, y - 0.2 * s_, x, y + s_); cr.fill()
    cr.restore()
    # --- bubbles
    for (w_, s, a, b) in LINES:
        if a - 0.05 <= t < b + 0.05:
            bubble(cr, w_, s, t, a, b)
    # --- header
    if t < 2.2:
        sc = P.ease_back(P.clamp(t / 0.35))
        cr.save(); cr.translate(500, 360); cr.rotate(-0.04); cr.scale(max(sc, 0.01), max(sc, 0.01))
        P.rrect(cr, -400, -150, 800, 300, 40); cr.set_source_rgb(*INK); cr.fill()
        text(cr, "BOSS", 0, -70, 110, (0.98, 0.8, 0.3), fam=TITLE)
        text(cr, "vs", 0, 5, 54, (1, 1, 1), fam=TITLE)
        text(cr, "NEW GUY", 0, 80, 110, (0.95, 0.45, 0.45), fam=TITLE)
        cr.restore()
        text(cr, "North Pole edition · Day 1", 500, 590, 50, INK, P.clamp((t - 0.3) / 0.3))
    else:
        P.rrect(cr, 290, 118, 420, 56, 28); cr.set_source_rgba(*INK, 0.85); cr.fill()
        text(cr, "BOSS vs NEW GUY · DAY 1", 500, 146, 28, (1, 1, 1), fam=TITLE, maxw=390)
    if t >= 27.6:
        u = t - 27.6
        a = P.clamp(u / 0.3)
        sc = 0.9 + 0.1 * P.ease_back(P.clamp(u / 0.4))
        cr.save(); cr.translate(500, 420); cr.scale(sc, sc)
        P.rrect(cr, -410, -170, 820, 340, 40); cr.set_source_rgba(*INK, 0.93 * a); cr.fill()
        text(cr, "DAY 2 TOMORROW:", 0, -95, 58, (0.98, 0.8, 0.3), a, fam=TITLE)
        text(cr, "New Guy drives the sleigh", 0, -15, 60, (1, 1, 1), a)
        text(cr, "Follow so you don't miss it", 0, 70, 46, (0.6, 0.9, 0.8), a)
        text(cr, "Which job should he mess up next?", 0, 132, 34, (1, 0.8, 0.8), a, bold=False)
        cr.restore()


def blips(tr, t0, t1, base, rng):
    tt = t0 + 0.02
    while tt < t1 - 0.1:
        f = base * 2 ** (rng.choice([0, 2, 4, 5, 7]) / 12)
        tr.add(tt, P.tone(f, 0.08, 0.10, 0.004, 0.04, "square"))
        tt += rng.uniform(0.07, 0.11)


def audio(path):
    tr = P.Track(DUR)
    rng = random.Random(2)
    # bouncy bed: pizzicato bass + plucks, 120 bpm, pauses for the punchlines
    beat = 0.5
    prog = [(130.81, [261.63, 329.63, 392.0]), (174.61, [261.63, 349.23, 440.0]), (196.0, [246.94, 293.66, 392.0]), (130.81, [261.63, 329.63, 392.0])]
    tt, k = 0.0, 0
    while tt < DUR - 0.5:
        quiet = (6.3 < tt < 7.2) or (14.3 < tt < 15.0) or (24.0 < tt < 25.5)
        root, ch = prog[(k // 4) % 4]
        if not quiet:
            tr.add(tt, P.tone(root if k % 2 == 0 else root * 1.5, 0.3, 0.12, 0.003, 0.12, "tri"))
            tr.add(tt + beat / 2, P.tone(ch[k % 3] * 2, 0.15, 0.05, 0.002, 0.06, "sine"))
            if k % 2 == 1:
                tr.add(tt, P.noise(0.05, 0.05, 0.02))
        tt += beat; k += 1
    tr.add(0, P.whoosh(0.4, 0.25)); tr.add(0.1, P.pop(0.3))
    for (w_, s, a, b) in LINES:
        blips(tr, a, b, 150 if w_ == "B" else 520, rng)
    # wrap spin: tape zips
    tt = 4.0
    while tt < 5.8:
        n = int(0.12 * P.SR); x = np.arange(n) / P.SR
        tr.add(tt, P.noise(0.12, 0.12, 0.05) * np.sin(np.linspace(0, np.pi, len(P.noise(0.12, 0.12, 0.05)))))
        tt += 0.15
    tr.add(5.8, P.pop(0.4)); tr.add(5.8, P.kick(0.3))
    # list double-take: two whooshes
    tr.add(12.1, P.whoosh(0.3, 0.2)); tr.add(12.6, P.whoosh(0.3, 0.2))
    tr.add(14.4, P.buzz(0.15))
    # car zooms + hat
    for t0 in (17.1, 18.6):
        n = int(1.2 * P.SR); x = np.arange(n) / P.SR
        f = 220 + 160 * np.sin(np.pi * x / 1.2)
        eng = np.sign(np.sin(2 * np.pi * np.cumsum(f) / P.SR)) * 0.06 * np.sin(np.pi * x / 1.2)
        tr.add(t0, eng); tr.add(t0, P.whoosh(1.2, 0.25))
    tr.add(17.3, P.pop(0.3))
    # twist: burst + aww chime
    tr.add(24.2, P.noise(0.3, 0.25, 0.1)); tr.add(24.2, P.chime_up(0.3))
    for f in (523.25, 659.25, 783.99):
        tr.add(25.6, P.bell(f, 2.0, 0.08))
    tr.add(27.6, P.whoosh(0.4, 0.2)); tr.add(27.7, P.ding(0.25))
    tr.write(path)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        ts = [int(float(a) * FPS) for a in sys.argv[3:]]
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        for fi in range(max(ts) + 1):
            cr = cairo.Context(surf); frame(cr, fi)
            if fi in ts:
                surf.write_to_png(os.path.join(out, f"bn_{fi / FPS:.1f}.png"))
    else:
        P.render(lambda cr, t: frame(cr, int(round(t * FPS))), DUR, type("Tr", (), {"write": staticmethod(audio)}), os.path.join(out, "boss-vs-new-guy.mp4"))
