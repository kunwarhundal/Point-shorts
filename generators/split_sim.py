"""'Every hit splits a ball — will it overflow?' physics.
One ball bounces in a circle with an opening at the top; every hard wall hit clones the ball.
Saves the same npz format as overflow_sim.py (spawns = split events), so overflow_render.py can draw it.
usage: python3 split_sim.py out.npz [seed] [max_seconds]
"""
import sys, math
import numpy as np

W, H, FPS = 1080, 1920, 30
CX, CY, R = 500, 980, 380
BR = 17
SUB = 8
DT = 1 / FPS / SUB
G = 1800.0
OPEN = math.radians(12)
WALL_R = 5
REST = 1.0
HIT_V = 300.0
COOLDOWN = 2.0
SPOUT = (CX, CY - R - 150)   # only used by the renderer for the tube graphic
ARM_LEN = 0; ARM_W = 0; ARM_SPD = 0; ARM_BEND = 0  # no arm in this scene

_cli = __name__ == "__main__"
seed = int(sys.argv[2]) if _cli and len(sys.argv) > 2 else 3
MAXT = float(sys.argv[3]) if _cli and len(sys.argv) > 3 else 45
rng = np.random.RandomState(seed)

angs = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi, 121)
pts = np.stack([CX + R * np.cos(angs), CY + R * np.sin(angs)], 1)
SA_ALL, SB_ALL = pts[:-1], pts[1:]
mid = (angs[:-1] + angs[1:]) / 2 + math.pi / 2          # 0 at top
mid = (mid + math.pi) % (2 * math.pi) - math.pi
GATE = np.abs(mid) < OPEN                               # segments that burst open
CAP = int(sys.argv[4]) if _cli and len(sys.argv) > 4 else 300   # balls that fit before it bursts
V_MIN = 950.0                                           # clones launch at least this fast (px/s)


def seg_corr(p, a, b, rad):
    ab = b - a
    ap = p[:, None, :] - a[None, :, :]
    tt = np.clip((ap * ab[None]).sum(-1) / (ab * ab).sum(-1)[None], 0, 1)
    cp = a[None] + tt[..., None] * ab[None]
    d = p[:, None, :] - cp
    dist = np.sqrt((d * d).sum(-1)) + 1e-9
    pen = rad - dist
    m = pen > 0
    return np.where(m[..., None], d / dist[..., None] * pen[..., None], 0).sum(1)


def main(out):
    v0 = np.array([rng.uniform(-1, 1) * 420, -150.0]) * DT
    pos = np.array([[CX + 40.0, CY - 60.0]]); prev = pos - v0
    ids = np.array([0]); cool = np.array([0.0]); inside = np.array([True])
    nid = 1; t = 0.0
    frames_pos, frames_ids, spawns = [], [], [(0.0, 0)]
    overflow_frame = overflow_count = None
    for f in range(int(MAXT * FPS)):
        for s in range(SUB):
            t += DT
            cool -= DT
            vel = (pos - prev)
            spd = np.hypot(*vel.T)[:, None]
            vel = np.where(spd > 30, vel / np.maximum(spd, 1e-9) * 30, vel)
            prev = pos.copy()
            pos = pos + vel + np.array([0, G * DT * DT])
            if len(pos) > 1:
                d = pos[:, None, :] - pos[None, :, :]
                dist = np.sqrt((d * d).sum(-1)) + 1e-9
                pen = 2 * BR - dist
                np.fill_diagonal(pen, -1)
                m = pen > 0
                if m.any():
                    pos = pos + np.where(m[..., None], d / dist[..., None] * (pen[..., None] * 0.5), 0).sum(1) * 0.9
            if overflow_frame is None:
                SA, SB = SA_ALL, SB_ALL
            else:
                SA, SB = SA_ALL[~GATE], SB_ALL[~GATE]
            corr = seg_corr(pos, SA, SB, BR + WALL_R)
            cm = np.hypot(*corr.T)
            hit = cm > 1e-6
            new_p, new_prev, new_ids, new_cool, new_in = [], [], [], [], []
            if hit.any():
                vpre = pos - prev
                pos = pos + corr
                for i in np.where(hit)[0]:
                    n = corr[i] / cm[i]
                    v = vpre[i].copy()
                    vn = v @ n
                    if vn < 0:
                        v = v - (1 + REST) * vn * n
                        prev[i] = pos[i] - v
                        if -vn / DT > HIT_V and cool[i] <= 0:
                            cool[i] = COOLDOWN
                            ang = rng.uniform(0.35, 0.7) * rng.choice([-1, 1])
                            c, s_ = math.cos(ang), math.sin(ang)
                            v2 = np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c])
                            sp2 = np.hypot(*v2)
                            if sp2 < V_MIN * DT:
                                v2 = v2 / max(sp2, 1e-9) * V_MIN * DT
                            p2 = pos[i] + n * 2 + v2 / max(np.hypot(*v2), 1e-9) * (2 * BR + 1)
                            new_p.append(p2); new_prev.append(p2 - v2); new_ids.append(nid)
                            new_cool.append(COOLDOWN); new_in.append(False)
                            spawns.append((t, nid)); nid += 1
            if new_p:
                pos = np.vstack([pos, new_p]); prev = np.vstack([prev, new_prev])
                ids = np.append(ids, new_ids); cool = np.append(cool, new_cool); inside = np.append(inside, new_in)
        dc = np.hypot(pos[:, 0] - CX, pos[:, 1] - CY)
        inside |= dc < R - BR - 2
        if overflow_frame is None and nid >= CAP:
            overflow_frame, overflow_count = f, nid
            print("burst at", f / FPS, "s with", nid, "balls")
        keep = pos[:, 1] < H + 60
        pos, prev, ids, cool, inside = pos[keep], prev[keep], ids[keep], cool[keep], inside[keep]
        frames_pos.append(pos.astype(np.float32).copy()); frames_ids.append(ids.copy())
        if f % 150 == 0:
            print(f"t={f/FPS:.0f}s n={len(pos)} made={nid}", flush=True)
        if overflow_frame is not None and f > overflow_frame + 7 * FPS:
            break
    np.savez_compressed(out, pos=np.array(frames_pos, dtype=object), ids=np.array(frames_ids, dtype=object),
                        impacts=np.zeros(1), spawns=np.array(spawns),
                        overflow=np.array([overflow_frame if overflow_frame is not None else -1, overflow_count or 0]))


if __name__ == "__main__":
    main(sys.argv[1])
