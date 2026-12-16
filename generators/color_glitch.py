"""Colour-word brain glitch test (Stroop effect): say the INK colour, not the word. 3 rounds, faster each time.
usage: python3 color_glitch.py out.mp4
"""
import sys, math, random
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import *

COLS = {"RED": "#ef4444", "BLUE": "#3b82f6", "GREEN": "#22c55e", "YELLOW": "#facc15",
        "PINK": "#ec4899", "ORANGE": "#f97316"}
NAMES = list(COLS)
HOOK = 2.6
TITLE = 0.9
ROUNDS = [dict(n=6, dt=1.25, name="ROUND 1", tag="WARM UP", c="#4ade80", bpm=100),
          dict(n=8, dt=0.85, name="ROUND 2", tag="FASTER", c="#fbbf24", bpm=128),
          dict(n=10, dt=0.6, name="ROUND 3", tag="BOSS LEVEL", c="#f87171", bpm=160)]
rng = random.Random(21)
t0 = HOOK
for R in ROUNDS:
    R["start"] = t0
    R["w0"] = t0 + TITLE
    words, prev = [], None
    for k in range(R["n"]):
        while True:
            w, ink = rng.choice(NAMES), rng.choice(NAMES)
            if w != ink and (w, ink) != prev and ink != (prev or ("", ""))[1]:
                break
        words.append((w, ink)); prev = (w, ink)
    R["words"] = words
    t0 = R["w0"] + R["n"] * R["dt"]
END = t0
DUR = END + 4.6


def frame(cr, t):
    bg_gradient(cr, "#18181b", "#0a0a0a")
    brand(cr)
    progress_bar(cr, t / DUR, "#ec4899")
    if t < HOOK:
        flip = int(t / 0.45) % 4
        w, ink = [("RED", "BLUE"), ("GREEN", "PINK"), ("YELLOW", "GREEN"), ("BLUE", "ORANGE")][flip]
        text(cr, "Say the COLOR", CX, 260, 84, "#ffffff", outline=8)
        text(cr, "not the word", CX, 370, 70, "#a1a1aa", outline=6)
        p = ease_back((t % 0.45) / 0.2)
        text(cr, w, CX, 860, 230 * clamp(p, 0, 1.1), COLS[ink], maxw=860)
        text(cr, "Your brain will GLITCH", CX, 1300, 66, "#ffd23f", outline=8, alpha=clamp((t - 0.3) / 0.4))
        return
    for R in ROUNDS:
        rend = R["w0"] + R["n"] * R["dt"]
        if R["start"] <= t < rend:
            lt = t - R["start"]
            hp = ease_back(lt / 0.35)
            rrect(cr, CX - 360, 170, 720, 100, 50); cr.set_source_rgba(1, 1, 1, 0.08); cr.fill()
            text(cr, R["name"], CX - 170, 220, 54, "#ffffff")
            rrect(cr, CX - 10, 188, 320, 64, 32); cr.set_source_rgba(*hexc(R["c"])); cr.fill()
            text(cr, R["tag"], CX + 150, 220, 38, "#111111", maxw=290)
            text(cr, "Say the INK color out loud", CX, 340, 54, "#a1a1aa")
            if t < R["w0"]:
                text(cr, "GET READY", CX, 860, 120 * clamp(hp), R["c"], outline=10)
            else:
                k = min(R["n"] - 1, int((t - R["w0"]) / R["dt"]))
                wt = t - R["w0"] - k * R["dt"]
                w, ink = R["words"][k]
                p = ease_back(wt / 0.15)
                shake = 6 * math.sin(wt * 80) * clamp(1 - wt / 0.15) if R is ROUNDS[2] else 0
                text(cr, w, CX + shake, 860, 230 * clamp(p, 0, 1.1), COLS[ink], maxw=860)
                # tutorial: show the answer for the first two words of round 1
                if R is ROUNDS[0] and k < 2 and wt > 0.6:
                    text(cr, "say: " + ink, CX, 1080, 64, "#ffffff", outline=6)
                # dots
                for d in range(R["n"]):
                    dx = CX - (R["n"] - 1) * 34 + d * 68
                    cr.set_source_rgba(*hexc(R["c"] if d <= k else "#3f3f46"))
                    cr.arc(dx, 1360, 16, 0, 2 * math.pi); cr.fill()
            return
    et = t - END
    p = ease_back(et / 0.5)
    text(cr, "How far did you get", CX, 400, 70, "#ffffff", outline=8)
    text(cr, "without a mistake?", CX, 490, 70, "#ffffff", outline=8)
    for i, R in enumerate(ROUNDS):
        y = 680 + i * 170
        rrect(cr, CX - 330, y - 65, 660, 130, 40); cr.set_source_rgba(*hexc(R["c"])); cr.fill()
        text(cr, R["name"] + " · " + R["tag"], CX, y, 50 * clamp(p), "#111111", maxw=600)
    text(cr, "Comment 1, 2 or 3!", CX, 1220, 64, "#ffd23f", outline=8)
    text(cr, "Follow for daily brain tests", CX, 1340, 46, "#ffffff", alpha=clamp(et / 0.8))


def build_audio():
    tr = Track(DUR)
    tr.music(bpm=110, start=0, end=HOOK, vol=0.08, drums=False)
    tr.add(0, chime_up(0.3))
    for R in ROUNDS:
        tr.add(R["start"], whoosh(0.4, 0.3))
        tr.add(R["start"] + 0.1, bell(988, 0.6, 0.25))
        rend = R["w0"] + R["n"] * R["dt"]
        tr.music(bpm=R["bpm"], start=R["w0"], end=rend, vol=0.08, bells=False)
        for k in range(R["n"]):
            tr.add(R["w0"] + k * R["dt"], pop(0.22))
    tr.add(END, chime_up(0.3))
    tr.music(bpm=110, start=END, end=DUR, vol=0.07, drums=False)
    return tr


if __name__ == "__main__":
    render(frame, DUR, build_audio(), sys.argv[1])
