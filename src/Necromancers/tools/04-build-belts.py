"""The Covenant's belts: one texture set per Ebonwraith body piece it wears (tunic, mail, half plate, plate armor).

Ebonwraith 2.0 points every belt at a paid Creation Club texture Enderal does not have (BGSSSE050 Daedric Mail,
`textures\\CreationClub\\BGSSSE050\\Armor\\DaedricPlate\\DaedricTorso_*.dds`): in game it draws purple. Its other
Creation Club textures (BGSSSE025, Saints & Seducers) ship with the list's AE content. Prophecy Armor Sets' belt tool
(src/ProphecySets/tools/04-build-belt.py, the Deathbinder's robes) paints a texture over a belt's own UV islands;
this reuses its painter for each of our four body pieces, whose belts each have their own UV layout (checked
2026-11-29: one UV set per piece, shared by both sexes and the ground model). The belts are leather all over until
someone picks their metal islands from a render. The robes are the Deathbinder's alone since 2026-11-29 (curator:
keep the Prophecy set unique); the Covenant's casters wear the Eclipse Mage Outfit, which needs no belt. Swapped in
by model alternate textures (the mod's meshes stay untouched), by each shape's index in the WINNING mesh:
EBONWRAITH - HDT SMP Patch must stay above the main mod in MO2 (its meshes order their shapes differently).

Writes the textures into the MO2 mod `Zenderal - Necromancers` (not committed) and belts.json (committed), which
01-build-records.py reads.

Usage:  python 04-build-belts.py   (then 01-build-records.py)
"""
import importlib.util
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
PS_TOOLS = os.path.join(REPO, 'src', 'ProphecySets', 'tools')
sys.path.insert(0, PS_TOOLS)
_spec = importlib.util.spec_from_file_location('ps_belt', os.path.join(PS_TOOLS, '04-build-belt.py'))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)                     # its painter: islands(), edge_distance(), value_noise(), winning()

B = chr(92)
OUT_MOD = os.path.join(P.tinker.MODS, 'Zenderal - Necromancers')
TEX = B.join(['Zenderal', 'Necromancers'])
JSON = os.path.join(HERE, 'belts.json')
M = B.join(['LeiteUHTDKmeshes', 'm'])
F = B.join(['LeiteUHTDKmeshes', 'f'])
GO = B.join(['LeiteUHTDKmeshes', 'go'])
# piece -> (reference mesh, every model of it, metal islands of the reference mesh's belt)
PIECES = {
    'Tunic': (f'{M}{B}darkknighttunicM_0.nif', [f'{M}{B}darkknighttunicM_0.nif', f'{F}{B}darkknighttunicF_0.nif',
                                               f'{GO}{B}tunicgo.nif'], set()),
    'Mail': (f'{M}{B}darkknighmailM_0.nif', [f'{M}{B}darkknighmailM_0.nif', f'{F}{B}darkknighmailf_0.nif',
                                             f'{GO}{B}mail_go.nif'], set()),
    'HalfPlate': (f'{M}{B}darkknighplateM_0.nif', [f'{M}{B}darkknighplateM_0.nif', f'{F}{B}darkknighplatef_0.nif',
                                                   f'{GO}{B}plate_go.nif'], set()),
    'Plate': (f'{M}{B}darklordarmorM_0.nif', [f'{M}{B}darklordarmorM_0.nif', f'{F}{B}darklordarmorF_0.nif',
                                              f'{GO}{B}lord_go.nif'], set()),
}
SIZE = 1024


