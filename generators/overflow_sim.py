"""'Will it overflow?' physics: balls pour into a circle (opening at top) while a bent arm spins
inside. Verlet + position-based collisions, vectorised with numpy.
usage: python3 overflow_sim.py out.npz [seed] [max_seconds]
Saves per-frame ball positions/ids, spawn times, overflow frame and per-frame impact counts.
"""
import sys, math
import numpy as np

W, H, FPS = 1080, 1920, 30
CX, CY, R = 500, 980, 380
BR = 19                     # ball radius
SUB = 8
DT = 1 / FPS / SUB
G = 2200.0
OPEN = math.radians(11)     # half-angle of the top opening
ARM_LEN = R - 62
ARM_W = 9
ARM_SPD = 1.05              # rad/s
ARM_BEND = math.radians(150)
WALL_R = 5
SPOUT = (CX, CY - R - 150)

_cli = __name__ == "__main__"
seed = int(sys.argv[2]) if _cli and len(sys.argv) > 2 else 4
MAXT = float(sys.argv[3]) if _cli and len(sys.argv) > 3 else 48
rng = np.random.RandomState(seed)

# wall segments (circle minus opening at angle -90deg)
angs = np.linspace(-math.pi / 2 + OPEN, -math.pi / 2 + 2 * math.pi - OPEN, 90)
pts = np.stack([CX + R * np.cos(angs), CY + R * np.sin(angs)], 1)
SA, SB = pts[:-1], pts[1:]


def spawn_rate(t):
    return 5.0 + 0.6 * t


def seg_push(p, a, b, rad):
    """push points p (n,2) out of capsules a->b (m,2) radius rad. returns new p, hit count"""
    ab = b - a
    ap = p[:, None, :] - a[None, :, :]
    tt = np.clip((ap * ab[None]).sum(-1) / (ab * ab).sum(-1)[None], 0, 1)
    cp = a[None] + tt[..., None] * ab[None]
    d = p[:, None, :] - cp
    dist = np.sqrt((d * d).sum(-1)) + 1e-9
    pen = rad - dist
    m = pen > 0
    if not m.any():
        return p, 0
    corr = np.where(m[..., None], d / dist[..., None] * pen[..., None], 0).sum(1)
    return p + corr, int(m.sum())


def main(out):
    pos = np.zeros((0, 2)); prev = np.zeros((0, 2)); ids = np.zeros(0, int)
    inside = np.zeros(0, bool)
    nid = 0; acc = 0.0; t = 0.0
    frames_pos, frames_ids, impacts, spawns = [], [], [], []
    overflow_frame, overflow_count = None, None
    nf = int(MAXT * FPS)
    for f in range(nf):
        hits = 0
        for s in range(SUB):
            t += DT
            acc += spawn_rate(t) * DT
            if acc >= 1:
                sp = np.array([SPOUT[0] + rng.uniform(-14, 14), SPOUT[1]])
                if len(pos) == 0 or np.min(np.hypot(*(pos - sp).T)) > 2 * BR + 1:
                    acc -= 1
                    pos = np.vstack([pos, sp]); prev = np.vstack([prev, sp - [0, 500 * DT]])
                    ids = np.append(ids, nid); inside = np.append(inside, False)
                    spawns.append((t, nid)); nid += 1
            # verlet
            vel = (pos - prev) * 0.9995
            sp_ = np.hypot(*vel.T)[:, None] if len(pos) else np.zeros((0, 1))
            vel = np.where(sp_ > 40, vel / np.maximum(sp_, 1e-9) * 40, vel)
            prev = pos.copy()
            pos = pos + vel + np.array([0, G * DT * DT])
            if len(pos) > 1:
                d = pos[:, None, :] - pos[None, :, :]
                dist = np.sqrt((d * d).sum(-1)) + 1e-9
                pen = 2 * BR - dist
                np.fill_diagonal(pen, -1)
                m = pen > 0
                if m.any():
                    corr = np.where(m[..., None], d / dist[..., None] * (pen[..., None] * 0.5), 0).sum(1)
                    pos = pos + corr * 0.9
                    hits += int(m.sum()) // 2
            if len(pos):
                pos, h = seg_push(pos, SA, SB, BR + WALL_R); hits += h
                th = t * ARM_SPD
                c = np.array([[CX, CY], [CX, CY]])
                e = np.array([[CX + ARM_LEN * math.cos(th), CY + ARM_LEN * math.sin(th)],
                              [CX + ARM_LEN * math.cos(th + ARM_BEND), CY + ARM_LEN * math.sin(th + ARM_BEND)]])
                pos, h = seg_push(pos, c, e, BR + ARM_W)
        # bookkeeping per frame
        if len(pos):
            dc = np.hypot(pos[:, 0] - CX, pos[:, 1] - CY)
            inside |= dc < R - BR - 2
            escaped = inside & (dc > R + BR + 6)
            if overflow_frame is None and escaped.any():
                overflow_frame, overflow_count = f, nid
                print("overflow at", f / FPS, "s with", nid, "balls")
            keep = pos[:, 1] < H + 60
            pos, prev, ids, inside = pos[keep], prev[keep], ids[keep], inside[keep]
        frames_pos.append(pos.astype(np.float32).copy()); frames_ids.append(ids.copy())
        impacts.append(hits)
        if f % 150 == 0:
            print(f"t={f/FPS:.0f}s n={len(pos)} spawned={nid}", flush=True)
        if overflow_frame is not None and f > overflow_frame + 7 * FPS:
            break
    np.savez_compressed(out, pos=np.array(frames_pos, dtype=object), ids=np.array(frames_ids, dtype=object),
                        impacts=np.array(impacts), spawns=np.array(spawns),
                        overflow=np.array([overflow_frame if overflow_frame is not None else -1,
                                           overflow_count or 0]))


if __name__ == "__main__":
    main(sys.argv[1])
