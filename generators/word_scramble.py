"""Unscramble the Christmas word: 5 levels, letter tiles shuffle, countdown, tiles fly into order.
Rides Crossword Puzzle Day (Dec 21) + Christmas week word games.
usage: python3 word_scramble.py out.mp4
"""
import sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

# (answer, scrambled, hint, tag, tag colour, seconds)
LEVELS = [
    ("SLEIGH", "HGIELS", "Santa rides it", "EASY", "#4ade80", 4),
    ("SNOWMAN", "WANMONS", "Built in the yard", "EASY", "#4ade80", 4),
    ("STOCKING", "GOKNITCS", "Hung by the fireplace", "MEDIUM", "#fbbf24", 4),
    ("REINDEER", "DREENIER", "Pulls the sleigh", "HARD", "#f97316", 4),
    ("GINGERBREAD", "BIDGEARNGER", "A cookie house", "GENIUS", "#f87171", 5),
]
INTRO = 1.6
SHOW = 0.5
REVEAL = 1.7
for L in LEVELS:  # sanity: scramble is a permutation of the answer
    assert sorted(L[0]) == sorted(L[1]) and L[0] != L[1], L
STARTS = []
_t = INTRO
for L in LEVELS:
    STARTS.append(_t)
    _t += SHOW + L[5] + REVEAL
END = _t
DUR = END + 3.4
TILE_COL = ["#ef4444", "#22c55e", "#3b82f6", "#f59e0b", "#a855f7", "#ec4899"]


def tile_pos(n, i):
    s = min(118, 840 / n)
    x0 = CX - n * s / 2 + s / 2
    return x0 + i * s, s * 0.9


def tile(cr, x, y, s, ch, col, alpha=1.0, glow=0.0):
    cr.save()
    if glow > 0:
        cr.set_source_rgba(1, 0.85, 0.25, 0.5 * glow)
        rrect(cr, x - s / 2 - 8, y - s / 2 - 8, s + 16, s + 16, s * 0.25); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.35 * alpha)
    rrect(cr, x - s / 2 + 4, y - s / 2 + 8, s, s, s * 0.2); cr.fill()
    cr.set_source_rgba(*hexc(col, alpha))
    rrect(cr, x - s / 2, y - s / 2, s, s, s * 0.2); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.25 * alpha)
    rrect(cr, x - s / 2 + 6, y - s / 2 + 6, s - 12, s * 0.35, s * 0.15); cr.fill()
    text(cr, ch, x, y + 2, s * 0.62, "#ffffff", alpha=alpha, outline=4, outline_color="#00000055")
    cr.restore()


def draw_level(cr, t, k):
    ans, scr, hint, tag, tagc, secs = LEVELS[k]
    lt = t - STARTS[k]
    n = len(ans)
    reveal_t = SHOW + secs
    # header
    hp = ease_out(lt / 0.35)
    rrect(cr, CX - 310, 190 - 50 * (1 - hp), 620, 92, 46)
    cr.set_source_rgba(0, 0, 0, 0.4); cr.fill()
    text(cr, f"WORD {k + 1}/5", CX - 90, 236 - 50 * (1 - hp), 52, "#ffffff")
    tw = 70 + len(tag) * 26
    rrect(cr, CX + 60, 206 - 50 * (1 - hp), tw, 60, 30)
    cr.set_source_rgba(*hexc(tagc)); cr.fill()
    text(cr, tag, CX + 60 + tw / 2, 236 - 50 * (1 - hp), 38, "#111111")
    text(cr, "Unscramble the word!", CX, 370, 64, "#ffd23f", outline=8)
    # tiles: letters of scramble; on reveal each moves to its answer slot
    used = [False] * n
    target = []
    for ch in scr:
        for j in range(n):
            if not used[j] and ans[j] == ch:
                used[j] = True; target.append(j); break
    rp = clamp((lt - reveal_t) / 0.7)
    for i, ch in enumerate(scr):
        x0, s = tile_pos(n, i)
        x1, _ = tile_pos(n, target[i])
        appear = ease_back((lt - i * 0.05) / 0.3)
        if appear <= 0:
            continue
        jig = 0
        if lt < reveal_t:
            jig = 6 * math.sin(t * 9 + i * 1.7)  # nervous wobble
        q = ease_back(clamp((rp - i * 0.04) / 0.7)) if rp > 0 else 0
        x = x0 + (x1 - x0) * q
        y = 760 + jig - math.sin(math.pi * clamp(q)) * 140
        col = TILE_COL[i % len(TILE_COL)] if rp <= 0 else "#16a34a"
        tile(cr, x, y, s * appear, ch, col, glow=1.0 if rp >= 1 else 0)
    # hint after half time
    if lt > SHOW + secs * 0.45:
        a = clamp((lt - SHOW - secs * 0.45) / 0.3)
        rrect(cr, 140, 950, 720, 96, 48)
        cr.set_source_rgba(1, 1, 1, 0.14 * a); cr.fill()
        text(cr, "HINT: " + hint, CX, 998, 46, "#ffffff", alpha=a, maxw=680)
    if lt < reveal_t:
        if lt > SHOW:
            ct = lt - SHOW
            countdown_ring(cr, CX, 1290, 80, 1 - ct / secs, max(1, secs - int(ct)))
    else:
        p = ease_back((lt - reveal_t - 0.5) / 0.4)
        if p > 0:
            text(cr, ans + "!", CX, 1240, 96 * clamp(p, 0, 1.2), "#4ade80", outline=10, maxw=860)
            text(cr, "Did you get it?", CX, 1370, 50, "#ffffff", alpha=clamp(p))


