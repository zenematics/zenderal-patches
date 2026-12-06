"""Build MO2 mod `Zenderal - Rhalata Mask Chin Fix` from the installed Pretty Enderal Armory.

Report (Puffer, 2026-11-20): the First Seer's chin clips through his mask. The mask is FS's Rhalata Voice mask
`_00E_FS_Rhalata_Voice_Mask 02E533` (addon 02E532). Pretty Enderal Armory replaces its meshes
(meshes/enderal/forgottenstories/armor/rhalata/voice/sithis armour - skull mask_0/_1.nif, female mask 02_0/_1.nif)
with a face-only mask that sits closer to the face than FS's hooded original; the First Seer's facegen chin
(FS facegeom 0001C914.nif) pokes up to ~0.25 units through it. FS's own mask does not clip.

This copies Pretty's four meshes and pushes the mask's vertices out along their normals wherever a wearer's face
comes within MARGIN of the surface or through it: a local, smooth bulge (gaussian falloff across the surface),
nothing else changed. The wearers are every NPC whose default outfit carries the mask (OUTFITS), split by sex
(male mask vs female mask), with their facegen heads read from MO2's winning copy (loose in an enabled mod) or
Enderal's BSA. Only the head skin's front counts (head-bone y > FRONT_Y): beards, hair and the ears beside the
mask stick out of any face mask and are not what clipped.

SSE keeps a skinned BSTriShape's vertices in its NiSkinPartition's global vertex buffer (full floats); only the
position floats of moved vertices are rewritten. Asserted: every other byte of the file is unchanged, every
covered face point ends at least MARGIN/2 inside the mask, and no vertex moves more than MAX_MOVE.

The meshes are Pretty's work, so they are generated from the user's own install, never committed.
Usage: python 01-build-rhalata-mask-chin-fix.py   (paths from .claude/config/tools.json; E:/Zenderal)
"""
import glob
import json
import os
import re
import struct
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
sys.path.insert(0, TOOLS['pynifly'])
sys.path.insert(0, os.path.join(ROOT, 'src', 'StingAndRise', 'tools'))
from pyn.pynifly import NifFile  # noqa: E402
import nifse  # noqa: E402

LIST = 'E:/Zenderal'
MODS = os.path.join(LIST, 'mods')
PROFILE = os.path.join(LIST, 'profiles', 'Ultra', 'modlist.txt')
DATA = os.path.join(LIST, 'Stock Game', 'Data')
SRC_MOD = 'Pretty Enderal Armory'
OUT_MOD = os.path.join(MODS, 'Zenderal - Rhalata Mask Chin Fix')
FOLDER = 'meshes/enderal/forgottenstories/armor/rhalata/voice'
MASKS = {'male': ('sithis armour - skull mask_0.nif', 'sithis armour - skull mask_1.nif'),
         'female': ('sithis armour - female mask 02_0.nif', 'sithis armour - female mask 02_1.nif')}
OUTFITS = ('01F124', '01C6EC', '02E534', '02E555')   # every FS outfit holding 02E533
NPCS = os.path.join(ROOT, 'reference', 'base', 'EnderalFS', 'Npcs')

MARGIN = 0.35     # head-bone units the face must stay inside the mask
SIGMA = 0.7       # lateral falloff of one face point's push across the mask
REACH = 2.5       # a face point further than this along the normal (either side) is not this vertex's business
MAX_MOVE = 1.0    # assert: no vertex moves further
OUTSIDE_MAX = 1.0 # a face point further outside than this is beside the mask's rim, not through it
FRONT_Y = 5.0     # head-bone forward: only the front of the face (the ears beside the mask are not the clip)


def winning_loose(rel):
    """First enabled mod (MO2 priority: top of modlist.txt wins) shipping `rel`, else None."""
    for line in open(PROFILE, encoding='utf-8'):
        if line.startswith('+') and line[1:].strip() != os.path.basename(OUT_MOD):
            p = os.path.join(MODS, line[1:].strip(), *rel.split('/'))
            if os.path.isfile(p):
                return p
    return None


