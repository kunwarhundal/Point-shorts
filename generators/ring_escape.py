import math, random, sys, subprocess, wave, struct
import numpy as np

W, H, FPS = 1080, 1920, 30
CX, CY = W / 2, H / 2 + 60
SUB = 10
DT = 1.0 / FPS / SUB
G = 1400.0
BALL_R = 22
N_RINGS = 10
R0, DR = 110, 34
GAP_DEG = 46
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 7
MAX_T = 52.0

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


def hsv(h, s=0.75, v=1.0):
    i = int(h * 6) % 6
    f = h * 6 - int(h * 6)
    p, q, tt = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    return [(v, tt, p), (q, v, p), (p, v, tt), (p, q, v), (tt, p, v), (v, p, q)][i]


def render(frames, events, out):
    import cairocffi as cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    trail = []
    particles = []
    pop_by_frame = {}
    for (t, k, i) in events:
        if k == "pop":
            pop_by_frame.setdefault(int(t * FPS), []).append(i)
    flash = 0.0
    for fi, (x, y, rs, cur) in enumerate(frames):
        ctx.set_source_rgb(0.04, 0.04, 0.07)
        ctx.paint()
        # pops -> particles
        for i in pop_by_frame.get(fi, []):
            ang, _ = rs[i]
            col = hsv(rings[i]["hue"])
            R = rings[i]["r"]
            for _ in range(70):
                a = random.uniform(0, 2 * math.pi)
                sp = random.uniform(150, 650)
                particles.append([CX + R * math.cos(a), CY + R * math.sin(a),
                                  math.cos(a) * sp, math.sin(a) * sp, 1.0, col])
            flash = 1.0
        # rings
        for i, (ang, alive) in enumerate(rs):
            if not alive:
                continue
            col = hsv(rings[i]["hue"])
            R = rings[i]["r"]
            gap = math.radians(GAP_DEG)
            for lw, al in ((18, 0.12), (7, 1.0)):
                ctx.set_line_width(lw)
                ctx.set_source_rgba(*col, al)
                ctx.new_path()
                ctx.arc(CX, CY, R, ang + gap, ang + 2 * math.pi)
                ctx.stroke()
        # particles
        for p in particles:
            p[0] += p[2] / FPS
            p[1] += p[3] / FPS
            p[3] += 600 / FPS
            p[4] -= 1.2 / FPS
        particles = [p for p in particles if p[4] > 0]
        for p in particles:
            ctx.set_source_rgba(*p[5], max(p[4], 0))
            ctx.arc(p[0], p[1], 5, 0, 2 * math.pi)
            ctx.fill()
        # trail
        trail.append((x, y))
        trail = trail[-14:]
        for j, (tx, ty) in enumerate(trail):
            a = (j + 1) / len(trail)
            ctx.set_source_rgba(1, 1, 1, 0.25 * a)
            ctx.arc(tx, ty, BALL_R * (0.5 + 0.5 * a), 0, 2 * math.pi)
            ctx.fill()
        # ball glow + ball
        ctx.set_source_rgba(1, 1, 1, 0.15)
        ctx.arc(x, y, BALL_R * 2.0, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(x, y, BALL_R, 0, 2 * math.pi)
        ctx.fill()
        # flash
        if flash > 0:
            ctx.set_source_rgba(1, 1, 1, 0.10 * flash)
            ctx.paint()
            flash = max(0, flash - 0.15)
        # text
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        def center_text(txt, yy, size, col=(1, 1, 1)):
            ctx.set_font_size(size)
            ext = ctx.text_extents(txt)
            ctx.move_to(W / 2 - ext[4] / 2, yy)
            ctx.set_source_rgb(*col)
            ctx.show_text(txt)
        if cur < N_RINGS:
            center_text("Can the ball escape", 300, 76)
            center_text(f"all {N_RINGS} rings?", 390, 76)
            center_text(f"{N_RINGS - cur} LEFT", 1600, 90, hsv(rings[min(cur, N_RINGS-1)]["hue"]))
        else:
            center_text("IT ESCAPED!", 340, 110, (1, 0.85, 0.3))
            center_text("Follow for part 2", 1600, 64)
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    ff.wait()
    return ff.returncode


def audio(events, dur, out):
    sr = 44100
    buf = np.zeros(int(sr * (dur + 1)))
    scale = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
    bi = 0
    last_b = -1
    for (t, k, i) in events:
        s = int(t * sr)
        if k == "bounce":
            if t - last_b < 0.05:
                continue
            last_b = t
            f = 440 * 2 ** (scale[bi % len(scale)] / 12)
            bi += 1
            n = int(0.35 * sr)
            tt = np.arange(n) / sr
            tone = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 9)
            buf[s:s + n] += 0.35 * tone[:len(buf) - s]
        else:
            n = int(0.9 * sr)
            tt = np.arange(n) / sr
            base = 220 * 2 ** (i / 12 * 2)
            tone = sum(np.sin(2 * np.pi * base * m * tt) for m in (1, 1.25, 1.5, 2)) * np.exp(-tt * 4)
            buf[s:s + n] += 0.22 * tone[:len(buf) - s]
    buf = buf[:int(sr * dur)]
    buf = buf / max(1e-9, np.abs(buf).max()) * 0.8
    pcm = (buf * 32767).astype(np.int16)
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    mode = sys.argv[1]
    frames, events, end_t = simulate()
    dur = len(frames) / FPS
    pops = [round(t, 1) for t, k, i in events if k == "pop"]
    print("seed", SEED, "dur", round(dur, 1), "end", end_t and round(end_t, 1), "pops", pops,
          "bounces", sum(1 for e in events if e[1] == "bounce"))
    if mode == "render":
        audio(events, dur, sys.argv[3] + "/audio.wav")
        rc = render(frames, events, sys.argv[3] + "/video_tmp.mp4")
        print("render rc", rc)
