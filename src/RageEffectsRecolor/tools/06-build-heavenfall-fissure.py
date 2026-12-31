"""Heavenfall as a branching fissure of molten fire cracks on the ground (curator 2026-12-08, 16:45: "instead of this
single red and black trail, it creates a branching fissure of molten fire cracks on the ground, use smoke and fire
effects", "at least 3 branching fissures that fork and crack on the floor", "with Dark orange Fire glowing from the
cracks", reference: Path of Exile 2's branching fissures).

Built from the pack's pristine DarkWarriorBeamSlashProj_Upgraded.nif (tools/01's copy in .build/): its block indices are
kept, so nothing needs a reference remap. What changes:

* The two XTrail sheets (vertical, 1181 units long) become our ribbons laid on the ground: `XTrailComplete:0` the
  fissure core (normal blend, our generated `fissure.dds`: black sooty rims, dark red walls, a dark orange molten
  centre), `XTrailComplete:1` the glow (additive, vanilla `fxcrackstile.dds` tiled along a 3x wider ribbon, dark orange,
  vertex alpha 1 on the spine and 0 at the edges: hairline cracks splaying off each fissure). Their alpha controllers
  are rewritten: the core lights in 0.12 s, holds, and cools out over the last 1.5 s; the glow dies earlier.
* Three root fissures (straight ahead and +-34 degrees) with forks and sub-forks, jagged polylines, width tapering
  from 18 to 3 units, every tip fading. The ground is GROUND_Z below the projectile's origin (the launch point is the
  player's instant caster; the old sheets reached 140-200 units under it).
* The pack's particle systems re-aimed as NiPSysMeshEmitters emitting from the core ribbon's surface (velocity straight
  up): Vapor -> flames (fxfireatlas02, 8 sub-frames), Sparks -> embers, DarkParticles -> smoke (smokeparticles01,
  one random puff each, normal blend, dark). Demi stays as the slam flash, in orange.
* Detached: WhispBase, DarkFlashes, both pStrips strip systems (the "rays"), the whole Claw01 sweep (both Wave rings,
  BoneTip, the emitter node), Flashes, Flashes_Worldspace, Feathers. The light's AttachLight node moves to the root.

The projectile 00087E and the DoT 000816 are overridden in Zenderal - Rage Effects.esp (tools/02): the projectile
points at our mesh and lives LIFE seconds; the DoT is fire (Enderal's FireFXShader, fire resistance, no illusion art).
Writes the mesh and texture into both the standalone mod and Patch Collection."""
import argparse
import importlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, 'src', 'StingAndRise', 'tools'))
import nifse                                                     # noqa: E402
rr = importlib.import_module('01-build-rage-recolor')
t3 = importlib.import_module('03-build-rage-blood')

BS = chr(92)
SRC_MESH = os.path.join(rr.BUILD_DIR, 'darkwarriorbeamslashproj_upgraded.nif')
MESH_REL = BS.join(['meshes', 'Zenderal', 'Rage', 'HeavenfallFissure.nif'])
CORE_TEX = BS.join(['textures', 'zenderal', 'rage', 'fissure.dds'])
GLOW_TEX = BS.join(['textures', 'zenderal', 'rage', 'fissureglow.dds'])     # generated: a soft orange band (unused since build 4)
FIRE_TEX = BS.join(['textures', 'effects', 'firewave01.dds'])               # a tall flame column, 512 x 1024
FLAME_ANIM_TEX = BS.join(['textures', 'effects', 'fxfirecolumnanimloop.dds'])   # 8 x 8 animated flame
SMOKE_TEX = BS.join(['textures', 'effects', 'smokeparticles01.dds'])    # 4 x 4 smoke puffs
MODS = (rr.OUT_MOD, rr.PC_MOD)

FIRE_HEIGHT, FIRE_BELOW = 120.0, 40.0   # the standing fire along each crack: above / below the ground guess
LIFE = 4.0                 # the projectile's life (Range / Speed in the override) and the mesh's whole timeline
GROUND_Z = 0.0             # build 5: placed as an explosion at the player's feet by the Rage DLL (1.16.2): the origin IS the ground
SEED = 20261208

