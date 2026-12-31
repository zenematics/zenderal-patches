r"""Rage's actions drawn as blood instead of glowing red/orange flashes (curator 2026-12-08) -- never hand-edit the output.

The curator's choice ("blood re-skin"): keep every Rage action's shapes and timing, draw them as blood. Each of A
Dark Warrior's Tale's nine KittyClass_DarkWarrior\*.nif meshes is rebuilt from the pack's BSA the way tools/01 does
(its cloud detaches, KEEP_SHAPES/CLOUD_SHAPES/KEEP_NAMES), then every drawn shape left gets the shader setup of the
game's own blood effects (FS's sword blood burst, StingAndRise's BloodBoilBurst, Enhanced Blood Textures' sprays):
  * NORMAL alpha blending (SRC_ALPHA / INV_SRC_ALPHA) instead of additive - no glow, blood darkens what is behind it;
  * EffectLighting + ExternalEmittance: lit by the scene, so blood in the dark is dark;
  * GreyscaleToPaletteColor through the blood palettes gradblood.dds / gradblood02.dds (the modlist's winners: Glorious
    Gradients'), base colour white (the palette is the colour), the particle tints and emitter colours whitened;
  * the source texture by what the shape was: flare / glow-spot / spark / ember / wisp particles -> fluiddrops02.dds
    (blood drops); strip particles and sheet geometry (slash arcs, fire scrolls, vapour columns, rings) ->
    bloodstreams01.dds (blood streams: Shadowbringer's pillar is a blood geyser, Dark Deluge's beam a blood-streak
    wave); smoke / vapour / flame particle puffs -> Forgotten Stories' fxbloodsub.dds (blood mist with drips); the
    claw flashes and Soulrender's cut ripples -> fluidsplatsub01.dds (spatter).
  * the bright flashes and glow spheres (Demi, Flashes, DarkFlashes, pGlowsParticles, pFlareParticles*, Glow:*,
    glow01, Sphere05) are detached: they have no blood reading.
The spike (Cylinder08:1) keeps its own dark body colour. Base-colour animations in these meshes are greyscale
envelopes (surveyed), so they stay as brightness over the palette. No new texture is shipped: every path named is in
the game's or the list's archives already. Third-party content, generated on the user's machine, never committed.

Usage: python 03-build-rage-blood.py [--modlist E:\Zenderal] [--dry-run]
Writes the standalone MO2 mod (OUT_MOD, see tools/01) AND the live copy in Zenderal - Patch Collection.
"""
import argparse
import importlib.util
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'src', 'Prophecy', 'tools'))
sys.path.insert(0, os.path.join(REPO, 'src', 'HorseCloakFluffFix', 'tools'))
sys.path.insert(0, os.path.join(REPO, 'src', 'StingAndRise', 'tools'))
import _bsa                                                      # noqa: E402
import nifse                                                     # noqa: E402
from nif import Nif as FluffNif                                  # noqa: E402

_spec = importlib.util.spec_from_file_location('rr', os.path.join(HERE, '01-build-rage-recolor.py'))
rr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rr)

PC_MOD = 'Zenderal - Patch Collection'
BS = chr(92)
T = lambda *parts: BS.join(('textures',) + parts)                    # noqa: E731
DROPS = T('effects', 'fluiddrops02.dds')
STREAMS = T('effects', 'bloodstreams01.dds')
SPATTER = T('effects', 'fluidsplatsub01.dds')
MIST = T('enderal', 'forgottenstories', 'effects', 'fxbloodsub.dds')
BLOODDROPS = T('enderal', 'forgottenstories', 'effects', 'blooddrops.dds')   # FS: four hanging drips, 1024 x 1024
BLOODDROP = T('effects', 'blooddrop.dds')                                    # vanilla: one solid drop, alpha 1 throughout
# The palette ROW is the red of BaseColor x vertex colour (Effect.hlsl `float2(baseTexColor.y, baseColorMul.x)`), and
# Glorious Gradients' gradblood / gradblood02 are near black in their lower rows (row 127: red 0.00-0.13; row 64:
# 0.03-0.17 with a white highlight only at column 1.0) and reddest in row 0 (0.13-0.33 across). The first build's white
# base + white vertex colours sampled row 127: every shape drew black (the curator's "massive horizontal streaks",
# 2026-12-08). So every blood shape's BaseColor red is BLOOD_ROW (row 0) and its base colour scale BLOOD_SCALE.
BLOOD_ROW = 0.0
BLOOD_SCALE = 4.0
GRAD1 = T('effects', 'gradients', 'gradblood.dds')
GRAD2 = T('effects', 'gradients', 'gradblood02.dds')

# source texture (lower-case file name) -> class
CLASS = {}
for _t in ('fxglowspotlinearalpha.dds', 'sparksgrayglow.dds', 'fxwhiteflare01.dds', 'candleglow01.dds',
           'magicicewisps.dds', 'fxmagicwisps01.dds', 'fxembers.dds', 'feather.dds'):
    CLASS[_t] = 'drops'
for _t in ('fxsmokesub.dds', 'fxfirescrolltile02.dds', 'vaportile02.dds', 'whitecircle.dds', 'darkswirls.dds',
           'darkswirls_blurry.dds', 'fxcloudroundtilenew.dds', 'fluidstreams02.dds', 'bloodstreams01.dds',
           'lightglarerainbow.dds', 'magiccaustictile.dds'):
    CLASS[_t] = 'streams'
for _t in ('fxfirecolumnanimloop.dds', 'magicwisps01.dds', 'fxsteamthickanim.dds', 'cloud2.dds',
           'fxsmokepuffanim04.dds', 'fxfireanim04loop.dds', 'fxsmokesoftsub.dds', 'cloudtile.dds'):
    CLASS[_t] = 'mist'
for _t in ('fxbrightfash01.dds', 'rippleparticle.dds'):
    CLASS[_t] = 'spatter'
# class -> (source texture, palette, palette alpha too)
RECIPE = {'drops': (DROPS, GRAD1, False), 'streams': (STREAMS, GRAD2, True),
          'mist': (MIST, GRAD1, False), 'spatter': (SPATTER, GRAD2, True)}
# a particle sprite shows ONE drop / splat of its sheet texture (fluiddrops02 is 2x2 drops, fluidsplatsub01 4x2 splats):
# the shader's UV scale, as the engine's sub-texture modifiers would
SPRITE_UV = {'drops': (0.5, 0.5), 'spatter': (0.25, 0.5)}
# shapes with no blood reading, by lower-case name (any mesh): detached from their parent node
DETACH = {'demi', 'flashes', 'flashes_worldspace', 'darkflashes', 'pglowsparticles', 'pflareparticles',
          'pflareparticlesline', 'pflareparticlesshadow', 'glow01', 'sphere05'}
# Shadow Carve's ShadowVapor (300-unit mist sprites): drew as flat red squares through four builds (sub-texture modifier
# dropped, FS's additive gore-burst setup, palette dead zone - recordings 2026-12-08 19:41 and 19:56: screen-aligned,
# slightly rotated quads = its rotation modifier, not the strips). Detached, as Shadowbringer's shadowvapor is.
DETACH_IN = {'darkwarriorbeamslash2proj.nif': {'glow:0', 'glow:1', 'glow:2'},
             'darkwarriorbeamslashproj.nif': {'shadowvapor'},
             'darkwarriorpiercehazard.nif': {'glow:1'},            # its Glow:0 is a dark disc under the hazard: a pool
             # Heavenfall: its feathers, and its two X trail sheets (1181-unit vertical sheets faded by EmissiveMultiple,
             # which under the blood shader leaves them standing as black sheets: "lingering black trails", curator 18:10)
             'darkwarriorbeamslashproj_upgraded.nif': {'feathers', 'xtrailcomplete:0', 'xtrailcomplete:1'}}
