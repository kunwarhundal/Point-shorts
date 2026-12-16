"""5 facts about the winter solstice (longest night), countdown 5 -> 1.
All facts checked: southern hemisphere summer solstice same moment; perihelion early January,
axial tilt ~23.4 deg; polar night at North Pole; earliest sunset early Dec / latest sunrise early
Jan at US latitudes; Newgrange (c. 3200 BC) solstice-sunrise alignment, older than Great Pyramid (c. 2560 BC).
usage: python3 solstice_facts.py out.mp4
"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

DUR = 33.0
HOOK = 2.6
FL = 5.4  # seconds per fact
FACTS = [
    ("5", "It's SUMMER in Australia", "The same day is the LONGEST day of the year in the Southern Hemisphere.", "globe"),
    ("4", "Earth is CLOSEST to the Sun in January", "Winter comes from Earth's 23.4° tilt, not from distance.", "tilt"),
    ("3", "At the North Pole, the Sun doesn't rise at all", "It stays below the horizon for months around the solstice.", "pole"),
    ("2", "The earliest sunset is NOT on Dec 21", "In most of the US it's in early December. The latest sunrise is in early January.", "sunset"),
    ("1", "A 5,000-year-old tomb is lined up with it", "At Newgrange in Ireland, solstice sunrise lights up the inner chamber. It's older than the Great Pyramid!", "tomb"),
]
END = HOOK + FL * len(FACTS)


def stars_bg(cr, t, n=70):
    rng = np.random.RandomState(11)
    for i in range(n):
        x, y, r = rng.rand() * W, rng.rand() * H * 0.8, 1 + rng.rand() * 2.5
        a = 0.4 + 0.4 * math.sin(t * 2 + i)
        cr.set_source_rgba(1, 1, 1, a); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()


def moon(cr, x, y, r):
    g = cairo.RadialGradient(x, y, r * 0.5, x, y, r * 2.2)
    g.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.35); g.add_color_stop_rgba(1, 1, 0.97, 0.8, 0)
    cr.set_source(g); cr.arc(x, y, r * 2.2, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#fff7d6")); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    for dx, dy, rr in [(-0.3, -0.2, 0.18), (0.25, 0.1, 0.12), (-0.05, 0.35, 0.1)]:
        cr.set_source_rgba(*hexc("#e8dcae")); cr.arc(x + dx * r, y + dy * r, rr * r, 0, 2 * math.pi); cr.fill()


def sun(cr, x, y, r, t=0):
    cr.save(); cr.translate(x, y); cr.rotate(t * 0.5)
    cr.set_source_rgba(*hexc("#fbbf24"))
    for i in range(12):
        cr.save(); cr.rotate(i * math.pi / 6)
        cr.move_to(r * 1.15, -r * 0.12); cr.line_to(r * 1.5, 0); cr.line_to(r * 1.15, r * 0.12); cr.fill()
        cr.restore()
    cr.restore()
    cr.set_source_rgba(*hexc("#fcd34d")); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()


def earth(cr, x, y, r, tilt=0.0, night_left=True):
    cr.save(); cr.translate(x, y); cr.rotate(tilt)
    cr.set_source_rgba(*hexc("#2563eb")); cr.arc(0, 0, r, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc("#22c55e"))
    for (bx, by, bw, bh) in [(-0.4, -0.35, 0.35, 0.25), (0.15, -0.1, 0.3, 0.4), (-0.25, 0.35, 0.25, 0.2)]:
        cr.save(); cr.translate(bx * r, by * r); cr.scale(bw * r, bh * r); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    # axis
    cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(4); cr.set_dash([10, 8])
    cr.move_to(0, -r * 1.3); cr.line_to(0, r * 1.3); cr.stroke(); cr.set_dash([])
    cr.restore()
    # night half (screen-aligned, sun on the right)
    cr.save(); cr.arc(x, y, r, 0, 2 * math.pi); cr.clip()
    cr.set_source_rgba(0, 0, 0.1, 0.55); cr.rectangle(x - r, y - r, r, 2 * r); cr.fill()
    cr.restore()


def illus(cr, kind, t, p):
    cx, cy = CX, 900
    cr.save()
    cr.translate(cx, cy); cr.scale(p, p); cr.translate(-cx, -cy)
    if kind == "globe":
        sun(cr, cx + 290, cy - 40, 70, t)
        earth(cr, cx - 40, cy, 210, tilt=-0.41)
        text(cr, "WINTER", cx - 40, cy - 120, 40, "#bfdbfe", outline=5)
        text(cr, "SUMMER", cx - 40, cy + 130, 40, "#fde68a", outline=5)
    elif kind == "tilt":
        sun(cr, cx - 240, cy, 95, t)
        ang = t * 0.6
        ex, ey = cx + 230, cy + 40 * math.sin(ang)
        earth(cr, ex, ey, 110, tilt=0.41)
        text(cr, "23.4°", ex, ey - 170, 54, "#ffd23f", outline=6)
        cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(3); cr.set_dash([6, 10])
        cr.save(); cr.translate(cx, cy); cr.scale(1, 0.28); cr.arc(0, 0, 300, 0, 2 * math.pi); cr.restore(); cr.stroke(); cr.set_dash([])
    elif kind == "pole":
        for i in range(3):
            cr.set_source_rgba(*hexc(["#34d399", "#22d3ee", "#a78bfa"][i], 0.35))
            cr.set_line_width(36)
            for k in range(30):
                x = cx - 380 + k * 26
                y = cy - 200 + i * 50 + 30 * math.sin(k * 0.4 + t * 1.5 + i)
                (cr.move_to if k == 0 else cr.line_to)(x, y)
            cr.stroke()
        cr.set_source_rgba(*hexc("#e0f2fe")); cr.rectangle(cx - 420, cy + 90, 840, 220); cr.fill()
        # flag pole
        cr.set_source_rgba(*hexc("#94a3b8")); cr.rectangle(cx - 4, cy - 40, 8, 140); cr.fill()
        cr.set_source_rgba(*hexc("#ef4444")); cr.move_to(cx + 4, cy - 40); cr.line_to(cx + 80, cy - 15); cr.line_to(cx + 4, cy + 10); cr.fill()
        text(cr, "N", cx + 34, cy - 15, 30, "#ffffff")
        moon(cr, cx + 270, cy - 40, 45)
        snowflake(cr, cx - 280, cy + 180, 40, "#93c5fd")
    elif kind == "sunset":
        g = cairo.LinearGradient(0, cy - 300, 0, cy + 200)
        g.add_color_stop_rgba(0, *hexc("#7c3aed")); g.add_color_stop_rgba(1, *hexc("#f97316"))
        rrect(cr, cx - 400, cy - 300, 800, 520, 40); cr.set_source(g); cr.fill()
        sy = cy + 60 + 70 * (0.5 + 0.5 * math.sin(t * 1.2))
        cr.save(); rrect(cr, cx - 400, cy - 300, 800, 400, 40); cr.clip()
        sun(cr, cx, sy, 80, t); cr.restore()
        cr.set_source_rgba(*hexc("#1e1b4b")); cr.rectangle(cx - 400, cy + 100, 800, 120); cr.fill()
        for i, (lab, c) in enumerate([("EARLY DEC", "#fde68a"), ("DEC 21", "#ffffff"), ("EARLY JAN", "#bfdbfe")]):
            text(cr, lab, cx - 260 + i * 260, cy + 160, 34, c)
    elif kind == "tomb":
        g = cairo.LinearGradient(0, cy - 300, 0, cy + 200)
        g.add_color_stop_rgba(0, *hexc("#fb923c")); g.add_color_stop_rgba(1, *hexc("#fde68a"))
        rrect(cr, cx - 400, cy - 300, 800, 520, 40); cr.set_source(g); cr.fill()
        sun(cr, cx - 280, cy + 40, 60, t)
        # mound
        cr.save(); rrect(cr, cx - 400, cy - 300, 800, 520, 40); cr.clip()
        cr.set_source_rgba(*hexc("#4d7c0f")); cr.save(); cr.translate(cx + 80, cy + 220); cr.scale(380, 200); cr.arc(0, 0, 1, math.pi, 2 * math.pi); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc("#e5e7eb")); cr.rectangle(cx - 300, cy + 140, 760, 30); cr.fill()
        cr.set_source_rgba(*hexc("#1f2937")); cr.rectangle(cx - 300 + 140, cy + 80, 40, 60); cr.fill()
        # beam
        beam = 0.5 + 0.5 * math.sin(t * 3)
        cr.set_source_rgba(1, 0.95, 0.6, 0.5 + 0.4 * beam)
        cr.move_to(cx - 280, cy + 40); cr.line_to(cx - 150, cy + 95); cr.line_to(cx + 120, cy + 120)
        cr.line_to(cx + 120, cy + 130); cr.line_to(cx - 150, cy + 115); cr.close_path(); cr.fill()
        cr.restore()
        text(cr, "3200 BC", cx + 120, cy - 200, 58, "#7c2d12")
    cr.restore()


def frame(cr, t):
    bg_gradient(cr, "#020617", "#1e1b4b")
    stars_bg(cr, t)
    brand(cr)
    progress_bar(cr, t / DUR, "#a78bfa")
    if t < HOOK:
        p = ease_back(t / 0.5)
        moon(cr, CX, 860, 170 * clamp(p, 0, 1.1))
        text(cr, "DEC 21 =", CX, 260, 80 * clamp(p), "#c4b5fd", outline=8)
        text(cr, "LONGEST NIGHT", CX, 370, 100 * clamp(p), "#ffffff", outline=10, maxw=860)
        text(cr, "of the year", CX, 470, 60 * clamp(p), "#ffffff", outline=6)
        text(cr, "5 facts you didn't know", CX, 1300, 62, "#ffd23f", outline=8, alpha=clamp((t - 0.4) / 0.4))
        return
    if t < END:
        i = int((t - HOOK) // FL)
        lt = t - HOOK - i * FL
        num, head, sub, kind = FACTS[i]
        p = ease_back(lt / 0.4)
        out = clamp((lt - (FL - 0.25)) / 0.25)
        a = 1 - out
        # number badge
        cr.set_source_rgba(*hexc("#7c3aed", a)); cr.arc(CX, 230, 75 * p, 0, 2 * math.pi); cr.fill()
        text(cr, num, CX, 232, 100 * clamp(p), "#ffffff", alpha=a)
        cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        text_block(cr, head, CX, 440, 66, "#ffd23f", maxw=840, outline=8, alpha=a * clamp(lt / 0.3))
        illus(cr, kind, t, clamp(p, 0, 1.05) * (1 - 0.2 * out))
        text_block(cr, sub, CX, 1330, 46, "#ffffff", maxw=840, outline=6, alpha=a * clamp((lt - 0.6) / 0.4))
        return
    et = t - END
    p = ease_back(et / 0.5)
    moon(cr, CX, 620, 120 * clamp(p, 0, 1.1))
    text(cr, "Which fact surprised you?", CX, 900, 62, "#ffffff", outline=8, maxw=860)
    for i in range(5):
        bx = CX - 320 + i * 160
        cr.set_source_rgba(*hexc("#7c3aed")); cr.arc(bx, 1040, 60 * clamp(p), 0, 2 * math.pi); cr.fill()
        text(cr, str(5 - i), bx, 1042, 64 * clamp(p), "#ffffff")
    text(cr, "Comment the number!", CX, 1190, 60, "#ffd23f", outline=8)
    text(cr, "Follow for more 5-fact countdowns", CX, 1320, 44, "#ffffff", alpha=clamp(et / 0.8))


def build_audio():
    tr = Track(DUR)
    # calm, wintry: slower, no kick, bells
    tr.music(bpm=96, vol=0.09, drums=False, chords=[[220.0, 261.63, 329.63], [174.61, 220.0, 261.63],
                                                     [261.63, 329.63, 392.0], [196.0, 246.94, 293.66]])
    tr.add(0, chime_up(0.3))
    for i in range(len(FACTS)):
        s = HOOK + i * FL
        tr.add(s, whoosh(0.4, 0.3))
        tr.add(s + 0.1, bell(784 if i < 4 else 1046.5, 1.0, 0.3))
    tr.add(END, chime_up(0.3))
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[1])
