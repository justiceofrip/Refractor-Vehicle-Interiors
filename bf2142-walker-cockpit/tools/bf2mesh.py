"""Reader/writer for Battlefield 2 .bundledMesh files (retail, version 10/11 and 6).

Round-trips byte-for-byte (see roundtrip() / __main__), so a file can be loaded,
have geometry appended to one LOD, and be written back with everything else intact.
"""
import struct
import sys


class Reader:
    def __init__(self, data):
        self.d, self.o = data, 0

    def get(self, fmt):
        v = struct.unpack_from('<' + fmt, self.d, self.o)
        self.o += struct.calcsize('<' + fmt)
        return v if len(v) > 1 else v[0]

    def raw(self, n):
        v = self.d[self.o:self.o + n]
        if len(v) != n:
            raise ValueError('short read at %d' % self.o)
        self.o += n
        return v

    def string(self):
        return self.raw(self.get('I')).decode('latin-1')


def pstr(s):
    b = s.encode('latin-1')
    return struct.pack('<I', len(b)) + b


class Material:
    def __init__(self):
        self.alphamode = 0
        self.fx = 'BundledMesh.fx'
        self.technique = ''
        self.maps = []
        self.vstart = self.istart = self.inum = self.vnum = 0
        self.u4 = self.u5 = 0
        self.bmin = (0.0, 0.0, 0.0)
        self.bmax = (0.0, 0.0, 0.0)


class Lod:
    def __init__(self):
        self.bmin = self.bmax = (0.0, 0.0, 0.0)
        self.pivot = None
        self.nodenum = 0
        self.mats = []


class BundledMesh:
    @classmethod
    def load(cls, path):
        m = cls()
        r = Reader(open(path, 'rb').read())
        m.head = r.get('5I')
        m.version = m.head[1]
        m.u1 = r.get('B')
        m.geoms = []
        for _ in range(r.get('I')):
            m.geoms.append([Lod() for _ in range(r.get('I'))])
        m.attribs = [r.get('4H') for _ in range(r.get('I'))]
        m.vertformat, m.stride, vnum = r.get('3I')
        m.verts = bytearray(r.raw(m.stride * vnum))
        inum = r.get('I')
        m.indices = list(struct.unpack('<%dH' % inum, r.raw(2 * inum)))
        m.u2 = r.get('I')
        for g in m.geoms:
            for l in g:
                l.bmin, l.bmax = r.get('3f'), r.get('3f')
                if m.version <= 6:
                    l.pivot = r.get('3f')
                l.nodenum = r.get('I')
        for g in m.geoms:
            for l in g:
                for _ in range(r.get('I')):
                    t = Material()
                    t.alphamode = r.get('I')
                    t.fx, t.technique = r.string(), r.string()
                    t.maps = [r.string() for _ in range(r.get('I'))]
                    t.vstart, t.istart, t.inum, t.vnum = r.get('4I')
                    t.u4, t.u5 = r.get('2I')
                    if m.version >= 11:
                        t.bmin, t.bmax = r.get('3f'), r.get('3f')
                    l.mats.append(t)
        m.trailing = r.d[r.o:]
        return m

    @property
    def vnum(self):
        return len(self.verts) // self.stride

    def attr(self, usage):
        """(offset, vartype) of a vertex attribute by D3D usage id, or None."""
        for flag, off, vt, us in self.attribs:
            if us == usage and flag != 255:
                return off, vt
        return None

    def dump(self):
        out = [struct.pack('<5I', *self.head), struct.pack('<B', self.u1),
               struct.pack('<I', len(self.geoms))]
        out += [struct.pack('<I', len(g)) for g in self.geoms]
        out.append(struct.pack('<I', len(self.attribs)))
        out += [struct.pack('<4H', *a) for a in self.attribs]
        out.append(struct.pack('<3I', self.vertformat, self.stride, self.vnum))
        out.append(bytes(self.verts))
        out.append(struct.pack('<I', len(self.indices)))
        out.append(struct.pack('<%dH' % len(self.indices), *self.indices))
        out.append(struct.pack('<I', self.u2))
        for g in self.geoms:
            for l in g:
                out.append(struct.pack('<6f', *l.bmin, *l.bmax))
                if self.version <= 6:
                    out.append(struct.pack('<3f', *l.pivot))
                out.append(struct.pack('<I', l.nodenum))
        for g in self.geoms:
            for l in g:
                out.append(struct.pack('<I', len(l.mats)))
                for t in l.mats:
                    out.append(struct.pack('<I', t.alphamode) + pstr(t.fx) + pstr(t.technique))
                    out.append(struct.pack('<I', len(t.maps)))
                    out += [pstr(s) for s in t.maps]
                    out.append(struct.pack('<6I', t.vstart, t.istart, t.inum, t.vnum, t.u4, t.u5))
                    if self.version >= 11:
                        out.append(struct.pack('<6f', *t.bmin, *t.bmax))
        out.append(self.trailing)
        return b''.join(out)


if __name__ == '__main__':
    for p in sys.argv[1:]:
        m = BundledMesh.load(p)
        same = m.dump() == open(p, 'rb').read()
        print(p, '\n head', m.head, 'u1', m.u1, 'stride', m.stride, 'verts', m.vnum,
              'idx', len(m.indices), 'trailing', len(m.trailing), 'ROUNDTRIP', same)
        print(' attribs', m.attribs)
        for gi, g in enumerate(m.geoms):
            for li, l in enumerate(g):
                print('  geom %d lod %d nodes %d  %s .. %s' % (
                    gi, li, l.nodenum, ['%.2f' % x for x in l.bmin], ['%.2f' % x for x in l.bmax]))
                for t in l.mats:
                    print('     a%d %s/%s v%d+%d i%d+%d u4=%d u5=%d %s' % (
                        t.alphamode, t.fx, t.technique, t.vstart, t.vnum, t.istart, t.inum, t.u4, t.u5, t.maps))
