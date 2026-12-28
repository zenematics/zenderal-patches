"""The Deathbinder's belt (Necromancy, Ebonwraith - Dark Knight Armors 2.0, curator 2026-11-29): its own texture set.

Ebonwraith 2.0 points every belt at a paid Creation Club texture (BGSSSE050 Daedric Mail,
`textures\\CreationClub\\BGSSSE050\\Armor\\DaedricPlate\\DaedricTorso_*.dds`) that Enderal does not have: in game it
would draw purple. The belt's UVs use that texture's own layout (vanilla daedricarmor.dds does not line up), so this
paints a texture for the belt's own UV islands, as the mod's picture shows it: brown leather with stitched edges,
the buckle frame and the hanging strap's tip silver. Written to the sets' MO2 mod; belt.json tells 01-build-sets.py
which shape of which model the texture set goes on (model alternate textures; the mod's meshes stay untouched).

The swap names each shape by its geometry index in the WINNING mesh: the EBONWRAITH - HDT SMP Patch copies of the
robes order their shapes differently from the main mod's (the man's belt is 4 there, 2 in the main mesh), so that
patch must stay installed above the main mod.

Usage:  python 04-build-belt.py   (then 01-build-sets.py)
"""
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tinker  # noqa: E402

sr = tinker.sr
sys.path.insert(0, tinker.TOOLS['pynifly'])
from pyn.pynifly import NifFile  # noqa: E402

B = chr(92)
OUT_MOD = os.path.join(tinker.MODS, 'Zenderal - Prophecy Armor Sets')
TEX = B.join(['Zenderal', 'ProphecySets', 'Deathbinder'])
JSON = os.path.join(HERE, 'belt.json')
MAIN = os.path.join(tinker.MODS, 'EBONWRAITH - Dark Knight Armors and Weapons', 'meshes')
SMP = os.path.join(tinker.MODS, 'EBONWRAITH - HDT SMP Patch', 'meshes')
CC = 'bgssse050'
# the records' models that carry the belt (the robes' worn models and their ground model)
MODELS = [B.join(['LeiteUHTDKmeshes', 'm', 'darkknighrobesM_0.nif']), B.join(['LeiteUHTDKmeshes', 'f', 'darkknighrobesF_0.nif']),
          B.join(['LeiteUHTDKmeshes', 'go', 'robes_go.nif'])]
REF_MESH = B.join(['LeiteUHTDKmeshes', 'm', 'darkknighrobesM_0.nif'])     # its belt's UV islands decide the paint
SIZE = 1024
# islands (largest first, as the male robes' belt has them) that are metal: the buckle frame and the strap's tip
METAL_ISLANDS = {3, 7}
LEATHER = np.array([0.30, 0.205, 0.135])
SILVER = np.array([0.62, 0.63, 0.66])
STITCH = np.array([0.55, 0.47, 0.36])
ENV = B.join(['cubemaps', 'ShinyContrast_e.dds'])     # the crown's and mask's own cubemap (vanilla)


def winning(rel):
    for root in (SMP, MAIN):
        p = os.path.join(root, *rel.split(B))
        if os.path.isfile(p):
            return p
    raise FileNotFoundError(rel)


def value_noise(shape, cell, seed):
    rs = np.random.RandomState(seed)
    gh, gw = shape[0] // cell + 2, shape[1] // cell + 2
    g = rs.rand(gh, gw)
    y = np.arange(shape[0]) / cell
    x = np.arange(shape[1]) / cell
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = (y - y0)[:, None], (x - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]
    b = g[y0][:, x0 + 1]
    c = g[y0 + 1][:, x0]
    d = g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def edge_distance(mask, steps):
    """Texels' distance (in texels, capped at `steps`) to the outside of their island: repeated 3x3 erosion."""
    dist = np.zeros(mask.shape, np.float32)
    cur = mask.copy()
    for k in range(steps):
        p = np.pad(cur, 1)
        er = cur.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                er &= p[1 + dy:1 + dy + cur.shape[0], 1 + dx:1 + dx + cur.shape[1]]
        dist[cur & ~er] = k
        cur = er
    dist[cur] = steps
    return dist


def islands(nif_path):
    sh = [s for s in NifFile(nif_path).shapes if CC in (s.textures.get('Diffuse') or '').lower()]
    assert len(sh) == 1, (nif_path, 'belt shapes', len(sh))
    s = sh[0]
    T = np.array(s.tris, int)
    UV = np.array(s.uvs, float)
    par = list(range(len(s.verts)))

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2])):
            ra, rb = f(a), f(b)
            if ra != rb:
                par[ra] = rb
    groups = {}
    for k, t in enumerate(T):
        groups.setdefault(f(t[0]), []).append(k)
    out = [T[tris] for _, tris in sorted(groups.items(), key=lambda x: -len(x[1]))]
    return out, UV


