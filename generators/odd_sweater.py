"""Spot-the-odd-sweater eye test (Ugly Christmas Sweater Day). 3 levels, countdown + reveal.
usage: python3 odd_sweater.py out.mp4
"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

DUR = 29.0
# level: (cols, rows, odd_index, kind, start)
LEVELS = [
    dict(cols=4, rows=5, odd=13, kind="motif", start=1.8, name="LEVEL 1", tag="EASY", tagc="#4ade80"),
    dict(cols=5, rows=6, odd=8, kind="collar", start=9.6, name="LEVEL 2", tag="HARD", tagc="#fbbf24"),
    dict(cols=5, rows=7, odd=26, kind="shade", start=17.4, name="LEVEL 3", tag="EVIL", tagc="#f87171"),
]
SHOW, COUNT, REVEAL = 0.6, 5.0, 1.6  # grid pop-in, countdown, reveal


def sweater(cr, x, y, s, body="#c81d25", trim="#ffffff", collar="#ffffff", motif="tree", alpha=1.0):
    """Sweater centred at x,y with size s (~width)."""
    cr.save()
    cr.translate(x, y)
    cr.scale(s / 100, s / 100)
    # body + sleeves
    cr.new_path()
    cr.move_to(-28, -42); cr.line_to(-48, -36); cr.line_to(-60, 10); cr.line_to(-46, 14)
    cr.line_to(-38, -12); cr.line_to(-36, 44); cr.line_to(36, 44); cr.line_to(38, -12)
    cr.line_to(46, 14); cr.line_to(60, 10); cr.line_to(48, -36); cr.line_to(28, -42)
    cr.curve_to(18, -30, -18, -30, -28, -42)
    cr.close_path()
    cr.set_source_rgba(*hexc(body, alpha)); cr.fill_preserve()
    cr.set_source_rgba(0, 0, 0, 0.35 * alpha); cr.set_line_width(2.5); cr.stroke()
    # collar
    cr.new_path(); cr.move_to(-28, -42); cr.curve_to(-18, -30, 18, -30, 28, -42)
    cr.set_source_rgba(*hexc(collar, alpha)); cr.set_line_width(6); cr.stroke()
    # zigzag bands
    for by in (-4, 34):
        cr.new_path()
        for i in range(13):
            px = -36 + i * 6
            py = by + (3 if i % 2 else -3)
            (cr.move_to if i == 0 else cr.line_to)(px, py)
        cr.set_source_rgba(*hexc(trim, alpha)); cr.set_line_width(3); cr.stroke()
    # cuffs
    cr.set_source_rgba(*hexc(trim, alpha))
    cr.set_line_width(4)
    cr.move_to(-60, 10); cr.line_to(-46, 14); cr.stroke()
    cr.move_to(60, 10); cr.line_to(46, 14); cr.stroke()
    # motif
    if motif == "tree":
        cr.new_path(); cr.move_to(0, 4); cr.line_to(-11, 26); cr.line_to(11, 26); cr.close_path()
        cr.set_source_rgba(*hexc("#1f9d55", alpha)); cr.fill()
        cr.set_source_rgba(*hexc("#7c4a1e", alpha)); cr.rectangle(-2.5, 26, 5, 4); cr.fill()
        star(cr, 0, 4, 4.5); cr.set_source_rgba(*hexc("#ffd23f", alpha)); cr.fill()
    elif motif == "star":
        star(cr, 0, 16, 12); cr.set_source_rgba(*hexc("#ffd23f", alpha)); cr.fill()
    cr.restore()


def level_cells(L):
    cols, rows = L["cols"], L["rows"]
    x0, x1, y0, y1 = 80, 920, 400, 1400
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    s = min(cw, ch) * 0.82
    cells = []
    for r in range(rows):
        for c in range(cols):
            cells.append((x0 + cw * (c + 0.5), y0 + ch * (r + 0.5), s))
    return cells


def draw_level(cr, t, L):
    lt = t - L["start"]
    cells = level_cells(L)
    reveal_t = SHOW + COUNT
    revealed = lt >= reveal_t
    rp = clamp((lt - reveal_t) / 0.4)
    for i, (x, y, s) in enumerate(cells):
        appear = ease_back((lt - i * 0.012) / 0.35)
        if appear <= 0:
            continue
        kw = {}
        if i == L["odd"]:
            if L["kind"] == "motif":
                kw["motif"] = "star"
            elif L["kind"] == "collar":
                kw["collar"] = "#c81d25"
            elif L["kind"] == "shade":
                kw["body"] = "#e0353d"
        if L["kind"] == "collar":
            kw.setdefault("body", "#15803d"); kw.setdefault("collar", "#ffffff")
            kw["motif"] = "star"
        if L["kind"] == "shade":
            kw.setdefault("body", "#c81d25")
            kw["motif"] = "tree"
        a = 1.0 if (not revealed or i == L["odd"]) else 1 - 0.7 * rp
        wob = math.sin(t * 3 + i) * 2 if not revealed else 0
        sweater(cr, x, y + wob, s * appear, alpha=a, **kw)
    # header
    hp = ease_out(lt / 0.4)
    rrect(cr, CX - 300, 175 - 60 * (1 - hp), 600, 90, 45)
    cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    text(cr, L["name"], CX - 70, 220 - 60 * (1 - hp), 54, "#ffffff")
    rrect(cr, CX + 85, 190 - 60 * (1 - hp), 160, 60, 30)
    cr.set_source_rgba(*hexc(L["tagc"])); cr.fill()
    text(cr, L["tag"], CX + 165, 220 - 60 * (1 - hp), 40, "#111111")
    if not revealed:
        text(cr, "Find the ODD sweater", CX, 320, 66, "#ffd23f", outline=8)
        if lt > SHOW:
            ct = lt - SHOW
            num = max(1, 5 - int(ct))
            countdown_ring(cr, CX, 1470, 50, 1 - ct / COUNT, num)
    else:
        x, y, s = cells[L["odd"]]
        pulse = 1 + 0.08 * math.sin((lt - reveal_t) * 12)
        cr.set_source_rgba(*hexc("#ffd23f")); cr.set_line_width(10)
        cr.arc(x, y, s * 0.62 * pulse * ease_back(rp), 0, 2 * math.pi); cr.stroke()
        why = {"motif": "Star instead of a tree!", "collar": "Red collar!",
               "shade": "Slightly lighter red!"}[L["kind"]]
        text(cr, why, CX, 320, 64, "#ffffff", outline=8)
        text(cr, "Got it?", CX, 1470, 56, "#4ade80", outline=6)


def frame(cr, t):
    bg_gradient(cr, "#0b3d2e", "#062019")
    snowfall(cr, t, 45, alpha=0.35)
    brand(cr)
    progress_bar(cr, t / DUR)
    if t < LEVELS[0]["start"]:
        p = ease_back(t / 0.5)
        sweater(cr, CX, 900, 420 * p, motif="tree")
        text(cr, "UGLY SWEATER", CX, 330, 92 * clamp(p), "#ffd23f", outline=10)
        text(cr, "EYE TEST", CX, 450, 110 * clamp(p), "#ffffff", outline=10)
        text(cr, "3 levels. Level 3 is evil.", CX, 1330, 54, "#ffffff", outline=6, alpha=clamp(t / 0.6))
        return
    end_start = LEVELS[-1]["start"] + SHOW + COUNT + REVEAL + 0.6
    for L in LEVELS:
        nxt = L["start"] + SHOW + COUNT + REVEAL + 0.6
        if L["start"] <= t < nxt:
            draw_level(cr, t, L)
            return
    # end card
    et = t - end_start
    p = ease_back(et / 0.5)
    sweater(cr, CX - 200, 700, 200 * p, motif="tree")
    sweater(cr, CX, 660, 240 * p, body="#15803d", motif="star")
    sweater(cr, CX + 200, 700, 200 * p, body="#e0353d", motif="tree")
    text(cr, "How many did you get?", CX, 950, 66, "#ffffff", outline=8)
    for i, n in enumerate(["0", "1", "2", "3"]):
        bx = CX - 285 + i * 190
        rrect(cr, bx - 70, 1030, 140, 140, 30)
        cr.set_source_rgba(*hexc(["#f87171", "#fbbf24", "#60a5fa", "#4ade80"][i])); cr.fill()
        text(cr, n + "/3", bx, 1100, 52, "#111111")
    text(cr, "Comment your score!", CX, 1260, 62, "#ffd23f", outline=8)
    text(cr, "Follow for a new test every day", CX, 1380, 44, "#ffffff", alpha=clamp(et / 0.8))


def build_audio():
    tr = Track(DUR)
    tr.music(bpm=120, vol=0.09, start=0)
    tr.add(0.0, chime_up(0.3))
    for L in LEVELS:
        s = L["start"]
        tr.add(s, whoosh(0.4, 0.3))
        for k in range(6):
            tr.add(s + k * 0.06, pop(0.15))
        for k in range(5):
            tr.add(s + SHOW + k, tick(0.3))
        tr.add(s + SHOW + COUNT, ding(0.4))
    tr.add(LEVELS[-1]["start"] + SHOW + COUNT + REVEAL + 0.6, chime_up(0.3))
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[1])
