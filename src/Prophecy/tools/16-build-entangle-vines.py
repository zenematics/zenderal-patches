"""Prophecy, Druidic: the vines of Entangle (curator 2026-12-27: "Have vines wrap around enemies, slowing them by 25% for
5 seconds").

Builds meshes\\Zenderal\\Prophecy\\Entangle<S|M|W|L>.nif, the hit art the slow effect hangs on the enemy: four vines sprout from
the ground round its feet and wind up its body, two each way, with ivy leaves.
  - Textures by path, nothing copied: the fibrous vine strip (u 0 - 0.19) of textures\\clutter\\quest\\DA13TendrilVines01.dds and
    the lone ivy leaf of textures\\architecture\\farmhouse\\ivy01.dds (the leaf the totems' hand art uses, tools/15).
  - No attach tag (NiStringsExtraData "NamedNode&MagicEffectsNode"), so the game hangs it at the actor's feet, as it does
    SummonTargetFX and Sting's web strands.
  - Vanilla's own hit-art behaviour, Magic\\BeginLoopEnd.hkx (IllusionNegFXBody01's): mBegin grows each vine in four pieces from
    the ground up, mLoop tightens the coil a little, mEnd draws it back in from the top. The pieces are nodes scaled from
    their lower end; at rest every scale is 1, so if a sequence ever failed the vines would simply stand there.
  - Lit shapes (a copy of Enderal's smallroot01 shader), so they darken with the scene.
Four sizes, picked by ZP_EntangleEffect from the enemy's own bounds: S rats, M people, W wide low animals and spiders, L giants.
Written into Patch Collection (not committed; *\\zenderal\\prophecy\\* is in PGPatcher's blocklist).

Run: python src/Prophecy/tools/16-build-entangle-vines.py [--out <mod root>]
"""
import math
import os
import random
import struct
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SettingsApplier', 'tools', 'capture'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'StingAndRise', 'tools'))
import bsa  # noqa: E402
import nifse  # noqa: E402

STOCK = 'E:/Zenderal/Stock Game/Data/'
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'E:/Zenderal/mods/Zenderal - Patch Collection'
OUT_DIR = os.path.join(OUT, 'meshes', 'Zenderal', 'Prophecy')
VINE_TEX = ('textures\\clutter\\quest\\DA13TendrilVines01.dds', 'textures\\clutter\\quest\\DA13TendrilVines01_n.dds')
LEAF_TEX = ('textures\\architecture\\farmhouse\\ivy01.dds', 'textures\\architecture\\farmhouse\\ivy01_n.dds')
LEAF_UV = (0.630, 0.002, 0.750, 0.120)
STRIP_U = (0.012, 0.180)
# size: (radius x, height x, vine thickness x, leaf x)
SIZES = {'S': (0.62, 0.45, 0.65, 0.70), 'M': (1.0, 1.0, 1.0, 1.0), 'W': (1.75, 0.62, 1.15, 1.10), 'L': (1.9, 2.0, 1.8, 1.7)}
# how far from the actor's middle the vines run at a height (a person is ~128 tall, legs and hips within ~20)
PROFILE = [(-3, 36), (4, 28), (14, 22.5), (40, 19.5), (70, 17.5), (100, 17.5)]
# start angle, turns (sign = direction), top height
VINES = [(20, 1.55, 98), (112, -1.35, 84), (203, 1.30, 72), (290, -1.60, 104)]
PIECES, RINGS, SIDES = 4, 14, 6
THICK = (2.3, 0.55)
LEAVES, LEAF_SIZE = 6, (7.5, 10.5)      # a piece
BEGIN, LOOP, END = 0.80, 1.60, 0.60
SQUEEZE = 0.955
KEEP = -3.4028234663852886e38
FMAX = 3.4028234663852886e38


def path(vine, s, rng_phase):
    start, turns, top = vine
    z = -3 + (top + 3) * s ** 1.12
    r = np.interp(z, [p[0] for p in PROFILE], [p[1] for p in PROFILE])
    r += 1.3 * math.sin(9.0 * s + rng_phase) + 0.7 * math.sin(21.0 * s + 2 * rng_phase)
    a = math.radians(start + 360.0 * turns * s + 5.0 * math.sin(13.0 * s + rng_phase))
    return np.array([r * math.cos(a), r * math.sin(a), z + 1.4 * math.sin(11.0 * s + rng_phase)])


def frames(P):
    """Parallel-transported (tangent, side, up) along a polyline."""
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    u = np.cross(T[0], [0, 0, 1.0]); u /= np.linalg.norm(u)
    U = []
    for t in T:
        u = u - t * (u @ t); u /= np.linalg.norm(u)
        U.append(u)
    U = np.array(U)
    return T, U, np.cross(T, U)