def read_bsa(path, wanted):
    """{lowercase backslash path: bytes} for the wanted files of an SSE (v105) BSA."""
    import lz4.frame
    d = open(path, 'rb').read()
    magic, ver, off, aflags, nfold, _nfile, _fn, file_names, _ = struct.unpack_from('<4sIIIIIIII', d, 0)
    assert magic == b'BSA\0' and ver == 105, (path, magic, ver)
    counts, p = [], off
    for _ in range(nfold):
        counts.append(struct.unpack_from('<QIIQ', d, p)[1])
        p += 24
    recs = []
    for cnt in counts:
        ln = d[p]
        folder = d[p + 1:p + ln].decode('cp1252').lower()
        p += 1 + ln
        for _ in range(cnt):
            _h, size, foff = struct.unpack_from('<QII', d, p)
            recs.append((folder, size, foff))
            p += 16
    names = d[p:p + file_names].split(b'\0')
    out = {}
    for (folder, size, foff), name in zip(recs, names):
        full = folder + '\\' + name.decode('cp1252').lower()
        if full not in wanted:
            continue
        comp = bool(aflags & 4) ^ bool(size & 0x40000000)
        size &= 0x3FFFFFFF
        q = foff
        if aflags & 0x100:
            q += d[q] + 1
            size -= d[foff] + 1
        out[full] = lz4.frame.decompress(d[q + 4:q + size]) if comp else d[q:q + size]
    return out


def wearers():
    """{'male': [(formkey, facegen rel path)], 'female': [...]} from the NPC records wearing the mask."""
    pat = re.compile(r'^DefaultOutfit: (%s):Enderal - Forgotten Stories\.esm' % '|'.join(OUTFITS), re.M)
    out = {'male': [], 'female': []}
    for f in sorted(glob.glob(os.path.join(NPCS, '*.yaml'))):
        t = open(f, encoding='utf-8').read()
        if not pat.search(t):
            continue
        fk = re.search(r'^FormKey: (\w{6}):(.+)$', t, re.M)
        cfg = t.split('Configuration:', 1)[1].split('\n', 1)[1]
        flags = re.match(r'  Flags:\n((?:  - .*\n)*)', cfg)
        female = bool(flags and '  - Female' in flags.group(1))
        rel = 'meshes/actors/character/facegendata/facegeom/%s/00%s.nif' % (fk.group(2).lower(), fk.group(1).lower())
        out['female' if female else 'male'].append((fk.group(1) + ':' + fk.group(2), rel))
    return out


def head_space(shape, want_normals=True):
    """Shape vertices (and normals) in its head bone's space, plus that 4x4 matrix."""
    bone = [b for b in shape.bone_names if 'Head' in b]
    assert bone, (shape.name, shape.bone_names)
    x = shape.get_shape_skin_to_bone(bone[0])
    m = np.eye(4)
    m[:3, :3] = np.array(x.rotation) * x.scale
    m[:3, 3] = x.translation
    v = np.array(shape.verts) @ m[:3, :3].T + m[:3, 3]
    n = None
    if want_normals:
        r = m[:3, :3] / np.linalg.norm(m[:3, 0])
        n = np.array(shape.normals) @ r.T
        n /= np.linalg.norm(n, axis=1)[:, None]
    return v, n, m


def face_points(path):
    pts = []
    for s in NifFile(path).shapes:
        if 'head' not in s.name.lower() or not s.has_skin_instance:
            continue      # the face's skin only: hair, beards, brows, eyes and mouth are not the clip
        if not any('Head' in b for b in s.bone_names):
            continue
        pts.append(head_space(s, False)[0])
    pts = np.concatenate(pts)
    return pts[pts[:, 1] > FRONT_Y]


