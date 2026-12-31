r"""Build `Zenderal - Crystal Reflections` from the installed list -- never hand-edit its files.

Why: under Bottled Shaders (Community Shaders) the Crystal Forest crystals look matte; under the ENB
the list used in its alpha they were glossy. Enderal's crystals are multi-layer parallax shapes
(BSLightingShaderProperty type 11) with a fixed reflection map, `textures\cubemaps\Chitin_e.dds`.
Bottled's `Lighting.hlsl` (the env-map block, `if (envSize.x == 1 && envSize.y == 1)`) gives a shape
live, scene-based reflections only when its env texture is 1x1 (or it is a complex material, or
Vanilla Fresnel's list-wide Auto Cubemaps Conversion is on, which the list leaves off). Otherwise it
samples the dull fixed Chitin map. ENB replaced those reflections with its own.

So this copies each WINNING crystal mesh and points only its crystal shapes' cubemap slot at
`textures\cubemaps\ZCryst_e.dds`, a 1x1 cubemap this script writes. Bottled reads a 1x1 env texture
as "dynamic cubemap": face +Y must be black (its test), face +X holds the material: RGB = F0 in game
gamma, A = roughness (must be < 1, or Bottled falls back to F0 1.0). The new path has the same length
as the old one, so the edit is 30 bytes in place per shape; every other byte stays.

Scope: meshes whose path matches `crystal`/`sigilstone` (loose in an enabled mod, or in Enderal's and
Skyrim's archives), minus creatures (`meshes\enderal\actors\`), and within them only shapes with
shader type 11, a `crystal` diffuse and the Chitin cubemap. Asserted per shape.

The meshes are the mod authors' (ETATU, SMIM, PG Patcher Output, SureAI), so they are generated from
the user's install, never committed. The MO2 mod sits at the TOP of the meshes block, above
Collision MOPP Fix and PG Patcher Output, so it wins over both; rerun after either is regenerated, and
after any crystal mesh mod changes. This script never reads its own mod as a source.

Usage:  python 01-build-crystal-meshes.py [--check] [--dry-run]
"""
import os
import re
import shutil
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'HorseCloakFluffFix', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SettingsApplier', 'tools', 'capture'))
from nif import Nif, Reader  # noqa: E402
import bsa  # noqa: E402

