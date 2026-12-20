"""Guess the Carol from pictures (Go Caroling Day, Dec 20). 5 levels, picture rebus + letter blanks,
4-second countdown, reveal plays the opening notes of the (public-domain) carol on a music box.
Look: red velvet + gold songbook, cream cards, faint music staff, Cardo serif.
usage: python3 guess_the_carol.py OUTDIR [still t1 t2 ...]"""
import os, sys, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
SERIF = "Cardo"
GOLD = (0.98, 0.80, 0.36)
CREAM = (0.99, 0.95, 0.86)
INK = (0.22, 0.07, 0.09)
RED = (0.72, 0.09, 0.14)
GREEN = (0.10, 0.42, 0.25)

HOOK = 1.6
LEVEL = 6.0      # per level
REVEAL = 3.8     # reveal time inside a level
OUTRO = 3.2

# answer, tokens (icon names or text "T:..."), melody [(midi, beats)], label
L = [
    ("JINGLE BELLS", ["bell", "bell"], [(64, 1), (64, 1), (64, 2), (64, 1), (64, 1), (64, 2), (64, 1), (67, 1), (60, 1.5), (62, .5), (64, 3)], "EASY"),
    ("SILENT NIGHT", ["mute", "moon"], [(67, 1.5), (69, .5), (67, 1), (64, 3), (67, 1.5), (69, .5), (67, 1), (64, 3)], "EASY"),
    ("JOY TO THE WORLD", ["joy", "T:2", "globe"], [(72, 2), (71, 1.5), (69, .5), (67, 3), (65, 1), (64, 2), (62, 2), (60, 3)], "MEDIUM"),
    ("DECK THE HALLS", ["cards", "T:THE", "hall"], [(67, 1.5), (65, .5), (64, 1), (62, 1), (60, 1), (62, 1), (64, 1), (60, 1)], "HARD"),
    ("THE TWELVE DAYS OF CHRISTMAS", ["T:12", "calendar", "tree"], [(62, .5), (62, .5), (62, 1), (67, .5), (67, .5), (67, 1), (66, .5), (67, .5), (69, .5), (71, .5), (72, .5), (69, .5), (71, 1.5)], "EVIL"),
]
DUR = HOOK + LEVEL * len(L) + OUTRO


def text(cr, s, x, y, size, col, a=1.0, fam=SERIF, bold=True, maxw=880, outline=0, ocol=INK):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    e = cr.text_extents(s)
    if e[2] > maxw:
        size *= maxw / e[2]; cr.set_font_size(size); e = cr.text_extents(s)
    cr.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1])
    cr.text_path(s)
    if outline:
        cr.set_source_rgba(*ocol, a); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*col, a); cr.fill()


# ------------------------------------------------------------------ background
def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(s)
    g = cairo.RadialGradient(500, 800, 100, 500, 900, 1300)
    g.add_color_stop_rgb(0, 0.55, 0.06, 0.11); g.add_color_stop_rgb(1, 0.18, 0.02, 0.05)
    cr.set_source(g); cr.paint()
    # velvet sheen stripes
    for i in range(0, W + 200, 46):
        lg = cairo.LinearGradient(i, 0, i + 46, 0)
        lg.add_color_stop_rgba(0, 1, 1, 1, 0.0); lg.add_color_stop_rgba(0.5, 1, 1, 1, 0.025); lg.add_color_stop_rgba(1, 1, 1, 1, 0)
        cr.set_source(lg); cr.rectangle(i, 0, 46, H); cr.fill()
    # faint music staffs
    cr.set_line_width(2)
    for base in (430, 1290):
        for k in range(5):
            cr.set_source_rgba(*GOLD, 0.10); cr.move_to(0, base + k * 18); cr.line_to(W, base + k * 18); cr.stroke()
    # gold double frame
    for inset, lw in ((28, 4), (42, 1.5)):
        cr.set_source_rgba(*GOLD, 0.8); cr.set_line_width(lw)
        P.rrect(cr, inset, inset, W - 2 * inset, H - 2 * inset, 26); cr.stroke()
    # corner holly
    for (cx, cy) in ((70, 70), (W - 70, 70), (70, H - 70), (W - 70, H - 70)):
        for a in (0.6, 2.2):
            cr.save(); cr.translate(cx, cy); cr.rotate(a)
            cr.set_source_rgb(*GREEN); cr.scale(1, 0.45); cr.arc(0, 0, 34, 0, 2 * math.pi); cr.restore(); cr.fill()
        for (dx, dy) in ((-6, -4), (7, -2), (0, 8)):
            cr.set_source_rgb(0.85, 0.1, 0.12); cr.arc(cx + dx, cy + dy, 8, 0, 2 * math.pi); cr.fill()
    return s


