"""Every sound of the map, made from numbers: no samples, no recordings.

    from macondo import sounds
    sounds.build()                          # all of them -> pack/assets/macondo/sounds/**.ogg and sounds.json
    sounds.build(['place.river'])           # only some

Two kinds. place.* and a few steady events are rings: noise is made periodic in the Fourier domain, single events wrap
round the end, filters and rooms are circular convolutions, so the last sample really is the neighbour of the first.
event.* are straight pieces with a beginning and an end.

The waltz of Macondo is one tune in D minor made of falling thirds, the call of a cuckoo.  The clocks strike it at noon,
the pianola plays it whole, the last wind still carries scraps of it.
"""
import json
import math
import os
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf
from numba import njit
from scipy import signal
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, minimum_filter1d, uniform_filter1d

from .rp import NS

SR = 44100
TAU = 2 * math.pi
SCORE = {}                                                       # name -> [(second, length, midi)] of the last tune played, for checking pitches


# ====================================================================== tools
def rng(name):
    """Random generator of one sound; the same name always gives the same sound."""
    return np.random.default_rng(zlib.crc32(name.encode()))


def db(x):
    """Decibels to factor."""
    return 10 ** (x / 20)


def lp(f, fc, n=2):
    """Lowpass magnitude curve, 6n dB per octave above fc."""
    return 1 / np.sqrt(1 + (f / fc) ** (2 * n))


def hp(f, fc, n=2):
    """Highpass magnitude curve."""
    return 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * n))


def bp(f, lo, hi, n=2):
    """Bandpass magnitude curve lo..hi."""
    return hp(f, lo, n) * lp(f, hi, n)


def bump(f, fc, octaves, gain):
    """Bell-shaped equaliser curve: gain dB around fc, so many octaves wide."""
    return 1 + (db(gain) - 1) * np.exp(-.5 * (np.log2(np.maximum(f, 1) / fc) / octaves) ** 2)


def shaped(n, mag, r):
    """Periodic noise of n samples with magnitude curve mag(f), rms 1."""
    f = np.fft.rfftfreq(n, 1 / SR); X = (r.normal(size=f.size) + 1j * r.normal(size=f.size)) * mag(f); X[0] = 0
    x = np.fft.irfft(X, n); return x / x.std()


def eq(x, mag):
    """Zero-phase circular filter with magnitude curve mag(f)."""
    return np.fft.irfft(np.fft.rfft(x) * mag(np.fft.rfftfreq(x.size, 1 / SR)), x.size)


def air(x, metres):
    """Distance: level falls with 1/d, the treble is eaten by the air."""
    pad = np.pad(x, (0, 256)); return eq(pad, lambda f: 10 ** (-metres * .004 * (f / 1000) ** 1.7 / 20)) / max(metres, 1)


def wander(n, rate, r, lo=None, hi=None):
    """Slow periodic random curve with nothing faster than `rate` Hz: standard deviation 1, or squeezed into lo..hi."""
    f = np.fft.rfftfreq(n, 1 / SR); k = max(2, int(rate * n / SR)); X = np.zeros(f.size, complex)
    X[1:k + 1] = (r.normal(size=k) + 1j * r.normal(size=k)) / np.sqrt(np.arange(1, k + 1)); x = np.fft.irfft(X, n); x /= x.std()
    return x if lo is None else lo + (hi - lo) * (.5 + .5 * np.tanh(x * .9))


def curve(n, pts):
    """Smooth curve of n samples through values at even spacing, or through (position 0..1, value) pairs."""
    p = [(i / (len(pts) - 1), v) if np.isscalar(v) else v for i, v in enumerate(pts)]
    return PchipInterpolator([a for a, _ in p], [b for _, b in p])(np.linspace(0, 1, n))


THIRDS = 31.5 * 2 ** (np.arange(29) / 3)


def paint(n, r, gain, step=300):
    """Noise painted on a time-frequency canvas: gain(fc, t) gives the level (per third octave) over the seconds t."""
    f = np.fft.rfftfreq(n, 1 / SR); W = np.fft.rfft(r.normal(size=n)); o = np.log2(np.maximum(f, 1)); out = np.zeros(n)
    ts = np.arange(0, n + step, step); T = np.arange(n)
    for fc in THIRDS:
        d = (o - math.log2(fc)) * 3; w = np.where(np.abs(d) < 1, np.cos(np.clip(d, -1, 1) * math.pi / 2), 0)
        g = gain(fc, ts / SR)
        if np.max(g) < 1e-6: continue
        b = np.fft.irfft(W * w, n); out += b / (b.std() + 1e-12) * np.interp(T, ts, g)
    return out


def space(r, t60, treble=.4, rise=.004, early=(), n=None):
    """Impulse response of a place: diffuse tail whose treble dies `treble` times as fast, plus single echoes (s, gain, lowpass)."""
    n = n or int(SR * (t60 * 1.15 + max([e[0] for e in early], default=0) + .02)); t = np.arange(n) / SR; x = np.zeros(n)
    f = np.fft.rfftfreq(n, 1 / SR); W = np.fft.rfft(r.normal(size=n)); o = np.log2(np.maximum(f, 1))
    for i in range(9):
        fc = 62.5 * 2 ** i; T = t60 * treble ** max(0, (i - 3) / 4); d = o - math.log2(fc)
        w = np.where(np.abs(d) < 1, np.cos(np.clip(d, -1, 1) * math.pi / 2), 0) / math.sqrt(2 ** i)
        b = np.fft.irfft(W * w, n); x += b / b.std() * 10 ** (-3 * t / T) * lp(fc, 9000)
    x *= 1 - np.exp(-t / rise); x /= np.sqrt((x * x).sum())
    for s, g, c in early:
        m = 700; e = np.fft.irfft(np.fft.rfft(r.normal(size=m) * np.exp(-np.arange(m) / 90)) * lp(np.fft.rfftfreq(m, 1 / SR), c)); i = int(s * SR)
        x[i:i + m] += e / np.sqrt((e * e).sum()) * g
    return x


class Stage:
    """A stretch of time that sounds are put on. loop=True: a ring, whatever runs over the end comes in at the start."""
    def __init__(self, sec, loop=False):
        self.n, self.loop = int(round(sec * SR)), loop; self.dry, self.wet = np.zeros(self.n), np.zeros(self.n)

    def _add(self, buf, x, t):
        i = int(t * SR)
        if self.loop:
            i %= self.n
            while x.size: m = min(x.size, self.n - i); buf[i:i + m] += x[:m]; x = x[m:]; i = 0
        else:
            a, b = max(0, -i), min(x.size, self.n - i)
            if b > a: buf[i + a:i + b] += x[a:b]

    def put(self, x, t, gain=1., dist=0, send=.3):
        """Add x at second t. dist > 0 makes it far away (level, treble); send = share that goes into the room."""
        x = (air(x, dist) if dist else x) * gain; self._add(self.dry, x * math.sqrt(1 - send ** 2), t); self._add(self.wet, x * send, t)

    def mix(self, ir):
        if self.loop:
            h = np.zeros(self.n); m = min(ir.size, self.n); h[:m] = ir[:m]
            return self.dry + np.fft.irfft(np.fft.rfft(self.wet) * np.fft.rfft(h), self.n)
        return self.dry + signal.fftconvolve(self.wet, ir)[:self.n]


@njit(cache=True, nogil=True)
def _svf(x, fc, q, mode, passes):
    """State-variable filter with moving cut-off. mode 0 lowpass, 1 bandpass (peak 1), 2 highpass."""
    s1 = s2 = 0.; y = np.empty(x.size)
    for _ in range(passes):
        for i in range(x.size):
            g = math.tan(math.pi * min(fc[i], 20000.) / SR); k = 1 / q[i]; a = 1 / (1 + g * (g + k))
            v1 = a * (s1 + g * (x[i] - s2)); v2 = s2 + g * v1; s1 = 2 * v1 - s1; s2 = 2 * v2 - s2
            y[i] = v2 if mode == 0 else k * v1 if mode == 1 else x[i] - k * v1 - v2
    return y


def svf(x, fc, q, mode='band', loop=False):
    """State-variable filter with moving cut-off fc (number or array); mode 'low', 'band' (peak 1) or 'high'; loop=True settles it for a ring."""
    return _svf(x, np.broadcast_to(np.asarray(fc, float), x.shape).copy(), np.broadcast_to(np.asarray(q, float), x.shape).copy(), {'low': 0, 'band': 1, 'high': 2}[mode], 2 if loop else 1)


@njit(cache=True, nogil=True)
def _partials(out, at, f, dec, amp, rise, att):
    """Decaying sines, wrapped round the buffer. f Hz, dec 1/s, rise = relative pitch gain per second, att = attack seconds."""
    n = out.size
    for i in range(at.size):
        L = min(n, int(9.2 / dec[i] * SR)); ph = 0.; a = amp[i]; k = math.exp(-dec[i] / SR); w = TAU * f[i] / SR; na = max(1., att[i] * SR); p = at[i] % n
        for j in range(L):
            e = j / na if j < na else 1.
            out[p] += a * e * math.sin(ph); ph += w * (1 + rise[i] * j / SR); a *= k; p += 1
            if p == n: p = 0


def partials(n, at, f, dec, amp, rise=0., att=.0003):
    """Ring of n samples with one decaying sine per entry (arrays, broadcast). at in seconds."""
    a = np.broadcast_arrays(np.asarray(at, float) * SR, f, dec, amp, rise, att); out = np.zeros(n); v = [np.ascontiguousarray(q, dtype=float).ravel() for q in a]
    _partials(out, v[0].astype(np.int64), *v[1:]); return out


def struck(freqs, decs, amps, sec=None, att=.0002):
    """One hit on something with these modes."""
    decs = np.asarray(decs, float); n = int(round((sec or min(9 / decs.min(), 12)) * SR)); x = partials(n + int(9.3 / decs.min() * SR) + 9, 0, np.asarray(freqs, float), decs, np.asarray(amps, float), 0, att)[:n]
    m = min(n, 400); x[-m:] *= np.linspace(1, 0, m); return x


def both(*xs):
    """Sum of sounds of different lengths that start together."""
    y = np.zeros(max(x.size for x in xs))
    for x in xs: y[:x.size] += x
    return y


def moments(r, sec, rate, shape=None):
    """Random times (Poisson) on a ring of sec seconds; shape = relative rate over time (array)."""
    k = r.poisson(rate * sec)
    if shape is None: return np.sort(r.uniform(0, sec, k))
    c = np.cumsum(shape); return np.interp(np.sort(r.uniform(0, c[-1], k)), c, np.arange(c.size) / c.size * sec)


def impulses(n, at, amp):
    """Ring of n samples with single clicks at the given seconds."""
    x = np.zeros(n); np.add.at(x, (np.asarray(at) * SR).astype(np.int64) % n, amp); return x


def ringconv(x, h):
    """Circular convolution of a ring with a short response."""
    z = np.zeros(x.size); m = min(h.size, x.size); z[:m] = h[:m]; return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(z), x.size)


def grain(r, sec, lo, hi, a=.15, order=2):
    """A puff of noise between lo and hi Hz, attack share a."""
    n = int(round(sec * SR)); return shaped(n, lambda f: bp(f, lo, hi, order), r) * curve(n, [(0, 0), (a, 1), (a + (1 - a) * .4, .35), (1, 0)])


def tone(f, a, h=(1.,)):
    """Oscillator with moving pitch f and level a and fixed overtone levels h."""
    ph = TAU * np.cumsum(f) / SR; y = np.zeros(f.size)
    for k, g in enumerate(h, 1):
        if g: y += np.where(k * f < 17000, g, 0) * np.sin(k * ph + k * k * .7)
    return y * a


# ====================================================================== level and file
def _k(x):
    """K-weighting of ITU-R BS.1770."""
    K = math.tan(math.pi * 1681.974450955533 / SR); q = .7071752369554196; vh = db(3.999843853973347); vb = vh ** .4996667741545416; a = 1 + K / q + K * K
    x = signal.lfilter([(vh + vb * K / q + K * K) / a, 2 * (K * K - vh) / a, (vh - vb * K / q + K * K) / a], [1, 2 * (K * K - 1) / a, (1 - K / q + K * K) / a], x)
    K = math.tan(math.pi * 38.13547087602444 / SR); q = .5003270373238773; a = 1 + K / q + K * K
    return signal.lfilter([1, -2, 1], [1, 2 * (K * K - 1) / a, (1 - K / q + K * K) / a], x)