Z = 'E:/Zenderal'
DATA = Z + '/Stock Game/Data/'
PROFILE = 'Ultra'
MOD = 'Zenderal - Crystal Reflections'
# Archives, highest priority first (E - Update loads last and wins).
ARCHIVES = ('E - Update.bsa', 'E - Meshes.bsa', 'Skyrim - Meshes1.bsa', 'Skyrim - Meshes0.bsa')
PATH_RE = r'(?i)^meshes[\\/].*(crystal|sigilstone)[^\\/]*\.nif$'
EXCLUDE_RE = r'(?i)^meshes[\\/](enderal[\\/]actors|clutter[\\/]blackreach)[\\/]'
# 2026-12-09: clutter\blackreach = the blue _00E_CrystalBlue_* crystals SureAI scattered in the desert (~90 refs);
# reworked they read as icy blue rocks there (curator). Left stock: not written, not lit.
# Round 11 (curator: the mounds round the crystals look odd): piles and bases keep the winner's own
# material. They are still written, byte for byte, so tool 02 lights them.
# Round 12 (curator: the mounds still look bad on their own material): their glow only, dimmed, and no
# Light Placer light of their own (02 lights only meshes carrying our interior).
MOUND_EMISSIVE_SCALE = 0.25
# Round 13 (curator: "the mounds ... should be snow"): their texture sets point at the landscape snow (the
# list's winner, by path, nothing copied), glow and reflection off. Paths differ in length, so the texture
# set blocks are rebuilt with the StingAndRise SE splicer.
MOUND_SNOW = False   # round 14: the alpha's mounds are crystal, not snow
# Round 14 (curator's alpha screenshot: faceted, high-contrast crystal surface on crystals AND mounds): Bottled
# shows the MLP inner layer on most of the surface, so the inner layer becomes the crystal's own diffuse; the
# mounds get the crystals' full treatment.
INNER_IS_DIFFUSE = False   # round 20
# Round 15 (curator: "not even close"): drop multi-layer parallax. Crystal shaders become type 1 (Environment
# Map, Skyrim's glass/gem shader) with the Environment_Mapping flag: the diffuse's facets show, the cube
# reflects on top. The MLP block's 5 trailing floats become one env map scale.
AS_ENVMAP = False   # round 20: back to the stock MLP shader
# Round 15's first build crashed on load (crystal04Pink, envmap material setup ID 107347 read float 1.0 as a
# pointer): it kept SLSF2 0x09008001, whose Back_Lighting (bit 24) asks for a back-light texture the Envmap
# material lacks. Now as Enderal's own type-1 crystal (crystalbase01blue_nosmooth): SLSF2 = ZBuffer_Write only,
# glow and inner slots empty.
ENVMAP_SLSF2 = 0x00000001
# Round 17 (curator's alpha shots: glowing white crack lines = the glow map crystal01_g, which Bottled samples
# only for the Glowmap technique): shader type 2 (Glow), flags as Enderal's own type-2 meshes (SLSF1 0x82400301,
# SLSF2 0x8041 + the source's Vertex_Colors bit), glow slot kept, slots 3-7 empty, MLP floats dropped.
SHADER_MODE = 'glow'          # 'glow' (round 17) or 'envmap' (round 15-16)
GLOW_SLSF2 = 0x00008041
# Round 18 (curator: "they still look like they use a different mesh ... to the original"): Enderal ships NO
# normal maps for its crystals (every archive scanned: only the diffuses); stock Enderal draws them flat, faceted by
# geometry alone. ETATU nor architecture 4x (2026-08-07) generated `*crystal*_n.dds` for them, which put mottled
# bumps over every face. The crystals' normal slot points at our own flat normal instead.
FLAT_NORMAL = r'textures\zenderal\crystals\CrystalFlat_n.dds'
GLOW_MAP = r'textures\enderal\dungeons\crystals\crystal01_g.dds'
ENVMAP_SCALE = 0.5   # round 16: as Enderal's own type-1 crystal; 1.0 washed the colour white
MOUNDS_AS_CRYSTALS = True
SNOW = (r'textures\landscape\snow01.dds', r'textures\landscape\snow01_n.dds')
KEEP_STOCK_RE = r'(?i)(crystalbase|crystalpile)[^\\/]*\.nif$'
OLD = b'textures\\cubemaps\\chitin_e.dds'
NEW = b'textures\\cubemaps\\ZCryst_e.dds'
assert len(OLD) == len(NEW)
CUBEMAP = 'textures/cubemaps/ZCryst_e.dds'

# The crystals' material, read by Bottled from face +X. F0 0.12 is a little above real quartz
# (~0.045) so the gloss reads at a distance; roughness 0.1 = sharp, glassy highlights.
F0 = 0.35
ROUGHNESS = 0.05
# Round 2 (2026-12-09, curator: "no real change"): the crystals' MLP envmap strength is 0.3, which
# scales the reflection mask (Bottled: envMask = EnvmapData.x * ...), so F0 ended near 0.05; and the
# pink emissive at x3.0 (x1.7 on bases) washed the body out milky over any reflection. Strength -> 1.0,
# emissive multiple x0.6 (3.0 -> 1.8, 1.7 -> 1.02).
# Round 3 (same day, screenshot: glow down, detail back, still no gloss): F0 0.35, roughness 0.05,
# emissive x0.45 (3.0 -> 1.35).
ENV_STRENGTH = 0.3   # round 20: stock
GLOSSINESS = 187.0  # round 20: stock;      # round 7: 187 made pinpoint highlights nobody sees; broader sheen per facet
SPEC_STRENGTH = 1.04   # round 20: stock;    # round 8 "wet" gloss (round 7: 2.5, stock 1.04)
EMISSIVE_SCALE = 0.25  # round 22 (too bright in areas); round 21: 0.35; was 1.00  # round 18: stock (round 17 glow shader at 0.70 read darker than the alpha); round 16 (type-1 shader: alpha was brighter, more saturated); round 10 (curator: crystal glow too intense at 0.35); round 9: Bottled's MLP technique ignores the glow map (hasEmissive is
# Glowmap-technique only), so the emissive is a flat colour x strength over the whole crystal, and at night
# auto-exposure pushed it to flat white-pink over the fractures. Round 7-8: 0.8, round 6: 1.0 (stock).
EMISSIVE_SCALE_R6 = 1.0   # round 6: stock; was 1.15 in round 5  # round 5 (2026-12-09): the zero-glow test showed the meshes load; the matte
# stone look was the inner layer (mountain rock). Own glowing interiors (tools/00) + glow a little over
# stock, curator: "glowing shards of crystal". (Round 4 was x0.7.)

