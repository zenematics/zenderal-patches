"""Shared mesh helpers for Prophecy's wind effects (tools/17 Twister's twist, tools/19 Gust's stream ribbons; 2026-12-27).

- blank_nif(): a fresh SE nif (BS 100) with one BSFadeNode root carrying BSXFlags Animated, for meshes built from scratch.
- helix(): a ribbon wound round an axis (the hand art's wind streaks, tools/15, were bent round the hand the same way).
- add_fx_shape(): a BSTriShape with a BSEffectShaderProperty (two-sided, vertex colours + alpha, the texture's colour
  tinted by the emissive) and, when `scroll` is given, a LONE BSEffectShaderPropertyFloatController that slides the
  texture's U or V offset once a period, so the wind flows without a controller manager or sequence. The vertex
  descriptor is the one the game's own effect shapes carry (positions, UVs, normals, tangents, colours): tools/19 asserts
  it against the spriggan spray's tube."""
import math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'StingAndRise', 'tools')); import nifse  # noqa: E402

DESC = 0x0003B00007650408          # pos, uv, normal, tangent + bitangent, colour (the spriggan spray's Cylinder09)
WIND_TEX = 'textures\\effects\\DarkSwirlStripParts.dds'   # four streaks, one a row
U_OFFSET, V_OFFSET = 6, 8          # EffectShaderControlledVariable


def blank_nif(root_name, bsx=0x1):
    """Header + root BSFadeNode (flags 0xE, identity) + BSXFlags(bsx); parsed back through nifse so add_block works."""
    strings = [root_name.encode(), b'BSX']
    root = (struct.pack('<iIii', 0, 1, 1, -1) + struct.pack('<I', 0xE) + struct.pack('<3f', 0, 0, 0) +
            struct.pack('<9f', 1, 0, 0, 0, 1, 0, 0, 0, 1) + struct.pack('<fi', 1.0, -1) + struct.pack('<II', 0, 0))
    bsxb = struct.pack('<iI', 1, bsx)
    blocks, types = [root, bsxb], ['BSFadeNode', 'BSXFlags']
    out = bytearray(b'Gamebryo File Format, Version 20.2.0.7\n')
    out += struct.pack('<IBII', 0x14020007, 1, 12, len(blocks)) + struct.pack('<I', 100) + b'\0\0\0'
    out += struct.pack('<H', len(types))
    for t in types:
        out += struct.pack('<I', len(t)) + t.encode()
    out += struct.pack('<%dH' % len(blocks), *range(len(blocks))) + struct.pack('<%dI' % len(blocks), *[len(b) for b in blocks])
    out += struct.pack('<II', len(strings), max(len(s) for s in strings))
    for s in strings:
        out += struct.pack('<I', len(s)) + s
    out += struct.pack('<I', 0)
    for b in blocks:
        out += b
    out += struct.pack('<Ii', 1, 0)
    return nifse.Nif(bytes(out))


def helix(axis, r0, r1, start, length, turns, width, phase=0.0, row=0, urep=2.0, segs=48, fade=0.18, bulge=0.0):
    """A ribbon wound `turns` times round `axis` ('z' upright, 'y' along a projectile) from `start` over `length`,
    radius r0 -> r1, `width` across (along the axis), texture row `row` of WIND_TEX repeated `urep` times, vertex alpha
    easing in and out over `fade` of the length."""
    pos, uv, nrm, tan, bit, col = [], [], [], [], [], []
    for s in range(segs + 1):
        t = s / segs
        a = phase + 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t + bulge * math.sin(math.pi * t)   # bulge: a barrel, widest in the middle
        along = start + length * t
        radial = (math.cos(a), math.sin(a))
        for v in (0.0, 0.5, 1.0):
            off = width * (0.5 - v)
            if axis == 'z':
                p = (r * radial[0], r * radial[1], along + off); nn = (radial[0], radial[1], 0.0); tt = (-radial[1], radial[0], 0.0); bb = (0.0, 0.0, 1.0)
            else:
                p = (r * radial[0], along + off, r * radial[1]); nn = (radial[0], 0.0, radial[1]); tt = (-radial[1], 0.0, radial[0]); bb = (0.0, 1.0, 0.0)
            pos.append(p); uv.append((urep * t, (row + 0.04 + 0.92 * v) / 4)); nrm.append(nn); tan.append(tt); bit.append(bb)
            col.append((255, 255, 255, int(255 * min(1.0, t / fade, (1 - t) / fade))))
    tris = []
    for s in range(segs):
        for v in range(2):
            a = s * 3 + v
            tris += [(a, a + 1, a + 3), (a + 1, a + 4, a + 3)]
    return (np.array(pos, float), np.array(uv, float), np.array(nrm, float), np.array(tan, float),   # float64: write_trishape copies to contiguous f4
            np.array(bit, float), np.array(col, np.uint8), np.array(tris, np.uint16))


def add_fx_shape(n, name, geom, tex, rgb, alpha, mult=1.0, scroll=None, desc=DESC, av_flags=0xE):
    """geom from helix(); scroll = (variable, seconds a texture length; negative runs the other way). Returns the shape index."""
    pos, uv, nrm, tan, bit, col, tris = geom
    ctl = -1
    if scroll:
        var, period = scroll
        data = n.add_block('NiFloatData', struct.pack('<2I', 2, 1) + struct.pack('<4f', 0.0, 0.0, abs(period), 1.0 if period > 0 else -1.0))
        itp = n.add_block('NiFloatInterpolator', struct.pack('<fi', 0.0, data))
        # NiTimeController: next, flags 0x48 (active, loop, compute scaled time), frequency, phase, start, stop, target; + interpolator, variable
        ctl = n.add_block('BSEffectShaderPropertyFloatController', struct.pack('<iH4fi', -1, 0x48, 1.0, 0.0, 0.0, abs(period), -1) + struct.pack('<iI', itp, var))
    sh = n.add_block('BSEffectShaderProperty', struct.pack('<iIi', -1, 0, ctl) + struct.pack('<2I', 0x80000008, 0x30) +      # Z test, vertex alpha; two-sided, vertex colours
                     struct.pack('<4f', 0, 0, 1, 1) + struct.pack('<I', len(tex)) + tex.encode() +
                     struct.pack('<I', 0xFF03) + struct.pack('<4f', 1, 1, 1, 1) + struct.pack('<4f', *rgb, alpha) +
                     struct.pack('<2f', mult, 0.0) + struct.pack('<I', 0))
    if ctl >= 0:
        struct.pack_into('<i', n.blocks[ctl], 22, sh)
    al = n.add_block('NiAlphaProperty', struct.pack('<iIiHB', -1, 0, -1, 0x10ED, 128))
    return n.add_block('BSTriShape', nifse.write_trishape(n.add_string(name), av_flags, (np.zeros(3), np.eye(3), 1.0), desc,
                                                          pos, uv, nrm, tan, bit, col, tris, sh, al))


def attach(n, node, shapes):
    _, children = nifse.node_children(n.blocks[node])
    n.blocks[node] = nifse.set_children(n.blocks[node], list(children) + list(shapes))
