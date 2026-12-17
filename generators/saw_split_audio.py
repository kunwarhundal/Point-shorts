import numpy as np, wave, math
SR = 48000
ev = [tuple(map(int, l.split())) for l in open('events.txt')]
nfr = len(ev); out = np.zeros(int((nfr / 30 + 0.5) * SR), np.float32)
rng = np.random.default_rng(3)

def pop(freq, dur=0.07):
    t = np.arange(int(dur * SR)) / SR
    f = freq * (1 + 0.6 * np.exp(-t * 60))          # quick downward chirp = "bloop"
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 45) * (1 - np.exp(-t * 3000))).astype(np.float32)

done = next(f for f, s, n in ev if n >= 5200)
for f, s, n in ev:
    if s == 0 or f > done: continue
    k = min(s, 5)
    vol = 0.45 / math.sqrt(k) * (1 if s < 20 else 0.8)
    for _ in range(k):
        base = 380 * 2 ** (math.log2(max(n, 1)) / 6) * (0.9 + 0.2 * rng.random())
        p = pop(base) * vol
        i = int((f + rng.random()) / 30 * SR)
        out[i:i + len(p)] += p[:len(out) - i]

# burst boom + sparkle
b = int((done + 12) / 30 * SR)
t = np.arange(int(1.6 * SR)) / SR
boom = np.sin(2 * np.pi * (90 * t - 20 * t * t)) * np.exp(-t * 3.5) * 0.9
noise = rng.standard_normal(len(t)) * np.exp(-t * 5) * 0.25
seg = (boom + noise).astype(np.float32)
out[b:b + len(seg)] += seg[:len(out) - b]
for _ in range(60):
    i = b + int(rng.random() * 1.2 * SR); p = pop(900 + rng.random() * 1500, 0.05) * 0.2
    out[i:i + len(p)] += p[:len(out) - i]

out = np.tanh(out * 1.2) * 0.85
pcm = (out * 32767).astype(np.int16)
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('done frame', done)
