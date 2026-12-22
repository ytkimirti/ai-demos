"""Measures the finished score and draws .check/*.png"""
import os, re, subprocess, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from score import *
from scipy.signal import spectrogram, sosfiltfilt, hilbert
D = HERE + '/.check'; os.makedirs(D, exist_ok=True)
_, x = wavfile.read(HERE + '/score.wav'); x = x / 2 ** 31
r = subprocess.run(['ffmpeg', '-nostats', '-i', HERE + '/score.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('ffmpeg:', ' '.join(re.findall(r'(?:I|LRA|Peak): +-?[\d.]+ \w+', r[r.rfind('Summary'):])))
K = lambda y, a, b: -.691 + 10 * np.log10(power(kweight(y), a, b)); B = {n: np.load(f'{HERE}/.bus/{n}.npy') for n in MIX}
mu, fx = (wavfile.read(f'{HERE}/stem_{n}.wav')[1] / 2 ** 31 for n in ('music', 'effects')); print('stems sum error', np.abs(mu + fx - x).max())
hp150 = lambda y: sosfiltfilt(butter(4, 150, 'high', fs=SR, output='sos'), y, axis=0)
print('phone (nothing under 150 Hz) LUFS: impact %.1f, drone %.1f, last note %.1f' % tuple(K(hp150(y), a, b) for y, a, b in ((x, 26.7, 28.7), (B['low'], 34, 45), (x, 64, 67))))
print('section        mix  music   fx  | <150Hz vs >150Hz dB')
for n, a, b in (('0-1', 0, 1), ('fire', 0, 7.5), ('build a', 8, 11), ('build b', 14, 17.4), ('dome', 17.4, 19.5), ('hush', 20.5, 20.98), ('cracks', 21, 23.9), ('falling', 24, 26.2), ('impact', 26.67, 28.67), ('dust', 28.7, 31), ('ring', 31, 34), ('up', 34, 38), ('peak', 38, 43), ('door', 43, 47), ('minarets', 48, 53), ('blue m', 53, 61), ('dusk', 61.8, 64), ('last', 64, 66.5), ('ring out', 66.5, 67.9)):
    s = x[int(a * SR):int(b * SR)]; h = hp150(s); print(f'{n:9s} {a:5.1f} {K(x, a, b):6.1f} {K(mu, a, b):6.1f} {K(fx, a, b):6.1f} | {10 * np.log10(((s - h) ** 2).mean() / (h ** 2).mean()):5.1f}')
print('LR corr', [round(np.corrcoef(x[int(a * SR):int(b * SR)].T)[0, 1], 2) for a, b in ((0, 8), (10, 17), (26, 29), (36, 45), (50, 60), (64, 67))])
# clicks: broadband jumps (energy over 9 kHz in 1 ms) against the local median, in music only, since effects contain intended transients
h = sosfiltfilt(butter(4, 9000, 'high', fs=SR, output='sos'), mu.mean(1)); e = np.sqrt((h[:N // 48 * 48].reshape(-1, 48) ** 2).mean(1)); from scipy.ndimage import median_filter
q = 20 * np.log10((e + 1e-6) / (median_filter(e, 201) + 1e-6)); i = np.argsort(-q)[:6]; print('music HF jumps (s, dB):', [(round(j / 1000, 2), round(q[j])) for j in i]); print('first/last sample', x[0], x[-1], 'max step', np.abs(np.diff(x, axis=0)).max())
lo = np.vstack([x[-SR:], x[:SR]]); print('loop, LUFS per 0.1 s around the join:', [round(K(lo, 1 + a / 10, 1.1 + a / 10)) for a in range(-8, 5)])
h = ir('sophia')[:, 0]
for f in (125, 500, 1000, 2000, 4000): s = sosfilt(butter(3, [f / 1.41, f * 1.41], 'band', fs=SR, output='sos'), h); c = 10 * np.log10(np.cumsum(s[::-1] ** 2)[::-1] / (s ** 2).sum()); a, b = np.argmax(c < -5), np.argmax(c < -35); print(f'T30 {f}: {2 * (b - a) / SR:.1f}s', end='  ')
print()
def life(y, f0, name):
    out = []
    for k in (1, 2, 3, 4): s = sosfiltfilt(butter(2, [f0 * k - 18, f0 * k + 18], 'band', fs=SR, output='sos'), y); a = np.abs(hilbert(s))[SR // 5:-SR // 5]; ph = np.unwrap(np.angle(hilbert(s)))[SR // 5:-SR // 5]; fi = np.diff(ph) * SR / 6.2832; w = a[1:] > np.median(a) * .5; out.append(f'{np.std(20 * np.log10(a + 1e-9)):.1f}dB/{1200 * np.log2(1 + np.std(fi[w]) / f0 / k):.0f}c')
    print(name, 'partials 1-4 level/pitch spread:', *out)
t = np.arange(int(1.4 * SR)) / SR; org = sum(np.sin(2 * np.pi * k * float(hz(77)) * (1 + d) * t + k) / k for k in (1, 2, 3, 4) for d in (0,)); life(org, float(hz(77)), 'one-rank organ'); j = int((I0 + 8.05) * SR)
sg = stereo(); mel = [(I0 + a, *q) for a, *q in SONG]; group(sg, mel, 'sop', 7, 65, (-.65, .65), 1., attack=1.7, release=2., breath=2.); life(sg[j:j + len(t)].mean(1), float(hz(77)), 'soprano section'); t0, s1 = one(mel, 'sop', 6600, vib=1.15); s1b = np.zeros(N); s1b[int(t0 * SR):int(t0 * SR) + len(s1)] = s1; life(s1b[j:j + len(t)], float(hz(77)), 'one soprano')
c = (B['choir_low'] + B['choir_high'])[int(35 * SR):int(45 * SR)].mean(1); P = np.abs(np.fft.rfft(c * np.hanning(len(c)))) ** 2; f = np.fft.rfftfreq(len(c), 1 / SR); print('choir octave dB:', {b: round(10 * np.log10(P[(f > b / 1.41) & (f < b * 1.41)].sum() / P.sum()), 1) for b in (62, 125, 250, 500, 1000, 2000, 4000, 8000)})
def spec(ax, y, a, b, lo, hi, n=8192, rng_db=75, logf=True):
    f, tt, S = spectrogram(y[int(a * SR):int(b * SR)], SR, nperseg=n, noverlap=n - (b - a) * SR // 1600 if n > (b - a) * SR // 1600 else 0, window='hann'); S = 10 * np.log10(S + 1e-16); m = (f >= lo) & (f <= hi); ax.pcolormesh(tt + a, f[m], S[m], vmin=S[m].max() - rng_db, vmax=S[m].max(), cmap='magma', shading='nearest', rasterized=True); logf and ax.set_yscale('log'); ax.set_ylim(lo, hi)
F, A = plt.subplots(4, 1, figsize=(16, 15), gridspec_kw=dict(height_ratios=[1.2, 1, 3, 3])); tt = np.arange(N) / SR
for ax, y, col in ((A[0], x, '#333'), (A[0], mu, '#d08020')): m = np.abs(y).max(1)[:N // 480 * 480].reshape(-1, 480).max(1); ax.fill_between(np.arange(len(m)) / 100, -m, m, color=col, lw=0)
for y, col, n in ((x, 'k', 'mix'), (mu, '#d08020', 'music'), (fx, '#2070b0', 'effects')): k = np.cumsum((kweight(y) ** 2).sum(1)); w = SR; i = np.arange(0, N - w, SR // 10); A[1].plot((i + w / 2) / SR, -.691 + 10 * np.log10((k[i + w] - k[i]) / w + 1e-9), color=col, label=n, lw=1.2)
A[1].set_ylim(-50, -5); A[1].grid(alpha=.3); A[1].legend(loc='lower right'); spec(A[2], x.mean(1), 0, 68, 30, 16000); spec(A[3], (B['choir_low'] + B['choir_high']).mean(1), 29, 50, 60, 7000, 6144, 65)
for a in A[:3]: a.set_xlim(0, 68)
plt.tight_layout(); plt.savefig(D + '/overview.png', dpi=62); plt.close()
F, A = plt.subplots(2, 2, figsize=(16, 10)); spec(A[0, 0], x.mean(1), 0, 3, 40, 14000, 1024, 70); spec(A[0, 1], x.mean(1), 19.5, 31.5, 30, 14000, 2048, 80); lo = np.vstack([x[-3 * SR:], x[:3 * SR]]); spec(A[1, 0], lo.mean(1), 0, 6, 30, 12000, 2048, 75); spec(A[1, 1], x.mean(1), 61, 68, 30, 9000, 4096, 75); plt.tight_layout(); plt.savefig(D + '/zoom.png', dpi=62)