def loudness(x):
    """Integrated loudness and the loudest 0.4 s, both in LUFS."""
    m = int(.4 * SR); y = np.pad(_k(x), (0, max(0, m - x.size))) ** 2; c = np.r_[0, np.cumsum(y)]; s = np.arange(0, y.size - m + 1, m // 4); z = (c[s + m] - c[s]) / m; L = -.691 + 10 * np.log10(z + 1e-12)
    g = L > -70; g &= L > -.691 + 10 * np.log10(z[g].mean() + 1e-12) - 10; return -.691 + 10 * np.log10(z[g].mean() + 1e-12), L.max()


def limit(x, top=.78, loop=False):
    """Look-ahead limiter: turns the level down smoothly around peaks, never bends the wave."""
    w = int(.004 * SR); mode = 'wrap' if loop else 'nearest'; g = np.minimum(1, top / np.maximum(np.abs(x), 1e-9)); g = minimum_filter1d(g, 2 * w + 1, mode=mode); g = uniform_filter1d(uniform_filter1d(g, w, mode=mode), w, mode=mode); return x * g


def master(x, lufs, loop=False):
    """Bring x to a perceived level. Sparse sounds count by their loudest moment (4 LU below it), peaks stay under -2 dBFS (the codec adds a little)."""
    if loop: x = eq(x, lambda f: hp(f, 28, 3))
    else: x = signal.sosfilt(signal.butter(2, 28, 'high', fs=SR, output='sos'), x)
    for _ in range(4): i, m = loudness(np.r_[x, x[:SR]] if loop else x); x = limit(x * db(np.clip(lufs - max(i, m - (6 if loop else 4)), -60, 60)), loop=loop)
    if loop:                                                     # start the ring at a quiet moment, where the wave crosses zero
        e = uniform_filter1d(x * x, 2 * int(.02 * SR) + 1, mode='wrap'); e = e / e.mean() + 4 * np.abs(x) / x.std() + 30 * np.abs(x - np.roll(x, 1)) / x.std(); x = np.roll(x, -int(np.argmin(e)))
    return x


def save(name, x):
    """Write x as OGG Vorbis to sounds/<name>.ogg, name like 'place/river'."""
    p = os.path.join(NS, 'sounds', *name.split('/')) + '.ogg'; os.makedirs(os.path.dirname(p), exist_ok=True)
    with sf.SoundFile(p, 'w', SR, 1, format='OGG', subtype='VORBIS', compression_level=.6) as f:
        for i in range(0, x.size, 1 << 15): f.write(x[i:i + (1 << 15)].astype(np.float32))


# ====================================================================== birds, frogs, insects
def syl(r, sec, f, a=(0, .85, 1, .8, 0), h=(1, .07, .02), trem=(0, 0, 0), breath=.015):
    """One syllable of a bird or frog: pitch curve f, level curve a, overtones h, trem = (Hz, depth in level, depth in pitch) of a flutter."""
    n = int(round(sec * SR)); t = np.arange(n) / SR; j = gaussian_filter1d(r.normal(size=n), 200); j *= .0035 / (j.std() + 1e-9)
    w = np.sin(TAU * trem[0] * t + r.uniform(0, 6)); F = curve(n, f) * (1 + j) * (1 + trem[2] * w); A = np.maximum(curve(n, a), 0) * (1 - trem[1] * (.5 - .5 * w))
    y = tone(F, A, h); nz = gaussian_filter1d(r.normal(size=n), 2) * 2
    return y + breath * nz * A


def series(*parts):
    """Join (gap before in s, array) pairs into one array."""
    y = np.zeros(sum(max(int(g * SR), 0) + x.size for g, x in parts) + 9); i = 0
    for g, x in parts: i = max(0, i + int(g * SR)); y[i:i + x.size] += x; i += x.size
    return y[:i]


def canary(r):
    """A song of 5 to 8 seconds: tours of one syllable each, some rolled fast, some slow and watery."""
    p = []
    for _ in range(r.integers(5, 8)):
        kind = r.choice(['roll', 'chop', 'water', 'flute']); c = r.uniform(2600, 4200)
        if kind == 'roll': s = [(0, syl(r, .045, [c * 1.15, c, c * .9], h=(1, .05)))] * r.integers(14, 26)
        elif kind == 'chop': s = [(.045, syl(r, .055, [c * .8, c * 1.45, c * 1.1], h=(1, .08)))] * r.integers(7, 13)
        elif kind == 'water': c *= .62; s = [(.03, syl(r, .095, [c * .85, c * 1.25, c * .8], trem=(55, .3, .05), h=(1, .18, .05)))] * r.integers(6, 11)
        else: s = [(.07, syl(r, .17, [c * .95, c * 1.02, c * .7], h=(1, .1, .02)))] * r.integers(3, 6)
        k = len(s); up = np.linspace(.55, 1, k); p += [(g + (.09 if i == 0 else 0), x * up[i]) for i, (g, x) in enumerate(s)]
    return series(*p)


def troupial(r):
    """Icterus icterus, the cage bird of the coast: a clear two or three note flute phrase said again and again."""
    f = r.uniform(1250, 1450); a = syl(r, .24, [f * .93, f * 1.02, f], h=(1, .16, .06, .02)); b = syl(r, .34, [f * 1.62, f * 1.5, f * 1.13, f * 1.1], h=(1, .14, .05)); c = syl(r, .13, [f * 1.3, f * 1.5], h=(1, .1))
    ph = [(.0, c), (.06, a), (.05, b)] if r.random() < .5 else [(0, a), (.05, b)]
    return series(*[(g + (.32 if i == 0 else 0), x) for _ in range(r.integers(3, 6)) for i, (g, x) in enumerate(ph)])


def robin(r):
    """Small cage bird: thin silvery run, falling and hesitating."""
    c = r.uniform(3300, 4300); p = []
    for i in range(r.integers(7, 13)): g = c * r.uniform(.75, 1.3); p.append((r.uniform(.01, .07), syl(r, r.uniform(.06, .19), [g * r.uniform(.8, 1.2), g, g * r.uniform(.8, 1.2)], trem=(r.uniform(28, 60), .3, r.choice([0, .05])), h=(1, .04)) * r.uniform(.4, 1)))
    return series(*p)


def rooster(r):
    """Four crowing syllables with a cracked long one."""
    H = (.45, .8, 1, .85, .7, .5, .34, .22, .14, .09, .05, .03); f = r.uniform(430, 500)
    return series((0, syl(r, .17, [f, f * 1.25, f * 1.2], h=H, breath=.05)), (.03, syl(r, .13, [f * 1.3, f * 1.35], h=H, breath=.05)), (.05, syl(r, .3, [f * 1.4, f * 1.72, f * 1.68], h=H, breath=.05)),
                  (.02, syl(r, 1.15, [f * 1.62, f * 1.78, f * 1.72, f * 1.5, f * 1.1], a=(0, .8, 1, .9, .6, .3, 0), h=H, trem=(24, .15, .012), breath=.09)))


def hen(r):
    """A few clucks."""
    f = r.uniform(330, 520); H = (.6, 1, .8, .55, .4, .25, .15, .08)
    return series(*[(r.uniform(.12, .5), syl(r, r.uniform(.06, .12), [f * 1.2, f, f * .75], h=H, breath=.12) * r.uniform(.4, 1)) for _ in range(r.integers(3, 8))])


def oropendola(r):
    """Crested oropendola: dry knocks that run together, then a liquid fall into a hollow low note."""
    k = 11; g = np.geomspace(.11, .028, k); p = [(g[i], syl(r, .022, [900 + 130 * i, 1500 + 170 * i], h=(1, .4, .2)) * (.12 + .07 * i)) for i in range(k)]
    p.append((.0, syl(r, .62, [3100, 2500, 1500, 820, 560], a=(0, .9, 1, .9, .7), h=(1, .22, .08), trem=(31, .35, .1)))); p.append((-.03, syl(r, .75, [560, 470, 505, 480], a=(.6, 1, .8, .4, 0), h=(1, .3, .06), trem=(6, .1, .012))))
    return series(*p)


def toucan(r):
    """Keel-billed toucan: a row of rattling croaks, 2 s or more."""
    H = (1, .5, .25, .12, .06)
    return series(*[(r.uniform(.22, .3), syl(r, .24, [980, 1220, 1120], h=H, trem=(37, .75, .03), breath=.08) * r.uniform(.8, 1)) for _ in range(r.integers(5, 9))])


def tinamou(r):
    """Two long pure whistles, the second trembling, 2.3 s."""
    f = r.uniform(1080, 1250); return series((0, syl(r, .9, [f * .96, f, f * 1.01], h=(1, .03), breath=.01)), (.12, syl(r, 1.25, [f, f * 1.05, f * .92], h=(1, .03), trem=(9, .25, .012), breath=.01)))


def trogon(r):
    """A run of falling barks that hurries up, 2 to 4 s."""
    k = r.integers(9, 15); f = r.uniform(1000, 1150); g = np.linspace(.26, .11, k)
    return series(*[(g[i], syl(r, .1, [f * 1.28, f * 1.1, f * .88], h=(1, .16, .05)) * (.4 + .6 * min(1, i / 5))) for i in range(k)])


def kiskadee(r):
    """Kis-ka-dee, 0.6 s."""
    H = (1, .3, .12, .05); return series((0, syl(r, .15, [2500, 3700, 3000], h=H)), (.03, syl(r, .09, [3100, 3400], h=H)), (.03, syl(r, .27, [2700, 4100, 3300, 2500], h=H, trem=(40, .25, .03))))


def wren(r):
    """A phrase of four whistled notes said three or four times."""
    f = r.uniform(1700, 2300); m = [(syl(r, r.uniform(.07, .15), [f * q * .9, f * q, f * q * r.uniform(.8, 1.15)], h=(1, .08))) for q in r.choice([1, 1.19, 1.34, 1.5, 1.78, .84], 4, replace=False)]
    return series(*[(.025 if i else .09, x) for _ in range(r.integers(3, 5)) for i, x in enumerate(m)])


def dove(r):
    """White-tipped dove: a low hollow oo-wooo, 1.3 s."""
    f = r.uniform(410, 470); return series((0, syl(r, .22, [f * .93, f], h=(1, .1), breath=.01) * .5), (.12, syl(r, 1.0, [f, f * 1.03, f * .97], a=(0, 1, .95, .6, 0), h=(1, .12, .02), breath=.012)))


def parrot(r):
    """Three to six harsh squawks."""
    H = (.5, .9, 1, .8, .6, .5, .35, .22, .12); f = r.uniform(560, 760)
    return series(*[(r.uniform(.05, .3), syl(r, r.uniform(.12, .26), [f, f * 1.35, f * r.uniform(.9, 1.2)], h=H, trem=(r.uniform(60, 95), .6, .05), breath=.16) * r.uniform(.6, 1)) for _ in range(r.integers(3, 7))])


def howler(r, sec=5.):
    """Howler monkey a kilometre away: a throat full of wind."""
    n = int(round(sec * SR)); f0 = 78 * (1 + .12 * wander(n, 3, r)); src = signal.sawtooth(TAU * np.cumsum(f0) / SR) + .8 * r.normal(size=n)
    y = svf(src, 430 * (1 + .12 * wander(n, 2, r)), 4) + .5 * svf(src, 760, 5); pulse = .62 + .38 * np.tanh(2 * np.sin(TAU * 1.3 * np.arange(n) / SR + wander(n, 1, r)))
    return y * pulse * curve(n, [0, .6, 1, .9, .5, 0])


def cicada(n, r, f, pulse, level, q=9., harsh=.35):
    """Ring of tymbal clicks (pulse per second) that ring at f Hz; level = envelope array."""
    sec = n / SR; k = int(round(pulse * sec)); at = (np.arange(k) + r.normal(0, .06, k)) / k * sec; amp = np.where(np.arange(k) % 2, 1, harsh) * r.uniform(.6, 1, k)
    m = int(.02 * SR); t = np.arange(m) / SR; h = np.exp(-t * math.pi * f / q) * np.sin(TAU * f * t) + .3 * np.exp(-t * math.pi * f * 1.27 / q) * np.sin(TAU * f * 1.27 * t)
    x = eq(ringconv(impulses(n, at % sec, amp), h), lambda q: hp(q, f * .45, 4)) * level; return x / (np.abs(x).max() + 1e-9)


def crickets(n, r, f, chirps, pulses=3, period=.034, width=.017, loud=1.):
    """Ring of one cricket: `chirps` chirps per second, each of `pulses` pulses that grow louder."""
    sec = n / SR; k = int(round(chirps * sec)); at = np.repeat((np.arange(k) + r.normal(0, .05, k)) / k * sec, pulses) + np.tile(np.arange(pulses) * period, k)
    m = int(width * SR); t = np.arange(m) / SR; e = np.sin(math.pi * (t / t[-1]) ** .7) ** 1.6; out = Stage(sec, True); a = np.tile(np.linspace(.45, 1, pulses), k) * np.repeat(r.uniform(.8, 1, k), pulses)
    fr = f * np.repeat(1 + r.normal(0, .003, k), pulses)
    for i in range(at.size): out._add(out.dry, loud * a[i] * e * (np.sin(TAU * fr[i] * (t - .5 * t * t)) + .05 * np.sin(2 * TAU * fr[i] * t)), at[i])
    return out.dry


def tungara(r):
    """The frog of the Caribbean lowlands: a falling whine with one or two chucks."""
    f = r.uniform(.93, 1.08); w = syl(r, .34, [(0, 930 * f), (.25, 720 * f), (.6, 540 * f), (1, 430 * f)], a=[(0, 0), (.05, 1), (.5, .75), (.9, .4), (1, 0)], h=(1, .28, .12, .05), breath=.01)
    c = syl(r, .042, [225 * f, 218 * f], a=(0, 1, .9, .5, 0), h=[.5, .5, .45, .45, .5, .6, .7, .85, 1, 1, .9, .7, .45, .25], breath=.03) * .5
    return series((0, w), *[(.008, c)] * r.integers(0, 3))


def toad(r, sec):
    """Cane toad: one long purr of soft low pulses."""
    n = int(round(sec * SR)); t = np.arange(n) / SR; p = 14.5 * (1 + .03 * np.sin(t)); e = np.maximum(np.sin(math.pi * (np.cumsum(p) / SR % 1)), 0) ** 1.7
    return tone(np.full(n, 595.) * (1 + .012 * e), e * curve(n, [(0, 0), (.12, .7), (.3, 1), (.95, .9), (1, 0)]), (1, .13, .05))


def whoop(r):
    """Frog: one rising whoop, 0.3 s."""
    f = r.uniform(300, 380); return syl(r, .3, [f, f * 1.25, f * 1.75], a=(0, .8, 1, .6, 0), h=(1, .25, .1, .03), breath=.01)


def tink(r):
    """Tink frog: a small clean ping."""
    f = r.uniform(2500, 3100); return syl(r, .16, [f, f * 1.004, f], a=[(0, 0), (.04, 1), (.3, .45), (1, 0)], h=(1, .02), breath=.002)


def treefrog(r):
    """Dendropsophus: a creek and a few eeks."""
    f = r.uniform(5000, 5900); x = lambda s, p: syl(r, s, [f * .97, f, f], h=(1, .03), trem=(p, .95, .004), breath=.02)
    return series((0, x(.12, 105)), *[(.06, x(.05, 120)) for _ in range(r.integers(1, 5))])


def owl(r):
    """Nine low knocks that hurry, 1.8 s."""
    k = 9; g = np.geomspace(.2, .075, k); return series(*[(g[i], syl(r, .085, [205, 190, 165], h=(1, .3, .1, .04), breath=.01) * math.sin(math.pi * (i + 1.5) / (k + 2))) for i in range(k)])


def potoo(r):
    """Common potoo: five sad notes down a scale, 3.4 s."""
    f = 960; q = [1, .86, .74, .66, .55]; d = [.62, .42, .4, .42, .5]
    return series(*[(.2, syl(r, d[i], [f * q[i] * 1.04, f * q[i], f * q[i] * .9], h=(1, .05), breath=.006) * (1 - .13 * i)) for i in range(5)])


def pauraque(r):
    """Nightjar on the road at dusk: two chips and a burry whistle, 0.9 s."""
    return series((0, syl(r, .07, [1100, 1300], h=(1, .1)) * .5), (.05, syl(r, .07, [1150, 1350], h=(1, .1)) * .6), (.06, syl(r, .55, [1250, 2450, 2150, 1150], h=(1, .16, .04), trem=(48, .5, .03))))


# ====================================================================== water, wind, voices
def bubbles(sec, r, rate, f_mid, spread, activity=None, rising=.06):
    """Ring of air bubbles closing under water (Minnaert): `rate` per second around f_mid Hz, small ones shorter than big ones."""
    n = int(round(sec * SR)); at = moments(r, sec, rate, activity); f = np.clip(f_mid * np.exp(r.normal(0, spread, at.size)), 170, 9000); a = 3 / f
    d = .13 / a + .0072 * a ** -1.5; amp = (f / 900.) ** -.3 * r.lognormal(0, .75, at.size).clip(0, 6)
    return partials(n, at, f, d, amp, r.choice([0, 1, 2.2], at.size, p=[.45, .35, .2]) * rising * d, .0006)


def drips(sec, r, rate):
    """Single drops into water: a click, then a clear rising plop."""
    n = int(round(sec * SR)); at = moments(r, sec, rate); f = r.uniform(500, 1500, at.size); return partials(n, at + .012, f, r.uniform(28, 55, at.size), r.uniform(.4, 1, at.size), r.uniform(1.5, 5, at.size), .001)


def gusts(n, r, lo, hi, q, depth=.25, rate=.25, level=None, loop=True):
    """Whistling air: noise through a resonance that wanders between lo and hi Hz."""
    c = wander(n, rate, r); fc = lo * (hi / lo) ** (.5 + .5 * np.tanh(c * .8)); g = np.exp(depth * 2.3 * c) if level is None else level
    return svf(shaped(n, lambda f: bp(f, lo / 3, hi * 4, 1), r), fc, q, loop=loop) * g


VOWEL = np.array([(760, 1320, 2600, 3500), (480, 1900, 2600, 3500), (300, 2300, 3000, 3700), (490, 920, 2500, 3400), (330, 740, 2350, 3300)], float)


@njit(cache=True, nogil=True)
def _throat(f0, av, ah, af, ff, F, hop, seed):
    """Glottis + nose and mouth: five formants in a row for the voice, one for the hiss of consonants."""
    np.random.seed(seed); n = f0.size * hop; y = np.zeros(n); BW = (75., 100., 150., 210., 260.); s1 = np.zeros(6); s2 = np.zeros(6); A = np.zeros(6); B = np.zeros(6); C = np.zeros(6); p = 0.; last = 0.; jit = 1.; shim = 1.
    for i in range(n):
        c = i // hop; w = (i % hop) / hop; d = min(c + 1, f0.size - 1)
        if i % 16 == 0:
            for k in range(6):
                fr = (F[c, k] * (1 - w) + F[d, k] * w) if k < 4 else (4300. if k == 4 else ff[c]); bw = BW[k] if k < 5 else fr * .35
                e = math.exp(-math.pi * bw / SR); C[k] = -e * e; B[k] = 2 * e * math.cos(TAU * min(fr, 15000.) / SR); A[k] = 1 - B[k] - C[k]
        p += (f0[c] * (1 - w) + f0[d] * w) * jit / SR
        if p >= 1: p -= 1; jit = 1 + .012 * np.random.normal(); shim = 1 + .06 * np.random.normal()
        g = .5 * (1 - math.cos(math.pi * p / .42)) if p < .42 else math.cos(math.pi / 2 * (p - .42) / .2) if p < .62 else 0.
        g *= shim; src = (g - last) * 14; last = g; nz = np.random.normal()
        x = src * (av[c] * (1 - w) + av[d] * w) + nz * (ah[c] * (1 - w) + ah[d] * w) * (.35 + .65 * g if av[c] > .02 else 1.) * .35
        for k in range(5): v = A[k] * x + B[k] * s1[k] + C[k] * s2[k]; s2[k] = s1[k]; s1[k] = v; x = v
        v = A[5] * nz + B[5] * s1[5] + C[5] * s2[5]; s2[5] = s1[5]; s1[5] = v
        y[i] = x + v * (af[c] * (1 - w) + af[d] * w) * .5
    return y


def speech(r, sec, pitch=125., size=1., rate=6.3, whisper=0., breath=.12, lively=1., pause=(.25, 1.1)):
    """Somebody talking, every syllable invented: Spanish vowels and rhythm, no words. pitch Hz, size of the head (1 man, 1.17 woman, 1.35 child)."""
    hop = 88; n = int(sec * SR / hop) + 1; dt = hop / SR; av, ah, af, ff, f0, F = np.zeros(n), np.zeros(n), np.zeros(n), np.full(n, 5000.), np.full(n, pitch), np.tile(VOWEL[0], (n, 1))
    t = r.uniform(0, .6)
    while t < sec:
        k = r.integers(4, 15); top = pitch * r.uniform(1.05, 1.3) ** lively; end = pitch * (r.uniform(.72, .86) if r.random() < .75 else r.uniform(1.15, 1.45)); loud = r.uniform(.7, 1.1); old = VOWEL[r.integers(5)]
        for j in range(k):
            c = r.choice(['stop', 'soft', 's', 'nasal', 'tap', 'none'], p=[.24, .22, .14, .17, .15, .08]); stress = 1.25 if j % 3 == 1 else 1.; v = VOWEL[r.choice(5, p=[.3, .3, .13, .2, .07])] * size
            dc = {'stop': .075, 'soft': .05, 's': .085, 'nasal': .06, 'tap': .025, 'none': .0}[c] * 6.3 / rate; dv = r.uniform(.07, .115) * stress * (1.7 if j == k - 1 else 1) * 6.3 / rate
            a, b, e = int(t / dt), int((t + dc) / dt), int((t + dc + dv) / dt); u = (j + .5) / k; p = top * (end / top) ** u * (1 + .13 * lively * (stress > 1)) * r.normal(1, .025)
            if a >= n: break
            f0[a:e] = p; F[b:e] = v; F[a:b] = (old * size + v) / 2 if c != 'nasal' else np.array([260, 1150, 2300, 3300]) * size
            if c in ('soft', 'nasal'): av[a:b] = .4 * loud
            elif c == 'tap': av[a:b] = .25 * loud
            elif c == 's': af[a:b] = .1 * loud; ff[a:b] = r.uniform(4800, 6500) * size ** .5
            elif c == 'stop': af[max(b - 2, a):b + 1] = .16 * loud; ff[a:b + 1] = r.choice([900, 1900, 3800]) * size
            av[b:e] = loud * stress; t += dc + dv; old = v / size
        f0[min(int(t / dt), n - 1):] = pitch; t += r.uniform(*pause)
    ah = gaussian_filter1d(np.maximum(av * breath, av * whisper), 3); av = gaussian_filter1d(av * (1 - whisper), 3); af = gaussian_filter1d(af, 1.5) * (1 - .4 * whisper); f0 = gaussian_filter1d(f0, 14); F = gaussian_filter1d(F, 5, axis=0)
    f0 = f0 * (1 + .012 * np.sin(TAU * 4.6 * np.arange(n) * dt + r.uniform(0, 6)))
    return eq(_throat(f0, av, ah, af, ff, F, hop, int(r.integers(1 << 30))), lambda f: hp(f, 190, 2) * (1 + (f / 1000) ** 2) ** .42 * lp(f, 9000))[:int(round(sec * SR))]


def sigh(r, sec=2.4, pitch=210., size=1.1, whisper=.45):
    """A long breath with a falling voice in it."""
    hop = 88; n = int(sec * SR / hop) + 1; e = np.maximum(curve(n, [(0, 0), (.22, 1), (.45, .8), (1, 0)]), 0); a, b = VOWEL[0] * size, VOWEL[r.choice([3, 4])] * size; m = curve(n, [0, .15, .7, 1])[:, None]
    return _throat(pitch * curve(n, [1., 1.12, .9, .72, .6]), e * (1 - whisper), e * whisper * 1.4 + .1 * e, np.zeros(n), np.full(n, 3000.), a * (1 - m) + b * m, hop, int(r.integers(1 << 30)))[:int(round(sec * SR))]


# ====================================================================== places (rings)
def river():
    """Clear water over white egg stones: a dozen voices of bubbles between the stones, thin hiss, a deep swallow now and then."""
    r = rng('river'); S = 30; n = S * SR; out = np.zeros(n); hiss = np.zeros(n)
    for i in range(12):
        act = np.exp(.75 * wander(n, 2.2, r) + .35 * wander(n, .25, r)); act /= act.mean(); near = r.uniform(.45, 1); fm = 620 * 2 ** (i * 2.5 / 11)
        out += near * (bubbles(S, r, 12 + 3 * i, fm, .36, act[::50]) + 1.9 * bubbles(S, r, 2.2 + .5 * i, fm * 1.1, .3, act[::50] ** 2, .1)); hiss += near * shaped(n, lambda f: bp(f, fm * .8, fm * 3.2, 1), r) * act ** .7
    out /= out.std(); hiss /= hiss.std()
    deep = bubbles(S, r, 2.2, 330, .25, rising=.05); body = shaped(n, lambda f: bp(f, 120, 900, 1) * (f + 50) ** -.4, r) * wander(n, .3, r, .6, 1.2)
    st = Stage(S, True); st.dry = out + .26 * hiss + .13 * body + .22 * deep / deep.std()
    st.wet = st.dry * .25; return st.mix(space(r, .35, .5))


def jungle_day():
    """Morning in the big forest: cicada curtains, a dozen kinds of birds near and far, howlers beyond the hills, leaves."""
    r = rng('jungle_day'); S = 40; n = S * SR; st = Stage(S, True); T = np.arange(n) / n
    air_ = shaped(n, lambda f: bp(f, 180, 2200, 2) * (f + 80) ** -.6, r) * wander(n, .15, r, .5, 1.1); leaves = shaped(n, lambda f: bp(f, 1800, 7000, 1), r) * np.exp(.7 * wander(n, .4, r) + .25 * wander(n, 6, r))
    st.dry += .013 * air_ + .0045 * leaves
    for f, p, g, c, k in ((4700, 176, .020, .15, 1.), (5600, 131, .015, .48, 1.3), (6500, 214, .010, .74, .8), (5150, 152, .009, .92, 1.)):
        e = np.exp(-.5 * (((T - c + .5) % 1 - .5) / (.13 * k)) ** 2) * (.75 + .25 * wander(n, 1.5, r, 0, 1)); st._add(st.wet, cicada(n, r, f, p, e) * g * 10, 0); st.dry += cicada(n, r, f * 1.03, p * 1.04, e) * g * 7
    st.dry += .035 * cicada(n, r, 4150, 64, np.maximum(0, np.sin(TAU * T * 18)) ** 2 * wander(n, .2, r, .1, 1))      # zi-zi-zi
    birds = [(oropendola, 2.6, 24, .5), (oropendola, 21.5, 48, .7), (toucan, 8.4, 34, .55), (toucan, 29.5, 70, .8), (tinamou, 13.2, 60, .8), (tinamou, 34.4, 90, .9), (trogon, 17.6, 38, .6), (kiskadee, 6.2, 22, .4),
             (kiskadee, 26.6, 45, .6), (wren, 11.2, 14, .4), (wren, 24.4, 20, .5), (wren, 38.0, 30, .6), (dove, .8, 40, .6), (dove, 10.6, 55, .7), (dove, 31.6, 45, .7), (parrot, 15.8, 50, .6), (parrot, 16.9, 62, .7), (parrot, 36.4, 80, .8),
             (robin, 19.4, 18, .45), (robin, 33.0, 26, .5), (robin, 4.6, 30, .5)]
    for fn, t, d, s in birds: st.put(fn(r), t, {oropendola: 1.3, kiskadee: 1.3, wren: 1.6}.get(fn, 2.2), d, s)
    for t, d in ((7.0, 260), (22.8, 330)): y = howler(r, 6.5); st.put(y / np.abs(y).max(), t, 14, d, .85)
    return st.mix(space(r, 1.1, .3, .02))


def jungle_night():
    """The same forest in the dark: layers of crickets, toads purring, a potoo that comes down its scale, an owl, drops."""
    r = rng('jungle_night'); S = 40; n = S * SR; st = Stage(S, True); st.dry += .0065 * shaped(n, lambda f: bp(f, 130, 1500, 2) * (f + 60) ** -.6, r) * wander(n, .15, r, .6, 1.1)
    for f, c, p, g in ((4550, 1.9, 3, .020), (4820, 2.35, 3, .013), (4310, 1.55, 4, .010), (5900, 5.2, 1, .007), (3350, 1.1, 6, .009)): x = crickets(n, r, f, c, p); st.dry += g * x * 3; st.wet += g * x * 3
    trill = tone(np.full(n, 2950.) * (1 + .002 * wander(n, .5, r)), (.55 + .45 * np.sin(TAU * round(46 * S) / S * np.arange(n) / SR)) * wander(n, .12, r, .15, 1), (1, .03)); trill *= np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / SR); st.wet += .004 * trill
    st.wet += .060 * cicada(n, r, 7400, 38, wander(n, .25, r, .2, 1), 5) + .045 * cicada(n, r, 6300, 92, np.maximum(0, np.sin(TAU * np.arange(n) / n * 26)) ** .7 * wander(n, .2, r, .2, 1), 6)
    for t, s, d in ((1.0, 9, 26), (14.5, 11, 40), (28.0, 10, 30)): st.put(toad(r, s), t, .75, d, .5)
    for t, d in ((4.3, 34), (24.6, 60)): st.put(potoo(r), t, 2.4, d, .75)
    for t, d in ((11.5, 45), (20.2, 80), (36.0, 50)): st.put(owl(r), t, 1.3, d, .6)
    for k, f0 in enumerate((0, .8, 2.1)):
        x = tink(r)
        for j in range(7): st.put(x, f0 + j * S / 7 + r.normal(0, .15), 1.3, 22 + 14 * k, .6)
    for t in np.arange(1.7, S, 2.9): st.put(whoop(r), t + r.normal(0, .25), .8, 38, .6)
    st.dry += .010 * drips(S, r, 1.1); return st.mix(space(r, 1.2, .3, .02))


