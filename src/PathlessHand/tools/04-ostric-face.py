"""Ostric's own facegen: the citizen's winning head mesh with grey hair and a fuller moustache (curator, 2026-11-21:
"give Ostric grey hair", then "and give him a moustache" -> "Bigger, keep beard").

Ostric's face is _00E_CapitalCityCitizen02 0A1A26's (tools/phase3_intro.py OSTRIC_TEMPLATE). Through a Traits template
the engine also took that citizen's pre-built head mesh, and a head mesh carries its hair colour baked into each
hair-tinted shader and its beard as fitted geometry, so record changes alone show nothing. Since 2026-11-21 Ostric owns
the copied face (no template; HairColor = OSTRIC_HAIR, beard = OSTRIC_BEARD) and this tool gives him the matching
head mesh:

    <winning mod>\\meshes\\actors\\character\\facegendata\\facegeom\\skyrim.esm\\000a1a26.nif     (Enderal NPC Overhaul)
 -> <target>\\meshes\\actors\\character\\facegendata\\facegeom\\Zenderal - Pathless Hand.esp\\00000980.nif

1. The beard. HumanBeard33 (HumanBeardShort10.nif) becomes HumanBeard34: Bethesda's own pairing of a fuller
   moustache (HumanBeardMedium07.nif) with HumanBeardShort10 as its extra part (HumanBeardShort10_Headpart 0CDCC0). The
   old beard shape stays byte for byte and is only renamed to the extra part (a facegen shape carries its head part's
   EditorID, which is how the engine finds each part's expression morphs). Medium07 is fitted to his face the way the
   Creation Kit fits a part: each vertex moved like the nearest head vertices moved from the base head (MaleHead.nif)
   to his facegen head (inverse-distance weights, FIT_K / FIT_P). Checked on the beard he had: fitting base Short10
   that way reproduces the CK's HumanBeard33 to 0.008 units mean, 0.023 max (unfitted 0.41 / 1.13); the tool asserts
   it every run. Its shape, skin instance, skin data and partition are written by PyNifly (a BSDynamicTriShape like
   every facegen part) with Medium07's own skin (the head bone, partition 130 - the same as the CK's beard) and
   spliced in; its shader, texture set and alpha property are copies of the old beard's (both use BeardShort06).
2. The colour. Every HairTint shader (type 6: hair, hairline, brows, both beard shapes) gets a new hair tint (the
   block's last 3 floats). The Creation Kit bakes 2 x the record's colour (the citizen's auburn #302321 is 0.376,
   0.275, 0.259), right for Bethesda's grey textures; the list's winning hair textures (Sassy's Salt and Wind hair and
   beard, Hvergelmir's brows) are brown, so each loose texture's visible strands (alpha > 128) are measured and tinted
   to average HAIR_TARGET. Textures only in a BSA keep the 2 x rule.
The face tint texture stays the citizen's (the mesh names it by path), so the skin is unchanged. Not committed (a copy
of a third-party mesh); rerun after an Enderal NPC Overhaul or hair/beard texture change.

    python src/PathlessHand/tools/04-ostric-face.py [--target <MO2 mod folder>] [--preview <png>]
"""
import argparse
import json
import os
import re
import struct
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'src', 'StingAndRise', 'tools'))
import nifse  # noqa: E402
import importlib.util  # noqa: E402

TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
sys.path.insert(0, TOOLS['pynifly'])
from pyn.pynifly import NifFile  # noqa: E402
from pyn.nifdefs import PynBufferTypes, BSDynamicTriShapeBuf  # noqa: E402

_spec = importlib.util.spec_from_file_location('_bsa', os.path.join(ROOT, 'src', 'Prophecy', 'tools', '_bsa.py'))
_bsa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_bsa)