# blocks of the pristine mesh (listed by tools/06's dump, 2026-12-08)
CORE, GLOW = 308, 314                       # XTrailComplete:0 / :1 (shape, shader +1, float ctlr +2, alpha +5)
ORDERED = 4                                 # BSOrderedNode holding every drawn thing
VAPOR, SPARKS, DARK, DEMI = 199, 222, 286, 243
ATTACH_LIGHT = 92
EMITTER = {VAPOR: 214, SPARKS: 237, DARK: 301, DEMI: 258}
COLOR_MOD = {VAPOR: 215, SPARKS: 238, DARK: 302, DEMI: 259}
SUBTEX = {VAPOR: 217, DARK: 304}
PSYS_DATA = {VAPOR: 205, DARK: 292}
EMITTER_CTLR = {VAPOR: 200, SPARKS: 223, DARK: 287, DEMI: 244}
SHADER = {VAPOR: 206, SPARKS: 229, DARK: 293, DEMI: 250}
SCALE_MOD = {DARK: 305}
VEL_NORMALS, EMIT_FACE_SURFACE = 0, 3           # velocity along the emitter mesh's normals (+z), as the pack's strips
F1_VERTEX_ALPHA, F1_PAL_COLOR, F1_PAL_ALPHA = 1 << 3, 1 << 4, 1 << 5
ALPHA_NORMAL, ALPHA_ADDITIVE = 0x10ED, 0x100D                     # the pack's own two flag words


# ---- fissure layout -------------------------------------------------------------------------------------------

def polylines(rng):
    """[(points (n, 2), widths (n,))]: three root fissures from the origin, each forking twice, every fork forking once."""
    out = []

    def grow(start, heading, length, width, depth, outward=0.0):
        step = 48.0
        n = max(3, int(length / step))
        pts = [np.array(start, float)]
        h = heading
        for i in range(n):
            h += rng.uniform(-0.28, 0.28) + 0.3 * (heading - h)           # jitter with a pull back to the course
            kink = rng.uniform(0.7, 1.3)
            pts.append(pts[-1] + step * kink * np.array([np.sin(h), np.cos(h)]))
        pts = np.array(pts)
        s = np.linspace(0, 1, len(pts))
        widths = width * (1 - 0.82 * s ** 1.4)
        out.append((pts, widths))
        if depth < 2:
            at = [0.38, 0.66] if depth == 0 else [0.5]
            for a in at:
                i = int(a * (len(pts) - 1))
                side = outward if outward and depth == 0 and a == at[0] else rng.choice([-1.0, 1.0])   # the side roots' first fork fans outward
                d = pts[i + 1] - pts[i]
                base = np.arctan2(d[0], d[1])
                grow(pts[i], base + side * rng.uniform(0.55, 0.95), length * rng.uniform(0.45, 0.6),
                     width * 0.62, depth + 1)

    # the pack's trail ran 1181 units ahead; the curator: "span out at least 10 meters in front of the player" (700+)
    for ang, ln in ((0.0, 1150.0), (0.5, 900.0), (-0.5, 900.0)):
        grow((0.0, 0.0), ang + rng.uniform(-0.1, 0.1), ln, 64.0, 0, float(np.sign(ang)))
    return out


