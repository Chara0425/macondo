"""The music of the trailer: 30 bars of modern cumbia at 100 bpm, 72.0 s, every sound calculated.

    python -B -X utf8 score.py          # -> SPF/music.wav, SPF/stem_*.wav, SPF/music.json, SPF/notes.json

The tune is the waltz of Macondo (sounds.WALTZ_A, falling thirds) bent into 4/4: 'F D . F D . A F'.  A bar is 115200
samples, a sixteenth 7200; kicks, claps and hits start on exactly those samples, scrapers and hand drums lean a few ms.
Everything is put on tracks, each track gets its loudness in LUFS, tracks add up to five stems (drums, bass, lead, pads,
noises), the stems share one compressor gain, their sum goes through the limiter.
"""
import json
import math
import os
import sys

SPF = os.path.join(os.environ['MACONDO_WORK'], 'film'); HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['NUMBA_CACHE_DIR'] = os.path.join(SPF, 'numba48')     # sounds.py runs at 48 kHz here: its compiled functions keep the rate inside
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import soundfile as sf
from numba import njit
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

from macondo import sounds as S
from macondo.sounds import TAU, bp, both, bump, curve, db, eq, grain, hz, line, lp, midi, rng, shaped, struck, svf, tone, wander

S.SR = SR = 48000
STEP, BEAT, BAR = 7200, 28800, 115200; N = 30 * BAR
at = lambda bar, step=0.: int(round(((bar - 1) * 16 + step) * STEP))              # first sample of a sixteenth, bars count from 1
STOPS = [(at(2, 12), at(3)), (at(5, 14), at(6)), (at(21, 14), at(22))]            # real silence
CUTS = [(0, STOPS[0][0]), (STOPS[0][1], STOPS[1][0]), (STOPS[1][1], STOPS[2][0]), (STOPS[2][1], N)]      # stretches between them; nothing rings from one into the next
NOTES, GRID = [], {}                                           # what was played, for music.json and for checking


# ====================================================================== tracks
def fade_end(x, m):
    m = min(m, x.shape[-1]); x[..., x.shape[-1] - m:] *= np.linspace(1, 0, m) ** 1.5; return x


class Track:
    """One instrument: a stereo buffer, its place in a stem, its loudness (LUFS while it plays), shares sent to three rooms, how far the kick pushes it down."""
    def __init__(self, name, stem, lufs, room=0., plate=0., hall=0., duck=0., fx=None):
        self.name, self.stem, self.lufs, self.sends, self.duck, self.fx = name, stem, lufs, (room, plate, hall), duck, fx; self.x = np.zeros((2, N), np.float32)

    def put(self, x, i, g=1., pan=0.):
        """Add x (mono or stereo) at sample i; it stops dead where the music stops."""
        i = int(i); end = next(b for a, b in CUTS if i < b); x = np.atleast_2d(x)
        if i < 0: x = x[:, -i:]; i = 0
        if i + x.shape[1] > end: x = fade_end(x[:, :end - i].copy(), 480)
        if x.shape[0] == 1: x = np.vstack([x[0] * math.cos((pan + 1) * math.pi / 4), x[0] * math.sin((pan + 1) * math.pi / 4)]) * 1.4142
        self.x[:, i:i + x.shape[1]] += (g * x).astype(np.float32)

    def steps(self, bar, pattern, sounds, r, human=0., swing=.0, g=1., pan=0.):
        """One bar of sixteenths: 'X..x' with sounds = {'X': (list of variants, gain)}."""
        GRID.setdefault(self.name, {})[bar] = pattern
        for k, c in enumerate(pattern):
            if c in sounds: v, a = sounds[c]; self.put(v[r.integers(len(v))], at(bar, k) + (r.normal(0, human) + swing * (k % 2)) * SR, g * a * (r.normal(1, .07) if human else 1), pan)


def stereo(fn, *a, **k):
    """Two different versions of the same sound, left and right."""
    return np.vstack([fn(*a, **k), fn(*a, **k)])


# ---------------------------------------------------------------------- filters and dynamics
def biquad(x, kind, f, gain=0., q=.7):
    """RBJ equaliser: 'peak', 'low', 'high' (shelves), 'hp', 'lp'."""
    A = 10 ** (gain / 40); w = TAU * f / SR; c, s = math.cos(w), math.sin(w); al = s / 2 / q; r = 2 * math.sqrt(A) * al
    b, a = {'peak': ([1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A]), 'hp': ([(1 + c) / 2, -1 - c, (1 + c) / 2], [1 + al, -2 * c, 1 - al]), 'lp': ([(1 - c) / 2, 1 - c, (1 - c) / 2], [1 + al, -2 * c, 1 - al]),
            'low': ([A * (A + 1 - (A - 1) * c + r), 2 * A * (A - 1 - (A + 1) * c), A * (A + 1 - (A - 1) * c - r)], [A + 1 + (A - 1) * c + r, -2 * (A - 1 + (A + 1) * c), A + 1 + (A - 1) * c - r]),
            'high': ([A * (A + 1 + (A - 1) * c + r), -2 * A * (A - 1 + (A + 1) * c), A * (A + 1 + (A - 1) * c - r)], [A + 1 - (A - 1) * c + r, 2 * (A - 1 - (A + 1) * c), A + 1 - (A - 1) * c - r])}[kind]
    return signal.lfilter(np.array(b) / a[0], np.array(a) / a[0], x)


def chain(x, *eqs):
    for e in eqs: x = biquad(x, *e)
    return x


def narrow(x, w):
    """Pull the sides in."""
    m, s = x.mean(0), (x[0] - x[1]) / 2 * w; return np.vstack([m + s, m - s])


def warm(x, drive):
    """Soft saturation, the same for loud and quiet tracks: the highest peaks (one sample in 2000) are pressed by tanh(drive), quiet parts pass."""
    a = np.abs(x).max(0); p = np.quantile(a[a > 1e-4 * a.max()], .9995) / drive; return np.tanh(x / p) * p


@njit(cache=True, nogil=True)
def _follow(p, att, rel):
    y = np.empty(p.size); e = p[0]
    for i in range(p.size): e += (p[i] - e) * (att if p[i] > e else rel); y[i] = e
    return y


def squash(x, thr, ratio, att=.010, rel=.12, knee=6.):
    """Gain curve of a compressor that listens to both channels."""
    e = 10 * np.log10(_follow((x * x).mean(0), 1 - math.exp(-1 / att / SR), 1 - math.exp(-1 / rel / SR)) + 1e-9); o = e - thr
    return db(-(1 - 1 / ratio) * np.where(o < -knee / 2, 0, np.where(o > knee / 2, o, (o + knee / 2) ** 2 / 2 / knee)))


@njit(cache=True, nogil=True)
def _release(g, k):
    y = np.empty(g.size); e = 1.
    for i in range(g.size): e = min(g[i], e + (1 - e) * k); y[i] = e
    return y


def limiter(x, top=-1.2, look=.0025, rel=.09):
    """Look-ahead limiter on true peaks (4 times oversampled)."""
    p = np.abs(signal.resample_poly(x, 4, 1, axis=1)).max(0).reshape(-1, 4).max(1); m = int(look * SR); g = np.minimum(1, db(top) / np.maximum(p, 1e-9))
    g = _release(minimum_filter1d(g, 2 * m + 1), 1 - math.exp(-1 / rel / SR)); return x * uniform_filter1d(g, m + 1), g