MODLIST = TOOLS['modlistRoot']
DATA = TOOLS['gameDataDir']
PROFILE = 'Ultra'
PLUGIN = 'Zenderal - Pathless Hand.esp'
OSTRIC = 0x980
TEMPLATE_ID = 0x0A1A26
ESP_DIR = os.path.join(ROOT, 'src', 'PathlessHand', 'PathlessHandESP')
REF = os.path.join(ROOT, 'reference', 'base-2.1.4.4')
GEOM = os.path.join('meshes', 'actors', 'character', 'facegendata', 'facegeom')
MESH_BSAS = ('E - Update.bsa', 'E - Meshes.bsa', 'Skyrim - Meshes1.bsa', 'Skyrim - Meshes0.bsa')   # last loaded first
TEX_BSAS = ('E - Update.bsa', 'E - Textures2.bsa', 'E - Textures1.bsa') + tuple(
    'Skyrim - Textures%d.bsa' % i for i in range(8, -1, -1))
# The face tint. The game does NOT take it from the head mesh: it builds
# data\Textures\Actors\Character\FaceGenData\FaceTint\<plugin>\<FormID & 0xFFF for a light plugin>.dds for the NPC
# whose face it shows (SkyrimSE.exe 1.7.104 +0x3BFC70, following the NPC's face-template pointer first). With no file
# there the facegen material's tint texture (+0xA0) stays null and the renderer crashes setting it up (+0x1548A61 ->
# +0x154C9A0, mov rax,[rdx+0x48]): the first build shipped only the mesh and every save near Ostric crashed on load
# (2026-11-21). So the citizen's own tint (E - Textures1.bsa) is copied to Ostric's name too, and the mesh's tint slot
# (texture set slot 6) names it, as the CK writes it.
TINT_SRC = 'textures/actors/character/facegendata/facetint/skyrim.esm/%08x.dds' % TEMPLATE_ID
TINT_DIR = os.path.join('textures', 'actors', 'character', 'facegendata', 'facetint')
ASSETS = 'meshes/actors/character/character assets/'
HEAD_MESH = ASSETS + 'malehead.nif'                                   # MaleHeadBreton's model
OLD_BEARD = ('HumanBeard33', ASSETS + 'beards/humanbeardshort10.nif')
EXTRA_NAME = 'HumanBeardShort10_Headpart'                             # HumanBeard34's extra part, the same mesh
NEW_BEARD = ('HumanBeard34', ASSETS + 'beards/humanbeardmedium07.nif')
FIT_K, FIT_P = 4, 4
FIT_TOLERANCE = 0.1         # the check on the old beard (measured 0.023 max)
HAIR_TINT = 6               # BSLightingShaderProperty shader type HairTint: its block ends with the hair tint colour
# The colour the hair's visible strands should average. Not the record's vanilla grey: every vanilla grey leans blue
# (HairColor13BrightGrey is 90, 95, 105), and lifting a brown texture's blue channel turns its lighter strands bluer
# still (preview 2026-11-21: read as blue). A warm silver reads as grey hair; the record keeps the nearest vanilla grey.
HAIR_TARGET = (128, 122, 114)


def enabled_mods():
    """Enabled mods, highest priority first (MO2's modlist.txt lists the winner first)."""
    path = os.path.join(MODLIST, 'profiles', PROFILE, 'modlist.txt')
    return [l.rstrip('\r\n')[1:] for l in open(path, encoding='utf-8-sig') if l.startswith('+')]


def winner(rel, mods):
    for m in mods:
        p = os.path.join(MODLIST, 'mods', m, rel)
        if os.path.isfile(p):          # Windows: case-insensitive
            return m, p
    return None, None


_bsa_cache = {}


def game_bytes(rel, mods, bsas=MESH_BSAS):
    """(source, bytes) of the load order's copy: the highest loose file, else the last-loaded BSA that has it."""
    m, p = winner(rel, mods)
    if p:
        return m, open(p, 'rb').read()
    key = rel.replace('/', '\\').lower()
    for name in bsas:
        path = os.path.join(DATA, name)
        if name not in _bsa_cache:
            _bsa_cache[name] = _bsa.listing(path)
        data, listing = _bsa_cache[name]
        if key in listing:
            return name, _bsa.read(data, listing[key])
    sys.exit('no source for ' + rel)


