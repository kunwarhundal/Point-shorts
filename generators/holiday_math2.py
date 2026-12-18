"""Holiday symbol math puzzle with countdown and step-by-step reveal.
Sequel (#2): star+star+star=12 -> star=4; star+gift+gift=20 -> gift=8; gift+bell+bell=14 -> bell=3;
final: star + gift x bell = 4 + 24 = 28 (multiplication first, not 36).
usage: python3 holiday_math2.py out.mp4
"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

DUR = 25.0
ROWS = [  # tokens, appear time
    (["star", "+", "star", "+", "star", "=", "12"], 0.3),
    (["star", "+", "gift", "+", "gift", "=", "20"], 1.5),
    (["gift", "+", "bell", "+", "bell", "=", "14"], 2.7),
]
FINAL = (["star", "+", "gift", "×", "bell", "=", "?"], 3.9)
CD0, CD1 = 4.6, 12.6        # countdown
REV = CD1                   # reveal steps
STEPS = [REV + 0.2, REV + 1.6, REV + 3.0, REV + 4.6, REV + 6.0]
END = REV + 7.8


def icon(cr, kind, x, y, s, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s / 100, s / 100)
    if kind == "tree":
        for i, (w, yy) in enumerate([(70, 30), (56, 5), (40, -20)]):
            cr.new_path(); cr.move_to(0, yy - 32); cr.line_to(-w / 2 - 4, yy + 10); cr.line_to(w / 2 + 4, yy + 10); cr.close_path()
            cr.set_source_rgba(*hexc(["#15803d", "#16a34a", "#22c55e"][i], alpha)); cr.fill()
        cr.set_source_rgba(*hexc("#7c4a1e", alpha)); cr.rectangle(-8, 40, 16, 12); cr.fill()
        star(cr, 0, -52, 13); cr.set_source_rgba(*hexc("#ffd23f", alpha)); cr.fill()
        for (bx, by, c) in [(-14, 28, "#ef4444"), (16, 14, "#60a5fa"), (-6, -2, "#fbbf24")]:
            cr.arc(bx, by, 5, 0, 2 * math.pi); cr.set_source_rgba(*hexc(c, alpha)); cr.fill()
    elif kind == "star":
        star(cr, 0, 4, 50); cr.set_source_rgba(*hexc("#ffd23f", alpha)); cr.fill_preserve()
        cr.set_source_rgba(*hexc("#f59e0b", alpha)); cr.set_line_width(5); cr.stroke()
        cr.set_source_rgba(1, 1, 1, 0.6 * alpha); star(cr, -10, -6, 9); cr.fill()
    elif kind == "gift":
        cr.set_source_rgba(*hexc("#ef4444", alpha)); rrect(cr, -40, -22, 80, 66, 8); cr.fill()
        cr.set_source_rgba(*hexc("#dc2626", alpha)); rrect(cr, -46, -36, 92, 22, 6); cr.fill()
        cr.set_source_rgba(*hexc("#fde047", alpha)); cr.rectangle(-8, -36, 16, 80); cr.fill()
        cr.set_line_width(9); cr.set_source_rgba(*hexc("#fde047", alpha))
        for sx in (-1, 1):
            cr.save(); cr.translate(sx * 16, -46); cr.scale(1, 0.6); cr.arc(0, 0, 15, 0, 2 * math.pi); cr.restore(); cr.stroke()
    elif kind == "bell":
        cr.new_path(); cr.move_to(-38, 30); cr.curve_to(-30, 20, -30, -10, -26, -22)
        cr.curve_to(-20, -46, 20, -46, 26, -22); cr.curve_to(30, -10, 30, 20, 38, 30); cr.close_path()
        cr.set_source_rgba(*hexc("#fbbf24", alpha)); cr.fill_preserve()
        cr.set_source_rgba(*hexc("#b45309", alpha)); cr.set_line_width(4); cr.stroke()
        cr.arc(0, 36, 9, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#b45309", alpha)); cr.fill()
        cr.set_source_rgba(*hexc("#dc2626", alpha)); cr.set_line_width(7)
        cr.move_to(-14, -44); cr.curve_to(-8, -56, 8, -56, 14, -44); cr.stroke()
    cr.restore()


def draw_row(cr, toks, y, p, s=104, hl=False, qtxt="?"):
    widths = [s * 1.15 if t in ("tree", "star", "bell", "gift") else (s * 0.55 if t in "+×=" else s * 1.25) for t in toks]
    total = sum(widths)
    x = CX - total / 2
    if hl:
        rrect(cr, 70, y - 85, 860, 170, 40)
        cr.set_source_rgba(1, 1, 1, 0.12); cr.fill()
        rrect(cr, 70, y - 85, 860, 170, 40)
        cr.set_source_rgba(*hexc("#ffd23f", 0.9)); cr.set_line_width(5); cr.stroke()
    for i, (t, w) in enumerate(zip(toks, widths)):
        q = ease_back((p - i * 0.05) / 0.3)
        if q <= 0:
            x += w; continue
        cx = x + w / 2
        if t in ("tree", "star", "bell", "gift"):
            icon(cr, t, cx, y, s * q)
        elif t == "?":
            text(cr, qtxt, cx, y, s * 0.95 * q, "#ffd23f" if qtxt == "?" else "#4ade80", outline=6)
        else:
            text(cr, t, cx, y, s * 0.8 * q, "#ffffff", outline=5 if t.isdigit() else 0)
        x += w


def frame(cr, t):
    bg_gradient(cr, "#1e1b4b", "#0f172a")
    snowfall(cr, t, 35, seed=9, alpha=0.3)
    brand(cr)
    progress_bar(cr, t / DUR)
    if t < END:
        # title
        if t < 1.6:
            p = ease_back(t / 0.45)
            text(cr, "BRAIN TEST #2", CX, 220, 74 * clamp(p), "#ffd23f", outline=9)
            text(cr, "Can you solve the last line?", CX, 310, 50, "#ffffff", outline=6, alpha=clamp(t / 0.5))
        else:
            text(cr, "Solve the last line", CX, 230, 64, "#ffd23f", outline=8)
            text(cr, "in 8 seconds", CX, 310, 50, "#ffffff", outline=6)
        for toks, at in ROWS:
            if t >= at:
                draw_row(cr, toks, 470 + 190 * ROWS.index((toks, at)), (t - at) * 1.2)
        if t >= FINAL[1]:
            q = "?" if t < STEPS[4] else "28"
            draw_row(cr, FINAL[0], 1080, (t - FINAL[1]) * 1.2, hl=True, qtxt=q)
        if CD0 <= t < CD1:
            ct = t - CD0
            countdown_ring(cr, CX, 1340, 70, 1 - ct / (CD1 - CD0), 8 - int(ct))
        if t >= REV:
            vals = [("star", "4"), ("gift", "8"), ("bell", "3")]
            for i, (k, v) in enumerate(vals):
                p = ease_back((t - STEPS[i]) / 0.35)
                if p <= 0:
                    continue
                bx = CX - 280 + i * 280
                rrect(cr, bx - 125, 1250, 250, 110, 30); cr.set_source_rgba(0, 0, 0, 0.4); cr.fill()
                icon(cr, k, bx - 55, 1305, 80 * p)
                text(cr, "= " + v, bx + 45, 1305, 54 * p, "#4ade80")
            if t >= STEPS[3]:
                p = clamp((t - STEPS[3]) / 0.3)
                text(cr, "× comes first: 8 × 3 = 24", CX, 1420, 50, "#ffffff", outline=6, alpha=p)
            if t >= STEPS[4]:
                p = ease_back((t - STEPS[4]) / 0.4)
                text(cr, "4 + 24 = 28", CX, 1495, 60 * clamp(p, 0, 1.2), "#ffd23f", outline=7)
        return
    # end card
    et = t - END
    p = ease_back(et / 0.5)
    icon(cr, "gift", CX - 220, 560, 170 * p)
    icon(cr, "star", CX, 520, 170 * p)
    icon(cr, "bell", CX + 220, 560, 170 * p)
    text(cr, "Answer: 28", CX, 800, 100 * clamp(p), "#4ade80", outline=10)
    text(cr, "(not 36 — multiply first!)", CX, 910, 48, "#ffffff", outline=6)
    text(cr, "Did you get it?", CX, 1080, 70, "#ffd23f", outline=8)
    text(cr, "Comment YES or NO", CX, 1180, 62, "#ffffff", outline=8)
    text(cr, "Follow for a new puzzle every day", CX, 1320, 44, "#ffffff", alpha=clamp(et / 0.8))


def build_audio():
    tr = Track(DUR)
    tr.music(bpm=112, vol=0.08, chords=[[293.66, 369.99, 440.0], [246.94, 293.66, 369.99],
                                        [196.0, 246.94, 293.66], [220.0, 277.18, 329.63]])
    tr.add(0, chime_up(0.3))
    for _, at in ROWS + [FINAL]:
        tr.add(at, whoosh(0.35, 0.25))
        for k in range(4):
            tr.add(at + 0.1 + k * 0.1, pop(0.14))
    for k in range(8):
        tr.add(CD0 + k, tick(0.32 if k < 5 else 0.42))
    for s in STEPS[:4]:
        tr.add(s, bell(1568, 0.6, 0.25))
    tr.add(STEPS[4], ding(0.45))
    tr.add(END, chime_up(0.3))
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[1])
