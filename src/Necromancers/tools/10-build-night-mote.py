"""Zen's mote of night (stage 2, ZNC_MoteOfNight 0xE91): a black mote of light, written into the Necromancers MO2 mod
(not committed; rerun after a mod-folder rebuild).

  meshes\\Zenderal\\Necromancers\\NightMote.nif
  textures\\Zenderal\\Necromancers\\NightMoteCorona.dds    its corona's palette

The curator (2026-12-05), after the 18:04 build's Black Stone: "the Black mote is just a black colored crystal, it
needs to be a black mote of light". Before that the night mote was the Boethiah shrine's orb, which read as one more
white mote. Every glow in those meshes is ADDITIVE (NiAlphaProperty src SRC_ALPHA, dst ONE), and additive blending
can only brighten; a dark core alone (the Black Stone smoke's way: normal blending 0x10ED) vanishes against the dark
hall (preview, 2026-12-05). So: a black sun. The white motes' own mesh (Magelight's ball,
meshes\\magic\\lightspellprojectile.nif: same shapes, size and scale), with

  * the flash (FXBrightFash01, alpha = the star) black on normal blending: the black core;
  * the glow spot (FXGlowSpotLinear: solid alpha, its RGB the linear falloff) drawn through our corona palette
    (Greyscale_To_PaletteColor: colour by the texture's brightness), black where the texture is brightest (under the
    core: additive black adds nothing) and violet in a ring just outside it, so the core sits in a violet corona; the
    glow is shrunk to CORONA_SCALE (500 units across in the source: a halo that size reads, dark or violet, as a
    smudge on the hall) and taken off vertex alpha (the source fades the disc from 0.35 at its centre to 0 at its
    rim, which would dim the ring to a third; the palette fades it instead);
  * the swirls (DarkSwirls through the light spell palette) off the palette, tinted violet: violet wisps;
  * the two sparkle sprays (LightGlareRainbow) tinted violet.

Only the flash moves to a second NiAlphaProperty; every block not listed is the source's byte for byte (asserted).

The mote is touched with the activate key (curator 2026-12-06: "the dark mote needs to properly interacted with not
simply walked near"): the crosshair finds an activator only through its collision, so the root carries a havok sphere
of PICK_RADIUS on layer 15 (NONCOLLIDABLE), the way vanilla's harvestable flora (nirnroot, mountain flowers) and
Kagrumez's control gem volume do: the pick ray sees it, the player walks through it. The blocks are copied from those
meshes (the nirnroot's fixed rigid body and collision object, Kagrumez's sphere), only the shape link and radius
changed, and the root's BSXFlags gain Havok (2).

Usage:  python 10-build-night-mote.py [--out <dir>] [--corona-scale <s>]
"""
import argparse
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
TOOLS = json.load(open(os.path.join(REPO, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
DATA = TOOLS['gameDataDir']
DEPLOY = os.path.join(TOOLS['modsDir'], 'Zenderal - Necromancers')
TEXCONV = os.path.join(os.path.dirname(TOOLS['xedit']), 'Edit Scripts', 'Texconvx64.exe')
sys.path.insert(0, os.path.join(REPO, 'src', 'StingAndRise', 'tools'))
sys.path.insert(0, os.path.join(REPO, 'src', 'Prophecy', 'tools'))
import nifse  # noqa: E402
import _bsa  # noqa: E402

B = chr(92)
SRC = ('Skyrim - Meshes1.bsa', 'meshes' + B + 'magic' + B + 'lightspellprojectile.nif')
PICK_BODY = 'meshes' + B + 'plants' + B + 'floranirnroot01.nif'     # bhkRigidBody 3 (layer 15, fixed) + bhkCollisionObject 4
PICK_SPHERE = ('meshes' + B + 'dlc02' + B + 'dungeons' + B + 'dwemer' + B + 'animated' + B + 'dwekagrumezpanel01' + B +
               'kagrumezcontrolgemact01.nif')                         # bhkSphereShape 70 (c_ActivatableVolume)
PICK_RADIUS = 22.0               # units at scale 1 (x MOTE_BLACK_SCALE 1.5 in game): the corona's violet ring and a margin
HAVOK_SCALE = 69.99125           # SSE units per havok unit
LAYER_NONCOLLIDABLE = 15
BSX_HAVOK = 2
OUT_MESH = os.path.join('meshes', 'Zenderal', 'Necromancers', 'NightMote.nif')
OUT_PAL = os.path.join('textures', 'Zenderal', 'Necromancers', 'NightMoteCorona.dds')
PAL_PATH = 'textures' + B + 'Zenderal' + B + 'Necromancers' + B + 'NightMoteCorona.dds'   # as the nif names it
NORMAL_BLEND = 0x10ED            # blend on, src SRC_ALPHA (6), dst INV_SRC_ALPHA (7): the Black Stone smoke's
ADDITIVE = 0x100D                # blend on, src SRC_ALPHA, dst ONE: the source's
PALETTE_COLOR = 1 << 4           # SLSF1 Greyscale_To_PaletteColor
PALETTE_ALPHA = 1 << 5           # SLSF1 Greyscale_To_PaletteAlpha
VERTEX_ALPHA = 1 << 3            # SLSF1 Vertex_Alpha
BLACK = (0.0, 0.0, 0.0, 1.0)
WHITE = (1.0, 1.0, 1.0, 1.0)     # a palette shader's row is picked by its alpha: 1 = the full row
VIOLET = (0.55, 0.22, 1.0, 1.0)  # the night mote's light (ZNC_MoteOfNightGlow #682A9A) brightened for a glow
SPARK = (0.7, 0.4, 1.0, 1.0)
CORONA_SCALE = 0.3               # the glow spot: 500 -> 150 units across at 1.0 (x MOTE_BLACK_SCALE in game)
CORONA_PEAK = (0.85, 0.65, 1.0)  # the ring's crest: pale violet
CORONA_EDGE = (0.42, 0.12, 0.85)  # its falloff: deep violet
PAL_W, PAL_H = 128, 32

# the source's blocks, by what they are (asserted against their texture paths below)
GLOW, GLOW_SHADER = 3, 4         # FXGlowSpotLinear billboard
FLASH, FLASH_SHADER = 6, 7       # FXBrightFash01 billboard
SWIRL_SHADER = 11                # DarkSwirls + GradLightSpell
SPARK_SHADERS = (26, 42)         # LightGlareRainbow sprays
SRC_ALPHA_BLOCK = 5
GEOM_ALPHA_AT = 96               # BSTriShape: shader ref at 92, alpha ref at 96 (the source's layout, asserted)


def corona_palette():
    """RGBA, x = the glow texture's brightness (1 at the centre, falling linearly to 0 at the rim: radius =
    (1 - x) x 250 x CORONA_SCALE units), every row the same (the shader's alpha picks the row). Black over the core
    (x > 0.92: under the star's solid centre, r < 6 at 1.0), a violet ring peaking at x 0.81 (r 14: the star's soft
    edge, alpha 1 to r 5.5, 0.5 at r 9.6), a faint violet haze fading to nothing at the disc's rim."""
    x = np.linspace(0.0, 1.0, PAL_W)
    ring = np.exp(-((x - 0.81) / 0.06) ** 2)
    haze = 0.25 * np.clip(x / 0.75, 0.0, 1.0) ** 1.6
    core = np.clip((0.94 - x) / 0.04, 0.0, 1.0)           # 1 below 0.90, 0 from 0.94: the star covers it
    v = np.clip(np.maximum(ring, haze) * core, 0.0, 1.0)
    mix = np.clip(ring, 0.0, 1.0)[:, None]
    rgb = (np.array(CORONA_EDGE)[None, :] * (1 - mix) + np.array(CORONA_PEAK)[None, :] * mix) * v[:, None]
    pal = np.concatenate([np.broadcast_to(rgb[None], (PAL_H, PAL_W, 3)),
                          np.ones((PAL_H, PAL_W, 1))], axis=-1)
    return pal


def _sized(b, p):
    n = struct.unpack_from('<I', b, p)[0]
    return b[p + 4:p + 4 + n].decode('latin1'), p + 4 + n


def parse_effect(b):
    """SSE BSEffectShaderProperty: the fields this tool reads or writes, with their offsets."""
    p = 4
    nextra = struct.unpack_from('<I', b, p)[0]
    p += 4 + 4 * nextra + 4
    f = {'_flags': p}
    f['flags1'], f['flags2'] = struct.unpack_from('<II', b, p)
    p += 8 + 16
    f['source'], p = _sized(b, p)
    p += 4 + 16
    f['_color'] = p
    f['color'] = struct.unpack_from('<4f', b, p)
    p += 16
    f['_mult'] = p
    f['mult'] = struct.unpack_from('<f', b, p)[0]
    p += 8
    f['_grey'] = p
    f['grey'], p = _sized(b, p)
    assert p == len(b), ('BSEffectShaderProperty layout', p, len(b))
    return f


def set_effect(b, color=None, mult=None, flags1=None, grey=None):
    f = parse_effect(b)
    b = bytearray(b)
    if color is not None:
        struct.pack_into('<4f', b, f['_color'], *color)
    if mult is not None:
        struct.pack_into('<f', b, f['_mult'], mult)
    if flags1 is not None:
        struct.pack_into('<I', b, f['_flags'], flags1)
    if grey is not None:
        enc = grey.encode('latin1')
        b = b[:f['_grey']] + struct.pack('<I', len(enc)) + enc + b[f['_grey'] + 4 + len(f['grey'].encode('latin1')):]
    parse_effect(bytes(b))
    return bytearray(b)


def alpha_at(b):
    nextra = struct.unpack_from('<I', b, 4)[0]
    return 12 + 4 * nextra


def pick_templates():
    """The vanilla blocks the pick volume is copied from: (rigid body, collision object, sphere)."""
    body = coll = sphere = None
    for bsa in ('Skyrim - Meshes0.bsa', 'Skyrim - Meshes1.bsa'):
        data, listing = _bsa.listing(os.path.join(DATA, bsa))
        if PICK_BODY in listing:
            f = nifse.Nif(_bsa.read(data, listing[PICK_BODY]))
            assert f.btype(3) == 'bhkRigidBody' and f.btype(4) == 'bhkCollisionObject', PICK_BODY
            rb = bytes(f.blocks[3])
            assert rb[4] == LAYER_NONCOLLIDABLE and rb[224] == 5, ('nirnroot body: layer 15, fixed', rb[4], rb[224])
            assert struct.unpack_from('<4f', rb, 52) == (0.0, 0.0, 0.0, 0.0), 'nirnroot body translation'
            body, coll = rb, bytes(f.blocks[4])
        if PICK_SPHERE in listing:
            f = nifse.Nif(_bsa.read(data, listing[PICK_SPHERE]))
            assert f.btype(70) == 'bhkSphereShape' and len(f.blocks[70]) == 8, PICK_SPHERE
            assert f.blocks[71][4] == LAYER_NONCOLLIDABLE, 'Kagrumez volume layer'
            sphere = bytes(f.blocks[70])
    assert body and coll and sphere, 'pick templates not found'
    return body, coll, sphere


def add_pick(n, body, coll, sphere):
    """The pick volume on the root (the docstring's last paragraph); returns the new blocks' indices."""
    sh = bytearray(sphere)
    struct.pack_into('<f', sh, 4, PICK_RADIUS / HAVOK_SCALE)
    shape_k = n.add_block('bhkSphereShape', bytes(sh))
    rb = bytearray(body)
    struct.pack_into('<i', rb, 0, shape_k)
    body_k = n.add_block('bhkRigidBody', bytes(rb))
    co = bytearray(coll)
    flags = struct.unpack_from('<H', co, 4)[0]
    struct.pack_into('<i', co, 0, 0)
    struct.pack_into('<i', co, 6, body_k)
    coll_k = n.add_block('bhkCollisionObject', bytes(co))
    root = bytearray(n.blocks[0])
    at = nifse.av_fields(root)['coll']
    assert struct.unpack_from('<i', root, at)[0] == -1, 'the root already has collision'
    struct.pack_into('<i', root, at, coll_k)
    n.blocks[0] = root
    nextra = struct.unpack_from('<I', root, 4)[0]
    bsx = [e for e in struct.unpack_from('<%di' % nextra, root, 8) if n.btype(e) == 'BSXFlags']
    assert len(bsx) == 1, 'BSXFlags'
    x = bytearray(n.blocks[bsx[0]])
    struct.pack_into('<I', x, 4, struct.unpack_from('<I', x, 4)[0] | BSX_HAVOK)
    n.blocks[bsx[0]] = x
    return {'shape': shape_k, 'body': body_k, 'coll': coll_k, 'bsx': bsx[0], 'flags': flags}


def build(src_bytes, corona_scale=CORONA_SCALE, pick_blocks=None):
    pick_blocks = pick_blocks or pick_templates()
    n = nifse.Nif(src_bytes)
    before = [bytes(b) for b in n.blocks]
    want = {GLOW_SHADER: 'FXGlowSpotLinear', FLASH_SHADER: 'FXBrightFash01', SWIRL_SHADER: 'DarkSwirls',
            SPARK_SHADERS[0]: 'LightGlareRainbow', SPARK_SHADERS[1]: 'LightGlareRainbow'}
    for k, name in want.items():
        assert n.btype(k) == 'BSEffectShaderProperty' and name.lower() in parse_effect(n.blocks[k])['source'].lower(), k
    assert n.btype(SRC_ALPHA_BLOCK) == 'NiAlphaProperty'
    a = n.blocks[SRC_ALPHA_BLOCK]
    assert struct.unpack_from('<H', a, alpha_at(a))[0] == ADDITIVE
    for geom, shader in ((GLOW, GLOW_SHADER), (FLASH, FLASH_SHADER)):
        assert n.btype(geom) == 'BSTriShape'
        assert struct.unpack_from('<ii', n.blocks[geom], GEOM_ALPHA_AT - 4) == (shader, SRC_ALPHA_BLOCK), geom
    t, R, s = nifse.transform(n.blocks[GLOW])
    assert np.allclose(t, 0) and np.allclose(R, np.eye(3)) and s == 1.0, 'glow transform'
    # the black core on its own alpha property (normal blending)
    dark = bytearray(a)
    struct.pack_into('<H', dark, alpha_at(dark), NORMAL_BLEND)
    dark_k = n.add_block('NiAlphaProperty', bytes(dark))
    struct.pack_into('<i', n.blocks[FLASH], GEOM_ALPHA_AT, dark_k)
    n.blocks[FLASH_SHADER] = set_effect(n.blocks[FLASH_SHADER], color=BLACK, mult=1.0)
    # the corona: the glow spot shrunk, its colour from our palette (additive, as the source)
    n.blocks[GLOW] = nifse.set_transform(n.blocks[GLOW], t, R, corona_scale)
    g = parse_effect(n.blocks[GLOW_SHADER])
    n.blocks[GLOW_SHADER] = set_effect(n.blocks[GLOW_SHADER], color=WHITE, mult=1.0,
                                       flags1=(g['flags1'] | PALETTE_COLOR) & ~PALETTE_ALPHA & ~VERTEX_ALPHA,
                                       grey=PAL_PATH)
    s = parse_effect(n.blocks[SWIRL_SHADER])
    n.blocks[SWIRL_SHADER] = set_effect(n.blocks[SWIRL_SHADER], color=VIOLET, mult=1.6,
                                        flags1=s['flags1'] & ~PALETTE_COLOR)
    for k in SPARK_SHADERS:
        n.blocks[k] = set_effect(n.blocks[k], color=SPARK, mult=1.0)
    changed = {GLOW, FLASH, GLOW_SHADER, FLASH_SHADER, SWIRL_SHADER} | set(SPARK_SHADERS)
    for k, old in enumerate(before):
        if k not in changed:
            assert bytes(n.blocks[k]) == old, ('block changed', k)
    pick = add_pick(n, *pick_blocks)
    root_changed = {0, pick['bsx']}
    for k, old in enumerate(before):
        if k in root_changed or k in changed:
            continue
        assert bytes(n.blocks[k]) == old, ('block changed by the pick volume', k)
    out = n.tobytes()
    # read it back
    r = nifse.Nif(out)
    assert len(r.blocks) == len(before) + 4
    rr = r.blocks[0]
    assert struct.unpack_from('<i', rr, nifse.av_fields(rr)['coll'])[0] == pick['coll']
    assert r.btype(pick['coll']) == 'bhkCollisionObject' and r.btype(pick['body']) == 'bhkRigidBody'
    assert r.btype(pick['shape']) == 'bhkSphereShape'
    assert struct.unpack_from('<iHi', r.blocks[pick['coll']], 0) == (0, pick['flags'], pick['body'])
    assert struct.unpack_from('<i', r.blocks[pick['body']], 0)[0] == pick['shape']
    assert r.blocks[pick['body']][4] == LAYER_NONCOLLIDABLE
    assert abs(struct.unpack_from('<f', r.blocks[pick['shape']], 4)[0] * HAVOK_SCALE - PICK_RADIUS) < 1e-3
    assert struct.unpack_from('<I', r.blocks[pick['bsx']], 4)[0] & BSX_HAVOK
    assert struct.unpack_from('<H', r.blocks[dark_k], alpha_at(r.blocks[dark_k]))[0] == NORMAL_BLEND
    assert struct.unpack_from('<i', r.blocks[FLASH], GEOM_ALPHA_AT)[0] == dark_k
    assert struct.unpack_from('<i', r.blocks[GLOW], GEOM_ALPHA_AT)[0] == SRC_ALPHA_BLOCK
    assert abs(nifse.transform(r.blocks[GLOW])[2] - corona_scale) < 1e-6
    gl = parse_effect(r.blocks[GLOW_SHADER])
    assert gl['grey'] == PAL_PATH and gl['flags1'] & PALETTE_COLOR and not gl['flags1'] & (PALETTE_ALPHA | VERTEX_ALPHA)
    assert parse_effect(r.blocks[FLASH_SHADER])['color'] == BLACK
    assert not parse_effect(r.blocks[SWIRL_SHADER])['flags1'] & PALETTE_COLOR
    return out


def write_palette(dst_dir):
    pal = corona_palette()
    tmp = tempfile.mkdtemp(prefix='nightmote_')
    try:
        png = os.path.join(tmp, 'NightMoteCorona.png')
        Image.fromarray((np.clip(pal, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(png)
        r = subprocess.run([TEXCONV, '-nologo', '-y', '-f', 'B8G8R8A8_UNORM', '-m', '1', '-o', tmp, png],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
        dst = os.path.join(dst_dir, OUT_PAL)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(tmp, 'NightMoteCorona.dds'), dst)
        back = np.asarray(Image.open(dst).convert('RGBA')).astype(float) / 255.0
        assert back.shape == pal.shape and np.abs(back - pal).max() < 2.5 / 255, 'palette read-back'
        return dst
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', help='write into this folder (Data layout) instead of the MO2 mod')
    ap.add_argument('--corona-scale', type=float, default=CORONA_SCALE, help='try another corona size (previews)')
    args = ap.parse_args()
    root = args.out or DEPLOY
    data, listing = _bsa.listing(os.path.join(DATA, SRC[0]))
    assert SRC[1] in listing, SRC
    out = build(_bsa.read(data, listing[SRC[1]]), args.corona_scale)
    mesh = os.path.join(root, OUT_MESH)
    os.makedirs(os.path.dirname(mesh), exist_ok=True)
    with open(mesh, 'wb') as fh:
        fh.write(out)
    print('wrote', mesh, len(out), 'bytes')
    print('wrote', write_palette(root))


if __name__ == '__main__':
    main()
