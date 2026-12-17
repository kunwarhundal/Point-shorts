"""Pick a gift: 2 rounds of 3 wrapped boxes. Viewer picks a number, boxes open one by one.
Christmas gift season / Christmas Eve countdown. usage: python3 pick_a_gift.py out.mp4
"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

HOOK = 1.5
PICK = 3.0
OPEN = 1.7
HEAD = 0.6
ROUND = HEAD + PICK + 3 * OPEN + 0.3
R_STARTS = [HOOK, HOOK + ROUND]
END = HOOK + 2 * ROUND
DUR = END + 3.6
XS = [220, 500, 780]
BY = 900   # box centre y
ROUNDS = [
    dict(boxes=[("#ef4444", "#facc15"), ("#2563eb", "#f8fafc"), ("#16a34a", "#ef4444")],
         items=[("sock", "ONE SOCK", "Just one sock. Where's the other?!", "#fbbf24"),
                ("snow", "SNOW DAY", "A surprise snow day! WINNER", "#4ade80"),
                ("coal", "COAL", "A lump of coal... oops", "#f87171")]),
    dict(boxes=[("#a855f7", "#facc15"), ("#f97316", "#1e3a8a"), ("#0ea5e9", "#f8fafc")],
         items=[("crown", "CROWN", "A golden crown! Royalty!", "#4ade80"),
                ("cactus", "CACTUS", "A cactus. Do NOT hug it", "#f87171"),
                ("cookie", "COOKIE", "A cookie as big as your face!", "#fbbf24")]),
]


def gift(cr, x, y, s, col, rib, lid_dy=0.0, lid_rot=0.0, shake=0.0, alpha=1.0, lid_dx=0.0, lid=True):
    cr.save(); cr.translate(x + shake, y); cr.scale(s / 200, s / 200)
    # body
    cr.set_source_rgba(0, 0, 0, 0.3 * alpha); rrect(cr, -86, -50, 180, 160, 14); cr.fill()
    cr.set_source_rgba(*hexc(col, alpha)); rrect(cr, -90, -56, 180, 160, 14); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12 * alpha); cr.rectangle(-90, -56, 180, 30); cr.fill()
    cr.set_source_rgba(*hexc(rib, alpha)); cr.rectangle(-14, -56, 28, 160); cr.fill()
    # lid
    if not lid:
        cr.restore(); return
    cr.save(); cr.translate(lid_dx, -66 + lid_dy); cr.rotate(lid_rot)
    cr.set_source_rgba(*hexc(col, alpha)); rrect(cr, -102, -24, 204, 46, 12); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.18 * alpha); rrect(cr, -96, -20, 192, 12, 6); cr.fill()
    cr.set_source_rgba(*hexc(rib, alpha)); cr.rectangle(-14, -24, 28, 46); cr.fill()
    # bow
    for sgn in (-1, 1):
        cr.save(); cr.translate(sgn * 26, -38); cr.scale(1.0, 0.62)
        cr.arc(0, 0, 30, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*hexc(rib, alpha)); cr.fill()
    cr.arc(0, -32, 13, 0, 2 * math.pi); cr.set_source_rgba(*hexc(rib, alpha)); cr.fill()
    cr.restore()
    cr.restore()


def item(cr, kind, x, y, s, alpha=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s / 100, s / 100)
    A = alpha
    if kind == "sock":
        cr.new_path(); cr.move_to(-18, -50); cr.line_to(18, -50); cr.line_to(18, 14)
        cr.curve_to(18, 30, 30, 34, 42, 36); cr.curve_to(56, 40, 54, 62, 36, 62)
        cr.line_to(-6, 62); cr.curve_to(-22, 62, -18, 40, -18, 26); cr.close_path()
        cr.set_source_rgba(*hexc("#ef4444", A)); cr.fill()
        cr.set_source_rgba(*hexc("#f8fafc", A)); cr.rectangle(-20, -54, 40, 18); cr.fill()
        for yy in (-18, 2):
            cr.rectangle(-18, yy, 36, 7); cr.fill()
        cr.arc(40, 50, 11, 0, 2 * math.pi); cr.fill()
    elif kind == "snow":
        cr.set_source_rgba(*hexc("#bae6fd", 0.35 * A)); cr.arc(0, 0, 58, 0, 2 * math.pi); cr.fill()
        snowflake(cr, 0, 0, 50, "#ffffff", A, 7)
    elif kind == "coal":
        cr.new_path()
        pts = [(-44, 10), (-30, -26), (-4, -38), (28, -30), (46, -4), (38, 28), (6, 40), (-28, 34)]
        for i, (px, py) in enumerate(pts):
            (cr.move_to if i == 0 else cr.line_to)(px, py)
        cr.close_path(); cr.set_source_rgba(*hexc("#27272a", A)); cr.fill_preserve()
        cr.set_source_rgba(*hexc("#52525b", A)); cr.set_line_width(4); cr.stroke()
        cr.set_source_rgba(1, 1, 1, 0.25 * A); cr.move_to(-20, -18); cr.line_to(0, -26); cr.line_to(-8, -8); cr.close_path(); cr.fill()
    elif kind == "crown":
        cr.new_path(); cr.move_to(-50, 30); cr.line_to(-56, -28); cr.line_to(-26, 0); cr.line_to(0, -42)
        cr.line_to(26, 0); cr.line_to(56, -28); cr.line_to(50, 30); cr.close_path()
        cr.set_source_rgba(*hexc("#facc15", A)); cr.fill_preserve()
        cr.set_source_rgba(*hexc("#b45309", A)); cr.set_line_width(4); cr.stroke()
        for (gx, gc) in [(-28, "#ef4444"), (0, "#3b82f6"), (28, "#22c55e")]:
            cr.arc(gx, 16, 7, 0, 2 * math.pi); cr.set_source_rgba(*hexc(gc, A)); cr.fill()
    elif kind == "cactus":
        cr.set_source_rgba(*hexc("#b45309", A)); rrect(cr, -30, 30, 60, 30, 6); cr.fill()
        cr.set_source_rgba(*hexc("#16a34a", A))
        rrect(cr, -14, -54, 28, 88, 14); cr.fill()
        rrect(cr, -44, -20, 18, 40, 9); cr.fill(); rrect(cr, -44, 6, 34, 14, 7); cr.fill()
        rrect(cr, 26, -36, 18, 40, 9); cr.fill(); rrect(cr, 10, -10, 34, 14, 7); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.8 * A); cr.set_line_width(2)
        for (px, py) in [(-8, -40), (8, -24), (-8, -6), (8, 12), (-36, -10), (34, -26)]:
            cr.move_to(px, py); cr.line_to(px + (5 if px > 0 else -5), py - 4); cr.stroke()
    elif kind == "cookie":
        cr.arc(0, 0, 54, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#d97706", A)); cr.fill()
        cr.arc(0, 0, 48, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#f59e0b", A)); cr.fill()
        for (cx_, cy_) in [(-20, -18), (14, -26), (24, 8), (-6, 4), (-24, 22), (8, 30), (30, -6)]:
            cr.arc(cx_, cy_, 6, 0, 2 * math.pi); cr.set_source_rgba(*hexc("#3f1d0b", A)); cr.fill()
    cr.restore()


def draw_round(cr, t, k):
    R = ROUNDS[k]
    lt = t - R_STARTS[k]
    hp = ease_out(lt / 0.35)
    rrect(cr, CX - 230, 190 - 50 * (1 - hp), 460, 92, 46); cr.set_source_rgba(0, 0, 0, 0.4); cr.fill()
    text(cr, f"ROUND {k + 1}/2", CX, 236 - 50 * (1 - hp), 54, "#ffffff")
    open_t0 = HEAD + PICK
    for i in range(3):
        col, rib = R["boxes"][i]
        appear = ease_back((lt - i * 0.1) / 0.35)
        ot = lt - (open_t0 + i * OPEN)
        shake = 0
        lid_dy, lid_rot, lid_dx = 0, 0, 0
        if -0.45 < ot < 0:
            shake = 10 * math.sin(ot * 70)
        if ot >= 0:
            q = clamp(ot / 0.45)
            sg = (-1 if i == 0 else 1)
            lid_dy = -260 * ease_out(q) - 900 * max(0, ot - 0.45)
            lid_dx = sg * 700 * max(0, ot - 0.25)
            lid_rot = sg * (1.2 * q + 4 * max(0, ot - 0.45))
        bob = 8 * math.sin(t * 4 + i) if lt < open_t0 else 0
        if ot >= 0:
            # item rises out
            ip = ease_back(clamp((ot - 0.15) / 0.45))
            item(cr, R["items"][i][0], XS[i], BY - 40 - 230 * ip, 170 * clamp(ip, 0, 1.15))
        gift(cr, XS[i], BY + bob, 230 * appear, col, rib, lid_dy, lid_rot, shake, lid_dx=lid_dx, lid=ot < 1.0)
        # number badge
        cr.arc(XS[i], BY + 190, 44 * appear, 0, 2 * math.pi)
        cr.set_source_rgba(1, 1, 1, 0.95); cr.fill()
        text(cr, str(i + 1), XS[i], BY + 192, 56 * appear, "#111111")
        if ot >= 0.4:
            lp = ease_back((ot - 0.4) / 0.3)
            text(cr, R["items"][i][1], XS[i], BY + 285, 40 * clamp(lp), R["items"][i][3], outline=6, maxw=250)
    if lt < open_t0:
        text(cr, "PICK A GIFT!", CX, 380, 96, "#ffd23f", outline=10)
        text(cr, "Remember your number", CX, 480, 50, "#ffffff", outline=6)
        if lt > HEAD:
            ct = lt - HEAD
            countdown_ring(cr, CX, 1390, 62, 1 - ct / PICK, max(1, 3 - int(ct)))
    else:
        i = min(2, int((lt - open_t0) / OPEN))
        ot = lt - (open_t0 + i * OPEN)
        text(cr, f"BOX {i + 1}...", CX, 400, 84, "#ffffff", outline=10)
        if ot > 0.45:
            text_block(cr, R["items"][i][2], CX, 1400, 54, R["items"][i][3], maxw=820,
                       outline=7, alpha=clamp((ot - 0.45) / 0.2))


def frame(cr, t):
    bg_gradient(cr, "#7f1d1d", "#2a0a0a")
    snowfall(cr, t, 45, alpha=0.32)
    # string lights across top
    for i in range(12):
        x = 40 + i * 90; y = 120 + 22 * math.sin(i * 0.9)
        if x < 230:
            continue
        on = (int(t * 4) + i) % 3 != 0
        cr.arc(x, y + 40, 11, 0, 2 * math.pi)
        cr.set_source_rgba(*hexc(["#facc15", "#22c55e", "#3b82f6", "#f472b6"][i % 4], 1.0 if on else 0.35)); cr.fill()
    brand(cr)
    progress_bar(cr, t / DUR)
    if t < HOOK:
        p = ease_back(t / 0.45)
        text(cr, "PICK A GIFT", CX, 400, 120 * clamp(p), "#ffd23f", outline=10, maxw=860)
        text(cr, "and see what you got!", CX, 520, 58 * clamp(p), "#ffffff", outline=6)
        for i in range(3):
            col, rib = ROUNDS[0]["boxes"][i]
            gift(cr, XS[i], BY, 230 * ease_back((t - 0.2 - i * 0.1) / 0.35), col, rib,
                 shake=6 * math.sin(t * 30 + i))
        text(cr, "1, 2 or 3?", CX, 1300, 80, "#ffffff", outline=8, alpha=clamp((t - 0.4) / 0.3))
        return
    for k in range(2):
        if R_STARTS[k] <= t < R_STARTS[k] + ROUND:
            draw_round(cr, t, k)
            return
    et = t - END
    p = ease_back(et / 0.5)
    text(cr, "What did you get?", CX, 430, 84 * clamp(p), "#ffffff", outline=10, maxw=860)
    for k in range(2):
        for i in range(3):
            x = XS[i]; y = 680 + k * 260
            item(cr, ROUNDS[k]["items"][i][0], x, y, 150 * ease_back((et - 0.1 - (k * 3 + i) * 0.06) / 0.35))
    text(cr, "Comment your combo!", CX, 1240, 70, "#ffd23f", outline=8, maxw=820, alpha=clamp(et / 0.5))
    text(cr, "like  2-1  (snow day + crown)", CX, 1340, 44, "#ffffff", alpha=clamp((et - 0.3) / 0.5))
    text(cr, "Follow for more pick-a-gift!", CX, 1440, 44, "#ffffff", alpha=clamp((et - 0.6) / 0.5))


def build_audio():
    tr = Track(DUR)
    tr.music(bpm=128, vol=0.085, chords=[[261.63, 329.63, 392.0], [293.66, 349.23, 440.0],
                                         [329.63, 392.0, 493.88], [349.23, 440.0, 523.25]])
    tr.add(0, chime_up(0.3))
    for k in range(2):
        s = R_STARTS[k]
        tr.add(s, whoosh(0.35, 0.3))
        for c in range(3):
            tr.add(s + HEAD + c, tick(0.32))
        for i in range(3):
            o = s + HEAD + PICK + i * OPEN
            for j in range(6):
                tr.add(o - 0.45 + j * 0.07, noise(0.05, 0.12, 0.02))
            tr.add(o, pop(0.35))
            good = ROUNDS[k]["items"][i][3] == "#4ade80"
            bad = ROUNDS[k]["items"][i][3] == "#f87171"
            tr.add(o + 0.45, chime_up(0.3) if good else (buzz(0.22) if bad else ding(0.3)))
    tr.add(END, chime_up(0.3))
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[1])
