"""Find-the-twins eye test (National Twin Day, Dec 18). Every ornament is different except TWO.
3 levels, countdown + reveal. usage: python3 find_twins.py out.mp4
"""
import sys, math, itertools, random
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

DUR = 31.0
SHOW, COUNT, REVEAL = 0.6, 6.0, 1.7
COLORS = ["#ef4444", "#3b82f6", "#22c55e", "#eab308", "#a855f7", "#ec4899", "#f97316"]
PATTERNS = ["stripes", "dots", "zigzag", "band", "plain"]
CAPS = ["#d4d4d8", "#fbbf24"]
LEVELS = [
    dict(cols=4, rows=4, seed=4, start=2.0, name="LEVEL 1", tag="EASY", tagc="#4ade80"),
    dict(cols=5, rows=5, seed=11, start=10.9, name="LEVEL 2", tag="HARD", tagc="#fbbf24"),
    dict(cols=6, rows=6, seed=29, start=19.8, name="LEVEL 3", tag="EVIL", tagc="#f87171"),
]


def plan(L):
    n = L["cols"] * L["rows"]
    combos = list(itertools.product(range(len(COLORS)), range(len(PATTERNS)), range(len(CAPS))))
    rng = random.Random(L["seed"])
    rng.shuffle(combos)
    items = combos[:n - 1]
    a = rng.randrange(n - 1)
    b = rng.randrange(n)
    while abs(b - a) < 3:
        b = rng.randrange(n)
    items.insert(b, items[a])
    # indices of the twin pair
    twins = [i for i, it in enumerate(items) if items.count(it) == 2]
    assert len(twins) == 2 and len(set(items)) == n - 1
    return items, twins


for L in LEVELS:
    L["items"], L["twins"] = plan(L)


def ornament(cr, x, y, r, item, alpha=1.0):
    ci, pi, ki = item
    col = COLORS[ci]
    cr.save()
    # hook + cap
    cr.set_source_rgba(*hexc(CAPS[ki], alpha)); cr.set_line_width(r * 0.08)
    cr.arc(x, y - r * 1.22, r * 0.14, 0, 2 * math.pi); cr.stroke()
    rrect(cr, x - r * 0.3, y - r * 1.12, r * 0.6, r * 0.26, r * 0.06); cr.fill()
    # ball
    cr.arc(x, y, r, 0, 2 * math.pi)
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    c = hexc(col, alpha)
    g.add_color_stop_rgba(0, min(1, c[0] + .35), min(1, c[1] + .35), min(1, c[2] + .35), alpha)
    g.add_color_stop_rgba(1, c[0] * .7, c[1] * .7, c[2] * .7, alpha)
    cr.set_source(g); cr.fill_preserve()
    cr.save(); cr.clip()
    cr.set_source_rgba(1, 1, 1, 0.9 * alpha); cr.set_line_width(r * 0.14)
    p = PATTERNS[pi]
    if p == "stripes":
        for k in (-0.45, 0.0, 0.45):
            cr.move_to(x - r, y + k * r - r * 0.4); cr.line_to(x + r, y + k * r + r * 0.4); cr.stroke()
    elif p == "dots":
        for dx, dy in [(-.45, -.35), (.4, -.4), (0, .05), (-.4, .45), (.45, .4)]:
            cr.arc(x + dx * r, y + dy * r, r * 0.13, 0, 2 * math.pi); cr.fill()
    elif p == "zigzag":
        cr.move_to(x - r, y)
        for k in range(9):
            cr.line_to(x - r + (k + 1) * r / 4.5, y + (-1) ** k * r * 0.22)
        cr.stroke()
    elif p == "band":
        cr.rectangle(x - r, y - r * 0.18, 2 * r, r * 0.36); cr.fill()
        cr.set_source_rgba(*hexc(CAPS[ki], alpha))
        star(cr, x, y, r * 0.16); cr.fill()
    cr.restore()
    # shine
    cr.set_source_rgba(1, 1, 1, 0.55 * alpha)
    cr.arc(x - r * 0.42, y - r * 0.45, r * 0.15, 0, 2 * math.pi); cr.fill()
    cr.restore()


def cells(L):
    cols, rows = L["cols"], L["rows"]
    x0, x1, y0, y1 = 80, 920, 420, 1390
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    r = min(cw, ch) * 0.34
    return [(x0 + cw * (c + 0.5), y0 + ch * (rr + 0.55), r) for rr in range(rows) for c in range(cols)]


def header(cr, lt, L):
    hp = ease_out(lt / 0.4)
    dy = -60 * (1 - hp)
    rrect(cr, CX - 300, 175 + dy, 600, 90, 45); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    text(cr, L["name"], CX - 70, 220 + dy, 54, "#ffffff")
    rrect(cr, CX + 85, 190 + dy, 160, 60, 30); cr.set_source_rgba(*hexc(L["tagc"])); cr.fill()
    text(cr, L["tag"], CX + 165, 220 + dy, 40, "#111111")


