"""Read-only: which texture swaps look different in the list than in stock Enderal, part by part.

    python 00-scan-texture-swaps.py mesh <work dir>
    python 00-scan-texture-swaps.py rec  <work dir>
    python 00b-compare-with-stock.py     <work dir>        -> faults.json

00 alone overcounts: SureAI's own records name one part and number another 133 times in the stock game (that IS how those
objects look), and PG Patcher puts its own PBR set on the right part. So: what each part gets in stock (SureAI's record on the
mesh in the archives, by number) against what the same part gets in the list. Reported: parts whose number is off now, or whose
swap the winning record no longer has. Swaps onto dummies a mesh author added on purpose (Skyrim 3D Furniture's FAKE1/FAKE2)
are listed apart."""
import collections
import importlib.util
import json
import os
import re
import struct
import sys
import types

import lz4.frame

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = sys.argv[1]
sys.argv = [sys.argv[0], 'none', WORK]
spec = importlib.util.spec_from_file_location('scan', os.path.join(HERE, '00-scan-texture-swaps.py'))
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)
# nifse only takes stream 100; a few stock and mod meshes are stream 83, whose blocks read the same here
src = open(os.path.join(HERE, '..', '..', 'StingAndRise', 'tools', 'nifse.py'), encoding='utf-8').read()
assert src.count('assert self.bsver == 100, self.bsver') == 1
nifse = types.ModuleType('nifse_any')
exec(compile(src.replace('assert self.bsver == 100, self.bsver', 'assert self.bsver in (83, 100), self.bsver'), 'nifse_any',
             'exec'), nifse.__dict__)
GEOM = ('BSTriShape', 'NiTriShape', 'BSLODTriShape', 'BSDynamicTriShape', 'BSSubIndexTriShape', 'NiTriStrips',
        'BSMeshLODTriShape', 'NiParticleSystem', 'BSStripParticleSystem', 'BSSegmentedTriShape')
SHADERS = ('BSLightingShaderProperty', 'BSEffectShaderProperty', 'BSWaterShaderProperty')


def index(p):
    with open(p, 'rb') as f:
        _, ver, off, fl, nf, _nn, _fl, nl, _ = struct.unpack('<4s8I', f.read(36))
        assert ver == 105, p
        f.seek(off)
        cnt = [struct.unpack('<QIIQ', f.read(24))[1] for _ in range(nf)]
        ent = []
        for c in cnt:
            d = f.read(f.read(1)[0])[:-1].decode('latin-1').lower()
            ent += [(d,) + struct.unpack('<QII', f.read(16))[1:] for _ in range(c)]
        names = f.read(nl).split(b'\0')
    return {(d + '\\' + x.decode('latin-1').lower()).replace('\\', '/'): (p, s, o, fl) for (d, s, o), x in zip(ent, names)}


def read(e):
    p, s, o, fl = e
    with open(p, 'rb') as f:
        f.seek(o)
        r = f.read(s & 0x3FFFFFFF)
    if fl & 0x100:
        r = r[1 + r[0]:]
    return lz4.frame.decompress(r[4:]) if bool(fl & 4) != bool(s & 0x40000000) else r


def tex(p):
    p = (p or '').lower().replace('\\', '/').strip('/')
    p = p[5:] if p.startswith('data/') else p
    return p[9:] if p.startswith('textures/') else p


def rel(m):
    r = m.replace('\\', '/').lower().strip('/')
    return r[7:] if r.startswith('meshes/') else r


def looks(raw):
    """[(part name, diffuse, shader type)] in the order the engine numbers them."""
    n = nifse.Nif(raw)
    out = []

    def ref(b, kinds, lo, hi):
        for o in range(lo, min(len(b) - 3, hi)):
            q = struct.unpack_from('<i', b, o)[0]
            if 0 < q < len(n.blocks) and n.btype(q) in kinds:
                return q

    def walk(i):
        t, b = n.btype(i), n.blocks[i]
        if t in GEOM:
            sh, d = ref(b, SHADERS, 40, 260), None
            if sh is not None and n.btype(sh) == SHADERS[0]:
                ts = ref(n.blocks[sh], ('BSShaderTextureSet',), 12, 80)
                d = nifse.texture_paths(n.blocks[ts])[0] if ts is not None else None
            out.append((n.string(struct.unpack_from('<I', b, 0)[0]) or '', tex(d), n.btype(sh) if sh is not None else None))
        elif 'Node' in t and not t.startswith('bhk'):
            for c in nifse.node_children(b)[1]:
                if 0 <= c < len(n.blocks):
                    walk(c)
    for r in n.roots:
        walk(r)
    return out