def pyn(raw, name):
    path = os.path.join(tempfile.mkdtemp(prefix='ostric_face_'), name)
    open(path, 'wb').write(raw)
    return NifFile(path)


def ostric_record():
    hits = [f for f in os.listdir(os.path.join(ESP_DIR, 'Npcs')) if f.startswith('PH_Ostric - ')]
    assert len(hits) == 1, hits
    t = open(os.path.join(ESP_DIR, 'Npcs', hits[0]), encoding='utf-8').read()
    assert not re.search(r'^Template: ', t, re.M), 'Ostric still has a template: run tools/01 first'
    hair = re.search(r'^HairColor: (\w{6}):Skyrim\.esm$', t, re.M).group(1)
    parts = re.search(r'^HeadParts:\n((?:- .*\n)+)', t, re.M).group(1)
    return hair, [l[2:].strip() for l in parts.splitlines()]


def color(local):
    folder = os.path.join(REF, 'Skyrim', 'Colors')
    hits = [f for f in os.listdir(folder) if f.endswith(' - %s_Skyrim.esm.yaml' % local)]
    assert len(hits) == 1, (local, hits)
    t = open(os.path.join(folder, hits[0]), encoding='utf-8').read()
    hexv = re.search(r"^Color: '#00([0-9A-Fa-f]{6})'$", t, re.M).group(1)
    return hits[0].split(' - ')[0], tuple(int(hexv[i:i + 2], 16) for i in (0, 2, 4))


def part_names(locals_):
    out = []
    for fk in locals_:
        local, plugin = fk.split(':')
        folder = os.path.join(REF, 'Skyrim' if plugin == 'Skyrim.esm' else 'EnderalFS', 'HeadParts')
        hits = [f for f in os.listdir(folder) if f.endswith(' - %s_%s.yaml' % (local, plugin))]
        out.append(hits[0].split(' - ')[0] if hits else fk)
    return out


def texture_mean(path):
    from PIL import Image
    a = np.asarray(Image.open(path).convert('RGBA')).astype(np.float64)
    m = a[..., 3] > 128
    assert m.sum() > 1000, path
    return a[..., :3][m].mean(0), a


def fit(P0, H0, D):
    """Move each vertex like the FIT_K nearest base-head vertices moved (inverse distance ** FIT_P)."""
    d2 = ((P0[:, None, :] - H0[None, :, :]) ** 2).sum(-1)
    idx = np.argsort(d2, axis=1)[:, :FIT_K]
    dist = np.sqrt(np.take_along_axis(d2, idx, 1))
    w = 1.0 / np.maximum(dist, 1e-3) ** FIT_P
    w /= w.sum(1, keepdims=True)
    return P0 + (D[idx] * w[..., None]).sum(1)


def shape_index(nif, name):
    hits = [k for k in range(len(nif.blocks)) if nif.btype(k) == 'BSDynamicTriShape'
            and nif.string(struct.unpack_from('<i', nif.blocks[k], 0)[0]) == name]
    assert len(hits) == 1, (name, hits)
    return hits[0]


