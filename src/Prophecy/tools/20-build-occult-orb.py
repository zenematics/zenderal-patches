r"""Soulglass, the Occult tree's implement (curator 2026-12-31: "a floating Crystal ball / Orb shrouded in dark flames which
would serve as the catalyst for using the spells, similar to how the Wand works"; on the three renders, "C" = Skyrim's Sigil
Stone, then "like this" on a screenshot of the Atronach Forge's stone; the magic is violet, FW's Colour preset 1).

The mesh: Skyrim's meshes/clutter/quest/sigilstone.nif (in Enderal's own Skyrim - Meshes0.bsa: SureAI ships it, no permission
needed), every block kept - the rotating darkness and flare scrolls, the four turning cloud spheres with their alpha-test
controllers, the additive sphere, the stone - edited in place, byte for byte, by src/Prophecy/tools/_nifblocks.py:
  - the collision dropped and BSXFlags cut to Animated (the stone's 195 = Articulated + Dynamic + Havok + Animated: equipped, the
    engine ran its dynamic rigid body and the orb fell to the player's feet, first test 2026-12-31 10:58; the wand's nif has no
    collision either); the BSOrderedNode that parents every shape scaled ORB_SCALE (the shapes carry their own 2.23 on raw 5.84 = a 13-unit
    stone -> ORB_SCALE * 13 radius; the root's transform is not what the engine scales by) and moved ORB_OFFSET in the WEAPON node's frame
    (its +z is the palm's normal: the skinned palm of malehands_1.nif mapped through the skeleton's R Hand and WEAPON transforms
    spans z -4..+1 with the grip centre inside the palm and the wrist at z -2.4; x runs toward the wrist, y out past the thumb
    = the sword's blade). The orb floats ORB_OFFSET[2] units out of the open palm, so the cast pose presents it;
  - the stone's glow map replaced by our own, textures\zenderal\prophecy\orb\sigil_g.dds: the vanilla SigilStone_g.dds
    (white runes) coloured RUNE_GLOW, and its diffuse's red haze shifted to violet (sigil_d.dds, HUE_SHIFT) - our copies, the
    vanilla files stay; the darkness / flare scrolls and the cloud spheres' emissive colours retinted to DARK_FLAME / CLOUD;
  - the root renamed ZP_OccultOrb and given the root NiStringExtraData no `Prn` (not a weapon any more) (traps.md;
    the wand carries it too): without it the second test (2026-12-31 11:14) drew the orb at the player's feet, WEAPON childless.
    Drawn, the engine hangs it on WEAPON; sheathed, on the
    sword node.
The same file is the first-person model.

    python src/Prophecy/tools/20-build-occult-orb.py            (needs PIL + numpy: plain python, not -I)
Writes src/Prophecy/orb/meshes/zenderal/prophecy/orb/soulglass.nif and the two textures; the Prophecy mod folder ships them
(build/manifest.json's Prophecy release copies src/Prophecy/orb). tools/01 writes the WEAP (ORB_MESH, ORB_BOUNDS).
"""
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _nifblocks import Nif, sized  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'src', 'Prophecy', 'tools'))
import _bsa  # noqa: E402   (the repo's BSA reader: tools/05 reads Enderal's archives with it)

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'src', 'Prophecy', 'orb')
MESH_REL = 'meshes/zenderal/prophecy/orb/soulglass.nif'
TEX_REL = 'textures/zenderal/prophecy/orb'
ORB_SCALE = 0.36              # the stone is 13 units (raw 5.84 x the shapes' 2.23) -> a 4.7-unit orb (the renders: a palm-sized sphere)
HAND_OFFSET = (0.5, -5.7, -3.0)   # hand-frame (0, -10.0, 5.75): the stone (visible radius 5.2-5.7: bsphere 6.5-7.2 x shape 2.23 x 0.36)
                                  # hovers ~4.5 units clear of the open palm (reference picture; at 5 out it clipped the hand).
                                  # Earlier: the hand art (curator 2026-12-31: a worn item whose animations are a spell's; "I want the hand to be under
                                  # the orb, cradling it"): the stone's nif is the hidden spell's casting art, attached under the hand's magic
                                  # node. Measured on the skeleton (NPC L Hand frame, fingers along +z, palm facing -y): LMag sits at
                                  # (-0.5, -4.29, 8.75), i.e. at the knuckles and 4.3 out of the palm, with the hand's own axes. The first cut
                                  # (0, -6.5, 0) put the orb 10.8 out, past the fingertips. This seats its centre at hand-frame (0, -5.0, 5.75):
                                  # over the middle of the palm, 5 out of it, so the cupped self-cast fingers wrap the lower half of a
                                  # ~4.7-radius stone. soulglass.nif (the inventory model) sits centred.