def main():
    arch = {}
    for a in ('Skyrim - Meshes0.bsa', 'Skyrim - Meshes1.bsa', 'E - Meshes.bsa', 'E - Update.bsa'):
        arch.update(index(scan.D + a))
    win, recs, txst = (json.load(open(os.path.join(WORK, f))) for f in ('meshes.json', 'recs.json', 'txst.json'))
    # the stock game's own records, with the same reader
    stock_dir = os.path.join(WORK, 'stock')
    os.makedirs(stock_dir, exist_ok=True)
    with open(os.path.join(stock_dir, 'plugins.txt'), 'w') as f:
        f.write('*Enderal - Forgotten Stories.esm\n')
    scan.P, scan.HERE, scan.order = stock_dir + '/', stock_dir, []
    scan.records()
    stock = json.load(open(os.path.join(stock_dir, 'recs.json')))
    cache = {}

    def mesh(r, from_stock):
        k = (r, from_stock)
        if k not in cache:
            if not from_stock and r in win:
                with open(scan.M + win[r] + '/meshes/' + r, 'rb') as f:
                    raw = f.read()
            else:
                raw = read(arch['meshes/' + r]) if 'meshes/' + r in arch else None
            try:
                cache[k] = looks(raw) if raw else None
            except Exception as e:             # reported below, never silent
                cache[k] = None
                unread[r] = repr(e)
        return cache[k]

    def diffuse(t):
        return tex(txst.get(t, {}).get('TX00'))
    unread, n, faults = {}, collections.Counter(), []
    for m, nm, ix, _ in ((rel(s[0]), *s[1:]) for r in stock.values() for s in r['sw']):
        p = mesh(m, True)
        n['stock: name and number agree' if p and ix < len(p) and p[ix][0].lower() == nm.lower() else 'stock: they disagree'] += 1
    for k, r in recs.items():
        if k not in stock:
            continue
        old, cur = collections.defaultdict(list), collections.defaultdict(list)
        for m, nm, ix, tx in stock[k]['sw']:
            old[rel(m)].append((ix, tx))
        for m, nm, ix, tx in r['sw']:
            cur[rel(m)].append((nm.lower(), ix, tx))
        for m, sw in old.items():
            now = [c for c in cur if c == m or c.startswith('_pgpatcher_dups') and c.split('/', 2)[-1] == m]
            a, b = mesh(m, True), mesh(now[0], False) if now else None
            if not a or not b:
                n['model changed by a mod, or unreadable'] += 1
                continue
            on = {ix: tx for _, ix, tx in cur[now[0]]}
            for ix, tx in sw:
                if ix >= len(a):
                    continue
                at = [i for i, x in enumerate(b) if x[0].lower() == a[ix][0].lower()]
                if len(at) != 1:
                    n['part has no counterpart in the new mesh'] += 1
                elif at[0] in on or b[at[0]][1] == diffuse(tx):
                    n['right (or its PBR twin)'] += 1
                else:
                    named = [i for nm, i, _ in cur[now[0]] if nm == a[ix][0].lower()]
                    hit = b[named[0]][0] if named and named[0] < len(b) else None
                    kind = 'dummy on purpose' if re.fullmatch(r'FAKE\d+', hit or '') else 'WRONG'
                    n[kind] += 1
                    faults.append(dict(kind=kind, key=k, ed=r['ed'], win=r['win'], mesh=now[0], mod=win.get(now[0]),
                                       part=a[ix][0], sits=at[0], number=named[0] if named else None, lands_on=hit,
                                       want=diffuse(tx), has=b[at[0]][1]))
    json.dump(faults, open(os.path.join(WORK, 'faults.json'), 'w'), indent=1)
    for k, v in sorted(n.items()):
        print(f'{v:6} {k}')
    bad = [f for f in faults if f['kind'] == 'WRONG']
    print(len({f['key'] for f in bad}), 'records wrong, ore veins:', len({f['key'] for f in bad if '/ore/' in f['mesh']}))
    for m, c in collections.Counter(f['mesh'].split('/')[-1] for f in bad if '/ore/' not in f['mesh']).most_common():
        print('  ', c, m)
    for e in unread.items():
        print('   unreadable', *e)


if __name__ == '__main__':
    main()
