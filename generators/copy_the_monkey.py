"""COPY THE MONKEY challenge (original take on the "Copy the Monkey" TikTok trend).
An original plush monkey is tossed in, lands in a pose; viewer copies it. 5 poses EASY -> IMPOSSIBLE.
Look: cobalt toy-room with rotating sunburst, striped play-mat floor, Fira Sans Black type.
usage: python3 copy_the_monkey.py OUTDIR [still t...]"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
from pointlib import W, H, clamp, ease_back, ease_out, hexc, rrect
import cairocffi as cairo

P.FONT = "Fira Sans"
CX, FLOOR = 500, 1265
FUR, FUR_D, SKIN, INK = "#9a6236", "#5a3519", "#f3d3a4", "#24150b"
D = math.radians

# pose: rot (body, deg), arms (shoulder, elbow) L/R, legs (hip, knee) L/R  (angles from straight down, + toward screen right)
TUCK = dict(rot=0, la=(-60, 60), ra=(60, -60), ll=(-100, 70), rl=(100, -70), tail=1.0)
POSES = [
    dict(name="THE STAR", lvl="EASY", col="#4ade80", rot=0, la=(-130, -130), ra=(130, 130), ll=(-28, -28), rl=(28, 28), tail=0.6),
    dict(name="THE FLAMINGO", lvl="MEDIUM", col="#facc15", rot=0, la=(-165, -200), ra=(165, 200), ll=(-95, 0), rl=(0, 0), tail=-0.5),
    dict(name="THE AIRPLANE", lvl="HARD", col="#fb923c", rot=-75, la=(-95, -95), ra=(95, 95), ll=(0, 0), rl=(75, 75), tail=0.8),
    dict(name="THE PRETZEL", lvl="EXPERT", col="#f472b6", rot=0, la=(-160, 35), ra=(160, -35), ll=(-80, 40), rl=(80, -40), tail=-1.0, sit=True),
    dict(name="THE HEADSTAND SPLITS", lvl="IMPOSSIBLE", col="#ef4444", rot=180, la=(-150, -170), ra=(150, 170), ll=(-90, -90), rl=(90, 90), tail=1.2),
]
INTRO = 0.35
TOSS, HOLD, GAP = 0.75, 3.1, 0.25
ROUND = TOSS + HOLD + GAP
STARTS = [INTRO + i * ROUND for i in range(len(POSES))]
END_T = STARTS[-1] + ROUND
DUR = END_T + 3.4
UA, LA, UL, LL = 70, 62, 78, 70  # limb lengths


def lerp(a, b, t):
    return a + (b - a) * t


def blend(p, q, t):
    r = {}
    for k in ("la", "ra", "ll", "rl"):
        r[k] = (lerp(p[k][0], q[k][0], t), lerp(p[k][1], q[k][1], t))
    r["rot"] = lerp(p["rot"], q["rot"], t); r["tail"] = lerp(p["tail"], q["tail"], t)
    return r


def joints(pose):
    """local coords (body centre 0,0, y down). Returns dict of points."""
    j = {}
    j["neck"] = (0, -62); j["head"] = (0, -125)
    for side, sx in (("l", -1), ("r", 1)):
        sh = (sx * 46, -42); a1, a2 = pose[side + "a"]
        el = (sh[0] + UA * math.sin(D(a1)), sh[1] + UA * math.cos(D(a1)))
        ha = (el[0] + LA * math.sin(D(a2)), el[1] + LA * math.cos(D(a2)))
        hp = (sx * 26, 52); b1, b2 = pose[side + "l"]
        kn = (hp[0] + UL * math.sin(D(b1)), hp[1] + UL * math.cos(D(b1)))
        ft = (kn[0] + LL * math.sin(D(b2)), kn[1] + LL * math.cos(D(b2)))
        j[side + "sh"], j[side + "el"], j[side + "ha"] = sh, el, ha
        j[side + "hp"], j[side + "kn"], j[side + "ft"] = hp, kn, ft
    return j


def world(pose, s=1.0):
    r = D(pose["rot"]); c, sn = math.cos(r), math.sin(r)
    j = joints(pose)
    return {k: ((x * c - y * sn) * s, (x * sn + y * c) * s) for k, (x, y) in j.items()}


def ground_offset(pose, s=1.0):
    w = world(pose, s)
    pts = [w["lft"], w["rft"], w["head"], w["lha"], w["rha"]]
    lowest = max(p[1] + (62 * s if p is w["head"] else 20 * s) for p in pts)
    if pose.get("sit"):
        lowest = max(lowest, 70 * s)
    return lowest


def limb(cr, a, b, c, w):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, col in ((w + 10, FUR_D), (w, FUR)):
        cr.new_path(); cr.move_to(*a); cr.line_to(*b); cr.line_to(*c)
        cr.set_line_width(lw); cr.set_source_rgba(*hexc(col)); cr.stroke()


def monkey(cr, x, y, pose, s=1.0, sqx=1.0, sqy=1.0):
    cr.save(); cr.translate(x, y); cr.scale(sqx * s, sqy * s); cr.rotate(D(pose["rot"]))
    j = joints(pose)
    # tail
    tc = pose["tail"]
    cr.new_path(); cr.move_to(0, 55)
    cr.curve_to(70 * tc, 120, 140 * tc, 40, 110 * tc, -20)
    cr.curve_to(95 * tc, -45, 70 * tc, -25, 82 * tc, -8)
    for lw, col in ((22, FUR_D), (13, FUR)):
        cr.set_line_width(lw); cr.set_source_rgba(*hexc(col)); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke_preserve()
    cr.new_path()
    # back limbs
    limb(cr, j["lhp"], j["lkn"], j["lft"], 30); limb(cr, j["rhp"], j["rkn"], j["rft"], 30)
    for f in ("lft", "rft"):
        cr.arc(*j[f], 20, 0, 2 * math.pi); cr.set_source_rgba(*hexc(FUR_D)); cr.fill()
        cr.arc(*j[f], 15, 0, 2 * math.pi); cr.set_source_rgba(*hexc(SKIN)); cr.fill()
    # body
    cr.save(); cr.scale(1, 1.22); cr.arc(0, 0, 62, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc(FUR_D)); cr.fill()
    cr.save(); cr.scale(1, 1.22); cr.arc(0, 0, 56, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc(FUR)); cr.fill()
    cr.save(); cr.scale(1, 1.25); cr.arc(0, 10, 36, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*hexc(SKIN)); cr.fill()
    # stitch on belly
    cr.set_source_rgba(*hexc(FUR_D, 0.6)); cr.set_line_width(3); cr.set_dash([6, 6])
    cr.move_to(0, -20); cr.line_to(0, 50); cr.stroke(); cr.set_dash([])
    # arms
    limb(cr, j["lsh"], j["lel"], j["lha"], 28); limb(cr, j["rsh"], j["rel"], j["rha"], 28)
    for f in ("lha", "rha"):
        cr.arc(*j[f], 18, 0, 2 * math.pi); cr.set_source_rgba(*hexc(FUR_D)); cr.fill()
        cr.arc(*j[f], 13, 0, 2 * math.pi); cr.set_source_rgba(*hexc(SKIN)); cr.fill()
    # head
    hx, hy = j["head"]
    for ex in (-66, 66):
        cr.arc(hx + ex, hy - 5, 30, 0, 2 * math.pi); cr.set_source_rgba(*hexc(FUR_D)); cr.fill()
        cr.arc(hx + ex, hy - 5, 24, 0, 2 * math.pi); cr.set_source_rgba(*hexc(FUR)); cr.fill()
        cr.arc(hx + ex, hy - 5, 14, 0, 2 * math.pi); cr.set_source_rgba(*hexc(SKIN)); cr.fill()
    cr.arc(hx, hy, 66, 0, 2 * math.pi); cr.set_source_rgba(*hexc(FUR_D)); cr.fill()
    cr.arc(hx, hy, 60, 0, 2 * math.pi); cr.set_source_rgba(*hexc(FUR)); cr.fill()
    # face: heart-shaped skin patch
    cr.save(); cr.translate(hx, hy + 8)
    cr.arc(-20, -12, 26, 0, 2 * math.pi); cr.arc(20, -12, 26, 0, 2 * math.pi); cr.set_source_rgba(*hexc(SKIN)); cr.fill()
    cr.save(); cr.scale(1.35, 1); cr.arc(0, 16, 30, 0, 2 * math.pi); cr.restore(); cr.fill()
    for ex in (-20, 20):
        cr.arc(ex, -12, 9, 0, 2 * math.pi); cr.set_source_rgba(*hexc(INK)); cr.fill()
        cr.arc(ex + 3, -15, 3.2, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.set_source_rgba(*hexc(INK)); cr.arc(-7, 10, 3, 0, 2 * math.pi); cr.fill(); cr.arc(7, 10, 3, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(4); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.new_path(); cr.arc(0, 18, 18, D(20), D(160)); cr.stroke()
    cr.arc(-34, 8, 8, 0, 2 * math.pi); cr.set_source_rgba(1, 0.45, 0.5, 0.45); cr.fill()
    cr.arc(34, 8, 8, 0, 2 * math.pi); cr.fill()
    cr.restore()
    cr.restore()


def background(cr, t):
    g = cairo.RadialGradient(CX, 820, 50, CX, 820, 1200)
    g.add_color_stop_rgb(0, 0.20, 0.42, 0.95); g.add_color_stop_rgb(1, 0.07, 0.17, 0.55)
    cr.set_source(g); cr.paint()
    cr.save(); cr.translate(CX, 820); cr.rotate(t * 0.25)
    for i in range(18):
        a = i * 2 * math.pi / 18
        cr.move_to(0, 0); cr.arc(0, 0, 1500, a, a + math.pi / 18); cr.close_path()
        cr.set_source_rgba(1, 1, 1, 0.06); cr.fill()
    cr.restore()
    # play mat floor
    cr.rectangle(0, FLOOR, W, H - FLOOR); cr.set_source_rgb(0.98, 0.78, 0.25); cr.fill()
    for i in range(-6, 20):
        cr.move_to(i * 90, FLOOR); cr.line_to(i * 90 + 45, FLOOR); cr.line_to(i * 90 - 160, H); cr.line_to(i * 90 - 205, H)
        cr.close_path(); cr.set_source_rgb(1, 0.66, 0.2); cr.fill()
    cr.rectangle(0, FLOOR - 6, W, 12); cr.set_source_rgba(0, 0, 0, 0.18); cr.fill()


def chunky(cr, s, x, y, size, col="#ffffff", out=12, ocol="#0b1a4a", maxw=880):
    cr.select_font_face("Fira Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    P.FONT = "Fira Sans Black"
    P.text(cr, s, x, y, size, col, outline=out, outline_color=ocol, maxw=maxw)
    P.FONT = "Fira Sans"


dust = []


def frame(cr, t):
    background(cr, t)
    ri = max([i for i in range(len(POSES)) if t >= STARTS[i]] or [-1])
    # header
    chunky(cr, "COPY THE MONKEY", CX, 200, 96, "#ffe14d", 14)
    if t < END_T:
        chunky(cr, "Can you copy all 5 poses?", CX, 292, 46, "#ffffff", 8)
    if t >= END_T:
        end_screen(cr, t - END_T); return
    if ri < 0:
        # intro: monkey peeks from top with ?
        chunky(cr, "READY?", CX, 900, 130, "#ffffff", 14)
        return
    p = POSES[ri]; u = t - STARTS[ri]
    s = 1.65
    # pose pill
    pill_a = ease_back(clamp(u / 0.3))
    cr.save(); cr.translate(CX, 395); cr.scale(pill_a, pill_a)
    rrect(cr, -250, -40, 500, 80, 40); cr.set_source_rgba(*hexc(p["col"])); cr.fill()
    P.FONT = "Fira Sans Black"; P.text(cr, f"POSE {ri + 1}/5 · {p['lvl']}", 0, 0, 40, "#0b1a4a", maxw=460); P.FONT = "Fira Sans"
    cr.restore()
    if u < TOSS:
        v = u / TOSS
        pose = blend(TUCK, p, ease_out(clamp((v - 0.55) / 0.45)))
        pose["rot"] = lerp(-540 + p["rot"], p["rot"], ease_out(v))
        off = ground_offset(dict(p), s)
        y_land = FLOOR - off
        y = lerp(-250, y_land, v * v)
        x = CX + 160 * (1 - v)
        monkey(cr, x, y, pose, s)
    else:
        w = u - TOSS
        off = ground_offset(p, s)
        sq = 1 + 0.18 * math.exp(-w * 9) * math.cos(w * 30)
        cr.save()
        # shadow
        cr.save(); cr.translate(CX, FLOOR + 4); cr.scale(1, 0.18)
        cr.arc(0, 0, 150, 0, 2 * math.pi); cr.restore(); cr.set_source_rgba(0, 0, 0, 0.22); cr.fill()
        cr.restore()
        # squash about floor contact point
        cr.save(); cr.translate(CX, FLOOR); cr.scale(1 / sq ** 0.5, sq); cr.translate(-CX, -FLOOR)
        monkey(cr, CX, FLOOR - off, p, s)
        cr.restore()
        # dust puffs
        if w < 0.6:
            for k in range(8):
                a = math.pi + k * math.pi / 7
                d = 60 + 260 * ease_out(w / 0.6)
                cr.arc(CX + d * math.cos(a) * 1.1, FLOOR - 10 + 30 * math.sin(a) * 0.3 - 20 * w, 26 * (1 - w / 0.6), 0, 2 * math.pi)
                cr.set_source_rgba(1, 1, 1, 0.7 * (1 - w / 0.6)); cr.fill()
        # name + countdown
        na = ease_back(clamp(w / 0.25))
        cr.save(); cr.translate(CX, 1390); cr.scale(na, na)
        chunky(cr, p["name"], 0, 0, 74, "#ffffff", 12)
        cr.restore()
        if w < HOLD:
            left = HOLD - w
            n = math.ceil(left / (HOLD / 3))
            rrect(cr, 760, 470, 170, 170, 85); cr.set_source_rgba(0.04, 0.1, 0.3, 0.6); cr.fill()
            P.countdown_ring(cr, 845, 555, 62, left / HOLD, n, p["col"])
            if w > 0.25:
                chunky(cr, "COPY IT!", 210, 555, 60, p["col"], 10, maxw=300)


def end_screen(cr, u):
    final = POSES[0]
    monkey(cr, CX, FLOOR - ground_offset(final, 1.5), dict(final), 1.5)
    a = ease_back(clamp(u / 0.35))
    cr.save(); cr.translate(CX, 470); cr.scale(a, a)
    chunky(cr, "HOW MANY DID YOU COPY?", 0, 0, 66, "#ffffff", 12)
    cr.restore()
    if u > 0.4:
        b = ease_back(clamp((u - 0.4) / 0.3))
        cr.save(); cr.translate(CX, 600); cr.scale(b, b)
        chunky(cr, "Comment 0-5  ·  tag a friend", 0, 0, 46, "#ffe14d", 8)
        cr.restore()
    if u > 1.0:
        c = clamp((u - 1.0) / 0.3)
        rrect(cr, 130, 1340, 740, 120, 60); cr.set_source_rgba(1, 1, 1, c); cr.fill()
        P.FONT = "Fira Sans Black"; P.text(cr, "FOLLOW FOR DAILY CHALLENGES", CX, 1400, 42, "#1d3fbf", alpha=c, maxw=680); P.FONT = "Fira Sans"


def boing(vol=0.25):
    import numpy as np
    n = int(0.45 * P.SR); tt = np.arange(n) / P.SR
    f = 180 + 260 * np.exp(-tt * 6) * (1 + 0.3 * np.sin(tt * 60))
    return np.sin(2 * np.pi * np.cumsum(f) / P.SR) * np.exp(-tt * 6) * vol


def track():
    tr = P.Track(DUR)
    chords = [[261.63, 329.63, 392.0], [293.66, 349.23, 440.0], [329.63, 392.0, 493.88], [349.23, 440.0, 523.25]]
    tr.music(bpm=132, chords=chords, start=0, end=END_T, vol=0.065, drums=True, bells=True)
    tr.add(0.1, P.whoosh(0.5, 0.2)); tr.add(0.5, boing(0.2))
    for i, s in enumerate(STARTS):
        tr.add(s, P.whoosh(TOSS, 0.3))
        tr.add(s + TOSS, P.kick(0.75)); tr.add(s + TOSS, P.noise(0.15, 0.25, 0.06)); tr.add(s + TOSS + 0.02, boing(0.25))
        tr.add(s + TOSS + 0.25, P.bell(784 * 2 ** (i * 2 / 12), 0.6, 0.15))
        for k in range(3):
            tr.add(s + TOSS + k * HOLD / 3 + 0.05, P.tick(0.25))
    tr.add(END_T, P.chime_up(0.25)); tr.add(END_T, P.kick(0.5))
    tr.music(bpm=132, chords=[[261.63, 329.63, 392.0], [392.0, 493.88, 587.33]], start=END_T + 0.3, end=DUR, vol=0.05, drums=False, bells=True)
    return tr


if __name__ == "__main__":
    out = sys.argv[1]
    print("dur", round(DUR, 2))
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        for tt in sys.argv[3:]:
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); frame(cairo.Context(sf), float(tt))
            sf.write_to_png(os.path.join(out, f"cm_{tt}.png"))
    else:
        P.render(frame, DUR, track(), os.path.join(out, "copy-the-monkey.mp4"))