def tube(P, R, T, U, V, v0):
    """Ring vertices of a tapering tube; texture strip round it, its length down the vine. Returns arrays + v at the end."""
    pos, uv, nrm, tan, bit = [], [], [], [], []
    v = v0
    for i in range(len(P)):
        if i:
            v += np.linalg.norm(P[i] - P[i - 1]) / 46.0
        for k in range(SIDES + 1):
            a = 2 * math.pi * k / SIDES
            n = math.cos(a) * U[i] + math.sin(a) * V[i]
            pos.append(P[i] + R[i] * n); nrm.append(n)
            uv.append((STRIP_U[0] + (STRIP_U[1] - STRIP_U[0]) * k / SIDES, v))
            tan.append(T[i]); bit.append(-math.sin(a) * U[i] + math.cos(a) * V[i])      # stored tangent = dP/dv, bitangent = dP/du
    tris = []
    w = SIDES + 1
    for i in range(len(P) - 1):
        for k in range(SIDES):
            a, b, c, d = i * w + k, i * w + k + 1, (i + 1) * w + k, (i + 1) * w + k + 1
            tris += [(a, b, c), (b, d, c)]
    return [np.array(x) for x in (pos, uv, nrm, tan, bit)] + [np.array(tris), v]


def leaf(at, out, along, size, rng):
    """A creased, drooping ivy leaf standing off the vine at `at`: stem at the vine, tip outward and down."""
    d = out * rng.uniform(0.55, 1.0) + along * rng.uniform(-0.6, 0.6) + np.array([0, 0, rng.uniform(-0.75, 0.15)])
    d /= np.linalg.norm(d)
    side = np.cross(d, out + np.array([0, 0, 0.8])); side /= np.linalg.norm(side)
    up = np.cross(side, d)
    pos, uv = [], []
    for r in range(4):
        for c in range(3):
            s, t = c / 2.0 - 0.5, r / 3.0
            pos.append(at + size * (d * t + side * s + up * (0.30 * abs(s) - 0.24 * t * t)))
            uv.append((LEAF_UV[0] + (c / 2.0) * (LEAF_UV[2] - LEAF_UV[0]), LEAF_UV[1] + t * (LEAF_UV[3] - LEAF_UV[1])))
    tris = []
    for r in range(3):
        for c in range(2):
            a = r * 3 + c
            tris += [(a, a + 3, a + 1), (a + 1, a + 3, a + 4)]
    pos = np.array(pos)
    n = np.zeros_like(pos)
    for a, b, c in tris:
        f = np.cross(pos[b] - pos[a], pos[c] - pos[a]); n[a] += f; n[b] += f; n[c] += f
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    if (n @ out).mean() < 0:            # the lit face looks away from the body
        n = -n
        tris = [(a, c, b) for a, b, c in tris]
    tan = d - n * (n @ d)[:, None]; tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    bit = side - n * (n @ side)[:, None]; bit /= np.linalg.norm(bit, axis=1, keepdims=True)
    return pos, np.array(uv), n, tan, bit, np.array(tris)


def pieces(size):
    """[(name, pivot, tube arrays, leaf arrays)] for one size."""
    rx, hx, tx, lx = SIZES[size]
    S = np.array([rx, rx, hx])
    rng = random.Random(77)
    out = []
    for vi, vine in enumerate(VINES):
        ph = rng.uniform(0, 6.28)
        n = PIECES * RINGS
        P = np.array([path(vine, i / n, ph) * S for i in range(n + 1)])
        R = np.array([(THICK[0] + (THICK[1] - THICK[0]) * (i / n) ** 0.8) * tx for i in range(n + 1)])
        R[-1] = 0.12 * tx
        T, U, V = frames(P)
        v = rng.random()
        for k in range(PIECES):
            a, b = k * RINGS, (k + 1) * RINGS + 1
            *tb, v = tube(P[a:b], R[a:b], T[a:b], U[a:b], V[a:b], v)
            L = []
            for q in range(LEAVES):
                i = a + int((q + rng.uniform(0.15, 0.85)) * RINGS / LEAVES)
                o = np.array([P[i][0], P[i][1], 0.0]); o /= np.linalg.norm(o)
                L.append(leaf(P[i] + o * R[i] * 0.6, o, T[i], rng.uniform(*LEAF_SIZE) * lx * (1.0 - 0.10 * k), rng))
            lf = [np.concatenate([x[j] for x in L]) for j in range(5)]
            lf.append(np.concatenate([x[5] + 12 * j for j, x in enumerate(L)]))
            tb[0] = tb[0] - P[a]; lf[0] = lf[0] - P[a]
            out.append((f'ZP_Vine{vi}{k}', P[a], tb, lf))
    return out


