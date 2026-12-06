"""Vyn's terrain height at a point, from the serialized LAND (VHGT) in reference/base: FS's cell first, base
Enderal's where FS's override carries no LAND. Decoding checked: every cell's edge matches its neighbour's exactly.

The list's landscape mods are not read: this is base Enderal's ground. Used with the navmesh (camps.json heights):
a big flat navmesh triangle cuts under the terrain's bulges, and a navmesh far above the terrain stands on a rock
or a ruin, so the ground under a point is the higher of the two (build_ritual.sigil_prop)."""
import math
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ROOTS = [os.path.join(REPO, 'reference', 'base', 'Skyrim', 'Worldspaces', 'Vyn - 001D3C_Skyrim.esm'),
         os.path.join(REPO, 'reference', 'base', 'EnderalFS', 'Worldspaces', 'Vyn - 001D3C_Skyrim.esm')]
CELL = 4096.0
STEP = CELL / 32


def index():
    out = {}
    for root in ROOTS:
        assert os.path.isdir(root), root
        for dp, _, fn in os.walk(root):
            if 'RecordData.yaml' in fn and dp != root:
                with open(os.path.join(dp, 'RecordData.yaml'), encoding='utf-8') as fh:
                    head = fh.read(600)
                m = re.search(r'Grid:\s*\n\s*Point: (-?\d+), (-?\d+)', head)
                if m:      # ROOTS in load order: the later plugin's cell goes first
                    out.setdefault((int(m.group(1)), int(m.group(2))), []).insert(0, os.path.join(dp, 'RecordData.yaml'))
    return out


def heights(path):
    """The cell's 33 x 33 vertex heights (rows south to north, columns west to east), or None without LAND."""
    text = open(path, encoding='utf-8').read()
    m = re.search(r'VertexHeightMap:\s*\n\s*Offset: ([-\d.Ee+]+)\s*\n\s*HeightMap:\s*\n((?:\s*- \[[^\]]*\]\s*\n){33})', text)
    if not m:
        return None
    rows = [[int(v) for v in r.split(',')] for r in re.findall(r'\[([^\]]*)\]', m.group(2))]
    assert len(rows) == 33 and all(len(r) == 33 for r in rows), path
    g = np.array(rows, np.int64)
    g = np.where(g > 127, g - 256, g)
    h = np.zeros((33, 33))
    acc = float(m.group(1))
    for y in range(33):
        acc += g[y, 0]
        run = acc
        h[y, 0] = run
        for x in range(1, 33):
            run += g[y, x]
            h[y, x] = run
    return h * 8.0


class Terrain:
    def __init__(self):
        self.idx = index()
        self.cache = {}

    def cell(self, cx, cy):
        if (cx, cy) not in self.cache:
            h = None
            for p in self.idx.get((cx, cy), ()):
                h = heights(p)
                if h is not None:
                    break
            self.cache[(cx, cy)] = h
        return self.cache[(cx, cy)]

    def z(self, x, y):
        """Height at (x, y), bilinear in its 128-unit quad (the engine draws two triangles: on rough ground they
        part from this by a few units), or None where no LAND is known."""
        cx, cy = math.floor(x / CELL), math.floor(y / CELL)
        h = self.cell(cx, cy)
        if h is None:
            return None
        u, v = (x - cx * CELL) / STEP, (y - cy * CELL) / STEP
        i, j = min(int(u), 31), min(int(v), 31)
        fu, fv = u - i, v - j
        return (h[j, i] * (1 - fu) * (1 - fv) + h[j, i + 1] * fu * (1 - fv) + h[j + 1, i] * (1 - fu) * fv
                + h[j + 1, i + 1] * fu * fv)
