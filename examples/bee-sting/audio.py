#!/usr/bin/env python3
"""Synthesised sound for the 40 s bee-sting clip (numpy only): buzz, footsteps, sting, scrape, ice chime, a soft chiptune bed."""
import wave, numpy as np
SR, DUR = 44100, 40.0
N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def env_keys(keys):
    kt, kv = zip(*keys); return np.interp(t, kt, kv)
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); n = min(len(sig), N - i)
    if n <= 0: return
    L[i:i + n] += sig[:n] * gain * (1 - max(pan, 0)); R[i:i + n] += sig[:n] * gain * (1 + min(pan, 0))
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x): s = (1 - a) * v + a * s; y[i] = s
    return y
def tri(f): return 2 / np.pi * np.arcsin(np.sin(f))
def adsr(n, a=.01, r=.2):
    e = np.ones(n); na = max(int(a * SR), 1); nr = max(int(r * SR), 1)
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e

# --- soft chiptune bed: arpeggios over C Am F G (major), a sadder Am Dm Em Am while it hurts, back to major
def bed():
    out = np.zeros(N)
    bpm = 96; step = 60 / bpm / 2
    maj = [(0, [60, 64, 67, 72]), (1, [57, 60, 64, 69]), (2, [53, 57, 60, 65]), (3, [55, 59, 62, 67])]
    sad = [[57, 60, 64, 69], [50, 53, 57, 62], [52, 55, 59, 64], [57, 60, 64, 69]]
    k = 0; tt = 0.0
    while tt < DUR:
        bar = int(tt / (step * 8)); chord = (maj[bar % 4][1] if not (23.0 <= tt < 33.0) else sad[bar % 4])
        note = chord[[0, 1, 2, 3, 2, 1, 2, 3][k % 8]] + (0 if k % 8 else -12)
        f = 440 * 2 ** ((note - 69) / 12); n = int(step * 1.6 * SR)
        s = tri(2 * np.pi * f * np.arange(n) / SR) * adsr(n, .005, .25)
        i = int(tt * SR); m = min(n, N - i); out[i:i + m] += s[:m] * 0.5
        k += 1; tt += step
    return out
b = bed()
duck = 1 - 0.9 * np.exp(-((t - 21.9) / 0.9) ** 2) * (t > 20.8) * (t < 23.3)
quiet = 1 - 0.35 * ((t > 14.4) & (t < 20.8))
b *= duck * quiet * 0.11 * np.minimum(1, t / 0.8) * np.minimum(1, (DUR - t) / 1.2)
L += b; R += b

# --- bee buzz (sawtooth ~190 Hz with fast tremolo; level follows the story)
def buzz(base, wob):
    ph = 2 * np.pi * np.cumsum(base * (1 + 0.04 * np.sin(2 * np.pi * wob * t) + 0.02 * np.sin(2 * np.pi * 6.3 * t))) / SR
    s = (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.6 + np.sin(ph * 2) * 0.3 + np.sin(ph * 3) * 0.2
    return lp(s * (0.6 + 0.4 * np.sin(2 * np.pi * 52 * t)), 2600)
bz = buzz(185, 1.7) * env_keys([(0, 0), (4.0, 0), (4.4, .35), (7.5, .55), (9, .75), (11.5, 1.0), (13.8, .85), (15.5, .7), (16.8, .22), (20.0, .2), (20.5, .5), (20.84, .7), (20.9, 0)])
pan = np.sin(2 * np.pi * t / 5.0) * 0.5
L += bz * 0.16 * (1 - np.maximum(pan, 0)); R += bz * 0.16 * (1 + np.minimum(pan, 0))
bz2 = buzz(212, 2.3) * env_keys([(0, 0), (33.2, 0), (35.5, .25), (38, .3), (40, .1)])
L += bz2 * 0.1; R += bz2 * 0.1

# --- footsteps while he walks in
for st in np.arange(0.5, 3.9, 0.36):
    n = int(0.12 * SR); s = lp(rng.standard_normal(n), 380) * np.exp(-np.linspace(0, 9, n)) * 9
    add(s, st, 0.5, pan=0.1 if int(st / 0.36) % 2 else -0.1)
# --- birds
def chirp(f0, f1, dur):
    n = int(dur * SR); x = np.linspace(0, 1, n); f = f0 + (f1 - f0) * x ** 0.7
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x) ** 1.5
for tc in [0.9, 1.15, 2.2, 2.35, 2.5, 38.0, 38.2, 39.2, 39.4]:
    add(chirp(3200 + rng.random() * 800, 4800 + rng.random() * 600, 0.09), tc, 0.07, pan=rng.random() - .5)
# --- the sting: a sharp prick, a thud and a comic "boing" while he hops
n = int(0.5 * SR); x = np.arange(n) / SR
add(np.sin(2 * np.pi * (2600 - 1800 * x / 0.5) * x) * np.exp(-x * 9), 20.9, 0.55)
add(lp(rng.standard_normal(n), 300) * np.exp(-x * 14) * 6, 20.86, 0.9)
for hop, f0 in [(21.1, 330), (21.9, 300), (22.65, 280), (23.35, 260)]:
    n = int(0.28 * SR); x = np.arange(n) / SR
    add(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2.2 * x / 0.28 * np.exp(-x * 8))) / SR) * np.exp(-x * 7), hop, 0.2)
# the bee drops: small descending "plink"
for tt_, f in [(21.7, 880), (22.0, 698), (22.3, 523), (22.6, 392)]:
    n = int(0.18 * SR); add(tri(2 * np.pi * f * np.arange(n) / SR) * adsr(n, .004, .12), tt_, 0.16)
add(lp(rng.standard_normal(int(.12 * SR)), 500) * np.exp(-np.linspace(0, 10, int(.12 * SR))) * 6, 21.65, 0.5)   # lands in the grass
# --- the card scrapes the stinger out
n = int(0.75 * SR); x = np.linspace(0, 1, n)
add(lp(rng.standard_normal(n), 3500) * np.sin(np.pi * x) ** 2 * 0.9, 29.55, 0.35)
n = int(0.12 * SR); x = np.arange(n) / SR
add(np.sin(2 * np.pi * (1500 + 4000 * x / 0.12) * x) * np.exp(-x * 25), 30.25, 0.3)
# --- the ice pack: three glassy chimes
for tt_, f in [(33.45, 1318), (33.62, 1568), (33.8, 2093)]:
    n = int(0.9 * SR); x = np.arange(n) / SR
    add((np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * 4.5), tt_, 0.1)
# --- a happy little rising phrase as he looks at the other bee
for tt_, f in [(37.4, 523), (37.65, 659), (37.9, 784), (38.2, 1047)]:
    n = int(0.3 * SR); add(tri(2 * np.pi * f * np.arange(n) / SR) * adsr(n, .005, .2), tt_, 0.14)

m = max(np.abs(L).max(), np.abs(R).max())
sig = np.tanh(np.stack([L, R], 1) * 1.6) * 0.9            # soft limiter: the sting thud peaks, the bed stays audible
pcm = (sig * 32767).astype('<i2')
print('rms', round(float(np.sqrt((sig ** 2).mean())), 3))
with wave.open('ari-sokmasi.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote ari-sokmasi.wav', round(m, 3))
