r"""The six Concoction oils' vials and two recoloured bursts (curator, 2026-12-27: "Make the Oils look like Viles with
glowing liquid in them").

  meshes\Zenderal\PerkOverhaul\Oil_<Name>.nif       a round glass flask, generated here: glowing liquid (glow-map shader),
        clear glass over it (the game's potion glass shader), a cork and a brass collar. Written over Enderal's own thrown
        bottle (Enderal\Magic\PoisonBottle.nif), whose root and collision it keeps.
  textures\Zenderal\PerkOverhaul\Oil_<Name>.dds / _g  the liquid, one colour per oil; Oil_Glass, Oil_Cork, Oil_Flat_n shared
  meshes\Zenderal\PerkOverhaul\Burst_<Name>.nif     Enderal's StarlingdummyPoisonExplosion.nif with its two palettes swapped
        for our green (Poison) and acid yellow (Corrosive) ones; nothing else in the file changes.

Written into Patch Collection (not committed: generated). The folder must be in PGPatcher's blocklist
(*\zenderal\perkoverhaul\*).   python 05-build-oil-meshes.py [--out <mod root>] [--preview <png>]
"""
import importlib.util
import os
import re
import struct
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = os.path.join(HERE, '..', '..', 'StingAndRise', 'tools')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SettingsApplier', 'tools', 'capture'))
sys.path.insert(0, SR)
import bsa    # noqa: E402
import nifse  # noqa: E402
_s = importlib.util.spec_from_file_location('sr_assets', os.path.join(SR, '01-build-assets.py'))
sr = importlib.util.module_from_spec(_s)
_s.loader.exec_module(sr)      # write_texture, load_image


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


OUT = arg('--out', 'E:/Zenderal/mods/Zenderal - Patch Collection')
DATA = 'E:/Zenderal/Stock Game/Data/'
MESH, TEX = OUT + '/meshes/Zenderal/PerkOverhaul', OUT + '/textures/Zenderal/PerkOverhaul'
TP = 'textures\\Zenderal\\PerkOverhaul\\'

# the liquid: deep colour, bright colour (0..1), and how strongly it glows
OILS = {
    'Fire':      ((0.85, 0.16, 0.01), (1.00, 0.62, 0.12), 1.9),
    'Ice':       ((0.10, 0.45, 0.80), (0.70, 0.96, 1.00), 1.6),
    'Shock':     ((0.26, 0.12, 0.90), (0.80, 0.72, 1.00), 1.8),
    'Poison':    ((0.04, 0.42, 0.05), (0.45, 1.00, 0.30), 1.6),
    'Corrosive': ((0.48, 0.46, 0.00), (0.95, 1.00, 0.15), 1.6),
    'Silver':    ((0.50, 0.56, 0.66), (1.00, 1.00, 1.00), 1.5),
}
BURSTS = {'Poison': (0.42, 1.00, 0.30), 'Corrosive': (0.92, 1.00, 0.12)}

# profiles (radius, height), bottom to top, in game units; the flask stands on z = 0
GLASS = [(0.0, 0.15), (2.4, 0.0), (3.6, 0.55), (4.6, 1.9), (5.05, 3.7), (4.8, 5.5), (4.0, 7.1), (2.8, 8.3), (1.85, 9.1),
         (1.55, 10.0), (1.55, 12.4), (2.05, 12.7), (2.05, 13.3), (1.5, 13.4)]
LIQUID = [(0.0, 0.45), (2.3, 0.35), (3.35, 0.85), (4.25, 2.05), (4.68, 3.7), (4.45, 5.35), (3.75, 6.75), (3.2, 7.25), (0.0, 7.25)]
CORK = [(1.38, 12.2), (1.38, 13.4), (1.6, 14.9), (1.35, 15.2), (0.0, 15.25)]
COLLAR = [(1.62, 9.7), (2.0, 9.8), (2.05, 10.35), (1.62, 10.5)]
SEG = 24


