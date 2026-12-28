"""Preview renders of the Starling Tinker set (Homebrew Dwemer Armor's worn meshes) with the load order's textures,
for choosing its material look before any texture is built (curator 2026-11-20: "better textures / cubemaps").

A small software renderer: orthographic, z-buffered, per-pixel UV, Lambert light plus a studio reflection
(bright above, dark below) on the env-mapped (metal) shapes, scaled by the texture set's env mask. `RECIPES` maps
each look to a recolour of the metal; the leather and cloth shapes keep their textures.

Usage:  python src/ProphecySets/tools/tinker_preview.py [out.png]
"""
import glob
import importlib.util
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ST = os.path.join(REPO, 'src', 'StingAndRise', 'tools')
TOOLS = json.load(open(os.path.join(REPO, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
MOD = os.path.join(TOOLS['modlistRoot'], 'mods', 'Homebrew Dwemer Armor', 'meshes', 'HBR')
MESHES = ['HomeBrewArma_1.nif', 'HomeBrewGaun_1.nif', 'HomeBrewBoots_1.nif', 'HomeBrewHelmA.nif']

spec = importlib.util.spec_from_file_location('sr_assets', os.path.join(ST, '01-build-assets.py'))
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)
sys.path.insert(0, TOOLS['pynifly'])
from pyn.pynifly import NifFile  # noqa: E402

# which texture family a metal shape belongs to (its diffuse path)
BRONZE = ('dwarvenarmor', 'dwarvenspherecenturion', 'dwarvensteamcenturion', 'dwarvenspidercenturion',
          'dwarvenhelmetf', 'dwemetalsheet')
STEEL = ('spellbreaker', 'dawnguardbody', 'ebonyarmor')
GLASS = ('glass',)

GOLD = ((0.0, (0.74, 0.60, 0.34)), (0.5, (0.98, 0.86, 0.60)), (1.0, (1.0, 0.95, 0.80)))      # Sunrise / Clockwork Thunder
BRASS = ((0.0, (0.42, 0.30, 0.12)), (0.5, (0.80, 0.62, 0.30)), (1.0, (0.98, 0.88, 0.62)))
BRONZE_POLISH = ((0.0, (0.30, 0.17, 0.08)), (0.5, (0.66, 0.42, 0.22)), (1.0, (0.92, 0.72, 0.48)))
GUNMETAL = ((0.0, (0.07, 0.08, 0.10)), (0.5, (0.22, 0.24, 0.28)), (1.0, (0.55, 0.58, 0.64)))
SILVER = ((0.0, (0.36, 0.37, 0.40)), (0.5, (0.74, 0.75, 0.78)), (1.0, (0.96, 0.96, 0.98)))

# look -> {family: (ramp or None = keep, reflection strength, gloss 0..1)}, plus the leather's brightness factor
RECIPES = {
    'As it is now': {'bronze': (None, 0.35, 0.4), 'steel': (None, 0.35, 0.4), 'glass': (None, 0.5, 0.6), 'leather': 1.0},
    'A  Polished bronze': {'bronze': (BRONZE_POLISH, 0.9, 0.85), 'steel': (BRONZE_POLISH, 0.9, 0.85),
                           'glass': (None, 0.8, 0.9), 'leather': 0.85},
    'B  Starling gold': {'bronze': (GOLD, 1.0, 0.9), 'steel': (GOLD, 1.0, 0.9), 'glass': (None, 0.8, 0.9),
                         'leather': 0.7},
    'C  Brass + gunmetal': {'bronze': (BRASS, 0.95, 0.88), 'steel': (GUNMETAL, 0.8, 0.8), 'glass': (None, 0.8, 0.9),
                            'leather': 0.55},
    'D  Gold + silver': {'bronze': (GOLD, 1.0, 0.9), 'steel': (SILVER, 0.95, 0.88), 'glass': (None, 0.8, 0.9),
                         'leather': 0.6},
}

_tex = {}
_bsas = sorted(glob.glob(os.path.join(sr.DATA, '*.bsa')))
_bsa_cache = {}


def texture(rel):
    """The load order's winning copy of a texture as float RGBA (loose files first, then the game's BSAs)."""
    rel = rel.lower()
    if rel in _tex:
        return _tex[rel]
    raw = None
    for m in sr.profile_mods():
        p = sr.find_ci(os.path.join(sr.MO2, 'mods', m), rel)
        if p:
            raw = open(p, 'rb').read()
            break
    if raw is None:
        for b in _bsas:
            if b not in _bsa_cache:
                _bsa_cache[b] = sr._bsa.listing(b)
            data, listing = _bsa_cache[b]
            if rel in listing:
                raw = sr._bsa.read(data, listing[rel])
                break
    _tex[rel] = sr.load_image(raw) if raw else None
    return _tex[rel]


def ramp(t, stops):
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        m = (t >= a) & (t <= b)
        w = ((t - a) / (b - a))[m][:, None]
        out[m] = np.array(ca) * (1 - w) + np.array(cb) * w
    return out


def family(diffuse):
    d = diffuse.lower()
    for name, keys in (('bronze', BRONZE), ('steel', STEEL), ('glass', GLASS)):
        if any(k in d for k in keys):
            return name
    return 'leather'


def shapes():
    out = []
    for f in MESHES:
        for s in NifFile(os.path.join(MOD, f)).shapes:
            tex = s.textures
            if not tex.get('Diffuse') or 'hands' in tex['Diffuse'].lower():
                continue                      # the skin under the gauntlets
            V = np.array(s.verts, float)
            out.append(dict(name=s.name, V=V, T=np.array(s.tris, int), UV=np.array(s.uvs, float),
                            N=np.array(s.normals, float) if s.normals else None,
                            diffuse=tex['Diffuse'], mask=tex.get('EnvMask') or tex.get('Specular'),
                            env=bool(s.shader.properties.Shader_Flags_1 & 0x80), fam=family(tex['Diffuse'])))
    return out


def material(sh, recipe):
    """(albedo RGB array, reflect weight array, gloss) of a shape's texture under a recipe."""
    d = texture(sh['diffuse'])
    rgb = d[..., :3].copy()
    fam = sh['fam'] if sh['env'] else 'leather'
    if fam == 'leather':
        return rgb * recipe['leather'], np.zeros(rgb.shape[:2]), 0.2
    m = texture(sh['mask']) if sh['mask'] else None
    if m is not None and m.shape[:2] != rgb.shape[:2]:
        from PIL import Image
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize(rgb.shape[1::-1]), np.float32) / 255
    metal = np.clip((m[..., 0] - 0.02) / 0.06, 0, 1) if m is not None else np.ones(rgb.shape[:2])
    rmp, refl, gloss = recipe[fam]
    if rmp is not None:
        lum = rgb @ np.array([0.299, 0.587, 0.114])
        on = metal > 0.5
        lo, hi = np.percentile(lum[on], [5, 95]) if on.any() else (0, 1)
        new = ramp((lum - lo) / max(hi - lo, 1e-3), rmp)
        rgb = new * metal[..., None] + rgb * recipe['leather'] * (1 - metal[..., None])
    return rgb, metal * refl, gloss


def render(shs, recipe, view, size=(420, 760)):
    W, H = size
    allV = np.vstack([s['V'] for s in shs])
    # view: screen x / y / depth axes of the model (character faces +Y: the front view looks along -Y)
    ax = {'front': ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), 'back': ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
          'side': ((0, 1, 0), (0, 0, 1), (-1, 0, 0))}[view]
    A = np.array(ax, float)
    P = allV @ A.T
    lo, hi = P.min(0), P.max(0)
    sc = min((W - 20) / (hi[0] - lo[0]), (H - 20) / (hi[1] - lo[1]))
    img = np.full((H, W, 3), 0.93)
    zb = np.full((H, W), -1e9)
    light = np.array([-0.4, 0.55, 0.75]) @ A.T if False else np.array([0.35, 0.45, 0.82])
    light /= np.linalg.norm(light)
    for s in shs:
        alb, refl, gloss = material(s, recipe)
        th, tw = alb.shape[:2]
        Ps = s['V'] @ A.T
        X = (Ps[:, 0] - lo[0]) * sc + 10
        Y = H - ((Ps[:, 1] - lo[1]) * sc + 10)
        Z = Ps[:, 2]
        Ns = (s['N'] @ A.T) if s['N'] is not None else None
        for tri in s['T']:
            x, y, z = X[tri], Y[tri], Z[tri]
            x0, x1 = int(max(0, np.floor(x.min()))), int(min(W - 1, np.ceil(x.max())))
            y0, y1 = int(max(0, np.floor(y.min()))), int(min(H - 1, np.ceil(y.max())))
            if x1 < x0 or y1 < y0:
                continue
            den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(den) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
            l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
            l2 = 1 - l0 - l1
            ins = (l0 >= -1e-4) & (l1 >= -1e-4) & (l2 >= -1e-4)
            if not ins.any():
                continue
            zz = l0 * z[0] + l1 * z[1] + l2 * z[2]
            yy, xx = gy[ins].astype(int), gx[ins].astype(int)
            zi = zz[ins]
            front = zi > zb[yy, xx]
            if not front.any():
                continue
            yy, xx, zi = yy[front], xx[front], zi[front]
            w0, w1, w2 = l0[ins][front], l1[ins][front], l2[ins][front]
            uv = s['UV'][tri]
            u = (w0 * uv[0, 0] + w1 * uv[1, 0] + w2 * uv[2, 0]) % 1.0
            v = (w0 * uv[0, 1] + w1 * uv[1, 1] + w2 * uv[2, 1]) % 1.0
            tx = np.clip((u * tw).astype(int), 0, tw - 1)
            ty = np.clip((v * th).astype(int), 0, th - 1)
            if Ns is not None:
                n = np.outer(w0, Ns[tri[0]]) + np.outer(w1, Ns[tri[1]]) + np.outer(w2, Ns[tri[2]])
            else:
                fn = np.cross(Ps[tri[1]] - Ps[tri[0]], Ps[tri[2]] - Ps[tri[0]])
                n = np.tile(fn, (len(u), 1))
            n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-9)
            n *= np.sign(n[:, 2:3] + 1e-9)                        # face the viewer
            lam = np.clip(n @ light, 0, 1)
            a = alb[ty, tx]
            r = refl[ty, tx][:, None]
            # studio reflection: the reflected ray's height picks bright softbox / dark floor, sharpened by gloss
            ry = 2 * n[:, 1] * n[:, 2]                               # reflected view ray's vertical component
            env = 0.08 + 0.92 * np.clip(0.5 + 0.5 * ry, 0, 1) ** (1 + 6 * gloss)
            spec = np.clip((2 * lam * n[:, 2] - light[2]), 0, 1) ** (8 + 60 * gloss)
            col = a * (0.32 + 0.75 * lam[:, None]) * (1 - 0.6 * r) + r * a * env[:, None] * 1.3 + r * spec[:, None] * 0.6
            img[yy, xx] = np.clip(col, 0, 1)
            zb[yy, xx] = zi
    return img


def main():
    from PIL import Image, ImageDraw
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'layouts', 'tinker_looks.png')
    shs = shapes()
    print('shapes:', ', '.join('%s(%s)' % (s['name'], s['fam'] if s['env'] else 'leather') for s in shs))
    tiles = []
    for name, rec in RECIPES.items():
        for view in ('front', 'side'):
            im = Image.fromarray((render(shs, rec, view) * 255).astype(np.uint8))
            ImageDraw.Draw(im).text((8, 8), '%s (%s)' % (name, view), fill=(0, 0, 0))
            tiles.append(im)
    cols = 4
    w, h = tiles[0].size
    sheet = Image.new('RGB', (w * cols, h * ((len(tiles) + cols - 1) // cols)), 'white')
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * w, (i // cols) * h))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    print('->', out)


if __name__ == '__main__':
    main()