# shapes left with their own base colour and no palette (the spike's body)
OWN_COLOUR = {'cylinder08:1': (0.30, 0.03, 0.03)}

# ---- Dark Deluge (curator 2026-12-08, from two screenshots): "1) the blood swirl I like this but: needs to be much
# darker blood with some contrasting dark blood colors 2) the pillar effect currently a solid color of red blood, change
# this to fire with contrasting darker tones". Per-mesh LOOK: our own palettes in place of Glorious Gradients' (same
# alpha channel as the palette they replace, so the streams / spatter alpha lookups keep working), the base scale, whether
# the shape keeps the PACK's own source texture (the pillar's flames, vapour and sparks are fire shapes already) and
# whether it stays lit by the scene (blood) or emits (fire). Blend stays normal: additive cannot draw a dark tone.
# Palette RGB is written pre-divided by the scale; the ramps below are the DISPLAYED colours along U (0..1).
# 17:50, the curator's reference (a wolf behind the game's own hanging blood drips): dark crimson drips, near-black
# edges, glossy brighter-red highlights. Every blood() mesh takes this ramp now (DEFAULT_LOOK), not row 0 x 4 of
# Glorious Gradients' palette (that clipped to pure red: Bloodletter's "bright red" X, same evening).
DARK_BLOOD_RAMP = ((0.00, (0.04, 0.000, 0.000)), (0.30, (0.14, 0.005, 0.005)), (0.55, (0.38, 0.025, 0.020)),
                   (0.75, (0.26, 0.015, 0.012)), (0.90, (0.62, 0.090, 0.060)), (1.00, (0.85, 0.180, 0.120)))
FIRE_RAMP = ((0.00, (0.00, 0.00, 0.00)), (0.22, (0.30, 0.015, 0.0)), (0.45, (0.85, 0.20, 0.01)),
             (0.70, (1.00, 0.52, 0.06)), (1.00, (1.00, 0.88, 0.40)))
DEFAULT_LOOK = dict(ramp=DARK_BLOOD_RAMP, pal='graddarkblood', scale=BLOOD_SCALE, keep_src=False, lit=True)
# Heavenfall (curator 18:40: "darken the blood more and change the opacity to 75% on the larger swirls"): the same ramp
# at 0.6, and the big sheets (the rings, wave front and whisp base) at base alpha 0.75 (SHAPE_ALPHA).
HEAVENFALL_RAMP = tuple((u, tuple(c * 0.6 for c in rgb)) for u, rgb in DARK_BLOOD_RAMP)
HEAVENFALL_LOOK = dict(ramp=HEAVENFALL_RAMP, pal='gradheavenfallblood', scale=BLOOD_SCALE, keep_src=False, lit=True)
# 18:50, the curator's screenshot of "the large swirls": the long ribbons criss-crossing the screen = the pStrips01 strip
# particles (bloodstreams01 strips), so those too.
SHAPE_ALPHA = {'darkwarriorbeamslashproj_upgraded.nif': {'wavecomplete:0': 0.75, 'wavecomplete:1': 0.75, 'wavefront:1': 0.75, 'whispbase:0': 0.75,
                                                        'pstrips01': 0.75}}
LOOK = {
    'darkwarriorbeamslashproj_upgraded.nif': HEAVENFALL_LOOK,
    'darkwarriorpiercehazardcastproj.nif': DEFAULT_LOOK,
    'darkwarriorpiercehazard.nif': dict(ramp=FIRE_RAMP, pal='gradfire', scale=2.0, keep_src=True, lit=False),
}
# our palettes: textures\zenderal\rage\<pal>.dds (alpha of gradblood) and <pal>02.dds (alpha of gradblood02)
LOOK_PAL = lambda look, grad: T('zenderal', 'rage', look['pal'] + ('02' if grad == GRAD2 else '') + '.dds')   # noqa: E731

F1_VERTEX_ALPHA, F1_PAL_COLOR, F1_PAL_ALPHA, F1_FALLOFF = 1 << 3, 1 << 4, 1 << 5, 1 << 6
# Enderal's own fxbloodsub setup (E - Meshes.bsa abnormalitybloodexplosion.nif, WideMesh01:0's shader): clamp mode +
# falloff angles/opacities, base colour, base scale, soft falloff depth, NiAlphaProperty flags (src alpha / one)
FS_MIST_CLAMP_FALLOFF = bytes.fromhex('03b200006b61d83ebe7eb23d0000803f00000000')
FS_MIST_BASE = (0.29, 0.14, 0.17, 1.0)
FS_MIST_SCALE = 3.0
FS_MIST_SOFT_DEPTH = 40.0
FS_MIST_ALPHA_FLAGS = 0x100D
F1_EXT_EMIT, F1_SOFT, F1_ZTEST = 1 << 29, 1 << 30, 1 << 31
F2_VERTEX_COLORS, F2_EFFECT_LIGHTING = 1 << 5, 1 << 30
SRC_ALPHA, INV_SRC_ALPHA = 6, 7
DRAWN = ('NiParticleSystem', 'BSTriShape', 'BSStripParticleSystem')


# ---- arcing blood swooshes (curator 2026-12-08, after the first in-game look) ------------------------------------
# Heavenfall's XTrailComplete:0/1 is a 1200-unit straight trail sheet: with bloodstreams tiled on it, "4 massive
# horizontal streaks that linger" (its fade is an EmissiveMultiple envelope, which under NORMAL blending leaves a BLACK
# sheet at 0). Replaced by an arcing blood swoosh: XTrailComplete:0's geometry rebuilt as a ribbon along a circular arc
# in the vertical plane (top-behind to low-front, crossing right to left), its EmissiveMultiple controller retargeted to
# Alpha with a short envelope; XTrailComplete:1 detached. "Something similar for Shadowbringer": ClawSB:0 becomes the arc
# (its own Alpha envelope already peaks at 0.1-0.33 s and is gone by 0.57 s), ClawSB:1/2 detached, and its 3 s blood
# geyser strips (pStrips01C) live 0.8 s. World frame of the mesh: +Z up, the trail ran along +Y.
SLASH = {
    # A crescent-shaped blood slash dripping with blood (curator 2026-12-08, 15:25: "a crescent shaped slash dripping with
    # blood", after the fan: "that is not what I mean by a blood arc"), flying forward and spreading larger forward.
    # Both meshes fly along +Y (their Flashes_Worldspace emitters sit at +284 / +300). The first sheet becomes the blade:
    # a crescent standing across the flight (its plane X-Z, rolled `roll_deg` about the flight axis: 0 = the horns up and
    # down, 90 = flat), bowed `bow` units forward in the middle with its horns trailing, `radius` to the outer edge,
    # `thick` across the middle, horns `horn_deg` either side of the bulge; a solid band of blood (vanilla blooddrop.dds, alpha 1). The second sheet
    # is the skirt of drips hanging `drip` units down from its lower edge (FS's blooddrops texture). The shape's origin
    # is the crescent's centre (`apex`, root frame) and a scale controller grows it from `grow[0]` to full over `grow[1]` s.
    'darkwarriorbeamslashproj_upgraded.nif': dict(
        layers=(('xtrailcomplete:0', 'blade'), ('xtrailcomplete:1', 'drips')), detach=(),
        alpha_keys=((0.0, 0.0), (0.05, 1.0), (0.7, 1.0), (1.1, 0.0)),
        apex=(0.0, 60.0, 70.0), radius=190.0, thick=70.0, horn_deg=105.0, bow=60.0, roll_deg=35.0, drip=90.0, grow=(0.25, 0.5)),
    'darkwarriorbeamslash2proj.nif': dict(
        layers=(('clawsb:0', 'blade'), ('clawsb:1', 'drips')), detach=('clawsb:2',),
        alpha_keys=((0.0, 0.0), (0.05, 1.0), (0.6, 1.0), (1.0, 0.0)),
        apex=(0.0, 50.0, 70.0), radius=170.0, thick=65.0, horn_deg=105.0, bow=50.0, roll_deg=-35.0, drip=80.0, grow=(0.25, 0.5),
        strip_life=('pstrips01c', 0.8)),
}