BG = make_bg()


# ------------------------------------------------------------------ icons (drawn at origin, size ~ 220)
def icon_bell(cr, t):
    sw = 0.25 * math.sin(t * 9)
    cr.save(); cr.rotate(sw)
    g = cairo.LinearGradient(-80, 0, 80, 0)
    g.add_color_stop_rgb(0, 0.75, 0.5, 0.1); g.add_color_stop_rgb(0.45, 1, 0.86, 0.4); g.add_color_stop_rgb(1, 0.7, 0.45, 0.08)
    cr.move_to(-20, -80); cr.curve_to(-60, -78, -55, 10, -90, 55); cr.line_to(90, 55); cr.curve_to(55, 10, 60, -78, 20, -80); cr.close_path()
    cr.set_source(g); cr.fill()
    cr.set_source_rgb(0.65, 0.4, 0.05); P.rrect(cr, -95, 48, 190, 18, 9); cr.fill()
    cr.arc(0, 72, 16, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*RED); P.rrect(cr, -14, -102, 28, 26, 8); cr.fill()
    cr.restore()
    cr.set_source_rgba(*INK, 0.7); cr.set_line_width(6); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for s_ in (-1, 1):
        for r in (110, 135):
            cr.arc(0, 0, r, (-0.35 if s_ > 0 else math.pi - 0.35), (0.35 if s_ > 0 else math.pi + 0.35)); cr.stroke()


def icon_mute(cr, t):
    cr.set_source_rgb(*INK)
    cr.move_to(-95, -35); cr.line_to(-45, -35); cr.line_to(15, -85); cr.line_to(15, 85); cr.line_to(-45, 35); cr.line_to(-95, 35); cr.close_path(); cr.fill()
    cr.set_source_rgb(*RED); cr.set_line_width(16); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(45, -40); cr.line_to(115, 40); cr.move_to(115, -40); cr.line_to(45, 40); cr.stroke()


