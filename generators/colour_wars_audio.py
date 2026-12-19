"""Audio for colour_wars.c: per-team pluck notes on tile flips, pulse bed, risers, finale.
usage: python3 colour_wars_audio.py cw_events.txt out.wav"""
import sys, numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pointlib import Track, tone, bell, kick, noise, whoosh, tick, chime_up, SR

T_START, T_FAST, T_END, DUR = 1.3, 17.0, 27.0, 33.5
rows = [list(map(int, l.split())) for l in open(sys.argv[1])]
tr = Track(DUR)
# soft pulse bed (A minor pentatonic feel), speeds up with the battle
chords = [[220.0, 261.63, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [196.0, 246.94, 329.63]]
tr.music(bpm=112, chords=chords, start=T_START, end=T_FAST, vol=0.07, drums=True, bells=False)
tr.music(bpm=140, chords=chords, start=T_FAST, end=T_END, vol=0.08, drums=True, bells=False)
# hook sting
tr.add(0.0, whoosh(0.5, 0.25)); tr.add(0.05, bell(880, 1.0, 0.18))
tr.add(T_START - 0.05, kick(0.6)); tr.add(T_START - 0.05, bell(1318.5, 0.8, 0.22))
# team pluck registers (pentatonic)
pent = [0, 2, 4, 7, 9]
base = [523.25, 392.0, 659.25, 329.63]
last = [-9] * 4; idx = [0] * 4
for r in rows:
    f = r[0]; t = f / 30
    for k in range(4):
        if r[1 + k] > 0 and f - last[k] >= 2:
            last[k] = f
            st = pent[idx[k] % 5] + 12 * ((idx[k] // 5) % 2)
            idx[k] += 1
            tr.add(t, tone(base[k] * 2 ** (st / 12), 0.22, 0.10, 0.002, 0.07, "tri"))
# risers into events
def riser(t0, d=1.0, vol=0.18):
    n = int(d * SR); tt = np.arange(n) / SR
    fr = 200 + 1200 * (tt / d) ** 2
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (tt / d) ** 2 * vol
    tr.add(t0 - d, s + noise(d, vol * 0.4, d) * 0)
riser(T_FAST); tr.add(T_FAST, kick(0.7)); tr.add(T_FAST, whoosh(0.4, 0.3))
for i in range(5):
    tr.add(T_END - 5 + i, tick(0.35)); tr.add(T_END - 5 + i, tone(1760, 0.12, 0.12, 0.002, 0.05))
riser(T_END, 1.2)
# finale: big chord + chime + confetti crackle
tr.add(T_END, kick(0.8))
for fq in (440.0, 554.37, 659.25, 880.0):
    tr.add(T_END + 0.2, bell(fq, 2.5, 0.16))
tr.add(T_END + 0.25, chime_up(0.25))
for i in range(40):
    tr.add(T_END + 0.2 + i * 0.03, noise(0.03, 0.05, 0.01))
tr.music(bpm=100, chords=[[220.0, 277.18, 329.63], [246.94, 293.66, 369.99]], start=T_END + 1.5, end=DUR, vol=0.06, drums=False, bells=True)
tr.write(sys.argv[2])
