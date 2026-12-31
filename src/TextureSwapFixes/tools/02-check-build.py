"""Checks a built Zenderal - Texture Swap Fixes.esp against the live list.

    python 02-check-build.py <plugin> [after-pg]

Every record must equal its winner before PG_1.esp in all but the swap list, and every swap must sit on a lit part of the mesh
PG Patcher reads. after-pg (once PG Patcher has run with the plugin in the list): the winning record, PG_1.esp included,
against the winning mesh, PG Patcher Output included."""
import collections
import importlib.util
import os
import struct
import sys
import zlib

spec = importlib.util.spec_from_file_location('build', os.path.join(os.path.dirname(os.path.abspath(__file__)), '01-build-texture-swap-fixes.py'))
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)


def read(path, name, want=None):
    """key -> (kind, [(subrecord, bytes)], masters)"""
    d = open(path, 'rb').read()
    h = struct.unpack_from('<I', d, 4)[0]
    mas = [v[:-1].decode('latin-1').lower() for t, v in b.subrecords(d[24:24 + h]) if t == b'MAST']
    out, i = {}, 24 + h
    while i < len(d):
        t, s = d[i:i + 4], struct.unpack_from('<I', d, i + 4)[0]
        if t == b'GRUP':
            i += 24 if d[i + 8:i + 12] in b.KINDS else s
            continue
        fl, fid = struct.unpack_from('<II', d, i + 8)
        k = (mas[fid >> 24] if fid >> 24 < len(mas) else name) + '|%06X' % (fid & 0xFFFFFF)
        if want is None or k in want:
            body = d[i + 24:i + 24 + s]
            out[k] = (t, list(b.subrecords(zlib.decompress(body[4:]) if fl & 0x40000 else body)), mas + [name], fl & ~0x40000)
        i += 24 + s
    return out


def swaps(subs, mas):
    v, q, out = dict(subs)[b'MODS'], 4, []
    for _ in range(struct.unpack_from('<I', v)[0]):
        n = struct.unpack_from('<I', v, q)[0]
        tx, ix = struct.unpack_from('<II', v, q + 4 + n)
        out.append((v[q + 4:q + 4 + n].rstrip(b'\0').decode('latin-1'), ix, mas[tx >> 24] + '|%06X' % (tx & 0xFFFFFF)))
        q += 12 + n
    return out


def scripts(v, mas):
    """a VMAD as a sorted list, so the order Spriggit writes the properties in does not matter"""
    _, fmt, count = struct.unpack_from('<3H', v)
    q, out = 6, []

    def text():
        nonlocal q
        m = struct.unpack_from('<H', v, q)[0]
        q += 2 + m
        return v[q - m:q].decode('latin-1')

    def value(t):
        nonlocal q
        if t == 2:
            return text()
        size = {1: 8, 3: 4, 4: 4, 5: 1}[t]
        raw = v[q:q + size]
        q += size
        if t != 1:
            return raw.hex()
        fid, alias = struct.unpack('<4xI', raw)[0] if fmt == 2 else struct.unpack('<I4x', raw)[0], struct.unpack_from('<h', raw, 2 if fmt == 2 else 4)[0]
        return (mas[fid >> 24] + '|%06X' % (fid & 0xFFFFFF) if fid else 'none', alias)
    for _ in range(count):
        name, status = text(), v[q]
        q += 1
        props, m = [], struct.unpack_from('<H', v, q)[0]
        q += 2
        for _ in range(m):
            pn, t, st = text(), v[q], v[q + 1]
            q += 2
            if t > 10:
                c = struct.unpack_from('<I', v, q)[0]
                q += 4
                props.append((pn, t, st, [value(t - 10) for _ in range(c)]))
            else:
                props.append((pn, t, st, value(t)))
        out.append((name, status, sorted(props, key=str)))
    assert q == len(v), ('script fragments', q, len(v))
    return sorted(out, key=str)


def same(x, y, mx, my):
    """equal bytes, but for the master index of form IDs"""
    if len(x) != len(y):
        return False
    i = 0
    while i < len(x):
        if x[i] != y[i]:
            if i < 3 or x[i - 3:i] != y[i - 3:i] or x[i] >= len(mx) or y[i] >= len(my) or mx[x[i]] != my[y[i]]:
                return False
        i += 1
    return True


def main():
    mods, ours = b.enabled(), read(sys.argv[1], b.PLUGIN.lower())
    after = sys.argv[2:] == ['after-pg']
    win, bad, n = b.winners(mods, None if after else b.LAST), [], collections.Counter()
    if after:
        for k in ours:
            plug, _, ed, sw = win[k]
            n['won by ' + plug] += 1
            for model, part, num, tex in sw:
                ps = b.parts(mods, b.rel(model), None)[1]
                ok = num < len(ps) and not ps[num][1] and (ps[num][0].lower() == part.lower() or ps[num][0].lower() == b.ALIAS.get((b.stock(b.rel(model)), part), '').lower())
                n['swap right' if ok else 'swap WRONG'] += 1
                if not ok:
                    bad.append((ed, model, part, num, ps[num] if num < len(ps) else None))
    else:
        src = collections.defaultdict(set)
        for k in ours:
            src[win[k][0]].add(k)
        where = {}
        for m in reversed(mods):
            for e in os.scandir(os.path.join(b.MODS, m)):
                if e.name.lower() in src:
                    where[e.name.lower()] = e.path
        for plug, keys in src.items():
            theirs = read(where.get(plug) or os.path.join(b.DATA, plug), plug, keys)
            for k in keys:
                t, subs, mas, fl = ours[k]
                t2, subs2, mas2, fl2 = theirs[k]
                r = b.rel(dict(subs)[b'MODL'][:-1].decode('latin-1'))
                ps = b.parts(mods, r)[1]
                a, c = [x for x in subs if x[0] != b'MODS'], [x for x in subs2 if x[0] != b'MODS']
                if t != t2 or fl != fl2 or [x for x, _ in a] != [x for x, _ in c]:
                    bad.append((k, 'layout', fl, fl2, [x for x, _ in a], [x for x, _ in c]))
                diff = [x for (x, v), (_, w) in zip(a, c) if not same(v, w, mas, mas2)
                        and not (x == b'VMAD' and scripts(v, mas) == scripts(w, mas2))]
                n['record equal but for its swaps' if not diff else 'record differs in ' + b' '.join(diff).decode()] += 1
                if diff:
                    bad.append((k, diff))
                have, had = swaps(subs, mas), swaps(subs2, mas2)
                for part, num, tex in have:
                    ok = ps[num][0] == part and not ps[num][1] and (r == b.CARPET or any(tex == x for _, _, x in had))
                    n['swap on its lit part, texture from the winner' if ok else 'swap WRONG'] += 1
                    if not ok:
                        bad.append((k, part, num, tex))
    for a, c in sorted(n.items()):
        print(f'{c:5} {a}')
    for x in bad[:20]:
        print('  BAD', x)
    print(len(ours), 'records', '- OK' if not bad else f'- {len(bad)} PROBLEMS')
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
