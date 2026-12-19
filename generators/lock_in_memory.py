"""LOCK-IN TEST #1: candy memory test (Hard Candy Day Dec 19 + "locked in" trend).
3 levels: L1 what's missing (4, gap kept), L2 what's missing (6 shown -> 5 shuffled),
L3 which one changed colour (9). Look: deep teal candy-shop, cream type (Montserrat),
striped awning, padlock icon. usage: python3 lock_in_memory.py OUTDIR [still t...]"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pointlib as P
from pointlib import W, H, clamp, ease_out, ease_back, hexc, rrect
import cairocffi as cairo

P.FONT = "Montserrat"
CREAM, PINK, TEAL, DEEP, GOLD = "#fff4e0", "#ff6fa8", "#0f4c55", "#08323a", "#ffd166"
CX = 500

# ------------------------------------------------------------- candies (drawn at size s ~ 1)
def c_peppermint(cr, s, col=None):
    r = 70 * s
    cr.arc(0, 0, r, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill()
    for i in range(8):
        a = i * math.pi / 4
        cr.move_to(0, 0); cr.arc(0, 0, r, a, a + math.pi / 8); cr.close_path()
        cr.set_source_rgba(*hexc(col or "#e8213a")); cr.fill()
    cr.arc(0, 0, r, 0, 2 * math.pi); cr.set_line_width(5 * s); cr.set_source_rgba(0, 0, 0, 0.25); cr.stroke()


def c_cane(cr, s, col=None):
    cr.save(); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    def path():
        cr.new_path(); cr.move_to(15 * s, 80 * s); cr.line_to(15 * s, -30 * s)
        cr.arc_negative(-15 * s, -30 * s, 30 * s, 0, math.pi)
    path(); cr.set_line_width(30 * s); cr.set_source_rgb(1, 1, 1); cr.stroke()
    path(); cr.set_line_width(30 * s); cr.set_source_rgba(*hexc(col or "#e8213a"))
    cr.set_dash([12 * s, 14 * s]); cr.stroke(); cr.restore()


def c_lolli(cr, s, col=None):
    cr.set_source_rgb(0.95, 0.92, 0.85); cr.rectangle(-6 * s, 20 * s, 12 * s, 85 * s); cr.fill()
    r = 55 * s
    cr.arc(0, -15 * s, r, 0, 2 * math.pi); cr.set_source_rgba(*hexc(col or "#8e5cff")); cr.fill()
    cr.set_line_width(10 * s); cr.set_source_rgba(1, 1, 1, 0.9)
    cr.new_path()
    for k in range(200):
        a = k * 0.12; rr = r * k / 200
        cr.line_to(rr * math.cos(a), -15 * s + rr * math.sin(a))
    cr.stroke()


def c_gumdrop(cr, s, col=None):
    cr.new_path(); cr.move_to(-62 * s, 50 * s)
    cr.curve_to(-62 * s, -70 * s, 62 * s, -70 * s, 62 * s, 50 * s); cr.close_path()
    cr.set_source_rgba(*hexc(col or "#2ecc71")); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.75)
    for (x, y) in [(-30, 0), (5, -25), (30, 10), (-10, 25), (20, 35), (-38, 32), (0, 5), (38, -8)]:
        cr.rectangle(x * s, y * s, 6 * s, 6 * s); cr.fill()


def c_wrapped(cr, s, col=None):
    c = hexc(col or "#ff8c1a")
    for sg in (-1, 1):
        cr.new_path(); cr.move_to(sg * 40 * s, 0); cr.line_to(sg * 85 * s, -32 * s); cr.line_to(sg * 78 * s, 0)
        cr.line_to(sg * 85 * s, 32 * s); cr.close_path(); cr.set_source_rgba(*c); cr.fill()
    cr.save(); cr.scale(1, 0.78); cr.arc(0, 0, 50 * s, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*c); cr.fill()
    cr.save(); cr.scale(1, 0.78); cr.arc(-14 * s, -16 * s, 14 * s, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.5); cr.fill()


def c_corn(cr, s, col=None):
    pts = [(0, -80), (55, 60), (-55, 60)]
    bands = [("#fff7e6", 0, 0.38), ("#ff9f1c", 0.38, 0.72), (col or "#ffd23f", 0.72, 1.0)]
    for colr, a, b in bands:
        def lerp(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        l1, l2 = lerp(pts[0], pts[2], a), lerp(pts[0], pts[1], a)
        l3, l4 = lerp(pts[0], pts[1], b), lerp(pts[0], pts[2], b)
        cr.new_path()
        for i, p in enumerate([l1, l2, l3, l4]):
            (cr.move_to if i == 0 else cr.line_to)(p[0] * s, p[1] * s)
        cr.close_path(); cr.set_source_rgba(*hexc(colr)); cr.fill()


def c_heart(cr, s, col=None):
    cr.new_path(); cr.move_to(0, 60 * s)
    cr.curve_to(-90 * s, 0, -55 * s, -75 * s, 0, -35 * s)
    cr.curve_to(55 * s, -75 * s, 90 * s, 0, 0, 60 * s); cr.close_path()
    cr.set_source_rgba(*hexc(col or "#ff5fa2")); cr.fill_preserve()
    cr.set_line_width(5 * s); cr.set_source_rgba(1, 1, 1, 0.35); cr.stroke()


def c_bean(cr, s, col=None):
    cr.save(); cr.rotate(-0.4)
    cr.new_path(); cr.move_to(-70 * s, 0)
    cr.curve_to(-70 * s, -55 * s, 70 * s, -55 * s, 70 * s, 0)
    cr.curve_to(70 * s, 38 * s, 20 * s, 30 * s, 0, 18 * s)
    cr.curve_to(-20 * s, 30 * s, -70 * s, 38 * s, -70 * s, 0); cr.close_path()
    cr.set_source_rgba(*hexc(col or "#9b4dff")); cr.fill()
    cr.arc(-25 * s, -18 * s, 10 * s, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.45); cr.fill()
    cr.restore()


def c_rock(cr, s, col=None):
    cr.set_source_rgb(0.75, 0.55, 0.35); cr.rectangle(-5 * s, -95 * s, 10 * s, 190 * s); cr.fill()
    c = hexc(col or "#3fa9ff")
    import random
    rng = random.Random(5)
    for k in range(22):
        y = -70 + k * 7; x = rng.uniform(-30, 30); r = rng.uniform(14, 24)
        cr.save(); cr.translate(x * s, y * s); cr.rotate(rng.uniform(0, 3))
        cr.rectangle(-r * s / 2, -r * s / 2, r * s, r * s)
        cr.set_source_rgba(c[0], c[1], c[2], 0.85); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.3); cr.set_line_width(2 * s); cr.stroke(); cr.restore()


CANDY = {
    "PEPPERMINT": c_peppermint, "CANDY CANE": c_cane, "LOLLIPOP": c_lolli, "GUMDROP": c_gumdrop,
    "WRAPPED CANDY": c_wrapped, "CANDY CORN": c_corn, "HEART CANDY": c_heart, "JELLY BEAN": c_bean,
    "ROCK CANDY": c_rock,
}

# ------------------------------------------------------------- level script
def grid_pos(n):
    if n == 4:
        return [(CX + dx, 860 + dy) for dy in (-190, 190) for dx in (-190, 190)]
    if n in (5, 6):
        return [(CX + dx, 860 + dy) for dy in (-190, 190) for dx in (-280, 0, 280)][:n]
    return [(CX + dx, 860 + dy) for dy in (-280, 0, 280) for dx in (-280, 0, 280)]


LEVELS = [
    dict(name="LEVEL 1", items=["PEPPERMINT", "LOLLIPOP", "GUMDROP", "CANDY CORN"], kind="missing",
         answer="LOLLIPOP", test=["PEPPERMINT", None, "GUMDROP", "CANDY CORN"], q="WHAT'S MISSING?"),
    dict(name="LEVEL 2", items=["CANDY CANE", "WRAPPED CANDY", "HEART CANDY", "JELLY BEAN", "PEPPERMINT", "ROCK CANDY"],
         kind="missing", answer="HEART CANDY",
         test=["JELLY BEAN", "ROCK CANDY", "CANDY CANE", "PEPPERMINT", "WRAPPED CANDY"], q="WHAT'S MISSING?"),
    dict(name="LEVEL 3", items=["GUMDROP", "CANDY CORN", "JELLY BEAN", "ROCK CANDY", "PEPPERMINT", "WRAPPED CANDY",
                                "LOLLIPOP", "HEART CANDY", "CANDY CANE"], kind="changed", answer="WRAPPED CANDY",
         changed_col="#ffe14d", q="WHICH ONE CHANGED?"),
]
# sanity checks on the puzzle data
assert set(LEVELS[0]["items"]) - set(x for x in LEVELS[0]["test"] if x) == {"LOLLIPOP"}
assert set(LEVELS[1]["items"]) - set(LEVELS[1]["test"]) == {"HEART CANDY"} and len(LEVELS[1]["test"]) == 5
assert len(set(LEVELS[2]["items"])) == 9

T0 = 0.0
SHOW, COVER, TEST, REVEAL = 3.2, 0.5, 3.4, 1.6
LV = SHOW + COVER + TEST + REVEAL
STARTS = [0.6 + i * (LV + 0.5) for i in range(3)]
END_T = STARTS[-1] + LV
DUR = END_T + 3.6


def bg(cr, t):
    cr.set_source_rgba(*hexc(TEAL)); cr.paint()
    g = cairo.RadialGradient(CX, 860, 100, CX, 860, 1100)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.08); g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    cr.set_source(g); cr.paint()
    # striped awning top
    for i in range(14):
        cr.rectangle(i * 80, 0, 40, 60); cr.set_source_rgba(*hexc(PINK)); cr.fill()
        cr.rectangle(i * 80 + 40, 0, 40, 60); cr.set_source_rgba(*hexc(CREAM)); cr.fill()
    for i in range(27):
        cr.arc(i * 40 + 20, 60, 20, 0, math.pi); cr.set_source_rgba(*hexc(PINK if i % 2 == 0 else CREAM)); cr.fill()
    # shelf panel
    rrect(cr, 70, 470, 860, 790, 40); cr.set_source_rgba(*hexc(DEEP, 0.85)); cr.fill()


def padlock(cr, x, y, s, locked=True, col=GOLD):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_line_width(12); cr.set_source_rgba(*hexc(col))
    cr.new_path()
    off = 0 if locked else -18
    cr.arc(0, -20 + off, 24, math.pi, 0); cr.line_to(24, -8 + off if locked else -20 + off)
    cr.move_to(-24, -20 + off); cr.line_to(-24, -6 + off * 0)
    cr.stroke()
    rrect(cr, -36, -10, 72, 56, 10); cr.fill()
    cr.arc(0, 12, 7, 0, 2 * math.pi); cr.set_source_rgba(*hexc(DEEP)); cr.fill()
    cr.restore()


def draw_candy(cr, name, x, y, s, col=None, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    if alpha < 1:
        cr.push_group()
    CANDY[name](cr, 1.0, col)
    if alpha < 1:
        cr.pop_group_to_source(); cr.paint_with_alpha(alpha)
    cr.restore()


def card(cr, x, y, w, h, a=1.0):
    rrect(cr, x - w / 2, y - h / 2, w, h, 28); cr.set_source_rgba(1, 1, 1, 0.07 * a); cr.fill()


def score_dots(cr, t):
    for i in range(3):
        x = 790 + i * 44; on = t > STARTS[i]
        cr.arc(x, 150, 14, 0, 2 * math.pi)
        cr.set_source_rgba(*hexc(GOLD if on else CREAM, 1 if on else 0.3)); cr.fill()


def frame(cr, t):
    bg(cr, t)
    padlock(cr, 110, 150, 0.9)
    P.text(cr, "LOCK-IN TEST #1", 165, 150, 40, CREAM, align="left")
    score_dots(cr, t)
    li = max([i for i in range(3) if t >= STARTS[i] - 0.6] or [0])
    L = LEVELS[li]; u = t - STARTS[li]
    n = len(L["items"]); pos = grid_pos(n)
    sc = 1.25 if n == 4 else (1.05 if n == 6 else 0.92)
    cw = 330 if n == 4 else (250 if n <= 6 else 250)
    if t > END_T:
        end_screen(cr, t - END_T); return
    # level header
    hp = ease_back(clamp((u + 0.6) / 0.35))
    cr.save(); cr.translate(CX, 300); cr.scale(hp, hp)
    if u < SHOW:
        P.text(cr, f"{L['name']}: MEMORIZE!", 0, 0, 72, CREAM, outline=0)
    elif u < SHOW + COVER + TEST + REVEAL:
        P.text(cr, L["q"], 0, 0, 78, GOLD)
    cr.restore()
    if li == 2 and u < SHOW:
        P.text(cr, "99% fail this one", CX, 385, 40, PINK, bold=False)
    elif li == 0 and u < SHOW:
        P.text(cr, "Hard Candy Day memory test", CX, 385, 40, PINK, bold=False)
    if u < 0:
        return
    if u < SHOW:
        # show phase with timer bar
        for k, nm in enumerate(L["items"]):
            x, y = pos[k]; app = ease_back(clamp((u - k * 0.06) / 0.3))
            card(cr, x, y, cw - 20, cw - 20 if n != 9 else 250)
            draw_candy(cr, nm, x, y, sc * app)
        frac = 1 - u / SHOW
        rrect(cr, 120, 1320, 760, 26, 13); cr.set_source_rgba(1, 1, 1, 0.15); cr.fill()
        rrect(cr, 120, 1320, max(26, 760 * frac), 26, 13); cr.set_source_rgba(*hexc(PINK)); cr.fill()
        P.text(cr, f"{math.ceil(SHOW - u)}", CX, 1420, 70, CREAM)
    elif u < SHOW + COVER:
        # cards flip shut
        v = (u - SHOW) / COVER
        for k in range(n):
            x, y = pos[k]; sx = abs(math.cos(v * math.pi))
            cr.save(); cr.translate(x, y); cr.scale(max(0.02, sx), 1)
            if v < 0.5:
                draw_candy(cr, L["items"][k], 0, 0, sc)
            else:
                rrect(cr, -(cw - 30) / 2, -(cw - 30) / 2, cw - 30, cw - 30, 26); cr.set_source_rgba(*hexc(PINK)); cr.fill()
                P.text(cr, "?", 0, 0, 120, CREAM)
            cr.restore()
        P.text(cr, "LOCK IN...", CX, 1420, 60, CREAM)
    else:
        w = u - SHOW - COVER
        test_items = L.get("test")
        if L["kind"] == "missing":
            tpos = grid_pos(len(test_items))
            for k, nm in enumerate(test_items):
                x, y = tpos[k]
                card(cr, x, y, cw - 20, cw - 20 if n != 9 else 250)
                if nm is None:
                    cr.save(); cr.set_dash([16, 12]); cr.set_line_width(5)
                    rrect(cr, x - (cw - 50) / 2, y - (cw - 50) / 2, cw - 50, cw - 50, 24)
                    cr.set_source_rgba(*hexc(CREAM, 0.6)); cr.stroke(); cr.restore()
                    if w < TEST:
                        P.text(cr, "?", x, y, 120, CREAM, alpha=0.8)
                else:
                    draw_candy(cr, nm, x, y, sc * ease_back(clamp(w / 0.25)))
        else:
            for k, nm in enumerate(L["items"]):
                x, y = pos[k]
                card(cr, x, y, cw - 20, 250)
                col = L["changed_col"] if nm == L["answer"] else None
                draw_candy(cr, nm, x, y, sc * ease_back(clamp(w / 0.25)), col)
        if w < TEST:
            P.countdown_ring(cr, CX, 1420, 62, 1 - w / TEST, math.ceil(TEST - w), PINK)
        else:
            r = w - TEST
            # reveal
            if L["kind"] == "missing":
                ans_xy = None
                if test_items.count(None):
                    ans_xy = grid_pos(len(test_items))[test_items.index(None)]
                if ans_xy is None:
                    # shuffled level: answer pops in big above the grid centre
                    ans_xy = (CX, 860)
                    cr.set_source_rgba(*hexc(DEEP, 0.75 * clamp(r / 0.2))); rrect(cr, 70, 470, 860, 790, 40); cr.fill()
                x, y = ans_xy
                gl = cairo.RadialGradient(x, y, 10, x, y, 190)
                gl.add_color_stop_rgba(0, 1, 0.82, 0.4, 0.55); gl.add_color_stop_rgba(1, 1, 0.82, 0.4, 0)
                cr.set_source(gl); cr.arc(x, y, 190, 0, 2 * math.pi); cr.fill()
                draw_candy(cr, L["answer"], x, y, (sc if ans_xy != (CX, 860) else 1.3) * ease_back(clamp(r / 0.3)))
            else:
                x, y = pos[L["items"].index(L["answer"])]
                cr.set_line_width(10); cr.set_source_rgba(*hexc(GOLD))
                cr.arc(x, y, 120 * ease_back(clamp(r / 0.3)), 0, 2 * math.pi); cr.stroke()
                # show the original colour next to it
                P.text(cr, "was ORANGE", x, y + 150, 34, GOLD)
            rrect(cr, 140, 1365, 720, 110, 55); cr.set_source_rgba(*hexc(GOLD)); cr.fill()
            P.text(cr, L["answer"] + "!", CX, 1420, 64, DEEP, maxw=660)


def end_screen(cr, u):
    a = clamp(u / 0.3)
    padlock(cr, CX, 640, 2.6 * ease_back(clamp(u / 0.4)))
    P.text(cr, "WHAT'S YOUR SCORE?", CX, 860, 76, CREAM, alpha=a)
    for i, s in enumerate(["0/3", "1/3", "2/3", "3/3"]):
        x = 200 + i * 200
        app = ease_back(clamp((u - 0.2 - i * 0.12) / 0.3))
        cr.save(); cr.translate(x, 1000); cr.scale(app, app)
        rrect(cr, -80, -50, 160, 100, 26); cr.set_source_rgba(*hexc(PINK if i < 3 else GOLD)); cr.fill()
        P.text(cr, s, 0, 0, 52, DEEP); cr.restore()
    P.text(cr, "Comment it below", CX, 1120, 46, CREAM, bold=False, alpha=a)
    if u > 0.9:
        b = clamp((u - 0.9) / 0.3)
        rrect(cr, 120, 1250, 760, 130, 65); cr.set_source_rgba(*hexc(CREAM, b)); cr.fill()
        P.text(cr, "FOLLOW FOR DAILY LOCK-IN TESTS", CX, 1315, 44, DEEP, alpha=b, maxw=700)


def track():
    tr = P.Track(DUR)
    chords = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [293.66, 349.23, 440.0], [196.0, 246.94, 293.66]]
    tr.music(bpm=124, chords=chords, start=0, end=END_T, vol=0.06, drums=True, bells=False)
    tr.add(0, P.whoosh(0.5, 0.25))
    for i, s in enumerate(STARTS):
        n = len(LEVELS[i]["items"])
        tr.add(s - 0.4, P.whoosh(0.4, 0.2))
        for k in range(n):
            tr.add(s + k * 0.06, P.pop(0.18))
        for k in range(3):
            tr.add(s + SHOW - 3 + k + 0.2, P.tick(0.2))
        for k in range(n):
            tr.add(s + SHOW + COVER / 2 + k * 0.015, P.noise(0.05, 0.12, 0.02))
        tr.add(s + SHOW + COVER, P.bell(659.25, 0.6, 0.15))
        for k in range(3):
            tr.add(s + SHOW + COVER + k * (TEST / 3), P.tick(0.3))
        rt = s + SHOW + COVER + TEST
        tr.add(rt, P.ding(0.35)); tr.add(rt, P.chime_up(0.2)); tr.add(rt, P.kick(0.5))
    tr.add(END_T, P.whoosh(0.5, 0.25)); tr.add(END_T + 0.1, P.bell(523.25, 1.5, 0.2))
    for i in range(4):
        tr.add(END_T + 0.2 + i * 0.12, P.pop(0.2))
    tr.music(bpm=124, chords=[[261.63, 329.63, 392.0], [349.23, 440.0, 523.25]], start=END_T, end=DUR, vol=0.05, drums=False, bells=True)
    return tr


if __name__ == "__main__":
    out = sys.argv[1]
    print("dur", round(DUR, 2), "starts", [round(s, 2) for s in STARTS])
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        for tt in sys.argv[3:]:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); frame(cairo.Context(s), float(tt))
            s.write_to_png(os.path.join(out, f"li_{tt}.png"))
    else:
        P.render(frame, DUR, track(), os.path.join(out, "lock-in-memory.mp4"))