import importlib.util as _ilu  # noqa: E402
_spec = _ilu.spec_from_file_location('inner', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                           '00-build-inner-layers.py'))
_inner = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_inner)
INNER, OLD_INNER, inner_path = _inner.INNER, _inner.OLD_INNER, _inner.inner_path
skin_path = _inner.skin_path
# Round 19: the glow shader wears tools/00's baked MLP skin (diffuse + inner rock blend) instead of the raw diffuse.
USE_SKIN = True


def cubemap_bytes():
    """1x1 RGBA8 cube (DDSCAPS2 all faces), the layout of Precious Objects' dynamic_e.dds."""
    hdr = bytearray(128)
    struct.pack_into('<4sIIIIIII', hdr, 0, b'DDS ', 124, 0x2100F, 1, 1, 4, 1, 1)
    struct.pack_into('<IIIIIIII', hdr, 76, 32, 0x41, 0, 32, 0xFF, 0xFF00, 0xFF0000, 0xFF000000)
    struct.pack_into('<II', hdr, 108, 0x1008, 0xFE00)            # caps: complex|texture; caps2: cubemap, 6 faces
    g = round((F0 ** (1 / 2.2)) * 255)
    a = round(ROUGHNESS * 255)
    assert 0 < a < 255
    faces = [bytes((g, g, g, a))] + [bytes(4)] * 5            # +X material; +Y (index 2) black
    return bytes(hdr) + b''.join(faces)


# Round 12 (2026-12-09, "the crystals still look matte"): a dynamic cube reflects the dark night forest,
# which shows nothing. A STATIC cube (larger than 1x1, so Bottled samples it as is) of our own: dark, with
# soft bright panels in many directions, the way a glass gem picks up highlights whatever surrounds it.
STATIC_CUBE = True
STATIC_SIZE = 128