HAND_MESH_REL = MESH_REL[:-4] + '_hand.nif'
# The orb's hands (curator 2026-12-31: "tiny little hands with smoke reach out of the orb as part of its effects ... randomise multiple
# hands from different angles"): Forbidden Witchcraft's Hands of the Grave arm (fosa01.nif: one skinned arm on a 26-bone chain
# MVL_X00..X25, posed by FW's DLL at runtime; its smoke a set of unit quads) copied HAND_COUNT times into the hand nif under holder nodes
# ZP_OrbHand{i} on the stone's surface, each rotated so its +z (the arm's length) points out of the stone, plus 3 smoke quads in
# billboard nodes ZP_OrbHand{i}_Smoke{j}. ZenProphecyRage.dll 1.59.0 animates them (holder scale/translate, finger curl, smoke rise);
# authored at the FULL scale, the DLL hides them until an arm rises. Textures stay FW's own (referenced from its BSA); the arm's
# geometry is copied (MarVell117 gave the curator modification permission: credit him).
FW_BSA = ('Marvellite - Forbidden Witchcraft', 'Marvellite - Forbidden Witchcraft.bsa')   # under tools.json modsDir
FW_PIT = 'meshes' + chr(92) + 'marvellite' + chr(92) + 'forbiddenwitchcraft' + chr(92) + 'fosa01.nif'
HAND_COUNT = 6
HAND_SCALE = 0.085                 # the 150-unit arm -> 12.75 units in the ordered node's frame = 4.6 world units, 0.9 stone radii (19:10 'a little smaller again'; 0.11 after the 18:50 screenshot at 0.25: 'reduce by 55%') (14.5 there, 5.2 world), so the
                                   # arms clear the mist veils (radius 22-30) and reach into the black clouds (30-48). 0.067 until 18:25 (curator: one arm seen,
                                   # at the top of the orb, 'so small its barely noticeable': the rest never cleared the glass and the mist)
HAND_RADIUS = 13.5                 # the holders sit just inside the glass
HAND_SMOKES = 0                    # smoke puffs on each arm's hand; 3 until 19:20 on 2026-12-31 (curator: 'the arms also seem to have a cloud attached to the hand, remove that').
                                   # The DLL tolerates the missing ZP_OrbHand{i}_Smoke{j} nodes (OrbHandsTick skips a smoke it cannot find)
SMOKE_SCALE = 10.0 / HAND_SCALE    # the 1-unit smoke quad -> 10 ordered-node units = 3.6 world units a puff whatever the arm's scale; the DLL multiplies this base by its smokeScale
SMOKE_TINT = (0.55, 0.25, 0.85, 1.0)  # violet smoke (FW's is white, tinted by its DLL)
CLOUD_COUNT = 16                   # 8 black clouds + 8 mist veils round the orb (curator 2026-12-31: "the same clouds as the spells from the talents" = FW's smoke quads; 16:40 'shroud the orb in more mist')
CLOUD_RADII = (34, 44, 30, 40, 48, 32, 42, 38, 24, 28, 22, 30, 26, 24, 29, 23)   # the 8 mist veils hug the glass (radius 14.5)   # in the ordered node's units (x0.36 in the world): 1-2 orb radii off the glass (14.5), scattered,
                                   # not a ring: at 18.5 the eight puffs merged into a grey rim round the orb (curator 14:05: 'the orb now looks different')