def lathe(profile, v0=0.0, v1=1.0, seg=SEG):
    """A surface of revolution: pos, uv, normal, tangent (dP/dv), bitangent (dP/du), tris, wound outward."""
    pr = np.asarray(profile, float)
    d = np.gradient(pr, axis=0)
    nr, nz = d[:, 1], -d[:, 0]
    ln = np.hypot(nr, nz)
    nr, nz = nr / ln, nz / ln
    ln = np.hypot(d[:, 0], d[:, 1])
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))])
    a = np.linspace(0, 2 * np.pi, seg + 1)
    ca, sa = np.cos(a), np.sin(a)
    P, U, N, T, B = [], [], [], [], []
    for i, (r, z) in enumerate(pr):
        n = np.stack([ca * nr[i], sa * nr[i], np.full(seg + 1, nz[i])], 1)
        P.append(np.stack([ca * r, sa * r, np.full(seg + 1, z)], 1))
        U.append(np.stack([a / (2 * np.pi), np.full(seg + 1, v0 + (v1 - v0) * run[i] / run[-1])], 1))
        N.append(n)
        T.append(np.stack([ca * d[i, 0], sa * d[i, 0], np.full(seg + 1, d[i, 1])], 1) / ln[i])
        B.append(np.stack([-sa, ca, np.zeros(seg + 1)], 1))
    w = seg + 1
    tris = []
    for i in range(len(pr) - 1):
        for j in range(seg):
            q = i * w + j
            if pr[i, 0] > 0:
                tris.append((q, q + 1, q + w))
            if pr[i + 1, 0] > 0:
                tris.append((q + 1, q + w + 1, q + w))
    P, U, N, T, B = (np.concatenate(x) for x in (P, U, N, T, B))
    tris = np.asarray(tris)
    face = np.cross(P[tris[:, 1]] - P[tris[:, 0]], P[tris[:, 2]] - P[tris[:, 0]])
    assert (np.einsum('ij,ij->i', face, N[tris].mean(1)) > 0).all(), 'winding'
    return P, U, N, T, B, tris


def join(*parts):
    out, base = [[], [], [], [], [], []], 0
    for p in parts:
        for k in range(5):
            out[k].append(p[k])
        out[5].append(p[5] + base)
        base += len(p[0])
    return [np.concatenate(x) for x in out]


def noise(n, rng, power, hi=64):
    f = np.fft.fftfreq(n) * n
    r = np.hypot(*np.meshgrid(f, f))
    amp = np.where((r >= 1) & (r <= hi), 1.0 / np.maximum(r, 1) ** power, 0)
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * amp).real
    return np.clip(0.5 + a / a.std() / 5.0, 0, 1)


