r"""Morala's Spore Growth mesh, lit in her own green (curator, 2026-11-29, recording 17:39: "make the Spore Growths glow").

The growth ACTI (tools/07, ZFW_LB_Growth) had used Enderal's NQ07 copy of Blackreach's tiny mushroom straight from
E - Meshes.bsa (byte for byte vanilla's Clutter\Blackreach\BlackreachTinyMushroom01.nif: a multilayer crystal stalk
under an effect-shader halo, and a cluster of glow-mapped caps whose glow shader is emissive cyan x 2 - luminous in
Blackreach's dark, washed out in the pale fog of the wood: the recording shows grey-white blobs). This writes our own
copy, meshes\Zenderal\FogWood\SporeGrowth.nif, into Patch Collection with the three shader blocks' emissive colour set
to MANIFEST_COLORS['Morala'] (#60E080, the green of her manifest light and of the growth light placed with each
growth) and the caps' emissive multiple raised: the mesh itself reads as a green glow, the LIGH ZFW_LB_GrowthLight
(tools/07) lights the ground and the fog round it.

A byte patch, not a PyNifly rewrite (PyNifly drops a mesh's Prn / NiAVObject flags; CLAUDE.md): the NIF header's block
table gives each block's offset and size, and a BSLightingShaderProperty's emissive colour + multiple sit at a fixed
offset after its texture-set ref (shader type, name, extra data list, controller, two flag words, UV offset/scale,
texture set: 44 + 4 x extra-data count bytes in), a BSEffectShaderProperty's after its source texture string, clamp
mode and four falloff floats. Every field is read back before it is written and asserted equal to the known vanilla
value, then the written file is read with PyNifly and asserted. Rerun after a Patch Collection rebuild drops the file;
the model path lives in tools/07 (GROWTH_MESH) too.

PG Patcher: the mesh's textures (Blackreach mushroom / Azura crystal) have no parallax or PBR set in the list, so a PG
rerun leaves it alone; if one ever patches it, add meshes\Zenderal\FogWood\* to PGPatcher's blocklist (settings.json).
"""
import os, sys, json, struct, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8'))
DATA = os.path.join(TOOLS['gameRoot'], 'Data')
MODS = TOOLS['modsDir'] if os.path.isabs(TOOLS['modsDir']) else os.path.join(TOOLS['modlistRoot'], TOOLS['modsDir'])
DEPLOY = os.path.join(MODS, 'Zenderal - Patch Collection')
GROWTH_MESH = r'Zenderal\FogWood\SporeGrowth.nif'                # = tools/07's GROWTH_MESH
SOURCE = 'meshes' + chr(92) + r'enderal\forgottenstories\quest\fs_nq07\blackreachtinymushroom01.nif'
SOURCE_BSA = 'E - Meshes.bsa'
GREEN = (0x60 / 255.0, 0xE0 / 255.0, 0x80 / 255.0)             # MANIFEST_COLORS['Morala'] '#0060E080'

# (block type, shape it lights, vanilla emissive colour, vanilla multiple) -> (new colour, new multiple)
PATCH = {
    ('BSEffectShaderProperty', 'halo'):   ((0.212, 1.000, 0.714), 1.21, GREEN, 1.5),   # the soft halo over the crystal
    ('BSLightingShaderProperty', 11):     ((0.082, 0.314, 0.400), 0.50, (0.15, 0.50, 0.25), 1.0),   # type 11 multilayer: the crystal stalk
    ('BSLightingShaderProperty', 2):      ((0.212, 0.992, 1.000), 2.00, GREEN, 4.0),   # type 2 glow: the caps (glow-mapped)
}