# MEASURED 17:05 with PyNifly: FW's MVL_Humo32 is a 1 x 1 unit quad (NOT 3.5: that was its node's scale in the pit), so a scale here is
# the cloud's size in the ordered node's units (x0.36 in the world). Clouds 8-11 world units (the stone is ~10 across), mist 12-17.
CLOUD_SCALES = (9, 8, 10, 7, 9, 8, 10, 8, 14, 13, 16, 14, 15, 12, 14, 17)   # 17:40 "now too big": x0.55 of the measured first cut; 18:40 "a slight more": x0.8; 19:45 "another 20%": x0.8   # x the 3.5-unit quad: LARGE clouds of 18-32 units (6-11 in the world: orb-sized and bigger; curator 16:20 'large black clouds swirling round the orb'; was 1.4-2.6)
CLOUD_TINT = (0.02, 0.005, 0.035, 1.0)                   # black with a trace of violet (was 0.09, 0.02, 0.15: the curator wants black)
MIST_TINT = (0.16, 0.09, 0.24, 1.0)                      # the 8 veils: a dim grey-violet mist, large and close, wrapping the stone
HAND_DIRS = [(0.0, -0.55, 0.83), (0.80, -0.50, 0.33), (-0.80, -0.50, 0.33), (0.50, -0.45, -0.74), (-0.50, -0.45, -0.74), (0.0, -0.95, 0.0)]
RUNE_GLOW = (0.30, 0.09, 0.52)        # 18:30 back to the 0.55-dim round's value ('this tone was good'); 20:15 had x0.7 (0.20, 0.06, 0.36)   # the runes' light: a deep violet (was 0.62, 0.22, 1.0: 'a little too bright purple', curator 16:20)
DARK_FLAME = (0.28, 0.06, 0.58, 1.0)  # 18:30 back to the 0.55-dim round's value; 20:15 had x0.6 (0.16, 0.03, 0.34)   # the stone's two fire scrolls: dark violet flames (was 0.50, 0.12, 1.0; vanilla 0.19, 0.04, 0.06 at x0.78: dark red; curator 2026-12-31 "add purple flames", then 'darken the orb')
FLAME_MULT = 1.5                      # 18:30 back to 1.5; 20:15 had 1.0   # their emissive multiple (vanilla 0.78, was 2.5): flames licking the stone without lighting it up
CLOUD = (0.03, 0.0, 0.06, 1.0)        # the cloud spheres (vanilla 0.035, 0, 0.008; was 0.06, 0, 0.12): a darker violet smoke
DIFFUSE_DIM = 0.32                    # (unused since 18:25, kept for the history) 20:15 'not dark enough': 0.55 -> 0.32   #
DIFFUSE_CURVE = (0.55, 0.55)          # 18:55 curator ('lets get it back to this', the 0.55 round's picture): the uniform 0.55 again. 18:30 had (0.30, 0.60) after
                                      # 'this tone was good with some darker tones' (in game it read as a flat painted purple: 'lost that marbled Orb look'); 18:30's note: the bright veins keep
                                      # ~that round's brightness (0.60) while dark texels drop to 0.30 (brightness x (lo + (hi - lo) * v^2)); 18:25's (0.22, 0.85)
                                      # after 'a little 1 toned now, I like having the light marbling in it still' was never seen in game   # the stone's diffuse brightness (16:20: the orb was too bright)
HUE_SHIFT = 0.78              # the diffuse's red haze -> violet (turns of the hue wheel: 0 red, 0.78 ~ 280 degrees)


_TOOLS = None


def tools():
    global _TOOLS
    if _TOOLS is None:
        import json
        _TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
    return _TOOLS


def read_bsa(name, path):
    """A file out of Enderal's own archives (tools.json gameRoot/Data; tools/_bsa.py reads them)."""
    d, l = _bsa.listing(os.path.join(tools()['gameRoot'], 'Data', name))
    return _bsa.read(d, l[path.lower()])