def static_cubemap_bytes():
    import numpy as np
    n = STATIC_SIZE
    c = (np.arange(n) + 0.5) / n * 2 - 1
    u, v = np.meshgrid(c, c)
    one = np.ones_like(u)
    faces = [(one, -v, -u), (-one, -v, u), (u, one, v), (u, -one, -v), (u, -v, one), (-u, -v, -one)]
    rng = np.random.default_rng(7)
    panels = rng.normal(size=(14, 3))
    panels /= np.linalg.norm(panels, axis=1, keepdims=True)
    out = []
    for fx, fy, fz in faces:
        d = np.stack([fx, fy, fz], -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        val = np.full(u.shape, 0.05)
        for k, p in enumerate(panels):
            dot = d @ p
            sharp = 60 if k % 2 else 25
            val += (0.9 if k % 3 == 0 else 0.5) * np.exp(-sharp * (1 - dot))
        val += 0.15 * np.exp(-(d[..., 1] / 0.12) ** 2) + 0.15 * np.exp(-(d[..., 2] / 0.12) ** 2)
        val = np.clip(val, 0, 1)
        rgb = np.stack([val * 0.95, val * 0.97, val], -1)
        out.append(rgb)
    hdr = bytearray(128)
    mips = int(np.log2(n)) + 1
    struct.pack_into('<4sIIIIIII', hdr, 0, b'DDS ', 124, 0x2100F, n, n, n * 4, 1, mips)
    struct.pack_into('<IIIIIIII', hdr, 76, 32, 0x41, 0, 32, 0xFF, 0xFF00, 0xFF0000, 0xFF000000)
    struct.pack_into('<II', hdr, 108, 0x401008, 0xFE00)
    body = bytearray()
    for rgb in out:
        level = rgb
        for _ in range(mips):
            a = np.concatenate([level, np.ones(level.shape[:2] + (1,))], -1)
            body += (np.clip(a, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8).tobytes()
            if level.shape[0] > 1:
                level = level.reshape(level.shape[0] // 2, 2, level.shape[1] // 2, 2, 3).mean((1, 3))
    return bytes(hdr) + bytes(body)


def flat_normal_bytes():
    """4x4 RGBA8 straight-up normal (128, 128, 255), alpha 255 (full specular mask), with mips."""
    hdr = bytearray(128)
    struct.pack_into('<4sIIIIIII', hdr, 0, b'DDS ', 124, 0x2100F, 4, 4, 16, 1, 3)
    struct.pack_into('<IIIIIIII', hdr, 76, 32, 0x41, 0, 32, 0xFF, 0xFF00, 0xFF0000, 0xFF000000)
    struct.pack_into('<II', hdr, 108, 0x401008, 0)
    px = bytes((128, 128, 255, 255))
    return bytes(hdr) + px * (16 + 4 + 1)


def enabled_mods():
    with open(f'{Z}/profiles/{PROFILE}/modlist.txt', encoding='utf-8') as f:
        return [l[1:].strip() for l in f if l.startswith('+') and l[1:].strip() != MOD]


def lsp_texsets(nif):
    """(shader type, texture-set block index) per BSLightingShaderProperty (SSE layout)."""
    out = []
    for t, p, _ in nif.blocks:
        if t != 'BSLightingShaderProperty':
            continue
        r = Reader(nif.data, p)
        typ = r.take('I')
        r.skip(4)                       # name
        r.skip(4 * r.take('I'))         # extra data
        r.skip(4 + 4 + 4 + 16)          # controller, flags 1/2, uv offset + scale
        ts = r.take('i')
        emm = r.p + 12                  # after the emissive colour (3 floats)
        # emissive multiple, clamp, alpha, refraction, glossiness, specular (3), strength, effect 1/2,
        # then MLP: inner thickness, refraction scale, inner uv scale (2), envmap strength
        env = emm + 4 * (1 + 1 + 1 + 1 + 1 + 3 + 1 + 2) + 4 * 4
        out.append((typ, ts, emm, env))
    return out


def textures(nif, ts):
    """[(offset of the string bytes, string)] of a BSShaderTextureSet."""
    _, p, _ = nif.blocks[ts]
    r = Reader(nif.data, p)
    out = []
    for _ in range(r.take('i')):
        n = r.take('I')
        out.append((r.p, bytes(nif.data[r.p:r.p + n])))
        r.skip(n)
    return out


def to_envmap(data):
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'StingAndRise', 'tools'))
    import nifse
    n = nifse.Nif(data)
    sets = {}
    for k in n.find('BSShaderTextureSet'):
        b = n.blocks[k]
        L = struct.unpack_from('<I', b, 4)[0]
        sets[k] = bytes(b[8:8 + L]).decode('latin1').lower()
    hit = 0
    envmap_sets = set()
    for k in n.find('BSLightingShaderProperty'):
        b = n.blocks[k]
        if struct.unpack_from('<I', b, 0)[0] != 11:
            continue
        i = 8 + 4 + 4 * struct.unpack_from('<I', b, 8)[0] + 4     # name, extra data, controller
        f1 = struct.unpack_from('<I', b, i)[0]
        ts = struct.unpack_from('<i', b, i + 8 + 16)[0]
        if sets.get(ts) not in INNER:
            continue
        base_end = i + 8 + 16 + 4 + 56
        assert len(b) == base_end + 20, (len(b), base_end)
        f2 = struct.unpack_from('<I', b, i + 4)[0]
        if SHADER_MODE == 'glow':
            nb = bytearray(b[:base_end])
            struct.pack_into('<I', nb, 0, 2)
            struct.pack_into('<I', nb, i, f1 & ~0x80)
            struct.pack_into('<I', nb, i + 4, GLOW_SLSF2 | (f2 & 0x20))
        else:
            nb = bytearray(b[:base_end]) + struct.pack('<f', ENVMAP_SCALE)
            struct.pack_into('<I', nb, 0, 1)
            struct.pack_into('<I', nb, i, f1 | 0x80)                    # SLSF1 Environment_Mapping
            struct.pack_into('<I', nb, i + 4, ENVMAP_SLSF2)
        envmap_sets.add(ts)
        n.blocks[k] = nb
        hit += 1
    assert hit, 'no crystal MLP shader'
    for k in envmap_sets:
        b = n.blocks[k]
        cnt = struct.unpack_from('<i', b, 0)[0]
        i, tex = 4, []
        for _ in range(cnt):
            L = struct.unpack_from('<I', b, i)[0]
            tex.append(bytes(b[i + 4:i + 4 + L]))
            i += 4 + L
        if USE_SKIN and SHADER_MODE == 'glow':
            tex[0] = skin_path(INNER[tex[0].decode('latin1').lower()]).encode()
        if FLAT_NORMAL:
            tex[1] = FLAT_NORMAL.encode()
        if SHADER_MODE == 'glow' and cnt > 2 and not tex[2]:
            tex[2] = GLOW_MAP.encode()        # a Glow shader always has a glow map (Enderal's own do)
        for slot in ((3, 4, 5, 6, 7) if SHADER_MODE == 'glow' else (2, 3, 6, 7)):
            if slot < cnt:
                tex[slot] = b''
        out = bytearray(struct.pack('<i', cnt))
        for t in tex:
            out += struct.pack('<I', len(t)) + t
        n.blocks[k] = out
    return n.tobytes()


# Round 21 (curator: round 20 = "completely smooth blobs ... matte glowing objects"; suggested the frost
# atronach texture): the MLP inner layer names Frost Atronach SE's ice (sharp white fractures, 4096 px), by path:
# nothing copied, needs that mod installed (it is in the list). Glow cut so the fractures are not washed out.
ICE_INNER = r'textures\1IceGolem\T_IceGolem_Base_color1.dds'


def set_flat_normal(data):
    """Round 20: the crystal texture sets' normal slot -> FLAT_NORMAL (MLP mode; to_envmap does it otherwise)."""
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'StingAndRise', 'tools'))
    import nifse
    n = nifse.Nif(data)
    hit = 0
    for k in n.find('BSShaderTextureSet'):
        b = n.blocks[k]
        cnt = struct.unpack_from('<i', b, 0)[0]
        i, tex = 4, []
        for _ in range(cnt):
            L = struct.unpack_from('<I', b, i)[0]
            tex.append(bytes(b[i + 4:i + 4 + L]))
            i += 4 + L
        if not tex or tex[0].decode('latin1').lower() not in INNER:
            continue
        tex[1] = FLAT_NORMAL.encode()
        if ICE_INNER and cnt > 6:
            tex[6] = ICE_INNER.encode()
        out = bytearray(struct.pack('<i', cnt))
        for t in tex:
            out += struct.pack('<I', len(t)) + t
        n.blocks[k] = out
        hit += 1
    assert hit, 'no crystal texture set'
    return n.tobytes()