def lufs(x):
    """Gated loudness of a stereo piece (BS.1770)."""
    m = int(.4 * SR); y = sum(S._k(c) ** 2 for c in np.pad(x, ((0, 0), (0, max(0, m - x.shape[1]))))); c = np.r_[0, np.cumsum(y)]; s = np.arange(0, y.size - m + 1, m // 4); z = (c[s + m] - c[s]) / m; L = -.691 + 10 * np.log10(z + 1e-12); g = L > -70
    g &= L > -.691 + 10 * np.log10(z[g].mean() + 1e-12) - 10 if g.any() else g; return -.691 + 10 * np.log10(z[g].mean() + 1e-12) if g.any() else -99.


# ====================================================================== drums
def T(sec): return np.arange(int(round(sec * SR))) / SR


def kick(v=1., tail=.075):
    """Fat modern kick: a sine that falls from 400 to 55 Hz, pressed hard, with a click on top."""
    r = rng('kick'); t = T(.34); f = 55 + 96 * np.exp(-t / .028) + 330 * np.exp(-t / .0035); e = np.minimum(1, t / .0005) * np.where(t < .07, 1, np.exp(-(t - .07) / tail))
    x = np.tanh(1.9 * np.sin(TAU * np.cumsum(f) / SR) * e) / .96 + .40 * shaped(t.size, lambda q: bp(q, 1500, 8000), r) * np.exp(-t / .0025) + .22 * shaped(t.size, lambda q: bp(q, 300, 1400), r) * np.exp(-t / .008); return fade_end(x * v, 960)


def boom(r, sec=1.8, f0=34., f1=95.):
    """The floor falls away: a sine sliding down, dust behind it."""
    t = T(sec); x = np.tanh(1.5 * np.sin(TAU * np.cumsum(f0 + (f1 - f0) * np.exp(-t / .16)) / SR)) * np.exp(-t / (sec * .28)) * np.minimum(1, t / .001); return fade_end(x + .35 * shaped(t.size, lambda f: bp(f, 60, 700, 1), r) * np.exp(-t / .12), 4800)


def clap(r, v=1.):
    """A yard full of hands: three quick bursts and a tail, hollow palms among them; stereo."""
    out = []; t = T(.26)
    hands = [(max(0, r.normal(.012, .007)), r.uniform(850, 1900), r.uniform(.4, 1), r.uniform(-1, 1)) for _ in range(9)]
    for c in (-1, 1):
        nz = shaped(t.size, lambda f: bp(f, 850, 6500, 1) * bump(f, 1500, .5, 7), r); e = sum(a * (t >= q) * np.exp(-np.maximum(t - q, 0) / d) for q, a, d in ((0, .8, .0035), (.009, .7, .0035), (.019, 1, .012))) + .16 * (t > .019) * np.exp(-t / .055); x = nz * e * .5
        for q, f, a, p in hands:
            i = int(q * SR); h = struck([f, f * 1.9, f * 3.1], [190, 330, 420], [1, .5, .3], .03); x[i:i + h.size] += h * a * (.6 + .4 * p * c) * .55
        out.append(fade_end(x, 960))
    return v * np.vstack(out)


def snare(r, v=1., tight=.05):
    """Short dembow snare, half timbale."""
    t = T(.2); body = sum(a * np.sin(TAU * f * t * (1 + .10 * np.exp(-t / .012))) * np.exp(-t / d) for f, a, d in ((196, 1, .045), (331, .6, .03), (512, .3, .02)))
    return fade_end(v * np.minimum(1, t / .0004) * (.6 * body + .55 * shaped(t.size, lambda f: bp(f, 1300, 9000, 1), r) * np.exp(-t / tight) + .3 * shaped(t.size, lambda f: bp(f, 2500, 12000), r) * np.exp(-t / .004)), 960)


def skin(r, f, v=1., sec=.32, kind='open'):
    """Hand drum of the coast (alegre, llamador, tumba), all tuned to A and D: 'open' tone, 'slap' or 'touch'."""
    t = T(sec); m = np.array([1, 1.59, 2.14, 2.30, 2.65, 2.92, 3.6]); w = {'open': (.055, 1, .10), 'slap': (.02, .9, .55), 'touch': (.012, .4, .12)}[kind]; a = np.array([1, .55, .35, .2, .2, .15, .1]) if kind != 'slap' else np.array([.35, .5, .8, .6, .7, .6, .5])
    d = w[0] * np.array([2.2, 1.2, .8, .7, .55, .5, .4]) * (sec / .32); ph = TAU * f * (t + .07 * .02 * (1 - np.exp(-t / .02))); x = sum(ai * np.sin(mi * ph) * np.exp(-t / di) for ai, mi, di in zip(a * r.uniform(.85, 1.15, 7), m, d))
    x = w[1] * x + w[2] * shaped(t.size, lambda q: bp(q, 900, 7000 if kind == 'slap' else 4000, 1), r) * np.exp(-t / (.009 if kind == 'slap' else .004)) * 2; return fade_end(v * x * np.minimum(1, t / .0007), 960)


def scrape(r, sec, v=1., speed=1.):
    """Guacharaca: a wire fork drawn over the notches of a cane; its tines arrive one after another, five resonances."""
    n = int((sec + .02) * SR); x = np.zeros(n); t = .0; k = 0
    while t < sec:
        u = t / sec
        for j in range(9): x[min(n - 1, int((t + r.exponential(.0024)) * SR))] += r.normal(1, .3) * (.55 + .45 * math.sin(math.pi * min(1, u * 1.25 + .15))) * r.choice([1, -1], p=[.8, .2])
        t += 1 / (speed * (118 + 60 * u) * r.normal(1, .06)); k += 1
    h = struck([2650, 3720, 5200, 7300, 9900], [700, 800, 1000, 1300, 1700], [.7, 1, .9, .6, .4], .008, .00003); return fade_end(v * signal.fftconvolve(x, h)[:n], 900)


def maraca(r, v=1., sec=.05):
    """Seeds thrown against the wall of a gourd."""
    return v * grain(r, sec, 4500, 13000, .12)


def hat(r, sec=.13, v=1.):
    """Open hi-hat."""
    f = np.sort(r.uniform(5200, 14000, 26)); t = T(sec); return fade_end(v * (.5 * shaped(t.size, lambda q: bp(q, 7000, 15000), r) * np.exp(-t / (sec * .4)) + struck(f, np.full(26, 3 / sec), r.normal(0, .14, 26), sec)), 1200)


def bell(v=1., f=587.3):
    """Cencerro, the bell of the timbales."""
    return v * struck(np.array([1, 1.505, 2.46, 3.71, 5.52]) * f, [26, 30, 55, 90, 140], [1, .8, .45, .3, .2], .28, .0004)


def crash(r, sec=3.2, v=1.):
    f = 420 * 2 ** (r.uniform(0, 1, 110) ** .8 * 5); t = T(sec); x = struck(f, 1.2 + 1.6 * (f / 3000) ** .8 * r.uniform(.6, 1.5, 110), r.normal(0, 1, 110) * np.minimum(1, f / 2500), sec, .0006) * .09
    return fade_end(v * (x + .35 * shaped(t.size, lambda q: bp(q, 3500, 14000, 1), r) * (np.exp(-t / .05) + .28 * np.exp(-t / (sec * .22)))), 9600)


# ====================================================================== tuned instruments
def bass(sec, m, v=1.):
    """Electric baby bass over a pure sub: overtones die quickly, the ground stays."""
    t = T(sec); f = hz(m); e = np.minimum(1, t / .003) * np.exp(-t / .7) * np.clip((sec - t) / .02, 0, 1); x = np.zeros(t.size)
    for k in range(1, int(min(24, 3200 / f)) + 1): x += [0, 1., .62, .42, .30][k] * np.exp(-t * (1 + k * 1.1)) * np.sin(k * TAU * f * t + .3 * (k > 1)) if k < 5 else .9 / k * np.exp(-t * (6 + k * 2.2)) * np.sin(k * TAU * f * t + k)
    return v * e * x


@njit(cache=True, nogil=True)
def _saw(n, inc, ph):
    """Sawtooth without aliasing (polyBLEP)."""
    y = np.empty(n); p = ph
    for i in range(n):
        d = inc[i]; v = 2 * p - 1
        if p < d: u = p / d; v -= u + u - u * u - 1
        elif p > 1 - d: u = (p - 1) / d; v -= u * u + u + u + 1
        y[i] = v; p += d
        if p >= 1: p -= 1
    return y


def supersaw(r, sec, m, v=1., spread=14., cut=(5200, 2200, .12), att=.004, rel=.05, voices=7):
    """Seven saws side by side, stereo; cut = brightness at the start, later, time between."""
    n = int(round(sec * SR)); t = np.arange(n) / SR; out = np.zeros((2, n))
    for j in range(voices):
        c = (j / (voices - 1) * 2 - 1); y = _saw(n, np.full(n, hz(m + c * spread / 100) / SR), r.uniform()); p = (c * (1 if j % 2 else -1) + 1) * math.pi / 4; out[0] += y * math.cos(p); out[1] += y * math.sin(p)
    e = np.minimum(1, t / att) * np.clip((sec - t) / rel, 0, 1); fc = cut[1] + (cut[0] - cut[1]) * np.exp(-t / cut[2]); return v * .3 * np.vstack([svf(c, fc, .8, 'low') for c in out]) * e


def squeeze(r, sec, m, v=1., low=.45, dark=4200., wet=7., high=0.):
    """Accordion, three reeds a key: one left, one right a little higher, one an octave below in the middle (high = a fourth, an octave above); the bellows lean into every note and let go."""
    t = T(sec); a, b = S.reed(r, sec, m, (-wet,), 1., dark), S.reed(r, sec, m, (wet,), 1., dark); o = S.reed(r, sec, m - 12, (-1.5,), 1., dark) * low + (S.reed(r, sec, m + 12, (2.,), 1., 5500.) * high if high else 0); e = (.72 + .62 * np.exp(-t / .055) + .10 * np.sin(math.pi * np.minimum(1, t / sec))) * np.clip((sec - t) / .05, 0, 1) ** .6 * v; n = min(a.size, o.size, t.size)
    return np.vstack([a[:n] + .45 * b[:n] + o[:n], b[:n] + .45 * a[:n] + o[:n]]) * e[:n]


def horn(r, sec, m, v=1.):
    """One brass player: the note is pushed up from below, bites, sinks back; louder means brighter, overtone by overtone."""
    t = T(sec); f = hz(m); e = np.minimum(1, t / .012) ** 1.5 * np.clip((sec - t) / .035, 0, 1) ** .8; bite = .50 + .85 * np.exp(-np.maximum(t - .012, 0) / .075) + .12 * np.minimum(1, t / .4)
    vib = np.clip((t - .18) / .25, 0, 1) * np.sin(TAU * r.uniform(5.1, 5.9) * t + r.uniform(0, 6)); ph = TAU * np.cumsum(f * (1 - .035 * np.exp(-t / .014) + .005 * vib)) / SR; y = np.zeros(t.size); knee = 700 + 1700 * v * bite
    for k in range(1, int(min(28, 11000 / f)) + 1): y += np.exp(-np.maximum(0, k * f - 800) / knee) * (1 + .8 * math.exp(-.5 * (math.log2(k * f / 1450) / .5) ** 2)) * np.sin(k * ph + k)
    return y * e * bite * v + .03 * v * svf(r.normal(size=t.size), 2600., 1.2) * np.exp(-t / .02)


def section(r, sec, m, v=1., low=True):
    """Three trumpets, two trombones an octave under them, nobody exactly together."""
    n = int((sec + .02) * SR); out = np.zeros((2, n))
    for d, c, p, g in ((0, -6, -.6, 1), (0, 5, .6, 1), (0, 0, 0, .8)) + (((-12, 3, -.3, 1.1), (-12, -4, .3, 1.1)) if low else ()):
        x = horn(r, sec, m + d + (c + r.normal(0, 2)) / 100, v * r.uniform(.92, 1.05)) * g; i = int(abs(r.normal(0, .003)) * SR); out[:, i:i + x.size] += np.outer([math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4)], x[:n - i])
    return out


