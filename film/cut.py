"""The cutting room: puts takes, captions and sound together after a plan (edit_book.py, edit_slow.py).

cut.py <plan> <out.mp4> [size=3840x2160] [from=0 to=99] [jobs=6] [takes=<folder>] [cq=17]      from and to in seconds
Everything is measured in the units of a 3840 x 2160 picture and in frames (60 a second, a beat is 36).
"""
import functools, importlib, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import av, numpy as np
from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageFont
WORK = os.environ['MACONDO_WORK']; HOME = os.path.join(WORK, 'film'); TAKES = os.environ.get('TAKES', os.path.join(HOME, 'takes')); FPS, BEAT, BAR = 60, 36, 144
BLACK = r'C:\Windows\Fonts\NotoSansSC-VF.ttf'; SERIF = r'C:\Windows\Fonts\NotoSerifSC-VF.ttf'
ITALIC = r'C:\Windows\Fonts\CALISTI.TTF'
SUN, PAPER, WINE, INK, TEAL, ROSE = '#FFC928', '#FFF4DC', '#8E1B1B', '#1B0F0A', '#1FA59A', '#FF5E7E'; CREAM, STRAW, GOLD = '#FFF9EA', '#F6E0AC', '#E9BE64'


# ---------------------------------------------------------------- letters
@functools.lru_cache(64)
def font(size, weight=900, face=BLACK): f = ImageFont.truetype(face, size); f.set_variation_by_axes([weight]); return f


@functools.lru_cache(256)
def words(text, size, fill=SUN, edge=WINE, deep=INK, weight=900, face=BLACK, turn=0., track=0, depth=None):
    """A line like a painted shop sign: bright face, thick rim, a hard edge that falls to the lower right. Drawn for a picture 3840 wide."""
    f = font(size, weight, face); rim = max(2, round(size * .055)); d = round(size * .075) if depth is None else depth; w = sum(f.getlength(c) + track for c in text) if track else f.getlength(text); a, b = f.getmetrics(); W, H = int(w + 4 * rim + 2 * d + 20), int(a + b + 4 * rim + 2 * d)
    m = Image.new('L', (W, H)); t = ImageDraw.Draw(m); x, y = 2 * rim + 6, 2 * rim
    def put(draw, col, stroke):
        if not track: return draw.text((x, y), text, col, f, stroke_width=stroke, stroke_fill=col)
        q = x
        for c in text: draw.text((q, y), c, col, f, stroke_width=stroke, stroke_fill=col); q += f.getlength(c) + track
    put(t, 255, rim); face_ = Image.new('L', (W, H)); put(ImageDraw.Draw(face_), 255, 0); side = m.copy()
    for i in range(1, d + 1): side = ImageChops.lighter(side, ImageChops.offset(m, i, i))
    im = Image.new('RGBA', (W, H), deep); im.putalpha(side); im.paste(Image.new('RGBA', (W, H), edge), (0, 0), m); im.paste(Image.new('RGBA', (W, H), fill), (0, 0), face_)
    im = im.rotate(turn, Image.BICUBIC, True) if turn else im; return im.crop(im.getbbox())


