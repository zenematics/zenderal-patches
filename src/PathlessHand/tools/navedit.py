"""Edit a copied Spriggit navmesh (NAVM item text): parse, drop triangles, add vertices/triangles, re-link the edges by
shared vertices, remap door triangles and rebuild the navmesh grid. Used by ringroom.py (the Penny Ring's room).

Rules checked on SureAI's False Dog navmesh (tools/ringroom.py asserts them on every build):
  - two triangles are neighbours exactly when they share two vertex indices (the stored EdgeLink_* equal that);
    Spriggit leaves out a link of 0;
  - every triangle is wound counter-clockwise seen from above (positive signed x/y area), so two neighbours walk their
    shared edge in opposite directions. Until 2027-01-01 triangle() did the reverse (the rule here was written down
    backwards) and ck-agent's diagnose_navmesh called all 208 triangles of the Penny Ring's room flipped;
  - the grid (NavmeshGrid) is NavmeshGridDivisor^2 cells over the vertices' x/y bounds, row by row from Min, each a
    uint32 count + uint16 triangle indices. We list the triangles whose x/y bounds touch the cell (Fog Wood's rule): on
    the False Dog's mesh that is a superset of SureAI's lists (8 extra entries in 16 cells, none missing), safe for a
    lookup grid; testing the triangle itself instead misses two of SureAI's entries, so the CK keeps a margin.
"""
import re
import struct

LINKS = ('EdgeLink_0_1', 'EdgeLink_1_2', 'EdgeLink_2_0')