def paint(piece, ref, models, metal_islands):
    isl, UV = P.islands(P.winning(ref))
    label = np.full((SIZE, SIZE), -1, np.int32)
    for j, tris in enumerate(isl):
        im = Image.new('L', (SIZE, SIZE), 0)
        d = ImageDraw.Draw(im)
        for t in tris:
            d.polygon([(UV[k, 0] % 1 * SIZE, UV[k, 1] % 1 * SIZE) for k in t], fill=255, outline=255)
        m = np.asarray(im) > 0
        label[m & (label < 0)] = j
    for rel in models:
        if rel == ref:
            continue
        other, ouv = P.islands(P.winning(rel))
        im = Image.new('L', (SIZE, SIZE), 0)
        d = ImageDraw.Draw(im)
        for tris in other:
            for t in tris:
                d.polygon([(ouv[k, 0] % 1 * SIZE, ouv[k, 1] % 1 * SIZE) for k in t], fill=255, outline=255)
        extra = (np.asarray(im) > 0) & (label < 0)
        label[extra] = 0
    covered = label >= 0
    metal = np.isin(label, list(metal_islands))
    leather = covered & ~metal
    dist_l = P.edge_distance(leather, 14)
    dist_m = P.edge_distance(metal, 6)
    grain = 0.55 * P.value_noise((SIZE, SIZE), 3, 1) + 0.3 * P.value_noise((SIZE, SIZE), 11, 2) + \
        0.15 * P.value_noise((SIZE, SIZE), 47, 3)
    shade = 0.78 + 0.34 * grain
    edge = np.clip(dist_l / 5.0, 0, 1)
    rgb = P.LEATHER[None, None, :] * (shade * (0.62 + 0.38 * edge))[..., None]
    along = (np.arange(SIZE)[:, None] + np.arange(SIZE)[None, :]) % 9 < 5
    stitch = leather & (np.abs(dist_l - 7) < 0.6) & along
    rgb[stitch] = P.STITCH * (0.85 + 0.2 * grain[stitch, None])
    brushed = 0.85 + 0.15 * P.value_noise((SIZE, SIZE), 2, 4)
    bevel = np.clip(dist_m / 3.0, 0, 1)
    rgb_m = P.SILVER[None, None, :] * (brushed * (0.55 + 0.45 * bevel))[..., None]
    rgb = np.where(metal[..., None], rgb_m, rgb)
    rgb[~covered] = P.LEATHER * 0.8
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
        rel = f'{TEX}{B}Belt{piece}_{kind}.dds'
        P.sr.write_texture(arr.astype(np.float32), os.path.join(OUT_MOD, 'textures', *rel.split(B)), 'BC7_UNORM')
        rels[kind] = rel
    shapes = {}
    for rel in models:
        hit = [sh for sh in P.tinker.geometry(P.winning(rel)) if P.CC in sh['textures'].get('diffuse', '').lower()]
        assert len(hit) == 1, (rel, len(hit))
        if rel.endswith('_0.nif'):                  # the records name the weight-0 mesh: its weight-1 twin must agree
            twin = [(sh['name'], sh['index']) for sh in P.tinker.geometry(P.winning(rel[:-6] + '_1.nif'))
                    if P.CC in sh['textures'].get('diffuse', '').lower()]
            assert twin == [(hit[0]['name'], hit[0]['index'])], (rel, 'weight twins differ', twin)
        shapes[rel.lower()] = dict(name=hit[0]['name'], index=hit[0]['index'])
    print(f'  {piece:10} {len(isl):2} islands, {100 * covered.mean():4.1f}% of the texture, '
          f'{100 * metal.sum() / max(covered.sum(), 1):4.1f}% metal; ' +
          ', '.join(f'{os.path.basename(r)} {s["name"]}#{s["index"]}' for r, s in shapes.items()))
    return dict(diffuse=rels['d'], normal=rels['n'], envmask=rels['m'], env=P.ENV, models=shapes)


def main():
    shutil.rmtree(os.path.join(OUT_MOD, 'textures', *TEX.split(B)), ignore_errors=True)
    out = {piece: paint(piece, *spec) for piece, spec in PIECES.items()}
    with open(JSON, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1)
        fh.write('\n')
    print('->', JSON)


if __name__ == '__main__':
    main()
