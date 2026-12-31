"""Prophecy: the totem spells' hand art, leaves swirling round the hands in a faint gust of wind (curator 2026-12-27:
"change the equipped spell effect visual for the totems so swirling leaves around the hands", "use actual leafs", "the leafs
are static ... I want them swirling around with a faint gust of wind, is there not an existing template to work from", "the
leafs should be smaller than what we have currently").

Builds meshes\\Zenderal\\Prophecy\\TotemLeafHands.nif. Build 3 works from the game's own swirling hand effect, Dragonborn's
Whirlwind Cloak (meshes\\dlc02\\effects\\dlc2fxwhirlwindcloakhandeffects01.nif in Skyrim - Meshes0.bsa):
  - its animation controller, sequences and glow stay (the glow at GLOW_KEEP); its cloud rings and vapour ball are hidden:
    laid round the hand they swallowed it, dimmed they were a dark blob, and the curator wants a FAINT gust;
  - WISPS bent streaks of wind (the four streaks of textures\\effects\\DarkSwirlStripParts.dds) run round the hand ahead of the
    leaves, each swelling and easing on its own (an alpha track, the template's kind);
  - LEAVES small leaves ride that wind. Every one is moved by the effect's own animation controller: a track in each of its
    six sequences (idle, charge, ready, cast, staff idle, intro), a target of its NiMultiTargetTransformController, a name in
    its object palette, and the node flag 0x80 all of vanilla's animated nodes carry. No casting art of the game's moves a
    node with a lone NiTransformController; builds 1-2 did, and their leaves never turned (curator's recording, 02:32).
  - the leaves circle the hand's axis, some of them climbing from the wrist to the fingertips; while charging the gust picks
    up and draws in, on the cast it throws them outward, then new ones gather.
  - a leaf is a bent, creased sheet cut out of the game's own textures BY PATH (nothing copied): the lone ivy leaf of
    textures\\architecture\\farmhouse\\ivy01.dds (same place in Bethesda's, Skyrim 202X's and Mari's Flora's) and the first,
    face-on leaf of textures\\effects\\FXAspenLeafAnim.dds (Bethesda's and Rudy HQ's).
The magic node's Z runs from the wrist (-8.8) to the fingertips (+4.8); the hand lies at y +3.4 (XPMSE, measured).
Written into Patch Collection (not committed). The ARTO ZP_Prophecy_TotemLeafHands in tools/01 names the mesh.

Run: python src/Prophecy/tools/15-build-totem-leaf-hands.py [--out <file.nif>]
"""
import math
import os
import random
import struct
import sys

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'src', 'StingAndRise', 'tools'))
sys.path.insert(0, os.path.join(REPO, 'src', 'SettingsApplier', 'tools', 'capture'))
import nifse  # noqa: E402
import bsa  # noqa: E402

MODLIST = 'E:/Zenderal'
TEMPLATE = 'dlc2fxwhirlwindcloakhandeffects01.nif'
TEMPLATE_BSA = os.path.join(MODLIST, 'Stock Game', 'Data', 'Skyrim - Meshes0.bsa')
MESH_OUT = os.path.join(MODLIST, 'mods', 'Zenderal - Patch Collection', 'meshes', 'Zenderal', 'Prophecy', 'TotemLeafHands.nif')
SCRATCH = os.path.join(os.environ.get('TEMP', '.'), 'zp_totem_leaf')

