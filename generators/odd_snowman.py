"""Spot-the-odd-snowman eye test (doubling down on the odd-one-out format). 3 levels, countdown + reveal.
usage: python3 odd_snowman.py out.mp4
"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

DUR = 29.0
# level: (cols, rows, odd_index, kind, start)
LEVELS = [
    dict(cols=4, rows=5, odd=6, kind="hat", start=1.8, name="LEVEL 1", tag="EASY", tagc="#4ade80"),
    dict(cols=5, rows=6, odd=23, kind="buttons", start=9.6, name="LEVEL 2", tag="HARD", tagc="#fbbf24"),
    dict(cols=6, rows=7, odd=15, kind="nose", start=17.4, name="LEVEL 3", tag="EVIL", tagc="#f87171"),
]
SHOW, COUNT, REVEAL = 0.6, 5.0, 1.6  # grid pop-in, countdown, reveal


def snowman(cr, x, y, s, hat="#111827", buttons=3, nose=1, alpha=1.0):
    """Snowman centred at x,y, size s (~height). nose=1 points right, -1 left."""
    cr.save(); cr.translate(x, y); cr.scale(s / 100, s / 100)
    A = alpha
    for (cy, r) in [(26, 24), (-10, 17)]:
        cr.arc(0, cy, r, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#f8fafc", A)); cr.fill_preserve()
        cr.set_source_rgba(*hexc("#94a3b8", A)); cr.set_line_width(1.6); cr.stroke()
    # scarf
    cr.set_source_rgba(*hexc("#dc2626", A)); rrect(cr, -15, 3, 30, 6, 3); cr.fill(); cr.rectangle(6, 5, 6, 14); cr.fill()
    # hat
    cr.set_source_rgba(*hexc(hat, A)); cr.rectangle(-16, -27, 32, 4); cr.fill(); cr.rectangle(-10, -44, 20, 18); cr.fill()
    # eyes
    cr.set_source_rgba(*hexc("#111827", A))
    for ex in (-6, 6):
        cr.arc(ex, -14, 2.2, 0, 2 * math.pi); cr.fill()
    # carrot nose
    cr.new_path(); cr.move_to(0, -11); cr.line_to(14 * nose, -8.5); cr.line_to(0, -7); cr.close_path()
    cr.set_source_rgba(*hexc("#f97316", A)); cr.fill()
    # buttons
    cr.set_source_rgba(*hexc("#111827", A))
    ys = [16, 26, 36] if buttons == 3 else [19, 33]
    for by in ys:
        cr.arc(0, by, 2.6, 0, 2 * math.pi); cr.fill()
    # arms
    cr.set_source_rgba(*hexc("#7c4a1e", A)); cr.set_line_width(2.5)
    cr.move_to(-22, 14); cr.line_to(-40, 2); cr.stroke(); cr.move_to(22, 14); cr.line_to(40, 2); cr.stroke()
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
            if L["kind"] == "hat":
                kw["hat"] = "#dc2626"
            elif L["kind"] == "buttons":
                kw["buttons"] = 2
            elif L["kind"] == "nose":
                kw["nose"] = -1
        a = 1.0 if (not revealed or i == L["odd"]) else 1 - 0.7 * rp
        wob = math.sin(t * 3 + i) * 2 if not revealed else 0
        snowman(cr, x, y + wob, s * appear * 1.05, alpha=a, **kw)
    # header
    hp = ease_out(lt / 0.4)
    rrect(cr, CX - 300, 175 - 60 * (1 - hp), 600, 90, 45)
    cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    text(cr, L["name"], CX - 70, 220 - 60 * (1 - hp), 54, "#ffffff")
    rrect(cr, CX + 85, 190 - 60 * (1 - hp), 160, 60, 30)
    cr.set_source_rgba(*hexc(L["tagc"])); cr.fill()
    text(cr, L["tag"], CX + 165, 220 - 60 * (1 - hp), 40, "#111111")
    if not revealed:
        text(cr, "Find the ODD snowman", CX, 320, 66, "#ffd23f", outline=8)
        if lt > SHOW:
            ct = lt - SHOW
            num = max(1, 5 - int(ct))
            countdown_ring(cr, CX, 1470, 50, 1 - ct / COUNT, num)
    else:
        x, y, s = cells[L["odd"]]
        pulse = 1 + 0.08 * math.sin((lt - reveal_t) * 12)
        cr.set_source_rgba(*hexc("#ffd23f")); cr.set_line_width(10)
        cr.arc(x, y, s * 0.62 * pulse * ease_back(rp), 0, 2 * math.pi); cr.stroke()
        why = {"hat": "Red hat!", "buttons": "Only 2 buttons!",
               "nose": "Nose points the other way!"}[L["kind"]]
        text(cr, why, CX, 320, 64, "#ffffff", outline=8, maxw=860)
        text(cr, "Got it?", CX, 1470, 56, "#4ade80", outline=6)


def frame(cr, t):
    bg_gradient(cr, "#0c4a6e", "#082f49")
    snowfall(cr, t, 45, alpha=0.35)
    brand(cr)
    progress_bar(cr, t / DUR)
    if t < LEVELS[0]["start"]:
        p = ease_back(t / 0.5)
        snowman(cr, CX, 900, 600 * p)
        text(cr, "SNOWMAN", CX, 330, 110 * clamp(p), "#ffffff", outline=10)
        text(cr, "EYE TEST", CX, 450, 110 * clamp(p), "#38bdf8", outline=10)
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
    snowman(cr, CX - 230, 700, 280 * p, hat="#dc2626")
    snowman(cr, CX, 660, 330 * p, buttons=2)
    snowman(cr, CX + 230, 700, 280 * p, nose=-1)
    text(cr, "How many did you get?", CX, 950, 66, "#ffffff", outline=8)
    for i, n in enumerate(["0", "1", "2", "3"]):
        bx = CX - 285 + i * 190
        rrect(cr, bx - 70, 1030, 140, 140, 30)
        cr.set_source_rgba(*hexc(["#f87171", "#fbbf24", "#60a5fa", "#4ade80"][i])); cr.fill()
        text(cr, n + "/3", bx, 1100, 52, "#111111")
    text(cr, "Comment your score!", CX, 1260, 62, "#ffd23f", outline=8)
    text(cr, "Follow for a new eye test every day", CX, 1380, 44, "#ffffff", maxw=800, alpha=clamp(et / 0.8))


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