def penetration(points, verts, tris, vnormals):
    """For each point whose closest spot on the mask is inside a triangle (not its border): signed distance along
    the outward face normal (positive = outside the mask), that spot and that normal. Others: nan."""
    a, b, c = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    fn = np.cross(b - a, c - a)
    fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    fn *= np.sign(((vnormals[tris[:, 0]] + vnormals[tris[:, 1]] + vnormals[tris[:, 2]]) * fn).sum(1))[:, None]
    e0, e1 = b - a, c - a
    d00, d01, d11 = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1)
    den = d00 * d11 - d01 * d01
    ok = np.abs(den) > 1e-12
    out = np.full(len(points), np.nan)
    spot = np.full((len(points), 3), np.nan)
    side = np.full((len(points), 3), np.nan)
    for i, p in enumerate(points):
        h = ((p - a) * fn).sum(1)
        q = p - h[:, None] * fn
        w = q - a
        d20, d21 = (w * e0).sum(1), (w * e1).sum(1)
        v = np.where(ok, (d11 * d20 - d01 * d21) / np.where(ok, den, 1), -1)
        u = np.where(ok, (d00 * d21 - d01 * d20) / np.where(ok, den, 1), -1)
        inside = ok & (v >= 0) & (u >= 0) & (u + v <= 1)
        if not inside.any():
            continue
        k = np.where(inside)[0][np.argmin(np.abs(h[inside]))]
        if -REACH <= h[k] <= OUTSIDE_MAX:
            out[i], spot[i], side[i] = h[k], q[k], fn[k]
    return out, spot, side


def push_amounts(verts, normals, spot, side, need):
    """Per mask vertex: the largest of the clipping points' needs (their depth outside + MARGIN), falling off with
    the vertex's distance from each point's closest spot on the mask. Only vertices facing the same way as that spot's
    triangle move: an eye-hole rim beside it is not pushed."""
    push = np.zeros(len(verts))
    for q, f, nd in zip(spot, side, need):
        d = np.linalg.norm(verts - q, axis=1)
        w = np.exp(-(d / SIGMA) ** 2) * (normals @ f > 0.7)
        push = np.maximum(push, w * nd)
    push[push < 0.002] = 0      # the gaussian's far tail: leave those vertices byte for byte
    return push


def smooth(push, tris, rounds=3):
    """Spread the bulge over neighbouring vertices without ever lowering a vertex's own need."""
    nb = [set() for _ in push]
    for t in tris:
        for x in t:
            nb[x].update(t)
    for _ in range(rounds):
        push = np.maximum(push, np.array([np.mean(push[list(s)]) for s in nb]))
    push[push < 0.002] = 0
    return push