def f2s(v):
    s = ('%.6f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


class Nav:
    def __init__(self, text):
        text = text.replace('\r\n', '\n')
        head, rest = text.split('\n    Vertices:\n', 1)
        vtext, rest = rest.split('    Triangles:\n', 1)
        rest, tail = rest.split('    NavmeshGridDivisor: ', 1)
        ttext, dtext = (rest.split('    DoorTriangles:\n', 1) + [''])[:2]
        self.head = head + '\n    Vertices:\n'
        self.verts = [[float(c) for c in l[6:].split(',')] for l in vtext.splitlines()]
        self.tris = []
        blocks = re.findall(r'^    - Vertices: .*\n(?:      .*\n)*', ttext, re.M)
        assert sum(len(b.splitlines()) for b in blocks) == len(ttext.splitlines()), 'triangle lines left over'
        for blk in blocks:
            lines = blk.splitlines()
            v = [int(x) for x in lines[0][16:].split(',')]
            links, rest = [0, 0, 0], []
            for l in lines[1:]:
                k = l.strip().split(':')[0]
                if k in LINKS:
                    links[LINKS.index(k)] = int(l.split(':')[1])
                else:
                    rest.append(l)
            self.tris.append(dict(v=v, links=links, rest=rest))
        self.doors = []
        for d in re.findall(r'^    - TriangleBeforeDoor: (\d+)\n((?:      .*\n)*)', dtext, re.M):
            self.doors.append([int(d[0]), d[1]])
        self.tail = '    NavmeshGridDivisor: ' + tail
        g = re.search(r'NavmeshGridDivisor: (\d+)', self.tail)
        self.divisor = int(g.group(1))

    # ---------------------------------------------------------------- checks of the rules above
    def shared_vertex_links(self):
        edges = {}
        for ti, t in enumerate(self.tris):
            for e in range(3):
                a, b = t['v'][e], t['v'][(e + 1) % 3]
                edges.setdefault((min(a, b), max(a, b)), []).append((ti, e))
        out = [[-1, -1, -1] for _ in self.tris]
        for key, users in edges.items():
            assert len(users) <= 2, ('edge shared by more than two triangles', key, users)
            if len(users) == 2:
                (t1, e1), (t2, e2) = users
                out[t1][e1], out[t2][e2] = t2, t1
        return out

    def area2(self, t):
        """Twice a triangle's signed x/y area: positive = counter-clockwise from above, as every walkable one must be."""
        pa, pb, pc = (self.verts[k] for k in t['v'])
        return (pb[0] - pa[0]) * (pc[1] - pa[1]) - (pc[0] - pa[0]) * (pb[1] - pa[1])

    def flipped(self):
        """Indices of the triangles wound the wrong way round."""
        return [ti for ti, t in enumerate(self.tris) if self.area2(t) < 0]

    def grid(self):
        xs = [v[0] for v in self.verts]
        ys = [v[1] for v in self.verts]
        zs = [v[2] for v in self.verts]
        mn, mx = (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))
        d = self.divisor
        cw, ch = (mx[0] - mn[0]) / d, (mx[1] - mn[1]) / d
        out = b''
        for cy in range(d):
            for cx in range(d):
                x0, x1 = mn[0] + cx * cw, mn[0] + (cx + 1) * cw
                y0, y1 = mn[1] + cy * ch, mn[1] + (cy + 1) * ch
                hits = [ti for ti, t in enumerate(self.tris)
                        if min(self.verts[k][0] for k in t['v']) <= x1 and max(self.verts[k][0] for k in t['v']) >= x0
                        and min(self.verts[k][1] for k in t['v']) <= y1 and max(self.verts[k][1] for k in t['v']) >= y0]
                out += struct.pack('<I', len(hits)) + struct.pack('<%dH' % len(hits), *hits)
        return mn, mx, cw, ch, out

    def stored_grid(self):
        return bytes.fromhex(re.search(r'NavmeshGrid: 0x([0-9A-F]+)', self.tail).group(1))

    # ---------------------------------------------------------------- edits
    def drop(self, doomed):
        """Remove triangles (indices); returns old -> new index map. Vertices stay (unused ones are harmless)."""
        doomed = set(doomed)
        assert not any(d[0] in doomed for d in self.doors), 'a door triangle would go'
        keep = [i for i in range(len(self.tris)) if i not in doomed]
        remap = {old: new for new, old in enumerate(keep)}
        self.tris = [self.tris[i] for i in keep]
        for d in self.doors:
            d[0] = remap[d[0]]
        return remap

    def compact(self):
        """Drop the vertices no triangle uses any more (after drop()); returns old -> new vertex index map."""
        used = sorted({k for t in self.tris for k in t['v']})
        remap = {old: new for new, old in enumerate(used)}
        self.verts = [self.verts[i] for i in used]
        for t in self.tris:
            t['v'] = [remap[k] for k in t['v']]
        return remap

    def vertex(self, x, y, z):
        self.verts.append([float(x), float(y), float(z)])
        return len(self.verts) - 1

    def triangle(self, a, b, c):
        """A new triangle, wound like SureAI's (counter-clockwise seen from above, i.e. positive signed area)."""
        area = self.area2(dict(v=[a, b, c]))
        assert abs(area) > 1e-6, ('degenerate triangle', a, b, c)
        if area < 0:
            b, c = c, b
        self.tris.append(dict(v=[a, b, c], links=[-1, -1, -1], rest=['      Flags:', '      - Found']))
        return len(self.tris) - 1

    def relink(self):
        for t, links in zip(self.tris, self.shared_vertex_links()):
            t['links'] = links

    def text(self):
        out = [self.head.rstrip('\n')]
        out += ['    - %s, %s, %s' % tuple(f2s(c) for c in v) for v in self.verts]
        out.append('    Triangles:')
        for t in self.tris:
            out.append('    - Vertices: %d, %d, %d' % tuple(t['v']))
            for name, val in zip(LINKS, t['links']):
                if val != 0:
                    out.append('      %s: %d' % (name, val))
            out += t['rest']
        if self.doors:
            out.append('    DoorTriangles:')
            for idx, rest in self.doors:
                out.append('    - TriangleBeforeDoor: %d' % idx)
                out += rest.rstrip('\n').splitlines()
        mn, mx, cw, ch, grid = self.grid()
        out += ['    NavmeshGridDivisor: %d' % self.divisor, '    MaxDistanceX: ' + f2s(cw), '    MaxDistanceY: ' + f2s(ch),
                '    Min: %s, %s, %s' % tuple(f2s(v) for v in mn), '    Max: %s, %s, %s' % tuple(f2s(v) for v in mx),
                '    NavmeshGrid: 0x' + grid.hex().upper()]
        return '\n'.join(out) + '\n'


def cells(raw, d):
    out, o = [], 0
    for _ in range(d * d):
        c = struct.unpack_from('<I', raw, o)[0]
        o += 4
        out.append(list(struct.unpack_from('<%dH' % c, raw, o)))
        o += 2 * c
    assert o == len(raw)
    return out


def self_check(text):
    """Assert the three rules on SureAI's own navmesh before we rely on them."""
    n = Nav(text)
    stored = [t['links'] for t in n.tris]
    assert stored == n.shared_vertex_links(), 'stored edge links differ from the shared-vertex rule'
    assert not n.flipped(), ('SureAI triangles wound clockwise', n.flipped())
    mine, theirs = cells(n.grid()[4], n.divisor), cells(n.stored_grid(), n.divisor)
    assert all(set(a) <= set(b) for a, b in zip(theirs, mine)), "the grid rule misses some of SureAI's entries"
    return n
