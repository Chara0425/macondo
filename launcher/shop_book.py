"""The map as the launcher carries it: a copy of the finished one, and in the Catalan's shop a book on a stand that says which sentences in the town are García Márquez's own (macondo/quotes.py).
python shop_book.py <the map 马孔多> <where the copy goes>"""
import os
import shutil
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from macondo import nbt, quotes  # noqa: E402

AT, FACING = (-109, 71, -45), 'west'                                            # before the shelves, across from his desk


def main():
    src, out = sys.argv[1:3]; shutil.rmtree(out, ignore_errors=True); shutil.copytree(src, out, ignore=shutil.ignore_patterns('session.lock')); x, y, z = AT; path = os.path.join(out, 'region', f'r.{x >> 9}.{z >> 9}.mca'); d = bytearray(open(path, 'rb').read()); i = ((x >> 4) % 32 + (z >> 4) % 32 * 32) * 4
    o, old = int.from_bytes(d[i:i + 3], 'big') * 4096, d[i + 3]; c = nbt.loads(zlib.decompress(bytes(d[o + 5:o + 4 + int.from_bytes(d[o:o + 4], 'big')])))
    s = next(s for s in c['sections'] if int(s['Y']) == y >> 4)['block_states']; P = s['palette']; bits = max(4, (len(P) - 1).bit_length()); a = s['data'].a.view('u8').copy(); per = 64 // bits; k = np.arange(4096); cells = (a[k // per] >> (k % per * bits).astype('u8')).astype(int) & (1 << bits) - 1; q = ((y & 15) * 16 + (z & 15)) * 16 + (x & 15)
    assert P[cells[q]]['Name'] == 'minecraft:air', P[cells[q]]
    P.append({'Name': 'minecraft:lectern', 'Properties': {'facing': FACING, 'has_book': 'true', 'powered': 'false'}}); cells[q] = len(P) - 1; bits = max(4, (len(P) - 1).bit_length()); per = 64 // bits; n = np.zeros((4096 + per - 1) // per, 'u8')
    for j in range(per): v = cells[j::per].astype('u8'); n[:len(v)] |= v << np.uint64(j * bits)
    s['data'] = nbt.LongArray(n); c['block_entities'].append({'id': 'minecraft:lectern', 'x': nbt.Int(x), 'y': nbt.Int(y), 'z': nbt.Int(z), 'keepPacked': nbt.Byte(0), 'Page': nbt.Int(0), 'Book': {'id': 'minecraft:written_book', 'count': nbt.Int(1), 'components': {'minecraft:written_book_content': {'title': {'raw': quotes.BOOK['title'][0]}, 'author': quotes.BOOK['author'][0], 'pages': [{'raw': p[0]} for p in quotes.BOOK['pages']], 'resolved': nbt.Byte(1)}}}})
    b = zlib.compress(nbt.dumps(c), 9); b = (len(b) + 1).to_bytes(4, 'big') + b'\2' + b; need = -(-len(b) // 4096); b = b.ljust(need * 4096, b'\0')
    if need > old: o = len(d); d += b; d[i:i + 3] = (o // 4096).to_bytes(3, 'big'); d[i + 3] = need                    # at the end of the file, when it no longer fits where it was
    else: d[o:o + len(b)] = b
    open(path, 'wb').write(d); l = os.path.join(out, 'level.dat'); e = nbt.load_gz(l); e.get('', e).get('Data', e)['LastPlayed'] = nbt.Long(0); nbt.save_gz(l, e); print('book at', AT, 'in', path)


if __name__ == '__main__': main()