def draw_level(cr, t, L):
    lt = t - L["start"]
    cs = cells(L)
    rt = SHOW + COUNT
    revealed = lt >= rt
    rp = clamp((lt - rt) / 0.4)
    for i, (x, y, r) in enumerate(cs):
        ap = ease_back((lt - i * 0.01) / 0.35)
        if ap <= 0:
            continue
        a = 1.0 if (not revealed or i in L["twins"]) else 1 - 0.75 * rp
        sway = math.sin(t * 2.2 + i * 0.7) * 3 if not revealed else 0
        ornament(cr, x + sway, y, r * ap, L["items"][i], a)
    header(cr, lt, L)
    if not revealed:
        text(cr, "Find the 2 TWINS", CX, 320, 72, "#ffd23f", outline=8)
        if lt > SHOW:
            ct = lt - SHOW
            countdown_ring(cr, CX, 1475, 50, 1 - ct / COUNT, max(1, 6 - int(ct)))
    else:
        (x1, y1, r1), (x2, y2, r2) = cs[L["twins"][0]], cs[L["twins"][1]]
        cr.set_source_rgba(*hexc("#ffd23f")); cr.set_line_width(8)
        cr.set_dash([18, 14]); cr.move_to(x1, y1)
        cr.line_to(x1 + (x2 - x1) * ease_out(rp), y1 + (y2 - y1) * ease_out(rp)); cr.stroke(); cr.set_dash([])
        pulse = 1 + 0.08 * math.sin((lt - rt) * 12)
        cr.set_line_width(10)
        for (x, y, r) in [(x1, y1, r1), (x2, y2, r2)]:
            cr.arc(x, y - r * 0.15, r * 1.6 * pulse * ease_back(rp), 0, 2 * math.pi); cr.stroke()
        text(cr, "TWINS!", CX, 320, 80, "#ffffff", outline=8)
        text(cr, "Did you find them?", CX, 1475, 54, "#4ade80", outline=6)


def frame(cr, t):
    bg_gradient(cr, "#14532d", "#052e16")
    snowfall(cr, t, 40, alpha=0.3)
    brand(cr)
    progress_bar(cr, t / DUR)
    if t < LEVELS[0]["start"]:
        p = ease_back(t / 0.5)
        it = (0, 0, 1)
        ornament(cr, CX - 170, 880, 150 * p, it)
        ornament(cr, CX + 170, 880, 150 * p, it)
        text(cr, "FIND THE", CX, 340, 100 * clamp(p), "#ffffff", outline=10)
        text(cr, "TWINS", CX, 470, 150 * clamp(p), "#ffd23f", outline=12)
        text(cr, "Only 2 are identical.", CX, 1200, 58, "#ffffff", outline=6, alpha=clamp(t / 0.5))
        text(cr, "Level 3 is EVIL.", CX, 1290, 58, "#f87171", outline=6, alpha=clamp((t - 0.6) / 0.4))
        return
    for L in LEVELS:
        if L["start"] <= t < L["start"] + SHOW + COUNT + REVEAL + 0.6:
            draw_level(cr, t, L); return
    et = t - (LEVELS[-1]["start"] + SHOW + COUNT + REVEAL + 0.6)
    p = ease_back(et / 0.5)
    for k, it in enumerate([(4, 1, 1), (1, 3, 0), (2, 0, 1)]):
        ornament(cr, CX - 260 + 260 * k, 640, 90 * p, it)
    text(cr, "Happy National Twin Day!", CX, 860, 58, "#ffd23f", outline=7, maxw=860)
    text(cr, "How many did you get?", CX, 970, 64, "#ffffff", outline=8)
    for i in range(4):
        bx = CX - 285 + i * 190
        rrect(cr, bx - 70, 1040, 140, 140, 30)
        cr.set_source_rgba(*hexc(["#f87171", "#fbbf24", "#60a5fa", "#4ade80"][i])); cr.fill()
        text(cr, f"{i}/3", bx, 1110, 52, "#111111")
    text(cr, "Comment your score!", CX, 1270, 62, "#ffd23f", outline=8)
    text(cr, "Tag your twin 👀" if False else "Tag your twin!", CX, 1380, 50, "#ffffff", alpha=clamp(et / 0.8))


def build_audio():
    tr = Track(DUR)
    tr.music(bpm=122, vol=0.09)
    tr.add(0.0, chime_up(0.3))
    for L in LEVELS:
        s = L["start"]
        tr.add(s, whoosh(0.4, 0.3))
        for k in range(6):
            tr.add(s + k * 0.06, pop(0.15))
        for k in range(6):
            tr.add(s + SHOW + k, tick(0.3))
        tr.add(s + SHOW + COUNT, ding(0.4))
    tr.add(LEVELS[-1]["start"] + SHOW + COUNT + REVEAL + 0.6, chime_up(0.3))
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[1])
