"""Gingerbread House LOADING 0% -> 100% (trend: "0 to 100% loading bar" glow-up format).
A gingerbread house builds itself in stages while a candy-stripe loading bar fills; stalls at 99%; 100% = lights + snow.
Look: peach bakery wall with polka dots, red gingham table, phone-style loading UI in DM Sans.
usage: python3 gingerbread_loading.py OUT.mp4 [still t ...]"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
import cairocffi as cairo

W, H = 1080, 1920
FONT = "DM Sans"
CX, GY = 500, 1270          # house centre x, ground (plate top) y
L, R_, WT = 270, 730, 960   # wall left/right x, wall top y
APX, APY = 500, 700         # roof apex
EL, ER, EY = 200, 800, 985  # eaves
DUR = 28.0
HS, HGY = 1.2, 1395   # house drawn scaled about its ground point
TY = int(HGY + 30 * HS)
# (time, percent, caption)
ST = [(0.0, 0, "preheating the oven..."), (0.4, 8, "laying the foundation..."), (2.4, 16, "raising the walls..."),
      (3.8, 25, "installing the front door..."), (5.2, 33, "roof, part 1..."), (6.4, 40, "roof, part 2..."),
      (7.8, 48, "piping the icing..."), (9.8, 56, "framing the windows..."), (11.6, 64, "GUMDROPS!"),
      (13.8, 72, "candy cane pillars..."), (15.6, 80, "chimney + fresh snow..."), (17.6, 88, "turning on the lights..."),
      (19.4, 95, "fairy lights..."), (21.0, 99, "99%... come on..."), (23.4, 100, "LOADED!")]


def stage_t(i):
    return ST[i][0]


def pct(t):
    for i in range(len(ST) - 1):
        a, b = ST[i], ST[i + 1]
        if a[0] <= t < b[0]:
            if b[1] == 100:
                return 99
            return a[1] + (b[1] - a[1]) * P.ease_out((t - a[0]) / min(1.0, b[0] - a[0]))
    return 100


def cap(t):
    c = ST[0][2]
    for s in ST:
        if t >= s[0]: c = s[2]
    return c


def txt(cr, s, x, y, size, col=(1, 1, 1), a=1.0, bold=True, maxw=860, outline=0, ocol=(1, 1, 1)):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size); e = cr.text_extents(s)
    if e[2] > maxw:
        size *= maxw / e[2]; cr.set_font_size(size); e = cr.text_extents(s)
    cr.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1]); cr.text_path(s)
    if outline:
        cr.set_source_rgba(*ocol, a); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*col, a); cr.fill()


BG = None
def bg(cr):
    global BG
    if BG is None:
        sc = P.SCALE
        BG = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * sc), int(H * sc))
        c = cairo.Context(BG); c.scale(sc, sc)
        g = cairo.LinearGradient(0, 0, 0, TY)
        g.add_color_stop_rgb(0, 1.0, 0.87, 0.80); g.add_color_stop_rgb(1, 1.0, 0.74, 0.68); c.set_source(g); c.paint()
        for y in range(40, TY, 110):
            for x in range(40 + (y // 110 % 2) * 55, W, 110):
                c.set_source_rgba(1, 1, 1, 0.35); c.arc(x, y, 9, 0, 2 * math.pi); c.fill()
        # gingham table
        c.set_source_rgb(1, 1, 1); c.rectangle(0, TY, W, H); c.fill()
        for k in range(0, W, 80):
            c.set_source_rgba(0.88, 0.2, 0.25, 0.45); c.rectangle(k, TY, 40, H); c.fill()
        for k in range(TY, H, 80):
            c.set_source_rgba(0.88, 0.2, 0.25, 0.45); c.rectangle(0, k, W, 40); c.fill()
        c.set_source_rgba(0, 0, 0, 0.12); c.rectangle(0, TY, W, 10); c.fill()
    cr.save(); cr.identity_matrix(); cr.set_source_surface(BG, 0, 0); cr.paint(); cr.restore()


GB = (0.78, 0.48, 0.24); GBD = (0.60, 0.34, 0.16)


def drop(t, t0, d=0.35):
    """returns (y-offset, alpha) for an element dropping in at t0"""
    if t < t0: return None
    k = P.clamp((t - t0) / d)
    return -320 * (1 - P.ease_back(k)) if k < 1 else 0, 1


def cookie(cr, path_fn, dy):
    cr.save(); cr.translate(0, dy)
    path_fn(); cr.set_source_rgb(*GB); cr.fill_preserve()
    cr.set_source_rgb(*GBD); cr.set_line_width(5); cr.stroke()
    cr.restore()


def roof_left():
    cr_ = CR[0]; cr_.move_to(APX, APY - 20); cr_.line_to(APX, APY + 30); cr_.line_to(EL + 10, EY + 40); cr_.line_to(EL - 25, EY); cr_.close_path()


def roof_right():
    cr_ = CR[0]; cr_.move_to(APX, APY - 20); cr_.line_to(APX, APY + 30); cr_.line_to(ER - 10, EY + 40); cr_.line_to(ER + 25, EY); cr_.close_path()


CR = [None]


def icing_edge(cr, x0, y0, x1, y1, prog, drips=True):
    n = 16
    cr.set_source_rgb(1, 1, 1); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    m = int(n * prog)
    pts = []
    for i in range(m + 1):
        f = i / n
        pts.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))
    if len(pts) > 1:
        cr.set_line_width(16)
        cr.move_to(*pts[0])
        for i in range(1, len(pts)):
            px, py = pts[i - 1]; qx, qy = pts[i]
            cr.curve_to(px, py + 18, qx, qy + 18, qx, qy)
        cr.stroke()
        if drips:
            for i in range(1, len(pts)):
                if i % 2 == 0:
                    qx, qy = pts[i]; L_ = 22 + 14 * ((i * 7) % 3)
                    cr.set_line_width(12); cr.move_to(qx - 10, qy + 8); cr.line_to(qx - 10, qy + L_); cr.stroke()
                    cr.arc(qx - 10, qy + L_, 8, 0, 2 * math.pi); cr.fill()


GUM = [(0.95, 0.25, 0.35), (0.3, 0.75, 0.4), (1.0, 0.8, 0.2), (0.45, 0.5, 0.95), (0.95, 0.5, 0.8)]


def gumdrop(cr, x, y, col, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgb(*col); cr.move_to(-26, 10); cr.curve_to(-26, -34, 26, -34, 26, 10); cr.close_path(); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.6)
    for (dx, dy) in ((-10, -8), (6, -14), (12, 0), (-4, 2)):
        cr.arc(dx, dy, 3, 0, 6.3); cr.fill()
    cr.restore()


def candy_cane(cr, x, y, h, dy):
    cr.save(); cr.translate(x, y + dy)
    cr.set_line_width(26); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgb(1, 1, 1); cr.move_to(0, 0); cr.line_to(0, -h); cr.arc_negative(-30, -h, 30, 0, math.pi); cr.stroke()
    cr.set_source_rgb(0.9, 0.15, 0.2); cr.set_line_width(26)
    cr.set_dash([18, 18], (-x * 0.1)); cr.move_to(0, 0); cr.line_to(0, -h); cr.arc_negative(-30, -h, 30, 0, math.pi); cr.stroke(); cr.set_dash([])
    cr.restore()


ROOF_GUMS = [(APX + (EL - APX) * f, APY + (EY - APY) * f - 30) for f in (0.15, 0.38, 0.6, 0.82)] + \
            [(APX + (ER - APX) * f, APY + (EY - APY) * f - 30) for f in (0.15, 0.38, 0.6, 0.82)] + [(APX, APY - 40)]
ROOF_GUMS.sort(key=lambda p: p[1])
BULBS = [(EL + (ER - EL) * k / 13, EY + 60 + 18 * math.sin(k * math.pi / 13 * 13 / 2 * 2) * 0) for k in range(14)]


def draw(cr, t):
    CR[0] = cr
    bg(cr)
    cr.save(); cr.translate(CX, HGY); cr.scale(HS, HS); cr.translate(-CX, -GY)
    lit = P.clamp((t - stage_t(11)) / 0.4)
    done = t >= stage_t(14)
    dk = t - stage_t(14)
    # glow behind house when done
    if done:
        g = cairo.RadialGradient(CX, 1000, 50, CX, 1000, 600)
        g.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.55 * P.clamp(dk / 0.5)); g.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
        cr.set_source(g); cr.paint()
    # plate
    d = drop(t, stage_t(1))
    if d:
        cr.save(); cr.translate(0, d[0])
        cr.set_source_rgba(0, 0, 0, 0.15); cr.save(); cr.translate(CX, GY + 40); cr.scale(1, 0.12); cr.arc(0, 0, 400, 0, 6.3); cr.restore(); cr.fill()
        cr.set_source_rgb(0.92, 0.93, 0.97); cr.save(); cr.translate(CX, GY + 18); cr.scale(1, 0.13); cr.arc(0, 0, 380, 0, 6.3); cr.restore(); cr.fill()
        cr.set_source_rgb(0.8, 0.82, 0.9); cr.set_line_width(4); cr.save(); cr.translate(CX, GY + 18); cr.scale(1, 0.13); cr.arc(0, 0, 330, 0, 6.3); cr.restore(); cr.stroke()
        cr.restore()
    # walls
    d = drop(t, stage_t(2))
    if d:
        cookie(cr, lambda: cr.rectangle(L, WT, R_ - L, GY - WT), d[0])
        # gable triangle behind roof
        cookie(cr, lambda: (cr.move_to(L, WT), cr.line_to(APX, APY + 40), cr.line_to(R_, WT), cr.close_path()), d[0])
        cr.save(); cr.translate(0, d[0])
        for (x, y) in ((330, 1010), (450, 1180), (670, 1170), (600, 1000), (380, 1220)):
            cr.set_source_rgba(*GBD, 0.6); cr.arc(x, y, 4, 0, 6.3); cr.fill()
        cr.restore()
    # front door
    d = drop(t, stage_t(3))
    if d:
        cr.save(); cr.translate(0, d[0])
        cr.move_to(445, GY); cr.line_to(445, 1130); cr.arc(500, 1130, 55, math.pi, 0); cr.line_to(555, GY); cr.close_path()
        cr.set_source_rgb(0.45, 0.22, 0.12); cr.fill()
        cr.set_source_rgb(1, 0.8, 0.3); cr.arc(535, 1200, 8, 0, 6.3); cr.fill()
        cr.restore()
    # windows (dark until lit)
    if t >= stage_t(2):
        for wx in (310, 600):
            cr.set_source_rgb(0.30 + 0.7 * lit, 0.18 + 0.62 * lit, 0.10 + 0.25 * lit)
            P.rrect(cr, wx, 1040, 100, 100, 10); cr.fill()
            if lit > 0:
                g = cairo.RadialGradient(wx + 50, 1090, 10, wx + 50, 1090, 160)
                g.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.45 * lit); g.add_color_stop_rgba(1, 1, 0.85, 0.4, 0)
                cr.set_source(g); cr.arc(wx + 50, 1090, 160, 0, 6.3); cr.fill()
    # window icing frames
    if t >= stage_t(7):
        k = P.clamp((t - stage_t(7)) / 1.2)
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for wx in (310, 600):
            per = 400 * k
            cr.set_dash([per, 1000]); P.rrect(cr, wx, 1040, 100, 100, 10); cr.stroke()
            cr.set_dash([])
            if k >= 1:
                cr.move_to(wx + 50, 1040); cr.line_to(wx + 50, 1140); cr.move_to(wx, 1090); cr.line_to(wx + 100, 1090); cr.stroke()
        if k > 0.5:
            cr.set_dash([]); cr.move_to(445, GY); cr.line_to(445, 1130); cr.arc(500, 1130, 55, math.pi, 0); cr.line_to(555, GY); cr.stroke()
    # roof slabs
    d = drop(t, stage_t(4))
    if d: cookie(cr, roof_left, d[0])
    d = drop(t, stage_t(5))
    if d: cookie(cr, roof_right, d[0])
    # chimney (behind snow, on right slab)
    d = drop(t, stage_t(10))
    if d:
        cr.save(); cr.translate(0, d[0])
        cr.set_source_rgb(*GB); cr.move_to(640, 900); cr.line_to(640, 760); cr.line_to(720, 760); cr.line_to(720, 950); cr.close_path(); cr.fill()
        cr.set_source_rgb(*GBD); cr.set_line_width(5); cr.move_to(640, 900); cr.line_to(640, 760); cr.line_to(720, 760); cr.line_to(720, 950); cr.stroke()
        cr.set_source_rgb(1, 1, 1); P.rrect(cr, 628, 742, 104, 30, 14); cr.fill()
        cr.restore()
        # snow layer on roof
        k = P.clamp((t - stage_t(10) - 0.3) / 0.6)
        if k > 0:
            cr.set_source_rgba(1, 1, 1, k)
            cr.move_to(APX, APY - 38); cr.line_to(EL - 40, EY - 8); cr.curve_to(EL - 20, EY + 30, EL + 20, EY + 10, EL + 40, EY + 20)
            cr.line_to(APX, APY + 6); cr.line_to(ER - 40, EY + 20); cr.curve_to(ER - 20, EY + 10, ER + 20, EY + 30, ER + 40, EY - 8); cr.close_path(); cr.fill()
    # icing along eaves
    if t >= stage_t(6):
        k = P.clamp((t - stage_t(6)) / 1.6)
        icing_edge(cr, APX, APY + 30, EL + 10, EY + 40, k)
        icing_edge(cr, APX, APY + 30, ER - 10, EY + 40, k)
        if k > 0.3:
            icing_edge(cr, L, GY - 4, R_, GY - 4, (k - 0.3) / 0.7, drips=False)
    # gumdrops
    for i, (x, y) in enumerate(ROOF_GUMS):
        t0 = stage_t(8) + i * 0.2
        if t >= t0:
            s = P.ease_back(P.clamp((t - t0) / 0.25))
            gumdrop(cr, x, y + (0 if i else 0), GUM[i % 5], 1.15 * s)
    # candy canes
    for i, x in enumerate((405, 595)):
        d = drop(t, stage_t(9) + i * 0.35)
        if d: candy_cane(cr, x, GY, 170, d[0])
    # peppermint path
    if t >= stage_t(9) + 0.8:
        for i, (x, y) in enumerate(((500, GY + 50), (470, GY + 100), (520, GY + 150))):
            s = P.ease_back(P.clamp((t - stage_t(9) - 0.8 - i * 0.15) / 0.25))
            if s <= 0: continue
            cr.save(); cr.translate(x, y); cr.scale(s, s * 0.45)
            cr.set_source_rgb(1, 1, 1); cr.arc(0, 0, 34, 0, 6.3); cr.fill()
            for j in range(6):
                cr.set_source_rgb(0.9, 0.15, 0.2); cr.move_to(0, 0); cr.arc(0, 0, 34, j * 1.047, j * 1.047 + 0.5); cr.close_path(); cr.fill()
            cr.restore()
    # smoke
    if lit > 0:
        for k in range(5):
            ph = ((t - stage_t(11)) * 0.5 + k / 5) % 1
            cr.set_source_rgba(1, 1, 1, 0.6 * (1 - ph) * lit)
            cr.arc(680 + 40 * math.sin(ph * 5 + k), 720 - ph * 330, 22 + 30 * ph, 0, 6.3); cr.fill()
    # fairy lights along eaves
    if t >= stage_t(12):
        cols = [(1, 0.3, 0.3), (0.3, 0.9, 0.4), (1, 0.85, 0.2), (0.4, 0.6, 1)]
        for side in (-1, 1):
            ex = EL if side < 0 else ER
            for i in range(7):
                f = (i + 0.5) / 7
                t0 = stage_t(12) + i * 0.1
                if t < t0: continue
                x = APX + (ex - APX) * f + side * 0; y = APY + 30 + (EY + 40 - APY - 30) * f + 50
                on = 0.55 + 0.45 * math.sin(t * 6 + i * 1.7 + side)
                c = cols[(i + (side > 0)) % 4]
                g = cairo.RadialGradient(x, y, 2, x, y, 34)
                g.add_color_stop_rgba(0, *c, 0.8 * on); g.add_color_stop_rgba(1, *c, 0)
                cr.set_source(g); cr.arc(x, y, 34, 0, 6.3); cr.fill()
                cr.set_source_rgb(*c); cr.arc(x, y, 10, 0, 6.3); cr.fill()
    # done: falling snow + star sparkles
    if done:
        P.snowfall(cr, dk, 50, 7, 0.8 * P.clamp(dk / 0.5))
        for i in range(8):
            a = i * 0.785 + dk; r = 250 + 60 * math.sin(dk * 2 + i)
            x, y = CX + r * math.cos(a) * 1.4, 950 + r * math.sin(a)
            s = 10 + 6 * math.sin(dk * 5 + i)
            cr.set_source_rgba(1, 0.95, 0.6, 0.9); P.star(cr, x, y, s, 4, 0.3); cr.fill()
    cr.restore()
    # ---- loading UI
    p = pct(t)
    if not done or dk < 1.8:
        txt(cr, "GINGERBREAD HOUSE", 500, 205, 84, (0.55, 0.22, 0.12), maxw=860)
        txt(cr, "LOADING..." if not done else "LOADED!", 500, 290, 48, (0.9, 0.2, 0.3))
    else:
        k = P.ease_back(P.clamp((dk - 1.8) / 0.4))
        txt(cr, "At what % would", 500, 200, 72 * max(k, 0.01), (0.55, 0.22, 0.12))
        txt(cr, "YOU eat it?", 500, 285, 84 * max(k, 0.01), (0.9, 0.2, 0.3))
    bx, by, bw, bh = 120, 370, 760, 64
    P.rrect(cr, bx - 8, by - 8, bw + 16, bh + 16, 40); cr.set_source_rgb(1, 1, 1); cr.fill()
    P.rrect(cr, bx, by, bw, bh, 32); cr.set_source_rgb(0.98, 0.88, 0.85); cr.fill()
    fw = max(bh, bw * p / 100)
    cr.save(); P.rrect(cr, bx, by, fw, bh, 32); cr.clip()
    cr.set_source_rgb(0.92, 0.18, 0.27); cr.paint()
    cr.set_source_rgb(1, 1, 1)
    off = (t * 80) % 60
    for x in range(-100, W + 100, 60):
        cr.move_to(x + off, by); cr.line_to(x + off + 30, by); cr.line_to(x + off - 10, by + bh); cr.line_to(x + off - 40, by + bh); cr.close_path(); cr.fill()
    cr.restore()
    stall = 21.0 <= t < 23.4
    ps = 1 + (0.06 * math.sin(t * 25) if stall else 0) + (0.25 * max(0, 1 - dk / 0.4) if done else 0)
    txt(cr, f"{int(p)}%", 500, 500, 92 * ps, (0.9, 0.2, 0.3) if done else (0.25, 0.12, 0.08), outline=10)
    c = cap(t)
    if done and dk > 2.6:
        txt(cr, "Comment your % below", 500, 590, 46, (0.55, 0.22, 0.12), P.clamp((dk - 2.6) / 0.3))
    else:
        txt(cr, c, 500, 590, 42, (0.45, 0.25, 0.2), bold=False)


def audio():
    tr = P.Track(DUR)
    tr.music(bpm=112, start=0.0, end=21.0, vol=0.06, drums=True, bells=False)
    def thud(t0):
        tr.add(t0 + 0.3, P.kick(0.55)); tr.add(t0 + 0.3, P.noise(0.12, 0.2, 0.05, hp=False))
    for i in (1, 2, 3, 4, 5, 10):
        tr.add(stage_t(i), P.whoosh(0.3, 0.12)); thud(stage_t(i))
    # icing squish
    for k in range(8):
        tr.add(stage_t(6) + k * 0.2, P.noise(0.18, 0.06, 0.08, hp=False) * np.sin(np.linspace(0, np.pi, int(0.18 * P.SR))))
    for k in range(4):
        tr.add(stage_t(7) + k * 0.3, P.noise(0.15, 0.05, 0.06, hp=False))
    # gumdrop pops (ascending)
    pent = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.5, 1567.98]
    for i in range(len(ROOF_GUMS)):
        tr.add(stage_t(8) + i * 0.2, P.pop(0.25)); tr.add(stage_t(8) + i * 0.2, P.tone(pent[i], 0.25, 0.12, 0.002, 0.1))
    tr.add(stage_t(9), P.thud if False else P.kick(0.3)); tr.add(stage_t(9) + 0.35, P.kick(0.3))
    for i in range(3): tr.add(stage_t(9) + 0.8 + i * 0.15, P.pop(0.2))
    tr.add(stage_t(11), P.tick(0.4)); tr.add(stage_t(11) + 0.05, P.chime_up(0.18))
    for i in range(14):
        tr.add(stage_t(12) + i * 0.1 * (0.5 if i < 7 else 0.5), P.bell(1046.5 * 2 ** ((i % 7) / 7), 0.5, 0.06))
    # stall at 99%: ticking + suspense
    for k in range(8):
        tr.add(21.0 + k * 0.3, P.tick(0.2))
    tr.add(22.4, P.whoosh(1.0, 0.18))
    # 100%
    T = stage_t(14)
    tr.add(T, P.kick(0.7)); tr.add(T, P.chime_up(0.3))
    for f in (261.63, 329.63, 392.0, 523.25, 659.25, 783.99):
        tr.add(T, P.bell(f, 3.0, 0.08)); tr.add(T, P.tone(f / 2, 4.0, 0.04, 0.05, 2.0, "tri"))
    tr.music(bpm=112, start=T + 0.8, end=DUR, vol=0.05, drums=False, bells=True)
    tr.add(T + 1.8, P.whoosh(0.4, 0.15)); tr.add(T + 2.0, P.pop(0.25))
    return tr


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        P.SCALE = 0.5
        for s in sys.argv[3:]:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
            cr = cairo.Context(surf); cr.scale(0.5, 0.5); draw(cr, float(s))
            surf.write_to_png(f"{out}_{s}.png")
    else:
        P.render(draw, DUR, audio(), out)
