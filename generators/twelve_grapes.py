"""Poińt character comedy: New Year's 12 grapes. Nibbles the hamster must stash one grape per chime of
midnight (12 chimes) — giant grape, a runaway grape, a double, a grape off the table thrown back by a
friend, and the 12th right on the last chime. Hamster-friend crowd erupts, confetti pop.
Look: plum party room with gold polka wallpaper, paper streamers, big brass wall clock, night window with
fireworks after midnight, cherry table with lace runner, Montserrat.
usage: python3 twelve_grapes.py out.mp4 [stills_dir t1,t2,...]
"""
import sys, math, os
import numpy as np
import cairocffi as cairo
import pointlib as pl
from pointlib import W, H, FPS, SR, hexc, text, rrect, clamp, ease_out, ease_back

pl.FONT = "Montserrat"
DUR = 23.2
CH = [0.3 + 1.75 * k for k in range(12)]            # chime times
# grape eaten (arrives in mouth) times, index = grape number - 1
EAT = [0.65, 2.3, 4.0, 5.65, 9.25, 11.25, 12.85, 12.95, 14.55, 16.3, 18.95, 19.5]
GRAB = 0.32                                          # flight time plate -> mouth
TABLE_Y = 1235
HX, HY = 500, 985                                    # hamster centre
PLATE = [(130 + k * 67, 1292) for k in range(12)]    # grape spots on the runner
TCONF = CH[11] + 0.08


def eaten(t):
    return sum(1 for e in EAT if e <= t)


def chimes(t):
    return sum(1 for c in CH if c <= t)


# ---------------------------------------------------------------- scene pieces
def room(cr, t):
    cr.set_source_rgb(*hexc("#4a1d4f")[:3]); cr.paint()
    for yy in range(0, 1300, 70):
        for xx in range(0, W + 70, 70):
            ox = 35 if (yy // 70) % 2 else 0
            cr.set_source_rgba(*hexc("#e8b74a", 0.22)); cr.arc(xx + ox, yy + 20, 7, 0, 2 * math.pi); cr.fill()
    g = cairo.RadialGradient(HX, 900, 100, HX, 900, 1100)
    g.add_color_stop_rgba(0, 1, 0.8, 0.5, 0.22); g.add_color_stop_rgba(1, 0, 0, 0.05, 0.45)
    cr.set_source(g); cr.paint()


def window(cr, t):
    x, y, w, h = 90, 440, 330, 420
    cr.set_source_rgba(*hexc("#2a0f2e")); rrect(cr, x - 16, y - 16, w + 32, h + 32, 14); cr.fill()
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *hexc("#0b1440")); g.add_color_stop_rgba(1, *hexc("#3b2a7a"))
    cr.set_source(g); cr.rectangle(x, y, w, h); cr.fill()
    rs = np.random.RandomState(2)
    for k in range(30):
        sx, sy = x + rs.uniform(0, w), y + rs.uniform(0, h * 0.6)
        cr.set_source_rgba(1, 1, 1, 0.5 + 0.5 * math.sin(t * 3 + k)); cr.arc(sx, sy, 2, 0, 2 * math.pi); cr.fill()
    # skyline
    cr.set_source_rgba(*hexc("#170a2a"))
    bx = x
    for k, (bw, bh) in enumerate([(50, 120), (40, 180), (60, 90), (45, 150), (55, 110), (40, 200), (40, 130)]):
        cr.rectangle(bx, y + h - bh, bw, bh); bx += bw
    cr.fill()
    rs = np.random.RandomState(9)
    for k in range(26):
        cr.set_source_rgba(*hexc("#ffd36b", 0.8)); cr.rectangle(x + rs.uniform(5, w - 10), y + h - rs.uniform(10, 110), 6, 8); cr.fill()
    # fireworks after midnight
    if t > TCONF:
        cr.save(); cr.rectangle(x, y, w, h); cr.clip()
        for j, (fx, fy, c0) in enumerate([(170, 540, "#ff4f8b"), (330, 500, "#5be3ff"), (250, 600, "#ffd34d"), (360, 640, "#7cff8a")]):
            k = (t - TCONF - j * 0.35) % 1.6
            if t - TCONF - j * 0.35 < 0:
                continue
            al = clamp(1 - k / 1.6)
            for q in range(18):
                a = q * 2 * math.pi / 18
                d = 70 * ease_out(k / 0.9)
                cr.set_source_rgba(*hexc(c0, al)); cr.arc(fx + d * math.cos(a), fy + d * math.sin(a) + 20 * k * k, 4, 0, 2 * math.pi); cr.fill()
        cr.restore()
    # frame bars
    cr.set_source_rgba(*hexc("#2a0f2e")); cr.rectangle(x + w / 2 - 7, y, 14, h); cr.fill(); cr.rectangle(x, y + h / 2 - 7, w, 14); cr.fill()