def build_beard(src_path, raw, mods):
    """The citizen's head mesh with HumanBeard33 renamed to its extra part and HumanBeard34 (Medium07, fitted) added."""
    fg = {s.name: s for s in NifFile(src_path).shapes}
    hsrc, hraw = game_bytes(HEAD_MESH, mods)
    head0 = pyn(hraw, 'malehead.nif').shapes[0]
    H0, H1 = np.array(head0.verts, float), np.array(fg['MaleHeadBreton'].verts, float)
    assert H0.shape == H1.shape and abs(H0[:, 2].mean()) < 30 and abs(H1[:, 2].mean()) < 30, 'head frames differ'
    D = H1 - H0
    osrc, oraw = game_bytes(OLD_BEARD[1], mods)
    old0 = pyn(oraw, 'old.nif').shapes[0]
    err = np.linalg.norm(fit(np.array(old0.verts, float), H0, D) - np.array(fg[OLD_BEARD[0]].verts, float), axis=1)
    print('fit check on %s (%s, head %s): mean %.3f, max %.3f units' % (OLD_BEARD[0], osrc, hsrc, err.mean(), err.max()))
    assert err.max() < FIT_TOLERANCE, 'the head-displacement fit no longer reproduces the CK beard'

    nsrc, nraw = game_bytes(NEW_BEARD[1], mods)
    new_nif = pyn(nraw, 'new.nif')
    assert len(new_nif.shapes) == 1, [s.name for s in new_nif.shapes]
    s = new_nif.shapes[0]
    P = fit(np.array(s.verts, float), H0, D)
    print('%s from %s: %d vertices moved %.3f mean, %.3f max' % (NEW_BEARD[1].split('/')[-1], nsrc, len(P),
          np.linalg.norm(P - np.array(s.verts), axis=1).mean(), np.linalg.norm(P - np.array(s.verts), axis=1).max()))
    assert s.bone_names == ['NPC Head [Head]'], s.bone_names

    tmp = os.path.join(tempfile.mkdtemp(prefix='ostric_beard_'), 'beard.nif')
    dst = NifFile()
    dst.initialize('SKYRIMSE', tmp, 'BSFadeNode', 'OstricBeard')
    props = BSDynamicTriShapeBuf()
    props.bufType = PynBufferTypes.BSDynamicTriShapeBufType
    o = dst.createShapeFromData(NEW_BEARD[0], [tuple(p) for p in P], [tuple(t) for t in s.tris],
                                [tuple(u) for u in s.uvs], [tuple(n) for n in s.normals], props=props)
    if s.colors:
        o.set_colors(s.colors)
    s.shader.properties.copyto(o.shader.properties)
    o.save_shader_attributes()
    o.skin()
    o.set_global_to_skin(s.global_to_skin)
    for b in s.bone_names:
        o.add_bone(b, new_nif.nodes[b].transform)
    for b in s.bone_names:
        o.set_skin_to_bone_xform(b, s.get_shape_skin_to_bone(b))
        o.setShapeWeights(b, s.bone_weights[b])
    o.set_partitions(s.partitions, s.partition_tris)
    dst.save()

    out = nifse.Nif(raw)
    new = nifse.Nif(open(tmp, 'rb').read())
    old_k = shape_index(out, OLD_BEARD[0])
    ob = out.blocks[old_k]
    oe = nifse.av_fields(ob)['end']
    o_skin, o_shader, o_alpha = struct.unpack_from('<iii', ob, oe + 16)
    o_tset = struct.unpack_from('<i', out.blocks[o_shader], nifse.LSP_TEXSET)[0]
    o_root = struct.unpack_from('<i', out.blocks[o_skin], 8)[0]
    nk = new.find('BSDynamicTriShape')
    assert len(nk) == 1
    nb = new.blocks[nk[0]]
    ne = nifse.av_fields(nb)['end']
    n_skin = struct.unpack_from('<i', nb, ne + 16)[0]
    n_data, n_part = struct.unpack_from('<ii', new.blocks[n_skin], 0)
    assert new.btype(n_skin) == 'BSDismemberSkinInstance' and new.btype(n_data) == 'NiSkinData' \
        and new.btype(n_part) == 'NiSkinPartition', (new.btype(n_skin), new.btype(n_data), new.btype(n_part))

    k_shape = out.add_block('BSDynamicTriShape', nb)
    k_skin = out.add_block('BSDismemberSkinInstance', new.blocks[n_skin])
    k_data = out.add_block('NiSkinData', new.blocks[n_data])
    k_part = out.add_block('NiSkinPartition', new.blocks[n_part])
    k_shader = out.add_block('BSLightingShaderProperty', out.blocks[o_shader])
    k_tset = out.add_block('BSShaderTextureSet', out.blocks[o_tset])
    k_alpha = out.add_block('NiAlphaProperty', out.blocks[o_alpha])

    sb = out.blocks[k_shape]
    f = nifse.av_fields(sb)
    assert struct.unpack_from('<I', sb, 4)[0] == 0, 'extra data on the new shape'
    struct.pack_into('<i', sb, 0, out.add_string(NEW_BEARD[0]))
    struct.pack_into('<i', sb, f['ctrl'], -1)
    of = nifse.av_fields(ob)
    sb[f['flags']:f['coll']] = ob[of['flags']:of['coll']]            # flags + transform as the CK wrote the beard's
    struct.pack_into('<i', sb, f['coll'], -1)
    struct.pack_into('<iii', sb, ne + 16, k_skin, k_shader, k_alpha)
    struct.pack_into('<i', out.blocks[k_shader], nifse.LSP_TEXSET, k_tset)

    kb = out.blocks[k_skin]
    nbones = struct.unpack_from('<I', kb, 12)[0]
    names = [new.string(struct.unpack_from('<i', new.blocks[x], 0)[0]) for x in struct.unpack_from('<%di' % nbones, kb, 16)]
    node_of = {out.string(struct.unpack_from('<i', out.blocks[k], 0)[0]): k for k in range(len(out.blocks))
               if out.btype(k) == 'NiNode'}
    struct.pack_into('<iii', kb, 0, k_data, k_part, o_root)
    struct.pack_into('<%di' % nbones, kb, 16, *[node_of[n] for n in names])

    parent = [k for k in range(len(out.blocks)) if out.btype(k) in ('NiNode', 'BSFadeNode')
              and old_k in nifse.node_children(out.blocks[k])[1]]
    assert len(parent) == 1, parent
    _, kids = nifse.node_children(out.blocks[parent[0]])
    out.blocks[parent[0]] = nifse.set_children(out.blocks[parent[0]], kids + [k_shape])
    struct.pack_into('<i', ob, 0, out.add_string(EXTRA_NAME))
    print('beard: %s renamed %s, %s spliced in (blocks %d-%d)' % (OLD_BEARD[0], EXTRA_NAME, NEW_BEARD[0], k_shape, k_alpha))
    return out


