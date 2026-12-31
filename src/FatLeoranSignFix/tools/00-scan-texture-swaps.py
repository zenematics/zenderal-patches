"""Read-only: every winning record's texture swap (MODS and friends) against the parts of the loose mesh that wins.
Usage: python 00-scan-texture-swaps.py mesh|rec|cmp|rate|refs <work dir>   (mesh and rec side by side, then cmp, then rate and
refs)
mesh: index the loose meshes; rec: the winning records with swaps; cmp: compare, writes bad.json.
rate: the textures on both sides of each wrong swap (rated.json); refs: where those objects stand (refs.json).
A swap goes by the part's number; one whose NAMED part sits at another number lands on the wrong part. Swaps whose name is
nowhere in the mesh are not judged. Meshes inside archives are not checked."""
import json
import os
import struct
import sys
import zlib

sys.path.insert(0, 'E:/zenderal-patches/src/StingAndRise/tools')
HERE = sys.argv[2]            # a work folder for meshes.json, recs.json, bad.json
M, D, P = 'E:/Zenderal/mods/', 'E:/Zenderal/Stock Game/Data/', 'E:/Zenderal/profiles/Ultra/'
order = [l[1:].strip() for l in open(P + 'modlist.txt', encoding='utf-8') if l.startswith('+')]
GROUPS = {g.encode() for g in 'STAT MSTT ACTI FURN CONT DOOR MISC WEAP ARMO ARMA LIGH TREE FLOR AMMO BOOK INGR ALCH KEYM SLGM TACT HDPT SCRL IDLM TXST'.split()}
PAIR = {b'MODS': b'MODL', b'MO2S': b'MOD2', b'MO3S': b'MOD3', b'MO4S': b'MOD4', b'MO5S': b'MOD5', b'DMDS': b'DMDL'}


def meshes():
    from concurrent.futures import ThreadPoolExecutor

    def one(m):
        out, root = [], M + m + '/meshes'
        for d, _, fs in os.walk(root):
            rel = d[len(root) + 1:].replace('\\', '/').lower()
            out += [(rel + '/' if rel else '') + f.lower() for f in fs if f.lower().endswith('.nif')]
        return out
    win = {}
    with ThreadPoolExecutor(12) as ex:
        for m, fs in zip(order, ex.map(one, order)):
            for f in fs:
                win.setdefault(f, m)
    json.dump(win, open(HERE + '/meshes.json', 'w'))
    print('loose meshes', len(win))


def records():
    act = [l.strip()[1:] for l in open(P + 'plugins.txt', encoding='utf-8') if l.startswith('*')]
    first = ['Skyrim.esm', 'Update.esm']
    names = first + [a for a in act if a not in first]
    where = {}
    for m in reversed(order):
        try:
            for e in os.scandir(M + m):
                if e.name.lower().endswith(('.esp', '.esm', '.esl')):
                    where[e.name.lower()] = e.path
        except FileNotFoundError:
            pass
    recs, txst = {}, {}
    for n in names:
        p = where.get(n.lower()) or (D + n if os.path.exists(D + n) else None)
        if not p:
            continue
        f = open(p, 'rb')
        h = f.read(24)
        hd = f.read(struct.unpack('<I', h[4:8])[0])
        mas, i = [], 0
        while i < len(hd):
            t, l = hd[i:i + 4], struct.unpack('<H', hd[i + 4:i + 6])[0]
            if t == b'MAST':
                mas.append(hd[i + 6:i + 6 + l - 1].decode('latin-1').lower())
            i += 6 + l
        while True:
            g = f.read(24)
            if len(g) < 24:
                break
            gs = struct.unpack('<I', g[4:8])[0]
            if g[8:12] not in GROUPS:
                f.seek(gs - 24, 1)
                continue
            b, i = f.read(gs - 24), 0
            while i < len(b):
                s, fl, fid = struct.unpack('<III', b[i + 4:i + 16])
                d = b[i + 24:i + 24 + s]
                own = fid >> 24
                key = (mas[own] if own < len(mas) else n.lower()) + '|%06X' % (fid & 0xFFFFFF)
                i += 24 + s
                if fl & 0x40000:
                    d = zlib.decompress(d[4:])
                if g[8:12] == b'TXST':
                    j, tx = 0, {}
                    while j < len(d):
                        t, l = d[j:j + 4], struct.unpack('<H', d[j + 4:j + 6])[0]
                        if t in (b'TX00', b'TX01', b'EDID'):
                            tx[t.decode()] = d[j + 6:j + 5 + l].decode('latin-1')
                        j += 6 + l
                    txst[key] = tx
                    continue
                if key not in recs and not any(k in d for k in PAIR):
                    continue
                j, model, sw, ed = 0, {}, [], ''
                while j < len(d):
                    t, l = d[j:j + 4], struct.unpack('<H', d[j + 4:j + 6])[0]
                    v = d[j + 6:j + 6 + l]
                    if t == b'EDID':
                        ed = v[:-1].decode('latin-1')
                    elif t in PAIR.values():
                        model[t] = v[:-1].decode('latin-1')
                    elif t in PAIR:
                        q = 4
                        for _ in range(struct.unpack('<I', v[:4])[0]):
                            L = struct.unpack('<I', v[q:q + 4])[0]
                            nm = v[q + 4:q + 4 + L].decode('latin-1')
                            tx, ix = struct.unpack('<II', v[q + 4 + L:q + 12 + L])
                            tm = tx >> 24
                            sw.append((model.get(PAIR[t], ''), nm.rstrip('\0'), ix,
                                       (mas[tm] if tm < len(mas) else n.lower()) + '|%06X' % (tx & 0xFFFFFF)))
                            q += 12 + L
                    j += 6 + l
                recs[key] = dict(ed=ed, win=n, type=g[8:12].decode(), sw=sw,
                                 first=recs.get(key, {}).get('first', n))
    recs = {k: r for k, r in recs.items() if r['sw']}
    json.dump(recs, open(HERE + '/recs.json', 'w'))
    json.dump(txst, open(HERE + '/txst.json', 'w'))
    print('winning records with swaps', len(recs))


