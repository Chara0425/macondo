"""Small NBT toolkit: typed values, SNBT text -> typed values, binary writer and reader."""
import gzip
import re
import struct

import numpy as np


class Byte(int): pass
class Short(int): pass
class Int(int): pass
class Long(int): pass
class Float(float): pass
class Double(float): pass
class ByteArray(list): pass
class IntArray(list): pass
class LongArray:                      # wraps a numpy int64/uint64 array
    def __init__(self, a): self.a = np.asarray(a)


# ------------------------------------------------------------------ SNBT parser
_NUM = re.compile(r'^[+-]?(?:\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)([bslfdBSLFD]?)$')
_ESC = {'n': '\n', 't': '\t', 's': ' ', '"': '"', "'": "'", '\\': '\\'}


class _P:
    def __init__(self, s): self.s, self.i = s, 0

    def ws(self):
        while self.i < len(self.s) and self.s[self.i].isspace(): self.i += 1

    def fail(self, m): raise ValueError(f'SNBT: {m} at {self.i}: ...{self.s[max(0, self.i-30):self.i+30]!r}')

    def quoted(self):
        q = self.s[self.i]; self.i += 1; out = []
        while True:
            if self.i >= len(self.s): self.fail('unterminated string')
            c = self.s[self.i]; self.i += 1
            if c == '\\':
                e = self.s[self.i]; self.i += 1
                if e == 'u':
                    out.append(chr(int(self.s[self.i:self.i+4], 16))); self.i += 4
                else: out.append(_ESC.get(e, e))
            elif c == q: return ''.join(out)
            else: out.append(c)

    def value(self):
        self.ws(); c = self.s[self.i]
        if c == '{':
            self.i += 1; d = {}
            while True:
                self.ws()
                if self.s[self.i] == '}': self.i += 1; return d
                if self.s[self.i] in '"\'': k = self.quoted()
                else:
                    j = self.i
                    while self.s[self.i] not in ':' and not self.s[self.i].isspace(): self.i += 1
                    k = self.s[j:self.i]
                self.ws()
                if self.s[self.i] != ':': self.fail('expected :')
                self.i += 1; d[k] = self.value(); self.ws()
                if self.s[self.i] == ',': self.i += 1
                elif self.s[self.i] != '}': self.fail('expected , or }')
        if c == '[':
            m = re.match(r'\[\s*([BIL])\s*;', self.s[self.i:])
            kind = None
            if m: kind = m.group(1); self.i += m.end()
            else: self.i += 1
            out = []
            while True:
                self.ws()
                if self.s[self.i] == ']': self.i += 1; break
                out.append(self.value()); self.ws()
                if self.s[self.i] == ',': self.i += 1
                elif self.s[self.i] != ']': self.fail('expected , or ]')
            return {'B': ByteArray, 'I': IntArray, 'L': LongArray}[kind](out) if kind else out
        if c in '"\'': return self.quoted()
        j = self.i
        while self.i < len(self.s) and self.s[self.i] not in ',}]' and not self.s[self.i].isspace(): self.i += 1
        t = self.s[j:self.i]
        if t == 'true': return Byte(1)
        if t == 'false': return Byte(0)
        m = _NUM.match(t)
        if m:
            suf = m.group(1).lower(); body = t[:-1] if suf else t
            if suf == 'b': return Byte(int(body))
            if suf == 's': return Short(int(body))
            if suf == 'l': return Long(int(body))
            if suf == 'f': return Float(float(body))
            if suf == 'd' or any(x in body for x in '.eE'): return Double(float(body))
            return Int(int(body))
        if not t: self.fail('empty value')
        return t


def snbt(text):
    """Parse SNBT text (what you would type after /summon) into typed values."""
    p = _P(text); v = p.value(); p.ws()
    if p.i != len(p.s): p.fail('trailing text')
    return v


# ------------------------------------------------------------------ binary
def _tag(v):
    if isinstance(v, (Byte, bool)): return 1
    if isinstance(v, Short): return 2
    if isinstance(v, Long): return 4
    if isinstance(v, (int, np.integer)): return 3
    if isinstance(v, Float): return 5
    if isinstance(v, float): return 6
    if isinstance(v, ByteArray): return 7
    if isinstance(v, str): return 8
    if isinstance(v, IntArray): return 11
    if isinstance(v, LongArray): return 12
    if isinstance(v, (list, tuple)): return 9
    if isinstance(v, dict): return 10
    raise TypeError(type(v))


def _str(s):
    b = s.encode('utf-8', 'surrogatepass')
    if any(ord(c) > 0xFFFF for c in s):            # modified UTF-8: astral characters as surrogate pairs
        b = b''.join((c if ord(c) <= 0xFFFF else ''.join(chr(x) for x in struct.unpack('>2H', c.encode('utf-16-be')))).encode('utf-8', 'surrogatepass') for c in s)
    return struct.pack('>H', len(b)) + b


