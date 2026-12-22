"""Hagia Sophia, 532 to 2024: the whole soundtrack from code. No samples, no recordings, no models.
Run:  nice -n 15 .venv/bin/python score.py     (numpy, scipy, ffmpeg; 4 processes)
Writes score.wav, stem_music.wav, stem_effects.wav (they sum to score.wav), with --preview a preview.mp4, and dry buses in .bus/ for check.py."""
import os
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '1'
import sys, subprocess, time, numpy as np
from multiprocessing import Pool
from scipy.signal import fftconvolve, lfilter, resample_poly, butter, sosfilt, stft, istft
from scipy.ndimage import minimum_filter1d, maximum_filter1d, gaussian_filter1d
from scipy.io import wavfile
from scipy.fft import rfft, irfft, next_fast_len
from scipy.special import expit
from functools import lru_cache

# ------------------------------------------------------------------ CUES (seconds). Move an event here only.
CUE = dict(             # picture: 2040 frames at 30 fps, see SHOTS.md
    end=68.0,
    roof=5.6,          # burning roof falls in
    build=8.0,         # first hammer; the 8 bar rhythm stretches from here to `dome`
    dome=17.4,         # f522, construction ends, first dome closed
    hush=19.7,         # everything drops away
    crack=21.0,        # f630, first crack and tremor
    fall=23.97,        # f719, semi-dome lets go
    domefall=24.37,    # f731, the dome follows
    impact=26.23,      # f787, first pieces hit the floor
    heavy=(26.67, 28.67),  # f800 to 860, heaviest impacts
    dust=29.0,         # f870, dust hides everything
    clear=31.1,        # f933, dust gone
    inside=29.0,       # FIXED interior block 29 to 47: choir times are offsets from this
    ring=32.4,         # camera drops through the open ring, reverb opens
    door=45.4,         # out through the west door into daylight
    rise=48.0,         # minarets rise; 8 bars from here to `dusk`
    minarets=(48.6, 49.6, 50.9),
    dusk=61.8,         # f1854, 2024
    ferries=(62.6, 65.3),
    last=64.0,         # last low note, swelling into full floodlights (f1950 = 65.0), then ringing out
)
# ------------------------------------------------------------------ MIX: bus -> (stem, measured from, to, LUFS there)
MIX = dict(
    fire=('fx', 0, 6, -19), timber=('fx', 0, 7, -18), wind=('fx', 9, 20, -37), tools=('fx', 12, 17.4, -23),
    ropes=('fx', 9, 20, -28), cracks=('fx', CUE['crack'], CUE['fall'], -20), fall=('fx', *CUE['heavy'], -10.5), dust=('fx', CUE['dust'] - .8, CUE['dust'] + 1.2, -23),
    inner=('fx', 30, 33, -27), day=('fx', 47, 58, -25), sea=('fx', 62.5, 66.5, -24.5),
    low=('mus', 34, 45, -23), strings1=('mus', 11, 19.5, -20), pulse=('mus', 11, 17.4, -20.5),
    choir_low=('mus', 35, 45, -16.8), choir_high=('mus', 35, 45, -18.3), strings2=('mus', 49, 61, -20), harp=('mus', 49, 61, -23),
    coda=('mus', 64, 67, -20.5),
)
TARGET_LUFS, CEILING_DB = -14.0, -1.4

SR = 48000; N = int(CUE['end'] * SR); HERE = os.path.dirname(os.path.abspath(__file__)); I0 = CUE['inside']
NB = 6; BAR1 = (CUE['dome'] - CUE['build']) / NB; BAR2 = (CUE['dusk'] - CUE['rise']) / 8
db = lambda x: 10 ** (x / 20); hz = lambda m: 440 * 2 ** ((np.asarray(m, float) - 69) / 12)

# ------------------------------------------------------------------ helpers
def curve(*pts, n=N, sr=SR):
    """smooth automation through (time, value) points, no corners"""
    t = np.arange(n) / sr; x = np.array([p[0] for p in pts], float); y = np.array([p[1] for p in pts], float)
    i = np.clip(np.searchsorted(x, t) - 1, 0, len(x) - 2); u = np.clip((t - x[i]) / (x[i + 1] - x[i]), 0, 1)
    return y[i] + (y[i + 1] - y[i]) * (3 * u * u - 2 * u ** 3)
def wob(n, rate, r, sr=SR):
    """smooth random curve, unit variance, moving about `rate` times a second"""
    k = max(8, int(n / sr * rate * 2) + 6); g = gaussian_filter1d(r.normal(size=k), .8); g /= g.std() + 1e-9
    m = min(n, k * 12); x = np.linspace(2, k - 3, m); i = x.astype(int); u = x - i; y = g[i] + (g[i + 1] - g[i]) * (3 * u * u - 2 * u ** 3)
    return y if m == n else np.interp(np.linspace(0, m - 1, n), np.arange(m), y)
def noise(n, shape, r, sr=SR):
    """white noise shaped by a magnitude function of frequency"""
    m = next_fast_len(max(n, 64), True); X = rfft(r.standard_normal(m, np.float32)); f = np.fft.rfftfreq(m, 1 / sr); f[0] = 1
    y = irfft(X * shape(f), m)[:n].astype(float); return y / (y.std() + 1e-12)
band = lambda lo, hi, tilt=0.: (lambda f: (f / lo) ** tilt / np.sqrt((1 + (lo / f) ** 6) * (1 + (f / hi) ** 6)))
def add(buf, sig, t, g=1., pan=0.):
    """mix a mono (panned) or stereo event into buf"""
    i = int(t * SR); a = max(0, -i); i = max(i, 0); s = sig[a:a + max(0, len(buf) - i)]
    if s.ndim == 1: th = (pan + 1) * np.pi / 4; s = np.stack([s * np.cos(th), s * np.sin(th)], 1) * 1.414
    buf[i:i + len(s)] += g * s
def modal(fs, amps, t60, dur, r, click=.3, ctau=.002, sr=SR):
    """struck object: decaying modes plus a short contact noise"""
    t = np.arange(int(dur * sr)) / sr; y = sum(a * np.exp(-6.9 * t / d) * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a, d in zip(fs, amps, t60))
    y = y + click * r.normal(size=len(t)) * np.exp(-t / ctau); return y * np.minimum(1, t / .0004) * np.minimum(1, (dur - t) / .01)