def point_tint(nif, new_rel):
    """The head shape's texture set slot 6 (the face tint) -> new_rel; asserts it named the citizen's before."""
    k = shape_index(nif, 'MaleHeadBreton')
    b = nif.blocks[k]
    shader = struct.unpack_from('<i', b, nifse.av_fields(b)['end'] + 20)[0]
    tset = struct.unpack_from('<i', nif.blocks[shader], nifse.LSP_TEXSET)[0]
    paths = nifse.texture_paths(nif.blocks[tset])
    assert len(paths) == 9 and paths[6].lower().replace('/', '\\').endswith(r'facetint\skyrim.esm\%08x.dds' % TEMPLATE_ID), paths
    paths[6] = new_rel
    nif.blocks[tset] = nifse.texture_set(paths)
    assert nifse.texture_paths(nif.blocks[tset])[6] == new_rel


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--target', default=os.path.join(MODLIST, 'mods', 'Zenderal - Pathless Hand'))
    ap.add_argument('--preview', help='write a PNG strip: each loose hair texture under the old and the new tint')
    args = ap.parse_args()
    assert os.path.isfile(os.path.join(args.target, PLUGIN)), 'no %s in %s' % (PLUGIN, args.target)

    mods = enabled_mods()
    src_rel = os.path.join(GEOM, 'skyrim.esm', '%08x.nif' % TEMPLATE_ID)
    mod, src = winner(src_rel, mods)
    assert src, 'no enabled mod ships %s (only a BSA copy: extract it first)' % src_rel
    print('citizen head mesh: %s (%s)' % (src_rel, mod))

    hair_local, parts = ostric_record()
    cname, rc = color(hair_local)
    c = HAIR_TARGET
    print('Ostric hair colour: record %s %s, strands tinted to %s' % (cname, rc, c))
    print('record parts: %s' % ', '.join(part_names(parts)))
    assert NEW_BEARD[0] in part_names(parts), 'the record must carry %s (tools/01)' % NEW_BEARD[0]

    raw = open(src, 'rb').read()
    assert nifse.Nif(raw).tobytes() == raw
    nif = build_beard(src, raw, mods)
    tsrc, tint_raw = game_bytes(TINT_SRC, mods, TEX_BSAS)
    assert tint_raw[:4] == b'DDS ', TINT_SRC
    tint_rel = os.path.join(TINT_DIR, PLUGIN, '%08X.dds' % OSTRIC)
    point_tint(nif, tint_rel.replace('/', '\\'))
    shapes =[nif.string(struct.unpack_from('<i', nif.blocks[k], 0)[0]) for k in range(len(nif.blocks))
              if nif.btype(k) == 'BSDynamicTriShape']
    print('mesh shapes:  %s' % ', '.join(shapes))

    changed, strips = 0, []
    for k in nif.find('BSLightingShaderProperty'):
        b = nif.blocks[k]
        if struct.unpack_from('<I', b, 0)[0] != HAIR_TINT:
            continue
        assert len(b) == 112, (k, len(b))
        old = struct.unpack_from('<3f', b, len(b) - 12)
        diffuse = nifse.texture_paths(nif.blocks[struct.unpack_from('<i', b, nifse.LSP_TEXSET)[0]])[0]
        tmod, tpath = winner(diffuse, mods)
        if tpath:
            mean, img = texture_mean(tpath)
            tint = tuple(float(c[i] / mean[i]) for i in range(3))
            how = 'measured %s (mean %s)' % (tmod, np.round(mean, 1).tolist())
            strips.append((diffuse, img, old, tint))
        else:
            tint = tuple(2.0 * v / 255.0 for v in c)
            how = 'in a BSA: 2 x colour'
        struct.pack_into('<3f', b, len(b) - 12, *tint)
        changed += 1
        print('  shader %3d %-55s %s -> %s  [%s]' % (k, diffuse, tuple(round(v, 3) for v in old),
                                                     tuple(round(v, 3) for v in tint), how))
    assert changed == 5, changed      # hair, hairline, brows, the beard's two shapes

    out = nif.tobytes()
    again = nifse.Nif(out)
    assert again.tobytes() == out
    check = {s.name: len(s.verts) for s in pyn(out, 'check.nif').shapes}
    assert check.get(NEW_BEARD[0]) and check.get(EXTRA_NAME) and OLD_BEARD[0] not in check, check
    dst_dir = os.path.join(args.target, GEOM, PLUGIN)
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, '%08X.nif' % OSTRIC)
    tint_dst = os.path.join(args.target, tint_rel)
    os.makedirs(os.path.dirname(tint_dst), exist_ok=True)
    open(tint_dst, 'wb').write(tint_raw)          # first: a mesh without its tint crashes the game
    open(dst, 'wb').write(out)
    print('wrote %s (%d bytes, %d shaders retinted; PyNifly reads back %s)' % (dst, len(out), changed, check))
    print('wrote %s (%d bytes, the citizen\'s tint from %s)' % (tint_dst, len(tint_raw), tsrc))

    if args.preview and strips:
        # each texture as the game draws it: strands (diffuse x tint) blended by alpha over a skin tone, old | new
        from PIL import Image
        skin = np.array([0.62, 0.48, 0.40])
        rows, seen = [], set()
        for diffuse, img, old, tint in strips:
            if diffuse.lower() in seen:
                continue
            seen.add(diffuse.lower())
            small = np.asarray(Image.fromarray(img.astype(np.uint8)).resize((512, 512))).astype(np.float64) / 255.0
            a = small[..., 3:4]
            tiles = [np.clip(small[..., :3] * np.array(t), 0, 1) * a + skin * (1 - a) for t in (old, tint)]
            rows.append(np.concatenate(tiles, axis=1))
        Image.fromarray((np.concatenate(rows, axis=0) * 255).astype(np.uint8)).save(args.preview)
        print('preview (old | new, one row per texture): %s' % args.preview)


if __name__ == '__main__':
    main()