CENTRE = (0.0, 2.6, -2.5)          # the middle of the hand in the magic node's axes
LEAVES, CLIMBING = 26, 10          # in all; of them climbing from wrist to fingertips (the others keep their height)
SIZE = (1.45, 2.25)                # a leaf's length (builds 1-2: 3.4-4.8; the hand is 13.6 long)
RADIUS = (5.6, 8.4)
IVY = ('textures\\architecture\\farmhouse\\ivy01.dds', (0.630, 0.002, 0.750, 0.120), (0.95, 1.00, 0.80), 1.9)
ASPEN = ('textures\\effects\\FXAspenLeafAnim.dds', (0.0, 0.0, 0.125, 0.125), (1.0, 0.95, 0.80), 1.15)
KINDS = (IVY, IVY, ASPEN)          # two green to one gold
HIDE = ('Globe:1', 'Cylinder04', 'Cylinder01:0')
GLOW, GLOW_KEEP = 'Glow:0', 0.30
WISP_TEX = 'textures\\effects\\DarkSwirlStripParts.dds'
# streak of the atlas (0-3 from the top), radius, height along the hand, arc, start (degrees), climb along the arc, width, strongest alpha
WISPS = [(1, 6.2, -5.4, 185, 0, 2.6, 3.2, 0.62), (2, 7.4, -2.2, 205, 135, 3.2, 3.8, 0.55), (0, 6.6, 1.0, 175, 250, 2.2, 3.0, 0.60),
         (3, 8.4, 2.6, 165, 45, -2.6, 4.0, 0.50), (1, 7.0, 5.0, 170, 190, 2.0, 2.8, 0.55), (2, 9.0, -0.4, 150, 310, -3.0, 3.4, 0.45)]
WISP_LAPS = 2                      # to the leaves' one
KEEP = -3.4028234663852886e38      # an interpolator field that leaves the node's own value


# ---- the leaf ---------------------------------------------------------------------------------------------

def leaf_sheet(size, rect, crease=0.16, curl=0.22):
    """A leaf lying in x/y (stem at +y, tip at -y), 3 x 5 vertices: creased down the middle, curled along its length; the two
    halves shaded a little apart. Positions centred, uv inside rect."""
    u0, v0, u1, v1 = rect
    pos, uv, col = [], [], []
    for r in range(5):
        for c in range(3):
            s, t = c / 2.0 - 0.5, r / 4.0 - 0.5             # -0.5 .. 0.5
            pos.append((s * size, -t * size, (abs(s) * 2 * crease - curl * (2 * t) ** 2 * 0.5) * size))
            uv.append((u0 + (c / 2.0) * (u1 - u0), v0 + (r / 4.0) * (v1 - v0)))
            k = (199, 235, 255)[c]
            col.append((k, k, k, 255))
    tris = []
    for r in range(4):
        for c in range(2):
            a = r * 3 + c
            tris += [(a, a + 3, a + 1), (a + 1, a + 3, a + 4)]
    pos, tris = np.array(pos), np.array(tris)
    n = np.zeros_like(pos)
    for a, b, c in tris:
        f = np.cross(pos[b] - pos[a], pos[c] - pos[a])
        n[a] += f; n[b] += f; n[c] += f
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    t = np.tile([1.0, 0.0, 0.0], (len(pos), 1))
    t -= n * (t * n).sum(1, keepdims=True)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    return pos, np.array(uv), n, t, np.cross(n, t), np.array(col, np.uint8), tris


# ---- its flight -------------------------------------------------------------------------------------------

def quat(axis, a):
    s = math.sin(a / 2)
    return np.array([math.cos(a / 2), axis[0] * s, axis[1] * s, axis[2] * s])


def mul(p, q):
    a, b, c, d = p
    e, f, g, h = q
    return np.array([a * e - b * f - c * g - d * h, a * f + b * e + c * h - d * g, a * g - b * h + c * e + d * f, a * h + b * g - c * f + d * e])


