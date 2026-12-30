"""The sound of the trailer: the music of score.py and the noises that go with cuts and captions. mix(edit) -> 2 x n, 48 kHz."""
import io, os, sys, zipfile
import numpy as np, soundfile as sf
from scipy import signal
HOME = os.path.join(os.environ['MACONDO_WORK'], 'film'); SR = 48000; MOD = os.path.join(os.path.dirname(__file__), '..', '..', '模组', 'macondo-1.0.0.jar')
db = lambda v: 10 ** (v / 20)


def town(event):
    """A noise of the map, mono, 48 kHz."""
    with zipfile.ZipFile(MOD) as z: x, sr = sf.read(io.BytesIO(z.read(f'assets/macondo/sounds/{event}.ogg')))
    return signal.resample_poly(x, 160, 147) if sr == 44100 else x


def band(x, lo, hi): return signal.sosfilt(signal.butter(2, (lo, hi), 'bandpass', fs=SR, output='sos'), x)


def whoosh(sec=.45, top=.6, seed=1):
    """Air going past: a band of noise that climbs and falls, loudest at `top` of its length."""
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / n; e = np.where(t < top, (t / top) ** 2.5, ((1 - t) / (1 - top)) ** 1.6); x = r.normal(size=n); out = np.zeros(n)
    for lo, hi, c in ((200, 700, .15), (600, 1800, .45), (1500, 5000, .75), (4000, 11000, 1.)): out += band(x, lo, hi) * np.exp(-((e - c) / .33) ** 2)
    out *= e; return out / np.abs(out).max()


def thud(sec=.5, f0=130, f1=42, seed=2):
    n = int(sec * SR); t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t / .035); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .16); k = np.random.default_rng(seed).normal(size=n) * np.exp(-t / .006); x += .35 * band(k, 900, 7000) * 2; return np.tanh(1.6 * x) / 1.1


def click(seed=3):
    n = int(.03 * SR); t = np.arange(n) / SR; return band(np.random.default_rng(seed).normal(size=n), 1800, 6000) * np.exp(-t / .004) * 1.5 + .4 * np.sin(2 * np.pi * 1900 * t) * np.exp(-t / .005)


def smash(seed=4):
    """A block of ice that breaks as blocks break in the game: short crunchy grains, then splinters."""
    r = np.random.default_rng(seed); n = int(1.1 * SR); x = np.zeros(n)
    for i in range(90): a = int((r.exponential(.09) if i > 14 else r.uniform(0, .05)) * SR); f = r.uniform(1800, 9000); m = int(r.uniform(.01, .09) * SR); t = np.arange(m) / SR; g = np.sin(2 * np.pi * f * t) * np.exp(-t / r.uniform(.004, .03)) * r.uniform(.1, 1) ** 2; e = min(n, a + m); x[a:e] += g[:e - a] if a < n else 0
    t = np.arange(n) / SR; x += .8 * band(r.normal(size=n), 700, 6000) * np.exp(-t / .035); return x / np.abs(x).max()


def score(a=0., b=72., stem='music'):
    """A stretch of the music, in seconds."""
    m, _ = sf.read(f'{HOME}/{stem}.wav', start=round(a * SR), stop=round(b * SR)); return m.T.copy()


def faded(x, a=.01, b=.01):
    x = np.array(x, float); n, m = max(1, int(a * SR)), max(1, int(b * SR)); x[..., :n] *= np.linspace(0, 1, n); x[..., -m:] *= np.linspace(1, 0, m); return x


def mix(edit):
    n = round(edit.END / 60 * SR); y = np.zeros((2, n + SR * 4)); m = edit.music() if hasattr(edit, 'music') else score(); y[:, :m.shape[1]] += m[:, :y.shape[1]] * db(getattr(edit, 'MUSIC', 0))
    for at, x, level, pan in edit.noises():
        a = round(at / 60 * SR); x = np.asarray(x) * db(level); x = np.stack([x * np.sqrt((1 - pan) / 2) * 1.414, x * np.sqrt((1 + pan) / 2) * 1.414]) if x.ndim == 1 else x
        if a < 0: x, a = x[:, -a:], 0
        e = min(y.shape[1], a + x.shape[1]); y[:, a:e] += x[:, :e - a]
    y = y[:, :n]; p = np.abs(y).max(0); over = np.maximum(1, p / db(-2)); w = int(.004 * SR); from_ = signal.windows.hann(2 * w + 1); g = 1 / over
    from scipy.ndimage import minimum_filter1d
    g = np.convolve(minimum_filter1d(g, 2 * w + 1), from_ / from_.sum(), 'same'); return (y * g).astype(np.float32)