def compare():
    import nifse
    win = json.load(open(HERE + '/meshes.json'))
    recs = json.load(open(HERE + '/recs.json'))
    GEOM = ('BSTriShape', 'NiTriShape', 'BSLODTriShape', 'BSDynamicTriShape', 'BSSubIndexTriShape', 'NiTriStrips',
            'BSMeshLODTriShape', 'NiParticleSystem', 'BSStripParticleSystem')
    cache = {}

    def parts(rel):
        if rel not in cache:
            try:
                n = nifse.Nif(open(M + win[rel] + '/meshes/' + rel, 'rb').read())
                out = []

                def walk(i):
                    t = n.btype(i)
                    if t in GEOM:
                        out.append(n.string(struct.unpack_from('<I', n.blocks[i], 0)[0]))
                    elif 'Node' in t and not t.startswith('bhk'):
                        for c in nifse.node_children(n.blocks[i])[1]:
                            if 0 <= c < len(n.blocks):
                                walk(c)
                walk(0)
                cache[rel] = out
            except Exception as e:
                cache[rel] = 'ERR %r' % (e,)
        return cache[rel]
    bad, ok, err, bsa = [], 0, {}, 0
    for k, r in recs.items():
        for model, nm, ix, tx in r['sw']:
            rel = model.replace('\\', '/').lower()
            rel = rel[7:] if rel.startswith('meshes/') else rel
            if rel not in win:
                bsa += 1
                continue
            p = parts(rel)
            if isinstance(p, str):
                err[rel] = p
                continue
            if ix < len(p) and p[ix].lower() == nm.lower():
                ok += 1
            else:
                bad.append((k, r, rel, nm, ix, p, tx))
    print('swaps ok', ok, '| mesh in an archive (not checked)', bsa, '| unreadable', len(err), '| mismatched', len(bad))
    moved = [b for b in bad if b[3] in b[5]]
    print('of those, the named part exists at another index:', len(moved))
    json.dump([[k, r['ed'], r['type'], r['first'], r['win'], rel, win[rel], nm, ix, p, tx]
               for k, r, rel, nm, ix, p, tx in bad],
              open(HERE + '/bad.json', 'w'))
    for e in list(err.items())[:5]:
        print('  err', e)


def rate():
    """For each swap whose named part sits elsewhere: the swap's diffuse, the named part's own and the hit part's own."""
    import nifse
    bad = [b for b in json.load(open(HERE + '/bad.json')) if b[7].lower() in [p.lower() for p in b[9]]]
    txst = json.load(open(HERE + '/txst.json'))
    win = json.load(open(HERE + '/meshes.json'))
    cache = {}

    def looks(rel):
        """[(name, diffuse, shader block type, vertices)] in the order compare() counts."""
        if rel not in cache:
            n = nifse.Nif(open(M + win[rel] + '/meshes/' + rel, 'rb').read())
            out = []

            def ref(b, kinds, lo, hi):
                for o in range(lo, min(len(b) - 3, hi), 2):
                    q = struct.unpack_from('<i', b, o)[0]
                    if 0 < q < len(n.blocks) and n.btype(q) in kinds:
                        return q

            def walk(i):
                t, b = n.btype(i), n.blocks[i]
                if t in ('BSTriShape', 'NiTriShape', 'BSLODTriShape', 'BSDynamicTriShape', 'BSSubIndexTriShape', 'NiTriStrips',
                         'BSMeshLODTriShape', 'NiParticleSystem', 'BSStripParticleSystem'):
                    sh = ref(b, ('BSLightingShaderProperty', 'BSEffectShaderProperty', 'BSWaterShaderProperty'), 40, 200)
                    dif = None
                    if sh is not None and n.btype(sh) == 'BSLightingShaderProperty':
                        ts = ref(n.blocks[sh], ('BSShaderTextureSet',), 12, 80)
                        dif = nifse.texture_paths(n.blocks[ts])[0] if ts is not None else None
                    out.append((n.string(struct.unpack_from('<I', b, 0)[0]), dif, n.btype(sh) if sh is not None else None, t))
                elif 'Node' in t and not t.startswith('bhk'):
                    for c in nifse.node_children(b)[1]:
                        if 0 <= c < len(n.blocks):
                            walk(c)
            walk(0)
            cache[rel] = out
        return cache[rel]

    def base(p):
        p = (p or '').lower().replace('\\', '/')
        return p[9:] if p.startswith('textures/') else p
    out = []
    for k, ed, ty, first, winner, rel, mod, nm, ix, parts, tx in bad:
        lk = looks(rel)
        want = [p.lower() for p in parts].index(nm.lower())
        new = base(txst.get(tx, {}).get('TX00'))
        hit = lk[ix] if ix < len(lk) else (None, None, None, None)
        out.append(dict(key=k, ed=ed, type=ty, win=winner, mesh=rel, mod=mod, name=nm, num=ix, right=want, swap=new,
                        swap_set=txst.get(tx, {}).get('EDID'), named_has=base(lk[want][1]), hit=hit[0], hit_has=base(hit[1]),
                        hit_shader=hit[2]))
    json.dump(out, open(HERE + '/rated.json', 'w'))
    print('rated', len(out), 'swaps on', len({o['key'] for o in out}), 'records')