def retint_textures():
    import io
    g = Image.open(io.BytesIO(read_bsa('Skyrim - Textures3.bsa', r'textures\clutter\quest\sigilstone_g.dds'))).convert('L')
    d = Image.open(io.BytesIO(read_bsa('Skyrim - Textures3.bsa', r'textures\clutter\quest\sigilstone.dds'))).convert('RGBA')
    G = np.asarray(g).astype(np.float32) / 255.0
    glow = np.stack([G * c for c in RUNE_GLOW] + [np.ones_like(G)], -1)
    os.makedirs(os.path.join(OUT, *TEX_REL.split('/')), exist_ok=True)
    Image.fromarray((glow * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, *TEX_REL.split('/'), 'sigil_g.png'))
    # the diffuse: rotate the hue of every saturated texel (the red haze and the rune rims); the grey stone stays
    D = np.asarray(d).astype(np.float32) / 255.0
    import colorsys
    rgb = D[..., :3]; mx = rgb.max(-1); mn = rgb.min(-1); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    hsv = np.zeros_like(rgb)
    flat = rgb.reshape(-1, 3)
    out = np.empty_like(flat)
    for i, (r, gg, b) in enumerate(flat):
        h, s, v = colorsys.rgb_to_hsv(r, gg, b)
        lo, hi = DIFFUSE_CURVE
        out[i] = colorsys.hsv_to_rgb((h + HUE_SHIFT) % 1.0, s, v * (lo + (hi - lo) * v * v))
    D2 = D.copy(); D2[..., :3] = out.reshape(rgb.shape)
    Image.fromarray((D2 * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, *TEX_REL.split('/'), 'sigil_d.png'))
    return [os.path.join(OUT, *TEX_REL.split('/'), n) for n in ('sigil_g.png', 'sigil_d.png')]


def to_dds(pngs):
    """PNG -> DDS with texconv (tools.json) when present, else PIL's own DDS writer (uncompressed, mips off)."""
    import subprocess
    texconv = os.path.join(os.path.dirname(tools().get('xedit', '')), 'Edit Scripts', 'Texconvx64.exe')   # AspectLayout/tools/02's
    for p in pngs:
        dds = p[:-4] + '.dds'
        if os.path.isfile(texconv):
            r = subprocess.run([texconv, '-nologo', '-y', '-f', 'BC3_UNORM', '-o', os.path.dirname(p), p], capture_output=True, text=True)
            assert r.returncode == 0, r.stdout + r.stderr
            up = os.path.basename(p)[:-4] + '.DDS'
            if up in os.listdir(os.path.dirname(p)):   # texconv writes .DDS; the nif names .dds (Windows: same file to exists())
                os.rename(os.path.join(os.path.dirname(p), up), os.path.join(os.path.dirname(p), up[:-4] + '.tmp'))
                os.rename(os.path.join(os.path.dirname(p), up[:-4] + '.tmp'), dds)
        else:
            Image.open(p).convert('RGBA').save(dds)
        assert os.path.exists(dds), dds
        os.remove(p)
        print('  wrote', os.path.relpath(dds, ROOT))


def _avobj(b):
    """(controller offset, transform offset, offset after collision) of a NiAVObject block: name(4) nextra(4) extras ctrl(4) flags(4)
    T(12) R(36) scale(4) collision(4)."""
    ne, = struct.unpack_from('<I', b, 4); c = 8 + 4 * ne
    return c, c + 8, c + 8 + 56


def _node(name_idx, T, R, scale, children, billboard=None):
    b = bytearray(struct.pack('<iIiI', name_idx, 0, -1, 14)) + struct.pack('<3f', *T) + struct.pack('<9f', *R) + struct.pack('<fi', scale, -1)
    b += struct.pack('<I', len(children)) + struct.pack('<%di' % len(children), *children) + struct.pack('<I', 0)
    if billboard is not None:
        b += struct.pack('<H', billboard)
    return b