def textures():
    n = 256
    prev = {}
    yy = np.linspace(0, 1, n)[:, None]
    for i, (name, (deep, bright, _)) in enumerate(OILS.items()):
        rng = np.random.default_rng(20 + i)
        a, b = noise(n, rng, 1.9), noise(n, rng, 1.4)
        vein = 1 - np.abs(a - 0.5) * 2                        # swirls in the liquid
        t = np.clip(0.30 + 0.45 * sr.smoothstep(0.72, 0.98, vein) + 0.35 * (b - 0.5) + 0.15 * yy, 0, 1)
        bub = np.zeros((n, n))                                # bubbles, more of them near the surface
        for _ in range(46):
            cx, cy, r = rng.random(), rng.random() ** 0.6, rng.uniform(0.006, 0.02)
            u = (np.arange(n) + 0.5) / n
            dx = np.abs(u[None, :] - cx)
            q = np.hypot(np.minimum(dx, 1 - dx), u[:, None] - cy) / r
            bub = np.maximum(bub, np.exp(-((q - 0.8) / 0.25) ** 2))
        t = np.clip(t + 0.4 * bub, 0, 1)[..., None]
        rgb = np.asarray(deep) * (1 - t) + np.asarray(bright) * t
        sr.write_texture(rgb, f'{TEX}/Oil_{name}.dds', 'BC7_UNORM')
        sr.write_texture(rgb * (0.55 + 0.45 * t), f'{TEX}/Oil_{name}_g.dds', 'BC7_UNORM')
        prev[name] = rgb
    m = 64
    rng = np.random.default_rng(5)
    streak = noise(m, rng, 1.6)[..., None]
    glass = np.concatenate([np.full((m, m, 3), (0.80, 0.90, 0.92)), 0.14 + 0.12 * streak], -1)
    sr.write_texture(glass, f'{TEX}/Oil_Glass.dds', 'BC7_UNORM')
    flat = np.zeros((m, m, 4))
    flat[..., :3] = (0.5, 0.5, 1.0)
    flat[..., 3] = 0.9
    sr.write_texture(flat, f'{TEX}/Oil_Flat_n.dds', 'BC7_UNORM')
    sr.write_texture(np.full((m, m, 3), 0.55), f'{TEX}/Oil_Glass_m.dds', 'BC7_UNORM')
    g = noise(128, rng, 0.9)[..., None]                       # v 0..0.75 cork, 0.75..1 brass
    cork = np.asarray((0.36, 0.24, 0.14)) * (0.55 + 0.9 * g)
    brass = np.asarray((0.62, 0.45, 0.18)) * (0.8 + 0.4 * g)
    prev['cork'] = np.where(np.linspace(0, 1, 128)[:, None, None] < 0.75, cork, brass)
    sr.write_texture(prev['cork'], f'{TEX}/Oil_Cork.dds', 'BC7_UNORM')
    return prev


def shape_named(n, name):
    for k in n.find('BSTriShape'):
        if n.string(struct.unpack_from('<i', n.blocks[k], 0)[0]) == name:
            return k
    raise SystemExit(f'no shape {name}')


def set_textures(n, sh, paths):
    ts = struct.unpack_from('<i', n.blocks[sh], nifse.LSP_TEXSET)[0]
    old = nifse.texture_paths(n.blocks[ts])
    n.blocks[ts] = nifse.texture_set([paths.get(i, '') for i in range(len(old))])


