"""Flashlight Test #1 — "What's in the dark?" (Flashlight Day + longest night, Dec 21).
A warm flashlight beam wanders over a hidden object in a dark room; guess before the lights click on.
3 levels: gingerbread man, hot cocoa mug, ice skate (beam gets smaller each level).
Look: inky navy room, damask-stripe wallpaper, warm amber beam with dust motes, Bitter slab titles.
usage: python3 flashlight_test.py OUT.mp4 [still t ...]"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
import cairocffi as cairo

W, H = 1080, 1920
OX, OY = 500, 930
FONT = "Bitter"
LEVELS = [("GINGERBREAD MAN", 175), ("HOT COCOA", 150), ("ICE SKATE", 125)]
INTRO, LVL, OUTRO = 0.3, 9.0, 3.6
DUR = INTRO + LVL * 3 + OUTRO
GUESS = 5.0   # seconds of searching per level


def txt(cr, s, x, y, size, col=(1, 1, 1), a=1.0, bold=True, maxw=860, outline=0, ocol=(0.05, 0.04, 0.1)):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size); e = cr.text_extents(s)
    if e[2] > maxw:
        size *= maxw / e[2]; cr.set_font_size(size); e = cr.text_extents(s)
    cr.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1]); cr.text_path(s)
    if outline:
        cr.set_source_rgba(*ocol, a); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*col, a); cr.fill()


def room(cr, lvl):
    walls = [(0.55, 0.20, 0.22), (0.18, 0.38, 0.40), (0.30, 0.28, 0.52)]
    c = walls[lvl]
    cr.set_source_rgb(*c); cr.paint()
    for x in range(0, W, 90):
        cr.set_source_rgba(1, 1, 1, 0.06); cr.rectangle(x, 0, 30, 1500); cr.fill()
        for y in range(40, 1500, 160):
            cr.set_source_rgba(1, 0.9, 0.7, 0.10)
            cr.save(); cr.translate(x + 60, y + (x // 90 % 2) * 80); cr.scale(1, 1.5); cr.arc(0, 0, 10, 0, 2 * math.pi); cr.restore(); cr.fill()
    # table top
    cr.set_source_rgb(0.42, 0.26, 0.15); cr.rectangle(0, 1300, W, 620); cr.fill()
    cr.set_source_rgb(0.52, 0.33, 0.19); cr.rectangle(0, 1300, W, 26); cr.fill()
    for y in range(1350, H, 60):
        cr.set_source_rgba(0, 0, 0, 0.12); cr.rectangle(0, y, W, 3); cr.fill()


def gingerbread(cr):
    cr.save(); cr.translate(OX, OY + 40)
    col = (0.74, 0.45, 0.22)
    cr.set_source_rgb(*col)
    cr.arc(0, -300, 115, 0, 2 * math.pi); cr.fill()
    P.rrect(cr, -130, -210, 260, 330, 90); cr.fill()
    for s in (-1, 1):
        cr.save(); cr.translate(s * 120, -140); cr.rotate(s * -0.45); P.rrect(cr, -55 + s * 70, -55, 150, 110, 55); cr.fill(); cr.restore()
        cr.save(); cr.translate(s * 75, 100); cr.rotate(s * -0.25); P.rrect(cr, -62, -20, 124, 260, 62); cr.fill(); cr.restore()
    # icing zigzags
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for s in (-1, 1):
        cr.save(); cr.translate(s * 120, -140); cr.rotate(s * -0.45)
        x0 = s * 70 + (60 if s > 0 else -60)
        cr.move_to(x0 - 25, -35)
        for k in range(5): cr.line_to(x0 - 25 + (k % 2) * 50, -35 + (k + 1) * 14)
        cr.stroke(); cr.restore()
        cr.save(); cr.translate(s * 75, 100); cr.rotate(s * -0.25)
        cr.move_to(-40, 190)
        for k in range(5): cr.line_to(-40 + (k + 1) * 16, 190 + (k % 2 == 0) * 20)
        cr.stroke(); cr.restore()
    for (y, c) in ((-150, (0.9, 0.15, 0.2)), (-70, (0.1, 0.6, 0.3)), (10, (0.9, 0.15, 0.2))):
        cr.set_source_rgb(*c); cr.arc(0, y, 22, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(0.15, 0.08, 0.05)
    for s in (-1, 1): cr.arc(s * 40, -320, 15, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(9); cr.arc(0, -290, 50, 0.3, math.pi - 0.3); cr.stroke()
    cr.restore()


def cocoa(cr):
    cr.save(); cr.translate(OX - 30, OY + 50)
    # steam
    cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in (-1, 0, 1):
        cr.move_to(k * 90, -330); cr.curve_to(k * 90 - 40, -400, k * 90 + 40, -450, k * 90, -520); cr.stroke()
    # handle
    cr.set_source_rgb(0.85, 0.15, 0.2); cr.set_line_width(46); cr.arc(230, 0, 110, -math.pi / 2, math.pi / 2); cr.stroke()
    # mug body
    P.rrect(cr, -230, -280, 460, 520, 60); cr.fill()
    cr.set_source_rgb(0.95, 0.95, 1.0)
    for (x, y) in ((-120, -120), (110, -20), (-60, 110)):
        P.snowflake(cr, x + OX - 30, y + OY + 50, 0, alpha=0) if False else None
        cr.save(); cr.translate(x, y); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(6):
            a = i * math.pi / 3; cr.move_to(0, 0); cr.line_to(45 * math.cos(a), 45 * math.sin(a))
        cr.stroke(); cr.restore()
    # rim + cocoa
    cr.set_source_rgb(0.95, 0.3, 0.32); cr.save(); cr.translate(0, -280); cr.scale(1, 0.22); cr.arc(0, 0, 230, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgb(0.36, 0.2, 0.12); cr.save(); cr.translate(0, -280); cr.scale(1, 0.18); cr.arc(0, 0, 200, 0, 2 * math.pi); cr.restore(); cr.fill()
    rng = random.Random(3)
    for k in range(7):
        x = -150 + k * 50; y = -300 + rng.uniform(-10, 15)
        cr.save(); cr.translate(x, y); cr.rotate(rng.uniform(-0.5, 0.5))
        P.rrect(cr, -28, -26, 56, 46, 10); cr.set_source_rgb(1, 0.98, 0.95); cr.fill()
        cr.set_source_rgba(0.8, 0.75, 0.7, 0.8); cr.rectangle(-28, 8, 56, 12); cr.fill(); cr.restore()
    cr.restore()


def skate(cr):
    cr.save(); cr.translate(OX + 20, OY + 40)
    # boot
    cr.set_source_rgb(0.97, 0.96, 0.94)
    cr.move_to(-120, -360); cr.line_to(110, -360); cr.curve_to(120, -200, 110, -60, 150, -20)
    cr.curve_to(260, 10, 320, 60, 320, 120); cr.line_to(320, 160); cr.line_to(-170, 160); cr.curve_to(-180, 60, -150, -100, -120, -360)
    cr.close_path(); cr.fill()
    cr.set_source_rgba(0.6, 0.6, 0.65, 1); cr.set_line_width(5); cr.stroke() if False else None
    # sole + heel
    cr.set_source_rgb(0.25, 0.2, 0.18); cr.rectangle(-175, 150, 500, 26); cr.fill()
    # tongue + laces
    cr.set_source_rgb(0.9, 0.88, 0.85); P.rrect(cr, -30, -400, 120, 380, 30); cr.fill()
    cr.set_source_rgb(0.85, 0.2, 0.3); cr.set_line_width(9)
    for k in range(7):
        y = -330 + k * 45
        cr.move_to(-20, y); cr.line_to(90, y + 35); cr.move_to(90, y); cr.line_to(-20, y + 35)
    cr.stroke()
    cr.set_source_rgb(0.55, 0.55, 0.6)
    for k in range(8):
        for x in (-30, 100):
            cr.arc(x, -330 + k * 45, 7, 0, 2 * math.pi); cr.fill()
    # blade holders + blade
    cr.set_source_rgb(0.72, 0.74, 0.8)
    for x in (-120, 230):
        cr.rectangle(x - 22, 176, 44, 70); cr.fill()
    g = cairo.LinearGradient(0, 240, 0, 290)
    g.add_color_stop_rgb(0, 0.95, 0.96, 1); g.add_color_stop_rgb(1, 0.55, 0.58, 0.65)
    cr.set_source(g)
    cr.move_to(-220, 240); cr.line_to(330, 240); cr.curve_to(400, 240, 410, 200, 380, 175); cr.curve_to(420, 200, 420, 290, 330, 290)
    cr.line_to(-220, 290); cr.close_path(); cr.fill()
    cr.restore()


DRAW = [gingerbread, cocoa, skate]
SCENES = []


def scene(lvl):
    while len(SCENES) <= lvl:
        i = len(SCENES)
        sc = P.SCALE_RENDER
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * sc), int(H * sc))
        c = cairo.Context(s); c.scale(sc, sc); room(c, i); DRAW[i](c); SCENES.append(s)
    return SCENES[lvl]


P.SCALE_RENDER = P.SCALE


def beam_pos(lvl, u):
    # wandering path that grazes details without showing the whole object
    paths = [((-120, 180), (1.1, 1.7), 0.4), ((150, 230), (1.3, 0.9), 1.3), ((190, 200), (1.6, 1.1), 2.2)]
    (ax, ay), (fx, fy), ph = paths[lvl]
    return OX + ax * math.sin(u * fx * 1.3 + ph) + 40 * math.sin(u * 3.1), OY - 60 + ay * math.sin(u * fy * 1.3 + ph * 1.7)


def flashlight_icon(cr, x, y, s, a=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.rotate(-0.5)
    cr.set_source_rgba(1, 0.85, 0.35, 0.35 * a); cr.move_to(40, -30); cr.line_to(140, -80); cr.line_to(140, 80); cr.line_to(40, 30); cr.fill()
    cr.set_source_rgba(0.9, 0.9, 0.95, a); P.rrect(cr, -90, -22, 110, 44, 10); cr.fill()
    cr.move_to(20, -22); cr.line_to(45, -34); cr.line_to(45, 34); cr.line_to(20, 22); cr.fill()
    cr.set_source_rgba(0.95, 0.3, 0.3, a); cr.rectangle(-40, -28, 20, 8); cr.fill()
    cr.restore()


def draw(cr, t):
    if t < INTRO:
        lvl, lt = 0, -1
    elif t < INTRO + 3 * LVL:
        lvl = int((t - INTRO) // LVL); lt = (t - INTRO) - lvl * LVL
    else:
        lvl, lt = 2, LVL + (t - INTRO - 3 * LVL)
    cr.save(); cr.identity_matrix(); cr.set_source_surface(scene(lvl), 0, 0); cr.paint(); cr.restore()
    name, rad = LEVELS[lvl]
    on = lt >= GUESS + 0.5
    if not on:
        u = max(0, lt) 
        bx, by = beam_pos(lvl, u)
        flick = 1 - (0.5 if (lt < 0.25 and int(lt * 30) % 2) else 0)
        g = cairo.RadialGradient(bx, by, 0, bx, by, rad)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(0.72, 0, 0, 0, 0.05); g.add_color_stop_rgba(1, 0, 0, 0, 0.993)
        cr.set_source_rgb(0.015, 0.015, 0.04)
        if lt < 0:
            cr.paint()
        else:
            cr.mask(g)
            # warm tint + dust motes in beam
            g2 = cairo.RadialGradient(bx, by, 0, bx, by, rad)
            g2.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.18 * flick); g2.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
            cr.set_source(g2); cr.arc(bx, by, rad, 0, 2 * math.pi); cr.fill()
            rng = random.Random(lvl)
            for k in range(14):
                a = rng.uniform(0, 6.28) + t * rng.uniform(0.2, 0.6); r = rng.uniform(0, rad * 0.8)
                cr.set_source_rgba(1, 0.95, 0.8, 0.5); cr.arc(bx + r * math.cos(a), by + r * math.sin(a), rng.uniform(1.5, 3.5), 0, 6.3); cr.fill()
    else:
        k = lt - GUESS - 0.5
        if k < 0.25:
            cr.set_source_rgba(1, 0.95, 0.8, 0.6 * (1 - k / 0.25)); cr.paint()
    # HUD
    if t < INTRO + LVL:
        hs = 1 + 0.1 * max(0, 1 - t / 0.3)
        txt(cr, "WHAT'S IN THE DARK?", 500, 215, 92 * hs, (1, 0.85, 0.4), outline=10)
        txt(cr, "Longest night of the year...", 500, 298, 46, (1, 1, 1), 0.95, maxw=860, outline=6)
        txt(cr, "Guess before the lights come on!", 500, 352, 46, (1, 1, 1), 0.95, maxw=860, outline=6)
    else:
        txt(cr, "WHAT'S IN THE DARK?", 500, 215, 64, (1, 0.85, 0.4), outline=8)
    flashlight_icon(cr, 110, 455, 0.55)
    if 0 <= lt <= LVL and t < INTRO + 3 * LVL:
        P.rrect(cr, 230, 423, 340, 64, 32); cr.set_source_rgba(0, 0, 0, 0.55); cr.fill()
        txt(cr, f"LEVEL {lvl + 1}/3" + ("  (HARD)" if lvl == 2 else ""), 400, 455, 34, (1, 1, 1), maxw=310)
        if lt < GUESS:
            frac = 1 - lt / GUESS
            P.countdown_ring(cr, 800, 455, 52, frac, int(math.ceil(GUESS - lt)), "#ffcf5a")
    if on and t < INTRO + 3 * LVL:
        k = lt - GUESS - 0.5
        s = P.ease_back(P.clamp(k / 0.35))
        P.rrect(cr, 120, 1420 - 60 * s, 760, 120, 60); cr.set_source_rgba(1, 0.85, 0.4, s); cr.fill()
        txt(cr, name + "!", 500, 1420, 72 * max(s, 0.01), (0.12, 0.08, 0.1), maxw=700)
    if t >= INTRO + 3 * LVL:
        k = t - INTRO - 3 * LVL
        a = P.clamp(k / 0.3)
        cr.set_source_rgba(0.03, 0.03, 0.08, 0.75 * a); cr.paint()
        s = P.ease_back(P.clamp(k / 0.4))
        txt(cr, "YOUR SCORE?", 500, 760, 120 * max(s, 0.01), (1, 0.85, 0.4), a, outline=10)
        txt(cr, "Comment 0, 1, 2 or 3", 500, 900, 70, (1, 1, 1), a, outline=8)
        txt(cr, "Follow for a new brain test every day", 500, 1040, 46, (0.75, 0.9, 1), P.clamp((k - 0.6) / 0.3), outline=6)
        flashlight_icon(cr, 500, 1230, 1.2, a)


def audio():
    tr = P.Track(DUR)
    # dark ambient: low drone + soft filtered noise, gentle pulsing pluck (suspense but cosy)
    n = int(DUR * P.SR); tt = np.arange(n) / P.SR
    drone = 0.05 * np.sin(2 * np.pi * 55 * tt) + 0.03 * np.sin(2 * np.pi * 82.4 * tt + np.sin(tt * 0.7))
    tr.add(0, drone * (0.6 + 0.4 * np.sin(tt * 0.9) ** 2))
    notes = [220.0, 261.63, 329.63, 261.63]
    for lvl in range(3):
        t0 = INTRO + lvl * LVL
        tr.add(t0, P.tick(0.35)); tr.add(t0 + 0.06, P.noise(0.05, 0.1, 0.02))   # flashlight click
        for b in range(int(GUESS / 0.5)):
            tr.add(t0 + b * 0.5, P.tone(notes[b % 4] * (1 + 0.06 * lvl), 0.4, 0.07, 0.005, 0.18, "tri"))
            if b % 2 == 0: tr.add(t0 + b * 0.5, P.kick(0.12 + 0.03 * b / 10))
        for s in range(int(GUESS)):
            tr.add(t0 + s + 0.02, P.tone(1500 if s < GUESS - 2 else 1900, 0.05, 0.12, 0.001, 0.02, "square"))
        tr.add(t0 + GUESS - 1.0, P.whoosh(1.0, 0.12))
        ton = t0 + GUESS + 0.5
        tr.add(ton, P.tick(0.5)); tr.add(ton, P.noise(0.04, 0.25, 0.01))  # light switch
        for f in (523.25, 659.25, 783.99, 1046.5):
            tr.add(ton + 0.02, P.bell(f, 1.6, 0.08))
        tr.add(ton + 0.1, P.chime_up(0.15))
        # cosy bed while lit
        for b in range(6):
            tr.add(ton + b * 0.5, P.tone([261.63, 329.63, 392.0, 329.63][b % 4], 0.4, 0.05, 0.005, 0.2, "sine"))
    te = INTRO + 3 * LVL
    tr.add(te, P.whoosh(0.4, 0.2)); tr.add(te + 0.1, P.ding(0.3))
    for f in (261.63, 329.63, 392.0, 523.25):
        tr.add(te + 0.3, P.tone(f, 3.0, 0.05, 0.05, 1.5, "tri"))
    return tr


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        P.SCALE_RENDER = 0.5
        for s in sys.argv[3:]:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
            cr = cairo.Context(surf); cr.scale(0.5, 0.5); draw(cr, float(s))
            surf.write_to_png(f"{out}_{s}.png")
    else:
        print("DUR", DUR)
        P.render(draw, DUR, audio(), out)
