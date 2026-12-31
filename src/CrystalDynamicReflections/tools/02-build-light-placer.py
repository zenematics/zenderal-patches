r"""Light Placer config for `Zenderal - Crystal Reflections`: the crystals light the ground around them.

Why (2026-12-09, curator): "they don't emit an actual glow to the ground texture". A glowing (emissive)
material never casts light in Skyrim; only light references do. The list runs po3's Light Placer (+ CS Light's
configs), which attaches lights to every placed copy of a mesh from `LightPlacer/**.json`. This writes
`LightPlacer/Zenderal/Crystals.json`: one light per crystal mesh built by `01`, at the crystal shapes' centre
(x, y) and 40% of their height, in the crystal's colour (the mean of its `00` interior), radius from the
crystal's size. The light also gives neighbouring crystal faces real specular highlights (glossiness 187),
which is what reads as glass at night.

Format copied from CS Light's configs (`MagicLightWhite01 012FD6`, a base light Enderal keeps; models without
`meshes\`). Run after 01 (it reads the built meshes).

Usage:  python 02-build-light-placer.py
"""
import glob
import importlib.util
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'HorseCloakFluffFix', 'tools'))
from nif import Nif, Reader  # noqa: E402

_spec = importlib.util.spec_from_file_location('m01', os.path.join(HERE, '01-build-crystal-meshes.py'))
m01 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m01)

Z = 'E:/Zenderal'
ROOT = f'{Z}/mods/{m01.MOD}'
OUT = os.path.join(ROOT, 'LightPlacer', 'Zenderal', 'Crystals.json')

# Light colour per interior (0-255), from tools/00's interior means, slightly desaturated toward white
# so the ground keeps some of its own colour.
COLOURS = {
    'pnk': (225, 120, 245),
    'grn': (90, 230, 140),
    'red': (250, 110, 100),
    'prp': (195, 130, 250),
    'azr': (90, 200, 235),
}
FADE = 0.45                     # intensity (round 15: 1.6 blew the clusters out white)
RADIUS_PER_UNIT = 1.6           # x the crystal's largest horizontal extent
RADIUS_MIN, RADIUS_MAX = 140, 420
MIN_SIZE = 12                   # crystals smaller than this (loose shard bits) get no light
HEIGHT_FRAC = 0.4


def crystal_shapes(nif):
    """BSTriShapes whose shader is a crystal MLP shader built by 01 -> [(shape, inner suffix)]."""
    shaders = {}
    for i, (t, p, _) in enumerate(nif.blocks):
        if t != 'BSLightingShaderProperty':
            continue
        r = Reader(nif.data, p)
        if r.take('I') not in (1, 2, 11):   # round 15: crystals are type 1
            continue
        r.skip(4)
        r.skip(4 * r.take('I'))
        r.skip(4 + 4 + 4 + 16)
        ts = r.take('i')
        if ts < 0:
            continue
        tex = m01.textures(nif, ts)
        if len(tex) > 6 and b'crystalinner_' in tex[6][1].lower():
            shaders[i] = tex[6][1].decode('latin1').lower()[-7:-4]
        elif tex and b'crystalskin_' in tex[0][1].lower():
            shaders[i] = tex[0][1].decode('latin1').lower()[-7:-4]   # round 19: tools/00's skins
        elif tex and tex[0][1].decode('latin1').lower() in m01.INNER \
                :   # any inner layer (round 21: the atronach ice)
            # 01's INNER_IS_DIFFUSE (round 14): the inner layer is the crystal's own diffuse.
            shaders[i] = m01.INNER[tex[0][1].decode('latin1').lower()]
    return [(sh, shaders[sh['shader']]) for sh in nif.shapes() if sh['shader'] in shaders and sh['vdata']]


def main():
    entries = {}
    lit = skipped = 0
    for f in sorted(glob.glob(os.path.join(ROOT, 'meshes', '**', '*.nif'), recursive=True)):
        nif = Nif(f)
        pts, sufs = [], []
        for sh, suf in crystal_shapes(nif):
            v = nif.positions(sh)
            pts.append(sh['t'] + sh['s'] * (v @ sh['R'].T))
            sufs.append(suf)
        if not pts:
            continue
        p = np.concatenate(pts)
        lo, hi = p.min(0), p.max(0)
        size = float(max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]))
        if size < MIN_SIZE:
            skipped += 1
            continue
        centre = [round(float((lo[0] + hi[0]) / 2), 1), round(float((lo[1] + hi[1]) / 2), 1),
                  round(float(lo[2] + HEIGHT_FRAC * (hi[2] - lo[2])), 1)]
        suf = max(set(sufs), key=sufs.count)
        radius = int(min(RADIUS_MAX, max(RADIUS_MIN, RADIUS_PER_UNIT * max(hi[0] - lo[0], hi[1] - lo[1]))))
        rel = os.path.relpath(f, os.path.join(ROOT, 'meshes')).replace('/', '\\').lower()
        key = (suf, radius)
        entries.setdefault(key, []).append((rel, centre))
        lit += 1
    # One entry per mesh (each has its own point); grouped output keeps the file readable.
    out = []
    for (suf, radius), items in sorted(entries.items()):
        for rel, centre in items:
            out.append({
                'lights': [{
                    'data': {'flags': 'PortalStrict|Linear', 'color': list(COLOURS[suf]), 'fade': FADE,
                             'light': 'MagicLightWhite01', 'radius': radius},
                    'points': [centre],
                }],
                'models': [rel],
            })
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=2)
    print(f'{lit} crystal meshes lit, {skipped} too small; {OUT}')


if __name__ == '__main__':
    main()