def hey(r, v=1., sec=.26):
    """A street full of people shouts 'ey!'."""
    out = np.zeros((2, int((sec + .05) * SR))); hop = 88
    for j in range(16):
        s, p = [(1., r.uniform(150, 215)), (1.17, r.uniform(250, 340)), (1.35, r.uniform(330, 430))][j % 3]; k = int(sec * SR / hop) + 1; u = np.linspace(0, 1, k); e = np.maximum(curve(k, [(0, 0), (.12, 1), (.55, .8), (1, 0)]), 0)
        F = S.VOWEL[1] * s * (1 - u[:, None] ** 2) + S.VOWEL[2] * s * u[:, None] ** 2; x = S._throat(p * np.interp(u, [0, .25, 1], [.94, 1.08, .8]), e, .22 * e + .9 * np.exp(-u / .07) * np.minimum(1, u / .02), np.zeros(k), np.full(k, 5000.), F, hop, int(r.integers(1 << 30))); x = x / x.std(); q = r.uniform(-1, 1); i = int(abs(r.normal(0, .011)) * SR); m = min(x.size, out.shape[1] - i)
        out[:, i:i + m] += np.outer([math.cos((q + 1) * math.pi / 4), math.sin((q + 1) * math.pi / 4)], x[:m])
    return v * np.vstack([eq(c, lambda f: bp(f, 380, 10000, 1) * (1 + (f / 900) ** 2) ** .5 * lp(f, 4500, 1)) + .10 * c.std() * shaped(c.size, lambda f: bp(f, 2500, 10000, 1), r) * np.interp(np.arange(c.size), [0, 500, 3000, 9000], [0, 1, .5, 0]) for c in out]) * .1


def whistle(r, sec, chord, bend=0.):
    """The yellow train: a steam whistle of several pipes; bend = semitones it is pulled up over its length."""
    t = T(sec); p = np.clip(1 - np.exp(-t / .05), 0, 1) * np.clip((sec - t) / .06, 0, 1); x = np.zeros((2, t.size)); up = 2 ** (bend * (t / sec) ** 2 / 12)
    for i, m in enumerate(chord):
        F = hz(m) * (1 - .10 * (1 - p)) * up * (1 + .002 * wander(t.size, 11, r)); nz = r.normal(size=t.size); y = tone(F, p, (1, .12, .4, .06, .2, .03, .1)) + p * (.5 * svf(nz, F, 7) + .35 * svf(nz, F * 3, 8)); q = (i / max(1, len(chord) - 1) - .5) * 1.2
        x += np.outer([math.cos((q + 1) * math.pi / 4), math.sin((q + 1) * math.pi / 4)], y)
    return x + .12 * stereo(shaped, t.size, lambda f: bp(f, 1600, 9500, 1), r) * p


# ---------------------------------------------------------------------- transitions
def echo(x, g=.4):
    """Answers three sixteenths later on the other side, thin, twice."""
    y = chain(x, ('hp', 700.), ('lp', 5000.)); d = 3 * STEP; out = x.copy(); out[:, d:] += g * y[::-1, :-d]; out[:, 2 * d:] += g * g * y[:, :-2 * d]; return out


def rush(r, n, lo, hi, power=2., q=.9):
    """Noise that sweeps from lo to hi Hz and swells; stereo."""
    u = np.linspace(0, 1, n); return np.vstack([svf(r.normal(size=n), lo * (hi / lo) ** u ** 1.3, q) for _ in 'LR']) * u ** power


def glide(r, n, chord, rise=12.):
    """A chord of saws pulled upwards, opening its mouth."""
    u = np.linspace(0, 1, n); out = np.zeros((2, n))
    for m in chord:
        for c in (-9, 8): out[int(c > 0)] += _saw(n, hz(m + c / 100) * 2 ** (rise * u ** 2 / 12) / SR, r.uniform())
    return np.vstack([svf(c, 300 * 24 ** u, 1.1, 'low') for c in out]) * u ** 1.6


def thunder(r, sec=4., near=.5):
    """Cracks that tumble into a long roll."""
    t = T(sec); out = []
    roll = np.exp(-t / (sec * .28)) * np.exp(.55 * wander(t.size, 2.2, r)) * np.minimum(1, t / (.02 + .25 * (1 - near))); hits = [(0, 1)] + [(r.uniform(.03, .7), r.uniform(.3, .8)) for _ in range(6)]
    for _ in 'LR':
        x = 1.1 * shaped(t.size, lambda f: bp(f, 32, 190, 1), r) * roll + .28 * shaped(t.size, lambda f: bp(f, 150, 900, 1), r) * roll ** 1.4
        for q, a in hits: i = int(q * SR); x[i:] += near * a * shaped(t.size, lambda f: bp(f, 120, 4200, 1), r)[i:] * np.exp(-(t[i:] - q) / .05)
        out.append(x)
    return fade_end(np.vstack(out), SR)


# ====================================================================== the tune
HOOK1 = 'F5:.5 D5:.5 r:.5 F5:.5 D5:.5 r:.5 A5:.5 F5:.5 | Bb5:.5 G5:.5 r:.5 Bb5:.5 G5:.5 r:.5 D6:.5 Bb5:.5 | A5:.5 G5:.5 r:.5 A5:.5 G5:.5 r:.5 C#5:.5 E5:.5 | F5:.5 E5:.5 D5:1 r:2'
HOOK2 = 'F5:.5 D5:.5 r:.5 F5:.5 D5:.5 r:.5 A5:.5 F5:.5 | Bb5:.5 G5:.5 r:.5 Bb5:.5 G5:.5 r:.5 D6:.5 C6:.25 Bb5:.25 | A5:.5 F5:.5 r:.5 A5:.5 G5:.5 E5:.5 C#5:.5 E5:.5 | D5+D6:.5 r:1 C#5+C#6:.5 r:1 D5+D6:.5 r:.5'
HOOK3 = HOOK1.replace('D6:.5 Bb5:.5', 'D6:.5 C6:.25 Bb5:.25').replace('D5:1 r:2', 'D5:1 r:.5 A4:.25 C5:.25 D5:.25 F5:.25 G5:.25 A5:.25') + ' | D6:.5 Bb5:.5 r:.5 D6:.5 E6:.5 C6:.5 r:.5 E6:.5 | F6:.5 D6:.5 r:.5 F6:.5 E6:.25 C#6:.25 E6:.25 G6:.25 A6:.5 r:.5'
ROLL = 'D6:.5 Bb5:.5 r:.5 D6:.5 Bb5:.5 r:.5 F6:.5 D6:.5 | C6:.5 A5:.5 r:.5 C6:.5 A5:.5 r:.5 C6:.25 Bb5:.25 A5:.25 F5:.25 | Bb5:.5 G5:.5 Bb5:.5 G5:.5 Bb5:.5 A5:.5 G5:.5 E5:.5 | F5:.5 D5:.5 F5:.5 D5:.5 C#5:.5 E5:.5 G5:.5 A5:.5'        # WALTZ_END on the pianola
CHORDS = {6: 'Dm', 7: 'Gm', 8: 'A7', 9: 'Dm A7', 10: 'Dm', 11: 'Gm', 12: 'Dm A7', 13: 'Dm', 14: 'Bb', 15: 'F', 16: 'Gm Eo', 17: 'Dm A7', 22: 'Dm', 23: 'Gm', 24: 'A7', 25: 'Dm', 26: 'Bb C', 27: 'Dm A7'}
TRIAD = {'Dm': 'D F A', 'Gm': 'G Bb D', 'A7': 'A C# E G', 'Bb': 'Bb D F', 'C': 'C E G', 'F': 'F A C', 'Eo': 'E G Bb'}
CHOP = {'Dm': 'A3 D4 F4 A4', 'Gm': 'Bb3 D4 G4 Bb4', 'A7': 'G3 C#4 E4 A4', 'Bb': 'Bb3 D4 F4 Bb4', 'C': 'G3 C4 E4 G4', 'F': 'A3 C4 F4 A4', 'Eo': 'G3 Bb3 E4 G4'}
ROOT = {'Dm': ('D2', 'A1', 'F2'), 'Gm': ('G1', 'D2', 'Bb1'), 'A7': ('A1', 'E2', 'C#2'), 'Bb': ('Bb1', 'F2', 'D2'), 'C': ('C2', 'G1', 'E2'), 'F': ('F1', 'C2', 'A1'), 'Eo': ('E2', 'Bb1', 'G1')}     # root, fifth, third
UP = {b: 2 for b in range(22, 31)}                               # DROP B and the end stand a tone higher