def _payload(v, out):
    t = _tag(v)
    if t == 1: out.append(struct.pack('>b', int(v)))
    elif t == 2: out.append(struct.pack('>h', v))
    elif t == 3: out.append(struct.pack('>i', v))
    elif t == 4: out.append(struct.pack('>q', v))
    elif t == 5: out.append(struct.pack('>f', v))
    elif t == 6: out.append(struct.pack('>d', v))
    elif t == 7: out.append(struct.pack('>i', len(v)) + bytes((x & 255) for x in v))
    elif t == 8: out.append(_str(v))
    elif t == 11: out.append(struct.pack(f'>i{len(v)}i', len(v), *v))
    elif t == 12: out.append(struct.pack('>i', len(v.a)) + v.a.astype('>u8' if v.a.dtype.kind == 'u' else '>i8').tobytes())
    elif t == 9:
        if not v: out.append(b'\0' + struct.pack('>i', 0)); return
        kinds = {_tag(x) for x in v}
        if len(kinds) > 1:                         # 1.21.5+ wraps mixed lists in {"": value}
            v = [x if isinstance(x, dict) else {'': x} for x in v]; k = 10
        else: k = kinds.pop()
        out.append(struct.pack('>bi', k, len(v)))
        for x in v: _payload(x, out)
    else:
        for k, x in v.items():
            out.append(struct.pack('>b', _tag(x)) + _str(k)); _payload(x, out)
        out.append(b'\0')


def dumps(root):
    out = [b'\x0a\0\0']; _payload(root, out); return b''.join(out)


def save_gz(path, root):
    with gzip.open(path, 'wb') as f: f.write(dumps(root))


class _R:
    def __init__(self, b): self.b, self.i = b, 0
    def u(self, f):
        n = struct.calcsize('>' + f); r = struct.unpack_from('>' + f, self.b, self.i); self.i += n; return r[0]
    def s(self):
        n = self.u('H'); r = self.b[self.i:self.i+n].decode('utf-8', 'surrogatepass'); self.i += n; return r
    def v(self, t):
        if t == 1: return Byte(self.u('b'))
        if t == 2: return Short(self.u('h'))
        if t == 3: return Int(self.u('i'))
        if t == 4: return Long(self.u('q'))
        if t == 5: return Float(self.u('f'))
        if t == 6: return Double(self.u('d'))
        if t == 7:
            n = self.u('i'); r = ByteArray(np.frombuffer(self.b, 'i1', n, self.i).tolist()); self.i += n; return r
        if t == 8: return self.s()
        if t == 9:
            k = self.u('b'); n = self.u('i'); return [self.v(k) for _ in range(n)]
        if t == 10:
            d = {}
            while True:
                k = self.u('b')
                if k == 0: return d
                name = self.s(); d[name] = self.v(k)
        if t == 11:
            n = self.u('i'); r = IntArray(np.frombuffer(self.b, '>i4', n, self.i).tolist()); self.i += 4*n; return r
        if t == 12:
            n = self.u('i'); r = LongArray(np.frombuffer(self.b, '>i8', n, self.i).astype('i8')); self.i += 8*n; return r
        raise ValueError(t)


def loads(b):
    r = _R(b); t = r.u('b'); r.s(); return r.v(t)


def load_gz(path):
    with gzip.open(path, 'rb') as f: return loads(f.read())


def to_snbt(v, depth=0):
    """Readable dump, for looking at what the game wrote."""
    if isinstance(v, dict): return '{' + ', '.join(f'{k}: {to_snbt(x)}' for k, x in v.items()) + '}'
    if isinstance(v, (ByteArray, IntArray)): return f'[{type(v).__name__[0]};' + ','.join(map(str, v[:12])) + (',..' if len(v) > 12 else '') + ']'
    if isinstance(v, LongArray): return f'[L; {len(v.a)} longs]'
    if isinstance(v, list): return '[' + ', '.join(to_snbt(x) for x in v) + ']'
    if isinstance(v, str): return repr(v)
    return str(v) + {Byte: 'b', Short: 's', Long: 'L', Float: 'f', Double: 'd'}.get(type(v), '')


def command_text(v):
    """SNBT as commands want it: typed numbers, quoted keys and strings."""
    if isinstance(v, dict): return '{' + ','.join(f'{_q(k)}:{command_text(x)}' for k, x in v.items()) + '}'
    if isinstance(v, IntArray): return '[I;' + ','.join(str(int(x)) for x in v) + ']'
    if isinstance(v, ByteArray): return '[B;' + ','.join(f'{int(x)}b' for x in v) + ']'
    if isinstance(v, LongArray): return '[L;' + ','.join(f'{int(x)}L' for x in v.a) + ']'
    if isinstance(v, (list, tuple)): return '[' + ','.join(command_text(x) for x in v) + ']'
    if isinstance(v, str): return _q(v)
    if isinstance(v, (Byte, bool)): return f'{int(v)}b'
    if isinstance(v, Short): return f'{int(v)}s'
    if isinstance(v, Long): return f'{int(v)}L'
    if isinstance(v, Float): return f'{_num(v)}f'
    if isinstance(v, float): return f'{_num(v)}d'
    return str(int(v))


def _num(v):
    s = f'{float(v):.5f}'.rstrip('0').rstrip('.'); return s if s not in ('-0', '') else '0'


def _q(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