def swamp_frogs():
    """Thousands of frogs: whining tungaras answering each other, toads, whoops, tree frogs like shaken seeds, water plopping between roots."""
    r = rng('swamp'); S = 36; n = S * SR; st = Stage(S, True); st.dry += .012 * shaped(n, lambda f: bp(f, 90, 1100, 1) * (f + 60) ** -.6, r)
    chorus = .35 + .65 * (.5 + .5 * np.sin(TAU * np.arange(n) / n * 3 + 1)) * wander(n, .4, r, .6, 1)
    for i in range(14):                                          # tungaras: each calls about every 2 s, neighbours alternate
        d = r.uniform(5, 40); k = int(round(S / r.uniform(1.7, 2.6))); ph = r.uniform(0, 2)
        for j in range(k):
            t = (ph + j * S / k + r.normal(0, .07)) % S
            if r.random() < chorus[int(t * SR) % n] + .1: st.put(tungara(r), t, 1.0, d, .15 + d / 90)
    for i in range(16):
        d = r.uniform(9, 45); ph = r.uniform(0, 3); k = int(S / r.uniform(.9, 1.7))
        for j in range(k): st.put(treefrog(r), ph + j * S / k + r.normal(0, .12), .5 * chorus[int((ph + j * S / k) * SR) % n], d, .4)
    for t, s, d in ((0, 10, 14), (8.5, 12, 24), (19, 9, 17), (26, 11, 33)): st.put(toad(r, s), t, 1.1, d, .35)
    for i in range(5):
        d = r.uniform(12, 45); k = int(S / r.uniform(1.3, 2.2)); ph = r.uniform(0, 2); x = whoop(r)
        for j in range(k): st.put(x, ph + j * S / k + r.normal(0, .06), .8, d, .4)
    for t in (5.5, 13.8, 22.1, 30.9): st.put(both(partials(int(.4 * SR), [.0, .05], [210, 420], [14, 22], [1, .5], 2.5, .002), grain(r, .12, 300, 3000) * .15), t, .12, 0, .3)
    x = crickets(n, r, 4400, 2.1, 3); st.wet += .006 * x; st.dry += .02 * bubbles(S, r, 5, 420, .4) * wander(n, .3, r, .2, 1)
    return st.mix(space(r, .9, .35, .015))


def village_morning():
    """Every house has cages: canaries, troupials, robins; hens, cocks far off, somebody sweeping."""
    r = rng('village'); S = 32; n = S * SR; st = Stage(S, True); st.dry += .006 * shaped(n, lambda f: bp(f, 120, 3500, 1) * (f + 90) ** -.6, r) * wander(n, .2, r, .6, 1.1)
    for t, d in ((0.5, 5), (9.6, 7), (17.8, 5.5), (25.2, 9), (13.0, 16), (4.2, 19)): st.put(canary(r), t, .20, d, .25 + d / 60)
    for t, d in ((3.4, 6), (12.2, 11), (20.6, 7), (28.6, 14)): st.put(troupial(r), t, .34, d, .3)
    for t, d in ((7.6, 5), (15.2, 6), (22.8, 9), (30.6, 6), (1.9, 12), (19.2, 14)): st.put(robin(r), t, .20, d, .3)
    for t, d in ((6.4, 60), (8.3, 110), (23.6, 80), (26.0, 150)): x = rooster(r); st.put(x / np.abs(x).max(), t, 3.2, d, .55)
    for t, d in ((2.0, 14), (10.8, 18), (16.4, 13), (21.4, 22), (29.4, 16)): x = hen(r); st.put(x / np.abs(x).max(), t, .3, d, .3)
    st.put(kiskadee(r), 14.6, .8, 45, .5); st.put(dove(r), 11.4, .8, 40, .5); st.put(dove(r), 27.6, .8, 42, .5)
    for i in range(9): st.put(grain(r, r.uniform(.38, .5), 1500, 6500, .35, 1) * r.uniform(.7, 1), 16.9 + i * .92 + r.normal(0, .03), .010, 0, .35)
    return st.mix(space(r, .5, .45, .003, [(.011, .35, 5000), (.023, .3, 4000), (.041, .2, 3000)]))


def crickets_dusk():
    """First crickets under the almond trees, warm air, a pauraque on the road."""
    r = rng('dusk'); S = 30; n = S * SR; st = Stage(S, True); st.dry += .0035 * shaped(n, lambda f: bp(f, 130, 1400, 2) * (f + 60) ** -.6, r) * wander(n, .2, r, .5, 1.2)
    for f, c, p, g in ((4480, 2.1, 3, .040), (4710, 1.7, 3, .026), (4330, 2.5, 4, .018), (4960, 1.3, 3, .012), (4600, 2.27, 3, .010)): x = crickets(n, r, f, c, p) * wander(n, .15, r, .45, 1); st.dry += g * x; st.wet += .7 * g * x
    t = np.arange(n) / SR
    for f, p, g in ((2790, 44, .0035), (3010, 49, .0025)): st.dry += g * tone(np.full(n, float(f)) * (1 + .0015 * wander(n, .6, r)), (.5 + .5 * np.sin(TAU * round(p * S) / S * t)) * wander(n, .15, r, .1, 1) * np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / SR), (1, .02))
    for q, d in ((5.2, 28), (13.9, 28), (21.0, 45), (27.3, 30)): st.put(pauraque(r), q, .8, d, .6)
    st.put(owl(r), 17.6, .8, 60, .6); st.put(whoop(r), 9.8, .8, 50, .6); st.dry += .0016 * shaped(n, lambda f: bp(f, 1500, 5000, 1), r) * np.exp(.5 * wander(n, .4, r) + .25 * wander(n, 6, r))
    return st.mix(space(r, .7, .35, .008))


def zinc_panel(r, sec=.09, modes=70):
    """How one sheet of corrugated zinc answers a drop: many quick modes, crowded towards the top."""
    f = np.sort(330 * 2 ** (r.uniform(0, 1, modes) ** .75 * 5.35)); d = 45 + 50 * (f / 1000) ** .8 * r.uniform(.7, 1.4, modes); n = int(round(sec * SR))
    x = partials(n + int(9.3 / d.min() * SR) + 9, 0, f, d, r.normal(0, 1, modes) * (f / 900) ** .05 * hp(f, 800, 2), 0, .00005)[:n]; return x * np.linspace(1, 0, n) ** .3


def rain_zinc():
    """Rain on a zinc roof seen from below: thousands of drops on nine sheets that each ring their own way, heavy drips from the edge, a gutter."""
    r = rng('zinc'); S = 30; n = S * SR; out = np.zeros(n); swell = np.exp(.22 * wander(n, .3, r) + .12 * wander(n, 1.5, r))
    for i in range(9):
        near = [1, .8, .7, .55, .5, .4, .36, .3, .25][i]; at = moments(r, S, 260, (swell * np.exp(.2 * wander(n, .5, r)))[::50]); amp = r.pareto(2.6, at.size).clip(0, 7) * r.choice([-1, 1], at.size)
        out += near * ringconv(impulses(n, at, amp), zinc_panel(r))
    out /= out.std(); big = np.zeros(n)
    for i in range(3): at = moments(r, S, 5.5, swell[::50]); big += ringconv(impulses(n, at, r.uniform(.4, 1, at.size)), zinc_panel(r, .2, 45))
    splash = ringconv(impulses(n, *(lambda a: (a, r.pareto(2.2, a.size).clip(0, 8)))(moments(r, S, 900))), grain(r, .006, 1500, 9000, .05)); far = shaped(n, lambda f: bp(f, 180, 5000, 1) * (f + 200) ** -.45, r) * swell ** 1.5
    gut = bubbles(S, r, 60, 700, .5, np.exp(.8 * wander(n, 2, r))[::50]); st = Stage(S, True)
    st.dry = out + .45 * big / big.std() + .33 * splash / splash.std() + .30 * far + .20 * gut / gut.std(); st.wet = .45 * st.dry; return st.mix(space(r, .45, .5, .003))