def icon_moon(cr, t):
    cr.set_source_rgb(0.12, 0.14, 0.35); cr.arc(0, 0, 110, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(1, 0.88, 0.45); cr.arc(-10, 0, 70, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(0.12, 0.14, 0.35); cr.arc(18, -16, 62, 0, 2 * math.pi); cr.fill()
    for (x, y, r) in ((55, 40, 12), (60, -55, 9), (-60, -70, 8), (25, 80, 7)):
        tw = 0.7 + 0.3 * math.sin(t * 6 + x)
        cr.set_source_rgba(1, 1, 0.85, tw); P.star(cr, x, y, r * 1.6, 4, 0.35); cr.fill()


def icon_joy(cr, t):
    b = 6 * math.sin(t * 8)
    cr.set_source_rgb(1, 0.78, 0.2); cr.arc(0, b, 95, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK)
    for s_ in (-1, 1):
        cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.arc(s_ * 34, -18 + b, 16, math.pi + 0.2, 2 * math.pi - 0.2); cr.stroke()
    cr.move_to(-52, 18 + b); cr.curve_to(-40, 80 + b, 40, 80 + b, 52, 18 + b); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.95, 0.4, 0.45); cr.arc(0, 52 + b, 18, 0, math.pi); cr.fill()
    for s_ in (-1, 1):
        cr.set_source_rgba(1, 0.45, 0.45, 0.5); cr.arc(s_ * 62, 20 + b, 14, 0, 2 * math.pi); cr.fill()


def icon_globe(cr, t):
    cr.save()
    cr.arc(0, 0, 100, 0, 2 * math.pi); cr.set_source_rgb(0.22, 0.55, 0.88); cr.fill_preserve(); cr.clip()
    off = (t * 40) % 200
    cr.set_source_rgb(0.2, 0.68, 0.32)
    for k in (-1, 0, 1):
        ox = -off + k * 200
        cr.move_to(ox - 70, -60); cr.curve_to(ox - 20, -90, ox + 10, -40, ox - 10, -10); cr.curve_to(ox - 30, 20, ox - 60, 10, ox - 70, -60); cr.fill()
        cr.move_to(ox + 30, 10); cr.curve_to(ox + 80, -10, ox + 90, 40, ox + 60, 80); cr.curve_to(ox + 30, 70, ox + 20, 40, ox + 30, 10); cr.fill()
    cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.25); cr.arc(-35, -40, 28, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(5); cr.arc(0, 0, 100, 0, 2 * math.pi); cr.stroke()


def icon_cards(cr, t):
    for i, (a, col, sym) in enumerate(((-0.35, RED, "heart"), (0, INK, "spade"), (0.35, RED, "diamond"))):
        cr.save(); cr.rotate(a); cr.translate(0, 10)
        P.rrect(cr, -60, -150 + 40, 120, 170, 14); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
        cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
        cr.set_source_rgb(*col)
        y0 = -25
        if sym == "heart":
            cr.move_to(0, y0 + 30); cr.curve_to(-50, y0 - 5, -25, y0 - 40, 0, y0 - 15); cr.curve_to(25, y0 - 40, 50, y0 - 5, 0, y0 + 30); cr.fill()
        elif sym == "diamond":
            cr.move_to(0, y0 - 38); cr.line_to(28, y0); cr.line_to(0, y0 + 38); cr.line_to(-28, y0); cr.close_path(); cr.fill()
        else:
            cr.move_to(0, y0 - 38); cr.curve_to(45, y0, 35, y0 + 30, 0, y0 + 12); cr.curve_to(-35, y0 + 30, -45, y0, 0, y0 - 38); cr.fill()
            cr.move_to(0, y0 + 5); cr.line_to(14, y0 + 38); cr.line_to(-14, y0 + 38); cr.close_path(); cr.fill()
        cr.restore()


def icon_hall(cr, t):
    # corridor in one-point perspective
    cr.set_source_rgb(0.93, 0.86, 0.72); cr.rectangle(-110, -110, 220, 220); cr.fill()
    cr.set_source_rgb(0.55, 0.32, 0.18)
    cr.move_to(-110, 110); cr.line_to(-30, 30); cr.line_to(30, 30); cr.line_to(110, 110); cr.close_path(); cr.fill()  # floor
    cr.set_source_rgb(0.98, 0.95, 0.88); cr.rectangle(-30, -30, 60, 60); cr.fill()  # far wall
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    for (a, b) in (((-110, -110), (-30, -30)), ((110, -110), (30, -30)), ((-110, 110), (-30, 30)), ((110, 110), (30, 30))):
        cr.move_to(*a); cr.line_to(*b); cr.stroke()
    cr.rectangle(-30, -30, 60, 60); cr.stroke()
    # doors on side walls
    cr.set_source_rgb(*GREEN)
    cr.move_to(-92, -50); cr.line_to(-62, -36); cr.line_to(-62, 50); cr.line_to(-92, 78); cr.close_path(); cr.fill()
    cr.move_to(92, -50); cr.line_to(62, -36); cr.line_to(62, 50); cr.line_to(92, 78); cr.close_path(); cr.fill()
    cr.set_source_rgb(*INK); cr.rectangle(-110, -110, 220, 220); cr.stroke()
    # tiny garland
    cr.set_source_rgb(0.85, 0.1, 0.12)
    for k in range(7):
        cr.arc(-90 + k * 30, -100 + 8 * math.sin(k * 1.3 + t * 3), 6, 0, 2 * math.pi); cr.fill()


def icon_calendar(cr, t):
    P.rrect(cr, -95, -95, 190, 200, 18); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    P.rrect(cr, -95, -95, 190, 56, 18); cr.set_source_rgb(*RED); cr.fill()
    cr.rectangle(-95, -60, 190, 21); cr.fill()
    cr.set_source_rgb(*INK)
    for s_ in (-1, 1):
        P.rrect(cr, s_ * 50 - 8, -115, 16, 40, 8); cr.fill()
    for r in range(3):
        for c in range(4):
            on = (r * 4 + c) < 8 + int(t * 2) % 5
            cr.set_source_rgb(*(GREEN if on else (0.8, 0.8, 0.8)))
            cr.rectangle(-75 + c * 40, -25 + r * 40, 30, 30); cr.fill()


def icon_tree(cr, t):
    cr.set_source_rgb(0.45, 0.25, 0.1); cr.rectangle(-18, 70, 36, 40); cr.fill()
    for i, (w, y) in enumerate(((110, 70), (85, 15), (60, -40))):
        cr.set_source_rgb(0.08 + 0.04 * i, 0.45 + 0.05 * i, 0.22)
        cr.move_to(-w, y); cr.line_to(0, y - 85); cr.line_to(w, y); cr.close_path(); cr.fill()
    cr.set_source_rgb(1, 0.85, 0.2); P.star(cr, 0, -125, 26 + 3 * math.sin(t * 6)); cr.fill()
    for (x, y, c) in ((-40, 45, RED), (35, 30, (0.2, 0.5, 0.95)), (-15, -10, (1, 0.8, 0.1)), (25, -45, RED), (60, 60, (1, 0.8, 0.1))):
        cr.set_source_rgb(*c); cr.arc(x, y, 9, 0, 2 * math.pi); cr.fill()


ICONS = {"bell": icon_bell, "mute": icon_mute, "moon": icon_moon, "joy": icon_joy, "globe": icon_globe,
         "cards": icon_cards, "hall": icon_hall, "calendar": icon_calendar, "tree": icon_tree}


def draw_tokens(cr, tokens, t_in, t):
    n = len(tokens)
    slot = 330 if n == 2 else 215
    plus_w = 70 if n == 2 else 45
    total = n * slot + (n - 1) * plus_w
    x = 500 - total / 2 + slot / 2
    cy = 860
    for i, tok in enumerate(tokens):
        u = (t_in - i * 0.18) / 0.35
        sc = P.ease_back(P.clamp(u))
        if sc > 0.01:
            cr.save(); cr.translate(x, cy)
            s = sc * (0.82 if n == 3 else 1.0)
            cr.scale(s, s)
            if tok.startswith("T:"):
                word = tok[2:]
                text(cr, word, 0, 0, 170 if len(word) <= 2 else 105, RED, fam="Cardo", outline=0, maxw=175)
            else:
                ICONS[tok](cr, t)
            cr.restore()
        if i < n - 1:
            u2 = P.clamp((t_in - i * 0.18 - 0.2) / 0.2)
            text(cr, "+", x + slot / 2 + plus_w / 2, cy, 90, GOLD, u2, fam="DejaVu Sans")
        x += slot + plus_w


def blanks(answer, reveal_u):
    """letters revealed left->right when reveal_u in 0..1"""
    out, n_letters = [], sum(c != " " for c in answer)
    shown = int(round(reveal_u * n_letters))
    k = 0
    for c in answer:
        if c == " ":
            out.append("  ")
        else:
            out.append(c if k < shown else "_")
            out.append(" ")
            k += 1
    return "".join(out).strip()


sparks = []
srng = random.Random(4)


def frame(cr, fi):
    t = fi / FPS
    cr.set_source_surface(BG, 0, 0); cr.paint()
    text(cr, "GO CAROLING DAY  ·  DEC 20", 500, 140, 34, GOLD, fam="Cardo")
    if t < HOOK:
        u = t / HOOK
        sc = P.ease_back(P.clamp(t / 0.4))
        cr.save(); cr.translate(500, 760); cr.scale(sc, sc)
        text(cr, "GUESS THE", 0, -110, 110, CREAM, outline=8)
        text(cr, "CAROL", 0, 40, 200, GOLD, outline=10)
        cr.restore()
        text(cr, "from pictures only · 5 levels", 500, 1010, 54, CREAM, P.clamp((t - 0.3) / 0.3), bold=False)
        text(cr, "Level 5 is EVIL", 500, 1110, 60, (1, 0.55, 0.55), P.clamp((t - 0.6) / 0.3))
        return
    lt = t - HOOK
    li = int(lt // LEVEL)
    if li >= len(L):
        u = t - (HOOK + LEVEL * len(L))
        sc = P.ease_back(P.clamp(u / 0.4))
        cr.save(); cr.translate(500, 560); cr.scale(max(sc, 0.01), max(sc, 0.01))
        text(cr, "How many", 0, -70, 110, CREAM, outline=6)
        text(cr, "did you get?", 0, 60, 110, CREAM, outline=6)
        cr.restore()
        a = P.clamp((u - 0.3) / 0.3)
        for k in range(6):
            x = 500 + (k - 2.5) * 140
            P.rrect(cr, x - 58, 760, 116, 116, 22); cr.set_source_rgba(*GOLD, a); cr.fill()
            text(cr, f"{k}/5", x, 818, 50, INK, a)
        text(cr, "Comment your score", 500, 960, 64, GOLD, a)
        a2 = P.clamp((u - 0.8) / 0.3)
        P.rrect(cr, 110, 1150, 780, 200, 34); cr.set_source_rgba(0.1, 0.02, 0.04, 0.85 * a2); cr.fill()
        cr.set_source_rgba(*GOLD, a2); cr.set_line_width(3); P.rrect(cr, 110, 1150, 780, 200, 34); cr.stroke()
        text(cr, "New brain game every day", 500, 1215, 54, CREAM, a2)
        text(cr, "Subscribe so you don't miss one", 500, 1290, 44, GOLD, a2, bold=False)
        return
    ans, toks, mel, lab = L[li]
    u = lt - li * LEVEL
    # level header
    hdr_col = (1, 0.5, 0.5) if lab == "EVIL" else GOLD
    text(cr, f"LEVEL {li + 1} / 5", 500, 250, 84, CREAM, outline=6)
    text(cr, lab, 500, 335, 46, hdr_col)
    # card
    slide = 1 - P.ease_out(P.clamp(u / 0.3))
    cr.save(); cr.translate(slide * 900, 0)
    P.rrect(cr, 80, 560, 840, 600, 40); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    P.rrect(cr, 70, 545, 840, 600, 40); cr.set_source_rgb(*CREAM); cr.fill()
    cr.set_source_rgba(*GOLD, 1); cr.set_line_width(5); P.rrect(cr, 88, 563, 804, 564, 30); cr.stroke()
    draw_tokens(cr, toks, u - 0.15, t)
    cr.restore()
    # blanks / answer
    if u < REVEAL:
        text(cr, blanks(ans, 0), 500, 1250, 64 if len(ans) < 20 else 46, CREAM, fam="DejaVu Sans Mono", bold=True)
        rem = REVEAL - u
        if u > 0.3:
            P.countdown_ring(cr, 500, 1410, 52, rem / (REVEAL - 0.3), int(math.ceil(rem)), "#f6c85c")
    else:
        v = u - REVEAL
        ru = P.clamp(v / 0.35)
        sc = 0.8 + 0.2 * P.ease_back(ru)
        cr.save(); cr.translate(500, 1290); cr.scale(sc, sc)
        P.rrect(cr, -430, -95, 860, 190, 30)
        g = cairo.LinearGradient(0, -95, 0, 95)
        g.add_color_stop_rgb(0, 1, 0.88, 0.5); g.add_color_stop_rgb(1, 0.85, 0.6, 0.2)
        cr.set_source(g); cr.fill()
        text(cr, ans, 0, 0, 92, INK, maxw=800)
        cr.restore()
        if v < 1.2:
            for _ in range(4):
                a = srng.uniform(0, 2 * math.pi); r = 200 + srng.uniform(0, 260) * v
                cr.set_source_rgba(1, 0.9, 0.5, P.clamp(1 - v)); P.star(cr, 500 + math.cos(a) * r * 1.6, 1290 + math.sin(a) * r * 0.6, 12, 4, 0.4); cr.fill()


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def musicbox(fq, dur, vol):
    n = int(dur * P.SR); tt = np.arange(n) / P.SR
    w = np.sin(2 * np.pi * fq * tt) + 0.4 * np.sin(2 * np.pi * fq * 3.01 * tt) * np.exp(-tt * 8) + 0.2 * np.sin(2 * np.pi * fq * 5.2 * tt) * np.exp(-tt * 14)
    return w * np.minimum(1, tt / 0.003) * np.exp(-tt * 3.2) * vol


def audio(path):
    tr = P.Track(DUR)
    # soft sleigh-bell shaker bed on 8ths, warm pad
    bpm = 104; beat = 60 / bpm
    tt = 0.0
    while tt < DUR - 0.2:
        tr.add(tt, P.noise(0.05, 0.05, 0.015)); tr.add(tt + beat / 2, P.noise(0.04, 0.035, 0.01))
        tt += beat
    pads = [[196.0, 246.94, 293.66], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
    tt, ci = 0.0, 0
    while tt < DUR:
        for fq in pads[ci % 4]:
            tr.add(tt, P.tone(fq, beat * 8 + 0.5, 0.03, 0.4, beat * 6, "tri"))
        tt += beat * 8; ci += 1
    tr.add(0, P.whoosh(0.5, 0.25)); tr.add(0.05, P.chime_up(0.2))
    for i, (ans, toks, mel, lab) in enumerate(L):
        t0 = HOOK + i * LEVEL
        tr.add(t0, P.whoosh(0.35, 0.2))
        for j in range(len(toks)):
            tr.add(t0 + 0.15 + j * 0.18 + 0.1, P.pop(0.22))
        for s in range(1, 4):
            tr.add(t0 + REVEAL - s, P.tick(0.2))
        tr.add(t0 + REVEAL, P.ding(0.25))
        bt = 0.17
        tm = t0 + REVEAL + 0.1
        for (m, b) in mel:
            if tm > t0 + LEVEL + 0.6:
                break
            tr.add(tm, musicbox(midi(m), 1.0, 0.16))
            tm += b * bt
    te = HOOK + LEVEL * len(L)
    tr.add(te, P.chime_up(0.25))
    for fq in (392.0, 493.88, 587.33, 783.99):
        tr.add(te + 0.8, musicbox(fq, 1.6, 0.08))
    tr.write(path)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        for tt in sys.argv[3:]:
            cr = cairo.Context(surf); frame(cr, int(float(tt) * FPS)); surf.write_to_png(os.path.join(out, f"gc_{tt}.png"))
    else:
        P.render(lambda cr, t: frame(cr, int(round(t * FPS))), DUR, type("Tr", (), {"write": staticmethod(audio)}), os.path.join(out, "guess-the-carol.mp4"))
