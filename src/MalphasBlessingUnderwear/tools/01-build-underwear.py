"""Malphas' Blessing's female body gets CBBE's NeverNude underwear (the list is SFW).

Malphas' Blessing gives its NPCs (Calia, Lishari, ...) their own skins (WornArmor 0mbBody_*), and all but
Dijaam's use one nude UNP body, meshes\\MB\\0bodies\\F\\FemaleBody_0/1.nif. Scenes that UnequipAll() them
(MQ11a's camp, MQ10b's corpse) showed them naked. Each skin sets its own UNP-laid-out skin texture, so the
mesh cannot become CBBE's; instead CBBE's own Bra and Panty shapes are fitted onto MB's surface and spliced
into a byte-for-byte copy of MB's mesh.

Fit, per underwear vertex u: nearest CBBE body vertex c with normal n, offset d = (u - c).n and tangential
rest t; a ray from c along +-n meets MB's surface at h; u' = h + t + max(d, MIN_GAP) * n_MB. The move is
smoothed over the underwear mesh, then every vertex is pushed outside MB's surface by MIN_GAP. Bone weights
come from MB's nearest vertex (the underwear follows the body it sits on; every bone exists in MB's mesh).

Writes <target>/meshes/MB/0bodies/F/FemaleBody_0.nif and _1.nif. Run: python 01-build-underwear.py
"""
import argparse
import json
import os
import struct
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
sys.path.insert(0, os.path.join(ROOT, 'src', 'StingAndRise', 'tools'))
import nifse  # noqa: E402
sys.path.insert(0, TOOLS['pynifly'])
from pyn.pynifly import NifFile  # noqa: E402
from pyn.nifdefs import PynBufferTypes, BSTriShapeBuf  # noqa: E402

MODS = 'E:/Zenderal/mods'
MB = os.path.join(MODS, "Malphas' Blessing", 'meshes', 'MB', '0bodies', 'F')
CBBE = os.path.join(MODS, "Caliente's Beautiful Bodies Enhancer -CBBE-", 'meshes', 'actors', 'character',
                    'character assets')
TARGET = os.path.join(MODS, "Zenderal - Malphas' Blessing Underwear")
UNDERWEAR = ('Bra', 'Panty')
MB_SHAPE = 'SLIM PUSHUPNW3'
MIN_GAP = 0.12          # units outside MB's skin
SMOOTH = 6
REACH = 3.0             # how far behind the underwear a body point still counts as under it
COVER_GAP = 0.15        # body points must sit at least this far behind the underwear
MAX_RAY = 5.0           # a longer hit along the normal has crossed to another body part


