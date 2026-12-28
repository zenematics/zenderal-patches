"""The Unsent's ritual sigil (curator 2026-12-05: "the pentagram needs to be reworked maybe it should be Purple and
have purple flames / glow instead of just a decal on the floor"): a violet pentagram that glows on the ground,
violet flames burning on its double ring, over a scorched circle. Second round the same night (curator's screenshot:
"the pentagrams don't sit well on the ground texture / mesh"): the glow is a decal now, which the engine paints onto
the ground that is really there; the mesh keeps only the flames, moved from the star's lines to the ring (a ring
needs no alignment with the decal's star). Written into the Necromancers MO2 mod (not committed; rerun after a
Patch Collection or mod-folder rebuild, after 05).

  * meshes\\Zenderal\\Necromancers\\RitualSigil.nif (MSTT ZNC_RitualSigil 0xE8B, build_ritual.py): Enderal's own
    fire volume (bfxfirevol01_rhalata.nif, MSTT _00E_BFXFireVol01_Rhalata 02E41C) with
      - its emitter mesh (EmitGeo, hidden) rebuilt as a band of RING_SEGS equal rectangles round the double ring
        (equal triangles: a mesh emitter picks a face, then a point on it), so both its particle systems burn there;
      - its palettes swapped for FS's violet ones: GradVioletFlame on the flames, GradVioletBright on the dark
        columns behind them; flames small and many (FLAMES / COLUMNS), soft depth cut (the flames burn on the ground,
        and the template's soft fade at 40 units would have hidden them);
      - gravity world-aligned: the ref is tilted to the ground, the flames still rise straight up;
      - the puddle, the vapour, the 1800-unit glow plane and the editor marker off the tree (the first round's glow
        quad is gone too).
  * textures\\Zenderal\\Necromancers\\RitualSigil.dds / _g.dds: the glowing pentagram decal (ZNC_RitualGlyph*
    0xE0A-0xE0D): 05's geometry (rings, the star on its circle, the small circles at its points, the eight glyphs)
    drawn clean, with a halo; the glow map carries its violet (a decal has no emissive colour of its own).
  * textures\\Zenderal\\Necromancers\\RitualScorch.dds: the scorch decal under it (ZNC_RitualDecal* 0xE80-0xE83), a
    round burn with the pentagram's lines left unburnt, so neither decal hides the other whichever draws last,
    and a broken rite (the glyph disabled) leaves the pentagram as pale lines in the soot.

Usage:  python -I 11-build-ritual-sigil.py [--preview <dir>] [--no-deploy]
"""
import importlib.util
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'src', 'StingAndRise', 'tools'))
import nifse  # noqa: E402