def _look_z(d):
    """A rotation whose third column is the unit vector d (the local +z points along d; column convention v_parent = R v_local)."""
    z = np.array(d, dtype=float); z /= np.linalg.norm(z)
    up = np.array([0.0, 0.0, 1.0]) if abs(z[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    x = np.cross(up, z); x /= np.linalg.norm(x); y = np.cross(z, x)
    return np.stack([x, y, z], axis=1)       # columns x, y, z


def add_hands(n):
    """Puts HAND_COUNT copies of Forbidden Witchcraft's pit arm, baked RIGID by _orbarm.py (7 pieces under the bone nodes the DLL moves),
    and 3 smoke quads each into the hand nif, under holders on the stone. Until 17:15 on 2026-12-31 the arm was copied SKINNED
    (NiSkinInstance on 26 custom bones): the engine binds a worn nif's skinned shapes to the actor skeleton by bone name, so they never
    drew. Rigid pieces stay in the nif's tree and follow the holder."""
    d, l = _bsa.listing(os.path.join(tools()['modsDir'], *FW_BSA))
    pit_bytes = _bsa.read(d, l[FW_PIT.lower()])
    f = Nif(pit_bytes)
    fname = lambda k: bytes(f.strings[struct.unpack_from('<i', f.blocks[k], 0)[0]])
    tmp = os.path.join(ROOT, 'build', 'tmp', 'orbarm'); os.makedirs(tmp, exist_ok=True)
    pit_path = os.path.join(tmp, 'fosa01.nif')
    with open(pit_path, 'wb') as fh:
        fh.write(pit_bytes)
    import _orbarm
    rig = Nif(open(_orbarm.bake(tools()['pynifly'], pit_path, os.path.join(tmp, 'arm_rigid.nif')), 'rb').read())
    rname = lambda k: bytes(rig.strings[struct.unpack_from('<i', rig.blocks[k], 0)[0]])
    assert rig.type_of(0) == 'BSFadeNode' and rname(0) == b'MVL_Fosa' and b'NiSkinInstance' not in rig.types, rig.types
    # a smoke quad: MVL_Humo32 (an effect-shader quad on FWHumo.dds) with its shader and alpha
    smoke = next(k for k in range(len(f.blocks)) if f.type_of(k) == 'BSTriShape' and fname(k) == b'MVL_Humo32')
    b = f.blocks[smoke]; _, _, after = _avobj(b); sskin, sshader, salpha = struct.unpack_from('<iii', b, after + 16)
    assert sskin == -1 and f.type_of(sshader) == 'BSEffectShaderProperty' and f.type_of(salpha) == 'NiAlphaProperty', (sskin, f.type_of(sshader), f.type_of(salpha))
    stex, _ = sized(f.blocks[sshader], 8 + 4 * struct.unpack_from('<I', f.blocks[sshader], 4)[0] + 28); assert b'FWHumo' in bytes(stex), bytes(stex)

    for ty in (b'BSLightingShaderProperty', b'NiAlphaProperty', b'NiBillboardNode', b'NiNode'):
        if ty not in n.types:
            n.types.append(ty)
    tix = {ty: n.types.index(ty.encode()) for ty in ('BSLightingShaderProperty', 'NiAlphaProperty', 'NiBillboardNode', 'NiNode', 'BSTriShape',
                                                     'BSShaderTextureSet', 'BSEffectShaderProperty')}

    def add(block, ty, unnamed=False):
        block = bytearray(block)
        if unnamed:                       # a copied property keeps its source's name-string INDEX otherwise, which points into our table
            # BSLightingShaderProperty starts with the SHADER TYPE and names itself at offset 4; the others name themselves at 0.
            # Clearing offset 0 on a lighting shader makes the type 0xFFFFFFFF, no material is created, and the game crashes
            # loading the nif (write to 0xC in the loader; crash-2026-12-31-13-19-57, the orb's first equip).
            struct.pack_into('<i', block, 4 if ty == 'BSLightingShaderProperty' else 0, -1)
            if ty == 'BSLightingShaderProperty':
                assert struct.unpack_from('<I', block, 0)[0] in (0, 2), struct.unpack_from('<I', block, 0)   # FW's arm is a Glow Map shader; _orbarm bakes it Default + Own_Emit
        n.blocks.append(block); n.tidx.append(tix[ty]); return len(n.blocks) - 1

    def string(s):
        n.strings.append(s); return len(n.strings) - 1

    holders = []
    pieces_per_arm = sum(1 for k in range(len(rig.blocks)) if rig.type_of(k) == 'BSTriShape')
    for i in range(HAND_COUNT):
        # the baked arm: every block but the root, indices reserved first so refs can be remapped
        body = [k for k in range(1, len(rig.blocks))]
        new = {k: len(n.blocks) + j for j, k in enumerate(body)}
        for k in body:
            ty = rig.type_of(k); bb = bytearray(rig.blocks[k])
            if ty == 'NiNode':
                struct.pack_into('<i', bb, 0, string(b'ZP_OrbHand%d_%s' % (i, rname(k)[4:])))     # MVL_X07 -> ZP_OrbHand3_X07
                _, _, after = _avobj(bb); nc, = struct.unpack_from('<I', bb, after)
                ch = struct.unpack_from('<%di' % nc, bb, after + 4); assert all(c in new for c in ch), ch
                struct.pack_into('<%di' % nc, bb, after + 4, *[new[c] for c in ch])
                add(bb, 'NiNode')
            elif ty == 'BSTriShape':
                struct.pack_into('<i', bb, 0, string(b'ZP_OrbHand%d_%s' % (i, rname(k).replace(b'Piece_', b'Piece'))))
                _, _, after = _avobj(bb); skin, shader, alpha = struct.unpack_from('<iii', bb, after + 16)
                assert skin == -1 and rig.type_of(shader) == 'BSLightingShaderProperty' and rig.type_of(alpha) == 'NiAlphaProperty', (skin, shader, alpha)
                struct.pack_into('<iii', bb, after + 16, -1, new[shader], new[alpha]); add(bb, 'BSTriShape')
            elif ty == 'BSLightingShaderProperty':
                ne, = struct.unpack_from('<I', bb, 8); ts_off = 12 + 4 * ne + 28; texset, = struct.unpack_from('<i', bb, ts_off)
                assert rig.type_of(texset) == 'BSShaderTextureSet'
                struct.pack_into('<i', bb, ts_off, new[texset]); add(bb, 'BSLightingShaderProperty', unnamed=True)
            elif ty == 'NiAlphaProperty':
                add(bb, 'NiAlphaProperty', unnamed=True)
            elif ty == 'BSShaderTextureSet':
                add(bb, 'BSShaderTextureSet')
            else:
                raise AssertionError(ty)
        root_bone = next(k for k in body if rig.type_of(k) == 'NiNode' and rname(k) == b'MVL_X00')
        smokes = []
        for j in range(HAND_SMOKES):
            es = bytearray(f.blocks[sshader]); _, j2 = sized(es, 8 + 4 * struct.unpack_from('<I', es, 4)[0] + 28)
            struct.pack_into('<4f', es, j2 + 20, *SMOKE_TINT)       # emissive colour (after the sized source-texture string)
            ses = add(es, 'BSEffectShaderProperty', unnamed=True); sal = add(f.blocks[salpha], 'NiAlphaProperty', unnamed=True)
            q = bytearray(f.blocks[smoke]); struct.pack_into('<i', q, 0, string(b'ZP_OrbHand%d_SmokeQuad%d' % (i, j))); _, _, after = _avobj(q)
            struct.pack_into('<iii', q, after + 16, -1, ses, sal); nq = add(q, 'BSTriShape')
            smokes.append(add(_node(string(b'ZP_OrbHand%d_Smoke%d' % (i, j)), (0.0, 0.0, 131.0), np.eye(3).ravel(), SMOKE_SCALE, [nq], billboard=0), 'NiBillboardNode'))
        R = _look_z(HAND_DIRS[i]); z = R[:, 2]
        holders.append(add(_node(string(b'ZP_OrbHand%d' % i), tuple(z * HAND_RADIUS), tuple(R.ravel()), HAND_SCALE, [new[root_bone]] + smokes), 'NiNode'))
    # the dark clouds: FW's smoke quad again, tinted near-black, in billboards round the stone (ZenProphecyRage.dll 1.60.0 orbits them)
    clouds = []
    for i in range(CLOUD_COUNT):
        es = bytearray(f.blocks[sshader]); _, j = sized(es, 8 + 4 * struct.unpack_from('<I', es, 4)[0] + 28)
        struct.pack_into('<4f', es, j + 20, *(CLOUD_TINT if i < 8 else MIST_TINT))
        ses = add(es, 'BSEffectShaderProperty', unnamed=True); sal = add(f.blocks[salpha], 'NiAlphaProperty', unnamed=True)
        q = bytearray(f.blocks[smoke]); struct.pack_into('<i', q, 0, string(b'ZP_OrbCloudQuad%d' % i)); _, _, after = _avobj(q)
        struct.pack_into('<iii', q, after + 16, -1, ses, sal); nq = add(q, 'BSTriShape')
        az = 2 * np.pi * (i % 8) / 8 + (0.3 if i % 2 else 0.0) + (0.39 if i >= 8 else 0.0); el = (-0.45, 0.2, 0.5, -0.15, 0.35, -0.5, 0.05, 0.4, 0.1, -0.3, 0.45, -0.1, 0.3, -0.45, 0.0, 0.25)[i]
        rr = CLOUD_RADII[i]; pos = (rr * np.cos(el) * np.cos(az), rr * np.cos(el) * np.sin(az), rr * np.sin(el))
        clouds.append(add(_node(string(b'ZP_OrbCloud%d' % i), pos, np.eye(3).ravel(), CLOUD_SCALES[i], [nq], billboard=0), 'NiBillboardNode'))
    # the holders and clouds become children of the ordered node (block 6) that carries every shape of the stone
    b = n.blocks[6]; _, _, after = _avobj(b); nc, = struct.unpack_from('<I', b, after)
    ch = list(struct.unpack_from('<%di' % nc, b, after + 4)) + holders + clouds
    n.blocks[6] = bytearray(b[:after] + struct.pack('<I', len(ch)) + struct.pack('<%di' % len(ch), *ch) + b[after + 4 + 4 * nc:])
    print(f'  hands: {HAND_COUNT} arms ({pieces_per_arm} rigid pieces each, no skin) + {HAND_SMOKES * HAND_COUNT} smoke quads + {CLOUD_COUNT} clouds from {FW_PIT}')


def build_nif(offset, rel, hands=False):
    n = Nif(read_bsa('Skyrim - Meshes0.bsa', r'meshes\clutter\quest\sigilstone.nif'))
    assert n.strings[0] == b'SigilStone' and n.type_of(0) == 'BSFadeNode', n.strings[:2]
    n.strings[0] = b'ZP_OccultOrb'
    # the root: name(4) nextra(4) extra*4 controller(4) flags(4) T(12) R(36) scale(4) collision(4) - no collision
    b = n.blocks[0]; ne, = struct.unpack_from('<I', b, 4); i = 8 + 4 * ne + 8
    assert struct.unpack_from('<i', b, i + 52)[0] == 5 and n.type_of(5) == 'bhkCollisionObject'
    struct.pack_into('<i', b, i + 52, -1)
    assert struct.unpack_from('<I', n.blocks[1], 4)[0] == 195 and n.type_of(1) == 'BSXFlags'
    struct.pack_into('<I', n.blocks[1], 4, 1)                      # Animated only
    # the ordered node under the root parents every shape: its transform is what the engine applies to all of them
    b = n.blocks[6]; assert n.type_of(6) == 'BSOrderedNode'
    ne, = struct.unpack_from('<I', b, 4); i = 8 + 4 * ne + 8
    assert struct.unpack_from('<f', b, i + 48)[0] == 1.0
    struct.pack_into('<3f', b, i, *offset); struct.pack_into('<f', b, i + 48, ORB_SCALE)
    # 20:15 (curator: "has this see through globe thats quite noticable"): Fx_SphereAdditive, the vanilla stone's environment-mapped glass shell
    # (BSLightingShaderProperty type 1, a blended alpha), shrunk to nothing; the block stays so nothing else renumbers
    glass = next(k for k in range(len(n.blocks)) if n.type_of(k) == 'BSTriShape' and n.strings[struct.unpack_from('<i', n.blocks[k], 0)[0]] == b'Fx_SphereAdditive')
    gb = n.blocks[glass]; gne, = struct.unpack_from('<I', gb, 4); gi = 8 + 4 * gne + 8
    # 19:55: the shell keeps the VANILLA scale (2.2287, the same as the stone: it is the stone's glass). The 18:55 restore wrote 1.0 and hid the
    # shell inside the stone (no highlight, flat purple: "it doesn't look like you changed it"); 20:15 had 0.0001 after 'see through globe'
    assert abs(struct.unpack_from('<f', gb, gi + 48)[0] - 2.2287) < 1e-3, struct.unpack_from('<f', gb, gi + 48)
    tinted = 0
    for k, blk in enumerate(n.blocks):
        t = n.type_of(k)
        if t == 'BSEffectShaderProperty':
            ne, = struct.unpack_from('<I', blk, 4); i = 8 + 4 * ne; tex, j = sized(blk, i + 28)
            em = struct.unpack_from('<4f', blk, j + 20)
            if b'FXFireScrollTile02' in tex:
                assert abs(em[0] - 0.192) < 0.01, em; struct.pack_into('<4f', blk, j + 20, *DARK_FLAME)
                assert abs(struct.unpack_from('<f', blk, j + 36)[0] - 0.78) < 0.01; struct.pack_into('<f', blk, j + 36, FLAME_MULT); tinted += 1
            elif b'CloudTile' in tex:
                assert abs(em[0] - 0.035) < 0.01, em; struct.pack_into('<4f', blk, j + 20, *CLOUD); tinted += 1
            else:
                assert b'Black.dds' in tex, tex      # the additive sphere: left alone
        if t == 'BSShaderTextureSet':
            c, = struct.unpack_from('<I', blk, 0); j = 4; texs = []
            for _ in range(c):
                s, j = sized(blk, j); texs.append(s)
            if any(b'SigilStone.dds' in s for s in texs):
                new = []
                for s in texs:
                    if s.endswith(b'SigilStone.dds'): s = (TEX_REL.replace('/', '\\') + '\\sigil_d.dds').encode()
                    if s.endswith(b'SigilStone_g.dds'): s = (TEX_REL.replace('/', '\\') + '\\sigil_g.dds').encode()
                    new.append(s)
                assert new != texs, texs
                nb = bytearray(struct.pack('<I', c))
                for s in new: nb += struct.pack('<I', len(s)) + s
                n.blocks[k] = nb; tinted += 1
    assert tinted == 7, tinted      # 2 fire scrolls + 4 cloud spheres + the stone's texture set
    if hands:
        add_hands(n)
    out = os.path.join(OUT, *rel.split('/'))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(n.dumps())
    chk = Nif(open(out, 'rb').read()); assert len(chk.blocks) == len(n.blocks) and chk.strings[0] == b'ZP_OccultOrb'
    print('  wrote', os.path.relpath(out, ROOT), len(n.blocks), 'blocks')


if __name__ == '__main__':
    to_dds(retint_textures())
    build_nif((0.0, 0.0, 0.0), MESH_REL)      # the inventory model
    build_nif(HAND_OFFSET, HAND_MESH_REL, hands=True)   # the hand art, with the hands