def ribbon(lines, width_mult, across, z, repeat):
    """Flat ribbons: `across` vertices per station (2: edges only; 3: spine + edges). Returns pos, uv, color, tris."""
    P, UV, C, T = [], [], [], []
    for pts, widths in lines:
        d = np.gradient(pts, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        perp = np.stack([d[:, 1], -d[:, 0]], 1)
        dist = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        n = len(pts)
        base = len(P)
        for i in range(n):
            w = widths[i] * width_mult
            tip = 1.0 - max(0.0, (i / (n - 1) - 0.72) / 0.28) ** 1.5          # the last 28% fades out
            root = min(1.0, 0.35 + dist[i] / 30.0)
            a = tip * root
            if across == 2:
                for side, u in ((-1.0, 0.0), (1.0, 1.0)):
                    P.append([*(pts[i] + side * perp[i] * w / 2), z])
                    UV.append([u, dist[i] / repeat])
                    C.append([255, 255, 255, int(255 * a)])
            else:
                for side, u, ca in ((-1.0, 0.0, 0.0), (0.0, 0.5, 1.0), (1.0, 1.0, 0.0)):
                    P.append([*(pts[i] + side * perp[i] * w / 2), z])
                    UV.append([u, dist[i] / repeat])
                    C.append([255, 255, 255, int(255 * a * ca)])
        for i in range(n - 1):
            for j in range(across - 1):
                a0, a1 = base + i * across + j, base + i * across + j + 1
                b0, b1 = a0 + across, a1 + across
                T.append([a0, b0, a1])
                T.append([a1, b0, b1])
    P, UV, C, T = np.array(P, float), np.array(UV, float), np.array(C, np.uint8), np.array(T, int)
    N = np.tile([0.0, 0.0, 1.0], (len(P), 1))
    tan = np.tile([1.0, 0.0, 0.0], (len(P), 1))
    bit = np.tile([0.0, 1.0, 0.0], (len(P), 1))
    return P, UV, C, T, N, tan, bit


def fence(lines, z, height, below, repeat):
    """Vertical fire sheets standing on every crack: one quad strip per polyline, bottom `below` units under the ground
    (where the terrain dips) to `height` above it; u along the crack (the flame column tiled every `repeat` units),
    v 1 at the bottom and 0 at the top; vertex alpha fades at the crack's tip and at the root."""
    P, UV, C, T = [], [], [], []
    for pts, widths in lines:
        dist = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        n = len(pts)
        base = len(P)
        for i in range(n):
            tip = 1.0 - max(0.0, (i / (n - 1) - 0.72) / 0.28) ** 1.5
            a = tip * min(1.0, 0.35 + dist[i] / 30.0) * min(1.0, widths[i] / 20.0)
            for zz, v, ca in ((z - below, 1.0, 0.0), (z + 0.35 * height, 0.6, 1.0), (z + height, 0.0, 0.0)):
                P.append([pts[i][0], pts[i][1], zz])
                UV.append([dist[i] / repeat, v])
                C.append([255, 255, 255, int(255 * a * ca)])
        for i in range(n - 1):
            for j in range(2):
                a0, a1 = base + i * 3 + j, base + i * 3 + j + 1
                b0, b1 = a0 + 3, a1 + 3
                T.append([a0, b0, a1])
                T.append([a1, b0, b1])
    P, UV, C, T = np.array(P, float), np.array(UV, float), np.array(C, np.uint8), np.array(T, int)
    N = np.tile([0.0, 0.0, 1.0], (len(P), 1))
    tan = np.tile([1.0, 0.0, 0.0], (len(P), 1))
    bit = np.tile([0.0, 1.0, 0.0], (len(P), 1))
    return P, UV, C, T, N, tan, bit


def add_float_controller(n, shader, var, keys):
    """Chain a BSEffectShaderPropertyFloatController (controlled variable `var`: 8 = V offset) with linear `keys` in
    front of shader block `shader`'s controllers (layouts as the pack's own 34 / 8 / 8+ byte blocks)."""
    b = n.blocks[shader]
    at = nifse.net_end(b) - 4
    old = struct.unpack_from('<i', b, at)[0]
    kd = n.add_block('NiFloatData', struct.pack('<II', len(keys), 1) + b''.join(struct.pack('<2f', tt, v) for tt, v in keys))
    ki = n.add_block('NiFloatInterpolator', struct.pack('<fi', keys[0][1], kd))
    kc = n.add_block('BSEffectShaderPropertyFloatController',
                     struct.pack('<iHffffiiI', old, 0x48, 1.0, 0.0, keys[0][0], keys[-1][0], shader, ki, var))
    assert len(n.blocks[kc]) == 34
    struct.pack_into('<i', b, at, kc)
    return kc


# ---- the core texture -----------------------------------------------------------------------------------------

def fissure_texture(w=128, h=512, seed=SEED):
    """RGBA, u across the crack, v along it (tiles): alpha = the crack's ragged body, colour black rim -> dark red
    walls -> dark orange molten centre, with lumps and bright drops of melt along the middle."""
    rng = np.random.default_rng(seed)
    v = np.arange(h) / h
    u = (np.arange(w) + 0.5) / w - 0.5
    # the body's half width wanders along v (periodic in v so the texture tiles)
    half = 0.42 + 0.05 * np.sin(2 * np.pi * (3 * v + rng.random())) + 0.05 * np.sin(2 * np.pi * (7 * v + rng.random())) \
        + 0.03 * np.sin(2 * np.pi * (17 * v + rng.random()))
    # the molten centre's half width
    core = 0.26 + 0.05 * np.sin(2 * np.pi * (5 * v + rng.random())) + 0.03 * np.sin(2 * np.pi * (13 * v + rng.random()))   # most of the crack is melt (0.085 drew a dotted hairline)
    # fine jaggedness
    jag = 0.02 * np.sin(2 * np.pi * (41 * v + rng.random())) + 0.012 * np.sin(2 * np.pi * (97 * v + rng.random()))
    au = np.abs(u)[None, :]
    body = np.clip((half[:, None] + jag[:, None] - au) / 0.03, 0, 1)
    melt = np.clip((core[:, None] + 0.5 * jag[:, None] - au) / 0.03, 0, 1)
    wall = np.clip(1 - (au - core[:, None]) / (half[:, None] - core[:, None] + 1e-6), 0, 1)
    heat = melt + 0.7 * wall ** 1.6 * (1 - melt)
    # drops of brighter melt along the centre
    drops = np.zeros((h, w))
    for _ in range(26):
        cy, cx = rng.random() * h, (0.5 + rng.uniform(-0.05, 0.05)) * w
        ry, rx = rng.uniform(8, 22), rng.uniform(3, 6)
        yy = (np.arange(h) - cy + h / 2) % h - h / 2
        drops += np.exp(-((yy[:, None] / ry) ** 2 + ((np.arange(w) - cx)[None, :] / rx) ** 2))
    heat = np.clip(heat + 0.5 * np.clip(drops, 0, 1) * melt, 0, 1)
    # colour ramp: 0 black -> 0.45 dark red -> 0.8 dark orange -> 1 orange
    r = np.interp(heat, [0, 0.25, 0.55, 0.85, 1.0], [0.03, 0.35, 0.85, 1.0, 1.0])
    g = np.interp(heat, [0, 0.25, 0.55, 0.85, 1.0], [0.01, 0.06, 0.25, 0.45, 0.70])
    b = np.interp(heat, [0, 0.25, 0.55, 0.85, 1.0], [0.01, 0.02, 0.03, 0.06, 0.18])
    soot = body * (0.55 + 0.45 * np.clip((half[:, None] - au) / 0.08, 0, 1))      # the rim half-covers the ground
    alpha = np.clip(np.maximum(soot, melt), 0, 1)
    im = np.stack([r, g, b, alpha], -1)
    return (np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)


def glow_texture(w=64, h=64):
    """Soft orange band across u (additive): the firelight the cracks throw on the ground around them."""
    u = (np.arange(w) + 0.5) / w - 0.5
    a = np.exp(-(u / 0.22) ** 2)
    im = np.zeros((h, w, 4))
    im[..., 0], im[..., 1], im[..., 2] = 1.0, 0.42 + 0.25 * a[None, :], 0.08
    im[..., 3] = a[None, :]
    return (np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)


def write_dds(rgba, dst_rel, modlist):
    from PIL import Image
    tc = rr.texconv()
    with tempfile.TemporaryDirectory() as td:
        png = os.path.join(td, 'tex.png')
        Image.fromarray(rgba, 'RGBA').save(png)
        r = subprocess.run([tc, '-nologo', '-y', '-f', 'BC3_UNORM', '-sepalpha', '-o', td, png], capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
        dds = open(os.path.join(td, 'tex.dds'), 'rb').read()
    for mod in MODS:
        p = os.path.join(modlist, 'mods', mod, *dst_rel.split(BS))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(dds)
    return len(dds)


# ---- block surgery ----------------------------------------------------------------------------------------------

def set_alpha_flags(n, k, flags):
    b = n.blocks[k]
    struct.pack_into('<H', b, len(b) - 3, flags)


def set_shader(n, k, src=None, f1_on=0, f1_off=0, base=None, scale=None):
    b = n.blocks[k]
    f = t3.effect_shader(b)
    f1 = struct.unpack_from('<I', b, f['flags1'])[0]
    struct.pack_into('<I', b, f['flags1'], (f1 | f1_on) & ~f1_off)
    if base is not None:
        struct.pack_into('<4f', b, f['base'], *base)
    if scale is not None:
        struct.pack_into('<f', b, f['base'] + 16, scale)
    if src is not None:
        n.blocks[k] = t3.set_string(b, f['src_at'], src)


def mesh_emitter(n, k, psys, shape, speed, speedvar, decl, declvar, radius, radiusvar, life, lifevar):
    """Rewrite emitter block `k` of particle system `psys` as a NiPSysMeshEmitter from `shape`'s surface, straight up."""
    old = n.blocks[k]
    name_idx, order = struct.unpack_from('<iI', old, 0)
    assert struct.unpack_from('<i', old, 8)[0] == psys, (k, psys)
    head = struct.pack('<iIiB', name_idx, order, psys, 1)
    em = struct.pack('<6f4f4f', speed, speedvar, decl, declvar, 0.0, 0.0, 1, 1, 1, 1, radius, radiusvar, life, lifevar)
    tail = struct.pack('<Ii', 1, shape) + struct.pack('<II3f', VEL_NORMALS, EMIT_FACE_SURFACE, 0.0, 0.0, 1.0)
    n.blocks[k] = bytearray(head + em + tail)
    n.type_idx[k] = n.types.index('NiPSysMeshEmitter')
    assert len(n.blocks[k]) == 97


def set_colors(n, k, c1, c2, c3, fade_in=None, fade_out=None):
    """BSPSysSimpleColorModifier: fade in/out, colour 1/2/3 ends, then three RGBA."""
    b = n.blocks[k]
    o = nifse.MOD_BASE
    if fade_in is not None:
        struct.pack_into('<2f', b, o, fade_in, fade_out)
    struct.pack_into('<12f', b, o + 24, *c1, *c2, *c3)


def set_emitter_time(n, k, stop):
    """NiPSysEmitterCtlr `k`: stop time, and its bool keys' last time."""
    b = n.blocks[k]
    struct.pack_into('<f', b, 18, stop)
    vis = struct.unpack_from('<i', b, 34)[0]                      # the visibility (bool) interpolator (after the modifier name)
    assert n.btype(vis) == 'NiBoolInterpolator', n.btype(vis)
    data = struct.unpack_from('<i', n.blocks[vis], 1)[0]
    db = n.blocks[data]
    assert n.btype(data) == 'NiBoolData'
    nk = struct.unpack_from('<I', db, 0)[0]
    struct.pack_into('<f', db, 8 + 5 * (nk - 1), stop)


def set_birth_rate(n, ctlr, rate):
    interp = struct.unpack_from('<i', n.blocks[ctlr], 26)[0]
    assert n.btype(interp) == 'NiFloatInterpolator'
    struct.pack_into('<f', n.blocks[interp], 0, rate)


def set_subtex(n, k, start, start_fudge, end, count, count_fudge=0.0):
    struct.pack_into('<7f', n.blocks[k], nifse.MOD_BASE, start, start_fudge, end, 0.0, 0.0, count, count_fudge)


def set_subtex_offsets(n, k, cols, rows):
    """NiPSysData `k`: its sub-texture offset list becomes the cols x rows grid (u0, u1, v0, v1 each)."""
    b = n.blocks[k]
    at = 47
    old = struct.unpack_from('<I', b, at)[0]
    tail = bytes(b[at + 4 + 16 * old:])
    assert len(tail) == 19, len(tail)
    offs = b''
    for j in range(rows):
        for i in range(cols):
            offs += struct.pack('<4f', i / cols, (i + 1) / cols, j / rows, (j + 1) / rows)
    n.blocks[k] = bytearray(bytes(b[:at]) + struct.pack('<I', cols * rows) + offs + tail)


def particle_data(P, N, T):
    """A BSTriShape's CPU-side copy of its geometry for NiPSysMeshEmitter: `Particle Data Size` (in 16-bit words),
    then positions and normals as half floats and the triangles. Without it the emitter reads a null triangle list
    (crash at SkyrimSE.exe+0FB39D3, the first test; the pack's own emitter shape pStripEmitter03:0 carries 480 bytes
    = 32 x 6 + 32 x 6 + 16 x 6 under a size field of 240)."""
    body = np.asarray(P, '<f2').tobytes() + np.asarray(N, '<f2').tobytes() + np.asarray(T, '<u2').tobytes()
    assert len(body) % 2 == 0
    return struct.pack('<I', len(body) // 2) + body


def build(modlist, log):
    n = nifse.Nif(open(SRC_MESH, 'rb').read())
    assert nifse.Nif(open(SRC_MESH, 'rb').read()).tobytes() == open(SRC_MESH, 'rb').read()
    rng = np.random.default_rng(SEED)
    lines = polylines(rng)
    assert len(lines) >= 9, len(lines)
    old = t3.world_transforms(n)
    desc = struct.unpack_from('<Q', n.blocks[CORE], nifse.av_fields(n.blocks[CORE])['end'] + 28)[0]
    av_flags = struct.unpack_from('<I', n.blocks[CORE], nifse.av_fields(n.blocks[CORE])['flags'])[0]
    ident = (np.zeros(3), np.eye(3), 1.0)
    for k, mult, across, z, rep, name in ((CORE, 1.0, 2, GROUND_Z + 1.5, 150.0, 'ZenFissureCore'),
                                         (GLOW, 0.0, 3, GROUND_Z, 90.0, 'ZenFissureFire')):
        if k == GLOW:
            P, UV, C, T, N, tan, bit = fence(lines, z, FIRE_HEIGHT, FIRE_BELOW, rep)
        else:
            P, UV, C, T, N, tan, bit = ribbon(lines, mult, across, z, rep)
        sh, al = t3.shape_refs(n.blocks[k])
        shape = nifse.write_trishape(n.add_string(name), av_flags, ident, desc, P, UV, N, tan, bit, C, T, sh, al)
        n.blocks[k] = bytearray(shape)
        if k == CORE:
            # the emitter mesh: a hidden twin of the core carrying the CPU-side particle data, as the pack's own
            # pStripEmitter03:0 (av flags 0x8000F, no shader): the first build emitted from the drawn core and the
            # particles came out at the origin only
            emit = nifse.write_trishape(n.add_string('ZenFissureEmitter'), 0x8000F, ident, desc, P, UV, N, tan, bit, C, T, -1, -1)
            EMIT = n.add_block('BSTriShape', emit[:-4] + particle_data(P, N, T))
        log(f'{name}: {len(P)} vertices, {len(T)} triangles, {len(lines)} fissures, x {P[:, 0].min():.0f}..{P[:, 0].max():.0f} y {P[:, 1].min():.0f}..{P[:, 1].max():.0f}')
    # core: normal blend, our texture, vertex alpha, no palette, drawn 1.6x bright so the melt blooms
    set_shader(n, CORE + 1, src=CORE_TEX, f1_on=F1_VERTEX_ALPHA, f1_off=F1_PAL_COLOR | F1_PAL_ALPHA, base=(1, 1, 1, 1), scale=2.2)
    set_alpha_flags(n, CORE + 5, ALPHA_NORMAL)
    t3.set_float_keys(n, CORE + 2, [(0.0, 0.0), (0.12, 1.0), (LIFE - 1.6, 1.0), (LIFE - 0.1, 0.0)])
    # glow: additive crack tile in dark orange, vertex alpha on the spine
    # the standing fire: the flame column, additive, double-sided, scrolling upward for the whole life
    set_shader(n, GLOW + 1, src=FIRE_TEX, f1_on=F1_VERTEX_ALPHA, f1_off=F1_PAL_COLOR | F1_PAL_ALPHA, base=(1.0, 0.75, 0.35, 1.0), scale=1.6)
    set_alpha_flags(n, GLOW + 5, ALPHA_ADDITIVE)
    t3.set_float_keys(n, GLOW + 2, [(0.0, 0.0), (0.1, 1.0), (LIFE - 1.4, 1.0), (LIFE - 0.3, 0.0)])
    add_float_controller(n, GLOW + 1, 8, [(0.0, 0.0), (LIFE, -3.0)])            # V offset: the flames climb
    fb = n.blocks[GLOW + 1]
    f2o = t3.effect_shader(fb)['flags2']
    struct.pack_into('<I', fb, f2o, struct.unpack_from('<I', fb, f2o)[0] | 0x10)                    # double-sided
    # UV offsets / scales of both shaders: none (the pack scrolled the fire tile)
    for k in (CORE + 1, GLOW + 1):
        f = t3.effect_shader(n.blocks[k])
        struct.pack_into('<4f', n.blocks[k], f['flags1'] + 8, 0.0, 0.0, 1.0, 1.0)
    # particles: flames, embers, smoke from the core ribbon's surface
    mesh_emitter(n, EMITTER[VAPOR], VAPOR, EMIT, 70.0, 30.0, 0.0, 0.3, 26.0, 14.0, 0.6, 0.25)
    set_shader(n, SHADER[VAPOR], src=FLAME_ANIM_TEX, f1_off=F1_PAL_COLOR | F1_PAL_ALPHA, base=(1.0, 0.7, 0.3, 1.0))
    set_colors(n, COLOR_MOD[VAPOR], (1.0, 0.55, 0.15, 0.0), (1.0, 0.62, 0.22, 1.0), (0.6, 0.15, 0.02, 0.0), 0.2, 0.4)
    set_subtex(n, SUBTEX[VAPOR], 0.0, 40.0, 63.0, 24.0)
    set_subtex_offsets(n, PSYS_DATA[VAPOR], 8, 8)
    set_alpha_flags(n, SHADER[VAPOR] + 4, ALPHA_ADDITIVE)
    n.blocks[VAPOR] = nifse.set_transform(n.blocks[VAPOR], np.zeros(3), np.eye(3), 1.0)
    mesh_emitter(n, EMITTER[SPARKS], SPARKS, EMIT, 55.0, 40.0, 0.0, 0.7, 2.5, 2.0, 1.1, 0.6)
    set_shader(n, SHADER[SPARKS], f1_off=F1_PAL_COLOR | F1_PAL_ALPHA, base=(1.0, 0.5, 0.12, 1.0))
    set_colors(n, COLOR_MOD[SPARKS], (1.0, 0.6, 0.2, 0.0), (1.0, 0.45, 0.1, 1.0), (0.5, 0.1, 0.02, 0.0))
    mesh_emitter(n, EMITTER[DARK], DARK, EMIT, 26.0, 14.0, 0.0, 0.5, 12.0, 10.0, 2.4, 0.8)
    set_shader(n, SHADER[DARK], src=SMOKE_TEX, f1_off=F1_PAL_COLOR | F1_PAL_ALPHA, base=(1.0, 1.0, 1.0, 1.0))
    set_colors(n, COLOR_MOD[DARK], (0.30, 0.26, 0.24, 0.0), (0.32, 0.28, 0.26, 0.5), (0.36, 0.33, 0.31, 0.0), 0.25, 0.5)
    set_subtex(n, SUBTEX[DARK], 0.0, 15.0, 15.0, 1.0)
    set_alpha_flags(n, SHADER[DARK] + 4, ALPHA_NORMAL)
    nifse_scale = nifse.set_scale_values(n.blocks[SCALE_MOD[DARK]], [0.5, 1.7])
    n.blocks[SCALE_MOD[DARK]] = nifse_scale
    # the slam flash, orange, short
    set_colors(n, COLOR_MOD[DEMI], (1.0, 0.5, 0.1, 0.0), (1.0, 0.55, 0.15, 1.0), (0.7, 0.2, 0.03, 0.0))
    set_shader(n, SHADER[DEMI], f1_off=F1_PAL_COLOR | F1_PAL_ALPHA, base=(1.0, 0.5, 0.12, 1.0))
    n.blocks[DEMI] = nifse.set_transform(n.blocks[DEMI], np.array([0.0, 30.0, GROUND_Z + 20.0]), np.eye(3), 1.0)
    for psys, stop in ((VAPOR, LIFE - 0.9), (SPARKS, LIFE - 0.8), (DARK, LIFE - 0.6), (DEMI, 0.35)):
        set_emitter_time(n, EMITTER_CTLR[psys], stop)
    for psys, rate in ((VAPOR, 300.0), (SPARKS, 60.0), (DARK, 90.0)):
        set_birth_rate(n, EMITTER_CTLR[psys], rate)
    for psys in (VAPOR, SPARKS, DARK):                        # world space, as the pack's own mesh-emitted strips
        pb = n.blocks[psys]
        pb[nifse.av_fields(pb)['end'] + 48] = 1
    # the light hangs over the slam point
    n.blocks[ATTACH_LIGHT] = nifse.set_transform(n.blocks[ATTACH_LIGHT], np.array([0.0, 350.0, GROUND_Z + 80.0]), np.eye(3), 1.0)
    # what is drawn: the ribbons, then the particles, then the light node; everything else detached
    n.blocks[ORDERED] = nifse.set_children(n.blocks[ORDERED], [EMIT, CORE, GLOW, DARK, VAPOR, SPARKS, DEMI, ATTACH_LIGHT])
    for k in (DEMI, VAPOR, SPARKS, DARK):
        em, _, _, _ = importlib.import_module('04-preview-rage').emitter(n, k)
        assert em['kind'] == ('NiPSysCylinderEmitter' if k == DEMI else 'NiPSysMeshEmitter'), (k, em['kind'])
    drawn = [k for k in t3.world_transforms(n) if n.btype(k) in t3.DRAWN]      # reachable from the root
    assert sorted(drawn) == sorted([EMIT, CORE, GLOW, DARK, VAPOR, SPARKS, DEMI]), sorted(drawn)
    data = n.tobytes()
    assert nifse.Nif(data).tobytes() == data
    for mod in MODS:
        p = os.path.join(modlist, 'mods', mod, *MESH_REL.split(BS))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(data)
    log(f'mesh {len(data)} bytes -> {MESH_REL} in {", ".join(MODS)}')
    size = write_dds(fissure_texture(), CORE_TEX, modlist)
    log(f'texture {size} bytes -> {CORE_TEX}')
    size = write_dds(glow_texture(), GLOW_TEX, modlist)
    log(f'texture {size} bytes -> {GLOW_TEX}')
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--modlist', default=json.load(open(os.path.join(REPO, '.claude', 'config', 'tools.json'), encoding='utf-8-sig')).get('modlistRoot', 'E:/Zenderal'))
    ap.add_argument('--preview', help='write a top-down PNG of the fissure layout here')
    a = ap.parse_args()
    lines = build(a.modlist, print)
    if a.preview:
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (900, 900), (28, 24, 22))
        d = ImageDraw.Draw(im)
        tex = fissure_texture()
        for pts, widths in lines:
            for i in range(len(pts) - 1):
                w = max(1, int(widths[i]))
                d.line([(450 + pts[i][0], 800 - pts[i][1]), (450 + pts[i + 1][0], 800 - pts[i + 1][1])], fill=(20, 8, 4), width=w + 6)
            for i in range(len(pts) - 1):
                w = max(1, int(widths[i] * 0.45))
                d.line([(450 + pts[i][0], 800 - pts[i][1]), (450 + pts[i + 1][0], 800 - pts[i + 1][1])], fill=(235, 95, 20), width=w)
        im.paste(Image.fromarray(tex, 'RGBA').resize((64, 256)), (820, 20))
        im.save(a.preview)
        print('preview', a.preview)


if __name__ == '__main__':
    main()