class Out:
    """An empty SE nif with the block layouts this art needs."""
    def __init__(self, like):
        n = self.n = nifse.Nif(like)
        n.types, n.type_idx, n.blocks, n.strings, n.maxlen, n.roots = [], [], [], [], 0, [0]

    def s(self, text):
        b = text.encode()
        for i, x in enumerate(self.n.strings):
            if bytes(x) == b:
                return i
        return self.n.add_string(text)

    def node(self, kind, name, t, children, extra=(), ctrl=-1, at=None):
        b = (struct.pack('<iI', self.s(name), len(extra)) + struct.pack('<%di' % len(extra), *extra) + struct.pack('<iI', ctrl, 0x8000E) +
             struct.pack('<3f', *t) + struct.pack('<9f', 1, 0, 0, 0, 1, 0, 0, 0, 1) + struct.pack('<fi', 1.0, -1) +
             struct.pack('<I', len(children)) + struct.pack('<%di' % len(children), *children) + struct.pack('<I', 0))
        if at is None:
            return self.n.add_block(kind, b)
        self.n.blocks[at] = bytearray(b)
        return at


def scale_track(o, keys):
    d = o.n.add_block('NiTransformData', struct.pack('<IIII', 0, 0, len(keys), 1) + b''.join(struct.pack('<2f', *k) for k in keys))
    return o.n.add_block('NiTransformInterpolator', struct.pack('<8fi', *([KEEP] * 8), d))


