r"""Landmine and Cryo Grenade meshes (Artificer, curator 2026-12-11), composed from Enderal's own Dwemer clutter
(Skyrim - Meshes0.bsa; nothing redistributed that the game does not ship):
  Landmine.nif    = DwePlate01 (the base, with its collision) + DweCog01 lying flat on it at 0.6 + DwarvenGyro at 0.42
                    standing in the middle ("mine Cog + Plate + small dwemer Gyro in the centre")
  CryoGrenade.nif = DwarvenGyro + a core of ice crystals ("grenade Dwemer gyro with a cold blue core"; until 2026-12-27
                    CenturionDynamoCore01's core with a blue emissive, but the game multiplies the emissive by the
                    diffuse, which is red there: "the Cryo grenade red core needs to change to an icey looking one").
                    The ice is generated here: a faceted chunk with crystals growing out of it (ice_core), flat shaded,
                    on our own tileable textures CryoIce.dds / _n / _g (ice_textures), a glow-map shader
Written into Patch Collection under meshes\Zenderal\Prophecy\ and textures\Zenderal\Prophecy\ (PGPatcher blocklist
*\zenderal\prophecy\*); not committed (generated). Run after a Dwemer mesh replacer changes nothing: the sources are
read from the stock BSA.   python 13-build-gadget-meshes.py [--out <mod root>]   (--out: a test build elsewhere)
"""
import os, re, struct, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SettingsApplier', 'tools', 'capture'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'StingAndRise', 'tools'))
import bsa, nifse  # noqa: E402
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location('sr_assets', os.path.join(HERE, '..', '..', 'StingAndRise', 'tools', '01-build-assets.py'))
sr = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(sr)   # write_texture, smoothstep

BSA = 'E:/Zenderal/Stock Game/Data/Skyrim - Meshes0.bsa'
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else r'E:/Zenderal/mods/Zenderal - Patch Collection'
OUT_DIRS = [OUT + '/meshes/Zenderal/Prophecy']
TEX_DIR = OUT + '/textures/Zenderal/Prophecy'
SRC = {'plate': r'clutter\dwemer\dweplate01.nif', 'cog': r'clutter\dwemer\dwecog01.nif',
       'gyro': r'clutter\dwemer\dwarvengyro.nif', 'core': r'clutter\dwemer\centuriondynamocore01.nif'}
COG_SCALE, GYRO_SCALE = 0.6, 0.42
# The ice core (game units; the gyro's own centre is the origin of the mesh)
ICE_SEED = 7
ICE_RADIUS = 4.7               # the chunk
ICE_REACH = (6.3, 7.6)         # how far the crystals reach from the centre; the gyro's rings start at ~8.5
ICE_CRYSTALS = 11
ICE_UV = 0.085                 # texture repeats per unit
ICE_EMIT, ICE_MULT = (0.70, 0.92, 1.0), 1.3


def load(tmp):
    pat = '^(' + '|'.join(re.escape('meshes\\' + p) for p in SRC.values()) + ')$'
    got = bsa.extract(BSA, '(?i)' + pat, tmp)
    assert len(got) == len(SRC), got
    return {k: nifse.Nif(open(os.path.join(tmp, p.split('\\')[-1]), 'rb').read()) for k, p in SRC.items()}   # bsa.extract writes basenames


def shapes(n):
    return {n.string(struct.unpack_from('<i', n.blocks[k], 0)[0]): k for k in n.find('BSTriShape')}


def add_shape(dst, src, k, scale, offset, name):
    """Copy BSTriShape k of src into dst under dst's root, at the source node's own transform scaled and shifted."""
    s = nifse.read_trishape(src.blocks[k])
    t, R, sc = nifse.transform(src.blocks[k])
    assert np.allclose(R, np.eye(3)) and sc == 1.0, (name, R, sc)
    shader = nifse.copy_lighting_shader(dst, src, s['shader'])
    av_flags = struct.unpack_from('<I', src.blocks[k], s['av']['flags'])[0]
    xf = (np.asarray(t) * scale + np.asarray(offset), np.eye(3), scale)
    blk = nifse.write_trishape(dst.add_string(name), av_flags, xf, s['desc'], s['pos'], s['uv'], s['normal'],
                               s['tangent'], s['bitangent'], s.get('color'), s['tris'], shader, -1)
    new = dst.add_block('BSTriShape', blk)
    root = dst.roots[0]
    _, kids = nifse.node_children(dst.blocks[root])
    dst.blocks[root] = nifse.set_children(dst.blocks[root], kids + [new])
    p = s['pos'] * scale + xf[0]
    return p.min(0), p.max(0)