def world_transforms(n):
    """block -> (t, R, s) in the file's root frame, walking the node tree from the roots."""
    out = {}

    def walk(k, t, R, s):
        b = n.blocks[k]
        lt, lR, ls = nifse.transform(b)
        wt, wR, ws = t + s * (R @ lt), R @ lR, s * ls
        out[k] = (wt, wR, ws)
        if n.btype(k) in rr.NODE_TYPES:
            for c in nifse.node_children(b)[1]:
                if c >= 0:
                    walk(c, wt, wR, ws)
    for r in n.roots:
        walk(r, np.zeros(3), np.eye(3), 1.0)
    return out


def crescent(cfg, layer, segs=64, across=3, drip_rows=5):
    """Crescent relative to its centre (root frame, +Y forward): pos, uv, normal, tangent, bitangent, colour, tris.
    'blade': `strands` nested tapered slashes inside the band between the outer arc (radius) and an inner arc thinning
    to the horns, bowed forward in the middle, blood (inside vanilla blooddrop.dds, which is alpha 1 throughout: the sheet's own vertex alpha shapes it). 'drips': quads hanging
    straight down (world -Z) from the outer edge wherever that edge faces down, FS's blooddrops texture (u along the
    edge, v top -> bottom), fading to nothing at the bottom."""
    roll = np.radians(cfg['roll_deg'])
    up = np.array([-np.sin(roll), 0.0, np.cos(roll)])      # the bulge direction, in the crescent's plane
    side = np.array([np.cos(roll), 0.0, np.sin(roll)])     # across the plane, toward the horns
    fwd = np.array([0.0, 1.0, 0.0])
    th = np.radians(np.linspace(-cfg['horn_deg'], cfg['horn_deg'], segs + 1))
    u = np.linspace(0.0, 1.0, segs + 1)
    radial = np.outer(np.cos(th), up) + np.outer(np.sin(th), side)                 # unit vectors out from the centre
    outer = cfg['radius'] * radial + np.outer(np.cos(th / 2) ** 2 * cfg['bow'], fwd)   # bowed forward at the bulge
    width = cfg['thick'] * np.clip(np.cos(th * (90.0 / cfg['horn_deg'])), 0.0, 1.0) ** 0.7     # pointed horns
    pos, uv, col, nrm, tan, bit = [], [], [], [], [], []
    if layer == 'blade':
        # Several slashes of blood making the crescent (curator 2026-12-08: "several strands making the crescent",
        # then "still slashes of blood", not weaving ribbons): `strands` nested crescent slashes, each a tapered streak
        # (thick in its middle, drawn out to points) on its own arc inside the band, like a claw's cuts, a little shifted
        # along the arc and a little shorter each, with ragged edges; the gaps between them show through.
        ns = cfg.get('strands', 4)
        rows = np.linspace(0.0, 1.0, across)
        for s in range(ns):
            f = (s + 0.5) / ns                                                                  # where in the band
            ph = s * 2.399
            span = 1.0 - 0.12 * s / max(ns - 1, 1) * (0.6 + 0.4 * np.sin(ph) ** 2)           # inner cuts a bit shorter
            shift = 0.05 * np.sin(ph * 1.9)                                                    # slid along the arc
            uc, uh = 0.5 + shift, span / 2
            thick = cfg.get('strand_thick', 0.13) * (0.8 + 0.4 * np.sin(ph * 3.1) ** 2)       # fraction of the band
            lift = cfg.get('strand_lift', 4.0) * np.sin(ph * 1.7)                              # a little out of the plane
            for i in range(segs + 1):
                w = np.clip(1.0 - ((u[i] - uc) / uh) ** 2, 0.0, 1.0)                           # lens: pointed ends
                taper = w ** 0.8
                ragged = 1.0 + 0.18 * np.sin(u[i] * 37.0 + ph) * np.sin(u[i] * 11.0 + ph * 2)  # uneven edges
                centre = outer[i] - radial[i] * width[i] * f + fwd * lift
                n0 = np.cross(np.gradient(outer, axis=0)[i], radial[i])
                n0 /= np.linalg.norm(n0) + 1e-9
                for v in rows:
                    pos.append(centre - radial[i] * width[i] * thick * taper * ragged * (v - 0.5))
                    uv.append((0.15 + u[i] * 0.7, 0.15 + v * 0.7))                            # inside the solid drop
                    # contrast: the vertex RED picks the palette row (BaseColor red is 1); each cut its own marbling
                    streak = 0.5 + 0.5 * np.sin(u[i] * 31.0 + ph + np.sin(v * 9.0) * 2.0) * np.sin(u[i] * 13.0 + 1.7 + ph)
                    red = int(round(255 * np.clip(streak * 0.6, 0.0, 0.6)))
                    edge = 1.0 - abs(v * 2 - 1) ** 2 * 0.5
                    col.append((red, 255, 255, int(round(255 * np.clip(w * 2.5, 0.0, 1.0) * edge))))
                    nrm.append(n0)
                    tan.append(radial[i])
                    bit.append(np.cross(n0, radial[i]))
        nrow = across
        nstrand = ns
    else:
        rows = np.linspace(0.0, 1.0, drip_rows)
        down = np.array([0.0, 0.0, -1.0])
        for i in range(segs + 1):
            # the underside: the outer edge where it faces down, the concave edge where the outer edge faces up
            under = outer[i] if radial[i][2] < 0 else outer[i] - radial[i] * width[i]
            length = cfg['drip'] * (0.5 + 0.5 * np.sin(i * 12.9898) ** 2)             # uneven drips
            for v in rows:
                pos.append(under + down * length * v)
                uv.append((u[i] * 4.0, v))                                             # four drips per texture width
                col.append((255, 255, 255, int(round(255 * (1.0 - v) ** 0.7))))
                nrm.append(-fwd)
                tan.append(side)
                bit.append(down)
        nrow = drip_rows
        nstrand = 1
    tris = []
    for s in range(nstrand):
        base = s * (segs + 1) * nrow
        for i in range(segs):
            for j in range(nrow - 1):
                a0 = base + i * nrow + j
                tris += [(a0, a0 + 1, a0 + nrow), (a0 + 1, a0 + nrow + 1, a0 + nrow)]
    return (np.array(pos), np.array(uv), np.array(nrm), np.array(tan), np.array(bit), np.array(col, np.uint8),
            np.array(tris))


NAN = struct.unpack('<f', b'\xff\xff\x7f\xff')[0]