def snow_retexture(data, inner_only=False):
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'StingAndRise', 'tools'))
    import nifse
    n = nifse.Nif(data)
    hit = 0
    for k in n.find('BSShaderTextureSet'):
        b = n.blocks[k]
        cnt = struct.unpack_from('<i', b, 0)[0]
        i, tex = 4, []
        for _ in range(cnt):
            L = struct.unpack_from('<I', b, i)[0]
            tex.append(bytes(b[i + 4:i + 4 + L]).decode('latin1'))
            i += 4 + L
        assert i == len(b), 'texture set size'
        if not tex or tex[0].lower() not in INNER:
            continue
        if inner_only:
            assert len(tex) > 6, tex
            tex[6] = tex[0]                   # inner layer = the crystal's own diffuse
        else:
            tex[0], tex[1] = SNOW
            if len(tex) > 2:
                tex[2] = ''                   # glow map
            if len(tex) > 6:
                tex[6] = SNOW[0]              # inner layer: snow too
        out = bytearray(struct.pack('<i', cnt))
        for t in tex:
            e = t.encode('latin1')
            out += struct.pack('<I', len(e)) + e
        n.blocks[k] = out
        hit += 1
    assert hit, 'no crystal texture set'
    return n.tobytes()


def patch(nif, glow_only=False):
    """Point every crystal shape's Chitin cubemap at ours. Returns the number of shapes changed."""
    done = set()
    for typ, ts, emm, env in lsp_texsets(nif):
        if typ != 11 or ts < 0:
            continue
        tex = textures(nif, ts)
        if not tex or b'crystal' not in tex[0][1].lower():
            continue
        hits = [(o, s) for o, s in tex if s.lower() in (OLD, NEW.lower())]
        if not hits:
            continue
        assert len(hits) == 1, (nif.path, tex)
        o, _ = hits[0]
        if glow_only:
            if ts not in done:
                e = struct.unpack_from('<f', nif.data, emm)[0]
                assert 0.0 < e <= 5.0, (nif.path, e)
                struct.pack_into('<f', nif.data, emm, e * MOUND_EMISSIVE_SCALE)
                if MOUND_SNOW:
                    struct.pack_into('<f', nif.data, emm, 0.0)          # no glow on snow
                    struct.pack_into('<f', nif.data, env, 0.0)          # no reflection
                    struct.pack_into('<f', nif.data, emm + 16, 20.0)    # broad, dull sheen
                    struct.pack_into('<f', nif.data, emm + 32, 0.25)
            done.add(ts)
            continue
        if ts not in done:
            nif.data[o:o + len(NEW)] = NEW
            # Inner layer (slot 6): the crystal's own glowing interior from tools/00 instead of the
            # mountain rock texture, which Bottled shows on ~78% of the surface.
            diff = tex[0][1].lower().decode('latin1')
            io, istr = tex[6]
            assert istr.lower() == OLD_INNER.encode(), (nif.path, istr)
            assert diff in INNER, (nif.path, diff)
            new_inner = inner_path(INNER[diff]).encode()
            assert len(new_inner) == len(istr)
            nif.data[io:io + len(new_inner)] = new_inner
        done.add(ts)
        old_env = struct.unpack_from('<f', nif.data, env)[0]
        old_emm = struct.unpack_from('<f', nif.data, emm)[0]
        assert 0.0 < old_env <= 1.0 and 0.0 < old_emm <= 5.0, (nif.path, old_env, old_emm)
        struct.pack_into('<f', nif.data, env, ENV_STRENGTH)
        scale = 0.0 if '--test-dark' in sys.argv else EMISSIVE_SCALE   # load test: glow off
        struct.pack_into('<f', nif.data, emm, old_emm * scale)
        assert struct.unpack_from('<f', nif.data, emm + 16)[0] > 1.0, nif.path   # glossiness slot
        struct.pack_into('<f', nif.data, emm + 16, GLOSSINESS)
        struct.pack_into('<f', nif.data, emm + 32, SPEC_STRENGTH)    # after specular colour
    return len(done)