# The red net circle under the Clockwork Turret (curator 2026-12-11: "the Red net circle effect the Turrets use on the
# ground, just spanning around the edge of the mine"): Ordinator's Smithing_Static_DwarvenAutocannon.nif has an `AreaField`
# quad (640 wide, effect shader on Textures\Dwemertech\TexTechMineRadius.dds, white emissive x1.1, vertex colour
# (1, 0.5, 0.5, 0.5) = the red tint and half alpha, alpha blend 0x100D, double sided). The texture's net runs from
# 0.52 to 0.88 of the quad's half-width, its bright rim at ~0.84, so at FIELD_HALF the rim lies at ~FIELD_HALF * 0.84.
FIELD_HALF = 21.0              # rim at ~17.6 units, just outside the plate's 15; the net inside is under the plate
FIELD_Z = 0.3                  # a hair above the ground the plate sits on
FIELD_TEX = b'Textures\\Dwemertech\\TexTechMineRadius.dds'
SOFT_FALLOFF = 2.0             # the AreaField's Soft Falloff Depth (read from the LE file)
FIELD_DESC = (0x3B << 44) | 0x07650408          # pos | uv | normal | tangent | colours, 32-byte vertices (the plate's + colours)


def effect_shader_block():
    """An SE BSEffectShaderProperty = the AreaField's (decoded from the LE file, 2026-12-11): no name, no controller."""
    b = struct.pack('<iIi', -1, 0, -1)                                  # NiObjectNET
    b += struct.pack('<II', 0x80000008, 0x30)                           # SLSF1 ZBuffer_Test | Vertex_Alpha; SLSF2 Double_Sided | Vertex_Colors
    b += struct.pack('<4f', 0.0, 0.0, 1.0, 1.0)                        # UV offset, UV scale
    b += struct.pack('<I', len(FIELD_TEX)) + FIELD_TEX                  # source texture
    b += struct.pack('<4B', 3, 255, 0, 0)                               # clamp mode, lighting influence, env map min LOD, unknown
    b += struct.pack('<4f', 1.0, 1.0, 0.0, 0.0)                        # falloff start/stop angle, start/stop opacity
    b += struct.pack('<4f', 1.0, 1.0, 1.0, 1.0) + struct.pack('<2f', 1.1, SOFT_FALLOFF)   # emissive colour, multiple, soft falloff depth
    b += struct.pack('<I', len(FIELD_TEX)) + FIELD_TEX                  # greyscale texture (the same, as Ordinator's)
    return b


def add_field(dst, name, half, z):
    """The net circle: a flat quad under the root, the AreaField's geometry, shader and alpha at our size."""
    pos = np.array([(half, half, z), (-half, half, z), (-half, -half, z), (half, -half, z)], float)
    uv = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float)
    n = np.tile([0.0, 0.0, 1.0], (4, 1)); t = np.tile([0.0, 1.0, 0.0], (4, 1)); bt = np.tile([-1.0, 0.0, 0.0], (4, 1))
    col = np.tile([255, 128, 128, 128], (4, 1)).astype(np.uint8)
    tris = np.array([(0, 1, 2), (0, 2, 3)], int)
    shader = dst.add_block('BSEffectShaderProperty', effect_shader_block())
    alpha = dst.add_block('NiAlphaProperty', struct.pack('<iIiHB', -1, 0, -1, 0x100D, 0))
    blk = nifse.write_trishape(dst.add_string(name), 0x0E, (np.zeros(3), np.eye(3), 1.0), FIELD_DESC,
                               pos, uv, n, t, bt, col, tris, shader, alpha)
    new = dst.add_block('BSTriShape', blk)
    root = dst.roots[0]
    _, kids = nifse.node_children(dst.blocks[root])
    dst.blocks[root] = nifse.set_children(dst.blocks[root], kids + [new])
    back = nifse.read_trishape(dst.blocks[new])
    assert np.allclose(back['pos'], pos) and back['color'] is not None and tuple(back['color'][0]) == (255, 128, 128, 128), 'field read-back'
    return new


def tile_noise(n, rng, power, lo=1, hi=1e9):
    """A tileable noise field, 0..1 (spectrum 1/f^power between lo and hi cycles)."""
    f = np.fft.fftfreq(n) * n
    r = np.hypot(*np.meshgrid(f, f)); amp = np.where((r >= lo) & (r <= hi), 1.0 / np.maximum(r, 1) ** power, 0)
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * amp).real
    a = (a - a.mean()) / a.std()
    return np.clip(0.5 + a / 5.0, 0, 1)


