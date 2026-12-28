"""Remove Small Rocks (Nexus 8733) hides the small ground rocks with a fully transparent 4x4 DXT1
texture. Bottled Shaders 2.0's grass path drew them as solid black shapes (2026-12-07), so this
writes copies of its three rock-grass meshes whose triangles are all degenerate (0,0,0): same
blocks, same counts, nothing to rasterise. Output: the MO2 mod below, which must outrank
Remove Small Rocks."""
import os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'StingAndRise', 'tools'))
import nifse

SRC = 'E:/Zenderal/mods/Remove Small Rocks/meshes/landscape/grass'
DST = 'E:/Zenderal/mods/Zenderal - Remove Small Rocks Fix/meshes/landscape/grass'
NAMES = ['rockgrass01.nif', 'rockgrasssnowobj01.nif', 'rockgrasswater01.nif']

os.makedirs(DST, exist_ok=True)
for name in NAMES:
    data = open(os.path.join(SRC, name), 'rb').read()
    nif = nifse.Nif(data)
    shapes = nif.find('BSTriShape')
    assert shapes, name
    for k in shapes:
        b = nif.blocks[k]
        o = nifse.av_fields(b)['end']
        desc = struct.unpack_from('<Q', b, o + 28)[0]
        ntri, nvert, dsize = struct.unpack_from('<HHI', b, o + 36)
        _, _, vs = nifse._layout(desc)
        assert dsize == nvert * vs + ntri * 6 and ntri > 0, (name, ntri, nvert, dsize)
        p = o + 44 + nvert * vs
        b[p:p + ntri * 6] = bytes(ntri * 6)
        print(name, 'shape', k, ntri, 'triangles made degenerate')
    out = nif.tobytes()
    assert len(out) == len(data), name
    assert nifse.Nif(out)  # reparses
    open(os.path.join(DST, name), 'wb').write(out)
print('wrote', DST)