def vnormals(V, T):
    N = np.zeros_like(V)
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for k in range(3):
        np.add.at(N, T[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def nearest(P, V):
    out = np.empty(len(P), int)
    for i in range(0, len(P), 256):
        d = ((P[i:i + 256, None, :] - V[None, :, :]) ** 2).sum(2)
        out[i:i + 256] = d.argmin(1)
    return out


def ray_hits(O, D, V, T):
    """Nearest hit of the lines O + s*D (either direction) with mesh (V, T): point, triangle, |s|."""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    e1, e2 = B - A, C - A
    pts, tri, dist = np.empty_like(O), np.full(len(O), -1), np.full(len(O), np.inf)
    for i in range(len(O)):
        p = np.cross(D[i], e2)
        det = (e1 * p).sum(1)
        ok = np.abs(det) > 1e-9
        inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
        tv = O[i] - A
        u = (tv * p).sum(1) * inv
        q = np.cross(tv, e1)
        v = (q * D[i]).sum(1) * inv
        s = (e2 * q).sum(1) * inv
        good = ok & (u >= 0) & (v >= 0) & (u + v <= 1)
        if good.any():
            k = np.where(good)[0][np.abs(s[good]).argmin()]
            tri[i], dist[i] = k, abs(s[k])
            pts[i] = O[i] + s[k] * D[i]
    return pts, tri, dist


def adjacency(T, n):
    nb = [set() for _ in range(n)]
    for a, b, c in T:
        nb[a] |= {b, c}
        nb[b] |= {a, c}
        nb[c] |= {a, b}
    return [np.array(sorted(x)) for x in nb]


def skin_out(P, Ut, M, Mn):
    """Body vertices under the underwear (their projection falls inside one of its triangles, within REACH)
    lying less than COVER_GAP behind it: per vertex the triangle, barycentrics and how far to push it."""
    A, B, C = P[Ut[:, 0]], P[Ut[:, 1]], P[Ut[:, 2]]
    fn = np.cross(B - A, C - A)
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    # orient each face like the body under it (outward)
    cen = (A + B + C) / 3
    agree = (fn * Mn[nearest(cen, M)]).sum(1)
    fn *= np.sign(agree + 1e-12)[:, None]
    flat = np.abs(agree) > 0.6                       # faces lying on the body, not strap/hem sides
    e0, e1 = B - A, C - A
    d00, d01, d11 = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1)
    den = d00 * d11 - d01 * d01
    hits = []
    for i in range(0, len(M), 128):
        q = M[i:i + 128, None, :] - A[None]
        h = (q * fn[None]).sum(2)                    # signed height over the face plane
        pr = q - h[..., None] * fn[None]
        d20, d21 = (pr * e0[None]).sum(2), (pr * e1[None]).sum(2)
        v = (d11 * d20 - d01 * d21) / den
        w = (d00 * d21 - d01 * d20) / den
        u = 1 - v - w
        facing = (Mn[i:i + 128, None, :] * fn[None]).sum(2) > 0.5
        inside = (u >= -0.02) & (v >= -0.02) & (w >= -0.02) & (np.abs(h) < REACH) & flat[None] & facing
        hh = np.where(inside, h, -np.inf)
        k = hh.argmax(1)
        best = hh[np.arange(len(k)), k]
        for r in np.where(best > -COVER_GAP + 1e-3)[0]:
            kk = k[r]
            hits.append((kk, np.clip([u[r, kk], v[r, kk], w[r, kk]], 0, 1), best[r] + COVER_GAP, fn[kk]))
    return hits


def cover(P, Ut, M, Mn, nb):
    """Push underwear triangles out until no body point under them sits closer than COVER_GAP."""
    P = P.copy()
    for rnd in range(40):
        hits = skin_out(P, Ut, M, Mn)
        if not hits:
            return P, rnd, 0
        push = np.zeros_like(P)
        for kk, bc, need, f in hits:
            for c, vi in zip(bc / max(bc.max(), 1e-6), Ut[kk]):
                step = need * min(1.0, c) * f
                if (step ** 2).sum() > (push[vi] ** 2).sum():
                    push[vi] = step
        for _ in range(2):                           # spread the bulge so it stays smooth
            avg = np.array([push[x].mean(0) if len(x) else push[i] for i, x in enumerate(nb)])
            take = (avg ** 2).sum(1) * 0.36 > (push ** 2).sum(1)
            push[take] = 0.6 * avg[take]
        P += push * 1.1
    return P, 40, len(skin_out(P, Ut, M, Mn))


def push_out(P, M, Mn):
    """Every underwear vertex at least MIN_GAP outside MB's skin."""
    P = P.copy()
    for _ in range(12):
        j = nearest(P, M)
        sd = ((P - M[j]) * Mn[j]).sum(1)
        low = sd < MIN_GAP
        P[low] += (MIN_GAP - sd[low])[:, None] * Mn[j][low]
    return P


def fit(u_shape, cbbe_body, mb_body):
    U = np.array(u_shape.verts, float)
    Ut = np.array(u_shape.tris, int)
    C = np.array(cbbe_body.verts, float)
    Cn = vnormals(C, np.array(cbbe_body.tris, int))
    M = np.array(mb_body.verts, float)
    Mt = np.array(mb_body.tris, int)
    Mn = vnormals(M, Mt)
    ci = nearest(U, C)
    n = Cn[ci]
    rel = U - C[ci]
    d = (rel * n).sum(1)
    t = rel - d[:, None] * n
    h, ht, hd = ray_hits(C[ci], n, M, Mt)
    miss = (ht < 0) | (hd > MAX_RAY)                  # none, or across a gap (the other leg)
    if miss.any():                                   # no hit along the normal: MB's nearest vertex
        j = nearest(C[ci][miss], M)
        h[miss] = M[j]
    hn = Mn[nearest(h, M)]
    P = h + t + np.maximum(d, MIN_GAP)[:, None] * hn
    disp = P - U
    nb = adjacency(Ut, len(U))
    for _ in range(SMOOTH):
        disp = 0.5 * disp + 0.5 * np.array([disp[x].mean(0) if len(x) else disp[i] for i, x in enumerate(nb)])
    P = U + disp
    P = push_out(P, M, Mn)
    for _ in range(4):
        P, rounds, left = cover(P, Ut, M, Mn, nb)
        P = push_out(P, M, Mn)
    left = len(skin_out(P, Ut, M, Mn))
    j = nearest(P, M)
    sd = ((P - M[j]) * Mn[j]).sum(1)
    move = np.linalg.norm(P - U, axis=1)
    print('    %s: %d verts, %d ray misses, move mean %.2f max %.2f, gap min %.3f mean %.3f; cover %d rounds, '
          '%d skin points still out' % (u_shape.name, len(U), miss.sum(), move.mean(), move.max(), sd.min(),
                                        sd.mean(), rounds, left))
    assert left == 0, left
    assert sd.min() >= MIN_GAP - 0.01, sd.min()
    assert move.max() < 10.0, move.max()
    return P, j


def build_temp(mb_body, cbbe, fitted, tmp):
    """PyNifly nif holding the fitted underwear shapes, skinned like MB's body."""
    mw = [dict() for _ in mb_body.verts]
    for b, lst in mb_body.bone_weights.items():
        for vi, w in lst:
            mw[vi][b] = w
    dst = NifFile()
    dst.initialize('SKYRIMSE', tmp, 'NiNode', 'Underwear')
    for name, (P, near) in fitted.items():
        s = next(x for x in cbbe.shapes if x.name == name)
        props = BSTriShapeBuf()
        props.bufType = PynBufferTypes.BSTriShapeBufType
        o = dst.createShapeFromData(name, [tuple(p) for p in P], [tuple(t) for t in s.tris],
                                    [tuple(u) for u in s.uvs], [tuple(n) for n in vnormals(P, np.array(s.tris))],
                                    props=props)
        s.shader.properties.copyto(o.shader.properties)
        o.save_shader_attributes()
        for slot, path in s.textures.items():
            if path:
                o.set_texture(slot, path)
        o.skin()
        o.set_global_to_skin(mb_body.global_to_skin)
        per_bone = {}
        for vi, k in enumerate(near):
            for b, w in mw[k].items():
                per_bone.setdefault(b, []).append((vi, w))
        for b in per_bone:
            o.add_bone(b, NifFile_nodes[b].transform)
        for b in per_bone:
            o.set_skin_to_bone_xform(b, mb_body.get_shape_skin_to_bone(b))
            o.setShapeWeights(b, per_bone[b])
        o.set_partitions(mb_body.partitions[:1], [0] * len(s.tris))
    dst.save()


VALID_SHADER_TYPES = range(0, 20)     # BSLightingShaderType 0 Default .. 19 Dismemberment


def shader_types(nif_bytes):
    """{shape name: Skyrim shader type} of every BSTriShape in a nif."""
    n = nifse.Nif(nif_bytes)
    out = {}
    for k in n.find('BSTriShape'):
        b = n.blocks[k]
        sh = struct.unpack_from('<i', b, nifse.av_fields(b)['end'] + 20)[0]
        out[n.string(struct.unpack_from('<i', b, 0)[0])] = struct.unpack_from('<I', n.blocks[sh], 0)[0]
    return out


def splice(raw, tmp, cbbe_types):
    out = nifse.Nif(raw)
    assert out.tobytes() == raw, 'nifse round trip'
    new = nifse.Nif(open(tmp, 'rb').read())
    body_k = [k for k in out.find('BSTriShape') if out.string(struct.unpack_from('<i', out.blocks[k], 0)[0]) == MB_SHAPE]
    assert len(body_k) == 1, body_k
    ob = out.blocks[body_k[0]]
    oe = nifse.av_fields(ob)['end']
    o_skin = struct.unpack_from('<i', ob, oe + 16)[0]
    o_root = struct.unpack_from('<i', out.blocks[o_skin], 8)[0]
    node_of = {out.string(struct.unpack_from('<i', out.blocks[k], 0)[0]): k for k in range(len(out.blocks))
               if out.btype(k) in ('NiNode', 'BSFadeNode')}
    parent = [k for k in node_of.values() if body_k[0] in nifse.node_children(out.blocks[k])[1]]
    assert len(parent) == 1, parent
    added = []
    for nk in new.find('BSTriShape'):
        nb = new.blocks[nk]
        name = new.string(struct.unpack_from('<i', nb, 0)[0])
        ne = nifse.av_fields(nb)['end']
        n_skin, n_shader, n_alpha = struct.unpack_from('<iii', nb, ne + 16)
        n_data, n_part = struct.unpack_from('<ii', new.blocks[n_skin], 0)
        assert new.btype(n_skin) == 'BSDismemberSkinInstance' and new.btype(n_data) == 'NiSkinData' \
            and new.btype(n_part) == 'NiSkinPartition', (new.btype(n_skin), new.btype(n_data), new.btype(n_part))
        n_tset = struct.unpack_from('<i', new.blocks[n_shader], nifse.LSP_TEXSET)[0]
        k_shape = out.add_block('BSTriShape', nb)
        k_skin = out.add_block('BSDismemberSkinInstance', new.blocks[n_skin])
        k_data = out.add_block('NiSkinData', new.blocks[n_data])
        k_part = out.add_block('NiSkinPartition', new.blocks[n_part])
        k_shader = out.add_block('BSLightingShaderProperty', new.blocks[n_shader])
        k_tset = out.add_block('BSShaderTextureSet', new.blocks[n_tset])
        k_alpha = out.add_block('NiAlphaProperty', new.blocks[n_alpha]) if n_alpha >= 0 else -1
        sb = out.blocks[k_shape]
        f = nifse.av_fields(sb)
        assert struct.unpack_from('<I', sb, 4)[0] == 0, 'extra data on the new shape'
        struct.pack_into('<i', sb, 0, out.add_string(name))
        struct.pack_into('<i', sb, f['ctrl'], -1)
        of = nifse.av_fields(ob)
        sb[f['flags']:f['coll']] = ob[of['flags']:of['coll']]       # MB body's flags + transform
        struct.pack_into('<i', sb, f['coll'], -1)
        struct.pack_into('<iii', sb, ne + 16, k_skin, k_shader, k_alpha)
        sh = out.blocks[k_shader]
        # SSE BSLightingShaderProperty: offset 0 is the Skyrim SHADER TYPE, the name is at 4. The 2026-11-29 build
        # wrote a string index (25) over the type here: no such type, so Community Shaders' LoadBinary built no
        # material and crashed writing into null+0xC whenever an MB woman's body loaded (player crash 2026-12-07).
        struct.pack_into('<I', sh, 0, cbbe_types[name])               # CBBE's own type for this shape
        struct.pack_into('<i', sh, 4, -1)                             # no name, as CBBE's
        struct.pack_into('<i', sh, nifse.LSP_TEXSET, k_tset)
        struct.pack_into('<i', sh, nifse.LSP_CTRL, -1)
        kb = out.blocks[k_skin]
        nbones = struct.unpack_from('<I', kb, 12)[0]
        names = [new.string(struct.unpack_from('<i', new.blocks[x], 0)[0])
                 for x in struct.unpack_from('<%di' % nbones, kb, 16)]
        struct.pack_into('<iii', kb, 0, k_data, k_part, o_root)
        struct.pack_into('<%di' % nbones, kb, 16, *[node_of[n] for n in names])
        added.append(k_shape)
    assert len(added) == len(UNDERWEAR), added
    _, kids = nifse.node_children(out.blocks[parent[0]])
    out.blocks[parent[0]] = nifse.set_children(out.blocks[parent[0]], kids + added)
    return out.tobytes()


NifFile_nodes = None


def main():
    global NifFile_nodes
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--target', default=TARGET)
    a = ap.parse_args()
    outdir = os.path.join(a.target, 'meshes', 'MB', '0bodies', 'F')
    os.makedirs(outdir, exist_ok=True)
    for w in ('0', '1'):
        src = os.path.join(MB, 'femalebody_%s.nif' % w)
        raw = open(src, 'rb').read()
        mbn = NifFile(src)
        NifFile_nodes = mbn.nodes
        mb_body = next(s for s in mbn.shapes if s.name == MB_SHAPE)
        assert len(mbn.shapes) == 1, [s.name for s in mbn.shapes]
        cb_path = os.path.join(CBBE, 'femalebody_%s.nif' % w)
        cb = NifFile(cb_path)
        cbody = next(s for s in cb.shapes if s.name == 'CBBE')
        cbbe_types = shader_types(open(cb_path, 'rb').read())
        print('weight %s' % w)
        fitted = {}
        for name in UNDERWEAR:
            fitted[name] = fit(next(s for s in cb.shapes if s.name == name), cbody, mb_body)
        tmp = os.path.join(tempfile.mkdtemp(prefix='mbuw_'), 'uw.nif')
        build_temp(mb_body, cb, fitted, tmp)
        data = splice(raw, tmp, cbbe_types)
        types = shader_types(data)
        assert types[MB_SHAPE] == shader_types(raw)[MB_SHAPE], types
        for name in UNDERWEAR:
            assert types[name] == cbbe_types[name], (name, types[name], cbbe_types[name])
        assert all(t in VALID_SHADER_TYPES for t in types.values()), types
        print('  shader types %s' % types)
        out = os.path.join(outdir, 'FemaleBody_%s.nif' % w)
        open(out, 'wb').write(data)
        back = NifFile(out)
        names = [s.name for s in back.shapes]
        assert names == [MB_SHAPE] + list(UNDERWEAR), names
        b0 = next(s for s in back.shapes if s.name == MB_SHAPE)
        assert np.allclose(np.array(b0.verts), np.array(mb_body.verts)), 'MB body changed'
        for s in back.shapes[1:]:
            assert np.allclose(np.array(s.verts), fitted[s.name][0], atol=1e-3), s.name
            print('    %s read back: %d verts, bones %s, tex %s' % (s.name, len(s.verts), len(s.bone_names),
                                                                 s.textures.get('Diffuse')))
        print('  wrote %s (%d bytes, MB %d)' % (out, len(data), len(raw)))


if __name__ == '__main__':
    main()