def flask(bottle_raw, potion_raw, name):
    n, pot = nifse.Nif(bottle_raw), nifse.Nif(potion_raw)
    root = n.roots[0]
    cap, gk = shape_named(n, 'WineSanSpicedwine:0'), shape_named(pot, 'PotionResistFire50:0')
    capd, gd = nifse.read_trishape(n.blocks[cap]), nifse.read_trishape(pot.blocks[gk])
    av = struct.unpack_from('<I', n.blocks[cap], capd['av']['flags'])[0]
    mult = OILS[name][2]

    def add(label, geo, desc, shader, alpha):
        P, U, N, T, B, tris = geo
        col = np.full((len(P), 4), 255, np.uint8)
        k = n.add_block('BSTriShape', nifse.write_trishape(n.add_string(label), av, (np.zeros(3), np.eye(3), 1.0), desc,
                                                           P, U, N, T, B, col, tris, shader, alpha))
        back = nifse.read_trishape(n.blocks[k])
        assert np.allclose(back['pos'], P, atol=1e-3) and np.allclose(back['uv'], U, atol=2e-3) and back['shader'] == shader
        return k
    assert capd.get('color') is not None and gd.get('color') is not None, 'vertex colours expected'

    # the liquid: the cap's default shader turned into a glow-map shader (type 2, Glow_Map; Own_Emit is set already)
    src = nifse.Nif(bottle_raw)
    sh = nifse.copy_lighting_shader(n, src, capd['shader'])
    b = bytearray(n.blocks[sh])
    kind, (f1, f2) = struct.unpack_from('<I', b, 0)[0], struct.unpack_from('<II', b, 16)
    assert kind == 0 and len(b) == 100 and f1 & 0x400000 and f2 & 0x20, (kind, len(b), hex(f1), hex(f2))
    struct.pack_into('<I', b, 0, 2)
    struct.pack_into('<II', b, 16, f1, (f2 | 0x40) & ~0x8000)
    struct.pack_into('<4f', b, 44, 1.0, 1.0, 1.0, mult)
    n.blocks[sh] = bytes(b)
    set_textures(n, sh, {0: f'{TP}Oil_{name}.dds', 1: f'{TP}Oil_Flat_n.dds', 2: f'{TP}Oil_{name}_g.dds'})
    liquid = add('ZEN_OilLiquid', lathe(LIQUID), capd['desc'], sh, -1)

    # the cork and the brass collar: the cap's own shader on our texture
    sh = nifse.copy_lighting_shader(n, src, capd['shader'])
    set_textures(n, sh, {0: f'{TP}Oil_Cork.dds', 1: f'{TP}Oil_Flat_n.dds'})
    cork = add('ZEN_OilCork', join(lathe(CORK, 0.02, 0.70), lathe(COLLAR, 0.80, 0.98)), capd['desc'], sh, -1)

    # the glass, last so it draws over the liquid: the game's potion glass (environment map, alpha blend)
    sh = nifse.copy_lighting_shader(n, pot, gd['shader'])
    assert struct.unpack_from('<I', n.blocks[sh], 0)[0] == 1
    set_textures(n, sh, {0: f'{TP}Oil_Glass.dds', 1: f'{TP}Oil_Flat_n.dds', 4: 'textures\\cubemaps\\ShinyGlass_e.dds',
                         5: f'{TP}Oil_Glass_m.dds', 7: 'textures\\Gray.dds'})
    alpha = n.add_block('NiAlphaProperty', struct.pack('<iIiHB', -1, 0, -1, 0x00ED, 0))    # blend, no test
    glass = add('ZEN_OilGlass', lathe(GLASS), gd['desc'], sh, alpha)

    n.blocks[root] = nifse.set_children(n.blocks[root], [liquid, cork, glass])   # the bottle's own three shapes unhooked
    shaders = [nifse.read_trishape(n.blocks[k])['shader'] for k in (liquid, cork, glass)]
    assert len(set(shaders)) == 3 and all(struct.unpack_from('<I', n.blocks[s], 0)[0] <= 19 for s in shaders)
    return n.tobytes()


def burst(raw, name, tint, pal):
    """The poison explosion with both palette paths renamed to ours, same length, and the palette tinted."""
    out = raw
    lum = pal[..., :3].max(-1, keepdims=True)
    white = np.clip((lum - 0.55) / 0.45, 0, 1) * 0.7
    rgb = lum * (np.asarray(tint) * (1 - white) + white)
    hits = 0
    for old in (b'textures\\enderal\\effects\\gradients\\gradtrickeryeffectshaderexp.dds',
                b'textures\\enderal\\effects\\gradients\\gradtrickeryeffectshader.dds'):
        stem = f'textures\\zenderal\\perkoverhaul\\burst{name.lower()}'
        new = (stem + '_' * (len(old) - len(stem) - 4) + '.dds').encode()
        assert len(new) == len(old)
        out, k = re.subn(re.escape(old), lambda m: new, out, flags=re.I)
        assert k > 0, old
        hits += k
        sr.write_texture(np.concatenate([rgb, pal[..., 3:]], -1), OUT + '/' + new.decode().replace('\\', '/'), 'BC7_UNORM')
    assert len(out) == len(raw)
    print(f'Burst_{name}: {hits} palette paths')
    return out