def _refs(job):
    n, p, targets = job
    b = open(p, 'rb').read()
    h = struct.unpack('<I', b[4:8])[0]
    mas, i = [], 24
    while i < 24 + h:
        t, l = b[i:i + 4], struct.unpack('<H', b[i + 4:i + 6])[0]
        if t == b'MAST':
            mas.append(b[i + 6:i + 5 + l].decode('latin-1').lower())
        i += 6 + l
    U, H, F = struct.Struct('<I').unpack_from, struct.Struct('<H').unpack_from, struct.Struct('<6f').unpack_from
    own, L, out = n.lower(), len(mas), []

    def key(f):
        return (mas[f >> 24] if f >> 24 < L else own) + '|%06X' % (f & 0xFFFFFF)

    def group(i, e, ws, cell):
        while i < e:
            sig, s = b[i:i + 4], U(b, i + 4)[0]
            if sig == b'GRUP':
                kind, lab = U(b, i + 12)[0], U(b, i + 8)[0]
                group(i + 24, i + s, key(lab) if kind == 1 else ws, key(lab) if kind == 6 else cell)
                i += s
                continue
            if sig == b'REFR':
                fl, fid = U(b, i + 8)[0], U(b, i + 12)[0]
                j, end, nm, at = i + 24, i + 24 + s, None, None
                if fl & 0x40000:
                    d = zlib.decompress(b[j + 4:end])
                else:
                    d = b[j:end]
                j = 0
                while j < len(d) and at is None:
                    t, l = d[j:j + 4], H(d, j + 4)[0]
                    if t == b'NAME':
                        nm = key(U(d, j + 6)[0])
                    elif t == b'DATA':
                        at = F(d, j + 6)
                    j += 6 + l
                if nm in targets or fid >> 24 < L:
                    out.append((key(fid), nm, fl, at[:3] if at else None, ws, cell))
            i += 24 + s
    i = 24 + h
    while i < len(b):
        s = U(b, i + 4)[0]
        if b[i + 8:i + 12] in (b'CELL', b'WRLD'):
            group(i + 24, i + s, None, None)
        i += s
    return n, out


def refs():
    from concurrent.futures import ProcessPoolExecutor
    targets = {o['key'] for o in json.load(open(HERE + '/rated.json'))}
    act = [l.strip()[1:] for l in open(P + 'plugins.txt', encoding='utf-8') if l.startswith('*')]
    names = ['Skyrim.esm', 'Update.esm'] + [a for a in act if a not in ('Skyrim.esm', 'Update.esm')]
    where = {}
    for m in reversed(order):
        try:
            for e in os.scandir(M + m):
                if e.name.lower().endswith(('.esp', '.esm', '.esl')):
                    where[e.name.lower()] = e.path
        except FileNotFoundError:
            pass
    jobs = [(n, where.get(n.lower()) or D + n, targets) for n in names]
    jobs = [j for j in jobs if os.path.exists(j[1])]
    world = {}
    with ProcessPoolExecutor(8) as ex:
        for n, out in ex.map(_refs, jobs):
            for k, nm, fl, at, ws, cell in out:
                if nm in targets or k in world:
                    world[k] = (nm, fl, at, ws, cell, n)
    live = {k: v for k, v in world.items() if v[0] in targets and not v[1] & 0x820 and v[2] and v[2][2] > -29000}
    json.dump(live, open(HERE + '/refs.json', 'w'))
    print('placed and enabled', len(live), 'of', len(world))


if __name__ == '__main__':
    {'mesh': meshes, 'rec': records, 'cmp': compare, 'rate': rate, 'refs': refs}[sys.argv[1]]()