def pitches(names): return [midi(q) for q in names.split()]
def chord_at(bar, step): c = CHORDS[bar].split(); return c[0] if len(c) == 1 or step < 8 else c[1]
def tones(c): return {S._PC[q[0]] + q.count('#') - q[1:].count('b') for q in TRIAD[c].split()}


def under(m, c):
    """The nearest chord tone at least a third below m."""
    return next(q for q in range(m - 3, m - 12, -1) if q % 12 in {x % 12 for x in tones(c)})


def note(role, i, sec, m): NOTES.append((role, i / SR, sec, int(m)))


def rubs(i, sec, m):
    """Does the tune sing a semitone beside m at that moment? Then the chord leaves m out."""
    return any(role in ('lead', 'waltz') and abs(q - m) % 12 in (1, 11) and min(t + d, i / SR + sec) - max(t, i / SR) > .05 for role, t, d, q in NOTES)


# ====================================================================== the parts
def build():
    """Everything that sounds, as a list of tracks."""
    r = rng('film score'); tr = {}
    def track(name, *a, **k): tr[name] = Track(name, *a, **k); return tr[name]
    DROP = [*range(6, 14), *range(22, 28)]; ROOMS = [14, 15, 16, 17]

    # ---- drums
    K = track('kick', 'drums', -14.2); kicks = []
    def boot(bar, pattern, g=1., x=None):
        GRID.setdefault('kick', {})[bar] = pattern
        for k, c in enumerate(pattern):
            if c != '.': v = g * {'X': 1, 'x': .8, 'o': .55}[c]; K.put(kick() if x is None else x, at(bar, k), v); kicks.append((at(bar, k), v))
    soft = chain(kick(), ('lp', 160.))
    boot(1, 'X...X...X...X...'); boot(2, 'X...X...X.......'); boot(4, 'o...o...o...o...', .8, soft); boot(5, 'o...o...........', 1.05, chain(kick(), ('lp', 420.)))      # no ground under the last two beats before the drop
    for b in DROP: boot(b, {9: 'X...X...X.......', 13: 'X.....X.....X...', 25: 'X...X...X...X.x.', 27: 'X...X...X.X.X...', 8: 'X...X...X..xX...', 12: 'X...X...X..xX...', 24: 'X...X...X..xX...'}.get(b, 'X...X...X...X...'))
    boot(14, 'X.........x.....', .9); boot(15, 'X.........x.....', .9); boot(16, 'X.......X.......', .9); boot(17, 'X...X...X.X.....', .95)
    boot(28, 'X...............')

    C = track('clap', 'drums', -19.5, .25, .10); claps = {'X': ([clap(r) for _ in range(5)], 1), 'x': ([clap(r) for _ in range(5)], .62)}
    for b in DROP: C.steps(b, {9: '....X.....X.....', 13: 'X.....X.....X...', 25: '....X.....X.X...', 26: '....X.......X...', 27: '....X...X.x.X...'}.get(b, '....X.....X.....' if b < 10 else '....X.....X.x...'), claps, r)
    for b, p in ((1, 'X...X...X...X...'), (2, 'X...X...X.......'), (4, '............x...'), (5, 'x...x...x.x.x.x.'), (17, 'x...x...x.x.xxxx'), (28, 'X...............')): C.steps(b, p, claps, r, g=.8)

    N_ = track('snare', 'drums', -21.5, .2, .08); sn = {'X': ([snare(r) for _ in range(5)], 1), 'x': ([snare(r) for _ in range(5)], .6), 'o': ([snare(r, 1, .03) for _ in range(5)], .32)}
    for b in range(22, 28): N_.steps(b, '...x..X....x..X.' if b < 27 else '...x..X.X.xxX...', sn, r)
    for b, p in ((5, 'o...o...o.o.oooo'), (9, '............oxxX'), (13, '..............ox'), (17, '........o.o.oxxX'), (21, 'o...o...o.o.oo..')): N_.steps(b, p[:14] if b in (5, 21) else p, sn, r)
    for b in (5, 21):                                            # the roll doubles before the silence
        for k in np.arange(8, 14, .5): N_.put(sn['o'][0][int(2 * k) % 5], at(b, k), .15 + .10 * (k - 8))

    G = track('guacharaca', 'drums', -25, .15); long_, short, up_ = [scrape(r, .20) for _ in range(6)], [scrape(r, .055, 1, 1.5) for _ in range(8)], [scrape(r, .07, 1, 1.3) for _ in range(8)]; fork = {'L': (long_, 1.), 's': (short, .75), 'S': (up_, 1.15)}
    for b in [1, 2, *DROP, 14, 15, 16, 17]: G.steps(b, {2: 'L.sSL.sSL.......', 9: 'L.sSL.sSL.sSssss', 13: 'L.sSL.sSL.sSL...', 27: 'L.sSL.sSL.sSL...'}.get(b, 'L.sSL.sSL.sSL.sS'), fork, r, .003, .009, .7 if b in ROOMS else 1, .32)

    M = track('maraca', 'drums', -29, .1); seeds = {'x': ([maraca(r) for _ in range(8)], 1), 'o': ([maraca(r, 1, .035) for _ in range(8)], .5)}
    for b in [1, 2, *DROP, 15, 16, 17]: M.steps(b, 'o.xoo.xoo.xoo.xo' if b != 2 else 'o.xoo.xoo.......', seeds, r, .003, .009, 1, -.45)
    O = track('hat', 'drums', -28.5, .1); hats = {'x': ([stereo(hat, r) for _ in range(4)], 1), 'X': ([stereo(hat, r, .22) for _ in range(4)], 1.2)}
    for b in [*range(8, 14), *range(22, 28)]: O.steps(b, '..x...x...x...x.' if b not in (9, 13, 27) else '..x...x...x.....', hats, r)

    L = track('llamador', 'drums', -27, .22); call = {'x': ([skin(r, 293.7, 1, .26) for _ in range(5)], 1)}
    for b in [1, 2, *DROP, 14, 15]: L.steps(b, '..x...x...x...x.' if b not in (2, 9, 13, 27) else '..x...x.........', call, r, .002, 0, 1, -.25)
    H = track('conga', 'drums', -22, .22); hands = {'O': ([skin(r, 220, 1, .36) for _ in range(5)], 1), 'o': ([skin(r, 220, 1, .3) for _ in range(5)], .7), 'S': ([skin(r, 247, 1, .2, 'slap') for _ in range(5)], .8), 't': ([skin(r, 220, 1, .1, 'touch') for _ in range(5)], .55), 'B': ([skin(r, 146.8, 1, .42) for _ in range(5)], 1.1)}
    for b in [1, 2, *DROP, *ROOMS]: H.steps(b, {1: 'B..OS.OOB..OS.OO', 2: 'B..OS.OOB.......', 9: 'ttStttOOttStBOOS', 13: 'B.OO.SB.OO.SBOOS', 25: 'ttStttOOttStOBOB', 27: 'ttStttOOB.O.B...', 17: 'ttStttOOttSOBOBO'}.get(b, 'ttStttOOttStttOO' if b % 2 else 'ttStttOOttSoOtOB'), hands, r, .003, .006, .8 if b in ROOMS else 1, .22)

    Ta = track('tambora', 'drums', -21, .2, .05); stick = lambda: struck(np.array([870, 1530, 2380, 3500]) * r.uniform(.98, 1.02), [75, 120, 180, 260], [1, .7, .5, .3], .09, .0002); big = lambda: both(skin(r, 110, 1, .4), stick() * .55, skin(r, 220, .5, .2, 'slap'))
    tam = {'X': ([big() for _ in range(4)], 1), 'x': ([stick() for _ in range(5)], .75), 'o': ([stick() for _ in range(5)], .35)}                     # two sticks: skin on 1 and 3, the wooden rim between
    for b in DROP: Ta.steps(b, {9: 'X..ox..oX.......', 13: 'X.....X.....X...', 27: 'X..ox..oX.X.X...'}.get(b, 'X..ox..oX..ox.o.'), tam, r, .001, 0, 1, .1)

    B_ = track('timbales', 'drums', -23, .25, .15); tb = {'h': ([S.kettledrum(r, 440, 1, .28) for _ in range(4)], 1), 'l': ([S.kettledrum(r, 330, 1, .34) for _ in range(4)], 1.1), 'g': ([S.kettledrum(r, 440, .7, .2) for _ in range(4)], .55)}
    for b, p in ((2, '......hhl.......'), (9, '..........ghhhll'), (13, '.gh..gl..gh..hhl'), (17, '............hhll'), (21, '.g.g.gg.gggggg..'), (25, '..........ghhlhl'), (27, '..........hhl...'), (1, '..............hl')): B_.steps(b, p, tb, r, .001, 0, 1, -.35)
    W = track('cencerro', 'drums', -28, .2); cow = {'X': ([bell()], 1), 'x': ([bell(1, 587.3)], .6)}
    for b in [10, 11, 12, *range(22, 27)]: W.steps(b, 'X...X.x.X...X.x.' if b < 14 else 'X.x.X.xxX.x.X.x.', cow, r, .002, 0, 1, .55)

    Z = track('crash', 'drums', -22, .1, .2, fx=lambda x: narrow(x, .8))
    for b, k, g in ((1, 0, 1), (1, 8, .5), (2, 0, .8), (2, 8, .9), (6, 0, 1.1), (10, 0, .9), (14, 0, .35), (22, 0, 1.2), (26, 0, 1), (28, 0, 1.3)): Z.put(stereo(crash, r), at(b, k), g)
    for b, k, n, g in ((1, 4, 2, .45), (1, 12, 2, .45), (2, 8, 2, .55), (10, 0, 6, .7), (26, 0, 6, .7), (28, 0, 4, 1.)):       # turned round, sucked into the hit
        x = stereo(crash, r, n * STEP / SR + .01)[:, ::-1][:, -n * STEP:]; Z.put(x * np.linspace(0, 1, x.shape[1]) ** 1.5, at(b, k) - x.shape[1], g)

    # ---- bass: root on 1 and 3, fifth, then a pick-up into the next beat
    Bs = track('bass', 'bass', -15.5, duck=.6, fx=lambda x: warm(chain(x, ('peak', 125., 4., .8), ('peak', 700., 3., .8)), 1.6)); GRID['bass'] = {}
    def low(bar, step, n, m, v=1.): i = at(bar, step); sec = n * STEP / SR; m = m + UP.get(bar, 0); Bs.put(bass(sec, m), i, v); note('bass', i, sec, m); g = list(GRID['bass'].get(bar, '.' * 16)); g[int(step)] = 'X'; GRID['bass'][bar] = ''.join(g)
    for b in [*DROP, *ROOMS]:
        for half in (0, 8):
            c = chord_at(b, half); R, F_, T_ = (midi(q) for q in ROOT[c]); nxt = midi(ROOT[chord_at(b, 8) if half == 0 else chord_at(b + 1, 0) if b + 1 in CHORDS else 'Dm'][0])
            if b == 13:
                if half == 0: low(13, 0, 3, midi('D2')); low(13, 6, 3, midi('A1')); low(13, 12, 3, midi('D2'))
            elif b == 27: low(b, half, 3, R if c != 'Dm' else midi('A1')); low(b, half + 4, 2 if half else 3, F_ if c != 'Dm' else midi('D2')); half or low(b, 6, 2, midi('F2'))
            elif b in (22, 23, 24, 25, 26): low(b, half, 2.7, R); low(b, half + 3, 2.4, R, .7); low(b, half + 6, 1.8, F_ if half == 0 or nxt == R else T_)
            elif b == 9 and half: low(b, 8, 3, R); low(b, 14, 1.8, midi('C#2'))
            else: low(b, half, 3.4, R); low(b, half + 4, 1.8, F_); low(b, half + 6, 1.8, T_ if half == 0 or nxt == R else F_ if abs(F_ - nxt) < 6 else T_)
    for k, m in ((0, 'D2'), (4, 'D2'), (8, 'D2'), (12, 'F2')): low(1, k, 3, midi(m))
    for k, m in ((0, 'G1'), (4, 'G1'), (8, 'A1')): low(2, k, 3 if k < 8 else 3.9, midi(m))
    low(28, 0, 12, midi('D2'), 1.); low(4, 0, 15, midi('D2'), .35); low(5, 0, 13.8, midi('A1'), .5); low(18, 0, 12, midi('D2'), .3)
    Sb = track('sub', 'bass', -29, duck=.8)                      # the pure ground an octave under notes that are too high to be felt
    for role, t, sec, m in [q for q in NOTES if q[0] == 'bass']:
        if m >= 37: x = np.exp(-T(sec) / .55) * np.sin(TAU * hz(m - 12) * T(sec)) * np.minimum(1, T(sec) / .006) * np.clip((sec - T(sec)) / .02, 0, 1); Sb.put(x, t * SR, .8)

    # ---- the tune
    A = track('accordion', 'lead', -14.9, .12, .16, duck=.15, fx=lambda x: warm(chain(x, ('hp', 230.), ('peak', 330., -2.5, 1.), ('peak', 1250., 2.5, .9), ('peak', 2700., 2., 1.), ('high', 9000., -3.)), 1.2))
    Q = track('accordion 2', 'lead', -23, .1, .22, fx=lambda x: chain(x, ('hp', 260.), ('peak', 1100., 3., .9)))
    Y = track('synth', 'lead', -25, 0, .25, duck=.4, fx=lambda x: echo(chain(x, ('hp', 320.))))
    J = track('brass', 'lead', -20.5, .12, .2, duck=.25, fx=lambda x: warm(chain(x, ('hp', 150.), ('peak', 1500., 1., .8), ('peak', 3000., 2., .8), ('peak', 350., -3., 1.)), 1.5))
    def sing(text, bar0, trk, play, gate=.86, up=0, harmony=None, role='lead', g=1.):
        for b, d, p in line(text):
            bar, step = bar0 + int(b // 4), (b % 4) * 4; i = at(bar, step); u = up + UP.get(bar, 0); sec = d * BEAT / SR * (gate if d < 1 else .92); acc = 1.1 if step in (0, 6, 12) else .95
            late = r.normal(0, .0025) * SR; acc *= r.normal(1, .05)
            for m in p:
                trk.put(play(sec, m + u), i - .006 * SR + late, g * acc); note(role, i, sec, m + u)
                if harmony and len(p) == 1 and m % 12 in tones(chord_at(bar, step)): h = under(m, chord_at(bar, step)); harmony[0].put(harmony[1](sec, h + u), i - .004 * SR, g * acc * harmony[2]); note('harmony', i, sec, h + u)
    acc_ = lambda sec, m: squeeze(r, sec, m); full = lambda sec, m: squeeze(r, sec, m, high=.4); acc2 = lambda sec, m: squeeze(r, sec, m, 1, .2, 3400); horns = lambda sec, m: section(r, sec, m, .9); saws = lambda sec, m: supersaw(r, sec, m)
    def flick(bars):                                            # a grace note from above on the first note of a cell
        for role, t, sec, m in [q for q in NOTES if q[0] == 'lead']:
            i = int(round(t * SR)); b, s = i // BAR + 1, i % BAR / STEP
            if b in bars and s in (0, 6): A.put(squeeze(r, .045, m + (1 if (m + 1 - UP.get(b, 0)) % 12 in (10, 5) else 2)), i - .05 * SR, .55)
    sing(HOOK1, 6, A, acc_); sing(HOOK2, 10, A, acc_, harmony=(Q, acc2, 1.)); sing(HOOK3, 22, A, full, harmony=(Q, acc2, 1.)); flick([6, 7, 8, 10, 11, 12, 22, 23, 24])
    sing(HOOK2, 10, J, horns, .8, -12, role='brass'); sing(HOOK3, 22, J, horns, .8, -12, role='brass'); sing(HOOK2, 10, Y, saws, .9, 0, role='synth', g=.8); sing(HOOK3, 22, Y, saws, .9, 0, role='synth', g=1.15)
    for bar, c, tune in ((9, 'Dm', 'r:2 D5:.25 Eb5:.25 D5:.25 C#5:.25 D5:.5 A4:.5'), (25, 'Dm', 'r:1.5 D5:.5 r:4')):                           # the brass answers in the long note
        sing(tune, bar, J, horns, .8, role='answer')
    for b in range(22, 27):                                      # stabs in the holes of the tune: F D ! F D ! A F
        for k in (4, 10):
            for m in pitches(CHOP[chord_at(b, k)])[1:]: J.put(section(r, .17, m + 2, .9, False), at(b, k) - .004 * SR, .5); note('stab', at(b, k), .17, m + 2)
    for b, k, c in ((13, 0, 'Dm'), (13, 6, 'A7'), (13, 12, 'Dm')):
        for m in pitches(CHOP[c]): J.put(section(r, .26, m, 1, False), at(b, k), .55); note('stab', at(b, k), .26, m)

    # ---- cold open: the first seven notes of the waltz, one blow each
    X = track('blows', 'lead', -12.8, .15, .3, fx=lambda x: warm(chain(x, ('hp', 120.), ('peak', 400., -2., .8)), 1.5)); GRID['blows'] = {1: 'X...X...X...X...', 2: 'X...X...X.......'}
    for (b, k), m, c in zip([(1, 0), (1, 4), (1, 8), (1, 12), (2, 0), (2, 4), (2, 8)], pitches('F5 D5 A5 F5 Bb5 G5 C#6'), 'Dm Dm Dm Dm Gm Gm A7'.split()):
        sec = .40 if (b, k) != (2, 8) else .60
        for q in {m, m - 12, *[x for x in pitches(CHOP[c]) if x < m - 2]}: X.put(section(r, sec, q, 1.05, q == m), at(b, k), .8 if q in (m, m - 12) else .45); note('blow', at(b, k), sec, q)
        X.put(squeeze(r, sec, m), at(b, k), 1.4); X.put(supersaw(r, sec, m, 1, 18, (9000, 2500, .1)), at(b, k), .9); X.put(supersaw(r, sec, m - 12, 1, 18, (6000, 1800, .1)), at(b, k), .8)

    for j, m in enumerate(pitches('E3 B3 E4 G4 B4 E5 G5 B5 E6')):                                                                               # the last blow, E minor, it rings out
        ring = np.exp(-T(2.2) / (.95 if j % 2 else .75)) * np.minimum(1, (2.2 - T(2.2)) / .5); X.put(section(r, 2.2, m, 1.05, False)[:, :ring.size] * ring, at(28), .78); note('blow', at(28), .9, m)
        if j > 2: X.put(squeeze(r, 2.2, m, 1, .2)[:, :ring.size] * ring ** 1.2, at(28), .55); X.put(supersaw(r, 2.2, m, 1, 18, (9000, 1200, .4)) * ring, at(28), .5)

    # ---- chords
    P_ = track('chops', 'pads', -24.5, .2, .08, duck=.2, fx=lambda x: chain(x, ('hp', 240.), ('peak', 330., -3., 1.), ('peak', 900., 2., .9))); GRID['chops'] = {}
    def chop(bar, k, n, g=1.):
        for m in pitches(CHOP[chord_at(bar, k)]): u = m + UP.get(bar, 0); sec = n * STEP / SR; rubs(at(bar, k), sec, u) or (P_.put(squeeze(r, sec, u, 1, 0, 3000, 9), at(bar, k) - .004 * SR, g), note('chord', at(bar, k), sec, u))
    for b in [*DROP, 15, 17]:
        p = {9: '..x...x...x.....', 13: '................', 27: '..x...x.........'}.get(b, '..x...x...x...xo' if b % 2 else '..x...x...xo..x.'); GRID['chops'][b] = p
        for k, c in enumerate(p):
            if c != '.': chop(b, k, 1.3 if c == 'x' else .8, 1 if c == 'x' else .6)
    D_ = track('pad', 'pads', -27, 0, .2, .1, duck=.8, fx=lambda x: chain(x, ('hp', 300.), ('lp', 6000.)))
    for b in [*range(10, 13), *range(22, 28), 17]:
        for half in (0, 8):
            for m in pitches(CHOP[chord_at(b, half)]): u = m + UP.get(b, 0) + (12 if m < 60 else 0); D_.put(supersaw(r, 1.2, u, 1, 16, (1800 if b < 20 else 2600, 1500, .5), .02, .08), at(b, half)); note('pad', at(b, half), 1.2, u)
    E_ = track('montuno', 'pads', -25, .2, .1, duck=.2); keys = []                                                                            # piano, from the middle of DROP B
    for b in range(24, 28):
        for j, k in enumerate((0, 2, 3, 5, 7, 8, 10, 11, 13, 15) if b < 27 else (0, 2, 3, 5, 7)):
            c = pitches(CHOP[chord_at(b, k)]); m = [c[1], c[2], c[3], c[2], c[1]][j % 5] + 14
            for q in (m, m + 12): rubs(at(b, k), .13, q) or (keys.append(((at(b, k) - at(24)) / SR + .05, .13, q, .75)), note('piano', at(b, k), .13, q))

    # ---- pianola, music box, far accordion
    U = track('pianola', 'lead', -18, .18, .1, fx=lambda x: chain(x, ('hp', 200.), ('peak', 3000., 2., .8))); roll = []
    for b, d, p in line(ROLL):
        for m in p:
            bar, k = 14 + int(b // 4), b % 4 * 4; roll += [((at(bar, k) - at(14)) / SR + .05, d * .6 * .75, q, v) for q, v in ((m, .8), (m + 12, .62))]; note('lead', at(bar, k), d * .45, m)
    for b in ROOMS:
        for k in (2, 6, 10, 14):
            for m in pitches(CHOP[chord_at(b, k)])[:3]: rubs(at(b, k), .12, m) or (roll.append(((at(b, k) - at(14)) / SR + .05, .12, m, .42)), note('chord', at(b, k), .12, m))
    mech = S.Piano(rng('film pianola'), .6); x = S.board(mech.play(roll, 10.6), rng('film board')); y = S.board(mech.play([(t, d, m, v) for t, d, m, v in roll if m > 60], 10.6), rng('film board 2')); U.put(fade_end(np.vstack([x + .3 * y, x - .3 * y]), 4800), at(14) - int(.05 * SR))
    x = S.board(S.Piano(rng('film piano'), .3).play(keys, 9.7), rng('film board')); E_.put(np.vstack([x, np.r_[np.zeros(300), x[:-300]]]), at(24) - int(.05 * SR))

    V = track('music box', 'lead', -25, .15, .22, .28); FA = track('far accordion', 'lead', -28, .1, .25, .45, fx=lambda x: chain(x, ('hp', 250.), ('lp', 2600.))); PP = track('pianola far', 'pads', -29, .1, .25, .28, fx=lambda x: chain(x, ('lp', 3000.)))
    wal = [q for q in line(S.WALTZ_A[0]) if q[0] < 24]; tick3 = BAR / 6; left = []       # eight bars of the waltz in four bars of film: a waltz bar is two beats
    wal = [q for q in wal if q[0] < 21] + [(21., 3., [midi('F#5')])]
    for b, d, p in wal:
        i = at(18) + int(b * tick3); m = p[0]; V.put(S.tine(m + 12, 2.2), i, .6, -.15); V.put(S.tine(m, 2.6), i, .8, .15); note('waltz', i, d * tick3 / SR, m)
        if b >= 12: sec = d * tick3 / SR * .97; FA.put(squeeze(r, sec, m - 12, 1, 0, 2600, 9), i, 1. if b < 20 else .8); note('waltz', i, sec, m - 12)
    for j, (c, b) in enumerate(zip([*S.WALTZ_A[1].split()[:7], 'B7'], [*S.WALTZ_A[2].split()[:7], 'B2'])):                                     # the eighth bar turns to B7: the next drop is in E minor
        i = j * 3 * tick3 / SR; left.append((i + .05, 1.1, midi(b), .34)); note('bass', at(18) + i * SR, 1.1, midi(b))
        for k in (1, 2):
            for m in S.CHORD.get(c, pitches('A3 D#4 F#4')):
                if (j < 7 or k < 2) and not rubs(at(18) + i * SR + k * tick3, .3, m): left.append((i + .05 + k * tick3 / SR, .3, m, .22)); note('chord', at(18) + i * SR + k * tick3, .3, m)
    x = S.board(S.Piano(rng('film pianola'), .8).play(left, 10.), rng('film board 3')); PP.put(np.vstack([x, np.r_[np.zeros(500), x[:-500]]]), at(18) - int(.05 * SR))
    for k, m, g in ((0, 'F5', 1.), (5.33, 'D5', .8), (13.33, 'A5', .85), (18.67, 'F5', .7), (24., 'D5', .45)):                                  # the end: a few notes left over
        i = at(29, k); V.put(S.tine(midi(m) + 14, 1.6), i, .9 * g, -.15); V.put(S.tine(midi(m) + 2, 1.9), i, .7 * g, .15); note('waltz', i, .8, midi(m) + 2)

    # ---- gaita: a cane flute over the last drop
    F = track('gaita', 'lead', -26, .1, .25, fx=lambda x: echo(chain(x, ('peak', 1350., -3., .8), ('high', 5000., 3.)), .3))
    sing('r:1 A5:.25 D6:.25 r:1 F6:.25 E6:.25 D6:1 | r:1 Bb5:.25 D6:.25 r:1 G6:.25 F6:.25 D6:1 | r:1 C#6:.25 E6:.25 r:1 A6:.25 G6:.25 E6:1', 22, F, lambda sec, m: S.fife(r, max(sec, .13), m), role='gaita')
    sing('r:1 D6:.25 F6:.25 r:.5 A6:1.5', 12, F, lambda sec, m: S.fife(r, max(sec, .13), m), role='gaita', g=.8)

    # ---- filtered tune under the rising town
    I = track('behind the door', 'lead', -24, 0, .2, .2)
    x = np.zeros((2, 2 * BAR))
    for b, d, p in line('F5:.5 D5:.5 r:.5 F5:.5 D5:.5 r:.5 A5:.5 F5:.5 | A5:.5 G5:.5 r:.5 A5:.5 G5:.5 r:.5 C#6:.5'):
        i = int(b * BEAT); y = squeeze(r, d * .6 * .86, p[0]); x[:, i:i + y.shape[1]] += y * (.5 + b / 7); note('lead', at(4) + i, d * .52, p[0])
    u = np.linspace(0, 1, 2 * BAR); I.put(np.vstack([svf(c, 350 * 14 ** u, 1.2, 'low') for c in x]), at(4)); drone = np.zeros((2, int(2.875 * BAR)))
    for m, a in (('D3', 0), ('A3', 0), ('D4', 1), ('E4', 2), ('C#4', 2)): i = a * BAR; y = squeeze(r, (drone.shape[1] - i if a != 0 or m == 'A3' else 2 * BAR) / SR, midi(m), 1, 0, 2200) if (m, a) != ('D4', 1) else squeeze(r, BAR / SR, midi(m), 1, 0, 2200); drone[:, i:i + y.shape[1]] += y; note('pad', at(3) + i, y.shape[1] / SR, midi(m))
    v = np.linspace(0, 1, drone.shape[1]); DR = track('drone', 'pads', -27, 0, .2, .3); DR.put(np.vstack([svf(c, 260 * 9 ** v, .9, 'low') for c in drone]) * (.12 + v ** 1.5), at(3))
    town(track, r); air(track, r); return tr, kicks


def town(track, r):
    """The town's own noises: they start one by one and fall into step."""
    base = np.array([2349.3, 3520, 4698.6, 7040, 9397.])          # the little hammer is tuned to D and A
    ham = lambda v: both(struck(base * r.uniform(.997, 1.003), np.array([26, 34, 60, 100, 150]), np.array([1, .7, .5, .3, .15]) * r.uniform(.7, 1.2, 5), .3, .0001) * .5, struck([172, 318, 560], [60, 80, 120], [1, .7, .4], .1) * .2, grain(r, .004, 2500, 13000, .05, 1) * .2) * v
    def key(v): return both(grain(r, .016, 900, 7500, .04, 1) * .62, struck(np.array([1240, 2380, 3650, 5200]) * r.uniform(.94, 1.06), [150, 200, 260, 340], [.7, 1, .7, .4], .06) * .36, struck([210, 460, 930], [75, 95, 140], [.8, .7, .5], .09) * .12) * v
    saw = lambda sec: scrape(r, sec, 1, .75) * .6 + grain(r, sec + .02, 900, 5200, .3, 1)[:int((sec + .02) * SR)] * .35
    Hm = track('hammer', 'noises', -25, .2, .15); Ty = track('typewriter', 'noises', -24, .2); Ck = track('clock', 'noises', -37, .2, .1); Sw = track('saw', 'noises', -27, .2)
    hs, ks = {'X': ([ham(1) for _ in range(5)], 1), 'x': ([ham(1) for _ in range(5)], .6)}, {'x': ([key(1) for _ in range(9)], 1), 'o': ([key(1) for _ in range(9)], .6)}
    for b, p in ((3, '........X..x..X.'), (4, 'X..x..X.X..x..X.'), (5, 'X.xxX.xxXxXxXx..'), (14, '..x...X...x...X.'), (15, '..x...X...x...X.'), (16, 'X...X...X...X...'), (17, 'X...X...X.X.X.X.')): Hm.steps(b, p, hs, r, .001 if b > 3 else .003, 0, .45 + .15 * (b % 3), .3)
    for b, p in ((4, '..oo..xo.oxo..xo'), (5, 'xoxoxoxoxoxoxx..'), (14, 'x.oxo.xox.oxo.xo'), (15, 'x.oxoxxox.oxo.xo'), (16, 'xoxoxoxoxoxoxoxo'), (17, 'xoxoxoxoxoxoxoxo')): Ty.steps(b, p, ks, r, .002, .005, .5 if b == 4 else .8 if b < 16 else 1, -.35)
    tk = {'x': ([S.tick(r, s) for s in (1., 1.03)], 1), 'o': ([S.tick(r, s) for s in (.72, .75)], .8)}
    for b in (3, 4, 5, 14, 15, 16, 18, 19): Ck.steps(b, 'x...o...x...o...' if b != 5 else 'x.o.x.o.x.o.x...', tk, r, 0, 0, 1 if b < 18 else .4, .1)
    ss = {'L': ([saw(.21) for _ in range(4)], 1), 's': ([saw(.07) for _ in range(4)], .8)}
    for b, p in ((4, '........L.ssL.ss'), (5, 'L.ssL.ssL.ssL...')): Sw.steps(b, p, ss, r, .003, .006, .7 if b == 4 else 1, -.15)
    Bl = track('bells', 'noises', -26, .1, .3, .3)
    ratio = np.array([.5, 1, 1.183, 1.506, 2, 2.514, 2.662, 3.011, 4.166, 5.433]); t60 = np.array([9, 5, 5, 3, 3, 1.8, 1.6, 1.6, 1., .7]); amp = np.array([.26, .5, .4, .22, 1, .3, .24, .46, .3, .2])
    big = lambda third: np.vstack([struck(np.where(ratio == 1.183, third, ratio) * hz(69) * .5 + s, 6.9 / t60, amp, 4., .001) for s in (-.35, .35)])                                      # A, the bell Father Nicanor begged for
    Bl.put(big(1.183), at(4), .5); Bl.put(big(1.26), at(5), .8)
    for b, k, f, g in ((5, 8, 2637, .25), (15, 14, 2793.8, .5), (16, 6, 2349.3, .5), (16, 14, 2637, .5), (17, 14, 3520, .6)): Bl.put(S.ding(f, 1.2), at(b, k), g, .3)
    Cu = track('cuckoo', 'noises', -25, .15, .2, .2)
    for b, k, m, d in ((3, 10, 77, .24), (3, 13, 74, .36), (5, 0, 81, .24), (5, 3, 77, .3), (15, 4, 81, .2), (15, 6, 77, .25)):
        if b != 5: Cu.put(S.cuckoo(r, m, d), at(b, k), .8, -.4); note('cuckoo', at(b, k), d, m)
    Ro = track('rooster', 'noises', -30, 0, .3, .4); x = S.rooster(rng('film rooster')); Ro.put(S.air(x, 14), at(3, .5), 1, -.3)
    He = track('crowd', 'noises', -24, .2, .15); shout = [hey(r) for _ in range(4)]
    for b, k, g in ((1, 0, .8), (2, 0, .8), (2, 8, 1.), (8, 4, .5), (8, 10, .5), (9, 14, .8), (10, 4, .5), (10, 10, .5), (11, 4, .5), (11, 10, .5), (13, 12, 1), *[(b, k, .7) for b in range(22, 27) for k in (4, 10)], (28, 0, 1.)): He.put(shout[int(k + b) % 4], at(b, k), g)


def air(track, r):
    """Weather, whistles, everything that rises or falls."""
    Rv = track('river', 'noises', -34, 0, 0, .1, fx=lambda x: narrow(x, .7)); x = S.river(); y = np.vstack([x[:3 * BAR], x[9 * SR:9 * SR + 3 * BAR]]); Rv.put(y * np.interp(np.arange(3 * BAR), [0, 4000, 1.6 * BAR, 2.6 * BAR], [0, 1, 1, .3]), at(3))
    Rs = track('riser', 'noises', -22.5, 0, .2, fx=lambda x: narrow(x, .75))
    for b, n in ((5, 14 * STEP), (21, 14 * STEP)): Rs.put(rush(r, n, 350, 9500), at(b), 1); Rs.put(glide(r, n, (57, 61, 64) if b == 5 else (59, 63, 66)), at(b), .7)
    Rs.put(rush(r, BEAT, 900, 7000, 2.5), at(10) - BEAT, .4); Rs.put(rush(r, BEAT, 900, 7000, 2.5), at(26) - BEAT, .4); Rs.put(rush(r, 2 * BEAT, 500, 9000, 2.5), at(28) - 2 * BEAT, .5)
    Dn = track('faller', 'noises', -28, 0, .3)
    for b in (6, 14, 22, 28): Dn.put(rush(r, BAR, 700, 9000, 1.6)[:, ::-1], at(b), 1)
    Bm = track('boom', 'noises', -21, fx=lambda x: warm(x, 1.3))
    for b, k, g, m in ((1, 0, 1, 26), (2, 8, .8, 33), (6, 0, .9, 26), (10, 0, .5, 26), (18, 0, .5, 26), (22, 0, .9, 28), (28, 0, 1., 28)): Bm.put(boom(r, 1.8, hz(m)), at(b, k), g)      # it lands on the root of the bar
    Tr = track('train whistle', 'noises', -23, 0, .2, .3); d = pitches('D5 F5 A5 D6'); a7 = pitches('A4 C#5 E5 A5')
    Tr.put(whistle(r, .5, d), at(1), 1.); Tr.put(whistle(r, .26, a7), at(5, 0), .5); Tr.put(whistle(r, .26, a7), at(5, 4), .6); Tr.put(whistle(r, .85, a7, 5), at(5, 8), .9); Tr.put(whistle(r, .4, [m + 2 for m in d]), at(28), .6)
    Rn = track('rain', 'noises', -29, 0, .05, .1, fx=lambda x: narrow(x, .7)); z = S.rain_zinc(); n = 30 * STEP; e = np.interp(np.arange(n), [0, .55 * BAR, BAR, n], [0, .4, .75, 1.]) ** 1.3; Rn.put(np.vstack([z[:n], z[12 * SR:12 * SR + n]]) * e, at(20))
    Th = track('thunder', 'noises', -22, 0, 0, .15, fx=lambda x: narrow(warm(x, .9), .5)); Th.put(thunder(r, 4., .25), at(20), .6); Th.put(thunder(r, 3., 1.), at(21), 1.)
    Wd = track('wind', 'noises', -30, 0, 0, .1, fx=lambda x: narrow(x, .7)); w = S.wind_low(); n = int(2.75 * BAR); y = np.vstack([w[:n], w[7 * SR:7 * SR + n]]); u = np.linspace(0, 1, n); g = np.interp(u, [0, .2, .55, .85, .97, 1], [0, .7, 1, .55, .06, 0]); Wd.put(y * g, at(28, 4))


# ====================================================================== the desk
def mix(tr, kicks):
    """Tracks -> five stems -> music. Returns stems (before the limiter) and the limited sum."""
    t = np.arange(int(.42 * SR)) / SR; dip = np.minimum(1, np.maximum(0, 1 - ((t - .045) / .24).clip(0, 1)) ** 1.6); push = np.zeros(N)
    for i, v in kicks: m = min(dip.size, N - i); push[i:i + m] = np.maximum(push[i:i + m], v * dip[:m]); a = max(0, i - 96); push[a:i] = np.maximum(push[a:i], np.linspace(0, v, i - a))
    rr = [rng('room %d' % k) for k in range(6)]
    rooms = [np.vstack([S.space(rr[k], .38, .6, .002, [(.007 + .002 * k, .3, 6000), (.013 + .003 * k, .25, 5000)], 24000) for k in (0, 1)]), np.vstack([S.space(rr[k], 1.25, .55, .008) for k in (2, 3)]), np.vstack([S.space(rr[k], 3.0, .4, .03) for k in (4, 5)])]
    stems = {}; sends = {}
    for name in list(tr):
        k = tr.pop(name); x = k.x.astype(float); x = k.fx(x) if k.fx else x; g = db(k.lufs - lufs(x)); x *= g * (1 - k.duck * push) if k.duck else g; stems.setdefault(k.stem, np.zeros((2, N))); stems[k.stem] += x
        for j, s in enumerate(k.sends):
            if s: sends.setdefault((k.stem, j), np.zeros((2, N))); sends[k.stem, j] += s * x
        TABLE.append((k.stem, name, k.lufs, [lufs(x[:, at(a):at(b)]) for _, a, b in PARTS])); SOLO.update({name: x.astype(np.float32)} if name in KEEP else {})
    for (stem, j), w in sends.items():
        w = chain(w, ('hp', [180., 280., 240.][j]), ('lp', [9000., 8000., 5500.][j]))
        for a, b in CUTS: y = signal.fftconvolve(w[:, a:b], rooms[j], axes=1)[:, :b - a] * 2.2; stems[stem][:, a:b] += y if b == N else fade_end(y, 480)
    d = stems['drums']; stems['drums'] = warm(d * (1 + .5 * squash(d, -24, 6, .003, .09)), 1.05) * .75; stems['bass'] = chain(stems['bass'], ('hp', 32.))
    side = {'pads': 1., 'lead': .85}
    for k, w in side.items(): m, s = stems[k].mean(0), (stems[k][0] - stems[k][1]) / 2; s = chain(s, ('hp', 200.)) * w; stems[k] = np.vstack([m + s, m - s])
    total = sum(stems.values()); g = squash(total, -14, 2., .02, .18) * db(GAIN + np.interp(np.arange(N) / BAR + 1, *zip(*FADER)))
    for k in stems:
        stems[k] = chain(stems[k] * g, ('hp', 26.), *MASTER)
        for a, b in STOPS: stems[k][:, a:b] = 0
        stems[k][:, -int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)) ** 2; stems[k][:, -48:] = 0
    y, lim = limiter(sum(stems.values()))
    for a, b in STOPS: y[:, a:b] = 0
    return stems, y, lim


GAIN = 1.8; MASTER = [('low', 110., 1., .7), ('peak', 320., -2., 1.), ('peak', 750., -2., 1.), ('peak', 1500., -1.5, 1.), ('high', 11000., -2.)]
FADER = [(1, 0), (2.99, 0), (3, -6), (4, -4), (5, -3), (5.88, -1.6), (5.9, 0), (13.99, 0), (14, -2.6), (16.99, -2.6), (17, -1.6), (17.9, -.6), (18, 0), (18.01, -5), (20, -4), (21, -2.5), (21.88, -1.2), (21.9, .3), (22, .3), (28.2, .3), (28.8, 0), (31, 0)]
TABLE, SOLO, KEEP = [], {}, os.environ.get('FILM_KEEP', '').split(',')
PARTS = [('open', 1, 3), ('grow', 3, 6), ('A1', 6, 10), ('A2', 10, 14), ('rooms', 14, 18), ('waltz', 18, 20), ('rain', 20, 22), ('B', 22, 28), ('end', 28, 31)]


def guide(stems):
    """music.json: everything the editor can hang a picture on, in seconds and in frames (60 a second)."""
    f = lambda i: {'t': round(i / SR, 4), 'frame': i // 800, 'bar': i // BAR + 1, 'beat': round(i % BAR / BEAT + 1, 3)}; js = {'bpm': 100, 'fps': 60, 'seconds': 72.0, 'sample_rate': SR}
    js['sections'] = [{'name': n, 'from': f(at(a)), 'to': f(at(b + 1))} for n, a, b in (('COLD OPEN', 1, 2), ('GROW', 3, 5), ('DROP A', 6, 13), ('ROOMS', 14, 17), ('WALK WEST', 18, 21), ('DROP B', 22, 27), ('END', 28, 30))]
    hits = [(1, 0, 3, 'first blow'), (1, 4, 2, 'blow'), (1, 8, 2, 'blow'), (1, 12, 2, 'blow'), (2, 0, 3, 'blow'), (2, 4, 2, 'blow'), (2, 8, 3, 'last blow before the dead stop'), (4, 0, 1, 'church bell'), (5, 0, 1, 'church bell, whistle'), (6, 0, 3, 'DROP A'), (10, 0, 3, 'brass comes in'), (13, 0, 2, 'band stop 1'), (13, 6, 2, 'band stop 2'), (13, 12, 2, 'band stop 3'),
            (14, 0, 2, 'rooms start, thin'), (18, 0, 1, 'soft boom, waltz starts'), (20, 0, 1, 'far thunder'), (21, 0, 2, 'near thunder'), (22, 0, 3, 'DROP B, a tone higher'), (26, 0, 3, 'climb starts'), (27, 12, 2, 'top note'), (28, 0, 3, 'last hit')]
    js['hits'] = [{**f(at(b, k)), 'power': p, 'what': w} for b, k, p, w in hits]; js['claps_in_the_holes_of_the_tune'] = [f(at(b, k)) for b in (6, 7, 8, 9, 10, 11, 12, 22, 23, 24, 25) for k in (4, 10)]
    js['silences'] = [{'from': f(a), 'to': f(b)} for a, b in STOPS]; js['risers'] = [{'from': f(a), 'to': f(b), 'what': w} for a, b, w in ((at(5), at(5, 14), 'big: whistle, snare roll'), (at(9, 12), at(10), 'short'), (at(21), at(21, 14), 'big: thunder, snare roll'), (at(25, 12), at(26), 'short'), (at(27, 8), at(28), 'into the last hit'))]
    js['fills'] = [{'from': f(at(b, a)), 'to': f(at(b, c)), 'what': w} for b, a, c, w in ((2, 6, 9, 'timbales'), (9, 8, 16, 'brass answers, timbales'), (13, 0, 16, 'band stops with drums in between'), (17, 8, 16, 'claps and snare'), (25, 8, 16, 'run upwards, timbales'), (27, 8, 16, 'run to the top note'))]
    js['town_noises'] = {k: [f(at(b, s)) for b in GRID[k] if b in (3, 4, 5, 14, 15, 16, 17) for s, c in enumerate(GRID[k][b]) if c != '.'] for k in ('hammer', 'typewriter', 'saw', 'clock')}; js['bells'] = [f(at(b, k)) for b, k in ((4, 0), (5, 0), (5, 8), (15, 14), (16, 6), (16, 14), (17, 14))]
    js['tune'] = [{**f(round(t * SR)), 'midi': m} for role, t, _, m in NOTES if role in ('lead', 'waltz')]
    js['last_notes'] = [f(at(29, k)) for k in (0, 5.33, 13.33, 18.67, 24)]; js['pattern_grid'] = {k: {str(b): p for b, p in sorted(v.items())} for k, v in GRID.items()}; return js


def main():
    tr, kicks = build(); stems, y, lim = mix(tr, kicks); sf.write(os.path.join(SPF, 'music.wav'), y.T, SR, 'PCM_24')
    for k, x in stems.items(): sf.write(os.path.join(SPF, f'stem_{k}.wav'), x.T, SR, 'PCM_24'); print('stem %-8s peak %5.1f dB ' % (k, 20 * math.log10(np.abs(x).max())), ' '.join('%s %.1f' % (n, lufs(x[:, at(a):at(b)])) for n, a, b in PARTS))
    with open(os.path.join(SPF, 'music.json'), 'w', encoding='utf-8') as f: json.dump(guide(stems), f, indent=1)
    with open(os.path.join(SPF, 'notes.json'), 'w', encoding='utf-8') as f: json.dump(NOTES, f)
    for k, x in SOLO.items(): sf.write(os.path.join(SPF, f'solo_{k}.wav'), x.T, SR, 'FLOAT')
    print('%-26s %6s ' % ('loudness of the tracks', 'set') + ' '.join('%6s' % p[0] for p in PARTS))
    for stem, name, set_, l in sorted(TABLE, key=lambda q: q[0]): print('%-8s %-17s %6.1f ' % (stem, name, set_) + ' '.join('%6.1f' % v if v > -70 else '     .' for v in l))
    k = int(lim.argmin()); print('limiter: at most %.1f dB (bar %.3f, bars pressed more than 3 dB: %s), in the drops on average %.1f dB' % (20 * math.log10(lim.min()), k / BAR + 1, sorted({int(i // BAR) + 1 for i in np.flatnonzero(lim < db(-3))}), 20 * np.log10(np.r_[lim[at(6):at(14)], lim[at(22):at(28)]]).mean()))


if __name__ == '__main__': main()