def lp(x, f, o=2): return sosfilt(butter(o, f, fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
stereo = lambda: np.zeros((N, 2))
rng = lambda s: np.random.default_rng(s)

# ------------------------------------------------------------------ rooms: impulse responses from decaying noise
def room(rt, pre, build, seed, dome=0.):
    """rt: {band Hz: RT60}. Diffuse noise per octave with its own decay, a slow build up, sparse early reflections."""
    r = rng(seed); L = next_fast_len(int((max(rt.values()) * 1.15 + .2) * SR), True); t = np.arange(L) / SR; out = np.zeros((L, 2))
    f = np.fft.rfftfreq(L, 1 / SR); f[0] = 1; fc = sorted(rt)
    for c in range(2):
        X = rfft(r.normal(size=L))
        for b in fc:
            w = np.exp(-.5 * (np.log2(f / b) / .42) ** 2)
            if b == fc[-1]: w[f > b] = 1 / (1 + (f[f > b] / b / 1.6) ** 4)
            out[:, c] += irfft(X * w, L) * np.exp(-6.908 * t / rt[b])
        out[:, c] *= 1 - np.exp(-t / build)
        for _ in range(26):
            k = int(r.uniform(.012, .16) * SR); out[k, c] += r.choice([-1, 1]) * 2.2 * np.exp(-k / SR / .08)
        if dome:                                            # soft echoes focused by the dome, about 50 m up
            for e in (.21, .30, .335, .47): out[int(e * SR):int(e * SR) + 2400, c] += dome * r.normal(size=2400) * np.hanning(2400)
    p = int(pre * SR); out = np.vstack([np.zeros((p, 2)), out]); return out / np.sqrt((out ** 2).sum(0).mean())
RT_SOPHIA = {63: 9.5, 125: 10.6, 250: 11.0, 500: 10.8, 1000: 9.8, 2000: 7.2, 4000: 4.2, 8000: 1.9}
@lru_cache
def ir(name):
    if name == 'sophia': return room(RT_SOPHIA, .035, .06, 1, .5)
    if name == 'hall': return room({125: 2.6, 250: 2.7, 500: 2.6, 1000: 2.4, 2000: 2.0, 4000: 1.4, 8000: .8}, .02, .015, 2)
    return room({125: .8, 250: .9, 500: .9, 1000: .9, 2000: .7, 4000: .5, 8000: .3}, .03, .02, 3)       # 'open': streets and walls
def wet(x, name, send=None):
    y = x if send is None else x * send[:, None]; h = ir(name)
    return np.stack([fftconvolve(y[:, c], h[:, c])[:N] for c in range(2)], 1)

# ------------------------------------------------------------------ singers and bowed strings: one additive source/filter engine
# formants per voice and vowel: (frequency, level dB, bandwidth)
VOW = dict(
    bass=dict(u=[(330, 0, 70), (640, -13, 80), (2300, -34, 160), (2650, -32, 180)], o=[(400, 0, 70), (760, -9, 80), (2350, -26, 150), (2700, -26, 170)],
              a=[(600, 0, 90), (1040, -6, 100), (2350, -18, 150), (2700, -19, 170)]),
    tenor=dict(u=[(350, 0, 70), (680, -13, 80), (2600, -30, 170), (3000, -30, 190)], o=[(420, 0, 75), (820, -8, 90), (2600, -22, 160), (2950, -23, 180)],
               a=[(660, 0, 90), (1100, -6, 100), (2650, -17, 160), (3000, -18, 180)]),
    alto=dict(u=[(370, 0, 80), (760, -12, 90), (2600, -34, 200), (3500, -40, 220)], o=[(470, 0, 80), (860, -8, 100), (2750, -26, 190), (3500, -34, 220)],
              a=[(760, 0, 100), (1180, -5, 110), (2800, -22, 190), (3600, -32, 220)]),
    sop=dict(u=[(390, 0, 90), (800, -12, 100), (2750, -36, 220), (3800, -42, 250)], o=[(500, 0, 90), (900, -8, 110), (2850, -28, 210), (3850, -36, 250)],
             a=[(820, 0, 110), (1250, -5, 120), (2950, -23, 210), (3900, -32, 250)]))
CR = 400; VR = 24000                                        # control rate, voice sample rate (upsampled at the end)
def one(notes, kind, seed, attack=.7, release=.9, vib=1., breath=1., loose=1.):
    """one performer. notes: (start, dur, midi, loudness 0..1, vowel) joined legato. Returns (start time, mono at SR)."""
    r = rng(seed); sing = kind in VOW; late = r.uniform(0, .22 if sing else .16) * loose; t0 = notes[0][0] - .6; t1 = notes[-1][0] + notes[-1][1] + release + .3
    n = int((t1 - t0) * CR); t = np.arange(n) / CR + t0; tune = r.normal(0, 6 if sing else 5) / 100
    pitch = np.full(n, float(notes[0][2])); vel = np.full(n, float(notes[0][3])); vd = np.zeros(n); keys = 'uoa'
    vow = np.zeros((n, 3)); vow[:, keys.index(notes[0][4])] = 1; swell = np.ones(n)
    for j, (s, d, m, v, w) in enumerate(notes):
        s2 = s + late + r.normal(0, .025) * loose; g = r.uniform(.045, .085) if sing else .03
        if j: u = expit((t - s2) / (g / 2.2)); pitch += (m - notes[j - 1][2]) * u
        if j: u = expit((t - s2) / .16); vel += (v - notes[j - 1][3]) * u; k = np.zeros(3); k[keys.index(w)] = 1; vow += (k - vow) * u[:, None]; swell *= 1 - (.10 if sing else .28) * np.exp(-((t - s2) / (.07 if sing else .045)) ** 2)   # a slight break between notes
        q = (t - s2) / d; h = (q >= 0) & (q <= 1); vd[h] = np.clip((t[h] - s2 - .12) / .5, 0, 1); swell[h] *= 1 + .16 * np.sin(np.pi * q[h]) ** 2
    vd = gaussian_filter1d(vd, CR * .06); swell = gaussian_filter1d(swell, CR * .05); s0 = notes[0][0] + late
    rate = r.uniform(4.7, 5.9) + .25 * wob(n, .7, r, CR); depth = (r.uniform(.26, .50) if sing else .13) * vib * (1 + .3 * wob(n, .5, r, CR)); ph = 2 * np.pi * np.cumsum(rate) / CR + r.uniform(0, 6)
    pitch += tune + depth * vd * np.sin(ph) + .07 * wob(n, .6, r, CR) + .025 * wob(n, 12, r, CR)
    if sing: pitch -= r.uniform(.15, .5) * np.exp(-np.clip(t - s0, 0, None) / .16)                                   # scoop into the first note
    te = notes[-1][0] + notes[-1][1] + r.uniform(-.1, .2) * loose; at = attack * r.uniform(.75, 1.3)
    env = np.clip((t - s0) / at, 0, 1); env = env * env * (3 - 2 * env); e = np.clip((te + release - t) / release, 0, 1); env = env * e * e * (3 - 2 * e)
    loud = np.clip(vel * swell, .02, 1.1); amp = env * loud * db(.8 * wob(n, 5, r, CR) + .5 * wob(n, .8, r, CR)) * (1 + .06 * vd * np.sin(ph + 1))
    f0 = hz(pitch); nv = int(n * VR / CR); tc = np.arange(nv) * CR / VR; ci = np.arange(n); theta = 2 * np.pi * np.cumsum(np.interp(tc, ci, f0)) / VR
    if sing:
        T = np.array([[VOW[kind][w][i] for i in range(4)] for w in 'uoa'], float); F = np.einsum('nv,vip->nip', vow, T); size = r.normal(1, .035)
        F[:, :, 0] *= size * (1 + .012 * wob(n, 1.5, r, CR))[:, None]; F[:, 0, 0] = np.maximum(F[:, 0, 0], 1.03 * f0)   # high voices open the jaw: F1 follows the note
        F[:, 1, 0] = np.maximum(F[:, 1, 0], F[:, 0, 0] * 1.35); G = db(F[:, :, 1]); G[:, 2:] *= r.uniform(1., 2.1)
        def shape(f, i=slice(None)):
            y = 0
            for q in range(4): x = f / F[i, q, 0]; b = F[i, q, 2] / F[i, q, 0]; y = y + G[i, q] * b / np.sqrt((1 - x * x) ** 2 + (x * b) ** 2)
            y = y + .28 / (1 + (f / (1.3 * f0[i])) ** 4); return y * (1 + (f / 900) ** 2) ** (-.38 * (1 - loud[i]))                # softer singing is darker
        top = 6500
    else:
        body = [(r.normal(m, m * .04), g, w) for m, g, w in ((210, .8, .25), (290, .9, .2), (460, 1., .25), (760, .7, .3), (1200, .6, .35), (2600, .75, .5))]
        def shape(f, i=slice(None)):
            y = .35 + sum(g * np.exp(-.5 * (np.log2(f / m) / w) ** 2) for m, g, w in body)
            return y * (150 / (f + 100)) * (1 + (f / 1100) ** 2) ** (-.35 - .5 * (1 - loud[i]))
        top = 7000
    y = np.zeros(nv, np.float32); z = np.exp(1j * theta).astype(np.complex64); zk = np.ones(nv, np.complex64); ramp = (np.arange(VR // CR, dtype=np.float32) / (VR // CR))[None]; lead = r.uniform(0, 6.28, 200).astype(np.float32)
    for k in range(1, int(top / f0.min()) + 1):
        zk *= z; a = shape(k * f0) * amp * np.clip((top * 1.25 - k * f0) / 1500, 0, 1)
        a = a * (1 + .10 * wob(n, 4, r, CR)); a = a.astype(np.float32)[:, None]; y += (a + np.diff(a, axis=0, append=a[-1:]) * ramp).ravel() * (zk.real * np.cos(lead[k]) - zk.imag * np.sin(lead[k]))
    # breath or bow noise through the same tract, pulsing with the glottis, stronger at the onset
    hop = VR // CR * 2; f, tt, Z = stft(r.normal(size=nv), VR, nperseg=hop * 4, noverlap=hop * 3); idx = np.minimum((tt * CR).astype(int), n - 1)
    S = np.stack([shape(max(q, 60.), idx) * (min(1, q / 500)) ** .5 for q in f]); _, b = istft(Z * S, VR, nperseg=hop * 4, noverlap=hop * 3); b = np.resize(b, nv)
    air = amp * (1 + 1.5 * np.exp(-np.clip(t - s0, 0, None) / .35)) * (.55 if sing else .3) * breath
    if sing: air = air + .12 * breath * loud * np.exp(-.5 * ((t - s0 + .22) / .09) ** 2)                               # a quiet breath in, just before
    y += np.interp(tc, ci, air) * b * (1 + .5 * np.cos(theta)); return t0, resample_poly(y, SR // VR, 1)
def group(buf, notes, kind, count, seed, pan=(-.6, .6), g=1., **kw):
    for i in range(count):
        t0, y = one(notes, kind, seed * 100 + i, **kw); p = pan[0] + (pan[1] - pan[0]) * (i + .5) / count
        add(buf, y, t0, g / np.sqrt(count), p); add(buf, y, t0 + .0004 * abs(p) + .011 + .004 * i, .25 * g / np.sqrt(count), -p)  # a little of the opposite side

# ------------------------------------------------------------------ plucked strings and drums
def pluck(m, dur, r, bright=.5, tau=1.):
    f = hz(m); t = np.arange(int(dur * SR)) / SR; y = np.zeros(len(t)); at = r.uniform(.17, .23)
    for k in range(1, min(28, int(9000 / f)) + 1):
        fk = f * k * np.sqrt(1 + 1.2e-4 * k * k); y += np.sin(np.pi * k * at) / k ** (1.7 - .7 * bright) * np.exp(-t * (1.6 + .55 * k + f / 260) / tau) * np.sin(2 * np.pi * fk * t + r.uniform(0, .5))
    c = noise(1200, band(300, 3000), r) * np.exp(-np.arange(1200) / 200); y[:1200] += .10 * c; return y * np.minimum(1, t / .0025) * np.minimum(1, (dur - t) / .05)
def drum(r, f=74, dur=.9, hit=.5):
    t = np.arange(int(dur * SR)) / SR; p = 2 * np.pi * np.cumsum(f * (1 + .55 * np.exp(-t / .025))) / SR
    y = np.sin(p) * np.exp(-t / .16) + .45 * np.sin(1.59 * p + 1) * np.exp(-t / .09) + .3 * np.sin(2.14 * p) * np.exp(-t / .07) + .2 * np.sin(3.6 * p) * np.exp(-t / .04)
    y += hit * .35 * noise(len(t), band(400, 2600), r) * np.exp(-t / .012); return np.tanh(1.6 * y) * np.minimum(1, t / .0015) * np.minimum(1, (dur - t) / .1)
def boom(f0, f1, dur, tau, drive, r):
    """deep hit; the saturation adds odd harmonics so small speakers still show it"""
    t = np.arange(int(dur * SR)) / SR; p = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .12)) / SR; e = np.exp(-t / tau)
    y = np.tanh(drive * e * (np.sin(p) + .35 * np.sin(2 * p + .7))) + .25 * e ** 1.5 * np.sin(4 * p); return y * np.minimum(1, t / .003) * np.minimum(1, (dur - t) / .3)

# ================================================================== EFFECT BUSES: each returns stereo at any level
def fire():
    r = rng(10); o = stereo(); c = CUE; life = curve((0, .75), (.07, 1.2), (.9, 1.2), (3, .75), (c['roof'] - .3, .75), (c['roof'] + .5, 1.2), (c['build'], .3), (c['build'] + 4, 0), (c['end'], 0))
    pre = int(1.4 * SR); n = int((c['build'] + 4.2) * SR)
    for ch in range(2):
        fl = db(2.2 * wob(n + pre, 7, r) + 1.6 * wob(n + pre, 1.6, r)); y = noise(n + pre, band(38, 210, -.6), r) * fl + .55 * noise(n + pre, band(220, 900, -.6), r) * db(3.2 * wob(n + pre, 9, r)) + .22 * noise(n + pre, band(900, 5200, -.7), r) * db(4 * wob(n + pre, 13, r))
        o[:n, ch] = y[pre:] * life[:n]; o[N - pre:, ch] = y[:pre] * .75 * np.linspace(0, 1, pre) ** 2
    for _ in range(620):                                    # embers snapping, heavy tailed in size
        t = r.uniform(0, c['build'] + 2.5); a = min(8, r.pareto(1.5) + .3) * np.interp(t, [0, c['build'] - 1, c['build'] + 2.5], [1, .5, .08]); f = r.uniform(900, 5200)
        add(o, modal([f, f * 1.7], [1, .5], [r.uniform(.004, .02)] * 2, .04, r, .8, .0008), t, .2 * a, r.uniform(-.9, .9))
    return .85 * o + .3 * wet(o, 'open')
def snap(r, size):
    """timber breaking: a run of splinters, then the beam's body"""
    y = np.zeros(int(.9 * SR)); k = r.integers(7, 15); ts = np.sort(r.uniform(0, .09 * size, k)); ts[0] = 0
    for i, t in enumerate(ts): s = modal(np.array([210, 390, 640, 1050, 1900, 3100]) * r.uniform(.8, 1.2) / size ** .6, [1, .8, .6, .5, .35, .2], np.array([.22, .17, .12, .08, .04, .03]) * size, .55, r, 1.3, .0025); j = int(t * SR); y[j:j + len(s)] += s * (1. if i == 0 else r.uniform(.25, .9)) * 1.
    return y
def timber():
    r = rng(11); o = stereo(); c = CUE
    for t, s, a, p in ((.05, 1.5, 1.5, -.2), (.42, .9, .8, .5), (.78, 1.2, 1., -.5), (1.7, .8, .5, .3), (2.6, 1.1, .7, -.4), (3.7, .9, .6, .6), (4.8, 1.3, .8, .1), (c['roof'] - .35, 1.2, 1., -.3), (c['roof'] - .1, 1.5, 1.2, .3)): add(o, snap(r, s), t, a, p)
    add(o, boom(95, 48, 2.2, .35, 2., r), .04, .9); add(o, boom(80, 38, 3, .55, 2.5, r), c['roof'], 1.5)
    for _ in range(38): t = c['roof'] + r.exponential(.55); add(o, snap(r, r.uniform(.4, 1.1)), t, .5 * np.exp(-(t - c['roof'])) * r.uniform(.3, 1), r.uniform(-.8, .8))
    o = lp(o, 9000); return o + .5 * wet(o, 'open')
def wind():
    r = rng(12); o = stereo(); c = CUE; e = curve((0, .5), (8, 1), (c['dome'], .9), (c['hush'], 1.), (c['crack'], .8), (c['fall'], .5), (c['ring'], .5), (c['ring'] + 2, 0), (c['door'], 0), (c['rise'], .9), (c['dusk'], .7), (c['end'], .5))
    for ch in range(2):
        g = wob(N, .35, r); a = noise(N, band(140, 420, -.5), r); b = noise(N, band(420, 1300, -.6), r); k = .5 + .5 * np.tanh(g); o[:, ch] = (a * (1 - .4 * k) + .7 * b * k) * db(3 * g) * e
    city = curve((0, .5), (7, .5), (12, 1), (c['dome'] + 1, 1.2), (c['hush'], .8), (c['crack'], .12), (c['fall'], 0), (c['end'], 0))
    return o + murmur(13, 14) * city[:, None]
def murmur(seed, k):
    """a crowd far away: many streams of noise with syllables, no words"""
    r = rng(seed); q = SR // 4; n = N // 4; o = np.zeros((n, 2))
    for _ in range(k * 2):
        f = r.uniform(260, 800); y = noise(n, lambda x: np.exp(-.5 * (np.log2(x / f) / .28) ** 2) + .35 * np.exp(-.5 * (np.log2(x / f / 2.4) / .22) ** 2), r, q)
        s = np.tanh(np.clip(wob(n, 3.6, r, q), 0, None) ** 1.5) * np.clip(.7 + .4 * wob(n, .4, r, q), 0, 1.3); p = (r.uniform(-.9, .9) + 1) * np.pi / 4; o[:, 0] += y * s * np.cos(p); o[:, 1] += y * s * np.sin(p)
    return resample_poly(o, 4, 1, axis=0)[:N] * .4
def chisel(r): f = r.uniform(2300, 3300); return modal([f, f * 1.47, f * 2.09, 620], [1, .6, .35, .5], [.07, .05, .03, .035], .14, r, .7, .0012)
def mallet(r): f = r.uniform(330, 520); return modal([f, f * 1.9, f * 2.8, f * 4.1], [1, .6, .35, .2], [.09, .06, .04, .02], .2, r, .5, .002)
def iron(r): f = r.uniform(1150, 1500); return modal([f, f * 2.32, f * 3.9, f * 5.3, 300], [.7, .5, .35, .2, .8], [.30, .22, .14, .08, .05], .4, r, .7, .0015)
def tools():
    r = rng(14); o = stereo(); c = CUE; s = BAR1 / 8         # grid of eighth notes under the music, played by people
    hits = dict(mallet=[0, 4], chisel=[2, 3, 6], iron=[0], chisel2=[1, 5, 7]); start = dict(mallet=0, chisel=1.5, iron=3, chisel2=4.5); fn = dict(mallet=mallet, chisel=chisel, iron=iron, chisel2=chisel); pan = dict(mallet=-.35, chisel=.5, iron=-.05, chisel2=-.7); lev = dict(mallet=1., chisel=.42, iron=.55, chisel2=.36)
    for b0 in range(NB):
        b = b0 * 8 / NB
        for k, v in hits.items():
            if b + .01 < start[k] - .5: continue
            for h in v: add(o, fn[k](r), c['build'] + b0 * BAR1 + h * s + r.normal(0, .007), lev[k] * r.uniform(.65, 1.1) * min(1, .5 + (b - start[k] + .5) * .25) * (.7 + .05 * b), pan[k] + r.normal(0, .05))
    far = stereo()
    for _ in range(120): t = c['build'] - .5 + (c['dome'] + .6 - c['build']) * r.beta(1.7, 1.15); add(far, (chisel, mallet, iron)[r.integers(3)](r), t, r.uniform(.1, .4), r.uniform(-.95, .95))
    o += lp(far, 3200); return .8 * o + .5 * wet(o, 'open')
def creak(r, dur, f=28, tone=420):
    """rope and wood under load: stick-slip pulses through wooden resonances"""
    n = int(dur * SR); rate = f * db(4 * wob(n, 2.2, r)); p = np.cumsum(rate) / SR; k = np.flatnonzero(np.diff(np.floor(p)) > 0); x = np.zeros(n); x[k] = r.uniform(.4, 1, len(k)); y = 0
    for q, g in ((tone, 1), (tone * 1.63, .7), (tone * 2.7, .45), (tone * 4.4, .25)): w = 2 * np.pi * q / SR; a = np.exp(-np.pi * q / 14 / SR); y = y + g * lfilter([1 - a], [1, -2 * a * np.cos(w), a * a], x)
    return y / np.abs(y).max() * np.sin(np.pi * np.arange(n) / n) ** .7
def ropes():
    r = rng(15); o = stereo(); c = CUE
    for i in range(9): add(o, creak(r, r.uniform(.6, 1.3), r.uniform(20, 42), r.uniform(330, 620)), c['build'] + .4 + i * (c['dome'] - c['build']) / 9 + r.uniform(-.2, .2), .8, r.uniform(-.8, .8))
    for i in range(6):                                      # pulley wheel, a soft turning squeak
        n = int(.8 * SR); t = np.arange(n) / SR; f = r.uniform(620, 900) * (1 + .12 * np.sin(2 * np.pi * r.uniform(2.5, 4) * t) + .01 * wob(n, 30, r)); p = 2 * np.pi * np.cumsum(f) / SR
        add(o, (np.sin(p) + .4 * np.sin(2 * p) + .2 * np.sin(3 * p)) * np.clip(np.sin(2 * np.pi * 3.1 * t), 0, 1) ** 1.5 * np.hanning(n), c['build'] + 1.2 + i * (c['dome'] - c['build']) / 6.5, .16, r.uniform(-.7, .7))
    return o + .5 * wet(o, 'open')
def cracks():
    r = rng(16); o = stereo(); c = CUE; t = c['crack']; gap = .72; a = .4
    for _ in range(12): add(o, modal([800, 1500, 2900], [1, .6, .4], [.02] * 3, .05, r, .5, .001), c['crack'] - .75 + r.uniform(0, .7), .05 * r.uniform(.3, 1), r.uniform(-.4, .4))   # grit before it goes
    while t < c['impact'] - .05:
        z = r.uniform(.8, 1.2); y = modal(np.array([95, 160, 270, 480, 900, 1700]) * z, [1., 1, .8, .6, .5, .35], [.35, .25, .16, .09, .05, .03], .6, r, 1.6, .004)
        for _ in range(5): j = int(r.uniform(.004, .07) * SR); q = r.normal(size=700) * np.exp(-np.arange(700) / r.uniform(40, 160)); y[j:j + 700] += r.uniform(.3, 1) * q
        add(o, np.tanh(y), t, a * (1 if t < c['fall'] else .45), r.uniform(-.5, .5)); t += gap * r.uniform(.8, 1.2); gap = max(.15, gap * .84); a = min(1., a * 1.08)
    d = c['impact'] - c['crack'] - .1; n = int(d * SR); x = np.arange(n) / n; sw = (.4 + .3 * x) * np.minimum(1, (1 - x) / .08) * np.minimum(1, x / .01)      # tremor and groaning masonry
    add(o, (.7 * noise(n, band(40, 230, -.4), r) * (1 + .5 * wob(n, 9, r)) + creak(r, d, 15, 88)) * sw, c['crack'] + .05, .5)
    for _ in range(150): add(o, modal([(f := r.uniform(1200, 4200)), f * 1.6], [1, .5], [.02, .012], .05, r, .4, .001), c['crack'] + .3 + (c['impact'] - c['crack']) * r.beta(1.8, 1.), .12 * r.uniform(.2, 1), r.uniform(-.7, .7))   # trickling grit
    o = lp(o, 9000); return o + .45 * wet(o, 'open') + .1 * wet(o, 'sophia')
def fall():
    r = rng(17); o = stereo(); c = CUE; H, Z = c['heavy']; I = c['impact']; n = int((I - c['fall'] + .25) * SR); u = np.arange(n) / n
    add(o, (noise(n, band(60, 500, -.6), r) * u + .4 * noise(n, band(500, 2400, -.8), r) * u * (1 - u)) * u * np.minimum(1, (1 - u) / .15), c['fall'], .4)
    for t, f, g, tau in ((c['fall'], 92, .45, .3), (c['domefall'], 80, .6, .4), (I, 88, .9, .5), (H + .05, 86, 1.6, .8), (H + .42, 74, .8, .4), (H + .8, 100, 1., .5), (H + 1.22, 66, 1.1, .7), (H + 1.7, 82, .7, .4), (Z - .1, 70, .6, .6)): add(o, boom(f, f * .42, 3.6, tau, 3.2, r), t, g, r.uniform(-.2, .2))
    e = curve((0, 0), (I, 0), (I + .05, .55), (H, .6), (H + .12, 1.), (H + .9, .85), (Z, .5), (c['dust'] + .6, .16), (c['clear'], .03), (c['clear'] + 1.5, 0), (c['end'], 0))
    for ch in range(2): o[:, ch] += (noise(N, band(45, 380, -.5), r) * db(1.5 * wob(N, 6, r)) + .38 * noise(N, band(380, 3000, -.8), r) * e * db(2.5 * wob(N, 12, r))) * e
    for _ in range(760):                                    # rubble: many small stones, few big ones, thickest between the heavy cues
        dt = r.gamma(2.4, .62); size = min(6, 1 + r.pareto(1.8)); f = r.uniform(700, 2600) / size
        if dt < 5.5: add(o, modal([f, f * 1.58, f * 2.41, f * 3.3], [1, .7, .5, .3], np.array([.05, .035, .025, .015]) * size ** .7, .16, r, .8, .0015 * size), I + dt, .11 * size * np.exp(-max(0, dt - 2) / 1.2) * r.uniform(.3, 1), r.uniform(-.95, .95))
    return .85 * o + .4 * wet(o, 'open') + .22 * wet(o, 'sophia')
def dust():
    r = rng(18); o = stereo(); c = CUE; e = curve((0, 0), (c['impact'], 0), (c['dust'], 1), (c['clear'], .22), (c['ring'], .12), (c['ring'] + 1.5, 0), (c['end'], 0))
    for ch in range(2): o[:, ch] = (noise(N, band(250, 1400, -.7), r) * db(2 * wob(N, 1.5, r)) + .4 * noise(N, band(1400, 7000, -.8), r) * db(2 * wob(N, 5, r))) * e
    for _ in range(260): dt = r.exponential(1.5); f = r.uniform(1500, 5000); add(o, modal([f, f * 1.6], [1, .5], [.012, .008], .03, r, .5, .0007), c['dust'] - .6 + dt, .16 * np.exp(-dt / 2.5) * r.uniform(.2, 1), r.uniform(-1, 1))
    return o
def inner():
    """560 to 562: hammers of the second dome, more and more swallowed by the room; then only air and a few steps"""
    r = rng(19); d = stereo(); c = CUE
    for i, t in enumerate(np.arange(I0 + 1.0, I0 + 4.9, .43)): add(d, (mallet, chisel, mallet, iron)[i % 4](r), t + r.normal(0, .02), (.9, .4, .8, .4)[i % 4] * np.interp(t, [I0 + 1, I0 + 2.5, I0 + 5], [.4, 1, .35]), r.uniform(-.7, .7))
    for t in np.arange(I0 + 11.2, c['door'] - .3, .62): add(d, lp(modal([95, 210, 900], [1, .7, .15], [.06, .04, .02], .12, r, .4, .003), 1800), t + r.normal(0, .03), .35, r.uniform(-.5, .5))
    s = curve((0, 0), (I0, .1), (c['ring'] + .8, 1.), (c['door'], 1), (c['end'], 1)); o = d * (1 - .75 * s)[:, None] + 1.3 * wet(d, 'sophia', s)
    e = curve((0, 0), (I0 + 2, 0), (I0 + 6, 1), (c['door'] - 1, 1), (c['door'] + 1.5, 0), (c['end'], 0))
    for ch in range(2): o[:, ch] += .012 * noise(N, band(90, 500, -.8), r) * e * db(1.5 * wob(N, .4, r))
    return o * curve((0, 1), (c['door'] - .4, 1), (c['door'] + 2, 0), (c['end'], 0))[:, None]
def bird(r):
    """one short phrase of a small songbird"""
    y = np.zeros(int(1.1 * SR)); t0 = 0; f = r.uniform(2900, 4600); kind = r.integers(3)
    for _ in range(r.integers(3, 8)):
        d = r.uniform(.045, .12); n = int(d * SR); u = np.arange(n) / n; c = (f * (1.25 - .45 * u), f * (.9 + .35 * np.sin(np.pi * u)), f * (1 + .10 * np.sin(2 * np.pi * u * d * 38)))[kind]; p = 2 * np.pi * np.cumsum(c) / SR; j = int(t0 * SR)
        if j + n < len(y): y[j:j + n] += (np.sin(p) + .12 * np.sin(2 * p)) * np.sin(np.pi * u) ** 1.3 * r.uniform(.5, 1)
        t0 += d + r.uniform(.03, .09); f *= r.uniform(.94, 1.07)
    return y
def gull(r):
    """a herring gull like series of falling cries"""
    y = np.zeros(int(3.2 * SR)); t0 = 0; f = r.uniform(820, 1050)
    for i in range(r.integers(3, 7)):
        d = r.uniform(.26, .5) * (1.3 if i == 0 else 1); n = int(d * SR); u = np.arange(n) / n; p = 2 * np.pi * np.cumsum(f * (.82 + .5 * np.sin(np.pi * u ** .55) ** 1.4 - .16 * u) * (1 + .012 * wob(n, 45, r))) / SR; e = np.minimum(1, u / .12) * np.clip((1 - u) / .45, 0, 1) ** 1.2; j = int(t0 * SR)
        if j + n < len(y): y[j:j + n] += sum(g * np.sin(k * p + k) for k, g in ((1, .5), (2, 1), (3, .7), (4, .3), (5, .12))) * e * (1 + .25 * wob(n, 60, r)) * (1 - .08 * i)
        t0 += d + r.uniform(.05, .16)
    return y
def day():
    r = rng(20); o = stereo(); c = CUE
    for t in np.sort(r.uniform(c['door'] - .3, c['dusk'] + .5, 26)): add(o, bird(r), t, .34 * r.uniform(.25, 1), r.uniform(-.95, .95))
    for t, g, p in ((c['door'] + 1.4, .3, .6), (c['rise'] + 3.2, .24, -.7), (c['rise'] + 6.6, .34, .3), (c['rise'] + 9.6, .26, -.4)): add(o, lp(gull(r), 5000), t, g, p)
    o += murmur(21, 16) * curve((0, 0), (c['door'] - .8, 0), (c['door'] + 1.2, .9), (c['rise'] + 2, .55), (c['dusk'], .45), (c['dusk'] + 3, .15), (c['end'], .1))[:, None]
    for m in c['minarets']:                                 # stone set on stone as each minaret goes up
        for i in range(5): add(o, chisel(r) if i % 2 else mallet(r), m + i * BAR2 / 6 + r.normal(0, .012), .30 * (.6 + .1 * i), r.uniform(-.5, .5))
    return .8 * o + .6 * wet(o, 'open')
def sea():
    r = rng(22); o = stereo(); c = CUE; e = curve((0, 0), (c['dusk'] - 3, 0), (c['dusk'] + 1.5, 1), (c['end'] - 1.8, 1), (c['end'], .3)); n0 = int((c['dusk'] - 3) * SR); n = N - n0
    for ch in range(2):
        sw = .55 + .45 * np.sin(2 * np.pi * np.arange(n) / SR / 3.1 + ch * .8 + .5 * wob(n, .3, r)); o[n0:, ch] += noise(n, band(120, 600, -.8), r) * (.5 + .5 * sw) + .5 * noise(n, band(600, 5000, -.8), r) * sw ** 2.2
        o[n0:, ch] += .4 * noise(n, band(55, 160, -.5), r) * (1 + .35 * np.sin(2 * np.pi * 6.3 * np.arange(n) / SR))           # ferry engine far off
    o *= .5 * e[:, None]; h = stereo()
    for t, root, g, p in ((c['ferries'][0], 38, 1., -.5), (c['ferries'][1], 33, .7, .55)):                                  # two horns, tuned to the music
        d = 1.9; n = int(d * SR); x = np.arange(n) / SR; en = np.clip(x / .22, 0, 1) * np.clip((d - x) / .5, 0, 1); y = 0
        for f, q in ((hz(root), 1), (hz(root + 7), .7)): p0 = 2 * np.pi * np.cumsum(f * (1 + .004 * wob(n, 1.5, r) - .02 * np.exp(-x / .08))) / SR; y = y + q * sum(np.sin(k * p0 + k * k) * k ** -.7 / (1 + (k * f / 620) ** 3) for k in range(1, 14))
        add(h, y * en * en, t, .5 * g, p)
    o += lp(h, 900) * .5 + .8 * wet(lp(h, 900), 'hall')
    for t, g, p in ((c['dusk'] + .7, .22, -.6), (c['dusk'] + 3.3, .16, .7)): q = stereo(); add(q, lp(gull(r), 3500), t, g, p); o += q + .8 * wet(q, 'hall')
    return o

# ================================================================== MUSIC. D as centre; one theme (A D E F ...) foreshadowed by cellos, sung inside, remembered outside
CH1 = [(38, 57, 62, 65), (34, 58, 62, 65), (41, 57, 60, 65), (34, 58, 62, 65), (31, 58, 62, 67), (33, 57, 61, 64)]
CH2 = [(34, 58, 62, 65), (36, 55, 60, 64), (38, 57, 62, 65), (41, 57, 60, 65), (31, 58, 62, 67), (41, 57, 62, 65), (34, 58, 62, 65), (36, 55, 60, 67)]
def low():
    """the drone: D and A, slow beating, enough upper partials for small speakers"""
    r = rng(30); o = stereo(); c = CUE; e = curve((0, .4), (.5, .9), (4, .7), (c['build'], .55), (c['dome'], .7), (c['hush'], .25), (c['crack'] - .2, 0), (I0, 0), (c['ring'], .7), (I0 + 11, 1.1), (c['door'], .9), (c['rise'] + 1, .25), (c['dusk'], .3), (c['last'], .3), (c['end'], .4)); t = np.arange(N) / SR
    q = SR // 4; n = N // 4; o = np.zeros((n, 2))            # nothing here lies above 3 kHz: made at 12 kHz
    for m, g in ((26, .5), (38, 1.), (45, .5), (50, .22)):
        for ch in range(2):
            for d in (-.05, .035): p = 2 * np.pi * np.cumsum(hz(m + d + .03 * wob(n, .2, r, q))) / q; o[:, ch] += g * sum(np.sin(k * p + r.uniform(0, 6)) * k ** -1.25 * db(1.5 * wob(n, .3, r, q)) for k in (1, 2, 3, 4, 5, 6))
    o = resample_poly(np.tanh(.35 * o), 4, 1, axis=0) * e[:, None]; return .7 * o + .5 * wet(o, 'hall')
def strings1():
    o = stereo(); c = CUE; b = c['build']; q = BAR1; kw = dict(loose=.5)
    group(o, [(0.0, 3, 38, .85, 'o'), (3, 2.6, 39, .9, 'o'), (5.6, 3, 38, .7, 'o')], 'vc', 3, 40, (-.1, .5), 1.1, attack=.12, **kw)
    group(o, [(0.2, 2.8, 50, .6, 'o'), (3, 1.4, 51, .85, 'o'), (4.4, 1.2, 53, .95, 'o'), (5.6, 2.6, 50, .55, 'o')], 'va', 4, 41, (-.4, .4), .9, attack=.6, **kw)
    group(o, [(0.3, 2.7, 57, .5, 'o'), (3, 2.6, 58, .8, 'o'), (5.6, 2.8, 57, .4, 'o')], 'vn', 4, 42, (-.7, .1), .6, attack=1., vib=1.4, **kw)
    D = c['dome']; W = c['hush'] - D
    bass = [(b + i * q, q, h[0] + (12 if h[0] < 36 else 0), .34 + .107 * i, 'o') for i, h in enumerate(CH1)] + [(D, W, 38, .8, 'o')]; group(o, bass, 'vc', 3, 43, (.1, .6), 1., attack=.5, **kw)
    for v in (1, 2, 3): group(o, [(b + i * q, q, h[v], .3 + .107 * i, 'o') for i, h in enumerate(CH1)] + [(D, W / 2, (0, 57, 62, 66)[v], .9, 'o'), (D + W / 2, W / 2, (0, 59, 62, 67)[v], .5, 'o')], 'va', 2, 43 + v, (-.5 + .2 * v, .1 + .2 * v), .55, attack=2., **kw)
    M = [(0, 1, 57), (1, .5, 62), (1.5, .5, 64), (2, 1, 65), (3, .5, 69), (3.5, .5, 70), (4, .5, 67), (4.5, .5, 70), (5, 1, 73)]
    mel = [(b + x * q, d * q, m, .34 + .107 * x, 'o') for x, d, m in M] + [(D, W * .55, 74, 1., 'o'), (D + W * .55, W * .45, 69, .5, 'o')]
    group(o, [(a, d, m - 12, v, w) for a, d, m, v, w in mel], 'vc', 4, 48, (0, .6), 1.05, attack=.5, **kw); group(o, mel[4:], 'vn', 6, 49, (-.8, 0), 1.15, attack=.9, vib=1.5, **kw)
    group(o, [(D + 1, c['crack'] - D - 1.2, 86, .35, 'o')], 'vn', 2, 50, (-.3, .3), .12, attack=1.2, release=.8, **kw)         # one thin high note left hanging over the hush
    duck = curve((0, 1), (c['hush'] - .3, 1), (c['hush'] + .75, .10), (c['crack'] + .3, 0), (c['end'], 0)); u = stereo(); a, z = c['crack'] + .5, c['fall'] - .1; k = (z - a) / 3
    group(u, [(a, k, 38, .15, 'o'), (a + k, k, 39, .4, 'o'), (a + 2 * k, k, 41, .8, 'o')], 'vc', 3, 51, (-.3, .3), .55, attack=1.2, release=.35, **kw); group(u, [(a + k, k, 50, .2, 'o'), (a + 2 * k, k, 51, .7, 'o')], 'va', 3, 52, (-.5, .5), .4, attack=1., release=.35, **kw)
    return (.75 * o + .55 * wet(o, 'hall')) * duck[:, None] + 2.4 * u + 1.1 * wet(u, 'hall')
def pulse():
    """plucked ostinato and frame drums that gain layers every two bars"""
    r = rng(31); o = stereo(); d = stereo(); c = CUE; q = BAR1; s = q / 8
    for b0, h in enumerate(CH1):
        b = b0 * 8 / NB; bt = c['build'] + b0 * q
        for i in range(8):
            t = bt + i * s + r.normal(0, .004); m = (h[0] + 12, h[1], h[2], h[1], h[3], h[1], h[2], h[1])[i]; a = (1, .5, .65, .5, .8, .5, .65, .55)[i]
            if b == 0 and i % 2: continue
            add(o, pluck(m, 1.4, r, .35 + .05 * b), t, a * (.45 + .07 * b), -.35 + .1 * (i % 3))
            if b >= 4: add(o, pluck(m + 12, 1.1, r, .5), t, .28 * a * (.5 + .12 * (b - 4)), .5)
        for i, a, lvl in ((0, 1., 0), (3, .5, 2), (6, .7, 2), (4, .5, 4), (5, .35, 5), (7, .45, 5), (1, .25, 6), (2, .35, 6)):
            if b >= lvl: add(d, drum(r, 72 if i in (0, 6) else 118, hit=.6), bt + i * s + r.normal(0, .004), a * (.35 + .09 * b), .15 if i in (0, 6) else -.3)
    add(d, drum(r, 60, 1.6), c['dome'], 1.2); add(o, pluck(38, 3, r, .6, 2.), c['dome'], 1.); add(o, pluck(50, 3, r, .6, 2.), c['dome'], .8)
    add(d, boom(75, 37, 3, .6, 1.6, r), c['dome'], .7); x = o + .75 * d; return .75 * x + .45 * wet(x, 'hall')
def ends(o, wetmix, near=1.):
    """the choir leaves through the door: direct sound first, the room's tail stays behind and fades slowly"""
    c = CUE; dry = curve((0, 1), (c['door'] - .6, 1), (c['door'] + 1.2, 0), (c['end'], 0)); w = wet(o, 'sophia'); tail = curve((0, 1), (c['door'] - .3, 1), (c['door'] + 1.6, .42), (c['rise'] + 1.5, .10), (c['rise'] + 5, 0), (c['end'], 0))
    return near * o * dry[:, None] + wetmix * w * tail[:, None]
def choir_low():
    o = stereo(); T = lambda x: I0 + x
    group(o, [(T(1.2), 7.2, 38, .5, 'u'), (T(8.4), 3.0, 38, .7, 'o')], 'bass', 3, 60, (-.1, .25), 1., breath=1.5, attack=1.92, release=1.2)
    group(o, [(T(8.9), 5.2, 38, .8, 'o'), (T(14.1), 2.5, 38, .6, 'u')], 'bass', 3, 61, (-.25, .1), 1., breath=1.5, attack=1.32, release=1.6)       # staggered breathing keeps the drone alive
    group(o, [(T(2.0), 3.4, 45, .4, 'u'), (T(5.4), 2.6, 45, .6, 'o'), (T(8.0), 1.5, 46, .75, 'o'), (T(9.5), 1.5, 48, .8, 'o'), (T(11), 1.5, 45, .85, 'a'), (T(12.5), 1.5, 43, .7, 'o'), (T(14), 2.5, 45, .55, 'u')], 'bass', 3, 62, (.1, .6), .9, breath=1.5, attack=1.80, release=1.6)
    group(o, [(T(3.6), 1.8, 50, .4, 'u'), (T(5.4), 2.6, 53, .55, 'o'), (T(8.0), 1.5, 53, .7, 'a'), (T(9.5), 1.5, 52, .8, 'a'), (T(11), 1.5, 53, .9, 'a'), (T(12.5), 1.5, 50, .7, 'o'), (T(14), 2.4, 54, .55, 'o')], 'tenor', 4, 63, (-.75, -.1), .8, breath=1.5, attack=1.68, release=1.6)
    group(o, [(T(4.6), 3.4, 57, .45, 'u'), (T(8.0), 1.5, 58, .7, 'o'), (T(9.5), 1.5, 55, .8, 'a'), (T(11), 1.5, 60, .9, 'a'), (T(12.5), 1.5, 58, .7, 'o'), (T(14), 2.3, 57, .5, 'u')], 'tenor', 4, 64, (.1, .8), .75, breath=1.5, attack=1.68, release=1.6)
    return ends(o, 1., .85)
SONG = [(5.3, 1.7, 69, .5, 'u'), (7.0, .5, 74, .62, 'o'), (7.5, .5, 76, .7, 'o'), (8.0, 1.5, 77, .8, 'a'), (9.5, .75, 76, .82, 'a'), (10.25, .75, 79, .9, 'a'), (11.0, 1.1, 81, 1., 'a'), (12.1, .4, 79, .85, 'a'), (12.5, .8, 74, .75, 'o'), (13.3, .7, 70, .62, 'o'), (14.0, 2.2, 69, .5, 'u')]
def choir_high():
    o = stereo(); T = lambda x: I0 + x; mel = [(T(a), *x) for a, *x in SONG]
    group(o, mel, 'sop', 7, 65, (-.65, .65), 1., breath=2., attack=1.7, release=2.)
    far = stereo(); group(far, mel, 'sop', 1, 66, (-.05, -.04), .3, breath=2.6, attack=1.8, release=2., vib=1.1, loose=.5)                                     # one voice, mostly heard as echo
    group(o, [(T(6.0), 2.0, 64, .45, 'u'), (T(8.0), 1.5, 62, .7, 'o'), (T(9.5), 1.5, 67, .8, 'a'), (T(11), 1.5, 65, .9, 'a'), (T(12.5), 1.5, 67, .7, 'o'), (T(14), 2.3, 66, .5, 'u')], 'alto', 5, 67, (-.8, .5), .9, breath=1.8, attack=1.7, release=1.9)
    return ends(o, 1.05, .55) + ends(far, .9, .1)
def strings2():
    o = stereo(); c = CUE; q = BAR2; b = c['rise']; kw = dict(loose=.6); p = b - c['door'] + .2
    M = [(0, .5, 62), (.5, .5, 65), (1, .5, 64), (1.5, .5, 67), (2, 1, 69), (3, .5, 72), (3.5, .5, 69), (4, .5, 70), (4.5, .5, 74), (5, 1, 69), (6, .5, 65), (6.5, .5, 70), (7, .5, 67), (7.5, .5, 64)]
    lv = lambda x: .45 + .45 * np.sin(np.pi * min(1, (x + 1.5) / 9.5)) ** 1.2
    group(o, [(b - p, p, 57, .4, 'o')] + [(b + x * q, d * q, m, lv(x), 'o') for x, d, m in M] + [(c['dusk'], 1.8, 66, .3, 'o')], 'vn', 7, 70, (-.8, .1), 1., attack=1.4, vib=1.5, release=1.4, **kw)
    group(o, [(b + x * q, d * q, m - 12, lv(x), 'o') for x, d, m in M[4:]] + [(c['dusk'], 1.8, 54, .3, 'o')], 'vc', 3, 71, (.1, .7), .7, attack=.8, release=1.4, **kw)
    group(o, [(b - p, p, 38, .4, 'o')] + [(b + i * q, q, h[0] + (12 if h[0] < 36 else 0), lv(i), 'o') for i, h in enumerate(CH2)] + [(c['dusk'], 2.2, 38, .35, 'o')], 'vc', 3, 72, (.2, .6), .9, attack=1.4, release=1.4, **kw)
    for v, e in ((1, 57), (2, 62), (3, 66)): group(o, [(b - p, p, e, .3, 'o')] + [(b + i * q, q, h[v], .85 * lv(i), 'o') for i, h in enumerate(CH2)] + [(c['dusk'], 2., e, .28, 'o')], 'va', 2, 72 + v, (-.5, .6), .5, attack=1.6, release=1.4, **kw)
    ch = stereo()                                           # the choir remembered, far behind
    for v, k in ((1, 'tenor'), (3, 'alto')): group(ch, [(b + i * q, q, h[v], .4 + .05 * i, 'o') for i, h in enumerate(CH2) if i >= 2] + [(c['dusk'], 1.5, (0, 57, 62, 66)[v], .35, 'u')], k, 3, 76 + v, (-.7, .7), .5, attack=1.5, release=1.6)
    return .75 * o + .6 * wet(o, 'hall') + .25 * ch + .5 * wet(ch, 'hall')
def harp():
    r = rng(32); o = stereo(); c = CUE; q = BAR2; s = q / 6
    for b, h in enumerate(CH2):
        for i, k in enumerate((h[0] + 12, h[1], h[2], h[3], h[2], h[1])): add(o, pluck(k, 1.8, r, .4, 1.5), c['rise'] + b * q + i * s + r.normal(0, .005), (.9, .5, .6, .7, .55, .45)[i] * np.interp(b, [0, 4, 7], [.6, 1, .7]), (-.4, -.1, .2, .5, .2, -.1)[i])
        if 1 <= b < 7:
            for i, a in ((0, .5), (3, .28)): add(o, drum(r, 76 if i == 0 else 110, hit=.35), c['rise'] + b * q + i * s, a, .1)
    for i, m in enumerate((50, 57, 62, 66, 69)): add(o, pluck(m, 3.5, r, .35, 2.4), c['dusk'] + i * .3, .6 - .07 * i, -.4 + .2 * i)
    return .7 * o + .5 * wet(o, 'hall')
def coda():
    """dusk: the theme's first three notes from one voice, then a single low D"""
    r = rng(33); o = stereo(); v = stereo(); c = CUE; L = c['last']; d = c['dusk']; e = c['end'] - L
    far = stereo(); group(far, [(d + .1, .9, 69, .4, 'u'), (d + 1.0, .8, 74, .48, 'o'), (d + 1.8, .9, 69, .3, 'u')], 'sop', 4, 80, (-.4, .4), .5, breath=2.4, attack=1.1, release=1.6)
    group(v, [(d + .4, L - d - .4, 57, .35, 'u'), (L, 2.4, 57, .3, 'u')], 'tenor', 3, 81, (-.6, .6), .45, breath=1.8, attack=1.2, release=1.4); group(v, [(L, 2.5, 38, .8, 'u')], 'bass', 5, 82, (-.4, .4), 1., breath=1.5, attack=.8, release=1.5)
    group(o, [(L, 2.4, 38, .7, 'o')], 'vc', 4, 83, (-.4, .4), 1., attack=.6, release=1.6); group(o, [(L, 2.2, 50, .3, 'o')], 'vc', 2, 84, (-.4, .4), .5, attack=.8, release=1.6)
    add(o, boom(60, float(hz(26)), e, 1.5, 1.3, r), L, .8); add(o, pluck(38, e, r, .4, 3.5), L, .9); add(o, pluck(26, e, r, .5, 3.5), L, .7)
    return .7 * o + .5 * wet(o, 'hall') + .5 * v + .5 * wet(v, 'sophia') + .06 * far + .5 * wet(far, 'sophia')

# ================================================================== loudness, limiter, mix
def kweight(x):
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
def power(k, a, b): return float((k[int(a * SR):int(b * SR)] ** 2).mean(0).sum()) + 1e-14
def lufs(x):
    k = np.cumsum(np.vstack([[0, 0], kweight(x) ** 2]), 0); w = int(.4 * SR); i = np.arange(0, len(x) - w, w // 4); p = ((k[i + w] - k[i]) / w).sum(1); L = -.691 + 10 * np.log10(p + 1e-14); p = p[L > -70]; g = p[-.691 + 10 * np.log10(p) > -.691 + 10 * np.log10(p.mean()) - 10]; return -.691 + 10 * np.log10(g.mean())
def limiter(x, ceil):
    """look-ahead gain curve on the 4x oversampled peak"""
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1); g = np.minimum(1, ceil / np.maximum(pk, 1e-9)); w = int(.005 * SR); g = minimum_filter1d(g, 2 * w + 1)
    red = (-20 * np.log10(g))[:len(g) // 48 * 48].reshape(-1, 48).max(1); a = np.exp(-1 / 90); rel = np.empty_like(red); s = 0.
    for i, v in enumerate(red.tolist()): s = v if v > s else a * s + (1 - a) * v; rel[i] = s
    h = np.hanning(2 * w + 1); rel = np.pad(np.repeat(maximum_filter1d(rel, 3), 48), (0, len(g) - len(red) * 48), 'edge'); return db(-fftconvolve(rel, h / h.sum(), 'same'))
def bus(name):
    t = time.time(); y = globals()[name](); stem, a, b, target = MIX[name]; y = hp(y, 24); y *= db(target - (-.691 + 10 * np.log10(power(kweight(y), a, b))))
    os.makedirs(HERE + '/.bus', exist_ok=True); np.save(f'{HERE}/.bus/{name}.npy', y.astype(np.float32)); return name, time.time() - t
def save(name, x): x = x + rng(9).triangular(-1, 0, 1, x.shape) / 2 ** 23; wavfile.write(f'{HERE}/{name}.wav', SR, (np.clip(x, -1, 1) * (2 ** 31 - 256)).astype(np.int32))
def main():
    t = time.time(); names = [a for a in sys.argv[1:] if a in MIX] or list(MIX); order = sorted(names, key=lambda n: -dict(strings1=9, strings2=8, choir_low=7, choir_high=6, low=5).get(n, 1))
    with Pool(4) as p: print(' '.join(f'{n}:{s:.0f}s' for n, s in p.imap_unordered(bus, order, 1)), flush=True)
    st = dict(mus=stereo(), fx=stereo())
    for n, m in MIX.items(): st[m[0]] += np.load(f'{HERE}/.bus/{n}.npy')
    e = CUE['end']; st['mus'] *= curve((0, 1), (e - 1.2, 1), (e, .75))[:, None]; edge = curve((0, 0), (.003, 1), (e - .003, 1), (e, 0))[:, None]   # nearly level at both ends, so the film can loop
    for k in st: st[k] *= edge
    x = st['mus'] + st['fx']; g = 1.; lim = 1.
    for _ in range(4): lim = limiter(x * g, db(CEILING_DB)); g *= db(TARGET_LUFS - lufs(x * g * lim[:, None]))
    lim = limiter(x * g, db(CEILING_DB)); k = (g * lim)[:, None]; save('score', x * k); save('stem_music', st['mus'] * k); save('stem_effects', st['fx'] * k)
    print(f'gain {20 * np.log10(g):.1f} dB, most limiting {-20 * np.log10(lim.min()):.1f} dB, over 3 dB for {(lim < .708).mean() * CUE['end']:.2f} s, {time.time() - t:.0f} s')
    vid = HERE + '/../out/animatic.mp4'
    if '--preview' in sys.argv: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', HERE + '/score.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', HERE + '/preview.mp4'], check=True)
if __name__ == '__main__': main()