@functools.lru_cache(64)
def plain(text, size, fill=PAPER, weight=500, face=SERIF, track=0):
    """A quiet line with a soft shadow."""
    f = font(size, weight, face); w = sum(f.getlength(c) + track for c in text) - track; a, b = f.getmetrics(); p = size // 2; im = Image.new('RGBA', (int(w + 2 * p), int(a + b + 2 * p)), fill); m = Image.new('L', im.size); d = ImageDraw.Draw(m); x = p
    for c in text: d.text((x, p), c, 255, f); x += f.getlength(c) + track
    s = m.filter(ImageFilter.MaxFilter(2 * (size // 40) + 1)).filter(ImageFilter.GaussianBlur(size / 11)).point(lambda v: min(255, int(v * 1.9))); o = Image.new('RGBA', im.size, '#000000'); o.putalpha(s); im.putalpha(m); o.alpha_composite(im); return o


TIGHT = {'，': .50, '：': .56, '》': .60}                                         # full-width signs carry half a square of nothing on one side


@functools.lru_cache(64)
def row(text, size, weight=600, track=0, fill=CREAM, face=SERIF, low=None):
    """A line of a book: signs set close, a faint shadow, no rim. fill runs down to low when given. Its own margin is size on every side."""
    f = font(size, weight, face) if weight else ImageFont.truetype(face, size); a, b = f.getmetrics(); x, xs = 0., []
    for c in text: x -= .5 * size if c == '《' else 0; xs.append(x); x += f.getlength(c) * TIGHT.get(c, 1) + (min(track, 4) if '!' < c < '\u0250' else track)
    if text[0] == '《': xs = [v + .02 * size for v in xs]
    m = Image.new('L', (int(x - track + 2 * size), a + b + 2 * size)); d = ImageDraw.Draw(m)
    for c, q in zip(text, xs): d.text((size + q, size), c, 255, f)
    n, wide, near = (np.asarray(i, np.float32) / 255 for i in (m, m.filter(ImageFilter.GaussianBlur(size * .30)), m.filter(ImageFilter.GaussianBlur(size * .045)))); dark = 1 - (1 - np.clip(wide * .9, 0, .45)) * (1 - np.clip(near * 1.1, 0, .45)); al = n + dark * (1 - n)
    c0, c1 = (np.array(ImageColor.getrgb(c), np.float32) for c in (fill, low or fill)); g = np.clip((np.arange(m.height) - size - .22 * a) / (.86 * a), 0, 1)[:, None, None]; o = np.zeros(n.shape + (4,), np.float32); o[..., :3] = (c0 * (1 - g) + c1 * g) * (n / np.maximum(al, 1e-4))[..., None]; o[..., 3] = al * 255; return Image.fromarray(o.clip(0, 255).astype(np.uint8), 'RGBA')


@functools.lru_cache(8)
def corner(w, h, side, top, reach=1900):
    """How much a corner is darkened: from nothing at the height top to full at the lower edge (top < 0: at the upper edge, from the height -top), most on that side."""
    k = w / 3840; y = np.arange(h) / k; x = np.arange(w) / k; x = 3840 - x if side == 'r' else x; g = np.clip((y - top) / (2160 - top), 0, 1) if top > 0 else np.clip((-top - y) / -top, 0, 1); g = g * g * (3 - 2 * g); r = np.nonzero(g)[0]; r = slice(r[0], r[-1] + 1); return r, (g[r, None] * (.30 + .70 * np.exp(-(x / reach) ** 2))[None])[..., None].astype(np.float32)


def shade(pic, side, top, deep, reach=1900):
    r, m = corner(pic.shape[1], pic.shape[0], side, top, reach); pic[r] = (pic[r] * (1 - deep * m) + .5).astype(np.uint8)


@functools.lru_cache(32)
def rule(length, wide=6):
    """The gold line beside a name, with the same faint shadow as the letters."""
    p = 48; m = Image.new('L', (wide + 2 * p, length + 2 * p)); m.paste(255, (p, p, p + wide, p + length)); s = m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(150, v * 2)); o = Image.new('RGBA', m.size, '#000000'); o.putalpha(s); g = Image.new('RGBA', m.size, GOLD); g.putalpha(m); o.alpha_composite(g); return o


def over(pic, im, x, y, s, k, alpha=1., wipe=1.):
    """Lays im with its middle at (x, y), s times as big, on the array pic whose scale is k. wipe < 1: only its beginning is there yet, with a soft edge."""
    w, h = max(1, round(im.width * s * k)), max(1, round(im.height * s * k)); q = im.resize((w, h), Image.BICUBIC if s * k > .6 else Image.LANCZOS) if (w, h) != im.size else im; a = np.array(q, np.float32); X, Y = round(x * k - w / 2), round(y * k - h / 2); H, W = pic.shape[:2]
    x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X + w, W), min(Y + h, H)
    if x0 >= x1 or y0 >= y1: return
    if wipe < 1: a[..., 3] *= np.clip((wipe * 1.3 - np.arange(w) / w) / .3, 0, 1)
    a = a[y0 - Y:y1 - Y, x0 - X:x1 - X]; m = a[..., 3:] * (alpha / 255); b = pic[y0:y1, x0:x1]; b[...] = (b * (1 - m) + a[..., :3] * m + .5).astype(np.uint8)


# ---------------------------------------------------------------- how a caption moves; t = frames since it came, left = frames until it goes
def slam(t, left): return 1 + 1.5 * math.exp(-t / 1.7) - .10 * math.exp(-((t - 6) / 2.6) ** 2) + .0007 * t, min(1, (t + 1) / 2)
def pop(t, left): return (1 + .28 * math.exp(-t / 3) * math.cos(t / 2.1) if t > 1 else .75) * (1 - .25 * max(0, 1 - left / 4)), min(1, (t + 1) / 3, left / 4)
def rise(t, left): return 1, min(1, t / 14, left / 12)
def still(t, left): return 1, 1


class Caption:
    """text may be a function of t (a number that runs up). at = middle."""
    def __init__(self, start, end, text, size, at, move=slam, quiet=False, shake=0, slide=(0, 0), **look): self.start, self.end, self.text, self.size, self.at, self.move, self.quiet, self.shake, self.slide, self.look = start, end, text, size, at, move, quiet, shake, slide, look

    def draw(self, pic, n, k):
        if not self.start <= n < self.end: return
        t = n - self.start; s, a = self.move(t, self.end - n); im = (plain if self.quiet else words)(self.text(t) if callable(self.text) else self.text, self.size, **self.look); j = self.shake * math.exp(-t / 5); u = math.exp(-t / 5)
        over(pic, im, self.at[0] + j * math.sin(t * 2.7) + self.slide[0] * u, self.at[1] + j * math.cos(t * 3.9) + self.slide[1] * u, s, k, a)


def eased(t, a, b): t = min(1, max(0, (t - a) / (b - a))); return 1 - (1 - t) ** 3


class Name:
    """What is seen, low in a corner like the heading of a chapter: a gold rule, the name, the same in Spanish. side = l or r, deep = how much the corner is darkened behind it."""
    def __init__(self, start, end, text, spanish, side='l', deep=.55): self.start, self.end, self.text, self.spanish, self.side, self.deep = start, end, text, spanish, side, deep

    def draw(self, pic, n, k):
        if not self.start <= n < self.end: return
        t = (n - self.start + 1) * (1.5 if self.end - self.start < 64 else 1); out = min(1, (self.end - n) / 9); left = self.side == 'l'; shade(pic, self.side, 1360, self.deep * eased(t, 0, 12) * out)
        h = round(250 * eased(t, 0, 12)); over(pic, rule(h), 239 if left else 3840 - 239, 1724 + h / 2, 1, k, out)
        for im, size, y, a, z in ((row(self.text, 136, 600, 26), 136, 1788, 2, 17), (row(self.spanish, 76, 0, 4, STRAW, ITALIC), 76, 1932, 7, 24)):
            w = im.width - 2 * size; u = eased(t, a, z); over(pic, im, (300 + w / 2 if left else 3840 - 300 - w / 2) - (1 - u) * (26 if left else -26), y, 1, k, out, u)


def runs_to(n, form='{:,}', frames=26):
    """A number that races up to n and stops."""
    return lambda t: form.format(round(n * (1 - (1 - min(1, t / frames)) ** 3)))


# ---------------------------------------------------------------- pictures
class Take:
    """Pictures of a file by number, forwards mostly."""
    def __init__(self, name): self.f = av.open(os.path.join(TAKES, name + '.mkv')); self.s = self.f.streams.video[0]; self.s.thread_type = 'AUTO'; self.at = -1; self.it = None

    def __call__(self, i, size):
        if self.it is None or i < self.at or i > self.at + 40: self.f.seek(int(i / FPS / self.s.time_base), stream=self.s); self.it = self.f.decode(self.s); self.at = -1
        while self.at < i:
            try: self.last = next(self.it)
            except StopIteration: break
            self.at = round(float(self.last.pts * self.s.time_base) * FPS)
        return self.last.to_ndarray(format='rgb24', width=size[0], height=size[1], src_colorspace='ITU709', src_color_range='MPEG', dst_color_range='JPEG', interpolation='AREA' if size[0] < self.last.width else 'BICUBIC')


_open = {}
def take(name, i, size):
    if name not in _open:
        if len(_open) > 5: _open.pop(next(iter(_open))).f.close()
        _open[name] = Take(name)
    return _open[name](i, size)


@functools.lru_cache(32)
def curve(gain, gamma, contrast):
    v = np.arange(256) / 255.; v = np.clip(v * gain, 0, 1.6) ** (1 / gamma); v = v / (1 + np.maximum(v - .8, 0) * .55); v = .5 + (v - .5) * contrast; return (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)


def grade(p, gain=1., gamma=1., contrast=1.04, colour=1., tint=0.):
    """tint: how much of the yellow of lamps is taken out."""
    p = np.stack([curve(gain * g, gamma, contrast)[p[..., i]] for i, g in enumerate((1 - .10 * tint, 1., 1 + .30 * tint))], -1) if tint else curve(gain, gamma, contrast)[p]
    if colour == 1: return p
    q = p.astype(np.int32); g = ((q[..., 0] * 54 + q[..., 1] * 183 + q[..., 2] * 19) >> 8)[..., None]; return np.clip(g + ((q - g) * int(colour * 128) >> 7), 0, 255).astype(np.uint8)


def zoomed(p, z, dx=0., dy=0.):
    """The picture z times as big round its middle, moved by dx, dy (shares of the width)."""
    if z == 1 and not dx and not dy: return p
    h, w = p.shape[:2]; cw, ch = w / z, h / z; x = min(max((w - cw) / 2 + dx * w, 0), w - cw); y = min(max((h - ch) / 2 + dy * w, 0), h - ch); return np.asarray(Image.fromarray(p).resize((w, h), Image.BILINEAR, box=(x, y, x + cw, y + ch))).copy()


class Shot:
    """A take on the time line. skip = its first picture; speed; punch = push on every beat given in hits; flash = white at its start; box = part of the screen (x, y, w, h in shares) for split screens."""
    def __init__(self, start, end, name, skip=0, speed=1., punch=.045, hits=(0,), flash=0., shake=0., box=None, look=(), zoom=(1., 1.), aim=(0., 0.)): self.start, self.end, self.name, self.skip, self.speed, self.punch, self.hits, self.flash, self.shake, self.box, self.look, self.zoom, self.aim = start, end, name, skip, speed, punch, hits, flash, shake, box, dict(look), zoom, aim

    def draw(self, pic, n):
        t = n - self.start; H, W = pic.shape[:2]; x, y, w, h = (0, 0, 1, 1) if self.box is None else self.box; X, Y, X1, Y1 = round(x * W), round(y * H), round((x + w) * W), round((y + h) * H); p = grade(take(self.name, self.skip + round(t * self.speed), (W, H)), **self.look)
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * t / max(1, self.end - self.start - 1); z *= 1 + self.punch * max([math.exp(-(t - b) / 5) for b in self.hits if t >= b] or [0]); s = self.shake * math.exp(-t / 6)
        if self.box is not None: z *= max((X1 - X) / W, (Y1 - Y) / H)
        q = zoomed(p, max(z, 1), self.aim[0] + s * math.sin(t * 2.9), self.aim[1] + s * math.cos(t * 3.7)) if self.box is None else self.part(p, X1 - X, Y1 - Y, z / max((X1 - X) / W, (Y1 - Y) / H)); f = self.flash * math.exp(-t / 4)
        if f > .01: q = np.clip(q + 255 * f, 0, 255).astype(np.uint8)
        pic[Y:Y1, X:X1] = q

    def part(self, p, w, h, z):
        """Cut out of the middle (or where aim points) what fills a field of w x h."""
        H, W = p.shape[:2]; s = max(w / W, h / H) * z; cw, ch = w / s, h / s; x = min(max((W - cw) / 2 + self.aim[0] * W, 0), W - cw); y = min(max((H - ch) / 2 + self.aim[1] * W, 0), H - ch); return np.asarray(Image.fromarray(p).resize((w, h), Image.BILINEAR, box=(x, y, x + cw, y + ch))).copy()


def picture(plan, n, size):
    pic = np.zeros((size[1], size[0], 3), np.uint8); k = size[0] / 3840
    for s in plan.shots:
        if s.start <= n < s.end: s.draw(pic, n)
    for f in getattr(plan, 'veils', ()): f(pic, n, k)
    for c in plan.captions: c.draw(pic, n, k)
    for f in getattr(plan, 'over_all', ()): f(pic, n, k)
    return pic


# ---------------------------------------------------------------- file
def reel(name, size, final=True):
    f = av.open(name, 'w'); s = f.add_stream('h264_nvenc', rate=FPS); s.width, s.height, s.pix_fmt = *size, 'yuv420p'; s.time_base = __import__('fractions').Fraction(1, 15360); big = size[0] / 3840
    s.options = {'preset': 'p6', 'rc': 'vbr', 'cq': os.environ.get('CQ', '17'), 'b': '0', 'maxrate': f'{int(110 * max(big ** 2, .1))}M', 'bufsize': f'{int(220 * max(big ** 2, .1))}M', 'g': '60', 'bf': '2', 'profile': 'high', 'forced-idr': '1'}; c = s.codec_context; c.color_range = 1; c.colorspace = 1; c.color_primaries = 1; c.color_trc = 1; return f, s


def piece(job):
    a, b, size, name, plan = job; sys.path.insert(0, os.path.dirname(__file__)); edit = importlib.import_module(plan); f, s = reel(name, size)
    for n in range(a, b):
        v = av.VideoFrame.from_ndarray(picture(edit, n, size), 'rgb24').reformat(format='yuv420p', src_colorspace='ITU709', dst_colorspace='ITU709', src_color_range='JPEG', dst_color_range='MPEG'); v.pts = (n - a) * 256; v.time_base = s.time_base; [f.mux(p) for p in s.encode(v)]
    [f.mux(p) for p in s.encode(None)]; f.close(); return name


def main():
    plan, out, *rest = sys.argv[1:]; o = dict(a.split('=') for a in rest); size = tuple(map(int, o.get('size', '3840x2160').split('x'))); sys.path.insert(0, os.path.dirname(__file__)); os.environ['TAKES'] = o.get('takes', TAKES); os.environ['CQ'] = o.get('cq', '17'); import sound; edit = importlib.import_module(plan); a, b = round(float(o.get('from', 0)) * FPS), min(edit.END, round(float(o.get('to', 999)) * FPS)); step = 120
    os.makedirs(HOME + '/pieces', exist_ok=True); jobs = [(i, min(i + step, b), size, f'{HOME}/pieces/{plan}_{i:05d}.mp4', plan) for i in range(a, b, step)]
    with ProcessPoolExecutor(int(o.get('jobs', 6))) as pool: names = list(pool.map(piece, jobs))
    x = sound.mix(edit)[:, round(a / FPS * 48000):round(b / FPS * 48000)]; f = av.open(out, 'w', options={'movflags': 'faststart'}); first = av.open(names[0]); v = f.add_stream_from_template(first.streams.video[0]); u = f.add_stream('aac', rate=48000); u.layout = 'stereo'; u.bit_rate = 320000; first.close(); packets = []
    for (i, *_), m in zip(jobs, names):
        g = av.open(m)
        for p in g.demux(video=0):
            if p.dts is None: continue
            d = round((i - a) / FPS / p.time_base); p.pts += d; p.dts += d; p.stream = v; f.mux(p)
        g.close(); os.remove(m)
    for i in range(0, x.shape[1], 1024): q = av.AudioFrame.from_ndarray(np.ascontiguousarray(x[:, i:i + 1024], np.float32), 'fltp', 'stereo'); q.sample_rate = 48000; q.pts = i; [f.mux(p) for p in u.encode(q)]
    [f.mux(p) for p in u.encode(None)]; f.close(); print(out, f'{(b - a) / FPS:.2f} s', os.path.getsize(out) >> 20, 'MB')


if __name__ == '__main__': main()