def sea_grey():
    """A sea the colour of ash: four long waves, each a drawn breath, a heavy fall, foam that seethes and runs back."""
    r = rng('sea'); S = 40; n = S * SR; W = [(4.5, 1., 1.), (14.2, .72, 1.15), (23.6, 1.12, .95), (34.0, .82, 1.1)]; j = {fc: np.exp(.22 * wander(n, 1.2, r)) for fc in THIRDS}

    def g(fc, t):
        o = math.log2(fc / 100); y = np.zeros(t.size) + .13 * 2 ** (-.42 * max(0, o - 1)) * hp(fc, 90, 1)
        for c, a, s in W:
            u = (t - c + S / 2) % S - S / 2
            low = np.where(u < 0, np.exp(u / (1.5 * s)), np.exp(-u / (1.7 * s))) * .75 * math.exp(-.5 * ((o - 1) / 1.1) ** 2)       # weight of the water
            crash = np.where(u < 0, np.exp(u / (.35 * s)), np.exp(-u / (.9 * s))) * .95 * math.exp(-.5 * ((o - 2.8) / 1.6) ** 2)
            foam = np.where(u < .3, np.exp((u - .3) / .5), np.exp(-(u - .3) / (2.6 * s * (1 + .12 * (5 - o))))) * .85 * math.exp(-.5 * ((o - 4.7) / 1.4) ** 2)
            back = np.exp(-.5 * ((u - 5.2 * s) / 1.3) ** 2) * .16 * math.exp(-.5 * ((o - 3.4) / 1.2) ** 2)                   # the undertow over sand
            y = y + a * (low + crash + foam + back)
        return y * np.interp(t, np.arange(n)[::300] / SR, j[fc][::300])
    x = paint(n, r, g); act = np.zeros(n); t = np.arange(n) / SR
    for c, a, s in W: u = (t - c + S / 2) % S - S / 2; act += a * np.where(u < .5, np.exp((u - .5) / .4), np.exp(-(u - .5) / 2.8))
    fizz = bubbles(S, r, 900, 2600, .5, act[::50]); st = Stage(S, True); st.dry = x / x.std() + .20 * fizz / fizz.std(); st.wet = .3 * st.dry; return st.mix(space(r, .8, .4, .01))


def wind_low():
    """The empty land: low wind over grass, sometimes a thin whistle, no life."""
    r = rng('wind'); S = 36; n = S * SR; G = wander(n, .16, r); g = np.exp(.36 * G + .15 * wander(n, .9, r)); g /= g.mean()
    x = 1.0 * gusts(n, r, 170, 400, 2.4, level=g) + .7 * gusts(n, r, 330, 800, 5, level=g ** 1.4) + .5 * gusts(n, r, 600, 1150, 22, level=g ** 2.2) + .3 * gusts(n, r, 900, 1600, 30, level=g ** 2.8)
    x = eq(x, lambda f: lp(f, 3000, 1)); low = shaped(n, lambda f: bp(f, 45, 170, 2), r) * g ** .8; grass = shaped(n, lambda f: bp(f, 2200, 6000, 1), r) * g ** 2 * np.exp(.3 * wander(n, 9, r))
    x += .05 * low + .010 * grass; return x


def crowd_market():
    """The Street of the Turks: thirty people bargaining, cups, coins, a cart, a macaw that has learned to complain."""
    r = rng('market'); S = 36; n = S * SR; st = Stage(S, True)
    for i in range(32):
        d = r.uniform(5, 32); sex = r.random(); p, s = (r.uniform(95, 145), 1.) if sex < .55 else (r.uniform(180, 235), 1.16) if sex < .92 else (r.uniform(270, 330), 1.32)
        x = speech(r, S - .8, p, s, r.uniform(5.6, 7.2), lively=1.4, pause=(.3, 2.8)); st.put(x / x.std(), r.uniform(0, S), .22, d, min(.9, .35 + d / 45))
    for t, d in ((6.0, 24), (19.5, 30), (29.8, 26)):                       # a hawker's call on two notes
        x = speech(r, 1.5, r.uniform(210, 250), 1., 4.2, lively=1.8, pause=(2, 2)); st.put(x / x.std(), t, .5, d, .6)
    for t in moments(r, S, .55): st.put(struck(r.uniform(2400, 3300) * np.array([1, 2.33, 4.1]), [28, 45, 80], [1, .5, .3], .25), t, .055, 0, .5)              # cups
    for t in moments(r, S, .22):
        for q in range(r.integers(3, 8)): st.put(struck(r.uniform(5200, 7800) * np.array([1, 1.48, 1.9]), [35, 50, 70], [1, .7, .4], .2), t + q * r.uniform(.05, .1), .02, 0, .5)                 # coins
    st.put(parrot(r), 11.7, .9, 14, .4); st.put(parrot(r), 32.2, .8, 18, .5)
    for q in range(26): st.put(grain(r, .09, 250, 2600, .1, 1), 14 + q * .27 + r.normal(0, .02), .014 * math.sin(math.pi * (q + 1) / 28), 0, .3)   # cart wheels
    for q in moments(r, S, 3.2): st.put(grain(r, .07, 150, 1800, .12, 1), q, r.uniform(.004, .014), 0, .4)                               # steps in the dust
    st.dry += .010 * shaped(n, lambda f: bp(f, 120, 2500, 1) * (f + 90) ** -.6, r); return st.mix(space(r, .75, .45, .004, [(.013, .3, 4500), (.029, .3, 3500), (.047, .2, 3000)]))


# ====================================================================== notes and instruments
_PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def hz(m):
    """MIDI note number to Hz."""
    return 440 * 2 ** ((m - 69) / 12)


def midi(s):
    """'F#5' -> 78"""
    return _PC[s[0]] + (s.count('#') - s[1:].count('b')) + 12 * (int(s[-1]) + 1)


def line(text, at=0.):
    """'F5:2 D5:1 r:1 A3+D4:2 | ...' -> [(beat, length, [midi, ...])]; bars are only for the eye."""
    out = []
    for w in text.replace('|', ' ').split():
        p, d = w.split(':'); d = float(d)
        if p != 'r': out.append((at, d, [midi(q) for q in p.split('+')]))
        at += d
    return out


CHORD = {k: [midi(q) for q in v.split()] for k, v in {'Dm': 'A3 D4 F4', 'Gm': 'Bb3 D4 G4', 'A7': 'G3 C#4 E4', 'D7': 'A3 C4 F#4', 'Eo': 'G3 Bb3 D4', 'F': 'A3 C4 F4', 'C7': 'Bb3 C4 E4', 'F7': 'A3 C4 Eb4', 'Bb': 'Bb3 D4 F4', 'Bbm': 'Bb3 Db4 F4'}.items()}

# The waltz of Macondo. One bar per '|', melody, chord and bass note.
WALTZ_A = ('F5:2 D5:1 | A5:2 F5:1 | Bb5:2 G5:1 | D6:1 C6:1 Bb5:1 | A5:2 G5:1 | C#5:1 E5:1 G5:1 | F5:1 E5:1 D5:1 | E5:3 |'
           'F5:2 D5:1 | A5:2 F#5:1 | Bb5:2 G5:1 | D6:1 Bb5:1 G5:1 | A5:2 F5:1 | G5:1 E5:1 C#5:1 | D5:3 | D5:2 r:1',
           'Dm Dm Gm Gm A7 A7 Dm A7 Dm D7 Gm Eo Dm A7 Dm Dm', 'D3 A2 G2 D3 A2 C#3 D3 A2 D3 F#2 G2 E3 A2 A2 D3 D2')
WALTZ_B = ('C5:.5 F5:.5 A5:.5 C6:.5 A5:1 | Bb5:.5 A5:.5 G#5:.5 A5:.5 C6:1 | Bb5:2 G5:1 | E5:1 G5:1 Bb5:1 | A5:.5 G5:.5 F#5:.5 G5:.5 Bb5:1 | G5:2 E5:1 | F5:1 A5:1 C6:1 | A5:2 C5:1 |'
           'C5:.5 F5:.5 A5:.5 C6:.5 A5:1 | A5:.5 C6:.5 Eb6:2 | D6:2 Bb5:1 | Db6:2 Bb5:1 | C6:1 A5:1 F5:1 | A5:1 G5:1 E5:1 | F5:3 | A4:1 C#5:1 E5:1',
           'F F Gm C7 C7 C7 F F F F7 Bb Bbm F C7 F A7', 'F2 C3 G2 C3 C3 G2 F2 C3 F2 A2 Bb2 Db3 C3 C3 F2 C#3')
WALTZ_END = ('D6:2 Bb5:1 | F6:2 D6:1 | C6:2 A5:1 | C6:.5 Bb5:.5 A5:1 F5:1 | Bb5:2 G5:1 | Bb5:.5 A5:.5 G5:1 E5:1 | F5:2 D5:1 | C#5:1 E5:1 G5:1 | F5:2 D5:1 | F6:2 D6:1 | F5:2 D5:1 | D4+A4+D5+F5:3',
             'Bb Bb F F Gm Eo Dm A7 Dm - Dm -', 'Bb2 F2 A2 C3 G2 E3 A2 A2 D3 r D3 D2')


def left_hand(chords, bass, at, vel=.42, octaves=False):
    """Waltz accompaniment: bass on one, chord on two and three."""
    out = []
    for i, (c, b) in enumerate(zip(chords.split(), bass.split())):
        t = at + 3 * i
        if b != 'r': out += [(t, 2.9 if c != '-' else 3.5, midi(b), vel * 1.2)] + ([(t, 2.9, midi(b) - 12, vel * 1.05)] if octaves and midi(b) > 38 else [])
        if c != '-': out += [(t + k, .85, m, vel * (.8 if k == 1 else .72)) for k in (1, 2) for m in CHORD[c]]
    return out


def waltz_score():
    """Whole pianola roll as (beat, length, midi, velocity): 64 bars of 3/4 in D minor, middle part in F major."""
    n = [(b, d * .98, m, .62) for b, d, p in line('F5:2 D5:1 | F4:2 D4:1 | A4:.5 C#5:.5 E5:.5 G5:.5 A5:.5 C#6:.5 | G5:1 E5:1 C#5:1') for m in p]
    n += [(6, 5.8, midi('A2'), .5), (6, 2.8, midi('G3'), .3), (6, 2.8, midi('C#4'), .3), (9, 2.6, midi('E3'), .35), (9, 2.6, midi('G3'), .3)]
    third = lambda m, c: max([q + 12 * k for q in CHORD[c] for k in (-1, 0, 1, 2) if q + 12 * k <= m - 3], default=m - 12)
    for part, at, v, big in ((WALTZ_A, 12, .62, False), (WALTZ_B, 60, .58, False), (WALTZ_A, 108, .66, True), (WALTZ_END, 156, .56, False)):
        ch = part[1].split(); n += left_hand(part[1], part[2], at, .38 if big else .36, big)
        for b, d, p in line(part[0], at):
            bar = int((b - at) // 3); acc = (1.08 if (b - at) % 3 == 0 else .94) * (np.interp(bar, [7, 11], [1, .62]) if part is WALTZ_END else 1)
            for m in p:
                n.append((b, d * 1.02, m, v * acc))
                if big: n.append((b, d * 1.02, m + 12, v * acc * .9))
                if d >= 2 and len(p) == 1 and ch[bar] != '-': n.append((b, d * .98, third(m, ch[bar]), v * .72))
        if big:                                                  # the roll shows off: inner chords on the off-beats, a run over the half cadence
            for i, c in enumerate(ch):
                if i != 7: n += [(at + 3 * i + o, .45, q + 12, .36) for o, q in zip((.5, 1.5, 2.5), (CHORD[c][0], CHORD[c][1], CHORD[c][2]))]
            n += [(at + 21 + i * .25, .3, midi(q), .42 + .02 * i) for i, q in enumerate('A4 B4 C#5 D5 E5 F5 G5 A5 B5 C#6 D6 E6'.split())]
    return n


@njit(cache=True, nogil=True)
def _strings(out, at, off, f, a1, d1, a2, d2, dr, att):
    """Decaying partials with two rates, an attack, and a damper that falls at sample `off`."""
    n = out.size
    for i in range(at.size):
        w = TAU * f[i] / SR; c = math.cos(w); s = math.sin(w); x = 1.; y = 0.; e1 = a1[i]; e2 = a2[i]; k1 = math.exp(-d1[i] / SR); k2 = math.exp(-d2[i] / SR); kr = math.exp(-dr[i] / SR); top = (abs(e1) + abs(e2)) * 3e-4; g = 1.
        for j in range(n - at[i]):
            v = (e1 + e2) * g
            if j > 400 and abs(v) < top: break
            u = j / att[i]; q = u * u * (3 - 2 * u) if u < 1 else 1.
            out[at[i] + j] += v * q * y; x, y = x * c - y * s, x * s + y * c; e1 *= k1; e2 *= k2
            if j > off[i]: g *= kr


class Piano:
    """An old upright with worn felts. Every key keeps its own faults: a few cents off, three strings that never quite agree."""
    def __init__(self, r, wear=1.):
        self.r = r; k = np.arange(128); self.off = r.normal(0, 3.2 * wear, 128); self.str = r.normal(0, 1.7 * wear, (128, 3)); self.voice = r.normal(0, 1.6, (128, 48))
        self.B = np.exp(np.interp(k, [21, 40, 60, 84, 108], np.log([5e-4, 2e-4, 5e-4, 3.2e-3, 1.5e-2]))); self.T = np.interp(k, [21, 40, 60, 72, 84, 96, 108], [9.5, 7.5, 4.6, 2.9, 1.5, .75, .35]); self.stretch = (k - 60) / 30 * 2.

    def play(self, notes, sec):
        """notes: (second, length, midi, velocity 0..1) -> dry sound."""
        r = self.r; n = int(round(sec * SR)); out = np.zeros(n); cols = [[] for _ in range(10)]
        for t, d, m, v in notes:
            f0 = hz(m) * 2 ** ((self.off[m] + self.stretch[m]) / 1200); k = np.arange(1, min(48, int(12500 / f0)) + 1); B = self.B[m]; f = f0 * k * np.sqrt((1 + B * k * k) / (1 + B)); x = f / 1000
            slope = 15.5 - 7 * v; L = -slope * np.minimum(x, 3) - slope * .5 * np.maximum(x - 3, 0) + slope * f0 / 1000 * .85 + self.voice[m, :k.size] + np.clip((m - 60) / 12, -1.5, 2) * 4
            a = db(L) * (np.abs(np.sin(math.pi * k / 7.8)) * .85 + .15) * hp(f, 85, 1) * v ** 1.7; d0 = 6.9 / self.T[m] * (1 + .55 * (np.maximum(f - f0, 0) / 1800) ** 1.2)
            strings = [0] if m < 33 else [0, 1] if m < 46 else [0, 1, 2]; i = int(t * SR); att = np.interp(m, [21, 60, 108], [.0032, .0017, .0007]) * SR
            for s in strings:
                g = a / len(strings) * r.uniform(.85, 1.15)
                for c, q in zip(cols, (np.full(k.size, i), np.full(k.size, int(d * SR)), f * 2 ** (self.str[m, s] / 1200), g * .78, d0 * 2.3, g * .22, d0 * .75, 6.9 / np.interp(m, [21, 60, 88, 90], [.45, .16, .1, 5]) * (1 + x * .3), np.full(k.size, att))): c.append(q)
            h = int(.09 * SR); th = np.arange(h) / SR                # key, hammer and soundboard knock
            kn = r.normal(size=h) * np.exp(-th / .006) * .5 + np.exp(-th / .02) * np.sin(TAU * r.uniform(90, 130) * th) * .8 + np.exp(-th / .012) * np.sin(TAU * r.uniform(280, 420) * th) * .5
            j = i - int(.0015 * SR); w = min(h, n - j)
            if j > 0 and w > 0: out[j:j + w] += kn[:w] * .035 * v ** .7
        c = [np.concatenate(q) for q in cols[:9]]; _strings(out, c[0].astype(np.int64), c[1].astype(np.int64), c[2], c[3], c[4], c[5], c[6], c[7], c[8]); return out


def board(x, r, lo=70, hi=9000):
    """Soundboard and case: a fixed uneven colour of wood."""
    g = np.interp(np.log2(np.maximum(np.fft.rfftfreq(x.size, 1 / SR), 20)), np.linspace(4.3, 14.5, 75), gaussian_filter1d(r.normal(0, 5, 75), .8)); f = np.fft.rfftfreq(x.size, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) * db(g) * bp(f, lo, hi, 1) * bump(f, 230, .6, 1.5) * bump(f, 2400, .7, 3), x.size)