def fit(raw, points, label):
    """New bytes for one mask file: vertices moved out of every wearer's face."""
    nif = nifse.Nif(raw)
    assert nif.tobytes() == raw
    shape = NifFile_from_bytes(raw).shapes
    assert len(shape) == 1, label
    s = shape[0]
    v, n, m = head_space(s)
    tris = np.array(s.tris)
    before = penetration(points, v, tris, n)[0]
    total = np.zeros(len(v))
    cur = v.copy()
    # Only the points that clip (or come within MARGIN/2) in Pretty's mesh drive the bulge. Near the eye holes a
    # moved rim changes which triangle a point projects onto, so the whole face is not re-scored as a target.
    hits = points[before > -MARGIN / 2]
    for _ in range(6):
        pen, spot, side = penetration(hits, cur, tris, n)
        bad = pen > -MARGIN / 2
        if not bad.any():
            break
        p = smooth(push_amounts(cur, n, spot[bad], side[bad], pen[bad] + MARGIN), tris)
        cur = cur + p[:, None] * n
        total += p
    after = penetration(hits, cur, tris, n)[0]
    if os.environ.get('ZEN_DEBUG'):
        for lbl, arr in (('before', before), ('after', after)):
            b = arr > -MARGIN / 2
            pts = points if lbl == 'before' else hits
            print(label, lbl, int(b.sum()), sorted(zip(arr[b].round(2).tolist(), pts[b].round(1).tolist()), reverse=True)[:8])
    assert not (after > -MARGIN / 2).any(), (label, np.nanmax(after))
    assert total.max() <= MAX_MOVE, (label, total.max())
    # back to shape space: the inverse of the (rotation*scale) part only, displacements carry no translation
    inv = np.linalg.inv(m[:3, :3])
    delta = (total[:, None] * n) @ inv.T
    sk = [k for k in range(len(nif.blocks)) if nif.btype(k) == 'NiSkinPartition']
    assert len(sk) == 1, label
    b = nif.blocks[sk[0]]
    _np, dsize, vsize, desc = struct.unpack_from('<IIIQ', b, 0)
    flags, off, vs = nifse._layout(desc)
    assert vs == vsize and dsize == vsize * len(v) and off(2) == 16, (label, vs, vsize, dsize, len(v))
    pos = np.array([struct.unpack_from('<3f', b, 20 + i * vs) for i in range(len(v))])
    assert np.allclose(pos, np.array(s.verts), atol=1e-4), label
    new = pos + delta
    moved = np.where(total > 0)[0]
    for i in moved:
        struct.pack_into('<3f', b, 20 + i * vs, *new[i])
    out = nif.tobytes()
    diff = [i for i in range(len(raw)) if raw[i] != out[i]] if len(out) == len(raw) else None
    assert diff is not None and len(diff) <= 12 * len(moved), label
    print(f'{label}: {len(points)} face points, {len(hits)} at or through the mask; '
          f'worst {np.nanmax(before):+.3f} before, after {int((after > -MARGIN / 2).sum())} '
          f'(worst {np.nanmax(after):+.3f}); {len(moved)} of {len(v)} vertices moved, max {total.max():.3f}')
    return out


_tmp = os.path.join(os.environ.get('TEMP', '.'), 'zen_rhalata_mask')


def NifFile_from_bytes(raw):
    os.makedirs(_tmp, exist_ok=True)
    p = os.path.join(_tmp, 'in.nif')
    open(p, 'wb').write(raw)
    return NifFile(p)


def main():
    who = wearers()
    bsa_wanted = {}
    heads = {'male': [], 'female': []}
    for sex, lst in who.items():
        for fk, rel in lst:
            loose = winning_loose(rel)
            if loose:
                heads[sex].append((fk, open(loose, 'rb').read(), 'loose ' + loose))
            else:
                bsa_wanted[rel.replace('/', '\\')] = (sex, fk)
    for bsa in sorted(glob.glob(os.path.join(DATA, '*.bsa'))):
        got = read_bsa(bsa, set(bsa_wanted)) if bsa_wanted else {}
        for k, data in got.items():
            sex, fk = bsa_wanted.pop(k)
            heads[sex].append((fk, data, os.path.basename(bsa)))
    print('no facegen (templated / generic):', sorted(fk for _s, fk in bsa_wanted.values()))
    out = {}
    for sex, files in MASKS.items():
        pts = []
        for fk, data, src in heads[sex]:
            p = face_points_bytes(data)
            pts.append(p)
            print(f'  {sex} {fk}: {len(p)} points from {src}')
        pts = np.concatenate(pts)
        for f in files:
            rel = FOLDER + '/' + f
            src = winning_loose(rel)
            assert src and os.sep + SRC_MOD + os.sep in src, (rel, src)
            out[rel] = fit(open(src, 'rb').read(), pts, f)
    for rel, data in out.items():
        dst = os.path.join(OUT_MOD, *rel.split('/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(data)
    print('wrote', len(out), 'meshes to', OUT_MOD)


def face_points_bytes(data):
    os.makedirs(_tmp, exist_ok=True)
    p = os.path.join(_tmp, 'head.nif')
    open(p, 'wb').write(data)
    return face_points(p)


if __name__ == '__main__':
    main()
