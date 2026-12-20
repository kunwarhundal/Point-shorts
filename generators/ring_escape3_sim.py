"""Ring escape Level 3 sim (20 rings, tighter spacing): copy of ring_escape.py physics."""
import math, random, sys, os, subprocess, wave, struct
import numpy as np

W, H, FPS = 1080, 1920, 30
CX, CY = 500, 900
SUB = 10
DT = 1.0 / FPS / SUB
G = 1400.0
BALL_R = int(os.environ.get("BALL_R", "13"))
N_RINGS = 20
R0, DR = 78, 19.5
GAP_DEG = float(os.environ.get("GAP", "38"))
SEED = int(os.environ.get("SEED", "7"))
MAX_T = 70.0

random.seed(SEED)

rings = []
for i in range(N_RINGS):
    rings.append({
        "r": R0 + i * DR,
        "ang": random.uniform(0, 2 * math.pi),
        "spd": (0.9 + 0.12 * i) * (1 if i % 2 == 0 else -1),
        "hue": i / N_RINGS,
        "alive": True,
    })


def simulate():
    x, y = CX + 10, CY - 20
    vx, vy = 260.0, -100.0
    t = 0.0
    frames = []
    events = []  # (time, kind, ring_index)
    cur = 0
    end_t = None
    nframes = int(MAX_T * FPS)
    for f in range(nframes):
        for s in range(SUB):
            t += DT
            for rg in rings:
                rg["ang"] += rg["spd"] * DT
            vy += G * DT
            x += vx * DT
            y += vy * DT
            if cur < N_RINGS:
                rg = rings[cur]
                dx, dy = x - CX, y - CY
                d = math.hypot(dx, dy)
                if d + BALL_R >= rg["r"] - 4:
                    a = math.atan2(dy, dx)
                    rel = (a - rg["ang"]) % (2 * math.pi)
                    gap = math.radians(GAP_DEG)
                    if rel < gap and d < rg["r"] + 2:
                        # inside gap: let it pass when fully through
                        if d - BALL_R > rg["r"] + 4 or True:
                            pass
                    if rel < gap:
                        if d > rg["r"] + 3:
                            rg["alive"] = False
                            events.append((t, "pop", cur))
                            cur += 1
                    else:
                        nx, ny = dx / d, dy / d
                        vn = vx * nx + vy * ny
                        if vn > 0:
                            vx -= 2 * vn * nx
                            vy -= 2 * vn * ny
                            sp = math.hypot(vx, vy)
                            target = max(sp * 1.0, 900.0)
                            target = min(target, 1500.0)
                            vx, vy = vx / sp * target, vy / sp * target
                            # small random kick
                            k = random.uniform(-0.15, 0.15)
                            c, s_ = math.cos(k), math.sin(k)
                            vx, vy = vx * c - vy * s_, vx * s_ + vy * c
                            events.append((t, "bounce", cur))
                        pen = d + BALL_R - (rg["r"] - 4)
                        x -= nx * pen
                        y -= ny * pen
        frames.append((x, y, [ (rg["ang"], rg["alive"]) for rg in rings ], cur))
        if cur >= N_RINGS and end_t is None:
            end_t = t
        if end_t is not None and t > end_t + 2.5:
            break
        # once free, stop at bottom-ish? let it fall
    return frames, events, end_t