def event_pianola_waltz():
    """The pianola in the parlour, out of tune, playing its roll: 64 bars, 72 seconds, with the breath and clicks of the machine."""
    r = rng('pianola'); bpm = 165; S = 73.5; B = np.linspace(0, 193, 4000); w = np.interp(np.linspace(0, 1, 4000), np.linspace(0, 1, 60), gaussian_filter1d(r.normal(size=60), 1.2)); w /= w.std()
    speed = bpm * (.985 + .03 * B / 193) * (1 + .009 * w + .004 * np.sin(TAU * B / 7.3)) * np.interp(B, [0, 9, 11.9, 12, 104, 107.9, 108, 180, 187, 192], [.97, 1, .9, 1, 1, .93, 1, .99, .84, .66]); T = np.r_[0, np.cumsum(60 / speed[:-1] * np.diff(B))] + .55
    at = lambda b: np.interp(b, B, T); notes = [(at(b) + r.normal(0, .0045), at(b + d) - at(b), m, min(1, v * r.normal(1, .035))) for b, d, m, v in waltz_score()]; SCORE['pianola_waltz'] = [q[:3] for q in notes]
    x = Piano(r).play(notes, S); x = board(x, r); x /= np.abs(x).max(); n = x.size; t = np.arange(n) / SR
    mech = Stage(S)                                              # bellows, roll motor with its five little pumps, valves
    puff = .5 + .5 * np.sin(TAU * np.cumsum(5.2 * (1 + .02 * np.interp(np.arange(n), np.linspace(0, n, 60), w[::67][:60]))) / SR); mech.dry += .0035 * shaped(n, lambda f: bp(f, 250, 2200, 1), r) * (.35 + .65 * puff ** 3) * curve(n, [(0, 0), (.006, 1), (.985, 1), (1, 0)])
    for b, d, m, v in notes[::2]: mech.put(struck([1900, 3100, 760], [500, 700, 160], [.4, .3, .5], .04), b - .012, .006 * r.uniform(.3, 1), 0, .3)
    st = Stage(S); st.dry = x + mech.dry; st.wet = .33 * x + .5 * mech.dry; y = st.mix(space(r, .75, .45, .004, [(.007, .35, 5000), (.013, .3, 4000), (.021, .3, 4500), (.034, .2, 3000)]))
    return y * curve(n, [(0, 1), (.975, 1), (1, 0)]).clip(0, 1)


# ---------------------------------------------------------------------- bells and clocks
def cuckoo(r, m, sec):
    """One note of a cuckoo: a little stopped wooden pipe on a paper bellows."""
    f = hz(m); n = int(round(sec * SR)); x = syl(r, sec, [(0, f * .97), (.12, f), (.8, f * 1.002), (1, f * .985)], a=[(0, 0), (.1, 1), (.55, .92), (.85, .7), (1, 0)], h=(1, .05, .17, .02, .05), breath=.02)
    puff = shaped(n, lambda q: bp(q, f * .9, f * 4, 1), r) * curve(n, [(0, 0), (.04, .16), (.16, .035), (.8, .03), (1, 0)]); return x + puff


def rod(m, sec=4., soft=1.):
    """Steel gong rod or coil in a wooden case; the ear hears the note between its overtones."""
    p = hz(m) * np.array([.2222, .6173, 1.21, 2., 2.988, 4.173, 5.556, 7.136]); a = np.array([.02, .10, .50, 1., .75, .42, .22, .12]) * soft ** np.arange(8)
    x = struck(np.r_[p, p[3] * 1.0021, p[4] * .9983], 6.9 / (sec * np.array([1.3, 1.2, 1.1, 1, .7, .45, .3, .2, .9, .6])), np.r_[a, .4, .3], sec, .0012); return x


def tine(m, sec=1.6):
    """Tooth of a music-box comb."""
    f = hz(m); return struck([f, f * 6.27, f * 1.004, f * 2.02], [6.9 / sec, 38, 8 / sec, 16], [1, .28, .25, .07], sec, .0004) + struck([310, 780, 1650], [90, 140, 220], [.10, .08, .05], sec, .0002)


def ding(f, sec=1.8):
    """Small steel clock or desk bell."""
    return struck(f * np.array([1, 1.0045, 2.71, 5.15, 8.2]), 6.9 / (sec * np.array([1, .9, .55, .3, .15])), [1, .5, .6, .35, .15], sec, .0002)


def tick(r, size=1.):
    """Escapement: two tiny clicks in a wooden box."""
    f = r.uniform(.85, 1.2) / size; a = struck(np.array([2350, 3900, 5600]) * f, [420, 600, 800], [.6, .8, .5], .03); b = struck(np.array([240, 520, 880]) * f, [70, 95, 130], [.12, .3, .3], .12); y = np.zeros(int(.14 * SR)); y[:a.size] += a; y[:b.size] += b * .8
    k = int(.011 * SR); y[k:k + a.size] += a * .5; return y


def event_clocks_noon():
    """Noon in every house: ticking and cuckoos that disagree, find each other, and strike twelve as one complete waltz. One clock is late."""
    r = rng('clocks'); beat = 60 / 138; lead = 24 * beat; S = lead + 48 * beat + 6.5; st = Stage(S); H = 13; house = [(r.uniform(3.5, 9) if i < 5 else r.uniform(10, 34), r.uniform(-.09, .09), r.normal(0, .95), r.uniform(-1, 1)) for i in range(H)]; notes = []

    def play(x, b, i, g):                                        # house i plays x at beat b, its error melts away before beat 0
        d, _, off, _2 = house[i % H]; t = lead + b * beat + (off * math.exp(-max(b + 24, 0) / 7.5) if b < 0 else 0) + r.normal(0, .006) + (d / 340 if b < 0 else .012); st.put(x, max(t, .02), g * 5, max(d, 4), min(.8, .25 + d / 50))
    mel = line(WALTZ_A[0]); pairs = [(77, 74), (81, 77), (82, 79), (77, 74), (81, 77), (69, 65), (82, 79)]
    for i in range(H):                                           # ticking, one case each
        x = tick(r, r.uniform(.7, 1.6))
        for b in np.arange(-24 + i % 3, 48): play(x, b, i, .045 * (1 if b < 0 else .6))
    for i in range(H):                                           # before the waltz: everybody for himself
        a, c = pairs[i % 7]; det = house[i][1]; first = -24 + 3 * r.integers(0, 6)
        for b in range(first, 0, 3 if i % 2 else 6):
            if i < 9: play(cuckoo(r, a + det, .24), b, i, .16); play(cuckoo(r, c + det, .36), b + 2 * (1 - .3 * (b < -9)), i, .15)
            else: play(rod(a - 12 + det, 3), b, i, .10)
    for b, d, p in mel:                                          # the waltz: thirds go to the cuckoos, the rest to combs and rods
        m = p[0]; i = {77: 0, 74: 0, 81: 1, 82: 2, 79: 2, 78: 4, 76: 3}.get(m, 5)
        if m in (77, 74, 81, 82, 79, 78, 76): play(cuckoo(r, m + house[i][1] * .5, .27 if d < 2 else .44), b, i, .22)
        if m >= 77 and d >= 2: play(cuckoo(r, m + house[7][1] * .5, .40), b, 7, .16)
        play(tine(m + 12 + .03), b, 3, .13); play(tine(m + .02), b, 8, .16); play(rod(m, 2.6), b, 9, .10); notes.append((lead + b * beat, d * beat, m))
        if d >= 2: play(tine(m + 12), b + 1, 3, .05); play(tine(m + 12), b + 1.5, 3, .045)
    for i, (c, b) in enumerate(zip(WALTZ_A[1].split(), WALTZ_A[2].split())):
        play(rod(midi(b), 4.5, .85), 3 * i, 10, .30)
        for k in (1, 2):
            for q in CHORD[c]: play(rod(q + 12, 1.1, .7), 3 * i + k, 11 + k % 2, .045)
        if i < 12: play(ding(hz(81) * 2, 1.7), 3 * i, 4, .055); play(rod(57, 5, .9), 3 * i, 12, .16)          # twelve strokes
    for j, q in enumerate((50, 62, 65, 69, 74, 77, 81)): play(rod(q, 5, .9), 45 + j * .11, 10, .11)
    st.put(cuckoo(r, 77.08, .26), S - 3.1, .9, 14, .6); st.put(cuckoo(r, 74.08, .42), S - 2.6, .85, 14, .6)              # the late one
    SCORE['clocks_noon'] = notes; return st.mix(space(r, .9, .45, .004, [(.012, .3, 5000), (.027, .25, 4000)])) * curve(st.n, [(0, 1), (.97, 1), (1, 0)]).clip(0, 1)


def event_church_bell():
    """The bell Father Nicanor begged for: six strokes on A, hum, minor third and all, each partial split in two so that it beats."""
    r = rng('bell'); S = 21.; st = Stage(S); P = hz(69) * .996
    ratio = np.array([.5, 1, 1.183, 1.506, 2, 2.514, 2.662, 3.011, 4.166, 5.433, 6.796, 8.215]); amp = np.array([.26, .50, .80, .22, 1, .30, .24, .46, .40, .27, .17, .10]); t60 = np.array([15, 7.5, 8, 4, 4.2, 2.4, 2.2, 2.3, 1.5, 1.05, .75, .5]); split = np.array([.35, .5, .75, .9, 1.1, 1.3, 1.6, 1.5, 2.2, 2.9, 3.5, 4]) * r.uniform(.7, 1.3, 12)
    t = .15
    for k in range(6):
        hard = [1, .82, .96, .8, .92, .74][k]; a = amp * hard ** (1 + .25 * np.log2(ratio + .6)) * r.uniform(.8, 1.15, 12)
        for s, g in ((-.5, .62), (.5, .38)): st.put(partials(int((S - t) * SR), 0, ratio * P + s * split, 6.9 / t60 * r.uniform(.95, 1.05, 12), a * g, 0, .0011) * np.linspace(1, .999, int((S - t) * SR)), t, .5, 0, .35)
        iron = grain(r, .02, 900, 6000, .04) * .10 * hard; st.put(iron, t, 1, 0, .4); st.put(struck([137, 211, 323], [28, 34, 45], [1, .7, .4], .3) * .10 * hard, t, 1, 0, .3)    # clapper, yoke
        if k < 5: st.put(grain(r, .35, 180, 900, .4, 1), t + 1.0 + r.normal(0, .04), .012, 0, .5)                                                                  # the headstock creaks back
        t += 2.12 + r.normal(0, .035)
    y = st.mix(space(r, 1.5, .35, .01, [(.19, .10, 2500), (.33, .06, 1800)])); return y * curve(y.size, [(0, 1), (.8, 1), (1, 0)]).clip(0, 1)


# ---------------------------------------------------------------------- accordion, pipes, drums
def swell(n, att, rel):
    """Attack and release (seconds) of a blown note."""
    t = np.arange(n) / SR; return (1 - np.exp(-t / att * 2.5)) * np.clip((n / SR - t) / rel, 0, 1) ** .7


def reed(r, sec, m, cents=(0., 8.), press=1., dark=3600.):
    """Free reeds of an accordion, one per entry of cents; press = bellows pressure (number or array)."""
    n = int(round(sec * SR)); f = hz(m); k = np.arange(1, int(min(40, 11000 / f)) + 1); y = np.zeros(n); e = swell(n, .016 + 3 / f, .022); t = np.arange(n) / SR
    for c in cents:
        a = k ** -.62 * np.exp(-f * k / dark) * (1 - .28 * (k % 2 == 0)) * db(r.normal(0, 1.5, k.size)); F = f * 2 ** (c / 1200) * (1 - .0045 * np.exp(-t / .03) - .002 * np.broadcast_to(press, n)) * (1 + .0006 * np.sin(TAU * r.uniform(3, 5) * t)); y += tone(F, e, a)
    return y * press / len(cents)


def stomp(r, v=1.):
    """A big bare foot keeping time on packed earth."""
    n = int(.16 * SR); t = np.arange(n) / SR; return v * (np.sin(TAU * (62 * t + 9 * np.exp(-t / .02) * .02)) * np.exp(-t / .035) + .5 * shaped(n, lambda f: bp(f, 90, 420), r) * np.exp(-t / .028) + .12 * shaped(n, lambda f: bp(f, 1200, 5000), r) * np.exp(-t / .01)) * np.minimum(1, t / .002)