def tile_walls(n, cells, rng, warp):
    """Distance to the nearest wall of a tileable, warped Voronoi pattern (texture units): the cracks in the ice."""
    pts = rng.random((cells, 2))
    allp = np.concatenate([pts + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    g = (np.arange(n) + 0.5) / n
    u, v = np.meshgrid(g, g)
    u = u + (tile_noise(n, rng, 1.6, 1, 40) - 0.5) * warp; v = v + (tile_noise(n, rng, 1.6, 1, 40) - 0.5) * warp
    q = np.stack([u, v], -1).reshape(-1, 2)
    d, i = np.empty((len(q), 2)), np.empty((len(q), 2), int)
    for o in range(0, len(q), 16384):
        e = np.linalg.norm(q[o:o + 16384, None] - allp[None], axis=2)
        i[o:o + 16384] = np.argpartition(e, 1, axis=1)[:, :2]      # partition at 1: the nearest first, the second after it
        d[o:o + 16384] = np.take_along_axis(e, i[o:o + 16384], 1)
    a, b = allp[i[:, 0]], allp[i[:, 1]]
    return ((d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(a - b, axis=1))).reshape(n, n)


def ice_textures(n=512):
    """Pale, frosted ice with white fractures (diffuse), smooth with cracked edges (normal, specular in alpha), lit from
    within in cold blue and brightest along the fractures (glow map)."""
    rng = np.random.default_rng(ICE_SEED)
    ss = sr.smoothstep
    depth = tile_noise(n, rng, 1.7, 1, 24)                 # clear, deep ice (0) to milky ice (1)
    frost = tile_noise(n, rng, 0.7, 12, 180)               # rime on top
    # straight fracture planes: warped walls (the first render) read as lightning
    big, small = tile_walls(n, 7, rng, 0.012), tile_walls(n, 40, rng, 0.012)
    crack = np.maximum(0.8 * (1 - ss(0.0005, 0.006, big)), 0.4 * (1 - ss(0.0005, 0.004, small)) * ss(0.45, 0.62, depth))
    halo = 1 - ss(0.0, 0.10, big)
    milk = np.clip(ss(0.30, 0.72, depth) * 0.75 + 0.35 * ss(0.52, 0.75, frost), 0, 1)
    deep, pale, white = np.array([0.38, 0.64, 0.78]), np.array([0.78, 0.90, 0.95]), np.array([0.96, 0.99, 1.0])
    d = deep + (pale - deep) * milk[..., None]
    d = d + (white - d) * np.clip(crack * 0.9 + halo * 0.18 + 0.25 * ss(0.66, 0.85, frost), 0, 1)[..., None]
    h = 0.6 * depth + 0.10 * frost - 0.5 * crack
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 9, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 9
    nrm = np.stack([-gx, -gy, np.ones_like(h)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    spec = np.clip(0.95 - 0.45 * milk - 0.3 * ss(0.6, 0.8, frost), 0.15, 1)
    glow = np.array([0.30, 0.60, 0.74]) * (0.45 + 0.55 * (1 - milk))[..., None] + np.array([0.55, 0.80, 0.88]) * (0.22 * crack + 0.20 * halo)[..., None]
    sr.write_texture(d, TEX_DIR + '/CryoIce.dds', 'BC7_UNORM')
    sr.write_texture(np.concatenate([nrm * 0.5 + 0.5, spec[..., None]], -1), TEX_DIR + '/CryoIce_n.dds', 'BC7_UNORM')
    sr.write_texture(np.clip(glow, 0, 1), TEX_DIR + '/CryoIce_g.dds', 'BC7_UNORM')


def ice_core(centre, solid):
    """The core's triangles, flat facets (T, 3, 3): the hull of jittered points on a sphere (a broken chunk of ice) with
    six-sided crystals growing out of it. `solid` = the gyro's surface points: no crystal may come within 0.35 of them."""
    from itertools import combinations
    rng = np.random.default_rng(ICE_SEED)
    k = np.arange(34) + 0.5
    ph, th = np.arccos(1 - 2 * k / 34), np.pi * (1 + 5 ** 0.5) * k
    sph = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    pts = (sph + rng.normal(0, 0.13, sph.shape)); pts = pts / np.linalg.norm(pts, axis=1, keepdims=True) * ICE_RADIUS * rng.uniform(0.88, 1.06, (34, 1))
    tris = []
    for a, b, c in (pts[list(t)] for t in combinations(range(34), 3)):     # the hull: every triple with all points on one side
        side = (pts - a) @ np.cross(b - a, c - a)
        if side.max() < 1e-9:
            tris.append((a, b, c))
        elif side.min() > -1e-9:
            tris.append((a, c, b))
    assert 40 <= len(tris) <= 2 * 34 - 4 and len(tris) % 2 == 0, len(tris)
    solid, used = np.asarray(solid) - centre, []
    for _ in range(4000):
        if len(used) == ICE_CRYSTALS:
            break
        ax = rng.normal(size=3); ax /= np.linalg.norm(ax)
        if any(np.dot(ax, q) > np.cos(np.radians(38)) for q in used):
            continue
        reach, w = rng.uniform(*ICE_REACH), rng.uniform(0.75, 1.25)
        u = np.cross(ax, [0.3, 0.5, 0.81]); u /= np.linalg.norm(u); v = np.cross(ax, u)
        ang = np.radians(np.arange(6) * 60 + rng.uniform(0, 60)); rad = w * rng.uniform(0.8, 1.15, 6)
        ring = np.cos(ang)[:, None] * u * rad[:, None] + np.sin(ang)[:, None] * v * rad[:, None]
        lo, hi = ring * 1.15 + ax * (ICE_RADIUS * 0.55), ring + ax * (reach - w * 1.5) + ax * rng.uniform(-0.25, 0.25, 6)[:, None]
        tip = ax * reach + ring[rng.integers(6)] * 0.25
        probe = np.concatenate([lo + (hi - lo) * f for f in np.linspace(0, 1, 6)] + [hi + (tip - hi) * f for f in np.linspace(0, 1, 5)])
        if np.linalg.norm(probe[:, None] - solid[None], axis=2).min() < 0.35:
            continue
        used.append(ax)
        for i in range(6):
            j = (i + 1) % 6
            tris += [(lo[i], lo[j], hi[j]), (lo[i], hi[j], hi[i]), (hi[i], hi[j], tip)]
    assert len(used) == ICE_CRYSTALS, f'only {len(used)} crystals fit'
    return np.asarray(tris) + centre


def add_ice(dst, src, k, tris, name):
    """Add the ice under dst's root on a copy of the old core's shader turned into a glow shader (type 2, Glow_Map, Own_Emit)."""
    s = nifse.read_trishape(src.blocks[k])
    sh = nifse.copy_lighting_shader(dst, src, s['shader'])
    b = bytearray(dst.blocks[sh])
    assert struct.unpack_from('<I', b, 0)[0] == 0 and len(b) == 100, 'the core no longer has a default lighting shader'
    f1, f2 = struct.unpack_from('<II', b, 16)
    assert f1 & 0x400000, hex(f1)                                      # Own_Emit
    struct.pack_into('<I', b, 0, 2)
    assert bool(f2 & 0x20) == (s.get('color') is not None), 'vertex-colour flag vs mesh'
    struct.pack_into('<II', b, 16, f1, (f2 | 0x40) & ~0x8000)          # Glow_Map; no env-map light fade; vertex colours as the mesh has them (white)
    struct.pack_into('<4f', b, 44, *ICE_EMIT, ICE_MULT)
    struct.pack_into('<5f', b, 72, 120.0, 0.85, 0.95, 1.0, 2.2)        # glossiness, specular colour, strength: wet ice
    dst.blocks[sh] = bytes(b)
    ts = struct.unpack_from('<i', dst.blocks[sh], nifse.LSP_TEXSET)[0]
    paths = nifse.texture_paths(dst.blocks[ts])
    base = 'textures' + chr(92) + 'Zenderal' + chr(92) + 'Prophecy' + chr(92) + 'CryoIce'
    dst.blocks[ts] = nifse.texture_set([base + '.dds', base + '_n.dds', base + '_g.dds'] + [''] * (len(paths) - 3))
    rng = np.random.default_rng(ICE_SEED + 1)
    P, UV, N, T, B = [], [], [], [], []
    for t in tris:
        nn = np.cross(t[1] - t[0], t[2] - t[0]); nn /= np.linalg.norm(nn)
        du = np.cross([0.12, 0.2, 0.97], nn); du /= np.linalg.norm(du); dv = np.cross(nn, du)
        a = rng.uniform(0, 2 * np.pi); du, dv = du * np.cos(a) + dv * np.sin(a), dv * np.cos(a) - du * np.sin(a)
        uv = np.stack([(t - t[0]) @ du, (t - t[0]) @ dv], 1) * ICE_UV + rng.random(2)
        P += list(t); UV += list(uv); N += [nn] * 3; T += [dv] * 3; B += [du] * 3      # stored tangent = dP/dv, bitangent = dP/du
    P, UV, N, T, B = (np.asarray(x) for x in (P, UV, N, T, B))
    col = np.full((len(P), 4), 255, np.uint8) if s.get('color') is not None else None
    av_flags = struct.unpack_from('<I', src.blocks[k], s['av']['flags'])[0]
    new = dst.add_block('BSTriShape', nifse.write_trishape(dst.add_string(name), av_flags, (np.zeros(3), np.eye(3), 1.0), s['desc'],
                        P, UV, N, T, B, col, np.arange(len(P)).reshape(-1, 3), sh, -1))
    root = dst.roots[0]
    _, kids = nifse.node_children(dst.blocks[root])
    dst.blocks[root] = nifse.set_children(dst.blocks[root], kids + [new])
    back = nifse.read_trishape(dst.blocks[new])
    assert np.allclose(back['pos'], P, atol=1e-3) and np.allclose(back['uv'], UV, atol=2e-3) and np.allclose(back['normal'], N, atol=0.01)
    assert (np.einsum('ij,ij->i', np.cross(P[1::3] - P[::3], P[2::3] - P[::3]), N[::3]) > 0).all()
    return P.min(0), P.max(0), len(tris)


def surface_points(s, t):
    """A shape's vertices plus points across its triangles, in the root's space."""
    p = s['pos'] + t; a, b, c = (p[s['tris'][:, i]] for i in range(3))
    w = [(i / 6, j / 6) for i in range(7) for j in range(7 - i)]
    return np.concatenate([a * x + b * y + c * (1 - x - y) for x, y in w])


def main():
    with tempfile.TemporaryDirectory() as tmp:
        src = load(tmp)
    # --- the landmine: plate (z 0..3.1, 30 wide) + flat cog + small gyro on top
    mine = nifse.Nif(open_bytes(src['plate']))
    cog = src['cog']; k = shapes(cog)['DweCog:0']
    cz = nifse.read_trishape(cog.blocks[k])['pos'][:, 2]
    lo, hi = add_shape(mine, cog, k, COG_SCALE, (0, 0, 3.1 - cz.min() * COG_SCALE), 'ZP_MineCog')
    print('cog', lo.round(1), hi.round(1))
    add_field(mine, 'ZP_MineField', FIELD_HALF, FIELD_Z)
    gyro = src['gyro']; g = shapes(gyro)['DwarvenGyro:0']
    gs = nifse.read_trishape(gyro.blocks[g]); gt = nifse.transform(gyro.blocks[g])[0]
    gbottom = (gs['pos'][:, 2].min() + gt[2]) * GYRO_SCALE
    gcentre = ((gs['pos'][:, :2].min(0) + gs['pos'][:, :2].max(0)) / 2 + gt[:2]) * GYRO_SCALE
    lo, hi = add_shape(mine, gyro, g, GYRO_SCALE, (-gcentre[0], -gcentre[1], hi[2] - gbottom), 'ZP_MineGyro')
    print('gyro', lo.round(1), hi.round(1))
    # --- the grenade: the gyro with a core of ice crystals where the dynamo's core sat
    gren = nifse.Nif(open_bytes(src['gyro']))
    core = src['core']; c = shapes(core)['Core01:1']
    cs = nifse.read_trishape(core.blocks[c]); ct = nifse.transform(core.blocks[c])[0]
    centre = (cs['pos'].min(0) + cs['pos'].max(0)) / 2 + ct
    ice_textures()
    lo, hi, nt = add_ice(gren, core, c, ice_core(centre, surface_points(gs, gt)), 'ZP_CryoCore')
    print('ice core', lo.round(1), hi.round(1), nt, 'triangles')
    for d in OUT_DIRS:
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'Landmine.nif'), 'wb').write(mine.tobytes())
        open(os.path.join(d, 'CryoGrenade.nif'), 'wb').write(gren.tobytes())
        print('wrote', d)
    # read back
    for d in OUT_DIRS:
        for f in ('Landmine.nif', 'CryoGrenade.nif'):
            n = nifse.Nif(open(os.path.join(d, f), 'rb').read())
            print(f, [n.btype(x) for x in range(len(n.blocks))].count('BSTriShape'), 'shapes', len(n.blocks), 'blocks')


def open_bytes(n):
    return n.tobytes()


if __name__ == '__main__':
    main()