def wall_clock(cr, t):
    x, y, r = 745, 640, 175
    n = chimes(t)
    swing = 0.0
    if n:
        k = t - CH[n - 1]
        swing = 0.06 * math.exp(-k * 3) * math.sin(k * 30)
    cr.save(); cr.translate(x, y - r); cr.rotate(swing); cr.translate(-x, -(y - r))
    g = cairo.LinearGradient(x - r, y - r, x + r, y + r)
    for s, c in ((0, "#fff0b0"), (0.4, "#d39b2a"), (1, "#7a4d0c")):
        g.add_color_stop_rgba(s, *hexc(c))
    cr.set_source(g); cr.arc(x, y, r + 22, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#fff8e6")); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#3b2213"))
    for k in range(12):
        a = -math.pi / 2 + k * math.pi / 6
        lit = k < n if k else n >= 12
        rr = 13 if lit else 8
        if lit:
            cr.set_source_rgba(*hexc("#ff3d7f"))
        else:
            cr.set_source_rgba(*hexc("#3b2213"))
        cr.arc(x + (r - 26) * math.cos(a), y + (r - 26) * math.sin(a), rr, 0, 2 * math.pi); cr.fill()
    # hands at midnight
    cr.set_source_rgba(*hexc("#3b2213")); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_width(14); cr.move_to(x, y); cr.line_to(x, y - 95); cr.stroke()
    cr.set_line_width(9); cr.move_to(x, y); cr.line_to(x + 2, y - 140); cr.stroke()
    cr.arc(x, y, 14, 0, 2 * math.pi); cr.fill()
    text(cr, f"{n}" if n else "", x, y + 70, 64, "#ff3d7f")
    cr.restore()
    # bong rings
    if n:
        k = t - CH[n - 1]
        if k < 0.6:
            cr.set_source_rgba(*hexc("#ffd34d", 1 - k / 0.6)); cr.set_line_width(6)
            cr.arc(x, y, r + 30 + 120 * ease_out(k / 0.6), 0, 2 * math.pi); cr.stroke()


def streamers(cr, t):
    cols = ["#ff3d7f", "#ffd34d", "#4dd8ff", "#7cff8a", "#c77dff"]
    for row, (y0, sag) in enumerate([(395, 60), (420, 45)]):
        cr.set_line_width(5); cr.set_source_rgba(*hexc("#e8b74a", 0.8))
        cr.move_to(0, y0)
        cr.curve_to(300, y0 + sag, 700, y0 + sag, W, y0); cr.stroke()
        for k in range(14):
            u = (k + 0.5 + row * 0.5) / 14
            xx = u * W; yy = y0 + sag * 4 * u * (1 - u) * 0.75
            a = 0.15 * math.sin(t * 2 + k)
            cr.save(); cr.translate(xx, yy); cr.rotate(a)
            cr.set_source_rgba(*hexc(cols[(k + row) % 5])); cr.move_to(-20, 0); cr.line_to(20, 0); cr.line_to(0, 42); cr.close_path(); cr.fill()
            cr.restore()


def table(cr):
    g = cairo.LinearGradient(0, TABLE_Y, 0, H)
    g.add_color_stop_rgba(0, *hexc("#a8452a")); g.add_color_stop_rgba(1, *hexc("#5a1f12"))
    cr.set_source(g); cr.rectangle(0, TABLE_Y, W, H - TABLE_Y); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.12); cr.rectangle(0, TABLE_Y, W, 8); cr.fill()
    # lace runner
    cr.set_source_rgba(*hexc("#fff4e8")); cr.rectangle(70, TABLE_Y + 22, 900, 120); cr.fill()
    for k in range(30):
        cr.arc(70 + k * 31 + 15, TABLE_Y + 142, 15, 0, math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#e3cdb8")); cr.set_line_width(2)
    for k in range(29):
        cr.arc(85 + k * 31, TABLE_Y + 80, 10, 0, 2 * math.pi); cr.stroke()


def grape(cr, x, y, r=24, giant=False):
    rr = r * (2.0 if giant else 1)
    g = cairo.RadialGradient(x - rr * 0.35, y - rr * 0.4, 1, x, y, rr)
    g.add_color_stop_rgba(0, *hexc("#e7b6ff")); g.add_color_stop_rgba(0.45, *hexc("#8e3fd1")); g.add_color_stop_rgba(1, *hexc("#3d0f66"))
    cr.set_source(g); cr.arc(x, y, rr, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.6); cr.arc(x - rr * 0.35, y - rr * 0.4, rr * 0.18, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#3f7a2a")); cr.set_line_width(max(3, rr * 0.14)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x, y - rr * 0.9); cr.line_to(x + rr * 0.15, y - rr * 1.25); cr.stroke()


def grape_pos(i, t):
    """Where grape i is at time t (None once in the cheeks)."""
    e = EAT[i]
    if t >= e:
        return None
    px, py = PLATE[i]
    mouth = (HX, HY + 55)
    if i == 4:  # giant grape: grabbed at chime 5, struggle until EAT
        if t < CH[4]:
            return (px, py - 24, True)
        k = clamp((t - CH[4]) / 0.35)
        x = px + (mouth[0] - px) * ease_out(k); y = py - 24 + (mouth[1] + 30 - py) * ease_out(k)
        if k >= 1:
            wob = math.sin(t * 22) * 8
            push = clamp((t - (e - 0.6)) / 0.6)
            return (mouth[0] + wob, mouth[1] + 30 - 30 * push, True)
        return (x, y, True)
    if i == 5:  # runaway grape: bumped at 9.45, rolls right to x 900, then grabbed
        t0 = 9.45
        if t < t0:
            return (px, py)
        k = clamp((t - t0) / 1.0)
        x = px + (905 - px) * ease_out(k)
        if t < e - GRAB:
            return (x, py)
        k2 = clamp((t - (e - GRAB)) / GRAB)
        return (905 + (mouth[0] - 905) * ease_out(k2), py + (mouth[1] - py) * ease_out(k2) - 160 * math.sin(math.pi * k2))
    if i == 10:  # falls off the table, friend throws it back
        t0 = CH[10] + 0.05
        if t < t0:
            return (px, py)
        if t < t0 + 0.45:
            k = (t - t0) / 0.45
            return (px + 120 * k, py + 500 * k * k)
        if t < 18.45:
            return None if t < 18.2 else (px + 120, 1700 - (t - 18.2) * 400)
        k = clamp((t - 18.45) / (e - 18.45))
        sx, sy = px + 120, 1600
        return (sx + (mouth[0] - sx) * k, sy + (mouth[1] - sy) * k - 420 * math.sin(math.pi * k))
    s = e - GRAB
    if t < s:
        return (px, py)
    k = clamp((t - s) / GRAB)
    return (px + (mouth[0] - px) * ease_out(k), py + (mouth[1] - py) * ease_out(k) - 110 * math.sin(math.pi * k))


def hamster(cr, t, n_in, chew, behind):
    cheek = 34 + n_in * 6.2 + (16 if (CH[4] <= t < EAT[4]) else 0)
    bob = math.sin(t * 7) * 4
    x, y = HX, HY + bob
    if 9.45 <= t < 11.0:
        x += 140 * math.sin(clamp((t - 9.45) / 1.5) * math.pi)    # waddles after the runaway grape
    if t > TCONF:
        y -= 60 * abs(math.sin((t - TCONF) * 6)) * math.exp(-(t - TCONF) * 0.8)
    # body
    cr.set_source_rgba(0, 0, 0, 0.25); cr.save(); cr.translate(x, TABLE_Y + 20); cr.scale(1, 0.18); cr.arc(0, 0, 190, 0, 2 * math.pi); cr.restore(); cr.fill()
    g = cairo.RadialGradient(x - 50, y - 60, 20, x, y + 40, 230)
    g.add_color_stop_rgba(0, *hexc("#ffc06a")); g.add_color_stop_rgba(1, *hexc("#d9792b"))
    cr.set_source(g)
    cr.save(); cr.translate(x, y + 70); cr.scale(1.0, 1.08); cr.arc(0, 0, 185, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc("#fff1dc")); cr.save(); cr.translate(x, y + 135); cr.scale(0.72, 0.8); cr.arc(0, 0, 150, 0, 2 * math.pi); cr.restore(); cr.fill()
    # ears
    for s in (-1, 1):
        cr.set_source_rgba(*hexc("#d9792b")); cr.arc(x + s * 120, y - 130, 46, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc("#ff9fb1")); cr.arc(x + s * 120, y - 128, 27, 0, 2 * math.pi); cr.fill()
    # face patch
    cr.set_source_rgba(*hexc("#ffe2b8")); cr.save(); cr.translate(x, y + 20); cr.scale(1.15, 0.9); cr.arc(0, 0, 100, 0, 2 * math.pi); cr.restore(); cr.fill()
    # cheeks
    for s in (-1, 1):
        cx = x + s * (82 + cheek * 0.55)
        cg = cairo.RadialGradient(cx - s * 10, y + 10, 4, cx, y + 30, cheek)
        cg.add_color_stop_rgba(0, *hexc("#fff3e0")); cg.add_color_stop_rgba(1, *hexc("#f7c48a"))
        cr.set_source(cg); cr.arc(cx, y + 30, cheek, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*hexc("#ff8fa8", 0.45)); cr.arc(cx + s * cheek * 0.15, y + 30 + cheek * 0.35, cheek * 0.28, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.55); cr.arc(cx - s * cheek * 0.25, y + 30 - cheek * 0.45, cheek * 0.16, 0, 2 * math.pi); cr.fill()
    # eyes
    worried = behind or (CH[4] <= t < EAT[4]) or (18.0 <= t < 19.5)
    happy = t > TCONF
    for s in (-1, 1):
        ex, ey = x + s * 48, y - 40
        if happy:
            cr.set_source_rgba(*hexc("#2a1408")); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.arc(ex, ey + 8, 18, math.pi * 1.1, math.pi * 1.9); cr.stroke()
        else:
            look = 0
            if 9.45 <= t < 11.2:
                look = 10
            if 17.85 <= t < 18.45:
                look = -6
            cr.set_source_rgba(*hexc("#1a0d05")); cr.arc(ex + look, ey, 22, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(ex + look - 7, ey - 8, 8, 0, 2 * math.pi); cr.fill()
            if worried:
                cr.set_source_rgba(*hexc("#7a3d12")); cr.set_line_width(7)
                cr.move_to(ex - 22, ey - 36 - s * 8 * -1); cr.line_to(ex + 22, ey - 36 + s * 8 * -1); cr.stroke()
    # nose + mouth
    cr.set_source_rgba(*hexc("#ff6f91")); cr.save(); cr.translate(x, y + 2); cr.scale(1.3, 1); cr.arc(0, 0, 12, 0, 2 * math.pi); cr.restore(); cr.fill()
    mo = chew
    cr.set_source_rgba(*hexc("#5a1e1e"))
    cr.save(); cr.translate(x, y + 42); cr.scale(1, 0.4 + 1.2 * mo); cr.arc(0, 0, 20 + 8 * mo, 0, 2 * math.pi); cr.restore(); cr.fill()
    # sweat drop when stressed
    if worried and not happy:
        k = (t * 1.5) % 1
        cr.set_source_rgba(*hexc("#8fd8ff", 1 - k)); cr.arc(x + 150, y - 110 + 60 * k, 12, 0, 2 * math.pi); cr.fill()
    # paws
    for s in (-1, 1):
        cr.set_source_rgba(*hexc("#ffb3c1")); cr.save(); cr.translate(x + s * 52, y + 110 - 30 * mo); cr.scale(1, 1.3); cr.arc(0, 0, 22, 0, 2 * math.pi); cr.restore(); cr.fill()
    return x, y


CROWD = [(90, "#c98b4a"), (250, "#efe3d3"), (420, "#8a7a6a"), (600, "#e0a060"), (770, "#b8b0a8"), (940, "#f2c98a")]


def crowd(cr, t):
    for k, (cx, col) in enumerate(CROWD):
        hop = 0
        if t > TCONF:
            hop = 50 * abs(math.sin((t - TCONF) * 7 + k))
        elif any(0 <= t - e < 0.35 for e in EAT):
            hop = 14
        if k == 1 and 17.9 <= t < 18.6:     # the friend who throws the grape back
            hop = 70 * math.sin(clamp((t - 17.9) / 0.7) * math.pi)
        y = 1610 - hop
        cr.set_source_rgba(*hexc(col))
        for s in (-1, 1):
            cr.arc(cx + s * 58, y - 70, 34, 0, 2 * math.pi); cr.fill()
        cr.arc(cx, y, 95, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(0, 0, 0, 0.12); cr.arc(cx + 20, y + 15, 85, 0, 2 * math.pi); cr.fill()
        if t > TCONF:   # paws up
            cr.set_source_rgba(*hexc("#ffb3c1"))
            for s in (-1, 1):
                cr.arc(cx + s * 95, y - 120 - 20 * math.sin(t * 12 + k), 20, 0, 2 * math.pi); cr.fill()


CONF = []
rs = np.random.RandomState(4)
for k in range(150):
    CONF.append((rs.uniform(0, W), rs.uniform(-1.2, 0), rs.uniform(250, 520), rs.uniform(0, 6), ["#ff3d7f", "#ffd34d", "#4dd8ff", "#7cff8a", "#ffffff", "#c77dff"][k % 6], rs.uniform(-1, 1)))


def confetti(cr, t):
    k = t - TCONF
    if k < 0:
        return
    for x0, d0, sp, ph, col, dr in CONF:
        y = -40 + (k + d0) * sp + 500 * max(0, 0.3 - k)
        if y < -50 or y > H:
            continue
        x = x0 + 30 * math.sin(k * 3 + ph) + dr * 80 * k
        cr.save(); cr.translate(x, y); cr.rotate(k * 6 + ph)
        cr.set_source_rgba(*hexc(col)); cr.rectangle(-9, -5, 18, 10 * abs(math.cos(k * 8 + ph))); cr.fill(); cr.restore()
    # pop burst from the clock (Boom Clap pop)
    if k < 0.5:
        cr.set_source_rgba(1, 0.95, 0.7, 0.5 * (1 - k / 0.5)); cr.paint()


def hud_box(cr, x, label, val, warn):
    rrect(cr, x, 1352, 400, 112, 22)
    cr.set_source_rgba(*hexc("#2a0f2e", 0.92)); cr.fill_preserve()
    cr.set_source_rgba(*hexc("#ff4d4d" if warn else "#e8b74a")); cr.set_line_width(5); cr.stroke()
    text(cr, label, x + 26, 1408, 30, "#f3d9a4", align="left")
    text(cr, val, x + 375, 1408, 66, "#ff4d4d" if warn else "#ffffff", align="right")


def tag(cr, s, x, y, k, fill, ink, size=56, rot=-0.06):
    if not (0 <= k < 1.4):
        return
    al = clamp((1.4 - k) / 0.3)
    cr.save(); cr.translate(x, y); sc = ease_back(clamp(k * 4)); cr.scale(sc, sc); cr.rotate(rot)
    cr.select_font_face(pl.FONT, 0, 1); cr.set_font_size(size)
    w = cr.text_extents(s)[2]
    rrect(cr, -w / 2 - 28, -size * 0.75, w + 56, size * 1.5, 18)
    cr.set_source_rgba(*hexc(fill, al)); cr.fill_preserve(); cr.set_source_rgba(*hexc("#2a0f2e", al)); cr.set_line_width(6); cr.stroke()
    text(cr, s, 0, 0, size, ink, alpha=al)
    cr.restore()


def frame(cr, t):
    n_e, n_c = eaten(t), chimes(t)
    behind = n_c > n_e and t < TCONF and n_c > 0 and (t - CH[n_c - 1]) > 0.5
    # camera push-in for the last chimes
    z = 1.08 + 0.12 * ease_out(clamp((t - 16.0) / 3.0)) - 0.12 * ease_out(clamp((t - TCONF - 0.3) / 0.8))
    cr.save(); cr.translate(HX, 1000); cr.scale(z, z); cr.translate(-HX, -1000)
    room(cr, t); window(cr, t); wall_clock(cr, t); streamers(cr, t); table(cr)
    # chewing: mouth opens around each eat
    chew = 0.0
    for e in EAT:
        d = t - e
        if -GRAB < d < 0.35:
            chew = max(chew, math.sin(clamp((d + GRAB) / (GRAB + 0.35)) * math.pi))
    if CH[4] <= t < EAT[4]:
        chew = 0.9
    if t > 21.0:
        chew = 0.25 + 0.25 * abs(math.sin(t * 10))
    hx, hy = hamster(cr, t, n_e, chew, behind)
    for i in range(12):
        p = grape_pos(i, t)
        if p is None:
            continue
        if len(p) == 3:
            grape(cr, p[0], p[1], 24, giant=True)
        else:
            grape(cr, p[0], p[1])
    crowd(cr, t)
    cr.restore()

    # tags
    tag(cr, "GIANT GRAPE?!", 540, 760, t - CH[4], "#c77dff", "#ffffff")
    tag(cr, "BEHIND!", 270, 1180, t - (CH[5] + 0.5), "#ff4d4d", "#ffffff", rot=0.06)
    tag(cr, "COME BACK!", 760, 1120, t - 9.5, "#ffd34d", "#2a0f2e")
    tag(cr, "DOUBLE!", 500, 760, t - EAT[7], "#7cff8a", "#2a0f2e")
    tag(cr, "NOOO!", 280, 1150, t - (CH[10] + 0.1), "#ff4d4d", "#ffffff")
    tag(cr, "NICE THROW!", 560, 760, t - 18.95, "#4dd8ff", "#2a0f2e")
    if t >= TCONF:
        tag(cr, "12 / 12  HAPPY NEW YEAR!", 500, 770, min(t - TCONF, 0.9), "#ffd34d", "#2a0f2e", size=52)
    if t >= 21.1:
        cr.save()
        k = t - 21.1
        sc = ease_back(clamp(k * 4))
        cr.translate(790, 860); cr.scale(sc, sc)
        rrect(cr, -175, -55, 350, 110, 50); cr.set_source_rgba(1, 1, 1, 0.96); cr.fill()
        cr.move_to(-120, 40); cr.line_to(-185, 110); cr.line_to(-60, 45); cr.fill()
        text(cr, "Mmmph-mmph!", 0, 0, 40, "#2a0f2e")
        cr.restore()
    confetti(cr, t)

    # hook (frame 0)
    text(cr, "12 grapes before the", 500, 175, 62, "#ffffff", outline=9, outline_color="#2a0f2e")
    text(cr, "12th chime of midnight?", 500, 252, 62, "#ffd34d", outline=9, outline_color="#2a0f2e")
    text(cr, "one grape per chime, New Year tradition", 500, 318, 30, "#f3d9a4", bold=False, outline=5, outline_color="#2a0f2e")
    hud_box(cr, 80, "GRAPES", f"{n_e}/12", False)
    hud_box(cr, 520, "CHIMES", f"{n_c}/12", behind)


# ---------------------------------------------------------------- audio
def nom(vol=0.3, f=260):
    n = int(0.18 * SR); tt = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * (1 - 0.4 * tt / 0.18) * tt) * (np.sin(np.pi * tt / 0.18) ** 2)
    nz = np.random.RandomState(int(f)).randn(n) * 0.25 * np.exp(-tt * 40)
    return (w + nz) * vol


def slide_whistle(t0, t1, f0, f1, vol=0.15):
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * tt / (t1 - t0)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * vol * np.minimum(1, tt / 0.02) * np.minimum(1, (t1 - t0 - tt) / 0.03 + 0.001)


def build_audio():
    tr = Shifted(DUR)
    ch = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [293.66, 349.23, 440.0], [196.0, 246.94, 293.66]]
    tr.music(bpm=128, chords=ch, start=0, end=TCONF, vol=0.06, drums=True, bells=False)
    for k, c in enumerate(CH):
        tr.add(c, pl.bell(196 if k < 11 else 174.6, 1.6, 0.32)); tr.add(c, pl.bell(392, 1.0, 0.1))
    for i, e in enumerate(EAT):
        tr.add(e, nom(0.32, 240 + i * 22))
        tr.add(e + 0.12, pl.pop(0.12))
    # giant grape struggle: squeaky strain
    n = int((EAT[4] - CH[4]) * SR); tt = np.arange(n) / SR
    tr.add(CH[4], np.sin(2 * np.pi * (500 + 180 * np.sin(tt * 18)) * tt) * 0.06 * np.minimum(1, tt / 0.1))
    tr.add(EAT[4], pl.kick(0.4)); tr.add(EAT[4], pl.pop(0.3))
    # runaway roll
    tr.add(9.45, slide_whistle(9.45, 10.4, 700, 300, 0.09))
    tr.add(9.45, pl.buzz(0.12))
    tr.add(EAT[5] - GRAB, pl.whoosh(0.35, 0.18))
    # double
    tr.add(EAT[7], pl.chime_up(0.18))
    # falling grape + throw back
    tr.add(CH[10] + 0.05, slide_whistle(CH[10] + 0.05, CH[10] + 0.5, 900, 200, 0.12))
    tr.add(CH[10] + 0.5, pl.noise(0.1, 0.15, 0.03))
    tr.add(18.45, slide_whistle(18.45, EAT[10], 250, 1000, 0.1))
    # tension riser into the 12th chime
    r0 = 16.0; L = CH[11] - r0; n = int(L * SR); tt = np.arange(n) / SR
    tr.add(r0, np.sin(2 * np.pi * np.cumsum(160 * 2 ** (tt / L * 2)) / SR) * (tt / L) ** 2 * 0.09)
    # payoff
    tr.add(TCONF, pl.kick(0.8)); tr.add(TCONF, pl.noise(0.4, 0.45, 0.09)); tr.add(TCONF + 0.05, pl.chime_up(0.3))
    rsn = np.random.RandomState(3)
    for k in range(60):   # crowd cheer: squeaky chirps
        t0 = TCONF + 0.1 + rsn.uniform(0, 2.2)
        tr.add(t0, pl.tone(rsn.uniform(900, 1800), 0.09, 0.05, 0.005, 0.05, "tri"))
    for k in range(4):
        tr.add(TCONF + 0.4 + k * 0.35, pl.noise(0.25, 0.12, 0.06))
    tr.music(bpm=128, chords=[[261.63, 329.63, 392.0], [349.23, 440.0, 523.25]], start=TCONF + 0.1, end=DUR, vol=0.075, drums=True)
    for k in range(5):
        tr.add(21.1 + k * 0.22, pl.tone(300 + 40 * (k % 2), 0.15, 0.12, 0.01, 0.08, "tri"))
    return tr


T0 = 0.3   # video starts on the first chime (story time 0.3)


def vframe(cr, t):
    frame(cr, t + T0)


class Shifted(pl.Track):
    def write(self, path):
        self.buf = self.buf[int(T0 * SR):]
        self.dur = self.dur - T0
        super().write(path)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        out = sys.argv[2]; os.makedirs(out, exist_ok=True)
        for tv in [float(v) for v in sys.argv[3].split(",")]:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
            vframe(cr, tv); s.write_to_png(f"{out}/g{tv:05.2f}.png")
    else:
        pl.render(vframe, DUR - T0, build_audio(), sys.argv[1])
        print("DUR", DUR)