def bsa_module():
    spec = importlib.util.spec_from_file_location('_bsa', os.path.join(ROOT, 'src', 'Prophecy', 'tools', '_bsa.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def source_bytes():
    _bsa = bsa_module()
    data, listing = _bsa.listing(os.path.join(DATA, SOURCE_BSA))
    assert SOURCE in listing, SOURCE + ' not in ' + SOURCE_BSA
    return _bsa.read(data, listing[SOURCE])


def header(d):
    """(types, block type index, block sizes, offset of block 0) from the NIF header."""
    i = d.index(b'\n') + 1
    ver, = struct.unpack_from('<I', d, i); i += 4
    i += 1                                                       # endian
    i += 4                                                       # user version
    nb, = struct.unpack_from('<I', d, i); i += 4
    bsv, = struct.unpack_from('<I', d, i); i += 4
    assert ver == 0x14020007 and bsv == 100, (hex(ver), bsv)
    for _ in range(3):                                           # author, process script, export script
        i += 1 + d[i]
    nbt, = struct.unpack_from('<H', d, i); i += 2
    types = []
    for _ in range(nbt):
        ln, = struct.unpack_from('<I', d, i); i += 4
        types.append(d[i:i + ln].decode('latin1')); i += ln
    idx = list(struct.unpack_from('<%dH' % nb, d, i)); i += 2 * nb
    sizes = list(struct.unpack_from('<%dI' % nb, d, i)); i += 4 * nb
    ns, = struct.unpack_from('<I', d, i); i += 4
    i += 4                                                       # max string length
    for _ in range(ns):
        ln, = struct.unpack_from('<I', d, i); i += 4 + ln
    i += 4                                                       # groups
    return types, idx, sizes, i


def emissive_offset(d, kind, off):
    """Byte offset of the emissive colour (3 or 4 floats, then the multiple) inside a shader block at `off`;
    returns (offset, colour float count, shader type or 'halo')."""
    if kind == 'BSLightingShaderProperty':
        st, _name, ne = struct.unpack_from('<IiI', d, off)
        q = off + 12 + 4 * ne + 4                                # extra data refs, controller
        q += 8 + 16                                              # flags 1/2, UV offset + scale
        q += 4                                                   # texture set
        return q, 3, st
    _name, ne = struct.unpack_from('<iI', d, off)
    q = off + 8 + 4 * ne + 4
    q += 8 + 16
    ln, = struct.unpack_from('<I', d, q); q += 4 + ln            # source texture
    q += 4                                                       # clamp mode
    q += 16                                                      # falloff start/stop angle, start/stop opacity
    return q, 4, 'halo'


def close(a, b, eps=0.002):
    return all(abs(x - y) < eps for x, y in zip(a, b))


def patch(d):
    types, idx, sizes, off = header(d)
    out = bytearray(d)
    done = set()
    for b, (t, sz) in enumerate(zip(idx, sizes)):
        kind = types[t]
        if kind in ('BSLightingShaderProperty', 'BSEffectShaderProperty'):
            q, n, st = emissive_offset(d, kind, off)
            key = (kind, st)
            assert key in PATCH and key not in done, (key, 'block', b)
            old_col, old_mult, new_col, new_mult = PATCH[key]
            col = struct.unpack_from('<%df' % n, d, q)
            mult, = struct.unpack_from('<f', d, q + 4 * n)
            assert close(col[:3], old_col) and abs(mult - old_mult) < 0.005, (key, col, mult)
            new = tuple(new_col) + ((col[3],) if n == 4 else ())
            struct.pack_into('<%df' % n, out, q, *new)
            struct.pack_into('<f', out, q + 4 * n, new_mult)
            done.add(key)
            print('  block %2d %-24s type %-4s emissive %s x %.2f -> %s x %.2f' % (
                b, kind, st, tuple(round(c, 3) for c in col[:3]), mult, tuple(round(c, 3) for c in new_col), new_mult))
        off += sz
    assert off == len(d) - 8 or off == len(d), (off, len(d))    # the footer (roots list) follows the last block
    assert done == set(PATCH), done
    return bytes(out)


def readback(path):
    sys.path.insert(0, TOOLS['pynifly'])
    from pyn.pynifly import NifFile
    nif = NifFile(path)
    seen = {}
    for sh in nif.shapes:
        p = sh.shader.properties
        seen[sh.name] = (tuple(round(c, 3) for c in tuple(p.Emissive_Color)[:3]), round(float(p.Emissive_Mult), 2))
    return seen


def main():
    raw = source_bytes()
    print('source %s (%d bytes) from %s' % (SOURCE, len(raw), SOURCE_BSA))
    out = patch(raw)
    assert len(out) == len(raw)
    changed = sum(1 for a, b in zip(raw, out) if a != b)
    assert 0 < changed <= 3 * 20, changed
    dest = os.path.join(DEPLOY, 'meshes', *GROWTH_MESH.split(chr(92)))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'wb').write(out)
    seen = readback(dest)
    print('PyNifly reads', seen)
    caps = [v for k, v in seen.items() if k.endswith(':11')]
    assert caps and close(caps[0][0], GREEN) and caps[0][1] == 4.0, caps
    print('wrote %s (%d bytes changed)' % (dest, changed))
    return 0


if __name__ == '__main__':
    sys.exit(main())