def event_accordion():
    """Francisco the Man: a paseo in D on an old two-row button accordion, thirds and runs over I, V7 and IV, his foot on the ground."""
    r = rng('accordion'); bt = 60 / 152; T0 = .45; S = T0 + 68 * bt + 1.0; st = Stage(S); n = st.n; up = -5
    mel = line('D5:.5 E5:.5 F#5:.5 | G5:1 B5:.5 D6:1 B5:.5 G5:1 | B5:.5 C6:.5 B5:.5 A5:.5 G5:.5 F#5:.5 E5:.5 G5:.5 | A5:1 C6:.5 D6:1 C6:.5 A5:1 | A5:.5 B5:.5 A5:.5 G5:.5 F#5:.5 E5:.5 D5:1 |'
               'F#5:1 A5:.5 C6:1 A5:.5 F#5:1 | C6:.5 B5:.5 A5:.5 G5:.5 F#5:.5 A5:.5 C6:.5 A5:.5 | B5:1 G5:.5 D6:1 B5:.5 G5:1 | G5:1.5 r:1 G5:.5 A5:.5 B5:.5 |'
               'C6:1 E6:.5 G6:1 E6:.5 C6:1 | E6:.5 D6:.5 C6:.5 E6:.5 D6:.5 C6:.5 B5:.5 A5:.5 | B5:1 D6:.5 G6:1 D6:.5 B5:1 | D6:.5 C6:.5 B5:.5 D6:.5 C6:.5 B5:.5 A5:.5 G5:.5 |'
               'A5:1 C6:.5 F#6:1 D6:.5 C6:1 | A5:.5 C6:.5 B5:.5 A5:.5 G5:.5 F#5:.5 E5:.5 F#5:.5 | G5:1 B5:.5 D6:1 B5:.5 G5:1 | G5:.5 r:.5 D6:.5 r:.5 G5+B5+D6+G6:1.5', 2.5)
    ch = 'G G D7 D7 D7 D7 G G C C G G D7 D7 G G'.split(); tri = {'G': (55, [59, 62, 67]), 'C': (60, [60, 64, 67]), 'D7': (50, [57, 60, 66])}; low = {'G': [55, 59, 62], 'C': [55, 60, 64], 'D7': [54, 57, 60, 62]}
    at = lambda b: T0 + b * bt + .028 * bt * math.sin(b * .9) * .5
    t = np.arange(n) / SR; beat = np.clip((t - T0) / bt - 4, -4, 999); press = .80 + .10 * np.cos(TAU * beat / 4) + .05 * np.cos(TAU * beat / 2)
    for b in range(0, 64, 8): press *= 1 - .75 * np.exp(-.5 * ((t - at(4 + b) + .045) / .022) ** 2)
    press = gaussian_filter1d(press * (1 + .015 * wander(n, 6, r)), 300); lead = np.zeros(n); left = np.zeros(n); notes = []

    def key(buf, b, d, m, g, cents, dark):
        i = int(at(b) * SR); k = int((at(b + d) - at(b)) * SR); buf[i:i + k] += g * reed(r, k / SR, m, cents, press[i:i + k], dark)
        st.put(struck([1350, 2600, 480], [260, 420, 120], [.6, .4, .8], .05), at(b) - .008, .010 * r.uniform(.5, 1), 0, .3)
    for b, d, p in mel:
        bar = int((b - 4) // 4); c = ch[min(max(bar, 0), 15)]; stac = .78 if d == .5 else .9
        for m in p: key(lead, b, d * stac if d < 1.5 else d * .93, m + up, .55 * (1.12 if (b % 4) in (0, 2.5) else 1), (-1, 8.5), 3800); notes.append((at(b), d * bt, m + up))
        if len(p) == 1 and d >= 1:                              # a third or sixth under the long notes
            u = max(q + 12 * j for q in low[c] for j in (0, 1, 2) if q + 12 * j <= p[0] - 3); key(lead, b, d * .88, u + up, .34, (0, 9), 3400)
        if len(p) == 1 and d >= 1 and r.random() < .45: key(lead, b - .13, .13, p[0] + up + (2 if (p[0] - 7) % 12 in (0, 2, 5, 7) else 1), .4, (0, 8), 3800)     # grace note
    for bar, c in enumerate(ch):
        root, tr = tri[c]; b = 4 + 4 * bar
        if bar == 15: key(left, b, .4, root + up, .5, (0, 4), 2200); key(left, b + 2, 1.4, root + up, .5, (0, 4), 2200); [key(left, b + 2, 1.4, q + up, .2, (0, 6), 2600) for q in tr]; break
        key(left, b, .85, root + up, .55, (0, 4), 2000); key(left, b + 2, .85, root + (7 if c == 'D7' else -5) + up, .5, (0, 4), 2000)
        for o in (1, 1.5, 3): [key(left, b + o, .32 if o != 1 else .4, q + up, .17, (0, 6), 2600) for q in tr]
    x = 1.5 * eq(lead, lambda f: bump(f, 1250, .7, 5) * bump(f, 2600, .5, 3) * hp(f, 220, 1)) + .8 * eq(left, lambda f: bump(f, 420, .8, 4) * lp(f, 3500, 1)); x /= np.abs(x).max()
    st.dry += x; st.wet += .3 * x; hiss = shaped(n, lambda f: bp(f, 500, 4500, 1), r); st.dry += .006 * hiss * press * (t > T0 - .1) * (t < S - 1.1)
    for q in (T0 - .2, S - 1.05): st.put(grain(r, .28, 300, 3500, .4, 1), q, .02, 0, .3)
    for b in range(0, 68, 2):
        if b >= 2: st.put(stomp(r, 1 if b % 4 == 0 else .7), at(b) + r.normal(0, .008), .30, 0, .3)
    SCORE['accordion'] = notes; return st.mix(space(r, .45, .5, .003, [(.009, .3, 4500), (.019, .2, 3500)]))


def fife(r, sec, m, v=1.):
    """Cane pipe blown hard: overblown start, breath in the tone, a nervous vibrato."""
    n = int(round(sec * SR)); t = np.arange(n) / SR; f = hz(m); vib = np.minimum(1, t / .18) * np.sin(TAU * r.uniform(5, 6.2) * t + r.uniform(0, 6)); F = f * (1 - .03 * np.exp(-t / .018) + .006 * vib) * (1 + .0012 * wander(max(n, 2000), 8, r)[:n] if n > 3000 else 1)
    e = swell(n, .022, .03) * (1 + .12 * vib); x = tone(F, e, (1, .30, .16, .07, .04, .02)) + tone(F * 2.01, np.exp(-t / .022) * np.minimum(1, t / .003), (.35, .15, .1))
    nz = r.normal(size=n); br = svf(nz, F, 9) + .7 * svf(nz, F * 2, 9) + .16 * svf(nz, np.full(n, 5200.), .8); return v * (x + br * e * (.35 + 1.2 * np.exp(-t / .03)))


def shawm(r, sec, m, v=1.):
    """Gypsy oboe: a hard double reed, all nose."""
    n = int(round(sec * SR)); t = np.arange(n) / SR; f = hz(m); k = np.arange(1, int(min(30, 10500 / f)) + 1); q = k * f; a = (np.exp(-.5 * (np.log2(q / 1150) / .55) ** 2) + .55 * np.exp(-.5 * (np.log2(q / 2900) / .4) ** 2) + .12) * db(r.normal(0, 1.5, k.size))
    vib = np.minimum(1, t / .15) * np.sin(TAU * 5.8 * t + r.uniform(0, 6)); return v * tone(f * (1 - .02 * np.exp(-t / .02) + .009 * vib), swell(n, .012, .025) * (1 + .1 * vib), a) * .8


def kettledrum(r, f, v=1., sec=.5):
    """Small copper drum hit with a stick: ringing skin modes, dull ones that die at once, the crack of the stick."""
    p = f * np.array([1, 1.504, 1.98, 2.44, 2.91, 3.38, .82, 1.61, 2.27]); d = 6.9 / (sec * np.array([1, .85, .6, .45, .35, .25, .16, .14, .12])); a = np.array([1, .75, .5, .32, .2, .12, .9, .6, .4]) * v ** (1 + np.arange(9) % 6 * .12)
    x = struck(p * r.uniform(.997, 1.003, 9), d, a, sec, .0014); m = int(.03 * SR); c = shaped(m, lambda q: bp(q, 700, 6500, 1), r) * np.exp(-np.arange(m) / SR / .004); x[:m] += c * .28 * v; return x


def jingle(r, v=1.):
    """Tambourine jingles, one shake."""
    f = np.sort(r.uniform(4800, 11500, 9)); return v * struck(f, r.uniform(18, 45, 9), r.uniform(.3, 1, 9) * .12, .35, .0008)


def event_gypsy_fanfare():
    """The gypsies are here: roll on the kettledrums, then pipes and a shawm in the scale of D with a flat second, never quite together."""
    r = rng('fanfare'); bt = 60 / 132; T0 = 2.3; bars = 10; S = T0 + bars * 4 * bt + 2.2; st = Stage(S); notes = []
    mel = line('A5:1 Bb5:.5 A5:.5 G5:.5 F#5:.5 G5:1 | A5:.5 G5:.5 F#5:.5 Eb5:.5 D5:2 | D5:.5 Eb5:.5 F#5:.5 G5:.5 A5:1 Bb5:.5 C6:.5 | Bb5:.5 A5:.5 G5:.5 A5:.5 A5:2 |'
               'D6:1 C6:.5 Bb5:.5 C6:.5 Bb5:.5 A5:1 | Bb5:.5 A5:.5 G5:.5 F#5:.5 G5:1 A5:1 | F#5:.5 G5:.5 A5:.5 Bb5:.5 A5:.5 G5:.5 F#5:.5 Eb5:.5 | F#5:.5 Eb5:.5 D5:3 | A5:.5 A5:.5 Bb5:.5 A5:.5 D6:1 A5:.5 F#5:.5 | D5:.5 Eb5:.5 F#5:.5 A5:.5 D6:2')
    who = ((fife, 0, 6, .55, .010, 0), (fife, .10, 9, .45, .018, 1), (shawm, -.06, 8, .34, .014, 2))
    for b, d, p in mel:
        m = p[0]; notes.append((T0 + b * bt, d * bt, m))
        for fn, det, dist, g, late, k in who:
            if k == 1 and int(b // 4) in (0, 1): continue
            mm = m if k != 1 or int(b // 4) not in (4, 5, 8) else m - (4 if (m - 62) % 12 in (4, 7, 11, 2) else 3); mm = mm - 12 if k == 2 else mm; t = T0 + b * bt + abs(r.normal(late, .010))
            if d >= 1 and r.random() < .6: st.put(fn(r, .055, mm + 1.0 + det, .8), t - .05, g * 5, dist, .4)                    # flick from above
            st.put(fn(r, d * bt * .94, mm + det), t, g * 5, dist, .4)
    drone = shawm(r, bars * 4 * bt, 50.05, .5) ; st.put(drone, T0, .10 * 5, 10, .5)
    A, B = 122., 181.
    def hit(t, f, v): st.put(kettledrum(r, f, v), t + r.normal(0, .004), .9 * 3, 5, .35)
    q = 0.; k = 0
    while q < T0 - .12: u = q / T0; hit(.08 + q, B if k % 2 else A, .22 + .7 * u ** 1.5); q += .105 - .035 * u; k += 1
    pat = [(0, A, 1), (.75, B, .5), (1, B, .8), (1.5, A, .65), (2, A, .95), (2.5, B, .55), (2.75, B, .5), (3, B, .85), (3.5, B, .6)]
    for bar in range(bars):
        for o, f, v in pat: hit(T0 + (bar * 4 + o) * bt, f, v * r.uniform(.9, 1.05))
        for o in (0, 1, 2, 3): st.put(jingle(r, 1 if o % 2 else .6), T0 + (bar * 4 + o) * bt + r.normal(0, .006), .5, 0, .4)
        if bar in (3, 7):
            for j in range(8): hit(T0 + (bar * 4 + 3 + j / 8) * bt, B if j % 2 else A, .4 + .06 * j)
    for j in range(9): hit(T0 + (bars * 4 - 2 + j * .2) * bt, B if j % 2 else A, .5 + .05 * j)
    hit(T0 + bars * 4 * bt, A, 1.15); hit(T0 + bars * 4 * bt + .004, B, 1.); st.put(jingle(r, 1.6), T0 + bars * 4 * bt, .8, 0, .4); st.put(fife(r, .16, 86, 1), T0 + bars * 4 * bt, 1.6, 6, .5); st.put(shawm(r, .16, 74, 1), T0 + bars * 4 * bt, 1.2, 8, .5)
    SCORE['gypsy_fanfare'] = notes; return st.mix(space(r, .8, .4, .006, [(.018, .25, 4000), (.043, .2, 3000)]))


# ---------------------------------------------------------------------- the dance band on the gramophone
@njit(cache=True, nogil=True)
def _pluck(n, period, noise, damp, bright):
    """Plucked string: a loop of air with a leaky filter in it."""
    L = int(period - .5); fr = period - .5 - L; c = (1 - fr) / (1 + fr); b = np.zeros(L + 1); y = np.zeros(n); p = 0; z = 0.; a1 = 0.; a0 = 0.
    for i in range(min(L, noise.size)): b[i] = noise[i]
    for i in range(n):
        v = b[p]; lo = bright * v + (1 - bright) * z; z = v; ap = c * lo + a1 - c * a0; a1 = lo; a0 = ap; b[p] = ap * damp; y[i] = v; p += 1
        if p >= L: p = 0
    return y


def banjo(r, m, sec=.5, v=1.):
    """One plucked banjo note m (MIDI)."""
    f = hz(m); n = int(round(sec * SR)); x = _pluck(n, SR / f, shaped(1200, lambda q: bp(q, 200, 6500, 1), r), .5 ** (1 / (f * .055)), .62)
    return v * x * curve(n, [(0, 1), (.9, .8), (1, 0)])


def cornet(r, sec, m, v=1., mute=True):
    """One cornet note, straight mute by default."""
    n = int(round(sec * SR)); t = np.arange(n) / SR; f = hz(m); e = swell(n, .03, .03) * (1 + .18 * np.exp(-t / .05)); vib = np.clip((t - .16) / .2, 0, 1) * np.sin(TAU * 5.6 * t); F = f * (1 - .02 * np.exp(-t / .016) + .006 * vib); y = np.zeros(n); ph = TAU * np.cumsum(F) / SR
    for k in range(1, int(min(24, 9000 / f)) + 1):               # louder means brighter
        a = np.exp(-max(0, k * f - 900) / (500 + 1900 * v)) * e ** (1 + .22 * (k - 1)); a = a * (.25 + 1.6 * math.exp(-.5 * (math.log2(k * f / 1700) / .55) ** 2) if mute else 1); y += a * np.sin(k * ph + k)
    return y * v


def clarinet(r, sec, m, v=1.):
    """One clarinet note."""
    n = int(round(sec * SR)); t = np.arange(n) / SR; f = hz(m); vib = np.clip((t - .12) / .2, 0, 1) * np.sin(TAU * 5.1 * t + 1); h = [1, .06, .55, .10, .34, .12, .2, .1, .1, .06, .05]
    return v * tone(f * (1 - .008 * np.exp(-t / .02) + .005 * vib), swell(n, .022, .025) * (1 + .06 * vib), h) + .02 * v * svf(r.normal(size=n), np.full(n, f * 3), 3) * swell(n, .02, .03)


def fiddles(r, sec, m, v=1.):
    """Three violins on one note, not quite together."""
    n = int(round(sec * SR)); t = np.arange(n) / SR; y = np.zeros(n)
    for c in (-7, 0, 6):
        f = hz(m) * 2 ** (c / 1200); vib = np.sin(TAU * r.uniform(5.4, 6.4) * t + r.uniform(0, 6)); y += tone(f * (1 + .0065 * vib * np.minimum(1, t / .12)), swell(n, .05, .05), 1 / np.arange(1, int(min(22, 9000 / f)) + 1) ** .95)
    return v * .4 * y


def tuba(r, sec, m, v=1.):
    """One tuba note."""
    n = int(round(sec * SR)); t = np.arange(n) / SR; return v * tone(hz(m) * (1 - .015 * np.exp(-t / .02)), swell(n, .028, .05) * (.75 + .25 * np.exp(-t / .1)), (1, .8, .55, .32, .18, .1, .05))


def cymbal(r, sec=.25, v=1.):
    """Choked cymbal hit."""
    f = np.sort(r.uniform(2200, 9500, 40)); return v * .06 * struck(f, r.uniform(9, 26, 40) / sec * .25, r.normal(0, 1, 40), sec, .0006)


def event_gramophone_foxtrot():
    """'El tren amarillo': 32 bars of foxtrot in F (AABA) for muted cornet, clarinet, fiddles, banjo, piano and tuba, as an acoustic record sounds through a tin horn: no bass, no treble, a needle in the groove, a turntable not quite round."""
    r = rng('foxtrot'); bt = 60 / 190; T0 = 1.75; S = T0 + 128 * bt + 3.0; n = int(round(S * SR)); lead, band = np.zeros(n), np.zeros(n); notes = []
    A = 'C5:.5 D5:.5 F5:1 A5:.5 C6:1 A5:.5 | F#5:1 A5:.5 C6:1 A5:.5 F#5:1 | G5:.5 A5:.5 B5:1 D6:.5 F6:1 D6:.5 | E6:1.5 D6:.5 C6:.5 Bb5:.5 G5:1 | A5:1 C6:.5 A5:1 F5:.5 D5:1 | F#5:.5 G5:.5 A5:.5 C6:1 D6:1.5 | B5:.5 D6:.5 B5:1 Bb5:.5 G5:.5 E5:1 | F5:2 '
    B = 'E6:1.5 C#6:.5 A5:.5 C#6:.5 E6:1 | G6:1 E6:.5 C#6:1.5 A5:1 | D6:1.5 A5:.5 F#5:.5 A5:.5 D6:1 | C6:1 A5:.5 F#5:1.5 D5:1 | D6:1.5 B5:.5 G5:.5 B5:.5 D6:1 | F6:1 D6:.5 B5:1.5 G5:1 | E6:.5 E6:.5 r:.5 E6:.5 D6:.5 C6:.5 Bb5:.5 G5:.5 | C6:1 Bb5:.5 A5:.5 G5:.5 E5:.5 C5:1'
    V = {'F': (41, [57, 60, 65]), 'D7': (38, [57, 60, 66]), 'G7': (43, [59, 62, 65]), 'C7': (36, [58, 60, 64]), 'A7': (45, [57, 61, 67])}
    HA = 'F D7 G7 C7 F D7 G7/C7 F'.split(); HB = 'A7 A7 D7 D7 G7 G7 C7 C7'.split(); swing = lambda b: T0 + bt * (math.floor(b) + (.5 + .09 if abs(b % 1 - .5) < .01 else b % 1))

    def on(buf, x, t, g): i = int(t * SR); m = min(x.size, n - i); buf[i:i + m] += g * x[:m]
    parts = [(A + 'F5:.5 C5:.5 D#5:.5 E5:.5', cornet, 1.), (A + 'C6:.5 D6:.5 D#6:.5 E6:.5', fiddles, 1.1), (B, clarinet, 1.), (A.replace('F5:2', 'F5:1') + 'C6:1 F5+A5+C6+F6:1', cornet, 1.1)]
    for s, (txt, fn, g) in enumerate(parts):
        for b, d, p in line(txt, 32 * s):
            t = swing(b) + r.normal(0, .005); L = swing(b + d) - swing(b)
            for m in p:
                x = fn(r, L * (.80 if d <= .5 else .92), m, min(1, .85 * (1.12 if b % 4 in (0, 1, 2.5) else .95))) ; on(lead, x, t, .5 * g); notes.append((t, L * .85, m))
                if s == 3 and len(p) == 1: on(lead, clarinet(r, L * .85, m + 12 if m < 82 else m, .5), t + .01, .5); on(lead, fiddles(r, L * .9, m - 12 if m > 76 else m - 5 if (m - 5) % 12 in (0, 5, 9, 7) else m - 12, .6), t + .008, .5)
        for bar in range(8):                                     # the clarinet or cornet answers in the long notes
            if s in (0, 1) and bar in (1, 3, 5):
                c = (HA[bar]); q = V[c][1]; seq = [q[2] + 12, q[1] + 12, q[0] + 12, q[1] + 12, q[2] + 12] if bar != 3 else [q[0] + 12, q[1] + 12, q[2] + 12, q[0] + 24, q[2] + 12]
                for j, m in enumerate(seq): on(lead, (clarinet if s == 0 else cornet)(r, .42 * bt, m, .55), swing(32 * s + 4 * bar + 1.5 + j * .5), .32)
    pno = []
    for bar in range(32):
        c = (HB if bar // 8 == 2 else HA)[bar % 8].split('/')
        for q in range(4):
            root, tr = V[c[0] if q < 2 else c[-1]]; t = T0 + (4 * bar + q) * bt + r.normal(0, .004)
            if q % 2 == 0: m = root if q == 0 or len(c) > 1 else root + 7 if root < 41 else root - 5; on(band, tuba(r, bt * .8, m, 1), t, .62); pno.append((t, bt * .8, m + 12, .5))
            else: pno += [(t, bt * .5, k, .45) for k in tr]
            for j, k in enumerate(tr + [tr[0] + 12]): on(band, banjo(r, k, .3, 1), t + j * .004, .20 * (1.2 if q % 2 else .85))
            if q % 2: on(band, cymbal(r, .10, 1), t, .8)
            if bar % 8 == 7 and q == 3: on(band, struck([950, 2300, 3700], [60, 110, 160], [1, .5, .3], .12), t, .16); on(band, cymbal(r, .5, 2), t, 1)
    p = Piano(r, 1.5).play(pno, S); x = lead / np.abs(lead).max() * 1. + .55 * band / np.abs(band).max() + .30 * p / np.abs(p).max()
    x = x + .22 * signal.fftconvolve(x, space(r, .35, .5))[:n]
    x = x / np.abs(x).max(); x = np.tanh(1.5 * x) / 1.5         # the wax cannot take more
    t = np.arange(n) / SR; rev = 78 / 60; wow = .0042 / (TAU * rev) * np.sin(TAU * rev * t) + .0011 / (TAU * 6.3) * np.sin(TAU * 6.3 * t) + .0009 * np.interp(t, np.linspace(0, S, 60), gaussian_filter1d(r.normal(size=60), 2))
    x = np.interp(t + wow, t, x)
    groove = .5 + .5 * np.cos(TAU * rev * t); hiss = shaped(n, lambda f: bp(f, 500, 7000, 1), r) * (.75 + .25 * groove ** 2); at = r.uniform(0, S, r.poisson(34 * S)); cr = impulses(n, at, r.pareto(1.5, at.size).clip(0, 25) * r.choice([-1, 1], at.size)); rep = np.zeros(n)
    for c0, k0, k1, a in ((.31, 6, 19, 22), (.52, 28, 34, 30), (.13, 47, 60, 16)):                                          # scratches come round once a turn
        for k in range(k0, k1): rep[min(n - 1, int((k + c0) / rev * SR))] += a; rep[min(n - 1, int((k + c0) / rev * SR) + 60)] -= a * .5
    cr = np.convolve(cr + rep, np.exp(-np.arange(60) / 9) * np.cos(np.arange(60) * .45))[:n]
    y = x + .010 * hiss + .008 * cr + .012 * shaped(n, lambda f: bp(f, 25, 70), r) * (.6 + .4 * groove)
    y += np.r_[np.zeros(int(.12 * SR)), grain(r, .10, 80, 2500, .05) * .22, np.zeros(n)][:n]                                  # the needle lands
    sos = np.vstack([signal.butter(2, 240, 'high', fs=SR, output='sos'), signal.butter(3, 3900, 'low', fs=SR, output='sos')]); y = signal.sosfilt(sos, y)
    for f0, q, g in ((620, 3.5, .7), (1350, 4, .9), (2450, 5, .8)): b, a = signal.iirpeak(f0, q, fs=SR); y = y + g * signal.lfilter(b, a, y)      # the horn sings along
    y *= curve(n, [(0, 0), (.0015, 1), (.985, 1), (1, 0)]).clip(0, 1); SCORE['gramophone_foxtrot'] = notes; st = Stage(S); st.put(y, 0, 1, 0, .25); return st.mix(space(r, .4, .4, .004))


# ====================================================================== the train and the fan
def event_train_whistle():
    """Steam whistle of five pipes on D F A B D: long, long, short, long; the steam comes up, the pipes speak one after another, the hills answer."""
    r = rng('whistle'); S = 14.5; n = int(round(S * SR)); t = np.arange(n) / SR; p = np.zeros(n)
    for a, d in ((.25, 1.9), (3.0, 1.9), (5.75, .45), (7.0, 3.2)): u = t - a; p = np.maximum(p, np.clip(1 - np.exp(-np.maximum(u, 0) / .11), 0, 1) * np.where(u < d, 1, np.exp(-np.maximum(u - d, 0) / .13)))
    p = np.clip(p * (.96 - .04 * np.sin(TAU * .7 * t + 1) + .010 * wander(n, 9, r)), 0, 1); x = np.zeros(n)
    for i, (m, g) in enumerate(((62, .9), (65, .85), (69, 1.), (71, .7), (74, .8))):
        f = hz(m + r.normal(0, .06)); th = .22 + .07 * i; e = np.clip((p - th) / (1 - th), 0, 1) ** 1.3; F = f * (1 - .11 * (1 - p) ** 1.2) * (1 + .0022 * wander(n, 11, r)); fl = 1 + .10 * wander(n, 14, r)
        x += g * tone(F, e * fl, (1, .10, .38, .05, .20, .03, .10, .02, .05)); nz = r.normal(size=n); x += g * e * (.45 * svf(nz, F, 7) + .4 * svf(nz, F * 3, 9)) * .5
    x = np.tanh(.55 * x) / .55; jet = shaped(n, lambda f: bp(f, 1600, 9500, 1), r); x += jet * np.clip(p, 0, 1) ** .8 * .16 + .05 * jet * np.exp(-.5 * ((t - 10.7) / .25) ** 2)
    st = Stage(S); st.dry = x; st.wet = .22 * x; y = st.mix(space(r, 1.9, .3, .06, [(.62, .5, 1500), (1.15, .4, 1100), (1.9, .25, 800)])); return y * curve(n, [(0, 1), (.9, 1), (1, 0)]).clip(0, 1)


def chuff(r, v=1., bright=2600., sec=.42):
    """One breath of steam up the chimney."""
    n = int(round(sec * SR)); t = np.arange(n) / SR; nz = r.normal(size=n); e = np.minimum(1, t / .012) * (np.exp(-t / .075) + .16 * np.exp(-t / .2)); x = svf(nz, 380 + bright * np.exp(-t / .06), .8, 'low') + 1.6 * svf(nz, np.full(n, 118.), 3) + .9 * svf(nz, np.full(n, 236.), 4); x *= e; x[-400:] *= np.linspace(1, 0, 400); return v * x


def event_train_idle():
    """The engine standing at the platform (ring, 28 s): the pump pants in two tones, rests, starts again; simmering boiler, a cylinder cock lets go, water drops on hot iron."""
    r = rng('idle'); S = 28; n = S * SR; st = Stage(S, True); t = np.arange(n) / SR
    st.dry += .011 * shaped(n, lambda f: bp(f, 1100, 7000, 1) * (f + 500) ** -.3, r) * wander(n, .5, r, .7, 1.1) + .035 * shaped(n, lambda f: bp(f, 45, 260, 1), r) * wander(n, 3, r, .6, 1.2)
    clack = lambda v: struck(np.array([310, 640, 1180, 2050, 3300]) * r.uniform(.98, 1.02), [32, 45, 70, 110, 160], [1, .7, .5, .35, .2], .2) * v
    q = 0.; k = 0
    while q < 20.6:
        slow = 1 + .5 * max(0, q - 17.5) / 3 + .35 * max(0, 1.2 - q); up = k % 2; st.put(chuff(r, .62 if up else .50, 2400 if up else 1500, .34), q, .75, 0, .3); st.put(clack(.10 if up else .07), q - .03, 1, 0, .35); st.put(clack(.05), q + .20 * slow, 1, 0, .35); q += .37 * slow * (1 + r.normal(0, .012)) + (.05 if up else 0); k += 1
    m = int(3.4 * SR); u = np.arange(m) / SR; st.put(shaped(m, lambda f: bp(f, 900, 9000, 1), r) * (1 - np.exp(-u / .05)) * np.exp(-u / 1.1) * np.clip((3.4 - u) / .5, 0, 1), 22.2, .07, 0, .5)                                                                        # cylinder cock
    st.put(shaped(m, lambda f: bp(f, 160, 700, 1), r) * (1 - np.exp(-u / .1)) * np.exp(-u / .7), 22.2, .035, 0, .5)
    for a in moments(r, S, .9): st.put(struck(r.uniform(1500, 4200) * np.array([1, 1.62, 2.4]), [60, 90, 130], [1, .5, .3], .12), a, .05 * r.uniform(.3, 1), 0, .5)          # iron ticking
    for a in (3.1, 9.7, 14.9, 21.5, 25.0, 26.6): st.put(grain(r, .35, 3000, 11000, .04, 1), a, .030, 0, .3)                                                                                   # drops on the firebox
    return st.mix(space(r, .7, .4, .005, [(.021, .3, 3500), (.038, .2, 2500)]))


def event_fan_hum():
    """Ceiling fan (ring, 16 s): 60-cycle motor, four blades pushing slow air, a rod that ticks once a turn."""
    r = rng('fan'); S = 16; n = S * SR; t = np.arange(n) / SR; rev = 2.25; hum = np.zeros(n)
    for f, a in ((60, .30), (120, 1), (180, .10), (240, .42), (360, .20), (480, .10), (600, .05), (720, .03)): hum += a * np.sin(TAU * f * t + r.uniform(0, 6)) * wander(n, .5, r, .8, 1.1)
    hum += .03 * np.sin(TAU * 1312 * t + .8 * np.sin(TAU * rev * t)) * (.6 + .4 * np.sin(TAU * rev * t)); st = Stage(S, True); ph = TAU * rev * t
    blade = (.5 + .5 * np.sin(4 * ph + .35 * np.sin(ph))) ** 1.6 * (1 + .28 * np.sin(ph + 1)); st.dry += .080 * hum + .085 * shaped(n, lambda f: bp(f, 130, 620, 1) * (f + 80) ** -.3, r) * (.25 + .85 * blade) + .010 * shaped(n, lambda f: bp(f, 900, 3200, 1), r) * (.25 + .9 * np.roll(blade, int(.012 * SR)))
    for k in range(int(S * rev)):
        st.put(struck([820, 1760, 2900], [90, 150, 240], [1, .6, .4], .08), k / rev + .21 + r.normal(0, .004), .045 * r.uniform(.5, 1), 0, .4)
        if k % 9 == 4: st.put(syl(r, .16, [410, 470, 430], a=(0, .6, 1, 0), h=(1, .5, .3, .15), trem=(70, .5, .02), breath=.3), k / rev + .3, .012, 0, .4)
    return st.mix(space(r, .4, .5, .003))


# ====================================================================== hands, wings, paper, ice, fire
def event_wings(k=0):
    """Yellow butterflies very near: soft paper beats in bursts, each with its own rhythm. k = variant 0..2."""
    r = rng('wings%d' % k); S = 5.; st = Stage(S); t = np.linspace(0, 1, st.n)
    for i in range(6):
        hz_ = r.uniform(8.5, 12.5); q = .1 if i == 0 else r.uniform(0, 2.2); near = [1, .75, .5, .4, .3, .22][i]; c = r.uniform(.85, 1.3)
        while q < S - .5:
            for _ in range(r.integers(4, 13)):
                if q > S - .3: break
                loud = near * (.35 + .65 * math.sin(math.pi * q / S)); st.put(grain(r, .036, 260 * c, 1300 * c, .3), q, .22 * loud * r.uniform(.7, 1), 0, .15); st.put(grain(r, .010, 1800 * c, 5500, .15), q + .016, .05 * loud * r.uniform(.4, 1), 0, .15); q += 1 / hz_ * r.normal(1, .06)
            q += r.uniform(.15, .8)
    return st.mix(space(r, .3, .5)) * np.minimum(1, (1 - t) * 12)


def event_ants():
    """Red ants on paper and dry boards (ring, 12 s): thousands of feet, jaws, something dragged."""
    r = rng('ants'); S = 12; n = S * SR; out = np.zeros(n); act = np.exp(.5 * wander(n, 1.2, r))[::50]
    for i in range(6):
        f = 2600 * 1.38 ** i; h = struck([f, f * 1.57, f * 2.2], [900 + 160 * i, 1500, 2100], [1, .6, .35], .008, .00003); at = moments(r, S, 30 - 2 * i, act * np.exp(.8 * wander(n, 4, r))[::50]); out += ringconv(impulses(n, at, (.4 + r.pareto(3, at.size)).clip(0, 3) * r.choice([-1, 1], at.size)), h) * [.6, .8, 1, .9, .6, .4][i]
    board_ = struck([610, 1130, 1790, 2570], [330, 420, 520, 600], [.35, .8, 1, .7], .03); at = moments(r, S, 16, act); out += .30 * ringconv(impulses(n, at, (.3 + r.pareto(3, at.size)).clip(0, 2.5)), board_)
    st = Stage(S, True); st.dry = out / out.std() * .2
    for a in moments(r, S, .7):
        for q in range(r.integers(7, 16)): st.put(grain(r, .009, 2200, 9000, .1, 1), a + q * r.uniform(.018, .03), .05, 0, .2)
    return st.mix(space(r, .22, .5))


def event_goldsmith():
    """The colonel at his bench: a tiny hammer on a bench anvil, a little fish turned between the groups of blows."""
    r = rng('gold'); S = 11.2; st = Stage(S); base = np.array([2980, 4730, 6890, 9350, 12100.]); t = .25
    for g in (5, 7, 4, 6, 3):
        for k in range(g):
            v = r.uniform(.65, 1) * (1 if k else 1.1); s = r.uniform(.985, 1.015); x = struck(base * s, np.array([34, 48, 75, 120, 180]) * r.uniform(.9, 1.4), np.array([1, .75, .5, .3, .15]) * r.uniform(.6, 1.2, 5), .3, .00012)
            st.put(x, t, .30 * v, 0, .35); st.put(struck([172, 318, 560], [60, 80, 120], [1, .7, .4], .12), t, .045 * v, 0, .3); st.put(grain(r, .004, 2500, 13000, .05, 1), t, .12 * v, 0, .2)
            if r.random() < .45: st.put(x, t + r.uniform(.055, .08), .06 * v, 0, .35)                                   # the hammer bounces
            t += r.normal(.262, .012)
        for q in range(r.integers(2, 5)): st.put(grain(r, .03, 2500, 9000, .3, 1), t + .08 + q * .09, .010, 0, .3)                                                                                          # turning the piece
        t += r.uniform(.45, .8)
    st.put(struck([890, 2100, 3600, 5400], [50, 80, 110, 160], [1, .6, .5, .3], .2), t, .06, 0, .4); st.put(struck([150, 270], [55, 70], [1, .6], .15), t, .07, 0, .3); return st.mix(space(r, .4, .5, .002, [(.005, .4, 6000), (.011, .3, 5000)]))


def event_typewriter():
    """A line on an old office machine: keys in uneven runs, the bell, the carriage thrown back, half a line more."""
    r = rng('type'); S = 10.; st = Stage(S); t = .3

    def key(t, v, space_=False):
        st.put(struck([210, 460, 930, 1500], [75, 95, 140, 200], [.8, .7, .5, .3], .09), t - .032, .10 * v, 0, .3)                                          # lever goes down
        if not space_: st.put(grain(r, .016, 900, 7500, .04, 1), t, .62 * v, 0, .3); st.put(struck(np.array([1240, 2380, 3650, 5200]) * r.uniform(.94, 1.06), [150, 200, 260, 340], [.7, 1, .7, .4], .06), t, .36 * v, 0, .3)    # type hits platen
        st.put(struck(np.array([2900, 4700, 6900]) * r.uniform(.98, 1.02), [380, 500, 700], [1, .7, .5], .025), t + .021, .16 * v, 0, .3)                         # escapement
    for part in (31, 14):
        k = 0
        while k < part:
            for j in range(r.integers(2, 8)):
                if k >= part: break
                key(t, r.uniform(.7, 1.05)); t += max(.075, r.normal(.125, .022)); k += 1
            key(t, .6, True); t += r.uniform(.13, .24) + (r.uniform(.15, .3) if r.random() < .2 else 0); k += 1
        if part == 31:
            st.put(ding(2650, 1.5), t - .1, .26, 0, .4); t += .34; m = 46
            for j in range(m): st.put(struck(np.array([1700, 3300, 5100]) * (1 + .1 * j / m), [420, 520, 700], [.8, 1, .6], .02), t + .52 * (j / m) ** .85, .13 * r.uniform(.6, 1), 0, .3)                        # ratchet
            st.put(grain(r, .52, 500, 5000, .5, 1), t, .05, 0, .3); st.put(struck([190, 410, 880, 1900], [38, 55, 80, 130], [1, .7, .5, .4], .25), t + .54, .42, 0, .35); t += .95
    return st.mix(space(r, .45, .5, .002, [(.006, .4, 5000), (.013, .3, 4000)]))


def event_fire_wood():
    """Wood fire on the kitchen hearth (ring, 20 s): flames that flutter, crackle in flurries, now and then a knot that bursts."""
    r = rng('fire'); S = 20; n = S * SR; st = Stage(S, True); fl = np.exp(.35 * wander(n, 1.2, r) + .30 * wander(n, 9, r)); st.dry += .030 * shaped(n, lambda f: bp(f, 55, 330, 1), r) * fl + .005 * shaped(n, lambda f: bp(f, 300, 2600, 1) * (f + 300) ** -.4, r) * fl ** 1.5 + .0010 * shaped(n, lambda f: bp(f, 3000, 11000, 1), r) * wander(n, .8, r, .4, 1.2)
    act = np.exp(1.1 * wander(n, 1.5, r))[::50]
    for i in range(7):
        f = 850 * 1.5 ** i; h = struck([f, f * 1.7, f * 2.9], [300 + 110 * i, 600, 900], [1, .7, .4], .02, .00003); at = moments(r, S, 7 + 2.4 * i, act); st.dry += ringconv(impulses(n, at, r.pareto(1.6, at.size).clip(.05, 9) * r.choice([-1, 1], at.size)), h) * .075 * [1.1, 1, 1, .9, .7, .5, .35][i]
    for a in moments(r, S, .42):                                 # knots
        st.put(both(struck([140, 390, 1100, 2300], [45, 90, 170, 260], [.22, .8, 1, .8], .12), grain(r, .012, 700, 9000, .03, 1)), a, .28 * r.uniform(.5, 1), 0, .3)
        for q in range(r.integers(3, 9)): st.put(grain(r, .003, 1800, 11000, .05, 1), a + .02 + r.exponential(.09), .16 * r.uniform(.3, 1), 0, .2)
    for a in moments(r, S, .16): st.put(shaped(int(.7 * SR), lambda f: bp(f, 2500, 9000, 1), r) * curve(int(.7 * SR), [(0, 0), (.2, 1), (.6, .5), (1, 0)]), a, .022, 0, .2)       # sap
    return st.mix(space(r, .3, .5))


def event_sheet_flap():
    """Three wide sheets taking the wind: heavy linen that fills, cracks at the hem, and goes up and away."""
    r = rng('sheet'); S = 6.5; n = int(round(S * SR)); st = Stage(S); t = np.arange(n) / SR; lift = np.interp(t, [0, 1.2, 3.8, 6.5], [.5, 1, .8, 0])
    st.dry += .10 * svf(shaped(n, lambda f: bp(f, 90, 2500, 1), r), 380 * 2 ** (t / S * 1.6) * (1 + .15 * wander(n, 1.5, r)), 1.2) * lift ** 1.3
    q = .25; k = 0
    while q < 5.7:
        v = np.interp(q, [0, .8, 3.6, 5.8], [.55, 1, .7, .06]); up = 1 + .5 * q / S; d = r.uniform(.16, .3); m = int(round(d * SR)); u = np.linspace(0, 1, m); body = svf(r.normal(size=m), up * (240 + 900 * u ** 2), .9, 'low') * np.sin(math.pi * u ** 1.6) ** 1.5
        st.put(body, q, .85 * v, 0, .25); crack = grain(r, r.uniform(.022, .045), 450 * up, 5200 * up, .06, 1) * r.uniform(.4, 1); st.put(crack, q + d * .72, .42 * v, 0, .3)
        for j in range(r.integers(1, 5)): st.put(grain(r, .03, 600 * up, 4000 * up, .2, 1), q + d * .72 + .035 + j * r.uniform(.03, .05), .16 * v * .75 ** j, 0, .3)                                                            # hem rattles
        q += r.choice([.17, .24, .31, .46]) * r.uniform(.9, 1.15); k += 1
    y = st.mix(space(r, .5, .4, .006)); return y * curve(n, [(0, 0), (.02, 1), (.8, 1), (1, 0)]).clip(0, 1)


def event_ice_crackle():
    """A great block of ice in the heat of the tent: ticks and pings, cracks that run through it and sing downwards, air fizzing out."""
    r = rng('ice'); S = 9.; n = int(round(S * SR)); st = Stage(S); t = np.arange(n) / SR; env = np.minimum(1, t / .6) * np.clip((S - t) / 1.2, 0, 1)

    def run(f1, f0, sec, v):                                    # stiff plate: the high notes of a crack arrive first
        m = int(round(sec * SR)); u = np.arange(m) / SR; F = f0 + (f1 - f0) / (1 + u / (sec * .06)) ** 1.3; return v * (tone(F, np.exp(-u / (sec * .28)), (1, .3, .15)) + .35 * tone(F * 1.503, np.exp(-u / (sec * .16)))) * np.minimum(1, u / .0004) * np.clip((sec - u) / .03, 0, 1)
    for a, f1, f0, d, v in ((.7, 9500, 620, .42, .5), (2.55, 12000, 940, .30, .35), (4.3, 9000, 430, .60, .6), (6.35, 11000, 760, .36, .4), (7.3, 12500, 1300, .22, .22)):
        st.put(grain(r, .008, 1500, 14000, .03, 1), a, .9 * v, 0, .3); st.put(run(f1, f0, d * .7, .20 * v), a, 1, 0, .6); st.put(struck([140, 260], [50, 70], [1, .6], .15), a, .10 * v, 0, .3)
        for q in range(r.integers(5, 14)): st.put(struck(r.uniform(2800, 9000) * np.array([1, 1.71, 2.6]), [110, 170, 260], [1, .6, .35], .06, .00004), a + r.exponential(.16), .22 * v * r.uniform(.2, 1), 0, .5)
    for a in moments(r, S - .6, 7): f = r.uniform(2200, 7800); st.put(struck(f * np.array([1, 1.58, 2.31]), np.array([70, 110, 190]) * r.uniform(.6, 1.6), [1, .6, .3], .12, .00005), a, .085 * r.pareto(2.5) ** .7, 0, .55)
    fizz = moments(r, S, 240, np.exp(.9 * wander(n, 2, r))[::50]); st.dry += .060 * eq(partials(n, fizz, r.uniform(3000, 11000, fizz.size), r.uniform(500, 1100, fizz.size), r.pareto(2.6, fizz.size).clip(0, 5), 3., .0001), lambda f: hp(f, 1800, 2)) * env
    return st.mix(space(r, 1.3, .6, .004))


def event_page(k=0):
    """One stiff parchment leaf turned: fingers under the corner, the sheet bends and rattles through the air, falls flat. k = variant 0..3."""
    r = rng('page%d' % k); S = 1.5; n = int(round(S * SR)); st = Stage(S); a = r.uniform(.10, .18); b = a + r.uniform(.38, .55); t = np.arange(n) / SR
    air_ = svf(shaped(n, lambda f: bp(f, 250, 7000, 1), r), np.interp(t, [0, a, (a + b) / 2, b, S], [900, 1100, 2600, 1300, 700]), .9); st.dry += .12 * air_ * np.exp(-.5 * ((t - (a + b) / 2) / ((b - a) / 3.2)) ** 2)
    m = r.poisson(170); at = np.clip(r.normal((a + b) / 2, (b - a) / 3.4, m), .01, S - .1); g = r.pareto(1.8, m).clip(.05, 5)
    for q, v in zip(at, g): f = r.uniform(900, 5200); st.put(struck([f, f * 1.7, f * 2.5], [420, 700, 1000], [1, .7, .5], .016, .00005), q, .050 * v * r.choice([-1, 1]), 0, .2)      # stiff skin crackling
    for q in range(4): st.put(grain(r, .03, 1500, 8000, .2, 1), .02 + q * a / 5, .05 * r.uniform(.5, 1), 0, .2)
    st.put(grain(r, .10, 160, 2200, .06, 1), b + .03, .30, 0, .25); st.put(struck([130, 260, 520], [60, 90, 140], [1, .6, .3], .12), b + .03, .10, 0, .25); st.put(grain(r, .22, 1200, 6000, .2, 1), b + .10, .035, 0, .2)
    return st.mix(space(r, .3, .5, .002)) * np.clip((S - t) / .15, 0, 1)


# ====================================================================== the last wind
def event_wind_final():
    """The wind that ends Macondo, 45 seconds: a warm breeze full of old voices and sighs, a few bars of the waltz blown past; then
    the gale, doors, roofs, a roar with the voices still in it, and nothing. The cut at the end is meant: play nothing after it."""
    r = rng('final'); S = 45; n = S * SR; t = np.arange(n) / SR; lev = lambda x, *p: x / x[4 * SR:40 * SR].std() * db(np.interp(t, *zip(*p)))       # layer with its level in dB over the seconds
    st = Stage(S); far = Stage(S)
    for i in range(54):                                          # murmurs: whispering and half-voiced, near ones and a whole town behind them
        a = -1 + 36 * (i / 53) ** .8 + r.normal(0, .8); d = r.uniform(4, 9); sex = r.random(); p, s = (r.uniform(88, 130), 1.) if sex < .45 else (r.uniform(165, 220), 1.17) if sex < .85 else (r.uniform(240, 300), 1.33)
        x = speech(r, d, p, s, r.uniform(4.2, 5.6), whisper=r.choice([.95, .6, .3]), breath=.35, lively=.7, pause=(.2, .9)); m = x.size; e = np.sin(math.pi * np.linspace(0, 1, m)) ** .7
        near = i % 4 == 0; far.put(eq(x / x.std(), lambda f: lp(f, 6000 if near else 3000, 1)) * e, max(a, 0), 1.5 if near else r.uniform(.3, .9), 0, .35 if near else .8)
    for a in np.r_[2.2, 5.1, 8.4, 11.2, 13.9, 16.0, 18.3, 20.2, 22.4, 24.1, 26.0, 28.0, 30.0]:
        x = sigh(r, r.uniform(1.9, 3.2), r.choice([115, 128, 196, 220, 233, 262]) * r.uniform(.97, 1.03), r.uniform(1., 1.25)); far.put(x / x.std() * curve(x.size, [(0, 0), (.25, 1), (1, 0)]), a, 1.3, 0, .7)
    bt = 60 / 92; wal = np.zeros(n)                              # the waltz, already half gone
    for b, d, p in line(WALTZ_A[0])[:18]:
        q = 6.6 + b * bt; m = p[0]; k = int(round((d * bt + .9) * SR)); u = np.arange(k) / SR; j = int(q * SR); f = hz(m) * 2 ** (-(.25 * np.clip((q - 13) / 9, 0, 1) ** 2 + .1 * np.sin(TAU * .35 * (q + u))) / 12)
        x = tone(np.broadcast_to(f, k), (1 - np.exp(-u / .05)) * np.exp(-u / .55), (1, .10, .20, .03)) + .4 * np.pad(tine(m + 12), (0, max(0, k - int(1.6 * SR))))[:k]; wal[j:j + k] += x * np.interp(q, [6, 9, 17, 23], [.5, 1, .8, .1])
    ir = space(r, 2.6, .3, .03); voices = lev(far.mix(ir), (0, -30), (2, -25), (8, -22.5), (20, -21), (30, -18), (45, -19)); st.wet += wal; wal = st.mix(ir) + .25 * wal; wal = wal / wal[7 * SR:16 * SR].std() * db(-26)
    rise = lambda q: np.clip(q / S, 0, 1); gust = {fc: np.exp(.30 * wander(n, .8, r) + .22 * wander(n, 3, r))[::300] for fc in THIRDS}; big = np.exp(.32 * wander(n, .45, r))[::300]; tg = t[::300]

    def g(fc, q):
        u = rise(q); o = math.log2(fc / 300); warm = .012 * np.minimum(1, q / 2.5) * math.exp(-.5 * (o / 1.1) ** 2) * (1 + u)
        gale = db(-62 + 42 * np.clip((q - 5) / 39, 0, 1) ** .9) * 2 ** (-np.abs(o - .2 - 1.3 * u) * (1.1 - .62 * u))                  # wider and brighter as it comes
        roar = db(-62 + 46 * np.clip((q - 20) / 24.5, 0, 1) ** .7) * math.exp(-.5 * ((o + 1.6) / .9) ** 2)
        return (warm + (gale + roar) * np.interp(q, tg, big)) * np.interp(q, tg, gust[fc])
    wind = paint(n, r, g); moan = np.zeros(n); G = np.interp(t, tg, big)
    for i, (lo, hi, q) in enumerate(((210, 520, 14), (330, 900, 20), (520, 1500, 26), (800, 2300, 30))):          # what the wind finds to whistle through
        c = wander(n, .3, r); fc = lo * (hi / lo) ** np.clip(.18 + .72 * t / S + .22 * c, 0, 1.1); w = svf(r.normal(size=n), fc, np.full(n, float(q)), 'band'); moan += w / w.std() * db(-52 + 36 * np.clip((t - 3 - 3 * i) / 32, 0, 1) - 1.5 * i) * G * np.exp(.45 * c)
    cry = np.zeros(n); nz = shaped(n, lambda f: (f + 100) ** -.4, r)      # and the voices inside it: vowels carved out of the noise
    for i in range(3):
        c = .5 + .5 * np.tanh(1.3 * wander(n, .5, r)); s = 1 + .15 * i
        for a, b, q, l in ((760, 330, 9, 1), (1300, 760, 11, .7), (2600, 2350, 13, .3)): cry += l * svf(nz, (a + (b - a) * c) * s, np.full(n, float(q))) * np.exp(.5 * wander(n, .7, r))
    cry = lev(cry * G, (0, -60), (8, -46), (24, -27), (36, -17), (45, -13)); ruin = Stage(S)
    for a in 23 + 22 * np.sort(r.uniform(0, 1, 34)) ** .62:                                     # doors, beams, zinc
        k = r.choice(['door', 'crack', 'zinc', 'creak'], p=[.3, .25, .3, .15]); l = np.interp(a, [23, 34, 45], [.12, .6, 1.3])
        if k == 'door': x = both(struck([88, 152, 263, 410, 690], [22, 28, 38, 60, 90], [1, .9, .7, .4, .3], .35), grain(r, .02, 300, 4000, .05, 1))
        elif k == 'crack': x = series(*[(r.exponential(.02), grain(r, r.uniform(.006, .03), 500, 7000, .04, 1) * r.uniform(.4, 1)) for _ in range(r.integers(4, 12))])
        elif k == 'zinc': h = zinc_panel(r, .16, 60); x = series(*[(r.uniform(-.13, -.06), h / np.abs(h).max() * r.uniform(.3, 1)) for _ in range(r.integers(5, 14))])[:int(1.5 * SR)]
        else: x = .8 * syl(r, r.uniform(.4, .9), [r.uniform(90, 140), r.uniform(160, 260), r.uniform(110, 180)], h=(.6, 1, .8, .6, .5, .4, .3, .25, .2, .15, .1), trem=(38, .7, .06), breath=.2)
        ruin.put(x, a, .55 * l, 0, .5)
    ruined = ruin.mix(space(r, 1.1, .4, .005)); y = (voices + wal + wind + moan + cry + .20 * ruined) * db(np.interp(t, [0, 12, 30, 38, 45], [2, 1, -1.5, 1, 7])); y = np.tanh(y * 1.2) / 1.2; y[-180:] *= np.linspace(1, 0, 180); return y


# ====================================================================== the list
# event: (functions = variants, ring?, attenuation_distance, volume in sounds.json)
SOUNDS = {
    'place.river': ([river], True, 24, 1.), 'place.jungle_day': ([jungle_day], True, 48, 1.), 'place.jungle_night': ([jungle_night], True, 48, 1.), 'place.swamp_frogs': ([swamp_frogs], True, 40, 1.),
    'place.village_morning': ([village_morning], True, 40, 1.), 'place.crickets_dusk': ([crickets_dusk], True, 40, .9), 'place.rain_zinc': ([rain_zinc], True, 32, 1.), 'place.sea_grey': ([sea_grey], True, 64, 1.),
    'place.wind_low': ([wind_low], True, 48, .9), 'place.crowd_market': ([crowd_market], True, 32, .9),
    'event.church_bell': ([event_church_bell], False, 96, 1.), 'event.train_whistle': ([event_train_whistle], False, 128, 1.), 'event.train_idle': ([event_train_idle], True, 40, .9), 'event.clocks_noon': ([event_clocks_noon], False, 96, 1.),
    'event.pianola_waltz': ([event_pianola_waltz], False, 32, 1.), 'event.accordion': ([event_accordion], False, 32, 1.), 'event.gypsy_fanfare': ([event_gypsy_fanfare], False, 64, 1.), 'event.gramophone_foxtrot': ([event_gramophone_foxtrot], False, 28, .9),
    'event.fan_hum': ([event_fan_hum], True, 12, .5), 'event.wind_final': ([event_wind_final], False, 2048, 1.), 'event.wings': ([lambda k=k: event_wings(k) for k in range(3)], False, 12, .5), 'event.ants': ([event_ants], True, 10, .8),
    'event.goldsmith': ([event_goldsmith], False, 16, .9), 'event.typewriter': ([event_typewriter], False, 16, 1.), 'event.fire_wood': ([event_fire_wood], True, 16, 1.), 'event.sheet_flap': ([event_sheet_flap], False, 24, .9),
    'event.ice_crackle': ([event_ice_crackle], False, 16, 1.), 'event.page': ([lambda k=k: event_page(k) for k in range(4)], False, 12, .8)}


# LUFS: -20 for places, -16 for events; sounds made of single hits stay lower so that the limiter leaves them their bite
LEVEL = {'event.wind_final': -14, 'event.ants': -23, 'event.fire_wood': -22, 'event.typewriter': -20, 'event.ice_crackle': -20, 'event.goldsmith': -18, 'event.page': -18, 'event.sheet_flap': -17, 'event.wings': -18, 'event.train_idle': -18}


def files(event):
    """File names of an event's variants, without folder and ending."""
    return [event.replace('.', '/') + ('' if i == 0 else f'_{i + 1}') for i in range(len(SOUNDS[event][0]))]


def build(only=None):
    """Synthesise the events in `only` (default all) into the resource pack and write sounds.json for the whole list."""
    def one(job):
        e, i = job; fn, loop = SOUNDS[e][0][i], SOUNDS[e][1]; x = master(fn(), LEVEL.get(e, -20 if e.startswith('place') else -16), loop); save(files(e)[i], x); print(f'{e} {x.size / SR:.1f} s', flush=True); return e, x.size / SR
    with ThreadPoolExecutor(8) as pool: list(pool.map(one, [(e, i) for e in only or SOUNDS for i in range(len(SOUNDS[e][0]))]))
    js = {}
    for e, (_, _, dist, vol) in SOUNDS.items():
        js[e] = {'sounds': []}
        for f in files(e):
            s = {'name': 'macondo:' + f, 'attenuation_distance': dist}
            if vol != 1: s['volume'] = vol
            if sf.info(os.path.join(NS, 'sounds', f + '.ogg')).duration > 5: s['stream'] = True
            js[e]['sounds'].append(s)
    with open(os.path.join(NS, 'sounds.json'), 'w', encoding='utf-8') as f: json.dump(js, f, indent=1)


if __name__ == '__main__': build()