def quat(R):
    """w, x, y, z of rotation matrix R."""
    w = np.sqrt(max(0.0, 1.0 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    if w > 1e-6:
        return (w, (R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w))
    x = np.sqrt(max(0.0, 1.0 + R[0, 0] - R[1, 1] - R[2, 2])) / 2
    return (0.0, x, (R[0, 1] + R[1, 0]) / (4 * x), (R[0, 2] + R[2, 0]) / (4 * x))


def add_scale_controller(n, k, keys):
    """NiTransformController + NiTransformInterpolator + NiTransformData with linear scale `keys` on shape `k`
    (the layouts of Claw01's controller chain, read from the pack's own mesh). Chained in front of any controller the
    shape already has. The interpolator's stored translation and rotation are the shape's own (Claw01 stores NaN there,
    but it has translation keys; with none, the 15:11 build's shapes never showed: a NaN pose, read as the fan vanishing)."""
    b = n.blocks[k]
    at = nifse.net_end(b) - 4
    old = struct.unpack_from('<i', b, at)[0]
    lt, lR, ls = nifse.transform(b)
    data = struct.pack('<I', 0) + struct.pack('<I', 0) + struct.pack('<II', len(keys), 1)
    for kt, kv in keys:
        data += struct.pack('<2f', kt, kv)
    kd = n.add_block('NiTransformData', data)
    ki = n.add_block('NiTransformInterpolator', struct.pack('<3f4ffi', *lt, *quat(lR), keys[0][1], kd))
    kc = n.add_block('NiTransformController', struct.pack('<iHffffii', old, 0x45, 1.0, 0.0, keys[0][0], keys[-1][0], k, ki))
    struct.pack_into('<i', b, at, kc)
    return kc


def set_float_keys(n, ctrl, keys):
    """Rewrite a float controller's NiFloatData as linear `keys` and its start / stop."""
    cb = n.blocks[ctrl]
    interp = struct.unpack_from('<i', cb, 26)[0]
    data = struct.unpack_from('<i', n.blocks[interp], 4)[0]
    n.blocks[data] = bytearray(struct.pack('<II', len(keys), 1) + b''.join(struct.pack('<2f', t, v) for t, v in keys))
    struct.pack_into('<2f', cb, 14, keys[0][0], keys[-1][0])


def swoosh(n, mesh, log):
    cfg = SLASH.get(mesh.lower())
    if not cfg or mesh.lower() in VIA_BLOOD:   # Heavenfall keeps the pack's own X trail (its crescent builds were rejected)
        return
    xf = world_transforms(n)
    names = {}
    for k in attached(n):
        if n.btype(k) in DRAWN:
            names[(n.string(struct.unpack_from('<i', n.blocks[k], 0)[0]) or '').lower()] = k
    for li, (nm, layer) in enumerate(cfg['layers']):
        k = names[nm]
        b = n.blocks[k]
        f = nifse.av_fields(b)
        o = f['end']
        desc = struct.unpack_from('<Q', b, o + 28)[0]
        sh, al = shape_refs(b)
        wt, wR, ws = xf[k]
        apex = np.array(cfg['apex']) + np.array([0.0, -4.0 * li, 0.0])        # the drips just behind the blade
        pos, uv, nrm, tan, bit, col, tris = crescent(cfg, layer)
        inv = np.linalg.inv(wR)
        local = (pos @ inv.T) / ws                                                # relative to the apex, in the shape's frame
        lt, lR, ls = nifse.transform(b)
        delta = (inv @ (apex - wt)) / ws
        lt = lt + ls * (lR @ delta)                                               # the shape's origin onto the apex
        n.blocks[k] = bytearray(nifse.write_trishape(struct.unpack_from('<i', b, 0)[0], struct.unpack_from('<I', b, f['flags'])[0],
                                                     (lt, lR, ls), desc, local, uv, nrm @ inv.T, tan @ inv.T, bit @ inv.T,
                                                     col, tris, sh, al))
        g0, gt = cfg['grow']
        add_scale_controller(n, k, ((0.0, g0), (gt, 1.0), (10.0, 1.0)))
        s = n.blocks[sh]
        fs = effect_shader(s)
        new_src, pal, pal_alpha = (BLOODDROP, GRAD2, False) if layer == 'blade' else (BLOODDROPS, GRAD1, False)
        if layer == 'blade':
            struct.pack_into('<f', s, fs['base'], 1.0)                                # row from the vertex red (streaks)
        f1 = struct.unpack_from('<I', s, fs['flags1'])[0]
        f1 = (f1 | F1_PAL_COLOR | F1_PAL_ALPHA) if pal_alpha else (f1 | F1_PAL_COLOR) & ~F1_PAL_ALPHA
        struct.pack_into('<I', s, fs['flags1'], f1)
        struct.pack_into('<4f', s, fs['flags1'] + 8, 0.0, 0.0, 1.0, 1.0)          # the fan's own UVs place the texture
        s = set_string(s, fs['grey_at'], pal)
        s = set_string(s, fs['src_at'], new_src)
        n.blocks[sh] = s
        ctrl = struct.unpack_from('<i', s, nifse.net_end(s) - 4)[0]
        done = 0
        while ctrl >= 0:
            cb = n.blocks[ctrl]
            if n.btype(ctrl) == 'BSEffectShaderPropertyFloatController' and struct.unpack_from('<I', cb, 30)[0] in (0, 5):
                struct.pack_into('<I', cb, 30, 5)                                   # EmissiveMultiple -> Alpha (Heavenfall)
                set_float_keys(n, ctrl, cfg['alpha_keys'])                          # Shadowbringer's already fades Alpha
                done += 1
            ctrl = struct.unpack_from('<i', cb, 0)[0]
        assert done == 1, f'{nm}: {done} fade controllers'
        log.append(f'  {nm:26} SLASH {layer} crescent ({len(tris)} tris, radius {cfg["radius"]:.0f}, roll {cfg["roll_deg"]:.0f}) '
                   f'growing {g0} -> 1 over {gt} s, {new_src.split(BS)[-1]}')
    for d in cfg['detach']:
        detach(n, names[d])
        log.append(f'  {d:26} DETACHED (slash)')
    if cfg.get('strip_life'):
        nm, life = cfg['strip_life']
        pf = nifse.particle_system_fields(n.blocks[names[nm]])
        for m in pf['mods']:
            if m >= 0 and n.btype(m).startswith('NiPSys') and n.btype(m).endswith('Emitter'):
                struct.pack_into('<2f', n.blocks[m], nifse.MOD_BASE + 48, life, 0.0)   # life, life variation
                log.append(f'  {nm:26} strips live {life} s')


def effect_shader(b):
    """Field offsets of an SSE BSEffectShaderProperty: flags, source texture (len-prefixed), falloff, base colour,
    greyscale texture (len-prefixed)."""
    o = nifse.net_end(b)
    f = dict(flags1=o, flags2=o + 4)
    p = o + 24                                                   # flags, UV offset, UV scale
    n = struct.unpack_from('<I', b, p)[0]
    f['src_at'], f['src'] = p, bytes(b[p + 4:p + 4 + n])
    p += 4 + n
    f['clamp'] = p
    f['base'] = p + 20                                           # clamp mode + falloff angles/opacities
    p += 20 + 16 + 4 + 4                                         # base colour, base scale, soft depth
    n = struct.unpack_from('<I', b, p)[0]
    f['grey_at'], f['grey'] = p, bytes(b[p + 4:p + 4 + n])
    f['grey_end'] = p + 4 + n
    return f


def set_string(b, at, s):
    n = struct.unpack_from('<I', b, at)[0]
    return bytearray(b[:at]) + struct.pack('<I', len(s)) + s.encode('latin1') + b[at + 4 + n:]


def shape_refs(b):
    o = nifse.av_fields(b)['end']
    return struct.unpack_from('<2i', b, o + 20)                  # shader, alpha


def attached(n):
    out = set()
    for k in range(len(n.blocks)):
        if n.btype(k) in rr.NODE_TYPES:
            out |= {c for c in nifse.node_children(n.blocks[k])[1] if c >= 0}
    return out


def detach(n, idx):
    for k in range(len(n.blocks)):
        if n.btype(k) in rr.NODE_TYPES:
            o, kids = nifse.node_children(n.blocks[k])
            if idx in kids:
                n.blocks[k] = nifse.set_children(n.blocks[k], [-1 if c == idx else c for c in kids])


def blood(n, mesh, log):
    """Every attached drawn shape of nifse.Nif `n` -> blood. Returns (converted, detached)."""
    mesh = mesh.lower()
    look = LOOK.get(mesh, DEFAULT_LOOK)
    conv = gone = 0
    for k in sorted(attached(n)):
        if n.btype(k) not in DRAWN:
            continue
        b = n.blocks[k]
        name = (n.string(struct.unpack_from('<i', b, 0)[0]) or '').lower()
        sh, al = shape_refs(b)
        if sh < 0 or n.btype(sh) != 'BSEffectShaderProperty':
            log.append(f'  {name:26} kept ({n.btype(sh) if sh >= 0 else "no shader"})')
            continue
        if name in DETACH or name in DETACH_IN.get(mesh, ()):
            detach(n, k)
            gone += 1
            log.append(f'  {name:26} DETACHED (flash / glow)')
            continue
        s = n.blocks[sh]
        f = effect_shader(s)
        src = f['src'].decode('latin1').lower().split(BS)[-1]
        f1, f2 = struct.unpack_from('<2I', s, f['flags1'])
        base = list(struct.unpack_from('<4f', s, f['base']))
        if name in OWN_COLOUR:
            base[:3] = OWN_COLOUR[name]
            cls, new_src, pal, pal_alpha = 'own', None, None, False
            f1 &= ~(F1_PAL_COLOR | F1_PAL_ALPHA)
        else:
            cls = CLASS.get(src)
            if cls is None:                                      # strips are streams; anything else: drops
                cls = 'streams' if n.btype(k) == 'BSStripParticleSystem' else 'drops'
                log.append(f'  {name:26} ! no class for {src}: {cls}')
            elif n.btype(k) == 'BSStripParticleSystem':
                cls = 'streams'
            elif cls == 'drops' and n.btype(k) == 'BSTriShape':
                cls = 'spatter'                                  # a glow-spot / ember SHEET: a spatter, not a drop decal
            new_src, pal, pal_alpha = RECIPE[cls]
            if look:
                pal = LOOK_PAL(look, pal)
                if look['keep_src']:
                    new_src = f['src'].decode('latin1')
            # SHAPE_ALPHA: a palette-alpha shape samples its alpha from the palette at (texture alpha, computed alpha), so
            # a base alpha of 0.75 moved it onto row 96, which is nearly opaque: Heavenfall's big sheets drew as solid red
            # rectangles (curator 19:00). Such shapes keep base alpha 1 and take a copy of the palette with its alpha
            # channel scaled instead (`<pal>_a75.dds`); shapes without palette alpha take the base alpha itself.
            if name in SHAPE_ALPHA.get(mesh, {}):
                fac = SHAPE_ALPHA[mesh][name]
                if pal_alpha:
                    pal = pal[:-4] + f'_a{round(fac * 100)}.dds'
                    log.append(f'  {name:26} palette alpha x{fac:.2f}')
                else:
                    base[3] = fac
                    log.append(f'  {name:26} base alpha {fac:.2f}')
            base[:3] = (BLOOD_ROW, 1.0, 1.0)                        # the palette row, see BLOOD_ROW
            f1 = (f1 | F1_PAL_COLOR) & ~F1_PAL_ALPHA
            if pal_alpha:
                f1 |= F1_PAL_ALPHA
        if look and not look['lit']:
            f1 &= ~F1_EXT_EMIT
            f2 &= ~F2_EFFECT_LIGHTING
        else:
            f1 |= F1_EXT_EMIT
            f2 |= F2_EFFECT_LIGHTING
        struct.pack_into('<2I', s, f['flags1'], f1, f2)
        struct.pack_into('<4f', s, f['base'], *base)
        scale = 1.0 if cls == 'own' else (look['scale'] if look else BLOOD_SCALE)
        struct.pack_into('<f', s, f['base'] + 16, scale)            # base colour scale (0 on the dark twins, 2.4 on sparks before)
        if n.btype(k) == 'NiParticleSystem' and cls in SPRITE_UV and not (look and look['keep_src']):
            struct.pack_into('<4f', s, f['flags1'] + 8, 0.0, 0.0, *SPRITE_UV[cls])    # UV offset, UV scale
        if new_src:
            s = set_string(s, f['grey_at'], pal)                 # the later string first: offsets stay valid
            s = set_string(s, f['src_at'], new_src)
        n.blocks[sh] = s
        # normal alpha blending
        if al >= 0 and n.btype(al) == 'NiAlphaProperty':
            a = n.blocks[al]
            o = nifse.net_end(a)
            flags = struct.unpack_from('<H', a, o)[0]
            flags = (flags & ~0x1FF) | 1 | (SRC_ALPHA << 1) | (INV_SRC_ALPHA << 5)
            struct.pack_into('<H', a, o, flags)
        else:
            log.append(f'  {name:26} ! no alpha property')
        # A sub-texture modifier (BSPSysSubTexModifier) shows each particle ONE CELL of a sprite sheet (magicwisps01 is
        # 8x8). The mist texture is a single blob, so a cell of it is alpha 1 to its edges: Shadow Carve's 300-unit
        # ShadowVapor sprites drew as solid red squares (curator 2026-12-08 20:35). Dropped for a mist particle system
        # that changed texture; the whole blob shows per particle instead.
        if n.btype(k) == 'NiParticleSystem' and cls == 'mist' and new_src and new_src != f['src'].decode('latin1'):
            pf = nifse.particle_system_fields(n.blocks[k])
            sub = [m for m in pf['mods'] if m >= 0 and n.btype(m) == 'BSPSysSubTexModifier']
            if sub:
                keep_mods = [m for m in pf['mods'] if m not in sub]
                b = n.blocks[k]
                o = nifse.av_fields(b)['end'] + 49
                n.blocks[k] = b[:o] + struct.pack('<I%di' % len(keep_mods), len(keep_mods), *keep_mods)
                log.append(f'  {name:26} sub-texture modifier dropped (single-blob mist)')
        # FS_MIST: with the sub-texture modifier gone the squares stayed (curator, game restarted, 2026-12-08 19:30), so a
        # mist particle system is drawn exactly as Enderal draws fxbloodsub on its own gore burst (abnormalitybloodexplosion
        # WideMesh01: no palette, Use_Falloff + Vertex_Alpha, additive blend 0x100d, dark red base x3, FS's falloff and
        # soft depth): a known in-game look for this texture. Additive can draw no square (dark = invisible).
        if n.btype(k) == 'NiParticleSystem' and cls == 'mist' and not (look and look['keep_src']):
            s = n.blocks[sh]
            f = effect_shader(s)
            f1, f2 = struct.unpack_from('<2I', s, f['flags1'])
            f1 = (f1 & ~(F1_PAL_COLOR | F1_PAL_ALPHA)) | F1_FALLOFF | F1_VERTEX_ALPHA | F1_EXT_EMIT
            f2 |= F2_EFFECT_LIGHTING
            struct.pack_into('<2I', s, f['flags1'], f1, f2)
            s[f['clamp']:f['clamp'] + 20] = FS_MIST_CLAMP_FALLOFF
            struct.pack_into('<4f', s, f['base'], *FS_MIST_BASE)
            struct.pack_into('<2f', s, f['base'] + 16, FS_MIST_SCALE, FS_MIST_SOFT_DEPTH)
            s = set_string(s, f['grey_at'], '')
            n.blocks[sh] = s
            if al >= 0:
                a = n.blocks[al]
                struct.pack_into('<H', a, nifse.net_end(a), FS_MIST_ALPHA_FLAGS)
                n.blocks[al] = a
            log.append(f'  {name:26} FS gore-burst mist setup (additive, no palette)')
        conv += 1
        log.append(f'  {name:26} {cls:8} {src} -> {(new_src or "").split(BS)[-1]} / {(pal or "").split(BS)[-1]}')
    # particle tints and emitter colours: white (alpha kept), so the palette is the colour
    for k in range(len(n.blocks)):
        t = n.btype(k)
        if t == 'BSPSysSimpleColorModifier':
            b = n.blocks[k]
            for c in range(3):
                struct.pack_into('<3f', b, nifse.MOD_BASE + 24 + 16 * c, 1.0, 1.0, 1.0)
        elif t.startswith('NiPSys') and t.endswith('Emitter'):
            struct.pack_into('<3f', n.blocks[k], nifse.MOD_BASE + 24, 1.0, 1.0, 1.0)
    return conv, gone


def build(modlist):
    d, l = _bsa.listing(os.path.join(modlist, 'mods', rr.PACK_MOD, rr.PACK_BSA))
    want = {m.lower(): m for m in rr.MESHES}
    out = {}
    for k, v in l.items():
        name = k.split(BS)[-1]
        if name not in want:
            continue
        data = bytearray(_bsa.read(d, v))
        fn = FluffNif(data) if 'data' in FluffNif.__init__.__code__.co_varnames else None
        if fn is None:
            tmp = os.path.join(os.environ.get('TEMP', '.'), name)
            open(tmp, 'wb').write(bytes(data))
            fn = FluffNif(tmp)
        gone01 = 0 if name in rr.KEEP_SHAPES else rr.detach_clouds(fn, rr.CLOUD_SHAPES.get(name, ()), rr.KEEP_NAMES.get(name, ()))
        n = nifse.Nif(bytes(fn.data))
        assert n.tobytes() == bytes(fn.data), name
        log = [f'{want[name]}: {gone01} cloud effects removed (tools/01 rules)']
        conv, gone = blood(n, name, log)
        swoosh(n, name, log)
        log[0] += f', {conv} shapes -> blood, {gone} flashes detached'
        out[want[name]] = (n.tobytes(), log)
    assert len(out) == len(rr.MESHES), f'{len(out)} of {len(rr.MESHES)} meshes found'
    return out


# Heavenfall / Shadowbringer: tools/01's build (recipe palettes) with the flashbang taken out (curator 2026-12-08: "at the
# moment its just a bright red flashbang"; "the player is slamming into the ground and creating this explosive crack on
# the ground"). `detach` = shape names (lower case) unhooked from their parent, `dim` = shape name -> base colour factor.
# Heavenfall: reverted to the pre-2026-12-08 recolour by tools/07 (curator, evening: "Revert Heavensfall back to how it
# was before todays tinkering"); 03 leaves its mesh alone. Its RECIPE_TRIM entry stays for the record.
REVERTED = set()      # 18:00: "now do the same with Heavensfall make it blood effects, using the same color / blood contrast"
# meshes tools/01 builds with recipe palettes (rr.BLOOD_MESHES) that go through blood() + DEFAULT_LOOK instead: Heavenfall
# since 18:00 (its X trail, rings, wave front and sparks as dark blood; flares, flashes and feathers detached).
VIA_BLOOD = {'darkwarriorbeamslashproj_upgraded.nif'}

# Bloodletter (curator 18:20, screenshot: the X with "a bright red slodge in the middle"): "remove it, just keep one of
# the slashes of Blood, depending on which way you are strafing". DarkWarriorSlashProj.nif's four SlashGeometry sheets
# are two pairs on mirrored rotations (0 + 2 one diagonal, 1 + 3 the other: in projectile space pair A's long axis is
# (0.91, 0, -0.41), high on the left and low on the right seen from behind, pair B the mirror); the "sludge" is the
# Sparkle01B drop particles + the pStrips01 strips at the centre. Two extra meshes, each one stroke and nothing in the
# middle, written next to the base mesh; tools/02's spells 000804 / 000805 carry them and the Rage DLL (1.17.0) picks
# one by the strafe direction (JSON spellsLeft / spellsRight). The base X mesh is no longer cast by the action.
# 18:30 (curator, zoomed screenshot: a starburst of bright red needles at the centre, "remove it"): each pair's two
# sheets scroll bloodstreams01 in OPPOSITE directions (UV scale y 3 and -2), so where they overlap the streaks cross
# into a starburst. One sheet per stroke now: Right keeps SlashGeometry:0, Left SlashGeometry:1.
VARIANTS = {'darkwarriorslashproj.nif': {
    'DarkWarriorSlashProj_Left.nif': {'slashgeometry:0', 'slashgeometry:2', 'slashgeometry:3', 'sparkle01b', 'pstrips01'},
    'DarkWarriorSlashProj_Right.nif': {'slashgeometry:1', 'slashgeometry:2', 'slashgeometry:3', 'sparkle01b', 'pstrips01'},
}}


def variant(data, drop):
    """`data` (a built mesh) with the named shapes (lower case) detached from their parent nodes."""
    n = nifse.Nif(data)
    names = {}
    for k in range(len(n.blocks)):
        if n.btype(k) in DRAWN:
            names[(n.string(struct.unpack_from('<i', n.blocks[k], 0)[0]) or '').lower()] = k
    missing = drop - set(names)
    assert not missing, f'variant: {missing} not in the mesh'
    before = attached(n)
    for nm in drop:
        detach(n, names[nm])
    gone = before - attached(n)
    assert gone == {names[nm] for nm in drop if names[nm] in before}, (gone, drop)   # pStrips01 is already off (tools/01)
    return n.tobytes()


RECIPE_TRIM = {
    'darkwarriorbeamslashproj_upgraded.nif': dict(
        detach=('darkflashes', 'flashes', 'flashes_worldspace', 'demi', 'feathers'),   # fxwhiteflare sprites + feathers
        dim={'whispbase:0': 0.5},                                                     # the 550-unit ground sheet
        # 16:10: the bright red ring, sparks, dark particles and ground sheet drawn as lit, normally blended dark blood
        # (their palettes are recipe 'b'); the X trail's own reddish base tints set white so its black/dark-orange
        # palette ('x') shows as is; the trail strips and WaveFront:1 stay additive orange fire ('o')
        # 16:35: the strips and front ring (the red rays) and the X trail drawn as lit blood too; the X trail and the
        # sparks get the palette-colour flag they never had (texture x base = white under base white)
        blooden=('wavecomplete:0', 'wavecomplete:1', 'wavefront:1', 'pstrips01', 'sparks', 'darkparticles', 'whispbase:0',
                 'xtrailcomplete:0', 'xtrailcomplete:1'),
        pal_color=('xtrailcomplete:0', 'xtrailcomplete:1', 'sparks'),
        base_white=('xtrailcomplete:0', 'xtrailcomplete:1')),
    # Shadowbringer (curator, same afternoon, screenshot: "I want THIS projectile to look like a crescent slash of blood
    # rather than glowing red energy", "and again remove the flashbang glow"): the three ClawSB crescent sheets keep
    # their shape (the flash texture's alpha) but are drawn as lit, normally blended dark blood (`blooden`); the
    # fire-column vapour, the three 476-unit glow sheets, the flare and the wisps are detached.
    # 16:25 (screenshot + recording: "just a blob of glowing red"): the blob was the additive glow-spot particle systems
    # (`Particles`, `DarkParticles`, `Sparks`) and the stream strips, the crescent lost inside them; all detached. The three
    # ClawSB sheets (U along the arc, V across it, vertex alpha already shaping the band) get our own texture
    # `CLAW_TEX`: alpha = a ragged blood band across V with a drip fringe on its lower edge, green = the palette column
    # (brighter wet streaks along the arc), so under normal blending the arc alone is drawn, as lit dark blood.
    'darkwarriorbeamslash2proj.nif': dict(
        detach=('shadowvapor', 'glow:0', 'glow:1', 'glow:2', 'demi', 'flashes_worldspace', 'particles', 'darkparticles', 'sparks', 'pstrips01c'),
        dim={}, blooden=('clawsb:0', 'clawsb:1', 'clawsb:2'),
        retexture={'clawsb:0': 'CLAW_TEX', 'clawsb:1': 'CLAW_TEX', 'clawsb:2': 'CLAW_TEX'}),
}
CLAW_TEX = BS.join(['textures', 'zenderal', 'rage', 'clawblood.dds'])


def claw_texture():
    """RGBA 512x512 for the ClawSB sheets: U (x) along the arc, V (y) across it. Alpha: a ragged band on each strip's spine,
    thinning toward both ends of the arc. Green: the palette column - 0.35 base with brighter streaks along the arc (the wet highlights); red 0 (the row is the
    vertex colour's, white = the palette's top row, as the pack's own lookup)."""
    H = W = 512
    u = np.linspace(0.0, 1.0, W)[None, :]
    v = np.linspace(0.0, 1.0, H)[:, None]
    # the sheet is two folded strips: each spine (V 0.25 and V 0.75, radius ~113 in the arc's plane) carries vertex alpha
    # up to 1, its rims (V 0, 0.5, 1; radius ~185) alpha 0 (measured 2026-12-08). The blood sits on the spines.
    alpha = np.zeros((H, W))
    for centre, ph in ((0.25, 0.0), (0.75, 1.3)):
        # narrow: the strip spans ~70 units across V 0..0.5, so a half-width of 0.05 is a ~14-unit-wide arc of blood
        half = 0.05 + 0.018 * np.sin(u * 23.0 + ph) * np.sin(u * 7.0 + 1.0 + ph) + 0.01 * np.sin(u * 61.0 + ph)
        dist = np.abs(v - centre)
        alpha = np.maximum(alpha, np.clip((half - dist) / 0.015, 0, 1))
    ends = np.clip(np.sin(np.pi * u) * 1.4, 0, 1)                                       # thins toward the horns
    alpha = np.clip(alpha * ends, 0, 1)
    streak = 0.5 + 0.5 * np.sin(u * 35.0 + np.sin(v * 9.0) * 2.0) * np.sin(u * 13.0 + 1.7) * np.cos(v * 11.0 + u * 7.0)
    green = np.clip(0.3 + 0.55 * streak ** 2, 0, 1) * np.ones_like(v)
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., 1] = (green * 255).round().astype(np.uint8)
    rgba[..., 3] = (alpha * 255).round().astype(np.uint8)
    return rgba


def _texconv():
    import json
    tools = json.load(open(os.path.join(REPO, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
    return os.path.join(os.path.dirname(tools['xedit']), 'Edit Scripts', 'Texconvx64.exe')


def write_texture(modlist, name, rgba):
    """RGBA uint8 array -> textures\\zenderal\\rage\\<name>.dds (BC3, alpha kept through the mips) in both mods."""
    import subprocess, tempfile
    from PIL import Image
    tc = _texconv()
    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, name + '.png')
        Image.fromarray(rgba, 'RGBA').save(png)
        for mod in (rr.OUT_MOD, PC_MOD):
            dst_dir = os.path.join(modlist, 'mods', mod, 'textures', 'zenderal', 'rage')
            os.makedirs(dst_dir, exist_ok=True)
            r = subprocess.run([tc, '-nologo', '-y', '-f', 'BC3_UNORM', '-sepalpha', '-o', dst_dir, png], capture_output=True, text=True)
            assert r.returncode == 0, r.stdout + r.stderr
            for f_ in os.listdir(dst_dir):
                if f_.lower() == name + '.dds' and f_ != name + '.dds':
                    os.replace(os.path.join(dst_dir, f_), os.path.join(dst_dir, name + '.dds'))
            assert os.path.isfile(os.path.join(dst_dir, name + '.dds'))


def write_claw_texture(modlist):
    rgba = claw_texture()
    write_texture(modlist, 'clawblood', rgba)
    return rgba


def winning_file(modlist, rel, profile='Ultra'):
    """The enabled MO2 mod's copy of a loose file that wins in `profile` (MO2 order: last enabled mod in modlist.txt is
    lowest priority; the file lists mods highest priority first)."""
    enabled = [l[1:].strip() for l in open(os.path.join(modlist, 'profiles', profile, 'modlist.txt'), encoding='utf-8-sig') if l.startswith('+')]
    for m in enabled:
        f_ = os.path.join(modlist, 'mods', m, rel)
        if os.path.isfile(f_):
            return f_
    raise FileNotFoundError(rel)


def decode_dds(path):
    """RGBA uint8 (H, W, 4) of a DDS through texconv (top mip)."""
    import subprocess, tempfile
    from PIL import Image
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([_texconv(), '-nologo', '-y', '-ft', 'png', '-f', 'R8G8B8A8_UNORM', '-m', '1', '-o', tmp, path],
                           capture_output=True, text=True)
        outs = [f_ for f_ in os.listdir(tmp) if f_.lower().endswith('.png')]
        assert r.returncode == 0 and outs, f'texconv failed on {path}: {r.stdout}{r.stderr}'
        return np.array(Image.open(os.path.join(tmp, outs[0])).convert('RGBA'))


def ramp_palette(ramp, scale, alpha):
    """A palette with the ramp's DISPLAYED colours along U (every row the same, pre-divided by the shader's base scale)
    and the alpha channel of `alpha` (H, W)."""
    h, w = alpha.shape
    u = np.linspace(0.0, 1.0, w)
    us = np.array([r[0] for r in ramp])
    rgb = np.stack([np.interp(u, us, [r[1][c] for r in ramp]) for c in range(3)], axis=-1) / scale
    assert rgb.max() <= 1.0 + 1e-6, f'ramp peak {rgb.max() * scale:.2f} over the scale {scale}'
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = np.round(np.clip(rgb, 0, 1) * 255)[None, :, :]
    out[..., 3] = alpha
    return out


# Shadow Carve's two strip systems drew as translucent pink SHEETS with the blood streaks on them (curator's recording
# 2026-12-08 19:41). The shader reads the palette's alpha at (texture alpha, computed alpha); a strip is long and thin, so
# the GPU samples bloodstreams01 at a low mip, where its alpha is the texture's AVERAGE (~21/255) everywhere, and
# Glorious Gradients' alpha ramp already gives 10-20% at that column: a uniform fill over the whole strip. Every look
# palette's alpha channel now has a dead zone: texture alpha below ALPHA_DEAD maps to 0, the rest is the original ramp
# resampled over the remaining columns (magnified sheets keep their streaks, minified ones go clear).
ALPHA_DEAD = 0.25


def dead_zone(alpha):
    h, w = alpha.shape
    c0 = int(round(w * ALPHA_DEAD))
    out = np.zeros_like(alpha)
    src = np.linspace(0, w - 1, w - c0)
    for r in range(h):
        out[r, c0:] = np.round(np.interp(src, np.arange(w), alpha[r].astype(np.float32))).astype(np.uint8)
    return out


def write_look_palettes(modlist):
    """The LOOK palettes: each look's ramp on gradblood's alpha (<pal>.dds) and gradblood02's (<pal>02.dds)."""
    alphas = {GRAD1: dead_zone(decode_dds(winning_file(modlist, GRAD1))[..., 3]), GRAD2: dead_zone(decode_dds(winning_file(modlist, GRAD2))[..., 3])}
    done = set()
    for look in (DEFAULT_LOOK, *LOOK.values()):
        if look['pal'] in done:
            continue
        done.add(look['pal'])
        for grad, alpha in alphas.items():
            name = LOOK_PAL(look, grad).split(BS)[-1][:-4]
            write_texture(modlist, name, ramp_palette(look['ramp'], look['scale'], alpha))
            print(f'palette {name}.dds ({alpha.shape[1]}x{alpha.shape[0]}, alpha of {grad.split(BS)[-1]})')
            for fac in sorted({v for m, d in SHAPE_ALPHA.items() for v in d.values() if LOOK.get(m, DEFAULT_LOOK) is look}):
                a2 = np.round(alpha.astype(np.float32) * fac).astype(np.uint8)
                write_texture(modlist, f'{name}_a{round(fac * 100)}', ramp_palette(look['ramp'], look['scale'], a2))
                print(f'palette {name}_a{round(fac * 100)}.dds (alpha x{fac:.2f})')


def trim_recipe_mesh(modlist, name):
    """tools/01's mesh from the standalone mod with RECIPE_TRIM applied; written to both mods by main()."""
    src = os.path.join(rr.BUILD_DIR, name)                 # tools/01's pristine copy: the mods' copies are this tool's output
    assert os.path.isfile(src), f'run tools/01 first: {src}'
    cfg = RECIPE_TRIM[name.lower()]
    fn = FluffNif(src)
    gone = rr.detach_clouds(fn, tuple(cfg.get('detach', ())), ())
    n = nifse.Nif(bytes(fn.data))
    dimmed = bloodened = whitened = retextured = coloured = 0
    for k in range(len(n.blocks)):
        if n.btype(k) not in rr.DRAWN_TYPES:
            continue
        b = n.blocks[k]
        nm = (n.string(struct.unpack_from('<i', b, 0)[0]) or '').lower()
        if nm in cfg.get('retexture', {}):
            sh, _ = shape_refs(b)
            s = n.blocks[sh]
            f = effect_shader(s)
            n.blocks[sh] = set_string(s, f['src_at'], globals()[cfg['retexture'][nm]])
            retextured += 1
        if nm in cfg.get('pal_color', ()):
            sh, _ = shape_refs(b)
            s = n.blocks[sh]
            f = effect_shader(s)
            f1, f2 = struct.unpack_from('<2I', s, f['flags1'])
            struct.pack_into('<2I', s, f['flags1'], f1 | F1_PAL_COLOR, f2)
            coloured += 1
        if nm in cfg.get('base_white', ()):
            sh, _ = shape_refs(b)
            s = n.blocks[sh]
            f = effect_shader(s)
            struct.pack_into('<3f', s, f['base'], 1.0, 1.0, 1.0)
            whitened += 1
        if nm in cfg.get('blooden', ()):
            sh, al = shape_refs(b)
            s = n.blocks[sh]
            f = effect_shader(s)
            f1, f2 = struct.unpack_from('<2I', s, f['flags1'])
            struct.pack_into('<2I', s, f['flags1'], f1 | F1_EXT_EMIT, f2 | F2_EFFECT_LIGHTING)
            struct.pack_into('<4f', s, f['base'], 1.0, 1.0, 1.0, struct.unpack_from('<f', s, f['base'] + 12)[0])
            struct.pack_into('<f', s, f['base'] + 16, 1.0)
            assert al >= 0 and n.btype(al) == 'NiAlphaProperty', nm
            ab = n.blocks[al]
            o = nifse.net_end(ab)
            flags = struct.unpack_from('<H', ab, o)[0]
            struct.pack_into('<H', ab, o, (flags & ~0x1FF) | 1 | (SRC_ALPHA << 1) | (INV_SRC_ALPHA << 5))
            bloodened += 1
        if nm in cfg.get('dim', {}):
            sh, _ = shape_refs(b)
            s = n.blocks[sh]
            f = effect_shader(s)
            r, g, b_ = struct.unpack_from('<3f', s, f['base'])
            m = cfg['dim'][nm]
            struct.pack_into('<3f', s, f['base'], r * m, g * m, b_ * m)
            dimmed += 1
    assert dimmed == len(cfg.get('dim', {})), (name, dimmed)
    assert bloodened == len(cfg.get('blooden', ())), (name, bloodened)
    assert whitened == len(cfg.get('base_white', ())), (name, whitened)
    assert retextured == len(cfg.get('retexture', {})), (name, retextured)
    assert coloured == len(cfg.get('pal_color', ())), (name, coloured)
    print(f'  {name}: {gone} detached, {dimmed} dimmed, {bloodened} drawn as blood')
    return n.tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--modlist', default=r'E:\Zenderal')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    built = build(a.modlist)
    if not a.dry_run:
        write_claw_texture(a.modlist)
        write_look_palettes(a.modlist)
    for name in rr.MESHES:
        if name.lower() in REVERTED:
            print(f'{name}: not written here (tools/07: the pre-2026-12-08 build)')
            continue
        if name.lower() in rr.BLOOD_MESHES and name.lower() not in VIA_BLOOD:
            data = trim_recipe_mesh(a.modlist, name)
            print(f'{name}: tools/01 build (recipe palettes) with ' + ', '.join(RECIPE_TRIM[name.lower()].get('detach', ())) + ' detached')
        else:
            data, log = built[name]
            print(chr(10).join(log))
        if a.dry_run:
            continue
        outs = [(name, data)] + [(vn, variant(data, drop)) for vn, drop in VARIANTS.get(name.lower(), {}).items()]
        for mod in (rr.OUT_MOD, PC_MOD):
            for fn, fd in outs:
                dst = os.path.join(a.modlist, 'mods', mod, 'meshes', 'KittyClass_DarkWarrior', fn)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                open(dst, 'wb').write(fd)
                assert open(dst, 'rb').read() == fd
        for fn, _ in outs[1:]:
            print(f'  {fn}: one stroke, no centre particles')
    if not a.dry_run:
        print(f'{len(built)} meshes -> {rr.OUT_MOD} + {PC_MOD}')


if __name__ == '__main__':
    main()