def build(size, root_src, like):
    o = Out(like)
    n = o.n
    root = n.add_block('BSFadeNode', b'')
    assert root == 0
    bged = n.add_block('BSBehaviorGraphExtraData', struct.pack('<iiB', o.s('BGED'), o.s('Magic\\BeginLoopEnd.hkx'), 0))
    bsx = n.add_block('BSXFlags', struct.pack('<iI', o.s('BSX'), 3))
    mgr = n.add_block('NiControllerManager', b'')
    multi = n.add_block('NiMultiTargetTransformController', b'')
    src_shape = root_src.find('BSTriShape')[0]
    src = nifse.read_trishape(root_src.blocks[src_shape])
    flags = struct.unpack_from('<I', root_src.blocks[src_shape], src['av']['flags'])[0]
    desc = src['desc']
    white = lambda k: np.full((k, 4), 255, np.uint8) if src.get('color') is not None else None

    def shader(tex, two_sided, gloss, spec):
        i = nifse.copy_lighting_shader(n, root_src, src['shader'])
        b = bytearray(n.blocks[i])
        assert struct.unpack_from('<I', b, 0)[0] == 0 and len(b) == 100, 'not a default lighting shader'
        f1, f2 = struct.unpack_from('<II', b, 16)
        assert bool(f2 & 0x20) == (src.get('color') is not None)
        struct.pack_into('<II', b, 16, f1 & ~0x8, (f2 | 0x10) if two_sided else f2)      # no vertex alpha; Double_Sided
        struct.pack_into('<5f', b, 72, gloss, 0.9, 1.0, 0.85, spec)
        n.blocks[i] = b
        ts = struct.unpack_from('<i', b, nifse.LSP_TEXSET)[0]
        k = len(nifse.texture_paths(n.blocks[ts]))
        n.blocks[ts] = nifse.texture_set(list(tex) + [''] * (k - 2))
        return i

    tops, names, lo, hi = [], [], np.full(3, 1e9), np.full(3, -1e9)
    order = {}
    for name, pivot, tb, lf in pieces(size):
        kids = []
        for part, (pos, uv, nrm, tan, bit, tris), tex, two in (('Stem', tb, VINE_TEX, False), ('Leaves', lf, LEAF_TEX, True)):
            f = np.cross(pos[tris[:, 1]] - pos[tris[:, 0]], pos[tris[:, 2]] - pos[tris[:, 0]])
            assert (np.einsum('ij,ij->i', f, nrm[tris[:, 0]]) > -1e-6).all(), (name, part, 'winding')
            sh = shader(tex, two, 40.0 if two else 30.0, 0.5)
            al = n.add_block('NiAlphaProperty', struct.pack('<iIiHB', -1, 0, -1, 0x12EC, 96)) if two else -1      # alpha test only
            kids.append(n.add_block('BSTriShape', nifse.write_trishape(o.s(f'{name}_{part}'), flags, (np.zeros(3), np.eye(3), 1.0), desc,
                                                                      pos, uv, nrm, tan, bit, white(len(pos)), tris, sh, al)))
            lo, hi = np.minimum(lo, (pos + pivot).min(0)), np.maximum(hi, (pos + pivot).max(0))
        order[name] = int(name[-1])
        tops.append(o.node('NiNode', name, pivot, kids)); names.append(name)
    coil = o.node('NiNode', 'ZP_VineCoil', (0, 0, 0), tops)
    targets = [('ZP_VineCoil', coil)] + list(zip(names, tops))

    def sequence(name, length, tracks, cycle, keys):
        body = b''
        for nm, _ in targets:
            body += struct.pack('<iiB5i', scale_track(o, tracks(nm)), multi, 0, o.s(nm), -1, o.s('NiTransformController'), -1, -1)
        tk = n.add_block('NiTextKeyExtraData', struct.pack('<iI', -1, len(keys)) + b''.join(struct.pack('<fi', t, o.s(k)) for t, k in keys))
        return n.add_block('NiControllerSequence', struct.pack('<iII', o.s(name), len(targets), 1) + body +
                           struct.pack('<fiIfffiiH', 1.0, tk, cycle, 1.0, 0.0, length, mgr, o.s('ZP_EntangleVines'), 0))

    def grow(nm):
        if nm not in order:
            return [(0.0, 1.0), (BEGIN, 1.0)]
        t0 = order[nm] * 0.18
        t1 = t0 + 0.24
        return [(0.0, 0.001)] + ([(t0, 0.001)] if t0 else []) + [(t1, 1.0), (BEGIN, 1.0)]

    def hold(nm):
        return [(0.0, 1.0), (LOOP / 2, SQUEEZE), (LOOP, 1.0)] if nm not in order else [(0.0, 1.0), (LOOP, 1.0)]

    def wither(nm):
        if nm not in order:
            return [(0.0, 1.0), (END, 1.0)]
        t0 = (PIECES - 1 - order[nm]) * 0.12
        return [(0.0, 1.0)] + ([(t0, 1.0)] if t0 else []) + [(t0 + 0.20, 0.001), (END, 0.001)]

    seqs = [sequence('mBegin', BEGIN, grow, 2, [(0.0, 'start'), (BEGIN, 'end')]),
            sequence('mLoop', LOOP, hold, 0, [(0.0, 'start'), (LOOP, 'end')]),
            sequence('mEnd', END, wither, 2, [(0.0, 'start'), (END - 0.03, 'EndAnim'), (END, 'end')])]
    pal = n.add_block('NiDefaultAVObjectPalette', struct.pack('<iI', root, len(targets)) +
                      b''.join(struct.pack('<I', len(nm)) + nm.encode() + struct.pack('<i', i) for nm, i in targets))
    time = struct.pack('<4f', 1.0, 0.0, FMAX, -FMAX)
    n.blocks[mgr] = bytearray(struct.pack('<iH', multi, 0x4C) + time + struct.pack('<iBI', root, 0, 3) + struct.pack('<3i', *seqs) + struct.pack('<i', pal))
    n.blocks[multi] = bytearray(struct.pack('<iH', -1, 0x6C) + time + struct.pack('<iH', root, len(targets)) + struct.pack('<%di' % len(targets), *[i for _, i in targets]))
    o.node('BSFadeNode', 'ZP_EntangleVines', (0, 0, 0), [coil], extra=(bged, bsx), ctrl=mgr, at=root)
    data = n.tobytes()
    back = nifse.Nif(data)
    assert len(back.blocks) == len(n.blocks) and all(bytes(a) == bytes(b) for a, b in zip(back.blocks, n.blocks))
    assert b'Zenderal' not in data and b'NamedNode' not in data
    return data, lo, hi, sum(len(nifse.read_trishape(back.blocks[i])['tris']) for i in back.find('BSTriShape'))


if __name__ == '__main__':
    tmp = tempfile.mkdtemp()
    assert bsa.extract(STOCK + 'E - Meshes.bsa', r'(?i)\\tropical\\vegetation\\smallroot01\.nif$', tmp)
    like = open(os.path.join(tmp, 'smallroot01.nif'), 'rb').read()
    os.makedirs(OUT_DIR, exist_ok=True)
    for size in SIZES:
        data, lo, hi, tris = build(size, nifse.Nif(like), like)
        open(os.path.join(OUT_DIR, f'Entangle{size}.nif'), 'wb').write(data)
        print(f'Entangle{size}.nif: {len(data)} bytes, {tris} triangles, bounds {lo.round().astype(int).tolist()} .. {hi.round().astype(int).tolist()}')