def frame(cr, t):
    bg_gradient(cr, "#1e1b4b", "#0f172a")
    snowfall(cr, t, 50, alpha=0.3)
    brand(cr)
    progress_bar(cr, t / DUR)
    if t < INTRO:
        p = ease_back(t / 0.45)
        text(cr, "CHRISTMAS", CX, 430, 120 * clamp(p), "#ef4444", outline=10, maxw=840)
        text(cr, "WORD SCRAMBLE", CX, 560, 100 * clamp(p), "#ffffff", outline=10, maxw=840)
        for i, ch in enumerate("XMAS"):
            x, s = tile_pos(4, i)
            tile(cr, x, 860 + 20 * math.sin(t * 6 + i), s * ease_back((t - 0.2 - i * 0.08) / 0.3), ch, TILE_COL[i])
        text(cr, "5 words. #5 breaks brains.", CX, 1150, 54, "#ffd23f", outline=6, alpha=clamp(t / 0.5))
        return
    for k in range(len(LEVELS)):
        nxt = STARTS[k + 1] if k + 1 < len(LEVELS) else END
        if STARTS[k] <= t < nxt:
            draw_level(cr, t, k)
            return
    et = t - END
    p = ease_back(et / 0.5)
    text(cr, "Your score?", CX, 480, 104 * clamp(p), "#ffffff", outline=10)
    for i in range(6):
        bx = CX - 375 + i * 150
        rrect(cr, bx - 62, 640, 124, 124, 28)
        cr.set_source_rgba(*hexc(["#f87171", "#f97316", "#fbbf24", "#a3e635", "#4ade80", "#22d3ee"][i], clamp(p))); cr.fill()
        text(cr, f"{i}/5", bx, 702, 44, "#111111", alpha=clamp(p))
    text(cr, "Comment it below!", CX, 900, 72, "#ffd23f", outline=8, alpha=clamp(p))
    text(cr, "Follow for a new puzzle every day", CX, 1050, 46, "#ffffff", alpha=clamp(et / 0.8))
    for i, ch in enumerate("POINT"):
        x, s = tile_pos(5, i)
        tile(cr, x, 1260 + 14 * math.sin(t * 5 + i), s * ease_back((et - 0.4 - i * 0.07) / 0.3), "POIŃT"[i], TILE_COL[i])


def build_audio():
    tr = Track(DUR)
    tr.music(bpm=124, vol=0.085, chords=[[293.66, 369.99, 440.0], [246.94, 293.66, 369.99],
                                         [196.0, 246.94, 293.66], [220.0, 277.18, 329.63]])
    tr.add(0, chime_up(0.3))
    for i in range(4):
        tr.add(0.2 + i * 0.08, pop(0.2))
    for k, L in enumerate(LEVELS):
        s = STARTS[k]; secs = L[5]
        tr.add(s, whoosh(0.35, 0.3))
        for i in range(len(L[0])):
            tr.add(s + i * 0.05, pop(0.12))
        for c in range(secs):
            tr.add(s + SHOW + c, tick(0.3))
        r = s + SHOW + secs
        for i in range(len(L[0])):
            tr.add(r + i * 0.03, tone(600 + i * 90, 0.12, 0.08, 0.002, 0.06, "tri"))
        tr.add(r + 0.5, ding(0.4))
    tr.add(END, chime_up(0.3))
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[1])