def preview(path, tex):
    """A plain software render: the flasks side by side, lit from the upper left, glass blended over the liquid."""
    from PIL import Image
    S, W, H = 26, 330, 440
    img = np.zeros((H, W * len(OILS), 3))
    img[:] = (0.07, 0.07, 0.08)
    L = np.array([-0.5, -0.75, 0.45])
    L /= np.linalg.norm(L)
    for i, name in enumerate(OILS):
        layers = [(lathe(LIQUID, seg=160), tex[name], 1.0, True), (join(lathe(CORK, .02, .7, 160), lathe(COLLAR, .8, .98, 160)), tex['cork'], 1.0, False),
                  (lathe(GLASS, seg=160), None, 0.2, False)]
        for (P, U, N, _, _, tris), tx, al, glow in layers:
            zb = np.full((H, W), 1e9)
            lay, amt = np.zeros((H, W, 3)), np.zeros((H, W, 1))
            k = np.arange(41) / 40
            wts = [(x, y, 1 - x - y) for x in k for y in k if x + y <= 1.001]
            for x, y, z in wts:
                p, u, nn = (q[tris[:, 0]] * x + q[tris[:, 1]] * y + q[tris[:, 2]] * z for q in (P, U, N))
                sx, sy = (p[:, 0] * S + W / 2).astype(int), (H - 20 - p[:, 2] * S).astype(int)
                f = (nn[:, 1] < 0) & (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
                sx, sy, d, u, nn = sx[f], sy[f], p[f, 1], u[f], nn[f]
                o = np.argsort(-d)
                sx, sy, d, u, nn = sx[o], sy[o], d[o], u[o], nn[o]
                ok = d < zb[sy, sx]
                sx, sy, d, u, nn = sx[ok], sy[ok], d[ok], u[ok], nn[ok]
                zb[sy, sx] = d
                dif = np.clip(nn @ L, 0, 1)[:, None]
                if tx is None:
                    spec = np.clip(nn @ (L + [0, -1, 0]) / np.linalg.norm(L + [0, -1, 0]), 0, 1)[:, None] ** 60
                    rim = (1 - np.abs(nn[:, 1:2])) ** 2
                    lay[sy, sx], amt[sy, sx] = (0.75, 0.88, 0.9) * (0.4 + 0.6 * dif) + spec, np.clip(al * 0.5 + 0.5 * rim + spec, 0, 1)
                else:
                    c = tx[(u[:, 1] % 1 * (tx.shape[0] - 1)).astype(int), (u[:, 0] % 1 * (tx.shape[1] - 1)).astype(int)]
                    lay[sy, sx], amt[sy, sx] = (c * (0.9 + 0.3 * dif) if glow else c * (0.25 + dif)), 1
            v = img[:, i * W:(i + 1) * W]
            v[:] = v * (1 - amt) + lay * amt
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(path)


def main():
    os.makedirs(MESH, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        got = (bsa.extract(DATA + 'E - Meshes.bsa', r'(?i)enderal\\magic\\(poisonbottle|starlingdummypoisonexplosion)\.nif$', tmp)
               + bsa.extract(DATA + 'Skyrim - Meshes0.bsa', r'(?i)potions\\potionresistfire50\.nif$', tmp)
               + bsa.extract(DATA + 'E - Textures2.bsa', r'(?i)gradtrickeryeffectshader\.dds$', tmp))
        assert len(got) == 4, got
        raw = {f: open(os.path.join(tmp, f), 'rb').read() for f in os.listdir(tmp)}
    tex = textures()
    for name in OILS:
        data = flask(raw['poisonbottle.nif'], raw['potionresistfire50.nif'], name)
        open(f'{MESH}/Oil_{name}.nif', 'wb').write(data)
        back = nifse.Nif(data)
        assert len(nifse.node_children(back.blocks[back.roots[0]])[1]) == 3
        print(f'Oil_{name}.nif {len(data)} bytes')
    pal = sr.load_image(raw['gradtrickeryeffectshader.dds'])
    for name, tint in BURSTS.items():
        open(f'{MESH}/Burst_{name}.nif', 'wb').write(burst(raw['starlingdummypoisonexplosion.nif'], name, tint, pal))
    if '--preview' in sys.argv:
        preview(arg('--preview', ''), tex)


if __name__ == '__main__':
    main()
