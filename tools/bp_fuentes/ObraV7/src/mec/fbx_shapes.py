# Lector minimo de FBX binario: magnitud de los vertices de la malla y de los deltas de cada Shape (blend shape).
import struct, zlib, sys

def leer(path):
    b = open(path, 'rb').read()
    ver = struct.unpack_from('<I', b, 23)[0]
    big = ver >= 7500
    def nodo(off):
        if big:
            end, nprops, plen = struct.unpack_from('<QQQ', b, off); off += 24
        else:
            end, nprops, plen = struct.unpack_from('<III', b, off); off += 12
        nlen = b[off]; off += 1
        name = b[off:off + nlen].decode('latin1'); off += nlen
        props = []
        p = off
        for _ in range(nprops):
            t = chr(b[p]); p += 1
            if t in 'YCIFDL':
                fmt = {'Y': '<h', 'C': '<?', 'I': '<i', 'F': '<f', 'D': '<d', 'L': '<q'}[t]
                v = struct.unpack_from(fmt, b, p)[0]; p += struct.calcsize(fmt); props.append(v)
            elif t in 'fdlib':
                n, enc, clen = struct.unpack_from('<III', b, p); p += 12
                raw = b[p:p + clen]; p += clen
                if enc == 1: raw = zlib.decompress(raw)
                fmt = {'f': 'f', 'd': 'd', 'l': 'q', 'i': 'i', 'b': 'b'}[t]
                props.append(list(struct.unpack('<%d%s' % (n, fmt), raw)))
            elif t in 'SR':
                n = struct.unpack_from('<I', b, p)[0]; p += 4
                props.append(b[p:p + n]); p += n
        off = off + plen
        hijos = []
        sentinel = 25 if big else 13
        while off < end - sentinel:
            h, off = nodo(off)
            if h is None: break
            hijos.append(h)
        return ({'n': name, 'p': props, 'h': hijos} if end else None), end
    off = 27; top = []
    while off < len(b) - 200:
        n, nxt = nodo(off)
        if n is None or nxt == 0: break
        top.append(n); off = nxt
    return top

def buscar(ns, name):
    for n in ns:
        if n['n'] == name: yield n
        yield from buscar(n['h'], name)

for path in sys.argv[1:]:
    top = leer(path)
    print('==', path.split('/')[-3], path.split('/')[-1])
    for us in buscar(top, 'P'):
        if us['p'] and us['p'][0] in (b'UnitScaleFactor', b'OriginalUnitScaleFactor'): print('  ', us['p'][0].decode(), us['p'][-1])
    for g in buscar(top, 'Geometry'):
        cls = g['p'][2] if len(g['p']) > 2 else b''
        nm = g['p'][1].split(b'\x00')[0].decode('latin1') if len(g['p']) > 1 else ''
        vs = [h for h in g['h'] if h['n'] == 'Vertices']
        if not vs: continue
        v = vs[0]['p'][0]
        mx = max(abs(x) for x in v) if v else 0
        if cls == b'Mesh': print('  MALLA', nm, 'verts', len(v) // 3, 'max|coord|', round(mx, 5))
        elif cls == b'Shape': print('  SHAPE', nm, 'n', len(v) // 3, 'max|delta|', round(mx, 6))