def main():
    check = '--check' in sys.argv
    dry = '--dry-run' in sys.argv
    mods = enabled_mods()
    tmp = tempfile.mkdtemp()

    # Candidate paths: loose in any enabled mod, or in an archive.
    cands = {}
    for m in mods:
        base = f'{Z}/mods/{m}'
        mesh_root = None
        for d in ('meshes', 'Meshes', 'MESHES'):
            if os.path.isdir(os.path.join(base, d)):
                mesh_root = d
                break
        if not mesh_root:
            continue
        for root, _, files in os.walk(os.path.join(base, mesh_root)):
            for f in files:
                rel = os.path.relpath(os.path.join(root, f), base)
                if re.search(PATH_RE, rel) and not re.search(EXCLUDE_RE, rel):
                    cands.setdefault(rel.replace('/', '\\').lower(), None)
    listing = {}
    for b in ARCHIVES:
        d = os.path.join(tmp, 'list', b)
        os.makedirs(d)
        names = bsa.extract(DATA + b, r'(crystal|sigilstone)[^\\]*\.nif$', d)
        listing[b] = set(names)
        for n in names:
            if re.search(PATH_RE, n) and not re.search(EXCLUDE_RE, n):
                cands.setdefault(n.lower(), None)

    cube = static_cubemap_bytes() if STATIC_CUBE else cubemap_bytes()
    out_root = f'{Z}/mods/{MOD}'
    total = shapes = 0
    bad = []
    for rel in sorted(cands):
        src = None
        for m in mods:
            p = os.path.join(Z, 'mods', m, rel)
            if os.path.isfile(p):
                src, who = p, m
                break
        if src is None:
            for b in ARCHIVES:
                if rel in listing[b]:
                    d = os.path.join(tmp, 'x', b, str(total) + '_' + str(len(bad)))
                    os.makedirs(d, exist_ok=True)
                    got = bsa.extract(DATA + b, '^' + re.escape(rel) + '$', d)
                    assert got == [rel], (b, rel, got)
                    src, who = os.path.join(d, os.path.basename(rel)), b
                    break
        try:
            nif = Nif(src)
        except AssertionError as e:
            bad.append((rel, who, 'not an SSE nif: ' + str(e)))
            continue
        stock = re.search(KEEP_STOCK_RE, rel) is not None and not MOUNDS_AS_CRYSTALS
        n = patch(nif, glow_only=stock)
        if not n:
            continue
        if stock and MOUND_SNOW:
            nif.data = bytearray(snow_retexture(bytes(nif.data)))
        elif not stock and INNER_IS_DIFFUSE:
            nif.data = bytearray(snow_retexture(bytes(nif.data), inner_only=True))
        if not stock and FLAT_NORMAL and not AS_ENVMAP:
            nif.data = bytearray(set_flat_normal(bytes(nif.data)))
        if not stock and AS_ENVMAP:
            nif.data = bytearray(to_envmap(bytes(nif.data)))
        total += 1
        shapes += n
        dst = os.path.join(out_root, rel)
        if check:
            ok = os.path.isfile(dst) and open(dst, 'rb').read() == bytes(nif.data)
            print(('ok      ' if ok else 'STALE   ') + rel + '  <- ' + who)
            continue
        print(f'{rel}  <- {who}  ({n} shape{"s" if n > 1 else ""})')
        if not dry:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, 'wb') as f:
                f.write(nif.data)
    cpath = os.path.join(out_root, CUBEMAP)
    if check:
        print(('ok      ' if os.path.isfile(cpath) and open(cpath, 'rb').read() == cube else 'STALE   ') + CUBEMAP)
    elif not dry:
        os.makedirs(os.path.dirname(cpath), exist_ok=True)
        with open(cpath, 'wb') as f:
            f.write(cube)
    if FLAT_NORMAL and not dry and not check:
        npath = os.path.join(out_root, FLAT_NORMAL.replace('\\', '/'))
        os.makedirs(os.path.dirname(npath), exist_ok=True)
        with open(npath, 'wb') as f:
            f.write(flat_normal_bytes())
    for b in bad:
        print('SKIPPED', *b)
    print(f'{total} meshes, {shapes} crystal shapes')
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