class Flight:
    """One leaf's path. Everything is a function of `turn`, the wind's own clock, and repeats whenever turn grows by 1, so any
    sequence that ends on a whole turn runs into the next without a jump."""
    def __init__(self, i, rng):
        self.climbs = i % LEAVES in set(range(0, LEAVES, LEAVES // CLIMBING)[:CLIMBING])
        self.start = 2 * math.pi * (i * 0.381966) + rng.uniform(-0.2, 0.2)
        self.laps = 2 if rng.random() < 0.25 else 1
        self.radius = rng.uniform(*RADIUS)
        self.height = rng.uniform(-5.2, 5.6)
        self.rise0 = (i / LEAVES * 3.7) % 1.0
        self.phase = [rng.random() for _ in range(4)]
        ax = np.array([rng.gauss(0, 0.45), rng.gauss(0, 1), rng.gauss(0, 0.45)])       # tumbling mostly head over heels along the path
        self.axis = ax / np.linalg.norm(ax)
        self.rolls = rng.choice((1, 1, 2, -1, 2))
        self.seat = mul(quat((1, 0, 0), rng.uniform(-0.7, 0.7)), quat((0, 1, 0), rng.uniform(-0.8, 0.8)))

    def wrap(self):
        """Where in a turn a climbing leaf jumps back to the wrist (None: never)."""
        return (1.0 - self.rise0) % 1.0 if self.climbs else None

    def at(self, turn, gather=1.0, lift=0.0, show=1.0, side=0.0):
        s = lambda k, p: math.sin(2 * math.pi * (k * turn + self.phase[p]))
        a = self.start + 2 * math.pi * self.laps * turn + 0.30 * s(1, 0) + 0.10 * s(3, 1)        # the gust pushes and lets go
        size = show
        if self.climbs:
            f = (self.rise0 + turn + side) % 1.0
            z, r = -8.2 + 15.0 * f, self.radius * (0.86 + 0.22 * f)
            size *= max(0.0, min(1.0, 7 * f, 7 * (1 - f)))
        else:
            z, r = self.height + 1.1 * s(1, 2), self.radius
        r *= gather * (1 + 0.09 * s(2, 3))
        p = np.array([r * math.cos(a), r * math.sin(a), z + lift]) + CENTRE
        q = mul(mul(quat((0, 0, 1), a), self.seat), quat(self.axis, 2 * math.pi * self.rolls * turn))
        return p, q, max(size, 0.001)


def ramp(t, a, b):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


IN = 0.86           # how far the charged gust draws the leaves in
# sequence: (keys, turn(u), gather/lift/show(t)) with u = t / length. The charge starts at the idle's pace and ends at the ready's.
PLAN = {
    'mIdle': (44, lambda u: u, lambda t: (1.0, 0.0, 1.0)),
    'mIdleStaff': (44, lambda u: u, lambda t: (1.0, 0.0, 1.0)),
    'mCharge': (110, lambda u: 2 * u + u * u, lambda t: (1.0 - (1.0 - IN) * ramp(t, 0.0, 1.2), 0.0, 1.0)),
    'mReady': (72, lambda u: 2 * u, lambda t: (IN, 0.0, 1.0)),
    'mCast': (44, lambda u: u, lambda t: (IN + 1.9 * ramp(t, 0.0, 0.6), 9.0 * ramp(t, 0.0, 0.6), 1.0 - ramp(t, 0.22, 0.6)) if t < 0.72 else (1.35 - 0.35 * ramp(t, 0.72, 1.6), 0.0, ramp(t, 0.78, 1.5))),
    'mIntro': (1, lambda u: 0.0, lambda t: (1.0, 0.0, 1.0)),
}


def track(flight, length, plan):
    """[(time, position, quaternion, scale)] for one leaf in one sequence."""
    count, turn, state = plan
    times = [(length * k / count, 0.0) for k in range(count + 1)]
    w = flight.wrap()
    if w is not None and count > 1:                       # two keys round each jump back to the wrist, where the leaf has shrunk to nothing
        u = np.linspace(0, 1, 20001)
        v = np.array([turn(x) for x in u])
        for k in range(int(v[-1]) + 1):
            if v[0] + 1e-4 < k + w < v[-1] - 1e-4:
                t = length * float(np.interp(k + w, v, u))
                times += [(t - 0.004, -1.0), (t + 0.004, 1.0)]
        times.sort()
        jumps = [t for t, s in times if s]
        times = [x for x in times if x[1] or all(abs(x[0] - j) > 0.006 for j in jumps) or x[0] in (0.0, length)]
    out, last = [], None
    for t, s in times:
        t = min(max(t, 0.0), length)
        g, l, sh = state(t)
        tr = turn(t / length)
        if s:                                             # land exactly on the near side of the jump
            tr = round(tr - w) + w + 1e-6 * s
        p, q, z = flight.at(tr, g, l, sh)
        if last is not None and np.dot(q, last) < 0:
            q = -q
        last = q
        out.append((t, p, q, z))
    assert all(b[0] > a[0] for a, b in zip(out, out[1:])), [x[0] for x in out]
    return out


class Wisp:
    def __init__(self, i):
        _, self.r, self.height, _, self.start, _, _, self.strong = WISPS[i]
        self.phase = i * 0.29

    def at(self, turn, gather=1.0, lift=0.0, show=1.0):
        a = math.radians(self.start) + 2 * math.pi * WISP_LAPS * turn
        p = np.array([0, 0, self.height + lift + 0.6 * math.sin(2 * math.pi * (turn + self.phase))]) + CENTRE
        swell = 0.5 + 0.5 * math.sin(2 * math.pi * (2 * turn + self.phase))
        return p, quat((0, 0, 1), a), gather, self.strong * (0.30 + 0.70 * swell) * show


def plain_track(wisp, length, plan):
    count, turn, state = plan
    out, last = [], None
    for k in range(count + 1):
        t = length * k / count
        p, q, z, al = wisp.at(turn(t / length), *state(t))
        if last is not None and np.dot(q, last) < 0:
            q = -q
        last = q
        out.append((t, p, q, z, al))
    return out


# ---- the mesh --------------------------------------------------------------------------------------------

def named(n, name):
    k = [i for i in range(len(n.blocks)) if n.btype(i) in ('NiNode', 'NiBillboardNode', 'BSFadeNode', 'BSTriShape') and
         n.string(struct.unpack_from('<i', n.blocks[i], 0)[0]) == name]
    assert len(k) == 1, (name, k)
    return k[0]


def effect_shader_tail(b):
    """Offset of the clamp/falloff/emissive tail behind a BSEffectShaderProperty's texture path (no extra data)."""
    assert struct.unpack_from('<I', b, 4)[0] == 0
    return 40 + struct.unpack_from('<I', b, 36)[0]


def move(n, i, d):
    f = nifse.av_fields(n.blocks[i])
    b = bytearray(n.blocks[i])
    t = struct.unpack_from('<3f', b, f['translation'])
    struct.pack_into('<3f', b, f['translation'], *[a + c for a, c in zip(t, d)])
    n.blocks[i] = b


def add_leaf(n, name, kind, size, desc):
    tex, rect, tint, mult = kind
    pos, uv, nrm, tan, bit, col, tris = leaf_sheet(size, rect)
    sh = n.add_block('BSEffectShaderProperty', struct.pack('<iIi', -1, 0, -1) + struct.pack('<2I', 0x80000000, 0x31) +      # Z test; Z write, two-sided, vertex colours
                     struct.pack('<4f', 0, 0, 1, 1) + struct.pack('<I', len(tex)) + tex.encode() +
                     struct.pack('<I', 0xFF03) + struct.pack('<4f', 1, 1, 1, 1) + struct.pack('<4f', *tint, 1.0) +
                     struct.pack('<2f', mult, 0.0) + struct.pack('<I', 0))
    al = n.add_block('NiAlphaProperty', struct.pack('<iIiHB', -1, 0, -1, 0x12ED, 90))
    shape = n.add_block('BSTriShape', nifse.write_trishape(n.add_string(name + ':0'), 0xC000E, (np.zeros(3), np.eye(3), 1.0), desc,
                                                           pos, uv, nrm, tan, bit, col, tris, sh, al))
    return n.add_block('NiNode', struct.pack('<iIiI', n.add_string(name), 0, -1, 0x8008E) + struct.pack('<3f', *CENTRE) +
                       struct.pack('<9f', *np.eye(3).reshape(-1)) + struct.pack('<fi', 1.0, -1) + struct.pack('<IiI', 1, shape, 0))


def add_wisp(n, i, desc, like):
    """A streak bent round the hand's axis, its alpha driven by a copy of the template's own alpha controller `like`."""
    row, radius, _, arc, _, climb, width, strong = WISPS[i]
    cols = 24
    pos, uv, nrm, tan, bit, col = [], [], [], [], [], []
    for c in range(cols + 1):
        u = c / cols
        a = math.radians(arc) * u
        out = np.array([math.cos(a), math.sin(a), 0.0])
        for v in (0.0, 0.5, 1.0):
            pos.append(out * (radius + 0.35 * math.sin(3 * a)) + np.array([0, 0, climb * (u - 0.5) + width * (0.5 - v)]))
            uv.append((0.01 + 0.98 * u, (row + 0.03 + 0.94 * v) / 4))
            nrm.append(out); tan.append((0, 0, -1.0)); bit.append((-math.sin(a), math.cos(a), 0))
            col.append((255, 255, 255, int(255 * min(1.0, 5 * u, 5 * (1 - u)))))
    tris = []
    for c in range(cols):
        for v in range(2):
            a = c * 3 + v
            tris += [(a, a + 1, a + 3), (a + 1, a + 4, a + 3)]
    name = f'ZP_Wisp{i}'
    ctl = n.add_block('BSEffectShaderPropertyFloatController', bytes(n.blocks[like]))
    itp = struct.unpack_from('<i', n.blocks[like], 26)[0]
    sh = n.add_block('BSEffectShaderProperty', struct.pack('<iIi', -1, 0, ctl) + struct.pack('<2I', 0x80000008, 0x30) +      # Z test, vertex alpha; two-sided, vertex colours
                     struct.pack('<4f', 0, 0, 1, 1) + struct.pack('<I', len(WISP_TEX)) + WISP_TEX.encode() +
                     struct.pack('<I', 0xFF03) + struct.pack('<4f', 1, 1, 1, 1) + struct.pack('<4f', 0.80, 0.90, 0.74, strong) +
                     struct.pack('<2f', 1.0, 0.0) + struct.pack('<I', 0))
    struct.pack_into('<i', n.blocks[ctl], 0, -1)
    struct.pack_into('<2i', n.blocks[ctl], 22, sh, n.add_block(n.btype(itp), bytes(n.blocks[itp])))
    al = n.add_block('NiAlphaProperty', struct.pack('<iIiHB', -1, 0, -1, 0x10ED, 128))
    shape = n.add_block('BSTriShape', nifse.write_trishape(n.add_string(name + ':0'), 0xC000E, (np.zeros(3), np.eye(3), 1.0), desc,
                                                           np.array(pos), np.array(uv), np.array(nrm), np.array(tan, float), np.array(bit), np.array(col, np.uint8), np.array(tris), sh, al))
    node = n.add_block('NiNode', struct.pack('<iIiI', n.add_string(name), 0, -1, 0x8008E) + struct.pack('<3f', *CENTRE) +
                       struct.pack('<9f', *np.eye(3).reshape(-1)) + struct.pack('<fi', 1.0, -1) + struct.pack('<IiI', 1, shape, 0))
    return node, ctl


def build():
    os.makedirs(SCRATCH, exist_ok=True)
    got = bsa.extract(TEMPLATE_BSA, r'dlc02\\effects\\' + TEMPLATE.replace('.', r'\.') + '$', SCRATCH)
    assert len(got) == 1, got
    n = nifse.Nif(open(os.path.join(SCRATCH, TEMPLATE), 'rb').read())
    root = n.roots[0]
    for name in HIDE:
        k = named(n, name)
        f = nifse.av_fields(n.blocks[k])['flags']
        struct.pack_into('<I', n.blocks[k], f, struct.unpack_from('<I', n.blocks[k], f)[0] | 1)
    move(n, named(n, 'BillBoardNode'), CENTRE)
    shape = nifse.read_trishape(n.blocks[named(n, GLOW)])
    glow, desc = shape['shader'], shape['desc']
    o = effect_shader_tail(n.blocks[glow]) + 4 + 16 + 16
    struct.pack_into('<f', n.blocks[glow], o, struct.unpack_from('<f', n.blocks[glow], o)[0] * GLOW_KEEP)
    # the leaves
    rng = random.Random(1227)
    flights, nodes, names = [], [], []
    for i in range(LEAVES):
        names.append(f'ZP_Leaf{i:02d}')
        flights.append(Flight(i, rng))
        nodes.append(add_leaf(n, names[-1], KINDS[i % len(KINDS)], rng.uniform(*SIZE), desc))
    assert sum(f.climbs for f in flights) == CLIMBING
    # the template's alpha controller: variable 5, on its glow
    c = struct.unpack_from('<i', n.blocks[glow], 8)[0]
    while n.btype(c) != 'BSEffectShaderPropertyFloatController':
        c = struct.unpack_from('<i', n.blocks[c], 0)[0]
    assert struct.unpack_from('<I', n.blocks[c], 30)[0] == 5 and len(n.blocks[c]) == 34
    wisps = [Wisp(i) for i in range(len(WISPS))]
    made = [add_wisp(n, i, desc, c) for i in range(len(WISPS))]
    n.blocks[root] = nifse.set_children(n.blocks[root], nifse.node_children(n.blocks[root])[1] + nodes + [w for w, _ in made])
    nodes += [w for w, _ in made]
    names += [f'ZP_Wisp{i}' for i in range(len(WISPS))]
    # targets of the effect's transform controller: its own three, then the leaves (the file's empty spare slots go)
    multi = n.find('NiMultiTargetTransformController')[0]
    b = bytes(n.blocks[multi])
    k = struct.unpack_from('<H', b, 26)[0]
    own = [x for x in struct.unpack_from('<%di' % k, b, 28) if x >= 0]
    assert len(b) == 28 + 4 * k and len(own) == 3
    n.blocks[multi] = bytearray(b[:26] + struct.pack('<H', len(own) + len(nodes)) + struct.pack('<%di' % (len(own) + len(nodes)), *own, *nodes))
    pal = n.find('NiDefaultAVObjectPalette')[0]
    b = bytes(n.blocks[pal])
    listed = list(zip(names, nodes)) + [(f'ZP_Wisp{i}:0', named(n, f'ZP_Wisp{i}:0')) for i in range(len(WISPS))]      # every object a sequence names, shapes too
    n.blocks[pal] = bytearray(b[:4] + struct.pack('<I', struct.unpack_from('<I', b, 4)[0] + len(listed)) + b[8:] +
                              b''.join(struct.pack('<I', len(nm)) + nm.encode() + struct.pack('<i', i) for nm, i in listed))
    # a track for every leaf in every sequence
    done = set()
    for q in n.find('NiControllerSequence'):
        b = bytes(n.blocks[q])
        k = struct.unpack_from('<I', b, 4)[0]
        name = n.string(struct.unpack_from('<i', b, 0)[0])
        length = struct.unpack_from('<f', b, 12 + 29 * k + 20)[0]
        add = b''
        def block(itp, ctl, *ids):
            return struct.pack('<iiB5i', itp, ctl, 0, *[n.add_string(x) if x else -1 for x in ids], -1)
        for nm, fl in zip(names, flights + wisps):
            if isinstance(fl, Wisp):
                full = plain_track(fl, length, PLAN[name])
                keys = [x[:4] for x in full]
                fd = n.add_block('NiFloatData', struct.pack('<II', len(full), 1) + b''.join(struct.pack('<2f', x[0], x[4]) for x in full))
                add += block(n.add_block('NiFloatInterpolator', struct.pack('<fi', KEEP, fd)), made[int(nm[-1])][1], nm + ':0', 'BSEffectShaderProperty',
                             'BSEffectShaderPropertyFloatController', '5')
            else:
                keys = track(fl, length, PLAN[name])
            d = struct.pack('<II', len(keys), 1) + b''.join(struct.pack('<5f', t, *r) for t, _, r, _ in keys)
            d += struct.pack('<II', len(keys), 1) + b''.join(struct.pack('<4f', t, *p) for t, p, _, _ in keys)
            d += struct.pack('<II', len(keys), 1) + b''.join(struct.pack('<2f', t, s) for t, _, _, s in keys)
            itp = n.add_block('NiTransformInterpolator', struct.pack('<8fi', *([KEEP] * 8), n.add_block('NiTransformData', d)))
            add += block(itp, multi, nm, None, 'NiTransformController', None)
        n.blocks[q] = bytearray(b[:4] + struct.pack('<I', k + len(add) // 29) + b[8:12 + 29 * k] + add + b[12 + 29 * k:])
        done.add(name)
    assert done == set(PLAN), done
    data = n.tobytes()
    back = nifse.Nif(data)
    assert len(back.blocks) == len(n.blocks) and all(bytes(x) == bytes(y) for x, y in zip(back.blocks, n.blocks))
    assert b'Zenderal' not in data and data.count(IVY[0].encode()) + data.count(ASPEN[0].encode()) == LEAVES
    return data


if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else MESH_OUT
    data = build()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out + '.new', 'wb').write(data)
    os.replace(out + '.new', out)
    print(f'wrote {out} ({len(data)} bytes, {LEAVES} leaves, {CLIMBING} of them climbing, {len(WISPS)} wisps of wind)')