def load05():
    spec = importlib.util.spec_from_file_location('ritual05', os.path.join(HERE, '05-build-ritual-assets.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R05 = load05()
DEPLOY = R05.DEPLOY
TEMPLATE = ('E - Meshes.bsa', 'meshes\\enderal\\forgottenstories\\effects\\bfxfirevol01_rhalata.nif')
MESH = 'Zenderal\\Necromancers\\RitualSigil.nif'          # = build_ritual.SIGIL_MODEL
TEX = {'d': 'textures\\Zenderal\\Necromancers\\RitualSigil.dds',
       'g': 'textures\\Zenderal\\Necromancers\\RitualSigil_g.dds',
       'n': R05.TEX['n']}                                   # 05's flat normal
SCORCH = 'textures\\Zenderal\\Necromancers\\RitualScorch.dds'   # = build_ritual.DECAL_TEX[0]
PALETTE = 'textures\\Enderal\\ForgottenStories\\effects\\gradients\\'
PALETTE_FLAME = PALETTE + 'GradVioletFlame.dds'            # (74, 32, 90) -> (148, 49, 165) -> (222, 113, 197) -> white
PALETTE_DARK = PALETTE + 'GradVioletBright.dds'            # black -> (99, 57, 123)
GLOW_EDGE = np.array([0.48, 0.08, 0.92])                   # the glow map's violet: the halo
GLOW_CORE = np.array([0.72, 0.36, 1.0])                    # and the lines' core (a decal glows at most 1.0)
R_IN, R_OUT2, R_OUT = 100.0, 127.0, 136.0                  # 05's paint(): the star's circle, the double ring
RING_R = (R_OUT2 + R_OUT) / 2.0                            # the flames' band: over both rings
STRIP_HALF = (R_OUT - R_OUT2) / 2.0
RING_SEGS = 48                                             # rectangles round it (chord 17.2 units)
STRIP_LIFT = 0.5
TIP_R = 7.0
HALO = 5.0                                                 # units: the glow's soft edge round each line
# the two particle systems (template name -> look). radius: a flame's half-size; birth: a second; cap: alive at once
FLAMES = dict(name='PCloudFire02', palette_was='Gradtempleflame.dds', palette=PALETTE_FLAME, radius=9.0,
              radiusvar=3.0, speed=16.0, speedvar=8.0, life=0.9, lifevar=0.3, birth=140.0, cap=170, gravity=45.0,
              soft=8.0, base=(1.0, 1.0, 1.0, 1.0))
COLUMNS = dict(name='PCloudFire', palette_was='Gradtemplecloak.dds', palette=PALETTE_DARK, radius=18.0,
               radiusvar=6.0, speed=10.0, speedvar=5.0, life=1.6, lifevar=0.0, birth=24.0, cap=60, gravity=None,
               soft=14.0, base=None)
DROP = ('Puddle', 'WispsGround02', 'Plane01', 'EditorMarker')   # off the tree (the blocks stay, unreferenced)
MB = nifse.MOD_BASE


# ---- the painting ----------------------------------------------------------------------------------------

def soft(d, half, aa):
    return np.clip((half - d) / aa + 0.5, 0.0, 1.0)


def star_points(r):
    """The star's points in mesh units, matching 05's painting: image (c + r cos a, c + r sin a), a = 90 + 72k,
    is mesh (r cos a, -r sin a) (the quad's UV: u along +x, v along -y)."""
    return [(r * math.cos(math.radians(90 + 72 * k)), -r * math.sin(math.radians(90 + 72 * k))) for k in range(5)]


def paint_sigil(glyphs):
    """(diffuse RGBA, glow RGB) at SIZE: 05's lines without the hand's wobble, a bright core and a soft halo."""
    size = R05.SIZE
    n = size * R05.SS
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c = n / 2.0
    px = n / 2.0 / R05.PENTA_HALF
    aa = 1.2 * R05.SS
    dx, dy = xx - c, yy - c
    rad = np.sqrt(dx * dx + dy * dy)
    core = np.zeros((n, n), np.float32)
    for r, w in ((R_OUT, 3.0), (R_OUT2, 1.6), (R_IN, 2.6)):
        core = np.maximum(core, soft(np.abs(rad - r * px), w * px / 2, aa))
    pts = [(c + R_IN * px * math.cos(math.radians(90 + 72 * k)), c + R_IN * px * math.sin(math.radians(90 + 72 * k)))
           for k in range(5)]
    for k in range(5):
        (ax, ay), (bx, by) = pts[k], pts[(k + 2) % 5]
        vx, vy = bx - ax, by - ay
        t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        d = np.sqrt((xx - ax - t * vx) ** 2 + (yy - ay - t * vy) ** 2)
        core = np.maximum(core, soft(d, 3.0 * px / 2, aa))
    for ax, ay in pts:
        d = np.sqrt((xx - ax) ** 2 + (yy - ay) ** 2)
        core = np.maximum(core, soft(np.abs(d - TIP_R * px), 1.6 * px / 2, aa))
    band = (R_OUT2 + R_IN) / 2.0 * px
    gh = (R_OUT2 - R_IN) * px * 0.74
    for k, g in enumerate(glyphs):                       # 05's placement exactly
        ys_, xs_ = np.nonzero(g > 0.05)
        g = g[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1]
        sc = gh / max(g.shape)
        im = Image.fromarray((g * 255).astype(np.uint8))
        im = im.resize((max(1, int(g.shape[1] * sc)), max(1, int(g.shape[0] * sc))), Image.LANCZOS)
        ang = 90 + 45 * k + 22.5
        im = im.rotate(-(ang - 90) + 180, resample=Image.BICUBIC, expand=True)
        x0 = int(round(c + band * math.cos(math.radians(ang)) - im.width / 2))
        y0 = int(round(c + band * math.sin(math.radians(ang)) - im.height / 2))
        arr = np.asarray(im).astype(np.float32) / 255.0
        core[y0:y0 + arr.shape[0], x0:x0 + arr.shape[1]] = np.maximum(core[y0:y0 + arr.shape[0], x0:x0 + arr.shape[1]], arr)
    halo_img = Image.fromarray((core * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(HALO * px / 2))
    halo = np.asarray(halo_img).astype(np.float32) / 255.0
    halo = np.clip(halo / max(1e-6, float(np.percentile(halo[core > 0.9], 50))), 0, 1)
    inside = (rad < n / 2 - 2).astype(np.float32)
    alpha = np.clip(core + 0.6 * halo * (1 - core), 0, 1) * inside
    dark, light = np.array([0.30, 0.07, 0.48]), np.array([0.86, 0.66, 1.0])
    rgb = dark + (light - dark) * core[..., None]
    glow = np.clip(core + 0.45 * halo * (1 - core), 0, 1) * inside
    colour = GLOW_EDGE + (GLOW_CORE - GLOW_EDGE) * core[..., None]
    return np.dstack([rgb, alpha[..., None]]), glow[..., None] * colour


def paint_scorch(lines):
    """A round scorch mark, the decal's full width: ash at the rim's fire, burnt ground inside, a ragged edge; the
    pentagram's lines (the glyph's alpha, `lines`) left unburnt."""
    size = R05.SIZE
    rng = np.random.default_rng(R05.SEED + 1)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = size / 2.0
    px = size / 2.0 / R05.PENTA_HALF
    rad = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / px          # units
    ang = np.arctan2(yy - c, xx - c)
    edge = 141.0 + 3.5 * np.sin(5 * ang + 0.7) + 2.5 * np.sin(11 * ang + 2.1) + 6.0 * (R05.noise(rng, size, 24) - 0.5)
    rim = np.exp(-((rad - (R_IN + R_OUT) / 2) / 26.0) ** 2)
    alpha = np.clip((edge - rad) / 14.0, 0, 1) * (0.42 + 0.33 * rim) * (0.75 + 0.5 * R05.noise(rng, size, 64))
    grain = R05.noise(rng, size, 180)
    rgb = np.stack([0.05 + 0.04 * grain, 0.035 + 0.03 * grain, 0.06 + 0.05 * grain], -1)
    rgb = rgb + np.array([0.05, 0.0, 0.08]) * rim[..., None]    # a violet cast where the fire burns
    if lines.shape != (size, size):                              # the glyph is painted supersampled
        lines = np.asarray(Image.fromarray((lines * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS))
        lines = lines.astype(np.float32) / 255.0
    alpha = np.clip(alpha, 0, 0.85) * (1.0 - 0.9 * lines)
    return np.dstack([np.clip(rgb, 0, 1), alpha[..., None]])


def save_png(arr, path, size):
    img = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA' if arr.shape[-1] == 4 else 'RGB')
    if img.size != (size, size):
        img = img.resize((size, size), Image.LANCZOS)
    img.save(path)
    return path


# ---- the mesh --------------------------------------------------------------------------------------------

def name_of(nif, k):
    return nif.string(struct.unpack_from('<i', nif.blocks[k], 0)[0])


NAMED = ('NiNode', 'BSFadeNode', 'BSOrderedNode', 'NiBillboardNode', 'BSTriShape', 'NiParticleSystem', 'BSXFlags')


def named(nif, name, typename=None):
    """The one block of a named type (NiObjectNET: the name comes first) called `name`."""
    hits = [k for k in range(len(nif.blocks)) if nif.btype(k) in NAMED
            and (typename is None or nif.btype(k) == typename) and name_of(nif, k) == name]
    assert len(hits) == 1, (name, typename, hits)
    return hits[0]


def effect_fields(b):
    """BSEffectShaderProperty (SE): offsets of the fields this tool changes; asserts the whole layout."""
    o = 8 + 4 * struct.unpack_from('<I', b, 4)[0] + 4
    flags_at = o
    o += 8 + 16
    L = struct.unpack_from('<I', b, o)[0]
    src = bytes(b[o + 4:o + 4 + L]).decode('latin1')
    o += 4 + L + 4 + 16
    base_at = o
    o += 16 + 8
    grey_at = o
    L = struct.unpack_from('<I', b, o)[0]
    grey = bytes(b[o + 4:o + 4 + L]).decode('latin1')
    assert o + 4 + L == len(b), 'BSEffectShaderProperty layout'
    return dict(flags_at=flags_at, src=src, base_at=base_at, soft_at=base_at + 20, grey_at=grey_at, grey=grey)


def set_effect(b, palette, soft_depth, base):
    f = effect_fields(b)
    b = bytearray(b)
    struct.pack_into('<f', b, f['soft_at'], soft_depth)
    if base is not None:
        struct.pack_into('<4f', b, f['base_at'], *base)
    e = palette.encode('latin1')
    return b[:f['grey_at']] + struct.pack('<I', len(e)) + e


def set_mesh_emitter(b, fx):
    b = bytearray(b)
    v = list(struct.unpack_from('<6f4f4f', b, MB))
    v[0], v[1] = fx['speed'], fx['speedvar']
    v[10], v[11], v[12], v[13] = fx['radius'], fx['radiusvar'], fx['life'], fx['lifevar']
    struct.pack_into('<6f4f4f', b, MB, *v)
    return b


def emitter_mesh(head):
    """The EmitGeo shape: the template's NiAVObject head (name, its two NiOptimizeKeep extra data, flags) at the
    origin, then RING_SEGS equal rectangles round the double ring (each on its chord, 2 x STRIP_HALF wide), with SE
    particle data (half-float positions, half-float normals, u16 triangles; its size field counts those 16-bit
    values)."""
    pos, tris = [], []
    for k in range(RING_SEGS):
        a = RING_R * np.array([math.cos(2 * math.pi * k / RING_SEGS), math.sin(2 * math.pi * k / RING_SEGS)])
        b = RING_R * np.array([math.cos(2 * math.pi * (k + 1) / RING_SEGS), math.sin(2 * math.pi * (k + 1) / RING_SEGS)])
        d = (b - a) / np.linalg.norm(b - a)
        p = np.array([-d[1], d[0]])
        v = len(pos)
        pos += [(*(a + p * STRIP_HALF), STRIP_LIFT), (*(a - p * STRIP_HALF), STRIP_LIFT),
                (*(b + p * STRIP_HALF), STRIP_LIFT), (*(b - p * STRIP_HALF), STRIP_LIFT)]
        tris += [(v, v + 1, v + 3), (v, v + 3, v + 2)]
    pos = np.array(pos)
    n = len(pos)
    area = [0.5 * abs(np.cross(pos[t[1]] - pos[t[0]], pos[t[2]] - pos[t[0]])[2]) for t in tris]
    assert max(area) - min(area) < 1e-6, 'unequal strip triangles: the flames would bunch'
    rad = np.hypot(pos[:, 0], pos[:, 1])
    assert rad.min() > R_OUT2 - 1 and rad.max() < R_OUT + 1, (rad.min(), rad.max())
    desc = 0x0001B00000650407                           # the template's EmitGeo layout (vertex, UV, normal, tangent)
    normal = np.tile([0.0, 0.0, 1.0], (n, 1))
    tangent = np.tile([1.0, 0.0, 0.0], (n, 1))
    bitan = np.tile([0.0, 1.0, 0.0], (n, 1))
    body = nifse.write_trishape(0, 0, (np.zeros(3), np.eye(3), 1.0), desc, pos, np.zeros((n, 2)), normal, tangent,
                                bitan, None, tris, -1, -1)
    assert body[-4:] == b'\0\0\0\0'
    particle = struct.pack('<I', n * 6 + len(tris) * 3) + pos.astype('<f2').tobytes() + \
        normal.astype('<f2').tobytes() + np.asarray(tris, '<u2').tobytes()
    head = nifse.set_transform(head, np.zeros(3), np.eye(3), 1.0)
    out = bytes(head) + body[72:-4] + particle
    # read it back: the counts, the data size and the particle block's own size
    o = len(head) + 16 + 12
    assert struct.unpack_from('<Q', out, o)[0] == desc
    ntri, nv, dsize = struct.unpack_from('<HHI', out, o + 8)
    assert (ntri, nv) == (len(tris), n) and dsize == n * 28 + ntri * 6
    p = o + 16 + dsize
    assert struct.unpack_from('<I', out, p)[0] == nv * 6 + ntri * 3 and p + 4 + nv * 12 + ntri * 6 == len(out)
    return out, n, len(tris)


def build_sigil(template):
    nif = nifse.Nif(template)
    root = nif.roots[0]
    assert nif.btype(root) == 'BSFadeNode' and name_of(nif, root) == 'BFXFireVol01'
    nif.strings[struct.unpack_from('<i', nif.blocks[root], 0)[0]] = b'ZNC_RitualSigil'
    bsx = named(nif, 'BSX', 'BSXFlags')
    assert struct.unpack_from('<I', nif.blocks[bsx], 4)[0] == 0x21
    struct.pack_into('<I', nif.blocks[bsx], 4, 0x1)     # animated; the editor marker is gone
    ordered = named(nif, 'OrderedRenderingNode', 'BSOrderedNode')
    emit = named(nif, 'EmitGeo:0', 'BSTriShape')
    gravity_node = named(nif, 'Gravity07', 'NiNode')
    drop = {named(nif, d) for d in DROP}
    # the systems
    report = []
    for fx in (COLUMNS, FLAMES):
        ps = named(nif, fx['name'], 'NiParticleSystem')
        f = nifse.particle_system_fields(nif.blocks[ps])
        assert f['world'] == 1
        sh = effect_fields(nif.blocks[f['shader']])
        assert sh['grey'].lower().endswith(fx['palette_was'].lower()), sh['grey']
        nif.blocks[f['shader']] = set_effect(nif.blocks[f['shader']], fx['palette'], fx['soft'], fx['base'])
        data = nif.blocks[f['data']]
        assert struct.unpack_from('<i', data, 0)[0] == 0 and 0 < struct.unpack_from('<H', data, 4)[0] < fx['cap']
        struct.pack_into('<H', data, 4, fx['cap'])
        mods = {}
        for m in f['mods']:
            mods.setdefault(nif.btype(m), []).append(m)
        (em,) = mods['NiPSysMeshEmitter']
        o = MB + 14 * 4
        assert struct.unpack_from('<Ii', nif.blocks[em], o) == (1, emit), 'the system no longer emits from EmitGeo'
        assert struct.unpack_from('<2I', nif.blocks[em], o + 8) == (0, 3), 'velocity along normals, from faces'
        nif.blocks[em] = set_mesh_emitter(nif.blocks[em], fx)
        (sp,) = mods['NiPSysSpawnModifier']
        nif.blocks[sp] = nifse.set_spawn_life(nif.blocks[sp], fx['life'], fx['lifevar'])
        (age,) = mods['NiPSysAgeDeathModifier']
        assert nif.blocks[age][MB] == 0, 'spawn on death'
        if fx['gravity'] is not None:
            (gr,) = mods['NiPSysGravityModifier']
            b = nif.blocks[gr]
            assert len(b) == 50 and struct.unpack_from('<i', b, MB)[0] == gravity_node
            struct.pack_into('<3f', b, MB + 4, 0.0, 0.0, 1.0)
            struct.pack_into('<f', b, MB + 20, fx['gravity'])
            b[MB + 36] = 1                                  # world aligned: up, however the ref is tilted
        else:
            assert 'NiPSysGravityModifier' not in mods
        ctl = struct.unpack_from('<i', nif.blocks[ps], 8)[0]
        assert nif.btype(ctl) == 'NiPSysEmitterCtlr'
        interp = struct.unpack_from('<i', nif.blocks[ctl], 26)[0]
        assert nif.btype(interp) == 'NiFloatInterpolator' and struct.unpack_from('<i', nif.blocks[interp], 4)[0] == -1
        struct.pack_into('<f', nif.blocks[interp], 0, fx['birth'])
        # the system's node at the origin (it sat 700 units off: the LOD fade measures from it)
        parent = [k for k in nif.find('NiNode') if fx['name'] in (name_of(nif, k) or '') and
                  ps in nifse.node_children(nif.blocks[k])[1]]
        assert len(parent) == 1, parent
        nif.blocks[parent[0]] = nifse.set_transform(nif.blocks[parent[0]], np.zeros(3), np.eye(3), 1.0)
        report.append(f"{fx['name']}: {fx['birth']:g}/s x {fx['life']:g} s, radius {fx['radius']:g}, cap {fx['cap']}, "
                      f"{os.path.basename(fx['palette'])}")
    nif.blocks[gravity_node] = nifse.set_transform(nif.blocks[gravity_node], np.zeros(3), np.eye(3), 1.0)
    head = nif.blocks[emit][:nifse.av_fields(nif.blocks[emit])['end']]
    nif.blocks[emit], nv, nt = emitter_mesh(head)
    assert struct.unpack_from('<I', nif.blocks[emit], nifse.av_fields(nif.blocks[emit])['flags'])[0] & 1, \
        'EmitGeo must stay hidden (a decal would paint onto a visible one)'
    _, kids = nifse.node_children(nif.blocks[ordered])
    keep = [k for k in kids if k not in drop]
    assert len(keep) == 2, keep
    systems = [named(nif, n + '-Emitter', 'NiNode') for n in (COLUMNS['name'], FLAMES['name'])]
    assert sorted(keep) == sorted(systems), (keep, systems)
    nif.blocks[ordered] = nifse.set_children(nif.blocks[ordered], systems)
    _, kids = nifse.node_children(nif.blocks[root])
    nif.blocks[root] = nifse.set_children(nif.blocks[root], [k for k in kids if k not in drop])
    assert sorted(nifse.node_children(nif.blocks[root])[1]) == sorted([gravity_node, ordered, emit])
    out = nif.tobytes()
    back = nifse.Nif(out)
    assert back.tobytes() == out
    print('sigil mesh: emitter %d verts / %d triangles on the ring; ' % (nv, nt) + '; '.join(report))
    return out


# ---- main ------------------------------------------------------------------------------------------------

def to_dds(png, rel, fmt, tmp, deploy):
    out_dir = os.path.join(tmp, 'dds')
    os.makedirs(out_dir, exist_ok=True)
    r = subprocess.run([R05.TEXCONV, '-nologo', '-y', '-f', fmt, '-m', '0', '-o', out_dir, png], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    built = os.path.join(out_dir, os.path.splitext(os.path.basename(png))[0] + '.dds')
    if deploy:
        dst = os.path.join(DEPLOY, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(built, dst)
        return dst
    return built


def main():
    preview = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None
    deploy = '--no-deploy' not in sys.argv
    tmp = tempfile.mkdtemp(prefix='znc_sigil_')
    glyphs = R05.cut_glyphs(tmp)
    diffuse, glow = paint_sigil(glyphs)
    scorch = paint_scorch(diffuse[..., 3])
    d_png = save_png(diffuse, os.path.join(tmp, 'RitualSigil.png'), R05.SIZE)
    g_png = save_png(glow, os.path.join(tmp, 'RitualSigil_g.png'), R05.SIZE)
    s_png = save_png(scorch, os.path.join(tmp, 'RitualScorch.png'), R05.SIZE)
    if preview:
        os.makedirs(preview, exist_ok=True)
        ground = np.ones((R05.SIZE, R05.SIZE, 3), np.float32) * np.array([0.30, 0.29, 0.22])
        sc = np.asarray(Image.open(s_png)).astype(np.float32) / 255.0
        comp = ground * (1 - sc[..., 3:]) + sc[..., :3] * sc[..., 3:]
        d = np.asarray(Image.open(d_png)).astype(np.float32) / 255.0
        g = np.asarray(Image.open(g_png)).astype(np.float32)[..., :3] / 255.0
        lit = comp * (1 - d[..., 3:]) + (d[..., :3] * 0.3 + g) * d[..., 3:]       # dim night light + the glow
        Image.fromarray((np.clip(lit, 0, 1) * 255).astype(np.uint8)).save(os.path.join(preview, 'sigil_on_ground.png'))
        Image.fromarray((np.clip(comp, 0, 1) * 255).astype(np.uint8)).save(os.path.join(preview, 'scorch_on_ground.png'))
        print('previews ->', preview)
    written = [to_dds(d_png, TEX['d'], 'BC7_UNORM', tmp, deploy), to_dds(g_png, TEX['g'], 'BC1_UNORM', tmp, deploy),
               to_dds(s_png, SCORCH, 'BC7_UNORM', tmp, deploy)]
    template = R05.from_bsa(*TEMPLATE, os.path.join(tmp, 'template.nif'))
    out = build_sigil(open(template, 'rb').read())
    dst = os.path.join(DEPLOY, 'meshes', MESH) if deploy else os.path.join(tmp, 'RitualSigil.nif')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'wb') as fh:
        fh.write(out)
    written.append(dst)
    if preview:
        shutil.copyfile(dst, os.path.join(preview, 'RitualSigil.nif'))
    for w in written:
        print('wrote', w, os.path.getsize(w))


if __name__ == '__main__':
    main()