def main():
    shutil.rmtree(os.path.join(OUT_MOD, 'textures', *TEX.split(B)), ignore_errors=True)
    isl, UV = islands(winning(REF_MESH))
    assert len(isl) == 12, ('the belt changed: re-check METAL_ISLANDS', len(isl))
    # each island rasterised (UV v down, as DDS rows), grown 3 texels so filtering never reaches the void
    label = np.full((SIZE, SIZE), -1, np.int32)
    for j, tris in enumerate(isl):
        im = Image.new('L', (SIZE, SIZE), 0)
        d = ImageDraw.Draw(im)
        for t in tris:
            d.polygon([(UV[k, 0] % 1 * SIZE, UV[k, 1] % 1 * SIZE) for k in t], fill=255, outline=255)
        m = np.asarray(im) > 0
        label[m & (label < 0)] = j
    # the woman's and the ground model's belts: any texel they use that the man's does not is leather
    for rel in MODELS:
        if rel == REF_MESH:
            continue
        other, ouv = islands(winning(rel))
        im = Image.new('L', (SIZE, SIZE), 0)
        d = ImageDraw.Draw(im)
        for tris in other:
            for t in tris:
                d.polygon([(ouv[k, 0] % 1 * SIZE, ouv[k, 1] % 1 * SIZE) for k in t], fill=255, outline=255)
        extra = (np.asarray(im) > 0) & (label < 0)
        label[extra] = 0
        print('  %s: %d texels outside the man\'s belt' % (rel, extra.sum()))
    covered = label >= 0
    metal = np.isin(label, list(METAL_ISLANDS))
    leather = covered & ~metal
    dist_l = edge_distance(leather, 14)
    dist_m = edge_distance(metal, 6)
    # leather: grain at three scales, darker worn edges, a stitch row 7 texels in along every edge
    grain = 0.55 * value_noise((SIZE, SIZE), 3, 1) + 0.3 * value_noise((SIZE, SIZE), 11, 2) + 0.15 * value_noise((SIZE, SIZE), 47, 3)
    shade = 0.78 + 0.34 * grain
    edge = np.clip(dist_l / 5.0, 0, 1)
    rgb = LEATHER[None, None, :] * (shade * (0.62 + 0.38 * edge))[..., None]
    along = (np.arange(SIZE)[:, None] + np.arange(SIZE)[None, :]) % 9 < 5
    stitch = leather & (np.abs(dist_l - 7) < 0.6) & along
    rgb[stitch] = STITCH * (0.85 + 0.2 * grain[stitch, None])
    # metal: brushed silver, darker bevel at the rim
    brushed = 0.85 + 0.15 * value_noise((SIZE, SIZE), 2, 4)
    bevel = np.clip(dist_m / 3.0, 0, 1)
    rgb_m = SILVER[None, None, :] * (brushed * (0.55 + 0.45 * bevel))[..., None]
    rgb = np.where(metal[..., None], rgb_m, rgb)
    # the void: the leather's mean, so mips at island rims keep the colour
    rgb[~covered] = LEATHER * 0.8
    # height -> normal (+ specular in alpha: leather low, metal high)
    h = np.where(leather, 0.6 * np.clip(dist_l / 4.0, 0, 1) + 0.25 * grain - 0.35 * stitch, 0.0)
    h = np.where(metal, 0.8 * bevel + 0.05 * brushed, h)
    gy, gx = np.gradient(h * 3.0)
    n = np.stack([-gx, -gy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    spec = np.where(metal, 0.85, np.where(leather, 0.12 + 0.1 * grain, 0.1))
    nrm = np.concatenate([n * 0.5 + 0.5, spec[..., None]], -1)
    env = np.where(metal, 1.0, np.where(leather, 0.04, 0.0))
    rels = {}
    for kind, arr in (('d', rgb), ('n', nrm), ('m', np.repeat(env[..., None], 3, -1))):
        rel = f'{TEX}{B}Belt_{kind}.dds'
        sr.write_texture(arr.astype(np.float32), os.path.join(OUT_MOD, 'textures', *rel.split(B)), 'BC7_UNORM')
        rels[kind] = rel
    print('belt: %d islands, %d%% of the texture, %d%% of it metal'
          % (len(isl), 100 * covered.mean(), 100 * metal.sum() / max(covered.sum(), 1)))
    # the shapes to swap, by their index in the winning meshes
    models = {}
    for rel in MODELS:
        shapes = [sh for sh in tinker.geometry(winning(rel)) if CC in sh['textures'].get('diffuse', '').lower()]
        assert len(shapes) == 1, (rel, len(shapes))
        models[rel.lower()] = [dict(name=shapes[0]['name'], index=shapes[0]['index'])]
        if rel.endswith('_0.nif'):                  # the records name the weight-0 mesh: its weight-1 twin must agree
            twin = [(sh['name'], sh['index']) for sh in tinker.geometry(winning(rel[:-6] + '_1.nif'))
                    if CC in sh['textures'].get('diffuse', '').lower()]
            assert twin == [(shapes[0]['name'], shapes[0]['index'])], (rel, 'weight twins differ', twin)
        print('  %-48s %s index %d (%s)' % (rel, shapes[0]['name'], shapes[0]['index'],
                                            'SMP patch' if winning(rel).startswith(SMP) else 'main mod'))
    out = dict(txst=dict(edid='ZPS_Deathbinder_TexBelt', diffuse=rels['d'], normal=rels['n'], envmask=rels['m'], env=ENV),
               models=models)
    json.dump(out, open(JSON, 'w', encoding='utf-8'), indent=1)
    print('->', JSON)


if __name__ == '__main__':
    main()
